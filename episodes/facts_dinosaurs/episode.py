"""Karanlık Bilgiler — "What If You Woke Up in the Age of Dinosaurs?" (cinematic 2.5D, standalone video).

Usage (from the repo root, after tools/setup.sh):
  python3 episodes/facts_dinosaurs/episode.py stills      # QA frames -> out/stills
  python3 episodes/facts_dinosaurs/episode.py video       # full render + audio mix -> out/final.mp4

First video of the "What If You Woke Up In..." sub-series. Ege's 13-sentence script is used word for word; it is
voiced as 28 shorter lines (one per sentence/clause) so the scenes can cut every 2-4 s.
Narrator: Callum, second person ("you"). Hell Creek, ~66 million years ago; the threat is Tyrannosaurus rex.
Everything with a real size is drawn to scale in engine/fact_sets.py (T. rex ~12.3 m, hips ~4 m; bus 12 m;
hoop rim 3.05 m; a 1.75 m person). No blood, no gore.
"""
import json, math, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'engine'))
import numpy as np
import cairo
from engine import *
from fact_sets import *
from fact_sets import _make_tree
from cine import Episode, Cine, end_card, vignette, render_stills, render_video, load_audio, mix_audio, mux
from sfx import Track, SR

OUT = HERE / 'out'
DURS = json.load(open(HERE / 'vo' / 'durs.json'))
VOICE = json.load(open(HERE / 'lines.json'))
# captions = the voiced lines (dashes -> commas, ellipsis spelled with dots so Poppins never misses a glyph)
TEXT = [v.replace(' — ', ', ').replace('…', '...') for v in VOICE]
EP = Episode(TEXT, DURS, gaps={0: 0.3, 2: 0.15, 3: 0.15, 4: 0.3, 5: 0.15, 6: 0.5, 8: 0.2, 9: 0.35, 11: 0.15,
                               12: 0.25, 13: 0.1, 14: 0.25, 16: 0.15, 17: 0.3, 19: 0.15, 20: 0.3, 21: 0.25,
                               22: 0.15, 23: 0.4, 25: 0.15, 26: 0.35})
S, DURS, END, DUR = EP.S, EP.durs, EP.end, EP.dur
cine = Cine()
WARM_RIM = ('#FFE6A8', 0.35, -5, -4)
MOON_RIM = ('#BFD4FF', 0.45, -5, -4)
YOU = dict(LOOKS['you'], pack=None)
CAP = 1660
MAG = _make_tree(np.random.default_rng(3), 'magnolia')
REX_SNOUT, REX_TAIL = 334 + 202 * HEAD_S, -700

def L(i):
    """(start, length incl. gap) of voice line i"""
    return S[i], (S[i + 1] if i + 1 < len(S) else END) - S[i]

def flash(ctx, lt, a=0.3, d=0.12, col='#FFFFFF'):
    if 0 <= lt < d:
        setc(ctx, col, a * (1 - lt / d)); ctx.rectangle(0, 0, W, H); ctx.fill()

def darken(ctx, a, col='#000000'):
    if a > 0:
        setc(ctx, col, a); ctx.rectangle(0, 0, W, H); ctx.fill()

def group(ctx, a, fn):
    if a <= 0.01:
        return
    ctx.push_group(); fn(); ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

def you_pose(**kw):
    p = default_pose(); p.update(kw); return p

def you_lying(c, x, y, s, sit=0.0, pose=None):
    """you on the forest floor, hips at (x, y), legs toward +x. sit 0 = flat on your back, 1 = sitting up"""
    e = ease(sit)
    p = pose or you_pose(look=(0.4, -1.0))
    p = dict(p); p.update(leg_f=math.pi / 2 * e * 0.97, leg_b=math.pi / 2 * e * 0.92)
    c.save(); c.translate(x, y); c.rotate(-math.pi / 2 * (1 - e))
    draw_character(c, 0, 190 * s, s, YOU, p, facing=1)
    c.restore()

def heat(ctx, t, a=0.06):
    """humid haze: a warm sheen drifting across the frame"""
    g = cairo.LinearGradient(0, 0, W, H)
    k = 0.5 + 0.5 * math.sin(t * 0.7)
    g.add_color_stop_rgba(0, 1, 0.95, 0.75, a * k); g.add_color_stop_rgba(0.5, 1, 0.95, 0.75, 0); g.add_color_stop_rgba(1, 1, 0.9, 0.7, a * (1 - k))
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()

def steps_in(t0, t1, phase0, omega):
    """times (s) when a T. rex foot plants for phase = phase0 + omega * (t - t0)"""
    out = []
    if omega <= 0:
        return out
    n0 = math.floor(phase0 / math.pi) + 1
    while True:
        tt = t0 + (n0 * math.pi - phase0) / omega
        if tt >= t1:
            return out
        out.append(tt); n0 += 1

def bg_forest(z=1.0, cx=540, cy=960, pan=0.0, night=0.0, **kw):
    def f(b, t):
        camera(b, z, cx, cy)
        forest(b, t, pan=pan, night=night, **kw)
    return f

STEP_SFX = []        # (time, gain) of T. rex footfalls, filled in by the scenes' timing below

# ---------------------------------------------------------------- 0  hook
def sc_hook(ctx, t):
    """the hazy forest; you asleep in the ferns; something enormous walks past behind you"""
    st, d = L(0)
    lt = t - st
    k = ease(prog(lt, 0, d))
    ph = 0.4 + lt * 1.6
    def bg(b, t):
        camera(b, lerp(1.0, 1.08, k), 540, 1000)
        forest(b, t, pan=-80 * k)
    def fg(c, t):
        camera(c, lerp(1.0, 1.1, k), 540, 1250)
        trex(c, 860 - trex_walk_x(ph) * 0.62, 1440, 0.62, phase=ph, facing=-1, dark=0.3, head=0.12)
        for x, sc_ in ((90, 0.8), (1000, 0.95), (560, 0.7)):
            fern(c, x, 1760, sc_, t, seed=int(x))
        you_lying(c, 420, 1730, 0.85)
        fern(c, 300, 1840, 0.6, t, col='#24401F', seed=3)
    cine.frame(ctx, t, bg, fg, blur=4, rim=WARM_RIM, dust=0.6)
    heat(ctx, t)
    if lt < 0.4:
        darken(ctx, 1 - lt / 0.4)

for _tt in steps_in(S[0], S[1], 0.4, 1.6):
    STEP_SFX.append((_tt, 0.25))

