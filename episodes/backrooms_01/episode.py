"""Backrooms — Part 1: "There Was No Wall Behind The Couch" (cinematic 2.5D).

Usage (from the repo root, after tools/setup.sh):
  python3 episodes/backrooms_01/episode.py stills      # QA frames -> out/stills
  python3 episodes/backrooms_01/episode.py video       # full render + audio mix -> out/final.mp4

Narrator: Leo (12), first person, voice Callum. Lines 4 and 8 are Max (7): the Callum take pitch-shifted
(ffmpeg rubberband pitch=1.5, formant shifted). Line 13 is "Mom": rubberband pitch=1.33. Lines 4 and 13 come
through the toy walkie-talkie (radio filter in the mix).
"""
import json, math, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'engine'))
import numpy as np
import cairo
from engine import *
from back_sets import *
from lock_sets import flashback
from cine import Episode, Cine, end_card, render_stills, render_video, load_audio, radio_filter, mix_audio, mux
from sfx import Track, SR

OUT = HERE / 'out'
DURS = json.load(open(HERE / 'vo' / 'durs.json'))
TEXT = ["We were playing hide and seek. I pulled the couch away to find my brother...",
        "...and there was no wall behind it.",
        "Max is seven. He always hides behind the couch. So I counted to twenty.",
        "At twelve, he stopped giggling. Then my walkie-talkie clicked on.",
        '"Leo... it\'s all yellow in here. And it smells like wet carpet."',
        "So I crawled in after him. Behind me, the hole closed without a sound.",
        "Yellow rooms. Buzzing lights. Wet carpet squishing under my shoes.",
        "And there was Max, hugging Rex, his plastic dinosaur.",
        '"Can we go home now?"',
        "I turned around. Where we came in, there was only a wall.",
        "We walked until we found a crayon drawing. Two stick figures, holding hands.",
        "It said LEO + MAX. Neither of us drew it.",
        "Then the lights flickered. And far away... footsteps.",
        '"Boys? Come to the light, sweetie."',
        "Max ran toward her voice.",
        "Max... Mom's at work."]
RADIO_LINES = (4, 13)
EP = Episode(TEXT, DURS, gaps={0: 0.1, 1: 0.35, 2: 0.2, 3: 0.35, 4: 0.3, 5: 0.3, 6: 0.15, 7: 0.15, 8: 0.25,
                               9: 0.3, 10: 0.2, 11: 0.5, 12: 0.5, 13: 0.3, 14: 0.15})
S, DURS, END, DUR = EP.S, EP.durs, EP.end, EP.dur
cine = Cine()
YRIM = ('#FFE27A', 0.45, 5, -5)

# ---------------------------------------------------------------- helpers
def vignette_dark(ctx, a=0.7):
    g = cairo.RadialGradient(W / 2, H * 0.45, H * 0.2, W / 2, H * 0.45, H * 0.75)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, a)
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()

def flash(ctx, lt, a=0.25, d=0.12, col='#FFFFFF'):
    if lt < d:
        setc(ctx, col, a * (1 - lt / d)); ctx.rectangle(0, 0, W, H); ctx.fill()

def red_pulse(ctx, t, base=0.25, rate=1.2):
    pulse = 0.5 + 0.5 * math.sin(t * 2 * math.pi * rate)
    g = cairo.RadialGradient(W / 2, H / 2, H * 0.25, W / 2, H / 2, H * 0.7)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0.3, 0, 0, base + 0.2 * pulse)
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()

def max_pose(t, hug=1.0, talk=False, seed=3):
    """Max front-on, both arms wrapped around Rex at his chest."""
    p = default_pose()
    p.update(arm_f=lerp(0.08, -0.35, hug), elbow_f=lerp(0.15, -1.55, hug),
             arm_b=lerp(0.05, -0.35, hug), elbow_b=lerp(0.12, -1.55, hug),
             blink=blink_at(t, seed), brow=0.7, mouth=talk_at(t, talk))
    return p

