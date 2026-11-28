"""Cinematic 2.5D toolkit shared by every EveryStory episode.

An episode script imports this module, builds an `Episode` (voice-line timing,
captions), defines scene functions and a TIMELINE, then calls `render_video`,
`mix_audio` and `mux`. See PIPELINE.md at the repo root.
"""
import json, math, os, subprocess, wave
from pathlib import Path
import numpy as np
import cairo
from engine import W, H, FPS, hexc, setc, poly, circle, glow, ease, ease_out, clamp, prog

ROOT = Path(__file__).resolve().parents[1]

# ---------------------------------------------------------------- timing + captions
class Episode:
    """Voice lines laid out on a timeline.

    text  : caption text per line (dialogue lines start with a double quote)
    durs  : duration of each downloaded voice clip (seconds)
    gaps  : {line_index: extra pause after that line}
    """
    def __init__(self, text, durs, gaps=None, start=0.3, default_gap=0.12, trim=0.25, tail=2.4):
        assert len(text) == len(durs), 'text and durs must have the same length'
        self.text, self.durs, self.gaps = text, durs, gaps or {}
        self.default_gap, self.trim = default_gap, trim
        self.S = []
        t = start
        for i, d in enumerate(durs):
            self.S.append(t)
            t += d + self.gaps.get(i, default_gap)
        self.vo_end = self.S[-1] + durs[-1]
        self.end = self.vo_end + 0.2          # end card starts here
        self.dur = self.end + tail

    def line_at(self, t):
        for i, st in enumerate(self.S):
            if st <= t < st + self.durs[i] + self.gaps.get(i, self.default_gap):
                return i
        return None

