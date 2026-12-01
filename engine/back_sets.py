"""Sets, cast and props for the Backrooms series (cinematic 2.5D, same engine as Lockdown).

Cast: leo_b (12, big brother, narrator), max (7, little brother, carries Rex the toy dinosaur).
Sets: living_room (+ draw_couch), backrooms_hall (one-point perspective corridor), backrooms_wall, red_door_wall,
split_bg + split_slab (Part 4 cross-section of two corridors), side_room, vending_scene, ceiling_up,
cutaway (Part 5 section: corridor over the flooded office, floor sags/collapses), flooded_office (+ Office projection,
office_phones), desk_phone_close, in_water / draw_flashlight / drips_on (soaked looks: leo_w, max_w),
Part 6 props: draw_camcorder, camcorder_front, draw_cassette, draw_bag, vhs_overlay (look tape_boy),
(frontal wall: optional hole back home, crayon drawing), walkie_close.
"""
import math, random, cairo
from engine import *
from engine import _darken, _arm_points

LOOKS['leo_b'] = dict(skin='#E2AE86', hair='#4A2F1C', hairstyle='messy', jacket='#2F5D7C', jacket_dark='#244A63',
                      pants='#2B2F3A', shoes='#E6E6E6', pack=None, hood=True)
LOOKS['max'] = dict(skin='#EDBF9B', hair='#8A5530', hairstyle='short', jacket='#C8423A', jacket_dark='#A23530',
                    pants='#3A4A6A', shoes='#F0F0F0', pack=None, hood=False)
SIL = dict(skin='#15120B', hair='#15120B', hairstyle='messy', jacket='#15120B', jacket_dark='#15120B',
           pants='#15120B', shoes='#15120B', pack=None, hood=False, silhouette=True)
LOOKS['leo_sil'] = dict(SIL)
LOOKS['max_sil'] = dict(SIL, hairstyle='short')

YELLOW = '#D9C468'

def text_at(ctx, text, x, y, size, col, font='Poppins', bold=True, a=1.0, center=True):
    ctx.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
    ext = ctx.text_extents(text)
    setc(ctx, col, a); ctx.move_to(x - (ext.x_advance / 2 if center else 0), y); ctx.show_text(text)

# ---------------------------------------------------------------- props
def draw_rex(ctx, x, y, s=1.0, rot=0.0, flip=1):
    """Rex: a small green plastic T-rex toy, centred at (x, y)."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s * flip, s)
    body, dark, belly = '#4E9A4A', '#3C7A39', '#9BCB72'
    setc(ctx, body)
    poly(ctx, [(-30, 0), (-95, 18), (-30, 22)]); ctx.fill()                 # tail
    ellipse(ctx, 0, 0, 42, 30); ctx.fill()                                   # body
    rrect(ctx, 18, -52, 30, 50, 12); ctx.fill()                              # neck
    ellipse(ctx, 46, -58, 34, 22); ctx.fill()                                # head
    setc(ctx, belly); ellipse(ctx, 8, 8, 24, 16); ctx.fill()
    setc(ctx, dark)
    rrect(ctx, -18, 18, 16, 34, 6); ctx.fill(); rrect(ctx, 10, 18, 16, 34, 6); ctx.fill()   # legs
    rrect(ctx, 34, -18, 18, 8, 4); ctx.fill()                                # tiny arm
    for k in range(4):                                                       # back spikes
        px = -34 + k * 16; py = -22 - 6 * math.sin(k * 0.8)
        poly(ctx, [(px - 7, py + 6), (px, py - 10), (px + 7, py + 6)]); ctx.fill()
    setc(ctx, '#FFFFFF'); circle(ctx, 54, -64, 6); ctx.fill()
    setc(ctx, '#111111'); circle(ctx, 56, -64, 3); ctx.fill()
    ctx.set_line_width(3); ctx.move_to(50, -48); ctx.line_to(78, -50); ctx.stroke()           # mouth line
    ctx.restore()

def draw_walkie(ctx, x, y, s=1.0, led=0.0, rot=0.0):
    """small toy walkie-talkie held at (x, y) (bottom centre)."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    setc(ctx, '#222222'); rrect(ctx, 6, -118, 8, 40, 4); ctx.fill()          # antenna
    setc(ctx, '#F08A24'); rrect(ctx, -22, -86, 44, 92, 10); ctx.fill()
    setc(ctx, '#2A2A2A')
    for k in range(4):
        rrect(ctx, -14, -74 + k * 9, 28, 4, 2); ctx.fill()
    setc(ctx, '#FF3B30' if led > 0.5 else '#5A1410'); circle(ctx, 12, -40, 4); ctx.fill()
    if led > 0.5:
        glow(ctx, 12, -40, 30, '#FF3B30', 0.6)
    ctx.restore()

# ---------------------------------------------------------------- living room (home, late afternoon)
HOLE = (470, 1070, 150, 135)      # living-room hole centre + radii (behind the couch)

def _hole_path(ctx, cx, cy, rx, ry, seed=4, jag=0.16):
    rng = random.Random(seed)
    pts = []
    n = 44
    ph1, ph2 = rng.uniform(0, 6), rng.uniform(0, 6)
    for i in range(n):
        a = 2 * math.pi * i / n
        r = 1 + 0.09 * math.sin(3 * a + ph1) + 0.06 * math.sin(5 * a + ph2) + rng.uniform(-jag, jag) * (0.6 if i % 2 else 0.2)
        pts.append((cx + math.cos(a) * rx * r, cy + math.sin(a) * ry * r))
    poly(ctx, pts)
    return pts

def living_room(ctx, t, hole=0.0, glow_amt=0.0, couch=True, couch_dx=0.0, inner=None):
    """warm afternoon living room. hole 0..1 = the torn opening behind the couch; inner(ctx, x, y, w, h) draws
    what's inside it (defaults to a tiny backrooms corridor)."""
    vgrad(ctx, 0, 0, W, 1200, '#CBB894', '#B5A07A')                          # wallpaper
    for k in range(0, W, 72):                                                # damask stripes
        setc(ctx, '#A68F68', 0.18); ctx.rectangle(k, 0, 6, 1200); ctx.fill()
        for j in range(60, 1200, 140):
            setc(ctx, '#A68F68', 0.16)
            poly(ctx, [(k + 36, j - 18), (k + 50, j), (k + 36, j + 18), (k + 22, j)]); ctx.fill()
    vgrad(ctx, 0, 1200, W, H - 1200, '#7A5636', '#4A321F')                    # wood floor
    setc(ctx, '#3E2A1A', 0.5)
    for k in range(9):
        y = 1200 + (k ** 1.6) * 22
        ctx.rectangle(0, y, W, 3); ctx.fill()
    setc(ctx, '#EDE4D3'); ctx.rectangle(0, 1180, W, 26); ctx.fill()          # baseboard
    setc(ctx, '#7D3B32'); ellipse(ctx, 560, 1560, 470, 120); ctx.fill()      # rug
    setc(ctx, '#9A4E42'); ellipse(ctx, 560, 1560, 400, 92); ctx.fill()
    # window (left) with late sun + curtains
    setc(ctx, '#EDE4D3'); ctx.rectangle(40, 300, 230, 560); ctx.fill()
    vgrad(ctx, 56, 316, 198, 528, '#FFE7B8', '#F5C98A')
    setc(ctx, '#EDE4D3'); ctx.rectangle(150, 316, 10, 528); ctx.fill(); ctx.rectangle(56, 570, 198, 10); ctx.fill()
    setc(ctx, '#6E7F5A'); ctx.rectangle(16, 280, 60, 640); ctx.fill(); ctx.rectangle(240, 280, 50, 640); ctx.fill()
    g = cairo.LinearGradient(160, 600, 520, 1700)
    g.add_color_stop_rgba(0, 1, 0.88, 0.6, 0.28); g.add_color_stop_rgba(1, 1, 0.88, 0.6, 0.0)
    poly(ctx, [(56, 860), (254, 860), (720, 1750), (240, 1750)]); ctx.set_source(g); ctx.fill()
    # family photo + floor lamp
    setc(ctx, '#5A3E26'); ctx.rectangle(470, 560, 190, 150); ctx.fill()
    vgrad(ctx, 484, 574, 162, 122, '#9DBBD0', '#C9A97C')
    for i, (px, hh, col) in enumerate([(520, 70, '#3F5F8A'), (560, 55, '#C8423A'), (600, 82, '#7A6A5A')]):
        setc(ctx, col); rrect(ctx, px - 13, 696 - hh, 26, hh, 10); ctx.fill()
        setc(ctx, '#E2AE86'); circle(ctx, px, 696 - hh - 12, 11); ctx.fill()
    setc(ctx, '#2E2A26'); ctx.rectangle(938, 640, 10, 560); ctx.fill(); ellipse(ctx, 943, 1196, 60, 12); ctx.fill()
    setc(ctx, '#F2DDB0'); poly(ctx, [(880, 640), (1006, 640), (980, 540), (906, 540)]); ctx.fill()
    glow(ctx, 943, 620, 260, '#FFD58A', 0.35)
    # the hole
    cx, cy, rx, ry = HOLE
    if hole > 0:
        rx *= hole; ry *= hole
        ctx.save(); _hole_path(ctx, cx, cy, rx, ry); ctx.clip()
        if inner:
            inner(ctx, cx - rx, cy - ry, rx * 2, ry * 2)
        else:
            ctx.save(); ctx.translate(cx - rx * 1.6, cy - ry * 2.6); ctx.scale(rx * 3.2 / W, rx * 3.2 / W)
            backrooms_hall(ctx, t, haze=0.3); ctx.restore()
        ctx.restore()
        # torn edge: drywall rim + curling paper flaps
        ctx.save(); ctx.set_line_width(12); setc(ctx, '#EFE9DC'); _hole_path(ctx, cx, cy, rx, ry); ctx.stroke(); ctx.restore()
        rng = random.Random(9)
        for k in range(9):
            a = 2 * math.pi * k / 9 + 0.3
            ex, ey = cx + math.cos(a) * rx, cy + math.sin(a) * ry
            ox, oy = math.cos(a) * 30 * hole, math.sin(a) * 30 * hole
            px_, py_ = -math.sin(a) * 22 * hole, math.cos(a) * 22 * hole
            setc(ctx, '#DCCBA6')
            poly(ctx, [(ex - px_, ey - py_), (ex + ox * rng.uniform(0.6, 1.2), ey + oy * rng.uniform(0.6, 1.2)), (ex + px_, ey + py_)]); ctx.fill()
    if glow_amt > 0:
        glow(ctx, cx, cy, 650, '#FFE27A', 0.32 * glow_amt)
        g = cairo.RadialGradient(cx, 1300, 20, cx, 1300, 650)
        g.add_color_stop_rgba(0, 1, 0.9, 0.45, 0.45 * glow_amt); g.add_color_stop_rgba(1, 1, 0.9, 0.45, 0)
        ctx.rectangle(0, 1180, W, H - 1180); ctx.set_source(g); ctx.fill()
    if couch:
        draw_couch(ctx, couch_dx)

def draw_couch(ctx, dx=0.0, rot=0.0):
    """the couch against the back wall; dx slides it to the right (pulled away)."""
    ctx.save(); ctx.translate(560 + dx, 1330); ctx.rotate(rot); ctx.translate(-560, -1330)
    setc(ctx, '#000000', 0.25); ellipse(ctx, 560, 1338, 330, 30); ctx.fill()
    base, dark, light = '#56698A', '#43546F', '#6A7FA3'
    setc(ctx, dark); rrect(ctx, 260, 930, 600, 260, 40); ctx.fill()           # back
    setc(ctx, base)
    for k in range(3):
        rrect(ctx, 290 + k * 182, 950, 176, 200, 34); ctx.fill()              # back cushions
    setc(ctx, light)
    for k in range(3):
        rrect(ctx, 290 + k * 182, 1140, 176, 70, 24); ctx.fill()              # seat cushions
    setc(ctx, dark); rrect(ctx, 270, 1200, 580, 110, 20); ctx.fill()          # front base
    setc(ctx, base); rrect(ctx, 220, 1020, 90, 290, 36); ctx.fill(); rrect(ctx, 810, 1020, 90, 290, 36); ctx.fill()   # arms
    setc(ctx, '#2A2622'); ctx.rectangle(270, 1306, 22, 26); ctx.fill(); ctx.rectangle(828, 1306, 22, 26); ctx.fill()
    setc(ctx, '#D9A441'); rrect(ctx, 330, 990, 120, 110, 30); ctx.fill()     # throw pillow
    ctx.restore()

# ---------------------------------------------------------------- the backrooms corridor (one-point perspective)
XL, XR, YF, YC, ZN, ZF = -1.25, 1.25, -1.0, 1.05, 0.42, 11.0
LIGHTS_Z = [1.5, 3.3, 5.1, 6.9, 8.7, 10.3]
DOORS = [(-1, 2.4, 3.3), (1, 4.2, 5.1), (-1, 6.2, 6.9), (1, 8.0, 8.6)]
STAINS = [(-0.5, 1.2, 0.35), (0.6, 2.6, 0.5), (-0.2, 4.4, 0.4), (0.4, 7.0, 0.3)]

class Hall:
    def __init__(self, cx=540, cy=820, f=560):
        self.cx, self.cy, self.f = cx, cy, f
    def P(self, X, Y, Z):
        return (self.cx + self.f * X / Z, self.cy - self.f * Y / Z)
    def quad(self, ctx, pts3):
        poly(ctx, [self.P(*p) for p in pts3])
    def feet(self, X, Z):
        return self.P(X, YF, Z)
    def scale(self, Z, h=1.27):
        return h * self.f / 560 / Z

def light_level(t, flicker, i=0):
    """1 = on, 0 = off for light i under a flicker amount 0..1"""
    if flicker <= 0:
        return 1.0
    v = math.sin(t * 37 + i * 1.7) + math.sin(t * 53.1 + i * 2.3) + math.sin(t * 11.3 + i)
    return 1.0 if v > 1.6 * flicker - 0.3 else 0.15

