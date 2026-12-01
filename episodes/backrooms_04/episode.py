"""Backrooms — Part 4: "It Used My Voice" (cinematic 2.5D).

Usage (from the repo root, after tools/setup.sh):
  python3 episodes/backrooms_04/episode.py stills      # QA frames -> out/stills
  python3 episodes/backrooms_04/episode.py video       # full render + audio mix -> out/final.mp4

Narrator: Leo (12), first person, voice Callum. Lines 3, 9, 13, 16 are Max through the toy walkie-talkie (Callum
take, ffmpeg rubberband pitch=1.5 formant=shifted, already applied to the mp3s; radio filter in the mix). Line 6 is
the Echo copying Leo's voice over the radio (plain Callum take + radio filter + a slightly detuned double, so it is
almost right). Lines 2, 8, 12, 14 are Leo talking into his walkie (dry).
New in this part: the red door (draw_red_door / red_door_wall), the split cross-section of the two corridors
(split_bg + split_slab) and draw_palm. Continues straight from Part 3's cliffhanger (the wall moved, Max is gone,
Rex left on the carpet). The password idea is born ("What's my dinosaur's name?" — Rex); the Echo can't answer it.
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
TEXT = ["My little brother was trapped behind a wall. All I had was a toy walkie-talkie.",
        "I pressed my hands flat against it. Solid. Like it had always been there.",
        '"Max, don\'t move. Those things follow sound. Just whisper."',
        '"Okay... Leo, there\'s a red door over here."',
        "I told him to stay put. I'd find a way around.",
        "Then the radio clicked on. And I heard my own voice.",
        '"Max, it\'s me. Open the red door. I\'m right behind it."',
        "My thumb wasn't even on the button.",
        '"Max, that\'s not me! Don\'t touch that door!"',
        '"Which one of you is the real Leo?"',
        "Same voice. Same words. He had no way to tell.",
        "Then I looked down at Rex. Max dropped him when the wall moved.",
        '"Max. Ask me something only the real me would know."',
        '"What\'s my dinosaur\'s name?"',
        '"Rex. His name is Rex. I\'ve got him right here."',
        "The other voice didn't answer. Just static.",
        '"Leo... then who\'s knocking on the red door?"']
RADIO_LINES = (3, 6, 9, 13, 16)
LEO_LINES = (2, 8, 12, 14)
EP = Episode(TEXT, DURS, gaps={0: 0.15, 1: 0.2, 2: 0.15, 3: 0.2, 4: 0.25, 5: 0.3, 6: 0.25, 7: 0.15, 8: 0.2,
                               9: 0.3, 10: 0.2, 11: 0.2, 12: 0.2, 13: 0.3, 14: 0.35, 15: 0.4})
S, DURS, END, DUR = EP.S, EP.durs, EP.end, EP.dur
cine = Cine()
WARM_RIM = ('#FFF6C8', 0.4, 6, -4)
RED_RIM = ('#FF8A70', 0.4, -6, -4)
KNOCKS = (0.55, 1.15, 1.75)        # knocks on the red door, s into line 16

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

def static_noise(ctx, t, amt):
    if amt <= 0:
        return
    rng = np.random.default_rng(int(t * 30))
    for _ in range(int(160 * amt)):
        setc(ctx, '#FFFFFF' if rng.random() < 0.5 else '#000000', 0.1 * amt)
        ctx.rectangle(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(2, 16), 2); ctx.fill()

def knock_amt(lt):
    return max([math.exp(-max(0.0, lt - k) * 9) * (lt >= k) for k in KNOCKS] + [0.0])

def kid_front(c, x, fy, s, look, t, pose, walkie=None, rex=None, led=0.0):
    """front-facing kid; walkie='r' or 'l' puts the walkie in that hand, rex='l'/'r'/'both' puts Rex there.
    hands are redrawn on top of the props so the fingers wrap them."""
    draw_character(c, x, fy, s, look, pose, facing=0)
    hl, hr = front_hands(x, fy, s, pose)
    skin = LOOKS[look]['skin']
    if rex == 'both':
        mx, my = (hl[0] + hr[0]) / 2, (hl[1] + hr[1]) / 2
        draw_rex(c, mx + 6 * s, my - 8 * s, 0.95 * s, rot=-0.1)
    elif rex in ('l', 'r'):
        h = hl if rex == 'l' else hr
        draw_rex(c, h[0] + 10 * s, h[1] - 30 * s, 0.85 * s, rot=-0.15)
    if walkie in ('l', 'r'):
        h = hr if walkie == 'r' else hl
        draw_walkie(c, h[0] + 4 * s, h[1] + 4 * s, 0.8 * s, led=led, rot=-0.22 if walkie == 'r' else 0.22)
    elif walkie == 'both':
        mx, my = (hl[0] + hr[0]) / 2, (hl[1] + hr[1]) / 2
        draw_walkie(c, mx + 24 * s, my + 44 * s, 0.8 * s, led=led, rot=0.22)
    setc(c, skin)
    if rex or walkie:
        for h in (hl, hr):
            circle(c, h[0], h[1], 17 * s); c.fill()

# poses (front view): right hand at the mouth with the walkie, left hand at the chest
MOUTH_R = dict(arm_f=0.3, elbow_f=-2.7)
CHEST_L = dict(arm_b=-0.35, elbow_b=-1.55)
CHEST_R = dict(arm_f=-0.35, elbow_f=-1.55)

def leo_side_walkie(c, x, fy, s, t, extra=None, led=0.0):
    """Leo side-on (facing right), walkie raised to his mouth in the front hand."""
    p = default_pose(); p.update(arm_f=0.9, elbow_f=1.9, look=(1, 0.0), brow=0.9, blink=blink_at(t, 1))
    p.update(extra or {})
    pts = draw_character(c, x, fy, s, 'leo_b', p, facing=1)
    hx, hy = pts['hand_f']
    draw_walkie(c, hx + 2 * s, hy + 8 * s, 0.9 * s, led=led, rot=-0.15)
    setc(c, LOOKS['leo_b']['skin']); circle(c, hx, hy, 17 * s); c.fill()
    return pts

def split_shot(ctx, t, z, cy, leo_talk=0.0, max_talk=0.0, led_l=0.0, led_r=0.0, dark_r=0.35, palm=True):
    """the hook / recap layout: Leo left with a palm on the wall, Max right by the red door, both with walkies"""
    def bg(b, t):
        camera(b, z, 540, cy)
        split_bg(b, t, off_l=40, off_r=310, dark_r=dark_r)
        setc(b, '#000000', 0.12); b.rectangle(0, 0, W, H); b.fill()
    def fg(c, t):
        camera(c, z, 540, cy)
        p = default_pose(); p.update(look=(1, -0.05), brow=1.0, blink=blink_at(t, 1), mouth=talk_at(t, leo_talk > 0),
                                     arm_f=1.45 if palm else 0.9, elbow_f=0.05 if palm else 1.9,
                                     arm_b=0.9 if palm else 0.05, elbow_b=1.9 if palm else 0.12, lean=0.05)
        lp = draw_character(c, 330, 1800, 1.12, 'leo_b', p, facing=1)
        hw = lp['hand_b'] if palm else lp['hand_f']
        draw_walkie(c, hw[0], hw[1] + 6, 0.85, led=led_l, rot=-0.1)
        setc(c, LOOKS['leo_b']['skin']); circle(c, hw[0], hw[1], 19); c.fill()
        q = default_pose(); q.update(look=(1, -0.1), brow=0.9, blink=blink_at(t, 3), mouth=talk_at(t, max_talk > 0),
                                     arm_f=0.9, elbow_f=1.9, arm_b=0.85, elbow_b=1.8)
        mp = draw_character(c, 760, 1800, 0.85, 'max', q, facing=-1)
        hf = mp['hand_f']; draw_walkie(c, hf[0], hf[1] + 6, 0.7, led=led_r, rot=0.12)
        setc(c, LOOKS['max']['skin']); circle(c, hf[0], hf[1], 15); c.fill()
        split_slab(c)
    cine.frame(ctx, t, bg, fg, blur=2, rim=WARM_RIM, shade=False, dust=0.25, vig=0.7)

# ---------------------------------------------------------------- scenes
def sc_hook(ctx, t):
    """cross-section: Leo on one side of a thick wall, palm on it; Max on the other, by a red door. Slow push in."""
    lt = t - S[0]
    z = 1.12 - 0.08 * ease(prog(lt, 0, DURS[0] + 0.15))
    split_shot(ctx, t, z, 990, led_l=1.0 if (t * 2) % 1 < 0.6 else 0.0, led_r=1.0 if (t * 2 + 0.5) % 1 < 0.6 else 0.0)
    flash(ctx, lt, 0.6, 0.3, '#000000')

def sc_press(ctx, t):
    """frontal wall, two hands pressed flat on it, pushing; Rex lies tipped over at the foot of the wall"""
    lt = t - S[1]
    press = 0.5 + 0.5 * math.sin(lt * 3.2) if lt > 1.2 else ease(prog(lt, 0, 0.5))
    def bg(b, t):
        z = 1.2 + 0.06 * ease(prog(lt, 0, DURS[1]))
        camera(b, z, 540, 1000)
        backrooms_wall(b, t, stain=True)
        setc(b, '#000000', 0.3); ellipse(b, 890, 1610, 150, 18); b.fill()
        draw_rex(b, 890, 1555, 1.2, rot=math.pi - 0.15)
    def fg(c, t):
        camera(c, 1.0, 540, 960)
        draw_palm(c, 330 + 4 * press, 860, 1.25, flip=-1, press=press)
        draw_palm(c, 700 - 4 * press, 820, 1.25, flip=1, press=press)
    cine.frame(ctx, t, bg, fg, blur=3, rim=WARM_RIM, dust=0.25, vig=0.7)

def sc_whisper(ctx, t):
    """close on Leo, walkie at his mouth, whispering, eyes flicking up to the ceiling"""
    lt = t - S[2]
    up = 0.5 + 0.5 * math.sin(lt * 1.6)
    def bg(b, t):
        camera(b, 1.4, 540, 700)
        backrooms_hall(b, t, lifted=[(0.75, 1.8, 0.5 + 0.4 * math.sin(lt * 4))])
    def fg(c, t):
        camera(c, 1.0, 540, 1000)
        p = default_pose(); p.update(MOUTH_R); p.update(look=(0.2, lerp(-0.1, -0.5, up)), brow=1.0, blink=blink_at(t, 2),
                                                         mouth=0.35 * talk_at(t, lt < DURS[2] - 0.2))
        kid_front(c, 540, 2300, 2.4, 'leo_b', t, p, walkie='r', led=1.0)
    cine.frame(ctx, t, bg, fg, blur=6, rim=WARM_RIM, dust=0.25, vig=0.75)

def sc_max_door(ctx, t):
    """Max on the other side, alone in a dim dead-end, clutching his walkie; a red door behind him"""
    lt = t - S[3]
    def bg(b, t):
        camera(b, 1.15 + 0.05 * ease(prog(lt, 0, DURS[3])), 540, 1000)
        red_door_wall(b, t, dark=0.42)
    def fg(c, t):
        camera(c, 1.0, 540, 1000)
        p = default_pose(); p.update(CHEST_L); p.update(CHEST_R); p.update(look=(-0.3, -0.2), brow=0.8, blink=blink_at(t, 3),
                                                                          mouth=talk_at(t, lt < DURS[3] - 0.2))
        kid_front(c, 540, 2150, 2.0, 'max', t, p, walkie='both', led=1.0)
    cine.frame(ctx, t, bg, fg, blur=5, rim=RED_RIM, dust=0.2, vig=0.75)
    static_noise(ctx, t, 0.25)

def sc_walk(ctx, t):
    """side tracking shot: Leo alone, walkie in one hand, Rex tucked under the other arm"""
    lt = t - S[4]
    def bg(b, t):
        scroll_wall(b, t, off=900 + t * 120)
    def fg(c, t):
        camera(c, 1.0, 540, 1100)
        p = walk_pose(t * 3.4); p.update(look=(1, 0.0), brow=0.9, blink=blink_at(t, 1), arm_b=-0.4, elbow_b=-1.3,
                                         arm_f=0.9, elbow_f=0.9, lean=0.06)
        lp = draw_character(c, 540, 1800, 1.35, 'leo_b', p, facing=1)
        hb = lp['hand_b']; draw_rex(c, hb[0] - 8, hb[1] - 18, 0.8, rot=0.35)
        hf = lp['hand_f']; draw_walkie(c, hf[0], hf[1] + 8, 0.9, led=0.0, rot=0.2)
        setc(c, LOOKS['leo_b']['skin']); circle(c, hf[0], hf[1], 22); c.fill()
    cine.frame(ctx, t, bg, fg, blur=3, rim=WARM_RIM, dust=0.25, vig=0.6)
    darken(ctx, 0.08)

def sc_click(ctx, t):
    """Leo's walkie, dead quiet... the LED snaps on by itself, static, then the voice waves start"""
    lt = t - S[5]
    on = lt > 1.0
    talk = 1.0 if lt > 2.6 else 0.0
    walkie_close(ctx, t, talk=talk, led=1.0 if on else 0.0, where='backrooms', static=(0.5 if on else 0.0) + 0.2 * talk,
                 shake=0.3)
    flash(ctx, lt - 1.0, 0.3, 0.1, '#FF3B30')
    red_pulse(ctx, t, 0.08 * talk, 1.0)

