"""Lockdown — Part 8 (cinematic 2.5D).

Usage (from the repo root, after tools/setup.sh):
  python3 episodes/lockdown_08/episode.py stills      # QA frames -> out/stills
  python3 episodes/lockdown_08/episode.py video       # full render + audio mix -> out/final.mp4

Lines 2 and 6 are "Mom" through the library doors. vo/l02.mp3 is the Callum line pitch-shifted up
(ffmpeg rubberband pitch=1.33, formant shifted); vo/l06.mp3 is a byte-for-byte copy: the thing repeats it.
Both get the door filter (muffled, a little hallway echo) in the mix.
"""
import json, math, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'engine'))
import numpy as np
import cairo
from engine import *
from lock_sets import *
from cine import Episode, Cine, word_captions, grade, end_card, render_stills, render_video, load_audio, mix_audio, mux
from sfx import Track, SR

OUT = HERE / 'out'
DURS = json.load(open(HERE / 'vo' / 'durs.json'))
TEXT = ["Your mom's voice is outside the library door.",
        "Seconds after Reyes ripped the phone out of the wall.",
        '"Sweetie? It\'s Mom. The police let me in. Open the door."',
        "You're halfway to the door before Maya grabs your hood.",
        "Reyes turns your phone on. One second. A text from Mom.",
        "She's still outside, in the car. So who's at the door?",
        '"Sweetie? It\'s Mom. The police let me in. Open the door."',
        "Word for word. Same pause. Same breath.",
        "It's never met your mom. So where did it learn her voice?",
        "This morning, every parent in town called the school's front office.",
        "And Dawson was sitting right next to that phone.",
        "Your phone lights up. Mom is calling.",
        "Behind the door, it goes silent. Waiting to hear her.",
        "So... do you answer?"]
DOOR_LINES = (2, 6)           # Mom's voice through the library doors
EP = Episode(TEXT, DURS, gaps={0: 0.15, 1: 0.2, 2: 0.3, 3: 0.15, 4: 2.2, 5: 0.25, 6: 0.4, 7: 0.15, 8: 0.2,
                               9: 0.2, 10: 0.3, 11: 0.4, 12: 0.7})
S, DURS, END, DUR = EP.S, EP.durs, EP.end, EP.dur
cine = Cine()
NOTES = [(0.0, 'Mom', '10m ago', "I'm outside in the car. Police won't let parents in."),
         (0.0, 'Mom', '10m ago', 'Do NOT open the door for anyone. I love you.')]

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

def flash(ctx, lt, a=0.25, d=0.12):
    if lt < d:
        setc(ctx, '#FFFFFF', a * (1 - lt / d)); ctx.rectangle(0, 0, W, H); ctx.fill()

# ---------------------------------------------------------------- scenes
def sc_hook(ctx, t):
    """the library doors; a woman's shape in the window, feet in the light under the door"""
    lt = t - S[0]
    ctx.save(); camera(ctx, 1.35 + 0.25 * ease(prog(lt, 0, DURS[0] + 0.2)), 470, 1000)
    library_doors(ctx, t, silhouette=1.0, talk=0.0, feet=1.0)
    ctx.restore()
    vignette_dark(ctx, 0.7)
    flash(ctx, lt, 0.35, 0.2)

def sc_ripped(ctx, t):
    """by the desk: the cord dangling where the phone was, all three staring toward the doors"""
    lt = t - S[1]
    def bg(b, t):
        camera(b, 1.6, 590, 1000)
        library_desk(b, t, ripped=1.0, phone=0.0)
    def fg(c, t):
        camera(c, 1.0 + 0.05 * ease(prog(lt, 0, 3.6)), W / 2, 960)
        turn = ease(prog(lt, 0.9, 1.3))
        for (x, look, seed, sc_, fy) in ((200, 'maya', 2, 1.3, 2120), (880, 'reyes', 6, 1.3, 2120), (560, 'you', 1, 1.45, 2250)):
            p = default_pose(); p.update(look=(lerp(0.0, 1.0, turn), 0.3), brow=1.0, blink=blink_at(t, seed))
            draw_character(c, x, fy, sc_, look, p, facing=1 if turn > 0.5 else (1 if x < 540 else -1 if x > 600 else 0))
        dim(c, 0.4)
    cine.frame(ctx, t, bg, fg, blur=4, rim=('#CFE6F0', 0.35, 5, -5), dust=0.3, vig=0.7)

