"""Last Train — Part 3: "The First Stop" (cinematic 2.5D).

Usage (from the repo root, after tools/setup.sh):
  python3 episodes/lasttrain_03/episode.py stills      # QA frames -> out/stills
  python3 episodes/lasttrain_03/episode.py video       # full render + audio mix -> out/final.mp4

Narrator: Callum, second person ("you"). Line 0 is the one-line recap. Line 12 is the Conductor on the speaker
(radio filter). Line 14 is whispered.
Reuses engine/metro_sets.py (bench_wall, train_tunnel, led_sign, ceiling_speaker, draw_seated) and Part 2's reflection
(refl_you, palm). New in metro_sets: platform_wall (tiled station, scrambling name sign, yellow edge, dark end),
station_sign/scramble_text, side_doors (the leaves slide open onto the platform), kid_shoe (wet red sneaker),
kid_figure (small dark shape with one red shoe).
"""
import json, math, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'engine'))
import numpy as np
import cairo
from engine import *
from metro_sets import *
from cine import Episode, Cine, end_card, vignette, render_stills, render_video, load_audio, radio_filter, mix_audio, mux
from sfx import Track, SR

OUT = HERE / 'out'
DURS = json.load(open(HERE / 'vo' / 'durs.json'))
TEXT = ["Your reflection pressed its hand to the glass. Yours never moved.",
        "Then, for the first time tonight... the brakes scream.",
        "The train is stopping.",
        "White tiles slide past the window. A platform.",
        "The doors hiss open. Cold air. No sound at all.",
        "You look for the station sign.",
        "It isn't a station. It's your last name.",
        "Spelled right. Every letter.",
        "And in the middle of the platform... a tiny shoe.",
        "A child's red sneaker. Just the left one.",
        "Still wet... like someone just stepped out of it.",
        "You know that shoe. You lost one exactly like it when you were six.",
        '"Doors closing. Ten seconds."',
        "Nine. Eight. Your feet won't move.",
        "Then, from the dark end of the platform... a small voice calls your name."]
RADIO_LINES = (12,)
EP = Episode(TEXT, DURS, gaps={0: 0.15, 1: 0.2, 2: 0.15, 3: 0.25, 4: 0.45, 5: 0.15, 6: 0.3, 7: 0.35, 8: 0.2,
                               9: 0.2, 10: 0.25, 11: 0.3, 12: 0.2, 13: 0.3})
S, DURS, END, DUR = EP.S, EP.durs, EP.end, EP.dur
cine = Cine()
COLD_RIM = ('#DFF6FF', 0.35, -5, -4)
RECAP_CUT = 0.55               # fraction of line 0: cut from its hand on the glass to your hands in your lap
DOOR_OPEN = (0.25, 1.25)       # seconds into line 4: the leaves slide apart
SIX_CUT = 0.42                 # fraction of line 11: cut from your face to the memory
COUNT_CUT = 0.62               # fraction of line 13: cut from the countdown sign to your face
SHOE_X = 540

def flash(ctx, lt, a=0.25, d=0.12, col='#FFFFFF'):
    if 0 <= lt < d:
        setc(ctx, col, a * (1 - lt / d)); ctx.rectangle(0, 0, W, H); ctx.fill()

def darken(ctx, a):
    if a > 0:
        setc(ctx, '#000000', a); ctx.rectangle(0, 0, W, H); ctx.fill()

def sway(t, a=1.0):
    """the car rocking on the rails: (dx, dy, rot)"""
    return (6 * a * math.sin(t * 2.1) + 3 * a * math.sin(t * 5.3), 4 * a * math.sin(t * 3.7), 0.004 * a * math.sin(t * 1.7))

def cam(c, z, cx, cy, t, a=1.0):
    dx, dy, r = sway(t, a)
    camera(c, z, cx, cy, dx, dy, r)

def group(ctx, a, fn):
    if a <= 0.01:
        return
    ctx.push_group(); fn(); ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

YOU_HEAD = dict(LOOKS['you_m'], pants=NOLEG, shoes=NOLEG)

