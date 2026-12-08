"""Sets, cast and props for the Last Train (metro) series (cinematic 2.5D, same engine as Lockdown/Backrooms).

Cast: you_m (the viewer stand-in, red hoodie, no backpack), draw_seated (any look sitting on a bench, front or
profile; legs drawn here), draw_passenger (The Passengers: faceless dark riders, head bowed -> lifted, glowing eyes).
Sets: Car + car_interior (one-point perspective down a subway car; the next car shows through the end-door window),
bench_wall (elevation of one bench under a black window; reflection layer optional), train_tunnel (exterior side
view, the lit train racing through the black tunnel), led_sign (amber dot-matrix destination sign),
ceiling_speaker, metro_phone (lock screen with 'No Service').
"""
import math, random
import numpy as np
import cairo
from engine import *
from engine import _darken
import lock_sets  # noqa: F401  (registers the Lockdown looks used for ordinary riders)

LOOKS['you_m'] = dict(LOOKS['you'], pack=None)
NOLEG = (0.0, 0.0, 0.0, 0.0)

SEAT = '#2F5B8A'
SEAT_D = '#24486E'
PANEL = '#C7CDC4'
PANEL_D = '#A9B0A8'
FLOOR = '#4F555B'
CHROME = '#B7C1C8'
GLASS = '#05070A'
AMBER = '#FFB21E'
SIGN_RED = '#FF3326'

def light_level(t, flicker, i=0):
    """1 = on, low = off, for light i under a flicker amount 0..1"""
    if flicker <= 0:
        return 1.0
    v = math.sin(t * 37 + i * 1.7) + math.sin(t * 53.1 + i * 2.3) + math.sin(t * 11.3 + i)
    return 1.0 if v > 1.6 * flicker - 0.3 else 0.18

def shade(ctx, a, col='#000000'):
    if a > 0:
        setc(ctx, col, a); ctx.rectangle(-W, -H, W * 3, H * 3); ctx.fill()

# ---------------------------------------------------------------- figures
def seated_legs(ctx, x, seat_y, s, look, facing, spread=1.0):
    """legs of a seated figure. Returns the floor y under the feet."""
    pants, shoes = look['pants'], look['shoes']
    if facing == 0:
        tw = 128 * s
        for side in (-1, 1):
            hx = x + side * tw * 0.22
            kx, ky = x + side * tw * 0.27 * spread, seat_y + 30 * s
            setc(ctx, pants); ellipse(ctx, (hx + kx) / 2, seat_y + 12 * s, 26 * s, 30 * s); ctx.fill()
            thick_line(ctx, (kx, ky), (kx + side * 6 * s, ky + 100 * s), 36 * s, pants)
            setc(ctx, _darken(pants, 1.25)); ellipse(ctx, kx, ky - 4 * s, 22 * s, 16 * s); ctx.fill()     # knees toward us
            setc(ctx, shoes); ellipse(ctx, kx + side * 8 * s, ky + 106 * s, 24 * s, 13 * s); ctx.fill()
        return seat_y + 30 * s + 115 * s
    d = facing
    hip = (x, seat_y)
    for k, front in ((-8, False), (8, True)):
        col = pants if front else _darken(pants, 0.8)
        hx = x + d * k * s * 0.4
        knee = (hx + d * 92 * s, seat_y + 6 * s)
        foot = (knee[0] + d * 10 * s, knee[1] + 96 * s)
        thick_line(ctx, (hx, seat_y), knee, 40 * s, col)
        thick_line(ctx, knee, foot, 36 * s, col)
        setc(ctx, shoes if front else _darken(shoes, 0.8))
        ellipse(ctx, foot[0] + d * 12 * s, foot[1] + 6 * s, 30 * s, 13 * s); ctx.fill()
    return seat_y + 6 * s + 96 * s + 16 * s

def draw_seated(ctx, x, seat_y, s, look, pose=None, facing=0, spread=1.0):
    """a character sitting with the hips on seat_y. Arms/head come from draw_character (legs hidden)."""
    if isinstance(look, str):
        look = LOOKS[look]
    seated_legs(ctx, x, seat_y, s, look, facing, spread)
    lk = dict(look, pants=NOLEG, shoes=NOLEG)
    p = default_pose()
    p.update(arm_f=0.45, elbow_f=-1.0 if facing == 0 else 0.9, arm_b=0.45, elbow_b=-1.0 if facing == 0 else 0.9)
    if facing == 0:
        p.update(arm_f=0.25, elbow_f=0.55, arm_b=0.25, elbow_b=0.55)
    if pose:
        p.update(pose)
    return draw_character(ctx, x, seat_y + 190 * s - 14 * s, s, lk, p, facing=facing)

PASSENGER_COLS = ['#1C2128', '#20252C', '#191D23', '#23272E', '#1E2329']

def draw_passenger(ctx, x, seat_y, s, facing=0, lift=0.0, col='#1C2128', eyes=0.0, kind=0, eye_col='#EEF6FF'):
    """The Passengers: still, faceless riders. lift 0 = head bowed on the chest, 1 = head up looking at you.
    kind varies the silhouette (0 plain, 1 hood, 2 hat, 3 long hair). eyes 0..1 = pale eyes open (only when lifted)."""
    dk = _darken(col, 0.8)
    # legs
    if facing == 0:
        tw = 128 * s
        for side in (-1, 1):
            kx = x + side * tw * 0.26
            setc(ctx, dk); ellipse(ctx, x + side * tw * 0.24, seat_y + 12 * s, 26 * s, 30 * s); ctx.fill()
            thick_line(ctx, (kx, seat_y + 30 * s), (kx, seat_y + 130 * s), 34 * s, dk)
            setc(ctx, '#0E1014'); ellipse(ctx, kx + side * 6 * s, seat_y + 135 * s, 22 * s, 12 * s); ctx.fill()
    else:
        d = facing
        knee = (x + d * 92 * s, seat_y + 6 * s)
        thick_line(ctx, (x, seat_y), knee, 40 * s, dk)
        thick_line(ctx, knee, (knee[0] + d * 6 * s, knee[1] + 96 * s), 34 * s, dk)
        setc(ctx, '#0E1014'); ellipse(ctx, knee[0] + d * 18 * s, knee[1] + 102 * s, 28 * s, 12 * s); ctx.fill()
    # torso (hunched forward when the head is down)
    hunch = (1 - lift)
    top = seat_y - 200 * s
    tw = 132 * s
    ctx.save()
    if facing == 0:
        setc(ctx, col)
        poly(ctx, [(x - tw * 0.5, seat_y + 10 * s), (x - tw * 0.52, top + 40 * s + 16 * s * hunch),
                   (x - tw * 0.3, top + 6 * s + 14 * s * hunch), (x + tw * 0.3, top + 6 * s + 14 * s * hunch),
                   (x + tw * 0.52, top + 40 * s + 16 * s * hunch), (x + tw * 0.5, seat_y + 10 * s)])
        ctx.fill()
        # arms resting in the lap
        for side in (-1, 1):
            sh = (x + side * tw * 0.45, top + 46 * s)
            el = (x + side * tw * 0.55, seat_y - 40 * s)
            hd = (x + side * tw * 0.18, seat_y + 8 * s)
            thick_line(ctx, sh, el, 34 * s, dk); thick_line(ctx, el, hd, 30 * s, dk)
            setc(ctx, '#2A2E34'); circle(ctx, hd[0], hd[1], 15 * s); ctx.fill()
        hx = x
        hy = lerp(top + 34 * s, top - 62 * s, ease(lift))
    else:
        d = facing
        ctx.translate(x, seat_y); ctx.rotate(d * 0.22 * hunch); ctx.translate(-x, -seat_y)
        setc(ctx, col); rrect(ctx, x - tw / 2, top, tw, 212 * s, 42 * s); ctx.fill()
        sh = (x + d * 10 * s, top + 40 * s)
        el = (x + d * 50 * s, seat_y - 30 * s)
        hd = (x + d * 100 * s, seat_y - 4 * s)
        thick_line(ctx, sh, el, 34 * s, dk); thick_line(ctx, el, hd, 30 * s, dk)
        hx = x + d * lerp(52, 8, ease(lift)) * s
        hy = lerp(top + 30 * s, top - 60 * s, ease(lift))
    ctx.restore()
    if facing != 0:
        # undo the hunch rotation for the head position
        a = facing * 0.22 * hunch
        dx, dy = hx - x, hy - seat_y
        hx, hy = x + dx * math.cos(a) - dy * math.sin(a), seat_y + dx * math.sin(a) + dy * math.cos(a)
    R = 66 * s
    hair = '#0C0E11'
    if kind == 3:                                                   # long hair hangs past the shoulders
        setc(ctx, hair); rrect(ctx, hx - R * 1.0, hy - R * 0.4, R * 2.0, R * 2.1, R * 0.6); ctx.fill()
    setc(ctx, _darken(col, 1.15) if lift > 0.5 else hair)
    ellipse(ctx, hx, hy, R * 0.92, R); ctx.fill()
    if lift < 0.6:                                                  # bowed: we see the crown of the head
        setc(ctx, hair, 1.0 - lift)
        ellipse(ctx, hx, hy - R * 0.1 * (1 - lift), R * 0.95, R * (0.95 - 0.3 * lift)); ctx.fill()
    else:                                                           # face turned to us: a blank pale-grey face
        setc(ctx, '#3B4048'); ellipse(ctx, hx, hy + R * 0.08, R * 0.8, R * 0.86); ctx.fill()
        setc(ctx, hair); ellipse(ctx, hx, hy - R * 0.62, R * 0.95, R * 0.42); ctx.fill()
    if kind == 1:                                                   # hood
        setc(ctx, col); ctx.set_line_width(R * 0.32); ellipse(ctx, hx, hy - R * 0.05, R * 1.02, R * 1.08); ctx.stroke()
    elif kind == 2:                                                 # cap
        setc(ctx, '#121418'); ellipse(ctx, hx, hy - R * 0.62, R * 0.98, R * 0.44); ctx.fill()
        rrect(ctx, hx - R * 0.95, hy - R * 0.62, R * 1.9, R * 0.18, R * 0.08); ctx.fill()
    if eyes > 0 and lift > 0.6:
        for ex in (hx - R * 0.33, hx + R * 0.33):
            glow(ctx, ex, hy + R * 0.02, R * 0.9, eye_col, 0.45 * eyes)
            setc(ctx, eye_col, eyes); ellipse(ctx, ex, hy + R * 0.02, R * 0.15, R * 0.2 * eyes); ctx.fill()
    return (hx, hy)

# ---------------------------------------------------------------- one-point perspective subway car
YF, YC = -1.25, 0.95          # floor / ceiling (m, camera eye = 0)
XW = 1.45                     # side walls
XS = 0.98                     # bench front edge
YS = -0.8                     # bench seat top
YW0, YW1 = -0.25, 0.55        # window bottom / top
ZE = 17.5                     # end wall
DOORS = (5.0, 12.5)           # side-door centres
BENCHES = ((0.3, 4.3), (5.7, 11.8), (13.2, 17.4))
POLES = (4.35, 5.65, 11.85, 13.15)

class Car:
    def __init__(self, cx=540, cy=900, f=1050, cz=0.0, camx=0.0, camy=0.0):
        self.cx, self.cy, self.f, self.cz, self.camx, self.camy = cx, cy, f, cz, camx, camy
    def P(self, X, Y, Z):
        z = max(0.05, Z - self.cz)
        return (self.cx + self.f * (X - self.camx) / z, self.cy - self.f * (Y - self.camy) / z)
    def quad(self, ctx, pts3):
        poly(ctx, [self.P(*p) for p in pts3])
    def scale(self, Z):
        """engine units per pixel for a figure standing/sitting at depth Z"""
        return 0.0030 * self.f / max(0.05, Z - self.cz)
    def near(self, Z):
        return max(Z, self.cz + 0.35)

def _seg(car, z0, z1):
    return car.near(z0), car.near(z1)

