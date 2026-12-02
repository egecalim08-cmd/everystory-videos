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
