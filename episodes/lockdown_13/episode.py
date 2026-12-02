"""Lockdown — Part 13, THE FINAL (cinematic 2.5D). Reyes pages every speaker in the school and holds the phone out to
the thing in the dark: it whispers "Sweetie", every speaker whispers it back, every one of them hears it and repeats
it, and the one mind is caught in its own echo until the whole school goes silent and they all drop. At sunset you
walk out to Mom. In the car she whispers the exact words of a text she never saw — and her eyes, in the mirror,
turn white.

Usage (from the repo root, after tools/setup.sh):
  python3 episodes/lockdown_13/episode.py stills      # QA frames -> out/stills
  python3 episodes/lockdown_13/episode.py video       # full render + audio mix -> out/final.mp4

All lines are the narrator (Callum). Line 3 ("Sweetie.") is Part 12's take reused word for word with the same
"something in the dark" treatment — it is the thing repeating itself. The echo storm under lines 4–8 is built from
that same take (speaker filter, many overlapping copies). Mom's line (13) is a whispered take, pitched up.
New in engine/lock_sets.py: faces_up(mouth, twitch), gym_from_above(fallen, mom_stand), library_dark(convulse, fall),
handset_out, school_sunset, car_mirror.
"""
import json, math, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'engine'))
import numpy as np
import cairo
from engine import *
from lock_sets import *
from comic import school_hallway
from cine import Episode, Cine, word_captions, grade, end_card, render_stills, render_video, load_audio, mix_audio, mux, radio_filter
from sfx import Track, SR

OUT = HERE / 'out'
DURS = json.load(open(HERE / 'vo' / 'durs.json'))
TEXT = ["One mind controls them all. And it's already in here with you.",
        "Reyes dials the intercom and holds the phone out to the dark.",
        "Every speaker in the school clicks on.",
        '"Sweetie."',
        "And every speaker whispers it back.",
        "Every one of them hears it. So every one of them repeats it.",
        "And hears it again. And repeats it again.",
        "One mind, trapped in its own echo. It can't stop listening.",
        "Then, all at once, the whole school goes silent.",
        "Below the window, they drop. Every single one.",
        "At sunset, you walk out with Maya and Reyes into the sirens.",
        "Mom is waiting. She holds you for a long, long time.",
        "In the car, she smiles at you in the mirror and whispers...",
        '"Which room were you in, sweetie?"',
        "The exact words from that text. The one she never saw."]
EP = Episode(TEXT, DURS, gaps={0: 0.1, 1: 0.1, 2: 0.25, 3: 0.3, 4: 0.1, 5: 0.05, 6: 0.05, 7: 0.1, 8: 0.5, 9: 0.35,
                               10: 0.15, 11: 0.2, 12: 0.15, 13: 0.5})
EP.end += 1.6; EP.dur += 1.6          # hold on her white eyes before THE END
S, DURS, END, DUR = EP.S, EP.durs, EP.end, EP.dur
cine = Cine()

UNKNOWN = '+1 (555) 014-0192'
THREAD = [('stamp', 'Today 10:35 AM'),
          ('msg', "Sweetie, it's Mom. Dropped my phone at the gate. I'm okay.", False, 0.0),
          ('msg', 'Police are moving all the parents inside. Into the gym.', False, 0.0),
          ('msg', "MOM DON'T GO IN THE GYM", True, 0.0),
          ('receipt', 'Read 10:37 AM', 0.0),
          ('msg', "Sweetie, I can't see you. Which room are you in?", False, 0.0),
          ('msg', 'I see your light, sweetie. Stay right there.', False, 0.0)]

HOOK_CUT = S[0] + 2.3                     # all of them -> the thing in the aisle
DIAL_CUT = S[1] + 1.8                     # the desk phone -> the handset held out to the dark
ROOMS = ['101', '102', '104', '108', '112', '201', '204', '208', '210', '214', 'GYM', 'CAFE', 'LIBRARY', 'ALL CALL']
WHISPER_T = S[3] + 0.05                   # it whispers
BACK_T = S[4] + 0.15                      # the speakers whisper it back
HEAR_CUT = S[5] + 2.0                     # window -> faces whispering
CONV_CUT = S[7] + 2.7                     # the thing clawing at its head -> the faces
SILENCE_T = S[8] + 1.25                   # "all at once": every sound stops
FALL0 = S[9] + 0.35                       # they drop
FIG_CUT = S[9] + 2.3                      # the window -> the aisle: it lies still
SMILE_T = S[12] + 1.4
LOOK_T = S[12] + 2.2
TEXT_CUT = S[14] + 2.6                    # the old text -> back to the mirror
WHITE_T = END - 1.1                       # her eyes go white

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