def sc_fake(ctx, t):
    """Max's side: his walkie talking in Leo's voice; he lowers it and turns his head toward the red door"""
    lt = t - S[6]
    turn = ease(prog(lt, 1.6, 2.6))
    def bg(b, t):
        camera(b, 1.3, lerp(540, 520, turn), 1000)
        red_door_wall(b, t, dark=0.38)
    def fg(c, t):
        camera(c, 1.0 + 0.04 * ease(prog(lt, 0, DURS[6])), 540, 1000)
        p = default_pose(); p.update(CHEST_L); p.update(CHEST_R)
        p.update(look=(lerp(0.1, -1.0, turn), lerp(0.1, -0.3, turn)), brow=lerp(0.3, -0.2, turn), blink=blink_at(t, 3))
        kid_front(c, 600, 2220, 2.2, 'max', t, p, walkie='both', led=1.0)
    cine.frame(ctx, t, bg, fg, blur=6, rim=RED_RIM, dust=0.2, vig=0.75)
    static_noise(ctx, t, 0.2)

def sc_thumb(ctx, t):
    """tight on Leo's walkie: the TALK button untouched, the LED burning, the speaker still talking"""
    lt = t - S[7]
    def bg(b, t):
        camera(b, 1.7 + 0.12 * ease(prog(lt, 0, DURS[7])), 560, 1180)
        walkie_close(b, t, talk=1.0 if lt < 1.6 else 0.0, led=1.0, where='backrooms', static=0.3, shake=0.5)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.1, vig=0.8)
    red_pulse(ctx, t, 0.15, 1.6)

