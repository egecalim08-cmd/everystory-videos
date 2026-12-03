"""Sets, creatures and props for standalone "Karanlık Bilgiler" (creepy facts) videos (cinematic 2.5D).

Everything that has a real size is drawn in centimetres and placed with a px-per-cm scale `k`, so size
comparisons on screen are true: trex (12.3 m long, hips ~4 m), bus (12 m), hoop (rim 3.05 m), elephant
(shoulder ~3.2 m), you_cm (a 1.75 m person drawn with engine.draw_character).

Sets:   forest (Hell Creek: hazy hot floodplain forest, flowering trees, swamp water; day or night), canopy_up
        (lying on your back looking up into the trees), fern (sharp foreground fronds), puddle (ripples).
Beasts: trex (side view, walk cycle with planted feet, jaw, head pitch, tail sway), trex_eye (huge close-up eye),
        raptor (small feathered hunter silhouette), ankylo (armoured, club tail), elephant.
Props:  bus (ghost outline), hoop, trex_tooth, label/dim_line (infographic text and measure lines).
"""
import math
import numpy as np
import cairo
from engine import *
from engine import _darken

# ---------------------------------------------------------------- palette
SKY_TOP, SKY_LOW = '#B9BE86', '#EADCA2'
FOG = '#D8D3A0'
LEAF = ('#2E4A2A', '#3A5A30', '#476B35', '#355226', '#52773A')
BARK, BARK_D = '#4A3B2C', '#2E251C'
REX, REX_D, REX_B = '#4E5B38', '#2A3420', '#A39570'
HEAD_S = 1.15
NIGHT = '#5674B0'

def _col(c):
    return hexc(c) if isinstance(c, str) else c

def _mixc(c1, c2, f):
    a, b = _col(c1), _col(c2)
    return (lerp(a[0], b[0], f), lerp(a[1], b[1], f), lerp(a[2], b[2], f), 1.0)

def label(ctx, text, x, y, size=70, col='#FFFFFF', a=1.0, stroke=12, center=True, weight=cairo.FONT_WEIGHT_BOLD):
    """infographic text: Poppins bold with a black outline"""
    if a <= 0.01:
        return
    ctx.save()
    ctx.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, weight)
    ctx.set_font_size(size)
    ext = ctx.text_extents(text)
    x0 = x - ext.x_advance / 2 if center else x
    ctx.move_to(x0, y); ctx.text_path(text)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_line_width(stroke); setc(ctx, '#000000', 0.85 * a); ctx.stroke_preserve()
    setc(ctx, col, a); ctx.fill()
    ctx.restore()

def dim_line(ctx, x0, y0, x1, y1, k=1.0, col='#FFD400', w=8, tick=26, a=1.0):
    """a measuring line that draws itself from both ends to the middle (k 0..1), with end ticks"""
    if k <= 0 or a <= 0:
        return
    k = ease(k)
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    ax, ay = lerp(mx, x0, k), lerp(my, y0, k)
    bx, by = lerp(mx, x1, k), lerp(my, y1, k)
    L = math.hypot(x1 - x0, y1 - y0) or 1
    nx, ny = -(y1 - y0) / L, (x1 - x0) / L
    ctx.save(); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for lw, c, al in ((w + 8, '#000000', 0.6), (w, col, 1.0)):
        ctx.set_line_width(lw); setc(ctx, c, al * a)
        ctx.move_to(ax, ay); ctx.line_to(bx, by); ctx.stroke()
        for (px, py) in ((ax, ay), (bx, by)):
            ctx.move_to(px - nx * tick, py - ny * tick); ctx.line_to(px + nx * tick, py + ny * tick); ctx.stroke()
    ctx.restore()

# ---------------------------------------------------------------- forest (Hell Creek, ~66 Ma)
_RNG = np.random.default_rng(66)

def _make_tree(rng, kind=None):
    kind = kind if kind is not None else rng.choice(['broad', 'broad', 'broad', 'magnolia', 'palm', 'conifer'])
    blobs = []
    if kind in ('broad', 'magnolia'):
        for _ in range(26):
            a = rng.uniform(0, 2 * math.pi); r = rng.uniform(0, 1) ** 0.6
            blobs.append((math.cos(a) * r * 1.0, -abs(math.sin(a)) * r * 0.75 + rng.uniform(-0.1, 0.2),
                          rng.uniform(0.28, 0.5), int(rng.integers(0, len(LEAF)))))
    flowers = [(rng.uniform(-0.9, 0.9), rng.uniform(-0.8, 0.1)) for _ in range(18)] if kind == 'magnolia' else []
    return dict(kind=kind, h=rng.uniform(0.85, 1.25), lean=rng.uniform(-0.08, 0.08), blobs=blobs, flowers=flowers,
                fronds=int(rng.integers(9, 13)), seed=int(rng.integers(0, 1000)))

# three depth layers: (parallax, scale, base y, fog amount, trees as (x, spec))
LAYERS = []
for (par, sc, by, fog, n, span) in ((0.25, 0.45, 1180, 0.55, 14, 2600), (0.55, 0.75, 1330, 0.3, 11, 3000),
                                    (0.85, 1.1, 1520, 0.1, 8, 3400)):
    xs = np.sort(_RNG.uniform(-span / 2, span / 2, n))
    LAYERS.append((par, sc, by, fog, [(float(x), _make_tree(_RNG)) for x in xs]))

def draw_tree(ctx, x, y, s, spec, t=0.0, sway=1.0):
    """one Late Cretaceous tree, base at (x, y); s=1 -> ~900 px tall"""
    h = 900 * s * spec['h']
    lean = spec['lean'] + 0.012 * sway * math.sin(t * 0.9 + spec['seed'])
    top = (x + math.sin(lean) * h, y - h)
    kind = spec['kind']
    tw = (38 if kind != 'palm' else 26) * s
    # trunk
    g = cairo.LinearGradient(x - tw, 0, x + tw, 0)
    g.add_color_stop_rgba(0, *hexc(BARK_D)); g.add_color_stop_rgba(0.6, *hexc(BARK)); g.add_color_stop_rgba(1, *hexc(BARK_D))
    ctx.move_to(x - tw, y + 10 * s)
    ctx.curve_to(x - tw * 0.8, y - h * 0.4, top[0] - tw * 0.4, top[1] + h * 0.3, top[0] - tw * 0.3, top[1] + 40 * s)
    ctx.line_to(top[0] + tw * 0.3, top[1] + 40 * s)
    ctx.curve_to(top[0] + tw * 0.4, top[1] + h * 0.3, x + tw * 0.8, y - h * 0.4, x + tw, y + 10 * s)
    ctx.close_path(); ctx.set_source(g); ctx.fill()
    if kind in ('broad', 'magnolia'):
        R = 330 * s * spec['h']
        cx, cy = top[0], top[1] + R * 0.25
        setc(ctx, BARK_D)                                           # a few branches into the crown
        ctx.set_line_width(14 * s); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for dx in (-0.5, 0.45):
            ctx.move_to(top[0], top[1] + R * 0.6); ctx.line_to(cx + dx * R, cy - 0.1 * R); ctx.stroke()
        for (bx, byy, br, ci) in spec['blobs']:
            ox = 6 * s * sway * math.sin(t * 1.3 + bx * 3 + spec['seed'])
            setc(ctx, _darken(LEAF[ci], 0.8)); circle(ctx, cx + bx * R + ox, cy + byy * R + br * R * 0.12, br * R); ctx.fill()
        for (bx, byy, br, ci) in spec['blobs']:
            ox = 6 * s * sway * math.sin(t * 1.3 + bx * 3 + spec['seed'])
            setc(ctx, LEAF[ci]); circle(ctx, cx + bx * R + ox, cy + byy * R, br * R * 0.9); ctx.fill()
            setc(ctx, '#9DB86A', 0.18); circle(ctx, cx + bx * R + ox - br * R * 0.25, cy + byy * R - br * R * 0.3, br * R * 0.45); ctx.fill()
        for (fx, fy) in spec['flowers']:                            # magnolia-type blossoms
            px, py = cx + fx * R, cy + fy * R
            for k in range(5):
                a = k / 5 * 2 * math.pi + 0.3
                setc(ctx, '#F4E6EC'); ellipse(ctx, px + math.cos(a) * 9 * s, py + math.sin(a) * 9 * s, 9 * s, 6 * s); ctx.fill()
            setc(ctx, '#D98AA8'); circle(ctx, px, py, 5 * s); ctx.fill()
    elif kind == 'palm':                                            # fan palm
        n = spec['fronds']
        for k in range(n):
            a = -math.pi * (0.05 + 0.9 * k / (n - 1)) + 0.04 * math.sin(t * 1.1 + k)
            L = 260 * s
            ex, ey = top[0] + math.cos(a) * L, top[1] + math.sin(a) * L * 0.8 + 40 * s
            setc(ctx, LEAF[k % len(LEAF)])
            ctx.move_to(top[0], top[1])
            ctx.curve_to(top[0] + math.cos(a - 0.2) * L * 0.6, top[1] + math.sin(a - 0.2) * L * 0.5,
                         ex - 30 * s, ey, ex, ey)
            ctx.curve_to(ex + 30 * s, ey, top[0] + math.cos(a + 0.2) * L * 0.6, top[1] + math.sin(a + 0.2) * L * 0.5,
                         top[0], top[1])
            ctx.fill()
    else:                                                           # conifer (cypress-like, swamp edge)
        for k in range(7):
            u = k / 6
            wy = top[1] + u * h * 0.55
            ww = (60 + 160 * u) * s
            setc(ctx, LEAF[(k + 1) % len(LEAF)])
            poly(ctx, [(top[0], wy - 90 * s), (top[0] + ww, wy + 70 * s), (top[0] - ww, wy + 70 * s)]); ctx.fill()

def forest(ctx, t, pan=0.0, night=0.0, haze=1.0, water=True, horizon=1180, layers=(0, 1, 2), sway=1.0, sky=True):
    """the whole backdrop. pan shifts the camera sideways (px, parallax per layer). night 0..1 -> moonlit blue."""
    if sky:
        g = cairo.LinearGradient(0, 0, 0, horizon + 200)
        g.add_color_stop_rgba(0, *_mixc(SKY_TOP, '#0A1426', night)); g.add_color_stop_rgba(1, *_mixc(SKY_LOW, '#1E3050', night))
        ctx.rectangle(-2000, -2000, W + 4000, horizon + 2200); ctx.set_source(g); ctx.fill()
        if night < 0.5:
            glow(ctx, 760 - pan * 0.1, 380, 520, '#FFF3C4', 0.55 * (1 - night * 2))   # hazy sun
        else:
            glow(ctx, 780 - pan * 0.1, 330, 260, '#DCE8FF', 0.35 * (night - 0.5) * 2)
            setc(ctx, '#EEF3FF', (night - 0.5) * 2); circle(ctx, 780 - pan * 0.1, 330, 48); ctx.fill()
    # ground / water
    gy = horizon
    g = cairo.LinearGradient(0, gy, 0, H + 400)
    g.add_color_stop_rgba(0, *_mixc('#6F7448', '#1A2430', night)); g.add_color_stop_rgba(1, *_mixc('#3C3A22', '#0B1018', night))
    ctx.rectangle(-2000, gy, W + 4000, 2000); ctx.set_source(g); ctx.fill()
    for li in layers:
        par, sc, by, fog, trees = LAYERS[li]
        yy = by - (1180 - horizon) * (0.6 + 0.4 * li / 2)
        for (x, spec) in trees:
            xx = x + W / 2 - pan * par
            if -900 < xx < W + 900:
                draw_tree(ctx, xx, yy, sc, spec, t, sway)
        # undergrowth band
        setc(ctx, _mixc(LEAF[li], '#0E1A12', night * 0.7))
        ctx.move_to(-2000, yy + 30)
        for k in range(-20, 40):
            xx = k * 90 - (pan * par) % 90
            ctx.line_to(xx, yy - 30 * sc - 25 * sc * math.sin(k * 1.7 + li))
        ctx.line_to(W + 2000, yy + 30); ctx.line_to(W + 2000, yy + 200); ctx.line_to(-2000, yy + 200); ctx.close_path(); ctx.fill()
        if water and li == 1:
            wy = yy + 50
            g = cairo.LinearGradient(0, wy, 0, wy + 190)
            g.add_color_stop_rgba(0, *_mixc('#9AA684', '#2A3A58', night)); g.add_color_stop_rgba(1, *_mixc('#56664C', '#121C2C', night))
            ctx.move_to(-2000, wy); ctx.curve_to(200, wy - 20, 700, wy + 30, W + 2000, wy + 5)
            ctx.line_to(W + 2000, wy + 190); ctx.curve_to(700, wy + 210, 300, wy + 170, -2000, wy + 195); ctx.close_path()
            ctx.set_source(g); ctx.fill()
            for k in range(-3, 4):                                  # reflected trunks
                rx = W / 2 + k * 260 - (pan * par) % 260
                setc(ctx, _mixc(BARK_D, '#0A0F18', night), 0.35); ctx.rectangle(rx, wy + 10, 22, 150); ctx.fill()
            for k in range(16):                                     # glints
                gx = ((k * 173 + t * 18) % 1600) - 260
                setc(ctx, '#F2EBC4' if night < 0.5 else '#BFD0FF', 0.3); ctx.rectangle(gx, wy + 25 + (k * 37) % 140, 60 + k % 3 * 30, 3); ctx.fill()
        if fog * haze > 0:                                          # atmospheric perspective between layers
            g = cairo.LinearGradient(0, yy - 1200 * sc, 0, yy + 120)
            fc = _mixc(FOG, '#1C2A44', night)
            g.add_color_stop_rgba(0, fc[0], fc[1], fc[2], fog * haze * 0.9); g.add_color_stop_rgba(1, fc[0], fc[1], fc[2], fog * haze * 0.5)
            ctx.rectangle(-2000, -2000, W + 4000, yy + 2200); ctx.set_source(g); ctx.fill()
    if night > 0:
        ctx.save(); ctx.set_operator(cairo.OPERATOR_MULTIPLY); setc(ctx, _mixc('#FFFFFF', NIGHT, night)); ctx.paint(); ctx.restore()
        setc(ctx, '#000814', 0.18 * night); ctx.paint()

def fern(ctx, x, y, s, t=0.0, col='#2F5226', n=7, spread=1.0, seed=0):
    """a clump of fern fronds rooted at (x, y); s=1 -> ~420 px tall"""
    for k in range(n):
        a = -math.pi / 2 + spread * (k - (n - 1) / 2) / n * 2.2 + 0.05 * math.sin(t * 1.4 + k + seed)
        L = (330 + 90 * ((k * 7 + seed) % 3)) * s
        bend = 0.55 * (1 if a > -math.pi / 2 else -1)
        pts = []
        for j in range(13):
            u = j / 12
            aa = a + bend * u * u
            px = x + math.cos(a) * L * u * 0.6 + math.cos(aa) * L * u * 0.4
            py = y + math.sin(a) * L * u * 0.6 + math.sin(aa) * L * u * 0.4
            pts.append((px, py, aa))
        c = _darken(col, 0.85 + 0.15 * ((k + seed) % 2))
        setc(ctx, c); ctx.set_line_width(6 * s); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(x, y)
        for (px, py, _) in pts:
            ctx.line_to(px, py)
        ctx.stroke()
        for j, (px, py, aa) in enumerate(pts[1:-1], 1):
            ll = 70 * s * math.sin(math.pi * j / 12) + 10 * s
            for side in (-1, 1):
                la = aa + side * 1.1
                ctx.move_to(px, py)
                ctx.curve_to(px + math.cos(la) * ll * 0.5, py + math.sin(la) * ll * 0.5 - 6 * s,
                             px + math.cos(la) * ll, py + math.sin(la) * ll, px + math.cos(la) * ll + math.cos(aa) * 8 * s,
                             py + math.sin(la) * ll + math.sin(aa) * 8 * s)
                ctx.curve_to(px + math.cos(la) * ll * 0.6, py + math.sin(la) * ll * 0.6 + 8 * s, px, py, px, py)
                ctx.fill()

def canopy_up(ctx, t, sway=1.0):
    """lying on your back: trunks converge to a bright hazy gap, leaves overhead"""
    g = cairo.RadialGradient(540, 760, 50, 540, 760, 1100)
    g.add_color_stop_rgba(0, *hexc('#FFF6D2')); g.add_color_stop_rgba(0.35, *hexc('#D9D49A')); g.add_color_stop_rgba(1, *hexc('#55603A'))
    ctx.rectangle(-500, -500, W + 1000, H + 1000); ctx.set_source(g); ctx.fill()
    rng = np.random.default_rng(12)
    for k in range(9):                                              # trunks rising toward the centre
        a = k / 9 * 2 * math.pi + 0.2
        bx, byy = 540 + math.cos(a) * 1300, 760 + math.sin(a) * 1500
        setc(ctx, BARK_D)
        ctx.move_to(bx - 90, byy); ctx.line_to(540 + math.cos(a) * 240 - 12, 760 + math.sin(a) * 260); ctx.line_to(540 + math.cos(a) * 240 + 12, 760 + math.sin(a) * 260)
        ctx.line_to(bx + 90, byy); ctx.close_path(); ctx.fill()
    for k in range(70):                                             # leaf clusters overhead
        a = rng.uniform(0, 2 * math.pi); r = rng.uniform(260, 1300)
        x = 540 + math.cos(a) * r + 10 * sway * math.sin(t * 1.2 + k)
        y = 760 + math.sin(a) * r * 1.2
        rr = rng.uniform(90, 220) * (r / 900)
        setc(ctx, LEAF[k % len(LEAF)], 0.95); circle(ctx, x, y, rr); ctx.fill()
        setc(ctx, '#B8D07A', 0.18); circle(ctx, x - rr * 0.3, y - rr * 0.3, rr * 0.5); ctx.fill()

def puddle(ctx, t, hits=(), ripple_col='#E8E2B8'):
    """close on a muddy puddle by a footprint; hits = times of impacts -> expanding rings"""
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgba(0, *hexc('#4D4A2C')); g.add_color_stop_rgba(1, *hexc('#2A2818'))
    ctx.rectangle(-300, -300, W + 600, H + 600); ctx.set_source(g); ctx.fill()
    rng = np.random.default_rng(5)
    for _ in range(140):                                            # pebbles, leaf litter
        x, y = rng.uniform(-100, W + 100), rng.uniform(-100, H + 100)
        setc(ctx, rng.choice(['#5E5836', '#3A3620', '#6B6A3A', '#7A5E30']), 0.8)
        ellipse(ctx, x, y, rng.uniform(8, 30), rng.uniform(5, 16)); ctx.fill()
    cx, cy = 540, 1000
    def print_path():
        # a three-toed T. rex footprint (~80 cm long), the puddle fills it
        ctx.new_path()
        ellipse(ctx, cx, cy + 170, 230, 170)
        for (a, L, w) in ((-0.5, 430, 95), (0.0, 520, 110), (0.5, 430, 95)):
            ctx.save(); ctx.translate(cx, cy + 120); ctx.rotate(a)
            ctx.move_to(-w, 0); ctx.curve_to(-w, -L * 0.6, -w * 0.5, -L, 0, -L - 40); ctx.curve_to(w * 0.5, -L, w, -L * 0.6, w, 0)
            ctx.close_path(); ctx.restore()
    print_path(); setc(ctx, '#1E1C10', 0.8); ctx.set_line_width(40); ctx.stroke()
    print_path()
    g = cairo.RadialGradient(cx, cy - 80, 40, cx, cy, 620)
    g.add_color_stop_rgba(0, *hexc('#B8BC8C')); g.add_color_stop_rgba(0.6, *hexc('#6E7656')); g.add_color_stop_rgba(1, *hexc('#3E4230'))
    ctx.set_source(g); ctx.fill()
    ctx.save(); print_path(); ctx.clip()
    for k in range(5):                                              # reflected canopy
        setc(ctx, LEAF[k], 0.5); circle(ctx, cx - 320 + k * 160, cy - 330 + (k % 2) * 60, 130); ctx.fill()
    for h0 in hits:
        dt = t - h0
        if 0 <= dt < 2.2:
            for j in range(4):
                r = (dt - j * 0.12) * 420
                if r > 0:
                    ctx.save(); ctx.translate(cx, cy + 60); ctx.scale(1, 0.75)
                    setc(ctx, ripple_col, max(0, 0.8 * (1 - dt / 2.2) - j * 0.12)); ctx.set_line_width(8)
                    circle(ctx, 0, 0, r); ctx.stroke(); ctx.restore()
    ctx.restore()

# ---------------------------------------------------------------- the person, in centimetres
def you_cm(ctx, x, y, k, pose=None, facing=1, look='you'):
    """a 1.75 m person (feet at x, y) at k px/cm"""
    s = 175 * k / 522
    return draw_character(ctx, x, y, s, look, pose, facing)

# ---------------------------------------------------------------- Tyrannosaurus rex (side view, cm)
def _ik(hx, hy, tx, ty, L1, L2):
    dx, dy = tx - hx, ty - hy
    d = min(math.hypot(dx, dy), L1 + L2 - 0.5)
    a = math.atan2(dy, dx)
    c = clamp((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d), -1, 1)
    al = math.acos(c)
    kx, ky = hx + L1 * math.cos(a - al), hy + L1 * math.sin(a - al)        # knee bends forward (+x)
    return kx, ky

def trex_feet(phase, stride=150):
    """foot offsets (x rel. hip, lift) for (near, far) legs at walk phase (radians)"""
    out = []
    for off in (0.0, 0.5):
        u = (phase / (2 * math.pi) + off) % 1.0
        if u < 0.5:
            fx, lift = stride / 2 - stride * (u / 0.5), 0.0
        else:
            v = (u - 0.5) / 0.5
            fx, lift = -stride / 2 + stride * ease(v), math.sin(math.pi * v) * 55
        out.append((fx, lift))
    return out

def trex_walk_x(phase, stride=150):
    """distance (cm) the body travels for a walk phase so planted feet never slide"""
    return phase / (2 * math.pi) * 2 * stride

def _skin_grad(ctx, y0=-470, y1=-210, dark=0.0, night=0.0):
    g = cairo.LinearGradient(0, y0, 0, y1)
    top = _mixc(_darken(REX_D, 1 - dark * 0.6), '#0E1626', night)
    mid = _mixc(_darken(REX, 1 - dark * 0.6), '#1A2840', night)
    low = _mixc(_darken(REX_B, 1 - dark * 0.6), '#2A3854', night)
    g.add_color_stop_rgba(0, *top); g.add_color_stop_rgba(0.45, *mid); g.add_color_stop_rgba(1, *low)
    return g

def _leg_grad(dark=0.0, night=0.0, shade=0.0):
    g = cairo.LinearGradient(0, -440, 0, -40)
    f = 1 - min(0.85, dark * 0.6 + shade)
    g.add_color_stop_rgba(0, *_mixc(_darken(REX, f), '#16223A', night))
    g.add_color_stop_rgba(0.55, *_mixc(_darken('#5E6A42', f), '#1A2840', night))
    g.add_color_stop_rgba(1, *_mixc(_darken(REX_D, f), '#0E1626', night))
    return g

def _leg(ctx, hx, hy, foot_x, lift, grad, shade=1.0, splay=0.0, rim=True):
    ax, ay = foot_x - 22, -66 - lift                                # ankle
    kx, ky = _ik(hx, hy, ax, ay, 150, 168)
    toe = (foot_x + 64, -lift * 0.6)
    ctx.save()
    # thigh: a drumstick of muscle from the hip to the knee
    a = math.atan2(ky - hy, kx - hx); nx, ny = -math.sin(a), math.cos(a)
    ctx.move_to(hx + nx * 92, hy + ny * 92)
    ctx.curve_to(hx + nx * 92 + (kx - hx) * 0.5, hy + ny * 92 + (ky - hy) * 0.5, kx + nx * 60, ky + ny * 60, kx + nx * 44, ky + ny * 44)
    ctx.line_to(kx - nx * 44, ky - ny * 44)
    ctx.curve_to(kx - nx * 70, ky - ny * 70, hx - nx * 100 + (kx - hx) * 0.4, hy - ny * 100 + (ky - hy) * 0.4, hx - nx * 92, hy - ny * 92)
    ctx.arc_negative(hx, hy, 92, a - math.pi / 2, a + math.pi / 2) if False else ctx.curve_to(hx - nx * 92 - (kx - hx) * 0.55, hy - ny * 92 - (ky - hy) * 0.55, hx + nx * 92 - (kx - hx) * 0.55, hy + ny * 92 - (ky - hy) * 0.55, hx + nx * 92, hy + ny * 92)
    ctx.close_path()
    ctx.set_source(grad); ctx.fill_preserve()
    if rim:
        ctx.save(); ctx.clip()
        setc(ctx, '#C9C08A', 0.16); ellipse(ctx, hx + (kx - hx) * 0.3 + nx * 50, hy + (ky - hy) * 0.3 - 30, 40, 70); ctx.fill()
        ctx.restore()
    ctx.new_path()
    # shin
    a2 = math.atan2(ay - ky, ax - kx); nx, ny = -math.sin(a2), math.cos(a2)
    poly(ctx, [(kx + nx * 40, ky + ny * 40), (ax + nx * 22, ay + ny * 22), (ax - nx * 20, ay - ny * 20), (kx - nx * 44, ky - ny * 44)])
    ctx.set_source(grad); ctx.fill_preserve(); setc(ctx, '#000000', 0.15 * shade); ctx.fill()
    circle(ctx, kx, ky, 44); ctx.set_source(grad); ctx.fill()
    # metatarsus + foot
    bx, by = foot_x + 18, -14 - lift * 0.7
    a3 = math.atan2(by - ay, bx - ax); nx, ny = -math.sin(a3), math.cos(a3)
    poly(ctx, [(ax + nx * 22, ay + ny * 22), (bx + nx * 16, by + ny * 16), (bx - nx * 14, by - ny * 14), (ax - nx * 20, ay - ny * 20)])
    ctx.set_source(grad); ctx.fill_preserve(); setc(ctx, '#000000', 0.25 * shade); ctx.fill()
    circle(ctx, ax, ay, 21); ctx.set_source(grad); ctx.fill()
    for j, (tx, ty) in enumerate(((toe[0], toe[1]), (toe[0] - 14, toe[1] + 3), (toe[0] - 40, toe[1] + 2))):
        ctx.set_line_width(20 - j * 3); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        setc(ctx, _darken(REX_D, (0.9 - j * 0.1) / (1 + 0.3 * shade))); ctx.move_to(bx, by); ctx.line_to(tx, ty - 6); ctx.stroke()
        setc(ctx, '#1A1712'); poly(ctx, [(tx - 4, ty - 14), (tx + 18, ty - 2), (tx - 2, ty + 2)]); ctx.fill()   # claw
    ctx.restore()

