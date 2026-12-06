"""Would You Open The Door? — Part 4: "Don't Let Go" (POV, cinematic 2.5D).

Recap: your school is in lockdown, and something that looks like your best friend is at the door. You twist the lock
and throw the door open; Jayden grabs your wrist and pulls you into the hallway. You look back: the art room is empty,
even the reflection in the kiln is gone. Flickering lights, lockers hanging open, a dropped backpack. Jayden: "The gym.
The real teachers are there. Run!" Jayden's number texts: "why did you open it". Past the nurse's office: behind the
glass is Jayden, pounding on the door: "THAT'S NOT ME!" The Jayden holding your wrist stops. His hand is ice cold. He
smiles at you and doesn't blink. Would you let go?

Usage (from the repo root, after tools/setup.sh):
  python3 episodes/door_04/episode.py stills      # QA frames -> out/stills
  python3 episodes/door_04/episode.py video       # full render + audio mix -> out/final.mp4

All lines are the narrator (Callum). Line 5 is the Jayden who pulled you out (light hallway echo), line 10 is the real
Jayden through the nurse's-office door (muffled). Line 7 is a text read out.
New sets (engine/door_sets.py, Part 4 additions): hallway (true-perspective school hallway: lockers, some open,
flickering fluorescents, dropped backpack, GYM doors at the end), jayden_pull (POV pulled by the wrist, Jayden from
behind), cold_grip (his hand on your wrist, frost), jayden_stare (the unblinking smile), door_swing, doorway_back,
nurse_door, nurse_room_bg + jayden_window(bg=..., palms=..., shout=...).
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
TEXT = ["Your school is in lockdown... and something that looks like your best friend is at the door.",
        "You twist the lock. And you throw the door open.",
        "Jayden grabs your wrist and pulls you into the hallway.",
        "You look back. The art room is empty. Even the reflection in the kiln... is gone.",
        "The lights flicker. Lockers hang open. A backpack lies in the middle of the floor.",
        '"The gym. The real teachers are there. Run!"',
        "Your phone buzzes. Jayden's number.",
        '"why did you open it"',
        "You run past the nurse's office... and stop.",
        "Behind the glass is Jayden. Pounding on the door. Screaming at you.",
        '"THAT\'S NOT ME!"',
        "The Jayden holding your wrist stops running.",
        "His hand is ice cold.",
        "He smiles at you... and he doesn't blink.",
        "Would you let go?"]
HALL_VOICE = (5,)
DOOR_VOICE = (10,)
EP = Episode(TEXT, DURS, gaps={0: 0.25, 1: 0.2, 2: 0.25, 3: 0.3, 4: 0.25, 5: 0.25, 6: 0.15, 7: 0.7, 8: 0.2,
                               9: 0.15, 10: 0.45, 11: 0.3, 12: 0.35, 13: 0.45})
EP.end += 1.4; EP.dur += 1.4          # hold on the grip before the end card
S, DURS, END, DUR = EP.S, EP.durs, EP.end, EP.dur
cine = Cine()

R1 = S[0] + 2.5                       # recap: door with silhouette -> Jayden at the glass
R2 = S[0] + 4.2                       # -> the thing in the kiln's steel
UNLOCK = (S[1] + 0.25, S[1] + 1.1)    # thumb-turn: locked -> unlocked
SWING = S[1] + 1.85                   # door flung open
GRAB = S[2] + 0.75                    # he yanks you out: cut to the run
WHIP = S[3] + 0.05
BUZZ_T = S[6] + 0.35
NURSE_STOP = S[8] + 1.9               # you stop dead outside the nurse's office
BANG = [S[9] + 0.2, S[9] + 0.55, S[9] + 1.6, S[9] + 1.9, S[9] + 3.2, S[9] + 3.5, S[9] + 4.6,
        S[10] + 0.05, S[10] + 0.35, S[10] + 0.8]
STOP_T = S[11] + 1.2                  # he stops running
FROST = (S[12] + 0.1, S[12] + 2.0)
RUN_V = 2.2                           # metres per second while running

def amt(t, times, d=0.3):
    a = 0.0
    for k in times:
        if 0 <= t - k < d:
            a = max(a, 1 - (t - k) / d)
    return a

def run_z(t):
    """how far you have run down the hallway (continuous across the running scenes)"""
    z = 0.0
    for a, b in ((GRAB, S[3]), (S[4], S[8] + 1.5), (S[11], STOP_T)):
        if t > a:
            z += (min(t, b) - a) * RUN_V
    return z * 0.5

BAG_Z = run_z(S[4] + 4.9) + 1.6         # the dropped backpack lies just ahead when you look down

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

def run_cam(ctx, t, zoom=1.0, cx=540, cy=960, k=1.0):
    """hand-held running camera: bob + small roll"""
    ph = t * 9.0
    camera(ctx, zoom, cx, cy, 6 * math.sin(ph * 0.5) * k, 12 * abs(math.cos(ph)) * k, rot=0.012 * math.sin(ph * 0.5) * k)

THREAD = [('stamp', 'Today 10:21 AM'),
          ('msg', 'dont open it. whatever sounds like me. dont.', False, 0.0),
          ('msg', 'what fell in the lake at my birthday', True, 0.0),
          ('msg', 'my phone. u laughed for like an hour', False, 0.0),
          ('stamp', 'Today 10:24 AM'),
          ('msg', 'is it still there?', False, 0.0),
          ('msg', "yes. it's standing behind you.", False, 0.0)]
WHY = 'why did you open it'

# ---------------------------------------------------------------- scenes
def sc_recap(ctx, t):
    lt = t - S[0]
    if t < R1:
        ctx.save(); camera(ctx, 1.05 + 0.08 * ease(prog(lt, 0, R1 - S[0])), 540, 1000)
        art_door(ctx, t, dark=1.0, red=0.7, sil=1.0, hoodie=0.8, feet=1.0, turn=1.0, sil_x=-10, lean=0.3)
        ctx.restore()
        red_pulse(ctx, t, 0.1)
        vignette_dark(ctx, 0.7)
        flash(ctx, lt, 0.35, 0.12)
        return
    if t < R2:
        lc = t - R1
        ctx.save(); camera(ctx, 1.08 + 0.08 * ease(prog(lc, 0, R2 - R1)), 540, 900)
        jayden_window(ctx, t, cry=0.5, look=(0.0, 0.1), lean=0.5, fog=0.3, red=0.6, sway=0.5)
        ctx.restore()
        vignette_dark(ctx, 0.65)
        flash(ctx, lc, 0.25, 0.1)
        return
    lc = t - R2
    ctx.save(); camera(ctx, 1.0 + 0.1 * ease(prog(lc, 0, S[1] - R2)), 540, 960)
    kiln_mirror(ctx, t, fig=1.0, reach=0.6 + 0.4 * prog(lc, 0, 1.5))
    ctx.restore()
    vignette_dark(ctx, 0.75)
    flash(ctx, lc, 0.25, 0.1)

def sc_unlock(ctx, t):
    lt = t - S[1]
    if t < SWING:
        turn = 1.0 - ease(prog(t, *UNLOCK))
        ctx.save(); camera(ctx, 1.12 + 0.12 * ease(prog(lt, 0, SWING - S[1])), 560, 820)
        deadbolt_close(ctx, t, turn=turn, hand=1.0, tremble=1.0, dark=1.0, red=0.6)
        ctx.restore()
        vignette_dark(ctx, 0.8)
        return
    lc = t - SWING
    ctx.save(); camera(ctx, 1.0 + 0.05 * ease(prog(lc, 0, 1.5)), 540, 1000, *shake_offset(t, 8 * amt(t, [SWING], 0.4)))
    door_swing(ctx, t, open_=ease_out(prog(lc, 0, 0.55)), flash_=amt(t, [SWING + 0.35], 0.4))
    ctx.restore()
    vignette_dark(ctx, 0.6)

def sc_grab(ctx, t):
    lt = t - S[2]
    if t < GRAB:
        ctx.save(); camera(ctx, lerp(1.05, 1.35, ease(prog(lt, 0, GRAB - S[2]))), 560, 1150)
        door_swing(ctx, t, open_=1.0)
        ctx.restore()
        vignette_dark(ctx, 0.6)
        return
    lc = t - GRAB
    u = ease_out(prog(lc, 0, 0.35))
    ctx.save(); run_cam(ctx, t, 1.0, 540, 960); ctx.translate(0, (1 - u) * -500)
    jayden_pull(ctx, t, cam_z=run_z(t), flicker=0.5)
    ctx.restore()
    if u < 1:
        setc(ctx, '#EAF6FF', 0.4 * (1 - u)); ctx.rectangle(0, 0, W, H); ctx.fill()
    vignette_dark(ctx, 0.6)

def sc_back(ctx, t):
    lt = t - WHIP
    u = ease_out(prog(lt, 0, 0.45))
    vgrad(ctx, 0, 0, W, H, '#5E5A52', '#2A2824')                          # the hallway wall streaking past
    ctx.save(); camera(ctx, 1.0 + 0.04 * ease(prog(lt, 0.4, 2.0)), 540, 960, (1 - u) * -1300, 0)
    doorway_back(ctx, t, push=ease(prog(t, S[3] + 2.6, S[3] + 5.6)), flicker=0.6)
    ctx.restore()
    if u < 1:
        setc(ctx, '#000000', 0.55 * (1 - u)); ctx.rectangle(0, 0, W, H); ctx.fill()
        setc(ctx, '#9FC4D8', 0.08 * (1 - u))
        for k in range(18):
            ctx.rectangle(0, (k * 131) % H, W, 6); ctx.fill()
    vignette_dark(ctx, 0.65)

def sc_hall(ctx, t):
    lt = t - S[4]
    ctx.save(); run_cam(ctx, t, 1.0 + 0.05 * ease(prog(lt, 0, 3.0)), 540, 960)
    hallway(ctx, t, cam_z=run_z(t), flicker=1.0, look_down=0.45 * ease(prog(lt, 3.6, 4.8)), bag_z=BAG_Z)
    ctx.restore()
    vignette_dark(ctx, 0.65)
    flash(ctx, lt, 0.2, 0.1)

def sc_run(ctx, t):
    lt = t - S[5]
    ctx.save(); run_cam(ctx, t, 1.0, 540, 960)
    jayden_pull(ctx, t, cam_z=run_z(t), turn=1.0 if lt > 0.15 else 0.0, talk=1.0 if lt < DURS[5] - 0.1 else 0.0, flicker=0.8)
    ctx.restore()
    vignette_dark(ctx, 0.6)

def sc_buzz(ctx, t):
    lt = t - S[6]
    k = prog(t, BUZZ_T, BUZZ_T + 0.1) * (1 - prog(t, BUZZ_T + 0.1, BUZZ_T + 0.6))
    ctx.save(); run_cam(ctx, t, 1.0 + 0.05 * ease(prog(lt, 0, DURS[6])), W / 2, 960, 0.6)
    ctx.translate(*shake_offset(t, 3 * k))
    phone_lock(ctx, t, time_str='10:26', date_str='Monday, December 7',
               notes=[(BUZZ_T, 'Jayden', 'now', WHY)], wake=ease(prog(lt, 0.0, 0.35)))
    ctx.restore()

def sc_why(ctx, t):
    lt = t - S[7]
    items = THREAD + [('stamp', 'Today 10:26 AM'), ('msg', WHY, False, S[7] - 0.4)]
    ctx.save(); run_cam(ctx, t, 1.0 + 0.1 * ease(prog(lt, 0, S[8] - S[7])), W / 2, 1250, 0.5)
    phone_thread(ctx, t, 'Jayden', items, clock='10:26', scroll=-560, highlight=(8,) if lt > 0.2 else ())
    ctx.restore()
    red_pulse(ctx, t, 0.06, 1.2)

def sc_nurse(ctx, t):
    lt = t - S[8]
    sl = prog(t, S[8], NURSE_STOP)
    ctx.save()
    if t < NURSE_STOP:
        run_cam(ctx, t, 1.0, 540, 960, 1.0 - sl)
    else:
        camera(ctx, 1.0 + 0.25 * ease(prog(t, NURSE_STOP, S[9])), 470, 820)
    nurse_door(ctx, t, slide=sl, jay=1.0, bang=amt(t, [NURSE_STOP + 0.4, NURSE_STOP + 0.75], 0.3), flicker=0.7)
    ctx.restore()
    vignette_dark(ctx, 0.6)

def sc_glass(ctx, t):
    lt = t - S[9]
    k = amt(t, BANG, 0.25)
    ctx.save(); camera(ctx, 1.08 + 0.12 * ease(prog(lt, 0, S[11] - S[9])), 540, 900, *shake_offset(t, 9 * k))
    shout = 1.0 if S[10] <= t < S[10] + DURS[10] + 0.1 else 0.0
    jayden_window(ctx, t, cry=0.8, talk=0.0 if shout else 0.8, shout=shout, palms=prog(lt, 0.05, 0.3),
                  look=(0.0, 0.05), lean=0.6 + 0.4 * shout, bg=nurse_room_bg, door_tone=(0.30, 0.42, 0.53), sway=0.7)
    ctx.restore()
    if shout:
        red_pulse(ctx, t, 0.12, 1.6)
    vignette_dark(ctx, 0.6)
    flash(ctx, t - S[10], 0.3, 0.1)

def sc_stop(ctx, t):
    lt = t - S[11]
    st = ease(prog(t, STOP_T - 0.3, STOP_T + 0.2))
    ctx.save(); run_cam(ctx, t, 1.0 + 0.12 * ease(prog(t, STOP_T, S[12])), 560, 1100, 1 - st)
    jayden_pull(ctx, t, cam_z=run_z(t), stop=st, flicker=1.0, frost=0.25 * st)
    ctx.restore()
    vignette_dark(ctx, 0.65 + 0.15 * st)

def sc_cold(ctx, t):
    lt = t - S[12]
    ctx.save(); camera(ctx, 1.0 + 0.15 * ease(prog(lt, 0, S[13] - S[12])), 540, 960)
    cold_grip(ctx, t, frost=ease(prog(t, *FROST)), flicker=1.0)
    ctx.restore()
    vignette_dark(ctx, 0.7)
    flash(ctx, lt, 0.2, 0.1)

def sc_stare(ctx, t):
    lt = t - S[13]
    u = ease(prog(lt, 0, S[14] - S[13]))
    ctx.save(); camera(ctx, 1.0 + 0.35 * u, 540, lerp(960, 830, u))
    jayden_stare(ctx, t, smile=ease(prog(lt, 0.4, 2.4)), flicker=1.0, lean=prog(lt, 1.0, 3.5))
    ctx.restore()
    vignette_dark(ctx, 0.75)

def sc_final(ctx, t):
    lt = t - S[14]
    ctx.save(); camera(ctx, 1.1 + 0.3 * ease(prog(lt, 0, END - S[14])), 560, 980)
    cold_grip(ctx, t, frost=1.0, tug=0.5 + 0.5 * math.sin(lt * 6) * prog(lt, 0.2, 0.6), squeeze=prog(lt, 0.8, 1.6), red=1.0)
    ctx.restore()
    red_pulse(ctx, t, 0.14, 1.6)
    vignette_dark(ctx, 0.8)

def sc_end(ctx, t):
    end_card(ctx, EP, t, 'PART 5?', 'WOULD YOU OPEN THE DOOR?')

TIMELINE = [
    (0, S[1], sc_recap, 1500),
    (S[1], S[2], sc_unlock, 1560),
    (S[2], WHIP, sc_grab, 1600),
    (WHIP, S[4], sc_back, 1720),
    (S[4], S[5], sc_hall, 1500),
    (S[5], S[6], sc_run, 1650),
    (S[6], S[7], sc_buzz, 1790),
    (S[7], S[8], sc_why, 1790),
    (S[8], S[9], sc_nurse, 1720),
    (S[9], S[11], sc_glass, 1640),
    (S[11], S[12], sc_stop, 1650),
    (S[12], S[13], sc_cold, 1560),
    (S[13], S[14], sc_stare, 1680),
    (S[14], END, sc_final, 1560),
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

def hall_echo(x):
    """a voice in a long empty hallway: a couple of soft slap-back echoes"""
    out = np.zeros(len(x) + int(0.5 * SR))
    for d, g in ((0.0, 1.0), (0.11, 0.22), (0.23, 0.12), (0.37, 0.06)):
        j = int(d * SR); out[j:j + len(x)] += g * x
    return out

def voice_track():
    voice = np.zeros(int(DUR * SR) + SR)
    for i in range(len(DURS)):
        x = load_audio(HERE / 'vo' / f'l{i:02d}.mp3')
        if i in DOOR_VOICE:
            x = door_filter(x)
        elif i in HALL_VOICE:
            x = hall_echo(x)
        j = int(S[i] * SR); voice[j:j + len(x)] += x[:len(voice) - j]
    return voice

def build_sfx():
    tr = Track(DUR)
    rng = np.random.default_rng(14)
    def click(t0, g=0.3, d=0.05):
        t = tr.t(d); tr.add(t0, rng.standard_normal(len(t)) * np.exp(-t * 120), g)
    def buzz(t0, g=0.25):
        t = tr.t(0.35); tr.add(t0, np.sin(2 * np.pi * 150 * t) * (np.sin(2 * np.pi * 18 * t) > 0) * np.exp(-t * 3), g)
    def whoosh(t0, d=0.45, g=0.3):
        t = tr.t(d); tr.add(t0, tr.lowpass(rng.standard_normal(len(t)), 12) * np.sin(np.pi * t / d), g)
    def hum(t0, d, g=0.06):
        """fluorescent hum that cuts out when the lights stutter"""
        t = tr.t(d)
        sig = np.sin(2 * np.pi * 120 * t) + 0.4 * np.sin(2 * np.pi * 240 * t)
        gate = np.array([hall_light(t0 + x) for x in t[::200]])
        gate = np.repeat(gate, 200)[:len(t)]
        tr.add(t0, sig * gate, g)
    def crackle(t0, d, g=0.12):
        t = tr.t(d); n = rng.standard_normal(len(t)) * (rng.random(len(t)) > 0.995)
        tr.add(t0, n * np.minimum(1, t / d * 2), g)
    tr.drone(0.0, DUR, 0.09)
    tr.stinger(0.15, 0.5)
    tr.heartbeat(0.2, S[1], bpm=110, gain=0.35)
    for b in (S[0] + 0.3, S[0] + 0.6):
        tr.knock(b, 0.5)
    tr.stinger(R2 - 0.05, 0.5)
    # the lock + the door
    click(UNLOCK[0] + 0.1, 0.2, 0.03); click(UNLOCK[1] - 0.05, 0.45, 0.05)
    whoosh(SWING, 0.5, 0.45); tr.stinger(SWING + 0.3, 0.55)
    whoosh(GRAB - 0.05, 0.4, 0.45)
    # running: sneakers on tile
    tr.steps(GRAB, S[3] - GRAB, every=0.22, gain=0.3)
    whoosh(WHIP, 0.45, 0.35)
    tr.stinger(S[3] + 3.4, 0.45)
    hum(S[4], S[12] - S[4], 0.05)
    tr.steps(S[4], S[8] + 1.7 - S[4], every=0.22, gain=0.3)
    tr.heartbeat(S[4], S[9] - S[4], bpm=135, gain=0.4)
    # the phone
    buzz(BUZZ_T); buzz(BUZZ_T + 0.45, 0.18)
    click(S[7] - 0.4, 0.2, 0.03)
    tr.stinger(S[7] + 0.05, 0.5)
    # stopping at the nurse's office + the pounding
    tr.stinger(NURSE_STOP - 0.05, 0.7)
    for b in BANG + [NURSE_STOP + 0.4, NURSE_STOP + 0.75]:
        tr.knock(b, 0.9)
    tr.stinger(S[10] + 0.02, 0.8)
    # he stops; the cold
    tr.steps(S[11], STOP_T - S[11], every=0.22, gain=0.3)
    tr.buf[int((STOP_T + 0.05) * SR):int(S[12] * SR)] *= 0.25
    t = tr.t(S[13] - FROST[0]); tr.add(FROST[0], np.sin(2 * np.pi * 2600 * t) * 0.04 * np.minimum(1, t / 2.0), 0.25)
    crackle(FROST[0], FROST[1] - FROST[0] + 1.0, 0.3)
    tr.heartbeat(S[12], END - S[12], bpm=150, gain=0.55)
    tr.stinger(S[13] + 0.3, 0.55)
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