# riders on the bench in the reflection (x on bench_wall, kind) — same as Part 1
REFL_RIDERS = [(-30, 1), (250, 0), (830, 3), (1110, 2), (1380, 0)]
CAR_RIDERS = [(-1.15, 2.6, 1, 0), (1.15, 3.4, -1, 3), (-1.15, 4.0, 1, 2), (1.15, 6.4, -1, 1), (-1.15, 6.9, 1, 0),
              (1.15, 7.9, -1, 2), (-1.15, 8.6, 1, 3), (1.15, 9.5, -1, 0), (-1.15, 10.4, 1, 1), (1.15, 11.2, -1, 3),
              (-1.15, 14.0, 1, 0), (1.15, 14.8, -1, 2), (-1.15, 15.9, 1, 1), (1.15, 16.6, -1, 0)]

# ---------------------------------------------------------------- the reflection
def refl_car(c, t, lift=1.0, eyes=1.0):
    """the side window mirrors the whole car behind you: every seat taken, every head up (end of Part 1)"""
    car = Car(cy=840, f=980, cz=0.0)
    riders = [(X, Z, fc, lift, eyes, kind) for (X, Z, fc, kind) in CAR_RIDERS]
    car_interior(c, t, car, passengers=riders, tunnel=False)
    p = default_pose(); p.update(look=(-0.3, 0.0), brow=1.0, blink=0.0)
    draw_character(c, 690, 1150 + 190 * 1.1, 1.1, YOU_HEAD, p, facing=0)

def refl_bench(c, t, full=1.0, eyes=1.0, you_look=(0.0, -0.1), you_brow=1.0):
    """what the opposite window shows: your side of the car — you, and maybe the riders around you"""
    setc(c, '#A8B4B4'); c.rectangle(0, 0, W, H); c.fill()
    setc(c, '#E8F2EA'); c.rectangle(-100, 300, W + 200, 22); c.fill()
    setc(c, '#1A2228'); c.rectangle(-100, 420, W + 200, 300); c.fill()
    setc(c, '#3D6E9E'); c.rectangle(-100, 720, W + 200, 360); c.fill()
    def riders():
        for i, (x, kind) in enumerate(REFL_RIDERS):
            draw_passenger(c, x, 1075, 1.25, 0, lift=1.0, eyes=eyes, kind=kind,
                           col=PASSENGER_COLS[i % len(PASSENGER_COLS)])
    group(c, full, riders)
    p = default_pose(); p.update(look=you_look, brow=you_brow, blink=0.0)
    draw_seated(c, 540, 1075, 1.35, 'you_m', p, facing=0)

def palm(c, x, y, s, a=1.0, flat=1.0):
    """an open hand, palm toward us, fingers up (pressed flat against the glass when flat = 1)"""
    skin = LOOKS['you']['skin']
    col = skin
    c.save(); c.translate(x, y)
    setc(c, col, a); ellipse(c, 0, 0, 30 * s, 34 * s); c.fill()
    for k, (dx, ln) in enumerate(((-21, 40), (-7, 48), (7, 46), (20, 38))):
        rrect(c, dx * s - 6.5 * s, -30 * s - ln * s * (0.75 + 0.25 * flat), 13 * s, ln * s * (0.75 + 0.25 * flat) + 12 * s, 6.5 * s)
        setc(c, col, a); c.fill()
    c.save(); c.translate(-26 * s, 4 * s); c.rotate(-0.9)
    rrect(c, -6.5 * s, -36 * s, 13 * s, 38 * s, 6.5 * s); setc(c, col, a); c.fill(); c.restore()
    if flat > 0.5:                                                   # where skin meets glass: paler, flattened
        setc(c, '#FFFFFF', 0.18 * a * flat); ellipse(c, 0, 4 * s, 22 * s, 24 * s); c.fill()
    c.restore()