def car_interior(ctx, t, car=None, flicker=0.0, zoff=0.0, depth=0, dark=0.0, next_fn=None, passengers=(),
                 tunnel=True, end_door_glow=0.0, sign=None):
    """the subway car seen down the aisle. zoff shifts the whole car in Z (the next car = zoff ZE + 0.9).
    next_fn(ctx, t, car) draws extra figures inside the next car (seen through the end-door window).
    passengers = [(X, Z, facing, lift, eyes, kind)] drawn seated on the benches (dark riders)."""
    car = car or Car()
    lv = light_level(t, flicker)
    def Pz(X, Y, Z):
        return car.P(X, Y, Z + zoff)
    def quad(pts):
        poly(ctx, [Pz(*p) for p in pts])
    def nz(z):
        return max(z + zoff, car.cz + 0.35) - zoff
    if depth == 0:
        vgrad(ctx, 0, 0, W, H, '#0B0E12', '#07090C')
    # --- end wall + end door
    quad([(-XW, YF, ZE), (XW, YF, ZE), (XW, YC, ZE), (-XW, YC, ZE)]); setc(ctx, PANEL_D); ctx.fill()
    quad([(-0.42, YF, ZE), (0.42, YF, ZE), (0.42, 0.62, ZE), (-0.42, 0.62, ZE)]); setc(ctx, '#8E979C'); ctx.fill()
    win = [(-0.26, -0.15, ZE), (0.26, -0.15, ZE), (0.26, 0.48, ZE), (-0.26, 0.48, ZE)]
    if depth == 0:
        ctx.save(); quad(win); ctx.clip()
        setc(ctx, '#020304'); ctx.paint()
        car_interior(ctx, t, car, flicker=flicker, zoff=zoff + ZE + 0.9, depth=1, next_fn=next_fn, tunnel=tunnel)
        if next_fn:
            next_fn(ctx, t, car, zoff + ZE + 0.9)
        ctx.restore()
    else:
        quad(win); setc(ctx, '#020304'); ctx.fill()
    quad(win); setc(ctx, '#5E676C'); ctx.set_line_width(max(1.5, car.f * 0.025 / max(0.3, ZE + zoff - car.cz))); ctx.stroke()
    if end_door_glow > 0:
        x0, y0 = Pz(0, 0.15, ZE); glow(ctx, x0, y0, 300, '#BFD6FF', end_door_glow)
    # sign above the end door
    if depth == 0:
        quad([(-0.55, 0.68, ZE), (0.55, 0.68, ZE), (0.55, 0.88, ZE), (-0.55, 0.88, ZE)]); setc(ctx, '#15171A'); ctx.fill()
        if sign:
            a, b = Pz(-0.5, 0.86, ZE), Pz(0.5, 0.70, ZE)
            led_text(ctx, sign[0], a[0], a[1], b[0] - a[0], (b[1] - a[1]) * 0.5, AMBER, t=t)
            if len(sign) > 1 and sign[1]:
                led_text(ctx, sign[1], a[0], a[1] + (b[1] - a[1]) * 0.5, b[0] - a[0], (b[1] - a[1]) * 0.5, SIGN_RED, t=t)
    # --- ceiling (with the cove where it meets the walls)
    for side in (-1, 1):
        quad([(side * XW, 0.62, nz(0)), (side * XW, 0.62, ZE), (side * 1.05, YC, ZE), (side * 1.05, YC, nz(0))])
        setc(ctx, '#B9C0B8'); ctx.fill()
    quad([(-1.05, YC, nz(0)), (1.05, YC, nz(0)), (1.05, YC, ZE), (-1.05, YC, ZE)]); setc(ctx, '#C6CCC3'); ctx.fill()
    for side in (-1, 1):                                            # fluorescent strips
        for k in range(8):
            z0, z1 = 0.6 + k * 2.15, 0.6 + k * 2.15 + 1.8
            if z1 + zoff < car.cz + 0.35:
                continue
            lk = light_level(t, flicker, k + (3 if side > 0 else 0)) if flicker > 0 else 1.0
            quad([(side * 0.32, YC, nz(z0)), (side * 0.62, YC, nz(z0)), (side * 0.62, YC, nz(z1)), (side * 0.32, YC, nz(z1))])
            setc(ctx, '#F2FFF0' if lk > 0.5 else '#5E625C'); ctx.fill()
    # --- floor
    g = cairo.LinearGradient(0, Pz(0, YF, ZE)[1], 0, H)
    g.add_color_stop_rgba(0, *hexc('#5A6066')); g.add_color_stop_rgba(1, *hexc('#40454A'))
    quad([(-XW, YF, nz(0)), (XW, YF, nz(0)), (XW, YF, ZE), (-XW, YF, ZE)]); ctx.set_source(g); ctx.fill()
    for k in range(0, 18):                                          # floor seams
        z = k * 1.0 + 0.5
        if z + zoff < car.cz + 0.4:
            continue
        a, b = Pz(-XW, YF, z), Pz(XW, YF, z)
        setc(ctx, '#3A3F44', 0.5); ctx.set_line_width(1.5); ctx.move_to(*a); ctx.line_to(*b); ctx.stroke()
    # --- side walls, windows, doors, benches (far to near)
    for side in (-1, 1):
        X = side * XW
        quad([(X, YF, nz(0)), (X, YF, ZE), (X, 0.62, ZE), (X, 0.62, nz(0))]); setc(ctx, PANEL); ctx.fill()
        for (b0, b1) in reversed(BENCHES):
            # windows above the bench, two per bench
            n = 2 if b1 - b0 > 5 else 1
            for k in range(n):
                w0 = b0 + (b1 - b0) * k / n + 0.25; w1 = b0 + (b1 - b0) * (k + 1) / n - 0.25
                if w1 + zoff < car.cz + 0.4:
                    continue
                pts = [(X, YW0, nz(w0)), (X, YW0, nz(w1)), (X, YW1, nz(w1)), (X, YW1, nz(w0))]
                quad(pts); setc(ctx, '#7E878C'); ctx.set_line_width(max(2, car.f * 0.05 / max(0.4, w0 + zoff - car.cz))); ctx.stroke_preserve()
                setc(ctx, GLASS); ctx.fill()
                if tunnel:
                    ctx.save(); quad(pts); ctx.clip()
                    for j in range(6):                              # tunnel lamps sliding past outside
                        zz = ((j * 3.1 - t * 14.0) % 18.6) + w0 - 2
                        if w0 - 0.2 < zz < w1 + 1.5:
                            p0 = Pz(X + side * 0.9, 0.12, max(zz, car.cz - zoff + 0.4)); p1 = Pz(X + side * 0.9, 0.12, max(zz + 1.4, car.cz - zoff + 0.45))
                            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
                            lw = max(2, car.f * 0.05 / max(0.4, zz + zoff - car.cz))
                            setc(ctx, '#FFE9B8', 0.85 * (1 - dark)); ctx.set_line_width(lw)
                            ctx.move_to(*p0); ctx.line_to(*p1); ctx.stroke()
                            glow(ctx, p0[0], p0[1], lw * 5, '#FFD98A', 0.35)
                    ctx.restore()
            # bench: top, front face, end partitions
            z0, z1 = nz(b0), nz(b1)
            if b1 + zoff < car.cz + 0.36:
                continue
            quad([(X, YS + 0.05, z0), (X, YS + 0.05, z1), (X, YW0 - 0.05, z1), (X, YW0 - 0.05, z0)]); setc(ctx, SEAT_D); ctx.fill()
            quad([(X, YS, z0), (X, YS, z1), (side * XS, YS, z1), (side * XS, YS, z0)]); setc(ctx, SEAT); ctx.fill()
            quad([(side * XS, YS, z0), (side * XS, YS, z1), (side * XS, YF + 0.1, z1), (side * XS, YF + 0.1, z0)]); setc(ctx, '#3A4148'); ctx.fill()
            for zz in (b1, b0):
                if zz + zoff < car.cz + 0.36:
                    continue
                quad([(X, YF, zz), (side * (XS - 0.05), YF, zz), (side * (XS - 0.05), YS + 0.55, zz), (X, YS + 0.55, zz)])
                setc(ctx, '#6F7C84', 0.6); ctx.fill_preserve(); setc(ctx, CHROME, 0.7); ctx.set_line_width(2); ctx.stroke()
        # doors
        for dz in reversed(DOORS):
            if dz + 0.65 + zoff < car.cz + 0.4:
                continue
            for k in (-1, 1):
                d0, d1 = nz(dz + (0 if k > 0 else -0.65)), nz(dz + (0.65 if k > 0 else 0))
                quad([(X, YF, d0), (X, YF, d1), (X, 0.6, d1), (X, 0.6, d0)]); setc(ctx, '#9AA2A6'); ctx.fill_preserve()
                setc(ctx, '#6E777C'); ctx.set_line_width(2); ctx.stroke()
                w0, w1 = nz(dz + (0.12 if k > 0 else -0.5)), nz(dz + (0.5 if k > 0 else -0.12))
                quad([(X, -0.2, w0), (X, -0.2, w1), (X, 0.45, w1), (X, 0.45, w0)]); setc(ctx, GLASS); ctx.fill()
            a, b = Pz(X, YF, nz(dz)), Pz(X, 0.6, nz(dz))
            setc(ctx, '#2A2F33'); ctx.set_line_width(3); ctx.move_to(*a); ctx.line_to(*b); ctx.stroke()
    # passengers on the benches (sorted far to near)
    for (X, Z, fc, lift, eyes, kind) in sorted(passengers, key=lambda p: -p[1]):
        if Z + zoff < car.cz + 0.8:
            continue
        sx, sy = Pz(X, YS + 0.02, Z)
        s = car.scale(Z + zoff)
        draw_passenger(ctx, sx, sy, s, facing=fc, lift=lift, eyes=eyes, kind=kind,
                       col=PASSENGER_COLS[int(abs(Z * 7)) % len(PASSENGER_COLS)])
    # poles + grab bars
    for side in (-1, 1):
        for pz in reversed(POLES):
            if pz + zoff < car.cz + 0.45:
                continue
            a, b = Pz(side * 0.86, YF, pz), Pz(side * 0.86, YC, pz)
            wdt = max(2, car.f * 0.045 / (pz + zoff - car.cz))
            ctx.set_line_cap(cairo.LINE_CAP_BUTT)
            setc(ctx, '#7F8A90'); ctx.set_line_width(wdt); ctx.move_to(*a); ctx.line_to(*b); ctx.stroke()
            setc(ctx, '#EEF3F6'); ctx.set_line_width(wdt * 0.3); ctx.move_to(a[0] - wdt * 0.15, a[1]); ctx.line_to(b[0] - wdt * 0.15, b[1]); ctx.stroke()
        z0 = max(0.0, car.cz - zoff + 1.2)
        a, b = Pz(side * 0.86, 0.72, z0), Pz(side * 0.86, 0.72, ZE)
        setc(ctx, CHROME); ctx.set_line_width(max(2, car.f * 0.025 / max(0.4, z0 + zoff - car.cz)))
        ctx.move_to(*a); ctx.line_to(*b); ctx.stroke()
    if depth == 0:
        # fluorescent haze + the lights' flicker
        x0, y0 = Pz(0, YC, 6)
        glow(ctx, x0, y0 - 50, 900, '#F4FFF0', 0.10 * lv)
        g = cairo.LinearGradient(0, 0, 0, H)                        # 3 AM: dim, cold, darker toward the floor
        g.add_color_stop_rgba(0, 0.02, 0.06, 0.08, 0.15); g.add_color_stop_rgba(0.5, 0.02, 0.06, 0.08, 0.22)
        g.add_color_stop_rgba(1, 0.0, 0.02, 0.04, 0.55)
        ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()
        if lv < 0.5:
            shade(ctx, 0.62)
        shade(ctx, dark)
    else:
        shade(ctx, 0.25 + (0.5 if lv < 0.5 else 0))

# ---------------------------------------------------------------- elevation: one bench under a black window
BW_SEAT = 1262          # seat top y in bench_wall
BW_WIN = (110, 400, 970, 1010)

