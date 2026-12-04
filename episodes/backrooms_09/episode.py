"""Backrooms — Part 9: "Home, Upside Down" (cinematic 2.5D).

Usage (from the repo root, after tools/setup.sh):
  python3 episodes/backrooms_09/episode.py stills      # QA frames -> out/stills
  python3 episodes/backrooms_09/episode.py video       # full render + audio mix -> out/final.mp4

Narrator: Leo (12), first person, voice Callum. Line 0 is the one-sentence recap for new viewers (channel rule).
Picks up right after Part 8 (the Echo learned "Pancakes. You burned them."). Lines 2 and 7 are Max (Callum take,
rubberband pitch=1.5 formant=shifted, already applied). Line 11 is Mom, for real, inside the house (pitch 1.33,
heavily muffled through the wall). Line 13 is the Echo answering her in Leo's own voice (plain Callum take + l13b,
a pitch-0.96 twin layered a few ms late, muffled through the wall) -- almost right.
New password (silent, the Echo can't learn it): Leo squeezes Max's hand three times, Max squeezes back twice.
Series outline Part 9: through a crack they see their own living room, upside down. Rex falls "up" into it.
New pieces live in this file: crack_pts, crack_wall (frontal yellow wall with a narrow glowing crack), upside_room
(the Part 1 living room rotated 180 degrees, with extras drawn in room coordinates), pov_crack (looking through the
crack: the room framed by the dark jagged edges), squeeze hands close-up, warm_stripe (crack light across a face).
"""
import json, math, sys, random
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'engine'))
import numpy as np
import cairo
from engine import *
from back_sets import *
from engine import _darken
from cine import Episode, Cine, end_card, vignette, render_stills, render_video, load_audio, mix_audio, mux
from sfx import Track, SR

OUT = HERE / 'out'
DURS = json.load(open(HERE / 'vo' / 'durs.json'))
TEXT = ["My little brother and I are lost in the Backrooms, and something here copies everything we say.",
        "We ran until the humming faded.",
        '"Leo... it knows pancakes now."',
        "So we made a password it could never hear. Three squeezes from me. Two back from him.",
        "Then Max pointed at the wall. A crack, with warm light coming through.",
        "I looked in. It was our living room.",
        "Our couch. Our lamp. Our family photo. All of it upside down.",
        '"Leo, it\'s home! Can we go through?"',
        "Max pushed Rex through the crack. Rex didn't fall down. He fell up.",
        "Then a long shadow slid across the wallpaper. Something tall, bending to fit.",
        "It wasn't chasing us anymore. It was in our house.",
        '"Boys? Is that you?"',
        "And it answered. In my voice.",
        '"Yeah, Mom. We\'re home."']
EP = Episode(TEXT, DURS, gaps={0: 0.15, 1: 0.2, 2: 0.2, 3: 0.2, 4: 0.2, 5: 0.15, 6: 0.2, 7: 0.15, 8: 0.25,
                               9: 0.2, 10: 0.45, 11: 0.35, 12: 0.3})
S, DURS, END, DUR = EP.S, EP.durs, EP.end, EP.dur
cine = Cine()
YEL_RIM = ('#FFF2B0', 0.35, -5, -4)
WARM_RIM = ('#FFC77A', 0.45, 6, -3)
FAR_Z = 7.6
CRACK_CX = 540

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

def warm_stripe(c, x, w, a=0.55, col=(1.0, 0.78, 0.45)):
    """the thin vertical blade of warm light from the crack, laid over whatever is already drawn in layer c"""
    g = cairo.LinearGradient(x - w, 0, x + w, 0)
    g.add_color_stop_rgba(0, *col, 0); g.add_color_stop_rgba(0.5, *col, a); g.add_color_stop_rgba(1, *col, 0)
    c.save(); c.set_operator(cairo.OPERATOR_ATOP); c.rectangle(0, 0, W, H); c.set_source(g); c.fill(); c.restore()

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

# ---------------------------------------------------------------- the crack + the upside-down living room
def crack_pts(cx, y0, y1, wmax, seed=7, n=26):
    """jagged vertical crack polygon (left edge down, right edge back up), widest in the middle"""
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