def refl_you(c, t, x=540, y=1240, s=1.9, blink=0.0, look=(0.0, 0.0), brow=0.0, hand=0.0, tilt=0.0):
    """your reflection on its own: still, calm, not blinking. hand 0..1 lifts its right hand flat to the glass."""
    setc(c, '#A8B4B4'); c.rectangle(0, 0, W, H); c.fill()
    setc(c, '#E8F2EA'); c.rectangle(-100, y - 760, W + 200, 22); c.fill()
    setc(c, '#1A2228'); c.rectangle(-100, y - 660, W + 200, 330); c.fill()
    setc(c, '#3D6E9E'); c.rectangle(-100, y - 300, W + 200, 900); c.fill()
    p = default_pose()
    h = ease(hand)
    p.update(look=look, brow=brow, blink=blink, tilt=tilt, mouth=0.0,
             arm_f=lerp(0.2, 2.0, h), elbow_f=lerp(0.5, 0.8, h), arm_b=0.2, elbow_b=0.5)
    draw_character(c, x, y + 190 * s, s, YOU_HEAD, p, facing=0)
    if h > 0.02:
        # hand position from the arm chain (front view, right arm, facing +1)
        tw = 128 * s
        sh = (x + tw * 0.48, y - 200 * s + 30 * s)
        a1 = p['arm_f']; a2 = a1 + p['elbow_f']
        ex, ey = sh[0] + math.sin(a1) * 92 * s, sh[1] + math.cos(a1) * 92 * s
        hx, hy = ex + math.sin(a2) * 86 * s, ey + math.cos(a2) * 86 * s
        palm(c, hx, hy - 8 * s, s * lerp(0.6, 1.0, h), a=1.0, flat=prog(hand, 0.8, 1.0))

def you_face(c, t, x=540, y=2520, s=3.0, **kw):
    p = default_pose(); p.update(kw)
    draw_character(c, x, y, s, YOU_HEAD, p, facing=0)

def window_on_you(ctx, t, z, cy, **kw):
    def refl(c, t):
        refl_you(c, t, **kw)
    def bg(b, t):
        cam(b, z, 540, cy, t, 0.4)
        bench_wall(b, t, reflection=refl, refl_a=0.78, streaks=0.4, poles=False)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.08, vig=0.9)

# ---------------------------------------------------------------- scenes
def sc_recap(ctx, t):
    """its hand flat on the glass... your hands, still in your lap"""
    lt = t - S[0]
    d = DURS[0]
    if lt < RECAP_CUT * d:
        k = ease(prog(lt, 0, RECAP_CUT * d))
        window_on_you(ctx, t, lerp(1.7, 2.0, k), 730, x=440, y=1220, s=1.5, look=(0.0, 0.0), brow=0.0, hand=1.0)
    else:
        u = lt - RECAP_CUT * d
        k = ease(prog(u, 0, d * (1 - RECAP_CUT) + 0.15))
        def bg(b, t):
            cam(b, 2.3, 540, 1150, t, 0.6)
            bench_wall(b, t, poles=False)
        def fg(c, t):
            cam(c, lerp(2.2, 2.35, k), 540, BW_SEAT - 80, t, 0.6)
            p = default_pose(); p.update(arm_f=0.15, elbow_f=-0.9, arm_b=0.15, elbow_b=-0.9, look=(0, 0.2), brow=1.0)
            draw_seated(c, 540, BW_SEAT, 1.6, 'you_m', p, facing=0)
        cine.frame(ctx, t, bg, fg, blur=4, rim=COLD_RIM, dust=0.1, vig=0.85)

def brake_time(lt, d, slow=0.75):
    """position along the tunnel while braking: speed falls from 1 to 1 - slow over d seconds"""
    u = min(lt, d)
    return u - slow * u * u / (2 * d) + max(0, lt - d) * (1 - slow)