def tunnel_streaks(ctx, t, x0, y0, x1, y1, speed=2600, a=0.75, seed=3):
    """lamps in the tunnel wall streaking past a window (right to left)"""
    rng = random.Random(seed)
    span = (x1 - x0) + 1400
    for k in range(5):
        yy = y0 + (y1 - y0) * (0.25 + 0.5 * rng.random())
        off = rng.random() * span
        x = x1 + 300 - ((t * speed + off) % span)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        g = cairo.LinearGradient(x, 0, x + 520, 0)
        g.add_color_stop_rgba(0, 1, 0.92, 0.72, a); g.add_color_stop_rgba(1, 1, 0.92, 0.72, 0)
        ctx.set_source(g); ctx.set_line_width(10); ctx.move_to(x, yy); ctx.line_to(x + 520, yy); ctx.stroke()
        glow(ctx, x, yy, 70, '#FFE2A0', a * 0.5)
    # cables along the tunnel wall, barely visible
    for k, yy in enumerate((y0 + 90, y0 + 120, y1 - 70)):
        setc(ctx, '#151A20', 0.8); ctx.set_line_width(5); ctx.move_to(x0, yy); ctx.line_to(x1, yy + 3); ctx.stroke()

_REFL = {}

def bench_wall(ctx, t, flicker=0.0, streaks=1.0, reflection=None, refl_a=0.5, poles=True, ads=True, glass_tint=0.0):
    """flat elevation: ceiling cove + light, wall panel, black window, blue bench, floor.
    reflection(ctx, t) draws what the glass mirrors (it is composited translucent, blue-tinted, into the window)."""
    lv = light_level(t, flicker)
    vgrad(ctx, -200, -200, W + 400, 520, '#DADFD7', '#C5CBC2')
    setc(ctx, '#FFFFF2' if lv > 0.5 else '#6A6E68'); rrect(ctx, -200, 70, W + 400, 34, 10); ctx.fill()
    if lv > 0.5:
        glow(ctx, 540, 90, 900, '#F6FFF0', 0.18)
    setc(ctx, PANEL); ctx.rectangle(-200, 260, W + 400, BW_SEAT - 260); ctx.fill()
    setc(ctx, '#B7BEB5'); ctx.rectangle(-200, 260, W + 400, 8); ctx.fill()
    if ads:                                                         # blank ad frames above the window
        for x in (40, 400, 760):
            setc(ctx, '#2E3640'); rrect(ctx, x, 150, 300, 90, 6); ctx.fill()
            setc(ctx, '#5C7A99'); rrect(ctx, x + 12, 162, 120, 66, 4); ctx.fill()
            setc(ctx, '#8E9DAD'); rrect(ctx, x + 150, 175, 130, 12, 4); ctx.fill(); rrect(ctx, x + 150, 200, 90, 10, 4); ctx.fill()
    x0, y0, x1, y1 = BW_WIN
    setc(ctx, '#7D868B'); rrect(ctx, x0 - 26, y0 - 26, x1 - x0 + 52, y1 - y0 + 52, 48); ctx.fill()
    setc(ctx, GLASS); rrect(ctx, x0, y0, x1 - x0, y1 - y0, 34); ctx.fill()
    ctx.save(); rrect(ctx, x0, y0, x1 - x0, y1 - y0, 34); ctx.clip()
    if streaks > 0:
        tunnel_streaks(ctx, t, x0, y0, x1, y1, a=0.7 * streaks)
    if reflection:
        rs = _REFL.get('s')
        if rs is None:
            rs = _REFL['s'] = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        rc = cairo.Context(rs)
        rc.save(); rc.set_operator(cairo.OPERATOR_CLEAR); rc.paint(); rc.restore()
        reflection(rc, t)
        rc.set_operator(cairo.OPERATOR_ATOP); setc(rc, '#6FA0D0', 0.28); rc.paint()
        ctx.set_source_surface(rs, 0, 0); ctx.paint_with_alpha(refl_a)
    g = cairo.LinearGradient(x0, y0, x1, y1)                       # glass sheen
    g.add_color_stop_rgba(0, 1, 1, 1, 0.06); g.add_color_stop_rgba(0.45, 1, 1, 1, 0.0); g.add_color_stop_rgba(0.5, 1, 1, 1, 0.05)
    g.add_color_stop_rgba(0.56, 1, 1, 1, 0.0)
    ctx.rectangle(x0, y0, x1 - x0, y1 - y0); ctx.set_source(g); ctx.fill()
    ctx.restore()
    # bench
    setc(ctx, SEAT_D); rrect(ctx, -200, 1020, W + 400, BW_SEAT - 1010, 20); ctx.fill()
    setc(ctx, SEAT); ctx.rectangle(-200, 1030, W + 400, 14); ctx.fill()
    for x in range(-60, W + 200, 230):                              # individual seat shells
        setc(ctx, '#1F3F60', 0.6); ctx.rectangle(x, 1030, 6, BW_SEAT - 1030); ctx.fill()
    setc(ctx, SEAT); rrect(ctx, -200, BW_SEAT - 10, W + 400, 50, 14); ctx.fill()
    setc(ctx, '#3A4148'); ctx.rectangle(-200, BW_SEAT + 38, W + 400, 170); ctx.fill()
    g = cairo.LinearGradient(0, BW_SEAT + 208, 0, H + 200)
    g.add_color_stop_rgba(0, *hexc('#5A6066')); g.add_color_stop_rgba(1, *hexc('#3E4348'))
    ctx.rectangle(-200, BW_SEAT + 208, W + 400, H); ctx.set_source(g); ctx.fill()
    setc(ctx, '#2A2E33', 0.6); ctx.rectangle(-200, BW_SEAT + 208, W + 400, 6); ctx.fill()
    if poles:
        draw_pole(ctx, -40, -200, H + 200, 34)
        draw_pole(ctx, 1120, -200, H + 200, 34)
    setc(ctx, CHROME); ctx.set_line_width(22); ctx.move_to(-200, 300); ctx.line_to(W + 200, 300); ctx.stroke()
    if lv < 0.5:
        shade(ctx, 0.6)

def draw_pole(ctx, x, y0, y1, w):
    g = cairo.LinearGradient(x - w / 2, 0, x + w / 2, 0)
    g.add_color_stop_rgba(0, *hexc('#6F7A80')); g.add_color_stop_rgba(0.35, *hexc('#F2F6F8'))
    g.add_color_stop_rgba(0.6, *hexc('#A9B4BA')); g.add_color_stop_rgba(1, *hexc('#5E686E'))
    ctx.rectangle(x - w / 2, y0, w, y1 - y0); ctx.set_source(g); ctx.fill()

# ---------------------------------------------------------------- exterior: the train in the tunnel
def train_tunnel(ctx, t, speed=1.0, inside=None, car_x=-80):
    """side view: black tunnel, lamps whipping past, one lit subway car (camera tracks with it).
    inside(ctx, t, x0, y0, wwin, hwin, k) draws into window k (k = 0..3)."""
    vgrad(ctx, -200, -200, W + 400, H + 400, '#07090C', '#0C0F13')
    off = (t * 2200 * speed) % 600
    for k in range(-1, 4):                                          # tunnel ribs + lamps sweeping right->left
        x = W - off + k * 600 - 600
        setc(ctx, '#11151A'); ctx.rectangle(x, -200, 90, H + 400); ctx.fill()
        glow(ctx, x + 45, 640, 260, '#FFD690', 0.35)
        setc(ctx, '#FFE9B8'); rrect(ctx, x + 25, 625, 40, 30, 8); ctx.fill()
    for yy in (520, 560, 1500, 1530):                               # cables
        setc(ctx, '#1A1F25'); ctx.set_line_width(8); ctx.move_to(-200, yy); ctx.line_to(W + 200, yy); ctx.stroke()
    # the car
    y0, y1 = 800, 1360
    vgrad(ctx, car_x, y0, 1500, y1 - y0, '#9EA7AD', '#6A7378')
    setc(ctx, '#C23B32'); ctx.rectangle(car_x, y0 + 330, 1500, 26); ctx.fill()
    setc(ctx, '#4C5458'); ctx.rectangle(car_x, y1 - 30, 1500, 30); ctx.fill()
    for k in range(4):
        wx = car_x + 90 + k * 300
        setc(ctx, '#EAF6E6'); rrect(ctx, wx, y0 + 60, 210, 200, 22); ctx.fill()
        if inside:
            ctx.save(); rrect(ctx, wx, y0 + 60, 210, 200, 22); ctx.clip(); inside(ctx, t, wx, y0 + 60, 210, 200, k); ctx.restore()
        glow(ctx, wx + 105, y0 + 160, 260, '#E8FFE0', 0.12)
    setc(ctx, '#2A2F33'); ctx.rectangle(car_x + 1290, y0 + 40, 8, y1 - y0 - 80); ctx.fill()
    for k in range(3):                                              # wheels/bogie under the car
        setc(ctx, '#15181B'); circle(ctx, car_x + 200 + k * 420, y1 + 40, 60); ctx.fill()
    setc(ctx, '#1A1D20'); ctx.rectangle(-200, y1 + 90, W + 400, 40); ctx.fill()
    rng = np.random.default_rng(int(t * 30) % 7)                    # sparks from the rails now and then
    if (t * 3) % 1 < 0.25:
        for _ in range(12):
            sx = car_x + 200 + rng.uniform(-60, 60); sy = y1 + 95
            setc(ctx, '#FFD27A', 0.8); ctx.set_line_width(3)
            ctx.move_to(sx, sy); ctx.line_to(sx + rng.uniform(40, 140), sy + rng.uniform(-40, 10)); ctx.stroke()

