"""Backrooms — Part 13 (FINAL): "We Went Through Together" (cinematic 2.5D).

Usage (from the repo root, after tools/setup.sh):
  python3 episodes/backrooms_13/episode.py stills      # QA frames -> out/stills
  python3 episodes/backrooms_13/episode.py video       # full render + audio mix -> out/final.mp4

Narrator: Leo (12), first person, voice Callum. Line 0 is the one-sentence recap for new viewers (channel rule).
Picks up right after Part 12 (the brothers holding hands in the Copy House, the Echo in the kitchen doorway saying
"Only one goes home" with both their voices).
The final: Leo understands the Echo wrote that rule itself -- it lies; the real way out takes both of them. Without a
word (it can't copy what it never hears) he squeezes Max's hand, Max squeezes back, and they run through the fake
house to its back door. Behind them it calls with Mom's voice ("Boys, come back, sweetie...") and then Max's voice
("Leo! Don't leave me!") -- but Max is right there holding Leo's hand. They don't turn around and go through the door
together. They wake up behind their own couch, where the hide and seek began (Part 1). The real Mom calls from the
kitchen: "Boys? Dinner!" (she never says sweetie). Max squeezes three times, Leo twice: home.
Last shot (small twist): that night a thin crack in the wallpaper behind the couch leaks yellow light, and a whisper
in Max's voice: "Leo?" End card THE END.
Voice processing: l06 + l12 rubberband pitch=1.33 formant=shifted (Mom: the fake one with echo, the real one dry from
the kitchen); l08 + l15 pitch=1.5 formant=shifted (Max's voice: the fake one shouting, the whisper from the crack).
Reuses Part 12's pieces (home_room2, echo_in_door, hands_close, pair_home, chalk/door memory) and Part 10/11's.
New pieces in this file: house_hall (one-point hallway of the copy house: forward to the back door / backward to the
kitchen with the Echo coming), pov_hands (Leo's hand holding Max's, POV), run_pair (side view, the brothers running
hand in hand), home_real (the real living room: sunset window with a street, Mom's normal shadow in the kitchen,
night mode with the crack), peek_pair (both brothers waking up behind the couch), wall_crack.
"""
import json, math, sys, random, importlib.util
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

def _load(name, folder):
    spec = importlib.util.spec_from_file_location(name, HERE.parent / folder / 'episode.py')
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
P12 = _load('backrooms_12_ep', 'backrooms_12')
P10, P11 = P12.P10, P12.P11
draw_front_door, door_wall, dark_mask, tears = P10.draw_front_door, P10.door_wall, P10.dark_mask, P10.tears
flash, darken, shade_layer, squeeze = P10.flash, P10.darken, P10.shade_layer, P10.squeeze
KITCHEN_DOOR, kitchen_glow, copy_house, memory_tint = P11.KITCHEN_DOOR, P11.kitchen_glow, P11.copy_house, P11.memory_tint
home_room2, echo_in_door, hands_close, pair_home = P12.home_room2, P12.echo_in_door, P12.hands_close, P12.pair_home
chalk_spot = P12.chalk_spot

OUT = HERE / 'out'
DURS = json.load(open(HERE / 'vo' / 'durs.json'))
TEXT = ["My brother and I are trapped in the Backrooms, and the thing that copies our voices says only one of us goes home.",
        "But it wrote that rule itself. It lies. The real way out takes both of us.",
        "I didn't say a word. I just squeezed Max's hand. He squeezed back.",
        "It can't copy what it never hears. So we ran. Without a sound.",
        "Through the fake house, to the back door.",
        "Behind us, it called out with Mom's voice.",
        '"Boys, come back, sweetie..."',
        "Then it used Max's voice.",
        '"Leo! Don\'t leave me!"',
        "But Max was right here, holding my hand. We didn't turn around.",
        "We went through the door. Together.",
        "We woke up behind our couch. Right where our game of hide and seek began.",
        '"Boys? Dinner!"',
        "She didn't say sweetie. Max squeezed my hand three times. I squeezed back twice. We were home.",
        "But that night, yellow light was leaking through a crack in the wallpaper.",
        '"Leo?"']
EP = Episode(TEXT, DURS, gaps={0: 0.2, 1: 0.15, 2: 0.15, 3: 0.1, 4: 0.1, 5: 0.1, 6: 0.15, 7: 0.1, 8: 0.15, 9: 0.1,
                               10: 0.6, 11: 0.15, 12: 0.2, 13: 0.4, 14: 0.3, 15: 1.0})
S, DURS, END, DUR = EP.S, EP.durs, EP.end, EP.dur
cine = Cine()
WARM_RIM = ('#FFC77A', 0.45, 6, -3)
RED_RIM = ('#FF5A4A', 0.35, 5, -3)
COLD_RIM = ('#BFD3FF', 0.35, -5, -3)
CUT0 = 2.85                         # line 0: the house in the corridor -> the brothers + the thing in the doorway
CUT1A, CUT1B = 2.3, 3.6             # line 1: chalk memory -> "It lies." -> Leo's face
CUT2 = 1.75                         # line 2: brothers -> hands
SQ2_L, SQ2_M = (3.15,), (4.95,)     # line 2: one squeeze each (s, from silence detection)
CUT3 = 2.6                          # line 3: the thing listening -> they run
CUT9 = 1.85                         # line 9: hands -> the door ahead
CUT11 = 2.2                         # line 11: waking up -> closer
CUT13A, CUT13B, CUT13C = 2.0, 4.65, 6.85   # line 13: faces -> Max's three -> Leo's two -> "We were home."
SQ13_M = (3.55, 3.9, 4.25)          # "three times"
SQ13_L = (5.75, 6.15)               # "twice"
CUT14 = 1.2                         # line 14: "But that night," -> the crack

def u_of(i, t, extra=0.0):
    return t - S[i], DURS[i] + extra

# ---------------------------------------------------------------- the copy house hallway (one-point perspective)
F, VP = 520.0, (540.0, 900.0)
HW, HF, HC = 1.2, -1.0, 1.1          # half width, floor y, ceiling y

def hp(X, Y, Z):
    return (VP[0] + F * X / Z, VP[1] - F * Y / Z)