def sc_brakes(ctx, t):
    """outside: the lit car, sparks pouring off the wheels as the brakes bite"""
    lt = t - S[1]
    d = DURS[1] + 0.2
    bite = prog(lt, d * 0.45, d * 0.6)
    te = S[1] + brake_time(lt, d, 0.8 * bite + 0.1)
    def bg(b, t):
        sx, sy = shake_offset(t, 14 * bite)
        dx, dy, r = sway(t, 1.4)
        camera(b, lerp(1.2, 1.35, ease(prog(lt, 0, d))), 620, 1080, dx + sx, dy + sy, r)
        train_tunnel(b, te)
        rng = np.random.default_rng(int(t * 30))
        if bite > 0:
            for wx in (120, 540, 960):
                glow(b, wx, 1455, 220, '#FFB347', 0.45 * bite)
                for _ in range(16):
                    ox = wx + rng.uniform(-50, 50)
                    b.set_line_width(rng.uniform(2, 5)); setc(b, '#FFD27A', rng.uniform(0.5, 1.0) * bite)
                    b.move_to(ox, 1450); b.line_to(ox - rng.uniform(80, 260), 1450 - rng.uniform(-60, 90)); b.stroke()
    cine.frame(ctx, t, bg, None, blur=1, dust=0.0, vig=0.9)
    flash(ctx, lt - d * 0.45, 0.35, 0.15, '#FFD9A0')

def sc_stopping(ctx, t):
    """the sign above the door: NOW ARRIVING — and the station name won't settle"""
    lt = t - S[2]
    d = DURS[2] + 0.15
    def bg(b, t):
        sx, sy = shake_offset(t, 5)
        dx, dy, r = sway(t, 0.8)
        camera(b, lerp(1.05, 1.18, ease(prog(lt, 0, d))), 540, 930, dx + sx, dy + sy, r)
        led_sign(b, t, 'NOW ARRIVING:', scramble_text(t, 7, 7.0, seed=3), glitch=0.15, col2=AMBER)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.1, vig=0.85)

def sc_tiles(ctx, t):
    """the black window fills with white tiles sliding past, slower, slower... stop"""
    lt = t - S[3]
    d = DURS[3] + 0.25
    k = prog(lt, 0, d * 0.85)
    xo = 2800 * (1 - ease_out(k)) ** 1.6
    x0, y0, x1, y1 = BW_WIN
    def bg(b, t):
        dx, dy, r = sway(t, 0.6 * (1 - k) + 0.1)
        camera(b, lerp(1.0, 1.12, ease(prog(lt, 0, d))), 540, 760, dx, dy, r)
        bench_wall(b, t, streaks=0.0)
        b.save(); rrect(b, x0, y0, x1 - x0, y1 - y0, 34); b.clip()
        b.translate(x0, y0 + 40); b.scale((x1 - x0) / W * 1.15, (x1 - x0) / W * 1.15); b.translate(-80, -280)
        platform_wall(b, t, x_off=xo, sign_rate=8.0, shoe=None)
        b.restore()
        b.save(); rrect(b, x0, y0, x1 - x0, y1 - y0, 34); b.clip()
        g = cairo.LinearGradient(x0, y0, x1, y1)
        g.add_color_stop_rgba(0, 1, 1, 1, 0.08); g.add_color_stop_rgba(0.45, 1, 1, 1, 0.0); g.add_color_stop_rgba(0.5, 1, 1, 1, 0.06)
        g.add_color_stop_rgba(0.56, 1, 1, 1, 0.0); b.rectangle(x0, y0, x1 - x0, y1 - y0); b.set_source(g); b.fill()
        b.restore()
    cine.frame(ctx, t, bg, None, blur=1, dust=0.15, vig=0.85)

def plat_behind(shoe=True, **kw):
    def f(c, t):
        platform_wall(c, t, shoe=(SHOE_X, 0.62) if shoe else None, **kw)
    return f

def sc_doors(ctx, t):
    """the side doors hiss apart: the empty platform, the sign, something small on the floor"""
    lt = t - S[4]
    d = DURS[4] + 0.45
    k = prog(lt, *DOOR_OPEN)
    def bg(b, t):
        dx, dy, r = sway(t, 0.15)
        camera(b, lerp(1.0, 1.12, ease(prog(lt, 0, d))), 540, 1000, dx, dy, r)
        side_doors(b, t, k, behind=plat_behind())
    cine.frame(ctx, t, bg, None, blur=1, dust=0.35 * ease(k), vig=0.85)