def word_captions(ctx, ep, t, y=1440):
    """TikTok-style captions: 3 words at a time, the spoken word in yellow (Poppins)."""
    i = ep.line_at(t)
    if i is None:
        return
    st = ep.S[i]
    spoken = max(0.4, ep.durs[i] - ep.trim)
    txt = ep.text[i]
    dlg = txt.startswith('"')
    words = txt.split()
    per = spoken / len(words)
    idx = min(len(words) - 1, int((t - st) / per))
    start = (idx // 3) * 3
    chunk = words[start:start + 3]
    ctx.save()
    ctx.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(92)
    gap = 44
    ws = [ctx.text_extents(w_.upper()).x_advance for w_ in chunk]
    total = sum(ws) + gap * (len(ws) - 1)
    fit = min(1.0, 960 / total)
    x = W / 2 - total * fit / 2
    for k, w_ in enumerate(chunk):
        active = (start + k) == idx
        pop = ease_out(clamp((t - st - (start + k) * per) / 0.1)) if active else 1.0
        cx = x + ws[k] * fit / 2
        ctx.save()
        s_ = fit * (1.0 + (0.07 * pop if active else 0))
        ctx.translate(cx, y); ctx.scale(s_, s_); ctx.translate(-ws[k] / 2, 0)
        ctx.move_to(0, 0); ctx.text_path(w_.upper())
        ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_line_width(14); setc(ctx, '#000000'); ctx.stroke_preserve()
        setc(ctx, '#FFD400' if active else ('#9EE8FF' if dlg else '#FFFFFF')); ctx.fill()
        ctx.restore()
        x += (ws[k] + gap) * fit
    ctx.restore()

# ---------------------------------------------------------------- compositor
class Cine:
    """Blurred background layer + sharp character layer + light shafts, dust, rim light, shading."""
    def __init__(self):
        self.bg_s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); self.bg = cairo.Context(self.bg_s)
        self.ch_s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); self.ch = cairo.Context(self.ch_s)
        self.smalls = {}
        self.dust = np.random.default_rng(3).uniform(0, 1, (80, 4))

    def blur_paint(self, ctx, surf, f):
        if f <= 1:
            ctx.set_source_surface(surf, 0, 0); ctx.paint(); return
        sm = self.smalls.get(f)
        if sm is None:
            sm = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // f, H // f); self.smalls[f] = sm
        sc = cairo.Context(sm)
        sc.set_operator(cairo.OPERATOR_SOURCE); sc.scale(1 / f, 1 / f); sc.set_source_surface(surf, 0, 0); sc.paint()
        ctx.save(); ctx.scale(f, f); ctx.set_source_surface(sm, 0, 0)
        ctx.get_source().set_filter(cairo.FILTER_BILINEAR); ctx.paint(); ctx.restore()

    def frame(self, ctx, t, bg_fn, fg_fn=None, blur=4, rim=None, shade=True, shafts=None, dust=0.6, vig=0.7):
        """bg_fn(ctx, t) / fg_fn(ctx, t) draw with their own camera.
        rim = (hex colour, alpha, dx, dy); shafts = [(x, spread, alpha, hex colour), ...]"""
        b = self.bg
        b.save(); b.set_operator(cairo.OPERATOR_SOURCE); b.set_source_rgba(0, 0, 0, 1); b.paint(); b.restore()
        b.save(); bg_fn(b, t); b.restore()
        self.blur_paint(ctx, self.bg_s, blur)
        for (x0, spread, a, col) in (shafts or []):
            g = cairo.LinearGradient(x0, 0, x0, 1800)
            c = hexc(col)
            g.add_color_stop_rgba(0, c[0], c[1], c[2], a); g.add_color_stop_rgba(1, c[0], c[1], c[2], 0)
            poly(ctx, [(x0 - 40, 0), (x0 + 40, 0), (x0 + spread, 1800), (x0 - spread, 1800)])
            ctx.set_source(g); ctx.fill()
        if dust > 0:
            for d in self.dust:
                x = (d[0] * W + t * 25 * (d[2] - 0.5)) % W
                y = (d[1] * H + t * 16 * (d[3] - 0.3)) % H
                setc(ctx, '#FFF4DD', dust * (0.2 + 0.4 * d[2])); circle(ctx, x, y, 2 + 3 * d[3]); ctx.fill()
        if fg_fn:
            c = self.ch
            c.save(); c.set_operator(cairo.OPERATOR_CLEAR); c.paint(); c.restore()
            c.save(); fg_fn(c, t); c.restore()
            if rim:
                col, a, dx, dy = rim
                ctx.save(); setc(ctx, col, a); ctx.mask_surface(self.ch_s, dx, dy); ctx.restore()
            ctx.save(); ctx.set_source_surface(self.ch_s, 0, 0); ctx.paint(); ctx.restore()
            if shade:
                g = cairo.LinearGradient(0, 0, W, 0)
                g.add_color_stop_rgba(0, 0.02, 0.04, 0.10, 0.5); g.add_color_stop_rgba(0.55, 0.02, 0.04, 0.10, 0.0)
                ctx.save(); ctx.set_source(g); ctx.mask_surface(self.ch_s, 0, 0); ctx.restore()
        if vig > 0:
            vignette(ctx, vig)

def vignette(ctx, strength=0.7):
    g = cairo.RadialGradient(W / 2, H * 0.45, H * 0.2, W / 2, H * 0.45, H * 0.78)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, strength)
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()

def grade(surf, warm=0.0):
    """Film grade: teal shadows, warm highlights, a little contrast."""
    a = np.ndarray((H, W, 4), dtype=np.uint8, buffer=surf.get_data())
    x = a[..., :3].astype(np.float32) / 255.0
    lum = (x[..., 0] * 0.114 + x[..., 1] * 0.587 + x[..., 2] * 0.299)[..., None]
    sh = np.clip(1 - lum * 2.2, 0, 1); hi = np.clip(lum * 2 - 1, 0, 1)
    x = x + sh * np.array([0.05, 0.025, -0.01], dtype=np.float32) + hi * np.array([-0.03, 0.0, 0.04 + warm], dtype=np.float32)
    x = np.clip((x - 0.5) * 1.12 + 0.5, 0, 1)
    a[..., :3] = (x * 255).astype(np.uint8)
    surf.mark_dirty()

