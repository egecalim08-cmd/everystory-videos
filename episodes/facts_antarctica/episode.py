"""Karanlık Bilgiler — "What If You Woke Up in Antarctica?" (cinematic 2.5D, standalone video).

Usage (from the repo root, after tools/setup.sh):
  python3 episodes/facts_antarctica/episode.py stills      # QA frames -> out/stills
  python3 episodes/facts_antarctica/episode.py video       # full render + audio mix -> out/final.mp4

Third "What If You Woke Up In..." video. Ege's 10-sentence script is used word for word, voiced as 17 lines so the
scenes cut every 2-4 s (numbers are spelled out for the voice; the captions show digits).
Narrator: Callum, second person ("you"). Animation-quality rules from Ege (3 Dec 2026): consistent scale, feet on the
ground with contact shadows, one light direction (low sun on the left -> rim light (-5, -3)), haze for depth, slow
camera moves, captions clear of faces. Sizes are to scale where compared (2.16 km ice vs an 828 m skyscraper,
emperor penguins ~115 cm next to a 1.75 m person). No blood, no gore.
"""
import json, math, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'engine'))
import numpy as np
import cairo
from engine import *
from fact_sets import *
from fact_sets import _mixc
from cine import Episode, Cine, render_stills, render_video, load_audio, mix_audio, mux
from sfx import Track, SR

OUT = HERE / 'out'
DURS = json.load(open(HERE / 'vo' / 'durs.json'))
TEXT = json.load(open(HERE / 'lines.json'))
EP = Episode(TEXT, DURS, gaps={0: 0.2, 1: 0.1, 2: 0.3, 3: 0.3, 4: 0.35, 5: 0.1, 6: 0.35, 7: 0.15, 8: 0.4, 9: 0.1,
                               10: 0.3, 11: 0.15, 12: 0.35, 13: 0.2, 14: 0.1, 15: 0.35})
S, DURS, END, DUR = EP.S, EP.durs, EP.end, EP.dur
cine = Cine()
RIM = ('#FFF1D6', 0.35, -5, -3)           # low sun on the left
NIGHT_RIM = ('#9FB8E0', 0.28, -5, -3)     # aurora / starlight from the same side
YOU = dict(LOOKS['you'], pack=None)
CAP = 1660
CAPLOW = 1770
HZ = 1000                                  # horizon for full-body shots
GROUND = 1500                              # feet line for full-body shots
PK = 0.6 * 522 / 175                       # px per cm when you are drawn at s = 0.6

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

def pose(**kw):
    p = default_pose(); p.update(kw); return p

def shadow(c, x, y, w, a=0.35, col=(0.35, 0.45, 0.6)):
    """soft blue contact shadow on snow"""
    g = cairo.RadialGradient(x, y, 0, x, y, w)
    g.add_color_stop_rgba(0, col[0], col[1], col[2], a); g.add_color_stop_rgba(1, col[0], col[1], col[2], 0)
    c.save(); c.translate(x, y); c.scale(1, 0.2); c.translate(-x, -y)
    c.arc(x, y, w, 0, 2 * math.pi); c.set_source(g); c.fill(); c.restore()

def snow_at_feet(c, x0, x1, y, n=14, seed=1, s=1.0):
    """little snow lumps over the soles so the feet sink into the snow instead of floating on it"""
    rng = np.random.default_rng(seed)
    for _ in range(n):
        lx = rng.uniform(x0, x1)
        setc(c, '#F4F8FC', 0.95); ellipse(c, lx, y + rng.uniform(-2, 8) * s, rng.uniform(16, 30) * s, rng.uniform(5, 9) * s); c.fill()

def frosty(c, x, fy, s, look, p, facing, frost=0.0, cold=0.0):
    """draw the character, then frost on the hood/hair/shoulders and a cold blue tint (ATOP, clipped to the character)"""
    c.push_group()
    draw_character(c, x, fy, s, look, p, facing)
    c.set_operator(cairo.OPERATOR_ATOP)
    if cold > 0:
        setc(c, '#BFD6F2', 0.22 * cold); c.rectangle(x - 400 * s, fy - 700 * s, 800 * s, 800 * s); c.fill()
    if frost > 0:
        hy = fy - 452 * s + p.get('bob', 0) * s                     # head centre (front view)
        hx = x + (10 * s * facing if facing else 0)
        top = hy - 70 * s
        rng = np.random.default_rng(5)
        for _ in range(int(220 * frost)):
            fx = x + rng.normal(0, 75) * s
            fy_ = top + abs(rng.normal(0, 1)) * 140 * s
            if abs(fx - hx) < 62 * s and hy - 38 * s < fy_ < hy + 75 * s:
                continue                                            # keep the face clear
            setc(c, '#FFFFFF', 0.85); circle(c, fx, fy_, rng.uniform(0.8, 2.2) * s); c.fill()
        g = cairo.LinearGradient(0, top, 0, hy - 30 * s)
        g.add_color_stop_rgba(0, 1, 1, 1, 0.5 * frost); g.add_color_stop_rgba(1, 1, 1, 1, 0)
        c.rectangle(x - 300 * s, top - 20 * s, 600 * s, hy - 30 * s - top + 20 * s); c.set_source(g); c.fill()
    c.set_operator(cairo.OPERATOR_OVER)
    c.pop_group_to_source(); c.paint()

def you_lying(c, x, y, s, sit=0.0, p=None):
    """you on the snow, hips at (x, y), legs toward +x. sit 0 = flat on your back, 1 = sitting up."""
    e = ease(sit)
    p = dict(p or pose(look=(0.4, -1.0)))
    p.update(leg_f=math.pi / 2 * e * 0.97, leg_b=math.pi / 2 * e * 0.92)
    c.save(); c.translate(x, y + lerp(36, 0, e) * s); c.rotate(-math.pi / 2 * (1 - e))
    draw_character(c, 0, 190 * s, s, YOU, p, facing=1)
    c.restore()

SHIVER = dict(arm_f=0.3, elbow_f=-2.0, arm_b=0.3, elbow_b=-2.0)   # hugging yourself, hands meeting at the chest (front view)

# ---------------------------------------------------------------- 0  hook
def sc_hook(ctx, t):
    """establishing: the endless white plain under a low sun; you asleep in the snow, small"""
    st, d = L(0)
    lt = t - st
    k = ease(prog(lt, 0, d))
    z = lerp(1.0, 1.12, k)
    def bg(b, t):
        camera(b, z, 540, 1150)
        ice_plain(b, t, pan=-40 * k, horizon=HZ, drift=0.5)
    def fg(c, t):
        camera(c, z, 540, 1150)
        s = 0.55
        shadow(c, 560, GROUND + 4, 230, 0.45)
        you_lying(c, 500, GROUND - 40 * s, s, p=pose(blink=1.0, look=(0.4, -1.0)))
        snow_at_feet(c, 360, 760, GROUND + 4, 18, seed=2, s=0.8)
    cine.frame(ctx, t, bg, fg, blur=2, rim=RIM, dust=0.0, vig=0.5)
    blizzard(ctx, t, 0.25, 0.6)
    if lt < 0.5:
        darken(ctx, 1 - lt / 0.5)