def crack_wall(ctx, t, glow_amt=1.0, wmax=46, y0=430, y1=1345, flicker=0.0, inner_dark=0.0):
    """the frontal yellow wall with a narrow crack; warm lamplight from home leaks through it"""
    backrooms_wall(ctx, t, flicker=flicker, stain=True)
    pts = crack_pts(CRACK_CX, y0, y1, wmax)
    poly(ctx, pts); setc(ctx, '#FFD99A'); ctx.fill()
    poly(ctx, pts); setc(ctx, '#2A1A0E', inner_dark); ctx.fill()
    ctx.save(); ctx.set_line_width(5); setc(ctx, '#7A6428', 0.8); poly(ctx, pts); ctx.stroke(); ctx.restore()
    if glow_amt > 0:
        for (yy, r, a) in ((700, 380, 0.35), (1000, 420, 0.4), (1250, 300, 0.3)):
            glow(ctx, CRACK_CX, yy, r, '#FFB867', a * glow_amt)
        g = cairo.RadialGradient(CRACK_CX, 1400, 10, CRACK_CX, 1400, 420)       # warm spill on the carpet
        g.add_color_stop_rgba(0, 1, 0.75, 0.4, 0.45 * glow_amt); g.add_color_stop_rgba(1, 1, 0.75, 0.4, 0)
        ctx.rectangle(0, 1340, W, 600); ctx.set_source(g); ctx.fill()
    return pts

def upside_room(ctx, t, extra=None, lamp_off=0.0, hall_light=0.0, behind=None):
    """the living room from Part 1, rotated 180 degrees. extra(ctx, t) draws in ROOM coordinates (floor at y>1200)."""
    ctx.save()
    ctx.translate(W / 2, H / 2); ctx.rotate(math.pi); ctx.translate(-W / 2, -H / 2)
    living_room(ctx, t, couch=False)
    if behind:
        behind(ctx, t)                                                         # on the wallpaper, behind the couch
    draw_couch(ctx)
    if hall_light > 0:                                                         # a door opened somewhere off to the side
        g = cairo.LinearGradient(W, 0, W - 700, 0)
        g.add_color_stop_rgba(0, 1, 0.85, 0.55, 0.45 * hall_light); g.add_color_stop_rgba(1, 1, 0.85, 0.55, 0)
        poly(ctx, [(W, 1150), (W, 1920), (W - 650, 1920), (W - 260, 1150)]); ctx.set_source(g); ctx.fill()
    if extra:
        extra(ctx, t)
    if lamp_off > 0:
        setc(ctx, '#0A0704', 0.8 * lamp_off); ctx.rectangle(-W, -H, 3 * W, 3 * H); ctx.fill()
    ctx.restore()

def pov_hole(cx=540, cy=930, rx=410, ry=800, seed=11, n=64):
    """the crack seen from an inch away: a tall ragged opening with sharp splinters along its edge"""
    rng = random.Random(seed)
    ph1, ph2 = rng.uniform(0, 6), rng.uniform(0, 6)
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        r = 1 + 0.07 * math.sin(3 * a + ph1) + 0.05 * math.sin(7 * a + ph2) + (rng.uniform(-0.09, 0.04) if i % 2 else rng.uniform(0.0, 0.05))
        pts.append((cx + math.cos(a) * rx * r, cy + math.sin(a) * ry * r))
    return pts

POV_PTS = pov_hole()

def pov_crack(ctx, t, room_fn, cam=(1.0, 540, 960), blur=2, wall_light=1.0):
    """looking through the crack from right up close: the room (blurred a touch, far), the jagged edges dark and near"""
    def bg(b, t):
        z, cx, cy = cam
        camera(b, z, cx, cy)
        room_fn(b, t)
    def fg(c, t):
        c.save()
        c.push_group()
        vgrad(c, 0, 0, W, H, '#4F4320', '#3A3016')
        for k in range(0, W + 120, 120):
            setc(c, '#2E2610', 0.35); c.rectangle(k, 0, 40, H); c.fill()
        c.set_operator(cairo.OPERATOR_CLEAR); poly(c, POV_PTS); c.fill()
        c.set_operator(cairo.OPERATOR_OVER)
        c.set_line_width(26); setc(c, '#C9A766', 0.9 * wall_light); poly(c, POV_PTS); c.stroke()   # lit broken edge
        c.set_line_width(8); setc(c, '#FFE2AA', 0.7 * wall_light); poly(c, POV_PTS); c.stroke()
        c.pop_group_to_source(); c.paint()
        c.restore()
    cine.frame(ctx, t, bg, fg, blur=blur, rim=None, shade=False, dust=0.25, vig=0.85)

def room_cam(k_list, lt):
    """piecewise camera keyframes [(time, zoom, cx, cy), ...] eased between"""
    if lt <= k_list[0][0]:
        return k_list[0][1:]
    for a, b in zip(k_list, k_list[1:]):
        if lt <= b[0]:
            u = ease((lt - a[0]) / (b[0] - a[0]))
            return tuple(lerp(a[i], b[i], u) for i in (1, 2, 3))
    return k_list[-1][1:]

