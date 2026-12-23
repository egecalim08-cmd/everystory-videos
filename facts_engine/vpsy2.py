"""Second batch of 2D psychology explainers: doorway effect, earworms, spotlight effect."""
import math, numpy as np, cairo
from vpsy import *

GRAY = (0.75, 0.78, 0.86)
WALL1 = (0.2, 0.26, 0.48); WALL2 = (0.26, 0.2, 0.42); FLOOR = (0.14, 0.16, 0.3)

def rooms(ctx, door_open=1.0, label=True):
    fillc(ctx, WALL1); ctx.rectangle(0, 700, 540, 1000); ctx.fill()
    fillc(ctx, WALL2); ctx.rectangle(540, 700, 540, 1000); ctx.fill()
    fillc(ctx, FLOOR); ctx.rectangle(0, 1680, W, 240); ctx.fill()
    # wall with doorway in the middle
    fillc(ctx, (0.1, 0.12, 0.25)); ctx.rectangle(500, 700, 80, 1000); ctx.fill()
    fillc(ctx, (0.08, 0.08, 0.14)); ctx.rectangle(470, 1060, 140, 620); ctx.fill()
    fillc(ctx, (0.55, 0.38, 0.28)); ctx.rectangle(458, 1045, 164, 18); ctx.fill(); ctx.rectangle(458, 1045, 18, 640); ctx.fill(); ctx.rectangle(604, 1045, 18, 640); ctx.fill()
    # open door leaf
    w = 140 * (1 - 0.75 * door_open)
    fillc(ctx, (0.72, 0.5, 0.34)); ctx.rectangle(476, 1063, w, 617); ctx.fill()
    # living room: sofa + lamp ; kitchen: fridge
    fillc(ctx, (0.85, 0.42, 0.4)); rrect(ctx, 60, 1480, 300, 160, 30); ctx.fill(); rrect(ctx, 40, 1420, 70, 220, 24); ctx.fill()
    fillc(ctx, (0.9, 0.9, 0.95)); rrect(ctx, 860, 1180, 170, 500, 20); ctx.fill()
    ctx.set_source_rgb(0.6, 0.62, 0.7); ctx.set_line_width(6); ctx.move_to(870, 1360); ctx.line_to(1020, 1360); ctx.stroke()
    ctx.rectangle(880, 1250, 8, 70); ctx.fill(); ctx.rectangle(880, 1400, 8, 90); ctx.fill()
    if label:
        text(ctx, "LIVING ROOM", 260, 790, 40, (0.8, 0.85, 1), 0.7)
        text(ctx, "KITCHEN", 820, 790, 40, (0.8, 0.85, 1), 0.7)

def walker(ctx, x, lt, moving=True, expr="neutral", look=(1, 0), y=1690, s=0.85, flip=False):
    ph = lt * 9 if moving else None
    bob = abs(math.sin(lt * 9)) * 10 if moving else 0
    person(ctx, ME, x, y - 190 * s - bob, s, expr, la=(0.25 * math.sin(lt * 9) if moving else 0.12, 0.2), ra=(-0.25 * math.sin(lt * 9) if moving else -0.12, -0.2),
           look=look, blink=blinking(lt), step=ph)

