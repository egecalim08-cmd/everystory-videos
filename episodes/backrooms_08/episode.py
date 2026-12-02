"""Backrooms — Part 8: "Two Of Him" (cinematic 2.5D).

Usage (from the repo root, after tools/setup.sh):
  python3 episodes/backrooms_08/episode.py stills      # QA frames -> out/stills
  python3 episodes/backrooms_08/episode.py video       # full render + audio mix -> out/final.mp4

Narrator: Leo (12), first person, voice Callum. Line 0 is the one-sentence recap for new viewers (channel rule).
Line 1 re-uses Part 7's last clip (the boy's voice around the corner, pitch 1.3) so the episode picks up exactly where
Part 7 cut. Lines 7, 10, 14 are Max (Callum, rubberband pitch=1.5 formant=shifted, already applied); lines 7 and 10
are said by BOTH Maxes at once: l07b/l10b are a pitch-1.44 twin layered a few ms late with corridor echo.
Lines 9 and 13 are Leo whispering. Line 17 is the fake Max repeating "Pancakes. You burned them." (pitch 1.42 twin,
long corridor echo) -- it learned the new answer too.
The password test from the series outline: "What's the dinosaur's name?" -- the Echo heard "Rex" back in Part 4, so
both answer Rex; the new question (breakfast) exposes it, and the one who answers wrong casts the Echo's tall shadow.
"""
import json, math, sys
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
TEXT = ["My little brother and I are lost in the Backrooms, and something here steals voices.",
        '"Leo? Is that you?"',
        "The voice around the corner called my name again. I didn't answer.",
        "Then every light in the hallway went out.",
        "I found Max's hand in the dark and held on tight.",
        "When the lights came back, I was still holding his hand.",
        "But another Max was standing at the end of the hall.",
        '"Leo, it\'s me! That one\'s not me!"',
        "Same jacket. Same voice. Both of them crying.",
        '"What\'s the dinosaur\'s name?"',
        '"Rex."',
        "Both of them. At the exact same time. It learns your answers.",
        "So I asked something we'd never said in here.",
        '"What did I make for breakfast that morning?"',
        '"Pancakes. You burned them."',
        "The other one tilted its head... and said Rex again.",
        "I pulled my brother away and ran. Behind us, it tried again.",
        '"Pancakes. You burned them."']
EP = Episode(TEXT, DURS, gaps={0: 0.15, 1: 0.3, 2: 0.2, 3: 0.35, 4: 0.2, 5: 0.15, 6: 0.3, 7: 0.2, 8: 0.15, 9: 0.2,
                               10: 0.35, 11: 0.2, 12: 0.15, 13: 0.2, 14: 0.3, 15: 0.25, 16: 0.25})
S, DURS, END, DUR = EP.S, EP.durs, EP.end, EP.dur
cine = Cine()
YEL_RIM = ('#FFF2B0', 0.35, -5, -4)
COLD_RIM = ('#BFD8FF', 0.35, 5, -4)
FAR_Z = 7.6                              # where the other Max stands down the hall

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
    """two wet streaks under the eyes of a front-facing head (head centre hx, hy, scale s)"""
    R = 70 * s
    for side in (-1, 1):
        x = hx + side * R * 0.36
        setc(c, '#BFE7FF', a * 0.55); c.set_line_width(R * 0.06); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(x, hy + R * 0.14); c.line_to(x + side * R * 0.03, hy + R * 0.42); c.stroke()
        k = (t * 0.7 + (0.5 if side > 0 else 0)) % 1.0
        setc(c, '#DDF3FF', a); ellipse(c, x + side * R * 0.03 * k, hy + R * (0.16 + 0.34 * k), R * 0.045, R * 0.07); c.fill()

def front_kid(c, x, fy, s, look, t, pose, rex=None, cry=False):
    pts = draw_character(c, x, fy, s, look, pose, facing=0)
    hx, hy = pts['head']
    if cry:
        tears(c, hx, hy, s, t)
    if rex:
        hl, hr = front_hands(x, fy, s, pose)
        h = hr if rex == 'r' else hl
        draw_rex(c, h[0] + 6 * s, h[1] - 34 * s, 0.9 * s, rot=-0.12)
        setc(c, LOOKS[look]['skin']); circle(c, h[0], h[1], 17 * s); c.fill()
    return hx, hy

def max_pose(t, talk=False, look=(0.0, -0.1), blink=None, tilt=0.0, seed=3):
    p = default_pose()
    p.update(arm_f=-0.35, elbow_f=-1.55, arm_b=-0.35, elbow_b=-1.55, look=look, brow=1.0, tilt=tilt,
             blink=blink_at(t, seed) if blink is None else blink, mouth=0.3 * talk_at(t, talk))
    return p