def draw_max_hugging(c, x, fy, s, t, hug=1.0, talk=False, look=(0.0, -0.1), facing=0):
    if facing != 0:                     # side view: both arms forward, Rex held against the chest
        p = default_pose(); p.update(arm_f=0.75, elbow_f=1.1, arm_b=0.7, elbow_b=1.2, look=look, brow=0.7,
                                     blink=blink_at(t, 3), mouth=talk_at(t, talk))
        pts = draw_character(c, x, fy, s, 'max', p, facing=facing)
        hx, hy = pts['hand_f']
        draw_rex(c, hx - facing * 10 * s, hy - 20 * s, 0.85 * s, rot=-0.1 * facing, flip=facing)
        setc(c, LOOKS['max']['skin']); circle(c, hx, hy, 17 * s); c.fill()
        return pts
    p = max_pose(t, hug, talk); p['look'] = look
    pts = draw_character(c, x, fy, s, 'max', p, facing=facing)
    hx, hy = pts['head']
    draw_rex(c, hx + 6 * s, hy + 160 * s, 0.95 * s, rot=-0.1)
    # little hands over the toy
    setc(c, LOOKS['max']['skin'])
    circle(c, hx - 44 * s, hy + 168 * s, 17 * s); c.fill(); circle(c, hx + 50 * s, hy + 176 * s, 17 * s); c.fill()
    return pts

# ---------------------------------------------------------------- scenes
def sc_hook(ctx, t):
    """the couch pulled away, yellow light pouring out of a hole where the wall should be; Leo frozen"""
    lt = t - S[0]
    def bg(b, t):
        camera(b, 1.25 + 0.12 * ease(prog(lt, 0, DURS[0])), 500, 1180)
        living_room(b, t, hole=1.0, glow_amt=1.0, couch=False)
    def fg(c, t):
        camera(c, 1.25 + 0.12 * ease(prog(lt, 0, DURS[0])), 500, 1180)
        draw_couch(c, 440, rot=0.06)
        p = default_pose(); p.update(look=(1, 0.15), brow=1.0, blink=0.0, arm_f=0.55, elbow_f=0.25, arm_b=0.45, elbow_b=0.3,
                                     lean=-0.04)
        draw_character(c, 215, 1600, 1.12, 'leo_b', p, facing=1)
    cine.frame(ctx, t, bg, fg, blur=2, rim=YRIM, dust=0.5, vig=0.6,
               shafts=[(470, 260, 0.10, '#FFE9A0')])
    flash(ctx, lt, 0.5, 0.25, '#FFF2B0')

def sc_hole(ctx, t):
    """push into the hole: torn wallpaper, endless yellow rooms behind the drywall"""
    lt = t - S[1]
    ctx.save(); camera(ctx, 2.3 + 1.0 * ease(prog(lt, 0, DURS[1] + 0.35)), 470, 1070)
    living_room(ctx, t, hole=1.0, glow_amt=0.25, couch=False)
    ctx.restore()
    vignette_dark(ctx, 0.6)