def sc_shout(ctx, t):
    """Leo shouting into the walkie, the camera shaking"""
    lt = t - S[8]
    ox, oy = shake_offset(t, 10)
    def bg(b, t):
        camera(b, 1.4, 540, 700)
        backrooms_hall(b, t, flicker=0.3)
    def fg(c, t):
        camera(c, 1.04, 540 + ox, 1000 + oy)
        p = default_pose(); p.update(MOUTH_R); p.update(look=(0, 0.1), brow=1.0, blink=0.0, mouth=0.4 + 0.5 * talk_at(t, lt < DURS[8] - 0.1))
        kid_front(c, 540, 2300, 2.4, 'leo_b', t, p, walkie='r', led=1.0)
    cine.frame(ctx, t, bg, fg, blur=6, rim=WARM_RIM, dust=0.25, vig=0.75)
    red_pulse(ctx, t, 0.2, 2.0)

def sc_which(ctx, t):
    """Max close, scared, holding the walkie up: 'Which one of you is the real Leo?'"""
    lt = t - S[9]
    def bg(b, t):
        camera(b, 1.5, 560, 980)
        red_door_wall(b, t, dark=0.45)
    def fg(c, t):
        camera(c, 1.0, 540, 1000)
        p = default_pose(); p.update(CHEST_L); p.update(MOUTH_R)
        p.update(look=(0.0, 0.25), brow=1.0, blink=blink_at(t, 3), mouth=talk_at(t, lt < DURS[9] - 0.2))
        kid_front(c, 540, 2420, 2.5, 'max', t, p, walkie='r', led=1.0)
    cine.frame(ctx, t, bg, fg, blur=6, rim=RED_RIM, dust=0.2, vig=0.8)
    static_noise(ctx, t, 0.2)

