"""Scenes for the three space videos. Each scene: fn(f, lt, d) with lt = time since line start, d = line duration."""
import math, numpy as np, cv2, cairo
from space import *

# ------------------------------------------------------------------ shared assets (lazy)
A = {}
def asset(name):
    if name in A: return A[name]
    if name == "stars": A[name] = Stars(1)
    elif name == "stars2": A[name] = Stars(7, 3200)
    elif name == "neb": A[name] = nebula(3)
    elif name == "neb_blue": A[name] = nebula(12, (150, 70, 30), (120, 30, 80), 0.5)
    elif name == "neb_gold": A[name] = nebula(19, (40, 90, 160), (110, 50, 120), 0.45)
    elif name == "sun": A[name] = Sun(900)
    elif name == "earth": A[name] = Planet(tex_earth(), 900, clouds=tex_clouds(), atmo=(255, 170, 90), spec=0.25)
    elif name == "moon": A[name] = Planet(tex_moon(), 800, atmo=(80, 80, 80), atmo_k=0.1, night=0.01)
    elif name == "galaxy": A[name] = Galaxy()
    elif name == "andromeda":
        A[name] = Galaxy(150000, 2, 31, 5.0, (120, 160, 210), (255, 210, 190), spread=0.5); A[name].col[:int(150000*0.22)] *= 0.55
    elif name == "jupiter": A[name] = Planet(tex_bands([(0, (140, 190, 225)), (0.2, (90, 130, 180)), (0.35, (200, 225, 240)), (0.5, (70, 110, 170)), (0.65, (190, 215, 235)), (0.8, (100, 145, 190)), (1, (150, 190, 220))], freq=2.0, spot=(0.62, 0.3, 0.05, 0.04, (60, 80, 190))), 900, atmo=(150, 170, 200), atmo_k=0.4)
    elif name == "saturn": A[name] = Planet(tex_bands([(0, (150, 200, 225)), (0.3, (120, 175, 210)), (0.5, (170, 215, 235)), (0.7, (110, 165, 200)), (1, (160, 205, 228))], seed=6, freq=1.5, turb=0.03), 700, atmo=(160, 200, 230), atmo_k=0.4)
    elif name == "europa": A[name] = Planet(tex_europa(), 900, atmo=(230, 220, 210), atmo_k=0.25, night=0.02)
    elif name == "enceladus": A[name] = Planet(tex_noise([(0, (225, 225, 220)), (0.6, (250, 248, 245)), (1, (255, 255, 255))], seed=44), 900, atmo=(255, 230, 210), atmo_k=0.4, night=0.02)
    elif name == "titan": A[name] = Planet(tex_bands([(0, (40, 120, 200)), (0.5, (60, 150, 220)), (1, (40, 125, 205))], seed=9, freq=1.2, turb=0.1), 900, atmo=(70, 160, 255), atmo_k=1.6, night=0.03)
    elif name == "venus": A[name] = Planet(tex_noise([(0, (90, 170, 215)), (0.45, (140, 210, 240)), (0.75, (175, 230, 250)), (1, (210, 245, 255))], seed=61, base=3, aspect=4), 900, atmo=(150, 220, 255), atmo_k=0.8, night=0.02)
    elif name == "hotblue": A[name] = Planet(tex_bands([(0, (150, 70, 20)), (0.25, (210, 110, 35)), (0.5, (140, 60, 15)), (0.75, (230, 140, 60)), (1, (160, 75, 25))], seed=71, freq=2.5, turb=0.12), 900, atmo=(255, 170, 90), atmo_k=1.0)
    elif name == "neutron": A[name] = Planet(tex_noise([(0, (255, 220, 190)), (1, (255, 250, 240))], seed=3), 400, emissive=True)
    elif name == "bh": A[name] = BlackHole(900)
    elif name == "web": A[name] = cosmic_web()
    elif name == "gsprites": A[name] = galaxy_sprites()
    elif name == "exos":
        A[name] = [Planet(tex, 160, atmo=at, atmo_k=0.6) for tex, at in (
            (tex_earth(41), (255, 170, 90)), (tex_bands([(0, (80, 120, 200)), (0.5, (120, 170, 230)), (1, (70, 110, 190))], 42, 0.1, 2), (120, 170, 230)),
            (tex_noise([(0, (40, 40, 120)), (1, (90, 120, 230))], 43), (60, 90, 255)), (tex_bands([(0, (200, 160, 120)), (0.5, (240, 210, 170)), (1, (190, 150, 110))], 44, 0.08, 3), (255, 210, 160)),
            (tex_moon(45), (120, 120, 120)), (tex_noise([(0, (60, 60, 70)), (0.5, (40, 90, 200)), (1, (90, 200, 255))], 46), (60, 140, 255)),
            (tex_bands([(0, (150, 70, 20)), (0.5, (220, 130, 50)), (1, (140, 60, 15))], 47, 0.1, 2), (255, 170, 90)), (tex_noise([(0, (210, 220, 230)), (1, (250, 250, 255))], 48), (255, 230, 220)))]
    return A[name]

def cosmic_web(S=1600):
    n = fbm(S, S, 7, 3, 91, 0.55)
    ridge = (1 - np.abs(n * 2 - 1)) ** 8
    n2 = fbm(S, S, 7, 6, 92, 0.55); ridge2 = (1 - np.abs(n2 * 2 - 1)) ** 10
    m = np.clip(ridge * 0.8 + ridge2 * 0.6, 0, 1)
    pts = (np.random.default_rng(93).random((S, S)) < m * 0.06).astype(np.float32)
    img = cv2.GaussianBlur(pts, (0, 0), 0.8) * 3 + cv2.GaussianBlur(m, (0, 0), 3) * 0.55
    col = img[..., None] * np.array((255, 190, 170), np.float32)
    col += cv2.GaussianBlur(m, (0, 0), 12)[..., None] * np.array((140, 60, 90), np.float32) * 0.8
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    d = np.sqrt((xx - S / 2) ** 2 + (yy - S / 2) ** 2) / (S / 2)
    col *= np.clip((1 - d) * 6, 0, 1)[..., None]
    return np.clip(col, 0, 255).astype(np.uint8)

