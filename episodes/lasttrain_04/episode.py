"""Last Train — Part 4: "The Man In Uniform" (cinematic 2.5D).

Usage (from the repo root, after tools/setup.sh):
  python3 episodes/lasttrain_04/episode.py stills      # QA frames -> out/stills
  python3 episodes/lasttrain_04/episode.py video       # full render + audio mix -> out/final.mp4

Narrator: Callum, second person ("you"). Line 0 is the one-line clarity recap. Lines 7-9 and 13 are the guard
(13 whispered). Line 11 is the Conductor on the speaker (radio filter).
Reuses engine/metro_sets.py (bench_wall, refl_you-style reflection, train_tunnel, car_interior, side_doors,
platform_wall, kid_figure, ceiling_speaker). New in metro_sets: LOOKS['guard'], guard_cap, guard_eyes, guard_bust,
draw_guard_floor (sitting on the floor hugging his knees), end_door (sliding door to the next car), wrist_grab.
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
TEXT = ["You woke up on a train that never stops, and your reflection moves on its own.",
        "A small voice on the platform calls your name. Then the doors slam shut.",
        "The train pulls away. The little figure melts into the dark.",
        "Then you hear it. Someone crying... in the next car.",
        "You slide the door open.",
        "A real person. A night security guard, curled up on the floor.",
        "He looks up at you. His eyes are red.",
        '"I\'ve been on this train for a very long time."',
        '"The conductor lies. Not always. Just sometimes."',
        '"There\'s only one way off. The driver\'s cab, at the very front."',
        "Then the speaker crackles.",
        '"Rule number two. Do not trust the man in uniform."',
        "The guard grabs your wrist.",
        '"He\'s lying. Come with me."',
        "Who do you trust?"]
RADIO_LINES = (11,)
EP = Episode(TEXT, DURS, gaps={0: 0.2, 1: 0.15, 3: 0.15, 4: 0.1, 6: 0.15, 9: 0.15, 10: 0.1, 11: 0.2, 12: 0.1, 13: 0.15})
S, DURS, END, DUR = EP.S, EP.durs, EP.end, EP.dur
cine = Cine()
COLD_RIM = ('#DFF6FF', 0.35, -5, -4)
RECAP_CUT = 0.45               # fraction of line 0: from the train in the tunnel to the reflection
SLAM = (0.62, 0.78)            # fraction of line 1: the doors slide shut
SPEAKER_CUT = 0.5              # fraction of line 8: from the speaker to the guard glancing up at it
RULE_CUT = 0.58                # fraction of line 11: from the speaker to the guard's face
GRAB = (0.05, 0.45)            # fraction of line 12: the hand arriving
GUARD_Z = 5.4                  # where he sits in the next car

def flash(ctx, lt, a=0.25, d=0.12, col='#FFFFFF'):
    if 0 <= lt < d:
        setc(ctx, col, a * (1 - lt / d)); ctx.rectangle(0, 0, W, H); ctx.fill()

def darken(ctx, a):
    if a > 0:
        setc(ctx, '#000000', a); ctx.rectangle(0, 0, W, H); ctx.fill()

def sway(t, a=1.0):
    return (6 * a * math.sin(t * 2.1) + 3 * a * math.sin(t * 5.3), 4 * a * math.sin(t * 3.7), 0.004 * a * math.sin(t * 1.7))

def cam(c, z, cx, cy, t, a=1.0):
    dx, dy, r = sway(t, a)
    camera(c, z, cx, cy, dx, dy, r)

YOU_HEAD = dict(LOOKS['you_m'], pants=NOLEG, shoes=NOLEG)

# ---------------------------------------------------------------- shared pieces
def refl_you(c, t, x=540, y=1240, s=1.9, hand=1.0):
    """your reflection: calm, not blinking, its hand flat on the glass (Parts 2-3)"""
    setc(c, '#A8B4B4'); c.rectangle(0, 0, W, H); c.fill()
    setc(c, '#E8F2EA'); c.rectangle(-100, y - 760, W + 200, 22); c.fill()
    setc(c, '#1A2228'); c.rectangle(-100, y - 660, W + 200, 330); c.fill()
    setc(c, '#3D6E9E'); c.rectangle(-100, y - 300, W + 200, 900); c.fill()
    p = default_pose()
    h = ease(hand)
    p.update(look=(0, 0), brow=0.0, blink=0.0, mouth=0.0, arm_f=lerp(0.2, 2.0, h), elbow_f=lerp(0.5, 0.8, h), arm_b=0.2, elbow_b=0.5)
    draw_character(c, x, y + 190 * s, s, YOU_HEAD, p, facing=0)
    tw = 128 * s
    sh = (x + tw * 0.48, y - 200 * s + 30 * s)
    a1 = p['arm_f']; a2 = a1 + p['elbow_f']
    ex, ey = sh[0] + math.sin(a1) * 92 * s, sh[1] + math.cos(a1) * 92 * s
    hx, hy = ex + math.sin(a2) * 86 * s, ey + math.cos(a2) * 86 * s
    skin = LOOKS['you']['skin']
    c.save(); c.translate(hx, hy - 8 * s)
    setc(c, skin); ellipse(c, 0, 0, 30 * s, 34 * s); c.fill()
    for dx, ln in ((-21, 40), (-7, 48), (7, 46), (20, 38)):
        rrect(c, dx * s - 6.5 * s, -30 * s - ln * s, 13 * s, ln * s + 12 * s, 6.5 * s); setc(c, skin); c.fill()
    c.save(); c.translate(-26 * s, 4 * s); c.rotate(-0.9); rrect(c, -6.5 * s, -36 * s, 13 * s, 38 * s, 6.5 * s); setc(c, skin); c.fill(); c.restore()
    setc(c, '#FFFFFF', 0.18); ellipse(c, 0, 4 * s, 22 * s, 24 * s); c.fill()
    c.restore()

def next_car(guard_kw=None, cz=0.0, flicker=0.0, cy=900):
    """the next car seen from its door, the guard on the floor in the aisle"""
    def f(c, t):
        car = Car(cy=cy, cz=cz)
        car_interior(c, t, car, flicker=flicker)
        sx, sy = car.P(0.0, YF, GUARD_Z)
        kw = dict(lift=0.0, t=t, sob=1.0)
        kw.update(guard_kw or {})
        draw_guard_floor(c, sx, sy, car.scale(GUARD_Z) * 1.05, **kw)
        shade(c, 0.12)
    return f

def guard_in_far_car(ctx, t, car, zoff):
    """tiny, through the end-door window: someone curled up on the floor of the next car"""
    sx, sy = car.P(0.1, YF, zoff + 3.0)
    draw_guard_floor(ctx, sx, sy, car.scale(zoff + 3.0) * 1.05, lift=0.0, t=t, sob=1.0)

def car_bg(cz=0.0, flicker=0.0, z=1.0, cx=540, cy=960):
    def f(b, t):
        camera(b, z, cx, cy)
        car_interior(b, t, Car(cz=cz), flicker=flicker)
    return f

# ---------------------------------------------------------------- scenes
def sc_recap(ctx, t):
    """the lit train racing through black... then your reflection, hand flat on the glass, while yours stay in your lap"""
    lt = t - S[0]
    d = DURS[0]
    if lt < RECAP_CUT * d:
        def bg(b, t):
            dx, dy, r = sway(t, 1.2)
            camera(b, lerp(1.25, 1.4, ease(prog(lt, 0, RECAP_CUT * d))), 560, 1080, dx, dy, r)
            train_tunnel(b, t, speed=1.3)
        cine.frame(ctx, t, bg, None, blur=1, dust=0.0, vig=0.9)
    else:
        u = lt - RECAP_CUT * d
        k = ease(prog(u, 0, d * (1 - RECAP_CUT) + 0.2))
        def refl(c, t):
            refl_you(c, t, x=440, y=1220, s=1.5)
        def bg(b, t):
            cam(b, lerp(1.7, 1.95, k), 540, 730, t, 0.4)
            bench_wall(b, t, reflection=refl, refl_a=0.78, streaks=0.4, poles=False)
        cine.frame(ctx, t, bg, None, blur=1, dust=0.08, vig=0.9)
        flash(ctx, u, 0.4, 0.15)

def plat(kid_eyes=1.0, kid_x=600, shift=0.0, x_off=0.0, kid_a=1.0, dark=0.0):
    def f(c, t):
        c.save(); c.translate(0, -shift)
        platform_wall(c, t, x_off=x_off, lights_out=0.5, shoe=None, dark=dark)
        if kid_a > 0.01:
            c.push_group(); kid_figure(c, kid_x - x_off, 1500, 0.62, eyes=kid_eyes, sway_t=t); c.pop_group_to_source(); c.paint_with_alpha(kid_a * (1 - dark))
        c.restore()
    return f

def sc_slam(ctx, t):
    """the doors are still open on the platform; at the dark end the little shape stands... the doors slam shut"""
    lt = t - S[1]
    d = DURS[1] + 0.15
    k = 1 - ease(prog(lt, SLAM[0] * d, SLAM[1] * d))
    hit = SLAM[1] * d
    def bg(b, t):
        sx, sy = shake_offset(t, 16 * max(0, 1 - abs(lt - hit) * 4)) if lt > hit - 0.05 else (0, 0)
        camera(b, lerp(1.05, 1.2, ease(prog(lt, 0, d))), 540, 1050, sx, sy)
        side_doors(b, t, k, behind=plat(), warn=1.0)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.25, vig=0.9)
    flash(ctx, lt - hit, 0.35, 0.12)

def sc_pullaway(ctx, t):
    """through the door window: the platform slides away, the small shape slides with it, and black tunnel takes over"""
    lt = t - S[2]
    d = DURS[2] + 0.12
    u = prog(lt, 0.3, d)
    xo = 1600 * u * u
    dk = ease(prog(lt, d * 0.62, d * 0.95))
    def bg(b, t):
        dx, dy, r = sway(t, 0.3 + 0.6 * u)
        camera(b, lerp(1.75, 1.9, ease(prog(lt, 0, d))), 410, 760, dx, dy, r)
        side_doors(b, t, 0.0, behind=plat(kid_x=430, shift=520, x_off=xo, kid_a=1 - ease(prog(lt, d * 0.35, d * 0.7)), dark=dk))
    cine.frame(ctx, t, bg, None, blur=1, dust=0.1, vig=0.95)

def sc_crying(ctx, t):
    """down the empty car toward the end door; through its window, someone curled up on the floor of the next car"""
    lt = t - S[3]
    d = DURS[3] + 0.15
    k = ease(prog(lt, 0, d))
    def bg(b, t):
        dx, dy, r = sway(t, 0.5)
        camera(b, 1.0, 540, 960, dx, dy, r)
        car_interior(b, t, Car(cz=lerp(0.0, 13.8, ease_out(prog(lt, 0, d)))), next_fn=guard_in_far_car, sign=('NEXT STOP: HOME',))
    cine.frame(ctx, t, bg, None, blur=1, dust=0.15, vig=0.9)

def sc_door(ctx, t):
    """the end door slides open"""
    lt = t - S[4]
    d = DURS[4] + 0.1
    k = prog(lt, 0.25, d * 0.95)
    def bg(b, t):
        dx, dy, r = sway(t, 0.3)
        camera(b, lerp(1.0, 1.08, ease(prog(lt, 0, d))), 540, 1060, dx, dy, r)
        end_door(b, t, k, behind=next_car(cz=-1.0, cy=1000))
    cine.frame(ctx, t, bg, None, blur=1, dust=0.15, vig=0.9)

def sc_guard_floor(ctx, t):
    """a real person: a night guard in uniform, curled up in the aisle, shoulders shaking"""
    lt = t - S[5]
    d = DURS[5] + 0.12
    k = ease(prog(lt, 0, d))
    def bg(b, t):
        dx, dy, r = sway(t, 0.25)
        camera(b, 1.0, 540, 960, dx, dy, r)
        next_car(cz=lerp(0.0, 2.6, k))(b, t)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.2, vig=0.9)

def sc_looks_up(ctx, t):
    """he lifts his eyes to you: red, wet"""
    lt = t - S[6]
    d = DURS[6] + 0.15
    k = ease(prog(lt, 0, d))
    ly = lerp(0.7, 0.0, ease(prog(lt, 0.2, 0.9)))
    def fg(c, t):
        camera(c, lerp(1.0, 1.12, k), 540, 1240)
        guard_bust(c, 540, 2520, 3.0, look=(0.0, ly), blink=blink_at(t, 9, 3.1) if lt > 1.2 else 0.0, brow=1.0, t=t)
    cine.frame(ctx, t, car_bg(cz=1.0, z=1.3), fg, blur=8, rim=COLD_RIM, dust=0.12, vig=0.9)

def sc_long_time(ctx, t):
    """still on the floor, head up, talking through the tears"""
    lt = t - S[7]
    d = DURS[7] + 0.12
    k = ease(prog(lt, 0, d))
    def fg(c, t):
        camera(c, lerp(1.0, 1.06, k), 540, 1200)
        draw_guard_floor(c, 540, 1760, 2.15, lift=1.0, t=t, sob=0.35, look=(0.0, 0.1), mouth=talk_at(t, lt < DURS[7] - 0.3) * 0.6,
                         blink=blink_at(t, 2, 2.7), brow=1.0)
    cine.frame(ctx, t, car_bg(cz=0.0, z=1.15, cy=900), fg, blur=6, rim=COLD_RIM, dust=0.15, vig=0.9)

def sc_lies(ctx, t):
    """the speaker in the ceiling, silent... and his eyes going up to it"""
    lt = t - S[8]
    d = DURS[8] + 0.12
    if lt < SPEAKER_CUT * d:
        k = ease(prog(lt, 0, SPEAKER_CUT * d))
        def bg(b, t):
            camera(b, lerp(1.0, 1.25, k), 540, 960)
            ceiling_speaker(b, t, talk=0.0)
        cine.frame(ctx, t, bg, None, blur=1, dust=0.1, vig=1.0)
        glow(ctx, 540, 960, 500, '#FF4A3A', 0.05 + 0.03 * math.sin(t * 3))
    else:
        u = lt - SPEAKER_CUT * d
        def fg(c, t):
            camera(c, 1.05 + 0.03 * u, 540, 1240)
            guard_bust(c, 540, 2520, 3.0, look=(0.35, -0.75), brow=1.0, mouth=talk_at(t, lt < DURS[8] - 0.3) * 0.35, t=t, tears=0.6)
        cine.frame(ctx, t, car_bg(cz=1.0, z=1.3), fg, blur=8, rim=COLD_RIM, dust=0.12, vig=0.9)

def sc_front(ctx, t):
    """the only way off: car after car, to the cab at the very front"""
    lt = t - S[9]
    d = DURS[9] + 0.15
    k = ease(prog(lt, 0, d))
    def bg(b, t):
        dx, dy, r = sway(t, 0.6)
        camera(b, 1.0, 540, 960, dx, dy, r)
        car_interior(b, t, Car(cz=lerp(0.0, 11.0, k)), end_door_glow=0.25 + 0.15 * math.sin(t * 4), sign=('FRONT CAR', ''))
    cine.frame(ctx, t, bg, None, blur=1, dust=0.15, vig=0.9)

def sc_crackle(ctx, t):
    lt = t - S[10]
    d = DURS[10] + 0.1
    def bg(b, t):
        camera(b, lerp(1.0, 1.15, ease(prog(lt, 0, d))), 540, 960, *shake_offset(t, 2))
        ceiling_speaker(b, t, talk=0.4 * prog(lt, 0.3, d), flicker=0.45)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.1, vig=1.0)

def sc_rule(ctx, t):
    """'Rule number two...' — then his face, as the words land"""
    lt = t - S[11]
    d = DURS[11] + 0.2
    if lt < RULE_CUT * d:
        def bg(b, t):
            camera(b, lerp(1.15, 1.45, ease(prog(lt, 0, RULE_CUT * d))), 540, 960)
            ceiling_speaker(b, t, talk=1.0)
        cine.frame(ctx, t, bg, None, blur=1, dust=0.1, vig=1.0)
    else:
        u = lt - RULE_CUT * d
        sh = 0.06 * math.sin(u * 7) * prog(u, 0.3, 1.0)
        def fg(c, t):
            camera(c, 1.12 + 0.05 * u, 540, 1230)
            guard_bust(c, 540, 2520, 3.0, look=(sh * 6, 0.0), brow=0.3, blink=0.0, t=t, tears=0.5)
        cine.frame(ctx, t, car_bg(cz=1.0, z=1.3), fg, blur=8, rim=('#FF6A5A', 0.3, -5, -4), dust=0.1, vig=0.95)
        flash(ctx, u, 0.3, 0.12, '#FF4A3A')

def sc_grab(ctx, t):
    lt = t - S[12]
    d = DURS[12] + 0.1
    k = prog(lt, GRAB[0] * d, GRAB[1] * d)
    sq = prog(lt, GRAB[1] * d, d)
    def bg(b, t):
        camera(b, 1.6, 540, 1100)
        car_interior(b, t, Car(cz=2.0))
    def fg(c, t):
        sx, sy = shake_offset(t, 6 * max(0, 1 - abs(lt - GRAB[1] * d) * 5)) if lt > GRAB[1] * d - 0.05 else (0, 0)
        camera(c, 1.0, 540, 960, sx, sy)
        wrist_grab(c, t, k, sq)
    cine.frame(ctx, t, bg, fg, blur=8, rim=COLD_RIM, dust=0.1, vig=0.9)
    flash(ctx, lt - GRAB[1] * d, 0.3, 0.1)

def sc_come(ctx, t):
    """close, whispering, eyes flicking to the speaker and back"""
    lt = t - S[13]
    d = DURS[13] + 0.15
    k = ease(prog(lt, 0, d))
    lx = 0.4 if 0.35 < lt < 0.85 else 0.0
    ly = -0.6 if 0.35 < lt < 0.85 else 0.0
    def fg(c, t):
        camera(c, lerp(1.25, 1.4, k), 540, 1240)
        guard_bust(c, 540, 2520, 3.0, look=(lx, ly), brow=1.0, mouth=talk_at(t, lt < DURS[13] - 0.3) * 0.25, t=t, tears=0.4)
    cine.frame(ctx, t, car_bg(cz=1.0, z=1.3), fg, blur=8, rim=COLD_RIM, dust=0.1, vig=1.0)

def sc_trust(ctx, t):
    """split: the speaker above, the guard below. Who do you trust?"""
    lt = t - S[14]
    d = DURS[14]
    k = ease(prog(lt, 0, d + 0.2))
    def bg(b, t):
        b.save(); b.rectangle(0, 0, W, H / 2); b.clip()
        b.save(); b.translate(0, -480); camera(b, lerp(1.3, 1.4, k), 540, 960)
        ceiling_speaker(b, t, talk=0.15)
        b.restore()
        glow(b, 540, 480, 380, '#FF4A3A', 0.12)
        b.restore()
        b.save(); b.rectangle(0, H / 2, W, H / 2); b.clip()
        setc(b, '#0B0E12'); b.rectangle(0, H / 2, W, H / 2); b.fill()
        b.save(); b.translate(0, 480); camera(b, lerp(1.25, 1.35, k), 540, 1180)
        guard_bust(b, 540, 2520, 3.0, look=(0, 0), brow=1.0, t=t, tears=0.5)
        b.restore()
        b.restore()
        setc(b, '#000000'); b.rectangle(0, H / 2 - 6, W, 12); b.fill()
    cine.frame(ctx, t, bg, None, blur=1, dust=0.05, vig=0.9)
    if lt > d + 0.05:
        darken(ctx, 1.0)

def sc_end(ctx, t):
    end_card(ctx, EP, t, 'PART 5?', 'LAST TRAIN')

TIMELINE = [
    (0, S[1], sc_recap, 1600),
    (S[1], S[2], sc_slam, 1640),
    (S[2], S[3], sc_pullaway, 1640),
    (S[3], S[4], sc_crying, 1600),
    (S[4], S[5], sc_door, 1640),
    (S[5], S[6], sc_guard_floor, 1640),
    (S[6], S[7], sc_looks_up, 1650),
    (S[7], S[8], sc_long_time, 1440),
    (S[8], S[9], sc_lies, 1650),
    (S[9], S[10], sc_front, 1600),
    (S[10], S[11], sc_crackle, 1600),
    (S[11], S[12], sc_rule, 1650),
    (S[12], S[13], sc_grab, 1700),
    (S[13], S[14], sc_come, 1650),
    (S[14], END + 0.0001, sc_trust, 960),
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
    rng = np.random.default_rng(41)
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
    def thunk(t0, g=0.4):
        t = tr.t(0.3)
        tr.add(t0, (np.sin(2 * np.pi * 55 * t) + tr.lowpass(rng.standard_normal(len(t)), 10)) * np.exp(-t * 18), g)
    def hiss(t0, d, g=0.3):
        t = tr.t(d)
        tr.add(t0, rng.standard_normal(len(t)) * np.exp(-t * 3.5) * np.minimum(1, t / 0.03), g)
    def slide(t0, d, g=0.2):
        t = tr.t(d)
        tr.add(t0, tr.lowpass(rng.standard_normal(len(t)), 30) * 3 * np.sin(np.pi * t / d), g)
    def chime(t0, g=0.25):
        for off, f in ((0, 659.3), (0.42, 523.3)):
            t = tr.t(1.1)
            tr.add(t0 + off, (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t)) * np.exp(-t * 3.5), g)
    def crackle(t0, d, g=0.12):
        t = tr.t(d)
        n = rng.standard_normal(len(t)) * (rng.random(len(t)) < 0.02)
        tr.add(t0, n * 3 + tr.lowpass(rng.standard_normal(len(t)), 900) * 0.3, g)
    def sob(t0, d, g=0.06):
        """muffled crying through the door: soft breathy pulses"""
        t = tr.t(d)
        env = np.clip(np.sin(2 * np.pi * 1.6 * t), 0, 1) ** 3 * (0.6 + 0.4 * np.sin(2 * np.pi * 0.37 * t))
        tr.add(t0, tr.lowpass(rng.standard_normal(len(t)), 60) * 3 * env * np.minimum(1, t / 0.3), g)
    tr.drone(0, END, 0.06)
    hum(0, END, 0.035)
    dep = S[2] + 0.3
    rumble(0, END, 0.2)
    k = 0.5
    while k < S[1] + DURS[1] * 0.4:                                    # moving fast in the recap
        clack(k, 0.15); k += 0.9
    k = dep; gap = 1.6
    while k < END:                                                      # pulling away: clacks speed up, then steady
        clack(k, 0.15); gap = max(0.9, gap * 0.85); k += gap
    tr.stinger(S[0] + RECAP_CUT * DURS[0], 0.6)
    chime(S[1] + 0.2, 0.2)
    slam = S[1] + SLAM[1] * (DURS[1] + 0.15)
    hiss(S[1] + SLAM[0] * (DURS[1] + 0.15), 0.6, 0.3)
    thunk(slam, 0.6)
    tr.stinger(slam, 0.7)
    tr.heartbeat(S[1], S[3] - S[1], bpm=120, gain=0.35)
    sob(S[3] + 0.5, S[4] - S[3] - 0.5, 0.05)
    slide(S[4] + 0.25, DURS[4] * 0.7, 0.25)
    thunk(S[4] + DURS[4], 0.2)
    sob(S[4] + 0.6, S[7] - S[4] - 0.6, 0.09)
    tr.stinger(S[5] + 0.2, 0.5)
    tr.heartbeat(S[8], S[10] - S[8], bpm=90, gain=0.3)
    crackle(S[10] + 0.2, DURS[10] + 0.2, 0.08)
    crackle(S[11], DURS[11] + 0.2, 0.05)
    chime(S[10] + 0.3, 0.18)
    tr.stinger(S[11] + RULE_CUT * (DURS[11] + 0.2), 0.8)
    tr.heartbeat(S[11], END - S[11], bpm=138, gain=0.5)
    grab = S[12] + GRAB[1] * (DURS[12] + 0.1)
    thunk(grab, 0.4)
    tr.stinger(grab, 0.6)
    tr.stinger(S[14], 0.8)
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
