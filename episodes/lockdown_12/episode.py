"""Lockdown — Part 12 (cinematic 2.5D). The second-to-last part: the infected pour out of the gym, all turn at once,
Maya works out that they are one thing, and something whispers from inside the library.

Usage (from the repo root, after tools/setup.sh):
  python3 episodes/lockdown_12/episode.py stills      # QA frames -> out/stills
  python3 episodes/lockdown_12/episode.py video       # full render + audio mix -> out/final.mp4

All lines are the narrator (Callum); Maya's and Reyes's lines are whispered takes. The unknown number's new text is
shown in the iMessage thread and read by the narrator. The last word ("Sweetie.") gets a breathy, pitched-down
"something in the dark" treatment. New in engine/lock_sets.py: gym_from_above gained officer_walk / doors_open /
horde / horde_up; library_doors gained crowd / rattle; library_dark gained figure / eyes / lean.
"""
import json, math, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'engine'))
import numpy as np
import cairo
from engine import *
from lock_sets import *
from cine import Episode, Cine, word_captions, grade, end_card, render_stills, render_video, load_audio, mix_audio, mux
from sfx import Track, SR

OUT = HERE / 'out'
DURS = json.load(open(HERE / 'vo' / 'durs.json'))
TEXT = ["Something in the gym has been texting you as your mom.",
        "Below, the cop at the door starts walking. Toward the library.",
        "Behind him, the gym doors swing open.",
        "They pour out. Students. Teachers. Parents.",
        "And every single head turns up to your window.",
        "Not one by one. At the exact same moment.",
        "Maya's voice shakes.",
        '"It\'s not a lot of them. It\'s one thing."',
        '"What one hears, they all hear."',
        "Your phone buzzes.",
        "I see your light, sweetie. Stay right there.",
        "Then the library doors start to shake.",
        "Reyes grabs his keys.",
        '"Then we give it something else to hear."',
        "But from the dark between the shelves behind you, someone whispers...",
        '"Sweetie."']
EP = Episode(TEXT, DURS, gaps={0: 0.1, 1: 0.12, 2: 0.1, 3: 0.12, 4: 0.15, 5: 0.25, 6: 0.1, 7: 0.15, 8: 0.25,
                               9: 0.1, 10: 0.8, 11: 0.2, 12: 0.1, 13: 0.35, 14: 0.5})
EP.end += 0.9; EP.dur += 0.9          # hold on the white eyes before the end card
S, DURS, END, DUR = EP.S, EP.durs, EP.end, EP.dur
cine = Cine()

UNKNOWN = '+1 (555) 014-0192'
TXT1 = "Sweetie, it's Mom. Dropped my phone at the gate. I'm okay."
TXT2 = 'Police are moving all the parents inside. Into the gym.'
MINE = "MOM DON'T GO IN THE GYM"
REPLY = "Sweetie, I can't see you. Which room are you in?"
REPLY2 = "I see your light, sweetie. Stay right there."
REPLY2_T = S[10] + 0.05

HOOK_CUT = S[0] + 1.9                    # the phone in the doorway -> from above
DOORS_T = S[2] + 0.5                     # the left door swings open
HORDE0 = S[2] + 1.2                      # first of them step out
HORDE1 = S[4] + 0.6                      # all of them out
TURN = S[4] + 1.55                       # every face tips up, the same frame
WIN_CUT = S[8]                           # Maya -> through the window: all of them, faces up
SHELF_CUT = S[14] + 2.3                  # your face -> the aisle behind you
MOM_A = (590, 930)                       # where Part 11 left her
MOM_B = (300, 1330)                      # behind the cruiser

def mom_pos(t):
    u = ease(prog(t, S[2] + 0.8, S[3] + 2.6))
    return (lerp(MOM_A[0], MOM_B[0], u), lerp(MOM_A[1], MOM_B[1], u))

def horde_amt(t):
    return prog(t, HORDE0, HORDE1)

def up_amt(t):
    return prog(t, TURN, TURN + 0.12)