# ---------------------------------------------------------------- 1  eyes open
def sc_wake(ctx, t):
    """POV: eyelids open onto white glare"""
    st, d = L(1)
    lt = t - st
    def bg(b, t):
        camera(b, 1.15 + 0.03 * math.sin(t * 0.8), 540 + 10 * math.sin(t * 0.5), 1000, rot=0.05 + 0.02 * math.sin(t * 0.6))
        ice_plain(b, t, pan=200, horizon=HZ, drift=0.4)
    blur = int(round(lerp(10, 2, ease(prog(lt, 0.1, d)))))
    cine.frame(ctx, t, bg, None, blur=max(1, blur), dust=0.0, vig=0.6)
    darken(ctx, 0.35 * (1 - ease(prog(lt, 0.2, 1.2))), '#FFFFFF')            # glare settling
    o = ease(prog(lt, 0.0, 0.6))
    o *= 1 - 0.85 * math.sin(math.pi * prog(lt, 0.9, 1.25))
    lid = (1 - o) * 980
    setc(ctx, '#05070A')
    ctx.rectangle(0, 0, W, lid); ctx.fill(); ctx.rectangle(0, H - lid, W, lid); ctx.fill()
    for y0, sgn in ((lid, 1), (H - lid, -1)):
        g = cairo.LinearGradient(0, y0, 0, y0 + sgn * 220)
        g.add_color_stop_rgba(0, 0.02, 0.03, 0.04, 0.9); g.add_color_stop_rgba(1, 0.02, 0.03, 0.04, 0)
        ctx.rectangle(0, min(y0, y0 + sgn * 220), W, 220); ctx.set_source(g); ctx.fill()

# ---------------------------------------------------------------- 2  white in every direction / no trees / no buildings / just wind
def ghost_tree(c, x, y, h, a):
    if a <= 0.01:
        return
    c.save(); c.set_dash([14, 10]); setc(c, '#5A7090', 0.8 * a); c.set_line_width(5)
    c.move_to(x - h * 0.05, y); c.line_to(x - h * 0.05, y - h * 0.35); c.move_to(x + h * 0.05, y); c.line_to(x + h * 0.05, y - h * 0.35); c.stroke()
    ellipse(c, x, y - h * 0.62, h * 0.32, h * 0.36); c.stroke()
    c.restore()

def ghost_building(c, x, y, w, h, a):
    if a <= 0.01:
        return
    c.save(); c.set_dash([14, 10]); setc(c, '#5A7090', 0.8 * a); c.set_line_width(5)
    c.rectangle(x - w / 2, y - h, w, h); c.stroke()
    c.set_dash([]); c.set_line_width(3)
    for r in range(5):
        for q in range(3):
            c.rectangle(x - w / 2 + w * (0.14 + q * 0.28), y - h + h * (0.08 + r * 0.18), w * 0.16, h * 0.09); c.stroke()
    c.restore()

def strike(ctx, x, y, w, k):
    if k <= 0:
        return
    setc(ctx, '#FF3B3B', 0.95); ctx.set_line_width(12); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x - w / 2, y + w * 0.12); ctx.line_to(x - w / 2 + w * ease(k), y + w * 0.12 - w * 0.24 * ease(k)); ctx.stroke()

def sc_white(ctx, t):
    st, d = L(2)
    lt = t - st
    u = lt / d
    pan = lt * 260
    wind = ease(prog(u, 0.68, 0.85))
    def bg(b, t):
        camera(b, 1.0, 540, 960)
        ice_plain(b, t, pan=pan, horizon=HZ, drift=0.5 + 1.2 * wind)
    def fg(c, t):
        camera(c, 1.0, 540, 960)
        s = 0.6
        # turning on the spot: front -> side -> front
        ph = prog(u, 0.0, 0.62)
        facing = 0 if ph < 0.3 or ph > 0.75 else (1 if ph < 0.52 else -1)
        lk = math.sin(ph * math.pi * 2.2)
        if wind > 0:
            facing = -1
        p = pose(look=(lk if facing == 0 else 1.0, -0.05), brow=0.6, blink=blink_at(t, 2),
                 lean=0.16 * wind, arm_f=lerp(0.08, 2.5, wind), elbow_f=lerp(0.15, 1.7, wind), arm_b=lerp(0.05, 0.4, wind))
        if facing == 0:
            p.update(SHIVER if wind == 0 else {})
        shadow(c, 540, GROUND + 4, 120, 0.4)
        frosty(c, 540, GROUND, s, YOU, p, facing, frost=0.0, cold=0.3)
        snow_at_feet(c, 470, 610, GROUND + 2, 10, seed=3, s=0.7)
        ghost_tree(c, 230, HZ + 6, 300, ease(prog(u, 0.33, 0.4)) * (1 - ease(prog(u, 0.62, 0.68))))
        ghost_building(c, 850, HZ + 6, 180, 320, ease(prog(u, 0.47, 0.54)) * (1 - ease(prog(u, 0.62, 0.68))))
    cine.frame(ctx, t, bg, fg, blur=2, rim=RIM, dust=0.0, vig=0.5)
    blizzard(ctx, t, 0.15 + 1.1 * wind, 0.6 + 0.8 * wind)
    a1 = ease(prog(u, 0.36, 0.42)) * (1 - ease(prog(u, 0.62, 0.68)))
    label(ctx, 'NO TREES', 250, 600, 70, '#FFFFFF', a1)
    strike(ctx, 250, 575, 340, prog(u, 0.42, 0.47) * (a1 > 0))
    a2 = ease(prog(u, 0.5, 0.56)) * (1 - ease(prog(u, 0.62, 0.68)))
    label(ctx, 'NO BUILDINGS', 800, 560, 64, '#FFFFFF', a2)
    strike(ctx, 800, 535, 470, prog(u, 0.56, 0.61) * (a2 > 0))
    label(ctx, 'JUST WIND', 540, 520, 120, '#DDF0FF', ease(prog(u, 0.74, 0.8)), stroke=16)

