"""Backrooms — Part 5: "The Floor Gave Way" (cinematic 2.5D).

Usage (from the repo root, after tools/setup.sh):
  python3 episodes/backrooms_05/episode.py stills      # QA frames -> out/stills
  python3 episodes/backrooms_05/episode.py video       # full render + audio mix -> out/final.mp4

Narrator: Leo (12), first person, voice Callum. Line 2 is Max through the toy walkie-talkie (Callum take, ffmpeg
rubberband pitch=1.5 formant=shifted, already applied; radio filter in the mix). Lines 9 and 13 are Max for real,
next to Leo (same pitch shift, dry; line 9 gets a little room echo). Line 1 is Leo whispering into his walkie.
New in this part: cutaway (section of the corridor floor over a drowned office; the floor sags and collapses),
flooded_office (dark office half under black water, flashlight cone, the yellow shaft from the hole, ringing desk
phones, a wake moving under the surface), desk_phone_close, in_water, draw_flashlight, soaked looks leo_w / max_w.
Continues straight from Part 4's cliffhanger (knocking on the red door). The brothers are back together at the end.
"""
import json, math, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'engine'))
import numpy as np
import cairo
from engine import *
from back_sets import *
from back_sets import _sag
from cine import Episode, Cine, end_card, vignette, render_stills, render_video, load_audio, radio_filter, mix_audio, mux
from sfx import Track, SR

OUT = HERE / 'out'
DURS = json.load(open(HERE / 'vo' / 'durs.json'))
TEXT = ["The carpet in the Backrooms is always wet. That night, I found out why.",
        '"Max, back away from that door. Slowly."',
        '"Leo... the floor\'s going soft. It\'s sinking."',
        "Then I felt it too. The carpet sagged under me like a wet sponge.",
        "The knocking stopped. And the whole floor gave way.",
        "We fell through the dark and hit freezing black water.",
        "I came up gasping. My little flashlight still worked.",
        "It was an office. Desks, chairs, wet paper. All of it half underwater.",
        "And floating right in front of me was Max's walkie-talkie.",
        '"Leo! Leo, over here!"',
        "He was hanging onto a desk. Soaked and shaking. But it was really him.",
        "Then every phone on every desk started ringing. All at once.",
        "And out in the dark, the water started to move.",
        '"Leo... something just touched my leg."']
RADIO_LINES = (2,)
EP = Episode(TEXT, DURS, gaps={0: 0.2, 1: 0.15, 2: 0.25, 3: 0.2, 4: 0.35, 5: 0.45, 6: 0.2, 7: 0.3, 8: 0.25,
                               9: 0.15, 10: 0.3, 11: 0.3, 12: 0.35})
S, DURS, END, DUR = EP.S, EP.durs, EP.end, EP.dur
cine = Cine()
WARM_RIM = ('#FFF6C8', 0.4, 6, -4)
RED_RIM = ('#FF8A70', 0.4, -6, -4)
COLD_RIM = ('#BFE6FF', 0.35, -5, -4)
TORCH_RIM = ('#FFF2C4', 0.45, 0, -6)
KNOCK0 = (0.5, 1.0, 1.5)              # knocks still going on the red door, s into line 0
KNOCK4 = (0.1, 0.55)                   # the last two knocks, s into line 4 (then silence)
COLLAPSE_T = (1.7, DURS[4] + 0.35)     # floor breaks during this window of line 4
SPLASH_F = 0.62                        # fraction of line 5 where they hit the water
CLICK_T = 1.75                         # flashlight clicks on, s into line 6
RING_T = 0.35                          # phones start ringing, s into line 11

# ---------------------------------------------------------------- helpers
def flash(ctx, lt, a=0.25, d=0.12, col='#FFFFFF'):
    if 0 <= lt < d:
        setc(ctx, col, a * (1 - lt / d)); ctx.rectangle(0, 0, W, H); ctx.fill()

def darken(ctx, a):
    if a > 0:
        setc(ctx, '#000000', a); ctx.rectangle(0, 0, W, H); ctx.fill()

def static_noise(ctx, t, amt):
    if amt <= 0:
        return
    rng = np.random.default_rng(int(t * 30))
    for _ in range(int(160 * amt)):
        setc(ctx, '#FFFFFF' if rng.random() < 0.5 else '#000000', 0.1 * amt)
        ctx.rectangle(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(2, 16), 2); ctx.fill()

def knock_amt(lt, knocks):
    return max([math.exp(-max(0.0, lt - k) * 9) * (lt >= k) for k in knocks] + [0.0])

def shade_layer(c, a, col='#020405'):
    """darken everything already drawn on a character layer (keeps alpha)"""
    if a > 0:
        c.save(); c.set_operator(cairo.OPERATOR_ATOP); setc(c, col, a); c.paint(); c.restore()

def kid_front(c, x, fy, s, look, t, pose, walkie=None, rex=None, led=0.0, torch=None):
    """front-facing kid; walkie='r'/'l'/'both', rex='l'/'r', torch='r' (flashlight in the right hand, pointing up-left)"""
    draw_character(c, x, fy, s, look, pose, facing=0)
    hl, hr = front_hands(x, fy, s, pose)
    skin = LOOKS[look]['skin']
    if rex in ('l', 'r'):
        h = hl if rex == 'l' else hr
        draw_rex(c, h[0] + 10 * s, h[1] - 30 * s, 0.85 * s, rot=-0.15)
    if walkie in ('l', 'r'):
        h = hr if walkie == 'r' else hl
        draw_walkie(c, h[0] + 4 * s, h[1] + 4 * s, 0.8 * s, led=led, rot=-0.22 if walkie == 'r' else 0.22)
    elif walkie == 'both':
        mx, my = (hl[0] + hr[0]) / 2, (hl[1] + hr[1]) / 2
        draw_walkie(c, mx + 24 * s, my + 44 * s, 0.8 * s, led=led, rot=0.22)
    if torch:
        draw_flashlight(c, hr[0] + 10 * s, hr[1], 0.75 * s, rot=-0.75, on=torch > 0.5)
    setc(c, skin)
    if rex or walkie or torch:
        for h in (hl, hr):
            circle(c, h[0], h[1], 17 * s); c.fill()
    return hl, hr

