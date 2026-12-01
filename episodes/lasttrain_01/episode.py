"""Last Train — Part 1: "You Woke Up On The Last Train" (cinematic 2.5D).

Usage (from the repo root, after tools/setup.sh):
  python3 episodes/lasttrain_01/episode.py stills      # QA frames -> out/stills
  python3 episodes/lasttrain_01/episode.py video       # full render + audio mix -> out/final.mp4

Narrator: Callum, second person ("you"). No recap line (Part 1 opens straight on the hook).
Lines 13-14 are the Conductor on the ceiling speaker (radio filter). Line 7 is whispered.
New sets (engine/metro_sets.py): Car/car_interior (aisle POV, next car through the end-door window), bench_wall
(+ translucent window reflection), train_tunnel, led_sign (dot-matrix), ceiling_speaker, metro_phone,
draw_seated, draw_passenger (The Passengers: bowed heads -> lifted, pale eyes).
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
TEXT = ["You fall asleep on the last train home.",
        "When you wake up, every seat is empty.",
        "And the train hasn't stopped in forty minutes.",
        "Your phone says 3:17 AM. No signal.",
        "Outside, there's nothing. Just black tunnel.",
        "The sign above the door says: Next stop, home.",
        "Then it flickers... and a second line appears.",
        "Do not look back.",
        "The lights flicker. And in the window, the seats behind you are full.",
        "Nobody moves. Every head is bowed.",
        "You turn around anyway. Every seat is empty.",
        "So you walk to the next car, and look through the door's window.",
        "It's the car you just left. And you're still in your seat... asleep.",
        '"Passengers, please remain seated."',
        '"One of you is not supposed to be here."',
        "In the window, every passenger slowly lifts their head... and looks at you."]
RADIO_LINES = (13, 14)
EP = Episode(TEXT, DURS, gaps={0: 0.1, 1: 0.15, 2: 0.15, 3: 0.45, 4: 0.15, 5: 0.35, 6: 0.15, 7: 0.7, 8: 0.2,
                               9: 0.35, 10: 0.2, 11: 0.15, 12: 0.45, 13: 0.2, 14: 0.35})
S, DURS, END, DUR = EP.S, EP.durs, EP.end, EP.dur
cine = Cine()
COLD_RIM = ('#DFF6FF', 0.35, -5, -4)
RED_RIM = ('#FF6A5A', 0.35, -5, -4)
WAKE = 0.22                    # fraction of line 1: eyes snap open
EMPTY_CUT = 0.5                # fraction of line 1: cut to the empty aisle
SIGN_CUT = 0.42                # fraction of line 5: cut from the aisle to the sign close-up
FULL_T = 0.42                  # fraction of line 8: the lights blink and the reflection fills up
TURN_CUT = 0.5                 # fraction of line 10: cut from your face to the empty bench
STILL_T = 0.42                 # fraction of line 12: push in on the sleeping you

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

def asleep_pose(t, k=0.0):
    p = default_pose()
    p.update(tilt=0.32 + 0.04 * math.sin(t * 2.1), blink=1.0, mouth=0.12, look=(0, 0.3))
    p.update(arm_f=0.25, elbow_f=0.6, arm_b=0.25, elbow_b=0.6)
    return p

def group(ctx, a, fn):
    if a <= 0.01:
        return
    ctx.push_group(); fn(); ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

# riders on the bench in the reflection (x on bench_wall, kind)
REFL_RIDERS = [(-30, 1), (250, 0), (830, 3), (1110, 2), (1380, 0)]
# riders seen in the car-interior reflection (X, Z, facing, kind)
CAR_RIDERS = [(-1.15, 2.6, 1, 0), (1.15, 3.4, -1, 3), (-1.15, 4.0, 1, 2), (1.15, 6.4, -1, 1), (-1.15, 6.9, 1, 0),
              (1.15, 7.9, -1, 2), (-1.15, 8.6, 1, 3), (1.15, 9.5, -1, 0), (-1.15, 10.4, 1, 1), (1.15, 11.2, -1, 3),
              (-1.15, 14.0, 1, 0), (1.15, 14.8, -1, 2), (-1.15, 15.9, 1, 1), (1.15, 16.6, -1, 0)]

def lift_of(i, k):
    """staggered head lift for rider i as the whole reveal goes 0 -> 1"""
    d = (i * 0.37) % 1.0 * 0.45
    return ease(prog(k, d, d + 0.5))

# ---------------------------------------------------------------- scenes
def sc_asleep(ctx, t):
    """the bench at night: you asleep, head on your shoulder; the last two riders fade away (time passing)"""
    lt = t - S[0]
    d = DURS[0] + 0.1
    k = ease(prog(lt, 0, d))
    def bg(b, t):
        cam(b, 1.06 + 0.06 * k, 540, 900, t)
        bench_wall(b, t)
    def fg(c, t):
        cam(c, 1.06 + 0.06 * k, 540, 900, t)
        fade = 1 - ease(prog(lt, 0.6, d - 0.4))
        def riders():
            pr = default_pose(); pr.update(look=(1, 0.3), blink=blink_at(t, 2), arm_f=0.4, elbow_f=-1.2, arm_b=0.25, elbow_b=0.5)
            draw_seated(c, 170, BW_SEAT, 1.5, 'reyes', pr, facing=0)
            pm = default_pose(); pm.update(look=(-1, 0.4), blink=blink_at(t, 4))
            draw_seated(c, 900, BW_SEAT, 1.45, 'mom', pm, facing=0)
        group(c, fade, riders)
        draw_seated(c, 540, BW_SEAT, 1.6, 'you_m', asleep_pose(t), facing=0)
    cine.frame(ctx, t, bg, fg, blur=3, rim=COLD_RIM, dust=0.2, vig=0.8)
    flash(ctx, lt, 0.8, 0.35, '#000000')

def sc_wake(ctx, t):
    """close on your face: eyes snap open. Then the empty car, end to end."""
    lt = t - S[1]
    d = DURS[1]
    if lt < EMPTY_CUT * d:
        w = ease(prog(lt, WAKE * d - 0.05, WAKE * d + 0.12))
        def bg(b, t):
            cam(b, 1.9, 540, 760, t)
            bench_wall(b, t, poles=False)
        def fg(c, t):
            cam(c, 1.0 + 0.04 * ease(prog(lt, WAKE * d, EMPTY_CUT * d)), 540, 960, t, 1.4 * w)
            p = default_pose()
            jolt = math.sin(prog(lt, WAKE * d, WAKE * d + 0.3) * math.pi) * 10 * w
            p.update(tilt=lerp(0.32, 0.0, w), blink=1 - w, brow=w, look=(lerp(0, -0.8 + 1.6 * prog(lt, WAKE * d + 0.4, EMPTY_CUT * d), w), -0.05),
                     mouth=0.15 * w, bob=-jolt)
            lk = dict(LOOKS['you_m'], pants=NOLEG, shoes=NOLEG)
            draw_character(c, 540, 2520, 3.0, lk, p, facing=0)
        cine.frame(ctx, t, bg, fg, blur=6, rim=COLD_RIM, dust=0.15, vig=0.8)
        flash(ctx, lt - WAKE * d, 0.25, 0.1)
    else:
        u = lt - EMPTY_CUT * d
        k = ease(prog(u, 0, d * (1 - EMPTY_CUT) + 0.2))
        def bg(b, t):
            dx, dy, r = sway(t, 0.8)
            camera(b, 1.0, 540, 960, dx, dy, r)
            car_interior(b, t, Car(cz=lerp(0.0, 0.8, k)))
        cine.frame(ctx, t, bg, None, blur=1, dust=0.25, vig=0.85)

def sc_tunnel(ctx, t):
    """outside: the one lit car racing through the black tunnel, a single figure inside"""
    lt = t - S[2]
    k = ease(prog(lt, 0, DURS[2] + 0.15))
    def inside(c, t, x0, y0, w, h, i):
        vgrad(c, x0, y0, w, h, '#D7E0D2', '#B8C2B4')
        setc(c, SEAT); c.rectangle(x0, y0 + h - 60, w, 60); c.fill()
        setc(c, '#E9F2E4'); c.rectangle(x0, y0, w, 18); c.fill()
        setc(c, CHROME); c.rectangle(x0 + w - 30, y0, 8, h); c.fill()
        if i == 1:
            p = asleep_pose(t)
            p.update(blink=1.0)
            lk = dict(LOOKS['you_m'], pants=NOLEG, shoes=NOLEG)
            draw_character(c, x0 + w * 0.5, y0 + h + 200, 0.62, lk, p, facing=0)
    def bg(b, t):
        dx, dy, r = sway(t, 1.6)
        camera(b, lerp(1.45, 1.6, k), 600, 1040, dx, dy, r)
        train_tunnel(b, t, inside=inside)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.0, vig=0.9)

def sc_phone(ctx, t):
    lt = t - S[3]
    d = DURS[3]
    def bg(b, t):
        dx, dy, r = sway(t, 0.6)
        camera(b, 1.0 + 0.03 * ease(prog(lt, 0, d)), 540, 960, dx, dy, r)
        metro_phone(b, t, '3:17', 'Wednesday, December 2', wake=ease(prog(lt, 0.0, 0.3)),
                    hl=ease(prog(lt, d * 0.62, d * 0.62 + 0.2)))
    cine.frame(ctx, t, bg, None, blur=1, dust=0.0, vig=0.6)

def you_reflection(c, t, x=540, y=1240, s=1.9, a=0.55, look=(0.2, 0.0)):
    def f():
        p = default_pose(); p.update(look=look, brow=0.6, blink=blink_at(t, 3))
        lk = dict(LOOKS['you_m'], pants=NOLEG, shoes=NOLEG)
        draw_character(c, x, y + 190 * s, s, lk, p, facing=0)
    group(c, a, f)

def sc_window(ctx, t):
    """into the black window: tunnel lamps streak past; your own tired face floats in the glass"""
    lt = t - S[4]
    k = ease(prog(lt, 0, DURS[4] + 0.15))
    def refl(c, t):
        you_reflection(c, t, 470, 1200, 1.55, 0.75)
    def bg(b, t):
        cam(b, lerp(1.9, 2.1, k), 540, 720, t)
        bench_wall(b, t, reflection=refl, refl_a=0.45, poles=False, streaks=1.4)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.1, vig=0.85)

def sc_sign(ctx, t):
    """down the empty car toward the end door... then the sign above it: NEXT STOP: HOME"""
    lt = t - S[5]
    d = DURS[5]
    if lt < SIGN_CUT * d:
        k = ease(prog(lt, 0, SIGN_CUT * d))
        car = Car(cz=lerp(3.0, 5.5, k))
        def bg(b, t):
            sx, sy = car.P(0, 0.78, ZE)
            dx, dy, r = sway(t, 0.7)
            camera(b, lerp(1.0, 1.35, k), lerp(540, sx, k), lerp(960, sy + 80, k), dx, dy, r)
            car_interior(b, t, car, sign=('NEXT STOP: HOME', ''))
        cine.frame(ctx, t, bg, None, blur=1, dust=0.25, vig=0.85)
    else:
        u = lt - SIGN_CUT * d
        def bg(b, t):
            cam(b, 1.0 + 0.05 * ease(prog(u, 0, d)), 540, 960, t, 0.6)
            led_sign(b, t, 'NEXT STOP: HOME', '')
        cine.frame(ctx, t, bg, None, blur=1, dust=0.15, vig=0.75)

def sc_glitch(ctx, t):
    lt = t - S[6]
    d = DURS[6] + 0.15
    fl = light_level(t, 0.55 if lt < d * 0.55 else 0.25)
    gl = 0.35 * math.sin(prog(lt, 0, d * 0.6) * math.pi)
    def bg(b, t):
        cam(b, 1.05, 540, 960, t, 0.6)
        led_sign(b, t, 'NEXT STOP: HOME', 'DO NOT LOOK BACK', glitch=gl, flick=fl,
                 reveal2=ease(prog(lt, d * 0.6, d * 0.95)) if lt > d * 0.6 else 0.0)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.1, vig=0.8)

def sc_warn(ctx, t):
    lt = t - S[7]
    d = DURS[7] + 0.7
    k = ease(prog(lt, 0, d))
    def bg(b, t):
        cam(b, lerp(1.1, 1.22, k), 540, 930, t, 0.8)
        led_sign(b, t, 'NEXT STOP: HOME', 'DO NOT LOOK BACK')
    cine.frame(ctx, t, bg, None, blur=1, dust=0.1, vig=0.9)
    glow(ctx, 540, 960, 700, '#FF2A1F', 0.1 + 0.05 * math.sin(t * 9))
    flash(ctx, lt, 0.5, 0.15, '#FF2A1F')

def refl_bench(c, t, full=1.0, lift=0.0, eyes=0.0, you_look=(0.0, -0.1), you_brow=0.6):
    """what the opposite window shows: your side of the car. You, alone... or the seats around you full."""
    setc(c, '#A8B4B4'); c.rectangle(0, 0, W, H); c.fill()                          # your side's lit wall
    setc(c, '#E8F2EA'); c.rectangle(-100, 300, W + 200, 22); c.fill()               # its light strip
    setc(c, '#1A2228'); c.rectangle(-100, 420, W + 200, 300); c.fill()              # your window, behind you
    setc(c, '#3D6E9E'); c.rectangle(-100, 720, W + 200, 360); c.fill()              # your bench's backrest
    def riders():
        for i, (x, kind) in enumerate(REFL_RIDERS):
            draw_passenger(c, x, 1075, 1.25, 0, lift=lift_of(i, lift), eyes=eyes, kind=kind,
                           col=PASSENGER_COLS[i % len(PASSENGER_COLS)])
    group(c, full, riders)
    p = default_pose(); p.update(look=you_look, brow=you_brow, blink=blink_at(t, 1) if you_brow < 0.9 else 0.0)
    draw_seated(c, 540, 1075, 1.35, 'you_m', p, facing=0)

def sc_reflect(ctx, t):
    """the opposite bench is empty. The lights blink... and in its window, the seats around you are full."""
    lt = t - S[8]
    d = DURS[8]
    ft = FULL_T * d
    blink = ft - 0.25 <= lt < ft + 0.1
    full = 1.0 if lt >= ft else 0.0
    k = ease(prog(lt, 0, d + 0.2))
    def refl(c, t):
        refl_bench(c, t, full=full, you_brow=0.4 + 0.6 * full)
    def bg(b, t):
        cam(b, lerp(1.05, 1.25, k), 540, lerp(820, 760, k), t)
        bench_wall(b, t, reflection=refl, refl_a=0.8, streaks=0.35)
        if blink:
            shade(b, 0.8)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.2, vig=0.8)
    if lt >= ft:
        flash(ctx, lt - ft, 0.2, 0.1)

def sc_bowed(ctx, t):
    """closer on the glass: nobody moves; every head hangs on its chest. You stare back, frozen."""
    lt = t - S[9]
    k = ease(prog(lt, 0, DURS[9] + 0.35))
    def refl(c, t):
        refl_bench(c, t, full=1.0, you_brow=1.0, you_look=(0.0, 0.0))
    def bg(b, t):
        cam(b, lerp(1.45, 1.7, k), 540, lerp(760, 790, k), t, 0.5)
        bench_wall(b, t, reflection=refl, refl_a=0.82, streaks=0.3)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.1, vig=0.9)

def sc_turn(ctx, t):
    """you twist round to look at the seats beside you... nothing. The bench is empty."""
    lt = t - S[10]
    d = DURS[10]
    if lt < TURN_CUT * d:
        k = ease(prog(lt, 0.15, TURN_CUT * d - 0.1))
        def bg(b, t):
            cam(b, 1.9, 760, 760, t)
            bench_wall(b, t, poles=False)
        def fg(c, t):
            cam(c, 1.0 + 0.05 * k, 540, 960, t)
            p = default_pose(); p.update(look=(lerp(0.0, -1.0, k), 0.05), brow=1.0, blink=0.0, tilt=-0.05 * k)
            lk = dict(LOOKS['you_m'], pants=NOLEG, shoes=NOLEG)
            draw_character(c, 540 + 40 * k, 2520, 3.0, lk, p, facing=0 if k < 0.5 else -1)
        cine.frame(ctx, t, bg, fg, blur=6, rim=COLD_RIM, dust=0.1, vig=0.8)
    else:
        u = lt - TURN_CUT * d
        def bg(b, t):
            cam(b, 1.0 + 0.04 * ease(prog(u, 0, d)), 540, 900, t)
            bench_wall(b, t)
        def fg(c, t):
            cam(c, 1.0 + 0.04 * ease(prog(u, 0, d)), 540, 900, t)
            p = default_pose(); p.update(look=(-0.9, 0.1), brow=1.0, blink=blink_at(t, 2))
            draw_seated(c, 540, BW_SEAT, 1.6, 'you_m', p, facing=0)
        cine.frame(ctx, t, bg, fg, blur=3, rim=COLD_RIM, dust=0.2, vig=0.8)

def next_car_you(c, t, car, z):
    sx, sy = car.P(-XS + 0.27, YS + 0.02, z + 6.0)
    s = car.scale(z + 6.0)
    p = asleep_pose(t)
    draw_seated(c, sx, sy, s, 'you_m', p, facing=1)

def sc_walk(ctx, t):
    """you walk down the empty aisle to the end door"""
    lt = t - S[11]
    d = DURS[11] + 0.15
    k = ease(prog(lt, 0, d))
    cz = lerp(6.0, 14.6, k)
    car = Car(cz=cz, camy=0.35 + 0.03 * math.sin(lt * 9))
    def bg(b, t):
        dx, dy, r = sway(t, 0.8)
        camera(b, 1.0, 540, 960, dx + 10 * math.sin(lt * 4.5), dy, r)
        car_interior(b, t, car, sign=('NEXT STOP: HOME', 'DO NOT LOOK BACK'), next_fn=next_car_you)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.25, vig=0.85)

def sc_door(ctx, t):
    """through the door's window: the car you just left... and you, asleep in your seat"""
    lt = t - S[12]
    d = DURS[12] + 0.45
    st = STILL_T * DURS[12]
    car = Car(cz=15.4, camy=0.35)
    sx, sy = car.P(-XS + 0.27, YS + 0.3, ZE + 0.9 + 6.0)
    wx, wy = car.P(0, 0.16, ZE)
    k1 = ease(prog(lt, 0, st))
    k2 = ease(prog(lt, st, d))
    z = lerp(1.0, 1.9, k1) * lerp(1.0, 1.7, k2)
    cx, cy = lerp(540, wx, k1), lerp(960, wy, k1)
    cx, cy = lerp(cx, lerp(wx, sx, 0.6), k2), lerp(cy, lerp(wy, sy, 0.6), k2)
    def bg(b, t):
        dx, dy, r = sway(t, 0.5)
        camera(b, z, cx, cy, dx, dy, r)
        car_interior(b, t, car, sign=('NEXT STOP: HOME', 'DO NOT LOOK BACK'), next_fn=next_car_you)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.15, vig=0.9)

