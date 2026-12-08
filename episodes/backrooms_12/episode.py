"""Backrooms — Part 12: "It Copies Handwriting Too" (cinematic 2.5D).

Usage (from the repo root, after tools/setup.sh):
  python3 episodes/backrooms_12/episode.py stills      # QA frames -> out/stills
  python3 episodes/backrooms_12/episode.py video       # full render + audio mix -> out/final.mp4

Narrator: Leo (12), first person, voice Callum. Line 0 is the one-sentence recap for new viewers (channel rule).
Picks up right after Part 11 (Max in the Copy House, a very tall silhouette in the kitchen doorway, fake 'sweetie').
Part 12 (sets up the final, Part 13): Max hides behind the couch; Leo tells him over the walkie not to talk -- when
Leo finds him, only the squeeze code. Leo follows the static through the dark. New chalk on the wall in the tape
boy's handwriting: IT COPIES HANDWRITING TOO -- so ONLY ONE GOES HOME (Part 10) was written by the Echo: a lie.
The house is standing in the corridor; Leo opens the front door, Max runs to him and grabs his hand. Leo squeezes
three times (the Echo knew that part), Max squeezes back twice (it had never heard his answer): it's really him.
Cliffhanger: right behind them it speaks with Leo's and Max's voices at once: "Only one goes home."
Line 13 = Callum take (Leo's voice) + vo/l13_max.mp3 (same take, rubberband pitch=1.5 formant=shifted) mixed together.
Reuses Part 11's house pieces (home_room parts, kid_walkie, leo_dark, copy_house, memory_tint) and Part 10's door.
New pieces in this file: home_room2 (behind-the-couch hook), max_peek (Max hiding behind the couch back), dark_hall
(flashlight POV down a dead corridor with the walkie in hand), chalk_spot (flashlight on chalk rows), siding_door
(the copy house's front door, frontal, opening), hands_close (squeeze close-up with whose hand squeezes), pair_home
(the brothers face to face holding hands in the living room), echo_doorway.
"""
import json, math, sys, random, importlib.util
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'engine'))
import numpy as np
import cairo
from engine import *
from back_sets import *
from back_sets import XL, XR, YF, YC, ZN, ZF, LIGHTS_Z
from engine import _darken
from cine import Episode, Cine, end_card, vignette, render_stills, render_video, load_audio, mix_audio, mux, radio_filter
from sfx import Track, SR

def _load(name, folder):
    spec = importlib.util.spec_from_file_location(name, HERE.parent / folder / 'episode.py')
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
P10 = _load('backrooms_10_ep', 'backrooms_10')
P11 = _load('backrooms_11_ep', 'backrooms_11')
draw_front_door, door_wall, dark_mask, tears = P10.draw_front_door, P10.door_wall, P10.dark_mask, P10.tears
flash, darken, shade_layer, squeeze = P10.flash, P10.darken, P10.shade_layer, P10.squeeze
KITCHEN_DOOR, kitchen_glow, couch_front, kid_walkie = P11.KITCHEN_DOOR, P11.kitchen_glow, P11.couch_front, P11.kid_walkie
leo_dark, copy_house, memory_tint, tv_light = P11.leo_dark, P11.copy_house, P11.memory_tint, P11.tv_light
sitting_kid = P11.sitting_kid

OUT = HERE / 'out'
DURS = json.load(open(HERE / 'vo' / 'durs.json'))
TEXT = ["My little brother is stuck in a fake copy of our house, with the thing that copies our voices.",
        "Max was hiding behind the couch. I whispered into the walkie.",
        '"Don\'t talk. It hears everything. When I find you, just use the squeeze code."',
        "I followed the static through the dark. Louder meant closer.",
        "Then my flashlight found more chalk. The handwriting of the boy from the old tape.",
        "IT COPIES HANDWRITING TOO.",
        "My stomach turned. Only one goes home... It wrote that. It was a lie.",
        "Then the static roared. Our house was standing in the hallway.",
        "I opened the front door. Max ran out from behind the couch and grabbed my hand.",
        "I squeezed. Once. Twice. Three times.",
        "It knew my three. But it had never heard his answer.",
        "Max squeezed back. Once. Twice. It was really him.",
        "Then, right behind us, it spoke. With my voice and his, at the same time.",
        '"Only one goes home."']
EP = Episode(TEXT, DURS, gaps={0: 0.2, 1: 0.15, 2: 0.2, 3: 0.15, 4: 0.15, 5: 1.5, 6: 0.25, 7: 0.2, 8: 0.15, 9: 0.25,
                               10: 0.2, 11: 0.25, 12: 0.15})
S, DURS, END, DUR = EP.S, EP.durs, EP.end, EP.dur
cine = Cine()
YEL_RIM = ('#FFF2B0', 0.35, -5, -4)
WARM_RIM = ('#FFC77A', 0.45, 6, -3)
RED_RIM = ('#FF5A4A', 0.35, 5, -3)
CUT0 = 2.7                          # line 0: copy house -> living room with the thing in the doorway
CUT1 = 2.5                          # line 1: Max behind the couch -> Leo whispering
CUT2 = 3.3                          # line 2: Leo -> Max's walkie
CUT4 = 2.9                          # line 4: old chalk -> sweep to the new chalk
CUT6A, CUT6B = 2.1, 5.55            # line 6: Leo's face -> memory of the door -> "It was a lie."
CUT7 = 1.7                          # line 7: walkie roaring -> the house in the corridor
CUT8 = 1.75                         # line 8: front door -> Max runs
SQ_L = (1.55, 2.65, 3.7)            # line 9: Leo's squeezes (s, from silence detection)
CUT10 = 1.95                        # line 10: memory of the fake squeeze -> Max's face
SQ_M = (2.02, 3.1)                  # line 11: Max's two squeezes (s)
CUT11 = 4.1                         # line 11: hands -> relief two-shot
CUT12 = 3.35                        # line 12: two-shot -> the thing in the doorway, closer

