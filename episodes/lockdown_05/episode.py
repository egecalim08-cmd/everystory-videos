"""Lockdown — Part 5 (cinematic 2.5D).

Usage (from the repo root, after tools/setup.sh):
  python3 episodes/lockdown_05/episode.py stills      # QA frames -> out/stills
  python3 episodes/lockdown_05/episode.py video       # full render + audio mix -> out/final.mp4

vo/l06.mp3 is Mr. Reyes's whisper "It repeats what it hears. So nobody says a word." from Part 3
(lockdown_03/vo/l02.mp3), reused on purpose: the infected repeat what they heard, word for word.
"""
import json, math, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'engine'))
import numpy as np
import cairo
from engine import *
from lock_sets import *
from cine import Episode, Cine, word_captions, grade, end_card, render_stills, render_video, load_audio, radio_filter, mix_audio, mux
from cine import SR as CSR
from sfx import Track, SR

OUT = HERE / 'out'
DURS = json.load(open(HERE / 'vo' / 'durs.json'))
TEXT = ["You're trapped on the school roof. Hundreds of infected are staring up at you.",
        "Behind you, the footsteps reach the top of the stairs.",
        "Reyes slams the door and throws his back against it.",
        "BANG. BANG. The whole door shakes.",
        "Then the alarm cuts off. Someone inside switched it off.",
        "Silence. Then a whisper through the door. In Mr. Reyes's voice.",
        '"It repeats what it hears. So nobody says a word."',
        "His own words. Same whisper. Same pause.",
        "Maya turns her phone on for one second. An emergency alert.",
        "The whole school is under quarantine. No one is coming in.",
        "Reyes points across the roof. The library skylight.",
        "You pry it open and drop down onto the shelves.",
        "Dark. Empty. Quiet.",
        "Then the speaker above the front desk clicks on.",
        '"Mister Reyes... please report to... the library."',
        "It's not just repeating anymore. It's learning."]
MUFFLED = (6,)                # Reyes's own whisper, repeated from behind the steel door
RADIO_LINES = (14,)           # the PA speaker in the library
EP = Episode(TEXT, DURS, gaps={0: 0.15, 3: 0.3, 4: 0.6, 5: 0.35, 6: 0.45, 7: 0.2, 8: 1.0, 9: 1.6, 11: 0.35,
                               12: 0.7, 13: 0.35, 14: 0.5})
S, DURS, END, DUR = EP.S, EP.durs, EP.end, EP.dur
cine = Cine()
CUT0 = S[0] + 2.4             # roof edge -> faces close
EYES = S[1] + 1.3             # eyes rise in the dark stairwell
SLAM = S[2] + 0.55            # door slams shut
HIT1 = S[3] + 0.15
HIT2 = S[3] + 0.95
HIT3 = S[3] + 2.6             # a smaller one
OFF = S[4] + 1.35             # alarm dies
ALERT = S[8] + 2.0            # phone on -> alert
OPEN = S[11] + 0.2            # skylight pane lifts
DROP = S[11] + 2.0            # you drop through
CLICK = S[13] + 1.4           # PA speaker clicks on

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

def alarm_on(t):
    return t < OFF

def alarm_flash(ctx, t, a=0.08):
    if alarm_on(t) and (t * 4) % 1 < 0.5:
        setc(ctx, '#FF1E1E', a); ctx.rectangle(0, 0, W, H); ctx.fill()

def hit_amt(t):
    k = 0.0
    for h, g in ((HIT1, 1.0), (HIT2, 1.0), (HIT3, 0.5)):
        if t >= h:
            k = max(k, g * math.exp(-(t - h) * 7))
    if t >= SLAM:
        k = max(k, math.exp(-(t - SLAM) * 8))
    return k

def against_door(c, t, xs=(270, 540, 810), y=1760, s=1.1, look_side=-0.8, brow=1.0, jolt=0.0):
    """Maya, Reyes, you with your backs to the door (front view), eyes sliding to the side."""
    for (x, look, seed) in zip(xs, ('maya', 'reyes', 'you'), (2, 6, 1)):
        p = default_pose()
        p.update(look=(look_side, 0.1), brow=brow, blink=blink_at(t, seed), arm_f=0.12, arm_b=0.12, elbow_f=0.1,
                 tilt=0.03 * math.sin(t * 30) * jolt)
        draw_character(c, x + 8 * math.sin(t * 61 + x) * jolt, y - 18 * jolt, s, look, p, facing=0)