def sc_count(ctx, t):
    """flashback: Leo counting with his face to the wall, Max tiptoes behind the couch and ducks down"""
    lt = t - S[2]
    def bg(b, t):
        camera(b, 1.05, 540, 1050)
        living_room(b, t, couch=False)
    def fg(c, t):
        camera(c, 1.05, 540, 1050)
        # Max: tiptoes in from the right, then crouches behind the couch
        walk = prog(lt, 0.4, 3.4)
        duck = ease(prog(lt, 3.6, 4.3))
        mx = lerp(1000, 640, ease(walk))
        q = walk_pose(t * 6.0) if 0 < walk < 1 else default_pose()
        q.update(look=(-1, 0.0), blink=blink_at(t, 4), mouth=0.35 if (t * 3) % 1 < 0.5 else 0.15, lean=0.08)
        q['look'] = (-1, 0.0)
        c.save(); c.rectangle(0, 0, W, 1300); c.clip()
        draw_character(c, mx, 1280 + 330 * duck, 0.78, 'max', q, facing=-1)
        c.restore()
        draw_couch(c, 0)
        # Leo at the left, facing the window wall, hand over his eyes
        p = default_pose(); p.update(arm_f=1.9, elbow_f=1.75, arm_b=1.7, elbow_b=1.8, tilt=0.12, look=(-1, 0.2), blink=1.0)
        draw_character(c, 240, 1700, 1.15, 'leo_b', p, facing=-1)
    cine.frame(ctx, t, bg, fg, blur=2, rim=('#FFE7B8', 0.35, -5, -5), dust=0.5, vig=0.55)
    flashback(ctx, t, 0.85, '10 MINUTES EARLIER')

def sc_quiet(ctx, t):
    """the room goes silent; Leo turns toward the couch. A faint yellow glow behind it. His walkie lights up."""
    lt = t - S[3]
    def bg(b, t):
        camera(b, 1.15 + 0.1 * ease(prog(lt, 0, DURS[3])), 560, 1150)
        living_room(b, t, hole=0.0, glow_amt=0.25 + 0.15 * math.sin(t * 3), couch=False)
    def fg(c, t):
        camera(c, 1.15 + 0.1 * ease(prog(lt, 0, DURS[3])), 560, 1150)
        draw_couch(c, 0)
        turn = ease(prog(lt, 0.4, 0.9))
        p = default_pose(); p.update(look=(1, 0.1), brow=0.3 + 0.7 * turn, blink=blink_at(t, 1), arm_f=0.7, elbow_f=0.9)
        pts = draw_character(c, 260, 1700, 1.15, 'leo_b', p, facing=1 if turn > 0.5 else -1)
        if 'hand_f' in pts and turn > 0.5:
            hx, hy = pts['hand_f']
            draw_walkie(c, hx, hy + 14, 1.15, led=1.0 if lt > DURS[3] * 0.62 else 0.0)
    cine.frame(ctx, t, bg, fg, blur=2, rim=('#FFE7B8', 0.35, 5, -5), dust=0.45, vig=0.6)

def sc_walkie(ctx, t):
    lt = t - S[4]
    ctx.save(); camera(ctx, 1.0 + 0.08 * ease(prog(lt, 0, DURS[4])), W / 2, 900)
    walkie_close(ctx, t, talk=1.0 if lt < DURS[4] else 0.0, where='home', static=0.6 if lt < 0.5 else 0.25)
    ctx.restore()
    vignette_dark(ctx, 0.55)
    flash(ctx, lt, 0.2)

def sc_crawl(ctx, t):
    """inside: Leo stands up in front of the hole back home; then the hole shrinks to nothing"""
    lt = t - S[5]
    close = ease(prog(lt, 2.3, 4.6))
    def bg(b, t):
        camera(b, 1.05 + 0.15 * close, 540, 1150)
        backrooms_wall(b, t, hole=1.0 - close)
    def fg(c, t):
        camera(c, 1.05 + 0.15 * close, 540, 1150)
        up = ease(prog(lt, 0.1, 1.4))
        look_back = ease(prog(lt, 1.8, 2.3))
        p = default_pose(); p.update(lean=lerp(0.18, 0.0, up), look=(1, 0.1), brow=0.4 + 0.6 * look_back,
                                     blink=blink_at(t, 2), arm_f=lerp(0.7, 0.2, up), elbow_f=0.3)
        draw_character(c, lerp(760, 840, up), 1740, 1.25, 'leo_b', p, facing=-1 if look_back > 0.5 else 1)
    cine.frame(ctx, t, bg, fg, blur=3, rim=YRIM, dust=0.4, vig=0.6)

