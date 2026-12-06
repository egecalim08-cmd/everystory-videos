"""Would You Open The Door? — Part 6: "Lockdown Lifted" (POV, cinematic 2.5D). Mini-season finale; the series stays open.

Recap: four kids in the nurse's office, only three came in. The speaker crackles: "The lockdown is over. Police are in
the building." Three heavy knocks: "Police. You're safe now. Open up." Nobody moves. The hooded kid in the corner
stands up and walks to the door; his gray hand turns the lock. Jayden: "Don't let it—" The door swings open: sunlight,
real police, parents crying. You're safe; you walk out with Jayden. In the parking lot you look back at the nurse's
window: someone is sitting behind the glass, alone, not blinking. It's you. A text from your own number: "thanks for
opening the door". Would you open the door?  End card: SEASON 2?

Usage (from the repo root, after tools/setup.sh):
  python3 episodes/door_06/episode.py stills      # QA frames -> out/stills
  python3 episodes/door_06/episode.py video       # full render + audio mix -> out/final.mp4

All lines are the narrator (Callum). Line 2 is the intercom (radio filter); line 4 is the officer through the door
(muffled); line 8 is Jayden shouting (cut off); line 15 is a text read out.
New sets (engine/door_sets.py, Part 6 additions): door_unit(sil_kind='police'), deadbolt_close(who='corner', lever=),
nurse_office(police=, stand=, walk=, jay_look=), door_daylight, school_front, nurse_window_out.
"""
import json, math, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'engine'))
import numpy as np
import cairo
from engine import *
from lock_sets import phone_lock, phone_thread, intercom_close
from door_sets import *
from cine import Episode, Cine, end_card, render_stills, render_video, load_audio, radio_filter, mix_audio, mux
from sfx import Track, SR

OUT = HERE / 'out'
DURS = json.load(open(HERE / 'vo' / 'durs.json'))
TEXT = ["Four kids in the nurse's office. Only three came in.",
        "Then the speaker crackles.",
        '"The lockdown is over. Police are in the building."',
        "Three heavy knocks.",
        '"Police. You\'re safe now. Open up."',
        "Nobody moves.",
        "Then the kid in the corner stands up... and walks to the door.",
        "His gray hand reaches for the handle.",
        '"Don\'t let it—"',
        "The door swings open. Sunlight. Real police. Parents crying.",
        "You're safe. You walk out with Jayden.",
        "In the parking lot, you look back at the nurse's window.",
        "Someone is sitting behind the glass. Alone. Not blinking.",
        "It's you.",
        "Your phone buzzes. A text... from your own number.",
        '"thanks for opening the door"',
        "Would you open the door?"]
RADIO = (2,)
DOOR_VOICE = (4,)
EP = Episode(TEXT, DURS, gaps={0: 0.25, 1: 0.1, 2: 0.35, 3: 0.12, 4: 0.45, 5: 0.5, 6: 0.2, 7: 0.1, 8: 0.02,
                               9: 0.3, 10: 0.3, 11: 0.3, 12: 0.45, 13: 0.45, 14: 0.15, 15: 0.7})
EP.end += 1.6; EP.dur += 1.6          # hold on the copy's hand on the glass before the end card
S, DURS, END, DUR = EP.S, EP.durs, EP.end, EP.dur
cine = Cine()

R1 = S[0] + 2.15                      # recap: the count -> the corner kid's eyes
KNOCKS = [S[3] + 0.15, S[3] + 0.6, S[3] + 1.05]
COP_T = S[3] + 0.05                   # the officer's shape at the glass
STAND = (S[6] + 1.0, S[6] + 2.1)      # he rises
WALK = (S[6] + 2.4, S[7])             # he walks toward the door behind you
HAND = (S[7] + 0.1, S[7] + 0.9)       # the gray hand comes into frame
UNLOCK = (S[7] + 1.5, S[7] + 2.2)     # the thumb-turn turns: unlocked
LEVER = (S[8] + 0.6, S[8] + 1.1)
OPEN = (S[9] + 0.0, S[9] + 1.3)       # the door swings open
LOOKBACK = S[11] + 1.1                # whip round to the school
GONE = (S[12] - 0.2, S[12] + 1.6)     # the glare slides off the glass
YOU_T = S[13] + 0.05                  # "It's you": the face clear
BUZZ_T = S[14] + 0.3
PALM = (S[16] + 0.2, S[16] + 1.6)
ME = 'Me'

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

