"""Lockdown — Part 7 (cinematic 2.5D).

Usage (from the repo root, after tools/setup.sh):
  python3 episodes/lockdown_07/episode.py stills      # QA frames -> out/stills
  python3 episodes/lockdown_07/episode.py video       # full render + audio mix -> out/final.mp4

Lines 5, 8 and 13 come out of the library desk phone's speaker. Line 13 is Maya's whisper from line 7
(vo/l13.mp3 is a copy of vo/l07.mp3) played back through the phone: the thing on the line repeats it.
"""
import json, math, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'engine'))
import numpy as np
import cairo
from engine import *
from lock_sets import *
from cine import Episode, Cine, word_captions, grade, end_card, render_stills, render_video, load_audio, radio_filter, mix_audio, mux
from sfx import Track, SR

OUT = HERE / 'out'
DURS = json.load(open(HERE / 'vo' / 'durs.json'))
TEXT = ["One question decides if this voice is human.",
        "The library phone is still on speaker. Someone is breathing on the line.",
        '"Hart. What did you text me this morning?"',
        "A text isn't a sound. Something that only listens shouldn't know it.",
        "Five seconds. Ten. Nothing.",
        '"Do not go to the gym. Dawson isn\'t Dawson anymore."',
        "Word for word. Maya lets out a breath.",
        '"It\'s really him."',
        '"The front doors are chained from outside. Use the cafeteria kitchen. Ten minutes."',
        "Reyes grabs his keys. Then he stops cold.",
        "This morning, he read that text out loud. To the whole class.",
        "Right under the classroom speaker.",
        "Then the phone speaks again. In Maya's voice.",
        '"It\'s really him."',
        "So who's waiting for you in the kitchen?"]
RADIO_LINES = (5, 8, 13)      # the desk phone's speaker
EP = Episode(TEXT, DURS, gaps={0: 0.25, 1: 0.3, 2: 0.4, 3: 0.9, 4: 1.4, 5: 0.4, 6: 0.15, 7: 0.45, 8: 0.4, 9: 0.3,
                               10: 0.2, 11: 0.6, 12: 0.25, 13: 0.8})
S, DURS, END, DUR = EP.S, EP.durs, EP.end, EP.dur
cine = Cine()
CALL0 = 64                    # the call has been open ~1 min when Part 7 starts
STOP = S[9] + 2.3             # "Then he stops cold."
NOTE_CHAT = [(0.0, 'DO NOT go to the gym.', False, False), (0.0, "Dawson isn't Dawson anymore.", False, False)]

# ---------------------------------------------------------------- helpers
def dim(c, a):
    setc(c, '#050A18', a); c.set_operator(cairo.OPERATOR_ATOP); c.paint(); c.set_operator(cairo.OPERATOR_OVER)

def vignette_dark(ctx, a=0.75):
    g = cairo.RadialGradient(W / 2, H * 0.45, H * 0.2, W / 2, H * 0.45, H * 0.75)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, a)
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()

def red_pulse(ctx, t, base=0.35, rate=1.3):
    pulse = 0.5 + 0.5 * math.sin(t * 2 * math.pi * rate)
    g = cairo.RadialGradient(W / 2, H / 2, H * 0.25, W / 2, H / 2, H * 0.7)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0.3, 0, 0, base + 0.25 * pulse)
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()

def glitch(ctx, t, amt=1.0):
    import random as _r
    rng = _r.Random(int(t * 10))
    for _ in range(int(3 + 4 * amt)):
        y = rng.uniform(0, H); h = rng.uniform(6, 40)
        setc(ctx, '#FFFFFF' if rng.random() < 0.5 else '#000000', 0.12 * amt)
        ctx.rectangle(0, y, W, h); ctx.fill()

def phone_lines(t):
    secs = CALL0 + int(t)
    return ('MAIN OFFICE', f'CONNECTED {secs // 60:02d}:{secs % 60:02d}')

def breathing(t, k=1.0):
    """slow breath on the line -> faint sound rings"""
    return k * (0.25 + 0.25 * math.sin(t * 2 * math.pi / 2.6))

def whisper_mouth(t, active):
    return 0.55 * talk_at(t, active)