def galaxy_sprites(n=26, size=180):
    out = []
    r = np.random.default_rng(5)
    for k in range(n):
        g = Galaxy(9000, int(r.integers(2, 4)), seed=100 + k, wind=float(r.uniform(3, 6)),
                   core=(170, 210, 255), arm=tuple(float(x) for x in (r.uniform(200, 255), r.uniform(190, 225), r.uniform(170, 220))))
        canvas = np.zeros((H, W, 4), np.uint8)
        g.draw(canvas, W / 2, H / 2, size * 0.45, float(r.uniform(0, 6)), float(r.uniform(0, 1.3)), float(r.uniform(0, 3)), res=1)
        x0, y0 = W // 2 - size // 2, H // 2 - size // 2
        out.append(canvas[y0:y0 + size, x0:x0 + size, :3].copy())
    return out

def bg(f, t, neb="neb", drift=(0.0, 0.0), zoom=1.0, stars="stars", nalpha=1.0):
    draw_bg(f, asset(neb), dx=drift[0] * 0.5, dy=drift[1] * 0.5, zoom=1.0 + (zoom - 1) * 0.3, alpha=nalpha)
    asset(stars).draw(f, drift[0], drift[1], zoom)

def paste_add(f, img, cx, cy, scale=1.0, alpha=1.0):
    s = int(img.shape[0] * scale)
    if s < 2: return
    im = cv2.resize(img, (s, s), interpolation=cv2.INTER_AREA)
    x0, y0 = int(cx - s / 2), int(cy - s / 2)
    xa, ya, x1, y1 = max(0, x0), max(0, y0), min(W, x0 + s), min(H, y0 + s)
    if x1 <= xa or y1 <= ya: return
    sub = im[ya - y0:y1 - y0, xa - x0:x1 - x0]
    if alpha < 1: sub = (sub.astype(np.float32) * alpha).astype(np.uint8)
    f[ya:y1, xa:x1, :3] = cv2.add(f[ya:y1, xa:x1, :3], sub)

def pop(lt, at, dur=0.25):
    u = clamp((lt - at) / dur)
    return u, 1 + 0.35 * (1 - eout(u)) if u > 0 else 0

def tag(f, txt, x, y, lt, at=0.15, size=64, color=(1, 1, 1), sub=None):
    u = clamp((lt - at) / 0.22)
    if u <= 0: return
    label(f, txt, x, y + 30 * (1 - eout(u)), size, color, alpha=u)
    if sub: label(f, sub, x, y + size * 0.95 + 30 * (1 - eout(u)), int(size * 0.55), (0.85, 0.9, 1.0), alpha=u, outline=7)

def light_pulse(f, p0, p1, u, col=(120, 220, 255), trail=0.18):
    """a glowing light packet travelling from p0 to p1 (u 0..1)"""
    for k in range(14):
        uu = u - trail * k / 14
        if uu < 0: break
        x = lerp(p0[0], p1[0], uu); y = lerp(p0[1], p1[1], uu)
        add_glow(f, x, y, 26 * (1 - k / 16), tuple(c * (1 - k / 14) for c in col), 0.9)
    x = lerp(p0[0], p1[0], u); y = lerp(p0[1], p1[1], u)
    cv2.circle(f, (int(x), int(y)), 7, (255, 255, 255, 255), -1, cv2.LINE_AA)

def counter(f, value_txt, x, y, size=120, color=(1, 0.86, 0.3), sub=None):
    label(f, value_txt, x, y, size, color, outline=14)
    if sub: label(f, sub, x, y + size * 0.8, int(size * 0.42), (1, 1, 1), outline=8)

def fmt_int(v): return f"{int(v):,}"

# ================================================================== VIDEO 1: how big is space
def s1_l0(f, lt, d):
    u = ease(prog(lt, 0.2, d - 0.3))
    bg(f, lt, drift=(0, u * 900))
    sy = 1560 + u * 500; ty = lerp(-300, 380, u)
    sun_y = sy
    if sun_y < H + 60:
        add_glow(f, 540, sun_y, 40, (60, 170, 255), 1.6)
        cv2.circle(f, (540, int(sun_y)), 9, (190, 240, 255, 255), -1, cv2.LINE_AA)
        tag(f, "SUN", 540, sun_y + 90, lt, 0.1, 56, (1, 0.85, 0.4), "= 1 grain of sand")
    top = max(ty, 0)
    line2d(f, [(540, min(sun_y, H + 20) - 20), (540, top + 40)], (1, 1, 1), 4, 0.6, dash=[18, 16])
    if ty > -40:
        add_glow(f, 540, ty, 34, (255, 210, 170), 1.4)
        cv2.circle(f, (540, int(ty)), 8, (255, 245, 235, 255), -1, cv2.LINE_AA)
        tag(f, "NEAREST STAR", 540, ty - 90, lt, d * 0.7, 54, (0.7, 0.85, 1))
    km = 29.0 * u
    counter(f, f"{km:.0f} KM", 540, 960, 150, (1, 0.86, 0.3), "between two grains of sand")

def s1_l1(f, lt, d):
    u = ease(lt / d)
    bg(f, lt, "neb_blue", drift=(lt * 20, lt * 10), zoom=1 - u * 0.1)
    asset("earth").draw(f, 540, 960, lerp(520, 14, u), 1 + lt * 0.2, light=(-0.7, -0.3, 0.6), glow=u < 0.8)
    if u > 0.75:
        circle2d(f, 540, 960, 40, (1, 0.86, 0.3), 3, clamp((u - 0.75) * 5), dash=[8, 8])

def s1_l2(f, lt, d):
    bg(f, lt, drift=(0, -lt * 15))
    sun = asset("sun"); sun.draw(f, 540, 180, 760, lt * 0.05)
    earth = asset("earth"); earth.draw(f, 540, 1560, 230, 2.0 + lt * 0.3, light=(0, -1, 0.4))
    tag(f, "EARTH", 540, 1760, lt, 0.1, 50)
    u = prog(lt, 0.3, d - 0.2)
    light_pulse(f, (540, 560), (540, 1440), ease(u))
    sec = 500 * ease(u)
    counter(f, f"{int(sec // 60)}:{int(sec % 60):02d}", 540, 980, 150, (1, 0.86, 0.3), "minutes at the speed of light")