def police_wash(ctx, t, a=0.12):
    on = (t * 2.6) % 1 < 0.5
    setc(ctx, '#FF2A2A' if on else '#2A6BFF', a); ctx.rectangle(0, 0, W, H); ctx.fill()

RECAP_BADGES = {'nurse': ('', 0.0, 0.0, 1.0), 'jayden': ('1', 1.0, 0.0, 1.0), 'girl': ('2', 1.0, 0.0, 1.0),
                'you': ('3', 1.0, 0.0, 1.0)}

# ---------------------------------------------------------------- scenes
def sc_recap(ctx, t):
    lt = t - S[0]
    if t < R1:
        b = dict(RECAP_BADGES)
        b['corner'] = ('?', 1.0, 1.0, 1.0 + 0.08 * math.sin(t * 9))
        ctx.save(); camera(ctx, 0.8 + 0.06 * ease(prog(lt, 0, R1 - S[0])), 600, 980)
        nurse_office(ctx, t, pan=0.6, jay=1.0, badges=b, girl_look=(0.6, 0.0), jay_look=(1.0, 0.1))
        ctx.restore()
        red_pulse(ctx, t, 0.1, 1.4)
        vignette_dark(ctx, 0.55)
        flash(ctx, lt, 0.3, 0.12)
        return
    lc = t - R1
    ctx.save(); camera(ctx, 1.25 + 0.1 * ease(prog(lc, 0, S[1] - R1)), 540, 820)
    corner_kid(ctx, t, lift=1.0)
    ctx.restore()
    red_pulse(ctx, t, 0.12, 1.4)
    vignette_dark(ctx, 0.7)
    flash(ctx, lc, 0.3, 0.1)

def sc_intercom(ctx, t):
    lt = t - S[1]
    talk = 1.0 if S[2] <= t < S[2] + DURS[2] else 0.25 * amt(t, [S[1] + 0.9 + 0.13 * k for k in range(6)], 0.12)
    ctx.save(); camera(ctx, 1.12 + 0.12 * ease(prog(lt, 0, S[3] - S[1])), 540, 900)
    intercom_close(ctx, t, talk=talk, red=0.0)
    ctx.restore()
    setc(ctx, '#0B1622', 0.35); ctx.rectangle(0, 0, W, H); ctx.fill()     # the room is still dim
    police_wash(ctx, t, 0.06 * prog(t, S[2], S[2] + 0.6))
    vignette_dark(ctx, 0.65)
    flash(ctx, lt, 0.2, 0.1)

def sc_knock(ctx, t):
    lt = t - S[3]
    k = amt(t, KNOCKS, 0.3)
    sil = ease(prog(t, COP_T, COP_T + 0.4))
    zu = ease(prog(t, S[4], S[5]))
    ctx.save(); camera(ctx, 1.05 + 0.5 * zu, lerp(540, 400, zu), lerp(900, 720, zu), *shake_offset(t, 8 * k))
    nurse_door_in(ctx, t, dark=0.55, knock=k, sil=sil, sil_kind='police', sil_s=0.9,
                  lean=0.4 * ease(prog(t, S[4], S[4] + 1.2)), talk=1.0 if S[4] <= t < S[4] + DURS[4] else 0.0)
    ctx.restore()
    police_wash(ctx, t, 0.05)
    vignette_dark(ctx, 0.7)
    flash(ctx, lt, 0.25, 0.1)

def sc_frozen(ctx, t):
    lt = t - S[5]
    ctx.save(); camera(ctx, 0.86 + 0.05 * ease(prog(lt, 0, S[6] - S[5])), 600, 980)
    nurse_office(ctx, t, pan=0.5, jay=1.0, police=1.0, girl_look=(-0.9, 0.0), jay_look=(1.0, 0.0))
    ctx.restore()
    vignette_dark(ctx, 0.6)
    flash(ctx, lt, 0.2, 0.1)