def hquad(ctx, pts):
    poly(ctx, [hp(*p) for p in pts])

def house_hall(ctx, t, zf=6.0, mode='door', door_open=0.0, echo_z=None, echo_lean=0.0, dim=0.0, flicker=0.0):
    """mode 'door': looking down the hall at the back door (light leaking round its edges).
    mode 'kitchen': looking back at the bright kitchen doorway; echo_z = depth of the Echo walking toward us."""
    Z0 = 0.4
    vgrad(ctx, 0, 0, W, H, '#BDA77F', '#A08A62')
    # ceiling, floor, side walls
    setc(ctx, '#E3D8C0'); hquad(ctx, [(-HW, HC, Z0), (HW, HC, Z0), (HW, HC, zf), (-HW, HC, zf)]); ctx.fill()
    setc(ctx, '#6B4A2E'); hquad(ctx, [(-HW, HF, Z0), (HW, HF, Z0), (HW, HF, zf), (-HW, HF, zf)]); ctx.fill()
    for k in range(-5, 6):                                                    # floor boards
        x = k * 0.24
        setc(ctx, '#4E351F', 0.5); ctx.set_line_width(3)
        a, b = hp(x, HF, Z0), hp(x, HF, zf); ctx.move_to(*a); ctx.line_to(*b); ctx.stroke()
    setc(ctx, '#8E2F2A'); hquad(ctx, [(-0.55, HF, 0.9), (0.55, HF, 0.9), (0.55, HF, zf - 0.4), (-0.55, HF, zf - 0.4)]); ctx.fill()   # runner
    setc(ctx, '#A8433A'); hquad(ctx, [(-0.45, HF, 1.0), (0.45, HF, 1.0), (0.45, HF, zf - 0.5), (-0.45, HF, zf - 0.5)]); ctx.fill()
    for side, col in ((-1, '#B49E76'), (1, '#C4AE86')):
        X = side * HW
        setc(ctx, col); hquad(ctx, [(X, HF, Z0), (X, HC, Z0), (X, HC, zf), (X, HF, zf)]); ctx.fill()
        for z in np.arange(0.6, zf, 0.35):                                    # wallpaper stripes
            setc(ctx, '#9A8460', 0.25); hquad(ctx, [(X, HF, z), (X, HC, z), (X, HC, z + 0.04), (X, HF, z + 0.04)]); ctx.fill()
        setc(ctx, '#EDE4D3'); hquad(ctx, [(X, HF, Z0), (X, HF + 0.12, Z0), (X, HF + 0.12, zf), (X, HF, zf)]); ctx.fill()  # baseboard
        # a side door and a picture frame on each wall
        dz = 2.2 if side < 0 else 3.4
        setc(ctx, '#EDE4D3'); hquad(ctx, [(X, HF, dz - 0.06), (X, 0.8, dz - 0.06), (X, 0.8, dz + 0.76), (X, HF, dz + 0.76)]); ctx.fill()
        setc(ctx, '#D8CDB6'); hquad(ctx, [(X, HF, dz), (X, 0.74, dz), (X, 0.74, dz + 0.7), (X, HF, dz + 0.7)]); ctx.fill()
        kx, ky = hp(X, -0.1, dz + 0.6); setc(ctx, '#B58A3A'); circle(ctx, kx, ky, max(3, 14 / (dz + 0.6))); ctx.fill()
        pz = 1.2 if side < 0 else 2.0
        setc(ctx, '#5A3E26'); hquad(ctx, [(X, 0.0, pz), (X, 0.55, pz), (X, 0.55, pz + 0.5), (X, 0.0, pz + 0.5)]); ctx.fill()
        setc(ctx, '#9DBBD0' if side < 0 else '#C9A97C'); hquad(ctx, [(X, 0.06, pz + 0.05), (X, 0.49, pz + 0.05), (X, 0.49, pz + 0.45), (X, 0.06, pz + 0.45)]); ctx.fill()
    # ceiling lamps
    for lz in (1.4, 3.0, 4.6):
        if lz < zf - 0.2:
            x, y = hp(0, HC, lz); r = 120 / lz
            setc(ctx, '#F7EBCB'); ellipse(ctx, x, y + r * 0.2, r, r * 0.3); ctx.fill()
            glow(ctx, x, y + r * 0.3, 900 / lz, '#FFE7B0', 0.18 * (1 - dim))
    # the far wall
    x0, y0 = hp(-HW, HC, zf); x1, y1 = hp(HW, HF, zf)
    setc(ctx, '#C9B48C'); ctx.rectangle(x0, y0, x1 - x0, y1 - y0); ctx.fill()
    if mode == 'door':
        dx0, dy0 = hp(-0.45, 0.78, zf); dx1, dy1 = hp(0.45, HF, zf)
        dw, dh = dx1 - dx0, dy1 - dy0
        setc(ctx, '#EDE4D3'); ctx.rectangle(dx0 - dw * 0.08, dy0 - dw * 0.08, dw * 1.16, dh + dw * 0.08); ctx.fill()
        setc(ctx, '#FFFFFF'); ctx.rectangle(dx0, dy0, dw, dh); ctx.fill()              # light behind the door
        glow(ctx, dx0 + dw / 2, dy0 + dh / 2, dh * 1.6, '#FFFFFF', 0.35 + 0.3 * door_open)
        op = 1 - door_open
        if op > 0.01:                                                                  # door swings in (narrows to the left)
            ww = dw * op
            setc(ctx, '#5B6E63'); ctx.rectangle(dx0 + 3, dy0 + 3, ww - 6, dh - 6); ctx.fill()
            setc(ctx, '#4C5E54')
            for (px, py, pw, ph) in ((0.12, 0.42, 0.76, 0.5), ):
                ctx.rectangle(dx0 + ww * px, dy0 + dh * py, ww * pw, dh * ph); ctx.fill()
            setc(ctx, '#FFFDF2', 0.95)                                                 # small window, light through it
            ctx.rectangle(dx0 + ww * 0.2, dy0 + dh * 0.08, ww * 0.6, dh * 0.24); ctx.fill()
            setc(ctx, '#5B6E63'); ctx.rectangle(dx0 + ww * 0.48, dy0 + dh * 0.08, ww * 0.04, dh * 0.24); ctx.fill()
            setc(ctx, '#C9A04A'); circle(ctx, dx0 + ww * 0.86, dy0 + dh * 0.55, max(3, dw * 0.035)); ctx.fill()
        for (gx, gy, r) in ((dx0 + dw / 2, dy1, dw * 1.2), (dx0, dy0 + dh / 2, dh * 0.5), (dx1, dy0 + dh / 2, dh * 0.5)):
            glow(ctx, gx, gy, r, '#FFFFFF', 0.3 + 0.2 * door_open)
    else:
        kx0, ky0 = hp(-0.45, 0.85, zf); kx1, ky1 = hp(0.45, HF, zf)
        setc(ctx, '#EDE4D3'); ctx.rectangle(kx0 - 8, ky0 - 8, kx1 - kx0 + 16, ky1 - ky0 + 8); ctx.fill()
        kitchen_glow(ctx, kx0, ky0, kx1 - kx0, ky1 - ky0, t)
        glow(ctx, (kx0 + kx1) / 2, ky1, (kx1 - kx0) * 2.2, '#FFE2A8', 0.35)
        if echo_z is not None:
            ez = max(0.7, echo_z)
            ex, ey = hp(0.05, HF, ez)
            s = F * 2.15 / ez / 1500
            ctx.save()
            ctx.translate(ex, ey); ctx.rotate(echo_lean); ctx.translate(-ex, -ey)
            draw_echo(ctx, ex, ey, s, facing=0, head_drop=1.25, arm_sway=0.05 + 0.03 * math.sin(t * 2), ph=t * 1.5)
            ctx.restore()
    if dim > 0:                                                               # darker hall, the far doorway stays lit
        cx, cy = hp(0, -0.1, zf); r = F * 1.0 / zf
        dark_mask(ctx, dim, [(cx, cy, r * 0.6, r * 2.6)])
    if flicker > 0:
        lv = light_level(t, flicker)
        setc(ctx, '#0A0704', 0.7 * (1 - lv)); ctx.rectangle(0, 0, W, H); ctx.fill()

