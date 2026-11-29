"""Lockdown — Part 4 (cinematic 2.5D).

Usage (from the repo root, after tools/setup.sh):
  python3 episodes/lockdown_04/episode.py stills      # QA frames -> out/stills
  python3 episodes/lockdown_04/episode.py video       # full render + audio mix -> out/final.mp4

vo/l07.mp3 is Dawson's "All students, please report to the gym. You are safe now." from Part 1
(lockdown_01/vo/l13.mp3), reused on purpose: the infected repeat recordings word for word.
"""
import json, math, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'engine'))
import numpy as np
import cairo
from engine import *
from comic import school_hallway
from lock_sets import *
from cine import Episode, Cine, word_captions, grade, end_card, render_stills, render_video, voice_track, mix_audio, mux
from sfx import Track, SR

OUT = HERE / 'out'
DURS = json.load(open(HERE / 'vo' / 'durs.json'))
TEXT = ["Jordan got infected twenty minutes ago. His phone just texted your class.",
        "One message. Word for word, the plan Maya sent.",
        '"It\'s reading our chat. It knows where we are."',
        "Mr. Reyes powers off every phone. Then you climb.",
        "Four floors up, the roof door. A red sign: ALARM WILL SOUND.",
        "Reyes stops. An alarm means every one of them hears it.",
        "Then the speaker on the landing crackles.",
        '"All students, please report to the gym. You are safe now."',
        "Same announcement as this morning. Same words. Same pauses.",
        "Far below, the stairwell door bangs open.",
        "Footsteps. Lots of them. Coming up.",
        "Reyes hits the bar. The alarm screams.",
        "Daylight. Wind. For one second, you're safe.",
        "Then you look over the edge.",
        "The parking lot is full of them. Hundreds.",
        "And every single face is turned up. At you."]
RADIO_LINES = (7,)            # Dawson through the stairwell speaker
EP = Episode(TEXT, DURS, gaps={1: 1.5, 4: 0.7, 6: 0.25, 7: 0.35, 8: 0.2, 9: 0.3, 10: 0.2, 11: 0.4, 12: 0.3, 13: 0.2, 14: 0.4})
S, DURS, END, DUR = EP.S, EP.durs, EP.end, EP.dur
cine = Cine()
CUT0 = S[0] + 2.5             # Jordan close-up -> stairwell phones
BUZZ = S[0] + 2.8             # every phone buzzes
MSG = S[1] + 1.1              # Jordan's phone sends Maya's plan back
CLIMB = S[3] + 2.1            # power-off -> climbing
BANG = S[9] + 1.5             # bottom door bangs open
PUSH = S[11] + 0.9            # Reyes hits the bar: alarm starts
WIND = S[12]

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

def alarm_flash(ctx, t, a=0.18):
    if t >= PUSH and (t * 4) % 1 < 0.5:
        setc(ctx, '#FF1E1E', a); ctx.rectangle(0, 0, W, H); ctx.fill()

def trio(c, t, xs=(300, 560, 820), y=1720, s=1.12, looks=None, phones=False, jit=0.0, brow=1.0, facing=(1, 1, -1)):
    for (x, look, seed, f) in zip(xs, ('reyes', 'maya', 'you'), (6, 2, 1), facing):
        p = default_pose()
        if phones:
            p.update(arm_f=1.05, elbow_f=0.95, hold='phone')
        p.update(look=looks or (f * 0.6, 0.6 if phones else 0), brow=brow, blink=blink_at(t, seed))
        draw_character(c, x + jit, y, s, look, p, facing=f)

# ---------------------------------------------------------------- scenes
def sc_jordan(ctx, t):
    """hook: infected Jordan, close, in the red hallway"""
    lt = t - S[0]
    def bg(b, t):
        camera(b, 1.1, W / 2, 980)
        school_hallway(b, t, alarm=0.6 + 0.4 * math.sin(t * 7))
    def fg(c, t):
        camera(c, 1.0 + 0.10 * ease(prog(lt, 0, 2.5)), W / 2, 900)
        p = default_pose(); p.update(look=(0, 0.1), tilt=0.12 + 0.1 * math.sin(t * 2.3), arm_f=0.1, arm_b=0.1)
        draw_character(c, 540, 2130, 2.6, 'jordan_inf', p, facing=0)
    cine.frame(ctx, t, bg, fg, blur=5, rim=('#FF6B6B', 0.5, 0, -6), dust=0.15)
    red_pulse(ctx, t, 0.35, 1.4)

