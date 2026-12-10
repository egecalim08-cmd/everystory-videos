"""In This Town #1 — "Your Shadow Needs a Leash" (Blok Kasaba set, standalone video).

Format "In This Town": a first-person kid narrator in a colourful blocky town states one weird rule as a plain
fact, a few escalating jokes about life with the rule, "but me?", one night something changes, mystery, the real
reason (tone flip), final twist + comment question, and the last frame loops back to the opening frame.

Narrator: vidIQ "Liam - Energetic, Social Media Creator" (TX3LPaxmHKxFdv7VOQHJ), sped up/pitched +7% with
ffmpeg (asetrate 1.07) for a fast, slightly high young voice. Text = the 15 lines on the Notion format page.
Captions: big centred 1-2 word chunks with thick outline (dialogue yellow). One shot per sentence, 1-2 s cuts in
the jokes. No game logos/branding. No blood.

Usage (repo root, after tools/setup.sh):
  python3 episodes/inthistown_01/episode.py stills [t ...]   # QA frames -> out/stills
  python3 episodes/inthistown_01/episode.py video [part n]   # full render + audio -> out/final.mp4
"""
import json, math, os, sys, subprocess
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'engine'))
import numpy as np
import cairo
from engine import W, H, FPS, setc, clamp, lerp, ease, ease_out, prog, glow, hexc
from block_sets import *
from block_sets import _hull2, _windows, _draw_stroke
from cine import Episode, grade, load_audio, mix_audio, mux
from sfx import Track, SR

OUT = HERE / 'out'
DURS = json.load(open(HERE / 'vo' / 'durs.json'))
TEXT = ["In this town, everyone has to keep their shadow on a leash.",
        "The mailman keeps his on a short one, so it can't chase the dogs.",
        "Grandma's shadow is so old, it just sleeps on the porch.",
        "At school, we tie our shadows to the bike rack.",
        "And at noon, when the sun is high, all the shadows get tiny and nap under our feet.",
        "But me? My shadow never needed a leash. It always stayed right behind me.",
        "Until one night, the streetlight flickered... and my shadow moved before I did.",
        "I waved. It waved one second later.",
        'The next morning, the whole town was staring. My neighbor whispered: "Where\'s your leash?"',
        "That night, I heard footsteps on my ceiling. Nobody was up there. Just a flat, dark shape, walking upside down.",
        "I ran to the mayor. Huss. Huss. Huss.",
        'And he finally told me the truth: "The leash isn\'t to stop them running away. It\'s to stop them trading places."',
        "I ran home and looked in the mirror. My reflection was holding a leash.",
        "And on the other end... was me.",
        "Would you check your shadow tonight? Tell me in the comments."]
EP = Episode(TEXT, DURS, gaps={5: 0.35, 6: 0.3, 9: 0.3, 10: 0.1, 11: 0.3, 12: 0.2, 13: 0.55}, tail=2.2)
S, DURS = EP.S, EP.durs
END = EP.vo_end + 0.25
DUR = round((END + 2.0) * FPS) / FPS          # whole frames; the last frame == the first frame (loop)
comp = BlockComp()
PI = math.pi

# ---------------------------------------------------------------- captions (1-2 words, dialogue in yellow)
CAPS = []
for i, txt in enumerate(TEXT):
    q = txt.find('"')
    if q >= 0:                                     # split narration / dialogue chunks
        pre, dlg = txt[:q].strip(), txt[q:]
        ch_pre = chunk_words(pre); ch_dlg = chunk_words(dlg)
        allc = ch_pre + ch_dlg
        tm = chunk_times(allc, S[i], DURS[i])
        for k, (a, b, c) in enumerate(tm):
            CAPS.append((a, b, c, k >= len(ch_pre)))
    else:
        for a, b, c in chunk_times(chunk_words(txt), S[i], DURS[i]):
            CAPS.append((a, b, c, False))

def caption_at(t):
    for a, b, c, d in CAPS:
        if a <= t < b + 0.05:
            return a, c, d
    return None

def cap_t(i, word_idx_text):
    """time when a caption chunk containing `word_idx_text` starts in line i"""
    for a, b, c, d in CAPS:
        if S[i] - 0.01 <= a < S[i] + DURS[i] and word_idx_text.lower() in c.lower():
            return a
    return S[i]

# ---------------------------------------------------------------- cached static sets
_cache = {}
def static(key, fn):
    if key not in _cache:
        _cache[key] = fn()
    return _cache[key]

def street_world(light, sky, lit=0.0, flicker=1.0):
    w = World(light, sky)
    w.grounds.append(static('ground', street_ground))
    w.add(static(('town', lit), lambda: town_street(lit)))
    return w

def ease_io(u):
    return ease(u)

def cam_path(t, t0, t1, a, b, fa=50, fb=50, roll=0.0):
    return lerp_cam(a, b, ease_io(prog(t, t0, t1)), fa, fb, roll)

def flash(ctx, lt, a=0.25, d=0.1, col=(1, 1, 1)):
    if 0 <= lt < d:
        ctx.set_source_rgba(col[0], col[1], col[2], a * (1 - lt / d)); ctx.rectangle(0, 0, W, H); ctx.fill()

def tint(ctx, col, a):
    c = hexc(col); ctx.set_source_rgba(c[0], c[1], c[2], a); ctx.rectangle(0, 0, W, H); ctx.fill()