def s1_l3(f, lt, d):
    bg(f, lt, drift=(0, lt * 25))
    add_glow(f, 540, 1700, 60, (60, 170, 255), 1.5); cv2.circle(f, (540, 1700), 12, (200, 245, 255, 255), -1, cv2.LINE_AA)
    tag(f, "SUN", 540, 1800, lt, 0.05, 48, (1, 0.85, 0.4))
    star_point(f, 540, 260, 9, (255, 220, 200), 1.2)
    tag(f, "PROXIMA CENTAURI", 540, 380, lt, 0.2, 46, (0.75, 0.85, 1))
    u = ease(prog(lt, 0.25, d - 0.15))
    light_pulse(f, (540, 1640), (540, 320), u, (255, 220, 160))
    counter(f, f"{4.2 * u:.1f} YEARS", 540, 980, 140, (1, 0.86, 0.3), "at the speed of light")

def s1_l4(f, lt, d):
    bg(f, lt, "neb_blue", drift=(lt * 6, 0), nalpha=0.6)
    g = asset("galaxy")
    sc = 470 + lt * 10
    g.draw(f, 540, 930, sc, rot=lt * 0.08, tilt=0.55, yaw=0.3)
    u = ease(prog(lt, 0.3, 0.9))
    x0, x1 = 540 - sc * u, 540 + sc * u
    line2d(f, [(x0, 1330), (x1, 1330)], (1, 1, 1), 5, 0.9)
    line2d(f, [(x0, 1305), (x0, 1355)], (1, 1, 1), 5, u); line2d(f, [(x1, 1305), (x1, 1355)], (1, 1, 1), 5, u)
    tag(f, "100,000 LIGHT-YEARS", 540, 1410, lt, 0.6, 62, (1, 0.86, 0.3))
    tag(f, "THE MILKY WAY", 540, 400, lt, 0.1, 70)

def s1_l5(f, lt, d):
    bg(f, lt, "neb_blue", nalpha=0.5)
    u = ease(lt / d)
    g = asset("galaxy")
    g.draw(f, 540 - 420 * u, 930 + 160 * u, lerp(500, 1500, u), rot=0.3 + lt * 0.08, tilt=0.55, yaw=0.3)
    tag(f, "HUNDREDS OF BILLIONS", 540, 420, lt, 0.4, 70, (1, 0.86, 0.3), "of stars")

def s1_l6(f, lt, d):
    bg(f, lt, "neb", nalpha=0.4)
    u = ease(lt / d)
    sp = asset("gsprites")
    r = np.random.default_rng(3)
    zoom = lerp(1.7, 0.55, u)
    for k in range(70):
        x = r.uniform(-700, 700); y = r.uniform(-1200, 1200); s = r.uniform(0.25, 0.9)
        px, py = 540 + x * zoom, 960 + y * zoom
        if -150 < px < W + 150 and -150 < py < H + 150:
            paste_add(f, sp[k % len(sp)], px, py, s * zoom, clamp(u * 3 - 0.2 + (k % 5) * 0.05))
    g = asset("galaxy")
    g.draw(f, 540, 960, lerp(420, 110, u), rot=0.5 + lt * 0.08, tilt=0.55, yaw=0.3)
    if u > 0.55:
        circle2d(f, 540, 960, lerp(420, 110, u) * 1.2, (1, 0.86, 0.3), 4, clamp((u - 0.55) * 4), dash=[14, 10])
        label(f, "YOU ARE HERE", 540, 960 + lerp(420, 110, u) * 1.2 + 50, 40, (1, 0.86, 0.3), clamp((u - 0.55) * 4), outline=7)

def s1_l7(f, lt, d):
    bg(f, lt, "neb_gold", drift=(lt * 8, 0), nalpha=0.7)
    g = asset("andromeda")
    g.draw(f, 540, 520, 560 + lt * 8, rot=lt * 0.06, tilt=1.22, yaw=-0.55)
    tag(f, "ANDROMEDA", 540, 170, lt, 0.1, 64)
    earth = asset("earth"); earth.draw(f, 540, 1650, 170, 1.0 + lt * 0.2, light=(0, -1, 0.5))
    u = ease(prog(lt, 0.3, d - 0.1))
    light_pulse(f, (540, 640), (540, 1560), u, (255, 210, 170))
    counter(f, fmt_int(2_500_000 * u), 540, 1030, 130, (1, 0.86, 0.3), "years of travel")

def s1_l8(f, lt, d):
    bg(f, lt, drift=(-lt * 10, 0))
    earth = asset("earth")
    earth.draw(f, 540, 1020, 1000, 3.4 + lt * 0.12, light=(-0.95, -0.2, 0.25))
    tag(f, "NO HUMANS YET", 540, 360, lt, 0.3, 66, (1, 0.86, 0.3))

def s1_l9(f, lt, d):
    bg(f, lt, nalpha=0.3)
    web = asset("web"); u = ease(lt / d)
    sc = lerp(0.62, 0.56, u)
    draw_bg(f, web, zoom=sc, rot=lt * 3, border=cv2.BORDER_CONSTANT)
    R = 1600 * sc / 2
    circle2d(f, 540, 960, R, (0.7, 0.8, 1), 3, 0.5)
    a = ease(prog(lt, 0.4, 1.0))
    line2d(f, [(540 - R * a, 960), (540 + R * a, 960)], (1, 0.86, 0.3), 5, 0.95)
    tag(f, "93 BILLION LIGHT-YEARS", 540, 960 + R + 80, lt, 0.8, 58, (1, 0.86, 0.3))
    tag(f, "THE OBSERVABLE UNIVERSE", 540, 960 - R - 80, lt, 0.1, 56)

