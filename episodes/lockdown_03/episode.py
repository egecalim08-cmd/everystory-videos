"""Lockdown — Part 3 (cinematic 2.5D).

Usage (from the repo root, after tools/setup.sh):
  python3 episodes/lockdown_03/episode.py stills      # QA frames -> out/stills
  python3 episodes/lockdown_03/episode.py video       # full render + audio mix -> out/final.mp4

vo/l01.mp3 is Jordan's "Come out. It's safe." from Part 2 (lockdown_02/vo/l07.mp3), reused on purpose:
the infected repeat recordings, so it must be the exact same clip.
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
from cine import Episode, Cine, word_captions, grade, end_card, render_stills, render_video, load_audio, radio_filter, mix_audio, mux
from cine import SR as CSR
from sfx import Track, SR

OUT = HERE / 'out'
DURS = json.load(open(HERE / 'vo' / 'durs.json'))
TEXT = ["Every thirty seconds, the same voice comes through the door.",
        '"Come out. It\'s safe."',
        '"It repeats what it hears. So nobody says a word."',
        "So you talk the only way you can. On your phones.",
        "Maya texts the plan.",
        "But it's still standing right outside. Listening.",
        "Mr. Reyes grabs a lab timer and sets it for sixty seconds.",
        "He slides it under the door, hard, down the hall.",
        "It starts beeping. The shadow in the window turns... and follows it.",
        "Reyes opens the door. Every step in the hallway sounds too loud.",
        "Halfway there, the beeping stops.",
        "Reyes jams the key in. The stairwell door clicks shut behind you.",
        "Then every phone in the group buzzes at once.",
        "A photo. From Jordan's phone. The gym, in the dark.",
        "Everyone is standing in rows... facing the camera.",
        "So who is still holding Jordan's phone?"]
MUFFLED = (1,)                # Jordan's recording, heard through the door
EP = Episode(TEXT, DURS, gaps={0: 0.15, 1: 0.35, 4: 2.6, 7: 0.2, 9: 0.2, 10: 0.45, 11: 0.3, 12: 0.25, 13: 1.4, 14: 0.35})
S, DURS, END, DUR = EP.S, EP.durs, EP.end, EP.dur
cine = Cine()
SET_T = S[6] + 2.2            # timer reads 01:00 and START is pressed
BEEP_ON = S[8] + 0.15         # beeping starts
BEEP_OFF = S[10] + 1.25       # beeping stops ("Halfway there, the beeping stops.")
SHUT = S[11] + 2.6            # stairwell door clicks shut
BUZZ = S[12] + 0.6            # all phones buzz
PHOTO = S[13] + 0.5           # photo arrives in the chat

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

def hall(t, extra=None, zoom=1.0, k=0.0, cy=980):
    """hallway seen through the narrow door window (scaled into the window)"""
    def draw(c, wx, wy, ww, wh):
        sx, sy = shake_offset(t, k * 10)
        c.save()
        c.translate(wx + ww / 2, wy + wh / 2); c.scale(0.62 * zoom, 0.62 * zoom); c.translate(-W / 2 + sx, -cy + sy)
        school_hallway(c, t, alarm=0.6 + 0.4 * math.sin(t * 7))
        if extra:
            extra(c)
        c.restore()
    return draw

def jordan_near(t, talk=False, tilt=0.0):
    def draw(c):
        p = default_pose(); p.update(look=(0, 0.1), blink=0, tilt=tilt, mouth=talk_at(t, talk))
        draw_character(c, 540, 2150, 2.3, 'jordan_inf', p, facing=0)
    return draw

JORDAN_BACK = dict(LOOKS['jordan_inf'], silhouette=True)   # seen from behind: no face

def sharing_phones(t, lt):
    """dark corner: the class hunched over glowing phones"""
    def bg(b, t):
        camera(b, 1.03, W / 2, 900)
        dark_corner(b, t)
        for k, (x, y, s_, lk) in enumerate([(240, 1250, 0.8, 3), (420, 1230, 0.76, 0), (700, 1240, 0.78, 2), (880, 1260, 0.8, 4)]):
            pp = default_pose(); pp.update(arm_f=1.0, elbow_f=0.95, look=(0.6, 0.6), hold='phone', blink=blink_at(t, k + 3))
            draw_character(b, x, y, s_, STUDENTS[lk], pp, facing=1 if k % 2 == 0 else -1)
    def fg(c, t):
        camera(c, 1.0 + 0.05 * ease(prog(lt, 0, 4.0)), W / 2, 1300)
        y = default_pose(); y.update(arm_f=1.05, elbow_f=0.95, look=(1, 0.7), brow=0.6, hold='phone', blink=blink_at(t, 1))
        draw_character(c, 230, 2080, 1.5, 'you', y, facing=1)
        m = default_pose(); m.update(arm_f=1.05, elbow_f=0.95, look=(-1, 0.7), brow=0.5, hold='phone', blink=blink_at(t, 2))
        draw_character(c, 860, 2100, 1.45, 'maya', m, facing=-1)
        dim(c, 0.3)
    return bg, fg

# ---------------------------------------------------------------- scenes
def sc_door_voice(ctx, t):
    """hook: the head silhouette in the door window; you and Maya frozen in the dark"""
    lt = t - S[0]
    def bg(b, t):
        camera(b, 1.18 + 0.10 * ease(prog(lt, 0, 4.2)), 615, 700)
        classroom_door(b, t, dark=1.0)
        b.save(); b.rectangle(570, 430, 90, 310); b.clip()
        sway = 4 * math.sin(t * 1.7)
        setc(b, '#0A0D14', 0.92); circle(b, 615 + sway, 640, 46); b.fill()
        b.rectangle(560 + sway, 680, 110, 200); b.fill()
        b.restore()
    def fg(c, t):
        camera(c, 1.0, W / 2, 1300)
        y = default_pose(); y.update(look=(1, -0.6), brow=1.0, blink=blink_at(t, 1, 5.0))
        draw_character(c, 150, 2150, 1.6, 'you', y, facing=1)
        m = default_pose(); m.update(look=(1, -0.6), brow=1.0, blink=blink_at(t, 2, 5.0))
        draw_character(c, 980, 2200, 1.55, 'maya', m, facing=-1)
        dim(c, 0.5)
    cine.frame(ctx, t, bg, fg, blur=2, rim=('#9FB4CC', 0.4, 6, -3), dust=0.15)

def sc_come_out(ctx, t):
    lt = t - S[1]
    window_pov(ctx, hall(t, extra=jordan_near(t, talk=lt < DURS[1], tilt=0.18), zoom=1.12 + 0.06 * ease(prog(lt, 0, 2.5))), t)
    red_pulse(ctx, t)

def sc_reyes_whisper(ctx, t):
    lt = t - S[2]
    def bg(b, t):
        camera(b, 1.08, 760, 900)
        classroom(b, t, dark=1.0)
    def fg(c, t):
        camera(c, 1.55 + 0.08 * ease(prog(lt, 0, 4.2)), 560, 1000)
        p = default_pose(); p.update(look=(-1, 0.1), brow=0.9, lean=0.1, mouth=0.3 * talk_at(t, lt < DURS[2] - 0.2),
                                     blink=blink_at(t, 6))
        draw_character(c, 620, 1520, 1.3, 'reyes', p, facing=-1)
        dim(c, 0.3)
    cine.frame(ctx, t, bg, fg, blur=5, rim=('#9FB4CC', 0.5, -6, -3), dust=0.2)

def sc_phones(ctx, t):
    bg, fg = sharing_phones(t, t - S[3])
    cine.frame(ctx, t, bg, fg, blur=4, rim=('#8DB8FF', 0.45, 6, -4), dust=0.2)

def sc_plan_chat(ctx, t):
    t0 = S[4] + 0.6
    phone_chat(ctx, t, 'chem 3rd period', [(t0, 'roof stairs are 3 doors down', False, True, 'maya'),
                                           (t0 + 1.6, 'i have the key', False, True, 'Mr. Reyes'),
                                           (t0 + 3.1, "it's still out there", True, False)])

def sc_listening(ctx, t):
    lt = t - S[5]
    window_pov(ctx, hall(t, extra=jordan_near(t, tilt=0.18 + 0.22 * ease(prog(lt, 0.8, 2.6))),
                         zoom=1.25 + 0.25 * ease(prog(lt, 0, 3.8)), cy=1080), t)
    red_pulse(ctx, t, 0.4, 1.1)

def sc_timer_set(ctx, t):
    lt = t - S[6]
    # the display counts up as he taps MIN, then START; it starts counting down
    if t < S[6] + 1.2:
        secs = 0
    elif t < SET_T:
        secs = 60
    else:
        secs = 60 - (t - SET_T)
    press = 1.0 if (S[6] + 0.9 < t < S[6] + 1.15) or (SET_T - 0.12 < t < SET_T + 0.12) else 0.0
    def bg(b, t):
        camera(b, 1.05, W / 2, 1000)
        lab_bench_close(b, t)
    def fg(c, t):
        camera(c, 1.0 + 0.08 * ease(prog(lt, 0, 4.3)), W / 2, 900)
        lab_timer(c, W / 2, 900, 1.6, secs, led=0.0, press=press)
        # Reyes's thumb on the START button
        tx = W / 2 + 208 * (1 if t > S[6] + 1.6 else 0) - 0
        setc(c, '#B9835C'); ellipse(c, tx, 1120 + 10 * press, 70, 48); c.fill()
        setc(c, '#8FB3D9'); poly(c, [(tx - 90, 1150), (tx + 90, 1150), (tx + 140, H), (tx - 140, H)]); c.fill()   # sleeve
        dim(c, 0.15)
    cine.frame(ctx, t, bg, fg, blur=4, rim=('#BFD6FF', 0.3, 0, -5), dust=0.2)

def sc_slide(ctx, t):
    lt = t - S[7]
    slide = prog(lt, 0.9, 1.7)
    k = math.exp(-(lt - 0.9) * 6) if lt > 0.9 else 0
    sx, sy = shake_offset(t, 6 * k)
    ctx.save(); camera(ctx, 1.0 + 0.05 * ease(prog(lt, 0, 3.8)), W / 2, 1100, sx, sy)
    door_bottom(ctx, t, slide=slide, secs=60 - (t - SET_T))
    ctx.restore()
    vignette_dark(ctx, 0.7)

def sc_follow(ctx, t):
    """through the window: the timer blinking far down the hall; Jordan turns and walks toward it"""
    lt = t - S[8]
    turn = 2.3                               # seconds into the line when he turns away
    def extra(c):
        hall_timer(c, t, x=560, y=1110, s=0.16, beeping=True)
        if lt < turn:
            jordan_near(t, tilt=0.4 * math.sin(min(lt, 1.4) * 2.2))(c)
        else:
            w = ease(prog(lt, turn, turn + 3.4))
            p = walk_pose((t - S[8]) * 8); p.update(tilt=0.15 * math.sin(t * 3))
            draw_character(c, 540, lerp(2050, 1250, w), lerp(2.0, 0.75, w), JORDAN_BACK, p, facing=0)
    window_pov(ctx, hall(t, extra=extra, zoom=1.1 - 0.06 * ease(prog(lt, 0, 5))), t)
    red_pulse(ctx, t, 0.3, 2.0)

def sc_sneak(ctx, t):
    """in the hallway: Reyes, Maya and you creeping toward camera, Jordan's back far behind near the beeping"""
    lt = t - S[9]
    def bg(b, t):
        camera(b, 1.05, W / 2, 980)
        school_hallway(b, t, alarm=0.6 + 0.4 * math.sin(t * 7))
        hall_timer(b, t, x=560, y=1060, s=0.12)
        p = default_pose(); p.update(tilt=0.25 * math.sin(t * 2.1))
        draw_character(b, 560, 1090, 0.42, JORDAN_BACK, p, facing=0)
    def fg(c, t):
        camera(c, 1.0 + 0.04 * ease(prog(lt, 0, 5)), W / 2, 1250)
        for k, (x, look, sc0, seed) in enumerate(((300, 'reyes', 1.05, 6), (560, 'maya', 0.98, 2), (790, 'you', 1.02, 1))):
            adv = ease(prog(lt, 0.2 + k * 0.4, 5.3))
            s_ = sc0 * lerp(0.8, 1.15, adv)
            p = walk_pose(t * 4 + k * 1.3)
            p.update(look=(0.3 if k == 0 else -0.3, -0.1), brow=0.9, blink=blink_at(t, seed), arm_f=0.25, arm_b=0.25)
            draw_character(c, x, lerp(1600, 1820, adv), s_, look, p, facing=0)
        dim(c, 0.2)
    cine.frame(ctx, t, bg, fg, blur=3, rim=('#FF6B6B', 0.4, 0, -4), dust=0.2)