MOUTH_R = dict(arm_f=0.3, elbow_f=-2.7)
CHEST_L = dict(arm_b=-0.35, elbow_b=-1.55)
CHEST_R = dict(arm_f=-0.35, elbow_f=-1.55)
TORCH_UP = dict(arm_f=0.7, elbow_f=1.9)        # right hand up by the shoulder holding the flashlight
DESK_HANDS = dict(arm_b=0.45, elbow_b=-0.2, arm_f=0.45, elbow_f=-0.2)

def side_kid(c, x, fy, s, look, t, facing=1, extra=None, walkie=False, led=0.0):
    p = default_pose(); p.update(look=(1, 0.0), brow=0.9, blink=blink_at(t, 1 if look.startswith('leo') else 3))
    if walkie:
        p.update(arm_f=0.9, elbow_f=1.9)
    p.update(extra or {})
    pts = draw_character(c, x, fy, s, look, p, facing=facing)
    if walkie:
        hx, hy = pts['hand_f']
        draw_walkie(c, hx + 2 * s * facing, hy + 8 * s, 0.9 * s, led=led, rot=-0.15 * facing)
        setc(c, LOOKS[look]['skin']); circle(c, hx, hy, 17 * s); c.fill()
    return pts

def fall_dy(i, fall):
    return 1400 * fall * fall * (0.8 + 0.1 * i)

def cut_kids(c, t, sag=0.0, collapse=0.0, talk_leo=False, talk_max=False, led=0.0):
    """Leo on the left half of the cutaway floor, Max on the right by the red door; they ride their chunk down."""
    fall = max(0.0, collapse - 0.3) / 0.7
    arms_up = dict(arm_f=2.6, elbow_f=0.3, arm_b=2.4, elbow_b=0.4, leg_f=0.3, leg_b=-0.3)
    for (x, i, look, s, facing, talk) in ((330, 1, 'leo_b', 0.72, 1, talk_leo), (660, 3, 'max', 0.55, 1, talk_max)):
        fy = SLAB_TOP + _sag(x, sag) + fall_dy(i, fall)
        c.save()
        if fall > 0:
            c.translate(x, fy - 250 * s); c.rotate(fall * (0.9 if i == 1 else -1.1)); c.translate(-x, -(fy - 250 * s))
            side_kid(c, x, fy, s, look, t, facing, dict(arms_up, brow=1.0, mouth=0.7, look=(0.3, -0.6)))
        else:
            side_kid(c, x, fy, s, look, t, facing if look == 'leo_b' else 1,
                     dict(mouth=talk_at(t, talk) * 0.4, look=(1, 0.1) if i == 1 else (1, -0.2), brow=0.9,
                          lean=-0.04 * sag), walkie=True, led=led)
        c.restore()

# ---------------------------------------------------------------- scenes
def sc_hook(ctx, t):
    """cutaway: the corridor with the two brothers on either side of the wall... tilt down: black water under the floor"""
    lt = t - S[0]
    k = ease(prog(lt, 0.6, DURS[0] + 0.2))
    z, cy = lerp(1.45, 1.0, k), lerp(640, 960, k)
    kn = knock_amt(lt, KNOCK0)
    def bg(b, t):
        camera(b, z, 540, cy)
        cutaway(b, t, knock=kn)
    def fg(c, t):
        camera(c, z, 540, cy)
        cut_kids(c, t, led=1.0 if (t * 2) % 1 < 0.5 else 0.0)
    cine.frame(ctx, t, bg, fg, blur=1, rim=WARM_RIM, shade=False, dust=0.2, vig=0.65)
    flash(ctx, lt, 0.6, 0.3, '#000000')

def sc_whisper(ctx, t):
    """close on Leo, walkie at his mouth, whispering, eyes on the floor"""
    lt = t - S[1]
    def bg(b, t):
        camera(b, 1.4, 540, 700)
        backrooms_hall(b, t)
    def fg(c, t):
        camera(c, 1.0 + 0.04 * ease(prog(lt, 0, DURS[1])), 540, 1000)
        p = default_pose(); p.update(MOUTH_R); p.update(look=(0.25, 0.55), brow=1.0, blink=blink_at(t, 2),
                                                         mouth=0.35 * talk_at(t, lt < DURS[1] - 0.2))
        kid_front(c, 540, 2300, 2.4, 'leo_b', t, p, walkie='r', led=1.0)
    cine.frame(ctx, t, bg, fg, blur=6, rim=WARM_RIM, dust=0.25, vig=0.75)

def sc_max_sink(ctx, t):
    """Max backing away from the red door, walkie in both hands; the carpet under him darkens, wet and sinking"""
    lt = t - S[2]
    k = ease(prog(lt, 0, DURS[2] + 0.25))
    kn = knock_amt(lt, (0.3, 2.6))
    def bg(b, t):
        camera(b, 1.15 + 0.05 * k, 540, 1000, rot=0.015 * k)
        red_door_wall(b, t, knock=kn, dark=0.42)
    def fg(c, t):
        camera(c, 1.0 + 0.06 * k, 540, 1000 + 40 * k, rot=0.015 * k)
        fy = 1880 + 40 * k
        g = cairo.RadialGradient(540, fy, 10, 540, fy, 420)                               # dark wet dip in the carpet
        g.add_color_stop_rgba(0, 0.05, 0.04, 0.02, 0.75 * k); g.add_color_stop_rgba(1, 0.05, 0.04, 0.02, 0)
        c.save(); c.scale(1, 0.28); c.translate(0, fy / 0.28 - fy)
        c.rectangle(0, 0, W, H * 4); c.set_source(g); c.fill(); c.restore()
        c.save(); c.rectangle(0, 0, W, fy - 70 * k); c.clip()
        p = default_pose(); p.update(CHEST_L); p.update(CHEST_R); p.update(look=(0.1, 0.7 * k), brow=1.0,
                                                                          blink=blink_at(t, 3), mouth=talk_at(t, lt < DURS[2] - 0.2))
        kid_front(c, 540, fy, 1.6, 'max', t, p, walkie='both', led=1.0)
        c.restore()
        setc(c, '#2A2210', 0.9); ellipse(c, 540, fy - 70 * k, 190 + 60 * k, 30); c.fill()   # the carpet closing over his shoes
        setc(c, '#FFF6C8', 0.35 * k); ellipse(c, 500, fy - 76 * k, 110, 7); c.fill()       # wet sheen
    cine.frame(ctx, t, bg, fg, blur=5, rim=RED_RIM, dust=0.2, vig=0.75)
    static_noise(ctx, t, 0.25)

