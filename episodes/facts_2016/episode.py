"""Karanlık Bilgiler — "What If You Woke Up in 2016?" (cinematic 2.5D, standalone video, NOSTALGIC — not horror).

Usage (from the repo root, after tools/setup.sh):
  python3 episodes/facts_2016/episode.py stills      # QA frames -> out/stills
  python3 episodes/facts_2016/episode.py video       # full render + audio mix -> out/final.mp4

Fifth "What If You Woke Up In..." video. Ege's 11-sentence script is used word for word, voiced as 17 lines so the
scenes cut every 2-4 s ("2016", "500 million", "4.6 billion" are spelled out for the voice; captions show digits).
Tone (Ege, 3 Dec 2026): warm, bright, grainy "VSCO" nostalgia, happy people, cheerful music — no horror stingers.
Narrator: Callum with [warmly]/[excited] tags. Nothing copyrighted is drawn: the dog-ear filter, the photo feed, the
6-second loop app, the street-creature game and its creature are generic/invented (no logos, no real game creatures),
and the music is an original procedural pop loop (build_sfx).
Animation-quality rules: consistent scale, feet on the ground with contact shadows, one light direction per set
(outdoors: sun high on the left -> rim (-5, -3); bedroom: window on the right -> rim (+5, -3)), slow camera moves,
captions clear of faces, stills checked before render.
"""
import json, math, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'engine'))
import numpy as np
import cairo
from engine import *
from fact_sets import *
from fact_sets import _mixc
from lock_sets import classroom, STUDENTS
from cine import Episode, Cine, render_stills, render_video, load_audio, mix_audio, mux
from sfx import Track, SR

OUT = HERE / 'out'
DURS = json.load(open(HERE / 'vo' / 'durs.json'))
TEXT = json.load(open(HERE / 'lines.json'))
EP = Episode(TEXT, DURS, gaps={0: 0.2, 1: 0.15, 2: 0.2, 3: 0.05, 4: 0.2, 5: 0.1, 6: 0.35, 7: 0.1, 8: 0.45, 9: 0.1,
                               10: 0.35, 11: 0.15, 12: 0.2, 13: 0.2, 14: 0.3, 15: 0.25})
S, DURS, END, DUR = EP.S, EP.durs, EP.end, EP.dur
cine = Cine()
SUN_RIM = ('#FFE9C8', 0.4, -5, -3)          # outdoors: sun high on the left
WIN_RIM = ('#FFE2B8', 0.45, 5, -3)          # bedroom: window on the right
GOLD_RIM = ('#FFB27A', 0.5, -5, -2)
YOU = dict(LOOKS['you'], pack=None)
KID = [dict(st, pack=None) for st in STUDENTS]
BLONDE = dict(KID[1], jacket='#F4E6DC', jacket_dark='#E2CFC2')
CAP = 1660
CAPLOW = 1770
HZ = 1060
SK = YOU['skin']

def L(i):
    """(start, length incl. gap) of voice line i"""
    return S[i], (S[i + 1] if i + 1 < len(S) else END) - S[i]

def flash(ctx, lt, a=0.5, d=0.15, col='#FFFFFF'):
    if 0 <= lt < d:
        setc(ctx, col, a * (1 - lt / d)); ctx.rectangle(0, 0, W, H); ctx.fill()

def pose(**kw):
    return n16_pose(**kw)

def soft_bg(ctx, top, low):
    vgrad(ctx, 0, 0, W, H, top, low)

# ---------------------------------------------------------------- sleeper in bed
def you_in_bed(c, hx, hy, s, p):
    """you lying on your back, head centre at (hx, hy), legs to the right"""
    ctx = c
    ctx.save(); ctx.translate(hx + 260 * s, hy + 8 * s); ctx.rotate(-math.pi / 2)
    draw_character(ctx, 0, 190 * s, s, YOU, p, facing=1)
    ctx.restore()

# ---------------------------------------------------------------- 0  hook: a sunny bedroom, a 2016 calendar
def sc_hook(ctx, t):
    st, d = L(0)
    lt = t - st
    k = ease(prog(lt, 0, d))
    zz = lerp(1.12, 1.2, k)
    def bg(b, t):
        camera(b, zz, 500, 1000)
        bedroom(b, t)
    def fg(c, t):
        camera(c, zz, 500, 1000)
        you_in_bed(c, 190, 1196, 0.75, pose(blink=1.0, smile=0.5, look=(0.4, -1.0)))
        bed_blanket(c, 262, 820, t=t, breathe=1.0)
    cine.frame(ctx, t, bg, fg, blur=2, rim=WIN_RIM, shade=False, dust=0.35, vig=0.35)
    a = ease(prog(lt, 0.9, 1.3))
    if a > 0:
        cx, cy = 540 + (270 - 500) * zz, 960 + (520 - 1000) * zz
        setc(ctx, '#FFF4C8', 0.8 * a); ctx.set_line_width(8); rrect(ctx, cx - 175 * zz, cy - 215 * zz, 350 * zz, 430 * zz, 18); ctx.stroke()
    warm_look(ctx, t, leak=0.7)
    if lt < 0.5:
        setc(ctx, '#000000', 1 - lt / 0.5); ctx.paint()

# ---------------------------------------------------------------- 1  eyes open; the phone buzzes
def sc_wake(ctx, t):
    st, d = L(1)
    lt = t - st
    cut = 0.5 * d
    if lt < cut:
        k = ease(prog(lt, 0, cut))
        def bg(b, t):
            camera(b, 2.2, 260, 1150)
            bedroom(b, t)
        def fg(c, t):
            camera(c, lerp(2.2, 2.3, k), 260, 1150)
            bl = 1 - ease(prog(lt, 0.15, 0.55))
            bl = max(bl, math.sin(math.pi * prog(lt, 0.8, 0.95)))
            you_in_bed(c, 190, 1196, 0.75, pose(blink=bl, smile=0.8, look=(0.2, -1.0), brow=-0.2))
            bed_blanket(c, 262, 820, t=t, breathe=1.0)
        cine.frame(ctx, t, bg, fg, blur=4, rim=WIN_RIM, shade=False, dust=0.4, vig=0.45)
    else:
        v = lt - cut
        bz = 1.0 if (v % 0.7) < 0.45 else 0.0
        def bg(b, t):
            camera(b, 2.4, 980, 1180)
            bedroom(b, t, phone_glow=1.0, buzz=bz)
        cine.frame(ctx, t, bg, None, blur=1, dust=0.4, vig=0.45)
    warm_look(ctx, t, leak=0.8)

# ---------------------------------------------------------------- phone POV helpers
PW, PH = 640, 1240
PX, PY = 540, 880

def bedroom_blur(b, t):
    camera(b, 1.3, 700, 900)
    bedroom(b, t)

def phone_scene(ctx, t, bg_fn, screen_fn, ang=0.0, cy=PY, blur=8, rim=WIN_RIM, bob=True):
    """phone held in front of a blurred background; screen_fn(ctx, sx, sy, sw, sh) draws the screen content"""
    yy = cy + (6 * math.sin(t * 1.4) if bob else 0)
    def fg(c, t):
        sx, sy, sw, sh = phone_body(c, PX, yy, PW, PH, ang)
        c.save(); c.rectangle(sx, sy, sw, sh); c.clip()
        setc(c, '#FFFFFF'); c.paint()
        screen_fn(c, sx, sy, sw, sh)
        c.restore()
        g = cairo.LinearGradient(sx, sy, sx + sw, sy + sh)                       # glass glare
        g.add_color_stop_rgba(0, 1, 1, 1, 0.0); g.add_color_stop_rgba(0.45, 1, 1, 1, 0.08); g.add_color_stop_rgba(0.5, 1, 1, 1, 0.0)
        c.rectangle(sx, sy, sw, sh); c.set_source(g); c.fill()
        c.restore()
        pov_hands(c, PX, yy, PW, PH, SK, ang)
    cine.frame(ctx, t, bg_fn, fg, blur=blur, rim=rim, shade=False, dust=0.25, vig=0.4)

def app_bar(c, sx, sy, sw, title, clock='9:41'):
    setc(c, '#FAFAFA'); c.rectangle(sx, sy, sw, 150); c.fill()
    c.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(22); setc(c, '#262626'); c.move_to(sx + 24, sy + 34); c.show_text(clock)
    setc(c, '#262626'); rrect(c, sx + sw - 70, sy + 18, 44, 20, 5); c.fill()                      # battery
    setc(c, '#5AD06A'); rrect(c, sx + sw - 67, sy + 21, 34, 14, 3); c.fill()
    c.set_font_size(40); setc(c, '#262626'); c.move_to(sx + 28, sy + 112); c.show_text(title)
    setc(c, '#DBDBDB'); c.rectangle(sx, sy + 148, sw, 2); c.fill()

