"""Would You Open The Door? — Part 2: "It Knew The Answer" (POV, cinematic 2.5D).

Recap: Jayden is knocking on your door, but he just texted you from the nurse's office. You don't open it; the
knocking stops. Through the narrow window it really is Jayden: crying, a scratch on his arm. Then a text from his
number: "dont open it. whatever sounds like me. dont." You whisper a question only the real Jayden could answer
(what fell in the lake at your birthday?). The door answers right. You text the same question: the phone answers
right too, in the same words. The intercom: "Room 114. Someone is in your hallway. Do not open the door." And
Jayden, through the door: "That's not the office. The office is empty." Would you open the door?

Usage (from the repo root, after tools/setup.sh):
  python3 episodes/door_02/episode.py stills      # QA frames -> out/stills
  python3 episodes/door_02/episode.py video       # full render + audio mix -> out/final.mp4

All lines are the narrator (Callum). Line 12 is the intercom (speaker filter). Lines 8 and 13 are the voice
through the door (whispered, muffled + small room echo). Line 7 is you whispering (dry, close). Lines 5 and 10
are texts read out. New sets: engine/door_sets.py jayden_window, lake_memory.
"""
import json, math, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'engine'))
import numpy as np
import cairo
from engine import *
from lock_sets import intercom_close, phone_lock, phone_thread, flashback
from door_sets import *
from cine import Episode, Cine, end_card, render_stills, render_video, load_audio, mix_audio, mux, radio_filter
from sfx import Track, SR

OUT = HERE / 'out'
DURS = json.load(open(HERE / 'vo' / 'durs.json'))
TEXT = ["Jayden is knocking on your door... but he just texted you from the nurse's office.",
        "You don't open it. And the knocking stops.",
        "You crawl to the door and look through the little window.",
        "It's really him. He's crying. There's a scratch on his arm.",
        "Then your phone buzzes. Jayden's number. Again.",
        '"Don\'t open it. Whatever sounds like me. Don\'t."',
        "So you ask something only the real Jayden would know.",
        '"What fell in the lake at my birthday?"',
        '"My phone. You laughed for like an hour."',
        "You text the same question. It answers too.",
        '"My phone. You laughed for like an hour."',
        "Same words. Both of them... are right.",
        '"Room 114. Someone is in your hallway. Do not open the door."',
        '"That\'s not the office. The office is empty."',
        "Would you open the door?"]
RADIO = (12,)
DOOR_VOICE = (8, 13)
EP = Episode(TEXT, DURS, gaps={0: 0.2, 1: 0.35, 2: 0.15, 3: 0.3, 4: 0.2, 5: 0.9, 6: 0.15, 7: 0.35, 8: 0.3,
                               9: 0.3, 10: 0.9, 11: 0.35, 12: 0.3, 13: 0.4})
EP.end += 1.4; EP.dur += 1.4          # hold on the hand on the lock before the end card
S, DURS, END, DUR = EP.S, EP.durs, EP.end, EP.dur
cine = Cine()

RECAP_CUT = S[0] + 2.55               # knocking door -> the nurse's-office text
RECAP_KNOCKS = [S[0] + 0.15 + k * 0.33 for k in range(3)]
STOP_KNOCKS = [S[1] + 0.05, S[1] + 0.38]
STOP_CUT = S[1] + 1.55                # hand leaves the lock -> silent room
FACE_ARM = S[3] + 2.6                 # he lifts the scratched arm ("There's a scratch...")
BUZZ_T = S[4] + 0.75                  # banner drops in
ANSWER_CUT = S[8] + 1.1               # Jayden answering -> the lake memory
SENT_T = S[9] + 1.0                   # your question is sent
REPLY_T = S[9] + DURS[9] - 0.35       # the answer lands ("It answers too")
PA_CUT = S[12] + 3.1                  # intercom -> Jayden looks up at the speaker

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

