"""Backrooms — Part 2: "It Knows Mom's Voice" (cinematic 2.5D).

Usage (from the repo root, after tools/setup.sh):
  python3 episodes/backrooms_02/episode.py stills      # QA frames -> out/stills
  python3 episodes/backrooms_02/episode.py video       # full render + audio mix -> out/final.mp4

Narrator: Leo (12), first person, voice Callum. Line 3 is the Echo using Mom's voice (Callum take, rubberband
pitch=1.33, then a long hallway echo in the mix). Line 5 is Max whispering (pitch=1.5, formant shifted).
Line 13 is the Echo copying Max's line from Part 1 (pitch=1.5 + hallway echo).
The Echo is shown for the first time: only legs, hanging arms and a blurred hunched silhouette, never its face.
"""
import json, math, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'engine'))
import numpy as np
import cairo
from engine import *
from back_sets import *
from cine import Episode, Cine, end_card, render_stills, render_video, load_audio, mix_audio, mux
from sfx import Track, SR

OUT = HERE / 'out'
DURS = json.load(open(HERE / 'vo' / 'durs.json'))
TEXT = ["Something in here was using my mom's voice.",
        "And my little brother was running straight toward it.",
        "I ran after him. The light at the end of the hall kept getting brighter.",
        '"That\'s it, sweetie. Almost there."',
        "Three steps from the light, I grabbed his hood and yanked him into a side room.",
        '"Leo, that\'s Mom!"',
        "Mom never calls us sweetie. Not once.",
        "I covered his mouth. Then the buzzing got louder. So loud my teeth hurt.",
        "Out in the hall, the lights went dark. One by one. Coming closer.",
        "Then something walked past our doorway.",
        "It was so tall it had to bend under the ceiling. And so thin.",
        "I didn't see its face. I didn't want to.",
        "It stopped. Right outside our door.",
        '"Leo... it\'s all yellow in here."',
        "But Max was right next to me. My hand was still over his mouth."]
ECHO_LINES = (3, 13)
EP = Episode(TEXT, DURS, gaps={0: 0.05, 1: 0.15, 2: 0.15, 3: 0.3, 4: 0.25, 5: 0.15, 6: 0.25, 7: 0.2, 8: 0.25,
                               9: 0.2, 10: 0.25, 11: 0.2, 12: 0.45, 13: 0.4})
S, DURS, END, DUR = EP.S, EP.durs, EP.end, EP.dur
cine = Cine()
YRIM = ('#FFE27A', 0.45, 5, -5)
DOOR_RIM = ('#FFE9A0', 0.55, 6, -4)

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

def darken(ctx, a):
    if a > 0:
        setc(ctx, '#000000', a); ctx.rectangle(0, 0, W, H); ctx.fill()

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

def run_pose(t, rate=9.0, lean=0.16):
    p = walk_pose(t * rate, run=True); p['lean'] = lean
    return p

# ---------------------------------------------------------------- scenes
def sc_hook(ctx, t):
    """POV chase: Max (silhouette) sprinting down the corridor toward a blinding white light"""
    lt = t - S[0]
    h = Hall()
    sx, sy = shake_offset(t, 5)
    def bg(b, t):
        camera(b, 1.1 + 0.08 * ease(prog(lt, 0, DURS[0])), 540, 900, sx, sy)
        backrooms_hall(b, t, end_light=0.75 + 0.15 * math.sin(t * 6), hall=h)
    def fg(c, t):
        camera(c, 1.1 + 0.08 * ease(prog(lt, 0, DURS[0])), 540, 900, sx, sy)
        Z = lerp(2.2, 4.4, ease(prog(lt, 0.0, DURS[0] + 0.1)))
        x, fy = h.feet(0.1, Z)
        p = default_pose(); p.update(bob=-abs(math.sin(t * 9)) * 12, arm_f=0.6 * math.sin(t * 9), arm_b=-0.6 * math.sin(t * 9))
        draw_character(c, x, fy, h.scale(Z, 1.0), 'max_sil', p, facing=0)
    cine.frame(ctx, t, bg, fg, blur=1, rim=('#FFFFFF', 0.45, 0, -6), shade=False, dust=0.35, vig=0.6)
    flash(ctx, lt, 0.6, 0.3, '#FFFFFF')