def sc_buzz(ctx, t):
    """stairwell: every phone lights up at once"""
    on = t >= BUZZ
    jit = 4 * math.sin(t * 80) if on and t < BUZZ + 1.0 else 0
    def bg(b, t):
        camera(b, 1.1, W / 2, 960)
        stairwell(b, t, door=0.0)
    def fg(c, t):
        camera(c, 1.25 + 0.05 * ease(prog(t, CUT0, S[1])), W / 2, 1250)
        trio(c, t, phones=on, jit=jit)
        dim(c, 0.3)
    cine.frame(ctx, t, bg, fg, blur=4, rim=('#8DB8FF', 0.5 if on else 0.2, 0, -5), dust=0.25)

def sc_chat(ctx, t):
    phone_chat(ctx, t, 'chem 3rd period', [(-1, 'roof stairs are 3 doors down', False, False, 'maya'),
                                           (-1, 'i have the key', False, False, 'Mr. Reyes'),
                                           (-1, "it's still out there", True, False),
                                           (MSG, 'roof stairs are 3 doors down', False, True, 'jordan')],
               shake=1.0 if MSG - 0.05 < t < MSG + 0.35 else 0.0)
    if t >= MSG + 1.6:     # highlight: the same words
        a = 0.5 + 0.5 * math.sin((t - MSG) * 6)
        setc(ctx, '#FF453A', 0.10 * a); ctx.rectangle(0, 0, W, H); ctx.fill()

def sc_maya(ctx, t):
    lt = t - S[2]
    def bg(b, t):
        camera(b, 1.15, 600, 1000)
        stairwell(b, t, door=0.0)
    def fg(c, t):
        camera(c, 1.6 + 0.08 * ease(prog(lt, 0, 3.8)), 560, 1000)
        p = default_pose(); p.update(look=(-0.6, 0.2), brow=1.0, mouth=0.3 * talk_at(t, lt < DURS[2] - 0.2),
                                     arm_f=1.05, elbow_f=0.95, hold='phone', blink=blink_at(t, 2))
        draw_character(c, 580, 1520, 1.3, 'maya', p, facing=-1)
        dim(c, 0.25)
    cine.frame(ctx, t, bg, fg, blur=6, rim=('#8DB8FF', 0.55, -6, -3), dust=0.2)

def sc_power(ctx, t):
    phone_power_off(ctx, t, S[3] + 0.35)

def sc_climb(ctx, t):
    """dark stairwell (phones off): the three of you climbing, only the emergency lamps on"""
    lt = t - CLIMB
    def bg(b, t):
        camera(b, 1.0, W / 2, 960)
        stairwell(b, t, door=0.0)
    def fg(c, t):
        camera(c, 1.0, W / 2, 960)
        for k, (look, seed) in enumerate((('reyes', 6), ('maya', 2), ('you', 1))):
            u = clamp(0.15 + 0.11 * lt - k * 0.17, 0, 1)   # progress along the flight
            step = 1 + int(u * 7)
            x = 560 + step * 70 + 20; y = 1500 - step * 95 + 0
            p = walk_pose(t * 6 + k * 1.7); p.update(look=(1, -0.4), brow=0.9, blink=blink_at(t, seed), lean=0.08)
            draw_character(c, x - 70, y, 0.78, look, p, facing=1)
        dim(c, 0.45)
    cine.frame(ctx, t, bg, fg, blur=3, rim=('#FFF1C2', 0.35, -4, -3), dust=0.3)
    vignette_dark(ctx, 0.6)

def sc_sign(ctx, t):
    lt = t - S[4]
    ctx.save(); camera(ctx, 1.0 + 0.35 * ease(prog(lt, 0.4, 5.5)), W / 2, 820)
    roof_door(ctx, t)
    ctx.restore()
    vignette_dark(ctx, 0.65)

