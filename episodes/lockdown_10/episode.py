"""Lockdown — Part 10 (cinematic 2.5D).

Usage (from the repo root, after tools/setup.sh):
  python3 episodes/lockdown_10/episode.py stills      # QA frames -> out/stills
  python3 episodes/lockdown_10/episode.py video       # full render + audio mix -> out/final.mp4

All lines are the narrator (Callum). Both texts from the unknown number are shown as lock-screen banners and read
by the narrator. The ringtone in the hook is Part 9's original marimba arpeggio, behind the library doors.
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
TEXT = ["The thing outside the door has your mom's phone.",
        "You hang up. It doesn't leave. It holds the screen to the glass.",
        "Missed call. Sweetie. The name only your mom calls you.",
        "Then it crouches down...",
        "and slides the phone under the door.",
        "It spins across the carpet and stops at your feet.",
        "Reyes mouths: don't touch it. Maya picks it up with her sleeve.",
        "Then your phone lights up. A text. Unknown number.",
        "Sweetie, it's Mom. Dropped my phone at the gate. I'm okay.",
        "Sweetie. The same word the thing just showed you.",
        "Then a second text.",
        "Police are moving all the parents inside. Into the gym.",
        "The gym. Where this whole thing started.",
        "And your mom is walking into it right now."]
EP = Episode(TEXT, DURS, gaps={0: 0.1, 1: 0.15, 2: 0.35, 3: 0.05, 4: 0.1, 5: 0.15, 6: 0.15, 7: 0.1, 8: 1.4,
                               9: 0.2, 10: 0.1, 11: 1.3, 12: 0.15})
EP.end += 0.8; EP.dur += 0.8          # hold on the officer's white eyes before the end card
S, DURS, END, DUR = EP.S, EP.durs, EP.end, EP.dur
cine = Cine()

UNKNOWN = '+1 (555) 014-0192'
TXT1 = "Sweetie, it's Mom. Dropped my phone at the gate. I'm okay."
TXT2 = 'Police are moving all the parents inside. Into the gym.'
NOTE1 = S[7] + 1.9                       # "...A text."
NOTE2 = S[10] + 0.9
HANG = S[1] + 1.1                        # call ended -> the doors
PRESS0 = S[1] + 2.5                      # "It holds the screen to the glass."
SLEEVE_CUT = S[6] + 2.3                  # Reyes -> Maya's sleeve
SWEET_CUT = S[9] + 1.15                  # your lock screen -> the phone on the glass
OFFICER_CUT = S[13] + 1.9
GYM_WALK0 = 6.0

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
    if lt < d:
        setc(ctx, '#FFFFFF', a * (1 - lt / d)); ctx.rectangle(0, 0, W, H); ctx.fill()

def lock(ctx, t, hl1=0.0):
    """your lock screen. Newest banner on top, like iOS."""
    if t < NOTE2:
        notes = [(NOTE1, UNKNOWN, 'now', TXT1)]
    else:
        notes = [(NOTE2, UNKNOWN, 'now', TXT2), (0.0, UNKNOWN, '1m ago' if t > NOTE2 + 3 else 'now', TXT1)]
    phone_lock(ctx, t, time_str='10:35', date_str='Monday, November 30', notes=notes,
               wake=ease(prog(t, S[7] + 0.1, S[7] + 0.45)))
    if hl1 > 0:                                   # red box around "Sweetie," in the first banner
        setc(ctx, '#FF3B30', hl1); ctx.set_line_width(6); rrect(ctx, 198, 872, 214, 66, 14); ctx.stroke()
        setc(ctx, '#FF3B30', 0.25 * hl1); rrect(ctx, 198, 872, 214, 66, 14); ctx.fill()

# ---------------------------------------------------------------- scenes
def sc_hook(ctx, t):
    """her shape in the window, your mom's phone ringing in its hand"""
    lt = t - S[0]
    ctx.save(); camera(ctx, 1.35 + 0.45 * ease(prog(lt, 0, DURS[0] + 0.1)), 360, 940)
    library_doors(ctx, t, silhouette=1.0, feet=1.0, eyes=1.0, phone=1.0, lean=0.2)
    ctx.restore()
    vignette_dark(ctx, 0.72)
    red_pulse(ctx, t, 0.12, 1.0)
    flash(ctx, lt, 0.4, 0.18)