THREAD = [('stamp', 'Today 8:02 AM'),
          ('msg', 'can u bring my charger to art', False, 0.0),
          ('msg', 'ya', True, 0.0),
          ('stamp', 'Today 10:19 AM'),
          ('msg', "they locked us in the nurse's office. u ok?", False, 0.0)]
NEW_MSG = "dont open it. whatever sounds like me. dont."
QUESTION = 'what fell in the lake at my birthday'
REPLY = 'my phone. u laughed for like an hour'

# ---------------------------------------------------------------- scenes
def sc_recap(ctx, t):
    lt = t - S[0]
    if t < RECAP_CUT:
        k = knock_amt(t, RECAP_KNOCKS)
        ctx.save(); camera(ctx, 1.05 + 0.12 * ease(prog(lt, 0, RECAP_CUT - S[0])), 540, 990, *shake_offset(t, 3 * k))
        art_door(ctx, t, dark=1.0, sil=1.0, hoodie=0.6, feet=1.0, knock=k, turn=1.0)
        ctx.restore()
        vignette_dark(ctx, 0.7)
        flash(ctx, lt, 0.35, 0.12)
        return
    lc = t - RECAP_CUT
    ctx.save(); camera(ctx, 1.0 + 0.06 * ease(prog(lc, 0, S[1] - RECAP_CUT)), W / 2, 960)
    phone_lock(ctx, t, time_str='10:19', date_str='Monday, December 7',
               notes=[(RECAP_CUT + 0.15, 'Jayden', 'now', "they locked us in the nurse's office. u ok?")])
    ctx.restore()

def sc_stop(ctx, t):
    lt = t - S[1]
    if t < STOP_CUT:
        k = knock_amt(t, STOP_KNOCKS)
        ctx.save(); camera(ctx, 1.05, 560, 860, *shake_offset(t, 4 * k))
        deadbolt_close(ctx, t, turn=1.0, hand=1.0 - ease(prog(lt, 0.7, 1.45)), tremble=0.6, dark=1.0)
        ctx.restore()
        vignette_dark(ctx, 0.7)
        return
    lc = t - STOP_CUT
    ctx.save(); camera(ctx, 1.0 + 0.1 * ease(prog(lc, 0, S[2] - STOP_CUT)), 500, 1000)
    kiln_pov(ctx, t, door=dict(turn=1.0, sil=1.0 - 0.5 * prog(lc, 0.4, 1.6), feet=1.0))
    ctx.restore()
    vignette_dark(ctx, 0.8)

def sc_crawl(ctx, t):
    lt = t - S[2]
    u = ease(prog(lt, 0, S[3] - S[2]))
    bob = 18 * math.sin(lt * 7) * (1 - u)
    # door_unit window centre on screen in art_door: x 200+175=375, y 272+430=702
    ctx.save(); camera(ctx, lerp(1.1, 2.6, u), lerp(540, 375, u), lerp(1500, 720, u) + bob)
    art_door(ctx, t, dark=1.0, sil=1.0, hoodie=0.9 * u, lean=0.4 * u, feet=1.0, turn=1.0)
    ctx.restore()
    vignette_dark(ctx, 0.75)

def sc_face(ctx, t):
    lt = t - S[3]
    arm = prog(t, FACE_ARM, FACE_ARM + 0.6)
    u = ease(prog(t, FACE_ARM, FACE_ARM + 1.2))
    ctx.save(); camera(ctx, 1.05 + 0.12 * ease(prog(lt, 0, 2.5)) - 0.05 * u, 540, lerp(820, 1150, u))
    jayden_window(ctx, t, cry=1.0, arm=arm, look=(0.0, 0.1))
    ctx.restore()
    vignette_dark(ctx, 0.6)
    flash(ctx, lt, 0.25, 0.1)