def rings(ctx, t, x, y, r0, amt, col='#FFD9D4', rate=1.6):
    for r in range(3):
        ph = (t * rate + r / 3) % 1
        ctx.set_line_width(8 * (1 - ph)); setc(ctx, col, 0.6 * (1 - ph) * amt)
        ctx.arc(x, y, r0 + ph * r0 * 1.6, 0, 2 * math.pi); ctx.stroke(); ctx.new_path()

def echo_level(t):
    """0..1 how loud the echo storm is (drives shake / pulses)"""
    if t < BACK_T or t >= SILENCE_T:
        return 0.0
    return clamp(0.25 + 0.75 * prog(t, BACK_T, S[8]))

def view(t, **kw):
    args = dict(mom=(300, 1330), mom_up=1.0, officer_up=1.0, flash=0.0, people=0.0, officer_walk=1.0, doors_open=1.0,
                horde=1.0, horde_up=1.0)
    args.update(kw)
    return lambda c: gym_from_above(c, t, **args)

def lit_rooms(t):
    if t >= SILENCE_T:
        return ()
    n = int(len(ROOMS) * prog(t, S[2] + 0.15, S[2] + DURS[2] - 0.2) + 0.999)
    return tuple(ROOMS[:n])

# ---------------------------------------------------------------- scenes
def sc_hook(ctx, t):
    lt = t - S[0]
    if t < HOOK_CUT:
        ctx.save(); camera(ctx, 1.0 + 0.3 * ease(prog(lt, 0, HOOK_CUT - S[0])), W / 2, 900, *shake_offset(t, 1.2))
        faces_up(ctx, t, zoom=1.0, seed=14)
        ctx.restore()
        vignette_dark(ctx, 0.7)
        red_pulse(ctx, t, 0.15, 1.0)
        flash(ctx, lt, 0.4, 0.15)
        return
    lc = t - HOOK_CUT
    ctx.save(); camera(ctx, 1.9 + 0.7 * ease(prog(lc, 0, S[1] - HOOK_CUT)), 575, 1000)
    library_dark(ctx, t, beam=0.45, figure=1.0, eyes=1.0, lean=1.0)
    ctx.restore()
    vignette_dark(ctx, 0.85)
    flash(ctx, lc, 0.3, 0.12)

def sc_dial(ctx, t):
    lt = t - S[1]
    if t < DIAL_CUT:
        ctx.save(); camera(ctx, 1.12, 560, 1060)
        press = prog(lt, 0.2, 0.7)
        lines = ('ALL CALL', 'PAGING ALL ZONES') if lt > 0.75 else ('', '')
        desk_phone(ctx, t, lines=lines, ring=0.0, speaker=1.0 if lt > 0.75 else 0.0, hand=1.0 - 0.3 * press)
        ctx.restore()
        vignette_dark(ctx, 0.6)
        return
    lc = t - DIAL_CUT
    ctx.save(); camera(ctx, 1.25 + 0.1 * ease(prog(lc, 0, S[2] - DIAL_CUT)), 575, 1150)
    library_dark(ctx, t, beam=0.4, figure=1.0, eyes=1.0, lean=1.0)
    handset_out(ctx, t, reach=prog(lc, 0, 0.6))
    ctx.restore()
    vignette_dark(ctx, 0.8)

def sc_zones(ctx, t):
    lt = t - S[2]
    ctx.save(); camera(ctx, 1.55 - 0.15 * ease(prog(lt, 0, S[3] - S[2])), 560, 1240)
    pa_console(ctx, t, lit=lit_rooms(t), listen=0.0)
    ctx.restore()
    vignette_dark(ctx, 0.6)