# ---------------------------------------------------------------- 2  selfies with dog-ear filters
SELFIE_LOOKS = [KID[3], KID[0], BLONDE, KID[2]]
SELFIE_BGS = [('#FFD1B8', '#FF9EAA'), ('#BFE6FF', '#9FC8F0'), ('#FFF0B8', '#FFC48A'), ('#D8F0C8', '#9FD8B0')]

def sc_selfies(ctx, t):
    st, d = L(2)
    lt = t - st
    def screen(c, sx, sy, sw, sh):
        app_bar(c, sx, sy, sw, 'Friends')
        gw = (sw - 60) / 2
        for j in range(4):
            ap = 0.1 + j * 0.45
            e = ease_out(prog(lt, ap, ap + 0.25))
            if e <= 0:
                continue
            x = sx + 20 + (j % 2) * (gw + 20); y = sy + 175 + (j // 2) * (gw * 1.3 + 20)
            c.save(); c.translate(x + gw / 2, y + gw * 0.65); c.scale(0.8 + 0.2 * e, 0.8 + 0.2 * e); c.translate(-(x + gw / 2), -(y + gw * 0.65))
            selfie(c, x, y, gw, gw * 1.3, SELFIE_LOOKS[j], SELFIE_BGS[j], ears=1.0, t=t, tilt=(-0.15, 0.1, -0.05, 0.15)[j],
                   tongue=(0.6 + 0.4 * math.sin(t * 6)) if j in (1, 3) else 0.0, peace=(j == 2), seed=j)
            c.restore()
            if lt - ap < 0.12:
                setc(c, '#FFFFFF', 0.8 * (1 - (lt - ap) / 0.12)); c.rectangle(x, y, gw, gw * 1.3); c.fill()
        setc(c, '#FFFFFF'); c.rectangle(sx, sy + sh - 110, sw, 110); c.fill()
        setc(c, '#DBDBDB'); c.rectangle(sx, sy + sh - 110, sw, 2); c.fill()
        setc(c, '#262626'); c.set_line_width(6); circle(c, sx + sw / 2, sy + sh - 55, 34); c.stroke()     # shutter button
    phone_scene(ctx, t, bedroom_blur, screen, ang=-0.03)
    warm_look(ctx, t, leak=0.6)

# ---------------------------------------------------------------- 3  people walk around staring at their phones
WALKERS = [  # (x0, feet y, scale, direction, look, phase offset)
    (-150, 1290, 0.36, 1, KID[4], 0.0), (900, 1330, 0.4, -1, KID[1], 1.0), (300, 1400, 0.47, 1, KID[0], 2.0),
    (1150, 1480, 0.55, -1, KID[3], 0.5), (-260, 1580, 0.63, 1, KID[2], 1.5), (760, 1720, 0.74, -1, YOU, 2.5),
]

def phone_walker(c, x, fy, s, look, ph, facing, t, seed=0):
    p = walk_pose(ph)
    p.update(arm_f=1.15, elbow_f=0.85, hold='phone', look=(0.6, 0.9), smile=0.7, blink=blink_at(t, seed), lean=0.02)
    n16_shadow(c, x, fy + 3, 110 * s / 0.6, 0.3)
    draw_character(c, x, fy, s, look, p, facing)

def street_crowd(c, t, T, pan=0.0, rng_speed=5.5):
    for (x0, fy, s, dr, lk, po) in sorted(WALKERS, key=lambda w: w[1]):
        ph = T * rng_speed + po
        v = 140 * s / math.pi * rng_speed
        x = x0 + dr * v * T - pan * (fy - HZ) / 700
        phone_walker(c, x, fy, s, lk, ph, dr, t, seed=int(po * 3))

def sc_street(ctx, t):
    st, d = L(3)
    lt = t - st
    k = ease(prog(lt, 0, d))
    def bg(b, t):
        camera(b, 1.0, 540, 960)
        suburb(b, t, pan=60 * k, horizon=HZ)
    def fg(c, t):
        camera(c, 1.0, 540, 960)
        street_crowd(c, t, lt + 0.6, pan=60 * k)
    cine.frame(ctx, t, bg, fg, blur=2, rim=SUN_RIM, dust=0.25, vig=0.35)
    warm_look(ctx, t, leak=0.5)

# ---------------------------------------------------------------- 4  hunting monsters on the street (invented creature)
def sc_hunt(ctx, t):
    st, d = L(4)
    lt = t - st
    caught = ease(prog(lt, 1.35, 1.6))
    def bg(b, t):
        camera(b, 1.25, 540, 1000)
        suburb(b, t, pan=200, horizon=HZ)
    def screen(c, sx, sy, sw, sh):
        c.save(); c.translate(sx, sy); c.scale(sw / W, sw / W); c.translate(0, -(HZ - 0.62 * sh * W / sw))
        suburb(c, t, pan=200, horizon=HZ, clouds=False)
        c.restore()
        cx, cy = sx + sw / 2 + 60 * math.sin(t * 1.2), sy + sh * 0.72
        if caught < 1:
            c.save(); c.translate(cx, cy); c.scale(1 - caught, 1 - caught); c.translate(-cx, -cy)
            critter(c, cx, cy, 1.5, t=t, blink=blink_at(t, 3))
            c.restore()
            target_rings(c, cx, cy - 90, 150, t, a=1 - caught)
        if caught > 0:
            for j in range(14):
                ang = j * 2 * math.pi / 14
                r = 40 + 260 * caught
                setc(c, '#FFE27A', 1 - caught); circle(c, cx + math.cos(ang) * r, cy - 90 + math.sin(ang) * r, 12 * (1 - caught) + 3); c.fill()
        setc(c, '#000000', 0.35); c.rectangle(sx, sy, sw, 90); c.fill()
        c.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(30)
        setc(c, '#FFFFFF'); c.move_to(sx + 24, sy + 58); c.show_text('A wild creature appeared!')
    phone_scene(ctx, t, bg, screen, ang=0.02, rim=SUN_RIM)
    label(ctx, 'CAUGHT!', 540, 220, 110, '#FFD400', ease(prog(lt, 1.5, 1.7)), stroke=16)
    warm_look(ctx, t, leak=0.5)

# ---------------------------------------------------------------- 5  500 million downloads by September
PHONE_POPS = [(float(x), float(y), float(d)) for x, y, d in np.random.default_rng(55).uniform([70, 760, 0.3], [1010, 1220, 3.8], (40, 3))]

def mini_phone(c, x, y, s, a=1.0, seed=0):
    c.save(); c.translate(x, y); c.rotate(0.15 * math.sin(seed * 3.1))
    setc(c, '#1C1D22', a); rrect(c, -22 * s, -40 * s, 44 * s, 80 * s, 8 * s); c.fill()
    vgrad(c, -18 * s, -32 * s, 36 * s, 64 * s, '#9ED4F2', '#FFC48A'); c.rectangle(-18 * s, -32 * s, 36 * s, 64 * s); c.fill()
    setc(c, '#FFA65A', a); circle(c, 0, 4 * s, 10 * s); c.fill()
    c.restore()

def sc_downloads(ctx, t):
    st, d = L(5)
    lt = t - st
    p = ease(prog(lt, 0.3, d - 0.4))
    def bg(b, t):
        camera(b, 1.2, 540, 1000)
        suburb(b, t, pan=500, horizon=HZ, golden=0.25)
    cine.frame(ctx, t, bg, None, blur=8, dust=0.3, vig=0.45)
    setc(ctx, '#FFF4E8', 0.25); ctx.paint()
    for j, (x, y, dl) in enumerate(PHONE_POPS):
        e = ease_out(prog(lt, dl * (d - 0.5) / 3.8, dl * (d - 0.5) / 3.8 + 0.25))
        if e > 0:
            mini_phone(ctx, x, y + 6 * math.sin(t * 3 + j), 1.3 * e, seed=j)
    label(ctx, 'BY SEPTEMBER 2016', 540, 330, 56, '#FFFFFF', ease(prog(lt, 0.0, 0.3)), stroke=12)
    n = int(round(500_000_000 * p / 1_000_000)) * 1_000_000
    pp = 1 + 0.15 * (1 - ease_out(prog(lt, d - 0.5, d - 0.2)))
    ctx.save(); ctx.translate(540, 520); ctx.scale(pp if p >= 1 else 1, pp if p >= 1 else 1)
    label(ctx, f'{n:,}', 0, 0, 118, '#FFD400', ease(prog(lt, 0.2, 0.4)), stroke=18)
    ctx.restore()
    label(ctx, 'DOWNLOADS', 540, 630, 80, '#FFFFFF', ease(prog(lt, 0.4, 0.7)), stroke=14)
    a = ease(prog(lt, 0.4, 0.7))                                                   # download arrow icon
    by = 1640 + 14 * math.sin(t * 6)
    setc(ctx, '#FFFFFF', a); ctx.set_line_width(22); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(540, by - 120); ctx.line_to(540, by - 10); ctx.stroke()
    poly(ctx, [(480, by - 60), (600, by - 60), (540, by + 10)]); ctx.fill()
    ctx.move_to(450, by + 50); ctx.line_to(630, by + 50); ctx.stroke()

# ---------------------------------------------------------------- 6  4.6 billion kilometres walked
STARS = [(float(x), float(y), float(r)) for x, y, r in np.random.default_rng(46).uniform([0, 0, 1], [1080, 1920, 3.2], (90, 3))]

def sc_walked(ctx, t):
    st, d = L(6)
    lt = t - st
    p = ease(prog(lt, 0.2, d - 0.6))
    def bg(b, t):
        vgrad(b, 0, 0, W, H, '#3A2A6A', '#F29A8A')
        for (x, y, r) in STARS:
            setc(b, '#FFFFFF', 0.4 + 0.3 * math.sin(t * 2 + x)); circle(b, x, y * 0.7, r); b.fill()
    def fg(c, t):
        camera(c, lerp(1.0, 1.05, ease(prog(lt, 0, d))), 540, 1000)
        cx, cy, r = 540, 1050, 300
        # orbit of footprints (back half first, behind the globe)
        def prints(front):
            n = 36
            for j in range(n):
                u = (j / n + t * 0.08) % 1
                if (u < 0.5) != front:
                    continue
                ang = u * 2 * math.pi
                for lap in range(3):
                    if lap / 3 > p:
                        break
                    rr = r + 50 + lap * 34
                    x = cx + math.cos(ang) * rr; y = cy + math.sin(ang) * rr * 0.32 - (lap - 1) * 26
                    sc = 1.3 * (0.75 + 0.35 * math.sin(ang))
                    footprint(c, x + (6 if j % 2 else -6), y, sc, -ang - math.pi / 2, '#FFF4D8', (0.9 if front else 0.45))
        prints(False)
        globe(c, cx, cy, r, rot=t * 0.15)
        prints(True)
    cine.frame(ctx, t, bg, fg, blur=3, rim=None, shade=False, dust=0.2, vig=0.4)
    n = 4.6 * p
    label(ctx, f'{n:.1f} BILLION KM', 540, 470, 104, '#FFD400', ease(prog(lt, 0.1, 0.3)), stroke=18)
    label(ctx, 'WALKED', 540, 580, 70, '#FFFFFF', ease(prog(lt, 0.3, 0.6)), stroke=12)
    label(ctx, 'ABOUT 115,000 TIMES AROUND THE EARTH', 540, 1560, 50, '#FFFFFF', ease(prog(lt, d - 1.6, d - 1.2)), stroke=10)
    warm_look(ctx, t, leak=0.4, amt=0.7)

# ---------------------------------------------------------------- 7/8  the bottle flip
DESK_Y = 1560          # desk top in the classroom shots
DESK_X = (500, 940)
FLIP_T0 = 1.0          # within line 7: bottle leaves the hand
FLIP_DUR = 2.6         # flight time (it finishes in slow motion in line 8)
FLIPPER = (360, 1760, 0.6)
LAND_X = 760
CLASS_CAM = (1.45, 560, 1330)

def school_bg(b, t, z=1.0, cx=540, cy=960):
    camera(b, z, cx, cy)
    classroom(b, t)
    glow(b, 850, 500, 600, '#FFF0C8', 0.45)

def desk(c, x0, x1, y):
    setc(c, '#000000', 0.25); c.rectangle(x0 + 20, y + 26, x1 - x0, 30); c.fill()
    vgrad(c, x0, y, x1 - x0, 34, '#E2B98A', '#B88A5E')
    vgrad(c, x0 + 10, y + 34, x1 - x0 - 20, H - y, '#8A6A50', '#5E4632')

def flipper_pose(lt):
    """the kid's throwing arm: wind up then flick (angles numeric, no wrap)"""
    wind = ease(prog(lt, 0.2, FLIP_T0 - 0.15))
    flick = ease_out(prog(lt, FLIP_T0 - 0.15, FLIP_T0 + 0.1))
    arm = lerp(lerp(0.9, 0.35, wind), 2.3, flick)
    elb = lerp(lerp(0.6, 1.6, wind), 0.2, flick)
    return arm, elb

def _release_point():
    sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, 4, 4)
    arm, elb = flipper_pose(FLIP_T0)
    pts = draw_character(cairo.Context(sf), FLIPPER[0], FLIPPER[1], FLIPPER[2], KID[2], pose(arm_f=arm, elbow_f=elb), 1)
    return pts['hand_f']