def sc_hangup(ctx, t):
    lt = t - S[1]
    if t < HANG:
        phone_outgoing(ctx, t, 'Mom', 'calling...' if lt < 0.45 else 'Call Ended')
        vignette_dark(ctx, 0.45)
        return
    if t < PRESS0:                                  # ringing stops. It stays.
        lc = t - HANG
        ctx.save(); camera(ctx, 1.25 + 0.15 * ease(prog(lc, 0, 1.4)), 380, 960)
        library_doors(ctx, t, silhouette=1.0, feet=1.0, eyes=1.0, phone=0.0, lean=0.3 + 0.3 * ease(prog(lc, 0.2, 1.4)))
        ctx.restore()
        vignette_dark(ctx, 0.75)
        return
    lp = t - PRESS0
    glass_phone(ctx, t, press=prog(lp, 0.0, 0.8), eyes=0.5, fog=0.4 + 0.3 * math.sin(t * 2.2))
    vignette_dark(ctx, 0.55)
    flash(ctx, lp - 0.8, 0.15, 0.1) if lp > 0.8 else None

def sc_missed(ctx, t):
    lt = t - S[2]
    ctx.save(); camera(ctx, 1.0 + 0.45 * ease(prog(lt, 0, 2.2)), 540, lerp(1000, 900, ease(prog(lt, 0, 2.2))))
    glass_phone(ctx, t, press=1.0, hl=ease(prog(lt, 1.3, 1.6)), eyes=0.6 + 0.2 * math.sin(t * 3),
                fog=0.5 + 0.4 * math.sin(t * 2.2))
    ctx.restore()
    vignette_dark(ctx, 0.6)

def sc_crouch(ctx, t):
    lt = t - S[3]
    ctx.save(); camera(ctx, 1.05 + 0.1 * ease(prog(lt, 0, DURS[3])), 540, 1050)
    library_doors(ctx, t, silhouette=1.0, feet=1.0, eyes=1.0, phone=1.0, crouch=prog(lt, 0.3, 1.9))
    ctx.restore()
    vignette_dark(ctx, 0.78)
    red_pulse(ctx, t, 0.12, 0.9)

def sc_slide(ctx, t):
    lt = t - S[4]
    door_gap_phone(ctx, t, slide=prog(lt, 0.35, 2.0), fingers=1 - prog(lt, 0.6, 1.0))
    vignette_dark(ctx, 0.6)

def sc_spin(ctx, t):
    lt = t - S[5]
    ctx.save(); camera(ctx, 1.0 + 0.06 * ease(prog(lt, 1.4, DURS[5])), W / 2, 1050)
    floor_phone(ctx, t, spin=prog(lt, 0.0, 1.5))
    ctx.restore()
    vignette_dark(ctx, 0.6)

def sc_reyes(ctx, t):
    """Reyes, close, shaking his head: don't touch it"""
    lt = t - S[6]
    def bg(b, t):
        camera(b, 1.3, 600, 900)
        library_dark(b, t, beam=0.45)
    def fg(c, t):
        camera(c, 1.0 + 0.05 * ease(prog(lt, 0, 2.3)), W / 2, 1000)
        r = default_pose()
        r.update(look=(-0.7, 0.45), brow=1.0, blink=blink_at(t, 6), tilt=0.06 * math.sin(lt * 9) * (1 - prog(lt, 1.6, 2.2)),
                 mouth=talk_at(t, 0.5 < lt < 1.6) * 0.6)
        draw_character(c, 620, 2620, 2.7, 'reyes', r, facing=-1)
        dim(c, 0.28)
    cine.frame(ctx, t, bg, fg, blur=6, rim=('#CFE6F0', 0.45, 6, -5), dust=0.3, vig=0.7)

