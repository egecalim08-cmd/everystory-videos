"""Backrooms — Part 10: "Only One Goes Home" (cinematic 2.5D).

Usage (from the repo root, after tools/setup.sh):
  python3 episodes/backrooms_10/episode.py stills      # QA frames -> out/stills
  python3 episodes/backrooms_10/episode.py video       # full render + audio mix -> out/final.mp4

Narrator: Leo (12), first person, voice Callum. Line 0 is the one-sentence recap for new viewers (channel rule).
Picks up right after Part 9 (the Echo walked into their upside-down house and answered Mom in Leo's voice).
Line 3 is Max (Callum take, rubberband pitch=1.5 formant=shifted, already applied). Line 12 is Max again, through
the walkie from the other side of the door (same pitch shift + radio filter + static in the mix).
Series outline Part 10: an exit door -- but only one of them can go through. The door is their own front door
(teal, three little windows, Max's dinosaur sticker), standing at the end of the corridor under the last light.
Chalk on it, in the tape boy's handwriting: ONLY ONE GOES HOME. Leo lies, gives Max the silent password rule
("if I come home and don't squeeze your hand three times, it's not me"), pushes him through; the door sinks into
the wall. Cliffhanger: Max on the walkie -- "I'm home. But you're already here." (the Echo is at home as Leo).
New pieces in this file: draw_front_door (+ chalk, TV light, opening, sinking into the wall), door_wall (frontal),
door_hall (corridor whose lights die one by one, the end wall with the door under the last light), dark_mask.
"""
import json, math, sys, random
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'engine'))
import numpy as np
import cairo
from engine import *
from back_sets import *
from back_sets import XL, XR, YF, YC, ZN, ZF, LIGHTS_Z
from engine import _darken
from cine import Episode, Cine, end_card, vignette, render_stills, render_video, load_audio, mix_audio, mux, radio_filter
from sfx import Track, SR

OUT = HERE / 'out'
DURS = json.load(open(HERE / 'vo' / 'durs.json'))
TEXT = ["My brother and I are trapped in the Backrooms, and the thing that copies our voices just walked into our house.",
        "Then every light in the hall went out. Except one.",
        "Under it was a door that couldn't be here. Our front door, with Max's dinosaur sticker still on it.",
        '"Leo! It\'s our door!"',
        "We could hear our TV on the other side.",
        "But someone had written on it in chalk. The same handwriting as the boy from the tape.",
        "It said: only one goes home.",
        "Behind us, the humming came back. The lights started dying, one by one.",
        "Max wouldn't go without me. So I lied. I said I'd be right behind him.",
        '"If I ever come home and I don\'t squeeze your hand three times... it\'s not me."',
        "Then I pushed him through. The door slammed and sank into the wall.",
        "The last light went out. And my walkie clicked on.",
        '"Leo... I\'m home. But you\'re already here."']
EP = Episode(TEXT, DURS, gaps={0: 0.2, 1: 0.3, 2: 0.15, 3: 0.1, 4: 0.2, 5: 0.1, 6: 1.6, 7: 0.2, 8: 0.15, 9: 0.3,
                               10: 0.3, 11: 0.25})
S, DURS, END, DUR = EP.S, EP.durs, EP.end, EP.dur
cine = Cine()
YEL_RIM = ('#FFF2B0', 0.35, -5, -4)
WARM_RIM = ('#FFC77A', 0.45, 6, -3)
CRACK_CX = 540
DOOR = (330, 520, 420, 840)                  # front door in door_wall: x, y, w, h (bottom on the baseboard, y=1360)
Z_END = 6.0                                  # depth of the corridor's end wall (the door) in door_hall
LAST = 2                                     # index of the one light that stays on (LIGHTS_Z[2] = 5.1 .. 5.8)
OFF_ORDER = [(0, 0.12), (5, 0.24), (1, 0.36), (4, 0.48), (3, 0.62)]   # (light, fraction of line 1) -> goes dark

def flash(ctx, lt, a=0.25, d=0.12, col='#FFFFFF'):
    if 0 <= lt < d:
        setc(ctx, col, a * (1 - lt / d)); ctx.rectangle(0, 0, W, H); ctx.fill()

def darken(ctx, a):
    if a > 0:
        setc(ctx, '#000000', min(1.0, a)); ctx.rectangle(0, 0, W, H); ctx.fill()

def shade_layer(c, a, col='#020405'):
    if a > 0:
        c.save(); c.set_operator(cairo.OPERATOR_ATOP); setc(c, col, a); c.paint(); c.restore()

def tears(c, hx, hy, s, t, a=0.85):
    R = 70 * s
    for side in (-1, 1):
        x = hx + side * R * 0.36
        setc(c, '#BFE7FF', a * 0.55); c.set_line_width(R * 0.06); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(x, hy + R * 0.14); c.line_to(x + side * R * 0.03, hy + R * 0.42); c.stroke()
        k = (t * 0.7 + (0.5 if side > 0 else 0)) % 1.0
        setc(c, '#DDF3FF', a); ellipse(c, x + side * R * 0.03 * k, hy + R * (0.16 + 0.34 * k), R * 0.045, R * 0.07); c.fill()

def front_kid(c, x, fy, s, look, t, pose, cry=False):
    pts = draw_character(c, x, fy, s, look, pose, facing=0)
    hx, hy = pts['head']
    if cry:
        tears(c, hx, hy, s, t)
    return hx, hy

def max_pose(t, talk=False, look=(0.0, -0.1), blink=None, tilt=0.0, seed=3, brow=1.0):
    p = default_pose()
    p.update(arm_f=-0.35, elbow_f=-1.55, arm_b=-0.35, elbow_b=-1.55, look=look, brow=brow, tilt=tilt,
             blink=blink_at(t, seed) if blink is None else blink, mouth=0.3 * talk_at(t, talk))
    return p

def holding_pair(c, h, t, Z=3.0, look_l=(0.2, -0.2), look_m=(-0.2, -0.2), talk_m=False, dx=0.0):
    fl = h.feet(-0.42 + dx, Z); fm = h.feet(0.3 + dx, Z)
    sl = h.scale(Z) * 1.7; sm = sl * 0.82
    pl = default_pose(); pl.update(arm_f=0.55, elbow_f=0.15, arm_b=0.12, elbow_b=0.2, look=look_l, brow=1.0, blink=blink_at(t, 1))
    pm = max_pose(t, look=look_m, talk=talk_m); pm.update(arm_b=0.75, elbow_b=-0.1, arm_f=-0.35, elbow_f=-1.55)
    draw_character(c, fm[0], fm[1], sm, 'max_w', pm, facing=0)
    draw_character(c, fl[0], fl[1], sl, 'leo_w', pl, facing=0)
    _, hr = front_hands(fl[0], fl[1], sl, pl)
    hlm, _ = front_hands(fm[0], fm[1], sm, pm)
    jx, jy = (hr[0] + hlm[0]) / 2, (hr[1] + hlm[1]) / 2
    thick_line(c, hr, (jx, jy), 30 * sl, LOOKS['leo_w']['skin'])
    setc(c, LOOKS['max_w']['skin']); circle(c, hlm[0], hlm[1], 16 * sm); c.fill()
    setc(c, LOOKS['leo_w']['skin']); circle(c, jx, jy, 21 * sl); c.fill()