def sc_buzz(ctx, t):
    lt = t - S[4]
    ctx.save(); camera(ctx, 1.0 + 0.05 * ease(prog(lt, 0, DURS[4])), W / 2, 960, *shake_offset(t, 3 * prog(t, BUZZ_T, BUZZ_T + 0.1) * (1 - prog(t, BUZZ_T + 0.1, BUZZ_T + 0.6))))
    phone_lock(ctx, t, time_str='10:21', date_str='Monday, December 7',
               notes=[(BUZZ_T, 'Jayden', 'now', NEW_MSG)], wake=ease(prog(lt, 0.1, 0.5)))
    ctx.restore()

def sc_thread(ctx, t):
    lt = t - S[5]
    items = THREAD + [('stamp', 'Today 10:21 AM'), ('msg', NEW_MSG, False, 0.0)]
    ctx.save(); camera(ctx, 1.0 + 0.1 * ease(prog(lt, 0, S[6] - S[5])), W / 2, 1000)
    phone_thread(ctx, t, 'Jayden', items, clock='10:21', highlight=(6,) if lt > 0.4 else ())
    ctx.restore()

def sc_ask(ctx, t):
    lt = t - S[6]
    ctx.save(); camera(ctx, 0.9 + 0.12 * ease(prog(lt, 0, S[7] - S[6])), 540, 900)
    jayden_window(ctx, t, cry=0.8, look=(0.15, 0.05))
    ctx.restore()
    vignette_dark(ctx, 0.7)

def sc_whisper(ctx, t):
    lt = t - S[7]
    ctx.save(); camera(ctx, 1.08 + 0.1 * ease(prog(lt, 0, S[8] - S[7])), 540, 980)
    jayden_window(ctx, t, cry=0.7, lean=ease(prog(lt, 0.5, 1.8)), fog=ease(prog(lt, 0.0, 0.6)), look=(0.0, 0.25))
    ctx.restore()
    vignette_dark(ctx, 0.75)

def sc_answer(ctx, t):
    lt = t - S[8]
    if t < ANSWER_CUT:
        ctx.save(); camera(ctx, 1.25, 540, 900)
        jayden_window(ctx, t, cry=0.7, lean=1.0, talk=1.0, fog=0.5 * (1 - lt), look=(0.0, 0.1))
        ctx.restore()
        vignette_dark(ctx, 0.75)
        return
    lc = t - ANSWER_CUT
    ctx.save(); camera(ctx, 1.0 + 0.08 * ease(prog(lc, 0, S[9] - ANSWER_CUT)), 500, 1050)
    lake_memory(ctx, t, fall=prog(lc, 0.0, 1.4), laugh=prog(lc, 1.0, 1.3))
    ctx.restore()
    flashback(ctx, t, 1.0, 'YOUR BIRTHDAY  -  LAST SUMMER')
    flash(ctx, lc, 0.5, 0.15)

def sc_type(ctx, t):
    lt = t - S[9]
    items = THREAD + [('stamp', 'Today 10:21 AM'), ('msg', NEW_MSG, False, 0.0),
                      ('msg', QUESTION, True, SENT_T), ('msg', REPLY, False, REPLY_T, True)]
    typing = prog(lt, 0.0, 0.95) if t < SENT_T else 0.0
    ctx.save(); camera(ctx, 1.0, W / 2, 960)
    kb = 1.0 - ease(prog(t, SENT_T + 0.1, SENT_T + 0.45))
    phone_thread(ctx, t, 'Jayden', items, typing_text=QUESTION if t < SENT_T else '', typed=typing,
                 keyboard=kb, clock='10:22', scroll=lerp(-360, -560, kb))
    ctx.restore()

def sc_reply(ctx, t):
    lt = t - S[10]
    items = THREAD + [('stamp', 'Today 10:21 AM'), ('msg', NEW_MSG, False, 0.0),
                      ('msg', QUESTION, True, 0.0), ('msg', REPLY, False, 0.0)]
    ctx.save(); camera(ctx, 1.0 + 0.12 * ease(prog(lt, 0, S[11] - S[10])), W / 2, 1150)
    phone_thread(ctx, t, 'Jayden', items, clock='10:22', scroll=-360, highlight=(8,) if lt > 0.3 else ())
    ctx.restore()