def pov_hands(c, t, run=1.0):
    """Leo's left hand holding Max's hand at the bottom of the frame (POV, running)"""
    lk, mk = LOOKS['leo_w'], LOOKS['max_w']
    sw = math.sin(t * 11) * 18 * run
    thick_line(c, (-160, 1240 + sw), (250, 1540 + sw), 110, mk['jacket'])                 # Max's arm from the left
    thick_line(c, (-120, H + 160), (330, 1650 + sw), 190, lk['jacket'])                    # Leo's arm from below
    setc(c, _darken(mk['skin'], 0.85)); ellipse(c, 290, 1560 + sw, 62, 52); c.fill()
    setc(c, mk['skin']); ellipse(c, 290, 1556 + sw, 58, 48); c.fill()
    setc(c, _darken(lk['skin'], 0.85)); rrect(c, 250, 1520 + sw, 170, 150, 60); c.fill()
    setc(c, lk['skin']); rrect(c, 254, 1516 + sw, 162, 142, 58); c.fill()
    setc(c, _darken(lk['skin'], 0.82))
    for f in range(3):
        c.rectangle(270, 1550 + sw + f * 32, 110, 5); c.fill()

def hall_forward(ctx, t, lt, d, zf=(6.0, 3.4), door_open=0.0, run=1.0, dim=0.45):
    k = ease(prog(lt, 0, d))
    bx, by = 16 * math.sin(lt * 11) * run, 12 * abs(math.sin(lt * 11)) * run
    def bg(b, t):
        camera(b, 1.0, 540, 960, bx * 0.5, by * 0.5)
        house_hall(b, t, zf=lerp(*zf, k), mode='door', door_open=door_open, dim=dim)
    def fg(c, t):
        camera(c, 1.0, 540, 960, bx, by)
        pov_hands(c, t, run)
        shade_layer(c, 0.25, '#0B0904')
    cine.frame(ctx, t, bg, fg, blur=2, rim=COLD_RIM, dust=0.2, vig=0.8)

def hall_back(ctx, t, lt, d, ez=(4.5, 3.6), zoom=(1.0, 1.1), red=0.0, lean=0.0):
    k = ease(prog(lt, 0, d))
    sx, sy = shake_offset(t, 6)
    def bg(b, t):
        camera(b, lerp(*zoom, k), 540, 900, sx, sy)
        house_hall(b, t, zf=5.6, mode='kitchen', echo_z=lerp(*ez, k), echo_lean=lean, dim=0.6, flicker=0.05)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.2, vig=0.9)
    if red > 0:
        setc(ctx, '#7A0E08', red * (0.8 + 0.2 * math.sin(t * 30))); ctx.rectangle(0, 0, W, H); ctx.fill()

# ---------------------------------------------------------------- the brothers running hand in hand (side view)
def run_pair(c, t, x, fy=1700, s=1.0, phase=0.0):
    """Leo in front (left), Max behind him, both running left; Leo's back hand holds Max's front hand"""
    sm = s * 0.8
    pm = walk_pose(phase + 1.3, run=True); pm.update(arm_f=1.15, elbow_f=0.1, look=(-1, -0.2), brow=1.4, blink=0.0)
    mp = draw_character(c, x + 250 * s, fy, sm, 'max_w', pm, facing=-1)
    pl = walk_pose(phase, run=True); pl.update(arm_b=-0.95, elbow_b=0.05, look=(-1, 0.0), brow=1.3, blink=0.0)
    lp = draw_character(c, x, fy, s, 'leo_w', pl, facing=-1)
    a_, b_ = mp['hand_f'], lp['hand_b']
    jx, jy = (a_[0] + b_[0]) / 2, (a_[1] + b_[1]) / 2
    thick_line(c, a_, (jx, jy), 18 * sm, LOOKS['max_w']['skin'])
    thick_line(c, b_, (jx, jy), 22 * s, LOOKS['leo_w']['skin'])
    setc(c, LOOKS['leo_w']['skin']); circle(c, jx, jy, 17 * s); c.fill()