def u_of(i, t, extra=0.0):
    return t - S[i], DURS[i] + extra

# ---------------------------------------------------------------- the copy house living room
def home_room2(ctx, t, behind=None, over=None, echo=None, lamp=1.0, tv=0.0):
    """Part 11's living room + kitchen doorway, with hooks: behind(ctx) draws between the wall and the couch (Max
    hiding), over(ctx) draws right after the couch (his fingers on the couch back). echo(ctx) draws in the doorway."""
    living_room(ctx, t, couch=False)
    x, y, w, h = KITCHEN_DOOR
    setc(ctx, '#EDE4D3'); ctx.rectangle(x - 18, y - 18, w + 36, h + 18); ctx.fill()
    setc(ctx, '#000000', 0.18); ctx.rectangle(x - 18, y - 18, 6, h + 18); ctx.fill()
    kitchen_glow(ctx, x, y, w, h, t)
    g = cairo.LinearGradient(x, 0, x + w * 0.4, 0)
    g.add_color_stop_rgba(0, 0, 0, 0, 0.25); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    ctx.rectangle(x, y, w, h); ctx.set_source(g); ctx.fill()
    if echo:
        ctx.save(); ctx.rectangle(x, y, w, h); ctx.clip(); echo(ctx); ctx.restore()
    g = cairo.RadialGradient(x + w / 2, y + h, 10, x + w / 2, y + h, 420)
    g.add_color_stop_rgba(0, 1, 0.88, 0.62, 0.3); g.add_color_stop_rgba(1, 1, 0.88, 0.62, 0)
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()
    if behind:
        behind(ctx)
    draw_couch(ctx)
    if over:
        over(ctx)
    if tv > 0:
        fl = 0.6 + 0.4 * math.sin(t * 9.0) * math.sin(t * 3.3 + 1)
        setc(ctx, '#5E8FE8', 0.08 * tv * fl); ctx.rectangle(0, 0, W, H); ctx.fill()
    if lamp < 1:
        setc(ctx, '#0A0704', 0.75 * (1 - lamp)); ctx.rectangle(0, 0, W, H); ctx.fill()

def echo_in_door(k, alpha=0.95, s=0.5, drop=(0.9, 1.15), tilt=0.0):
    """returns an echo(ctx) for home_room2: the very tall thing bent in the kitchen doorway"""
    x, y, w, hh = KITCHEN_DOOR
    def echo(c):
        fx, fy = x + w * 0.5, y + hh + 10
        c.push_group()
        c.save(); c.translate(fx, fy); c.rotate(tilt); c.translate(-fx, -fy)
        draw_echo(c, fx, fy, s, facing=0, head_drop=lerp(drop[0], drop[1], k), arm_sway=0.02, soft=True)
        c.restore()
        c.pop_group_to_source(); c.paint_with_alpha(alpha)
    return echo

MAX_PEEK = (600, 1236, 0.74)        # x, feet y, scale: head centre ~ y 901, just over the couch back (top y=930)

def max_peek(t, look=(0.6, -0.1), brow=1.6, blink=None):
    x, fy, s = MAX_PEEK
    def behind(c):
        p = default_pose(); p.update(arm_f=1.2, elbow_f=1.5, arm_b=1.2, elbow_b=1.5, look=look, brow=brow,
                                     blink=blink_at(t, 3) if blink is None else blink)
        draw_character(c, x, fy, s, 'max_w', p, facing=0)
        setc(c, '#000000', 0.25); ctx_rect = (x - 140, 930, 280, 30)
        c.rectangle(*ctx_rect); c.fill()
    def over(c):                                                                # fingers curled over the couch back
        sk = LOOKS['max_w']['skin']
        for hx in (x - 62, x + 62):
            for f in range(3):
                setc(c, _darken(sk, 0.85)); rrect(c, hx - 24 + f * 16, 918, 15, 34, 7); c.fill()
                setc(c, sk); rrect(c, hx - 23 + f * 16, 916, 13, 30, 6); c.fill()
    return behind, over

# ---------------------------------------------------------------- the dark corridor, flashlight + walkie
def dark_hall(ctx, t, lt, d, static=0.3, beam_x=540, push=(1.0, 1.25)):
    """POV down a corridor whose lights are dead; the flashlight beam wobbles ahead, the walkie glows in the left hand"""
    k = ease(prog(lt, 0, d))
    h = Hall()
    bob_x, bob_y = 14 * math.sin(lt * 5.2), 10 * abs(math.sin(lt * 5.2))
    def bg(b, t):
        camera(b, lerp(*push, k), 540 + bob_x * 0.4, 880 + bob_y * 0.4)
        backrooms_hall(b, t, hall=h)
        for lz in LIGHTS_Z:                                                     # every panel dead
            setc(b, '#6E6844'); h.quad(b, [(-0.3, YC, lz), (0.3, YC, lz), (0.3, YC, lz + 0.7), (-0.3, YC, lz + 0.7)]); b.fill()
        bx, by = beam_x + 40 * math.sin(lt * 1.7), 940 + 25 * math.sin(lt * 2.3)
        dark_mask(b, 0.9, [(bx, by, 80, 560)])
        glow(b, bx, by, 300, '#FFF6D8', 0.16)
    def fg(c, t):
        camera(c, 1.0, 540, 960, bob_x, bob_y)
        sk = LOOKS['leo_w']['skin']
        thick_line(c, (-160, H + 120), (230, 1660), 190, LOOKS['leo_w']['jacket'])         # left arm, walkie
        draw_walkie(c, 270, 1600, 3.6, led=1.0, rot=0.12)
        setc(c, _darken(sk, 0.85)); rrect(c, 172, 1500, 190, 150, 60); c.fill()
        setc(c, sk); rrect(c, 176, 1496, 182, 142, 58); c.fill()
        setc(c, _darken(sk, 0.82))
        for f in range(3):
            c.rectangle(196, 1530 + f * 34, 120, 5); c.fill()
        thick_line(c, (W + 160, H + 120), (850, 1690), 190, LOOKS['leo_w']['jacket'])      # right arm, flashlight
        draw_flashlight(c, 820, 1640, 3.2, rot=-1.85, on=True)
        setc(c, _darken(sk, 0.85)); rrect(c, 748, 1600, 150, 130, 54); c.fill()
        setc(c, sk); rrect(c, 752, 1596, 142, 122, 52); c.fill()
        shade_layer(c, 0.5, '#070503')
        c.save(); c.set_operator(cairo.OPERATOR_ATOP)
        on = (t * 2) % 1 < 0.7
        glow(c, 330, 1440, 300, '#FF4A3A', 0.45 if on else 0.2)
        c.restore()
    cine.frame(ctx, t, bg, fg, blur=2, rim=RED_RIM, dust=0.15, vig=0.92)
    if static > 0:
        rng = random.Random(int(t * 30))
        for _ in range(int(260 * static)):
            setc(ctx, '#FFFFFF' if rng.random() < 0.5 else '#000000', 0.10 * static)
            ctx.rectangle(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(2, 14), 2); ctx.fill()