def fake_far(c, h, t, Z=FAR_Z, X=0.05, dim=0.55, tilt=0.0, talk=False, mouth=0.0):
    """the other Max, small at the end of the corridor, standing perfectly still, face in shadow"""
    fx, fy = h.feet(X, Z)
    s = h.scale(Z) * 0.82 * 1.7
    c.push_group()
    p = max_pose(t, talk=talk, look=(0.0, 0.0), blink=0.0, tilt=tilt)
    if mouth:
        p['mouth'] = mouth
    draw_character(c, fx, fy, s, 'max_w', p, facing=0)
    shade_layer(c, dim, '#0B0904')
    c.pop_group_to_source(); c.paint()
    return fx, fy, s

# ---------------------------------------------------------------- scenes
def sc_recap(ctx, t):
    """the chalk corridor: the brothers frozen side by side, Leo's arm across Max, both staring down the hall"""
    lt = t - S[0]
    k = ease(prog(lt, 0, DURS[0] + 0.15))
    h = Hall()
    z = lerp(1.0, 1.12, k)
    def bg(b, t):
        camera(b, z, 540, 860)
        chalk_hall(b, t, hall=h, flicker=0.08)
    def fg(c, t):
        camera(c, z, 540, 860)
        for (X, look, kk) in ((-0.38, 'leo_w', 0.0), (0.28, 'max_w', 1.3)):
            fx, fy = h.feet(X, 3.0)
            s = h.scale(3.0) * (0.82 if look == 'max_w' else 1.0) * 1.7
            p = default_pose()
            if look == 'leo_w':
                p.update(arm_f=1.35, elbow_f=0.1, arm_b=0.12, elbow_b=0.2, look=(0.3, -0.3), brow=1.0, blink=blink_at(t, 1))
            else:
                p = max_pose(t, look=(-0.2, -0.3))
            draw_character(c, fx, fy, s, look, p, facing=0)
    cine.frame(ctx, t, bg, fg, blur=2, rim=YEL_RIM, dust=0.35, vig=0.75)
    flash(ctx, lt, 0.9, 0.25, '#000000')

def sc_corner(ctx, t):
    """Part 7's last shot: torchlight round the corner, a small boy's shadow, its head tilting"""
    lt = t - S[1]
    d = DURS[1] + 0.3
    k = ease(prog(lt, 0, d))
    def bg(b, t):
        camera(b, lerp(1.75, 1.95, k), lerp(660, 690, k), 900)
        hall_corner(b, t, shadow=1.0, step=0.8 + 0.2 * k, flicker=0.15, light=1.2 + 0.3 * k)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.2, vig=0.9)

def sc_hush(ctx, t):
    """two-shot: Leo, jaw clenched, clamps his hand over Max's mouth; both eyes on the corner"""
    lt = t - S[2]
    k = ease(prog(lt, 0, DURS[2] + 0.2))
    h = Hall()
    def bg(b, t):
        camera(b, 1.6, 640, 820)
        hall_corner(b, t, shadow=1.0, step=1.0, flicker=0.1, light=1.0)
    def fg(c, t):
        camera(c, 1.0 + 0.06 * k, 540, 1000)
        pm = max_pose(t, look=(0.7, -0.1), blink=0.0)
        pm['mouth'] = 0.0
        mpts = draw_character(c, 700, 2150, 1.9, 'max_w', pm, facing=0)
        pl = default_pose(); pl.update(arm_f=0.2, elbow_f=0.2, arm_b=0.1, elbow_b=0.2, look=(0.8, -0.05), brow=1.0,
                                       blink=blink_at(t, 1))
        draw_character(c, 300, 2150, 2.15, 'leo_w', pl, facing=0)
        hx, hy = mpts['head']
        hand_over_mouth(c, hx, hy, 1.9, from_side=-1, look='leo_w')
        shade_layer(c, 0.12)
    cine.frame(ctx, t, bg, fg, blur=6, rim=('#FFF0C0', 0.4, 6, -4), dust=0.15, vig=0.8)

def sc_lights_out(ctx, t):
    """the corridor: lights stutter... then die one after another, nearest last"""
    lt = t - S[3]
    d = DURS[3]
    h = Hall()
    out = prog(lt, d * 0.25, d * 0.75)
    def bg(b, t):
        camera(b, 1.05, 540, 860)
        chalk_hall(b, t, hall=h, flicker=0.6 if lt < d * 0.25 else 0.0)
        if out > 0:                                                            # darkness swallowing the hall from the far end
            zc = lerp(ZF, ZN, out)
            y0 = h.P(0, YC, zc)[1]; y1 = h.P(0, YF, zc)[1]
            x0 = h.P(XL, 0, zc)[0]; x1 = h.P(XR, 0, zc)[0]
            g = cairo.RadialGradient(540, (y0 + y1) / 2, max(1, (x1 - x0) * 0.2), 540, (y0 + y1) / 2, max(2, (x1 - x0) * 0.75))
            g.add_color_stop_rgba(0, 0.02, 0.015, 0.0, 0.97); g.add_color_stop_rgba(1, 0.02, 0.015, 0.0, 0.2 * out)
            b.rectangle(-W, -H, 3 * W, 3 * H); b.set_source(g); b.fill()
    cine.frame(ctx, t, bg, None, blur=1, dust=0.2 * (1 - out), vig=0.85)
    darken(ctx, ease(prog(lt, d * 0.6, d * 0.85)) * 0.97)