def _head(ctx, jaw=0.0, eye=1.0, grad=None, glint=0.0, nostril=1.0, blink=0.0):
    """head in local coords: origin at the neck joint, snout to +x (~200 cm long)"""
    hinge = (22, 10)
    ja = -jaw * 0.75
    def jaw_path():
        ctx.save(); ctx.translate(*hinge); ctx.rotate(-ja); ctx.translate(-hinge[0], -hinge[1])
        ctx.move_to(18, 6); ctx.line_to(190, 12)
        ctx.curve_to(191, 26, 182, 35, 166, 38); ctx.curve_to(110, 46, 50, 56, 22, 50)
        ctx.curve_to(4, 44, 0, 22, 18, 6); ctx.close_path()
        ctx.restore()
    if jaw > 0.02:                                                  # mouth interior
        th = jaw * 0.75
        lx = hinge[0] + 168 * math.cos(th) - 2 * math.sin(th); ly = hinge[1] + 168 * math.sin(th) + 2 * math.cos(th)
        setc(ctx, '#3A1414'); poly(ctx, [(hinge[0] - 6, hinge[1] - 4), (198, 10), (lx, ly)]); ctx.fill()
        mx2 = hinge[0] + 110 * math.cos(th); my2 = hinge[1] + 110 * math.sin(th) + 4
        setc(ctx, '#7A3030', 0.85); poly(ctx, [(hinge[0] + 18, hinge[1] + 4), (130, 13), (mx2, my2)]); ctx.fill()
    # lower jaw
    jaw_path(); ctx.set_source(grad); ctx.fill_preserve(); setc(ctx, '#000000', 0.2); ctx.fill()
    ctx.save(); ctx.translate(*hinge); ctx.rotate(-ja); ctx.translate(-hinge[0], -hinge[1])
    setc(ctx, '#EFE6CC')
    for x in range(48, 182, 15):                                    # lower teeth
        poly(ctx, [(x - 4, 12), (x + 4, 12), (x + 1, 2 - (x % 4))]); ctx.fill()
    setc(ctx, '#C9B98A', 0.6); ctx.set_line_width(2)
    ctx.move_to(40, 30); ctx.curve_to(90, 36, 140, 33, 175, 26); ctx.stroke()
    ctx.restore()
    # skull
    ctx.move_to(-12, -46); ctx.curve_to(30, -76, 105, -70, 152, -52)
    ctx.curve_to(178, -42, 198, -28, 202, -8); ctx.line_to(199, 10)
    ctx.curve_to(150, 14, 80, 16, 30, 20); ctx.curve_to(4, 24, -20, 14, -20, -12); ctx.close_path()
    ctx.set_source(grad); ctx.fill()
    setc(ctx, '#000000', 0.18); ctx.move_to(-20, -12); ctx.curve_to(-10, -40, 20, -40, 34, -18)   # jaw muscle shadow
    ctx.curve_to(40, 0, 30, 18, 10, 20); ctx.curve_to(-8, 20, -20, 10, -20, -12); ctx.close_path(); ctx.fill()
    setc(ctx, '#EFE6CC')
    for x in range(40, 196, 13):                                    # upper teeth (bigger toward the front-middle)
        L = 9 + 7 * math.sin(math.pi * (x - 40) / 156)
        poly(ctx, [(x - 4.5, 12), (x + 4.5, 12), (x + 1, 12 + L)]); ctx.fill()
    setc(ctx, _darken(REX_D, 0.7), 0.7); ctx.set_line_width(3)     # lip line and skull ridges
    ctx.move_to(32, 15); ctx.curve_to(90, 13, 150, 11, 197, 8); ctx.stroke()
    ctx.move_to(40, -20); ctx.curve_to(80, -26, 120, -22, 160, -16); ctx.stroke()
    setc(ctx, _darken(REX_D, 0.6), 0.85)                            # brow ridge over the eye
    ctx.move_to(48, -48); ctx.curve_to(62, -62, 92, -60, 102, -46); ctx.curve_to(88, -50, 64, -50, 48, -48); ctx.fill()
    for (bx, byy, r) in ((28, -26, 7), (120, -40, 5), (140, -34, 4), (60, -6, 5), (100, 0, 4), (12, -12, 5)):   # scales
        setc(ctx, '#000000', 0.18); circle(ctx, bx, byy, r); ctx.fill()
    # nostril
    setc(ctx, '#140F0B'); ellipse(ctx, 184, -22, 7 * nostril, 4.5 * nostril); ctx.fill()
    # eye
    ex, ey = 74, -37
    setc(ctx, '#140F0B'); ellipse(ctx, ex, ey, 13, 10); ctx.fill()
    if eye > 0:
        setc(ctx, '#E3A33A', eye); circle(ctx, ex + 1, ey, 8.5); ctx.fill()
        setc(ctx, '#0B0806'); ellipse(ctx, ex + 1.5, ey, 3.2, 7); ctx.fill()
        setc(ctx, '#FFFFFF', 0.85 * eye); circle(ctx, ex + 4, ey - 3, 2.2); ctx.fill()
    if blink > 0:
        setc(ctx, _darken(REX_D, 0.8)); ellipse(ctx, ex, ey - 10 + 10 * blink, 14, 10 * blink + 0.1); ctx.fill()
    if glint > 0:
        glow(ctx, ex + 2, ey, 80, '#FFD27A', 0.5 * glint)

def trex(ctx, x, y, k, phase=0.0, facing=1, jaw=0.0, head=0.0, breathe=0.0, tail=None, stride=150, dark=0.0,
         night=0.0, eye=1.0, glint=0.0, nostril=1.0, walk=True, blink=0.0, neck=0.0, sil=None):
    """Tyrannosaurus rex, ~12.3 m long, hips ~4 m. (x, y) = ground under the hips; k px/cm.
    phase: walk phase (radians); feet stay planted if you move x by trex_walk_x(phase) * k.
    head: pitch (+ = snout down), jaw 0..1, neck: extra forward/down reach, sil: draw as a flat silhouette colour."""
    ctx.save(); ctx.translate(x, y); ctx.scale(k * facing, k)
    feet = trex_feet(phase if walk else 0.0, stride)
    bob = -9 * math.cos(2 * phase) if walk else 0.0
    br = breathe * math.sin(phase if not walk else 0.0)
    tl = tail if tail is not None else (math.sin(phase + 1.2) * 0.6 if walk else 0.0)
    hy = -345 + bob
    grad = _skin_grad(ctx, dark=dark, night=night)
    gfar = _skin_grad(ctx, dark=min(1, dark + 0.35), night=night)
    if sil:
        grad = gfar = cairo.SolidPattern(*hexc(sil))
    lg_far = _leg_grad(dark, night, 0.35) if not sil else grad
    lg = _leg_grad(dark, night) if not sil else grad
    # far leg
    _leg(ctx, -12, hy, feet[1][0] - 12, feet[1][1], lg_far, shade=1.6, rim=False)
    # body
    tt = (-700, -312 + tl * 26 + bob * 0.5)
    ctx.move_to(*tt)
    ctx.curve_to(-480, -374 + tl * 14, -240, -442 + bob, -30, -460 + bob - br * 6)
    ctx.curve_to(110, -468 + bob, 210, -442 + bob, 270, -420 + bob)
    ctx.curve_to(305, -412 + bob, 318 + neck * 20, -426 + bob + neck * 20, 332 + neck * 30, -442 + bob + neck * 34)
    ctx.line_to(374 + neck * 30, -382 + bob + neck * 34)
    ctx.curve_to(342, -318 + bob, 292, -268 + bob, 242, -248 + bob)
    ctx.curve_to(172, -198 + bob + br * 8, 82, -184 + bob + br * 10, 12, -204 + bob)
    ctx.curve_to(-80, -226 + bob, -160, -282 + bob, -262, -306 + bob)
    ctx.curve_to(-420, -324 + tl * 10, -560, -306 + tl * 20, tt[0], tt[1] + 10)
    ctx.close_path()
    ctx.set_source(grad); ctx.fill_preserve()
    if not sil:
        ctx.save(); ctx.clip()
        for j in range(9):                                          # dark bands along the back
            bx = -560 + j * 95
            setc(ctx, REX_D, 0.45)
            ctx.move_to(bx, -490); ctx.curve_to(bx + 30, -430, bx + 10, -390, bx + 35, -340)
            ctx.line_to(bx + 60, -350); ctx.curve_to(bx + 40, -400, bx + 60, -440, bx + 40, -490); ctx.close_path(); ctx.fill()
        rng = np.random.default_rng(4)
        for _ in range(170):                                        # scale texture
            sx, sy = rng.uniform(-680, 350), rng.uniform(-470, -210)
            setc(ctx, '#000000', 0.12); circle(ctx, sx, sy, rng.uniform(3, 7)); ctx.fill()
            setc(ctx, '#FFFFFF', 0.05); circle(ctx, sx - 2, sy - 2, rng.uniform(1, 3)); ctx.fill()
        setc(ctx, '#000000', 0.22); ellipse(ctx, 40, -190, 260, 40); ctx.fill()   # belly shadow
        ctx.restore()
    ctx.new_path()
    # neck: fills the joint between body and head
    ctx.save(); ctx.translate(318 + neck * 24, -414 + bob + neck * 28); ctx.rotate(-0.6 + head * 0.5)
    ellipse(ctx, 0, 0, 66, 54); ctx.restore(); ctx.set_source(grad); ctx.fill()
    # near leg
    _leg(ctx, 8, hy, feet[0][0] + 8, feet[0][1], lg, shade=0.7)
    # tiny arm
    sx, sy = 236, -292 + bob
    setc(ctx, '#000000', 0.0)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ex, ey = sx + 16, sy + 44
    hx2, hy2 = ex + 38, ey + 6
    ctx.set_line_width(22); ctx.set_source(grad); ctx.move_to(sx, sy); ctx.line_to(ex, ey); ctx.stroke()
    ctx.set_line_width(15); ctx.move_to(ex, ey); ctx.line_to(hx2, hy2); ctx.stroke()
    setc(ctx, '#1A1712' if not sil else sil); ctx.set_line_width(5)
    for dy in (-3, 5):
        ctx.move_to(hx2, hy2 + dy); ctx.line_to(hx2 + 14, hy2 + dy + 8); ctx.stroke()
    # head
    ctx.save(); ctx.translate(334 + neck * 30, -428 + bob + neck * 34); ctx.rotate(head); ctx.scale(HEAD_S, HEAD_S)
    hg = _skin_grad(ctx, y0=-70, y1=40, dark=dark, night=night) if not sil else grad
    _head(ctx, jaw=jaw, eye=eye if not sil else 0.0, grad=hg, glint=glint, nostril=nostril, blink=blink)
    ctx.restore()
    ctx.restore()

def trex_head_pos(x, y, k, facing=1, phase=0.0, walk=True, head=0.0, neck=0.0):
    """screen position of the eye and the nostril, for close-ups / effects"""
    bob = -9 * math.cos(2 * phase) if walk else 0.0
    ox, oy = 334 + neck * 30, -428 + bob + neck * 34
    def P(px, py):
        px, py = px * HEAD_S, py * HEAD_S
        rx = ox + px * math.cos(head) - py * math.sin(head)
        ry = oy + px * math.sin(head) + py * math.cos(head)
        return x + rx * k * facing, y + ry * k
    return dict(eye=P(74, -37), nostril=P(184, -22), snout=P(200, 0), jaw=P(150, 25))

def trex_eye(ctx, cx, cy, R, t=0.0, pupil=1.0, blink=0.0, look=(0.0, 0.0), night=0.0):
    """an enormous close-up eye with the skin around it; R = eyeball radius in px"""
    g = cairo.RadialGradient(cx, cy, R * 0.5, cx, cy, R * 6)
    g.add_color_stop_rgba(0, *_mixc('#3A4628', '#121C2C', night)); g.add_color_stop_rgba(1, *_mixc('#1C2414', '#060A12', night))
    ctx.rectangle(-500, -500, W + 1000, H + 1000); ctx.set_source(g); ctx.fill()
    rng = np.random.default_rng(9)
    for _ in range(420):                                            # pebbly scales
        a = rng.uniform(0, 2 * math.pi); r = R * rng.uniform(1.25, 6.5)
        x, y = cx + math.cos(a) * r * 1.2, cy + math.sin(a) * r
        rr = R * rng.uniform(0.05, 0.13) * (0.6 + r / (R * 6))
        setc(ctx, _mixc('#55663A', '#24344E', night), 0.6); circle(ctx, x, y, rr); ctx.fill()
        setc(ctx, '#000000', 0.35); ctx.set_line_width(2); circle(ctx, x, y, rr); ctx.stroke()
        setc(ctx, '#FFFFFF', 0.06); circle(ctx, x - rr * 0.3, y - rr * 0.3, rr * 0.4); ctx.fill()
    setc(ctx, '#0E1008', 0.7); ctx.set_line_width(R * 0.06)          # wrinkles
    for j in range(4):
        rr = R * (1.35 + j * 0.28)
        ctx.save(); ctx.translate(cx, cy); ctx.scale(1.3, 1.0)
        ctx.arc(0, 0, rr, math.pi * 0.15, math.pi * 0.85); ctx.stroke(); ctx.restore()
    # socket + eyeball
    setc(ctx, '#0B0805'); ellipse(ctx, cx, cy, R * 1.32, R * 1.12); ctx.fill()
    ig = cairo.RadialGradient(cx + look[0] * R * 0.2, cy + look[1] * R * 0.2, R * 0.1, cx, cy, R)
    ig.add_color_stop_rgba(0, *hexc('#FFD27A')); ig.add_color_stop_rgba(0.5, *hexc('#E09A30')); ig.add_color_stop_rgba(1, *hexc('#6A3A10'))
    circle(ctx, cx, cy, R); ctx.set_source(ig); ctx.fill()
    for j in range(40):                                             # iris fibres
        a = j / 40 * 2 * math.pi
        setc(ctx, '#7A4A12', 0.35); ctx.set_line_width(R * 0.02)
        ctx.move_to(cx + math.cos(a) * R * 0.35, cy + math.sin(a) * R * 0.35); ctx.line_to(cx + math.cos(a) * R * 0.95, cy + math.sin(a) * R * 0.95); ctx.stroke()
    px, py = cx + look[0] * R * 0.3, cy + look[1] * R * 0.3
    setc(ctx, '#050302'); ellipse(ctx, px, py, R * 0.42 * pupil, R * 0.42 * pupil); ctx.fill()
    setc(ctx, '#FFFFFF', 0.85); ellipse(ctx, cx + R * 0.35, cy - R * 0.38, R * 0.16, R * 0.11); ctx.fill()
    setc(ctx, '#FFFFFF', 0.3); circle(ctx, cx - R * 0.3, cy + R * 0.35, R * 0.07); ctx.fill()
    # brow ridge shadow + lids
    setc(ctx, '#000000', 0.45); ellipse(ctx, cx, cy - R * 1.15, R * 1.7, R * 0.45); ctx.fill()
    if blink > 0:
        setc(ctx, '#2A3420'); ctx.save(); ellipse(ctx, cx, cy, R * 1.33, R * 1.13); ctx.clip()
        ctx.rectangle(cx - R * 1.5, cy - R * 1.2, R * 3, R * 1.2 * blink * 1.9); ctx.fill(); ctx.restore()
    if night > 0:
        ctx.save(); ctx.set_operator(cairo.OPERATOR_MULTIPLY); setc(ctx, _mixc('#FFFFFF', NIGHT, night)); ctx.paint(); ctx.restore()

# ---------------------------------------------------------------- other Hell Creek animals
def raptor(ctx, x, y, k, phase=0.0, facing=1, col='#141A12', eyes=0.0):
    """a small feathered dromaeosaur (~2.5 m nose to tail, like Acheroraptor), side view, running"""
    ctx.save(); ctx.translate(x, y); ctx.scale(k * facing, k)
    bob = -6 * abs(math.cos(phase))
    setc(ctx, col)
    for off, sh in ((math.pi, 0.75), (0, 1.0)):                     # legs
        a = 0.6 * math.sin(phase + off)
        hx, hy = 0, -75 + bob
        kx, ky = hx + math.sin(a) * 38, hy + math.cos(a) * 38
        fx, fy = kx + math.sin(a - 0.9) * 40, ky + math.cos(a - 0.9) * 40
        ctx.set_line_width(9 if sh == 1 else 7); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        setc(ctx, _darken(col, sh) if sh < 1 else col)
        ctx.move_to(hx, hy); ctx.line_to(kx, ky); ctx.line_to(fx, min(fy, -2)); ctx.line_to(fx + 16, min(fy, -2) + 1); ctx.stroke()
    setc(ctx, col)
    ctx.move_to(-150, -95 + bob + 6 * math.sin(phase))              # body + stiff tail
    ctx.curve_to(-80, -100 + bob, -30, -102 + bob, 20, -100 + bob)
    ctx.curve_to(50, -100 + bob, 62, -110 + bob, 78, -128 + bob)       # neck
    ctx.curve_to(90, -140 + bob, 118, -136 + bob, 124, -126 + bob)     # head
    ctx.line_to(96, -118 + bob); ctx.curve_to(80, -110 + bob, 66, -92 + bob, 40, -70 + bob)
    ctx.curve_to(10, -58 + bob, -30, -64 + bob, -60, -80 + bob)
    ctx.curve_to(-100, -88 + bob, -130, -88 + bob, -150, -93 + bob + 6 * math.sin(phase)); ctx.close_path(); ctx.fill()
    for j in range(7):                                              # feather fringe on back and arm
        bx = -120 + j * 22
        poly(ctx, [(bx, -98 + bob), (bx + 10, -112 + bob - 4 * (j % 2)), (bx + 18, -98 + bob)]); ctx.fill()
    ctx.move_to(40, -92 + bob); ctx.curve_to(60, -80 + bob, 52, -60 + bob, 34, -52 + bob); ctx.line_to(20, -70 + bob); ctx.close_path(); ctx.fill()
    if eyes > 0:
        glow(ctx, 106, -130 + bob, 16, '#FFE2A0', 0.6 * eyes); setc(ctx, '#FFE2A0', eyes); circle(ctx, 106, -130 + bob, 2.5); ctx.fill()
    ctx.restore()

def ankylo(ctx, x, y, k, swing=0.0, facing=1, col='#5A5236', night=0.0):
    """Ankylosaurus (~7 m long, ~1.7 m tall), side view; swing -1..1 sweeps the club tail up and around"""
    ctx.save(); ctx.translate(x, y); ctx.scale(k * facing, k)
    body = _mixc(col, '#1A2638', night); dark = _mixc(_darken(col, 0.6), '#0C1420', night)
    setc(ctx, dark)
    for lx in (-120, 150):                                          # far legs
        rrect(ctx, lx - 28, -90, 56, 92, 20); ctx.fill()
    # tail with club, rotating about its base
    ctx.save(); ctx.translate(-230, -110); ctx.rotate(-0.5 * swing)
    setc(ctx, body); ctx.move_to(0, -30); ctx.curve_to(-150, -20, -320, -10, -420, 0); ctx.line_to(-420, 18)
    ctx.curve_to(-320, 14, -150, 30, 0, 40); ctx.close_path(); ctx.fill()
    setc(ctx, _mixc('#7A6A44', '#2A3448', night)); ellipse(ctx, -450, 8, 52, 34); ctx.fill()
    setc(ctx, dark); ellipse(ctx, -480, 8, 34, 26); ctx.fill()
    ctx.restore()
    if abs(swing) > 0.4:                                            # motion arc
        ctx.save(); ctx.set_line_width(10); setc(ctx, '#FFFFFF', 0.25 * (abs(swing) - 0.4))
        ctx.arc(-230, -110, 460, math.pi - 0.6, math.pi + 0.6); ctx.stroke(); ctx.restore()
    # body dome
    g = cairo.LinearGradient(0, -180, 0, -40)
    g.add_color_stop_rgba(0, *_mixc(_darken(col, 0.8), '#121C2C', night)); g.add_color_stop_rgba(1, *body)
    ctx.move_to(-260, -70); ctx.curve_to(-250, -190, 180, -200, 250, -80); ctx.line_to(250, -55)
    ctx.curve_to(100, -40, -100, -40, -260, -55); ctx.close_path(); ctx.set_source(g); ctx.fill()
    setc(ctx, _mixc('#C9B88A', '#4A5670', night))                   # osteoderm spikes
    for j in range(10):
        u = j / 9; bx = lerp(-230, 220, u); byy = -70 - 115 * math.sin(math.pi * lerp(0.08, 0.92, u))
        poly(ctx, [(bx - 12, byy + 6), (bx, byy - 18), (bx + 12, byy + 6)]); ctx.fill()
    for j in range(7):
        bx = lerp(-210, 200, j / 6)
        poly(ctx, [(bx - 14, -66), (bx, -46), (bx + 14, -66)]); ctx.fill()
    # head
    setc(ctx, body); ctx.move_to(240, -110); ctx.curve_to(300, -120, 340, -100, 345, -70); ctx.line_to(250, -60); ctx.close_path(); ctx.fill()
    setc(ctx, '#0B0806'); circle(ctx, 300, -96, 5); ctx.fill()
    setc(ctx, body)
    for lx in (-100, 170):                                          # near legs
        rrect(ctx, lx - 30, -90, 60, 92, 22); ctx.fill()
    ctx.restore()

def elephant(ctx, x, y, k, facing=1, col='#7D7A74', trunk=0.0):
    """an African elephant in profile: ~6 m long incl. trunk, shoulder ~3.2 m; (x, y) = ground under the belly"""
    ctx.save(); ctx.translate(x, y); ctx.scale(k * facing, k)
    d = _darken(col, 0.75)
    setc(ctx, d)
    for lx in (-130, 120):
        rrect(ctx, lx - 34, -170, 68, 172, 24); ctx.fill()
    g = cairo.LinearGradient(0, -330, 0, -130)
    g.add_color_stop_rgba(0, *hexc(col)); g.add_color_stop_rgba(1, *_darken(col, 0.7))
    ctx.move_to(-210, -200); ctx.curve_to(-220, -320, -60, -340, 80, -320)
    ctx.curve_to(150, -310, 190, -300, 210, -270); ctx.curve_to(220, -220, 200, -160, 170, -140)
    ctx.curve_to(60, -120, -100, -120, -180, -140); ctx.curve_to(-205, -150, -210, -175, -210, -200); ctx.close_path()
    ctx.set_source(g); ctx.fill()
    setc(ctx, col)  # head + trunk
    ctx.move_to(170, -320); ctx.curve_to(250, -340, 290, -290, 285, -230)
    tr = trunk * 0.4
    ctx.curve_to(285, -150, 300 + 40 * tr, -80, 290 + 60 * tr, -20 - 60 * tr); ctx.line_to(262 + 60 * tr, -24 - 60 * tr)
    ctx.curve_to(262, -90, 245, -150, 210, -180); ctx.close_path(); ctx.fill()
    setc(ctx, _darken(col, 0.82)); ctx.move_to(175, -300); ctx.curve_to(110, -320, 90, -230, 120, -170); ctx.curve_to(160, -170, 200, -220, 200, -280); ctx.close_path(); ctx.fill()
    setc(ctx, '#F0E8D4'); ctx.move_to(262, -200); ctx.curve_to(300, -170, 320, -150, 330, -120); ctx.line_to(320, -125)
    ctx.curve_to(300, -155, 280, -170, 255, -186); ctx.close_path(); ctx.fill()
    setc(ctx, '#151210'); circle(ctx, 240, -262, 5); ctx.fill()
    setc(ctx, col)
    for lx in (-110, 140):
        rrect(ctx, lx - 36, -170, 72, 172, 26); ctx.fill()
    setc(ctx, d); ctx.move_to(-205, -230); ctx.curve_to(-235, -200, -240, -150, -232, -120); ctx.set_line_width(6); ctx.stroke()
    ctx.restore()

# ---------------------------------------------------------------- props
def bus(ctx, x, y, k, a=1.0, col='#7FE3FF', ghost=True):
    """a 12 m city bus in profile (ghost outline); (x, y) = ground at its rear end, it extends to +x"""
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k)
    L, Hh = 1200, 310
    rrect(ctx, 0, -Hh - 20, L, Hh, 30)
    setc(ctx, col, 0.22 * a if ghost else a); ctx.fill_preserve()
    setc(ctx, col, 0.95 * a); ctx.set_line_width(9 / k ** 0.3 if k < 1 else 6); ctx.stroke()
    for j in range(8):                                              # windows
        rrect(ctx, 120 + j * 125, -Hh + 30, 100, 110, 12); setc(ctx, col, 0.35 * a); ctx.fill_preserve()
        setc(ctx, col, 0.9 * a); ctx.set_line_width(4 / k ** 0.3 if k < 1 else 3); ctx.stroke()
    rrect(ctx, 1080, -Hh + 30, 100, 230, 12); setc(ctx, col, 0.35 * a); ctx.fill()
    for wx in (250, 950):                                           # wheels
        circle(ctx, wx, -45, 52); setc(ctx, '#0A0F12', 0.6 * a); ctx.fill_preserve(); setc(ctx, col, a); ctx.set_line_width(6); ctx.stroke()
    ctx.restore()