# ---------------------------------------------------------------- chalk on the wall in the flashlight
NEW_CHALK = [("IT COPIES", 170, 900, 150, -0.04, 0.22, 21), ("HANDWRITING", 95, 1080, 150, 0.03, 0.25, 22),
             ("TOO.", 330, 1250, 150, -0.02, 0.2, 23)]
OLD_CHALK = [("DON'T ANSWER", 120, 420, 92, 0.05, 0.3, 3), ("THE VOICE", 260, 540, 92, -0.04, 0.3, 4)]

def chalk_rows(new_reveal=1.0, old=True):
    rows = []
    if old:
        rows += [(txt, x, y, sz, rot, mess, sd, 1.0, 0.5, 0.0) for (txt, x, y, sz, rot, mess, sd) in OLD_CHALK]
    rows += [(txt, x, y, sz, rot, mess, sd, new_reveal, 0.85, 0.0) for (txt, x, y, sz, rot, mess, sd) in NEW_CHALK]
    return rows

def chalk_spot(ctx, t, spot, cam=(1.0, 540, 960), new_reveal=1.0, a=0.9):
    def bg(b, t):
        camera(b, *cam)
        chalk_wall(b, t, chalk_rows(new_reveal), spot=(spot[0], spot[1], spot[2], spot[3], a))
        glow(b, spot[0], spot[1], spot[3] * 0.6, '#FFF6D8', 0.15)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.25, vig=0.85)

# ---------------------------------------------------------------- the copy house's front door, frontal
SDOOR = (330, 470, 420, 900)

def siding_door(ctx, t, open_=0.0, glow_in=0.6):
    x, y, w, h = SDOOR
    vgrad(ctx, 0, 0, W, H, '#E9E3D4', '#CFC5AE')                                       # white siding
    for yy in range(0, H, 64):
        setc(ctx, '#B9AF97', 0.55); ctx.rectangle(0, yy, W, 3); ctx.fill()
        setc(ctx, '#FFFFFF', 0.25); ctx.rectangle(0, yy + 4, W, 2); ctx.fill()
    setc(ctx, '#8C8370'); ctx.rectangle(0, y + h, W, H - y - h); ctx.fill()             # step / carpet below
    vgrad(ctx, 0, y + h + 30, W, H, '#B9A253', '#7E6A30')
    setc(ctx, '#5E5440'); ctx.rectangle(x - 60, y + h, w + 120, 34); ctx.fill()
    draw_front_door(ctx, x, y, w, h, t, open_=open_, home_light=glow_in)
    lp = (x + w + 70, y + 230)                                                          # porch lamp
    setc(ctx, '#2A2622'); rrect(ctx, lp[0] - 22, lp[1] - 40, 44, 80, 10); ctx.fill()
    glow(ctx, lp[0], lp[1], 180, '#FFD58A', 0.55)
    glow(ctx, 540, 60, 700, '#FFFBE0', 0.25)                                            # corridor light above