def sc_hands(ctx, t):
    """pitch black; just two hands in the faintest light: Leo's finds Max's small one and squeezes"""
    lt = t - S[4]
    d = DURS[4]
    find = ease(prog(lt, 0.2, d * 0.45))
    sq = ease(prog(lt, d * 0.5, d * 0.65)) * (1 - 0.3 * ease(prog(lt, d * 0.8, d)))
    def bg(b, t):
        setc(b, '#020203'); b.paint()
        glow(b, 540, 980, 700, '#5A6A8A', 0.18)
    def fg(c, t):
        camera(c, 1.0 + 0.05 * ease(prog(lt, 0, d)), 540, 960)
        lk, mk = LOOKS['leo_w'], LOOKS['max_w']
        # Max's hand from the right, open, trembling
        mx, my = 610 + 4 * math.sin(t * 23), 1000
        thick_line(c, (W + 200, 1250), (mx + 90, my + 30), 120, mk['jacket'])
        setc(c, mk['jacket_dark']); ellipse(c, mx + 100, my + 32, 40, 62); c.fill()
        setc(c, mk['skin']); ellipse(c, mx, my, 78, 62); c.fill()
        for j in range(4):
            setc(c, _darken(mk['skin'], 0.85)); rrect(c, mx - 150, my - 52 + j * 30, 110, 26, 13); c.fill()
            setc(c, mk['skin']); rrect(c, mx - 148, my - 50 + j * 30, 106, 22, 11); c.fill()
        # Leo's hand from the left, closing over it
        lx = lerp(-120, 470, find); ly = lerp(1150, 990, find)
        thick_line(c, (-300, 1300), (lx - 110, ly + 40), 150, lk['jacket'])
        setc(c, lk['jacket_dark']); ellipse(c, lx - 115, ly + 40, 46, 76); c.fill()
        setc(c, lk['skin']); ellipse(c, lx, ly, 105, 82 - 8 * sq); c.fill()
        if find > 0.9:
            for j in range(4):                                                  # fingers wrapping over the small hand
                fy = ly - 60 + j * 36
                L = lerp(150, 175, sq)
                setc(c, _darken(lk['skin'], 0.82)); rrect(c, lx + 30, fy - 2, L + 4, 34, 17); c.fill()
                setc(c, lk['skin']); rrect(c, lx + 30, fy, L, 30, 15); c.fill()
            setc(c, _darken(lk['skin'], 0.82)); ellipse(c, lx + 40, ly - 80, 60, 26); c.fill()       # thumb
            setc(c, lk['skin']); ellipse(c, lx + 40, ly - 82, 56, 22); c.fill()
        shade_layer(c, 0.55, '#05070C')
    cine.frame(ctx, t, bg, fg, blur=1, rim=COLD_RIM, dust=0.0, vig=0.95)

def holding_pair(c, h, t, Z=3.0, look_l=(0.2, -0.2), look_m=(-0.2, -0.2)):
    """Leo and Max side by side, front-on, holding hands between them"""
    fl = h.feet(-0.42, Z); fm = h.feet(0.3, Z)
    sl = h.scale(Z) * 1.7; sm = sl * 0.82
    pl = default_pose(); pl.update(arm_f=0.55, elbow_f=0.15, arm_b=0.12, elbow_b=0.2, look=look_l, brow=1.0, blink=blink_at(t, 1))
    pm = max_pose(t, look=look_m); pm.update(arm_b=0.75, elbow_b=-0.1, arm_f=-0.35, elbow_f=-1.55)
    draw_character(c, fm[0], fm[1], sm, 'max_w', pm, facing=0)
    draw_character(c, fl[0], fl[1], sl, 'leo_w', pl, facing=0)
    _, hr = front_hands(fl[0], fl[1], sl, pl)
    hlm, _ = front_hands(fm[0], fm[1], sm, pm)
    jx, jy = (hr[0] + hlm[0]) / 2, (hr[1] + hlm[1]) / 2
    thick_line(c, hr, (jx, jy), 30 * sl, LOOKS['leo_w']['skin'])
    setc(c, LOOKS['max_w']['skin']); circle(c, hlm[0], hlm[1], 16 * sm); c.fill()
    setc(c, LOOKS['leo_w']['skin']); circle(c, jx, jy, 21 * sl); c.fill()

