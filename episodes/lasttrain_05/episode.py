"""Last Train — Part 5 (FINAL): "Next Stop: Home" (cinematic 2.5D).

Usage (from the repo root, after tools/setup.sh):
  python3 episodes/lasttrain_05/episode.py stills      # QA frames -> out/stills
  python3 episodes/lasttrain_05/episode.py video       # full render + audio mix -> out/final.mp4

Narrator: Callum, second person ("you"). Line 0 is the one-line clarity recap. Lines 7-8 are the guard.
The finale: you trust the guard, walk car after car to the front (the reflected passengers closer in every window),
the driver's cab is empty and the train speeds up, NEXT STOP: HOME; the guard pulls the emergency brake and holds it
("someone has to hold it until it stops... you have somewhere to go"); the doors open on your real station at 5:40 AM,
signal and forty missed calls; he smiles, the doors close; as the train pulls away your reflection is still sitting
inside, waving, the little red shoe in its other hand. End card THE END.
New in metro_sets: guard_standing, guard_back, driver_cab, brake_closeup, clock_board, phone_signal, end_door(label=).
"""
import json, math, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'engine'))
import numpy as np
import cairo
from engine import *
from metro_sets import *
from cine import Episode, Cine, end_card, vignette, render_stills, render_video, load_audio, radio_filter, mix_audio, mux
from sfx import Track, SR

OUT = HERE / 'out'
DURS = json.load(open(HERE / 'vo' / 'durs.json'))
TEXT = json.load(open(HERE / 'lines.json'))
RADIO_LINES = ()
EP = Episode(TEXT, DURS, gaps={0: 0.2, 3: 0.1, 4: 0.15, 5: 0.35, 6: 0.1, 8: 0.15, 9: 0.2, 10: 0.15, 11: 0.4, 12: 0.4,
                               13: 0.2, 14: 0.15})
S, DURS, END, DUR = EP.S, EP.durs, EP.end, EP.dur
cine = Cine()
COLD_RIM = ('#DFF6FF', 0.35, -5, -4)
WARM_RIM = ('#FFD9A0', 0.35, -5, -4)
RECAP_CUT = 0.45               # fraction of line 0: from the train in the tunnel to the guard's face
STOP_CUT = 0.55                # fraction of line 10: from the braking train to the doors opening
SMILE_CUT = 0.45               # fraction of line 13: from his smile to the doors closing
YOU_HEAD = dict(LOOKS['you_m'], pants=NOLEG, shoes=NOLEG)
REFL_RIDERS = [(-30, 1), (250, 0), (830, 3), (1110, 2), (1380, 0)]

def flash(ctx, lt, a=0.25, d=0.12, col='#FFFFFF'):
    if 0 <= lt < d:
        setc(ctx, col, a * (1 - lt / d)); ctx.rectangle(0, 0, W, H); ctx.fill()

def darken(ctx, a):
    if a > 0:
        setc(ctx, '#000000', a); ctx.rectangle(0, 0, W, H); ctx.fill()

def sway(t, a=1.0):
    return (6 * a * math.sin(t * 2.1) + 3 * a * math.sin(t * 5.3), 4 * a * math.sin(t * 3.7), 0.004 * a * math.sin(t * 1.7))

def cam(c, z, cx, cy, t, a=1.0):
    dx, dy, r = sway(t, a)
    camera(c, z, cx, cy, dx, dy, r)

def car_bg(cz=0.0, flicker=0.0, z=1.0, cx=540, cy=960):
    def f(b, t):
        camera(b, z, cx, cy)
        car_interior(b, t, Car(cz=cz), flicker=flicker)
    return f

def cab_bg(z=1.2, cx=540, cy=900, speed=1.6):
    def f(b, t):
        camera(b, z, cx, cy)
        driver_cab(b, t, speed=speed, needle=0.95, seat=False, brake_glow=0.6)
    return f

