"""2D flat-style psychology explainers drawn with cairo. Scenes: fn(f, lt, d)."""
import math, numpy as np, cv2, cairo
from space import W, H, clamp, ease, eout, lerp, prog, cairo_ctx, label

NAVY = (0.06, 0.08, 0.19); NAVY2 = (0.11, 0.15, 0.32)
YEL = (1.0, 0.83, 0.28); CORAL = (1.0, 0.42, 0.42); MINT = (0.37, 0.9, 0.69); SKY = (0.43, 0.76, 1.0); WHITE = (1, 1, 1)
SKIN = [(0.98, 0.80, 0.66), (0.86, 0.64, 0.48), (0.62, 0.43, 0.31)]
BGCACHE = {}

def bg(f, top=NAVY2, bot=NAVY, key="d"):
    if key not in BGCACHE:
        yy = np.linspace(0, 1, H)[:, None]
        t = np.array(top[::-1], np.float32) * 255; b = np.array(bot[::-1], np.float32) * 255
        g = t * (1 - yy) + b * yy
        img = np.repeat(g[:, None, :], W, 1)
        r = np.random.default_rng(2)
        for _ in range(90):
            x, y = int(r.uniform(0, W)), int(r.uniform(0, H)); rad = r.uniform(1, 2.5)
            cv2.circle(img, (x, y), int(rad), tuple(float(c) for c in (img[y, x] + 40)), -1, cv2.LINE_AA)
        BGCACHE[key] = np.clip(img, 0, 255).astype(np.uint8)
    f[:, :, :3] = BGCACHE[key]

def ctxf(f):
    surf, ctx = cairo_ctx(f); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND); return surf, ctx

def rrect(ctx, x, y, w, h, r):
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0); ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi); ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2); ctx.close_path()

def fillc(ctx, c, a=1.0): ctx.set_source_rgba(c[0], c[1], c[2], a)

# ------------------------------------------------------------------ character
class P:
    def __init__(self, skin=0, hair=(0.25, 0.16, 0.1), shirt=SKY, style="short", pants=(0.2, 0.24, 0.4)):
        self.skin = SKIN[skin]; self.hair = hair; self.shirt = shirt; self.style = style; self.pants = pants

