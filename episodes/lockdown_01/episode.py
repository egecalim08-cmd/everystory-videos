"""Lockdown — Part 1 (cinematic 2.5D). Reference episode: copy this file to start a new one.

Usage (from the repo root, after tools/setup.sh):
  python3 episodes/lockdown_01/episode.py stills      # QA frames -> out/stills
  python3 episodes/lockdown_01/episode.py video       # full render + audio mix -> out/final.mp4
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
TEXT = ["8:42 AM. Third period chemistry. The intercom clicks on.",
        '"Lockdown. Lockdown. This is not a drill."',
        "Mr. Reyes locks the door... and kills the lights.",
        "Twenty-eight of you squeeze into the corner, out of sight of the door window.",
        "Then every phone in the room lights up at once.",
        "Something slams into the doors at the end of the hall.",
        "Through the little window, you see Ty, from your gym class.",
        "He's walking... wrong.",
        "He stops at your door. He doesn't knock.",
        "He just... listens.",
        "Your phone buzzes. It's Maya, two seats away.",
        '"his eyes are white."',
        "Then the intercom crackles again.",
        '"All students, please report to the gym. You are safe now."',
        "Mr. Reyes reads a text from the vice principal. His face goes pale.",
        '"Do NOT go to the gym. Dawson isn\'t Dawson anymore."']
RADIO_LINES = (1, 13)          # intercom lines get the speaker filter
EP = Episode(TEXT, DURS, gaps={4: 2.2, 5: 0.2, 9: 0.4, 11: 0.35, 13: 0.3, 14: 0.3})
S = EP.S
BANG1, BANG2 = S[5] - 0.35, S[5] + 0.9
OFF = S[2] + 2.05      # lights off

# ---------------------------------------------------------------- scenes
cine = Cine()
S, DURS, END, DUR = EP.S, EP.durs, EP.end, EP.dur
ALARM = lambda t: (0.5 + 0.5 * math.sin(t * 2 * math.pi * 1.2)) if S[1] <= t < S[3] else 0.0

def sc_classroom(ctx, t):
    lt = t
    def bg(b, t):
        camera(b, 1.02 + 0.05 * ease(prog(lt, 0, S[1])), W / 2, 900)
        classroom(b, t)
        # teacher at board + students at benches (blurred background)
        p = default_pose(); p.update(arm_f=2.2, elbow_f=0.3, look=(-1, -0.2), blink=blink_at(t, 5))
        if t > S[0] + 4.3:
            p.update(arm_f=0.2, look=(1, -0.8))
        draw_character(b, 520, 1060, 1.05, 'reyes', p, facing=-1)
        for k, (x, lk) in enumerate([(160, 0), (330, 1), (760, 2), (900, 3)]):
            pp = default_pose(); pp.update(look=(0, -1) if t > S[0] + 4.3 else (-1, 0), blink=blink_at(t, k))
            draw_character(b, x, 1120, 0.62, STUDENTS[lk], pp, facing=0)
    def fg(c, t):
        camera(c, 1.0 + 0.10 * ease(prog(lt, 0, S[1])), W / 2, 1300)
        look_up = t > S[0] + 4.3
        p = default_pose(); p.update(look=(-0.4, -1) if look_up else (-1, 0.2), blink=blink_at(t, 1), brow=0.4 if look_up else 0)
        draw_character(c, 760, 1900, 1.5, 'you', p, facing=-1)
        m = default_pose(); m.update(look=(-0.3, -1) if look_up else (1, 0), blink=blink_at(t, 2))
        draw_character(c, 300, 1960, 1.38, 'maya', m, facing=1)
    cine.frame(ctx, t, bg, fg, blur=3, rim=('#FFF1D6', 0.55, -6, -4),
               shafts=[(780, 260, 0.18, '#FFF6E0'), (980, 260, 0.16, '#FFF6E0')])

def sc_intercom(ctx, t, warm=False):
    i = 13 if warm else 1
    talk = 1.0 if S[i] <= t < S[i] + DURS[i] else 0.0
    k = 0.0
    sx, sy = shake_offset(t, 3 if not warm else 1)
    ctx.save(); camera(ctx, 1.0 + 0.06 * ease(prog(t, S[i] - 0.5, S[i] + DURS[i])), W / 2, 820, sx, sy)
    intercom_close(ctx, t, talk=talk, red=ALARM(t), warm=warm)
    ctx.restore()
    g = cairo.RadialGradient(W / 2, H * 0.45, H * 0.2, W / 2, H * 0.45, H * 0.75)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.75)
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()
    if warm:
        setc(ctx, '#FFB347', 0.10); ctx.rectangle(0, 0, W, H); ctx.fill()

def sc_door_lock(ctx, t):
    lt = t - S[2]
    dark = 0.0 if t < OFF else ease(prog(t, OFF, OFF + 0.12))
    def bg(b, t):
        camera(b, 1.05, W / 2, 900)
        classroom_door(b, t, dark=dark, red=ALARM(t))
    def fg(c, t):
        camera(c, 1.04 + 0.04 * ease(prog(lt, 0, 4)), W / 2, 1100)
        reach = ease(prog(lt, 0.3, 0.9))
        down = ease(prog(t, OFF - 0.25, OFF + 0.1))
        p = default_pose()
        # arm rises from hanging (0) forward/up to the deadbolt (~2.0); then swings to the light switch
        p.update(arm_f=lerp(0.1, 2.05, reach) - 0.5 * down, elbow_f=lerp(0.2, 0.25, reach), look=(1, -0.3),
                 brow=0.8, blink=blink_at(t, 6))
        draw_character(c, 640, 1460, 1.32, 'reyes', p, facing=1)
        if dark > 0:
            setc(c, '#050A18', 0.6 * dark); c.set_operator(cairo.OPERATOR_ATOP); c.paint(); c.set_operator(cairo.OPERATOR_OVER)
    cine.frame(ctx, t, bg, fg, blur=3, rim=('#FF3B3B', 0.5 * ALARM(t), 6, -3), dust=0.3 * (1 - dark))

def sc_corner(ctx, t, phones=0.0, standing=0.0):
    lt = t
    def bg(b, t):
        camera(b, 1.03, W / 2, 900)
        dark_corner(b, t)
        for k, (x, y, s_, lk) in enumerate([(380, 1260, 0.8, 0), (560, 1240, 0.78, 1), (720, 1270, 0.82, 4), (860, 1300, 0.85, 2), (240, 1310, 0.86, 3)]):
            pp = default_pose(); pp.update(look=(0.6, 0) if k % 2 else (-0.6, 0), blink=blink_at(t, k + 3))
            yy = y - (60 * ease(prog(t, standing - 0.0, standing + 0.6)) if standing and k in (1, 3) else 0)
            draw_character(b, x, yy, s_, STUDENTS[lk], pp, facing=0)
            if phones and t >= phones + k * 0.18:
                glow(b, x, yy - 300 * s_, 160 * s_, '#9DC2FF', 0.5)
    def fg(c, t):
        camera(c, 1.0 + 0.05 * ease(prog(lt, S[3], S[4] + 2)), W / 2, 1400)
        p = default_pose(); p.update(look=(1, -0.1), brow=0.8, blink=blink_at(t, 1))
        draw_character(c, 320, 1960, 1.45, 'you', p, facing=1)
        m = default_pose(); m.update(look=(-1, 0), brow=0.7, blink=blink_at(t, 2))
        draw_character(c, 800, 1990, 1.35, 'maya', m, facing=-1)
        if phones and t >= phones:
            glow(c, 760, 1350, 300, '#9DC2FF', 0.35)
    cine.frame(ctx, t, bg, fg, blur=4, rim=('#9FB8D8', 0.45, 6, -4), dust=0.25)

def hallway_inner(t, ty=None, zoom=1.0, k=0.0):
    def draw(c, wx, wy, ww, wh):
        sx, sy = shake_offset(t, k * 10)
        c.save()
        c.translate(wx + ww / 2, wy + wh / 2); c.scale(0.62 * zoom, 0.62 * zoom); c.translate(-W / 2 + sx, -980 + sy)
        school_hallway(c, t, alarm=0.6 + 0.4 * math.sin(t * 7))
        if ty:
            ty(c)
        c.restore()
        if k > 0:
            setc(c, '#FFFFFF', 0.45 * k); c.rectangle(wx, wy, ww, wh); c.fill()
    return draw

def sc_window_bang(ctx, t):
    k = max(math.exp(-(t - BANG1) * 6) if t >= BANG1 else 0, math.exp(-(t - BANG2) * 6) * 0.7 if t >= BANG2 else 0)
    sx, sy = shake_offset(t, k * 16)
    ctx.save(); ctx.translate(sx, sy)
    window_pov(ctx, hallway_inner(t, zoom=1.0 + 0.1 * ease(prog(t, S[5], S[6])), k=k), t)
    ctx.restore()

def ty_walker(t, t_start, t_end, near=False):
    def draw(c):
        pr = ease(prog(t, t_start, t_end))
        if near:
            s_ = lerp(1.3, 1.9, pr); y = lerp(1700, 2050, pr); x = 540
        else:
            s_ = lerp(0.35, 1.25, pr); y = lerp(1060, 1650, pr); x = lerp(560, 540, pr)
        ph = t * 5
        p = walk_pose(ph)
        p['leg_b'] *= 0.4                                  # dragging leg
        p['tilt'] = 0.25 * math.sin(t * 9) * (1 if int(t * 3) % 3 else 2.2)   # twitch
        p['arm_f'] = 0.15; p['arm_b'] = 0.35; p['elbow_f'] = 0.9
        draw_character(c, x, y, s_, 'ty', p, facing=0)
    return draw

def sc_window_ty(ctx, t):
    window_pov(ctx, hallway_inner(t, ty=ty_walker(t, S[6], S[8] + 0.2), zoom=1.0 + 0.15 * ease(prog(t, S[7], S[8]))), t)

def sc_window_listen(ctx, t):
    tilt = ease(prog(t, S[9], S[9] + 1.6))
    def ty_close(c):
        p = default_pose(); p.update(tilt=0.35 * tilt, arm_f=0.05, arm_b=0.05)
        draw_character(c, 540, 2150, 2.3, 'ty', p, facing=0)
    window_pov(ctx, hallway_inner(t, ty=ty_close, zoom=1.15 + 0.08 * ease(prog(t, S[8], S[10]))), t)
    # inside: your head silhouette at bottom-left, staring
    ctx.save()
    look = dict(LOOKS['you']); p = default_pose(); p.update(look=(1, -0.6), brow=1.0, blink=0)
    draw_character(ctx, 170, 2300, 1.6, look, p, facing=1)
    setc(ctx, '#050A18', 0.45); ctx.rectangle(0, 1500, 500, 420); ctx.fill()
    ctx.restore()
    # heartbeat pulse vignette
    pulse = 0.5 + 0.5 * math.sin(t * 2 * math.pi * 1.25)
    g = cairo.RadialGradient(W / 2, H / 2, H * 0.25, W / 2, H / 2, H * 0.7)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0.3, 0, 0, 0.35 + 0.25 * pulse)
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()

def sc_chat_maya(ctx, t):
    shake = 1.0 if S[10] < t < S[10] + 0.8 else 0.0
    phone_chat(ctx, t, 'Maya', [(S[10] + 1.6, 'where are u', False, False), (S[11], 'his eyes are white', False, True)], shake=shake)

def sc_reyes_pale(ctx, t):
    lt = t - S[14]
    pale = ease(prog(lt, 2.4, 3.6))
    def bg(b, t):
        camera(b, 1.05, W / 2, 900)
        classroom_door(b, t, dark=1.0)
    def fg(c, t):
        camera(c, 1.25 + 0.12 * ease(prog(lt, 0, 5)), 560, 1000)
        look = dict(LOOKS['reyes']); r0 = hexc(look['skin']); r1 = hexc('#D9CFC6')
        look['skin'] = tuple(lerp(r0[i], r1[i], pale) for i in range(4))
        p = default_pose(); p.update(arm_f=1.3, elbow_f=1.4, hold='phone', look=(1, 0.5), brow=0.3 + 0.8 * pale,
                                     sweat=pale > 0.5, blink=blink_at(t, 8), mouth=0.25 * pale)
        draw_character(c, 520, 1500, 1.4, look, p, facing=1)
    cine.frame(ctx, t, bg, fg, blur=4, rim=('#8DB8FF', 0.55, 6, -2), dust=0.2)

def sc_vp_text(ctx, t):
    phone_chat(ctx, t, 'VP Hart', [(S[15] - 0.4, 'DO NOT go to the gym.', False, True),
                                    (S[15] + 1.9, "Dawson isn't Dawson anymore.", False, False)])
    if t > S[15] + 1.9:
        k = math.exp(-(t - S[15] - 1.9) * 5)
        setc(ctx, '#FF1E1E', 0.25 * k); ctx.rectangle(0, 0, W, H); ctx.fill()

def sc_end(ctx, t):
    end_card(ctx, EP, t, 'PART 2?', 'LOCKDOWN')

TIMELINE = [
    (0, S[1], sc_classroom, 1440),
    (S[1], S[2], lambda c, t: sc_intercom(c, t), 1650),
    (S[2], S[3], sc_door_lock, 1700),
    (S[3], S[4], lambda c, t: sc_corner(c, t), 1500),
    (S[4], S[4] + 1.4, lambda c, t: sc_corner(c, t, phones=S[4] + 0.6), 1500),
    (S[4] + 1.4, S[5] - 0.5, lambda c, t: phone_alert(c, t - (S[4] + 1.4)), 1800),
    (S[5] - 0.5, S[6], sc_window_bang, 1700),
    (S[6], S[8], sc_window_ty, 1700),
    (S[8], S[10], sc_window_listen, 1700),
    (S[10], S[12], sc_chat_maya, 1800),
    (S[12], S[13], lambda c, t: sc_intercom(c, t, warm=True), 1650),
    (S[13], S[14], lambda c, t: sc_corner(c, t, standing=S[13] + 2.2), 1500),
    (S[14], S[15] - 0.5, sc_reyes_pale, 1720),
    (S[15] - 0.5, END, sc_vp_text, 1800),
    (END, DUR + 1, sc_end, None),
]


# ---------------------------------------------------------------- sound design
def build_sfx():
    DUR, END = EP.dur, EP.end
    tr = Track(DUR)
    tr.drone(0, END, 0.07)
    # classroom room tone first scene
    tr.add(0, tr.lowpass(tr.rng.standard_normal(int(S[1] * SR)), 60) * 0.6, 0.15)
    # intercom click + chime
    tr.knock(S[0] + 4.2, 0.25)
    for k, f in enumerate((660, 520)):
        t = tr.t(0.5); tr.add(S[0] + 4.35 + k * 0.32, np.sin(2 * np.pi * f * t) * np.exp(-t * 6), 0.18)
    # lockdown alarm siren S1..S3
    dur = S[3] - S[1]
    t = tr.t(dur); f = np.where((t % 0.8) < 0.4, 760, 600); ph = 2 * np.pi * np.cumsum(f) / SR
    siren = (np.sign(np.sin(ph)) * 0.3 + np.sin(ph) * 0.4) * np.minimum(1, t / 0.3) * np.minimum(1, (dur - t) / 0.5)
    tr.add(S[1], tr.lowpass(siren, 4), 0.10)
    # deadbolt + light switch
    tr.knock(S[2] + 0.85, 0.4); tr.power_down(OFF, 0.25)
    # phones buzzing chorus
    for k in range(6): tr.buzz(S[4] + 0.6 + k * 0.18, 1.2, 0.08)
    tr.alert(S[4] + 1.4, 0.10)
    # bangs
    tr.knock(BANG1, 1.6); tr.stinger(BANG1, 0.35); tr.knock(BANG2, 1.2)
    # dragging footsteps
    k = S[6]
    while k < S[8]:
        tr.steps(k, 0.1, 1, 0.3); tr.steps(k + 0.45, 0.25, 0.06, 0.08); k += 1.1
    # heartbeat while he listens
    tr.heartbeat(S[8], S[10] - S[8], bpm=78, gain=0.6)
    # message dings
    for tm in (S[10] + 1.6, S[11], S[15] - 0.4, S[15] + 1.9):
        t = tr.t(0.35); tr.add(tm, np.sin(2 * np.pi * 1320 * t) * np.exp(-t * 14) + np.sin(2 * np.pi * 1760 * t) * np.exp(-t * 18) * 0.5, 0.14)
    # intercom crackle
    n = tr.rng.standard_normal(int(0.8 * SR)) * (tr.rng.uniform(0, 1, int(0.8 * SR)) > 0.97)
    tr.add(S[12] + 0.3, n, 0.3)
    # final stinger + end hit
    tr.stinger(S[15] + 1.9, 0.8)
    tr.stinger(END, 0.9)


    return tr.buf

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'video'
    OUT.mkdir(exist_ok=True)
    if mode == 'stills':
        ts = [float(x) for x in sys.argv[2:]] or [2, 8, 12, 16, 21, 24, 27, 31, 35, 38, 43, 47, 50, 53, 57, 63, 67]
        render_stills(EP, TIMELINE, ts, OUT / 'stills', end_fn=sc_end)
        print('stills ->', OUT / 'stills')
    else:
        render_video(EP, TIMELINE, OUT / 'video_silent.mp4', end_fn=sc_end)
        voice = voice_track(EP, HERE / 'vo', RADIO_LINES)
        mix_audio(voice, build_sfx(), OUT / 'mix.wav')
        mux(OUT / 'video_silent.mp4', OUT / 'mix.wav', OUT / 'final.mp4')
        print('final ->', OUT / 'final.mp4', round(EP.dur, 2), 's')