# ---------------------------------------------------------------- shared pieces
def you_inside(c, t, wave=1.0, shoe=1.0, x=540, seat_y=1180, s=1.3, pale=0.0):
    """the 'you' still sitting on the bench inside the car: right hand waving, left hand holding the red shoe"""
    setc(c, PANEL); c.rectangle(-200, -200, W + 400, H + 400); c.fill()
    setc(c, '#E8F2EA'); c.rectangle(-200, seat_y - 760, W + 400, 20); c.fill()
    setc(c, GLASS); c.rectangle(-200, seat_y - 660, W + 400, 330); c.fill()          # the far window: black tunnel
    setc(c, SEAT_D); c.rectangle(-200, seat_y - 300, W + 400, 300); c.fill()
    setc(c, SEAT); c.rectangle(-200, seat_y - 10, W + 400, 60); c.fill()
    setc(c, '#3A4148'); c.rectangle(-200, seat_y + 50, W + 400, 400); c.fill()
    w = math.sin(t * 7.0) * 0.35 * wave
    p = default_pose()
    p.update(look=(0.0, 0.0), brow=0.0, blink=0.0, smile=0.25,
             arm_f=lerp(0.25, 2.55, ease(wave)), elbow_f=lerp(0.55, 0.35 + w, ease(wave)),
             arm_b=0.35, elbow_b=-1.25)
    draw_seated(c, x, seat_y, s, 'you_m', p, facing=0)
    if shoe > 0:
        # left hand (our left) rests in the lap; the shoe hangs from it
        tw = 128 * s
        sh = (x - tw * 0.48, seat_y - 14 * s - 200 * s + 30 * s)
        a1, a2 = 0.35, 0.35 - 1.25
        e = (sh[0] - math.sin(a1) * 92 * s, sh[1] + math.cos(a1) * 92 * s)
        hx, hy = e[0] - math.sin(a2) * 86 * s, e[1] + math.cos(a2) * 86 * s
        c.push_group()
        kid_shoe(c, hx + 10 * s, hy + 70 * s, 0.42 * s, wet=0.0, t=t)
        c.pop_group_to_source(); c.paint_with_alpha(shoe)
        setc(c, LOOKS['you']['skin']); circle(c, hx, hy, 17 * s); c.fill()
    if pale > 0:
        setc(c, '#BFD6E8', pale); c.rectangle(-200, -200, W + 400, H + 400); c.fill()

def train_window_scene(ctx, t, car_x, inside_fn, platform=True, tunnel_a=1.0):
    """from the platform: the lit train sliding left, one window showing inside_fn"""
    def inside(c, t, x0, y0, w, h, k):
        if k == 1:
            c.save(); c.translate(x0 - 40, y0 - 120); c.scale(0.27, 0.27); inside_fn(c, t); c.restore()
        else:
            setc(c, PANEL); c.rectangle(x0, y0, w, h); c.fill()
            setc(c, SEAT); c.rectangle(x0, y0 + h * 0.7, w, h * 0.3); c.fill()
    train_tunnel(ctx, t, speed=0.0, inside=inside, car_x=car_x)
    if platform:
        vgrad(ctx, -200, 1470, W + 400, 500, '#6E7272', '#5A5E5E')
        setc(ctx, SAFETY); ctx.rectangle(-200, 1470, W + 400, 46); ctx.fill()
        setc(ctx, '#D7D7D0'); ctx.rectangle(-200, 1516, W + 400, 14); ctx.fill()

# ---------------------------------------------------------------- scenes
def sc_recap(ctx, t):
    """the lit train racing through black... then the guard, the only one who knows the way off"""
    lt = t - S[0]
    d = DURS[0]
    if lt < RECAP_CUT * d:
        def bg(b, t):
            dx, dy, r = sway(t, 1.2)
            camera(b, lerp(1.25, 1.4, ease(prog(lt, 0, RECAP_CUT * d))), 560, 1080, dx, dy, r)
            train_tunnel(b, t, speed=1.4)
        cine.frame(ctx, t, bg, None, blur=1, dust=0.0, vig=0.9)
    else:
        u = lt - RECAP_CUT * d
        k = ease(prog(u, 0, d * (1 - RECAP_CUT) + 0.2))
        def fg(c, t):
            camera(c, lerp(1.05, 1.15, k), 540, 1240)
            guard_bust(c, 540, 2520, 3.0, look=(0.0, 0.0), brow=1.0, t=t, tears=0.5, blink=blink_at(t, 4, 3.3))
        cine.frame(ctx, t, car_bg(cz=1.0, z=1.3), fg, blur=8, rim=COLD_RIM, dust=0.12, vig=0.9)
        flash(ctx, u, 0.35, 0.12)