def draw_sneaker(c, x, y, s, flip=1):
    """a kid's white sneaker seen from the front-side, (x, y) = bottom centre; jeans leg rising out of it"""
    c.save(); c.translate(x, y); c.scale(s * flip, s)
    thick_line(c, (0, -120), (-10, -900), 150, LOOKS['leo_b']['pants'])                 # jeans
    setc(c, '#232733'); rrect(c, -82, -150, 164, 40, 12); c.fill()                       # hem
    setc(c, '#E6E6E6'); poly(c, [(-80, -110), (70, -110), (150, -40), (160, 0), (-90, 0), (-100, -50)]); c.fill()
    setc(c, '#BDBDBD'); rrect(c, -100, -22, 265, 26, 10); c.fill()                       # sole
    setc(c, '#9A9A9A'); c.set_line_width(5)
    for k in range(4):                                                                    # laces
        c.move_to(-20 + k * 22, -100 + k * 14); c.line_to(30 + k * 22, -108 + k * 14); c.stroke()
    setc(c, '#2F5D7C'); poly(c, [(60, -60), (130, -40), (140, -22), (70, -30)]); c.fill()  # stripe
    c.restore()

def sc_feet(ctx, t):
    """low angle on the carpet: Leo's sneakers sinking into it, water welling up around them"""
    lt = t - S[3]
    sink = 95 * ease(prog(lt, 0.3, DURS[3]))
    def bg(b, t):
        camera(b, 1.5, 540, 1350)
        backrooms_hall(b, t)
    def fg(c, t):
        camera(c, 1.0, 540, 960)
        base = 1560
        g = cairo.RadialGradient(540, base, 10, 540, base, 560)                          # the dark wet dip
        g.add_color_stop_rgba(0, 0.10, 0.08, 0.03, 0.85 * (0.3 + 0.7 * sink / 95)); g.add_color_stop_rgba(1, 0.10, 0.08, 0.03, 0)
        c.save(); c.scale(1, 0.3); c.translate(0, base / 0.3 - base)
        c.rectangle(0, 0, W, H * 4); c.set_source(g); c.fill(); c.restore()
        for (x, fl) in ((380, -1), (700, 1)):
            c.save(); c.rectangle(0, 0, W, base - sink + 10); c.clip()
            draw_sneaker(c, x, base + 10 - 0 * sink + sink * 0.0, 1.25, fl)
            c.restore()
        for (x, fl) in ((380, -1), (700, 1)):
            yl = base - sink + 10
            setc(c, '#8E7838'); ellipse(c, x + 10 * fl, yl + 4, 230, 30); c.fill()          # carpet lip closing over
            setc(c, '#2E3A2E', 0.8); ellipse(c, x + 10 * fl, yl, 190 + sink * 0.5, 16 + sink * 0.08); c.fill()   # water
            setc(c, '#FFF6C8', 0.45); ellipse(c, x - 40, yl - 4, 70, 5); c.fill()
        for k in range(3):
            ph = (lt * 0.6 + k / 3) % 1
            c.set_line_width(3); setc(c, '#FFF6C8', 0.35 * (1 - ph))
            ellipse(c, 540, base - sink + 14, 360 + 280 * ph, 30 + 30 * ph); c.stroke()
    cine.frame(ctx, t, bg, fg, blur=5, rim=WARM_RIM, dust=0.2, vig=0.75)

def sc_collapse(ctx, t):
    """cutaway again: two last knocks, silence, the floor bows... and breaks; both brothers drop into the dark"""
    lt = t - S[4]
    kn = knock_amt(lt, KNOCK4)
    sag = 0.35 + 0.65 * ease(prog(lt, 0.6, COLLAPSE_T[0] + 0.3))
    col = prog(lt, COLLAPSE_T[0], COLLAPSE_T[1])
    sh = 12 * clamp(col * 4) * (1 - col * 0.5)
    ox, oy = shake_offset(t, sh)
    cy = 960 + 120 * ease(clamp((col - 0.3) / 0.7))
    def bg(b, t):
        camera(b, 1.0, 540 + ox, cy + oy)
        cutaway(b, t, sag=sag, collapse=col, knock=kn, splash=clamp((col - 0.85) / 0.15))
    def fg(c, t):
        camera(c, 1.0, 540 + ox, cy + oy)
        c.save(); c.rectangle(0, -200, W, CUT_WATER); c.clip()
        cut_kids(c, t, sag=sag, collapse=col, led=1.0)
        c.restore()
    cine.frame(ctx, t, bg, fg, blur=1, rim=WARM_RIM, shade=False, dust=0.2 + 0.6 * col, vig=0.65)
    flash(ctx, lt - COLLAPSE_T[0], 0.35, 0.12, '#FFFFFF')