def item_icon(ctx, kind, x, y, s, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    if kind == "glasses":
        ctx.set_source_rgba(0.15, 0.15, 0.2, a); ctx.set_line_width(12)
        ctx.arc(-50, 0, 38, 0, 2 * math.pi); ctx.stroke(); ctx.arc(50, 0, 38, 0, 2 * math.pi); ctx.stroke()
        ctx.move_to(-12, -6); ctx.line_to(12, -6); ctx.stroke()
    elif kind == "charger":
        fillc(ctx, (0.95, 0.95, 0.97), a); rrect(ctx, -40, -50, 80, 70, 14); ctx.fill()
        ctx.set_source_rgba(0.6, 0.6, 0.65, a); ctx.set_line_width(10); ctx.move_to(0, 20); ctx.curve_to(0, 80, 60, 60, 70, 110); ctx.stroke()
    ctx.restore()

# ================================================================== VIDEO 7: doorway effect
def d_l0(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    rooms(ctx)
    u = prog(lt, 0.2, d * 0.55)
    x = lerp(250, 760, ease(u))
    moving = 0.02 < u < 0.98
    walker(ctx, x, lt, moving, "neutral" if u < 1 else "worried", look=(1, 0) if u < 1 else (0, -1))
    if u < 0.6:
        bubble(ctx, x + 40, 900, 330, 130, "Charger!", 48, tail=(-0.3, 1), think=True, a=1 - clamp((u - 0.4) * 5))
    if u >= 1:
        a, sc = popin(lt, d * 0.58)
        text(ctx, "?", 760, 830, int(200 * sc), YEL, a, outline=14)
    surf.flush()

def door_icon(ctx, x, y, s, open_=0.4, col=(0.72, 0.5, 0.34)):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    fillc(ctx, (0.08, 0.08, 0.14)); ctx.rectangle(-110, -230, 220, 460); ctx.fill()
    fillc(ctx, (0.55, 0.38, 0.28)); ctx.rectangle(-130, -250, 260, 24); ctx.fill(); ctx.rectangle(-130, -250, 24, 480); ctx.fill(); ctx.rectangle(106, -250, 24, 480); ctx.fill()
    w = 220 * (1 - 0.8 * open_)
    fillc(ctx, col); ctx.rectangle(-110, -226, w, 456); ctx.fill()
    fillc(ctx, YEL); ctx.arc(-110 + w - 26, 0, 12, 0, 2 * math.pi); ctx.fill()
    fillc(ctx, YEL, 0.25 * open_); ctx.move_to(-110 + w, -226); ctx.line_to(110, -226); ctx.line_to(110, 230); ctx.line_to(-110 + w, 230); ctx.close_path(); ctx.fill()
    ctx.restore()

def d_l1(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    a, sc = popin(lt, 0.0, 0.3)
    door_icon(ctx, 540, 980, 1.3 * sc, 0.3 + 0.2 * math.sin(lt * 2))
    title(ctx, "THE DOORWAY", lt, 0.15, 330, 92)
    title(ctx, "EFFECT", lt, 0.3, 450, 92)
    surf.flush()

def film_frame(ctx, x, y, w, h, kind, a=1.0, label_=None):
    fillc(ctx, (0.1, 0.1, 0.12), a); rrect(ctx, x - w / 2, y - h / 2, w, h, 10); ctx.fill()
    for k in range(4):
        fillc(ctx, (0.9, 0.9, 0.95), a)
        ctx.rectangle(x - w / 2 + 14 + k * (w - 28) / 4 + 6, y - h / 2 + 8, 22, 16); ctx.fill()
        ctx.rectangle(x - w / 2 + 14 + k * (w - 28) / 4 + 6, y + h / 2 - 24, 22, 16); ctx.fill()
    fillc(ctx, {"living": WALL1, "kitchen": WALL2, "street": (0.25, 0.45, 0.6), "bed": (0.1, 0.12, 0.3)}[kind], a)
    ctx.rectangle(x - w / 2 + 14, y - h / 2 + 34, w - 28, h - 68); ctx.fill()
    if kind == "living": fillc(ctx, (0.85, 0.42, 0.4), a); rrect(ctx, x - 60, y + 10, 120, 50, 14); ctx.fill()
    if kind == "kitchen": fillc(ctx, (0.9, 0.9, 0.95), a); rrect(ctx, x + 10, y - 50, 60, 110, 8); ctx.fill()
    if kind == "street": fillc(ctx, YEL, a); ctx.arc(x + 50, y - 30, 22, 0, 2 * math.pi); ctx.fill()
    if kind == "bed": fillc(ctx, (0.95, 0.95, 0.85), a); ctx.arc(x + 40, y - 30, 18, 0, 2 * math.pi); ctx.fill()
    if label_: text(ctx, label_, x, y + h / 2 + 40, 36, WHITE, a)

def d_l2(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    u = ease(prog(lt, 0.2, d * 0.45))
    kinds = ["living", "kitchen", "street", "bed"]
    gap = 40 * u
    for i, k in enumerate(kinds):
        y = 600 + i * (230 + gap)
        film_frame(ctx, 540, y, 520, 230, k, 1)
    if u > 0.9:
        a = clamp((u - 0.9) * 10)
        for i in range(3):
            y = 600 + i * (230 + gap) + 115 + gap / 2
            ctx.set_source_rgba(*CORAL, a); ctx.set_line_width(6); ctx.set_dash([14, 10]); ctx.move_to(220, y); ctx.line_to(860, y); ctx.stroke(); ctx.set_dash([])
            text(ctx, "✂", 190, y - 4, 54, CORAL, a, font="DejaVu Sans")
    title(ctx, "CUT INTO SCENES", lt, d * 0.5, 330, 74)
    surf.flush()

def d_l3(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    o = ease(prog(lt, 0.2, 1.0))
    door_icon(ctx, 540, 1060, 1.35, o)
    a, sc = popin(lt, 0.8)
    if a > 0:
        ctx.save(); ctx.translate(540, 520); ctx.scale(sc, sc)
        fillc(ctx, (0.1, 0.1, 0.12), a); rrect(ctx, -220, -40, 440, 210, 18); ctx.fill()
        for k in range(6):
            fillc(ctx, WHITE if k % 2 == 0 else (0.1, 0.1, 0.12), a); ctx.move_to(-220 + k * 74, -40); ctx.line_to(-170 + k * 74, -110); ctx.line_to(-120 + k * 74, -110); ctx.line_to(-170 + k * 74, -40); ctx.close_path(); ctx.fill()
        text(ctx, "SCENE 2", 0, 60, 70, WHITE, a)
        ctx.restore()
    surf.flush()

def cabinet(ctx, x, y, open_=0.0):
    fillc(ctx, (0.55, 0.6, 0.72)); rrect(ctx, x - 230, y - 300, 460, 620, 20); ctx.fill()
    for k in range(3):
        yy = y - 260 + k * 200
        dx = (60 * open_) if k == 0 else 0
        fillc(ctx, (0.68, 0.73, 0.85)); rrect(ctx, x - 200, yy + dx * 0, 400, 170, 14); ctx.fill()
        fillc(ctx, (0.35, 0.38, 0.5)); rrect(ctx, x - 60, yy + 70, 120, 26, 10); ctx.fill()
    if open_ > 0:
        fillc(ctx, (0.75, 0.8, 0.92)); rrect(ctx, x - 210, y - 300 - 120 * open_, 420, 120 * open_ + 20, 12); ctx.fill()

def d_l4(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    u = ease(prog(lt, 0.3, d * 0.75))
    o = 1 - ease(prog(lt, d * 0.75, d * 0.9))
    cabinet(ctx, 540, 1250, o * (1 if lt > 0.2 else lt / 0.2))
    fy = lerp(560, 1010, u); s = lerp(1.0, 0.55, u)
    if u < 1:
        film_frame(ctx, 540, fy, 460 * s, 230 * s, "living", 1)
        item_icon(ctx, "charger", 540 - 40 * s, fy, 0.8 * s)
    if u < 0.2:
        text(ctx, "+ WHAT YOU CAME FOR", 540, 400, 52, YEL, 1 - u * 5, outline=8)
    title(ctx, "FILED AWAY", lt, d * 0.8, 380, 84, CORAL)
    surf.flush()

def d_l5(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    for row, (yy, has_door, mem, col) in enumerate(((760, True, 0.45, CORAL), (1260, False, 0.85, MINT))):
        fillc(ctx, (1, 1, 1), 0.07); rrect(ctx, 60, yy - 200, 960, 400, 30); ctx.fill()
        if has_door: door_icon(ctx, 470, yy + 10, 0.55, 0.9)
        u = prog(lt, 0.2, d * 0.6)
        x = lerp(150, 760, ease(u))
        person(ctx, ME if row == 0 else P(1, (0.12, 0.09, 0.08), MINT, "long"), x, yy + 20, 0.45, "neutral", look=(1, 0), blink=blinking(lt, row),
               step=lt * 9 if 0.02 < u < 0.98 else None)
        v = ease(prog(lt, d * 0.6, d * 0.85)) * mem
        fillc(ctx, (1, 1, 1), 0.15); rrect(ctx, 830, yy - 150, 60, 300, 20); ctx.fill()
        fillc(ctx, col); rrect(ctx, 830, yy + 150 - 300 * v, 60, max(300 * v, 1), 20); ctx.fill()
        text(ctx, "MEMORY", 860, yy + 190, 30, WHITE, 0.8)
    text(ctx, "WITH A DOOR", 300, 590, 44, CORAL, 1, outline=6)
    text(ctx, "SAME DISTANCE, NO DOOR", 400, 1090, 44, MINT, 1, outline=6)
    if lt > d * 0.85: text(ctx, "FORGOT MORE", 540, 380, 80, CORAL, clamp((lt - d * 0.85) * 5), outline=10)
    surf.flush()

def d_l6(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    fillc(ctx, (0.2, 0.2, 0.25)); rrect(ctx, 110, 620, 860, 640, 40); ctx.fill()
    fillc(ctx, (0.05, 0.25, 0.2)); rrect(ctx, 150, 660, 780, 560, 20); ctx.fill()
    fillc(ctx, (0.2, 0.2, 0.25)); ctx.rectangle(480, 1260, 120, 120); ctx.fill(); rrect(ctx, 340, 1370, 400, 40, 18); ctx.fill()
    # pixel world
    P_ = 20
    for gx in range(39):
        fillc(ctx, (0.15, 0.55, 0.3)); ctx.rectangle(150 + gx * P_, 1100, P_ - 2, P_ - 2); ctx.fill()
    fillc(ctx, (0.6, 0.35, 0.2)); ctx.rectangle(520, 900, 80, 200); ctx.fill()
    fillc(ctx, (0.1, 0.1, 0.1)); ctx.rectangle(530, 910, 60, 190); ctx.fill()
    u = prog(lt, 0.2, d * 0.8)
    px = lerp(220, 820, ease(u)); hop = abs(math.sin(lt * 10)) * 10
    fillc(ctx, (0.43, 0.76, 1.0)); ctx.rectangle(px, 1020 - hop, 40, 60); ctx.fill()
    fillc(ctx, (0.98, 0.8, 0.66)); ctx.rectangle(px + 4, 980 - hop, 32, 40); ctx.fill()
    if u > 0.6:
        text(ctx, "?", px + 20, 920, 80, YEL, clamp((u - 0.6) * 5), outline=8)
    text(ctx, "LEVEL 1", 260, 720, 36, MINT, 0.9, font="DejaVu Sans Mono")
    title(ctx, "EVEN IN A GAME", lt, 0.2, 400, 84)
    surf.flush()

def d_l7(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    rooms(ctx)
    u = prog(lt, 0.1, d * 0.6)
    x = lerp(760, 250, ease(u))
    walker(ctx, x, lt, 0.02 < u < 0.98, "happy" if u >= 1 else "worried", look=(-1, 0))
    if u >= 1:
        a, sc = popin(lt, d * 0.62)
        ctx.save(); ctx.translate(260, 860); ctx.scale(sc, sc)
        fillc(ctx, YEL, a); ctx.arc(0, 0, 70, 0, 2 * math.pi); ctx.fill(); rrect(ctx, -34, 50, 68, 60, 10); ctx.fill()
        ctx.restore()
        bubble(ctx, 640, 900, 460, 150, "\"THE CHARGER!\"", 54, tail=(-0.6, 1), col=YEL, a=a)
    surf.flush()

def d_l8(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    u = ease(prog(lt, 0.1, d * 0.8))
    cabinet(ctx, 540, 1250, 1.0)
    fy = lerp(1010, 560, u); s = lerp(0.55, 1.0, u)
    film_frame(ctx, 540, fy, 460 * s, 230 * s, "living", 1)
    item_icon(ctx, "charger", 540 - 40 * s, fy, 0.8 * s)
    if u >= 1: check(ctx, 820, 470, 0.8, MINT)
    title(ctx, "SCENE REOPENED", lt, d * 0.5, 330, 74, MINT)
    surf.flush()

def d_l9(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    rooms(ctx, label=False)
    walker(ctx, 760, lt, False, "worried", look=(math.sin(lt * 3), -0.5))
    for k in range(3):
        a = clamp((lt - k * 0.3) / 0.3)
        text(ctx, "?", 640 + k * 120, 900 - k * 40 + 10 * math.sin(lt * 4 + k), 110, YEL, a, outline=10)
    surf.flush()

def d_l10(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    door_icon(ctx, 760, 1180, 1.15, 0.15)
    # the door's guilty little face
    fillc(ctx, (0.15, 0.1, 0.08)); ctx.arc(720, 1100, 10, 0, 2 * math.pi); ctx.fill(); ctx.arc(790, 1100, 10, 0, 2 * math.pi); ctx.fill()
    ctx.set_line_width(6); ctx.arc(755, 1160, 22, 1.15 * math.pi, 1.85 * math.pi); ctx.stroke()
    person(ctx, ME, 300, 1500, 0.95, "angry", la=(0.2, 0.2), ra=(-1.55, -0.1), look=(1, 0), blink=blinking(lt))
    a, sc = popin(lt, d * 0.45)
    if a > 0: text(ctx, "BLAME THE DOOR", 540, 420, int(86 * sc), CORAL, a, outline=12)
    surf.flush()

def d_l11(f, lt, d): cta(f, lt, d, "DID THIS HAPPEN\nTO YOU TODAY?")

# ================================================================== VIDEO 8: earworm
def note_glyph(ctx, x, y, s, col=YEL, a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    fillc(ctx, col, a); ctx.save(); ctx.rotate(-0.4); ctx.scale(1.3, 1); ctx.arc(0, 0, 18, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    ctx.rectangle(16, -70, 8, 70); ctx.fill(); ctx.move_to(24, -70); ctx.curve_to(50, -60, 50, -35, 40, -25); ctx.set_line_width(8); ctx.set_source_rgba(*col, a); ctx.stroke()
    ctx.restore()

def notes_orbit(ctx, cx, cy, r, lt, n=6, a=1.0, speed=1.6):
    for k in range(n):
        ang = lt * speed + k * 2 * math.pi / n
        note_glyph(ctx, cx + math.cos(ang) * r, cy + math.sin(ang) * r * 0.45, 0.9, [YEL, MINT, CORAL, SKY][k % 4], a)

def e_l0(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    person(ctx, ME, 540, 1540, 1.2, "angry", la=(2.7, 0.6), ra=(-2.7, -0.6), look=(0, -1), blink=blinking(lt), tilt=0.05 * math.sin(lt * 6))
    notes_orbit(ctx, 540, 1080, 300, lt)
    text(ctx, "♪ LA LA LA ♪", 540, 520, 64, YEL, 0.6 + 0.4 * math.sin(lt * 6), font="DejaVu Sans", outline=8)
    surf.flush()

def worm(ctx, x, y, s, lt):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    for k in range(7):
        xx = k * 46; yy = 22 * math.sin(lt * 5 + k * 0.9)
        fillc(ctx, (1.0, 0.55, 0.65)); ctx.arc(xx, yy, 40 - k * 2, 0, 2 * math.pi); ctx.fill()
    fillc(ctx, WHITE); ctx.arc(-12, -14, 12, 0, 2 * math.pi); ctx.fill(); ctx.arc(14, -14, 12, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgb(0.1, 0.1, 0.1); ctx.arc(-10, -12, 6, 0, 2 * math.pi); ctx.fill(); ctx.arc(16, -12, 6, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgb(0.2, 0.2, 0.25); ctx.set_line_width(10); ctx.arc(0, -10, 52, math.pi * 1.05, math.pi * 1.95); ctx.stroke()
    fillc(ctx, (0.2, 0.2, 0.25)); rrect(ctx, -62, -20, 22, 40, 8); ctx.fill(); rrect(ctx, 40, -20, 22, 40, 8); ctx.fill()
    ctx.restore()

def e_l1(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    a, sc = popin(lt, 0.05)
    worm(ctx, 380, 820, 1.5 * sc, lt)
    note_glyph(ctx, 820, 700 + 20 * math.sin(lt * 4), 1.3)
    title(ctx, "EARWORM", lt, 0.1, 360, 100)
    days = "MTWTFSS"
    for k in range(7):
        x = 150 + k * 130
        fillc(ctx, (1, 1, 1), 0.1); rrect(ctx, x - 55, 1100, 110, 150, 20); ctx.fill()
        text(ctx, days[k], x, 1140, 40, WHITE, 0.8)
        if lt > d * 0.45 and k == int((lt * 3) % 7):
            note_glyph(ctx, x, 1215, 0.7, YEL)
    if lt > d * 0.45: text(ctx, "EVERY WEEK", 540, 1530, 70, YEL, clamp((lt - d * 0.45) * 4), outline=10)
    surf.flush()

def e_l2(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    r = np.random.default_rng(3)
    hs = r.uniform(0.2, 1.0, 46)
    seg = (20, 27)
    for k, h in enumerate(hs):
        x = 80 + k * 20
        on = seg[0] <= k < seg[1]
        hh = 260 * h * (0.7 + 0.3 * math.sin(lt * 8 + k)) if on else 260 * h
        fillc(ctx, YEL if on else (1, 1, 1), 1 if on else 0.25); rrect(ctx, x, 960 - hh / 2, 12, hh, 6); ctx.fill()
    u = ease(prog(lt, 0.3, 1.0))
    if u > 0:
        x0, x1 = 80 + seg[0] * 20 - 10, 80 + seg[1] * 20 + 2
        ctx.set_source_rgba(*CORAL, u); ctx.set_line_width(6); rrect(ctx, x0, 790, x1 - x0, 340, 20); ctx.stroke()
        ctx.arc((x0 + x1) / 2, 1250, 70, 0.2, 2 * math.pi - 0.4); ctx.stroke()
        fillc(ctx, CORAL, u); ctx.move_to((x0 + x1) / 2 + 70, 1220); ctx.line_to((x0 + x1) / 2 + 92, 1262); ctx.line_to((x0 + x1) / 2 + 46, 1262); ctx.close_path(); ctx.fill()
    title(ctx, "ONE CATCHY PART", lt, 0.4, 470, 78)
    surf.flush()

def e_l3(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    brain(ctx, 540, 830, 1.1, glow=0.6)
    fillc(ctx, (1, 1, 1), 0.15); rrect(ctx, 190, 1170, 700, 60, 30); ctx.fill()
    p = min(0.9, ease(prog(lt, 0.2, 1.2)) * 0.9)
    fillc(ctx, YEL); rrect(ctx, 190, 1170, 700 * p, 60, 30); ctx.fill()
    text(ctx, f"{int(p * 100)}%", 540, 1290, 60, YEL, outline=8)
    if p >= 0.89: text(ctx, "UNFINISHED", 540, 380, 84, CORAL, 0.7 + 0.3 * math.sin(lt * 6), outline=10)
    surf.flush()

def e_l4(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    press = (lt * 2.2) % 1 < 0.2
    s = 0.92 if press else 1.0
    ctx.save(); ctx.translate(540, 950); ctx.scale(s, s)
    fillc(ctx, CORAL); ctx.arc(0, 0, 230, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgb(1, 1, 1); ctx.set_line_width(36); ctx.arc(0, 0, 110, 0.6, 2 * math.pi - 0.2); ctx.stroke()
    fillc(ctx, WHITE); ctx.move_to(110 * math.cos(0.6) + 50, 110 * math.sin(0.6) - 10); ctx.line_to(110 * math.cos(0.6) - 40, 110 * math.sin(0.6) - 30); ctx.line_to(110 * math.cos(0.6) + 10, 110 * math.sin(0.6) + 70); ctx.close_path(); ctx.fill()
    ctx.restore()
    n = 40 + int(lt * 9)
    text(ctx, f"REPLAY ×{n}", 540, 440, 86, YEL, outline=10)
    surf.flush()

def gum(ctx, x, y, s, rot=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    fillc(ctx, MINT); rrect(ctx, -190, -60, 380, 120, 20); ctx.fill()
    fillc(ctx, WHITE); rrect(ctx, -150, -60, 50, 120, 6); ctx.fill()
    text(ctx, "GUM", 40, -4, 62, (0.05, 0.3, 0.2))
    ctx.restore()

def e_l5(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    a, sc = popin(lt, 0.1)
    gum(ctx, 540, 800, 1.3 * sc, -0.15)
    title(ctx, "CHEW GUM", lt, 0.25, 420, 110, MINT)
    person(ctx, ME, 540, 1650, 0.9, "happy", talk=0.4 + 0.4 * math.sin(lt * 10), blink=blinking(lt))
    surf.flush()

def e_l6(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    title(ctx, "SONG IN THEIR HEAD", lt, 0.05, 320, 64, WHITE)
    for i, (lab, v, col) in enumerate((("NO GUM", 1.0, CORAL), ("CHEWING GUM", 0.66, MINT))):
        u = ease(prog(lt, 0.3 + i * 0.3, 1.2 + i * 0.3))
        x = 330 + i * 420
        n = int(9 * v * u)
        for k in range(n):
            note_glyph(ctx, x - 60 + (k % 3) * 60, 1350 - (k // 3) * 150, 0.9, col)
        text(ctx, lab, x, 1480, 46, col, outline=6)
    if lt > d * 0.65: text(ctx, "LESS OFTEN", 540, 520, 84, MINT, clamp((lt - d * 0.65) * 5), outline=10)
    surf.flush()

def e_l7(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    person(ctx, ME, 540, 1600, 1.15, "happy", talk=0.4 + 0.4 * math.sin(lt * 10), blink=blinking(lt))
    for k in range(2):
        ang = lt * (2 if k == 0 else -2.4)
        cx, cy, r = (400, 640) if k == 0 else (560, 760), 0, 0
        ctx.save(); ctx.translate(*cx); ctx.rotate(ang)
        fillc(ctx, (0.7, 0.75, 0.9))
        for j in range(8):
            ctx.save(); ctx.rotate(j * math.pi / 4); ctx.rectangle(-16, -90 + (k * 20), 32, 40); ctx.restore(); ctx.fill()
        ctx.arc(0, 0, 62 - k * 14, 0, 2 * math.pi); ctx.fill()
        ctx.restore()
    for k in range(3):
        note_glyph(ctx, 760 + k * 60, 620 - k * 40, 0.8, GRAY, 0.6 - 0.5 * clamp(lt / d))
    ctx.set_source_rgba(*CORAL, clamp(lt / d)); ctx.set_line_width(12); ctx.move_to(720, 520); ctx.line_to(920, 700); ctx.stroke()
    title(ctx, "BRAIN: BUSY", lt, 0.3, 330, 78, YEL)
    surf.flush()

def e_l8(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    fillc(ctx, (0.92, 0.94, 0.98)); rrect(ctx, 120, 560, 840, 760, 50); ctx.fill()
    fillc(ctx, (0.25, 0.3, 0.55)); rrect(ctx, 220, 640, 640, 380, 30); ctx.fill()
    note_glyph(ctx, 520, 860, 2.0, YEL)
    u = ease(prog(lt, 0.2, d * 0.9))
    fillc(ctx, (0.75, 0.78, 0.86)); rrect(ctx, 220, 1100, 640, 20, 10); ctx.fill()
    fillc(ctx, CORAL); rrect(ctx, 220, 1100, 640 * u, 20, 10); ctx.fill(); ctx.arc(220 + 640 * u, 1110, 22, 0, 2 * math.pi); ctx.fill()
    tsec = int(30 + 170 * u)
    ctx.select_font_face("Archivo Black"); ctx.set_font_size(32); fillc(ctx, (0.3, 0.3, 0.4))
    ctx.move_to(220, 1180); ctx.show_text(f"{tsec // 60}:{tsec % 60:02d}"); ctx.move_to(780, 1180); ctx.show_text("3:20"); ctx.new_path()
    if u >= 1: text(ctx, "THE END", 540, 1240, 64, MINT)
    title(ctx, "WHOLE SONG", lt, 0.2, 380, 90)
    surf.flush()

def e_l9(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    person(ctx, ME, 540, 1600, 1.15, "happy", blink=blinking(lt), look=(0, -1))
    u = ease(prog(lt, 0.1, d))
    for k in range(6):
        ang = k * 1.05
        r = 260 + 600 * u
        note_glyph(ctx, 540 + math.cos(ang) * r, 1000 - 300 * u + math.sin(ang) * r * 0.5, 0.9, [YEL, MINT, CORAL, SKY][k % 4], 1 - u)
    if u > 0.7: check(ctx, 540, 560, 1.0, MINT, clamp((u - 0.7) * 4))
    surf.flush()

def e_l10(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    letters = "PUZZLE"
    r = np.random.default_rng(int(lt * 2))
    order = list(range(6)) if lt > d * 0.5 else list(r.permutation(6))
    for i, k in enumerate(order):
        x = 160 + i * 152
        fillc(ctx, YEL); rrect(ctx, x - 65, 560, 130, 130, 22); ctx.fill()
        text(ctx, letters[k], x, 622, 80, (0.15, 0.15, 0.25))
    # difficulty slider
    fillc(ctx, (1, 1, 1), 0.15); rrect(ctx, 140, 1000, 800, 40, 20); ctx.fill()
    for k, (lab, col) in enumerate((("TOO EASY", SKY), ("JUST RIGHT", MINT), ("TOO HARD", CORAL))):
        fillc(ctx, col); rrect(ctx, 140 + k * 267, 1000, 266, 40, 20); ctx.fill()
        text(ctx, lab, 273 + k * 267, 1100, 36, col)
    kx = lerp(140, 540, ease(prog(lt, 0.3, 1.1)))
    fillc(ctx, WHITE); ctx.arc(kx, 1020, 40, 0, 2 * math.pi); ctx.fill()
    title(ctx, "STAY FOCUSED", lt, 0.2, 380, 84)
    surf.flush()

def e_l11(f, lt, d): cta(f, lt, d, "COMMENT\nYOUR SONG")

# ================================================================== VIDEO 9: spotlight effect
def crowd_row(ctx, y, lt, s=0.55, n=4, x0=150, dx=260, exprs=None, phones=False, lookx=0):
    people = [P(1, (0.12, 0.09, 0.08), CORAL, "long"), P(2, (0.1, 0.08, 0.06), MINT, "short"), P(0, (0.6, 0.35, 0.15), (0.8, 0.6, 1.0), "bun"), P(1, (0.3, 0.2, 0.1), YEL, "cap")]
    for k in range(n):
        x = x0 + k * dx
        e = exprs[k] if exprs else "neutral"
        person(ctx, people[k % 4], x, y, s, e, la=(0.5, 1.8) if phones else (0.1, 0.1), ra=(-0.5, -1.8) if phones else (-0.1, -0.1),
               look=(lookx, 1 if phones else 0), blink=blinking(lt, k + 1))
        if phones:
            fillc(ctx, (0.15, 0.15, 0.2)); rrect(ctx, x - 26 * s * 2, y - 230 * s * 1.1, 52 * s * 2, 80 * s * 2, 8); ctx.fill()
            fillc(ctx, SKY, 0.8); rrect(ctx, x - 20 * s * 2, y - 224 * s * 1.1, 40 * s * 2, 66 * s * 2, 6); ctx.fill()

def s_l0(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    crowd_row(ctx, 1000, lt, 0.5, 4, 160, 255, phones=True)
    u = prog(lt, 0.2, 1.4)
    trip = ease(prog(lt, 0.9, 1.3))
    x = lerp(220, 640, ease(min(u, 0.75) / 0.75))
    person(ctx, ME, x, 1560 + 80 * trip, 0.95, "shock" if trip > 0 else "neutral", la=(1.2 * trip, 0.4), ra=(-1.6 * trip, -0.4), lean=0.75 * trip,
           look=(1, 0), blink=blinking(lt), step=lt * 9 if trip == 0 else None, blush=trip)
    if trip >= 1:
        a, sc = popin(lt, 1.35)
        text(ctx, "*TRIP*", 760, 1300, int(80 * sc), CORAL, a, outline=10)
    surf.flush()

def spotlight(ctx, x, top, bottom, w, a=0.35):
    gr = cairo.LinearGradient(0, top, 0, bottom)
    gr.add_color_stop_rgba(0, 1, 0.95, 0.75, a * 1.2); gr.add_color_stop_rgba(1, 1, 0.95, 0.75, a * 0.6)
    ctx.move_to(x - 40, top); ctx.line_to(x + 40, top); ctx.line_to(x + w / 2, bottom); ctx.line_to(x - w / 2, bottom); ctx.close_path(); ctx.set_source(gr); ctx.fill()
    ctx.save(); ctx.translate(x, bottom); ctx.scale(1, 0.18); ctx.arc(0, 0, w / 2, 0, 2 * math.pi); ctx.restore(); fillc(ctx, (1, 0.95, 0.75), a); ctx.fill()

def s_l1(f, lt, d):
    bg(f, (0.03, 0.03, 0.08), (0.01, 0.01, 0.04), "dark"); surf, ctx = ctxf(f)
    on = ease(prog(lt, 0.1, 0.5))
    spotlight(ctx, 540, 200, 1720, 700, 0.4 * on)
    fillc(ctx, (0.3, 0.3, 0.35)); rrect(ctx, 480, 140, 120, 90, 16); ctx.fill()
    person(ctx, ME, 540, 1530, 1.0, "worried", blink=blinking(lt), blush=0.6 * on)
    title(ctx, "THE SPOTLIGHT", lt, 0.3, 360, 90, YEL)
    title(ctx, "EFFECT", lt, 0.45, 470, 90, YEL)
    surf.flush()

def eye(ctx, x, y, s, look=(0, 0), a=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    fillc(ctx, WHITE, a); ctx.save(); ctx.scale(1.6, 1); ctx.arc(0, 0, 30, 0, 2 * math.pi); ctx.restore(); ctx.fill()
    ctx.set_source_rgba(0.1, 0.1, 0.12, a); ctx.arc(look[0] * 12, look[1] * 8, 15, 0, 2 * math.pi); ctx.fill()
    ctx.restore()

def s_l2(f, lt, d):
    bg(f, (0.03, 0.03, 0.08), (0.01, 0.01, 0.04), "dark"); surf, ctx = ctxf(f)
    spotlight(ctx, 540, 200, 1720, 700, 0.45)
    person(ctx, ME, 540, 1530, 1.0, "scared", blink=blinking(lt), blush=0.8, look=(math.sin(lt * 3), 0))
    r = np.random.default_rng(8)
    for k in range(26):
        x, y = r.uniform(60, 1020), r.uniform(300, 1800)
        if abs(x - 540) < 260 + (y - 200) * 0.1: continue
        a = clamp((lt - k * 0.06) / 0.2)
        tx, ty = 540 - x, 1100 - y; n = math.hypot(tx, ty)
        eye(ctx, x, y, r.uniform(0.6, 1.1), (tx / n, ty / n), a)
    surf.flush()

def tshirt(ctx, x, y, s, print_=True):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    fillc(ctx, (0.95, 0.95, 0.97))
    ctx.move_to(-110, -120); ctx.line_to(-200, -60); ctx.line_to(-160, 10); ctx.line_to(-110, -20); ctx.line_to(-110, 150); ctx.line_to(110, 150)
    ctx.line_to(110, -20); ctx.line_to(160, 10); ctx.line_to(200, -60); ctx.line_to(110, -120); ctx.line_to(40, -120); ctx.curve_to(20, -80, -20, -80, -40, -120); ctx.close_path(); ctx.fill()
    if print_:
        fillc(ctx, (1, 0.8, 0.6)); ctx.arc(0, 10, 58, 0, 2 * math.pi); ctx.fill()
        fillc(ctx, (0.55, 0.3, 0.15)); ctx.arc(0, -10, 62, math.pi * 1.05, math.pi * 1.95); ctx.fill()
        ctx.set_source_rgb(0.1, 0.1, 0.1); ctx.arc(-20, 5, 7, 0, 2 * math.pi); ctx.fill(); ctx.arc(20, 5, 7, 0, 2 * math.pi); ctx.fill()
        ctx.set_line_width(6); ctx.arc(0, 25, 22, 0.15 * math.pi, 0.85 * math.pi); ctx.stroke()
        fillc(ctx, CORAL); heart(ctx, 70, 90, 0.35, CORAL); heart(ctx, -70, 90, 0.35, CORAL)
    ctx.restore()

def s_l3(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    u = ease(prog(lt, 0.2, d * 0.6))
    crowd_row(ctx, 980, lt, 0.48, 4, 160, 255, lookx=-0.5)
    fillc(ctx, (0.55, 0.38, 0.28))
    for k in range(4): rrect(ctx, 100 + k * 255, 1000, 120, 20, 8); ctx.fill()
    x = lerp(-150, 540, u)
    person(ctx, P(0, (0.22, 0.14, 0.09), (0.95, 0.95, 0.97), "short"), x, 1560, 0.95, "worried", look=(0, 0), blink=blinking(lt), step=lt * 9 if u < 0.98 else None, blush=0.7)
    if u > 0.4: tshirt(ctx, x, 1360, 0.45)
    title(ctx, "EMBARRASSING T-SHIRT", lt, 0.3, 360, 62)
    surf.flush()

def pie(ctx, x, y, r, frac, col, lt_u=1.0, label_=None):
    fillc(ctx, (1, 1, 1), 0.15); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.fill()
    fillc(ctx, col); ctx.move_to(x, y); ctx.arc(x, y, r, -math.pi / 2, -math.pi / 2 + 2 * math.pi * frac * lt_u); ctx.close_path(); ctx.fill()
    if label_: text(ctx, label_, x, y - 10, 110, WHITE, 1, outline=12)

def s_l4(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    bubble(ctx, 540, 900, 880, 820, None, think=True, tail=(0, 1))
    u = ease(prog(lt, 0.2, 1.0))
    pie(ctx, 540, 880, 300, 0.5, CORAL, u, f"{int(50 * u)}%")
    person(ctx, P(0, (0.22, 0.14, 0.09), (0.95, 0.95, 0.97), "short"), 540, 1800, 0.55, "worried", blink=blinking(lt))
    title(ctx, "THEIR GUESS", lt, 0.1, 330, 76)
    surf.flush()

def s_l5(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    u = ease(prog(lt, 0.4, 1.2))
    pie(ctx, 540, 960, 330, 0.23, MINT, u, f"{int(23 * u)}%")
    title(ctx, "REALITY", lt, 0.1, 400, 100, MINT)
    text(ctx, "vs 50% guessed", 540, 1400, 50, CORAL, clamp((lt - 1.0) * 3), outline=6)
    surf.flush()

def s_l6(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    people = [P(1, (0.12, 0.09, 0.08), CORAL, "long"), P(2, (0.1, 0.08, 0.06), MINT, "short"), P(0, (0.6, 0.35, 0.15), (0.8, 0.6, 1.0), "bun")]
    worries = ["My hair...", "Did I lock\nthe door?", "Exam!"]
    for k in range(3):
        x = 200 + k * 340
        person(ctx, people[k], x, 1600, 0.62, "worried", look=(0, -1), blink=blinking(lt, k))
        a, sc = popin(lt, 0.2 + k * 0.3)
        if a > 0:
            ctx.save(); ctx.translate(x, 900 - (k % 2) * 140); ctx.scale(sc, sc)
            bubble(ctx, 0, 0, 300, 170, worries[k], 36, think=True, tail=(0, 1), a=a)
            ctx.restore()
    title(ctx, "BUSY WITH THEMSELVES", lt, 0.1, 330, 62)
    surf.flush()

def s_l7(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    third = d / 3
    k = min(2, int(lt / third))
    if k == 0:
        person(ctx, ME, 540, 1560, 1.1, "worried", blink=blinking(lt), blush=0.5)
        fillc(ctx, ME.hair)
        for j in range(7):
            ang = -math.pi / 2 + (j - 3) * 0.35
            ctx.move_to(540 + math.cos(ang) * 60, 1080 + math.sin(ang) * 40); ctx.line_to(540 + math.cos(ang) * 150, 1050 + math.sin(ang) * 120); ctx.set_line_width(18); ctx.set_source_rgb(*ME.hair); ctx.stroke()
        title(ctx, "BAD HAIR DAY", lt, 0.05, 380, 80)
    elif k == 1:
        person(ctx, ME, 540, 1560, 1.1, "shock", blink=False, blush=0.8)
        bubble(ctx, 540, 700, 540, 170, "\"Love you!\"\n(to the waiter)", 44, tail=(0, 1), col=CORAL, txtcol=WHITE)
        title(ctx, "THAT WEIRD THING", lt - third, 0.05, 380, 70)
    else:
        person(ctx, ME, 540, 1560, 1.1, "worried", look=(0, 1), blink=blinking(lt), blush=0.5)
        fillc(ctx, (0.55, 0.3, 0.15), 0.85); ctx.save(); ctx.translate(500, 1400); ctx.scale(1.3, 1); ctx.arc(0, 0, 34, 0, 2 * math.pi); ctx.restore(); ctx.fill()
        ctx.arc(540, 1440, 16, 0, 2 * math.pi); ctx.fill()
        title(ctx, "THE STAIN", lt - 2 * third, 0.05, 380, 84)
    surf.flush()

def s_l8(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    # left: you remember (calendar flipping); right: others forgot (stopwatch)
    page = 1 + int(lt * 3)
    fillc(ctx, (0.95, 0.95, 0.97)); rrect(ctx, 120, 700, 360, 380, 30); ctx.fill()
    fillc(ctx, CORAL); rrect(ctx, 120, 700, 360, 100, 30); ctx.fill()
    text(ctx, "DAY", 300, 745, 44, WHITE); text(ctx, str(page), 300, 940, 150, (0.15, 0.15, 0.25))
    text(ctx, "YOU", 300, 1170, 62, CORAL, outline=8)
    stopwatch(ctx, 780, 900, 170, lt * 2.0, WHITE)
    text(ctx, "THEM", 780, 1170, 62, MINT, outline=8)
    u = clamp(lt / d)
    bubble(ctx, 780, 600, 240, 110, "...what?", 40, think=True, tail=(0, 1), a=0.4 + 0.6 * u)
    surf.flush()

def s_l9(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    person(ctx, ME, 540, 1560, 1.15, "worried" if lt < d * 0.5 else "happy", blink=blinking(lt), blush=1 - clamp(lt / d))
    a, sc = popin(lt, d * 0.45)
    if a > 0:
        ctx.save(); ctx.translate(540, 650); ctx.scale(sc, sc)
        fillc(ctx, YEL, a); ctx.arc(0, 0, 110, 0, 2 * math.pi); ctx.fill(); rrect(ctx, -50, 80, 100, 90, 14); ctx.fill()
        ctx.restore()
    surf.flush()

def poster(ctx, x, y, w, h, title_, a=1.0):
    fillc(ctx, (0.1, 0.1, 0.16), a); rrect(ctx, x - w / 2, y - h / 2, w, h, 20); ctx.fill()
    ctx.set_source_rgba(*YEL, a); ctx.set_line_width(8); rrect(ctx, x - w / 2, y - h / 2, w, h, 20); ctx.stroke()
    text(ctx, title_, x, y - h / 2 + 60, 44, YEL, a)

def s_l10(f, lt, d):
    bg(f); surf, ctx = ctxf(f)
    half = d * 0.48
    if lt < half:
        poster(ctx, 540, 1000, 820, 1240, "STARRING: YOU")
        spotlight(ctx, 540, 450, 1560, 560, 0.25)
        person(ctx, ME, 540, 1400, 1.15, "happy", la=(2.6, 0.4), ra=(-2.6, -0.4), blink=blinking(lt))
        title(ctx, "MAIN CHARACTER", lt, 0.1, 290, 76, YEL)
    else:
        poster(ctx, 540, 1000, 820, 1240, "STARRING: THEM")
        person(ctx, FR, 540, 1400, 1.15, "happy", la=(2.6, 0.4), ra=(-2.6, -0.4), blink=blinking(lt, 2))
        person(ctx, ME, 860, 1520, 0.32, "neutral", blink=blinking(lt))
        u = ease(prog(lt, half + 0.2, half + 0.6))
        ctx.set_source_rgba(*CORAL, u); ctx.set_line_width(6); ctx.arc(860, 1430, 90, 0, 2 * math.pi); ctx.stroke()
        if u > 0: text(ctx, "YOU", 860, 1290, 44, CORAL, u, outline=6)
        title(ctx, "JUST AN EXTRA", lt - half, 0.1, 290, 76, CORAL)
    surf.flush()

def s_l11(f, lt, d): cta(f, lt, d, "SEND THIS TO\nAN OVERTHINKER")

VIDEOS.update({
    "psy_doorway": [d_l0, d_l1, d_l2, d_l3, d_l4, d_l5, d_l6, d_l7, d_l8, d_l9, d_l10, d_l11],
    "psy_earworm": [e_l0, e_l1, e_l2, e_l3, e_l4, e_l5, e_l6, e_l7, e_l8, e_l9, e_l10, e_l11],
    "psy_spotlight": [s_l0, s_l1, s_l2, s_l3, s_l4, s_l5, s_l6, s_l7, s_l8, s_l9, s_l10, s_l11],
})