def sc_follow(ctx, t):
    """down the car toward the front, the guard walking ahead of you"""
    lt = t - S[1]
    d = DURS[1] + 0.12
    k = prog(lt, 0, d)
    cz = lerp(0.0, 9.0, k)
    def bg(b, t):
        dx, dy, r = sway(t, 0.7)
        camera(b, 1.0, 540, 960, dx, dy, r)
        car = Car(cz=cz)
        car_interior(b, t, car, end_door_glow=0.2 + 0.1 * math.sin(t * 4), sign=('FRONT CAR', ''))
        gz = cz + 3.2
        sx, sy = car.P(0.05, YF, gz)
        guard_back(b, sx, sy, car.scale(gz), phase=t * 7.5)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.15, vig=0.9)

def refl_walk(c, t, close=0.0, eyes=1.0):
    """the side window: you walking past, and the riders on the bench behind you — closer every time"""
    setc(c, '#A8B4B4'); c.rectangle(0, 0, W, H); c.fill()
    setc(c, '#E8F2EA'); c.rectangle(-100, 300, W + 200, 22); c.fill()
    setc(c, '#1A2228'); c.rectangle(-100, 420, W + 200, 300); c.fill()
    setc(c, '#3D6E9E'); c.rectangle(-100, 720, W + 200, 360); c.fill()
    for i, (x, kind) in enumerate(REFL_RIDERS):
        xx = lerp(x, 540 + (x - 540) * 0.42, close)
        draw_passenger(c, xx, 1075, 1.25, 0, lift=1.0, eyes=eyes, kind=kind, col=PASSENGER_COLS[i % len(PASSENGER_COLS)])
    p = walk_pose(t * 7.5); p.update(look=(0.0, 0.0), brow=1.0)
    draw_character(c, 540, 1380, 1.3, 'you_m', p, facing=0)

def sc_closer(ctx, t):
    """window after window: the reflected passengers sit a little closer each time"""
    lt = t - S[2]
    d = DURS[2] + 0.12
    step = min(2, int(lt / (d / 3)))
    u = lt - step * d / 3
    close = [0.0, 0.5, 1.0][step]
    def refl(c, t):
        refl_walk(c, t, close=close)
    def bg(b, t):
        cam(b, lerp(1.6, 1.7, prog(u, 0, d / 3)) + 0.1 * step, 540, 760, t, 0.5)
        bench_wall(b, t, reflection=refl, refl_a=0.75, streaks=0.5, poles=False, flicker=0.25 if step == 2 else 0.0)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.08, vig=0.92)
    flash(ctx, u, 0.25, 0.1)

def sc_cabdoor(ctx, t):
    """the last door: DRIVER'S CAB. It slides open on the cab"""
    lt = t - S[3]
    d = DURS[3] + 0.1
    k = prog(lt, d * 0.4, d * 1.0)
    def behind(c, t):
        c.save(); camera(c, 0.55, 540, 1000)
        driver_cab(c, t, speed=1.2, needle=0.75)
        c.restore()
    def bg(b, t):
        dx, dy, r = sway(t, 0.4)
        camera(b, lerp(1.0, 1.08, ease(prog(lt, 0, d))), 540, 1000, dx, dy, r)
        end_door(b, t, k, behind=behind, label="DRIVER'S CAB")
    cine.frame(ctx, t, bg, None, blur=1, dust=0.15, vig=0.9)

def sc_empty(ctx, t):
    """nobody in the seat; the needle climbing, the tunnel coming faster"""
    lt = t - S[4]
    d = DURS[4] + 0.15
    k = ease(prog(lt, 0, d))
    sp = lerp(1.0, 2.2, k)
    def bg(b, t):
        sx, sy = shake_offset(t, 3 + 5 * k)
        camera(b, lerp(1.0, 1.12, k), 540, 1100, sx, sy)
        driver_cab(b, t, speed=sp, needle=lerp(0.55, 0.95, k))
    cine.frame(ctx, t, bg, None, blur=1, dust=0.15, vig=0.92)

def sc_screen(ctx, t):
    lt = t - S[5]
    d = DURS[5] + 0.35
    gl = 0.5 if lt < 0.6 else (0.25 if (t * 7) % 1 < 0.15 else 0.0)
    def bg(b, t):
        sx, sy = shake_offset(t, 4)
        camera(b, lerp(1.0, 1.12, ease(prog(lt, 0, d))), 540, 850, sx, sy)
        led_sign(b, t, 'NEXT STOP: HOME', '', glitch=gl, flick=0.0 if 0.25 < lt < 0.4 else 1.0)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.1, vig=0.95)