def dark_mask(ctx, a, holes, col=(0.03, 0.025, 0.01)):
    """darkness of strength a everywhere, except soft round holes [(x, y, r_inner, r_outer), ...] where light remains"""
    if a <= 0:
        return
    ctx.save(); ctx.push_group()
    ctx.set_source_rgba(*col, a); ctx.rectangle(-W, -H, 3 * W, 3 * H); ctx.fill()
    ctx.set_operator(cairo.OPERATOR_DEST_OUT)
    for (x, y, r0, r1) in holes:
        g = cairo.RadialGradient(x, y, r0, x, y, r1)
        g.add_color_stop_rgba(0, 0, 0, 0, 1); g.add_color_stop_rgba(1, 0, 0, 0, 0)
        ctx.rectangle(-W, -H, 3 * W, 3 * H); ctx.set_source(g); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint(); ctx.restore()

# ---------------------------------------------------------------- the front door
DOOR_COL, DOOR_DARK, DOOR_LIGHT = '#2C5566', '#21424F', '#3B6C80'
CHALK_ROWS = [("ONLY ONE", 0.42, 0.355, 0.17, -0.04, 11), ("GOES HOME", 0.41, 0.465, 0.17, 0.03, 12)]

def _sticker(ctx, x, y, s):
    """Max's sticker: a white die-cut outline with a little green dinosaur, a bit scuffed"""
    ctx.save(); ctx.translate(x, y); ctx.rotate(-0.12)
    setc(ctx, '#F4F1E8'); ellipse(ctx, 0, -10 * s, 120 * s, 92 * s); ctx.fill()
    setc(ctx, '#000000', 0.15); ctx.set_line_width(3 * s); ellipse(ctx, 0, -10 * s, 120 * s, 92 * s); ctx.stroke()
    ctx.restore()
    draw_rex(ctx, x - 6 * s, y, 1.05 * s, rot=-0.12)
    setc(ctx, '#C9C3B2', 0.6); ctx.set_line_width(2 * s)                       # scuff where it is peeling
    ctx.move_to(x + 70 * s, y - 70 * s); ctx.line_to(x + 100 * s, y - 40 * s); ctx.stroke()

