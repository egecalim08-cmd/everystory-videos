"""Would You Open The Door? — Part 1 (POV, cinematic 2.5D).

10:14 AM, you're alone in the art room when the lockdown is called. You lock the door, kill the lights and hide
behind the kiln. Three knocks: your best friend Jayden whispers through the door, "Let me in. It's in the hallway."
Then your phone lights up — a text from Jayden: "they locked us in the nurse's office. u ok?" So who is knocking?
"Please. Open the door." Your hand is already on the lock. Would you open the door?

Usage (from the repo root, after tools/setup.sh):
  python3 episodes/door_01/episode.py stills      # QA frames -> out/stills
  python3 episodes/door_01/episode.py video       # full render + audio mix -> out/final.mp4

All lines are the narrator (Callum). Line 2 is the intercom (speaker filter). Lines 6, 8, 12 are the voice
through the door (whispered takes, muffled + small room echo). Line 10 is Jayden's text read out.
New sets live in engine/door_sets.py (door_unit, art_room, art_door, kiln_pov, deadbolt_close, light_switch).
"""
import json, math, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'engine'))
import numpy as np
import cairo
from engine import *
from lock_sets import intercom_close, phone_chat, phone_lock, phone_thread
from door_sets import *
from cine import Episode, Cine, end_card, render_stills, render_video, load_audio, mix_audio, mux, radio_filter
from sfx import Track, SR

OUT = HERE / 'out'
DURS = json.load(open(HERE / 'vo' / 'durs.json'))
TEXT = ["Your school goes into lockdown. You're alone. And someone you love is knocking.",
        "10:14 AM. You're finishing your project in the art room. The teacher just stepped out.",
        '"Lockdown. Lockdown. Locks, lights, out of sight."',
        "You lock the door. Kill the lights. Crawl behind the kiln.",
        "The class group chat explodes. Nobody knows what's happening.",
        "Then... three knocks.",
        '"Hey, it\'s me. Let me in. Please."',
        "It's Jayden. Your best friend.",
        '"It\'s in the hallway. Please."',
        "Then your phone lights up. A text. From Jayden.",
        '"They locked us in the nurse\'s office. You okay?"',
        "So who... is knocking on your door?",
        '"Please. Open the door."',
        "Your hand is already on the lock.",
        "Would you open the door?"]
RADIO = (2,)
DOOR_VOICE = (6, 8, 12)
EP = Episode(TEXT, DURS, gaps={0: 0.15, 1: 0.15, 2: 0.2, 3: 0.15, 4: 0.3, 5: 0.85, 6: 0.15, 7: 0.15, 8: 0.3,
                               9: 0.2, 10: 1.0, 11: 0.3, 12: 0.35, 13: 0.3})
EP.end += 1.4; EP.dur += 1.4          # hold on the hand on the lock before the end card
S, DURS, END, DUR = EP.S, EP.durs, EP.end, EP.dur
cine = Cine()

HOOK_A = S[0] + 2.3                   # intercom (lockdown) -> behind the kiln (alone)
HOOK_B = S[0] + 3.55                  # -> the door, someone knocking
HOOK_KNOCKS = [HOOK_B + 0.35 + k * 0.33 for k in range(3)]
ROOM_CUT = S[1] + 3.7                 # art room -> the door: the teacher walks off
PA_CUT = S[2] + 2.9                   # intercom -> the art room washed red
LOCK_CUT = S[3] + 1.45                # thumb-turn -> light switch
LIGHT_CUT = S[3] + 2.75               # light switch -> behind the kiln
KNOCKS = [S[5] + DURS[5] - 0.15 + k * 0.33 for k in range(3)]
TEXT_T = S[9] + 1.45                  # the banner drops in
PLEASE_KNOCKS = [S[12] - 0.3, S[12] + DURS[12] + 0.05]

def knock_amt(t, times, d=0.3):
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

def flash(ctx, lt, a=0.25, d=0.12):
    if 0 <= lt < d:
        setc(ctx, '#FFFFFF', a * (1 - lt / d)); ctx.rectangle(0, 0, W, H); ctx.fill()

