"""Last Train — Part 2: "Rule Number One" (cinematic 2.5D).

Usage (from the repo root, after tools/setup.sh):
  python3 episodes/lasttrain_02/episode.py stills      # QA frames -> out/stills
  python3 episodes/lasttrain_02/episode.py video       # full render + audio mix -> out/final.mp4

Narrator: Callum, second person ("you"). Line 0 is the one-line recap (channel rule from Part 2 on).
Lines 5-6 are the Conductor on the ceiling speaker (radio filter). Line 13 is whispered.
Reuses engine/metro_sets.py (car_interior, bench_wall + reflection, train_tunnel, led_sign, ceiling_speaker,
metro_phone, draw_seated, draw_passenger). New here: the reflection that stops copying you (refl_you: stare,
no blink, hand pressed flat on the glass) and your real hands in your lap.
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
TEXT = ["You woke up alone on a train that never stops.",
        "And in the window, every passenger looked up at you.",
        "You don't turn around. You walk back to your seat and sit down.",
        "The lights steady. Now the glass shows only you.",
        "Then the speaker crackles.",
        '"Good evening, passenger. Rule number one."',
        '"Do not make eye contact with your reflection."',
        "You drop your eyes to the floor. Fast.",
        "The train rocks. One minute passes. Then two.",
        "But in the corner of your eye... your reflection's head is still up.",
        "You look. Just for a second.",
        "Same hoodie. Same face. But it isn't blinking.",
        "You blink. It doesn't.",
        "Then, slowly, it lifts its hand to the glass...",
        "and both of your hands are still in your lap."]
RADIO_LINES = (5, 6)
EP = Episode(TEXT, DURS, gaps={0: 0.1, 1: 0.25, 2: 0.15, 3: 0.55, 4: 0.15, 5: 0.15, 6: 0.5, 7: 0.2, 8: 0.3,
                               9: 0.2, 10: 0.15, 11: 0.3, 12: 0.35, 13: 0.1})
S, DURS, END, DUR = EP.S, EP.durs, EP.end, EP.dur
cine = Cine()
COLD_RIM = ('#DFF6FF', 0.35, -5, -4)
FACE_CUT = 0.42                # fraction of line 2: cut from your face to the walk back
STEADY_T = 0.35                # fraction of line 3: the flicker stops, the riders are gone
PHONE_FLIP = 0.55              # fraction of line 8: 3:18 -> 3:19
LOOK_T = 0.45                  # fraction of line 10: your eyes snap up to the glass
BLINK_CUT = 0.5                # fraction of line 12: cut from you blinking to it not blinking
LAP_CUT = 0.5                  # fraction of line 14: cut from your hands back to the glass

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

# ---------------------------------------------------------------- scenes
def sc_recap(ctx, t):
    """outside: the one lit car racing through the black tunnel — the train that never stops"""
    lt = t - S[0]
    k = ease(prog(lt, 0, DURS[0] + 0.1))
    def inside(c, t, x0, y0, w, h, i):
        vgrad(c, x0, y0, w, h, '#D7E0D2', '#B8C2B4')
        setc(c, SEAT); c.rectangle(x0, y0 + h - 60, w, 60); c.fill()
        setc(c, '#E9F2E4'); c.rectangle(x0, y0, w, 18); c.fill()
        setc(c, CHROME); c.rectangle(x0 + w - 30, y0, 8, h); c.fill()
        if i == 2:
            p = default_pose(); p.update(look=(-0.6, 0.0), brow=1.0, blink=blink_at(t, 2))
            draw_character(c, x0 + w * 0.5, y0 + h + 200, 0.62, YOU_HEAD, p, facing=0)
    def bg(b, t):
        dx, dy, r = sway(t, 1.6)
        camera(b, lerp(1.25, 1.55, k), lerp(560, 760, k), 1040, dx, dy, r)
        train_tunnel(b, t, inside=inside)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.0, vig=0.9)
    flash(ctx, lt, 0.9, 0.3, '#000000')

def sc_lifted(ctx, t):
    """the window: every seat behind you taken, every head up, every pale eye on you"""
    lt = t - S[1]
    k = ease(prog(lt, 0, DURS[1] + 0.25))
    def refl(c, t):
        refl_car(c, t, lift=1.0, eyes=1.0)
    def bg(b, t):
        cam(b, lerp(1.55, 1.85, k), 540, 740, t, 0.6)
        bench_wall(b, t, reflection=refl, refl_a=0.97, streaks=0.2)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.1, vig=0.9)

def sc_back(ctx, t):
    """you don't turn: eyes forward, jaw tight. Then the walk back down the aisle to your seat."""
    lt = t - S[2]
    d = DURS[2]
    if lt < FACE_CUT * d:
        k = ease(prog(lt, 0, FACE_CUT * d))
        def bg(b, t):
            cam(b, 1.9, 540, 760, t)
            bench_wall(b, t, poles=False, flicker=0.1)
        def fg(c, t):
            cam(c, 1.0 + 0.05 * k, 540, 960, t)
            you_face(c, t, look=(0.0, 0.0), brow=1.0, blink=0.0, mouth=0.0, tilt=0.0)
        cine.frame(ctx, t, bg, fg, blur=6, rim=COLD_RIM, dust=0.1, vig=0.85)
    else:
        u = lt - FACE_CUT * d
        k = ease(prog(u, 0, d * (1 - FACE_CUT) + 0.15))
        car = Car(cz=lerp(9.0, 13.5, k), camy=0.35 + 0.03 * math.sin(u * 9))
        def bg(b, t):
            dx, dy, r = sway(t, 0.8)
            camera(b, 1.0, 540, 960, dx + 10 * math.sin(u * 4.5), dy, r)
            car_interior(b, t, car, sign=('NEXT STOP: HOME', 'DO NOT LOOK BACK'))
        cine.frame(ctx, t, bg, None, blur=1, dust=0.25, vig=0.85)