# ---------------------------------------------------------------- scenes
def sc_hook(ctx, t):
    """the desk phone, connected, someone breathing on the line"""
    lt = t - S[0]
    ctx.save(); camera(ctx, 1.55 - 0.15 * ease(prog(lt, 0, DURS[0] + 0.2)), 620, 960)
    desk_phone(ctx, t, phone_lines(t), speaker=1.0, talk=breathing(t))
    ctx.restore()
    vignette_dark(ctx, 0.7)
    red_pulse(ctx, t, 0.2, 0.8)
    glitch(ctx, t, max(0.2, 1 - lt / 0.7))

def sc_line(ctx, t):
    lt = t - S[1]
    def bg(b, t):
        camera(b, 2.0, 590, 1100)
        library_desk(b, t, ripped=1.0, phone=1.0)
    def fg(c, t):
        camera(c, 1.0 + 0.05 * ease(prog(lt, 0, 5.0)), W / 2, 960)
        for (x, look, seed, f) in ((200, 'maya', 2, 1), (880, 'reyes', 6, -1), (560, 'you', 1, 0)):
            p = default_pose(); p.update(look=(0.3 * f, 0.8), brow=1.0, blink=blink_at(t, seed))
            draw_character(c, x, 2250 if f == 0 else 2120, 1.45 if f == 0 else 1.3, look, p, facing=f)
        dim(c, 0.45)
    cine.frame(ctx, t, bg, fg, blur=4, rim=('#9FD3A8', 0.35, 0, -5), dust=0.3, vig=0.7)

def sc_ask(ctx, t):
    """Reyes leans down to the phone and whispers his question"""
    lt = t - S[2]
    def bg(b, t):
        camera(b, 2.4, 600, 1110)
        library_desk(b, t, ripped=1.0, phone=1.0)
    def fg(c, t):
        camera(c, 1.0 + 0.06 * ease(prog(lt, 0, 3.6)), W / 2, 1100)
        lean = ease(prog(lt, 0, 0.8))
        p = default_pose(); p.update(look=(1, 0.55), brow=0.9, blink=blink_at(t, 6), lean=0.1 * lean,
                                     arm_f=lerp(0.1, 0.75, lean), elbow_f=lerp(0.15, 0.55, lean),
                                     mouth=whisper_mouth(t, lt < DURS[2]))
        draw_character(c, 430, 2200, 2.2, 'reyes', p, facing=1)
        dim(c, 0.3)
    cine.frame(ctx, t, bg, fg, blur=5, rim=('#9FD3A8', 0.45, 6, -4), dust=0.3, vig=0.7)

def sc_text(ctx, t):
    phone_chat(ctx, t, 'VP Hart', NOTE_CHAT)
    text_c(ctx, 'Today 8:51 AM', W / 2, 520, 28, '#8E8E93', False)
    lt = t - S[3]
    a = ease(prog(lt, 1.6, 2.0))
    if a > 0:                                      # it's text, not sound: a crossed-out speaker icon
        ctx.save(); ctx.translate(W / 2, 1220); ctx.scale(1 + 0.15 * (1 - a), 1 + 0.15 * (1 - a))
        setc(ctx, '#000000', 0.55 * a); circle(ctx, 0, 0, 120); ctx.fill()
        setc(ctx, '#FFFFFF', a)
        poly(ctx, [(-60, -25), (-30, -25), (10, -60), (10, 60), (-30, 25), (-60, 25)]); ctx.fill()
        ctx.set_line_width(9)
        for r in (35, 60):
            ctx.arc(10, 0, r, -0.7, 0.7); ctx.stroke(); ctx.new_path()
        setc(ctx, '#FF453A', a); ctx.set_line_width(14)
        ctx.move_to(-80, -80); ctx.line_to(80, 80); ctx.stroke()
        ctx.restore()

def sc_wait(ctx, t):
    lt = t - S[4]
    ctx.save(); camera(ctx, 1.2 + 0.45 * ease(prog(lt, 0, DURS[4] + 1.4)), 620, 830)
    desk_phone(ctx, t, phone_lines(t), speaker=1.0, talk=breathing(t, max(0, 1 - lt / 0.8)))
    ctx.restore()
    vignette_dark(ctx, 0.75 + 0.1 * ease(prog(lt, 0, 3)))