# ---------------------------------------------------------------- 1  eyes open
def sc_wake(ctx, t):
    """POV: eyelids open on a blur of leaves and white haze; it sharpens slowly"""
    st, d = L(1)
    lt = t - st
    k = prog(lt, 0, d)
    def bg(b, t):
        camera(b, 1.08 + 0.04 * math.sin(t * 0.8), 540 + 10 * math.sin(t * 0.5), 860, rot=0.02 * math.sin(t * 0.6))
        canopy_up(b, t)
    blur = int(round(lerp(12, 2, ease(prog(lt, 0.2, d * 0.85)))))
    cine.frame(ctx, t, bg, None, blur=max(1, blur), dust=0.8, vig=0.9)
    heat(ctx, t, 0.12)
    # eyelids: closed -> open, a slow blink, open
    o = ease(prog(lt, 0.0, 0.8))
    o *= 1 - 0.85 * math.sin(math.pi * prog(lt, 1.5, 1.9))
    lid = (1 - o) * 980
    setc(ctx, '#0A0604')
    ctx.rectangle(0, 0, W, lid); ctx.fill(); ctx.rectangle(0, H - lid, W, lid); ctx.fill()
    for y0, sgn in ((lid, 1), (H - lid, -1)):
        g = cairo.LinearGradient(0, y0, 0, y0 + sgn * 220)
        g.add_color_stop_rgba(0, 0.04, 0.02, 0.01, 0.9); g.add_color_stop_rgba(1, 0.04, 0.02, 0.01, 0)
        ctx.rectangle(0, min(y0, y0 + sgn * 220), W, 220); ctx.set_source(g); ctx.fill()

# ---------------------------------------------------------------- 2  the forest floor, 66 million years ago
def sc_floor(ctx, t):
    st, d = L(2)
    lt = t - st
    k = ease(prog(lt, 0, d))
    sit = prog(lt, 0.4, 2.2)
    def bg(b, t):
        camera(b, lerp(1.05, 1.15, k), 540, 1050)
        forest(b, t, pan=40 * k)
    def fg(c, t):
        camera(c, lerp(1.25, 1.35, k), 470, 1480)
        fern(c, 760, 1640, 0.75, t, seed=5)
        p = you_pose(look=(lerp(0.4, 1.0, sit), lerp(-1.0, -0.2, sit)), brow=0.6 * sit, blink=blink_at(t, 2),
                     arm_f=lerp(0.1, 0.5, sit), elbow_f=lerp(0.1, -0.6, sit), arm_b=lerp(0.1, 0.4, sit))
        if sit >= 1:
            p.update(look=(math.sin(lt * 1.3) * 0.9, -0.1))
        you_lying(c, 420, 1600, 0.8, sit=sit, pose=p)
        fern(c, 180, 1700, 0.85, t, col='#24401F', seed=8)
        fern(c, 980, 1720, 0.6, t, col='#24401F', seed=2)
    cine.frame(ctx, t, bg, fg, blur=5, rim=WARM_RIM, dust=0.7)
    heat(ctx, t)
    a = ease(prog(lt, 1.4, 1.9)) * (1 - ease(prog(lt, d - 0.3, d)))
    label(ctx, '66 MILLION', 540, 360, 110, '#FFFFFF', a, stroke=14)
    label(ctx, 'YEARS AGO', 540, 470, 80, '#FFD400', a, stroke=12)

# ---------------------------------------------------------------- 3  flowering trees, swamps
def sc_trees(ctx, t):
    st, d = L(3)
    lt = t - st
    cut = 0.5 * d
    if lt < cut:
        k = ease(prog(lt, 0, cut))
        def bg(b, t):
            camera(b, 1.45, lerp(380, 640, k), 640)
            forest(b, t, pan=lerp(-200, 100, k), haze=0.6)
        def fg(c, t):
            camera(c, 1.0, 540, 960)
            draw_tree(c, 1060 - 60 * k, 2400, 2.2, MAG, t)
        cine.frame(ctx, t, bg, fg, blur=3, rim=WARM_RIM, dust=0.5)
    else:
        k = ease(prog(lt, cut, d))
        def bg(b, t):
            camera(b, lerp(2.0, 2.2, k), lerp(420, 600, k), 1290)
            forest(b, t, pan=60 * k)
        cine.frame(ctx, t, bg, None, blur=1, dust=0.3)
        flash(ctx, lt - cut, 0.15)
    heat(ctx, t)

# ---------------------------------------------------------------- 4  breathing in the trees
def sc_breath(ctx, t):
    """a dark gap between trunks; the leaves shiver in a slow rhythm... and an eye opens"""
    st, d = L(4)
    lt = t - st
    k = ease(prog(lt, 0, d))
    br = 0.5 + 0.5 * math.sin(lt * 2 * math.pi / 1.7)
    def bg(b, t):
        camera(b, lerp(1.6, 1.85, k), 560, 1060)
        forest(b, t, pan=-120, haze=1.2, sway=1.0 + 4 * br)
        b.save(); b.identity_matrix()
        g = cairo.RadialGradient(560, 1020, 60, 560, 1020, 700)
        g.add_color_stop_rgba(0, 0.02, 0.03, 0.02, 0.92); g.add_color_stop_rgba(1, 0.02, 0.03, 0.02, 0.0)
        b.rectangle(0, 0, W, H); b.set_source(g); b.fill(); b.restore()
    def fg(c, t):
        camera(c, lerp(1.0, 1.1, k), 540, 960)
        e = ease(prog(lt, d * 0.6, d * 0.8))
        if e > 0:
            for ex in (500, 640):
                glow(c, ex, 980, 90, '#FFB347', 0.35 * e)
                setc(c, '#FFC25A', e); ellipse(c, ex, 980, 16, 11 * e); c.fill()
                setc(c, '#140A04', e); ellipse(c, ex + 1, 980, 4, 9 * e); c.fill()
        for (x, sc_, sd) in ((60, 1.1, 1), (1020, 1.2, 4)):
            fern(c, x, 1900, sc_, t + br * 0.6, col='#1C3018', seed=sd)
    cine.frame(ctx, t, bg, fg, blur=3, dust=0.3, vig=1.0)
    darken(ctx, 0.15 + 0.1 * br)

# ---------------------------------------------------------------- 5  the ground shakes
P5 = [S[5] + 0.15, S[5] + 1.25, S[5] + 2.35]
for _tt in P5:
    STEP_SFX.append((_tt, 0.9))

def sc_shake(ctx, t):
    st, d = L(5)
    lt = t - st
    amt = sum(max(0, 18 * (1 - (t - p) / 0.45)) for p in P5 if 0 <= t - p < 0.45)
    def bg(b, t):
        camera(b, lerp(1.0, 1.08, ease(prog(lt, 0, d))), 540, 980, *shake_offset(t, amt))
        puddle(b, t, hits=P5)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.2)
    for p in P5:
        flash(ctx, t - p, 0.12, 0.1, '#000000')

