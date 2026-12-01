"""Backrooms — Part 6: "The Tape From 1996" (cinematic 2.5D).

Usage (from the repo root, after tools/setup.sh):
  python3 episodes/backrooms_06/episode.py stills      # QA frames -> out/stills
  python3 episodes/backrooms_06/episode.py video       # full render + audio mix -> out/final.mp4

Narrator: Leo (12), first person, voice Callum. Line 0 is the one-sentence recap for new viewers (channel rule).
Line 2 is Leo whispering to Max. Line 8 is the boy on the tape (Callum take, rubberband pitch=1.3 formant=shifted,
already applied; tinny camcorder-speaker filter in the mix). Line 13 is Max (pitch=1.5, already applied).
New in this part (engine/back_sets.py): draw_camcorder (side view, flip-out LCD with a screen callback, tally lamp,
cassette popping up), camcorder_front, draw_cassette, draw_bag, vhs_overlay (tint, scanlines, tracking band, OSD),
look 'tape_boy' (the boy who got lost before them: cap, glasses, green jacket).
Continues straight from Part 5's cliffhanger (something touched Max's leg in the flooded office, the torch died).
"""
import json, math, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'engine'))
import numpy as np
import cairo
from engine import *
from back_sets import *
from cine import Episode, Cine, end_card, vignette, render_stills, render_video, load_audio, radio_filter, mix_audio, mux
from sfx import Track, SR

OUT = HERE / 'out'
DURS = json.load(open(HERE / 'vo' / 'durs.json'))
TEXT = ["My little brother and I are trapped in the Backrooms.",
        "And something in this black water just touched him.",
        '"Don\'t move, Max. Don\'t make a sound."',
        "I smacked my dead flashlight. It flickered back on.",
        "The phones went quiet. The water went still. Whatever it was had let go.",
        "We climbed onto a desk. That's when Max saw it, floating in a plastic bag.",
        "An old video camera. With a tape still inside.",
        "I pressed play. A boy's face filled the tiny screen. He looked about my age.",
        '"Day nine. If anyone finds this... don\'t answer the phones."',
        "Behind him was this office. Same desks. Same hole in the ceiling.",
        "The date in the corner said June 1996.",
        "Then he pointed the camera at a desk across the water.",
        "Two boys were climbing onto it. One of them was holding a flashlight.",
        '"Leo... that\'s us."',
        "And on top of the camera, a little red light came on. By itself."]
TAPE_LINES = (8,)
EP = Episode(TEXT, DURS, gaps={0: 0.1, 1: 0.3, 2: 0.3, 3: 0.25, 4: 0.3, 5: 0.25, 6: 0.25, 7: 0.2, 8: 0.3, 9: 0.2,
                               10: 0.4, 11: 0.2, 12: 0.35, 13: 0.3})
S, DURS, END, DUR = EP.S, EP.durs, EP.end, EP.dur
cine = Cine()
RED_RIM = ('#FF6A5A', 0.4, -6, -4)
COLD_RIM = ('#BFE6FF', 0.4, -5, -4)
TORCH_RIM = ('#FFF2C4', 0.45, 0, -6)
SMACKS = (0.55, 1.25)                  # s into line 3: Leo smacks the flashlight
FLICK_T = 1.75                         # s into line 3: it flickers back on
PHONES_OFF = 1.2                       # s into line 4: every phone stops ringing
SPLIT5 = 0.52                          # fraction of line 5: cut from the desk to the floating bag
TAPE_UP = (1.0, 2.0)                   # s into line 6: the cassette rises out of the camera
PLAY_T = 0.75                          # s into line 7: thumb on PLAY, the tape starts
REC_T = 2.3                            # s into line 14: the red light comes on

# ---------------------------------------------------------------- helpers
def flash(ctx, lt, a=0.25, d=0.12, col='#FFFFFF'):
    if 0 <= lt < d:
        setc(ctx, col, a * (1 - lt / d)); ctx.rectangle(0, 0, W, H); ctx.fill()

def darken(ctx, a):
    if a > 0:
        setc(ctx, '#000000', a); ctx.rectangle(0, 0, W, H); ctx.fill()

def shade_layer(c, a, col='#020405'):
    if a > 0:
        c.save(); c.set_operator(cairo.OPERATOR_ATOP); setc(c, col, a); c.paint(); c.restore()

def tread(t, k=0):
    """treading-water arms for a front-facing kid"""
    w = math.sin(t * 4 + k)
    return dict(arm_f=1.3 + 0.35 * w, elbow_f=0.7, arm_b=1.3 - 0.35 * w, elbow_b=0.7)

def office_kid_pos(h, X, Z):
    wx, wy = h.P(X, 0, Z)
    return wx, wy, 0.36 * h.f / 620 / Z * 2.4

def kid_in_office(c, h, X, Z, look, t, pose, k=0):
    wx, wy, s = office_kid_pos(h, X, Z)
    if look.startswith('max'):
        s *= 0.82
    def draw(cc):
        draw_character(cc, wx, wy + 330 * s, s, look, pose, facing=0)
    in_water(c, draw, wy, t, wx, 150 * s * 2.4)

import functools