def sc_answer(ctx, t):
    lt = t - S[5]
    ctx.save(); camera(ctx, 1.6 + 0.2 * ease(prog(lt, 0, DURS[5] + 0.4)), 700, 1250)
    desk_phone(ctx, t, phone_lines(t), speaker=1.0, talk=1.0 if lt < DURS[5] else 0.2)
    ctx.restore()
    vignette_dark(ctx, 0.7)
    if lt < 0.12:
        setc(ctx, '#FFFFFF', 0.2); ctx.rectangle(0, 0, W, H); ctx.fill()

def sc_relief(ctx, t):
    lt = t - S[6]
    def bg(b, t):
        camera(b, 1.6, 590, 1000)
        library_desk(b, t, ripped=1.0, phone=1.0)
    def fg(c, t):
        camera(c, 1.0 + 0.04 * ease(prog(lt, 0, 4.0)), W / 2, 960)
        ex = ease(prog(lt, 1.4, 2.6))
        for (x, look, seed, f) in ((240, 'reyes', 6, 1), (840, 'you', 1, -1)):
            p = default_pose(); p.update(look=(0.6 * f, 0.4), brow=0.8, blink=blink_at(t, seed))
            draw_character(c, x, 2130, 1.3, look, p, facing=f)
        p = default_pose(); p.update(look=(0, 0.2 + 0.4 * ex), brow=1.0 - 0.9 * ex, blink=0.7 * ex, tilt=0.05 * ex, bob=8 * ex)
        draw_character(c, 540, 2300, 1.6, 'maya', p, facing=0)
        dim(c, 0.35)
    cine.frame(ctx, t, bg, fg, blur=4, rim=('#9FD3A8', 0.35, 0, -5), dust=0.35, vig=0.65)

def sc_maya(ctx, t):
    lt = t - S[7]
    def bg(b, t):
        camera(b, 1.2, 540, 900)
        library_dark(b, t, beam=0.6)
    def fg(c, t):
        camera(c, 1.0 + 0.05 * ease(prog(lt, 0, 2.2)), W / 2, 1000)
        p = default_pose(); p.update(look=(0.2, 0.2), brow=0.2, blink=blink_at(t, 2), tilt=0.04,
                                     mouth=whisper_mouth(t, lt < DURS[7]))
        draw_character(c, 540, 2250, 2.4, 'maya', p, facing=0)
        dim(c, 0.25)
    cine.frame(ctx, t, bg, fg, blur=6, rim=('#DDE8F5', 0.4, -4, -5), dust=0.4, vig=0.6)

def sc_doors(ctx, t):
    """what Hart describes: the front doors, chained from the outside"""
    lt = t - S[8]
    ctx.save(); camera(ctx, 1.0 + 0.35 * ease(prog(lt, 0, DURS[8] + 0.4)), 560, 1050)
    front_doors_chained(ctx, t, rattle=1.0 if 1.0 < lt < 1.6 else 0.0, figures=ease(prog(lt, 1.8, 3.4)))
    ctx.restore()
    vignette_dark(ctx, 0.7)

def sc_keys(ctx, t):
    lt = t - S[9]
    stop = t >= STOP
    sx, sy = shake_offset(t, 10 * math.exp(-max(0, t - STOP) * 8) if stop else 0)
    ctx.save(); camera(ctx, (1.0 + 0.05 * ease(prog(lt, 0, 2.2))) * (1.15 if stop else 1.0), 560, 1000, sx, sy)
    keys_close(ctx, t, grab=ease(prog(lt, 0.15, 0.9)), freeze=1.0 if stop else 0.0)
    ctx.restore()
    vignette_dark(ctx, 0.65 + (0.15 if stop else 0))

