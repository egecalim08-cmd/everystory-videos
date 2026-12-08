"""Would You Open The Door? — Part 8 (FINAL): "Until Sunrise" (POV, cinematic 2.5D). The series finale.

Recap (clarity rule): something wearing your face is outside your bedroom door, and it wants in. You don't open it;
you text Jayden: "it can't open doors. just don't let it in until sunrise." It tries Mom's voice ("Sweetie, it's Mom.
Open the door."), then Jayden's, then yours. A note slides under the door, pushed by long gray fingertips: "please".
You don't move, you watch the clock (3:41 ... 6:31). The sun comes up, the knocking stops. You open the door: the
hallway is empty, but gray bare footprints go down the runner, down the stairs, out the open front door, across the
frosty lawn and the street, up the path of the neighbors' blue house. Their little boy opens the door, smiles, waves
and lets someone in (your red hoodie, from behind, bare gray feet). Would you warn them? End card: THE END.

Usage (from the repo root, after tools/setup.sh):
  python3 episodes/door_08/episode.py stills      # QA frames -> out/stills
  python3 episodes/door_08/episode.py video       # full render + audio mix -> out/final.mp4

All lines are the narrator (Callum). Line 2 is Jayden's text read out; line 4 is the thing whispering in Mom's voice
through the bedroom door (muffled).
New sets (engine/door_sets.py, Part 8 additions): note_under_door, upstairs_hall, stairs_down, street_view,
neighbor_door (+ _copy_back, _footprint, _handwriting); bedroom(dawn=) for the sunrise.
"""
import json, math, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'engine'))
import numpy as np
import cairo
from engine import *
from lock_sets import phone_thread
from door_sets import *
from cine import Episode, Cine, end_card, render_stills, render_video, load_audio, mix_audio, mux
from sfx import Track, SR

OUT = HERE / 'out'
DURS = json.load(open(HERE / 'vo' / 'durs.json'))
TEXT = ["Something wearing your face is outside your bedroom door. And it wants in.",
        "You don't open it. You text Jayden.",
        '"it can\'t open doors. just don\'t let it in until sunrise."',
        "So it tries Mom's voice.",
        '"Sweetie, it\'s Mom. Open the door."',
        "Then Jayden's. Then yours.",
        "Then a note slides under the door.",
        'One word... "please."',
        "You don't move. You just watch the clock.",
        "The sun comes up. The knocking stops.",
        "You open the door. The hallway is empty.",
        "But gray, bare footprints go down the stairs... and out the front door.",
        "Across the street. To the neighbors' house.",
        "Their little boy opens the door. He smiles... and lets someone in.",
        "Would you warn them?"]
DOOR_VOICE = (4,)
EP = Episode(TEXT, DURS, gaps={0: 0.25, 1: 0.15, 2: 1.1, 3: 0.1, 4: 0.45, 5: 0.3, 6: 0.1, 7: 0.8, 8: 0.5,
                               9: 0.45, 10: 0.3, 11: 0.15, 12: 0.2, 13: 0.45})
EP.end += 1.4; EP.dur += 1.4          # hold on the closing door before the end card
S, DURS, END, DUR = EP.S, EP.durs, EP.end, EP.dur
cine = Cine()

R1 = S[0] + 2.75                       # "...And it wants in." -> close on the door
SENT = S[1] + 1.55                     # your text appears
REPLY1, REPLY2 = S[2] + 0.05, S[2] + 1.75
KNOCKS0 = [0.5, 0.85, 1.2]             # recap knocks (absolute seconds)
JAY_T, YOU_T = S[5], S[5] + 1.2        # voice tags
SLIDE = (S[6] + 0.45, S[6] + 2.2)      # the note slides out
CLOCK_CUT = S[8] + 1.7                 # wide bedroom -> close on the clock
CLOCKS = [(S[8], '3:41'), (S[8] + 0.9, '4:27'), (CLOCK_CUT, '5:12'), (CLOCK_CUT + 0.8, '5:58'), (CLOCK_CUT + 1.5, '6:31')]
LAST_KNOCK = S[9] + 0.25
STOP_T = S[9] + 1.75                   # "The knocking stops."
OPEN = (S[10] + 0.15, S[10] + 1.5)
STAIRS_CUT = S[11] + 2.55              # "...down the stairs" -> stairs_down
KID = S[13]
KNOCK_CLOCK = [S[8] + 0.35, S[8] + 0.6, S[8] + 1.25, CLOCK_CUT + 0.4, CLOCK_CUT + 1.15, LAST_KNOCK]


def amt(t, times, d=0.3):
    a = 0.0
    for k in times:
        if 0 <= t - k < d:
            a = max(a, 1 - (t - k) / d)
    return a