# ---------------------------------------------------------------- scenes
def sc_hook(ctx, t):
    """over the parapet: the lot below, every face turned up; then close on the faces"""
    if t < CUT0:
        ctx.save(); camera(ctx, 1.0 + 0.08 * ease(prog(t, 0, CUT0)), W / 2, 1000)
        roof_edge_pov(ctx, t, lean=1.0, look_up=1.0)
        ctx.restore()
        vignette_dark(ctx, 0.5)
    else:
        ctx.save(); camera(ctx, 1.05 + 0.15 * ease(prog(t, CUT0, S[1])), W / 2, 900)
        faces_up(ctx, t, seed=11)
        ctx.restore()
        vignette_dark(ctx, 0.6)
        red_pulse(ctx, t, 0.3, 1.4)
    alarm_flash(ctx, t, 0.07)

def sc_footsteps(ctx, t):
    """the open roof door: the dark stairwell, and white eyes rising out of it"""
    lt = t - S[1]
    ctx.save(); camera(ctx, 1.0 + 0.22 * ease(prog(lt, 0, DURS[1] + 0.1)), W / 2, 1000)
    roof_door_out(ctx, t, open_=1.0, alarm=1.0, eyes=ease(prog(t, EYES, EYES + 0.8)))
    ctx.restore()
    vignette_dark(ctx, 0.55)

def sc_slam(ctx, t):
    lt = t - S[2]
    sx, sy = shake_offset(t, 16 * hit_amt(t))
    if t < SLAM:
        ctx.save(); camera(ctx, 1.05, W / 2, 1000, sx, sy)
        roof_door_out(ctx, t, open_=1.0 - ease(prog(t, S[2] + 0.05, SLAM)), alarm=1.0, eyes=1.0)
        ctx.restore()
    else:
        def bg(b, t):
            camera(b, 1.05, W / 2, 1000, sx, sy)
            roof_door_out(b, t, open_=0.0, alarm=1.0, hit=0.4 * hit_amt(t))
        def fg(c, t):
            camera(c, 1.1 + 0.05 * ease(prog(t, SLAM, S[3])), W / 2, 1250, sx, sy)
            against_door(c, t, look_side=-0.5, jolt=hit_amt(t))
        cine.frame(ctx, t, bg, fg, blur=3, rim=('#FF6B6B', 0.35, 0, -5), dust=0.2, vig=0.55)
    alarm_flash(ctx, t, 0.08)

def sc_bang(ctx, t):
    lt = t - S[3]
    k = hit_amt(t)
    sx, sy = shake_offset(t, 22 * k)
    def bg(b, t):
        camera(b, 1.3, W / 2, 900, sx, sy)
        roof_door_out(b, t, open_=0.0, alarm=1.0, hit=k)
    def fg(c, t):
        camera(c, 1.75 + 0.08 * ease(prog(lt, 0, 3.6)), 650, 1120, sx, sy)
        against_door(c, t, look_side=-0.9, jolt=k)
    cine.frame(ctx, t, bg, fg, blur=4, rim=('#FF6B6B', 0.4, 0, -5), dust=0.25, vig=0.6)
    if k > 0.3:
        setc(ctx, '#FFFFFF', 0.25 * k); ctx.rectangle(0, 0, W, H); ctx.fill()
    alarm_flash(ctx, t, 0.1)

def sc_strobe(ctx, t):
    lt = t - S[4]
    ctx.save(); camera(ctx, 1.0 + 0.1 * ease(prog(lt, 0, 5)), W / 2, 860)
    strobe_close(ctx, t, on=1.0 if alarm_on(t) else 0.0)
    ctx.restore()
    vignette_dark(ctx, 0.55 if alarm_on(t) else 0.75)

def sc_silence(ctx, t):
    lt = t - S[5]
    def bg(b, t):
        camera(b, 1.3, W / 2, 900)
        roof_door_out(b, t, open_=0.0, alarm=0.0)
    def fg(c, t):
        camera(c, 1.9 + 0.12 * ease(prog(lt, 0, 5.8)), 760, 1130)
        against_door(c, t, look_side=lerp(0.0, -1.0, ease(prog(lt, 1.6, 2.6))), brow=1.0)
        dim(c, 0.25)
    cine.frame(ctx, t, bg, fg, blur=5, rim=('#C9D8E8', 0.35, -4, -4), dust=0.2, vig=0.7)

def sc_crack(ctx, t):
    lt = t - S[6]
    ctx.save(); camera(ctx, 1.0 + 0.2 * ease(prog(lt, 0, DURS[6] + 0.4)), 620, 860)
    door_crack(ctx, t, eye=ease(prog(lt, 0.6, 1.4)))
    ctx.restore()
    vignette_dark(ctx, 0.8)

