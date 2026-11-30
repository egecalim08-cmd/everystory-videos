"""Lockdown — Part 9 (cinematic 2.5D).

Usage (from the repo root, after tools/setup.sh):
  python3 episodes/lockdown_09/episode.py stills      # QA frames -> out/stills
  python3 episodes/lockdown_09/episode.py video       # full render + audio mix -> out/final.mp4

All lines are the narrator (Callum). Mom's reply is shown as a text and read by the narrator.
The ending ringtone is an original synthesized marimba arpeggio, put through the door filter (muffled, behind the
library doors). Line 11 gets a US ringback tone (440+480 Hz) from your phone's earpiece.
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
TEXT = ["Mom is calling. And the thing outside the door wants you to pick up.",
        "It went silent the second your phone lit up. It's listening.",
        "Pick up, and it hears every word you say.",
        "Reyes hits decline. Maya takes your phone and types.",
        "Don't call. It copies voices. Text only.",
        "Delivered. Read. Then three dots.",
        "Mom texts back. Do NOT open the door for anyone. I love you.",
        "You almost cry. Then Maya scrolls up.",
        "Same words. Same capitals. Sent ten minutes ago.",
        "It's not answering you. It's repeating her.",
        "Someone else is holding Mom's phone.",
        "So you call her. You need to hear she's okay.",
        "And on the other side of the library door...",
        "a phone starts ringing. Her ringtone."]
EP = Episode(TEXT, DURS, gaps={0: 0.15, 1: 0.15, 2: 0.15, 3: 0.1, 4: 1.4, 5: 0.1, 6: 1.0, 7: 0.15, 8: 1.0,
                               9: 0.15, 10: 0.2, 11: 0.35, 12: 0.25})
EP.end += 1.3; EP.dur += 1.3          # let the ringtone play behind the door before the end card
S, DURS, END, DUR = EP.S, EP.durs, EP.end, EP.dur
cine = Cine()

# ---------------------------------------------------------------- the text thread
TYPED_TEXT = 'mom dont call. it copies voices. text only'
TYPE0, TYPE1 = S[3] + 1.9, S[4] + 2.2     # Maya typing
SENT = S[4] + 2.45
DELIVERED, READ = S[5] + 0.25, S[5] + 1.1
REPLY = S[6] + 0.35                      # typing dots for 1.4 s before it
OLD_TOP = -548                           # thread scrolled to the bottom: the 10:23 messages hidden under the header
SCROLL0, SCROLL1 = S[7] + 2.4, S[8] + 0.8
MOM_OLD = ("I'm outside in the car. Police won't let parents in.", 'Do NOT open the door for anyone. I love you.')

def thread_items(t):
    items = [('stamp', 'Today 10:23 AM'),
             ('msg', MOM_OLD[0], False, -1),
             ('msg', MOM_OLD[1], False, -1),
             ('stamp', 'Today 10:34 AM'),
             ('msg', TYPED_TEXT, True, SENT),
             ('receipt', 'Read 10:34 AM' if t >= READ else 'Delivered', DELIVERED),
             ('msg', MOM_OLD[1], False, REPLY, True)]
    return items

def thread(ctx, t, scroll=OLD_TOP, highlight=(), shake=0.0):
    typing = TYPED_TEXT if TYPE0 - 0.4 <= t < SENT else ''
    kb = ease(prog(t, TYPE0 - 0.6, TYPE0 - 0.3)) * (1 - ease(prog(t, S[8], S[8] + 0.35)))
    phone_thread(ctx, t, 'Mom', thread_items(t), typing_text=typing, typed=prog(t, TYPE0, TYPE1),
                 scroll=scroll, highlight=highlight, shake=shake, keyboard=kb)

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

HOOK_CUT = S[0] + 1.7                   # "Mom is calling." -> the doors

# ---------------------------------------------------------------- scenes
def sc_hook(ctx, t):
    """first: your phone ringing, 'Mom'. Then the doors: her shape in the window, perfectly still"""
    lt = t - S[0]
    if t < HOOK_CUT:
        ctx.save(); camera(ctx, 1.12 - 0.08 * ease(prog(lt, 0, 1.7)), W / 2, 900)
        phone_incoming(ctx, t, 'Mom', 'mobile', shake=0.35 if lt < 0.5 else 0.06)
        ctx.restore()
        vignette_dark(ctx, 0.5)
        flash(ctx, lt, 0.4, 0.2)
        return
    lc = t - HOOK_CUT
    ctx.save(); camera(ctx, 1.3 + 0.3 * ease(prog(lc, 0, 2.5)), 400, 960)
    library_doors(ctx, t, silhouette=1.0, feet=1.0, eyes=ease(prog(lc, 1.2, 1.8)))
    ctx.restore()
    vignette_dark(ctx, 0.72)
    red_pulse(ctx, t, 0.1, 0.9)
    flash(ctx, lc, 0.3)

def sc_listen(ctx, t):
    """close on the window: the shape tilts its head toward the door. Listening."""
    lt = t - S[1]
    ctx.save(); camera(ctx, 2.0 + 0.4 * ease(prog(lt, 0, DURS[1] + 0.2)), 350, 900)
    library_doors(ctx, t, silhouette=1.0, lean=0.35 * ease(prog(lt, 0.5, 3.0)), eyes=1.0, feet=1.0,
                  twitch=0.25 if lt > 2.6 else 0.0)
    ctx.restore()
    vignette_dark(ctx, 0.78)
    red_pulse(ctx, t, 0.15, 0.8)

def trio_scene(ctx, t, lt, you_phone=True, reach=0.0, zoom=1.0):
    def bg(b, t):
        camera(b, 1.2, 540, 900)
        library_dark(b, t, beam=0.45)
    def fg(c, t):
        camera(c, zoom + 0.05 * ease(prog(lt, 0, 4.0)), W / 2, 1000 + 400 * (zoom - 1))
        q = default_pose(); q.update(look=(0.6, 0.55), brow=1.0, blink=blink_at(t, 2), lean=0.06 + 0.1 * reach,
                                     arm_f=lerp(0.1, 1.25, ease(reach)), elbow_f=lerp(0.15, 0.6, ease(reach)))
        draw_character(c, 270, 2180, 1.42, 'maya', q, facing=1)
        r = default_pose(); r.update(look=(-0.6, 0.55), brow=1.0, blink=blink_at(t, 6))
        draw_character(c, 860, 2160, 1.42, 'reyes', r, facing=-1)
        p = default_pose(); p.update(look=(0.3, 0.75), brow=1.0, blink=blink_at(t, 1))
        if you_phone:
            p.update(arm_f=1.05, elbow_f=0.95, hold='phone')
        draw_character(c, 560, 2300, 1.6, 'you', p, facing=1)
        dim(c, 0.3)
    cine.frame(ctx, t, bg, fg, blur=6, rim=('#CFE6F0', 0.4, 5, -5), dust=0.35, vig=0.7)

def sc_huddle(ctx, t):
    """the three of you around your glowing phone, nobody breathing"""
    lt = t - S[2]
    trio_scene(ctx, t, lt, zoom=1.3)
    if (t * 1.1) % 1 < 0.5:                       # the phone still buzzing in your hand
        glow(ctx, 680, 1500, 260, '#8DB8FF', 0.18)

def sc_decline(ctx, t):
    """thumb onto Decline; then the thread with Mom, Maya starts typing"""
    lt = t - S[3]
    if lt < 1.45:
        phone_incoming(ctx, t, 'Mom', 'mobile', thumb=prog(lt, 0.05, 0.75), side='decline',
                       press=ease(prog(lt, 0.85, 1.05)), ring=0.0 if lt > 1.05 else 1.0)
        if 1.05 < lt < 1.2:
            setc(ctx, '#000000', 0.35); ctx.rectangle(0, 0, W, H); ctx.fill()
        return
    thread(ctx, t)

def sc_type(ctx, t):
    thread(ctx, t)

def sc_read(ctx, t):
    """Delivered. Read. Three dots."""
    lt = t - S[5]
    ctx.save(); camera(ctx, 1.0 + 0.06 * ease(prog(lt, 0, DURS[5] + 0.1)), W / 2, 1100)
    thread(ctx, t)
    ctx.restore()

def sc_reply(ctx, t):
    lt = t - S[6]
    ctx.save(); camera(ctx, 1.06 - 0.06 * ease(prog(lt, 0, 1.0)), W / 2, 1100)
    thread(ctx, t)
    ctx.restore()
    vignette_dark(ctx, 0.35)

def sc_relief(ctx, t):
    """your face, eyes wet; then Maya reaches over and takes the phone"""
    lt = t - S[7]
    def bg(b, t):
        camera(b, 1.2, 540, 900)
        library_dark(b, t, beam=0.4)
    def fg(c, t):
        camera(c, 1.0 + 0.06 * ease(prog(lt, 0, 4.0)), W / 2, 980)
        reach = ease(prog(lt, 1.6, 2.4))
        q = default_pose(); q.update(look=(0.5, 0.6), brow=1.0, blink=blink_at(t, 2), lean=0.12 * reach,
                                     arm_f=lerp(0.1, 1.3, reach), elbow_f=lerp(0.15, 0.5, reach))
        draw_character(c, lerp(190, 240, reach), 2180, 1.6, 'maya', q, facing=1)
        p = default_pose(); p.update(look=(0.2, 0.8), brow=lerp(0.2, 1.0, reach), blink=0.0 if lt > 1.6 else 0.25,
                                     arm_f=1.05, elbow_f=0.95, hold='phone', mouth=0.08)
        pts = draw_character(c, 690, 2420, 2.4, 'you', p, facing=-1)
        hx, hy = pts['head']
        if lt < 2.2:                                              # a tear catching the phone light
            setc(c, '#CFE6FF', 0.8 * (1 - prog(lt, 1.8, 2.2)))
            ellipse(c, hx - 46, hy + 30 + 60 * ease(prog(lt, 0.4, 1.8)), 6, 10); c.fill()
        dim(c, 0.25)
    cine.frame(ctx, t, bg, fg, blur=6, rim=('#CFE6F0', 0.45, 6, -5), dust=0.3, vig=0.68)

def sc_scroll(ctx, t):
    """the thread pulls down: the old 10:23 text, word for word the same as the new one"""
    lt = t - S[8]
    sc = lerp(OLD_TOP, -60, ease(prog(t, S[8] - 0.1, SCROLL1)))
    hl = (2, 6) if t > SCROLL1 + 0.3 else ()
    ctx.save(); camera(ctx, 1.0 + 0.05 * ease(prog(lt, 1.0, DURS[8] + 1.0)), W / 2, 1000)
    thread(ctx, t, scroll=sc, highlight=hl)
    ctx.restore()

def sc_window(ctx, t):
    """the shape in the window jerks its head; white eyes"""
    lt = t - S[9]
    ctx.save(); camera(ctx, 2.3 + 0.3 * ease(prog(lt, 0, DURS[9])), 350, 820)
    library_doors(ctx, t, silhouette=1.0, lean=0.5, twitch=1.0, eyes=1.0)
    ctx.restore()
    vignette_dark(ctx, 0.78)
    red_pulse(ctx, t, 0.2, 1.1)
    flash(ctx, lt, 0.25)

def sc_faces(ctx, t):
    """you and Maya, frozen, staring at the doors"""
    lt = t - S[10]
    def bg(b, t):
        camera(b, 1.2, 540, 900)
        library_dark(b, t, beam=0.35)
    def fg(c, t):
        sx, sy = shake_offset(t, 4)
        camera(c, 1.0 + 0.08 * ease(prog(lt, 0, 3.0)), W / 2, 980, sx, sy)
        q = default_pose(); q.update(look=(1, 0.0), brow=1.0, blink=0.0)
        draw_character(c, 230, 2350, 1.6, 'maya', q, facing=1)
        p = default_pose(); p.update(look=(1, 0.05), brow=1.0, blink=0.0, mouth=0.15, arm_f=0.7, elbow_f=0.9, hold='phone')
        draw_character(c, 610, 2420, 2.5, 'you', p, facing=1)
        dim(c, 0.3)
    cine.frame(ctx, t, bg, fg, blur=6, rim=('#CFE6F0', 0.45, 6, -5), dust=0.35, vig=0.72)

def sc_calling(ctx, t):
    lt = t - S[11]
    ctx.save(); camera(ctx, 1.0 + 0.05 * ease(prog(lt, 0, DURS[11])), W / 2, 900)
    phone_outgoing(ctx, t, 'Mom', 'calling...')
    ctx.restore()
    vignette_dark(ctx, 0.45)

def sc_doors(ctx, t):
    """wide on the doors, dead quiet. Waiting."""
    lt = t - S[12]
    ctx.save(); camera(ctx, 1.0 + 0.2 * ease(prog(lt, 0, DURS[12] + 0.25)), 540, 960)
    library_doors(ctx, t, silhouette=1.0, eyes=1.0, feet=1.0)
    ctx.restore()
    vignette_dark(ctx, 0.8)

def sc_ring(ctx, t):
    """a phone lights up in its hand, ringing. Push in on the glass."""
    lt = t - S[13]
    on = ease(prog(lt, 0.0, 0.3))
    ctx.save(); camera(ctx, 1.25 + 1.0 * ease(prog(lt, 0, END - S[13])), 380, 930)
    library_doors(ctx, t, silhouette=1.0, eyes=1.0, feet=1.0, phone=on)
    ctx.restore()
    vignette_dark(ctx, 0.75)
    red_pulse(ctx, t, 0.18, 1.0)
    flash(ctx, lt, 0.35, 0.15)

def sc_end(ctx, t):
    end_card(ctx, EP, t, 'PART 10?', 'LOCKDOWN')

TIMELINE = [
    (0, S[1], sc_hook, 1250),
    (S[1], S[2], sc_listen, 1700),
    (S[2], S[3], sc_huddle, 1350),
    (S[3], S[3] + 1.45, sc_decline, 1220),
    (S[3] + 1.45, S[4], sc_type, 1820),
    (S[4], S[5], sc_type, 1820),
    (S[5], S[6], sc_read, 1820),
    (S[6], S[7], sc_reply, 1820),
    (S[7], S[8], sc_relief, 1760),
    (S[8], S[9], sc_scroll, 1820),
    (S[9], S[10], sc_window, 1700),
    (S[10], S[11], sc_faces, 1760),
    (S[11], S[12], sc_calling, 1200),
    (S[12], S[13], sc_doors, 1700),
    (S[13], END, sc_ring, 1700),
    (END, DUR + 1, sc_end, None),
]

# ---------------------------------------------------------------- audio
def door_filter(x):
    """a sound heard through a closed wooden door: muffled, a bit of hallway echo."""
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / (1 + (f / 1400.0) ** 4)
    X[f < 120] *= 0.3
    y = np.fft.irfft(X, len(x))
    out = y.copy()
    for d, g in ((0.06, 0.35), (0.13, 0.2), (0.21, 0.1)):
        k = int(d * SR); out[k:] += y[:-k] * g
    return out * 1.5

def ringtone(d):
    """an original marimba-like arpeggio, repeating (not any phone maker's tone)."""
    notes = [76, 83, 79, 88, 86, 79, 83, 76]                 # MIDI
    step = 0.16
    n = int(d * SR); out = np.zeros(n)
    t0 = 0.0
    while t0 < d:
        for k, m in enumerate(notes):
            st = t0 + k * step
            if st >= d:
                break
            f = 440 * 2 ** ((m - 69) / 12)
            L = int(0.45 * SR); tt = np.arange(L) / SR
            env = np.exp(-tt * 9)
            sig = (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * f * 4 * tt) * np.exp(-tt * 30)) * env
            j = int(st * SR); out[j:j + L] += sig[:max(0, n - j)]
        t0 += len(notes) * step + 0.5
    return out * 0.5