# ---------------------------------------------------------------- 3  "it's only cold. I'll walk until I find a research station."
def sc_think(ctx, t):
    st, d = L(3)
    lt = t - st
    ph = lt * 7.0
    pan = lt * 160
    def bg(b, t):
        camera(b, 1.0, 540, 960)
        ice_plain(b, t, pan=pan, horizon=HZ, drift=0.6)
    def fg(c, t):
        camera(c, 1.0, 540, 960)
        p = walk_pose(ph); p.update(look=(1.0, 0.0), brow=-0.3, blink=blink_at(t, 4), lean=0.06)
        shadow(c, 420, GROUND + 4, 110, 0.4)
        frosty(c, 420, GROUND, 0.66, YOU, p, 1, cold=0.3)
        rng = np.random.default_rng(9)
        for j in range(18):                                      # snow lumps sliding past under your feet
            lx = (rng.uniform(0, 1600) - pan * 1.05) % 1600 - 260
            setc(c, '#F4F8FC', 0.95); ellipse(c, lx, GROUND + rng.uniform(-2, 24), rng.uniform(18, 30), 7); c.fill()
        hy = GROUND - 0.66 * 452
        breath(c, 420 + 0.66 * 70, hy, 0.66, t, 0.8, dirx=1)
    cine.frame(ctx, t, bg, fg, blur=2, rim=RIM, dust=0.0, vig=0.5)
    blizzard(ctx, t, 0.2, 0.6)
    a = ease(prog(lt, 1.6, 2.1))
    if a > 0:                                                    # thought bubble: a research station
        bx, by = 700, 600
        for (dx, dy, r) in ((-200, 330, 16), (-160, 272, 26)):
            setc(ctx, '#FFFFFF', 0.94 * a); circle(ctx, bx + dx, by + dy, r); ctx.fill()
        setc(ctx, '#FFFFFF', 0.94 * a); rrect(ctx, bx - 250, by - 180, 500, 360, 150); ctx.fill()
        ctx.save(); rrect(ctx, bx - 230, by - 160, 460, 320, 130); ctx.clip()
        g = cairo.LinearGradient(0, by - 160, 0, by + 40)
        g.add_color_stop_rgba(0, 0.55, 0.7, 0.88, a); g.add_color_stop_rgba(1, 0.86, 0.91, 0.95, a)
        ctx.rectangle(bx - 250, by - 180, 500, 230); ctx.set_source(g); ctx.fill()
        setc(ctx, '#EEF3F8', a); ctx.rectangle(bx - 250, by + 40, 500, 160); ctx.fill()
        research_station(ctx, bx - 10, by + 60, 0.62, a)
        ctx.restore()
    a2 = ease(prog(lt, 0.2, 0.6)) * (1 - ease(prog(lt, 1.5, 1.8)))
    label(ctx, "IT'S ONLY COLD...", 540, 560, 76, '#FFFFFF', a2)

# ---------------------------------------------------------------- 4  but you'd be wrong (pull up to the whole continent)
ANT = []
for j in range(181):
    th = j / 180 * 2 * math.pi
    r = (1 + 0.07 * math.sin(3 * th + 1.0) + 0.04 * math.sin(7 * th + 0.4) + 0.02 * math.sin(13 * th)
         - 0.24 * math.exp(-((th - 3.55) / 0.22) ** 2) - 0.2 * math.exp(-((th - 1.45) / 0.3) ** 2))
    ANT.append((math.cos(th) * r, math.sin(th) * r))

def continent(ctx, cx, cy, R, t, you_a=1.0):
    g = cairo.LinearGradient(0, cy - R * 2, 0, cy + R * 2)
    g.add_color_stop_rgba(0, *hexc('#0B2238')); g.add_color_stop_rgba(1, *hexc('#081626'))
    ctx.rectangle(-4000, -4000, 9000, 9000); ctx.set_source(g); ctx.fill()
    rng = np.random.default_rng(4)
    for _ in range(140):                                         # pack ice floes around the coast
        a = rng.uniform(0, 2 * math.pi); rr = R * rng.uniform(1.08, 1.4)
        setc(ctx, '#C8D8E8', rng.uniform(0.3, 0.7)); ellipse(ctx, cx + math.cos(a) * rr, cy + math.sin(a) * rr, R * rng.uniform(0.01, 0.04), R * rng.uniform(0.008, 0.025)); ctx.fill()
    ctx.save()
    g = cairo.RadialGradient(cx - R * 0.3, cy - R * 0.3, R * 0.1, cx, cy, R * 1.1)
    g.add_color_stop_rgba(0, *hexc('#FFFFFF')); g.add_color_stop_rgba(1, *hexc('#C9D8E8'))
    poly(ctx, [(cx + x * R, cy + y * R) for x, y in ANT]); ctx.set_source(g); ctx.fill()
    # the peninsula, a curved tapering arm reaching up-left (filled on its own so the overlap can't cancel out)
    ctx.move_to(cx - 0.42 * R, cy - 0.66 * R)
    ctx.curve_to(cx - 0.62 * R, cy - 0.82 * R, cx - 0.82 * R, cy - 0.95 * R, cx - 0.98 * R, cy - 1.08 * R)
    ctx.curve_to(cx - 0.9 * R, cy - 0.9 * R, cx - 0.78 * R, cy - 0.62 * R, cx - 0.66 * R, cy - 0.4 * R); ctx.close_path()
    ctx.set_source(g); ctx.fill()
    ctx.restore()
    if you_a > 0:                                                # a red dot: you
        px, py = cx + 0.12 * R, cy + 0.05 * R
        pul = 0.5 + 0.5 * math.sin(t * 8)
        setc(ctx, '#FF3B3B', you_a); circle(ctx, px, py, 7); ctx.fill()
        setc(ctx, '#FF3B3B', you_a * (1 - pul) * 0.8); ctx.set_line_width(4); circle(ctx, px, py, 10 + 30 * pul); ctx.stroke()

def sc_wrong(ctx, t):
    st, d = L(4)
    lt = t - st
    k = ease_out(prog(lt, 0, d * 0.8))
    R = lerp(5200, 360, k)
    def bg(b, t):
        cx = 540 - 0.12 * R; cy = 900 - 0.05 * R
        continent(b, cx, cy, R, t, you_a=0)
    cine.frame(ctx, t, bg, None, blur=int(round(lerp(5, 1, k))) or 1, dust=0.0, vig=0.6)
    setc(ctx, '#FF3B3B'); circle(ctx, 540, 900, 7); ctx.fill()
    pul = 0.5 + 0.5 * math.sin(t * 8)
    setc(ctx, '#FF3B3B', (1 - pul) * 0.8); ctx.set_line_width(4); circle(ctx, 540, 900, 10 + 30 * pul); ctx.stroke()
    label(ctx, 'YOU', 540, 850, 50, '#FF6A6A', ease(prog(lt, 0.3, 0.6)), stroke=10)
    flash(ctx, lt, 0.6, 0.18)

# ---------------------------------------------------------------- 5  100 km/h for days
def sc_wind(ctx, t):
    st, d = L(5)
    lt = t - st
    k = ease(prog(lt, 0, d))
    def bg(b, t):
        camera(b, 1.05, 540, 980, *shake_offset(t, 3))
        ice_plain(b, t, pan=-30 * k, horizon=HZ, drift=1.6, sun=0.4)
    def fg(c, t):
        camera(c, 1.0, 540, 960, *shake_offset(t, 2))
        s = 0.7
        p = pose(look=(1.0, 0.25), brow=1.0, blink=0.6 + 0.3 * math.sin(t * 9), mouth=0.1, lean=0.2 + 0.03 * math.sin(t * 7),
                 arm_f=2.5, elbow_f=1.7, arm_b=0.5, elbow_b=0.4, leg_f=-0.25, leg_b=0.3)
        shadow(c, 560, GROUND + 4, 120, 0.35)
        frosty(c, 560, GROUND, s, YOU, p, -1, frost=0.25 + 0.3 * k, cold=0.4)
        snow_at_feet(c, 470, 650, GROUND + 2, 10, seed=5, s=0.7)
    cine.frame(ctx, t, bg, fg, blur=3, rim=RIM, dust=0.0, vig=0.6)
    blizzard(ctx, t, 0.9, 1.0)
    label(ctx, '100+ KM/H', 540, 470, 140, '#FFFFFF', ease(prog(lt, 0.9, 1.3)), stroke=18)
    # days ticking by: sun and moon swap in a small dial
    a = ease(prog(lt, 2.3, 2.7))
    if a > 0:
        day = 1 + int(clamp((lt - 2.5) / 0.7, 0, 2))
        label(ctx, f'DAY {day}', 540, 600, 72, '#FFD400', a)
        label(ctx, 'FOR DAYS', 540, 690, 54, '#DDF0FF', a)