def sc_mom(ctx, t):
    """low and close on the gap under the doors: the voice comes through it"""
    lt = t - S[2]
    ctx.save(); camera(ctx, 1.9 + 0.25 * ease(prog(lt, 0, DURS[2] + 0.3)), 400, 1320)
    library_doors(ctx, t, silhouette=1.0, talk=1.0 if lt < DURS[2] else 0.0, feet=1.0)
    ctx.restore()
    vignette_dark(ctx, 0.72)

def sc_grab(ctx, t):
    """you walk toward the door without thinking; Maya lunges and grabs your hood"""
    lt = t - S[3]
    grab = ease(prog(lt, 1.6, 1.95))
    def bg(b, t):
        camera(b, 1.15, 540, 900)
        library_dark(b, t, beam=0.5)
    def fg(c, t):
        camera(c, 1.0 + 0.05 * ease(prog(lt, 0, 3.6)), W / 2, 1000)
        walk = 1 - grab
        p = walk_pose(t * 5.5) if walk > 0.5 else default_pose()
        p.update(look=(1, 0.1), brow=0.3 + 0.7 * grab, blink=0.0 if grab else blink_at(t, 1), lean=-0.08 * grab)
        yx = 560 + 140 * ease(prog(lt, 0, 1.7)) - 25 * grab
        draw_character(c, yx, 2160, 1.5, 'you', p, facing=1)
        q = default_pose(); q.update(look=(1, 0.0), brow=1.0, blink=0.0, lean=0.12 * grab,
                                     arm_f=lerp(0.1, 1.95, grab), elbow_f=lerp(0.15, 0.2, grab))
        mx = lerp(180, 330, ease(prog(lt, 0.9, 1.9)))
        draw_character(c, mx, 2160, 1.45, 'maya', q, facing=1)
        dim(c, 0.3)
    cine.frame(ctx, t, bg, fg, blur=6, rim=('#DDE8F5', 0.4, 5, -5), dust=0.35, vig=0.65)
    if 1.6 < lt < 1.75:
        setc(ctx, '#FFFFFF', 0.12); ctx.rectangle(0, 0, W, H); ctx.fill()

def sc_phone(ctx, t):
    """your phone wakes up: two banners from Mom"""
    lt = t - S[4]
    notes = [(S[4] + 3.0, *NOTES[0][1:]), (S[4] + 3.5, *NOTES[1][1:])]
    phone_lock(ctx, t, '10:33', 'Monday, November 30', notes, wake=ease(prog(lt, 0.3, 1.2)))

def sc_street(ctx, t):
    """what the text means: she's outside, behind the police line"""
    lt = t - S[5]
    ctx.save(); camera(ctx, 1.1 + 0.1 * ease(prog(lt, 0, DURS[5])), 540, 1060)
    school_street(ctx, t)
    ctx.restore()
    vignette_dark(ctx, 0.55)
    if lt > 2.4:                                    # "...so who's at the door?" -> hard cut back inside
        ctx.save(); camera(ctx, 1.5, 350, 820)
        library_doors(ctx, t, silhouette=1.0, twitch=1.0, feet=1.0)
        ctx.restore()
        vignette_dark(ctx, 0.75)
        flash(ctx, lt - 2.4, 0.3)

def sc_repeat(ctx, t):
    lt = t - S[6]
    ctx.save(); camera(ctx, 1.15 + 0.3 * ease(prog(lt, 0, DURS[6] + 0.4)), 470, 1050)
    library_doors(ctx, t, silhouette=1.0, talk=1.0 if lt < DURS[6] else 0.0, feet=1.0, twitch=0.4)
    ctx.restore()
    vignette_dark(ctx, 0.72)
    red_pulse(ctx, t, 0.12, 0.8)

def sc_face(ctx, t):
    """you, frozen: word for word"""
    lt = t - S[7]
    def bg(b, t):
        camera(b, 1.2, 540, 900)
        library_dark(b, t, beam=0.4)
    def fg(c, t):
        sx, sy = shake_offset(t, 4)
        camera(c, 1.0 + 0.08 * ease(prog(lt, 0, 4.0)), W / 2, 980, sx, sy)
        q = default_pose(); q.update(look=(0.8, 0.0), brow=1.0, blink=blink_at(t, 2))
        draw_character(c, 220, 2350, 1.6, 'maya', q, facing=1)
        p = default_pose(); p.update(look=(1, 0.05), brow=1.0, blink=0.0, mouth=0.15)
        draw_character(c, 600, 2420, 2.5, 'you', p, facing=1)
        dim(c, 0.28)
    cine.frame(ctx, t, bg, fg, blur=6, rim=('#CFE6F0', 0.45, 6, -5), dust=0.35, vig=0.7)