# ---------------------------------------------------------------- 6  Tyrannosaurus rex
def sc_reveal(ctx, t):
    """low angle: it steps out between the trunks and opens its jaws"""
    st, d = L(6)
    lt = t - st
    k = ease(prog(lt, 0, d))
    jaw = ease(prog(lt, 0.5, 1.1)) * (1 - 0.6 * ease(prog(lt, 2.0, 2.4)))
    def bg(b, t):
        camera(b, lerp(1.25, 1.35, k), 540, 900, *shake_offset(t, 4 * jaw))
        forest(b, t, pan=200, haze=0.8)
    def fg(c, t):
        camera(c, lerp(1.0, 1.06, k), 540, 960, *shake_offset(t, 6 * jaw))
        trex(c, 1330, 1960, 1.75, walk=False, facing=-1, jaw=jaw, head=-0.25 * jaw + 0.05, breathe=1.0, glint=0.4 * jaw)
        fern(c, 120, 1960, 1.2, t, col='#1E361A', seed=6)
    cine.frame(ctx, t, bg, fg, blur=5, rim=('#FFD58A', 0.45, -6, -5), dust=0.6, vig=0.9)
    flash(ctx, lt, 0.5, 0.15)

# ---------------------------------------------------------------- 7  "it's big, it's slow"
def sc_think(ctx, t):
    st, d = L(7)
    lt = t - st
    k = ease(prog(lt, 0, d))
    ph = 2.0 + lt * 1.1
    def bg(b, t):
        camera(b, 1.15, 540, 1000)
        forest(b, t, pan=-150)
        trex(b, 260 - trex_walk_x(ph) * 0.4 * 0.3, 1330, 0.4, phase=ph, facing=1, dark=0.25)
    def fg(c, t):
        camera(c, lerp(1.0, 1.06, k), 540, 1100)
        p = you_pose(look=(-1.0, -0.15), brow=lerp(0.2, -0.3, k), blink=blink_at(t, 1), mouth=0.1 * ease(prog(lt, 1.6, 2.2)),
                     arm_f=1.0, elbow_f=0.9, arm_b=0.9, elbow_b=0.8, lean=0.18)
        draw_character(c, 700, 1900, 1.55, YOU, p, facing=-1)
        fern(c, 380, 1960, 1.25, t, col='#24401F', seed=1)
        fern(c, 120, 1900, 1.0, t, col='#2C4C24', seed=9)
    cine.frame(ctx, t, bg, fg, blur=6, rim=WARM_RIM, dust=0.5)
    heat(ctx, t)

# ---------------------------------------------------------------- 8  "I can run. I can hide."
def sc_plan(ctx, t):
    st, d = L(8)
    lt = t - st
    k = ease(prog(lt, 0, d))
    look = (-0.9, 0.05) if lt < d * 0.45 else (0.9, 0.1)
    def bg(b, t):
        camera(b, 1.3, 540 + (-80 if lt < d * 0.45 else 80), 1000)
        forest(b, t, pan=-60)
    def fg(c, t):
        camera(c, 1.0 + 0.05 * k, 540, 950)
        p = you_pose(look=look, brow=-0.4, blink=blink_at(t, 3), mouth=0.05)
        draw_character(c, 540, 2500, 2.9, YOU, p, facing=0)
    cine.frame(ctx, t, bg, fg, blur=9, rim=WARM_RIM, dust=0.4)

# ---------------------------------------------------------------- 9  "But you'd be wrong."
def sc_wrong(ctx, t):
    st, d = L(9)
    lt = t - st
    k = ease(prog(lt, 0, 0.5))
    hp = trex_head_pos(0, 0, 1, facing=-1, walk=False, head=0.2)
    def bg(b, t):
        camera(b, 1.5, 540, 760)
        forest(b, t, pan=300, haze=0.7)
    def fg(c, t):
        z = lerp(2.6, 3.1, k)
        ex, ey = hp['eye']
        dx, dy = shake_offset(t, 5 * (1 - k))
        c.translate(540 + dx, 900 + dy); c.scale(z, z); c.translate(-ex - 40, -ey)
        trex(c, 0, 0, 1.0, walk=False, facing=-1, head=lerp(0.0, 0.2, k), glint=0.9 * k, jaw=0.15 * k)
    cine.frame(ctx, t, bg, fg, blur=6, rim=('#FF9A5A', 0.5, -6, -5), dust=0.3, vig=1.0)
    flash(ctx, lt - 0.05, 0.5, 0.15)

# ---------------------------------------------------------------- 10  as long as a city bus
GY = 1330            # ground line for the to-scale comparison shots
K_SIDE = 0.78

def sc_bus(ctx, t):
    st, d = L(10)
    lt = t - st
    a = ease(prog(lt, 0.2, 0.8))
    tx = 540 - (REX_SNOUT + REX_TAIL) / 2 * K_SIDE                # centre the whole animal on screen
    tail, snout = tx + REX_TAIL * K_SIDE, tx + REX_SNOUT * K_SIDE
    def bg(b, t):
        camera(b, 1.05, 540, 900)
        forest(b, t, pan=-40, haze=1.1)
    def fg(c, t):
        camera(c, 1.0, 540, 960)
        trex(c, tx, GY, K_SIDE, walk=False, breathe=1.0, head=0.03 * math.sin(t))
        group(c, a, lambda: bus(c, tail, GY + 4, (snout - tail) / 1200, a=1.0))
    cine.frame(ctx, t, bg, fg, blur=4, rim=WARM_RIM, dust=0.4)
    dim_line(ctx, tail, 820, snout, 820, prog(lt, 0.1, 0.7))
    label(ctx, '12 METERS', 540, 770, 84, '#FFD400', ease(prog(lt, 0.4, 0.8)))
    label(ctx, 'CITY BUS', 540, GY + 120, 56, '#7FE3FF', a)

# ---------------------------------------------------------------- 11  hips higher than a basketball hoop
def sc_hoop(ctx, t):
    st, d = L(11)
    lt = t - st
    k = ease(prog(lt, 0, d))
    kk = 1.05
    def bg(b, t):
        camera(b, 1.2, 540, 900)
        forest(b, t, pan=-40, haze=1.1)
    def fg(c, t):
        camera(c, lerp(1.0, 1.04, k), 540, 960)
        trex(c, 330, 1560, kk, walk=False, breathe=1.0)
        hoop(c, 1010, 1560, kk, a=ease(prog(lt, 0.15, 0.6)))
        you_cm(c, 900, 1560, kk, you_pose(look=(-0.6, -1.0), brow=0.8, blink=blink_at(t, 6)), facing=-1, look=YOU)
    cine.frame(ctx, t, bg, fg, blur=4, rim=WARM_RIM, dust=0.4)
    hip_y = 1560 - 445 * kk
    rim_y = 1560 - 305 * kk
    a1 = prog(lt, 0.3, 1.0); a2 = prog(lt, 1.2, 1.9)
    dim_line(ctx, 520, 1560, 520, hip_y, a1)
    label(ctx, '4 M', 520, hip_y - 40, 70, '#FFD400', ease(a1))
    dim_line(ctx, 1040, 1560, 1040, rim_y, a2, col='#FF8A3A')
    label(ctx, '3.05 M', 960, rim_y - 120, 56, '#FF8A3A', ease(a2))