def rex_fall(lt, t0, d=0.9):
    """Rex pushed in at room (540, 930) falls 'down' in room coords onto the rug -- 'up' on screen. returns x, y, s, rot"""
    u = clamp((lt - t0) / d)
    y = lerp(930, 1530, u * u)
    if u >= 1:                                                                 # little bounce
        b = lt - t0 - d
        y = 1530 - 60 * abs(math.sin(b * 9)) * math.exp(-b * 5)
    s = lerp(2.2, 1.25, u)
    rot = lerp(-1.2, 0.0, ease(u)) + (0.15 * math.sin((lt - t0 - d) * 9) * math.exp(-(lt - t0 - d) * 5) if u >= 1 else 0)
    return lerp(560, 640, u), y, s, rot

def rex_on_rug(c, t):
    draw_rex(c, 640, 1530, 1.25, rot=0.0)

# ---------------------------------------------------------------- scenes
def sc_recap(ctx, t):
    """the yellow corridor: the brothers frozen hand in hand; far behind them, a tall thin shape tilting its head"""
    lt = t - S[0]
    d = DURS[0] + 0.15
    h = Hall()
    if lt < d * 0.55:
        k = ease(prog(lt, 0, d * 0.55))
        z = lerp(1.0, 1.1, k)
        def bg(b, t):
            camera(b, z, 540, 860)
            backrooms_hall(b, t, hall=h, flicker=0.05)
            fx, fy = h.feet(1.0, 8.0)
            s_ = h.scale(8.0) * 1.7
            b.push_group(); draw_echo(b, fx, fy, 0.8 * s_, facing=0, head_drop=0.5 + 0.3 * k, arm_sway=0.04, soft=True)
            b.pop_group_to_source(); b.paint_with_alpha(0.85)
        def fg(c, t):
            camera(c, z, 540, 860)
            holding_pair(c, h, t, Z=2.6, look_l=(0.0, -0.3), look_m=(0.0, -0.3), dx=-0.45)
        cine.frame(ctx, t, bg, fg, blur=2, rim=YEL_RIM, dust=0.35, vig=0.75)
    else:
        u = lt - d * 0.55
        k = ease(prog(u, 0, d * 0.45))
        fx, fy = h.feet(0.1, 9.5)
        z = lerp(3.4, 3.9, k)
        def bg(b, t):
            camera(b, z, fx, fy - 150)
            backrooms_hall(b, t, hall=h, flicker=0.12)
            s_ = h.scale(9.5) * 1.7
            draw_echo(b, fx, fy, 0.8 * s_, facing=0, head_drop=0.8 + 0.25 * math.sin(u * 1.5), arm_sway=0.04, soft=True)
        cine.frame(ctx, t, bg, None, blur=1, dust=0.2, vig=0.9)
        flash(ctx, u, 0.25, 0.1)

def sc_run(ctx, t):
    """side tracking shot: Leo drags Max by the hand down the corridor, slowing down at the end"""
    lt = t - S[1]
    d = DURS[1] + 0.2
    slow = ease(prog(lt, d * 0.5, d))
    sx, sy = shake_offset(t, 3 * (1 - slow))
    off = 760 * (lt - 0.5 * slow * (lt - d * 0.5)) + 1200
    def bg(b, t):
        camera(b, 1.0, 540, 960, sx, sy)
        scroll_wall(b, t, off=off)
    def fg(c, t):
        camera(c, 1.0, 540, 1100, sx, sy)
        ph_m = t * lerp(12, 7, slow) + 1.2
        ph_l = t * lerp(11, 6, slow)
        pm = walk_pose(ph_m, run=slow < 0.5); pm['lean'] = 0.12 * (1 - slow)
        pm.update(arm_f=1.2, elbow_f=0.0, look=(1, -0.1), brow=1.0, blink=0.0, mouth=0.35)
        mp = draw_character(c, 330, 1790, 1.05, 'max_w', pm, facing=1)
        pl = walk_pose(ph_l, run=slow < 0.5); pl['lean'] = 0.2 * (1 - slow)
        pl.update(arm_b=-0.9, elbow_b=-0.2, look=(-1 if lt > d * 0.55 else 1, -0.05), brow=1.0, blink=0.0, mouth=0.4)
        lp = draw_character(c, 640, 1800, 1.3, 'leo_w', pl, facing=1)
        a, b2 = mp['hand_f'], lp['hand_b']
        thick_line(c, a, b2, 26, LOOKS['leo_w']['skin'])
        setc(c, LOOKS['leo_w']['skin']); circle(c, b2[0], b2[1], 20); c.fill()
        setc(c, LOOKS['max_w']['skin']); circle(c, a[0], a[1], 15); c.fill()
    cine.frame(ctx, t, bg, fg, blur=3, rim=YEL_RIM, dust=0.35, vig=0.6)