def sc_reyes(ctx, t):
    lt = t - S[7]
    def bg(b, t):
        camera(b, 1.4, 540, 900)
        roof_door_out(b, t, open_=0.0)
    def fg(c, t):
        camera(c, 1.0 + 0.06 * ease(prog(lt, 0, 4.4)), W / 2, 960)
        p = default_pose(); p.update(look=(-0.7, 0.1), brow=1.0, blink=blink_at(t, 6), mouth=0.15)
        draw_character(c, 540, 2500, 2.7, 'reyes', p, facing=0)
        dim(c, 0.2)
    cine.frame(ctx, t, bg, fg, blur=6, rim=('#C9D8E8', 0.45, -6, -4), dust=0.2, vig=0.7)

def sc_maya_phone(ctx, t):
    lt = t - S[8]
    on = ease(prog(lt, 0.9, 1.2))
    def bg(b, t):
        camera(b, 1.3, 540, 900)
        roof_door_out(b, t, open_=0.0)
    def fg(c, t):
        camera(c, 1.55 + 0.06 * ease(prog(lt, 0, 2.0)), 560, 1050)
        p = default_pose(); p.update(look=(0.4, 0.7), brow=0.8, arm_f=1.05, elbow_f=0.95, hold='phone', blink=blink_at(t, 2))
        draw_character(c, 540, 1600, 1.3, 'maya', p, facing=1)
        dim(c, 0.35 - 0.2 * on)
    cine.frame(ctx, t, bg, fg, blur=6, rim=('#8DB8FF', 0.2 + 0.5 * on, 5, -4), dust=0.2, vig=0.7)
    if on > 0:
        glow(ctx, 720, 1080, 380, '#8DB8FF', 0.3 * on)

def sc_alert(ctx, t):
    phone_alert(ctx, t, appear=ALERT + 0.2, shake=0.6 if ALERT + 0.2 < t < ALERT + 0.6 else 0.0, alert=ALERT_QUARANTINE)

def sc_point(ctx, t):
    lt = t - S[10]
    def bg(b, t):
        camera(b, 1.0 + 0.04 * ease(prog(lt, 0, 4.4)), W / 2, 960)
        skylight_roof(b, t)
    def fg(c, t):
        camera(c, 1.0, W / 2, 960)
        r = default_pose(); r.update(arm_f=lerp(0.1, 1.8, ease(prog(lt, 0.2, 0.8))), elbow_f=0.05, look=(1, 0.2), brow=0.6, blink=blink_at(t, 6))
        draw_character(c, 170, 2050, 1.25, 'reyes', r, facing=1)
        y = default_pose(); y.update(look=(-1, 0.3), brow=0.7, blink=blink_at(t, 1))
        draw_character(c, 920, 2080, 1.25, 'you', y, facing=-1)
    cine.frame(ctx, t, bg, fg, blur=2, rim=('#FFFFFF', 0.4, -4, -4), shade=False, dust=0.3, vig=0.45)

def sc_pry(ctx, t):
    lt = t - S[11]
    if t < DROP:
        ctx.save(); camera(ctx, 1.4 + 0.3 * ease(prog(lt, 0, DROP - S[11])), 560, 1250)
        skylight_roof(ctx, t, open_=ease(prog(t, OPEN, OPEN + 1.0)))
        ctx.restore()
        vignette_dark(ctx, 0.5)
    else:
        f = prog(t, DROP, DROP + 0.5)
        ctx.save(); camera(ctx, 3.0 - 1.9 * ease_out(f), W / 2, 1100, *shake_offset(t, 10 * (1 - f)))
        library_dark(ctx, t, beam=1.0)
        ctx.restore()
        setc(ctx, '#000000', 0.6 * (1 - f)); ctx.rectangle(0, 0, W, H); ctx.fill()

def sc_library(ctx, t):
    lt = t - S[12]
    def bg(b, t):
        camera(b, 1.05 + 0.06 * ease(prog(lt, 0, 4)), W / 2, 1000)
        library_dark(b, t)
    def fg(c, t):
        camera(c, 1.05 + 0.06 * ease(prog(lt, 0, 4)), W / 2, 1000)
        for (x, look, seed, f) in ((440, 'reyes', 6, 1), (560, 'maya', 2, -1), (660, 'you', 1, -1)):
            p = default_pose(); p.update(look=(f * 0.8, -0.2), brow=0.7, blink=blink_at(t, seed))
            draw_character(c, x, 1650, 0.62, look, p, facing=f)
        dim(c, 0.35)
    cine.frame(ctx, t, bg, fg, blur=3, rim=('#DDE8F5', 0.45, -3, -4), dust=0.7, vig=0.7)