# ---------------------------------------------------------------- 6  gusts above 200
def sc_gust(ctx, t):
    st, d = L(6)
    lt = t - st
    hit = 0.25
    sh = 22 * max(0, 1 - (lt - hit) / 0.8) if lt > hit else 2
    def bg(b, t):
        camera(b, 1.15, 540, 980, *shake_offset(t, sh))
        ice_plain(b, t, pan=-60, horizon=HZ, drift=2.0, sun=0.2)
    def fg(c, t):
        camera(c, 1.15, 540, 1080, *shake_offset(t, sh * 0.8))
        s = 0.7
        back = ease(prog(lt, hit, hit + 0.5))
        x = 600 + 60 * back
        p = pose(look=(1.0, 0.3), brow=1.0, blink=0.8, mouth=0.35, lean=lerp(0.2, -0.08, back),
                 arm_f=lerp(2.5, 1.6, back), elbow_f=lerp(1.7, 0.6, back), arm_b=lerp(0.5, 1.4, back), elbow_b=0.5,
                 leg_f=lerp(-0.25, 0.35, back), leg_b=lerp(0.3, -0.2, back))
        shadow(c, x, GROUND + 4, 120, 0.35)
        frosty(c, x, GROUND, s, YOU, p, -1, frost=0.6, cold=0.5)
        snow_at_feet(c, x - 90, x + 90, GROUND + 2, 10, seed=6, s=0.7)
    cine.frame(ctx, t, bg, fg, blur=4, rim=RIM, dust=0.0, vig=0.7)
    blizzard(ctx, t, 1.5, 1.7)
    darken(ctx, 0.3 * ease(prog(lt, hit, hit + 0.3)), '#F2F6FA')
    flash(ctx, lt - hit, 0.5, 0.15)
    pp = 1 + 0.3 * (1 - ease(prog(lt, hit, hit + 0.3)))
    ctx.save(); ctx.translate(540 + shake_offset(t, sh * 0.4)[0], 520); ctx.scale(pp, pp)
    label(ctx, '200+ KM/H', 0, 0, 150, '#FF4D4D', ease(prog(lt, hit, hit + 0.2)), stroke=18)
    ctx.restore()

# ---------------------------------------------------------------- 7  in winter the plateau drops below -80
def sc_winter(ctx, t):
    st, d = L(7)
    lt = t - st
    k = ease(prog(lt, 0, d))
    night = ease(prog(lt, 0, 0.8))
    def bg(b, t):
        camera(b, lerp(1.0, 1.06, k), 540, 960)
        ice_plain(b, t, pan=40 * k, horizon=HZ, night=0.4 + 0.6 * night, aurora=night, sun=0.0, drift=0.4)
    def fg(c, t):
        camera(c, lerp(1.0, 1.06, k), 540, 960)
        s = 0.6
        x = 330
        p = pose(look=(math.sin(t * 1.5) * 0.6, -0.6), brow=0.9, blink=blink_at(t, 3), bob=1.5 * math.sin(t * 40), **SHIVER)
        shadow(c, x, GROUND + 4, 110, 0.4, col=(0.05, 0.08, 0.15))
        frosty(c, x, GROUND, s, YOU, p, 0, frost=0.5, cold=0.8)
        snow_at_feet(c, x - 70, x + 70, GROUND + 2, 10, seed=7, s=0.7)
        breath(c, x, GROUND - s * 452, s, t, 0.9, dirx=0.3)
    cine.frame(ctx, t, bg, fg, blur=2, rim=NIGHT_RIM, dust=0.0, vig=0.8)
    blizzard(ctx, t, 0.25, 0.5, night=1)
    a = ease(prog(lt, 0.3, 0.8))
    val = lerp(-20, -80, ease(prog(lt, 0.8, 3.0)))
    thermometer(ctx, 760, 1340, 900, val, a=a, frost=0.3)
    label(ctx, 'WINTER', 760, 300, 72, '#DDF0FF', ease(prog(lt, 0.4, 0.8)))
    pp = ease(prog(lt, 2.8, 3.2))
    label(ctx, 'BELOW −80°C', 330, 760, 76, '#7FD0FF', pp)

# ---------------------------------------------------------------- 8  coldest ever measured: -89.2
def sc_record(ctx, t):
    st, d = L(8)
    lt = t - st
    u = lt / d
    cut = 0.42
    if u < cut:
        # your face freezing: frost creeping over the hood and hair, breath fogging
        k = ease(prog(u, 0, cut))
        def bg(b, t):
            camera(b, 1.5, 540, 1000)
            ice_plain(b, t, pan=300, horizon=HZ, night=1.0, aurora=0.7, sun=0.0)
        def fg(c, t):
            camera(c, lerp(1.0, 1.06, k), 540, 960)
            s = 2.7; fy = 2380
            p = pose(look=(0.0, -0.3), brow=1.0, blink=blink_at(t, 1), mouth=0.15, bob=2 * math.sin(t * 45))
            frosty(c, 540, fy, s, YOU, p, 0, frost=0.3 + 0.7 * k, cold=0.6 + 0.4 * k)
            breath(c, 540, fy - 390 * s - 40 * s, s * 0.6, t, 0.9, dirx=0.2, period=1.8)
        cine.frame(ctx, t, bg, fg, blur=7, rim=NIGHT_RIM, dust=0.0, vig=0.9)
        blizzard(ctx, t, 0.2, 0.4, night=1)
        frost_edges(ctx, 0.5 * k, seed=4)
        return
    # the record: the thermometer drops past -80 to -89.2
    v = (u - cut) * d
    k = ease(prog(v, 0, d * (1 - cut)))
    def bg(b, t):
        camera(b, 1.2, 540, 1000)
        ice_plain(b, t, pan=500, horizon=HZ, night=1.0, aurora=0.8, sun=0.0, drift=0.6)
    cine.frame(ctx, t, bg, None, blur=6, dust=0.0, vig=0.9)
    darken(ctx, 0.25)
    val = lerp(-80, -89.2, ease(prog(v, 0.5, 2.3)))
    thermometer(ctx, 230, 1460, 1180, val, frost=0.6)
    label(ctx, 'COLDEST EVER', 720, 380, 66, '#FFFFFF', ease(prog(v, 0.1, 0.5)))
    label(ctx, 'RECORDED ON EARTH', 720, 450, 46, '#DDF0FF', ease(prog(v, 0.2, 0.6)))
    a = ease(prog(v, 2.2, 2.6))
    pp = 1 + 0.25 * (1 - ease(prog(v, 2.2, 2.5)))
    ctx.save(); ctx.translate(760, 820); ctx.scale(pp, pp)
    label(ctx, '−89.2°C', 0, 0, 130, '#7FD0FF', a, stroke=18)
    ctx.restore()
    label(ctx, 'VOSTOK STATION, 1983', 720, 900, 40, '#FFFFFF', ease(prog(v, 2.6, 3.0)), stroke=8)
    frost_edges(ctx, 0.5 + 0.4 * k, seed=4)

