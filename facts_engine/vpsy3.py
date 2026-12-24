"""Batch 3 of 2D psychology explainers: yawning, tickling, phantom vibration, Ben Franklin effect, shower ideas."""
import math, numpy as np, cairo
from vpsy2 import *

PEOPLE = [P(1, (0.12, 0.09, 0.08), CORAL, "long"), P(2, (0.1, 0.08, 0.06), MINT, "short"), P(0, (0.6, 0.35, 0.15), (0.8, 0.6, 1.0), "bun"), P(1, (0.3, 0.2, 0.1), YEL, "cap")]

def yawning(lt, start, dur=1.4):
    return start <= lt < start + dur

def stretch_arms(u):
    return dict(la=(2.6 * u + 0.12 * (1 - u), 0.4 * u), ra=(-2.6 * u - 0.12 * (1 - u), -0.4 * u))

def bars_v(ctx, x, y, vals, labs, cols, lt, maxv, w=150, gap=60, hmax=520, start=0.2, icons=None):
    n = len(vals)
    for i, (v, lb, c) in enumerate(zip(vals, labs, cols)):
        u = ease(prog(lt, start + i * 0.2, start + 0.7 + i * 0.2))
        bx = x + (i - (n - 1) / 2) * (w + gap) - w / 2
        h = hmax * v / maxv * u
        fillc(ctx, c); rrect(ctx, bx, y - h, w, max(h, 1), 18); ctx.fill()
        text(ctx, lb, bx + w / 2, y + 50, 34, WHITE)