def sc_same(ctx, t):
    """back to the cross-section, darker, pulling out: two walkies, one wall, the red door"""
    lt = t - S[10]
    z = 1.0 + 0.12 * (1 - ease(prog(lt, 0, DURS[10] + 0.2)))
    blink_ = 1.0 if (t * 2.5) % 1 < 0.5 else 0.0
    split_shot(ctx, t, z, 960, led_l=blink_, led_r=blink_, dark_r=0.5, palm=False)
    darken(ctx, 0.12)

def sc_rex(ctx, t):
    """close on Leo looking down at Rex in his hands"""
    lt = t - S[11]
    def bg(b, t):
        camera(b, 1.4, 540, 700)
        backrooms_hall(b, t)
    def fg(c, t):
        camera(c, 1.0 + 0.05 * ease(prog(lt, 0, DURS[11])), 540, 1050)
        p = default_pose(); p.update(CHEST_L); p.update(CHEST_R)
        p.update(look=(0.0, 0.9), brow=lerp(0.9, 0.3, ease(prog(lt, 1.5, 3.0))), blink=blink_at(t, 2), tilt=0.05)
        kid_front(c, 540, 2350, 2.3, 'leo_b', t, p, rex='both')
    cine.frame(ctx, t, bg, fg, blur=6, rim=WARM_RIM, dust=0.2, vig=0.75)