BOTTLE_START = _release_point()
BOTTLE_S = 0.42

def bottle_path(u):
    """u 0..1 along the flip: arc from the hand up and down onto the desk; returns x, y (centre), angle"""
    x0, y0 = BOTTLE_START[0] + 6, BOTTLE_START[1] - 40
    x1, y1 = LAND_X, DESK_Y - 150 * BOTTLE_S
    x = lerp(x0, x1, u)
    y = lerp(y0, y1, u) - 430 * math.sin(math.pi * u)
    ang = 2 * math.pi * ease(u)
    return x, y, ang

WATCH = [(640, 1610, 0.5, -1, 3), (790, 1595, 0.48, -1, 'b'), (905, 1615, 0.52, -1, 4)]

def sc_flip(ctx, t):
    st, d = L(7)
    lt = t - st
    k = ease(prog(lt, 0, d))
    z, cx, cy = CLASS_CAM
    def bg(b, t):
        school_bg(b, t, z=z * 0.97, cx=cx, cy=1225)
    def fg(c, t):
        camera(c, lerp(z, z * 1.04, k), cx, cy)
        for (x, fy, s, f, lk) in WATCH:                                         # classmates behind the desk
            p = pose(look=(-0.8, -0.3), smile=0.8, blink=blink_at(t, x), arm_f=0.2, arm_b=0.1)
            n16_shadow(c, x, fy + 3, 70, 0.3)
            draw_character(c, x, fy, s, BLONDE if lk == 'b' else KID[lk], p, f)
        desk(c, DESK_X[0], DESK_X[1], DESK_Y)
        x, fy, s = FLIPPER
        arm, elb = flipper_pose(lt)
        p = pose(look=(0.6, -0.4), smile=0.9, blink=blink_at(t, 2), arm_f=arm, elbow_f=elb, arm_b=0.15, elbow_b=0.3)
        n16_shadow(c, x, fy + 3, 100, 0.32)
        pts = draw_character(c, x, fy, s, KID[2], p, 1)
        u = prog(lt, FLIP_T0, FLIP_T0 + FLIP_DUR)
        if u <= 0:
            hx, hy = pts['hand_f']
            water_bottle(c, hx + 6, hy - 40, BOTTLE_S, ang=lerp(0, -0.6, ease(prog(lt, 0.2, FLIP_T0))), fill=0.3)
        else:
            bx, by, ang = bottle_path(u)
            water_bottle(c, bx, by, BOTTLE_S, ang=ang, fill=0.3, slosh=t * 6)
    cine.frame(ctx, t, bg, fg, blur=3, rim=WIN_RIM, shade=False, dust=0.25, vig=0.35)
    warm_look(ctx, t, leak=0.5)