def sc_point(ctx, t):
    lt = t - S[6]
    d = DURS[6] + 0.1
    def bg(b, t):
        sx, sy = shake_offset(t, 4)
        camera(b, lerp(1.0, 1.06, ease(prog(lt, 0, d))), 540, 1050, sx, sy)
        brake_closeup(b, t, pull=0.0, point=prog(lt, 0.1, d * 0.55))
    cine.frame(ctx, t, bg, None, blur=1, dust=0.12, vig=0.92)

def sc_hold(ctx, t):
    """'Someone has to hold it until it stops.'"""
    lt = t - S[7]
    d = DURS[7] + 0.12
    k = ease(prog(lt, 0, d))
    def fg(c, t):
        camera(c, lerp(1.05, 1.12, k), 540, 1240)
        guard_bust(c, 540, 2520, 3.0, look=(0.0, 0.0), brow=1.0, mouth=talk_at(t, lt < DURS[7] - 0.2) * 0.4, t=t, tears=0.4,
                   blink=blink_at(t, 2, 2.9))
    cine.frame(ctx, t, cab_bg(), fg, blur=8, rim=('#FF8A6A', 0.3, -5, -4), dust=0.12, vig=0.9)

def sc_somewhere(ctx, t):
    """'...but you have somewhere to go.' — the first smile"""
    lt = t - S[8]
    d = DURS[8] + 0.15
    k = ease(prog(lt, 0, d))
    sm = ease(prog(lt, d * 0.55, d * 0.85))
    lx = 0.35 if 0.4 < lt < 1.3 else 0.0
    def fg(c, t):
        camera(c, lerp(1.12, 1.3, k), 540, 1240)
        guard_bust(c, 540, 2520, 3.0, look=(lx, 0.0), brow=lerp(1.0, 0.3, sm), mouth=talk_at(t, lt < DURS[8] - 0.2) * 0.35,
                   t=t, tears=0.4, blink=blink_at(t, 5, 3.1))
    cine.frame(ctx, t, cab_bg(), fg, blur=8, rim=('#FF8A6A', 0.3, -5, -4), dust=0.12, vig=0.92)

def sc_pull(ctx, t):
    """his hand closes on the red handle, drags it down, holds it"""
    lt = t - S[9]
    d = DURS[9] + 0.2
    gr = prog(lt, 0.0, d * 0.35)
    pl = prog(lt, d * 0.35, d * 0.6)
    hit = S[9] + d * 0.6
    def bg(b, t):
        sx, sy = shake_offset(t, 4 + 18 * max(0, 1 - abs(t - hit) * 2)) if t > hit - 0.1 else shake_offset(t, 4)
        camera(b, lerp(1.0, 1.1, ease(prog(lt, 0, d))), 540, 1050, sx, sy)
        brake_closeup(b, t, pull=pl, grip=gr, glow_a=0.6 + 0.4 * ease(pl))
    cine.frame(ctx, t, bg, None, blur=1, dust=0.2, vig=0.92)
    flash(ctx, t - hit, 0.45, 0.15, '#FF4A3A')

def sc_stop(ctx, t):
    """sparks off the rails, the train dragging to a stop... then the doors open on light"""
    lt = t - S[10]
    d = DURS[10] + 0.15
    if lt < STOP_CUT * d:
        u = prog(lt, 0, STOP_CUT * d)
        sp = lerp(1.4, 0.0, ease_out(u))
        def bg(b, t):
            sx, sy = shake_offset(t, 14 * (1 - u))
            camera(b, 1.3, 560, 1080, sx, sy)
            train_tunnel(b, S[10] + (lt - lt * lt / (2 * STOP_CUT * d)), speed=1.4)
            rng = np.random.default_rng(int(t * 30))
            for _ in range(int(40 * (1 - u))):                       # brake sparks under the wheels
                for wx in (120, 540, 960):
                    px, py = -80 + wx + rng.uniform(-40, 40), 1450
                    setc(b, '#FFD27A', 0.9); b.set_line_width(3)
                    b.move_to(px, py); b.line_to(px + rng.uniform(60, 220), py + rng.uniform(-90, 10)); b.stroke()
            glow(b, 540, 1450, 600, '#FFB24A', 0.3 * (1 - u))
        cine.frame(ctx, t, bg, None, blur=1, dust=0.1, vig=0.9)
    else:
        u = lt - STOP_CUT * d
        k = prog(u, 0.15, d * (1 - STOP_CUT) * 0.9)
        def behind(c, t):
            platform_wall(c, t, sign=False, lights_out=0.0)
            clock_board(c, t, 330, 640, 420, 160, '05:40')
            setc(c, '#FFC88A', 0.12); c.rectangle(-W, -H, W * 3, H * 3); c.fill()
        def bg(b, t):
            camera(b, lerp(1.05, 1.12, ease(prog(u, 0, 2))), 540, 1050)
            side_doors(b, t, k, behind=behind)
        cine.frame(ctx, t, bg, None, blur=1, dust=0.2, vig=0.85)
        glow(ctx, 540, 1000, 700, '#FFE6C0', 0.15 * ease(k))