def sc_ask(ctx, t):
    """side close: Leo lifts the walkie to his mouth, steady now"""
    lt = t - S[12]
    def bg(b, t):
        scroll_wall(b, t, off=1400)
        setc(b, '#0B0904', 0.2); b.rectangle(0, 0, W, H); b.fill()
    def fg(c, t):
        camera(c, 1.0 + 0.04 * ease(prog(lt, 0, DURS[12])), 540, 1000)
        leo_side_walkie(c, 420, 2000, 2.1, t, dict(mouth=0.35 * talk_at(t, lt < DURS[12] - 0.2), brow=0.5), led=1.0)
    cine.frame(ctx, t, bg, fg, blur=5, rim=WARM_RIM, dust=0.2, vig=0.7)

def sc_question(ctx, t):
    """the walkie: Max's small voice asking the question"""
    lt = t - S[13]
    def bg(b, t):
        camera(b, 1.1, 540, 1000)
        walkie_close(b, t, talk=1.0 if lt < DURS[13] - 0.1 else 0.0, led=1.0, where='backrooms', static=0.3, shake=0.25)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.1, vig=0.75)

def sc_answer(ctx, t):
    """Leo front: Rex held up in one hand, walkie at his mouth in the other"""
    lt = t - S[14]
    def bg(b, t):
        camera(b, 1.4, 540, 700)
        backrooms_hall(b, t)
    def fg(c, t):
        camera(c, 1.0, 540, 1000)
        p = default_pose(); p.update(MOUTH_R); p.update(arm_b=0.5, elbow_b=1.9)
        p.update(look=(0.0, 0.0), brow=0.4, blink=blink_at(t, 1), mouth=0.4 * talk_at(t, lt < DURS[14] - 0.2))
        kid_front(c, 540, 2300, 2.4, 'leo_b', t, p, walkie='r', rex='l', led=1.0)
    cine.frame(ctx, t, bg, fg, blur=6, rim=WARM_RIM, dust=0.2, vig=0.75)