def sc_hold(ctx, t):
    """slow motion: the bottle tumbles over the desk, the room holds its breath; it lands upright"""
    st, d = L(8)
    lt = t - st
    land = d - 0.6                                  # touchdown time within this line (incl. gap)
    u0 = prog(S[8] - S[7], FLIP_T0, FLIP_T0 + FLIP_DUR)
    u = lerp(u0, 1.0, ease_out(prog(lt, 0, land)) ** 1.6)
    cheer = ease(prog(lt, land + 0.08, land + 0.3))
    def bg(b, t):
        school_bg(b, t, z=1.6, cx=LAND_X - 30, cy=1000)
    def fg(c, t):
        camera(c, lerp(1.9, 2.05, ease(prog(lt, 0, land))), LAND_X, 1330)
        desk(c, 300, 1200, DESK_Y)
        x, y, ang = bottle_path(u)
        if lt >= land:
            x, y, ang = bottle_path(1.0)
            ang = 2 * math.pi + 0.08 * math.sin((lt - land) * 30) * math.exp(-(lt - land) * 6)
        water_bottle(c, x, y, BOTTLE_S, ang=ang, fill=0.3, slosh=t * 3)
        if lt >= land:
            setc(c, '#000000', 0.25); ellipse(c, x + 6, DESK_Y + 2, 26, 5); c.fill()
    cine.frame(ctx, t, bg, fg, blur=6, rim=WIN_RIM, shade=False, dust=0.2, vig=0.55)
    # faces holding their breath along the bottom
    for j, (x, lk) in enumerate(((180, KID[3]), (420, KID[0]), (690, BLONDE), (930, KID[4]))):
        s = 1.25
        hy = 1700 + 20 * math.sin(j * 2.1) - 40 * cheer * abs(math.sin(t * 7 + j))
        p = pose(look=(0.3 if x < 540 else -0.3, -0.9), mouth=0.55 * cheer, smile=cheer, brow=lerp(-0.4, -0.2, cheer), blink=0.0,
                 arm_f=lerp(0.1, 2.8, cheer), arm_b=lerp(0.1, 2.6, cheer), elbow_f=0.3, elbow_b=0.3)
        draw_character(ctx, x, hy + 452 * s, s, lk, p, 0)
        if cheer < 0.5:                                                           # puffed cheeks
            for sx in (-1, 1):
                setc(ctx, '#FF9A8A', 0.35 * (1 - cheer * 2)); circle(ctx, x + sx * 50 * s, hy + 26 * s, 18 * s); ctx.fill()
    flash(ctx, lt - land, 0.45, 0.15)
    label(ctx, 'LANDED!', 540, 420, 130, '#FFD400', ease(prog(lt, land + 0.05, land + 0.2)), stroke=18)
    warm_look(ctx, t, leak=0.5)
# ---------------------------------------------------------------- 9/10  the Mannequin Challenge (everything frozen, camera glides)
FROZEN_T = 3.3                                      # the moment everyone froze (used for every animated detail)

def frozen_class(c, t):
    ft = FROZEN_T
    # back row: high-five pair + hair flip
    s = 0.5
    p1 = pose(look=(1, -0.2), smile=1.0, mouth=0.3, arm_f=2.6, elbow_f=0.2, leg_f=0.25, leg_b=-0.15, lean=0.08)
    p2 = pose(look=(1, -0.2), smile=1.0, mouth=0.3, arm_f=2.6, elbow_f=0.2, leg_f=0.2, leg_b=-0.2, lean=0.08)
    for (x, fy, lk, f, p) in ((250, 1450, KID[0], 1, p1), (420, 1450, KID[3], -1, p2)):
        n16_shadow(c, x, fy + 3, 80, 0.3); draw_character(c, x, fy, s, lk, p, f)
    pf = pose(look=(-1, -0.3), smile=1.0, tilt=-0.45, arm_f=2.2, elbow_f=1.2, lean=-0.12)
    n16_shadow(c, 800, 1453, 80, 0.3); draw_character(c, 800, 1450, s, BLONDE, pf, 1)
    # middle: the dab (arms angled to one side, head tucked)
    s = 0.62
    pd = pose(look=(1, 0.6), smile=0.6, tilt=0.35, arm_f=2.35, elbow_f=0.0, arm_b=1.2, elbow_b=1.9)
    n16_shadow(c, 600, 1593, 100, 0.3); draw_character(c, 600, 1590, s, KID[4], pd, 1)
    # front: mid-jump kid (feet off the ground, shadow small) + the bottle flipper cheering + you mid-step
    s = 0.74
    n16_shadow(c, 230, 1803, 80, 0.22)
    pj = pose(look=(0.3, -0.6), smile=1.0, mouth=0.5, arm_f=2.9, elbow_f=0.2, arm_b=2.7, elbow_b=0.2, leg_f=0.5, leg_b=-0.5)
    draw_character(c, 230, 1660, s, KID[2], pj, 1)
    py = pose(look=(-0.8, -0.1), smile=1.0, mouth=0.25, arm_f=1.3, elbow_f=0.9, hold='phone', leg_f=0.35, leg_b=-0.3)
    n16_shadow(c, 900, 1843, 120, 0.3); draw_character(c, 900, 1840, s, YOU, py, -1)
    # the bottle, frozen upright on a stool-high desk
    desk(c, 420, 760, 1650)
    water_bottle(c, 590, 1650 - 82, 0.55, ang=0.0, fill=0.3)

def sc_freeze(ctx, t, line=9):
    st = S[9]
    T = t - st
    tot = (S[11] - S[9])
    k = ease(prog(T, 0, tot))
    cx = lerp(490, 590, k)
    def bg(b, _t):
        school_bg(b, FROZEN_T, z=1.15, cx=cx, cy=1000)
    def fg(c, _t):
        camera(c, lerp(1.15, 1.28, k), cx, 1250)
        frozen_class(c, FROZEN_T)
    cine.frame(ctx, FROZEN_T, bg, fg, blur=3, rim=WIN_RIM, shade=False, dust=0.3, vig=0.4)
    warm_look(ctx, FROZEN_T, leak=0.5, grain=0.0)
    film_grain(ctx, t, 0.08)
    lt = t - S[line]
    # someone is filming it: a generic camera viewfinder (corner brackets + REC + timer)
    setc(ctx, '#FFFFFF', 0.85); ctx.set_line_width(8)
    for (x, y, dx, dy) in ((70, 170, 1, 1), (1010, 170, -1, 1), (70, 1850, 1, -1), (1010, 1850, -1, -1)):
        ctx.move_to(x, y + dy * 90); ctx.line_to(x, y); ctx.line_to(x + dx * 90, y); ctx.stroke()
    if (T % 1.0) < 0.6:
        setc(ctx, '#FF3B3B'); circle(ctx, 120, 240, 18); ctx.fill()
    label(ctx, 'REC', 150, 256, 46, '#FFFFFF', 1.0, stroke=8, center=False)
    label(ctx, f'00:{int(T):02d}', 1010 - 150, 256, 46, '#FFFFFF', 1.0, stroke=8, center=False)
    if line == 9:
        flash(ctx, lt, 0.35, 0.12)

def sc_freeze9(ctx, t):
    sc_freeze(ctx, t, 9)

def sc_freeze10(ctx, t):
    sc_freeze(ctx, t, 10)

# ---------------------------------------------------------------- photo makers for feeds / memes
def ph_sunset(c, x, y, w, h):
    vgrad(c, x, y, w, h, '#FF9A7A', '#FFE0A0')
    setc(c, '#FFF6D0'); circle(c, x + w * 0.5, y + h * 0.62, w * 0.12); c.fill()
    setc(c, '#4A5A8A'); c.rectangle(x, y + h * 0.66, w, h * 0.34); c.fill()
    for j in range(5):
        setc(c, '#FFE0A0', 0.5); c.rectangle(x + w * 0.38 - j * 6, y + h * (0.7 + j * 0.05), w * 0.24 + j * 12, 4); c.fill()
    setc(c, '#2A2A3A'); c.rectangle(x + w * 0.1, y + h * 0.3, 6, h * 0.36); c.fill()
    for k in range(5):
        c.save(); c.translate(x + w * 0.1 + 3, y + h * 0.3); c.rotate(-1.4 + k * 0.6); ellipse(c, w * 0.08, 0, w * 0.09, w * 0.02); c.fill(); c.restore()

def ph_bottle(c, x, y, w, h):
    vgrad(c, x, y, w, h, '#C9D2D8', '#AEB9C1')
    vgrad(c, x, y + h * 0.7, w, h * 0.3, '#E2B98A', '#B88A5E'); c.rectangle(x, y + h * 0.7, w, h * 0.3); c.fill()
    water_bottle(c, x + w / 2, y + h * 0.7 - 0.36 * w * 0.8 * 300 / 300 * 0.5, w / 300 * 0.8 * 0.6, 0.0, fill=0.3)
    for j in range(6):
        ang = j * math.pi / 3
        setc(c, '#FFE27A'); circle(c, x + w / 2 + math.cos(ang) * w * 0.3, y + h * 0.4 + math.sin(ang) * w * 0.3, w * 0.02); c.fill()

def ph_critter(c, x, y, w, h, t=0.0):
    vgrad(c, x, y, w, h, '#9ED4F2', '#D8F0C8')
    setc(c, '#8CBF6A'); c.rectangle(x, y + h * 0.7, w, h * 0.3); c.fill()
    critter(c, x + w / 2, y + h * 0.82, w / 300 * 0.9, t=t, hop=0.4)