def sc_split(ctx, t):
    lt = t - S[11]
    u = ease(prog(lt, 0, S[12] - S[11]))
    # left: Jayden at the window
    ctx.save(); ctx.rectangle(0, 0, W / 2 - 4, H); ctx.clip()
    ctx.translate(-270, 0)
    ctx.save(); camera(ctx, 1.0 + 0.08 * u, 540, 900)
    jayden_window(ctx, t, cry=0.7, look=(0.0, 0.0), sway=0.6)
    ctx.restore(); ctx.restore()
    # right: the reply on your phone
    items = THREAD + [('stamp', 'Today 10:21 AM'), ('msg', NEW_MSG, False, 0.0),
                      ('msg', QUESTION, True, 0.0), ('msg', REPLY, False, 0.0)]
    ctx.save(); ctx.rectangle(W / 2 + 4, 0, W / 2, H); ctx.clip()
    ctx.translate(W / 2 + 4 - 110, 20); ctx.scale(0.92, 0.92)
    phone_thread(ctx, t, 'Jayden', items, clock='10:22', scroll=-360, highlight=(8,))
    ctx.restore()
    setc(ctx, '#000000'); ctx.rectangle(W / 2 - 4, 0, 8, H); ctx.fill()
    vignette_dark(ctx, 0.6)
    setc(ctx, '#000000', 0.25 * u); ctx.rectangle(0, 0, W, H); ctx.fill()

def sc_pa(ctx, t):
    lt = t - S[12]
    if t < PA_CUT:
        ctx.save(); camera(ctx, 1.05 + 0.18 * ease(prog(lt, 0, PA_CUT - S[12])), W / 2, 820)
        intercom_close(ctx, t, talk=1.0, red=0.5 + 0.5 * math.sin(t * 7.5))
        ctx.restore()
        red_pulse(ctx, t, 0.15, 1.25)
        vignette_dark(ctx, 0.5)
        flash(ctx, lt, 0.4, 0.12)
        return
    lc = t - PA_CUT
    ctx.save(); camera(ctx, 1.0 + 0.1 * ease(prog(lc, 0, S[13] - PA_CUT)), 540, 900)
    jayden_window(ctx, t, cry=0.6, red=1.0, glance_up=ease(prog(lc, 0.1, 0.6)))
    ctx.restore()
    red_pulse(ctx, t, 0.12, 1.25)
    vignette_dark(ctx, 0.7)

def sc_empty(ctx, t):
    lt = t - S[13]
    ctx.save(); camera(ctx, 1.2 + 0.25 * ease(prog(lt, 0, S[14] - S[13])), 540, 820)
    jayden_window(ctx, t, cry=0.9, red=1.0, lean=ease(prog(lt, -0.2, 0.6)), talk=1.0 if lt < DURS[13] - 0.2 else 0.0,
                  look=(0.0, 0.1), fog=0.3)
    ctx.restore()
    red_pulse(ctx, t, 0.12, 1.25)
    vignette_dark(ctx, 0.75)

def sc_final(ctx, t):
    lt = t - S[14]
    ctx.save(); camera(ctx, 1.12 + 0.35 * ease(prog(lt, 0, END - S[14])), 560, 820)
    deadbolt_close(ctx, t, turn=1.0 - 0.18 * ease(prog(t, END - 1.1, END - 0.2)), hand=1.0, tremble=1.0, dark=1.0, red=1.0)
    ctx.restore()
    red_pulse(ctx, t, 0.14, 1.6)
    vignette_dark(ctx, 0.8)

def sc_end(ctx, t):
    end_card(ctx, EP, t, 'PART 3?', 'WOULD YOU OPEN THE DOOR?')

