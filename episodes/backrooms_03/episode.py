"""Backrooms — Part 3: "Never Take The Water" (cinematic 2.5D).

Usage (from the repo root, after tools/setup.sh):
  python3 episodes/backrooms_03/episode.py stills      # QA frames -> out/stills
  python3 episodes/backrooms_03/episode.py video       # full render + audio mix -> out/final.mp4

Narrator: Leo (12), first person, voice Callum. Line 5 is Max whispering (Callum take, rubberband pitch=1.5,
formant shifted, already applied to vo/l05.mp3). Line 14 is Max through the toy walkie-talkie (same shift, radio
filter in the mix). New in this part: the vending machine and the Crawlers (only ceiling tiles lifting and thin
jointed legs, never a full body). Continues straight from Part 2's cliffhanger (the Echo at the door).
"""
import json, math, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'engine'))
import numpy as np
import cairo
from engine import *
from back_sets import *
from cine import Episode, Cine, end_card, render_stills, render_video, load_audio, radio_filter, mix_audio, mux
from sfx import Track, SR

OUT = HERE / 'out'
DURS = json.load(open(HERE / 'vo' / 'durs.json'))
TEXT = ["Never take the water from the vending machine in the Backrooms.",
        "That thing stood outside our door for an hour. Then it just walked away.",
        "We crept out the other way. Holding hands. Not making a sound.",
        "Around the corner, something was humming. A vending machine. Glowing.",
        "Every slot had the same thing. Water. No labels. No prices.",
        '"Leo... I\'m so thirsty."',
        "Nobody pressed a button. But a bottle dropped anyway.",
        "Max reached for it. I slapped it out of his hand.",
        "It rolled across the floor. Loud. Way too loud.",
        "Above us, a ceiling tile lifted. Just an inch.",
        "Then the next one. And the next. Following the bottle.",
        "Something was crawling over our heads. Something with a lot of legs.",
        "I looked up. For one second. Just one.",
        "When I looked back down, there was a wall where Max had been standing.",
        '"Leo? The wall moved... and the ceiling\'s moving over here."']
RADIO_LINES = (14,)
EP = Episode(TEXT, DURS, gaps={0: 0.1, 1: 0.2, 2: 0.15, 3: 0.2, 4: 0.3, 5: 0.2, 6: 0.3, 7: 0.15, 8: 0.25,
                               9: 0.2, 10: 0.2, 11: 0.3, 12: 0.15, 13: 0.45})
S, DURS, END, DUR = EP.S, EP.durs, EP.end, EP.dur
cine = Cine()
COLD_RIM = (COLD, 0.55, 6, -4)
DOOR_RIM = ('#FFE9A0', 0.55, 6, -4)
DROP_T = 1.25                     # hook: when the bottle falls (s into line 0)

# ---------------------------------------------------------------- helpers
def flash(ctx, lt, a=0.25, d=0.12, col='#FFFFFF'):
    if 0 <= lt < d:
        setc(ctx, col, a * (1 - lt / d)); ctx.rectangle(0, 0, W, H); ctx.fill()

def red_pulse(ctx, t, base=0.25, rate=1.2):
    pulse = 0.5 + 0.5 * math.sin(t * 2 * math.pi * rate)
    g = cairo.RadialGradient(W / 2, H / 2, H * 0.25, W / 2, H / 2, H * 0.7)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0.3, 0, 0, base + 0.2 * pulse)
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()

def darken(ctx, a):
    if a > 0:
        setc(ctx, '#000000', a); ctx.rectangle(0, 0, W, H); ctx.fill()

def cold_wash(ctx, a=0.12):
    setc(ctx, '#6FA8D8', a); ctx.rectangle(0, 0, W, H); ctx.fill()

