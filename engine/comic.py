"""Comic-horror look for EveryStory: ink outlines, halftone shadows, flat posterized
colour, paper grain, comic caption boxes, speech bubbles and SFX lettering.
Works as a post-process on any cairo frame + extra drawing helpers."""
import math
import numpy as np
import cairo
from engine import W, H, hexc, setc, rrect, circle, ellipse, poly, vgrad, glow, ease, prog, clamp

# ---------------------------------------------------------------- post-process
class ComicPost:
    def __init__(self, cell=9, angle=0.6, ink=1.0, seed=5):
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        ca, sa = math.cos(angle), math.sin(angle)
        u = (xx * ca + yy * sa) / cell
        v = (-xx * sa + yy * ca) / cell
        du = u - np.round(u)
        dv = v - np.round(v)
        self.dist = np.sqrt(du * du + dv * dv)          # 0..0.707 distance to dot centre (in cells)
        rng = np.random.default_rng(seed)
        paper = rng.normal(0, 1, (H // 4, W // 4)).astype(np.float32)
        paper = np.kron(paper, np.ones((4, 4), dtype=np.float32))
        self.paper = 1.0 + paper * 0.025
        self.ink = ink

    def apply(self, surf, ink_strength=1.0, halftone=True, levels=16):
        buf = surf.get_data()
        a = np.ndarray((H, W, 4), dtype=np.uint8, buffer=buf)
        rgb = a[..., :3].astype(np.float32) / 255.0      # BGR order
        lum = rgb[..., 0] * 0.114 + rgb[..., 1] * 0.587 + rgb[..., 2] * 0.299
        # --- flat colour: posterize + slight saturation boost
        mean = lum[..., None]
        col = mean + (rgb - mean) * 1.08
        col = np.round(np.clip(col, 0, 1) * (levels - 1)) / (levels - 1)
        # --- ink lines: colour edges (Sobel-ish on lum + chroma)
        def grad(ch):
            gx = np.abs(np.roll(ch, -1, 1) - np.roll(ch, 1, 1))
            gy = np.abs(np.roll(ch, -1, 0) - np.roll(ch, 1, 0))
            return gx + gy
        e = grad(lum) * 1.0 + grad(rgb[..., 2]) * 0.6 + grad(rgb[..., 0]) * 0.4
        edge = (e > 0.085).astype(np.float32)
        # thicken (3px)
        thick = edge.copy()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1)):
            thick = np.maximum(thick, np.roll(np.roll(edge, dy, 0), dx, 1))
        thick *= ink_strength
        # --- halftone in shadows
        out = col
        if halftone:
            dark = np.clip((0.40 - lum) / 0.40, 0, 1)        # 0 in lights, 1 in deep shadow
            r = 0.62 * np.sqrt(dark)                          # dot radius in cells
            dots = (self.dist < r).astype(np.float32)
            out = out * (1 - dots[..., None] * 0.55)
        # --- ink + paper
        out = out * (1 - thick[..., None]) + 0.04 * thick[..., None]
        out = out * self.paper[..., None]
        a[..., :3] = (np.clip(out, 0, 1) * 255).astype(np.uint8)
        surf.mark_dirty()