def hoop(ctx, x, y, k, a=1.0, col='#FFFFFF'):
    """a regulation basketball hoop: rim 3.05 m above the floor; (x, y) = base of the pole, rim extends to -x"""
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k)
    def P(fn):
        fn(); setc(ctx, '#000000', 0.6 * a); ctx.set_line_width(22); ctx.stroke_preserve(); setc(ctx, col, a); ctx.set_line_width(12); ctx.stroke()
    def pole():
        ctx.move_to(0, 0); ctx.line_to(0, -360); ctx.line_to(-110, -360)
    P(pole)
    rrect(ctx, -126, -400, 16, 110, 4); setc(ctx, '#000000', 0.6 * a); ctx.fill()
    ctx.rectangle(-122, -396, 8, 102); setc(ctx, col, a); ctx.fill()
    ctx.save(); ctx.translate(-150, -305); ctx.scale(1, 0.28)
    setc(ctx, '#FF6A2A', a); ctx.set_line_width(14); circle(ctx, 0, 0, 24); ctx.stroke(); ctx.restore()
    setc(ctx, col, 0.8 * a); ctx.set_line_width(3)
    for j in range(5):
        u = j / 4; xx = lerp(-174, -126, u)
        ctx.move_to(xx, -305); ctx.line_to(lerp(-164, -136, u), -258); ctx.stroke()
    ctx.restore()

def trex_tooth(ctx, x, y, k, a=1.0):
    """a T. rex tooth, crown + root ~30 cm, standing point-up with its base at (x, y)"""
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k)
    g = cairo.LinearGradient(-15, 0, 15, 0)
    g.add_color_stop_rgba(0, *hexc('#C9B98A', a)); g.add_color_stop_rgba(0.45, *hexc('#F4EBD2', a)); g.add_color_stop_rgba(1, *hexc('#A8976A', a))
    ctx.move_to(-16, 0); ctx.curve_to(-18, -12, -16, -22, -9, -30); ctx.line_to(2, -31)
    ctx.curve_to(10, -22, 16, -10, 14, 0); ctx.close_path(); ctx.set_source(g); ctx.fill()
    setc(ctx, '#6A5A3A', 0.6 * a); ctx.set_line_width(0.6)
    for j in range(12):                                             # serrations
        yy = -2 - j * 2.4
        ctx.move_to(12 - j * 0.6, yy); ctx.line_to(13.5 - j * 0.6, yy - 1.2); ctx.stroke()
    ctx.restore()


# ================================================================ Amazon rainforest (What If You Woke Up in the Amazon?)
# One light direction everywhere: the sun is high and to the upper LEFT (matches Cine rim offsets (-5, -4)), so trunks
# are lit on their left edge and light shafts slant down to the right.
JG_TOP, JG_MID, JG_GLOW = '#07130C', '#2C4A2E', '#8FA56A'
JG_FOG = '#8EA584'
JG_BARK, JG_BARK_L, JG_BARK_D = '#4A4433', '#6E6A50', '#221F16'
JG_LEAF = ('#16301C', '#1E3D22', '#27502A', '#2F5E30', '#3B6E36')
JG_MOSS = '#5E7A3A'
JG_GROUND = ('#3A3222', '#1A150D')
_JR = np.random.default_rng(2026)

def _jmix(c, night):
    """towards a blue-black dusk"""
    return _mixc(c, '#06090F', night * 0.75)

def liana(ctx, x0, y0, x1, y1, sag=200, w=7, col='#2A2A1C', t=0.0, seed=0, leaves=True):
    """a hanging vine between two points (sags under its own weight), with a few small leaves"""
    sw = 6 * math.sin(t * 0.8 + seed)
    mx, my = (x0 + x1) / 2 + sw, max(y0, y1) + sag
    ctx.save(); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    setc(ctx, col); ctx.set_line_width(w)
    ctx.move_to(x0, y0); ctx.curve_to(lerp(x0, mx, 0.6), lerp(y0, my, 0.9), lerp(x1, mx, 0.6), lerp(y1, my, 0.9), x1, y1); ctx.stroke()
    if leaves:
        for j in range(1, 9):
            u = j / 9
            # point on the cubic
            ax, ay = lerp(x0, mx, 0.6), lerp(y0, my, 0.9)
            bx, by = lerp(x1, mx, 0.6), lerp(y1, my, 0.9)
            px = (1 - u) ** 3 * x0 + 3 * (1 - u) ** 2 * u * ax + 3 * (1 - u) * u * u * bx + u ** 3 * x1
            py = (1 - u) ** 3 * y0 + 3 * (1 - u) ** 2 * u * ay + 3 * (1 - u) * u * u * by + u ** 3 * y1
            a = (j * 2.1 + seed) % 6.28
            setc(ctx, _darken(col, 1.6)); ctx.save(); ctx.translate(px, py); ctx.rotate(a)
            ellipse(ctx, w * 1.8, 0, w * 2.0, w * 0.9); ctx.fill(); ctx.restore()
    ctx.restore()

def hang_vine(ctx, x, y0, L, w=6, col='#2A2A1C', t=0.0, seed=0):
    """a vine hanging straight down from the canopy, swaying very slightly"""
    sw = 10 * math.sin(t * 0.7 + seed)
    ctx.save(); setc(ctx, col); ctx.set_line_width(w); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x, y0); ctx.curve_to(x + sw * 0.3, y0 + L * 0.4, x + sw, y0 + L * 0.7, x + sw * 1.2, y0 + L); ctx.stroke()
    ctx.restore()

def jungle_trunk(ctx, x, y, w, top=-300, buttress=1.0, seed=0, night=0.0, fog=0.0, moss=True):
    """a big rainforest trunk standing at (x, y) up to y=top, with plank buttress roots. lit from the left."""
    rng = np.random.default_rng(seed)
    base = _jmix(_mixc(JG_BARK, JG_FOG, fog), night)
    lite = _jmix(_mixc(JG_BARK_L, JG_FOG, fog), night)
    dark = _jmix(_mixc(JG_BARK_D, JG_FOG, fog * 0.8), night)
    # buttresses first (behind the trunk's front face): thin triangular fins that curve out to the ground
    if buttress > 0:
        for (side, reach, hgt, sh) in ((-1, 2.1, 0.75, 0.0), (1, 2.4, 0.9, 0.35), (-1, 1.1, 1.1, 0.25), (1, 1.2, 0.6, 0.6)):
            R = w * reach * buttress * rng.uniform(0.85, 1.15)
            Hh = w * 2.6 * hgt * buttress * rng.uniform(0.85, 1.1)
            x0 = x + side * w * 0.35
            setc(ctx, _mixc(lite if side < 0 else dark, base, sh))
            ctx.move_to(x0, y - Hh)
            ctx.curve_to(x0 + side * R * 0.15, y - Hh * 0.35, x0 + side * R * 0.55, y - 6, x0 + side * R, y + 4)
            ctx.line_to(x0 - side * w * 0.3, y + 4); ctx.close_path(); ctx.fill()
            setc(ctx, dark, 0.5); ctx.set_line_width(max(1.5, w * 0.03))
            ctx.move_to(x0, y - Hh); ctx.curve_to(x0 + side * R * 0.15, y - Hh * 0.35, x0 + side * R * 0.55, y - 6, x0 + side * R, y + 4)
            ctx.stroke()
    # trunk: very slight taper, gradient lit from the left
    g = cairo.LinearGradient(x - w / 2, 0, x + w / 2, 0)
    g.add_color_stop_rgba(0, *lite); g.add_color_stop_rgba(0.35, *base); g.add_color_stop_rgba(1, *dark)
    ctx.move_to(x - w / 2, y + 4); ctx.line_to(x - w * 0.42, top); ctx.line_to(x + w * 0.42, top); ctx.line_to(x + w / 2, y + 4)
    ctx.close_path(); ctx.set_source(g); ctx.fill()
    # bark: long vertical fissures
    ctx.save(); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for j in range(int(5 + w / 30)):
        fx = x + rng.uniform(-0.38, 0.38) * w
        y0 = rng.uniform(top, y - 50); L = rng.uniform(150, 600)
        setc(ctx, dark, 0.45); ctx.set_line_width(max(1.5, w * 0.025))
        ctx.move_to(fx, y0); ctx.curve_to(fx + 4, y0 + L * 0.3, fx - 4, y0 + L * 0.6, fx + 2, min(y, y0 + L)); ctx.stroke()
    ctx.restore()
    if moss:                                                     # moss and epiphytes on the lit side
        mc = _jmix(_mixc(JG_MOSS, JG_FOG, fog), night)
        for j in range(int(4 + w / 40)):
            my = rng.uniform(top + 100, y - 80)
            setc(ctx, mc, 0.7); ellipse(ctx, x - w * 0.38 + rng.uniform(0, w * 0.2), my, w * rng.uniform(0.1, 0.2), rng.uniform(20, 60)); ctx.fill()

def broad_leaf(ctx, x, y, L, ang, col, vein=True, droop=0.25):
    """one big rainforest leaf (heart/elephant-ear shape) from its stem base at (x, y)"""
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang)
    w = L * 0.42
    ctx.move_to(0, 0)
    ctx.curve_to(w * 0.9, -L * 0.1, w * 1.0, -L * 0.55, 0, -L)
    ctx.curve_to(-w * 1.0, -L * 0.55, -w * 0.9, -L * 0.1, 0, 0)
    ctx.close_path()
    g = cairo.LinearGradient(-w, 0, w, 0)
    c = _col(col)
    g.add_color_stop_rgba(0, min(1, c[0] * 1.35), min(1, c[1] * 1.35), min(1, c[2] * 1.35), 1); g.add_color_stop_rgba(1, c[0] * 0.75, c[1] * 0.75, c[2] * 0.75, 1)
    ctx.set_source(g); ctx.fill()
    if vein:
        setc(ctx, _darken(col, 0.6), 0.6); ctx.set_line_width(max(1.2, L * 0.012))
        ctx.move_to(0, 0); ctx.line_to(0, -L * 0.95); ctx.stroke()
        for j in range(1, 6):
            u = j / 6
            for sd in (-1, 1):
                ctx.move_to(0, -L * u * 0.9); ctx.line_to(sd * w * 0.6 * math.sin(math.pi * u), -L * u * 0.9 - L * 0.12); ctx.stroke()
    ctx.restore()

def understory(ctx, x, y, s, t=0.0, seed=0, night=0.0, fog=0.0, n=7):
    """a clump of big understory leaves on stems, rooted at (x, y); s=1 -> ~500 px tall"""
    rng = np.random.default_rng(seed)
    for k in range(n):
        a = -math.pi / 2 + (k - (n - 1) / 2) / n * 2.0 + rng.uniform(-0.15, 0.15) + 0.03 * math.sin(t * 1.1 + k + seed)
        L = s * rng.uniform(300, 480)
        ex, ey = x + math.cos(a) * L * 0.75, y + math.sin(a) * L * 0.75
        col = _jmix(_mixc(JG_LEAF[(k + seed) % len(JG_LEAF)], JG_FOG, fog), night)
        setc(ctx, _darken(col, 0.8)); ctx.set_line_width(5 * s)
        ctx.move_to(x, y); ctx.curve_to(x + math.cos(a) * L * 0.3, y + math.sin(a) * L * 0.4, ex, ey - 20 * s, ex, ey); ctx.stroke()
        broad_leaf(ctx, ex, ey, L * 0.62, a + math.pi / 2 + (0.5 if a > -math.pi / 2 else -0.5), col)

def jungle_ground(ctx, x0, x1, y, depth=900, night=0.0, seed=4, litter=True):
    """dark leaf-litter floor from y down (a local ground patch for the character layer too)"""
    g = cairo.LinearGradient(0, y, 0, y + depth)
    g.add_color_stop_rgba(0, *_jmix(JG_GROUND[0], night)); g.add_color_stop_rgba(1, *_jmix(JG_GROUND[1], night))
    ctx.move_to(x0, y + 8)
    for k in range(int((x1 - x0) / 60) + 2):
        ctx.line_to(x0 + k * 60, y + 6 * math.sin(k * 1.9 + seed))
    ctx.line_to(x1, y + depth); ctx.line_to(x0, y + depth); ctx.close_path(); ctx.set_source(g); ctx.fill()
    if litter:
        rng = np.random.default_rng(seed)
        for _ in range(int((x1 - x0) / 9)):
            lx = rng.uniform(x0, x1); ly = y + rng.uniform(5, depth) ** 1.0
            sc = 0.4 + (ly - y) / depth * 1.4
            setc(ctx, _jmix(rng.choice(['#5A4A2A', '#6E5A30', '#4A3E24', '#3E4A26', '#7A6236']), night), 0.75)
            ctx.save(); ctx.translate(lx, ly); ctx.rotate(rng.uniform(0, 3.14)); ellipse(ctx, 0, 0, 16 * sc, 6 * sc); ctx.fill(); ctx.restore()

def _canopy_ceiling(ctx, t, pan, night, y=420, seed=7):
    rng = np.random.default_rng(seed)
    for row, (yy, rr, col) in enumerate(((y - 260, 260, JG_LEAF[0]), (y - 120, 200, JG_LEAF[1]), (y, 150, JG_LEAF[2]))):
        for k in range(26):
            x = -1400 + k * 150 + rng.uniform(-40, 40) - (pan * (0.3 + 0.2 * row)) % 150
            r = rr * rng.uniform(0.7, 1.2)
            sw = 5 * math.sin(t * 0.8 + k + row)
            setc(ctx, _jmix(col, night)); circle(ctx, x + sw, yy + rng.uniform(-50, 50), r); ctx.fill()
            setc(ctx, _jmix('#4E7A3E', night), 0.12); circle(ctx, x + sw - r * 0.3, yy - r * 0.3, r * 0.45); ctx.fill()

def light_shafts(ctx, t, xs=(160, 470, 820), a=0.16, night=0.0, top=250):
    """thin god rays from canopy gaps, slanting down-right (sun upper left)"""
    if night >= 1 or a <= 0:
        return
    for j, x in enumerate(xs):
        flick = 0.75 + 0.25 * math.sin(t * 0.9 + j * 2)
        aa = a * flick * (1 - night)
        L = 1700
        dx = L * 0.32
        g = cairo.LinearGradient(x, top, x + dx, top + L)
        g.add_color_stop_rgba(0, 1, 0.96, 0.75, aa); g.add_color_stop_rgba(0.7, 1, 0.95, 0.75, aa * 0.4); g.add_color_stop_rgba(1, 1, 0.95, 0.75, 0)
        w0, w1 = 18 + 6 * j, 80 + 30 * j
        poly(ctx, [(x - w0, top), (x + w0, top), (x + dx + w1, top + L), (x + dx - w1, top + L)])
        ctx.set_source(g); ctx.fill()

# layer specs: parallax, trunk width range, base y, fog, count, span
JG_LAYERS = []
for (par, wr, by, fog, n, span) in ((0.2, (22, 40), 1240, 0.72, 16, 2600), (0.45, (50, 90), 1300, 0.45, 10, 3000),
                                    (0.75, (190, 300), 1420, 0.2, 6, 3600)):
    xs = np.sort(_JR.uniform(-span / 2, span / 2, n))
    JG_LAYERS.append((par, by, fog, [(float(x), float(_JR.uniform(*wr)), int(_JR.integers(0, 999))) for x in xs]))

def jungle(ctx, t, pan=0.0, night=0.0, haze=1.0, shafts=0.16, layers=(0, 1, 2), ground=True, vines=True, dy=0.0, ceiling=True):
    """the Amazon floor backdrop: dark canopy ceiling, misty layered trunks with buttresses and lianas, leaf litter.
    pan = sideways camera move in px (parallax). night 0..1 -> dusk-dark blue-green. dy shifts everything down."""
    ctx.save(); ctx.translate(0, dy)
    g = cairo.LinearGradient(0, -400, 0, 1300)
    g.add_color_stop_rgba(0, *_jmix(JG_TOP, night)); g.add_color_stop_rgba(0.45, *_jmix(JG_MID, night)); g.add_color_stop_rgba(1, *_jmix(JG_GLOW, night))
    ctx.rectangle(-2000, -2400, W + 4000, 3800); ctx.set_source(g); ctx.fill()
    glow(ctx, 380 - pan * 0.1, 900, 700, '#CFE0A0', 0.35 * (1 - night))           # misty brightness deep in the forest
    if ground:
        jungle_ground(ctx, -2000, W + 2000, 1220, 1400, night, seed=1, litter=False)
    for li in layers:
        par, by, fog, trunks = JG_LAYERS[li]
        for (x, w, sd) in trunks:
            xx = x + W / 2 - pan * par
            if -500 < xx < W + 500:
                jungle_trunk(ctx, xx, by, w, top=-600, buttress=0.6 + 0.2 * li, seed=sd, night=night, fog=fog * haze, moss=li > 0)
        if vines and li >= 1:
            for k, (x, w, sd) in enumerate(trunks[:-1]):
                xx = x + W / 2 - pan * par
                nx = trunks[k + 1][0] + W / 2 - pan * par
                if -600 < xx < W + 600 and nx - xx < 900:
                    liana(ctx, xx + w * 0.3, 120 + 80 * (sd % 3), nx - trunks[k + 1][1] * 0.3, 260 + 60 * (sd % 2), sag=150 + sd % 200,
                          w=4 + 2 * li, col=_jmix(_mixc('#2A2A1C', JG_FOG, fog * haze), night), t=t, seed=sd, leaves=li == 2)
                    hang_vine(ctx, xx + w * 0.6, 0, 500 + sd % 500, w=2 + 2 * li, col=_jmix(_mixc('#262818', JG_FOG, fog * haze), night), t=t, seed=sd)
        # understory band for this layer
        rng = np.random.default_rng(10 + li)
        for k in range(14):
            ux = -700 + k * 200 + rng.uniform(-60, 60) - (pan * par) % 200
            if -300 < ux < W + 300:
                understory(ctx, ux, by + 10, (0.3 + 0.15 * li) * rng.uniform(0.8, 1.2), t, seed=k + li * 20, night=night, fog=fog * haze * 0.9, n=6)
        if fog * haze > 0:                                       # haze between layers
            fc = _jmix(JG_FOG, night)
            g = cairo.LinearGradient(0, -400, 0, by + 100)
            g.add_color_stop_rgba(0, fc[0], fc[1], fc[2], 0.0); g.add_color_stop_rgba(0.55, fc[0], fc[1], fc[2], fog * haze * 0.35)
            g.add_color_stop_rgba(1, fc[0], fc[1], fc[2], fog * haze * 0.6)
            ctx.rectangle(-2000, -2400, W + 4000, by + 2600); ctx.set_source(g); ctx.fill()
    if ceiling:
        _canopy_ceiling(ctx, t, pan, night)
    light_shafts(ctx, t, a=shafts * haze, night=night, top=260)
    ctx.restore()

def jungle_up(ctx, t, sway=1.0, night=0.0):
    """lying on your back: enormous trunks rising to a nearly closed canopy, a few bright pinholes of sky"""
    g = cairo.RadialGradient(560, 700, 30, 560, 700, 1200)
    g.add_color_stop_rgba(0, *_jmix('#DDE8B0', night)); g.add_color_stop_rgba(0.12, *_jmix('#6E8A50', night)); g.add_color_stop_rgba(1, *_jmix('#0A1A0E', night))
    ctx.rectangle(-600, -600, W + 1200, H + 1200); ctx.set_source(g); ctx.fill()
    rng = np.random.default_rng(31)
    for k in range(8):                                              # trunks converge toward the vanishing point
        a = k / 8 * 2 * math.pi + 0.35
        bx, byy = 560 + math.cos(a) * 1500, 700 + math.sin(a) * 1700
        w0 = rng.uniform(150, 260)
        tx, ty = 560 + math.cos(a) * 170, 700 + math.sin(a) * 190
        nx, ny = -math.sin(a), math.cos(a)
        g = cairo.LinearGradient(bx - nx * w0, byy - ny * w0, bx + nx * w0, byy + ny * w0)
        g.add_color_stop_rgba(0, *_jmix(JG_BARK_L, night)); g.add_color_stop_rgba(0.4, *_jmix(JG_BARK, night)); g.add_color_stop_rgba(1, *_jmix(JG_BARK_D, night))
        poly(ctx, [(bx - nx * w0, byy - ny * w0), (tx - nx * 10, ty - ny * 10), (tx + nx * 10, ty + ny * 10), (bx + nx * w0, byy + ny * w0)])
        ctx.set_source(g); ctx.fill()
    for k in range(110):                                            # leaf masses swallowing the sky
        a = rng.uniform(0, 2 * math.pi); r = rng.uniform(120, 1300)
        x = 560 + math.cos(a) * r + 8 * sway * math.sin(t * 1.0 + k)
        y = 700 + math.sin(a) * r * 1.15
        rr = rng.uniform(70, 200) * (0.4 + r / 1000)
        setc(ctx, _jmix(JG_LEAF[k % len(JG_LEAF)], night), 0.97); circle(ctx, x, y, rr); ctx.fill()
        setc(ctx, _jmix('#5E8A44', night), 0.15); circle(ctx, x - rr * 0.3, y - rr * 0.3, rr * 0.5); ctx.fill()
    for k in range(9):                                              # pinholes of sky
        a = rng.uniform(0, 2 * math.pi); r = rng.uniform(40, 420)
        x, y = 560 + math.cos(a) * r, 700 + math.sin(a) * r
        glow(ctx, x, y, 40, '#FFFDE8', 0.5 * (1 - night)); setc(ctx, '#FFFDEB', 0.85 * (1 - night)); circle(ctx, x, y, rng.uniform(5, 12)); ctx.fill()
    for k in range(5):                                              # vines hanging toward you
        x = rng.uniform(100, 1000)
        hang_vine(ctx, x, -100, rng.uniform(600, 1100), w=8, col=_jmix('#1A2412', night), t=t, seed=k)

def emergent_tree(ctx, x, y, k, night=0.0, seed=3, t=0.0):
    """a ~45 m Amazon canopy giant drawn to scale at k px/cm (base at x, y)"""
    H_ = 4500 * k
    w = 160 * k
    rng = np.random.default_rng(seed)
    jungle_trunk(ctx, x, y, w * 1.0, top=y - H_ * 0.82, buttress=1.0, seed=seed, night=night, moss=True)
    for (bx, by, sd) in ((-1, 0.72, 1), (1, 0.66, 2), (-1, 0.8, 3), (1, 0.79, 4)):         # main limbs
        setc(ctx, _jmix(JG_BARK, night)); ctx.set_line_width(w * 0.35); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(x, y - H_ * by); ctx.curve_to(x + bx * w * 2, y - H_ * (by + 0.05), x + bx * w * 4, y - H_ * (by + 0.08), x + bx * w * 6, y - H_ * 0.9); ctx.stroke()
    R = 1100 * k
    for j in range(40):                                             # umbrella crown
        a = rng.uniform(0, math.pi); r = rng.uniform(0.2, 1.0)
        cx = x + math.cos(a) * R * 1.3 * r; cy = y - H_ * 0.9 - math.sin(a) * R * 0.45 * r
        rr = R * rng.uniform(0.22, 0.38)
        sw = 4 * math.sin(t * 0.8 + j)
        setc(ctx, _jmix(_darken(JG_LEAF[j % 5], 0.85), night)); circle(ctx, cx + sw, cy + rr * 0.15, rr); ctx.fill()
        setc(ctx, _jmix(JG_LEAF[(j + 2) % 5], night)); circle(ctx, cx + sw - rr * 0.1, cy, rr * 0.88); ctx.fill()
        setc(ctx, _jmix('#7FA45A', night), 0.25); circle(ctx, cx + sw - rr * 0.35, cy - rr * 0.35, rr * 0.4); ctx.fill()

def tower(ctx, x, y, k, floors=15, a=1.0, col='#BFD8FF'):
    """a ghost outline of a building, 3 m per floor, drawn to scale (base centre at x, y)"""
    if a <= 0.01:
        return
    fh = 300 * k
    w = 1200 * k
    H_ = fh * floors
    ctx.save()
    setc(ctx, col, 0.14 * a); ctx.rectangle(x - w / 2, y - H_, w, H_); ctx.fill()
    setc(ctx, col, 0.9 * a); ctx.set_line_width(4); ctx.rectangle(x - w / 2, y - H_, w, H_); ctx.stroke()
    ctx.set_line_width(2)
    for f in range(1, floors):
        setc(ctx, col, 0.45 * a); ctx.move_to(x - w / 2, y - f * fh); ctx.line_to(x + w / 2, y - f * fh); ctx.stroke()
    for f in range(floors):                                         # windows
        for c in range(4):
            setc(ctx, col, 0.35 * a); ctx.rectangle(x - w / 2 + w * (0.08 + c * 0.23), y - (f + 1) * fh + fh * 0.25, w * 0.14, fh * 0.45); ctx.fill()
    ctx.restore()