def max_front(c, x, fy, s, t, talk=False, look=(0.0, -0.1), brow=0.7, blink=None):
    """Max front-on, both arms wrapped around Rex at his chest. Returns head centre."""
    p = default_pose()
    p.update(arm_f=-0.35, elbow_f=-1.55, arm_b=-0.35, elbow_b=-1.55, look=look, brow=brow,
             blink=blink_at(t, 3) if blink is None else blink, mouth=talk_at(t, talk))
    pts = draw_character(c, x, fy, s, 'max', p, facing=0)
    hx, hy = pts['head']
    draw_rex(c, hx + 6 * s, hy + 160 * s, 0.95 * s, rot=-0.1)
    setc(c, LOOKS['max']['skin'])
    circle(c, hx - 44 * s, hy + 168 * s, 17 * s); c.fill(); circle(c, hx + 50 * s, hy + 176 * s, 17 * s); c.fill()
    return hx, hy

def machine_edge(c, x0=905, glow_a=1.0):
    """the side of the vending machine at the right edge of a side-on shot, its glass throwing cold light."""
    setc(c, '#2C3238'); c.rectangle(x0, 380, W - x0 + 40, 1400); c.fill()
    setc(c, '#3A424A'); c.rectangle(x0, 380, 26, 1400); c.fill()
    glow(c, x0, 900, 620, COLD, 0.35 * glow_a)

# ---------------------------------------------------------------- scenes
def sc_hook(ctx, t):
    """the vending machine alone in a dead-end, humming; a bottle drops by itself. Slow push in."""
    lt = t - S[0]
    drop = clamp((lt - 0.2) / (DROP_T + 0.25))
    def bg(b, t):
        z = 1.06 + 0.1 * ease(prog(lt, 0, DURS[0] + 0.1))
        camera(b, z, 540, 1000)
        vending_scene(b, t, s=1.05, drop=drop)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.3, vig=0.7)
    flash(ctx, lt - DROP_T, 0.35, 0.15, COLD)
    flash(ctx, lt, 0.5, 0.25, '#000000')

def sc_wait(ctx, t):
    """inside the side room: the Echo's legs stand in the doorway... much later, it turns and walks off"""
    lt = t - S[1]
    GO = 2.9
    k = ease(prog(lt, GO, GO + 2.2))
    def behind(c):
        if lt < GO:
            draw_echo(c, 560, 1340, 1.1, facing=0, ph=t, head_drop=0.6, arm_sway=0.02 * math.sin(t * 1.3))
        else:
            draw_echo(c, lerp(560, 1100, k), 1340, 1.1, facing=1, ph=(lt - GO) * 2.0, hunch=0.9, head_drop=0.6)
    def bg(b, t):
        camera(b, 1.08, 540, 1050)
        side_room(b, t, hall_light=0.8 + 0.2 * k, behind=behind, shadow_x=560 if lt < GO else None,
                  shadow_len=1.0)
    def fg(c, t):
        camera(c, 1.08, 540, 1050)
        p = default_pose(); p.update(look=(1, -0.2), brow=1.0, blink=0.0)
        draw_character(c, 160, 1990, 1.25, 'leo_sil', p, facing=1)
        draw_character(c, 290, 1990, 0.95, 'max_sil', p, facing=1)
    cine.frame(ctx, t, bg, fg, blur=2, rim=('#FFE9A0', 0.25, 5, -4), shade=False, dust=0.12, vig=0.75)
    if 1.0 < lt < GO - 0.2:                                   # time passing: slow dim pulses
        darken(ctx, 0.18 * (0.5 + 0.5 * math.sin((lt - 1.0) * 5)))
    if lt < 0.3:
        red_pulse(ctx, t, 0.15, 1.0)