def draw_front_door(ctx, x, y, w, h, t=0.0, open_=0.0, tv=0.0, chalk=0.0, sticker=True, home_light=0.6, shake=(0, 0)):
    """their own front door, standing where it shouldn't: white frame, teal leaf, three small windows up top,
    four panels, brass knob + deadbolt, Max's dino sticker at his height. (x, y) = top-left of the frame opening.
    open_ 0..1 swings it inward (the bright house behind), tv 0..1 = blue TV flicker behind the glass and under it,
    chalk 0..1 = how much of 'ONLY ONE GOES HOME' is written on it, home_light = warm light leaking from the house."""
    k = w / 420.0
    setc(ctx, '#000000', 0.3); ctx.rectangle(x - 34 * k, y - 34 * k, w + 68 * k, h + 34 * k); ctx.fill()
    setc(ctx, '#ECE6D6'); ctx.rectangle(x - 26 * k, y - 26 * k, w + 52 * k, h + 26 * k); ctx.fill()        # frame
    setc(ctx, '#C9C1AA'); ctx.rectangle(x - 26 * k, y - 26 * k, 8 * k, h + 26 * k); ctx.fill()
    setc(ctx, '#B9B19A'); ctx.rectangle(x - 40 * k, y + h - 10 * k, w + 80 * k, 18 * k); ctx.fill()        # threshold
    flick = 0.65 + 0.35 * math.sin(t * 13.0) * math.sin(t * 4.1 + 1.0)
    tvc = (0.55, 0.72, 1.0)
    if open_ > 0:                                                               # the house: bright, warm
        g = cairo.LinearGradient(0, y, 0, y + h)
        g.add_color_stop_rgba(0, 1.0, 0.93, 0.78, 1); g.add_color_stop_rgba(1, 1.0, 0.82, 0.58, 1)
        ctx.rectangle(x, y, w, h); ctx.set_source(g); ctx.fill()
        setc(ctx, '#E7C08A', 0.6); ctx.rectangle(x, y + h * 0.78, w, h * 0.22); ctx.fill()               # hallway floor
        setc(ctx, '#B98A55', 0.35)                                                                         # stair rail
        for j in range(5):
            ctx.rectangle(x + w * (0.62 + j * 0.07), y + h * (0.35 + j * 0.06), 6 * k, h * 0.45); ctx.fill()
        glow(ctx, x + w / 2, y + h * 0.4, w * 1.2, '#FFF1D2', 0.45 * open_)
    ctx.save(); ctx.translate(*shake)
    lw = w * (1 - 0.82 * ease(open_))                                           # leaf, foreshortened as it swings in
    ctx.save(); ctx.rectangle(x, y, lw, h - 10 * k); ctx.clip()
    ctx.translate(x, y); ctx.scale(lw / w, 1); ctx.translate(-x, -y)
    vgrad(ctx, x, y, w, h - 10 * k, DOOR_LIGHT, DOOR_COL)
    for (gx, gw) in ((0.14, 0.2), (0.4, 0.2), (0.66, 0.2)):                    # three little windows
        wx, wy, ww, wh = x + w * gx, y + h * 0.07, w * gw, h * 0.11
        setc(ctx, DOOR_DARK); rrect(ctx, wx - 6 * k, wy - 6 * k, ww + 12 * k, wh + 12 * k, 8 * k); ctx.fill()
        vgrad(ctx, wx, wy, ww, wh, '#4A3A2A', '#2A2016')
        glow(ctx, wx + ww / 2, wy + wh / 2, ww, '#FFC77A', 0.5 * home_light)
        if tv > 0:
            setc(ctx, '#5E95FF', 0.75 * tv * flick); ctx.rectangle(wx, wy, ww, wh); ctx.fill()
            glow(ctx, wx + ww / 2, wy + wh / 2, ww * 1.1, '#7FB0FF', 0.35 * tv * flick)
        setc(ctx, '#FFFFFF', 0.16); poly(ctx, [(wx + ww * 0.1, wy + wh), (wx + ww * 0.4, wy), (wx + ww * 0.6, wy), (wx + ww * 0.3, wy + wh)]); ctx.fill()
    pw, ph = (w - 90 * k) / 2, (h - 330 * k) / 2
    for r in range(2):
        for c in range(2):
            px, py = x + 30 * k + c * (pw + 30 * k), y + h * 0.27 + r * (ph + 34 * k)
            setc(ctx, DOOR_DARK); rrect(ctx, px, py, pw, ph, 6 * k); ctx.fill()
            setc(ctx, DOOR_LIGHT, 0.7); ctx.rectangle(px + 8 * k, py + 8 * k, pw - 16 * k, 6 * k); ctx.fill()
    setc(ctx, '#FFFFFF', 0.05); ctx.rectangle(x, y, w * 0.18, h - 10 * k); ctx.fill()
    if sticker:
        _sticker(ctx, x + w * 0.3, y + h * 0.74, 0.62 * k)
    if chalk > 0:
        n = len(CHALK_ROWS)
        for i, (txt, fx, fy, fs, rot, seed) in enumerate(CHALK_ROWS):
            rev = clamp(chalk * n - i)
            if rev > 0:
                chalk_text(ctx, txt, x + w * fx, y + h * fy, w * fs, rot=rot, mess=0.55, seed=seed, reveal=rev, a=0.95,
                           center=True, sag=0.15)
    kx, ky = x + w - 48 * k, y + h * 0.55
    setc(ctx, '#4E3A12'); circle(ctx, kx, ky, 25 * k); ctx.fill()                # brass knob + deadbolt
    setc(ctx, '#C99A3A'); circle(ctx, kx, ky, 20 * k); ctx.fill()
    setc(ctx, '#F2D58A', 0.8); circle(ctx, kx - 6 * k, ky - 6 * k, 6 * k); ctx.fill()
    setc(ctx, '#C99A3A'); circle(ctx, kx, ky - 90 * k, 15 * k); ctx.fill()
    setc(ctx, '#4E3A12'); ctx.rectangle(kx - 3 * k, ky - 100 * k, 6 * k, 20 * k); ctx.fill()
    if open_ > 0:
        setc(ctx, '#000000', 0.45 * open_); ctx.rectangle(x, y, w, h); ctx.fill()  # leaf in its own shadow as it turns
    ctx.restore(); ctx.restore()
    if open_ <= 0:                                                              # light leaking under the door
        setc(ctx, '#050403'); ctx.rectangle(x, y + h - 14 * k, w, 12 * k); ctx.fill()
        col = (lerp(1.0, tvc[0], tv * flick), lerp(0.8, tvc[1], tv * flick), lerp(0.5, tvc[2], tv * flick))
        setc(ctx, '#FFFFFF', 0); ctx.set_source_rgba(*col, 0.9 * max(home_light, tv * flick))
        ctx.rectangle(x, y + h - 11 * k, w, 8 * k); ctx.fill()
        g = cairo.LinearGradient(0, y + h, 0, y + h + 240 * k)
        g.add_color_stop_rgba(0, *col, 0.35 * max(home_light, tv * flick)); g.add_color_stop_rgba(1, *col, 0)
        poly(ctx, [(x, y + h), (x + w, y + h), (x + w + 130 * k, y + h + 240 * k), (x - 130 * k, y + h + 240 * k)])
        ctx.set_source(g); ctx.fill()
    else:                                                                       # warm light spilling out onto the carpet
        g = cairo.LinearGradient(0, y + h, 0, y + h + 520 * k)
        g.add_color_stop_rgba(0, 1, 0.86, 0.6, 0.65 * open_); g.add_color_stop_rgba(1, 1, 0.86, 0.6, 0)
        poly(ctx, [(x, y + h), (x + w, y + h), (x + w + 300 * k, y + h + 520 * k), (x - 300 * k, y + h + 520 * k)])
        ctx.set_source(g); ctx.fill()

def wall_patch(ctx, t, rect, a):
    """paint the yellow wallpaper back over rect with alpha a (the door sinking into the wall)"""
    if a <= 0:
        return
    x, y, w, h = rect
    ctx.save(); ctx.rectangle(x, y, w, h); ctx.clip()
    ctx.push_group(); backrooms_wall(ctx, t, stain=False); ctx.pop_group_to_source(); ctx.paint_with_alpha(a)
    ctx.restore()

def door_wall(ctx, t, dark=0.55, flicker=0.0, open_=0.0, tv=0.0, chalk=0.0, sink=0.0, light=1.0, shake=(0, 0), home_light=0.6):
    """the dead end: frontal yellow wall, one fluorescent panel on, their front door under it"""
    backrooms_wall(ctx, t, flicker=flicker, stain=True)
    x, y, w, h = DOOR
    draw_front_door(ctx, x, y, w, h, t, open_=open_, tv=tv, chalk=chalk, home_light=home_light, shake=shake)
    if sink > 0:
        wall_patch(ctx, t, (x - 42, y - 36, w + 84, h + 52), ease(sink))
        if sink < 1:                                                            # dust off the seam as it closes
            rng = random.Random(int(t * 14))
            for _ in range(int(40 * (1 - sink))):
                setc(ctx, '#F2E6B8', 0.55 * (1 - sink))
                circle(ctx, rng.uniform(x - 40, x + w + 40), rng.uniform(y - 30, y + h + 20), rng.uniform(1.5, 4)); ctx.fill()
    lv = light_level(t, flicker) * light
    dark_mask(ctx, lerp(dark, 0.96, 1 - lv), [(540, 380, 140, 950 * max(0.15, lv))])

# ---------------------------------------------------------------- the corridor whose lights die
def lights_state(lt, d):
    """which lights are on during line 1, as a list of bools"""
    on = [True] * len(LIGHTS_Z)
    for (i, f) in OFF_ORDER:
        if lt >= f * d:
            on[i] = False
    return on