def s1_l10(f, lt, d):
    web = asset("web"); u = ease(lt / d)
    sc = lerp(0.56, 0.38, u)
    draw_bg(f, web, zoom=sc, rot=12 + lt * 3, border=cv2.BORDER_CONSTANT)
    R = 1600 * sc / 2
    circle2d(f, 540, 960, R, (0.7, 0.8, 1), 4, 0.7)
    for k in range(8):
        a = k / 8 * 2 * math.pi + lt * 0.3
        label(f, "?", 540 + math.cos(a) * (R + 230), 960 + math.sin(a) * (R + 230), 90, (0.6, 0.7, 1.0), clamp(u * 3 - k * 0.2) * 0.8, outline=0)

def s1_l11(f, lt, d):
    u = ease(lt / d)
    web = asset("web"); sc = lerp(0.38, 0.06, u)
    draw_bg(f, web, zoom=sc, rot=20 + lt * 3, border=cv2.BORDER_CONSTANT)
    asset("stars").draw(f, 0, 0, 1.0, alpha=0.3 * u)
    label(f, "?", 540, 960, int(lerp(120, 520, u)), (1, 1, 1), clamp(u * 2 - 0.4) * 0.9, outline=0)

def s1_l12(f, lt, d):
    bg(f, lt)
    earth = asset("earth")
    earth.draw(f, 540, 1900, 1500, 4.0 + lt * 0.05, light=(0.2, -1, 0.15))
    add_glow(f, 540, 1160, 120, (90, 200, 255), 0.8)

V1 = [s1_l0, s1_l1, s1_l2, s1_l3, s1_l4, s1_l5, s1_l6, s1_l7, s1_l8, s1_l9, s1_l10, s1_l11, s1_l12]

# ================================================================== VIDEO 2: are we alone
def s2_l0(f, lt, d):
    bg(f, lt, "neb_blue", drift=(lt * 10, 0))
    asset("jupiter").draw(f, 860, 300, 1300, lt * 0.03, light=(-0.8, 0.2, 0.5))
    asset("europa").draw(f, 520, 1160, lerp(820, 900, lt / d), 1.0 + lt * 0.08, light=(-0.8, -0.2, 0.55))
    tag(f, "MORE WATER THAN EARTH", 540, 1700, lt, 0.4, 62, (0.45, 0.8, 1.0))

def s2_l1(f, lt, d):
    bg(f, lt, "neb_blue")
    cx, cy, R = 540, 980, 430
    u = ease(prog(lt, 0.0, d * 0.7))
    # whole moon, then a wedge opens to show the layers
    asset("europa").draw(f, cx, cy, R * 2, 1.2 + lt * 0.05, light=(-0.8, -0.2, 0.55), glow=False)
    surf, ctx = cairo_ctx(f)
    a0, a1 = -math.pi / 2, -math.pi / 2 + u * math.pi * 0.75
    for rr, col in ((R, (0.85, 0.93, 1.0)), (R * 0.88, (0.05, 0.25, 0.6)), (R * 0.70, (0.45, 0.32, 0.22)), (R * 0.32, (0.65, 0.5, 0.35))):
        ctx.move_to(cx, cy); ctx.arc(cx, cy, rr, a0, a1); ctx.close_path(); ctx.set_source_rgb(*col); ctx.fill()
    surf.flush()
    if u > 0.55:
        al = clamp((u - 0.55) * 4)
        for k, (txt, col) in enumerate((("ICE SHELL", (0.85, 0.95, 1)), ("OCEAN", (0.25, 0.6, 1)), ("ROCK", (0.85, 0.65, 0.45)))):
            y = 1560 + k * 95
            circle2d(f, 330, y, 26, col, 0, al, fill=True)
            label(f, txt, 360, y, 58, col, al, outline=8, align="left")

def s2_l2(f, lt, d):
    bg(f, lt, "neb_blue")
    asset("jupiter").draw(f, 540, 900, 1050, lt * 0.04, light=(-0.7, -0.2, 0.6))
    u = lt / d
    ex = lerp(-100, 1180, u)
    asset("europa").draw(f, ex, 1540, 170, 1.0, light=(-0.7, -0.2, 0.6))
    tag(f, "JUPITER", 540, 280, lt, 0.1, 64)
    label(f, "EUROPA", ex, 1680, 44, (0.8, 0.9, 1), outline=7)

def s2_l3(f, lt, d):
    # under the ice: a dark ocean with light shafts and drifting particles
    yy = np.linspace(0, 1, H)[:, None]
    grad = (np.array((70, 30, 5), np.float32) * (1 - yy) + np.array((25, 8, 0), np.float32) * yy)
    f[:, :, :3] = np.broadcast_to(grad[:, None, :] if grad.ndim == 2 else grad, (H, W, 3)).astype(np.uint8) if False else np.repeat(grad[:, None, :], W, 1).reshape(H, W, 3).astype(np.uint8)
    surf, ctx = cairo_ctx(f)
    for k, x in enumerate((300, 520, 700)):
        gr = cairo.LinearGradient(x, 0, x + 120, 1500)
        gr.add_color_stop_rgba(0, 0.6, 0.85, 1.0, 0.22 + 0.06 * math.sin(lt * 2 + k)); gr.add_color_stop_rgba(1, 0.6, 0.85, 1.0, 0)
        ctx.move_to(x - 30, 0); ctx.line_to(x + 40, 0); ctx.line_to(x + 260, 1600); ctx.line_to(x - 120, 1600); ctx.close_path()
        ctx.set_source(gr); ctx.fill()
    # ice ceiling
    ctx.rectangle(0, 0, W, 120); ctx.set_source_rgba(0.82, 0.92, 1.0, 0.9); ctx.fill()
    r = np.random.default_rng(4)
    for k in range(160):
        x = (r.uniform(0, W) + lt * r.uniform(-15, 15)) % W
        y = (r.uniform(0, H) - lt * r.uniform(10, 40)) % H
        ctx.arc(x, y, r.uniform(1, 3.5), 0, 2 * math.pi); ctx.set_source_rgba(0.7, 0.9, 1.0, r.uniform(0.2, 0.7)); ctx.fill()
    surf.flush()
    label(f, "?", 540, 1100, 300, (0.6, 0.85, 1), 0.25 + 0.1 * math.sin(lt * 3), outline=0)
    tag(f, "ALIEN LIFE?", 540, 400, lt, 0.4, 72, (0.45, 0.85, 1.0))

