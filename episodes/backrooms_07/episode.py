"""Backrooms — Part 7: "Don't Answer The Voice" (cinematic 2.5D).

Usage (from the repo root, after tools/setup.sh):
  python3 episodes/backrooms_07/episode.py stills      # QA frames -> out/stills
  python3 episodes/backrooms_07/episode.py video       # full render + audio mix -> out/final.mp4

Narrator: Leo (12), first person, voice Callum. Line 0 is the one-sentence recap for new viewers (channel rule).
Lines 6 and 8 are Leo whispering what the chalk says. Line 9 is Max (Callum take, rubberband pitch=1.5
formant=shifted, already applied). Line 14 is a boy's voice from around the corner: the boy from the tape
(pitch=1.3, already applied; muffled + long corridor echo in the mix).
New in this part (engine/back_sets.py): chalk_text (kid's chalk handwriting), chalk_wall (+ spot_dark flashlight
circle), chalk_hall (corridor with chalk projected on both walls, cached layer), underwater_cam, stairwell (+ stair_y),
draw_chalk_stick, hall_corner (end wall + side passage, flashlight spill and a cap-boy shadow on the floor), boy_sil.
Continues straight from Part 6's cliffhanger (the camcorder's red light came on by itself in the drowned office).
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
TEXT = ["My little brother and I are lost in the Backrooms.",
        "That camera's red light had come on by itself. So I threw it into the water.",
        "It sank... still glowing down there. Still recording.",
        "We found a stairwell and climbed until the carpet was dry again.",
        "Yellow walls. Humming lights. And chalk. Everywhere.",
        "The same four words, over and over, in a kid's handwriting.",
        "Don't answer the voice.",
        "Further on, the writing got messy. Like he wrote it in the dark.",
        "It knows your name. It learns your answers.",
        '"Leo... did the boy from the tape write this?"',
        "I didn't answer. Because I'd just found the last one.",
        "The chalk was still on the floor. Still rolling.",
        "And it was written to me. Leo, don't answer it.",
        "Then a boy's voice called from around the corner.",
        '"Leo? Is that you?"']
EP = Episode(TEXT, DURS, gaps={0: 0.15, 1: 0.25, 2: 0.3, 3: 0.2, 4: 0.25, 5: 0.15, 6: 0.55, 7: 0.15, 8: 0.5, 9: 0.25,
                               10: 0.2, 11: 0.2, 12: 0.6, 13: 0.25})
S, DURS, END, DUR = EP.S, EP.durs, EP.end, EP.dur
cine = Cine()
RED_RIM = ('#FF6A5A', 0.4, -6, -4)
TORCH_RIM = ('#FFF2C4', 0.45, 0, -6)
YEL_RIM = ('#FFF2B0', 0.35, -5, -4)
SPLIT1 = 2.55                          # s into line 1: cut from the red light to the throw
THROW = (0.25, 0.75, 1.0)              # s into the throw shot: wind-up start, release, arm follow-through end
SPLASH_T = 1.55                        # s into the throw shot: it hits the water
FOUND_T = 0.55                         # fraction of line 10: Leo's eyes find the last one

def flash(ctx, lt, a=0.25, d=0.12, col='#FFFFFF'):
    if 0 <= lt < d:
        setc(ctx, col, a * (1 - lt / d)); ctx.rectangle(0, 0, W, H); ctx.fill()

def darken(ctx, a):
    if a > 0:
        setc(ctx, '#000000', a); ctx.rectangle(0, 0, W, H); ctx.fill()

def shade_layer(c, a, col='#020405'):
    if a > 0:
        c.save(); c.set_operator(cairo.OPERATOR_ATOP); setc(c, col, a); c.paint(); c.restore()

def R(txt, x, y, size, rot=0.0, mess=0.2, seed=1, rev=1.0, a=0.8, sag=0.0):
    return (txt, x, y, size, rot, mess, seed, rev, a, sag)

# the wall full of the same four words (line 5/6)
WORDS = [R("DON'T ANSWER THE VOICE", 110, 400, 82, -0.03, 0.15, 31),
         R("DON'T ANSWER THE VOICE", 140, 540, 76, 0.02, 0.2, 32),
         R("DON'T ANSWER THE VOICE", 100, 680, 84, 0.0, 0.15, 33),
         R("DON'T ANSWER THE VOICE", 150, 820, 74, -0.04, 0.25, 34),
         R("DON'T ANSWER THE VOICE", 110, 960, 80, 0.03, 0.2, 35),
         R("DON'T ANSWER THE VOICE", 130, 1100, 78, -0.02, 0.2, 36),
         R("DON'T ANSWER THE VOICE", 110, 1240, 76, 0.02, 0.3, 37)]
# further on: crooked, overlapping, written in the dark (line 7/8)
MESSY = [R("DON'T ANSWER", 60, 420, 120, 0.12, 0.7, 41, sag=0.4), R("THE VOICE", 520, 560, 110, -0.2, 0.8, 42, sag=0.5),
         R("DON'T", 90, 700, 130, -0.1, 0.9, 43), R("ANSWER", 380, 760, 100, 0.25, 0.9, 44, sag=0.6),
         R("DONT ANSWER THE VO", 40, 1180, 96, -0.06, 1.0, 45, sag=0.8), R("DON'T", 700, 1290, 90, 0.3, 1.0, 46)]
KNOWS = [R("IT KNOWS", 120, 520, 150, -0.05, 0.6, 51, a=0.9), R("YOUR NAME", 160, 690, 150, 0.04, 0.65, 52, a=0.9),
         R("IT LEARNS", 90, 950, 140, 0.06, 0.75, 53, a=0.9, sag=0.3), R("YOUR ANSWERS", 70, 1110, 130, -0.04, 0.85, 54, a=0.9, sag=0.5)]
OLD = [R("DON'T ANSWER THE VOICE", 80, 380, 80, -0.03, 0.3, 61, a=0.35), R("DON'T ANSWER THE VOICE", 160, 500, 76, 0.03, 0.4, 62, a=0.3)]
LAST = [R("LEO,", 120, 790, 210, -0.04, 0.35, 71, a=1.0), R("DON'T ANSWER IT", 60, 1010, 128, 0.03, 0.4, 72, a=1.0, sag=0.25)]

def tail_stroke(c, x0, y0, y1, a=1.0, seed=3):
    """the last chalk stroke, trailing down the wall where the hand dropped away"""
    rng = np.random.default_rng(seed)
    for pas in range(3):
        c.set_line_width(rng.uniform(7, 11)); setc(c, CHALK, a * 0.35)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(x0, y0)
        n = 12
        for k in range(1, n + 1):
            u = k / n
            c.line_to(x0 + 40 * u + 12 * math.sin(u * 7 + pas) + rng.uniform(-3, 3), y0 + (y1 - y0) * u)
        c.stroke()

def pov_torch(c, t, ang, x=560, on=True):
    """bottom of frame: Leo's fist with the flashlight; returns the bulb tip"""
    bx, by = x + 30 * math.sin(t * 1.1), 1880 + 10 * math.sin(t * 1.7)
    thick_line(c, (bx + 140, 2100), (bx, by), 150, LOOKS['leo_w']['jacket'])
    draw_flashlight(c, bx, by - 20, 1.7, rot=ang, on=on)
    setc(c, LOOKS['leo_w']['skin']); circle(c, bx - 30, by - 10, 62); c.fill()
    setc(c, '#C9946C'); c.set_line_width(5)
    for j in range(3):
        c.move_to(bx - 70 + j * 26, by - 50); c.line_to(bx - 64 + j * 26, by + 20); c.stroke()
    return (bx + math.cos(ang) * 100, by - 20 + math.sin(ang) * 100)