# ---------------------------------------------------------------- 12  eight tons, more than an elephant
def sc_tons(ctx, t):
    st, d = L(12)
    lt = t - st
    tilt = -0.17 * ease(prog(lt, 0.6, 1.6)) + 0.012 * math.sin(lt * 5) * prog(lt, 1.6, 2.4) * (1 - prog(lt, 2.4, 3.4))
    kk = 0.36
    def bg(b, t):
        camera(b, 1.15, 540, 900)
        forest(b, t, pan=60, haze=1.2)
    def fg(c, t):
        camera(c, 1.0, 540, 980)
        px, py = 540, 1350
        setc(c, '#3A2C20'); poly(c, [(px - 70, py + 150), (px + 70, py + 150), (px, py)]); c.fill()
        setc(c, '#000000', 0.3); ellipse(c, px, py + 150, 260, 22); c.fill()
        c.save(); c.translate(px, py); c.rotate(tilt)
        setc(c, '#6B4E33'); rrect(c, -500, -26, 1000, 28, 8); c.fill()
        setc(c, '#4A3624'); c.rectangle(-500, -4, 1000, 6); c.fill()
        trex(c, -260, -26, kk, walk=False, breathe=1.0)
        elephant(c, 330, -26, kk * 1.25, facing=-1)
        c.restore()
    cine.frame(ctx, t, bg, fg, blur=4, rim=WARM_RIM, dust=0.4)
    a = ease(prog(lt, 1.0, 1.5))
    label(ctx, '~8 TONS', 330, 960, 92, '#FFD400', a)
    label(ctx, 'ELEPHANT', 820, 1080, 52, '#FFFFFF', ease(prog(lt, 1.8, 2.3)))

# ---------------------------------------------------------------- 13  it couldn't truly run
def sc_norun(ctx, t):
    st, d = L(13)
    lt = t - st
    cut = 0.28 * d
    if lt < cut:
        # "Run?" - you spin and sprint
        k = prog(lt, 0, cut)
        def bg(b, t):
            camera(b, 1.2, 540 + 200 * k, 1000)
            forest(b, t, pan=300 * k)
        def fg(c, t):
            camera(c, 1.0, 540, 1000)
            draw_character(c, lerp(400, 620, k), 1700, 1.4, YOU, walk_pose(lt * 16, run=True), facing=1)
            fern(c, 900, 1900, 1.0, t, seed=2)
        cine.frame(ctx, t, bg, fg, blur=6, rim=WARM_RIM, dust=0.5)
        return
    u = lt - cut
    ph = 0.3 + u * 1.15
    def bg(b, t):
        camera(b, 1.05, 540, 920)
        forest(b, t, pan=trex_walk_x(ph) * 0.5)
    def fg(c, t):
        camera(c, 1.0, 540, 960)
        trex(c, 470, 1500, 0.66, phase=ph)
        for j in range(8):                                       # footprints left behind in the mud
            fx = 470 - (trex_walk_x(ph) * 0.66) % 200 - j * 200 + 80
            setc(c, '#2A2616', 0.55); ellipse(c, fx, 1512, 42, 9); c.fill()
    cine.frame(ctx, t, bg, fg, blur=4, rim=WARM_RIM, dust=0.5)
    flash(ctx, u, 0.25, 0.1)

for _tt in steps_in(S[13] + 0.28 * L(13)[1], S[14], 0.3, 1.15):
    STEP_SFX.append((_tt, 0.5))

# ---------------------------------------------------------------- 14  even walking, fast enough
def sc_chase(ctx, t):
    st, d = L(14)
    lt = t - st
    k = prog(lt, 0, d)
    ph = 1.0 + lt * 2.2
    def bg(b, t):
        camera(b, 1.05, 540, 960)
        forest(b, t, pan=lt * 520)
    def fg(c, t):
        camera(c, 1.0, 540, 960, *shake_offset(t, 3))
        gain = lerp(-120, 170, ease(k))
        trex(c, 120 + gain, 1560, 0.62, phase=ph, jaw=0.25 + 0.15 * math.sin(lt * 3), head=0.08)
        draw_character(c, 830, 1560, 0.62, YOU, walk_pose(lt * 15, run=True), facing=1)
        for j in range(5):
            fx = (1300 - (lt * 900 + j * 330) % 1500)
            fern(c, fx, 1950, 0.9, t, col='#24401F', seed=j)
    cine.frame(ctx, t, bg, fg, blur=5, rim=WARM_RIM, dust=0.8)

for _tt in steps_in(S[14], S[15], 1.0, 2.2):
    STEP_SFX.append((_tt, 0.55))

# ---------------------------------------------------------------- 15  stand still, like in the movies?
def sc_still(ctx, t):
    st, d = L(15)
    lt = t - st
    k = ease(prog(lt, 0, d))
    def bg(b, t):
        camera(b, 1.2, 540, 950)
        forest(b, t, pan=-100, haze=1.0)
    def fg(c, t):
        camera(c, 1.0 + 0.04 * k, 540, 1000)
        trex(c, 1290, 1880 - 60 * k, 1.5, walk=False, facing=-1, head=lerp(0.25, 0.55, k), neck=lerp(0.0, 1.0, k), nostril=1 + 0.3 * math.sin(lt * 9))
        p = you_pose(look=(0.0, 0.0), brow=1.0, blink=0.0, mouth=0.1, arm_f=0.0, elbow_f=0.0, arm_b=0.0, elbow_b=0.0)
        draw_character(c, 330, 1880, 1.3, YOU, p, facing=0)
        setc(c, '#BFE4FF', 0.8); ellipse(c, 405, 1050 + 40 * prog(lt, 0.8, d), 7, 11); c.fill()   # a bead of sweat
    cine.frame(ctx, t, bg, fg, blur=5, rim=WARM_RIM, dust=0.4)

# ---------------------------------------------------------------- 16  eyes 13x sharper
def sc_eye(ctx, t):
    st, d = L(16)
    lt = t - st
    k = ease(prog(lt, 0, d))
    def bg(b, t):
        camera(b, lerp(1.0, 1.18, k), 540, 920)
        trex_eye(b, 540, 920, 230, t, pupil=lerp(1.2, 0.55, ease(prog(lt, 0.3, 1.6))), blink=math.sin(math.pi * prog(lt, 2.6, 2.85)),
                 look=(0.15, 0.05))
        # you, tiny, reflected in the eye
        b.save(); b.translate(600, 860); b.scale(0.13, 0.13)
        draw_character(b, 0, 0, 1.0, YOU, you_pose(look=(0, 0)), facing=0)
        b.restore()
    cine.frame(ctx, t, bg, None, blur=1, dust=0.2, vig=1.0)
    a = ease(prog(lt, 0.7, 1.1))
    label(ctx, 'UP TO 13x', 540, 330, 120, '#FFD400', a, stroke=16)
    label(ctx, 'SHARPER THAN YOURS', 540, 420, 52, '#FFFFFF', a)