def ph_selfie(look, bg, ears=0.0, crown=0.0, tongue=0.0, peace=False, seed=0, t=0.0):
    def f(c, x, y, w, h):
        selfie(c, x, y, w, h, look, bg, ears=ears, crown=crown, t=t, tongue=tongue, peace=peace, seed=seed)
    return f

# ---------------------------------------------------------------- 11  a feed in time order
def sc_feed(ctx, t):
    st, d = L(11)
    lt = t - st
    scroll = 1200 * ease(prog(lt, 0.2, d - 0.1))
    posts = [('maya.k', '2 minutes ago', ph_selfie(BLONDE, ('#FFF0B8', '#FFC48A'), crown=1.0, seed=2, t=t), '#F2A65A', '214 likes'),
             ('jordan_g', '15 minutes ago', ph_sunset, '#7AB8F0', '98 likes'),
             ('sam.lee', '1 hour ago', ph_bottle, '#9AD07A', '341 likes'),
             ('tyler', '3 hours ago', lambda c, x, y, w, h: ph_critter(c, x, y, w, h, t), '#E28AB0', '57 likes')]
    def screen(c, sx, sy, sw, sh):
        y = sy + 160 - scroll
        for (nm, ago, fn, av, lk) in posts:
            hh = feed_post(c, sx, y, sw, nm, ago, fn, lk, av=av)
            y += hh
        app_bar(c, sx, sy, sw, 'Home')
    phone_scene(ctx, t, bedroom_blur, screen, ang=0.0)
    a = ease(prog(lt, 0.3, 0.6))
    if a > 0:                                                                   # "in time order" side marker
        label(ctx, 'NEWEST FIRST', 540, 200, 64, '#FFFFFF', a, stroke=12)
    warm_look(ctx, t, leak=0.6)

# ---------------------------------------------------------------- 12  6-second loops are still alive; memes' golden age
MEMES = [('WHEN THE BOTTLE', 'LANDS FIRST TRY', ph_bottle),
         ('ME: ONE MORE VIDEO', 'ALSO ME AT 3AM', None),
         ('WALKED 10 KM', 'FOR ONE CREATURE', 'critter'),
         ('NOBODY:', 'ME: DOG FILTER', 'dog'),
         ('SUNSET PIC #47', 'SAME SUNSET', ph_sunset),
         ('2016 ME', 'NO WORRIES', 'crown')]

def meme_tile(c, x, y, w, h, top, bot, kind, t):
    c.save(); c.rectangle(x, y, w, h); c.clip()
    if kind is None:
        selfie(c, x, y, w, h, KID[0], ('#2A2A3A', '#4A4A6A'), ears=0.0, t=t, seed=7)
        setc(c, '#BFD8FF', 0.25); c.paint()
    elif kind == 'critter':
        ph_critter(c, x, y, w, h, t)
    elif kind == 'dog':
        selfie(c, x, y, w, h, KID[3], ('#FFD1B8', '#FF9EAA'), ears=1.0, t=t, tongue=0.8, seed=3)
    elif kind == 'crown':
        selfie(c, x, y, w, h, BLONDE, ('#D8F0C8', '#9FD8B0'), ears=0.0, crown=1.0, t=t, seed=5)
    else:
        kind(c, x, y, w, h)
    c.restore()
    label(c, top, x + w / 2, y + 0.16 * h, w * 0.085, '#FFFFFF', 1.0, stroke=8)
    label(c, bot, x + w / 2, y + 0.94 * h, w * 0.085, '#FFFFFF', 1.0, stroke=8)

def loop_icon(c, x, y, r, t, col='#FFFFFF', a=1.0):
    c.save(); c.set_line_width(r * 0.22); setc(c, col, a)
    c.arc(x, y, r, 0.3 + t * 3, 0.3 + t * 3 + 5.2); c.stroke()
    e = 0.3 + t * 3 + 5.2
    tx, ty = x + math.cos(e) * r, y + math.sin(e) * r
    poly(c, [(tx + math.cos(e) * r * 0.35, ty + math.sin(e) * r * 0.35), (tx - math.cos(e) * r * 0.35, ty - math.sin(e) * r * 0.35),
             (tx + math.cos(e + math.pi / 2) * r * 0.45, ty + math.sin(e + math.pi / 2) * r * 0.45)]); c.fill()
    c.restore()