def sc_desk(ctx, t):
    lt = t - S[13]
    ctx.save(); camera(ctx, 1.0 + 0.3 * ease(prog(lt, 0, DURS[13] + 0.35)), W / 2, 520)
    library_desk(ctx, t, led=1.0 if t >= CLICK else 0.0)
    ctx.restore()
    vignette_dark(ctx, 0.6)

def glitch(ctx, t, amt=1.0):
    """stitched-audio look: a few bright/dark slices that jump each 1/10 s."""
    import random as _r
    rng = _r.Random(int(t * 10))
    for _ in range(int(3 + 4 * amt)):
        y = rng.uniform(0, H); h = rng.uniform(6, 40)
        setc(ctx, '#FFFFFF' if rng.random() < 0.5 else '#000000', 0.12 * amt)
        ctx.rectangle(0, y, W, h); ctx.fill()

def sc_pa(ctx, t):
    lt = t - S[14]
    talking = lt < DURS[14]
    # the "..." pauses in the line: the speaker jumps (a new clip starts)
    jump = any(abs(lt - j) < 0.12 for j in (1.05, 2.45))
    sx, sy = shake_offset(t, 6 if jump else 0)
    ctx.save(); camera(ctx, 2.2 + 0.25 * ease(prog(lt, 0, DURS[14] + 0.5)), W / 2, 440, sx, sy)
    library_desk(ctx, t, led=1.0, red=0.5, talk=1.0 if talking and not jump else 0.15)
    ctx.restore()
    vignette_dark(ctx, 0.7)
    glitch(ctx, t, 1.0 if jump else 0.3)

def sc_learning(ctx, t):
    lt = t - S[15]
    def bg(b, t):
        camera(b, 1.2, W / 2, 900)
        library_desk(b, t, led=1.0, red=0.6)
    def fg(c, t):
        camera(c, 1.7 + 0.12 * ease(prog(lt, 0, 4)), W / 2, 1160)
        for (x, look, seed) in ((300, 'maya', 2), (540, 'reyes', 6), (780, 'you', 1)):
            p = default_pose(); p.update(look=(0, -0.9), brow=1.0, blink=blink_at(t, seed), tilt=-0.06)
            draw_character(c, x, 1700, 1.05, look, p, facing=0)
        dim(c, 0.35)
    cine.frame(ctx, t, bg, fg, blur=6, rim=('#FF6B6B', 0.55, 0, -6), dust=0.3, vig=0.7)
    red_pulse(ctx, t, 0.3, 1.0)

def sc_end(ctx, t):
    end_card(ctx, EP, t, 'PART 6?', 'LOCKDOWN')

TIMELINE = [
    (0, S[1], sc_hook, 1440),
    (S[1], S[2], sc_footsteps, 1500),
    (S[2], S[3], sc_slam, 1440),
    (S[3], S[4], sc_bang, 1440),
    (S[4], S[5], sc_strobe, 1500),
    (S[5], S[6], sc_silence, 1440),
    (S[6], S[7], sc_crack, 1440),
    (S[7], S[8], sc_reyes, 1640),
    (S[8], ALERT, sc_maya_phone, 1500),
    (ALERT, S[10], sc_alert, 1700),
    (S[10], S[11], sc_point, 1300),
    (S[11], S[12], sc_pry, 1500),
    (S[12], S[13], sc_library, 1200),
    (S[13], S[14], sc_desk, 1500),
    (S[14], S[15], sc_pa, 1320),
    (S[15], END, sc_learning, 1500),
    (END, DUR + 1, sc_end, None),
]

# ---------------------------------------------------------------- audio
def door_filter(x):
    """voice heard through a closed steel door: muffled, a little stairwell echo."""
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / CSR)
    X[f > 1200] *= 0.1; X[f < 120] *= 0.3
    y = np.fft.irfft(X, len(x))
    d = int(0.09 * CSR); out = y.copy(); out[d:] += y[:-d] * 0.35
    return out * 1.6

def voice_track_p5():
    voice = np.zeros(int(EP.dur * CSR) + CSR)
    for i in range(len(EP.durs)):
        x = load_audio(HERE / 'vo' / f'l{i:02d}.mp3')
        if i in MUFFLED:
            x = door_filter(x)
        elif i in RADIO_LINES:
            x = radio_filter(x)
        j = int(EP.S[i] * CSR); voice[j:j + len(x)] += x[:len(voice) - j]
    return voice