# ---------------------------------------------------------------- 9  it's also a desert
def dunes(ctx, t, f, pan=0.0):
    """rolling dunes; f 0 = sand desert, 1 = the same shapes in snow under a polar sky"""
    g = cairo.LinearGradient(0, 0, 0, 1000)
    g.add_color_stop_rgba(0, *_mixc('#5FA8E0', AN_SKY[0], f)); g.add_color_stop_rgba(1, *_mixc('#F3E2B8', AN_SKY[1], f))
    ctx.rectangle(-500, -500, 2200, 1600); ctx.set_source(g); ctx.fill()
    glow(ctx, 230, 860, 500, '#FFF1D6', 0.5)
    for j, (y0, amp, wl, c1, c2) in enumerate(((980, 60, 700, '#E9C98A', '#E4ECF4'), (1150, 90, 900, '#DDB06A', '#D8E3EE'),
                                               (1380, 120, 1100, '#D49E58', '#CCDAE8'), (1650, 150, 1300, '#C88A44', '#BFD0E2'))):
        col = _mixc(c1, c2, f)
        sh = _mixc('#9C6A34', '#93A9C2', f)
        ctx.move_to(-200, H + 100)
        pts = []
        for x in range(-200, 1300, 20):
            y = y0 - amp * (0.5 + 0.5 * math.sin((x + pan * (j + 1) * 0.3) / wl * 2 * math.pi + j * 1.7))
            pts.append((x, y)); ctx.line_to(x, y)
        ctx.line_to(1300, H + 100); ctx.close_path(); ctx.set_source_rgba(*col); ctx.fill()
        # shadowed lee side: a band under each crest
        ctx.move_to(*pts[0])
        for (x, y) in pts:
            ctx.line_to(x, y)
        for (x, y) in reversed(pts):
            ctx.line_to(x + 40, y + 50 + amp * 0.3)
        ctx.close_path(); ctx.set_source_rgba(sh[0], sh[1], sh[2], 0.35); ctx.fill()

def sc_desert(ctx, t):
    st, d = L(9)
    lt = t - st
    f = ease(prog(lt, 0.5, 1.5))
    def bg(b, t):
        camera(b, 1.0, 540, 960)
        dunes(b, t, f, pan=lt * 60)
    cine.frame(ctx, t, bg, None, blur=2, dust=0.0, vig=0.5)
    blizzard(ctx, t, 0.15 * f, 0.5)
    label(ctx, 'DESERT', 540, 560, 150, '#FFFFFF', ease(prog(lt, 0.1, 0.4)), stroke=18)

# ---------------------------------------------------------------- 10  less than 50 mm of snow a year
MONTHS = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC']

def gauge(ctx, x, y, h, fill_mm, a=1.0, max_mm=100):
    """a clear snow gauge standing in the snow (base centre x, y), scale 0..max_mm over height h"""
    w = 200
    ctx.save(); ctx.push_group()
    setc(ctx, '#0B1320', 0.25); rrect(ctx, x - w / 2 - 10, y - h - 10, w + 20, h + 20, 30); ctx.fill()
    setc(ctx, '#EAF4FF', 0.35); rrect(ctx, x - w / 2, y - h, w, h, 24); ctx.fill()
    fh = h * fill_mm / max_mm
    setc(ctx, '#FFFFFF', 0.95); rrect(ctx, x - w / 2 + 8, y - fh, w - 16, fh, 14); ctx.fill()
    setc(ctx, '#BFD4EA'); ctx.rectangle(x - w / 2 + 8, y - fh, w - 16, 6); ctx.fill()
    setc(ctx, '#FFFFFF', 0.9); ctx.set_line_width(5); rrect(ctx, x - w / 2, y - h, w, h, 24); ctx.stroke()
    ctx.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(34)
    for mm in range(0, max_mm + 1, 10):
        ty = y - h * mm / max_mm
        ln = 50 if mm % 50 == 0 else 26
        setc(ctx, '#1A2A40', 0.9); ctx.set_line_width(4); ctx.move_to(x + w / 2 - ln, ty); ctx.line_to(x + w / 2, ty); ctx.stroke()
        if mm % 50 == 0:
            ctx.move_to(x + w / 2 + 16, ty + 12); ctx.text_path(f'{mm}')
            setc(ctx, '#000000', 0.7); ctx.set_line_width(7); ctx.stroke_preserve(); setc(ctx, '#FFFFFF'); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

def sc_dry(ctx, t):
    st, d = L(10)
    lt = t - st
    k = ease(prog(lt, 0, d))
    def bg(b, t):
        camera(b, 1.25, 540, 1050)
        ice_plain(b, t, pan=900, horizon=HZ, drift=0.3)
    cine.frame(ctx, t, bg, None, blur=6, dust=0.0, vig=0.5)
    darken(ctx, 0.22, '#1A2A40')
    rng = np.random.default_rng(3)
    for j in range(12):                                          # a few lonely flakes
        fx = (rng.uniform(0, W) + 30 * math.sin(t + j)) % W
        fy = (rng.uniform(0, H) + t * 90) % H
        setc(ctx, '#FFFFFF', 0.9); circle(ctx, fx, fy, rng.uniform(3, 6)); ctx.fill()
    m = clamp(lt / (d - 0.6))
    mm = 47 * ease(m)
    gauge(ctx, 400, 1500, 900, mm, a=ease(prog(lt, 0, 0.4)))
    yl = 1500 - 900 * 50 / 100
    a = ease(prog(lt, 1.6, 2.0))
    if a > 0:
        ctx.save(); ctx.set_dash([18, 12]); setc(ctx, '#FFD400', a); ctx.set_line_width(6)
        ctx.move_to(260, yl); ctx.line_to(1000, yl); ctx.stroke(); ctx.restore()
    label(ctx, '< 50 MM', 790, yl - 40, 100, '#FFD400', a, stroke=16)
    label(ctx, 'PER YEAR', 790, yl + 60, 58, '#FFFFFF', a)
    mi = min(11, int(m * 12))
    label(ctx, MONTHS[mi], 540, 330, 96, '#FFFFFF', ease(prog(lt, 0.2, 0.5)), stroke=14)
    # months progress bar
    a2 = ease(prog(lt, 0.2, 0.5))
    if a2 > 0:
        setc(ctx, '#000000', 0.4 * a2); rrect(ctx, 240, 380, 600, 18, 9); ctx.fill()
        setc(ctx, '#FFD400', a2); rrect(ctx, 240, 380, 600 * m, 18, 9); ctx.fill()

# ---------------------------------------------------------------- 11  the ice under your feet is more than 2 km thick
def ice_column(c, x0, x1, y0, y1, t, rock=True):
    """a cutaway through the ice sheet: blue ice with annual-layer bands, bedrock below y1"""
    g = cairo.LinearGradient(0, y0, 0, y1)
    g.add_color_stop_rgba(0, *hexc('#CFE6F7')); g.add_color_stop_rgba(0.3, *hexc('#7FB4DE')); g.add_color_stop_rgba(1, *hexc('#1E4A7A'))
    c.rectangle(x0, y0, x1 - x0, y1 - y0); c.set_source(g); c.fill()
    for j in range(40):                                          # faint layers, thinning with depth
        yy = y0 + (y1 - y0) * (j / 40) ** 1.3
        setc(c, '#FFFFFF', 0.12); c.set_line_width(2)
        c.move_to(x0, yy)
        for x in range(int(x0), int(x1) + 40, 40):
            c.line_to(x, yy + 6 * math.sin(x * 0.01 + j))
        c.stroke()
    rng = np.random.default_rng(11)
    for _ in range(60):                                          # trapped air bubbles
        setc(c, '#FFFFFF', 0.25); circle(c, rng.uniform(x0, x1), rng.uniform(y0, y1), rng.uniform(1.5, 4)); c.fill()
    if rock:
        setc(c, '#3A3230'); c.move_to(x0, y1)
        for x in range(int(x0), int(x1) + 60, 60):
            c.line_to(x, y1 + 18 * math.sin(x * 0.013) + 10 * math.sin(x * 0.041))
        c.line_to(x1, y1 + 2000); c.line_to(x0, y1 + 2000); c.close_path(); c.fill()