def sc_back(ctx, t):
    """lights snap back on: the brothers, still holding hands, blinking in the yellow glare"""
    lt = t - S[5]
    k = ease(prog(lt, 0, DURS[5] + 0.15))
    h = Hall()
    z = lerp(1.08, 1.0, k)
    def bg(b, t):
        camera(b, z, 540, 860)
        chalk_hall(b, t, hall=h)
    def fg(c, t):
        camera(c, z, 540, 860)
        holding_pair(c, h, t, Z=2.8, look_l=(0.5, 0.2) if lt < DURS[5] * 0.5 else (0.0, -0.4), look_m=(-0.5, 0.0))
    cine.frame(ctx, t, bg, fg, blur=2, rim=YEL_RIM, dust=0.4, vig=0.65)
    flash(ctx, lt, 0.85, 0.35, '#FFF6D8')

def sc_other(ctx, t):
    """POV down the chalk corridor: at the far end, a second Max, standing perfectly still"""
    lt = t - S[6]
    d = DURS[6] + 0.3
    k = ease(prog(lt, 0, d))
    h = Hall()
    z = lerp(1.0, 1.55, k)
    fx, fy = h.feet(0.05, FAR_Z)
    def bg(b, t):
        camera(b, z, 540, lerp(860, fy - 140, k))
        chalk_hall(b, t, hall=h)
    def fg(c, t):
        camera(c, z, 540, lerp(860, fy - 140, k))
        fake_far(c, h, t, dim=0.5)
    cine.frame(ctx, t, bg, fg, blur=1, rim=None, shade=False, dust=0.3, vig=0.8)

def sc_both_plead(ctx, t):
    """both Maxes say it at once: the one holding Leo's hand, then the one at the end of the hall, same words"""
    lt = t - S[7]
    d = DURS[7]
    talking = lt < d - 0.1
    h = Hall()
    if lt < d * 0.5:
        def bg(b, t):
            camera(b, 1.5, 560, 760)
            chalk_hall(b, t, hall=h)
        def fg(c, t):
            camera(c, 1.03 + 0.05 * ease(prog(lt, 0, d)), 540, 1000)
            p = max_pose(t, talk=talking, look=(0.3, -0.35))
            front_kid(c, 560, 2380, 2.45, 'max_w', t, p, cry=True)
        cine.frame(ctx, t, bg, fg, blur=6, rim=YEL_RIM, dust=0.2, vig=0.8)
    else:
        z = lerp(3.4, 3.7, ease(prog(lt, d * 0.5, d)))
        fx, fy = h.feet(0.05, FAR_Z)
        def bg(b, t):
            camera(b, z, fx, fy - 125)
            chalk_hall(b, t, hall=h)
        def fg(c, t):
            camera(c, z, fx, fy - 125)
            fx_, fy_, s = fake_far(c, h, t, dim=0.45, talk=talking)
            hx = fx_; hy = fy_ - (190 + 200 + 62) * s
            tears(c, hx, hy, s, t, a=0.5)
        cine.frame(ctx, t, bg, fg, blur=1, rim=None, shade=False, dust=0.25, vig=0.85)
        flash(ctx, lt - d * 0.5, 0.2, 0.08)

def split_maxes(ctx, t, lt, talk=False, stare=False):
    """split screen: left = the real Max (blinking, shaking), right = the other one (same, but it never blinks)"""
    h = Hall()
    def bg(b, t):
        camera(b, 1.5, 540, 760)
        chalk_hall(b, t, hall=h)
    def fg(c, t):
        camera(c, 1.0, 540, 960)
        c.save(); c.rectangle(0, 0, 536, H); c.clip()
        p = max_pose(t, talk=talk, look=(0.15, -0.3)); p['tilt'] = 0.02 * math.sin(t * 19)
        front_kid(c, 270 + 3 * math.sin(t * 21), 2300, 2.1, 'max_w', t, p, cry=True)
        c.restore()
        c.save(); c.rectangle(544, 0, W - 544, H); c.clip()
        q = max_pose(t, talk=talk, look=(-0.15, -0.3), blink=0.0)
        front_kid(c, 810, 2300, 2.1, 'max_w', t, q, cry=True)
        shade_layer(c, 0.22, '#0B0904')
        c.restore()
    cine.frame(ctx, t, bg, fg, blur=6, rim=YEL_RIM, dust=0.15, vig=0.75)
    setc(ctx, '#000000'); ctx.rectangle(534, 0, 12, H); ctx.fill()

def sc_compare(ctx, t):
    lt = t - S[8]
    split_maxes(ctx, t, lt)