def canopy_aerial(ctx, t, pan=0.0, river=True, night=0.0, horizon=520):
    """from high above: a sea of tree crowns to the horizon, mist, a brown river snaking through"""
    g = cairo.LinearGradient(0, 0, 0, horizon + 60)
    g.add_color_stop_rgba(0, *_jmix('#9DB4C4', night)); g.add_color_stop_rgba(1, *_jmix('#E2E6D2', night))
    ctx.rectangle(-1000, -1000, W + 2000, horizon + 1100); ctx.set_source(g); ctx.fill()
    glow(ctx, 260, horizon - 300, 500, '#FFF6D8', 0.4 * (1 - night))
    g = cairo.LinearGradient(0, horizon, 0, H + 600)
    g.add_color_stop_rgba(0, *_jmix('#7C9474', night)); g.add_color_stop_rgba(1, *_jmix('#1C3A1E', night))
    ctx.rectangle(-1000, horizon, W + 2000, H + 1600); ctx.set_source(g); ctx.fill()
    rng = np.random.default_rng(77)
    rows = 34
    for r in range(rows):                                          # far rows first
        u = r / (rows - 1)
        yy = horizon + (u ** 1.8) * (H + 500 - horizon)
        rr = lerp(10, 170, u ** 1.5)
        fogk = (1 - u) ** 1.6
        n = int(W / (rr * 1.3)) + 6
        off = rng.uniform(0, rr * 1.4) - (pan * (0.2 + u)) % (rr * 1.4)
        for j in range(n):
            x = -rr * 2 + j * rr * 1.4 + off + rng.uniform(-rr * 0.3, rr * 0.3)
            y = yy + rng.uniform(-rr * 0.3, rr * 0.3)
            base = _mixc(JG_LEAF[int(rng.integers(1, 5))], '#B8C4B0', fogk * 0.85)
            setc(ctx, _jmix(_darken(base, 0.7), night)); circle(ctx, x, y + rr * 0.18, rr); ctx.fill()
            setc(ctx, _jmix(base, night)); circle(ctx, x - rr * 0.06, y, rr * 0.9); ctx.fill()
            setc(ctx, _jmix(_mixc('#9CC27A', '#D6DCC8', fogk), night), 0.35); circle(ctx, x - rr * 0.35, y - rr * 0.35, rr * 0.38); ctx.fill()
        if river and abs(r - 20) < 0.5:
            pass
    if river:                                                      # a meandering brown river on top of the crowns' gaps
        ctx.save()
        pts = []
        for j in range(60):
            u = j / 59
            yy = horizon + (u ** 1.8) * (H + 500 - horizon)
            wid = lerp(2, 85, u ** 1.5)
            xx = 540 + math.sin(u * 7.0 + 0.6) * lerp(60, 420, u) - pan * (0.2 + u) * 0.3
            pts.append((xx, yy, wid))
        ctx.move_to(pts[0][0] - pts[0][2], pts[0][1])
        for (xx, yy, wid) in pts:
            ctx.line_to(xx - wid, yy)
        for (xx, yy, wid) in reversed(pts):
            ctx.line_to(xx + wid, yy)
        ctx.close_path()
        g = cairo.LinearGradient(0, horizon, 0, H)
        g.add_color_stop_rgba(0, *_jmix('#B8BCB4', night)); g.add_color_stop_rgba(0.25, *_jmix('#8A7A5C', night)); g.add_color_stop_rgba(1, *_jmix('#5A4428', night))
        ctx.set_source_rgba(*_jmix('#14240F', night)); ctx.set_line_width(14); ctx.stroke_preserve()
        ctx.set_source(g); ctx.fill()
        for j in range(4, 58, 2):                                  # sky glints on the moving water
            xx, yy, wid = pts[j]
            ph = (t * 0.6 + j * 0.37) % 1.0
            setc(ctx, '#EEF2F0', 0.45 * math.sin(math.pi * ph) * (1 - night))
            ctx.rectangle(xx - wid * 0.5 + wid * 0.6 * math.sin(j), yy, wid * 0.5, max(1.5, wid * 0.06)); ctx.fill()
        ctx.restore()
    for k in range(5):                                             # drifting mist banks
        y = horizon + 60 + k * 170
        x = ((k * 400 + t * 12) % 2000) - 500
        setc(ctx, '#F2F2EA', 0.16 * (1 - night)); ellipse(ctx, x, y, 520, 40 + 10 * k); ctx.fill()

# ---------------------------------------------------------------- Amazon animals (generic, drawn to scale where used)
def poison_frog(ctx, x, y, s, col='#2E8BFF', spots='#0A0A12', blink=0.0):
    """a small poison-dart frog sitting at (x, y) (feet), side-front view; s=1 -> ~120 px long"""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    setc(ctx, '#000000', 0.3); ellipse(ctx, 0, 4, 64, 10); ctx.fill()
    setc(ctx, _darken(col, 0.75))
    ellipse(ctx, -36, -10, 26, 14); ctx.fill(); ellipse(ctx, 34, -8, 22, 12); ctx.fill()        # back legs folded
    g = cairo.RadialGradient(-10, -50, 5, 0, -30, 70)
    c = _col(col); g.add_color_stop_rgba(0, min(1, c[0] * 1.5), min(1, c[1] * 1.5), min(1, c[2] * 1.5), 1); g.add_color_stop_rgba(1, c[0] * 0.7, c[1] * 0.7, c[2] * 0.7, 1)
    ellipse(ctx, 0, -32, 56, 32); ctx.set_source(g); ctx.fill()
    setc(ctx, spots)
    for (sx, sy, r) in ((-20, -44, 8), (6, -50, 6), (22, -34, 7), (-30, -26, 5), (0, -28, 5), (34, -46, 4)):
        circle(ctx, sx, sy, r); ctx.fill()
    for ex in (30, 48):                                          # eyes on the head (head to the right)
        setc(ctx, '#0A0A0A'); circle(ctx, ex, -56, 10); ctx.fill()
        setc(ctx, '#FFFFFF', 0.7 * (1 - blink)); circle(ctx, ex + 3, -60, 3); ctx.fill()
    setc(ctx, _darken(col, 0.8)); ctx.set_line_width(8); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(30, -16); ctx.line_to(40, 0); ctx.stroke(); ctx.move_to(-6, -14); ctx.line_to(-2, 0); ctx.stroke()
    ctx.restore()

def morpho(ctx, x, y, s, t, col='#2FA8FF'):
    """a bright blue butterfly flapping at (x, y)"""
    f = 0.25 + 0.75 * abs(math.sin(t * 9))
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    for sd in (-1, 1):
        ctx.save(); ctx.scale(sd * f, 1)
        g = cairo.RadialGradient(20, -10, 4, 30, -10, 70)
        g.add_color_stop_rgba(0, 0.6, 0.95, 1, 1); g.add_color_stop_rgba(0.7, *hexc(col)); g.add_color_stop_rgba(1, 0.05, 0.1, 0.2, 1)
        ctx.move_to(0, 0); ctx.curve_to(30, -70, 80, -60, 70, -10); ctx.curve_to(66, 10, 30, 10, 0, 0); ctx.set_source(g); ctx.fill()
        ctx.move_to(0, 4); ctx.curve_to(20, 20, 50, 40, 40, 56); ctx.curve_to(20, 60, 6, 30, 0, 4); ctx.set_source(g); ctx.fill()
        ctx.restore()
    setc(ctx, '#121212'); ellipse(ctx, 0, 10, 5, 26); ctx.fill()
    ctx.restore()

def toucan(ctx, x, y, s, facing=1, t=0.0):
    """a generic toucan-like bird perched with its feet at (x, y)"""
    ctx.save(); ctx.translate(x, y); ctx.scale(s * facing, s)
    bob = 3 * math.sin(t * 2)
    setc(ctx, '#0E0E10'); ellipse(ctx, 0, -70 + bob, 36, 60); ctx.fill()                       # body
    poly(ctx, [(-18, -20 + bob), (-40, 40), (-10, 40), (10, -20 + bob)]); ctx.fill()            # tail
    setc(ctx, '#F4E9C8'); ellipse(ctx, 14, -110 + bob, 24, 22); ctx.fill()                      # throat
    setc(ctx, '#0E0E10'); circle(ctx, 4, -132 + bob, 24); ctx.fill()                            # head
    g = cairo.LinearGradient(20, 0, 120, 0)
    g.add_color_stop_rgba(0, *hexc('#FFB020')); g.add_color_stop_rgba(0.75, *hexc('#FF7A1A')); g.add_color_stop_rgba(1, *hexc('#1A1A1A'))
    ctx.move_to(18, -146 + bob); ctx.curve_to(70, -150 + bob, 110, -134 + bob, 118, -118 + bob); ctx.curve_to(90, -116 + bob, 50, -118 + bob, 18, -122 + bob)
    ctx.close_path(); ctx.set_source(g); ctx.fill()
    setc(ctx, '#7FE0FF'); circle(ctx, 8, -136 + bob, 8); ctx.fill(); setc(ctx, '#000000'); circle(ctx, 9, -136 + bob, 4); ctx.fill()
    setc(ctx, '#3A3A3A'); ctx.set_line_width(5); ctx.move_to(-6, -12); ctx.line_to(-6, 0); ctx.stroke(); ctx.move_to(8, -12); ctx.line_to(8, 0); ctx.stroke()
    ctx.restore()

def tree_snake(ctx, x, y, s, t=0.0, col='#3FA046'):
    """a green tree snake draped over a branch at (x, y): loops hang, head lifts and tongue flicks"""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    c = _col(col)
    def tube(pts, w):
        for lw, cc in ((w + 6, _darken(col, 0.55)), (w, col), (w * 0.35, (min(1, c[0] * 1.4), min(1, c[1] * 1.4), min(1, c[2] * 1.3), 1))):
            setc(ctx, cc); ctx.set_line_width(lw); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
            ctx.move_to(*pts[0])
            for p in pts[1:]:
                ctx.line_to(*p)
            ctx.stroke()
    pts = []
    for j in range(60):
        u = j / 59
        px = -220 + u * 380
        py = 60 * math.sin(u * math.pi * 3) * (1 - u * 0.4) + 20
        pts.append((px, py))
    tube(pts, 26)
    hx, hy = pts[-1][0] + 40, pts[-1][1] - 40 - 10 * math.sin(t * 1.5)
    tube([pts[-1], (pts[-1][0] + 20, pts[-1][1] - 20), (hx, hy)], 26)
    setc(ctx, col); ellipse(ctx, hx + 18, hy - 4, 30, 18); ctx.fill()
    setc(ctx, '#F5D020'); circle(ctx, hx + 26, hy - 10, 6); ctx.fill(); setc(ctx, '#000000'); ellipse(ctx, hx + 26, hy - 10, 1.8, 5); ctx.fill()
    if (t * 1.3) % 1 < 0.35:
        setc(ctx, '#C0303A'); ctx.set_line_width(3); ctx.move_to(hx + 46, hy); ctx.line_to(hx + 66, hy + 2); ctx.line_to(hx + 74, hy - 4); ctx.move_to(hx + 66, hy + 2); ctx.line_to(hx + 74, hy + 8); ctx.stroke()
    ctx.restore()

def monkey(ctx, x, y, s, t=0.0, col='#2A1E16'):
    """a monkey silhouette hanging by its tail from a branch point at (x, y)"""
    sw = 0.15 * math.sin(t * 1.4)
    ctx.save(); ctx.translate(x, y); ctx.rotate(sw); ctx.scale(s, s)
    setc(ctx, col); ctx.set_line_width(10); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(0, 0); ctx.curve_to(-30, 20, 20, 50, 0, 90); ctx.stroke()                    # tail
    ellipse(ctx, 0, 140, 34, 52); ctx.fill()                                                  # body (upside down)
    circle(ctx, 0, 210, 30); ctx.fill()                                                       # head
    for sd in (-1, 1):
        ctx.set_line_width(12)
        ctx.move_to(sd * 20, 110); ctx.curve_to(sd * 50, 90, sd * 60, 70, sd * 50, 50); ctx.stroke()       # legs up
        ctx.move_to(sd * 22, 170); ctx.curve_to(sd * 50, 200, sd * 50, 240, sd * 40, 262); ctx.stroke()   # arms down
    setc(ctx, '#C8A882'); ellipse(ctx, 0, 216, 18, 14); ctx.fill()
    setc(ctx, '#140E0A'); circle(ctx, -8, 212, 3.5); ctx.fill(); circle(ctx, 8, 212, 3.5); ctx.fill()
    ctx.restore()

def eyes_pair(ctx, x, y, r, col='#FFC84A', a=1.0, blink=0.0, slit=False):
    """two glowing eyes in the dark"""
    if a <= 0.01:
        return
    for dx in (-r * 1.6, r * 1.6):
        glow(ctx, x + dx, y, r * 4, col, 0.35 * a)
        setc(ctx, col, a); ellipse(ctx, x + dx, y, r, r * (1 - 0.95 * blink)); ctx.fill()
        if slit:
            setc(ctx, '#000000', a); ellipse(ctx, x + dx, y, r * 0.18, r * 0.8 * (1 - blink)); ctx.fill()