def sc_creep(ctx, t):
    """side tracking shot: Leo leads, Max behind, hand in hand, tiptoeing along the yellow wall"""
    lt = t - S[2]
    def bg(b, t):
        scroll_wall(b, t, off=t * 110)
    def fg(c, t):
        camera(c, 1.0, 540, 1100)
        ph = t * 3.2
        q = walk_pose(ph + 1.4); q.update(look=(1, -0.1), brow=0.8, blink=blink_at(t, 2), arm_f=0.75, elbow_f=0.2, lean=0.04)
        mp = draw_character(c, 370, 1790, 1.0, 'max', q, facing=1)
        p = walk_pose(ph); p.update(look=(1, 0.0), brow=1.0, blink=blink_at(t, 1), arm_b=-0.75, elbow_b=-0.2, lean=0.08)
        lp = draw_character(c, 650, 1800, 1.3, 'leo_b', p, facing=1)
        a, b2 = mp['hand_f'], lp['hand_b']
        thick_line(c, a, b2, 26, LOOKS['leo_b']['skin'])           # the joined hands
        setc(c, LOOKS['max']['skin']); circle(c, a[0], a[1], 17); c.fill()
        setc(c, LOOKS['leo_b']['skin']); circle(c, b2[0], b2[1], 20); c.fill()
        h = draw_rex  # Rex tucked under Max's back arm
        hb = mp['hand_b']; h(c, hb[0] - 6, hb[1] - 14, 0.7, rot=0.4)
    cine.frame(ctx, t, bg, fg, blur=3, rim=('#FFF6C8', 0.35, 6, -4), dust=0.25, vig=0.6)
    darken(ctx, 0.08)

def sc_corner(ctx, t):
    """wide: the two of them from behind, small, staring at a machine glowing at the end of a dead-end"""
    lt = t - S[3]
    def bg(b, t):
        camera(b, 1.0 + 0.08 * ease(prog(lt, 0, DURS[3] + 0.2)), 540, 960)
        vending_scene(b, t, s=0.68, floor_y=1480, dark=0.45)
    def fg(c, t):
        camera(c, 1.0 + 0.03 * ease(prog(lt, 0, DURS[3])), 540, 1300)
        p = default_pose(); p.update(look=(0, -0.1), blink=0.0, arm_b=0.25, elbow_b=0.2)
        draw_character(c, 640, 2000, 1.15, 'leo_sil', p, facing=0)
        q = default_pose(); q.update(arm_f=0.3, elbow_f=0.2)
        draw_character(c, 460, 2000, 0.85, 'max_sil', q, facing=0)
    cine.frame(ctx, t, bg, fg, blur=2, rim=COLD_RIM, shade=False, dust=0.25, vig=0.7)

def sc_slots(ctx, t):
    """close on the glass: rows of identical bottles, blank price tags; slow tilt down"""
    lt = t - S[4]
    k = ease(prog(lt, 0, DURS[4] + 0.3))
    def bg(b, t):
        camera(b, 2.1 + 0.15 * k, lerp(440, 470, k), lerp(560, 1060, k))
        vending_scene(b, t, s=1.05)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.2, vig=0.65)

def sc_thirsty(ctx, t):
    """close on Max lit by the machine's cold glow, hugging Rex: 'Leo... I'm so thirsty.'"""
    lt = t - S[5]
    def bg(b, t):
        camera(b, 1.5, 540, 900)
        vending_scene(b, t, s=1.05)
    def fg(c, t):
        camera(c, 1.0 + 0.04 * ease(prog(lt, 0, DURS[5] + 0.2)), 540, 1000)
        max_front(c, 540, 2330, 2.3, t, talk=lt < DURS[5] - 0.2, look=(-0.6, -0.5), brow=0.9)
    cine.frame(ctx, t, bg, fg, blur=6, rim=COLD_RIM, dust=0.15, vig=0.75)
    cold_wash(ctx, 0.07)

def sc_drop(ctx, t):
    """the keypad: no button lit, nobody touching it. A coil turns by itself; a bottle tips and falls."""
    lt = t - S[6]
    drop = clamp((lt - 1.0) / 1.6)
    def bg(b, t):
        camera(b, 1.65, 470, 900)
        vending_scene(b, t, s=1.05, drop=drop)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.15, vig=0.7)
    flash(ctx, lt - (1.0 + 0.75 * 1.6), 0.3, 0.15, COLD)