def sc_max_runs(ctx, t):
    """side tracking shot: Max running right, arms out, smiling, toward the white glow"""
    lt = t - S[1]
    def bg(b, t):
        scroll_wall(b, t, off=t * 520, end_glow=0.55 + 0.1 * math.sin(t * 5))
    def fg(c, t):
        camera(c, 1.0, 540, 1100)
        p = run_pose(t, 10.0, 0.14); p.update(look=(1, -0.15), brow=0.0, blink=0.0, mouth=0.25)
        pts = draw_character(c, 560, 1780, 1.25, 'max', p, facing=1)
        hb = pts['hand_b']
        draw_rex(c, hb[0] - 12, hb[1] - 10, 0.8, rot=0.5, flip=1)
    cine.frame(ctx, t, bg, fg, blur=3, rim=('#FFFFFF', 0.5, 6, -4), dust=0.3, vig=0.55)

def sc_leo_runs(ctx, t):
    """Leo sprinting after him, terrified; the white light on the right swells"""
    lt = t - S[2]
    sx, sy = shake_offset(t, 3)
    glow_amt = 0.55 + 0.4 * ease(prog(lt, 0, DURS[2]))
    def bg(b, t):
        camera(b, 1.0, 540, 960, sx, sy)
        scroll_wall(b, t, off=t * 700, end_glow=glow_amt)
    def fg(c, t):
        camera(c, 1.0 + 0.05 * ease(prog(lt, 0, DURS[2])), 540, 1100, sx, sy)
        p = run_pose(t, 11.0, 0.2); p.update(look=(1, 0.0), brow=1.0, blink=0.0, mouth=0.45)
        draw_character(c, 470, 1800, 1.3, 'leo_b', p, facing=1)
    cine.frame(ctx, t, bg, fg, blur=3, rim=('#FFFFFF', 0.5, 6, -4), dust=0.3, vig=0.55)
    setc(ctx, '#FFFFFF', 0.25 * glow_amt); ctx.rectangle(0, 0, W, H); ctx.fill()

def sc_voice(ctx, t):
    """the light at the end of the hall breathes with every word; Max's silhouette almost inside it"""
    lt = t - S[3]
    h = Hall()
    talk = lt < DURS[3]
    pulse = 0.85 + (0.15 * abs(math.sin(t * 14)) if talk else 0)
    def bg(b, t):
        camera(b, 1.35 + 0.15 * ease(prog(lt, 0, DURS[3] + 0.3)), 540, 820)
        backrooms_hall(b, t, end_light=pulse, hall=h)
        if talk:
            for r in range(3):
                ph = (t * 1.2 + r / 3) % 1
                b.set_line_width(14 * (1 - ph)); setc(b, '#FFFFFF', 0.5 * (1 - ph))
                circle(b, h.cx, h.cy, 80 + ph * 420); b.stroke()
    def fg(c, t):
        camera(c, 1.35 + 0.15 * ease(prog(lt, 0, DURS[3] + 0.3)), 540, 820)
        Z = lerp(5.6, 6.6, prog(lt, 0, DURS[3] + 0.3))
        x, fy = h.feet(0.05, Z)
        p = default_pose(); p.update(bob=-abs(math.sin(t * 8)) * 10, arm_f=1.2, arm_b=1.1, elbow_f=0.1, elbow_b=0.1)
        draw_character(c, x, fy, h.scale(Z, 1.0), 'max_sil', p, facing=0)
    cine.frame(ctx, t, bg, fg, blur=2, rim=('#FFFFFF', 0.4, 0, -6), shade=False, dust=0.3, vig=0.6)
    red_pulse(ctx, t, 0.08, 0.8)