def sc_stand(ctx, t):
    lt = t - S[6]
    st = prog(t, *STAND); wk = prog(t, *WALK)
    pan = lerp(0.75, 0.15, ease(wk))
    ctx.save(); camera(ctx, lerp(0.95, 0.9, ease(wk)), 600, 980)
    nurse_office(ctx, t, pan=pan, jay=1.0, police=1.0, stand=st, walk=wk, girl_look=(lerp(0.9, -0.6, ease(wk)), -0.3 * ease(st)),
                 jay_look=(lerp(1.0, 0.4, ease(wk)), -0.2 * ease(st)))
    ctx.restore()
    if st > 0:
        red_pulse(ctx, t, 0.06 * st, 1.3)
    vignette_dark(ctx, 0.6)
    flash(ctx, lt, 0.2, 0.1)

def sc_hand(ctx, t):
    lt = t - S[7]
    ctx.save(); camera(ctx, 1.05 + 0.1 * ease(prog(lt, 0, S[8] - S[7])), 560, 900)
    deadbolt_close(ctx, t, turn=1 - ease(prog(t, *UNLOCK)), hand=prog(t, *HAND), tremble=0.0, dark=0.4,
                   tone=NURSE_TONE, who='corner')
    ctx.restore()
    police_wash(ctx, t, 0.04)
    vignette_dark(ctx, 0.7)
    flash(ctx, lt, 0.2, 0.1)

def sc_dont(ctx, t):
    lt = t - S[8]
    ctx.save(); camera(ctx, 1.12 + 0.12 * ease(prog(lt, 0, S[9] - S[8])), 560, 860, *shake_offset(t, 7))
    jayden_whisper(ctx, t, talk=1.0 if lt < DURS[8] - 0.05 else 0.0, lean=ease(prog(lt, 0, 0.4)), glance=1.0)
    ctx.restore()
    red_pulse(ctx, t, 0.1, 2.0)
    vignette_dark(ctx, 0.65)
    flash(ctx, lt, 0.25, 0.08)

def sc_open(ctx, t):
    lt = t - S[9]
    op = prog(t, *OPEN)
    z = 1.0 + 0.55 * ease(prog(t, OPEN[1], S[10]))
    ctx.save(); camera(ctx, z, lerp(540, 520, ease(op)), lerp(940, 900, ease(op)))
    door_daylight(ctx, t, open_=op, kid=1 - prog(t, OPEN[1] - 0.2, OPEN[1] + 1.0))
    ctx.restore()
    flash(ctx, t - OPEN[0] - 0.35, 0.55, 0.5, '#FFF4DC')
    vignette_dark(ctx, 0.45 - 0.2 * op)

def sc_walk(ctx, t):
    lt = t - S[10]
    w = lt
    ctx.save(); camera(ctx, 1.0, 540 + 6 * math.sin(w * 7), 960 + 10 * abs(math.sin(w * 3.5)))
    school_front(ctx, t, jay=1.0, walk=w, copy=0.0)
    ctx.restore()
    flash(ctx, lt, 0.5, 0.25, '#FFF4DC')
    vignette_dark(ctx, 0.35)

def sc_look(ctx, t):
    lt = t - S[11]
    if t < LOOKBACK:                                   # still walking, Jayden beside you
        ctx.save(); camera(ctx, 1.0, 540 + 6 * math.sin(t * 7), 960)
        school_front(ctx, t, jay=1.0, walk=t - S[10], copy=0.0)
        ctx.restore()
        vignette_dark(ctx, 0.35)
        return
    lc = t - LOOKBACK                                  # you turn: push in on the nurse window
    u = ease(prog(lc, 0, S[12] - LOOKBACK + 0.3))
    whip = (1 - ease_out(prog(lc, 0, 0.35))) * 700
    ctx.save(); camera(ctx, lerp(1.0, 2.1, u), lerp(540, NW[0] + NW[2] / 2, u) + whip, lerp(960, NW[1] + NW[3] / 2, u))
    school_front(ctx, t, jay=0.0, copy=prog(lc, 0.6, 1.4))
    ctx.restore()
    vignette_dark(ctx, 0.4 + 0.2 * u)