def sc_slap(ctx, t):
    """side view by the machine: Max lifts the bottle toward his mouth, Leo's arm swings, the bottle flies"""
    lt = t - S[7]
    HIT = 1.75
    hit = ease(prog(lt, HIT - 0.15, HIT + 0.1))
    def bg(b, t):
        camera(b, 1.22, 600, 1130)
        scroll_wall(b, t, off=300)
        setc(b, '#0B0904', 0.35); b.rectangle(0, 0, W, H); b.fill()
        machine_edge(b)
    def fg(c, t):
        camera(c, 1.22, 600, 1130)
        lift = ease(prog(lt, 0.0, 1.2))
        q = default_pose(); q.update(look=(1, -0.2 * lift), brow=0.2 + 0.6 * hit, blink=0.0, mouth=0.15 + 0.4 * hit,
                                     arm_f=lerp(1.0, 1.9, lift) - 0.9 * hit, elbow_f=lerp(0.4, 1.4, lift) - 0.8 * hit,
                                     arm_b=-0.3, elbow_b=-1.4)
        mp = draw_character(c, 640, 1800, 1.05, 'max', q, facing=1)
        hb = mp['hand_b']; draw_rex(c, hb[0] + 4, hb[1] - 14, 0.75, rot=0.2)
        if lt < HIT:
            hx, hy = mp['hand_f']
            draw_bottle(c, hx + 6, hy - 30, 0.42, rot=-0.5 * lift)
            setc(c, LOOKS['max']['skin']); circle(c, hx, hy, 17); c.fill()
        else:
            k = lt - HIT                                            # flies up and back, spinning
            draw_bottle(c, 760 - 900 * k, 1150 - 900 * k + 1500 * k * k, 0.42, rot=-0.5 - k * 14)
        swing = ease(prog(lt, HIT - 0.45, HIT)) - 0.6 * ease(prog(lt, HIT + 0.2, HIT + 0.9))
        p = default_pose(); p.update(look=(1, -0.1), brow=1.0, blink=0.0, mouth=0.3 * hit,
                                     arm_f=lerp(0.3, 2.1, swing), elbow_f=lerp(0.4, 0.1, swing), lean=0.08 * swing)
        draw_character(c, 330, 1810, 1.3, 'leo_b', p, facing=1)
    cine.frame(ctx, t, bg, fg, blur=3, rim=COLD_RIM, dust=0.2, vig=0.65)
    if HIT < lt < HIT + 0.12:
        flash(ctx, lt - HIT, 0.35, 0.12)

def sc_roll(ctx, t):
    """floor level: the bottle tumbles and rolls across the wet carpet, past the camera, clattering"""
    lt = t - S[8]
    h = Hall()
    k = prog(lt, 0, DURS[8] + 0.25)
    x = lerp(60, 1100, ease_out(k) * 0.5 + k * 0.5)
    def bg(b, t):
        camera(b, 1.25, 540, 1150)
        backrooms_hall(b, t, hall=h)
    def fg(c, t):
        camera(c, 1.0, 540, 1100)
        bump = abs(math.sin(lt * 7)) * 30 * (1 - k)
        setc(c, '#000000', 0.35); ellipse(c, x, 1800, 150, 22); c.fill()
        draw_bottle(c, x, 1700 - bump, 1.35, rot=math.pi / 2 + x / 140)
    cine.frame(ctx, t, bg, fg, blur=5, rim=('#FFF6C8', 0.4, 0, -6), dust=0.3, vig=0.65)
    flash(ctx, (lt * 1.6) % 1.0, 0.05, 0.06)

def sc_tile_lift(ctx, t):
    """looking straight up: one ceiling tile rises an inch, then settles a little crooked; dust drifts down"""
    lt = t - S[9]
    a = 0.22 * ease(prog(lt, 1.2, 1.9)) - 0.08 * ease(prog(lt, 2.8, 3.4))
    def bg(b, t):
        camera(b, 1.05 + 0.05 * ease(prog(lt, 0, DURS[9])), 540, 960)
        ceiling_up(b, t, lifts={(1, 3): a} if a > 0 else {}, ox=270 - 135, oy=-60)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.45, vig=0.7)