def sc_whisper(ctx, t):
    lt = t - S[3]
    ctx.save(); camera(ctx, 2.4 + 0.8 * ease(prog(lt, 0, S[4] - S[3])), 575, 1050, *shake_offset(t, 0.8))
    library_dark(ctx, t, beam=0.4, figure=1.0, eyes=1.0, lean=1.0)
    handset_out(ctx, t)
    ctx.restore()
    vignette_dark(ctx, 0.85)
    red_pulse(ctx, t, 0.1, 1.0)

def sc_back(ctx, t):
    """every speaker whispers it back: classroom speaker -> hallway speaker -> classroom speaker, red"""
    lt = t - S[4]
    k = int(lt / 0.95)
    e = echo_level(t)
    if k % 3 == 1:
        ctx.save(); camera(ctx, 1.25, 440, 760, *shake_offset(t, 1.5 * e))
        school_hallway(ctx, t, alarm=0.0)
        rings(ctx, t, 195, 255, 110, 1.0)
        ctx.restore()
        setc(ctx, '#050A18', 0.35); ctx.rectangle(0, 0, W, H); ctx.fill()
    else:
        ctx.save(); camera(ctx, 1.05 + 0.08 * (lt % 0.95), W / 2, 900, *shake_offset(t, 1.5 * e))
        intercom_close(ctx, t, talk=1.0, red=0.6 if k % 3 == 2 else 0.0)
        ctx.restore()
    vignette_dark(ctx, 0.65)
    flash(ctx, lt - k * 0.95, 0.2, 0.08)

def sc_hear(ctx, t):
    lt = t - S[5]
    e = echo_level(t)
    if t < HEAR_CUT:
        ctx.save(); camera(ctx, 1.05 + 0.18 * ease(prog(lt, 0, HEAR_CUT - S[5])), 640, 1050, *shake_offset(t, 1.0 * e))
        library_window(ctx, t, view(t))
        ctx.restore()
        vignette_dark(ctx, 0.55)
        red_pulse(ctx, t, 0.1, 0.9)
        return
    lc = t - HEAR_CUT
    ctx.save(); camera(ctx, 1.1 + 0.2 * ease(prog(lc, 0, S[6] - HEAR_CUT)), W / 2, 900, *shake_offset(t, 1.5 * e))
    faces_up(ctx, t, zoom=1.0, seed=21, mouth=1.0)
    ctx.restore()
    vignette_dark(ctx, 0.7)
    red_pulse(ctx, t, 0.15, 1.2)
    flash(ctx, lc, 0.25, 0.1)

def sc_loop(ctx, t):
    """faster and faster: speaker, faces, speaker, faces..."""
    lt = t - S[6]
    e = echo_level(t)
    period = lerp(0.55, 0.3, prog(lt, 0, DURS[6]))
    k = int(lt / period)
    if k % 2 == 0:
        ctx.save(); camera(ctx, 1.2 + 0.05 * k, W / 2, 900, *shake_offset(t, 2.5 * e))
        intercom_close(ctx, t, talk=1.0, red=0.8)
        ctx.restore()
    else:
        ctx.save(); camera(ctx, 1.25 + 0.05 * k, W / 2, 950, *shake_offset(t, 2.5 * e))
        faces_up(ctx, t, zoom=1.0, seed=9 + k, mouth=1.0, twitch=0.5)
        ctx.restore()
    vignette_dark(ctx, 0.7)
    red_pulse(ctx, t, 0.22, 2.0)
    flash(ctx, (lt % period), 0.18, 0.06)

def sc_trapped(ctx, t):
    lt = t - S[7]
    e = echo_level(t)
    if t < CONV_CUT:
        ctx.save(); camera(ctx, 2.0 + 0.5 * ease(prog(lt, 0, CONV_CUT - S[7])), 575, 1060, *shake_offset(t, 2.5 * e))
        library_dark(ctx, t, beam=0.4, figure=1.0, eyes=1.0, lean=0.4, convulse=ease(prog(lt, 0.1, 0.8)))
        ctx.restore()
        vignette_dark(ctx, 0.85)
        red_pulse(ctx, t, 0.25, 2.2)
        return
    lc = t - CONV_CUT
    ctx.save(); camera(ctx, 1.3 + 0.3 * ease(prog(lc, 0, S[8] - CONV_CUT)), W / 2, 900, *shake_offset(t, 4 * e))
    faces_up(ctx, t, zoom=1.0, seed=14, mouth=1.0, twitch=1.0)
    ctx.restore()
    vignette_dark(ctx, 0.75)
    red_pulse(ctx, t, 0.3, 2.6)
    flash(ctx, lc, 0.3, 0.1)