# ---------------------------------------------------------------- the real house
def street_window(ctx, x, y, w, h, night=False):
    """outside the real window: sky, rooftops, a tree, a street lamp -- the world is there again"""
    if night:
        vgrad(ctx, x, y, w, h, '#0E1630', '#1C2A4A')
        setc(ctx, '#F4F1E0'); circle(ctx, x + w * 0.72, y + h * 0.16, 16); ctx.fill()
    else:
        vgrad(ctx, x, y, w, h, '#86A9D2', '#F6B47A')
    roof = '#1E2230' if night else '#4A3F4E'
    setc(ctx, roof)
    poly(ctx, [(x, y + h * 0.78), (x + w * 0.2, y + h * 0.66), (x + w * 0.45, y + h * 0.78), (x + w * 0.55, y + h * 0.7),
               (x + w * 0.8, y + h * 0.62), (x + w, y + h * 0.72), (x + w, y + h), (x, y + h)]); ctx.fill()
    setc(ctx, '#FFD27A' if not night else '#FFCF6A', 0.9)
    for (wx, wy) in ((0.14, 0.8), (0.66, 0.74), (0.86, 0.8)):
        ctx.rectangle(x + w * wx, y + h * wy, 14, 18); ctx.fill()
    tc = '#12160F' if night else '#3D5236'
    setc(ctx, tc); ctx.rectangle(x + w * 0.3, y + h * 0.55, 10, h * 0.4); ctx.fill()
    for (cx, cy, r) in ((0.32, 0.45, 50), (0.2, 0.52, 36), (0.44, 0.52, 38)):
        circle(ctx, x + w * cx, y + h * cy, r); ctx.fill()

def mom_shadow(t):
    """the real Mom: just a normal-sized, moving shadow on the kitchen wall"""
    def sh(c):
        x, y, w, h = KITCHEN_DOOR
        sx = x + w * 0.62 + 18 * math.sin(t * 1.4)
        c.push_group()
        setc(c, '#5A3A1E')
        circle(c, sx, y + h * 0.3, 26); c.fill()
        rrect(c, sx - 40, y + h * 0.36, 80, h * 0.4, 30); c.fill()
        thick_line(c, (sx - 30, y + h * 0.42), (sx - 72, y + h * 0.56 + 10 * math.sin(t * 3)), 22, '#5A3A1E')
        c.pop_group_to_source(); c.paint_with_alpha(0.22)
    return sh

def home_real(ctx, t, behind=None, over=None, night=0.0, crack=0.0, shadow=None):
    """the real living room: Part 1's room + kitchen doorway, a real street outside. night 0..1 darkens to moonlight;
    crack 0..1 = the thin glowing crack in the wallpaper above the couch."""
    living_room(ctx, t, couch=False)
    ctx.save(); ctx.rectangle(56, 316, 198, 528); ctx.clip(); street_window(ctx, 56, 316, 198, 528, night > 0.5); ctx.restore()
    setc(ctx, '#EDE4D3'); ctx.rectangle(150, 316, 10, 528); ctx.fill(); ctx.rectangle(56, 570, 198, 10); ctx.fill()
    x, y, w, h = KITCHEN_DOOR
    setc(ctx, '#EDE4D3'); ctx.rectangle(x - 18, y - 18, w + 36, h + 18); ctx.fill()
    setc(ctx, '#000000', 0.18); ctx.rectangle(x - 18, y - 18, 6, h + 18); ctx.fill()
    kitchen_glow(ctx, x, y, w, h, t, shadow)
    g = cairo.RadialGradient(x + w / 2, y + h, 10, x + w / 2, y + h, 420)
    g.add_color_stop_rgba(0, 1, 0.88, 0.62, 0.3 * (1 - night)); g.add_color_stop_rgba(1, 1, 0.88, 0.62, 0)
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()
    if behind:
        behind(ctx)
    draw_couch(ctx)
    if night > 0:
        setc(ctx, '#060A16', 0.8 * night); ctx.rectangle(0, 0, W, H); ctx.fill()
        g = cairo.LinearGradient(160, 600, 520, 1700)                                 # moonlight through the window
        g.add_color_stop_rgba(0, 0.6, 0.7, 1, 0.16 * night); g.add_color_stop_rgba(1, 0.6, 0.7, 1, 0.0)
        poly(ctx, [(56, 860), (254, 860), (720, 1750), (240, 1750)]); ctx.set_source(g); ctx.fill()
    if crack > 0:
        wall_crack(ctx, t, crack)
    if over:
        over(ctx)

CRACK = (400, 600, 928)              # x, top y, bottom y (it comes up from behind the couch, where the hole was in Part 1)
CRACK_PTS = P10.crack_pts(CRACK[0], CRACK[1], CRACK[2], 9, seed=13, n=22)

def wall_crack(ctx, t, a=1.0):
    pulse = 0.85 + 0.15 * math.sin(t * 3.1) * math.sin(t * 1.7 + 0.4)
    for (yy, r, ga) in ((650, 160, 0.35), (800, 220, 0.45), (920, 200, 0.4)):
        glow(ctx, CRACK[0], yy, r, '#FFD86A', ga * a * pulse)
    ctx.save(); ctx.set_line_width(4); setc(ctx, '#4A3A18', 0.8 * a); poly(ctx, CRACK_PTS); ctx.stroke(); ctx.restore()
    poly(ctx, CRACK_PTS); setc(ctx, '#FFF0A8', a); ctx.fill()

PEEK = dict(lx=430, mx=660, fy=1250, sl=0.9, sm=0.74)

