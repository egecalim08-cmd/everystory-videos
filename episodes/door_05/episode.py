"""Would You Open The Door? — Part 5: "Who Let You In?" (POV, cinematic 2.5D).

Recap: the Jayden holding your wrist isn't the real one. You rip your hand free; his smile freezes and his head tilts
too far. You dive into the nurse's office and the real Jayden locks the door. The nurse counts you with her finger:
"Three of you. That's everyone." Two students sit against the wall, silent. Jayden whispers the rule: "It copies
whoever you trust most. And it can't open a door. Someone has to let it in." A knock, and your mom's voice: "Sweetie?
I came to pick you up." A text from an unknown number: "count the people in the room". The nurse, Jayden, two
students, you: four kids, but only three made it in. The hooded student in the corner, who hasn't moved once, slowly
lifts his head. Would you trust them?

Usage (from the repo root, after tools/setup.sh):
  python3 episodes/door_05/episode.py stills      # QA frames -> out/stills
  python3 episodes/door_05/episode.py video       # full render + audio mix -> out/final.mp4

All lines are the narrator (Callum). Lines 5, 7, 8 are whispered; line 10 is your "mom" through the door (muffled);
line 12 is a text read out.
New sets (engine/door_sets.py, Part 5 additions): nurse_office (POV on the floor: cot, eye chart, blinds, cabinet,
the nurse counting, Jayden, the girl, the hooded corner kid, count badges), jayden_whisper, nurse_door_in (steel-blue
door from inside; door_unit tone=, sil_kind='woman'), corner_kid (he lifts his head), cold_grip(free=),
jayden_stare(tilt=), deadbolt_close(tone=, who='jayden').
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
TEXT = ["The Jayden holding your wrist... isn't the real one.",
        "You rip your hand free.",
        "His smile freezes. And his head tilts... too far.",
        "You dive into the nurse's office. Jayden locks the door.",
        "The nurse counts you with her finger.",
        '"Three of you. That\'s everyone."',
        "Two students sit against the wall. Silent.",
        '"It copies whoever you trust most."',
        '"And it can\'t open a door. Someone has to let it in."',
        "Then... a knock. And your mom's voice.",
        '"Sweetie? I came to pick you up."',
        "Your phone buzzes. Unknown number.",
        '"count the people in the room"',
        "The nurse. Jayden. Two students. You.",
        "Four kids. But only three made it in.",
        "The student in the corner, who hasn't moved once... slowly lifts his head.",
        "Would you trust them?"]
DOOR_VOICE = (10,)
EP = Episode(TEXT, DURS, gaps={0: 0.2, 1: 0.2, 2: 0.3, 3: 0.45, 4: 0.15, 5: 0.25, 6: 0.3, 7: 0.15, 8: 0.35,
                               9: 0.15, 10: 0.4, 11: 0.15, 12: 0.7, 13: 0.3, 14: 0.4, 15: 0.3})
EP.end += 1.5; EP.dur += 1.5          # hold on his eyes before the end card
S, DURS, END, DUR = EP.S, EP.durs, EP.end, EP.dur
cine = Cine()

R1 = S[0] + 1.9                       # recap: the smile -> the real Jayden pounding on the glass
FREE = (S[1] + 0.35, S[1] + 0.75)     # you yank your arm out
TILT = (S[2] + 1.7, S[2] + 4.3)       # his head tilts... too far
DIVE = S[3] + 1.5                     # through the door -> inside
LOCK = (S[3] + 1.95, S[3] + 2.6)      # Jayden turns the thumb-turn
COPY_T = S[3] + DURS[3] + 0.05        # the copy appears at the glass, head tilted
POINT = (S[4] + 0.6, S[4] + 1.2)      # the nurse raises her finger
CANT = S[8] + 1.95                    # "Someone has to let it in": cut to the door, a gray palm on the glass
KNOCKS = [S[9] + 0.55, S[9] + 0.8, S[9] + 1.05]
MOM_T = S[9] + 1.8                    # her silhouette at the glass
BUZZ_T = S[11] + 0.3
COUNT = [S[13] + 0.05, S[13] + 0.95, S[13] + 1.75, S[13] + 2.45, S[13] + 3.4]
RELABEL = S[14] + 0.1
QMARK = S[14] + 1.55
LIFT = (S[15] + 1.6, S[16] + 0.6)
UNKNOWN = '(312) 555-0187'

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

def count_badges(t):
    """the counting tags (line 13), then the kids only, the corner one wrong (line 14)"""
    if t < RELABEL:
        names = ['nurse', 'jayden', 'girl', 'corner', 'you']
        return {n: (str(i + 1), ease_out(prog(t, COUNT[i], COUNT[i] + 0.2)), 0.0, 1.0 + 0.25 * amt(t, [COUNT[i]], 0.3))
                for i, n in enumerate(names) if t >= COUNT[i]}
    fade = 1 - prog(t, RELABEL, RELABEL + 0.3)
    q = t >= QMARK
    pulse = 1.0 + 0.08 * math.sin(t * 9) if q else 1.0 + 0.25 * amt(t, [RELABEL + 0.3], 0.3)
    return {'nurse': ('1', fade, 0.0, 1.0),
            'jayden': ('1', 1 - fade, 0.0, 1.0), 'girl': ('2', 1 - fade, 0.0, 1.0), 'you': ('3', 1 - fade, 0.0, 1.0),
            'corner': ('?' if q else '4', 1.0, 1.0 if t >= RELABEL + 0.3 else 0.0, pulse)}

# ---------------------------------------------------------------- scenes
def sc_recap(ctx, t):
    lt = t - S[0]
    if t < R1:
        ctx.save(); camera(ctx, 1.05 + 0.1 * ease(prog(lt, 0, R1 - S[0])), 540, 880)
        jayden_stare(ctx, t, smile=1.0, flicker=1.0)
        ctx.restore()
        vignette_dark(ctx, 0.75)
        flash(ctx, lt, 0.35, 0.12)
        return
    lc = t - R1
    bang = amt(t, [R1 + 0.1, R1 + 0.45, R1 + 1.3, R1 + 1.6], 0.25)
    ctx.save(); camera(ctx, 1.1 + 0.08 * ease(prog(lc, 0, S[1] - R1)), 540, 900, *shake_offset(t, 9 * bang))
    jayden_window(ctx, t, cry=0.8, shout=1.0 if lc < 1.6 else 0.0, palms=prog(lc, 0.0, 0.25), look=(0.0, 0.05), lean=0.8,
                  bg=nurse_room_bg, door_tone=NURSE_TONE, sway=0.7)
    ctx.restore()
    red_pulse(ctx, t, 0.1, 1.6)
    vignette_dark(ctx, 0.6)
    flash(ctx, lc, 0.3, 0.1)

def sc_free(ctx, t):
    lt = t - S[1]
    fr = prog(t, *FREE)
    ctx.save(); camera(ctx, 1.05, 540, 960, *shake_offset(t, 14 * amt(t, [FREE[0]], 0.4)))
    cold_grip(ctx, t, frost=1.0, tug=min(1.0, prog(lt, 0.0, 0.35)), free=fr, flicker=1.0)
    ctx.restore()
    vignette_dark(ctx, 0.7)

def sc_tilt(ctx, t):
    lt = t - S[2]
    u = ease(prog(t, *TILT))
    ctx.save(); camera(ctx, 1.0 + 0.2 * ease(prog(lt, 0, S[3] - S[2])), 540, 900)
    jayden_stare(ctx, t, smile=1.0, flicker=1.0, tilt=1.25 * u + 0.04 * math.sin(t * 30) * u * (1 - u) * 4)
    ctx.restore()
    if u > 0:
        red_pulse(ctx, t, 0.08 * u, 1.4)
    vignette_dark(ctx, 0.75)
    flash(ctx, lt, 0.25, 0.1)

def sc_dive(ctx, t):
    lt = t - S[3]
    if t < DIVE:
        u = ease(prog(lt, 0.0, DIVE - S[3]))
        ctx.save(); camera(ctx, 1.0 + 1.6 * u, lerp(540, 455, u), lerp(960, 760, u), *shake_offset(t, 6))
        nurse_door(ctx, t, slide=1.0, jay=0.0, flicker=1.0)
        ctx.restore()
        setc(ctx, '#EAF6FF', 0.6 * prog(lt, DIVE - S[3] - 0.25, DIVE - S[3])); ctx.rectangle(0, 0, W, H); ctx.fill()
        vignette_dark(ctx, 0.6)
        return
    if t < COPY_T:
        lc = t - DIVE
        ctx.save(); camera(ctx, 1.05 + 0.08 * ease(prog(lc, 0, COPY_T - DIVE)), 560, 860)
        deadbolt_close(ctx, t, turn=ease(prog(t, *LOCK)), hand=prog(lc, 0.0, 0.35), tremble=1.0, dark=0.45,
                       tone=NURSE_TONE, who='jayden')
        ctx.restore()
        vignette_dark(ctx, 0.7)
        flash(ctx, lc, 0.45, 0.15)
        return
    lc = t - COPY_T
    ctx.save(); camera(ctx, 1.05 + 0.25 * ease(prog(lc, 0, S[4] - COPY_T)), 540, 700)
    nurse_door_in(ctx, t, dark=0.6, sil=ease(prog(lc, 0, 0.15)), hoodie=1.0, tilt=1.15, lean=0.4)
    ctx.restore()
    vignette_dark(ctx, 0.75)

def sc_nurse(ctx, t):
    lt = t - S[4]
    talk = 1.0 if S[5] <= t < S[5] + DURS[5] else 0.0
    z = 1.05 + 0.35 * ease(prog(t, S[4], S[6]))
    ctx.save(); camera(ctx, z, lerp(540, 520, ease(prog(lt, 0, 3))), lerp(960, 900, ease(prog(lt, 0, 3))))
    nurse_office(ctx, t, pan=0.0, nurse_talk=talk, point=prog(t, *POINT), jay=1.0)
    ctx.restore()
    vignette_dark(ctx, 0.6)
    flash(ctx, lt, 0.2, 0.1)

def sc_students(ctx, t):
    lt = t - S[6]
    u = ease(prog(lt, 0.0, DURS[6] + 0.2))
    ctx.save(); camera(ctx, lerp(1.25, 1.45, u), lerp(700, 860, u), lerp(1080, 1100, u))
    nurse_office(ctx, t, pan=u, point=1.0 - prog(lt, 0, 0.5), jay=1.0, girl_look=(-0.5, 0.2))
    ctx.restore()
    vignette_dark(ctx, 0.65)

def sc_whisper(ctx, t):
    lt = t - S[7]
    talk = 1.0 if (S[7] <= t < S[7] + DURS[7] - 0.1) or (S[8] <= t < S[8] + DURS[8] - 0.1) else 0.0
    ctx.save(); camera(ctx, 1.0 + 0.12 * ease(prog(lt, 0, CANT - S[7])), 560, 900)
    jayden_whisper(ctx, t, talk=talk, glance=prog(t, S[8] + 0.3, S[8] + 0.7) * (1 - prog(t, S[8] + 1.4, S[8] + 1.8)))
    ctx.restore()
    vignette_dark(ctx, 0.65)

def sc_cant(ctx, t):
    lc = t - CANT
    ctx.save(); camera(ctx, 1.12 + 0.12 * ease(prog(lc, 0, S[9] - CANT)), 450, 680)
    nurse_door_in(ctx, t, dark=0.6, sil=1.0, hoodie=1.0, tilt=1.15, lean=0.8, palm=prog(lc, 0.2, 0.6))
    ctx.restore()
    vignette_dark(ctx, 0.75)

def sc_knock(ctx, t):
    lt = t - S[9]
    k = amt(t, KNOCKS, 0.3)
    sil = ease(prog(t, MOM_T, MOM_T + 0.6))
    zu = ease(prog(t, MOM_T, S[10] + 1.2))
    ctx.save(); camera(ctx, 1.0 + 0.7 * zu, lerp(540, 380, zu), lerp(900, 720, zu), *shake_offset(t, 6 * k))
    nurse_door_in(ctx, t, dark=0.55, knock=k, sil=sil, sil_kind='woman', sil_s=0.95,
                  lean=ease(prog(t, S[10], S[10] + 1.5)), talk=1.0 if S[10] <= t < S[10] + DURS[10] else 0.0)
    ctx.restore()
    vignette_dark(ctx, 0.7)

def sc_buzz(ctx, t):
    lt = t - S[11]
    k = prog(t, BUZZ_T, BUZZ_T + 0.1) * (1 - prog(t, BUZZ_T + 0.1, BUZZ_T + 0.6))
    ctx.save(); camera(ctx, 1.0 + 0.05 * ease(prog(lt, 0, DURS[11])), W / 2, 960, *shake_offset(t, 3 * k))
    phone_lock(ctx, t, time_str='10:31', date_str='Monday, December 7',
               notes=[(BUZZ_T, UNKNOWN, 'now', 'count the people in the room')], wake=ease(prog(lt, 0.0, 0.35)))
    ctx.restore()

def sc_text(ctx, t):
    lt = t - S[12]
    items = [('stamp', 'Today 10:31 AM'), ('msg', 'count the people in the room', False, S[12] - 0.4)]
    ctx.save(); camera(ctx, 1.0 + 0.1 * ease(prog(lt, 0, S[13] - S[12])), W / 2, 900)
    phone_thread(ctx, t, UNKNOWN, items, clock='10:31', highlight=(1,) if lt > 0.3 else ())
    ctx.restore()
    red_pulse(ctx, t, 0.06, 1.2)

def sc_count(ctx, t):
    lt = t - S[13]
    ctx.save(); camera(ctx, 0.78 + 0.03 * ease(prog(lt, 0, S[15] - S[13])), 600, 980)
    nurse_office(ctx, t, pan=0.6, jay=1.0, badges=count_badges(t), girl_look=(0.0, 0.0))
    ctx.restore()
    if t >= QMARK:
        red_pulse(ctx, t, 0.1, 1.4)
    vignette_dark(ctx, 0.55)
    flash(ctx, lt, 0.2, 0.1)

def sc_corner(ctx, t):
    lt = t - S[15]
    lift = ease(prog(t, *LIFT)) if t < LIFT[1] else 1.0
    ctx.save(); camera(ctx, 1.0 + 0.45 * ease(prog(lt, 0, END - S[15])), 540, lerp(1000, 820, ease(prog(lt, 0, END - S[15]))))
    corner_kid(ctx, t, lift=lift)
    ctx.restore()
    if t >= S[16]:
        red_pulse(ctx, t, 0.12, 1.4)
    vignette_dark(ctx, 0.7)

def sc_end(ctx, t):
    end_card(ctx, EP, t, 'PART 6?', 'WOULD YOU OPEN THE DOOR?')

TIMELINE = [
    (0, S[1], sc_recap, 1500),
    (S[1], S[2], sc_free, 1560),
    (S[2], S[3], sc_tilt, 1680),
    (S[3], S[4], sc_dive, 1560),
    (S[4], S[6], sc_nurse, 1600),
    (S[6], S[7], sc_students, 1600),
    (S[7], CANT, sc_whisper, 1660),
    (CANT, S[9], sc_cant, 1560),
    (S[9], S[11], sc_knock, 1560),
    (S[11], S[12], sc_buzz, 1790),
    (S[12], S[13], sc_text, 1790),
    (S[13], S[15], sc_count, 1540),
    (S[15], END, sc_corner, 1560),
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
    rng = np.random.default_rng(15)
    def click(t0, g=0.3, d=0.05):
        t = tr.t(d); tr.add(t0, rng.standard_normal(len(t)) * np.exp(-t * 120), g)
    def buzz(t0, g=0.25):
        t = tr.t(0.35); tr.add(t0, np.sin(2 * np.pi * 150 * t) * (np.sin(2 * np.pi * 18 * t) > 0) * np.exp(-t * 3), g)
    def whoosh(t0, d=0.45, g=0.3):
        t = tr.t(d); tr.add(t0, tr.lowpass(rng.standard_normal(len(t)), 12) * np.sin(np.pi * t / d), g)
    def creak(t0, d=1.6, g=0.12):
        """a slow bend: low wavering tone (the head tilting)"""
        t = tr.t(d); f = 70 + 25 * t / d + 6 * np.sin(2 * np.pi * 7 * t)
        tr.add(t0, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) * (0.6 + 0.4 * (rng.random(len(t)) > 0.5)), g)
    tr.drone(0.0, DUR, 0.09)
    tr.stinger(0.15, 0.5)
    tr.heartbeat(0.2, S[2], bpm=130, gain=0.4)
    for b in (R1 + 0.1, R1 + 0.45, R1 + 1.3, R1 + 1.6):
        tr.knock(b, 0.85)
    tr.stinger(R1 + 0.05, 0.6)
    # free
    whoosh(FREE[0] - 0.05, 0.4, 0.5); tr.stinger(FREE[0] + 0.05, 0.55)
    # the tilt
    tr.stinger(S[2] + 0.05, 0.35)
    creak(TILT[0], TILT[1] - TILT[0], 0.14)
    tr.stinger(TILT[1] - 0.6, 0.6)
    # the dive + lock
    tr.steps(S[3], DIVE - S[3], every=0.2, gain=0.35)
    whoosh(DIVE - 0.3, 0.45, 0.45)
    tr.knock(DIVE + 0.02, 1.0)                                   # the door slamming
    click(LOCK[0] + 0.15, 0.25, 0.03); click(LOCK[1] - 0.05, 0.5, 0.05)
    tr.stinger(COPY_T + 0.02, 0.75)
    # the room: quiet, a clock, fluorescent hum
    for k in range(int((S[9] - S[4]) / 1.0)):
        click(S[4] + k * 1.0, 0.05, 0.02)
    tr.heartbeat(S[6], S[9] - S[6], bpm=95, gain=0.3)
    tr.stinger(CANT + 0.02, 0.6)
    # knocks + mom
    for b in KNOCKS:
        tr.knock(b, 0.9)
    tr.stinger(MOM_T, 0.45)
    # phone
    buzz(BUZZ_T); buzz(BUZZ_T + 0.45, 0.18)
    click(S[12] - 0.4, 0.2, 0.03)
    tr.stinger(S[12] + 0.05, 0.5)
    # the count
    for c in COUNT:
        click(c, 0.15, 0.03)
    tr.heartbeat(S[13], S[15] - S[13], bpm=125, gain=0.45)
    tr.stinger(QMARK, 0.8)
    # the corner
    tr.buf[int((S[15] + 0.05) * SR):int(LIFT[0] * SR)] *= 0.4
    creak(LIFT[0], LIFT[1] - LIFT[0], 0.12)
    tr.heartbeat(S[15], END - S[15], bpm=150, gain=0.5)
    tr.stinger(LIFT[1] - 0.3, 0.75)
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