def sc_tiles_follow(ctx, t):
    """the camera pans along the ceiling: tile after tile pops up and drops back, a ripple heading one way"""
    lt = t - S[10]
    pan = lt * 300
    lifts = {}
    for i in range(10):
        c, r = 1 + i, 3 + (i % 2)
        tt = lt - 0.25 - i * 0.42
        if 0 < tt < 1.0:
            lifts[(c, r)] = 0.28 * math.sin(tt * math.pi)
    def bg(b, t):
        camera(b, 1.05, 540, 960)
        ceiling_up(b, t, lifts=lifts, ox=135 - pan, oy=-60)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.4, vig=0.7)

def sc_crawl(ctx, t):
    """the corridor; the boys frozen below; tiles bump in a line toward us, then thin legs feel out of a gap"""
    lt = t - S[11]
    h = Hall()
    lifted = []
    for i, z in enumerate((8.4, 7.2, 6.0, 4.8, 3.6, 2.4)):
        tt = lt - 0.2 - i * 0.45
        if 0 < tt < 0.8:
            lifted.append((0.75 if i % 2 else -0.75, z, 0.9 * math.sin(tt / 0.8 * math.pi)))
    gap = ease(prog(lt, 3.0, 3.5))
    if gap > 0:
        lifted.append((0.75, 1.2, gap))
    def bg(b, t):
        camera(b, 1.0, 540, 820)
        backrooms_hall(b, t, hall=h, lifted=lifted, dark=0.1 + 0.12 * gap)
        if gap > 0:
            px, py = h.P(0.75, YC, 1.5)
            crawler_legs(b, px, py, reach=ease(prog(lt, 3.3, 4.6)), n=7, s=1.5, t=t, spread=1.1)
    def fg(c, t):
        camera(c, 1.0, 540, 1300)
        p = default_pose(); p.update(arm_b=0.2, elbow_b=0.2)
        draw_character(c, 560, 2020, 1.15, 'leo_sil', p, facing=0)
        q = default_pose(); q.update(arm_f=0.2)
        draw_character(c, 390, 2020, 0.85, 'max_sil', q, facing=0)
    cine.frame(ctx, t, bg, fg, blur=2, rim=('#FFF6C8', 0.3, 0, -6), shade=False, dust=0.3, vig=0.7)
    if gap > 0:
        red_pulse(ctx, t, 0.12 * gap, 1.3)

def sc_look_up(ctx, t):
    """close on Leo tipping his head back, staring up; then his POV: the tile right above slides open, black"""
    lt = t - S[12]
    SW = 1.8
    if lt < SW:
        def bg(b, t):
            camera(b, 1.4, 540, 700)
            backrooms_hall(b, t)
        def fg(c, t):
            camera(c, 1.0 + 0.05 * ease(prog(lt, 0, SW)), 540, 1000)
            up = ease(prog(lt, 0.1, 0.7))
            p = default_pose(); p.update(look=(0.1, lerp(0.0, -1.0, up)), brow=1.0, blink=0.0, tilt=-0.12 * up)
            draw_character(c, 540, 2450, 2.4, 'leo_b', p, facing=0)
        cine.frame(ctx, t, bg, fg, blur=6, rim=('#FFF6C8', 0.5, 0, -8), dust=0.25, vig=0.75)
    else:
        a = ease(prog(lt, SW + 0.2, DURS[12] + 0.1))
        def bg(b, t):
            camera(b, 1.15 + 0.12 * a, 540, 960)
            ceiling_up(b, t, lifts={(1, 3): a}, ox=135, oy=-80, dark=0.1,
                       legs={(1, 3): 0.5 * ease(prog(lt, SW + 1.0, DURS[12] + 0.1))})
        cine.frame(ctx, t, bg, None, blur=1, dust=0.35, vig=0.8)
        red_pulse(ctx, t, 0.1 * a, 1.0)