def sc_thick(ctx, t):
    st, d = L(11)
    lt = t - st
    cut = 0.38 * d
    if lt < cut:
        # you on the surface; the camera sinks below your feet into the ice
        k = ease(prog(lt, 0.2, cut))
        def bg(b, t):
            camera(b, 1.0, 540, lerp(960, 1700, k))
            ice_plain(b, t, pan=1200, horizon=HZ, drift=0.4, sas=0.6)
        def fg(c, t):
            camera(c, 1.0, 540, lerp(960, 1700, k))
            ice_column(c, -200, 1300, GROUND + 30, GROUND + 3000, t, rock=False)
            setc(c, '#F4F8FC'); c.rectangle(-200, GROUND - 6, 1500, 40); c.fill()
            s = 0.6
            p = pose(look=(0.0, 0.9), brow=0.7, blink=blink_at(t, 2), **SHIVER)
            shadow(c, 540, GROUND + 4, 110, 0.4)
            frosty(c, 540, GROUND, s, YOU, p, 0, frost=0.4, cold=0.5)
            snow_at_feet(c, 470, 610, GROUND + 2, 10, seed=8, s=0.7)
        cine.frame(ctx, t, bg, fg, blur=2, rim=RIM, dust=0.0, vig=0.5)
        return
    # the full section, to scale: 2.16 km of ice vs the tallest building (828 m)
    u = lt - cut
    top = 420
    km = 1280 / 2160                                             # px per metre
    bot = top + 2160 * km
    def bg(b, t):
        camera(b, 1.0, 540, 960)
        g = cairo.LinearGradient(0, -200, 0, top)
        g.add_color_stop_rgba(0, *hexc(AN_SKY[0])); g.add_color_stop_rgba(1, *hexc(AN_SKY[1]))
        b.rectangle(-100, -200, W + 200, top + 200); b.set_source(g); b.fill()
    def fg(c, t):
        camera(c, 1.0, 540, 960)
        ice_column(c, -100, W + 100, top, bot, t)
        setc(c, '#FFFFFF'); c.rectangle(-100, top - 8, W + 200, 14); c.fill()
        skyscraper(c, 780, bot, km, a=ease(prog(u, 0.9, 1.3)))
    cine.frame(ctx, t, bg, fg, blur=1, rim=None, dust=0.0, vig=0.4)
    flash(ctx, u, 0.3, 0.12)
    a = ease(prog(u, 0.0, 0.4))
    setc(ctx, '#FF3B3B', a); ctx.set_line_width(5); circle(ctx, 300, top - 6, 18); ctx.stroke()
    label(ctx, 'YOU', 300, top - 50, 46, '#FF6A6A', a, stroke=10)
    dim_line(ctx, 130, top, 130, bot, prog(u, 0.2, 1.0))
    label(ctx, '2 KM+', 340, (top + bot) / 2 + 30, 110, '#FFD400', ease(prog(u, 1.0, 1.4)), stroke=16)
    label(ctx, 'TALLEST BUILDING', 780, bot - 828 * km - 70, 40, '#FFFFFF', ease(prog(u, 1.3, 1.7)), stroke=8)
    label(ctx, '828 M', 780, bot - 828 * km - 20, 46, '#BFD8FF', ease(prog(u, 1.3, 1.7)), stroke=8)

# ---------------------------------------------------------------- 12  91% of the world's fresh water
def drop(ctx, x, y, r, col, a=1.0, ice=False):
    ctx.save()
    ctx.move_to(x, y - r * 1.5)
    ctx.curve_to(x + r * 0.4, y - r * 0.8, x + r, y - r * 0.2, x + r, y + r * 0.25)
    ctx.arc(x, y + r * 0.25, r, 0, math.pi)
    ctx.curve_to(x - r, y - r * 0.2, x - r * 0.4, y - r * 0.8, x, y - r * 1.5); ctx.close_path()
    setc(ctx, col, a); ctx.fill_preserve()
    setc(ctx, '#FFFFFF', 0.5 * a); ctx.set_line_width(2); ctx.stroke()
    setc(ctx, '#FFFFFF', 0.6 * a); ellipse(ctx, x - r * 0.35, y, r * 0.18, r * 0.32); ctx.fill()
    if ice:
        setc(ctx, '#FFFFFF', 0.7 * a); ctx.set_line_width(2)
        for j in range(3):
            an = j * math.pi / 3
            ctx.move_to(x - math.cos(an) * r * 0.5, y + r * 0.2 - math.sin(an) * r * 0.5)
            ctx.line_to(x + math.cos(an) * r * 0.5, y + r * 0.2 + math.sin(an) * r * 0.5); ctx.stroke()
    ctx.restore()

def sc_water(ctx, t):
    st, d = L(12)
    lt = t - st
    def bg(b, t):
        camera(b, 1.3, 540, 1050)
        ice_plain(b, t, pan=1500, horizon=HZ, drift=0.3)
    cine.frame(ctx, t, bg, None, blur=8, dust=0.0, vig=0.6)
    darken(ctx, 0.45, '#081626')
    gx, gy, sp = 540 - 4.5 * 84, 620, 84
    nfill = int(91 * ease(prog(lt, 0.6, 2.6)))
    a0 = ease(prog(lt, 0, 0.4))
    for j in range(100):
        r, q = divmod(j, 10)
        x, y = gx + q * sp, gy + r * sp
        if j < nfill:
            drop(ctx, x, y, 24, '#E8F4FF', a0, ice=True)
        else:
            drop(ctx, x, y, 24, '#2E7BD6', a0)
    label(ctx, f'{min(91, nfill)}%', 540, 460, 150, '#FFFFFF', a0, stroke=18)
    a = ease(prog(lt, 2.6, 3.0))
    label(ctx, "OF THE WORLD'S FRESH WATER", 540, 1500, 50, '#BFE0FF', a, stroke=10)

# ---------------------------------------------------------------- 13  the only ones who stay all winter: emperor penguins
COLONY = []
_cr = np.random.default_rng(42)
for row in range(5):
    n = 9 - row
    for j in range(n):
        COLONY.append((row, (j - (n - 1) / 2) * 92 + _cr.uniform(-18, 18), int(_cr.choice([-1, 1])), float(_cr.uniform(0, 6.3)),
                       float(_cr.uniform(-0.3, 0.5))))