def sc_ask(ctx, t):
    """Leo close, holding up Rex between them, whispering the password question"""
    lt = t - S[9]
    d = DURS[9]
    h = Hall()
    up = ease(prog(lt, 0, 0.5))
    def bg(b, t):
        camera(b, 1.5, 520, 760)
        chalk_hall(b, t, hall=h)
    def fg(c, t):
        camera(c, 1.04 + 0.05 * ease(prog(lt, 0, d + 0.2)), 540, 1000)
        p = default_pose(); p.update(arm_f=lerp(0.3, 0.5, up), elbow_f=lerp(0.3, 2.35, up), arm_b=0.1, elbow_b=0.2,
                                     look=(0.0, -0.1), brow=1.0, blink=blink_at(t, 2), mouth=0.3 * talk_at(t, lt < d - 0.15))
        front_kid(c, 470, 2450, 2.45, 'leo_w', t, p, rex='r')
        shade_layer(c, 0.08)
    cine.frame(ctx, t, bg, fg, blur=6, rim=YEL_RIM, dust=0.2, vig=0.8)

def sc_rex(ctx, t):
    lt = t - S[10]
    split_maxes(ctx, t, lt, talk=lt < DURS[10] - 0.05)
    flash(ctx, lt, 0.2, 0.1)

LEARN = [("IT KNOWS", 120, 520, 150, -0.05, 0.6, 51, 1.0, 0.9, 0.0), ("YOUR NAME", 160, 690, 150, 0.04, 0.65, 52, 1.0, 0.9, 0.0),
         ("IT LEARNS", 90, 950, 140, 0.06, 0.75, 53, 1.0, 0.95, 0.3), ("YOUR ANSWERS", 70, 1110, 130, -0.04, 0.85, 54, 1.0, 0.95, 0.5)]

def sc_learns(ctx, t):
    """smash to the chalk from Part 7: IT LEARNS YOUR ANSWERS"""
    lt = t - S[11]
    d = DURS[11] + 0.2
    k = ease(prog(lt, 0, d))
    def bg(b, t):
        z = lerp(1.2, 1.32, k)
        camera(b, z, lerp(480, 490, k), lerp(820, 980, k))
        chalk_wall(b, t, LEARN, flicker=0.12 if lt > d * 0.5 else 0.0)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.3, vig=0.85)
    flash(ctx, lt, 0.4, 0.12)

def sc_think(ctx, t):
    """Leo close: eyes flick between the two of them... then narrow"""
    lt = t - S[12]
    d = DURS[12]
    h = Hall()
    def bg(b, t):
        camera(b, 1.5, 540, 760)
        chalk_hall(b, t, hall=h)
    def fg(c, t):
        camera(c, lerp(1.04, 1.16, ease(prog(lt, 0, d + 0.2))), 540, 990)
        lx = 0.7 if (lt % 1.1) < 0.55 else -0.7
        if lt > d * 0.7:
            lx = 0.0
        p = default_pose(); p.update(arm_f=0.1, elbow_f=0.2, arm_b=0.1, elbow_b=0.2, look=(lx, -0.05),
                                     brow=lerp(1.0, 0.4, ease(prog(lt, d * 0.6, d))), blink=0.0)
        front_kid(c, 540, 2450, 2.45, 'leo_w', t, p)
        shade_layer(c, 0.08)
    cine.frame(ctx, t, bg, fg, blur=6, rim=YEL_RIM, dust=0.2, vig=0.8)

def sc_ask2(ctx, t):
    """over Leo's shoulder: he faces down the hall, Rex at his side, whispering the new question; the other Max waits"""
    lt = t - S[13]
    d = DURS[13]
    h = Hall()
    k = ease(prog(lt, 0, d + 0.2))
    fx, fy = h.feet(0.05, FAR_Z)
    def bg(b, t):
        camera(b, lerp(2.0, 2.2, k), fx + 60, fy - 220)
        chalk_hall(b, t, hall=h)
    def mid(c, t):
        pass
    def fg(c, t):
        c.save(); camera(c, lerp(2.0, 2.2, k), fx + 60, fy - 220)
        fake_far(c, h, t, dim=0.5)
        c.restore()
        camera(c, 1.0, 540, 960)
        p = default_pose(); p.update(arm_f=0.2, elbow_f=0.3, arm_b=0.15, elbow_b=0.4, look=(1, -0.05), brow=1.0, blink=blink_at(t, 2),
                                     mouth=0.3 * talk_at(t, lt < d - 0.15))
        pts = draw_character(c, 250, 2680, 2.5, 'leo_w', p, facing=1)
        hf = pts['hand_f']
        draw_rex(c, hf[0] + 10, hf[1] - 20, 2.0, rot=0.3)
        setc(c, LOOKS['leo_w']['skin']); circle(c, hf[0], hf[1], 40); c.fill()
    cine.frame(ctx, t, bg, fg, blur=2, rim=YEL_RIM, dust=0.2, vig=0.8)

