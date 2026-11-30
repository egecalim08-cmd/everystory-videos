"""Lockdown — Part 6 (cinematic 2.5D).

Usage (from the repo root, after tools/setup.sh):
  python3 episodes/lockdown_06/episode.py stills      # QA frames -> out/stills
  python3 episodes/lockdown_06/episode.py video       # full render + audio mix -> out/final.mp4

Lines 11-12 are VP Hart (or something using Hart's voice) on the library desk phone's speaker.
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
from cine import SR as CSR
from sfx import Track, SR

OUT = HERE / 'out'
DURS = json.load(open(HERE / 'vo' / 'durs.json'))
TEXT = ["The school speaker just called your teacher by name.",
        "And the little red light on it... is still on.",
        "Mr. Reyes grabs a marker and writes on the board.",
        "Speakers work both ways.",
        "The main office can listen to any room in the school.",
        "That's how it knew his name. It's been listening all day.",
        "Reyes climbs onto the desk and rips the speaker off the wall.",
        "The red light dies.",
        "Then the desk phone lights up. Main office. Extension one hundred.",
        "It rings. And rings. Nobody touches it.",
        "Then it picks up by itself. Speakerphone.",
        '"Reyes, it\'s Hart. I\'m hiding under the front desk."',
        '"Dawson\'s at the microphone. He hasn\'t moved in an hour."',
        "Hart is the one who warned you about Dawson this morning.",
        "So is that really Hart... or something that's been listening?"]
RADIO_LINES = (11, 12)        # the desk phone's speaker
EP = Episode(TEXT, DURS, gaps={0: 0.15, 1: 0.3, 2: 0.2, 3: 1.0, 4: 0.3, 5: 0.3, 6: 0.3, 7: 0.6, 8: 0.5, 9: 0.4,
                               10: 0.5, 11: 0.35, 12: 0.5, 13: 0.9})
S, DURS, END, DUR = EP.S, EP.durs, EP.end, EP.dur
cine = Cine()
BOARD_TXT = 'SPEAKERS WORK\nBOTH WAYS.'
WRITE0 = S[2] + 1.6           # marker touches the board
WRITE1 = S[3] + DURS[3] + 0.3 # last letter
RIP = S[6] + 2.7              # speaker torn off
LIGHT = S[8] + 0.6            # desk phone lights up
PICK = S[10] + 1.3            # auto-answer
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

def written_at(t):
    return prog(t, WRITE0, WRITE1)

def phone_lines(t):
    if t < LIGHT:
        return ('', '')
    if t < PICK:
        return ('MAIN OFFICE', 'Ext 100  INTERCOM')
    secs = int(t - PICK)
    return ('MAIN OFFICE', f'CONNECTED 00:{secs:02d}')

def sparks(ctx, t, x, y, t0, n=14):
    dt = t - t0
    if dt < 0 or dt > 0.9:
        return
    import random as _r
    rng = _r.Random(7)
    for _ in range(n):
        a = rng.uniform(0, 2 * math.pi); v = rng.uniform(300, 900)
        px = x + math.cos(a) * v * dt; py = y + math.sin(a) * v * dt + 900 * dt * dt
        setc(ctx, '#FFE7A0', max(0, 1 - dt / 0.9)); circle(ctx, px, py, 5); ctx.fill()
        glow(ctx, px, py, 26, '#FFB347', 0.5 * max(0, 1 - dt / 0.9))

# ---------------------------------------------------------------- scenes
def sc_hook(ctx, t):
    """the library PA speaker, red light on, the stitched voice still ringing"""
    lt = t - S[0]
    ctx.save(); camera(ctx, 2.0 + 0.35 * ease(prog(lt, 0, DURS[0] + 0.2)), W / 2, 420)
    library_desk(ctx, t, led=1.0, red=0.5, talk=max(0.0, 1 - lt / 1.2))
    ctx.restore()
    vignette_dark(ctx, 0.7)
    glitch(ctx, t, max(0.25, 1 - lt / 0.8))

def sc_led(ctx, t):
    lt = t - S[1]
    ctx.save(); camera(ctx, 3.2 + 1.2 * ease(prog(lt, 0, DURS[1] + 0.3)), 640, 470)
    library_desk(ctx, t, led=1.0, listen=ease(prog(lt, 1.6, 2.4)))
    ctx.restore()
    vignette_dark(ctx, 0.75)

def sc_marker(ctx, t):
    lt = t - S[2]
    w = written_at(t)
    def bg(b, t):
        camera(b, 1.0 + 0.04 * ease(prog(lt, 0, 3.5)), W / 2, 960)
        library_board(b, t, BOARD_TXT, w)
    def fg(c, t):
        camera(c, 1.0, W / 2, 960)
        reach = ease(prog(lt, 0.4, 1.5))
        p = default_pose(); p.update(arm_f=lerp(0.1, 2.05, reach), elbow_f=lerp(0.15, 0.35, reach), look=(1, -0.3 * reach), brow=0.9,
                                     blink=blink_at(t, 6))
        draw_character(c, 760, 1960, 1.55, 'reyes', p, facing=-1)
        for (x, look, seed) in ((140, 'maya', 2), (330, 'you', 1)):
            q = default_pose(); q.update(look=(1, -0.2), brow=0.7, blink=blink_at(t, seed))
            draw_character(c, x, 1980, 1.05, look, q, facing=1)
        dim(c, 0.3)
    cine.frame(ctx, t, bg, fg, blur=2, rim=('#BFD6FF', 0.3, -4, -4), dust=0.3, vig=0.6)

def sc_board(ctx, t):
    lt = t - S[3]
    ctx.save(); camera(ctx, 1.3 + 0.08 * ease(prog(lt, 0, 3.0)), 540, 840)
    last = library_board(ctx, t, BOARD_TXT, written_at(t), underline=prog(t, WRITE1 + 0.1, WRITE1 + 0.5))
    if last and t < WRITE1 + 0.6:
        wob = 6 * math.sin(t * 40)
        marker_hand(ctx, last[0] + 4, last[1] - 30 + wob, 1.2)
    ctx.restore()
    vignette_dark(ctx, 0.6)

def sc_console(ctx, t):
    lt = t - S[4]
    ctx.save(); camera(ctx, 1.05 + 0.25 * ease(prog(lt, 0, DURS[4] + 0.3)), 560, 1250)
    pa_console(ctx, t, lit=('LIBRARY',), listen=1.0, hand=ease(prog(lt, 1.6, 2.6)))
    ctx.restore()
    vignette_dark(ctx, 0.7)

def sc_listening(ctx, t):
    lt = t - S[5]
    def bg(b, t):
        camera(b, 1.15, W / 2, 700)
        library_desk(b, t, led=1.0, listen=1.0)
    def fg(c, t):
        camera(c, 1.0 + 0.05 * ease(prog(lt, 0, 4.4)), W / 2, 960)
        for (x, look, seed) in ((260, 'maya', 2), (540, 'reyes', 6), (820, 'you', 1)):
            p = default_pose(); p.update(look=(0, -1.0), brow=1.0, blink=blink_at(t, seed), tilt=-0.04)
            draw_character(c, x, 2150, 1.3, look, p, facing=0)
        dim(c, 0.4)
    cine.frame(ctx, t, bg, fg, blur=3, rim=('#FF6B6B', 0.35, 0, -6), dust=0.4, vig=0.7)

def sc_rip(ctx, t):
    lt = t - S[6]
    rip = ease_out(prog(t, RIP, RIP + 0.35))
    sx, sy = shake_offset(t, 14 * math.exp(-max(0, t - RIP) * 6) if t >= RIP else 0)
    def bg(b, t):
        camera(b, 1.0, W / 2, 900, sx, sy)
        library_desk(b, t, led=1.0 if t < RIP else 0.0, ripped=rip)
    def fg(c, t):
        camera(c, 1.0, W / 2, 900, sx, sy)
        climb = ease(prog(lt, 0.2, 1.4))
        reach = ease(prog(lt, 1.4, 2.3))
        y = lerp(1700, 1160, climb)
        p = default_pose()
        p.update(arm_f=lerp(0.2, 2.9, reach) - 0.9 * rip, elbow_f=lerp(0.2, 0.1, reach) + 0.6 * rip,
                 arm_b=lerp(0.1, 2.6, reach) - 0.7 * rip, elbow_b=0.15, look=(0.3, -1.0), brow=1.0, blink=blink_at(t, 6),
                 leg_f=0.25 * math.sin(lt * 6) * (1 - climb) * (climb > 0), lean=-0.05 * rip)
        draw_character(c, 470, y, 1.05, 'reyes', p, facing=1)
        dim(c, 0.25)
    cine.frame(ctx, t, bg, fg, blur=1, rim=('#DDE8F5', 0.35, -3, -4), shade=True, dust=0.5, vig=0.6)
    sparks(ctx, t, 540, 380, RIP)

def sc_dies(ctx, t):
    lt = t - S[7]
    ctx.save(); camera(ctx, 2.2 + 0.2 * ease(prog(lt, 0, 2.4)), 620, 700)
    library_desk(ctx, t, led=1.0 if (lt < 0.5 and (lt * 12) % 1 < 0.5) else 0.0, ripped=1.0)
    ctx.restore()
    sparks(ctx, t, 470, 700, S[7] + 0.1, 8)
    vignette_dark(ctx, 0.8)

def sc_phone_on(ctx, t):
    lt = t - S[8]
    ctx.save(); camera(ctx, 1.1 + 0.15 * ease(prog(lt, 0, DURS[8] + 0.5)), 620, 1000)
    desk_phone(ctx, t, phone_lines(t), ring=1.0 if t >= LIGHT else 0.0)
    ctx.restore()
    vignette_dark(ctx, 0.65)

def sc_ring(ctx, t):
    lt = t - S[9]
    def bg(b, t):
        camera(b, 2.0, 590, 1100)
        library_desk(b, t, ripped=1.0, phone=1.0)
    def fg(c, t):
        camera(c, 1.0 + 0.05 * ease(prog(lt, 0, 4.5)), W / 2, 960)
        for (x, look, seed, f) in ((200, 'maya', 2, 1), (880, 'reyes', 6, -1), (560, 'you', 1, 0)):
            p = default_pose(); p.update(look=(0.3 * f, 0.8), brow=1.0, blink=blink_at(t, seed))
            draw_character(c, x, 2250 if f == 0 else 2120, 1.45 if f == 0 else 1.3, look, p, facing=f)
        dim(c, 0.45)
    cine.frame(ctx, t, bg, fg, blur=4, rim=('#9FD3A8', 0.35, 0, -5), dust=0.3, vig=0.7)
    if (t * 2.5) % 1 < 0.5:
        setc(ctx, '#FF1E1E', 0.05); ctx.rectangle(0, 0, W, H); ctx.fill()

def sc_pickup(ctx, t):
    lt = t - S[10]
    ctx.save(); camera(ctx, 1.2 + 0.2 * ease(prog(lt, 0, DURS[10] + 0.5)), 560, 1250)
    desk_phone(ctx, t, phone_lines(t), ring=1.0 if t < PICK else 0.0, speaker=1.0 if t >= PICK else 0.0)
    ctx.restore()
    if PICK <= t < PICK + 0.15:
        setc(ctx, '#FFFFFF', 0.25); ctx.rectangle(0, 0, W, H); ctx.fill()
    vignette_dark(ctx, 0.65)

def sc_hart(ctx, t):
    lt = t - S[11]
    ctx.save(); camera(ctx, 1.45 + 0.15 * ease(prog(lt, 0, DURS[11] + 0.4)), 660, 1180)
    desk_phone(ctx, t, phone_lines(t), speaker=1.0, talk=1.0 if lt < DURS[11] else 0.2)
    ctx.restore()
    vignette_dark(ctx, 0.7)

def sc_dawson(ctx, t):
    """what Hart describes: Dawson in the dark office, sitting at the PA console, gooseneck mic at his mouth"""
    lt = t - S[12]
    def bg(b, t):
        camera(b, 1.1, W / 2, 900)
        office_dark(b, t)
    def fg(c, t):
        camera(c, 1.05 + 0.12 * ease(prog(lt, 0, 4.8)), W / 2, 1000)
        p = default_pose(); p.update(look=(0, 0.1), tilt=0.04 * math.sin(t * 0.7), arm_f=0.3, elbow_f=0.5, arm_b=0.3, elbow_b=0.5)
        draw_character(c, 540, 1700, 1.7, 'dawson_inf', p, facing=0)
        # console + mic in front of him
        setc(c, '#2A2D33'); poly(c, [(80, 1600), (1000, 1600), (950, 1260), (130, 1260)]); c.fill()
        setc(c, '#C9CCC6'); poly(c, [(110, 1560), (970, 1560), (930, 1290), (150, 1290)]); c.fill()
        for k in range(5):
            on = k == 3
            if on:
                glow(c, 230 + k * 160, 1360, 90, '#FF3B30', 0.5)
            setc(c, '#FF4A3D' if on else '#3A3F46'); rrect(c, 180 + k * 160, 1330, 110, 55, 10); c.fill()
        glow(c, 420, 1480, 110, '#3BFF6B', 0.45)
        setc(c, '#2FD25A'); rrect(c, 340, 1450, 160, 60, 12); c.fill()
        setc(c, '#1A1C20'); c.set_line_width(22)
        c.move_to(860, 1290); c.curve_to(880, 1150, 800, 1110, 720, 1110); c.stroke()
        setc(c, '#2A2D33'); rrect(c, 640, 1080, 100, 60, 26); c.fill()
    cine.frame(ctx, t, bg, fg, blur=5, rim=('#9FD3A8', 0.35, 0, -5), dust=0.3, vig=0.75)

def sc_hart_text(ctx, t):
    phone_chat(ctx, t, 'VP Hart', NOTE_CHAT)
    text_c(ctx, 'Today 8:51 AM', W / 2, 520, 28, '#8E8E93', False)

def sc_final(ctx, t):
    lt = t - S[14]
    ctx.save(); camera(ctx, 1.15 + 0.25 * ease(prog(lt, 0, DURS[14] + 2.0)), 600, 1150)
    desk_phone(ctx, t, phone_lines(t), speaker=1.0, hand=ease(prog(lt, 0.8, 2.6)))
    ctx.restore()
    vignette_dark(ctx, 0.7)
    red_pulse(ctx, t, 0.25, 0.9)

def sc_end(ctx, t):
    end_card(ctx, EP, t, 'PART 7?', 'LOCKDOWN')

TIMELINE = [
    (0, S[1], sc_hook, 1250),
    (S[1], S[2], sc_led, 1440),
    (S[2], S[3], sc_marker, 1500),
    (S[3], S[4], sc_board, 1560),
    (S[4], S[5], sc_console, 1700),
    (S[5], S[6], sc_listening, 1350),
    (S[6], S[7], sc_rip, 1650),
    (S[7], S[8], sc_dies, 1700),
    (S[8], S[9], sc_phone_on, 1720),
    (S[9], S[10], sc_ring, 1300),
    (S[10], S[11], sc_pickup, 1720),
    (S[11], S[12], sc_hart, 1720),
    (S[12], S[13], sc_dawson, 1760),
    (S[13], S[14], sc_hart_text, 1750),
    (S[14], END, sc_final, 1720),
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
    def hum(t0, d, g=0.06):
        t = tr.t(d); env = np.minimum(1, t / 0.05) * np.minimum(1, (d - t) / 0.05 + 1e-3)
        tr.add(t0, (np.sin(2 * np.pi * 60 * t) + 0.5 * np.sin(2 * np.pi * 120 * t)) * np.clip(env, 0, 1), g)
    def squeak(t0, d, g=0.06):
        t = tr.t(d)
        f = 2400 + 500 * np.sin(2 * np.pi * 3.1 * t)
        s = np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 5.5 * t)))
        tr.add(t0, s * np.minimum(1, (d - t) / 0.05 + 1e-3), g)
    def ring(t0, g=0.12):
        """office phone ring: two short bursts of a 480+620 Hz warble"""
        for k in (0.0, 0.5):
            d = 0.4; t = tr.t(d)
            s = (np.sin(2 * np.pi * 480 * t) + np.sin(2 * np.pi * 620 * t)) * np.sign(np.sin(2 * np.pi * 20 * t))
            tr.add(t0 + k, s * 0.5 * np.minimum(1, (d - t) / 0.02 + 1e-3), g)
    # the speaker is still live: crackle + mains hum while the red light is on
    crackle(0.0, 1.4, 0.4)
    hum(0.0, RIP, 0.05)
    tr.stinger(0.15, 0.7)
    tr.heartbeat(S[1], S[6] - S[1], bpm=72, gain=0.45)
    # marker on the board
    for a, b in ((WRITE0, S[3]), (S[3] + 0.05, WRITE1)):
        tm = a
        while tm < b:
            squeak(tm, 0.22, 0.05); tm += 0.32
    squeak(WRITE1 + 0.1, 0.4, 0.06)
    tr.stinger(S[4] + 1.6, 0.45)        # the gray hand on the console
    # climb + rip
    tr.knock(S[6] + 0.5, 0.6); tr.knock(S[6] + 1.2, 0.7)
    tr.knock(RIP, 1.6); tr.knock(RIP + 0.05, 1.0)
    crackle(RIP, 0.6, 0.6)
    t = tr.t(0.3); tr.add(RIP, tr.rng.standard_normal(len(t)) * np.exp(-t * 14), 0.25)
    # silence ... then the phone
    tr.heartbeat(S[8] - 0.3, PICK - S[8], bpm=88, gain=0.5)
    tm = LIGHT
    while tm < PICK - 0.3:
        ring(tm); tm += 2.0
    click(PICK, 0.5, 600)
    crackle(PICK + 0.05, S[11] - PICK, 0.2)
    crackle(S[11], S[13] - S[11], 0.15)
    tr.stinger(S[12] + 0.2, 0.55)
    click(S[13], 0.2, 1200)
    tr.heartbeat(S[13], END - S[13], bpm=96, gain=0.55)
    crackle(S[14], END - S[14], 0.12)
    tr.stinger(S[14] + DURS[14] - 1.0, 0.7)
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