def peek_pair(t, rise=1.0, look_l=(0.5, -0.1), look_m=(-0.5, -0.1), blink=None):
    """both brothers coming up from behind the couch back (waking up where Max hid in Part 1)"""
    def behind(c):
        dy = (1 - rise) * 120
        c.save(); c.rectangle(0, 0, W, 1300); c.clip()
        pl = default_pose(); pl.update(arm_f=1.2, elbow_f=1.5, arm_b=1.2, elbow_b=1.5, look=look_l, brow=0.9,
                                       blink=blink_at(t, 1) if blink is None else blink)
        draw_character(c, PEEK['lx'], PEEK['fy'] + dy, PEEK['sl'], 'leo_w', pl, facing=0)
        pm = default_pose(); pm.update(arm_f=1.2, elbow_f=1.5, arm_b=1.2, elbow_b=1.5, look=look_m, brow=0.9,
                                       blink=blink_at(t, 3) if blink is None else blink)
        draw_character(c, PEEK['mx'], 1236 + dy, PEEK['sm'], 'max_w', pm, facing=0)
        c.restore()
    def over(c):
        if rise < 0.6:
            return
        for (hx, look) in ((PEEK['lx'] - 70, 'leo_w'), (PEEK['lx'] + 70, 'leo_w'), (PEEK['mx'] - 58, 'max_w'), (PEEK['mx'] + 58, 'max_w')):
            sk = LOOKS[look]['skin']
            for f in range(3):
                setc(c, _darken(sk, 0.85)); rrect(c, hx - 24 + f * 16, 918, 15, 34, 7); c.fill()
                setc(c, sk); rrect(c, hx - 23 + f * 16, 916, 13, 30, 6); c.fill()
    return behind, over

# ---------------------------------------------------------------- scenes
def sc_recap(ctx, t):
    lt, d = u_of(0, t, 0.2)
    if lt < CUT0:
        k = ease(prog(lt, 0, CUT0))
        h = Hall(); Z = 4.2
        def bg(b, t):
            camera(b, lerp(1.0, 1.3, k), 540, lerp(860, 900, k))
            backrooms_hall(b, t, hall=h)
            b.push_group(); copy_house(b, t, h, Z, max_in_window=False); b.pop_group_to_source(); b.paint()
            for lz in LIGHTS_Z:
                if lz + 0.7 < Z:
                    setc(b, '#FFFDF0'); h.quad(b, [(-0.3, YC, lz), (0.3, YC, lz), (0.3, YC, lz + 0.7), (-0.3, YC, lz + 0.7)]); b.fill()
        cine.frame(ctx, t, bg, None, blur=1, dust=0.25, vig=0.8)
        return
    u = lt - CUT0
    k = ease(prog(u, 0, d - CUT0))
    def bg(b, t):
        camera(b, 1.15, 560, 1000)
        home_room2(b, t, echo=echo_in_door(0.7 + 0.3 * k, tilt=0.05), lamp=light_level(t, 0.08))
    def fg(c, t):
        camera(c, lerp(1.04, 1.1, k), 540, 1000)
        pair_home(c, t, freeze=1.0)
        shade_layer(c, 0.15, '#0B0904')
    cine.frame(ctx, t, bg, fg, blur=3, rim=WARM_RIM, dust=0.2, vig=0.8)
    flash(ctx, u, 0.4, 0.1, '#000000')

def leo_face(ctx, t, lt, d, zoom=(1.05, 1.12), brow=1.2, look=(0.1, -0.2), smile=0.0, mouth=0.0):
    k = ease(prog(lt, 0, d))
    def bg(b, t):
        camera(b, 1.6, 600, 980)
        home_room2(b, t, lamp=0.85)
    def fg(c, t):
        camera(c, lerp(*zoom, k), 540, 1000)
        p = default_pose(); p.update(arm_f=-0.2, elbow_f=0.2, arm_b=-0.2, elbow_b=0.2, look=look, brow=brow,
                                     blink=blink_at(t, 1), mouth=mouth)
        if smile:
            p['smile'] = smile
        P10.front_kid(c, 540, 2400, 2.3, 'leo_w', t, p)
        shade_layer(c, 0.12, '#0B0904')
    cine.frame(ctx, t, bg, fg, blur=6, rim=WARM_RIM, dust=0.2, vig=0.8)

def sc_rule(ctx, t):
    lt, d = u_of(1, t, 0.15)
    if lt < CUT1B:
        lie = lt >= CUT1A
        x, y, w, hh = P10.DOOR
        k = ease(prog(lt, 0, CUT1B))
        sx, sy = shake_offset(t, 10 if lie else 0)
        def bg(b, t):
            camera(b, lerp(1.25, 1.5, k), 540, y + hh * 0.42, sx, sy)
            door_wall(b, t, dark=0.5, chalk=1.0, flicker=0.15 if lie else 0.0)
        cine.frame(ctx, t, bg, None, blur=1, dust=0.3, vig=0.8)
        if not lie:
            memory_tint(ctx, ease(prog(lt, 0, 0.3)))
            flash(ctx, lt, 0.6, 0.12, '#FFFFFF')
        else:
            setc(ctx, '#7A0E08', 0.28 + 0.12 * math.sin(t * 40)); ctx.rectangle(0, 0, W, H); ctx.fill()
            flash(ctx, lt - CUT1A, 0.5, 0.1, '#000000')
        return
    u = lt - CUT1B
    leo_face(ctx, t, u, d - CUT1B, zoom=(1.08, 1.16), brow=1.0, look=(0.6, -0.1))
    flash(ctx, u, 0.35, 0.08, '#000000')

def sc_squeeze(ctx, t):
    lt, d = u_of(2, t, 0.15)
    if lt < CUT2:
        k = ease(prog(lt, 0, CUT2))
        def bg(b, t):
            camera(b, 1.15, 560, 1000)
            home_room2(b, t, echo=echo_in_door(1.0, tilt=0.05), lamp=0.9)
        def fg(c, t):
            camera(c, lerp(1.06, 1.12, k), 540, 1000)
            pair_home(c, t, freeze=0.3, max_look=(1, -0.6), leo_look=(-1, 0.4))
            shade_layer(c, 0.12, '#0B0904')
        cine.frame(ctx, t, bg, fg, blur=3, rim=WARM_RIM, dust=0.2, vig=0.8)
        return
    u = lt - CUT2
    hands_close(ctx, t, u, d - CUT2, sq_leo=squeeze(lt, 1.0, SQ2_L, w=0.15), sq_max=squeeze(lt, 1.0, SQ2_M, w=0.15),
                push=(1.45, 1.55))
    flash(ctx, u, 0.3, 0.08, '#000000')