# ---------------------------------------------------------------- scenes
def sc_hook(ctx, t):
    lt = t - S[0]
    if t < HOOK_A:
        ctx.save(); camera(ctx, 1.0 + 0.12 * ease(prog(lt, 0, HOOK_A - S[0])), W / 2, 860)
        intercom_close(ctx, t, talk=0.6, red=0.6 + 0.4 * math.sin(t * 7.5))
        ctx.restore()
        red_pulse(ctx, t, 0.2, 1.25)
        vignette_dark(ctx, 0.5)
        flash(ctx, lt, 0.45, 0.15)
        return
    if t < HOOK_B:
        lc = t - HOOK_A
        ctx.save(); camera(ctx, 1.12 - 0.08 * ease(prog(lc, 0, HOOK_B - HOOK_A)), 520, 1000)
        kiln_pov(ctx, t)
        ctx.restore()
        vignette_dark(ctx, 0.7)
        return
    lc = t - HOOK_B
    k = knock_amt(t, HOOK_KNOCKS)
    ctx.save(); camera(ctx, 1.02 + 0.12 * ease(prog(lc, 0, S[1] - HOOK_B)), 540, 990, *shake_offset(t, 3 * k))
    art_door(ctx, t, dark=1.0, sil=1.0, knock=k, turn=1.0)
    ctx.restore()
    vignette_dark(ctx, 0.7)
    flash(ctx, lc, 0.3, 0.1)

def sc_room(ctx, t):
    lt = t - S[1]
    if t < ROOM_CUT:
        ctx.save(); camera(ctx, 1.0 + 0.07 * ease(prog(lt, 0, ROOM_CUT - S[1])), 540, 1000)
        art_room(ctx, t)
        ctx.restore()
        vignette_dark(ctx, 0.45)
        time_tag(ctx, '10:14 AM', ease(prog(lt, 0.1, 0.4)))
        return
    lc = t - ROOM_CUT
    walk = prog(lc, 0.0, 2.6)
    ctx.save(); camera(ctx, 1.08, 540, 960)
    art_door(ctx, t, dark=0.0, flip=0.0, sil=0.75 * (1 - prog(lc, 1.6, 2.6)), sil_x=lerp(-10, -200, walk),
             sil_s=lerp(0.85, 0.62, walk))
    ctx.restore()
    vignette_dark(ctx, 0.45)

def sc_pa(ctx, t):
    lt = t - S[2]
    if t < PA_CUT:
        ctx.save(); camera(ctx, 1.05 + 0.18 * ease(prog(lt, 0, PA_CUT - S[2])), W / 2, 820)
        intercom_close(ctx, t, talk=1.0, red=0.5 + 0.5 * math.sin(t * 7.5))
        ctx.restore()
        red_pulse(ctx, t, 0.12, 1.25)
        vignette_dark(ctx, 0.5)
        return
    lc = t - PA_CUT
    ctx.save(); camera(ctx, 1.1 - 0.05 * ease(prog(lc, 0, S[3] - PA_CUT)), 540, 980)
    art_room(ctx, t, red=1.0)
    ctx.restore()
    red_pulse(ctx, t, 0.15, 1.25)
    vignette_dark(ctx, 0.55)

def sc_lock(ctx, t):
    lt = t - S[3]
    if t < LOCK_CUT:
        ctx.save(); camera(ctx, 1.0, 540, 900)
        deadbolt_close(ctx, t, turn=ease(prog(lt, 0.45, 0.95)), hand=prog(lt, 0.0, 0.42), dark=0.25, gap_light=0.4)
        ctx.restore()
        vignette_dark(ctx, 0.5)
        return
    if t < LIGHT_CUT:
        lc = t - LOCK_CUT
        ctx.save(); camera(ctx, 1.0, 540, 900)
        light_switch(ctx, t, flip=prog(lc, 0.3, 0.55), finger=prog(lc, 0.0, 0.32))
        ctx.restore()
        vignette_dark(ctx, 0.5)
        return
    lc = t - LIGHT_CUT
    u = ease(prog(lc, 0, S[4] - LIGHT_CUT))
    ctx.save(); camera(ctx, 1.25 - 0.2 * u, lerp(700, 520, u), lerp(1250, 1000, u), *shake_offset(t, 4 * (1 - u)))
    kiln_pov(ctx, t, door=dict(turn=1.0))
    ctx.restore()
    vignette_dark(ctx, 0.75)