def sc_sleeve(ctx, t):
    lt = t - SLEEVE_CUT
    floor_phone(ctx, t, spin=1.0, sleeve=prog(lt, 0.0, 1.0), lift=prog(lt, 1.2, 2.2))
    vignette_dark(ctx, 0.6)

def sc_text(ctx, t):
    """your lock screen; the banner drops in; push in to read it"""
    z = 1.0
    if t > S[8] - 0.2:
        z = 1.0 + 0.18 * ease(prog(t, S[8] - 0.2, S[8] + 0.8))
    ctx.save(); camera(ctx, z, W / 2, 900)
    lock(ctx, t)
    ctx.restore()

def sc_sweetie(ctx, t):
    lt = t - S[9]
    if t < SWEET_CUT:
        ctx.save(); camera(ctx, 1.55, 380, 905)
        lock(ctx, t, hl1=ease(prog(lt, 0.05, 0.3)))
        ctx.restore()
        return
    lc = t - SWEET_CUT
    ctx.save(); camera(ctx, 1.5 + 0.15 * ease(prog(lc, 0, 2.4)), 470, 900)
    glass_phone(ctx, t, press=1.0, hl=1.0, eyes=1.0, fog=0.6)
    ctx.restore()
    vignette_dark(ctx, 0.65)
    red_pulse(ctx, t, 0.2, 1.2)
    flash(ctx, lc, 0.35, 0.12)

def sc_text2(ctx, t):
    z = 1.0 + 0.18 * ease(prog(t, S[11] - 0.2, S[11] + 0.8))
    ctx.save(); camera(ctx, z, W / 2, 860)
    lock(ctx, t)
    ctx.restore()

def sc_gym(ctx, t):
    lt = t - S[12]
    ctx.save(); camera(ctx, 1.0 + 0.08 * ease(prog(lt, 0, DURS[12] + 0.15)), 540, 1150)
    gym_entrance(ctx, t, walk=GYM_WALK0 + lt)
    ctx.restore()
    vignette_dark(ctx, 0.55)

def sc_mom(ctx, t):
    """push in on Mom, last in line, a few steps from the dark doorway"""
    lt = t - S[12]
    mom_x = 760 - 4 * 210 + 60 * (GYM_WALK0 + lt)
    ctx.save(); camera(ctx, 1.7 + 0.15 * ease(prog(t, S[13], OFFICER_CUT)), mom_x + 40, 1360)
    gym_entrance(ctx, t, walk=GYM_WALK0 + lt)
    ctx.restore()
    vignette_dark(ctx, 0.65)

def sc_officer(ctx, t):
    """the officer holding the door: head tilted, eyes white"""
    lc = t - OFFICER_CUT
    ctx.save(); camera(ctx, 3.0 + 0.4 * ease(prog(lc, 0, END - OFFICER_CUT)), 915, 1130, *shake_offset(t, 3))
    gym_entrance(ctx, t, walk=GYM_WALK0 + (t - S[12]), officer_eyes=1.0)
    ctx.restore()
    vignette_dark(ctx, 0.75)
    red_pulse(ctx, t, 0.2, 1.1)
    flash(ctx, lc, 0.4, 0.15)

def sc_end(ctx, t):
    end_card(ctx, EP, t, 'PART 11?', 'LOCKDOWN')

TIMELINE = [
    (0, S[1], sc_hook, 1250),
    (S[1], S[2], sc_hangup, 1700),
    (S[2], S[3], sc_missed, 1740),
    (S[3], S[4], sc_crouch, 1720),
    (S[4], S[5], sc_slide, 1440),
    (S[5], S[6], sc_spin, 1380),
    (S[6], SLEEVE_CUT, sc_reyes, 1440),
    (SLEEVE_CUT, S[7], sc_sleeve, 1380),
    (S[7], S[9], sc_text, 1760),
    (S[9], S[10], sc_sweetie, 1760),
    (S[10], S[12], sc_text2, 1760),
    (S[12], S[13], sc_gym, 1440),
    (S[13], OFFICER_CUT, sc_mom, 1440),
    (OFFICER_CUT, END, sc_officer, 1700),
    (END, DUR + 1, sc_end, None),
]