def sc_whisper(ctx, t):
    """Max close, out of breath and crying, whispering"""
    lt = t - S[2]
    d = DURS[2]
    h = Hall()
    def bg(b, t):
        camera(b, 1.5, 540, 760)
        backrooms_hall(b, t, hall=h, dark=0.15)
    def fg(c, t):
        camera(c, 1.03 + 0.05 * ease(prog(lt, 0, d + 0.2)), 540, 1000)
        p = max_pose(t, talk=lt < d - 0.1, look=(-0.35, -0.3))
        p['tilt'] = 0.015 * math.sin(t * 17)
        front_kid(c, 560, 2380, 2.45, 'max_w', t, p, cry=True)
        shade_layer(c, 0.06)
    cine.frame(ctx, t, bg, fg, blur=6, rim=YEL_RIM, dust=0.2, vig=0.8)

SQ_L = (0.47, 0.54, 0.61)          # Leo's three squeezes (fraction of line 3)
SQ_M = (0.82, 0.89)                # Max's two

def squeeze(lt, d, times, w=0.06):
    v = 0.0
    for f in times:
        x = (lt - f * d) / w
        if -1 < x < 1.5:
            v = max(v, math.exp(-x * x * 2.2))
    return v

def sc_password(ctx, t):
    """two-shot: Leo leans to Max and whispers; then the hands close-up -- three squeezes, two back"""
    lt = t - S[3]
    d = DURS[3]
    cut = d * 0.4
    if lt < cut:
        h = Hall()
        k = ease(prog(lt, 0, cut))
        def bg(b, t):
            camera(b, 1.15 + 0.08 * k, 540, 820)
            backrooms_hall(b, t, hall=h, dark=0.12)
        def fg(c, t):
            camera(c, 1.15 + 0.08 * k, 540, 820)
            fl = h.feet(-0.42, 2.6); fm = h.feet(0.3, 2.6)
            sl = h.scale(2.6) * 1.7; sm = sl * 0.82
            pm = max_pose(t, look=(-0.6, -0.4)); pm.update(arm_b=0.75, elbow_b=-0.1)
            draw_character(c, fm[0], fm[1], sm, 'max_w', pm, facing=0)
            pl = default_pose(); pl.update(arm_f=0.55, elbow_f=0.15, arm_b=0.12, elbow_b=0.2, look=(0.8, 0.35), brow=0.6,
                                           tilt=0.12, blink=blink_at(t, 1), mouth=0.25 * talk_at(t, True))
            draw_character(c, fl[0], fl[1], sl, 'leo_w', pl, facing=0)
            _, hr = front_hands(fl[0], fl[1], sl, pl)
            hlm, _ = front_hands(fm[0], fm[1], sm, pm)
            jx, jy = (hr[0] + hlm[0]) / 2, (hr[1] + hlm[1]) / 2
            thick_line(c, hr, (jx, jy), 30 * sl, LOOKS['leo_w']['skin'])
            setc(c, LOOKS['max_w']['skin']); circle(c, hlm[0], hlm[1], 16 * sm); c.fill()
            setc(c, LOOKS['leo_w']['skin']); circle(c, jx, jy, 21 * sl); c.fill()
        cine.frame(ctx, t, bg, fg, blur=2, rim=YEL_RIM, dust=0.3, vig=0.75)
        return
    sl_ = squeeze(lt, d, SQ_L)
    sm_ = squeeze(lt, d, SQ_M)
    def bg(b, t):
        vgrad(b, 0, 0, W, H, '#6B5A26', '#2E260F')
        glow(b, 540, 600, 800, '#FFF3C0', 0.25)
    def fg(c, t):
        camera(c, 1.45 + 0.06 * ease(prog(lt, cut, d)), 560, 1010)
        lk, mk = LOOKS['leo_w'], LOOKS['max_w']
        # Max's small hand from the right, palm in, fingers curling back over Leo's when he squeezes
        mx, my = 640, 1000
        thick_line(c, (W + 200, 1260), (mx + 90, my + 30), 120, mk['jacket'])
        setc(c, mk['jacket_dark']); ellipse(c, mx + 100, my + 32, 40, 62); c.fill()
        setc(c, mk['skin']); ellipse(c, mx, my, 78 - 6 * sm_, 62); c.fill()
        # Leo's hand from the left, wrapped around it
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
        for j in range(3):                                                       # Max's fingertips curling over Leo's knuckles
            fx = mx - 70 - j * 40
            L = 30 + 55 * sm_
            setc(c, _darken(mk['skin'], 0.85)); rrect(c, fx - 13, ly + 52 - L * 0.2, 28, L + 4, 13); c.fill()
            setc(c, mk['skin']); rrect(c, fx - 12, ly + 52 - L * 0.2, 25, L, 12); c.fill()
        shade_layer(c, 0.18, '#120E04')
        for (v, col) in ((sl_, '#FFE7A0'), (sm_, '#FFC0A0')):                  # a soft pulse of light on each squeeze
            if v > 0.05:
                c.save(); c.set_operator(cairo.OPERATOR_ATOP)
                glow(c, 560, 1000, 340, col, 0.35 * v); c.restore()
    cine.frame(ctx, t, bg, fg, blur=1, rim=YEL_RIM, dust=0.15, vig=0.85)
    flash(ctx, lt - cut, 0.3, 0.08, '#000000')

