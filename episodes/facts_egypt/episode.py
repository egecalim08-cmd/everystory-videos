"""Karanlık Bilgiler — "What If You Woke Up in Ancient Egypt?" (cinematic 2.5D, standalone video).

Usage (from the repo root, after tools/setup.sh):
  python3 episodes/facts_egypt/episode.py stills      # QA frames -> out/stills
  python3 episodes/facts_egypt/episode.py video       # full render + audio mix -> out/final.mp4

Fourth "What If You Woke Up In..." video. Ege's 10-sentence script is used word for word, voiced as 17 lines so the
scenes cut every 2-4 s ("2.3" is spelled out for the voice; the captions show digits).
Narrator: Callum, second person ("you"). Animation-quality rules from Ege (3 Dec 2026): consistent scale, feet on the
ground with contact shadows, one light direction (a high sun on the left -> rim light (-5, -3), shadows fall right),
haze for depth, slow camera moves, captions clear of faces. Sizes to scale where compared (workers / you ~1.7 m,
a ~1.2 m limestone block, a hippo ~1.5 m at the shoulder, the Great Pyramid 230 m x 146.6 m vs a 1.75 m person).
No blood: the hippo flips the boat, nobody is hurt (you surface right after).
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
EP = Episode(TEXT, DURS, gaps={0: 0.2, 1: 0.15, 2: 0.25, 3: 0.3, 4: 0.3, 5: 0.1, 6: 0.3, 7: 0.35, 8: 0.15, 9: 0.3,
                               10: 0.35, 11: 0.1, 12: 0.2, 13: 0.1, 14: 0.25, 15: 0.35})
S, DURS, END, DUR = EP.S, EP.durs, EP.end, EP.dur
cine = Cine()
RIM = ('#FFF1D6', 0.35, -5, -3)           # high sun on the left
DUSK_RIM = ('#FFB070', 0.4, -5, -2)
YOU = dict(LOOKS['you'], pack=None)
CAP = 1660
CAPLOW = 1770
HZ = 1000                                  # horizon for full-body shots
GROUND = 1500                              # feet line for full-body shots
SAND_SH = (0.42, 0.27, 0.12)               # warm contact-shadow colour on sand

def L(i):
    """(start, length incl. gap) of voice line i"""
    return S[i], (S[i + 1] if i + 1 < len(S) else END) - S[i]

def flash(ctx, lt, a=0.3, d=0.12, col='#FFFFFF'):
    if 0 <= lt < d:
        setc(ctx, col, a * (1 - lt / d)); ctx.rectangle(0, 0, W, H); ctx.fill()

def darken(ctx, a, col='#000000'):
    if a > 0:
        setc(ctx, col, a); ctx.rectangle(0, 0, W, H); ctx.fill()

def pose(**kw):
    p = default_pose(); p.update(kw); return p

def shadow(c, x, y, w, a=0.35, col=SAND_SH, dx=0.18):
    """soft contact shadow, pushed a little to the right (sun on the left)"""
    x = x + w * dx
    g = cairo.RadialGradient(x, y, 0, x, y, w)
    g.add_color_stop_rgba(0, col[0], col[1], col[2], a); g.add_color_stop_rgba(1, col[0], col[1], col[2], 0)
    c.save(); c.translate(x, y); c.scale(1, 0.18); c.translate(-x, -y)
    c.arc(x, y, w, 0, 2 * math.pi); c.set_source(g); c.fill(); c.restore()

def sand_at_feet(c, x0, x1, y, n=10, seed=1, s=1.0):
    """little sand lumps over the soles so the feet sit in the sand"""
    rng = np.random.default_rng(seed)
    for _ in range(n):
        lx = rng.uniform(x0, x1)
        setc(c, '#D9AE6E', 0.9); ellipse(c, lx, y + rng.uniform(0, 6) * s, rng.uniform(12, 22) * s, rng.uniform(3, 6) * s); c.fill()

def sweat(c, x, y, s, t, seed=0):
    """a couple of sweat drops sliding down the temple"""
    for j in range(2):
        u = ((t * 0.5 + j * 0.5 + seed * 0.3) % 1.0)
        px = x + (j * 2 - 1) * 48 * s
        py = y - 30 * s + u * 50 * s
        setc(c, '#E8F6FF', 0.85 * (1 - u)); ellipse(c, px, py, 5 * s, 8 * s); c.fill()

def you_lying(c, x, y, s, sit=0.0, p=None):
    """you on the sand, hips at (x, y), legs toward +x. sit 0 = flat on your back, 1 = sitting up."""
    e = ease(sit)
    p = dict(p or pose(look=(0.4, -1.0)))
    p.update(leg_f=math.pi / 2 * e * 0.97, leg_b=math.pi / 2 * e * 0.92)
    c.save(); c.translate(x, y + lerp(36, 0, e) * s); c.rotate(-math.pi / 2 * (1 - e))
    draw_character(c, 0, 190 * s, s, YOU, p, facing=1)
    c.restore()

def rough_block(c, x, y, w, h, seed=3):
    """a big rough-cut limestone block, base centre (x, y), lit from the left"""
    shadow(c, x + w * 0.1, y + 2, w * 0.62, 0.45)
    g = cairo.LinearGradient(x - w / 2, 0, x + w / 2, 0)
    g.add_color_stop_rgba(0, *hexc('#EED8AA')); g.add_color_stop_rgba(0.6, *hexc('#D6B47E')); g.add_color_stop_rgba(1, *hexc('#A9844F'))
    c.move_to(x - w / 2, y); c.line_to(x - w / 2 + 6, y - h + 10); c.line_to(x - w / 2 + 30, y - h); c.line_to(x + w / 2 - 20, y - h + 4)
    c.line_to(x + w / 2, y - h + 24); c.line_to(x + w / 2 - 4, y); c.close_path(); c.set_source(g); c.fill()
    setc(c, '#FFF6E0', 0.35); c.rectangle(x - w / 2 + 20, y - h + 2, w - 50, 10); c.fill()
    rng = np.random.default_rng(seed)
    c.set_line_width(2.5)
    for _ in range(60):
        px, py = rng.uniform(x - w / 2 + 14, x + w / 2 - 14), rng.uniform(y - h + 24, y - 14)
        setc(c, '#000000', 0.07); c.move_to(px, py); c.line_to(px + rng.uniform(8, 22), py + rng.uniform(-5, 5)); c.stroke()

def haul_team(c, x, y, h, t, n=8, seed=0, block=True, dusk=0.0):
    """a far team of tiny haulers pulling a block on a sledge to the right; (x, y) = the sledge's front, feet line y"""
    rng = np.random.default_rng(seed)
    for j in range(n):
        px = x + 0.25 * h + j * h * 0.42
        tiny_person(c, px, y, h, phase=t * 6 + j * 0.9 + seed, lean=0.32, skin=_mixc('#5A3A24', '#2A1A20', dusk))
    setc(c, '#C9A86A', 0.9); c.set_line_width(max(1, h * 0.04))
    c.move_to(x, y - h * 0.18); c.line_to(x + 0.25 * h + (n - 1) * h * 0.42, y - h * 0.62); c.stroke()
    if block:
        setc(c, '#000000', 0.2); ellipse(c, x - h * 0.4, y + 2, h * 0.6, h * 0.07); c.fill()
        setc(c, '#5A3A20'); c.rectangle(x - h * 0.85, y - h * 0.12, h * 0.85, h * 0.12); c.fill()
        g = cairo.LinearGradient(x - h * 0.8, 0, x, 0)
        g.add_color_stop_rgba(0, *hexc('#EAD2A0')); g.add_color_stop_rgba(1, *hexc('#B48E5C'))
        c.rectangle(x - h * 0.8, y - h * 0.75, h * 0.72, h * 0.63); c.set_source(g); c.fill()