# ---------------------------------------------------------------- lettering helpers
def comic_caption_box(ctx, text, x, y, w, size=46, bg='#F4D35E', fg='#111111', tilt=-0.015, alpha=1.0):
    """Rectangular narration box (top-left style)."""
    if alpha <= 0:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(tilt)
    ctx.select_font_face('Comic Neue', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(size)
    lines = _wrap(ctx, text.upper(), w - 50)
    lh = size * 1.18
    h = len(lines) * lh + 40
    setc(ctx, '#000000', 0.9 * alpha)
    ctx.rectangle(10, 12, w, h); ctx.fill()
    setc(ctx, bg, alpha)
    ctx.rectangle(0, 0, w, h); ctx.fill()
    ctx.set_line_width(6); setc(ctx, '#111111', alpha)
    ctx.rectangle(0, 0, w, h); ctx.stroke()
    setc(ctx, fg, alpha)
    for i, ln in enumerate(lines):
        ctx.move_to(25, 20 + size * 0.95 + i * lh)
        ctx.show_text(ln)
    ctx.restore()
    return h

def speech_bubble(ctx, text, cx, cy, w, tail_to, size=52, shout=False, alpha=1.0, electric=False):
    if alpha <= 0:
        return
    ctx.save()
    ctx.select_font_face('Comic Neue', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(size)
    lines = _wrap(ctx, text.upper(), w - 60)
    lh = size * 1.15
    h = len(lines) * lh + 60
    rx, ry = w / 2, h / 2
    # tail
    tx, ty = tail_to
    setc(ctx, '#FFFFFF', alpha)
    poly(ctx, [(cx - 40, cy + ry * 0.6), (cx + 40, cy + ry * 0.6), (tx, ty)])
    ctx.fill_preserve()
    ctx.set_line_width(6); setc(ctx, '#111111', alpha); ctx.stroke()
    # body
    if shout or electric:
        pts = []
        n = 22
        for i in range(n):
            ang = 2 * math.pi * i / n
            rr = 1.0 + (0.16 if i % 2 == 0 else -0.02)
            pts.append((cx + math.cos(ang) * rx * rr, cy + math.sin(ang) * ry * rr))
        poly(ctx, pts)
    else:
        ellipse(ctx, cx, cy, rx * 1.08, ry * 1.12)
    setc(ctx, '#FFFFFF', alpha); ctx.fill_preserve()
    ctx.set_line_width(7); setc(ctx, '#111111', alpha); ctx.stroke()
    setc(ctx, '#C1121F' if electric else '#111111', alpha)
    y0 = cy - (len(lines) - 1) * lh / 2 + size * 0.35
    for i, ln in enumerate(lines):
        ext = ctx.text_extents(ln)
        ctx.move_to(cx - ext.x_advance / 2, y0 + i * lh)
        ctx.show_text(ln)
    ctx.restore()

def sfx_text(ctx, text, x, y, size=170, rot=-0.12, fill='#E63946', stroke='#111111', alpha=1.0, scale=1.0):
    if alpha <= 0:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(scale, scale)
    ctx.select_font_face('Bangers', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
    ext = ctx.text_extents(text)
    ctx.move_to(-ext.x_advance / 2 + 10, ext.height / 2 + 12)
    ctx.text_path(text); setc(ctx, '#000000', 0.85 * alpha); ctx.fill()
    ctx.move_to(-ext.x_advance / 2, ext.height / 2)
    ctx.text_path(text)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_line_width(14); setc(ctx, stroke, alpha); ctx.stroke_preserve()
    setc(ctx, fill, alpha); ctx.fill()
    ctx.restore()

def speed_lines(ctx, cx, cy, t, n=60, inner=420, alpha=0.5, color='#000000'):
    ctx.save()
    setc(ctx, color, alpha)
    for i in range(n):
        ang = 2 * math.pi * i / n + math.sin(i * 12.9898) * 0.05
        jitter = 0.5 + 0.5 * math.sin(i * 7.3 + t * 30)
        r0 = inner + 80 * jitter
        r1 = 1600
        wdt = 0.012 + 0.01 * ((i * 37) % 5) / 5
        ctx.move_to(cx + math.cos(ang - wdt) * r1, cy + math.sin(ang - wdt) * r1)
        ctx.line_to(cx + math.cos(ang) * r0, cy + math.sin(ang) * r0)
        ctx.line_to(cx + math.cos(ang + wdt) * r1, cy + math.sin(ang + wdt) * r1)
        ctx.close_path()
        ctx.fill()
    ctx.restore()

def panel_border(ctx, inset=26, width=10):
    setc(ctx, '#F2EBDD')
    ctx.rectangle(0, 0, W, inset); ctx.fill()
    ctx.rectangle(0, H - inset, W, inset); ctx.fill()
    ctx.rectangle(0, 0, inset, H); ctx.fill()
    ctx.rectangle(W - inset, 0, inset, H); ctx.fill()
    ctx.set_line_width(width); setc(ctx, '#111111')
    ctx.rectangle(inset, inset, W - 2 * inset, H - 2 * inset); ctx.stroke()

def _wrap(ctx, text, max_w):
    words, lines, cur = text.split(), [], ''
    for w_ in words:
        t = (cur + ' ' + w_).strip()
        if ctx.text_extents(t).x_advance <= max_w or not cur:
            cur = t
        else:
            lines.append(cur); cur = w_
    if cur:
        lines.append(cur)
    return lines

# ---------------------------------------------------------------- school sets
def school_hallway(ctx, t, alarm=0.0, vp=(540, 900)):
    """One-point perspective school corridor with lockers."""
    vx, vy = vp
    # walls / ceiling / floor gradients
    vgrad(ctx, 0, 0, W, vy, '#1E2630', '#2C3743')
    vgrad(ctx, 0, vy, W, H - vy, '#3E3B35', '#16140F')
    # ceiling
    setc(ctx, '#12171E'); poly(ctx, [(0, 0), (W, 0), (vx + 140, vy - 190), (vx - 140, vy - 190)]); ctx.fill()
    # back wall + door
    setc(ctx, '#2A3440'); ctx.rectangle(vx - 140, vy - 190, 280, 330); ctx.fill()
    setc(ctx, '#7A2E2E'); ctx.rectangle(vx - 45, vy - 120, 90, 260); ctx.fill()
    setc(ctx, '#D8E3EE'); ctx.rectangle(vx - 30, vy - 105, 60, 60); ctx.fill()
    # EXIT sign
    setc(ctx, '#111111'); ctx.rectangle(vx - 40, vy - 175, 80, 34); ctx.fill()
    setc(ctx, '#E63946'); ctx.select_font_face('Bangers'); ctx.set_font_size(30)
    ctx.move_to(vx - 28, vy - 148); ctx.show_text('EXIT')
    # floor
    g = cairo.LinearGradient(0, vy + 140, 0, H); g.add_color_stop_rgba(0, *hexc('#4A463C')); g.add_color_stop_rgba(1, *hexc('#1A1814'))
    poly(ctx, [(0, H), (W, H), (vx + 140, vy + 140), (vx - 140, vy + 140)]); ctx.set_source(g); ctx.fill()
    setc(ctx, '#2C2922')
    for i in range(1, 9):
        f = i / 9
        x0 = lerp_(vx - 140, 0, f ** 1.6); x1 = lerp_(vx + 140, W, f ** 1.6)
        y = lerp_(vy + 140, H, f ** 1.6)
        ctx.rectangle(x0, y, x1 - x0, 6); ctx.fill()
    # lockers both sides
    for side in (-1, 1):
        n = 9
        for i in range(n):
            f0, f1 = (i / n) ** 1.5, ((i + 1) / n) ** 1.5
            # x positions from near (edge) to far (vp)
            xa = lerp_(0 if side < 0 else W, vx + side * 140, f0)
            xb = lerp_(0 if side < 0 else W, vx + side * 140, f1)
            ta = lerp_(260, vy - 150, f0); tb = lerp_(260, vy - 150, f1)
            ba = lerp_(1560, vy + 120, f0); bb = lerp_(1560, vy + 120, f1)
            col = '#24526A' if i % 2 == 0 else '#204B61'
            setc(ctx, col)
            poly(ctx, [(xa, ta), (xb, tb), (xb, bb), (xa, ba)]); ctx.fill()
            # vents
            setc(ctx, '#132F3E')
            for k in range(3):
                yy = lerp_(ta, ba, 0.12 + k * 0.035)
                yy2 = lerp_(tb, bb, 0.12 + k * 0.035)
                ctx.move_to(lerp_(xa, xb, 0.2), lerp_(yy, yy2, 0.2)); ctx.line_to(lerp_(xa, xb, 0.8), lerp_(yy, yy2, 0.8))
                ctx.set_line_width(max(1, 6 * (1 - f0))); ctx.stroke()
            # handle
            setc(ctx, '#C9CED6')
            hx = lerp_(xa, xb, 0.75); hy = lerp_((ta + ba) / 2, (tb + bb) / 2, 0.75)
            ctx.rectangle(hx - 3, hy - 20 * (1 - f0), 6, 40 * (1 - f0) + 4); ctx.fill()
    # ceiling lights (some flicker off)
    for i in range(4):
        f = (i + 0.5) / 4.5
        y = lerp_(60, vy - 185, f ** 1.4)
        wl = lerp_(260, 50, f ** 1.4)
        on = not (i == 1 and int(t * 9) % 3 == 0)
        setc(ctx, '#F7F3DA' if on else '#5A6270')
        ctx.rectangle(vx - wl / 2, y, wl, 14 * (1 - f) + 4); ctx.fill()
    # intercom speaker on left wall
    setc(ctx, '#BFC5CC'); ctx.rectangle(120, 200, 150, 110); ctx.fill()
    setc(ctx, '#3A3F47')
    for k in range(5):
        ctx.rectangle(140, 215 + k * 18, 110, 8); ctx.fill()
    # red alarm wash
    if alarm > 0:
        setc(ctx, '#FF1E1E', 0.22 * alarm); ctx.rectangle(0, 0, W, H); ctx.fill()
        glow(ctx, 900, 230, 520, '#FF2A2A', 0.6 * alarm)
    setc(ctx, '#C1121F'); circle(ctx, 900, 230, 34); ctx.fill()   # alarm light housing

def dark_vignette(ctx, strength=0.75):
    g = cairo.RadialGradient(W / 2, H * 0.5, H * 0.22, W / 2, H * 0.5, H * 0.75)
    g.add_color_stop_rgba(0, 0, 0, 0, 0)
    g.add_color_stop_rgba(1, 0, 0, 0, strength)
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()

def lerp_(a, b, t):
    return a + (b - a) * t