def sc_grab(ctx, t):
    """side view: Leo's hand catches Max's hood just short of the glare; then both crash into a dark side room"""
    lt = t - S[4]
    GRAB = 1.7
    if lt < 2.5:
        yank = ease(prog(lt, GRAB, GRAB + 0.45))
        def bg(b, t):
            scroll_wall(b, t, off=t * 520 * (1 - yank * 0.9), end_glow=0.95)
        def fg(c, t):
            camera(c, 1.0, 540, 1100)
            mx = lerp(700, 640, ease(prog(lt, 0, GRAB))) - 160 * yank
            q = run_pose(t, 10.0, lerp(0.14, -0.15, yank))
            q.update(look=(1 if yank < 0.5 else -1, -0.1), brow=yank, blink=0.0, mouth=0.3 + 0.4 * yank)
            draw_character(c, mx, 1780, 1.2, 'max', q, facing=1)
            lx = lerp(160, 360, ease(prog(lt, 0, GRAB))) - 140 * yank
            p = run_pose(t, 11.0, 0.18)
            reach = ease(prog(lt, GRAB - 0.6, GRAB))
            p.update(arm_f=lerp(p['arm_f'], 1.55, reach), elbow_f=lerp(p['elbow_f'], 0.0, reach),
                     look=(1, -0.1), brow=1.0, blink=0.0, mouth=0.4)
            pts = draw_character(c, lx, 1800, 1.3, 'leo_b', p, facing=1)
            if reach > 0.9:                                   # fist bunched in the red hood
                hx, hy = pts['hand_f']
                setc(c, LOOKS['max']['jacket_dark']); ellipse(c, hx + 8, hy, 26, 20); c.fill()
                setc(c, LOOKS['leo_b']['skin']); circle(c, hx, hy, 20); c.fill()
        cine.frame(ctx, t, bg, fg, blur=3, rim=('#FFFFFF', 0.5, 6, -4), dust=0.3, vig=0.55)
        setc(ctx, '#FFFFFF', 0.3); ctx.rectangle(0, 0, W, H); ctx.fill()
        if GRAB < lt < GRAB + 0.12:
            flash(ctx, lt - GRAB, 0.4, 0.12)
    else:
        l2 = lt - 2.5
        sx, sy = shake_offset(t, 10 * (1 - ease(prog(l2, 0, 0.6))))
        def bg(b, t):
            camera(b, 1.05, 540, 1000, sx, sy)
            side_room(b, t, hall_light=1.0)
        def fg(c, t):
            camera(c, 1.05, 540, 1000, sx, sy)
            drop = ease(prog(l2, 0, 0.5))
            p = default_pose(); p.update(look=(1, -0.1), brow=1.0, blink=0.0, arm_f=0.9, elbow_f=0.6, arm_b=0.6, elbow_b=0.5)
            draw_character(c, 230, lerp(1700, 1880, drop), 1.25, 'leo_b', p, facing=1)
            q = default_pose(); q.update(look=(-1, -0.2), brow=0.8, blink=0.0, arm_f=0.75, elbow_f=1.1, arm_b=0.7, elbow_b=1.2)
            pts = draw_character(c, 900, lerp(1700, 1860, drop), 1.0, 'max', q, facing=-1)
            hx, hy = pts['hand_f']
            draw_rex(c, hx + 10, hy - 20, 0.85, rot=0.1, flip=-1)
            setc(c, LOOKS['max']['skin']); circle(c, hx, hy, 17); c.fill()
        cine.frame(ctx, t, bg, fg, blur=3, rim=DOOR_RIM, dust=0.25, vig=0.7)

