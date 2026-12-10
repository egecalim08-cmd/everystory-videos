"""Blok Kasaba ("Block Town") visual set for EveryStory — the "In This Town" format.

A tiny painter's-algorithm 3D renderer on top of cairo: blocky avatars (box limbs, cube head with a flat printed
face), a colourful block town, real projected shadows (one light direction, or a point light at night), leashes,
mirrors. Generic look, no game branding/logos/UI.

World: y up, ground at y=0, 1 unit ~ one block. An avatar is ~5.2 units tall and faces +z at yaw=0.
Arms: swing angle 0 = hanging, +pi/2 = forward, +pi = up (numerically interpolated, never wrapped).
      side angle >0 raises the arm outward (for a wave).

Typical use (see episodes/inthistown_01/episode.py):
    w = World(light=DAY)
    w.add(*town_street())
    w.add(*avatar(LOOKS['you'], walk_pose(t), pos=(x, 0, 2), yaw=math.pi/2))
    w.ghost(LOOKS['you'], pose, pos)                # a shadow without a body (leashed shadows)
    w.leash(hand_point, ghost_neck_shadow_point)
    render_world(ctx, w, Cam(...), comp)            # comp = BlockComp (blurred bg + sharp fg + rim light)
"""
import math
import numpy as np
import cairo
from engine import W, H, hexc, setc, clamp, lerp, ease, prog, glow

# ---------------------------------------------------------------- math
def _n(v):
    v = np.asarray(v, dtype=float)
    return v / (np.linalg.norm(v) or 1.0)

def rx(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])

def ry(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])

def rz(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])

class Xf:
    """rigid transform p -> R p + t (with optional uniform scale folded into R)"""
    def __init__(self, R=None, t=(0, 0, 0)):
        self.R = np.eye(3) if R is None else np.asarray(R, float)
        self.t = np.asarray(t, float)

    def __mul__(self, o):
        return Xf(self.R @ o.R, self.R @ o.t + self.t)

    def ap(self, P):
        return np.asarray(P, float) @ self.R.T + self.t

def T(x, y, z):
    return Xf(None, (x, y, z))

def Rot(R):
    return Xf(R)

def S(s):
    return Xf(np.eye(3) * s)

def mix(c1, c2, f):
    a, b = hexc(c1) if isinstance(c1, str) else c1, hexc(c2) if isinstance(c2, str) else c2
    return (lerp(a[0], b[0], f), lerp(a[1], b[1], f), lerp(a[2], b[2], f), 1.0)

def rgb(c):
    return hexc(c) if isinstance(c, str) else c

# ---------------------------------------------------------------- camera
class Cam:
    def __init__(self, pos, target, fov=48.0, roll=0.0):
        self.pos = np.asarray(pos, float)
        self.target = np.asarray(target, float)
        f = _n(np.asarray(target, float) - self.pos)
        r = np.cross(f, (0, 1, 0))
        if np.linalg.norm(r) < 1e-6:
            r = np.array([1.0, 0, 0])
        r = _n(r); u = np.cross(r, f)
        if roll:
            c, s = math.cos(roll), math.sin(roll)
            r, u = r * c + u * s, -r * s + u * c
        self.f, self.r, self.u = f, r, u
        self.focal = (H / 2) / math.tan(math.radians(fov) / 2)
        self.near = 0.15

    def to_cam(self, P):
        d = np.asarray(P, float) - self.pos
        return np.stack([d @ self.r, d @ self.u, d @ self.f], -1)

    def scr(self, C):
        z = np.maximum(C[..., 2], 1e-4)
        return np.stack([W / 2 + self.focal * C[..., 0] / z, H / 2 - self.focal * C[..., 1] / z], -1)

    def proj(self, P):
        return self.scr(self.to_cam(P))

    def depth(self, P):
        return (np.asarray(P, float) - self.pos) @ self.f

def lerp_cam(a, b, u, fov_a=48.0, fov_b=48.0, roll=0.0):
    """a, b = (pos, target) tuples"""
    p = np.asarray(a[0], float) * (1 - u) + np.asarray(b[0], float) * u
    q = np.asarray(a[1], float) * (1 - u) + np.asarray(b[1], float) * u
    return Cam(p, q, lerp(fov_a, fov_b, u), roll)

def orbit(target, dist, elev=12.0, azim=0.0, fov=40.0, roll=0.0):
    """camera at `dist` from target; elev/azim in degrees (azim 0 = on the +z side, positive -> toward +x)"""
    tg = np.asarray(target, float)
    e, a = math.radians(elev), math.radians(azim)
    pos = tg + dist * np.array([math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)])
    return Cam(pos, tg, fov, roll)

def orbit_lerp(u, A, B):
    """A, B = (target, dist, elev, azim, fov)"""
    u = ease(u)
    tg = np.asarray(A[0], float) * (1 - u) + np.asarray(B[0], float) * u
    return orbit(tg, lerp(A[1], B[1], u), lerp(A[2], B[2], u), lerp(A[3], B[3], u), lerp(A[4], B[4], u))

def clip_near(C, near):
    """Sutherland-Hodgman clip of a camera-space polygon against z >= near."""
    out = []
    n = len(C)
    for i in range(n):
        a, b = C[i], C[(i + 1) % n]
        ia, ib = a[2] >= near, b[2] >= near
        if ia:
            out.append(a)
        if ia != ib:
            k = (near - a[2]) / (b[2] - a[2])
            out.append(a + (b - a) * k)
    return np.array(out) if len(out) >= 3 else None

# ---------------------------------------------------------------- lights
class Light:
    """kind 'sun': dir points TOWARD the light. kind 'point': pos of the lamp. ambient 0..1, tint colour."""
    def __init__(self, kind='sun', dir=(-0.55, 0.78, 0.42), pos=(0, 8, 0), ambient=0.52, tint='#FFF4E0',
                 shadow='#1B2140', shadow_a=0.5, fog='#BFE3FF', fog0=40.0, fog1=140.0, fog_max=0.55, power=1.0,
                 reach=26.0):
        self.kind, self.dir, self.pos = kind, _n(dir), np.asarray(pos, float)
        self.ambient, self.tint, self.shadow, self.shadow_a = ambient, rgb(tint), shadow, shadow_a
        self.fog, self.fog0, self.fog1, self.fog_max = rgb(fog), fog0, fog1, fog_max
        self.power, self.reach = power, reach

    def shade(self, col, normal, center):
        c = rgb(col)
        if self.kind == 'sun':
            d = max(0.0, float(np.dot(normal, self.dir)))
            k = self.ambient + (1 - self.ambient) * d * self.power
        else:
            v = self.pos - center; dist = np.linalg.norm(v) or 1.0
            d = max(0.0, float(np.dot(normal, v / dist)))
            att = clamp(1.0 - dist / self.reach) ** 1.6
            k = self.ambient + d * att * self.power * 1.5
        k = min(k, 1.25)
        tt = self.tint
        return (min(1, c[0] * k * tt[0]), min(1, c[1] * k * tt[1]), min(1, c[2] * k * tt[2]), 1.0)

    def fogged(self, c, depth):
        f = clamp((depth - self.fog0) / (self.fog1 - self.fog0)) * self.fog_max
        return (lerp(c[0], self.fog[0], f), lerp(c[1], self.fog[1], f), lerp(c[2], self.fog[2], f), 1.0)

    def project(self, P, plane_y=0.0):
        """project world points onto the horizontal plane y=plane_y along the light"""
        P = np.asarray(P, float)
        if self.kind == 'sun':
            d = -self.dir
            k = (plane_y - P[:, 1]) / (d[1] if abs(d[1]) > 1e-4 else -1e-4)
            return P + k[:, None] * d[None, :]
        L = self.pos
        ys = np.minimum(P[:, 1], L[1] - 0.25)
        k = (L[1] - plane_y) / (L[1] - ys)
        Q = L[None, :] + (np.stack([P[:, 0], ys, P[:, 2]], -1) - L[None, :]) * k[:, None]
        Q[:, 1] = plane_y
        return Q

DAY = dict(kind='sun', dir=(-0.32, 0.6, -0.74), ambient=0.66, tint='#FFF6E8', shadow='#141A3C', shadow_a=0.62,
           fog='#CFE8FF', fog0=35, fog1=150, fog_max=0.6)