CHAT = [(S[4] + 0.1, "what is happening??", False, False, 'Chloe'),
        (S[4] + 1.0, "is this a drill", False, True, 'Marcus'),
        (S[4] + 2.0, "office said its NOT a drill", False, True, 'Priya'),
        (S[4] + 3.0, "someone heard screaming by the gym", False, True, 'Dev'),
        (S[4] + 4.2, "where is everyone", False, True, 'Chloe')]

def sc_chat(ctx, t):
    lt = t - S[4]
    ctx.save(); camera(ctx, 1.0 + 0.04 * ease(prog(lt, 0, DURS[4])), W / 2, 960)
    phone_chat(ctx, t, 'Art Class (24)', CHAT)
    ctx.restore()

def sc_knocks(ctx, t):
    lt = t - S[5]
    k = knock_amt(t, KNOCKS)
    ctx.save(); camera(ctx, 1.05 + 0.15 * ease(prog(lt, 0, S[6] - S[5])), 480, 960, *shake_offset(t, 2.5 * k))
    kiln_pov(ctx, t, door=dict(turn=1.0, knock=k, feet=prog(t, KNOCKS[0], KNOCKS[0] + 0.3)))
    ctx.restore()
    vignette_dark(ctx, 0.75)

def sc_voice(ctx, t):
    lt = t - S[6]
    ctx.save(); camera(ctx, 1.0 + 0.14 * ease(prog(lt, 0, S[7] - S[6])), 540, 1100)
    art_door(ctx, t, dark=1.0, sil=1.0, feet=1.0, talk=1.0 if lt < DURS[6] else 0.0, turn=1.0)
    ctx.restore()
    vignette_dark(ctx, 0.7)

def sc_jayden(ctx, t):
    lt = t - S[7]
    ctx.save(); camera(ctx, 2.25 + 0.2 * ease(prog(lt, 0, S[8] - S[7])), 375, 720)
    art_door(ctx, t, dark=1.0, sil=1.0, hoodie=1.0, tilt=0.06 * math.sin(t * 1.3), turn=1.0)
    ctx.restore()
    vignette_dark(ctx, 0.65)

def sc_hall(ctx, t):
    lt = t - S[8]
    ctx.save(); camera(ctx, 2.0 + 0.1 * ease(prog(lt, 0, S[9] - S[8])), 540, 1450)
    art_door(ctx, t, dark=1.0, sil=1.0, feet=1.0, talk=1.0 if lt < DURS[8] else 0.0, turn=1.0)
    ctx.restore()
    vignette_dark(ctx, 0.75)

def sc_phone(ctx, t):
    lt = t - S[9]
    ctx.save(); camera(ctx, 1.0 + 0.05 * ease(prog(lt, 0, DURS[9])), W / 2, 960)
    phone_lock(ctx, t, time_str='10:19', date_str='Monday, December 7',
               notes=[(TEXT_T, 'Jayden', 'now', "they locked us in the nurse's office. u ok?")],
               wake=ease(prog(lt, 0.1, 0.6)))
    ctx.restore()

THREAD = [('stamp', 'Today 8:02 AM'),
          ('msg', 'can u bring my charger to art', False, 0.0),
          ('msg', 'ya', True, 0.0),
          ('stamp', 'Today 10:19 AM'),
          ('msg', "they locked us in the nurse's office. u ok?", False, 0.0)]

def sc_text(ctx, t):
    lt = t - S[10]
    ctx.save(); camera(ctx, 1.0 + 0.12 * ease(prog(lt, 0, S[11] - S[10])), W / 2, 980)
    phone_thread(ctx, t, 'Jayden', THREAD, clock='10:19', highlight=(4,) if lt > 0.5 else ())
    ctx.restore()