def sc_lookfor(ctx, t):
    """your face in the doorway's cold light, eyes searching the wall"""
    lt = t - S[5]
    d = DURS[5] + 0.15
    k = ease(prog(lt, 0, d))
    def bg(b, t):
        camera(b, 1.5, 540, 820)
        platform_wall(b, t, shoe=None)
    def fg(c, t):
        camera(c, 1.0 + 0.05 * k, 540, 960)
        you_face(c, t, look=(lerp(-0.6, 0.5, ease(prog(lt, 0.2, d * 0.8))), -0.35), brow=0.6, blink=blink_at(t, 4))
    cine.frame(ctx, t, bg, fg, blur=8, rim=('#F4FFF0', 0.4, -5, -4), dust=0.2, vig=0.85)

def sc_name(ctx, t):
    """the name sign: the letters will not hold still"""
    lt = t - S[6]
    d = DURS[6] + 0.3
    k = ease(prog(lt, 0, d))
    def bg(b, t):
        camera(b, lerp(1.25, 1.6, k), 540, 715)
        platform_wall(b, t, shoe=None, sign_rate=lerp(10, 6, k))
    cine.frame(ctx, t, bg, None, blur=1, dust=0.2, vig=0.9)
    flash(ctx, lt - DURS[6] * 0.45, 0.2, 0.12)

def sc_letters(ctx, t):
    """close on the letters, crawling, glowing"""
    lt = t - S[7]
    d = DURS[7] + 0.35
    k = ease(prog(lt, 0, d))
    def bg(b, t):
        camera(b, lerp(2.4, 2.8, k), lerp(430, 650, k), 715, *shake_offset(t, 2))
        platform_wall(b, t, shoe=None, sign_rate=4.0, flicker=0.25)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.1, vig=1.0)
    glow(ctx, 540, 960, 600, '#FFFFFF', 0.06 + 0.04 * math.sin(t * 6))

def sc_shoe_wide(ctx, t):
    """the whole platform... the camera sinks to the floor: a tiny shoe dead centre"""
    lt = t - S[8]
    d = DURS[8] + 0.2
    k = ease(prog(lt, 0.3, d))
    def bg(b, t):
        camera(b, lerp(1.0, 1.7, k), 540, lerp(960, 1400, k))
        platform_wall(b, t, shoe=(SHOE_X, 0.62))
    cine.frame(ctx, t, bg, None, blur=1, dust=0.2, vig=0.85)

def sc_shoe(ctx, t):
    """the sneaker, close: red, small, alone"""
    lt = t - S[9]
    d = DURS[9] + 0.2
    k = ease(prog(lt, 0, d))
    def bg(b, t):
        camera(b, lerp(2.6, 3.0, k), lerp(500, 560, k), 1430)
        platform_wall(b, t, shoe=(SHOE_X, 0.62))
    cine.frame(ctx, t, bg, None, blur=1, dust=0.1, vig=0.9)

def sc_wet(ctx, t):
    """closer: the puddle, the wet shine, a drop sliding off the toe"""
    lt = t - S[10]
    d = DURS[10] + 0.25
    k = ease(prog(lt, 0, d))
    def bg(b, t):
        camera(b, lerp(4.2, 4.8, k), lerp(600, 610, k), 1450)
        platform_wall(b, t, shoe=(SHOE_X, 0.62), shoe_t=lt * 0.7 + 0.2)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.05, vig=1.0)

KID_YOU = dict(LOOKS['you_m'], shoes='#C9302B', pants='#2C3345')

