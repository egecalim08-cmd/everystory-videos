"""Would You Open The Door? — Part 7: "I Live Here" (POV, cinematic 2.5D). Sets up the finale (Part 8).

Recap (clarity rule): something that copies people got out of your school, and it looks exactly like you. But you
made it home: Mom hugs you so tight it hurts, dinner, your own bed, everything is normal. Monday the school opens
again; your teacher smiles: "You were here all weekend, helping clean up." You weren't, you were home. Jayden texts:
"u texted me at 3am from the school??" That night, three knocks on your bedroom door and your own voice whispers:
"Let me in. It's me. I live here." It can't open a door; someone has to let it in. Would you open the door?
End card: PART 8?

Usage (from the repo root, after tools/setup.sh):
  python3 episodes/door_07/episode.py stills      # QA frames -> out/stills
  python3 episodes/door_07/episode.py video       # full render + audio mix -> out/final.mp4

All lines are the narrator (Callum). Line 5 is the teacher (room tone); line 8 is a text read out; line 11 is the
copy whispering through the bedroom door (muffled).
New sets (engine/door_sets.py, Part 7 additions): house_front, mom_hug, dinner_table, teacher_class, bedroom,
bedroom_door_close; school_front(cruisers=False).
"""
import json, math, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'engine'))
import numpy as np
import cairo
from engine import *
from lock_sets import phone_lock, phone_thread
from door_sets import *
from cine import Episode, Cine, end_card, render_stills, render_video, load_audio, mix_audio, mux
from sfx import Track, SR

OUT = HERE / 'out'
DURS = json.load(open(HERE / 'vo' / 'durs.json'))
TEXT = ["Something that copies people got out of your school. And it looks exactly like you.",
        "But you made it home.",
        "Mom hugs you so tight it hurts. Dinner. Your own bed. Everything is normal.",
        "Monday, school opens again.",
        "Your teacher smiles at you.",
        '"You were here all weekend, helping clean up."',
        "You weren't. You were home all weekend.",
        "Then Jayden texts you.",
        '"u texted me at 3am from the school??"',
        "That night, three knocks on your bedroom door.",
        "And then... your own voice.",
        '"Let me in. It\'s me. I live here."',
        "It can't open a door. Someone has to let it in.",
        "Would you open the door?"]
DOOR_VOICE = (11,)
EP = Episode(TEXT, DURS, gaps={0: 0.25, 1: 0.15, 2: 0.3, 3: 0.15, 4: 0.1, 5: 0.35, 6: 0.3, 7: 0.1, 8: 1.3,
                               9: 0.35, 10: 0.25, 11: 0.5, 12: 0.3})
EP.end += 1.6; EP.dur += 1.6          # hold on your hand at the knob before the end card
S, DURS, END, DUR = EP.S, EP.durs, EP.end, EP.dur
cine = Cine()

R1 = S[0] + 2.7                        # recap: the copy at the window -> "it looks exactly like you"
HUG = S[2]                             # "Mom hugs you..."
DINNER = S[2] + 2.75                   # "Dinner."
BED = S[2] + 3.9                       # "Your own bed. Everything is normal."
STARE = S[5] + DURS[5] - 0.2           # the teacher's smile holds
SAT = S[6] + 1.0                       # "You were home all weekend": SAT / SUN tags
SUN = S[6] + 1.9
BUZZ_T = S[7] + 0.35
KNOCKS = [S[9] + 1.55, S[9] + 2.0, S[9] + 2.45]
FEET_T = S[10] + 0.4                   # the shadows step into the light under the door
HAND = (S[12] + 1.6, S[13] + 0.6)      # your hand rises toward the knob

def amt(t, times, d=0.3):
    a = 0.0
    for k in times:
        if 0 <= t - k < d:
            a = max(a, 1 - (t - k) / d)
    return a

# ---------------------------------------------------------------- helpers
def vignette_dark(ctx, a=0.75):
    g = cairo.RadialGradient(W / 2, H * 0.45, H * 0.2, W / 2, H * 0.45, H * 0.75)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, a)
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()

def red_pulse(ctx, t, base=0.3, rate=1.2):
    pulse = 0.5 + 0.5 * math.sin(t * 2 * math.pi * rate)
    g = cairo.RadialGradient(W / 2, H / 2, H * 0.25, W / 2, H / 2, H * 0.7)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0.3, 0, 0, base + 0.25 * pulse)
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()