@functools.lru_cache(None)
def reach_arm(x, fy, s, target):
    """(arm_f, elbow_f) that puts the right hand of a front-facing kid on target, elbow kept outward/down"""
    best = None
    for a in np.linspace(-0.6, 1.6, 89):
        for e in np.linspace(-3.0, 0.0, 121):
            _, hr = front_hands(x, fy, s, dict(arm_f=a, elbow_f=e))
            d = (hr[0] - target[0]) ** 2 + (hr[1] - target[1]) ** 2
            if best is None or d < best[0]:
                best = (d, a, e)
    return (('arm_f', float(best[1])), ('elbow_f', float(best[2])))

MOUTH_R = dict(arm_f=0.3, elbow_f=-2.7)
CHEST_L = dict(arm_b=-0.35, elbow_b=-1.55)
CHEST_R = dict(arm_f=-0.35, elbow_f=-1.55)

def pov_torch(c, t, ang, on=True, shake=0.0):
    """bottom of frame: Leo's fist with the flashlight, sleeve dripping; returns the bulb tip"""
    sx, sy = shake_offset(t, shake)
    bx, by = 560 + 30 * math.sin(t * 1.1) + sx, 1880 + 10 * math.sin(t * 1.7) + sy
    thick_line(c, (bx + 140, 2100), (bx, by), 150, LOOKS['leo_w']['jacket'])
    draw_flashlight(c, bx, by - 20, 1.7, rot=ang, on=on)
    setc(c, LOOKS['leo_w']['skin']); circle(c, bx - 30, by - 10, 62); c.fill()
    setc(c, '#C9946C'); c.set_line_width(5)
    for j in range(3):
        c.move_to(bx - 70 + j * 26, by - 50); c.line_to(bx - 64 + j * 26, by + 20); c.stroke()
    return (bx + math.cos(ang) * 100, by - 20 + math.sin(ang) * 100)

def hands_on_cam(c, x, y, s, look='leo_w'):
    """two hands holding the side-view camcorder from below, sleeves rising from the bottom edge"""
    skin = LOOKS[look]['skin']
    for (hx, hy, ex) in ((x - 170 * s, y + 140 * s, x - 330 * s), (x + 260 * s, y + 110 * s, x + 420 * s)):
        thick_line(c, (ex, 2100), (hx, hy + 40 * s), 120 * s, LOOKS[look]['jacket'])
        setc(c, skin); ellipse(c, hx, hy, 70 * s, 52 * s); c.fill()
        setc(c, '#C9946C'); c.set_line_width(4 * s)
        for j in range(3):
            c.move_to(hx - 40 * s + j * 26 * s, hy - 46 * s); c.line_to(hx - 36 * s + j * 26 * s, hy - 14 * s); c.stroke()

def tape_scene_bg(b, t, cx=540, cy=900, z=1.0, shaft=0.9, amb=0.3):
    camera(b, z, cx, cy)
    flooded_office(b, t, shaft=shaft, amb=amb)

def handheld(t, amt=1.0):
    return (amt * (9 * math.sin(t * 2.3) + 5 * math.sin(t * 5.1)), amt * (7 * math.sin(t * 1.9 + 1) + 4 * math.sin(t * 4.3)),
            amt * 0.012 * math.sin(t * 1.6))

def tape_boy_pose(t, talk, k=0.0):
    p = default_pose()
    p.update(arm_f=1.5, elbow_f=0.9, arm_b=0.2, elbow_b=0.2,
             look=(0.35 * math.sin(t * 1.3), 0.05), brow=1.0, blink=blink_at(t, 5), mouth=0.35 * talk_at(t, talk))
    return p