# ---------------------------------------------------------------- 0  hook
def sc_hook(ctx, t):
    """establishing: the Giza plateau under a white-hot sun, a pyramid half built on the horizon; you asleep in the sand"""
    st, d = L(0)
    lt = t - st
    k = ease(prog(lt, 0, d))
    z = lerp(1.0, 1.1, k)
    def bg(b, t):
        camera(b, z, 540, 1150)
        eg_desert(b, t, pan=-40 * k, horizon=HZ, pyr=0.6, pyr_x=700, pyr_w=560)
    def fg(c, t):
        camera(c, z, 540, 1150)
        s = 0.55
        shadow(c, 520, GROUND + 4, 240, 0.45)
        you_lying(c, 470, GROUND - 40 * s, s, p=pose(blink=1.0, look=(0.4, -1.0)))
        sand_at_feet(c, 330, 740, GROUND + 4, 16, seed=2, s=0.8)
    cine.frame(ctx, t, bg, fg, blur=2, rim=RIM, dust=0.25, vig=0.5)
    heat_shimmer(ctx, t, 870, 1060, amp=4)
    if lt < 0.5:
        darken(ctx, 1 - lt / 0.5)

# ---------------------------------------------------------------- 1  eyes open under a burning sun
def sc_wake(ctx, t):
    """POV on your back: eyelids open straight into the sun; glare settles"""
    st, d = L(1)
    lt = t - st
    def bg(b, t):
        camera(b, 1.1 + 0.03 * math.sin(t * 0.8), 540 + 10 * math.sin(t * 0.5), 900, rot=0.06 + 0.02 * math.sin(t * 0.6))
        eg_desert(b, t, pan=0, horizon=1900, pyr=None, far_pyr=False, dunes=False, ripples=False)
        glow(b, 420, 700, 700, '#FFF4D6', 0.6)
        glow(b, 420, 700, 160, '#FFFFFF', 1.0)
    blur = int(round(lerp(10, 2, ease(prog(lt, 0.1, d)))))
    cine.frame(ctx, t, bg, None, blur=max(1, blur), dust=0.0, vig=0.5)
    darken(ctx, 0.55 * (1 - ease(prog(lt, 0.2, 1.6))), '#FFFFFF')            # blinding glare
    glow(ctx, 420, 700, 260, '#FFFFFF', 0.4 + 0.2 * math.sin(t * 9))
    o = ease(prog(lt, 0.0, 0.6))
    o *= 1 - 0.85 * math.sin(math.pi * prog(lt, 0.9, 1.25))                   # a squinting blink
    o *= 1 - 0.45 * ease(prog(lt, 1.6, 2.2))                                   # then squint against the sun
    lid = (1 - o) * 980
    setc(ctx, '#0A0604')
    ctx.rectangle(0, 0, W, lid); ctx.fill(); ctx.rectangle(0, H - lid, W, lid); ctx.fill()
    for y0, sgn in ((lid, 1), (H - lid, -1)):
        g = cairo.LinearGradient(0, y0, 0, y0 + sgn * 220)
        g.add_color_stop_rgba(0, 0.25, 0.08, 0.02, 0.85); g.add_color_stop_rgba(1, 0.25, 0.08, 0.02, 0)
        ctx.rectangle(0, min(y0, y0 + sgn * 220), W, 220); ctx.set_source(g); ctx.fill()

# ---------------------------------------------------------------- 2  thousands of people hauling stone
TEAMS = [(-200, 1180, 48, 8, 1), (420, 1140, 38, 7, 2), (-650, 1265, 66, 8, 3), (150, 1350, 86, 7, 4)]

def site(b, t, pan, horizon=1060, pyr=0.55, z=1.0, cy=1100, dusk=0.0):
    camera(b, z, 540, cy)
    eg_desert(b, t, pan=pan, horizon=horizon, pyr=pyr, pyr_x=640, pyr_w=900, dusk=dusk)
    for (x0, y, h, n, sd) in TEAMS:                                    # hauling teams crossing the sand
        speed = h * 0.85
        x = (x0 + t * speed - pan * (y - horizon) / 500) % 1700 - 400
        shadow(b, x + h, y + 2, h * 2.4, 0.25)
        haul_team(b, x, y, h, t, n=n, seed=sd, dusk=dusk)

def sc_site(ctx, t):
    st, d = L(2)
    lt = t - st
    k = ease(prog(lt, 0, d))
    def bg(b, t):
        site(b, t, pan=-30 * k, z=lerp(1.0, 1.08, k))
    def fg(c, t):
        camera(c, lerp(1.0, 1.04, k), 540, 1100)
        s = 0.62
        p = pose(look=(1.0, -0.1), brow=0.8, blink=blink_at(t, 2), mouth=0.15)
        shadow(c, 150, 1620, 120, 0.45)
        draw_character(c, 150, 1620, s, YOU, p, 1)
        sand_at_feet(c, 90, 220, 1622, 8, seed=4, s=0.7)
    cine.frame(ctx, t, bg, fg, blur=2, rim=RIM, dust=0.3, vig=0.5)
    heat_shimmer(ctx, t, 930, 1120, amp=3)

# ---------------------------------------------------------------- 3  "they must be slaves. I'd better hide."
def sc_think(ctx, t):
    st, d = L(3)
    lt = t - st
    sink = ease(prog(lt, 1.7, 2.6))
    def bg(b, t):
        site(b, t, pan=60, z=1.25, cy=1080)
    def fg(c, t):
        camera(c, 1.0, 540, 960)
        s = 0.95
        fy = 1620 + 85 * sink
        p = pose(look=(lerp(0.6, -0.2, sink), lerp(-0.2, 0.15, sink)), brow=1.0, blink=blink_at(t, 3), mouth=0.1 * (1 - sink),
                 arm_f=0.25, elbow_f=0.4, arm_b=0.25, elbow_b=0.4)
        draw_character(c, 560, fy, s, YOU, p, 0)
        sweat(c, 560, fy - 452 * s, s, t)
        rough_block(c, 540, 1700, 760, 400)
    cine.frame(ctx, t, bg, fg, blur=6, rim=RIM, dust=0.3, vig=0.55)
    a = ease(prog(lt, 0.4, 0.8)) * (1 - ease(prog(lt, 1.6, 1.9)))
    label(ctx, 'SLAVES?', 540, 560, 130, '#FFFFFF', a, stroke=18)