def flash(ctx, lt, a=0.25, d=0.12, col='#FFFFFF'):
    if 0 <= lt < d:
        setc(ctx, col, a * (1 - lt / d)); ctx.rectangle(0, 0, W, H); ctx.fill()

def warm(ctx, a=0.08):
    setc(ctx, '#FFB866', a); ctx.rectangle(0, 0, W, H); ctx.fill()

# ---------------------------------------------------------------- scenes
def sc_recap(ctx, t):
    lt = t - S[0]
    if t < R1:                                         # the school: the copy left behind the nurse's window
        u = ease(prog(lt, 0, R1 - S[0]))
        ctx.save(); camera(ctx, lerp(1.0, 1.25, u), 540, lerp(980, 900, u))
        nurse_window_out(ctx, t, glare=0.25 * (1 - u), smile=1.0, palm=1.0, push=u)
        ctx.restore()
        red_pulse(ctx, t, 0.08, 1.2)
        vignette_dark(ctx, 0.55)
        flash(ctx, lt, 0.3, 0.12)
        return
    lc = t - R1                                        # "...it looks exactly like you": push into its face
    ctx.save(); camera(ctx, 1.9 + 0.35 * ease(prog(lc, 0, S[1] - R1)), 540, 780)
    nurse_window_out(ctx, t, glare=0.0, smile=1.0, palm=1.0, push=1.0)
    ctx.restore()
    red_pulse(ctx, t, 0.14, 1.4)
    vignette_dark(ctx, 0.7)
    flash(ctx, lc, 0.3, 0.1)

def sc_home(ctx, t):
    lt = t - S[1]
    w = lt
    ctx.save(); camera(ctx, 1.0 + 0.25 * ease(prog(lt, 0, S[2] - S[1])), 700 + 4 * math.sin(w * 7), 1150 + 8 * abs(math.sin(w * 3.5)))
    house_front(ctx, t, door=1.0, mom=1.0, walk=w)
    ctx.restore()
    warm(ctx, 0.05)
    vignette_dark(ctx, 0.5)
    flash(ctx, lt, 0.35, 0.2, '#FFE6C0')

def sc_hug(ctx, t):
    lt = t - HUG
    ctx.save(); camera(ctx, 1.0 + 0.06 * ease(prog(lt, 0, DINNER - HUG)), 540, 960, *shake_offset(t, 2 * amt(t, [HUG + 0.9], 0.6)))
    mom_hug(ctx, t, squeeze=prog(lt, 0.0, 0.9))
    ctx.restore()
    warm(ctx, 0.06)
    vignette_dark(ctx, 0.5)
    flash(ctx, lt, 0.3, 0.15, '#FFE6C0')

def sc_dinner(ctx, t):
    lt = t - DINNER
    ctx.save(); camera(ctx, 1.05 + 0.05 * ease(prog(lt, 0, BED - DINNER)), 540, 1000)
    dinner_table(ctx, t, talk=1.0 if lt > 0.3 else 0.0, smile=1.0)
    ctx.restore()
    warm(ctx, 0.05)
    vignette_dark(ctx, 0.5)
    flash(ctx, lt, 0.25, 0.1, '#FFE6C0')

def sc_bed(ctx, t):
    lt = t - BED
    ctx.save(); camera(ctx, 1.0 + 0.06 * ease(prog(lt, 0, S[3] - BED)), 540, 1000)
    bedroom(ctx, t, night=0.75, lamp=1.0, hall=0.4, clock='9:41')
    ctx.restore()
    warm(ctx, 0.06)
    vignette_dark(ctx, 0.55)
    flash(ctx, lt, 0.25, 0.1, '#FFE6C0')

def sc_monday(ctx, t):
    lt = t - S[3]
    ctx.save(); camera(ctx, 1.05 + 0.12 * ease(prog(lt, 0, S[4] - S[3])), 560, 1150)
    school_front(ctx, t, jay=0.0, people=0.0, cruisers=False, copy=0.0)
    ctx.restore()
    vignette_dark(ctx, 0.4)
    time_tag(ctx, 'MONDAY  8:04 AM', ease(prog(lt, 0.1, 0.4)), y=200)
    flash(ctx, lt, 0.3, 0.15)