# ---------------------------------------------------------------- 17  spot you from 6 km
def sc_6km(ctx, t):
    st, d = L(17)
    lt = t - st
    k = ease(prog(lt, 0.1, d * 0.8))
    tx, ty = 700, 1120
    def bg(b, t):
        z = lerp(1.0, 5.0, k)
        camera(b, z, lerp(540, tx, k), lerp(960, ty, k))
        forest(b, t, layers=(0,), horizon=1150, water=False)
        b.save(); b.translate(tx, ty); b.scale(0.035, 0.035)
        draw_character(b, 0, 0, 1.0, YOU, you_pose(look=(0, 0)), facing=0)
        b.restore()
    cine.frame(ctx, t, bg, None, blur=1, dust=0.0, vig=0.0)
    # predator vision: amber tint inside a soft round iris, black outside
    ctx.save(); ctx.set_operator(cairo.OPERATOR_MULTIPLY); setc(ctx, '#FFD9A0'); ctx.paint(); ctx.restore()
    g = cairo.RadialGradient(540, 920, 380, 540, 920, 520)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 1)
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()
    ring = ease(prog(lt, d * 0.75, d * 0.95))
    if ring > 0:
        setc(ctx, '#FF3B2F', 0.9 * ring); ctx.set_line_width(6); circle(ctx, 540, 920, lerp(160, 60, ring)); ctx.stroke()
    label(ctx, '6 KM', 540, 330, 130, '#FFD400', ease(prog(lt, 0.4, 0.9)), stroke=16)

# ---------------------------------------------------------------- 18  hide in the dark?
def sc_dark(ctx, t):
    st, d = L(18)
    lt = t - st
    def bg(b, t):
        camera(b, 1.2, 540, 980)
        forest(b, t, night=1.0, pan=200)
    def fg(c, t):
        camera(c, 1.0 + 0.03 * prog(lt, 0, d), 540, 960)
        p = you_pose(look=(-1.0, 0.1), brow=0.9, blink=blink_at(t, 4), arm_f=1.3, elbow_f=0.6, lean=-0.05)
        draw_character(c, 520, 1880, 1.35, dict(YOU, jacket='#4A2230', jacket_dark='#3A1A26', skin='#7E6A72', pants='#1A2030'), p, facing=-1)
        g = cairo.LinearGradient(560, 0, 860, 0)
        g.add_color_stop_rgba(0, *hexc('#0A0E16')); g.add_color_stop_rgba(0.5, *hexc('#1A2232')); g.add_color_stop_rgba(1, *hexc('#06080C'))
        c.rectangle(560, -200, 330, 2400); c.set_source(g); c.fill()        # the trunk you hide behind
        setc(c, '#BFD4FF', 0.18); c.rectangle(560, -200, 10, 2400); c.fill()
    cine.frame(ctx, t, bg, fg, blur=5, rim=MOON_RIM, dust=0.15, vig=1.0)
    flash(ctx, lt, 0.4, 0.12, '#000000')

# ---------------------------------------------------------------- 19  the best nose
def sc_nose(ctx, t):
    st, d = L(19)
    lt = t - st
    k = ease(prog(lt, 0, d))
    sniff = 1.0 + 0.45 * max(0, math.sin(lt * 2 * math.pi / 0.9))
    hp = trex_head_pos(0, 0, 1, facing=1, walk=False, head=0.1)
    nx, ny = hp['nostril']
    def bg(b, t):
        camera(b, 1.5, 540, 800)
        forest(b, t, pan=-300, night=0.55)
    def fg(c, t):
        z = lerp(4.4, 5.2, k)
        c.translate(560, 880); c.scale(z, z); c.translate(-nx, -ny)
        trex(c, 0, 0, 1.0, walk=False, facing=1, head=0.1, nostril=sniff, night=0.35)
    cine.frame(ctx, t, bg, fg, blur=6, rim=MOON_RIM, dust=0.0, vig=1.0)
    rng = np.random.default_rng(3)
    for j in range(60):                                          # scent drawn into the nostril
        u = (rng.uniform(0, 1) + lt * 0.55 * sniff) % 1.0
        sx, sy = W + 80, rng.uniform(300, 1500)
        x = lerp(sx, 560, u ** 1.6); y = lerp(sy, 880, u ** 1.6) + 30 * math.sin(u * 9 + j)
        aa = min(1, 4 * u * (1 - u) * 1.6)
        glow(ctx, x, y, 26, '#D8FFB8', 0.35 * aa); setc(ctx, '#E6FFD0', 0.8 * aa); circle(ctx, x, y, 5 + 5 * (1 - u)); ctx.fill()

# ---------------------------------------------------------------- 20  hunted at night by smell
def sc_night(ctx, t):
    st, d = L(20)
    lt = t - st
    k = ease(prog(lt, 0, d))
    ph = 0.5 + lt * 1.0
    def bg(b, t):
        camera(b, 1.1, 540, 1000)
        forest(b, t, night=1.0, pan=-80 + 60 * k)
    def fg(c, t):
        camera(c, lerp(1.0, 1.06, k), 540, 1000)
        rng = np.random.default_rng(8)
        for j in range(70):                                      # the trail of your scent along the ground
            u = j / 70
            x = lerp(300, 1000, u) + rng.uniform(-20, 20); y = 1600 - 40 * math.sin(u * 5) + rng.uniform(-14, 14)
            fl = 0.5 + 0.5 * math.sin(t * 3 + j)
            setc(c, '#B8F59A', (0.25 + 0.35 * fl) * ease(prog(u, 0, 0.3) + 0.5)); circle(c, x, y - 30 * fl, 4 + 3 * fl); c.fill()
        trex(c, 260 + trex_walk_x(ph) * 0.5 * 0.5, 1640, 0.5, phase=ph, head=0.55, neck=1.0, night=0.9, eye=0.0)
        g = cairo.LinearGradient(940, 0, 1140, 0)
        g.add_color_stop_rgba(0, *hexc('#0A0E16')); g.add_color_stop_rgba(1, *hexc('#05070B'))
        c.rectangle(940, 200, 200, 1600); c.set_source(g); c.fill()
        draw_character(c, 900, 1640, 0.42, dict(YOU, jacket='#4A2230', jacket_dark='#3A1A26', skin='#7E6A72', pants='#1A2030'),
                       you_pose(look=(-1, 0), brow=1.0, arm_f=1.2, elbow_f=0.5), facing=-1)
        c.rectangle(985, 200, 160, 1600); c.set_source(g); c.fill()
    cine.frame(ctx, t, bg, fg, blur=4, rim=MOON_RIM, dust=0.1, vig=1.0)