def view(t, **kw):
    args = dict(mom=mom_pos(t), mom_up=1.0, officer_up=1.0, flash=0.0, people=0.0, officer_walk=prog(t, S[1] + 0.4, S[3] + 1.5),
                doors_open=prog(t, DOORS_T, DOORS_T + 0.5), horde=horde_amt(t), horde_up=up_amt(t))
    args.update(kw)
    return lambda c: gym_from_above(c, t, **args)

# ---------------------------------------------------------------- helpers
def dim(c, a):
    setc(c, '#050A18', a); c.set_operator(cairo.OPERATOR_ATOP); c.paint(); c.set_operator(cairo.OPERATOR_OVER)

def vignette_dark(ctx, a=0.75):
    g = cairo.RadialGradient(W / 2, H * 0.45, H * 0.2, W / 2, H * 0.45, H * 0.75)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, a)
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()

def red_pulse(ctx, t, base=0.35, rate=1.3):
    pulse = 0.5 + 0.5 * math.sin(t * 2 * math.pi * rate)
    g = cairo.RadialGradient(W / 2, H / 2, H * 0.25, W / 2, H / 2, H * 0.7)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0.3, 0, 0, base + 0.25 * pulse)
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()

def flash(ctx, lt, a=0.25, d=0.12):
    if 0 <= lt < d:
        setc(ctx, '#FFFFFF', a * (1 - lt / d)); ctx.rectangle(0, 0, W, H); ctx.fill()

def whisper_mouth(t, active):
    return 0.55 * talk_at(t, active)

def thread(ctx, t, scroll=0.0):
    items = [('stamp', 'Today 10:35 AM'),
             ('msg', TXT1, False, 0.0),
             ('msg', TXT2, False, 0.0),
             ('msg', MINE, True, 0.0),
             ('receipt', 'Read 10:37 AM', 0.0),
             ('msg', REPLY, False, 0.0),
             ('msg', REPLY2, False, REPLY2_T, True)]
    phone_thread(ctx, t, UNKNOWN, items, scroll=scroll, clock='10:39', keyboard=0.0)

# ---------------------------------------------------------------- scenes
def sc_hook(ctx, t):
    lt = t - S[0]
    if t < HOOK_CUT:
        ctx.save(); camera(ctx, 2.2 + 0.6 * ease(prog(lt, 0, HOOK_CUT - S[0])), 850, 1160, *shake_offset(t, 1.5))
        gym_entrance(ctx, t, walk=12.95, mom_walk=12.95, mom_up=1.0, mom_dx=-120, officer_eyes=1.0, officer_arm=0.3,
                     officer_up=1.0, dark_phone=1.0)
        ctx.restore()
        vignette_dark(ctx, 0.72)
        red_pulse(ctx, t, 0.18, 1.1)
        flash(ctx, lt, 0.4, 0.15)
        return
    lc = t - HOOK_CUT
    ctx.save(); camera(ctx, 1.55 - 0.15 * ease(prog(lc, 0, S[1] - HOOK_CUT)), 720, 820)
    library_window(ctx, t, view(t, dark_phone=1.0), phone=0.0)
    ctx.restore()
    vignette_dark(ctx, 0.55)
    flash(ctx, lc, 0.3, 0.12)

def sc_walk(ctx, t):
    """from the window: the officer leaves the door and walks straight at the building, face still up at you"""
    lt = t - S[1]
    ow = ease(prog(t, S[1] + 0.4, S[3] + 1.5))
    ctx.save(); camera(ctx, 1.6 + 0.2 * ease(prog(lt, 0, DURS[1])), lerp(880, 820, ow), lerp(780, 1250, ow))
    library_window(ctx, t, view(t))
    ctx.restore()
    vignette_dark(ctx, 0.6)
    red_pulse(ctx, t, 0.1, 0.9)

def sc_doors(ctx, t):
    """close on the gym doors from above: the second door swings open, the first of them step into the light"""
    lt = t - S[2]
    ctx.save(); camera(ctx, 2.3 - 0.3 * ease(prog(lt, 0, DURS[2])), 720, 640, *shake_offset(t, 1.0 if lt > 0.5 else 0))
    view(t)(ctx)
    ctx.restore()
    vignette_dark(ctx, 0.65)
    flash(ctx, t - DOORS_T, 0.3, 0.12)