def burnt_pancakes(c, t, x, y, s=1.0):
    """a plate of burnt pancakes, smoke curling off them"""
    setc(c, '#000000', 0.25); ellipse(c, x + 10 * s, y + 40 * s, 330 * s, 70 * s); c.fill()
    setc(c, '#F2EFE8'); ellipse(c, x, y + 20 * s, 320 * s, 80 * s); c.fill()
    setc(c, '#D8D3C8'); ellipse(c, x, y + 20 * s, 250 * s, 58 * s); c.fill()
    for j in range(4):
        yy = y - j * 34 * s
        setc(c, '#2A1A0E'); ellipse(c, x + (j % 2) * 8 * s, yy + 10 * s, 210 * s, 46 * s); c.fill()
        setc(c, '#4E3016'); ellipse(c, x + (j % 2) * 8 * s, yy, 205 * s, 42 * s); c.fill()
        rng = np.random.default_rng(j + 4)
        for _ in range(9):
            setc(c, '#140C06', 0.8); ellipse(c, x + rng.uniform(-150, 150) * s, yy + rng.uniform(-18, 18) * s, rng.uniform(12, 30) * s, rng.uniform(5, 10) * s); c.fill()
    for j in range(5):                                                          # smoke
        ph = (t * 0.35 + j * 0.2) % 1.0
        sx = x - 120 * s + j * 60 * s + 40 * s * math.sin(ph * 6 + j)
        sy = y - 160 * s - ph * 520 * s
        setc(c, '#5A5550', 0.35 * (1 - ph)); circle(c, sx, sy, (30 + 60 * ph) * s); c.fill()

def sc_pancakes(ctx, t):
    """the Max holding his hand answers -- and for a second we're home: Leo's burnt pancakes, that morning"""
    lt = t - S[14]
    d = DURS[14]
    cut = d * 0.42
    if lt < cut:
        h = Hall()
        def bg(b, t):
            camera(b, 1.5, 560, 760)
            chalk_hall(b, t, hall=h)
        def fg(c, t):
            camera(c, 1.05, 540, 1000)
            p = max_pose(t, talk=True, look=(-0.3, -0.35))
            front_kid(c, 560, 2380, 2.45, 'max_w', t, p, cry=True)
        cine.frame(ctx, t, bg, fg, blur=6, rim=YEL_RIM, dust=0.2, vig=0.8)
    else:
        u = lt - cut
        def bg(b, t):
            camera(b, 1.25, 600, 1150)
            living_room(b, t, couch=True)
        def fg(c, t):
            camera(c, 1.0 + 0.04 * u, 540, 960)
            setc(c, '#6B4A2E'); c.rectangle(-40, 1260, W + 80, 900); c.fill()               # table top
            setc(c, '#7E5A3A'); c.rectangle(-40, 1260, W + 80, 24); c.fill()
            burnt_pancakes(c, t, 540, 1330, 1.25)
        cine.frame(ctx, t, bg, fg, blur=7, rim=('#FFD9A0', 0.3, -4, -4), dust=0.4, vig=0.6,
                   shafts=[(260, 300, 0.12, '#FFE2B0')])
        setc(ctx, '#C9822F', 0.16); ctx.rectangle(0, 0, W, H); ctx.fill()                 # warm memory tint
        flash(ctx, u, 0.6, 0.12, '#FFF1D6')

def sc_tilt(ctx, t):
    """closer on the other Max: its head tilts too far... 'Rex.' The light flickers, and the shadow behind it is enormous"""
    lt = t - S[15]
    d = DURS[15]
    h = Hall()
    k = ease(prog(lt, 0, d + 0.25))
    tilt = 0.55 * ease(prog(lt, 0.3, d * 0.55))
    rex_t = d * 0.72
    fx, fy = h.feet(0.05, FAR_Z)
    z = lerp(2.6, 3.0, k)
    reveal = ease(prog(lt, d * 0.62, d * 0.85))
    def bg(b, t):
        camera(b, z, fx, fy - 170)
        chalk_hall(b, t, hall=h)
        b.save()                                                                 # the Echo's shadow on the end wall
        s_ = h.scale(FAR_Z) * 1.7
        b.push_group()
        b.translate(fx + 40 * s_, fy + 2); b.transform(cairo.Matrix(1, 0, -0.35, 1, 0, 0)); b.translate(-(fx + 40 * s_), -(fy + 2))
        draw_echo(b, fx + 40 * s_, fy + 2, 0.75 * s_, facing=0, head_drop=0.4, arm_sway=0.05, soft=True)
        b.pop_group_to_source(); b.paint_with_alpha(0.6 * reveal)
        b.restore()
        lv = light_level(t, 0.55) if lt > d * 0.6 else 1.0
        if lv < 0.5:
            setc(b, '#0B0904', 0.55); b.rectangle(-W, -H, 3 * W, 3 * H); b.fill()
    def fg(c, t):
        camera(c, z, fx, fy - 170)
        talking = rex_t < lt < rex_t + 0.5
        fake_far(c, h, t, dim=0.55 + 0.25 * reveal, tilt=tilt, mouth=0.35 if talking else 0.0)
    cine.frame(ctx, t, bg, fg, blur=1, rim=None, shade=False, dust=0.25, vig=0.85)
    flash(ctx, lt - rex_t, 0.25, 0.1)