def backrooms_hall(ctx, t, flicker=0.0, end_light=0.0, hall=None, dark=0.0, haze=1.0, out_z=None, lifted=None):
    """out_z: lights farther than this depth are dead and the corridor beyond it is swallowed by darkness
    (used for 'the lights go out one by one, coming closer').
    lifted: [(X centre, Z start, amount 0..1), ...] ceiling tiles pushed up from above (the Crawlers)."""
    h = hall or Hall()
    lv = light_level(t, flicker)
    # back opening (the corridor goes on into gloom)
    vgrad(ctx, 0, 0, W, H, '#6E6230', '#5C5126')
    # floor (damp carpet)
    g = cairo.LinearGradient(0, h.P(0, YF, ZF)[1], 0, H)
    g.add_color_stop_rgba(0, *hexc('#B9A253')); g.add_color_stop_rgba(1, *hexc('#8E7838'))
    h.quad(ctx, [(XL, YF, ZN), (XR, YF, ZN), (XR, YF, ZF), (XL, YF, ZF)]); ctx.set_source(g); ctx.fill()
    for (sx, sz, sr) in STAINS:
        p = h.P(sx, YF, sz); rr = h.f * sr / sz
        setc(ctx, '#6F5D28', 0.35); ellipse(ctx, p[0], p[1], rr, rr * 0.28); ctx.fill()
        setc(ctx, '#FFF6C8', 0.12); ellipse(ctx, p[0] - rr * 0.2, p[1] - rr * 0.05, rr * 0.4, rr * 0.07); ctx.fill()
    # ceiling
    g = cairo.LinearGradient(0, 0, 0, h.P(0, YC, ZF)[1])
    g.add_color_stop_rgba(0, *hexc('#CFC48E')); g.add_color_stop_rgba(1, *hexc('#E4DAA6'))
    h.quad(ctx, [(XL, YC, ZN), (XR, YC, ZN), (XR, YC, ZF), (XL, YC, ZF)]); ctx.set_source(g); ctx.fill()
    ctx.set_line_width(2); setc(ctx, '#A99D63', 0.6)
    for k in range(6):
        X = XL + k * 0.5
        a, b = h.P(X, YC, ZN), h.P(X, YC, ZF); ctx.move_to(*a); ctx.line_to(*b); ctx.stroke()
    z = ZN
    while z < ZF:
        a, b = h.P(XL, YC, z), h.P(XR, YC, z); ctx.move_to(*a); ctx.line_to(*b); ctx.stroke()
        z += 0.6
    # side walls
    for side in (-1, 1):
        X = XL if side < 0 else XR
        near, far = h.P(X, 0, ZN)[0], h.P(X, 0, ZF)[0]
        g = cairo.LinearGradient(near, 0, far, 0)
        g.add_color_stop_rgba(0, *hexc('#BBA64C')); g.add_color_stop_rgba(1, *hexc('#E0CD72'))
        h.quad(ctx, [(X, YF, ZN), (X, YC, ZN), (X, YC, ZF), (X, YF, ZF)]); ctx.set_source(g); ctx.fill()
        setc(ctx, '#8F7B30', 0.22); ctx.set_line_width(2)
        z = ZN
        while z < ZF:                                                       # wallpaper stripes
            a, b = h.P(X, YF, z), h.P(X, YC, z); ctx.move_to(*a); ctx.line_to(*b); ctx.stroke()
            z += 0.22
        setc(ctx, '#9C8638')                                                # baseboard
        h.quad(ctx, [(X, YF, ZN), (X, YF + 0.08, ZN), (X, YF + 0.08, ZF), (X, YF, ZF)]); ctx.fill()
    # doorways into other yellow rooms
    for (side, z0, z1) in DOORS:
        X = XL if side < 0 else XR
        setc(ctx, '#C9B556'); h.quad(ctx, [(X, YF, z0), (X, 0.55, z0), (X, 0.55, z1), (X, YF, z1)]); ctx.fill()
        setc(ctx, '#A38F3C'); h.quad(ctx, [(X, YF, z0), (X, 0.55, z0), (X, 0.55, z0 + 0.12), (X, YF, z0 + 0.12)]); ctx.fill()
        setc(ctx, '#E9DA8C', 0.5); h.quad(ctx, [(X, 0.3, z0 + 0.3), (X, 0.5, z0 + 0.3), (X, 0.5, z1 - 0.1), (X, 0.3, z1 - 0.1)]); ctx.fill()
    # far opening
    a, b = h.P(XL, YC, ZF), h.P(XR, YF, ZF)
    if end_light > 0:
        setc(ctx, '#FFFFFF', end_light); ctx.rectangle(a[0], a[1], b[0] - a[0], b[1] - a[1]); ctx.fill()
    # fluorescent panels
    for (lx, lz, amt) in (lifted or ()):                                     # ceiling tiles pushed up from above
        if amt <= 0:
            continue
        x0, x1, z0, z1 = lx - 0.25, lx + 0.25, lz, lz + 0.6
        setc(ctx, '#0A0805', 0.92)
        h.quad(ctx, [(x0, YC, z0), (x1, YC, z0), (x1, YC, z0 + 0.6 * min(1, amt)), (x0, YC, z0 + 0.6 * min(1, amt))]); ctx.fill()
        setc(ctx, '#E9E0B0')                                                # the tile itself, tipped up
        h.quad(ctx, [(x0, YC + 0.05 * amt, z0 + 0.06), (x1, YC + 0.05 * amt, z0 + 0.06), (x1, YC, z1), (x0, YC, z1)]); ctx.fill()
        setc(ctx, '#0A0805', 0.5); ctx.set_line_width(2)
        h.quad(ctx, [(x0, YC + 0.05 * amt, z0 + 0.06), (x1, YC + 0.05 * amt, z0 + 0.06), (x1, YC, z1), (x0, YC, z1)]); ctx.stroke()
    if out_z is not None and out_z < ZF:
        for k in range(6):                                                  # feathered edge of the darkness
            z = max(out_z - 0.9 + k * 0.18, ZN + 0.01)
            a, b = h.P(XL, YC, z), h.P(XR, YF, z)
            setc(ctx, '#080603', 0.16 if k < 5 else 0.0)
            ctx.rectangle(a[0], a[1], b[0] - a[0], b[1] - a[1]); ctx.fill()
        a, b = h.P(XL, YC, max(out_z, ZN + 0.01)), h.P(XR, YF, max(out_z, ZN + 0.01))
        setc(ctx, '#080603', 0.9); ctx.rectangle(a[0], a[1], b[0] - a[0], b[1] - a[1]); ctx.fill()
    for i, lz in enumerate(LIGHTS_Z):
        li = light_level(t, flicker, i)
        if out_z is not None and lz + 0.35 > out_z:
            li = 0.0
        p = h.P(0, YC, lz + 0.35)
        setc(ctx, '#FFFDF0' if li > 0.5 else '#8E875E')
        h.quad(ctx, [(-0.3, YC, lz), (0.3, YC, lz), (0.3, YC, lz + 0.7), (-0.3, YC, lz + 0.7)]); ctx.fill()
        if li > 0.5:
            glow(ctx, p[0], p[1] + 30 / lz, 520 / lz ** 0.8, '#FFF6C8', 0.35)
    # haze toward the far end
    g = cairo.RadialGradient(h.cx, h.cy, 10, h.cx, h.cy, 520)
    g.add_color_stop_rgba(0, 1, 0.95, 0.7, 0.35 * haze + 0.5 * end_light); g.add_color_stop_rgba(1, 1, 0.95, 0.7, 0)
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()
    if end_light > 0:
        glow(ctx, h.cx, h.cy, 700, '#FFFFFF', 0.55 * end_light)
    d = max(dark, (1 - lv) * 0.75)
    if d > 0:
        setc(ctx, '#0B0904', d); ctx.rectangle(0, 0, W, H); ctx.fill()
    return h

# ---------------------------------------------------------------- frontal yellow wall
def _crayon_line(ctx, pts, col, w=9, seed=1, a=0.85):
    rng = random.Random(seed)
    for pas in range(3):
        ctx.set_line_width(w * rng.uniform(0.6, 1.0)); setc(ctx, col, a * rng.uniform(0.5, 0.9))
        ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.move_to(pts[0][0] + rng.uniform(-3, 3), pts[0][1] + rng.uniform(-3, 3))
        for p in pts[1:]:
            ctx.line_to(p[0] + rng.uniform(-3, 3), p[1] + rng.uniform(-3, 3))
        ctx.stroke()