def door_hall(ctx, t, on, door_vis=1.0, h=None, flicker_last=0.0, tv=0.0):
    """corridor; lights with on[i] False are dead and their stretch drowns in darkness. End wall at Z_END with the door."""
    h = h or Hall()
    backrooms_hall(ctx, t, hall=h)
    if door_vis > 0:                                                            # the end wall: a dead end that wasn't there
        ctx.save(); ctx.push_group()
        a, b = h.P(XL, YC, Z_END), h.P(XR, YF, Z_END)
        vgrad(ctx, a[0], a[1], b[0] - a[0], b[1] - a[1], '#D9C468', '#C9B35A')
        setc(ctx, '#A48F3E'); ctx.rectangle(a[0], b[1] - (b[1] - a[1]) * 0.03, b[0] - a[0], (b[1] - a[1]) * 0.03); ctx.fill()
        p0, p1 = h.P(-0.42, 0.62, Z_END), h.P(0.42, YF, Z_END)
        draw_front_door(ctx, p0[0], p0[1], p1[0] - p0[0], p1[1] - p0[1], t, tv=tv)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(door_vis); ctx.restore()
    for i, lz in enumerate(LIGHTS_Z):                                           # dead panels
        if not on[i] or (i == LAST and light_level(t, flicker_last, 7) < 0.5):
            if door_vis > 0.5 and lz > Z_END:
                continue
            setc(ctx, '#6E6844'); h.quad(ctx, [(-0.3, YC, lz), (0.3, YC, lz), (0.3, YC, lz + 0.7), (-0.3, YC, lz + 0.7)]); ctx.fill()
    n_off = sum(1 for v in on if not v)
    holes = []
    for i, lz in enumerate(LIGHTS_Z):
        if on[i] and not (door_vis > 0.5 and lz > Z_END):
            p = h.P(0, -0.1, lz + 0.35)
            holes.append((p[0], p[1], 40 / lz, 1250 / lz ** 0.9))
    last_on = light_level(t, flicker_last, 7) > 0.5
    if on[LAST] and last_on:
        pd = h.P(0, -0.2, Z_END)
        holes.append((pd[0], pd[1], 30, 330))
    dark_mask(ctx, 0.93 * n_off / 5 if last_on else 0.97, holes if last_on else [])
    return h

# ---------------------------------------------------------------- the crack + the upside-down living room (Part 9)
def crack_pts(cx, y0, y1, wmax, seed=7, n=26):
    rng = random.Random(seed)
    left, right = [], []
    x = cx
    for i in range(n + 1):
        u = i / n
        y = y0 + (y1 - y0) * u
        x = cx + 0.5 * (x - cx) + rng.uniform(-1, 1) * wmax * 0.9
        w = wmax * (math.sin(math.pi * u) ** 0.7) * rng.uniform(0.7, 1.15) + 2
        left.append((x - w * rng.uniform(0.35, 0.65), y)); right.append((x + w * rng.uniform(0.35, 0.65), y))
    return left + right[::-1]

def crack_wall(ctx, t, glow_amt=1.0, wmax=46, y0=430, y1=1345, flicker=0.0):
    backrooms_wall(ctx, t, flicker=flicker, stain=True)
    pts = crack_pts(CRACK_CX, y0, y1, wmax)
    poly(ctx, pts); setc(ctx, '#FFD99A'); ctx.fill()
    ctx.save(); ctx.set_line_width(5); setc(ctx, '#7A6428', 0.8); poly(ctx, pts); ctx.stroke(); ctx.restore()
    if glow_amt > 0:
        for (yy, r, a) in ((700, 380, 0.35), (1000, 420, 0.4), (1250, 300, 0.3)):
            glow(ctx, CRACK_CX, yy, r, '#FFB867', a * glow_amt)
    return pts

def upside_room(ctx, t, extra=None, lamp=1.0):
    ctx.save()
    ctx.translate(W / 2, H / 2); ctx.rotate(math.pi); ctx.translate(-W / 2, -H / 2)
    living_room(ctx, t, couch=False)
    draw_couch(ctx)
    if extra:
        extra(ctx, t)
    if lamp < 1:
        setc(ctx, '#0A0704', 0.8 * (1 - lamp)); ctx.rectangle(-W, -H, 3 * W, 3 * H); ctx.fill()
    ctx.restore()

def pov_hole(cx=540, cy=930, rx=410, ry=800, seed=11, n=64):
    rng = random.Random(seed)
    ph1, ph2 = rng.uniform(0, 6), rng.uniform(0, 6)
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        r = 1 + 0.07 * math.sin(3 * a + ph1) + 0.05 * math.sin(7 * a + ph2) + (rng.uniform(-0.09, 0.04) if i % 2 else rng.uniform(0.0, 0.05))
        pts.append((cx + math.cos(a) * rx * r, cy + math.sin(a) * ry * r))
    return pts

POV_PTS = pov_hole()

def pov_crack(ctx, t, room_fn, cam=(1.0, 540, 960), blur=2):
    def bg(b, t):
        z, cx, cy = cam
        camera(b, z, cx, cy)
        room_fn(b, t)
    def fg(c, t):
        c.save(); c.push_group()
        vgrad(c, 0, 0, W, H, '#4F4320', '#3A3016')
        for k in range(0, W + 120, 120):
            setc(c, '#2E2610', 0.35); c.rectangle(k, 0, 40, H); c.fill()
        c.set_operator(cairo.OPERATOR_CLEAR); poly(c, POV_PTS); c.fill()
        c.set_operator(cairo.OPERATOR_OVER)
        c.set_line_width(26); setc(c, '#C9A766', 0.9); poly(c, POV_PTS); c.stroke()
        c.set_line_width(8); setc(c, '#FFE2AA', 0.7); poly(c, POV_PTS); c.stroke()
        c.pop_group_to_source(); c.paint(); c.restore()
    cine.frame(ctx, t, bg, fg, blur=blur, rim=None, shade=False, dust=0.25, vig=0.85)

# ---------------------------------------------------------------- scenes
def sc_recap(ctx, t):
    """POV through the crack: the Echo standing in their upside-down living room; then the brothers backing away"""
    lt = t - S[0]
    d = DURS[0] + 0.2
    cut = d * 0.5
    if lt < cut:
        k = ease(prog(lt, 0, cut))
        def extra(c, t):
            draw_rex(c, 640, 1530, 1.25)
            draw_echo(c, 470, 1500, 0.66, facing=0, ph=0.0, hunch=1.0, head_drop=lerp(0.3, 0.75, k), arm_sway=0.03, soft=True)
        pov_crack(ctx, t, lambda b, t: upside_room(b, t, extra), cam=(lerp(1.0, 1.12, k), 520, 980))
        return
    u = lt - cut
    k = ease(prog(u, 0, d - cut))
    h = Hall(cy=860)
    def bg(b, t):
        camera(b, lerp(1.25, 1.15, k), 540, 900)
        crack_wall(b, t, glow_amt=0.8)
        darken(b, 0.25)
    def fg(c, t):
        camera(c, lerp(1.25, 1.15, k), 540, 900)
        holding_pair(c, h, t, Z=2.3, look_l=(0.5, -0.3), look_m=(0.4, -0.35), dx=lerp(0.0, -0.25, k))
        c.save(); c.set_operator(cairo.OPERATOR_ATOP)
        g = cairo.LinearGradient(CRACK_CX - 260, 0, CRACK_CX + 260, 0)
        g.add_color_stop_rgba(0, 1, 0.78, 0.45, 0); g.add_color_stop_rgba(0.5, 1, 0.78, 0.45, 0.25); g.add_color_stop_rgba(1, 1, 0.78, 0.45, 0)
        c.rectangle(0, 0, W, H); c.set_source(g); c.fill(); c.restore()
    cine.frame(ctx, t, bg, fg, blur=3, rim=WARM_RIM, dust=0.3, vig=0.8)
    flash(ctx, u, 0.3, 0.08, '#000000')