def sc_crack(ctx, t):
    """the wall: Max (left) points; Leo (right) turns. Between them a narrow crack glows with lamplight"""
    lt = t - S[4]
    d = DURS[4] + 0.2
    k = ease(prog(lt, 0, d))
    z = lerp(1.0, 1.12, k)
    point = ease(prog(lt, 0.1, 0.6))
    reveal = ease(prog(lt, d * 0.35, d * 0.7))
    def bg(b, t):
        camera(b, z, 540, 1000)
        crack_wall(b, t, glow_amt=0.35 + 0.65 * reveal)
    def fg(c, t):
        camera(c, z, 540, 1000)
        pm = default_pose(); pm.update(arm_f=lerp(0.1, 2.05, point), elbow_f=lerp(0.2, 0.0, point), look=(1, -0.25), brow=1.0,
                                       blink=blink_at(t, 3))
        draw_character(c, 230, 1790, 1.05, 'max_w', pm, facing=1)
        turn = lt > d * 0.3
        pl = default_pose(); pl.update(arm_f=0.1, elbow_f=0.25, look=(1, -0.3) if turn else (1, 0.0), brow=1.0, blink=blink_at(t, 1))
        draw_character(c, 860, 1800, 1.3, 'leo_w', pl, facing=-1 if turn else 1)
        warm_stripe(c, CRACK_CX, 220, 0.18 * reveal)
    cine.frame(ctx, t, bg, fg, blur=2, rim=YEL_RIM, dust=0.3, vig=0.7)

def sc_look(ctx, t):
    """Leo's face pressed close to the crack: a single blade of warm light across one eye"""
    lt = t - S[5]
    d = DURS[5] + 0.15
    k = ease(prog(lt, 0, d))
    def bg(b, t):
        camera(b, 2.2, CRACK_CX - 120, 900)
        crack_wall(b, t)
        darken(b, 0.35)
    def fg(c, t):
        camera(c, lerp(1.05, 1.2, k), 540, 1000)
        p = default_pose(); p.update(arm_f=0.1, elbow_f=0.2, arm_b=0.1, elbow_b=0.2, look=(0.05, -0.05), brow=lerp(0.6, 1.2, k),
                                     blink=0.0)
        front_kid(c, 470, 2450, 2.45, 'leo_w', t, p)
        shade_layer(c, 0.3, '#0B0904')
        warm_stripe(c, 400 + 10 * math.sin(t * 0.8), 70, 0.75)
    cine.frame(ctx, t, bg, fg, blur=6, rim=WARM_RIM, dust=0.2, vig=0.85)

ROOM_KEYS = None

def sc_room(ctx, t):
    """POV through the crack: home -- couch, lamp, family photo -- all hanging upside down"""
    lt = t - S[6]
    d = DURS[6]
    keys = [(0.0, 1.35, 520, 820), (d * 0.18, 1.35, 520, 800), (d * 0.3, 1.45, 170, 1120), (d * 0.42, 1.45, 170, 1150),
            (d * 0.54, 1.6, 520, 1260), (d * 0.66, 1.6, 520, 1270), (d * 0.9, 0.95, 540, 960), (d + 1, 0.95, 540, 960)]
    pov_crack(ctx, t, lambda b, t: upside_room(b, t), cam=room_cam(keys, lt))

def sc_max_home(ctx, t):
    """Max at the crack, lit warm, tears and a hopeful grin"""
    lt = t - S[7]
    d = DURS[7]
    def bg(b, t):
        camera(b, 2.2, CRACK_CX + 140, 900)
        crack_wall(b, t)
        darken(b, 0.35)
    def fg(c, t):
        camera(c, 1.05 + 0.05 * ease(prog(lt, 0, d)), 540, 1000)
        p = max_pose(t, talk=lt < d - 0.1, look=(-0.1, -0.2), brow=0.2)
        front_kid(c, 600, 2380, 2.45, 'max_w', t, p, cry=True)
        shade_layer(c, 0.28, '#0B0904')
        warm_stripe(c, 640, 90, 0.75)
    cine.frame(ctx, t, bg, fg, blur=6, rim=WARM_RIM, dust=0.2, vig=0.85)