def sc_teacher(ctx, t):
    lt = t - S[4]
    close = ease(prog(t, S[5] - 0.1, S[5] + 1.6))
    stare = prog(t, STARE, STARE + 0.3)
    ctx.save(); camera(ctx, 1.0 + 0.05 * ease(prog(lt, 0, S[6] - S[4])), 540, 960)
    teacher_class(ctx, t, talk=1.0 if S[5] <= t < S[5] + DURS[5] - 0.15 else 0.0, smile=1.0, stare=stare, close=close)
    ctx.restore()
    if stare > 0:
        red_pulse(ctx, t, 0.08 * stare, 1.2)
    vignette_dark(ctx, 0.45)
    flash(ctx, lt, 0.25, 0.1)

def sc_werent(ctx, t):
    lt = t - S[6]
    if t < SAT:                                        # her smile, too long, not blinking
        ctx.save(); camera(ctx, 1.25 + 0.1 * ease(prog(lt, 0, SAT - S[6])), 540, 760)
        teacher_class(ctx, t, talk=0.0, smile=1.0, stare=1.0, close=1.0)
        ctx.restore()
        red_pulse(ctx, t, 0.12, 1.3)
        vignette_dark(ctx, 0.6)
        flash(ctx, lt, 0.25, 0.1)
        return
    lc = t - SAT                                       # your room, all weekend: SAT / SUN
    ctx.save(); camera(ctx, 1.0 + 0.04 * lc, 540, 1000)
    bedroom(ctx, t, night=0.0, hall=0.0, clock='2:15' if t < SUN else '4:40')
    ctx.restore()
    time_tag(ctx, 'SATURDAY' if t < SUN else 'SUNDAY', 1.0, y=200)
    vignette_dark(ctx, 0.45)
    flash(ctx, lc, 0.35, 0.12)
    flash(ctx, t - SUN, 0.35, 0.12)

def sc_buzz(ctx, t):
    lt = t - S[7]
    k = prog(t, BUZZ_T, BUZZ_T + 0.1) * (1 - prog(t, BUZZ_T + 0.1, BUZZ_T + 0.6))
    ctx.save(); camera(ctx, 1.0 + 0.05 * ease(prog(lt, 0, DURS[7])), W / 2, 960, *shake_offset(t, 3 * k))
    phone_lock(ctx, t, time_str='8:16', date_str='Monday, December 14',
               notes=[(BUZZ_T, 'Jayden', 'now', 'u texted me at 3am from the school??')], wake=ease(prog(lt, 0.0, 0.3)))
    ctx.restore()

def sc_text(ctx, t):
    lt = t - S[8]
    items = [('stamp', 'Sun 3:04 AM'), ('msg', 'come to the school', True, -1.0),
             ('msg', 'let me in', True, -1.0),
             ('stamp', 'Today 8:16 AM'), ('msg', 'u texted me at 3am from the school??', False, S[8] - 0.3)]
    hl = ()
    if lt > 0.5:
        hl = (4,)
    if lt > DURS[8] - 0.2:
        hl = (1, 2, 4)
    ctx.save(); camera(ctx, 1.0 + 0.08 * ease(prog(lt, 0, S[9] - S[8])), W / 2, 920)
    phone_thread(ctx, t, 'Jayden', items, clock='8:16', highlight=hl)
    ctx.restore()
    if lt > DURS[8] - 0.2:
        red_pulse(ctx, t, 0.08, 1.2)

def sc_night(ctx, t):
    lt = t - S[9]
    k = amt(t, KNOCKS, 0.3)
    u = ease(prog(lt, 0, S[10] - S[9]))
    ctx.save(); camera(ctx, lerp(1.0, 1.12, u), lerp(540, 680, u), lerp(1000, 1000, u), *shake_offset(t, 6 * k))
    bedroom(ctx, t, night=1.0, knock=k, hall=1.0, clock='3:04')
    ctx.restore()
    time_tag(ctx, 'THAT NIGHT  3:04 AM', ease(prog(lt, 0.1, 0.4)) * (1 - prog(lt, 2.4, 2.8)), y=200)
    vignette_dark(ctx, 0.7)
    flash(ctx, lt, 0.2, 0.1)