def sc_static(ctx, t):
    """Max's side, wide: Max small in front of the red door, the walkie hissing; slow push toward the door"""
    lt = t - S[15]
    k = ease(prog(lt, 0, DURS[15] + 0.4))
    def bg(b, t):
        camera(b, 1.0 + 0.15 * k, 540, 960)
        red_door_wall(b, t, dark=0.45)
    def fg(c, t):
        camera(c, 1.0 + 0.1 * k, 540, 1100)
        p = default_pose(); p.update(arm_f=-0.3, elbow_f=-1.6)
        draw_character(c, 540, 1960, 0.95, 'max_sil', p, facing=0)
    cine.frame(ctx, t, bg, fg, blur=2, rim=RED_RIM, shade=False, dust=0.2, vig=0.75)
    static_noise(ctx, t, 0.45)

def sc_knock(ctx, t):
    """the red door rattling with each knock; two impossibly thin shadows in the light under it"""
    lt = t - S[16]
    kn = knock_amt(lt)
    feet = ease(prog(lt, 0.2, 0.5))
    def bg(b, t):
        camera(b, 1.35 + 0.15 * ease(prog(lt, 0, DURS[16] + 0.2)), 540, 1150)
        red_door_wall(b, t, knock=kn, dark=0.45, feet=[0.4, 0.58] if feet > 0.5 else None, light_under=1.0)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.2, vig=0.8)
    for k in KNOCKS:
        flash(ctx, lt - k, 0.18, 0.08, '#000000')
    red_pulse(ctx, t, 0.1 + 0.15 * ease(prog(lt, 1.0, DURS[16])), 1.4)
    if lt > DURS[16] - 0.1:
        darken(ctx, 0.9)

def sc_end(ctx, t):
    end_card(ctx, EP, t, 'PART 5?', 'BACKROOMS')

TIMELINE = [
    (0, S[1], sc_hook, 1640),
    (S[1], S[2], sc_press, 1500),
    (S[2], S[3], sc_whisper, 1720),
    (S[3], S[4], sc_max_door, 1720),
    (S[4], S[5], sc_walk, 520),
    (S[5], S[6], sc_click, 1700),
    (S[6], S[7], sc_fake, 1720),
    (S[7], S[8], sc_thumb, 1700),
    (S[8], S[9], sc_shout, 1720),
    (S[9], S[10], sc_which, 1720),
    (S[10], S[11], sc_same, 1640),
    (S[11], S[12], sc_rex, 1720),
    (S[12], S[13], sc_ask, 1720),
    (S[13], S[14], sc_question, 1700),
    (S[14], S[15], sc_answer, 1720),
    (S[15], S[16], sc_static, 1500),
    (S[16], END + 0.0001, sc_knock, 1700),
    (END, DUR + 1, sc_end, None),
]