def sc_pour(ctx, t):
    """wide: they spread across the concrete; Mom backs away behind the cruiser"""
    lt = t - S[3]
    ctx.save(); camera(ctx, 1.25 - 0.15 * ease(prog(lt, 0, DURS[3])), 620, 1000)
    library_window(ctx, t, view(t))
    ctx.restore()
    vignette_dark(ctx, 0.55)
    red_pulse(ctx, t, 0.08, 0.8)

def sc_turn(ctx, t):
    """all the backs of their heads... then, the same frame, every face up at you"""
    lt = t - S[4]
    z = 1.1 + 0.08 * ease(prog(lt, 0, TURN - S[4]))
    if t >= TURN:
        z = 1.35 + 0.15 * ease(prog(t, TURN, S[5]))
    ctx.save(); camera(ctx, z, 700, 1080, *(shake_offset(t, 2) if t >= TURN else (0, 0)))
    view(t)(ctx)
    ctx.restore()
    vignette_dark(ctx, 0.6)
    if t >= TURN:
        red_pulse(ctx, t, 0.15, 1.0)
    flash(ctx, t - TURN, 0.45, 0.15)

def sc_faces(ctx, t):
    lt = t - S[5]
    ctx.save(); camera(ctx, 1.0 + 0.25 * ease(prog(lt, 0, S[6] - S[5])), W / 2, 900)
    faces_up(ctx, t, zoom=1.0, seed=14)
    ctx.restore()
    vignette_dark(ctx, 0.7)
    red_pulse(ctx, t, 0.12, 0.9)

def sc_maya(ctx, t):
    """Maya, close, pale in the window light, whispering"""
    lt = t - S[6]
    talking = (S[7] <= t < S[7] + DURS[7]) or (S[8] <= t < S[8] + DURS[8])
    def bg(b, t):
        camera(b, 1.25, 560, 950)
        library_dark(b, t, beam=0.55)
    def fg(c, t):
        camera(c, 1.0 + 0.08 * ease(prog(lt, 0, WIN_CUT - S[6])), W / 2, 1000)
        m = default_pose()
        tremble = 0.015 * math.sin(t * 23)
        m.update(look=(-1.0, 0.1), brow=0.95, blink=blink_at(t, 2), mouth=whisper_mouth(t, talking),
                 tilt=0.04 + tremble, arm_f=0.15, elbow_f=0.2)
        draw_character(c, 560, 2260, 2.6, 'maya', m, facing=-1)
        dim(c, 0.2)
    cine.frame(ctx, t, bg, fg, blur=6, rim=('#CFE6F0', 0.55, 6, -5), dust=0.3, vig=0.7)

def sc_hear(ctx, t):
    """through the window again: every face still turned up, in the exact same tilt"""
    lt = t - S[8]
    ctx.save(); camera(ctx, 1.05 + 0.18 * ease(prog(lt, 0, S[9] - S[8])), 640, 1050)
    library_window(ctx, t, view(t))
    ctx.restore()
    vignette_dark(ctx, 0.55)
    red_pulse(ctx, t, 0.1, 0.9)

def sc_phone(ctx, t):
    lt = t - S[9]
    z = 1.0 + (0.05 * math.sin(t * 60) * (1 - prog(lt, 0, 0.6)) if lt < 0.6 else 0.0)
    if t > REPLY2_T:
        z = 1.0 + 0.22 * ease(prog(t, REPLY2_T, REPLY2_T + 0.8))
    ctx.save(); camera(ctx, z, W / 2, 1250)
    thread(ctx, t, scroll=-SCROLL)
    ctx.restore()

def sc_shake(ctx, t):
    lt = t - S[11]
    r = 0.4 + 0.6 * ease(prog(lt, 0, 1.2))
    ctx.save(); camera(ctx, 1.05 + 0.15 * ease(prog(lt, 0, DURS[11])), 540, 1000, *shake_offset(t, 3 * r))
    library_doors(ctx, t, silhouette=0.0, feet=1.0, crowd=ease(prog(lt, 0, 0.6)), rattle=r)
    ctx.restore()
    vignette_dark(ctx, 0.75)
    red_pulse(ctx, t, 0.15, 1.2)
    for k in range(4):
        flash(ctx, lt - (0.3 + k * 0.62), 0.18, 0.08)