def sc_max_whisper(ctx, t):
    """close on Max in the dark, rim-lit from the doorway: 'Leo, that's Mom!'"""
    lt = t - S[5]
    def bg(b, t):
        camera(b, 1.4, 700, 1000)
        side_room(b, t, hall_light=1.0)
    def fg(c, t):
        camera(c, 1.0 + 0.04 * ease(prog(lt, 0, 2.0)), W / 2, 1000)
        p = default_pose(); p.update(arm_f=0.75, elbow_f=1.1, arm_b=0.7, elbow_b=1.2, look=(-1, -0.4), brow=0.3, tilt=-0.05,
                                     blink=blink_at(t, 3), mouth=talk_at(t, lt < DURS[5]))
        pts = draw_character(c, 600, 2500, 2.5, 'max', p, facing=-1)
        hx, hy = pts['hand_f']
        draw_rex(c, hx + 25, hy - 50, 2.1, rot=0.1, flip=-1)
        setc(c, LOOKS['max']['skin']); circle(c, hx, hy, 17 * 2.5); c.fill()
    cine.frame(ctx, t, bg, fg, blur=6, rim=DOOR_RIM, dust=0.2, vig=0.75)
    darken(ctx, 0.12)

def sc_leo_whisper(ctx, t):
    """close on Leo, half his face in shadow: 'Mom never calls us sweetie.'"""
    lt = t - S[6]
    def bg(b, t):
        camera(b, 1.4, 400, 1000)
        side_room(b, t, hall_light=1.0)
    def fg(c, t):
        camera(c, 1.0 + 0.05 * ease(prog(lt, 0, DURS[6] + 0.3)), W / 2, 1000)
        p = default_pose(); p.update(look=(1, 0.1), brow=1.0, blink=blink_at(t, 1), tilt=0.04,
                                     mouth=talk_at(t, lt < DURS[6] - 0.2) * 0.45)
        draw_character(c, 470, 2420, 2.55, 'leo_b', p, facing=1)
    cine.frame(ctx, t, bg, fg, blur=6, rim=DOOR_RIM, dust=0.2, vig=0.75)
    darken(ctx, 0.12)

def sc_cover(ctx, t):
    """Leo clamps his hand over Max's mouth; the fluorescent buzz rises until the frame shivers"""
    lt = t - S[7]
    buzz = ease(prog(lt, 1.2, DURS[7]))
    sx, sy = shake_offset(t * 3, 4 * buzz, 60)
    def bg(b, t):
        camera(b, 1.15, 540, 1050, sx, sy)
        side_room(b, t, hall_light=1.0 + 0.15 * buzz * math.sin(t * 90))
    def fg(c, t):
        camera(c, 1.0, 540, 1000, sx, sy)
        hx, hy = max_front(c, 640, 2150, 1.55, t, look=(0.4, -0.1), brow=1.0, blink=0.0)
        p = default_pose(); p.update(look=(1, 0.0), brow=1.0, blink=0.0 if buzz < 0.6 else 0.7, tilt=0.05)
        draw_character(c, 260, 2250, 1.75, 'leo_b', p, facing=1)
        cov = ease(prog(lt, 0.1, 0.6))
        if cov > 0:
            ctx_s = 1.55
            hand_over_mouth(c, lerp(hx - 160, hx, cov), hy, ctx_s, from_side=-1)
    cine.frame(ctx, t, bg, fg, blur=4, rim=DOOR_RIM, dust=0.2 + 0.4 * buzz, vig=0.7)
    if buzz > 0.3 and (t * 24) % 1 < 0.5 * buzz:
        setc(ctx, '#FFF6C8', 0.05 * buzz); ctx.rectangle(0, 0, W, H); ctx.fill()

def sc_lights_out(ctx, t):
    """the corridor outside: panel after panel dies, far to near, the dark sliding toward us"""
    lt = t - S[8]
    h = Hall()
    k = ease(prog(lt, 0.4, DURS[8] + 0.1))
    oz = lerp(11.5, 1.2, k)
    def bg(b, t):
        camera(b, 1.0 + 0.08 * ease(prog(lt, 0, DURS[8])), 540, 880)
        backrooms_hall(b, t, hall=h, out_z=oz, flicker=0.12, dark=0.55 * k)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.2, vig=0.65)
    flash(ctx, (lt * 1.3) % 1.0, 0.06, 0.08, '#000000')