def sc_run(ctx, t):
    lt, d = u_of(3, t, 0.1)
    if lt < CUT3:
        k = ease(prog(lt, 0, CUT3))
        x, y, w, hh = KITCHEN_DOOR
        def bg(b, t):
            camera(b, lerp(1.9, 2.15, k), x + w / 2, 700)
            home_room2(b, t, echo=echo_in_door(1.0, drop=(1.0, 1.2), tilt=lerp(0.02, 0.16, k)), lamp=light_level(t, 0.1))
        cine.frame(ctx, t, bg, None, blur=1, dust=0.15, vig=0.9)
        return
    u = lt - CUT3
    D = d - CUT3
    k = ease(prog(u, 0, D))
    xr = lerp(980, 120, prog(u, 0, D))
    def bg(b, t):
        camera(b, 1.15, lerp(620, 500, k), 1000)
        home_room2(b, t, echo=echo_in_door(1.0, drop=(1.0, 1.1), tilt=0.16 - 0.3 * k), lamp=0.9)
    def fg(c, t):
        camera(c, 1.0, 540, 960)
        run_pair(c, t, xr, fy=1720, s=1.05, phase=u * 12)
        shade_layer(c, 0.1, '#0B0904')
    cine.frame(ctx, t, bg, fg, blur=4, rim=WARM_RIM, dust=0.25, vig=0.8)
    flash(ctx, u, 0.35, 0.08, '#000000')

def sc_backdoor(ctx, t):
    lt, d = u_of(4, t, 0.1)
    hall_forward(ctx, t, lt, d, zf=(6.0, 4.2))
    flash(ctx, lt, 0.35, 0.08, '#000000')

def sc_called(ctx, t):
    lt, d = u_of(5, t, 0.1)
    hall_back(ctx, t, lt, d, ez=(3.7, 3.0), zoom=(1.0, 1.06))
    flash(ctx, lt, 0.35, 0.08, '#000000')

def sc_mom_fake(ctx, t):
    lt, d = u_of(6, t, 0.15)
    hall_back(ctx, t, lt, d, ez=(2.8, 2.25), zoom=(1.04, 1.1), red=0.12, lean=0.05 * math.sin(t * 1.3))
    flash(ctx, lt, 0.4, 0.1, '#000000')

def sc_max_face(ctx, t):
    lt, d = u_of(7, t, 0.1)
    k = ease(prog(lt, 0, d))
    bx = 10 * math.sin(lt * 11)
    def bg(b, t):
        camera(b, 1.0, 540, 960, bx * 0.5)
        house_hall(b, t, zf=4.0, mode='door', dim=0.45)
    def fg(c, t):
        camera(c, lerp(1.04, 1.1, k), 540, 1000, bx, 8 * abs(math.sin(lt * 11)))
        p = P10.max_pose(t, look=(0.45, -0.35), brow=1.7, blink=0.0)
        P10.front_kid(c, 560, 2400, 2.45, 'max_w', t, p, cry=True)
        shade_layer(c, 0.18, '#0B0904')
    cine.frame(ctx, t, bg, fg, blur=6, rim=COLD_RIM, dust=0.2, vig=0.85)
    flash(ctx, lt, 0.35, 0.08, '#000000')

def sc_max_fake(ctx, t):
    lt, d = u_of(8, t, 0.15)
    hall_back(ctx, t, lt, d, ez=(1.9, 1.3), zoom=(1.0, 1.08), red=0.18, lean=0.08)
    flash(ctx, lt, 0.5, 0.1, '#000000')

def sc_holding(ctx, t):
    lt, d = u_of(9, t, 0.1)
    if lt < CUT9:
        hands_close(ctx, t, lt, CUT9, sq_leo=0.6, sq_max=0.6, push=(1.5, 1.6))
        flash(ctx, lt, 0.3, 0.08, '#000000')
        return
    u = lt - CUT9
    hall_forward(ctx, t, u, d - CUT9, zf=(3.2, 2.0))
    flash(ctx, u, 0.35, 0.08, '#000000')

def sc_through(ctx, t):
    lt, d = u_of(10, t, 0.6)
    op = ease(prog(lt, 0.1, 1.2))
    hall_forward(ctx, t, lt, d, zf=(1.9, 1.05), door_open=op, run=1.0 - 0.5 * op, dim=0.45 * (1 - op))
    w = ease(prog(lt, 1.3, d - 0.15))
    if w > 0:
        setc(ctx, '#FFFFFF', w); ctx.rectangle(0, 0, W, H); ctx.fill()

def sc_wake(ctx, t):
    lt, d = u_of(11, t, 0.15)
    if lt < CUT11:
        k = ease(prog(lt, 0, CUT11))
        behind, over = peek_pair(t, rise=ease(prog(lt, 0.2, 1.4)), look_l=(lerp(-0.6, 0.6, prog(lt, 0.8, 2.0)), -0.1),
                                 look_m=(lerp(0.6, -0.6, prog(lt, 0.9, 2.0)), -0.1), blink=1.0 if lt < 0.5 else None)
        def bg(b, t):
            camera(b, lerp(1.0, 1.08, k), 540, 960)
            home_real(b, t, behind=behind, over=over)
        cine.frame(ctx, t, bg, None, blur=1, dust=0.3, vig=0.75)
        w = 1 - ease(prog(lt, 0, 0.8))
        if w > 0:
            setc(ctx, '#FFFFFF', w); ctx.rectangle(0, 0, W, H); ctx.fill()
        return
    u = lt - CUT11
    k = ease(prog(u, 0, d - CUT11))
    behind, over = peek_pair(t, look_l=(0.5, -0.05), look_m=(-0.5, -0.05))
    def bg(b, t):
        camera(b, lerp(1.35, 1.45, k), 540, 900)
        home_real(b, t, behind=behind, over=over)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.3, vig=0.78)
    flash(ctx, u, 0.3, 0.08, '#000000')

def sc_dinner(ctx, t):
    lt, d = u_of(12, t, 0.2)
    k = ease(prog(lt, 0, d))
    x, y, w, hh = KITCHEN_DOOR
    def bg(b, t):
        camera(b, lerp(1.7, 1.85, k), x + w / 2, 820)
        home_real(b, t, shadow=mom_shadow(t))
    cine.frame(ctx, t, bg, None, blur=1, dust=0.3, vig=0.75)
    flash(ctx, lt, 0.3, 0.08, '#000000')

