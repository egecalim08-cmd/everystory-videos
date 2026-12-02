"""Karanlık Bilgiler — "What If You Woke Up in the Amazon Rainforest?" (cinematic 2.5D, standalone video).

Usage (from the repo root, after tools/setup.sh):
  python3 episodes/facts_amazon/episode.py stills      # QA frames -> out/stills
  python3 episodes/facts_amazon/episode.py video       # full render + audio mix -> out/final.mp4

Second "What If You Woke Up In..." video. Ege's 10-sentence script is used word for word, voiced as 15 lines so the
scenes cut every 2-4 s (the voice reads "860" as "eight hundred and sixty"; the caption shows 860).
Narrator: Callum, second person ("you"). Animation-quality rules from Ege (3 Dec 2026): consistent scale, feet on the
ground with contact shadows, one light direction (sun upper left -> rim light (-5, -4), shafts slant down-right),
haze layers for depth, slow camera moves, captions clear of faces. Real sizes are drawn to scale (45 m tree vs a
15-floor building vs a 1.75 m person). No blood, no gore.
"""
import json, math, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'engine'))
import numpy as np
import cairo
from engine import *
from fact_sets import *
from fact_sets import _jmix, _darken
from cine import Episode, Cine, render_stills, render_video, load_audio, mix_audio, mux
from sfx import Track, SR

OUT = HERE / 'out'
DURS = json.load(open(HERE / 'vo' / 'durs.json'))
TEXT = json.load(open(HERE / 'lines.json'))
EP = Episode(TEXT, DURS, gaps={0: 0.25, 1: 0.1, 2: 0.25, 3: 0.35, 4: 0.3, 5: 0.35, 6: 0.15, 7: 0.3, 8: 0.1, 9: 0.3,
                               10: 0.15, 11: 0.35, 12: 0.15, 13: 0.4})
S, DURS, END, DUR = EP.S, EP.durs, EP.end, EP.dur
cine = Cine()
RIM = ('#E8F0B8', 0.35, -5, -4)          # sun upper left, filtered green-gold
DUSK_RIM = ('#9FC0A8', 0.3, -5, -4)
YOU = dict(LOOKS['you'], pack=None)
CAP = 1660
CAPLOW = 1760                             # captions for full-body shots (below the feet)
GROUND = 1530                             # feet line for full-body shots (camera centred at 960)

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

def shadow(c, x, y, w, a=0.45):
    """soft contact shadow on the forest floor"""
    g = cairo.RadialGradient(x, y, 0, x, y, w)
    g.add_color_stop_rgba(0, 0, 0, 0, a); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    c.save(); c.translate(x, y); c.scale(1, 0.18); c.translate(-x, -y)
    c.arc(x, y, w, 0, 2 * math.pi); c.set_source(g); c.fill(); c.restore()

def litter(c, x0, x1, y, n=26, seed=1, s=1.0, night=0.0):
    """a few dead leaves right at the feet (character layer) so the feet sit in the litter, not on it"""
    rng = np.random.default_rng(seed)
    for _ in range(n):
        lx = rng.uniform(x0, x1); ly = y + rng.uniform(-6, 30) * s
        setc(c, _jmix(rng.choice(['#5A4A2A', '#6E5A30', '#4A3E24', '#3E4A26']), night), 0.9)
        c.save(); c.translate(lx, ly); c.rotate(rng.uniform(-0.5, 0.5)); ellipse(c, 0, 0, 22 * s, 7 * s); c.fill(); c.restore()

def wet_character(c, x, fy, s, look, p, facing, wet=1.0):
    """draw the character, then darken soaked patches on the hoodie (clipped to the character with ATOP)"""
    c.push_group()
    draw_character(c, x, fy, s, look, p, facing)
    if wet > 0:
        top = fy - 390 * s + p.get('bob', 0) * s
        c.set_operator(cairo.OPERATOR_ATOP)
        for (dx, dy, r) in ((0, 95, 70), (-48, 70, 34), (48, 70, 34), (-10, 170, 60), (40, 150, 40), (0, 210, 50)):
            cx, cy, rr = x + dx * s, top + dy * s, r * s
            g = cairo.RadialGradient(cx, cy, 0, cx, cy, rr)
            g.add_color_stop_rgba(0, 0.16, 0.02, 0.03, 0.5 * wet); g.add_color_stop_rgba(0.6, 0.16, 0.02, 0.03, 0.35 * wet)
            g.add_color_stop_rgba(1, 0.16, 0.02, 0.03, 0)
            c.save(); c.translate(cx, cy); c.scale(1, 1.25); c.translate(-cx, -cy); c.arc(cx, cy, rr, 0, 2 * math.pi); c.set_source(g); c.fill(); c.restore()
        c.set_operator(cairo.OPERATOR_OVER)
    c.pop_group_to_source(); c.paint()

def sweat(c, x, y, s, t, n=3, seed=0):
    """beads of sweat running down from (x, y)"""
    for j in range(n):
        u = ((t * 0.5 + j * 0.37 + seed * 0.13) % 1.0)
        dx = (j - 1) * 26 * s
        setc(c, '#CDEBFF', 0.85 * (1 - u)); ellipse(c, x + dx, y + u * 70 * s, 5 * s, 8 * s); c.fill()
        setc(c, '#FFFFFF', 0.7 * (1 - u)); circle(c, x + dx - 1.5 * s, y + u * 70 * s - 3 * s, 1.6 * s); c.fill()

def mist(ctx, t, a=0.12, y0=900):
    """slow drifting humid haze"""
    for k in range(5):
        x = ((k * 330 + t * (14 + 4 * k)) % 1700) - 300
        y = y0 + k * 160
        g = cairo.RadialGradient(x, y, 0, x, y, 420)
        g.add_color_stop_rgba(0, 0.85, 0.92, 0.8, a); g.add_color_stop_rgba(1, 0.85, 0.92, 0.8, 0)
        ctx.save(); ctx.translate(x, y); ctx.scale(1.6, 0.45); ctx.translate(-x, -y); ctx.arc(x, y, 420, 0, 2 * math.pi); ctx.set_source(g); ctx.fill(); ctx.restore()

def drips(ctx, t, xs=(180, 420, 760, 960), y0=380, y1=1800, a=0.6, seed=0):
    """water drops falling from the leaves above"""
    for j, x in enumerate(xs):
        per = 1.3 + 0.3 * j
        u = ((t + j * 0.53 + seed) % per) / per
        y = lerp(y0, y1, u * u)
        setc(ctx, '#DDF2FF', a * (1 - u * 0.5)); ellipse(ctx, x, y, 3.5, 9); ctx.fill()

def you_lying(c, x, y, s, sit=0.0, p=None):
    """you on the forest floor, hips at (x, y), legs toward +x. sit 0 = flat on your back, 1 = sitting up.
    The floor is at y + 40*s when lying, y + 18*s when sitting (draw the shadow/litter there)."""
    e = ease(sit)
    p = dict(p or pose(look=(0.4, -1.0)))
    p.update(leg_f=math.pi / 2 * e * 0.97, leg_b=math.pi / 2 * e * 0.92)
    c.save(); c.translate(x, y + lerp(36, 0, e) * s); c.rotate(-math.pi / 2 * (1 - e))
    draw_character(c, 0, 190 * s, s, YOU, p, facing=1)
    c.restore()