def crayon_drawing(ctx, x, y, s=1.0, reveal=1.0):
    """two stick figures holding hands, a tall one (blue) and a small one (red), 'LEO + MAX' under them."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    blue, red, black = '#2E5BD8', '#D8342E', '#1E1E1E'
    # tall figure
    _crayon_line(ctx, [(-90, -160), (-90, -40)], blue, seed=2)
    ctx.set_line_width(8); setc(ctx, blue, 0.8); circle(ctx, -90, -200, 38); ctx.stroke()
    _crayon_line(ctx, [(-90, -40), (-130, 40)], blue, seed=3); _crayon_line(ctx, [(-90, -40), (-50, 40)], blue, seed=4)
    _crayon_line(ctx, [(-90, -130), (-140, -90)], blue, seed=5); _crayon_line(ctx, [(-90, -130), (-10, -80)], blue, seed=6)
    # small figure
    _crayon_line(ctx, [(70, -100), (70, -10)], red, seed=7)
    ctx.set_line_width(8); setc(ctx, red, 0.8); circle(ctx, 70, -132, 30); ctx.stroke()
    _crayon_line(ctx, [(70, -10), (42, 50)], red, seed=8); _crayon_line(ctx, [(70, -10), (98, 50)], red, seed=9)
    _crayon_line(ctx, [(70, -78), (-10, -80)], red, seed=10); _crayon_line(ctx, [(70, -78), (112, -48)], red, seed=11)
    # smiles
    ctx.set_line_width(5); setc(ctx, blue, 0.8); ctx.arc(-90, -196, 18, 0.3, math.pi - 0.3); ctx.stroke(); ctx.new_path()
    setc(ctx, red, 0.8); ctx.arc(70, -128, 14, 0.3, math.pi - 0.3); ctx.stroke(); ctx.new_path()
    # text
    ctx.select_font_face('Patrick Hand'); ctx.set_font_size(120)
    txt = 'LEO + MAX'
    ext = ctx.text_extents(txt)
    rng = random.Random(3)
    for k in range(4):
        setc(ctx, black, 0.35)
        ctx.move_to(-ext.x_advance / 2 + rng.uniform(-3, 3), 190 + rng.uniform(-3, 3)); ctx.show_text(txt)
    ctx.restore()

def backrooms_wall(ctx, t, hole=0.0, drawing=0.0, flicker=0.0, stain=True):
    """flat yellow wall seen straight on: ceiling strip with a fluorescent panel, wallpaper, baseboard, carpet.
    hole 0..1 = an opening back into the living room (closes to nothing); drawing 0..1 = crayon drawing."""
    lv = light_level(t, flicker)
    vgrad(ctx, 0, 0, W, 1380, '#DCC86C', '#CDB75B')
    for k in range(0, W + 90, 90):
        setc(ctx, '#BFA94E', 0.35); ctx.rectangle(k, 0, 30, 1380); ctx.fill()
        for j in range(330, 1380, 120):
            setc(ctx, '#B39D45', 0.25)
            poly(ctx, [(k + 60, j - 14), (k + 72, j), (k + 60, j + 14), (k + 48, j)]); ctx.fill()
    if stain:
        setc(ctx, '#9C843A', 0.18); ellipse(ctx, 210, 520, 120, 190); ctx.fill()
        setc(ctx, '#9C843A', 0.12); ellipse(ctx, 230, 640, 70, 160); ctx.fill()
        setc(ctx, '#9C843A', 0.12); ellipse(ctx, 880, 300, 140, 90); ctx.fill()
    vgrad(ctx, 0, 0, W, 260, '#E6DDAA', '#D8CD95')                          # ceiling strip
    setc(ctx, '#A99D63', 0.7); ctx.set_line_width(3)
    for k in range(0, W, 270):
        ctx.move_to(k, 0); ctx.line_to(k, 260); ctx.stroke()
    ctx.move_to(0, 130); ctx.line_to(W, 130); ctx.stroke()
    setc(ctx, '#FFFDF0' if lv > 0.5 else '#8E875E'); ctx.rectangle(330, 150, 420, 80); ctx.fill()
    if lv > 0.5:
        glow(ctx, 540, 260, 650, '#FFF6C8', 0.3)
    setc(ctx, '#BBA552'); ctx.rectangle(0, 252, W, 12); ctx.fill()
    setc(ctx, '#A48F3E'); ctx.rectangle(0, 1340, W, 40); ctx.fill()          # baseboard
    vgrad(ctx, 0, 1380, W, H - 1380, '#A68E47', '#7E6A30')                    # carpet
    for (sx, sy, rr) in ((260, 1560, 170), (760, 1720, 220), (560, 1460, 110)):
        setc(ctx, '#6F5D28', 0.35); ellipse(ctx, sx, sy, rr, rr * 0.25); ctx.fill()
    if hole > 0:
        cx, cy, rx, ry = 540, 1150, 230 * hole, 230 * hole
        ctx.save(); _hole_path(ctx, cx, cy, rx, ry, seed=6); ctx.clip()
        vgrad(ctx, cx - rx, cy - ry, rx * 2, ry * 2, '#8C6A44', '#4A321F')    # the living room, warm and dim
        setc(ctx, '#56698A'); rrect(ctx, cx - 160, cy - 40, 320, 150, 30); ctx.fill()     # back of the couch
        glow(ctx, cx + 120, cy - 120, 260, '#FFD58A', 0.5)
        ctx.restore()
        ctx.save(); ctx.set_line_width(10 * hole + 2); setc(ctx, '#EFE9DC'); _hole_path(ctx, cx, cy, rx, ry, seed=6); ctx.stroke(); ctx.restore()
        glow(ctx, cx, cy, rx * 1.8, '#FFC36A', 0.25)
    if drawing > 0:
        ctx.save(); ctx.push_group()
        crayon_drawing(ctx, 540, 920, 1.25)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(drawing); ctx.restore()
    if lv < 0.5:
        setc(ctx, '#0B0904', 0.65); ctx.rectangle(0, 0, W, H); ctx.fill()

# ---------------------------------------------------------------- walkie-talkie close-up
def walkie_close(ctx, t, talk=0.0, led=1.0, where='home', static=0.0, shake=0.0):
    ox, oy = shake_offset(t, shake * 8)
    if where == 'home':
        vgrad(ctx, 0, 0, W, H, '#8C7356', '#4A3826')
        for (bx, by, br, col) in ((180, 400, 160, '#FFD58A'), (900, 300, 220, '#FFE7B8'), (760, 1500, 180, '#C8423A')):
            glow(ctx, bx, by, br * 1.6, col, 0.25)
    else:
        vgrad(ctx, 0, 0, W, H, '#D8C468', '#9C8638')
        for (bx, by, br) in ((200, 250, 200), (540, 120, 260), (900, 260, 200)):
            glow(ctx, bx, by, br * 1.6, '#FFFBE0', 0.35)
    ctx.save(); ctx.translate(ox, oy)
    cx, top = 540, 520
    setc(ctx, '#000000', 0.3); rrect(ctx, cx - 210 + 26, top + 30, 420, 980, 70); ctx.fill()
    setc(ctx, '#1E1E1E'); rrect(ctx, cx + 70, top - 330, 46, 360, 20); ctx.fill()       # antenna
    setc(ctx, '#333333'); circle(ctx, cx + 93, top - 330, 26); ctx.fill()
    setc(ctx, '#F08A24'); rrect(ctx, cx - 210, top, 420, 980, 70); ctx.fill()
    setc(ctx, '#FFB05A', 0.5); rrect(ctx, cx - 190, top + 20, 50, 900, 25); ctx.fill()   # highlight
    setc(ctx, '#C96A12'); rrect(ctx, cx + 210, top + 260, 28, 200, 10); ctx.fill()        # side button
    vib = talk * math.sin(t * 95) * 3
    setc(ctx, '#2A2A2A'); rrect(ctx, cx - 150, top + 110, 300, 330, 30); ctx.fill()
    setc(ctx, '#4A4A4A')
    for k in range(8):
        rrect(ctx, cx - 125 + vib, top + 140 + k * 37, 250, 16, 8); ctx.fill()
    on = led > 0.5 and (talk > 0 or (t * 2) % 1 < 0.7)
    if on:
        glow(ctx, cx + 120, top + 520, 110, '#FF3B30', 0.7)
    setc(ctx, '#FF3B30' if on else '#5A1410'); circle(ctx, cx + 120, top + 520, 20); ctx.fill()
    setc(ctx, '#2A2A2A'); rrect(ctx, cx - 110, top + 620, 220, 120, 40); ctx.fill()
    text_at(ctx, 'TALK', cx, top + 698, 52, '#F08A24')
    setc(ctx, '#3DA5E0'); star = [(cx - 110 + 52 * math.cos(a) * (1 if k % 2 == 0 else 0.45), top + 860 + 52 * math.sin(a) * (1 if k % 2 == 0 else 0.45))
                                  for k, a in enumerate([-math.pi / 2 + i * math.pi / 5 for i in range(10)])]
    poly(ctx, star); ctx.fill()                                                         # kid's sticker
    text_at(ctx, 'CH 2', cx + 80, top + 880, 44, '#2A2A2A')
    if talk > 0:
        for r in range(3):
            ph = (t * 1.5 + r / 3) % 1
            ctx.set_line_width(10 * (1 - ph)); setc(ctx, '#FFF2C4', 0.55 * (1 - ph) * talk)
            ctx.arc(cx, top + 275, 230 + ph * 260, -0.7, 0.7); ctx.stroke(); ctx.new_path()
            ctx.arc(cx, top + 275, 230 + ph * 260, math.pi - 0.7, math.pi + 0.7); ctx.stroke(); ctx.new_path()
    # hand (kid's fingers wrapping the bottom)
    setc(ctx, '#E2AE86'); rrect(ctx, cx - 250, top + 900, 500, 400, 140); ctx.fill()
    setc(ctx, '#C9946C')
    for k in range(4):
        rrect(ctx, cx - 230, top + 940 + k * 78, 200, 64, 32); ctx.fill()
    setc(ctx, '#E2AE86'); rrect(ctx, cx + 120, top + 780, 90, 220, 45); ctx.fill()      # thumb on the side
    setc(ctx, '#2F5D7C'); rrect(ctx, cx - 300, top + 1250, 600, 400, 60); ctx.fill()   # hoodie sleeve
    ctx.restore()
    if static > 0:
        rng = random.Random(int(t * 30))
        for _ in range(int(220 * static)):
            setc(ctx, '#FFFFFF' if rng.random() < 0.5 else '#000000', 0.12 * static)
            ctx.rectangle(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(2, 14), 2); ctx.fill()


# ---------------------------------------------------------------- Part 2+: side room, scrolling wall, the Echo
ECHO = '#0A0805'

def draw_echo(ctx, x, fy, s=1.0, facing=1, ph=0.0, hunch=0.9, head_drop=0.6, arm_sway=0.0, col=ECHO, soft=True):
    """The Echo: impossibly tall and thin, always a silhouette. Feet at (x, fy). s=1 -> ~1500 px standing.
    facing 1/-1 = side view (hunch: torso lean forward in rad, head_drop: neck bend, ph: slow walk phase);
    facing 0 = front view, standing still, legs apart, arms hanging past the knees."""
    def limb(p1, p2, w):
        thick_line(ctx, p1, p2, w, col)
    def hand(wr, a, fdir, pw):
        for f in range(4):
            fa = a + (f - 1.5) * 0.12
            tip = (wr[0] + fdir * math.sin(fa) * 110 * s, wr[1] + math.cos(fa) * 110 * s)
            limb(wr, tip, (5 + pw * 0.6) * s)
    def body_front(pw):
        L = 380 * s
        hip = (x, fy - 2 * L + 10 * s)
        for side in (-1, 1):
            knee = (x + side * 44 * s, hip[1] + L)
            foot = (x + side * 70 * s, fy)
            limb((x + side * 16 * s, hip[1]), knee, (20 + pw) * s); limb(knee, foot, (15 + pw) * s)
            limb(foot, (foot[0] + side * 30 * s, foot[1] + 4 * s), (12 + pw) * s)
        T = 520 * s
        sh_y = hip[1] - T
        ctx.save(); setc(ctx, col)
        ctx.move_to(x - 30 * s, hip[1]); ctx.line_to(x + 30 * s, hip[1]); ctx.line_to(x + 70 * s, sh_y); ctx.line_to(x - 70 * s, sh_y)
        ctx.close_path(); ctx.fill(); ctx.restore()
        hy = sh_y - 40 * s + head_drop * 90 * s                                 # head hangs low between the shoulders
        limb((x, sh_y), (x, hy), (18 + pw) * s)
        setc(ctx, col); ellipse(ctx, x + 6 * s, hy - 40 * s, (36 + pw / 2) * s, (70 + pw / 2) * s); ctx.fill()
        for side in (-1, 1):
            a = 0.1 + arm_sway * side + 0.03 * math.sin(ph + side)
            sh = (x + side * 66 * s, sh_y + 10 * s)
            el = (sh[0] + side * math.sin(a) * 330 * s, sh[1] + math.cos(a) * 330 * s)
            wr = (el[0] + side * math.sin(a * 0.5) * 330 * s, el[1] + math.cos(a * 0.5) * 330 * s)
            limb(sh, el, (14 + pw) * s); limb(el, wr, (11 + pw) * s)
            hand(wr, a * 0.5, side, pw)
        return hip, (x, sh_y)
    def body(pw):
        L = 380 * s
        sw = math.sin(ph) * 0.32
        hip = (x, fy - 2 * L * math.cos(abs(sw) * 0.5) + 6 * s)
        for k, a in ((0, sw), (1, -sw)):                                     # legs: long thigh + shin, slight knee
            knee = (hip[0] + facing * math.sin(a) * L, hip[1] + math.cos(a) * L)
            a2 = a - 0.18 * (1 if a < 0 else 0.3)
            foot = (knee[0] + facing * math.sin(a2) * L, knee[1] + math.cos(a2) * L)
            limb(hip, knee, (20 + pw) * s); limb(knee, foot, (15 + pw) * s)
            limb(foot, (foot[0] + facing * 46 * s, foot[1] + 4 * s), (10 + pw) * s)
        T = 500 * s
        sh = (hip[0] + facing * math.sin(hunch) * T, hip[1] - math.cos(hunch) * T)
        ctx.save()                                                              # narrow torso, ribs pinched
        ctx.move_to(hip[0] - 26 * s, hip[1]); ctx.line_to(hip[0] + 26 * s, hip[1])
        ctx.line_to(sh[0] + 40 * s, sh[1]); ctx.line_to(sh[0] - 40 * s, sh[1]); ctx.close_path()
        setc(ctx, col); ctx.fill(); ctx.restore()
        limb(hip, sh, (54 + pw) * s)
        na = hunch + head_drop * 1.4                                            # neck bends forward and down
        nk = (sh[0] + facing * math.sin(na) * 90 * s, sh[1] - math.cos(na) * 90 * s)
        limb(sh, nk, (16 + pw) * s)
        ctx.save(); ctx.translate(*nk); ctx.rotate(facing * na)
        setc(ctx, col); ellipse(ctx, 0, -50 * s, (38 + pw / 2) * s, (72 + pw / 2) * s); ctx.fill()
        ctx.restore()
        for k, off in ((0, 0.08), (1, -0.05)):                                 # arms: hang to the knees, long fingers
            a = off + arm_sway * (1 if k else -1) + 0.15 * math.sin(ph + k * 3.1)
            el = (sh[0] + facing * math.sin(a) * 330 * s, sh[1] + math.cos(a) * 330 * s)
            a2 = a + 0.12
            wr = (el[0] + facing * math.sin(a2) * 330 * s, el[1] + math.cos(a2) * 330 * s)
            limb(sh, el, (14 + pw) * s); limb(el, wr, (11 + pw) * s)
            hand(wr, a2, facing, pw)
        return hip, sh
    fn = body_front if facing == 0 else body
    if soft:
        ctx.push_group(); fn(22); ctx.pop_group_to_source(); ctx.paint_with_alpha(0.22)
    return fn(0)

def echo_fingers(ctx, ex, y0, reach=1.0, side=1, s=1.0, col=ECHO):
    """four long jointed fingers curling round a door-frame edge at x=ex from the far side (side=1: from the right)."""
    for f in range(4):
        y = y0 + f * 38 * s
        ln = (60 + 14 * (f in (1, 2))) * s * reach
        k1 = (ex - side * ln, y + 6 * s * reach)
        k2 = (k1[0] - side * 30 * s * reach, k1[1] + 22 * s * reach)
        thick_line(ctx, (ex + side * 10 * s, y - 4 * s), k1, 12 * s, col)
        thick_line(ctx, k1, k2, 8 * s, col)

DOOR = (380, 470, 360, 930)          # side-room doorway: x, y, w, h (threshold at y=1400)

def side_room(ctx, t, hall_light=1.0, flicker=0.0, behind=None, shadow_x=None, shadow_len=0.0):
    """Inside a dim side room, facing the doorway onto the lit corridor. behind(ctx) draws things in the
    corridor (clipped to the doorway). shadow_x: x of something standing in the doorway -> long shadow on the floor."""
    dx, dy, dw, dh = DOOR
    hl = hall_light * light_level(t, flicker, 2)
    vgrad(ctx, 0, 0, W, 1400, '#3E3719', '#4A4220')                          # room wall, unlit
    for k in range(0, W + 90, 90):
        setc(ctx, '#2E2912', 0.35); ctx.rectangle(k, 0, 30, 1400); ctx.fill()
    vgrad(ctx, 0, 0, W, 210, '#2A2512', '#37311A')                          # dead ceiling panel strip
    setc(ctx, '#1F1B0C', 0.8); ctx.rectangle(330, 120, 420, 70); ctx.fill()
    setc(ctx, '#2B2611'); ctx.rectangle(0, 1370, W, 30); ctx.fill()          # baseboard
    vgrad(ctx, 0, 1400, W, H - 1400, '#3A311A', '#1E190C')                    # carpet
    # the corridor beyond the doorway
    ctx.save(); ctx.rectangle(dx, dy, dw, dh); ctx.clip()
    vgrad(ctx, dx, dy, dw, dh, '#E8D682', '#D2BE62')
    for k in range(dx - 40, dx + dw + 40, 46):
        setc(ctx, '#B39D45', 0.35); ctx.rectangle(k, dy, 12, dh); ctx.fill()
    setc(ctx, '#9C8638'); ctx.rectangle(dx, 1280, dw, 22); ctx.fill()
    vgrad(ctx, dx, 1302, dw, 98, '#B9A253', '#A08A40')
    glow(ctx, dx + dw / 2, dy - 40, 420, '#FFF6C8', 0.5)
    if behind:
        behind(ctx)
    if hl < 1:
        setc(ctx, '#0B0904', (1 - hl) * 0.85); ctx.rectangle(dx, dy, dw, dh); ctx.fill()
    ctx.restore()
    # spill of light onto the room floor + soft lit edges of the wall around the frame
    g = cairo.LinearGradient(0, 1400, 0, H)
    g.add_color_stop_rgba(0, 1, 0.93, 0.6, 0.42 * hl); g.add_color_stop_rgba(1, 1, 0.93, 0.6, 0.0)
    poly(ctx, [(dx, 1400), (dx + dw, 1400), (dx + dw + 330, H), (dx - 330, H)]); ctx.set_source(g); ctx.fill()
    glow(ctx, dx + dw / 2, dy + dh / 2, 700, '#FFE9A0', 0.16 * hl)
    if shadow_x is not None and shadow_len > 0:
        far = shadow_x + (shadow_x - (dx + dw / 2)) * 1.6
        setc(ctx, ECHO, 0.75 * hl)
        poly(ctx, [(shadow_x - 14, 1400), (shadow_x + 14, 1400),
                   (lerp(shadow_x, far, shadow_len) + 60 * shadow_len, lerp(1400, H, shadow_len)),
                   (lerp(shadow_x, far, shadow_len) - 60 * shadow_len, lerp(1400, H, shadow_len))]); ctx.fill()
    setc(ctx, '#6E5F26'); ctx.set_line_width(20); ctx.rectangle(dx - 10, dy - 10, dw + 20, dh + 10); ctx.stroke()  # frame
    setc(ctx, '#B59F48', 0.5 * hl); ctx.set_line_width(4); ctx.rectangle(dx - 1, dy - 1, dw + 2, dh); ctx.stroke()
    return hl

def scroll_wall(ctx, t, off=0.0, end_glow=0.0, flicker=0.0):
    """side-on corridor wall that scrolls by `off` px (camera tracking a running kid). end_glow lights the right side."""
    lv = light_level(t, flicker)
    vgrad(ctx, 0, 0, W, 1380, '#DCC86C', '#CDB75B')
    o = off % 90
    for k in range(-90, W + 90, 90):
        setc(ctx, '#BFA94E', 0.35); ctx.rectangle(k - o, 0, 30, 1380); ctx.fill()
    o2 = off % 600
    for k in range(-600, W + 600, 600):                                       # doorways into other rooms
        setc(ctx, '#8E7A32'); ctx.rectangle(k - o2 + 200, 560, 260, 820); ctx.fill()
        setc(ctx, '#6C5C24'); ctx.rectangle(k - o2 + 200, 560, 260, 40); ctx.fill()
    vgrad(ctx, 0, 0, W, 260, '#E6DDAA', '#D8CD95')
    o3 = off % 540
    for k in range(-540, W + 540, 540):
        setc(ctx, '#FFFDF0' if lv > 0.5 else '#8E875E'); ctx.rectangle(k - o3 + 60, 150, 300, 80); ctx.fill()
        if lv > 0.5:
            glow(ctx, k - o3 + 210, 260, 420, '#FFF6C8', 0.25)
    setc(ctx, '#A48F3E'); ctx.rectangle(0, 1340, W, 40); ctx.fill()
    vgrad(ctx, 0, 1380, W, H - 1380, '#A68E47', '#7E6A30')
    o4 = off % 700
    for k in range(-700, W + 700, 700):
        setc(ctx, '#6F5D28', 0.35); ellipse(ctx, k - o4 + 300, 1600, 200, 45); ctx.fill()
    if end_glow > 0:
        g = cairo.LinearGradient(W * 0.35, 0, W, 0)
        g.add_color_stop_rgba(0, 1, 1, 1, 0); g.add_color_stop_rgba(1, 1, 1, 1, 0.85 * end_glow)
        ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()
    if lv < 0.5:
        setc(ctx, '#0B0904', 0.65); ctx.rectangle(0, 0, W, H); ctx.fill()

def hand_over_mouth(ctx, hx, hy, s, from_side=-1, look='leo_b'):
    """Leo's hand clamped over a front-facing head's mouth (head centre hx, hy, head scale s); sleeve from the side."""
    lk = LOOKS[look]
    skin, dark = lk['skin'], _darken(lk['skin'], 0.78)
    mx, my = hx, hy + 36 * s
    back = (mx + from_side * 52 * s, my + 4 * s)                               # back of the hand, on the sleeve side
    thick_line(ctx, (back[0] + from_side * 420 * s, back[1] + 300 * s), (back[0] + from_side * 30 * s, back[1] + 16 * s), 50 * s, lk['jacket'])
    setc(ctx, lk['jacket_dark']); ellipse(ctx, back[0] + from_side * 40 * s, back[1] + 26 * s, 26 * s, 30 * s); ctx.fill()   # cuff
    setc(ctx, skin); ellipse(ctx, back[0], back[1], 40 * s, 36 * s); ctx.fill()
    for k in range(4):                                                          # four fingers across the mouth
        fy = my - 21 * s + k * 14 * s
        x0, x1 = back[0], mx - from_side * (58 - 6 * abs(k - 1.5)) * s
        lo, hi = min(x0, x1), max(x0, x1)
        setc(ctx, dark); rrect(ctx, lo - 1.5 * s, fy - 7.5 * s, hi - lo + 3 * s, 15 * s, 7.5 * s); ctx.fill()
        setc(ctx, skin); rrect(ctx, lo, fy - 6 * s, hi - lo, 12 * s, 6 * s); ctx.fill()
    setc(ctx, dark); ellipse(ctx, back[0] - from_side * 4 * s, my - 30 * s, 13 * s, 17 * s); ctx.fill()   # thumb
    setc(ctx, skin); ellipse(ctx, back[0] - from_side * 4 * s, my - 30 * s, 11 * s, 15 * s); ctx.fill()


# ---------------------------------------------------------------- Part 3+: vending machine, bottles, the ceiling, Crawlers
COLD = '#BFE6FF'

def draw_bottle(ctx, x, y, s=1.0, rot=0.0, fill=0.85):
    """unlabeled plastic water bottle, centre (x, y), ~260 px tall at s=1, upright when rot=0."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    setc(ctx, '#2E6C8C'); rrect(ctx, -22, -138, 44, 26, 6); ctx.fill()                  # cap
    setc(ctx, '#245570')
    for k in range(5):
        ctx.rectangle(-20 + k * 9, -136, 3, 22); ctx.fill()
    setc(ctx, '#CFEAF5', 0.55)                                                          # neck + shoulders
    poly(ctx, [(-20, -112), (20, -112), (52, -62), (52, 110), (-52, 110), (-52, -62)]); ctx.fill()
    wl = 110 - 220 * fill                                                               # water inside
    setc(ctx, '#7FC3E0', 0.55); ctx.rectangle(-48, max(wl, -60), 96, 110 - max(wl, -60)); ctx.fill()
    setc(ctx, '#A7D8EC', 0.6)
    for yy in (-30, 20, 70):                                                            # moulded ridges
        ctx.rectangle(-52, yy, 104, 6); ctx.fill()
    setc(ctx, '#FFFFFF', 0.7); rrect(ctx, -38, -50, 12, 140, 6); ctx.fill()            # highlight
    setc(ctx, '#FFFFFF', 0.35); ctx.set_line_width(3)
    poly(ctx, [(-20, -112), (20, -112), (52, -62), (52, 110), (-52, 110), (-52, -62)]); ctx.stroke()
    ctx.restore()