def sc_keys(ctx, t):
    lt = t - S[12]
    ctx.save(); camera(ctx, 1.1, 540, 900, *shake_offset(t, 1.0))
    keys_close(ctx, t, grab=prog(lt, 0.15, 0.9), freeze=0.0)
    ctx.restore()
    vignette_dark(ctx, 0.6)

def sc_reyes(ctx, t):
    """Reyes, close, keys in his fist, whispering the plan"""
    lt = t - S[13]
    def bg(b, t):
        camera(b, 1.6, 540, 820, *shake_offset(t, 1.5))
        library_doors(b, t, silhouette=0.0, crowd=1.0, rattle=0.6)
    def fg(c, t):
        camera(c, 1.0 + 0.06 * ease(prog(lt, 0, S[14] - S[13])), W / 2, 1100)
        p = default_pose()
        p.update(look=(1, 0.05), brow=0.9, blink=blink_at(t, 6), mouth=whisper_mouth(t, lt < DURS[13]),
                 arm_f=0.45, elbow_f=1.5)
        draw_character(c, 470, 2200, 2.3, 'reyes', p, facing=1)
        dim(c, 0.25)
    cine.frame(ctx, t, bg, fg, blur=6, rim=('#CFE6F0', 0.45, 6, -4), dust=0.25, vig=0.72)

def sc_behind(ctx, t):
    """you, close, in the window light, freeze; your eyes slide toward the dark behind you"""
    lt = t - S[14]
    def bg(b, t):
        camera(b, 1.3, 545, 1000)
        library_dark(b, t, beam=0.4)
    def fg(c, t):
        camera(c, 1.0 + 0.1 * ease(prog(lt, 0, SHELF_CUT - S[14])), W / 2, 1050)
        p = default_pose()
        u = ease(prog(lt, 0.9, 1.7))
        p.update(look=(lerp(1.0, -1.0, u), 0.05), brow=0.6 + 0.4 * u, blink=0.0 if lt > 0.8 else blink_at(t, 1),
                 tilt=-0.05 * u)
        draw_character(c, 540, 2300, 2.6, 'you', p, facing=1)
        dim(c, 0.3)
    cine.frame(ctx, t, bg, fg, blur=7, rim=('#CFE6F0', 0.5, -6, -5), dust=0.3, vig=0.75)

def sc_shelves(ctx, t):
    """POV into the aisle behind you: something standing just outside the daylight"""
    lc = t - SHELF_CUT
    ctx.save(); camera(ctx, 1.2 + 0.5 * ease(prog(lc, 0, S[15] - SHELF_CUT)), 575, 1050)
    library_dark(ctx, t, beam=0.45, figure=ease(prog(lc, 0.5, 2.2)), eyes=0.0)
    ctx.restore()
    vignette_dark(ctx, 0.8)

def sc_eyes(ctx, t):
    lt = t - S[15]
    ctx.save(); camera(ctx, 1.7 + 1.6 * ease(prog(lt, 0, END - S[15])), 575, 980, *shake_offset(t, 1.5 * prog(lt, 0.2, 1.0)))
    library_dark(ctx, t, beam=0.45, figure=1.0, eyes=prog(lt, 0.15, 0.4), lean=prog(lt, 0.0, 1.2))
    ctx.restore()
    vignette_dark(ctx, 0.85)
    red_pulse(ctx, t, 0.12, 1.0)

def sc_end(ctx, t):
    end_card(ctx, EP, t, 'PART 13?', 'LOCKDOWN')

SCROLL = 300