# ---------------------------------------------------------------- hands close-up
def hands_close(ctx, t, lt, d, sq_leo=0.0, sq_max=0.0, warm=False, push=(1.45, 1.53)):
    """Leo's wet hand (left) wrapped around Max's (right). sq_leo: Leo's fingers tighten; sq_max: Max's fingertips
    press back."""
    def bg(b, t):
        if warm:
            vgrad(b, 0, 0, W, H, '#8A6A44', '#3A2A18')
            glow(b, 300, 500, 700, '#FFD58A', 0.3)
        else:
            vgrad(b, 0, 0, W, H, '#5A4C20', '#241E0B')
            glow(b, 540, 600, 800, '#FFF3C0', 0.22)
    def fg(c, t):
        camera(c, lerp(*push, ease(prog(lt, 0, d))), 560, 1010)
        lk, mk = LOOKS['leo_w'], LOOKS['max_w']
        mx, my = 640, 1000
        thick_line(c, (W + 200, 1260), (mx + 90, my + 30), 120, mk['jacket'])
        setc(c, mk['jacket_dark']); ellipse(c, mx + 100, my + 32, 40, 62); c.fill()
        setc(c, mk['skin']); ellipse(c, mx, my, 78, 62 - 6 * sq_max); c.fill()
        lx, ly = 470, 995
        thick_line(c, (-300, 1300), (lx - 110, ly + 40), 150, lk['jacket'])
        setc(c, lk['jacket_dark']); ellipse(c, lx - 115, ly + 40, 46, 76); c.fill()
        setc(c, lk['skin']); ellipse(c, lx, ly, 105, 82 - 10 * sq_leo); c.fill()
        for j in range(4):
            fy = ly - 60 + j * 36
            L = 150 + 28 * sq_leo
            setc(c, _darken(lk['skin'], 0.82)); rrect(c, lx + 30, fy - 2 + 3 * sq_leo, L + 4, 34, 17); c.fill()
            setc(c, lk['skin']); rrect(c, lx + 30, fy + 3 * sq_leo, L, 30, 15); c.fill()
        setc(c, _darken(lk['skin'], 0.82)); ellipse(c, lx + 40, ly - 80 + 6 * sq_leo, 60, 26); c.fill()
        setc(c, lk['skin']); ellipse(c, lx + 40, ly - 82 + 6 * sq_leo, 56, 22); c.fill()
        for j in range(3):                                                    # Max's fingertips curl up over Leo's hand
            fx = mx - 70 - j * 40
            L = 70 + 26 * sq_max
            yy = ly + 52 - L * 0.2 - 30 * sq_max
            setc(c, _darken(mk['skin'], 0.85)); rrect(c, fx - 13, yy, 28, L + 4, 13); c.fill()
            setc(c, mk['skin']); rrect(c, fx - 12, yy, 25, L, 12); c.fill()
        shade_layer(c, 0.15, '#120E04')
        sq = max(sq_leo, sq_max)
        if sq > 0.05:
            c.save(); c.set_operator(cairo.OPERATOR_ATOP); glow(c, 560, 1000, 340, '#FFE7A0', 0.35 * sq); c.restore()
    cine.frame(ctx, t, bg, fg, blur=1, rim=WARM_RIM, dust=0.15, vig=0.85)

# ---------------------------------------------------------------- the brothers face to face, in the house
PAIR = dict(mx=210, lx=560, fy=2260, sm=1.45, sl=1.8)

def pair_home(c, t, max_smile=0.0, max_look=(1, -0.5), leo_look=(-1, 0.3), freeze=0.0, turn=0.0):
    """Max (left, facing right) and Leo (right, facing left) holding hands; turn 0..1 = both look over their shoulder
    toward the kitchen doorway behind them"""
    mx, lx, fy, sm, sl = PAIR['mx'], PAIR['lx'], PAIR['fy'], PAIR['sm'], PAIR['sl']
    pm = default_pose(); pm.update(arm_f=1.0, elbow_f=0.2, look=(lerp(max_look[0], 1, turn), lerp(max_look[1], -0.9, turn)),
                                   brow=lerp(0.6, 1.8, max(freeze, turn)), blink=0.0 if freeze > 0.5 else blink_at(t, 3))
    if max_smile:
        pm['smile'] = max_smile * (1 - freeze)
    mp = draw_character(c, mx, fy, sm, 'max_w', pm, facing=1)
    tears(c, mp['head'][0], mp['head'][1], sm, t, 0.6)
    pl = default_pose(); pl.update(arm_f=0.75, elbow_f=0.35, arm_b=0.1, look=(lerp(leo_look[0], 1, turn), lerp(leo_look[1], -0.6, turn)),
                                   brow=lerp(0.8, 1.8, max(freeze, turn)), tilt=-0.05,
                                   blink=0.0 if freeze > 0.5 else blink_at(t, 1))
    lp = draw_character(c, lx, fy + 10, sl, 'leo_w', pl, facing=-1)
    a_, b_ = mp['hand_f'], lp['hand_f']
    jx, jy = (a_[0] + b_[0]) / 2, (a_[1] + b_[1]) / 2
    thick_line(c, b_, (jx, jy), 24, LOOKS['leo_w']['skin'])
    thick_line(c, a_, (jx, jy), 18, LOOKS['max_w']['skin'])
    setc(c, LOOKS['leo_w']['skin']); circle(c, jx, jy, 19); c.fill()

# ---------------------------------------------------------------- scenes
def sc_recap(ctx, t):
    lt, d = u_of(0, t, 0.2)
    if lt < CUT0:
        k = ease(prog(lt, 0, CUT0))
        h = Hall(); Z = 4.2
        def bg(b, t):
            camera(b, lerp(1.0, 1.35, k), 540, lerp(860, 900, k))
            backrooms_hall(b, t, hall=h)
            b.push_group(); copy_house(b, t, h, Z); b.pop_group_to_source(); b.paint()
            for lz in LIGHTS_Z:
                if lz + 0.7 < Z:
                    setc(b, '#FFFDF0'); h.quad(b, [(-0.3, YC, lz), (0.3, YC, lz), (0.3, YC, lz + 0.7), (-0.3, YC, lz + 0.7)]); b.fill()
        cine.frame(ctx, t, bg, None, blur=1, dust=0.25, vig=0.8)
        return
    u = lt - CUT0
    k = ease(prog(u, 0, d - CUT0))
    def bg(b, t):
        camera(b, lerp(1.2, 1.35, k), lerp(620, 700, k), 980)
        home_room2(b, t, echo=echo_in_door(k), lamp=light_level(t, 0.06))
    cine.frame(ctx, t, bg, None, blur=2, dust=0.2, vig=0.8)
    flash(ctx, u, 0.4, 0.1, '#000000')

def sc_hide(ctx, t):
    lt, d = u_of(1, t, 0.15)
    if lt < CUT1:
        k = ease(prog(lt, 0, CUT1))
        behind, over = max_peek(t, look=(lerp(0.2, 0.8, ease(prog(lt, 0.4, 1.6))), -0.15), blink=0.0)
        def bg(b, t):
            camera(b, lerp(1.3, 1.45, k), 640, 980)
            home_room2(b, t, behind=behind, over=over, echo=echo_in_door(0.3 + 0.3 * k, alpha=0.9), lamp=0.85)
        cine.frame(ctx, t, bg, None, blur=1, dust=0.2, vig=0.82)
        return
    u = lt - CUT1
    leo_dark(ctx, t, u, d - CUT1, talk=u > 0.25, zoom=(1.0, 1.08), look_at=(0.3, -0.2))
    flash(ctx, u, 0.35, 0.08, '#000000')