def desk_partition(c):
    setc(c, '#39444A'); c.rectangle(-40, 1680, W + 80, 400); c.fill()
    setc(c, '#4A565C'); c.rectangle(-40, 1660, W + 80, 26); c.fill()
    setc(c, '#2E373C'); c.set_line_width(4)
    for x in range(60, W, 160):
        c.move_to(x, 1700); c.line_to(x, 1940); c.stroke()

def desk_kids(c, t, leo_pose, max_look=(1, 0.0), max_brow=1.0):
    pts = draw_character(c, 330, 1950, 1.55, 'leo_w', leo_pose, facing=1)
    pm = default_pose(); pm.update(arm_f=0.4, elbow_f=0.6, arm_b=0.15, elbow_b=0.3, look=max_look, brow=max_brow,
                                   blink=blink_at(t, 3))
    draw_character(c, 860, 1950, 1.2, 'max_w', pm, facing=-1)
    drips_on(c, t, [(300, 1080), (360, 1160), (780, 1300), (820, 1380)], 1.5)
    return pts

# ---------------------------------------------------------------- scenes
def sc_recap(ctx, t):
    """dark drowned office: the brothers up on a desk; Leo holds the old camera out, its red light burning"""
    lt = t - S[0]
    k = ease(prog(lt, 0, DURS[0] + 0.2))
    def bg(b, t):
        camera(b, 1.4, 760, 860)
        flooded_office(b, t, phones=0.0, shaft=0.55, amb=0.2)
    def fg(c, t):
        camera(c, 1.0 + 0.06 * k, 540, 1000)
        pl = default_pose(); pl.update(arm_f=1.2, elbow_f=0.55, arm_b=1.1, elbow_b=0.6, look=(1, 0.1), brow=1.0,
                                       blink=blink_at(t, 1))
        pts = desk_kids(c, t, pl, max_look=(-1, 0.1))
        hx, hy = pts['hand_f']
        draw_camcorder(c, hx + 50, hy - 25, 0.3, rec=1.0, lcd_open=False, wet=0.5, t=t)
        desk_partition(c)
        shade_layer(c, 0.12)
    cine.frame(ctx, t, bg, fg, blur=5, rim=RED_RIM, dust=0.0, vig=0.85)
    glow(ctx, 610, 1000, 380, '#FF2A1F', 0.18)
    flash(ctx, lt, 0.9, 0.3, '#000000')