def sc_fall(ctx, t):
    """falling through black: the yellow hole shrinking above, carpet chunks tumbling... SPLASH. Underwater: bubbles."""
    lt = t - S[5]
    d = DURS[5] + 0.45
    ts = SPLASH_F * DURS[5]
    rng = np.random.default_rng(11)
    if lt < ts:
        k = lt / ts
        setc(ctx, '#030303'); ctx.paint()
        r = lerp(380, 60, ease(k))
        glow(ctx, 540, 140, r * 2.2, '#FFE9A0', 0.35)
        setc(ctx, '#E9D98A'); ellipse(ctx, 540, 140, r, r * 0.35); ctx.fill()
        g = cairo.LinearGradient(0, 140, 0, 1500)
        g.add_color_stop_rgba(0, 1, 0.93, 0.6, 0.25); g.add_color_stop_rgba(1, 1, 0.93, 0.6, 0)
        poly(ctx, [(540 - r, 140), (540 + r, 140), (540 + r * 2.5, 1500), (540 - r * 2.5, 1500)]); ctx.set_source(g); ctx.fill()
        for j in range(26):                                                                # rushing streaks
            x = rng.uniform(0, W); sp = rng.uniform(1800, 3200)
            y = (rng.uniform(0, H) - lt * sp) % (H + 300) - 150
            setc(ctx, '#FFF6C8', 0.12); ctx.rectangle(x, y, 3, 160); ctx.fill()
        for j in range(7):                                                                 # chunks of floor
            x = rng.uniform(80, 1000); y0 = rng.uniform(200, 1700); sz = rng.uniform(40, 110)
            y = y0 - lt * rng.uniform(-60, 120); rot = rng.uniform(-2, 2) * lt
            ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
            setc(ctx, '#3E382E'); ctx.rectangle(-sz, -sz * 0.35, sz * 2, sz * 0.7); ctx.fill()
            setc(ctx, '#7C6A30'); ctx.rectangle(-sz, -sz * 0.35, sz * 2, sz * 0.25); ctx.fill()
            ctx.restore()
        arms_up = dict(arm_f=2.7, elbow_f=0.3, arm_b=2.5, elbow_b=0.4, leg_f=0.4, leg_b=-0.3, brow=1.0, mouth=0.8,
                       look=(0.2, -0.7))
        for (x, y, s, look, rs, rot0) in ((400, 1000, 1.2, 'leo_b', 0.5, -0.3), (700, 1250, 0.95, 'max', -0.7, 0.4)):
            ctx.save(); ctx.translate(x, y + 30 * math.sin(lt * 2)); ctx.rotate(rot0 + rs * lt); ctx.translate(-x, -y)
            draw_character(ctx, x, y + 250 * s, s, look, arms_up, facing=1 if look == 'leo_b' else -1)
            ctx.restore()
        darken(ctx, 0.25)
        vignette_amt = 0.8
    else:
        u = lt - ts
        vgrad(ctx, 0, 0, W, H, '#123038', '#020607')
        for j in range(5):                                                                 # light from the surface
            x = 200 + j * 170 + 40 * math.sin(lt + j)
            g = cairo.LinearGradient(0, 0, 0, 1400)
            g.add_color_stop_rgba(0, 0.7, 0.9, 0.95, 0.12); g.add_color_stop_rgba(1, 0.7, 0.9, 0.95, 0)
            poly(ctx, [(x - 30, 0), (x + 30, 0), (x + 120, 1400), (x - 60, 1400)]); ctx.set_source(g); ctx.fill()
        for (x, y, s, look) in ((420, 1000, 1.15, 'leo_w'), (690, 1200, 0.9, 'max_w')):     # kids sinking, then kicking up
            p = dict(arm_f=1.6 + 0.6 * math.sin(lt * 5), elbow_f=0.6, arm_b=1.5 - 0.6 * math.sin(lt * 5), elbow_b=0.6,
                     leg_f=0.4 * math.sin(lt * 6), leg_b=-0.4 * math.sin(lt * 6), mouth=0.0, brow=1.0, blink=0.8)
            ctx.save(); ctx.push_group()
            draw_character(ctx, x, y + 250 * s + 120 * (1 - math.exp(-u * 3)) - 60 * u, s, look, p,
                           facing=1 if look == 'leo_w' else -1)
            shade_layer(ctx, 0.55, '#06181C')
            ctx.pop_group_to_source(); ctx.paint(); ctx.restore()
        for j in range(60):                                                                # bubbles
            x = rng.uniform(250, 850); r = rng.uniform(4, 16); sp = rng.uniform(300, 900)
            y = 1500 - ((u * sp + rng.uniform(0, 400)) % 1600)
            ctx.set_line_width(2); setc(ctx, '#CDEFF5', 0.55); circle(ctx, x + 10 * math.sin(u * 4 + j), y, r); ctx.stroke()
        flash(ctx, u, 0.9, 0.25, '#DDF4F8')
    vignette(ctx, 0.8)