def huddle(c, cx, gy, k, t, night=1.0, warm=0.0, rows=5):
    """a dense crowd of emperors, back rows first (drawn higher and slightly smaller), around (cx, gy)"""
    c.push_group()
    for (row, dx, fc, ph, hd) in sorted(COLONY, key=lambda e: -e[0]):
        if row >= rows:
            continue
        sc = k * (1 - row * 0.06)
        x = cx + dx * k / PK * (1 - row * 0.06)
        y = gy - row * 26 * k / PK
        emperor(c, x, y, sc, facing=fc, t=t, head=hd + 0.15 * math.sin(t * 0.9 + ph), night=night, sway=1.0, seed=ph)
    if warm > 0:
        c.set_operator(cairo.OPERATOR_ATOP)
        g = cairo.RadialGradient(cx, gy - 60 * k, 0, cx, gy - 60 * k, 480 * k / PK)
        g.add_color_stop_rgba(0, 1.0, 0.55, 0.15, 0.55 * warm); g.add_color_stop_rgba(0.6, 1.0, 0.4, 0.1, 0.25 * warm)
        g.add_color_stop_rgba(1, 1.0, 0.4, 0.1, 0)
        c.rectangle(cx - 2000, gy - 2000, 4000, 2400); c.set_source(g); c.fill()
        c.set_operator(cairo.OPERATOR_OVER)
    c.pop_group_to_source(); c.paint()

def sc_penguins(ctx, t):
    st, d = L(13)
    lt = t - st
    k = ease(prog(lt, 0, d))
    z = lerp(1.0, 1.12, k)
    def bg(b, t):
        camera(b, z, 600, 1100)
        ice_plain(b, t, pan=1800, horizon=HZ, night=1.0, aurora=0.6, sun=0.0, drift=0.8)
    def fg(c, t):
        camera(c, z, 600, 1100)
        shadow(c, 700, GROUND + 6, 420, 0.4, col=(0.03, 0.05, 0.12))
        huddle(c, 720, GROUND, PK, t, night=0.7)
        s = 0.6
        p = pose(look=(1.0, -0.05), brow=0.5, blink=blink_at(t, 3), bob=1.5 * math.sin(t * 40), **dict(arm_f=0.5, elbow_f=0.9, arm_b=0.5, elbow_b=0.9))
        shadow(c, 200, GROUND + 4, 100, 0.4, col=(0.03, 0.05, 0.12))
        frosty(c, 200, GROUND, s, YOU, p, 1, frost=0.6, cold=0.8)
        snow_at_feet(c, 130, 270, GROUND + 2, 8, seed=9, s=0.7)
    cine.frame(ctx, t, bg, fg, blur=2, rim=NIGHT_RIM, dust=0.0, vig=0.8)
    blizzard(ctx, t, 0.6, 0.8, night=1)
    label(ctx, 'EMPEROR PENGUINS', 540, 520, 80, '#FFFFFF', ease(prog(lt, 2.0, 2.4)), stroke=14)

# ---------------------------------------------------------------- 14  ten to a square meter (top-down)
PACK = [(-36, -34, 0.2), (-12, -36, -0.1), (12, -33, 0.25), (36, -35, 0.05), (-26, 0, 0.0), (0, 2, 0.15), (26, -1, -0.2),
        (-26, 35, 0.1), (0, 33, 0.05), (26, 36, -0.1)]

def sc_pack(ctx, t):
    st, d = L(14)
    lt = t - st
    cx, cy = 540, 900
    sc = 6.4                                                     # px per cm: 1 m = 640 px
    def bg(b, t):
        g = cairo.RadialGradient(cx, cy, 100, cx, cy, 1400)
        g.add_color_stop_rgba(0, *hexc('#6F86A8')); g.add_color_stop_rgba(1, *hexc('#2A3A56'))
        b.rectangle(0, 0, W, H); b.set_source(g); b.fill()
        rng = np.random.default_rng(2)
        for _ in range(80):
            setc(b, '#FFFFFF', 0.12); ellipse(b, rng.uniform(0, W), rng.uniform(0, H), rng.uniform(30, 120), rng.uniform(8, 20)); b.fill()
    def fg(c, t):
        rng = np.random.default_rng(6)
        for j, (px, py, an) in enumerate(PACK):
            e = ease(prog(lt, 0.05 + j * 0.09, 0.5 + j * 0.09))
            a0 = rng.uniform(0, 2 * math.pi)
            sx = cx + px * sc / 1.0 * 0.92 + math.cos(a0) * 900 * (1 - e)
            sy = cy + py * sc * 0.92 + math.sin(a0) * 900 * (1 - e)
            emperor_top(c, sx, sy, sc * 0.8, ang=an - math.pi / 2 + 0.05 * math.sin(t * 2 + j), night=0.3)
    cine.frame(ctx, t, bg, fg, blur=2, rim=None, shade=False, dust=0.0, vig=0.6)
    blizzard(ctx, t, 0.35, 0.6, angle=0.05)
    a = ease(prog(lt, 0.0, 0.3))
    ctx.save(); ctx.set_dash([24, 14]); setc(ctx, '#FFD400', a); ctx.set_line_width(7)
    ctx.rectangle(cx - 320, cy - 320, 640, 640); ctx.stroke(); ctx.restore()
    label(ctx, '1 M', cx, cy - 345, 54, '#FFD400', a, stroke=10)
    ctx.save(); ctx.translate(cx + 360, cy); ctx.rotate(math.pi / 2); label(ctx, '1 M', 0, 0, 54, '#FFD400', a, stroke=10); ctx.restore()
    n = sum(1 for j in range(10) if lt >= 0.5 + j * 0.09)
    label(ctx, f'{max(0, n)}', 540, 420, 150, '#FFFFFF', ease(prog(lt, 0.2, 0.4)), stroke=18)
    label(ctx, 'PER SQUARE METER', 540, 1360, 60, '#FFFFFF', ease(prog(lt, 1.2, 1.6)), stroke=12)

# ---------------------------------------------------------------- 15  inside the huddle: up to +24
def sc_huddle(ctx, t):
    st, d = L(15)
    lt = t - st
    k = ease(prog(lt, 0, d))
    warm = ease(prog(lt, 0.6, 2.2))
    z = lerp(1.25, 1.35, k)
    def bg(b, t):
        camera(b, z, 640, 1150)
        ice_plain(b, t, pan=2000, horizon=HZ, night=1.0, aurora=0.4, sun=0.0, drift=1.0)
    def fg(c, t):
        camera(c, z, 640, 1150)
        shadow(c, 640, GROUND + 6, 440, 0.45, col=(0.03, 0.05, 0.12))
        huddle(c, 640, GROUND, PK, t, night=0.7, warm=warm)
    cine.frame(ctx, t, bg, fg, blur=3, rim=NIGHT_RIM, dust=0.0, vig=0.8)
    glow(ctx, 540, 1200, 420, '#FF9A3C', 0.18 * warm)
    blizzard(ctx, t, 0.9, 1.0, night=1)
    val = lerp(-40, 24, ease(prog(lt, 0.6, 2.4)))
    thermometer(ctx, 900, 1100, 640, val, vmin=-60, vmax=40, a=ease(prog(lt, 0.2, 0.6)))
    a = ease(prog(lt, 2.2, 2.6))
    label(ctx, '+24°C', 420, 420, 150, '#FFB25A', a, stroke=18)
    label(ctx, 'INSIDE THE HUDDLE', 420, 500, 50, '#FFFFFF', a, stroke=10)