def sc_light(ctx, t):
    """the camcorder from the front, lens staring at us; the little red light burning on top"""
    lt = t - S[1]
    def bg(b, t):
        camera(b, 1.6, 600, 820)
        flooded_office(b, t, phones=0.0, shaft=0.4, amb=0.12)
    def fg(c, t):
        camera(c, 1.1 + 0.12 * ease(prog(lt, 0, SPLIT1)), 540, 960)
        skin = LOOKS['leo_w']['skin']
        for (hx, sx) in ((540 - 300, 540 - 420), (540 + 300, 540 + 420)):
            thick_line(c, (sx, 2100), (hx, 1150), 130, LOOKS['leo_w']['jacket'])
            setc(c, skin); ellipse(c, hx, 1080, 70, 95); c.fill()
        camcorder_front(c, 540, 960, 1.2, rec=1.0, t=t)
    cine.frame(ctx, t, bg, fg, blur=7, rim=('#FF6A5A', 0.45, 0, -5), dust=0.0, vig=0.85)

def throw_arm(u):
    """arm angle through the throw (numeric, no wrapping): hold forward -> wind up overhead -> snap forward"""
    a0, a1, a2, a3 = 1.45, 2.85, 1.25, 0.9
    w0, rel, fin = THROW
    if u < w0:
        return a0, 0.15
    if u < rel:
        k = ease(prog(u, w0, rel))
        return lerp(a0, a1, k), lerp(0.15, 0.9, k)
    k = ease_out(prog(u, rel, fin + 0.25))
    return lerp(a1, a3, k), lerp(0.9, 0.2, k)

def sc_throw(ctx, t):
    """side shot on the desk: Leo winds up and hurls the camera; it tumbles through the dark and splashes down"""
    u = t - S[1] - SPLIT1
    ang, elb = throw_arm(u)
    def bg(b, t):
        camera(b, 1.4, 760, 860)
        flooded_office(b, t, phones=0.0, shaft=0.4, amb=0.14,
                       ripples=[(1.3, 3.2, min(0.99, (u - SPLASH_T) * 0.5))] if u > SPLASH_T else ())
    def fg(c, t):
        camera(c, 1.04, 540, 1000)
        pl = default_pose(); pl.update(arm_f=ang, elbow_f=elb, arm_b=0.6, elbow_b=0.4, look=(1, -0.1 if u < THROW[1] else 0.1),
                                       brow=1.0, blink=0.0, lean=0.12 * ease(prog(u, THROW[1] - 0.1, THROW[1] + 0.2)))
        pts = desk_kids(c, t, pl, max_look=(-1, -0.3 if u < THROW[1] + 0.3 else 0.2))
        hx, hy = pts['hand_f']
        if u < THROW[1]:
            draw_camcorder(c, hx + 40, hy - 10, 0.3, rot=-0.3 * prog(u, THROW[0], THROW[1]), rec=1.0, lcd_open=False, t=t)
            rx, ry = hx + 40, hy - 10
        elif u < SPLASH_T:
            k = prog(u, THROW[1], SPLASH_T)
            sx, sy = pts['hand_f'][0] + 40, pts['hand_f'][1]
            x = lerp(470, 1010, k); y = lerp(560, 1700, k) - 520 * math.sin(math.pi * k) * (1 - k * 0.3)
            draw_camcorder(c, x, y, 0.3 - 0.08 * k, rot=-0.3 + 7.5 * k, rec=1.0, lcd_open=False, t=t)
            glow(c, x, y, 150, '#FF2A1F', 0.35)
        desk_partition(c)
        if u >= SPLASH_T:                                                                   # the splash beyond the partition
            k = prog(u, SPLASH_T, SPLASH_T + 0.7)
            for j in range(14):
                a_ = -math.pi / 2 + (j - 6.5) * 0.17
                d = 260 * k
                px, py = 980 + math.cos(a_) * d * 0.9, 1660 + math.sin(a_) * d * 1.2 + 500 * k * k
                setc(c, '#CFEFF6', 0.8 * (1 - k)); ellipse(c, px, py, 9, 14); c.fill()
            glow(c, 980, 1670, 200, '#FF2A1F', 0.3 * (1 - k * 0.6))
        shade_layer(c, 0.25)
    cine.frame(ctx, t, bg, fg, blur=5, rim=RED_RIM, dust=0.0, vig=0.85)
    flash(ctx, u - SPLASH_T, 0.18, 0.1)