def sc_surface(ctx, t):
    """Leo bursts up through the surface, soaked, gasping; the flashlight in his fist clicks on"""
    lt = t - S[6]
    rise = ease_out(prog(lt, 0, 0.6))
    on = 1.0 if lt > CLICK_T else 0.0
    wy = 1600
    def bg(b, t):
        camera(b, 1.3, 540, 820)
        flooded_office(b, t, shaft=0.8, amb=0.16)
    def fg(c, t):
        camera(c, 1.0, 540, 1000)
        fy = lerp(2900, 2300, rise)
        p = default_pose(); p.update(TORCH_UP); p.update(arm_b=0.35, elbow_b=0.3)
        p.update(look=(0.0, -0.1), brow=1.0, blink=0.0 if lt < 1.2 else blink_at(t, 2),
                 mouth=lerp(0.9, 0.3, prog(lt, 0.3, 1.2)) + 0.25 * talk_at(t, lt < DURS[6] - 0.2) * (lt > 1.2))
        state = {}
        def draw(cc):
            state['h'] = kid_front(cc, 540, fy, 2.4, 'leo_w', t, p, torch=on if lt > 0.3 else 0.0)
        in_water(c, draw, wy, t, 540, 420)
        hl, hr = state['h']
        if on:
            tip = (hr[0] + 10 * 2.4 + math.cos(-0.75) * 60 * 2.4 * 0.75, hr[1] + math.sin(-0.75) * 60 * 2.4 * 0.75)
            draw_beam(c, tip, (math.cos(-0.75), math.sin(-0.75)), length=900, spread=0.22, alpha=0.4)
        drips_on(c, t, [(470, 1010), (600, 1030), (420, 1080), (650, 1200)], 2.0)
        if lt < 0.8:                                                                       # spray as he breaks the surface
            for j in range(18):
                a = -math.pi / 2 + (j - 9) * 0.16; v = 700 + 40 * (j % 5); u = lt
                x = 540 + math.cos(a) * v * u; y = wy + math.sin(a) * v * u + 1400 * u * u
                if y < wy:
                    setc(c, '#CDEFF5', 0.8 * (1 - lt / 0.8)); circle(c, x, y, 9); c.fill()
    cine.frame(ctx, t, bg, fg, blur=6, rim=TORCH_RIM if on else COLD_RIM, dust=0.0, vig=0.8)
    flash(ctx, lt - CLICK_T, 0.25, 0.08, '#FFF6C8')

def pov_torch(c, t, ang, k=1.0):
    """bottom of frame: Leo's fist with the flashlight, sleeve dripping"""
    bx, by = 560 + 30 * math.sin(t * 1.1), 1880 + 10 * math.sin(t * 1.7)
    rot = ang
    thick_line(c, (bx + 140, 2100), (bx, by), 150, LOOKS['leo_w']['jacket'])
    draw_flashlight(c, bx, by - 20, 1.7, rot=rot, on=True)
    setc(c, LOOKS['leo_w']['skin']); circle(c, bx - 30, by - 10, 62); c.fill()
    setc(c, '#C9946C'); c.set_line_width(5)
    for j in range(3):
        c.move_to(bx - 70 + j * 26, by - 50); c.line_to(bx - 64 + j * 26, by + 20); c.stroke()
    return (bx + math.cos(rot) * 100, by - 20 + math.sin(rot) * 100)

def sc_office(ctx, t):
    """POV: the flashlight beam sweeps the drowned office — desks, partitions, chairs, paper floating"""
    lt = t - S[7]
    ang = lerp(-math.pi / 2 - 0.55, -math.pi / 2 + 0.45, ease(prog(lt, 0.2, DURS[7] + 0.2)))
    bob = 10 * math.sin(t * 1.5)
    def bg(b, t):
        camera(b, 1.2 + 0.08 * ease(prog(lt, 0, DURS[7])), 540, 900)
        tip = (560 + 30 * math.sin(t * 1.1) + math.cos(ang) * 100, 1860 + math.sin(ang) * 100)
        flooded_office(b, t, beam=(tip[0], tip[1] + 120, ang, 0.24, 2100), bob=bob, amb=0.27,
                       ripples=[(0.1, 1.2, (lt * 0.5) % 1), (-0.5, 2.2, (lt * 0.5 + 0.5) % 1)])
    def fg(c, t):
        camera(c, 1.0, 540, 960)
        pov_torch(c, t, ang)
    cine.frame(ctx, t, bg, fg, blur=2, rim=None, shade=False, dust=0.15, vig=0.8)

def sc_walkie(ctx, t):
    """looking down at the black water: Max's walkie-talkie floating in the beam, LED dead, slowly turning"""
    lt = t - S[8]
    def bg(b, t):
        camera(b, 1.0 + 0.12 * ease(prog(lt, 0, DURS[8] + 0.25)), 540, 980)
        vgrad(b, 0, 0, W, H, '#0F262B', '#050C0E')
        g = cairo.RadialGradient(560, 980, 20, 560, 980, 620)
        g.add_color_stop_rgba(0, 1, 0.95, 0.75, 0.32); g.add_color_stop_rgba(1, 1, 0.95, 0.75, 0)
        b.rectangle(0, 0, W, H); b.set_source(g); b.fill()
        b.set_line_width(3)
        for k in range(14):
            y = 300 + k * 110 + 8 * math.sin(t * 1.3 + k)
            setc(b, '#7FB8C4', 0.08); b.move_to(0, y)
            for x in range(0, W + 40, 40):
                b.line_to(x, y + 10 * math.sin(x * 0.012 + t * 1.6 + k))
            b.stroke()
        setc(b, '#C9D2CF', 0.6); poly(b, [(140, 520), (360, 480), (390, 560), (170, 610)]); b.fill()
        setc(b, '#C9D2CF', 0.5); poly(b, [(760, 1500), (960, 1460), (990, 1540), (790, 1590)]); b.fill()
        for k in range(3):
            ph = (lt * 0.45 + k / 3) % 1
            b.set_line_width(4); setc(b, '#BFE6EE', 0.4 * (1 - ph))
            ellipse(b, 560, 1000, 180 + 340 * ph, 70 + 130 * ph); b.stroke()
        y = 1040 + 12 * math.sin(t * 1.8)
        draw_walkie(b, 600, y, 3.0, led=0.0, rot=1.35 + 0.08 * lt)
        setc(b, '#0F262B', 0.45); ellipse(b, 560, y + 40, 260, 60); b.fill()               # waterline over its lower edge
        setc(b, '#BFE6EE', 0.4); b.set_line_width(4); ellipse(b, 560, y + 10, 250, 70); b.stroke()
    cine.frame(ctx, t, bg, None, blur=1, dust=0.1, vig=0.85)

def office_kid_pos(h, X, Z):
    wx, wy = h.P(X, 0, Z)
    return wx, wy, 0.36 * h.f / 620 / Z * 2.4