def sc_who(ctx, t):
    lt = t - S[11]
    u = ease(prog(lt, 0, S[12] - S[11]))
    ctx.save(); camera(ctx, 1.0 + 0.55 * u, lerp(520, 470, u), lerp(1000, 960, u))
    kiln_pov(ctx, t, door=dict(turn=1.0, sil=1.0, feet=1.0, tilt=0.15 * ease(prog(lt, 1.6, 2.4))))
    ctx.restore()
    vignette_dark(ctx, 0.8)

def sc_please(ctx, t):
    lt = t - S[12]
    k = knock_amt(t, PLEASE_KNOCKS)
    ctx.save(); camera(ctx, 1.25 + 0.3 * ease(prog(lt, 0, S[13] - S[12])), 400, 860, *shake_offset(t, 3 * k))
    art_door(ctx, t, dark=1.0, sil=1.0, lean=ease(prog(lt, -0.3, 0.6)), palm=prog(lt, 0.3, 0.7), feet=1.0,
             knock=k, talk=1.0 if 0 <= lt < DURS[12] else 0.0, turn=1.0)
    ctx.restore()
    vignette_dark(ctx, 0.75)

def sc_hand(ctx, t):
    lt = t - S[13]
    ctx.save(); camera(ctx, 1.0 + 0.12 * ease(prog(lt, 0, S[14] - S[13])), 560, 860)
    deadbolt_close(ctx, t, turn=1.0, hand=1.0, tremble=0.7, dark=1.0)
    ctx.restore()
    vignette_dark(ctx, 0.7)

def sc_final(ctx, t):
    lt = t - S[14]
    ctx.save(); camera(ctx, 1.12 + 0.35 * ease(prog(lt, 0, END - S[14])), 560, 820)
    deadbolt_close(ctx, t, turn=1.0 - 0.14 * ease(prog(t, END - 1.0, END - 0.2)), hand=1.0, tremble=1.0, dark=1.0)
    ctx.restore()
    red_pulse(ctx, t, 0.12, 1.6)
    vignette_dark(ctx, 0.8)

def sc_end(ctx, t):
    end_card(ctx, EP, t, 'PART 2?', 'WOULD YOU OPEN THE DOOR?')

TIMELINE = [
    (0, S[1], sc_hook, 1500),
    (S[1], S[2], sc_room, 1500),
    (S[2], S[3], sc_pa, 1500),
    (S[3], S[4], sc_lock, 1560),
    (S[4], S[5], sc_chat, 1790),
    (S[5], S[6], sc_knocks, 1560),
    (S[6], S[7], sc_voice, 1560),
    (S[7], S[8], sc_jayden, 1560),
    (S[8], S[9], sc_hall, 1150),
    (S[9], S[10], sc_phone, 1790),
    (S[10], S[11], sc_text, 1790),
    (S[11], S[12], sc_who, 1560),
    (S[12], S[13], sc_please, 1560),
    (S[13], S[14], sc_hand, 1560),
    (S[14], END, sc_final, 1560),
    (END, DUR + 1, sc_end, None),
]

# ---------------------------------------------------------------- audio
def door_filter(x):
    """a voice through a closed door: muffled, a little room echo"""
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X[f > 1600] *= 0.18; X[f < 120] *= 0.3
    y = np.fft.irfft(X, len(x))
    out = np.zeros(len(y) + int(0.25 * SR))
    for d, g in ((0.0, 1.0), (0.035, 0.35), (0.08, 0.2), (0.15, 0.1)):
        j = int(d * SR); out[j:j + len(y)] += g * y
    return out * 1.5

def voice_track():
    voice = np.zeros(int(DUR * SR) + SR)
    for i in range(len(DURS)):
        x = load_audio(HERE / 'vo' / f'l{i:02d}.mp3')
        if i in RADIO:
            x = radio_filter(x)
        if i in DOOR_VOICE:
            x = door_filter(x)
        j = int(S[i] * SR); voice[j:j + len(x)] += x[:len(voice) - j]
    return voice