def sc_dont_talk(ctx, t):
    lt, d = u_of(2, t, 0.2)
    if lt < CUT2:
        leo_dark(ctx, t, lt, CUT2, talk=lt < CUT2 - 0.1, zoom=(1.12, 1.22), brow=1.5, look_at=(0.0, -0.05))
        return
    u = lt - CUT2
    k = ease(prog(u, 0, d - CUT2))
    def bg(b, t):
        camera(b, lerp(1.05, 1.15, k), 560, 1000)
        walkie_close(b, t, talk=1.0 if u < d - CUT2 - 0.4 else 0.0, led=1.0, where='home', static=0.25, shake=0.1)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.1, vig=0.85)
    darken(ctx, 0.35)
    flash(ctx, u, 0.3, 0.08, '#000000')

def sc_follow(ctx, t):
    lt, d = u_of(3, t, 0.15)
    dark_hall(ctx, t, lt, d, static=lerp(0.15, 0.55, prog(lt, 0, d)), push=(1.0, 1.3))

def sc_chalk_find(ctx, t):
    lt, d = u_of(4, t, 0.15)
    if lt < CUT4:
        k = ease(prog(lt, 0, CUT4))
        sx, sy = lerp(640, 330, k), lerp(440, 500, k)
        chalk_spot(ctx, t, (sx, sy, 60, 330), cam=(lerp(1.5, 1.6, k), 420, 560), new_reveal=1.0)
        return
    u = lt - CUT4
    k = ease(prog(u, 0, d - CUT4))
    sx, sy = lerp(300, 520, k), lerp(880, 1060, k)
    chalk_spot(ctx, t, (sx, sy, 80, 380), cam=(lerp(1.35, 1.2, k), lerp(440, 520, k), lerp(920, 1060, k)))
    flash(ctx, u, 0.3, 0.08, '#000000')

def sc_chalk_read(ctx, t):
    lt, d = u_of(5, t, 1.5)
    k = ease(prog(lt, 0, d))
    chalk_spot(ctx, t, (560, 1080, 220, 640), cam=(lerp(1.08, 1.16, k), 540, 1070), a=0.86)
    flash(ctx, lt, 0.35, 0.1, '#000000')

def sc_lie(ctx, t):
    lt, d = u_of(6, t, 0.25)
    if lt < CUT6A:
        leo_dark(ctx, t, lt, CUT6A, zoom=(1.2, 1.32), brow=1.8, mouth_open=0.45, look_at=(0.0, 0.0), scared=1.0)
        return
    u = lt - CUT6A
    lie = lt >= CUT6B
    x, y, w, hh = P10.DOOR
    k = ease(prog(u, 0, d - CUT6A))
    sx, sy = shake_offset(t, 10 if lie else 0)
    def bg(b, t):
        camera(b, lerp(1.25, 1.55, k), 540, y + hh * 0.42, sx, sy)
        door_wall(b, t, dark=0.5, chalk=1.0, flicker=0.15 if lie else 0.0)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.3, vig=0.8)
    if not lie:
        memory_tint(ctx, ease(prog(u, 0, 0.3)))
        flash(ctx, u, 0.6, 0.12, '#FFFFFF')
    else:
        v = lt - CUT6B
        setc(ctx, '#7A0E08', 0.28 + 0.12 * math.sin(t * 40)); ctx.rectangle(0, 0, W, H); ctx.fill()
        flash(ctx, v, 0.5, 0.1, '#000000')

def sc_roar(ctx, t):
    lt, d = u_of(7, t, 0.2)
    if lt < CUT7:
        def bg(b, t):
            camera(b, lerp(1.1, 1.25, prog(lt, 0, CUT7)), 560, 1000)
            walkie_close(b, t, talk=0.0, led=1.0, where='backrooms', static=1.0, shake=0.9)
        cine.frame(ctx, t, bg, None, blur=1, dust=0.1, vig=0.9)
        darken(ctx, 0.55)
        glow(ctx, 660, 1040, 180, '#FF3B30', 0.35)
        return
    u = lt - CUT7
    k = ease(prog(u, 0, d - CUT7))
    h = Hall(); Z = 4.2
    def bg(b, t):
        camera(b, lerp(1.0, 1.7, k), 540, lerp(860, 940, k))
        backrooms_hall(b, t, hall=h, flicker=0.06)
        b.push_group(); copy_house(b, t, h, Z, max_in_window=False); b.pop_group_to_source(); b.paint()
        for lz in LIGHTS_Z:
            if lz + 0.7 < Z:
                setc(b, '#FFFDF0'); h.quad(b, [(-0.3, YC, lz), (0.3, YC, lz), (0.3, YC, lz + 0.7), (-0.3, YC, lz + 0.7)]); b.fill()
        darken(b, 0.18)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.25, vig=0.85)
    flash(ctx, u, 0.4, 0.1, '#000000')