def vending_machine(ctx, x, y, s, t, drop=None, flicker=0.0, keypad_dead=True):
    """tall glowing vending machine, top-left at (x, y), 560 x 1160 px at s=1. Every slot: the same unlabeled water.
    drop: None or 0..1 progress of one bottle (row 3, col 2) tipping off its coil and falling into the tray."""
    lv = light_level(t, flicker, 5)
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    setc(ctx, '#000000', 0.35); ellipse(ctx, 280, 1170, 330, 26); ctx.fill()
    setc(ctx, '#2C3238'); rrect(ctx, 0, 0, 560, 1160, 18); ctx.fill()                  # cabinet
    setc(ctx, '#3A424A'); rrect(ctx, 14, 14, 532, 1132, 14); ctx.fill()
    setc(ctx, '#1C2126'); rrect(ctx, 30, 40, 378, 820, 10); ctx.fill()                 # glass window
    gx, gy, gw, gh = 44, 54, 350, 792
    vgrad(ctx, gx, gy, gw, gh, '#D8F2FF' if lv > 0.5 else '#55646E', '#9FC8DE' if lv > 0.5 else '#3A4650')
    rows, cols = 5, 4
    cw, rh = gw / cols, gh / rows
    for r in range(rows):
        for c in range(cols):
            bx, by = gx + cw * (c + 0.5), gy + rh * (r + 1) - 18
            setc(ctx, '#8A949C'); ctx.set_line_width(5)                               # coil
            for k in range(5):
                ctx.arc(bx - 30 + k * 15, by + 4, 8, 0, math.pi); ctx.stroke(); ctx.new_path()
            if drop is not None and (r, c) == (2, 1):
                continue
            draw_bottle(ctx, bx, by - 64, 0.5)
        setc(ctx, '#5E6A72'); ctx.rectangle(gx, gy + rh * (r + 1) - 10, gw, 8); ctx.fill()           # shelf lip
        for c in range(cols):                                                          # blank price tags
            setc(ctx, '#F4F4F0'); rrect(ctx, gx + cw * c + 18, gy + rh * (r + 1) - 6, cw - 36, 18, 3); ctx.fill()
            setc(ctx, '#B8B8B0'); ctx.rectangle(gx + cw * c + cw / 2 - 10, gy + rh * (r + 1) + 2, 20, 3); ctx.fill()
    setc(ctx, '#FFFFFF', 0.18)                                                        # glass reflections
    poly(ctx, [(gx + 40, gy), (gx + 120, gy), (gx + 20, gy + gh), (gx - 60, gy + gh)]); ctx.fill()
    poly(ctx, [(gx + 200, gy), (gx + 230, gy), (gx + 130, gy + gh), (gx + 100, gy + gh)]); ctx.fill()
    # control panel: dead keypad, empty coin display
    setc(ctx, '#23292E'); rrect(ctx, 424, 60, 108, 790, 10); ctx.fill()
    setc(ctx, '#0E1A14'); rrect(ctx, 436, 80, 84, 52, 6); ctx.fill()
    setc(ctx, '#3BFF8A', 0.25 + 0.15 * (lv > 0.5)); text_at(ctx, '- -', 478, 118, 34, '#3BFF8A', a=0.35)
    for k in range(12):
        bx, by = 446 + (k % 3) * 26, 170 + (k // 3) * 34
        setc(ctx, '#4A535B'); rrect(ctx, bx, by, 20, 24, 4); ctx.fill()
    setc(ctx, '#111518'); rrect(ctx, 458, 340, 40, 70, 6); ctx.fill()                  # coin slot
    setc(ctx, '#000000'); ctx.rectangle(474, 352, 8, 46); ctx.fill()
    # pickup tray
    setc(ctx, '#15191C'); rrect(ctx, 60, 900, 440, 170, 14); ctx.fill()
    setc(ctx, '#252B30'); rrect(ctx, 72, 912, 416, 60, 8); ctx.fill()
    if drop is not None:
        bx0, by0 = gx + cw * 1.5, gy + rh * 3 - 18 - 64
        if drop < 0.35:                                                                # creeping forward on the coil
            draw_bottle(ctx, bx0, by0 + 6 * math.sin(drop * 60) * (drop > 0.1), 0.5 * (1 + 0.15 * drop / 0.35))
        elif drop < 0.75:                                                              # falling
            k = (drop - 0.35) / 0.4
            draw_bottle(ctx, bx0 + 10 * k, lerp(by0, 1000, k * k), 0.55, rot=k * 2.2)
        else:                                                                          # lying in the tray, half seen
            ctx.save(); rrect(ctx, 60, 900, 440, 170, 14); ctx.clip()
            draw_bottle(ctx, 280, 1035, 0.62, rot=math.pi / 2); ctx.restore()
    setc(ctx, '#3A424A'); rrect(ctx, 60, 972, 440, 30, 6); ctx.fill()                  # tray flap
    ctx.restore()
    if lv > 0.5:
        glow(ctx, x + 220 * s, y + 450 * s, 700 * s, COLD, 0.1)

def vending_scene(ctx, t, s=1.0, cx=540, floor_y=1560, drop=None, flicker=0.0, dark=0.35):
    """the machine standing against a yellow wall in a dim dead-end, throwing cold light on the carpet."""
    backrooms_wall(ctx, t, flicker=flicker * 0.5, stain=True)
    setc(ctx, '#0B0904', dark); ctx.rectangle(0, 0, W, H); ctx.fill()
    lv = light_level(t, flicker, 5)
    if lv > 0.5:
        glow(ctx, cx - 60 * s, floor_y - 640 * s, 760 * s, COLD, 0.3)
        g = cairo.RadialGradient(cx, floor_y + 60, 20, cx, floor_y + 60, 700 * s)
        g.add_color_stop_rgba(0, 0.75, 0.9, 1, 0.45); g.add_color_stop_rgba(1, 0.75, 0.9, 1, 0)
        ctx.rectangle(0, floor_y - 40, W, H); ctx.set_source(g); ctx.fill()
        glow(ctx, cx, floor_y - 600 * s, 900 * s, COLD, 0.22)
    vending_machine(ctx, cx - 280 * s, floor_y - 1160 * s, s, t, drop=drop, flicker=flicker)

def crawler_legs(ctx, x, y, reach=1.0, n=6, s=1.0, t=0.0, side=1, spread=1.0, col='#16120A'):
    """thin, many-jointed legs (the Crawlers) feeling their way out of a ceiling gap at (x, y), pointing downward."""
    for k in range(n):
        a0 = (k - (n - 1) / 2) * 0.32 * spread
        tw = math.sin(t * 9 + k * 1.7) * 0.18                                            # twitching
        L = (70 + 18 * (k % 3)) * s * reach
        p0 = (x + (k - (n - 1) / 2) * 22 * s, y)
        p1 = (p0[0] + math.sin(a0 + tw) * L * side, p0[1] + math.cos(a0 + tw) * L * 0.7)
        p2 = (p1[0] + math.sin(a0 * 1.8 + tw + 0.6 * side) * L * 0.9, p1[1] + math.cos(a0 * 1.8 + tw) * L * 0.9)
        p3 = (p2[0] + math.sin(a0 * 2.4 - tw) * L * 0.5, p2[1] + math.cos(a0 * 2.4 - tw) * L * 0.5)
        thick_line(ctx, p0, p1, 9 * s, col); thick_line(ctx, p1, p2, 6 * s, col); thick_line(ctx, p2, p3, 3.5 * s, col)
        setc(ctx, col); circle(ctx, p1[0], p1[1], 7 * s); ctx.fill(); circle(ctx, p2[0], p2[1], 5 * s); ctx.fill()

TILE = 270

def ceiling_up(ctx, t, lifts=None, ox=0.0, oy=0.0, flicker=0.0, legs=None, dark=0.0):
    """looking straight up at the drop ceiling: 270 px tiles, fluorescent panels. lifts: {(col, row): amount 0..1}
    -> that tile is pushed up and shoved aside, showing black above. legs: {(col, row): reach} -> Crawler legs
    reaching down out of that gap. ox/oy pan the grid."""
    lv = light_level(t, flicker, 1)
    vgrad(ctx, 0, 0, W, H, '#E6DDAA', '#D4C88E')
    c0, r0 = int(math.floor(-ox / TILE)) - 1, int(math.floor(-oy / TILE)) - 1
    rng = random.Random(5)
    for r in range(r0, r0 + H // TILE + 3):
        for c in range(c0, c0 + W // TILE + 3):
            x, y = c * TILE + ox, r * TILE + oy
            panel = (c % 3 == 1 and r % 4 == 1)
            amt = (lifts or {}).get((c, r), 0.0)
            if panel:
                setc(ctx, '#FFFDF0' if lv > 0.5 else '#8E875E'); ctx.rectangle(x + 8, y + 8, TILE - 16, TILE * 2 - 16); ctx.fill()
                setc(ctx, '#D8D2B0', 0.6)
                for k in range(1, 4):
                    ctx.rectangle(x + 8 + k * (TILE - 16) / 4, y + 8, 3, TILE * 2 - 16); ctx.fill()
                continue
            if panel or (c % 3 == 1 and r % 4 == 2):
                continue
            if amt > 0:
                setc(ctx, '#050403'); ctx.rectangle(x + 2, y + 2, TILE - 4, TILE - 4); ctx.fill()     # black above
                if legs and (c, r) in legs:
                    crawler_legs(ctx, x + TILE / 2, y + TILE * 0.15, legs[(c, r)], n=7, s=1.6, t=t, spread=1.3)
                ctx.save()                                                     # the tile, tipped and shoved aside
                lf, sl = min(amt, 0.3) / 0.3, max(0.0, amt - 0.3) / 0.7     # first it rises, then it slides away
                ctx.translate(x + TILE / 2 + 10 * lf + TILE * 0.62 * sl, y + TILE / 2 - 8 * lf - TILE * 0.28 * sl)
                ctx.rotate(0.03 * lf + 0.12 * sl)
                ctx.scale(1 - 0.12 * lf - 0.18 * sl, 1 - 0.12 * lf - 0.18 * sl)
                setc(ctx, '#000000', 0.25); ctx.rectangle(-TILE / 2 + 10, -TILE / 2 + 14, TILE - 6, TILE - 6); ctx.fill()
                setc(ctx, '#DCD2A0'); ctx.rectangle(-TILE / 2 + 4, -TILE / 2 + 4, TILE - 8, TILE - 8); ctx.fill()
                ctx.restore()
                glow(ctx, x + TILE / 2, y + TILE / 2, TILE * 0.9, '#000000', 0.35 * amt)
            else:
                setc(ctx, '#DCD2A0'); ctx.rectangle(x + 4, y + 4, TILE - 8, TILE - 8); ctx.fill()
                for _ in range(10):                                            # pinholes
                    setc(ctx, '#B8AE7C', 0.5); circle(ctx, x + rng.uniform(20, TILE - 20), y + rng.uniform(20, TILE - 20), 2.5); ctx.fill()
                if (c * 7 + r * 3) % 5 == 0:
                    setc(ctx, '#A8925A', 0.25); ellipse(ctx, x + TILE * 0.55, y + TILE * 0.5, 70, 50); ctx.fill()   # water stain
    setc(ctx, '#A99D63'); ctx.set_line_width(8)                               # T-bar grid
    for c in range(c0, c0 + W // TILE + 4):
        ctx.move_to(c * TILE + ox, 0); ctx.line_to(c * TILE + ox, H); ctx.stroke()
    for r in range(r0, r0 + H // TILE + 4):
        ctx.move_to(0, r * TILE + oy); ctx.line_to(W, r * TILE + oy); ctx.stroke()
    if lv > 0.5:
        glow(ctx, W / 2, H / 2, 900, '#FFF6C8', 0.18)
    d = max(dark, 0.0 if lv > 0.5 else 0.6)
    if d > 0:
        setc(ctx, '#0B0904', d); ctx.rectangle(0, 0, W, H); ctx.fill()


# ---------------------------------------------------------------- Part 4+: the red door, split cross-section, hands
def front_hands(x, fy, s, pose):
    """hand positions (left, right) of a front-facing draw_character(..., facing=0) with this pose."""
    p = default_pose(); p.update(pose or {})
    hip_y = fy - 190 * s + p['bob'] * s
    top_y = hip_y - 200 * s
    tw = 128 * s
    _, hl, _ = _arm_points((x - tw * 0.48, top_y + 30 * s), p['arm_b'], p['elbow_b'], -1, 92 * s, 86 * s)
    _, hr, _ = _arm_points((x + tw * 0.48, top_y + 30 * s), p['arm_f'], p['elbow_f'], 1, 92 * s, 86 * s)
    return hl, hr

def draw_red_door(ctx, x, y, w, h, shake=(0.0, 0.0), light_under=1.0, feet=None, t=0.0):
    """a plain red wooden door that should not be here: frame, six panels, brass knob. (x, y) = top-left of the frame
    opening; the door bottom sits on y + h. light_under: cold light leaking from the gap under it.
    feet: list of x offsets (0..1 across the door) where something thin stands on the other side, blocking that light."""
    sx, sy = shake
    setc(ctx, '#000000', 0.3); ctx.rectangle(x - 34, y - 34, w + 68, h + 34); ctx.fill()        # frame shadow
    setc(ctx, '#E9DFC0'); ctx.rectangle(x - 26, y - 26, w + 52, h + 26); ctx.fill()             # white frame
    setc(ctx, '#C8BC98'); ctx.rectangle(x - 26, y - 26, 8, h + 26); ctx.fill()
    if light_under > 0:                                                                        # gap under the door
        setc(ctx, '#050403'); ctx.rectangle(x, y + h - 14, w, 14); ctx.fill()
        setc(ctx, '#F4FBFF', 0.9 * light_under); ctx.rectangle(x, y + h - 10, w, 10); ctx.fill()
        for fx in (feet or ()):
            setc(ctx, '#050403'); ctx.rectangle(x + fx * w - 9, y + h - 12, 18, 12); ctx.fill()
        g = cairo.LinearGradient(0, y + h, 0, y + h + 260)
        g.add_color_stop_rgba(0, 0.9, 0.97, 1, 0.35 * light_under); g.add_color_stop_rgba(1, 0.9, 0.97, 1, 0)
        poly(ctx, [(x, y + h), (x + w, y + h), (x + w + 140, y + h + 260), (x - 140, y + h + 260)]); ctx.set_source(g); ctx.fill()
        for fx in (feet or ()):                                                                # long thin shadows on our side
            setc(ctx, '#050403', 0.55 * light_under)
            poly(ctx, [(x + fx * w - 8, y + h), (x + fx * w + 8, y + h), (x + fx * w + 30 + (fx - 0.5) * 160, y + h + 250),
                       (x + fx * w + 6 + (fx - 0.5) * 160, y + h + 250)]); ctx.fill()
    ctx.save(); ctx.translate(sx, sy)
    vgrad(ctx, x, y, w, h - 12, '#9E2C22', '#7A1F18')                                          # the door leaf
    setc(ctx, '#6A1A14')
    pw, ph = (w - 90) / 2, (h - 160) / 3
    for r in range(3):
        for c in range(2):
            px, py = x + 30 + c * (pw + 30), y + 40 + r * (ph + 40)
            rrect(ctx, px, py, pw, ph, 6); ctx.fill()
            setc(ctx, '#B23A2E', 0.6); ctx.rectangle(px + 6, py + 6, pw - 12, 6); ctx.fill()
            setc(ctx, '#6A1A14')
    setc(ctx, '#FFFFFF', 0.06); ctx.rectangle(x, y, w * 0.18, h - 12); ctx.fill()
    kx, ky = x + w - 46, y + h * 0.53                                                          # brass knob
    setc(ctx, '#5A3E12'); circle(ctx, kx, ky, 24); ctx.fill()
    setc(ctx, '#C99A3A'); circle(ctx, kx, ky, 19); ctx.fill()
    setc(ctx, '#F2D58A', 0.8); circle(ctx, kx - 6, ky - 6, 6); ctx.fill()
    ctx.restore()

RED_DOOR = (330, 520, 420, 840)        # red door in red_door_wall: x, y, w, h (bottom on the baseboard, y=1360)

def red_door_wall(ctx, t, knock=0.0, light_under=1.0, feet=None, dark=0.4, flicker=0.0):
    """a dim dead-end: frontal yellow wall with the red door in the middle. knock 0..1 = how hard it is rattling now."""
    backrooms_wall(ctx, t, flicker=flicker, stain=True)
    setc(ctx, '#0B0904', dark); ctx.rectangle(0, 0, W, H); ctx.fill()
    x, y, w, h = RED_DOOR
    sh = (math.sin(t * 90) * 7 * knock, math.cos(t * 77) * 3 * knock)
    draw_red_door(ctx, x, y, w, h, shake=sh, light_under=light_under, feet=feet, t=t)
    if knock > 0:                                                                              # dust shaken off the frame
        rng = random.Random(int(t * 12))
        for _ in range(int(30 * knock)):
            setc(ctx, '#F2E6B8', 0.5 * knock); circle(ctx, rng.uniform(x - 20, x + w + 20), y - 20 + rng.uniform(0, 300), rng.uniform(1.5, 4)); ctx.fill()

def split_bg(ctx, t, wall_x=540, off_l=0.0, off_r=0.0, dark_r=0.35, door_r=True, flicker_r=0.0):
    """cross-section: two corridors side by side with one thick wall between them (wall drawn by split_slab).
    Left = Leo's corridor (lit), right = Max's (dimmer), with the red door on its back wall."""
    ctx.save(); ctx.rectangle(0, 0, wall_x, H); ctx.clip()
    ctx.save(); ctx.translate(-260, 0); scroll_wall(ctx, t, off=off_l); ctx.restore()
    ctx.restore()
    ctx.save(); ctx.rectangle(wall_x, 0, W - wall_x, H); ctx.clip()
    ctx.save(); ctx.translate(wall_x - 120, 0); scroll_wall(ctx, t, off=off_r, flicker=flicker_r); ctx.restore()
    if door_r:
        draw_red_door(ctx, wall_x + 250, 760, 250, 600, light_under=0.8)
    setc(ctx, '#0B0904', dark_r); ctx.rectangle(wall_x, 0, W - wall_x, H); ctx.fill()
    ctx.restore()

def split_slab(ctx, wall_x=540, half=46):
    """the wall between the brothers, cut open like a diagram: solid face with a darker hatched core."""
    setc(ctx, '#7C6A2A'); ctx.rectangle(wall_x - half, 0, half * 2, H); ctx.fill()
    setc(ctx, '#5E5020'); ctx.rectangle(wall_x - half + 10, 0, half * 2 - 20, H); ctx.fill()
    ctx.save(); ctx.rectangle(wall_x - half + 10, 0, half * 2 - 20, H); ctx.clip()
    setc(ctx, '#4A3F18'); ctx.set_line_width(5)
    for k in range(-200, H + 200, 34):
        ctx.move_to(wall_x - half, k); ctx.line_to(wall_x + half, k + 60); ctx.stroke()
    ctx.restore()
    setc(ctx, '#C9B65E', 0.6); ctx.rectangle(wall_x - half, 0, 4, H); ctx.fill(); ctx.rectangle(wall_x + half - 4, 0, 4, H); ctx.fill()

def draw_palm(ctx, x, y, s=1.0, flip=1, look='leo_b', press=0.0):
    """a kid's open hand pressed flat on a surface, seen from behind (back of the hand), fingers up; sleeve below.
    press 0..1 squashes the fingers slightly flatter/wider."""
    lk = LOOKS[look]
    skin, dark = lk['skin'], _darken(lk['skin'], 0.8)
    ctx.save(); ctx.translate(x, y); ctx.scale(s * flip * (1 + 0.04 * press), s * (1 - 0.03 * press))
    thick_line(ctx, (30, 160), (70, 560), 150, lk['jacket'])                                   # forearm + sleeve
    setc(ctx, lk['jacket_dark']); ellipse(ctx, 34, 190, 82, 34); ctx.fill()
    for i, (fx, ln, a) in enumerate(((-58, 120, -0.22), (-22, 150, -0.07), (16, 158, 0.05), (52, 132, 0.17))):
        ex, ey = fx + math.sin(a) * ln, -40 - math.cos(a) * ln
        thick_line(ctx, (fx, -30), (ex, ey), 36, dark)
        thick_line(ctx, (fx, -30), (ex, ey), 30, skin)
        setc(ctx, '#F2D2BC', 0.7); ellipse(ctx, ex, ey + 12, 9, 12); ctx.fill()               # nail
    thick_line(ctx, (-62, 40), (-128, -26), 38, dark); thick_line(ctx, (-62, 40), (-128, -26), 32, skin)   # thumb
    setc(ctx, dark); ellipse(ctx, 0, 30, 90, 92); ctx.fill()
    setc(ctx, skin); ellipse(ctx, 0, 30, 86, 88); ctx.fill()
    setc(ctx, dark, 0.5)
    for fx in (-44, -10, 26):
        ctx.set_line_width(4); ctx.move_to(fx + 10, -40); ctx.line_to(fx + 4, 40); ctx.stroke()  # knuckle tendons
    ctx.restore()


# ---------------------------------------------------------------- Part 5+: the flooded office under the carpet
WATER = '#0E2228'
LOOKS['leo_w'] = dict(LOOKS['leo_b'], hair='#2E1C10', jacket='#244A63', jacket_dark='#1B3A4F')      # soaked
LOOKS['max_w'] = dict(LOOKS['max'], hair='#5A361C', jacket='#A23530', jacket_dark='#7E2824')

SLAB_TOP, SLAB_BOT, CUT_WATER = 880, 960, 1440      # cutaway: carpet level, slab underside, water line below

def _sag(x, sag):
    return sag * 70 * math.sin(math.pi * clamp((x - 90) / 900.0)) if sag > 0 else 0.0

CHUNKS = [(90, 260), (260, 430), (430, 610), (610, 790), (790, 990)]

def cutaway(ctx, t, sag=0.0, collapse=0.0, drips=True, door=True, knock=0.0, splash=0.0):
    """diagram-like section: the yellow corridor on top (a wall between the brothers, the red door on Max's side),
    a thin slab of wet carpet + concrete, and under it a pitch-dark office half full of black water.
    sag 0..1 bends the floor; collapse 0..1 breaks it into chunks that fall into the water."""
    # ---- lower: the flooded office
    vgrad(ctx, 0, SLAB_BOT, W, CUT_WATER - SLAB_BOT, '#141A1E', '#0B1013')
    for k in range(0, W, 160):                                                         # dead ceiling tiles
        setc(ctx, '#1C2328'); ctx.rectangle(k + 4, SLAB_BOT, 152, 26); ctx.fill()
    setc(ctx, '#232B31'); poly(ctx, [(640, SLAB_BOT + 26), (800, SLAB_BOT + 26), (770, SLAB_BOT + 150)]); ctx.fill()  # hanging tile
    for (px, pw, ph) in ((40, 230, 150), (330, 260, 170), (690, 300, 160)):           # cubicle walls + desks
        setc(ctx, '#1E262C'); ctx.rectangle(px, CUT_WATER - ph, pw, ph); ctx.fill()
        setc(ctx, '#2A343B'); ctx.rectangle(px, CUT_WATER - ph, pw, 8); ctx.fill()
        setc(ctx, '#161C20'); ctx.rectangle(px + pw * 0.3, CUT_WATER - ph - 70, 90, 70); ctx.fill()   # monitor
        on = (t * 1.3 + px * 0.01) % 1 < 0.5
        setc(ctx, '#FF3B30' if on else '#3A1210', 0.9); circle(ctx, px + pw * 0.75, CUT_WATER - ph - 10, 5); ctx.fill()
        if on:
            glow(ctx, px + pw * 0.75, CUT_WATER - ph - 10, 26, '#FF3B30', 0.4)
    g = cairo.LinearGradient(0, CUT_WATER, 0, H)
    g.add_color_stop_rgba(0, *hexc('#13323A')); g.add_color_stop_rgba(1, *hexc('#04090B'))
    ctx.rectangle(0, CUT_WATER, W, H - CUT_WATER); ctx.set_source(g); ctx.fill()
    for (px, pw) in ((40, 230), (330, 260), (690, 300)):                               # drowned desk legs
        setc(ctx, '#0C1A1F', 0.8); ctx.rectangle(px + 10, CUT_WATER, 16, 260); ctx.fill(); ctx.rectangle(px + pw - 26, CUT_WATER, 16, 260); ctx.fill()
    ctx.set_line_width(3); setc(ctx, '#7FB8C4', 0.35)                                   # surface line
    ctx.move_to(0, CUT_WATER)
    for x in range(0, W + 20, 20):
        ctx.line_to(x, CUT_WATER + 3 * math.sin(x * 0.03 + t * 2.0))
    ctx.stroke()
    if drips:
        for i, dx in enumerate((210, 470, 560, 860)):
            ph = (t * 0.8 + i * 0.37) % 1
            y = SLAB_BOT + _sag(dx, sag) + ph ** 2 * (CUT_WATER - SLAB_BOT)
            setc(ctx, '#9FD3DE', 0.7); ellipse(ctx, dx, y, 4, 8); ctx.fill()
            rp = (t * 0.8 + i * 0.37 + 0.5) % 1                                          # ring from the last drop
            ctx.set_line_width(2); setc(ctx, '#9FD3DE', 0.5 * (1 - rp)); ellipse(ctx, dx, CUT_WATER + 2, 10 + 60 * rp, 3 + 8 * rp); ctx.stroke()
    if splash > 0:
        rng = random.Random(5)
        for _ in range(40):
            x0 = rng.uniform(120, 960); vy = rng.uniform(250, 600); vx = rng.uniform(-120, 120)
            tt = splash * 1.2
            y = CUT_WATER - vy * tt + 700 * tt * tt
            if y < CUT_WATER:
                setc(ctx, '#BFE6EE', 0.7); circle(ctx, x0 + vx * tt, y, rng.uniform(4, 9)); ctx.fill()
        setc(ctx, '#BFE6EE', 0.4 * (1 - splash)); ctx.rectangle(0, CUT_WATER - 30, W, 40); ctx.fill()
    # ---- upper: the yellow corridor
    ctx.save(); ctx.rectangle(0, 0, W, SLAB_TOP + 4); ctx.clip()
    vgrad(ctx, 0, 0, W, SLAB_TOP, '#DCC86C', '#C9B357')
    for k in range(0, W + 90, 90):
        setc(ctx, '#BFA94E', 0.35); ctx.rectangle(k, 120, 30, SLAB_TOP); ctx.fill()
    vgrad(ctx, 0, 0, W, 120, '#E6DDAA', '#D8CD95')
    for lx in (120, 700):
        setc(ctx, '#FFFDF0'); ctx.rectangle(lx, 80, 260, 30); ctx.fill(); glow(ctx, lx + 130, 120, 360, '#FFF6C8', 0.3)
    setc(ctx, '#A48F3E'); ctx.rectangle(0, SLAB_TOP - 22, W, 22); ctx.fill()
    if door:
        sh = (math.sin(t * 90) * 5 * knock, 0)
        draw_red_door(ctx, 720, 520, 190, SLAB_TOP - 22 - 520, shake=sh, light_under=0.8, t=t)
    setc(ctx, '#0B0904', 0.3); ctx.rectangle(540, 0, W - 540, SLAB_TOP); ctx.fill()     # Max's side is dimmer
    ctx.restore()
    # wall between the brothers (hangs from the corridor ceiling, stays when the floor goes)
    setc(ctx, '#7C6A2A'); ctx.rectangle(505, 120, 70, SLAB_TOP - 120); ctx.fill()
    setc(ctx, '#5E5020'); ctx.rectangle(515, 120, 50, SLAB_TOP - 120); ctx.fill()
    if collapse > 0.3:                                                                  # the black gap where the floor was
        setc(ctx, '#050403'); ctx.rectangle(90, SLAB_TOP - 2, 900, SLAB_BOT - SLAB_TOP + 4); ctx.fill()
    elif sag > 0:                                                                       # carpet stretched down into the dip
        setc(ctx, '#8E7838'); ctx.rectangle(90, SLAB_TOP - 2, 900, 80 * sag); ctx.fill()
    # ---- the slab (carpet + concrete), sagging / breaking
    fall = max(0.0, collapse - 0.3) / 0.7
    for i, (x0, x1) in enumerate(CHUNKS):
        dy = 1400 * fall * fall * (0.8 + 0.1 * i % 3) + 30 * clamp(collapse / 0.3) * (i % 2)
        rot = fall * (0.5 if i % 2 else -0.6) * (1 + 0.2 * i)
        cx = (x0 + x1) / 2
        ctx.save(); ctx.translate(cx, (SLAB_TOP + SLAB_BOT) / 2 + dy); ctx.rotate(rot); ctx.translate(-cx, -(SLAB_TOP + SLAB_BOT) / 2)
        top = [(x, SLAB_TOP + _sag(x, sag)) for x in range(int(x0), int(x1) + 1, 10)]
        bot = [(x, SLAB_BOT + _sag(x, sag)) for x in range(int(x1), int(x0) - 1, -10)]
        setc(ctx, '#5C5446'); poly(ctx, top + bot); ctx.fill()                         # concrete
        ctx.save(); poly(ctx, top + bot); ctx.clip()
        setc(ctx, '#463F33'); ctx.set_line_width(5)
        for k in range(int(x0) - 80, int(x1) + 80, 30):
            ctx.move_to(k, SLAB_TOP - 40); ctx.line_to(k + 60, SLAB_BOT + 80); ctx.stroke()
        setc(ctx, '#8E7838'); ctx.rectangle(x0, SLAB_TOP - 20, x1 - x0, 42 + 70 * sag); ctx.fill()  # wet carpet layer
        setc(ctx, '#6F5D28', 0.6)
        for x in range(int(x0), int(x1), 40):
            ctx.rectangle(x, SLAB_TOP + _sag(x, sag) + 14, 20, 6); ctx.fill()
        ctx.restore()
        setc(ctx, '#0E1214', 0.9); ctx.set_line_width(3)                               # underside drip line
        ctx.move_to(*bot[0])
        for p in bot[1:]:
            ctx.line_to(*p)
        ctx.stroke()
        ctx.restore()
    if 0 < collapse < 0.45:                                                             # cracks
        ctx.set_line_width(4); setc(ctx, '#1A140A', 0.9)
        for (x0, x1) in CHUNKS[1:]:
            k = clamp(collapse / 0.3)
            ctx.move_to(x0, SLAB_TOP + _sag(x0, sag) - 4)
            ctx.line_to(x0 + 14, SLAB_TOP + 30 * k); ctx.line_to(x0 - 8, SLAB_TOP + 60 * k); ctx.line_to(x0 + 6, SLAB_BOT * k + SLAB_TOP * (1 - k))
            ctx.stroke()
    if collapse > 0.3:                                                                  # the hole: corridor light pours down
        a = clamp((collapse - 0.3) / 0.3)
        g = cairo.LinearGradient(0, SLAB_TOP, 0, CUT_WATER)
        g.add_color_stop_rgba(0, 1, 0.95, 0.7, 0.35 * a); g.add_color_stop_rgba(1, 1, 0.95, 0.7, 0.05 * a)
        poly(ctx, [(90, SLAB_TOP), (990, SLAB_TOP), (1040, CUT_WATER), (40, CUT_WATER)]); ctx.set_source(g); ctx.fill()


class Office:
    """one-point perspective of the flooded office, eye just above the water (a kid treading water)."""
    def __init__(self, cx=540, cy=760, f=620, eye=0.55):
        self.cx, self.cy, self.f, self.eye = cx, cy, f, eye
    def P(self, X, Y, Z):                    # Y = height above the water surface
        return (self.cx + self.f * X / Z, self.cy - self.f * (Y - self.eye) / Z)
    def quad(self, ctx, pts3):
        poly(ctx, [self.P(*p) for p in pts3])
    def scale(self, Z, h=1.0):
        return h * self.f / 620 / Z

OX0, OX1, OYC, OZN, OZF = -3.4, 3.4, 1.9, 0.3, 13.0
O_DESKS = [(-2.9, -1.5, 2.2), (1.2, 2.6, 2.6), (-3.0, -1.6, 4.6), (1.0, 2.4, 5.2), (-2.8, -1.4, 7.4), (1.1, 2.5, 8.0),
           (-2.6, -1.3, 10.2), (1.0, 2.3, 10.8)]
O_PAPERS = [(-0.6, 1.4, 0.3), (0.5, 2.0, -0.4), (-1.1, 3.2, 0.8), (0.2, 4.1, 0.1), (0.9, 1.1, 1.2), (-0.3, 6.0, -0.7),
            (1.3, 3.6, 0.5), (-1.4, 2.4, -0.2)]
O_HOLE = (-0.3, 3.4)        # (X, Z) of the jagged hole in the ceiling the kids fell through

def office_phones(h=None):
    """screen position + depth of every desk phone (for emissive LEDs / reflections)."""
    h = h or Office()
    out = []
    for (x0, x1, z) in O_DESKS:
        X = x1 - 0.35 if x0 < 0 else x0 + 0.35
        out.append((h.P(X, 0.36, z + 0.25), z))
    return out

def flooded_office(ctx, t, h=None, beam=None, phones=0.0, wake=None, ripples=(), amb=0.24, shaft=1.0, bob=0.0):
    """beam = (tip_x, tip_y, angle, spread, length) in screen px (the flashlight); phones 0..1 = ringing LEDs;
    wake = (X, Z, amt): something moving under the surface toward us; ripples = [(X, Z, phase 0..1)]."""
    h = h or Office(cy=760 + bob)
    vgrad(ctx, 0, 0, W, H, '#20292E', '#141A1D')
    # far wall
    a, b = h.P(OX0, OYC, OZF), h.P(OX1, 0, OZF)
    setc(ctx, '#2A3338'); ctx.rectangle(a[0], a[1], b[0] - a[0], b[1] - a[1]); ctx.fill()
    # ceiling (tiles, some missing)
    h.quad(ctx, [(OX0, OYC, OZN), (OX1, OYC, OZN), (OX1, OYC, OZF), (OX0, OYC, OZF)]); setc(ctx, '#2C353A'); ctx.fill()
    ctx.set_line_width(2); setc(ctx, '#1A2125', 0.8)
    for k in range(9):
        X = OX0 + k * 0.85
        p, q = h.P(X, OYC, OZN), h.P(X, OYC, OZF); ctx.move_to(*p); ctx.line_to(*q); ctx.stroke()
    z = OZN
    while z < OZF:
        p, q = h.P(OX0, OYC, z), h.P(OX1, OYC, z); ctx.move_to(*p); ctx.line_to(*q); ctx.stroke(); z += 0.9
    for (X, Z) in ((1.7, 1.8), (-2.55, 6.3), (0.85, 9.0)):
        setc(ctx, '#0A0D0F'); h.quad(ctx, [(X, OYC, Z), (X + 0.85, OYC, Z), (X + 0.85, OYC, Z + 0.9), (X, OYC, Z + 0.9)]); ctx.fill()
    hx, hz = O_HOLE                                                                      # the hole we came through
    pts = [h.P(hx + 0.9 * math.cos(k * 0.7) * (1 + 0.25 * math.sin(k * 2.3)), OYC, hz + 0.6 * math.sin(k * 0.7) * (1 + 0.2 * math.cos(k * 1.9)))
           for k in range(9)]
    setc(ctx, '#E9D98A'); poly(ctx, pts); ctx.fill()
    # side walls
    for X in (OX0, OX1):
        h.quad(ctx, [(X, 0, OZN), (X, OYC, OZN), (X, OYC, OZF), (X, 0, OZF)]); setc(ctx, '#283035'); ctx.fill()
        setc(ctx, '#1C2226', 0.7); ctx.set_line_width(3)
        z = OZN
        while z < OZF:
            p, q = h.P(X, 0, z), h.P(X, OYC, z); ctx.move_to(*p); ctx.line_to(*q); ctx.stroke(); z += 1.3
    # the water plane
    g = cairo.LinearGradient(0, h.P(0, 0, OZF)[1], 0, H)
    g.add_color_stop_rgba(0, *hexc('#1D3A40')); g.add_color_stop_rgba(1, *hexc('#081315'))
    h.quad(ctx, [(OX0, 0, OZN), (OX1, 0, OZN), (OX1, 0, OZF), (OX0, 0, OZF)]); ctx.set_source(g); ctx.fill()
    ctx.set_line_width(2)
    for k in range(26):                                                                  # small surface swell lines
        Z = 0.6 + k * 0.48
        y = h.P(0, 0, Z)[1] + 2 * math.sin(t * 1.4 + k)
        setc(ctx, '#6FA6B2', 0.08 + 0.06 * math.sin(t + k * 1.3))
        x0 = h.P(OX0 + 0.3 * math.sin(k * 3.1), 0, Z)[0]; x1 = h.P(OX1, 0, Z)[0]
        ctx.move_to(x0, y); ctx.line_to(x1, y); ctx.stroke()
    for (px, pz, rot) in O_PAPERS:                                                       # floating paper
        c, s_ = math.cos(rot), math.sin(rot)
        q = [(px + 0.18 * c - 0.13 * s_, 0, pz + 0.18 * s_ + 0.13 * c), (px - 0.18 * c - 0.13 * s_, 0, pz - 0.18 * s_ + 0.13 * c),
             (px - 0.18 * c + 0.13 * s_, 0, pz - 0.18 * s_ - 0.13 * c), (px + 0.18 * c + 0.13 * s_, 0, pz + 0.18 * s_ - 0.13 * c)]
        setc(ctx, '#C9D2CF', 0.75); h.quad(ctx, q); ctx.fill()
    # desks, partitions, chairs, monitors, phones (far to near)
    for (x0, x1, z) in sorted(O_DESKS, key=lambda d: -d[2]):
        z1 = z + 0.8
        setc(ctx, '#39444A'); h.quad(ctx, [(x0, 0.75, z1), (x1, 0.75, z1), (x1, 0, z1), (x0, 0, z1)]); ctx.fill()   # partition
        setc(ctx, '#4A565C'); h.quad(ctx, [(x0, 0.75, z1), (x1, 0.75, z1), (x1, 0.78, z1 - 0.05), (x0, 0.78, z1 - 0.05)]); ctx.fill()
        inner = x1 if x0 < 0 else x0
        setc(ctx, '#323C41'); h.quad(ctx, [(inner, 0.75, z1), (inner, 0, z1), (inner, 0, z), (inner, 0.75, z)]); ctx.fill()  # side panel
        setc(ctx, '#5B5246'); h.quad(ctx, [(x0, 0.3, z), (x1, 0.3, z), (x1, 0.3, z1 - 0.05), (x0, 0.3, z1 - 0.05)]); ctx.fill()  # desk top
        setc(ctx, '#463F36'); h.quad(ctx, [(x0, 0.3, z), (x1, 0.3, z), (x1, 0.0, z), (x0, 0.0, z)]); ctx.fill()          # desk front
        mx = (x0 + x1) / 2 - 0.25
        setc(ctx, '#C7BFA8'); h.quad(ctx, [(mx, 0.3, z + 0.5), (mx + 0.5, 0.3, z + 0.5), (mx + 0.5, 0.72, z + 0.5), (mx, 0.72, z + 0.5)]); ctx.fill()  # CRT
        setc(ctx, '#151A1C'); h.quad(ctx, [(mx + 0.05, 0.35, z + 0.49), (mx + 0.45, 0.35, z + 0.49), (mx + 0.45, 0.67, z + 0.49), (mx + 0.05, 0.67, z + 0.49)]); ctx.fill()
        X = x1 - 0.35 if x0 < 0 else x0 + 0.35                                            # the phone
        setc(ctx, '#BDB49B'); h.quad(ctx, [(X - 0.12, 0.3, z + 0.18), (X + 0.12, 0.3, z + 0.18), (X + 0.12, 0.38, z + 0.18), (X - 0.12, 0.38, z + 0.18)]); ctx.fill()
        setc(ctx, '#9E967E'); h.quad(ctx, [(X - 0.13, 0.38, z + 0.2), (X + 0.13, 0.38, z + 0.2), (X + 0.13, 0.42, z + 0.24), (X - 0.13, 0.42, z + 0.24)]); ctx.fill()
        cxs = (x0 + x1) / 2                                                               # chair back sticking out
        setc(ctx, '#20272B'); h.quad(ctx, [(cxs - 0.25, 0, z - 0.35), (cxs + 0.25, 0, z - 0.35), (cxs + 0.22, 0.42, z - 0.4), (cxs - 0.22, 0.42, z - 0.4)]); ctx.fill()
    # darkness: everything is black except the flashlight cone and the yellow shaft from the hole
    ctx.push_group()
    setc(ctx, '#020405', 1 - amb); ctx.paint()
    ctx.set_operator(cairo.OPERATOR_DEST_OUT)
    if beam:
        bx, by, ang, spread, ln = beam
        g = cairo.RadialGradient(bx, by, 0, bx, by, ln)
        g.add_color_stop_rgba(0, 0, 0, 0, 0.95); g.add_color_stop_rgba(0.7, 0, 0, 0, 0.6); g.add_color_stop_rgba(1, 0, 0, 0, 0)
        ctx.move_to(bx, by)
        ctx.line_to(bx + math.cos(ang - spread) * ln, by + math.sin(ang - spread) * ln)
        ctx.line_to(bx + math.cos(ang + spread) * ln, by + math.sin(ang + spread) * ln)
        ctx.close_path(); ctx.set_source(g); ctx.fill()
        g = cairo.RadialGradient(bx, by, 0, bx, by, ln * 0.8)                            # soft halo around the cone
        g.add_color_stop_rgba(0, 0, 0, 0, 0.35); g.add_color_stop_rgba(1, 0, 0, 0, 0)
        ctx.move_to(bx, by)
        ctx.line_to(bx + math.cos(ang - spread * 1.6) * ln, by + math.sin(ang - spread * 1.6) * ln)
        ctx.line_to(bx + math.cos(ang + spread * 1.6) * ln, by + math.sin(ang + spread * 1.6) * ln)
        ctx.close_path(); ctx.set_source(g); ctx.fill()
    if shaft > 0:
        top = h.P(hx, OYC, hz); bot = h.P(hx, 0, hz)
        g = cairo.RadialGradient(bot[0], bot[1], 0, bot[0], bot[1], 330)
        g.add_color_stop_rgba(0, 0, 0, 0, 0.7 * shaft); g.add_color_stop_rgba(1, 0, 0, 0, 0)
        ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()
        g = cairo.LinearGradient(top[0] - 150, 0, top[0] + 150, 0)
        g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(0.5, 0, 0, 0, 0.6 * shaft); g.add_color_stop_rgba(1, 0, 0, 0, 0)
        ctx.rectangle(top[0] - 150, top[1], 300, bot[1] - top[1]); ctx.set_source(g); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint()
    if shaft > 0:                                                                         # warm light from the corridor above
        top = h.P(hx, OYC, hz); bot = h.P(hx, 0, hz)
        g = cairo.LinearGradient(0, top[1], 0, bot[1])
        g.add_color_stop_rgba(0, 1, 0.93, 0.6, 0.35 * shaft); g.add_color_stop_rgba(1, 1, 0.93, 0.6, 0.08 * shaft)
        poly(ctx, [(top[0] - 70, top[1]), (top[0] + 70, top[1]), (bot[0] + 110, bot[1]), (bot[0] - 110, bot[1])]); ctx.set_source(g); ctx.fill()
        setc(ctx, '#FFE9A0', 0.25 * shaft); ellipse(ctx, bot[0], bot[1], 120, 14); ctx.fill()
    # emissive: phone LEDs + their reflections
    for (p, z) in office_phones(h):
        on = phones > 0 and ((t * 2.2 + z * 0.13) % 1 < 0.55)
        r = max(3.0, 22 / z)
        setc(ctx, '#FF3B30' if on else '#3A1210', 0.95); circle(ctx, p[0], p[1], r); ctx.fill()
        if on:
            glow(ctx, p[0], p[1], r * 9, '#FF3B30', 0.45 * phones)
            wy = h.P(0, 0, z + 0.25)[1]
            g = cairo.LinearGradient(0, wy, 0, wy + 260 / z)
            g.add_color_stop_rgba(0, 1, 0.25, 0.2, 0.35 * phones); g.add_color_stop_rgba(1, 1, 0.25, 0.2, 0)
            ctx.rectangle(p[0] - r, wy, 2 * r, 260 / z); ctx.set_source(g); ctx.fill()
    for (X, Z, ph) in ripples:
        p = h.P(X, 0, Z); rr = (0.1 + 1.2 * ph) * h.f / Z
        ctx.set_line_width(3); setc(ctx, '#A8D8E2', 0.45 * (1 - ph))
        ellipse(ctx, p[0], p[1], rr, rr * 0.12 * (3.0 / Z + 0.5)); ctx.stroke()
    if wake:
        X, Z, amt = wake
        for k in range(1, 9):                                                             # V-shaped wake trailing behind
            dz = k * 0.45; spread = 0.16 * k
            for sgn in (-1, 1):
                p = h.P(X + sgn * spread, 0, Z + dz); q = h.P(X + sgn * (spread + 0.12), 0, Z + dz + 0.4)
                ctx.set_line_width(max(3.0, 16 / (Z + dz))); setc(ctx, '#B8E4EC', 0.7 * amt * (1 - k / 9))
                ctx.move_to(*p); ctx.line_to(*q); ctx.stroke()
        p = h.P(X, 0, Z); rr = 0.32 * h.f / Z
        setc(ctx, '#B8E4EC', 0.5 * amt); ellipse(ctx, p[0], p[1], rr, rr * 0.2); ctx.fill()             # the bulge of water
        setc(ctx, '#020405', 0.85 * amt); ellipse(ctx, p[0], p[1] + rr * 0.06, rr * 0.75, rr * 0.1); ctx.fill()  # dark back just under it
    return h

def in_water(ctx, draw_fn, water_y, t, x, width, ring=True):
    """draw a figure only above the water line, then a little ring of disturbed water around it."""
    ctx.save(); ctx.rectangle(0, 0, W, water_y); ctx.clip(); draw_fn(ctx); ctx.restore()
    if ring:
        for k in range(2):
            ph = (t * 0.7 + k * 0.5) % 1
            ctx.set_line_width(4); setc(ctx, '#A8D8E2', 0.55 * (1 - ph))
            ellipse(ctx, x, water_y + 4, width * (0.55 + 0.5 * ph), 10 + 22 * ph); ctx.stroke()
        setc(ctx, '#A8D8E2', 0.5); ctx.set_line_width(5)
        ctx.move_to(x - width * 0.5, water_y + 2); ctx.curve_to(x - width * 0.2, water_y + 10, x + width * 0.2, water_y + 10, x + width * 0.5, water_y + 2); ctx.stroke()

def draw_flashlight(ctx, x, y, s=1.0, rot=0.0, on=True):
    """small kid's flashlight held at (x, y), pointing along rot (0 = right)."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    setc(ctx, '#2D3B4A'); rrect(ctx, -60, -15, 90, 30, 10); ctx.fill()
    setc(ctx, '#3E5266'); rrect(ctx, 26, -22, 34, 44, 8); ctx.fill()
    setc(ctx, '#FFF7D6' if on else '#6A6A5E'); ellipse(ctx, 60, 0, 6, 18); ctx.fill()
    ctx.restore()
    if on:
        glow(ctx, x + math.cos(rot) * 60 * s, y + math.sin(rot) * 60 * s, 90 * s, '#FFF2C4', 0.6)

def drips_on(ctx, t, pts, s=1.0):
    """water dripping off a soaked kid: pts = [(x, y_top), ...] spots where drops form and fall."""
    for i, (x, y) in enumerate(pts):
        ph = (t * 1.1 + i * 0.41) % 1
        setc(ctx, '#BFE6EE', 0.75); ellipse(ctx, x, y + ph * ph * 180 * s, 4 * s, 7 * s); ctx.fill()

def desk_phone_close(ctx, t, ring=0.0, water_y=1500, led=1.0):
    """close-up: a beige office desk phone on a desk whose top is barely above the black water."""
    vgrad(ctx, 0, 0, W, H, '#0E1416', '#05080A')
    glow(ctx, 640, 700, 700, '#FFF2C4', 0.12)
    setc(ctx, '#3B342C'); ctx.rectangle(0, water_y - 220, W, 60); ctx.fill()                 # desk top edge
    setc(ctx, '#2A251F'); ctx.rectangle(0, water_y - 160, W, 160); ctx.fill()
    g = cairo.LinearGradient(0, water_y, 0, H)
    g.add_color_stop_rgba(0, *hexc('#163036')); g.add_color_stop_rgba(1, *hexc('#030708'))
    ctx.rectangle(0, water_y, W, H - water_y); ctx.set_source(g); ctx.fill()
    ox = math.sin(t * 60) * 5 * ring
    cx, base = 540 + ox, water_y - 230
    setc(ctx, '#000000', 0.35); ellipse(ctx, cx, base + 10, 330, 34); ctx.fill()
    setc(ctx, '#BDB49B'); poly(ctx, [(cx - 300, base), (cx + 300, base), (cx + 250, base - 220), (cx - 250, base - 220)]); ctx.fill()
    setc(ctx, '#A39A80'); poly(ctx, [(cx - 250, base - 220), (cx + 250, base - 220), (cx + 230, base - 250), (cx - 230, base - 250)]); ctx.fill()
    setc(ctx, '#8C846C')
    for r in range(4):                                                                     # keypad
        for c in range(3):
            rrect(ctx, cx - 120 + c * 90, base - 190 + r * 44, 70, 30, 8); ctx.fill()
    lift = 14 * ring * abs(math.sin(t * 30))
    ctx.save(); ctx.translate(cx, base - 260 - lift); ctx.rotate(0.03 * ring * math.sin(t * 47))         # the handset
    setc(ctx, '#CFC6AC'); rrect(ctx, -330, -60, 660, 90, 40); ctx.fill()
    setc(ctx, '#B4AB90'); rrect(ctx, -360, -80, 150, 130, 50); ctx.fill(); rrect(ctx, 210, -80, 150, 130, 50); ctx.fill()
    ctx.restore()
    on = led > 0 and ((t * 2.2) % 1 < 0.55)
    lx, ly = cx + 200, base - 150
    setc(ctx, '#FF3B30' if on else '#3A1210'); circle(ctx, lx, ly, 16); ctx.fill()
    if on:
        glow(ctx, lx, ly, 140, '#FF3B30', 0.6)
        g = cairo.LinearGradient(0, water_y, 0, water_y + 300)
        g.add_color_stop_rgba(0, 1, 0.25, 0.2, 0.3); g.add_color_stop_rgba(1, 1, 0.25, 0.2, 0)
        ctx.rectangle(lx - 24, water_y, 48, 300); ctx.set_source(g); ctx.fill()
    setc(ctx, '#C9D2CF', 0.7); poly(ctx, [(120, water_y + 60), (330, water_y + 40), (360, water_y + 80), (150, water_y + 104)]); ctx.fill()  # floating paper
    ctx.set_line_width(3); setc(ctx, '#7FB8C4', 0.3)
    ctx.move_to(0, water_y)
    for x in range(0, W + 20, 20):
        ctx.line_to(x, water_y + 3 * math.sin(x * 0.02 + t * 2))
    ctx.stroke()


# ---------------------------------------------------------------- Part 6: the camcorder + the tape
LOOKS['tape_boy'] = dict(skin='#D8A47C', hair='#3B2A1E', hairstyle='cap', jacket='#4F6B3A', jacket_dark='#3E552D',
                         pants='#3A3F4A', shoes='#D0D0D0', pack=None, hood=False, glasses=True)
OSD_FONT = 'DejaVu Sans Mono'

def draw_cassette(ctx, x, y, s=1.0, rot=0.0):
    """small black Hi8 tape, centred at (x, y)."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    setc(ctx, '#141414'); rrect(ctx, -95, -60, 190, 120, 10); ctx.fill()
    setc(ctx, '#D8D2C2'); rrect(ctx, -80, -50, 160, 44, 6); ctx.fill()                     # label
    setc(ctx, '#8A8270'); ctx.set_line_width(3)
    for k in range(2):
        ctx.move_to(-66, -36 + k * 14); ctx.line_to(60, -36 + k * 14); ctx.stroke()
    setc(ctx, '#2A2A2A'); rrect(ctx, -60, 4, 120, 40, 8); ctx.fill()                        # window
    for dx in (-30, 30):
        setc(ctx, '#EDEDED'); circle(ctx, dx, 24, 15); ctx.fill()
        setc(ctx, '#3A2A1A'); circle(ctx, dx, 24, 9 if dx < 0 else 13); ctx.fill()           # tape wound on the reels
        setc(ctx, '#EDEDED'); circle(ctx, dx, 24, 4); ctx.fill()
    ctx.restore()

def draw_camcorder(ctx, x, y, s=1.0, rot=0.0, rec=0.0, screen=None, lcd_open=True, tape_up=0.0, wet=0.0, t=0.0):
    """a mid-90s handheld camcorder seen from its left side, (x, y) = body centre, lens pointing right.
    screen(ctx, x0, y0, w, h) draws the flip-out LCD content (clipped); rec 0..1 lights the red tally lamp on the front;
    tape_up 0..1 pops the cassette up out of the top; wet adds drops and a sheen."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    if tape_up > 0:                                                                       # the cassette rising from its bay
        setc(ctx, '#1C1D20'); rrect(ctx, -170, -150 - 40 * tape_up, 220, 60, 8); ctx.fill()
        draw_cassette(ctx, -60, -150 - 70 * tape_up, 0.95)
    setc(ctx, '#232528'); rrect(ctx, -280, -130, 520, 260, 46); ctx.fill()                # body
    setc(ctx, '#2F3236'); rrect(ctx, -270, -124, 500, 90, 40); ctx.fill()                 # top bevel
    setc(ctx, '#1A1B1E'); rrect(ctx, -210, -190, 330, 50, 20); ctx.fill()                 # carry handle
    rrect(ctx, -200, -150, 30, 30, 6); ctx.fill(); rrect(ctx, 80, -150, 30, 30, 6); ctx.fill()
    setc(ctx, '#1A1B1E'); rrect(ctx, -330, -120, 90, 70, 14); ctx.fill()                  # viewfinder (back)
    setc(ctx, '#0A0A0B'); ellipse(ctx, -330, -85, 14, 30); ctx.fill()
    setc(ctx, '#1E2023'); rrect(ctx, 210, -100, 150, 200, 30); ctx.fill()                 # lens barrel
    setc(ctx, '#2C2F33')
    for k in range(5):
        ctx.rectangle(230 + k * 24, -96, 8, 192); ctx.fill()
    setc(ctx, '#0D0E10'); ellipse(ctx, 362, 0, 26, 96); ctx.fill()                         # front glass (edge-on)
    setc(ctx, '#5C7A9A', 0.6); ellipse(ctx, 366, -30, 8, 26); ctx.fill()
    lx, ly = 300, -122                                                                    # red tally lamp on top-front
    setc(ctx, '#FF2A1F' if rec > 0.5 else '#4A1612'); circle(ctx, lx, ly, 12); ctx.fill()
    ctx.restore()
    if rec > 0.5:
        gx = x + s * (lx * math.cos(rot) - ly * math.sin(rot)); gy = y + s * (lx * math.sin(rot) + ly * math.cos(rot))
        glow(ctx, gx, gy, 130 * s, '#FF2A1F', 0.7 * rec)
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    setc(ctx, '#B9B4A8'); text_at(ctx, 'Hi8', 140, 96, 34, '#9A968C', font='Poppins')
    x0, y0, w, h = -235, -88, 330, 210                                                     # flip-out LCD
    if lcd_open:
        setc(ctx, '#151618'); rrect(ctx, x0 - 18, y0 - 18, w + 36, h + 36, 18); ctx.fill()
        setc(ctx, '#05080A'); ctx.rectangle(x0, y0, w, h); ctx.fill()
        if screen:
            ctx.save(); ctx.rectangle(x0, y0, w, h); ctx.clip(); screen(ctx, x0, y0, w, h); ctx.restore()
        setc(ctx, '#FFFFFF', 0.06); poly(ctx, [(x0, y0), (x0 + w * 0.45, y0), (x0 + w * 0.15, y0 + h), (x0, y0 + h)]); ctx.fill()
    else:
        setc(ctx, '#1B1C1F'); rrect(ctx, x0 - 18, y0 - 18, w + 36, h + 36, 18); ctx.fill()
        setc(ctx, '#26282C'); rrect(ctx, x0, y0, w, h, 12); ctx.fill()
        for k, lab in enumerate(('PLAY', 'STOP', 'REW')):                                    # the transport buttons
            setc(ctx, '#3A3D42'); rrect(ctx, x0 + 20 + k * 105, y0 + h - 64, 90, 44, 10); ctx.fill()
            text_at(ctx, lab, x0 + 65 + k * 105, y0 + h - 34, 22, '#8C9096', font='Poppins')
    if wet > 0:
        setc(ctx, '#FFFFFF', 0.12 * wet); rrect(ctx, -250, -120, 440, 22, 11); ctx.fill()
        rng = random.Random(7)
        for k in range(16):
            px, py = rng.uniform(-260, 220), rng.uniform(-120, 120)
            setc(ctx, '#CFEFF6', 0.65 * wet); ellipse(ctx, px, py + (t * 30 * (k % 3)) % 40, 6, 9); ctx.fill()
    ctx.restore()

def camcorder_front(ctx, x, y, s=1.0, rec=0.0, t=0.0):
    """the camcorder from the front, staring straight down its lens; tally lamp top-right."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    setc(ctx, '#1F2124'); rrect(ctx, -260, -220, 520, 440, 70); ctx.fill()
    setc(ctx, '#2B2E32'); rrect(ctx, -250, -212, 500, 120, 60); ctx.fill()
    setc(ctx, '#16171A'); rrect(ctx, -170, -300, 340, 90, 30); ctx.fill()                  # handle on top
    setc(ctx, '#121315'); circle(ctx, 0, 20, 185); ctx.fill()                              # barrel ring
    setc(ctx, '#2A2D31'); ctx.set_line_width(10)
    for r in (175, 150):
        circle(ctx, 0, 20, r); ctx.stroke()
    g = cairo.RadialGradient(-40, -20, 10, 0, 20, 130)                                     # the glass
    g.add_color_stop_rgba(0, 0.25, 0.32, 0.45, 1); g.add_color_stop_rgba(0.6, 0.05, 0.07, 0.1, 1); g.add_color_stop_rgba(1, 0.01, 0.01, 0.02, 1)
    circle(ctx, 0, 20, 130); ctx.set_source(g); ctx.fill()
    setc(ctx, '#7FA0C8', 0.35); ellipse(ctx, -45, -30, 34, 20); ctx.fill()
    setc(ctx, '#FFFFFF', 0.25); circle(ctx, 30, 60, 10); ctx.fill()
    if rec > 0.5:                                                                          # red lamp reflected in the glass
        setc(ctx, '#FF2A1F', 0.35 * rec); circle(ctx, 55, -20, 14); ctx.fill()
    text_at(ctx, 'Hi8', -170, 185, 30, '#8C887E', font='Poppins')
    lx, ly = 190, -150
    setc(ctx, '#FF2A1F' if rec > 0.5 else '#3E1410'); circle(ctx, lx, ly, 20); ctx.fill()
    ctx.restore()
    if rec > 0.5:
        glow(ctx, x + lx * s, y + ly * s, 260 * s, '#FF2A1F', 0.8 * rec)

def draw_bag(ctx, x, y, s=1.0, rot=0.0, t=0.0):
    """a clear plastic zip bag with the camcorder sealed inside, floating (x, y = centre)."""
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    draw_camcorder(ctx, 0, 10, 0.55, lcd_open=False)
    setc(ctx, '#DDEFF2', 0.18); rrect(ctx, -250, -150, 500, 300, 40); ctx.fill()
    ctx.set_line_width(5); setc(ctx, '#EAF7F9', 0.55); rrect(ctx, -250, -150, 500, 300, 40); ctx.stroke()
    setc(ctx, '#D04040', 0.7); ctx.rectangle(-240, -140, 480, 10); ctx.fill()             # zip strip
    ctx.set_line_width(3); setc(ctx, '#FFFFFF', 0.4)                                        # crinkles
    for (a, b, c_, d) in ((-200, -90, -120, -40), (60, -110, 160, -60), (-180, 80, -60, 110), (120, 60, 200, 120)):
        ctx.move_to(a, b); ctx.curve_to(a + 30, b + 30, c_ - 30, d - 20, c_, d); ctx.stroke()
    setc(ctx, '#FFFFFF', 0.3); rrect(ctx, -230, -120, 180, 26, 13); ctx.fill()
    ctx.restore()

def vhs_overlay(ctx, t, date='JUN 14 1996', clock='3:12 AM', label='PLAY', amt=1.0, osd=True, osd_scale=1.0):
    """home-video look over whatever is already drawn: washed tint, scanlines, rolling tracking band, OSD text."""
    setc(ctx, '#3A5A6A', 0.18 * amt); ctx.rectangle(0, 0, W, H); ctx.fill()
    setc(ctx, '#000000', 0.16 * amt)
    for y in range(0, H, 6):
        ctx.rectangle(0, y, W, 2); ctx.fill()
    rng = np.random.default_rng(int(t * 30))
    by = (t * 260) % (H + 300) - 150                                                       # rolling tracking band
    for k in range(10):
        setc(ctx, '#FFFFFF', 0.10 * amt * rng.random()); ctx.rectangle(rng.uniform(-200, W), by + rng.uniform(-40, 40), rng.uniform(200, 900), 3); ctx.fill()
    setc(ctx, '#FFFFFF', 0.05 * amt); ctx.rectangle(0, by - 50, W, 100); ctx.fill()
    for _ in range(int(90 * amt)):                                                         # snow
        setc(ctx, '#FFFFFF' if rng.random() < 0.5 else '#000000', 0.12 * amt)
        ctx.rectangle(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(2, 10), 2); ctx.fill()
    if not osd:
        return
    sc = osd_scale
    ctx.save()
    ctx.select_font_face(OSD_FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    def osd_text(txt, x, y, size, col='#F2F2F2'):
        ctx.set_font_size(size)
        setc(ctx, '#000000', 0.7); ctx.move_to(x + 4, y + 4); ctx.show_text(txt)
        setc(ctx, col); ctx.move_to(x, y); ctx.show_text(txt)
    if label:
        if label == 'PLAY':                                                                # drawn play triangle (no glyphs)
            setc(ctx, '#000000', 0.7); poly(ctx, [(94, 214), (94, 274), (144, 244)]); ctx.fill()
            setc(ctx, '#F2F2F2'); poly(ctx, [(90, 210), (90, 270), (140, 240)]); ctx.fill()
        else:
            setc(ctx, '#FF2A1F'); circle(ctx, 115, 240, 24); ctx.fill()
        osd_text(label, 165, 262, 64)
    osd_text(date, 90, 1790, 58 * sc)
    osd_text(clock, 90, 1866, 58 * sc)
    ctx.restore()

# ---------------------------------------------------------------- Part 7: chalk warnings, the stairwell, the corner
LOOKS['boy_sil'] = dict(SIL, hairstyle='cap')
CHALK = '#F3F0E4'

def chalk_text(ctx, text, x, y, size, rot=0.0, mess=0.0, seed=1, reveal=1.0, a=0.8, col=CHALK, center=False, sag=0.0):
    """kid's chalk handwriting (Patrick Hand), letter by letter: mess 0..1 = crooked letters / wandering baseline,
    sag = baseline drifting down along the line, reveal 0..1 = how much of the line is written so far."""
    rng = random.Random(seed)
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    ctx.select_font_face('Patrick Hand', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL); ctx.set_font_size(size)
    total = ctx.text_extents(text).x_advance
    pen = -total / 2 if center else 0.0
    n = int(round(len(text) * clamp(reveal)))
    for i, ch in enumerate(text[:n]):
        adv = ctx.text_extents(ch).x_advance if ch != ' ' else size * 0.3
        dy = rng.uniform(-1, 1) * mess * size * 0.12 + sag * size * 0.03 * i
        r = rng.uniform(-1, 1) * mess * 0.2
        sc = 1 + rng.uniform(-1, 1) * mess * 0.18
        if ch != ' ':
            for pas in range(3):
                ctx.save(); ctx.translate(pen + rng.uniform(-1.5, 1.5) * size / 60, dy + rng.uniform(-1.5, 1.5) * size / 60)
                ctx.rotate(r); ctx.scale(sc, sc)
                ctx.move_to(0, 0); ctx.text_path(ch)
                setc(ctx, col, a * 0.42); ctx.fill_preserve()
                ctx.set_line_width(size * 0.018); setc(ctx, col, a * 0.25); ctx.stroke()
                ctx.restore()
        pen += adv * sc
    for k in range(int(len(text[:n]) * 1.5)):                                       # chalk dust under the line
        setc(ctx, col, a * 0.25 * rng.random())
        circle(ctx, (-total / 2 if center else 0) + rng.uniform(0, max(1, pen - (-total / 2 if center else 0))),
               rng.uniform(-size * 0.1, size * 0.35), rng.uniform(1, 3.5) * size / 80); ctx.fill()
    ctx.restore()
    return pen

def spot_dark(ctx, x, y, r0, r1, a=0.88):
    """darkness everywhere except a flashlight spot at (x, y)"""
    g = cairo.RadialGradient(x, y, r0, x, y, r1)
    g.add_color_stop_rgba(0, 0.03, 0.025, 0.01, 0.0); g.add_color_stop_rgba(1, 0.03, 0.025, 0.01, a)
    ctx.rectangle(-W, -H, 3 * W, 3 * H); ctx.set_source(g); ctx.fill()

def chalk_wall(ctx, t, rows, flicker=0.0, spot=None, dark=0.0):
    """frontal yellow wall covered in chalk rows [(text, x, y, size, rot, mess, seed, reveal, alpha, sag), ...];
    spot = (x, y, r0, r1, a): the lights are out and only a flashlight circle shows the wall."""
    backrooms_wall(ctx, t, flicker=0.0, stain=True)
    for r in rows:
        txt, x, y, size, rot, mess, seed, rev, al, sag = (tuple(r) + (1.0, 0.8, 0.0))[:10] if len(r) == 7 else r
        chalk_text(ctx, txt, x, y, size, rot, mess, seed, rev, al, sag=sag)
    lv = light_level(t, flicker)
    if spot:
        spot_dark(ctx, *spot)
    elif lv < 0.5 or dark > 0:
        setc(ctx, '#0B0904', max(dark, 0.65 * (lv < 0.5))); ctx.rectangle(-W, -H, 3 * W, 3 * H); ctx.fill()

# chalk on the corridor walls: (side, z0, z1, Y centre, text, seed, mess, rot)
HALL_CHALK = [(-1, 1.3, 2.3, 0.45, "DON'T ANSWER THE VOICE", 1, 0.2, -0.03), (-1, 1.3, 2.3, -0.05, "DON'T ANSWER", 2, 0.25, 0.04),
              (-1, 3.4, 6.1, 0.55, "DON'T ANSWER THE VOICE", 3, 0.2, 0.0), (-1, 3.4, 6.1, 0.05, "DON'T ANSWER THE VOICE", 4, 0.3, -0.05),
              (-1, 3.5, 6.0, -0.4, "DON'T ANSWER THE VOICE", 5, 0.25, 0.03),
              (-1, 7.0, 10.0, 0.4, "DON'T ANSWER THE VOICE", 6, 0.2, 0.0), (-1, 7.0, 10.0, -0.1, "DON'T ANSWER", 7, 0.3, 0.05),
              (1, 1.3, 4.1, 0.5, "DON'T ANSWER THE VOICE", 8, 0.2, 0.02), (1, 1.3, 4.1, 0.0, "DON'T ANSWER THE VOICE", 9, 0.3, -0.04),
              (1, 1.4, 4.0, -0.45, "DON'T ANSWER", 10, 0.25, 0.0),
              (1, 5.2, 7.9, 0.45, "DON'T ANSWER THE VOICE", 11, 0.2, -0.02), (1, 5.2, 7.9, -0.05, "DON'T ANSWER THE VOICE", 12, 0.3, 0.04),
              (1, 8.7, 11.0, 0.3, "DON'T ANSWER THE VOICE", 13, 0.2, 0.0)]
_HALL_CHALK_CACHE = {}

def _chalk_layer(h):
    key = (h.cx, h.cy, h.f)
    if key in _HALL_CHALK_CACHE:
        return _HALL_CHALK_CACHE[key]
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf)
    for (side, z0, z1, yc, txt, seed, mess, rot) in HALL_CHALK:
        TW, TH, Ly = 1600, 220, 0.42
        tex = cairo.ImageSurface(cairo.FORMAT_ARGB32, TW, TH); tc = cairo.Context(tex)
        tc.save(); tc.translate(0, TH / 2); tc.scale(1, 1)
        tc.select_font_face('Patrick Hand'); tc.set_font_size(150)
        wpx = tc.text_extents(txt).x_advance
        tc.translate(TW / 2, 50); tc.scale(min(1.0, (TW - 60) / wpx), 1.0)
        chalk_text(tc, txt, 0, 0, 150, rot, mess, seed, 1.0, 0.9, center=True)
        tc.restore()
        X = XL if side < 0 else XR
        step = 4
        for j in range(0, TW, step):
            u0, u1 = j / TW, (j + step) / TW
            za = z0 + (u0 if side < 0 else 1 - u0) * (z1 - z0)
            zb = z0 + (u1 if side < 0 else 1 - u1) * (z1 - z0)
            xa, xb = h.P(X, 0, za)[0], h.P(X, 0, zb)[0]
            zm = (za + zb) / 2
            ytop = h.P(X, yc + Ly / 2, zm)[1]
            sy = h.f * Ly / TH / zm
            c.save()
            c.rectangle(min(xa, xb) - 0.5, ytop, abs(xb - xa) + 1, TH * sy); c.clip()
            c.translate(min(xa, xb), ytop); c.scale(max(abs(xb - xa), 0.1) / step, sy)
            c.set_source_surface(tex, -j, 0); c.paint()
            c.restore()
    _HALL_CHALK_CACHE[key] = surf
    return surf

def chalk_hall(ctx, t, flicker=0.0, dark=0.0, hall=None, haze=1.0):
    """the yellow corridor with chalk warnings written all along both walls"""
    h = hall or Hall()
    backrooms_hall(ctx, t, hall=h, haze=haze)
    ctx.set_source_surface(_chalk_layer(h), 0, 0); ctx.paint_with_alpha(0.85)
    d = max(dark, (1 - light_level(t, flicker)) * 0.75)
    if d > 0:
        setc(ctx, '#0B0904', d); ctx.rectangle(-W, -H, 3 * W, 3 * H); ctx.fill()
    return h

def underwater_cam(ctx, t, sink=0.0, land=0.0):
    """under the black water of the drowned office: the camcorder sinks, its red light still burning"""
    vgrad(ctx, 0, 0, W, H, '#0C2C33', '#020708')
    for k in range(5):                                                                  # light from the surface
        x0 = 140 + k * 210 + 30 * math.sin(t * 0.7 + k)
        g = cairo.LinearGradient(0, 0, 0, 1500)
        g.add_color_stop_rgba(0, 0.75, 0.9, 0.85, 0.10); g.add_color_stop_rgba(1, 0.75, 0.9, 0.85, 0)
        poly(ctx, [(x0 - 30, 0), (x0 + 30, 0), (x0 + 120, 1500), (x0 - 60, 1500)]); ctx.set_source(g); ctx.fill()
    ctx.set_line_width(3)
    for k in range(6):                                                                  # the rippling surface seen from below
        setc(ctx, '#9FD4D8', 0.12); ctx.move_to(0, 60 + k * 14)
        for x in range(0, W + 40, 40):
            ctx.line_to(x, 60 + k * 14 + 6 * math.sin(x * 0.02 + t * 2 + k))
        ctx.stroke()
    setc(ctx, '#03090A'); ctx.rectangle(0, 1720, W, 200); ctx.fill()                   # the office floor, far below
    for (x, w_) in ((120, 26), (300, 20), (820, 26), (960, 18)):                        # desk + chair legs
        setc(ctx, '#071214'); ctx.rectangle(x, 1250, w_, 480); ctx.fill()
    setc(ctx, '#071214'); ctx.rectangle(60, 1230, 340, 40); ctx.fill(); ctx.rectangle(780, 1300, 260, 34); ctx.fill()
    rng = random.Random(11)
    for k in range(60):                                                                 # drifting particles
        px = (rng.uniform(0, W) + t * 8 * rng.uniform(-1, 1)) % W
        py = (rng.uniform(0, H) - t * 10 * rng.random()) % H
        setc(ctx, '#B8D8D0', 0.15 * rng.random()); circle(ctx, px, py, rng.uniform(1.5, 4)); ctx.fill()
    for (px, py, rr) in ((180, 520, 0.4), (860, 880, -0.6), (420, 1380, 0.9)):         # drowned sheets of paper
        ctx.save(); ctx.translate(px + 10 * math.sin(t * 0.5 + rr), py + 8 * math.sin(t * 0.7 + rr)); ctx.rotate(rr + 0.1 * math.sin(t * 0.6))
        setc(ctx, '#7E9A96', 0.35); ctx.rectangle(-60, -80, 120, 160); ctx.fill(); ctx.restore()
    cy = lerp(420, 1600, sink)
    rot = 0.25 * math.sin(t * 1.1) * (1 - land) + 0.35 * sink
    glow(ctx, 540, cy, 520, '#FF2A1F', 0.32)
    glow(ctx, 540, 1700, 600, '#FF2A1F', 0.12 + 0.15 * sink)
    draw_camcorder(ctx, 540, cy, 0.85, rot=rot, rec=1.0, lcd_open=False, wet=0.0, t=t)
    for k in range(14):                                                                 # bubbles streaming up
        ph = (t * 0.6 + k / 14) % 1
        bx = 560 + 60 * math.sin(k * 2.1 + t * 2) + (k % 3 - 1) * 30
        by = cy - 120 - ph * 900
        ctx.set_line_width(3); setc(ctx, '#CFEFF0', 0.5 * (1 - ph)); circle(ctx, bx, by, 6 + 10 * (k % 4) / 3); ctx.stroke()
    if land > 0:                                                                        # silt puff on landing
        for k in range(10):
            setc(ctx, '#3E5A58', 0.25 * (1 - land) + 0.1); ellipse(ctx, 540 + (k - 5) * 70 * land, 1660 - 20 * math.sin(k), 90 * land + 20, 40 * land + 10); ctx.fill()

ST_X0, ST_Y0, ST_RUN, ST_RISE = -120, 1820, 96, 74       # stairwell: first nosing, step size

def stair_y(x):
    """walking line up the stairs (smooth, through the middle of the steps)"""
    return ST_Y0 - ST_RISE * (x - ST_X0) / ST_RUN

def stairwell(ctx, t, water_y=1660, flicker=0.0):
    """side section of a concrete stairwell rising out of the black water toward a yellow doorway (top right)"""
    vgrad(ctx, 0, 0, W, H, '#4A4632', '#1E1D16')
    glow(ctx, 980, 260, 700, '#FFF0B0', 0.35 * light_level(t, flicker))
    setc(ctx, '#3A3727', 0.6)                                                              # block wall joints
    for y in range(0, H, 110):
        ctx.rectangle(0, y, W, 4); ctx.fill()
        off = 0 if (y // 110) % 2 == 0 else 120
        for x in range(off, W, 240):
            ctx.rectangle(x, y, 4, 110); ctx.fill()
    setc(ctx, '#D9C468'); ctx.rectangle(860, 60, 240, 300); ctx.fill()                   # doorway to the yellow halls
    glow(ctx, 980, 210, 360, '#FFF6C8', 0.5)
    setc(ctx, '#2A2820'); ctx.rectangle(840, 40, 20, 330); ctx.fill()
    steps = []
    x, y = ST_X0, ST_Y0
    while x < W + 200:
        steps.append((x, y)); x += ST_RUN; y -= ST_RISE
    setc(ctx, '#2C2A21')                                                                   # stair mass
    pts = [(ST_X0, H + 50)]
    for (sx, sy) in steps:
        pts += [(sx, sy), (sx + ST_RUN, sy)]
    pts += [(steps[-1][0] + ST_RUN, H + 50)]
    poly(ctx, pts); ctx.fill()
    for (sx, sy) in steps:
        setc(ctx, '#6E6A52'); ctx.rectangle(sx, sy, ST_RUN, 8); ctx.fill()                 # worn nosings
        setc(ctx, '#3C3A2D'); ctx.rectangle(sx, sy + 8, ST_RUN, ST_RISE - 8); ctx.fill()
    ctx.set_line_width(10); setc(ctx, '#7C6A3A')                                           # handrail
    ctx.move_to(ST_X0, ST_Y0 - 300); ctx.line_to(W + 200, stair_y(W + 200) - 300); ctx.stroke()
    ctx.set_line_width(6)
    for x in range(ST_X0 + 40, W + 100, ST_RUN * 2):
        ctx.move_to(x, stair_y(x) - 300); ctx.line_to(x, stair_y(x) + ST_RISE * 0.3); ctx.stroke()
    g = cairo.LinearGradient(0, water_y, 0, H)                                             # the black water at the bottom
    g.add_color_stop_rgba(0, 0.03, 0.09, 0.1, 0.96); g.add_color_stop_rgba(1, 0.01, 0.02, 0.02, 1)
    ctx.rectangle(0, water_y, W, H - water_y); ctx.set_source(g); ctx.fill()
    ctx.set_line_width(4); setc(ctx, '#9FD4D8', 0.35)
    ctx.move_to(0, water_y)
    for x in range(0, W + 30, 30):
        ctx.line_to(x, water_y + 4 * math.sin(x * 0.03 + t * 2))
    ctx.stroke()
    glow(ctx, 260, 1840, 300, '#FF2A1F', 0.18 + 0.06 * math.sin(t * 3))                    # the camera's red light, deep down

def draw_chalk_stick(ctx, x, y, s=1.0, ang=0.0):
    """a short stick of white chalk lying on its side at (x, y), rolled by ang (radians)"""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    setc(ctx, '#000000', 0.25); ellipse(ctx, 6, 24, 80, 10); ctx.fill()
    setc(ctx, '#ECE8DA'); rrect(ctx, -70, -18, 140, 36, 16); ctx.fill()
    setc(ctx, '#FFFFFF', 0.7); ctx.rectangle(-60, -12 + 8 * math.sin(ang), 120, 6); ctx.fill()       # turning highlight
    setc(ctx, '#C9C4B2'); ellipse(ctx, 68, 0, 9, 18); ctx.fill()
    setc(ctx, '#BDB8A6', 0.8)
    for k in range(3):                                                                     # rolling marks
        xx = -50 + ((ang * 30 + k * 45) % 120)
        ctx.rectangle(xx, -16, 3, 32); ctx.fill()
    ctx.restore()

def hall_corner(ctx, t, shadow=0.0, step=0.0, flicker=0.0, dark=0.0, light=1.0, h=None):
    """the corridor ends: a wall at ZC, the passage turns right just before it. A flashlight glow comes from around
    the corner and the shadow of a small boy in a cap stretches out across the floor. step 0..1 = it comes closer."""
    h = h or Hall()
    ZC, ZO = 5.0, 3.1
    chalk_hall(ctx, t, hall=h, haze=0.4)
    a, b = h.P(XL, YC, ZC), h.P(XR, YF, ZC)                                                # end wall
    vgrad(ctx, a[0], a[1], b[0] - a[0], b[1] - a[1], '#CDB75B', '#B9A24C')
    setc(ctx, '#8F7B30', 0.22); ctx.set_line_width(2)
    for xx in range(int(a[0]), int(b[0]), 18):
        ctx.move_to(xx, a[1]); ctx.line_to(xx, b[1]); ctx.stroke()
    setc(ctx, '#9C8638'); ctx.rectangle(a[0], b[1] - 9, b[0] - a[0], 9); ctx.fill()
    chalk_text(ctx, "DON'T", (a[0] + b[0]) / 2 - 60, (a[1] + b[1]) / 2 - 20, 40, -0.05, 0.4, 21, a=0.8)
    chalk_text(ctx, "ANSWER", (a[0] + b[0]) / 2 - 70, (a[1] + b[1]) / 2 + 22, 40, 0.06, 0.5, 22, a=0.8)
    # floor + ceiling between the opening and the end wall were already drawn; now the opening in the right wall
    fl = light * (0.8 + 0.2 * math.sin(t * 9) * math.sin(t * 5.3))
    pa = [h.P(XR, YF, ZO), h.P(XR, YC, ZO), h.P(XR, YC, ZC), h.P(XR, YF, ZC)]
    setc(ctx, '#2A2412'); poly(ctx, pa); ctx.fill()
    g = cairo.LinearGradient(pa[0][0], 0, pa[2][0], 0)                                     # torchlight inside the passage
    g.add_color_stop_rgba(0, 1, 0.93, 0.72, 0.25 * fl); g.add_color_stop_rgba(1, 1, 0.95, 0.78, 0.85 * fl)
    poly(ctx, pa); ctx.set_source(g); ctx.fill()
    setc(ctx, '#A38F3C'); h.quad(ctx, [(XR, YF, ZO), (XR, YC, ZO), (XR, YC, ZO + 0.1), (XR, YF, ZO + 0.1)]); ctx.fill()
    sp = [h.P(XR, YF, ZO + 0.1), h.P(XR, YF, ZC - 0.05), h.P(XR - 2.3, YF, ZC - 0.6), h.P(XR - 2.4, YF, ZO - 0.4)]
    g = cairo.LinearGradient(sp[0][0], 0, sp[3][0], 0)                                     # spilling across the floor
    g.add_color_stop_rgba(0, 1, 0.96, 0.8, 0.7 * fl); g.add_color_stop_rgba(1, 1, 0.96, 0.8, 0)
    poly(ctx, sp); ctx.set_source(g); ctx.fill()
    glow(ctx, *h.P(XR, 0.0, (ZO + ZC) / 2), 160, '#FFF0C0', 0.35 * fl)
    ew = b[0] - a[0]; eh = b[1] - a[1]
    g = cairo.RadialGradient(b[0], b[1] - eh * 0.4, 5, b[0], b[1] - eh * 0.4, ew * 0.7)        # torchlight on the end wall
    g.add_color_stop_rgba(0, 1, 0.95, 0.75, 0.55 * fl); g.add_color_stop_rgba(1, 1, 0.95, 0.75, 0)
    ctx.rectangle(a[0], a[1], ew, eh); ctx.set_source(g); ctx.fill()
    if shadow > 0:                                                                         # a small boy's shadow, in a cap
        sx = b[0] - ew * (0.24 + 0.08 * step)
        s = eh / 560 * (0.85 + 0.12 * step)
        ctx.save(); ctx.rectangle(a[0], a[1], ew, eh); ctx.clip()
        ctx.translate(sx, b[1] - 4); ctx.transform(cairo.Matrix(1, 0, -0.22, 1, 0, 0))
        ctx.push_group()
        p = default_pose(); p.update(arm_f=0.1, arm_b=0.1, tilt=0.35 * step)
        for dx in (-3, 0, 3):
            draw_character(ctx, dx, 0, s, 'boy_sil', p, facing=0)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(0.55 * shadow)
        ctx.restore()
    d = max(dark, (1 - light_level(t, flicker)) * 0.7)
    if d > 0:
        setc(ctx, '#0B0904', d); ctx.rectangle(-W, -H, 3 * W, 3 * H); ctx.fill()
    return h