def sc_halls(ctx, t):
    """establishing: endless yellow corridor, Leo small, walking toward us"""
    lt = t - S[6]
    h = Hall()
    def bg(b, t):
        camera(b, 1.0 + 0.06 * ease(prog(lt, 0, DURS[6])), 540, 960)
        backrooms_hall(b, t, hall=h)
    def fg(c, t):
        camera(c, 1.0 + 0.06 * ease(prog(lt, 0, DURS[6])), 540, 960)
        Z = lerp(3.8, 2.3, prog(lt, 0, DURS[6] + 0.2))
        x, fy = h.feet(-0.15, Z)
        p = default_pose(); p.update(bob=-abs(math.sin(t * 5.5)) * 6, look=(0.3, -0.2), blink=blink_at(t, 1),
                                     arm_f=0.1 + 0.15 * math.sin(t * 5.5), arm_b=0.1 - 0.15 * math.sin(t * 5.5))
        draw_character(c, x, fy, h.scale(Z), 'leo_b', p, facing=0)
    cine.frame(ctx, t, bg, fg, blur=2, rim=YRIM, dust=0.3, vig=0.5)

def sc_max(ctx, t):
    lt = t - S[7]
    h = Hall()
    def bg(b, t):
        camera(b, 1.15, 540, 980)
        backrooms_hall(b, t, hall=h)
    def fg(c, t):
        camera(c, 1.0 + 0.07 * ease(prog(lt, 0, DURS[7] + 0.2)), 540, 1100)
        draw_max_hugging(c, 540, 1760, 1.35, t, look=(0.0, -0.15))
    cine.frame(ctx, t, bg, fg, blur=5, rim=YRIM, dust=0.35, vig=0.6)

def sc_home(ctx, t):
    """close on Max: 'Can we go home now?'"""
    lt = t - S[8]
    def bg(b, t):
        camera(b, 1.3, 600, 900)
        backrooms_hall(b, t)
    def fg(c, t):
        camera(c, 1.0 + 0.04 * ease(prog(lt, 0, 2.0)), W / 2, 1000)
        p = default_pose(); p.update(arm_f=0.75, elbow_f=1.1, arm_b=0.7, elbow_b=1.2, look=(1, -0.5), brow=1.0, tilt=0.06,
                                     blink=blink_at(t, 3), mouth=talk_at(t, lt < DURS[8]))
        pts = draw_character(c, 470, 2500, 2.5, 'max', p, facing=1)
        hx, hy = pts['hand_f']
        draw_rex(c, hx - 25, hy - 50, 2.1, rot=-0.1)
        setc(c, LOOKS['max']['skin']); circle(c, hx, hy, 17 * 2.5); c.fill()
    cine.frame(ctx, t, bg, fg, blur=6, rim=YRIM, dust=0.3, vig=0.6)

def sc_wall(ctx, t):
    """Leo turns: where the hole was, plain yellow wallpaper"""
    lt = t - S[9]
    def bg(b, t):
        camera(b, 1.05 + 0.2 * ease(prog(lt, 1.2, DURS[9] + 0.3)), 540, 1100)
        backrooms_wall(b, t)
    def fg(c, t):
        camera(c, 1.05 + 0.2 * ease(prog(lt, 1.2, DURS[9] + 0.3)), 540, 1100)
        turn = ease(prog(lt, 0.2, 0.6))
        p = default_pose(); p.update(look=(-1 if turn > 0.5 else 1, -0.1), brow=1.0 * turn, blink=0.0 if turn > 0.5 else blink_at(t, 1),
                                     arm_f=0.3 + 0.5 * turn, elbow_f=0.4)
        draw_character(c, 860, 1760, 1.3, 'leo_b', p, facing=-1 if turn > 0.5 else 1)
        draw_max_hugging(c, 240, 1760, 0.95, t, look=(1, -0.3), facing=1)
    cine.frame(ctx, t, bg, fg, blur=3, rim=YRIM, dust=0.35, vig=0.6)
    if 0.35 < lt < 0.5:
        setc(ctx, '#FFFFFF', 0.1); ctx.rectangle(0, 0, W, H); ctx.fill()