def pair_real(ctx, t, lt, d, smile=0.0, zoom=(1.04, 1.1)):
    k = ease(prog(lt, 0, d))
    def bg(b, t):
        camera(b, 1.15, 560, 1000)
        home_real(b, t)
    def fg(c, t):
        camera(c, lerp(*zoom, k), 540, 1000)
        pair_home(c, t, max_smile=smile)
    cine.frame(ctx, t, bg, fg, blur=3, rim=WARM_RIM, dust=0.25, vig=0.72)

def sc_home(ctx, t):
    lt, d = u_of(13, t, 0.4)
    if lt < CUT13A:
        pair_real(ctx, t, lt, CUT13A, smile=ease(prog(lt, 0.6, 1.6)) * 0.6)
        flash(ctx, lt, 0.3, 0.08, '#000000')
        return
    if lt < CUT13B:
        u = lt - CUT13A
        hands_close(ctx, t, u, CUT13B - CUT13A, sq_max=squeeze(lt, 1.0, SQ13_M, w=0.1), warm=True, push=(1.45, 1.55))
        flash(ctx, u, 0.3, 0.08, '#000000')
        return
    if lt < CUT13C:
        u = lt - CUT13B
        hands_close(ctx, t, u, CUT13C - CUT13B, sq_leo=squeeze(lt, 1.0, SQ13_L, w=0.12), warm=True, push=(1.55, 1.62))
        return
    u = lt - CUT13C
    pair_real(ctx, t, u, d - CUT13C, smile=1.0, zoom=(1.0, 0.96))
    flash(ctx, u, 0.4, 0.1, '#FFFFFF')

def sc_night(ctx, t):
    lt, d = u_of(14, t, 0.3)
    if lt < CUT14:
        k = ease(prog(lt, 0, CUT14))
        def bg(b, t):
            camera(b, lerp(1.0, 1.05, k), 540, 960)
            home_real(b, t, night=1.0, crack=0.25 * k)
        cine.frame(ctx, t, bg, None, blur=1, dust=0.1, vig=0.9)
        flash(ctx, lt, 0.6, 0.15, '#000000')
        return
    u = lt - CUT14
    k = ease(prog(u, 0, d - CUT14))
    def bg(b, t):
        camera(b, lerp(1.25, 1.9, k), lerp(480, CRACK[0], k), lerp(900, 790, k))
        home_real(b, t, night=1.0, crack=lerp(0.4, 1.0, k))
    cine.frame(ctx, t, bg, None, blur=1, dust=0.15, vig=0.9)

def sc_whisper(ctx, t):
    lt, d = u_of(15, t, 1.0)
    k = ease(prog(lt, 0, d))
    def bg(b, t):
        camera(b, lerp(2.0, 2.6, k), CRACK[0], 780)
        home_real(b, t, night=1.0, crack=1.0 + 0.3 * math.sin(lt * 9) * (lt < 1.2))
    cine.frame(ctx, t, bg, None, blur=1, dust=0.15, vig=0.92)
    if lt > d * 0.7:
        darken(ctx, ease(prog(lt, d * 0.7, d)))

def sc_end(ctx, t):
    end_card(ctx, EP, t, 'THE END', 'BACKROOMS')

TIMELINE = [
    (0, S[0] + CUT0, sc_recap, 1700),
    (S[0] + CUT0, S[1], sc_recap, 420),
    (S[1], S[1] + CUT1B, sc_rule, 1720),
    (S[1] + CUT1B, S[2], sc_rule, 1720),
    (S[2], S[2] + CUT2, sc_squeeze, 420),
    (S[2] + CUT2, S[3], sc_squeeze, 1500),
    (S[3], S[3] + CUT3, sc_run, 1700),
    (S[3] + CUT3, S[4], sc_run, 420),
    (S[4], S[5], sc_backdoor, 1150),
    (S[5], S[6], sc_called, 1720),
    (S[6], S[7], sc_mom_fake, 1720),
    (S[7], S[8], sc_max_face, 1720),
    (S[8], S[9], sc_max_fake, 1720),
    (S[9], S[9] + CUT9, sc_holding, 1500),
    (S[9] + CUT9, S[10], sc_holding, 1150),
    (S[10], S[11], sc_through, 1150),
    (S[11], S[12], sc_wake, 1600),
    (S[12], S[13], sc_dinner, 1700),
    (S[13], S[13] + CUT13A, sc_home, 420),
    (S[13] + CUT13A, S[13] + CUT13C, sc_home, 1500),
    (S[13] + CUT13C, S[14], sc_home, 420),
    (S[14], S[15], sc_night, 1700),
    (S[15], END + 0.0001, sc_whisper, 1700),
    (END, DUR + 1, sc_end, None),
]

# ---------------------------------------------------------------- audio
def room_echo(x, delays=(0.11, 0.23, 0.37), gains=(0.35, 0.22, 0.12)):
    out = np.concatenate([x, np.zeros(int(0.8 * SR))])
    for d, g in zip(delays, gains):
        j = int(d * SR); out[j:j + len(x)] += x * g
    return out

def lowpass(x, k):
    ker = np.ones(k) / k
    return np.convolve(x, ker, mode='same')

FAKE = (6, 8)            # the Echo with Mom's / Max's voice: hollow, big echo
REAL_MOM = 12            # from the kitchen: dry, a little distant
WHISPER = 15             # from the crack: thin, far echo

def voice_track():
    voice = np.zeros(int(DUR * SR) + SR * 2)
    def put(x, t0):
        j = int(t0 * SR); n = min(len(x), len(voice) - j); voice[j:j + n] += x[:n]
    for i in range(len(DURS)):
        x = load_audio(HERE / 'vo' / f'l{i:02d}.mp3')
        if i in FAKE:
            x = lowpass(x, 3) * 0.9
            x = room_echo(x, (0.09, 0.19, 0.31, 0.45), (0.35, 0.22, 0.14, 0.08))
        elif i == REAL_MOM:
            x = room_echo(lowpass(x, 4) * 0.75, (0.04, 0.09), (0.12, 0.06))
        elif i == WHISPER:
            x = room_echo(radio_filter(x, 500, 4000) * 0.9, (0.13, 0.27, 0.42, 0.6), (0.4, 0.26, 0.16, 0.09))
        else:
            x = room_echo(x, (0.05, 0.11), (0.08, 0.04))
        put(x, S[i])
    return voice[:int(DUR * SR) + SR]