def sc_rex(ctx, t):
    """Max feeds Rex into the crack... then POV: Rex drops the wrong way and lands on the (upside-down) floor"""
    lt = t - S[8]
    d = DURS[8]
    cut = d * 0.38
    if lt < cut:
        u = ease(prog(lt, 0.1, cut - 0.1))
        def bg(b, t):
            camera(b, 1.8, CRACK_CX, 980)
            crack_wall(b, t)
        def fg(c, t):
            camera(c, 1.8, CRACK_CX, 980)
            rx = lerp(CRACK_CX - 120, CRACK_CX - 10, u)
            c.save(); c.push_group()
            draw_rex(c, rx, 990, 0.9, rot=-1.35)
            c.pop_group_to_source(); c.paint_with_alpha(1 - ease(prog(u, 0.75, 1.0)))
            c.restore()
            mk = LOOKS['max_w']                                                  # Max's small hand pushing it in
            hx = rx - 60
            thick_line(c, (hx - 400, 1180), (hx - 30, 1010), 70, mk['jacket'])
            setc(c, mk['skin']); ellipse(c, hx, 995, 42, 34); c.fill()
            for j in range(3):
                setc(c, _darken(mk['skin'], 0.88)); rrect(c, hx + 10, 965 + j * 20, 52, 17, 8); c.fill()
            warm_stripe(c, CRACK_CX, 60, 0.4)
        cine.frame(ctx, t, bg, fg, blur=2, rim=WARM_RIM, dust=0.25, vig=0.8)
        return
    u = lt - cut
    def extra(c, t):
        x, y, s, rot = rex_fall(u, 0.35, 0.9)
        if u > 0.35:
            draw_rex(c, x, y, s, rot=rot)
    pov_crack(ctx, t, lambda b, t: upside_room(b, t, extra), cam=(1.15, 540, 760))
    flash(ctx, u, 0.25, 0.08, '#000000')

def sc_shadow(ctx, t):
    """POV: a long thin shadow slides across the upside-down wallpaper, its head folded against the ceiling"""
    lt = t - S[9]
    d = DURS[9]
    sx = lerp(1350, -260, ease(prog(lt, 0.2, d)))
    fl = light_level(t, 0.35) if lt > d * 0.5 else 1.0
    def behind(c, t):
        c.save(); c.push_group()
        c.translate(sx, 1190); c.transform(cairo.Matrix(1, 0, 0.25, 1, 0, 0)); c.translate(-sx, -1190)
        draw_echo(c, sx, 1190, 0.82, facing=-1, ph=lt * 2.2, hunch=1.05, head_drop=1.0, arm_sway=0.04, col='#2A1E10', soft=True)
        c.pop_group_to_source(); c.paint_with_alpha(0.7)
        c.restore()
    def extra(c, t):
        rex_on_rug(c, t)
        if fl < 0.5:
            setc(c, '#0A0704', 0.45); c.rectangle(-W, -H, 3 * W, 3 * H); c.fill()
    k = ease(prog(lt, 0, d))
    pov_crack(ctx, t, lambda b, t: upside_room(b, t, extra, behind=behind), cam=(lerp(1.05, 1.15, k), 540, lerp(960, 1080, k)))

def sc_pass(ctx, t):
    """POV: then the thing itself walks through the room -- upside down to us, its feet on what is our ceiling"""
    lt = t - S[10]
    d = DURS[10] + 0.45
    ex = lerp(1500, -350, prog(lt, 0.0, d))
    def extra(c, t):
        rex_on_rug(c, t)
        draw_echo(c, ex, 1500, 0.75, facing=-1, ph=lt * 2.6, hunch=0.35, head_drop=0.6, arm_sway=0.03, soft=True)
    pov_crack(ctx, t, lambda b, t: upside_room(b, t, extra), cam=(1.0, 540, 960))

def sc_mom(ctx, t):
    """POV: it stops dead. A door opens somewhere in the house -- light spills -- Mom calls out"""
    lt = t - S[11]
    d = DURS[11] + 0.35
    hl = ease(prog(lt, 0.0, 0.6))
    def extra(c, t):
        rex_on_rug(c, t)
        draw_echo(c, 480, 1500, 0.62, facing=0, ph=0.0, hunch=1.0, head_drop=lerp(0.9, 0.3, ease(prog(lt, 0.4, d))),
                  arm_sway=0.02, soft=True)
    pov_crack(ctx, t, lambda b, t: upside_room(b, t, extra, hall_light=hl), cam=(1.05, 560, 960))