def sc_lights(ctx, t):
    """the corridor: the lights die one by one with a clunk, until only one is left far down the hall"""
    lt = t - S[1]
    d = DURS[1] + 0.3
    on = lights_state(lt, DURS[1])
    door_vis = ease(prog(lt, d * 0.7, d))
    k = ease(prog(lt, 0, d))
    h = Hall()
    p = h.P(0, 0, Z_END)
    def bg(b, t):
        camera(b, lerp(1.0, 1.35, k), lerp(540, p[0], k), lerp(860, p[1], k))
        door_hall(b, t, on, door_vis=door_vis, h=h)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.2, vig=0.85)
    for (i, f) in OFF_ORDER:
        flash(ctx, lt - f * DURS[1], 0.18, 0.06, '#000000')

def sc_door(ctx, t):
    """push down the dark corridor toward the last light: a door at the end. Then the door itself -- and the sticker."""
    lt = t - S[2]
    d = DURS[2] + 0.15
    cut = d * 0.42
    on = [False] * len(LIGHTS_Z); on[LAST] = True
    if lt < cut:
        h = Hall()
        p = h.P(0, -0.15, Z_END)
        k = ease(prog(lt, 0, cut))
        z = lerp(1.35, 4.2, k)
        def bg(b, t):
            camera(b, z, lerp(540, p[0], 0.6 + 0.4 * k), lerp(860, p[1], 0.6 + 0.4 * k))
            door_hall(b, t, on, door_vis=1.0, h=h, flicker_last=0.12 if lt < 0.5 else 0.0)
        cine.frame(ctx, t, bg, None, blur=1, dust=0.25, vig=0.85)
        return
    u = lt - cut
    k = ease(prog(u, 0, d - cut))
    x, y, w, hh = DOOR
    sx, sy = x + w * 0.3, y + hh * 0.74                                         # the sticker
    def bg(b, t):
        camera(b, lerp(1.05, 2.6, ease(prog(u, (d - cut) * 0.35, d - cut))), lerp(540, sx, k), lerp(960, sy, k))
        door_wall(b, t, dark=0.5)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.3, vig=0.8)
    flash(ctx, u, 0.4, 0.1, '#000000')

def sc_max_door(ctx, t):
    """Max, lit by the one light, staring at the door -- a huge hopeful grin through the tears"""
    lt = t - S[3]
    d = DURS[3] + 0.1
    def bg(b, t):
        camera(b, 1.6, 540, 900)
        door_wall(b, t, dark=0.5)
    def fg(c, t):
        camera(c, 1.04 + 0.05 * ease(prog(lt, 0, d)), 540, 1000)
        p = max_pose(t, talk=lt < d - 0.15, look=(0.1, -0.35), brow=0.0)
        p['smile'] = 0.8
        p['tilt'] = 0.02 * math.sin(t * 11)
        front_kid(c, 560, 2380, 2.45, 'max_w', t, p, cry=True)
        shade_layer(c, 0.12, '#0B0904')
    cine.frame(ctx, t, bg, fg, blur=6, rim=YEL_RIM, dust=0.2, vig=0.8)

def sc_tv(ctx, t):
    """tight on the little windows: blue TV light flickering on the other side; it leaks under the door too"""
    lt = t - S[4]
    d = DURS[4] + 0.2
    x, y, w, hh = DOOR
    k = ease(prog(lt, 0, d))
    def bg(b, t):
        cy = lerp(y + hh * 0.13, y + hh * 0.5, ease(prog(lt, d * 0.45, d)))
        camera(b, lerp(2.4, 2.0, k), x + w / 2, cy)
        door_wall(b, t, dark=0.55, tv=1.0, home_light=0.3)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.2, vig=0.85)

def sc_chalk(ctx, t):
    """Leo's flashlight crawls across the door: chalk letters, a kid's handwriting, the same as on the corridor walls"""
    lt = t - S[5]
    d = DURS[5] + 0.1
    x, y, w, hh = DOOR
    k = ease(prog(lt, 0, d))
    fx = lerp(x + w * 0.12, x + w * 0.88, k)
    fy = lerp(y + hh * 0.36, y + hh * 0.47, ease(prog(lt, d * 0.4, d)))
    def bg(b, t):
        camera(b, lerp(2.3, 2.1, k), lerp(x + w * 0.35, x + w * 0.65, k), y + hh * 0.42)
        door_wall(b, t, dark=0.65, chalk=1.0, light=0.6)
        spot_dark(b, fx, fy, 60, 300, 0.6)
        glow(b, fx, fy, 200, '#FFF6D8', 0.25)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.3, vig=0.85)

def sc_read(ctx, t):
    """the whole door: ONLY ONE GOES HOME. The light above hums, Rex-sticker under the words"""
    lt = t - S[6]
    d = DURS[6] + 1.6
    k = ease(prog(lt, 0, d))
    x, y, w, hh = DOOR
    def bg(b, t):
        camera(b, lerp(1.25, 1.4, k), 540, lerp(y + hh * 0.48, y + hh * 0.44, k))
        door_wall(b, t, dark=0.55, chalk=1.0, flicker=0.08 if lt > d * 0.7 else 0.0)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.3, vig=0.8)
    flash(ctx, lt, 0.35, 0.1, '#000000')

def sc_behind(ctx, t):
    """reverse angle, back the way they came: the lights die one by one toward the camera; at the edge of the dark,
    something very tall and thin keeps pace with it"""
    lt = t - S[7]
    d = DURS[7] + 0.2
    out_z = lerp(ZF, 1.7, ease(prog(lt, d * 0.2, d)))
    h = Hall()
    sx, sy = shake_offset(t, 2.0 * prog(lt, d * 0.5, d))
    ez = max(out_z - 0.35, 2.4)
    def bg(b, t):
        camera(b, lerp(1.0, 1.08, prog(lt, 0, d)), 540, 860, sx, sy)
        backrooms_hall(b, t, hall=h, out_z=out_z)
        if lt > d * 0.3:
            fx, fy = h.feet(0.25, ez)
            s_ = h.scale(ez) * 1.7
            b.push_group()
            draw_echo(b, fx, fy, 0.8 * s_, facing=0, head_drop=0.6 + 0.2 * math.sin(lt * 2), arm_sway=0.05, soft=True)
            b.pop_group_to_source(); b.paint_with_alpha(0.55 + 0.35 * ease(prog(lt, d * 0.3, d)))
    cine.frame(ctx, t, bg, None, blur=1, dust=0.25, vig=0.85)