def sc_six(ctx, t):
    """your face goes slack... then the memory: you at six, on a platform, one sock, one red sneaker"""
    lt = t - S[11]
    d = DURS[11]
    if lt < SIX_CUT * d:
        k = ease(prog(lt, 0, SIX_CUT * d))
        def bg(b, t):
            camera(b, 1.5, 540, 820)
            platform_wall(b, t, shoe=None)
        def fg(c, t):
            camera(c, 1.0 + 0.07 * k, 540, 940)
            you_face(c, t, look=(0.0, 0.25), brow=1.0, blink=0.0, mouth=0.25 * k)
        cine.frame(ctx, t, bg, fg, blur=8, rim=('#F4FFF0', 0.4, -5, -4), dust=0.2, vig=0.85)
    else:
        u = lt - SIX_CUT * d
        k = ease(prog(u, 0, d * (1 - SIX_CUT) + 0.3))
        s = 1.45
        fx = 540
        fy = 1500
        def bg(b, t):
            camera(b, lerp(1.25, 1.38, k), 540, 1230)
            platform_wall(b, t, shoe=None, sign=True, sign_rate=2.0)
            p = default_pose(); p.update(look=(0.0, 0.1), arm_f=0.1, elbow_f=0.2, arm_b=0.1, elbow_b=0.2, blink=blink_at(t, 1))
            draw_character(b, fx, fy, s * 0.62, KID_YOU, p, facing=0)
            # memory grade: everything faded to sepia
            b.save(); b.identity_matrix()
            b.set_operator(cairo.OPERATOR_HSL_SATURATION); setc(b, '#808080'); b.paint()
            b.set_operator(cairo.OPERATOR_OVER); setc(b, '#7A5A2E', 0.28); b.paint()
            b.restore()
            # ...except the one red sneaker it still has on; the other foot is just a white sock
            ss = s * 0.62
            tw = 128 * ss
            setc(b, '#E6E1D6'); ellipse(b, fx + tw * 0.22, fy + 6 * ss, 22 * ss, 13 * ss); b.fill()
            setc(b, '#D0332D'); ellipse(b, fx - tw * 0.22, fy + 6 * ss, 24 * ss, 14 * ss); b.fill()
            setc(b, '#F0EEE6'); b.rectangle(fx - tw * 0.22 - 24 * ss, fy + 13 * ss, 48 * ss, 5 * ss); b.fill()
        cine.frame(ctx, t, bg, None, blur=1, dust=0.5, vig=1.1)
        rng = np.random.default_rng(int(t * 24))                    # film grain + scratches
        for _ in range(3):
            x = rng.uniform(0, W); setc(ctx, '#FFF6E0', 0.12); ctx.set_line_width(2); ctx.move_to(x, 0); ctx.line_to(x + rng.uniform(-20, 20), H); ctx.stroke()
        flash(ctx, u, 0.6, 0.18)

def sc_closing(ctx, t):
    """the door lamp blinking red, the platform waiting outside"""
    lt = t - S[12]
    d = DURS[12] + 0.2
    def bg(b, t):
        camera(b, lerp(1.12, 1.25, ease(prog(lt, 0, d))), 540, 1000)
        side_doors(b, t, 1.0, behind=plat_behind(), warn=1.0)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.3, vig=0.85)

def sc_count(ctx, t):
    """the sign counts down: 9... 8... and your face, frozen"""
    lt = t - S[13]
    d = DURS[13]
    if lt < COUNT_CUT * d:
        n = '9' if lt < COUNT_CUT * d * 0.5 else '8'
        def bg(b, t):
            dx, dy, r = sway(t, 0.3)
            camera(b, lerp(1.05, 1.15, ease(prog(lt, 0, d))), 540, 930, dx, dy, r)
            led_sign(b, t, 'DOORS CLOSING', n)
        cine.frame(ctx, t, bg, None, blur=1, dust=0.1, vig=0.85)
        flash(ctx, lt - COUNT_CUT * d * 0.5, 0.2, 0.1, '#FF3326')
    else:
        u = lt - COUNT_CUT * d
        def bg(b, t):
            camera(b, 1.5, 540, 820)
            platform_wall(b, t, shoe=None)
        def fg(c, t):
            camera(c, 1.1, 540, 900, *shake_offset(t, 3))
            you_face(c, t, look=(0.0, 0.0), brow=1.0, blink=0.0, mouth=0.15)
        cine.frame(ctx, t, bg, fg, blur=8, rim=('#FF4A3A', 0.35, -5, -4), dust=0.1, vig=0.9)