NOON = dict(kind='sun', dir=(0.05, 1.0, -0.3), ambient=0.6, tint='#FFFBF0', shadow='#1A2045', shadow_a=0.6,
            fog='#E3F2FF', fog0=35, fog1=150, fog_max=0.6)
MORNING = dict(kind='sun', dir=(0.7, 0.45, 0.35), ambient=0.5, tint='#FFE6C8', shadow='#1E1E40', shadow_a=0.5,
               fog='#F4D9C4', fog0=30, fog1=130, fog_max=0.6)
def NIGHT(lamp=(0, 7.5, 0), power=1.0):
    return dict(kind='point', pos=lamp, ambient=0.3, tint='#FFE2B8', shadow='#05060C', shadow_a=0.78,
                fog='#1A2442', fog0=18, fog1=80, fog_max=0.75, power=power, reach=26)

# ---------------------------------------------------------------- solids
# corner index = sx*4 + sy*2 + sz (s: 0 -> minus, 1 -> plus); faces as TL, TR, BR, BL seen from outside
def _ci(sx, sy, sz):
    return sx * 4 + sy * 2 + sz
FACES = {
    'front': (_ci(0, 1, 1), _ci(1, 1, 1), _ci(1, 0, 1), _ci(0, 0, 1)),
    'back': (_ci(1, 1, 0), _ci(0, 1, 0), _ci(0, 0, 0), _ci(1, 0, 0)),
    'right': (_ci(1, 1, 1), _ci(1, 1, 0), _ci(1, 0, 0), _ci(1, 0, 1)),
    'left': (_ci(0, 1, 0), _ci(0, 1, 1), _ci(0, 0, 1), _ci(0, 0, 0)),
    'top': (_ci(0, 1, 0), _ci(1, 1, 0), _ci(1, 1, 1), _ci(0, 1, 1)),
    'bottom': (_ci(0, 0, 1), _ci(1, 0, 1), _ci(1, 0, 0), _ci(0, 0, 0)),
}
_CORN = np.array([[sx, sy, sz] for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)], float)

class Solid:
    """verts (N,3) world; faces: list of [idx tuple, colour, decal fn or None, emissive bool]"""
    def __init__(self, verts, faces, cast=True, tag='', bevel=True, outline=0.0):
        self.v = np.asarray(verts, float)
        self.faces = faces
        self.cast, self.tag, self.bevel, self.outline = cast, tag, bevel, outline
        self.center = self.v.mean(0)
        self.dark = 0.0          # 0..1 -> drawn as a flat black silhouette (the "shadow person")
        self.alpha = 1.0

def box(xf, size, col, decals=None, cast=True, tag='', emissive=(), cols=None, center=(0, 0, 0), skip=()):
    """box of size (w,h,d) centred at local `center`, transformed by xf. decals: {face: fn(ctx, M, k)}.
    cols: {face: colour} overrides."""
    hs = np.asarray(size, float) / 2
    P = xf.ap(_CORN * hs + np.asarray(center, float))
    faces = []
    for name, idx in FACES.items():
        if name in skip:
            continue
        c = (cols or {}).get(name, col)
        faces.append([idx, c, (decals or {}).get(name), name in emissive])
    return Solid(P, faces, cast, tag)

def wedge(xf, w, h, d, col, gable_col=None, cast=True):
    """gable roof: base w x d at y=0, ridge along x at height h (local), transformed by xf"""
    P = xf.ap([(-w / 2, 0, d / 2), (w / 2, 0, d / 2), (w / 2, 0, -d / 2), (-w / 2, 0, -d / 2),
               (-w / 2, h, 0), (w / 2, h, 0)])
    g = gable_col or col
    faces = [[(4, 5, 1, 0), col, None, False],        # front slope
             [(5, 4, 3, 2), col, None, False],        # back slope
             [(5, 2, 1), g, None, False],             # right gable
             [(4, 0, 3), g, None, False],             # left gable
             [(0, 1, 2, 3), g, None, False]]          # bottom
    return Solid(P, faces, cast)

class Stroke:
    """a 3D polyline drawn as a line (leash, pole wire)."""
    def __init__(self, pts, col='#3A1F12', width=0.09, cast=False, dark_ok=True, end_ring=None):
        self.pts = np.asarray(pts, float)
        self.col, self.width, self.cast = col, width, cast
        self.center = self.pts.mean(0)
        self.end_ring = end_ring
        self.dark = 0.0; self.alpha = 1.0

class Sprite:
    """a screen-facing 2D drawing anchored at a world point: fn(ctx, x, y, scale) with scale = px per unit."""
    def __init__(self, p, fn, bias=0.0):
        self.p = np.asarray(p, float); self.fn = fn; self.center = self.p; self.bias = bias
        self.dark = 0.0; self.alpha = 1.0; self.cast = False

# ---------------------------------------------------------------- decals (drawn in face uv space)
def face_map(Q):
    """Q = 4 screen points TL TR BR BL -> M(u, v) bilinear (u right, v down)"""
    TL, TR, BR, BL = Q
    def M(u, v):
        a = TL + (TR - TL) * u; b = BL + (BR - BL) * u
        return a + (b - a) * v
    return M

def uv_poly(ctx, M, pts):
    for i, (u, v) in enumerate(pts):
        x, y = M(u, v)
        if i == 0:
            ctx.move_to(x, y)
        else:
            ctx.line_to(x, y)
    ctx.close_path()

def uv_rect(ctx, M, u0, v0, u1, v1):
    uv_poly(ctx, M, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])

def uv_ellipse(ctx, M, cu, cv, ru, rv, n=18):
    uv_poly(ctx, M, [(cu + ru * math.cos(2 * math.pi * k / n), cv + rv * math.sin(2 * math.pi * k / n)) for k in range(n)])

def uv_line(ctx, M, pts, width_uv, k):
    for i, (u, v) in enumerate(pts):
        x, y = M(u, v)
        if i == 0:
            ctx.move_to(x, y)
        else:
            ctx.line_to(x, y)
    ctx.set_line_width(max(1.0, width_uv * k)); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.stroke()

def face_decal(expr='smile', blink=0.0, talk=0.0, look=(0.0, 0.0), glasses=False, mustache=False, glow_eyes=False):
    """flat printed face. expr: smile, happy, neutral, worried, scared, grin, whisper, sleep, stare"""
    def fn(ctx, M, k, dark=0.0):
        lx, ly = look
        ink = (0.07, 0.06, 0.08, 1) if not glow_eyes else (1, 1, 1, 1)
        eye_h = {'scared': 0.17, 'stare': 0.13, 'grin': 0.08, 'sleep': 0.02}.get(expr, 0.12) * (1 - 0.9 * blink)
        eye_w = {'scared': 0.075, 'stare': 0.07}.get(expr, 0.06)
        for su in (0.33, 0.67):
            cu, cv = su + lx * 0.05, 0.42 + ly * 0.04
            if expr == 'sleep' or blink > 0.8:
                uv_line(ctx, M, [(cu - 0.07, cv), (cu + 0.07, cv)], 0.035, k); continue
            ctx.set_source_rgba(*ink); uv_ellipse(ctx, M, cu, cv, eye_w, eye_h); ctx.fill()
            if not glow_eyes and expr != 'grin':
                ctx.set_source_rgba(1, 1, 1, 0.9); uv_ellipse(ctx, M, cu - 0.02, cv - eye_h * 0.45, 0.018, 0.024); ctx.fill()
        ctx.set_source_rgba(*ink)
        if expr in ('worried', 'scared'):
            uv_line(ctx, M, [(0.24, 0.28), (0.41, 0.22)], 0.032, k)
            uv_line(ctx, M, [(0.59, 0.22), (0.76, 0.28)], 0.032, k)
        if expr == 'grin':
            for su, sg in ((0.33, 1), (0.67, -1)):
                uv_line(ctx, M, [(su - 0.09 * sg, 0.24), (su + 0.09 * sg, 0.31)], 0.035, k)
        # mouth
        if talk > 0.05:
            o = 0.03 + 0.07 * talk
            ctx.set_source_rgba(0.25, 0.05, 0.07, 1); uv_ellipse(ctx, M, 0.5, 0.7, 0.09, o); ctx.fill()
        elif expr in ('smile', 'happy'):
            r = 0.17 if expr == 'happy' else 0.13
            pts = [(0.5 + r * math.cos(a), 0.6 + r * 0.8 * math.sin(a)) for a in np.linspace(0.35, math.pi - 0.35, 10)]
            if expr == 'happy':
                ctx.set_source_rgba(0.07, 0.06, 0.08, 1); uv_poly(ctx, M, pts); ctx.fill()
            else:
                uv_line(ctx, M, pts, 0.035, k)
        elif expr == 'grin':
            pts = [(0.5 + 0.24 * math.cos(a), 0.6 + 0.16 * math.sin(a)) for a in np.linspace(0.15, math.pi - 0.15, 14)]
            ctx.set_source_rgba(*ink); uv_poly(ctx, M, pts); ctx.fill()
            ctx.set_source_rgba(1, 1, 1, 1)
            for kk in range(5):
                u = 0.33 + kk * 0.085
                uv_rect(ctx, M, u, 0.62, u + 0.06, 0.67); ctx.fill()
        elif expr in ('worried', 'whisper'):
            uv_line(ctx, M, [(0.42, 0.72), (0.5, 0.69), (0.58, 0.72)], 0.03, k)
        elif expr == 'scared':
            ctx.set_source_rgba(*ink); uv_ellipse(ctx, M, 0.5, 0.72, 0.06, 0.07); ctx.fill()
        elif expr in ('neutral', 'stare'):
            uv_line(ctx, M, [(0.42, 0.71), (0.58, 0.71)], 0.03, k)
        if glasses:
            ctx.set_source_rgba(0.3, 0.25, 0.3, 1)
            for su in (0.33, 0.67):
                uv_ellipse(ctx, M, su, 0.42, 0.11, 0.1)
                ctx.set_line_width(max(1, 0.025 * k)); ctx.stroke()
            uv_line(ctx, M, [(0.44, 0.42), (0.56, 0.42)], 0.02, k)
        if mustache:
            ctx.set_source_rgba(0.85, 0.85, 0.85, 1)
            uv_poly(ctx, M, [(0.3, 0.6), (0.5, 0.55), (0.7, 0.6), (0.62, 0.66), (0.5, 0.62), (0.38, 0.66)]); ctx.fill()
    fn.glow = glow_eyes
    return fn