for _tt in steps_in(S[20], S[21], 0.5, 1.0):
    STEP_SFX.append((_tt, 0.35))

# ---------------------------------------------------------------- 21  the bite
SLAM = 0.5           # fraction of line 21 when the jaws close

def sc_bite(ctx, t):
    st, d = L(21)
    lt = t - st
    ts = SLAM * d
    if lt < ts:
        jaw = ease(prog(lt, 0.2, ts - 0.15))
        sh = 0
    else:
        jaw = lerp(1.0, 0.22, ease(prog(lt, ts, ts + 0.09)))
        sh = 22 * max(0, 1 - (lt - ts) / 0.6)
    hp = trex_head_pos(0, 0, 1, facing=-1, walk=False, head=0.05)
    jx, jy = hp['jaw']
    def bg(b, t):
        camera(b, 1.4, 540, 820, *shake_offset(t, sh * 0.5))
        forest(b, t, pan=250)
    def fg(c, t):
        z = lerp(2.3, 2.6, ease(prog(lt, 0, d)))
        dx, dy = shake_offset(t, sh)
        c.translate(560 + dx, 940 + dy); c.scale(z, z); c.translate(-jx + 30, -jy)
        tree_x = jx + 46
        # the trunk the jaws close on (snaps after the slam)
        snap = ease(prog(lt, ts + 0.05, ts + 1.2))
        g = cairo.LinearGradient(tree_x - 22, 0, tree_x + 22, 0)
        g.add_color_stop_rgba(0, *hexc(BARK_D)); g.add_color_stop_rgba(0.5, *hexc(BARK)); g.add_color_stop_rgba(1, *hexc(BARK_D))
        c.rectangle(tree_x - 22, jy - 5, 44, 900); c.set_source(g); c.fill()
        c.save(); c.translate(tree_x, jy - 5); c.rotate(-1.1 * snap); c.translate(-snap * 40, -snap * 30)
        c.rectangle(-22, -900, 44, 900); c.set_source(g); c.fill(); c.restore()
        trex(c, 0, 0, 1.0, walk=False, facing=-1, head=0.05 - 0.15 * jaw, jaw=jaw, glint=0.6 * jaw)
        if lt >= ts:
            rng = np.random.default_rng(11)
            u = lt - ts
            for j in range(26):                                  # wood splinters
                a = rng.uniform(-math.pi, 0); v = rng.uniform(120, 420)
                x = tree_x + math.cos(a) * v * u; y = jy + math.sin(a) * v * u + 300 * u * u
                setc(c, '#D9C49A', max(0, 1 - u / 1.2)); c.save(); c.translate(x, y); c.rotate(a * 3 + u * 6)
                c.rectangle(-8, -2, 16, 4); c.fill(); c.restore()
    cine.frame(ctx, t, bg, fg, blur=5, rim=('#FFB36A', 0.45, -6, -5), dust=0.3, vig=1.0)
    if lt >= ts:
        flash(ctx, lt - ts, 0.7, 0.14)
        a = ease(prog(lt, ts + 0.05, ts + 0.3))
        pop = 1 + 0.25 * (1 - ease(prog(lt, ts, ts + 0.25)))
        ctx.save(); ctx.translate(540, 420); ctx.scale(pop, pop)
        label(ctx, '57,000 N', 0, 0, 140, '#FFD400', a, stroke=18)
        ctx.restore()

# ---------------------------------------------------------------- 22  strongest bite ever
def sc_bars(ctx, t):
    st, d = L(22)
    lt = t - st
    g1 = ease(prog(lt, 0.3, 1.6))
    def bg(b, t):
        camera(b, 1.3, 540, 900)
        forest(b, t, pan=-200, night=0.35)
        trex(b, 700, 1500, 0.9, walk=False, facing=-1, sil='#151C14', breathe=1.0)
    cine.frame(ctx, t, bg, None, blur=8, dust=0.2, vig=1.0)
    darken(ctx, 0.35)
    base = 1440
    hmax = 900
    for (x, val, name, col) in ((330, 1000 / 57000, 'YOU', '#7FE3FF'), (750, 1.0, 'T. REX', '#FFD400')):
        h = max(8, hmax * val * g1)
        setc(ctx, '#000000', 0.5); rrect(ctx, x - 108, base - h - 8, 216, h + 16, 18); ctx.fill()
        setc(ctx, col); rrect(ctx, x - 100, base - h, 200, h, 14); ctx.fill()
        label(ctx, name, x, base + 80, 60, '#FFFFFF')
    label(ctx, '57,000 N', 750, base - hmax * g1 - 40, 84, '#FFD400', ease(prog(lt, 1.0, 1.5)))
    label(ctx, '<1,000 N', 330, base - 60, 46, '#FFFFFF', ease(prog(lt, 1.0, 1.5)))

# ---------------------------------------------------------------- 23  an elephant on one tooth
def sc_tooth(ctx, t):
    st, d = L(23)
    lt = t - st
    k = ease(prog(lt, 0.2, 1.4))
    def bg(b, t):
        camera(b, 1.2, 540, 900)
        forest(b, t, pan=100, haze=1.2)
    def fg(c, t):
        camera(c, 1.0, 540, 980)
        tk = 11
        tip_y = 1720 - 31 * tk
        setc(c, '#000000', 0.35); ellipse(c, 540, 1725, 160, 20); c.fill()
        trex_tooth(c, 545, 1720, tk)
        # the elephant sits down on the point, its rump right on the tip
        ek = 1.2
        c.save(); c.translate(540, lerp(tip_y - 900, tip_y, k)); c.rotate(-0.42)
        elephant(c, 205 * ek, 150 * ek, ek, facing=1)
        c.restore()
        if k >= 1:
            for j in range(6):                                   # pressure lines at the tip
                a = -math.pi / 2 + (j - 2.5) * 0.4
                r0 = 60 + 10 * math.sin(t * 20 + j)
                setc(c, '#FFFFFF', 0.7); c.set_line_width(6); c.set_line_cap(cairo.LINE_CAP_ROUND)
                c.move_to(540 + math.cos(a) * r0, tip_y + 20 - math.sin(a) * r0 * 0.3)
                c.line_to(540 + math.cos(a) * (r0 + 50), tip_y + 20 - math.sin(a) * (r0 + 50) * 0.3)
                c.stroke()
    cine.frame(ctx, t, bg, fg, blur=4, rim=WARM_RIM, dust=0.4)
    label(ctx, 'ONE TOOTH', 540, 360, 96, '#FFD400', ease(prog(lt, 1.6, 2.0)))