def tape_face(ctx, x0, y0, w, h, t, talk=False, noise=1.0):
    """what the LCD shows: the boy, close, lit from below by his own flashlight, in a dark drowned office"""
    vgrad(ctx, x0, y0, w, h, '#1E2A2E', '#0A1012')
    setc(ctx, '#2C363A'); ctx.rectangle(x0, y0 + h * 0.55, w * 0.35, h * 0.1); ctx.fill()
    setc(ctx, '#2C363A'); ctx.rectangle(x0 + w * 0.7, y0 + h * 0.5, w * 0.3, h * 0.12); ctx.fill()
    s = w / 330 * 0.95
    draw_character(ctx, x0 + w * 0.5, y0 + h * 0.5 + 440 * s, s, 'tape_boy', tape_boy_pose(t, talk), facing=0)
    glow(ctx, x0 + w * 0.5, y0 + h * 1.05, w * 0.55, '#FFE9B0', 0.35)
    setc(ctx, '#000000', 0.18)
    for yy in range(int(y0), int(y0 + h), 4):
        ctx.rectangle(x0, yy, w, 1.5); ctx.fill()
    rng = np.random.default_rng(int(t * 30))
    for _ in range(int(30 * noise)):
        setc(ctx, '#FFFFFF', 0.15); ctx.rectangle(rng.uniform(x0, x0 + w), rng.uniform(y0, y0 + h), rng.uniform(2, 8), 1.5); ctx.fill()
    ctx.select_font_face(OSD_FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(h * 0.09); setc(ctx, '#F2F2F2')
    ctx.move_to(x0 + w * 0.05, y0 + h * 0.93); ctx.show_text('JUN 14 1996')

# ---------------------------------------------------------------- scenes
def sc_hook(ctx, t):
    """wide: two soaked brothers treading black water in the drowned office; red phone lights blinking all around"""
    lt = t - S[0]
    k = ease(prog(lt, 0, DURS[0] + 0.1 + DURS[1] * 0.0))
    h = Office()
    z, cx, cy = lerp(1.45, 1.8, k), lerp(560, 580, k), lerp(880, 870, k)
    def bg(b, t):
        camera(b, z, cx, cy)
        flooded_office(b, t, h=h, phones=1.0, shaft=0.55, amb=0.16,
                       ripples=[(0.85, 2.45, (lt * 0.7) % 1), (-0.55, 1.9, (lt * 0.7 + 0.5) % 1)])
    def fg(c, t):
        camera(c, z, cx, cy)
        pl = default_pose(); pl.update(tread(t)); pl.update(look=(0.6, 0.1), brow=1.0, blink=blink_at(t, 1))
        pm = default_pose(); pm.update(tread(t, 1.3)); pm.update(look=(-0.4, 0.4), brow=1.0, blink=blink_at(t, 3))
        kid_in_office(c, h, 0.85, 2.45, 'max_w', t, pm)
        kid_in_office(c, h, -0.55, 1.9, 'leo_w', t, pl)
    cine.frame(ctx, t, bg, fg, blur=2, rim=RED_RIM, shade=False, dust=0.0, vig=0.8)
    flash(ctx, lt, 0.8, 0.35, '#000000')

def sc_touch(ctx, t):
    """Max close, frozen, eyes down; a long dark shape slides away under the surface, lit only by red phone lights"""
    lt = t - S[1]
    wy = 1600
    sx = lerp(1450, -400, ease(prog(lt, 0.4, DURS[1] + 0.2)))
    def bg(b, t):
        camera(b, 1.35, 640, 820)
        flooded_office(b, t, phones=1.0, shaft=0.35, amb=0.1)
    def fg(c, t):
        camera(c, 1.03 + 0.07 * ease(prog(lt, 0, DURS[1])), 540, 1020)
        p = default_pose(); p.update(CHEST_L); p.update(CHEST_R)
        p.update(look=(0.1, 0.85), brow=1.0, blink=0.0, mouth=0.25)
        def draw(cc):
            draw_character(cc, 540, 2400, 2.45, 'max_w', p, facing=0)
        in_water(c, draw, wy, t, 540, 400)
        c.save(); c.rectangle(0, wy + 6, W, H); c.clip()
        g = cairo.LinearGradient(sx - 200, 0, sx + 560, 0)
        g.add_color_stop_rgba(0, 0.0, 0.01, 0.01, 0.0); g.add_color_stop_rgba(0.3, 0.0, 0.01, 0.01, 0.8)
        g.add_color_stop_rgba(1, 0.0, 0.01, 0.01, 0.0)
        ellipse(c, sx + 180, wy + 180, 480, 70); c.set_source(g); c.fill()
        c.restore()
        c.set_line_width(4); setc(c, '#BFE6EE', 0.45)
        c.move_to(sx - 80, wy + 4); c.curve_to(sx + 40, wy - 10, sx + 200, wy - 10, sx + 360, wy + 4); c.stroke()
        drips_on(c, t, [(480, 930), (610, 950)], 2.0)
        shade_layer(c, 0.2)
    cine.frame(ctx, t, bg, fg, blur=6, rim=RED_RIM, dust=0.0, vig=0.85)

def sc_shh(ctx, t):
    """Leo close in the water, finger to his lips, eyes locked on Max"""
    lt = t - S[2]
    wy = 1650
    def bg(b, t):
        camera(b, 1.35, 440, 820)
        flooded_office(b, t, phones=1.0, shaft=0.35, amb=0.1)
    def fg(c, t):
        camera(c, 1.0 + 0.05 * ease(prog(lt, 0, DURS[2])), 540, 1000)
        p = default_pose(); p.update(arm_b=0.1, elbow_b=0.2)
        p.update(dict(reach_arm(540, 2450, 2.45, (548, 1500))))
        p.update(look=(0.75, 0.15), brow=1.0, blink=blink_at(t, 2), mouth=0.2 * talk_at(t, lt < DURS[2] - 0.2))
        def draw(cc):
            draw_character(cc, 540, 2450, 2.45, 'leo_w', p, facing=0)
            _, hr = front_hands(540, 2450, 2.45, p)
            for col, grow in (('#9C6A48', 5), (LOOKS['leo_w']['skin'], 0)):                    # index finger on his lips
                setc(cc, col); rrect(cc, hr[0] - 15 - grow, 1372 - grow, 30 + 2 * grow, hr[1] - 1372 + grow, 15 + grow); cc.fill()
                circle(cc, hr[0], hr[1] + 6, 36 + grow); cc.fill()
            setc(cc, '#C9946C'); cc.set_line_width(4); cc.move_to(hr[0] - 30, hr[1] + 6); cc.line_to(hr[0] + 26, hr[1] + 6); cc.stroke()
        in_water(c, draw, wy, t, 540, 420)
        drips_on(c, t, [(470, 960), (610, 990), (420, 1080)], 2.0)
        shade_layer(c, 0.15)
    cine.frame(ctx, t, bg, fg, blur=6, rim=RED_RIM, dust=0.0, vig=0.85)

def torch_state(lt):
    if lt < FLICK_T:
        return False
    u = lt - FLICK_T
    return not (u < 0.5 and (u * 13) % 1 < 0.45)

def sc_smack(ctx, t):
    """POV: the dead flashlight in Leo's fist; smack, smack... it flickers on and the beam cuts the dark"""
    lt = t - S[3]
    on = torch_state(lt)
    sh = max([22 * math.exp(-max(0.0, lt - s) * 10) * (lt >= s) for s in SMACKS] + [0.0])
    ang = -math.pi / 2 - 0.05 + 0.25 * ease(prog(lt, FLICK_T + 0.4, DURS[3] + 0.25))
    def bg(b, t):
        camera(b, 1.15, 540, 900)
        tip = (560 + math.cos(ang) * 100, 1860 + math.sin(ang) * 100)
        flooded_office(b, t, beam=(tip[0], tip[1], ang, 0.22, 2000) if on else None, phones=1.0, amb=0.12 if not on else 0.22,
                       shaft=0.35)
    def fg(c, t):
        camera(c, 1.0, 540, 960)
        pov_torch(c, t, ang, on=on, shake=sh)
        if not on:
            shade_layer(c, 0.45)
    cine.frame(ctx, t, bg, fg, blur=2, rim=TORCH_RIM if on else RED_RIM, shade=False, dust=0.1 if on else 0.0, vig=0.85)
    for s in SMACKS:
        flash(ctx, lt - s, 0.12, 0.06)
    flash(ctx, lt - FLICK_T, 0.25, 0.08, '#FFF6C8')

def sc_still(ctx, t):
    """a ringing desk phone... stops dead. Then the wide: every red light out, the black water flat as glass"""
    lt = t - S[4]
    split = DURS[4] * 0.42
    ring = 1.0 if lt < PHONES_OFF else 0.0
    if lt < split:
        def bg(b, t):
            camera(b, 1.0 + 0.05 * ease(prog(lt, 0, split)), 540, 1000)
            desk_phone_close(b, t, ring=ring, led=ring)
            if lt < PHONES_OFF:
                return
            g = cairo.RadialGradient(560, 780, 50, 560, 780, 700)
            g.add_color_stop_rgba(0, 1, 0.95, 0.75, 0.12); g.add_color_stop_rgba(1, 1, 0.95, 0.75, 0)
            b.rectangle(0, 0, W, H); b.set_source(g); b.fill()
        cine.frame(ctx, t, bg, None, blur=1, dust=0.08, vig=0.8)
    else:
        u = lt - split
        ang = -math.pi / 2 + 0.25 - 0.3 * ease(prog(u, 0, DURS[4] - split + 0.3))
        def bg(b, t):
            camera(b, 1.05 + 0.08 * ease(prog(u, 0, 4)), 540, 900)
            tip = (560 + math.cos(ang) * 100, 1860 + math.sin(ang) * 100)
            flooded_office(b, t, beam=(tip[0], tip[1], ang, 0.22, 2000), phones=0.0, amb=0.2, shaft=0.6,
                           ripples=[(0.4, 2.2, min(0.99, 0.5 + u * 0.2))])
        def fg(c, t):
            camera(c, 1.0, 540, 960)
            pov_torch(c, t, ang)
        cine.frame(ctx, t, bg, fg, blur=2, rim=None, shade=False, dust=0.1, vig=0.85)

def sc_climb(ctx, t):
    """both brothers up on a desk, dripping; Max points out at the water... a plastic bag floats in the beam"""
    lt = t - S[5]
    split = DURS[5] * SPLIT5
    if lt < split:
        k = ease(prog(lt, 0, split))
        def bg(b, t):
            camera(b, 1.4, 760, 860)
            flooded_office(b, t, phones=0.0, shaft=0.7, amb=0.2,
                           beam=(300, 1300, -0.25, 0.25, 1800))
        def fg(c, t):
            camera(c, 1.0 + 0.04 * k, 540, 1000)
            pl = default_pose(); pl.update(arm_f=0.8, elbow_f=0.55, arm_b=0.2, elbow_b=0.3)
            pl.update(look=(1, 0.15), brow=0.9, blink=blink_at(t, 1))
            pts = draw_character(c, 330, 1950, 1.55, 'leo_w', pl, facing=1)
            hx, hy = pts['hand_f']
            draw_flashlight(c, hx + 10, hy, 1.0, rot=0.55, on=True)
            setc(c, LOOKS['leo_w']['skin']); circle(c, hx, hy, 22); c.fill()
            draw_beam(c, (hx + 60, hy + 40), (math.cos(0.55), math.sin(0.55)), length=900, spread=0.25, alpha=0.3)
            pm = default_pose()
            point = ease(prog(lt, split * 0.45, split * 0.6))
            pm.update(arm_f=lerp(0.2, 1.75, point), elbow_f=lerp(0.3, 0.0, point), arm_b=0.15, elbow_b=0.2,
                      look=(1, lerp(0.0, 0.2, point)), brow=1.0, blink=blink_at(t, 3), mouth=0.3 * point)
            draw_character(c, 790, 1950, 1.2, 'max_w', pm, facing=1)
            drips_on(c, t, [(300, 1080), (360, 1160), (780, 1300), (820, 1380)], 1.5)
            setc(c, '#39444A'); c.rectangle(-40, 1680, W + 80, 400); c.fill()                     # partition in front of the desk
            setc(c, '#4A565C'); c.rectangle(-40, 1660, W + 80, 26); c.fill()
            setc(c, '#2E373C'); c.set_line_width(4)
            for x in range(60, W, 160):
                c.move_to(x, 1700); c.line_to(x, 1940); c.stroke()
        cine.frame(ctx, t, bg, fg, blur=5, rim=TORCH_RIM, dust=0.1, vig=0.8)
    else:
        u = lt - split
        def bg(b, t):
            camera(b, 1.0 + 0.15 * ease(prog(u, 0, DURS[5] - split + 0.25)), 540, 980)
            vgrad(b, 0, 0, W, H, '#0F262B', '#050C0E')
            g = cairo.RadialGradient(560, 980, 20, 560, 980, 640)
            g.add_color_stop_rgba(0, 1, 0.95, 0.75, 0.32); g.add_color_stop_rgba(1, 1, 0.95, 0.75, 0)
            b.rectangle(0, 0, W, H); b.set_source(g); b.fill()
            b.set_line_width(3)
            for kk in range(14):
                y = 300 + kk * 110 + 8 * math.sin(t * 1.3 + kk)
                setc(b, '#7FB8C4', 0.08); b.move_to(0, y)
                for x in range(0, W + 40, 40):
                    b.line_to(x, y + 10 * math.sin(x * 0.012 + t * 1.6 + kk))
                b.stroke()
            setc(b, '#C9D2CF', 0.5); poly(b, [(120, 500), (340, 460), (370, 540), (150, 590)]); b.fill()
            for kk in range(3):
                ph = (u * 0.45 + kk / 3) % 1
                b.set_line_width(4); setc(b, '#BFE6EE', 0.4 * (1 - ph))
                ellipse(b, 560, 1010, 260 + 340 * ph, 80 + 120 * ph); b.stroke()
            y = 990 + 12 * math.sin(t * 1.8)
            draw_bag(b, 560, y, 1.25, rot=-0.08 + 0.05 * math.sin(t * 0.9), t=t)
            setc(b, '#0F262B', 0.35); ellipse(b, 560, y + 150, 330, 50); b.fill()
        cine.frame(ctx, t, bg, None, blur=1, dust=0.1, vig=0.85)

def sc_camera(ctx, t):
    """close: the camcorder out of the bag in Leo's wet hands, dripping; the cassette clunks up out of the top"""
    lt = t - S[6]
    up = ease(prog(lt, *TAPE_UP))
    def bg(b, t):
        camera(b, 1.6, 600, 820)
        flooded_office(b, t, phones=0.0, shaft=0.8, amb=0.24)
    def fg(c, t):
        camera(c, 1.0 + 0.05 * ease(prog(lt, 0, DURS[6])), 540, 1000)
        x, y, s = 470, 1060, 1.35
        hands_on_cam(c, x, y, s)
        draw_camcorder(c, x, y, s, rot=-0.05, lcd_open=False, tape_up=up, wet=1.0 - 0.4 * prog(lt, 0, DURS[6]), t=t)
        drips_on(c, t, [(300, 1230), (520, 1250), (760, 1220), (880, 1180)], 1.6)
    cine.frame(ctx, t, bg, fg, blur=7, rim=TORCH_RIM, dust=0.0, vig=0.8)

def sc_play(ctx, t):
    """push in on the flip-out screen: a thumb on PLAY, blue screen, snow... then the boy's face"""
    lt = t - S[7]
    k = ease(prog(lt, PLAY_T, DURS[7] - 0.5))
    x, y, s = 560, 1000, 1.5
    lx, ly = x + (-235 + 165) * s, y + (-88 + 105) * s                 # LCD centre
    z = lerp(1.0, 2.45, k)
    def screen(cc, x0, y0, w, h):
        if lt < PLAY_T:
            setc(cc, '#1A3FB0'); cc.rectangle(x0, y0, w, h); cc.fill()
            text_at(cc, 'PLAY', x0 + w / 2, y0 + h / 2 + 12, 34, '#FFFFFF', font=OSD_FONT)
        elif lt < PLAY_T + 0.45:
            rng = np.random.default_rng(int(t * 30))
            setc(cc, '#202020'); cc.rectangle(x0, y0, w, h); cc.fill()
            for _ in range(500):
                setc(cc, '#FFFFFF' if rng.random() < 0.5 else '#000000', 0.7)
                cc.rectangle(rng.uniform(x0, x0 + w), rng.uniform(y0, y0 + h), 4, 2); cc.fill()
        else:
            tape_face(cc, x0, y0, w, h, t, talk=False)
    def bg(b, t):
        camera(b, 1.6, 600, 820)
        flooded_office(b, t, phones=0.0, shaft=0.6, amb=0.18)
    def fg(c, t):
        camera(c, z, lerp(540, lx, k), lerp(1000, ly, k))
        hands_on_cam(c, x, y, s)
        draw_camcorder(c, x, y, s, lcd_open=True, screen=screen, wet=0.4, t=t)
        if lt < PLAY_T + 0.35:                                                            # the thumb pressing PLAY on top
            press = clamp(1 - abs(lt - PLAY_T + 0.1) / 0.25)
            away = ease(prog(lt, PLAY_T + 0.05, PLAY_T + 0.35))
            tx, ty = x - 40 * s - 160 * away, y - 175 * s + 18 * press - 200 * away
            thick_line(c, (tx - 300, ty - 120), (tx, ty), 80, LOOKS['leo_w']['jacket'])
            setc(c, LOOKS['leo_w']['skin']); ellipse(c, tx, ty, 44, 34); c.fill()
    cine.frame(ctx, t, bg, fg, blur=7, rim=COLD_RIM, dust=0.0, vig=0.75)
    glow(ctx, W / 2, H / 2, 700, '#9FC8FF', 0.08 * (lt > PLAY_T))

def sc_tape_boy(ctx, t):
    """full frame tape: the boy whispering into the lens, flashlight under his chin, the drowned office behind him"""
    lt = t - S[8]
    dx, dy, rot = handheld(t, 1.2)
    def bg(b, t):
        camera(b, 1.3, 520 - dx, 820 - dy, rot=rot)
        flooded_office(b, t, shaft=0.5, amb=0.22)
    def fg(c, t):
        camera(c, 1.0, 540 - dx * 1.4, 1000 - dy * 1.4, rot=rot)
        p = tape_boy_pose(t, lt < DURS[8] - 0.2)
        draw_character(c, 540, 2450, 2.5, 'tape_boy', p, facing=0)
        g = cairo.RadialGradient(540, 1550, 50, 540, 1550, 700)                            # under-chin torch light
        g.add_color_stop_rgba(0, 1, 0.92, 0.7, 0.35); g.add_color_stop_rgba(1, 1, 0.92, 0.7, 0)
        c.save(); c.set_operator(cairo.OPERATOR_ATOP); c.rectangle(0, 0, W, H); c.set_source(g); c.fill(); c.restore()
    cine.frame(ctx, t, bg, fg, blur=5, rim=('#FFE9B0', 0.4, 0, 6), dust=0.0, vig=0.85)
    vhs_overlay(ctx, t, label='PLAY')

def sc_tape_office(ctx, t):
    """tape: the camera turns away from him and pans the office... the same desks, the same jagged hole"""
    lt = t - S[9]
    k = ease(prog(lt, 0, DURS[9] + 0.2))
    dx, dy, rot = handheld(t, 1.0)
    h = Office()
    hp = h.P(O_HOLE[0], OYC, O_HOLE[1])
    def bg(b, t):
        camera(b, lerp(1.0, 1.55, k), lerp(380, hp[0], k) - dx, lerp(1000, hp[1] + 220, k) - dy, rot=rot)
        flooded_office(b, t, h=h, shaft=1.0, amb=0.3)
    cine.frame(ctx, t, bg, None, blur=2, dust=0.0, vig=0.8)
    vhs_overlay(ctx, t, label='PLAY')

def sc_date(ctx, t):
    """tape, frozen on a dim frame; push in on the date burned into the corner: JUN 14 1996"""
    lt = t - S[10]
    k = ease(prog(lt, 0.2, DURS[10] * 0.7))
    def bg(b, t):
        camera(b, 1.2, 540, 900)
        flooded_office(b, t, shaft=0.8, amb=0.26)
    cine.frame(ctx, t, bg, None, blur=3, dust=0.0, vig=0.8)
    vhs_overlay(ctx, t, osd=False)
    darken(ctx, 0.25 * k)
    ctx.save()
    camera(ctx, lerp(1.0, 2.0, k), lerp(540, 330, k), lerp(960, 1810, k))
    vhs_overlay(ctx, t, label=None, amt=0.0)
    ctx.restore()

def sc_tape_pan(ctx, t):
    """tape: a whip pan across the black water, settling on a desk on the far side; the camcorder zooms in"""
    lt = t - S[11]
    k = ease(prog(lt, 0.2, 1.3))
    zk = ease(prog(lt, 1.2, DURS[11] + 0.2))
    dx, dy, rot = handheld(t, 0.8)
    h = Office()
    dpx, dpy = h.P(1.7, 0.3, 5.4)
    def bg(b, t):
        camera(b, lerp(1.0, 2.2, zk), lerp(200, dpx, k) - dx, lerp(900, dpy - 60, k) - dy, rot=rot)
        flooded_office(b, t, h=h, shaft=0.8, amb=0.28)
    blur = 2 + int(10 * math.sin(math.pi * clamp(prog(lt, 0.2, 1.3))))
    cine.frame(ctx, t, bg, None, blur=blur, dust=0.0, vig=0.8)
    vhs_overlay(ctx, t, label='PLAY')

def sc_tape_us(ctx, t):
    """tape, zoomed in: two boys climbing up onto that desk. The bigger one holds a flashlight. It's them."""
    lt = t - S[12]
    zk = ease(prog(lt, 0, DURS[12] + 0.35))
    dx, dy, rot = handheld(t, 0.7)
    h = Office()
    dpx, dpy = h.P(1.7, 0.3, 5.4)
    z, cx, cy = lerp(2.7, 3.7, zk), dpx - dx * 0.5, dpy - 50 - dy * 0.5
    climb = ease(prog(lt, 0.3, 2.6))
    def bg(b, t):
        camera(b, z, cx, cy, rot=rot)
        flooded_office(b, t, h=h, shaft=0.8, amb=0.3, ripples=[(1.3, 5.1, (lt * 0.8) % 1)])
    def fg(c, t):
        camera(c, z, cx, cy, rot=rot)
        lfx, lfy = h.P(2.0, 0.3, 5.6)
        s = 0.36 * h.f / 620 / 5.6 * 2.4
        pl = default_pose(); pl.update(arm_f=1.0, elbow_f=0.3, arm_b=1.2, elbow_b=0.5, look=(-1, 0.3))
        pts = draw_character(c, lfx, lfy, s, 'leo_w', pl, facing=-1)
        hx, hy = pts['hand_f']
        draw_flashlight(c, hx, hy, 0.6 * s * 1.6, rot=math.pi - 0.6, on=True)
        draw_beam(c, (hx - 40 * s, hy + 20 * s), (math.cos(math.pi - 0.6), math.sin(math.pi - 0.6)), length=500 * s * 1.6,
                  spread=0.3, alpha=0.3)
        mfx, mwy = h.P(1.45, 0, 5.2)
        mtop = h.P(1.45, 0.3, 5.3)[1]
        ms = s * 0.8
        fy = lerp(mwy + 260 * ms, mtop, climb)
        pm = default_pose(); pm.update(arm_f=lerp(2.6, 0.4, climb), elbow_f=lerp(0.4, 0.3, climb),
                                       arm_b=lerp(2.5, 1.0, climb), elbow_b=0.4, look=(1, -0.2))
        def draw(cc):
            draw_character(cc, mfx, fy, ms, 'max_w', pm, facing=1)
        if climb < 0.95:
            in_water(c, draw, mwy, t, mfx, 120 * ms * 2.4)
        else:
            draw(c)
    cine.frame(ctx, t, bg, fg, blur=2, rim=TORCH_RIM, shade=False, dust=0.0, vig=0.8)
    vhs_overlay(ctx, t, label='PLAY')

def sc_thats_us(ctx, t):
    """Max close, up on the desk, face lit cold blue by the little screen; whispering"""
    lt = t - S[13]
    def bg(b, t):
        camera(b, 1.5, 640, 820)
        flooded_office(b, t, phones=0.0, shaft=0.5, amb=0.14)
    def fg(c, t):
        camera(c, 1.03 + 0.08 * ease(prog(lt, 0, DURS[13] + 0.3)), 540, 1020)
        p = default_pose(); p.update(CHEST_L); p.update(CHEST_R)
        p.update(look=(0.0, 0.75), brow=1.0, blink=0.0, mouth=0.3 * talk_at(t, lt < DURS[13] - 0.2))
        draw_character(c, 540, 2420, 2.45, 'max_w', p, facing=0)
        g = cairo.RadialGradient(540, 1900, 50, 540, 1900, 900)
        g.add_color_stop_rgba(0, 0.6, 0.8, 1.0, 0.4); g.add_color_stop_rgba(1, 0.6, 0.8, 1.0, 0)
        c.save(); c.set_operator(cairo.OPERATOR_ATOP); c.rectangle(0, 0, W, H); c.set_source(g); c.fill(); c.restore()
        drips_on(c, t, [(480, 930), (610, 950)], 2.0)
    cine.frame(ctx, t, bg, fg, blur=6, rim=COLD_RIM, dust=0.0, vig=0.85)
    glow(ctx, 540, 1950, 500, '#9FC8FF', 0.18)

def sc_rec(ctx, t):
    """the camcorder from the front, its lens staring at us... the red light on top blinks on by itself"""
    lt = t - S[14]
    rec = 1.0 if lt > REC_T else 0.0
    k = ease(prog(lt, 0, DURS[14] + 0.2))
    def bg(b, t):
        camera(b, 1.6, 600, 820)
        flooded_office(b, t, phones=0.0, shaft=0.4, amb=0.12)
    def fg(c, t):
        camera(c, lerp(1.0, 1.35, k), 540, lerp(960, 900, k))
        skin = LOOKS['leo_w']['skin']
        for (hx, sx) in ((540 - 300, 540 - 420), (540 + 300, 540 + 420)):
            thick_line(c, (sx, 2100), (hx, 1150), 130, LOOKS['leo_w']['jacket'])
            setc(c, skin); ellipse(c, hx, 1080, 70, 95); c.fill()
        camcorder_front(c, 540, 960, 1.2, rec=rec, t=t)
    cine.frame(ctx, t, bg, fg, blur=7, rim=('#FF6A5A', 0.45, 0, -5) if rec else COLD_RIM, dust=0.0, vig=0.85)
    flash(ctx, lt - REC_T, 0.3, 0.1, '#FF2A1F')
    if lt > DURS[14] + 0.05:
        darken(ctx, 1.0)

def sc_end(ctx, t):
    end_card(ctx, EP, t, 'PART 7?', 'BACKROOMS')

TIMELINE = [
    (0, S[1], sc_hook, 1640),
    (S[1], S[2], sc_touch, 600),
    (S[2], S[3], sc_shh, 1760),
    (S[3], S[4], sc_smack, 1440),
    (S[4], S[5], sc_still, 1440),
    (S[5], S[6], sc_climb, 1830),
    (S[6], S[7], sc_camera, 1700),
    (S[7], S[8], sc_play, 1700),
    (S[8], S[9], sc_tape_boy, 1560),
    (S[9], S[10], sc_tape_office, 1500),
    (S[10], S[11], sc_date, 1440),
    (S[11], S[12], sc_tape_pan, 1500),
    (S[12], S[13], sc_tape_us, 1500),
    (S[13], S[14], sc_thats_us, 600),
    (S[14], END + 0.0001, sc_rec, 1700),
    (END, DUR + 1, sc_end, None),
]

# ---------------------------------------------------------------- audio
def room_echo(x, delays=(0.11, 0.23, 0.37), gains=(0.35, 0.22, 0.12)):
    out = np.concatenate([x, np.zeros(int(0.5 * SR))])
    for d, g in zip(delays, gains):
        j = int(d * SR); out[j:j + len(x)] += x * g
    return out

def voice_track():
    voice = np.zeros(int(DUR * SR) + SR * 2)
    for i in range(len(DURS)):
        x = load_audio(HERE / 'vo' / f'l{i:02d}.mp3')
        if i in TAPE_LINES:
            x = radio_filter(x, 450, 3800) * 1.2                     # tiny camcorder speaker
        else:
            x = room_echo(x, (0.07, 0.15), (0.12, 0.06))              # big wet room
        j = int(S[i] * SR); voice[j:j + len(x)] += x[:len(voice) - j]
    return voice[:int(DUR * SR) + SR]

def build_sfx():
    tr = Track(DUR)
    rng = np.random.default_rng(16)
    def lapping(t0, d, g=0.12):
        t = tr.t(d)
        tr.add(t0, tr.lowpass(rng.standard_normal(len(t)), 60) * 3 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.35 * t)) ** 2, g)
    def drip(t0, g=0.12):
        t = tr.t(0.15)
        tr.add(t0, np.sin(2 * np.pi * 1300 * (1 - 0.3 * t / 0.15) * t) * np.exp(-t * 40), g)
    def click(t0, g=0.4, f=2500):
        t = tr.t(0.04)
        tr.add(t0, rng.standard_normal(len(t)) * np.exp(-t * 200) + np.sin(2 * np.pi * f * t) * np.exp(-t * 150), g)
    def thump(t0, g=0.5):
        t = tr.t(0.2)
        tr.add(t0, np.sin(2 * np.pi * 90 * t) * np.exp(-t * 25) + tr.lowpass(rng.standard_normal(len(t)), 10) * np.exp(-t * 40), g)
    def ring(t0, d, g=0.1, det=1.0):
        t = tr.t(d)
        s = (np.sin(2 * np.pi * 440 * det * t) + np.sin(2 * np.pi * 480 * det * t)) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 20 * t)))
        cyc = t % 3.0
        gate = ((cyc < 0.4) | ((cyc > 0.6) & (cyc < 1.0))).astype(float)
        env = np.minimum(1, (d - t) / 0.03)
        tr.add(t0, tr.lowpass(s * gate, 3) * env, g)
    def swish(t0, d, g=0.3):
        t = tr.t(d)
        tr.add(t0, tr.lowpass(rng.standard_normal(len(t)), 40) * 3 * np.sin(np.pi * t / d) ** 2, g)
    def crinkle(t0, d, g=0.25):
        t = tr.t(d)
        n = rng.standard_normal(len(t)); hp = n - tr.lowpass(n, 6)
        tr.add(t0, hp * (rng.random(len(t)) < 0.02) * 6 * np.sin(np.pi * t / d), g)
    def buzz(t0, d, g=0.12):
        t = tr.t(d)
        tr.add(t0, np.sign(np.sin(2 * np.pi * 120 * t)) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 13 * t))), g)
    def whirr(t0, d, g=0.15, f=180):
        t = tr.t(d)
        tr.add(t0, (np.sin(2 * np.pi * f * t + 3 * np.sin(2 * np.pi * 7 * t)) * 0.6 +
                    tr.lowpass(rng.standard_normal(len(t)), 30)) * np.minimum(1, t / 0.1) * np.minimum(1, (d - t) / 0.1), g)
    def hiss(t0, d, g=0.05):
        t = tr.t(d)
        n = rng.standard_normal(len(t)); tr.add(t0, (n - tr.lowpass(n, 4)) * np.minimum(1, t / 0.05) * np.minimum(1, (d - t) / 0.05), g)
    def beep(t0, g=0.3, f=2000, n=2):
        for j in range(n):
            t = tr.t(0.09)
            tr.add(t0 + j * 0.16, np.sin(2 * np.pi * f * t) * np.minimum(1, (0.09 - t) / 0.01), g)
    tr.drone(0, END, 0.07)
    tr.stinger(0.05, 0.7)
    lapping(0, END, 0.14)
    for k in np.arange(0.6, END, 1.37):
        drip(k, 0.08)
    off = S[4] + PHONES_OFF
    for j, det in enumerate((1.0, 0.97, 1.03, 0.94, 1.06)):
        ring(0.0 + j * 0.13, off - j * 0.13, 0.08 if j == 0 else 0.045, det)
    tr.heartbeat(0.4, S[3] + FLICK_T, bpm=125, gain=0.4)
    swish(S[1] + 0.4, DURS[1] + 0.2, 0.4)
    tr.stinger(S[1] + 0.3, 0.45)
    for s in SMACKS:
        thump(S[3] + s, 0.6)
    click(S[3] + FLICK_T, 0.45)
    buzz(S[3] + FLICK_T, 0.5, 0.06)
    tr.stinger(off + 0.4, 0.3)
    crinkle(S[5] + DURS[5] * SPLIT5, DURS[5] * (1 - SPLIT5) + 0.4, 0.3)
    crinkle(S[6], 1.0, 0.3)
    whirr(S[6] + TAPE_UP[0], TAPE_UP[1] - TAPE_UP[0], 0.15, 140)
    click(S[6] + TAPE_UP[1], 0.5, 900)
    click(S[7] + PLAY_T - 0.05, 0.5, 1800)
    whirr(S[7] + PLAY_T, S[13] - S[7] - PLAY_T, 0.05, 90)            # tape transport running
    hiss(S[7] + PLAY_T, S[13] - S[7] - PLAY_T, 0.04)
    tr.heartbeat(S[9], S[12] - S[9], bpm=100, gain=0.3)
    swish(S[11] + 0.2, 1.1, 0.35)
    tr.stinger(S[12] + 1.5, 0.6)
    tr.heartbeat(S[12], END - S[12], bpm=140, gain=0.5)
    beep(S[14] + REC_T, 0.35)
    tr.stinger(S[14] + REC_T, 0.6)
    tr.stinger(END - 0.15, 1.0)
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