def plume(f, cx, cy, lt, n=500, spread=0.35, length=900, seed=1, direction=math.pi / 2, scale=1.0):
    r = np.random.default_rng(seed)
    ang = direction + r.normal(0, spread, n); sp = r.uniform(0.3, 1, n); ph = r.random(n)
    u = (ph + lt * 0.35 * sp) % 1.0
    xs = cx + np.cos(ang) * u * length * scale; ys = cy + np.sin(ang) * u * length * scale
    surf, ctx = cairo_ctx(f)
    for x, y, uu in zip(xs, ys, u):
        ctx.arc(x, y, 2.6 * scale + 3 * uu, 0, 2 * math.pi); ctx.set_source_rgba(0.88, 0.95, 1.0, 0.8 * (1 - uu) ** 0.7); ctx.fill()
    surf.flush()

def s2_l4(f, lt, d):
    bg(f, lt, "neb")
    sat = asset("saturn")
    ring(f, 820, 330, 560, 820, -12, (150, 190, 215), 0.7, front=False)
    sat.draw(f, 820, 330, 700, lt * 0.04, light=(-0.6, 0.2, 0.7))
    ring(f, 820, 330, 560, 820, -12, (150, 190, 215), 0.7, front=True)
    asset("enceladus").draw(f, 520, 1060, 700, 0.5 + lt * 0.05, light=(-0.7, -0.1, 0.7))
    for k, (dx, sd) in enumerate(((-90, 1), (-20, 2), (60, 3), (130, 4))):
        plume(f, 520 + dx, 1060 + 330, lt, 260, 0.16, 650, sd, math.pi / 2 + (dx / 800))
    tag(f, "ENCELADUS", 540, 1780, lt, 0.1, 64)

def craft(f, x, y, s=1.0, rot=0.0):
    surf, ctx = cairo_ctx(f)
    ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    ctx.set_source_rgb(0.25, 0.25, 0.28); ctx.rectangle(-8, -150, 16, 300); ctx.fill()              # boom
    ctx.set_source_rgb(0.85, 0.66, 0.2); ctx.rectangle(-60, -40, 120, 110); ctx.fill()              # gold body
    ctx.set_source_rgb(0.95, 0.8, 0.35); ctx.rectangle(-60, -40, 40, 110); ctx.fill()
    ctx.save(); ctx.translate(0, -70); ctx.scale(1, 0.35)
    ctx.arc(0, 0, 130, 0, 2 * math.pi); ctx.set_source_rgb(0.92, 0.92, 0.94); ctx.fill()
    ctx.arc(0, 0, 130, 0, 2 * math.pi); ctx.set_source_rgb(0.6, 0.6, 0.65); ctx.set_line_width(8); ctx.stroke()
    ctx.restore()
    ctx.set_source_rgb(0.4, 0.4, 0.45); ctx.rectangle(-4, -110, 8, 50); ctx.fill()
    surf.flush()

def s2_l5(f, lt, d):
    bg(f, lt, "neb_blue", drift=(-lt * 60, 0))
    plume(f, 540, 1900, lt, 900, 0.5, 2000, 7, -math.pi / 2, 1.6)
    u = lt / d
    craft(f, lerp(-200, 1250, u), lerp(1250, 700, u), 1.3, -0.35)
    tag(f, "SALT", 300, 420, lt, d * 0.45, 72, (1, 0.86, 0.3))
    tag(f, "ORGANIC\nMOLECULES", 760, 470, lt, d * 0.62, 62, (0.5, 1, 0.6))

def s2_l6(f, lt, d):
    # Titan's surface: orange haze, methane lake, rain
    yy = np.linspace(0, 1, H)[:, None]
    sky = np.array((40, 120, 210), np.float32) * (1 - yy) + np.array((30, 90, 160), np.float32) * yy
    f[:, :, :3] = np.repeat(sky[:, None, :], W, 1).astype(np.uint8)
    surf, ctx = cairo_ctx(f)
    r = np.random.default_rng(9)
    ctx.move_to(0, 1050)
    for x in range(0, W + 60, 60): ctx.line_to(x, 1050 - 120 * fbm_1d(x / 300 + 3))
    ctx.line_to(W, 1250); ctx.line_to(0, 1250); ctx.close_path(); ctx.set_source_rgb(0.33, 0.2, 0.1); ctx.fill()
    gr = cairo.LinearGradient(0, 1200, 0, H); gr.add_color_stop_rgb(0, 0.35, 0.22, 0.1); gr.add_color_stop_rgb(1, 0.08, 0.05, 0.03)
    ctx.rectangle(0, 1200, W, H - 1200); ctx.set_source(gr); ctx.fill()
    ctx.set_source_rgba(0.9, 0.55, 0.2, 0.25)
    for k in range(12):
        y = 1260 + k * 55 + 10 * math.sin(lt * 2 + k)
        ctx.rectangle(r.uniform(0, 600), y, r.uniform(150, 500), 4); ctx.fill()
    for k in range(260):
        x = (r.uniform(0, W) + lt * 120) % W; y = (r.uniform(0, H) + lt * 900 * r.uniform(0.7, 1.2)) % H
        ctx.move_to(x, y); ctx.line_to(x - 14, y - 60); ctx.set_source_rgba(1, 0.75, 0.45, 0.35); ctx.set_line_width(2); ctx.stroke()
    surf.flush()
    add_glow(f, 760, 420, 260, (40, 110, 200), 0.6)
    tag(f, "TITAN", 540, 330, lt, 0.1, 74)
    tag(f, "LIQUID METHANE", 540, 1600, lt, d * 0.55, 64, (1, 0.75, 0.35))

def fbm_1d(x):
    return 0.5 * math.sin(x * 1.7) + 0.3 * math.sin(x * 4.3 + 1) + 0.2 * math.sin(x * 9.1 + 2)