def sc_window(ctx, t):
    """close on the window: it presses closer, white eyes, head jerking"""
    lt = t - S[8]
    ctx.save(); camera(ctx, 2.4 + 0.3 * ease(prog(lt, 0, DURS[8])), 350, 800)
    library_doors(ctx, t, silhouette=1.0, lean=ease(prog(lt, 0, 2.0)) * 0.6, twitch=1.0, eyes=ease(prog(lt, 0.6, 1.2)))
    ctx.restore()
    vignette_dark(ctx, 0.75)
    red_pulse(ctx, t, 0.18, 1.0)

def sc_calls(ctx, t):
    """flashback: the front-office phone this morning, every line ringing"""
    lt = t - S[9]
    n = 3 + int(lt * 1.2)
    ctx.save(); camera(ctx, 1.0 + 0.3 * ease(prog(lt, 0, DURS[9])), 620, 860)
    desk_phone(ctx, t, ('INCOMING CALL', f'{n} CALLS WAITING'), ring=1.0)
    ctx.restore()
    vignette_dark(ctx, 0.6)
    flashback(ctx, t, 1.0, 'THIS MORNING  9:05 AM')

def sc_dawson(ctx, t):
    """flashback: in the dark office, Dawson stands over the ringing phone, head tilted, listening"""
    lt = t - S[10]
    def bg(b, t):
        camera(b, 1.1, 540, 960)
        office_dark(b, t)
    def fg(c, t):
        camera(c, 1.0 + 0.06 * ease(prog(lt, 0, 3.4)), W / 2, 1150)
        p = default_pose(); p.update(tilt=-0.28 + 0.04 * math.sin(t * 7), look=(-1, 0.4), lean=0.1, arm_f=0.35, elbow_f=0.4)
        draw_character(c, 660, 2350, 2.1, 'dawson_inf', p, facing=-1)
        # the front counter + its phone, ringing
        c.save(); c.translate(0, 260)
        setc(c, '#2E2620'); c.rectangle(0, 1560, W, 120); c.fill()
        vgrad(c, 0, 1680, W, 400, '#241D18', '#120E0B'); c.rectangle(0, 1680, W, 400); c.fill()
        setc(c, '#15181E'); poly(c, [(240, 1560), (470, 1560), (450, 1480), (260, 1480)]); c.fill()
        setc(c, '#0F1115'); rrect(c, 235, 1450, 110, 44, 16); c.fill()
        setc(c, '#9FD3A8'); c.rectangle(370, 1500, 70, 30); c.fill()
        on = (t * 2.5) % 1 < 0.5
        glow(c, 455, 1478, 120, '#FF3B30', 0.8 if on else 0.0)
        setc(c, '#FF3B30' if on else '#3A0E0C'); circle(c, 455, 1478, 9); c.fill()
        for r in range(3):
            ph = (t * 1.6 + r / 3) % 1
            c.set_line_width(6 * (1 - ph)); setc(c, '#FFD9D4', 0.5 * (1 - ph))
            c.arc(350, 1500, 90 + ph * 200, math.pi * 1.1, math.pi * 1.9); c.stroke(); c.new_path()
        c.restore()
        dim(c, 0.2)
    cine.frame(ctx, t, bg, fg, blur=4, rim=('#9FB8D8', 0.35, -5, -5), dust=0.3, vig=0.65)
    flashback(ctx, t, 1.0, 'THIS MORNING  9:05 AM')

def sc_call(ctx, t):
    lt = t - S[11]
    phone_incoming(ctx, t, 'Mom', 'mobile', thumb=0.0, shake=0.15 if lt < 0.4 else 0.0)
    flash(ctx, lt, 0.2)

def sc_silent(ctx, t):
    """behind the door: it stops, comes right up to the glass, and waits"""
    lt = t - S[12]
    ctx.save(); camera(ctx, 1.4 + 0.5 * ease(prog(lt, 0, DURS[12] + 0.7)), 350, 860)
    library_doors(ctx, t, silhouette=1.0, lean=ease(prog(lt, 0.3, 2.2)), twitch=0.0, eyes=1.0, feet=1.0)
    ctx.restore()
    vignette_dark(ctx, 0.78)
    red_pulse(ctx, t, 0.15, 0.7)