def sc_overhere(ctx, t):
    """the beam swings right and finds him: Max clinging to a desk, waving one arm"""
    lt = t - S[9]
    k = ease(prog(lt, 0, 0.7))
    ang = lerp(-math.pi / 2 + 0.1, -math.pi / 2 + 0.62, k)
    zk = ease(prog(lt, 0.5, DURS[9] + 0.15))
    h = Office()
    mx, my, ms = office_kid_pos(h, 0.85, 2.45)
    z, cx, cy = lerp(1.0, 1.9, zk), lerp(540, mx, zk), lerp(960, my - 40, zk)
    def bg(b, t):
        camera(b, z, cx, cy)
        tip = (560 + math.cos(ang) * 100, 1860 + math.sin(ang) * 100)
        flooded_office(b, t, h=h, beam=(tip[0], tip[1], ang, 0.22, 1900), ripples=[(0.85, 2.45, (lt * 0.8) % 1)])
    def fg(c, t):
        camera(c, z, cx, cy)
        p = default_pose()
        p.update(arm_f=2.75 + 0.35 * math.sin(lt * 9), elbow_f=0.25, arm_b=0.9, elbow_b=1.2, brow=1.0,
                 mouth=talk_at(t, lt < DURS[9] - 0.1) * 0.9, look=(0, -0.1))
        def draw(cc):
            draw_character(cc, mx, my + 330 * ms, ms, 'max_w', p, facing=0)
        in_water(c, draw, my, t, mx, 150 * ms * 2.4)
        shade_layer(c, 0.25 * (1 - k))
    cine.frame(ctx, t, bg, fg, blur=2, rim=TORCH_RIM, shade=False, dust=0.1, vig=0.8)
    if not (lt > 0.7):
        pass

def sc_max_close(ctx, t):
    """Max close in the beam: soaked, teeth chattering, both hands on the desk edge; it's really him"""
    lt = t - S[10]
    jit = 3 * math.sin(t * 43) + 2 * math.sin(t * 61)
    wy = 1650
    def bg(b, t):
        camera(b, 1.35, 640, 820)
        flooded_office(b, t, shaft=0.6, amb=0.14)
    def fg(c, t):
        camera(c, 1.0 + 0.04 * ease(prog(lt, 0, DURS[10])), 540, 1000)
        p = default_pose(); p.update(DESK_HANDS)
        p.update(look=(0.0, 0.05), brow=lerp(1.0, 0.6, prog(lt, 2.5, 4.5)), blink=blink_at(t, 3),
                 mouth=0.12 + 0.08 * abs(math.sin(t * 30)))
        def draw(cc):
            draw_character(cc, 540 + jit, 2440, 2.5, 'max_w', p, facing=0)
        in_water(c, draw, wy, t, 540, 420, ring=False)
        setc(c, '#3B342C'); c.rectangle(-40, wy - 40, W + 80, 46); c.fill()               # the desk edge he clings to
        setc(c, '#2A251F'); c.rectangle(-40, wy + 6, W + 80, 30); c.fill()
        hl, hr = front_hands(540 + jit, 2440, 2.5, p)
        for hnd in (hl, hr):
            setc(c, LOOKS['max_w']['skin']); ellipse(c, hnd[0], wy - 36, 46, 30); c.fill()
            setc(c, '#C9946C'); c.set_line_width(5)
            for j in range(3):
                c.move_to(hnd[0] - 26 + j * 24, wy - 54); c.line_to(hnd[0] - 24 + j * 24, wy - 20); c.stroke()
        drips_on(c, t, [(470 + jit, 900), (620 + jit, 920), (420 + jit, 1000), (660 + jit, 1060)], 2.0)
    cine.frame(ctx, t, bg, fg, blur=6, rim=TORCH_RIM, dust=0.0, vig=0.8)

def sc_phone(ctx, t):
    """one desk phone rings... then the wide: every phone in the dark, red lights blinking on the water"""
    lt = t - S[11]
    ring = 1.0 if lt > RING_T else 0.0
    if lt < DURS[11] * 0.48:
        def bg(b, t):
            camera(b, 1.0 + 0.05 * ease(prog(lt, 0, DURS[11] * 0.5)), 540, 1000)
            desk_phone_close(b, t, ring=ring, led=ring)
        cine.frame(ctx, t, bg, None, blur=1, dust=0.1, vig=0.8)
        flash(ctx, lt - RING_T, 0.25, 0.1, '#FF3B30')
    else:
        u = lt - DURS[11] * 0.48
        def bg(b, t):
            camera(b, 1.08 - 0.06 * ease(prog(u, 0, 3)), 540, 900)
            flooded_office(b, t, phones=1.0, shaft=0.5, amb=0.12,
                           beam=(560 + math.cos(-1.57) * 100, 1860 - 100, -1.57 + 0.05 * math.sin(t * 2), 0.2, 1500))
        cine.frame(ctx, t, bg, None, blur=2, dust=0.1, vig=0.85)

def sc_move(ctx, t):
    """the beam on the water... out past the desks a wake starts gliding toward us"""
    lt = t - S[12]
    k = prog(lt, 0.6, DURS[12] + 0.35)
    wz = lerp(9.0, 1.5, ease(k))
    ang = -math.pi / 2 + 0.03 * math.sin(t * 7) + 0.02 * math.sin(t * 13)
    def bg(b, t):
        camera(b, 1.0 + 0.1 * ease(prog(lt, 0, DURS[12] + 0.35)), 540, 920)
        tip = (560 + math.cos(ang) * 100, 1860 + math.sin(ang) * 100)
        flooded_office(b, t, phones=1.0, shaft=0.45, amb=0.12, beam=(tip[0], tip[1], ang, 0.22, 1900),
                       wake=(0.15 + 0.2 * math.sin(lt * 0.7), wz, clamp(k * 3)))
    def fg(c, t):
        camera(c, 1.0, 540, 960)
        pov_torch(c, t, ang)
    cine.frame(ctx, t, bg, fg, blur=2, rim=None, shade=False, dust=0.1, vig=0.85)