def sc_leo_froze(ctx, t):
    """Leo at the crack, frozen; Max's hand clutching his sleeve"""
    lt = t - S[12]
    d = DURS[12] + 0.3
    k = ease(prog(lt, 0, d))
    def bg(b, t):
        camera(b, 2.2, CRACK_CX - 120, 900)
        crack_wall(b, t)
        darken(b, 0.45)
    def fg(c, t):
        camera(c, lerp(1.1, 1.25, k), 540, 1000)
        p = default_pose(); p.update(arm_f=0.1, elbow_f=0.2, arm_b=0.1, elbow_b=0.2, look=(0.0, -0.05), brow=1.3, blink=0.0)
        front_kid(c, 470, 2450, 2.45, 'leo_w', t, p)
        shade_layer(c, 0.35, '#0B0904')
        warm_stripe(c, 400, 70, 0.7)
    cine.frame(ctx, t, bg, fg, blur=6, rim=WARM_RIM, dust=0.15, vig=0.9)

def sc_answer(ctx, t):
    """POV: it straightens, turns toward the light and walks off. The lamp dies. Black."""
    lt = t - S[13]
    d = DURS[13]
    go = ease(prog(lt, 0.2, d + 0.2))
    ex = lerp(480, -450, go)
    def extra(c, t):
        rex_on_rug(c, t)
        draw_echo(c, ex, 1500, 0.75, facing=-1, ph=lt * 2.4, hunch=0.3, head_drop=0.4, arm_sway=0.02, soft=True)
    off = ease(prog(lt, d * 0.75, d + 0.15))
    pov_crack(ctx, t, lambda b, t: upside_room(b, t, extra, hall_light=1.0 - off, lamp_off=off), cam=(1.05, 560, 960),
              wall_light=1 - off)
    darken(ctx, off * 0.85)
    if lt > d + 0.05:
        darken(ctx, 1.0)

def sc_end(ctx, t):
    end_card(ctx, EP, t, 'PART 10?', 'BACKROOMS')

POV_CAP = 1760
TIMELINE = [
    (0, S[1], sc_recap, 1440),
    (S[1], S[2], sc_run, 1500),
    (S[2], S[3], sc_whisper, 600),
    (S[3], S[4], sc_password, 1500),
    (S[4], S[5], sc_crack, 300),
    (S[5], S[6], sc_look, 600),
    (S[6], S[7], sc_room, POV_CAP),
    (S[7], S[8], sc_max_home, 600),
    (S[8], S[9], sc_rex, POV_CAP),
    (S[9], S[10], sc_shadow, POV_CAP),
    (S[10], S[11], sc_pass, POV_CAP),
    (S[11], S[12], sc_mom, POV_CAP),
    (S[12], S[13], sc_leo_froze, 600),
    (S[13], END + 0.0001, sc_answer, POV_CAP),
    (END, DUR + 1, sc_end, None),
]

# ---------------------------------------------------------------- audio
def room_echo(x, delays=(0.11, 0.23, 0.37), gains=(0.35, 0.22, 0.12)):
    out = np.concatenate([x, np.zeros(int(0.6 * SR))])
    for d, g in zip(delays, gains):
        j = int(d * SR); out[j:j + len(x)] += x * g
    return out

def muffle(x, cut=3000, keep=0.25):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X[f > cut] *= keep
    return np.fft.irfft(X, len(x))

def voice_track():
    voice = np.zeros(int(DUR * SR) + SR * 2)
    def put(x, t0):
        j = int(t0 * SR); n = min(len(x), len(voice) - j); voice[j:j + n] += x[:n]
    for i in range(len(DURS)):
        x = load_audio(HERE / 'vo' / f'l{i:02d}.mp3')
        if i == 11:                                                             # Mom, through the wall, somewhere in the house
            x = room_echo(muffle(x, 1400, 0.12) * 0.75, (0.09, 0.2), (0.3, 0.15))
        elif i == 13:                                                           # the Echo, in Leo's voice, through the wall
            x = room_echo(muffle(x, 1800, 0.15) * 0.8, (0.08, 0.19), (0.3, 0.15))
            y = load_audio(HERE / 'vo' / 'l13b.mp3')
            y = room_echo(muffle(y, 1600, 0.12) * 0.45, (0.1, 0.22), (0.25, 0.12))
            put(y, S[i] + 0.03)
        else:
            x = room_echo(x, (0.05, 0.11), (0.08, 0.04))
        put(x, S[i])
    return voice[:int(DUR * SR) + SR]