def sc_voice(ctx, t):
    """the lamps die one by one toward the far end... and where the light gives out, something small is standing"""
    lt = t - S[14]
    d = DURS[14]
    k = ease(prog(lt, 0, d + 0.2))
    lo = lerp(0.12, 0.55, ease(prog(lt, 0.3, d * 0.6)))
    edge = lerp(W + 500, 160, lo)
    appear = ease(prog(lt, d * 0.55, d * 0.85))
    def bg(b, t):
        camera(b, lerp(1.0, 1.55, k), lerp(540, 600, k), lerp(1050, 1150, k))
        platform_wall(b, t, shoe=(SHOE_X - 270, 0.62), lights_out=lo, flicker=0.15 if lt < d * 0.5 else 0.0)
        b.save()
        b.push_group()
        kid_figure(b, edge - 190, 1500, 0.62, eyes=ease(prog(lt, d * 0.85, d)), sway_t=t)
        b.pop_group_to_source(); b.paint_with_alpha(appear)
        b.restore()
    cine.frame(ctx, t, bg, None, blur=1, dust=0.1, vig=1.0)
    if lt > d + 0.05:
        darken(ctx, 1.0)

def sc_end(ctx, t):
    end_card(ctx, EP, t, 'PART 4?', 'LAST TRAIN')

TIMELINE = [
    (0, S[1], sc_recap, 1600),
    (S[1], S[2], sc_brakes, 1640),
    (S[2], S[3], sc_stopping, 1640),
    (S[3], S[4], sc_tiles, 1600),
    (S[4], S[5], sc_doors, 1600),
    (S[5], S[6], sc_lookfor, 1560),
    (S[6], S[7], sc_name, 1440),
    (S[7], S[8], sc_letters, 1500),
    (S[8], S[9], sc_shoe_wide, 1640),
    (S[9], S[10], sc_shoe, 1640),
    (S[10], S[11], sc_wet, 1640),
    (S[11], S[12], sc_six, 1640),
    (S[12], S[13], sc_closing, 1600),
    (S[13], S[14], sc_count, 1640),
    (S[14], END + 0.0001, sc_voice, 1640),
    (END, DUR + 1, sc_end, None),
]

# ---------------------------------------------------------------- audio
def voice_track():
    voice = np.zeros(int(DUR * SR) + SR * 2)
    for i in range(len(DURS)):
        x = load_audio(HERE / 'vo' / f'l{i:02d}.mp3')
        if i in RADIO_LINES:
            x = radio_filter(x, 300, 3400)
        j = int(S[i] * SR); voice[j:j + len(x)] += x[:len(voice) - j]
    return voice[:int(DUR * SR) + SR]