def sc_touch(ctx, t):
    """Max close, frozen, eyes down at the water; a long dark shape slides past under the surface. Torch dies."""
    lt = t - S[13]
    wy = 1600
    sx = lerp(-300, 1450, ease(prog(lt, 0.8, 2.9)))
    def bg(b, t):
        camera(b, 1.35, 640, 820)
        flooded_office(b, t, phones=1.0, shaft=0.4, amb=0.1)
    def fg(c, t):
        camera(c, 1.04 + 0.08 * ease(prog(lt, 0, DURS[13])), 540, 1020)
        p = default_pose(); p.update(CHEST_L); p.update(CHEST_R)
        p.update(look=(0.1, 0.85), brow=1.0, blink=0.0, mouth=0.3 * talk_at(t, lt < DURS[13] - 0.2))
        def draw(cc):
            draw_character(cc, 540, 2400, 2.45, 'max_w', p, facing=0)
        in_water(c, draw, wy, t, 540, 400)
        c.save(); c.rectangle(0, wy + 6, W, H); c.clip()                                    # the thing under the surface
        g = cairo.RadialGradient(540, wy + 200, 20, 540, wy + 200, 600)
        g.add_color_stop_rgba(0, 0.25, 0.45, 0.5, 0.55); g.add_color_stop_rgba(1, 0.25, 0.45, 0.5, 0)
        c.rectangle(0, wy, W, H); c.set_source(g); c.fill()
        g = cairo.LinearGradient(sx - 520, 0, sx + 200, 0)
        g.add_color_stop_rgba(0, 0.0, 0.01, 0.01, 0); g.add_color_stop_rgba(0.7, 0.0, 0.01, 0.01, 0.75)
        g.add_color_stop_rgba(1, 0.0, 0.01, 0.01, 0.0)
        ellipse(c, sx - 160, wy + 170, 460, 70); c.set_source(g); c.fill()
        setc(c, '#000203', 0.8); ellipse(c, sx + 10, wy + 160, 70, 30); c.fill()
        c.restore()
        c.set_line_width(4); setc(c, '#BFE6EE', 0.5)                                       # the surface bulging above it
        c.move_to(sx - 360, wy + 4); c.curve_to(sx - 200, wy - 10, sx - 40, wy - 10, sx + 60, wy + 4); c.stroke()
        drips_on(c, t, [(480, 930), (610, 950)], 2.0)
        shade_layer(c, 0.15)
    cine.frame(ctx, t, bg, fg, blur=6, rim=TORCH_RIM, dust=0.0, vig=0.85)
    off = lt > DURS[13] - 0.5 and (lt > DURS[13] - 0.15 or (lt * 14) % 1 < 0.5)
    if off:
        darken(ctx, 0.92)

def sc_end(ctx, t):
    end_card(ctx, EP, t, 'PART 6?', 'BACKROOMS')

TIMELINE = [
    (0, S[1], sc_hook, 1640),
    (S[1], S[2], sc_whisper, 1720),
    (S[2], S[3], sc_max_sink, 1700),
    (S[3], S[4], sc_feet, 520),
    (S[4], S[5], sc_collapse, 1720),
    (S[5], S[6], sc_fall, 1640),
    (S[6], S[7], sc_surface, 1720),
    (S[7], S[8], sc_office, 1440),
    (S[8], S[9], sc_walkie, 1640),
    (S[9], S[10], sc_overhere, 1640),
    (S[10], S[11], sc_max_close, 1740),
    (S[11], S[12], sc_phone, 1720),
    (S[12], S[13], sc_move, 1440),
    (S[13], END + 0.0001, sc_touch, 600),
    (END, DUR + 1, sc_end, None),
]

# ---------------------------------------------------------------- audio
def room_echo(x, delays=(0.11, 0.23, 0.37), gains=(0.35, 0.22, 0.12)):
    out = np.concatenate([x, np.zeros(int(0.5 * SR))])
    for d, g in zip(delays, gains):
        j = int(d * SR); out[j:j + len(x)] += x * g
    return out

def voice_track():
    voice = np.zeros(int(DUR * SR) + SR * 2)
    for i in range(len(DURS)):
        x = load_audio(HERE / 'vo' / f'l{i:02d}.mp3')
        if i in RADIO_LINES:
            x = radio_filter(x) * 1.3
        if i == 9:
            x = room_echo(x)
        if i >= 6:                                                   # big wet room
            x = room_echo(x, (0.07, 0.15), (0.12, 0.06))
        j = int(S[i] * SR); voice[j:j + len(x)] += x[:len(voice) - j]
    return voice[:int(DUR * SR) + SR]