def sc_vine(ctx, t):
    st, d = L(12)
    lt = t - st
    cut = 0.42 * d
    if lt < cut:
        def screen(c, sx, sy, sw, sh):
            app_bar(c, sx, sy, sw, '6-sec loops')
            vx, vy, vw = sx + 10, sy + 190, sw - 20
            c.save(); c.rectangle(vx, vy, vw, vw); c.clip()
            camera_t = (lt % 1.2) / 1.2                                          # the loop restarts every 1.2 s
            vgrad(c, vx, vy, vw, vw, '#9ED4F2', '#FFE2B0')
            setc(c, '#C9B9A4'); c.rectangle(vx, vy + vw * 0.75, vw, vw * 0.25); c.fill()
            jump = math.sin(math.pi * camera_t) * 120
            s = 0.42
            p = pose(look=(0.0, -0.3), smile=1.0, mouth=0.4, arm_f=lerp(0.3, 2.8, math.sin(math.pi * camera_t)),
                     arm_b=lerp(0.3, 2.6, math.sin(math.pi * camera_t)), elbow_f=0.3, elbow_b=0.3)
            setc(c, '#000000', 0.2); ellipse(c, vx + vw / 2, vy + vw * 0.86, 70 - jump * 0.2, 12); c.fill()
            draw_character(c, vx + vw / 2, vy + vw * 0.86 - jump, s, KID[2], p, 0)
            setc(c, '#FFFFFF', 0.8); c.rectangle(vx, vy + vw - 8, vw * camera_t, 8); c.fill()
            c.restore()
            loop_icon(c, vx + vw - 60, vy + 60, 26, t)
            c.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(34)
            setc(c, '#262626'); c.move_to(sx + 30, vy + vw + 70); c.show_text(f'{int(1204500 + lt * 3700):,} loops')
            c.set_font_size(26); setc(c, '#8E8E8E'); c.move_to(sx + 30, vy + vw + 115); c.show_text('jump cut #6 ... again')
        phone_scene(ctx, t, bedroom_blur, screen, ang=0.02)
        label(ctx, '6-SECOND LOOPS', 540, 170, 70, '#FFFFFF', ease(prog(lt, 0.1, 0.35)), stroke=12)
        label(ctx, 'STILL ALIVE', 540, 1600, 96, '#7CFF9A', ease(prog(lt, 0.5, 0.8)), stroke=14)
        warm_look(ctx, t, leak=0.6)
        return
    v = lt - cut
    def bg(b, t):
        vgrad(b, 0, 0, W, H, '#FFD9B8', '#FF9EAA')
    cine.frame(ctx, t, bg, None, blur=1, dust=0.2, vig=0.3)
    tw = 400
    for j, (top, bot, kind) in enumerate(MEMES):
        e = ease_out(prog(v, j * 0.18, j * 0.18 + 0.35))
        if e <= 0:
            continue
        x = 100 + (j % 2) * (tw + 80); y = 380 + (j // 2) * (tw + 36)
        rot = (-0.05, 0.04, 0.03, -0.04, -0.03, 0.05)[j]
        ctx.save(); ctx.translate(x + tw / 2, y + tw / 2); ctx.rotate(rot * e); ctx.scale(lerp(1.6, 1.0, e), lerp(1.6, 1.0, e))
        ctx.translate(-(x + tw / 2), -(y + tw / 2))
        setc(ctx, '#000000', 0.25 * e); ctx.rectangle(x + 10, y + 14, tw, tw); ctx.fill()
        setc(ctx, '#FFFFFF', e); ctx.rectangle(x - 10, y - 10, tw + 20, tw + 20); ctx.fill()
        meme_tile(ctx, x, y, tw, tw, top, bot, kind, t)
        ctx.restore()
    label(ctx, 'GOLDEN AGE', 540, 200, 104, '#FFFFFF', ease(prog(v, 0.2, 0.45)), stroke=16)
    label(ctx, 'OF MEMES', 540, 310, 84, '#FFD400', ease(prog(v, 0.4, 0.65)), stroke=14)
    warm_look(ctx, t, leak=0.5)

# ---------------------------------------------------------------- 13  chokers, flower crowns, the same songs everywhere
def choker(c, hx, hy, R, k=1.0):
    if k <= 0:
        return
    w = R * 0.95 * ease(k)
    setc(c, '#1A1418'); rrect(c, hx - w / 2, hy + R * 0.96, w, R * 0.17, R * 0.08); c.fill()
    setc(c, '#E8D9F0', ease(k)); circle(c, hx, hy + R * 1.16, R * 0.05); c.fill()

def sc_style(ctx, t):
    st, d = L(13)
    lt = t - st
    c1, c2 = 1.3, 2.75
    if lt < c2:
        def bg(b, t):
            camera(b, 1.2, 540, 1000)
            suburb(b, t, pan=820, horizon=1250)
        def fg(c, t):
            camera(c, lerp(1.0, 1.06, ease(prog(lt, 0, c2))), 540, 900)
            s = 3.0
            hx, hy = 540, 760
            p = pose(look=(0.1, 0.0), smile=1.0, blink=blink_at(t, 4), tilt=0.06 * math.sin(t * 0.8))
            draw_character(c, hx, hy + 452 * s, s, BLONDE, p, 0)
            choker(c, hx, hy, 70 * s, prog(lt, 0.15, 0.5))
            if lt > c1:
                flower_crown(c, hx, hy, 70 * s, k=ease(prog(lt, c1 + 0.05, c1 + 0.6)))
        cine.frame(ctx, t, bg, fg, blur=8, rim=SUN_RIM, dust=0.35, vig=0.35)
        gl = prog(lt, 0.5, 0.9)
        if 0 < gl < 1:
            x = lerp(470, 610, gl)
            setc(ctx, '#FFFFFF', math.sin(math.pi * gl)); circle(ctx, x, 960 + (760 + 70 * 3 * 1.05 - 900) * 1.03, 9); ctx.fill()
        label(ctx, 'CHOKERS', 540, 300, 110, '#FFFFFF', ease(prog(lt, 0.2, 0.4)) * (1 - ease(prog(lt, c1 - 0.1, c1))), stroke=16)
        label(ctx, 'FLOWER CROWNS', 540, 300, 100, '#FF9EC0', ease(prog(lt, c1 + 0.05, c1 + 0.3)), stroke=16)
        warm_look(ctx, t, leak=0.6)
        return
    v = lt - c2
    beat = max(0.0, math.sin(t * 2 * math.pi * 104 / 60)) ** 4
    def bg(b, t):
        vgrad(b, 0, 0, W, H, '#2A2440', '#4A3A5A')
    cine.frame(ctx, t, bg, None, blur=1, dust=0.0, vig=0.0)
    ph = (H - 40) / 3
    panels = [('#8CBF6A', '#D8F0C8'), ('#3A3A48', '#5A5A6A'), ('#F2CDB0', '#DDA98A')]
    for j in range(3):
        e = ease_out(prog(v, j * 0.15, j * 0.15 + 0.3))
        if e <= 0:
            continue
        y0 = 10 + j * (ph + 10)
        ctx.save(); ctx.translate((1 - e) * (W if j % 2 else -W), 0)
        ctx.save(); rrect(ctx, 20, y0, W - 40, ph, 24); ctx.clip()
        vgrad(ctx, 20, y0, W - 40, ph, panels[j][1], panels[j][0])
        if j == 0:                                                              # boombox on a picnic blanket
            setc(ctx, '#E2574C', 0.8); ctx.rectangle(20, y0 + ph * 0.7, W, ph * 0.3); ctx.fill()
            for q in range(10):
                setc(ctx, '#FFFFFF', 0.6); ctx.rectangle(20 + q * 110, y0 + ph * 0.7, 40, ph * 0.3); ctx.fill()
            boombox(ctx, 540, y0 + ph * 0.52, 0.85, t, beat=beat, col='#4A90D9')
        elif j == 1:                                                            # car dashboard radio
            setc(ctx, '#1E1E26'); rrect(ctx, 200, y0 + 120, 680, 340, 30); ctx.fill()
            setc(ctx, '#0E2A22'); rrect(ctx, 260, y0 + 160, 560, 150, 14); ctx.fill()
            ctx.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(54)
            setc(ctx, '#7CFFB0'); ctx.move_to(290, y0 + 225); ctx.show_text('FM 101.6')
            eq_bars(ctx, 600, y0 + 295, 200, 110, t, n=7, col='#7CFFB0')
            for q in range(5):
                setc(ctx, '#4A4A56'); circle(ctx, 300 + q * 120, y0 + 390, 32); ctx.fill()
        else:                                                                   # kitchen radio on a shelf
            setc(ctx, '#B07A50'); ctx.rectangle(20, y0 + ph * 0.72, W, 30); ctx.fill()
            setc(ctx, '#F2A65A'); rrect(ctx, 330, y0 + 120, 420, 290, 40); ctx.fill()
            setc(ctx, '#FFF4E6'); rrect(ctx, 360, y0 + 150, 200, 230, 20); ctx.fill()
            for q in range(7):
                setc(ctx, '#C98A5A'); ctx.rectangle(375, y0 + 170 + q * 30, 170, 10); ctx.fill()
            eq_bars(ctx, 590, y0 + 380, 130, 200, t, n=5, col='#FFF4E6')
        for q in range(3):                                                      # same notes rising everywhere
            u = (t * 0.6 + q * 0.33) % 1
            music_note(ctx, 160 + q * 330 + 30 * math.sin(t * 2 + q), y0 + ph - 40 - u * (ph - 80), 1.2, '#FFFFFF', math.sin(math.pi * u), double=q == 1)
        ctx.restore()
        ctx.restore()
    label(ctx, 'SAME SONG', 540, 1000, 120, '#FFD400', ease(prog(v, 0.5, 0.7)), stroke=18)
    label(ctx, 'EVERYWHERE', 540, 1110, 80, '#FFFFFF', ease(prog(v, 0.7, 0.9)), stroke=14)
    warm_look(ctx, t, leak=0.4)

# ---------------------------------------------------------------- 14  "just a normal year... but you'd be wrong" -> it becomes a photo
_SNAP = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
_SNAP_C = cairo.Context(_SNAP)
SNAP_T = 0.5                                       # fraction of line 14 where the shutter fires

def street_you(c, t, shrug=0.0, golden=0.0):
    """you on the sidewalk, half body, sun on the left"""
    s = 2.2
    p = pose(look=(0.1, 0.05), smile=lerp(0.8, 1.0, shrug), mouth=0.2 * shrug, blink=blink_at(t, 6), brow=-0.4 * shrug,
             arm_f=lerp(0.1, 0.75, shrug), elbow_f=lerp(0.15, -1.3, shrug), arm_b=lerp(0.1, 0.75, shrug), elbow_b=lerp(0.15, -1.3, shrug),
             tilt=0.12 * shrug)
    draw_character(c, 540, 2044, s, YOU, p, 0)

def street_shot(c, t, shrug, golden=0.0, pan=700):
    c.save(); camera(c, 1.25, 540, 1000); suburb(c, t, pan=pan, horizon=1150, golden=golden); c.restore()
    street_you(c, t, shrug, golden)

def sc_normal(ctx, t):
    st, d = L(14)
    lt = t - st
    snap = SNAP_T * d
    shrug = ease(prog(lt, 0.3, 0.9))
    if lt < snap:
        def bg(b, t):
            camera(b, 1.25, 540, 1000)
            suburb(b, t, pan=700, horizon=1150)
        def fg(c, t):
            camera(c, lerp(1.0, 1.04, ease(prog(lt, 0, snap))), 540, 1100)
            street_you(c, t, shrug)
        cine.frame(ctx, t, bg, fg, blur=6, rim=SUN_RIM, dust=0.3, vig=0.35)
        label(ctx, 'NORMAL YEAR?', 540, 330, 100, '#FFFFFF', ease(prog(lt, 0.4, 0.7)), stroke=16)
        warm_look(ctx, t, leak=0.6)
        return
    v = lt - snap
    # render the frozen moment into the snapshot, then show it as an instant photo flying back
    _SNAP_C.save(); _SNAP_C.set_operator(cairo.OPERATOR_SOURCE); _SNAP_C.set_source_rgb(0, 0, 0); _SNAP_C.paint(); _SNAP_C.restore()
    _SNAP_C.save(); street_shot(_SNAP_C, st + snap, 1.0); warm_look(_SNAP_C, st + snap, leak=0.9, grain=0.0); _SNAP_C.restore()
    def draw_photo(c, x, y, w, h):
        sc = w / W
        c.save(); c.translate(x, y); c.scale(sc, sc); c.translate(0, -560)
        c.set_source_surface(_SNAP, 0, 0); c.paint(); c.restore()
        setc(c, '#FFF4E0', 0.6 * (1 - ease(prog(v, 0.1, 0.9)))); c.rectangle(x, y, w, h); c.fill()   # instant photo develops
    def bg(b, t):
        camera(b, 1.25, 540, 1000)
        suburb(b, t, pan=700, horizon=1150)
    cine.frame(ctx, t, bg, None, blur=10, dust=0.2, vig=0.5)
    setc(ctx, '#2A1A20', 0.3); ctx.paint()
    k = ease(prog(v, 0.0, 0.7))
    polaroid(ctx, 540, lerp(980, 900, k), lerp(1080, 720, k), lerp(0.0, -0.06, k), draw_photo, cap='summer 2016')
    flash(ctx, v, 0.9, 0.2)
    label(ctx, "BUT YOU'D BE WRONG", 540, 260, 80, '#FFD400', ease(prog(v, 0.1, 0.3)), stroke=14)
    warm_look(ctx, t, leak=0.5)

# ---------------------------------------------------------------- 15  ten years later: the internet is nostalgic for it
COMMENTS = ['take me back', 'miss this so much', 'best year ever', '2016 forever', 'why does this make me cry']

def sc_nostalgic(ctx, t):
    st, d = L(15)
    lt = t - st
    flipc = 1.1
    if lt < flipc:
        def bg(b, t):
            vgrad(b, 0, 0, W, H, '#F2CDB0', '#DDA98A')
        def fg(c, t):
            camera(c, 1.0, 540, 960)
            wall_calendar(c, 240, 520, 600, 760, year='2016', flip=prog(lt, 0.25, 0.75), year2='2026')
        cine.frame(ctx, t, bg, fg, blur=1, rim=None, shade=False, dust=0.3, vig=0.4)
        label(ctx, '10 YEARS LATER', 540, 380, 90, '#FFFFFF', ease(prog(lt, 0.6, 0.85)), stroke=14)
        warm_look(ctx, t, leak=0.6)
        return
    v = lt - flipc
    def bg(b, t):
        vgrad(b, 0, 0, W, H, '#3A2A4A', '#6A4A6A')
    cine.frame(ctx, t, bg, None, blur=1, dust=0.3, vig=0.3)
    # a modern phone (thin bezels) with a grid of 2016 photos
    pw, ph = 700, 1420
    cx, cy = 540, 1000
    z = lerp(1.25, 1.0, ease_out(prog(v, 0, 0.8)))
    ctx.save(); ctx.translate(cx, cy); ctx.scale(z, z); ctx.translate(-cx, -cy)
    setc(ctx, '#000000', 0.3); rrect(ctx, cx - pw / 2 + 14, cy - ph / 2 + 18, pw, ph, 80); ctx.fill()
    setc(ctx, '#101014'); rrect(ctx, cx - pw / 2, cy - ph / 2, pw, ph, 80); ctx.fill()
    sx, sy, sw, sh = cx - pw / 2 + 16, cy - ph / 2 + 16, pw - 32, ph - 32
    ctx.save(); rrect(ctx, sx, sy, sw, sh, 66); ctx.clip()
    setc(ctx, '#FFFFFF'); ctx.paint()
    ctx.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(44)
    setc(ctx, '#262626'); ctx.move_to(sx + 40, sy + 130); ctx.show_text('#2016')
    ctx.set_font_size(24); setc(ctx, '#8E8E8E'); ctx.move_to(sx + 40, sy + 170); ctx.show_text('millions of posts')
    tiles = [ph_selfie(KID[3], ('#FFD1B8', '#FF9EAA'), ears=1.0, tongue=0.7, seed=1, t=t), ph_sunset,
             ph_selfie(BLONDE, ('#FFF0B8', '#FFC48A'), crown=1.0, seed=2, t=t), lambda c, x, y, w, h: ph_critter(c, x, y, w, h, t),
             ph_bottle, ph_selfie(KID[0], ('#BFE6FF', '#9FC8F0'), ears=1.0, peace=True, seed=4, t=t)]
    tw = (sw - 30) / 3
    scroll = 60 * ease(prog(v, 0.5, d - flipc))
    for j, fn in enumerate(tiles + tiles[:3]):
        x = sx + 6 + (j % 3) * (tw + 9); y = sy + 210 + (j // 3) * (tw + 9) - scroll
        ctx.save(); ctx.rectangle(x, y, tw, tw); ctx.clip(); fn(ctx, x, y, tw, tw); ctx.restore()
    ctx.restore()
    ctx.restore()
    # hearts floating up + comment bubbles
    for j in range(16):
        u = ((v * 0.45 + j * 0.37) % 1.0)
        if v * 0.45 + j * 0.37 < 0.37 * 2:
            continue
        x = 140 + (j * 211) % 820 + 30 * math.sin(t * 2 + j)
        heart(ctx, x, 1700 - u * 1300, 28 + (j % 3) * 10, ('#FF4D6D', '#FF8FA8', '#FFD36A')[j % 3], math.sin(math.pi * u))
    for j, txt in enumerate(COMMENTS):
        e = ease_out(prog(v, 0.4 + j * 0.45, 0.65 + j * 0.45))
        if e <= 0:
            continue
        ctx.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(40)
        tw_ = ctx.text_extents(txt).x_advance
        x = (90 if j % 2 == 0 else W - 90 - tw_ - 60); y = 1150 + j * 110 - 160 * ease(prog(v, 0.4 + j * 0.45, d))
        ctx.save(); ctx.translate(x + (tw_ + 60) / 2, y); ctx.scale(e, e); ctx.translate(-(x + (tw_ + 60) / 2), -y)
        setc(ctx, '#000000', 0.25); rrect(ctx, x + 6, y - 48, tw_ + 60, 84, 42); ctx.fill()
        setc(ctx, '#FFFFFF'); rrect(ctx, x, y - 54, tw_ + 60, 84, 42); ctx.fill()
        setc(ctx, '#262626'); ctx.move_to(x + 30, y + 2); ctx.show_text(txt)
        ctx.restore()
    label(ctx, 'NOSTALGIA', 540, 190, 110, '#FFD400', ease(prog(v, 0.1, 0.35)), stroke=16)
    warm_look(ctx, t, leak=0.6)

# ---------------------------------------------------------------- 16  would you go back?
def sc_ask(ctx, t):
    st, d = L(16)
    lt = t - st
    k = ease(prog(lt, 0, d))
    def bg(b, t):
        camera(b, 1.3, 540, 1000)
        suburb(b, t, pan=900, horizon=1150, golden=1.0)
    def fg(c, t):
        camera(c, 1.0 + 0.05 * k, 540, 960)
        p = pose(look=(0.0, -0.05), smile=0.9, blink=blink_at(t, 5))
        draw_character(c, 540, 2330, 3.0, YOU, p, 0)
    cine.frame(ctx, t, bg, fg, blur=7, rim=GOLD_RIM, dust=0.4, vig=0.5)
    warm_look(ctx, t, leak=1.0, leak_x=250)

def sc_end(ctx, t):
    setc(ctx, '#000000'); ctx.paint()
    a = ease(prog(t, END + 0.3, END + 0.9))
    label(ctx, 'FOLLOW FOR MORE', 540, 900, 104, '#FFFFFF', a, stroke=0)
    label(ctx, 'EVERYSTORY', 540, 1000, 60, '#E63946', a, stroke=0)

TIMELINE = [
    (0, S[1], sc_hook, CAPLOW),
    (S[1], S[2], sc_wake, CAP),
    (S[2], S[3], sc_selfies, CAPLOW),
    (S[3], S[4], sc_street, 1000 - 200),
    (S[4], S[5], sc_hunt, CAPLOW),
    (S[5], S[6], sc_downloads, 1440),
    (S[6], S[7], sc_walked, 1750),
    (S[7], S[8], sc_flip, 1840),
    (S[8], S[9], sc_hold, 1000),
    (S[9], S[10], sc_freeze9, 760),
    (S[10], S[11], sc_freeze10, 760),
    (S[11], S[12], sc_feed, CAPLOW),
    (S[12], S[13], sc_vine, 1810),
    (S[13], S[14], sc_style, 1820),
    (S[14], S[15], sc_normal, 1720),
    (S[15], S[16], sc_nostalgic, 1830),
    (S[16], END + 0.0001, sc_ask, 1420),
    (END, DUR + 1, sc_end, None),
]

# ---------------------------------------------------------------- audio: an original, procedural, happy pop loop + light SFX
BPM = 104

def build_music(tr, t0, t1, rng, mute=()):
    """I-V-vi-IV in F major, soft pad + plucked arpeggio + bass + light drums. mute = [(a, b)] silent windows."""
    beat = 60 / BPM
    bar = 4 * beat
    chords = [(53, 57, 60), (48, 52, 55), (50, 53, 57), (46, 50, 53)]          # F, C, Dm, Bb (MIDI)
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    n = len(tr.buf)
    mus = np.zeros(n)
    def put(t, sig, g):
        i = int(t * SR)
        if i >= n or i < 0:
            return
        j = min(n, i + len(sig)); mus[i:j] += sig[:j - i] * g
    tt = t0
    bi = 0
    while tt < t1:
        ch = chords[bi % 4]
        tb = np.arange(int(bar * SR)) / SR
        env = np.minimum(1, tb / 0.25) * np.minimum(1, (bar - tb) / 0.3)
        pad = sum(np.sin(2 * np.pi * hz(m + 12) * tb) + 0.3 * np.sin(2 * np.pi * hz(m + 12) * 2.003 * tb) for m in ch)
        put(tt, pad * env, 0.05)
        for q in range(8):                                                       # arpeggio eighths
            m = ch[q % 3] + 24 + (12 if q in (3, 7) else 0)
            tp = np.arange(int(0.4 * SR)) / SR
            put(tt + q * beat / 2, (np.sin(2 * np.pi * hz(m) * tp) + 0.25 * np.sin(4 * np.pi * hz(m) * tp)) * np.exp(-tp * 9), 0.07)
        for q in (0, 2, 2.5):                                                    # bass
            tp = np.arange(int(0.45 * SR)) / SR
            put(tt + q * beat, (np.sin(2 * np.pi * hz(ch[0] - 12) * tp) + 0.4 * np.sin(4 * np.pi * hz(ch[0] - 12) * tp)) * np.exp(-tp * 4), 0.16)
        for q in range(4):                                                       # kick, clap, shaker
            tp = np.arange(int(0.3 * SR)) / SR
            if q in (0, 2):
                put(tt + q * beat, np.sin(2 * np.pi * (50 + 90 * np.exp(-tp * 30)) * tp) * np.exp(-tp * 9), 0.3)
            else:
                nz = rng.standard_normal(len(tp))
                put(tt + q * beat, (nz - tr.lowpass(nz, 6)) * np.exp(-tp * 22), 0.08)
            for h in (0, 0.5):
                tp2 = np.arange(int(0.06 * SR)) / SR
                nz = rng.standard_normal(len(tp2))
                put(tt + q * beat + h * beat, (nz - tr.lowpass(nz, 3)) * np.exp(-tp2 * 60), 0.03)
        tt += bar; bi += 1
    # fade in/out + mute windows (with short ramps)
    gain = np.ones(n)
    ts = np.arange(n) / SR
    gain *= np.clip((ts - t0) / 1.5, 0, 1) * np.clip((t1 - ts) / 1.5, 0, 1)
    for (a, b) in mute:
        gain *= 1 - np.clip(np.minimum((ts - a) / 0.08, (b - ts) / 0.25), 0, 1)
    tr.buf += mus * gain

def voice_track():
    voice = np.zeros(int(DUR * SR) + SR * 2)
    for i in range(len(DURS)):
        x = load_audio(HERE / 'vo' / f'l{i:02d}.mp3')
        j = int(S[i] * SR); voice[j:j + len(x)] += x[:len(voice) - j]
    return voice[:int(DUR * SR) + SR]

def build_sfx():
    tr = Track(DUR)
    rng = np.random.default_rng(2016)
    def chime(t0, g=0.15, base=880):
        for j, m in enumerate((0, 4, 7, 12)):
            t = tr.t(0.6)
            f = base * 2 ** (m / 12)
            tr.add(t0 + j * 0.07, np.sin(2 * np.pi * f * t) * np.exp(-t * 6), g)
    def shutter(t0, g=0.3):
        for off in (0, 0.07):
            t = tr.t(0.05)
            n = rng.standard_normal(len(t))
            tr.add(t0 + off, (n - tr.lowpass(n, 4)) * np.exp(-t * 80), g)
    def whoosh(t0, d, g=0.3):
        t = tr.t(d)
        n = tr.lowpass(rng.standard_normal(len(t)), 10) * 3
        tr.add(t0, n * np.sin(np.pi * t / d) ** 2, g)
    def thunk(t0, g=0.5):
        t = tr.t(0.3)
        tr.add(t0, np.sin(2 * np.pi * 140 * t) * np.exp(-t * 25) + 0.3 * tr.lowpass(rng.standard_normal(len(t)), 5) * np.exp(-t * 40), g)
    def crowd(t0, d, g=0.25):
        t = tr.t(d)
        n = tr.lowpass(rng.standard_normal(len(t)), 18) * 3
        env = np.minimum(1, t / 0.08) * np.exp(-t * 1.6)
        tr.add(t0, n * env * (1 + 0.3 * np.sin(2 * np.pi * 7 * t)), g)
    def pop(t0, g=0.12, f=900):
        t = tr.t(0.12)
        tr.add(t0, np.sin(2 * np.pi * (f + 1200 * t) * t) * np.exp(-t * 35), g)
    def birds(t0, d, g=0.05):
        k = 0.0
        while k < d:
            t = tr.t(0.12)
            f = 3200 + 900 * np.sin(2 * np.pi * 14 * t)
            tr.add(t0 + k, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.12), g)
            k += rng.uniform(0.3, 1.2)
    land = S[8] + L(8)[1] - 0.6
    snap = S[14] + SNAP_T * L(14)[1]
    build_music(tr, S[1] - 0.4, END + 2.0, rng, mute=[(S[8], land - 0.05), (S[9] + 0.05, S[11] - 0.2)])
    birds(0, S[3], 0.04)
    tr.buzz(S[1] + 0.5 * L(1)[1], 1.2, 0.18)
    for j in range(4):
        shutter(S[2] + 0.1 + j * 0.45, 0.25)
    birds(S[3], S[5] - S[3], 0.03)
    tr.steps(S[3], S[4] - S[3], every=0.36, gain=0.08)
    chime(S[4] + 1.35, 0.16)
    for j, (_, _, dl) in enumerate(PHONE_POPS):
        if j % 3 == 0:
            pop(S[5] + dl * (L(5)[1] - 0.5) / 3.8, 0.06, 800 + 40 * (j % 7))
    chime(S[5] + L(5)[1] - 0.5, 0.12, 660)
    whoosh(S[6], 1.0, 0.15)
    whoosh(S[7] + FLIP_T0 - 0.1, 0.6, 0.35)
    tr.heartbeat(S[8] + 0.1, land - S[8] - 0.2, bpm=70, gain=0.25)
    thunk(land, 0.6)
    crowd(land + 0.05, 2.2, 0.35)
    tr.add(S[9], np.zeros(1), 0)                    # (freeze: music muted, only room tone below)
    t9 = tr.t(S[11] - S[9])
    tr.add(S[9], tr.lowpass(rng.standard_normal(len(t9)), 60) * 0.6, 0.04)
    pop(S[10], 0.12, 600)
    for j in range(4):
        pop(S[11] + 0.3 + j * 0.5, 0.04, 1500)      # soft scroll ticks
    for j in range(6):
        pop(S[12] + 0.42 * L(12)[1] + j * 0.18, 0.08, 700 + j * 60)
    chime(S[13] + 0.3, 0.1, 1320)
    chime(S[13] + 1.35, 0.1, 1100)
    shutter(snap, 0.45)
    whoosh(snap, 0.6, 0.2)
    for j in range(10):
        pop(S[15] + 1.2 + j * 0.28, 0.06, 1000 + 80 * (j % 5))
    chime(END + 0.2, 0.14, 880)
    return np.tanh(tr.buf / 0.7) * 0.7             # soft-limit the few loud hits so the music bed is not pushed down

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'video'
    OUT.mkdir(exist_ok=True)
    if mode == 'stills':
        ts = [float(x) for x in sys.argv[2:]] or [round(s + 0.3, 1) for s in S] + [round(s + DURS[i] * 0.8, 1) for i, s in enumerate(S)] + [END + 1.2]
        render_stills(EP, TIMELINE, sorted(set(ts)), OUT / 'stills', end_fn=sc_end)
        print('stills ->', OUT / 'stills', 'dur', round(EP.dur, 2), [round(s, 2) for s in S])
    else:
        render_video(EP, TIMELINE, OUT / 'video_silent.mp4', end_fn=sc_end)
        mix_audio(voice_track(), build_sfx(), OUT / 'mix.wav')
        mux(OUT / 'video_silent.mp4', OUT / 'mix.wav', OUT / 'final.mp4')
        print('final ->', OUT / 'final.mp4', round(EP.dur, 2), 's')