# ---------------------------------------------------------------- 4/5  the haulers up close: "but you'd be wrong" / Egyptian workers
HAUL_S = 0.5                                   # worker scale: 1.70 m -> 261 px  (k = 1.53 px/cm)
HAUL_K = HAUL_S * 522 / 170
HAUL_W = 5.0                                   # walk phase rad/s
HAUL_V = 140 * HAUL_S / math.pi * HAUL_W       # px/s: feet stay planted
WLOOKS = [WORKER, WORKER2, WORKER3, WORKER2, WORKER, WORKER3]

def haul_shot(ctx, t, z=1.0, cx=560, cy=1200):
    T = t - S[4]
    pan = HAUL_V * T
    def bg(b, t):
        camera(b, z, 540, 1000)
        eg_desert(b, t, pan=pan * 0.6, horizon=980, pyr=0.55, pyr_x=760, pyr_w=640)
        for (x0, y, h, n, sd) in TEAMS[:2]:
            x = (x0 + t * h * 0.85 - pan * 0.3) % 1700 - 400
            haul_team(b, x, y - 120, h * 0.8, t, n=n, seed=sd)
    def fg(c, t):
        camera(c, z, cx, cy)
        gy = GROUND
        rng = np.random.default_rng(12)
        for j in range(30):                                     # sand clumps sliding past (ground speed = walking speed)
            lx = (rng.uniform(0, 1700) - pan) % 1700 - 300
            setc(c, '#B88A50', 0.5); ellipse(c, lx, gy + rng.uniform(4, 60), rng.uniform(14, 34), rng.uniform(3, 7)); c.fill()
        bx = 250
        shadow(c, bx, gy + 4, 170, 0.45)
        anchor = sledge_block(c, bx, gy, HAUL_K, wet=1.0, bw=130, bh=105)
        hands = []
        xs = [450, 560, 670, 780, 890]
        for j, x in enumerate(xs):
            ph = T * HAUL_W + j * 0.7
            p = walk_pose(ph)
            p.update(lean=0.24 + 0.03 * math.sin(ph * 2), arm_f=-0.55 + 0.08 * math.sin(ph), elbow_f=-0.25, arm_b=-0.4, elbow_b=-0.2,
                     look=(1.0, 0.1), brow=0.5, blink=blink_at(t, j), mouth=0.15 + 0.1 * math.sin(t * 3 + j))
            shadow(c, x, gy + 4, 80, 0.4)
            pts = worker(c, x, gy, HAUL_S, WLOOKS[j], p, 1)
            hands.append(pts['hand_f'])
        setc(c, '#B8955A'); c.set_line_width(6); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(*anchor)
        for hx, hy in hands:
            c.line_to(hx, hy)
        c.stroke()
        setc(c, '#E8D09A', 0.5); c.set_line_width(2); c.move_to(*anchor)
        for hx, hy in hands:
            c.line_to(hx, hy - 2)
        c.stroke()
    cine.frame(ctx, t, bg, fg, blur=3, rim=RIM, dust=0.35, vig=0.5)
    heat_shimmer(ctx, t, 900, 1020, amp=3)

def sc_wrong(ctx, t):
    st, d = L(4)
    lt = t - st
    haul_shot(ctx, t, z=lerp(1.25, 1.12, ease_out(prog(lt, 0, d))), cx=570, cy=1250)
    label(ctx, 'SLAVES', 540, 560, 140, '#FFFFFF', ease(prog(lt, 0.0, 0.15)), stroke=18)
    k = prog(lt, 0.35, 0.6)
    if k > 0:
        setc(ctx, '#FF3B3B', 0.95); ctx.set_line_width(18); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(250, 560); ctx.line_to(250 + 580 * ease(k), 560 - 120 * ease(k)); ctx.stroke()
    flash(ctx, lt, 0.6, 0.18)

def sc_workers(ctx, t):
    st, d = L(5)
    lt = t - st
    haul_shot(ctx, t, z=lerp(1.12, 1.0, ease(prog(lt, 0, d))), cx=lerp(570, 560, ease(prog(lt, 0, d))), cy=lerp(1250, 1200, ease(prog(lt, 0, d))))
    label(ctx, 'EGYPTIAN', 540, 520, 110, '#FFFFFF', ease(prog(lt, 0.2, 0.5)), stroke=16)
    label(ctx, 'WORKERS', 540, 640, 120, '#FFD400', ease(prog(lt, 0.6, 0.9)), stroke=16)

# ---------------------------------------------------------------- 6  farmers, who came when the Nile flooded their fields
def hoe(c, hand, ang, s):
    """a wooden hoe held at the hand: shaft along ang (0 = straight down), blade at the end"""
    hx, hy = hand
    L = 210 * s
    ex, ey = hx + math.sin(ang) * L, hy + math.cos(ang) * L
    sx, sy = hx - math.sin(ang) * 60 * s, hy - math.cos(ang) * 60 * s
    setc(c, '#6A4626'); c.set_line_width(10 * s); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(sx, sy); c.line_to(ex, ey); c.stroke()
    setc(c, '#5A3A20'); c.set_line_width(14 * s)
    c.move_to(ex, ey); c.line_to(ex - math.cos(ang) * 70 * s, ey + math.sin(ang) * 70 * s); c.stroke()

def sc_farm(ctx, t):
    st, d = L(6)
    lt = t - st
    u = lt / d
    flood = ease(prog(u, 0.32, 0.72))
    walk = prog(u, 0.62, 1.0)
    def bg(b, t):
        camera(b, 1.0, 540, 960)
        eg_desert(b, t, pan=0, horizon=HZ, pyr=0.6, pyr_x=900, pyr_w=230, dunes=False, ripples=False, far_pyr=False)
        field(b, t, horizon=HZ, flood=flood)
        for j, (px, ph) in enumerate(((60, 160), (190, 210), (330, 140), (620, 180), (760, 230))):
            palm(b, px, HZ + 8, ph, t, seed=j, lean=0.05 * (j % 2 * 2 - 1))
    def fg(c, t):
        camera(c, 1.0, 540, 960)
        # raised dyke path the farmer stands on (stays dry while the fields go under)
        g = cairo.LinearGradient(0, GROUND - 20, 0, GROUND + 80)
        g.add_color_stop_rgba(0, *hexc('#9C7A4A')); g.add_color_stop_rgba(1, *hexc('#5E4426'))
        c.move_to(-100, GROUND - 14)
        for x in range(-100, 1300, 40):
            c.line_to(x, GROUND - 14 + 4 * math.sin(x * 0.05))
        c.line_to(1300, GROUND + 90); c.line_to(-100, GROUND + 90); c.close_path(); c.set_source(g); c.fill()
        s = 0.6
        if walk <= 0:
            x = 360
            sw = math.sin(t * 4.2)
            p = pose(look=(0.9, 0.5), brow=0.2, blink=blink_at(t, 1), lean=0.18 + 0.08 * sw,
                     arm_f=lerp(0.5, 1.6, 0.5 + 0.5 * sw), elbow_f=-0.3, arm_b=lerp(0.4, 1.4, 0.5 + 0.5 * sw), elbow_b=-0.2,
                     leg_f=0.2, leg_b=-0.15)
            if flood > 0.2:
                p.update(look=(-1.0, 0.0), brow=0.8, lean=0.0, arm_f=0.3, arm_b=0.1, elbow_f=0.3)
            shadow(c, x, GROUND + 2, 90, 0.4)
            pts = worker(c, x, GROUND, s, WORKER, p, 1)
            hoe(c, pts['hand_f'], lerp(0.9, 0.2, 0.5 + 0.5 * sw) if flood <= 0.2 else 0.15, s)
        else:
            ph = walk * d * 0.38 * 6.0
            x = 360 + 140 * s / math.pi * ph
            p = walk_pose(ph); p.update(look=(1.0, -0.05), blink=blink_at(t, 1), arm_f=0.2)
            shadow(c, x, GROUND + 2, 90, 0.4)
            pts = worker(c, x, GROUND, s, WORKER, p, 1)
            hoe(c, (pts['hand_f'][0], pts['hand_f'][1]), -2.6, s)
    cine.frame(ctx, t, bg, fg, blur=2, rim=RIM, dust=0.2, vig=0.5)
    label(ctx, 'FARMERS', 540, 520, 120, '#FFFFFF', ease(prog(u, 0.08, 0.16)) * (1 - ease(prog(u, 0.3, 0.36))), stroke=16)
    label(ctx, 'NILE FLOOD', 540, 520, 120, '#7FD0FF', ease(prog(u, 0.38, 0.46)), stroke=16)
    a = ease(prog(u, 0.66, 0.74))
    if a > 0:                                                   # an arrow toward the pyramid on the horizon
        setc(ctx, '#FFD400', a); ctx.set_line_width(10); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(560, 760); ctx.curve_to(680, 700, 780, 760, 850, 870); ctx.stroke()
        poly(ctx, [(830, 880), (880, 905), (870, 850)]); ctx.fill()
        label(ctx, 'TO THE PYRAMID', 540, 660, 64, '#FFD400', a, stroke=12)