def sc_steady(ctx, t):
    """the opposite window flickers with the riders... the lights steady, and the glass shows only you"""
    lt = t - S[3]
    d = DURS[3]
    st = STEADY_T * d
    on = lt >= st
    k = ease(prog(lt, 0, d + 0.5))
    def refl(c, t):
        refl_bench(c, t, full=0.0 if on else (1.0 if light_level(t, 0.6) > 0.5 else 0.0), eyes=1.0,
                   you_brow=1.0, you_look=(0.0, -0.05))
    def bg(b, t):
        cam(b, lerp(1.05, 1.25, k), 540, lerp(820, 770, k), t)
        bench_wall(b, t, reflection=refl, refl_a=0.8, streaks=0.35, flicker=0.0 if on else 0.6)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.2, vig=0.8)
    if on:
        flash(ctx, lt - st, 0.18, 0.12)

def sc_crackle(ctx, t):
    lt = t - S[4]
    def bg(b, t):
        cam(b, 1.0 + 0.04 * ease(prog(lt, 0, DURS[4] + 0.6)), 540, 960, t, 0.5)
        ceiling_speaker(b, t, talk=0.35 * (1 if (t * 7) % 1 < 0.4 else 0), flicker=0.25)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.15, vig=0.85)

def sc_speaker(ctx, t):
    lt = t - S[5]
    def bg(b, t):
        cam(b, lerp(1.05, 1.3, ease(prog(lt, 0, DURS[5] + 0.2))), 540, 960, t, 0.5)
        ceiling_speaker(b, t, talk=1.0 if lt < DURS[5] else 0.0)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.15, vig=0.85)

def sc_rule(ctx, t):
    """the sign above the door rewrites itself: RULE 1 / NO EYE CONTACT"""
    lt = t - S[6]
    d = DURS[6] + 0.5
    gl = 0.4 * (1 - prog(lt, 0, 0.5))
    def bg(b, t):
        cam(b, lerp(1.05, 1.2, ease(prog(lt, 0, d))), 540, 930, t, 0.6)
        led_sign(b, t, 'RULE 1:', 'NO EYE CONTACT', glitch=gl, reveal2=ease(prog(lt, 0.4, d * 0.6)))
    cine.frame(ctx, t, bg, None, blur=1, dust=0.1, vig=0.85)
    glow(ctx, 540, 960, 700, '#FF2A1F', 0.08 + 0.04 * math.sin(t * 9))

def sc_drop(ctx, t):
    """close on your face: eyes snap down to the floor"""
    lt = t - S[7]
    d = DURS[7]
    k = ease(prog(lt, d * 0.15, d * 0.15 + 0.25))
    def bg(b, t):
        cam(b, 1.9, 540, 760, t)
        bench_wall(b, t, poles=False)
    def fg(c, t):
        cam(c, lerp(1.0, 1.06, ease(prog(lt, 0, d))), 540, 960 + 30 * k, t)
        you_face(c, t, look=(0.0, lerp(0.0, 1.0, k)), brow=1.0, blink=0.25 * k, tilt=0.0, bob=-10 * k * 0)
    cine.frame(ctx, t, bg, fg, blur=6, rim=COLD_RIM, dust=0.1, vig=0.85)

def sc_wait(ctx, t):
    """the phone in your lap: 3:18... 3:19. No Service."""
    lt = t - S[8]
    d = DURS[8]
    tm = '3:18' if lt < PHONE_FLIP * d else '3:19'
    def bg(b, t):
        dx, dy, r = sway(t, 1.0)
        camera(b, 1.0 + 0.04 * ease(prog(lt, 0, d)), 540, 960, dx, dy, r)
        metro_phone(b, t, tm, 'Wednesday, December 2')
    cine.frame(ctx, t, bg, None, blur=1, dust=0.0, vig=0.6)
    flash(ctx, lt - PHONE_FLIP * d, 0.15, 0.1)