def build_sfx():
    tr = Track(DUR)
    rng = np.random.default_rng(13)
    def hum(t0, d, g=0.05, fade_in=0.2, fade_out=0.05):
        t = tr.t(d)
        tr.add(t0, (np.sin(2 * np.pi * 120 * t) + 0.4 * np.sin(2 * np.pi * 240 * t) + 0.2 * np.sign(np.sin(2 * np.pi * 120 * t)))
               * np.minimum(1, t / fade_in) * np.minimum(1, (d - t) / fade_out), g)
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
    def rumble(t0, d, g=0.3):
        t = tr.t(d)
        tr.add(t0, tr.lowpass(rng.standard_normal(len(t)), 60) * 6 * np.sin(np.pi * t / d), g)
    def ticks(t0, t1, g=0.07, f=2600):
        for k in np.arange(np.ceil(t0), t1, 1.0):
            click(k, g, f)
    def steps(t0, t1, every=0.55, g=0.12):
        for k in np.arange(t0, t1, every):
            noise_bed(k, 0.09, g, k=10)
            thunk(k, g * 0.6, 80, 0.12)
    def creak(t0, d=1.0, g=0.12):
        t = tr.t(d)
        f = 140 + 60 * np.sin(2 * np.pi * 1.3 * t)
        tr.add(t0, np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (0.5 + 0.5 * np.sin(2 * np.pi * 23 * t)) * np.sin(np.pi * t / d), g)
    def swell(t0, d, g=0.03, notes=(220, 277, 330)):
        t = tr.t(d)
        tr.add(t0, sum(np.sin(2 * np.pi * f * t) * (0.6 ** j) for j, f in enumerate(notes))
               * np.minimum(1, t / 0.5) * np.minimum(1, (d - t) / 0.6), g)
    def birds(t0, d, g=0.03):
        for k in np.arange(t0 + 0.3, t0 + d - 0.3, 0.9):
            t = tr.t(0.12)
            f = 3200 + 900 * np.sin(2 * np.pi * 9 * t)
            tr.add(k + rng.uniform(0, 0.3), np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.12), g)
    copy_home = lambda a, b: (tv_murmur(a, b - a, 0.04), ticks(a, b, 0.05))

    tr.drone(0, S[11], 0.07)
    tr.stinger(0.05, 0.5)
    # line 0: the house in the corridor, then the thing in the doorway
    hum(0, S[0] + CUT0, 0.05, fade_in=0.1, fade_out=0.2)
    copy_home(S[0] + CUT0, S[3] + CUT3)
    tr.stinger(S[0] + CUT0 + 0.05, 0.6)
    tr.heartbeat(S[0] + CUT0, S[3] + CUT3 - S[0] - CUT0, bpm=116, gain=0.38)
    # line 1: the chalk memory, the lie
    tr.stinger(S[1] + 0.02, 0.4)
    tr.stinger(S[1] + CUT1A + 0.02, 0.8)
    rumble(S[1] + CUT1A, CUT1B - CUT1A + 0.4, 0.3)
    # line 2: the squeezes
    for f in SQ2_L + SQ2_M:
        noise_bed(S[2] + f, 0.12, 0.14, k=8)
        thunk(S[2] + f, 0.25, 70, 0.2)
    # line 3: it listens -- then they run
    tr.stinger(S[3] + 0.05, 0.5)
    steps(S[3] + CUT3 + 0.05, S[5], 0.21, 0.1)
    tr.heartbeat(S[3] + CUT3, S[11] - S[3] - CUT3, bpm=140, gain=0.42)
    # lines 4-10: the hallway, the voices behind them, the door
    hum(S[4], S[11] - S[4], 0.02, fade_in=0.3, fade_out=0.2)
    rumble(S[5], S[6] - S[5], 0.25)
    tr.stinger(S[5] + 0.05, 0.7)
    steps(S[6], S[8], 0.6, 0.14)                                              # its slow, huge steps
    tr.stinger(S[6] + 0.05, 0.6)
    tr.stinger(S[8] + 0.05, 0.9)
    rumble(S[8], S[9] - S[8] + 0.5, 0.35)
    steps(S[9], S[10] + 0.6, 0.2, 0.1)
    creak(S[10] + 0.1, 1.1, 0.1)
    t = tr.t(S[11] - S[10])                                                   # white-out whoosh
    tr.add(S[10] + 0.5, tr.lowpass(rng.standard_normal(len(t)), 8) * np.minimum(1, t / 1.2) * np.minimum(1, (t[-1] - t) / 0.08), 0.25)
    # line 11-13: home -- silence, a real clock, birds, the kitchen, a warm swell
    birds(S[11], S[14] - S[11], 0.025)
    ticks(S[11], S[14], 0.04)
    swell(S[11] + 0.3, S[12] - S[11], 0.02)
    t = tr.t(S[14] - S[12])                                                   # pots and steam from the kitchen
    tr.add(S[12], tr.lowpass(rng.standard_normal(len(t)), 40) * 0.5 * np.minimum(1, t / 0.3) * np.minimum(1, (t[-1] - t) / 0.3), 0.04)
    for f in SQ13_M:
        noise_bed(S[13] + f, 0.1, 0.12, k=8); thunk(S[13] + f, 0.2, 70, 0.18)
    for f in SQ13_L:
        noise_bed(S[13] + f, 0.1, 0.12, k=8); thunk(S[13] + f, 0.2, 70, 0.18)
    swell(S[13] + CUT13A, S[14] - S[13] - CUT13A, 0.03, notes=(196, 247, 294, 392))
    # line 14-15: night, the crack, the whisper
    tr.drone(S[14], END - S[14], 0.05)
    hum(S[14] + CUT14, END - S[14] - CUT14, 0.03, fade_in=1.5, fade_out=0.3)
    tr.stinger(S[14] + CUT14, 0.5)
    tr.heartbeat(S[14] + CUT14, END - S[14] - CUT14, bpm=96, gain=0.35)
    tr.stinger(S[15] + 0.02, 0.85)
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