def person(ctx, p, x, y, s=1.0, expr="neutral", la=(0.15, 0.1), ra=(-0.15, -0.1), tilt=0.0, talk=0.0, look=(0, 0), blink=False, legs=True, lean=0.0, t=0.0, step=None, blush=0.0):
    ctx.new_path()
    """(x,y) = hips. la/ra = (upper, lower) arm angles in radians from straight down (positive = forward/outward to the character's right side of screen)."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(lean)
    # legs
    if legs:
        for k, lx in enumerate((-29, 29)):
            ang = 0.0 if step is None else 0.42 * math.sin(step + k * math.pi)
            ctx.save(); ctx.translate(lx, 0); ctx.rotate(ang)
            fillc(ctx, p.pants); rrect(ctx, -23, -10, 46, 190, 20); ctx.fill()
            fillc(ctx, (0.15, 0.15, 0.18)); rrect(ctx, -31, 165, 62, 28, 12); ctx.fill()
            ctx.restore()
    # arms behind torso? draw torso first then arms on top
    def arm(sx, sy, a1, a2, side):
        ctx.save(); ctx.translate(sx, sy); ctx.rotate(-a1 * side)
        fillc(ctx, p.shirt); rrect(ctx, -19, -10, 38, 100, 18); ctx.fill()
        ctx.translate(0, 85); ctx.rotate(-a2 * side)
        fillc(ctx, p.skin); rrect(ctx, -15, -8, 30, 85, 15); ctx.fill()
        ctx.arc(0, 82, 20, 0, 2 * math.pi); ctx.fill()
        ctx.restore()
    fillc(ctx, p.shirt); rrect(ctx, -78, -230, 156, 240, 58); ctx.fill()
    fillc(ctx, tuple(c * 0.85 for c in p.shirt)); rrect(ctx, -78, -40, 156, 50, 20); ctx.fill()
    arm(-70, -200, la[0], la[1], -1)
    arm(70, -200, ra[0], ra[1], 1)
    # neck + head
    ctx.save(); ctx.translate(0, -240); ctx.rotate(tilt)
    fillc(ctx, tuple(c * 0.9 for c in p.skin)); rrect(ctx, -20, -20, 40, 40, 12); ctx.fill()
    hx, hy, R = 0, -85, 78
    if p.style == "long":
        fillc(ctx, p.hair); rrect(ctx, -92, -168, 184, 150, 70); ctx.fill()
        rrect(ctx, -104, -120, 34, 150, 16); ctx.fill(); rrect(ctx, 70, -120, 34, 150, 16); ctx.fill()
    fillc(ctx, p.skin); ctx.arc(hx, hy, R, 0, 2 * math.pi); ctx.fill()
    ctx.arc(-R + 2, hy + 5, 16, 0, 2 * math.pi); ctx.fill(); ctx.arc(R - 2, hy + 5, 16, 0, 2 * math.pi); ctx.fill()
    fillc(ctx, p.hair)
    if p.style in ("short", "long"):
        ctx.arc(hx, hy - 8, R + 4, math.pi * 1.02, math.pi * 1.98); ctx.close_path(); ctx.fill()
        ctx.arc(hx - 30, hy - 58, 34, 0, 2 * math.pi); ctx.fill(); ctx.arc(hx + 22, hy - 64, 36, 0, 2 * math.pi); ctx.fill()
    elif p.style == "bun":
        ctx.arc(hx, hy - 8, R + 4, math.pi * 1.02, math.pi * 1.98); ctx.close_path(); ctx.fill()
        ctx.arc(hx, hy - R - 18, 34, 0, 2 * math.pi); ctx.fill()
    elif p.style == "cap":
        ctx.arc(hx, hy - 12, R + 6, math.pi, 2 * math.pi); ctx.close_path(); ctx.fill()
        rrect(ctx, -10, hy - 30, 120, 22, 10); ctx.fill()
    # face
    ex, ey = 28, hy - 4
    lx, ly = look[0] * 7, look[1] * 6
    if blink or expr in ("sleep", "yawn", "laugh"):
        ctx.set_source_rgb(0.15, 0.1, 0.1); ctx.set_line_width(6)
        for sx in (-1, 1):
            if expr == "laugh": ctx.arc(sx * ex, ey + 8, 12, 1.15 * math.pi, 1.85 * math.pi); ctx.stroke()
            else: ctx.arc(sx * ex, ey + 2, 12, 0.15 * math.pi, 0.85 * math.pi); ctx.stroke()
    else:
        big = 1.25 if expr in ("shock", "scared", "awake") else 1.0
        for sx in (-1, 1):
            fillc(ctx, WHITE); ctx.save(); ctx.translate(sx * ex, ey); ctx.scale(1, 1.15); ctx.arc(0, 0, 15 * big, 0, 2 * math.pi); ctx.restore(); ctx.fill()
            ctx.set_source_rgb(0.12, 0.09, 0.08); ctx.arc(sx * ex + lx, ey + ly, 8.5, 0, 2 * math.pi); ctx.fill()
            fillc(ctx, WHITE); ctx.arc(sx * ex + lx + 3, ey + ly - 3, 2.5, 0, 2 * math.pi); ctx.fill()
    # brows
    ctx.set_source_rgb(*[c * 0.8 for c in p.hair]); ctx.set_line_width(7)
    bt = {"worried": (8, -6), "scared": (10, -8), "angry": (-8, 8), "shock": (-14, -14), "happy": (0, 0), "smug": (-4, 4), "sleep": (0, 0), "awake": (-6, -6)}.get(expr, (0, 0))
    for sx in (-1, 1):
        inner = bt[0] if expr in ("worried", "scared") else bt[1]
        ctx.move_to(sx * (ex + 16), ey - 30 + (bt[1] if expr not in ("worried", "scared") else 0)); ctx.line_to(sx * (ex - 14), ey - 30 + (-inner if expr in ("worried", "scared") else bt[0])); ctx.stroke()
    # mouth
    my = hy + 40
    ctx.set_source_rgb(0.45, 0.15, 0.15); ctx.set_line_width(6)
    if expr == "yawn":
        ctx.save(); ctx.translate(0, my + 4); ctx.scale(0.8, 1.25); ctx.arc(0, 0, 24, 0, 2 * math.pi); ctx.restore(); ctx.set_source_rgb(0.35, 0.08, 0.1); ctx.fill()
    elif expr == "laugh":
        ctx.move_to(-30, my - 8); ctx.curve_to(-26, my + 34, 26, my + 34, 30, my - 8); ctx.close_path(); ctx.set_source_rgb(0.4, 0.1, 0.12); ctx.fill()
    elif talk > 0:
        o = 6 + 16 * talk
        ctx.save(); ctx.translate(0, my); ctx.scale(1, o / 18); ctx.arc(0, 0, 18, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    elif expr in ("happy", "smug"):
        ctx.arc(0 if expr == "happy" else 8, my - 10, 24, 0.15 * math.pi, 0.85 * math.pi); ctx.stroke()
    elif expr in ("worried", "scared"):
        ctx.arc(0, my + 18, 20, 1.2 * math.pi, 1.8 * math.pi); ctx.stroke()
    elif expr == "shock":
        ctx.save(); ctx.translate(0, my); ctx.scale(0.8, 1.1); ctx.arc(0, 0, 16, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    elif expr == "sleep":
        ctx.arc(0, my - 4, 10, 0.2 * math.pi, 0.8 * math.pi); ctx.stroke()
    else:
        ctx.move_to(-16, my); ctx.line_to(16, my); ctx.stroke()
    if blush > 0:
        fillc(ctx, (1, 0.3, 0.35), 0.55 * blush); ctx.arc(-46, ey + 28, 20, 0, 2 * math.pi); ctx.fill(); ctx.arc(46, ey + 28, 20, 0, 2 * math.pi); ctx.fill()
    if expr in ("happy", "smug", "love"):
        fillc(ctx, (1, 0.5, 0.5), 0.35); ctx.arc(-48, ey + 26, 14, 0, 2 * math.pi); ctx.fill(); ctx.arc(48, ey + 26, 14, 0, 2 * math.pi); ctx.fill()
    ctx.restore()
    ctx.restore()

def blinking(t, seed=0): return ((t + seed * 0.77) % 3.3) < 0.13
def talking(t, on=True): return max(0.0, math.sin(t * 17)) * 0.9 if on else 0.0

# ------------------------------------------------------------------ props
def bubble(ctx, x, y, w, h, txt=None, size=44, tail=(-0.3, 1), think=False, col=WHITE, txtcol=(0.1, 0.1, 0.15), a=1.0):
    fillc(ctx, col, a)
    if think:
        ctx.save(); ctx.translate(x, y); ctx.scale(w / 2, h / 2); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); ctx.fill()
        for k, rr in enumerate((22, 14, 9)):
            ctx.arc(x + tail[0] * w * 0.5 * (1 + k * 0.25), y + h / 2 + 30 + k * 34, rr, 0, 2 * math.pi); ctx.fill()
    else:
        rrect(ctx, x - w / 2, y - h / 2, w, h, 36); ctx.fill()
        tx = x + tail[0] * w / 2
        ctx.move_to(tx - 26, y + h / 2 - 2); ctx.line_to(tx + tail[0] * 40, y + h / 2 + 50); ctx.line_to(tx + 26, y + h / 2 - 2); ctx.close_path(); ctx.fill()
    if txt:
        ctx.select_font_face("Archivo Black"); ctx.set_font_size(size)
        lines = txt.split("\n")
        for i, ln in enumerate(lines):
            e = ctx.text_extents(ln)
            ctx.move_to(x - e.x_advance / 2, y + (i - (len(lines) - 1) / 2) * size * 1.2 + e.height / 2)
            fillc(ctx, txtcol, a); ctx.show_text(ln); ctx.new_path()

def text(ctx, txt, x, y, size=60, col=WHITE, a=1.0, outline=0, align="center", font="Archivo Black"):
    ctx.select_font_face(font); ctx.set_font_size(size)
    for i, ln in enumerate(txt.split("\n")):
        e = ctx.text_extents(ln)
        xx = x - e.x_advance / 2 if align == "center" else x
        yy = y + i * size * 1.2 + e.height / 2
        ctx.move_to(xx, yy); ctx.text_path(ln)
        if outline: ctx.set_source_rgba(0, 0, 0, 0.8 * a); ctx.set_line_width(outline); ctx.stroke_preserve()
        fillc(ctx, col, a); ctx.fill()

def popin(lt, at, d=0.25):
    u = clamp((lt - at) / d)
    return u, (1 + 0.3 * (1 - eout(u))) if u > 0 else 0.001

def title(ctx, txt, lt, at=0.1, y=330, size=72, col=YEL):
    u = clamp((lt - at) / 0.22)
    if u > 0: text(ctx, txt, 540, y + 30 * (1 - eout(u)), size, col, u, outline=10)

def brain(ctx, x, y, s=1.0, col=(1.0, 0.6, 0.72), glow=0.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    if glow: fillc(ctx, col, 0.15 * glow); ctx.arc(0, 0, 260, 0, 2 * math.pi); ctx.fill()
    fillc(ctx, col)
    for (cx, cy, r) in ((-90, -40, 110), (-20, -90, 110), (70, -60, 110), (110, 30, 95), (20, 40, 120), (-100, 50, 95)):
        ctx.arc(cx, cy, r, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(0.75, 0.3, 0.45, 0.9); ctx.set_line_width(10)
    ctx.move_to(0, -170); ctx.curve_to(-20, -60, 20, 40, 0, 150); ctx.stroke()
    for (a, b, c, d2) in ((-150, -50, -70, -10), (-140, 60, -60, 20), (60, -110, 130, -40), (50, 40, 140, 70), (-90, -130, -40, -80)):
        ctx.move_to(a, b); ctx.curve_to((a + c) / 2, b - 30, (a + c) / 2, d2 + 30, c, d2); ctx.stroke()
    ctx.restore()

def shield(ctx, x, y, s, col=MINT, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.move_to(0, -120); ctx.curve_to(70, -90, 100, -95, 110, -100); ctx.curve_to(110, 20, 80, 90, 0, 140)
    ctx.curve_to(-80, 90, -110, 20, -110, -100); ctx.curve_to(-100, -95, -70, -90, 0, -120); ctx.close_path()
    fillc(ctx, col, a); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, a); ctx.set_line_width(16); ctx.move_to(-45, 5); ctx.line_to(-10, 45); ctx.line_to(55, -40); ctx.stroke()
    ctx.restore()

def check(ctx, x, y, s, col=MINT, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    fillc(ctx, col, a); ctx.arc(0, 0, 60, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, a); ctx.set_line_width(14); ctx.move_to(-28, 2); ctx.line_to(-6, 26); ctx.line_to(30, -22); ctx.stroke()
    ctx.restore()

def cross(ctx, x, y, s, col=CORAL, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    fillc(ctx, col, a); ctx.arc(0, 0, 60, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, a); ctx.set_line_width(14); ctx.move_to(-24, -24); ctx.line_to(24, 24); ctx.move_to(24, -24); ctx.line_to(-24, 24); ctx.stroke()
    ctx.restore()

def heart(ctx, x, y, s, col=CORAL, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.move_to(0, 30); ctx.curve_to(-90, -30, -40, -100, 0, -50); ctx.curve_to(40, -100, 90, -30, 0, 30); ctx.close_path()
    fillc(ctx, col, a); ctx.fill(); ctx.restore()

def warn(ctx, x, y, s, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.move_to(0, -80); ctx.line_to(85, 70); ctx.line_to(-85, 70); ctx.close_path(); fillc(ctx, CORAL, a); ctx.fill()
    text(ctx, "!", 0, 5, 110, WHITE, a)
    ctx.restore()

def bedroom(ctx, lt, lamp=0.0):
    # window with moon
    fillc(ctx, (0.04, 0.06, 0.16)); rrect(ctx, 600, 260, 360, 420, 20); ctx.fill()
    fillc(ctx, (0.95, 0.95, 0.85)); ctx.arc(820, 380, 55, 0, 2 * math.pi); ctx.fill()
    fillc(ctx, (0.04, 0.06, 0.16)); ctx.arc(845, 365, 50, 0, 2 * math.pi); ctx.fill()
    fillc(ctx, (1, 1, 1), 0.8)
    for (sx, sy) in ((660, 330), (700, 560), (900, 600), (650, 470), (880, 500)):
        ctx.arc(sx, sy, 3, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgb(0.3, 0.33, 0.5); ctx.set_line_width(14); rrect(ctx, 600, 260, 360, 420, 20); ctx.stroke()
    ctx.move_to(780, 260); ctx.line_to(780, 680); ctx.stroke(); ctx.move_to(600, 470); ctx.line_to(960, 470); ctx.stroke()
    # nightstand + clock
    fillc(ctx, (0.35, 0.25, 0.2)); rrect(ctx, 830, 1150, 200, 230, 14); ctx.fill()
    fillc(ctx, (0.12, 0.12, 0.15)); rrect(ctx, 860, 1060, 150, 90, 14); ctx.fill()
    text(ctx, "3:12", 935, 1103, 46, (1, 0.3, 0.3), 1)
    if lamp:
        fillc(ctx, YEL, 0.12 * lamp); ctx.arc(930, 980, 260, 0, 2 * math.pi); ctx.fill()

def bed(ctx, top=True):
    fillc(ctx, (0.45, 0.32, 0.25)); rrect(ctx, 40, 1080, 60, 420, 20); ctx.fill()
    fillc(ctx, (0.5, 0.36, 0.28)); rrect(ctx, 40, 1350, 780, 90, 20); ctx.fill()
    fillc(ctx, (0.92, 0.92, 0.97)); rrect(ctx, 100, 1150, 230, 110, 50); ctx.fill()

def blanket(ctx, col=(0.35, 0.45, 0.85)):
    fillc(ctx, col); rrect(ctx, 220, 1210, 600, 170, 60); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.15); ctx.set_line_width(8)
    for k in range(4): ctx.move_to(300 + k * 120, 1230); ctx.line_to(330 + k * 120, 1370); ctx.stroke()

def head_only(ctx, p, x, y, s, expr="awake", look=(0, -1), blink=False, angle=-math.pi / 2):
    """character lying in bed: draw rotated person whose body is under the blanket"""
    ctx.save(); ctx.translate(x, y); ctx.rotate(angle)
    person(ctx, p, 0, 240 * s, s, expr, la=(0.1, 0.1), ra=(-0.1, -0.1), look=look, blink=blink, legs=False)
    ctx.restore()

def tabs_window(ctx, x, y, w, h, names, active=-1, a=1.0, closing=-1, shake=0.0):
    fillc(ctx, (0.92, 0.94, 0.98), a); rrect(ctx, x, y, w, h, 22); ctx.fill()
    fillc(ctx, (0.78, 0.82, 0.9), a); rrect(ctx, x, y, w, 70, 22); ctx.fill()
    tw = (w - 30) / max(1, len(names))
    for i, n in enumerate(names):
        tx = x + 15 + i * tw + (shake * math.sin(i * 3) if i == closing else 0)
        fillc(ctx, (1, 1, 1) if i == active else (0.86, 0.89, 0.95), a); rrect(ctx, tx, y + 12, tw - 8, 58, 14); ctx.fill()
        ctx.select_font_face("Archivo Black"); ctx.set_font_size(min(26, tw * 0.13))
        fillc(ctx, (0.2, 0.22, 0.3), a); ctx.move_to(tx + 14, y + 50); ctx.show_text(n[:14]); ctx.new_path()
        fillc(ctx, CORAL if i == closing else (0.5, 0.5, 0.6), a); ctx.move_to(tx + tw - 36, y + 50); ctx.show_text("x"); ctx.new_path()

def notebook(ctx, x, y, s, items, checked, a=1.0, write=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    fillc(ctx, (1, 0.97, 0.85), a); rrect(ctx, -220, -280, 440, 560, 26); ctx.fill()
    fillc(ctx, CORAL, a); rrect(ctx, -220, -280, 440, 70, 26); ctx.fill()
    ctx.set_source_rgba(0.6, 0.75, 0.95, 0.6 * a); ctx.set_line_width(3)
    for k in range(7): ctx.move_to(-190, -150 + k * 66); ctx.line_to(190, -150 + k * 66); ctx.stroke()
    for i, it in enumerate(items):
        yy = -170 + i * 66
        ctx.set_source_rgba(0.2, 0.2, 0.3, a); ctx.set_line_width(4); ctx.rectangle(-185, yy - 20, 34, 34); ctx.stroke()
        if i < len(checked) and checked[i]:
            ctx.set_source_rgba(0.2, 0.7, 0.4, a); ctx.set_line_width(7); ctx.move_to(-182, yy - 3); ctx.line_to(-170, yy + 10); ctx.line_to(-148, yy - 22); ctx.stroke()
        vis = clamp(write * len(items) - i)
        if vis > 0:
            ctx.select_font_face("Archivo Black"); ctx.set_font_size(34)
            ln = it[:max(1, int(len(it) * vis))]
            fillc(ctx, (0.15, 0.15, 0.25), a); ctx.move_to(-135, yy + 12); ctx.show_text(ln); ctx.new_path(); ctx.new_path()
    ctx.restore()

def stopwatch(ctx, x, y, r, ang, col=WHITE, a=1.0):
    ctx.new_path()
    ctx.set_source_rgba(*col, a); ctx.set_line_width(10); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.stroke()
    ctx.rectangle(x - 18, y - r - 34, 36, 26); ctx.fill()
    ctx.set_source_rgba(*YEL, a); ctx.set_line_width(9); ctx.move_to(x, y); ctx.line_to(x + math.sin(ang) * r * 0.8, y - math.cos(ang) * r * 0.8); ctx.stroke()

def bars(ctx, x, y, vals, labels_, cols, lt, maxv, w=170, hmax=600, unit=""):
    for i, (v, lb, c) in enumerate(zip(vals, labels_, cols)):
        u = ease(prog(lt, 0.2 + i * 0.25, 1.0 + i * 0.25))
        bx = x + (i - (len(vals) - 1) / 2) * (w + 120) - w / 2
        h = hmax * v / maxv * u
        fillc(ctx, c); rrect(ctx, bx, y - h, w, max(h, 1), 18); ctx.fill()
        text(ctx, lb, bx + w / 2, y + 60, 40, WHITE)
        if u > 0.9: text(ctx, f"{v}{unit}", bx + w / 2, y - h - 50, 56, c, outline=8)

def icon(ctx, kind, x, y, s, col, a=1.0, rot=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s); fillc(ctx, col, a)
    if kind == "ball": ctx.arc(0, 0, 40, 0, 2 * math.pi); ctx.fill()
    elif kind == "star":
        for k in range(10):
            r = 45 if k % 2 == 0 else 20; an = k * math.pi / 5 - math.pi / 2
            (ctx.move_to if k == 0 else ctx.line_to)(math.cos(an) * r, math.sin(an) * r)
        ctx.close_path(); ctx.fill()
    elif kind == "cup": rrect(ctx, -30, -35, 60, 70, 12); ctx.fill(); ctx.set_line_width(10); ctx.set_source_rgba(*col, a); ctx.arc(34, 0, 18, -1.3, 1.3); ctx.stroke()
    elif kind == "key":
        ctx.arc(-25, 0, 22, 0, 2 * math.pi); ctx.fill(); ctx.rectangle(-5, -7, 65, 14); ctx.fill(); ctx.rectangle(40, 0, 10, 22); ctx.fill()
    elif kind == "banana":
        ctx.set_line_width(26); ctx.set_source_rgba(*col, a); ctx.arc(0, -40, 55, 0.35 * math.pi, 0.95 * math.pi); ctx.stroke()
    elif kind == "book": rrect(ctx, -35, -45, 70, 90, 8); ctx.fill()
    elif kind == "sock":
        rrect(ctx, -20, -45, 40, 70, 12); ctx.fill(); rrect(ctx, -20, 5, 62, 34, 16); ctx.fill()
    elif kind == "phone": rrect(ctx, -26, -48, 52, 96, 12); ctx.fill()
    ctx.restore()

def table(ctx, y=1330):
    fillc(ctx, (0.55, 0.38, 0.28)); rrect(ctx, 90, y, 900, 40, 16); ctx.fill()
    fillc(ctx, (0.42, 0.29, 0.21)); ctx.rectangle(520, y + 40, 40, 380); ctx.fill()
    fillc(ctx, (0.95, 0.95, 0.97)); rrect(ctx, 250, y - 70, 80, 70, 14); ctx.fill(); rrect(ctx, 750, y - 70, 80, 70, 14); ctx.fill()

def coins(ctx, x, y, n, a=1.0):
    for k in range(n):
        fillc(ctx, (0.95, 0.75, 0.2), a); ctx.save(); ctx.translate(x, y - k * 16); ctx.scale(1, 0.35); ctx.arc(0, 0, 50, 0, 2 * math.pi); ctx.restore(); ctx.fill()
        fillc(ctx, (0.8, 0.6, 0.15), a); ctx.save(); ctx.translate(x, y - k * 16 + 6); ctx.scale(1, 0.35); ctx.arc(0, 0, 50, 0, math.pi); ctx.restore(); ctx.fill()

def chameleon(ctx, x, y, s, col, t):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    fillc(ctx, col)
    ctx.save(); ctx.scale(1.6, 1.0); ctx.arc(0, 0, 100, math.pi, 2 * math.pi); ctx.restore(); ctx.close_path(); ctx.fill()
    ctx.arc(170, -40, 70, 0, 2 * math.pi); ctx.fill()
    ctx.set_line_width(36); ctx.set_source_rgb(*col)
    ctx.arc(-200, 10, 70, math.pi * 1.0, math.pi * 2.6); ctx.stroke()
    for lx in (-80, 60): ctx.rectangle(lx, -10, 30, 80); ctx.fill()
    fillc(ctx, WHITE); ctx.arc(190, -55, 26, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgb(0.1, 0.1, 0.1); ctx.arc(190 + 8 * math.sin(t * 3), -55, 12, 0, 2 * math.pi); ctx.fill()
    ctx.restore()

# ================================================================== VIDEO 4: overthinking at night
ME = P(0, (0.22, 0.14, 0.09), SKY, "short")
FR = P(1, (0.12, 0.09, 0.08), CORAL, "long")

def o_l0(f, lt, d):
    bg(f, (0.05, 0.07, 0.2), (0.02, 0.03, 0.1), "night")
    surf, ctx = ctxf(f)
    bedroom(ctx, lt); bed(ctx)
    head_only(ctx, ME, 510, 1205, 0.9, "awake", look=(1, -1), blink=blinking(lt, 1))
    blanket(ctx)
    u = clamp(lt / 0.4)
    bubble(ctx, 420, 760, 600, 360, None, think=True, tail=(-0.4, 1), a=0.95 * u)
    k = int(lt * 1.6) % 2
    bubble(ctx, 380 if k == 0 else 470, 700, 380, 110, "\"You too!\"" if k == 0 else "\"...why did I\nsay that?\"", 38, tail=(-0.3, 1), col=SKY if k == 0 else CORAL, txtcol=WHITE, a=u)
    text(ctx, "REPLAY", 420, 880, 40, (0.3, 0.3, 0.4), u * (0.5 + 0.5 * math.sin(lt * 6)))
    surf.flush()

def o_l1(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    u, sc = popin(lt, 0.0)
    brain(ctx, 540, 900, 1.3 * sc, glow=1.0)
    u2, sc2 = popin(lt, d * 0.45)
    if u2 > 0: shield(ctx, 540, 1350, 1.4 * sc2, MINT, u2)
    title(ctx, "NOT BROKEN", lt, 0.1, 330, 80, MINT)
    surf.flush()

def o_l2(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    tip = 0.22 * ease(prog(lt, 0.4, 1.2))
    ctx.save(); ctx.translate(540, 1100)
    fillc(ctx, (0.8, 0.82, 0.9)); ctx.rectangle(-14, 0, 28, 420); ctx.fill(); rrect(ctx, -150, 400, 300, 40, 18); ctx.fill()
    ctx.rotate(-tip)
    rrect(ctx, -420, -14, 840, 28, 12); ctx.fill()
    for sx, col, txt, n in ((-1, CORAL, "BAD", 1), (1, MINT, "GOOD", 3)):
        ctx.save(); ctx.translate(sx * 380, 0); ctx.rotate(tip)
        ctx.set_source_rgb(0.8, 0.82, 0.9); ctx.set_line_width(5); ctx.move_to(-80, 150); ctx.line_to(0, 0); ctx.line_to(80, 150); ctx.stroke()
        rrect(ctx, -110, 150, 220, 26, 12); ctx.fill()
        for k in range(n):
            fillc(ctx, col); rrect(ctx, -90 + (k * 62 if n > 1 else 0) + (0 if n > 1 else 40), 60 + (0 if n > 1 else -40), 56 if n > 1 else 100, 90 if n > 1 else 130, 14); ctx.fill()
        text(ctx, txt, 0, 230, 48, col)
        ctx.restore()
    ctx.restore()
    title(ctx, "NEGATIVITY BIAS", lt, d * 0.45, 380, 78)
    surf.flush()

def o_l3(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    person(ctx, ME, 540, 1500, 1.25, "worried", la=(0.1, 0.2), ra=(-0.1, -0.2), look=(0.5, -1), blink=blinking(lt))
    bubble(ctx, 540, 740, 700, 360, None, think=True, tail=(0, 1))
    bubble(ctx, 540, 715, 480, 140, "\"Happy birthday...\nyou too!\"", 38, col=SKY, txtcol=WHITE)
    u, sc = popin(lt, d * 0.4)
    if u > 0: warn(ctx, 540, 330, 1.0 * sc * (1 + 0.06 * math.sin(lt * 14)), u)
    if u > 0: text(ctx, "THREAT!", 540, 470, 56, CORAL, u, outline=8)
    surf.flush()

def o_l4(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    u, sc = popin(lt, 0.05, 0.3)
    ctx.save(); ctx.translate(540, 900); ctx.scale(sc, sc)
    text(ctx, "THE", 0, -170, 70, WHITE, u)
    text(ctx, "ZEIGARNIK", 0, -40, 130, YEL, u, outline=14)
    text(ctx, "EFFECT", 0, 110, 130, YEL, u, outline=14)
    ctx.restore()
    surf.flush()

def o_l5(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    items = ["Homework", "Gym", "Text mom", "That talk..."]
    for i, it in enumerate(items):
        done = i < 3
        y = 560 + i * 230
        fade = 1 - (ease(prog(lt, 0.6 + i * 0.25, 1.1 + i * 0.25)) * 0.8 if done else 0)
        fillc(ctx, (1, 1, 1), 0.1 * fade + (0.12 if not done else 0)); rrect(ctx, 140, y - 80, 800, 160, 30); ctx.fill()
        if done:
            check(ctx, 240, y, 0.8, MINT, fade)
        else:
            glow = 0.5 + 0.5 * math.sin(lt * 6)
            ctx.set_source_rgba(*CORAL, 0.6 + 0.4 * glow); ctx.set_line_width(8); rrect(ctx, 140, y - 80, 800, 160, 30); ctx.stroke()
            ctx.set_source_rgba(*CORAL, 1); ctx.set_line_width(8); ctx.rectangle(200, y - 40, 80, 80); ctx.stroke()
        text(ctx, it, 330, y - 6, 60, WHITE if not done else (0.8, 0.85, 0.9), fade if done else 1, align="left")
    title(ctx, "UNFINISHED = STICKY", lt, d * 0.5, 300, 64)
    surf.flush()

def o_l6(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    fillc(ctx, (1, 1, 1), 0.08); ctx.arc(540, 900, 470, 0, 2 * math.pi); ctx.fill()
    tabs_window(ctx, 160, 620, 760, 520, ["School", "Music", "That convo", "Food"], active=2, closing=2, shake=12 * math.sin(lt * 30) * (lt > d * 0.5))
    text(ctx, "\"...you too!\"", 540, 900, 66, (0.2, 0.22, 0.35))
    if lt > d * 0.5:
        text(ctx, "CAN'T CLOSE", 540, 1260, 70, CORAL, clamp((lt - d * 0.5) * 4), outline=8)
    surf.flush()

def o_l7(f, lt, d):
    bg(f, (0.05, 0.07, 0.2), (0.02, 0.03, 0.1), "night")
    surf, ctx = ctxf(f)
    bedroom(ctx, lt); bed(ctx)
    head_only(ctx, ME, 510, 1205, 0.9, "worried", look=(1, -1), blink=blinking(lt, 2))
    blanket(ctx)
    names = ["That convo", "Exam?", "Was I rude?", "Email!", "Tomorrow"]
    for i, n in enumerate(names):
        u, sc = popin(lt, 0.2 + i * 0.35)
        if u <= 0: continue
        x = 200 + (i % 3) * 300 + 20 * math.sin(lt * 2 + i); y = 300 + (i // 3) * 220 + 15 * math.cos(lt * 2 + i)
        ctx.save(); ctx.translate(x, y); ctx.scale(sc, sc)
        fillc(ctx, (0.92, 0.94, 0.98), u); rrect(ctx, -140, -50, 280, 100, 20); ctx.fill()
        ctx.select_font_face("Archivo Black"); ctx.set_font_size(32); e = ctx.text_extents(n)
        fillc(ctx, (0.2, 0.22, 0.32), u); ctx.move_to(-e.x_advance / 2, 12); ctx.show_text(n); ctx.new_path()
        ctx.restore()
    surf.flush()

def o_l8(f, lt, d):
    bg(f, (0.05, 0.07, 0.2), (0.02, 0.03, 0.1), "night")
    surf, ctx = ctxf(f)
    notebook(ctx, 540, 980, 1.2, ["Email Sam", "Buy bread", "Gym 6pm", "Call Ali", "Study ch. 4"], [], write=prog(lt, 0.3, d * 0.9))
    stopwatch(ctx, 880, 400, 100, lt * 1.3, WHITE)
    text(ctx, "5 MIN", 880, 560, 54, YEL, outline=8)
    title(ctx, "TO-DO LIST", lt, 0.1, 300, 76, YEL)
    surf.flush()

def o_l9(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    title(ctx, "SLEEP LAB STUDY", lt, 0.05, 320, 70, WHITE)
    bars(ctx, 540, 1450, [25, 16], ["WROTE WHAT\nTHEY DID", "WROTE\nTO-DO LIST"], [CORAL, MINT], lt, 25, unit=" min", hmax=700)
    u, sc = popin(lt, 1.6)
    if u > 0:
        fillc(ctx, YEL, u); rrect(ctx, 330, 470, 420, 130, 40); ctx.fill()
        text(ctx, "~9 MIN FASTER", 540, 532, 50, (0.1, 0.1, 0.2), u)
    surf.flush()

def o_l10(f, lt, d):
    bg(f, (0.05, 0.07, 0.2), (0.02, 0.03, 0.1), "night")
    surf, ctx = ctxf(f)
    bedroom(ctx, lt); bed(ctx)
    head_only(ctx, ME, 510, 1205, 0.9, "sleep", blink=True)
    blanket(ctx)
    for k in range(3):
        ph = (lt * 0.6 + k / 3) % 1
        text(ctx, "Z", 380 + ph * 120 + k * 20, 1000 - ph * 300, 50 + 30 * ph, WHITE, 1 - ph)
    u, sc = popin(lt, 0.3)
    if u > 0:
        brain(ctx, 420, 620, 0.55 * sc, glow=0.6)
        check(ctx, 600, 520, 0.9 * sc, MINT, u)
        text(ctx, "SAVED", 420, 830, 60, MINT, u, outline=8)
    surf.flush()

def cta(f, lt, d, txt, p=ME, expr="happy"):
    bg(f); surf, ctx = ctxf(f)
    person(ctx, p, 540, 1560, 1.3, expr, la=(0.2, 0.3), ra=(-2.6, -0.4), look=(0, 0), blink=blinking(lt), talk=0)
    u, sc = popin(lt, 0.1)
    ctx.save(); ctx.translate(540, 560); ctx.scale(sc, sc)
    bubble(ctx, 0, 0, 760, 260, txt, 66, tail=(0.1, 1), col=YEL, a=u)
    ctx.restore(); surf.flush()

def o_l11(f, lt, d): cta(f, lt, d, "COMMENT\n\"ME\"")

# ================================================================== VIDEO 5: talking to yourself
def t_l0(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    person(ctx, ME, 540, 1500, 1.3, "worried", la=(0.4, 1.6), ra=(-0.2, -0.1), look=(-1, 0.5), talk=talking(lt), blink=blinking(lt))
    bubble(ctx, 540, 520, 760, 220, "\"Where are\nmy keys...?\"", 56, tail=(0, 1))
    surf.flush()

def t_l1(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    u, sc = popin(lt, 0)
    brain(ctx, 540, 950, 1.25 * sc, glow=1.0)
    ctx.save(); ctx.translate(560, 930); ctx.scale(sc, sc)
    ctx.move_to(20, -170); ctx.line_to(-60, 10); ctx.line_to(10, 10); ctx.line_to(-30, 170); ctx.line_to(80, -40); ctx.line_to(10, -40); ctx.line_to(60, -170); ctx.close_path()
    fillc(ctx, YEL); ctx.fill(); ctx.restore()
    title(ctx, "BRAIN HACK", lt, 0.2, 340, 90)
    surf.flush()

KINDS = ["ball", "star", "cup", "key", "book", "sock", "phone"]
COLS = [SKY, YEL, CORAL, MINT, (0.8, 0.6, 1.0), (1, 0.7, 0.4), (0.9, 0.9, 0.95)]
def clutter(ctx, lt, hl=None, a=1.0):
    r = np.random.default_rng(14)
    for k in range(48):
        x, y = r.uniform(130, 950), r.uniform(560, 1520)
        kd = KINDS[k % len(KINDS)]; col = COLS[(k * 3) % len(COLS)]
        icon(ctx, kd, x, y, r.uniform(0.9, 1.3), col, a, r.uniform(-1, 1))
    bx, by = 700, 1180
    icon(ctx, "banana", bx, by, 1.4, YEL, a, 0.3)
    return bx, by

def t_l2(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    fillc(ctx, (1, 1, 1), 0.06); rrect(ctx, 90, 500, 900, 1080, 40); ctx.fill()
    clutter(ctx, lt)
    title(ctx, "FIND THE BANANA", lt, 0.2, 330, 76)
    surf.flush()

def t_l3(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    fillc(ctx, (1, 1, 1), 0.06); rrect(ctx, 90, 500, 900, 1080, 40); ctx.fill()
    bx, by = clutter(ctx, lt)
    u = ease(prog(lt, 0.3, d * 0.7))
    mx, my = lerp(300, bx, u), lerp(700, by - 40, u)
    ctx.set_source_rgba(1, 1, 1, 1); ctx.set_line_width(14); ctx.arc(mx, my, 95, 0, 2 * math.pi); ctx.stroke()
    ctx.move_to(mx + 68, my + 68); ctx.line_to(mx + 150, my + 150); ctx.set_line_width(26); ctx.stroke()
    bubble(ctx, 540, 330, 520, 150, "\"BANANA!\"", 64, tail=(-0.2, 1), col=YEL)
    if u >= 1: check(ctx, bx + 120, by - 120, 0.8, MINT)
    stopwatch(ctx, 150, 1700, 70, lt * 4, MINT); text(ctx, "FASTER", 330, 1700, 56, MINT, outline=8, align="left")
    surf.flush()

def t_l4(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    clutter(ctx, lt, a=0.25)
    bx, by = 700, 1180
    icon(ctx, "banana", bx, by, 1.4, YEL, 1, 0.3)
    u = ease(prog(lt, 0.1, 0.8))
    r = lerp(420, 120, u)
    ctx.set_source_rgba(*CORAL, 0.95); ctx.set_line_width(10)
    ctx.arc(bx, by - 30, r, 0, 2 * math.pi); ctx.stroke()
    for k in range(4):
        a = k * math.pi / 2
        ctx.move_to(bx + math.cos(a) * (r - 40), by - 30 + math.sin(a) * (r - 40)); ctx.line_to(bx + math.cos(a) * (r + 40), by - 30 + math.sin(a) * (r + 40)); ctx.stroke()
    if u >= 1: text(ctx, "LOCKED ON", 540, 380, 80, CORAL, 1, outline=10)
    surf.flush()

def t_l5(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    person(ctx, ME, 540, 1520, 1.3, "neutral", la=(0.3, 0.6), ra=(-0.3, -0.6), talk=talking(lt), blink=blinking(lt))
    u1, s1 = popin(lt, 0.2); u2, s2 = popin(lt, 0.8)
    if u1 > 0: bubble(ctx, 300, 520, 400, 170, "\"I can't...\"", 50, tail=(0.3, 1), col=(0.7, 0.72, 0.8), a=u1)
    if u2 > 0: bubble(ctx, 780, 760, 400, 170, "\"You can.\"", 50, tail=(-0.4, 1), col=MINT, a=u2)
    surf.flush()

def meter(ctx, x, y, r, v, a=1.0):
    ctx.new_path()
    for k, col in enumerate((MINT, YEL, CORAL)):
        ctx.set_source_rgba(*col, a); ctx.set_line_width(46)
        ctx.arc(x, y, r, math.pi + k * math.pi / 3, math.pi + (k + 1) * math.pi / 3); ctx.stroke()
    ang = math.pi + v * math.pi
    ctx.set_source_rgba(1, 1, 1, a); ctx.set_line_width(14); ctx.move_to(x, y); ctx.line_to(x + math.cos(ang) * r * 0.9, y + math.sin(ang) * r * 0.9); ctx.stroke()
    ctx.arc(x, y, 22, 0, 2 * math.pi); ctx.fill()
    text(ctx, "STRESS", x, y + 80, 52, WHITE, a)

def t_l6(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    person(ctx, ME, 300, 1650, 1.0, "happy" if lt > d * 0.5 else "worried", la=(0.2, 0.3), ra=(-1.2, -1.4), talk=talking(lt), blink=blinking(lt))
    bubble(ctx, 600, 1000, 760, 220, "\"Come on, Alex,\nyou got this.\"", 52, tail=(-0.5, 1), col=YEL)
    v = lerp(0.88, 0.15, ease(prog(lt, d * 0.35, d * 0.85)))
    meter(ctx, 540, 600, 230, v)
    surf.flush()

def t_l7(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    u = ease(prog(lt, 0.1, 0.8))
    person(ctx, ME, lerp(540, 330, u), 1550, 1.05, "worried", la=(0.1, 0.1), ra=(-0.1, -0.1), blink=blinking(lt))
    if u > 0.05:
        ctx.push_group()
        person(ctx, ME, lerp(540, 760, u), 1550, 1.05, "happy", la=(0.1, 0.1), ra=(-1.8, -0.4), talk=talking(lt), blink=blinking(lt, 3))
        ctx.pop_group_to_source(); ctx.paint_with_alpha(0.55 + 0.35 * u)
    if u > 0.9:
        bubble(ctx, 760, 700, 380, 150, "\"You'll be\nfine.\"", 46, tail=(0.1, 1), col=MINT)
        text(ctx, "DISTANCE", 540, 1780, 64, YEL, outline=8)
    surf.flush()

def t_l8(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    ath = P(2, (0.1, 0.08, 0.06), CORAL, "short")
    kid = P(0, (0.6, 0.35, 0.15), MINT, "bun")
    person(ctx, ath, 300, 1050, 0.85, "angry", la=(0.6, 1.5), ra=(-0.6, -1.5), talk=talking(lt, lt < d / 2), blink=blinking(lt))
    icon(ctx, "ball", 330 + 30 * math.sin(lt * 9), 1120 + 60 * abs(math.sin(lt * 5)), 1.5, (1, 0.55, 0.2))
    bubble(ctx, 300, 330, 380, 140, "\"FOCUS!\"", 54, tail=(0, 1), col=CORAL, txtcol=WHITE)
    person(ctx, kid, 780, 1650, 0.7, "happy", la=(0.5, 1.0), ra=(-0.5, -1.0), talk=talking(lt, lt >= d / 2), blink=blinking(lt, 2))
    for k, c in enumerate((SKY, YEL, CORAL)):
        fillc(ctx, c); rrect(ctx, 690 + k * 70, 1520 - (k == 1) * 70, 64, 64, 10); ctx.fill()
    bubble(ctx, 780, 1060, 400, 150, "\"Red goes\nhere...\"", 44, tail=(0, 1), col=MINT)
    surf.flush()

def t_l9(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    person(ctx, ME, 380, 1550, 1.1, "neutral", la=(0.3, 0.8), ra=(-0.3, -0.8), talk=talking(lt), look=(-1, 0), blink=blinking(lt))
    bubble(ctx, 380, 720, 420, 140, "\"...and then\nI'll...\"", 46, tail=(0, 1))
    u = ease(prog(lt, 0.3, 0.9))
    person(ctx, FR, lerp(1300, 900, u), 1550, 1.1, "shock", la=(0.1, 0.1), ra=(-0.1, -0.1), look=(-1, 0))
    if u >= 1: text(ctx, "?", 960, 700, 160, YEL, 1, outline=12)
    surf.flush()

def t_l10(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    fillc(ctx, (1, 1, 1), 0.9); rrect(ctx, 270, 330, 540, 150, 24); ctx.fill()
    text(ctx, "MEETING", 540, 405, 80, (0.15, 0.17, 0.3))
    text(ctx, "IN PROGRESS", 540, 520, 46, YEL, outline=6)
    person(ctx, ME, 540, 1400, 1.25, "smug", la=(0.6, 1.4), ra=(-0.6, -1.4), talk=talking(lt, lt < d * 0.7), blink=blinking(lt))
    fillc(ctx, (0.55, 0.38, 0.28)); rrect(ctx, 120, 1380, 840, 50, 18); ctx.fill()
    fillc(ctx, (0.75, 0.78, 0.85)); rrect(ctx, 380, 1250, 320, 135, 12); ctx.fill()
    fillc(ctx, (0.15, 0.15, 0.2)); ctx.move_to(540, 1270); ctx.line_to(520, 1350); ctx.line_to(560, 1350); ctx.close_path()
    fillc(ctx, CORAL); ctx.move_to(540, 1180 - 90); ctx.line_to(520, 1200 - 40); ctx.line_to(540, 1260 - 60); ctx.line_to(560, 1200 - 40); ctx.close_path(); ctx.fill()
    surf.flush()

def t_l11(f, lt, d): cta(f, lt, d, "BE HONEST:\nDO YOU?")

# ================================================================== VIDEO 6: mirroring
A_ = P(0, (0.22, 0.14, 0.09), SKY, "short")
B_ = P(1, (0.12, 0.09, 0.08), CORAL, "long")

def duo(ctx, lt, poseA, poseB, exprA="neutral", exprB="neutral", talkA=0.0, talkB=0.0, y=1560, s=0.95):
    person(ctx, A_, 290, y, s, exprA, look=(1, 0), talk=talkA, blink=blinking(lt), **poseA)
    person(ctx, B_, 790, y, s, exprB, look=(-1, 0), talk=talkB, blink=blinking(lt, 2), **poseB)

CHIN_L = dict(la=(0.3, 2.6), ra=(-0.2, -0.2), tilt=0.12)
CHIN_R = dict(la=(0.2, 0.2), ra=(-0.3, -2.6), tilt=-0.12)
REST = dict(la=(0.12, 0.1), ra=(-0.12, -0.1))

def m_l0(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    u = prog(lt, 0.5, 1.4)
    duo(ctx, lt, CHIN_L, CHIN_R if u > 0.5 else REST, "happy", "happy")
    table(ctx, 1450)
    if u > 0.5:
        a = clamp((u - 0.5) * 3)
        ctx.set_source_rgba(*YEL, a); ctx.set_line_width(6); ctx.set_dash([16, 12])
        ctx.arc(290, 1180, 170, 0, 2 * math.pi); ctx.stroke(); ctx.arc(790, 1180, 170, 0, 2 * math.pi); ctx.stroke(); ctx.set_dash([])
        text(ctx, "SAME POSE", 540, 600, 76, YEL, a, outline=10)
    surf.flush()

def m_l1(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    duo(ctx, lt, CHIN_L, CHIN_R, "happy", "love")
    table(ctx, 1450)
    for k in range(3):
        u, sc = popin(lt, 0.15 + k * 0.25)
        if u > 0: heart(ctx, 540 + (k - 1) * 120, 800 - k * 60 - lt * 30, (1.2 - 0.25 * k) * sc, CORAL, u)
    surf.flush()

def m_l2(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    cols = [MINT, SKY, CORAL, YEL]
    k = lt * 1.2; c0 = cols[int(k) % 4]; c1 = cols[(int(k) + 1) % 4]; fr = k % 1
    col = tuple(lerp(a, b, ease(fr)) for a, b in zip(c0, c1))
    chameleon(ctx, 540, 1150, 1.3, col, lt)
    title(ctx, "THE CHAMELEON", lt, 0.1, 400, 86)
    title(ctx, "EFFECT", lt, 0.3, 510, 86)
    surf.flush()

def m_l3(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    third = d / 3
    if lt < third:
        duo(ctx, lt, dict(la=(1.0, 1.9), ra=(-1.0, -1.9)), dict(la=(1.0, 1.9), ra=(-1.0, -1.9)) if lt > third * 0.4 else REST, "neutral", "neutral")
        title(ctx, "HOW THEY SIT", lt, 0.05, 420, 72)
    elif lt < 2 * third:
        w = math.sin(lt * 8) * 0.4
        duo(ctx, lt, dict(la=(0.2, 0.2), ra=(-2.4 + w, -0.6)), dict(la=(2.4 - w, 0.6), ra=(-0.2, -0.2)), "happy", "happy")
        title(ctx, "GESTURES", lt - third, 0.05, 420, 72)
    else:
        duo(ctx, lt, REST, REST, "happy", "happy", talking(lt), talking(lt + 0.3))
        for sx in (290, 790):
            for k in range(5):
                h = 30 + 60 * abs(math.sin(lt * 9 + k))
                fillc(ctx, YEL); rrect(ctx, sx - 100 + k * 44, 640 - h / 2, 26, h, 13); ctx.fill()
        title(ctx, "TALKING SPEED", lt - 2 * third, 0.05, 420, 72)
    surf.flush()

def m_l4(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    duo(ctx, lt, dict(la=(0.2, 0.2), ra=(-1.0, -1.8)), dict(la=(1.0, 1.8), ra=(-0.2, -0.2)) if int(lt * 1.5) % 2 else REST, "happy", "neutral")
    v = ease(prog(lt, 0.3, d * 0.85))
    fillc(ctx, (1, 1, 1), 0.15); rrect(ctx, 190, 430, 700, 70, 35); ctx.fill()
    fillc(ctx, CORAL); rrect(ctx, 190, 430, 700 * (0.35 + 0.65 * v), 70, 35); ctx.fill()
    heart(ctx, 160, 465, 0.7, CORAL)
    text(ctx, "LIKING", 540, 360, 60, WHITE, outline=8)
    surf.flush()

def m_l5(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    waitress = P(1, (0.55, 0.3, 0.12), (0.95, 0.95, 0.97), "bun")
    cust = P(2, (0.1, 0.08, 0.06), MINT, "short")
    person(ctx, cust, 270, 1600, 0.95, "happy", la=(0.3, 0.8), ra=(-0.6, -1.5), talk=talking(lt, lt < d * 0.35), blink=blinking(lt))
    person(ctx, waitress, 780, 1600, 0.95, "happy", la=(0.9, 1.9), ra=(-0.2, -0.3), talk=talking(lt, d * 0.35 < lt < d * 0.7), blink=blinking(lt, 2))
    fillc(ctx, WHITE); rrect(ctx, 620, 1120, 100, 130, 10); ctx.fill()
    if lt < d * 0.38: bubble(ctx, 300, 700, 520, 160, "\"Latte,\nno sugar.\"", 50, tail=(0, 1))
    else: bubble(ctx, 760, 700, 520, 160, "\"Latte,\nno sugar.\"", 50, tail=(0, 1), col=YEL)
    n = int(1 + 7 * ease(prog(lt, d * 0.55, d * 0.95)))
    coins(ctx, 540, 1500, n)
    if n > 4: text(ctx, "BIGGER TIPS", 540, 400, 76, YEL, 1, outline=10)
    surf.flush()

def m_l6(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    u, sc = popin(lt, 0.05)
    ctx.save(); ctx.translate(540, 920); ctx.scale(sc, sc)
    ctx.set_source_rgba(1, 1, 1, u); ctx.set_line_width(26); ctx.arc(-40, -40, 190, 0, 2 * math.pi); ctx.stroke()
    ctx.set_line_width(50); ctx.move_to(100, 100); ctx.line_to(260, 260); ctx.stroke()
    ctx.restore()
    title(ctx, "TRY THIS", lt, 0.2, 380, 96)
    surf.flush()

def m_l7(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    u = ease(prog(lt, 0.2, 1.0))
    person(ctx, A_, 290, 1560, 0.95, "neutral", la=(0.2, 0.2), ra=(-1.4 * u, -2.4 * u), lean=-0.12 * u, tilt=0.1 * u, look=(1, 0), blink=blinking(lt))
    person(ctx, B_, 790, 1560, 0.95, "neutral", look=(-1, 0), blink=blinking(lt, 2), **REST)
    table(ctx, 1450)
    text(ctx, "YOU", 290, 1800, 54, SKY, outline=6)
    surf.flush()

def m_l8(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    u = ease(prog(lt, 0.6, 1.4))
    person(ctx, A_, 290, 1560, 0.95, "happy", la=(0.2, 0.2), ra=(-1.4, -2.4), lean=-0.12, tilt=0.1, look=(1, 0), blink=blinking(lt))
    person(ctx, B_, 790, 1560, 0.95, "happy", la=(1.4 * u, 2.4 * u), ra=(-0.12, -0.1), lean=0.12 * u, tilt=-0.1 * u, look=(-1, 0), blink=blinking(lt, 2))
    table(ctx, 1450)
    if u >= 1:
        check(ctx, 540, 640, 1.2, MINT); text(ctx, "IN SYNC", 540, 820, 80, MINT, 1, outline=10)
    stopwatch(ctx, 920, 380, 70, lt * 3); text(ctx, "few sec", 920, 500, 40, WHITE)
    surf.flush()

def m_l9(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    k = int(lt * 2.5) % 2
    pose = dict(la=(0.2, 0.2), ra=(-2.6, -0.4)) if k else dict(la=(2.6, 0.4), ra=(-0.2, -0.2))
    poseB = dict(la=(2.6, 0.4), ra=(-0.2, -0.2)) if k else dict(la=(0.2, 0.2), ra=(-2.6, -0.4))
    person(ctx, A_, 290, 1560, 0.95, "worried", look=(1, 0), blink=blinking(lt), **pose)
    person(ctx, B_, 790, 1560, 0.95, "shock", look=(-1, 0), blink=False, **poseB)
    u, sc = popin(lt, 0.5)
    if u > 0: cross(ctx, 540, 640, 1.3 * sc, CORAL, u); text(ctx, "TOO OBVIOUS", 540, 830, 70, CORAL, u, outline=10)
    surf.flush()

def m_l10(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    for j in range(2):
        for i in range(2):
            x0, y0 = 270 + i * 540, 760 + j * 680
            s = 0.42
            pa = CHIN_L if (i + j) % 2 == 0 else dict(la=(1.0, 1.9), ra=(-1.0, -1.9))
            pb = CHIN_R if (i + j) % 2 == 0 else dict(la=(1.0, 1.9), ra=(-1.0, -1.9))
            person(ctx, A_ if i == 0 else B_, x0 - 110, y0, s, "happy", look=(1, 0), blink=blinking(lt, i + j), **pa)
            person(ctx, B_ if i == 0 else A_, x0 + 110, y0, s, "happy", look=(-1, 0), blink=blinking(lt, i + j + 1), **pb)
            u = clamp((lt - 0.2 - (i + j * 2) * 0.25) / 0.3)
            if u > 0:
                ctx.set_source_rgba(*YEL, u); ctx.set_line_width(5); ctx.set_dash([12, 10]); rrect(ctx, x0 - 240, y0 - 330, 480, 420, 30); ctx.stroke(); ctx.set_dash([])
    title(ctx, "EVERYWHERE", lt, 0.1, 300, 86)
    surf.flush()

def m_l11(f, lt, d): cta(f, lt, d, "TAG SOMEONE\nWHO COPIES YOU", B_)

VIDEOS = {
    "psy_overthink": [o_l0, o_l1, o_l2, o_l3, o_l4, o_l5, o_l6, o_l7, o_l8, o_l9, o_l10, o_l11],
    "psy_selftalk": [t_l0, t_l1, t_l2, t_l3, t_l4, t_l5, t_l6, t_l7, t_l8, t_l9, t_l10, t_l11],
    "psy_mirror": [m_l0, m_l1, m_l2, m_l3, m_l4, m_l5, m_l6, m_l7, m_l8, m_l9, m_l10, m_l11],
}
