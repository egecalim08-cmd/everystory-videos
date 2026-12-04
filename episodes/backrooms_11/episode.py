"""Backrooms — Part 11: "He Never Made It Home" (cinematic 2.5D).

Usage (from the repo root, after tools/setup.sh):
  python3 episodes/backrooms_11/episode.py stills      # QA frames -> out/stills
  python3 episodes/backrooms_11/episode.py video       # full render + audio mix -> out/final.mp4

Narrator: Leo (12), first person, voice Callum. Line 0 is the one-sentence recap for new viewers (channel rule).
Picks up right after Part 10 (Leo pushed Max through their own front door; walkie: "I'm home. But you're already here.").
Lines 2, 3, 7 are Max through the walkie (Callum take, rubberband pitch=1.5 formant=shifted, already applied to the
mp3; radio filter in the mix). Line 12 is "Mom" through Max's walkie (pitch=1.33 formant=shifted, radio filter).
Part 11: the result of the door. Max is in the living room -- Mom cooking, Rex on the floor -- and a dry, clean "Leo"
is sitting next to him on the couch. It squeezes Max's hand three times: Leo said the rule out loud at the door and
the Echo was listening. Mom never turns around, the kitchen clock has no numbers, and outside the window there is
only yellow wallpaper: the house is a room of the Backrooms dressed up as their home (new direction: "the Copy
House"). Cliffhanger: Mom's voice -- "Max, sweetie... who are you talking to?" (Mom never calls them sweetie, Part 2);
the couch is empty and something far too tall stands bent in the kitchen doorway.
Reuses Part 10's front door / dead-end wall (imported from episodes/backrooms_10/episode.py).
New pieces in this file: KITCHEN_DOOR + home_room (living room with a kitchen doorway), couch_front (cushions
drawn over sitting kids), kid_walkie (front-view kid holding the walkie up to the mouth), leo_dark (Leo in the
dark lit by the walkie LED), kitchen + mom_back (Mom from behind, stirring in a perfect loop), wall_clock (no
numbers, second hand ticking backwards), window_pov (looking out of the living-room window), copy_house (the house
standing inside a Backrooms corridor), memory_tint.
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

_spec = importlib.util.spec_from_file_location('backrooms_10_ep', HERE.parent / 'backrooms_10' / 'episode.py')
P10 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(P10)
draw_front_door, door_wall, dark_mask, front_kid, tears = P10.draw_front_door, P10.door_wall, P10.dark_mask, P10.front_kid, P10.tears
flash, darken, shade_layer, squeeze = P10.flash, P10.darken, P10.shade_layer, P10.squeeze

OUT = HERE / 'out'
DURS = json.load(open(HERE / 'vo' / 'durs.json'))
TEXT = ["I pushed my little brother through a door back home. But something with my voice got there first.",
        "Alone in the dark, I whispered into the walkie. Max, where are you?",
        '"In the living room. Mom\'s making dinner. And Rex was lying on the floor."',
        '"Leo... you\'re sitting right next to me."',
        "Don't look at it, I told him. Just act normal.",
        "Then the other me took his hand. And squeezed. Once. Twice. Three times.",
        "My stomach dropped. I had said the rule out loud. And something had been listening.",
        '"Leo... Mom won\'t turn around. She just keeps stirring. And the clock has no numbers."',
        "Then Max looked out the window.",
        "No street. No trees. Just yellow wallpaper, and lights humming.",
        "He never made it home. It was the Backrooms, dressed up as our house.",
        "Then I heard Mom through his walkie.",
        '"Max, sweetie... who are you talking to?"']
EP = Episode(TEXT, DURS, gaps={0: 0.2, 1: 0.2, 2: 0.15, 3: 0.2, 4: 0.15, 5: 0.25, 6: 0.2, 7: 0.25, 8: 0.1, 9: 0.3,
                               10: 0.3, 11: 0.15})
S, DURS, END, DUR = EP.S, EP.durs, EP.end, EP.dur
cine = Cine()
YEL_RIM = ('#FFF2B0', 0.35, -5, -4)
WARM_RIM = ('#FFC77A', 0.45, 6, -3)
RED_RIM = ('#FF5A4A', 0.35, 5, -3)
FAKE = 'leo_b'                      # the thing on the couch: Leo's clothes, dry and clean (the real Leo is soaked: leo_w)
CUT0 = 3.1                          # line 0: door -> house
CUT2 = 0.6                          # line 2: Max -> Rex (fraction)
CUT5 = 2.4                          # line 5: couch -> hands close-up (s)
SQ = (4.15, 5.2, 6.25)              # line 5: "Once." "Twice." "Three times." (s, from silence detection)
CUT6 = 1.75                         # line 6: Leo's face -> the memory
CUT7 = 4.6                          # line 7: Mom -> the clock (s)

def u_of(i, t, extra=0.0):
    return t - S[i], DURS[i] + extra

# ---------------------------------------------------------------- home: living room with a kitchen doorway
KITCHEN_DOOR = (690, 520, 180, 680)   # x, y, w, h (bottom at the baseboard, behind the couch)

def kitchen_glow(ctx, x, y, w, h, t, shadow=None):
    """warm kitchen light seen through the doorway; shadow(ctx) draws something on the far kitchen wall"""
    vgrad(ctx, x, y, w, h, '#FFE6B0', '#F2C27E')
    setc(ctx, '#E9D9B8'); ctx.rectangle(x, y + h * 0.42, w, h * 0.06); ctx.fill()               # tiles line
    for k in range(4):
        setc(ctx, '#D9C49A', 0.5); ctx.rectangle(x, y + h * (0.48 + k * 0.06), w, 2); ctx.fill()
    setc(ctx, '#C9A16A'); ctx.rectangle(x, y + h * 0.72, w, h * 0.28); ctx.fill()                # counter + cabinets
    setc(ctx, '#B48A55'); ctx.rectangle(x, y + h * 0.72, w, 10); ctx.fill()
    if shadow:
        ctx.save(); ctx.rectangle(x, y, w, h); ctx.clip(); shadow(ctx); ctx.restore()
    glow(ctx, x + w / 2, y + h * 0.2, w * 1.3, '#FFF3D6', 0.45)

def home_room(ctx, t, kitchen_shadow=None, tv=0.0, echo=None, lamp=1.0, window=None):
    """living room (Part 1) + a doorway into the bright kitchen. echo(ctx) draws inside the doorway (in front of the
    kitchen light, behind the couch). window(ctx, x, y, w, h) repaints the window glass."""
    living_room(ctx, t, couch=False)
    if window:
        ctx.save(); ctx.rectangle(56, 316, 198, 528); ctx.clip(); window(ctx, 56, 316, 198, 528); ctx.restore()
        setc(ctx, '#EDE4D3'); ctx.rectangle(150, 316, 10, 528); ctx.fill(); ctx.rectangle(56, 570, 198, 10); ctx.fill()
    x, y, w, h = KITCHEN_DOOR
    setc(ctx, '#EDE4D3'); ctx.rectangle(x - 18, y - 18, w + 36, h + 18); ctx.fill()               # frame
    setc(ctx, '#000000', 0.18); ctx.rectangle(x - 18, y - 18, 6, h + 18); ctx.fill()
    kitchen_glow(ctx, x, y, w, h, t, kitchen_shadow)
    g = cairo.LinearGradient(x, 0, x + w * 0.4, 0)                                             # doorway depth shadow
    g.add_color_stop_rgba(0, 0, 0, 0, 0.25); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    ctx.rectangle(x, y, w, h); ctx.set_source(g); ctx.fill()
    if echo:
        ctx.save(); ctx.rectangle(x, y, w, h); ctx.clip(); echo(ctx); ctx.restore()
    g = cairo.RadialGradient(x + w / 2, y + h, 10, x + w / 2, y + h, 420)                      # kitchen light spill
    g.add_color_stop_rgba(0, 1, 0.88, 0.62, 0.3); g.add_color_stop_rgba(1, 1, 0.88, 0.62, 0)
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()
    draw_couch(ctx)
    if tv > 0:                                                                                   # TV light from the camera side
        fl = 0.6 + 0.4 * math.sin(t * 9.0) * math.sin(t * 3.3 + 1)
        setc(ctx, '#5E8FE8', 0.08 * tv * fl); ctx.rectangle(0, 0, W, H); ctx.fill()
    if lamp < 1:
        setc(ctx, '#0A0704', 0.75 * (1 - lamp)); ctx.rectangle(0, 0, W, H); ctx.fill()

def couch_front(ctx):
    """seat cushions + front base + arms of the couch, drawn over kids 'sitting' on it (their legs disappear)"""
    base, dark, light = '#56698A', '#43546F', '#6A7FA3'
    setc(ctx, light)
    for k in range(3):
        rrect(ctx, 290 + k * 182, 1140, 176, 70, 24); ctx.fill()
    setc(ctx, '#000000', 0.12); ctx.rectangle(290, 1140, 540, 10); ctx.fill()
    setc(ctx, dark); rrect(ctx, 270, 1200, 580, 110, 20); ctx.fill()
    setc(ctx, base); rrect(ctx, 220, 1020, 90, 290, 36); ctx.fill(); rrect(ctx, 810, 1020, 90, 290, 36); ctx.fill()
    setc(ctx, '#2A2622'); ctx.rectangle(270, 1306, 22, 26); ctx.fill(); ctx.rectangle(828, 1306, 22, 26); ctx.fill()

def tv_light(c, t, a=0.35):
    """blue flicker of the TV on whatever is in the layer (ATOP)"""
    fl = 0.6 + 0.4 * math.sin(t * 9.0) * math.sin(t * 3.3 + 1)
    c.save(); c.set_operator(cairo.OPERATOR_ATOP); setc(c, '#6E9CFF', a * fl * 0.5); c.paint(); c.restore()

WALKIE_POSE = dict(arm_f=0.5, elbow_f=3.28)      # front view: right hand up under the chin

def kid_walkie(c, x, fy, s, look, t, talk=False, look_at=(0.0, -0.1), brow=1.0, blink=None, seed=1, led=1.0, cry=False,
               smile=0.0, mouth_open=0.0):
    p = default_pose()
    p.update(WALKIE_POSE)
    p.update(arm_b=0.06, elbow_b=0.12, look=look_at, brow=brow, blink=blink_at(t, seed) if blink is None else blink,
             mouth=max(mouth_open, 0.3 * talk_at(t, talk)))
    if smile:
        p['smile'] = smile
    pts = draw_character(c, x, fy, s, look, p, facing=0)
    _, hr = front_hands(x, fy, s, p)
    draw_walkie(c, hr[0] - 4 * s, hr[1] + 30 * s, 1.15 * s, led=led, rot=-0.15)
    setc(c, LOOKS[look]['skin']); circle(c, hr[0], hr[1] + 6 * s, 19 * s); c.fill()      # fingers over the walkie
    if cry:
        tears(c, pts['head'][0], pts['head'][1], s, t, 0.7)
    return pts

def sitting_kid(c, x, s, look, t, pose_upd=None, seat_y=1290):
    p = default_pose(); p.update(arm_f=0.1, elbow_f=0.2, arm_b=0.1, elbow_b=0.2)
    if pose_upd:
        p.update(pose_upd)
    pts = draw_character(c, x, seat_y, s, look, p, facing=0)
    return pts, p

# ---------------------------------------------------------------- Leo, alone in the dark
def leo_dark(ctx, t, lt, d, talk=False, zoom=(1.08, 1.14), brow=1.2, mouth_open=0.0, look_at=(0.0, -0.1), scared=0.0):
    k = ease(prog(lt, 0, d))
    def bg(b, t):
        camera(b, 1.6, 540, 820)
        backrooms_wall(b, t, stain=True)
        darken(b, 0.9)
        glow(b, 600, 1050, 500, '#FF3B30', 0.08)
    def fg(c, t):
        camera(c, lerp(*zoom, k), 540, 1020, *shake_offset(t, 1.5 * scared))
        kid_walkie(c, 530, 2180, 2.4, 'leo_w', t, talk=talk, look_at=look_at, brow=brow, mouth_open=mouth_open, cry=True,
                   blink=0.0 if scared > 0.5 else None)
        shade_layer(c, 0.42, '#070503')
        c.save(); c.set_operator(cairo.OPERATOR_ATOP)
        led_on = (t * 2) % 1 < 0.7 or talk
        glow(c, 640, 1020, 520, '#FF4A3A', 0.45 if led_on else 0.25)
        glow(c, 500, 840, 420, '#FFE9B0', 0.14)
        c.restore()
    cine.frame(ctx, t, bg, fg, blur=6, rim=RED_RIM, dust=0.12, vig=0.9)

# ---------------------------------------------------------------- the kitchen, Mom from behind
def wall_clock(ctx, x, y, r, t, sec_back=True):
    """kitchen wall clock with no numbers: just a blank face, tick marks; the second hand ticks backwards"""
    setc(ctx, '#000000', 0.25); circle(ctx, x + 8, y + 10, r + 14); ctx.fill()
    setc(ctx, '#3B2A1E'); circle(ctx, x, y, r + 14); ctx.fill()
    setc(ctx, '#F6F1E4'); circle(ctx, x, y, r); ctx.fill()
    setc(ctx, '#2A2420', 0.55)
    for k in range(60):
        a = 2 * math.pi * k / 60
        r0 = r * (0.86 if k % 5 == 0 else 0.92)
        ctx.set_line_width(r * (0.035 if k % 5 == 0 else 0.012))
        ctx.move_to(x + math.sin(a) * r0, y - math.cos(a) * r0); ctx.line_to(x + math.sin(a) * r * 0.97, y - math.cos(a) * r * 0.97)
        ctx.stroke()
    def hand(a, L, w, col):
        ctx.set_line_width(w); ctx.set_line_cap(cairo.LINE_CAP_ROUND); setc(ctx, col)
        ctx.move_to(x - math.sin(a) * L * 0.15, y + math.cos(a) * L * 0.15); ctx.line_to(x + math.sin(a) * L, y - math.cos(a) * L)
        ctx.stroke()
    hand(2 * math.pi * 0.31, r * 0.5, r * 0.07, '#1E1A16')
    hand(2 * math.pi * 0.62, r * 0.75, r * 0.045, '#1E1A16')
    sec = math.floor(t)
    jit = math.exp(-(t - sec) * 18) * 0.02
    a = 2 * math.pi * ((-sec if sec_back else sec) % 60) / 60 - jit
    hand(a, r * 0.85, r * 0.015, '#B3261E')
    setc(ctx, '#B3261E'); circle(ctx, x, y, r * 0.05); ctx.fill()
    setc(ctx, '#FFFFFF', 0.12); ctx.arc(x, y, r * 0.95, math.pi * 1.1, math.pi * 1.6); ctx.set_line_width(r * 0.08); ctx.stroke()

COUNTER_Y = 1480
POT = (770, 1430)

def kitchen(ctx, t, steam=1.0):
    vgrad(ctx, 0, 0, W, H, '#E9D6B0', '#D9C094')                                     # wall
    for yy in range(1060, COUNTER_Y, 70):                                              # backsplash tiles
        for xx in range(-35 if (yy // 70) % 2 else 0, W, 70):
            setc(ctx, '#F1E7D2'); rrect(ctx, xx + 3, yy + 3, 64, 64, 6); ctx.fill()
    for (x0, x1) in ((0, 330), (750, W)):                                             # upper cabinets
        vgrad(ctx, x0, 470, x1 - x0, 540, '#A47B4C', '#8C6539')
        for xx in range(x0 + 18, x1 - 18, 160):
            setc(ctx, '#7A5530', 0.6); rrect(ctx, xx, 500, 140, 480, 10); ctx.fill()
            setc(ctx, '#B88B58', 0.5); rrect(ctx, xx + 10, 510, 120, 460, 8); ctx.fill()
            setc(ctx, '#E2C98E'); rrect(ctx, xx + 110, 900, 10, 50, 5); ctx.fill()
    setc(ctx, '#5C5650'); poly(ctx, [(400, 560), (680, 560), (720, 860), (360, 860)]); ctx.fill()     # range hood
    setc(ctx, '#77706A'); ctx.rectangle(360, 850, 360, 26); ctx.fill()
    setc(ctx, '#FFE9B8', 0.7); ctx.rectangle(400, 876, 280, 8); ctx.fill()
    wall_clock(ctx, 540, 300, 120, t)
    vgrad(ctx, 0, COUNTER_Y, W, 50, '#CFC3AE', '#B8AA92')                             # counter top
    vgrad(ctx, 0, COUNTER_Y + 50, W, H, '#8F6A40', '#6B4C2A')                          # lower cabinets
    for xx in range(20, W, 260):
        setc(ctx, '#5C4024', 0.6); rrect(ctx, xx, COUNTER_Y + 80, 230, 600, 10); ctx.fill()
    setc(ctx, '#2C2A28'); ctx.rectangle(560, COUNTER_Y - 6, 420, 14); ctx.fill()       # stove top
    px, py = POT
    setc(ctx, '#3A3836'); ellipse(ctx, px, py + 52, 150, 22); ctx.fill()
    vgrad(ctx, px - 130, py - 70, 260, 120, '#B8BCC2', '#7C8188')                      # pot
    setc(ctx, '#D7DADF'); ellipse(ctx, px, py - 70, 130, 22); ctx.fill()
    setc(ctx, '#8E5A2E'); ellipse(ctx, px, py - 68, 112, 16); ctx.fill()                # soup
    setc(ctx, '#55595F'); rrect(ctx, px + 128, py - 54, 70, 16, 8); ctx.fill()
    if steam > 0:
        for k in range(5):
            ph = (t * 0.35 + k / 5) % 1
            sx = px - 60 + k * 30 + 25 * math.sin(t * 1.3 + k)
            setc(ctx, '#FFFFFF', 0.18 * steam * math.sin(math.pi * ph)); circle(ctx, sx, py - 90 - ph * 380, 26 + ph * 40); ctx.fill()
    glow(ctx, 540, 870, 700, '#FFF0CC', 0.3)

MOM = dict(skin='#E0AE8A', hair='#3A2418', top='#8E5A63', top_dark='#74464F', pants='#3B3A44', apron='#E9E2D2')

def mom_back(ctx, x, fy, s, t, stir=1.0):
    """Mom from behind at the stove: long dark hair, cardigan, apron bow; the right arm stirs the pot in a perfect,
    endlessly repeating circle (stir = speed factor)."""
    m = MOM
    hip_y = fy - 190 * s; top_y = hip_y - 205 * s; tw = 136 * s
    for side in (-1, 1):                                                             # legs
        thick_line(ctx, (x + side * 28 * s, hip_y), (x + side * 32 * s, fy), 44 * s, m['pants'])
    setc(ctx, m['top_dark']); rrect(ctx, x - tw / 2 - 4 * s, top_y + 30 * s, 40 * s, 170 * s, 18 * s); ctx.fill()   # left arm (hangs, half hidden)
    setc(ctx, m['top']); rrect(ctx, x - tw / 2, top_y, tw, 222 * s, 44 * s); ctx.fill()                         # torso
    setc(ctx, m['top_dark'], 0.5); ctx.rectangle(x - 2 * s, top_y + 40 * s, 4 * s, 170 * s); ctx.fill()
    wy = hip_y - 40 * s                                                              # apron strings + bow
    setc(ctx, m['apron']); ctx.rectangle(x - tw / 2, wy, tw, 9 * s); ctx.fill()
    for side in (-1, 1):
        poly(ctx, [(x, wy + 4 * s), (x + side * 34 * s, wy - 16 * s), (x + side * 34 * s, wy + 24 * s)]); ctx.fill()
        thick_line(ctx, (x + side * 4 * s, wy + 8 * s), (x + side * 16 * s, wy + 60 * s), 7 * s, m['apron'])
    setc(ctx, m['apron']); circle(ctx, x, wy + 4 * s, 9 * s); ctx.fill()
    # stirring arm: elbow out to the right, hand circling over the pot
    sh = (x + tw * 0.44, top_y + 34 * s)
    ang = t * 2 * math.pi * 0.9 * stir
    hand = (POT[0] - 10 + math.cos(ang) * 48, POT[1] - 95 + math.sin(ang) * 10)
    L1, L2 = 96 * s, 92 * s
    dx, dy = hand[0] - sh[0], hand[1] - sh[1]
    dd = min(math.hypot(dx, dy), L1 + L2 - 1)
    a0 = math.atan2(dy, dx)
    cosb = clamp((L1 * L1 + dd * dd - L2 * L2) / (2 * L1 * dd), -1, 1)
    ea = a0 - math.acos(cosb)                                                        # elbow bends up/out
    el = (sh[0] + math.cos(ea) * L1, sh[1] + math.sin(ea) * L1)
    hd = (el[0] + (hand[0] - el[0]) * L2 / max(1, math.hypot(hand[0] - el[0], hand[1] - el[1])),
          el[1] + (hand[1] - el[1]) * L2 / max(1, math.hypot(hand[0] - el[0], hand[1] - el[1])))
    thick_line(ctx, (hd[0] + 4, hd[1] - 6), (POT[0] - 10 + math.cos(ang) * 30, POT[1] - 60), 9, '#8A6A44')     # spoon
    thick_line(ctx, sh, el, 40 * s, m['top']); thick_line(ctx, el, hd, 34 * s, m['top'])
    setc(ctx, m['skin']); circle(ctx, hd[0], hd[1], 18 * s); ctx.fill()
    # head from behind + long hair over the back
    hx, hy = x + 4 * s, top_y - 64 * s
    R = 72 * s
    setc(ctx, m['skin']); ellipse(ctx, hx - R * 0.86, hy + R * 0.1, R * 0.16, R * 0.24); ctx.fill()             # ears
    ellipse(ctx, hx + R * 0.86, hy + R * 0.1, R * 0.16, R * 0.24); ctx.fill()
    setc(ctx, m['hair']); rrect(ctx, hx - R * 0.95, hy - R * 0.2, R * 1.9, R * 2.9, R * 0.7); ctx.fill()
    ellipse(ctx, hx, hy - R * 0.1, R * 0.98, R * 1.02); ctx.fill()
    setc(ctx, '#5A3A26', 0.5)
    for k in range(5):
        ctx.set_line_width(3 * s); ctx.move_to(hx - R * 0.6 + k * R * 0.3, hy - R * 0.7); ctx.line_to(hx - R * 0.7 + k * R * 0.34, hy + R * 2.5); ctx.stroke()

# ---------------------------------------------------------------- the window, from the inside
def window_pov(ctx, t, lt, d):
    """looking out of the living-room window: no street, no trees -- a yellow corridor under humming lights"""
    k = ease(prog(lt, 0, d))
    h = Hall()
    def bg(b, t):
        camera(b, lerp(1.05, 1.18, k), 540, 860)
        backrooms_hall(b, t, hall=h, flicker=0.05 if (lt % 2.2) < 0.15 else 0.0)
    def fg(c, t):
        camera(c, lerp(1.0, 1.04, k), 540, 960)
        c.save(); c.push_group()
        vgrad(c, 0, 0, W, H, '#B5A07A', '#9C8862')                                # wall around the window
        for xx in range(0, W, 72):
            setc(c, '#8E7955', 0.2); c.rectangle(xx, 0, 6, H); c.fill()
        wx, wy, ww, wh = 150, 300, 780, 1150
        setc(c, '#EDE4D3'); c.rectangle(wx - 40, wy - 40, ww + 80, wh + 80); c.fill()     # frame
        c.set_operator(cairo.OPERATOR_CLEAR); c.rectangle(wx, wy, ww, wh); c.fill(); c.set_operator(cairo.OPERATOR_OVER)
        setc(c, '#EDE4D3'); c.rectangle(wx + ww / 2 - 14, wy, 28, wh); c.fill(); c.rectangle(wx, wy + wh * 0.45 - 14, ww, 28); c.fill()
        setc(c, '#FFFFFF', 0.07)                                                   # glass reflections
        poly(c, [(wx + 40, wy + wh), (wx + 230, wy), (wx + 300, wy), (wx + 110, wy + wh)]); c.fill()
        setc(c, '#D8CCB4'); c.rectangle(wx - 70, wy + wh + 30, ww + 140, 60); c.fill()      # sill
        setc(c, '#6E7F5A'); c.rectangle(-20, 160, 170, 1560); c.fill(); c.rectangle(930, 160, 170, 1560); c.fill()  # curtains
        for xx in (20, 70, 110, 960, 1010, 1050):
            setc(c, '#55663F', 0.6); c.rectangle(xx, 160, 10, 1560); c.fill()
        thick_line(c, (380, wy + wh + 70), (300, H + 50), 110, LOOKS['max_w']['jacket'])
        thick_line(c, (700, wy + wh + 70), (790, H + 50), 110, LOOKS['max_w']['jacket'])
        sk = LOOKS['max_w']['skin']                                                # Max's hands on the sill
        for hx_ in (380, 700):
            setc(c, _darken(sk, 0.85)); rrect(c, hx_ - 60, wy + wh + 6, 120, 70, 30); c.fill()
            setc(c, sk); rrect(c, hx_ - 56, wy + wh + 2, 112, 62, 28); c.fill()
            setc(c, _darken(sk, 0.8))
            for f in range(3):
                c.rectangle(hx_ - 30 + f * 28, wy + wh + 10, 3, 34); c.fill()
        c.pop_group_to_source(); c.paint(); c.restore()
    cine.frame(ctx, t, bg, fg, blur=1, rim=None, shade=False, dust=0.2, vig=0.8)

# ---------------------------------------------------------------- the copy house inside the corridor
def copy_house(ctx, t, h, Z=4.2, max_in_window=True):
    """their house, squeezed into a Backrooms corridor: white siding, gable nearly touching the ceiling, warm windows,
    the teal front door from Part 10 -- and tiny Max at the left window"""
    X0, X1, Y0, Ye, Ya = -1.02, 1.02, YF, 0.32, 0.98
    a, b = h.P(X0, Ye, Z), h.P(X1, Y0, Z)
    setc(ctx, '#000000', 0.25); ellipse(ctx, (a[0] + b[0]) / 2, b[1], (b[0] - a[0]) * 0.62, 18); ctx.fill()
    vgrad(ctx, a[0], a[1], b[0] - a[0], b[1] - a[1], '#EEE8DA', '#D6CDB8')            # siding
    setc(ctx, '#BDB39C', 0.6)
    yy = a[1]
    while yy < b[1]:
        ctx.rectangle(a[0], yy, b[0] - a[0], 2); ctx.fill(); yy += (b[1] - a[1]) / 14
    ea, eb, ap = h.P(X0 - 0.08, Ye, Z), h.P(X1 + 0.08, Ye, Z), h.P(0, Ya, Z)          # gable + roof edge
    setc(ctx, '#E5DECD'); poly(ctx, [ea, ap, eb]); ctx.fill()
    ctx.set_line_width(22 * h.f / 560 / Z * 4); setc(ctx, '#5B4636'); ctx.move_to(*ea); ctx.line_to(*ap); ctx.line_to(*eb); ctx.stroke()
    def win(X, Y, ww, wh, tiny=False):
        p, q = h.P(X - ww / 2, Y + wh / 2, Z), h.P(X + ww / 2, Y - wh / 2, Z)
        setc(ctx, '#F4F0E6'); ctx.rectangle(p[0] - 8, p[1] - 8, q[0] - p[0] + 16, q[1] - p[1] + 16); ctx.fill()
        vgrad(ctx, p[0], p[1], q[0] - p[0], q[1] - p[1], '#FFE2A6', '#F2B866')
        if tiny:
            mx = p[0] + (q[0] - p[0]) * 0.27; fy = q[1] + (q[1] - p[1]) * 0.42
            ctx.save(); ctx.rectangle(p[0], p[1], q[0] - p[0], q[1] - p[1]); ctx.clip()
            draw_character(ctx, mx, fy, (q[1] - p[1]) / 560 * 0.95, 'max_sil', default_pose(), facing=0)
            ctx.restore()
        setc(ctx, '#F4F0E6'); ctx.rectangle((p[0] + q[0]) / 2 - 3, p[1], 6, q[1] - p[1]); ctx.fill()
        ctx.rectangle(p[0], (p[1] + q[1]) / 2 - 3, q[0] - p[0], 6); ctx.fill()
        glow(ctx, (p[0] + q[0]) / 2, (p[1] + q[1]) / 2, (q[0] - p[0]) * 1.4, '#FFC77A', 0.35)
    win(-0.66, -0.25, 0.42, 0.5, tiny=max_in_window)
    win(0.66, -0.25, 0.42, 0.5)
    win(0, 0.62, 0.26, 0.2)
    p0, p1 = h.P(-0.17, 0.08, Z), h.P(0.17, YF, Z)
    draw_front_door(ctx, p0[0], p0[1], p1[0] - p0[0], p1[1] - p0[1], t, home_light=0.8)
    lp = h.P(0.26, 0.02, Z)
    setc(ctx, '#2A2622'); circle(ctx, lp[0], lp[1], 6); ctx.fill()
    glow(ctx, lp[0], lp[1], 60, '#FFD58A', 0.6)

# ---------------------------------------------------------------- helpers
def memory_tint(ctx, a=1.0):
    """flashback look: washed-out sepia, a soft dark frame"""
    ctx.save(); ctx.set_operator(cairo.OPERATOR_SATURATE); setc(ctx, '#808080', 0.75 * a); ctx.paint(); ctx.restore()
    setc(ctx, '#3A2A10', 0.22 * a); ctx.paint()
    vignette(ctx, 0.6 * a)

def couch_pair(c, t, max_look=(0.0, -0.1), max_brow=1.0, fake_look=(0.0, 0.05), max_upd=None, fake_upd=None, max_blink=None):
    mp, pm = sitting_kid(c, 410, 0.74, 'max_w', t, dict(look=max_look, brow=max_brow,
                                                       blink=blink_at(t, 3) if max_blink is None else max_blink, **(max_upd or {})))
    fp, pf = sitting_kid(c, 690, 0.9, FAKE, t, dict(look=fake_look, brow=0.0, blink=0.0, smile=0.25, **(fake_upd or {})))
    return mp, pm, fp, pf

# ---------------------------------------------------------------- scenes
def sc_recap(ctx, t):
    lt, d = u_of(0, t, 0.2)
    if lt < CUT0:
        t_slam = 0.35
        op = 0.5 * (1 - ease(prog(lt, t_slam - 0.15, t_slam)))
        sink = prog(lt, 0.9, 2.7)
        sx, sy = shake_offset(t, 14 * math.exp(-max(0, lt - t_slam) * 6) if lt > t_slam else 0)
        def bg(b, t):
            camera(b, lerp(1.1, 1.0, prog(lt, 0, CUT0)), 540, 1040, sx, sy)
            door_wall(b, t, dark=0.5, open_=op, sink=sink, home_light=0.6 if lt < t_slam else 0.25 * (1 - sink))
        cine.frame(ctx, t, bg, None, blur=2, dust=0.3, vig=0.8)
        flash(ctx, lt - t_slam, 0.5, 0.1, '#000000')
        return
    u = lt - CUT0
    k = ease(prog(u, 0, d - CUT0))
    def bg(b, t):
        camera(b, lerp(1.25, 1.4, k), 600, 1000)
        home_room(b, t, tv=1.0)
    def fg(c, t):
        camera(c, lerp(1.25, 1.4, k), 600, 1000)
        sitting_kid(c, 690, 0.9, FAKE, t, dict(look=(0.0, 0.05), blink=0.0, brow=0.0, smile=0.25))
        couch_front(c)
        tv_light(c, t, 0.4)
    cine.frame(ctx, t, bg, fg, blur=3, rim=WARM_RIM, dust=0.25, vig=0.75)
    flash(ctx, u, 0.4, 0.1, '#000000')

def sc_whisper1(ctx, t):
    lt, d = u_of(1, t, 0.2)
    leo_dark(ctx, t, lt, d, talk=lt > d * 0.62 and lt < d - 0.3, zoom=(1.0, 1.1), look_at=(0.3, -0.2))

def sc_max_home(ctx, t):
    lt, d = u_of(2, t, 0.15)
    cut = d * CUT2
    if lt < cut:
        k = ease(prog(lt, 0, cut))
        def shadow(c):
            ph = math.sin(t * 2 * math.pi * 0.9)
            setc(c, '#5A3A20', 0.35); ellipse(c, 780 + ph * 14, 760, 40, 60); c.fill()
            rrect(c, 745 + ph * 10, 800, 80, 220, 30); c.fill()
        def bg(b, t):
            camera(b, lerp(1.05, 1.12, k), 560, 1060)
            home_room(b, t, kitchen_shadow=shadow)
        def fg(c, t):
            camera(c, lerp(1.05, 1.12, k), 560, 1060)
            kid_walkie(c, 520, 1680, 1.05, 'max_w', t, talk=lt < cut - 0.2, look_at=(0.6, -0.1), seed=3)
        cine.frame(ctx, t, bg, fg, blur=3, rim=WARM_RIM, dust=0.25, vig=0.75)
        return
    u = lt - cut
    k = ease(prog(u, 0, d - cut))
    def bg(b, t):
        z = lerp(2.0, 2.25, k)
        camera(b, z, 560, min(1580, H - 960 / z))
        home_room(b, t)
        setc(b, '#000000', 0.25); ellipse(b, 560, 1640, 110, 16); b.fill()
        draw_rex(b, 560, 1612, 1.0, rot=0.22)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.25, vig=0.85)
    flash(ctx, u, 0.3, 0.08, '#000000')

def sc_next_to_me(ctx, t):
    lt, d = u_of(3, t, 0.2)
    k = ease(prog(lt, 0, d))
    side = ease(prog(lt, d * 0.25, d * 0.6))
    def bg(b, t):
        camera(b, lerp(1.45, 1.6, k), 560, 980)
        home_room(b, t, tv=1.0)
    def fg(c, t):
        camera(c, lerp(1.45, 1.6, k), 560, 980)
        couch_pair(c, t, max_look=(lerp(0.0, 0.95, side), -0.05), max_brow=1.3,
                   max_upd=dict(mouth=0.25 * talk_at(t, lt < d - 0.4)))
        couch_front(c)
        tv_light(c, t, 0.45)
    cine.frame(ctx, t, bg, fg, blur=3, rim=WARM_RIM, dust=0.2, vig=0.8)

def sc_whisper2(ctx, t):
    lt, d = u_of(4, t, 0.15)
    leo_dark(ctx, t, lt, d, talk=lt < d - 0.4, zoom=(1.14, 1.25), brow=1.4, look_at=(0.0, -0.05))

def sc_squeeze(ctx, t):
    lt, d = u_of(5, t, 0.25)
    if lt < CUT5:
        reach = ease(prog(lt, 0.4, 1.9))
        def bg(b, t):
            camera(b, 1.5, 560, 1040)
            home_room(b, t, tv=1.0)
        def fg(c, t):
            camera(c, 1.5, 560, 1040)
            mupd = dict(arm_f=lerp(0.1, 0.55, reach), elbow_f=lerp(0.2, 0.9, reach))
            fupd = dict(arm_b=lerp(0.1, 0.7, reach), elbow_b=lerp(0.2, 0.75, reach))
            mp, pm, fp, pf = couch_pair(c, t, max_look=(0.9, 0.3), max_brow=1.4, max_upd=mupd, fake_upd=fupd, max_blink=0.0)
            couch_front(c)
            _, hm = front_hands(410, 1290, 0.74, pm)
            hf, _ = front_hands(690, 1290, 0.9, pf)
            if reach > 0.9:                                                                 # its hand over his
                setc(c, LOOKS[FAKE]['skin']); ellipse(c, (hm[0] + hf[0]) / 2 + 6, (hm[1] + hf[1]) / 2 - 4, 24, 18); c.fill()
            tv_light(c, t, 0.45)
        cine.frame(ctx, t, bg, fg, blur=3, rim=WARM_RIM, dust=0.2, vig=0.8)
        return
    u = lt - CUT5
    sl_ = squeeze(lt, 1.0, SQ, w=0.12)
    def bg(b, t):
        vgrad(b, 0, 0, W, H, '#8A6A44', '#3A2A18')
        glow(b, 300, 500, 700, '#FFD58A', 0.3)
        glow(b, 820, 700, 500, '#6E9CFF', 0.12)
    def fg(c, t):
        camera(c, 1.45 + 0.08 * ease(prog(u, 0, d - CUT5)), 560, 1010)
        lk, mk = LOOKS[FAKE], LOOKS['max_w']
        mx, my = 640, 1000
        thick_line(c, (W + 200, 1260), (mx + 90, my + 30), 120, mk['jacket'])
        setc(c, mk['jacket_dark']); ellipse(c, mx + 100, my + 32, 40, 62); c.fill()
        setc(c, mk['skin']); ellipse(c, mx, my, 78, 62); c.fill()
        lx, ly = 470, 995
        thick_line(c, (-300, 1300), (lx - 110, ly + 40), 150, lk['jacket'])
        setc(c, lk['jacket_dark']); ellipse(c, lx - 115, ly + 40, 46, 76); c.fill()
        setc(c, lk['skin']); ellipse(c, lx, ly, 105, 82 - 10 * sl_); c.fill()
        for j in range(4):
            fy = ly - 60 + j * 36
            L = 150 + 28 * sl_
            setc(c, _darken(lk['skin'], 0.82)); rrect(c, lx + 30, fy - 2 + 3 * sl_, L + 4, 34, 17); c.fill()
            setc(c, lk['skin']); rrect(c, lx + 30, fy + 3 * sl_, L, 30, 15); c.fill()
        setc(c, _darken(lk['skin'], 0.82)); ellipse(c, lx + 40, ly - 80 + 6 * sl_, 60, 26); c.fill()
        setc(c, lk['skin']); ellipse(c, lx + 40, ly - 82 + 6 * sl_, 56, 22); c.fill()
        for j in range(3):                                                                # Max's fingers, stiff
            fx = mx - 70 - j * 40
            setc(c, _darken(mk['skin'], 0.85)); rrect(c, fx - 13, ly + 38, 28, 74, 13); c.fill()
            setc(c, mk['skin']); rrect(c, fx - 12, ly + 38, 25, 70, 12); c.fill()
        shade_layer(c, 0.12, '#120E04')
        tv_light(c, t, 0.35)
        if sl_ > 0.05:
            c.save(); c.set_operator(cairo.OPERATOR_ATOP); glow(c, 560, 1000, 340, '#FFE7A0', 0.3 * sl_); c.restore()
    cine.frame(ctx, t, bg, fg, blur=1, rim=WARM_RIM, dust=0.15, vig=0.85)
    flash(ctx, u, 0.3, 0.08, '#000000')

def sc_listening(ctx, t):
    lt, d = u_of(6, t, 0.2)
    if lt < CUT6:
        leo_dark(ctx, t, lt, CUT6, zoom=(1.2, 1.32), brow=1.8, mouth_open=0.45, look_at=(0.0, 0.0), scared=1.0)
        return
    u = lt - CUT6
    k = ease(prog(u, 0, d - CUT6))
    h = Hall()
    def bg(b, t):
        camera(b, lerp(1.0, 1.12, k), 540, 860)
        backrooms_hall(b, t, hall=h, out_z=4.6)
        ez = 3.9
        fx, fy = h.feet(0.15, ez)
        s_ = h.scale(ez) * 1.7
        b.push_group()
        b.save(); b.translate(fx, fy); b.rotate(0.06 * ease(prog(u, 0.6, 2.4))); b.translate(-fx, -fy)
        draw_echo(b, fx, fy, 0.8 * s_, facing=0, head_drop=lerp(0.5, 0.95, ease(prog(u, 0.5, 3.0))), arm_sway=0.02, soft=True)
        b.restore()
        b.pop_group_to_source(); b.paint_with_alpha(0.55 + 0.3 * k)
        darken(b, 0.25)
    def fg(c, t):
        camera(c, lerp(1.1, 1.18, k), 540, 1040)
        pm = default_pose(); pm.update(arm_f=1.0, elbow_f=0.2, look=(1, -0.6), brow=1.0, blink=blink_at(t, 3))
        mp = draw_character(c, 330, 1880, 0.92, 'max_w', pm, facing=1)
        pl = default_pose(); pl.update(arm_f=0.75, elbow_f=0.35, arm_b=0.1, look=(-1, 0.3), brow=1.0, tilt=-0.05,
                                       blink=blink_at(t, 1), mouth=0.25 * talk_at(t, True))
        lp = draw_character(c, 760, 1890, 1.15, 'leo_w', pl, facing=-1)
        a_, b_ = mp['hand_f'], lp['hand_f']
        jx, jy = (a_[0] + b_[0]) / 2, (a_[1] + b_[1]) / 2
        thick_line(c, b_, (jx, jy), 24, LOOKS['leo_w']['skin'])
        thick_line(c, a_, (jx, jy), 18, LOOKS['max_w']['skin'])
        setc(c, LOOKS['leo_w']['skin']); circle(c, jx, jy, 19); c.fill()
        shade_layer(c, 0.35, '#0B0904')
    cine.frame(ctx, t, bg, fg, blur=3, rim=YEL_RIM, dust=0.3, vig=0.8)
    memory_tint(ctx, ease(prog(u, 0, 0.3)))
    flash(ctx, u, 0.6, 0.12, '#FFFFFF')

def sc_mom(ctx, t):
    lt, d = u_of(7, t, 0.25)
    if lt < CUT7:
        k = ease(prog(lt, 0, CUT7))
        def bg(b, t):
            camera(b, lerp(1.0, 1.08, k), 540, 1100)
            kitchen(b, t)
        def fg(c, t):
            camera(c, lerp(1.0, 1.08, k), 540, 1100)
            mom_back(c, 470, 2060, 1.95, t)
            shade_layer(c, 0.05, '#2A1A0A')
        cine.frame(ctx, t, bg, fg, blur=3, rim=WARM_RIM, dust=0.25, vig=0.7)
        return
    u = lt - CUT7
    k = ease(prog(u, 0, d - CUT7))
    def bg(b, t):
        camera(b, lerp(3.2, 3.6, k), 540, 300)
        kitchen(b, t, steam=0.0)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.15, vig=0.85)
    flash(ctx, u, 0.35, 0.08, '#000000')

def sc_window(ctx, t):
    lt, d = u_of(8, t, 0.1)
    k = ease(prog(lt, 0, d))
    walk = prog(lt, 0.0, d * 0.6)
    def bg(b, t):
        z = lerp(1.25, 1.55, k)
        camera(b, z, max(540 / z, lerp(420, 260, k)), lerp(1080, 960, k))
        home_room(b, t)
    def fg(c, t):
        z = lerp(1.25, 1.55, k)
        camera(c, z, max(540 / z, lerp(420, 260, k)), lerp(1080, 960, k))
        p = walk_pose(lt * 9) if walk < 1 else default_pose()
        p.update(look=(-1, -0.8), brow=1.0, blink=blink_at(t, 3))
        if walk >= 1:
            p.update(arm_f=1.9, elbow_f=0.5, arm_b=1.8, elbow_b=0.5)
        draw_character(c, lerp(470, 200, ease(walk)), 1520, 0.85, 'max_w', p, facing=-1)
    cine.frame(ctx, t, bg, fg, blur=3, rim=WARM_RIM, dust=0.25, vig=0.75)

def sc_outside(ctx, t):
    lt, d = u_of(9, t, 0.3)
    window_pov(ctx, t, lt, d)

def sc_reveal(ctx, t):
    lt, d = u_of(10, t, 0.3)
    k = ease(prog(lt, 0, d * 0.85))
    h = Hall()
    Z = 4.2
    wp = h.P(-0.66, -0.25, Z)
    def bg(b, t):
        camera(b, lerp(4.2, 1.0, k), lerp(wp[0], 540, k), lerp(wp[1], 860, k))
        backrooms_hall(b, t, hall=h)
        b.push_group(); copy_house(b, t, h, Z); b.pop_group_to_source(); b.paint()
        for i, lz in enumerate(LIGHTS_Z):                                       # lights in front of the house stay visible
            if lz + 0.7 < Z:
                setc(b, '#FFFDF0'); h.quad(b, [(-0.3, YC, lz), (0.3, YC, lz), (0.3, YC, lz + 0.7), (-0.3, YC, lz + 0.7)]); b.fill()
    cine.frame(ctx, t, bg, None, blur=1, dust=0.25, vig=0.8)

def sc_heard(ctx, t):
    lt, d = u_of(11, t, 0.15)
    k = ease(prog(lt, 0, d))
    def bg(b, t):
        camera(b, lerp(1.05, 1.2, k), 560, 1000)
        walkie_close(b, t, talk=1.0 if lt > d * 0.7 else 0.0, led=1.0, where='backrooms', static=0.45, shake=0.25)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.1, vig=0.9)
    darken(ctx, 0.66)
    glow(ctx, 660, 1040, 160, '#FF3B30', 0.3)

def sc_sweetie(ctx, t):
    lt, d = u_of(12, t, 0.0)
    k = ease(prog(lt, 0, d))
    x, y, w, hh = KITCHEN_DOOR
    def echo(c):
        fx, fy = x + w * 0.5, y + hh + 10
        c.push_group()
        draw_echo(c, fx, fy, 0.5, facing=0, head_drop=lerp(0.9, 1.15, k), arm_sway=0.02, soft=True)
        c.pop_group_to_source(); c.paint_with_alpha(0.95)
    fl = 0.12 if lt > d * 0.8 else 0.0
    def bg(b, t):
        camera(b, lerp(1.15, 1.32, k), lerp(600, 680, k), 1000)
        home_room(b, t, echo=echo, lamp=light_level(t, fl))
    def fg(c, t):
        camera(c, lerp(1.15, 1.32, k), lerp(600, 680, k), 1000)
        kid_walkie(c, 430, 1760, 1.05, 'max_w', t, talk=False, look_at=(0.0, 0.05), brow=1.8, blink=0.0, seed=3,
                   mouth_open=0.35)
        shade_layer(c, 0.1 if light_level(t, fl) > 0.5 else 0.6, '#0B0904')
    cine.frame(ctx, t, bg, fg, blur=3, rim=WARM_RIM, dust=0.2, vig=0.8)
    if lt > d + 0.05:
        darken(ctx, 1.0)

def sc_end(ctx, t):
    end_card(ctx, EP, t, 'PART 12?', 'BACKROOMS')

TIMELINE = [
    (0, S[0] + CUT0, sc_recap, 1700),
    (S[0] + CUT0, S[1], sc_recap, 1700),
    (S[1], S[2], sc_whisper1, 1720),
    (S[2], S[2] + (DURS[2] + 0.15) * CUT2, sc_max_home, 1760),
    (S[2] + (DURS[2] + 0.15) * CUT2, S[3], sc_max_home, 1620),
    (S[3], S[4], sc_next_to_me, 1700),
    (S[4], S[5], sc_whisper2, 1720),
    (S[5], S[5] + CUT5, sc_squeeze, 1700),
    (S[5] + CUT5, S[6], sc_squeeze, 1500),
    (S[6], S[6] + CUT6, sc_listening, 1720),
    (S[6] + CUT6, S[7], sc_listening, 430),
    (S[7], S[7] + CUT7, sc_mom, 560),
    (S[7] + CUT7, S[8], sc_mom, 1500),
    (S[8], S[9], sc_window, 1700),
    (S[9], S[10], sc_outside, 230),
    (S[10], S[11], sc_reveal, 1600),
    (S[11], S[12], sc_heard, 1720),
    (S[12], END + 0.0001, sc_sweetie, 1760),
    (END, DUR + 1, sc_end, None),
]

# ---------------------------------------------------------------- audio
def room_echo(x, delays=(0.11, 0.23, 0.37), gains=(0.35, 0.22, 0.12)):
    out = np.concatenate([x, np.zeros(int(0.6 * SR))])
    for d, g in zip(delays, gains):
        j = int(d * SR); out[j:j + len(x)] += x * g
    return out

RADIO = (2, 3, 7, 12)

def voice_track():
    voice = np.zeros(int(DUR * SR) + SR * 2)
    def put(x, t0):
        j = int(t0 * SR); n = min(len(x), len(voice) - j); voice[j:j + n] += x[:n]
    for i in range(len(DURS)):
        x = load_audio(HERE / 'vo' / f'l{i:02d}.mp3')
        if i in RADIO:
            x = radio_filter(x, 400, 3000) * (0.8 if i == 12 else 0.85)
        x = room_echo(x, (0.05, 0.11), (0.08, 0.04))
        put(x, S[i])
    return voice[:int(DUR * SR) + SR]

def build_sfx():
    tr = Track(DUR)
    rng = np.random.default_rng(41)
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
    def stir(t0, d, g=0.05):
        t = tr.t(d)
        n = rng.standard_normal(len(t)) - tr.lowpass(rng.standard_normal(len(t)), 4)
        env = (0.5 + 0.5 * np.sin(2 * np.pi * 0.9 * t)) ** 4 * np.minimum(1, t / 0.2) * np.minimum(1, (d - t) / 0.2)
        tr.add(t0, n * env, g)
    def simmer(t0, d, g=0.03):
        t = tr.t(d)
        x = np.zeros(len(t))
        for _ in range(int(d * 14)):
            j = rng.integers(0, max(1, len(t) - 800)); tt = np.arange(800) / SR
            x[j:j + 800] += np.sin(2 * np.pi * rng.uniform(300, 700) * tt) * np.exp(-tt * 60)
        tr.add(t0, x * np.minimum(1, t / 0.2) * np.minimum(1, (d - t) / 0.2), g)
    def ticks(t0, t1, g=0.07, f=2600):
        for k in np.arange(np.ceil(t0), t1, 1.0):
            click(k, g, f)
    home = lambda a, b: (tv_murmur(a, b - a, 0.06), ticks(a, b, 0.05))

    tr.drone(0, END, 0.07)
    tr.stinger(0.05, 0.5)
    # line 0: slam, the wall grinds shut; then the warm house, TV on
    thunk(0.3 + 0.35, 0.9, 48, 0.6)
    tr.stinger(0.3 + 0.37, 0.7)
    rumble(0.3 + 0.9, 1.8, 0.35)
    home(S[0] + CUT0, S[1])
    tr.heartbeat(S[0] + CUT0, S[1] - S[0] - CUT0, bpm=96, gain=0.25)
    # line 1/4/6/11: Leo in the dark: faint hum, walkie hiss, heartbeat
    for i in (1, 4, 11):
        hum(S[i], S[i + 1] - S[i], 0.015, fade_in=0.3, fade_out=0.2)
        noise_bed(S[i], S[i + 1] - S[i], 0.02, k=0)
        tr.heartbeat(S[i], S[i + 1] - S[i], bpm=108, gain=0.35)
    click(S[1] + 0.1, 0.35, 900)
    # line 2/3: the house (heard through the walkie): TV, kitchen, the clock
    noise_bed(S[2], S[4] - S[2], 0.022, k=0)
    home(S[2], S[4])
    stir(S[2], (DURS[2] + 0.15) * CUT2, 0.03)
    tr.stinger(S[2] + (DURS[2] + 0.15) * CUT2, 0.3)
    tr.stinger(S[3] + 0.05, 0.55)
    tr.heartbeat(S[3], S[4] - S[3], bpm=120, gain=0.4)
    # line 5: the hand, three squeezes
    home(S[5], S[6])
    tr.heartbeat(S[5], S[6] - S[5], bpm=128, gain=0.45)
    for f in SQ:
        noise_bed(S[5] + f, 0.12, 0.14, k=8)
        thunk(S[5] + f, 0.25, 70, 0.2)
    tr.stinger(S[5] + SQ[2] + 0.05, 0.75)
    # line 6: stomach drop (sub boom), the memory (hum, low)
    thunk(S[6] + 0.05, 0.7, 38, 0.8)
    hum(S[6] + CUT6, S[7] - S[6] - CUT6, 0.04, fade_in=0.4, fade_out=0.3)
    tr.stinger(S[6] + CUT6 + 0.02, 0.45)
    # line 7: the kitchen: stirring loop, simmer, clock (backwards) ticks loud on the close-up
    noise_bed(S[7], S[8] - S[7], 0.022, k=0)
    stir(S[7], CUT7, 0.06)
    simmer(S[7], CUT7, 0.03)
    ticks(S[7] + CUT7, S[8], 0.16, 2200)
    tr.heartbeat(S[7], S[8] - S[7], bpm=112, gain=0.35)
    # line 8-10: the window, the yellow outside, the reveal
    home(S[8], S[9])
    hum(S[9], S[11] - S[9], 0.07, fade_in=0.15, fade_out=0.4)
    tr.stinger(S[9] + 0.05, 0.7)
    rumble(S[10], DURS[10] + 0.3, 0.3)
    tr.stinger(S[10] + DURS[10] * 0.6, 0.6)
    tr.heartbeat(S[9], S[11] - S[9], bpm=118, gain=0.4)
    # line 11/12: the walkie, Mom's voice
    click(S[11] + (DURS[11] + 0.15) * 0.7, 0.4, 900)
    noise_bed(S[12], END - S[12], 0.03, k=0)
    tr.heartbeat(S[12], END - S[12], bpm=132, gain=0.45)
    tr.stinger(S[12] + DURS[12] * 0.45, 0.9)
    tr.power_down(S[12] + DURS[12] * 0.85, 0.3)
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