def sc_hold_then_throw(ctx, t):
    if t - S[1] < SPLIT1:
        sc_light(ctx, t)
    else:
        sc_throw(ctx, t)

def sc_sink(ctx, t):
    """under the black water: the camera sinks, red light still burning; it settles on the floor far below"""
    lt = t - S[2]
    d = DURS[2] + 0.3
    sink = ease(prog(lt, 0, d * 0.9))
    land = prog(lt, d * 0.88, d + 0.2)
    def bg(b, t):
        z = 1.0 + 0.1 * ease(prog(lt, 0, d))
        camera(b, z, 540, lerp(960 / z + 2, H - 960 / z - 2, sink))
        underwater_cam(b, t, sink=sink * 0.82, land=land)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.0, vig=0.9)
    flash(ctx, lt, 0.6, 0.15, '#CFEFF6')

def sc_stairs(ctx, t):
    """side section: the brothers climb a concrete stairwell up out of the black water toward a yellow doorway"""
    lt = t - S[3]
    d = DURS[3] + 0.2
    k = prog(lt, 0, d)
    lx = lerp(330, 760, k)
    mx = lx - 230
    cy = stair_y(lx) - 260
    def bg(b, t):
        camera(b, 1.05, lx + 120, cy)
        stairwell(b, t)
    def fg(c, t):
        camera(c, 1.05, lx + 120, cy)
        ph = lt * 7
        pl = walk_pose(ph); pl.update(look=(1, -0.2), brow=0.8, blink=blink_at(t, 1)); pl['arm_b'] = -0.7; pl['elbow_b'] = 0.3
        pm = walk_pose(ph + 1.7); pm.update(look=(1, -0.3), brow=1.0, blink=blink_at(t, 2)); pm['arm_f'] = 1.25; pm['elbow_f'] = 0.1
        draw_character(c, mx, stair_y(mx) + 30, 0.95, 'max_w', pm, facing=1)
        pts = draw_character(c, lx, stair_y(lx) + 30, 1.15, 'leo_w', pl, facing=1)
        drips_on(c, t, [(lx - 20, stair_y(lx) - 500), (mx, stair_y(mx) - 380)], 1.2)
    cine.frame(ctx, t, bg, fg, blur=3, rim=YEL_RIM, dust=0.3, vig=0.8)

def front_walk(t, k=0.0):
    p = default_pose()
    w = math.sin(t * 6 + k)
    p.update(arm_f=0.15 + 0.15 * w, arm_b=0.15 - 0.15 * w, elbow_f=0.2, elbow_b=0.2, bob=-abs(w) * 6)
    return p

def sc_hall(ctx, t):
    """the yellow corridor at last, chalk all along both walls; the brothers walk toward us, staring at it"""
    lt = t - S[4]
    d = DURS[4] + 0.25
    k = ease(prog(lt, 0, d))
    h = Hall()
    z = lerp(1.0, 1.18, k)
    def bg(b, t):
        camera(b, z, 540, 860)
        chalk_hall(b, t, hall=h, flicker=0.15 if lt > 1.2 else 0.0)
    def fg(c, t):
        camera(c, z, 540, 860)
        Z = lerp(4.6, 3.3, k)
        for (X, look, kk, lx) in ((-0.32, 'leo_w', 0.0, -1), (0.3, 'max_w', 1.4, 1)):
            fx, fy = h.feet(X, Z)
            s = h.scale(Z) * (0.82 if look == 'max_w' else 1.0) * 1.7
            p = front_walk(t, kk)
            sway = math.sin(t * 0.9 + kk)
            p.update(look=(lx * (0.8 if sway > 0 else 0.3), -0.2), brow=1.0, blink=blink_at(t, 2 + kk))
            if look == 'leo_w':
                p.update(arm_b=0.35, elbow_b=0.0)
            else:
                p.update(arm_f=0.35, elbow_f=0.0)
            draw_character(c, fx, fy, s, look, p, facing=0)
    cine.frame(ctx, t, bg, fg, blur=2, rim=YEL_RIM, dust=0.4, vig=0.7)