def sc_speaker(ctx, t):
    lt = t - S[13]
    def bg(b, t):
        cam(b, 1.0 + 0.05 * ease(prog(lt, 0, DURS[13] + 0.2)), 540, 960, t, 0.5)
        ceiling_speaker(b, t, talk=1.0 if lt < DURS[13] else 0.0, flicker=0.2)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.15, vig=0.85)

def refl_car(c, t, lift=0.0, eyes=0.0):
    """the side window by the door mirrors the whole car behind you: every seat taken"""
    car = Car(cy=840, f=980, cz=0.0)
    riders = [(X, Z, fc, lift_of(i, lift), eyes, kind) for i, (X, Z, fc, kind) in enumerate(CAR_RIDERS)]
    car_interior(c, t, car, passengers=riders, tunnel=False)
    you_reflection(c, t, 690, 1150, 1.1, 1.0, look=(-0.3, 0.0))

def sc_reflect2(ctx, t):
    lt = t - S[14]
    k = ease(prog(lt, 0, DURS[14] + 0.35))
    def refl(c, t):
        refl_car(c, t, lift=0.0)
    def bg(b, t):
        cam(b, lerp(1.45, 1.6, k), 540, 720, t, 0.6)
        bench_wall(b, t, reflection=refl, refl_a=0.85, streaks=0.25, flicker=0.15)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.15, vig=0.85)