def sc_beep_stops(ctx, t):
    lt = t - S[10]
    stopped = t >= BEEP_OFF
    def bg(b, t):
        camera(b, 1.4, 560, 1080)
        school_hallway(b, t, alarm=0.6 + 0.4 * math.sin(t * 7))
        if t < BEEP_OFF + 0.8:
            p = default_pose(); p.update(tilt=0.25)
            draw_character(b, 560, 1300, 0.9, JORDAN_BACK, p, facing=0)
        else:   # he has turned around: white eyes in the dark
            p = default_pose(); p.update(tilt=0.3, blink=0)
            draw_character(b, 560, 1300, 0.9, 'jordan_inf', p, facing=0)
    def fg(c, t):
        camera(c, 1.0 + 0.06 * ease(prog(lt, 0, 3)), W / 2, 1100)
        c.save(); c.translate(W / 2, 1650); c.scale(1, 0.5)
        lab_timer(c, 0, 0, 1.15, max(0.0, 60 - (t - SET_T)), led=0.0 if stopped else (1.0 if (t * 2) % 1 < 0.45 else 0.0))
        c.restore()
    cine.frame(ctx, t, bg, fg, blur=5, rim=('#FF6B6B', 0.3, 0, -4), dust=0.15)
    if t >= BEEP_OFF + 0.8:
        red_pulse(ctx, t, 0.45, 1.8)