def sc_words(ctx, t):
    """the wall straight on: row after row of the same four words; Leo's fingers touch the chalk, it smears"""
    lt = t - S[5]
    d = DURS[5] + 0.15
    k = ease(prog(lt, 0, d))
    def bg(b, t):
        camera(b, lerp(1.15, 1.02, k), 540, lerp(835, 940, k))
        chalk_wall(b, t, WORDS)
    def fg(c, t):
        camera(c, lerp(1.15, 1.02, k), 540, lerp(835, 940, k))
        reach = ease(prog(lt, d * 0.45, d * 0.75))
        if reach > 0:
            draw_palm(c, 720 + 40 * (1 - reach), lerp(1700, 1010, reach), 0.95, flip=1, look='leo_w', press=reach)
    cine.frame(ctx, t, bg, fg, blur=1, rim=None, shade=False, dust=0.25, vig=0.7)

def sc_read(ctx, t):
    """extreme close: one line of chalk fills the frame. DON'T ANSWER THE VOICE."""
    lt = t - S[6]
    d = DURS[6] + 0.55
    k = ease(prog(lt, 0, d))
    def bg(b, t):
        camera(b, lerp(2.05, 2.35, k), lerp(380, 700, k), 700)
        chalk_wall(b, t, WORDS)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.35, vig=0.85)
    flash(ctx, lt, 0.3, 0.1, '#FFFFFF')

def torch_spot_frame(ctx, t, rows, path, lt, d, zoom=1.0, extra=None):
    """lights out: a flashlight circle moves along `path` [(x, y), ...] over a chalk wall"""
    k = ease(prog(lt, 0, d))
    n = len(path) - 1
    i = min(n - 1, int(k * n)); u = k * n - i
    sx, sy = lerp(path[i][0], path[i + 1][0], ease(u)), lerp(path[i][1], path[i + 1][1], ease(u))
    sx += 10 * math.sin(t * 2.3); sy += 8 * math.sin(t * 3.1)
    def bg(b, t):
        camera(b, zoom, 540, 900)
        chalk_wall(b, t, rows, spot=(sx, sy, 170, 430, 0.93))
        if extra:
            extra(b, t, sx, sy)
    def fg(c, t):
        camera(c, 1.0, 540, 960)
        ang = math.atan2((sy - 900) * zoom + 960 - 1860, (sx - 540) * zoom + 540 - 560)
        pov_torch(c, t, ang, x=560)
    cine.frame(ctx, t, bg, fg, blur=1, rim=TORCH_RIM, shade=False, dust=0.15, vig=0.8)

def sc_messy(ctx, t):
    lt = t - S[7]
    torch_spot_frame(ctx, t, MESSY, [(200, 460), (720, 560), (330, 760), (420, 1220)], lt, DURS[7] + 0.15, zoom=1.0)

def sc_knows(ctx, t):
    lt = t - S[8]
    torch_spot_frame(ctx, t, KNOWS, [(300, 500), (560, 640), (360, 940), (600, 1080)], lt, DURS[8] + 0.4, zoom=1.0)

def sc_max(ctx, t):
    """Max close, staring up at the wall in the flashlight's glow, whispering"""
    lt = t - S[9]
    def bg(b, t):
        camera(b, 1.5, 560, 700)
        chalk_wall(b, t, KNOWS, spot=(380, 700, 160, 520, 0.9))
    def fg(c, t):
        camera(c, 1.03 + 0.07 * ease(prog(lt, 0, DURS[9] + 0.25)), 540, 1020)
        p = default_pose(); p.update(arm_f=-0.35, elbow_f=-1.55, arm_b=0.1, elbow_b=0.2)
        p.update(look=(-0.5, -0.45), brow=1.0, blink=blink_at(t, 3), mouth=0.3 * talk_at(t, lt < DURS[9] - 0.2))
        draw_character(c, 540, 2420, 2.45, 'max_w', p, facing=0)
        g = cairo.RadialGradient(260, 1500, 50, 260, 1500, 900)                              # torch light from the left
        g.add_color_stop_rgba(0, 1, 0.94, 0.75, 0.35); g.add_color_stop_rgba(1, 1, 0.94, 0.75, 0)
        c.save(); c.set_operator(cairo.OPERATOR_ATOP); c.rectangle(0, 0, W, H); c.set_source(g); c.fill(); c.restore()
        shade_layer(c, 0.2)
    cine.frame(ctx, t, bg, fg, blur=6, rim=TORCH_RIM, dust=0.1, vig=0.85)