def sc_lie(ctx, t):
    """at the door: Max clinging to Leo's sleeve, shaking his head; Leo kneels a little, nods, forces a smile"""
    lt = t - S[8]
    d = DURS[8] + 0.15
    k = ease(prog(lt, 0, d))
    def bg(b, t):
        camera(b, lerp(1.1, 1.18, k), 540, 1040)
        door_wall(b, t, dark=0.5)
    def fg(c, t):
        camera(c, lerp(1.1, 1.18, k), 540, 1040)
        shake_no = math.sin(lt * 7) * 0.5 * (1 - prog(lt, d * 0.5, d * 0.7))
        pm = default_pose(); pm.update(arm_f=1.0, elbow_f=0.2, look=(1, -0.6), brow=1.0, tilt=0.06 * shake_no,
                                       blink=blink_at(t, 3))
        mp = draw_character(c, 400, 1800, 0.92, 'max_w', pm, facing=1)
        tears(c, mp['head'][0], mp['head'][1], 0.92, t, 0.7)
        smile = lt > d * 0.55
        pl = default_pose(); pl.update(arm_f=0.75, elbow_f=0.35, arm_b=0.1, look=(-1, 0.3), brow=0.4 if smile else 1.0,
                                       tilt=-0.05, blink=blink_at(t, 1), mouth=0.25 * talk_at(t, lt < d * 0.5))
        if smile:
            pl['smile'] = 0.6
        lp = draw_character(c, 690, 1810, 1.15, 'leo_w', pl, facing=-1)
        a_, b_ = mp['hand_f'], lp['hand_f']                                       # holding hands between them
        jx, jy = (a_[0] + b_[0]) / 2, (a_[1] + b_[1]) / 2
        thick_line(c, b_, (jx, jy), 24, LOOKS['leo_w']['skin'])
        thick_line(c, a_, (jx, jy), 18, LOOKS['max_w']['skin'])
        setc(c, LOOKS['max_w']['skin']); circle(c, a_[0], a_[1], 13); c.fill()
        setc(c, LOOKS['leo_w']['skin']); circle(c, jx, jy, 19); c.fill()
    cine.frame(ctx, t, bg, fg, blur=3, rim=YEL_RIM, dust=0.3, vig=0.75)

SQ_L = (0.52, 0.6, 0.68)          # Leo's three squeezes (fraction of line 9) -- on "three times"

def squeeze(lt, d, times, w=0.06):
    v = 0.0
    for f in times:
        x = (lt - f * d) / w
        if -1 < x < 1.5:
            v = max(v, math.exp(-x * x * 2.2))
    return v

def sc_rule(ctx, t):
    """the hands close-up: Leo's hand around Max's, three slow squeezes; Max holds on and doesn't let go"""
    lt = t - S[9]
    d = DURS[9]
    sl_ = squeeze(lt, d, SQ_L)
    def bg(b, t):
        vgrad(b, 0, 0, W, H, '#5A4C20', '#241E0B')
        glow(b, 540, 600, 800, '#FFF3C0', 0.22)
    def fg(c, t):
        camera(c, 1.45 + 0.08 * ease(prog(lt, 0, d)), 560, 1010)
        lk, mk = LOOKS['leo_w'], LOOKS['max_w']
        mx, my = 640, 1000
        thick_line(c, (W + 200, 1260), (mx + 90, my + 30), 120, mk['jacket'])
        setc(c, mk['jacket_dark']); ellipse(c, mx + 100, my + 32, 40, 62); c.fill()
        setc(c, mk['skin']); ellipse(c, mx, my, 78, 62); c.fill()
        lx, ly = 470, 995
        thick_line(c, (-300, 1300), (lx - 110, ly + 40), 150, lk['jacket'])
        setc(c, lk['jacket_dark']); ellipse(c, lx - 115, ly + 40, 46, 76); c.fill()
        setc(c, lk['skin']); ellipse(c, lx, ly, 105, 82 - 10 * sl_); c.fill()
        for j in range(4):
            fy = ly - 60 + j * 36
            L = 150 + 28 * sl_
            setc(c, _darken(lk['skin'], 0.82)); rrect(c, lx + 30, fy - 2 + 3 * sl_, L + 4, 34, 17); c.fill()
            setc(c, lk['skin']); rrect(c, lx + 30, fy + 3 * sl_, L, 30, 15); c.fill()
        setc(c, _darken(lk['skin'], 0.82)); ellipse(c, lx + 40, ly - 80 + 6 * sl_, 60, 26); c.fill()
        setc(c, lk['skin']); ellipse(c, lx + 40, ly - 82 + 6 * sl_, 56, 22); c.fill()
        for j in range(3):                                                       # Max's fingertips clinging on
            fx = mx - 70 - j * 40
            L = 70
            setc(c, _darken(mk['skin'], 0.85)); rrect(c, fx - 13, ly + 52 - L * 0.2, 28, L + 4, 13); c.fill()
            setc(c, mk['skin']); rrect(c, fx - 12, ly + 52 - L * 0.2, 25, L, 12); c.fill()
        shade_layer(c, 0.2, '#120E04')
        if sl_ > 0.05:
            c.save(); c.set_operator(cairo.OPERATOR_ATOP); glow(c, 560, 1000, 340, '#FFE7A0', 0.35 * sl_); c.restore()
    cine.frame(ctx, t, bg, fg, blur=1, rim=YEL_RIM, dust=0.15, vig=0.85)
    flash(ctx, lt, 0.3, 0.08, '#000000')