# ---------------------------------------------------------------- 7  2.3 million blocks
PB = 900                       # base width in px
PH = PB / 230.3 * 146.6        # true height
PBY = 1400                     # base line
NROWS = 30

def sc_blocks(ctx, t):
    st, d = L(7)
    lt = t - st
    p = ease(prog(lt, 0.2, d - 0.5))
    def bg(b, t):
        camera(b, 1.0, 540, 960)
        eg_desert(b, t, pan=200, horizon=PBY + 10, pyr=None, far_pyr=False, ripples=False)
    def fg(c, t):
        camera(c, lerp(1.0, 1.05, ease(prog(lt, 0, d))), 540, 1100)
        cx = 540
        rows = p * NROWS
        for r in range(NROWS):
            if r > rows:
                break
            y0 = PBY - PH * r / NROWS; y1 = PBY - PH * (r + 1) / NROWS
            hw0 = PB / 2 * (1 - r / NROWS); hw1 = PB / 2 * (1 - (r + 1) / NROWS)
            part = clamp(rows - r)                                 # current row fills from left to right
            nb = max(1, int(hw0 * 2 / 30))
            for q in range(nb):
                if q / nb > part:
                    break
                xa = cx - hw0 + hw0 * 2 * q / nb; xb = cx - hw0 + hw0 * 2 * (q + 1) / nb
                f = (xa - (cx - hw0)) / (2 * hw0)
                col = _mixc('#F0DAA8', '#B8925E', f)
                drop = (1 - ease(clamp((part - q / nb) * 6))) * 40 if r == int(rows) else 0
                xa1 = max(xa, cx - hw1) if xa < cx - hw1 else xa
                xb1 = min(xb, cx + hw1) if xb > cx + hw1 else xb
                poly(c, [(xa, y0 - drop), (xb, y0 - drop), (xb1, y1 - drop), (xa1, y1 - drop)]); c.set_source_rgba(*col); c.fill()
                setc(c, '#000000', 0.12); c.set_line_width(1.2)
                poly(c, [(xa, y0 - drop), (xb, y0 - drop), (xb1, y1 - drop), (xa1, y1 - drop)]); c.stroke()
        # ghost outline of the finished pyramid
        c.save(); c.set_dash([16, 10]); setc(c, '#FFFFFF', 0.55); c.set_line_width(4)
        poly(c, [(cx - PB / 2, PBY), (cx + PB / 2, PBY), (cx, PBY - PH)]); c.stroke(); c.restore()
        shadow(c, cx + 40, PBY + 4, PB * 0.6, 0.35, dx=0.1)
        # you, to scale: 1.75 m at PB/230.3 px per metre (about 7 px)
        ppm = PB / 230.3
        yx = cx + 300
        setc(c, '#9B2F2F'); c.rectangle(yx - 1.5, PBY - 1.75 * ppm, 3, 1.75 * ppm); c.fill()
    cine.frame(ctx, t, bg, fg, blur=2, rim=RIM, dust=0.2, vig=0.45)
    n = int(round(2300000 * p / 1000)) * 1000
    label(ctx, f'{n:,}', 540, 470, 130, '#FFFFFF', ease(prog(lt, 0.1, 0.4)), stroke=18)
    label(ctx, 'BLOCKS', 540, 570, 70, '#FFD400', ease(prog(lt, 0.3, 0.6)), stroke=12)
    a = ease(prog(lt, 1.0, 1.4))
    yx = 540 + 300
    zz = lerp(1.0, 1.05, ease(prog(lt, 0, d)))
    sx, sy = 540 + (yx - 540) * zz, 1100 + (PBY - 4 - 1100) * zz
    setc(ctx, '#FF3B3B', a); ctx.set_line_width(5); circle(ctx, sx, sy, 22); ctx.stroke()
    label(ctx, 'YOU', sx + 10, sy - 40, 40, '#FF6A6A', a, stroke=8)

# ---------------------------------------------------------------- 8  no money
COINS = [(float(x), float(v), float(r), float(w)) for x, v, r, w in np.random.default_rng(8).uniform([60, 0.6, 30, 3], [1020, 1.2, 60, 9], (16, 4))]

def sc_money(ctx, t):
    st, d = L(8)
    lt = t - st
    def bg(b, t):
        camera(b, 1.2, 540, 1000)
        eg_desert(b, t, pan=400, horizon=HZ, pyr=0.6, pyr_x=640, pyr_w=700)
    cine.frame(ctx, t, bg, None, blur=8, dust=0.3, vig=0.6)
    darken(ctx, 0.25, '#2A1808')
    gone = ease(prog(lt, 0.9, 1.3))
    for j, (x, v, r, w) in enumerate(COINS):
        y = -100 + (lt + j * 0.07) * v * 1100
        if y > H + 100:
            continue
        coin(ctx, x, y, r, ang=t * w + j, a=1 - gone)
    a = ease(prog(lt, 0.05, 0.3))
    coin(ctx, 540, 900, 210, ang=0.0, a=a)
    k = ease_out(prog(lt, 0.55, 0.8))
    if k > 0:
        pp = 1 + 0.4 * (1 - k)
        ctx.save(); ctx.translate(540, 900); ctx.scale(pp, pp)
        setc(ctx, '#000000', 0.6); ctx.set_line_width(56); circle(ctx, 0, 0, 260); ctx.stroke()
        ctx.move_to(-184, -184); ctx.line_to(184, 184); ctx.stroke()
        setc(ctx, '#FF2E2E', k); ctx.set_line_width(42); circle(ctx, 0, 0, 260); ctx.stroke()
        ctx.move_to(-184, -184); ctx.line_to(184, 184); ctx.stroke()
        ctx.restore()
    label(ctx, 'NO MONEY', 540, 470, 130, '#FFFFFF', ease(prog(lt, 0.6, 0.85)), stroke=18)
    flash(ctx, lt - 0.55, 0.35, 0.12)