def sc_reyes_stop(ctx, t):
    lt = t - S[5]
    def bg(b, t):
        camera(b, 1.2, 540, 900)
        roof_door(b, t)
    def fg(c, t):
        camera(c, 1.25 + 0.06 * ease(prog(lt, 0, 4.5)), W / 2, 1250)
        r = default_pose(); r.update(arm_f=lerp(1.45, 1.2, ease(prog(lt, 0.3, 1.2))), elbow_f=0.15, look=(1, -0.3), brow=0.9, blink=blink_at(t, 6))
        draw_character(c, 330, 1760, 1.2, 'reyes', r, facing=1)
        m = default_pose(); m.update(look=(1, -0.2), brow=1.0, blink=blink_at(t, 2))
        draw_character(c, 620, 1820, 1.1, 'maya', m, facing=-1)
        y = default_pose(); y.update(look=(-1, -0.4), brow=1.0, blink=blink_at(t, 1))
        draw_character(c, 860, 1800, 1.15, 'you', y, facing=-1)
        dim(c, 0.3)
    cine.frame(ctx, t, bg, fg, blur=5, rim=('#FF6B6B', 0.35, 0, -4), dust=0.2)

def sc_speaker(ctx, t):
    talking = S[7] <= t < S[7] + DURS[7]
    crackle = (S[6] + 1.0 < t < S[7]) and (t * 13) % 1 < 0.3
    lt = t - S[6]
    k = 3 if crackle else 0
    sx, sy = shake_offset(t, k)
    ctx.save(); camera(ctx, 1.0 + 0.12 * ease(prog(lt, 0, DURS[6] + DURS[7] + 0.5)), W / 2, 820, sx, sy)
    intercom_close(ctx, t, talk=1.0 if talking else (0.4 if crackle else 0.0), red=0.3)
    ctx.restore()
    setc(ctx, '#050A18', 0.35); ctx.rectangle(0, 0, W, H); ctx.fill()
    vignette_dark(ctx, 0.7)

def sc_listen(ctx, t):
    """the three of you frozen, faces lit by the exit sign"""
    lt = t - S[8]
    def bg(b, t):
        camera(b, 1.15, 540, 900)
        roof_door(b, t, dark=0.6)
    def fg(c, t):
        camera(c, 1.55 + 0.1 * ease(prog(lt, 0, 5.0)), W / 2, 1180)
        trio(c, t, xs=(300, 540, 780), y=1650, s=1.05, looks=(0, 0.5), facing=(0, 0, 0))
        dim(c, 0.3)
    cine.frame(ctx, t, bg, fg, blur=6, rim=('#FF6B6B', 0.4, 0, -5), dust=0.2)

def sc_down(ctx, t):
    lt = t - S[9]
    k = math.exp(-(t - BANG) * 6) if t >= BANG else 0
    sx, sy = shake_offset(t, 14 * k)
    ctx.save(); camera(ctx, 1.0 + 0.15 * ease(prog(lt, 0, BANG - S[9])), W / 2, 1180, sx, sy)
    stairwell_down(ctx, t, door_light=ease(prog(t, BANG, BANG + 0.25)))
    ctx.restore()
    vignette_dark(ctx, 0.6)

def sc_climbers(ctx, t):
    lt = t - S[10]
    ctx.save(); camera(ctx, 1.15 + 0.12 * ease(prog(lt, 0, 3.8)), W / 2, 1180)
    stairwell_down(ctx, t, door_light=1.0, climbers=clamp(0.25 + lt / 3.2))
    ctx.restore()
    red_pulse(ctx, t, 0.35, 2.0)

def sc_push(ctx, t):
    lt = t - S[11]
    op = ease_out(prog(t, PUSH, PUSH + 0.7))
    k = math.exp(-(t - PUSH) * 7) if t >= PUSH else 0
    sx, sy = shake_offset(t, 12 * k)
    ctx.save(); camera(ctx, 1.05 + 0.1 * ease(prog(lt, 0, 3.5)), W / 2, 900, sx, sy)
    roof_door(ctx, t, open_=op, alarm=1.0 if t >= PUSH else 0.0)
    # Reyes's arms on the push bar
    if t < PUSH + 0.4:
        for hx in (420, 660):
            setc(ctx, '#8FB3D9'); poly(ctx, [(hx - 60, H), (hx + 60, H), (hx + 40, 1060), (hx - 40, 1060)]); ctx.fill()
            setc(ctx, '#B9835C'); ellipse(ctx, hx, 1040, 62, 44); ctx.fill()
    ctx.restore()
    alarm_flash(ctx, t, 0.12)
    if t >= PUSH:
        setc(ctx, '#FFFFFF', 0.6 * math.exp(-(t - PUSH) * 3)); ctx.rectangle(0, 0, W, H); ctx.fill()