def zipper_decal(col='#000000', pocket=True, strap=None, sash=None, tie=None):
    def fn(ctx, M, k, dark=0.0):
        if pocket:
            setc(ctx, col, 0.25); uv_rect(ctx, M, 0.25, 0.62, 0.75, 0.9); ctx.fill()
        if strap:
            setc(ctx, strap); uv_poly(ctx, M, [(0.12, 0.0), (0.3, 0.0), (0.95, 0.85), (0.95, 1.0), (0.85, 1.0)]); ctx.fill()
        if sash:
            setc(ctx, sash); uv_poly(ctx, M, [(0.0, 0.05), (0.22, 0.0), (1.0, 0.82), (1.0, 1.0), (0.8, 1.0)]); ctx.fill()
            setc(ctx, '#F4D35E'); uv_ellipse(ctx, M, 0.5, 0.48, 0.07, 0.07); ctx.fill()
        if tie:
            setc(ctx, '#F2F2F2'); uv_poly(ctx, M, [(0.38, 0.0), (0.62, 0.0), (0.5, 0.3)]); ctx.fill()
            setc(ctx, tie); uv_poly(ctx, M, [(0.46, 0.04), (0.54, 0.04), (0.57, 0.5), (0.5, 0.58), (0.43, 0.5)]); ctx.fill()
    return fn

# ---------------------------------------------------------------- avatars
LOOKS = {
    'you': dict(skin='#F2C9A0', shirt='#F5B82E', pants='#2F4C80', shoes='#2A2A2A', hair='#5A3A22', hood=True,
                hat=None, arms='#F5B82E'),
    'neighbor': dict(skin='#C98E62', shirt='#3E9B57', pants='#6B4B33', shoes='#2A2A2A', hair='#2B1D14', hood=False,
                     hat='bucket', hat_col='#2F7D45', arms='#3E9B57'),
    'mayor': dict(skin='#E8B48C', shirt='#2C2F45', pants='#23253A', shoes='#141414', hair='#C9C9C9', hood=False,
                  hat='top', hat_col='#151515', arms='#2C2F45', sash='#C8323A', mustache=True),
    'mailman': dict(skin='#8D5A3B', shirt='#7FB3E8', pants='#25385F', shoes='#1E1E1E', hair='#1C1410', hood=False,
                    hat='cap', hat_col='#2456A6', arms='#7FB3E8', strap='#7A4B26'),
    'grandma': dict(skin='#F0C8B0', shirt='#B48CC8', pants='#7E5F96', shoes='#5A4636', hair='#D9D9D9', hood=False,
                    hat='bun', arms='#B48CC8', glasses=True),
    'kid1': dict(skin='#F1C27D', shirt='#E8505B', pants='#3B3B58', shoes='#FFFFFF', hair='#E0B040', hood=False,
                 hat=None, arms='#E8505B'),
    'kid2': dict(skin='#7A4A30', shirt='#4D9DE0', pants='#2D2D2D', shoes='#E15554', hair='#140D0A', hood=False,
                 hat='cap', hat_col='#E15554', arms='#4D9DE0'),
    'kid3': dict(skin='#E9B48F', shirt='#9B5DE5', pants='#4A4A6A', shoes='#F2F2F2', hair='#A0522D', hood=False,
                 hat=None, arms='#9B5DE5', pigtails=True),
    'lady': dict(skin='#D9A07A', shirt='#F28C28', pants='#3C4A5A', shoes='#3A2A20', hair='#3A2418', hood=False,
                 hat=None, arms='#F28C28', long_hair=True),
    'man': dict(skin='#B97F5A', shirt='#2EC4B6', pants='#384252', shoes='#202020', hair='#1E1612', hood=False,
                hat=None, arms='#2EC4B6'),
    'oldman': dict(skin='#E3B795', shirt='#8C6D4F', pants='#4A3E35', shoes='#202020', hair='#BDBDBD', hood=False,
                   hat='cap', hat_col='#5B6B4B', arms='#8C6D4F'),
}

def pose(**kw):
    p = dict(la=0.0, ra=0.0, las=0.0, ras=0.0, ll=0.0, rl=0.0, hy=0.0, hp=0.0, lean=0.0, bob=0.0, roll=0.0,
             expr='smile', blink=0.0, talk=0.0, look=(0.0, 0.0), sit=False)
    p.update(kw)
    return p

def walk_pose(phase, amp=0.55, run=False, **kw):
    """phase in cycles; legs and arms swing opposite; bob keeps the stance foot on the ground"""
    a = (0.95 if run else amp)
    s = math.sin(phase * 2 * math.pi)
    leg = a * s
    p = pose(ll=leg, rl=-leg, la=-leg * (1.15 if run else 0.9), ra=leg * (1.15 if run else 0.9),
             lean=0.22 if run else 0.0, **kw)
    p['bob'] = 2.0 * math.cos(abs(leg)) - 2.0
    return p

def blink_at(t, seed=0, period=3.3):
    ph = (t + seed * 1.37) % period
    return 1.0 if ph < 0.12 else 0.0