# ---------------------------------------------------------------- 0  hook
def sc_hook(ctx, t):
    """establishing: giant buttressed trunks in green haze; you asleep in the leaf litter, small"""
    st, d = L(0)
    lt = t - st
    k = ease(prog(lt, 0, d))
    z = lerp(1.0, 1.1, k)
    def bg(b, t):
        camera(b, z, 540, 1100)
        jungle(b, t, pan=-60 * k)
    def fg(c, t):
        camera(c, z, 540, 1100)
        shadow(c, 520, GROUND + 6, 220, 0.55)
        you_lying(c, 470, GROUND - 40 * 0.62, 0.62, p=pose(blink=1.0, look=(0.4, -1.0)))
        litter(c, 330, 700, GROUND + 6, 30, seed=2, s=0.8)
        understory(c, -260, 1760, 0.9, t, seed=5)
        understory(c, 1260, 1800, 1.0, t, seed=8)
    cine.frame(ctx, t, bg, fg, blur=3, rim=RIM, dust=0.5)
    mist(ctx, t, 0.10)
    drips(ctx, t, a=0.45)
    if lt < 0.5:
        darken(ctx, 1 - lt / 0.5)

# ---------------------------------------------------------------- 1  eyes open
def sc_wake(ctx, t):
    """POV: eyelids open on trunks rising into a closed canopy"""
    st, d = L(1)
    lt = t - st
    def bg(b, t):
        camera(b, 1.06 + 0.03 * math.sin(t * 0.8), 540 + 8 * math.sin(t * 0.5), 820, rot=0.02 * math.sin(t * 0.6))
        jungle_up(b, t)
    blur = int(round(lerp(10, 2, ease(prog(lt, 0.1, d)))))
    cine.frame(ctx, t, bg, None, blur=max(1, blur), dust=0.6, vig=0.9)
    o = ease(prog(lt, 0.0, 0.7))
    o *= 1 - 0.85 * math.sin(math.pi * prog(lt, 1.05, 1.4))
    lid = (1 - o) * 980
    setc(ctx, '#050806')
    ctx.rectangle(0, 0, W, lid); ctx.fill(); ctx.rectangle(0, H - lid, W, lid); ctx.fill()
    for y0, sgn in ((lid, 1), (H - lid, -1)):
        g = cairo.LinearGradient(0, y0, 0, y0 + sgn * 220)
        g.add_color_stop_rgba(0, 0.02, 0.03, 0.02, 0.9); g.add_color_stop_rgba(1, 0.02, 0.03, 0.02, 0)
        ctx.rectangle(0, min(y0, y0 + sgn * 220), W, 220); ctx.set_source(g); ctx.fill()

# ---------------------------------------------------------------- 2  hot and wet, soaked
def sc_soaked(ctx, t):
    st, d = L(2)
    lt = t - st
    cut = 0.45 * d
    if lt < cut:
        # you sit up in the litter and look around
        k = ease(prog(lt, 0, cut))
        sit = prog(lt, 0.1, 1.3)
        def bg(b, t):
            camera(b, 1.15, 540, 1100)
            jungle(b, t, pan=30 * k)
        def fg(c, t):
            camera(c, 1.15, 540, 1100)
            fy = GROUND
            shadow(c, 520, fy + 4, 200, 0.5)
            s = 0.75
            p = pose(look=(lerp(0.4, 1.0, sit), lerp(-1.0, -0.1, sit)), brow=0.5 * sit, blink=blink_at(t, 2),
                     arm_f=lerp(0.1, 0.35, sit), elbow_f=lerp(0.1, -0.4, sit), arm_b=lerp(0.1, 0.3, sit))
            hip_y = fy - lerp(40, 18, ease(sit)) * s
            you_lying(c, 520, hip_y, s, sit=sit, p=p)
            litter(c, 380, 760, fy + 2, 26, seed=4, s=0.85)
            understory(c, 1100, 1800, 1.0, t, seed=11)
        cine.frame(ctx, t, bg, fg, blur=3, rim=RIM, dust=0.6)
        mist(ctx, t, 0.14)
        drips(ctx, t, a=0.5, seed=1)
        return
    # close: soaked hoodie, sweat, steam rising off you
    u = lt - cut
    k = ease(prog(u, 0, d - cut))
    wet = ease(prog(u, 0.1, 1.2))
    def bg(b, t):
        camera(b, 1.5, 560, 1000)
        jungle(b, t, pan=-120, haze=1.2)
    def fg(c, t):
        camera(c, lerp(1.0, 1.05, k), 540, 960)
        p = pose(look=(0.0, -0.6), brow=0.7, blink=blink_at(t, 1), mouth=0.25 + 0.1 * math.sin(t * 4),
                 arm_f=0.15, elbow_f=0.2, arm_b=0.15, elbow_b=0.2)
        s = 2.7
        fy = 2380
        wet_character(c, 540, fy, s, YOU, p, 0, wet)
        hy = fy - 390 * s - 62 * s
        sweat(c, 540, hy - 30 * s, s, t, n=3)
        sweat(c, 540 - 70 * s * 0.9, hy + 10 * s, s * 0.8, t, n=1, seed=3)
        # steam curling up off your shoulders
        for j in range(8):
            v = ((t * 0.35 + j / 8) % 1.0)
            sx = 540 + (j - 3.5) * 70 + 30 * math.sin(v * 6 + j)
            sy = fy - 390 * s + 40 - v * 520
            rr = 50 + 70 * v
            g = cairo.RadialGradient(sx, sy, 0, sx, sy, rr)
            g.add_color_stop_rgba(0, 0.95, 0.97, 0.93, 0.13 * math.sin(math.pi * v)); g.add_color_stop_rgba(1, 0.95, 0.97, 0.93, 0)
            c.arc(sx, sy, rr, 0, 2 * math.pi); c.set_source(g); c.fill()
    cine.frame(ctx, t, bg, fg, blur=7, rim=RIM, dust=0.5)
    drips(ctx, t, xs=(300, 760), y0=0, y1=1300, a=0.7, seed=2)
    flash(ctx, u, 0.15, 0.1)

# ---------------------------------------------------------------- 3  trees as tall as a 15-story building
TOP3 = -2700