def sc_door_open(ctx, t):
    lt, d = u_of(8, t, 0.15)
    if lt < CUT8:
        k = ease(prog(lt, 0.2, CUT8))
        def bg(b, t):
            camera(b, lerp(1.05, 1.25, ease(prog(lt, 0, CUT8))), 540, 920)
            siding_door(b, t, open_=k, glow_in=0.6 + 0.4 * k)
        cine.frame(ctx, t, bg, None, blur=1, dust=0.25, vig=0.8)
        return
    u = lt - CUT8
    D = d - CUT8
    run = ease(prog(u, 0.0, D * 0.85))
    def bg(b, t):
        camera(b, lerp(1.1, 1.2, run), 560, 1000)
        home_room2(b, t, lamp=0.95)
    def fg(c, t):
        camera(c, lerp(1.1, 1.2, run), 560, 1000)
        x = lerp(560, 400, run); fy = lerp(1420, 1760, run); s_ = lerp(0.62, 1.0, run)
        p = walk_pose(u * 11, run=True) if run < 0.97 else default_pose()
        p.update(look=(-1, -0.3), brow=1.2, blink=blink_at(t, 3))
        if run > 0.6:
            p.update(arm_f=lerp(0.4, 1.4, prog(run, 0.6, 1.0)), elbow_f=0.15)
        pts = draw_character(c, x, fy, s_, 'max_w', p, facing=-1)
        tears(c, pts['head'][0], pts['head'][1], s_, t, 0.6)
        reach = ease(prog(u, D * 0.55, D * 0.95))                            # Leo's hand reaching in from the left
        hx = lerp(-80, 210, reach)
        thick_line(c, (-200, 1560), (hx, 1430), 130, LOOKS['leo_w']['jacket'])
        setc(c, LOOKS['leo_w']['skin']); circle(c, hx + 40, 1425, 44); c.fill()
    cine.frame(ctx, t, bg, fg, blur=3, rim=WARM_RIM, dust=0.25, vig=0.75)
    flash(ctx, u, 0.35, 0.08, '#000000')

def sc_three(ctx, t):
    lt, d = u_of(9, t, 0.25)
    hands_close(ctx, t, lt, d, sq_leo=squeeze(lt, 1.0, SQ_L, w=0.12))
    flash(ctx, lt, 0.3, 0.08, '#000000')

def sc_knew(ctx, t):
    lt, d = u_of(10, t, 0.2)
    if lt < CUT10:
        hands_close(ctx, t, lt, CUT10, sq_leo=squeeze(lt, 1.0, (0.35, 0.85, 1.35), w=0.1), warm=True, push=(1.5, 1.6))
        memory_tint(ctx, 1.0)
        setc(ctx, '#0A0806', 0.25); ctx.rectangle(0, 0, W, H); ctx.fill()
        flash(ctx, lt, 0.6, 0.12, '#FFFFFF')
        return
    u = lt - CUT10
    k = ease(prog(u, 0, d - CUT10))
    def bg(b, t):
        camera(b, 1.6, 560, 980)
        home_room2(b, t, lamp=0.9)
    def fg(c, t):
        camera(c, lerp(1.04, 1.12, k), 540, 1000)
        p = P10.max_pose(t, look=(0.25, -0.3), brow=1.5)
        P10.front_kid(c, 560, 2380, 2.45, 'max_w', t, p, cry=True)
        shade_layer(c, 0.1, '#0B0904')
    cine.frame(ctx, t, bg, fg, blur=6, rim=WARM_RIM, dust=0.2, vig=0.8)
    flash(ctx, u, 0.35, 0.08, '#000000')

def sc_two(ctx, t):
    lt, d = u_of(11, t, 0.25)
    if lt < CUT11:
        hands_close(ctx, t, lt, CUT11, sq_max=squeeze(lt, 1.0, SQ_M, w=0.12), push=(1.5, 1.6))
        flash(ctx, lt, 0.3, 0.08, '#000000')
        return
    u = lt - CUT11
    k = ease(prog(u, 0, d - CUT11))
    def bg(b, t):
        camera(b, 1.15, 560, 1000)
        home_room2(b, t)
    def fg(c, t):
        camera(c, lerp(1.0, 1.05, k), 540, 1000)
        pair_home(c, t, max_smile=ease(prog(u, 0.2, 0.8)))
    cine.frame(ctx, t, bg, fg, blur=3, rim=WARM_RIM, dust=0.25, vig=0.75)
    flash(ctx, u, 0.4, 0.1, '#FFFFFF')

def sc_behind(ctx, t):
    lt, d = u_of(12, t, 0.15)
    if lt < CUT12:
        k = ease(prog(lt, 0, CUT12))
        appear = ease(prog(lt, 0.3, 2.2))
        fl = 0.12 if lt > 0.25 else 0.0
        def bg(b, t):
            camera(b, 1.15, 560, 1000)
            home_room2(b, t, echo=echo_in_door(0.4, alpha=0.95 * appear) if appear > 0 else None, lamp=light_level(t, fl))
        def fg(c, t):
            camera(c, lerp(1.05, 1.08, k), 540, 1000)
            pair_home(c, t, freeze=ease(prog(lt, 0.4, 0.9)))
            shade_layer(c, 0.1 if light_level(t, fl) > 0.5 else 0.6, '#0B0904')
        cine.frame(ctx, t, bg, fg, blur=3, rim=WARM_RIM, dust=0.2, vig=0.8)
        return
    u = lt - CUT12
    k = ease(prog(u, 0, d - CUT12))
    def bg(b, t):
        camera(b, lerp(1.6, 1.85, k), 780, 860)
        home_room2(b, t, echo=echo_in_door(0.5 + 0.4 * k, tilt=0.05 * k), lamp=light_level(t, 0.08))
    def fg(c, t):
        camera(c, 1.0, 540, 960)
        pl = default_pose(); pl.update(look=(1, -0.6), brow=1.8, blink=0.0, mouth=0.35)
        draw_character(c, 170, 2620, 2.4, 'leo_w', pl, facing=1)              # Leo, foreground left, staring at it
        shade_layer(c, 0.55, '#0B0904')
    cine.frame(ctx, t, bg, fg, blur=2, rim=WARM_RIM, dust=0.2, vig=0.85)
    flash(ctx, u, 0.35, 0.08, '#000000')