def avatar(look, p=None, pos=(0, 0, 0), yaw=0.0, pitch=0.0, scale=1.0, cast=True, dark=0.0, glow_eyes=False,
           collar=None, hold_leash=None, extra=None):
    """returns list of Solids. pitch rotates the whole body about the feet (lying = -pi/2, on its back)."""
    p = p or pose()
    L = look
    root = T(*pos) * Rot(ry(yaw)) * Rot(rx(pitch)) * S(scale)
    hip = root * T(0, 2.0 + p['bob'], 0) * Rot(rz(p['roll'])) * Rot(rx(p['lean']))
    out = []
    def add(xf, size, col, center=(0, 0, 0), decals=None, cols=None):
        b = box(xf, size, col, decals=decals, cast=cast, cols=cols, center=center)
        b.dark = dark
        out.append(b)
        return b
    # legs (pivot at hip joint)
    for sx, ang in ((-0.5, p['rl']), (0.5, p['ll'])):
        lx = hip * T(sx, 0, 0) * Rot(rx(-ang))
        add(lx, (0.98, 1.6, 0.98), L['pants'], center=(0, -0.8, 0))
        add(lx, (1.0, 0.42, 1.04), L['shoes'], center=(0, -1.79, 0.02))
    # torso
    tor = hip
    dec = zipper_decal(pocket=L.get('hood', False), strap=L.get('strap'), sash=L.get('sash'),
                       tie='#8A1C2B' if L.get('sash') else None)
    add(tor, (2.0, 2.0, 1.0), L['shirt'], center=(0, 1.0, 0), decals={'front': dec})
    if L.get('hood'):                                           # hood bunched on the back + shoulders
        add(tor, (1.6, 0.55, 0.5), L['shirt'], center=(0, 1.95, -0.55))
    # arms (pivot at shoulder)
    for sx, ang, side in ((-1.5, p['ra'], -p['ras']), (1.5, p['la'], p['las'])):
        ax = tor * T(sx, 1.65, 0) * Rot(rz(side)) * Rot(rx(-ang))
        add(ax, (0.98, 1.55, 0.98), L['arms'], center=(0, -0.48, 0))
        add(ax, (0.92, 0.5, 0.92), L['skin'], center=(0, -1.5, 0))
    # head
    hd = tor * T(0, 2.0, 0) * Rot(ry(p['hy'])) * Rot(rx(-p['hp']))
    fd = face_decal(p['expr'], p['blink'], p['talk'], p['look'], L.get('glasses', False), L.get('mustache', False),
                    glow_eyes)
    add(hd, (1.25, 1.25, 1.25), L['skin'], center=(0, 0.66, 0), decals={'front': fd})
    hair = L['hair']
    if L.get('hood'):
        add(hd, (1.36, 0.36, 1.36), hair, center=(0, 1.3, 0.0))
        add(hd, (1.36, 0.7, 0.3), hair, center=(0, 1.0, -0.56))
    elif L.get('hat') == 'top':
        add(hd, (1.65, 0.1, 1.65), L['hat_col'], center=(0, 1.34, 0))
        add(hd, (1.05, 1.15, 1.05), L['hat_col'], center=(0, 1.95, 0))
        add(hd, (1.07, 0.2, 1.07), '#8A1C2B', center=(0, 1.47, 0))
        add(hd, (1.35, 0.32, 0.3), hair, center=(0, 0.95, -0.55))
    elif L.get('hat') == 'cap':
        add(hd, (1.36, 0.42, 1.36), L['hat_col'], center=(0, 1.42, 0))
        add(hd, (1.1, 0.1, 0.6), L['hat_col'], center=(0, 1.26, 0.9))
    elif L.get('hat') == 'bucket':
        add(hd, (1.75, 0.12, 1.75), L['hat_col'], center=(0, 1.3, 0))
        add(hd, (1.3, 0.5, 1.3), L['hat_col'], center=(0, 1.58, 0))
    elif L.get('hat') == 'bun':
        add(hd, (1.36, 0.3, 1.36), hair, center=(0, 1.36, 0))
        add(hd, (0.62, 0.62, 0.62), hair, center=(0, 1.55, -0.55))
        add(hd, (1.36, 0.8, 0.3), hair, center=(0, 0.95, -0.56))
    else:
        add(hd, (1.36, 0.34, 1.36), hair, center=(0, 1.36, 0))
        add(hd, (1.36, 0.8 if not L.get('long_hair') else 1.5, 0.3), hair,
            center=(0, 1.0 if not L.get('long_hair') else 0.66, -0.56))
        if L.get('pigtails'):
            for sx in (-0.85, 0.85):
                add(hd, (0.4, 0.55, 0.4), hair, center=(sx, 0.95, -0.3))
    if collar:
        add(tor, (1.3, 0.22, 1.2), collar, center=(0, 2.05, 0))
    return out

def hand_point(look, p, pos, yaw=0.0, side='right', scale=1.0, pitch=0.0):
    """world position of a hand (bottom of the arm), for leashes"""
    root = T(*pos) * Rot(ry(yaw)) * Rot(rx(pitch)) * S(scale)
    hip = root * T(0, 2.0 + p['bob'], 0) * Rot(rz(p['roll'])) * Rot(rx(p['lean']))
    if side == 'right':
        ax = hip * T(-1.5, 1.65, 0) * Rot(rz(-p['ras'])) * Rot(rx(-p['ra']))
    else:
        ax = hip * T(1.5, 1.65, 0) * Rot(rz(p['las'])) * Rot(rx(-p['la']))
    return ax.ap([(0, -1.7, 0)])[0]

def neck_point(p, pos, yaw=0.0, scale=1.0, pitch=0.0):
    root = T(*pos) * Rot(ry(yaw)) * Rot(rx(pitch)) * S(scale)
    hip = root * T(0, 2.0 + p['bob'], 0) * Rot(rz(p['roll'])) * Rot(rx(p['lean']))
    return hip.ap([(0, 2.05, 0)])[0]

def head_point(p, pos, yaw=0.0, scale=1.0, pitch=0.0):
    root = T(*pos) * Rot(ry(yaw)) * Rot(rx(pitch)) * S(scale)
    hip = root * T(0, 2.0 + p['bob'], 0) * Rot(rz(p['roll'])) * Rot(rx(p['lean']))
    return hip.ap([(0, 2.66, 0)])[0]

def dog(pos, yaw=0.0, phase=0.0, run=0.0, jump=0.0, col='#B5763C', cast=True):
    """blocky dog, ~2 units tall at the head; faces +z at yaw=0"""
    out = []
    root = T(pos[0], pos[1] + jump, pos[2]) * Rot(ry(yaw))
    sw = math.sin(phase * 2 * math.pi) * (0.25 + 0.5 * run)
    def add(xf, size, c, center, decals=None):
        b = box(xf, size, c, decals=decals, cast=cast, center=center); out.append(b)
    for sx, sz, ph in ((-0.4, 0.75, 0), (0.4, 0.75, 1), (-0.4, -0.75, 1), (0.4, -0.75, 0)):
        lx = root * T(sx, 0.95, sz) * Rot(rx(sw if ph else -sw))
        add(lx, (0.36, 0.95, 0.36), col, (0, -0.47, 0))
    add(root, (1.1, 0.8, 2.2), col, (0, 1.25, 0))
    hd = root * T(0, 1.75, 1.15)
    def dface(ctx, M, k, dark=0.0):
        ctx.set_source_rgba(0.07, 0.06, 0.08, 1)
        for su in (0.3, 0.7):
            uv_ellipse(ctx, M, su, 0.38, 0.07, 0.1); ctx.fill()
        uv_ellipse(ctx, M, 0.5, 0.78, 0.12, 0.08); ctx.fill()
    add(hd, (0.95, 0.85, 0.85), col, (0, 0, 0.2), decals={'front': dface})
    add(hd, (0.6, 0.38, 0.45), '#E9D2B0', (0, -0.18, 0.75))
    add(hd, (0.18, 0.12, 0.08), '#1A1A1A', (0, -0.04, 0.99))
    for sx in (-0.4, 0.4):
        add(hd, (0.25, 0.45, 0.2), '#7A4A22', (sx, 0.45, 0.1))
    tl = root * T(0, 1.5, -1.1) * Rot(rx(-0.9 + 0.3 * math.sin(phase * 12)))
    add(tl, (0.2, 0.9, 0.2), col, (0, 0.45, 0))
    return out

