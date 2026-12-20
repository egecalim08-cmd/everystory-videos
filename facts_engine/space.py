"""Procedural space renderer: starfields, nebulae, galaxies, planets, sun, black hole. Frames are BGRA uint8 1080x1920."""
import math, numpy as np, cv2, cairo

W, H = 1080, 1920
RNG = np.random.default_rng(11)

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(u): u = clamp(u); return u * u * (3 - 2 * u)
def eout(u): u = clamp(u); return 1 - (1 - u) ** 3
def lerp(a, b, u): return a + (b - a) * u
def prog(t, a, b): return clamp((t - a) / max(b - a, 1e-6))

def new_frame():
    f = np.zeros((H, W, 4), np.uint8); f[:, :, 3] = 255; return f

# ------------------------------------------------------------------ noise
def fbm(h, w, octaves=6, base=4, seed=0, persistence=0.55, aspect=1.0):
    r = np.random.default_rng(seed)
    out = np.zeros((h, w), np.float32); amp = 1.0; tot = 0
    for o in range(octaves):
        gh = max(2, int(base * 2 ** o)); gw = max(2, int(base * 2 ** o * aspect))
        g = r.random((gh + 1, gw + 1)).astype(np.float32)
        g[:, -1] = g[:, 0]  # wrap horizontally
        out += cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC) * amp
        tot += amp; amp *= persistence
    out /= tot
    out = (out - out.min()) / (out.max() - out.min() + 1e-6)
    return out

def cmap(x, stops):
    """x float array 0..1, stops list of (pos, (b,g,r))"""
    out = np.zeros(x.shape + (3,), np.float32)
    ps = [s[0] for s in stops]
    for c in range(3):
        out[..., c] = np.interp(x, ps, [s[1][c] for s in stops])
    return out