def sc_stairwell(ctx, t):
    lt = t - S[11]
    door = 0.6 * (1 - ease(prog(t, SHUT - 0.9, SHUT)))
    k = math.exp(-(t - SHUT) * 7) if t >= SHUT else 0
    sx, sy = shake_offset(t, 3 + 10 * k)
    def bg(b, t):
        camera(b, 1.02, W / 2, 960, sx, sy)
        stairwell(b, t, door=door)
    def fg(c, t):
        camera(c, 1.0, W / 2, 1150, sx, sy)
        r = default_pose(); r.update(arm_f=lerp(1.4, 0.2, ease(prog(t, SHUT, SHUT + 0.5))), elbow_f=0.2, look=(-1, 0), brow=0.9, blink=blink_at(t, 6))
        draw_character(c, 560, 1700, 1.15, 'reyes', r, facing=-1)
        m = default_pose(); m.update(look=(-1, -0.2), brow=1.0, blink=blink_at(t, 2))
        draw_character(c, 760, 1620, 1.05, 'maya', m, facing=-1)
        y = default_pose(); y.update(look=(-1, -0.1), brow=1.0, blink=blink_at(t, 1))
        draw_character(c, 930, 1560, 1.1, 'you', y, facing=-1)
        dim(c, 0.25)
    cine.frame(ctx, t, bg, fg, blur=3, rim=('#FFF1C2', 0.35, -5, -3), dust=0.3)
    if k > 0:
        setc(ctx, '#000000', 0.45 * k); ctx.rectangle(0, 0, W, H); ctx.fill()