# ---------------------------------------------------------------- 16  would you last one night?
def sc_ask(ctx, t):
    st, d = L(16)
    lt = t - st
    k = ease(prog(lt, 0, d))
    def bg(b, t):
        camera(b, 1.4, 760, 1080)
        ice_plain(b, t, pan=2100, horizon=HZ, night=1.0, aurora=0.6, sun=0.0, drift=0.8)
        b.save(); b.translate(0, 0)
        huddle(b, 980, GROUND - 150, PK * 0.55, t, night=0.8, warm=0.6, rows=4)
        b.restore()
    def fg(c, t):
        camera(c, 1.0 + 0.05 * k, 540, 960)
        p = pose(look=(0.0, -0.05), brow=0.8, blink=blink_at(t, 5), mouth=0.08, bob=1.5 * math.sin(t * 45))
        frosty(c, 540, 2330, 3.0, YOU, p, 0, frost=1.0, cold=1.0)
        breath(c, 540, 2330 - 390 * 3.0 - 40 * 3.0, 1.8, t, 0.9, dirx=0.25, period=2.0)
    cine.frame(ctx, t, bg, fg, blur=7, rim=NIGHT_RIM, dust=0.0, vig=1.0)
    blizzard(ctx, t, 0.5, 0.7, night=1)
    frost_edges(ctx, 0.45, seed=9)

def sc_end(ctx, t):
    setc(ctx, '#000000'); ctx.paint()
    a = ease(prog(t, END + 0.3, END + 0.9))
    label(ctx, 'FOLLOW FOR MORE', 540, 900, 104, '#FFFFFF', a, stroke=0)
    label(ctx, 'EVERYSTORY', 540, 1000, 60, '#E63946', a, stroke=0)

TIMELINE = [
    (0, S[1], sc_hook, CAPLOW),
    (S[1], S[2], sc_wake, CAP),
    (S[2], S[3], sc_white, CAPLOW),
    (S[3], S[4], sc_think, CAPLOW),
    (S[4], S[5], sc_wrong, 1500),
    (S[5], S[6], sc_wind, CAPLOW),
    (S[6], S[7], sc_gust, CAPLOW),
    (S[7], S[8], sc_winter, CAPLOW),
    (S[8], S[9], sc_record, 1760),
    (S[9], S[10], sc_desert, CAP),
    (S[10], S[11], sc_dry, 1720),
    (S[11], S[12], sc_thick, 1780),
    (S[12], S[13], sc_water, 1700),
    (S[13], S[14], sc_penguins, CAPLOW),
    (S[14], S[15], sc_pack, 1560),
    (S[15], S[16], sc_huddle, CAPLOW),
    (S[16], END + 0.0001, sc_ask, CAP),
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
    rng = np.random.default_rng(2026)
    def wind(t0, d, g=0.2, gust=0.3, howl=0.0, f=420):
        t = tr.t(d)
        n = tr.lowpass(rng.standard_normal(len(t)), 30) * 4
        env = (0.6 + gust * np.sin(2 * np.pi * 0.23 * t) + 0.2 * np.sin(2 * np.pi * 0.07 * t + 1)) * np.minimum(1, t / 0.8) * np.minimum(1, (d - t) / 0.8)
        sig = n * env
        if howl > 0:
            fr = f + 80 * np.sin(2 * np.pi * 0.17 * t)
            sig = sig + howl * np.sin(2 * np.pi * np.cumsum(fr) / SR) * tr.lowpass(np.abs(rng.standard_normal(len(t))), 200) * env * 3
        tr.add(t0, sig, g)
    def crunch(t0, d, every=0.43, g=0.18):
        for k in np.arange(0, d, every):
            t = tr.t(0.12)
            n = rng.standard_normal(len(t)) - tr.lowpass(rng.standard_normal(len(t)), 3)
            tr.add(t0 + k, n * np.exp(-t * 30) * (0.6 + 0.4 * (rng.random() < 0.5)), g)
    def whoosh(t0, d, g=0.4):
        t = tr.t(d)
        n = tr.lowpass(rng.standard_normal(len(t)), 12) * 3
        tr.add(t0, n * np.sin(np.pi * t / d) ** 2, g)
    def crackle(t0, d, g=0.12):                                  # frost forming
        t = tr.t(d)
        n = rng.standard_normal(len(t)) * (rng.random(len(t)) < 0.004)
        tr.add(t0, n * np.minimum(1, t / 0.5), g)
    def creak(t0, g=0.3):                                        # deep ice groan
        t = tr.t(1.6)
        f = 70 + 30 * np.sin(2 * np.pi * 0.8 * t)
        tr.add(t0, np.tanh(np.sin(2 * np.pi * np.cumsum(f) / SR) * 2) * np.sin(np.pi * t / 1.6) ** 2, g)
    def pop_s(t0, g=0.15):
        t = tr.t(0.12)
        tr.add(t0, np.sin(2 * np.pi * (500 + 2000 * t) * t) * np.exp(-t * 30), g)
    def trumpet(t0, g=0.05, f0=520):                             # a distant penguin call
        t = tr.t(0.9)
        f = f0 + 140 * np.sin(2 * np.pi * 9 * t) * np.sin(np.pi * t / 0.9)
        tr.add(t0, np.tanh(np.sin(2 * np.pi * np.cumsum(f) / SR) * 2) * np.sin(np.pi * t / 0.9) ** 2, g)
    tr.drone(0, END, 0.06)
    wind(0, S[5], 0.16, howl=0.2)
    wind(S[5], S[7] - S[5], 0.42, gust=0.4, howl=0.6, f=520)
    wind(S[7], S[9] - S[7], 0.18, howl=0.35, f=360)
    wind(S[9], S[13] - S[9], 0.1)
    wind(S[13], END - S[13] + 0.5, 0.22, howl=0.4, f=380)
    whoosh(S[1], 0.8, 0.15)
    crunch(S[3], L(3)[1], 0.43, 0.2)
    whoosh(S[4] - 0.1, 1.4, 0.6)
    tr.stinger(S[4], 0.9)
    tr.stinger(S[5] + 1.0, 0.3)
    whoosh(S[6] + 0.15, 1.2, 0.9)
    tr.stinger(S[6] + 0.25, 0.7)
    tr.heartbeat(S[7] + 0.5, L(7)[1] + L(8)[1] - 0.5, bpm=58, gain=0.35)
    crackle(S[8], L(8)[1], 0.15)
    tr.stinger(S[8] + 0.42 * L(8)[1] + 2.2, 0.8)
    whoosh(S[9] + 0.4, 1.0, 0.25)
    creak(S[11] + 0.3, 0.35)
    tr.stinger(S[11] + 0.38 * L(11)[1], 0.6)
    for j in range(10):
        pop_s(S[12] + 0.6 + j * 0.2, 0.08)
    trumpet(S[13] + 0.4, 0.06, 500); trumpet(S[13] + 1.6, 0.05, 560); trumpet(S[15] + 0.5, 0.04, 480)
    for j in range(10):
        pop_s(S[14] + 0.1 + j * 0.09, 0.1)
    tr.heartbeat(S[16], END - S[16], bpm=50, gain=0.35)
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