# ---------------------------------------------------------------- town props
def _windows(cols=2, rows=1, lit=0.0, frame='#FFFFFF', glass='#8FD3FF', door=True, door_col='#7A4A2A', u0=0.12,
             u1=0.88, v0=0.18, v1=0.5, sign=None, sign_col='#FFFFFF', sign_bg='#2B4A8A', clock=False):
    def fn(ctx, M, k, dark=0.0):
        gw = (u1 - u0) / cols
        for r in range(rows):
            for c in range(cols):
                if door and r == rows - 1 and cols % 2 == 1 and c == cols // 2:
                    continue
                a0 = u0 + c * gw + gw * 0.18; a1 = u0 + (c + 1) * gw - gw * 0.18
                bh = (v1 - v0) / rows
                b0 = v0 + r * bh + bh * 0.12; b1 = v0 + (r + 1) * bh - bh * 0.12
                setc(ctx, frame); uv_rect(ctx, M, a0 - 0.02, b0 - 0.02, a1 + 0.02, b1 + 0.02); ctx.fill()
                g = mix(glass, '#FFD27A', lit)
                ctx.set_source_rgba(*g); uv_rect(ctx, M, a0, b0, a1, b1); ctx.fill()
                setc(ctx, frame); uv_rect(ctx, M, (a0 + a1) / 2 - 0.006, b0, (a0 + a1) / 2 + 0.006, b1); ctx.fill()
                if lit < 0.3:
                    ctx.set_source_rgba(1, 1, 1, 0.35); uv_poly(ctx, M, [(a0, b0), (a0 + (a1 - a0) * 0.4, b0), (a0, b0 + (b1 - b0) * 0.5)]); ctx.fill()
        if door:
            setc(ctx, frame); uv_rect(ctx, M, 0.38, 0.56, 0.62, 1.0); ctx.fill()
            setc(ctx, door_col); uv_rect(ctx, M, 0.4, 0.58, 0.6, 1.0); ctx.fill()
            setc(ctx, '#F4D35E'); uv_ellipse(ctx, M, 0.565, 0.8, 0.012, 0.015); ctx.fill()
        if sign:
            setc(ctx, sign_bg); uv_rect(ctx, M, 0.22, 0.04, 0.78, 0.14); ctx.fill()
            x0, y0 = M(0.22, 0.04); x1, y1 = M(0.78, 0.14)
            hgt = abs(y1 - y0) * 0.7
            if hgt > 6:
                ctx.save()
                ctx.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
                ctx.set_font_size(hgt)
                e = ctx.text_extents(sign)
                cx, cy = M(0.5, 0.09)
                sc = min(1.0, abs(x1 - x0) * 0.9 / max(1, e.x_advance))
                ctx.translate(cx, cy); ctx.scale(sc, 1)
                setc(ctx, sign_col); ctx.move_to(-e.x_advance / 2, hgt * 0.36); ctx.show_text(sign)
                ctx.restore()
        if clock:
            setc(ctx, '#FFFFFF'); uv_ellipse(ctx, M, 0.5, 0.12, 0.07, 0.07 * 0.8, 24); ctx.fill()
            uv_line(ctx, M, [(0.5, 0.12), (0.5, 0.075)], 0.012, k)
            uv_line(ctx, M, [(0.5, 0.12), (0.53, 0.13)], 0.012, k)
    return fn

def house(x, z, w=8, d=7, h=6, wall='#F28C8C', roof='#7A3B3B', yaw=0.0, lit=0.0, rows=1, door=True, chimney=True,
          sign=None, trim='#FFFFFF', door_col='#7A4A2A'):
    xf = T(x, 0, z) * Rot(ry(yaw))
    out = [box(xf, (w, h, d), wall, center=(0, h / 2, 0),
               decals={'front': _windows(3, rows, lit, trim, door=door, door_col=door_col, sign=sign,
                                         v0=0.16 if rows == 1 else 0.1, v1=0.5 if rows == 1 else 0.85),
                       'right': _windows(2, rows, lit, trim, door=False, v0=0.2, v1=0.55 if rows == 1 else 0.85),
                       'left': _windows(2, rows, lit, trim, door=False, v0=0.2, v1=0.55 if rows == 1 else 0.85)})]
    out.append(box(xf, (w + 0.4, 0.3, d + 0.4), trim, center=(0, h + 0.15, 0)))
    out.append(wedge(xf * T(0, h + 0.3, 0), w + 0.8, h * 0.45, d + 0.8, roof, gable_col=wall))
    if chimney:
        out.append(box(xf, (1.0, 2.4, 1.0), '#8C5A4A', center=(w * 0.28, h + 1.6, -d * 0.15)))
    if door:
        out.append(box(xf, (2.4, 0.3, 1.4), '#CFCFCF', center=(0, 0.15, d / 2 + 0.7)))      # step
    return out

def tree(x, z, s=1.0, col='#3FA34D', trunk='#7A5230'):
    xf = T(x, 0, z) * S(s)
    return [box(xf, (0.9, 3.2, 0.9), trunk, center=(0, 1.6, 0)),
            box(xf, (3.6, 2.4, 3.6), col, center=(0, 4.2, 0)),
            box(xf, (2.6, 1.6, 2.6), mix(col, '#FFFFFF', 0.12), center=(0, 6.0, 0))]

def streetlight(x, z, lit=1.0, yaw=0.0, flicker=1.0, hgt=7.6):
    xf = T(x, 0, z) * Rot(ry(yaw))
    out = [box(xf, (0.5, hgt, 0.5), '#3D4250', center=(0, hgt / 2, 0)),
           box(xf, (0.4, 0.35, 1.9), '#3D4250', center=(0, hgt - 0.1, 0.8)),
           box(xf, (0.9, 0.3, 0.9), '#2A2E38', center=(0, hgt - 0.15, 1.75))]
    lamp = box(xf, (0.7, 0.25, 0.7), mix('#555555', '#FFF1B8', lit * flicker), center=(0, hgt - 0.4, 1.75),
               emissive=('bottom', 'front', 'back', 'left', 'right') if lit * flicker > 0.3 else ())
    lamp.cast = False
    out.append(lamp)
    return out

def lamp_pos(x, z, yaw=0.0, hgt=7.6):
    return (T(x, 0, z) * Rot(ry(yaw))).ap([(0, hgt - 0.6, 1.75)])[0]

def bike_rack(x, z, n=5, yaw=0.0):
    xf = T(x, 0, z) * Rot(ry(yaw))
    out = [box(xf, (n * 1.4 + 0.4, 0.2, 0.25), '#9AA3AD', center=(0, 1.4, 0))]
    for k in range(n + 1):
        out.append(box(xf, (0.18, 1.4, 0.2), '#9AA3AD', center=(-n * 0.7 + k * 1.4, 0.7, 0)))
    return out

def fence(x0, x1, z, col='#FFFFFF', yaw=0.0):
    out = []
    n = int((x1 - x0) / 1.2)
    for k in range(n + 1):
        out.append(box(T(x0 + k * 1.2, 0, z), (0.3, 1.5, 0.3), col, center=(0, 0.75, 0)))
    out.append(box(T((x0 + x1) / 2, 0, z), (x1 - x0, 0.2, 0.18), col, center=(0, 1.1, 0)))
    return out

def mailbox(x, z, yaw=0.0):
    xf = T(x, 0, z) * Rot(ry(yaw))
    return [box(xf, (0.25, 2.0, 0.25), '#6B4B33', center=(0, 1.0, 0)),
            box(xf, (0.8, 0.7, 1.2), '#3A6EA5', center=(0, 2.3, 0)),
            box(xf, (0.08, 0.5, 0.15), '#E63946', center=(0.45, 2.55, -0.3))]

def cloud(x, y, z, s=1.0):
    xf = T(x, y, z) * S(s)
    out = [box(xf, (6, 1.6, 3), '#FFFFFF', center=(0, 0, 0)), box(xf, (3.6, 1.4, 2.6), '#FFFFFF', center=(-0.6, 1.2, 0)),
           box(xf, (2.4, 1.0, 2.2), '#FFFFFF', center=(1.6, 0.9, 0.2))]
    for b in out:
        b.cast = False
    return out

# ---------------------------------------------------------------- ground
class Ground:
    """tiled ground; zone_fn(x, z) -> colour. Also flat decals (road lines) as world polygons at y=0.01."""
    def __init__(self, x0, x1, z0, z1, zone_fn, tile=4.0, y=0.0):
        self.x0, self.x1, self.z0, self.z1, self.tile, self.zone, self.y = x0, x1, z0, z1, tile, zone_fn, y
        self.decals = []           # (poly Nx3, colour, alpha)
        self.holes = []            # (x0, x1, z0, z1) areas not drawn (covered by a raised floor)

def street_zone(x, z):
    if -4.0 <= z < 4.0:
        return '#8A909A' if (int(math.floor(x / 4)) + int(math.floor(z / 4))) % 2 else '#858B95'
    if 4.0 <= z < 7.0 or -7.0 <= z < -4.0:
        return '#D9D6CE' if (int(math.floor(x / 4))) % 2 else '#D1CEC6'
    k = (int(math.floor(x / 4)) + int(math.floor(z / 4))) % 2
    return '#5DBB5A' if k else '#55B252'

def yard_zone(x, z):
    k = (int(math.floor(x / 4)) + int(math.floor(z / 4))) % 2
    if z > 9:
        return '#5DBB5A' if k else '#55B252'
    return '#D8D3C8' if k else '#D0CBBF'

def plank_zone(x, z):
    return '#C08D5E' if int(math.floor(x / 1.0)) % 2 else '#B8855A'