def sc_lift(ctx, t):
    """one by one, every passenger lifts their head... and looks at you"""
    lt = t - S[15]
    d = DURS[15]
    k = prog(lt, 0.3, d - 0.6)
    ey = ease(prog(lt, d * 0.75, d - 0.1))
    z = lerp(1.6, 2.0, ease(prog(lt, 0, d)))
    def refl(c, t):
        refl_car(c, t, lift=k, eyes=ey)
    def bg(b, t):
        cam(b, z, 540, 740, t, 0.6)
        bench_wall(b, t, reflection=refl, refl_a=0.85 + 0.12 * ey, streaks=0.2)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.1, vig=0.9)
    if lt > d + 0.05:
        darken(ctx, 1.0)

def sc_end(ctx, t):
    end_card(ctx, EP, t, 'PART 2?', 'LAST TRAIN')

TIMELINE = [
    (0, S[1], sc_asleep, 1440),
    (S[1], S[2], sc_wake, 1500),
    (S[2], S[3], sc_tunnel, 1640),
    (S[3], S[4], sc_phone, 1720),
    (S[4], S[5], sc_window, 1500),
    (S[5], S[6], sc_sign, 1500),
    (S[6], S[7], sc_glitch, 1500),
    (S[7], S[8], sc_warn, 1600),
    (S[8], S[9], sc_reflect, 1600),
    (S[9], S[10], sc_bowed, 1600),
    (S[10], S[11], sc_turn, 1500),
    (S[11], S[12], sc_walk, 1500),
    (S[12], S[13], sc_door, 1500),
    (S[13], S[14], sc_speaker, 1600),
    (S[14], S[15], sc_reflect2, 1600),
    (S[15], END + 0.0001, sc_lift, 1600),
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
    rng = np.random.default_rng(23)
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
    def zap(t0, g=0.25):
        t = tr.t(0.09)
        tr.add(t0, np.sign(np.sin(2 * np.pi * 120 * t)) * rng.standard_normal(len(t)) * 0.5 * np.exp(-t * 25), g)
    def chime(t0, g=0.25):
        for off, f in ((0, 659.3), (0.42, 523.3)):
            t = tr.t(1.1)
            tr.add(t0 + off, (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t)) * np.exp(-t * 3.5), g)
    def tap(t0, g=0.2):
        t = tr.t(0.04)
        tr.add(t0, rng.standard_normal(len(t)) * np.exp(-t * 200), g)
    def whoosh(t0, d, g=0.4):
        t = tr.t(d)
        tr.add(t0, tr.lowpass(rng.standard_normal(len(t)), 25) * 3 * np.sin(np.pi * t / d) ** 2, g)
    def screech(t0, d, g=0.06):
        t = tr.t(d)
        f = 2900 + 300 * np.sin(2 * np.pi * 0.7 * t)
        tr.add(t0, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) ** 2, g)
    tr.drone(0, END, 0.06)
    rumble(0, END + 0.5, 0.22)
    hum(0, END, 0.035)
    for k in np.arange(0.4, END, 1.15):
        clack(k, 0.16)
    rumble(S[2], DURS[2] + 0.15, 0.35, cut=40)                         # outside: the roar
    for k in np.arange(S[2], S[3], 0.27):
        whoosh(k, 0.27, 0.25)
    screech(S[2] + 0.4, 2.0, 0.05)
    tr.stinger(S[1] + DURS[1] * WAKE, 0.45)
    tap(S[3] + 0.05, 0.3)
    tr.heartbeat(S[3], S[5] - S[3], bpm=84, gain=0.25)
    for k in np.arange(S[6], S[6] + DURS[6] * 0.6, 0.23):               # the sign flickers
        zap(k + rng.uniform(0, 0.1), 0.18)
    tr.stinger(S[7] + 0.05, 0.75)
    ft = S[8] + FULL_T * DURS[8]
    zap(ft - 0.25, 0.3); zap(ft + 0.05, 0.3)
    tr.stinger(ft + 0.05, 0.85)
    tr.heartbeat(ft, S[11] - ft, bpm=112, gain=0.4)
    tr.stinger(S[10] + TURN_CUT * DURS[10], 0.35)
    tr.steps(S[11] + 0.1, DURS[11] - 0.2, every=0.42, gain=0.3)
    tr.stinger(S[12] + STILL_T * DURS[12], 0.8)
    chime(S[13] - 0.95, 0.22)
    tr.heartbeat(S[14], END - S[14], bpm=140, gain=0.5)
    tr.stinger(S[15] + DURS[15] * 0.75, 0.7)
    tr.stinger(S[15] + DURS[15] + 0.1, 1.0)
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