def electric_eel(ctx, x, y, k, t=0.0, facing=1, spark=0.0, col='#3A3A30', length=250):
    """an electric eel (Electrophorus) ~2.5 m long, swimming with a travelling wave along its long anal fin.
    (x, y) = head, k px per cm. spark 0..1 adds blue discharge arcs around the body."""
    L = length * k
    n = 50
    pts = []
    for j in range(n):
        u = j / (n - 1)
        px = x - facing * u * L
        py = y + math.sin(u * 6.0 - t * 6.0) * L * 0.035 * (0.3 + u)
        pts.append((px, py))
    def wid(u):
        return L * 0.055 * (1 - u ** 1.6) + L * 0.006
    # fin ribbon underneath (the whole belly), rippling
    ctx.save()
    setc(ctx, _darken(col, 1.3), 0.8)
    ctx.move_to(*pts[3])
    for j in range(3, n):
        u = j / (n - 1)
        ctx.line_to(pts[j][0], pts[j][1] + wid(u) + L * 0.018 * (1 + math.sin(u * 30 - t * 14)))
    for j in range(n - 1, 2, -1):
        ctx.line_to(pts[j][0], pts[j][1])
    ctx.close_path(); ctx.fill()
    # body outline
    top = [(px, py - wid(j / (n - 1))) for j, (px, py) in enumerate(pts)]
    bot = [(px, py + wid(j / (n - 1))) for j, (px, py) in enumerate(pts)]
    ctx.move_to(*top[0])
    for p in top[1:]:
        ctx.line_to(*p)
    for p in reversed(bot):
        ctx.line_to(*p)
    ctx.close_path()
    g = cairo.LinearGradient(0, y - L * 0.06, 0, y + L * 0.06)
    c = _col(col)
    g.add_color_stop_rgba(0, c[0] * 0.6, c[1] * 0.6, c[2] * 0.6, 1); g.add_color_stop_rgba(0.6, *c); g.add_color_stop_rgba(1, min(1, c[0] * 1.6 + 0.15), min(1, c[1] * 1.4 + 0.1), c[2], 1)
    ctx.set_source(g); ctx.fill()
    # head: flat, wide mouth, tiny eye
    hx, hy = pts[0]
    setc(ctx, _darken(col, 0.8)); ellipse(ctx, hx - facing * L * 0.02, hy, L * 0.05, L * 0.05); ctx.fill()
    setc(ctx, '#151510'); ctx.set_line_width(max(1.5, L * 0.004))
    ctx.move_to(hx + facing * L * 0.025, hy + L * 0.012); ctx.line_to(hx - facing * L * 0.02, hy + L * 0.018); ctx.stroke()
    setc(ctx, '#0A0A08'); circle(ctx, hx - facing * L * 0.005, hy - L * 0.018, max(1.5, L * 0.006)); ctx.fill()
    # spots along the side
    for j in range(6, n - 4, 4):
        setc(ctx, '#6A5A3A', 0.35); circle(ctx, pts[j][0], pts[j][1] + wid(j / (n - 1)) * 0.3, wid(j / (n - 1)) * 0.25); ctx.fill()
    if spark > 0:
        rng = np.random.default_rng(int(t * 30))
        glow(ctx, pts[n // 3][0], pts[n // 3][1], L * 0.7, '#7FD8FF', 0.45 * spark)
        for a in range(10):
            j0 = int(rng.integers(0, n - 1))
            px, py = pts[j0]
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            for lw, cc, al in ((10, '#4FB8FF', 0.35), (3, '#E8FBFF', 1.0)):
                setc(ctx, cc, al * spark); ctx.set_line_width(lw)
                ctx.move_to(px, py)
                cx, cy = px, py
                ang = rng.uniform(0, 2 * math.pi)
                for seg in range(6):
                    ang += rng.uniform(-0.9, 0.9)
                    stp = L * rng.uniform(0.03, 0.07)
                    cx += math.cos(ang) * stp; cy += math.sin(ang) * stp
                    ctx.line_to(cx, cy)
                ctx.stroke()
    ctx.restore()


# ================================================================ Antarctica ("What If You Woke Up in Antarctica?")
# Flat white plateau under a low sun (light from the left, rim (-5, -3)), wind-carved sastrugi in perspective,
# blowing snow, polar night with stars, thermometer, generic research station, emperor penguins (side view in cm,
# 115 cm tall; top-down for packing), huddle, ghost skyscraper (828 m), breath puffs and frost.
AN_SKY = ('#6A88AC', '#D6E1EB')          # day: top, horizon
AN_NIGHT_SKY = ('#060C1C', '#1C2E4C')
AN_ICE = ('#F2F6FA', '#C9D7E4')          # snow near horizon (lit), near camera (shaded)
AN_SHADE = '#9FB3C8'
AN_RNG = np.random.default_rng(1983)
AN_SAS = [(float(AN_RNG.uniform(-3000, 3000)), float(AN_RNG.uniform(1.2, 30)), float(AN_RNG.uniform(0.6, 1.6)),
           float(AN_RNG.uniform(-0.15, 0.15))) for _ in range(150)]
AN_STARS = [(float(AN_RNG.uniform(0, 1080)), float(AN_RNG.uniform(0, 1)), float(AN_RNG.uniform(0.6, 2.4)),
             float(AN_RNG.uniform(0, 6.28))) for _ in range(160)]
AN_FLAKES = AN_RNG.uniform(0, 1, (220, 4))

def _an(c_day, c_night, night):
    return _mixc(c_day, c_night, night)

def ice_plain(ctx, t, pan=0.0, night=0.0, horizon=1000, sun=1.0, aurora=0.0, sas=1.0, ridge=True, drift=0.0):
    """the endless flat ice sheet: sky, low sun (day) or stars (night), faint ice rise on the horizon,
    perspective sastrugi (wind ridges) sliding with `pan` (world px at the nearest row), ground drift"""
    g = cairo.LinearGradient(0, -400, 0, horizon)
    g.add_color_stop_rgba(0, *_an(AN_SKY[0], AN_NIGHT_SKY[0], night)); g.add_color_stop_rgba(1, *_an(AN_SKY[1], AN_NIGHT_SKY[1], night))
    ctx.rectangle(-3000, -3000, 7000, horizon + 3000); ctx.set_source(g); ctx.fill()
    if night > 0.3:
        for (sx, sy, r, ph) in AN_STARS:
            a = (night - 0.3) / 0.7 * (0.5 + 0.5 * math.sin(t * 1.3 + ph))
            setc(ctx, '#FFFFFF', 0.8 * a); circle(ctx, sx, -300 + sy * (horizon + 200), r); ctx.fill()
    if aurora > 0:                                                  # curtains: vertical rays hanging from a wavy hem
        for j in range(2):
            for k in range(0, 1200, 10):
                x = k - 60
                hem = horizon - 420 + j * 150 + 70 * math.sin(x * 0.006 + t * 0.35 + j * 2.1) + 25 * math.sin(x * 0.021 + t * 0.8)
                ln = 260 + 120 * math.sin(x * 0.013 + j + t * 0.2)
                br = (0.55 + 0.45 * math.sin(x * 0.05 + t * 1.1 + j)) * aurora
                g2 = cairo.LinearGradient(0, hem - ln, 0, hem + 30)
                g2.add_color_stop_rgba(0, 0.45, 0.4, 1.0, 0); g2.add_color_stop_rgba(0.7, 0.3, 1.0, 0.6, 0.16 * br)
                g2.add_color_stop_rgba(0.9, 0.5, 1.0, 0.75, 0.28 * br); g2.add_color_stop_rgba(1, 0.3, 1.0, 0.6, 0)
                ctx.rectangle(x, hem - ln, 11, ln + 30); ctx.set_source(g2); ctx.fill()
    if sun > 0 and night < 0.8:
        sx = 230 - pan * 0.02
        glow(ctx, sx, horizon - 70, 420, '#FFF1D6', 0.42 * sun * (1 - night))
        glow(ctx, sx, horizon - 70, 120, '#FFFFFF', 0.8 * sun * (1 - night))
    if ridge:                                                       # a barely-there ice rise far away
        setc(ctx, _an('#C8D4E0', '#2A3C58', night), 0.8)
        ctx.move_to(-400, horizon)
        for k in range(30):
            x = -400 + k * 70
            ctx.line_to(x, horizon - 10 - 8 * math.sin(k * 0.6 + pan * 0.0005) - 6 * math.sin(k * 1.7))
        ctx.line_to(1500, horizon); ctx.close_path(); ctx.fill()
    g = cairo.LinearGradient(0, horizon, 0, H + 200)
    g.add_color_stop_rgba(0, *_an(AN_ICE[0], '#4A5E7C', night)); g.add_color_stop_rgba(1, *_an(AN_ICE[1], '#22324C', night))
    ctx.rectangle(-3000, horizon, 7000, H + 3000); ctx.set_source(g); ctx.fill()
    # sastrugi: long, low wind-carved ridges; lit face toward the sun (left), blue shadow falling right; far rows first
    if sas > 0:
        shc = _an('#8EA6C2', '#14223A', night); lit = _an('#FFFFFF', '#7088A8', night)
        for (wx, z, w, sk) in sorted(AN_SAS, key=lambda s: -s[1]):
            y = horizon + 900 / z
            if y > H + 200:
                continue
            s = 1.0 / z
            x = W / 2 + ((wx - pan) * s) % (6000 * s) - 3000 * s
            L = 600 * w * s; hgt = 20 * w * s
            ctx.save(); ctx.translate(x, y); ctx.rotate(sk * 0.15)
            ctx.move_to(-L * 0.45, 0); ctx.curve_to(-L * 0.1, -hgt * 0.4, L * 0.25, hgt * 0.3, L * 0.6, hgt * 0.9)
            ctx.curve_to(L * 0.2, hgt * 1.6, -L * 0.2, hgt * 1.0, -L * 0.45, 0); ctx.close_path()
            setc(ctx, shc, 0.45 * sas); ctx.fill()
            ctx.move_to(-L / 2, 0); ctx.curve_to(-L * 0.3, -hgt * 1.3, L * 0.1, -hgt * 1.5, L * 0.42, -hgt * 0.2)
            ctx.curve_to(L * 0.1, -hgt * 0.1, -L * 0.2, hgt * 0.1, -L / 2, 0); ctx.close_path()
            setc(ctx, lit, 0.9 * sas); ctx.fill()
            ctx.restore()
        for k in range(40):                                         # faint wind streaks combed across the surface
            z = 1.5 + (k * 7.3) % 28
            y = horizon + 900 / z
            if y > H + 100:
                continue
            s = 1.0 / z
            x = W / 2 + ((k * 977 - pan) * s) % (5000 * s) - 2500 * s
            setc(ctx, shc, 0.18 * sas); ctx.set_line_width(max(1, 6 * s))
            ctx.move_to(x - 900 * s, y); ctx.line_to(x + 900 * s, y + 20 * s); ctx.stroke()
    # horizon haze
    g = cairo.LinearGradient(0, horizon - 120, 0, horizon + 140)
    hz = _an('#EEF3F8', '#30466A', night)
    g.add_color_stop_rgba(0, hz[0], hz[1], hz[2], 0); g.add_color_stop_rgba(0.5, hz[0], hz[1], hz[2], 0.7); g.add_color_stop_rgba(1, hz[0], hz[1], hz[2], 0)
    ctx.rectangle(-3000, horizon - 120, 7000, 260); ctx.set_source(g); ctx.fill()
    if drift > 0:                                                   # snow snaking low across the surface
        for k in range(26):
            yy = horizon + 40 + (k * 97) % (H - horizon)
            sp = 300 + (k % 5) * 120
            xx = ((k * 331 + t * sp * drift) % 1800) - 400
            ln = 260 + (yy - horizon) * 0.5
            g3 = cairo.LinearGradient(xx, 0, xx + ln, 0)
            g3.add_color_stop_rgba(0, 1, 1, 1, 0); g3.add_color_stop_rgba(0.5, 1, 1, 1, 0.35 * drift); g3.add_color_stop_rgba(1, 1, 1, 1, 0)
            ctx.rectangle(xx, yy - 6, ln, 10 + (yy - horizon) * 0.02); ctx.set_source(g3); ctx.fill()

def blizzard(ctx, t, amount=1.0, speed=1.0, night=0.0, angle=0.12, seed=0):
    """horizontal blowing snow: streaked flakes + rolling white-out bands. amount 0..1.5"""
    if amount <= 0:
        return
    col = '#FFFFFF' if night < 0.5 else '#D8E4F4'
    for j, (u, v, r, sp) in enumerate(AN_FLAKES[: int(220 * min(1, amount))]):
        vx = (900 + 1500 * sp) * speed
        x = ((u * 1600 + t * vx + seed * 97) % 1700) - 300
        y = (v * 2100 + x * angle) % 2100 - 90
        ln = (18 + 60 * sp) * speed * min(1.5, amount)
        rr = 1.5 + 3.5 * r
        setc(ctx, col, (0.35 + 0.5 * r) * min(1, amount))
        ctx.set_line_width(rr); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(x, y); ctx.line_to(x - ln, y - ln * angle); ctx.stroke()
    for k in range(4):                                              # white-out bands
        x = ((k * 520 + t * 700 * speed) % 2400) - 900
        y = 300 + k * 430
        g = cairo.RadialGradient(x, y, 0, x, y, 600)
        c = hexc('#F4F8FC' if night < 0.5 else '#9DB0CC')
        g.add_color_stop_rgba(0, c[0], c[1], c[2], 0.22 * min(1.2, amount)); g.add_color_stop_rgba(1, c[0], c[1], c[2], 0)
        ctx.save(); ctx.translate(x, y); ctx.scale(2.2, 0.6); ctx.translate(-x, -y)
        ctx.arc(x, y, 600, 0, 2 * math.pi); ctx.set_source(g); ctx.fill(); ctx.restore()

def thermometer(ctx, x, y, h, val, vmin=-100.0, vmax=40.0, a=1.0, step=20, frost=0.0):
    """a big glass thermometer, bulb centre at (x, y), tube height h. Liquid shows `val` degrees C."""
    if a <= 0.01:
        return
    tw = h * 0.085; br = tw * 1.35
    top = y - br - h
    ctx.save()
    ctx.push_group()
    setc(ctx, '#0B1320', 0.55); rrect(ctx, x - tw / 2 - 14, top - 14, tw + 28, h + br + 14, (tw + 28) / 2); ctx.fill()
    circle(ctx, x, y, br + 14); ctx.fill()
    setc(ctx, '#E9F2FA', 0.92); rrect(ctx, x - tw / 2, top, tw, h + br, tw / 2); ctx.fill(); circle(ctx, x, y, br); ctx.fill()
    f = clamp((val - vmin) / (vmax - vmin))
    ly = y - br - h * f
    liq = '#E63946' if val > 0 else '#3FA9F5'
    setc(ctx, liq); rrect(ctx, x - tw * 0.28, ly, tw * 0.56, y - ly, tw * 0.28); ctx.fill(); circle(ctx, x, y, br * 0.78); ctx.fill()
    setc(ctx, '#FFFFFF', 0.55); rrect(ctx, x - tw * 0.36, top + tw * 0.3, tw * 0.14, h * 0.9, tw * 0.07); ctx.fill()
    ctx.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(h * 0.042)
    v = vmin
    while v <= vmax + 0.01:
        ty = y - br - h * (v - vmin) / (vmax - vmin)
        setc(ctx, '#FFFFFF', 0.95); ctx.set_line_width(4)
        ctx.move_to(x + tw / 2 + 8, ty); ctx.line_to(x + tw / 2 + 34, ty); ctx.stroke()
        s_ = ('%d' % v).replace('-', '−')
        ctx.move_to(x + tw / 2 + 44, ty + h * 0.014); ctx.text_path(s_)
        setc(ctx, '#000000', 0.7); ctx.set_line_width(6); ctx.stroke_preserve(); setc(ctx, '#FFFFFF'); ctx.fill()
        v += step
    if frost > 0:
        rng = np.random.default_rng(7)
        for _ in range(int(60 * frost)):
            fx = x + rng.uniform(-tw * 0.7, tw * 0.7); fy = rng.uniform(top, y + br)
            setc(ctx, '#FFFFFF', 0.7); circle(ctx, fx, fy, rng.uniform(2, 7)); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)
    ctx.restore()

def frost_edges(ctx, k, seed=3, col='#E6F4FF'):
    """ice crystals growing in from the frame edges (k 0..1)"""
    if k <= 0:
        return
    g = cairo.RadialGradient(W / 2, H / 2, H * 0.25, W / 2, H / 2, H * 0.7)
    c = hexc(col)
    g.add_color_stop_rgba(0, c[0], c[1], c[2], 0); g.add_color_stop_rgba(1, c[0], c[1], c[2], 0.55 * k)
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()
    rng = np.random.default_rng(seed)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    def branch(x, y, ang, L, depth):
        if depth == 0 or L < 6:
            return
        x2, y2 = x + math.cos(ang) * L, y + math.sin(ang) * L
        setc(ctx, '#FFFFFF', 0.75); ctx.set_line_width(max(1.2, depth * 1.1)); ctx.move_to(x, y); ctx.line_to(x2, y2); ctx.stroke()
        for sgn in (-1, 1):
            branch(lerp(x, x2, 0.5), lerp(y, y2, 0.5), ang + sgn * 1.0, L * 0.45, depth - 1)
        branch(x2, y2, ang + rng.uniform(-0.3, 0.3), L * 0.7, depth - 1)
    for _ in range(18):
        side = rng.integers(0, 4)
        if side == 0:
            x, y, ang = rng.uniform(0, W), 0, math.pi / 2
        elif side == 1:
            x, y, ang = rng.uniform(0, W), H, -math.pi / 2
        elif side == 2:
            x, y, ang = 0, rng.uniform(0, H), 0
        else:
            x, y, ang = W, rng.uniform(0, H), math.pi
        branch(x, y, ang + rng.uniform(-0.5, 0.5), rng.uniform(80, 200) * k, 5)

def research_station(ctx, x, y, s, a=1.0):
    """a generic polar station: red modules on stilts, a mast, lit windows (base centre x, y)"""
    if a <= 0.01:
        return
    ctx.save(); ctx.push_group()
    setc(ctx, '#3A3F48')
    for dx in (-200, -110, 60, 150, 240):
        ctx.rectangle(x + dx * s, y - 70 * s, 12 * s, 70 * s); ctx.fill()
    for (mx, mw, mh, col) in ((-240, 250, 90, '#C8382E'), (20, 260, 110, '#D94A2E'), (-40, 80, 60, '#E7E2D6')):
        setc(ctx, col); rrect(ctx, x + mx * s, y - (70 + mh) * s, mw * s, mh * s, 10 * s); ctx.fill()
        setc(ctx, '#FFFFFF', 0.6); ctx.rectangle(x + mx * s, y - (70 + mh) * s, mw * s, 6 * s); ctx.fill()
        for wj in range(int(mw // 50)):
            setc(ctx, '#FFE7A0'); ctx.rectangle(x + (mx + 18 + wj * 50) * s, y - (70 + mh * 0.7) * s, 24 * s, 18 * s); ctx.fill()
    setc(ctx, '#3A3F48'); ctx.set_line_width(5 * s)
    ctx.move_to(x + 210 * s, y - 180 * s); ctx.line_to(x + 210 * s, y - 330 * s); ctx.stroke()
    ctx.move_to(x + 190 * s, y - 300 * s); ctx.line_to(x + 230 * s, y - 300 * s); ctx.stroke()
    setc(ctx, '#FF4040'); circle(ctx, x + 210 * s, y - 334 * s, 6 * s); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

PENG_BLACK, PENG_BACK2 = '#14161C', '#2A2F3A'

def emperor(ctx, x, y, k, facing=1, t=0.0, head=0.0, night=0.0, sway=0.0, seed=0, eye=True):
    """an emperor penguin, side view, feet at (x, y), ~115 cm tall at k px/cm.
    head: -1 bill down .. +1 bill up (tilts the head); sway: small rocking."""
    ctx.save(); ctx.translate(x, y); ctx.scale(k * facing, k)
    ctx.rotate(0.03 * sway * math.sin(t * 1.4 + seed))
    dk = lambda c: _mixc(c, '#0A1020', 0.55 * night)
    # feet
    setc(ctx, dk('#2A2A2E')); ellipse(ctx, 4, -1.5, 7, 2.2); ctx.fill(); ellipse(ctx, 12, -1, 6, 2); ctx.fill()
    # body outline (head included), clipped fills
    def body():
        ctx.move_to(-3, -4)
        ctx.curve_to(14, -4, 23, -20, 23, -46)
        ctx.curve_to(23, -70, 17, -86, 13, -96)
        ctx.curve_to(14, -102, 14, -108, 10, -112)
        ctx.curve_to(6, -116, -3, -116, -7, -111)
        ctx.curve_to(-10, -106, -10, -98, -12, -92)
        ctx.curve_to(-19, -76, -22, -58, -22, -40)
        ctx.curve_to(-22, -22, -20, -10, -14, -6)
        ctx.line_to(-21, -3); ctx.line_to(-9, -3); ctx.close_path()
    body()
    ctx.save(); ctx.clip()
    setc(ctx, dk(PENG_BLACK)); ctx.rectangle(-40, -130, 80, 130); ctx.fill()
    # white belly band down the front
    g = cairo.LinearGradient(-5, 0, 25, 0)
    g.add_color_stop_rgba(0, *dk('#C9D2DC')); g.add_color_stop_rgba(0.5, *dk('#F7F8FA')); g.add_color_stop_rgba(1, *dk('#D8DEE6'))
    ctx.move_to(12, -98); ctx.curve_to(6, -90, 3, -72, 4, -50); ctx.curve_to(5, -28, 6, -12, 8, -3)
    ctx.line_to(40, -3); ctx.line_to(40, -98); ctx.close_path(); ctx.set_source(g); ctx.fill()
    # pale yellow upper breast
    g2 = cairo.LinearGradient(0, -100, 0, -70)
    g2.add_color_stop_rgba(0, *dk('#F3D27A')); g2.add_color_stop_rgba(1, 0.97, 0.97, 0.98, 0)
    ctx.rectangle(5, -100, 30, 32); ctx.set_source(g2); ctx.fill()
    # back sheen
    setc(ctx, dk(PENG_BACK2), 0.6); ellipse(ctx, -14, -60, 5, 30); ctx.fill()
    ctx.restore()
    # head tilt group: ear patch, eye, bill
    ctx.save(); ctx.translate(2, -104); ctx.rotate(-0.25 * head); ctx.translate(-2, 104)
    g3 = cairo.LinearGradient(0, -108, 0, -88)
    g3.add_color_stop_rgba(0, *dk('#F5A623')); g3.add_color_stop_rgba(1, *dk('#F8E08A'))
    ctx.move_to(-1, -106); ctx.curve_to(4, -108, 6, -101, 7, -94); ctx.curve_to(7, -90, 4, -89, 3, -92)
    ctx.curve_to(1, -97, -2, -101, -1, -106); ctx.close_path(); ctx.set_source(g3); ctx.fill()
    if eye:
        setc(ctx, '#05060A'); circle(ctx, 7, -107.5, 1.6); ctx.fill()
        setc(ctx, '#FFFFFF', 0.8); circle(ctx, 7.5, -108, 0.5); ctx.fill()
    setc(ctx, dk('#0E0F13'))
    ctx.move_to(11, -108.5); ctx.curve_to(20, -108, 30, -105, 36, -100.5); ctx.curve_to(30, -101.5, 20, -102.5, 12, -103); ctx.close_path(); ctx.fill()
    setc(ctx, dk('#F08A5D'))
    ctx.move_to(14, -103.4); ctx.curve_to(20, -103.2, 27, -102.2, 31, -101.2); ctx.curve_to(26, -100.8, 19, -101.2, 14, -101.6); ctx.close_path(); ctx.fill()
    ctx.restore()
    # flipper
    setc(ctx, dk('#1C2028'))
    ctx.move_to(-8, -82); ctx.curve_to(-3, -66, -1, -50, -4, -36); ctx.curve_to(-9, -46, -13, -64, -13, -80); ctx.close_path(); ctx.fill()
    setc(ctx, dk('#3A404C'), 0.7); ctx.set_line_width(0.8)
    ctx.move_to(-8, -82); ctx.curve_to(-3, -66, -1, -50, -4, -36); ctx.stroke()
    ctx.restore()

def emperor_top(ctx, x, y, s, ang=0.0, night=0.0):
    """an emperor penguin seen from straight above (s = px per cm), facing `ang`"""
    dk = lambda c: _mixc(c, '#0A1020', 0.55 * night)
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    setc(ctx, '#000000', 0.25); ellipse(ctx, 3, 3, 21, 16); ctx.fill()
    setc(ctx, dk('#F2F4F6')); ellipse(ctx, 4, 0, 19, 15); ctx.fill()          # belly edge seen from above
    setc(ctx, dk(PENG_BLACK)); ellipse(ctx, -2, 0, 18, 14); ctx.fill()       # back
    setc(ctx, dk('#1C2028')); ellipse(ctx, -3, -14, 9, 3); ctx.fill(); ellipse(ctx, -3, 14, 9, 3); ctx.fill()   # flippers
    setc(ctx, dk(PENG_BLACK)); circle(ctx, 12, 0, 8); ctx.fill()             # head
    setc(ctx, dk('#F5A623')); ellipse(ctx, 10, -6.5, 4, 2); ctx.fill(); ellipse(ctx, 10, 6.5, 4, 2); ctx.fill()
    setc(ctx, dk('#0E0F13')); poly(ctx, [(18, -2), (29, 0), (18, 2)]); ctx.fill()
    setc(ctx, '#FFFFFF', 0.25); ellipse(ctx, -6, -4, 8, 4); ctx.fill()
    ctx.restore()

def skyscraper(ctx, x, y, k, a=1.0, col='#BFD8FF'):
    """a generic 828 m stepped supertall as a ghost outline (base centre x, y; k px per metre)"""
    if a <= 0.01:
        return
    tiers = [(0, 160), (160, 120), (300, 90), (430, 64), (540, 40), (640, 22), (730, 8)]
    ctx.save()
    pts_l, pts_r = [], []
    for j, (h0, w) in enumerate(tiers):
        h1 = tiers[j + 1][0] if j + 1 < len(tiers) else 828
        pts_l += [(x - w / 2 * k, y - h0 * k), (x - w / 2 * k, y - h1 * k)]
        pts_r += [(x + w / 2 * k, y - h0 * k), (x + w / 2 * k, y - h1 * k)]
    outline = pts_l + [(x, y - 828 * k)] + pts_r[::-1]
    poly(ctx, outline); setc(ctx, col, 0.16 * a); ctx.fill_preserve()
    setc(ctx, col, 0.95 * a); ctx.set_line_width(4); ctx.stroke()
    ctx.restore()

def breath(ctx, x, y, s, t, a=1.0, dirx=1.0, period=2.2):
    """a fog puff from the mouth every `period` seconds, drifting with the wind"""
    for j in range(3):
        u = ((t + j * 0.18) % period) / period
        if u > 0.6:
            continue
        v = u / 0.6
        px = x + dirx * v * 120 * s; py = y - v * 30 * s
        rr = (14 + 40 * v) * s
        g = cairo.RadialGradient(px, py, 0, px, py, rr)
        g.add_color_stop_rgba(0, 1, 1, 1, 0.45 * a * (1 - v)); g.add_color_stop_rgba(1, 1, 1, 1, 0)
        ctx.arc(px, py, rr, 0, 2 * math.pi); ctx.set_source(g); ctx.fill()

# ================================================================ Ancient Egypt (Old Kingdom, Giza, ~2560 BCE)
# Light: a high, harsh sun on the LEFT (lit faces left, shadows fall right). Sizes in centimetres where compared:
# a worker / you 1.70-1.75 m, a hauled limestone block ~1.2 m, a hippo ~1.5 m at the shoulder, ~4 m long,
# the Great Pyramid 230 m base x 146.6 m high (51.8 degree faces).
EG_SKY = ('#3D7CC4', '#F4DDB0')          # day: top, horizon
EG_DUSK = ('#3A2A58', '#FF9A52')
EG_SAND = ('#EBCB8F', '#C99657')         # far, near
EG_LIME = ('#EAD2A0', '#B48E5C')         # limestone lit / shaded
EG_RNG = np.random.default_rng(2560)
EG_DUNES = [[(float(EG_RNG.uniform(0, 6.28)), float(EG_RNG.uniform(500, 1100)), float(EG_RNG.uniform(20, 60))) for _ in range(3)]
            for _ in range(4)]
EG_RIPPLES = [(float(EG_RNG.uniform(-2000, 2000)), float(EG_RNG.uniform(0, 1)), float(EG_RNG.uniform(0.5, 1.4))) for _ in range(120)]

WORKER = dict(skin='#8A5634', hair='#14100C', hairstyle='short', jacket='#8A5634', jacket_dark='#784A2C', sleeve='#8A5634',
              pants='#8A5634', shoes='#6E4328', pack=None, hood=False)
WORKER2 = dict(WORKER, skin='#7A4A2C', jacket='#7A4A2C', jacket_dark='#683F25', sleeve='#7A4A2C', pants='#7A4A2C', shoes='#5E3A22')
WORKER3 = dict(WORKER, skin='#9A6440', jacket='#9A6440', jacket_dark='#865636', sleeve='#9A6440', pants='#9A6440', shoes='#7A4C2E')
KILT = '#F1E9D6'

def _ega(c_day, c_dusk, dusk):
    return _mixc(c_day, c_dusk, dusk)

def worker(ctx, x, fy, s, look=None, p=None, facing=1, kilt=KILT):
    """a pyramid worker: bare-chested, linen kilt to the knee, barefoot (engine character + kilt over the hips)"""
    look = look or WORKER
    p = dict(p or default_pose())
    pts = draw_character(ctx, x, fy, s, look, p, facing)
    hip_y = fy - 190 * s + p.get('bob', 0) * s
    lean = p.get('lean', 0) * (facing if facing else 0)
    ctx.save(); ctx.translate(x, hip_y); ctx.rotate(lean)
    tw = 128 * s
    lf, lb = p.get('leg_f', 0), p.get('leg_b', 0)
    spread = (abs(lf) + abs(lb)) * 0.5 if facing else 0
    w0, w1 = tw * 0.52, tw * (0.6 + 0.5 * spread)
    off = (math.sin(lf) + math.sin(lb)) * 0.5 * 40 * s * (facing if facing else 0)
    ctx.move_to(-w0, -26 * s); ctx.line_to(w0, -26 * s)
    ctx.line_to(w1 + off, 92 * s); ctx.curve_to(w1 * 0.3 + off, 100 * s, -w1 * 0.3 + off, 100 * s, -w1 + off, 92 * s); ctx.close_path()
    setc(ctx, kilt); ctx.fill_preserve()
    setc(ctx, '#000000', 0.12); ctx.set_line_width(2 * s); ctx.stroke()
    setc(ctx, '#C9BC9C'); ctx.rectangle(-w0, -26 * s, 2 * w0, 12 * s); ctx.fill()          # belt fold
    for j in range(3):                                                                      # pleats
        px = lerp(-w0, w0, (j + 1) / 4)
        setc(ctx, '#000000', 0.08); ctx.set_line_width(3 * s); ctx.move_to(px, -14 * s); ctx.line_to(px * 1.15 + off, 90 * s); ctx.stroke()
    ctx.restore()
    return pts

def tiny_person(ctx, x, y, h, phase=0.0, skin='#5A3A24', kilt='#EDE3CC', lean=0.0, facing=1, walk=True, arms=0.0):
    """a far-away worker silhouette, feet at (x, y), height h px"""
    ctx.save(); ctx.translate(x, y); ctx.rotate(lean * facing)
    sw = math.sin(phase) * 0.45 if walk else 0.0
    lw = max(1.0, h * 0.09)
    setc(ctx, skin); ctx.set_line_width(lw); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    hip = -h * 0.48
    for sg in (1, -1):
        ctx.move_to(0, hip); ctx.line_to(math.sin(sw * sg) * h * 0.48 * facing, hip + math.cos(sw * sg) * h * 0.48); ctx.stroke()
    ctx.move_to(0, hip); ctx.line_to(0, -h * 0.8); ctx.stroke()
    a = arms if arms else -sw
    ctx.move_to(0, -h * 0.76); ctx.line_to(math.sin(a + 0.3 * facing) * h * 0.32 * facing, -h * 0.76 + math.cos(a) * h * 0.32); ctx.stroke()
    circle(ctx, facing * h * 0.02, -h * 0.89, h * 0.09); ctx.fill()
    setc(ctx, kilt); poly(ctx, [(-h * 0.07, hip - h * 0.06), (h * 0.07, hip - h * 0.06), (h * 0.11, hip + h * 0.16), (-h * 0.11, hip + h * 0.16)]); ctx.fill()
    ctx.restore()

def pyramid(ctx, cx, by, w, built=1.0, dusk=0.0, ramp=True, t=0.0, crowd=True, courses=True, ridge=0.1, a=1.0):
    """a pyramid seen from a corner (51.8 degree faces): lit left face, shaded right face.
    built < 1 cuts it off at that fraction of the height (a flat working platform), with a mud-brick ramp."""
    if a <= 0.01:
        return
    h = w / 2 * 1.272
    hb = h * built
    top = by - hb
    rx = cx + w * ridge
    apx, apy = rx, by - h
    ctx.save(); ctx.push_group()
    ctx.save(); ctx.rectangle(cx - w, top, 2 * w, hb + 2); ctx.clip()
    lit = _ega(EG_LIME[0], '#E8A070', dusk); sh = _ega(EG_LIME[1], '#5A3A48', dusk)
    poly(ctx, [(cx - w / 2, by), (rx, by), (apx, apy)]); setc(ctx, lit); ctx.fill()
    poly(ctx, [(rx, by), (cx + w / 2, by), (apx, apy)]); setc(ctx, sh); ctx.fill()
    if courses and w > 200:
        n = int(clamp(w / 14, 20, 90))
        for j in range(1, n):
            y = by - h * j / n
            if y < top:
                break
            f = (by - y) / h
            xl = lerp(cx - w / 2, apx, f); xr = lerp(cx + w / 2, apx, f)
            setc(ctx, '#000000', 0.07); ctx.set_line_width(max(1, w / 600))
            ctx.move_to(xl, y); ctx.line_to(xr, y); ctx.stroke()
            if w > 700 and j % 2 == 0:                                       # vertical joints, staggered
                for q in range(1, 40):
                    xx = xl + (xr - xl) * (q + 0.5 * (j % 4 == 0)) / 40
                    ctx.move_to(xx, y); ctx.line_to(xx, y - h / n); ctx.stroke()
    ctx.restore()
    if built < 0.999:                                                          # working platform
        f = built
        xl = lerp(cx - w / 2, apx, f); xr = lerp(cx + w / 2, apx, f)
        setc(ctx, _ega('#F4E0B4', '#F0B080', dusk)); ctx.rectangle(xl, top - max(2, w / 300), xr - xl, max(2, w / 300) * 2); ctx.fill()
        if ramp:                                                               # straight mud-brick ramp up the lit face
            x0 = cx - w * 0.95
            rw = w * 0.07
            rcol = _ega('#B88A58', '#7A4A40', dusk)
            poly(ctx, [(x0, by), (x0 + rw * 1.6, by), (xl + rw * 1.3, top), (xl, top)]); setc(ctx, rcol); ctx.fill()
            setc(ctx, '#000000', 0.15); ctx.set_line_width(max(1, w / 500))
            for j in range(1, 12):
                u = j / 12
                ctx.move_to(lerp(x0, xl, u), lerp(by, top, u)); ctx.line_to(lerp(x0 + rw * 1.6, xl + rw * 1.3, u), lerp(by, top, u)); ctx.stroke()
            if crowd:                                                          # tiny haulers creeping up the ramp
                n = 9
                for j in range(n):
                    u = ((j / n) + t * 0.02) % 1.0
                    px = lerp(x0 + rw * 0.8, xl + rw * 0.65, u); py = lerp(by, top, u)
                    hh = max(3, w * 0.012)
                    for q in range(4):
                        tiny_person(ctx, px + (q - 2) * hh * 0.7, py - q * hh * 0.42, hh, phase=t * 6 + q, lean=0.3,
                                    skin=_ega('#4A2E1C', '#2A1A20', dusk))
                    setc(ctx, lit); ctx.rectangle(px - hh * 3, py - hh * 0.9 + hh * 1.2, hh * 1.2, hh * 0.9); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

def heat_shimmer(ctx, t, y0, y1, amp=4.0, freq=0.045, speed=7.0):
    """wobble rows of the already-drawn frame between y0 and y1 (hot air)"""
    surf = ctx.get_target(); surf.flush()
    a = np.ndarray((H, W, 4), dtype=np.uint8, buffer=surf.get_data())
    y0, y1 = int(clamp(y0, 0, H - 1)), int(clamp(y1, 0, H))
    for y in range(y0, y1, 2):
        f = math.sin(math.pi * (y - y0) / max(1, y1 - y0))
        d = int(round(amp * f * math.sin(y * freq + t * speed)))
        if d:
            a[y:y + 2] = np.roll(a[y:y + 2], d, axis=1)
    surf.mark_dirty()

def palm(ctx, x, y, h, t=0.0, dusk=0.0, seed=0, lean=0.0):
    """a date palm, base at (x, y), h px tall"""
    rng = np.random.default_rng(seed)
    tx, ty = x + lean * h, y - h
    trunk = _ega('#6B4A2C', '#2A1A1E', dusk); leaf = _ega('#3F6A2A', '#1E2418', dusk)
    ctx.save(); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    setc(ctx, trunk); ctx.set_line_width(h * 0.05)
    ctx.move_to(x, y); ctx.curve_to(x + lean * h * 0.2, y - h * 0.4, tx - lean * h * 0.1, ty + h * 0.3, tx, ty); ctx.stroke()
    for j in range(9):
        a = -math.pi / 2 + (j - 4) * 0.42 + 0.04 * math.sin(t * 1.3 + j + seed)
        L = h * rng.uniform(0.32, 0.45)
        ex, ey = tx + math.cos(a) * L, ty + math.sin(a) * L * 0.55 + L * 0.35 * abs(math.cos(a))
        setc(ctx, leaf); ctx.set_line_width(h * 0.012)
        ctx.move_to(tx, ty); ctx.curve_to(tx + math.cos(a) * L * 0.5, ty - L * 0.25, ex, ey - L * 0.2, ex, ey); ctx.stroke()
        for q in range(1, 9):
            u = q / 9
            px = lerp(tx, ex, u); py = lerp(ty - L * 0.15 * math.sin(u * math.pi), ey, u)
            ctx.set_line_width(h * 0.008)
            ctx.move_to(px, py); ctx.line_to(px + math.cos(a + 1.2) * L * 0.12 * (1 - u * 0.5), py + L * 0.12); ctx.stroke()
            ctx.move_to(px, py); ctx.line_to(px + math.cos(a - 1.2) * L * 0.12 * (1 - u * 0.5), py + L * 0.12); ctx.stroke()
    setc(ctx, _ega('#7A4A22', '#3A2018', dusk)); circle(ctx, tx, ty + h * 0.03, h * 0.03); ctx.fill()
    ctx.restore()

def papyrus(ctx, x, y, h, t=0.0, dusk=0.0, seed=0, n=7, a=1.0):
    """a clump of papyrus: tall stems with umbrella heads"""
    rng = np.random.default_rng(seed)
    stem = _ega('#4E7A34', '#1E2A18', dusk); head = _ega('#7FA848', '#2A3A1E', dusk)
    ctx.save(); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for j in range(n):
        hh = h * rng.uniform(0.7, 1.0)
        bx = x + rng.uniform(-0.12, 0.12) * h
        tip_x = bx + rng.uniform(-0.15, 0.15) * h + 0.02 * h * math.sin(t * 1.5 + j + seed)
        tip_y = y - hh
        setc(ctx, stem, a); ctx.set_line_width(max(1.5, h * 0.012))
        ctx.move_to(bx, y); ctx.curve_to(bx, y - hh * 0.5, tip_x, tip_y + hh * 0.3, tip_x, tip_y); ctx.stroke()
        setc(ctx, head, a); ctx.set_line_width(max(1, h * 0.005))
        for q in range(14):
            an = -math.pi + q / 13 * math.pi
            L = h * 0.11
            ctx.move_to(tip_x, tip_y); ctx.line_to(tip_x + math.cos(an) * L, tip_y + math.sin(an) * L * 0.7 + L * 0.25); ctx.stroke()
    ctx.restore()

def eg_desert(ctx, t, pan=0.0, horizon=1000, dusk=0.0, pyr=0.62, pyr_x=720, pyr_w=520, sun=1.0, ramp=True, far_pyr=True,
              dunes=True, ripples=True):
    """the Giza plateau: hot hazy sky, harsh sun on the left, a pyramid under construction on the horizon,
    parallax dunes sliding with `pan` (px at the nearest layer)"""
    g = cairo.LinearGradient(0, -400, 0, horizon)
    g.add_color_stop_rgba(0, *_ega(EG_SKY[0], EG_DUSK[0], dusk)); g.add_color_stop_rgba(1, *_ega(EG_SKY[1], EG_DUSK[1], dusk))
    ctx.rectangle(-3000, -3000, 7000, horizon + 3000); ctx.set_source(g); ctx.fill()
    if sun > 0:
        sx = 200 - pan * 0.02
        sy = lerp(250, horizon - 90, dusk)
        glow(ctx, sx, sy, 520, _ega('#FFF4D6', '#FFB066', dusk), 0.45 * sun)
        glow(ctx, sx, sy, 140, '#FFFFFF' if dusk < 0.5 else '#FFD9A0', 0.85 * sun)
    # far plateau / desert edge
    setc(ctx, _ega('#E2C694', '#C07858', dusk), 0.9)
    ctx.move_to(-400, horizon)
    for k in range(32):
        x = -400 + k * 60
        ctx.line_to(x, horizon - 14 - 10 * math.sin(k * 0.5 + pan * 0.0006) - 5 * math.sin(k * 1.9))
    ctx.line_to(1600, horizon); ctx.close_path(); ctx.fill()
    if far_pyr:
        pyramid(ctx, pyr_x - pan * 0.05 + 260, horizon + 4, pyr_w * 0.45, built=1.0, dusk=dusk, ramp=False, crowd=False, a=0.55)
    if pyr is not None and pyr > 0:
        pyramid(ctx, pyr_x - pan * 0.08, horizon + 6, pyr_w, built=pyr, dusk=dusk, ramp=ramp, t=t, crowd=True)
    # horizon haze
    g = cairo.LinearGradient(0, horizon - 160, 0, horizon + 120)
    hz = _ega('#F8E6C0', '#FFB880', dusk)
    g.add_color_stop_rgba(0, hz[0], hz[1], hz[2], 0); g.add_color_stop_rgba(0.6, hz[0], hz[1], hz[2], 0.55); g.add_color_stop_rgba(1, hz[0], hz[1], hz[2], 0)
    ctx.rectangle(-3000, horizon - 160, 7000, 280); ctx.set_source(g); ctx.fill()
    # ground
    g = cairo.LinearGradient(0, horizon, 0, H + 200)
    g.add_color_stop_rgba(0, *_ega(EG_SAND[0], '#D08A5A', dusk)); g.add_color_stop_rgba(1, *_ega(EG_SAND[1], '#6A3E36', dusk))
    ctx.rectangle(-3000, horizon, 7000, H + 3000); ctx.set_source(g); ctx.fill()
    if dunes:
        for j, layer in enumerate(EG_DUNES):
            y0 = horizon + 40 + j * j * 70 + j * 60
            par = 0.15 + j * 0.3
            col = _ega(_mixc(EG_SAND[0], EG_SAND[1], 0.2 + j * 0.22), _mixc('#D89060', '#6A3E36', 0.2 + j * 0.25), dusk)
            shc = _ega('#A87842', '#4A2A2E', dusk)
            pts = []
            for x in range(-200, 1320, 24):
                y = y0
                for (ph, wl, amp) in layer:
                    y -= amp * (0.5 + 0.5 * math.sin((x + pan * par) / wl * 2 * math.pi + ph))
                pts.append((x, y))
            ctx.move_to(-200, H + 300)
            for p in pts:
                ctx.line_to(*p)
            ctx.line_to(1320, H + 300); ctx.close_path(); ctx.set_source_rgba(*col); ctx.fill()
            # shade on the right-hand (lee) side of each crest: sun is on the left
            for q in range(1, len(pts) - 1):
                x, y = pts[q]
                if pts[q + 1][1] > y and pts[q - 1][1] >= y - 1 and pts[q + 1][1] - y > 0.8:
                    setc(ctx, shc, 0.05 + 0.02 * j); ctx.rectangle(x, y, 24, 40 + j * 30); ctx.fill()
    if ripples:                                                          # wind ripples on the near sand
        shc = _ega('#B48450', '#4A2A2E', dusk)
        for (wx, v, w) in EG_RIPPLES:
            z = 1 + v * 14
            y = horizon + 760 / z + 60
            if y > H + 50 or y < horizon + 80:
                continue
            s = 1.0 / z
            x = W / 2 + ((wx - pan) * s) % (4000 * s) - 2000 * s
            setc(ctx, shc, 0.35); ctx.set_line_width(max(1, 5 * s))
            ctx.move_to(x - 160 * w * s, y); ctx.curve_to(x - 50 * w * s, y - 14 * s, x + 50 * w * s, y + 10 * s, x + 160 * w * s, y - 4 * s); ctx.stroke()

def sledge_block(ctx, x, y, k, a=1.0, wet=0.0, dusk=0.0, bw=140, bh=110):
    """a limestone block (bw x bh cm) on a wooden sledge, runners on the ground at y, front (rope end) at +x"""
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k)
    if wet > 0:                                                           # damp sand ahead of the sledge
        setc(ctx, '#8E6A3E', 0.4 * wet); ellipse(ctx, bw * 0.75, 2, 60, 6); ctx.fill()
    setc(ctx, '#000000', 0.25); ellipse(ctx, 12, 2, bw * 0.7, 7); ctx.fill()
    wood, wood_d = _ega('#7A5430', '#3A2420', dusk), _ega('#4E3420', '#24161A', dusk)
    # runners with an upturned front
    setc(ctx, wood_d); ctx.move_to(-bw * 0.62, 0); ctx.line_to(bw * 0.52, 0); ctx.curve_to(bw * 0.66, 0, bw * 0.72, -10, bw * 0.74, -24)
    ctx.line_to(bw * 0.66, -24); ctx.curve_to(bw * 0.62, -16, bw * 0.56, -12, bw * 0.5, -12); ctx.line_to(-bw * 0.62, -12); ctx.close_path(); ctx.fill()
    setc(ctx, wood); ctx.rectangle(-bw * 0.6, -22, bw * 1.16, 10); ctx.fill()
    for q in range(5):
        setc(ctx, wood_d); ctx.rectangle(-bw * 0.55 + q * bw * 0.25, -22, 6, 10); ctx.fill()
    # the block
    g = cairo.LinearGradient(-bw / 2, 0, bw / 2, 0)
    g.add_color_stop_rgba(0, *_ega(EG_LIME[0], '#E8A070', dusk)); g.add_color_stop_rgba(1, *_ega('#C9A270', '#7A4A48', dusk))
    rrect(ctx, -bw / 2, -22 - bh, bw, bh, 4); ctx.set_source(g); ctx.fill()
    setc(ctx, '#FFF6E0', 0.35); ctx.rectangle(-bw / 2, -22 - bh, bw, 6); ctx.fill()                 # top catches the sun
    rng = np.random.default_rng(int(bw))
    setc(ctx, '#000000', 0.08); ctx.set_line_width(1.5)
    for _ in range(26):                                                                            # chisel marks
        px, py = rng.uniform(-bw / 2 + 6, bw / 2 - 6), rng.uniform(-18 - bh, -28)
        ctx.move_to(px, py); ctx.line_to(px + rng.uniform(4, 10), py + rng.uniform(-3, 3)); ctx.stroke()
    # lashing ropes
    setc(ctx, _ega('#C9A86A', '#6A4A3A', dusk)); ctx.set_line_width(3)
    for xx in (-bw * 0.3, bw * 0.3):
        ctx.move_to(xx, -22); ctx.line_to(xx, -22 - bh); ctx.stroke()
    ctx.restore()
    return (x + bw * 0.7 * k, y - 20 * k)                                                           # rope anchor

def bedja(ctx, x, y, k, glow_a=0.0, a=1.0, lid=False):
    """a bedja bread pot: a thick, heavy, bell-shaped clay mould, base (narrow, rounded) at (x, y), ~45 cm tall"""
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k)
    ctx.push_group()
    clay, clay_d = '#B5643A', '#7A3E22'
    ctx.move_to(-10, 0); ctx.curve_to(-22, -4, -26, -18, -28, -30); ctx.line_to(-21, -44); ctx.line_to(21, -44)
    ctx.line_to(28, -30); ctx.curve_to(26, -18, 22, -4, 10, 0); ctx.close_path()
    g = cairo.LinearGradient(-28, 0, 28, 0)
    g.add_color_stop_rgba(0, *hexc('#D38A58')); g.add_color_stop_rgba(0.45, *hexc(clay)); g.add_color_stop_rgba(1, *hexc(clay_d))
    ctx.set_source(g); ctx.fill()
    setc(ctx, '#5A2A16'); ellipse(ctx, 0, -44, 21, 4); ctx.fill()                                   # mouth
    setc(ctx, '#E8B070', 0.8); ellipse(ctx, 0, -44.5, 17, 2.6); ctx.fill()                           # dough / bread top
    setc(ctx, '#000000', 0.12); ctx.set_line_width(1)
    for j in range(4):
        ctx.move_to(-26 + j * 0.8, -12 - j * 7); ctx.line_to(26 - j * 0.8, -12 - j * 7); ctx.stroke()
    if glow_a > 0:
        ctx.set_operator(cairo.OPERATOR_ATOP)
        g2 = cairo.LinearGradient(0, 0, 0, -44)
        g2.add_color_stop_rgba(0, 1.0, 0.45, 0.1, 0.65 * glow_a); g2.add_color_stop_rgba(1, 1.0, 0.45, 0.1, 0)
        ctx.rectangle(-30, -46, 60, 48); ctx.set_source(g2); ctx.fill()
        ctx.set_operator(cairo.OPERATOR_OVER)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)
    ctx.restore()