def sc_station(ctx, t):
    """your real station: lights on, the clock at 05:40"""
    lt = t - S[11]
    d = DURS[11] + 0.4
    k = ease(prog(lt, 0, d))
    def bg(b, t):
        camera(b, lerp(1.0, 1.15, k), 540, 900)
        platform_wall(b, t, sign=False, lights_out=0.0)
        clock_board(b, t, 330, 640, 420, 160, '05:40')
        setc(b, '#FFC88A', 0.12); b.rectangle(-W, -H, W * 3, H * 3); b.fill()
    cine.frame(ctx, t, bg, None, blur=1, dust=0.15, vig=0.8)

def sc_phone(ctx, t):
    lt = t - S[12]
    d = DURS[12] + 0.4
    t0 = S[12] + 0.6
    def bg(b, t):
        sx, sy = shake_offset(t, 1.5)
        camera(b, lerp(1.0, 1.06, ease(prog(lt, 0, d))), 540, 960, sx, sy)
        phone_signal(b, t, time_str='5:40', date_str='Thursday, December 3',
                     notes=[(t0, 'Mom', 'now', '40 missed calls'), (t0 + 0.8, 'Mom', 'now', 'where are you?? please call me')])
    cine.frame(ctx, t, bg, None, blur=1, dust=0.05, vig=0.85)

def guard_in_door(c, t, smile=1.0, wave=0.0):
    car_interior(c, t, Car(cz=-2.0, cy=1050))
    w = math.sin(t * 6) * 0.3 * wave
    guard_standing(c, 540, 1760, 2.2, pose=dict(smile=0.6 * smile, brow=0.2, look=(0, 0), blink=blink_at(t, 7, 3.5),
                                                 arm_f=lerp(0.08, 2.5, ease(wave)), elbow_f=lerp(0.15, 0.3 + w, ease(wave))),
                   tears=0.2, red=0.5, t=t)

def sc_close(ctx, t):
    """he smiles... and the doors close between you"""
    lt = t - S[13]
    d = DURS[13] + 0.2
    if lt < SMILE_CUT * d:
        k = ease(prog(lt, 0, SMILE_CUT * d))
        def fg(c, t):
            camera(c, lerp(1.1, 1.18, k), 540, 1240)
            guard_bust(c, 540, 2520, 3.0, look=(0, 0), brow=0.2, t=t, tears=0.25, red=0.6, blink=0.0)
            # a small, tired smile drawn over the bust's neutral mouth
            hx, hy = 540, 2520 - 390 * 3.0 - 62 * 3.0
            setc(c, '#5A3020'); c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.arc(hx, hy + 70 * 3.0 * 0.18, 70 * 3.0 * 0.26, 0.2 * math.pi, 0.8 * math.pi); c.stroke()
        cine.frame(ctx, t, car_bg(cz=1.0, z=1.3), fg, blur=8, rim=WARM_RIM, dust=0.1, vig=0.9)
    else:
        u = lt - SMILE_CUT * d
        k = 1 - ease(prog(u, 0.2, d * (1 - SMILE_CUT) * 0.9))
        def bg(b, t):
            camera(b, 1.02, 540, 1050)
            side_doors(b, t, k, behind=lambda c, t: guard_in_door(c, t, wave=prog(u, 0.0, 0.6)), warn=1.0)
        cine.frame(ctx, t, bg, None, blur=1, dust=0.15, vig=0.88)

