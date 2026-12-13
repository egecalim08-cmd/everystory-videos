"""In This Town — "Everyone's IQ is low" (Blok Kasaba set, standalone video).

Narrator: Liam (TX3LPaxmHKxFdv7VOQHJ), sped up +7% (asetrate 1.07). Same block-town 3D engine as inthistown_01.
Usage (repo root):
  python3 episodes/inthistown_iq/episode.py stills [t ...]
  python3 episodes/inthistown_iq/episode.py video
"""
import json, math, os, sys, subprocess
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'engine'))
import numpy as np
import cairo
from engine import W, H, FPS, setc, clamp, lerp, ease, ease_out, prog, glow, hexc
from block_sets import *
from block_sets import S as Sc
from cine import Episode, grade, load_audio, mix_audio, mux
from sfx import Track, SR

OUT = HERE / 'out'
DURS = json.load(open(HERE / 'vo' / 'durs.json'))
TEXT = ["In this town, everyone's IQ is... low. Really low.",
        "Our mailman delivers the letters... then mails the mailbox.",
        "Mr. Lee waters his plastic plants every day. Still not growing.",
        "The smartest kid at school thinks Wi-Fi is a fish.",
        "Our traffic light only has green. Nobody wanted to stop.",
        "But me? My IQ is 160.",
        "So the town made me mayor.",
        "On my first day, I fixed the traffic light.",
        "Everyone stopped... and never moved again. They're still waiting for green.",
        "So the town voted... and fired me.",
        "The new mayor is a pigeon.",
        "And honestly? Things are going great.",
        "What's your IQ? Be honest... in the comments."]
EP = Episode(TEXT, DURS, gaps={4: 0.2, 5: 0.25, 8: 0.25, 9: 0.2, 10: 0.2, 11: 0.25}, tail=2.0)
S, DURS = EP.S, EP.durs
END = EP.vo_end + 0.25
DUR = round((END + 1.8) * FPS) / FPS
comp = BlockComp()
PI = math.pi

LOOKS['me'] = dict(LOOKS['you'], glasses=True)
LOOKS['me_mayor'] = dict(LOOKS['you'], glasses=True, sash='#C8323A', hat='top', hat_col='#151515', hood=False)
LOOKS['lee'] = dict(LOOKS['oldman'])

# ---------------------------------------------------------------- captions
CAPS = []
for i, txt in enumerate(TEXT):
    for a, b, c in chunk_times(chunk_words(txt), S[i], DURS[i]):
        CAPS.append((a, b, c, False))

def caption_at(t):
    for a, b, c, d in CAPS:
        if a <= t < b + 0.05:
            return a, c, d
    return None

def cap_t(i, word):
    for a, b, c, d in CAPS:
        if S[i] - 0.01 <= a < S[i] + DURS[i] and word.lower() in c.lower():
            return a
    return S[i]

_cache = {}
def static(key, fn):
    if key not in _cache:
        _cache[key] = fn()
    return _cache[key]

def street_world(light=None, sky='day'):
    w = World(light or DAY, sky)
    w.grounds.append(static('ground', street_ground))
    w.add(static('town', lambda: town_street(0.0)))
    return w

def flash(ctx, lt, a=0.25, d=0.1, col=(1, 1, 1)):
    if 0 <= lt < d:
        ctx.set_source_rgba(col[0], col[1], col[2], a * (1 - lt / d)); ctx.rectangle(0, 0, W, H); ctx.fill()