def sc_answer(ctx, t):
    lt = t - S[13]
    ctx.save(); camera(ctx, 1.0 + 0.06 * ease(prog(lt, 0, DURS[13] + 0.5)), W / 2, H / 2)
    phone_incoming(ctx, t, 'Mom', 'mobile', thumb=ease(prog(lt, 0.0, 1.0)))
    ctx.restore()
    vignette_dark(ctx, 0.6)
    red_pulse(ctx, t, 0.22, 1.5)

def sc_end(ctx, t):
    end_card(ctx, EP, t, 'PART 9?', 'LOCKDOWN')

TIMELINE = [
    (0, S[1], sc_hook, 1700),
    (S[1], S[2], sc_ripped, 1300),
    (S[2], S[3], sc_mom, 1000),
    (S[3], S[4], sc_grab, 1300),
    (S[4], S[5], sc_phone, 1780),
    (S[5], S[6], sc_street, 600),
    (S[6], S[7], sc_repeat, 1740),
    (S[7], S[8], sc_face, 1350),
    (S[8], S[9], sc_window, 1700),
    (S[9], S[10], sc_calls, 1700),
    (S[10], S[11], sc_dawson, 560),
    (S[11], S[12], sc_call, 1200),
    (S[12], S[13], sc_silent, 1700),
    (S[13], END, sc_answer, 1180),
    (END, DUR + 1, sc_end, None),
]

# ---------------------------------------------------------------- audio
def door_filter(x):
    """a voice heard through a closed wooden door: muffled, a bit of hallway echo."""
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / (1 + (f / 1400.0) ** 4)
    X[f < 120] *= 0.3
    y = np.fft.irfft(X, len(x))
    out = y.copy()
    for d, g in ((0.06, 0.35), (0.13, 0.2), (0.21, 0.1)):
        k = int(d * SR); out[k:] += y[:-k] * g
    return out * 1.5

def voice_track():
    voice = np.zeros(int(DUR * SR) + SR)
    for i in range(len(DURS)):
        x = load_audio(HERE / 'vo' / f'l{i:02d}.mp3')
        if i in DOOR_LINES:
            x = door_filter(x)
        j = int(S[i] * SR); voice[j:j + len(x)] += x[:len(voice) - j]
    return voice

def build_sfx():
    tr = Track(DUR)
    tr.drone(0, END, 0.08)
    def buzz(t0, d=0.9, g=0.12):
        """phone vibrating against a hand: low pulsed hum"""
        t = tr.t(d); env = (np.sin(2 * np.pi * 12 * t) > 0).astype(float)
        tr.add(t0, np.sin(2 * np.pi * 150 * t) * env, g)
    def ring(t0, d, g=0.05):
        """an office phone trilling (flashback)"""
        t = tr.t(d); gate = ((t % 2.0) < 1.0) * (np.sin(2 * np.pi * 20 * t) > 0)
        tr.add(t0, (np.sin(2 * np.pi * 440 * t) + np.sin(2 * np.pi * 480 * t)) * gate * 0.5, g)
    tr.stinger(0.15, 0.7)
    tr.heartbeat(0.2, S[4] - 0.2, bpm=96, gain=0.5)
    tr.stinger(S[2] + 0.05, 0.4)
    tr.knock(S[3] + 0.4, 0.15); tr.knock(S[3] + 0.8, 0.15); tr.knock(S[3] + 1.2, 0.15)    # your footsteps
    tr.stinger(S[3] + 1.62, 0.55)                                                     # the grab
    buzz(S[4] + 3.0, 0.25, 0.1); buzz(S[4] + 3.5, 0.25, 0.1)
    tr.stinger(S[5] + 2.4, 0.6)
    tr.heartbeat(S[6], S[9] - S[6], bpm=108, gain=0.5)
    tr.stinger(S[8] + 0.6, 0.6)
    ring(S[9], S[11] - S[9], 0.05)
    buzz(S[11] + 0.05, 1.0, 0.14); buzz(S[11] + 1.6, 1.0, 0.14); buzz(S[12] + 0.6, 1.0, 0.1)
    buzz(S[12] + 2.2, 1.0, 0.1); buzz(S[13] + 0.3, 1.0, 0.12)
    tr.heartbeat(S[12], END - S[12], bpm=120, gain=0.55)
    tr.stinger(S[12] + 0.1, 0.5)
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
        mix_audio(voice_track(), build_sfx(), OUT / 'mix.wav')
        mux(OUT / 'video_silent.mp4', OUT / 'mix.wav', OUT / 'final.mp4')
        print('final ->', OUT / 'final.mp4', round(EP.dur, 2), 's')