def build_sfx():
    tr = Track(DUR)
    rng = np.random.default_rng(31)
    def rumble(t0, d, g=0.25, cut=120):
        t = tr.t(d)
        n = tr.lowpass(rng.standard_normal(len(t)), cut) * 9
        tr.add(t0, n * (0.8 + 0.2 * np.sin(2 * np.pi * 0.4 * t)) * np.minimum(1, t / 0.5) * np.minimum(1, (d - t) / 0.5), g)
    def clack(t0, g=0.3):
        for off in (0, 0.11):
            t = tr.t(0.12)
            tr.add(t0 + off, (np.sin(2 * np.pi * 70 * t) + tr.lowpass(rng.standard_normal(len(t)), 6) * 1.5) * np.exp(-t * 35), g)
    def hum(t0, d, g=0.04):
        t = tr.t(d)
        tr.add(t0, (np.sin(2 * np.pi * 120 * t) + 0.4 * np.sin(2 * np.pi * 240 * t)) * np.minimum(1, t / 0.4), g)
    def screech(t0, d, g=0.2):
        t = tr.t(d)
        f = 2600 + 500 * np.sin(2 * np.pi * 3.1 * t) + 300 * np.sin(2 * np.pi * 7.7 * t)
        env = np.minimum(1, t / 0.15) * np.minimum(1, (d - t) / 0.4)
        tr.add(t0, (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.6 + tr.lowpass(rng.standard_normal(len(t)), 3) * 0.5) * env, g)
    def hiss(t0, d, g=0.3):
        t = tr.t(d)
        tr.add(t0, rng.standard_normal(len(t)) * np.exp(-t * 3.5) * np.minimum(1, t / 0.03), g)
    def thunk(t0, g=0.4):
        t = tr.t(0.3)
        tr.add(t0, (np.sin(2 * np.pi * 55 * t) + tr.lowpass(rng.standard_normal(len(t)), 10)) * np.exp(-t * 18), g)
    def chime(t0, g=0.25):
        for off, f in ((0, 659.3), (0.42, 523.3)):
            t = tr.t(1.1)
            tr.add(t0 + off, (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t)) * np.exp(-t * 3.5), g)
    def beep(t0, g=0.12):
        t = tr.t(0.18)
        tr.add(t0, np.sin(2 * np.pi * 1320 * t) * np.minimum(1, (0.18 - t) / 0.03), g)
    def drip(t0, g=0.12):
        t = tr.t(0.12)
        f = 900 + 1400 * t / 0.12
        tr.add(t0, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 40), g)
    def crackle(t0, d, g=0.12):
        t = tr.t(d)
        n = rng.standard_normal(len(t)) * (rng.random(len(t)) < 0.02)
        tr.add(t0, n * 3 + tr.lowpass(rng.standard_normal(len(t)), 900) * 0.3, g)
    def zap(t0, g=0.25):
        t = tr.t(0.09)
        tr.add(t0, np.sign(np.sin(2 * np.pi * 120 * t)) * rng.standard_normal(len(t)) * 0.5 * np.exp(-t * 25), g)
    stop = S[3] + (DURS[3] + 0.25) * 0.85                               # the car comes to rest
    door = S[4] + DOOR_OPEN[0]
    tr.drone(0, END, 0.06)
    rumble(0, stop + 0.3, 0.24)
    hum(0, END, 0.035)
    k = 0.4; gap = 1.15
    while k < stop:                                                     # wheel clacks spread out as it slows
        clack(k, 0.16)
        if k > S[1] + DURS[1] * 0.5:
            gap *= 1.18
        k += gap
    tr.stinger(S[0] + RECAP_CUT * DURS[0], 0.6)
    tr.heartbeat(S[0], S[1] - S[0], bpm=140, gain=0.4)
    screech(S[1] + (DURS[1] + 0.2) * 0.45, S[3] + DURS[3] * 0.8 - S[1] - (DURS[1] + 0.2) * 0.45, 0.22)
    tr.stinger(S[1] + (DURS[1] + 0.2) * 0.45, 0.7)
    thunk(stop, 0.5)
    hiss(door, 1.0, 0.35)
    thunk(door + 1.0, 0.25)
    tr.stinger(S[6] + DURS[6] * 0.45, 0.7)
    for k in np.arange(S[6], S[8], 0.11):                               # letters ticking over
        if rng.random() < 0.5:
            beep(k, 0.03)
    tr.heartbeat(S[8], S[11] - S[8], bpm=96, gain=0.35)
    tr.stinger(S[8] + DURS[8] * 0.7, 0.6)
    for k in np.arange(S[10] + 0.2, S[11], 1.1 / 0.7):
        drip(k, 0.18)
    tr.stinger(S[11] + SIX_CUT * DURS[11], 0.6)
    chime(S[12] - 0.3, 0.25)
    crackle(S[12], DURS[12] + 0.2, 0.06)
    for k in np.arange(S[12] + 0.1, S[14], 0.333):
        beep(k, 0.07)
    tr.heartbeat(S[12], END - S[12], bpm=132, gain=0.5)
    tr.stinger(S[13] + COUNT_CUT * DURS[13], 0.6)
    lo_t = S[14] + 0.3
    for j in range(4):                                                  # lamps dying toward the far end
        zap(lo_t + j * DURS[14] * 0.15, 0.3)
    tr.stinger(S[14] + DURS[14] * 0.55, 0.8)
    tr.stinger(END + 0.1, 1.0)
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
