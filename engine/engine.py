"""
EveryStory animation engine — flat 2D vector style (cairo).
Reusable across episodes: characters (rigged), backgrounds, phone UI,
captions, camera, grain/vignette, frame piping to ffmpeg.

Arm convention (fixes the old "arm comes from the top" bug):
  angle 0      = arm hanging straight down
  angle +pi/2  = arm straight forward (toward facing direction)
  angle +pi    = arm straight up
Angles are interpolated numerically (never wrapped), so raising an arm
always sweeps from below, through forward, upward.
"""
import math, random, subprocess
import cairo
import numpy as np

W, H, FPS = 1080, 1920, 30

# ---------------------------------------------------------------- helpers
def hexc(h, a=1.0):
    h = h.lstrip('#')
    if len(h) == 3:
        h = ''.join(ch * 2 for ch in h)
    return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)

def setc(ctx, c, a=None):
    if isinstance(c, str):
        c = hexc(c)
    if a is not None:
        c = (c[0], c[1], c[2], a)
    ctx.set_source_rgba(*c)

def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))

def lerp(a, b, t):
    return a + (b - a) * t

def ease(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)

def ease_out(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3

def prog(t, t0, t1):
    if t1 <= t0:
        return 1.0 if t >= t1 else 0.0
    return clamp((t - t0) / (t1 - t0))

def rrect(ctx, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()

def circle(ctx, x, y, r):
    ctx.new_sub_path()
    ctx.arc(x, y, r, 0, 2 * math.pi)

def ellipse(ctx, x, y, rx, ry):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(max(rx, 0.01), max(ry, 0.01))
    ctx.new_sub_path()
    ctx.arc(0, 0, 1, 0, 2 * math.pi)
    ctx.restore()

def poly(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()

def vgrad(ctx, x, y, w, h, c1, c2):
    g = cairo.LinearGradient(0, y, 0, y + h)
    g.add_color_stop_rgba(0, *(hexc(c1) if isinstance(c1, str) else c1))
    g.add_color_stop_rgba(1, *(hexc(c2) if isinstance(c2, str) else c2))
    ctx.rectangle(x, y, w, h)
    ctx.set_source(g)
    ctx.fill()

def thick_line(ctx, p1, p2, width, color):
    ctx.save()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(width)
    setc(ctx, color)
    ctx.move_to(*p1)
    ctx.line_to(*p2)
    ctx.stroke()
    ctx.restore()

def glow(ctx, x, y, r, color, alpha=0.5):
    c = hexc(color) if isinstance(color, str) else color
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, c[0], c[1], c[2], alpha)
    g.add_color_stop_rgba(1, c[0], c[1], c[2], 0)
    ctx.set_source(g)
    circle(ctx, x, y, r)
    ctx.fill()

# ---------------------------------------------------------------- characters
LOOKS = {
    'you':  dict(skin='#C68A5E', hair='#2B1D16', hairstyle='short', jacket='#9B2F2F',
                 jacket_dark='#7A2424', pants='#2C3345', shoes='#D9D9D9', pack='#3E6B3F', hood=True),
    'leo':  dict(skin='#D29B6E', hair='#5A3A22', hairstyle='messy', jacket='#3F5F8A',
                 jacket_dark='#324C70', pants='#2A2F3D', shoes='#C9C9C9', pack='#5B4A8A', hood=False),
    'mia':  dict(skin='#B9B4B0', hair='#1E1712', hairstyle='long', jacket='#D9B23A',
                 jacket_dark='#B8952C', pants='#2A2A33', shoes='#3A3A3A', pack=None, hood=True,
                 knocker=True),
    'hale': dict(skin='#C9946C', hair='#9A9A9A', hairstyle='cap', jacket='#6B4E33',
                 jacket_dark='#553D28', pants='#3A3A3A', shoes='#2A2A2A', pack=None, hood=False, beard=True),
}

def knocker_look(base, jacket, pants='#33343A', hair='#3A2E25', style='short'):
    return dict(skin='#A7A6A2', hair=hair, hairstyle=style, jacket=jacket,
                jacket_dark=jacket, pants=pants, shoes='#2A2A2A', pack=None, hood=False, knocker=True)

def default_pose():
    return dict(arm_f=0.08, elbow_f=0.15, arm_b=0.05, elbow_b=0.12, leg_f=0.0, leg_b=0.0,
                tilt=0.0, bob=0.0, blink=0.0, mouth=0.0, look=(1.0, 0.0), hold=None,
                brow=0.0, lean=0.0)

def walk_pose(phase, speed=1.0, run=False):
    p = default_pose()
    amp_l = 0.55 if run else 0.38
    amp_a = 0.9 if run else 0.45
    s = math.sin(phase)
    p['leg_f'] = amp_l * s
    p['leg_b'] = -amp_l * s
    p['arm_f'] = 0.1 - amp_a * s          # opposite to front leg, continuous (no wrap)
    p['arm_b'] = 0.1 + amp_a * s
    p['elbow_f'] = 0.5 if run else 0.25
    p['elbow_b'] = 0.5 if run else 0.25
    p['bob'] = -abs(math.cos(phase)) * (14 if run else 7)
    p['lean'] = 0.12 if run else 0.03
    return p

def blink_at(t, seed=0, period=3.7):
    """returns 0..1 eyelid closure, quick blinks."""
    ph = (t + seed * 1.37) % period
    if ph < 0.12:
        return math.sin(ph / 0.12 * math.pi)
    return 0.0

def talk_at(t, active):
    if not active:
        return 0.0
    return 0.25 + 0.75 * abs(math.sin(t * 14.0)) * (0.6 + 0.4 * math.sin(t * 5.3))

def _arm_points(sh, ang, elb, facing, L1, L2):
    d = facing
    e = (sh[0] + d * math.sin(ang) * L1, sh[1] + math.cos(ang) * L1)
    a2 = ang + elb
    h = (e[0] + d * math.sin(a2) * L2, e[1] + math.cos(a2) * L2)
    return e, h, a2

def draw_arm(ctx, sh, ang, elb, facing, s, look, front=True):
    L1, L2 = 92 * s, 86 * s
    e, h, a2 = _arm_points(sh, ang, elb, facing, L1, L2)
    col = look.get('sleeve', look['jacket']) if front else _darken(look.get('sleeve', look['jacket_dark']), 0.82)
    thick_line(ctx, sh, e, 36 * s, col)
    thick_line(ctx, e, h, 32 * s, col)
    setc(ctx, look['skin'] if front else _darken(look['skin'], 0.85))
    circle(ctx, h[0], h[1], 17 * s)
    ctx.fill()
    return h, a2

def _darken(c, f):
    r, g, b, a = hexc(c) if isinstance(c, str) else c
    return (r * f, g * f, b * f, a)

def draw_leg(ctx, hip, ang, facing, s, look, front=True):
    L = 190 * s
    k = (hip[0] + facing * math.sin(ang) * L * 0.5, hip[1] + math.cos(ang) * L * 0.5)
    knee_bend = max(0.0, -ang) * 0.6 if facing != 0 else 0
    a2 = ang - knee_bend
    f = (k[0] + facing * math.sin(a2) * L * 0.5, k[1] + math.cos(a2) * L * 0.5)
    col = look['pants'] if front else _darken(look['pants'], 0.8)
    thick_line(ctx, hip, k, 40 * s, col)
    thick_line(ctx, k, f, 36 * s, col)
    setc(ctx, look['shoes'] if front else _darken(look['shoes'], 0.8))
    fd = facing if facing != 0 else 0
    ellipse(ctx, f[0] + fd * 12 * s, f[1] + 6 * s, 30 * s if fd else 22 * s, 13 * s)
    ctx.fill()

def draw_head(ctx, hx, hy, s, look, pose, facing):
    R = 70 * s
    ctx.save()
    ctx.translate(hx, hy)
    ctx.rotate(pose['tilt'])
    kn = look.get('knocker', False)
    if look.get('ponytail'):
        setc(ctx, look['hair'])
        ellipse(ctx, -facing * R * 0.95 if facing else 0, -R * 0.1 if facing else -R * 0.9, R * 0.32, R * 0.62)
        ctx.fill()
    # back hair (long)
    if look['hairstyle'] == 'long':
        setc(ctx, look['hair'])
        rrect(ctx, -R * 1.05 - (facing * 10 * s), -R * 0.6, R * 2.1, R * 2.3, R * 0.6)
        ctx.fill()
    # ear
    if facing != 0:
        setc(ctx, _darken(look['skin'], 0.9))
        ellipse(ctx, -facing * R * 0.55, R * 0.08, R * 0.16, R * 0.22)
        ctx.fill()
    # face
    setc(ctx, look['skin'])
    ellipse(ctx, 0, 0, R * 0.92, R)
    ctx.fill()
    # hair
    setc(ctx, look['hair'])
    hs = look['hairstyle']
    if hs in ('short', 'long'):
        # hair volume on top + back of head, then cut the face back out below the fringe line
        ellipse(ctx, -facing * R * 0.10, -R * 0.50, R * 1.0, R * 0.60)
        ctx.fill()
        if facing != 0:
            ellipse(ctx, -facing * R * 0.58, -R * 0.15, R * 0.40, R * 0.48)
            ctx.fill()
        # fringe line: face visible below it (keeps eyes + brows clear)
        ctx.save()
        fr = -R * 0.40
        ctx.move_to(-R * 1.2, fr - R * 0.02 * facing)
        ctx.curve_to(-R * 0.4, fr + R * 0.10 * (1 if facing >= 0 else -1), R * 0.4, fr - R * 0.06, R * 1.2, fr + R * 0.04 * facing)
        ctx.line_to(R * 1.2, R * 1.2); ctx.line_to(-R * 1.2, R * 1.2); ctx.close_path()
        ctx.clip()
        setc(ctx, look['skin'])
        if facing != 0:
            # leave sideburn hair at the back side
            ellipse(ctx, facing * R * 0.08, R * 0.02, R * 0.84, R * 0.98)
        else:
            ellipse(ctx, 0, 0, R * 0.92, R)
        ctx.fill()
        ctx.restore()
        setc(ctx, look['hair'])
    elif hs == 'messy':
        for i, (dx, dy, rr) in enumerate([(-0.5, -0.55, 0.42), (0.0, -0.75, 0.45), (0.45, -0.55, 0.4),
                                          (-0.75, -0.2, 0.32), (0.2, -0.85, 0.3)]):
            ellipse(ctx, (dx - facing * 0.1) * R, dy * R, rr * R, rr * R * 0.9)
            ctx.fill()
    elif hs == 'cap':
        setc(ctx, '#4A3A2A')
        ellipse(ctx, 0, -R * 0.62, R * 0.95, R * 0.45)
        ctx.fill()
        rrect(ctx, (facing * 0.3 - 0.5) * R if facing else -R * 0.6, -R * 0.62, R * 1.3 if facing else R * 1.2, R * 0.2, R * 0.1)
        ctx.fill()
    # beard
    if look.get('beard'):
        setc(ctx, look['hair'])
        ctx.save()
        ellipse(ctx, facing * R * 0.15, R * 0.55, R * 0.62, R * 0.42)
        ctx.fill()
        ctx.restore()
    if look.get('silhouette'):
        ctx.restore()
        return
    # eyes
    ex_off = facing * R * 0.28
    eye_r = R * 0.2
    gap = R * 0.34 if facing != 0 else R * 0.36
    lx, rx_ = ex_off - gap, ex_off + gap
    if facing != 0:
        lx, rx_ = ex_off - gap * 0.75, ex_off + gap * 0.85
    ey = -R * 0.02
    blink = pose['blink'] if not kn else 0.0
    for i, ex in enumerate((lx, rx_)):
        er = eye_r * (0.85 if (facing != 0 and ((facing > 0 and i == 0) or (facing < 0 and i == 1))) else 1.0)
        if kn:
            glow(ctx, ex, ey, er * 3.0, '#FFFFFF', 0.35)
            setc(ctx, '#F4F6F2')
            ellipse(ctx, ex, ey, er, er * 1.05)
            ctx.fill()
        else:
            setc(ctx, '#F7F3EC')
            ellipse(ctx, ex, ey, er, er * (1.0 - 0.95 * blink))
            ctx.fill()
            if blink < 0.6:
                lk = pose['look']
                setc(ctx, '#1A1410')
                circle(ctx, ex + lk[0] * er * 0.45, ey + lk[1] * er * 0.4, er * 0.48)
                ctx.fill()
                setc(ctx, '#FFFFFF', 0.8)
                circle(ctx, ex + lk[0] * er * 0.45 + er * 0.15, ey + lk[1] * er * 0.4 - er * 0.18, er * 0.14)
                ctx.fill()
        # brow
        ctx.save()
        ctx.set_line_width(R * 0.07)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        setc(ctx, _darken(look['hair'], 0.9))
        b = pose['brow']
        inner = 1 if ex > ex_off else -1
        ctx.move_to(ex - er * 1.0, ey - er * 1.55 + (b * er * 0.4 if inner < 0 else -b * er * 0.2))
        ctx.line_to(ex + er * 1.0, ey - er * 1.55 + (b * er * 0.4 if inner > 0 else -b * er * 0.2))
        ctx.stroke()
        ctx.restore()
    if look.get('glasses'):
        ctx.save()
        ctx.set_line_width(R * 0.07)
        setc(ctx, '#1A1A1A')
        for ex in (lx, rx_):
            circle(ctx, ex, ey, eye_r * 1.45); ctx.stroke()
        ctx.move_to(lx + eye_r * 1.45, ey); ctx.line_to(rx_ - eye_r * 1.45, ey); ctx.stroke()
        setc(ctx, '#BFE3FF', 0.18)
        for ex in (lx, rx_):
            circle(ctx, ex, ey, eye_r * 1.4); ctx.fill()
        ctx.restore()
    if pose.get('sweat'):
        setc(ctx, '#BFE7FF', 0.9)
        ellipse(ctx, ex_off + facing * R * 0.75 if facing else R * 0.7, -R * 0.35, R * 0.07, R * 0.12); ctx.fill()
    # nose
    if facing != 0:
        setc(ctx, _darken(look['skin'], 0.88))
        ellipse(ctx, ex_off + facing * R * 0.42, R * 0.22, R * 0.12, R * 0.1)
        ctx.fill()
    # mouth
    mx = ex_off + facing * R * 0.05
    my = R * 0.5
    m = pose['mouth']
    if kn and pose.get('smile', 0) > 0:
        sm = pose['smile']
        ctx.save()
        ctx.set_line_width(R * 0.07)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        setc(ctx, '#3A2020')
        ctx.move_to(mx - R * 0.32, my - R * 0.05)
        ctx.curve_to(mx - R * 0.15, my + R * 0.22 * sm, mx + R * 0.15, my + R * 0.22 * sm, mx + R * 0.32, my - R * 0.05)
        ctx.stroke()
        ctx.restore()
    elif pose.get('smile', 0) > 0.05:
        # happy face (non-infected): a curved smile, or an open grin when mouth > 0.05
        sm = pose['smile']
        if m > 0.05:
            setc(ctx, '#3A1E1A')
            ctx.move_to(mx - R * 0.3, my - R * 0.06)
            ctx.curve_to(mx - R * 0.22, my + R * (0.12 + 0.22 * m), mx + R * 0.22, my + R * (0.12 + 0.22 * m), mx + R * 0.3, my - R * 0.06)
            ctx.close_path(); ctx.fill()
            setc(ctx, '#F4F0EA'); ctx.rectangle(mx - R * 0.24, my - R * 0.06, R * 0.48, R * 0.07); ctx.fill()
        else:
            ctx.save()
            ctx.set_line_width(R * 0.065)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            setc(ctx, '#4A2A22')
            ctx.move_to(mx - R * 0.28, my - R * 0.06)
            ctx.curve_to(mx - R * 0.12, my + R * 0.2 * sm, mx + R * 0.12, my + R * 0.2 * sm, mx + R * 0.28, my - R * 0.06)
            ctx.stroke()
            ctx.restore()
    elif m > 0.05:
        setc(ctx, '#3A1E1A')
        ellipse(ctx, mx, my, R * 0.16, R * 0.05 + R * 0.14 * m)
        ctx.fill()
    else:
        ctx.save()
        ctx.set_line_width(R * 0.06)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        setc(ctx, '#4A2A22')
        ctx.move_to(mx - R * 0.14, my)
        ctx.line_to(mx + R * 0.14, my)
        ctx.stroke()
        ctx.restore()
    ctx.restore()

def draw_character(ctx, x, feet_y, s, look, pose=None, facing=1, flashlight=None):
    """facing: 1 right, -1 left, 0 front. Returns dict of key points."""
    if isinstance(look, str):
        look = LOOKS[look]
    p = default_pose()
    if pose:
        p.update(pose)
    bob = p['bob'] * s
    leg_len = 190 * s
    torso_h = 200 * s
    tw = 128 * s
    hip_y = feet_y - leg_len + bob
    top_y = hip_y - torso_h
    lean = p['lean']
    ctx.save()
    # lean around hips
    ctx.translate(x, hip_y)
    ctx.rotate(lean * (facing if facing else 0))
    ctx.translate(-x, -hip_y)
    pts = {}
    if facing == 0:
        # FRONT VIEW
        sh_l = (x - tw * 0.48, top_y + 30 * s)
        sh_r = (x + tw * 0.48, top_y + 30 * s)
        hip_l = (x - tw * 0.22, hip_y)
        hip_r = (x + tw * 0.22, hip_y)
        ctx.restore(); ctx.save()
        draw_leg(ctx, hip_l, 0.0, 0, s, look)
        draw_leg(ctx, hip_r, 0.0, 0, s, look)
        setc(ctx, look['jacket'])
        rrect(ctx, x - tw / 2, top_y, tw, torso_h + 10 * s, 40 * s)
        ctx.fill()
        if look.get('hood'):
            setc(ctx, look['jacket_dark'])
            ellipse(ctx, x, top_y + 8 * s, tw * 0.38, 22 * s)
            ctx.fill()
        setc(ctx, look['jacket_dark'])
        ctx.rectangle(x - 3 * s, top_y + 30 * s, 6 * s, torso_h - 30 * s)
        ctx.fill()
        draw_arm(ctx, sh_l, p['arm_b'], p['elbow_b'], -1, s, look)
        draw_arm(ctx, sh_r, p['arm_f'], p['elbow_f'], 1, s, look)
        hx, hy = x, top_y - 62 * s
        draw_head(ctx, hx, hy, s, look, p, 0)
        pts['head'] = (hx, hy)
        ctx.restore()
        return pts
    sh = (x + facing * 6 * s, top_y + 32 * s)
    sh_b = (x - facing * 18 * s, top_y + 34 * s)
    hip = (x, hip_y)
    # back arm
    hb, _ = draw_arm(ctx, sh_b, p['arm_b'], p['elbow_b'], facing, s, look, front=False)
    # backpack (behind torso)
    if look.get('pack'):
        setc(ctx, look['pack'])
        rrect(ctx, x - facing * tw * 0.5 - (tw * 0.42 if facing > 0 else -tw * 0.42) * 0 - tw * 0.21 - facing * tw * 0.12,
              top_y + 18 * s, tw * 0.5, torso_h * 0.72, 22 * s)
        ctx.fill()
    # legs
    draw_leg(ctx, (hip[0] - facing * 8 * s, hip[1]), p['leg_b'], facing, s, look, front=False)
    draw_leg(ctx, (hip[0] + facing * 8 * s, hip[1]), p['leg_f'], facing, s, look, front=True)
    # torso
    setc(ctx, look['jacket'])
    rrect(ctx, x - tw / 2, top_y, tw, torso_h + 12 * s, 42 * s)
    ctx.fill()
    if look.get('hood'):
        setc(ctx, look['jacket_dark'])
        ellipse(ctx, x - facing * tw * 0.28, top_y + 14 * s, tw * 0.3, 26 * s)
        ctx.fill()
    if look.get('pack'):
        setc(ctx, _darken(look['pack'], 0.75))
        ctx.set_line_width(9 * s)
        ctx.move_to(x - facing * tw * 0.15, top_y + 10 * s)
        ctx.line_to(x - facing * tw * 0.05, top_y + torso_h * 0.75)
        ctx.stroke()
    # zipper line
    setc(ctx, look['jacket_dark'])
    ctx.rectangle(x + facing * tw * 0.3 - 3 * s, top_y + 34 * s, 6 * s, torso_h - 34 * s)
    ctx.fill()
    # head
    hx, hy = x + facing * 10 * s, top_y - 60 * s
    draw_head(ctx, hx, hy, s, look, p, facing)
    pts['head'] = (hx, hy)
    # front arm (over torso)
    hf, a2 = draw_arm(ctx, sh, p['arm_f'], p['elbow_f'], facing, s, look, front=True)
    pts['hand_f'] = hf
    pts['hand_b'] = hb
    pts['hand_angle'] = a2
    if p.get('hold') == 'phone':
        ctx.save()
        ctx.translate(*hf)
        ctx.rotate(-facing * 0.3)
        setc(ctx, '#1B1E25')
        rrect(ctx, -14 * s, -34 * s, 28 * s, 50 * s, 6 * s)
        ctx.fill()
        setc(ctx, '#9FC3FF', 0.95)
        rrect(ctx, -11 * s, -31 * s, 22 * s, 42 * s, 4 * s)
        ctx.fill()
        ctx.restore()
        glow(ctx, hf[0], hf[1] - 10 * s, 150 * s, '#8DB8FF', 0.28)
    if p.get('hold') == 'flashlight':
        d = facing
        dirx, diry = d * math.sin(a2), math.cos(a2)
        tip = (hf[0] + dirx * 34 * s, hf[1] + diry * 34 * s)
        thick_line(ctx, hf, tip, 18 * s, '#2A2A2A')
        pts['beam'] = (tip, (dirx, diry))
    ctx.restore()
    return pts

def draw_beam(ctx, tip, direction, length=900, spread=0.32, alpha=0.35):
    dx, dy = direction
    ang = math.atan2(dy, dx)
    p1 = (tip[0] + math.cos(ang - spread) * length, tip[1] + math.sin(ang - spread) * length)
    p2 = (tip[0] + math.cos(ang + spread) * length, tip[1] + math.sin(ang + spread) * length)
    g = cairo.RadialGradient(tip[0], tip[1], 0, tip[0], tip[1], length)
    g.add_color_stop_rgba(0, 1, 0.95, 0.75, alpha)
    g.add_color_stop_rgba(1, 1, 0.95, 0.75, 0)
    ctx.move_to(*tip); ctx.line_to(*p1); ctx.line_to(*p2); ctx.close_path()
    ctx.set_source(g)
    ctx.fill()

# ---------------------------------------------------------------- phone UI
def draw_phone_closeup(ctx, t, time_str, cards, shake=0.0, dim=0.0, hands=True):
    """Phone filling the frame like the reference video. cards: list of dict(title, body, color, appear)."""
    vgrad(ctx, 0, 0, W, H, '#05060A', '#0B0E16')
    ox = math.sin(t * 90) * shake * 10
    oy = math.cos(t * 75) * shake * 6
    ctx.save()
    ctx.translate(ox, oy)
    px, py, pw, ph = 150, 210, 780, 1560
    glow(ctx, W / 2, H / 2, 900, '#3A5CA8', 0.18)
    setc(ctx, '#0D0F14')
    rrect(ctx, px - 16, py - 16, pw + 32, ph + 32, 92)
    ctx.fill()
    g = cairo.LinearGradient(0, py, 0, py + ph)
    g.add_color_stop_rgba(0, *hexc('#1D2A55'))
    g.add_color_stop_rgba(1, *hexc('#0E1530'))
    rrect(ctx, px, py, pw, ph, 78)
    ctx.set_source(g)
    ctx.fill()
    # status bar
    ctx.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(30)
    setc(ctx, '#FFFFFF', 0.8)
    ctx.move_to(px + 60, py + 70); ctx.show_text(time_str)
    setc(ctx, '#FFFFFF', 0.8)
    rrect(ctx, px + pw - 120, py + 46, 60, 28, 6); ctx.set_line_width(3); ctx.stroke()
    setc(ctx, '#E5484D')
    rrect(ctx, px + pw - 116, py + 50, 12, 20, 3); ctx.fill()
    # big clock
    ctx.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(190)
    setc(ctx, '#FFFFFF', 0.92)
    ext = ctx.text_extents(time_str)
    ctx.move_to(W / 2 - ext.width / 2 - ext.x_bearing, py + 400)
    ctx.show_text(time_str)
    ctx.set_font_size(36)
    setc(ctx, '#FFFFFF', 0.7)
    sub = 'Sunday, October 13'
    ext = ctx.text_extents(sub)
    ctx.move_to(W / 2 - ext.width / 2, py + 470); ctx.show_text(sub)
    # cards
    cy = py + 560
    for c in cards:
        a = ease_out(prog(t, c['appear'], c['appear'] + 0.35))
        if a <= 0:
            continue
        ctx.save()
        ctx.translate(0, (1 - a) * -60)
        ch = c.get('h', 330)
        setc(ctx, '#F4F4F6', 0.96 * a)
        rrect(ctx, px + 40, cy, pw - 80, ch, 34)
        ctx.fill()
        # header row
        setc(ctx, c.get('color', '#E5484D'), a)
        circle(ctx, px + 95, cy + 58, 22); ctx.fill()
        setc(ctx, '#FFFFFF', a)
        ctx.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        ctx.set_font_size(30)
        ctx.move_to(px + 85, cy + 69); ctx.show_text('!')
        setc(ctx, '#1A1A1A', a)
        ctx.set_font_size(30)
        ctx.move_to(px + 135, cy + 68); ctx.show_text(c['title'])
        ctx.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
        ctx.set_font_size(26)
        setc(ctx, '#777777', a)
        ctx.move_to(px + pw - 150, cy + 68); ctx.show_text('now')
        # body
        yy = cy + 130
        for ln, (txt, col, bold, size) in enumerate(c['body']):
            ctx.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL,
                                 cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
            ctx.set_font_size(size)
            setc(ctx, col, a)
            ctx.move_to(px + 85, yy); ctx.show_text(txt)
            yy += size * 1.45
        ctx.restore()
        cy += ch + 30
    # dim overlay (power off etc.)
    if dim > 0:
        setc(ctx, '#000000', dim)
        rrect(ctx, px, py, pw, ph, 78); ctx.fill()
    ctx.restore()
    if hands:
        setc(ctx, '#B57D55')
        ellipse(ctx, px + 30 + ox, py + ph + 40 + oy, 120, 95); ctx.fill()
        ellipse(ctx, px + pw - 30 + ox, py + ph + 40 + oy, 120, 95); ctx.fill()
        setc(ctx, '#9E6A45')
        ellipse(ctx, px + 70 + ox, py + ph - 10 + oy, 55, 40); ctx.fill()
        ellipse(ctx, px + pw - 70 + ox, py + ph - 10 + oy, 55, 40); ctx.fill()

# ---------------------------------------------------------------- captions
def wrap_text(ctx, text, max_w):
    words = text.split()
    lines, cur = [], ''
    for w_ in words:
        test = (cur + ' ' + w_).strip()
        if ctx.text_extents(test).x_advance <= max_w or not cur:
            cur = test
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines

def draw_caption(ctx, text, dialogue=False, y_center=1180, size=92, alpha=1.0, pop=1.0):
    if not text or alpha <= 0:
        return
    ctx.save()
    ctx.select_font_face('Anton', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
    lines = wrap_text(ctx, text, 900)
    lh = size * 1.12
    y0 = y_center - (len(lines) - 1) * lh / 2
    s = 0.85 + 0.15 * pop
    ctx.translate(W / 2, y_center)
    ctx.scale(s, s)
    ctx.translate(-W / 2, -y_center)
    for i, ln in enumerate(lines):
        ext = ctx.text_extents(ln)
        x = W / 2 - ext.x_advance / 2
        y = y0 + i * lh + size * 0.35
        # shadow
        ctx.move_to(x + 5, y + 7)
        ctx.text_path(ln)
        setc(ctx, '#000000', 0.55 * alpha)
        ctx.fill()
        ctx.move_to(x, y)
        ctx.text_path(ln)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.set_line_width(12)
        setc(ctx, '#0A0A0A', alpha)
        ctx.stroke_preserve()
        setc(ctx, '#FFD84D' if dialogue else '#FFFFFF', alpha)
        ctx.fill()
    ctx.restore()

def caption_for(t, lines):
    """lines: [start, dur, text, is_dialogue]; long lines split into halves by char weight."""
    for st, du, txt, dlg in lines:
        if st <= t < st + du:
            chunks = split_caption(txt)
            total = sum(len(c) for c in chunks)
            acc = st
            for c in chunks:
                d = du * len(c) / total
                if acc <= t < acc + d or c is chunks[-1]:
                    return c, bool(dlg), (t - acc)
                acc += d
    return None, False, 0

def split_caption(txt):
    if len(txt) <= 34:
        return [txt]
    # split at sentence boundary nearest the middle
    mid = len(txt) / 2
    best, bi = None, None
    for i, ch in enumerate(txt):
        if ch in '.?!' and i < len(txt) - 2 and txt[i + 1] == ' ':
            d = abs(i - mid)
            if best is None or d < best:
                best, bi = d, i
    if bi is None:
        return [txt]
    a, b = txt[:bi + 1].strip(), txt[bi + 1:].strip()
    if txt.startswith('"'):
        a, b = a + '"' if not a.endswith('"') else a, ('"' + b) if not b.startswith('"') else b
    return [a, b]

# ---------------------------------------------------------------- post effects
class Post:
    def __init__(self, seed=3):
        rng = np.random.default_rng(seed)
        self.noise = []
        for i in range(6):
            n = rng.integers(0, 255, (H // 2, W // 2), dtype=np.uint8)
            a = np.zeros((H // 2, W // 2, 4), dtype=np.uint8)
            a[..., 0] = n; a[..., 1] = n; a[..., 2] = n; a[..., 3] = 255
            surf = cairo.ImageSurface.create_for_data(memoryview(a), cairo.FORMAT_ARGB32, W // 2, H // 2)
            self.noise.append((surf, a))

    def apply(self, ctx, frame, vignette=0.55, grain=0.045):
        g = cairo.RadialGradient(W / 2, H * 0.45, H * 0.25, W / 2, H * 0.45, H * 0.78)
        g.add_color_stop_rgba(0, 0, 0, 0, 0)
        g.add_color_stop_rgba(1, 0, 0, 0, vignette)
        ctx.rectangle(0, 0, W, H)
        ctx.set_source(g)
        ctx.fill()
        if grain > 0:
            surf = self.noise[frame % len(self.noise)][0]
            ctx.save()
            ctx.scale(2, 2)
            ctx.set_source_surface(surf, 0, 0)
            ctx.get_source().set_filter(cairo.FILTER_FAST)
            ctx.paint_with_alpha(grain)
            ctx.restore()

def camera(ctx, zoom=1.0, cx=W / 2, cy=H / 2, dx=0, dy=0, rot=0.0):
    ctx.translate(W / 2 + dx, H / 2 + dy)
    ctx.rotate(rot)
    ctx.scale(zoom, zoom)
    ctx.translate(-cx, -cy)

def shake_offset(t, amount, freq=38.0):
    if amount <= 0:
        return 0, 0
    return (math.sin(t * freq) * amount + math.sin(t * freq * 1.7) * amount * 0.4,
            math.cos(t * freq * 1.3) * amount * 0.6)

# ---------------------------------------------------------------- render loop
def render(scene_fn, duration, out_path, audio_path=None, crf=20):
    n = int(round(duration * FPS))
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    cmd = ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}',
           '-r', str(FPS), '-i', '-']
    if audio_path:
        cmd += ['-i', audio_path, '-c:a', 'aac', '-b:a', '192k', '-shortest']
    cmd += ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', str(crf), '-pix_fmt', 'yuv420p',
            '-movflags', '+faststart', out_path]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(n):
        t = f / FPS
        ctx.save()
        ctx.set_operator(cairo.OPERATOR_SOURCE)
        ctx.set_source_rgb(0, 0, 0)
        ctx.paint()
        ctx.set_operator(cairo.OPERATOR_OVER)
        scene_fn(ctx, t, f)
        ctx.restore()
        surf.flush()
        proc.stdin.write(bytes(surf.get_data()))
    proc.stdin.close()
    proc.wait()
    return out_path

def render_still(scene_fn, t, out_png):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    ctx.set_source_rgb(0, 0, 0); ctx.paint()
    scene_fn(ctx, t, int(t * FPS))
    surf.write_to_png(out_png)