# ================================================================== VIDEO: contagious yawning
def y_l0(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    u = 0.5 - 0.5 * math.cos(min(lt / 2.2, 1) * 2 * math.pi) if lt < 2.2 else 0
    person(ctx, ME, 540, 1560, 1.25, "yawn" if u > 0.25 else "neutral", look=(0, -1), blink=blinking(lt), tilt=-0.1 * u, **stretch_arms(u))
    title(ctx, "DON'T YAWN", lt, 0.1, 360, 110, CORAL)
    surf.flush()

def y_l1(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    for k in range(4):
        x = 160 + k * 255
        st = 0.4 + k * 0.45
        u = 0.5 - 0.5 * math.cos(prog(lt, st, st + 1.2) * 2 * math.pi) if st <= lt < st + 1.2 else 0
        person(ctx, PEOPLE[k], x, 1550, 0.52, "yawn" if u > 0.25 else "neutral", look=(-1, 0), blink=blinking(lt, k), **stretch_arms(u))
    for k, (lab, col) in enumerate((("SEE", SKY), ("HEAR", MINT), ("READ", YEL))):
        a, sc = popin(lt, 0.2 + k * 0.4)
        if a > 0:
            x = 250 + k * 290
            fillc(ctx, col, a); ctx.arc(x, 600, 95 * sc, 0, 2 * math.pi); ctx.fill()
            text(ctx, lab, x, 600, 44, (0.1, 0.1, 0.2), a)
    surf.flush()

def duo_yawn(ctx, lt, ta, tb, ea="neutral", eb="neutral", pa=None, pb=None, y=1560, s=0.95):
    ua = 0.5 - 0.5 * math.cos(prog(lt, ta, ta + 1.3) * 2 * math.pi) if ta <= lt < ta + 1.3 else 0
    ub = 0.5 - 0.5 * math.cos(prog(lt, tb, tb + 1.3) * 2 * math.pi) if tb <= lt < tb + 1.3 else 0
    person(ctx, pa or ME, 290, y, s, "yawn" if ua > 0.25 else ea, look=(1, 0), blink=blinking(lt), **stretch_arms(ua))
    person(ctx, pb or FR, 790, y, s, "yawn" if ub > 0.25 else eb, look=(-1, 0), blink=blinking(lt, 2), **stretch_arms(ub))

def y_l2(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    duo_yawn(ctx, lt, 0.3, 1.2, "happy", "happy")
    a, sc = popin(lt, 0.1)
    heart(ctx, 540, 820, 1.6 * sc * (1 + 0.06 * math.sin(lt * 6)), CORAL, a)
    surf.flush()

def mini_scene(ctx, x, y, kind, lt):
    fillc(ctx, (1, 1, 1), 0.08); rrect(ctx, x - 440, y - 160, 880, 320, 30); ctx.fill()
    if kind == "office":
        fillc(ctx, (0.55, 0.38, 0.28)); rrect(ctx, x - 300, y + 30, 600, 26, 10); ctx.fill()
        fillc(ctx, (0.75, 0.78, 0.86)); rrect(ctx, x - 120, y - 110, 240, 140, 12); ctx.fill()
    elif kind == "restaurant":
        fillc(ctx, (0.95, 0.95, 0.97)); ctx.save(); ctx.translate(x, y + 40); ctx.scale(1, 0.3); ctx.arc(0, 0, 260, 0, 2 * math.pi); ctx.restore(); ctx.fill()
        fillc(ctx, CORAL); ctx.arc(x - 80, y + 20, 30, 0, 2 * math.pi); ctx.fill(); fillc(ctx, YEL); ctx.arc(x + 90, y + 20, 30, 0, 2 * math.pi); ctx.fill()
    else:
        for k in range(4):
            fillc(ctx, (0.35, 0.45, 0.75)); rrect(ctx, x - 330 + k * 170, y - 30, 130, 110, 16); ctx.fill()
    text(ctx, kind.upper(), x, y - 120, 40, YEL, 0.9)

def y_l3(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    for k, kind in enumerate(("office", "restaurant", "waiting room")):
        a = clamp((lt - k * 0.4) / 0.3)
        if a > 0: mini_scene(ctx, 540, 560 + k * 380, kind, lt)
    # researcher with clipboard
    person(ctx, P(0, (0.3, 0.3, 0.32), (0.95, 0.95, 0.97), "short"), 900, 1780, 0.5, "neutral", la=(0.6, 1.6), ra=(-0.2, -0.2), look=(-1, 0), blink=blinking(lt))
    fillc(ctx, (0.55, 0.38, 0.28)); rrect(ctx, 850, 1600, 70, 90, 8); ctx.fill()
    surf.flush()

def y_l4(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    bars_v(ctx, 540, 1420, [9, 7, 4, 2], ["FAMILY", "FRIENDS", "KNOW\nTHEM", "STRANGERS"], [CORAL, YEL, SKY, (0.6, 0.62, 0.75)], lt, 9, w=170, gap=50, hmax=640)
    title(ctx, "WHO YOU CATCH YAWNS FROM", lt, 0.05, 380, 56)
    surf.flush()

def y_l5(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    brain(ctx, 540, 640, 0.9, glow=0.6)
    u = 0.5 - 0.5 * math.cos(((lt * 0.7) % 1) * 2 * math.pi)
    person(ctx, ME, 300, 1620, 0.75, "yawn" if u > 0.4 else "happy", look=(1, 0), blink=blinking(lt), **stretch_arms(u))
    person(ctx, FR, 780, 1620, 0.75, "yawn" if u > 0.4 else "happy", look=(-1, 0), blink=blinking(lt), **stretch_arms(u))
    title(ctx, "EMPATHY", lt, 0.3, 330, 90, CORAL)
    surf.flush()

def y_l6(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    kid = P(0, (0.6, 0.35, 0.15), MINT, "bun")
    person(ctx, kid, 540, 1600, 0.75, "happy", blink=blinking(lt))
    a, sc = popin(lt, 0.3)
    if a > 0:
        ctx.save(); ctx.translate(540, 650); ctx.scale(sc, sc)
        fillc(ctx, YEL, a); rrect(ctx, -260, -120, 520, 240, 50); ctx.fill()
        text(ctx, "AGE 4-5", 0, -10, 110, (0.1, 0.1, 0.2), a)
        ctx.restore()
    surf.flush()

def face_card(ctx, x, y, mood, a=1.0):
    fillc(ctx, (1, 1, 1), a); rrect(ctx, x - 110, y - 110, 220, 220, 30); ctx.fill()
    fillc(ctx, YEL, a); ctx.arc(x, y, 80, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgba(0.15, 0.1, 0.1, a); ctx.arc(x - 28, y - 18, 9, 0, 2 * math.pi); ctx.fill(); ctx.arc(x + 28, y - 18, 9, 0, 2 * math.pi); ctx.fill()
    ctx.set_line_width(8)
    if mood == "happy": ctx.arc(x, y + 5, 36, 0.15 * math.pi, 0.85 * math.pi)
    elif mood == "sad": ctx.arc(x, y + 55, 34, 1.2 * math.pi, 1.8 * math.pi)
    else: ctx.save(); ctx.translate(x, y + 30); ctx.scale(1, 1.3); ctx.arc(0, 0, 14, 0, 2 * math.pi); ctx.restore()
    ctx.stroke()

def y_l7(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    kid = P(0, (0.6, 0.35, 0.15), MINT, "bun")
    person(ctx, kid, 540, 1650, 0.7, "happy", look=(0, -1), blink=blinking(lt))
    for k, mood in enumerate(("happy", "sad", "wow")):
        a, sc = popin(lt, 0.2 + k * 0.35)
        if a > 0: face_card(ctx, 230 + k * 310, 720 + 20 * math.sin(lt * 2 + k), mood, a)
    title(ctx, "READING EMOTIONS", lt, 0.05, 380, 70)
    surf.flush()

def dog(ctx, x, y, s, yawn_=0.0, lt=0.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    brown = (0.75, 0.5, 0.3)
    fillc(ctx, brown); ctx.save(); ctx.scale(1.5, 1); ctx.arc(0, 0, 110, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    for lx in (-120, -50, 60, 130): rrect(ctx, lx - 20, 40, 40, 130, 16); ctx.fill()
    ctx.set_line_width(26); ctx.set_source_rgb(*brown); ctx.move_to(160, -20); ctx.curve_to(230, -80 + 20 * math.sin(lt * 10), 260, -120, 250, -160); ctx.stroke()
    fillc(ctx, brown); ctx.arc(-170, -130, 95, 0, 2 * math.pi); ctx.fill()
    fillc(ctx, (0.55, 0.35, 0.2)); ctx.save(); ctx.translate(-240, -150); ctx.rotate(0.5); ctx.scale(0.5, 1); ctx.arc(0, 0, 60, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    fillc(ctx, (0.9, 0.75, 0.6)); ctx.save(); ctx.translate(-220, -90); ctx.scale(1.2, 0.8); ctx.arc(0, 0, 50, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    ctx.set_source_rgb(0.1, 0.1, 0.1); ctx.arc(-260, -110, 14, 0, 2 * math.pi); ctx.fill()
    if yawn_ > 0.3:
        ctx.set_line_width(6); ctx.arc(-150, -160, 12, 0.15 * math.pi, 0.85 * math.pi); ctx.stroke()
        fillc(ctx, (0.4, 0.1, 0.12)); ctx.save(); ctx.translate(-220, -60); ctx.scale(1, 1.4 * yawn_); ctx.arc(0, 0, 28, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    else:
        ctx.arc(-150, -160, 12, 0, 2 * math.pi); ctx.fill()
    ctx.restore()

def y_l8(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    ua = 0.5 - 0.5 * math.cos(prog(lt, 0.2, 1.4) * 2 * math.pi) if 0.2 <= lt < 1.4 else 0
    ub = 0.5 - 0.5 * math.cos(prog(lt, 1.2, 2.4) * 2 * math.pi) if 1.2 <= lt < 2.4 else 0
    person(ctx, ME, 300, 1560, 0.95, "yawn" if ua > 0.25 else "happy", look=(1, 0), blink=blinking(lt), **stretch_arms(ua))
    dog(ctx, 800, 1500, 0.9, ub, lt)
    title(ctx, "DOGS TOO?", lt, 0.1, 400, 96)
    surf.flush()

def y_l9(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    duo_yawn(ctx, lt, 0.1, 0.9)
    surf.flush()

def y_l10(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    duo_yawn(ctx, lt, -5, -5, "happy", "love")
    for k in range(4):
        a, sc = popin(lt, 0.1 + k * 0.2)
        if a > 0: heart(ctx, 380 + k * 110, 860 - k * 40 - lt * 25, (1.1 - 0.15 * k) * sc, CORAL, a)
    surf.flush()

def y_l11(f, lt, d): cta(f, lt, d, "DID YOU YAWN?\nCOMMENT \"YES\"")

# ================================================================== VIDEO: can't tickle yourself
def tickler(ctx, lt, x=540, y=1560, s=1.2, expr="neutral"):
    w = 0.25 * math.sin(lt * 14)
    person(ctx, ME, x, y, s, expr, la=(0.9, 2.2 + w), ra=(-0.9, -2.2 - w), look=(0, 1), blink=blinking(lt))

def k_l0(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    tickler(ctx, lt, expr="neutral")
    if lt > d * 0.5: text(ctx, "...NOTHING", 540, 560, 90, (0.7, 0.72, 0.8), clamp((lt - d * 0.5) * 4), outline=10)
    else: title(ctx, "TRY IT", lt, 0.1, 420, 110, YEL)
    surf.flush()

def k_l1(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    brain(ctx, 540, 960, 1.2, glow=0.8)
    for k in range(3):
        ph = (lt * 0.8 + k / 3) % 1
        ctx.set_source_rgba(*MINT, 1 - ph); ctx.set_line_width(8); ctx.arc(540, 960, 280 + ph * 300, 0, 2 * math.pi); ctx.stroke()
    title(ctx, "IT SEES IT COMING", lt, 0.2, 330, 76, MINT)
    surf.flush()

def brain_cereb(ctx, x, y, s, glow=1.0):
    brain(ctx, x, y, s, glow=0.4)
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    fillc(ctx, YEL, 0.6 + 0.4 * glow); ctx.save(); ctx.translate(110, 150); ctx.scale(1.3, 0.8); ctx.arc(0, 0, 70, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    ctx.set_source_rgba(0.6, 0.45, 0.1, 1); ctx.set_line_width(5)
    for k in range(4): ctx.move_to(40, 120 + k * 18); ctx.line_to(190, 120 + k * 18); ctx.stroke()
    ctx.restore()

def k_l2(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    brain_cereb(ctx, 480, 900, 1.15, 0.5 + 0.5 * math.sin(lt * 5))
    ctx.set_source_rgba(*YEL, 1); ctx.set_line_width(5); ctx.move_to(680, 1080); ctx.line_to(820, 1250); ctx.stroke()
    text(ctx, "CEREBELLUM", 820, 1300, 54, YEL, outline=8)
    a, sc = popin(lt, d * 0.55)
    if a > 0: bubble(ctx, 540, 450, 640, 150, "PREDICTION:\nTOUCH INCOMING", 46, tail=(-0.2, 1), col=YEL, a=a)
    surf.flush()

def k_l3(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    tickler(ctx, lt, 540, 1650, 1.0)
    brain(ctx, 540, 560, 0.6, glow=0.5)
    a, sc = popin(lt, 0.4)
    if a > 0: check(ctx, 760, 470, 0.9 * sc, MINT, a); text(ctx, "ALREADY KNOWN", 540, 820, 60, MINT, a, outline=8)
    surf.flush()

def k_l4(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    v = lerp(1.0, 0.15, ease(prog(lt, 0.2, d * 0.8)))
    fillc(ctx, (1, 1, 1), 0.15); rrect(ctx, 470, 500, 140, 900, 60); ctx.fill()
    fillc(ctx, YEL); rrect(ctx, 470, 500 + 900 * (1 - v), 140, 900 * v, 60); ctx.fill()
    text(ctx, f"{int(v * 100)}%", 540, 1500, 90, YEL, outline=10)
    title(ctx, "TICKLE VOLUME", lt, 0.05, 360, 76)
    surf.flush()

def scan(ctx, x, y, s, heat, label_):
    brain(ctx, x, y, s, col=(0.75, 0.75, 0.8))
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    for (cx, cy, r) in ((-30, -60, 70), (60, 20, 60)):
        gr = cairo.RadialGradient(cx, cy, 0, cx, cy, r * (1 + heat))
        gr.add_color_stop_rgba(0, 1, 0.35, 0.15, 0.95 * heat); gr.add_color_stop_rgba(0.6, 1, 0.8, 0.2, 0.6 * heat); gr.add_color_stop_rgba(1, 1, 0.8, 0.2, 0)
        ctx.set_source(gr); ctx.arc(cx, cy, r * (1 + heat), 0, 2 * math.pi); ctx.fill()
    ctx.restore()
    text(ctx, label_, x, y + 270 * s, 50, WHITE)

def k_l5(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    u = ease(prog(lt, 0.3, 1.2))
    scan(ctx, 285, 950, 1.1, 0.25 * u, "SELF")
    scan(ctx, 795, 950, 1.1, 1.0 * u, "SOMEONE ELSE")
    title(ctx, "BRAIN SCANS", lt, 0.05, 400, 84)
    surf.flush()

def k_l6(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    sh = 8 * math.sin(lt * 30)
    person(ctx, ME, 380 + sh, 1580, 1.0, "laugh", la=(0.5, 0.5), ra=(-0.5, -0.5), blink=False, tilt=0.1 * math.sin(lt * 20))
    w = 0.3 * math.sin(lt * 16)
    person(ctx, FR, 800, 1580, 1.0, "smug", la=(1.6, 0.3 + w), ra=(-0.2, -0.2), look=(-1, 0), blink=blinking(lt, 2))
    for k in range(4):
        text(ctx, "HA", 300 + k * 90, 900 - k * 50 - (lt * 80 % 60), 60 + k * 6, YEL, 0.9, outline=8)
    fillc(ctx, (1, 1, 1), 0.15); rrect(ctx, 190, 430, 700, 60, 30); ctx.fill(); fillc(ctx, CORAL); rrect(ctx, 190, 430, 700 * min(1, lt / 0.8), 60, 30); ctx.fill()
    text(ctx, "FULL POWER", 540, 360, 60, CORAL, outline=8)
    surf.flush()

def k_l7(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    u = ease(prog(lt, 0.1, d * 0.7))
    w = 0.3 * math.sin(lt * 16)
    person(ctx, FR, lerp(1250, 820, u), 1580, 1.0, "smug", la=(1.8, 0.4 + w), ra=(-1.8, -0.4 - w), look=(-1, 0), blink=blinking(lt, 2))
    person(ctx, ME, 330 + (6 * math.sin(lt * 30) if u > 0.5 else 0), 1580, 1.0, "laugh" if u > 0.5 else "shock", la=(0.8, 1.6), ra=(-0.8, -1.6), blink=False)
    if u > 0.5: text(ctx, "NOT EVEN TOUCHED!", 540, 600, 60, YEL, clamp((u - 0.5) * 4), outline=10)
    surf.flush()

def robot(ctx, x, y, s, lt):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    fillc(ctx, (0.7, 0.74, 0.85)); rrect(ctx, -120, -100, 240, 200, 30); ctx.fill()
    fillc(ctx, (0.2, 0.22, 0.3)); rrect(ctx, -90, -70, 180, 90, 20); ctx.fill()
    fillc(ctx, MINT); ctx.arc(-40, -25, 18, 0, 2 * math.pi); ctx.fill(); ctx.arc(40, -25, 18, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgb(0.7, 0.74, 0.85); ctx.set_line_width(8); ctx.move_to(0, -100); ctx.line_to(0, -150); ctx.stroke()
    fillc(ctx, CORAL); ctx.arc(0, -160, 14, 0, 2 * math.pi); ctx.fill()
    ang = 0.3 * math.sin(lt * 8)
    ctx.set_source_rgb(0.6, 0.64, 0.75); ctx.set_line_width(28); ctx.move_to(120, 0); ctx.line_to(260, -60 + 40 * ang); ctx.stroke()
    fillc(ctx, (1, 0.95, 0.85)); ctx.save(); ctx.translate(300, -80 + 40 * ang); ctx.rotate(-0.6); ctx.scale(1, 0.35); ctx.arc(0, 0, 70, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    ctx.restore()

def k_l8(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    robot(ctx, 330, 1000, 1.1, lt)
    delay = ease(prog(lt, 0.4, d * 0.85))
    fillc(ctx, (1, 1, 1), 0.15); rrect(ctx, 140, 1430, 800, 30, 15); ctx.fill()
    fillc(ctx, WHITE); ctx.arc(140 + 800 * delay, 1445, 34, 0, 2 * math.pi); ctx.fill()
    text(ctx, f"DELAY: {int(delay * 300)} ms", 540, 1530, 50, WHITE)
    fillc(ctx, (1, 1, 1), 0.15); rrect(ctx, 820, 520, 90, 640, 40); ctx.fill()
    v = 0.2 + 0.8 * delay
    fillc(ctx, CORAL); rrect(ctx, 820, 520 + 640 * (1 - v), 90, 640 * v, 40); ctx.fill()
    text(ctx, "TICKLE", 865, 1210, 38, CORAL)
    title(ctx, "TICKLE ROBOT", lt, 0.05, 360, 84)
    surf.flush()

def k_l9(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    tickler(ctx, lt, expr="angry")
    a, sc = popin(lt, 0.3)
    if a > 0: cross(ctx, 540, 560, 1.4 * sc, CORAL, a)
    surf.flush()

def k_l10(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    person(ctx, ME, 330 + 6 * math.sin(lt * 30), 1580, 1.0, "laugh", la=(0.5, 0.5), ra=(-0.5, -0.5))
    robot(ctx, 760, 1180, 0.95, lt)
    title(ctx, "...UNLESS", lt, 0.05, 420, 96, MINT)
    surf.flush()

def k_l11(f, lt, d): cta(f, lt, d, "DID YOU TRY?\nCOMMENT \"I TRIED\"")

# ================================================================== VIDEO: phantom vibration
def phone_big(ctx, x, y, s, screen=None, buzz=0.0, a=1.0, ghost=False):
    ctx.save(); ctx.translate(x + buzz * 8 * math.sin(buzz * 90), y); ctx.scale(s, s)
    fillc(ctx, (0.12, 0.12, 0.16), a); rrect(ctx, -150, -290, 300, 580, 46); ctx.fill()
    fillc(ctx, (0.2, 0.3, 0.55), a); rrect(ctx, -130, -260, 260, 520, 30); ctx.fill()
    if screen: text(ctx, screen, 0, -20, 34, WHITE, a)
    if ghost:
        fillc(ctx, WHITE, a); ctx.arc(-40, -60, 18, 0, 2 * math.pi); ctx.fill(); ctx.arc(40, -60, 18, 0, 2 * math.pi); ctx.fill()
        ctx.save(); ctx.translate(0, 20); ctx.scale(1, 1.4); ctx.arc(0, 0, 20, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    ctx.restore()
    if buzz > 0:
        for k in (-1, 1):
            ctx.set_source_rgba(*YEL, a); ctx.set_line_width(8)
            for j in range(2):
                ctx.move_to(x + k * (180 * s + j * 30), y - 60 * s); ctx.line_to(x + k * (200 * s + j * 30), y); ctx.line_to(x + k * (180 * s + j * 30), y + 60 * s); ctx.stroke()

def ph_l0(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    third = d * 0.4
    if lt < third:
        person(ctx, ME, 540, 1500, 1.3, "neutral", la=(0.1, 0.1), ra=(-0.1, -0.1), blink=blinking(lt))
        b = math.sin(lt * 40) > 0
        if b:
            ctx.set_source_rgba(*YEL, 1); ctx.set_line_width(8)
            for j in range(3): ctx.move_to(660 + j * 30, 1480); ctx.line_to(690 + j * 30, 1540); ctx.stroke()
        text(ctx, "BZZZ", 820, 1400, 70, YEL, 1 if b else 0.5, outline=8)
    else:
        person(ctx, ME, 540, 1650, 1.0, "worried", la=(0.1, 0.1), ra=(-0.9, -2.0), look=(0.5, 0.5), blink=blinking(lt))
        phone_big(ctx, 660, 1000, 0.85, "No new\nnotifications")
        text(ctx, "?", 300, 900, 160, YEL, 1, outline=12)
    surf.flush()

def ph_l1(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    a, sc = popin(lt, 0.05)
    phone_big(ctx, 540, 1050, 1.1 * sc, None, 0.5 * (math.sin(lt * 40) > 0), a, ghost=True)
    title(ctx, "PHANTOM", lt, 0.15, 340, 100, SKY)
    title(ctx, "VIBRATION SYNDROME", lt, 0.3, 450, 70, WHITE)
    surf.flush()

def icon_grid(ctx, n_on, col_on, lt, total=100, x0=150, y0=560, cols=10, sp=78, start=0.2):
    for k in range(total):
        x = x0 + (k % cols) * sp; y = y0 + (k // cols) * sp * 1.2
        on = k < n_on * ease(prog(lt, start, start + 1.2))
        c = col_on if on else (0.4, 0.42, 0.55)
        fillc(ctx, c); ctx.arc(x, y - 18, 14, 0, 2 * math.pi); ctx.fill(); rrect(ctx, x - 18, y, 36, 34, 14); ctx.fill()

def ph_l2(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    icon_grid(ctx, 89, YEL, lt)
    num = int(89 * ease(prog(lt, 0.2, 1.4)))
    text(ctx, f"{num}%", 540, 1650, 150, YEL, outline=14)
    title(ctx, "COLLEGE STUDENTS", lt, 0.05, 390, 66)
    surf.flush()

def ph_l3(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    for k in range(14):
        x = 160 + (k % 7) * 127; y = 760 + (k // 7) * 190
        fillc(ctx, (1, 1, 1), 0.12); rrect(ctx, x - 55, y - 75, 110, 150, 18); ctx.fill()
        text(ctx, str(k + 1), x, y - 40, 34, (0.8, 0.82, 0.9))
        if k == 13 and lt > 0.6:
            phone_big(ctx, x, y + 25, 0.12, None, 0.6 * (math.sin(lt * 40) > 0))
    title(ctx, "EVERY 2 WEEKS", lt, 0.1, 420, 90, YEL)
    surf.flush()

def ph_l4(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    brain(ctx, 540, 1050, 1.1, glow=0.6)
    for k in range(3):
        ph = (lt * 0.9 + k / 3) % 1
        ctx.set_source_rgba(*YEL, 1 - ph); ctx.set_line_width(7); ctx.arc(540, 780, 60 + ph * 200, math.pi * 1.15, math.pi * 1.85); ctx.stroke()
    ctx.set_source_rgba(0.75, 0.3, 0.45, 1); ctx.set_line_width(10); ctx.move_to(540, 880); ctx.line_to(540, 780); ctx.stroke()
    fillc(ctx, YEL); ctx.arc(540, 770, 20, 0, 2 * math.pi); ctx.fill()
    title(ctx, "WAITING FOR THE BUZZ", lt, 0.1, 380, 66)
    surf.flush()

def ph_l5(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    fillc(ctx, (0.2, 0.24, 0.4)); rrect(ctx, 300, 500, 480, 1300, 120); ctx.fill()
    fillc(ctx, (0.15, 0.18, 0.32)); rrect(ctx, 560, 820, 170, 230, 30); ctx.fill()
    tw = math.sin(lt * 35) * (1 if (lt % 1) < 0.35 else 0)
    ctx.set_source_rgba(*YEL, abs(tw)); ctx.set_line_width(7)
    for j in range(3): ctx.move_to(430 + j * 40, 1150); ctx.line_to(445 + j * 40, 1200); ctx.line_to(430 + j * 40, 1250); ctx.stroke()
    ctx.set_source_rgba(1, 1, 1, 0.2); ctx.set_line_width(5)
    for k in range(5):
        y = 1300 + k * 70 + 10 * math.sin(lt * 4 + k)
        ctx.move_to(320, y); ctx.curve_to(420, y - 20, 640, y + 20, 760, y); ctx.stroke()
    text(ctx, "TWITCH?", 540, 420, 84, YEL, outline=10)
    surf.flush()

def ph_l6(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    brain(ctx, 540, 1150, 0.9, glow=0.5)
    bubble(ctx, 540, 620, 600, 200, "\"PHONE!\"", 80, tail=(0, 1), col=YEL)
    a, sc = popin(lt, d * 0.5)
    if a > 0: cross(ctx, 820, 520, 1.1 * sc, CORAL, a); text(ctx, "WRONG", 540, 1550, 84, CORAL, a, outline=10)
    surf.flush()

def ph_l7(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    fillc(ctx, (0.9, 0.9, 0.95)); ctx.save(); ctx.translate(540, 420); ctx.scale(1, 0.4); ctx.arc(0, 0, 170, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    on = math.sin(lt * 16) > 0
    fillc(ctx, CORAL if on else (0.5, 0.2, 0.2)); ctx.arc(540, 420, 22, 0, 2 * math.pi); ctx.fill()
    if on:
        for k in range(3): ctx.set_source_rgba(*CORAL, 0.7); ctx.set_line_width(6); ctx.arc(540, 420, 80 + k * 40, 0.2 * math.pi, 0.8 * math.pi); ctx.stroke()
    fillc(ctx, (0.85, 0.65, 0.4)); rrect(ctx, 440, 1300, 200, 160, 30); ctx.fill()
    for k in range(2):
        ph = (lt * 0.5 + k * 0.5) % 1
        ctx.set_source_rgba(1, 1, 1, 0.5 * (1 - ph)); ctx.set_line_width(8); ctx.move_to(510 + k * 60, 1280 - ph * 200); ctx.curve_to(480 + k * 60, 1230 - ph * 200, 540 + k * 60, 1190 - ph * 200, 510 + k * 60, 1150 - ph * 200); ctx.stroke()
    text(ctx, "TOO SENSITIVE", 540, 900, 84, YEL, outline=10)
    surf.flush()

def ph_l8(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    doc = P(1, (0.2, 0.15, 0.1), (0.95, 0.95, 0.97), "short")
    person(ctx, doc, 300, 1620, 0.85, "worried", la=(0.1, 0.1), ra=(-0.9, -2.0), look=(1, 0.5), blink=blinking(lt))
    phone_big(ctx, 400, 1080, 0.25, None, 0.6 * (math.sin(lt * 40) > 0))
    u = ease(prog(lt, 0.3, 1.2))
    fillc(ctx, (1, 1, 1), 0.15); ctx.arc(760, 900, 220, 0, 2 * math.pi); ctx.fill()
    fillc(ctx, MINT); ctx.move_to(760, 900); ctx.arc(760, 900, 220, -math.pi / 2, -math.pi / 2 + 2 * math.pi * 0.68 * u); ctx.close_path(); ctx.fill()
    text(ctx, f"{int(68 * u)}%", 760, 890, 90, WHITE, outline=10)
    title(ctx, "HOSPITAL STAFF", lt, 0.05, 380, 76)
    surf.flush()

def ph_l9(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    u = ease(prog(lt, 0.2, 1.2))
    fillc(ctx, (0.2, 0.24, 0.4)); rrect(ctx, 120, 900, 380, 500, 60); ctx.fill(); text(ctx, "POCKET", 310, 1460, 44, WHITE, 0.8)
    fillc(ctx, (0.55, 0.38, 0.28)); rrect(ctx, 600, 950, 360, 400, 50); ctx.fill(); ctx.set_source_rgb(0.4, 0.27, 0.2); ctx.set_line_width(18); ctx.arc(780, 950, 110, math.pi, 2 * math.pi); ctx.stroke()
    text(ctx, "BAG", 780, 1460, 44, WHITE, 0.8)
    phone_big(ctx, lerp(310, 780, u), lerp(1100, 1080, u) - math.sin(u * math.pi) * 300, 0.35)
    if u >= 1: check(ctx, 780, 760, 0.9, MINT); text(ctx, "STOPPED", 540, 450, 84, MINT, 1, outline=10)
    surf.flush()

def ph_l10(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    phone_big(ctx, 300, 1050, 0.55)
    cross(ctx, 300, 650, 0.8, CORAL)
    brain(ctx, 780, 1050, 0.6, glow=0.8)
    check(ctx, 780, 650, 0.8, MINT)
    title(ctx, "IT'S YOUR BRAIN", lt, d * 0.4, 380, 84, YEL)
    surf.flush()

def ph_l11(f, lt, d): cta(f, lt, d, "HOW MANY TIMES\nTODAY? COMMENT")

# ================================================================== VIDEO: Ben Franklin effect
OLD1 = P(0, (0.9, 0.9, 0.92), (0.35, 0.25, 0.5), "long")
OLD2 = P(1, (0.25, 0.18, 0.12), (0.25, 0.45, 0.35), "short")

def gift(ctx, x, y, s, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    fillc(ctx, CORAL, a); rrect(ctx, -70, -50, 140, 110, 10); ctx.fill()
    fillc(ctx, YEL, a); ctx.rectangle(-12, -50, 24, 110); ctx.fill(); ctx.rectangle(-70, -10, 140, 22); ctx.fill()
    ctx.restore()

def book(ctx, x, y, s, col=(0.55, 0.15, 0.2), a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    fillc(ctx, col, a); rrect(ctx, -70, -95, 140, 190, 10); ctx.fill()
    fillc(ctx, YEL, a); ctx.rectangle(-50, -60, 100, 10); ctx.fill(); ctx.rectangle(-50, 50, 100, 10); ctx.fill()
    ctx.restore()

def fb_l0(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    half = d * 0.45
    if lt < half:
        person(ctx, ME, 300, 1600, 0.95, "happy", la=(0.2, 0.2), ra=(-1.4, -0.3), look=(1, 0), blink=blinking(lt))
        person(ctx, FR, 790, 1600, 0.95, "neutral", look=(-1, 0), blink=blinking(lt, 2))
        gift(ctx, 520, 1160, 1.0)
        a, sc = popin(lt, 0.4)
        if a > 0: cross(ctx, 540, 620, 1.1 * sc, CORAL, a); text(ctx, "DO A FAVOR", 540, 800, 64, CORAL, a, outline=8)
    else:
        person(ctx, ME, 300, 1600, 0.95, "happy", talk=talking(lt), look=(1, 0), blink=blinking(lt))
        person(ctx, FR, 790, 1600, 0.95, "love", la=(1.4, 0.3), ra=(-0.2, -0.2), look=(-1, 0), blink=blinking(lt, 2))
        bubble(ctx, 360, 860, 440, 150, "\"Can I borrow\nyour pen?\"", 42, tail=(-0.2, 1))
        a, sc = popin(lt, half + 0.3)
        if a > 0: check(ctx, 540, 520, 1.1 * sc, MINT, a); heart(ctx, 790, 820, 0.9 * sc, CORAL, a)
    surf.flush()

def kite(ctx, x, y, s, lt):
    ctx.save(); ctx.translate(x, y + 20 * math.sin(lt * 2)); ctx.rotate(0.2 * math.sin(lt * 1.5)); ctx.scale(s, s)
    fillc(ctx, CORAL); ctx.move_to(0, -150); ctx.line_to(110, 0); ctx.line_to(0, 170); ctx.line_to(-110, 0); ctx.close_path(); ctx.fill()
    ctx.set_source_rgb(0.95, 0.95, 0.97); ctx.set_line_width(5); ctx.move_to(0, -150); ctx.line_to(0, 170); ctx.move_to(-110, 0); ctx.line_to(110, 0); ctx.stroke()
    ctx.set_line_width(3); ctx.move_to(0, 170); ctx.curve_to(40, 260, -40, 340, 30, 450); ctx.stroke()
    fillc(ctx, YEL); ctx.move_to(-20, 40); ctx.line_to(20, 40); ctx.line_to(-10, 110); ctx.line_to(30, 110); ctx.line_to(-30, 200); ctx.line_to(-5, 120); ctx.line_to(-35, 120); ctx.close_path(); ctx.fill()
    ctx.restore()

def fb_l1(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    kite(ctx, 540, 1000, 1.4, lt)
    title(ctx, "THE BEN FRANKLIN", lt, 0.1, 340, 80)
    title(ctx, "EFFECT", lt, 0.25, 450, 96)
    surf.flush()

def fb_l2(f, lt, d):
    bg(f, (0.12, 0.1, 0.18), (0.05, 0.04, 0.08), "old"); surf, ctx = ctxf(f)
    person(ctx, OLD1, 290, 1600, 0.95, "neutral", look=(1, 0), blink=blinking(lt))
    person(ctx, OLD2, 790, 1600, 0.95, "angry", la=(1.0, 1.9), ra=(-1.0, -1.9), look=(-1, 0), blink=blinking(lt, 2))
    text(ctx, "FRANKLIN", 290, 1830, 44, YEL); text(ctx, "RIVAL", 790, 1830, 44, CORAL)
    a, sc = popin(lt, 0.4)
    if a > 0: text(ctx, "⚡", 540, 900, int(150 * sc), YEL, a, font="DejaVu Sans")
    surf.flush()

def fb_l3(f, lt, d):
    bg(f, (0.12, 0.1, 0.18), (0.05, 0.04, 0.08), "old"); surf, ctx = ctxf(f)
    person(ctx, OLD1, 290, 1600, 0.95, "happy", talk=talking(lt), look=(1, 0), blink=blinking(lt))
    person(ctx, OLD2, 790, 1600, 0.95, "shock", look=(-1, 0), blink=blinking(lt, 2))
    bubble(ctx, 400, 780, 560, 190, "\"May I borrow\nyour rare book?\"", 46, tail=(-0.3, 1), col=(1, 0.95, 0.85))
    a, sc = popin(lt, 0.5)
    if a > 0: book(ctx, 800, 600, 1.2 * sc, a=a)
    surf.flush()

def fb_l4(f, lt, d):
    bg(f, (0.12, 0.1, 0.18), (0.05, 0.04, 0.08), "old"); surf, ctx = ctxf(f)
    u = ease(prog(lt, 0.1, d * 0.5))
    person(ctx, OLD1, 290, 1600, 0.95, "happy", la=(0.2, 0.2), ra=(-1.4, -0.3), look=(1, 0), blink=blinking(lt))
    person(ctx, OLD2, 790, 1600, 0.95, "happy" if u > 0.8 else "neutral", look=(-1, 0), blink=blinking(lt, 2))
    book(ctx, lerp(500, 650, u), 1150, 0.8)
    fillc(ctx, (1, 0.97, 0.85)); ctx.save(); ctx.translate(lerp(470, 620, u), 1060); ctx.rotate(-0.2); rrect(ctx, -60, -40, 120, 80, 8); ctx.restore(); ctx.fill()
    if u > 0.8:
        a, sc = popin(lt, d * 0.55)
        heart(ctx, 540, 760, 1.4 * sc, CORAL, a); text(ctx, "FRIENDS", 540, 960, 70, CORAL, a, outline=8)
    surf.flush()

def money(ctx, x, y, s, a=1.0, rot=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    fillc(ctx, (0.45, 0.8, 0.5), a); rrect(ctx, -90, -45, 180, 90, 10); ctx.fill()
    ctx.set_source_rgba(0.2, 0.5, 0.25, a); ctx.set_line_width(5); rrect(ctx, -78, -35, 156, 70, 8); ctx.stroke()
    text(ctx, "$", 0, -4, 54, (0.2, 0.5, 0.25), a)
    ctx.restore()

def fb_l5(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    for k in range(3):
        person(ctx, PEOPLE[k], 230 + k * 310, 1620, 0.6, "happy", la=(2.2, 0.4), ra=(-0.2, -0.2), blink=blinking(lt, k))
        a, sc = popin(lt, 0.3 + k * 0.2)
        if a > 0: money(ctx, 230 + k * 310 - 70, 1060 - 20 * math.sin(lt * 3 + k), 0.8 * sc, a, -0.3)
    title(ctx, "1969", lt, 0.05, 400, 120, YEL)
    surf.flush()

def fb_l6(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    res = P(0, (0.3, 0.3, 0.32), (0.95, 0.95, 0.97), "short")
    person(ctx, res, 300, 1600, 0.95, "worried", talk=talking(lt), look=(1, 0), blink=blinking(lt))
    person(ctx, PEOPLE[1], 790, 1600, 0.95, "neutral", la=(0.2, 0.2), ra=(-1.4, -0.3), look=(-1, 0), blink=blinking(lt, 2))
    bubble(ctx, 400, 800, 600, 200, "\"Could you give it\nback? It was\nmy own money.\"", 40, tail=(-0.3, 1))
    u = ease(prog(lt, d * 0.5, d * 0.9))
    money(ctx, lerp(700, 480, u), 1150, 0.8)
    surf.flush()

def fb_l7(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    bars_v(ctx, 540, 1400, [9, 5], ["ASKED", "NOT ASKED"], [MINT, (0.6, 0.62, 0.75)], lt, 9, w=240, gap=140, hmax=700)
    a, sc = popin(lt, 1.0)
    if a > 0: heart(ctx, 350, 560, 1.0 * sc, CORAL, a)
    title(ctx, "LIKED HIM MORE", lt, 0.05, 340, 76)
    surf.flush()

def fb_l8(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    brain(ctx, 540, 1250, 0.85, glow=0.6)
    a1, s1 = popin(lt, 0.2); a2, s2 = popin(lt, d * 0.5)
    if a1 > 0: bubble(ctx, 540, 520, 640, 150, "\"I helped them...\"", 54, tail=(0, 1), a=a1)
    if a2 > 0: bubble(ctx, 540, 780, 640, 150, "\"...so I like them!\"", 54, tail=(0, 1), col=YEL, a=a2)
    surf.flush()

def pen(ctx, x, y, s, rot=0.6):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    fillc(ctx, SKY); rrect(ctx, -16, -110, 32, 190, 10); ctx.fill()
    fillc(ctx, (0.9, 0.85, 0.75)); ctx.move_to(-16, 80); ctx.line_to(16, 80); ctx.line_to(0, 125); ctx.close_path(); ctx.fill()
    ctx.restore()

def fb_l9(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    for k, (draw, lab) in enumerate(((lambda x, y: pen(ctx, x, y, 1.5), "BORROW A PEN"), (lambda x, y: bubble(ctx, x, y - 20, 260, 140, "?", 90, tail=(0, 1), col=YEL), "ASK ADVICE"))):
        a, sc = popin(lt, 0.2 + k * d * 0.4)
        if a > 0:
            x, y = 540, 700 + k * 600
            draw(x - 120, y); check(ctx, x + 220, y, 0.8 * sc, MINT, a)
            text(ctx, lab, x, y + 200, 56, MINT, a, outline=8)
    title(ctx, "SMALL FAVORS", lt, 0.05, 330, 86)
    surf.flush()

def car(ctx, x, y, s):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    fillc(ctx, CORAL); rrect(ctx, -220, -40, 440, 110, 40); ctx.fill(); rrect(ctx, -130, -120, 240, 110, 40); ctx.fill()
    fillc(ctx, SKY); rrect(ctx, -110, -105, 90, 70, 14); ctx.fill(); rrect(ctx, 0, -105, 90, 70, 14); ctx.fill()
    fillc(ctx, (0.15, 0.15, 0.2)); ctx.arc(-130, 75, 45, 0, 2 * math.pi); ctx.fill(); ctx.arc(130, 75, 45, 0, 2 * math.pi); ctx.fill()
    ctx.restore()

def fb_l10(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    car(ctx, 540, 1000, 1.3)
    bubble(ctx, 540, 560, 600, 150, "\"Can I borrow\nyour car?\"", 50, tail=(0, 1))
    a, sc = popin(lt, 0.3)
    if a > 0: cross(ctx, 540, 1000, 1.6 * sc, CORAL, a)
    surf.flush()

def fb_l11(f, lt, d): cta(f, lt, d, "TRY IT TOMORROW.\nDID IT WORK?")

# ================================================================== VIDEO: shower ideas
def shower(ctx, lt, expr="happy", bulb=0.0, cap=True):
    fillc(ctx, (0.55, 0.75, 0.85)); ctx.rectangle(80, 380, 920, 1500); ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.35); ctx.set_line_width(4)
    for x in range(80, 1001, 115): ctx.move_to(x, 380); ctx.line_to(x, 1880); ctx.stroke()
    for y in range(380, 1881, 115): ctx.move_to(80, y); ctx.line_to(1000, y); ctx.stroke()
    fillc(ctx, (0.75, 0.78, 0.85)); ctx.rectangle(520, 380, 30, 160); ctx.fill(); ctx.save(); ctx.translate(535, 560); ctx.scale(1.6, 0.5); ctx.arc(0, 0, 60, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    person(ctx, P(0, (0.22, 0.14, 0.09), SKIN[0], "short"), 540, 1520, 1.3, expr, la=(2.4, 1.0), ra=(-2.4, -1.0), look=(0, -1), blink=blinking(lt))
    r = np.random.default_rng(int(lt * 20))
    ctx.set_source_rgba(0.85, 0.95, 1.0, 0.7); ctx.set_line_width(5)
    for k in range(40):
        x = 440 + r.uniform(0, 200); y = r.uniform(600, 1300)
        ctx.move_to(x, y); ctx.line_to(x - 6, y + 50); ctx.stroke()
    # curtain
    fillc(ctx, (0.95, 0.55, 0.6)); ctx.move_to(80, 1450)
    for x in list(range(80, 1001, 60)) + [1000]: ctx.line_to(x, 1450 + 20 * math.sin(x / 40 + lt * 2))
    ctx.line_to(1000, 1920); ctx.line_to(80, 1920); ctx.close_path(); ctx.fill()
    if bulb > 0:
        ctx.save(); ctx.translate(540, 300); ctx.scale(bulb, bulb)
        fillc(ctx, YEL, 0.25); ctx.arc(0, 0, 170, 0, 2 * math.pi); ctx.fill()
        fillc(ctx, YEL); ctx.arc(0, 0, 90, 0, 2 * math.pi); ctx.fill(); rrect(ctx, -42, 70, 84, 70, 12); ctx.fill()
        ctx.restore()

def sh_l0(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    a, sc = popin(lt, d * 0.4)
    shower(ctx, lt, "shock" if a > 0 else "happy", sc if a > 0 else 0)
    surf.flush()

def sh_l1(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    for k in range(6):
        y = 640 + (lt * 300 + k * 90) % 400
        fillc(ctx, SKY); ctx.save(); ctx.translate(300 + (k % 3) * 40, y); ctx.scale(1, 1.4); ctx.arc(0, 0, 26, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    a1, s1 = popin(lt, 0.3)
    if a1 > 0: cross(ctx, 330, 1250, 1.0 * s1, CORAL, a1)
    brain(ctx, 780, 850, 0.7, glow=0.8)
    a2, s2 = popin(lt, d * 0.5)
    if a2 > 0: check(ctx, 780, 1250, 1.0 * s2, MINT, a2)
    surf.flush()

def sh_l2(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    shower(ctx, lt, "happy")
    for k in range(3):
        ph = (lt * 0.4 + k / 3) % 1
        bubble(ctx, 300 + k * 240, 900 - ph * 500, 120 + 40 * ph, 80 + 30 * ph, None, think=True, a=0.8 * (1 - ph))
    surf.flush()

def sh_l3(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    kinds = ["star", "ball", "cup", "book", "phone", "key"]
    for k in range(6):
        ang = lt * 0.5 + k * math.pi / 3
        x = 540 + math.cos(ang) * 330; y = 960 + math.sin(ang) * 520
        fillc(ctx, WHITE, 0.95); ctx.save(); ctx.translate(x, y); ctx.scale(1.3, 1); ctx.arc(0, 0, 90, 0, 2 * math.pi); ctx.restore(); ctx.fill()
        icon(ctx, kinds[k], x, y, 0.9, [YEL, CORAL, SKY, MINT, (0.6, 0.5, 0.9), CORAL][k])
    title(ctx, "WANDERING", lt, 0.1, 360, 96, SKY)
    surf.flush()

def sh_l4(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    r = np.random.default_rng(6)
    pts = [(r.uniform(150, 930), r.uniform(560, 1500)) for _ in range(12)]
    u = ease(prog(lt, 0.2, d * 0.8))
    edges = [(i, (i * 5 + 3) % 12) for i in range(12)] + [(i, (i + 1) % 12) for i in range(0, 12, 2)]
    for k, (i, j) in enumerate(edges):
        a = clamp(u * len(edges) - k)
        if a <= 0: continue
        (x1, y1), (x2, y2) = pts[i], pts[j]
        ctx.set_source_rgba(*YEL, a); ctx.set_line_width(5); ctx.move_to(x1, y1); ctx.line_to(x1 + (x2 - x1) * a, y1 + (y2 - y1) * a); ctx.stroke()
    for (x, y) in pts:
        fillc(ctx, WHITE); ctx.arc(x, y, 18, 0, 2 * math.pi); ctx.fill()
    if u >= 1:
        fillc(ctx, YEL, 0.3); ctx.arc(540, 1030, 300, 0, 2 * math.pi); ctx.fill()
    title(ctx, "NEW CONNECTIONS", lt, 0.1, 380, 74, YEL)
    surf.flush()

def sh_l5(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    person(ctx, ME, 540, 1500, 1.1, "worried", la=(0.7, 1.7), ra=(-0.7, -1.7), look=(0, 1), blink=blinking(lt))
    fillc(ctx, (0.55, 0.38, 0.28)); rrect(ctx, 140, 1330, 800, 40, 16); ctx.fill()
    fillc(ctx, (0.95, 0.95, 0.97)); rrect(ctx, 400, 1260, 280, 70, 10); ctx.fill()
    if lt < d * 0.5: text(ctx, "?", 540, 600, 200, YEL, 1, outline=12)
    else:
        a, sc = popin(lt, d * 0.5)
        ctx.save(); ctx.translate(540, 600); ctx.scale(sc, sc)
        fillc(ctx, MINT, a); ctx.arc(0, 0, 140, 0, 2 * math.pi); ctx.fill(); fillc(ctx, WHITE, a); ctx.rectangle(-50, -60, 32, 120); ctx.fill(); ctx.rectangle(18, -60, 32, 120); ctx.fill()
        ctx.restore()
        text(ctx, "BREAK", 540, 820, 70, MINT, a, outline=8)
    surf.flush()

def sh_l6(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    bars_v(ctx, 540, 1450, [4, 4.5, 8], ["HARD\nTASK", "REST", "EASY\nTASK"], [CORAL, SKY, YEL], lt, 8, w=220, gap=60, hmax=700)
    a, sc = popin(lt, 1.4)
    if a > 0:
        ctx.save(); ctx.translate(820, 620); ctx.scale(sc * 0.7, sc * 0.7)
        fillc(ctx, YEL, a); ctx.arc(0, 0, 90, 0, 2 * math.pi); ctx.fill(); rrect(ctx, -42, 70, 84, 70, 12); ctx.fill()
        ctx.restore()
    title(ctx, "MOST CREATIVE", lt, 0.05, 350, 80)
    surf.flush()

def sh_l7(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    labels_ = ["WALKING", "GARDENING", "SHOWERING"]
    for k, lab in enumerate(labels_):
        a, sc = popin(lt, 0.2 + k * 0.45)
        if a <= 0: continue
        y = 640 + k * 380
        fillc(ctx, (1, 1, 1), 0.08 * a); rrect(ctx, 120, y - 140, 840, 280, 40); ctx.fill()
        if k == 0: person(ctx, ME, 270, y + 80, 0.35, "happy", step=lt * 9, blink=blinking(lt))
        elif k == 1:
            fillc(ctx, (0.3, 0.7, 0.35)); [ctx.arc(230 + j * 50, y + 20 - 30 * (j % 2), 30, 0, 2 * math.pi) for j in range(4)]; ctx.fill()
            fillc(ctx, CORAL); ctx.arc(250, y - 20, 18, 0, 2 * math.pi); ctx.fill()
        else:
            fillc(ctx, (0.75, 0.78, 0.85)); ctx.save(); ctx.translate(270, y - 40); ctx.scale(1.6, 0.5); ctx.arc(0, 0, 50, 0, 2 * math.pi); ctx.restore(); ctx.fill()
            ctx.set_source_rgba(*SKY, 1); ctx.set_line_width(5)
            for j in range(6): ctx.move_to(220 + j * 20, y); ctx.line_to(215 + j * 20, y + 80); ctx.stroke()
        text(ctx, lab, 600, y - 6, 58, WHITE, a, align="center")
        check(ctx, 880, y, 0.6 * sc, MINT, a)
    title(ctx, "MODERATELY ENGAGING", lt, 0.05, 330, 60, YEL)
    surf.flush()

def sh_l8(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    fillc(ctx, (1, 1, 1), 0.15); rrect(ctx, 140, 940, 800, 40, 20); ctx.fill()
    for k, (lab, col) in enumerate((("TOO BORING", SKY), ("JUST RIGHT", MINT), ("TOO HARD", CORAL))):
        fillc(ctx, col); rrect(ctx, 140 + k * 267, 940, 266, 40, 20); ctx.fill()
        text(ctx, lab, 273 + k * 267, 1040, 36, col)
    kx = 140 + 800 * (0.5 + 0.45 * math.sin(lt * 1.6))
    fillc(ctx, WHITE); ctx.arc(kx, 960, 40, 0, 2 * math.pi); ctx.fill()
    zone = (kx - 140) / 800
    msg = "NOWHERE" if zone < 0.33 else ("WANDERS" if zone < 0.67 else "STUCK")
    text(ctx, msg, 540, 640, 96, MINT if msg == "WANDERS" else CORAL, outline=10)
    surf.flush()

def sh_l9(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    sh = 6 * math.sin(lt * 25)
    person(ctx, ME, 380 + sh, 1580, 1.0, "angry", la=(1.5, 0.2), ra=(-1.5, -0.2), lean=0.15, blink=blinking(lt))
    fillc(ctx, (0.5, 0.52, 0.62)); rrect(ctx, 640, 900, 340, 700, 20); ctx.fill()
    a, sc = popin(lt, d * 0.4)
    if a > 0:
        ctx.save(); ctx.translate(540, 500); ctx.scale(sc, sc)
        fillc(ctx, CORAL, a)
        for k in range(8):
            ang = k * math.pi / 4 + math.pi / 8
            (ctx.move_to if k == 0 else ctx.line_to)(math.cos(ang) * 150, math.sin(ang) * 150)
        ctx.close_path(); ctx.fill()
        text(ctx, "STOP", 0, -6, 76, WHITE, a)
        ctx.restore()
    surf.flush()

def sh_l10(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    fillc(ctx, (0.25, 0.55, 0.35)); ctx.rectangle(0, 1500, W, 420); ctx.fill()
    for k in range(3):
        x = (200 + k * 380 - lt * 120) % 1300 - 100
        fillc(ctx, (0.45, 0.3, 0.2)); ctx.rectangle(x - 15, 1250, 30, 260); ctx.fill()
        fillc(ctx, (0.3, 0.65, 0.35)); ctx.arc(x, 1200, 120, 0, 2 * math.pi); ctx.fill()
    person(ctx, ME, 540, 1340, 0.85, "happy", step=lt * 8, blink=blinking(lt), la=(0.3 * math.sin(lt * 8), 0.2), ra=(-0.3 * math.sin(lt * 8), -0.2))
    a, sc = popin(lt, d * 0.5)
    if a > 0:
        ctx.save(); ctx.translate(540, 560); ctx.scale(sc, sc)
        fillc(ctx, YEL, 0.25 * a); ctx.arc(0, 0, 170, 0, 2 * math.pi); ctx.fill()
        fillc(ctx, YEL, a); ctx.arc(0, 0, 90, 0, 2 * math.pi); ctx.fill(); rrect(ctx, -42, 70, 84, 70, 12); ctx.fill()
        ctx.restore()
    surf.flush()

def sh_l11(f, lt, d): cta(f, lt, d, "YOUR BEST\nSHOWER IDEA?")

VIDEOS.update({
    "psy_yawn": [y_l0, y_l1, y_l2, y_l3, y_l4, y_l5, y_l6, y_l7, y_l8, y_l9, y_l10, y_l11],
    "psy_tickle": [k_l0, k_l1, k_l2, k_l3, k_l4, k_l5, k_l6, k_l7, k_l8, k_l9, k_l10, k_l11],
    "psy_phantom": [ph_l0, ph_l1, ph_l2, ph_l3, ph_l4, ph_l5, ph_l6, ph_l7, ph_l8, ph_l9, ph_l10, ph_l11],
    "psy_favor": [fb_l0, fb_l1, fb_l2, fb_l3, fb_l4, fb_l5, fb_l6, fb_l7, fb_l8, fb_l9, fb_l10, fb_l11],
    "psy_shower": [sh_l0, sh_l1, sh_l2, sh_l3, sh_l4, sh_l5, sh_l6, sh_l7, sh_l8, sh_l9, sh_l10, sh_l11],
})