def sc_walk_drawing(ctx, t):
    lt = t - S[10]
    if lt < 2.4:
        h = Hall(cx=560)
        def bg(b, t):
            camera(b, 1.0, 540, 960)
            backrooms_hall(b, t, hall=h)
        def fg(c, t):
            camera(c, 1.0, 540, 960)
            Z = lerp(4.6, 3.4, prog(lt, 0, 2.4))
            for (X, look, sc) in ((-0.25, 'leo_b', 1.27), (0.22, 'max', 1.0)):
                x, fy = h.feet(X, Z)
                ph = t * 5.5 + (0.6 if look == 'max' else 0)
                p = default_pose(); p.update(bob=-abs(math.sin(ph)) * 6, look=(0.2, -0.1), blink=blink_at(t, 2),
                                             arm_f=0.1 + 0.15 * math.sin(ph), arm_b=0.1 - 0.15 * math.sin(ph))
                if look == 'max':
                    draw_max_hugging(c, x, fy, h.scale(Z, sc), t, look=(-0.4, -0.2))
                else:
                    draw_character(c, x, fy, h.scale(Z, sc), look, p, facing=0)
        cine.frame(ctx, t, bg, fg, blur=2, rim=YRIM, dust=0.3, vig=0.5)
    else:
        l2 = lt - 2.4
        ctx.save(); camera(ctx, 1.25 + 0.25 * ease(prog(l2, 0, 3.5)), 540, 900)
        backrooms_wall(ctx, t, drawing=1.0)
        ctx.restore()
        vignette_dark(ctx, 0.5)
        flash(ctx, l2, 0.15)

def sc_drawing(ctx, t):
    """close on the letters; the crayon is still waxy-fresh"""
    lt = t - S[11]
    ctx.save(); camera(ctx, 1.3 + 0.15 * ease(prog(lt, 0, DURS[11] + 0.5)), 540, 960)
    backrooms_wall(ctx, t, drawing=1.0)
    ctx.restore()
    vignette_dark(ctx, 0.65)
    if lt > 2.0:
        red_pulse(ctx, t, 0.12 * ease(prog(lt, 2.0, 2.6)), 0.8)

def sc_flicker(ctx, t):
    """lights stutter down the corridor; the two of them (dark shapes) staring into the far end"""
    lt = t - S[12]
    h = Hall()
    fl = 0.2 + 0.7 * ease(prog(lt, 0.0, 1.0))
    def bg(b, t):
        camera(b, 1.05 + 0.1 * ease(prog(lt, 0, DURS[12] + 0.5)), 540, 900)
        backrooms_hall(b, t, flicker=fl, hall=h)
    def fg(c, t):
        camera(c, 1.0 + 0.04 * ease(prog(lt, 0, DURS[12] + 0.5)), 540, 960)
        p = default_pose()
        draw_character(c, 250, 2250, 1.7, 'leo_sil', p, facing=0)
        draw_character(c, 800, 2250, 1.3, 'max_sil', p, facing=0)
    cine.frame(ctx, t, bg, fg, blur=1, rim=('#FFE27A', 0.3 * light_level(t, fl), 0, -6), shade=False, dust=0.2, vig=0.7)

def sc_mom(ctx, t):
    lt = t - S[13]
    ctx.save(); camera(ctx, 1.05 + 0.1 * ease(prog(lt, 0, DURS[13] + 0.3)), W / 2, 900)
    walkie_close(ctx, t, talk=1.0 if lt < DURS[13] else 0.0, where='yellow', static=0.35)
    ctx.restore()
    vignette_dark(ctx, 0.65)
    red_pulse(ctx, t, 0.14, 0.7)
    flash(ctx, lt, 0.2)