def s2_l7(f, lt, d):
    bg(f, lt, "neb", drift=(0, lt * 20))
    ex = asset("exos")
    u = lt / d
    cols, rows = 6, 9
    n_show = int(cols * rows * ease(prog(lt, 0.1, d * 0.8)))
    k = 0
    for j in range(rows):
        for i in range(cols):
            if k >= n_show: break
            x = 120 + i * 168; y = 330 + j * 168
            p = ex[(i * 3 + j * 5) % len(ex)]
            p.draw(f, x, y, 130, rot=lt * 0.5 + k, light=(-0.6, -0.4, 0.7), glow=False)
            k += 1
    num = int(6000 * ease(prog(lt, 0.1, d * 0.85)))
    label(f, f"{num:,}+", 540, 1800, 140, (1, 0.86, 0.3), outline=14)

def s2_l8(f, lt, d):
    bg(f, lt, "neb", nalpha=0.5)
    cx, cy = 540, 980
    surf, ctx = cairo_ctx(f)
    for r0, r1, col in ((60, 230, (1, 0.35, 0.15)), (230, 380, (0.25, 1, 0.4)), (380, 520, (0.3, 0.55, 1))):
        ctx.arc(cx, cy, r1, 0, 2 * math.pi); ctx.arc_negative(cx, cy, r0, 2 * math.pi, 0)
        ctx.set_source_rgba(*col, 0.18); ctx.fill()
    surf.flush()
    asset("sun").draw(f, cx, cy, 150, lt * 0.1, 0.6)
    ex = asset("exos")
    for k, (rad, sp, p) in enumerate(((150, 1.6, 6), (305, 1.0, 0), (450, 0.6, 7))):
        a = lt * sp * 0.6 + k * 2
        ex[p].draw(f, cx + math.cos(a) * rad, cy + math.sin(a) * rad * 0.9, 70 if k != 1 else 90, lt, light=(-math.cos(a), -math.sin(a), 0.3), glow=False)
    tag(f, "THE HABITABLE ZONE", 540, 330, lt, 0.1, 62)
    tag(f, "TOO HOT", 540, 1580, lt, 0.4, 56, (1, 0.45, 0.25))
    tag(f, "JUST RIGHT", 540, 1670, lt, 0.9, 66, (0.35, 1, 0.5))
    tag(f, "TOO COLD", 540, 1760, lt, 1.4, 56, (0.45, 0.65, 1))

def s2_l9(f, lt, d):
    bg(f, lt, "neb_blue", nalpha=0.5)
    asset("galaxy").draw(f, 540, 960, 520 + lt * 20, rot=lt * 0.08, tilt=0.9, yaw=0.5)
    r = np.random.default_rng(12)
    for k in range(10):
        x, y = 540 + r.normal(0, 220), 960 + r.normal(0, 120)
        ph = (lt * 0.8 + k * 0.13) % 1
        circle2d(f, x, y, 10 + ph * 60, (0.5, 1, 0.7), 2, (1 - ph) * 0.6)

def s2_l10(f, lt, d):
    bg(f, lt, "neb", drift=(lt * 10, 0))
    asset("earth").draw(f, 540, 1150, 360, 1.0 + lt * 0.2, light=(-0.8, -0.3, 0.5))
    for k in range(6):
        ph = (lt * 0.45 + k / 6) % 1
        circle2d(f, 540, 1150, 200 + ph * 900, (0.6, 0.9, 1), 3, (1 - ph) * 0.5)
    tag(f, "THE FERMI PARADOX", 540, 400, lt, 0.2, 74, (1, 0.86, 0.3))

def s2_l11(f, lt, d):
    third = d / 3
    if lt < third:
        bg(f, lt, "neb", nalpha=0.3); star_point(f, 540, 900, 7, (200, 255, 200), 0.8 + 0.2 * math.sin(lt * 8))
        tag(f, "RARE?", 540, 1300, lt, 0.05, 90, (1, 1, 1))
    elif lt < 2 * third:
        s2_l3(f, lt, d); f[:, :, :3] = (f[:, :, :3] * 0.7).astype(np.uint8)
        tag(f, "HIDING?", 540, 1300, lt - third, 0.05, 90, (0.5, 0.85, 1))
    else:
        bg(f, lt, "neb")
        asset("earth").draw(f, 540, 1900, 1500, 4.0 + lt * 0.05, light=(0.3, -1, 0.15))
        u = prog(lt, 2 * third, d); add_glow(f, 640, 1160, 160 * (0.5 + u), (90, 200, 255), 1.2 * u + 0.2)
        tag(f, "EARLY?", 540, 700, lt - 2 * third, 0.05, 90, (1, 0.86, 0.3))

def s2_l12(f, lt, d):
    bg(f, lt, "neb_blue")
    u = ease(lt / d)
    asset("earth").draw(f, 540, 960, lerp(500, 60, u), 1 + lt * 0.2, light=(-0.7, -0.3, 0.6))
    if u > 0.6:
        circle2d(f, 540, 960, 70, (1, 0.86, 0.3), 3, clamp((u - 0.6) * 4), dash=[10, 8])

V2 = [s2_l0, s2_l1, s2_l2, s2_l3, s2_l4, s2_l5, s2_l6, s2_l7, s2_l8, s2_l9, s2_l10, s2_l11, s2_l12]

# ================================================================== VIDEO 3: weirdest facts
def s3_l0(f, lt, d):
    bg(f, lt, "neb_gold")
    asset("venus").draw(f, 540, 1000, lerp(880, 960, lt / d), 1 + lt * 0.05, light=(-0.75, -0.25, 0.55))
    tag(f, "VENUS", 540, 360, lt, 0.1, 80, (1, 0.86, 0.5))

def s3_l1(f, lt, d):
    bg(f, lt, "neb_gold", nalpha=0.6)
    sun = asset("sun"); sun.draw(f, 540, 1080, 220, lt * 0.1, 0.8)
    a = -lt * 0.5
    circle2d(f, 540, 1080, 340, (1, 1, 1), 2, 0.3, dash=[10, 12])
    vx, vy = 540 + math.cos(a) * 340, 1080 + math.sin(a) * 340
    asset("venus").draw(f, vx, vy, 120, lt * 0.08, light=(540 - vx, 1080 - vy, 200), glow=False)
    tag(f, "1 DAY = 243", 540, 360, lt, 0.2, 80, (1, 0.86, 0.3), "Earth days")
    tag(f, "1 YEAR = 225", 540, 1620, lt, d * 0.55, 80, (0.6, 0.85, 1), "Earth days")