def sc_wall(ctx, t):
    """tilt back down: a blank yellow wall where Max was standing. Rex lies tipped over on the carpet."""
    lt = t - S[13]
    tilt = ease(prog(lt, 0, 0.9))
    def bg(b, t):
        z = 1.35 + 0.3 * ease(prog(lt, 1.4, DURS[13] + 0.4))
        camera(b, z, lerp(540, 560, tilt), lerp(720, 1920 - 960 / z, tilt))
        backrooms_wall(b, t, stain=True)
        setc(b, '#000000', 0.3); ellipse(b, 560, 1660, 170, 20); b.fill()
        draw_rex(b, 560, 1600, 1.4, rot=math.pi - 0.15)
    cine.frame(ctx, t, bg, None, blur=2, dust=0.2, vig=0.75)
    if lt < 0.12:
        flash(ctx, lt, 0.4, 0.12, '#000000')
    red_pulse(ctx, t, 0.08 * ease(prog(lt, 1.0, 2.5)), 0.9)

def sc_radio(ctx, t):
    """Leo's walkie crackles in his shaking hand: Max's voice from the other side; tiles above twitch"""
    lt = t - S[14]
    talk = 1.0 if lt < DURS[14] - 0.2 else 0.0
    def bg(b, t):
        walkie_close(b, t, talk=talk, led=1.0, where='backrooms', static=0.35 + 0.3 * talk, shake=0.6)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.15, vig=0.75)
    red_pulse(ctx, t, 0.12 + 0.1 * ease(prog(lt, 2.5, DURS[14])), 1.4)
    if lt > DURS[14] - 0.1:
        darken(ctx, 0.9)

def sc_end(ctx, t):
    end_card(ctx, EP, t, 'PART 4?', 'BACKROOMS')

TIMELINE = [
    (0, S[1], sc_hook, 1600),
    (S[1], S[2], sc_wait, 1680),
    (S[2], S[3], sc_creep, 1000),
    (S[3], S[4], sc_corner, 1680),
    (S[4], S[5], sc_slots, 1500),
    (S[5], S[6], sc_thirsty, 1720),
    (S[6], S[7], sc_drop, 1500),
    (S[7], S[8], sc_slap, 520),
    (S[8], S[9], sc_roll, 1350),
    (S[9], S[10], sc_tile_lift, 1500),
    (S[10], S[11], sc_tiles_follow, 1500),
    (S[11], S[12], sc_crawl, 1680),
    (S[12], S[13], sc_look_up, 1720),
    (S[13], S[14], sc_wall, 1180),
    (S[14], END + 0.0001, sc_radio, 1700),
    (END, DUR + 1, sc_end, None),
]

# ---------------------------------------------------------------- audio
def voice_track():
    voice = np.zeros(int(DUR * SR) + SR * 2)
    for i in range(len(DURS)):
        x = load_audio(HERE / 'vo' / f'l{i:02d}.mp3')
        if i in RADIO_LINES:
            x = radio_filter(x) * 1.3
        if i == 5:
            x = x * 0.85
        j = int(S[i] * SR); voice[j:j + len(x)] += x[:len(voice) - j]
    return voice[:int(DUR * SR) + SR]