def sc_pass(ctx, t):
    """from inside the room: two endless legs and dangling arms cross the doorway, slow"""
    lt = t - S[9]
    def behind(c):
        x = lerp(120, 980, prog(lt, 0.2, DURS[9] + 0.6))
        draw_echo(c, x, 1340, 1.1, facing=1, ph=lt * 2.0, hunch=0.9, head_drop=0.6)
    def bg(b, t):
        camera(b, 1.08, 540, 1050)
        side_room(b, t, hall_light=0.85, flicker=0.1, behind=behind)
    def fg(c, t):
        camera(c, 1.08, 540, 1050)
        p = default_pose(); p.update(look=(1, -0.2), brow=1.0, blink=0.0)
        draw_character(c, 160, 1990, 1.25, 'leo_sil', p, facing=1)
        draw_character(c, 290, 1990, 0.95, 'max_sil', p, facing=1)
    cine.frame(ctx, t, bg, fg, blur=2, rim=('#FFE9A0', 0.25, 5, -4), shade=False, dust=0.15, vig=0.75)

def sc_tall(ctx, t):
    """the corridor, almost dark: a hunched shape far too tall for it, its back scraping the ceiling tiles"""
    lt = t - S[10]
    h = Hall()
    def bg(b, t):
        camera(b, 1.15 + 0.12 * ease(prog(lt, 0, DURS[10] + 0.3)), 540, 820)
        backrooms_hall(b, t, hall=h, out_z=None, end_light=0.6, flicker=0.15, dark=0.5)
        Z = 2.7
        x, fy = h.feet(0.1, Z)
        sc = (h.f * (YC - YF) / Z) / 1240
        draw_echo(b, x, fy, sc, facing=-1, ph=0.4 + lt * 0.35, hunch=0.5, head_drop=1.05,
                  arm_sway=0.04 * math.sin(t))
    cine.frame(ctx, t, bg, None, blur=4, dust=0.15, vig=0.8)
    darken(ctx, 0.1)

def sc_eyes(ctx, t):
    """two faces in the dark: Leo squeezes his eyes shut, Max can't look away; a thin shadow slides over them"""
    lt = t - S[11]
    def bg(b, t):
        camera(b, 1.5, 540, 1100)
        side_room(b, t, hall_light=0.8)
    def fg(c, t):
        camera(c, 1.0 + 0.05 * ease(prog(lt, 0, DURS[11] + 0.3)), 540, 1000)
        hx, hy = max_front(c, 720, 2350, 1.9, t, look=(0.3, -0.2), brow=1.0, blink=0.0)
        hand_over_mouth(c, hx, hy, 1.9, from_side=-1)
        p = default_pose(); p.update(look=(1, 0.0), brow=1.0, blink=lerp(0.0, 1.0, ease(prog(lt, 1.5, 1.9))), tilt=0.06)
        draw_character(c, 300, 2450, 2.1, 'leo_b', p, facing=1)
    cine.frame(ctx, t, bg, fg, blur=6, rim=DOOR_RIM, dust=0.15, vig=0.75)
    sx = lerp(1300, -300, ease(prog(lt, 0.3, DURS[11] + 0.2)))         # the shadow crossing their faces
    setc(ctx, ECHO, 0.55); poly(ctx, [(sx - 40, 0), (sx + 40, 0), (sx - 140, H), (sx - 260, H)]); ctx.fill()
    darken(ctx, 0.1)