def clock_at(t):
    c = CLOCKS[0][1]
    for k, s in CLOCKS:
        if t >= k:
            c = s
    return c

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
    k = amt(t, KNOCKS0, 0.3)
    if t < R1:                                         # from your bed: the door, two shadows in the light under it
        u = ease(prog(lt, 0, R1 - S[0]))
        ctx.save(); camera(ctx, lerp(1.0, 1.25, u), lerp(540, 700, u), 1050, *shake_offset(t, 5 * k))
        bedroom(ctx, t, night=1.0, knock=k, feet=1.0, hall=1.0, clock='3:06')
        ctx.restore()
        red_pulse(ctx, t, 0.1, 1.2)
        vignette_dark(ctx, 0.65)
        time_tag(ctx, '3:06 AM', ease(prog(lt, 0.1, 0.35)), y=200)
        flash(ctx, lt, 0.3, 0.12)
        return
    lc = t - R1                                        # "And it wants in." the knob, the feet
    ctx.save(); camera(ctx, 1.05 + 0.1 * ease(prog(lc, 0, S[1] - R1)), 600, 1150, *shake_offset(t, 3 * amt(t, [R1 + 0.3], 0.3)))
    bedroom_door_close(ctx, t, knock=amt(t, [R1 + 0.3], 0.3), feet=1.0, breath=1.0)
    ctx.restore()
    red_pulse(ctx, t, 0.14, 1.4)
    vignette_dark(ctx, 0.7)
    flash(ctx, lc, 0.3, 0.1)

def sc_text(ctx, t):
    lt = t - S[1]
    items = [('stamp', 'Today 3:06 AM'),
             ('msg', 'its outside my door. it sounds like ME', True, SENT),
             ('receipt', 'Read 3:06 AM', SENT + 0.5),
             ('msg', "it can't open doors", False, REPLY1, True),
             ('msg', "just don't let it in until sunrise", False, REPLY2, True)]
    hl = (4, 5) if t > REPLY2 + 0.6 else ()
    typing = 'its outside my door. it sounds like ME'
    typed = prog(t, S[1] + 0.2, SENT - 0.1) if t < SENT else 0.0
    ctx.save(); camera(ctx, 1.0 + 0.06 * ease(prog(lt, 0, S[3] - S[1])), W / 2, 930)
    phone_thread(ctx, t, 'Jayden', items, typing_text=typing if t < SENT else '', typed=typed, clock='3:06',
                 highlight=hl, keyboard=1.0 - ease(prog(t, SENT, SENT + 0.3)))
    ctx.restore()

def sc_mom(ctx, t):
    lt = t - S[3]
    u = ease(prog(lt, 0, S[5] - S[3]))
    ctx.save(); camera(ctx, lerp(1.0, 1.18, u), 560, lerp(1200, 1350, u))
    bedroom_door_close(ctx, t, feet=1.0, breath=1.0)
    ctx.restore()
    warm(ctx, 0.04)
    red_pulse(ctx, t, 0.06 + 0.06 * prog(t, S[4], S[4] + 0.5), 1.1)
    vignette_dark(ctx, 0.72)
    time_tag(ctx, "MOM'S VOICE", ease(prog(t, S[4] - 0.25, S[4] + 0.05)), y=210)
    flash(ctx, lt, 0.2, 0.1)

def sc_voices(ctx, t):
    lt = t - S[5]
    second = t >= YOU_T
    lc = t - (YOU_T if second else JAY_T)
    zoom = 1.35 if not second else 1.7
    ctx.save(); camera(ctx, zoom + 0.08 * lc, 560 if not second else 640, 1380 if not second else 1500)
    bedroom_door_close(ctx, t, feet=1.0, breath=1.0, knock=0.5 * amt(t, [JAY_T + 0.2, YOU_T + 0.2], 0.3))
    ctx.restore()
    red_pulse(ctx, t, 0.12 if not second else 0.2, 1.4)
    vignette_dark(ctx, 0.75)
    time_tag(ctx, "JAYDEN'S VOICE" if not second else 'YOUR VOICE', 1.0, y=210)
    flash(ctx, lc, 0.3, 0.1)

def sc_note(ctx, t):
    lt = t - S[6]
    sl = prog(t, *SLIDE)
    fing = prog(t, SLIDE[0] - 0.1, SLIDE[0] + 0.3) * (1 - prog(t, SLIDE[1] - 0.15, SLIDE[1] + 0.35))
    if t < S[7]:
        ctx.save(); camera(ctx, 1.0 + 0.04 * ease(prog(lt, 0, S[7] - S[6])), 540, 1150)
        note_under_door(ctx, t, slide=sl, fingers=fing, feet=1.0)
        ctx.restore()
        vignette_dark(ctx, 0.5)
        flash(ctx, lt, 0.2, 0.1)
        return
    lc = t - S[7]                                      # push into the word
    u = ease(prog(lc, 0, 1.0))
    ctx.save(); camera(ctx, lerp(1.05, 1.7, u), 540, lerp(1200, 1430, u))
    note_under_door(ctx, t, slide=1.0, fingers=0.0, feet=1.0)
    ctx.restore()
    red_pulse(ctx, t, 0.08 * u, 1.0)
    vignette_dark(ctx, 0.55)