def sc_tall(ctx, t):
    st, d = L(3)
    lt = t - st
    cut = 0.5 * d
    if lt < cut:
        # tilt up a giant trunk from you at its base into the canopy
        k = ease(prog(lt, 0.15, cut))
        def bg(b, t):
            camera(b, 1.0, 540, lerp(1150, 500, k))
            jungle(b, t, pan=200, haze=1.2)
        def fg(c, t):
            camera(c, 1.0, 540, lerp(1250, -1650, k))
            jungle_trunk(c, 470, 1820, 360, top=TOP3, buttress=1.4, seed=21)
            shadow(c, 880, 1824, 90, 0.5)
            draw_character(c, 880, 1820, 0.45, YOU, pose(look=(-0.3, -1.0), brow=0.8, blink=blink_at(t, 3)), facing=-1)
            litter(c, 780, 1000, 1822, 14, seed=6, s=0.6)
            rng = np.random.default_rng(4)
            for j in range(46):                                  # its crown, closing over the top
                a = rng.uniform(0, 2 * math.pi); r = rng.uniform(0, 1)
                x = 470 + math.cos(a) * 700 * r; y = TOP3 + 80 + math.sin(a) * 320 * r
                rr = rng.uniform(150, 260)
                setc(c, _darken(JG_LEAF[j % 5], 0.8)); circle(c, x, y + 20, rr); c.fill()
                setc(c, JG_LEAF[(j + 1) % 5]); circle(c, x, y, rr * 0.9); c.fill()
                setc(c, '#6E9A50', 0.18); circle(c, x - rr * 0.3, y - rr * 0.3, rr * 0.4); c.fill()
        cine.frame(ctx, t, bg, fg, blur=4, rim=RIM, dust=0.5)
        return
    # to scale: a 45 m canopy giant, a 15-floor building, and you
    u = lt - cut
    gy = 1500
    kk = (gy - 290) / 4500
    a1 = ease(prog(u, 0.2, 0.7))
    def bg(b, t):
        camera(b, 1.0, 540, 960)
        jungle(b, t, pan=-300, layers=(0,), ceiling=False, haze=1.6, shafts=0.1, vines=False)
    def fg(c, t):
        camera(c, 1.0, 540, 960)
        jungle_ground(c, -100, W + 100, gy, 500, seed=3)
        emergent_tree(c, 300, gy, kk, t=t)
        tower(c, 830, gy, kk, a=a1)
        shadow(c, 590, gy + 2, 30, 0.6)
        you_cm(c, 590, gy, kk, pose(look=(-1, -1)), facing=0, look=YOU)
    cine.frame(ctx, t, bg, fg, blur=3, rim=RIM, dust=0.3)
    flash(ctx, u, 0.25, 0.1)
    top = gy - 4500 * kk
    a2 = prog(u, 0.5, 1.2)
    dim_line(ctx, 1035, gy, 1035, top, a2)
    label(ctx, '45 M', 900, top - 40, 84, '#FFD400', ease(a2))
    label(ctx, '15 FLOORS', 830, gy - 4500 * kk * 0.5, 54, '#BFD8FF', ease(prog(u, 0.9, 1.4)))
    ay = ease(prog(u, 1.3, 1.7))
    if ay > 0:
        setc(ctx, '#FF4D4D', ay); ctx.set_line_width(5); circle(ctx, 590, gy - 26, 40); ctx.stroke()
        label(ctx, 'YOU', 590, gy - 90, 46, '#FF6A6A', ay, stroke=10)

# ---------------------------------------------------------------- 4  2% of the sunlight reaches the ground
def sc_light(ctx, t):
    st, d = L(4)
    lt = t - st
    k1 = ease(prog(lt, 0.0, 1.0))
    k2 = ease(prog(lt, 1.1, 2.4))
    def bg(b, t):
        camera(b, 1.0, 540, 960)
        jungle(b, t, pan=500, shafts=0.0, night=0.35)
    def fg(c, t):
        camera(c, 1.0, 540, 960)
        shadow(c, 700, GROUND + 4, 80, 0.5)
        draw_character(c, 700, GROUND, 0.55, YOU, pose(look=(-0.2, -1.0), brow=0.7, blink=blink_at(t, 2)), facing=-1)
        litter(c, 620, 790, GROUND + 2, 12, seed=7, s=0.6)
    cine.frame(ctx, t, bg, fg, blur=5, rim=DUSK_RIM, dust=0.3)
    darken(ctx, 0.25)
    # sunlight infographic: 100% rays from the sky, the canopy band eats them, one thin ray gets through
    cy = 560
    glow(ctx, 540, -60, 420, '#FFE680', 0.6)
    for j in range(15):
        x = 80 + j * 66
        y1 = lerp(0, cy, k1)
        setc(ctx, '#FFE680', 0.75); ctx.set_line_width(10); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(x, 0); ctx.line_to(x + (y1) * 0.12, y1); ctx.stroke()
    setc(ctx, '#0E2414', 0.92); rrect(ctx, -20, cy - 40, W + 40, 120, 30); ctx.fill()
    for j in range(30):
        setc(ctx, JG_LEAF[j % 5]); circle(ctx, j * 40, cy - 40 + 20 * math.sin(j * 1.7), 50); ctx.fill()
    label(ctx, 'CANOPY', 540, cy + 40, 44, '#9FD08A', k1, stroke=8)
    if k2 > 0:
        x0 = 80 + 9 * 66 + cy * 0.12
        y1 = lerp(cy + 80, GROUND - 300, k2)
        glow(ctx, x0, y1, 60, '#FFE680', 0.5)
        setc(ctx, '#FFE680', 0.9); ctx.set_line_width(4)
        ctx.move_to(x0, cy + 80); ctx.line_to(x0 + (y1 - cy - 80) * 0.03, y1); ctx.stroke()
    label(ctx, '100%', 540, 300, 96, '#FFFFFF', k1, stroke=14)
    label(ctx, '2%', 400, 1120, 150, '#FFD400', ease(prog(lt, 2.0, 2.5)), stroke=18)

# ---------------------------------------------------------------- 5  at noon it feels like dusk
def watch(c, x, y, s, t):
    """your forearm rising into frame with a plain digital watch reading 12:00"""
    c.save(); c.translate(x, y); c.rotate(-0.35); c.scale(s, s)
    sk = hexc(YOU['skin'])
    setc(c, YOU['jacket']); rrect(c, -95, 120, 190, 900, 60); c.fill()                       # sleeve
    setc(c, YOU['jacket_dark']); rrect(c, -95, 120, 190, 40, 20); c.fill()
    g = cairo.LinearGradient(-80, 0, 80, 0)
    g.add_color_stop_rgba(0, min(1, sk[0] * 1.1), min(1, sk[1] * 1.1), min(1, sk[2] * 1.1), 1); g.add_color_stop_rgba(1, sk[0] * 0.75, sk[1] * 0.75, sk[2] * 0.75, 1)
    rrect(c, -78, -260, 156, 420, 70); c.set_source(g); c.fill()                              # forearm + hand
    setc(c, _darken(YOU['skin'], 0.8)); c.set_line_width(5)
    for j in range(3):
        c.move_to(-40 + j * 36, -250); c.line_to(-40 + j * 36, -200); c.stroke()             # knuckle lines
    setc(c, '#16181C'); rrect(c, -86, -40, 172, 90, 18); c.fill()                             # strap
    setc(c, '#24272E'); rrect(c, -74, -78, 148, 166, 26); c.fill()                            # case
    setc(c, '#0B1A10'); rrect(c, -60, -62, 120, 134, 16); c.fill()                            # screen
    glow(c, 0, 5, 120, '#7CFFB0', 0.25)
    c.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(52); ext = c.text_extents('12:00')
    setc(c, '#8DFFC0'); c.move_to(-ext.x_advance / 2, 22); c.show_text('12:00')
    c.set_font_size(22); ext = c.text_extents('PM'); c.move_to(-ext.x_advance / 2, 56); c.show_text('PM')
    c.restore()