def sc_flash_read(ctx, t):
    """flashback, 8:51 AM: Reyes reads Hart's text aloud to the class"""
    lt = t - S[10]
    def bg(b, t):
        camera(b, 1.05, W / 2, 960)
        classroom(b, t, dark=0.55)
    def fg(c, t):
        camera(c, 1.0 + 0.05 * ease(prog(lt, 0, 5.0)), W / 2, 960)
        p = default_pose(); p.update(arm_f=1.75, elbow_f=0.95, hold='phone', look=(-0.6, 0.4), brow=1.0,
                                     blink=blink_at(t, 6), mouth=talk_at(t, lt < DURS[10] - 0.3) * 0.7)
        draw_character(c, 700, 1760, 1.4, 'reyes', p, facing=-1)
        for k, (x, y, s) in enumerate(((130, 2010, 1.15), (330, 2060, 1.2))):
            q = default_pose(); q.update(look=(1, -0.3), brow=0.8, blink=blink_at(t, k + 3))
            draw_character(c, x, y, s, STUDENTS[k], q, facing=1)
        q = default_pose(); q.update(look=(1, -0.3), brow=0.9, blink=blink_at(t, 2))
        draw_character(c, 900, 2100, 1.25, 'maya', q, facing=-1)
        dim(c, 0.3)
    cine.frame(ctx, t, bg, fg, blur=3, rim=('#FFE2B0', 0.3, -3, -4), dust=0.5, vig=0.6)
    flashback(ctx, t, 1.0)

def sc_flash_speaker(ctx, t):
    lt = t - S[11]
    ctx.save(); camera(ctx, 1.0 + 0.25 * ease(prog(lt, 0, DURS[11] + 0.6)), 640, 700)
    intercom_close(ctx, t, red=0.75 + 0.25 * math.sin(t * 5))
    cx, cy = W / 2, 820
    for r in range(3):                              # sound flowing INTO the grille
        ph = 1 - (t * 0.9 + r / 3) % 1
        ctx.set_line_width(6 * ph + 1); setc(ctx, '#FFF2C4', 0.5 * ph)
        ctx.arc(cx, cy, 360 + ph * 380, -0.6, 0.6); ctx.stroke(); ctx.new_path()
        ctx.arc(cx, cy, 360 + ph * 380, math.pi - 0.6, math.pi + 0.6); ctx.stroke(); ctx.new_path()
    ctx.restore()
    flashback(ctx, t, 1.0)

def sc_again(ctx, t):
    lt = t - S[12]
    on = ease(prog(lt, DURS[12] - 0.2, DURS[12] + 0.1))
    ctx.save(); camera(ctx, 1.25 + 0.3 * ease(prog(lt, 0, DURS[12] + 0.3)), 700, 1200)
    desk_phone(ctx, t, phone_lines(t), speaker=1.0, talk=breathing(t) * (1 - on) + on)
    ctx.restore()
    vignette_dark(ctx, 0.72)

def sc_maya_voice(ctx, t):
    lt = t - S[13]
    if lt < 1.85:
        ctx.save(); camera(ctx, 1.9 + 0.2 * ease(prog(lt, 0, 1.85)), 760, 1420)
        desk_phone(ctx, t, phone_lines(t), speaker=1.0, talk=1.0)
        ctx.restore()
        vignette_dark(ctx, 0.7)
        glitch(ctx, t, 0.8)
        red_pulse(ctx, t, 0.25, 1.6)
        return
    def bg(b, t):
        camera(b, 1.2, 540, 900)
        library_dark(b, t, beam=0.5)
    def fg(c, t):
        camera(c, 1.04, W / 2, 1000)
        up = ease(prog(lt, 1.85, 2.1))
        p = default_pose(); p.update(look=(0, 0.0), brow=1.0, blink=0.0, arm_f=lerp(0.1, 2.75, up), elbow_f=lerp(0.15, 1.5, up),
                                     arm_b=lerp(0.05, 2.65, up), elbow_b=lerp(0.12, 1.45, up))
        draw_character(c, 540, 2250, 2.4, 'maya', p, facing=0)
        dim(c, 0.3)
    cine.frame(ctx, t, bg, fg, blur=6, rim=('#FF6B6B', 0.4, 0, -6), dust=0.3, vig=0.7)

def sc_kitchen(ctx, t):
    lt = t - S[14]
    ctx.save(); camera(ctx, 1.0 + 0.45 * ease(prog(lt, 0, DURS[14] + 0.8)), 400, 900)
    kitchen_doors(ctx, t, eyes=ease(prog(lt, 1.4, 1.9)), swing=1.0)
    ctx.restore()
    vignette_dark(ctx, 0.7)
    red_pulse(ctx, t, 0.2, 0.9)