# ---------------------------------------------------------------- audio
def detuned_double(x, ratio=1.012, delay=0.028, g=0.55):
    """the Echo's copy of a voice: the same take plus a copy a hair sharper and late, so it is almost right"""
    n = len(x)
    idx = np.arange(int(n / ratio)) * ratio
    y = np.interp(idx, np.arange(n), x)
    out = np.concatenate([x, np.zeros(int(0.1 * SR))])
    d = int(delay * SR)
    out[d:d + len(y)] += y * g
    return out * 0.8

def voice_track():
    voice = np.zeros(int(DUR * SR) + SR * 2)
    for i in range(len(DURS)):
        x = load_audio(HERE / 'vo' / f'l{i:02d}.mp3')
        if i == 6:
            x = radio_filter(detuned_double(x)) * 1.25
        elif i in RADIO_LINES:
            x = radio_filter(x) * 1.3
        if i == 2:
            x = x * 0.9
        j = int(S[i] * SR); voice[j:j + len(x)] += x[:len(voice) - j]
    return voice[:int(DUR * SR) + SR]

def build_sfx():
    tr = Track(DUR)
    rng = np.random.default_rng(14)
    def hum(t0, d, g=0.05, f=120):
        t = tr.t(d)
        s = (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * 2 * f * t) + 0.12 * np.sign(np.sin(2 * np.pi * 3 * f * t)))
        env = np.minimum(1, t / 0.4) * np.minimum(1, (d - t) / 0.3)
        tr.add(t0, s * env * (0.85 + 0.15 * np.sin(2 * np.pi * 0.3 * t)), g)
    def static(t0, d, g=0.05):
        t = tr.t(d)
        tr.add(t0, rng.standard_normal(len(t)) * (0.6 + 0.4 * (np.sin(2 * np.pi * 3 * t) > 0)), g)
    def squelch(t0, g=0.25):
        """walkie-talkie key-up: a click and a short burst of hiss"""
        t = tr.t(0.18)
        tr.add(t0, np.sin(2 * np.pi * 1400 * t) * np.exp(-t * 120) + rng.standard_normal(len(t)) * np.exp(-t * 25) * 0.6, g)
    def thud(t0, g=0.35):
        """palms slapping flat on drywall"""
        t = tr.t(0.3)
        tr.add(t0, np.sin(2 * np.pi * 85 * t) * np.exp(-t * 22) + tr.lowpass(rng.standard_normal(len(t)), 5) * np.exp(-t * 40), g)
    tr.drone(0, END, 0.06)
    tr.stinger(0.05, 0.8)
    hum(0, END, 0.03)
    tr.heartbeat(0.2, S[2], bpm=80, gain=0.3)
    thud(S[1] + 0.15, 0.45); thud(S[1] + 1.4, 0.3); thud(S[1] + 3.3, 0.3)
    for i in RADIO_LINES:
        squelch(S[i] - 0.12, 0.22)
        static(S[i] - 0.1, DURS[i] + 0.2, 0.025)
    squelch(S[5] + 1.0, 0.35); static(S[5] + 1.0, S[6] - S[5] - 1.0, 0.04)    # the radio keys up by itself
    tr.stinger(S[5] + 2.6, 0.55)
    tr.steps(S[4] + 0.1, DURS[4], every=0.42, gain=0.08)
    tr.heartbeat(S[6], S[11] - S[6], bpm=115, gain=0.45)
    tr.stinger(S[7] + 0.05, 0.5)
    tr.stinger(S[8] + 0.02, 0.6)
    tr.heartbeat(S[11], S[15] - S[11], bpm=90, gain=0.3)
    static(S[15], DURS[15] + 0.4, 0.07)
    tr.heartbeat(S[15], END - S[15], bpm=130, gain=0.5)
    for k in KNOCKS:
        tr.knock(S[16] + k, 0.75)
    tr.stinger(S[16] + KNOCKS[-1] + 0.1, 0.7)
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