def beer_jar(ctx, x, y, k, a=1.0):
    """a tall clay beer jar with a mud stopper, base at (x, y), ~55 cm"""
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k); ctx.push_group()
    ctx.move_to(-5, 0); ctx.curve_to(-20, -8, -22, -34, -16, -46); ctx.line_to(-8, -52); ctx.line_to(8, -52); ctx.line_to(16, -46)
    ctx.curve_to(22, -34, 20, -8, 5, 0); ctx.close_path()
    g = cairo.LinearGradient(-22, 0, 22, 0)
    g.add_color_stop_rgba(0, *hexc('#D8A070')); g.add_color_stop_rgba(1, *hexc('#8A5232'))
    ctx.set_source(g); ctx.fill()
    setc(ctx, '#5E5048'); ellipse(ctx, 0, -54, 10, 5); ctx.fill(); ctx.rectangle(-9, -58, 18, 5); ctx.fill()
    setc(ctx, '#3A2A20', 0.5); ctx.set_line_width(1.2); ctx.move_to(-17, -30); ctx.line_to(17, -30); ctx.stroke()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

def loaf(ctx, x, y, k, kind=0, a=1.0):
    """bread: kind 0 = a tall conical loaf (baked in a bedja), 1 = a round flat loaf; base at (x, y)"""
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k); ctx.push_group()
    g = cairo.LinearGradient(-15, -30, 15, 0)
    g.add_color_stop_rgba(0, *hexc('#F0BE78')); g.add_color_stop_rgba(1, *hexc('#A8682E'))
    if kind == 0:
        ctx.move_to(-17, 0); ctx.curve_to(-16, -14, -9, -26, 0, -28); ctx.curve_to(9, -26, 16, -14, 17, 0); ctx.close_path()
    else:
        ellipse(ctx, 0, -6, 18, 7)
    ctx.set_source(g); ctx.fill()
    setc(ctx, '#FFF0D0', 0.3); ellipse(ctx, -5, -16 if kind == 0 else -9, 4, 6 if kind == 0 else 2); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

def coin(ctx, x, y, r, ang=0.0, a=1.0):
    """a generic gold coin (an invented design: a plain star), squashed by `ang` as it spins"""
    ctx.save(); ctx.translate(x, y); ctx.scale(max(0.08, abs(math.cos(ang))), 1); ctx.push_group()
    setc(ctx, '#B8860B'); circle(ctx, 0, 0, r); ctx.fill()
    setc(ctx, '#F4C430'); circle(ctx, 0, 0, r * 0.88); ctx.fill()
    setc(ctx, '#C9961A')
    poly(ctx, [(math.cos(-math.pi / 2 + j * math.pi / 5) * r * (0.55 if j % 2 == 0 else 0.24),
                math.sin(-math.pi / 2 + j * math.pi / 5) * r * (0.55 if j % 2 == 0 else 0.24)) for j in range(10)]); ctx.fill()
    setc(ctx, '#FFFFFF', 0.45); ellipse(ctx, -r * 0.35, -r * 0.4, r * 0.18, r * 0.3); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

def nile(ctx, t, top=900, bottom=None, dusk=0.0, pan=0.0, glint=1.0):
    """river water from y=top down to bottom, with sun glints (sun on the left) and slow drifting ripples"""
    bottom = bottom if bottom is not None else H + 200
    g = cairo.LinearGradient(0, top, 0, bottom)
    g.add_color_stop_rgba(0, *_ega('#7FA8B8', '#C88070', dusk)); g.add_color_stop_rgba(0.25, *_ega('#3E7488', '#6A4058', dusk))
    g.add_color_stop_rgba(1, *_ega('#1E4658', '#2A1E30', dusk))
    ctx.rectangle(-3000, top, 7000, bottom - top); ctx.set_source(g); ctx.fill()
    for j in range(70):
        z = 1 + (j * 0.37) % 1 * 12
        y = top + (bottom - top) * (1 - 1 / (1 + (j % 23) * 0.18)) + 6
        if y > bottom:
            continue
        x = ((j * 211 + t * 30 - pan * (0.3 + (j % 5) * 0.12)) % 1500) - 200
        ln = 30 + (y - top) * 0.25
        setc(ctx, '#FFFFFF', 0.12); ctx.set_line_width(max(1, (y - top) * 0.006 + 1))
        ctx.move_to(x, y); ctx.line_to(x + ln, y); ctx.stroke()
    if glint > 0:                                                         # sun path on the water
        for j in range(40):
            u = (j * 0.618) % 1
            y = top + 10 + (bottom - top) * 0.6 * u ** 1.5
            x = 220 - pan * 0.02 + 60 * math.sin(j * 2.3 + t * 2) * (0.3 + u)
            br = 0.5 + 0.5 * math.sin(t * 6 + j * 1.7)
            setc(ctx, '#FFF6D8', 0.5 * br * glint * (1 - dusk * 0.4)); ellipse(ctx, x, y, 10 + 30 * u, 2 + 2 * u); ctx.fill()

def water_over(ctx, wl, t, a=0.78, dusk=0.0, x0=-500, x1=1600):
    """murky water drawn over whatever is below the waterline wl, plus a bright surface line"""
    g = cairo.LinearGradient(0, wl, 0, wl + 600)
    c1, c2 = _ega('#3E7488', '#6A4058', dusk), _ega('#163848', '#1A1426', dusk)
    g.add_color_stop_rgba(0, c1[0], c1[1], c1[2], a); g.add_color_stop_rgba(1, c2[0], c2[1], c2[2], min(1, a + 0.15))
    ctx.move_to(x0, wl)
    for x in range(int(x0), int(x1) + 20, 20):
        ctx.line_to(x, wl + 3 * math.sin(x * 0.03 + t * 3))
    ctx.line_to(x1, wl + 3000); ctx.line_to(x0, wl + 3000); ctx.close_path(); ctx.set_source(g); ctx.fill()

def ripple_rings(ctx, x, y, t, t0=0.0, n=3, r0=30, sp=160, a=0.7, sy=0.22, period=0.6):
    """expanding flattened rings on a water surface"""
    for j in range(n):
        dt = t - t0 - j * period
        if dt <= 0:
            continue
        r = r0 + dt * sp
        al = a * max(0, 1 - dt / 2.0)
        if al <= 0:
            continue
        ctx.save(); ctx.translate(x, y); ctx.scale(1, sy)
        setc(ctx, '#FFFFFF', al); ctx.set_line_width(4 / sy * 0.5); circle(ctx, 0, 0, r); ctx.stroke(); ctx.restore()

def splash(ctx, x, y, t, t0, size=1.0, n=26, seed=1):
    """a burst of droplets thrown up from the surface at time t0"""
    dt = t - t0
    if dt < 0 or dt > 1.4:
        return
    rng = np.random.default_rng(seed)
    for _ in range(n):
        vx = rng.normal(0, 260) * size; vy = -rng.uniform(500, 1100) * size
        px = x + vx * dt; py = y + vy * dt + 1400 * size * dt * dt
        if py > y + 10:
            continue
        setc(ctx, '#EAF6FF', 0.85 * (1 - dt / 1.4)); circle(ctx, px, py, rng.uniform(4, 12) * size); ctx.fill()
    g = cairo.RadialGradient(x, y, 0, x, y, 260 * size)
    g.add_color_stop_rgba(0, 1, 1, 1, 0.55 * max(0, 1 - dt / 0.6)); g.add_color_stop_rgba(1, 1, 1, 1, 0)
    ctx.save(); ctx.translate(x, y); ctx.scale(1, 0.45); ctx.translate(-x, -y)
    ctx.arc(x, y, 260 * size, 0, 2 * math.pi); ctx.set_source(g); ctx.fill(); ctx.restore()

HIPPO, HIPPO_D, HIPPO_P = '#7A6468', '#46363C', '#C48C84'

def hippo(ctx, x, y, k, facing=1, jaw=0.0, t=0.0, wet=1.0, blink=0.0, dusk=0.0):
    """a hippopotamus, side view, feet at (x, y), k px/cm: ~1.5 m at the shoulder, ~4.1 m long.
    jaw 0..1 opens the mouth (the threat 'yawn'); the canines show when it opens."""
    ctx.save(); ctx.translate(x, y); ctx.scale(k * facing * 0.85, k * 0.85)
    top, bot = _ega(HIPPO, '#5A3A44', dusk), _ega(HIPPO_D, '#24161E', dusk)
    def grad():
        g = cairo.LinearGradient(0, -185, 0, -20)
        g.add_color_stop_rgba(0, *top); g.add_color_stop_rgba(1, *bot); return g
    # far legs
    setc(ctx, _darken(bot, 0.8))
    for lx in (-150, 95):
        rrect(ctx, lx - 22, -70, 44, 70, 16); ctx.fill()
    # body barrel
    ctx.move_to(-205, -95)
    ctx.curve_to(-208, -150, -150, -178, -60, -178)
    ctx.curve_to(40, -178, 120, -170, 160, -150)
    ctx.line_to(170, -80)
    ctx.curve_to(120, -45, 0, -38, -120, -45)
    ctx.curve_to(-180, -50, -204, -68, -205, -95); ctx.close_path()
    ctx.set_source(grad()); ctx.fill()
    setc(ctx, _ega(HIPPO_P, '#7A4A50', dusk), 0.35); ellipse(ctx, 40, -52, 120, 14); ctx.fill()    # pinkish belly
    # near legs
    for lx in (-110, 135):
        rrect(ctx, lx - 25, -75, 50, 75, 18); ctx.set_source(grad()); ctx.fill()
        setc(ctx, '#000000', 0.25); ellipse(ctx, lx, -2, 26, 5); ctx.fill()
    # tail
    setc(ctx, bot); ctx.set_line_width(7); ctx.move_to(-203, -110); ctx.curve_to(-218, -100, -220, -88, -214, -78); ctx.stroke()
    # head: lower jaw hinged at (175, -98), opens downward
    ja = 0.95 * ease(jaw)
    ctx.save(); ctx.translate(175, -98); ctx.rotate(ja)
    if ja > 0.05:
        setc(ctx, '#C0606A'); poly(ctx, [(0, 0), (100, -6), (98, 10), (10, 18)]); ctx.fill()            # mouth inside
        setc(ctx, '#F6F0E2')
        for tx_ in (78, 92):
            poly(ctx, [(tx_ - 6, -2), (tx_ + 6, -2), (tx_ + 1, -34)]); ctx.fill()                     # lower canines
    ctx.move_to(0, -6); ctx.line_to(104, -8); ctx.curve_to(110, 6, 104, 24, 92, 28); ctx.line_to(14, 30); ctx.curve_to(4, 24, 0, 10, 0, -6)
    ctx.set_source(grad()); ctx.fill()
    ctx.restore()
    # skull + upper muzzle
    ctx.move_to(140, -150); ctx.curve_to(150, -176, 180, -186, 200, -176)
    ctx.curve_to(225, -168, 270, -166, 284, -150)
    ctx.curve_to(294, -136, 292, -108, 280, -100)
    ctx.line_to(178, -96); ctx.curve_to(160, -100, 140, -120, 140, -150); ctx.close_path()
    ctx.set_source(grad()); ctx.fill()
    if ja > 0.05:
        setc(ctx, '#F6F0E2'); poly(ctx, [(258, -101), (270, -101), (264, -80)]); ctx.fill()             # upper tooth
    setc(ctx, _ega(HIPPO_P, '#7A4A50', dusk), 0.45); ellipse(ctx, 262, -116, 26, 12); ctx.fill()
    # ears, eye bump, nostrils
    setc(ctx, top)
    for ex in (176, 190):
        ellipse(ctx, ex, -186, 7, 10); ctx.fill()
    setc(ctx, _ega('#B07070', '#5A3A40', dusk)); ellipse(ctx, 184, -184, 3, 5); ctx.fill()
    setc(ctx, top); ellipse(ctx, 206, -176, 14, 10); ctx.fill()
    setc(ctx, '#1A0E0E'); ellipse(ctx, 209, -177, 5, 5 * (1 - blink) + 0.4); ctx.fill()
    setc(ctx, '#FFFFFF', 0.7); circle(ctx, 211, -179, 1.5); ctx.fill()
    setc(ctx, '#2A1A1E')
    for nx in (272, 282):
        ellipse(ctx, nx, -160, 4, 2.5); ctx.fill()
    # wet sheen along the back (light from the left -> highlight toward the left of the curve)
    if wet > 0:
        setc(ctx, '#FFFFFF', 0.22 * wet); ctx.set_line_width(6)
        ctx.move_to(-170, -150); ctx.curve_to(-120, -172, -40, -176, 40, -172); ctx.stroke()
        ctx.move_to(195, -180); ctx.curve_to(220, -172, 250, -168, 270, -160); ctx.stroke()
    ctx.restore()

def reed_boat(ctx, x, y, k, a=1.0):
    """a small papyrus-reed skiff, waterline centre at (x, y), ~3.6 m long; returns the deck y offset (px)"""
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k); ctx.push_group()
    reed, reed_d = '#C9A35A', '#8A6A32'
    ctx.move_to(-180, -62); ctx.curve_to(-150, -20, -90, 10, 0, 10); ctx.curve_to(90, 10, 150, -20, 186, -70)
    ctx.curve_to(150, -36, 90, -24, 0, -24); ctx.curve_to(-90, -24, -150, -30, -180, -62); ctx.close_path()
    g = cairo.LinearGradient(0, -30, 0, 10)
    g.add_color_stop_rgba(0, *hexc(reed)); g.add_color_stop_rgba(1, *hexc(reed_d))
    ctx.set_source(g); ctx.fill()
    setc(ctx, '#6A4A22'); ctx.set_line_width(3)
    for j in range(-6, 7):
        px = j * 26
        yy = 10 - 34 * (1 - (px / 186) ** 2) ** 0.5 if abs(px) < 186 else -40
        ctx.move_to(px, -22 + abs(px) * 0.05); ctx.line_to(px + 2, 6 - abs(px) * 0.12); ctx.stroke()
    setc(ctx, '#FFF0C0', 0.35); ctx.set_line_width(2); ctx.move_to(-170, -58); ctx.curve_to(-120, -26, 120, -26, 176, -64); ctx.stroke()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()
    return -24 * k