def sc_push(ctx, t):
    """the door swings open on home -- Max's small silhouette stumbles into the light -- SLAM -- and the door
    sinks into the wallpaper until there is only wall"""
    lt = t - S[10]
    d = DURS[10] + 0.3
    t_open, t_slam = 0.15, d * 0.42
    op = ease(prog(lt, t_open, t_open + 0.5)) * (1 - ease(prog(lt, t_slam - 0.12, t_slam)))
    sink = prog(lt, d * 0.55, d * 0.95)
    sx, sy = shake_offset(t, 14 * math.exp(-max(0, lt - t_slam) * 6) if lt > t_slam else 0)
    x, y, w, hh = DOOR
    def bg(b, t):
        camera(b, 1.1, 540, 1040, sx, sy)
        door_wall(b, t, dark=0.5, open_=op, sink=sink, home_light=0.6 if lt < t_slam else 0.25 * (1 - sink))
    def fg(c, t):
        camera(c, 1.1, 540, 1040, sx, sy)
        if t_open + 0.1 < lt < t_slam - 0.05:
            u = ease(prog(lt, t_open + 0.1, t_slam - 0.15))
            s_ = lerp(1.1, 0.62, u)
            p = walk_pose(lt * 9); p.update(arm_f=0.12, elbow_f=0.2, arm_b=0.12, elbow_b=0.2)
            c.save(); c.rectangle(x - 300, 0, w + 600, y + hh - 4 + 600 * (1 - u)); c.clip()
            draw_character(c, lerp(x + w * 0.5, x + w * 0.45, u), lerp(1840, y + hh - 6, u), s_, 'max_sil', p, facing=0)
            c.restore()
    cine.frame(ctx, t, bg, fg, blur=2, rim=WARM_RIM, dust=0.35, vig=0.75, shade=False)
    flash(ctx, lt - t_slam, 0.5, 0.1, '#000000')

def sc_alone(ctx, t):
    """Leo alone, staring at bare wall under the last light -- it flickers, dies. Black. A red LED blinks on."""
    lt = t - S[11]
    d = DURS[11] + 0.25
    cut = d * 0.52
    if lt < cut:
        out = ease(prog(lt, cut * 0.45, cut * 0.75))
        fl = 0.5 if lt > cut * 0.25 else 0.0
        def bg(b, t):
            camera(b, 2.0, 540, 800)
            door_wall(b, t, dark=0.6, sink=1.0, home_light=0.0, flicker=fl)
        def fg(c, t):
            camera(c, 1.08 + 0.06 * ease(prog(lt, 0, cut)), 540, 1000)
            p = default_pose(); p.update(arm_f=0.1, elbow_f=0.2, arm_b=0.1, elbow_b=0.2, look=(0.0, -0.45), brow=1.2,
                                         blink=blink_at(t, 1))
            front_kid(c, 520, 2420, 2.45, 'leo_w', t, p, cry=True)
            lv = light_level(t, fl)
            shade_layer(c, 0.15 if lv > 0.5 else 0.7, '#0B0904')
        cine.frame(ctx, t, bg, fg, blur=6, rim=YEL_RIM, dust=0.15, vig=0.85)
        darken(ctx, 0.97 * out)
        return
    u = lt - cut
    on = u > 0.55
    walkie_close(ctx, t, talk=0.0, led=1.0 if on else 0.0, where='backrooms', static=0.45 if on else 0.0, shake=0.2)
    darken(ctx, 0.72)
    if on:
        glow(ctx, 660, 1040, 160, '#FF3B30', 0.35)
    flash(ctx, u - 0.55, 0.25, 0.08, '#FF3B30')

def sc_voice(ctx, t):
    """the walkie in the dark, Max's whisper crackling out of it. On the last words, the LED dies."""
    lt = t - S[12]
    d = DURS[12]
    talk = 1.0 if lt < d - 0.15 else 0.0
    k = ease(prog(lt, 0, d))
    def bg(b, t):
        camera(b, lerp(1.05, 1.35, k), 560, lerp(1000, 900, k))
        walkie_close(b, t, talk=talk, led=1.0, where='backrooms', static=0.35 + 0.2 * talk, shake=0.25)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.1, vig=0.9)
    darken(ctx, 0.68)
    glow(ctx, 660, 1040, 160, '#FF3B30', 0.3)
    if lt > d + 0.05:
        darken(ctx, 1.0)

def sc_end(ctx, t):
    end_card(ctx, EP, t, 'PART 11?', 'BACKROOMS')

TIMELINE = [
    (0, S[1], sc_recap, 1440),
    (S[1], S[2], sc_lights, 1500),
    (S[2], S[3], sc_door, 1650),
    (S[3], S[4], sc_max_door, 600),
    (S[4], S[5], sc_tv, 1700),
    (S[5], S[6], sc_chalk, 1700),
    (S[6], S[7], sc_read, 1700),
    (S[7], S[8], sc_behind, 1500),
    (S[8], S[9], sc_lie, 360),
    (S[9], S[10], sc_rule, 1500),
    (S[10], S[11], sc_push, 1720),
    (S[11], S[12], sc_alone, 1700),
    (S[12], END + 0.0001, sc_voice, 1720),
    (END, DUR + 1, sc_end, None),
]

# ---------------------------------------------------------------- audio
def room_echo(x, delays=(0.11, 0.23, 0.37), gains=(0.35, 0.22, 0.12)):
    out = np.concatenate([x, np.zeros(int(0.6 * SR))])
    for d, g in zip(delays, gains):
        j = int(d * SR); out[j:j + len(x)] += x * g
    return out

def voice_track():
    voice = np.zeros(int(DUR * SR) + SR * 2)
    def put(x, t0):
        j = int(t0 * SR); n = min(len(x), len(voice) - j); voice[j:j + n] += x[:n]
    for i in range(len(DURS)):
        x = load_audio(HERE / 'vo' / f'l{i:02d}.mp3')
        if i == 12:                                                             # Max, through the walkie
            x = radio_filter(x, 400, 3000) * 0.85
            x = room_echo(x, (0.05, 0.11), (0.08, 0.04))
        else:
            x = room_echo(x, (0.05, 0.11), (0.08, 0.04))
        put(x, S[i])
    return voice[:int(DUR * SR) + SR]