def s3_l2(f, lt, d):
    yy = np.linspace(0, 1, H)[:, None]
    sky = np.array((40, 130, 220), np.float32) * (1 - yy) + np.array((80, 190, 250), np.float32) * yy
    f[:, :, :3] = np.repeat(sky[:, None, :], W, 1).astype(np.uint8)
    u = ease(lt / d)
    add_glow(f, 260, lerp(1320, 1120, u), 180, (120, 220, 255), 1.4)
    surf, ctx = cairo_ctx(f)
    ctx.move_to(0, 1250)
    for x in range(0, W + 40, 40): ctx.line_to(x, 1250 - 60 * fbm_1d(x / 200 + 7))
    ctx.line_to(W, H); ctx.line_to(0, H); ctx.close_path(); ctx.set_source_rgb(0.28, 0.17, 0.1); ctx.fill()
    surf.flush()
    tag(f, "W", 260, 1420, lt, 0.2, 90, (1, 0.86, 0.3), "WEST")
    tag(f, "E", 820, 1420, lt, 0.2, 90, (0.7, 0.7, 0.7), "EAST")
    tag(f, "SUNRISE", 540, 400, lt, 0.4, 76)

def s3_l3(f, lt, d):
    bg(f, lt, "neb_blue")
    asset("sun").draw(f, 1050, 250, 520, lt * 0.1, 1.0)
    asset("hotblue").draw(f, 520, 1080, 900, lt * 0.1, light=(0.6, -0.7, 0.4))
    tag(f, "HD 189733 b", 540, 1700, lt, 0.2, 70, (0.5, 0.75, 1))

def s3_l4(f, lt, d):
    bg(f, lt, "neb_blue", nalpha=0.5)
    asset("hotblue").draw(f, 540, 1500, 1800, lt * 0.25, light=(0.6, -0.8, 0.3))
    surf, ctx = cairo_ctx(f)
    r = np.random.default_rng(31)
    for k in range(220):
        y = r.uniform(0, H); spd = r.uniform(1800, 3200); L = r.uniform(80, 260)
        x = (r.uniform(0, W + 600) + lt * spd) % (W + 600) - 300
        ctx.move_to(x, y); ctx.line_to(x - L, y + L * 0.06)
        ctx.set_source_rgba(0.85, 0.95, 1.0, r.uniform(0.25, 0.8)); ctx.set_line_width(r.uniform(1.5, 4)); ctx.stroke()
    surf.flush()
    v = int(8000 * ease(prog(lt, 0.1, d * 0.7)))
    counter(f, f"{v:,}+ KM/H", 540, 560, 120, (1, 0.86, 0.3), "wind speed")

def sugar_cube(f, x, y, s):
    surf, ctx = cairo_ctx(f)
    ctx.translate(x, y)
    top = [(0, -s), (s * 0.9, -s * 0.5), (0, 0), (-s * 0.9, -s * 0.5)]
    left = [(-s * 0.9, -s * 0.5), (0, 0), (0, s), (-s * 0.9, s * 0.5)]
    right = [(s * 0.9, -s * 0.5), (0, 0), (0, s), (s * 0.9, s * 0.5)]
    for pts, c in ((top, (1, 1, 1)), (left, (0.82, 0.84, 0.88)), (right, (0.7, 0.72, 0.78))):
        ctx.move_to(*pts[0]); [ctx.line_to(*p) for p in pts[1:]]; ctx.close_path(); ctx.set_source_rgb(*c); ctx.fill_preserve()
        ctx.set_source_rgba(0.5, 0.5, 0.55, 0.6); ctx.set_line_width(3); ctx.stroke()
    surf.flush()

def s3_l5(f, lt, d):
    bg(f, lt, "neb")
    cx, cy = 540, 760
    a = lt * 2.2
    surf, ctx = cairo_ctx(f)
    for sgn in (1, -1):
        ang = a + (0 if sgn > 0 else math.pi)
        dx, dy = math.cos(ang) * 0.35, -math.sin(ang) * 0.0 - 1 * sgn
        gr = cairo.LinearGradient(cx, cy, cx + dx * 900, cy + dy * 900)
        gr.add_color_stop_rgba(0, 0.7, 0.85, 1, 0.55); gr.add_color_stop_rgba(1, 0.7, 0.85, 1, 0)
        ctx.move_to(cx, cy)
        ctx.line_to(cx + (dx - 0.12) * 900, cy + dy * 900); ctx.line_to(cx + (dx + 0.12) * 900, cy + dy * 900); ctx.close_path()
        ctx.set_source(gr); ctx.fill()
    surf.flush()
    add_glow(f, cx, cy, 120, (255, 200, 160), 1.6)
    asset("neutron").draw(f, cx, cy, 120, lt, glow=False)
    tag(f, "NEUTRON STAR", 540, 200, lt, 0.1, 66, (0.7, 0.85, 1))
    u = prog(lt, 0.4, 0.7)
    if u > 0:
        sugar_cube(f, 540, 1330, 110 * eout(u))
        tag(f, "1,000,000,000 TONS", 540, 1580, lt, 0.9, 74, (1, 0.86, 0.3))

def s3_l6(f, lt, d):
    bg(f, lt, "neb_blue", drift=(lt * 6, 0), nalpha=0.6)
    asset("earth").draw(f, 420, 1150, 760, 2 + lt * 0.05, light=(-0.9, -0.2, 0.3))
    asset("moon").draw(f, 860, 520, 200, lt * 0.03, light=(-0.9, -0.2, 0.3))
    tag(f, "NO AIR. NO SOUND.", 540, 300, lt, 0.4, 66, (1, 1, 1))