def sc_run(ctx, t):
    """side tracking shot: Leo drags Max by the hand, sprinting down the yellow corridor"""
    lt = t - S[16]
    d = DURS[16]
    sx, sy = shake_offset(t, 3)
    def bg(b, t):
        camera(b, 1.0, 540, 960, sx, sy)
        scroll_wall(b, t, off=t * 760, flicker=0.12)
    def fg(c, t):
        camera(c, 1.0, 540, 1100, sx, sy)
        pm = walk_pose(t * 12 + 1.2, run=True); pm['lean'] = 0.12
        pm.update(arm_f=1.2, elbow_f=0.0, look=(1, -0.1), brow=1.0, blink=0.0, mouth=0.35)
        mp = draw_character(c, 330, 1790, 1.05, 'max_w', pm, facing=1)
        pl = walk_pose(t * 11, run=True); pl['lean'] = 0.2
        pl.update(arm_b=-0.9, elbow_b=-0.2, look=(-1 if (lt > d * 0.55 and lt < d * 0.8) else 1, -0.05), brow=1.0, blink=0.0,
                  mouth=0.4)
        lp = draw_character(c, 640, 1800, 1.3, 'leo_w', pl, facing=1)
        a, b2 = mp['hand_f'], lp['hand_b']
        thick_line(c, a, b2, 26, LOOKS['leo_w']['skin'])
        setc(c, LOOKS['leo_w']['skin']); circle(c, b2[0], b2[1], 20); c.fill()
        setc(c, LOOKS['max_w']['skin']); circle(c, a[0], a[1], 15); c.fill()
    cine.frame(ctx, t, bg, fg, blur=3, rim=YEL_RIM, dust=0.35, vig=0.6)

def sc_behind(ctx, t):
    """looking back down the hall as they run: the small figure at the end stretches up into something tall and thin,
    and calls after them in Max's voice. Lights die toward us. Black."""
    lt = t - S[17]
    d = DURS[17]
    h = Hall()
    sx, sy = shake_offset(t, 4)
    grow = ease(prog(lt, 0.2, d * 0.8))
    fx, fy = h.feet(0.05, FAR_Z + 1.0)
    s_ = h.scale(FAR_Z + 1.0) * 1.7
    z = lerp(1.5, 1.7, ease(prog(lt, 0, d)))
    def bg(b, t):
        camera(b, z, 540, fy - 160, sx, sy)
        chalk_hall(b, t, hall=h, flicker=0.2)
    def fg(c, t):
        camera(c, z, 540, fy - 160, sx, sy)
        if grow < 1:
            c.push_group()
            p = max_pose(t, look=(0, 0), blink=0.0, tilt=0.55)
            p['mouth'] = 0.3 * talk_at(t, lt < d - 0.1)
            draw_character(c, fx, fy, s_ * 0.82, 'max_w', p, facing=0)
            shade_layer(c, 0.6 + 0.4 * grow, '#0B0904')
            c.pop_group_to_source(); c.paint_with_alpha(1 - grow)
        if grow > 0:
            c.push_group()
            draw_echo(c, fx, fy, 0.75 * s_ * (0.35 + 0.65 * grow), facing=0, head_drop=0.7, arm_sway=0.06 * math.sin(t * 2))
            c.pop_group_to_source(); c.paint_with_alpha(grow)
    cine.frame(ctx, t, bg, fg, blur=1, rim=None, shade=False, dust=0.2, vig=0.9)
    steps = int(4 * prog(lt, d * 0.55, d + 0.15))                               # lights dying toward us, one by one
    darken(ctx, 0.2 * steps)
    if lt > d + 0.05:
        darken(ctx, 1.0)

def sc_end(ctx, t):
    end_card(ctx, EP, t, 'PART 9?', 'BACKROOMS')

