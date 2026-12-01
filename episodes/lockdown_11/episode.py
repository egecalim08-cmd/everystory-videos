"""Lockdown — Part 11 (cinematic 2.5D).

Usage (from the repo root, after tools/setup.sh):
  python3 episodes/lockdown_11/episode.py stills      # QA frames -> out/stills
  python3 episodes/lockdown_11/episode.py video       # full render + audio mix -> out/final.mp4

All lines are the narrator (Callum). Your text and the unknown number's reply are shown in the iMessage thread and
read by the narrator. New sets (engine/lock_sets.py): gym_from_above, library_window; gym_entrance gained
mom_walk / mom_up / mom_dx / officer_up / dark_phone.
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
TEXT = ["Your mom is two steps from the gym. The cop holding the door has white eyes.",
        "You text the number that says it's her.",
        "Mom. Don't go in the gym.",
        "Delivered. Not read.",
        "Maya points. The library windows look right down at the gym.",
        "You can't shout. They come to sound.",
        "So you press your flashlight to the glass. On. Off. On.",
        "At the door, your mom stops. She looks up.",
        "She sees you. She steps out of the line.",
        "Then the cop turns his head. Slowly. Up to your window.",
        "Your phone buzzes. Unknown number.",
        "Sweetie, I can't see you. Which room are you in?",
        "But your mom is staring right at you. Her hands are empty.",
        "So who has been texting you?"]
EP = Episode(TEXT, DURS, gaps={0: 0.1, 1: 0.1, 2: 0.4, 3: 0.5, 4: 0.12, 5: 0.15, 6: 0.2, 7: 0.1, 8: 0.15,
                               9: 0.2, 10: 0.1, 11: 1.2, 12: 0.2})
EP.end += 0.8; EP.dur += 0.8          # hold on the phone glow in the doorway before the end card
S, DURS, END, DUR = EP.S, EP.durs, EP.end, EP.dur
cine = Cine()

UNKNOWN = '+1 (555) 014-0192'
TXT1 = "Sweetie, it's Mom. Dropped my phone at the gate. I'm okay."
TXT2 = 'Police are moving all the parents inside. Into the gym.'
MINE = "MOM DON'T GO IN THE GYM"
REPLY = "Sweetie, I can't see you. Which room are you in?"
TYPE0, TYPE1 = S[1] + 1.0, S[2] + 1.6
SEND = S[2] + DURS[2] + 0.05
DELIV = S[3] + 0.15
READ = S[10] + 0.35
REPLY_T = S[11] + 0.05
HOOK_CUT = S[0] + 2.75                   # mom -> the cop's white eyes
WIN_CUT = S[4] + 2.0                     # Maya pointing -> the window
COP_CUT = S[9] + 3.3                     # ground level -> from above, his face up at you
MOM_W = 12.95                            # Mom's frozen walk value (x = 697, two steps from the doorway)
FL_ON1 = S[6] + 4.05; FL_OFF = S[6] + 4.6; FL_ON2 = S[6] + 5.1
MOM_TOP = (700, 840)                     # Mom seen from the window
MOM_OUT = (590, 930)                     # ...after she steps out of the line

def flash_state(t):
    """your flashlight: on / off / on, then held on."""
    if t < FL_ON1:
        return 0.0
    if t < FL_OFF:
        return 1.0
    if t < FL_ON2:
        return 0.0
    return 1.0

def mom_pos(t):
    u = ease(prog(t, S[8] + 1.55, S[8] + 2.7))
    return (lerp(MOM_TOP[0], MOM_OUT[0], u), lerp(MOM_TOP[1], MOM_OUT[1], u))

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

def thread(ctx, t, keyboard=0.0, scroll=0.0):
    items = [('stamp', 'Today 10:35 AM'),
             ('msg', TXT1, False, 0.0),
             ('msg', TXT2, False, 0.0),
             ('msg', MINE, True, SEND)]
    items.append(('receipt', 'Read 10:37 AM' if t >= READ else 'Delivered', DELIV))
    items.append(('msg', REPLY, False, REPLY_T, True))
    typing = MINE if TYPE0 <= t < SEND else ''
    phone_thread(ctx, t, UNKNOWN, items, typing_text=typing, typed=prog(t, TYPE0, TYPE1), scroll=scroll,
                 clock='10:37', keyboard=keyboard)

# ---------------------------------------------------------------- scenes
def sc_hook(ctx, t):
    lt = t - S[0]
    walk = 12.35 + 0.22 * t                                  # slow motion, two steps from the dark doorway
    if t < HOOK_CUT:
        ctx.save(); camera(ctx, 1.5 + 0.25 * ease(prog(lt, 0, 2.7)), 760, 1250)
        gym_entrance(ctx, t, walk=walk, officer_eyes=1.0, officer_arm=0.3)
        ctx.restore()
        vignette_dark(ctx, 0.62)
        red_pulse(ctx, t, 0.12, 1.0)
        flash(ctx, lt, 0.4, 0.18)
        return
    lc = t - HOOK_CUT
    ctx.save(); camera(ctx, 3.1 + 0.35 * ease(prog(lc, 0, S[1] - HOOK_CUT)), 915, 1110, *shake_offset(t, 2))
    gym_entrance(ctx, t, walk=walk, officer_eyes=1.0, officer_arm=0.3)
    ctx.restore()
    vignette_dark(ctx, 0.7)
    red_pulse(ctx, t, 0.18, 1.1)
    flash(ctx, lc, 0.35, 0.12)

def sc_type(ctx, t):
    thread(ctx, t, keyboard=ease(prog(t, S[1] + 0.15, S[1] + 0.6)), scroll=-SCROLL_KB if t >= SEND else -SCROLL_KB0)

def sc_delivered(ctx, t):
    lt = t - S[3]
    z = 1.0 + 0.32 * ease(prog(lt, 0.0, 0.7))
    ctx.save(); camera(ctx, z, 700, 900)
    thread(ctx, t, keyboard=1.0, scroll=-SCROLL_KB)
    ctx.restore()
    vignette_dark(ctx, 0.35 * ease(prog(lt, 0.6, 2.0)))

def sc_maya(ctx, t):
    """Maya, close, pointing past you at the windows"""
    lt = t - S[4]
    def bg(b, t):
        camera(b, 1.25, 560, 950)
        library_dark(b, t, beam=0.55)
    def fg(c, t):
        camera(c, 1.0 + 0.05 * ease(prog(lt, 0, WIN_CUT - S[4])), W / 2, 1000)
        m = default_pose()
        u = ease(prog(lt, 0.15, 0.6))
        m.update(look=(1.0, -0.25), brow=0.6, blink=blink_at(t, 2), arm_f=lerp(0.1, 1.95, u), elbow_f=lerp(0.2, 0.0, u),
                 tilt=-0.05 * u)
        draw_character(c, 400, 2230, 2.6, 'maya', m, facing=1)
        dim(c, 0.25)
    cine.frame(ctx, t, bg, fg, blur=6, rim=('#CFE6F0', 0.45, -6, -5), dust=0.3, vig=0.7)

def view(t, mom_up=0.0, officer_up=0.0, fl=0.0, dark_phone=0.0):
    return lambda c: gym_from_above(c, t, mom=mom_pos(t), mom_up=mom_up, officer_up=officer_up, flash=fl, people=0.0,
                                    dark_phone=dark_phone)

def sc_window(ctx, t):
    lt = t - WIN_CUT
    ctx.save(); camera(ctx, 1.0 + 0.12 * ease(prog(lt, 0, S[5] - WIN_CUT)), 600, 900)
    library_window(ctx, t, view(t))
    ctx.restore()
    vignette_dark(ctx, 0.5)

def sc_listen(ctx, t):
    lt = t - S[5]
    ctx.save(); camera(ctx, 1.15 + 0.2 * ease(prog(lt, 0, DURS[5])), 380, 900)
    library_doors(ctx, t, silhouette=1.0, feet=1.0, eyes=1.0, lean=0.5 + 0.3 * ease(prog(lt, 0.3, 2.5)),
                  twitch=1.0 if 1.4 < lt < 1.7 else 0.0)
    ctx.restore()
    vignette_dark(ctx, 0.78)
    red_pulse(ctx, t, 0.1, 0.8)

def sc_flash(ctx, t):
    lt = t - S[6]
    fl = flash_state(t)
    z = 1.0 + 0.18 * ease(prog(lt, 0.0, 3.6))
    ctx.save(); camera(ctx, z, 640, 1050)
    library_window(ctx, t, view(t, fl=fl), phone=prog(lt, 0.4, 1.3), flash=fl)
    ctx.restore()
    vignette_dark(ctx, 0.5)

def sc_mom_stop(ctx, t):
    """ground level: Mom stops a step from the door and tips her face up into your blinking light"""
    lt = t - S[7]
    ctx.save(); camera(ctx, 1.9 + 0.2 * ease(prog(lt, 0, DURS[7])), 720, 1300)
    gym_entrance(ctx, t, walk=MOM_W, mom_walk=MOM_W - 0.6 + 0.6 * prog(lt, 0.0, 1.5), mom_up=prog(lt, 1.5, 2.3), officer_eyes=1.0, officer_arm=0.3)
    blink = 1.0 if (t * 2.2) % 1 < 0.55 else 0.25
    glow(ctx, 700, 1190, 260, '#FFF4D6', 0.35 * blink * ease(prog(lt, 1.2, 1.8)))
    ctx.restore()
    vignette_dark(ctx, 0.6)

def sc_mom_sees(ctx, t):
    lt = t - S[8]
    mx, my = mom_pos(t)
    ctx.save(); camera(ctx, 1.25 + 0.12 * ease(prog(lt, 0, DURS[8])), mx + 40, my - 60)
    library_window(ctx, t, view(t, mom_up=1.0, fl=1.0), phone=1.0, flash=1.0)
    ctx.restore()
    vignette_dark(ctx, 0.5)

def sc_cop(ctx, t):
    lt = t - S[9]
    if t < COP_CUT:
        ctx.save(); camera(ctx, 3.0 + 0.3 * ease(prog(lt, 0, 3.3)), 915, 1120)
        gym_entrance(ctx, t, walk=MOM_W, mom_walk=MOM_W, mom_up=1.0, mom_dx=-120, officer_eyes=1.0, officer_arm=0.3,
                     officer_up=prog(lt, 0.9, 3.2))
        ctx.restore()
        vignette_dark(ctx, 0.7)
        red_pulse(ctx, t, 0.15, 1.0)
        return
    lc = t - COP_CUT
    ctx.save(); camera(ctx, 2.9 + 0.3 * ease(prog(lc, 0, S[10] - COP_CUT)), 860, 730, *shake_offset(t, 2))
    library_window(ctx, t, view(t, mom_up=1.0, officer_up=1.0, fl=1.0), phone=1.0, flash=1.0)
    ctx.restore()
    vignette_dark(ctx, 0.6)
    red_pulse(ctx, t, 0.2, 1.2)
    flash(ctx, lc, 0.35, 0.12)

def sc_buzz(ctx, t):
    z = 1.0
    if t > S[11] - 0.3:
        z = 1.0 + 0.2 * ease(prog(t, S[11] - 0.3, S[11] + 0.6))
    ctx.save(); camera(ctx, z, W / 2, 1150)
    thread(ctx, t, keyboard=0.0, scroll=-SCROLL_FULL)
    ctx.restore()

def sc_stare(ctx, t):
    """ground level, wide on Mom: out of the line, face up at your window, both hands empty at her sides"""
    lt = t - S[12]
    ctx.save(); camera(ctx, 1.55 + 0.15 * ease(prog(lt, 0, DURS[12])), 640, 1300)
    gym_entrance(ctx, t, walk=MOM_W, mom_walk=MOM_W, mom_up=1.0, mom_dx=-120, officer_eyes=1.0, officer_arm=0.3, officer_up=1.0)
    glow(ctx, 580, 1190, 240, '#FFF4D6', 0.3)
    ctx.restore()
    vignette_dark(ctx, 0.6)

def sc_who(ctx, t):
    """push past the officer into the black doorway: a phone screen glowing, grey fingers, white eyes"""
    lt = t - S[13]
    ctx.save(); camera(ctx, 2.0 + 0.9 * ease(prog(lt, 0, END - S[13])), 850, 1160, *shake_offset(t, 2))
    gym_entrance(ctx, t, walk=MOM_W, mom_walk=MOM_W, mom_up=1.0, mom_dx=-120, officer_eyes=1.0, officer_arm=0.3, officer_up=1.0,
                 dark_phone=ease(prog(lt, 0.3, 1.0)))
    ctx.restore()
    vignette_dark(ctx, 0.75)
    red_pulse(ctx, t, 0.2, 1.1)
    flash(ctx, lt, 0.4, 0.15)

def sc_end(ctx, t):
    end_card(ctx, EP, t, 'PART 12?', 'LOCKDOWN')

SCROLL_KB0 = 90     # tuned from stills: thread pulled up so the newest bubble sits above the keyboard
SCROLL_KB = 300
SCROLL_FULL = 0

TIMELINE = [
    (0, S[1], sc_hook, 1440),
    (S[1], S[3], sc_type, 1700),
    (S[3], S[4], sc_delivered, 1700),
    (S[4], WIN_CUT, sc_maya, 1720),
    (WIN_CUT, S[5], sc_window, 1640),
    (S[5], S[6], sc_listen, 1700),
    (S[6], S[7], sc_flash, 1700),
    (S[7], S[8], sc_mom_stop, 1700),
    (S[8], S[9], sc_mom_sees, 1700),
    (S[9], S[10], sc_cop, 1700),
    (S[10], S[12], sc_buzz, 1760),
    (S[12], S[13], sc_stare, 1700),
    (S[13], END, sc_who, 1700),
    (END, DUR + 1, sc_end, None),
]

# ---------------------------------------------------------------- audio
def voice_track():
    voice = np.zeros(int(DUR * SR) + SR)
    for i in range(len(DURS)):
        x = load_audio(HERE / 'vo' / f'l{i:02d}.mp3')
        j = int(S[i] * SR); voice[j:j + len(x)] += x[:len(voice) - j]
    return voice

def build_sfx():
    tr = Track(DUR)
    tr.drone(0, END, 0.08)
    rng = np.random.default_rng(11)
    def ding(t0, f=1320, g=0.08):
        t = tr.t(0.5); tr.add(t0, np.sin(2 * np.pi * f * t) * np.exp(-t * 7), g)
    def tritone(t0, g=0.08):
        for k, f in enumerate((1568, 1319, 1047)):
            ding(t0 + k * 0.09, f, g)
    def tap(t0, g=0.05):
        t = tr.t(0.04); tr.add(t0, rng.standard_normal(len(t)) * np.exp(-t * 160), g)
    def whoosh(t0, g=0.12):
        t = tr.t(0.35); n = tr.lowpass(rng.standard_normal(len(t)), 8) * np.sin(np.pi * t / 0.35)
        tr.add(t0, n * 2, g)
    def click(t0, g=0.25):
        t = tr.t(0.03); tr.add(t0, np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 200), g)
    tr.stinger(0.1, 0.75)
    tr.steps(0.3, HOOK_CUT - 0.3, every=0.62, gain=0.16)                      # slow steps on the concrete
    tr.stinger(HOOK_CUT, 0.6)
    tr.heartbeat(HOOK_CUT, S[4] - HOOK_CUT, bpm=104, gain=0.5)
    k = 0; tt = TYPE0
    while tt < TYPE1:
        tap(tt); tt += 0.09 + 0.06 * ((k * 7) % 3) / 2; k += 1
    whoosh(SEND, 0.14)
    ding(DELIV, 880, 0.03)
    tr.heartbeat(S[5], S[7] - S[5], bpm=112, gain=0.5)
    for t0 in (FL_ON1, FL_OFF, FL_ON2):
        click(t0, 0.3)
    tr.stinger(S[7] + 1.55, 0.5)                                              # she looks up
    tr.heartbeat(S[8], S[10] - S[8], bpm=124, gain=0.55)
    tr.stinger(COP_CUT, 0.8)
    tr.buzz(S[10] + 0.05, 0.5, 0.2)
    tritone(REPLY_T, 0.08)
    tr.heartbeat(S[11], S[13] - S[11], bpm=132, gain=0.55)
    tr.stinger(S[12], 0.5)
    tr.stinger(S[13] + 0.3, 0.85)
    tr.heartbeat(S[13], END - S[13], bpm=144, gain=0.6)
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