def sc_run(ctx, t):
    """Max runs off down the corridor toward a white light at the end; Leo's arm reaching after him"""
    lt = t - S[14]
    h = Hall()
    def bg(b, t):
        camera(b, 1.1, 540, 900)
        backrooms_hall(b, t, end_light=ease(prog(lt, 0, 0.8)), hall=h)
    def fg(c, t):
        camera(c, 1.1, 540, 900)
        Z = lerp(1.6, 7.0, ease(prog(lt, 0.0, DURS[14] + 0.15)))
        x, fy = h.feet(0.15, Z)
        p = default_pose(); p.update(bob=-abs(math.sin(t * 9)) * 12, arm_f=0.5 * math.sin(t * 9), arm_b=-0.5 * math.sin(t * 9),
                                     leg_f=0.0)
        draw_character(c, x, fy, h.scale(Z, 1.0), 'max_sil', p, facing=0)
        q = default_pose(); q.update(arm_f=lerp(0.3, 1.45, ease(prog(lt, 0.1, 0.6))), elbow_f=0.1)
        draw_character(c, 120, 2350, 1.9, 'leo_sil', q, facing=0)
    cine.frame(ctx, t, bg, fg, blur=1, rim=('#FFFFFF', 0.35, 0, -6), shade=False, dust=0.3, vig=0.6)

def sc_leo(ctx, t):
    """close on Leo: he knows. The lights die on the last word."""
    lt = t - S[15]
    def bg(b, t):
        camera(b, 1.3, 400, 900)
        backrooms_hall(b, t, end_light=1.0, flicker=0.35)
    def fg(c, t):
        sx, sy = shake_offset(t, 3)
        camera(c, 1.0 + 0.08 * ease(prog(lt, 0, DURS[15] + 0.3)), W / 2, 980, sx, sy)
        p = default_pose(); p.update(look=(1, -0.05), brow=1.0, blink=0.0, mouth=talk_at(t, lt < DURS[15] - 0.3) * 0.5)
        draw_character(c, 470, 2380, 2.55, 'leo_b', p, facing=1)
    cine.frame(ctx, t, bg, fg, blur=6, rim=('#FFFFFF', 0.45, 6, -5), dust=0.3, vig=0.7)
    if lt > DURS[15] - 0.1:
        setc(ctx, '#000000', 0.85); ctx.rectangle(0, 0, W, H); ctx.fill()

def sc_end(ctx, t):
    end_card(ctx, EP, t, 'PART 2?', 'BACKROOMS')

TIMELINE = [
    (0, S[1], sc_hook, 1440),
    (S[1], S[2], sc_hole, 1640),
    (S[2], S[3], sc_count, 1440),
    (S[3], S[4], sc_quiet, 1440),
    (S[4], S[5], sc_walkie, 1700),
    (S[5], S[6], sc_crawl, 1500),
    (S[6], S[7], sc_halls, 1500),
    (S[7], S[8], sc_max, 1700),
    (S[8], S[9], sc_home, 1720),
    (S[9], S[10], sc_wall, 1540),
    (S[10], S[11], sc_walk_drawing, 1560),
    (S[11], S[12], sc_drawing, 1620),
    (S[12], S[13], sc_flicker, 1300),
    (S[13], S[14], sc_mom, 1700),
    (S[14], S[15], sc_run, 1440),
    (S[15], END + 0.0001, sc_leo, 1720),
    (END, DUR + 1, sc_end, None),
]

# ---------------------------------------------------------------- audio
def voice_track():
    voice = np.zeros(int(DUR * SR) + SR)
    for i in range(len(DURS)):
        x = load_audio(HERE / 'vo' / f'l{i:02d}.mp3')
        if i in RADIO_LINES:
            x = radio_filter(x, 300, 3400)
        j = int(S[i] * SR); voice[j:j + len(x)] += x[:len(voice) - j]
    return voice