def sc_speaks(ctx, t):
    lt, d = u_of(13, t, 0.0)
    k = ease(prog(lt, 0, d))
    x, y, w, hh = KITCHEN_DOOR
    def bg(b, t):
        camera(b, lerp(2.0, 2.5, k), x + w / 2, lerp(700, 660, k))
        home_room2(b, t, echo=echo_in_door(1.0, drop=(1.0, 1.25), tilt=0.08), lamp=light_level(t, 0.2))
    cine.frame(ctx, t, bg, None, blur=1, dust=0.15, vig=0.9)
    if lt > d * 0.8:
        darken(ctx, ease(prog(lt, d * 0.8, d)))

def sc_end(ctx, t):
    end_card(ctx, EP, t, 'PART 13?', 'BACKROOMS')

TIMELINE = [
    (0, S[0] + CUT0, sc_recap, 1700),
    (S[0] + CUT0, S[1], sc_recap, 1700),
    (S[1], S[1] + CUT1, sc_hide, 1700),
    (S[1] + CUT1, S[2], sc_hide, 1720),
    (S[2], S[2] + CUT2, sc_dont_talk, 1720),
    (S[2] + CUT2, S[3], sc_dont_talk, 1700),
    (S[3], S[4], sc_follow, 1250),
    (S[4], S[5], sc_chalk_find, 1700),
    (S[5], S[6], sc_chalk_read, 1720),
    (S[6], S[6] + CUT6A, sc_lie, 1720),
    (S[6] + CUT6A, S[7], sc_lie, 1650),
    (S[7], S[7] + CUT7, sc_roar, 1720),
    (S[7] + CUT7, S[8], sc_roar, 1600),
    (S[8], S[8] + CUT8, sc_door_open, 1650),
    (S[8] + CUT8, S[9], sc_door_open, 520),
    (S[9], S[10], sc_three, 1500),
    (S[10], S[10] + CUT10, sc_knew, 1500),
    (S[10] + CUT10, S[11], sc_knew, 1720),
    (S[11], S[11] + CUT11, sc_two, 1500),
    (S[11] + CUT11, S[12], sc_two, 420),
    (S[12], S[12] + CUT12, sc_behind, 420),
    (S[12] + CUT12, S[13], sc_behind, 1800),
    (S[13], END + 0.0001, sc_speaks, 1700),
    (END, DUR + 1, sc_end, None),
]

# ---------------------------------------------------------------- audio
def room_echo(x, delays=(0.11, 0.23, 0.37), gains=(0.35, 0.22, 0.12)):
    out = np.concatenate([x, np.zeros(int(0.6 * SR))])
    for d, g in zip(delays, gains):
        j = int(d * SR); out[j:j + len(x)] += x * g
    return out

def lowpass(x, k):
    ker = np.ones(k) / k
    return np.convolve(x, ker, mode='same')

def voice_track():
    voice = np.zeros(int(DUR * SR) + SR * 2)
    def put(x, t0):
        j = int(t0 * SR); n = min(len(x), len(voice) - j); voice[j:j + n] += x[:n]
    for i in range(len(DURS)):
        x = load_audio(HERE / 'vo' / f'l{i:02d}.mp3')
        if i == 13:                                                            # Leo's voice and Max's voice at once
            m = load_audio(HERE / 'vo' / 'l13_max.mp3')
            n = max(len(x), len(m) + int(0.03 * SR))
            y = np.zeros(n); y[:len(x)] += x * 0.75
            j = int(0.03 * SR); y[j:j + len(m)] += m * 0.7
            y = lowpass(y, 3)
            x = room_echo(y, (0.09, 0.19, 0.31), (0.3, 0.18, 0.1)) * 0.95
        else:
            x = room_echo(x, (0.05, 0.11), (0.08, 0.04))
        put(x, S[i])
    return voice[:int(DUR * SR) + SR]