TIMELINE = [
    (0, S[1], sc_recap, 1440),
    (S[1], S[2], sc_corner, 1500),
    (S[2], S[3], sc_hush, 600),
    (S[3], S[4], sc_lights_out, 1440),
    (S[4], S[5], sc_hands, 1500),
    (S[5], S[6], sc_back, 1500),
    (S[6], S[7], sc_other, 1500),
    (S[7], S[8], sc_both_plead, 600),
    (S[8], S[9], sc_compare, 600),
    (S[9], S[10], sc_ask, 600),
    (S[10], S[11], sc_rex, 600),
    (S[11], S[12], sc_learns, 1500),
    (S[12], S[13], sc_think, 600),
    (S[13], S[14], sc_ask2, 600),
    (S[14], S[15], sc_pancakes, 600),
    (S[15], S[16], sc_tilt, 1500),
    (S[16], S[17], sc_run, 1500),
    (S[17], END + 0.0001, sc_behind, 1500),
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
        if i == 1:                                                              # the boy's voice, around the corner
            x = room_echo(muffle(x) * 0.85, (0.13, 0.27, 0.42), (0.4, 0.25, 0.14))
        elif i == 17:                                                           # the fake one, far down the hall
            x = room_echo(muffle(x, 3500, 0.4) * 0.8, (0.15, 0.31, 0.48), (0.45, 0.3, 0.18))
        else:
            x = room_echo(x, (0.05, 0.11), (0.08, 0.04))
        put(x, S[i])
        if i in (7, 10):                                                        # the other Max, same words, same moment
            y = load_audio(HERE / 'vo' / f'l{i:02d}b.mp3')
            y = room_echo(muffle(y, 4000, 0.4) * 0.6, (0.12, 0.25), (0.35, 0.2))
            put(y, S[i] + 0.035)
    return voice[:int(DUR * SR) + SR]

def build_sfx():
    tr = Track(DUR)
    rng = np.random.default_rng(23)
    def hum(t0, d, g=0.05):
        t = tr.t(d)
        tr.add(t0, (np.sin(2 * np.pi * 120 * t) + 0.4 * np.sin(2 * np.pi * 240 * t) + 0.2 * np.sign(np.sin(2 * np.pi * 120 * t)))
               * np.minimum(1, t / 0.2) * np.minimum(1, (d - t) / 0.05), g)
    def click(t0, g=0.4, f=1200):
        t = tr.t(0.04)
        tr.add(t0, rng.standard_normal(len(t)) * np.exp(-t * 200) + np.sin(2 * np.pi * f * t) * np.exp(-t * 150), g)
    def thunk(t0, g=0.4):
        t = tr.t(0.3)
        tr.add(t0, np.sin(2 * np.pi * 55 * t) * np.exp(-t * 14) + tr.lowpass(rng.standard_normal(len(t)), 30) * np.exp(-t * 25), g)
    def breath(t0, d, g=0.08, rate=1.6):
        t = tr.t(d)
        n = rng.standard_normal(len(t)); hp = n - tr.lowpass(n, 6)
        tr.add(t0, hp * (0.5 + 0.5 * np.sin(2 * np.pi * rate * t)) ** 4, g)
    def sizzle(t0, d, g=0.06):
        t = tr.t(d)
        n = rng.standard_normal(len(t)); hp = n - tr.lowpass(n, 3)
        tr.add(t0, hp * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 9 * t))) * np.minimum(1, t / 0.1) * np.minimum(1, (d - t) / 0.1), g)
    def scrape(t0, d, g=0.15):
        t = tr.t(d)
        n = rng.standard_normal(len(t))
        tr.add(t0, tr.lowpass(n, 15) * 2 * np.sin(np.pi * t / d) * (0.6 + 0.4 * np.sin(2 * np.pi * 3 * t)), g)
    OUT_T = S[3] + DURS[3] * 0.7
    BACK_T = S[5]
    tr.drone(0, END, 0.07)
    tr.stinger(0.05, 0.6)
    hum(0, OUT_T, 0.05)
    tr.heartbeat(0.2, OUT_T, bpm=110, gain=0.35)
    # lights die
    for j, k in enumerate(np.linspace(S[3] + DURS[3] * 0.25, OUT_T, 5)):
        click(k, 0.3 + 0.05 * j, 900 + 120 * j)
    tr.power_down(OUT_T - 0.2, 0.35)
    # dark: breathing, heartbeat
    breath(OUT_T, BACK_T - OUT_T, 0.09)
    tr.heartbeat(OUT_T, BACK_T - OUT_T, bpm=132, gain=0.5)
    # lights back
    thunk(BACK_T, 0.5); click(BACK_T, 0.45, 1500)
    hum(BACK_T, S[14] + DURS[14] * 0.42 - BACK_T, 0.05)
    tr.stinger(S[6] + 0.4, 0.75)
    tr.heartbeat(S[6], S[14] - S[6], bpm=118, gain=0.4)
    tr.stinger(S[10] + 0.05, 0.6)
    tr.stinger(S[11] + 0.05, 0.45)
    # memory: kitchen sizzle
    PAN = S[14] + DURS[14] * 0.42
    sizzle(PAN, S[15] - PAN, 0.08)
    hum(S[15], END - S[15], 0.05)
    tr.stinger(S[15] + DURS[15] * 0.72, 0.85)
    scrape(S[15] + DURS[15] * 0.62, 0.9, 0.18)
    # run
    tr.steps(S[16], S[17] - S[16] + DURS[17], every=0.17, gain=0.3)
    tr.heartbeat(S[16], END - S[16], bpm=150, gain=0.5)
    for j, k in enumerate(np.linspace(S[17] + DURS[17] * 0.55, END, 4)):
        click(k, 0.3 + 0.05 * j, 900 + 150 * j)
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