# ---------------------------------------------------------------- 9  paid in bread and beer
def sc_pay(ctx, t):
    st, d = L(9)
    lt = t - st
    def bg(b, t):
        camera(b, 1.15, 540, 1000)
        site(b, t, pan=200, z=1.15, cy=1050)
    def fg(c, t):
        camera(c, 1.0, 540, 960)
        s = 1.1
        p = pose(look=(lerp(0.0, -0.4, ease(prog(lt, 0.5, 0.9))), 0.6), brow=-0.3, blink=blink_at(t, 2),
                 mouth=0.35 * ease(prog(lt, 1.6, 1.9)), arm_f=0.3, elbow_f=0.6, arm_b=0.3, elbow_b=0.6)
        worker(c, 540, 1560, s, WORKER2, p, 0)
        # table: a plain wooden board on trestles, front cloth to the ground
        setc(c, '#000000', 0.3); c.rectangle(90, 1300, 920, 24); c.fill()
        g = cairo.LinearGradient(0, 1270, 0, 1310)
        g.add_color_stop_rgba(0, *hexc('#9A6A3A')); g.add_color_stop_rgba(1, *hexc('#6A4626'))
        c.rectangle(80, 1270, 920, 40); c.set_source(g); c.fill()
        g = cairo.LinearGradient(0, 1310, 0, 1920)
        g.add_color_stop_rgba(0, *hexc('#E8DCC0')); g.add_color_stop_rgba(1, *hexc('#B8A880'))
        c.rectangle(100, 1310, 880, 700); c.set_source(g); c.fill()
        for q in range(9):
            setc(c, '#000000', 0.06); c.set_line_width(4); c.move_to(140 + q * 100, 1310); c.line_to(150 + q * 100, 1920); c.stroke()
        kk = 3.0
        items = [(200, 'L0', 0.25), (300, 'L1', 0.35), (390, 'L0', 0.45), (690, 'J', 0.95), (820, 'J', 1.05), (930, 'L1', 1.15)]
        for (x, kind, t0) in items:
            e = ease_out(prog(lt, t0, t0 + 0.25))
            if e <= 0:
                continue
            yy = 1272 - 40 * (1 - e)
            setc(c, '#000000', 0.25 * e); ellipse(c, x + 8, 1274, 50, 6); c.fill()
            if kind == 'J':
                beer_jar(c, x, yy, kk, a=e)
            else:
                loaf(c, x, yy, kk, kind=int(kind[1]), a=e)
    cine.frame(ctx, t, bg, fg, blur=6, rim=RIM, dust=0.3, vig=0.55)
    label(ctx, 'BREAD', 300, 1080, 84, '#FFD9A0', ease(prog(lt, 0.4, 0.7)), stroke=14)
    label(ctx, 'BEER', 780, 1000, 84, '#FFD9A0', ease(prog(lt, 1.0, 1.3)), stroke=14)
    label(ctx, '= YOUR PAY', 540, 520, 100, '#FFD400', ease(prog(lt, 1.6, 1.9)), stroke=16)

# ---------------------------------------------------------------- 10  bread baked in clay pots up to 12 kg each
def coals(c, x0, x1, y, t, h=70):
    g = cairo.LinearGradient(0, y - h, 0, y + 40)
    g.add_color_stop_rgba(0, 0.25, 0.1, 0.05, 1); g.add_color_stop_rgba(1, 0.1, 0.04, 0.02, 1)
    c.rectangle(x0, y - h, x1 - x0, h + 400); c.set_source(g); c.fill()
    rng = np.random.default_rng(5)
    for _ in range(160):
        px, py = rng.uniform(x0, x1), rng.uniform(y - h, y + 30)
        br = 0.5 + 0.5 * math.sin(t * rng.uniform(2, 6) + rng.uniform(0, 6))
        setc(c, '#FF6A1A', 0.35 + 0.5 * br); circle(c, px, py, rng.uniform(4, 11)); c.fill()
        setc(c, '#FFD27A', 0.3 * br); circle(c, px, py, rng.uniform(2, 4)); c.fill()

def sc_bedja(ctx, t):
    st, d = L(10)
    lt = t - st
    cut = 0.48 * d
    if lt < cut:
        k = ease(prog(lt, 0, cut))
        def bg(b, t):
            g = cairo.LinearGradient(0, 0, 0, H)
            g.add_color_stop_rgba(0, *hexc('#3A2414')); g.add_color_stop_rgba(1, *hexc('#120804'))
            b.rectangle(0, 0, W, H); b.set_source(g); b.fill()
            setc(b, '#8A6A48', 0.5); b.rectangle(0, 300, W, 600); b.fill()                       # mud-brick wall
            for r in range(10):
                for q in range(8):
                    setc(b, '#5A3E26', 0.5); b.set_line_width(3); b.rectangle(q * 150 - (r % 2) * 75, 300 + r * 60, 150, 60); b.stroke()
            glow(b, 540, 1300, 900, '#FF7A2A', 0.5)
        def fg(c, t):
            camera(c, lerp(1.0, 1.08, k), 540, 1250)
            coals(c, -100, 1180, 1420, t)
            pk = 5.5
            for j, x in enumerate((140, 330, 540, 750, 940)):
                bedja(c, x, 1400 + (j % 2) * 30, pk, glow_a=0.8 + 0.2 * math.sin(t * 3 + j))
            for j in range(8):                                                                  # heat wisps
                u = ((t * 0.4 + j * 0.13) % 1)
                setc(c, '#FFFFFF', 0.06 * (1 - u)); ellipse(c, 120 + j * 120 + 40 * math.sin(t + j), 1100 - u * 600, 50 + u * 60, 90); c.fill()
        cine.frame(ctx, t, bg, fg, blur=3, rim=('#FF9A50', 0.4, 5, -3), shade=False, dust=0.2, vig=0.7)
        heat_shimmer(ctx, t, 600, 1250, amp=5)
        label(ctx, 'CLAY BREAD POTS', 540, 520, 80, '#FFD9A0', ease(prog(lt, 0.3, 0.6)), stroke=14)
        return
    v = lt - cut
    k = ease(prog(v, 0, d - cut))
    def bg(b, t):
        camera(b, 1.2, 540, 1000)
        site(b, t, pan=500, z=1.2, cy=1050)
    def fg(c, t):
        camera(c, lerp(1.0, 1.04, k), 540, 1000)
        s = 1.0
        fy = 1720
        strain = 1.5 * math.sin(t * 40)
        lift = 20 * ease(prog(v, 0.2, 0.8))
        p = pose(look=(0.0, 0.7), brow=1.0, blink=0.5, mouth=0.25, bob=strain,
                 arm_f=0.42, elbow_f=-1.0, arm_b=0.42, elbow_b=-1.0)
        shadow(c, 540, fy + 4, 160, 0.45)
        pts = draw_character(c, 540, fy, s, YOU, p, 0)
        sweat(c, 540, fy - 452 * s + strain, s, t, seed=2)
        hy = fy - 190 * s - 60 * s - lift
        bedja(c, 540, hy + 90, 3.4, glow_a=0.0)
        for sx in (-1, 1):                                                                    # hands over the pot rim
            setc(c, YOU['skin']); circle(c, 540 + sx * 82, hy - 30, 17 * s); c.fill()
    cine.frame(ctx, t, bg, fg, blur=6, rim=RIM, dust=0.3, vig=0.55)
    pp = 1 + 0.3 * (1 - ease_out(prog(v, 0.3, 0.55)))
    ctx.save(); ctx.translate(540, 520); ctx.scale(pp, pp)
    label(ctx, '12 KG', 0, 0, 160, '#FFD400', ease(prog(v, 0.3, 0.5)), stroke=20)
    ctx.restore()
    label(ctx, 'EACH', 540, 620, 70, '#FFFFFF', ease(prog(v, 0.6, 0.9)), stroke=12)