def zz_sprite(t, seed=0, size=1.0, a=1.0):
    def fn(ctx, x, y, s):
        for k in range(3):
            ph = ((t * 0.7 + k / 3 + seed * 0.13) % 1.0)
            xx = x + s * (0.35 + ph * 1.1) * size; yy = y - s * (0.2 + ph * 1.7) * size
            fs = s * (0.45 + 0.35 * ph) * size
            al = a * (1 - ph) * min(1, ph * 6)
            ctx.save(); ctx.select_font_face('Poppins ExtraBold', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
            ctx.set_font_size(fs); ctx.move_to(xx, yy); ctx.text_path('z')
            ctx.set_source_rgba(0.1, 0.12, 0.3, al); ctx.set_line_width(fs * 0.16); ctx.stroke_preserve()
            ctx.set_source_rgba(1, 1, 1, al); ctx.fill(); ctx.restore()
    return fn

# ---------------------------------------------------------------- townsfolk with leashed shadows
FOLK = [  # look, x0, z, speed (+x / -x), ghost lead, phase seed
    ('lady', -6.0, 2.0, 2.0, 3.0, 0.0),
    ('kid2', -1.5, -2.6, 2.4, 2.6, 0.3),
    ('man', 9.0, 5.3, -1.9, 3.2, 0.6),
    ('oldman', 1.0, -0.9, 1.5, 2.4, 0.2),
    ('kid3', 12.0, 0.6, -2.2, 2.8, 0.8),
    ('neighbor', -12.0, 5.5, 1.8, 3.0, 0.45),
]

def walker(w, look, x0, z, speed, lead, seed, tau, expr='smile', stop=0.0, leash=True, ghost_mode='lead',
           stare=None, eyes=True, shadow_tiny=0.0):
    """a townsperson walking along x with a leashed shadow (the shadow is a ghost body that only casts).
    stop 0..1 freezes the walk; stare = camera position to turn their head to."""
    dist = speed * tau
    x = x0 + dist
    d = 1.0 if speed > 0 else -1.0
    yaw = PI / 2 * d
    ph = abs(dist) / 2.6 + seed
    amp = 0.55 * (1 - stop)
    p = walk_pose(ph, amp=amp, expr=expr, blink=blink_at(tau, int(seed * 10)))
    hand = 'right' if d > 0 else 'left'                     # the hand on the camera side holds the leash
    if hand == 'right':
        p['ra'] = 0.55 + p['ra'] * 0.3
    else:
        p['la'] = 0.55 + p['la'] * 0.3
    if stare is not None:
        to = np.asarray(stare, float) - np.array([x, 0, z])
        p['hy'] = clamp(math.atan2(to[0], to[2]) - yaw, -1.2, 1.2) if True else 0
        p['hy'] = ((math.atan2(to[0], to[2]) - yaw + PI) % (2 * PI)) - PI
        p['hy'] = clamp(p['hy'], -1.3, 1.3) * stop
        p['expr'] = 'stare' if stop > 0.5 else expr
    pos = (x, 0, z)
    body = avatar(LOOKS[look], p, pos, yaw, cast=not leash)
    w.add(body)
    if leash:
        gl = lead * (1 - shadow_tiny)
        gph = ph * 1.1 + 0.3
        gp = walk_pose(gph, amp=amp * 1.1, expr='smile')
        gp['ra'] = 0.0; gp['la'] = 0.0
        sway = 0.35 * math.sin(tau * 1.7 + seed * 5) * (1 - stop)
        gpos = (x + d * gl, 0, z - 0.3 + sway)
        if stare is not None and stop > 0:
            to = np.asarray(stare, float) - np.array(gpos)
            gp['hy'] = clamp(((math.atan2(to[0], to[2]) - yaw + PI) % (2 * PI)) - PI, -1.3, 1.3) * stop
        gs = avatar(LOOKS[look], gp, gpos, yaw)
        w.ghost(gs, eyes=(head_point(gp, gpos, yaw), 0.9) if eyes else None)
        hp = hand_point(LOOKS[look], p, pos, yaw, hand)
        nk = w.L.project(np.array([neck_point(gp, gpos, yaw)]))[0]
        w.leash(hp, nk, sag=0.5)
    return pos, p

def folk(w, tau, only=None, **kw):
    for look, x0, z, sp, lead, seed in FOLK:
        if only is None or look in only:
            walker(w, look, x0, z, sp, lead, seed, tau, **kw)

CAM_A0 = ((1.5, 1.8, 3.5), 32.0, 15.0, -7.0, 46.0)     # (target, dist, elev, azim, fov)
CAM_A1 = ((2.5, 1.8, 3.5), 26.0, 16.0, -3.0, 44.0)

# ---------------------------------------------------------------- L0: the rule
def sc_rule(ctx, t):
    t_cut = cap_t(0, 'shadow') - 0.05
    if t < t_cut:
        w = street_world(DAY, 'day')
        folk(w, t)
        cam = orbit_lerp(prog(t, 0, t_cut), CAM_A0, CAM_A1)
        render_world(ctx, w, cam, comp, t, split=30)
        return
    lt = t - t_cut
    w = street_world(DAY, 'day')
    folk(w, t, only=('man', 'lady', 'kid2'))
    # follow the man: hand -> leash -> his shadow
    x = FOLK[2][1] + FOLK[2][3] * t
    z = FOLK[2][2]
    cam = orbit_lerp(prog(t, t_cut, S[1]), ((x - 1.2, 1.2, z + 1.6), 17.0, 26.0, 10.0, 42.0), ((x - 1.4, 1.2, z + 1.6), 15.0, 28.0, 7.0, 42.0))
    render_world(ctx, w, cam, comp, t, split=20)
    flash(ctx, lt, 0.2)

# ---------------------------------------------------------------- L1: the mailman + the dog
def mail_set(w, t, lunge, dog_t):
    mx = -6.0 + 1.6 * (t - S[1]) - 0.6 * lunge
    yank = lunge
    p = walk_pose((mx + 6) / 2.6, amp=0.5 * (1 - yank), expr='worried' if yank > 0.3 else 'smile',
                  blink=blink_at(t, 2))
    p['ra'] = 0.7 + 0.7 * yank; p['lean'] = 0.25 * yank
    pos = (mx, 0, 5.3)
    w.add(avatar(LOOKS['mailman'], p, pos, PI / 2, cast=False))
    gp = walk_pose(t * 1.8, amp=0.5 + 0.45 * lunge, run=lunge > 0.5, expr='smile')
    gp['la'] = 1.4 * lunge; gp['ra'] = 1.4 * lunge; gp['lean'] = 0.45 * lunge
    gpos = (mx + 1.4 + 1.2 * lunge, 0, 5.1)
    gs = avatar(LOOKS['mailman'], gp, gpos, PI / 2)
    w.ghost(gs, eyes=(head_point(gp, gpos, PI / 2), 1.0))
    hp = hand_point(LOOKS['mailman'], p, pos, PI / 2, 'right')
    nk = w.L.project(np.array([neck_point(gp, gpos, PI / 2)]))[0]
    w.leash(hp, nk, sag=0.15 * (1 - yank) + 0.02)
    # the dog: sits, jumps when the shadow lunges, runs away
    jump = 1.2 * math.sin(PI * clamp(dog_t / 0.45)) if 0 < dog_t < 0.45 else 0.0
    run = clamp((dog_t - 0.4) / 0.2)
    dxp = 6.0 + 6.0 * max(0.0, dog_t - 0.45) ** 1.2
    w.add(dog((mx + dxp + 0.6 * lunge, 0, 5.0 - 0.0), yaw=-PI / 2 if run < 0.5 else PI / 2, phase=t * 3 * (0.3 + run),
              run=run, jump=jump))
    return mx

def sc_mail(ctx, t):
    t_cut = cap_t(1, 'so it') - 0.08
    lunge = ease(prog(t, t_cut + 0.05, t_cut + 0.35)) * (1 - 0.5 * ease(prog(t, t_cut + 1.2, t_cut + 1.6)))
    dog_t = t - (t_cut + 0.2)
    w = street_world(DAY, 'day')
    mx = mail_set(w, t, lunge, dog_t)
    if t < t_cut:
        cam = orbit_lerp(prog(t, S[1], t_cut), ((mx + 2.4, 1.8, 6.0), 21.0, 16.0, -4.0, 42.0), ((mx + 2.8, 1.8, 6.0), 19.0, 16.0, -2.0, 42.0))
        render_world(ctx, w, cam, comp, t, split=22)
        flash(ctx, t - S[1], 0.2)
        return
    lt = t - t_cut
    sh = 0.25 * math.sin(lt * 40) * clamp(1 - lt / 0.4) if lt > 0.05 else 0
    cam = orbit((mx + 3.6 + sh, 1.2, 6.4), 15.0, 30.0, 6.0, 44.0)
    render_world(ctx, w, cam, comp, t, split=18)
    flash(ctx, lt, 0.25)

# ---------------------------------------------------------------- L2: grandma on the porch
PORCH_L = dict(DAY, dir=(-0.55, 0.8, 0.24))
def porch_world(t, light=PORCH_L, sky='day'):
    w = World(light, sky)
    def g_hole():
        g = street_ground(); g.holes.append((-5.3, 5.3, -3.3, 2.1)); return g
    w.grounds.append(static('ground_porch', g_hole))
    w.grounds.append(static('porch_floor', lambda: Ground(-5.0, 5.0, -3.0, 2.0, plank_zone, 1.0, y=0.6)))
    w.cast_plane = 0.6
    w.add(static(('porch_house',), lambda: [o for o in house(0, -6.5, 10, 7, 6.5, '#FFE08A', '#B5652B', 0.0, 0.0, rows=1,
                                                   chimney=True, door=True) if o.center[1] > 0.4]
              + [box(T(0, 0, -0.5), (10.5, 0.6, 5.2), '#B7865A', center=(0, 0.3, 0), skip=('top',)),
                 box(T(0, 0, 2.4), (10.5, 0.25, 0.6), '#C89A6C', center=(0, 0.12, 0))]
              + [box(T(x, 0.6, 1.7), (0.4, 1.6, 0.4), '#FFFFFF', center=(0, 0.8, 0)) for x in (-4.9, 4.9)]
              + fence(-12, -5.6, 2.6) + fence(5.6, 12, 2.6) + tree(-9, -3, 1.0) + tree(10, -4, 1.1)))
    # rocking chair + grandma
    rock = 0.12 * math.sin(t * 2.6)
    cx, cz, py = -2.2, -1.8, 0.6
    cxf = T(cx, py, cz) * Rot(ry(0.25)) * T(0, 0, -0.6) * Rot(rx(rock)) * T(0, 0, 0.6)
    w.add(box(cxf, (2.6, 0.3, 2.2), '#8A5A34', center=(0, 1.7, 0)),
          box(cxf, (2.6, 3.2, 0.3), '#8A5A34', center=(0, 3.0, -1.0)),
          box(cxf, (0.25, 1.7, 0.25), '#6E4526', center=(-1.1, 0.85, 0.8)),
          box(cxf, (0.25, 1.7, 0.25), '#6E4526', center=(1.1, 0.85, 0.8)),
          box(cxf, (0.25, 1.7, 0.25), '#6E4526', center=(-1.1, 0.85, -0.8)),
          box(cxf, (0.25, 1.7, 0.25), '#6E4526', center=(1.1, 0.85, -0.8)),
          box(cxf, (0.3, 0.3, 3.2), '#6E4526', center=(-1.1, 0.0, 0.0)),
          box(cxf, (0.3, 0.3, 3.2), '#6E4526', center=(1.1, 0.0, 0.0)))
    for o in w.items[-8:]:
        o.cast = False                                    # the chair: keep the porch boards clear for the sleeping shadow
    p = pose(ll=PI / 2, rl=PI / 2, la=0.9, ra=0.9, expr='smile', blink=blink_at(t, 4, 2.2), hp=-0.08)
    gx = cxf * T(0, 1.85 - 2.0 + 0.0, -0.15)
    root = gx.ap([(0, 0, 0)])[0]
    w.add(avatar(LOOKS['grandma'], p, tuple(root), 0.25 + 0.0, pitch=0.0, cast=False))
    # knitting ball
    w.add(box(T(-0.7, py, -0.5), (0.7, 0.7, 0.7), '#E85D75', center=(0, 0.35, 0)))
    # her shadow, asleep on the porch boards (a lying ghost) + Zzz
    gp = pose(expr='sleep', la=0.2, ra=0.2)
    gpos = (-0.4, py + 0.6, 0.3)
    gs = avatar(LOOKS['grandma'], gp, gpos, yaw=-PI / 2, pitch=-PI / 2)
    w.ghost(gs, plane_y=py)
    hp = head_point(gp, gpos, -PI / 2, pitch=-PI / 2)
    q = w.L.project(np.array([hp]), py)[0]
    w.add(Sprite(q + np.array([-0.3, 0.5, 0]), zz_sprite(t, 1, 0.8), bias=-3))
    # a slack leash from the porch post to the sleeping shadow
    nk = w.L.project(np.array([neck_point(gp, gpos, -PI / 2, pitch=-PI / 2)]), py)[0]
    w.leash((4.9, 2.2, 1.7), nk, sag=0.9)
    return w

def sc_grandma(ctx, t):
    t_cut = cap_t(2, 'just') - 0.08
    w = porch_world(t)
    if t < t_cut:
        cam = orbit_lerp(prog(t, S[2], t_cut), ((0.0, 2.4, -1.6), 22.0, 22.0, 6.0, 40.0), ((-0.2, 2.4, -1.6), 19.5, 22.0, 3.0, 40.0))
        render_world(ctx, w, cam, comp, t, split=30)
        flash(ctx, t - S[2], 0.2)
        return
    cam = orbit_lerp(prog(t, t_cut, S[3]), ((2.8, 0.8, 0.2), 13.0, 54.0, 10.0, 44.0), ((2.8, 0.8, 0.2), 12.0, 56.0, 6.0, 42.0))
    render_world(ctx, w, cam, comp, t, split=40)
    flash(ctx, t - t_cut, 0.2)

# ---------------------------------------------------------------- L3: the bike rack
def school_world(t, kids=True):
    w = World(DAY, 'day')
    w.grounds.append(static('yard', lambda: Ground(-60, 60, -50, 40, yard_zone, 4.0)))
    def build():
        out = [box(T(2, 0, -21), (26, 9, 8), '#C8553D', center=(0, 4.5, 0),
                   decals={'front': _school_front}),
               box(T(2, 0, -21), (26.6, 0.5, 8.6), '#E9E2D0', center=(0, 9.25, 0), cast=False),
               box(T(2, 0, -21), (8, 3, 6), '#B04A35', center=(0, 11.0, 0), cast=False),
               box(T(2, 12.5, -21), (0.2, 3.0, 0.2), '#DDDDDD', center=(0, 1.5, 0), cast=False)]
        flag = box(T(2, 12.5, -21), (1.8, 1.0, 0.08), '#3FA7D6', center=(0.95, 2.4, 0)); flag.cast = False
        out.append(flag)
        out += bike_rack(6.5, -2.5, 5)
        out += tree(-13, -2, 1.0) + tree(15, -3, 0.95)
        return out
    w.add(static('school', build))
    # shadows tied to the rack (ghosts standing in a row behind the rack, leashes from the bar)
    for k, look in enumerate(('kid1', 'kid2', 'kid3', 'you')):
        if look == 'you':
            continue
        tug = math.sin(t * 3 + k * 1.7)
        gp = pose(la=0.4 + 0.4 * tug, ra=0.4 - 0.4 * tug, ll=0.2 * tug, rl=-0.2 * tug, lean=0.1 * tug)
        gpos = (3.4 + k * 3.0, 0, -1.4 + 0.25 * tug)
        gs = avatar(LOOKS[look], gp, gpos, yaw=0.3)
        w.ghost(gs, eyes=(head_point(gp, gpos, 0.3), 0.9))
        nk = w.L.project(np.array([neck_point(gp, gpos, 0.3)]))[0]
        w.leash((3.4 + k * 3.0 - 0.3, 1.45, -2.5), nk, sag=0.3)
    if kids:
        for k, (look, x0, z0) in enumerate((('kid1', -3.4, 1.0), ('kid3', -1.4, 2.4), ('kid2', -2.6, 3.8))):
            u = t - S[3]
            z = z0 - 2.0 * u
            p = walk_pose(u * 0.8 + k * 0.4, expr='happy', blink=blink_at(t, k))
            w.add(avatar(LOOKS[look], p, (x0 + 0.3 * u, 0, z), PI + 0.15))
    return w

def _school_front(ctx, M, k, dark=0.0):
    for r in range(2):
        for c in range(6):
            if c in (2, 3) and r == 1:
                continue
            u0 = 0.06 + c * 0.155; v0 = 0.22 + r * 0.38
            setc(ctx, '#F4EFE6'); uv_rect(ctx, M, u0 - 0.008, v0 - 0.01, u0 + 0.108, v0 + 0.24); ctx.fill()
            setc(ctx, '#8FD3FF'); uv_rect(ctx, M, u0, v0, u0 + 0.1, v0 + 0.23); ctx.fill()
    setc(ctx, '#F4EFE6'); uv_rect(ctx, M, 0.4, 0.6, 0.6, 1.0); ctx.fill()
    setc(ctx, '#3A6EA5'); uv_rect(ctx, M, 0.415, 0.63, 0.495, 1.0); ctx.fill(); uv_rect(ctx, M, 0.505, 0.63, 0.585, 1.0); ctx.fill()
    setc(ctx, '#2B4A8A'); uv_rect(ctx, M, 0.33, 0.04, 0.67, 0.16); ctx.fill()
    x0, y0 = M(0.33, 0.04); x1, y1 = M(0.67, 0.16)
    hgt = abs(y1 - y0) * 0.66
    if hgt > 6:
        ctx.save(); ctx.select_font_face('Poppins ExtraBold', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        ctx.set_font_size(hgt); e = ctx.text_extents('SCHOOL'); cx, cy = M(0.5, 0.1)
        sc = min(1.0, abs(x1 - x0) * 0.85 / max(1, e.x_advance))
        ctx.translate(cx, cy); ctx.scale(sc, 1); setc(ctx, '#FFFFFF'); ctx.move_to(-e.x_advance / 2, hgt * 0.36)
        ctx.show_text('SCHOOL'); ctx.restore()

def sc_school(ctx, t):
    t_cut = cap_t(3, 'shadows') - 0.05
    w = school_world(t)
    if t < t_cut:
        cam = orbit_lerp(prog(t, S[3], t_cut), ((4.0, 3.6, -5.0), 34.0, 12.0, -4.0, 46.0), ((4.5, 3.6, -5.0), 30.0, 13.0, -2.0, 46.0))
        render_world(ctx, w, cam, comp, t, split=34)
        flash(ctx, t - S[3], 0.2)
        return
    w = school_world(t, kids=False)
    cam = orbit_lerp(prog(t, t_cut, S[4]), ((7.0, 0.6, 1.0), 17.0, 42.0, 40.0, 44.0), ((7.0, 0.6, 1.0), 15.5, 44.0, 36.0, 44.0))
    render_world(ctx, w, cam, comp, t, split=18)
    flash(ctx, t - t_cut, 0.2)

# ---------------------------------------------------------------- L4: noon
def noon_light(u):
    d = np.asarray(DAY['dir']) * (1 - u) + np.asarray(NOON['dir']) * u
    L = dict(DAY); L['dir'] = tuple(d)
    L['ambient'] = lerp(DAY['ambient'], NOON['ambient'], u)
    return L

def sc_noon(ctx, t):
    t1 = cap_t(4, 'sun is') + 0.55
    t2 = cap_t(4, 'nap') - 0.1
    if t < t1:                                                   # the sun, high
        lt = t - S[4]
        w = street_world(NOON, 'noon')
        folk(w, t - S[4], shadow_tiny=1.0)
        cam = cam_path(t, S[4], t1, ((1.0, 2.0, 12), (1.2, 2.0 + 9.0, 1.0)), ((1.0, 2.0, 12), (1.1, 2.0 + 10.0, 1.5)), 70, 66)
        render_world(ctx, w, cam, comp, t, split=30, dust=0.5)
        glow(ctx, W / 2, 420, 700, '#FFF6C0', 0.35 + 0.15 * math.sin(t * 6))
        flash(ctx, lt, 0.5, 0.25, (1, 0.97, 0.85))
        return
    if t < t2:                                                   # the shadows shrink and get pulled under feet
        u = ease(prog(t, t1 + 0.15, t1 + 1.3))
        w = street_world(noon_light(u), 'day')
        noon_group(w, t, u)
        cam = orbit_lerp(prog(t, t1, t2), ((3.2, 1.2, 3.4), 21.0, 40.0, -6.0, 44.0), ((3.2, 1.2, 3.4), 19.0, 42.0, -3.0, 44.0))
        render_world(ctx, w, cam, comp, t, split=30)
        flash(ctx, t - t1, 0.25)
        return
    # close: feet, tiny shadows napping
    w = street_world(NOON, 'noon')
    noon_group(w, t, 1.0, zz=True)
    cam = orbit_lerp(prog(t, t2, S[5]), ((3.2, 1.4, 3.0), 16.0, 22.0, -6.0, 44.0), ((3.2, 1.3, 3.0), 14.5, 22.0, -3.0, 42.0))
    render_world(ctx, w, cam, comp, t, split=18)
    flash(ctx, t - t2, 0.2)

NOON_GROUP = [('lady', 0.0, 3.0, 0.25), ('oldman', 3.2, 2.2, -0.1), ('kid1', 6.2, 3.4, -0.3)]

def noon_group(w, t, u, zz=False):
    """three people standing; their leashed shadows trot back and shrink under their feet as the sun climbs"""
    for k, (look, x, z, yaw) in enumerate(NOON_GROUP):
        p = pose(expr='happy' if u > 0.8 else 'smile', blink=blink_at(t, k + 3), ra=0.45, hy=0.1 * math.sin(t + k))
        pos = (x, 0, z)
        w.add(avatar(LOOKS[look], p, pos, yaw, cast=False))
        off = 2.6 * (1 - u)
        gp = pose(la=0.3 * (1 - u) * math.sin(t * 4 + k), ra=-0.3 * (1 - u) * math.sin(t * 4 + k))
        gpos = (x + off * 0.8, 0, z - off * 0.6)
        gs = avatar(LOOKS[look], gp, gpos, yaw)
        w.ghost(gs, eyes=(head_point(gp, gpos, yaw), 0.9 * (1 - u)) if u < 0.95 else None)
        hp = hand_point(LOOKS[look], p, pos, yaw, 'right')
        nk = w.L.project(np.array([neck_point(gp, gpos, yaw)]))[0]
        w.leash(hp, nk, sag=0.5 + 0.6 * u)
        if zz:
            w.add(Sprite(np.array([x + 0.6, 0.2, z + 0.9]), zz_sprite(t, k * 3, 0.6), bias=-3))

# ---------------------------------------------------------------- L5: but me?
def you_pose_walk(ph, amp=0.55, **kw):
    return walk_pose(ph, amp=amp, **kw)

def sc_me(ctx, t):
    t_cut = cap_t(5, 'my shadow') - 0.05
    if t < t_cut:                                     # "But me?" close on the narrator, palms out
        lt = t - S[5]
        w = street_world(DAY, 'day')
        folk(w, t - S[5] - 1.0, only=('kid2', 'oldman'))
        u = ease(prog(lt, 0.0, 0.3))
        p = pose(las=0.55 * u, ras=0.55 * u, la=0.7 * u, ra=0.7 * u, expr='happy', blink=blink_at(t, 7), hp=0.05)
        w.add(avatar(LOOKS['you'], p, (0, 0, 6.0), 0.15))
        cam = cam_path(t, S[5], t_cut, ((0.6, 4.7, 13.5), (0.2, 4.2, 6.0)), ((0.6, 4.7, 12.8), (0.2, 4.3, 6.0)), 40, 38)
        render_world(ctx, w, cam, comp, t, split=10)
        flash(ctx, lt, 0.25)
        return
    lt = t - t_cut
    w = street_world(DAY, 'day')
    folk(w, t - S[5], only=('kid2',))
    x = 6.0 - 1.9 * lt
    p = walk_pose(lt * 0.75, expr='happy', blink=blink_at(t, 7))
    w.add(avatar(LOOKS['you'], p, (x, 0, 5.6), -PI / 2, cast=True))     # attached shadow, trailing behind him
    cam = orbit((x + 0.9, 1.4, 7.0), 17.0, 22.0, -8.0, 42.0)
    render_world(ctx, w, cam, comp, t, split=16)
    flash(ctx, lt, 0.2)

# ---------------------------------------------------------------- L6/L7: night, the streetlight
LAMP_X = 0.0
LAMP_H = 10.5
def flick(t):
    """streetlight flicker in L6"""
    a = S[6] + 0.9
    if a < t < a + 1.6:
        k = int((t - a) * 18)
        return 0.15 if k % 3 == 0 or k in (5, 6, 11) else 1.0
    return 1.0

def night_street(t, fl=1.0):
    lp = lamp_pos(LAMP_X, -6.2, hgt=LAMP_H)
    w = street_world(NIGHT(tuple(lp), power=fl), 'night', lit=1.0)
    w.L.power = fl
    w.L.ambient = 0.2 + 0.1 * fl
    sl = streetlight(LAMP_X, -6.2, 1.0, flicker=fl, hgt=LAMP_H)
    for o in sl:
        o.cast = False
    w.add(sl)
    w.light_pools.append((np.array([lp[0], 0, lp[2]]), 8.5, '#FFD58A', 0.45 * fl))
    return w

def you_night_pose(t):
    """the narrator under the lamp: walks in, stops, looks up at the flicker, then turns his head"""
    stop_at = S[6] + 1.0
    if t < stop_at:
        x = -3.0 + 1.8 * (t - stop_at)
        p = walk_pose((t - stop_at) * 0.7, expr='smile', blink=blink_at(t, 3))
    else:
        x = -3.0
        p = pose(expr='worried', blink=blink_at(t, 3), hp=0.35 * ease(prog(t, stop_at, stop_at + 0.4)))
        p['hy'] = 0.6 * ease(prog(t, S[6] + 3.6, S[6] + 4.2))         # turns to look (the shadow did it first)
        p['las'] = 0.0
    return x, p

def you_wave(tt):
    """wave keyframes for L7 (narrator); the shadow uses tt-1.0"""
    w0 = S[7] + 0.15
    if tt < w0:
        return 0.0, 0.0
    u = ease(prog(tt, w0, w0 + 0.3))
    return 2.5 * u, 0.35 * math.sin((tt - w0) * 11) * u

def sc_night(ctx, t):
    t_cut = cap_t(6, 'and my') - 0.05
    fl = flick(t)
    w = night_street(t, fl)
    x, p = you_night_pose(t)
    pos = (x, 0, -3.6)
    w.add(avatar(LOOKS['you'], p, pos, 0.0, cast=False))
    gx, gp = you_night_pose(t + 1.0)                        # the shadow is one second AHEAD
    gpos = (gx, 0, -3.6)
    gs = avatar(LOOKS['you'], gp, gpos, 0.0)
    w.ghost(gs, eyes=(head_point(gp, gpos, 0.0), clamp((t - (S[6] + 2.4)) / 0.5) * 0.9))
    if t < t_cut:
        cam = orbit_lerp(prog(t, S[6], t_cut), ((-2.0, 3.4, -3.6), 22.0, 10.0, 4.0, 44.0), ((-2.0, 3.2, -3.6), 19.0, 10.0, 2.0, 44.0))
        render_world(ctx, w, cam, comp, t, split=24, dust=0.15, rim=('#FFD58A', 0.6, -4, -5))
    else:
        cam = orbit_lerp(prog(t, t_cut, S[7]), ((-4.4, 1.4, -3.2), 15.5, 36.0, 8.0, 44.0), ((-4.4, 1.4, -3.2), 14.0, 38.0, 5.0, 44.0))
        render_world(ctx, w, cam, comp, t, split=14, dust=0.1, rim=('#FFD58A', 0.6, -4, -5))
        flash(ctx, t - t_cut, 0.2)
    if fl < 0.5:
        tint(ctx, '#000000', 0.35)

def sc_wave(ctx, t):
    w = night_street(t, 1.0)
    x = -3.0
    a, wob = you_wave(t)
    p = pose(expr='worried' if t > S[7] + 1.0 else 'smile', blink=blink_at(t, 3), hy=0.6, hp=0.25,
             las=a, la=0.3 * a / 2.5 + wob)
    pos = (x, 0, -3.6)
    w.add(avatar(LOOKS['you'], p, pos, 0.0, cast=False))
    ga, gwob = you_wave(t - 1.0)                            # one second LATE
    gp = pose(hy=0.6, hp=0.25, las=ga, la=0.3 * ga / 2.5 + gwob)
    gs = avatar(LOOKS['you'], gp, pos, 0.0)
    w.ghost(gs, eyes=(head_point(gp, pos, 0.0), 0.9))
    cam = orbit_lerp(prog(t, S[7], S[8]), ((-4.3, 2.0, -3.0), 15.0, 30.0, 14.0, 44.0), ((-4.3, 2.0, -3.0), 13.5, 31.0, 11.0, 44.0))
    render_world(ctx, w, cam, comp, t, split=14, dust=0.1, rim=('#FFD58A', 0.6, -4, -5))
    flash(ctx, t - S[7], 0.2)

# ---------------------------------------------------------------- L8: the whole town is staring
def sc_stare(ctx, t):
    t_cut = cap_t(8, 'neighbor') - 0.05
    if t < t_cut:
        lt = t - S[8]
        w = street_world(MORNING, 'morning')
        campos = np.array([1.0, 4.6, 24.0 - 0.8 * lt])
        lineup = [('lady', -2.6, 6.0, 0.4), ('oldman', 3.8, 5.4, -0.5), ('kid3', 0.6, 3.0, 0.1),
                  ('man', -4.4, 0.6, 0.5), ('kid2', 4.8, -0.4, -0.4), ('mailman', 1.2, -2.4, 0.0)]
        for k, (look, x, z, yaw) in enumerate(lineup):
            st = ease(prog(lt, 0.15 + 0.12 * k, 0.5 + 0.12 * k))
            to = campos - np.array([x, 0, z])
            hy = clamp((((math.atan2(to[0], to[2]) - yaw + PI) % (2 * PI)) - PI), -1.2, 1.2)
            p = pose(expr='stare', hy=hy * st + 0.0, blink=blink_at(t, k + 2, 4.1), ra=0.45, look=(0.0, 0.0))
            pos = (x, 0, z)
            w.add(avatar(LOOKS[look], p, pos, yaw + (1 - st) * (0.9 if k % 2 else -0.9), cast=False))
            gpos = (x + 1.6 * (1 if k % 2 else -1), 0, z - 1.4)
            gp = pose(hy=hy * st)
            w.ghost(avatar(LOOKS[look], gp, gpos, yaw), eyes=(head_point(gp, gpos, yaw), 0.95))
            hp = hand_point(LOOKS[look], p, pos, yaw, 'right')
            nk = w.L.project(np.array([neck_point(gp, gpos, yaw)]))[0]
            w.leash(hp, nk, sag=0.5)
        cam = Cam(campos, np.array([0.8, 2.4, 0.0]), 46)
        render_world(ctx, w, cam, comp, t, split=20)
        flash(ctx, lt, 0.25)
        return
    lt = t - t_cut
    w = street_world(MORNING, 'morning')
    talk = 0.0
    a, b, c, d = 0, 0, 0, 0
    for a_, b_, c_, d_ in CAPS:
        if d_ and a_ <= t < b_ and a_ > S[8]:
            talk = 0.35 + 0.35 * abs(math.sin(t * 16))
    lean = ease(prog(lt, 0.0, 0.5))
    p = pose(expr='whisper', talk=talk, blink=blink_at(t, 5), la=1.9 * lean, las=-0.25 * lean, lean=0.12 * lean,
             hy=0.15, look=(-0.4, 0.0))
    w.add(avatar(LOOKS['neighbor'], p, (0.0, 0, 3.0), 0.35))
    gp = pose()
    gpos = (2.6, 0, 2.4)
    w.ghost(avatar(LOOKS['neighbor'], gp, gpos, 0.35), eyes=(head_point(gp, gpos, 0.35), 0.9))
    hp = hand_point(LOOKS['neighbor'], p, (0.0, 0, 3.0), 0.35, 'right')
    nk = w.L.project(np.array([neck_point(gp, gpos, 0.35)]))[0]
    w.leash(hp, nk)
    cam = orbit_lerp(prog(t, t_cut, S[9]), ((0.3, 4.0, 3.0), 13.0, 6.0, 12.0, 40.0), ((0.3, 4.1, 3.0), 11.5, 6.0, 9.0, 40.0))
    render_world(ctx, w, cam, comp, t, split=10)
    flash(ctx, lt, 0.25)

# ---------------------------------------------------------------- L9: the bedroom, the attic, the ceiling
ROOM = dict(x0=-6, x1=6, z0=-6, z1=6, h=7.0)
def room_shell(wall='#5B6C9A', floor='#8A6A4A', ceil='#D9D2C5', h=7.0, x0=-6, x1=6, z0=-6, z1=6, win=True):
    out = []
    def quad(P, col, dec=None):
        P = np.asarray(P, float)
        return Solid(P, [[(0, 1, 2, 3), col, dec, False]], cast=False)
    out.append(quad([(x0, 0, z0), (x1, 0, z0), (x1, 0, z1), (x0, 0, z1)], floor))
    out[-1].bias = 1000
    c = quad([(x0, h, z1), (x1, h, z1), (x1, h, z0), (x0, h, z0)], ceil); c.bias = 1000; out.append(c)
    for P in ([(x0, h, z0), (x1, h, z0), (x1, 0, z0), (x0, 0, z0)],          # back wall (faces +z)
              [(x1, h, z0), (x1, h, z1), (x1, 0, z1), (x1, 0, z0)],          # right wall
              [(x0, h, z1), (x0, h, z0), (x0, 0, z0), (x0, 0, z1)],          # left wall
              [(x1, h, z1), (x0, h, z1), (x0, 0, z1), (x1, 0, z1)]):         # front wall
        q = quad(P, wall); q.bias = 1000; out.append(q)
    return out

def bedroom_world(t, thump=0.0):
    L = dict(kind='point', pos=(3.5, 5.5, -4.0), ambient=0.22, tint='#BFD0FF', shadow='#05060C', shadow_a=0.6,
             fog='#0B0F1E', fog0=30, fog1=90, fog_max=0.3, power=0.9, reach=22)
    w = World(L, 'interior')
    def build():
        out = room_shell('#46557E', '#6B5238', '#B9B4AA')
        # window (moonlight) on the back wall
        win = Solid(np.array([(1.5, 5.2, -5.98), (5.0, 5.2, -5.98), (5.0, 2.6, -5.98), (1.5, 2.6, -5.98)]),
                    [[(0, 1, 2, 3), '#9FB6E8', None, True]], cast=False)
        win.bias = 900; out.append(win)
        out += [box(T(-1.5, 0, -3.0), (4.2, 1.1, 6.4), '#7A5434', center=(0, 0.55, 0)),       # bed
                box(T(-1.5, 0, -3.0), (4.0, 0.5, 6.2), '#EDEDED', center=(0, 1.3, 0)),
                box(T(-1.5, 0, -6.0), (4.2, 2.8, 0.4), '#7A5434', center=(0, 1.4, 0.2)),
                box(T(-1.5, 0, -5.2), (2.6, 0.5, 1.2), '#FFFFFF', center=(0, 1.8, 0)),       # pillow
                box(T(3.4, 0, -4.8), (1.6, 1.8, 1.4), '#5C3D24', center=(0, 0.9, 0)),         # nightstand
                box(T(3.4, 0, -4.8), (0.6, 0.8, 0.6), '#F2D28A', center=(0, 2.2, 0))]
        return out
    w.add(static('bedroom', build))
    p = pose(expr='scared', blink=0.0, look=(0.0, -0.4 if thump == 0 else -0.6))
    w.add([o for o in avatar(LOOKS['you'], p, (-1.5, 2.05, -0.5), yaw=0.0, pitch=-PI / 2, cast=False) if o.center[2] < -3.7])
    w.add(box(T(-1.5, 1.55, -1.9), (3.8, 0.95, 3.9), '#C8504A', center=(0, 0.45, 0)))          # blanket
    return w

def attic_world(t, beam=1.0):
    L = dict(kind='point', pos=(0.0, 3.2, 3.0), ambient=0.06, tint='#FFE2B0', shadow='#020203', shadow_a=0.8,
             fog='#05060A', fog0=6, fog1=30, fog_max=0.85, power=1.3 * beam, reach=16)
    w = World(L, 'interior')
    def build():
        out = room_shell('#3A2E26', '#4A3A2C', '#2E241E', h=5.0, x0=-8, x1=8, z0=-12, z1=6)
        for z in (-9, -5, -1, 3):
            out.append(box(T(0, 4.4, z), (16, 0.5, 0.5), '#2B211A', center=(0, 0, 0)))
        out += [box(T(-5, 0, -8), (2.4, 2.0, 2.0), '#8A6A44', center=(0, 1.0, 0)),
                box(T(-5.3, 0, -8), (1.6, 1.2, 1.6), '#9A7A54', center=(0, 2.6, 0)),
                box(T(5, 0, -6), (2.0, 1.6, 2.4), '#7A5A3A', center=(0, 0.8, 0)),
                box(T(4.0, 0, -10), (1.2, 3.0, 1.2), '#55606E', center=(0, 1.5, 0))]
        return out
    w.add(static('attic', build))
    return w

def sc_ceiling(ctx, t):
    t1 = cap_t(9, 'nobody') - 0.05
    t2 = cap_t(9, 'just a') - 0.05
    if t < t1:                                                     # in bed, eyes open; thumps overhead
        lt = t - S[9]
        th = max([0.0] + [clamp(1 - (t - k) / 0.25) for k in THUMPS if t >= k])
        w = bedroom_world(t, th)
        sh = 0.06 * th * math.sin(t * 60)
        cam = cam_path(t, S[9], t1, ((-1.5 + sh, 6.4, -2.2), (-1.5, 2.2, -4.9)), ((-1.5 + sh, 6.0, -2.9), (-1.5, 2.2, -4.95)), 50, 46)
        cam.near = 0.1
        render_world(ctx, w, cam, comp, t, split=40, rim=('#9FB6E8', 0.35, 3, -4), dust=0.2 + 0.5 * th, vig=0.75)
        tint(ctx, '#0A1030', 0.25)
        flash(ctx, lt, 0.2)
        return
    if t < t2:                                                     # the attic: nobody up there
        lt = t - t1
        w = attic_world(t)
        u = ease(prog(lt, 0.0, 0.6))
        p = pose(expr='scared', blink=blink_at(t, 2), hy=-0.55 * math.sin(lt * 2.4) * u, ra=1.5, las=0.0)
        y = -3.3 + 0.75 * u
        w.add([o for o in avatar(LOOKS['you'], p, (0.0, y, 3.0), PI, cast=False) if o.center[1] > 0.15])
        hole = Solid(np.array([(-1.4, 0.01, 4.4), (1.4, 0.01, 4.4), (1.4, 0.01, 1.6), (-1.4, 0.01, 1.6)]),
                     [[(0, 1, 2, 3), '#0B0B0D', None, True]], cast=False)
        hole.bias = 999; w.add(hole)
        sweep = 0.55 * math.sin(lt * 2.4) * u
        head = np.array([0.0, y + 4.4, 3.0])
        aim = np.array([math.sin(sweep) * -7.0, 1.2, 3.0 - 11.0])
        w.L.pos = head + (aim - head) * 0.18
        w.L.ambient = 0.2
        cam = cam_path(t, t1, t2, ((0.6, 3.6, -9.5), (0.0, 1.6, 3.0)), ((0.5, 3.4, -8.5), (0.0, 1.7, 3.0)), 52, 50)
        render_world(ctx, w, cam, comp, t, split=60, rim=('#FFE2B0', 0.35, 3, -3), dust=0.35, vig=0.8)
        _flashlight(ctx, cam, head + np.array([0.3, -0.3, -0.6]), aim)
        flash(ctx, lt, 0.2)
        return
    # the ceiling: a flat dark shape walking upside down
    lt = t - t2
    w = bedroom_world(t)
    w.L.ambient = 0.45
    w.L.power = 1.4
    cam = Cam((-1.5 + 0.12 * lt, 2.8, 0.2), (-1.4, 6.6, -4.2), 64)
    cam.near = 0.05
    render_world(ctx, w, cam, comp, t, split=60, rim=None, dust=0.15, vig=0.8,
                 after_items=lambda c, cm: _ceiling_walker(c, cm, w, t, lt))
    tint(ctx, '#0A1030', 0.2)
    flash(ctx, lt, 0.25)

THUMPS = []   # filled below once S is known

def _flashlight(ctx, cam, a, b):
    """a soft additive beam from world point a toward b"""
    A = cam.to_cam(np.array([a, b]))
    if A[0, 2] < 0.1 or A[1, 2] < 0.1:
        return
    (x0, y0), (x1, y1) = cam.scr(A)
    dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy) or 1; nx, ny = -dy / L, dx / L
    w0, w1 = 30, 0.45 * L
    g = cairo.LinearGradient(x0, y0, x1, y1)
    g.add_color_stop_rgba(0, 1, 0.93, 0.75, 0.32); g.add_color_stop_rgba(1, 1, 0.9, 0.7, 0.0)
    ctx.save(); ctx.set_operator(cairo.OPERATOR_ADD)
    ctx.move_to(x0 + nx * w0, y0 + ny * w0); ctx.line_to(x1 + nx * w1, y1 + ny * w1)
    ctx.line_to(x1 - nx * w1, y1 - ny * w1); ctx.line_to(x0 - nx * w0, y0 - ny * w0); ctx.close_path()
    ctx.set_source(g); ctx.fill()
    g2 = cairo.RadialGradient(x1, y1, 0, x1, y1, w1)
    g2.add_color_stop_rgba(0, 1, 0.92, 0.75, 0.22); g2.add_color_stop_rgba(1, 1, 0.9, 0.7, 0.0)
    ctx.set_source(g2); ctx.arc(x1, y1, w1, 0, 6.3); ctx.fill()
    ctx.restore()

def _ceiling_walker(ctx, cam, w, t, lt):
    """a body walking with its feet on the ceiling, flattened into the ceiling plane: head points down-screen"""
    ph = lt * 0.9
    p = walk_pose(ph, amp=0.6)
    xw = -4.2 + 1.3 * lt
    solids = avatar(LOOKS['you'], p, (0, 0, 0), yaw=PI / 2, scale=0.75)
    ctx.push_group()
    for o in solids:
        V = o.v.copy()
        # side profile (x = walk axis, y = height) laid into the ceiling plane: feet at far z, head toward camera
        P = np.stack([V[:, 0] + xw, np.full(len(V), ROOM['h'] - 0.02), -2.3 - V[:, 1] * 0.95 + V[:, 2] * 0.15], -1)
        C = cam.to_cam(P)
        if np.any(C[:, 2] < cam.near):
            continue
        Q = cam.scr(C)
        hull = _hull2(Q)
        if len(hull) < 3:
            continue
        ctx.move_to(*hull[0])
        for q in hull[1:]:
            ctx.line_to(*q)
        ctx.close_path(); ctx.set_source_rgba(0.02, 0.02, 0.04, 1); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(0.88)

# ---------------------------------------------------------------- L10: running to the mayor (huss huss huss)
def hall_world(t, lit=1.0, door=0.0):
    lp = (0.0, 6.0, -3.0)
    L = NIGHT(lp, 1.0)
    w = World(L, 'night')
    w.grounds.append(static('ground', street_ground))
    def build():
        out = [box(T(0, 0, -14), (22, 10, 9), '#D8D2C4', center=(0, 5, 0),
                   decals={'front': _windows(5, 2, 1.0, '#FFFFFF', '#8FD3FF', door=False, v0=0.15, v1=0.8)}),
               box(T(0, 0, -14), (23, 0.6, 9.6), '#BDB6A6', center=(0, 10.3, 0)),
               wedge(T(0, 10.6, -9.6), 23, 3.2, 1.0, '#A9A294'),
               box(T(0, 0, -8.0), (12, 0.5, 3.0), '#C9C3B5', center=(0, 0.25, 0)),           # steps
               box(T(0, 0, -8.6), (10, 1.0, 1.8), '#C9C3B5', center=(0, 0.5, 0))]
        for x in (-4.5, -1.5, 1.5, 4.5):
            out.append(box(T(x, 0, -8.8), (0.9, 9.6, 0.9), '#EFEAE0', center=(0, 4.8 + 0.5, 0)))
        out += streetlight(-9, -6.5, 1.0) + streetlight(9, -6.5, 1.0) + tree(-14, -9, 1.0) + tree(14, -10, 1.0)
        out.append(box(T(0, 0, -9.48), (3.2, 5.0, 0.1), '#FFC873', center=(0, 3.5, 0), emissive=('front',)))
        return out
    w.add(static('hall', build))
    w.light_pools.append((np.array([0, 0, -6.5]), 6.0, '#FFC873', 0.35))
    return w

def sc_run(ctx, t):
    t1 = cap_t(10, 'huss') - 0.02
    huss = [a for a, b, c, d in CAPS if S[10] <= a < S[11] and 'HUSS' in c.upper()]
    t2 = huss[1] - 0.02 if len(huss) > 1 else t1 + 0.6
    t3 = huss[2] - 0.02 if len(huss) > 2 else t2 + 0.6
    if t < t1:                                                     # running toward camera down the night street
        lt = t - S[10]
        w = night_street(t, 1.0)
        z = -3.0 + 0.0
        x = 8.0 - 6.5 * lt
        p = walk_pose(lt * 1.9, run=True, expr='scared', blink=0)
        w.add(avatar(LOOKS['you'], p, (x, 0, 1.0), -PI / 2 + 0.5, cast=True))
        cam = Cam((x - 9.0, 3.2, 6.0), (x, 2.6, 0.5), 52)
        render_world(ctx, w, cam, comp, t, split=16, dust=0.1, rim=('#FFD58A', 0.6, -4, -5))
        flash(ctx, lt, 0.25)
        return
    if t < t3:                                                     # side tracking, legs pumping (two quick cuts)
        lt = t - t1
        w = night_street(t, 1.0)
        x = -6.5 * (t - S[10]) + 4.0
        p = walk_pose((t - S[10]) * 1.9, run=True, expr='scared')
        w.add(avatar(LOOKS['you'], p, (x, 0, 1.0), -PI / 2, cast=True))
        if t < t2:
            cam = Cam((x, 2.6, 14.0), (x, 2.4, 1.0), 42)
        else:
            cam = Cam((x - 8.0, 1.4, 5.5), (x, 2.8, 1.0), 50)
        render_world(ctx, w, cam, comp, t, split=12, dust=0.1, rim=('#FFD58A', 0.6, -4, -5))
        _breath(ctx, cam, np.array([x - 1.2, 4.8, 1.0]), t - (t1 if t < t2 else t2))
        flash(ctx, t - (t1 if t < t2 else t2), 0.25)
        return
    lt = t - t3                                                    # up the town hall steps; the door opens
    w = hall_world(t)
    z = -1.5 - 3.0 * lt
    p = walk_pose(lt * 1.9, run=True, expr='scared')
    w.add(avatar(LOOKS['you'], p, (0.4, 0, z), PI, cast=True))
    cam = Cam((2.0, 4.6, 9.5), (0.0, 4.0, -8.0), 54)
    render_world(ctx, w, cam, comp, t, split=30, dust=0.15, rim=('#FFC873', 0.6, 4, -5))
    _breath(ctx, cam, np.array([0.4, 5.2, z + 0.6]), lt)
    flash(ctx, lt, 0.25)

def _breath(ctx, cam, p, lt):
    C = cam.to_cam(np.array([p]))
    if C[0, 2] < 0.2:
        return
    x, y = cam.scr(C)[0]; s = cam.focal / C[0, 2]
    for k in range(3):
        u = clamp((lt - k * 0.06) / 0.5)
        if 0 < u < 1:
            ctx.set_source_rgba(0.85, 0.9, 1.0, 0.35 * (1 - u))
            ctx.arc(x - s * (0.4 + 1.2 * u) * 0.6, y - s * 0.2 * u, s * (0.25 + 0.5 * u), 0, 6.3); ctx.fill()

# ---------------------------------------------------------------- L11: the mayor's truth
def mayor_set(t, w, talk, lean=0.0, look=(0.0, 0.0), expr='neutral'):
    p = pose(expr=expr, talk=talk, blink=blink_at(t, 9), lean=lean, hp=-0.1, look=look, la=0.3, ra=0.3)
    w.add(avatar(LOOKS['mayor'], p, (0.0, 0.5, -8.2), 0.0))
    gp = pose()
    gpos = (-2.4, 0.5, -7.6)
    w.ghost(avatar(LOOKS['mayor'], gp, gpos, 0.0), plane_y=0.5, eyes=(head_point(gp, gpos), 0.9))
    hp = hand_point(LOOKS['mayor'], p, (0.0, 0.5, -8.2), 0.0, 'right')
    nk = w.L.project(np.array([neck_point(gp, gpos)]), 0.5)[0]
    w.leash(hp, nk, sag=0.4)

def sc_mayor(ctx, t):
    t_cut = cap_t(11, "it's to") - 0.05
    talk = 0.0
    for a_, b_, c_, d_ in CAPS:
        if d_ and a_ <= t < b_ and S[11] <= a_ < S[12]:
            talk = 0.3 + 0.4 * abs(math.sin(t * 15))
    w = hall_world(t)
    if t < t_cut:
        lt = t - S[11]
        mayor_set(t, w, talk, 0.0, (0.0, 0.1), 'worried')
        w.add(avatar(LOOKS['you'], pose(expr='scared', hy=0.0, blink=blink_at(t, 1)), (3.2, 0.5, -4.6), PI + 0.5, cast=True))
        cam = orbit_lerp(prog(t, S[11], t_cut), ((-0.3, 4.6, -8.2), 12.0, 4.0, -16.0, 40.0), ((-0.3, 4.8, -8.2), 10.5, 4.0, -12.0, 40.0))
        render_world(ctx, w, cam, comp, t, split=12, rim=('#FFC873', 0.7, 4, -5))
        flash(ctx, lt, 0.2)
        return
    lt = t - t_cut
    mayor_set(t, w, talk, 0.12 * ease(prog(lt, 0, 0.6)), (0.0, 0.0), 'stare')
    cam = orbit_lerp(prog(t, t_cut, S[12]), ((0.0, 5.0, -8.2), 8.0, 2.0, 4.0, 38.0), ((0.0, 5.1, -8.2), 6.8, 0.0, 2.0, 38.0))
    render_world(ctx, w, cam, comp, t, split=10, rim=('#FF6A5A', 0.55, 4, -5))
    tint(ctx, '#3A0010', 0.12 * ease(prog(lt, 0.2, 1.5)))
    flash(ctx, lt, 0.25)

# ---------------------------------------------------------------- L12/L13: the mirror
MZ = -3.0   # mirror plane z (on the back wall of the bathroom)

def bath_world(t, sky='interior'):
    L = dict(kind='point', pos=(0.0, 6.4, 1.5), ambient=0.3, tint='#E8F2FF', shadow='#05060C', shadow_a=0.5,
             fog='#0B0F1E', fog0=40, fog1=90, fog_max=0.2, power=1.0, reach=20)
    w = World(L, sky)
    w.add(static('bath', lambda: room_shell('#7FB7B0', '#D8D8D8', '#EDEDED', h=7.5, x0=-5, x1=5, z0=MZ - 0.02, z1=9)
              + [box(T(0, 0, MZ + 0.8), (3.0, 2.8, 1.6), '#F4F4F4', center=(0, 1.4, 0)),
                 box(T(0, 0, MZ + 0.8), (2.0, 0.2, 1.1), '#BFD9E6', center=(0, 2.85, 0)),
                 box(T(0.0, 0, MZ + 0.15), (0.25, 0.6, 0.25), '#C0C0C0', center=(0, 3.1, 0))]))
    return w

YOU_M = (0.0, 0, MZ + 4.6)      # where you stand, facing the mirror (-z)

def reflect_solids(solids):
    out = []
    for o in solids:
        V = o.v.copy(); V[:, 2] = 2 * MZ - V[:, 2]
        s = Solid(V, o.faces, False, o.tag); s.dark = o.dark; s.alpha = o.alpha
        out.append(s)
    return out

def _mirror_draw(ctx, cam, w, t, refl_solids, refl_strokes, glass=1.0):
    """draw the reflected room + reflection inside the mirror rectangle"""
    rect = np.array([(-1.9, 7.0, MZ + 0.01), (1.9, 7.0, MZ + 0.01), (1.9, 3.3, MZ + 0.01), (-1.9, 3.3, MZ + 0.01)])
    C = cam.to_cam(rect)
    if np.any(C[:, 2] < cam.near):
        return
    Q = cam.scr(C)
    ctx.save()
    ctx.move_to(*Q[0])
    for q in Q[1:]:
        ctx.line_to(*q)
    ctx.close_path(); ctx.clip()
    setc(ctx, '#6FA39C'); ctx.paint()
    # reflected room: back wall behind you (z=9) mirrored to 2*MZ-9, plus the bathroom walls
    rw = World(w.L, 'interior')
    shell = room_shell('#7FB7B0', '#D8D8D8', '#EDEDED', h=7.5, x0=-5, x1=5, z0=MZ - 0.02, z1=9)
    rshell = reflect_solids(shell)
    for o, src in zip(rshell, shell):
        o.bias = 1000
    door = Solid(np.array([(-1.2, 5.5, 8.98), (1.2, 5.5, 8.98), (1.2, 0, 8.98), (-1.2, 0, 8.98)]),
                 [[(0, 1, 2, 3), '#B07A4A', None, False]], cast=False)
    rdoor = reflect_solids([door])[0]; rdoor.bias = 900
    draw_items(ctx, cam, rw, rshell + [rdoor], flip=True)
    draw_items(ctx, cam, rw, refl_solids, flip=True)
    for s in refl_strokes:
        _draw_stroke(ctx, cam, w.L, s)
    # glass sheen
    g = cairo.LinearGradient(Q[0][0], Q[0][1], Q[2][0], Q[2][1])
    g.add_color_stop_rgba(0, 1, 1, 1, 0.16 * glass); g.add_color_stop_rgba(0.35, 1, 1, 1, 0.02); g.add_color_stop_rgba(0.6, 1, 1, 1, 0.1 * glass)
    g.add_color_stop_rgba(1, 1, 1, 1, 0.0)
    ctx.set_source(g); ctx.paint()
    ctx.restore()
    # frame
    ctx.move_to(*Q[0])
    for q in Q[1:]:
        ctx.line_to(*q)
    ctx.close_path()
    ctx.set_source_rgba(0.55, 0.42, 0.25, 1); ctx.set_line_width(max(4, 0.25 * cam.focal / float(C[:, 2].mean()))); ctx.stroke()

def you_mirror_pose(t, grin=0.0):
    return pose(expr='scared' if t > S[12] + 2.6 else 'worried', blink=blink_at(t, 6), hp=0.05)

def refl_pose(t, hold=1.0, grin=0.0):
    p = pose(expr='grin' if grin > 0.5 else 'neutral', blink=0.0, hp=0.05, ra=1.55 * hold, la=0.0)
    return p

def sc_mirror(ctx, t):
    t_cut = cap_t(12, 'reflection') - 0.05
    w = bath_world(t)
    if t < t_cut:                                               # you run in and stop in front of the mirror
        lt = t - S[12]
        u = ease(prog(lt, 0.0, 0.9))
        z = YOU_M[2] + 4.0 * (1 - u)
        p = walk_pose(lt * 1.6, amp=0.6 * (1 - u), expr='worried') if u < 1 else you_mirror_pose(t)
        you = avatar(LOOKS['you'], p, (0.0, 0, z), PI, cast=True)
        w.add(you)
        rp = refl_pose(t, hold=0.0)
        refl = reflect_solids(avatar(LOOKS['you'], p, (0.0, 0, z), PI))
        cam = cam_path(t, S[12], t_cut, ((2.8, 6.4, 8.6), (-0.2, 4.4, MZ)), ((2.5, 6.2, 8.0), (-0.2, 4.5, MZ)), 50, 48)
        render_world(ctx, w, cam, comp, t, split=60, rim=('#E8F2FF', 0.4, 3, -4), dust=0.1,
                     mirror_fn=lambda c, cm: _mirror_draw(c, cm, w, t, refl, []))
        flash(ctx, lt, 0.25)
        return
    lt = t - t_cut                                              # push in: the reflection holds a leash
    p = you_mirror_pose(t)
    you = avatar(LOOKS['you'], p, YOU_M, PI, cast=True)
    w.add(you)
    hold = ease(prog(lt, 0.15, 0.6))
    grin = ease(prog(lt, 1.2, 1.6))
    rp = refl_pose(t, hold, grin)
    rsol = avatar(LOOKS['you'], rp, YOU_M, PI)
    refl = reflect_solids(rsol)
    hp = hand_point(LOOKS['you'], rp, YOU_M, PI, 'right'); hp[2] = 2 * MZ - hp[2]
    end = np.array([-1.2, 1.6, MZ - 1.2])
    strokes = []
    if hold > 0.05:
        st = Stroke([hp * (1 - u) + end * u - np.array([0, 0.4 * 4 * u * (1 - u), 0]) for u in np.linspace(0, 1, 12)], '#4A2A18', 0.1)
        strokes.append(st)
    cam = cam_path(t, t_cut, S[13], ((2.8, 6.3, 8.4), (-0.5, 4.3, MZ)), ((2.5, 6.1, 7.6), (-0.5, 4.4, MZ)), 46, 42)
    render_world(ctx, w, cam, comp, t, split=60, rim=('#E8F2FF', 0.4, 3, -4), dust=0.1,
                 mirror_fn=lambda c, cm: _mirror_draw(c, cm, w, t, refl, strokes))
    flash(ctx, lt, 0.25)

def sc_otherend(ctx, t):
    lt = t - S[13]
    w = bath_world(t)
    turn = ease(prog(t, cap_t(13, 'was me') - 0.1, cap_t(13, 'was me') + 0.5))
    p = pose(expr='scared', blink=0.0, hp=0.15 - 0.4 * ease(prog(lt, 0.2, 0.8)), hy=0.0)
    you = avatar(LOOKS['you'], p, YOU_M, PI, cast=False, dark=0.95 * turn, glow_eyes=turn > 0.5,
                 collar='#C8323A')
    w.add(you)
    rp = refl_pose(t, 1.0, 1.0)
    refl = reflect_solids(avatar(LOOKS['you'], rp, YOU_M, PI))
    hp = hand_point(LOOKS['you'], rp, YOU_M, PI, 'right'); hp[2] = 2 * MZ - hp[2]
    neck = neck_point(p, YOU_M, PI) + np.array([0, 0.05, -0.55])
    exitp = np.array([hp[0] * 0.5 + neck[0] * 0.5, 4.4, MZ])
    inner = Stroke([hp * (1 - u) + exitp * u - np.array([0, 0.3 * 4 * u * (1 - u), 0]) for u in np.linspace(0, 1, 10)], '#4A2A18', 0.14)
    outer = Stroke([exitp * (1 - u) + neck * u - np.array([0, 0.25 * 4 * u * (1 - u), 0]) for u in np.linspace(0, 1, 10)], '#4A2A18', 0.14)
    w.add(outer)
    tw = cap_t(13, 'was me') - 0.05
    if t < tw:      # over the shoulder: the grinning reflection, the leash coming out of the glass to your neck
        cam = cam_path(t, S[13], tw, ((2.9, 6.2, 8.2), (-0.5, 4.2, MZ)), ((2.6, 6.0, 7.4), (-0.5, 4.3, MZ)), 46, 44)
        render_world(ctx, w, cam, comp, t, split=60, rim=('#FF5A5A', 0.2, 3, -4), dust=0.1,
                     mirror_fn=lambda c, cm: _mirror_draw(c, cm, w, t, refl, [inner]))
    else:           # from the mirror: you are the flat dark one now, with a collar
        lt2 = t - tw
        cam = cam_path(t, tw, S[14], ((-0.9, 5.0, MZ - 2.2), (0.0, 4.3, YOU_M[2])), ((-0.7, 4.95, MZ - 1.4), (0.0, 4.35, YOU_M[2])), 46, 44)
        cam.near = 0.05
        render_world(ctx, w, cam, comp, t, split=60, rim=('#FF5A5A', 0.55, 3, -4), dust=0.1)
    tint(ctx, '#200008', 0.25 * turn)
    if 0 <= t - tw < 0.14:
        flash(ctx, t - tw, 0.6, 0.14, (1, 0.9, 0.9))
    flash(ctx, lt, 0.25)

# ---------------------------------------------------------------- L14: the question + loop back to frame 0
def sc_loop(ctx, t):
    tau = t - DUR                       # the opening street, approaching its first frame (tau -> 0)
    w = street_world(DAY, 'day')
    folk(w, tau)
    u = ease(prog(t, S[14], DUR - 1.0 / FPS))
    a = ((1.0, 3.0, 3.5), 14.0, 12.0, -14.0, 44.0)
    cam = orbit_lerp(u, a, CAM_A0)
    render_world(ctx, w, cam, comp, tau, split=26)
    flash(ctx, t - S[14], 0.25)

def follow_card(ctx, t):
    a = ease(prog(t, END + 0.05, END + 0.35)) * (1 - ease(prog(t, DUR - 0.55, DUR - 0.2)))
    if a <= 0:
        return
    ctx.save()
    ctx.set_source_rgba(0, 0, 0, 0.35 * a); ctx.rectangle(0, 0, W, H); ctx.fill()
    big_caption(ctx, 'FOLLOW', 860, 1.0)
    big_caption(ctx, 'FOR MORE', 1000, 1.0)
    ctx.select_font_face('Poppins ExtraBold', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(54); e = ctx.text_extents('EVERYSTORY')
    ctx.move_to(W / 2 - e.x_advance / 2, 1120); ctx.text_path('EVERYSTORY')
    ctx.set_source_rgba(0, 0, 0, a); ctx.set_line_width(12); ctx.stroke_preserve()
    ctx.set_source_rgba(0.9, 0.22, 0.27, a); ctx.fill()
    ctx.restore()
    if a < 1:   # fade the card itself (paint over with the scene is not possible -> alpha via group)
        pass

# ---------------------------------------------------------------- timeline
THUMPS[:] = [S[9] + 0.9, S[9] + 1.35, S[9] + 1.8, S[9] + 2.25]
TIMELINE = [
    (0.0, S[1], sc_rule, 1240),
    (S[1], S[2], sc_mail, 1280),
    (S[2], S[3], sc_grandma, 1300),
    (S[3], S[4], sc_school, 1320),
    (S[4], S[5], sc_noon, 1320),
    (S[5], S[6], sc_me, 1330),
    (S[6], S[7], sc_night, 1320),
    (S[7], S[8], sc_wave, 1320),
    (S[8], S[9], sc_stare, 1300),
    (S[9], S[10], sc_ceiling, 1330),
    (S[10], S[11], sc_run, 1350),
    (S[11], S[12], sc_mayor, 1560),
    (S[12], S[13], sc_mirror, 1350),
    (S[13], S[14], sc_otherend, 1420),
    (S[14], DUR + 1, sc_loop, 1300),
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
                ctx.push_group()
                follow_card(ctx, t)
                ctx.pop_group_to_source(); ctx.paint()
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
            t = 0.0                      # the loop: the very last frame is the opening frame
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
    rng = np.random.default_rng(31)
    def note(t0, f, d=0.35, g=0.08, bright=1.0):
        t = tr.t(d)
        env = np.exp(-t * 9) * np.minimum(1, t / 0.004)
        s = np.sin(2 * np.pi * f * t) + 0.35 * bright * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 20)
        tr.add(t0, s * env, g)
    def bass(t0, f, d=0.4, g=0.08):
        t = tr.t(d); tr.add(t0, np.sin(2 * np.pi * f * t) * np.exp(-t * 5) * np.minimum(1, t / 0.01), g)
    def whoosh(t0, d=0.3, g=0.12):
        t = tr.t(d); tr.add(t0, tr.lowpass(rng.standard_normal(len(t)), 10) * np.sin(np.pi * t / d), g)
    def click(t0, g=0.2, d=0.04):
        t = tr.t(d); tr.add(t0, rng.standard_normal(len(t)) * np.exp(-t * 120), g)
    def bark(t0, g=0.25):
        for k, off in enumerate((0.0, 0.18)):
            t = tr.t(0.14)
            f = 520 - 900 * t
            ph = 2 * np.pi * np.cumsum(f) / SR
            s = np.tanh(3 * np.sin(ph)) * np.sin(np.pi * t / 0.14)
            tr.add(t0 + off, s, g * (1 - 0.3 * k))
    def thump(t0, g=0.7):
        t = tr.t(0.4)
        tr.add(t0, (np.sin(2 * np.pi * 60 * t) * np.exp(-t * 14) + tr.lowpass(rng.standard_normal(len(t)), 20) * np.exp(-t * 25) * 2), g)
    def breath(t0, d=0.42, g=0.45):
        t = tr.t(d)
        n = rng.standard_normal(len(t))
        hi = n - tr.lowpass(n, 6)                                   # airy, high
        env = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.5
        tr.add(t0, hi * env * 1.4, g)
    def buzz(t0, d, g=0.12):
        t = tr.t(d); s = np.sign(np.sin(2 * np.pi * 120 * t)) * 0.5 * (np.sin(2 * np.pi * 9 * t) > 0)
        tr.add(t0, tr.lowpass(s, 4), g)
    # playful day music: pentatonic marimba, 112 bpm, until the night
    bpm = 112; beat = 60 / bpm
    mel = [0, 4, 7, 9, 7, 4, 2, 4, 0, 2, 4, 7, 9, 12, 9, 7]
    base = 392.0
    night = S[6] - 0.1
    k = 0
    tt = 0.15
    # NOMUSIC=1: music muted (Ege adds the song in the YouTube app); the loop still runs at gain 0
    # so the random noise of every SFX after it stays identical to the original mix
    mg = 0.0 if NOMUSIC else 1.0
    while tt < night - 0.2:
        semis = mel[k % len(mel)]
        note(tt, base * 2 ** (semis / 12), 0.3, 0.07 * mg)
        if k % 2 == 0:
            bass(tt, base / 4 * (2 ** ([0, 0, 5, 7][(k // 4) % 4] / 12)), 0.4, 0.09 * mg)
        if k % 4 == 2:
            click(tt, 0.05 * mg, 0.02)
        tt += beat / 2; k += 1
    # loop: the same music returns for the last line so it can loop into the start
    tt = S[14] - 0.1; k = 0
    while tt < DUR - 0.05:
        note(tt, base * 2 ** (mel[k % len(mel)] / 12), 0.3, 0.07 * mg)
        if k % 2 == 0:
            bass(tt, base / 4 * (2 ** ([0, 0, 5, 7][(k // 4) % 4] / 12)), 0.4, 0.09 * mg)
        tt += beat / 2; k += 1
    # joke accents
    bark(cap_t(1, 'chase') + 0.05, 0.22)
    whoosh(cap_t(1, 'so it') - 0.05, 0.3, 0.15)
    for cut in (cap_t(0, 'shadow'), S[1], S[2], cap_t(2, 'just'), S[3], cap_t(3, 'shadows'), S[4], cap_t(4, 'sun is') + 0.55,
                cap_t(4, 'nap'), S[5], cap_t(5, 'my shadow')):
        whoosh(cut - 0.08, 0.22, 0.08)
    note(cap_t(5, 'but me') , 523.25, 0.5, 0.1); note(cap_t(5, 'but me') + 0.12, 659.25, 0.5, 0.1)
    # night: music drops, a low hum comes in
    tr.drone(night, S[11] + 2.0 - night, 0.09)
    tr.drone(S[11], S[14] - S[11], 0.12)
    a = S[6] + 0.9
    for kk in range(10):
        if kk % 3 == 0 or kk in (5, 6):
            buzz(a + kk / 18 * 3, 0.06, 0.1)
    tr.stinger(cap_t(6, 'and my') + 0.1, 0.5)
    tr.stinger(cap_t(7, 'it waved') + 0.6, 0.55)
    tr.heartbeat(S[7], S[8] - S[7], bpm=96, gain=0.3)
    tr.stinger(cap_t(8, 'neighbor'), 0.4)
    for th in THUMPS:
        thump(th, 0.6)
    tr.heartbeat(S[9] + 2.4, S[10] - S[9] - 2.4, bpm=110, gain=0.3)
    tr.stinger(cap_t(9, 'just a') + 0.05, 0.6)
    # run: steps + huss huss huss
    tr.steps(S[10], S[11] - S[10], every=0.16, gain=0.2)
    for a_, b_, c_, d_ in CAPS:
        if S[10] <= a_ < S[11] and 'HUSS' in c_.upper():
            breath(a_ - 0.03, 0.4, 0.35)
    tr.stinger(cap_t(11, "it's to") + 0.1, 0.55)
    tr.stinger(cap_t(12, 'reflection') + 0.1, 0.6)
    tr.stinger(cap_t(13, 'was me'), 0.95)
    tr.buf[int((S[14] - 0.15) * SR):int((S[14] + 0.05) * SR)] *= np.linspace(1, 0.2, int((S[14] + 0.05) * SR) - int((S[14] - 0.15) * SR))
    return tr.buf

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'video'
    OUT.mkdir(exist_ok=True)
    if mode == 'stills':
        ts = [float(x) for x in sys.argv[2:]]
        if not ts:
            ts = sorted(set([round(s + 0.4, 2) for s in S] + [round(s + DURS[i] * 0.8, 2) for i, s in enumerate(S)]
                            + [0.0, END + 0.6, DUR - 1 / FPS]))
        render_stills(ts, OUT / 'stills')
        print('stills ->', OUT / 'stills', 'dur', round(DUR, 2), [round(s, 2) for s in S])
    elif mode == 'part':                        # render a frame range: part k n
        k, n = int(sys.argv[2]), int(sys.argv[3])
        N = int(round(DUR * FPS)); step = (N + n - 1) // n
        render_video(OUT / f'part{k}.mp4', k * step, (k + 1) * step)
    elif mode == 'nomusic':                     # same picture as videos/inthistown_01.mp4, audio without music
        NOMUSIC = True
        mix_audio(voice_track(), build_sfx(), OUT / 'mix_nomusic.wav')
        src = HERE.parent.parent / 'videos' / 'inthistown_01.mp4'
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(src), '-i', str(OUT / 'mix_nomusic.wav'),
                        '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
                        '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-shortest', '-movflags', '+faststart',
                        str(OUT / 'final_nomusic.mp4')], check=True)          # picture copied, only the audio changes
        print('final ->', OUT / 'final_nomusic.mp4')
    elif mode == 'audio':
        mix_audio(voice_track(), build_sfx(), OUT / 'mix.wav')
    else:
        render_video(OUT / 'video_silent.mp4')
        mix_audio(voice_track(), build_sfx(), OUT / 'mix.wav')
        mux(OUT / 'video_silent.mp4', OUT / 'mix.wav', OUT / 'final.mp4')
        print('final ->', OUT / 'final.mp4', round(DUR, 2), 's')