def sc_leave(ctx, t):
    """from the platform: the train pulls away; in one window, you, still sitting, waving"""
    lt = t - S[14]
    d = DURS[14] + 0.15
    u = prog(lt, 0.4, d + 1.5)
    car_x = -80 - 900 * u * u
    def inside(c, t):
        you_inside(c, t, wave=prog(lt, d * 0.55, d * 0.75), shoe=0.0)
    def bg(b, t):
        camera(b, lerp(1.0, 1.1, ease(prog(lt, 0, d))), 560, 1050)
        train_window_scene(b, t, car_x, inside)
    cine.frame(ctx, t, bg, None, blur=1, dust=0.1, vig=0.9)

def sc_shoe(ctx, t):
    """close on the window: your reflection waving... and the little red shoe in its other hand"""
    lt = t - S[15]
    d = DURS[15]
    k = ease(prog(lt, 0, d))
    def bg(b, t):
        camera(b, lerp(1.15, 1.7, k), lerp(540, 470, k), lerp(1000, 1300, k))
        b.save(); b.translate(-120 * prog(lt, 0, d + 1.0), 0)
        setc(b, '#8E979D'); b.rectangle(-400, -400, W + 1600, H + 800); b.fill()
        vgrad(b, -400, 1500, W + 1600, 400, '#6A7378', '#4C5458')
        setc(b, '#C23B32'); b.rectangle(-400, 1560, W + 1600, 34); b.fill()
        b.save(); rrect(b, 90, 260, 900, 1200, 60); b.clip()
        you_inside(b, t, wave=1.0, shoe=1.0, x=540, seat_y=1180, s=1.3)
        g = cairo.LinearGradient(90, 260, 990, 1460)
        g.add_color_stop_rgba(0, 1, 1, 1, 0.10); g.add_color_stop_rgba(0.45, 1, 1, 1, 0.0); g.add_color_stop_rgba(0.5, 1, 1, 1, 0.08)
        g.add_color_stop_rgba(0.56, 1, 1, 1, 0.0)
        b.rectangle(0, 0, W, H); b.set_source(g); b.fill()
        b.restore()
        setc(b, '#5E676C'); b.set_line_width(26); rrect(b, 90, 260, 900, 1200, 60); b.stroke()
        b.restore()
    cine.frame(ctx, t, bg, None, blur=1, dust=0.08, vig=0.95)
    if lt > d + 0.05:
        darken(ctx, 1.0)

def sc_end(ctx, t):
    end_card(ctx, EP, t, 'THE END', 'LAST TRAIN')

TIMELINE = [
    (0, S[1], sc_recap, 1600),
    (S[1], S[2], sc_follow, 1600),
    (S[2], S[3], sc_closer, 1600),
    (S[3], S[4], sc_cabdoor, 1600),
    (S[4], S[5], sc_empty, 1640),
    (S[5], S[6], sc_screen, 1600),
    (S[6], S[7], sc_point, 1700),
    (S[7], S[8], sc_hold, 1650),
    (S[8], S[9], sc_somewhere, 1650),
    (S[9], S[10], sc_pull, 1700),
    (S[10], S[11], sc_stop, 1640),
    (S[11], S[12], sc_station, 1500),
    (S[12], S[13], sc_phone, 1800),
    (S[13], S[14], sc_close, 1650),
    (S[14], S[15], sc_leave, 1700),
    (S[15], END + 0.0001, sc_shoe, 1700),
    (END, DUR + 1, sc_end, None),
]

# ---------------------------------------------------------------- audio
def voice_track():
    voice = np.zeros(int(DUR * SR) + SR * 2)
    for i in range(len(DURS)):
        x = load_audio(HERE / 'vo' / f'l{i:02d}.mp3')
        if i in RADIO_LINES:
            x = radio_filter(x, 300, 3400)
        j = int(S[i] * SR); voice[j:j + len(x)] += x[:len(voice) - j]
    return voice[:int(DUR * SR) + SR]