def sc_leo(ctx, t):
    """Leo close: he doesn't answer. His eyes slide past Max... and stop on something low on the wall"""
    lt = t - S[10]
    d = DURS[10]
    f = FOUND_T * d
    found = ease(prog(lt, f - 0.2, f + 0.15))
    def bg(b, t):
        camera(b, 1.5, 520, 700)
        chalk_wall(b, t, MESSY, spot=(700, 760, 160, 520, 0.9))
    def fg(c, t):
        camera(c, lerp(1.03, 1.2, ease(prog(lt, f, d + 0.2))), 540, lerp(1020, 1000, found))
        p = default_pose(); p.update(arm_f=0.1, elbow_f=0.2, arm_b=0.1, elbow_b=0.2)
        p.update(look=(lerp(0.7, -0.75, found), lerp(-0.1, 0.55, found)), brow=lerp(0.6, 1.0, found),
                 blink=blink_at(t, 1) if found < 0.5 else 0.0)
        draw_character(c, 540, 2450, 2.45, 'leo_w', p, facing=0)
        g = cairo.RadialGradient(800, 1500, 50, 800, 1500, 900)
        g.add_color_stop_rgba(0, 1, 0.94, 0.75, 0.3); g.add_color_stop_rgba(1, 1, 0.94, 0.75, 0)
        c.save(); c.set_operator(cairo.OPERATOR_ATOP); c.rectangle(0, 0, W, H); c.set_source(g); c.fill(); c.restore()
        shade_layer(c, 0.2)
    cine.frame(ctx, t, bg, fg, blur=6, rim=TORCH_RIM, dust=0.1, vig=0.85)

def chalk_floor(b, t, lt):
    """floor-level close: bottom of the wall, fresh chalk trailing down; a chalk stick still rolling on the carpet"""
    vgrad(b, 0, 0, W, 1000, '#D2BD60', '#C4AE52')
    for x in range(0, W + 90, 90):
        setc(b, '#BFA94E', 0.35); b.rectangle(x, 0, 30, 1000); b.fill()
    chalk_text(b, "ANSWER IT", 120, 420, 150, 0.03, 0.4, 72, a=1.0, sag=0.25)
    tail_stroke(b, 835, 440, 960, 1.0)
    setc(b, '#A48F3E'); b.rectangle(0, 960, W, 50); b.fill()
    setc(b, '#8E7A34'); b.rectangle(0, 1004, W, 8); b.fill()
    g = cairo.LinearGradient(0, 1010, 0, H)
    g.add_color_stop_rgba(0, *hexc('#A08A44')); g.add_color_stop_rgba(1, *hexc('#6C5A28'))
    b.rectangle(0, 1010, W, H - 1010); b.set_source(g); b.fill()
    rng = np.random.default_rng(5)
    for _ in range(900):                                                                    # carpet pile
        x, y = rng.uniform(0, W), rng.uniform(1010, H)
        setc(b, '#5E4E22', 0.25); b.rectangle(x, y, 2, 6 + (y - 1010) / 120); b.fill()
    glow(b, 540, 300, 700, '#FFF6C8', 0.25)
    k = ease_out(prog(lt, 0, DURS[11] + 0.6))
    x = lerp(300, 690, k)
    ang = (x - 300) / 22
    for j in range(40):                                                                     # dust trail
        xx = lerp(250, x - 60, j / 40)
        setc(b, '#F3F0E4', 0.35 * rng.random()); circle(b, xx + rng.uniform(-6, 6), 1300 + rng.uniform(-14, 14), rng.uniform(2, 5)); b.fill()
    setc(b, '#F3F0E4', 0.55); ellipse(b, 250, 1300, 50, 12); b.fill()
    draw_chalk_stick(b, x, 1282, 1.8, ang)