def scroll(ctx, cx, cy, w, h, k=1.0, a=1.0):
    """a papyrus sheet unrolled to fraction k, centred at (cx, cy), with rolled ends"""
    if a <= 0.01:
        return
    ww = w * max(0.04, ease(k))
    ctx.save(); ctx.push_group()
    setc(ctx, '#000000', 0.35); rrect(ctx, cx - ww / 2 + 12, cy - h / 2 + 16, ww, h, 8); ctx.fill()
    g = cairo.LinearGradient(cx - ww / 2, 0, cx + ww / 2, 0)
    g.add_color_stop_rgba(0, *hexc('#D8BE82')); g.add_color_stop_rgba(0.5, *hexc('#EAD7A4')); g.add_color_stop_rgba(1, *hexc('#CDB074'))
    ctx.rectangle(cx - ww / 2, cy - h / 2, ww, h); ctx.set_source(g); ctx.fill()
    setc(ctx, '#A08450', 0.18); ctx.set_line_width(2)
    for j in range(0, int(h), 9):                                              # papyrus fibres
        ctx.move_to(cx - ww / 2, cy - h / 2 + j); ctx.line_to(cx + ww / 2, cy - h / 2 + j + 2); ctx.stroke()
    for j in range(0, int(ww), 13):
        ctx.move_to(cx - ww / 2 + j, cy - h / 2); ctx.line_to(cx - ww / 2 + j + 1, cy + h / 2); ctx.stroke()
    for sx in (cx - ww / 2, cx + ww / 2):                                      # rolled ends
        g2 = cairo.LinearGradient(sx - 22, 0, sx + 22, 0)
        g2.add_color_stop_rgba(0, *hexc('#9C7E48')); g2.add_color_stop_rgba(0.5, *hexc('#E6CF98')); g2.add_color_stop_rgba(1, *hexc('#8E7040'))
        rrect(ctx, sx - 22, cy - h / 2 - 14, 44, h + 28, 20); ctx.set_source(g2); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

def glyph(ctx, kind, x, y, s, col='#1A1410', a=1.0):
    """simple hieroglyph-like signs drawn as shapes (no font glyphs): 0 bird, 1 water, 2 eye, 3 reed, 4 loaf,
    5 hand, 6 hippo, 7 seated man, 8 jar"""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); setc(ctx, col, a); ctx.set_line_width(3); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    if kind == 0:
        ellipse(ctx, 0, 0, 12, 7); ctx.fill(); circle(ctx, 11, -8, 5); ctx.fill(); poly(ctx, [(15, -9), (22, -7), (15, -6)]); ctx.fill()
        poly(ctx, [(-10, -2), (-20, 4), (-8, 4)]); ctx.fill(); ctx.move_to(-2, 6); ctx.line_to(-3, 16); ctx.move_to(4, 6); ctx.line_to(4, 16); ctx.stroke()
    elif kind == 1:
        ctx.move_to(-18, 0)
        for j in range(7):
            ctx.line_to(-18 + j * 6, -4 if j % 2 else 4)
        ctx.stroke()
    elif kind == 2:
        ellipse(ctx, 0, 0, 14, 6); ctx.stroke(); circle(ctx, 0, 0, 4); ctx.fill()
        ctx.move_to(-4, 6); ctx.line_to(-8, 14); ctx.stroke()
    elif kind == 3:
        ctx.move_to(0, 14); ctx.line_to(0, -12); ctx.stroke(); ellipse(ctx, 3, -10, 5, 8); ctx.fill()
    elif kind == 4:
        ctx.arc(0, 4, 12, math.pi, 2 * math.pi); ctx.close_path(); ctx.fill()
    elif kind == 5:
        rrect(ctx, -16, -4, 26, 8, 4); ctx.fill(); ctx.move_to(10, -2); ctx.line_to(16, -8); ctx.stroke()
    elif kind == 6:
        ellipse(ctx, 0, 0, 18, 9); ctx.fill(); ellipse(ctx, 18, -3, 9, 6); ctx.fill()
        for lx in (-10, -3, 7, 12):
            ctx.rectangle(lx - 2, 6, 4, 9); ctx.fill()
    elif kind == 7:
        circle(ctx, 0, -14, 5); ctx.fill(); ctx.move_to(0, -9); ctx.line_to(0, 4); ctx.line_to(12, 4); ctx.line_to(12, 14); ctx.stroke()
        ctx.move_to(0, -4); ctx.line_to(10, -6); ctx.stroke()
    else:
        ctx.move_to(-7, 12); ctx.curve_to(-12, 0, -8, -10, -4, -12); ctx.line_to(4, -12); ctx.curve_to(8, -10, 12, 0, 7, 12); ctx.close_path(); ctx.fill()
    ctx.restore()

def field(ctx, t, horizon=1000, flood=0.0, pan=0.0, dusk=0.0):
    """green Nile-valley fields in rows, a canal; flood 0..1 spreads brown floodwater over them"""
    g = cairo.LinearGradient(0, horizon, 0, H + 200)
    g.add_color_stop_rgba(0, *_ega('#7FA04A', '#4A4A30', dusk)); g.add_color_stop_rgba(1, *_ega('#3E6A26', '#22281A', dusk))
    ctx.rectangle(-3000, horizon, 7000, H + 3000); ctx.set_source(g); ctx.fill()
    for j in range(36):                                                     # crop rows converging to the horizon
        z = 1 + j * 0.45
        y = horizon + 700 / z
        if y > H + 60:
            continue
        setc(ctx, '#2E5A1E' if j % 2 else '#9CBA58', 0.35); ctx.set_line_width(max(1, 10 / z))
        ctx.move_to(-200, y); ctx.line_to(1300, y); ctx.stroke()
    for q in range(9):                                                      # field dykes
        x0 = W / 2 + (q - 4) * 70 - pan * 0.1
        setc(ctx, '#6A5A34', 0.5); ctx.set_line_width(4)
        ctx.move_to(x0, horizon); ctx.line_to(W / 2 + (q - 4) * 700 - pan, H + 100); ctx.stroke()
    if flood > 0:
        fy = lerp(H + 100, horizon - 4, ease(flood))
        g = cairo.LinearGradient(0, horizon, 0, H)
        g.add_color_stop_rgba(0, 0.62, 0.52, 0.36, 0.95); g.add_color_stop_rgba(1, 0.42, 0.34, 0.22, 0.95)
        ctx.move_to(-200, H + 200); ctx.line_to(-200, fy)
        for x in range(-200, 1320, 30):
            ctx.line_to(x, fy + 6 * math.sin(x * 0.02 + t * 2))
        ctx.line_to(1320, H + 200); ctx.close_path(); ctx.set_source(g); ctx.fill()
        for j in range(30):                                                 # sky reflected in the sheet of water
            u = (j * 0.618) % 1
            y = lerp(fy, H, u)
            if y < fy + 8:
                continue
            setc(ctx, '#E8E0C8', 0.18); ctx.set_line_width(2)
            x = ((j * 173 + t * 40) % 1400) - 150
            ctx.move_to(x, y); ctx.line_to(x + 60 + 120 * u, y); ctx.stroke()


# ================================================================ 2016 (warm, nostalgic): "What If You Woke Up in 2016?"
# Not horror: bright pastel colours, a faded "VSCO" film look (warm_look: warm soft light, lifted blacks, light leaks,
# film grain), happy people. No real logos, apps, game creatures or brands: every UI and creature here is generic/invented.
N16_SKIN = ('#C68A5E', '#F1C9A5', '#8D5A3B', '#E8B996', '#6E4630', '#D29B6E')
_GRAIN = []