def sc_window(ctx, t):
    lt = t - S[12]
    gl = 1 - ease(prog(t, *GONE))
    gl = gl * 0.7 if t < YOU_T else 0.0
    push = ease(prog(t, S[12], S[14]))
    ctx.save(); camera(ctx, lerp(1.0, 1.45, push), 540, lerp(960, 820, push))
    nurse_window_out(ctx, t, glare=gl, push=push)
    ctx.restore()
    if t >= YOU_T:
        red_pulse(ctx, t, 0.12, 1.3)
        flash(ctx, t - YOU_T, 0.3, 0.12)
    vignette_dark(ctx, 0.55 + 0.15 * push)

def sc_buzz(ctx, t):
    lt = t - S[14]
    k = prog(t, BUZZ_T, BUZZ_T + 0.1) * (1 - prog(t, BUZZ_T + 0.1, BUZZ_T + 0.6))
    ctx.save(); camera(ctx, 1.0 + 0.05 * ease(prog(lt, 0, DURS[14])), W / 2, 960, *shake_offset(t, 3 * k))
    phone_lock(ctx, t, time_str='11:02', date_str='Monday, December 7',
               notes=[(BUZZ_T, ME, 'now', 'thanks for opening the door')], wake=ease(prog(lt, 0.0, 0.35)))
    ctx.restore()

def sc_text(ctx, t):
    lt = t - S[15]
    items = [('stamp', 'Today 11:02 AM'), ('msg', 'thanks for opening the door', False, S[15] - 0.4)]
    ctx.save(); camera(ctx, 1.0 + 0.1 * ease(prog(lt, 0, S[16] - S[15])), W / 2, 900)
    phone_thread(ctx, t, ME, items, clock='11:02', highlight=(1,) if lt > 0.3 else ())
    ctx.restore()
    red_pulse(ctx, t, 0.06, 1.2)

def sc_last(ctx, t):
    lt = t - S[16]
    ctx.save(); camera(ctx, 1.35 + 0.15 * ease(prog(lt, 0, END - S[16])), 540, 840)
    nurse_window_out(ctx, t, glare=0.0, smile=prog(t, S[16] + 0.6, END - 0.4), palm=prog(t, *PALM), push=1.0)
    ctx.restore()
    red_pulse(ctx, t, 0.14, 1.3)
    vignette_dark(ctx, 0.7)
    flash(ctx, lt, 0.25, 0.1)

def sc_end(ctx, t):
    end_card(ctx, EP, t, 'SEASON 2?', 'WOULD YOU OPEN THE DOOR?')