def sc_voice(ctx, t):
    lt = t - S[10]
    f = ease(prog(t, FEET_T, FEET_T + 0.5))
    u = ease(prog(lt, 0, S[11] - S[10]))
    ctx.save(); camera(ctx, lerp(1.6, 2.2, u), BD[0] + BD[2] / 2, BD[1] + BD[3] - 80)
    bedroom(ctx, t, night=1.0, feet=f, hall=1.0, clock='3:04')
    ctx.restore()
    red_pulse(ctx, t, 0.08 * f, 1.2)
    vignette_dark(ctx, 0.75)
    flash(ctx, lt, 0.2, 0.1)

def sc_whisper(ctx, t):
    lt = t - S[11]
    ctx.save(); camera(ctx, 1.0 + 0.12 * ease(prog(lt, 0, S[12] - S[11])), 540, 1250)
    bedroom_door_close(ctx, t, feet=1.0, breath=1.0)
    ctx.restore()
    red_pulse(ctx, t, 0.12, 1.1)
    vignette_dark(ctx, 0.75)
    flash(ctx, lt, 0.2, 0.1)

def sc_rule(ctx, t):
    lt = t - S[12]
    ctx.save(); camera(ctx, 1.1 + 0.15 * ease(prog(lt, 0, END - S[12])), lerp(560, 760, ease(prog(lt, 0, 2.0))), lerp(1250, 1000, ease(prog(lt, 0, 2.5))))
    bedroom_door_close(ctx, t, feet=1.0, hand=prog(t, *HAND), hover=prog(t, HAND[1] - 0.2, HAND[1] + 0.4), breath=0.6)
    ctx.restore()
    red_pulse(ctx, t, 0.12 + 0.06 * prog(t, S[13], END), 1.3)
    vignette_dark(ctx, 0.75)
    flash(ctx, lt, 0.2, 0.1)

def sc_end(ctx, t):
    end_card(ctx, EP, t, 'PART 8?', 'WOULD YOU OPEN THE DOOR?')

TIMELINE = [
    (0, S[1], sc_recap, 1500),
    (S[1], HUG, sc_home, 1500),
    (HUG, DINNER, sc_hug, 1500),
    (DINNER, BED, sc_dinner, 1250),
    (BED, S[3], sc_bed, 1440),
    (S[3], S[4], sc_monday, 1700),
    (S[4], S[6], sc_teacher, 1500),
    (S[6], S[7], sc_werent, 1500),
    (S[7], S[8], sc_buzz, 1790),
    (S[8], S[9], sc_text, 1790),
    (S[9], S[10], sc_night, 1440),
    (S[10], S[11], sc_voice, 1720),
    (S[11], S[12], sc_whisper, 1440),
    (S[12], END, sc_rule, 1440),
    (END, DUR + 1, sc_end, None),
]

# ---------------------------------------------------------------- audio
def door_filter(x):
    """a whisper through a closed bedroom door: muffled, close"""
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X[f > 2200] *= 0.3; X[f < 120] *= 0.3
    y = np.fft.irfft(X, len(x))
    out = np.zeros(len(y) + int(0.2 * SR))
    for d, g in ((0.0, 1.0), (0.025, 0.3), (0.06, 0.15)):
        j = int(d * SR); out[j:j + len(y)] += g * y
    return out * 1.5

def voice_track():
    voice = np.zeros(int(DUR * SR) + SR)
    for i in range(len(DURS)):
        x = load_audio(HERE / 'vo' / f'l{i:02d}.mp3')
        if i in DOOR_VOICE:
            x = door_filter(x)
        j = int(S[i] * SR); voice[j:j + len(x)] += x[:len(voice) - j]
    return voice