def build_sfx():
    tr = Track(DUR)
    rng = np.random.default_rng(11)
    def click(t0, g=0.3, d=0.05):
        t = tr.t(d); tr.add(t0, rng.standard_normal(len(t)) * np.exp(-t * 120), g)
    def chime(t0, g=0.09):
        for k, f in enumerate((784, 659, 523)):
            t = tr.t(0.45); tr.add(t0 + k * 0.22, np.sin(2 * np.pi * f * t) * np.exp(-t * 4) * np.minimum(1, t / 0.01), g)
    def alarm(t0, d, g=0.07):
        t = tr.t(d)
        s = np.sign(np.sin(2 * np.pi * 620 * t)) * ((t % 0.5) < 0.32)
        tr.add(t0, tr.lowpass(s, 10) * np.minimum(1, (d - t) / 0.3), g)
    def tick(t0, g=0.15):
        t = tr.t(0.12); tr.add(t0, np.sin(2 * np.pi * 180 * t) * np.exp(-t * 40), g)
    def room_tone(t0, d, g=0.05):
        t = tr.t(d)
        n = tr.lowpass(rng.standard_normal(len(t)), 60) * 3
        tr.add(t0, n * np.minimum(1, t / 0.5) * np.minimum(1, (d - t) / 0.3), g)
    # hook: alarm, stinger, then the dark and three knocks
    tr.stinger(0.15, 0.7)
    alarm(0.2, HOOK_A - 0.2, 0.08)
    tr.drone(HOOK_A, S[1] - HOOK_A + 0.5, 0.08)
    for k in HOOK_KNOCKS:
        tr.knock(k, 0.9)
    # 10:14: an ordinary room — clock ticking, the teacher's steps, the door clicking shut
    room_tone(S[1], S[2] - S[1], 0.05)
    for k in range(int((S[2] - S[1]) / 1.0)):
        tick(S[1] + 0.2 + k * 1.0, 0.08)
    tr.steps(ROOM_CUT + 0.1, 2.4, every=0.42, gain=0.18)
    click(ROOM_CUT + 0.05, 0.35, 0.08)
    # the announcement: chime, alarm
    chime(S[2] - 0.05)
    alarm(S[2] + 0.6, S[3] - S[2] - 0.4, 0.06)
    tr.heartbeat(S[2] + 1.0, S[4] - S[2] - 1.0, bpm=100, gain=0.35)
    # lock, lights, hide
    click(S[3] + 0.9, 0.5, 0.06); tr.knock(S[3] + 0.92, 0.25)              # the deadbolt throws
    click(LOCK_CUT + 0.42, 0.45, 0.04); tr.power_down(LOCK_CUT + 0.45, 0.25)  # the switch, the lights die
    tr.steps(LIGHT_CUT + 0.05, 1.2, every=0.16, gain=0.12)                  # crawling
    tr.drone(LIGHT_CUT, DUR - LIGHT_CUT, 0.1)
    # the group chat: soft message ticks
    for m in CHAT:
        click(m[0], 0.12, 0.03)
    # three knocks
    for k in KNOCKS:
        tr.knock(k, 1.0)
    tr.heartbeat(KNOCKS[0] - 0.2, S[9] - KNOCKS[0] + 0.2, bpm=112, gain=0.45)
    tr.stinger(S[6] - 0.05, 0.45)
    # the phone lights up (on silent: just a tick), the text
    click(TEXT_T, 0.18, 0.03)
    tr.stinger(S[10] + 0.6, 0.55)
    tr.heartbeat(S[11], END - S[11], bpm=128, gain=0.5)
    for k in PLEASE_KNOCKS:
        tr.knock(k, 1.0)
    tr.stinger(S[14] - 0.1, 0.6)
    t = tr.t(END - S[13])
    tr.add(S[13], np.sin(2 * np.pi * 2600 * t) * 0.05 * np.minimum(1, t / 1.5), 0.25)     # thin rising ring
    click(END - 0.25, 0.4, 0.05)                                          # the thumb-turn starts to move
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