def sc_roof(ctx, t):
    lt = t - S[12]
    def bg(b, t):
        camera(b, 1.05 + 0.03 * ease(prog(lt, 0, 5)), W / 2, 960)
        rooftop(b, t)
    def fg(c, t):
        camera(c, 1.0, W / 2, 1250)
        for (x, look, seed, f, s_) in ((300, 'reyes', 6, 1, 1.05), (560, 'maya', 2, -1, 0.98), (790, 'you', 1, -1, 1.02)):
            p = default_pose(); p.update(look=(f * 0.4, -0.5), brow=0.4, blink=blink_at(t, seed), tilt=-0.08,
                                         mouth=0.25 if look == 'you' else 0.0)
            draw_character(c, x, 1800, s_, look, p, facing=f)
    cine.frame(ctx, t, bg, fg, blur=3, rim=('#FFFFFF', 0.45, -4, -4), shade=False, dust=0.35, vig=0.45)
    alarm_flash(ctx, t, 0.06)

def sc_edge(ctx, t):
    lt = t - S[13]
    roof_edge_pov(ctx, t, lean=ease(prog(lt, 0.3, DURS[13] + 0.2)))
    vignette_dark(ctx, 0.45)

def sc_lot(ctx, t):
    lt = t - S[14]
    ctx.save(); camera(ctx, 1.0 + 0.25 * ease(prog(lt, 0, 3.8)), W / 2, 960)
    parking_lot(ctx, t, -60, -60, W + 120, H + 120, crowd=1.3, look_up=0.0, scale=1.1)
    ctx.restore()
    vignette_dark(ctx, 0.55)
    alarm_flash(ctx, t, 0.06)

def sc_faces(ctx, t):
    lt = t - S[15]
    if lt < 1.3:
        ctx.save(); camera(ctx, 1.25 + 0.15 * ease(prog(lt, 0, 1.3)), W / 2, 960)
        parking_lot(ctx, t, -60, -60, W + 120, H + 120, crowd=1.3, look_up=1.0, scale=1.1)
        ctx.restore()
    else:
        ctx.save(); camera(ctx, 1.0 + 0.2 * ease(prog(lt, 1.3, 4.0)), W / 2, 900)
        faces_up(ctx, t)
        ctx.restore()
    vignette_dark(ctx, 0.6)
    red_pulse(ctx, t, 0.4, 1.6)

def sc_end(ctx, t):
    end_card(ctx, EP, t, 'PART 5?', 'LOCKDOWN')

TIMELINE = [
    (0, CUT0, sc_jordan, 1440),
    (CUT0, S[1], sc_buzz, 1440),
    (S[1], S[2], sc_chat, 1680),
    (S[2], S[3], sc_maya, 1650),
    (S[3], CLIMB, sc_power, 1680),
    (CLIMB, S[4], sc_climb, 1440),
    (S[4], S[5], sc_sign, 1500),
    (S[5], S[6], sc_reyes_stop, 1440),
    (S[6], S[8], sc_speaker, 1480),
    (S[8], S[9], sc_listen, 1500),
    (S[9], S[10], sc_down, 1440),
    (S[10], S[11], sc_climbers, 1440),
    (S[11], S[12], sc_push, 1500),
    (S[12], S[13], sc_roof, 1440),
    (S[13], S[14], sc_edge, 1440),
    (S[14], S[15], sc_lot, 1440),
    (S[15], END, sc_faces, 1440),
    (END, DUR + 1, sc_end, None),
]