# ---------------------------------------------------------------- 11  you walk to the river
RIV_HZ = 780
RIV_FAR = 860
RIV_NEAR = 1380

def river_bg(b, t, pan, top=RIV_FAR, near=RIV_NEAR, dusk=0.0, banks=True):
    eg_desert(b, t, pan=pan * 0.3, horizon=RIV_HZ, pyr=0.6, pyr_x=820, pyr_w=260, dunes=False, ripples=False, dusk=dusk)
    setc(b, _mixc('#7A9A48', '#3A3A24', dusk)); b.rectangle(-500, RIV_HZ, 2200, top - RIV_HZ + 10); b.fill()
    for j in range(9):
        palm(b, ((j * 157 - pan * 0.4) % 1500) - 200, top + 4, 150 + (j * 37) % 70, t, dusk=dusk, seed=j, lean=0.06 * ((j % 3) - 1))
    for j in range(12):
        papyrus(b, ((j * 113 - pan * 0.45) % 1500) - 200, top + 14, 80, t, dusk=dusk, seed=j + 20, n=5)
    nile(b, t, top=top + 10, bottom=near + 40, dusk=dusk, pan=pan)

def near_bank(c, y, pan=0.0, dusk=0.0):
    g = cairo.LinearGradient(0, y - 10, 0, H)
    g.add_color_stop_rgba(0, *_mixc('#8A6A40', '#3A2A24', dusk)); g.add_color_stop_rgba(0.15, *_mixc('#C9A06A', '#5A3A30', dusk))
    g.add_color_stop_rgba(1, *_mixc('#A8804E', '#2A1A18', dusk))
    c.move_to(-200, H + 100); c.line_to(-200, y)
    for x in range(-200, 1320, 30):
        c.line_to(x, y + 8 * math.sin((x + pan) * 0.012) + 4 * math.sin((x + pan) * 0.05))
    c.line_to(1320, H + 100); c.close_path(); c.set_source(g); c.fill()
    setc(c, '#5E4426', 0.6); c.set_line_width(5)
    c.move_to(-200, y + 4)
    for x in range(-200, 1320, 30):
        c.line_to(x, y + 4 + 8 * math.sin((x + pan) * 0.012) + 4 * math.sin((x + pan) * 0.05))
    c.stroke()

def sc_river(ctx, t):
    st, d = L(11)
    lt = t - st
    ph = lt * 6.0
    s = 0.62
    v = 140 * s / math.pi * 6.0
    pan = v * lt
    def bg(b, t):
        camera(b, 1.0, 540, 960)
        river_bg(b, t, pan)
    def fg(c, t):
        camera(c, 1.0, 540, 960)
        near_bank(c, RIV_NEAR, pan=pan)
        rng = np.random.default_rng(31)
        for j in range(24):
            lx = (rng.uniform(0, 1600) - pan) % 1600 - 260
            setc(c, '#8E6A3E', 0.45); ellipse(c, lx, 1480 + rng.uniform(0, 300), rng.uniform(10, 26), rng.uniform(3, 6)); c.fill()
        x = 420
        fy = 1640
        p = walk_pose(ph); p.update(look=(1.0, 0.25), blink=blink_at(t, 4), lean=0.04, mouth=0.05)
        shadow(c, x, fy + 4, 100, 0.45)
        draw_character(c, x, fy, s, YOU, p, 1)
        sweat(c, x + 10 * s, fy - 452 * s, s, t, seed=1)
        for j in range(3):                                                  # sharp foreground papyrus on the right
            papyrus(c, ((980 + j * 140 - pan * 1.3) % 1500) - 100, H + 40, 520, t, seed=40 + j, n=4)
    cine.frame(ctx, t, bg, fg, blur=2, rim=RIM, dust=0.25, vig=0.5)

# ---------------------------------------------------------------- 12  "Bad idea." (eyes and ears breaking the surface)
def sc_bad(ctx, t):
    st, d = L(12)
    lt = t - st
    wl = 1020
    rise = ease(prog(lt, 0.0, 1.0))
    k = 3.6
    def bg(b, t):
        camera(b, 1.0, 540, 960)
        eg_desert(b, t, pan=900, horizon=620, pyr=None, far_pyr=False, dunes=False, ripples=False)
        setc(b, '#6A8A40'); b.rectangle(-200, 620, 1500, 90); b.fill()
        for j in range(7):
            palm(b, j * 170 - 40, 700, 110 + (j * 23) % 40, t, seed=j + 3)
        for j in range(10):
            papyrus(b, j * 120 - 40, 712, 60, t, seed=j + 60, n=4)
        nile(b, t, top=705, bottom=H + 200, pan=0, glint=0.6)
    def fg(c, t):
        camera(c, 1.0 + 0.04 * rise, 540, 1000)
        hy = wl + lerp(700, 490, rise)
        hippo(c, 1250, hy, k, facing=-1, jaw=0.0, t=t, wet=1.0, blink=blink_at(t, 7, 2.5))
        water_over(c, wl, t, a=0.86)
        ripple_rings(c, 540, wl + 4, t, t0=st + 0.15, n=4, r0=120, sp=220, a=0.55, period=0.35)
    cine.frame(ctx, t, bg, fg, blur=3, rim=RIM, dust=0.0, vig=0.75)
    darken(ctx, 0.15 * rise)

# ---------------------------------------------------------------- 13  hippos lived in the Nile
def sc_hippo(ctx, t):
    st, d = L(13)
    lt = t - st
    wl = 1230
    k = 1.8
    rise = ease_out(prog(lt, 0.0, 0.6))
    jaw = ease(prog(lt, 0.6, 1.1))
    def bg(b, t):
        camera(b, 1.05, 540, 1000)
        river_bg(b, t, 300, near=RIV_NEAR + 40)
    def fg(c, t):
        camera(c, 1.05, 540, 1000)
        hy = wl + lerp(330, 40, rise)
        hippo(c, 900, hy, k, facing=-1, jaw=jaw, t=t, wet=1.0)
        water_over(c, wl, t, a=0.82)
        splash(c, 640, wl, t, st + 0.1, size=1.0, n=30, seed=4)
        ripple_rings(c, 640, wl + 4, t, t0=st + 0.1, n=3, r0=100, sp=300, a=0.6, period=0.3)
        near_bank(c, RIV_NEAR + 40, pan=300)
        s = 175 * k / 522
        back = ease(prog(lt, 0.3, 0.9))
        x = 200 - 60 * back
        p = pose(look=(1.0, -0.2), brow=1.0, blink=0.0, mouth=0.4, lean=-0.12 * back,
                 arm_f=lerp(0.1, 1.2, back), elbow_f=0.8, arm_b=lerp(0.1, 0.9, back), leg_f=0.25 * back, leg_b=-0.2 * back)
        shadow(c, x, 1600 + 4, 70, 0.45)
        draw_character(c, x, 1600, s, YOU, p, 1)
    cine.frame(ctx, t, bg, fg, blur=2, rim=RIM, dust=0.0, vig=0.6)
    label(ctx, 'HIPPOS', 540, 520, 140, '#FFFFFF', ease(prog(lt, 0.4, 0.7)), stroke=18)