def sc_silent(ctx, t):
    lt = t - S[8]
    e = echo_level(t)
    ctx.save(); camera(ctx, 1.45 - 0.1 * ease(prog(lt, 0, S[9] - S[8])), 560, 1240, *shake_offset(t, 3 * e))
    pa_console(ctx, t, lit=ROOMS if t < SILENCE_T else (), listen=0.0)
    ctx.restore()
    if t < SILENCE_T:
        red_pulse(ctx, t, 0.25, 2.6)
        vignette_dark(ctx, 0.6)
    else:
        setc(ctx, '#020306', 0.35 + 0.25 * ease(prog(t, SILENCE_T, SILENCE_T + 1.0))); ctx.rectangle(0, 0, W, H); ctx.fill()
        vignette_dark(ctx, 0.85)
        flash(ctx, t - SILENCE_T, 0.5, 0.1)

def sc_drop(ctx, t):
    lt = t - S[9]
    if t < FIG_CUT:
        ctx.save(); camera(ctx, 1.12 + 0.1 * ease(prog(lt, 0, FIG_CUT - S[9])), 640, 1050)
        library_window(ctx, t, view(t, fallen=prog(t, FALL0, FALL0 + 1.3), mom_up=0.0))
        ctx.restore()
        vignette_dark(ctx, 0.5)
        return
    lc = t - FIG_CUT
    ctx.save(); camera(ctx, 1.5 + 0.2 * ease(prog(lc, 0, S[10] - FIG_CUT)), 575, 1150)
    library_dark(ctx, t, beam=0.6, figure=1.0, eyes=1.0 - prog(lc, 0.0, 0.5), lean=0.4, fall=1.0)
    ctx.restore()
    vignette_dark(ctx, 0.75)

def sc_exit(ctx, t):
    """sunset: you, Maya and Reyes walk out across the lot into the sirens"""
    lt = t - S[10]
    def bg(b, t):
        camera(b, 1.1, 540 + 40 * prog(lt, 0, DURS[10]), 1050)
        school_sunset(b, t)
    def fg(c, t):
        camera(c, 1.0, W / 2, 1050)
        base = -60 + 150 * lt
        for i, (lk, x0, ph) in enumerate((('reyes', 0, 0.0), ('you', 210, 1.6), ('maya', 390, 3.1))):
            p = walk_pose(t * 5.2 + ph); p.update(look=(1, 0.0), blink=blink_at(t, i + 2))
            draw_character(c, base + x0, 1820 + (i % 2) * 14, 1.25, lk, p, facing=1)
    cine.frame(ctx, t, bg, fg, blur=5, rim=('#FFB070', 0.55, 6, -4), dust=0.4, vig=0.6)

def sc_hug(ctx, t):
    lt = t - S[11]
    def bg(b, t):
        camera(b, 1.35, 520, 1050)
        school_sunset(b, t)
    def fg(c, t):
        camera(c, 1.0 + 0.1 * ease(prog(lt, 0, S[12] - S[11])), W / 2, 1150)
        u = ease(prog(lt, 0.0, 0.8))
        y = default_pose(); y.update(look=(1, -0.1), blink=1.0 if lt > 1.2 else blink_at(t, 1), arm_f=lerp(0.1, 1.45, u),
                                     elbow_f=lerp(0.15, 1.1, u), arm_b=lerp(0.05, 1.2, u), elbow_b=lerp(0.1, 1.0, u),
                                     tilt=0.12 * u)
        m = default_pose(); m.update(look=(1, 0.15), blink=1.0 if lt > 1.0 else blink_at(t, 4), arm_f=lerp(0.1, 1.2, u),
                                     elbow_f=lerp(0.15, 0.8, u), arm_b=lerp(0.05, 1.1, u), elbow_b=lerp(0.1, 0.8, u),
                                     tilt=-0.1 * u, brow=0.5)
        draw_character(c, lerp(340, 430, u), 2150, 2.05, 'you', y, facing=1)
        draw_character(c, lerp(740, 660, u), 2130, 2.15, 'mom', m, facing=-1)
    cine.frame(ctx, t, bg, fg, blur=7, rim=('#FFB070', 0.6, -6, -4), dust=0.35, vig=0.6)