def sc_end(ctx, t):
    end_card(ctx, EP, t, 'PART 8?', 'LOCKDOWN')

TIMELINE = [
    (0, S[1], sc_hook, 1740),
    (S[1], S[2], sc_line, 1300),
    (S[2], S[3], sc_ask, 1680),
    (S[3], S[4], sc_text, 1750),
    (S[4], S[5], sc_wait, 1720),
    (S[5], S[6], sc_answer, 1500),
    (S[6], S[7], sc_relief, 1380),
    (S[7], S[8], sc_maya, 1720),
    (S[8], S[9], sc_doors, 1640),
    (S[9], S[10], sc_keys, 1500),
    (S[10], S[11], sc_flash_read, 1440),
    (S[11], S[12], sc_flash_speaker, 1500),
    (S[12], S[13], sc_again, 1500),
    (S[13], S[14], sc_maya_voice, 1720),
    (S[14], END, sc_kitchen, 1660),
    (END, DUR + 1, sc_end, None),
]

# ---------------------------------------------------------------- audio
def build_sfx():
    tr = Track(DUR)
    tr.drone(0, END, 0.08)
    def crackle(tm, d, g=0.25):
        n = tr.rng.standard_normal(int(d * SR)); gate = (tr.rng.random(len(n)) < 0.02).astype(float)
        tr.add(tm, tr.lowpass(n * gate, 3) * 6, g)
    def click(tm, g=0.35, f=900):
        t = tr.t(0.05); tr.add(tm, np.sin(2 * np.pi * f * t) * np.exp(-t * 90), g)
    def breath(t0, d, g=0.05):
        """slow breathing through a phone speaker: band-limited noise swelling in and out"""
        t = tr.t(d); n = tr.lowpass(tr.rng.standard_normal(len(t)), 6)
        n = n - tr.lowpass(n, 40)
        env = np.clip(np.sin(2 * np.pi * t / 2.6), 0, 1) ** 2
        tr.add(t0, n * env * 8, g)
    def jingle(t0, g=0.08):
        for k in range(7):
            t = tr.t(0.12); f = 3200 + 900 * ((k * 37) % 5)
            tr.add(t0 + k * 0.035, np.sin(2 * np.pi * f * t) * np.exp(-t * 40), g)
    crackle(0.0, S[2], 0.15)
    breath(0.0, S[2] + 0.3, 0.07)
    tr.stinger(0.15, 0.6)
    tr.heartbeat(S[1], S[5] - S[1], bpm=78, gain=0.45)
    crackle(S[2], DURS[2], 0.08)
    click(S[3] + 1.7, 0.25, 1400)                    # muted-speaker icon pops
    breath(S[4], 0.9, 0.05)                          # breathing stops... silence
    tr.stinger(S[5] + 0.05, 0.5)
    crackle(S[5], S[6] - S[5], 0.15)
    crackle(S[8], S[9] - S[8], 0.15)
    tr.knock(S[8] + 1.05, 0.35); tr.knock(S[8] + 1.25, 0.3)    # the chain rattles
    jingle(S[9] + 0.5, 0.1); jingle(S[9] + 0.8, 0.08)
    tr.stinger(STOP, 0.55)
    tr.heartbeat(STOP, S[12] - STOP, bpm=92, gain=0.5)
    tr.stinger(S[11] + 0.3, 0.4)
    breath(S[12], DURS[12], 0.06)
    crackle(S[13], S[14] - S[13], 0.25)
    tr.stinger(S[13] + 0.05, 0.8)
    tr.heartbeat(S[14], END - S[14], bpm=104, gain=0.55)
    tr.stinger(S[14] + 1.4, 0.7)
    tr.stinger(END, 0.9)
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
        voice = __import__('cine').voice_track(EP, HERE / 'vo', RADIO_LINES)
        mix_audio(voice, build_sfx(), OUT / 'mix.wav')
        mux(OUT / 'video_silent.mp4', OUT / 'mix.wav', OUT / 'final.mp4')
        print('final ->', OUT / 'final.mp4', round(EP.dur, 2), 's')