# ---------------------------------------------------------------- 14  they could flip boats
def sc_flip(ctx, t):
    st, d = L(14)
    lt = t - st
    wl = 1180
    k = 1.7
    s = 175 * k / 522
    bob = 6 * math.sin(t * 3)
    up = ease(prog(lt, 0.15, 0.55))                 # the hippo's back rises under the boat
    down = ease(prog(lt, 1.2, 1.8))                 # ...and sinks away again
    tilt = 0.55 * up
    flip = ease(prog(lt, 0.6, 1.05))
    ang = tilt + (math.pi - tilt) * flip
    lift = 120 * up * (1 - ease(prog(lt, 0.95, 1.15)))
    thrown = prog(lt, 0.45, 0.95)
    surf = ease_out(prog(lt, 1.35, 1.75))
    bx = 600
    yx = bx - 330
    def bg(b, t):
        camera(b, 1.0, 540, 960)
        river_bg(b, t, 700, near=H + 200)
    def fg(c, t):
        camera(c, 1.0, 540, 960)
        hippo(c, 900, wl + lerp(360, 215, up) + 150 * down, k, facing=-1, t=t, wet=1.0)
        water_over(c, wl, t, a=0.88)
        c.save(); c.translate(bx, wl + bob - lift); c.rotate(-ang); c.translate(-bx, -(wl + bob))
        reed_boat(c, bx, wl + bob, k)
        if thrown <= 0:
            p = pose(look=(1.0, 0.3), brow=0.3 + up, blink=blink_at(t, 2), mouth=0.4 * up, arm_f=0.6 + up, elbow_f=0.6, arm_b=0.5,
                     leg_f=math.pi / 2 * 0.95, leg_b=math.pi / 2 * 0.9)
            draw_character(c, bx - 40, wl + bob - 24 * k + 190 * s, s, YOU, p, 1)
        c.restore()
        if 0 < thrown < 1:                                                  # you slide off and drop in, arms flailing
            u = thrown
            x = lerp(bx - 60, yx, u)
            fy = lerp(wl - 60, wl + 330, u * u) - 160 * math.sin(math.pi * u)
            c.save(); c.rectangle(-200, -200, 1500, wl + 4 - (-200)); c.clip()
            c.translate(x, fy); c.rotate(-0.5 * u); c.translate(-x, -fy)
            p = pose(look=(0.0, -0.6), brow=1.0, blink=0.0, mouth=0.5, arm_f=2.6 + 0.3 * math.sin(t * 20), elbow_f=0.3,
                     arm_b=2.4 - 0.3 * math.sin(t * 20), elbow_b=0.3, leg_f=0.4, leg_b=-0.3)
            draw_character(c, x, fy, s, YOU, p, 0)
            c.restore()
        splash(c, yx, wl, t, st + 0.9, size=0.8, n=24, seed=8)
        splash(c, bx, wl, t, st + 1.12, size=1.2, n=34, seed=9)
        ripple_rings(c, bx, wl + 4, t, t0=st + 1.12, n=3, r0=120, sp=280, a=0.6, period=0.25)
        if surf > 0:                                                         # your head pops back up: you're fine
            hy = wl + lerp(110, -55, surf)
            c.save(); c.rectangle(-200, -200, 1500, wl + 6 - (-200)); c.clip()
            p = pose(look=(1.0, -0.3), brow=1.0, blink=blink_at(t, 1), mouth=0.35, arm_f=1.9, elbow_f=0.6, arm_b=1.9, elbow_b=0.6)
            draw_character(c, yx, hy + 452 * s, s, YOU, p, 0)
            c.restore()
            ripple_rings(c, yx, wl + 4, t, t0=st + 1.4, n=2, r0=40, sp=160, a=0.6, period=0.3)
    cine.frame(ctx, t, bg, fg, blur=2, rim=RIM, dust=0.0, vig=0.6)
    flash(ctx, lt - 1.12, 0.35, 0.12)

# ---------------------------------------------------------------- 15  medical recipes for hippo bites
ROWS_GLYPHS = [[0, 1, 3, 7, 2, 1, 4], [5, 8, 1, 0, 3, 4, 2], [3, 2, 0, 1, 8, 7, 5], [1, 4, 5, 3, 0, 2, 8], [7, 0, 2, 8, 1, 3, 4]]

def sc_recipe(ctx, t):
    st, d = L(15)
    lt = t - st
    k = ease(prog(lt, 0.0, 0.8))
    def bg(b, t):
        camera(b, 1.15, 540, 1000)
        river_bg(b, t, 900)
    cine.frame(ctx, t, bg, None, blur=8, dust=0.2, vig=0.7)
    darken(ctx, 0.35, '#1A1006')
    cx, cy, w, h = 540, 1000, 820, 640
    scroll(ctx, cx, cy, w, h, k=k)
    if k > 0.95:
        a = ease(prog(lt, 0.8, 1.2))
        glyph(ctx, 6, cx - 250, cy - 210, 3.0, col='#B0261C', a=a)                # red "hippo" heading
        glyph(ctx, 2, cx - 120, cy - 215, 2.0, col='#B0261C', a=a)
        for r, row in enumerate(ROWS_GLYPHS):
            for q, g in enumerate(row):
                ga = ease(prog(lt, 1.0 + r * 0.15 + q * 0.03, 1.3 + r * 0.15 + q * 0.03))
                glyph(ctx, g, cx - 300 + q * 100, cy - 90 + r * 66, 1.6, a=ga)
    label(ctx, 'MEDICAL RECIPE', 540, 520, 90, '#FFFFFF', ease(prog(lt, 1.2, 1.5)), stroke=16)
    label(ctx, 'FOR HIPPO BITES', 540, 620, 76, '#FF6A5A', ease(prog(lt, 1.8, 2.1)), stroke=14)

# ---------------------------------------------------------------- 16  would you survive a week here?
def sc_ask(ctx, t):
    st, d = L(16)
    lt = t - st
    k = ease(prog(lt, 0, d))
    def bg(b, t):
        camera(b, 1.3, 600, 1060)
        eg_desert(b, t, pan=120, horizon=HZ + 40, dusk=1.0, pyr=0.6, pyr_x=640, pyr_w=720)
    def fg(c, t):
        camera(c, 1.0 + 0.05 * k, 540, 960)
        p = pose(look=(0.0, -0.05), brow=0.7, blink=blink_at(t, 5), mouth=0.06)
        draw_character(c, 540, 2330, 3.0, YOU, p, 0)
        sweat(c, 540, 2330 - 452 * 3.0, 3.0, t, seed=3)
    cine.frame(ctx, t, bg, fg, blur=7, rim=DUSK_RIM, dust=0.3, vig=0.85)
    heat_shimmer(ctx, t, 820, 1060, amp=3)