def sc_buzz(ctx, t):
    lt = t - S[12]
    on = t >= BUZZ
    jit = 4 * math.sin(t * 80) if on and t < BUZZ + 1.2 else 0
    def bg(b, t):
        camera(b, 1.1, W / 2, 960)
        stairwell(b, t, door=0.0)
    def fg(c, t):
        camera(c, 1.25 + 0.06 * ease(prog(lt, 0, 3.5)), W / 2, 1250)
        for (x, y, s_, look, seed, f) in ((300, 1720, 1.15, 'reyes', 6, 1), (560, 1700, 1.1, 'maya', 2, 1), (820, 1720, 1.15, 'you', 1, -1)):
            p = default_pose()
            if on:
                p.update(arm_f=1.05, elbow_f=0.95, hold='phone')
            p.update(look=(f * 0.6, 0.6 if on else 0), brow=1.0, blink=blink_at(t, seed))
            draw_character(c, x + jit, y, s_, look, p, facing=f)
        dim(c, 0.3)
    cine.frame(ctx, t, bg, fg, blur=4, rim=('#8DB8FF', 0.5 if on else 0.2, 0, -5), dust=0.25)

def sc_photo_chat(ctx, t):
    gym = gym_photo_surface()
    phone_chat(ctx, t, 'chem 3rd period', [(-1, "it's still out there", True, False),
                                           (PHOTO, gym, False, False, 'jordan')],
               shake=1.0 if BUZZ - 0.2 < t < BUZZ + 0.6 else 0.0)