def end_card(ctx, ep, t, part_label, series_label):
    setc(ctx, '#000000'); ctx.paint()
    a = ease(prog(t, ep.end + 0.3, ep.end + 0.9))
    ctx.select_font_face('Poppins', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(130); setc(ctx, '#FFFFFF', a)
    ext = ctx.text_extents(part_label); ctx.move_to(W / 2 - ext.x_advance / 2, 900); ctx.show_text(part_label)
    ctx.set_font_size(60); setc(ctx, '#E63946', a)
    ext = ctx.text_extents(series_label); ctx.move_to(W / 2 - ext.x_advance / 2, 1000); ctx.show_text(series_label)

# ---------------------------------------------------------------- rendering
def render_frame(ctx, surf, ep, timeline, t, end_fn=None):
    """timeline: [(start, end, fn(ctx, t), caption_y or None), ...]"""
    for st, en, fn, cy in timeline:
        if st <= t < en:
            fn(ctx, t)
            surf.flush()
            if fn is not end_fn:
                grade(surf)
            if cy:
                word_captions(ctx, ep, t, cy)
            if t - st < 0.07 and st > 0:
                setc(ctx, '#000000', 1 - (t - st) / 0.07); ctx.rectangle(0, 0, W, H); ctx.fill()
            return

def render_stills(ep, timeline, times, out_dir, end_fn=None):
    out_dir = Path(out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
    paths = []
    for tt in times:
        ctx.save(); ctx.set_source_rgb(0, 0, 0); ctx.paint(); render_frame(ctx, surf, ep, timeline, tt, end_fn); ctx.restore()
        p = out_dir / f's_{tt:05.1f}.png'; surf.write_to_png(str(p)); paths.append(p)
    return paths

def render_video(ep, timeline, out_path, end_fn=None):
    """Writes a silent H.264 video. Never run two renders on the same out_path at once."""
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
    cmd = ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-pix_fmt', 'yuv420p', str(out_path)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(int(ep.dur * FPS)):
        t = f / FPS
        ctx.save(); ctx.set_operator(cairo.OPERATOR_SOURCE); ctx.set_source_rgb(0, 0, 0); ctx.paint(); ctx.restore()
        ctx.save(); render_frame(ctx, surf, ep, timeline, t, end_fn); ctx.restore(); surf.flush()
        p.stdin.write(bytes(surf.get_data()))
    p.stdin.close(); p.wait()
    return out_path

# ---------------------------------------------------------------- audio
SR = 48000

def load_audio(path):
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', str(path), '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'])
    return np.frombuffer(raw, dtype=np.int16).astype(np.float64) / 32768.0

def radio_filter(x, lo=320, hi=3200):
    """Intercom / phone-speaker sound for a voice line."""
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X[(f < lo) | (f > hi)] *= 0.05
    y = np.fft.irfft(X, len(x))
    y = np.tanh(y * 3.0) / 2.2
    d = int(0.09 * SR); out = y.copy(); out[d:] += y[:-d] * 0.35
    return out * 1.6

def voice_track(ep, vo_dir, radio_lines=()):
    voice = np.zeros(int(ep.dur * SR) + SR)
    for i in range(len(ep.durs)):
        x = load_audio(Path(vo_dir) / f'l{i:02d}.mp3')
        if i in radio_lines:
            x = radio_filter(x)
        j = int(ep.S[i] * SR); voice[j:j + len(x)] += x[:len(voice) - j]
    return voice

def mix_audio(voice, sfx_buf, out_wav):
    """Voice on top, SFX ducked under it, normalised, written as stereo WAV."""
    n = min(len(voice), len(sfx_buf))
    voice, sfx = voice[:n], sfx_buf[:n]
    sfx = sfx / (np.max(np.abs(sfx)) or 1) * 0.5
    env = np.convolve(np.abs(voice), np.ones(2400) / 2400, mode='same')
    duck = 1 - np.clip(env * 6, 0, 0.55)
    mix = voice * 0.95 + sfx * duck
    mix = mix / (np.max(np.abs(mix)) or 1) * 0.89
    pcm = (np.stack([mix, mix], 1) * 32767).astype(np.int16)
    with wave.open(str(out_wav), 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    return out_wav

def mux(video, wav, out_mp4):
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(video), '-i', str(wav), '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
                    '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-shortest', '-movflags', '+faststart', str(out_mp4)], check=True)
    return out_mp4