def build_sfx():
    tr = Track(DUR)
    rng = np.random.default_rng(29)
    def hum(t0, d, g=0.05, fade_out=0.05):
        t = tr.t(d)
        tr.add(t0, (np.sin(2 * np.pi * 120 * t) + 0.4 * np.sin(2 * np.pi * 240 * t) + 0.2 * np.sign(np.sin(2 * np.pi * 120 * t)))
               * np.minimum(1, t / 0.2) * np.minimum(1, (d - t) / fade_out), g)
    def click(t0, g=0.4, f=1200):
        t = tr.t(0.04)
        tr.add(t0, rng.standard_normal(len(t)) * np.exp(-t * 200) + np.sin(2 * np.pi * f * t) * np.exp(-t * 150), g)
    def thunk(t0, g=0.4, f=55):
        t = tr.t(0.3)
        tr.add(t0, np.sin(2 * np.pi * f * t) * np.exp(-t * 14) + tr.lowpass(rng.standard_normal(len(t)), 30) * np.exp(-t * 25), g)
    def tick(t0, g=0.12):
        t = tr.t(0.03)
        tr.add(t0, np.sin(2 * np.pi * 2600 * t) * np.exp(-t * 300) + rng.standard_normal(len(t)) * np.exp(-t * 400) * 0.3, g)
    def squeeze_snd(t0, g=0.12):
        t = tr.t(0.12)
        n = rng.standard_normal(len(t))
        tr.add(t0, tr.lowpass(n, 8) * np.sin(np.pi * t / 0.12), g)
    def creak(t0, d=0.5, g=0.18, f0=180):
        t = tr.t(d)
        f = f0 + 40 * np.sin(2 * np.pi * 1.3 * t)
        ph = 2 * np.pi * np.cumsum(f) / SR
        tr.add(t0, np.sign(np.sin(ph)) * 0.3 * (0.5 + 0.5 * np.sin(2 * np.pi * 23 * t)) * np.sin(np.pi * t / d), g)
    def heavy_step(t0, g=0.3):
        thunk(t0, g, 42); creak(t0 + 0.05, 0.35, g * 0.4, 150 + rng.uniform(-30, 30))
    def breath(t0, d, g=0.08, rate=1.6):
        t = tr.t(d)
        n = rng.standard_normal(len(t)); hp = n - tr.lowpass(n, 6)
        tr.add(t0, hp * (0.5 + 0.5 * np.sin(2 * np.pi * rate * t)) ** 4, g)
    HOME_T = S[6]
    tr.drone(0, END, 0.07)
    tr.stinger(0.05, 0.55)
    hum(0, S[2] + 0.3, 0.06, fade_out=1.6)                                      # the humming fades as they run
    tr.steps(S[1], DURS[1] * 0.8, every=0.17, gain=0.3)
    tr.heartbeat(0.2, S[3], bpm=128, gain=0.4)
    breath(S[1] + DURS[1] * 0.6, S[3] - S[1], 0.1, 1.2)
    for f in SQ_L:
        squeeze_snd(S[3] + f * DURS[3], 0.16)
    for f in SQ_M:
        squeeze_snd(S[3] + f * DURS[3], 0.13)
    tr.heartbeat(S[3], S[4] - S[3], bpm=96, gain=0.3)
    tr.stinger(S[4] + DURS[4] * 0.4, 0.35)
    # home: a clock ticking on the other side of the wall
    for k in np.arange(S[4] + DURS[4] * 0.4, S[13] + DURS[13] * 0.8, 1.0):
        tick(k, 0.1 if k < HOME_T else 0.14)
    tr.stinger(HOME_T + 0.1, 0.4)
    REX = S[8] + DURS[8] * 0.38 + 0.35 + 0.9
    thunk(REX, 0.35, 70)
    tr.stinger(REX + 0.05, 0.5)
    hum(S[9], END - S[9], 0.035)
    tr.heartbeat(S[9], END - S[9], bpm=118, gain=0.45)
    for k in np.arange(S[9] + 0.6, S[11], 0.9):
        heavy_step(k, 0.28)
    creak(S[11] - 0.1, 0.7, 0.25, 120)                                          # a door opens upstairs
    tr.stinger(S[11] + 0.05, 0.6)
    tr.stinger(S[13] + 0.05, 0.9)
    for k in np.arange(S[13] + 0.3, END, 0.7):
        heavy_step(k, 0.25)
    click(S[13] + DURS[13] * 0.8, 0.4, 900)
    tr.power_down(S[13] + DURS[13] * 0.75, 0.3)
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