def gym_full(ctx, t, zoom, cx, cy):
    gym = gym_photo_surface()
    ctx.save()
    vgrad(ctx, 0, 0, W, H, '#000', '#000')
    camera(ctx, zoom, cx, cy)
    sc = H / gym.get_height(); ctx.translate((W - gym.get_width() * sc) / 2, 0); ctx.scale(sc, sc)
    ctx.set_source_surface(gym, 0, 0); ctx.get_source().set_filter(cairo.FILTER_BILINEAR); ctx.paint()
    ctx.restore()

def sc_rows(ctx, t):
    lt = t - S[14]
    gym_full(ctx, t, 1.0 + 0.15 * ease(prog(lt, 0, 4.2)), W / 2, H * 0.62)
    vignette_dark(ctx, 0.6)

def sc_who(ctx, t):
    lt = t - S[15]
    gym_full(ctx, t, 1.5 + 0.7 * ease(prog(lt, 0, 3.0)), W / 2, H * 0.66)
    red_pulse(ctx, t, 0.45, 1.6)

def sc_end(ctx, t):
    end_card(ctx, EP, t, 'PART 4?', 'LOCKDOWN')

TIMELINE = [
    (0, S[1], sc_door_voice, 1440),
    (S[1], S[2], sc_come_out, 1700),
    (S[2], S[3], sc_reyes_whisper, 1650),
    (S[3], S[4], sc_phones, 1440),
    (S[4], S[5], sc_plan_chat, 1800),
    (S[5], S[6], sc_listening, 1700),
    (S[6], S[7], sc_timer_set, 1500),
    (S[7], S[8], sc_slide, 700),
    (S[8], S[9], sc_follow, 1700),
    (S[9], S[10], sc_sneak, 1440),
    (S[10], S[11], sc_beep_stops, 1360),
    (S[11], S[12], sc_stairwell, 1440),
    (S[12], S[13], sc_buzz, 1440),
    (S[13], S[14], sc_photo_chat, 1800),
    (S[14], S[15], sc_rows, 1700),
    (S[15], END, sc_who, 1700),
    (END, DUR + 1, sc_end, None),
]

# ---------------------------------------------------------------- audio
def door_filter(x):
    """voice heard through a closed classroom door: muffled, a little room echo, slightly flat."""
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / CSR)
    X[f > 1400] *= 0.12; X[f < 120] *= 0.3
    y = np.fft.irfft(X, len(x))
    d = int(0.07 * CSR); out = y.copy(); out[d:] += y[:-d] * 0.3
    return out * 1.5

def voice_track_p3():
    voice = np.zeros(int(EP.dur * CSR) + CSR)
    for i in range(len(EP.durs)):
        x = load_audio(HERE / 'vo' / f'l{i:02d}.mp3')
        if i in MUFFLED:
            x = door_filter(x)
        j = int(EP.S[i] * CSR); voice[j:j + len(x)] += x[:len(voice) - j]
    return voice