# ---------------------------------------------------------------- audio
def door_filter(x):
    """a sound heard through a closed wooden door: muffled, a bit of hallway echo."""
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / (1 + (f / 1400.0) ** 4)
    X[f < 120] *= 0.3
    y = np.fft.irfft(X, len(x))
    out = y.copy()
    for d, g in ((0.06, 0.35), (0.13, 0.2), (0.21, 0.1)):
        k = int(d * SR); out[k:] += y[:-k] * g
    return out * 1.5

def ringtone(d):
    """Part 9's original marimba-like arpeggio (not any phone maker's tone)."""
    notes = [76, 83, 79, 88, 86, 79, 83, 76]
    step = 0.16
    n = int(d * SR); out = np.zeros(n)
    t0 = 0.0
    while t0 < d:
        for k, m in enumerate(notes):
            st = t0 + k * step
            if st >= d:
                break
            f = 440 * 2 ** ((m - 69) / 12)
            L = int(0.45 * SR); tt = np.arange(L) / SR
            env = np.exp(-tt * 9)
            sig = (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * f * 4 * tt) * np.exp(-tt * 30)) * env
            j = int(st * SR); out[j:j + L] += sig[:max(0, n - j)]
        t0 += len(notes) * step + 0.5
    return out * 0.5

def voice_track():
    voice = np.zeros(int(DUR * SR) + SR)
    for i in range(len(DURS)):
        x = load_audio(HERE / 'vo' / f'l{i:02d}.mp3')
        j = int(S[i] * SR); voice[j:j + len(x)] += x[:len(voice) - j]
    return voice

def build_sfx():
    tr = Track(DUR)
    tr.drone(0, END, 0.08)
    rng = np.random.default_rng(10)
    def ding(t0, f=1320, g=0.08):
        t = tr.t(0.5); tr.add(t0, np.sin(2 * np.pi * f * t) * np.exp(-t * 7), g)
    def tritone(t0, g=0.08):
        for k, f in enumerate((1568, 1319, 1047)):
            ding(t0 + k * 0.09, f, g)
    def scrape(t0, d, g=0.18):
        """a phone skidding over carpet"""
        t = tr.t(d)
        n = tr.lowpass(rng.standard_normal(len(t)), 6) * np.exp(-t * 1.6) * (1 - np.exp(-t * 40))
        tr.add(t0, n * 2.5, g)
    tr.stinger(0.1, 0.75)
    tr.add(0.0, door_filter(ringtone(HANG - 0.2)), 0.5)                 # her ringtone, behind the door
    ding(S[1] + 0.45, 620, 0.06); ding(S[1] + 0.6, 470, 0.06)            # call ended
    tr.heartbeat(HANG, S[3] - HANG, bpm=96, gain=0.5)
    tr.knock(PRESS0 + 0.8, 0.25)                                         # phone against the glass
    tr.stinger(S[2] + 1.35, 0.45)                                        # "Sweetie"
    tr.steps(S[3] + 0.4, 1.2, every=0.4, gain=0.2)                       # her knees on the hallway floor
    scrape(S[4] + 0.35, 1.8, 0.22)
    scrape(S[5], 1.5, 0.16)
    tr.knock(S[5] + 1.5, 0.12)                                           # stops against your sneaker
    tr.heartbeat(S[5] + 1.5, S[7] - S[5] - 1.5, bpm=108, gain=0.5)
    tritone(NOTE1, 0.08)
    tr.heartbeat(S[8], S[10] - S[8], bpm=112, gain=0.5)
    tr.stinger(SWEET_CUT, 0.6)
    tritone(NOTE2, 0.08)
    tr.heartbeat(S[11], S[13] - S[11], bpm=124, gain=0.55)
    tr.steps(S[12], OFFICER_CUT - S[12], every=0.32, gain=0.18)          # parents on the concrete
    tr.stinger(OFFICER_CUT, 0.85)
    tr.heartbeat(OFFICER_CUT, END - OFFICER_CUT, bpm=140, gain=0.6)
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