def sc_clock(ctx, t):
    lt = t - S[8]
    k = amt(t, KNOCK_CLOCK, 0.28)
    nt = lerp(1.0, 0.75, prog(t, S[8], S[9]))
    if t < CLOCK_CUT:                                  # you, in bed, staring at the door
        ctx.save(); camera(ctx, 1.0 + 0.04 * lt, 540, 1000, *shake_offset(t, 4 * k))
        bedroom(ctx, t, night=nt, knock=k, feet=1.0, hall=1.0, clock=clock_at(t))
        ctx.restore()
        vignette_dark(ctx, 0.65)
        flash(ctx, lt, 0.2, 0.1)
        for tk, _ in CLOCKS[1:2]:
            flash(ctx, t - tk, 0.25, 0.1)
        return
    lc = t - CLOCK_CUT                                 # the clock, minutes jumping
    ctx.save(); camera(ctx, 3.2 + 0.1 * lc, 125, 1225, *shake_offset(t, 3 * k))
    bedroom(ctx, t, night=nt, knock=k, feet=1.0, hall=1.0, clock=clock_at(t))
    ctx.restore()
    vignette_dark(ctx, 0.6)
    for tk, _ in CLOCKS[2:]:
        flash(ctx, t - tk, 0.25, 0.1)

def sc_sun(ctx, t):
    lt = t - S[9]
    d = ease(prog(lt, 0.0, 1.6))
    k = amt(t, [LAST_KNOCK], 0.3)
    f = 1 - ease(prog(t, STOP_T - 0.3, STOP_T + 0.4))
    ctx.save(); camera(ctx, 1.0 + 0.05 * ease(prog(lt, 0, S[10] - S[9])), 540, 1000, *shake_offset(t, 4 * k))
    bedroom(ctx, t, night=lerp(0.7, 0.12, d), knock=k, feet=f, hall=f, clock='6:47' if t > STOP_T else '6:31', dawn=d)
    ctx.restore()
    vignette_dark(ctx, 0.45)
    flash(ctx, lt, 0.25, 0.12, '#FFE6C0')

def sc_open(ctx, t):
    lt = t - S[10]
    ctx.save(); camera(ctx, 1.0 + 0.04 * ease(prog(lt, 0, S[11] - S[10])), 540, 1000)
    upstairs_hall(ctx, t, open_=prog(t, *OPEN), prints=0.0)
    ctx.restore()
    vignette_dark(ctx, 0.4)
    flash(ctx, lt, 0.2, 0.1, '#FFE6C0')

def sc_prints(ctx, t):
    lt = t - S[11]
    if t < STAIRS_CUT:                                 # look down at the prints, follow them to the stairs
        u = ease(prog(lt, 0, STAIRS_CUT - S[11]))
        ctx.save(); camera(ctx, 1.0 + 0.05 * u, 540, 1000)
        upstairs_hall(ctx, t, open_=1.0, prints=ease(prog(lt, 0.0, 0.5)), cam_z=lerp(0.0, 2.6, u), look_down=lerp(0.35, 0.15, u))
        ctx.restore()
        vignette_dark(ctx, 0.45)
        flash(ctx, lt, 0.2, 0.1)
        return
    lc = t - STAIRS_CUT                                # down the stairs, out the open front door
    ctx.save(); camera(ctx, 1.0 + 0.18 * ease(prog(lc, 0, S[12] - STAIRS_CUT)), 540, lerp(1150, 980, ease(prog(lc, 0, 2.5))))
    stairs_down(ctx, t, prints=1.0, door=1.0)
    ctx.restore()
    vignette_dark(ctx, 0.4)
    flash(ctx, lc, 0.25, 0.1, '#FFE6C0')

def sc_street(ctx, t):
    lt = t - S[12]
    u = ease(prog(lt, 0, KID - S[12]))
    ctx.save(); camera(ctx, lerp(1.0, 1.9, u), 540, lerp(1350, 960, u))
    street_view(ctx, t, prints=1.0)
    ctx.restore()
    vignette_dark(ctx, 0.4)
    flash(ctx, lt, 0.25, 0.12, '#FFE6C0')