TIMELINE = [
    (0, S[1], sc_recap, 1500),
    (S[1], S[2], sc_stop, 1560),
    (S[2], S[3], sc_crawl, 1560),
    (S[3], S[4], sc_face, 1720),
    (S[4], S[5], sc_buzz, 1790),
    (S[5], S[6], sc_thread, 1790),
    (S[6], S[7], sc_ask, 1500),
    (S[7], S[8], sc_whisper, 1600),
    (S[8], S[9], sc_answer, 1600),
    (S[9], S[10], sc_type, 300),
    (S[10], S[11], sc_reply, 1790),
    (S[11], S[12], sc_split, 1560),
    (S[12], S[13], sc_pa, 1500),
    (S[13], S[14], sc_empty, 1600),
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
    rng = np.random.default_rng(12)
    def click(t0, g=0.3, d=0.05):
        t = tr.t(d); tr.add(t0, rng.standard_normal(len(t)) * np.exp(-t * 120), g)
    def chime(t0, g=0.09):
        for k, f in enumerate((784, 659, 523)):
            t = tr.t(0.45); tr.add(t0 + k * 0.22, np.sin(2 * np.pi * f * t) * np.exp(-t * 4) * np.minimum(1, t / 0.01), g)
    def buzz(t0, g=0.25):
        t = tr.t(0.35); tr.add(t0, np.sin(2 * np.pi * 150 * t) * (np.sin(2 * np.pi * 18 * t) > 0) * np.exp(-t * 3), g)
    def splash(t0, g=0.35):
        t = tr.t(0.8); tr.add(t0, tr.lowpass(rng.standard_normal(len(t)), 6) * np.exp(-t * 5) * np.minimum(1, t / 0.01), g)
    # recap: three knocks, the text
    tr.stinger(0.15, 0.6)
    for k in RECAP_KNOCKS:
        tr.knock(k, 0.9)
    tr.drone(0.0, DUR, 0.09)
    click(RECAP_CUT + 0.15, 0.18, 0.03)
    tr.heartbeat(0.2, S[2], bpm=110, gain=0.4)
    # two last knocks, then nothing
    for k in STOP_KNOCKS:
        tr.knock(k, 0.8)
    # crawling to the door
    tr.steps(S[2] + 0.1, DURS[2], every=0.2, gain=0.1)
    tr.stinger(S[3] - 0.05, 0.5)
    # sobs behind the glass: soft breathy noise pulses
    for k in range(5):
        t = tr.t(0.35); tr.add(S[3] + 0.4 + k * 0.85, tr.lowpass(rng.standard_normal(len(t)), 25) * np.sin(np.pi * t / 0.35), 0.06)
    # the phone buzzes
    buzz(BUZZ_T); buzz(BUZZ_T + 0.45, 0.18)
    tr.stinger(S[5] + 0.3, 0.45)
    tr.heartbeat(S[6], S[9] - S[6], bpm=118, gain=0.4)
    # the lake memory: a splash
    splash(ANSWER_CUT + 1.05)
    # typing, sent, dots, reply
    for k in range(14):
        click(S[9] + 0.05 + k * 0.065, 0.06, 0.02)
    click(SENT_T, 0.2, 0.03)
    click(REPLY_T, 0.2, 0.03)
    tr.stinger(S[10] + 0.4, 0.55)
    tr.heartbeat(S[11], END - S[11], bpm=130, gain=0.5)
    # the intercom: chime + alarm
    chime(S[12] - 0.1)
    t = tr.t(S[13] - S[12]); s = np.sign(np.sin(2 * np.pi * 620 * t)) * ((t % 0.5) < 0.32)
    tr.add(S[12] + 0.5, tr.lowpass(s, 10) * np.minimum(1, (S[13] - S[12] - t) / 0.3), 0.05)
    tr.stinger(S[14] - 0.1, 0.6)
    t = tr.t(END - S[13])
    tr.add(S[13], np.sin(2 * np.pi * 2600 * t) * 0.05 * np.minimum(1, t / 1.5), 0.25)     # thin rising ring
    click(END - 0.3, 0.4, 0.05)                                           # the thumb-turn starts to move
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