def build_sfx():
    tr = Track(DUR)
    tr.drone(0, END, 0.08)
    def crackle(tm, d, g=0.25):
        n = tr.rng.standard_normal(int(d * SR)); gate = (tr.rng.random(len(n)) < 0.02).astype(float)
        tr.add(tm, tr.lowpass(n * gate, 3) * 6, g)
    def click(tm, g=0.35):
        t = tr.t(0.05); tr.add(tm, np.sin(2 * np.pi * 900 * t) * np.exp(-t * 90), g)
    # roof alarm (outdoors, thin) until someone switches it off
    tm = 0.0
    while tm < OFF:
        g = 0.09 if tm < S[4] else 0.16
        d = min(0.5, OFF - tm)
        t = tr.t(d); env = np.minimum(1, t / 0.01) * np.minimum(1, (d - t) / 0.02 + 1e-3)
        tr.add(tm, np.sign(np.sin(2 * np.pi * (2800 + 300 * np.sin(2 * np.pi * 6 * t)) * t)) * 0.35 * np.clip(env, 0, 1), g)
        tm += 0.75
    # wind on the roof until the drop
    d = DROP - 0.0
    n = tr.lowpass(tr.rng.standard_normal(int(d * SR)), 120) * 8
    lfo = 0.6 + 0.4 * np.sin(2 * np.pi * 0.25 * tr.t(d))
    fade = np.minimum(1, (d - tr.t(d)) / 0.3)
    tr.add(0, n * lfo * fade, 0.3)
    tr.heartbeat(0, S[1], bpm=96, gain=0.45)
    # many feet reaching the top
    tr.steps(S[1] + 0.2, SLAM - S[1], 0.19, 0.16)
    tr.steps(S[1] + 0.35, SLAM - S[1], 0.23, 0.13)
    tr.stinger(EYES, 0.5)
    # slam + bangs
    tr.knock(SLAM, 1.4); tr.knock(SLAM + 0.04, 0.9)
    for h, g in ((HIT1, 1.6), (HIT2, 1.6), (HIT3, 0.8)):
        tr.knock(h, g); tr.knock(h + 0.03, g * 0.6)
    tr.stinger(HIT1, 0.5)
    # alarm cut: a clunk, then near-silence + heartbeat
    click(OFF, 0.45)
    tr.heartbeat(OFF + 0.4, S[8] - OFF, bpm=66, gain=0.5)
    tr.stinger(S[7] - 0.1, 0.55)
    # phone on: buzz + emergency alert tone
    tr.buzz(S[8] + 1.0, 0.4, 0.12)
    tr.alert(ALERT + 0.2, 0.16)
    # skylight: creak, then the drop onto the shelves
    d = 1.0; t = tr.t(d)
    creak = np.sin(2 * np.pi * (180 + 60 * np.sin(2 * np.pi * 3 * t)) * t) * (0.5 + 0.5 * np.sin(2 * np.pi * 11 * t)) * np.exp(-t * 1.5)
    tr.add(OPEN, creak, 0.18)
    tr.knock(DROP + 0.35, 1.3); tr.knock(DROP + 0.55, 0.8); tr.knock(DROP + 0.75, 0.9)
    # library: speaker click + crackle under the stitched announcement
    click(CLICK, 0.5)
    crackle(CLICK + 0.1, S[14] - CLICK, 0.3)
    for j in (1.05, 2.45):
        crackle(S[14] + j - 0.1, 0.25, 0.5)
    crackle(S[14] + DURS[14], 0.5, 0.3)
    tr.heartbeat(S[14], END - S[14], bpm=80, gain=0.55)
    tr.stinger(S[15] + 0.2, 0.7)
    tr.stinger(END, 0.9)
    return tr.buf

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'video'
    OUT.mkdir(exist_ok=True)
    if mode == 'stills':
        ts = [float(x) for x in sys.argv[2:]] or [0.8, 1.8, 3.6, 6.5, 8.8, 10.5, 12.0, 14.0, 17.0, 19.0, 21.5, 26.5, 29.5, 33.5,
                                                  36.0, 39.0, 42.0, 46.0, 50.0, 52.0, 55.5, 58.5, 61.5, 64.5, 68.5, 71.0]
        render_stills(EP, TIMELINE, ts, OUT / 'stills', end_fn=sc_end)
        print('stills ->', OUT / 'stills', 'dur', round(EP.dur, 2), [round(s, 2) for s in S])
    else:
        render_video(EP, TIMELINE, OUT / 'video_silent.mp4', end_fn=sc_end)
        voice = voice_track_p5()
        mix_audio(voice, build_sfx(), OUT / 'mix.wav')
        mux(OUT / 'video_silent.mp4', OUT / 'mix.wav', OUT / 'final.mp4')
        print('final ->', OUT / 'final.mp4', round(EP.dur, 2), 's')