# ------------------------------------------------------------------ starfield
class Stars:
    def __init__(self, seed=1, n=2600, size=(2400, 1500)):
        r = np.random.default_rng(seed)
        self.layers = []
        for li, (cnt, bmax, sz) in enumerate(((n, 0.55, 1), (n // 3, 0.85, 2), (n // 12, 1.0, 3))):
            img = np.zeros((size[0], size[1], 3), np.float32)
            ys = r.integers(0, size[0], cnt); xs = r.integers(0, size[1], cnt)
            br = r.random(cnt) ** 2.2 * bmax + 0.08
            tint = r.random(cnt)
            for y, x, b, tt in zip(ys, xs, br, tint):
                col = (1.0, 0.92, 0.85) if tt < 0.55 else ((1.0, 0.85, 0.75) if tt < 0.8 else (0.85, 0.9, 1.0))
                cv2.circle(img, (int(x), int(y)), 0 if sz == 1 else sz - 1, tuple(c * b for c in col), -1, lineType=cv2.LINE_AA)
            if sz >= 2:
                img = img + cv2.GaussianBlur(img, (0, 0), 3) * 1.2
            self.layers.append(np.clip(img * 255, 0, 255).astype(np.uint8))
        self.size = size

    def draw(self, f, dx=0.0, dy=0.0, zoom=1.0, rot=0.0, alpha=1.0):
        acc = None
        for li, L in enumerate(self.layers):
            par = (0.4, 0.7, 1.0)[li]
            z = 1 + (zoom - 1) * par
            hh, ww = L.shape[:2]
            M = cv2.getRotationMatrix2D((ww / 2, hh / 2), rot, z)
            M[0, 2] += W / 2 - ww / 2 + dx * par
            M[1, 2] += H / 2 - hh / 2 + dy * par
            o = cv2.warpAffine(L, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
            acc = o if acc is None else cv2.add(acc, o)
        if alpha < 1: acc = (acc.astype(np.float32) * alpha).astype(np.uint8)
        f[:, :, :3] = cv2.add(f[:, :, :3], acc)

def nebula(seed=3, col1=(120, 40, 90), col2=(160, 80, 30), strength=0.55, size=(1200, 700)):
    n1 = fbm(size[0], size[1], 6, 3, seed); n2 = fbm(size[0], size[1], 6, 3, seed + 7)
    m = np.clip((n1 - 0.45) * 2.2, 0, 1) ** 1.6
    m2 = np.clip((n2 - 0.5) * 2.4, 0, 1) ** 1.8
    img = m[..., None] * np.array(col1, np.float32) + m2[..., None] * np.array(col2, np.float32)
    img *= strength
    img = cv2.resize(img, (size[1] * 2, size[0] * 2), interpolation=cv2.INTER_CUBIC)
    return np.clip(img, 0, 255).astype(np.uint8)

def draw_bg(f, img, dx=0, dy=0, zoom=1.0, rot=0.0, alpha=1.0, border=cv2.BORDER_REFLECT):
    hh, ww = img.shape[:2]
    M = cv2.getRotationMatrix2D((ww / 2, hh / 2), rot, zoom)
    M[0, 2] += W / 2 - ww / 2 + dx; M[1, 2] += H / 2 - hh / 2 + dy
    o = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=border)
    if alpha < 1: o = (o.astype(np.float32) * alpha).astype(np.uint8)
    f[:, :, :3] = cv2.add(f[:, :, :3], o)

# ------------------------------------------------------------------ glow helpers
def add_glow(f, cx, cy, radius, color, strength=1.0):
    """radial glow added (screen-ish) — computed in a bounding box"""
    r = int(radius * 3)
    x0, x1 = max(0, int(cx - r)), min(W, int(cx + r)); y0, y1 = max(0, int(cy - r)), min(H, int(cy + r))
    if x1 <= x0 or y1 <= y0: return
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / max(radius, 1)
    g = (np.exp(-d * d * 1.2) * 0.8 + 0.25 / (1 + d * d * 4)) * strength
    add = g[..., None] * np.array(color, np.float32)
    sub = f[y0:y1, x0:x1, :3].astype(np.float32)
    f[y0:y1, x0:x1, :3] = np.clip(sub + add, 0, 255).astype(np.uint8)

def bloom(f, thresh=180, amount=0.6, sigma=18):
    small = cv2.resize(f[:, :, :3], (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    b = cv2.subtract(small, np.full_like(small, thresh))
    b = cv2.GaussianBlur(b, (0, 0), sigma / 4)
    b = cv2.resize(b, (W, H), interpolation=cv2.INTER_LINEAR)
    f[:, :, :3] = cv2.addWeighted(f[:, :, :3], 1.0, b, amount * 2.5, 0)

def vignette_mask():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.7)) ** 2)
    v = np.clip(1.15 - d * 0.55, 0.55, 1.0)
    return (v * 255).astype(np.uint8)
VIG = None
def vignette(f):
    global VIG
    if VIG is None: VIG = cv2.merge([vignette_mask()] * 3)
    f[:, :, :3] = cv2.multiply(f[:, :, :3], VIG, scale=1 / 255)

# ------------------------------------------------------------------ planets
TW, TH = 2048, 1024
def tex_earth(seed=5):
    n = fbm(TH, TW, 7, 3, seed, 0.55, 2.0)
    lat = np.linspace(1, -1, TH)[:, None] * np.ones((1, TW))
    land = n > 0.53
    ocean = cmap(n, [(0, (90, 40, 10)), (0.53, (150, 85, 25))])
    ground = cmap(fbm(TH, TW, 6, 8, seed + 1, 0.5, 2.0), [(0, (40, 100, 35)), (0.55, (45, 115, 55)), (0.8, (70, 130, 120)), (1, (110, 160, 180))])
    tex = np.where(land[..., None], ground, ocean)
    ice = (np.abs(lat) > 0.82 + 0.06 * (n - 0.5))
    tex[ice] = (235, 235, 240)
    return tex.astype(np.uint8)

def tex_clouds(seed=9):
    n = fbm(TH, TW, 7, 4, seed, 0.6, 2.0)
    a = np.clip((n - 0.5) * 3.0, 0, 1)
    return (a * 255).astype(np.uint8)

def tex_bands(stops, seed=2, turb=0.06, freq=1.0, spot=None):
    n = fbm(TH, TW, 6, 6, seed, 0.55, 2.0)
    lat = np.linspace(0, 1, TH)[:, None] * np.ones((1, TW), np.float32)
    x = (lat + (n - 0.5) * turb) * freq % 1.0
    tex = cmap(x, stops)
    if spot:
        cy, cx, ry, rx, col = spot
        yy, xx = np.mgrid[0:TH, 0:TW].astype(np.float32)
        d = ((yy - cy * TH) / (ry * TH)) ** 2 + ((xx - cx * TW) / (rx * TW)) ** 2
        m = np.clip(1.4 - d, 0, 1)[..., None]
        tex = tex * (1 - m) + np.array(col, np.float32) * m
    return np.clip(tex, 0, 255).astype(np.uint8)

def tex_noise(stops, seed=4, base=4, aspect=2.0, oct=7):
    return np.clip(cmap(fbm(TH, TW, oct, base, seed, 0.55, aspect), stops), 0, 255).astype(np.uint8)

def tex_europa(seed=21):
    base = cmap(fbm(TH, TW, 6, 4, seed, 0.55, 2.0), [(0, (175, 195, 210)), (0.5, (205, 220, 232)), (1, (225, 236, 242))])
    img = np.clip(base, 0, 255).astype(np.uint8)
    r = np.random.default_rng(seed)
    for k in range(140):
        x, y = r.uniform(0, TW), r.uniform(TH * 0.1, TH * 0.9)
        ang = r.uniform(0, math.pi); L = r.uniform(150, 700)
        pts = []
        for s in np.linspace(0, 1, 30):
            px = x + math.cos(ang) * L * s + 30 * math.sin(s * 6 + k)
            py = y + math.sin(ang) * L * s * 0.5 + 20 * math.cos(s * 5 + k)
            pts.append((int(px) % TW, int(py)))
        col = (60, 95, 150) if k % 3 else (80, 120, 170)
        for a, b in zip(pts[:-1], pts[1:]):
            if abs(a[0] - b[0]) < TW / 2:
                cv2.line(img, a, b, col, 3 if k % 4 == 0 else 2, cv2.LINE_AA)
    return cv2.GaussianBlur(img, (3, 3), 0)

def tex_moon(seed=33, dark=False):
    base = cmap(fbm(TH, TW, 7, 4, seed, 0.6, 2.0), [(0, (95, 95, 98)), (0.5, (150, 150, 152)), (1, (190, 190, 192))])
    img = np.clip(base, 0, 255).astype(np.uint8)
    r = np.random.default_rng(seed)
    for k in range(260):
        x, y = int(r.uniform(0, TW)), int(r.uniform(TH * 0.05, TH * 0.95)); rad = int(r.uniform(4, 30) ** 1.15)
        cv2.circle(img, (x, y), rad, (110, 110, 112), -1, cv2.LINE_AA)
        cv2.circle(img, (x - 2, y - 2), rad, (185, 185, 188), 2, cv2.LINE_AA)
    return cv2.GaussianBlur(img, (3, 3), 0)

class Planet:
    def __init__(self, tex, D=1000, clouds=None, atmo=(255, 180, 90), atmo_k=0.8, night=0.03, emissive=False, spec=0.0):
        self.tex = tex; self.clouds = clouds; self.D = D; self.atmo = np.array(atmo, np.float32); self.atmo_k = atmo_k
        self.night = night; self.emissive = emissive; self.spec = spec
        r = D / 2
        yy, xx = np.mgrid[0:D, 0:D].astype(np.float32)
        nx = (xx + 0.5 - r) / r; ny = (yy + 0.5 - r) / r
        rr = nx * nx + ny * ny
        self.mask = np.clip((1 - np.sqrt(rr)) * r * 0.8 + 0.5, 0, 1).astype(np.float32)
        nz = np.sqrt(np.clip(1 - rr, 0, 1))
        self.nx, self.ny, self.nz = nx, ny, nz
        lon = np.arctan2(nx, nz); lat = np.arcsin(np.clip(-ny, -1, 1))
        self.u0 = (lon / (2 * math.pi) * TW).astype(np.float32)
        self.v = ((0.5 - lat / math.pi) * (TH - 1)).astype(np.float32)
        self.rim = (1 - nz) ** 2.5

    def render(self, rot=0.0, light=(-0.6, -0.3, 0.75), cloud_rot=None):
        """returns BGR float image (D,D,3) premultiplied and alpha (D,D)"""
        mx = (self.u0 + rot / (2 * math.pi) * TW) % TW
        col = cv2.remap(self.tex, mx, self.v, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP).astype(np.float32)
        if self.clouds is not None:
            cr = rot * 1.15 if cloud_rot is None else cloud_rot
            mc = (self.u0 + cr / (2 * math.pi) * TW) % TW
            ca = cv2.remap(self.clouds, mc, self.v, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP).astype(np.float32)[..., None] / 255
            col = col * (1 - ca * 0.85) + 245 * ca * 0.85
        if self.emissive:
            limb = (0.55 + 0.45 * self.nz)[..., None]
            out = col * limb
        else:
            L = np.array(light, np.float32); L /= np.linalg.norm(L)
            d = self.nx * L[0] + self.ny * L[1] + self.nz * L[2]
            lit = np.clip(d * 1.15 + 0.08, 0, 1) ** 0.9
            shade = (self.night + (1 - self.night) * lit)[..., None]
            out = col * shade
            if self.spec > 0:
                hv = L + np.array([0, 0, 1], np.float32); hv /= np.linalg.norm(hv)
                sp = np.clip(self.nx * hv[0] + self.ny * hv[1] + self.nz * hv[2], 0, 1) ** 40 * self.spec
                out += (sp * 255)[..., None]
            rimlit = (self.rim * np.clip(d * 1.5 + 0.6, 0, 1))[..., None]
            out += rimlit * self.atmo * self.atmo_k
        return out, self.mask

    def draw(self, f, cx, cy, size, rot=0.0, light=(-0.6, -0.3, 0.75), tilt=0.0, glow=True, cloud_rot=None):
        img, a = self.render(rot, light, cloud_rot)
        s = int(size)
        if s < 4: return
        if s != self.D:
            img = cv2.resize(img, (s, s), interpolation=cv2.INTER_AREA if s < self.D else cv2.INTER_LINEAR)
            a = cv2.resize(a, (s, s), interpolation=cv2.INTER_AREA if s < self.D else cv2.INTER_LINEAR)
        if tilt:
            M = cv2.getRotationMatrix2D((s / 2, s / 2), tilt, 1.0)
            img = cv2.warpAffine(img, M, (s, s)); a = cv2.warpAffine(a, M, (s, s))
        blit(f, img, a, cx - s / 2, cy - s / 2)
        if glow and not self.emissive:
            L = np.array(light, np.float32)
            add_glow(f, cx - L[0] * s * 0.15, cy - L[1] * s * 0.15, s * 0.42, tuple(self.atmo * 0.18), 0.6)

def blit(f, img, a, x, y):
    x, y = int(round(x)), int(round(y)); h, w = a.shape
    x0, y0 = max(0, x), max(0, y); x1, y1 = min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0: return
    sub = f[y0:y1, x0:x1, :3].astype(np.float32)
    ii = img[y0 - y:y1 - y, x0 - x:x1 - x]; aa = a[y0 - y:y1 - y, x0 - x:x1 - x][..., None]
    f[y0:y1, x0:x1, :3] = np.clip(sub * (1 - aa) + ii * aa, 0, 255).astype(np.uint8)

def ring(f, cx, cy, rin, rout, tilt_deg, col=(170, 200, 220), alpha=0.75, front=True, planet_r=0, seed=4):
    """Saturn-like ring as an ellipse band; front=True draws only the half in front of the planet"""
    s = int(rout * 2.2)
    yy, xx = np.mgrid[0:s, 0:s].astype(np.float32)
    flat = 0.22
    ex = (xx - s / 2); ey = (yy - s / 2) / flat
    r = np.sqrt(ex * ex + ey * ey)
    band = ((r > rin) & (r < rout)).astype(np.float32)
    tex = np.interp(r, np.linspace(rin, rout, 60), 0.4 + 0.6 * np.random.default_rng(seed).random(60))
    a = band * tex * alpha
    if front: a *= (ey > 0)
    else:
        a *= (ey <= 0)
    if planet_r and front is False:
        a *= ~((xx - s / 2) ** 2 + (yy - s / 2) ** 2 < planet_r ** 2)
    img = np.ones((s, s, 3), np.float32) * np.array(col, np.float32)
    M = cv2.getRotationMatrix2D((s / 2, s / 2), tilt_deg, 1.0)
    img = cv2.warpAffine(img, M, (s, s)); a = cv2.warpAffine(a.astype(np.float32), M, (s, s))
    blit(f, img, a, cx - s / 2, cy - s / 2)

# ------------------------------------------------------------------ sun
class Sun:
    def __init__(self, D=900):
        tex = cmap(fbm(TH, TW, 7, 10, 77, 0.6, 2.0), [(0, (20, 90, 230)), (0.5, (60, 170, 255)), (1, (170, 235, 255))])
        self.p = Planet(np.clip(tex, 0, 255).astype(np.uint8), D, emissive=True)
    def draw(self, f, cx, cy, size, rot=0.0, glow=1.0):
        add_glow(f, cx, cy, size * 0.75, (40, 140, 255), 1.3 * glow)
        self.p.draw(f, cx, cy, size, rot, glow=False)
        add_glow(f, cx, cy, size * 0.55, (120, 210, 255), 0.5 * glow)

def star_point(f, cx, cy, r, col=(255, 235, 210), strength=1.0, spikes=True):
    add_glow(f, cx, cy, r * 3, tuple(c * 0.6 for c in col), strength)
    cv2.circle(f, (int(cx), int(cy)), max(1, int(r * 0.6)), (255, 255, 255, 255), -1, cv2.LINE_AA)
    if spikes:
        L = int(r * 9)
        for ang in (0, 90):
            a = math.radians(ang)
            p1 = (int(cx - math.cos(a) * L), int(cy - math.sin(a) * L)); p2 = (int(cx + math.cos(a) * L), int(cy + math.sin(a) * L))
            ov = f.copy(); cv2.line(ov, p1, p2, (*col, 255), max(1, int(r * 0.25)), cv2.LINE_AA)
            cv2.addWeighted(ov, 0.35 * strength, f, 1 - 0.35 * strength, 0, f)

# ------------------------------------------------------------------ galaxy
class Galaxy:
    def __init__(self, n=160000, arms=2, seed=8, wind=4.0, core=(170, 215, 255), arm=(255, 215, 185), pink=(200, 120, 255), spread=0.42):
        r = np.random.default_rng(seed)
        nb = int(n * 0.22)
        rad = np.concatenate([np.abs(r.normal(0, 0.10, nb)), 0.04 + r.random(n - nb) ** 1.1 * 0.96])
        arm_i = r.integers(0, arms, n)
        theta = np.log(rad + 0.06) * wind + arm_i * 2 * math.pi / arms + r.normal(0, spread, n) * (0.35 + rad * 0.8)
        nd = int(n * 0.25)  # diffuse disk stars between the arms
        theta[nb:nb + nd] = r.random(nd) * 2 * math.pi
        theta[:nb] = r.random(nb) * 2 * math.pi
        self.r = rad.astype(np.float32); self.th = theta.astype(np.float32)
        self.z = (r.normal(0, 0.015, n)).astype(np.float32)
        self.z[:nb] = (r.normal(0, 0.05, nb) * np.exp(-rad[:nb] * 5)).astype(np.float32)
        t = np.clip(rad * 1.6, 0, 1)[:, None]
        c = np.array(core, np.float32) * (1 - t) + np.array(arm, np.float32) * t
        c *= (0.6 + r.random((n, 1)) * 0.6)
        pk = r.random(n) < 0.012
        c[pk] = np.array(pink, np.float32)
        bright = 0.18 + r.random(n) ** 8 * 2.0
        bright[:nb] *= 0.55; bright[nb:nb + nd] *= 0.45; bright[pk] *= 3
        self.col = (c * bright[:, None]).astype(np.float32)

    def draw(self, f, cx, cy, scale, rot=0.0, tilt=0.0, yaw=0.0, alpha=1.0, res=2):
        h2, w2 = H // res, W // res
        th = self.th + rot / np.sqrt(self.r + 0.15)
        x = self.r * np.cos(th); y = self.r * np.sin(th); z = self.z
        ct, st = math.cos(tilt), math.sin(tilt)
        y2 = y * ct - z * st
        cy_, sy_ = math.cos(yaw), math.sin(yaw)
        x2 = x * cy_ - y2 * sy_; y3 = x * sy_ + y2 * cy_
        px = ((cx + x2 * scale) / res).astype(np.int32); py = ((cy + y3 * scale) / res).astype(np.int32)
        ok = (px >= 0) & (px < w2) & (py >= 0) & (py < h2)
        idx = py[ok] * w2 + px[ok]
        acc = np.zeros((h2 * w2, 3), np.float32)
        k = 40.0 * (600.0 / max(scale, 50)) ** 1.0 * 0.5
        for c in range(3):
            acc[:, c] = np.bincount(idx, weights=self.col[ok, c], minlength=h2 * w2)
        img = acc.reshape(h2, w2, 3) * min(1.0, k / 40.0 + 0.35)
        core = cv2.GaussianBlur(img, (0, 0), max(2, scale / res * 0.05))
        img = cv2.GaussianBlur(img, (0, 0), 0.6) + core * 0.9 + cv2.GaussianBlur(img, (0, 0), max(4, scale / res * 0.15)) * 0.6
        img = 255 * (1 - np.exp(-img / 255 * 1.3)) * alpha
        img = cv2.resize(img, (W, H), interpolation=cv2.INTER_LINEAR)
        f[:, :, :3] = np.clip(f[:, :, :3].astype(np.float32) + img, 0, 255).astype(np.uint8)

def galaxy_sprite(g, size, tilt, yaw, rot=0.0):
    canvas = np.zeros((H, W, 4), np.uint8)
    g.draw(canvas, W / 2, H / 2, size * 0.45, rot, tilt, yaw, res=1)
    x0, y0 = int(W / 2 - size / 2), int(H / 2 - size / 2)
    return canvas[y0:y0 + size, x0:x0 + size, :3].copy()

# ------------------------------------------------------------------ black hole
class BlackHole:
    def __init__(self, D=900):
        self.D = D
        yy, xx = np.mgrid[0:D, 0:D].astype(np.float32)
        self.dx = (xx - D / 2) / (D / 2); self.dy = (yy - D / 2) / (D / 2)
        self.rr = np.sqrt(self.dx ** 2 + self.dy ** 2); self.aa = np.arctan2(self.dy, self.dx)
        self.tex = tex_noise([(0, (20, 60, 170)), (0.45, (60, 160, 255)), (0.8, (170, 225, 255)), (1, (235, 250, 255))], seed=55, base=3, aspect=8, oct=6)

    def _band(self, r, ang, rin, rout, t, k=1.0):
        u = ((ang / (2 * math.pi) + 0.5) * TW + t * 260 / (r + 0.3)) % TW
        v = np.clip((r - rin) / (rout - rin), 0, 1) * (TH - 1)
        c = cv2.remap(self.tex, u.astype(np.float32), v.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP).astype(np.float32)
        m = np.clip((rout - r) / (rout - rin) * 3, 0, 1) * np.clip((r - rin) * 25, 0, 1) * ((r > rin) & (r < rout))
        return c * (m * k)[..., None]

    def draw(self, f, cx, cy, size, t=0.0):
        dx, dy, rr, aa = self.dx, self.dy, self.rr, self.aa
        flat = 0.17
        ex, ey = dx, dy / flat
        r = np.sqrt(ex * ex + ey * ey); ang = np.arctan2(ey, ex)
        dopp = (0.6 + 0.5 * np.cos(ang))[..., None]
        disk = self._band(r, ang, 0.40, 1.0, t, 1.15) * dopp
        halo = self._band(rr * 1.0, aa, 0.30, 0.55, t * 0.7, 0.95) * (0.55 + 0.45 * np.abs(np.sin(aa)))[..., None]
        shadow = (rr < 0.285)
        back = disk * (dy < 0)[..., None]
        front = disk * (dy >= 0)[..., None]
        out = back + halo
        out[shadow] = 0
        out += np.exp(-((rr - 0.295) / 0.008) ** 2)[..., None] * np.array((215, 245, 255), np.float32)
        out = np.where((front.sum(-1, keepdims=True) > 2), np.maximum(out, front) * 0.4 + front * 0.75, out)
        s = int(size)
        img = cv2.resize(out, (s, s)); sh = cv2.resize(shadow.astype(np.float32), (s, s))
        x0, y0 = int(cx - s / 2), int(cy - s / 2)
        xa, ya = max(0, x0), max(0, y0); x1, y1 = min(W, x0 + s), min(H, y0 + s)
        reg = f[ya:y1, xa:x1, :3].astype(np.float32)
        sm = sh[ya - y0:y1 - y0, xa - x0:x1 - x0][..., None]
        im = img[ya - y0:y1 - y0, xa - x0:x1 - x0]
        f[ya:y1, xa:x1, :3] = np.clip(reg * (1 - sm) + im, 0, 255).astype(np.uint8)
        add_glow(f, cx, cy, size * 0.45, (30, 90, 200), 0.3)

# ------------------------------------------------------------------ cairo overlay
def cairo_ctx(f):
    surf = cairo.ImageSurface.create_for_data(memoryview(f), cairo.FORMAT_ARGB32, W, H, W * 4)
    return surf, cairo.Context(surf)

def label(f, txt, x, y, size=64, color=(1, 1, 1), alpha=1.0, font="Archivo Black", outline=10, align="center", glow=False):
    surf, ctx = cairo_ctx(f)
    ctx.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
    lines = txt.split("\n")
    lh = size * 1.15
    for i, ln in enumerate(lines):
        e = ctx.text_extents(ln)
        xx = x - e.x_advance / 2 if align == "center" else x
        yy = y + (i - (len(lines) - 1) / 2) * lh + e.height / 2
        ctx.move_to(xx, yy); ctx.text_path(ln)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        if outline:
            ctx.set_source_rgba(0, 0, 0, 0.85 * alpha); ctx.set_line_width(outline); ctx.stroke_preserve()
        ctx.set_source_rgba(color[2], color[1], color[0], alpha) if False else ctx.set_source_rgba(color[0], color[1], color[2], alpha)
        ctx.fill()
    surf.flush()

def line2d(f, pts, color=(1, 1, 1), width=4, alpha=1.0, dash=None):
    surf, ctx = cairo_ctx(f)
    ctx.set_source_rgba(color[0], color[1], color[2], alpha); ctx.set_line_width(width)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    if dash: ctx.set_dash(dash)
    ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    ctx.stroke(); surf.flush()

def circle2d(f, x, y, r, color=(1, 1, 1), width=4, alpha=1.0, fill=False, dash=None):
    surf, ctx = cairo_ctx(f)
    ctx.set_source_rgba(color[0], color[1], color[2], alpha)
    if dash: ctx.set_dash(dash)
    ctx.arc(x, y, r, 0, 2 * math.pi)
    if fill: ctx.fill()
    else: ctx.set_line_width(width); ctx.stroke()
    surf.flush()