def tile_zone(x, z):
    return '#E4E4E4' if (int(math.floor(x)) + int(math.floor(z))) % 2 else '#D2D2D2'

def road_lines(g, x0, x1):
    for k in range(int(x0), int(x1), 6):
        g.decals.append((np.array([(k, 0.012, -0.18), (k + 3, 0.012, -0.18), (k + 3, 0.012, 0.18), (k, 0.012, 0.18)]),
                         '#F2D15C', 1.0))
    for zz in (4.0, -4.0):
        g.decals.append((np.array([(x0, 0.02, zz - 0.15), (x1, 0.02, zz - 0.15), (x1, 0.02, zz + 0.15),
                                   (x0, 0.02, zz + 0.15)]), '#BDB9B0', 1.0))

# ---------------------------------------------------------------- world
class World:
    def __init__(self, light=DAY, sky='day'):
        self.L = Light(**light) if isinstance(light, dict) else light
        self.items = []
        self.grounds = []
        self.ghosts = []            # extra shadow casters (list of Solids lists), with plane y
        self.shadow_extra = []      # extra flat shadow polys (world, on ground)
        self.ground_sprites = []    # flat things drawn on the ground after shadows (collars, z letters...)
        self.sky = sky
        self.mirror = None
        self.light_pools = []       # (center, radius, colour, alpha) additive pools on the ground
        self.cast_plane = 0.0       # plane the items' shadows fall on

    def add(self, *objs):
        for o in objs:
            if isinstance(o, (list, tuple)):
                self.add(*o)
            else:
                self.items.append(o)
        return self

    def ghost(self, solids, plane_y=0.0, eyes=None, alpha=1.0):
        """shadow-only body. eyes = head world point to draw two faint eyes on its shadow"""
        self.ghosts.append((solids, plane_y, eyes, alpha))

    def leash(self, a, b, sag=0.6, col='#4A2A18', width=0.1, ring=True, ring_plane=True):
        a, b = np.asarray(a, float), np.asarray(b, float)
        pts = []
        for k in range(17):
            u = k / 16
            p = a * (1 - u) + b * u
            p = p.copy(); p[1] -= sag * 4 * u * (1 - u)
            p[1] = max(p[1], b[1] + 0.02 if u > 0.5 else p[1])
            pts.append(p)
        self.items.append(Stroke(pts, col, width, end_ring=b if ring else None))

# ---------------------------------------------------------------- drawing
def _hull2(P):
    """convex hull of 2D points (monotone chain)"""
    pts = sorted(map(tuple, P))
    if len(pts) <= 2:
        return pts
    def cr(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]

def _fill_world_poly(ctx, cam, P):
    C = cam.to_cam(P)
    C = clip_near(C, cam.near)
    if C is None:
        return False
    Q = cam.scr(C)
    ctx.move_to(*Q[0])
    for q in Q[1:]:
        ctx.line_to(*q)
    ctx.close_path()
    return True

def _sky(ctx, w, cam, t):
    kind = w.sky
    if kind == 'day':
        g = cairo.LinearGradient(0, 0, 0, H)
        g.add_color_stop_rgb(0, 0.32, 0.62, 0.95); g.add_color_stop_rgb(0.55, 0.62, 0.84, 1.0); g.add_color_stop_rgb(1, 0.85, 0.93, 1.0)
    elif kind == 'noon':
        g = cairo.LinearGradient(0, 0, 0, H)
        g.add_color_stop_rgb(0, 0.38, 0.7, 1.0); g.add_color_stop_rgb(1, 0.92, 0.97, 1.0)
    elif kind == 'morning':
        g = cairo.LinearGradient(0, 0, 0, H)
        g.add_color_stop_rgb(0, 0.45, 0.6, 0.9); g.add_color_stop_rgb(0.6, 0.98, 0.78, 0.62); g.add_color_stop_rgb(1, 1.0, 0.9, 0.75)
    elif kind == 'night':
        g = cairo.LinearGradient(0, 0, 0, H)
        g.add_color_stop_rgb(0, 0.02, 0.03, 0.08); g.add_color_stop_rgb(0.6, 0.06, 0.08, 0.17); g.add_color_stop_rgb(1, 0.09, 0.12, 0.22)
    else:                       # interior: flat dark
        g = cairo.SolidPattern(0.05, 0.05, 0.07)
    ctx.set_source(g); ctx.paint()
    if kind == 'night':
        rng = np.random.default_rng(5)
        for k in range(140):
            d = _n((rng.uniform(-1, 1), rng.uniform(0.05, 1.0), rng.uniform(-1, 1)))
            C = cam.to_cam(cam.pos + d * 500)
            if C[2] > 1:
                x, y = cam.scr(C)
                tw = 0.5 + 0.5 * math.sin(t * 2 + k)
                ctx.set_source_rgba(1, 1, 1, 0.3 + 0.5 * tw * rng.uniform(0.3, 1)); ctx.arc(x, y, 1.6 + rng.uniform(0, 1.6), 0, 6.3); ctx.fill()
        C = cam.to_cam(cam.pos + _n((-0.5, 0.55, -1.0)) * 500)
        if C[2] > 1:
            x, y = cam.scr(C)
            glow(ctx, x, y, 180, '#BFD4FF', 0.35)
            ctx.set_source_rgba(0.93, 0.95, 1.0, 1); ctx.arc(x, y, 44, 0, 6.3); ctx.fill()
            ctx.set_source_rgba(0.8, 0.84, 0.92, 1); ctx.arc(x - 12, y - 8, 9, 0, 6.3); ctx.fill(); ctx.arc(x + 14, y + 12, 6, 0, 6.3); ctx.fill()
    if kind in ('day', 'noon', 'morning') and w.L.kind == 'sun':
        C = cam.to_cam(cam.pos + w.L.dir * 500)
        if C[2] > 1:
            x, y = cam.scr(C)
            glow(ctx, x, y, 420, '#FFF6D0', 0.55)
            ctx.set_source_rgba(1, 0.98, 0.85, 1); ctx.arc(x, y, 70, 0, 6.3); ctx.fill()

def _item_depth(cam, o):
    return float(cam.depth(o.center)) + getattr(o, 'bias', 0.0)

def _draw_solid(ctx, cam, L, o, flip=False):
    V = o.v
    C = cam.to_cam(V)
    if np.all(C[:, 2] < cam.near):
        return
    S2 = cam.scr(C)
    allfront = np.all(C[:, 2] >= cam.near)
    for idx, col, decal, emis in o.faces:
        P = V[list(idx)]
        n = np.cross(P[-1] - P[0], P[1] - P[0]) if len(idx) == 4 else np.cross(P[2] - P[0], P[1] - P[0])
        nn = np.linalg.norm(n)
        if nn < 1e-9:
            continue
        n = n / nn
        c = P.mean(0)
        vis = float(np.dot(n, cam.pos - c))
        if (vis <= 0) != flip:
            continue
        if flip:
            n = -n
        if emis:
            rgbc = rgb(col)
        else:
            rgbc = L.shade(col, n, c)
        rgbc = L.fogged(rgbc, float(cam.depth(c)))
        if o.dark > 0:
            rgbc = mix(rgbc, '#06070D', o.dark)
        if allfront:
            Q = S2[list(idx)]
            ctx.move_to(*Q[0])
            for q in Q[1:]:
                ctx.line_to(*q)
            ctx.close_path()
        else:
            if not _fill_world_poly(ctx, cam, P):
                continue
        ctx.set_source_rgba(rgbc[0], rgbc[1], rgbc[2], o.alpha)
        if o.bevel and not emis:
            ctx.fill_preserve()
            ctx.set_source_rgba(0, 0, 0, 0.18 * o.alpha); ctx.set_line_width(1.2); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke()
        else:
            ctx.fill()
        if decal is not None and allfront and len(idx) == 4:
            Q = S2[list(idx)]
            if flip:
                Q = Q[[1, 0, 3, 2]]
            k = float(np.linalg.norm(Q[1] - Q[0]))
            if k > 4:
                ctx.save()
                ctx.push_group()
                decal(ctx, face_map(Q), k, o.dark)
                pat = ctx.pop_group()
                ctx.set_source(pat)
                da = 1.0 - 0.0 * o.dark
                ctx.paint_with_alpha(o.alpha * da)
                if o.dark > 0.05 and not getattr(decal, 'glow', False):     # darken the decal too, except glowing eyes
                    ctx.set_source_rgba(0.02, 0.03, 0.05, o.dark * 0.92 * o.alpha)
                    ctx.mask(pat)
                ctx.restore()
                if getattr(o, 'glow_decal', None):
                    o.glow_decal(ctx, face_map(Q), k)