def build_sfx():
    tr = Track(DUR)
    rng = np.random.default_rng(15)
    def hum(t0, d, g=0.05, f=120):
        t = tr.t(d)
        s = (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * 2 * f * t) + 0.12 * np.sign(np.sin(2 * np.pi * 3 * f * t)))
        env = np.minimum(1, t / 0.4) * np.minimum(1, (d - t) / 0.3)
        tr.add(t0, s * env, g)
    def static(t0, d, g=0.05):
        t = tr.t(d)
        tr.add(t0, rng.standard_normal(len(t)) * (0.6 + 0.4 * (np.sin(2 * np.pi * 3 * t) > 0)), g)
    def squelch(t0, g=0.25):
        t = tr.t(0.18)
        tr.add(t0, np.sin(2 * np.pi * 1400 * t) * np.exp(-t * 120) + rng.standard_normal(len(t)) * np.exp(-t * 25) * 0.6, g)
    def creak(t0, d, g=0.3, f0=60):
        """a floor groaning: slow, wobbling low saw"""
        t = tr.t(d)
        f = f0 * (1 + 0.15 * np.sin(2 * np.pi * 0.7 * t) + 0.3 * t / d)
        ph = 2 * np.pi * np.cumsum(f) / SR
        s = tr.lowpass(np.sign(np.sin(ph)) * (0.5 + 0.5 * np.sin(2 * np.pi * 3.1 * t)), 30)
        tr.add(t0, s * np.minimum(1, t / 0.3) * np.minimum(1, (d - t) / 0.2), g)
    def squish(t0, g=0.25):
        t = tr.t(0.35)
        tr.add(t0, tr.lowpass(rng.standard_normal(len(t)), 25) * np.exp(-t * 9) * (0.5 + 0.5 * np.sin(2 * np.pi * 9 * t)), g)
    def crash(t0, g=0.8):
        t = tr.t(1.6)
        tr.add(t0, tr.lowpass(rng.standard_normal(len(t)), 6) * np.exp(-t * 3) * 1.5 + np.sin(2 * np.pi * 42 * t) * np.exp(-t * 2.5), g)
    def wind(t0, d, g=0.35):
        t = tr.t(d)
        tr.add(t0, tr.lowpass(rng.standard_normal(len(t)), 18) * (t / d) ** 1.5 * 2, g)
    def splash(t0, g=0.9):
        t = tr.t(1.2)
        n = rng.standard_normal(len(t))
        hp = n - tr.lowpass(n, 8)
        tr.add(t0, hp * np.exp(-t * 5) * 1.6 + np.sin(2 * np.pi * 55 * t) * np.exp(-t * 6), g)
    def underwater(t0, d, g=0.4):
        t = tr.t(d)
        tr.add(t0, tr.lowpass(rng.standard_normal(len(t)), 120) * 6 * np.minimum(1, (d - t) / 0.3), g)
        for k in range(int(d * 9)):                                  # bubbles
            tb = tr.t(0.06); f = rng.uniform(500, 1400)
            tr.add(t0 + rng.uniform(0, d - 0.1), np.sin(2 * np.pi * f * (1 + 4 * tb) * tb) * np.exp(-tb * 60), g * 0.25)
    def lapping(t0, d, g=0.12):
        t = tr.t(d)
        tr.add(t0, tr.lowpass(rng.standard_normal(len(t)), 60) * 3 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.35 * t)) ** 2, g)
    def drip(t0, g=0.12):
        t = tr.t(0.15)
        tr.add(t0, np.sin(2 * np.pi * 1300 * (1 - 0.3 * t / 0.15) * t) * np.exp(-t * 40), g)
    def click(t0, g=0.4):
        t = tr.t(0.04)
        tr.add(t0, rng.standard_normal(len(t)) * np.exp(-t * 200) + np.sin(2 * np.pi * 2500 * t) * np.exp(-t * 150), g)
    def ring(t0, d, g=0.1, det=1.0):
        """an old office phone: 440+480 Hz, warbled, two short rings then a pause"""
        t = tr.t(d)
        s = (np.sin(2 * np.pi * 440 * det * t) + np.sin(2 * np.pi * 480 * det * t)) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 20 * t)))
        cyc = t % 3.0
        gate = ((cyc < 0.4) | ((cyc > 0.6) & (cyc < 1.0))).astype(float)
        tr.add(t0, tr.lowpass(s * gate, 3), g)
    def swish(t0, d, g=0.3):
        t = tr.t(d)
        tr.add(t0, tr.lowpass(rng.standard_normal(len(t)), 40) * 3 * np.sin(np.pi * t / d) ** 2, g)
    office0 = S[5] + SPLASH_F * DURS[5]
    tr.drone(0, END, 0.06)
    tr.stinger(0.05, 0.8)
    hum(0, S[5] + 0.3, 0.03)
    for k in KNOCK0:
        tr.knock(S[0] + k, 0.6)
    for k in (0.3, 2.6):
        tr.knock(S[2] + k, 0.45)
    for k in KNOCK4:
        tr.knock(S[4] + k, 0.55)
    for i in RADIO_LINES:
        squelch(S[i] - 0.12, 0.22); static(S[i] - 0.1, DURS[i] + 0.2, 0.025)
    squelch(S[1] - 0.1, 0.18)
    tr.heartbeat(0.3, S[3], bpm=95, gain=0.3)
    creak(S[2] + 1.0, DURS[2], 0.18)
    squish(S[3] + 0.5, 0.3); squish(S[3] + 1.6, 0.25); squish(S[3] + 3.0, 0.3)
    creak(S[3] + 0.3, DURS[3] + 1.5, 0.3, 50)
    creak(S[4] + 0.8, COLLAPSE_T[0] - 0.6, 0.45, 40)
    crash(S[4] + COLLAPSE_T[0], 0.9)
    tr.stinger(S[4] + COLLAPSE_T[0], 0.6)
    wind(S[4] + COLLAPSE_T[0] + 0.3, S[5] + SPLASH_F * DURS[5] - S[4] - COLLAPSE_T[0] - 0.3, 0.4)
    splash(office0, 1.0)
    underwater(office0 + 0.05, S[6] - office0 + 0.1, 0.45)
    splash(S[6] + 0.05, 0.5)
    lapping(S[6], END - S[6], 0.14)
    for k in np.arange(S[6] + 0.7, END, 1.37):
        drip(k, 0.08)
    click(S[6] + CLICK_T, 0.5)
    tr.heartbeat(S[8], S[9] - S[8], bpm=110, gain=0.35)
    tr.stinger(S[8] + 0.2, 0.4)
    for j, det in enumerate((1.0, 0.97, 1.03, 0.94, 1.06)):
        ring(S[11] + RING_T + j * 0.13, END - S[11] - RING_T + 0.2, 0.09 if j == 0 else 0.05, det)
    tr.stinger(S[11] + RING_T, 0.45)
    swish(S[12] + 0.8, DURS[12] + 0.6, 0.35)
    tr.heartbeat(S[12], END - S[12], bpm=135, gain=0.5)
    swish(S[13] + 1.2, 1.4, 0.4)
    tr.stinger(END - 0.15, 1.0)
    return tr.buf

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