def sc_neighbor(ctx, t):
    lt = t - KID
    op = prog(t, KID + 0.2, KID + 1.3)
    sm = ease(prog(t, KID + 1.4, KID + 2.0))
    wv = prog(t, KID + 2.3, KID + 2.7) * (1 - prog(t, KID + 4.6, KID + 5.0))
    st = prog(t, KID + 2.6, KID + 5.6)
    cl = prog(t, S[14] + 0.6, END - 0.2)
    ctx.save(); camera(ctx, 1.0 + 0.08 * ease(prog(lt, 0, END - KID)), 540, 1050)
    neighbor_door(ctx, t, open_=op, smile=sm, wave=wv, step=st, close=cl)
    ctx.restore()
    warm(ctx, 0.04)
    if cl > 0:
        red_pulse(ctx, t, 0.1 * cl, 1.1)
    vignette_dark(ctx, 0.45)
    flash(ctx, lt, 0.25, 0.12, '#FFE6C0')

def sc_end(ctx, t):
    end_card(ctx, EP, t, 'THE END', 'WOULD YOU OPEN THE DOOR?')

TIMELINE = [
    (0, S[1], sc_recap, 1440),
    (S[1], S[3], sc_text, 1790),
    (S[3], S[5], sc_mom, 1440),
    (S[5], S[6], sc_voices, 1440),
    (S[6], S[8], sc_note, 1720),
    (S[8], S[9], sc_clock, 1440),
    (S[9], S[10], sc_sun, 1440),
    (S[10], S[11], sc_open, 1500),
    (S[11], S[12], sc_prints, 1500),
    (S[12], KID, sc_street, 1500),
    (KID, END, sc_neighbor, 1720),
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
    rng = np.random.default_rng(23)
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
    def paper(t0, d, g=0.12):
        n = rng.standard_normal(int(d * SR)); env = np.abs(np.sin(np.linspace(0, 9 * np.pi, len(n)))) ** 2
        tr.add(t0, tr.lowpass(n, 3) * env, g)
    # night: the thing at the door
    tr.drone(0.0, S[9] + 1.8, 0.1)
    tr.stinger(0.12, 0.6)
    for b in KNOCKS0:
        tr.knock(b, 1.0)
    tr.heartbeat(0.3, S[1], bpm=110, gain=0.32)
    tr.stinger(R1 + 0.05, 0.5)
    tr.knock(R1 + 0.3, 0.8)
    # phone
    for k in range(18):
        click(S[1] + 0.25 + k * 0.07, 0.05, 0.01)                         # typing
    whoosh(SENT, 0.25, 0.2)
    buzz(REPLY1); buzz(REPLY2, 0.2)
    tr.stinger(REPLY2 + 0.6, 0.4)
    # the voices
    tr.stinger(S[4] - 0.1, 0.45)
    tr.heartbeat(S[3], S[6] - S[3], bpm=100, gain=0.35)
    tr.knock(JAY_T + 0.2, 0.5); tr.knock(YOU_T + 0.2, 0.6)
    tr.stinger(YOU_T, 0.55)
    # the note
    tr.buf[int((S[6] - 0.02) * SR):int((S[6] + 0.3) * SR)] *= 0.3
    paper(SLIDE[0], SLIDE[1] - SLIDE[0], 0.14)
    tr.stinger(S[7] + 0.05, 0.6)
    # the clock: knocks keep coming, the ticking
    for k in range(int((S[9] - S[8]) / 0.5)):
        click(S[8] + 0.1 + k * 0.5, 0.05, 0.02)
    for b in KNOCK_CLOCK:
        tr.knock(b, 0.75)
    for tk, _ in CLOCKS[1:]:
        whoosh(tk - 0.05, 0.25, 0.18)
    # sunrise: everything stops
    a_, b_ = int((STOP_T + 0.1) * SR), int((STOP_T + 0.5) * SR)
    tr.buf[a_:b_] *= np.linspace(1, 0.15, b_ - a_)
    tr.buf[b_:int(S[10] * SR)] *= 0.15
    pad(S[9] + 0.4, S[11] - S[9], 0.05, 196.0)
    birds(S[9] + 1.0, S[13] - S[9] - 1.0, 0.045)
    click(OPEN[0], 0.2, 0.04)                                             # the latch
    whoosh(OPEN[0] + 0.1, 0.8, 0.12)
    # the trail
    tr.stinger(S[11] + 0.1, 0.45)
    tr.drone(S[11], DUR - S[11], 0.07)
    tr.steps(STAIRS_CUT, 1.6, every=0.4, gain=0.1)
    tr.stinger(S[12] + 0.1, 0.45)
    # the neighbors
    click(KID + 0.25, 0.15, 0.03)
    whoosh(KID + 0.3, 0.6, 0.1)
    tr.steps(KID + 2.6, 3.0, every=0.6, gain=0.12)
    tr.stinger(KID + 2.6, 0.5)
    tr.heartbeat(KID + 1.5, END - KID - 1.5, bpm=95, gain=0.3)
    click(END - 0.25, 0.3, 0.05)                                          # the door shuts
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