def s3_l7(f, lt, d):
    bg(f, lt, "neb", drift=(-lt * 20, 0))
    asset("earth").draw(f, 540, 2150, 2300, 5 + lt * 0.04, light=(0.2, -1, 0.2))
    craft(f, lerp(300, 760, lt / d), 900, 1.4, 0.3 + lt * 0.05)
    tag(f, "BURNT STEAK", 540, 360, lt, 0.5, 70, (1, 0.6, 0.4))
    tag(f, "+ HOT METAL", 540, 460, lt, 0.9, 70, (0.8, 0.85, 0.9))

MOONGROUND = None
def s3_l8(f, lt, d):
    global MOONGROUND
    if MOONGROUND is None:
        tex = cv2.GaussianBlur(tex_noise([(0, (95, 95, 98)), (0.5, (150, 150, 152)), (1, (185, 185, 188))], seed=77, base=8), (0, 0), 1)
        src = np.float32([[0, 0], [TW, 0], [TW, TH], [0, TH]])
        dst = np.float32([[-900, 1000], [W + 900, 1000], [W + 60, H], [-60, H]])
        M = cv2.getPerspectiveTransform(src, dst)
        MOONGROUND = cv2.warpPerspective(tex, M, (W, H))
        fade = np.clip((np.arange(H) - 1000) / 180, 0, 1)[:, None, None]
        MOONGROUND = (MOONGROUND * fade * 0.9).astype(np.uint8)
    asset("stars").draw(f, 0, 0, 1.0)
    asset("earth").draw(f, 760, 420, 240, 1 + lt * 0.1, light=(-0.9, -0.1, 0.4))
    m = MOONGROUND[1000:, :]
    f[1000:, :, :3] = np.maximum(f[1000:, :, :3], m)
    surf, ctx = cairo_ctx(f)
    for k in range(9):
        depth = k / 8
        y = lerp(1820, 1080, depth); s = lerp(1.0, 0.18, depth)
        x = 540 + (60 if k % 2 else -60) * s + 40 * math.sin(k)
        ctx.save(); ctx.translate(x, y); ctx.scale(s * 1.6, s * 0.75)
        ctx.save(); ctx.scale(0.62, 1.0); ctx.arc(0, 0, 90, 0, 2 * math.pi); ctx.restore(); ctx.set_source_rgba(0.1, 0.1, 0.11, 0.9); ctx.fill()
        for j in range(-5, 6):
            ctx.rectangle(-48, j * 15 - 3, 96, 6); ctx.set_source_rgba(0.42, 0.42, 0.44, 0.9); ctx.fill()
        ctx.restore()
    surf.flush()
    yrs = int(1_000_000 * ease(prog(lt, 0.3, d * 0.8)))
    counter(f, f"{yrs:,}+", 540, 760, 110, (1, 0.86, 0.3), "years")

def clock(f, x, y, r, ang, alpha=1.0):
    circle2d(f, x, y, r, (1, 1, 1), 6, alpha)
    for k in range(12):
        a = k / 12 * 2 * math.pi
        line2d(f, [(x + math.cos(a) * r * 0.85, y + math.sin(a) * r * 0.85), (x + math.cos(a) * r * 0.97, y + math.sin(a) * r * 0.97)], (1, 1, 1), 4, alpha)
    line2d(f, [(x, y), (x + math.cos(ang - math.pi / 2) * r * 0.8, y + math.sin(ang - math.pi / 2) * r * 0.8)], (1, 0.86, 0.3), 7, alpha)

def s3_l9(f, lt, d):
    bg(f, lt, "neb_blue", nalpha=0.5)
    asset("bh").draw(f, 540, 1080, 1150 + lt * 20, lt * 0.7)
    rate = math.exp(-lt * 0.9)
    clock(f, 540, 380, 150, (1 - rate) / 0.9 * 6.0)
    tag(f, "TIME SLOWS DOWN", 540, 600, lt, 0.4, 58, (1, 0.86, 0.3))

def astronaut(f, x, y, s, alpha=1.0, red=0.0):
    surf, ctx = cairo_ctx(f)
    ctx.translate(x, y); ctx.scale(s, s)
    c = (1, 1 - red * 0.6, 1 - red * 0.8)
    ctx.set_source_rgba(*c, alpha)
    ctx.arc(0, -40, 22, 0, 2 * math.pi); ctx.fill()
    ctx.rectangle(-20, -20, 40, 50); ctx.fill()
    ctx.set_line_width(12); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for (a, b, c2, d2) in ((-18, -10, -42, 20), (18, -10, 42, -12), (-10, 30, -20, 70), (10, 30, 24, 66)):
        ctx.move_to(a, b); ctx.line_to(c2, d2); ctx.stroke()
    ctx.set_source_rgba(0.9, 0.7, 0.2, alpha); ctx.arc(4, -42, 12, 0, 2 * math.pi); ctx.fill()
    surf.flush()

def s3_l10(f, lt, d):
    bg(f, lt, "neb_blue", nalpha=0.5)
    asset("bh").draw(f, 540, 1150, 1250, 2.0 + lt * 0.7)
    u = 1 - math.exp(-lt * 0.9)
    x = lerp(880, 640, u); y = lerp(300, 905, u)
    astronaut(f, x, y, lerp(1.4, 0.55, u), alpha=lerp(1, 0.25, u), red=u)

def s3_l11(f, lt, d):
    bg(f, lt, "neb_blue", nalpha=0.4)
    asset("bh").draw(f, 540, 1500, 900, 4 + lt * 0.7)
    items = ["VENUS DAY", "GLASS RAIN", "NEUTRON STAR", "SILENT SPACE", "SPACE SMELL", "MOON FOOTPRINTS", "BLACK HOLE TIME"]
    for k, it in enumerate(items):
        u = clamp((lt - k * 0.12) / 0.2)
        if u > 0:
            label(f, f"{k + 1}. {it}", 540, 300 + k * 105, 56, (1, 0.86, 0.3) if k % 2 == 0 else (1, 1, 1), u, outline=9)

V3 = [s3_l0, s3_l1, s3_l2, s3_l3, s3_l4, s3_l5, s3_l6, s3_l7, s3_l8, s3_l9, s3_l10, s3_l11]