def sc_roll(ctx, t):
    lt = t - S[11]
    def bg(b, t):
        camera(b, 1.0 + 0.08 * ease(prog(lt, 0, DURS[11])), 540, 960)
        chalk_floor(b, t, lt)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.3, vig=0.8)

def sc_last(ctx, t):
    """the last one, low on the wall, fresh and bright: LEO, DON'T ANSWER IT (the final stroke drops to the floor)"""
    lt = t - S[12]
    d = DURS[12] + 0.6
    k = ease(prog(lt, 0, d))
    def bg(b, t):
        z = lerp(1.0, 1.18, k)
        camera(b, z, 540, max(960 / z, lerp(960, 980, k)))
        chalk_wall(b, t, OLD + LAST, flicker=0.25 if lt > 1.0 else 0.0)
        tail_stroke(b, 860, 1040, 1345, 1.0)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.3, vig=0.8)
    flash(ctx, lt, 0.25, 0.1)

def sc_corner(ctx, t):
    """POV down the chalk corridor to where it turns: torchlight spills from around the corner, a small shadow"""
    lt = t - S[13]
    d = DURS[13] + 0.25
    k = ease(prog(lt, 0, d))
    sh = ease(prog(lt, d * 0.55, d))
    def bg(b, t):
        camera(b, lerp(1.05, 1.3, k), lerp(560, 600, k), lerp(860, 880, k))
        hall_corner(b, t, shadow=sh, step=0.0, flicker=0.12)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.3, vig=0.85)

def sc_voice(ctx, t):
    """closer on the corner: the shadow stretches, its head tilts... then black"""
    lt = t - S[14]
    d = DURS[14]
    k = ease(prog(lt, 0, d + 0.2))
    def bg(b, t):
        camera(b, lerp(1.6, 1.9, k), lerp(640, 680, k), 900)
        hall_corner(b, t, shadow=1.0, step=k, flicker=0.2, light=1.0 + 0.4 * k)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.2, vig=0.9)
    if lt > d + 0.05:
        darken(ctx, 1.0)

def sc_end(ctx, t):
    end_card(ctx, EP, t, 'PART 8?', 'BACKROOMS')