# ---------------------------------------------------------------- audio
def build_sfx():
    tr = Track(DUR)
    tr.drone(0, END, 0.08)
    def ding(tm, g=0.14):
        t = tr.t(0.35); tr.add(tm, np.sin(2 * np.pi * 1320 * t) * np.exp(-t * 14) + np.sin(2 * np.pi * 1760 * t) * np.exp(-t * 18) * 0.5, g)
    def crackle(tm, d, g=0.25):
        n = tr.rng.standard_normal(int(d * SR)); gate = (tr.rng.random(len(n)) < 0.02).astype(float)
        tr.add(tm, tr.lowpass(n * gate, 3) * 6, g)
    tr.heartbeat(0, S[3], bpm=92, gain=0.5)
    # every phone buzzes, then the message ding
    for k in range(3):
        tr.buzz(BUZZ + k * 0.05, 1.0, 0.12)
    ding(MSG, 0.16)
    tr.stinger(MSG + 1.4, 0.5)
    # power-off click
    t = tr.t(0.05); tr.add(S[3] + 1.4, np.sin(2 * np.pi * 900 * t) * np.exp(-t * 90), 0.3)
    # climbing (quiet steps on concrete)
    tr.steps(CLIMB + 0.1, S[4] - CLIMB + 1.0, 0.36, 0.12)
    # intercom: crackle + chime before the repeated announcement
    crackle(S[6] + 0.9, S[7] - S[6] - 0.9, 0.35)
    for f, d0 in ((784, 0.0), (659, 0.35)):
        t = tr.t(0.5); tr.add(S[7] - 0.7 + d0, np.sin(2 * np.pi * f * t) * np.exp(-t * 5), 0.08)
    crackle(S[7] + DURS[7], 0.6, 0.3)
    tr.heartbeat(S[8], S[11] - S[8], bpm=120, gain=0.55)
    # bottom door bangs open, then many feet coming up
    tr.knock(BANG, 1.4); tr.knock(BANG + 0.05, 0.8)
    tr.stinger(BANG, 0.6)
    tr.steps(S[10] + 0.1, PUSH - S[10], 0.21, 0.14)
    tr.steps(S[10] + 0.4, PUSH - S[10], 0.17, 0.12)
    tr.steps(S[10] + 0.25, PUSH - S[10], 0.29, 0.1)
    # push bar clunk + door alarm (loud inside, thinner outside), runs to the end
    tr.knock(PUSH, 1.2)
    tm = PUSH + 0.1
    while tm < END + 1.0:
        g = 0.2 if tm < S[12] else 0.09
        t = tr.t(0.5); env = np.minimum(1, t / 0.01) * np.minimum(1, (0.5 - t) / 0.02)
        tr.add(tm, np.sign(np.sin(2 * np.pi * (2800 + 300 * np.sin(2 * np.pi * 6 * t)) * t)) * 0.35 * env, g)
        tm += 0.75
    # wind on the roof
    d = END - WIND + 2.0
    n = tr.lowpass(tr.rng.standard_normal(int(d * SR)), 120) * 8
    lfo = 0.6 + 0.4 * np.sin(2 * np.pi * 0.25 * tr.t(d))
    tr.add(WIND, n * lfo * np.minimum(1, tr.t(d) / 0.6), 0.35)
    tr.stinger(S[14] + 0.1, 0.6)
    tr.heartbeat(S[14], END - S[14], bpm=70, gain=0.6)
    tr.stinger(S[15] + 1.2, 0.85)
    tr.stinger(END, 0.9)
    return tr.buf

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'video'
    OUT.mkdir(exist_ok=True)
    if mode == 'stills':
        ts = [float(x) for x in sys.argv[2:]] or [1.2, 3.5, 7.0, 10.0, 13.5, 16.0, 18.5, 22, 26, 30, 33.5, 37, 41, 44.5, 48, 51.5, 55, 58.5, 61.5, 64.5, 68, 71]
        render_stills(EP, TIMELINE, ts, OUT / 'stills', end_fn=sc_end)
        print('stills ->', OUT / 'stills', 'dur', round(EP.dur, 2), [round(s, 2) for s in S])
    else:
        render_video(EP, TIMELINE, OUT / 'video_silent.mp4', end_fn=sc_end)
        voice = voice_track(EP, HERE / 'vo', RADIO_LINES)
        mix_audio(voice, build_sfx(), OUT / 'mix.wav')
        mux(OUT / 'video_silent.mp4', OUT / 'mix.wav', OUT / 'final.mp4')
        print('final ->', OUT / 'final.mp4', round(EP.dur, 2), 's')