def sc_stop(ctx, t):
    """the legs stop dead in the middle of the doorway; the shadow stretches across the floor toward us"""
    lt = t - S[12]
    x = 560
    def behind(c):
        draw_echo(c, x, 1340, 1.1, facing=0, ph=t, head_drop=0.6, arm_sway=0.02 * math.sin(t * 1.3))
    def bg(b, t):
        camera(b, 1.08 + 0.1 * ease(prog(lt, 0, DURS[12] + 0.45)), 540, 1050)
        side_room(b, t, hall_light=0.8, behind=behind, shadow_x=x, shadow_len=ease(prog(lt, 0.2, 1.6)))
    def fg(c, t):
        camera(c, 1.08 + 0.1 * ease(prog(lt, 0, DURS[12] + 0.45)), 540, 1050)
        p = default_pose(); p.update(look=(1, -0.2), brow=1.0, blink=0.0)
        draw_character(c, 160, 1990, 1.25, 'leo_sil', p, facing=1)
        draw_character(c, 290, 1990, 0.95, 'max_sil', p, facing=1)
    cine.frame(ctx, t, bg, fg, blur=2, rim=('#FFE9A0', 0.25, 5, -4), shade=False, dust=0.1, vig=0.75)
    red_pulse(ctx, t, 0.1 * ease(prog(lt, 1.0, 2.0)), 1.0)

def sc_mimic(ctx, t):
    """slow push into the doorway; long fingers curl around the frame as Max's voice comes out of the hall"""
    lt = t - S[13]
    x = 560
    def behind(c):
        draw_echo(c, x, 1340, 1.1, facing=0, ph=t, head_drop=0.6, arm_sway=0.0)
    def bg(b, t):
        camera(b, 1.25 + 0.3 * ease(prog(lt, 0, DURS[13] + 0.4)), 560, 950)
        side_room(b, t, hall_light=0.75, behind=behind, shadow_x=x, shadow_len=1.0)
        cr = ease(prog(lt, 0.8, 2.4))                                    # fingers creeping round the frame edge
        dx, dy, dw, dh = DOOR
        if cr > 0:
            echo_fingers(b, dx + dw + 10, 860, reach=cr, side=1, s=1.0)
    cine.frame(ctx, t, bg, None, blur=3, dust=0.1, vig=0.8)
    red_pulse(ctx, t, 0.18, 0.9)

def sc_reveal(ctx, t):
    """close on Max: eyes huge, Leo's hand still clamped over his mouth. Then black."""
    lt = t - S[14]
    def bg(b, t):
        camera(b, 1.5, 600, 1100)
        side_room(b, t, hall_light=0.7)
    def fg(c, t):
        sx, sy = shake_offset(t, 2)
        camera(c, 1.0 + 0.1 * ease(prog(lt, 0, DURS[14] + 0.2)), 540, 980, sx, sy)
        hx, hy = max_front(c, 540, 2620, 2.6, t, look=(0.0, 0.0), brow=1.0, blink=0.0)
        hand_over_mouth(c, hx, hy, 2.6, from_side=-1)
    cine.frame(ctx, t, bg, fg, blur=6, rim=DOOR_RIM, dust=0.15, vig=0.8)
    darken(ctx, 0.08)
    if lt > DURS[14] - 0.1:
        darken(ctx, 0.88)

def sc_end(ctx, t):
    end_card(ctx, EP, t, 'PART 3?', 'BACKROOMS')

TIMELINE = [
    (0, S[1], sc_hook, 1440),
    (S[1], S[2], sc_max_runs, 1000),
    (S[2], S[3], sc_leo_runs, 1000),
    (S[3], S[4], sc_voice, 1500),
    (S[4], S[5], sc_grab, 1000),
    (S[5], S[6], sc_max_whisper, 1720),
    (S[6], S[7], sc_leo_whisper, 1720),
    (S[7], S[8], sc_cover, 1790),
    (S[8], S[9], sc_lights_out, 1500),
    (S[9], S[10], sc_pass, 1680),
    (S[10], S[11], sc_tall, 1500),
    (S[11], S[12], sc_eyes, 1720),
    (S[12], S[13], sc_stop, 1680),
    (S[13], S[14], sc_mimic, 1600),
    (S[14], END + 0.0001, sc_reveal, 1720),
    (END, DUR + 1, sc_end, None),
]