def voice_track():
    voice = np.zeros(int(DUR * SR) + SR)
    for i in range(len(DURS)):
        x = load_audio(HERE / 'vo' / f'l{i:02d}.mp3')
        j = int(S[i] * SR); voice[j:j + len(x)] += x[:len(voice) - j]
    return voice

def build_sfx():
    tr = Track(DUR)
    tr.drone(0, END, 0.08)
    def buzz(t0, d=0.9, g=0.12):
        """phone vibrating against a hand: low pulsed hum"""
        t = tr.t(d); env = (np.sin(2 * np.pi * 12 * t) > 0).astype(float)
        tr.add(t0, np.sin(2 * np.pi * 150 * t) * env, g)
    def tick(t0, g=0.05):
        """a keyboard tap"""
        t = tr.t(0.03); tr.add(t0, np.random.default_rng(int(t0 * 100)).normal(0, 1, len(t)) * np.exp(-t * 200), g)
    def ding(t0, f=1320, g=0.08):
        t = tr.t(0.5); tr.add(t0, np.sin(2 * np.pi * f * t) * np.exp(-t * 7), g)
    def ringback(t0, d, g=0.05):
        t = tr.t(d); gate = (t % 4.0) < 2.0
        tr.add(t0, (np.sin(2 * np.pi * 440 * t) + np.sin(2 * np.pi * 480 * t)) * gate * 0.5, g)
    tr.stinger(0.1, 0.7)
    for k in range(4):
        buzz(0.3 + k * 1.1, 0.7, 0.14)                            # your phone in the hook
    tr.stinger(HOOK_CUT, 0.55)
    tr.heartbeat(HOOK_CUT, S[3] - HOOK_CUT, bpm=100, gain=0.5)
    buzz(S[1] + 0.3, 0.7, 0.1); buzz(S[1] + 1.4, 0.7, 0.1); buzz(S[2] + 0.2, 0.7, 0.1); buzz(S[2] + 1.3, 0.7, 0.1)
    tr.knock(S[3] + 0.95, 0.12)                                   # decline tap
    nchar = len(TYPED_TEXT)
    for k in range(nchar):
        tick(TYPE0 + (TYPE1 - TYPE0) * k / nchar)
    ding(SENT, 1100, 0.07)                                         # whoosh/send
    tr.heartbeat(S[5], S[7] - S[5], bpm=112, gain=0.5)
    ding(REPLY, 1568, 0.09)                                        # reply arrives
    tr.stinger(SCROLL1 + 0.3, 0.65)                                # the duplicate is revealed
    tr.heartbeat(S[9], S[11] - S[9], bpm=120, gain=0.55)
    tr.stinger(S[9] + 0.05, 0.5)
    ringback(S[11] + 0.4, S[12] - S[11] - 0.4, 0.05)
    tr.add(S[13], door_filter(ringtone(END - S[13] + 0.6)), 0.55)  # behind the door
    tr.stinger(S[13] + 0.05, 0.5)
    tr.heartbeat(S[13], END - S[13], bpm=132, gain=0.55)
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