def sc_noon(ctx, t):
    st, d = L(5)
    lt = t - st
    k = ease(prog(lt, 0, 0.8))
    def bg(b, t):
        camera(b, 1.3, 560, 1050)
        jungle(b, t, pan=-400, night=lerp(0.3, 0.6, ease(prog(lt, 0.6, d))), shafts=0.05)
    def fg(c, t):
        camera(c, 1.0, 540, 960)
        watch(c, 560, lerp(2300, 1250, k), 1.6, t)
    cine.frame(ctx, t, bg, fg, blur=8, rim=DUSK_RIM, dust=0.25, vig=1.0)
    label(ctx, 'NOON', 540, 330, 120, '#FFFFFF', ease(prog(lt, 0.5, 0.9)), stroke=16)

# ---------------------------------------------------------------- 6  walk in one direction until I find a road
def sc_walk(ctx, t):
    st, d = L(6)
    lt = t - st
    k = prog(lt, 0, d)
    ph = lt * 7.5
    pan = lt * 150
    def bg(b, t):
        camera(b, 1.0, 540, 960)
        jungle(b, t, pan=pan, night=0.15)
    def fg(c, t):
        camera(c, 1.0, 540, 960)
        p = walk_pose(ph); p.update(look=(1.0, -0.05), brow=-0.2, blink=blink_at(t, 4))
        shadow(c, 470, GROUND + 4, 110, 0.5)
        draw_character(c, 470, GROUND, 0.72, YOU, p, facing=1)
        rng = np.random.default_rng(9)
        for j in range(30):                                      # litter sliding past under your feet at walking speed
            lx = (rng.uniform(0, 1600) - pan * 1.05) % 1600 - 260
            setc(c, rng.choice(['#5A4A2A', '#6E5A30', '#4A3E24']), 0.9)
            ellipse(c, lx, GROUND + rng.uniform(-4, 26), 22, 7); c.fill()
    cine.frame(ctx, t, bg, fg, blur=3, rim=RIM, dust=0.5)
    # thought bubble: a road
    a = ease(prog(lt, 0.9, 1.4))
    if a > 0:
        bx, by = 720, 640
        for (dx, dy, r) in ((-210, 330, 16), (-170, 270, 26)):
            setc(ctx, '#FFFFFF', 0.92 * a); circle(ctx, bx + dx, by + dy, r); ctx.fill()
        setc(ctx, '#FFFFFF', 0.92 * a); rrect(ctx, bx - 230, by - 170, 460, 340, 150); ctx.fill()
        ctx.save(); rrect(ctx, bx - 210, by - 150, 420, 300, 130); ctx.clip()
        setc(ctx, '#9FD3FF', a); ctx.rectangle(bx - 230, by - 170, 460, 180); ctx.fill()
        setc(ctx, '#7CB060', a); ctx.rectangle(bx - 230, by + 10, 460, 170); ctx.fill()
        setc(ctx, '#4A4A50', a); poly(ctx, [(bx - 12, by + 10), (bx + 12, by + 10), (bx + 150, by + 170), (bx - 150, by + 170)]); ctx.fill()
        setc(ctx, '#FFD400', a)
        for j in range(4):
            v0, v1 = j / 4, j / 4 + 0.12
            ctx.move_to(bx - 1 - 5 * v0, by + 10 + 160 * v0); ctx.line_to(bx + 1 + 5 * v0, by + 10 + 160 * v0)
            ctx.line_to(bx + 1 + 5 * v1, by + 10 + 160 * v1); ctx.line_to(bx - 1 - 5 * v1, by + 10 + 160 * v1); ctx.fill()
        ctx.restore()
    # a dotted arrow pointing straight ahead
    a2 = ease(prog(lt, 2.0, 2.6))
    if a2 > 0:
        for j in range(6):
            setc(ctx, '#FFFFFF', 0.8 * a2); circle(ctx, 640 + j * 60, 1300, 9); ctx.fill()
        setc(ctx, '#FFFFFF', 0.8 * a2); poly(ctx, [(1000, 1270), (1050, 1300), (1000, 1330)]); ctx.fill()

# ---------------------------------------------------------------- 7  but you'd be wrong (rise above the canopy)
def sc_wrong(ctx, t):
    st, d = L(7)
    lt = t - st
    k = ease(prog(lt, 0, d))
    def bg(b, t):
        camera(b, lerp(2.6, 1.0, k), 540, lerp(1700, 1100, k))
        canopy_aerial(b, t, pan=0, river=False)
    cine.frame(ctx, t, bg, None, blur=int(round(lerp(6, 1, k))) or 1, dust=0.0, vig=0.6)
    flash(ctx, lt, 0.6, 0.18)

# ---------------------------------------------------------------- 8  twice the size of India
def sc_india(ctx, t):
    st, d = L(8)
    lt = t - st
    def bg(b, t):
        camera(b, 1.0, 540, 1100)
        canopy_aerial(b, t, pan=lt * 40)
    cine.frame(ctx, t, bg, None, blur=5, dust=0.0, vig=0.8)
    darken(ctx, 0.35)
    S_ = 620
    x0, y0 = 540 - S_ / 2, 560
    hI = S_ * 3.287 / 6.7                      # India's area as a strip of the Amazon square (6.7 vs 3.29 million km2)
    a0 = ease(prog(lt, 0.0, 0.4))
    group(ctx, a0, lambda: amazon_block(ctx, x0, y0, S_, t))
    for j, t0 in enumerate((0.9, 1.5)):
        e = ease(prog(lt, t0, t0 + 0.45))
        if e > 0:
            yy = y0 + j * hI
            xx = lerp(-700 if j == 0 else W + 100, x0, e)
            setc(ctx, '#FF9F2E', 0.55 * e); rrect(ctx, xx, yy + 3, S_, hI - 6, 14); ctx.fill()
            setc(ctx, '#FFC46A', e); ctx.set_line_width(5); rrect(ctx, xx, yy + 3, S_, hI - 6, 14); ctx.stroke()
            label(ctx, 'INDIA', xx + S_ / 2, yy + hI / 2 + 28, 84, '#FFFFFF', e, stroke=12)
    label(ctx, 'AMAZON', 540, y0 - 40, 96, '#7CF08A', a0, stroke=14)
    label(ctx, 'x2', 540, y0 + S_ + 150, 140, '#FFD400', ease(prog(lt, 2.1, 2.5)), stroke=18)

def amazon_block(ctx, x, y, s, t):
    ctx.save(); rrect(ctx, x, y, s, s, 18); ctx.clip()
    setc(ctx, '#1E4A24'); ctx.rectangle(x, y, s, s); ctx.fill()
    rng = np.random.default_rng(5)
    for _ in range(160):
        cx, cy = rng.uniform(x, x + s), rng.uniform(y, y + s); r = rng.uniform(18, 40)
        setc(ctx, JG_LEAF[int(rng.integers(2, 5))]); circle(ctx, cx, cy, r); ctx.fill()
        setc(ctx, '#7FB05A', 0.25); circle(ctx, cx - r * 0.3, cy - r * 0.3, r * 0.4); ctx.fill()
    ctx.restore()
    setc(ctx, '#7CF08A'); ctx.set_line_width(6); rrect(ctx, x, y, s, s, 18); ctx.stroke()