# ---------------------------------------------------------------- 24  not the only thing in this forest
def sc_others(ctx, t):
    st, d = L(24)
    lt = t - st
    k = ease(prog(lt, 0, d))
    def bg(b, t):
        camera(b, lerp(1.35, 1.05, k), 540, 1000)
        forest(b, t, pan=-60, night=0.45, haze=1.3)
        for j, x in enumerate((160, 520, 880)):
            raptor(b, x + 40 * math.sin(t + j), 1300, 0.75, phase=t * 6 + j, col='#0E140E', eyes=0.6, facing=1 if j % 2 else -1)
        ankylo(b, 640, 1380, 0.35, swing=0.2 * math.sin(t), col='#2A2A20', night=0.6)
    cine.frame(ctx, t, bg, None, blur=2, dust=0.4, vig=1.0)

# ---------------------------------------------------------------- 25  smaller hunters
def sc_raptors(ctx, t):
    st, d = L(25)
    lt = t - st
    def bg(b, t):
        camera(b, 1.2, 540, 960)
        forest(b, t, pan=lt * 200, night=0.15)
    def fg(c, t):
        camera(c, 1.0, 540, 960)
        for j, (x0, y, sp, sc_) in enumerate(((-300, 1500, 620, 1.05), (-900, 1640, 700, 1.3), (1400, 1420, -560, 0.8))):
            x = x0 + sp * lt
            raptor(c, x, y, sc_ * 1.5, phase=lt * 14 + j, facing=1 if sp > 0 else -1, col='#1A2214', eyes=1.0)
        for x in (250, 900):                                     # trunks they weave between
            g = cairo.LinearGradient(x - 50, 0, x + 50, 0)
            g.add_color_stop_rgba(0, *hexc(BARK_D)); g.add_color_stop_rgba(0.5, *hexc(BARK)); g.add_color_stop_rgba(1, *hexc('#1E1812'))
            c.rectangle(x - 50, -100, 100, 2200); c.set_source(g); c.fill()
    cine.frame(ctx, t, bg, fg, blur=5, rim=MOON_RIM, dust=0.4, vig=1.0)

# ---------------------------------------------------------------- 26  armored giants
def sc_ankylo(ctx, t):
    st, d = L(26)
    lt = t - st
    hit = 1.6
    sw = math.sin(math.pi / 2 * clamp(prog(lt, 0.4, hit) * 2 - 1, -1, 1)) if lt < hit + 0.3 else lerp(1.0, 0.0, ease(prog(lt, hit + 0.3, d)))
    sh = 18 * max(0, 1 - (lt - hit) / 0.5) if lt >= hit else 0
    def bg(b, t):
        camera(b, 1.2, 540, 960, *shake_offset(t, sh * 0.4))
        forest(b, t, pan=80, haze=1.0)
    def fg(c, t):
        camera(c, 1.0, 540, 980, *shake_offset(t, sh))
        ankylo(c, 760, 1560, 0.85, swing=sw, facing=1)
        bx, by = 60, 1560
        if lt < hit:
            setc(c, BARK); c.rectangle(bx, by - 180, 120, 180); c.fill()
            setc(c, '#C9B08A'); ellipse(c, bx + 60, by - 180, 60, 14); c.fill()
        else:
            u = lt - hit
            rng = np.random.default_rng(2)
            setc(c, BARK); c.rectangle(bx, by - 50, 120, 50); c.fill()
            for j in range(18):
                a = rng.uniform(-math.pi * 0.95, -math.pi * 0.05); v = rng.uniform(150, 600)
                x = bx + 60 + math.cos(a) * v * u; y = by - 100 + math.sin(a) * v * u + 500 * u * u
                if y < by:
                    setc(c, '#B89A6A' if j % 2 else BARK); c.save(); c.translate(x, y); c.rotate(a + u * 8)
                    c.rectangle(-18, -6, 36, 12); c.fill(); c.restore()
    cine.frame(ctx, t, bg, fg, blur=5, rim=WARM_RIM, dust=0.5)
    flash(ctx, lt - hit, 0.5, 0.12)

# ---------------------------------------------------------------- 27  would you survive?
def sc_ask(ctx, t):
    st, d = L(27)
    lt = t - st
    k = ease(prog(lt, 0, d))
    def bg(b, t):
        camera(b, 1.3, 540, 900)
        forest(b, t, pan=-250, night=0.3)
        trex(b, 560, 1520, 0.75, walk=False, facing=-1, sil='#162016', glint=0.8, breathe=1.0)
    def fg(c, t):
        camera(c, 1.0 + 0.06 * k, 540, 980)
        p = you_pose(look=(0.0, -0.05), brow=0.7, blink=blink_at(t, 5), mouth=0.05)
        draw_character(c, 540, 2560, 3.0, YOU, p, facing=0)
    cine.frame(ctx, t, bg, fg, blur=8, rim=WARM_RIM, dust=0.4, vig=1.0)

def sc_end(ctx, t):
    setc(ctx, '#000000'); ctx.paint()
    a = ease(prog(t, END + 0.3, END + 0.9))
    label(ctx, 'FOLLOW FOR MORE', 540, 900, 104, '#FFFFFF', a, stroke=0)
    label(ctx, 'EVERYSTORY', 540, 1000, 60, '#E63946', a, stroke=0)

TIMELINE = [
    (0, S[1], sc_hook, CAP),
    (S[1], S[2], sc_wake, 1500),
    (S[2], S[3], sc_floor, CAP),
    (S[3], S[4], sc_trees, CAP),
    (S[4], S[5], sc_breath, CAP),
    (S[5], S[6], sc_shake, 1640),
    (S[6], S[7], sc_reveal, CAP),
    (S[7], S[8], sc_think, 1500),
    (S[8], S[9], sc_plan, 1500),
    (S[9], S[10], sc_wrong, CAP),
    (S[10], S[11], sc_bus, CAP),
    (S[11], S[12], sc_hoop, 1720),
    (S[12], S[13], sc_tons, CAP),
    (S[13], S[14], sc_norun, CAP),
    (S[14], S[15], sc_chase, 1740),
    (S[15], S[16], sc_still, 1500),
    (S[16], S[17], sc_eye, 1560),
    (S[17], S[18], sc_6km, 1560),
    (S[18], S[19], sc_dark, 1500),
    (S[19], S[20], sc_nose, CAP),
    (S[20], S[21], sc_night, 1760),
    (S[21], S[22], sc_bite, CAP),
    (S[22], S[23], sc_bars, 1640),
    (S[23], S[24], sc_tooth, 1820),
    (S[24], S[25], sc_others, CAP),
    (S[25], S[26], sc_raptors, CAP),
    (S[26], S[27], sc_ankylo, 1740),
    (S[27], END + 0.0001, sc_ask, 1500),
    (END, DUR + 1, sc_end, None),
]

# ---------------------------------------------------------------- audio
def voice_track():
    voice = np.zeros(int(DUR * SR) + SR * 2)
    for i in range(len(DURS)):
        x = load_audio(HERE / 'vo' / f'l{i:02d}.mp3')
        j = int(S[i] * SR); voice[j:j + len(x)] += x[:len(voice) - j]
    return voice[:int(DUR * SR) + SR]