def sc_corner(ctx, t):
    """head down in the foreground... and up in the glass, your reflection is sitting straight, looking at you"""
    lt = t - S[9]
    d = DURS[9]
    k = ease(prog(lt, 0, d + 0.2))
    side = ease(prog(lt, d * 0.35, d * 0.6))
    def refl(c, t):
        refl_bench(c, t, full=0.0, you_brow=0.0, you_look=(0.0, 0.0))
    def bg(b, t):
        cam(b, lerp(1.05, 1.18, k), 540, 760, t, 0.6)
        bench_wall(b, t, reflection=refl, refl_a=0.85, streaks=0.3)
    def fg(c, t):
        cam(c, 1.0, 540, 960, t, 0.4)
        you_face(c, t, x=800, y=2860, s=2.7, look=(lerp(0.0, -1.0, side), lerp(1.0, 0.35, side)), brow=1.0,
                 blink=0.0, tilt=0.28)
    cine.frame(ctx, t, bg, fg, blur=2, rim=COLD_RIM, dust=0.1, vig=0.85)

def sc_look(ctx, t):
    """you look up. Just for a second."""
    lt = t - S[10]
    d = DURS[10]
    k = ease(prog(lt, LOOK_T * d - 0.1, LOOK_T * d + 0.12))
    def bg(b, t):
        cam(b, 1.9, 540, 760, t)
        bench_wall(b, t, poles=False)
    def fg(c, t):
        cam(c, lerp(1.0, 1.12, ease(prog(lt, 0, d + 0.15))), 540, 900, t, 0.4)
        you_face(c, t, look=(0.0, lerp(1.0, -0.15, k)), brow=1.0, blink=0.0, tilt=lerp(0.18, 0.0, k))
    cine.frame(ctx, t, bg, fg, blur=6, rim=COLD_RIM, dust=0.1, vig=0.85)
    flash(ctx, lt - LOOK_T * d, 0.2, 0.1)

def window_on_you(ctx, t, z, cy, **kw):
    def refl(c, t):
        refl_you(c, t, **kw)
    def bg(b, t):
        cam(b, z, 540, cy, t, 0.4)
        bench_wall(b, t, reflection=refl, refl_a=0.78, streaks=0.4, poles=False)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.08, vig=0.9)

def sc_same(ctx, t):
    """the reflection, close: same hoodie, same face — calm, staring, not blinking"""
    lt = t - S[11]
    k = ease(prog(lt, 0, DURS[11] + 0.3))
    window_on_you(ctx, t, lerp(1.25, 2.1, k), lerp(760, 650, k), x=540, y=1200, s=1.55, look=(0.0, 0.0), brow=0.0)

def sc_blink(ctx, t):
    """you blink... it doesn't"""
    lt = t - S[12]
    d = DURS[12]
    if lt < BLINK_CUT * d:
        bl = math.sin(prog(lt, 0.2, 0.55) * math.pi)
        def bg(b, t):
            cam(b, 1.9, 540, 760, t)
            bench_wall(b, t, poles=False)
        def fg(c, t):
            cam(c, 1.15, 540, 820, t, 0.3)
            you_face(c, t, look=(0.0, -0.1), brow=1.0, blink=bl)
        cine.frame(ctx, t, bg, fg, blur=6, rim=COLD_RIM, dust=0.1, vig=0.85)
    else:
        u = lt - BLINK_CUT * d
        window_on_you(ctx, t, lerp(2.5, 2.8, ease(prog(u, 0, d))), 600, x=540, y=1200, s=1.55, look=(0.0, 0.0), brow=0.0)

def sc_hand(ctx, t):
    """slowly, the reflection lifts its hand... and lays it flat on the glass"""
    lt = t - S[13]
    d = DURS[13]
    h = prog(lt, 0.3, d - 0.3)
    k = ease(prog(lt, 0, d + 0.1))
    window_on_you(ctx, t, lerp(1.3, 1.75, k), lerp(760, 720, k), x=440, y=1220, s=1.5, look=(0.0, 0.0), brow=0.0,
                  hand=h)