def build_sfx():
    tr = Track(DUR)
    rng = np.random.default_rng(17)
    def click(t0, g=0.3, d=0.05):
        t = tr.t(d); tr.add(t0, rng.standard_normal(len(t)) * np.exp(-t * 120), g)
    def buzz(t0, g=0.25):
        t = tr.t(0.35); tr.add(t0, np.sin(2 * np.pi * 150 * t) * (np.sin(2 * np.pi * 18 * t) > 0) * np.exp(-t * 3), g)
    def whoosh(t0, d=0.45, g=0.3):
        t = tr.t(d); tr.add(t0, tr.lowpass(rng.standard_normal(len(t)), 12) * np.sin(np.pi * t / d), g)
    def pad(t0, d, g=0.05, f0=220.0):
        t = tr.t(d)
        sig = sum(np.sin(2 * np.pi * f0 * m * t) / (k + 1) for k, m in enumerate((1.0, 1.25, 1.5)))
        tr.add(t0, sig * np.minimum(1, t / 0.6) * np.minimum(1, (d - t) / 0.6), g)
    def birds(t0, d, g=0.05):
        t = tr.t(d); sig = np.zeros(len(t))
        for k in range(int(d * 2)):
            c = rng.uniform(0, d - 0.3); n = int(0.12 * SR); j = int(c * SR); tt = np.arange(n) / SR
            sig[j:j + n] += np.sin(2 * np.pi * (3200 + 1800 * tt / 0.12) * tt) * np.sin(np.pi * tt / 0.12)
        tr.add(t0, sig, g)
    def chatter(t0, d, g=0.06):
        n = tr.lowpass(rng.standard_normal(int(d * SR)), 18)
        env = 0.6 + 0.4 * np.sin(2 * np.pi * 3.1 * np.arange(len(n)) / SR) * np.sin(2 * np.pi * 0.7 * np.arange(len(n)) / SR)
        tr.add(t0, n * env * np.minimum(1, np.arange(len(n)) / SR / 0.3), g)
    # recap: the copy
    tr.drone(0.0, S[1], 0.09)
    tr.stinger(0.15, 0.55)
    tr.heartbeat(0.2, S[1], bpm=110, gain=0.3)
    tr.stinger(R1 + 0.02, 0.6)
    # home: warm, safe
    tr.buf[int((S[1] - 0.02) * SR):int((S[1] + 0.2) * SR)] *= 0.2
    pad(S[1], S[3] - S[1], 0.05, 196.0)
    tr.steps(S[1], HUG - S[1], every=0.5, gain=0.15)
    whoosh(HUG + 0.1, 0.6, 0.15)
    click(DINNER + 0.6, 0.12, 0.02); click(DINNER + 0.9, 0.1, 0.02)       # cutlery
    # Monday: outside, classroom
    birds(S[3], S[4] - S[3], 0.05)
    chatter(S[4], S[6] - S[4], 0.05)
    tr.stinger(STARE, 0.45)
    tr.drone(STARE, S[9] - STARE, 0.07)
    whoosh(SAT - 0.05, 0.3, 0.3); whoosh(SUN - 0.05, 0.3, 0.3)
    # phone
    buzz(BUZZ_T); buzz(BUZZ_T + 0.45, 0.18)
    tr.stinger(S[8] + 0.05, 0.5)
    tr.stinger(S[8] + DURS[8] - 0.2, 0.6)
    # night
    tr.buf[int((S[9] - 0.02) * SR):int((S[9] + 0.3) * SR)] *= 0.25
    tr.drone(S[9], DUR - S[9], 0.1)
    for k in range(int((S[12] - S[9]) / 1.0)):
        click(S[9] + 0.3 + k * 1.0, 0.04, 0.02)                           # the clock
    for b in KNOCKS:
        tr.knock(b, 1.0)
    tr.stinger(KNOCKS[-1] + 0.3, 0.5)
    tr.heartbeat(S[10], END - S[10], bpm=100, gain=0.4)
    tr.steps(FEET_T - 0.3, 0.7, every=0.35, gain=0.15)
    tr.stinger(FEET_T + 0.2, 0.6)
    tr.stinger(S[11] + 0.05, 0.5)
    tr.stinger(HAND[0], 0.4)
    tr.buf[int((END + 0.05) * SR):] *= 0.0
    tr.stinger(END + 0.05, 0.9)
    return tr.buf

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'video'
    OUT.mkdir(exist_ok=True)
    if mode == 'stills':
        ts = [float(x) for x in sys.argv[2:]] or [round(s + 0.3, 1) for s in S] + [round(s + DURS[i] * 0.8, 1) for i, s in enumerate(S)] + [END - 0.3, END + 1.2]
        render_stills(EP, TIMELINE, sorted(set(ts)), OUT / 'stills', end_fn=sc_end)
        print('stills ->', OUT / 'stills', 'dur', round(EP.dur, 2), [round(s, 2) for s in S])
    else:
        render_video(EP, TIMELINE, OUT / 'video_silent.mp4', end_fn=sc_end)
        mix_audio(voice_track(), build_sfx(), OUT / 'mix.wav')
        mux(OUT / 'video_silent.mp4', OUT / 'mix.wav', OUT / 'final.mp4')
        print('final ->', OUT / 'final.mp4', round(EP.dur, 2), 's')
