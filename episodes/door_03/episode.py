"""Would You Open The Door? — Part 3: "Two Shadows" (POV, cinematic 2.5D).

Recap: two Jaydens knew the answer, and one of them is outside your door. You lie flat and look under the door:
Jayden's white sneakers, shaking... and right behind them a second pair of feet, bare, gray, far too long. Your phone
lights up, Jayden's number: "is it still there?" Before you can type, it answers itself: "yes. it's standing behind
you." You spin around: the room is empty. But in the polished steel of the kiln the room isn't empty -- something tall
stands right behind you, close enough to touch. Jayden at the window: "I can see it from here! Open the door. NOW!"
Would you open the door?

Usage (from the repo root, after tools/setup.sh):
  python3 episodes/door_03/episode.py stills      # QA frames -> out/stills
  python3 episodes/door_03/episode.py video       # full render + audio mix -> out/final.mp4

All lines are the narrator (Callum). Line 12 is the voice through the door (muffled + small room echo).
Lines 6 and 8 are texts read out. New sets: engine/door_sets.py under_door, kiln_mirror (+ _gray_figure).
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
TEXT = ["Two Jaydens knew the answer... and one of them is outside your door.",
        "You lie flat on the cold floor and look under the door.",
        "Jayden's white sneakers. Shaking.",
        "And right behind them... a second pair of feet.",
        "Bare. Gray. Way too long.",
        "Your phone lights up. Jayden's number.",
        '"Is it still there?"',
        "Before you can type a thing... it answers itself.",
        '"Yes. It\'s standing behind you."',
        "You spin around. The room is empty.",
        "But in the shiny steel of the kiln... the room isn't empty.",
        "Something tall is standing right behind you. Close enough to touch.",
        '"I can see it from here! Open the door. NOW!"',
        "Would you open the door?"]
DOOR_VOICE = (12,)
EP = Episode(TEXT, DURS, gaps={0: 0.25, 1: 0.2, 2: 0.2, 3: 0.3, 4: 0.35, 5: 0.2, 6: 0.6, 7: 0.25, 8: 0.6,
                               9: 0.35, 10: 0.3, 11: 0.35, 12: 0.4})
EP.end += 1.4; EP.dur += 1.4          # hold on the hand on the lock before the end card
S, DURS, END, DUR = EP.S, EP.durs, EP.end, EP.dur
cine = Cine()

RECAP_CUT = S[0] + 2.4                # split screen -> the door with feet under it
SECOND_T = S[3] + 1.25                # the gray feet fade in ("...a second pair of feet")
BUZZ_T = S[5] + 0.45
REPLY_T = S[7] + DURS[7] - 0.25       # the self-answer lands ("it answers itself")
SPIN_T = S[9] + 0.05
MIRROR_CUT = S[10] + 1.7              # room -> the kiln's steel
BANG = [S[12] + 0.1, S[12] + 0.45, S[12] + 2.2, S[12] + 2.5]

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

def flash(ctx, lt, a=0.25, d=0.12):
    if 0 <= lt < d:
        setc(ctx, '#FFFFFF', a * (1 - lt / d)); ctx.rectangle(0, 0, W, H); ctx.fill()

THREAD = [('stamp', 'Today 10:19 AM'),
          ('msg', "they locked us in the nurse's office. u ok?", False, 0.0),
          ('stamp', 'Today 10:21 AM'),
          ('msg', 'dont open it. whatever sounds like me. dont.', False, 0.0),
          ('msg', 'what fell in the lake at my birthday', True, 0.0),
          ('msg', 'my phone. u laughed for like an hour', False, 0.0)]
ASK = 'is it still there?'
SELF = "yes. it's standing behind you."

# ---------------------------------------------------------------- scenes
def sc_recap(ctx, t):
    lt = t - S[0]
    if t < RECAP_CUT:
        u = ease(prog(lt, 0, RECAP_CUT - S[0]))
        ctx.save(); ctx.rectangle(0, 0, W / 2 - 4, H); ctx.clip()
        ctx.translate(-270, 0)
        ctx.save(); camera(ctx, 1.0 + 0.08 * u, 540, 900)
        jayden_window(ctx, t, cry=0.7, look=(0.0, 0.0), sway=0.6)
        ctx.restore(); ctx.restore()
        ctx.save(); ctx.rectangle(W / 2 + 4, 0, W / 2, H); ctx.clip()
        ctx.translate(W / 2 + 4 - 110, 20); ctx.scale(0.92, 0.92)
        phone_thread(ctx, t, 'Jayden', THREAD, clock='10:22', scroll=0, highlight=(5,))
        ctx.restore()
        setc(ctx, '#000000'); ctx.rectangle(W / 2 - 4, 0, 8, H); ctx.fill()
        vignette_dark(ctx, 0.6)
        flash(ctx, lt, 0.35, 0.12)
        return
    lc = t - RECAP_CUT
    ctx.save(); camera(ctx, 1.05 + 0.1 * ease(prog(lc, 0, S[1] - RECAP_CUT)), 540, 1100)
    art_door(ctx, t, dark=1.0, sil=1.0, hoodie=0.8, feet=1.0, turn=1.0, sil_x=-10)
    ctx.restore()
    vignette_dark(ctx, 0.7)

def sc_lie(ctx, t):
    lt = t - S[1]
    u = ease(prog(lt, 0.2, S[2] - S[1]))
    ctx.save(); camera(ctx, lerp(1.05, 2.9, u), lerp(540, 540, u), lerp(1100, 1690, u), rot=-0.25 * u)
    art_door(ctx, t, dark=1.0, sil=1.0, hoodie=0.8, feet=1.0, turn=1.0, sil_x=-10)
    ctx.restore()
    vignette_dark(ctx, 0.75 + 0.15 * u)

def sc_sneakers(ctx, t):
    lt = t - S[2]
    ctx.save(); camera(ctx, 1.0 + 0.08 * ease(prog(lt, 0, DURS[2] + 0.2)), 540, 1010)
    under_door(ctx, t, jay=1.0, shake=1.0 if lt > 1.4 else 0.3)
    ctx.restore()
    vignette_dark(ctx, 0.7)
    flash(ctx, lt, 0.2, 0.1)

def sc_second(ctx, t):
    lt = t - S[3]
    u = ease(prog(t, SECOND_T, SECOND_T + 1.6))
    ctx.save(); camera(ctx, lerp(1.08, 1.45, u), lerp(540, 545, u), lerp(1010, 980, u))
    under_door(ctx, t, jay=1.0, second=prog(t, SECOND_T, SECOND_T + 0.9), shake=1.0)
    ctx.restore()
    vignette_dark(ctx, 0.7)

def sc_gray(ctx, t):
    lt = t - S[4]
    ctx.save(); camera(ctx, 2.3 + 0.35 * ease(prog(lt, 0, S[5] - S[4])), 540, 960)
    under_door(ctx, t, jay=1.0, second=1.0, shake=1.0, curl=prog(lt, 0.3, 1.5))
    ctx.restore()
    vignette_dark(ctx, 0.8)
    flash(ctx, lt, 0.3, 0.1)

def sc_buzz(ctx, t):
    lt = t - S[5]
    k = prog(t, BUZZ_T, BUZZ_T + 0.1) * (1 - prog(t, BUZZ_T + 0.1, BUZZ_T + 0.6))
    ctx.save(); camera(ctx, 1.0 + 0.05 * ease(prog(lt, 0, DURS[5])), W / 2, 960, *shake_offset(t, 3 * k))
    phone_lock(ctx, t, time_str='10:24', date_str='Monday, December 7',
               notes=[(BUZZ_T, 'Jayden', 'now', ASK)], wake=ease(prog(lt, 0.0, 0.4)))
    ctx.restore()

def thread_items(reply_at):
    return THREAD + [('stamp', 'Today 10:24 AM'), ('msg', ASK, False, 0.0), ('msg', SELF, False, reply_at, True)]

def sc_ask(ctx, t):
    lt = t - S[6]
    ctx.save(); camera(ctx, 1.0 + 0.08 * ease(prog(lt, 0, S[7] - S[6])), W / 2, 1050)
    phone_thread(ctx, t, 'Jayden', thread_items(REPLY_T), clock='10:24', scroll=-420, highlight=(7,) if lt > 0.3 else ())
    ctx.restore()

def sc_self(ctx, t):
    lt = t - S[7]
    typing = prog(lt, 0.3, 1.1) * (1 - prog(t, REPLY_T - 1.5, REPLY_T - 1.3))
    kb = ease(prog(lt, 0.0, 0.3)) * (1 - ease(prog(t, REPLY_T - 1.4, REPLY_T - 1.1)))
    ctx.save(); camera(ctx, 1.0, W / 2, 960)
    phone_thread(ctx, t, 'Jayden', thread_items(REPLY_T), clock='10:24', scroll=lerp(-420, -720, kb) - 170 * ease(prog(t, REPLY_T, REPLY_T + 0.3)),
                 typing_text='wait' if t < REPLY_T - 1.4 else '', typed=typing, keyboard=kb)
    ctx.restore()

def sc_reply(ctx, t):
    lt = t - S[8]
    k = amt(t, [S[8] + 0.05], 0.5)
    ctx.save(); camera(ctx, 1.0 + 0.22 * ease(prog(lt, 0, S[9] - S[8])), W / 2, 1300, *shake_offset(t, 6 * k))
    phone_thread(ctx, t, 'Jayden', thread_items(0.0), clock='10:24', scroll=-590, highlight=(8,))
    ctx.restore()
    red_pulse(ctx, t, 0.1, 1.4)

def sc_spin(ctx, t):
    lt = t - SPIN_T
    u = ease_out(prog(lt, 0, 0.45))
    dx = (1 - u) * 1400
    ctx.save(); camera(ctx, 1.4 + 0.05 * ease(prog(lt, 0.4, DURS[9])), 720, 1150, dx, 0)
    art_room(ctx, t, dark=1.0)
    ctx.restore()
    if u < 1:                                                             # whip-pan streaks
        setc(ctx, '#000000', 0.6 * (1 - u)); ctx.rectangle(0, 0, W, H); ctx.fill()
        setc(ctx, '#9FC4D8', 0.08 * (1 - u))
        for k in range(18):
            ctx.rectangle(0, (k * 131) % H, W, 6); ctx.fill()
    vignette_dark(ctx, 0.7)

def sc_kiln(ctx, t):
    lt = t - S[10]
    if t < MIRROR_CUT:
        ctx.save(); camera(ctx, lerp(1.45, 2.6, ease(prog(lt, 0, MIRROR_CUT - S[10]))), lerp(720, 925, ease(prog(lt, 0, MIRROR_CUT - S[10]))), lerp(1150, 1470, ease(prog(lt, 0, MIRROR_CUT - S[10]))))
        art_room(ctx, t, dark=1.0)
        ctx.restore()
        vignette_dark(ctx, 0.8)
        return
    lc = t - MIRROR_CUT
    ctx.save(); camera(ctx, 1.0 + 0.06 * ease(prog(lc, 0, S[11] - MIRROR_CUT)), 540, 960)
    kiln_mirror(ctx, t, fig=prog(lc, 0.5, 2.6))
    ctx.restore()
    vignette_dark(ctx, 0.75)
    flash(ctx, lc, 0.2, 0.1)

def sc_touch(ctx, t):
    lt = t - S[11]
    ctx.save(); camera(ctx, 1.06 + 0.3 * ease(prog(lt, 0, S[12] - S[11])), 500, 1050)
    kiln_mirror(ctx, t, fig=1.0, reach=prog(lt, 0.6, DURS[11]))
    ctx.restore()
    vignette_dark(ctx, 0.8)

def sc_jayden(ctx, t):
    lt = t - S[12]
    k = amt(t, BANG, 0.25)
    ctx.save(); camera(ctx, 1.1 + 0.15 * ease(prog(lt, 0, S[13] - S[12])), 540, 880, *shake_offset(t, 10 * k))
    jayden_window(ctx, t, cry=0.5, red=1.0, lean=1.0, talk=1.0 if lt < DURS[12] - 0.2 else 0.0,
                  look=(-0.35, 0.25), fog=0.2)
    ctx.restore()
    red_pulse(ctx, t, 0.14, 1.4)
    vignette_dark(ctx, 0.7)
    flash(ctx, lt, 0.3, 0.1)

def sc_final(ctx, t):
    lt = t - S[13]
    ctx.save(); camera(ctx, 1.12 + 0.35 * ease(prog(lt, 0, END - S[13])), 560, 820)
    deadbolt_close(ctx, t, turn=1.0 - 0.2 * ease(prog(t, END - 1.1, END - 0.2)), hand=1.0, tremble=1.0, dark=1.0, red=1.0)
    ctx.restore()
    # a tall shadow from behind you slides over the door
    u = ease(prog(lt, 0.2, END - S[13]))
    g = cairo.LinearGradient(lerp(-600, 300, u), 0, lerp(-100, 800, u), 0)
    g.add_color_stop_rgba(0, 0, 0, 0, 0.75 * u); g.add_color_stop_rgba(1, 0, 0, 0, 0.0)
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()
    red_pulse(ctx, t, 0.14, 1.6)
    vignette_dark(ctx, 0.8)

def sc_end(ctx, t):
    end_card(ctx, EP, t, 'PART 4?', 'WOULD YOU OPEN THE DOOR?')

TIMELINE = [
    (0, S[1], sc_recap, 1500),
    (S[1], S[2], sc_lie, 1500),
    (S[2], S[3], sc_sneakers, 1500),
    (S[3], S[4], sc_second, 1500),
    (S[4], S[5], sc_gray, 1500),
    (S[5], S[6], sc_buzz, 1790),
    (S[6], S[7], sc_ask, 1790),
    (S[7], S[8], sc_self, 300),
    (S[8], S[9], sc_reply, 1790),
    (S[9], S[10], sc_spin, 1500),
    (S[10], S[11], sc_kiln, 1560),
    (S[11], S[12], sc_touch, 1600),
    (S[12], S[13], sc_jayden, 1600),
    (S[13], END, sc_final, 1560),
    (END, DUR + 1, sc_end, None),
]

# ---------------------------------------------------------------- audio
def door_filter(x):
    """a voice through a closed door: muffled, a little room echo"""
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X[f > 1800] *= 0.22; X[f < 120] *= 0.3
    y = np.fft.irfft(X, len(x))
    out = np.zeros(len(y) + int(0.25 * SR))
    for d, g in ((0.0, 1.0), (0.035, 0.35), (0.08, 0.2), (0.15, 0.1)):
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
    rng = np.random.default_rng(13)
    def click(t0, g=0.3, d=0.05):
        t = tr.t(d); tr.add(t0, rng.standard_normal(len(t)) * np.exp(-t * 120), g)
    def buzz(t0, g=0.25):
        t = tr.t(0.35); tr.add(t0, np.sin(2 * np.pi * 150 * t) * (np.sin(2 * np.pi * 18 * t) > 0) * np.exp(-t * 3), g)
    def whoosh(t0, d=0.45, g=0.3):
        t = tr.t(d); tr.add(t0, tr.lowpass(rng.standard_normal(len(t)), 12) * np.sin(np.pi * t / d), g)
    tr.drone(0.0, DUR, 0.09)
    tr.stinger(0.15, 0.5)
    tr.heartbeat(0.2, S[2], bpm=105, gain=0.35)
    # lying down: cloth rustle
    whoosh(S[1] + 0.3, 0.9, 0.12)
    tr.stinger(S[2] - 0.05, 0.45)
    # sneakers shuffling, then the second pair: a slow wet-less creak of toes on tile
    for k in range(4):
        click(S[2] + 1.5 + k * 0.32, 0.05, 0.03)
    tr.stinger(SECOND_T - 0.05, 0.7)
    t = tr.t(DURS[4]); tr.add(S[4], np.sin(2 * np.pi * 70 * t) * 0.6 * np.minimum(1, t / 1.0), 0.12)   # low dread tone
    tr.heartbeat(S[3], S[6] - S[3], bpm=125, gain=0.45)
    # the phone
    buzz(BUZZ_T); buzz(BUZZ_T + 0.45, 0.18)
    for k in range(4):
        click(S[7] + 0.35 + k * 0.18, 0.06, 0.02)
    click(REPLY_T, 0.22, 0.03)
    tr.stinger(S[8] + 0.05, 0.75)
    # spin around
    whoosh(SPIN_T, 0.45, 0.4)
    tr.heartbeat(S[9] + 0.4, S[10] - S[9], bpm=140, gain=0.5)
    # the kiln's reflection
    tr.stinger(MIRROR_CUT - 0.05, 0.6)
    t = tr.t(S[12] - MIRROR_CUT)
    tr.add(MIRROR_CUT, np.sin(2 * np.pi * 2400 * t) * 0.05 * np.minimum(1, t / 2.0), 0.25)   # thin rising ring
    tr.heartbeat(S[11], S[12] - S[11], bpm=150, gain=0.55)
    # Jayden pounding on the glass
    for b in BANG:
        tr.knock(b, 1.0)
    tr.heartbeat(S[13], END - S[13], bpm=160, gain=0.55)
    click(END - 0.3, 0.4, 0.05)                                             # the thumb-turn starts to move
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