def _draw_stroke(ctx, cam, L, o):
    C = cam.to_cam(o.pts)
    ok = C[:, 2] > cam.near
    if ok.sum() < 2:
        return
    Q = cam.scr(C[ok]); z = C[ok][:, 2]
    wpx = max(2.0, cam.focal * o.width / float(np.median(z)))
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    c = rgb(o.col)
    c = L.fogged(L.shade(c, np.array([0, 1.0, 0]), o.center), float(np.median(z)))
    if o.dark:
        c = mix(c, '#06070D', o.dark)
    ctx.move_to(*Q[0])
    for q in Q[1:]:
        ctx.line_to(*q)
    ctx.set_source_rgba(0, 0, 0, 0.35 * o.alpha); ctx.set_line_width(wpx + 3); ctx.stroke_preserve()
    ctx.set_source_rgba(c[0], c[1], c[2], o.alpha); ctx.set_line_width(wpx); ctx.stroke()

def _draw_ring(ctx, cam, p, r=0.33, col='#C8323A', plane=True):
    pts = np.array([(p[0] + r * math.cos(a), p[1] + 0.02, p[2] + r * 0.8 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 20)])
    C = cam.to_cam(pts)
    if np.any(C[:, 2] < cam.near):
        return
    Q = cam.scr(C)
    ctx.move_to(*Q[0])
    for q in Q[1:]:
        ctx.line_to(*q)
    ctx.close_path()
    wpx = max(2.0, cam.focal * 0.14 / float(C[:, 2].mean()))
    ctx.set_source_rgba(*rgb(col)); ctx.set_line_width(wpx); ctx.stroke()

def draw_shadows(ctx, cam, w, casters=None, ghosts=True, near_split=None, layer='all'):
    """all shadow polygons in one group so overlaps don't double-darken"""
    L = w.L
    polys = []
    def add_from(solids, plane_y):
        for o in solids:
            if not getattr(o, 'cast', True) or isinstance(o, (Stroke, Sprite)):
                continue
            if not isinstance(o, Solid):
                continue
            if np.all(o.v[:, 1] <= plane_y + 0.01):
                continue
            if L.kind == 'point' and np.max(o.v[:, 1]) > L.pos[1] - 0.3:
                continue
            V = o.v.copy(); V[:, 1] = np.maximum(V[:, 1], plane_y)
            Q = L.project(V, plane_y)
            hull = _hull2(Q[:, [0, 2]])
            if len(hull) >= 3:
                polys.append(np.array([(a, plane_y + 0.015, b) for a, b in hull]))
    add_from(w.items if casters is None else casters, w.cast_plane)
    if ghosts:
        for solids, py, eyes, a in w.ghosts:
            add_from(solids, py)
        polys.extend(w.shadow_extra)
    if not polys:
        return
    sel = []
    for P in polys:
        d = float(cam.depth(P.mean(0)))
        if near_split is None or (layer == 'near' and d <= near_split) or (layer == 'far' and d > near_split):
            sel.append(P)
    if not sel:
        return
    ctx.push_group()
    for P in sel:
        if _fill_world_poly(ctx, cam, P):
            ctx.set_source_rgba(*rgb(L.shadow)); ctx.fill()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(L.shadow_a)
    # shadow eyes (living shadows)
    for solids, py, eyes, a in (w.ghosts if ghosts else []):
        if eyes is None:
            continue
        hp, ea = eyes
        q = L.project(np.array([hp]), py)[0]
        d = float(cam.depth(q))
        if near_split is not None and ((layer == 'near') != (d <= near_split)):
            continue
        C = cam.to_cam(np.array([q]))
        if C[0, 2] < cam.near:
            continue
        x, y = cam.scr(C)[0]
        s = cam.focal / C[0, 2]
        for sgn in (-1, 1):
            ctx.save(); ctx.translate(x + sgn * 0.26 * s, y); ctx.scale(1, 0.55)
            glow(ctx, 0, 0, 0.5 * s, '#FFFFFF', 0.25 * ea)
            ctx.set_source_rgba(1, 1, 1, 0.9 * ea); ctx.arc(0, 0, 0.13 * s, 0, 6.3); ctx.fill()
            ctx.restore()

def draw_ground(ctx, cam, w, near_split=None, layer='all'):
    L = w.L
    for g in w.grounds:
        xs = np.arange(g.x0, g.x1, g.tile); zs = np.arange(g.z0, g.z1, g.tile)
        tiles = []
        for x in xs:
            for z in zs:
                cxh, czh = x + g.tile / 2, z + g.tile / 2
                if any(a <= cxh <= b and c <= czh <= d_ for a, b, c, d_ in g.holes):
                    continue
                P = np.array([(x, g.y, z), (x + g.tile, g.y, z), (x + g.tile, g.y, z + g.tile), (x, g.y, z + g.tile)])
                d = float(cam.depth(P.mean(0)))
                if d < -g.tile * 1.5:
                    continue
                if near_split is not None and ((layer == 'near') != (d <= near_split)):
                    continue
                tiles.append((d, P, x, z))
        tiles.sort(key=lambda a: -a[0])
        up = np.array([0, 1.0, 0])
        for d, P, x, z in tiles:
            if not _fill_world_poly(ctx, cam, P):
                continue
            c = L.fogged(L.shade(g.zone(x + g.tile / 2, z + g.tile / 2), up, P.mean(0)), d)
            ctx.set_source_rgba(*c); ctx.fill_preserve()
            ctx.set_source_rgba(0, 0, 0, 0.05); ctx.set_line_width(1); ctx.stroke()
        for P, col, a in g.decals:
            d = float(cam.depth(P.mean(0)))
            if near_split is not None and ((layer == 'near') != (d <= near_split)):
                continue
            if _fill_world_poly(ctx, cam, P):
                c = L.fogged(L.shade(col, up, P.mean(0)), d)
                ctx.set_source_rgba(c[0], c[1], c[2], a); ctx.fill()

def draw_pools(ctx, cam, w):
    for c, r, col, a in w.light_pools:
        pts = np.array([(c[0] + r * math.cos(t_), 0.03, c[2] + r * math.sin(t_)) for t_ in np.linspace(0, 2 * math.pi, 40)])
        C = cam.to_cam(pts)
        if np.any(C[:, 2] < cam.near):
            continue
        Q = cam.scr(C); cx, cy = cam.scr(cam.to_cam(np.array([c])))[0]
        rx_ = (Q[:, 0].max() - Q[:, 0].min()) / 2; ry_ = (Q[:, 1].max() - Q[:, 1].min()) / 2
        if rx_ < 1 or ry_ < 1:
            continue
        ctx.save(); ctx.translate(cx, cy); ctx.scale(1, ry_ / rx_)
        g = cairo.RadialGradient(0, 0, 0, 0, 0, rx_)
        cc = rgb(col)
        g.add_color_stop_rgba(0, cc[0], cc[1], cc[2], a); g.add_color_stop_rgba(1, cc[0], cc[1], cc[2], 0)
        ctx.set_operator(cairo.OPERATOR_ADD); ctx.set_source(g); ctx.arc(0, 0, rx_, 0, 6.3); ctx.fill()
        ctx.restore()

def draw_items(ctx, cam, w, items, flip=False):
    L = w.L
    order = sorted(items, key=lambda o: -_item_depth(cam, o))
    for o in order:
        if isinstance(o, Solid):
            _draw_solid(ctx, cam, L, o, flip)
        elif isinstance(o, Stroke):
            _draw_stroke(ctx, cam, L, o)
            if o.end_ring is not None:
                _draw_ring(ctx, cam, o.end_ring)
        elif isinstance(o, Sprite):
            C = cam.to_cam(np.array([o.p]))
            if C[0, 2] > cam.near:
                x, y = cam.scr(C)[0]
                o.fn(ctx, x, y, cam.focal / C[0, 2])