# ---------------------------------------------------------------- 9  every direction looks exactly the same
QUAD = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)

def sc_same(ctx, t):
    st, d = L(9)
    lt = t - st
    q = cairo.Context(QUAD)
    q.save(); q.set_source_rgb(0, 0, 0); q.paint()
    camera(q, 1.25, 540, 1200)
    jungle(q, t, pan=0, night=0.2)
    q.restore()
    setc(ctx, '#05080A'); ctx.paint()
    pad = 14
    qw, qh = (W - pad * 3) / 2, (H - pad * 3) / 2
    for j, (lab, qx, qy) in enumerate((('N', 0, 0), ('E', 1, 0), ('S', 0, 1), ('W', 1, 1))):
        e = ease(prog(lt, 0.15 + j * 0.3, 0.5 + j * 0.3))
        if e <= 0:
            continue
        x = pad + qx * (qw + pad); y = pad + qy * (qh + pad)
        ctx.save(); rrect(ctx, x, y, qw, qh, 22); ctx.clip()
        ctx.translate(x + qw / 2, y + qh / 2); sc = qh / H * lerp(1.15, 1.0, e); ctx.scale(sc, sc); ctx.translate(-W / 2, -H / 2)
        ctx.set_source_surface(QUAD, 0, 0); ctx.paint_with_alpha(e)
        ctx.restore()
        label(ctx, lab, x + 70, y + 110, 90, '#FFFFFF', e, stroke=14)
    # you, in the middle, turning to look
    a = ease(prog(lt, 1.3, 1.6))
    if a > 0:
        setc(ctx, '#05080A', a); circle(ctx, W / 2, H / 2, 190); ctx.fill()
        ctx.save(); circle(ctx, W / 2, H / 2, 178); ctx.clip()
        jungle(ctx, t, pan=300, night=0.45, shafts=0)
        lk = math.sin(lt * 2.4)
        draw_character(ctx, W / 2, H / 2 + 330, 1.0, YOU, pose(look=(lk, 0.0), brow=0.9, blink=blink_at(t, 6)), facing=0)
        ctx.restore()
        setc(ctx, '#FFFFFF', a); ctx.set_line_width(6); circle(ctx, W / 2, H / 2, 182); ctx.stroke()

# ---------------------------------------------------------------- 10  one in ten known species lives here
def branch(c, x0, y0, x1, y1, w=26):
    g = cairo.LinearGradient(0, min(y0, y1) - w, 0, max(y0, y1) + w)
    g.add_color_stop_rgba(0, *hexc(JG_BARK_L)); g.add_color_stop_rgba(1, *hexc(JG_BARK_D))
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_width(w)
    c.move_to(x0, y0); c.curve_to(lerp(x0, x1, 0.4), y0 + 20, lerp(x0, x1, 0.6), y1 - 20, x1, y1); c.set_source(g); c.stroke()

def pop(lt, t0):
    """0 -> 1 with a small overshoot"""
    u = clamp((lt - t0) / 0.3)
    return 0 if u <= 0 else 1 + 0.25 * math.sin(math.pi * u) * (1 - u) + 0 * u

def sc_species(ctx, t):
    st, d = L(10)
    lt = t - st
    k = ease(prog(lt, 0, d))
    def bg(b, t):
        camera(b, lerp(1.05, 1.12, k), 540, 1050)
        jungle(b, t, pan=-250, night=0.3)
    def fg(c, t):
        camera(c, lerp(1.0, 1.04, k), 540, 960)
        def put(t0, fn):
            p = pop(lt, t0)
            if p > 0:
                fn(p)
        put(0.2, lambda p: tree_snake(c, 330, 600, 1.0 * p, t))
        branch(c, -50, 640, 700, 600)                            # over the snake's loops, so it hangs around the branch
        branch(c, 1130, 1000, 640, 1060, 30)
        put(0.6, lambda p: toucan(c, 860, 1046, 1.2 * p, facing=-1, t=t))
        put(1.0, lambda p: poison_frog(c, 300, 1330, 1.4 * p))
        put(1.4, lambda p: monkey(c, 950, 300, 1.2 * p, t))
        put(1.8, lambda p: morpho(c, 620 + 80 * math.sin(t * 1.3), 1180 + 50 * math.sin(t * 2.1), 1.1 * p, t))
        branch(c, 120, 1350, 560, 1330, 34)
        understory(c, 60, 1990, 1.0, t, seed=17)
    cine.frame(ctx, t, bg, fg, blur=4, rim=RIM, dust=0.4)
    eyes_pair(ctx, 760, 1480, 9, a=ease(prog(lt, 2.2, 2.5)), blink=blink_at(t, 3), slit=True)
    label(ctx, '1 IN 10', 540, 380, 130, '#FFD400', ease(prog(lt, 0.4, 0.8)), stroke=18)
    label(ctx, 'KNOWN SPECIES', 540, 470, 60, '#FFFFFF', ease(prog(lt, 0.6, 1.0)), stroke=10)

# ---------------------------------------------------------------- 11  you're surrounded
EYES = [(float(x), float(y), float(r), int(sd)) for (x, y, r, sd) in
        zip(np.random.default_rng(23).uniform(60, 1020, 26), np.random.default_rng(24).uniform(600, 1560, 26),
            np.random.default_rng(25).uniform(5, 11, 26), range(26))]

def sc_surround(ctx, t):
    st, d = L(11)
    lt = t - st
    k = ease(prog(lt, 0, d))
    z = lerp(1.25, 1.0, k)
    def bg(b, t):
        camera(b, z, 540, 1100)
        jungle(b, t, pan=100, night=0.85, shafts=0)
    def fg(c, t):
        camera(c, z, 540, 1100)
        shadow(c, 540, GROUND + 4, 120, 0.6)
        draw_character(c, 540, GROUND, 0.75, dict(YOU, jacket='#5A2228', jacket_dark='#45191E', skin='#7A6A62'),
                       pose(look=(math.sin(lt * 5), -0.1), brow=1.0, blink=0.0, mouth=0.15, arm_f=0.5, elbow_f=0.9, arm_b=0.5, elbow_b=0.9), facing=0)
        litter(c, 420, 660, GROUND + 2, 14, seed=8, s=0.7, night=0.8)
    cine.frame(ctx, t, bg, fg, blur=4, rim=('#7FA0C0', 0.25, -5, -4), dust=0.15, vig=1.1)
    for (x, y, r, sd) in EYES:
        if abs(x - 540) < 150 and y > 950:
            continue                                         # keep clear of you
        a = ease(prog(lt, 0.05 * (sd % 13), 0.05 * (sd % 13) + 0.25))
        col = ('#FFC84A', '#D6FF6A', '#FF8A3A')[sd % 3]
        eyes_pair(ctx, x, y, r, col=col, a=a, blink=blink_at(t, sd, 2.3), slit=sd % 2 == 0)