def build_sfx():
    tr = Track(DUR)
    rng = np.random.default_rng(11)
    def hum(t0, d, g=0.05):
        """fluorescent tube buzz: 120 Hz + harmonics, slightly gated"""
        t = tr.t(d)
        s = (np.sin(2 * np.pi * 120 * t) + 0.5 * np.sin(2 * np.pi * 240 * t) + 0.3 * np.sign(np.sin(2 * np.pi * 360 * t)) * 0.4)
        env = np.minimum(1, t / 0.6) * np.minimum(1, (d - t) / 0.4)
        tr.add(t0, s * env * (0.85 + 0.15 * np.sin(2 * np.pi * 0.3 * t)), g)
    def static(t0, d, g=0.12):
        t = tr.t(d); n = rng.standard_normal(len(t))
        n = n - tr.lowpass(n, 6)
        tr.add(t0, n * np.minimum(1, (d - t) / 0.05), g)
    def click(t0, g=0.25):
        t = tr.t(0.03); tr.add(t0, np.sin(2 * np.pi * 2200 * t) * np.exp(-t * 200), g)
    def tick(t0, d, g=0.06):
        k = 0.0
        while k < d:
            click(t0 + k, g); k += 1.0
    def squish(t0, d, every=0.55, g=0.18):
        k = 0.0
        while k < d:
            t = tr.t(0.18); n = tr.lowpass(rng.standard_normal(len(t)), 25) * np.exp(-t * 18)
            tr.add(t0 + k, n * 3, g); k += every
    tr.drone(0, END, 0.07)
    tr.stinger(0.15, 0.8)
    hum(0, S[2], 0.03)
    tick(S[2], S[4] - S[2], 0.05)                                  # living-room clock
    static(S[3] + DURS[3] * 0.62, 0.35, 0.14); click(S[3] + DURS[3] * 0.62, 0.3)
    static(S[4] + DURS[4], 0.2, 0.1); click(S[4] + DURS[4] + 0.2, 0.25)
    tr.stinger(S[5] + 2.3, 0.45)
    hum(S[5], END - S[5], 0.045)                                   # the buzz never stops in there
    squish(S[6] + 0.2, DURS[6], 0.55, 0.16)
    tr.stinger(S[9] + 0.4, 0.55)
    squish(S[10] + 0.1, 2.3, 0.5, 0.14)
    tr.stinger(S[10] + 2.4, 0.45)
    tr.heartbeat(S[11], S[13] - S[11], bpm=92, gain=0.45)
    for k in range(5):                                              # far-away footsteps, getting closer
        tr.knock(S[12] + 2.4 + k * 0.55, 0.06 + 0.03 * k)
    static(S[13] - 0.25, 0.25, 0.12); click(S[13] - 0.25, 0.3)
    tr.stinger(S[13] + 0.05, 0.6)
    tr.steps(S[14], 1.6, every=0.16, gain=0.2)
    tr.heartbeat(S[14], END - S[14], bpm=126, gain=0.55)
    tr.stinger(END - 0.1, 1.0)
    return tr.buf

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'video'
    OUT.mkdir(exist_ok=True)
    if mode == 'stills':
        ts = [float(x) for x in sys.argv[2:]] or [round(s + 0.3, 1) for s in S] + [round(s + DURS[i] * 0.8, 1) for i, s in enumerate(S)] + [END + 1.2]
        render_stills(EP, TIMELINE, sorted(set(ts)), OUT / 'stills', end_fn=sc_end)
        print('stills ->', OUT / 'stills', 'dur', round(EP.dur, 2), [round(s, 2) for s in S])
    else:
        render_video(EP, TIMELINE, OUT / 'video_silent.mp4', end_fn=sc_end)
        mix_audio(voice_track(), build_sfx(), OUT / 'mix.wav')
        mux(OUT / 'video_silent.mp4', OUT / 'mix.wav', OUT / 'final.mp4')
        print('final ->', OUT / 'final.mp4', round(EP.dur, 2), 's')