# ---------------------------------------------------------------- compositor (cinematic 2.5D)
class BlockComp:
    """far layer blurred, near ground sharp, near objects on a character layer with rim light + side shade."""
    def __init__(self):
        self.bg_s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        self.ch_s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        self.smalls = {}
        self.dust = np.random.default_rng(11).uniform(0, 1, (70, 4))

    def blur_paint(self, ctx, surf, f):
        if f <= 1:
            ctx.set_source_surface(surf, 0, 0); ctx.paint(); return
        sm = self.smalls.get(f)
        if sm is None:
            sm = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // f, H // f); self.smalls[f] = sm
        sc = cairo.Context(sm)
        sc.set_operator(cairo.OPERATOR_SOURCE); sc.scale(1 / f, 1 / f); sc.set_source_surface(surf, 0, 0); sc.paint()
        ctx.save(); ctx.scale(f, f); ctx.set_source_surface(sm, 0, 0)
        ctx.get_source().set_filter(cairo.FILTER_BILINEAR); ctx.paint(); ctx.restore()

def render_world(ctx, w, cam, comp, t=0.0, split=22.0, blur=2, rim=('#FFE7B0', 0.55, -5, -4), dust=0.35,
                 vig=0.55, haze=True, after_ground=None, mirror_fn=None, after_items=None):
    """split = camera depth separating the blurred far layer from the sharp near layer"""
    split = max(split, float(np.linalg.norm(cam.target - cam.pos)) + 7.0)
    b = cairo.Context(comp.bg_s)
    b.save(); b.set_operator(cairo.OPERATOR_SOURCE); b.set_source_rgba(0, 0, 0, 1); b.paint(); b.restore()
    _sky(b, w, cam, t)
    far = [o for o in w.items if _item_depth(cam, o) > split]
    near = [o for o in w.items if _item_depth(cam, o) <= split]
    draw_ground(b, cam, w)
    draw_pools(b, cam, w)
    draw_shadows(b, cam, w, casters=far, ghosts=False)
    draw_items(b, cam, w, far)
    if haze:                                  # depth haze band near the horizon
        g = cairo.LinearGradient(0, H * 0.25, 0, H * 0.6)
        fc = w.L.fog
        g.add_color_stop_rgba(0, fc[0], fc[1], fc[2], 0.0); g.add_color_stop_rgba(0.5, fc[0], fc[1], fc[2], 0.18)
        g.add_color_stop_rgba(1, fc[0], fc[1], fc[2], 0.0)
        b.set_source(g); b.paint()
    comp.blur_paint(ctx, comp.bg_s, blur)
    draw_shadows(ctx, cam, w, casters=near, ghosts=True)
    if after_ground:
        after_ground(ctx, cam)
    if mirror_fn:
        mirror_fn(ctx, cam)
    c = cairo.Context(comp.ch_s)
    c.save(); c.set_operator(cairo.OPERATOR_CLEAR); c.paint(); c.restore()
    draw_items(c, cam, w, near)
    if rim:
        col, a, dx, dy = rim
        ctx.save(); setc(ctx, col, a); ctx.mask_surface(comp.ch_s, dx, dy); ctx.restore()
    ctx.save(); ctx.set_source_surface(comp.ch_s, 0, 0); ctx.paint(); ctx.restore()
    if after_items:
        after_items(ctx, cam)
    if dust > 0:
        for d in comp.dust:
            x = (d[0] * W + t * 22 * (d[2] - 0.5)) % W
            y = (d[1] * H + t * 14 * (d[3] - 0.3)) % H
            ctx.set_source_rgba(1, 0.97, 0.88, dust * (0.2 + 0.4 * d[2])); ctx.arc(x, y, 2 + 3 * d[3], 0, 6.3); ctx.fill()
    if vig > 0:
        g = cairo.RadialGradient(W / 2, H * 0.45, H * 0.22, W / 2, H * 0.45, H * 0.8)
        g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, vig)
        ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()

# ---------------------------------------------------------------- town layout
def town_street(lit=0.0, x0=-70, x1=70, extra_trees=True, south=False):
    """main street along x: road z in [-4,4], sidewalks, houses north (z<0, facing +z) and south (facing -z)."""
    out = []
    north = [(-46, '#F6A6B2', '#8E3B4A'), (-33, '#9AD1F5', '#2F5D8A'), (-20, '#FFE08A', '#B5652B'),
             (-7, '#B8E0A8', '#3F7A3A'), (6, '#F7B97A', '#7A3E1E'), (19, '#C9B6F2', '#4A3A8A'),
             (32, '#F28C8C', '#7A3B3B'), (45, '#8FE3D1', '#2D7A6A')]
    for i, (x, wall, roof) in enumerate(north):
        out += house(x, -15.5, 9, 7, 6 + (i % 3), wall, roof, 0.0, lit, rows=1 + (i % 2), chimney=i % 2 == 0)
        out += fence(x - 4.6, x - 1.6, -10.0) + fence(x + 1.6, x + 4.6, -10.0)
        if extra_trees and i % 2 == 1:
            out += tree(x + 6.5, -12.0, 0.9)
    south_l = [(-40, '#FFD1A6', '#9A5A2A'), (-26, '#A6E3F2', '#2F6D8A'), (-12, '#F2C6E6', '#8A3A6A'),
             (2, '#D7F2A6', '#5A7A2A'), (16, '#F2E2A6', '#8A6A2A'), (30, '#B6C6F2', '#3A4A8A')]
    if south:
        for i, (x, wall, roof) in enumerate(south_l):
            out += house(x, 15.5, 9, 7, 6 + (i % 2), wall, roof, math.pi, lit, rows=1 + (i % 2), chimney=i % 2 == 1)
    for x in range(x0 + 10, x1 - 10, 22):
        out += streetlight(x, -6.2, lit=lit, yaw=0.0)
    return out

def street_ground(x0=-80, x1=80, z0=-60, z1=40):
    g = Ground(x0, x1, z0, z1, street_zone, 4.0)
    road_lines(g, x0, x1)
    for x in (-46, -33, -20, -7, 6, 19, 32, 45):                # front paths to the houses
        g.decals.append((np.array([(x - 1.1, 0.011, -12.0), (x + 1.1, 0.011, -12.0), (x + 1.1, 0.011, -7.0),
                                   (x - 1.1, 0.011, -7.0)]), '#CFC8B8', 1.0))
    return g

# ---------------------------------------------------------------- captions (trend style)
def chunk_words(text, max_chars=11):
    """split a line into 1-2 word caption chunks"""
    words = text.split()
    out, cur = [], []
    for wd in words:
        if not cur:
            cur = [wd]
        elif len(cur) == 1 and len(cur[0]) + len(wd) + 1 <= max_chars and not cur[0].endswith(('.', '?', '!', ',', ':')) \
                and len(wd) <= 7:
            cur.append(wd); out.append(cur); cur = []
        else:
            out.append(cur); cur = [wd]
    if cur:
        out.append(cur)
    return [' '.join(c) for c in out]

def chunk_times(chunks, start, dur, trim=0.2):
    """time each chunk by its character weight, with pauses after punctuation"""
    wts = []
    for c in chunks:
        wv = len(c.replace('"', '')) + 3
        if c.endswith(('.', '?', '!')) or c.endswith('..."') or c.endswith('...'):
            wv += 7
        elif c.endswith((',', ':')):
            wv += 4
        wts.append(wv)
    tot = sum(wts); spoken = max(0.3, dur - trim)
    out, t = [], start
    for c, wv in zip(chunks, wts):
        d = spoken * wv / tot
        out.append((t, t + d, c)); t += d
    return out

def big_caption(ctx, text, y, t_in, dialogue=False, size=128, font='Poppins ExtraBold'):
    """big centred, thick black outline, pop-in"""
    pop = 1.0 + 0.12 * (1 - ease(clamp(t_in / 0.09)))
    ctx.save()
    ctx.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(size)
    txt = text.upper().replace('"', '')
    e = ctx.text_extents(txt)
    fit = min(1.0, 940 / max(1, e.x_advance))
    ctx.translate(W / 2, y); ctx.scale(fit * pop, fit * pop)
    ctx.move_to(-e.x_advance / 2, e.height / 2 - 4)
    ctx.text_path(txt)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_source_rgba(0, 0, 0, 0.45); ctx.set_line_width(34); ctx.stroke_preserve()
    ctx.set_source_rgba(0, 0, 0, 1); ctx.set_line_width(22); ctx.stroke_preserve()
    if dialogue:
        ctx.set_source_rgba(1.0, 0.84, 0.1, 1)
    else:
        ctx.set_source_rgba(1, 1, 1, 1)
    ctx.fill()
    ctx.restore()