def build_sfx():
    tr = Track(DUR)
    rng = np.random.default_rng(66)
    def insects(t0, d, g=0.05, f=4200):
        t = tr.t(d)
        n = rng.standard_normal(len(t))
        car = np.sin(2 * np.pi * f * t) * (0.5 + 0.5 * np.sin(2 * np.pi * 23 * t))
        env = (0.6 + 0.4 * np.sin(2 * np.pi * 0.3 * t)) * np.minimum(1, t / 1.0) * np.minimum(1, (d - t) / 1.0)
        tr.add(t0, (car * 0.6 + (n - tr.lowpass(n, 3)) * 0.4) * env, g)
    def crickets(t0, d, g=0.06):
        t = tr.t(d)
        gate = ((t * 3.1) % 1 < 0.35) * (np.sin(2 * np.pi * 38 * t) > 0)
        tr.add(t0, np.sin(2 * np.pi * 4700 * t) * gate * np.minimum(1, t / 0.5) * np.minimum(1, (d - t) / 0.5), g)
    def bird(t0, g=0.06):
        for j in range(3):
            t = tr.t(0.12)
            f = 2400 + 900 * np.sin(np.pi * t / 0.12)
            tr.add(t0 + j * 0.16, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.12), g)
    def thud(t0, g=0.8):
        t = tr.t(1.2)
        tr.add(t0, (np.sin(2 * np.pi * 34 * t) * 1.2 + tr.lowpass(rng.standard_normal(len(t)), 60) * 3) * np.exp(-t * 4.5), g)
    def breath(t0, d, g=0.3, period=1.7):
        t = tr.t(d)
        n = tr.lowpass(tr.lowpass(rng.standard_normal(len(t)), 40), 40) * 6
        env = np.maximum(0, np.sin(2 * np.pi * t / period)) ** 2
        tr.add(t0, n * env * np.minimum(1, (d - t) / 0.4), g)
    def roar(t0, d, g=0.6, f0=62):
        t = tr.t(d)
        f = f0 * (1 + 0.25 * np.sin(np.pi * t / d)) + 4 * np.sin(2 * np.pi * 7 * t)
        ph = 2 * np.pi * np.cumsum(f) / SR
        saw = (ph / (2 * np.pi)) % 1 * 2 - 1
        n = tr.lowpass(rng.standard_normal(len(t)), 8) * 2.5
        env = np.minimum(1, t / 0.25) * np.minimum(1, (d - t) / 0.6)
        tr.add(t0, np.tanh((tr.lowpass(saw, 6) * 1.4 + n * (0.6 + 0.4 * np.sin(2 * np.pi * 11 * t))) * 2) * env, g)
    def crack(t0, g=0.7):
        t = tr.t(0.6)
        n = rng.standard_normal(len(t)) * (rng.random(len(t)) < 0.15)
        tr.add(t0, (n * 3 + tr.lowpass(rng.standard_normal(len(t)), 5) * 2) * np.exp(-t * 7), g)
        tr.add(t0, np.sin(2 * np.pi * 70 * t) * np.exp(-t * 10), g)
    def snap(t0, g=0.8):
        t = tr.t(0.25)
        tr.add(t0, (tr.lowpass(rng.standard_normal(len(t)), 3) * 3 + np.sin(2 * np.pi * 110 * t)) * np.exp(-t * 25), g)
    def whoosh(t0, d, g=0.4):
        t = tr.t(d)
        n = tr.lowpass(rng.standard_normal(len(t)), 12) * 3
        tr.add(t0, n * np.sin(np.pi * t / d) ** 2, g)
    def sniff(t0, g=0.3):
        t = tr.t(0.35)
        n = rng.standard_normal(len(t)) - tr.lowpass(rng.standard_normal(len(t)), 6)
        tr.add(t0, n * np.sin(np.pi * t / 0.35) ** 2, g)
    def heart(t0, d, bpm, g):
        tr.heartbeat(t0, d, bpm=bpm, gain=g)
    tr.drone(0, END, 0.07)
    insects(0, S[18], 0.04)
    insects(S[22], END - S[22], 0.03, 3600)
    crickets(S[18], S[22] - S[18], 0.05)
    for b in (0.9, 3.5, 7.9, 12.2, 15.0, 26.0, 33.4):
        if b < S[4]:
            bird(b, 0.05)
    for (tt, g) in STEP_SFX:
        thud(tt, 0.35 * g + 0.15)
    breath(S[4], L(4)[1], 0.4)
    tr.stinger(S[5] + 0.15, 0.6)
    roar(S[6] + 0.5, 2.0, 0.7)
    tr.stinger(S[6], 0.9)
    tr.stinger(S[9] + 0.05, 0.8)
    roar(S[9] + 0.1, 1.2, 0.35, 75)
    for i in (10, 11, 12):
        whoosh(S[i] + 0.05, 0.6, 0.2)
    thud(S[12] + 1.1, 0.5)
    whoosh(S[13], 0.5, 0.25)
    tr.steps(S[13], 0.28 * L(13)[1], 0.15, 0.2)
    tr.steps(S[14], L(14)[1], 0.13, 0.22)
    heart(S[15], S[18] - S[15], 110, 0.45)
    for k in np.arange(S[15] + 0.1, S[16], 0.9):
        sniff(k, 0.2)
    tr.stinger(S[17] + L(17)[1] * 0.78, 0.5)
    tr.stinger(S[18], 0.5)
    for k in np.arange(S[19] + 0.05, S[20], 0.9):
        sniff(k, 0.4)
    for k in np.arange(S[20] + 0.2, S[21], 0.9):
        sniff(k, 0.25)
    heart(S[20], S[21] + SLAM * L(21)[1] - S[20], 130, 0.5)
    roar(S[21] + 0.3, SLAM * L(21)[1] - 0.4, 0.35, 55)
    snap(S[21] + SLAM * L(21)[1], 0.9)
    crack(S[21] + SLAM * L(21)[1] + 0.05, 0.8)
    tr.stinger(S[21] + SLAM * L(21)[1], 1.0)
    tr.stinger(S[22] + 0.3, 0.4)
    thud(S[23] + 0.2 + 1.2 * 0.9, 0.6)
    for k in (S[24] + 0.3, S[25] + 0.2, S[25] + 1.4):
        tr.steps(k, 0.8, 0.09, 0.15)
    whoosh(S[26] + 0.6, 1.0, 0.45)
    crack(S[26] + 1.6, 0.8)
    thud(S[26] + 1.6, 0.6)
    tr.heartbeat(S[27], END - S[27], bpm=90, gain=0.35)
    roar(S[27] + 1.0, 1.6, 0.25, 50)
    tr.stinger(END + 0.1, 1.0)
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