def build_sfx():
    tr = Track(DUR)
    rng = np.random.default_rng(42)
    def hum(t0, d, g=0.05, fade_in=0.2, fade_out=0.05):
        t = tr.t(d)
        tr.add(t0, (np.sin(2 * np.pi * 120 * t) + 0.4 * np.sin(2 * np.pi * 240 * t) + 0.2 * np.sign(np.sin(2 * np.pi * 120 * t)))
               * np.minimum(1, t / fade_in) * np.minimum(1, (d - t) / fade_out), g)
    def thunk(t0, g=0.4, f=55, d=0.3):
        t = tr.t(d)
        tr.add(t0, np.sin(2 * np.pi * f * t) * np.exp(-t * 14) + tr.lowpass(rng.standard_normal(len(t)), 30) * np.exp(-t * 25), g)
    def click(t0, g=0.4, f=1200):
        t = tr.t(0.04)
        tr.add(t0, rng.standard_normal(len(t)) * np.exp(-t * 200) + np.sin(2 * np.pi * f * t) * np.exp(-t * 150), g)
    def noise_bed(t0, d, g, k=6, mod=None):
        t = tr.t(d)
        n = rng.standard_normal(len(t))
        x = n - tr.lowpass(n, k) if k else n
        env = np.minimum(1, t / 0.1) * np.minimum(1, (d - t) / 0.1)
        if mod is not None:
            env = env * mod(t)
        tr.add(t0, x * env, g)
    def tv_murmur(t0, d, g=0.1):
        t = tr.t(d)
        n = tr.lowpass(rng.standard_normal(len(t)), 25)
        syl = 0.5 + 0.5 * np.sin(2 * np.pi * 3.7 * t) * np.sin(2 * np.pi * 1.3 * t + 1)
        tone = np.sin(2 * np.pi * 180 * t + 3 * np.sin(2 * np.pi * 4 * t)) * 0.3
        tr.add(t0, (n * 3 + tone) * syl * np.minimum(1, t / 0.3) * np.minimum(1, (d - t) / 0.3), g)
    def rumble(t0, d, g=0.3):
        t = tr.t(d)
        tr.add(t0, tr.lowpass(rng.standard_normal(len(t)), 60) * 6 * np.sin(np.pi * t / d), g)
    def ticks(t0, t1, g=0.07, f=2600):
        for k in np.arange(np.ceil(t0), t1, 1.0):
            click(k, g, f)
    def steps(t0, t1, every=0.55, g=0.12):
        for k in np.arange(t0, t1, every):
            noise_bed(k, 0.09, g, k=10)
            thunk(k, g * 0.6, 80, 0.12)
    def creak(t0, d=1.0, g=0.12):
        t = tr.t(d)
        f = 140 + 60 * np.sin(2 * np.pi * 1.3 * t)
        tr.add(t0, np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (0.5 + 0.5 * np.sin(2 * np.pi * 23 * t)) * np.sin(np.pi * t / d), g)
    home = lambda a, b: (tv_murmur(a, b - a, 0.05), ticks(a, b, 0.05))

    tr.drone(0, END, 0.07)
    tr.stinger(0.05, 0.5)
    # line 0: the house in the corridor (hum), then the living room (TV, clock), the thing in the doorway
    hum(0, S[0] + CUT0, 0.05, fade_in=0.1, fade_out=0.2)
    home(S[0] + CUT0, S[1] + CUT1)
    tr.stinger(S[0] + CUT0 + 0.05, 0.55)
    tr.heartbeat(S[0] + CUT0, S[1] + CUT1 - S[0] - CUT0, bpm=110, gain=0.35)
    # lines 1-2: Leo in the dark, whispering; Max's walkie
    hum(S[1] + CUT1, S[3] - S[1] - CUT1, 0.015, fade_in=0.3, fade_out=0.2)
    noise_bed(S[1] + CUT1, S[3] - S[1] - CUT1, 0.02, k=0)
    tr.heartbeat(S[1] + CUT1, S[3] - S[1] - CUT1, bpm=108, gain=0.35)
    click(S[1] + CUT1 + 0.2, 0.35, 900)
    click(S[2] + CUT2, 0.3, 900)
    # line 3: walking through the dark, static rising
    steps(S[3] + 0.1, S[4], 0.5, 0.1)
    noise_bed(S[3], S[4] - S[3], 0.05, k=0, mod=lambda t: 0.4 + 0.6 * t / max(t[-1], 1e-6))
    tr.heartbeat(S[3], S[4] - S[3], bpm=112, gain=0.35)
    # line 4-5: the chalk
    hum(S[4], S[6] - S[4], 0.012, fade_in=0.3, fade_out=0.3)
    tr.stinger(S[4] + CUT4, 0.45)
    tr.stinger(S[5] + 0.05, 0.85)
    rumble(S[5] + 0.1, DURS[5] + 1.3, 0.25)
    tr.heartbeat(S[5], S[6] - S[5], bpm=124, gain=0.4)
    # line 6: stomach drop, the memory, the lie
    thunk(S[6] + 0.05, 0.7, 38, 0.8)
    hum(S[6] + CUT6A, CUT6B - CUT6A, 0.04, fade_in=0.4, fade_out=0.1)
    tr.stinger(S[6] + CUT6A + 0.02, 0.45)
    tr.stinger(S[6] + CUT6B + 0.02, 0.8)
    rumble(S[6] + CUT6B, S[7] - S[6] - CUT6B, 0.3)
    # line 7: static roars, the house in the corridor
    noise_bed(S[7], CUT7, 0.16, k=0)
    tr.stinger(S[7] + CUT7, 0.7)
    hum(S[7] + CUT7, S[8] - S[7] - CUT7, 0.06, fade_in=0.1, fade_out=0.3)
    tr.heartbeat(S[7], S[8] - S[7], bpm=120, gain=0.4)
    # line 8: the door creaks open, the warm house, Max runs
    creak(S[8] + 0.25, 1.2, 0.08)
    home(S[8] + CUT8, S[9])
    steps(S[8] + CUT8 + 0.05, S[8] + CUT8 + (DURS[8] - CUT8) * 0.85, 0.22, 0.1)
    # line 9: three squeezes
    home(S[9], S[10])
    tr.heartbeat(S[9], S[10] - S[9], bpm=128, gain=0.45)
    for f in SQ_L:
        noise_bed(S[9] + f, 0.12, 0.14, k=8)
        thunk(S[9] + f, 0.25, 70, 0.2)
    # line 10: the memory (the fake on the couch), Max's face
    tr.stinger(S[10] + 0.02, 0.4)
    hum(S[10], CUT10, 0.03, fade_in=0.2, fade_out=0.2)
    tr.heartbeat(S[10], S[11] - S[10], bpm=132, gain=0.45)
    # line 11: two squeezes back -- relief (warm swell)
    for f in SQ_M:
        noise_bed(S[11] + f, 0.12, 0.14, k=8)
        thunk(S[11] + f, 0.25, 70, 0.2)
    t = tr.t(S[12] - S[11] - CUT11)
    tr.add(S[11] + CUT11, (np.sin(2 * np.pi * 220 * t) + 0.6 * np.sin(2 * np.pi * 277 * t) + 0.5 * np.sin(2 * np.pi * 330 * t))
           * np.minimum(1, t / 0.4) * np.minimum(1, (t[-1] - t) / 0.3), 0.025)
    home(S[11] + CUT11, S[12])
    # line 12-13: lights flicker, it is behind them, it speaks
    tr.power_down(S[12] + 0.3, 0.25)
    tr.stinger(S[12] + 0.35, 0.8)
    tr.heartbeat(S[12], END - S[12], bpm=136, gain=0.45)
    rumble(S[12] + CUT12, END - S[12] - CUT12, 0.3)
    tr.stinger(S[12] + CUT12, 0.6)
    tr.stinger(S[13] + 0.05, 0.9)
    tr.power_down(S[13] + DURS[13] * 0.85, 0.3)
    tr.stinger(END - 0.05, 1.0)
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