def build_sfx():
    tr = Track(DUR)
    rng = np.random.default_rng(31)
    def hum(t0, d, g=0.05, fade_in=0.2, fade_out=0.05):
        t = tr.t(d)
        tr.add(t0, (np.sin(2 * np.pi * 120 * t) + 0.4 * np.sin(2 * np.pi * 240 * t) + 0.2 * np.sign(np.sin(2 * np.pi * 120 * t)))
               * np.minimum(1, t / fade_in) * np.minimum(1, (d - t) / fade_out), g)
    def clunk(t0, g=0.35):
        t = tr.t(0.25)
        tr.add(t0, np.sin(2 * np.pi * 70 * t) * np.exp(-t * 18) + rng.standard_normal(len(t)) * np.exp(-t * 60) * 0.6, g)
    def thunk(t0, g=0.4, f=55, d=0.3):
        t = tr.t(d)
        tr.add(t0, np.sin(2 * np.pi * f * t) * np.exp(-t * 14) + tr.lowpass(rng.standard_normal(len(t)), 30) * np.exp(-t * 25), g)
    def click(t0, g=0.4, f=1200):
        t = tr.t(0.04)
        tr.add(t0, rng.standard_normal(len(t)) * np.exp(-t * 200) + np.sin(2 * np.pi * f * t) * np.exp(-t * 150), g)
    def noise_bed(t0, d, g, k=6, mod=None):
        t = tr.t(d)
        n = rng.standard_normal(len(t))
        x = n - tr.lowpass(n, k) if k else n
        env = np.minimum(1, t / 0.1) * np.minimum(1, (d - t) / 0.1)
        if mod is not None:
            env = env * mod(t)
        tr.add(t0, x * env, g)
    def tv_murmur(t0, d, g=0.1):
        t = tr.t(d)
        n = tr.lowpass(rng.standard_normal(len(t)), 25)
        syl = 0.5 + 0.5 * np.sin(2 * np.pi * 3.7 * t) * np.sin(2 * np.pi * 1.3 * t + 1)
        tone = np.sin(2 * np.pi * 180 * t + 3 * np.sin(2 * np.pi * 4 * t)) * 0.3
        tr.add(t0, (n * 3 + tone) * syl * np.minimum(1, t / 0.3) * np.minimum(1, (d - t) / 0.3), g)
    def creak(t0, d=0.5, g=0.18, f0=180):
        t = tr.t(d)
        f = f0 + 40 * np.sin(2 * np.pi * 1.3 * t)
        ph = 2 * np.pi * np.cumsum(f) / SR
        tr.add(t0, np.sign(np.sin(ph)) * 0.3 * (0.5 + 0.5 * np.sin(2 * np.pi * 23 * t)) * np.sin(np.pi * t / d), g)
    def rumble(t0, d, g=0.3):
        t = tr.t(d)
        tr.add(t0, tr.lowpass(rng.standard_normal(len(t)), 60) * 6 * np.sin(np.pi * t / d), g)
    def heavy_step(t0, g=0.3):
        thunk(t0, g, 42); creak(t0 + 0.05, 0.35, g * 0.4, 150 + rng.uniform(-30, 30))
    def chalk_scratch(t0, d, g=0.06):
        noise_bed(t0, d, g, k=3, mod=lambda t: (0.5 + 0.5 * np.sin(2 * np.pi * 5 * t)) ** 3)

    tr.drone(0, END, 0.07)
    tr.stinger(0.05, 0.55)
    # line 0: a clock ticking in the upside-down house, then the corridor hum
    for k in np.arange(0.3, S[0] + DURS[0] * 0.5, 1.0):
        click(k, 0.08, 2600)
    hum(S[0] + DURS[0] * 0.5, S[1] - S[0] - DURS[0] * 0.5 + 0.2, 0.05)
    tr.heartbeat(0.3, S[1], bpm=110, gain=0.3)
    # line 1: lights die one by one
    for (i, f) in OFF_ORDER:
        clunk(S[1] + f * DURS[1], 0.4)
    hum(S[1], DURS[1] * 0.62, 0.05, fade_in=0.01, fade_out=0.3)
    hum(S[1] + DURS[1] * 0.62, S[7] - S[1] - DURS[1] * 0.62, 0.02, fade_in=0.3)     # only one light left, faint buzz
    # line 2: the door
    tr.stinger(S[2] + 0.1, 0.5)
    tr.stinger(S[2] + (DURS[2] + 0.15) * 0.42, 0.35)
    # line 3/4: TV murmur behind the door
    tv_murmur(S[3] + 0.6, S[5] - S[3] - 0.4, 0.12)
    # line 5/6: chalk dust, reading
    chalk_scratch(S[5] + 0.3, DURS[5] * 0.6, 0.05)
    tr.stinger(S[6] + 0.05, 0.6)
    tr.heartbeat(S[5], S[7] - S[5], bpm=92, gain=0.3)
    # line 7: the humming comes back, lights dying toward us, footsteps
    hum(S[7], S[10] - S[7], 0.07, fade_in=2.0, fade_out=0.4)
    for k in np.arange(S[7] + DURS[7] * 0.25, S[8], 0.55):
        clunk(k, 0.25 + 0.15 * (k - S[7]) / DURS[7])
    for k in np.arange(S[7] + DURS[7] * 0.4, S[10], 0.85):
        heavy_step(k, 0.18 + 0.12 * (k - S[7]) / (S[10] - S[7]))
    tr.heartbeat(S[7], S[10] - S[7], bpm=124, gain=0.45)
    # line 9: three squeezes
    for f in SQ_L:
        noise_bed(S[9] + f * DURS[9], 0.12, 0.12, k=8)
    # line 10: door opens (warm room tone), slam, the wall grinds shut
    dp = DURS[10] + 0.3
    creak(S[10] + 0.15, 0.6, 0.22, 140)
    tv_murmur(S[10] + 0.25, dp * 0.42 - 0.3, 0.2)
    thunk(S[10] + dp * 0.42, 0.9, 48, 0.6)
    tr.stinger(S[10] + dp * 0.42 + 0.02, 0.8)
    rumble(S[10] + dp * 0.55, dp * 0.4, 0.4)
    # line 11: last light out, then the walkie clicks on
    tr.power_down(S[11] + (DURS[11] + 0.25) * 0.52 * 0.45, 0.35)
    ton = S[11] + (DURS[11] + 0.25) * 0.52 + 0.55
    click(ton, 0.5, 900)
    noise_bed(ton, END - ton, 0.03, k=0)
    tr.heartbeat(ton, END - ton, bpm=100, gain=0.35)
    tr.stinger(S[12] + DURS[12] * 0.55, 0.9)
    click(S[12] + DURS[12] + 0.05, 0.4, 900)
    tr.stinger(END - 0.05, 1.0)
    return tr.buf

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'video'
    OUT.mkdir(exist_ok=True)
    if mode == 'stills':
        ts = [float(x) for x in sys.argv[2:]] or [round(s + 0.3, 1) for s in S] + [round(s + DURS[i] * 0.8, 1) for i, s in enumerate(S)] + [END + 1.2]
        render_stills(EP, TIMELINE, sorted(set(ts)), OUT / 'stills', end_fn=sc_end)
        print('stills ->', OUT / 'stills', 'dur', round(EP.dur, 2), [round(s, 2) for s in S])
    else:
        render_video(EP, TIMELINE, OUT / 'video_silent.mp4', end_fn=sc_end)
        mix_audio(voice_track(), build_sfx(), OUT / 'mix.wav')
        mux(OUT / 'video_silent.mp4', OUT / 'mix.wav', OUT / 'final.mp4')
        print('final ->', OUT / 'final.mp4', round(EP.dur, 2), 's')