# ---------------------------------------------------------------- 12  you find a river. water, finally.
def river_scene(b, t, pan=0.0, night=0.0, wy=1180):
    """the far bank's forest, then a wide brown river reflecting it"""
    jungle(b, t, pan=pan, night=night, layers=(0, 1), dy=-260, haze=1.1, shafts=0.08, ground=False)
    g = cairo.LinearGradient(0, wy, 0, H + 300)
    g.add_color_stop_rgba(0, *_jmix('#8C8460', night)); g.add_color_stop_rgba(0.4, *_jmix('#6A5634', night)); g.add_color_stop_rgba(1, *_jmix('#3A2C18', night))
    b.rectangle(-2000, wy, W + 4000, 1400); b.set_source(g); b.fill()
    setc(b, _jmix('#1E2A16', night), 0.8); b.rectangle(-2000, wy - 6, W + 4000, 14); b.fill()      # far bank edge
    for k in range(40):                                          # flowing glints
        gx = ((k * 211 + t * (30 + k % 5 * 8)) % 1700) - 300
        gy = wy + 30 + (k * 53) % 700
        setc(b, '#E8E0C0', 0.18 + 0.1 * (k % 3)); b.rectangle(gx, gy, 40 + (gy - wy) * 0.15, 3); b.fill()
    for k in range(-3, 5):                                       # reflected trunks, soft and wobbling
        rx = W / 2 + k * 240 - (pan * 0.45) % 240
        g = cairo.LinearGradient(0, wy, 0, wy + 380)
        g.add_color_stop_rgba(0, 0.12, 0.1, 0.06, 0.35); g.add_color_stop_rgba(1, 0.12, 0.1, 0.06, 0)
        b.move_to(rx, wy)
        for j in range(12):
            b.line_to(rx + 8 * math.sin(t * 2.2 + j * 0.9 + k), wy + j * 32)
        b.line_to(rx + 40, wy + 380)
        for j in range(11, -1, -1):
            b.line_to(rx + 40 + 8 * math.sin(t * 2.2 + j * 0.9 + k + 0.5), wy + j * 32)
        b.close_path(); b.set_source(g); b.fill()

def sc_river(ctx, t):
    st, d = L(12)
    lt = t - st
    cut = 0.5 * d
    if lt < cut:
        k = ease(prog(lt, 0, cut))
        def bg(b, t):
            camera(b, 1.0, 540, 960)
            river_scene(b, t, pan=-100 - 60 * k)
        def fg(c, t):
            camera(c, 1.0, 540, 960)
            # the muddy near bank you stand on, sloping into the water
            g = cairo.LinearGradient(0, 1540, 0, 1920)
            g.add_color_stop_rgba(0, *hexc('#6A5636')); g.add_color_stop_rgba(1, *hexc('#3A2E1C'))
            c.move_to(-50, 1560); c.curve_to(250, 1560, 520, 1600, 760, 1720); c.curve_to(860, 1780, 960, 1900, 1000, 2000)
            c.line_to(-50, 2000); c.close_path(); c.set_source(g); c.fill()
            setc(c, '#7A6A48', 0.5); c.set_line_width(5)
            c.move_to(470, 1590); c.curve_to(600, 1625, 700, 1680, 760, 1720); c.stroke()             # wet edge
            fx = lerp(220, 390, k)
            p = walk_pose(lt * 7) if k < 0.98 else pose()
            p.update(look=(1.0, 0.2), brow=-0.5, mouth=0.15 * k, blink=blink_at(t, 2))
            shadow(c, fx, 1572, 100, 0.5)
            draw_character(c, fx, 1568, 0.62, YOU, p, facing=1)
            for gx in range(-20, 500, 34):                       # grass tufts along the top of the bank
                setc(c, '#3E5A2A'); c.set_line_width(4)
                for j in range(3):
                    c.move_to(gx + j * 6, 1562 + gx * 0.02); c.line_to(gx + j * 6 + (j - 1) * 10, 1530 + gx * 0.02 - (j % 2) * 10); c.stroke()
            understory(c, -300, 1680, 0.8, t, seed=19, n=5)
        cine.frame(ctx, t, bg, fg, blur=3, rim=RIM, dust=0.4)
        mist(ctx, t, 0.08, y0=1100)
        return
    # "water, finally": your cupped hands dip into the river
    u = lt - cut
    k = ease(prog(u, 0, 0.9))
    def bg(b, t):
        camera(b, 1.6, 540, 1250)
        river_scene(b, t, pan=-200)
    cine.frame(ctx, t, bg, None, blur=6, dust=0.2)
    hy = lerp(1900, 1300, k)
    hands(ctx, 540, hy, 1.15, t)
    dip = ease(prog(u, 0.8, 1.3))
    if dip > 0:                                                  # fingertips under the brown water
        setc(ctx, '#6A5634', 0.55 * dip); ellipse(ctx, 540, hy - 320, 300, 70 * dip + 10); ctx.fill()
    for j in range(3):                                           # ripples where they touch
        r = ((u - 0.85 - j * 0.25) * 260)
        if r > 0:
            ctx.save(); ctx.translate(540, hy - 320); ctx.scale(1, 0.3)
            setc(ctx, '#F0E8C8', max(0, 0.6 - r / 600)); ctx.set_line_width(8); circle(ctx, 0, 0, 240 + r); ctx.stroke(); ctx.restore()

def hand(c, x, y, s, ang, side):
    """one open, cupped hand, palm up, wrist at (x, y); fingers point along -y rotated by ang.
    side -1 = left hand (thumb on the left), +1 = right hand. The forearm in its red sleeve runs back out of frame."""
    sk = hexc(YOU['skin'])
    palm = (min(1, sk[0] * 1.12), min(1, sk[1] * 1.12), min(1, sk[2] * 1.1), 1)
    edge = (sk[0] * 0.78, sk[1] * 0.78, sk[2] * 0.78, 1)
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    g = cairo.LinearGradient(-60, 0, 60, 0)
    g.add_color_stop_rgba(0, *(edge if side > 0 else palm)); g.add_color_stop_rgba(1, *(palm if side > 0 else edge))
    rrect(c, -56, -20, 112, 300, 50); c.set_source(g); c.fill()                                 # forearm
    setc(c, YOU['jacket']); rrect(c, -72, 230, 144, 900, 50); c.fill()                         # sleeve
    setc(c, YOU['jacket_dark']); rrect(c, -72, 230, 144, 34, 16); c.fill()
    # fingers (index .. pinky across, pinky on the inner side), slightly curled = shorter, rounded tips
    for j, (fx, L, w) in enumerate(((-side * -40, 112, 30), (-side * -13, 122, 30), (-side * 14, 114, 29), (-side * 40, 92, 26))):
        setc(c, edge); rrect(c, fx - w / 2 - 2, -130 - L - 2, w + 4, L + 30, w / 2 + 2); c.fill()
        setc(c, palm); rrect(c, fx - w / 2, -130 - L, w, L + 26, w / 2); c.fill()
        setc(c, edge, 0.6); c.set_line_width(3)
        for cr in (0.35, 0.68):
            c.move_to(fx - w * 0.3, -130 - L * cr); c.line_to(fx + w * 0.3, -130 - L * cr); c.stroke()
    # palm, hollowed into a cup
    setc(c, edge); ellipse(c, 0, -60, 70, 92); c.fill()
    setc(c, palm); ellipse(c, 0, -62, 66, 88); c.fill()
    gg = cairo.RadialGradient(-side * 8, -70, 5, 0, -66, 62)
    gg.add_color_stop_rgba(0, sk[0] * 0.7, sk[1] * 0.62, sk[2] * 0.6, 0.6); gg.add_color_stop_rgba(1, sk[0], sk[1], sk[2], 0)
    ellipse(c, 0, -66, 62, 78); c.set_source(gg); c.fill()
    setc(c, edge, 0.7); c.set_line_width(3)                                                     # palm creases
    c.move_to(-50, -96); c.curve_to(-20, -80, 20, -86, 52, -104); c.stroke()
    c.move_to(-side * 50, -40); c.curve_to(-side * 20, -60, -side * 6, -90, side * 10, -120); c.stroke()
    # thumb on the outer side, angled out
    c.save(); c.translate(side * 56, -40); c.rotate(side * 0.55)
    setc(c, edge); rrect(c, -18, -112, 36, 120, 18); c.fill()
    setc(c, palm); rrect(c, -16, -110, 32, 116, 16); c.fill()
    c.restore()
    c.restore()