def sc_car(ctx, t):
    lt = t - S[12]
    ctx.save(); camera(ctx, 1.0 + 0.35 * ease(prog(lt, 0, S[13] - S[12])), 540, lerp(960, 640, ease(prog(lt, 0, S[13] - S[12]))))
    car_mirror(ctx, t, smile=prog(t, SMILE_T, SMILE_T + 0.6), look=prog(t, LOOK_T, LOOK_T + 0.4))
    ctx.restore()
    vignette_dark(ctx, 0.6)

def sc_mirror(ctx, t):
    lt = t - S[13]
    ctx.save(); camera(ctx, 2.2 + 0.25 * ease(prog(lt, 0, S[14] - S[13])), 540, 480)
    car_mirror(ctx, t, smile=1.0, look=1.0)
    ctx.restore()
    vignette_dark(ctx, 0.7)

def sc_text(ctx, t):
    lt = t - S[14]
    if t < TEXT_CUT:
        ctx.save(); camera(ctx, 1.0 + 0.25 * ease(prog(lt, 0, 1.0)), W / 2, 1150)
        phone_thread(ctx, t, UNKNOWN, THREAD, scroll=-300, clock='10:39', highlight=(5,) if lt > 0.4 else ())
        ctx.restore()
        return
    lc = t - TEXT_CUT
    ctx.save(); camera(ctx, 2.4 + 0.9 * ease(prog(lc, 0, END - TEXT_CUT)), 540, 480, *shake_offset(t, 1.2 * prog(t, WHITE_T, WHITE_T + 0.4)))
    car_mirror(ctx, t, smile=1.0, look=1.0, white=prog(t, WHITE_T, WHITE_T + 0.35), speed=1.0)
    ctx.restore()
    vignette_dark(ctx, 0.75)
    flash(ctx, t - WHITE_T, 0.35, 0.12)

def sc_end(ctx, t):
    end_card(ctx, EP, t, 'THE END', 'LOCKDOWN')

TIMELINE = [
    (0, S[1], sc_hook, 1440),
    (S[1], S[2], sc_dial, 1700),
    (S[2], S[3], sc_zones, 1700),
    (S[3], S[4], sc_whisper, 1640),
    (S[4], S[5], sc_back, 1640),
    (S[5], S[6], sc_hear, 1640),
    (S[6], S[7], sc_loop, 1640),
    (S[7], S[8], sc_trapped, 1640),
    (S[8], S[9], sc_silent, 1700),
    (S[9], S[10], sc_drop, 1640),
    (S[10], S[11], sc_exit, 1000),
    (S[11], S[12], sc_hug, 1700),
    (S[12], S[13], sc_car, 1640),
    (S[13], S[14], sc_mirror, 1500),
    (S[14], END, sc_text, 1760),
    (END, DUR + 1, sc_end, None),
]

# ---------------------------------------------------------------- audio
def creature(x):
    """'Sweetie.' from the dark: pitched down, breathy, a little reverb (same treatment as Part 12)"""
    n = len(x)
    idx = np.arange(0, n, 0.86)
    y = np.interp(idx, np.arange(n), x)
    rev = np.zeros(len(y) + int(0.3 * SR))
    for d, g in ((0.0, 1.0), (0.045, 0.45), (0.11, 0.3), (0.19, 0.18), (0.27, 0.1)):
        j = int(d * SR); rev[j:j + len(y)] += g * y
    return rev * 0.9

def pitch(x, f):
    n = len(x)
    return np.interp(np.arange(0, n, f), np.arange(n), x)

def voice_track():
    voice = np.zeros(int(DUR * SR) + SR)
    for i in range(len(DURS)):
        x = load_audio(HERE / 'vo' / f'l{i:02d}.mp3')
        if i == 3:
            x = creature(x)
        if i == 13:
            x = pitch(x, 1.12) * 1.1          # Mom's whisper
        j = int(S[i] * SR); voice[j:j + len(x)] += x[:len(voice) - j]
    return voice