def film_grain(ctx, t, a=0.08):
    """animated film grain (6 pre-made noise tiles at half resolution, overlay blend)"""
    if not _GRAIN:
        rng = np.random.default_rng(16)
        for _ in range(6):
            s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // 2, H // 2)
            arr = np.ndarray((H // 2, W // 2, 4), dtype=np.uint8, buffer=s.get_data())
            n = rng.normal(128, 40, (H // 2, W // 2)).clip(0, 255).astype(np.uint8)
            arr[..., 0] = n; arr[..., 1] = n; arr[..., 2] = n; arr[..., 3] = 255
            s.mark_dirty(); _GRAIN.append(s)
    ctx.save(); ctx.scale(2, 2); ctx.set_source_surface(_GRAIN[int(t * 12) % 6], 0, 0)
    ctx.get_source().set_filter(cairo.FILTER_NEAREST)
    ctx.set_operator(cairo.OPERATOR_OVERLAY); ctx.paint_with_alpha(a); ctx.restore()

def warm_look(ctx, t, amt=1.0, leak=0.6, grain=0.08, leak_x=900):
    """the nostalgic 2016 photo filter: warm soft light, faded (lifted) blacks, a drifting light leak, grain"""
    ctx.save()
    ctx.set_operator(cairo.OPERATOR_SOFT_LIGHT); setc(ctx, '#FF9A5A', 0.45 * amt); ctx.paint()
    ctx.set_operator(cairo.OPERATOR_SCREEN); setc(ctx, '#3A2238', 0.22 * amt); ctx.paint()
    if leak > 0:
        x = leak_x + 120 * math.sin(t * 0.35); y = 260 + 80 * math.cos(t * 0.27)
        g = cairo.RadialGradient(x, y, 0, x, y, 900)
        g.add_color_stop_rgba(0, 1.0, 0.62, 0.35, 0.55 * leak * amt); g.add_color_stop_rgba(0.45, 1.0, 0.45, 0.55, 0.22 * leak * amt)
        g.add_color_stop_rgba(1, 1.0, 0.4, 0.5, 0)
        ctx.set_source(g); ctx.paint()
    ctx.restore()
    if grain > 0:
        film_grain(ctx, t, grain)

def n16_pose(**kw):
    p = default_pose(); p.update(dict(smile=1.0)); p.update(kw); return p

# ---------------------------------------------------------------- bedroom (morning sun from the window on the right)
def fairy_lights(ctx, x0, y0, x1, y1, sag, t, n=16, a=1.0):
    setc(ctx, '#3A2A22', 0.8 * a); ctx.set_line_width(3)
    ctx.move_to(x0, y0); ctx.curve_to(x0 + (x1 - x0) * 0.3, y0 + sag, x0 + (x1 - x0) * 0.7, y1 + sag, x1, y1); ctx.stroke()
    for j in range(n):
        u = (j + 0.5) / n
        # cubic bezier point
        px = (1 - u) ** 3 * x0 + 3 * (1 - u) ** 2 * u * (x0 + (x1 - x0) * 0.3) + 3 * (1 - u) * u ** 2 * (x0 + (x1 - x0) * 0.7) + u ** 3 * x1
        py = (1 - u) ** 3 * y0 + 3 * (1 - u) ** 2 * u * (y0 + sag) + 3 * (1 - u) * u ** 2 * (y1 + sag) + u ** 3 * y1
        tw = 0.75 + 0.25 * math.sin(t * 2.2 + j * 1.7)
        glow(ctx, px, py + 10, 46, '#FFD27A', 0.45 * tw * a)
        setc(ctx, '#FFF0C0', a); ellipse(ctx, px, py + 10, 7, 10); ctx.fill()

def wall_calendar(ctx, x, y, w, h, year='2016', month='JUNE', a=1.0, flip=0.0, year2=None):
    """paper wall calendar; flip 0..1 turns the top sheet up to reveal year2"""
    setc(ctx, '#000000', 0.18 * a); rrect(ctx, x + 8, y + 10, w, h, 10); ctx.fill()
    def sheet(yr, mo):
        setc(ctx, '#FBF6EC', a); rrect(ctx, x, y, w, h, 10); ctx.fill()
        setc(ctx, '#E2574C', a); rrect(ctx, x, y, w, h * 0.32, 10); ctx.fill(); ctx.rectangle(x, y + h * 0.2, w, h * 0.12); ctx.fill()
        label(ctx, yr, x + w / 2, y + h * 0.25, h * 0.2, '#FFFFFF', a, stroke=0)
        label(ctx, mo, x + w / 2, y + h * 0.42, h * 0.07, '#8A4A3A', a, stroke=0)
        for r in range(5):
            for q in range(7):
                setc(ctx, '#C9B9A6', 0.8 * a); rrect(ctx, x + w * 0.08 + q * w * 0.123, y + h * 0.49 + r * h * 0.095, w * 0.09, h * 0.07, 3); ctx.fill()
    if flip <= 0 or year2 is None:
        sheet(year, month)
    else:
        sheet(year2, month)
        k = ease(flip)
        if k < 1:
            ctx.save(); ctx.translate(0, y); ctx.scale(1, 1 - k); ctx.translate(0, -y)
            sheet(year, month); ctx.restore()
    setc(ctx, '#7A7A80', a); circle(ctx, x + w / 2, y - 8, 9); ctx.fill()

def bedroom(ctx, t, sun=1.0, phone_glow=0.0, buzz=0.0, cal_flip=0.0):
    """a cosy teen bedroom in morning sun: window on the right, fairy lights, a 2016 wall calendar, bed on the left
    (mattress top y=1250; the episode draws the sleeper and then bed_blanket), nightstand with a phone"""
    vgrad(ctx, -500, 0, W + 1000, 1380, '#F2CDB0', '#DDA98A')
    g = cairo.LinearGradient(0, 1380, 0, H)
    g.add_color_stop_rgba(0, *hexc('#B07A50')); g.add_color_stop_rgba(1, *hexc('#7A4E32'))
    ctx.rectangle(-500, 1380, W + 1000, H - 1380 + 400); ctx.set_source(g); ctx.fill()
    for j in range(8):
        setc(ctx, '#5E3A22', 0.25); ctx.set_line_width(3); ctx.move_to(-500, 1420 + j * 70 + j * j * 4); ctx.line_to(W + 500, 1420 + j * 70 + j * j * 4); ctx.stroke()
    setc(ctx, '#FFF4E6'); ctx.rectangle(-500, 1360, W + 1000, 24); ctx.fill()                         # skirting board
    # window
    wx, wy, ww, wh = 640, 300, 380, 560
    setc(ctx, '#FFF8EE'); rrect(ctx, wx - 22, wy - 22, ww + 44, wh + 44, 10); ctx.fill()
    g = cairo.LinearGradient(0, wy, 0, wy + wh)
    g.add_color_stop_rgba(0, *hexc('#9ED4F2')); g.add_color_stop_rgba(0.7, *hexc('#FFE2B0')); g.add_color_stop_rgba(1, *hexc('#FFC48A'))
    ctx.rectangle(wx, wy, ww, wh); ctx.set_source(g); ctx.fill()
    ctx.save(); ctx.rectangle(wx, wy, ww, wh); ctx.clip()
    glow(ctx, wx + ww * 0.7, wy + wh * 0.75, 340, '#FFF2C8', 0.9 * sun)
    setc(ctx, '#FFFBEA', sun); circle(ctx, wx + ww * 0.7, wy + wh * 0.75, 60); ctx.fill()
    for j, (hx, hh) in enumerate(((wx + 20, 120), (wx + 140, 90), (wx + 250, 140))):                  # roofs + a tree
        setc(ctx, '#C98A7A', 0.7); ctx.rectangle(hx, wy + wh - hh, 100, hh); ctx.fill()
        poly(ctx, [(hx - 10, wy + wh - hh), (hx + 50, wy + wh - hh - 50), (hx + 110, wy + wh - hh)]); setc(ctx, '#A86A5E', 0.7); ctx.fill()
    setc(ctx, '#7FA86A', 0.8); circle(ctx, wx + 60, wy + wh - 150, 70); ctx.fill(); circle(ctx, wx + 110, wy + wh - 190, 60); ctx.fill()
    ctx.restore()
    setc(ctx, '#FFF8EE'); ctx.rectangle(wx + ww / 2 - 8, wy, 16, wh); ctx.fill(); ctx.rectangle(wx, wy + wh * 0.45, ww, 16); ctx.fill()
    for sx in (-1, 1):                                                                                  # sheer curtains
        x0 = wx - 60 if sx < 0 else wx + ww - 40
        g = cairo.LinearGradient(x0, 0, x0 + 100, 0)
        g.add_color_stop_rgba(0, 1, 0.93, 0.92, 0.85); g.add_color_stop_rgba(1, 1, 0.9, 0.9, 0.55)
        ctx.move_to(x0, wy - 60)
        for k in range(0, wh + 160, 40):
            ctx.line_to(x0 + 6 * math.sin(k * 0.05 + t * 0.8), wy - 60 + k)
        for k in range(wh + 160, 0, -40):
            ctx.line_to(x0 + 100 + 8 * math.sin(k * 0.04 + t * 0.7 + 1), wy - 60 + k)
        ctx.close_path(); ctx.set_source(g); ctx.fill()
    setc(ctx, '#C9A68A'); ctx.rectangle(wx - 90, wy - 70, ww + 180, 12); ctx.fill()
    # sunbeam falling down-left from the window onto wall + floor
    g = cairo.LinearGradient(wx + ww, wy, wx - 300, 1700)
    g.add_color_stop_rgba(0, 1, 0.92, 0.7, 0.35 * sun); g.add_color_stop_rgba(1, 1, 0.85, 0.6, 0.0)
    poly(ctx, [(wx, wy), (wx + ww, wy), (wx + ww - 160, 1900), (wx - 520, 1900)]); ctx.set_source(g); ctx.fill()
    fairy_lights(ctx, -20, 150, 1100, 170, 110, t)
    wall_calendar(ctx, 120, 330, 300, 380, flip=cal_flip, year2='2026')
    # abstract sunset poster (invented art)
    px, py = 445, 400
    setc(ctx, '#FFFFFF'); rrect(ctx, px, py, 150, 210, 4); ctx.fill()
    vgrad(ctx, px + 10, py + 10, 130, 190, '#FF8A7A', '#FFD39A'); setc(ctx, '#FFF2C0'); circle(ctx, px + 75, py + 130, 30); ctx.fill()
    setc(ctx, '#3A4A6A'); ctx.rectangle(px + 10, py + 150, 130, 50); ctx.fill()
    # nightstand + phone
    nx = 860
    setc(ctx, '#000000', 0.25); ellipse(ctx, nx + 110, 1600, 150, 18); ctx.fill()
    vgrad(ctx, nx, 1200, 230, 400, '#E8D3BC', '#BFA48A'); rrect(ctx, nx, 1200, 230, 400, 10); ctx.fill()
    setc(ctx, '#A88C72'); ctx.rectangle(nx + 20, 1300, 190, 6); ctx.fill(); circle(ctx, nx + 115, 1260, 8); ctx.fill()
    setc(ctx, '#F4E9DA'); ctx.rectangle(nx - 10, 1190, 250, 20); ctx.fill()
    bz = math.sin(t * 90) * 4 * buzz
    setc(ctx, '#1A1C22'); rrect(ctx, nx + 60 + bz, 1168, 120, 24, 6); ctx.fill()
    if phone_glow > 0:
        glow(ctx, nx + 120 + bz, 1170, 160, '#BFE0FF', 0.55 * phone_glow)
        setc(ctx, '#CFE6FF', phone_glow); rrect(ctx, nx + 66 + bz, 1166, 108, 8, 3); ctx.fill()
        if buzz > 0:
            setc(ctx, '#FFFFFF', 0.7 * buzz); ctx.set_line_width(4)
            for sx in (-1, 1):
                for r in (1, 2):
                    cx = nx + 120 + sx * (75 + r * 18)
                    ctx.move_to(cx, 1160); ctx.line_to(cx + sx * 8, 1176); ctx.line_to(cx, 1192); ctx.stroke()
    # bed: headboard on the left, mattress, pillow
    setc(ctx, '#000000', 0.25); ellipse(ctx, 380, 1640, 520, 30); ctx.fill()
    vgrad(ctx, -40, 900, 100, 700, '#E6C4A2', '#B88E6A'); rrect(ctx, -40, 900, 100, 720, 20); ctx.fill()
    vgrad(ctx, -40, 1250, 860, 380, '#F7EFE6', '#D9C8B8'); rrect(ctx, -40, 1250, 860, 380, 24); ctx.fill()
    setc(ctx, '#B88E6A'); ctx.rectangle(760, 1560, 30, 80); ctx.fill()
    setc(ctx, '#FFFFFF'); rrect(ctx, 60, 1150, 260, 110, 50); ctx.fill()
    setc(ctx, '#E9DDD2'); rrect(ctx, 60, 1215, 260, 45, 22); ctx.fill()

def bed_blanket(ctx, x0, x1, y=1236, t=0.0, breathe=0.0):
    """pastel quilt over the sleeper, from x0 to x1 (draw after the character)"""
    b = 6 * math.sin(t * 1.6) * breathe
    g = cairo.LinearGradient(0, y - 40, 0, 1640)
    g.add_color_stop_rgba(0, *hexc('#F6A9A0')); g.add_color_stop_rgba(1, *hexc('#D9807A'))
    ctx.move_to(x0, 1640); ctx.line_to(x0, y + 20)
    ctx.curve_to(x0 + 60, y - 70 - b, x0 + 260, y - 80 - b, x0 + 420, y - 50)
    ctx.curve_to(x1 - 150, y - 30, x1 - 40, y - 20, x1, y + 30)
    ctx.line_to(x1 + 20, 1640); ctx.close_path(); ctx.set_source(g); ctx.fill()
    setc(ctx, '#FFFFFF', 0.35); ctx.set_line_width(6)
    for k in range(1, 5):
        xx = x0 + (x1 - x0) * k / 5
        ctx.move_to(xx, y - 40); ctx.line_to(xx - 20, 1640); ctx.stroke()
    setc(ctx, '#FBE3D8'); ctx.set_line_width(26); ctx.move_to(x0 + 6, y + 20); ctx.curve_to(x0 + 60, y - 62 - b, x0 + 160, y - 74 - b, x0 + 250, y - 72 - b); ctx.stroke()

# ---------------------------------------------------------------- sunny suburb street (sun high on the left)
N16_HOUSES = [(-80, 300, 260, '#F4C7B0', '#C26A5A'), (230, 260, 230, '#BFD9E8', '#5A6E8A'), (520, 320, 280, '#F7E3A8', '#B5654E'),
              (870, 280, 240, '#D6E8C8', '#7A5A4A'), (1180, 300, 250, '#F2C2CF', '#6A5A7A'), (1490, 270, 230, '#F4D9B8', '#A0584A')]

def n16_house(ctx, x, base, w, h, wall, roof):
    setc(ctx, wall); ctx.rectangle(x, base - h, w, h); ctx.fill()
    g = cairo.LinearGradient(x, 0, x + w, 0)
    g.add_color_stop_rgba(0, 1, 1, 1, 0.18); g.add_color_stop_rgba(1, 0, 0, 0, 0.12)
    ctx.rectangle(x, base - h, w, h); ctx.set_source(g); ctx.fill()
    setc(ctx, roof); poly(ctx, [(x - 24, base - h), (x + w / 2, base - h - w * 0.42), (x + w + 24, base - h)]); ctx.fill()
    for (fx, fy) in ((0.18, 0.28), (0.58, 0.28)):
        setc(ctx, '#FFFFFF'); ctx.rectangle(x + w * fx - 6, base - h + h * fy - 6, w * 0.26 + 12, h * 0.26 + 12); ctx.fill()
        vgrad(ctx, x + w * fx, base - h + h * fy, w * 0.26, h * 0.26, '#BFE3F7', '#8FB8D6'); ctx.rectangle(x + w * fx, base - h + h * fy, w * 0.26, h * 0.26); ctx.fill()
        setc(ctx, '#FFFFFF', 0.5); poly(ctx, [(x + w * fx, base - h + h * fy + h * 0.2), (x + w * fx + w * 0.12, base - h + h * fy), (x + w * fx + w * 0.18, base - h + h * fy), (x + w * fx, base - h + h * fy + h * 0.26)]); ctx.fill()
    setc(ctx, _darken(roof, 0.9)); rrect(ctx, x + w * 0.42, base - h * 0.36, w * 0.18, h * 0.36, 6); ctx.fill()

def round_tree(ctx, x, y, h, t=0.0, col='#6E9E58', seed=0):
    setc(ctx, '#6A4A32'); ctx.rectangle(x - h * 0.04, y - h * 0.45, h * 0.08, h * 0.45); ctx.fill()
    rng = np.random.default_rng(seed)
    sw = 4 * math.sin(t * 0.9 + seed)
    for _ in range(7):
        dx, dy, r = rng.uniform(-0.25, 0.25), rng.uniform(-0.85, -0.5), rng.uniform(0.18, 0.28)
        setc(ctx, _darken(col, rng.uniform(0.85, 1.05))); circle(ctx, x + dx * h + sw, y + dy * h, r * h); ctx.fill()
    setc(ctx, '#FFF2C0', 0.25); circle(ctx, x - h * 0.12 + sw, y - h * 0.78, h * 0.16); ctx.fill()

def suburb(ctx, t, pan=0.0, horizon=1060, golden=0.0, clouds=True):
    """pastel houses behind a lawn, a wide sidewalk in front (perspective joints). golden 0..1 = sunset light"""
    top = _mixc('#78C2EE', '#E07A6A', golden); low = _mixc('#FFE6C0', '#FFC27A', golden)
    g = cairo.LinearGradient(0, 0, 0, horizon); g.add_color_stop_rgba(0, *top); g.add_color_stop_rgba(1, *low)
    ctx.rectangle(-500, -500, 2100, horizon + 520); ctx.set_source(g); ctx.fill()
    sx, sy = lerp(200, 300, golden), lerp(330, horizon - 160, golden)
    glow(ctx, sx, sy, 520, '#FFF4D0', 0.75); setc(ctx, '#FFFBE8'); circle(ctx, sx, sy, 70); ctx.fill()
    if clouds:
        for j in range(5):
            cx = ((j * 290 + t * 8 - pan * 0.1) % 1600) - 250; cy = 180 + (j * 97) % 260
            setc(ctx, '#FFFFFF', 0.75)
            for (dx, dy, r) in ((0, 0, 60), (60, -20, 70), (130, 0, 55), (60, 20, 60)):
                circle(ctx, cx + dx, cy + dy, r); ctx.fill()
    base = horizon
    for (x, w, h, wall, roof) in N16_HOUSES:
        xx = ((x - pan * 0.6) % 1900) - 350
        n16_house(ctx, xx, base, w, h, wall, roof)
    for j in range(7):
        round_tree(ctx, ((j * 270 + 120 - pan * 0.6) % 1900) - 350, base + 10, 300 + (j * 53) % 90, t, seed=j)
    setc(ctx, '#8CBF6A'); ctx.rectangle(-500, base, 2100, 70); ctx.fill()
    setc(ctx, '#6FA352'); ctx.rectangle(-500, base + 56, 2100, 14); ctx.fill()
    g = cairo.LinearGradient(0, base + 70, 0, H)
    g.add_color_stop_rgba(0, *_mixc('#E9DCCB', '#E8B898', golden)); g.add_color_stop_rgba(1, *_mixc('#CDB9A4', '#B88A70', golden))
    ctx.rectangle(-500, base + 70, 2100, H); ctx.set_source(g); ctx.fill()
    vx = 540
    for q in range(-14, 15):                                                    # paving joints converging upward
        x0 = vx + q * 90 - (pan % 90)
        setc(ctx, '#A8957F', 0.45); ctx.set_line_width(3)
        ctx.move_to(vx + (x0 - vx) * 0.25, base + 70); ctx.line_to(vx + (x0 - vx) * 2.4, H + 40); ctx.stroke()
    for j in range(9):
        z = 1 + j * 0.6
        y = base + 70 + 1100 / z - 1100 / 5.8
        if base + 70 < y < H:
            setc(ctx, '#A8957F', 0.4); ctx.set_line_width(max(1, 4 / z ** 0.5)); ctx.move_to(-500, y); ctx.line_to(1600, y); ctx.stroke()

def n16_shadow(ctx, x, y, w, a=0.3):
    """soft contact shadow pushed to the right (sun on the left)"""
    x = x + w * 0.2
    g = cairo.RadialGradient(x, y, 0, x, y, w)
    g.add_color_stop_rgba(0, 0.35, 0.22, 0.15, a); g.add_color_stop_rgba(1, 0.35, 0.22, 0.15, 0)
    ctx.save(); ctx.translate(x, y); ctx.scale(1, 0.16); ctx.translate(-x, -y)
    circle(ctx, x, y, w); ctx.set_source(g); ctx.fill(); ctx.restore()

# ---------------------------------------------------------------- phones, selfies, feeds (generic, invented UI)
def phone_body(ctx, cx, cy, w, h, ang=0.0, col='#1C1D22'):
    """draws a phone centred at (cx, cy) and leaves the context transformed into screen space:
    returns (sx, sy, sw, sh) for the screen. Caller must ctx.restore() once when done."""
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(ang)
    setc(ctx, '#000000', 0.25); rrect(ctx, -w / 2 + 14, -h / 2 + 18, w, h, w * 0.12); ctx.fill()
    setc(ctx, col); rrect(ctx, -w / 2, -h / 2, w, h, w * 0.12); ctx.fill()
    setc(ctx, '#4A4C55'); ctx.set_line_width(3); rrect(ctx, -w / 2 + 2, -h / 2 + 2, w - 4, h - 4, w * 0.12); ctx.stroke()
    m = w * 0.045
    sx, sy, sw, sh = -w / 2 + m, -h / 2 + m * 2.6, w - 2 * m, h - m * 5.2
    setc(ctx, '#2A2C33'); circle(ctx, 0, -h / 2 + m * 1.3, m * 0.35); ctx.fill()               # front camera
    setc(ctx, '#2A2C33'); rrect(ctx, -w * 0.09, h / 2 - m * 2.0, w * 0.18, m * 0.9, m * 0.45); ctx.fill()  # home button
    return sx, sy, sw, sh

def pov_hands(ctx, cx, cy, w, h, skin='#C68A5E', ang=0.0):
    """two hands holding a phone from below (drawn over the phone's lower corners)"""
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(ang)
    for sx in (-1, 1):
        setc(ctx, _darken(skin, 0.92)); ellipse(ctx, sx * (w / 2 + 30), h / 2 + 90, 150, 170); ctx.fill()
        setc(ctx, skin)
        for k in range(3):
            ellipse(ctx, sx * (w / 2 + 6), h / 2 - 120 - k * 70, 34, 30); ctx.fill()
        ctx.save(); ctx.translate(sx * (w / 2 - 40), h / 2 - 10); ctx.rotate(-sx * 0.6)
        ellipse(ctx, 0, 0, 34, 80); ctx.fill(); ctx.restore()                                        # thumb
        setc(ctx, '#F2D2C0', 0.6); ctx.save(); ctx.translate(sx * (w / 2 - 52), h / 2 - 66); ctx.rotate(-sx * 0.6)
        ellipse(ctx, 0, 0, 16, 20); ctx.fill(); ctx.restore()
    ctx.restore()

def dog_ears(ctx, hx, hy, R, a=1.0, wiggle=0.0, tongue=0.0, mx=0.0):
    """generic filter overlay: floppy cartoon dog ears + nose (+ tongue) on a front-facing head of radius R"""
    for sx in (-1, 1):
        ctx.save(); ctx.translate(hx + sx * R * 0.72, hy - R * 0.62); ctx.rotate(sx * (0.5 + 0.12 * wiggle))
        setc(ctx, '#8A5A3A', a); ellipse(ctx, 0, R * 0.32, R * 0.34, R * 0.62); ctx.fill()
        setc(ctx, '#D99A86', a); ellipse(ctx, 0, R * 0.36, R * 0.18, R * 0.42); ctx.fill()
        ctx.restore()
    setc(ctx, '#2A1A16', a); ellipse(ctx, hx + mx, hy + R * 0.24, R * 0.2, R * 0.13); ctx.fill()
    setc(ctx, '#FFFFFF', 0.6 * a); ellipse(ctx, hx + mx - R * 0.06, hy + R * 0.2, R * 0.06, R * 0.035); ctx.fill()
    if tongue > 0:
        setc(ctx, '#F2708A', a); ellipse(ctx, hx + mx, hy + R * 0.62 + R * 0.12 * tongue, R * 0.14, R * 0.1 + R * 0.16 * tongue); ctx.fill()
        setc(ctx, '#C84A66', a); ctx.set_line_width(R * 0.03); ctx.move_to(hx + mx, hy + R * 0.56); ctx.line_to(hx + mx, hy + R * 0.7 + R * 0.12 * tongue); ctx.stroke()

def flower_crown(ctx, hx, hy, R, a=1.0, k=1.0):
    """a ring of little flowers around the top of a front-facing head; k 0..1 grows them in left to right"""
    cols = ('#FF8FA8', '#FFD36A', '#FFFFFF', '#C9A0F0', '#FF9E6A')
    n = 9
    for j in range(n):
        u = j / (n - 1)
        if u > k:
            break
        ang = math.pi * (1.12 + 0.76 * u)
        fx, fy = hx + math.cos(ang) * R * 0.95, hy + math.sin(ang) * R * 0.78 - R * 0.1
        setc(ctx, '#5A8A4A', a); ellipse(ctx, fx + R * 0.1, fy + R * 0.06, R * 0.1, R * 0.05); ctx.fill()
        c = cols[j % len(cols)]
        for p in range(5):
            pa = p * 2 * math.pi / 5 + j
            setc(ctx, c, a); circle(ctx, fx + math.cos(pa) * R * 0.075, fy + math.sin(pa) * R * 0.075, R * 0.07); ctx.fill()
        setc(ctx, '#FFC23A' if c != '#FFD36A' else '#E0703A', a); circle(ctx, fx, fy, R * 0.045); ctx.fill()

def selfie(ctx, x, y, w, h, look, bg=('#FFD1B8', '#FF9EAA'), ears=1.0, crown=0.0, t=0.0, tilt=0.0, tongue=0.0, peace=False, seed=0):
    """a square-ish selfie photo: head and shoulders of `look`, optional dog-ear filter / flower crown"""
    ctx.save(); rrect(ctx, x, y, w, h, 18); ctx.clip()
    vgrad(ctx, x, y, w, h, bg[0], bg[1])
    glow(ctx, x + w * 0.8, y + h * 0.15, w * 0.7, '#FFF4D8', 0.5)
    s = 0.48 * h / 140
    R = 70 * s
    hx, hy = x + w / 2 + 6 * math.sin(t * 1.3 + seed) * s, y + 0.47 * h
    p = n16_pose(look=(0.0, 0.0), blink=blink_at(t, seed), tilt=tilt, mouth=0.25 if tongue > 0 else 0.0,
                 arm_f=2.75 if peace else 0.08, elbow_f=0.6 if peace else 0.15)
    ctx.save(); ctx.translate(hx, hy); ctx.rotate(tilt * 0.4); ctx.translate(-hx, -hy)
    draw_character(ctx, hx, hy + 452 * s, s, look, dict(p, tilt=0.0), 0)
    if ears > 0:
        dog_ears(ctx, hx, hy, R, a=ears, wiggle=math.sin(t * 5 + seed), tongue=tongue)
    if crown > 0:
        flower_crown(ctx, hx, hy, R, a=1.0, k=crown)
    ctx.restore()
    if peace:                                                                    # two raised fingers next to the face
        fx, fy = hx + R * 1.7, hy - R * 0.2
        setc(ctx, look['skin']); circle(ctx, fx, fy + R * 0.5, R * 0.3); ctx.fill()
        for d in (-1, 1):
            ctx.save(); ctx.translate(fx + d * R * 0.1, fy + R * 0.3); ctx.rotate(d * 0.22)
            rrect(ctx, -R * 0.08, -R * 0.75, R * 0.16, R * 0.75, R * 0.08); ctx.fill(); ctx.restore()
    ctx.restore()

def heart(ctx, x, y, s, col='#FF4D6D', a=1.0):
    setc(ctx, col, a)
    ctx.move_to(x, y + s * 0.35)
    ctx.curve_to(x - s * 1.1, y - s * 0.35, x - s * 0.5, y - s * 1.05, x, y - s * 0.45)
    ctx.curve_to(x + s * 0.5, y - s * 1.05, x + s * 1.1, y - s * 0.35, x, y + s * 0.35)
    ctx.close_path(); ctx.fill()

def chat_icon(ctx, x, y, s, col='#3A3A40', a=1.0):
    setc(ctx, col, a); ctx.set_line_width(s * 0.16)
    ellipse(ctx, x, y, s * 0.55, s * 0.45); ctx.stroke()
    poly(ctx, [(x - s * 0.35, y + s * 0.3), (x - s * 0.5, y + s * 0.62), (x - s * 0.1, y + s * 0.42)]); ctx.fill()

def feed_post(ctx, x, y, w, name, ago, draw_photo, likes='', av='#F2A65A', a=1.0, liked=0.0):
    """one post of a generic photo feed: avatar, name, time, photo (draw_photo(ctx, x, y, w, h)), heart + comment, likes.
    returns the post's height."""
    ctx.save()
    setc(ctx, av, a); circle(ctx, x + 50, y + 50, 32); ctx.fill()
    setc(ctx, '#FFFFFF', a); circle(ctx, x + 50, y + 42, 12); ctx.fill(); ellipse(ctx, x + 50, y + 70, 20, 12); ctx.fill()
    ctx.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(30)
    setc(ctx, '#262626', a); ctx.move_to(x + 100, y + 48); ctx.show_text(name)
    ctx.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL); ctx.set_font_size(24)
    setc(ctx, '#8E8E8E', a); ctx.move_to(x + 100, y + 80); ctx.show_text(ago)
    ph = w
    ctx.save(); ctx.rectangle(x, y + 100, w, ph); ctx.clip(); draw_photo(ctx, x, y + 100, w, ph); ctx.restore()
    yy = y + 100 + ph + 50
    if liked > 0:
        heart(ctx, x + 44, yy, 26, '#FF3B5C', a)
    else:
        ctx.save(); setc(ctx, '#262626', a); ctx.set_line_width(5)
        ctx.move_to(x + 44, yy + 9); ctx.curve_to(x + 44 - 28, yy - 9, x + 44 - 13, yy - 27, x + 44, yy - 12)
        ctx.curve_to(x + 44 + 13, yy - 27, x + 44 + 28, yy - 9, x + 44, yy + 9); ctx.stroke(); ctx.restore()
    chat_icon(ctx, x + 112, yy - 6, 40, '#262626', a)
    if likes:
        ctx.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(26)
        setc(ctx, '#262626', a); ctx.move_to(x + 24, yy + 62); ctx.show_text(likes)
    ctx.restore()
    return 100 + ph + 120

def water_bottle(ctx, x, y, s, ang=0.0, fill=0.3, slosh=0.0, a=1.0):
    """a clear plastic water bottle, centre (x, y), height ~ 300*s, rotated by ang; water stays level-ish"""
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang)
    hb, wb = 300 * s, 92 * s
    ctx.save(); rrect(ctx, -wb / 2, -hb / 2 + 70 * s, wb, hb - 70 * s, 18 * s)
    ctx.move_to(-wb / 2, -hb / 2 + 80 * s); ctx.curve_to(-wb / 2, -hb / 2 + 40 * s, -18 * s, -hb / 2 + 30 * s, -18 * s, -hb / 2 + 12 * s)
    ctx.line_to(18 * s, -hb / 2 + 12 * s); ctx.curve_to(18 * s, -hb / 2 + 30 * s, wb / 2, -hb / 2 + 40 * s, wb / 2, -hb / 2 + 80 * s); ctx.close_path()
    ctx.clip()
    setc(ctx, '#DDEFFA', 0.55 * a); ctx.paint()
    # water: level in world space -> counter-rotate
    ctx.save(); ctx.rotate(-ang)
    lv = hb / 2 - hb * fill
    setc(ctx, '#5AB8F0', 0.75 * a)
    ctx.move_to(-300 * s, lv + 10 * s * math.sin(slosh)); ctx.curve_to(-100 * s, lv - 14 * s * slosh, 100 * s, lv + 14 * s * slosh, 300 * s, lv - 10 * s * math.sin(slosh))
    ctx.line_to(300 * s, 400 * s); ctx.line_to(-300 * s, 400 * s); ctx.close_path(); ctx.fill()
    ctx.restore()
    setc(ctx, '#FFFFFF', 0.55 * a); ctx.rectangle(-wb / 2 + 12 * s, -hb / 2 + 70 * s, 10 * s, hb - 100 * s); ctx.fill()
    for k in range(4):
        setc(ctx, '#A8C8DA', 0.5 * a); ctx.rectangle(-wb / 2, -hb / 2 + 110 * s + k * 34 * s, wb, 3 * s); ctx.fill()
    ctx.restore()
    setc(ctx, '#3A8AD6', a); ctx.rectangle(-wb / 2, -hb / 2 + 150 * s, wb, 60 * s); ctx.fill()             # blank label
    setc(ctx, '#FFFFFF', 0.85 * a); rrect(ctx, -wb / 2 + 14 * s, -hb / 2 + 170 * s, wb - 28 * s, 18 * s, 9 * s); ctx.fill()
    setc(ctx, '#2A6AB8', a); rrect(ctx, -22 * s, -hb / 2 - 14 * s, 44 * s, 30 * s, 6 * s); ctx.fill()           # cap
    setc(ctx, '#FFFFFF', 0.3 * a); ctx.rectangle(-22 * s, -hb / 2 - 4 * s, 44 * s, 4 * s); ctx.fill()
    ctx.restore()

def critter(ctx, x, y, s, t=0.0, hop=1.0, col='#FFA65A', blink=0.0, a=1.0):
    """an invented cute street creature (not from any game): round, two long ears, a leaf sprout, big eyes. feet at (x, y)"""
    b = abs(math.sin(t * 5)) * 26 * s * hop
    sq = 1 + 0.06 * math.cos(t * 10) * hop
    ctx.save(); ctx.translate(x, y - b)
    setc(ctx, '#000000', 0.18 * a); ellipse(ctx, 0, b, 60 * s, 10 * s); ctx.fill()
    ctx.scale(1 / sq, sq)
    for sx in (-1, 1):
        ctx.save(); ctx.translate(sx * 30 * s, -100 * s); ctx.rotate(sx * 0.35 + 0.08 * math.sin(t * 4 + sx))
        setc(ctx, _darken(col, 0.85), a); ellipse(ctx, 0, -40 * s, 17 * s, 46 * s); ctx.fill()
        setc(ctx, '#FFD8C8', a); ellipse(ctx, 0, -36 * s, 8 * s, 30 * s); ctx.fill(); ctx.restore()
    setc(ctx, col, a); ellipse(ctx, 0, -58 * s, 62 * s, 58 * s); ctx.fill()
    setc(ctx, '#FFF0DA', a); ellipse(ctx, 0, -38 * s, 38 * s, 30 * s); ctx.fill()
    setc(ctx, '#4E9A4A', a); ctx.save(); ctx.translate(0, -114 * s); ctx.rotate(0.4 + 0.1 * math.sin(t * 3))
    ellipse(ctx, 12 * s, -6 * s, 18 * s, 8 * s); ctx.fill(); ctx.restore()
    for sx in (-1, 1):
        setc(ctx, '#2A1A16', a); ellipse(ctx, sx * 22 * s, -68 * s, 11 * s, 14 * s * (1 - 0.9 * blink)); ctx.fill()
        if blink < 0.5:
            setc(ctx, '#FFFFFF', a); circle(ctx, sx * 22 * s + 4 * s, -73 * s, 4 * s); ctx.fill()
        setc(ctx, '#FF8A8A', 0.6 * a); ellipse(ctx, sx * 40 * s, -50 * s, 9 * s, 5 * s); ctx.fill()
    setc(ctx, '#2A1A16', a); ctx.set_line_width(3 * s); ctx.arc(0, -56 * s, 7 * s, 0.2, math.pi - 0.2); ctx.stroke()
    setc(ctx, _darken(col, 0.8), a); ellipse(ctx, -24 * s, -4 * s, 16 * s, 9 * s); ctx.fill(); ellipse(ctx, 24 * s, -4 * s, 16 * s, 9 * s); ctx.fill()
    ctx.restore()

def target_rings(ctx, x, y, r, t, col='#7CFF7A', a=1.0):
    """AR catch reticle: a ring that shrinks and resets around a target"""
    u = (t * 0.8) % 1
    ctx.save(); ctx.set_line_width(8)
    setc(ctx, '#FFFFFF', 0.8 * a); circle(ctx, x, y, r); ctx.stroke()
    setc(ctx, col, a * (0.4 + 0.6 * u)); circle(ctx, x, y, r * (1 - 0.6 * u)); ctx.stroke()
    ctx.restore()

def globe(ctx, cx, cy, r, rot=0.0, a=1.0):
    """a simple Earth: ocean, drifting cartoon continents, terminator shading, atmosphere rim"""
    glow(ctx, cx, cy, r * 1.35, '#9FD8FF', 0.35 * a)
    ctx.save(); circle(ctx, cx, cy, r); ctx.clip()
    g = cairo.RadialGradient(cx - r * 0.35, cy - r * 0.35, r * 0.1, cx, cy, r)
    g.add_color_stop_rgba(0, *hexc('#5EC2F2', a)); g.add_color_stop_rgba(1, *hexc('#1E5AA8', a)); ctx.set_source(g); ctx.paint()
    conts = [(-0.4, -0.3, 0.42, 0.3), (0.1, 0.25, 0.3, 0.42), (0.55, -0.35, 0.5, 0.28), (1.15, 0.2, 0.36, 0.3), (1.6, -0.2, 0.3, 0.4)]
    for (u, v, rw, rh) in conts:
        for wrap in (-2.4, 0, 2.4):
            px = cx + ((u + rot + 1.2) % 2.4 - 1.2 + wrap) * r
            setc(ctx, '#7DC36A', a)
            ellipse(ctx, px, cy + v * r, rw * r, rh * r); ctx.fill()
            ellipse(ctx, px + rw * r * 0.6, cy + v * r + rh * r * 0.5, rw * r * 0.5, rh * r * 0.6); ctx.fill()
    g = cairo.LinearGradient(cx - r, 0, cx + r, 0)
    g.add_color_stop_rgba(0, 1, 1, 0.9, 0.18 * a); g.add_color_stop_rgba(0.55, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0.05, 0.02, 0.15, 0.45 * a)
    ctx.set_source(g); ctx.paint()
    ctx.restore()
    setc(ctx, '#CFEFFF', 0.8 * a); ctx.set_line_width(5); circle(ctx, cx, cy, r); ctx.stroke()

def footprint(ctx, x, y, s, ang, col='#FFFFFF', a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang)
    setc(ctx, col, a); ellipse(ctx, 0, 0, 7 * s, 12 * s); ctx.fill(); ellipse(ctx, 0, 15 * s, 5 * s, 6 * s); ctx.fill()
    ctx.restore()

def boombox(ctx, x, y, s, t, beat=0.0, col='#E2574C', a=1.0):
    """a retro boombox centred at (x, y): speakers pulse with the beat"""
    ctx.save(); ctx.translate(x, y)
    setc(ctx, '#2A2A30', a); ctx.set_line_width(8 * s); ctx.move_to(-180 * s, -150 * s); ctx.curve_to(-160 * s, -230 * s, 160 * s, -230 * s, 180 * s, -150 * s); ctx.stroke()
    setc(ctx, '#000000', 0.25 * a); rrect(ctx, -300 * s + 10, -150 * s + 14, 600 * s, 300 * s, 30 * s); ctx.fill()
    setc(ctx, col, a); rrect(ctx, -300 * s, -150 * s, 600 * s, 300 * s, 30 * s); ctx.fill()
    setc(ctx, '#FFFFFF', 0.18 * a); rrect(ctx, -290 * s, -142 * s, 580 * s, 60 * s, 24 * s); ctx.fill()
    for sx in (-1, 1):
        cx = sx * 175 * s
        pr = 92 * s * (1 + 0.06 * beat)
        setc(ctx, '#2A2A30', a); circle(ctx, cx, 20 * s, 100 * s); ctx.fill()
        setc(ctx, '#45454E', a); circle(ctx, cx, 20 * s, pr * 0.8); ctx.fill()
        setc(ctx, '#1A1A20', a); circle(ctx, cx, 20 * s, pr * 0.35); ctx.fill()
        setc(ctx, '#FFFFFF', 0.15 * a); circle(ctx, cx - 20 * s, 0, pr * 0.2); ctx.fill()
    setc(ctx, '#2A2A30', a); rrect(ctx, -60 * s, -40 * s, 120 * s, 120 * s, 10 * s); ctx.fill()
    setc(ctx, '#F4E9DA', a); rrect(ctx, -48 * s, -10 * s, 96 * s, 56 * s, 6 * s); ctx.fill()               # cassette
    for sx in (-1, 1):
        setc(ctx, '#2A2A30', a); circle(ctx, sx * 22 * s, 18 * s, 10 * s); ctx.fill()
    for k in range(5):
        setc(ctx, '#F4E9DA', a); rrect(ctx, -110 * s + k * 48 * s, -128 * s, 36 * s, 26 * s, 6 * s); ctx.fill()
    ctx.restore()

def music_note(ctx, x, y, s, col='#FFFFFF', a=1.0, double=False):
    setc(ctx, col, a)
    ctx.save(); ctx.translate(x, y); ctx.rotate(-0.35); ellipse(ctx, 0, 0, 16 * s, 11 * s); ctx.fill(); ctx.restore()
    ctx.rectangle(x + 11 * s, y - 62 * s, 6 * s, 62 * s); ctx.fill()
    if double:
        ctx.save(); ctx.translate(x + 50 * s, y - 8 * s); ctx.rotate(-0.35); ellipse(ctx, 0, 0, 16 * s, 11 * s); ctx.fill(); ctx.restore()
        ctx.rectangle(x + 61 * s, y - 70 * s, 6 * s, 62 * s); ctx.fill()
        poly(ctx, [(x + 11 * s, y - 62 * s), (x + 67 * s, y - 70 * s), (x + 67 * s, y - 56 * s), (x + 11 * s, y - 48 * s)]); ctx.fill()
    else:
        ctx.move_to(x + 17 * s, y - 62 * s); ctx.curve_to(x + 40 * s, y - 50 * s, x + 44 * s, y - 34 * s, x + 32 * s, y - 20 * s)
        ctx.curve_to(x + 36 * s, y - 36 * s, x + 30 * s, y - 44 * s, x + 17 * s, y - 46 * s); ctx.close_path(); ctx.fill()

def eq_bars(ctx, x, y, w, h, t, n=9, col='#FFD36A', a=1.0, seed=0):
    """equalizer bars that move the same way for the same t (same song everywhere)"""
    bw = w / n
    for j in range(n):
        v = 0.25 + 0.75 * abs(math.sin(t * (3.1 + (j % 4) * 0.7) + j * 1.3)) * (0.6 + 0.4 * math.sin(t * 2.0 + j))
        setc(ctx, col, a); rrect(ctx, x + j * bw + bw * 0.15, y - h * v, bw * 0.7, h * v, bw * 0.2); ctx.fill()

def polaroid(ctx, cx, cy, w, ang, draw_photo, a=1.0, cap=''):
    """an instant photo with a thick white frame; draw_photo(ctx, x, y, w, h) fills the picture area"""
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(ang)
    h = w * 1.2
    setc(ctx, '#000000', 0.3 * a); rrect(ctx, -w / 2 + 14, -h / 2 + 18, w, h, 6); ctx.fill()
    setc(ctx, '#FBF8F2', a); rrect(ctx, -w / 2, -h / 2, w, h, 6); ctx.fill()
    m = w * 0.06
    ctx.save(); ctx.rectangle(-w / 2 + m, -h / 2 + m, w - 2 * m, w - 2 * m); ctx.clip()
    draw_photo(ctx, -w / 2 + m, -h / 2 + m, w - 2 * m, w - 2 * m); ctx.restore()
    if cap:
        ctx.select_font_face('Patrick Hand'); ctx.set_font_size(w * 0.09); setc(ctx, '#3A3A44', a)
        ext = ctx.text_extents(cap); ctx.move_to(-ext.x_advance / 2, h / 2 - m * 1.4); ctx.show_text(cap)
    ctx.restore()
