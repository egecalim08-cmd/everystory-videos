"""Lockdown — Part 2 (cinematic 2.5D).

Usage (from the repo root, after tools/setup.sh):
  python3 episodes/lockdown_02/episode.py stills      # QA frames -> out/stills
  python3 episodes/lockdown_02/episode.py video       # full render + audio mix -> out/final.mp4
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
TEXT = ["One text says the gym is a trap. The intercom says you're safe.",
        "Jordan from the back row grabs his bag. Three others follow.",
        '"That was the principal. You\'re trusting a text?"',
        "Mr. Reyes steps in front of the door.",
        '"Sit down. Nobody opens this door."',
        "Jordan shoves past him and turns the lock.",
        "The hallway looks empty. He waves at the rest of you.",
        '"Come out. It\'s safe."',
        "They run. Then Ty lunges out from beside the door frame.",
        "A gray hand hooks around the door.",
        "Reyes throws his weight on it. You and Maya slam into it with him.",
        "The fingers slip back. The lock clicks.",
        "Ten minutes later, the class group chat buzzes.",
        "Then, right outside the door... Jordan's voice.",
        '"Come out. It\'s safe."',
        "Same words. Same pause. Like a recording."]
MUFFLED = (14,)               # the repeat: same clip as line 7, heard through the door
EP = Episode(TEXT, DURS, gaps={0: 0.2, 7: 0.25, 11: 0.3, 12: 2.9, 13: 0.5, 14: 0.6})
S, DURS, END, DUR = EP.S, EP.durs, EP.end, EP.dur
cine = Cine()
SLAM = S[10] + 0.5           # door slammed back
CLICK = S[11] + 2.1          # lock clicks
UNLOCK = S[5] + 1.6          # Jordan turns the deadbolt
LUNGE = S[8] + 1.7           # Ty appears

# ---------------------------------------------------------------- helpers
def dim(c, a):
    setc(c, '#050A18', a); c.set_operator(cairo.OPERATOR_ATOP); c.paint(); c.set_operator(cairo.OPERATOR_OVER)

def hall(t, extra=None, zoom=1.0, k=0.0, alarm=True, cy=980):
    def draw(c, wx, wy, ww, wh):
        sx, sy = shake_offset(t, k * 10)
        c.save()
        c.translate(wx + ww / 2, wy + wh / 2); c.scale(0.62 * zoom, 0.62 * zoom); c.translate(-W / 2 + sx, -cy + sy)
        school_hallway(c, t, alarm=(0.6 + 0.4 * math.sin(t * 7)) if alarm else 0.0)
        if extra:
            extra(c)
        c.restore()
    return draw

def hall_full(t, extra=None, zoom=1.0, k=0.0, cy=980):
    """hallway drawn at full-frame scale (for the open-door shots)"""
    def draw(c, wx, wy, ww, wh):
        sx, sy = shake_offset(t, k * 12)
        c.save(); camera(c, zoom, W / 2, cy, sx, sy)
        school_hallway(c, t, alarm=0.6 + 0.4 * math.sin(t * 7))
        if extra:
            extra(c)
        c.restore()
    return draw

# ---------------------------------------------------------------- scenes
def sc_two_texts(ctx, t):
    phone_chat(ctx, t, 'VP Hart', [(-1, 'DO NOT go to the gym.', False, False),
                                    (-1, "Dawson isn't Dawson anymore.", False, False)])
    k = math.exp(-t * 3)
    setc(ctx, '#FF1E1E', 0.2 * k); ctx.rectangle(0, 0, W, H); ctx.fill()

def sc_intercom_warm(ctx, t):
    ctx.save(); camera(ctx, 1.0 + 0.08 * ease(prog(t, S[0] + 2.4, S[1])), W / 2, 820)
    intercom_close(ctx, t, talk=0.0, warm=True)
    ctx.restore()
    vignette_dark(ctx)
    setc(ctx, '#FFB347', 0.10); ctx.rectangle(0, 0, W, H); ctx.fill()

def vignette_dark(ctx, a=0.75):
    g = cairo.RadialGradient(W / 2, H * 0.45, H * 0.2, W / 2, H * 0.45, H * 0.75)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, a)
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()

def sc_jordan_stands(ctx, t):
    lt = t - S[1]
    up = ease(prog(lt, 0.2, 1.0))
    def bg(b, t):
        camera(b, 1.03, W / 2, 900)
        dark_corner(b, t)
        for k, (x, y, s_, lk) in enumerate([(240, 1310, 0.86, 3), (400, 1270, 0.8, 0), (860, 1300, 0.85, 2)]):
            st = ease(prog(lt, 1.8 + k * 0.35, 2.4 + k * 0.35))
            pp = default_pose(); pp.update(look=(0.3, 0), blink=blink_at(t, k + 3))
            draw_character(b, x, y - 70 * st, s_, STUDENTS[lk], pp, facing=0)
    def fg(c, t):
        camera(c, 1.0 + 0.06 * ease(prog(lt, 0, 4.3)), W / 2, 1300)
        p = default_pose(); p.update(arm_f=lerp(0.6, 0.15, up), elbow_f=0.4, look=(1, -0.2), brow=-0.3, blink=blink_at(t, 4))
        draw_character(c, 560, lerp(2150, 1880, up), 1.4, 'jordan', p, facing=1)
        y = default_pose(); y.update(look=(1, -0.8), brow=0.7, blink=blink_at(t, 1))
        draw_character(c, 160, 2060, 1.5, 'you', y, facing=1)
        m = default_pose(); m.update(look=(-1, -0.8), brow=0.8, blink=blink_at(t, 2))
        draw_character(c, 950, 2080, 1.42, 'maya', m, facing=-1)
        dim(c, 0.35)
    cine.frame(ctx, t, bg, fg, blur=4, rim=('#9FB8D8', 0.5, 6, -4), dust=0.25)

def sc_jordan_talks(ctx, t):
    lt = t - S[2]
    def bg(b, t):
        camera(b, 1.08, 300, 900)
        classroom(b, t, dark=1.0)
    def fg(c, t):
        camera(c, 1.55 + 0.08 * ease(prog(lt, 0, 3.6)), 520, 980)
        p = default_pose(); p.update(arm_f=1.1, elbow_f=0.9, look=(-1, -0.2), brow=-0.6, mouth=talk_at(t, lt < DURS[2] - 0.2),
                                     blink=blink_at(t, 5), hold='phone')
        draw_character(c, 560, 1500, 1.3, 'jordan', p, facing=-1)
        dim(c, 0.25)
    cine.frame(ctx, t, bg, fg, blur=5, rim=('#FFB347', 0.45, -6, -3), dust=0.2)

def sc_reyes_blocks(ctx, t, talk=False):
    i = 4 if talk else 3
    lt = t - S[i]
    def bg(b, t):
        camera(b, 1.05, W / 2, 900)
        classroom_door(b, t, dark=1.0)
    def fg(c, t):
        if talk:
            camera(c, 1.45 + 0.08 * ease(prog(lt, 0, 3)), 560, 1000)
        else:
            camera(c, 1.04 + 0.05 * ease(prog(lt, 0, 3)), W / 2, 1150)
        step = ease(prog(lt, 0.1, 0.9)) if not talk else 1.0
        p = default_pose()
        # arm comes up forward from hanging (0 -> ~1.5, palm out = "stop")
        p.update(arm_f=lerp(0.1, 1.5, ease(prog(lt, 0.4, 1.0))) if not talk else 1.5, elbow_f=0.25, look=(-1, 0), brow=0.9,
                 mouth=talk_at(t, talk and lt < DURS[4] - 0.2), blink=blink_at(t, 6))
        draw_character(c, lerp(880, 700, step), 1480, 1.32, 'reyes', p, facing=-1)
        dim(c, 0.3)
    cine.frame(ctx, t, bg, fg, blur=3, rim=('#9FB4CC', 0.55, -6, -3), dust=0.2)

def sc_shove(ctx, t):
    lt = t - S[5]
    shove = ease(prog(lt, 0.3, 0.8))
    k = math.exp(-(t - UNLOCK) * 7) if t >= UNLOCK else 0
    sx, sy = shake_offset(t, 6 * math.exp(-max(0, lt - 0.5) * 5) + 8 * k)
    def bg(b, t):
        camera(b, 1.05, W / 2, 900, sx, sy)
        classroom_door(b, t, dark=1.0)
    def fg(c, t):
        camera(c, 1.06, W / 2, 1150, sx, sy)
        r = default_pose(); r.update(look=(1, 0), brow=1.0, tilt=-0.25 * shove, lean=0.0, arm_f=0.6 * shove, blink=0)
        draw_character(c, lerp(700, 380, shove), 1480, 1.32, 'reyes', r, facing=1)
        reach = ease(prog(lt, 0.9, 1.5))
        j = default_pose(); j.update(arm_f=lerp(0.3, 2.05, reach), elbow_f=0.25, look=(1, -0.3), brow=-0.4, blink=blink_at(t, 7))
        draw_character(c, lerp(560, 700, shove), 1520, 1.3, 'jordan', j, facing=1)
        dim(c, 0.3)
    cine.frame(ctx, t, bg, fg, blur=3, rim=('#9FB4CC', 0.5, 6, -3), dust=0.2)

def jordan_hall(t, wave=True, near=False, infected=False, talk=False, tilt=0.0):
    def draw(c):
        if near:
            s_, y, x = 2.3, 2150, 540
        else:
            pr = ease(prog(t, S[6], S[6] + 1.2))
            s_, y, x = lerp(0.9, 1.25, pr), lerp(1500, 1650, pr), 560
        p = default_pose()
        if wave:
            # arm raised and waving: forward/up (~2.6) +- small swing, numeric
            p.update(arm_f=2.6 + 0.25 * math.sin(t * 9), elbow_f=0.3)
        p.update(look=(0, 0.1), blink=0 if infected else blink_at(t, 2), tilt=tilt, mouth=talk_at(t, talk))
        draw_character(c, x, y, s_, 'jordan_inf' if infected else 'jordan', p, facing=0)
    return draw

def sc_hall_empty(ctx, t):
    lt = t - S[6]
    j = jordan_hall(t) if lt > 1.6 else None
    window_pov(ctx, hall(t, extra=j, zoom=1.0 + 0.08 * ease(prog(lt, 0, 3.8))), t)

def sc_come_out(ctx, t):
    lt = t - S[7]
    talk = lt < DURS[7]
    window_pov(ctx, hall(t, extra=jordan_hall(t, wave=False, near=True, talk=talk), zoom=1.12 + 0.05 * ease(prog(lt, 0, 2.4))), t)

def runners(t, t0):
    def draw(c):
        for k, lk in enumerate((0, 3, 4)):
            pr = prog(t, t0 + k * 0.15, t0 + 2.2 + k * 0.15)
            s_ = lerp(1.2, 0.35, ease_out(pr)); y = lerp(1700, 1070, ease_out(pr)); x = lerp(470 + k * 90, 520 + k * 25, pr)
            p = walk_pose(t * 11 + k, run=True)
            draw_character(c, x, y, s_, dict(STUDENTS[lk], pack='#555'), p, facing=0)
    return draw

def ty_lunge(t):
    def draw(c):
        pr = ease_out(prog(t, LUNGE, LUNGE + 0.45))
        p = walk_pose(t * 8, run=True)
        p.update(arm_f=lerp(0.4, 1.7, pr), elbow_f=0.2, arm_b=1.4, tilt=0.2 * math.sin(t * 11))
        draw_character(c, lerp(-200, 330, pr), 2050, 2.0, 'ty', p, facing=1)
    return draw

def sc_run_lunge(ctx, t):
    k = math.exp(-(t - LUNGE) * 5) if t >= LUNGE else 0
    def extra(c):
        runners(t, S[8] - 0.1)(c)
        if t >= LUNGE:
            ty_lunge(t)(c)
    vgrad(ctx, 0, 0, W, H, '#000', '#000')
    door_gap_pov(ctx, hall_full(t, extra=extra, zoom=1.05, k=k), t, gap=0.55)
    if k > 0:
        setc(ctx, '#FFFFFF', 0.3 * k); ctx.rectangle(0, 0, W, H); ctx.fill()

def sc_hand(ctx, t):
    lt = t - S[9]
    k = math.exp(-lt * 6)
    sx, sy = shake_offset(t, 4 + 10 * k)
    ctx.save(); camera(ctx, 1.05 + 0.10 * ease(prog(lt, 0, 2.8)), 520, 960, sx, sy)
    door_edge_close(ctx, t, gap=0.3, hand=ease_out(prog(lt, 0.0, 0.25)))
    ctx.restore()
    vignette_dark(ctx, 0.8)

def sc_slam(ctx, t):
    lt = t - S[10]
    k = math.exp(-(t - SLAM) * 5) if t >= SLAM else 0
    sx, sy = shake_offset(t, 4 + 14 * k)
    push = ease(prog(lt, 0.0, 0.5))
    def bg(b, t):
        camera(b, 1.05, W / 2, 900, sx, sy)
        classroom_door(b, t, dark=1.0)
    def fg(c, t):
        camera(c, 1.02, W / 2, 1200, sx, sy)
        strain = 0.04 * math.sin(t * 13)
        for (x, y, s_, look, seed) in ((830, 1520, 1.32, 'reyes', 6), (560, 1620, 1.36, 'maya', 2), (300, 1700, 1.42, 'you', 1)):
            p = default_pose()
            # arms forward toward the door (+pi/2-ish), body leaning in
            p.update(arm_f=lerp(0.2, 1.55, push) + strain, elbow_f=0.2, arm_b=lerp(0.1, 1.4, push) - strain, elbow_b=0.25,
                     lean=0.18 * push, look=(1, 0), brow=1.0, blink=blink_at(t, seed), mouth=0.3)
            draw_character(c, x + 40 * push, y, s_, look, p, facing=1)
        dim(c, 0.3)
    cine.frame(ctx, t, bg, fg, blur=3, rim=('#FF6B6B', 0.35 + 0.3 * k, 6, -3), dust=0.25)

def sc_slip(ctx, t):
    lt = t - S[11]
    gap = 0.3 * (1 - ease(prog(lt, 0.6, 1.9)))
    hand = 1 - ease(prog(lt, 0.2, 1.0))
    k = math.exp(-(t - CLICK) * 8) if t >= CLICK else 0
    sx, sy = shake_offset(t, 3 + 6 * k)
    ctx.save(); camera(ctx, 1.15 - 0.05 * ease(prog(lt, 0, 3.5)), 520, 960, sx, sy)
    door_edge_close(ctx, t, gap=gap, hand=hand)
    ctx.restore()
    vignette_dark(ctx, 0.8)
    if k > 0:
        setc(ctx, '#000000', 0.5 * k); ctx.rectangle(0, 0, W, H); ctx.fill()

def sc_group_chat(ctx, t):
    t0 = S[12] + 1.4
    phone_chat(ctx, t, 'chem 3rd period', [(t0, 'made it to the gym', False, False),
                                           (t0 + 1.4, 'wait', False, True),
                                           (t0 + 3.0, 'why is everyone just standing in the dark', False, True)],
               sender='jordan', shake=1.0 if S[12] + 0.3 < t < S[12] + 1.1 else 0.0)

def sc_door_shadow(ctx, t):
    lt = t - S[13]
    def bg(b, t):
        camera(b, 1.15 + 0.12 * ease(prog(lt, 0, 4.5)), 615, 700)
        classroom_door(b, t, dark=1.0)
        # a head silhouette rises into the little window
        a = ease(prog(lt, 1.2, 2.4))
        b.save(); b.rectangle(570, 430, 90, 310); b.clip()
        setc(b, '#0A0D14', 0.9 * a); circle(b, 615, 760 - 120 * a, 46); b.fill()
        b.rectangle(560, 800 - 120 * a, 110, 200); b.fill()
        b.restore()
    def fg(c, t):
        camera(c, 1.0, W / 2, 1300)
        y = default_pose(); y.update(look=(1, -0.6), brow=1.0, blink=0)
        draw_character(c, 150, 2150, 1.6, 'you', y, facing=1)
        m = default_pose(); m.update(look=(1, -0.6), brow=1.0, blink=0)
        draw_character(c, 980, 2200, 1.55, 'maya', m, facing=-1)
        dim(c, 0.5)
    cine.frame(ctx, t, bg, fg, blur=2, rim=('#9FB4CC', 0.4, 6, -3), dust=0.15)

def sc_repeat(ctx, t):
    lt = t - S[14]
    tilt = 0.3 * ease(prog(lt, 0.3, 1.6))
    window_pov(ctx, hall(t, extra=jordan_hall(t, wave=False, near=True, infected=True, talk=lt < DURS[14], tilt=tilt),
                         zoom=1.12 + 0.12 * ease(prog(lt, 0, 3))), t)
    pulse = 0.5 + 0.5 * math.sin(t * 2 * math.pi * 1.3)
    g = cairo.RadialGradient(W / 2, H / 2, H * 0.25, W / 2, H / 2, H * 0.7)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0.3, 0, 0, 0.35 + 0.25 * pulse)
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()

def sc_eyes(ctx, t):
    lt = t - S[15]
    window_pov(ctx, hall(t, extra=jordan_hall(t, wave=False, near=True, infected=True, tilt=0.3),
                         zoom=1.5 + 0.5 * ease(prog(lt, 0, 4.2)), cy=1150), t)
    pulse = 0.5 + 0.5 * math.sin(t * 2 * math.pi * 1.6)
    g = cairo.RadialGradient(W / 2, H / 2, H * 0.25, W / 2, H / 2, H * 0.7)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0.3, 0, 0, 0.45 + 0.25 * pulse)
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()

def sc_end(ctx, t):
    end_card(ctx, EP, t, 'PART 3?', 'LOCKDOWN')

TIMELINE = [
    (0, S[0] + 2.4, sc_two_texts, 1800),
    (S[0] + 2.4, S[1], sc_intercom_warm, 1650),
    (S[1], S[2], sc_jordan_stands, 1440),
    (S[2], S[3], sc_jordan_talks, 1650),
    (S[3], S[4], lambda c, t: sc_reyes_blocks(c, t), 1700),
    (S[4], S[5], lambda c, t: sc_reyes_blocks(c, t, talk=True), 1700),
    (S[5], S[6], sc_shove, 1700),
    (S[6], S[7], sc_hall_empty, 1700),
    (S[7], S[8], sc_come_out, 1700),
    (S[8], S[9], sc_run_lunge, 1650),
    (S[9], S[10], sc_hand, 1650),
    (S[10], S[11], sc_slam, 1700),
    (S[11], S[12], sc_slip, 1650),
    (S[12], S[13], sc_group_chat, 1800),
    (S[13], S[14], sc_door_shadow, 1440),
    (S[14], S[15], sc_repeat, 1700),
    (S[15], END, sc_eyes, 1700),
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

def voice_track_p2():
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
    # message ding on the first shot
    def ding(tm, g=0.14):
        t = tr.t(0.35); tr.add(tm, np.sin(2 * np.pi * 1320 * t) * np.exp(-t * 14) + np.sin(2 * np.pi * 1760 * t) * np.exp(-t * 18) * 0.5, g)
    ding(0.05)
    # intercom hum
    t = tr.t(S[1] - S[0] - 2.4); tr.add(S[0] + 2.4, np.sin(2 * np.pi * 60 * t) * 0.3 * np.minimum(1, t / 0.2), 0.12)
    # chairs scraping as people stand
    for k in range(4):
        n = tr.lowpass(tr.rng.standard_normal(int(0.4 * SR)), 5) * np.exp(-tr.t(0.4) * 4)
        tr.add(S[1] + 0.3 + k * 0.5, n, 0.25)
    # footsteps to the door, shove
    tr.steps(S[3] + 0.1, 0.8, 0.3, 0.25)
    tr.knock(S[5] + 0.5, 0.9)
    tr.knock(UNLOCK, 0.5)                 # deadbolt
    # creak of the door opening
    t = tr.t(1.2); f = 300 + 120 * np.sin(t * 7) ; ph = 2 * np.pi * np.cumsum(f) / SR
    tr.add(S[6] + 0.2, np.sign(np.sin(ph)) * 0.2 * np.exp(-t * 2) * np.minimum(1, t / 0.1), 0.12)
    # running footsteps away
    tr.steps(S[8] - 0.1, 2.0, 0.11, 0.3)
    # lunge: stinger + bang
    tr.stinger(LUNGE, 0.7); tr.knock(LUNGE + 0.3, 1.5)
    tr.knock(S[9] + 0.1, 1.0)
    # slam + struggle thuds
    tr.knock(SLAM, 1.8); tr.knock(SLAM + 0.8, 1.0); tr.knock(SLAM + 1.7, 0.8)
    tr.heartbeat(S[10], S[12] - S[10], bpm=110, gain=0.5)
    # lock click
    tr.knock(CLICK, 0.6)
    t = tr.t(0.05); tr.add(CLICK, np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 80), 0.3)
    # phone buzz + dings
    tr.buzz(S[12] + 0.3, 0.8, 0.12)
    t0 = S[12] + 1.4
    for tm in (t0, t0 + 1.4, t0 + 3.0):
        ding(tm)
    # silence, then heartbeat for the voice
    tr.heartbeat(S[13], END - S[13], bpm=72, gain=0.6)
    tr.stinger(S[15] + 0.2, 0.8)
    tr.stinger(END, 0.9)
    return tr.buf

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'video'
    OUT.mkdir(exist_ok=True)
    if mode == 'stills':
        ts = [float(x) for x in sys.argv[2:]] or [1.5, 4, 7, 11, 14, 17, 20.5, 23, 25, 27, 30, 32.5, 35, 38, 41, 44, 48, 51, 54, 57, 60, 63]
        render_stills(EP, TIMELINE, ts, OUT / 'stills', end_fn=sc_end)
        print('stills ->', OUT / 'stills', 'dur', round(EP.dur, 2), [round(s, 2) for s in S])
    else:
        render_video(EP, TIMELINE, OUT / 'video_silent.mp4', end_fn=sc_end)
        voice = voice_track_p2()
        mix_audio(voice, build_sfx(), OUT / 'mix.wav')
        mux(OUT / 'video_silent.mp4', OUT / 'mix.wav', OUT / 'final.mp4')
        print('final ->', OUT / 'final.mp4', round(EP.dur, 2), 's')