# ---------------------------------------------------------------- the destination sign (amber dot matrix)
_GLYPHS = {}
def _text_grid(text, rows=9):
    key = (text, rows)
    if key in _GLYPHS:
        return _GLYPHS[key]
    s = cairo.ImageSurface(cairo.FORMAT_A8, 400, 16)
    c = cairo.Context(s)
    fo = cairo.FontOptions(); fo.set_antialias(cairo.ANTIALIAS_NONE); c.set_font_options(fo)
    c.select_font_face('DejaVu Sans Mono', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(11.5)
    c.move_to(1, 11); c.show_text(text)
    s.flush()
    a = np.ndarray((16, s.get_stride()), dtype=np.uint8, buffer=s.get_data())[:, :400] > 100
    ys = np.where(a.any(1))[0]; xs = np.where(a.any(0))[0]
    if len(xs) == 0:
        g = np.zeros((rows, 1), bool)
    else:
        g = a[ys[0]:ys[-1] + 1, :xs[-1] + 2]
    _GLYPHS[key] = g
    return g

def led_text(ctx, text, x, y, w, h, col, t=0.0, glitch=0.0, reveal=1.0, seed=0, center=True):
    """draws text as lit dots inside the box (x, y, w, h). reveal wipes it on column by column."""
    g = _text_grid(text)
    rows, cols = g.shape
    pitch = min(h / (rows + 1), w / (cols + 2))
    ox = x + (w - cols * pitch) / 2 if center else x + pitch
    oy = y + (h - rows * pitch) / 2
    rng = np.random.default_rng(seed + int(t * 20))
    ncol = int(cols * reveal)
    for r in range(rows):
        for cidx in range(cols):
            on = g[r, cidx] and cidx < ncol
            if glitch > 0 and rng.random() < glitch * 0.25:
                on = not on
            px, py = ox + (cidx + 0.5) * pitch, oy + (r + 0.5) * pitch
            if on:
                setc(ctx, col); circle(ctx, px, py, pitch * 0.42); ctx.fill()
            elif pitch > 6:
                setc(ctx, '#2A1C08' if col == AMBER else '#2A0A08'); circle(ctx, px, py, pitch * 0.36); ctx.fill()

def led_sign(ctx, t, line1='NEXT STOP: HOME', line2='', col2=SIGN_RED, glitch=0.0, reveal2=1.0, flick=1.0,
             x=60, y=640, w=960, h=420):
    """close-up of the sign housing above the end door (screen coordinates)"""
    setc(ctx, '#B3BAB2'); ctx.rectangle(-300, -300, W + 600, H + 600); ctx.fill()
    vgrad(ctx, -300, -300, W + 600, y + 120, '#DCE1D9', '#B9C0B7')
    setc(ctx, '#2A2E33'); rrect(ctx, x - 30, y - 30, w + 60, h + 60, 26); ctx.fill()
    setc(ctx, '#0B0C0E'); rrect(ctx, x, y, w, h, 14); ctx.fill()
    pad = 30
    if flick > 0.5:
        led_text(ctx, line1, x + pad, y + pad, w - 2 * pad, (h - 2 * pad) / 2, AMBER, t=t, glitch=glitch, seed=1)
        if line2:
            led_text(ctx, line2, x + pad, y + pad + (h - 2 * pad) / 2, w - 2 * pad, (h - 2 * pad) / 2, col2, t=t,
                     glitch=glitch, reveal=reveal2, seed=2)
        glow(ctx, x + w / 2, y + h / 2, 700, AMBER if not line2 else '#FF5A30', 0.12)
    g = cairo.LinearGradient(x, y, x + w, y + h)
    g.add_color_stop_rgba(0, 1, 1, 1, 0.07); g.add_color_stop_rgba(0.4, 1, 1, 1, 0.0)
    rrect(ctx, x, y, w, h, 14); ctx.set_source(g); ctx.fill()
    # top of the end door below the sign
    setc(ctx, '#8E979C'); ctx.rectangle(x + 120, y + h + 90, w - 240, H); ctx.fill()
    setc(ctx, '#020304'); rrect(ctx, x + 250, y + h + 200, w - 500, H, 18); ctx.fill()

# ---------------------------------------------------------------- ceiling speaker (the Conductor)
def ceiling_speaker(ctx, t, talk=0.0, flicker=0.0):
    lv = light_level(t, flicker)
    vgrad(ctx, -300, -300, W + 600, H + 600, '#D6DBD3', '#B4BBB2')
    for x in (-60, 1140):
        setc(ctx, '#FFFFF2' if lv > 0.5 else '#6A6E68'); rrect(ctx, x - 70, -300, 140, H + 600, 30); ctx.fill()
        if lv > 0.5:
            glow(ctx, x, 960, 800, '#F4FFF0', 0.25)
    setc(ctx, '#9BA39B'); ctx.set_line_width(3)
    for y in range(-300, H + 300, 380):
        ctx.move_to(-300, y); ctx.line_to(W + 300, y); ctx.stroke()
    cx, cy = 540, 960
    setc(ctx, '#8C948C'); circle(ctx, cx, cy, 300); ctx.fill()
    setc(ctx, '#2C3034'); circle(ctx, cx, cy, 262); ctx.fill()
    pulse = 1 + 0.025 * talk * abs(math.sin(t * 31))
    setc(ctx, '#0F1113')
    for r in range(-8, 9):
        for c in range(-8, 9):
            px, py = cx + c * 30, cy + r * 30
            if (px - cx) ** 2 + (py - cy) ** 2 < 240 ** 2:
                circle(ctx, cx + (px - cx) * pulse, cy + (py - cy) * pulse, 9); ctx.fill()
    if talk > 0:
        glow(ctx, cx, cy, 420, '#FF4A3A', 0.12 * talk * (0.5 + 0.5 * abs(math.sin(t * 9))))
    if lv < 0.5:
        shade(ctx, 0.6)

# ---------------------------------------------------------------- phone with no signal
def metro_phone(ctx, t, time_str='3:17', date_str='Wednesday, December 2', shake=0.0, wake=1.0, hl=0.0):
    from lock_sets import phone_lock, phone_frame
    phone_lock(ctx, t, time_str=time_str, date_str=date_str, notes=(), wake=wake)
    px, py, pw, ph = 150, 210, 780, 1560
    ctx.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(34)
    setc(ctx, '#FFFFFF', 0.95 * wake); ctx.move_to(px + 70, py + 80); ctx.show_text('No Service')
    if hl > 0:
        ext = ctx.text_extents('No Service')
        setc(ctx, '#FF3B30', hl); ctx.set_line_width(5)
        rrect(ctx, px + 55, py + 42, ext.x_advance + 32, 54, 14); ctx.stroke()
    for k in range(4):                                              # empty signal bars
        setc(ctx, '#FFFFFF', 0.35 * wake); rrect(ctx, px + pw - 250 + k * 16, py + 78 - 10 - k * 6, 10, 10 + k * 6, 2); ctx.fill()
    setc(ctx, '#FFFFFF', 0.9 * wake); ctx.set_line_width(3); rrect(ctx, px + pw - 160, py + 52, 64, 30, 8); ctx.stroke()
    setc(ctx, '#FFFFFF', 0.9 * wake); rrect(ctx, px + pw - 155, py + 57, 22, 20, 4); ctx.fill()
    rrect(ctx, px + pw - 93, py + 61, 6, 12, 2); ctx.fill()

# ---------------------------------------------------------------- Part 3: the first stop
TILE = '#E4E6DC'
TILE_D = '#C9CCC0'
STRIPE = '#1E5A4C'
PL_FLOOR = '#6B6E6E'
SAFETY = '#E8C132'
LOOKS['kid_sil'] = dict(skin='#0E1013', hair='#0E1013', hairstyle='short', jacket='#0E1013', jacket_dark='#0E1013',
                        pants='#0E1013', shoes='#0E1013', pack=None, hood=False, silhouette=True)
_SCRAMBLE = 'ABCDEFGHIJKLMNOPRSTUVWYZ'

def scramble_text(t, n=7, rate=9.0, seed=0):
    """letters that never hold still: each slot re-rolls on its own clock (every viewer reads their own name)"""
    out = []
    for i in range(n):
        k = int(t * rate * (0.7 + 0.13 * ((i * 7 + seed) % 5)) + i * 3.3)
        out.append(_SCRAMBLE[(k * 7919 + i * 104729 + seed * 31) % len(_SCRAMBLE)])
    return ''.join(out)

def station_sign(ctx, t, x, y, w, h, rate=9.0, a=1.0, glow_a=0.15, n=7):
    """enamel station name panel: black with a white border, letters scrambling"""
    setc(ctx, '#0D0F10', a); rrect(ctx, x, y, w, h, h * 0.12); ctx.fill()
    setc(ctx, '#F2F2EC', a); ctx.set_line_width(max(2, h * 0.04)); rrect(ctx, x + h * 0.07, y + h * 0.07, w - h * 0.14, h - h * 0.14, h * 0.09); ctx.stroke()
    txt = scramble_text(t, n, rate)
    ctx.save()
    ctx.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    fs = h * 0.5
    ctx.set_font_size(fs)
    # fixed-pitch slots so the word doesn't jitter in width
    pitch = (w - h * 0.5) / n
    for i, ch in enumerate(txt):
        ext = ctx.text_extents(ch)
        cx = x + h * 0.25 + pitch * (i + 0.5)
        jit = 3 * math.sin(t * 40 + i * 2.1) * (h / 180)
        setc(ctx, '#F4F4EE', a); ctx.move_to(cx - ext.x_advance / 2, y + h * 0.5 + fs * 0.36 + jit); ctx.show_text(ch)
    ctx.restore()
    if glow_a > 0:
        glow(ctx, x + w / 2, y + h / 2, w * 0.7, '#FFFFFF', glow_a * a)

def kid_shoe(ctx, x, y, s, wet=1.0, t=0.0):
    """a child's red sneaker in profile, toe pointing right; (x, y) = middle of the sole on the floor. s=1 -> 230 px long"""
    if wet > 0:                                                     # the puddle it stands in
        setc(ctx, '#2A2F33', 0.55 * wet); ellipse(ctx, x + 10 * s, y + 6 * s, 175 * s, 26 * s); ctx.fill()
        setc(ctx, '#9FB7C4', 0.25 * wet); ellipse(ctx, x + 40 * s, y + 2 * s, 70 * s, 6 * s); ctx.fill()
        setc(ctx, '#C23B32', 0.18 * wet); ellipse(ctx, x, y + 12 * s, 90 * s, 9 * s); ctx.fill()   # its red, mirrored
    L = 115 * s
    # sole
    setc(ctx, '#ECEAE2'); rrect(ctx, x - L, y - 22 * s, 2 * L, 24 * s, 11 * s); ctx.fill()
    setc(ctx, '#BDBBB2'); ctx.rectangle(x - L + 6 * s, y - 6 * s, 2 * L - 12 * s, 5 * s); ctx.fill()
    # upper
    setc(ctx, '#C9302B')
    ctx.move_to(x - L + 4 * s, y - 20 * s)
    ctx.curve_to(x - L - 4 * s, y - 70 * s, x - L + 10 * s, y - 112 * s, x - L + 40 * s, y - 112 * s)   # heel counter
    ctx.line_to(x - 25 * s, y - 108 * s)                                                               # collar
    ctx.curve_to(x + 5 * s, y - 96 * s, x + 35 * s, y - 72 * s, x + 70 * s, y - 62 * s)                # tongue/laces line
    ctx.curve_to(x + 105 * s, y - 52 * s, x + L + 6 * s, y - 40 * s, x + L - 2 * s, y - 20 * s)         # toe
    ctx.close_path(); ctx.fill()
    setc(ctx, '#9E2420'); ellipse(ctx, x - L + 40 * s, y - 104 * s, 34 * s, 9 * s); ctx.fill()        # opening (empty)
    setc(ctx, '#2A1012'); ellipse(ctx, x - L + 42 * s, y - 104 * s, 26 * s, 6 * s); ctx.fill()
    setc(ctx, '#ECEAE2'); ctx.move_to(x + 62 * s, y - 22 * s)                                          # toe cap
    ctx.curve_to(x + 90 * s, y - 40 * s, x + L - 4 * s, y - 36 * s, x + L - 2 * s, y - 20 * s); ctx.close_path(); ctx.fill()
    setc(ctx, '#F4F2EA'); ctx.set_line_width(5 * s); ctx.set_line_cap(cairo.LINE_CAP_ROUND)            # laces
    for k in range(4):
        u = k / 3
        lx, ly = lerp(x - 18 * s, x + 52 * s, u), lerp(y - 100 * s, y - 66 * s, u)
        ctx.move_to(lx - 10 * s, ly - 6 * s); ctx.line_to(lx + 12 * s, ly + 8 * s); ctx.stroke()
    setc(ctx, '#F4F2EA', 0.9); ctx.set_line_width(6 * s)                                                # side swoosh-free stripe
    ctx.move_to(x - 60 * s, y - 40 * s); ctx.curve_to(x - 20 * s, y - 46 * s, x + 20 * s, y - 58 * s, x + 50 * s, y - 70 * s); ctx.stroke()
    if wet > 0:                                                     # wet shine + a drip falling off the toe
        setc(ctx, '#FFFFFF', 0.35 * wet); ellipse(ctx, x - 45 * s, y - 80 * s, 22 * s, 6 * s); ctx.fill()
        ellipse(ctx, x + 85 * s, y - 44 * s, 14 * s, 4 * s); ctx.fill()
        ph = (t * 0.9) % 1.0
        setc(ctx, '#BFD6E2', 0.7 * wet * (1 - ph)); circle(ctx, x + L - 6 * s, y - 18 * s + ph * 26 * s, 4.5 * s); ctx.fill()

def kid_figure(ctx, x, fy, s, eyes=0.0, sway_t=0.0):
    """a small dark child-shape at the edge of the light, one red sneaker on (its right foot), the other foot bare"""
    p = default_pose(); p.update(arm_f=0.05, elbow_f=0.05, arm_b=0.05, elbow_b=0.05, look=(0, 0), tilt=0.06 * math.sin(sway_t * 0.7))
    draw_character(ctx, x, fy, s, 'kid_sil', p, facing=0)
    tw = 128 * s
    fx = x - tw * 0.22                                              # its right foot = our left
    setc(ctx, '#C9302B'); ellipse(ctx, fx, fy + 6 * s, 26 * s, 14 * s); ctx.fill()
    setc(ctx, '#ECEAE2'); ctx.rectangle(fx - 26 * s, fy + 12 * s, 52 * s, 6 * s); ctx.fill()
    if eyes > 0:
        hx, hy = x, fy - 190 * s - 200 * s - 62 * s
        for ex in (hx - 22 * s, hx + 22 * s):
            glow(ctx, ex, hy, 50 * s, '#EEF6FF', 0.35 * eyes)
            setc(ctx, '#EEF6FF', eyes); ellipse(ctx, ex, hy, 8 * s, 10 * s * eyes); ctx.fill()

def platform_wall(ctx, t, x_off=0.0, sign_rate=9.0, sign=True, shoe=None, dark=0.0, lights_out=0.0, kid=None,
                  flicker=0.0, shoe_t=None):
    """elevation of the station seen straight out of the side door: tiled wall, green stripes, the name sign,
    grey platform with the yellow edge strip, black track pit at the bottom.
    x_off scrolls the station sideways (arriving). shoe = (x, s) on the floor; lights_out 0..1 kills the lamps
    from the right end leftward (the dark end); kid = (x, s, eyes) stands where the light gives out."""
    lv = light_level(t, flicker)
    setc(ctx, '#0B0D0F'); ctx.rectangle(-W, -H, W * 3, H * 3); ctx.fill()
    # ceiling
    vgrad(ctx, -400, -300, W + 800, 620, '#1A1E20', '#2B3032')
    # tiles
    ty0, ty1 = 300, 1250
    vgrad(ctx, -400, ty0, W + 800, ty1 - ty0, TILE, '#CFD2C6')
    tw_, th_ = 64, 32
    ctx.set_line_width(2)
    setc(ctx, TILE_D)
    for r in range(int((ty1 - ty0) / th_) + 1):
        yy = ty0 + r * th_
        ctx.move_to(-400, yy); ctx.line_to(W + 400, yy)
        sh = (x_off % tw_) + (tw_ / 2 if r % 2 else 0)
        xx = -400 - sh
        while xx < W + 400:
            ctx.move_to(xx, yy); ctx.line_to(xx, yy + th_); xx += tw_
    ctx.stroke()
    g = cairo.LinearGradient(0, ty0, 0, ty1)                        # grime toward the floor
    g.add_color_stop_rgba(0, 0, 0, 0, 0.0); g.add_color_stop_rgba(0.7, 0.1, 0.09, 0.05, 0.12); g.add_color_stop_rgba(1, 0.12, 0.1, 0.05, 0.35)
    ctx.rectangle(-400, ty0, W + 800, ty1 - ty0); ctx.set_source(g); ctx.fill()
    for yy, hh in ((470, 34), (1120, 46)):
        setc(ctx, STRIPE); ctx.rectangle(-400, yy, W + 800, hh); ctx.fill()
        setc(ctx, '#2C7563'); ctx.rectangle(-400, yy, W + 800, 5); ctx.fill()
    # name signs repeat every 1400 px along the wall
    if sign:
        per = 1400
        base = 540 - (x_off % per)
        for k in (-1, 0, 1, 2):
            sx = base + k * per
            if -900 < sx < W + 900:
                station_sign(ctx, t, sx - 380, 620, 760, 190, rate=sign_rate, glow_a=0.08)
    # a bench against the wall + a bin
    bx = 920 - (x_off % 1400)
    for k in (-1, 0, 1):
        xx = bx + k * 1400
        setc(ctx, '#5A3B26'); rrect(ctx, xx - 170, 1180, 340, 26, 8); ctx.fill()
        setc(ctx, '#3D2819'); ctx.rectangle(xx - 150, 1206, 14, 70); ctx.fill(); ctx.rectangle(xx + 136, 1206, 14, 70); ctx.fill()
        setc(ctx, '#2C3236'); rrect(ctx, xx - 520, 1150, 90, 130, 10); ctx.fill()
    # floor
    vgrad(ctx, -400, 1250, W + 800, 430, '#5E6262', '#787C7B')
    setc(ctx, '#4E5252', 0.6); ctx.rectangle(-400, 1250, W + 800, 10); ctx.fill()
    setc(ctx, SAFETY); ctx.rectangle(-400, 1600, W + 800, 58); ctx.fill()
    setc(ctx, '#B89820'); 
    for xx in range(-400 - int(x_off % 22), W + 400, 22):          # tactile bumps
        circle(ctx, xx, 1615, 4); circle(ctx, xx + 11, 1640, 4)
    ctx.fill()
    setc(ctx, '#D7D7D0'); ctx.rectangle(-400, 1658, W + 800, 22); ctx.fill()
    setc(ctx, '#050607'); ctx.rectangle(-400, 1680, W + 800, H); ctx.fill()
    # lamps hanging from the ceiling (each one can be out)
    for k in range(-1, 5):
        lx = 160 + k * 380 - (x_off % 380)
        off = lights_out > 0 and lx > lerp(W + 300, 120, lights_out)
        on = (not off) and lv > 0.5
        setc(ctx, '#F4FFF0' if on else '#3A3E3C'); rrect(ctx, lx - 120, 250, 240, 22, 8); ctx.fill()
        if on:
            glow(ctx, lx, 280, 520, '#F2FFEE', 0.14)
    if shoe:
        sx, ss = shoe
        kid_shoe(ctx, sx - x_off, 1480, ss, t=t if shoe_t is None else shoe_t)
    # cold light falloff + dark end
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgba(0, 0.0, 0.03, 0.05, 0.25); g.add_color_stop_rgba(0.6, 0.0, 0.03, 0.05, 0.12); g.add_color_stop_rgba(1, 0, 0, 0, 0.4)
    ctx.rectangle(-W, -H, W * 3, H * 3); ctx.set_source(g); ctx.fill()
    if lights_out > 0:
        xd = lerp(W + 500, 160, lights_out)
        g = cairo.LinearGradient(xd - 420, 0, xd + 120, 0)
        g.add_color_stop_rgba(0, 0, 0, 0, 0.0); g.add_color_stop_rgba(1, 0.0, 0.0, 0.01, 0.97)
        ctx.rectangle(xd - 420, -H, W * 3, H * 3); ctx.set_source(g); ctx.fill()
    if kid:
        kx, ks, ke = kid
        kid_figure(ctx, kx, 1500, ks, eyes=ke, sway_t=t)
    if lv < 0.5:
        shade(ctx, 0.6)
    shade(ctx, dark)

DOOR_X0, DOOR_X1, DOOR_Y0, DOOR_Y1 = 230, 850, 300, 1740

def side_doors(ctx, t, k=0.0, behind=None, flicker=0.0, warn=0.0):
    """inside the car, facing the side doors. k 0..1 slides the two leaves into the wall; behind(ctx, t) draws what is
    outside (it shows through the leaf windows when closed, through the opening when open). warn 0..1 = door lamp blinks."""
    lv = light_level(t, flicker)
    if behind:
        ctx.save(); ctx.rectangle(DOOR_X0, DOOR_Y0, DOOR_X1 - DOOR_X0, DOOR_Y1 - DOOR_Y0); ctx.clip()
        behind(ctx, t); ctx.restore()
    else:
        setc(ctx, GLASS); ctx.rectangle(DOOR_X0, DOOR_Y0, DOOR_X1 - DOOR_X0, DOOR_Y1 - DOOR_Y0); ctx.fill()
    # car wall with the door hole
    ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    ctx.rectangle(-400, -400, W + 800, H + 800); ctx.rectangle(DOOR_X0, DOOR_Y0, DOOR_X1 - DOOR_X0, DOOR_Y1 - DOOR_Y0)
    setc(ctx, PANEL); ctx.fill()
    ctx.set_fill_rule(cairo.FILL_RULE_WINDING)
    vgrad(ctx, -400, -400, W + 800, 560, '#C9CFC6', '#B9C0B8')
    setc(ctx, '#FFFFF2' if lv > 0.5 else '#6A6E68'); rrect(ctx, -400, 40, W + 800, 30, 10); ctx.fill()
    for x in (-40, 1120):
        draw_pole(ctx, x, -400, H + 400, 34)
    setc(ctx, '#7D868B'); ctx.set_line_width(26); ctx.rectangle(DOOR_X0 - 13, DOOR_Y0 - 13, DOOR_X1 - DOOR_X0 + 26, DOOR_Y1 - DOOR_Y0 + 13); ctx.stroke()
    # leaves
    half = (DOOR_X1 - DOOR_X0) / 2
    off = ease(k) * (half - 20)
    ctx.save(); ctx.rectangle(DOOR_X0, DOOR_Y0, DOOR_X1 - DOOR_X0, DOOR_Y1 - DOOR_Y0); ctx.clip()
    for side in (-1, 1):
        x0 = (DOOR_X0 - off) if side < 0 else (DOOR_X0 + half + off)
        wx0, wx1 = x0 + 50, x0 + half - 50
        ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
        ctx.rectangle(x0, DOOR_Y0, half, DOOR_Y1 - DOOR_Y0); rrect(ctx, wx0, DOOR_Y0 + 120, wx1 - wx0, 640, 26)
        setc(ctx, '#9AA2A6'); ctx.fill()
        ctx.set_fill_rule(cairo.FILL_RULE_WINDING)
        setc(ctx, GLASS, 0.45); rrect(ctx, wx0, DOOR_Y0 + 120, wx1 - wx0, 640, 26); ctx.fill()
        setc(ctx, '#6E777C'); ctx.set_line_width(8); rrect(ctx, wx0, DOOR_Y0 + 120, wx1 - wx0, 640, 26); ctx.stroke()
        ex = x0 + half - 10 if side < 0 else x0 + 10                  # black rubber edge
        setc(ctx, '#1C1F22'); ctx.rectangle(ex - 10, DOOR_Y0, 20, DOOR_Y1 - DOOR_Y0); ctx.fill()
        setc(ctx, '#C23B32'); rrect(ctx, x0 + half * 0.25, DOOR_Y0 + 840, half * 0.5, 36, 10); ctx.fill()   # "keep clear" strip
    ctx.restore()
    # threshold + car floor
    setc(ctx, '#2E3236'); ctx.rectangle(-400, DOOR_Y1, W + 800, H); ctx.fill()
    setc(ctx, '#9AA0A3'); ctx.rectangle(DOOR_X0 - 20, DOOR_Y1, DOOR_X1 - DOOR_X0 + 40, 26); ctx.fill()
    setc(ctx, SAFETY); ctx.rectangle(DOOR_X0 - 20, DOOR_Y1 + 26, DOOR_X1 - DOOR_X0 + 40, 14); ctx.fill()
    # door lamp above
    lit = warn > 0 and (t * 3.0) % 1 < 0.5
    setc(ctx, '#3A1210'); rrect(ctx, 490, 200, 100, 46, 12); ctx.fill()
    if lit:
        setc(ctx, '#FF4A3A'); rrect(ctx, 498, 206, 84, 34, 9); ctx.fill(); glow(ctx, 540, 223, 260, '#FF4A3A', 0.35 * warn)
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgba(0, 0.02, 0.06, 0.08, 0.12); g.add_color_stop_rgba(1, 0.0, 0.02, 0.04, 0.5)
    ctx.rectangle(-W, -H, W * 3, H * 3); ctx.set_source(g); ctx.fill()
    if lv < 0.5:
        shade(ctx, 0.6)

# ---------------------------------------------------------------- Part 4: the night guard
LOOKS['guard'] = dict(skin='#B98563', hair='#2A2420', hairstyle='short', jacket='#26324A', jacket_dark='#1B2436',
                      pants='#1F2738', shoes='#121417', pack=None, hood=False)
GUARD_GOLD = '#D9B44A'
GUARD_HEAD = dict(LOOKS['guard'], pants=NOLEG, shoes=NOLEG)

def _shield(ctx, x, y, r):
    poly(ctx, [(x - r, y - r * 0.9), (x + r, y - r * 0.9), (x + r * 0.95, y + r * 0.2), (x, y + r * 1.1), (x - r * 0.95, y + r * 0.2)])

def guard_cap(ctx, hx, hy, R, top=0.0):
    """peaked security cap on a head centred at (hx, hy), radius R (front view). top=1: seen from above (head bowed)."""
    ctx.save(); ctx.translate(hx, hy)
    if top > 0.5:
        setc(ctx, '#1E2940'); ellipse(ctx, 0, -R * 0.1, R * 1.02, R * 0.92); ctx.fill()
        setc(ctx, '#26324A'); ellipse(ctx, 0, -R * 0.18, R * 0.8, R * 0.66); ctx.fill()
        setc(ctx, '#0B0E14'); ellipse(ctx, 0, R * 0.72, R * 0.8, R * 0.26); ctx.fill()        # visor tipped down
        ctx.restore(); return
    setc(ctx, '#1E2940'); ellipse(ctx, 0, -R * 0.92, R * 1.1, R * 0.4); ctx.fill()
    setc(ctx, '#26324A'); rrect(ctx, -R * 0.97, -R * 0.94, R * 1.94, R * 0.36, R * 0.12); ctx.fill()
    setc(ctx, '#11161F'); ctx.rectangle(-R * 0.97, -R * 0.66, R * 1.94, R * 0.13); ctx.fill()
    setc(ctx, '#0B0E14')
    ctx.move_to(-R * 1.0, -R * 0.55); ctx.curve_to(-R * 0.6, -R * 0.38, R * 0.6, -R * 0.38, R * 1.0, -R * 0.55)
    ctx.line_to(R * 0.95, -R * 0.6); ctx.line_to(-R * 0.95, -R * 0.6); ctx.close_path(); ctx.fill()
    setc(ctx, GUARD_GOLD); _shield(ctx, 0, -R * 0.8, R * 0.13); ctx.fill()
    ctx.restore()

def guard_eyes(ctx, hx, hy, R, red=1.0, tears=1.0, t=0.0):
    """red, swollen rims and tear streaks over a front-view face"""
    er = R * 0.2
    ey = hy - R * 0.02
    for k, ex in enumerate((hx - R * 0.36, hx + R * 0.36)):
        if red > 0:
            setc(ctx, '#C8504A', 0.38 * red); ctx.set_line_width(R * 0.045)
            ellipse(ctx, ex, ey, er * 1.22, er * 1.18); ctx.stroke()
            setc(ctx, '#8A4A40', 0.45 * red); ctx.set_line_width(R * 0.04)
            ctx.arc(ex, ey + er * 0.4, er * 1.1, 0.25 * math.pi, 0.75 * math.pi); ctx.stroke()
        if tears > 0:
            x0, y0 = ex + (er * 0.5 if k else -er * 0.5), ey + er * 1.1
            setc(ctx, '#BFE3F2', 0.55 * tears); ctx.set_line_width(R * 0.05); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.move_to(x0, y0); ctx.curve_to(x0, y0 + R * 0.2, x0 + (R * 0.04 if k else -R * 0.04), y0 + R * 0.35, x0, y0 + R * 0.5); ctx.stroke()
            ph = (t * 0.6 + k * 0.45) % 1.0
            setc(ctx, '#DDF2FF', 0.85 * tears * (1 - ph)); ellipse(ctx, x0, y0 + R * 0.5 * ph, R * 0.05, R * 0.07); ctx.fill()

def _uniform_details(ctx, x, top_y, s):
    tw = 128 * s
    setc(ctx, '#E9ECEE'); poly(ctx, [(x - 24 * s, top_y - 2 * s), (x + 24 * s, top_y - 2 * s), (x, top_y + 44 * s)]); ctx.fill()
    setc(ctx, '#11161F'); poly(ctx, [(x - 6 * s, top_y + 8 * s), (x + 6 * s, top_y + 8 * s), (x + 8 * s, top_y + 70 * s), (x, top_y + 80 * s), (x - 8 * s, top_y + 70 * s)]); ctx.fill()
    setc(ctx, GUARD_GOLD); _shield(ctx, x + tw * 0.26, top_y + 62 * s, 13 * s); ctx.fill()            # badge
    setc(ctx, '#3A465E'); rrect(ctx, x - tw * 0.36, top_y + 46 * s, 36 * s, 26 * s, 4 * s); ctx.fill()   # name tag
    setc(ctx, '#C9CED6'); ctx.rectangle(x - tw * 0.34, top_y + 56 * s, 28 * s, 4 * s); ctx.fill()
    setc(ctx, '#0E1014'); rrect(ctx, x - tw * 0.5, top_y + 10 * s, 26 * s, 40 * s, 5 * s); ctx.fill()     # shoulder radio
    setc(ctx, '#0E1014'); ctx.set_line_width(3 * s); ctx.move_to(x - tw * 0.44, top_y + 10 * s); ctx.line_to(x - tw * 0.42, top_y - 14 * s); ctx.stroke()
    for side in (-1, 1):                                                                                   # epaulettes
        setc(ctx, '#151C2B'); rrect(ctx, x + side * tw * 0.34 - 18 * s, top_y + 2 * s, 36 * s, 14 * s, 4 * s); ctx.fill()

def guard_bust(ctx, x, y, s, look=(0.0, 0.0), blink=0.0, mouth=0.0, brow=1.0, red=1.0, tears=1.0, t=0.0, arm_f=0.08,
               elbow_f=0.15):
    """the guard, framed chest-up (feet far below the frame at y). Returns the head centre."""
    p = default_pose(); p.update(look=look, blink=blink, mouth=mouth, brow=brow, arm_f=arm_f, elbow_f=elbow_f)
    # body with the hands in sleeve colour (they hang at the frame's bottom edge), then the real head on top
    draw_character(ctx, x, y, s, dict(GUARD_HEAD, skin=GUARD_HEAD['jacket_dark']), p, facing=0)
    top_y = y - 390 * s
    hx, hy = x, top_y - 62 * s
    setc(ctx, _darken(GUARD_HEAD['skin'], 0.85)); ctx.rectangle(hx - 70 * s * 0.28, top_y - 70 * s * 0.3, 70 * s * 0.56, 70 * s * 0.4); ctx.fill()
    draw_head(ctx, hx, hy, s, GUARD_HEAD, p, 0)
    _uniform_details(ctx, x, top_y, s)
    R = 70 * s
    guard_eyes(ctx, hx, hy, R, red, tears, t)
    guard_cap(ctx, hx, hy, R)
    return hx, hy

def draw_guard_floor(ctx, x, fy, s, lift=0.0, t=0.0, sob=0.0, look=(0.0, 0.0), blink=0.0, mouth=0.0, brow=1.0, tears=1.0):
    """the night guard sitting on the car floor hugging his knees (front view). lift 0 = face buried in the knees,
    1 = head up. sob shakes the shoulders."""
    lk = LOOKS['guard']
    tw = 128 * s
    shake = sob * 5 * s * math.sin(t * 17)
    top_y = fy - 250 * s + shake
    # torso
    setc(ctx, lk['jacket']); rrect(ctx, x - tw / 2, top_y, tw, fy - top_y, 40 * s); ctx.fill()
    _uniform_details(ctx, x, top_y, s)
    # upper arms down the sides
    els = []
    for side in (-1, 1):
        sh = (x + side * tw * 0.47, top_y + 34 * s)
        el = (x + side * tw * 0.64, fy - 150 * s)
        thick_line(ctx, sh, el, 36 * s, lk['jacket_dark'] if side < 0 else lk['jacket']); els.append(el)
    # shins + knees (knees pulled up in front of the belly)
    for side in (-1, 1):
        kx, ky = x + side * tw * 0.24, fy - 185 * s
        fx = x + side * tw * 0.3
        thick_line(ctx, (kx, ky), (fx, fy - 8 * s), 50 * s, lk['pants'])
        setc(ctx, _darken(lk['pants'], 1.25)); ellipse(ctx, kx, ky, 36 * s, 30 * s); ctx.fill()
        setc(ctx, lk['shoes']); ellipse(ctx, fx + side * 6 * s, fy, 30 * s, 13 * s); ctx.fill()
    # head: buried (only the cap's crown shows above the knees) or lifted
    R = 70 * s
    if lift < 0.5:
        hx, hy = x, fy - 222 * s + shake
        setc(ctx, lk['hair']); ellipse(ctx, hx, hy + R * 0.25, R * 0.85, R * 0.6); ctx.fill()
        guard_cap(ctx, hx, hy, R, top=1.0)
    else:
        hx, hy = x, top_y - 60 * s
        p = default_pose(); p.update(look=look, blink=blink, mouth=mouth, brow=brow)
        setc(ctx, _darken(lk['skin'], 0.85)); ctx.rectangle(hx - R * 0.28, top_y - R * 0.3, R * 0.56, R * 0.4); ctx.fill()
        draw_head(ctx, hx, hy, s, lk, p, 0)
        guard_eyes(ctx, hx, hy, R, 1.0, tears, t)
        guard_cap(ctx, hx, hy, R)
    # forearms wrapped around the knees, hands clasped
    for side, el in zip((-1, 1), els):
        hd = (x - side * tw * 0.08, fy - 168 * s + shake * 0.5)
        thick_line(ctx, el, hd, 32 * s, lk['jacket'])
        setc(ctx, lk['skin']); circle(ctx, hd[0], hd[1], 17 * s); ctx.fill()
    return hx, hy

# end door (between cars), seen flat on from inside the car
ED_X0, ED_X1, ED_Y0, ED_Y1 = 300, 780, 430, 1720

def end_door(ctx, t, k=0.0, behind=None, flicker=0.0, label='NEXT CAR'):
    """the end door to the next car. k 0..1 slides the single leaf left into the wall; behind(ctx, t) = the next car."""
    lv = light_level(t, flicker)
    if behind:
        ctx.save(); ctx.rectangle(ED_X0, ED_Y0, ED_X1 - ED_X0, ED_Y1 - ED_Y0); ctx.clip(); behind(ctx, t); ctx.restore()
    else:
        setc(ctx, GLASS); ctx.rectangle(ED_X0, ED_Y0, ED_X1 - ED_X0, ED_Y1 - ED_Y0); ctx.fill()
    ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    ctx.rectangle(-400, -400, W + 800, H + 800); ctx.rectangle(ED_X0, ED_Y0, ED_X1 - ED_X0, ED_Y1 - ED_Y0)
    setc(ctx, PANEL_D); ctx.fill()
    ctx.set_fill_rule(cairo.FILL_RULE_WINDING)
    vgrad(ctx, -400, -400, W + 800, 520, '#C9CFC6', '#B9C0B8')
    setc(ctx, '#FFFFF2' if lv > 0.5 else '#6A6E68'); rrect(ctx, -400, 40, W + 800, 30, 10); ctx.fill()
    setc(ctx, '#15171A'); rrect(ctx, 250, 200, 580, 150, 14); ctx.fill()                                  # dead sign
    led_text(ctx, label, 270, 215, 540, 120, AMBER, t=t)
    for x in (60, 1020):
        draw_pole(ctx, x, -400, H + 400, 34)
    setc(ctx, '#7D868B'); ctx.set_line_width(24); ctx.rectangle(ED_X0 - 12, ED_Y0 - 12, ED_X1 - ED_X0 + 24, ED_Y1 - ED_Y0 + 12); ctx.stroke()
    w = ED_X1 - ED_X0
    x0 = ED_X0 - ease(k) * (w - 30)
    ctx.save(); ctx.rectangle(ED_X0, ED_Y0, w, ED_Y1 - ED_Y0); ctx.clip()
    wx0, wx1, wy0, wy1 = x0 + 110, x0 + w - 110, ED_Y0 + 140, ED_Y0 + 640
    ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    ctx.rectangle(x0, ED_Y0, w, ED_Y1 - ED_Y0); rrect(ctx, wx0, wy0, wx1 - wx0, wy1 - wy0, 22)
    setc(ctx, '#8E979C'); ctx.fill()
    ctx.set_fill_rule(cairo.FILL_RULE_WINDING)
    setc(ctx, GLASS, 0.5); rrect(ctx, wx0, wy0, wx1 - wx0, wy1 - wy0, 22); ctx.fill()
    setc(ctx, '#5E676C'); ctx.set_line_width(8); rrect(ctx, wx0, wy0, wx1 - wx0, wy1 - wy0, 22); ctx.stroke()
    setc(ctx, '#C9D0D4'); rrect(ctx, x0 + w - 70, ED_Y0 + 700, 26, 170, 12); ctx.fill()                  # handle
    setc(ctx, '#1C1F22'); ctx.rectangle(x0 + w - 14, ED_Y0, 14, ED_Y1 - ED_Y0); ctx.fill()
    ctx.restore()
    setc(ctx, '#2E3236'); ctx.rectangle(-400, ED_Y1, W + 800, H); ctx.fill()
    setc(ctx, '#9AA0A3'); ctx.rectangle(ED_X0 - 20, ED_Y1, ED_X1 - ED_X0 + 40, 24); ctx.fill()
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgba(0, 0.02, 0.06, 0.08, 0.12); g.add_color_stop_rgba(1, 0.0, 0.02, 0.04, 0.5)
    ctx.rectangle(-W, -H, W * 3, H * 3); ctx.set_source(g); ctx.fill()
    if lv < 0.5:
        shade(ctx, 0.6)

def wrist_grab(ctx, t, k=1.0, squeeze=0.0):
    """close-up: your forearm (red hoodie) across the frame; the guard's hand (navy cuff) comes down and clamps
    the wrist. k 0..1 = the hand arriving, squeeze 0..1 = fingers digging in."""
    you = LOOKS['you']
    g = LOOKS['guard']
    a0, a1 = (-160, 1560), (640, 1030)
    ux, uy = a1[0] - a0[0], a1[1] - a0[1]; L = math.hypot(ux, uy); ux, uy = ux / L, uy / L
    nx, ny = -uy, ux                                        # perpendicular, pointing down-right
    if ny < 0:
        nx, ny = -nx, -ny
    thick_line(ctx, a0, a1, 200, you['jacket'])
    for j in range(4):                                       # sleeve folds
        u = 0.25 + j * 0.17
        px, py = a0[0] + ux * L * u, a0[1] + uy * L * u
        setc(ctx, you['jacket_dark'], 0.6); ctx.set_line_width(7)
        ctx.move_to(px - nx * 70, py - ny * 70); ctx.curve_to(px - nx * 20 + ux * 20, py - ny * 20 + uy * 20, px + nx * 20 + ux * 20, py + ny * 20 + uy * 20, px + nx * 70, py + ny * 70); ctx.stroke()
    cx, cy = a1[0] + ux * 30, a1[1] + uy * 30                 # cuff + hand
    thick_line(ctx, (a1[0] - ux * 40, a1[1] - uy * 40), (cx, cy), 210, you['jacket_dark'])
    setc(ctx, you['skin']); ellipse(ctx, cx + ux * 130, cy + uy * 130, 120, 100); ctx.fill()
    for j in range(4):
        fx, fy = cx + ux * 200 + nx * (-55 + j * 37), cy + uy * 200 + ny * (-55 + j * 37)
        setc(ctx, _darken(you['skin'], 0.9)); circle(ctx, fx, fy, 30); ctx.fill()
    # guard's hand on your wrist
    wpx, wpy = a0[0] + ux * L * 0.78, a0[1] + uy * L * 0.78
    dx, dy = ux * 1.0 - nx * 0.8, uy * 1.0 - ny * 0.8
    dl = math.hypot(dx, dy); dx, dy = dx / dl, dy / dl
    off = (1 - ease(k)) * 620
    px, py = wpx - nx * 105 + dx * off, wpy - ny * 105 + dy * off
    thick_line(ctx, (px + dx * 90, py + dy * 90), (px + dx * 900, py + dy * 900), 190, g['jacket'])
    thick_line(ctx, (px + dx * 80, py + dy * 80), (px + dx * 140, py + dy * 140), 196, g['jacket_dark'])
    setc(ctx, '#E9ECEE'); ctx.set_line_width(10); ctx.move_to(px + dx * 80 - ux * 95, py + dy * 80 - uy * 95); ctx.line_to(px + dx * 80 + ux * 95, py + dy * 80 + uy * 95); ctx.stroke()
    setc(ctx, g['skin']); ellipse(ctx, px, py, 130, 105); ctx.fill()
    wrap = ease(prog(k, 0.75, 1.0))
    for j, o in enumerate((-78, -26, 26, 78)):
        sx, sy = px + ux * o, py + uy * o
        ln = lerp(90, 188 + 14 * squeeze, wrap)
        ex, ey = sx + nx * ln, sy + ny * ln
        thick_line(ctx, (sx, sy), (ex, ey), 50, g['skin'])
        setc(ctx, _darken(g['skin'], 0.85)); circle(ctx, ex, ey, 24); ctx.fill()
        setc(ctx, _darken(g['skin'], 0.8), 0.6); ctx.set_line_width(3)
        ctx.move_to(sx + nx * ln * 0.55 - ux * 14, sy + ny * ln * 0.55 - uy * 14); ctx.line_to(sx + nx * ln * 0.55 + ux * 14, sy + ny * ln * 0.55 + uy * 14); ctx.stroke()
    thick_line(ctx, (px - ux * 100, py - uy * 100), (px - ux * 180 + nx * 70, py - uy * 180 + ny * 70), 54, _darken(g['skin'], 0.95))

# ---------------------------------------------------------------- Part 5 (finale): the front of the train
def guard_standing(ctx, x, fy, s, pose=None, tears=0.4, red=0.6, t=0.0):
    """the night guard standing, front view, full figure (cap, badge, radio). Returns the head centre."""
    p = default_pose(); p.update(look=(0.0, 0.0), brow=0.6)
    if pose:
        p.update(pose)
    pts = draw_character(ctx, x, fy, s, 'guard', p, facing=0)
    top_y = fy - 390 * s + p['bob'] * s
    _uniform_details(ctx, x, top_y, s)
    hx, hy = pts['head']
    R = 70 * s
    if tears > 0 or red > 0:
        guard_eyes(ctx, hx, hy, R, red, tears, t)
    guard_cap(ctx, hx, hy, R)
    return hx, hy

def guard_back(ctx, x, fy, s, phase=0.0, walk=1.0):
    """the guard seen from behind, walking away from us (toward the front of the train)."""
    lk = LOOKS['guard']
    tw = 128 * s
    sw = math.sin(phase) * walk
    bob = -abs(math.cos(phase)) * 6 * s * walk
    hip_y = fy - 190 * s + bob
    top_y = hip_y - 200 * s
    for side in (-1, 1):                                             # legs: the stepping one lifts its heel
        hx = x + side * tw * 0.22
        lift = max(0.0, side * sw) * 22 * s
        thick_line(ctx, (hx, hip_y), (hx, fy - 10 * s - lift), 40 * s, lk['pants'])
        setc(ctx, lk['shoes']); ellipse(ctx, hx, fy - 4 * s - lift, 22 * s, 11 * s); ctx.fill()
    for side in (-1, 1):                                             # arms swinging (seen from behind)
        sh = (x + side * tw * 0.48, top_y + 30 * s)
        hand = (sh[0] + side * 8 * s, sh[1] + 170 * s - abs(sw) * 10 * s)
        thick_line(ctx, sh, (hand[0], hand[1] - 20 * s * side * sw), 34 * s, lk['jacket_dark'])
        setc(ctx, _darken(lk['skin'], 0.85)); circle(ctx, hand[0], hand[1] - 20 * s * side * sw, 16 * s); ctx.fill()
    setc(ctx, lk['jacket']); rrect(ctx, x - tw / 2, top_y, tw, 210 * s, 40 * s); ctx.fill()
    setc(ctx, lk['jacket_dark']); ctx.rectangle(x - tw / 2, hip_y - 22 * s, tw, 16 * s); ctx.fill()      # belt
    setc(ctx, '#0E1014'); rrect(ctx, x - tw * 0.5, top_y + 10 * s, 26 * s, 40 * s, 5 * s); ctx.fill()  # radio on the shoulder
    for side in (-1, 1):
        setc(ctx, '#151C2B'); rrect(ctx, x + side * tw * 0.34 - 18 * s, top_y + 2 * s, 36 * s, 14 * s, 4 * s); ctx.fill()
    R = 70 * s
    hx, hy = x, top_y - 62 * s
    setc(ctx, _darken(lk['skin'], 0.8)); ctx.rectangle(hx - R * 0.3, top_y - R * 0.35, R * 0.6, R * 0.45); ctx.fill()
    setc(ctx, lk['skin']); ellipse(ctx, hx - R * 0.95, hy + R * 0.05, R * 0.14, R * 0.2); ctx.fill()     # ears
    ellipse(ctx, hx + R * 0.95, hy + R * 0.05, R * 0.14, R * 0.2); ctx.fill()
    setc(ctx, lk['hair']); ellipse(ctx, hx, hy, R * 0.92, R); ctx.fill()                               # back of the head
    setc(ctx, '#1E2940'); ellipse(ctx, hx, hy - R * 0.62, R * 1.02, R * 0.44); ctx.fill()               # cap from behind
    setc(ctx, '#11161F'); ctx.rectangle(hx - R * 0.98, hy - R * 0.5, R * 1.96, R * 0.14); ctx.fill()

def driver_cab(ctx, t, speed=1.0, needle=0.5, seat=True, brake_glow=0.0, screen='NEXT STOP: HOME', shake=0.0):
    """the driver's cab seen from just behind the empty seat: windshield onto the tunnel rushing at us,
    console with the speed dial, the empty driver's seat on the left, the red emergency brake on the right."""
    vgrad(ctx, -300, -300, W + 600, H + 600, '#15191D', '#0C0F12')
    # windshield + the tunnel in one-point perspective
    wx0, wy0, wx1, wy1 = 70, 230, 1010, 1060
    vx, vy = 540, 620
    ctx.save(); poly(ctx, [(wx0 + 40, wy0), (wx1 - 40, wy0), (wx1, wy1), (wx0, wy1)]); ctx.clip()
    setc(ctx, '#030405'); ctx.paint()
    glow(ctx, vx, vy + 60, 500, '#FFF2C8', 0.10)                   # headlights down the tube
    f = 520
    for k in range(14):                                              # tunnel ribs + lamps rushing at us
        z = ((k * 1.0 - t * 6.0 * speed) % 14.0) + 0.6
        sc = f / z
        rx, ry = 2.2 * sc, 1.7 * sc
        a = min(1.0, 2.6 / z)
        setc(ctx, '#20262C', 0.9 * a); ctx.set_line_width(max(1.5, 0.12 * sc))
        ellipse(ctx, vx, vy, rx, ry); ctx.stroke()
        for side in (-1, 1):
            lx, ly = vx + side * 1.9 * sc, vy - 0.6 * sc
            setc(ctx, '#FFE2A0', min(1.0, a * 1.4)); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            z2 = z + 0.25 + 0.6 * speed
            lx2, ly2 = vx + side * 1.9 * f / z2, vy - 0.6 * f / z2
            ctx.set_line_width(max(2, 0.08 * sc)); ctx.move_to(lx, ly); ctx.line_to(lx2, ly2); ctx.stroke()
            glow(ctx, lx, ly, 0.5 * sc, '#FFD98A', 0.25 * a)
    for side in (-1, 1):                                             # rails converging
        setc(ctx, '#8A8F93', 0.8); ctx.set_line_width(5)
        ctx.move_to(vx + side * 8, vy + 24); ctx.line_to(vx + side * 520, wy1 + 40); ctx.stroke()
    setc(ctx, '#3A3020', 0.5)
    for k in range(10):                                              # sleepers sliding toward us
        z = ((k * 0.7 - t * 6.0 * speed) % 7.0) + 0.5
        y = vy + 140 * 2.0 / z * 0.6
        hw = 0.9 * f / z * 0.5
        if y < wy1 + 20:
            ctx.set_line_width(max(1, 8 / z)); ctx.move_to(vx - hw, y); ctx.line_to(vx + hw, y); ctx.stroke()
    g = cairo.LinearGradient(wx0, wy0, wx1, wy1)                     # glass sheen
    g.add_color_stop_rgba(0, 1, 1, 1, 0.06); g.add_color_stop_rgba(0.5, 1, 1, 1, 0.0); g.add_color_stop_rgba(0.55, 1, 1, 1, 0.05)
    g.add_color_stop_rgba(0.6, 1, 1, 1, 0.0)
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()
    ctx.restore()
    setc(ctx, '#2A3036'); ctx.set_line_width(36); poly(ctx, [(wx0 + 40, wy0), (wx1 - 40, wy0), (wx1, wy1), (wx0, wy1)]); ctx.stroke()
    setc(ctx, '#2A3036'); ctx.set_line_width(26); ctx.move_to(540, wy0); ctx.line_to(540, wy1); ctx.stroke()   # centre pillar
    # console
    setc(ctx, '#2C3238'); poly(ctx, [(-100, 1040), (W + 100, 1040), (W + 100, 1420), (-100, 1420)]); ctx.fill()
    setc(ctx, '#3A4148'); ctx.rectangle(-100, 1040, W + 200, 24); ctx.fill()
    setc(ctx, '#1C2024'); ctx.rectangle(-100, 1420, W + 200, H); ctx.fill()
    # speed dial
    dx, dy, dr = 330, 1210, 110
    setc(ctx, '#0B0D0F'); circle(ctx, dx, dy, dr + 12); ctx.fill()
    setc(ctx, '#161A1E'); circle(ctx, dx, dy, dr); ctx.fill()
    for k in range(11):
        a = math.pi * (0.75 + 1.5 * k / 10)
        c0, c1 = dr * 0.78, dr * 0.92
        setc(ctx, '#FF4A3A' if k >= 8 else '#D8DDE0'); ctx.set_line_width(5 if k % 5 == 0 else 3)
        ctx.move_to(dx + math.cos(a) * c0, dy + math.sin(a) * c0); ctx.line_to(dx + math.cos(a) * c1, dy + math.sin(a) * c1); ctx.stroke()
    na = math.pi * (0.75 + 1.5 * min(1.05, needle)) + 0.02 * math.sin(t * 40) * needle
    setc(ctx, '#FF5A3A'); ctx.set_line_width(7); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(dx, dy); ctx.line_to(dx + math.cos(na) * dr * 0.85, dy + math.sin(na) * dr * 0.85); ctx.stroke()
    setc(ctx, '#D8DDE0'); circle(ctx, dx, dy, 12); ctx.fill()
    glow(ctx, dx, dy, 200, '#FF5A3A', 0.12 * needle)
    # small screen
    setc(ctx, '#0B0C0E'); rrect(ctx, 470, 1110, 260, 90, 10); ctx.fill()
    if screen:
        led_text(ctx, screen, 478, 1118, 244, 74, AMBER, t=t)
    # buttons
    for k in range(5):
        on = (int(t * 2 + k * 1.3) % 3) == 0
        setc(ctx, ['#3AD06A', '#FFB21E', '#3A9BFF', '#3AD06A', '#FFB21E'][k], 0.9 if on else 0.35)
        circle(ctx, 500 + k * 50, 1260, 14); ctx.fill()
    # master controller handle (nobody's hand on it)
    setc(ctx, '#111417'); rrect(ctx, 560, 1300, 120, 60, 12); ctx.fill()
    thick_line(ctx, (620, 1320), (650, 1250), 22, '#2E3338'); setc(ctx, '#0E1012'); circle(ctx, 652, 1246, 22); ctx.fill()
    # emergency brake (right)
    bx, by = 860, 1200
    setc(ctx, '#E8C132'); rrect(ctx, bx - 95, by - 120, 190, 240, 14); ctx.fill()
    ctx.save(); rrect(ctx, bx - 95, by - 120, 190, 240, 14); ctx.clip()
    setc(ctx, '#121212'); ctx.set_line_width(22)
    for k in range(-6, 8):
        ctx.move_to(bx - 160 + k * 46, by + 160); ctx.line_to(bx - 160 + k * 46 + 320, by - 160); ctx.stroke()
    ctx.restore()
    setc(ctx, '#2A2E33'); rrect(ctx, bx - 70, by - 95, 140, 190, 10); ctx.fill()
    thick_line(ctx, (bx, by + 40), (bx + 30, by - 70), 26, '#8E979C')
    setc(ctx, '#D3261E'); rrect(ctx, bx - 30, by - 110, 120, 44, 14); ctx.fill()
    if brake_glow > 0:
        glow(ctx, bx + 30, by - 88, 220, '#FF3B30', brake_glow * (0.5 + 0.5 * abs(math.sin(t * 5))))
    # the empty driver's seat (left foreground)
    if seat:
        setc(ctx, '#15191E'); rrect(ctx, 20, 1180, 400, 700, 70); ctx.fill()                         # seat back
        setc(ctx, '#2E353E'); rrect(ctx, 50, 1210, 340, 640, 60); ctx.fill()
        setc(ctx, '#15191E'); rrect(ctx, 100, 1030, 240, 150, 50); ctx.fill()                          # headrest
        setc(ctx, '#2E353E'); rrect(ctx, 116, 1046, 208, 118, 40); ctx.fill()
        thick_line(ctx, (180, 1170), (180, 1215), 16, '#4A525A'); thick_line(ctx, (260, 1170), (260, 1215), 16, '#4A525A')
        setc(ctx, '#3D4650'); ctx.set_line_width(4)
        for k in range(4):
            ctx.move_to(90, 1330 + k * 120); ctx.line_to(350, 1330 + k * 120); ctx.stroke()
        setc(ctx, '#FFFFFF', 0.08); rrect(ctx, 70, 1220, 60, 600, 30); ctx.fill()
        glow(ctx, 220, 1100, 260, '#BFD6FF', 0.08)
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgba(0, 0, 0, 0, 0.25); g.add_color_stop_rgba(0.5, 0, 0, 0, 0.0); g.add_color_stop_rgba(1, 0, 0, 0, 0.5)
    ctx.rectangle(-W, -H, W * 3, H * 3); ctx.set_source(g); ctx.fill()

BRAKE_PIVOT = (430, 1380)

def brake_closeup(ctx, t, pull=0.0, point=0.0, grip=0.0, glow_a=0.6):
    """close-up of the emergency brake: hazard plate, red T-handle on a lever. pull 0..1 drags it down;
    point 0..1 = the guard's finger reaching in to point at it; grip 0..1 = his hand closing on the handle."""
    vgrad(ctx, -300, -300, W + 600, H + 600, '#30363C', '#1C2024')
    setc(ctx, '#262B30'); ctx.set_line_width(3)
    for y in range(-200, H + 200, 140):
        ctx.move_to(-300, y); ctx.line_to(W + 300, y); ctx.stroke()
    # hazard plate
    px0, py0, pw, ph = 180, 600, 720, 1000
    setc(ctx, '#E8C132'); rrect(ctx, px0, py0, pw, ph, 30); ctx.fill()
    ctx.save(); rrect(ctx, px0, py0, pw, ph, 30); ctx.clip()
    setc(ctx, '#121212'); ctx.set_line_width(60)
    for k in range(-12, 14):
        ctx.move_to(px0 - 400 + k * 130, py0 + ph + 200); ctx.line_to(px0 - 400 + k * 130 + 1100, py0 - 200); ctx.stroke()
    ctx.restore()
    setc(ctx, '#2A2E33'); rrect(ctx, px0 + 60, py0 + 60, pw - 120, ph - 120, 22); ctx.fill()
    # label
    setc(ctx, '#C9261F'); rrect(ctx, px0 + 110, py0 + 100, pw - 220, 120, 14); ctx.fill()
    ctx.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(58)
    for i, txt in enumerate(('EMERGENCY', 'BRAKE')):
        pass
    txt = 'EMERGENCY BRAKE'
    ctx.set_font_size(54); ext = ctx.text_extents(txt)
    setc(ctx, '#FFFFFF'); ctx.move_to(540 - ext.x_advance / 2, py0 + 180); ctx.show_text(txt)
    # slot + lever
    setc(ctx, '#0B0C0E'); rrect(ctx, BRAKE_PIVOT[0] - 40, 760 + 140, 80, 600, 40); ctx.fill()
    ang = lerp(-0.35, 0.6, ease(pull))                               # radians from 'up', positive = toward the bottom right
    L = 520
    hx = BRAKE_PIVOT[0] + math.sin(ang + 0.25) * L
    hy = BRAKE_PIVOT[1] - math.cos(ang + 0.25) * L
    thick_line(ctx, BRAKE_PIVOT, (hx, hy), 54, '#9AA3A8')
    thick_line(ctx, BRAKE_PIVOT, (hx, hy), 18, '#D9DEE1')
    setc(ctx, '#6E777C'); circle(ctx, *BRAKE_PIVOT, 60); ctx.fill(); setc(ctx, '#B7C1C8'); circle(ctx, *BRAKE_PIVOT, 28); ctx.fill()
    ctx.save(); ctx.translate(hx, hy); ctx.rotate(ang + 0.25)
    setc(ctx, '#D3261E'); rrect(ctx, -150, -55, 300, 110, 44); ctx.fill()
    setc(ctx, '#FF6A5A', 0.5); rrect(ctx, -130, -45, 260, 26, 13); ctx.fill()
    ctx.restore()
    if glow_a > 0:
        glow(ctx, hx, hy, 380, '#FF3B30', glow_a * (0.45 + 0.25 * abs(math.sin(t * 4))))
    g = LOOKS['guard']
    if point > 0.01:                                                  # his hand, index finger pointing at the handle
        off = (1 - ease(point)) * 700
        fx, fy = hx + 316 + off, hy - 61 - off * 0.4
        dx, dy = 0.84, -0.54                                          # direction back up his arm
        thick_line(ctx, (fx + dx * 170, fy + dy * 170), (fx + dx * 1200, fy + dy * 1200), 170, g['jacket'])
        thick_line(ctx, (fx + dx * 150, fy + dy * 150), (fx + dx * 210, fy + dy * 210), 176, g['jacket_dark'])
        setc(ctx, g['skin']); ellipse(ctx, fx + dx * 60, fy + dy * 60, 105, 85); ctx.fill()
        thick_line(ctx, (fx + dx * 20, fy + dy * 20), (fx - dx * 150, fy - dy * 150), 44, g['skin'])  # index finger
        setc(ctx, _darken(g['skin'], 0.88)); circle(ctx, fx - dx * 150, fy - dy * 150, 22); ctx.fill()
        for j in range(3):
            setc(ctx, _darken(g['skin'], 0.85)); circle(ctx, fx + dx * 40 + 30 + j * 4, fy + dy * 40 + 40 + j * 34, 26); ctx.fill()
    if grip > 0.01:                                                   # his hand closing over the handle
        off = (1 - ease(grip)) * 600
        cx, cy = hx + off * 0.7, hy - off
        thick_line(ctx, (cx + 40, cy - 60), (cx + 420, cy - 1000), 180, g['jacket'])
        thick_line(ctx, (cx + 30, cy - 50), (cx + 70, cy - 150), 186, g['jacket_dark'])
        setc(ctx, g['skin']); ellipse(ctx, cx + 10, cy - 30, 140, 95); ctx.fill()
        wrap = ease(prog(grip, 0.7, 1.0))
        for j, o in enumerate((-90, -30, 30, 90)):
            ln = lerp(40, 110, wrap)
            thick_line(ctx, (cx + o, cy - 20), (cx + o * 1.05, cy - 20 + ln), 52, g['skin'])
            setc(ctx, _darken(g['skin'], 0.85)); circle(ctx, cx + o * 1.05, cy - 20 + ln, 25); ctx.fill()
        setc(ctx, _darken(g['skin'], 0.8), 0.6); ctx.set_line_width(4)
        for o in (-60, 0, 60):
            ctx.move_to(cx + o, cy - 60); ctx.line_to(cx + o, cy - 10); ctx.stroke()
    g2 = cairo.LinearGradient(0, 0, 0, H)
    g2.add_color_stop_rgba(0, 0, 0, 0, 0.35); g2.add_color_stop_rgba(0.5, 0, 0, 0, 0.0); g2.add_color_stop_rgba(1, 0, 0, 0, 0.45)
    ctx.rectangle(-W, -H, W * 3, H * 3); ctx.set_source(g2); ctx.fill()
    return hx, hy

def clock_board(ctx, t, x, y, w, h, time_str='05:40'):
    """station clock: black box with amber LED digits"""
    setc(ctx, '#1A1D20'); rrect(ctx, x - 16, y - 16, w + 32, h + 32, 18); ctx.fill()
    setc(ctx, '#050607'); rrect(ctx, x, y, w, h, 12); ctx.fill()
    led_text(ctx, time_str, x + 10, y + 10, w - 20, h - 20, AMBER, t=t)
    glow(ctx, x + w / 2, y + h / 2, w * 0.7, AMBER, 0.12)

def phone_signal(ctx, t, time_str='5:40', date_str='Thursday, December 3', notes=(), wake=1.0, carrier='5G'):
    """lock screen with signal back (full bars) and notifications"""
    from lock_sets import phone_lock
    phone_lock(ctx, t, time_str=time_str, date_str=date_str, notes=notes, wake=wake)
    px, py, pw, ph = 150, 210, 780, 1560
    ctx.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(34)
    for k in range(4):
        setc(ctx, '#FFFFFF', 0.95 * wake); rrect(ctx, px + pw - 270 + k * 16, py + 78 - 10 - k * 6, 10, 10 + k * 6, 2); ctx.fill()
    setc(ctx, '#FFFFFF', 0.95 * wake); ctx.move_to(px + pw - 200, py + 80); ctx.show_text(carrier)
    setc(ctx, '#FFFFFF', 0.9 * wake); ctx.set_line_width(3); rrect(ctx, px + pw - 140, py + 52, 64, 30, 8); ctx.stroke()
    setc(ctx, '#FFFFFF', 0.9 * wake); rrect(ctx, px + pw - 135, py + 57, 14, 20, 4); ctx.fill()
    rrect(ctx, px + pw - 73, py + 61, 6, 12, 2); ctx.fill()