TIMELINE = [
    (0, S[1], sc_recap, 1500),
    (S[1], S[3], sc_intercom, 1500),
    (S[3], S[5], sc_knock, 1560),
    (S[5], S[6], sc_frozen, 1600),
    (S[6], S[7], sc_stand, 1600),
    (S[7], S[8], sc_hand, 1620),
    (S[8], S[9], sc_dont, 1660),
    (S[9], S[10], sc_open, 1560),
    (S[10], S[11], sc_walk, 1500),
    (S[11], S[12], sc_look, 1500),
    (S[12], S[14], sc_window, 1700),
    (S[14], S[15], sc_buzz, 1790),
    (S[15], S[16], sc_text, 1790),
    (S[16], END, sc_last, 1700),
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
        if i in RADIO:
            x = radio_filter(x)
        if i == 8:                                     # Jayden is cut off by the door opening
            n = int((DURS[8] - 0.05) * SR); x = x[:n].copy(); x[-int(0.03 * SR):] *= np.linspace(1, 0, int(0.03 * SR))
        j = int(S[i] * SR); voice[j:j + len(x)] += x[:len(voice) - j]
    return voice

def build_sfx():
    tr = Track(DUR)
    rng = np.random.default_rng(16)
    def click(t0, g=0.3, d=0.05):
        t = tr.t(d); tr.add(t0, rng.standard_normal(len(t)) * np.exp(-t * 120), g)
    def buzz(t0, g=0.25):
        t = tr.t(0.35); tr.add(t0, np.sin(2 * np.pi * 150 * t) * (np.sin(2 * np.pi * 18 * t) > 0) * np.exp(-t * 3), g)
    def whoosh(t0, d=0.45, g=0.3):
        t = tr.t(d); tr.add(t0, tr.lowpass(rng.standard_normal(len(t)), 12) * np.sin(np.pi * t / d), g)
    def crackle(t0, d=0.6, g=0.2):
        t = tr.t(d); tr.add(t0, rng.standard_normal(len(t)) * (rng.random(len(t)) > 0.7) * np.sin(np.pi * t / d), g)
    def creak(t0, d=1.0, g=0.15):
        t = tr.t(d); f = 90 + 40 * t / d + 8 * np.sin(2 * np.pi * 6 * t)
        tr.add(t0, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d), g)
    def siren(t0, d, g=0.05):
        t = tr.t(d); f = 700 + 250 * np.sin(2 * np.pi * 0.5 * t)
        tr.add(t0, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / 0.8) * np.minimum(1, (d - t) / 0.8), g)
    def birds(t0, d, g=0.05):
        t = tr.t(d); sig = np.zeros(len(t))
        for k in range(int(d * 2)):
            c = rng.uniform(0, d - 0.3); n = int(0.12 * SR); j = int(c * SR); tt = np.arange(n) / SR
            sig[j:j + n] += np.sin(2 * np.pi * (3200 + 1800 * tt / 0.12) * tt) * np.sin(np.pi * tt / 0.12)
        tr.add(t0, sig, g)
    tr.drone(0.0, S[9], 0.09)
    tr.stinger(0.15, 0.5)
    tr.heartbeat(0.2, S[1], bpm=120, gain=0.35)
    tr.stinger(R1 + 0.02, 0.6)
    # intercom
    crackle(S[1] + 0.85, 0.7, 0.25); crackle(S[2] + DURS[2], 0.3, 0.15)
    siren(S[2], S[9] - S[2], 0.035)
    # knocks
    for b in KNOCKS:
        tr.knock(b, 1.0)
    tr.stinger(COP_T + 0.4, 0.45)
    # frozen room: a clock
    for k in range(int((S[7] - S[5]) / 1.0)):
        click(S[5] + k * 1.0, 0.06, 0.02)
    tr.heartbeat(S[5], S[9] - S[5], bpm=110, gain=0.4)
    creak(STAND[0], STAND[1] - STAND[0], 0.12)
    tr.stinger(STAND[0] + 0.1, 0.5)
    tr.steps(WALK[0], WALK[1] - WALK[0], every=0.55, gain=0.3)
    # the lock + lever
    click(UNLOCK[0] + 0.1, 0.3, 0.03); click(UNLOCK[1] - 0.05, 0.6, 0.05)
    tr.stinger(UNLOCK[1], 0.55)
    click(S[9] - 0.06, 0.5, 0.05)
    # the door opens: the dread drops out, daylight
    tr.buf[int((S[9] - 0.02) * SR):int((S[9] + 0.3) * SR)] *= 0.2
    whoosh(OPEN[0], 0.9, 0.5)
    crowd = tr.lowpass(rng.standard_normal(int((S[11] + 1.2 - S[9]) * SR)), 30)
    tr.add(S[9] + 0.3, crowd * np.minimum(1, np.arange(len(crowd)) / SR / 1.0), 0.12)
    siren(S[9], S[11] + 1.2 - S[9], 0.04)
    birds(S[10], S[11] + 1.0 - S[10], 0.05)
    tr.steps(S[10], S[11] + 1.0 - S[10], every=0.5, gain=0.18)
    # look back
    whoosh(LOOKBACK - 0.05, 0.35, 0.4)
    tr.drone(LOOKBACK, DUR - LOOKBACK, 0.09)
    tr.heartbeat(S[12], END - S[12], bpm=90, gain=0.4)
    tr.stinger(YOU_T, 0.9)
    # phone
    buzz(BUZZ_T); buzz(BUZZ_T + 0.45, 0.18)
    click(S[15] - 0.4, 0.2, 0.03)
    tr.stinger(S[15] + 0.05, 0.55)
    # the palm on the glass
    tr.knock(PALM[1] - 0.05, 0.35)
    tr.stinger(PALM[1] - 0.1, 0.7)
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