def sc_end(ctx, t):
    setc(ctx, '#000000'); ctx.paint()
    a = ease(prog(t, END + 0.3, END + 0.9))
    label(ctx, 'FOLLOW FOR MORE', 540, 900, 104, '#FFFFFF', a, stroke=0)
    label(ctx, 'EVERYSTORY', 540, 1000, 60, '#E63946', a, stroke=0)

TIMELINE = [
    (0, S[1], sc_hook, CAPLOW),
    (S[1], S[2], sc_wake, CAP),
    (S[2], S[3], sc_site, CAPLOW),
    (S[3], S[4], sc_think, CAPLOW),
    (S[4], S[5], sc_wrong, CAPLOW),
    (S[5], S[6], sc_workers, CAPLOW),
    (S[6], S[7], sc_farm, CAPLOW),
    (S[7], S[8], sc_blocks, 1640),
    (S[8], S[9], sc_money, 1500),
    (S[9], S[10], sc_pay, CAP),
    (S[10], S[11], sc_bedja, CAPLOW),
    (S[11], S[12], sc_river, 1180),
    (S[12], S[13], sc_bad, CAP),
    (S[13], S[14], sc_hippo, CAPLOW),
    (S[14], S[15], sc_flip, CAPLOW),
    (S[15], S[16], sc_recipe, 1500),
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
    rng = np.random.default_rng(2560)
    def wind(t0, d, g=0.12, f=30):
        t = tr.t(d)
        n = tr.lowpass(rng.standard_normal(len(t)), f) * 4
        env = (0.7 + 0.25 * np.sin(2 * np.pi * 0.13 * t)) * np.minimum(1, t / 0.8) * np.minimum(1, (d - t) / 0.8)
        tr.add(t0, n * env, g)
    def whoosh(t0, d, g=0.4):
        t = tr.t(d)
        n = tr.lowpass(rng.standard_normal(len(t)), 12) * 3
        tr.add(t0, n * np.sin(np.pi * t / d) ** 2, g)
    def thud(t0, g=0.3, f=60):
        t = tr.t(0.35)
        tr.add(t0, np.sin(2 * np.pi * f * t) * np.exp(-t * 12) + 0.3 * tr.lowpass(rng.standard_normal(len(t)), 8) * np.exp(-t * 20), g)
    def haul(t0, d, every=0.63, g=0.12):                         # distant rhythmic hauling: rope creak + low murmur
        for k in np.arange(0, d, every):
            t = tr.t(0.4)
            f = 180 + 40 * np.sin(2 * np.pi * 3 * t)
            tr.add(t0 + k, np.tanh(np.sin(2 * np.pi * np.cumsum(f) / SR) * 2) * np.sin(np.pi * t / 0.4) ** 2 * 0.4
                   + tr.lowpass(rng.standard_normal(len(t)), 25) * np.sin(np.pi * t / 0.4), g)
    def clink(t0, g=0.12, f=2400):
        t = tr.t(0.25)
        tr.add(t0, (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 2.7 * t)) * np.exp(-t * 18), g)
    def crackle(t0, d, g=0.12):
        t = tr.t(d)
        n = rng.standard_normal(len(t)) * (rng.random(len(t)) < 0.003)
        tr.add(t0, n * np.minimum(1, t / 0.3), g)
    def water(t0, d, g=0.1):
        t = tr.t(d)
        n = tr.lowpass(rng.standard_normal(len(t)), 6) * 2
        tr.add(t0, n * (0.7 + 0.3 * np.sin(2 * np.pi * 0.4 * t)) * np.minimum(1, t / 0.5) * np.minimum(1, (d - t) / 0.5), g)
    def splash_s(t0, g=0.5, d=0.9):
        t = tr.t(d)
        n = rng.standard_normal(len(t)) - tr.lowpass(rng.standard_normal(len(t)), 4)
        tr.add(t0, n * np.exp(-t * 5) + tr.lowpass(rng.standard_normal(len(t)), 10) * 2 * np.exp(-t * 3), g)
    def grunt(t0, g=0.4, d=1.0):                                   # hippo bellow: a low, rough wheeze-honk
        t = tr.t(d)
        f = 85 + 25 * np.sin(2 * np.pi * 7 * t) + 20 * np.sin(np.pi * t / d)
        tr.add(t0, np.tanh(np.sin(2 * np.pi * np.cumsum(f) / SR) * 3) * np.sin(np.pi * t / d) ** 1.5, g)
    def bubbles(t0, d, g=0.12):
        for k in np.arange(0, d, 0.11):
            t = tr.t(0.08)
            f = rng.uniform(300, 800)
            tr.add(t0 + k + rng.uniform(0, 0.05), np.sin(2 * np.pi * (f + 3000 * t) * t) * np.exp(-t * 40), g)
    def paper(t0, d, g=0.15):
        t = tr.t(d)
        n = rng.standard_normal(len(t)) - tr.lowpass(rng.standard_normal(len(t)), 3)
        tr.add(t0, n * np.sin(np.pi * t / d) * (0.5 + 0.5 * (rng.random(len(t)) < 0.3)), g)
    tr.drone(0, END, 0.05)
    wind(0, S[11], 0.12)
    haul(S[2], S[11] - S[2], 0.63, 0.06)
    whoosh(S[1], 0.8, 0.15)
    tr.heartbeat(S[3] + 1.7, 1.8, bpm=96, gain=0.35)
    whoosh(S[4] - 0.1, 1.2, 0.6)
    tr.stinger(S[4], 0.9)
    for j in range(6):
        thud(S[7] + 0.4 + j * 0.6, 0.18, 70)
    for j in range(10):
        clink(S[8] + j * 0.08 + 0.05, 0.08, 2200 + 300 * (j % 3))
    tr.stinger(S[8] + 0.55, 0.5)
    thud(S[9] + 0.3, 0.12, 90); thud(S[9] + 1.0, 0.12, 80)
    crackle(S[10], 0.48 * L(10)[1], 0.18)
    thud(S[10] + 0.48 * L(10)[1] + 0.3, 0.25, 55)
    water(S[11], END - S[11] + 0.3, 0.12)
    wind(S[11], END - S[11] + 0.5, 0.06)
    bubbles(S[12] + 0.1, 1.0, 0.1)
    tr.stinger(S[12] + 0.05, 0.9)
    splash_s(S[13] + 0.1, 0.4)
    grunt(S[13] + 0.6, 0.45, 1.0)
    whoosh(S[14] + 0.5, 0.7, 0.4)
    splash_s(S[14] + 0.9, 0.35, 0.7)
    splash_s(S[14] + 1.12, 0.55)
    paper(S[15], 0.8, 0.15)
    tr.heartbeat(S[16], END - S[16], bpm=60, gain=0.3)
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