def hands(c, x, y, s, t, from_top=False, spread=1.0):
    """both cupped hands side by side, pinkies together. From the bottom of frame (POV) or reaching down from the top."""
    if from_top:
        hand(c, x - 70 * s * spread, y, s, math.pi - 0.35, 1)
        hand(c, x + 70 * s * spread, y, s, math.pi + 0.35, -1)
    else:
        hand(c, x - 75 * s * spread, y, s, 0.22, -1)
        hand(c, x + 75 * s * spread, y, s, -0.22, 1)

# ---------------------------------------------------------------- 13  an eel that fires 860 volts
ZAP = 0.52           # fraction of line 13 when the eel discharges

def sc_eel(ctx, t):
    st, d = L(13)
    lt = t - st
    tz = ZAP * d
    wl = 620                                                 # water line
    def bg(b, t):
        camera(b, 1.0, 540, 960)
        # above: the bank and forest, seen at water level
        b.save(); b.rectangle(0, 0, W, wl); b.clip()
        b.save(); b.translate(0, -560); river_scene(b, t, pan=-200); b.restore()
        b.restore()
    zap = lt >= tz
    sh = 16 * max(0, 1 - (lt - tz) / 0.5) if zap else 0
    def fg(c, t):
        camera(c, 1.0, 540, 960, *shake_offset(t, sh))
        # under the surface: murky brown-green water with drifting particles
        g = cairo.LinearGradient(0, wl, 0, H)
        g.add_color_stop_rgba(0, *hexc('#5E5A34')); g.add_color_stop_rgba(0.5, *hexc('#2E2E1A')); g.add_color_stop_rgba(1, *hexc('#11140C'))
        c.rectangle(-100, wl, W + 200, H); c.set_source(g); c.fill()
        for j in range(5):                                   # light from the surface fading down
            x = 120 + j * 220 + 20 * math.sin(t + j)
            gg = cairo.LinearGradient(0, wl, 0, wl + 700)
            gg.add_color_stop_rgba(0, 0.9, 0.9, 0.6, 0.12); gg.add_color_stop_rgba(1, 0.9, 0.9, 0.6, 0)
            poly(c, [(x - 30, wl), (x + 30, wl), (x + 140, wl + 700), (x + 40, wl + 700)]); c.set_source(gg); c.fill()
        rng = np.random.default_rng(13)
        for j in range(90):
            px = (rng.uniform(0, W) + t * rng.uniform(-10, 10)) % W
            py = wl + 20 + (rng.uniform(0, H - wl) + t * 6) % (H - wl - 20)
            setc(c, '#C8C090', 0.25); circle(c, px, py, rng.uniform(1.5, 4)); c.fill()
        # sunken roots and the muddy bottom
        setc(c, '#1A1A10'); c.move_to(-100, 1650); c.curve_to(300, 1600, 700, 1700, W + 100, 1630); c.line_to(W + 100, H + 100); c.line_to(-100, H + 100); c.close_path(); c.fill()
        for (rx, ry, ang) in ((140, 1620, -0.4), (900, 1640, 0.5)):
            setc(c, '#2A2414'); c.set_line_width(22); c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.move_to(rx, ry); c.curve_to(rx + 80 * math.sin(ang), ry - 200, rx + 200 * ang, ry - 380, rx + 260 * ang, ry - 480); c.stroke()
        # the eel glides in from the right under your hands
        hx = lerp(1600, 700, ease(prog(lt, 0.1, tz)))
        hy = lerp(1300, 930, ease(prog(lt, 0.1, tz)))
        sp = 0.0
        if zap:
            sp = max(0.0, 1 - (lt - tz) / 1.6) * (0.6 + 0.4 * math.sin(lt * 50))
        electric_eel(c, hx, hy, 4.2, t=t, facing=-1, spark=sp, col='#4A4636', length=250)
        # surface + your hands dipping in from above
        setc(c, '#E8E4C8', 0.55); c.rectangle(-100, wl - 3, W + 200, 6); c.fill()
        hy0 = wl - 170
        c.save(); c.rectangle(-100, -100, W + 200, wl + 100); c.clip()
        hands(c, 540, hy0, 0.8, t, from_top=True)
        c.restore()
        c.save(); c.rectangle(-100, wl, W + 200, H); c.clip()        # the part of the hands under water: murky, refracted
        c.translate(0, 18)
        c.push_group(); hands(c, 540, hy0, 0.8, t, from_top=True); c.pop_group_to_source(); c.paint_with_alpha(0.4)
        c.restore()
    cine.frame(ctx, t, bg, fg, blur=4, rim=None, dust=0.0, vig=0.9)
    if zap:
        flash(ctx, lt - tz, 0.8, 0.16, '#BFEFFF')
        a = ease(prog(lt, tz + 0.05, tz + 0.3))
        pp = 1 + 0.25 * (1 - ease(prog(lt, tz, tz + 0.25)))
        ctx.save(); ctx.translate(540, 1500); ctx.scale(pp, pp)
        label(ctx, '860 VOLTS', 0, 0, 140, '#7FDFFF', a, stroke=18)
        ctx.restore()

# ---------------------------------------------------------------- 14  would you make it out?
def sc_ask(ctx, t):
    st, d = L(14)
    lt = t - st
    k = ease(prog(lt, 0, d))
    def bg(b, t):
        camera(b, 1.3, 540, 1050)
        jungle(b, t, pan=-180, night=0.6, shafts=0.05)
    def fg(c, t):
        camera(c, 1.0 + 0.05 * k, 540, 960)
        p = pose(look=(0.0, -0.05), brow=0.7, blink=blink_at(t, 5), mouth=0.05)
        wet_character(c, 540, 2330, 3.0, YOU, p, 0, 0.8)
    cine.frame(ctx, t, bg, fg, blur=8, rim=DUSK_RIM, dust=0.3, vig=1.0)
    for (x, y, sd) in ((150, 640, 1), (930, 760, 2), (860, 420, 3)):
        eyes_pair(ctx, x, y, 7, a=ease(prog(lt, 0.4 + sd * 0.4, 0.7 + sd * 0.4)), blink=blink_at(t, sd, 2.7), col='#FFC84A')

