"""Sets, cast and props for the Backrooms series (cinematic 2.5D, same engine as Lockdown).

Cast: leo_b (12, big brother, narrator), max (7, little brother, carries Rex the toy dinosaur).
Sets: living_room (+ draw_couch), backrooms_hall (one-point perspective corridor), backrooms_wall
(frontal wall: optional hole back home, crayon drawing), walkie_close.
"""
import math, random, cairo
from engine import *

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

def backrooms_hall(ctx, t, flicker=0.0, end_light=0.0, hall=None, dark=0.0, haze=1.0):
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
    for i, lz in enumerate(LIGHTS_Z):
        li = light_level(t, flicker, i)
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