def build_sfx():
    tr = Track(DUR)
    tr.drone(0, END, 0.08)
    def ding(tm, g=0.14):
        t = tr.t(0.35); tr.add(tm, np.sin(2 * np.pi * 1320 * t) * np.exp(-t * 14) + np.sin(2 * np.pi * 1760 * t) * np.exp(-t * 18) * 0.5, g)
    def beep(tm, g=0.22):
        t = tr.t(0.16); env = np.minimum(1, t / 0.005) * np.minimum(1, (0.16 - t) / 0.01)
        tr.add(tm, np.sign(np.sin(2 * np.pi * 2900 * t)) * 0.5 * env, g)
    def tap(tm, g=0.3):
        t = tr.t(0.04); tr.add(tm, np.sin(2 * np.pi * 1800 * t) * np.exp(-t * 120), g)
    tr.heartbeat(0, S[3], bpm=80, gain=0.5)
    # chat dings
    t0 = S[4] + 0.6
    for tm in (t0, t0 + 1.6):
        ding(tm, 0.08)
    tap(t0 + 3.0, 0.15)
    # timer: MIN taps, START
    for k in range(3):
        tap(S[6] + 0.5 + k * 0.22)
    tap(SET_T, 0.4)
    # slide under the door
    n = tr.lowpass(tr.rng.standard_normal(int(0.8 * SR)), 3) * np.exp(-tr.t(0.8) * 3)
    tr.add(S[7] + 0.9, n, 0.35)
    # beeping, heard from far away (quieter in the classroom, a little louder in the hall)
    tm = BEEP_ON
    while tm < BEEP_OFF:
        g = 0.08 if tm < S[9] else 0.13
        beep(tm, g); beep(tm + 0.22, g)
        tm += 1.0
    # shuffling feet in the hall
    tr.steps(S[8] + 2.4, 3.0, 0.55, 0.12)
    tr.steps(S[9] + 0.3, 4.6, 0.42, 0.1)
    tr.heartbeat(S[9], S[11] + 2.6 - S[9], bpm=118, gain=0.55)
    tr.stinger(BEEP_OFF + 0.8, 0.6)
    # keys + door shut + click
    for k in range(5):
        t = tr.t(0.06); tr.add(S[11] + 0.4 + k * 0.09, np.sin(2 * np.pi * (3200 + 400 * k) * t) * np.exp(-t * 90), 0.12)
    tr.knock(SHUT, 1.6)
    t = tr.t(0.05); tr.add(SHUT + 0.15, np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 80), 0.3)
    # every phone buzzes at once
    for k in range(3):
        tr.buzz(BUZZ + k * 0.04, 1.1, 0.12)
    ding(PHOTO, 0.16)
    tr.heartbeat(S[13] + 1.0, END - S[13] - 1.0, bpm=70, gain=0.6)
    tr.stinger(S[15] + 0.1, 0.8)
    tr.stinger(END, 0.9)
    return tr.buf

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'video'
    OUT.mkdir(exist_ok=True)
    if mode == 'stills':
        ts = [float(x) for x in sys.argv[2:]] or [1.5, 5.0, 8.0, 12, 16, 19, 22, 24, 28, 30.5, 34, 36, 39, 42, 45, 48, 51, 54, 57, 60, 63, 66, 69]
        render_stills(EP, TIMELINE, ts, OUT / 'stills', end_fn=sc_end)
        print('stills ->', OUT / 'stills', 'dur', round(EP.dur, 2), [round(s, 2) for s in S])
    else:
        render_video(EP, TIMELINE, OUT / 'video_silent.mp4', end_fn=sc_end)
        voice = voice_track_p3()
        mix_audio(voice, build_sfx(), OUT / 'mix.wav')
        mux(OUT / 'video_silent.mp4', OUT / 'mix.wav', OUT / 'final.mp4')
        print('final ->', OUT / 'final.mp4', round(EP.dur, 2), 's')