TIMELINE = [
    (0, S[1], sc_hook, 1440),
    (S[1], S[2], sc_walk, 1640),
    (S[2], S[3], sc_doors, 1640),
    (S[3], S[4], sc_pour, 1640),
    (S[4], S[5], sc_turn, 1640),
    (S[5], S[6], sc_faces, 1700),
    (S[6], WIN_CUT, sc_maya, 1720),
    (WIN_CUT, S[9], sc_hear, 1640),
    (S[9], S[11], sc_phone, 1760),
    (S[11], S[12], sc_shake, 1720),
    (S[12], S[13], sc_keys, 1640),
    (S[13], S[14], sc_reyes, 1720),
    (S[14], SHELF_CUT, sc_behind, 1720),
    (SHELF_CUT, S[15], sc_shelves, 1700),
    (S[15], END, sc_eyes, 1700),
    (END, DUR + 1, sc_end, None),
]

# ---------------------------------------------------------------- audio
def creature(x):
    """'Sweetie.' from the dark: pitched down, breathy, a little reverb"""
    n = len(x)
    idx = np.arange(0, n, 0.86)                       # resample -> lower and slower
    y = np.interp(idx, np.arange(n), x)
    rev = np.zeros(len(y) + int(0.3 * SR))
    for d, g in ((0.0, 1.0), (0.045, 0.45), (0.11, 0.3), (0.19, 0.18), (0.27, 0.1)):
        j = int(d * SR); rev[j:j + len(y)] += g * y
    return rev * 0.9

def voice_track():
    voice = np.zeros(int(DUR * SR) + SR)
    for i in range(len(DURS)):
        x = load_audio(HERE / 'vo' / f'l{i:02d}.mp3')
        if i == 15:
            x = creature(x)
        j = int(S[i] * SR); voice[j:j + len(x)] += x[:len(voice) - j]
    return voice

def build_sfx():
    tr = Track(DUR)
    tr.drone(0, END, 0.09)
    rng = np.random.default_rng(12)
    def ding(t0, f=1320, g=0.08):
        t = tr.t(0.5); tr.add(t0, np.sin(2 * np.pi * f * t) * np.exp(-t * 7), g)
    def tritone(t0, g=0.08):
        for k, f in enumerate((1568, 1319, 1047)):
            ding(t0 + k * 0.09, f, g)
    def bang(t0, g=0.5):
        t = tr.t(0.4)
        n = tr.lowpass(rng.standard_normal(len(t)), 6) * np.exp(-t * 14)
        tr.add(t0, n * 3 + np.sin(2 * np.pi * 70 * t) * np.exp(-t * 10), g)
    def shuffle(t0, d, g=0.12):
        t = tr.t(d)
        n = tr.lowpass(rng.standard_normal(len(t)), 10) * (0.6 + 0.4 * np.sin(2 * np.pi * 2.2 * t) ** 2)
        tr.add(t0, n * 2, g)
    tr.stinger(0.1, 0.75)
    tr.heartbeat(0.2, S[2] - 0.2, bpm=100, gain=0.45)
    tr.steps(S[1] + 0.4, S[3] + 1.5 - (S[1] + 0.4), every=0.58, gain=0.14)       # the officer's steps
    bang(DOORS_T, 0.4)
    shuffle(HORDE0, TURN - HORDE0, 0.12)                                          # many feet on concrete
    tr.stinger(TURN, 1.0)                                                         # every head, at once
    tr.heartbeat(TURN, S[6] - TURN, bpm=128, gain=0.55)
    tr.heartbeat(S[6], S[9] - S[6], bpm=112, gain=0.45)
    tr.buzz(S[9] + 0.05, 0.5, 0.2)
    tritone(REPLY2_T, 0.08)
    tr.stinger(REPLY2_T + 1.6, 0.6)
    for k in range(4):
        bang(S[11] + 0.3 + k * 0.62, 0.55)
    for k in range(5):
        bang(S[12] + 0.2 + k * 0.65, 0.3)
    tr.heartbeat(S[11], S[14] - S[11], bpm=140, gain=0.55)
    for k in range(3):
        bang(S[13] + 0.3 + k * 0.7, 0.25)
    tr.stinger(S[15] + 0.15, 0.9)
    tr.heartbeat(S[15], END - S[15], bpm=150, gain=0.55)
    tr.stinger(END, 0.9)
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