def build_sfx():
    tr = Track(DUR)
    rng = np.random.default_rng(13)
    def hum(t0, d, g=0.05, f=120, rise=0.0):
        t = tr.t(d)
        s = (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * 2 * f * t) + 0.12 * np.sign(np.sin(2 * np.pi * 3 * f * t)))
        env = np.minimum(1, t / 0.4) * np.minimum(1, (d - t) / 0.3) * (1 + rise * (t / d) ** 1.5)
        tr.add(t0, s * env * (0.85 + 0.15 * np.sin(2 * np.pi * 0.3 * t)), g)
    def thunk(t0, g=0.4):
        """bottle landing in the tray: hollow plastic thud"""
        t = tr.t(0.4)
        s = np.sin(2 * np.pi * 140 * t) * np.exp(-t * 20) + 0.5 * np.sin(2 * np.pi * 420 * t) * np.exp(-t * 35)
        tr.add(t0, s + tr.lowpass(rng.standard_normal(len(t)), 6) * np.exp(-t * 50), g)
    def roll(t0, d, g=0.18):
        """plastic bottle rolling on carpet: rhythmic rumble + clicks"""
        t = tr.t(d)
        rate = 7.0
        clk = (np.sin(2 * np.pi * rate * t) > 0.96).astype(float)
        s = tr.lowpass(rng.standard_normal(len(t)), 25) * 3 * (0.6 + 0.4 * np.sin(2 * np.pi * rate * t)) + clk * 0.8
        tr.add(t0, s * np.minimum(1, (d - t) / 0.8), g)
    def scrape(t0, g=0.14):
        """a ceiling tile lifting: dry cardboard scrape + tick"""
        t = tr.t(0.45)
        s = tr.lowpass(rng.standard_normal(len(t)), 4) * np.exp(-t * 6) * (1 + np.sin(2 * np.pi * 30 * t))
        tr.add(t0, s, g)
        tr.add(t0, np.sin(2 * np.pi * 2200 * t[:2400]) * np.exp(-t[:2400] * 300), g * 0.6)
    def skitter(t0, d, g=0.1, rate=22):
        """many legs tapping above the tiles"""
        k = 0.0
        while k < d:
            t = tr.t(0.03)
            tr.add(t0 + k, np.sin(2 * np.pi * rng.uniform(1500, 3200) * t) * np.exp(-t * 260), g * rng.uniform(0.5, 1))
            k += rng.uniform(0.4, 1.6) / rate
    def static(t0, d, g=0.05):
        t = tr.t(d)
        tr.add(t0, rng.standard_normal(len(t)) * (0.6 + 0.4 * (np.sin(2 * np.pi * 3 * t) > 0)), g)
    def slap(t0, g=0.5):
        t = tr.t(0.15)
        tr.add(t0, tr.lowpass(rng.standard_normal(len(t)), 3) * np.exp(-t * 60) * 2, g)
    tr.drone(0, END, 0.06)
    hum(0, S[1], 0.05, f=60)                                          # the machine's compressor hum
    tr.stinger(0.05, 0.75)
    thunk(S[0] + DROP_T, 0.5)
    hum(S[1], S[3] - S[1], 0.03)                                      # fluorescent buzz
    tr.heartbeat(S[1], DURS[1], bpm=70, gain=0.35)
    tr.steps(S[2] + 0.2, DURS[2], every=0.55, gain=0.08)             # tiptoeing
    hum(S[3], S[8] - S[3], 0.055, f=60)                               # machine hum again, closer
    tr.stinger(S[3] + 1.4, 0.4)
    thunk(S[6] + 1.0 + 0.75 * 1.6, 0.6)
    tr.stinger(S[6] + 2.3, 0.45)
    slap(S[7] + 1.75, 0.6)
    roll(S[7] + 2.0, S[9] - S[7] - 2.0 + 0.2, 0.2)
    hum(S[8], END - S[8], 0.03)
    scrape(S[9] + 1.2, 0.2); tr.stinger(S[9] + 1.25, 0.5)
    for i in range(10):
        scrape(S[10] + 0.25 + i * 0.42, 0.13)
    skitter(S[10] + 1.0, S[12] - S[10], 0.06)
    tr.heartbeat(S[10], S[13] - S[10], bpm=110, gain=0.45)
    for i in range(6):
        scrape(S[11] + 0.2 + i * 0.45, 0.1 + 0.02 * i)
    skitter(S[11] + 3.2, 2.0, 0.14, rate=40)
    tr.stinger(S[11] + 3.0, 0.6)
    scrape(S[12] + 2.0, 0.25)
    tr.knock(S[13] + 0.05, 0.6); tr.stinger(S[13] + 0.05, 0.85)      # the wall
    tr.heartbeat(S[13], END - S[13], bpm=135, gain=0.55)
    static(S[14] - 0.25, DURS[14] + 0.3, 0.05)
    skitter(S[14] + 2.5, DURS[14] - 2.5, 0.08, rate=30)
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