# ---------------------------------------------------------------- 2D overlay helpers
def text2d(ctx, txt, x, y, size=70, col=(1, 0.86, 0.15), a=1.0, outline=14, rot=0.0, scale=1.0):
    ctx.save()
    ctx.select_font_face('Poppins ExtraBold', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(size)
    e = ctx.text_extents(txt)
    ctx.translate(x, y); ctx.rotate(rot); ctx.scale(scale, scale)
    ctx.move_to(-e.x_advance / 2, e.height / 2)
    ctx.text_path(txt)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_source_rgba(0, 0, 0, a); ctx.set_line_width(outline); ctx.stroke_preserve()
    ctx.set_source_rgba(col[0], col[1], col[2], a); ctx.fill()
    ctx.restore()

def qmarks(ctx, cam, heads, t):
    """bobbing yellow question marks above heads (world points)"""
    for k, hp in enumerate(heads):
        P = np.array(hp, float) + np.array([0, 1.9 + 0.25 * math.sin(t * 4 + k * 1.7), 0])
        if cam.depth(P) < 1:
            continue
        s = cam.proj(P)
        sz = clamp(1500 / max(cam.depth(P), 1), 70, 150)
        text2d(ctx, '?', s[0], s[1], sz, rot=0.15 * math.sin(t * 3 + k))

def bubble(ctx, x, y, txt, a=1.0, size=64):
    ctx.save()
    ctx.select_font_face('Poppins ExtraBold', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(size)
    e = ctx.text_extents(txt)
    w, h = e.x_advance + 70, size + 50
    x = clamp(x, w / 2 + 30, W - w / 2 - 30); y = clamp(y, h / 2 + 200, H)
    ctx.translate(x, y)
    ctx.set_source_rgba(0, 0, 0, a)
    ctx.new_path(); ctx.arc(0, 0, 1, 0, 0)
    r = 34
    ctx.new_sub_path()
    for (cx, cy, a0) in ((w / 2 - r, -h / 2 + r, -PI / 2), (w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, PI / 2), (-w / 2 + r, -h / 2 + r, PI)):
        ctx.arc(cx, cy, r, a0, a0 + PI / 2)
    ctx.close_path()
    ctx.move_to(-30, h / 2 - 2); ctx.line_to(-60, h / 2 + 50); ctx.line_to(5, h / 2 - 2)
    ctx.set_line_width(14); ctx.set_source_rgba(0, 0, 0, a); ctx.stroke_preserve()
    ctx.set_source_rgba(1, 1, 1, a); ctx.fill()
    ctx.move_to(-e.x_advance / 2, e.height / 2 - 6); ctx.text_path(txt)
    ctx.set_source_rgba(0.1, 0.1, 0.12, a); ctx.fill()
    ctx.restore()

def confetti(ctx, t, n=70, seed=3):
    rng = np.random.default_rng(seed)
    cols = [(1, .3, .35), (1, .85, .2), (.3, .75, 1), (.4, .9, .45), (.85, .45, 1)]
    for k in range(n):
        x0 = rng.uniform(0, W); sp = rng.uniform(260, 520); ph = rng.uniform(0, 1)
        y = ((t * sp + ph * (H + 200)) % (H + 200)) - 100
        x = x0 + 40 * math.sin(t * 3 + k)
        c = cols[k % 5]
        ctx.save(); ctx.translate(x, y); ctx.rotate(t * 5 + k)
        ctx.set_source_rgba(c[0], c[1], c[2], 1); ctx.rectangle(-9, -5, 18, 10); ctx.fill(); ctx.restore()

def stamp(ctx, txt, lt, col=(0.85, 0.12, 0.15)):
    if lt < 0:
        return
    s = 1 + 1.6 * (1 - ease(clamp(lt / 0.16)))
    ctx.save(); ctx.translate(W / 2, H * 0.36); ctx.rotate(-0.18); ctx.scale(s, s)
    ctx.select_font_face('Poppins ExtraBold', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(170); e = ctx.text_extents(txt)
    ctx.set_source_rgba(*col, 0.95); ctx.set_line_width(16)
    ctx.rectangle(-e.x_advance / 2 - 40, -e.height / 2 - 50, e.x_advance + 80, e.height + 100); ctx.stroke()
    ctx.move_to(-e.x_advance / 2, e.height / 2); ctx.text_path(txt); ctx.fill()
    ctx.restore()

# ---------------------------------------------------------------- props
GREEN, RED, YEL, OFF = '#4CFF6A', '#FF3B30', '#FFD23F', '#2A2E36'
def traffic_light(x, z, state='green3', yaw=0.0):
    xf = T(x, 0, z) * Rot(ry(yaw))
    out = [box(xf, (0.45, 6.2, 0.45), '#3D4250', center=(0, 3.1, 0)),
           box(xf, (1.3, 3.4, 1.0), '#22252C', center=(0, 7.6, 0))]
    cols = {'green3': (GREEN, GREEN, GREEN), 'red': (RED, OFF, OFF), 'green': (OFF, OFF, GREEN), 'yellow': (OFF, YEL, OFF)}[state]
    for k, c in enumerate(cols):
        b = box(xf, (0.8, 0.8, 0.2), c, center=(0, 8.65 - k * 1.05, 0.55),
                emissive=('front', 'left', 'right', 'top', 'bottom') if c != OFF else ())
        b.cast = False
        out.append(b)
    return out

def pigeon(pos, yaw=0.0, t=0.0, s=1.0, mayor=False):
    root = T(*pos) * Rot(ry(yaw)) * Sc(s)
    bob = 0.12 * math.sin(t * 9)
    out = [box(root, (0.9, 0.85, 1.3), '#8C93A0', center=(0, 0.95, 0)),
           box(root, (0.85, 0.3, 1.0), '#B9BEC8', center=(0, 0.6, 0.05)),
           box(root, (0.92, 0.5, 0.9), '#6E7685', center=(0, 1.05, -0.35)),
           box(root, (0.12, 0.55, 0.12), '#E07A5F', center=(-0.2, 0.28, 0)),
           box(root, (0.12, 0.55, 0.12), '#E07A5F', center=(0.2, 0.28, 0))]
    hd = root * T(0, 1.55, 0.45 + bob)
    def pface(ctx, M, k, dark=0.0):
        ctx.set_source_rgba(1, 0.55, 0.1, 1)
        for su in (0.25, 0.75):
            uv_ellipse(ctx, M, su, 0.4, 0.1, 0.13); ctx.fill()
        ctx.set_source_rgba(0.05, 0.05, 0.05, 1)
        for su in (0.25, 0.75):
            uv_ellipse(ctx, M, su, 0.4, 0.05, 0.07); ctx.fill()
    out.append(box(hd, (0.6, 0.6, 0.6), '#5B6E8C', decals={'front': pface}))
    out.append(box(hd, (0.22, 0.16, 0.35), '#E8C9A0', center=(0, -0.08, 0.45)))
    out.append(box(root, (0.7, 0.25, 0.5), '#3E8C6E', center=(0, 1.35, 0.42)))   # neck shine
    if mayor:
        out.append(box(hd, (0.62, 0.08, 0.62), '#151515', center=(0, 0.34, 0)))
        out.append(box(hd, (0.42, 0.6, 0.42), '#151515', center=(0, 0.68, 0)))
        out.append(box(root, (0.95, 0.18, 1.35), '#C8323A', center=(0, 1.15, 0.0)))
    return out

def podium(x, z):
    return [box(T(x, 0, z), (3.2, 2.6, 2.0), '#C8323A', center=(0, 1.3, 0)),
            box(T(x, 0, z), (3.4, 0.25, 2.2), '#F2D16B', center=(0, 2.7, 0))]

def pot_plant(x, z, s=1.0):
    xf = T(x, 0, z) * Sc(s)
    return [box(xf, (1.1, 1.0, 1.1), '#C46A3A', center=(0, 0.5, 0)),
            box(xf, (0.18, 1.2, 0.18), '#2E7D32', center=(0, 1.6, 0)),
            box(xf, (1.0, 0.7, 0.18), '#43C463', center=(0, 2.0, 0)),
            box(xf, (0.18, 0.7, 1.0), '#5BD67A', center=(0, 2.4, 0)),
            box(xf, (0.7, 0.5, 0.7), '#43C463', center=(0, 2.85, 0))]

def fish_tank(x, z):
    out = [box(T(x, 0, z), (2.2, 1.6, 1.6), '#6B4B33', center=(0, 0.8, 0)),
           box(T(x, 0, z), (2.2, 1.8, 1.6), '#6EC6F0', center=(0, 2.5, 0))]
    return out

def fish(x, y, z, t, k=0):
    dx = 0.55 * math.sin(t * 1.5 + k * 2)
    xf = T(x + dx, y, z + 0.85) * Rot(ry(PI if math.cos(t * 1.5 + k * 2) < 0 else 0))
    return [box(xf, (0.7, 0.4, 0.1), '#FF8C2E', center=(0, 0, 0)), box(xf, (0.25, 0.35, 0.08), '#FF6A00', center=(-0.45, 0, 0))]

# ---------------------------------------------------------------- walkers
def walker(w, look, x, z, yaw, ph, expr='neutral', amp=0.5, stop=0.0, scale=1.0, **kw):
    p = walk_pose(ph, amp=amp * (1 - stop), expr=expr, blink=blink_at(ph, 3))
    p.update(kw)
    pos = (x, 0, z)
    w.add(avatar(LOOKS[look], p, pos, yaw, scale=scale))
    return head_point(p, pos, yaw, scale)

# ---------------------------------------------------------------- L0: the rule — confused town
def rule_scene(w, t):
    heads = []
    # walks straight into the streetlight (x=6, z=-6.2)
    tb = (5.35 - 3.2) / 1.6
    if t < tb:
        heads.append(walker(w, 'man', 3.2 + 1.6 * t, -5.6, PI / 2, t * 0.8, 'happy'))
    else:
        lt = t - tb
        k = clamp(lt / 0.35)
        p = pose(expr='scared' if lt < 1.0 else 'neutral', la=0.3, ra=0.3, blink=blink_at(t, 2))
        pos = (5.35 - 0.8 * ease(k), 0, -5.6)
        w.add(avatar(LOOKS['man'], p, pos, PI / 2, pitch=-0.25 * ease(k)))
        heads.append(head_point(p, pos, PI / 2))
    # walks backwards
    heads.append(walker(w, 'lady', 1.0 + 0.9 * t, 1.6, -PI / 2, -t * 0.5, 'neutral'))
    # runs in circles
    a = t * 1.5
    heads.append(walker(w, 'kid2', -0.2 + 1.5 * math.cos(a), -0.2 + 1.5 * math.sin(a), -a, t * 0.9, 'grin', scale=0.85))
    # stares at the sky with his mouth open
    p = pose(expr='stare', hp=-0.45, blink=blink_at(t, 4), la=0.15, ra=0.15)
    w.add(avatar(LOOKS['oldman'], p, (-1.8, 0, -3.6), 0.5))
    heads.append(head_point(p, (-1.8, 0, -3.6), 0.5))
    return heads

CAM0 = ((2.0, 2.6, -2.0), 20.0, 12.0, -8.0, 46.0)
CAM0b = ((2.0, 2.6, -2.0), 16.0, 12.0, 4.0, 46.0)
def sc_rule(ctx, t):
    w = street_world()
    heads = rule_scene(w, t)
    cam = orbit_lerp(prog(t, 0, S[1]), CAM0, CAM0b)
    render_world(ctx, w, cam, comp, t, split=26)
    qmarks(ctx, cam, heads, t)

# ---------------------------------------------------------------- L1: the mailman
MB = (2.6, -7.6)
def lifted_box(x, y, z):
    return [box(T(x, y, z), (0.25, 2.0, 0.25), '#6B4B33', center=(0, 1.0, 0)),
            box(T(x, y, z), (0.8, 0.7, 1.2), '#3A6EA5', center=(0, 2.3, 0)),
            box(T(x, y, z), (0.08, 0.5, 0.15), '#E63946', center=(0.45, 2.55, -0.3))]

def sc_mail(ctx, t):
    lt = t - S[1]
    tc = cap_t(1, 'then') - 0.05
    w = street_world()
    if t < tc:
        x = -0.6 + 1.4 * min(lt, 1.0)
        walking = lt < 1.0
        p = walk_pose(lt * 0.8, amp=0.5 if walking else 0, expr='happy', blink=blink_at(t, 1))
        if not walking:
            p['ra'] = 1.4
        pos = (x, 0, -7.4)
        w.add(avatar(LOOKS['mailman'], p, pos, PI / 2))
        w.add(mailbox(MB[0], MB[1], PI / 2))
        if not walking:
            hp = hand_point(LOOKS['mailman'], p, pos, PI / 2, 'right')
            u = ease(prog(t, S[1] + 1.2, tc - 0.2))
            lp = np.array(hp) * (1 - u) + np.array([MB[0], 2.4, MB[1]]) * u
            if u < 0.98:
                w.add(box(T(*lp), (0.12, 0.5, 0.7), '#FFFFFF'))
        cam = orbit_lerp(prog(t, S[1], tc), ((1.2, 2.8, -7.6), 16.5, 10.0, 14.0, 44.0), ((1.4, 2.8, -7.6), 14.5, 10.0, 22.0, 44.0))
        render_world(ctx, w, cam, comp, t, split=14)
        flash(ctx, lt, 0.2)
        return
    lt2 = t - tc
    lift = ease(clamp(lt2 / 0.45))
    walk = max(0.0, lt2 - 0.6)
    z = -7.4 + 1.5 * walk
    p = walk_pose(walk * 0.75, amp=0.4 if walk > 0 else 0, expr='happy', blink=blink_at(t, 1))
    p['la'] = p['ra'] = PI * 0.95 * lift
    yaw = lerp(PI / 2, 0.0, ease(clamp((lt2 - 0.3) / 0.3)))
    pos = (0.8, 0, z)
    w.add(avatar(LOOKS['mailman'], p, pos, yaw))
    bx, by, bz = lerp(MB[0], 0.8, lift), 5.2 * lift, lerp(MB[1], z, lift)
    w.add(lifted_box(bx, by, bz))
    cam = orbit((0.8, 4.4, z), 15.5, 10.0, 12.0, 46.0)
    render_world(ctx, w, cam, comp, t, split=14)
    if lt2 > 0.45:
        st = cam.proj(np.array([bx, by + 3.4, bz]))
        a = ease(clamp((lt2 - 0.45) / 0.15))
        text2d(ctx, 'MAILED!', st[0], st[1] - 40, 80, a=a, rot=-0.1)
    flash(ctx, lt2, 0.25)

# ---------------------------------------------------------------- L2: Mr. Lee waters plastic plants
LEE = (-8.6, -10.8)
def sc_lee(ctx, t):
    lt = t - S[2]
    tc = cap_t(2, 'still') - 0.05
    w = street_world()
    p = pose(expr='happy', ra=1.25, la=0.2, blink=blink_at(t, 4), hy=-0.3)
    pos = (LEE[0], 0, LEE[1])
    yaw = PI / 2
    w.add(avatar(LOOKS['lee'], p, pos, yaw))
    hp = np.array(hand_point(LOOKS['lee'], p, pos, yaw, 'right'))
    tilt = 0.5 + 0.1 * math.sin(t * 3)
    can = T(*(hp + np.array([0.6, 0.0, 0]))) * Rot(rz(-tilt))
    w.add(box(can, (0.8, 0.65, 0.55), '#4D9DE0', center=(0, 0, 0)), box(can, (0.8, 0.16, 0.16), '#4D9DE0', center=(0.75, 0.2, 0)))
    plants = [(-6.4, -10.4), (-5.2, -11.6), (-6.6, -12.4)]
    for (px, pz) in plants:
        w.add(pot_plant(px, pz, 0.9))
    # water drops
    spout = hp + np.array([1.5, -0.3, 0])
    for k in range(10):
        ph = (t * 1.6 + k / 10) % 1.0
        dp = spout + np.array([0.3 * ph, -2.2 * ph * ph - 0.2, 0.15 * math.sin(k)])
        d = box(T(*dp), (0.12, 0.25, 0.12), '#7FD4FF'); d.cast = False; w.add(d)
    if t < tc:
        cam = orbit_lerp(prog(t, S[2], tc), ((-7.3, 2.6, -11.0), 13.0, 14.0, -18.0, 44.0), ((-7.0, 2.6, -11.0), 11.0, 14.0, -10.0, 44.0))
        render_world(ctx, w, cam, comp, t, split=12)
        flash(ctx, lt, 0.2)
        return
    cam = orbit_lerp(prog(t, tc, S[3]), ((-6.4, 2.0, -11.0), 9.5, 16.0, 8.0, 44.0), ((-6.4, 2.0, -11.0), 8.5, 16.0, 12.0, 44.0))
    render_world(ctx, w, cam, comp, t, split=8)
    tag = cam.proj(np.array([-5.6, 3.6, -11.0]))
    a = ease(clamp((t - tc) / 0.2))
    text2d(ctx, '100% PLASTIC', tag[0], tag[1] - 60, 62, col=(1, 1, 1), a=a, rot=-0.06)
    flash(ctx, t - tc, 0.2)

# ---------------------------------------------------------------- L3: the smartest kid
def sc_kid(ctx, t):
    lt = t - S[3]
    w = World(DAY, 'day')
    w.grounds.append(static('ground', street_ground))
    w.add(static('town', lambda: town_street(0.0)))
    p = pose(expr='happy', ra=1.3, las=0.0, blink=blink_at(t, 5), talk=0.5 * (math.sin(t * 14) > 0))
    pos = (-1.2, 0, 2.0)
    w.add(avatar(LOOKS['kid3'], p, pos, PI / 2 - 0.5, scale=0.85))
    # gold medal
    nk = neck_point(p, pos, PI / 2 - 0.5, 0.85)
    w.add(box(T(nk[0] + 0.25, nk[1] - 0.9, nk[2] + 0.4), (0.45, 0.45, 0.1), '#FFD23F', emissive=('front',)))
    w.add(fish_tank(1.5, 1.6))
    for k in range(2):
        w.add(fish(1.5, 2.3 + 0.45 * k, 1.6, t, k))
    cam = orbit_lerp(prog(t, S[3], S[4]), ((0.2, 2.6, 1.8), 13.0, 10.0, 0.0, 46.0), ((0.2, 2.6, 1.8), 11.5, 10.0, 6.0, 46.0))
    render_world(ctx, w, cam, comp, t, split=10)
    hd = cam.proj(np.array(head_point(p, pos, PI / 2 - 0.5, 0.85)) + np.array([0, 1.6, 0]))
    tb = cap_t(3, 'wi-fi') - 0.1
    if t > tb:
        a = ease(clamp((t - tb) / 0.15))
        bubble(ctx, hd[0] + 40, hd[1] - 80, 'WI-FI!', a)
    md = cam.proj(np.array([nk[0] + 0.25, nk[1] - 0.9, nk[2] + 0.4]))
    text2d(ctx, 'SMARTEST KID', md[0], md[1] + 110, 44, col=(1, 0.86, 0.15))
    flash(ctx, lt, 0.2)

# ---------------------------------------------------------------- L4: the all-green traffic light
TL = (4.5, 4.9)
def crossing(w, t, stop=0.0, frozen=False, state='green3'):
    heads = []
    w.add(traffic_light(TL[0], TL[1], state, yaw=0.0))
    rows = [('man', -3.0, 2.6, 1), ('lady', 9.0, -1.0, -1), ('kid2', -6.0, -2.4, 1), ('oldman', 12.0, 1.0, -1),
            ('mailman', 0.0, -0.2, 1), ('neighbor', 7.0, 3.4, -1)]
    for k, (look, x0, z, d) in enumerate(rows):
        tt = t if not frozen else FREEZE_T
        x = x0 + d * 2.0 * tt * (1 - stop)
        x = ((x + 9) % 24) - 9
        ph = tt * 0.8 + k * 0.3
        heads.append(walker(w, look, x, z, PI / 2 * d, ph, 'happy' if not frozen else 'stare', amp=0.5, stop=stop))
    return heads

FREEZE_T = 0.0
def sc_green(ctx, t):
    lt = t - S[4]
    tc = cap_t(4, 'nobody') - 0.05
    w = street_world()
    heads = crossing(w, t)
    if t < tc:
        cam = orbit_lerp(prog(t, S[4], tc), ((TL[0], 7.4, TL[1]), 10.0, -2.0, -6.0, 42.0), ((TL[0], 7.4, TL[1]), 8.5, -2.0, 4.0, 42.0))
        render_world(ctx, w, cam, comp, t, split=10)
        lp = cam.proj(np.array([TL[0], 10.0, TL[1]]))
        text2d(ctx, 'GO  GO  GO', lp[0], lp[1] - 30, 60, col=(0.35, 1, 0.45), a=ease(clamp((t - S[4] - 0.6) / 0.2)))
        flash(ctx, lt, 0.2)
        return
    cam = orbit_lerp(prog(t, tc, S[5]), ((3.0, 3.0, 1.0), 24.0, 16.0, 8.0, 46.0), ((3.0, 3.0, 1.0), 20.0, 14.0, 2.0, 46.0))
    render_world(ctx, w, cam, comp, t, split=24)
    qmarks(ctx, cam, heads[::2], t)
    flash(ctx, t - tc, 0.2)

# ---------------------------------------------------------------- L5: but me
def sc_me(ctx, t):
    lt = t - S[5]
    w = street_world()
    w.add(avatar(LOOKS['lady'], walk_pose(t * 0.7, expr='neutral'), (-6 + 1.4 * lt, 0, -1.5), PI / 2))
    w.add(avatar(LOOKS['man'], walk_pose(-t * 0.6, expr='neutral'), (6 - 1.0 * lt, 0, -2.0), PI / 2))
    tb = cap_t(5, 'iq') - 0.05
    u = ease(clamp((t - tb) / 0.3))
    p = pose(expr='happy', blink=blink_at(t, 7), las=0.4 * u, ra=0.0, la=1.5 * u, hp=0.05)
    pos = (0.0, 0, 5.8)
    w.add(avatar(LOOKS['me'], p, pos, 0.1))
    cam = cam_path(t, S[5], S[6], ((0.5, 4.6, 13.8), (0.2, 4.2, 5.8)), ((0.5, 4.6, 12.6), (0.2, 4.3, 5.8)), 40, 38)
    render_world(ctx, w, cam, comp, t, split=10)
    if t > tb:
        a = ease(clamp((t - tb) / 0.15)); sc = 1 + 0.5 * (1 - ease(clamp((t - tb) / 0.2)))
        # glow + badge
        ctx.save(); ctx.set_source_rgba(1, 0.9, 0.3, 0.18 * a); ctx.arc(W / 2, 470, 260, 0, 2 * PI); ctx.fill(); ctx.restore()
        text2d(ctx, 'IQ 160', W / 2, 470, 150, col=(1, 0.86, 0.15), a=a, outline=22, scale=sc)
        for k in range(8):
            ang = k * PI / 4 + t * 1.2
            sx, sy = W / 2 + 330 * math.cos(ang), 470 + 170 * math.sin(ang)
            text2d(ctx, '*', sx, sy, 70, col=(1, 1, 1), a=a * (0.5 + 0.5 * math.sin(t * 8 + k)))
    flash(ctx, lt, 0.25)

def cam_path(t, t0, t1, a, b, fa=50, fb=50):
    return lerp_cam(a, b, ease(prog(t, t0, t1)), fa, fb)

# ---------------------------------------------------------------- L6: mayor
def crowd(w, t, expr='happy', cheer=1.0, cx=0.0, cz=6.5):
    heads = []
    spots = [('man', -3.2, 1.0), ('lady', -1.2, 0.4), ('kid2', 1.0, 0.6), ('oldman', 3.1, 1.0), ('neighbor', -4.6, -0.8),
             ('mailman', 4.6, -0.6), ('kid3', 0.0, -1.2)]
    for k, (look, x, z) in enumerate(spots):
        up = cheer * (0.5 + 0.5 * math.sin(t * 9 + k))
        p = pose(expr=expr, la=PI * 0.85 * up, ra=PI * 0.85 * (1 - up) * cheer, blink=blink_at(t, k), bob=0.25 * abs(math.sin(t * 7 + k)) * cheer)
        pos = (cx + x, 0, cz + z - 7.0)
        w.add(avatar(LOOKS[look], p, pos, 0.0, scale=0.85 if 'kid' in look else 1.0))
        heads.append(head_point(p, pos, 0.0))
    return heads

def sc_mayor(ctx, t):
    lt = t - S[6]
    w = street_world()
    w.add(podium(0, -6.0))
    p = pose(expr='happy', la=PI * 0.9, ra=PI * 0.9 * (0.5 + 0.5 * math.sin(t * 6)), blink=blink_at(t, 3))
    w.add(avatar(LOOKS['me_mayor'], p, (0, 2.85, -6.6), 0.0))
    crowd(w, t)
    cam = orbit_lerp(prog(t, S[6], S[7]), ((0, 4.6, -5.0), 18.0, 24.0, -4.0, 46.0), ((0, 4.8, -5.0), 16.0, 24.0, 3.0, 46.0))
    render_world(ctx, w, cam, comp, t, split=14)
    confetti(ctx, lt)
    flash(ctx, lt, 0.25)

# ---------------------------------------------------------------- L7: I fixed the traffic light
def sc_fix(ctx, t):
    lt = t - S[7]
    tf = cap_t(7, 'traffic') + 0.25
    state = 'green3' if t < tf else ('yellow' if t < tf + 0.35 else 'red')
    w = street_world()
    w.add(traffic_light(TL[0], TL[1], state, yaw=0.0))
    p = pose(expr='happy' if t > tf else 'neutral', ra=PI * 0.8, blink=blink_at(t, 2), hp=-0.3)
    pos = (TL[0] - 1.8, 0, TL[1] + 1.2)
    w.add(avatar(LOOKS['me_mayor'], p, pos, 2.16))
    hp = hand_point(LOOKS['me_mayor'], p, pos, 2.16, 'right')
    w.add(box(T(*hp) * Rot(rz(0.6 * math.sin(t * 12) if t < tf else 0)), (0.2, 1.1, 0.2), '#9AA3AD', center=(0, 0.4, 0)))
    cam = orbit_lerp(prog(t, S[7], S[8]), ((TL[0] - 0.8, 5.0, TL[1]), 18.0, 4.0, 14.0, 46.0), ((TL[0] - 0.8, 5.2, TL[1]), 16.0, 4.0, 22.0, 46.0))
    render_world(ctx, w, cam, comp, t, split=12)
    if 0 <= t - tf < 0.12:
        flash(ctx, t - tf, 0.5, 0.12, (1, 0.95, 0.7))
    flash(ctx, lt, 0.2)

# ---------------------------------------------------------------- L8: everyone stopped... forever
def sc_frozen(ctx, t):
    global FREEZE_T
    lt = t - S[8]
    tc = cap_t(8, "they're") - 0.05
    w = street_world()
    FREEZE_T = S[4] + 1.3
    heads = crossing(w, t, stop=1.0, frozen=True, state='red')
    if t < tc:
        cam = orbit_lerp(prog(t, S[8], tc), ((3.0, 4.0, 1.0), 22.0, 12.0, -6.0, 46.0), ((3.0, 4.0, 1.0), 19.0, 12.0, 0.0, 46.0))
        render_world(ctx, w, cam, comp, t, split=20)
        flash(ctx, lt, 0.2)
        return
    lt2 = t - tc
    # time-lapse: day/night flicker, cobwebs, dust
    ph = (lt2 * 1.6) % 1.0
    night = 0.5 - 0.5 * math.cos(ph * 2 * PI)
    cam = orbit_lerp(prog(t, tc, S[9]), ((2.5, 2.6, 0.5), 18.0, 24.0, 10.0, 46.0), ((2.5, 2.6, 0.5), 16.0, 24.0, 16.0, 46.0))
    render_world(ctx, w, cam, comp, t, split=14)
    ctx.set_source_rgba(0.05, 0.07, 0.2, 0.55 * night); ctx.rectangle(0, 0, W, H); ctx.fill()
    a = ease(clamp(lt2 / 0.4))
    for k, hp in enumerate(heads):
        if cam.depth(np.array(hp)) < 1:
            continue
        s = cam.proj(np.array(hp) + np.array([0, 0.9, 0]))
        ctx.save(); ctx.set_source_rgba(1, 1, 1, 0.55 * a); ctx.set_line_width(3)
        for j in range(5):
            ang = -PI / 2 + (j - 2) * 0.45
            ctx.move_to(s[0], s[1]); ctx.line_to(s[0] + 90 * math.cos(ang), s[1] + 90 * math.sin(ang)); ctx.stroke()
        for rr in (30, 60):
            ctx.arc(s[0], s[1], rr, -PI * 0.95, -PI * 0.05); ctx.stroke()
        ctx.restore()
    days = 1 + int(lt2 * 1.6) * 37
    text2d(ctx, f'DAY {days}', W / 2, 360, 110, col=(1, 1, 1), a=a)

# ---------------------------------------------------------------- L9: fired
def sc_fired(ctx, t):
    lt = t - S[9]
    tf = cap_t(9, 'fired') - 0.02
    w = street_world()
    w.add(podium(0, -6.0))
    crowd(w, t, expr='stare', cheer=0.0)
    fired = t > tf
    p = pose(expr='worried' if fired else 'neutral', blink=blink_at(t, 2), hp=0.25 if fired else 0)
    w.add(avatar(LOOKS['me_mayor'], p, (0, 2.85, -6.6), 0.0))
    # ballot box
    w.add(box(T(4.5, 0, -3.0), (1.6, 1.6, 1.6), '#F2F2F2', center=(0, 0.8, 0)), box(T(4.5, 0, -3.0), (1.0, 0.1, 0.2), '#222222', center=(0, 1.62, 0)))
    cam = orbit_lerp(prog(t, S[9], S[10]), ((0, 4.6, -5.0), 17.0, 24.0, 0.0, 46.0), ((0, 5.2, -6.0), 13.5, 22.0, 0.0, 46.0))
    render_world(ctx, w, cam, comp, t, split=12)
    stamp(ctx, 'FIRED', t - tf)
    flash(ctx, lt, 0.2)

# ---------------------------------------------------------------- L10: the new mayor
def sc_pigeon(ctx, t):
    lt = t - S[10]
    w = street_world()
    w.add(podium(0, -6.0))
    w.add(pigeon((0, 2.85, -6.4), 0.0, t, 1.3, mayor=True))
    crowd(w, t, cheer=1.0)
    cam = orbit_lerp(prog(t, S[10], S[11]), ((0, 3.8, -6.2), 12.0, 24.0, -6.0, 44.0), ((0, 3.9, -6.2), 10.5, 24.0, 4.0, 44.0))
    render_world(ctx, w, cam, comp, t, split=8)
    confetti(ctx, lt, 40, 9)
    flash(ctx, lt, 0.25)

# ---------------------------------------------------------------- L11: things are going great (chaos)
def sc_great(ctx, t):
    lt = t - S[11]
    w = street_world()
    heads = crossing(w, t, state='green3')
    w.add(podium(-9.0, -6.5)); w.add(pigeon((-9.0, 2.85, -6.9), 0.4, t, 1.3, mayor=True))
    # mailman still carrying the mailbox
    mx = -2 + 1.5 * lt
    p = walk_pose(lt * 0.7, expr='happy'); p['la'] = p['ra'] = PI * 0.95
    w.add(avatar(LOOKS['mailman'], p, (mx, 0, -7.4), PI / 2))
    w.add(box(T(mx, 2.6, -7.4), (0.25, 2.0, 0.25), '#6B4B33', center=(0, 1.0, 0)), box(T(mx, 2.6, -7.4), (0.8, 0.7, 1.2), '#3A6EA5', center=(0, 2.3, 0)))
    cam = orbit_lerp(prog(t, S[11], S[12]), ((-1.0, 2.6, -1.0), 30.0, 18.0, -4.0, 48.0), ((-1.0, 2.6, -1.0), 26.0, 16.0, 4.0, 48.0))
    render_world(ctx, w, cam, comp, t, split=26)
    qmarks(ctx, cam, heads[:4], t)
    text2d(ctx, 'THUMBS UP', W / 2, 420, 0.1, a=0)
    flash(ctx, lt, 0.2)

# ---------------------------------------------------------------- L12: question + loop back to frame 0
def sc_loop(ctx, t):
    tau = t - DUR
    w = street_world()
    heads = rule_scene(w, tau)
    u = ease(prog(t, S[12], DUR - 1.0 / FPS))
    a = ((2.0, 2.6, -2.0), 14.0, 16.0, -20.0, 46.0)
    cam = orbit_lerp(u, a, CAM0)
    render_world(ctx, w, cam, comp, tau, split=26)
    qmarks(ctx, cam, heads, t)
    flash(ctx, t - S[12], 0.25)

def follow_card(ctx, t):
    a = ease(prog(t, END + 0.05, END + 0.35)) * (1 - ease(prog(t, DUR - 0.55, DUR - 0.2)))
    if a <= 0:
        return
    ctx.save()
    ctx.set_source_rgba(0, 0, 0, 0.35 * a); ctx.rectangle(0, 0, W, H); ctx.fill()
    big_caption(ctx, 'FOLLOW', 860, 1.0)
    big_caption(ctx, 'FOR MORE', 1000, 1.0)
    ctx.restore()

TIMELINE = [
    (0.0, S[1], sc_rule, 1300),
    (S[1], S[2], sc_mail, 1320),
    (S[2], S[3], sc_lee, 1350),
    (S[3], S[4], sc_kid, 1380),
    (S[4], S[5], sc_green, 1350),
    (S[5], S[6], sc_me, 1400),
    (S[6], S[7], sc_mayor, 1400),
    (S[7], S[8], sc_fix, 1380),
    (S[8], S[9], sc_frozen, 1380),
    (S[9], S[10], sc_fired, 1420),
    (S[10], S[11], sc_pigeon, 1420),
    (S[11], S[12], sc_great, 1380),
    (S[12], DUR + 1, sc_loop, 1350),
]

def render_frame(ctx, surf, t):
    for st, en, fn, cy in TIMELINE:
        if st <= t < en:
            fn(ctx, t)
            surf.flush()
            grade(surf)
            cap = caption_at(t)
            if cap and t < END:
                big_caption(ctx, cap[1], cy, t - cap[0], dialogue=cap[2])
            if t >= END:
                ctx.push_group(); follow_card(ctx, t); ctx.pop_group_to_source(); ctx.paint()
            return

def render_stills(times, out_dir):
    out_dir.mkdir(parents=True, exist_ok=True)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
    for tt in times:
        ctx.save(); ctx.set_source_rgb(0, 0, 0); ctx.paint(); render_frame(ctx, surf, tt); ctx.restore()
        surf.write_to_png(str(out_dir / f's_{tt:05.2f}.png'))

def render_video(out_path, f0=0, f1=None):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
    n = int(round(DUR * FPS))
    f1 = n if f1 is None else min(f1, n)
    cmd = ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', str(out_path)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(f0, f1):
        t = f / FPS
        if f == n - 1:
            t = 0.0
        ctx.save(); ctx.set_operator(cairo.OPERATOR_SOURCE); ctx.set_source_rgb(0, 0, 0); ctx.paint(); ctx.restore()
        ctx.save(); render_frame(ctx, surf, t); ctx.restore(); surf.flush()
        p.stdin.write(bytes(surf.get_data()))
    p.stdin.close(); p.wait()

# ---------------------------------------------------------------- audio
def voice_track():
    voice = np.zeros(int(DUR * SR) + SR)
    for i in range(len(DURS)):
        x = load_audio(HERE / 'vo' / f'l{i:02d}.mp3')
        j = int(S[i] * SR); voice[j:j + len(x)] += x[:len(voice) - j]
    return voice

NOMUSIC = os.environ.get('NOMUSIC') == '1'

def build_sfx():
    tr = Track(DUR)
    rng = np.random.default_rng(7)
    def note(t0, f, d=0.3, g=0.07):
        tt = tr.t(d); env = np.exp(-tt * 9) * np.minimum(1, tt / 0.004)
        tr.add(t0, (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * f * 4 * tt) * np.exp(-tt * 20)) * env, g)
    def bass(t0, f, d=0.4, g=0.08):
        tt = tr.t(d); tr.add(t0, np.sin(2 * np.pi * f * tt) * np.exp(-tt * 5) * np.minimum(1, tt / 0.01), g)
    def whoosh(t0, d=0.25, g=0.08):
        tt = tr.t(d); tr.add(t0, tr.lowpass(rng.standard_normal(len(tt)), 10) * np.sin(np.pi * tt / d), g)
    def boing(t0, g=0.25):
        tt = tr.t(0.5); f = 180 + 120 * np.sin(2 * np.pi * 9 * tt) * np.exp(-tt * 4)
        tr.add(t0, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 5), g)
    def ding(t0, g=0.12):
        for k, f in enumerate((1046.5, 1318.5, 1568.0)):
            note(t0 + k * 0.08, f, 0.5, g)
    def coo(t0, g=0.22):
        for k in range(2):
            tt = tr.t(0.28); f = 420 - 140 * tt / 0.28
            s = np.sin(2 * np.pi * np.cumsum(f) / SR) * (1 + 0.6 * np.sin(2 * np.pi * 28 * tt)) * np.sin(np.pi * tt / 0.28)
            tr.add(t0 + k * 0.33, tr.lowpass(s, 3), g)
    def stampfx(t0, g=0.7):
        tt = tr.t(0.35); tr.add(t0, np.sin(2 * np.pi * 70 * tt) * np.exp(-tt * 16) + tr.lowpass(rng.standard_normal(len(tt)), 8) * np.exp(-tt * 30), g)
    mg = 0.0 if NOMUSIC else 1.0
    bpm = 118; beat = 60 / bpm
    mel = [0, 4, 7, 4, 9, 7, 4, 2, 0, 2, 4, 7, 12, 9, 7, 4]
    base = 392.0
    tt0 = 0.1; k = 0
    stop = S[8] + 0.1
    while tt0 < stop:
        note(tt0, base * 2 ** (mel[k % 16] / 12), 0.28, 0.065 * mg)
        if k % 2 == 0:
            bass(tt0, base / 4 * 2 ** ([0, 0, 5, 7][(k // 4) % 4] / 12), 0.4, 0.085 * mg)
        tt0 += beat / 2; k += 1
    tr.drone(S[8], S[9] - S[8], 0.08 * mg)
    tt0 = S[10]; k = 0
    while tt0 < DUR - 0.05:
        note(tt0, base * 2 ** (mel[k % 16] / 12), 0.28, 0.065 * mg)
        if k % 2 == 0:
            bass(tt0, base / 4 * 2 ** ([0, 0, 5, 7][(k // 4) % 4] / 12), 0.4, 0.085 * mg)
        tt0 += beat / 2; k += 1
    # accents
    boing((5.35 - 1.0) / 2.1, 0.3)
    for c in (S[1], cap_t(1, 'then'), S[2], cap_t(2, 'still'), S[3], S[4], cap_t(4, 'nobody'), S[5], S[6], S[7], S[8], cap_t(8, "they're"), S[9], S[10], S[11], S[12]):
        whoosh(c - 0.08, 0.22, 0.08)
    ding(cap_t(5, 'iq'), 0.12)
    tr.stinger(cap_t(7, 'traffic') + 0.25, 0.35)
    stampfx(cap_t(9, 'fired'), 0.7)
    coo(S[10] + 0.4, 0.25)
    coo(S[11] + 0.6, 0.18)
    return tr.buf

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'video'
    OUT.mkdir(exist_ok=True)
    if mode == 'stills':
        ts = [float(x) for x in sys.argv[2:]]
        if not ts:
            ts = sorted(set([round(s + 0.5, 2) for s in S] + [round(s + DURS[i] * 0.85, 2) for i, s in enumerate(S)]))
        render_stills(ts, OUT / 'stills')
        print('stills', round(DUR, 2), [round(s, 2) for s in S])
    elif mode == 'part':
        k, n = int(sys.argv[2]), int(sys.argv[3])
        N = int(round(DUR * FPS)); step = (N + n - 1) // n
        render_video(OUT / f'part{k}.mp4', k * step, (k + 1) * step)
    elif mode == 'audio':
        mix_audio(voice_track(), build_sfx(), OUT / ('mix_nomusic.wav' if NOMUSIC else 'mix.wav'))
    else:
        render_video(OUT / 'video_silent.mp4')
        mix_audio(voice_track(), build_sfx(), OUT / 'mix.wav')
        mux(OUT / 'video_silent.mp4', OUT / 'mix.wav', OUT / 'final.mp4')
        print('final ->', OUT / 'final.mp4', round(DUR, 2), 's')