def sc_end(ctx, t):
    setc(ctx, '#000000'); ctx.paint()
    a = ease(prog(t, END + 0.3, END + 0.9))
    label(ctx, 'FOLLOW FOR MORE', 540, 900, 104, '#FFFFFF', a, stroke=0)
    label(ctx, 'EVERYSTORY', 540, 1000, 60, '#E63946', a, stroke=0)

TIMELINE = [
    (0, S[1], sc_hook, CAPLOW),
    (S[1], S[2], sc_wake, CAP),
    (S[2], S[3], sc_soaked, CAPLOW),
    (S[3], S[4], sc_tall, 1700),
    (S[4], S[5], sc_light, CAPLOW),
    (S[5], S[6], sc_noon, CAP),
    (S[6], S[7], sc_walk, CAPLOW),
    (S[7], S[8], sc_wrong, CAP),
    (S[8], S[9], sc_india, 1560),
    (S[9], S[10], sc_same, 1720),
    (S[10], S[11], sc_species, CAP),
    (S[11], S[12], sc_surround, CAPLOW),
    (S[12], S[13], sc_river, 1760),
    (S[13], S[14], sc_eel, 1760),
    (S[14], END + 0.0001, sc_ask, CAP),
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
    def cicadas(t0, d, g=0.05, f=5200):
        t = tr.t(d)
        n = rng.standard_normal(len(t))
        car = np.sin(2 * np.pi * f * t) * (0.5 + 0.5 * np.sin(2 * np.pi * 31 * t))
        env = (0.6 + 0.4 * np.sin(2 * np.pi * 0.21 * t)) * np.minimum(1, t / 1.0) * np.minimum(1, (d - t) / 1.0)
        tr.add(t0, (car * 0.6 + (n - tr.lowpass(n, 3)) * 0.35) * env, g)
    def bird(t0, g=0.06, f0=2200, n=3):
        for j in range(n):
            t = tr.t(0.14)
            f = f0 + 1100 * np.sin(np.pi * t / 0.14)
            tr.add(t0 + j * 0.18, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.14), g)
    def whoop(t0, g=0.08):                                   # a distant low call, like a howler monkey
        t = tr.t(1.4)
        f = 180 + 60 * np.sin(np.pi * t / 1.4)
        ph = 2 * np.pi * np.cumsum(f) / SR
        tr.add(t0, np.tanh(np.sin(ph) * 3) * tr.lowpass(np.abs(rng.standard_normal(len(t))), 30) * np.sin(np.pi * t / 1.4) ** 2 * 2, g)
    def drip(t0, g=0.12):
        t = tr.t(0.12)
        f = 1400 - 6000 * t
        tr.add(t0, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 40), g)
    def frog(t0, g=0.08):
        for j in range(4):
            t = tr.t(0.07)
            tr.add(t0 + j * 0.11, np.sign(np.sin(2 * np.pi * 420 * t)) * np.exp(-t * 30) * 0.5, g)
    def water(t0, d, g=0.12):
        t = tr.t(d)
        n = tr.lowpass(rng.standard_normal(len(t)), 6) * 2
        env = (0.7 + 0.3 * np.sin(2 * np.pi * 0.5 * t)) * np.minimum(1, t / 0.6) * np.minimum(1, (d - t) / 0.6)
        tr.add(t0, n * env, g)
    def splash(t0, g=0.4):
        t = tr.t(0.6)
        n = rng.standard_normal(len(t)) - tr.lowpass(rng.standard_normal(len(t)), 4)
        tr.add(t0, n * np.exp(-t * 6), g)
    def whoosh(t0, d, g=0.4):
        t = tr.t(d)
        n = tr.lowpass(rng.standard_normal(len(t)), 12) * 3
        tr.add(t0, n * np.sin(np.pi * t / d) ** 2, g)
    def zap(t0, d=1.4, g=0.8):
        t = tr.t(d)
        buzz = np.sign(np.sin(2 * np.pi * 120 * t)) * 0.5 + rng.standard_normal(len(t)) * (rng.random(len(t)) < 0.3)
        tr.add(t0, buzz * np.exp(-t * 2.2) * (0.6 + 0.4 * np.sin(2 * np.pi * 37 * t)), g)
        tr.add(t0, np.sin(2 * np.pi * 60 * t) * np.exp(-t * 5), g)
    def pop_s(t0, g=0.15):
        t = tr.t(0.12)
        tr.add(t0, np.sin(2 * np.pi * (500 + 2000 * t) * t) * np.exp(-t * 30), g)
    tr.drone(0, END, 0.06)
    cicadas(0, S[11], 0.035)
    cicadas(S[14], END - S[14], 0.03, 4600)
    for b in (0.7, 2.6, 5.5, 9.0, 13.2, 20.5, 23.8, 31.0, 34.2):
        bird(b, 0.05, 2000 + (b * 300) % 1400)
    whoop(S[3] + 0.5, 0.06); whoop(S[10] + 1.6, 0.07)
    for k in np.arange(0.4, S[7], 0.83):
        drip(k + 0.2 * math.sin(k * 3), 0.07)
    frog(S[10] + 1.0, 0.1); frog(S[10] + 2.5, 0.07)
    for k, tt in enumerate((0.2, 0.6, 1.0, 1.4, 1.8)):
        pop_s(S[10] + tt, 0.12)
    whoosh(S[1], 0.8, 0.15)
    tr.stinger(S[3] + 0.5 * L(3)[1], 0.35)
    tr.stinger(S[4] + 2.0, 0.35)
    tr.steps(S[6], L(6)[1], 0.42, 0.12)
    whoosh(S[7] - 0.1, 1.4, 0.6)
    tr.stinger(S[7], 0.9)
    whoosh(S[8] + 0.9, 0.5, 0.25); whoosh(S[8] + 1.5, 0.5, 0.25)
    tr.stinger(S[8] + 2.1, 0.3)
    for j in range(4):
        whoosh(S[9] + 0.15 + j * 0.3, 0.3, 0.15)
    tr.heartbeat(S[11] - 0.4, L(11)[1] + 0.6, bpm=120, gain=0.5)
    tr.stinger(S[11], 0.7)
    water(S[12], END - S[12], 0.12)
    tr.steps(S[12], 0.5 * L(12)[1], 0.36, 0.1)
    splash(S[12] + 0.5 * L(12)[1] + 0.6, 0.35)
    tr.heartbeat(S[13], ZAP * L(13)[1], bpm=100, gain=0.35)
    zap(S[13] + ZAP * L(13)[1], 1.6, 0.9)
    tr.stinger(S[13] + ZAP * L(13)[1], 1.0)
    tr.heartbeat(S[14], END - S[14], bpm=80, gain=0.3)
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