def build_sfx():
    tr = Track(DUR)
    rng = np.random.default_rng(13)
    sweet = load_audio(HERE / 'vo' / 'l03.mp3')
    sweet_c = creature(sweet)
    def bang(t0, g=0.5):
        t = tr.t(0.4)
        n = tr.lowpass(rng.standard_normal(len(t)), 6) * np.exp(-t * 14)
        tr.add(t0, n * 3 + np.sin(2 * np.pi * 70 * t) * np.exp(-t * 10), g)
    def click(t0, g=0.3):
        t = tr.t(0.05); tr.add(t0, rng.standard_normal(len(t)) * np.exp(-t * 120), g)
    def beep(t0, f=1400, d=0.12, g=0.1):
        t = tr.t(d); tr.add(t0, np.sin(2 * np.pi * f * t) * np.minimum(1, (d - t) / 0.02), g)
    def siren(t0, d, g=0.06):
        t = tr.t(d)
        f = 850 + 300 * np.sin(2 * np.pi * 0.35 * t)
        ph = 2 * np.pi * np.cumsum(f) / SR
        tr.add(t0, tr.lowpass(np.sin(ph), 8) * np.minimum(1, t / 1.0) * np.minimum(1, (d - t) / 1.0), g)
    def engine(t0, d, g=0.12):
        t = tr.t(d)
        n = tr.lowpass(rng.standard_normal(len(t)), 120) * 4 + 0.3 * np.sin(2 * np.pi * 42 * t)
        tr.add(t0, n * np.minimum(1, t / 0.4) * np.minimum(1, (d - t) / 0.3), g)
    # opening: the hum of the dark, heartbeat
    tr.drone(0, SILENCE_T, 0.09)
    tr.stinger(0.1, 0.75)
    tr.heartbeat(0.2, S[1], bpm=110, gain=0.45)
    # the desk phone: keys, the page tone, every speaker clicking on
    for k in range(3):
        beep(S[1] + 0.3 + k * 0.15, 1209 + k * 120, 0.09, 0.08)
    for k, f in enumerate((523, 659, 784)):          # all-call chime
        beep(S[1] + 0.85 + k * 0.18, f, 0.35, 0.09)
    for k in range(len(ROOMS)):
        click(S[2] + 0.15 + k * (DURS[2] - 0.35) / len(ROOMS), 0.25)
    tr.heartbeat(S[2], S[4] - S[2], bpm=120, gain=0.5)
    # the echo storm: the speakers whisper it back, then the bodies repeat it, denser and denser
    radio_s = radio_filter(sweet) * 0.7
    t0 = BACK_T
    while t0 < SILENCE_T - 0.2:
        u = prog(t0, BACK_T, S[8])
        n_copies = 1 + int(5 * u)
        for c_ in range(n_copies):
            src = radio_s if (c_ + int(t0 * 7)) % 2 == 0 else sweet_c
            y = pitch(src, rng.uniform(0.88, 1.12))
            tr.add(t0 + rng.uniform(0, 0.25), y, 0.18 + 0.25 * u)
        t0 += lerp(0.9, 0.18, u)
    tr.heartbeat(S[4], S[8] - S[4], bpm=140, gain=0.5)
    for k in range(6):
        bang(S[7] + 0.4 + k * 0.55, 0.3)
    tr.stinger(S[7] + 0.1, 0.8)
    # silence. hard cut. a long low ring that fades
    tr.buf[int(SILENCE_T * SR):] = 0.0
    t = tr.t(4.0)
    tr.add(SILENCE_T, np.sin(2 * np.pi * 2900 * t) * np.exp(-t * 0.9) * 0.15, 0.25)
    tr.add(SILENCE_T, np.sin(2 * np.pi * 38 * t) * np.exp(-t * 1.5), 0.6)
    # they drop: soft thuds, staggered
    for k in range(18):
        bang(FALL0 + rng.uniform(0, 1.3), 0.12 + rng.uniform(0, 0.1))
    bang(FIG_CUT + 0.1, 0.35)
    # sunset: sirens, voices far off, then the car
    siren(S[10] - 0.3, S[12] - S[10] + 0.3, 0.06)
    tr.drone(S[10], S[12] - S[10], 0.04)
    engine(S[12], END - S[12], 0.1)
    tr.drone(S[12], END - S[12], 0.06)
    tr.stinger(S[14] + 0.2, 0.5)
    tr.heartbeat(S[14], WHITE_T - S[14], bpm=96, gain=0.4)
    tr.stinger(WHITE_T, 1.0)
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