def sc_lap(ctx, t):
    """your hands: both of them, still in your lap. Back to the glass: its hand flat against it."""
    lt = t - S[14]
    d = DURS[14]
    if lt < LAP_CUT * d:
        k = ease(prog(lt, 0, LAP_CUT * d))
        def bg(b, t):
            cam(b, 2.3, 540, 1150, t, 0.6)
            bench_wall(b, t, poles=False)
        def fg(c, t):
            cam(c, lerp(2.2, 2.4, k), 540, BW_SEAT - 80, t, 0.6)
            p = default_pose(); p.update(arm_f=0.15, elbow_f=-0.9, arm_b=0.15, elbow_b=-0.9, look=(0, 0.2), brow=1.0)
            draw_seated(c, 540, BW_SEAT, 1.6, 'you_m', p, facing=0)
        cine.frame(ctx, t, bg, fg, blur=4, rim=COLD_RIM, dust=0.1, vig=0.85)
    else:
        u = lt - LAP_CUT * d
        k = ease(prog(u, 0, d * (1 - LAP_CUT) + 0.1))
        window_on_you(ctx, t, lerp(1.85, 2.1, k), lerp(740, 720, k), x=440, y=1220, s=1.5, look=(0.0, 0.0),
                      brow=0.0, hand=1.0)
        if lt > d + 0.05:
            darken(ctx, 1.0)

def sc_end(ctx, t):
    end_card(ctx, EP, t, 'PART 3?', 'LAST TRAIN')

TIMELINE = [
    (0, S[1], sc_recap, 1640),
    (S[1], S[2], sc_lifted, 1600),
    (S[2], S[3], sc_back, 1500),
    (S[3], S[4], sc_steady, 1600),
    (S[4], S[5], sc_crackle, 1600),
    (S[5], S[6], sc_speaker, 1600),
    (S[6], S[7], sc_rule, 1640),
    (S[7], S[8], sc_drop, 1500),
    (S[8], S[9], sc_wait, 1720),
    (S[9], S[10], sc_corner, 1160),
    (S[10], S[11], sc_look, 1500),
    (S[11], S[12], sc_same, 1600),
    (S[12], S[13], sc_blink, 1600),
    (S[13], S[14], sc_hand, 1600),
    (S[14], END + 0.0001, sc_lap, 1600),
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
    rng = np.random.default_rng(29)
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
    def crackle(t0, d, g=0.12):
        t = tr.t(d)
        n = rng.standard_normal(len(t)) * (rng.random(len(t)) < 0.02)
        tr.add(t0, n * 3 + tr.lowpass(rng.standard_normal(len(t)), 900) * 0.3, g)
    def whoosh(t0, d, g=0.4):
        t = tr.t(d)
        tr.add(t0, tr.lowpass(rng.standard_normal(len(t)), 25) * 3 * np.sin(np.pi * t / d) ** 2, g)
    def tick(t0, g=0.15):
        t = tr.t(0.03)
        tr.add(t0, np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 300), g)
    def squeak(t0, g=0.06):
        t = tr.t(0.5)
        f = 1800 + 600 * t
        tr.add(t0, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.5) ** 2, g)
    tr.drone(0, END, 0.06)
    rumble(0, END + 0.5, 0.22)
    hum(0, END, 0.035)
    for k in np.arange(0.4, END, 1.15):
        clack(k, 0.16)
    rumble(S[0], DURS[0] + 0.1, 0.35, cut=40)                          # outside: the roar
    for k in np.arange(S[0], S[1], 0.27):
        whoosh(k, 0.27, 0.22)
    tr.stinger(S[1] + 0.05, 0.7)
    tr.heartbeat(S[1], S[3] - S[1], bpm=120, gain=0.4)
    tr.steps(S[2] + FACE_CUT * DURS[2] + 0.1, DURS[2] * (1 - FACE_CUT) - 0.1, every=0.42, gain=0.3)
    st = S[3] + STEADY_T * DURS[3]
    for k in np.arange(S[3], st, 0.19):                                 # lights stutter, then hold
        zap(k + rng.uniform(0, 0.06), 0.2)
    chime(S[4] - 0.5, 0.2)
    crackle(S[4] + 0.2, DURS[4], 0.14)
    crackle(S[5], DURS[5] + DURS[6] + 0.3, 0.05)
    tr.stinger(S[6] + 0.1, 0.55)
    tr.stinger(S[7] + DURS[7] * 0.15, 0.35)
    for k in np.arange(S[8] + 0.3, S[9], 1.0):
        tick(k, 0.12)
    tr.heartbeat(S[8], S[10] - S[8], bpm=84, gain=0.3)
    squeak(S[8] + 1.2, 0.05)
    tr.stinger(S[9] + DURS[9] * 0.5, 0.6)
    tr.stinger(S[10] + LOOK_T * DURS[10], 0.8)
    tr.heartbeat(S[10], S[13] - S[10], bpm=118, gain=0.45)
    tr.stinger(S[12] + BLINK_CUT * DURS[12], 0.7)
    tr.heartbeat(S[13], END - S[13], bpm=150, gain=0.5)
    tr.stinger(S[14] + LAP_CUT * DURS[14], 0.9)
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