# ---------------------------------------------------------------- audio
def hall_echo(x):
    """long empty-corridor echo: a few decaying taps, slightly darker each time"""
    out = np.concatenate([x, np.zeros(int(1.2 * SR))])
    y = x.copy()
    for k, (d, g) in enumerate(((0.11, 0.45), (0.23, 0.3), (0.37, 0.2), (0.55, 0.12))):
        n = int(d * SR)
        y = np.convolve(y, np.ones(6) / 6, mode='same')
        out[n:n + len(y)] += y * g
    return out * 0.9

def voice_track():
    voice = np.zeros(int(DUR * SR) + SR * 2)
    for i in range(len(DURS)):
        x = load_audio(HERE / 'vo' / f'l{i:02d}.mp3')
        if i in ECHO_LINES:
            x = hall_echo(x)
        if i in (5, 6):
            x = x * 0.85
        j = int(S[i] * SR); voice[j:j + len(x)] += x[:len(voice) - j]
    return voice[:int(DUR * SR) + SR]

def build_sfx():
    tr = Track(DUR)
    rng = np.random.default_rng(12)
    def hum(t0, d, g=0.05, rise=0.0):
        """fluorescent tube buzz: 120 Hz + harmonics; rise>0 makes it swell (the Echo is close)"""
        t = tr.t(d)
        s = (np.sin(2 * np.pi * 120 * t) + 0.5 * np.sin(2 * np.pi * 240 * t) + 0.3 * np.sign(np.sin(2 * np.pi * 360 * t)) * 0.4)
        env = np.minimum(1, t / 0.4) * np.minimum(1, (d - t) / 0.3) * (1 + rise * (t / d) ** 1.5)
        tr.add(t0, s * env * (0.85 + 0.15 * np.sin(2 * np.pi * 0.3 * t)), g)
    def clunk(t0, g=0.22):
        """a fluorescent panel dying: click + low thump"""
        t = tr.t(0.25)
        tr.add(t0, np.sin(2 * np.pi * 1800 * t) * np.exp(-t * 160) + 0.8 * np.sin(2 * np.pi * 70 * t) * np.exp(-t * 18), g)
    def creak(t0, g=0.12):
        t = tr.t(0.5); f = 90 + 40 * np.sin(2 * np.pi * 3 * t)
        tr.add(t0, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 5) * (1 + 0.3 * rng.standard_normal(len(t))), g)
    tr.drone(0, END, 0.07)
    tr.stinger(0.1, 0.85)
    hum(0, S[7], 0.035)
    tr.steps(0, S[4] + 1.7, every=0.15, gain=0.2)                    # running on wet carpet
    tr.heartbeat(S[2], S[4] - S[2] + 1.7, bpm=130, gain=0.4)
    tr.stinger(S[4] + 1.7, 0.7)                                       # the grab
    tr.knock(S[4] + 2.5, 0.35)                                        # crash into the side room
    hum(S[7], S[8] - S[7] + 0.4, 0.05, rise=3.0)                      # buzzing swells
    for k in range(6):                                                # panels dying, far to near
        clunk(S[8] + 0.6 + k * (DURS[8] - 0.6) / 6, 0.12 + 0.03 * k)
    hum(S[8] + DURS[8], END - S[8] - DURS[8], 0.06)
    for k in range(4):                                                # long slow steps
        tr.knock(S[9] + 0.3 + k * 0.9, 0.12)
        creak(S[9] + 0.5 + k * 0.9, 0.06)
    tr.stinger(S[10] + 0.1, 0.55)
    tr.heartbeat(S[10], S[13] - S[10], bpm=96, gain=0.45)
    tr.knock(S[12] + 0.3, 0.2)                                        # it stops
    tr.stinger(S[13] + 0.05, 0.65)
    tr.heartbeat(S[13], END - S[13], bpm=132, gain=0.55)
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