TIMELINE = [
    (0, S[1], sc_recap, 1830),
    (S[1], S[2], sc_hold_then_throw, 1700),
    (S[2], S[3], sc_sink, 1830),
    (S[3], S[4], sc_stairs, 330),
    (S[4], S[5], sc_hall, 1440),
    (S[5], S[6], sc_words, 1640),
    (S[6], S[7], sc_read, 1640),
    (S[7], S[8], sc_messy, 1500),
    (S[8], S[9], sc_knows, 1500),
    (S[9], S[10], sc_max, 600),
    (S[10], S[11], sc_leo, 600),
    (S[11], S[12], sc_roll, 1650),
    (S[12], S[13], sc_last, 1640),
    (S[13], S[14], sc_corner, 1500),
    (S[14], END + 0.0001, sc_voice, 1500),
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
    for i in range(len(DURS)):
        x = load_audio(HERE / 'vo' / f'l{i:02d}.mp3')
        if i <= 2:
            x = room_echo(x, (0.07, 0.15), (0.12, 0.06))                          # big wet room
        elif i == 14:                                                              # from around the corner
            X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
            X[f > 3000] *= 0.25
            x = np.fft.irfft(X, len(x)) * 0.85
            x = room_echo(x, (0.13, 0.27, 0.42), (0.4, 0.25, 0.14))
        else:
            x = room_echo(x, (0.05, 0.11), (0.08, 0.04))                           # dry corridor
        j = int(S[i] * SR); voice[j:j + len(x)] += x[:len(voice) - j]
    return voice[:int(DUR * SR) + SR]

def build_sfx():
    tr = Track(DUR)
    rng = np.random.default_rng(17)
    HALL = S[3] + DURS[3] * 0.85
    def lapping(t0, d, g=0.12):
        t = tr.t(d)
        tr.add(t0, tr.lowpass(rng.standard_normal(len(t)), 60) * 3 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.35 * t)) ** 2, g)
    def drip(t0, g=0.12):
        t = tr.t(0.15)
        tr.add(t0, np.sin(2 * np.pi * 1300 * (1 - 0.3 * t / 0.15) * t) * np.exp(-t * 40), g)
    def splash(t0, g=0.6):
        t = tr.t(0.9)
        n = rng.standard_normal(len(t))
        tr.add(t0, (tr.lowpass(n, 8) * 2.5 * np.exp(-t * 6) + np.sin(2 * np.pi * 80 * t) * np.exp(-t * 12)), g)
    def swish(t0, d, g=0.3):
        t = tr.t(d)
        tr.add(t0, tr.lowpass(rng.standard_normal(len(t)), 40) * 3 * np.sin(np.pi * t / d) ** 2, g)
    def rumble(t0, d, g=0.25):
        t = tr.t(d)
        tr.add(t0, tr.lowpass(rng.standard_normal(len(t)), 300) * 8 * np.minimum(1, t / 0.3) * np.minimum(1, (d - t) / 0.3), g)
    def bubbles(t0, d, g=0.12):
        for k in np.arange(t0, t0 + d, 0.11):
            t = tr.t(0.06); f = rng.uniform(500, 1100)
            tr.add(k + rng.uniform(0, 0.05), np.sin(2 * np.pi * f * (1 + 2 * t) * t) * np.exp(-t * 50), g * rng.uniform(0.4, 1))
    def thud(t0, g=0.4):
        t = tr.t(0.25)
        tr.add(t0, np.sin(2 * np.pi * 60 * t) * np.exp(-t * 18) + tr.lowpass(rng.standard_normal(len(t)), 20) * np.exp(-t * 30), g)
    def hum(t0, d, g=0.05):
        t = tr.t(d)
        tr.add(t0, (np.sin(2 * np.pi * 120 * t) + 0.4 * np.sin(2 * np.pi * 240 * t) + 0.2 * np.sign(np.sin(2 * np.pi * 120 * t)))
               * np.minimum(1, t / 0.4), g)
    def scratch(t0, d, g=0.12):
        t = tr.t(d)
        n = rng.standard_normal(len(t)); hp = n - tr.lowpass(n, 5)
        env = (0.5 + 0.5 * np.sin(2 * np.pi * 7 * t)) ** 3 * np.minimum(1, (d - t) / 0.05)
        tr.add(t0, hp * env * 2, g)
    def tick(t0, g=0.15):
        t = tr.t(0.03)
        tr.add(t0, (rng.standard_normal(len(t)) - 0) * np.exp(-t * 300), g)
    def click(t0, g=0.4, f=2500):
        t = tr.t(0.04)
        tr.add(t0, rng.standard_normal(len(t)) * np.exp(-t * 200) + np.sin(2 * np.pi * f * t) * np.exp(-t * 150), g)
    # drowned office
    tr.drone(0, END, 0.07)
    tr.stinger(0.05, 0.7)
    lapping(0, S[3] + 0.5, 0.14)
    for k in np.arange(0.6, S[2], 1.37):
        drip(k, 0.08)
    tr.heartbeat(0.3, S[2], bpm=118, gain=0.35)
    u0 = S[1] + SPLIT1
    swish(u0 + THROW[0], THROW[1] - THROW[0] + 0.3, 0.35)
    swish(u0 + THROW[1], SPLASH_T - THROW[1], 0.25)
    splash(u0 + SPLASH_T, 0.7)
    rumble(S[2], DURS[2] + 0.3, 0.3)                                                  # under water
    bubbles(S[2], DURS[2], 0.1)
    thud(S[2] + (DURS[2] + 0.3) * 0.88, 0.35)
    # stairwell
    for k in np.arange(S[3] + 0.1, S[4], 0.29):
        thud(k, 0.18)
    for k in np.arange(S[3] + 0.3, S[4], 0.9):
        drip(k, 0.06)
    # corridor
    hum(HALL, END - HALL, 0.05)
    tr.stinger(S[4] + 2.6, 0.35)
    scratch(S[5] + 0.3, 1.4, 0.1)
    scratch(S[6], DURS[6] + 0.4, 0.13)
    click(S[7] + 0.05, 0.4, 1200)                                                     # lights out
    tr.power_down(S[7], 0.25)
    tr.heartbeat(S[7], S[11] - S[7], bpm=105, gain=0.35)
    tr.stinger(S[8] + 0.2, 0.4)
    # the chalk, still rolling
    for j, k in enumerate(np.arange(0, DURS[11] + 0.6, 0.12)):
        tick(S[11] + k * (1 + 0.08 * j), 0.12 * (1 - k / (DURS[11] + 0.8)))
    tr.stinger(S[11] + 0.15, 0.55)
    tr.stinger(S[12] + DURS[12] * 0.55, 0.6)
    tr.heartbeat(S[12], END - S[12], bpm=140, gain=0.5)
    tr.stinger(S[14] + DURS[14] + 0.1, 1.0)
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