def build_sfx():
    tr = Track(DUR)
    rng = np.random.default_rng(55)
    def rumble(t0, d, g=0.25, cut=120):
        t = tr.t(d)
        n = tr.lowpass(rng.standard_normal(len(t)), cut) * 9
        tr.add(t0, n * (0.8 + 0.2 * np.sin(2 * np.pi * 0.4 * t)) * np.minimum(1, t / 0.5) * np.minimum(1, (d - t) / 0.5), g)
    def clack(t0, g=0.3):
        for off in (0, 0.11):
            t = tr.t(0.12)
            tr.add(t0 + off, (np.sin(2 * np.pi * 70 * t) + tr.lowpass(rng.standard_normal(len(t)), 6) * 1.5) * np.exp(-t * 35), g)
    def hum(t0, d, g=0.04):
        t = tr.t(d)
        tr.add(t0, (np.sin(2 * np.pi * 120 * t) + 0.4 * np.sin(2 * np.pi * 240 * t)) * np.minimum(1, t / 0.4), g)
    def thunk(t0, g=0.4):
        t = tr.t(0.3)
        tr.add(t0, (np.sin(2 * np.pi * 55 * t) + tr.lowpass(rng.standard_normal(len(t)), 10)) * np.exp(-t * 18), g)
    def hiss(t0, d, g=0.3):
        t = tr.t(d)
        tr.add(t0, rng.standard_normal(len(t)) * np.exp(-t * 3.5) * np.minimum(1, t / 0.03), g)
    def slide(t0, d, g=0.2):
        t = tr.t(d)
        tr.add(t0, tr.lowpass(rng.standard_normal(len(t)), 30) * 3 * np.sin(np.pi * t / d), g)
    def chime(t0, g=0.25):
        for off, f in ((0, 659.3), (0.42, 523.3)):
            t = tr.t(1.1)
            tr.add(t0 + off, (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t)) * np.exp(-t * 3.5), g)
    def screech(t0, d, g=0.25):
        """steel on steel: a falling, rough squeal"""
        t = tr.t(d)
        f = 2400 - 1400 * t / d
        ph = 2 * np.pi * np.cumsum(f) / SR
        x = np.sin(ph) * (0.6 + 0.4 * np.sin(2 * np.pi * 13 * t)) + 0.4 * tr.lowpass(rng.standard_normal(len(t)), 3000)
        tr.add(t0, x * np.minimum(1, t / 0.08) * np.minimum(1, (d - t) / 0.4), g)
    def buzz(t0, n=2, g=0.12):
        for k in range(n):
            t = tr.t(0.35)
            tr.add(t0 + k * 0.8, np.sign(np.sin(2 * np.pi * 180 * t)) * np.exp(-t * 4) * (np.sin(2 * np.pi * 9 * t) > 0), g)
    stop = S[10] + STOP_CUT * (DURS[10] + 0.15)
    tr.drone(0, stop, 0.06)
    hum(0, END, 0.03)
    rumble(0, stop + 0.4, 0.22)
    k = 0.4; gap = 0.9
    while k < S[9] + DURS[9] * 0.6:                                    # the clacks get faster as it speeds up
        clack(k, 0.15)
        if S[4] < k:
            gap = max(0.42, gap * 0.94)
        k += gap
    tr.stinger(S[0] + RECAP_CUT * DURS[0], 0.5)
    tr.heartbeat(S[3], S[9] - S[3], bpm=120, gain=0.35)
    slide(S[3] + (DURS[3] + 0.1) * 0.4, DURS[3] * 0.6, 0.25)
    tr.stinger(S[4] + 0.2, 0.6)
    chime(S[5] + 0.1, 0.18)
    pull = S[9] + (DURS[9] + 0.2) * 0.6
    thunk(pull, 0.7)
    tr.stinger(pull, 0.8)
    screech(pull, stop - pull + 0.3, 0.35)
    hiss(stop + 0.2, 1.0, 0.3)                                         # doors
    chime(S[11] + 0.1, 0.15)
    buzz(S[12] + 0.6, 2, 0.1)
    closing = S[13] + SMILE_CUT * (DURS[13] + 0.2)
    chime(closing, 0.18)
    hiss(closing + 0.2, 0.6, 0.25); thunk(closing + 0.2 + (DURS[13] + 0.2) * (1 - SMILE_CUT) * 0.9, 0.4)
    dep = S[14] + 0.4
    rumble(dep, END - dep + 1.0, 0.18)
    k = dep + 0.8; gap = 1.5
    while k < END:
        clack(k, 0.12); gap = max(0.6, gap * 0.85); k += gap
    tr.stinger(S[15], 0.8)
    tr.stinger(END + 0.1, 1.0)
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
