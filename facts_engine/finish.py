"""python3 finish.py <slug>  -> out/<slug>.mp4 and out/<slug>_nomusic.mp4 (needs out/<slug>/part*.mp4, vo/<slug>/l*.wav)"""
import sys, os, json, re, glob, subprocess, wave, numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__)))
slug = sys.argv[1]
SR = 48000
TEXT = json.load(open("scripts.json"))[slug]
tm = json.load(open(f"out/{slug}_timing.json"))
STARTS, DURS, END, TOTAL = tm["starts"], tm["durs"], tm["end"], tm["total"]
N = int(TOTAL * SR) + SR
SPACE = slug.startswith("space")

def readwav(p):
    d = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
    return np.frombuffer(d, np.float32).astype(np.float64)
voice = np.zeros(N); vlen = []
for i in range(len(TEXT)):
    x = readwav(f"vo/{slug}/l{i:02d}.wav"); vlen.append(len(x) / SR)
    j = int((STARTS[i] + 0.04) * SR); voice[j:j + len(x)] += x[:N - j]

rng = np.random.default_rng(3)
def tt(d): return np.arange(int(d * SR)) / SR
def add(buf, t0, sig, g=1.0):
    j = int(t0 * SR)
    if j >= len(buf) or j < 0: return
    k = min(len(sig), len(buf) - j); buf[j:j + k] += sig[:k] * g
def lp(x, k): return np.convolve(x, np.ones(k) / k, mode="same")
sfx = np.zeros(N); mus = np.zeros(N)
for i in range(1, len(STARTS)):
    d = 0.32; x = tt(d); add(sfx, STARTS[i] - 0.14, lp(rng.standard_normal(len(x)), 14) * np.sin(np.pi * x / d) ** 2, 0.10 if SPACE else 0.07)
    if not SPACE:
        x = tt(0.18); add(sfx, STARTS[i] + 0.02, np.sin(2 * np.pi * (900 + 600 * x / 0.18) * x) * np.exp(-x * 22), 0.05)

def note(buf, t0, f, d, g, soft=False):
    x = tt(d)
    env = np.minimum(1, x / (0.4 if soft else 0.006)) * (np.exp(-x * (0.8 if soft else 5)))
    s = np.sin(2 * np.pi * f * x) + 0.35 * np.sin(2 * np.pi * 2 * f * x + 0.3) + 0.15 * np.sin(2 * np.pi * 3 * f * x)
    add(buf, t0, s * env, g)
if SPACE:
    chords = [[110, 164.8, 220, 261.6], [87.3, 130.8, 174.6, 220], [98, 146.8, 196, 246.9], [82.4, 123.5, 164.8, 207.7]]
    bar = 4.0; t0 = 0; k = 0
    while t0 < TOTAL:
        for f in chords[k % 4]: note(mus, t0, f, bar + 1.5, 0.05, soft=True)
        for j in range(8):
            note(mus, t0 + j * bar / 8, chords[k % 4][j % 4] * 4, 0.8, 0.018)
        t0 += bar; k += 1
    # deep sub pulse
    x = tt(TOTAL); mus[:len(x)] += np.sin(2 * np.pi * 41 * x) * 0.04 * (0.6 + 0.4 * np.sin(2 * np.pi * x / 8))
    # silent-space moment: duck music hard during "Space is completely silent"
    if slug == "space_weird":
        i = 6; a, b = int(STARTS[i] * SR), int((STARTS[i] + DURS[i] + 0.2) * SR)
        mus[a:b] *= 0.05; sfx[a:b] *= 0.1
else:
    bpm = 92; beat = 60 / bpm
    prog_ = [[261.6, 329.6, 392], [220, 261.6, 329.6], [174.6, 220, 261.6], [196, 246.9, 293.7]]
    t0 = 0; k = 0
    while t0 < TOTAL:
        ch = prog_[(k // 8) % 4]
        note(mus, t0, ch[k % 3] * (2 if k % 4 == 3 else 1), 0.5, 0.05)
        if k % 4 == 0:
            for f in ch: note(mus, t0, f / 2, 2.2, 0.03, soft=True)
            x = tt(0.25); add(mus, t0, np.sin(2 * np.pi * 55 * np.exp(-x * 7) * x) * np.exp(-x * 10), 0.12)
        if k % 4 == 2:
            x = tt(0.12); add(mus, t0, lp(rng.standard_normal(len(x)), 2) * np.exp(-x * 40), 0.04)
        t0 += beat / 2; k += 1

def mix(with_music):
    env = lp(np.abs(voice), 2400); duck = 1 - 0.5 * np.clip(env / 0.05, 0, 1)
    m = voice + (sfx + (mus if with_music else 0) * 0.9) * duck
    m = m[:int(TOTAL * SR)]
    m = m / max(1e-6, np.abs(m).max()) * 0.89
    name = f"out/{slug}_mix{'' if with_music else '_nm'}.wav"
    with wave.open(name, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(m, -1, 1) * 32767).astype(np.int16).tobytes())
    return name

# ---------------------------------------------------------------- captions
def fmt(t): return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"
FW = {"a", "an", "the", "to", "in", "on", "of", "my", "it", "i", "and", "so", "but", "you", "is", "at", "all", "that", "your", "be", "if", "its", "it's", "we", "our", "how", "like", "can", "just", "for", "with"}
ev = []
for i, txt in enumerate(TEXT):
    s, e = STARTS[i] + 0.06, STARTS[i] + 0.04 + vlen[i] - 0.06
    words = txt.split(); ch = []; j = 0
    while j < len(words):
        w = words[j]
        if j + 1 < len(words) and w.lower().strip("'\"") in FW and not re.search(r"[.,?!:]$", w) and len(words[j + 1]) <= 10:
            ch.append(w + " " + words[j + 1]); j += 2
        else: ch.append(w); j += 1
    wt = [len(c.replace(" ", "")) + 1.5 + (2.5 if re.search(r"[.,?!:]$", c) else 0) for c in ch]; tot = sum(wt); t = s
    for c, x in zip(ch, wt):
        dd = (e - s) * x / tot; ev.append((t, t + dd, c)); t += dd
NUM = re.compile(r"\d")
ass = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "", "[V4+ Styles]",
       "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
       "Style: W,Archivo Black,98,&H00FFFFFF,&H00FFFFFF,&H00000000,&H78000000,0,0,0,0,100,100,1,0,1,9,5,5,60,60,0,1",
       "Style: Y,Archivo Black,98,&H0047D4FF,&H0047D4FF,&H00000000,&H78000000,0,0,0,0,100,100,1,0,1,9,5,5,60,60,0,1",
       "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
KEY = set("ocean ice europa enceladus titan methane salt organic fermi alone early sun star light galaxy milky andromeda humans universe venus glass neutron billion silent smell footprints black time forever brain protect negativity threat zeigarnik tab tabs trick nine faster saved crazy hack name faster stress distance friend smartest like chameleon mirror tips test sync weird everywhere copies".split())
for (a, b, c) in ev:
    plain = re.sub(r"[^a-z0-9' ]", "", c.lower())
    st = "Y" if (NUM.search(c) or any(w in KEY for w in plain.split())) else "W"
    ass.append(f"Dialogue: 0,{fmt(a)},{fmt(b)},{st},,0,0,0,,{{\\pos(540,1370)\\fscx82\\fscy82\\t(0,80,\\fscx106\\fscy106)\\t(80,140,\\fscx100\\fscy100)}}{c.upper()}")
cta_t = END
ass.append(f"Dialogue: 1,{fmt(END + 0.05)},{fmt(TOTAL)},W,,0,0,0,,{{\\pos(540,1370)\\fad(150,0)}}FOLLOW FOR MORE")
open(f"out/{slug}.ass", "w").write("\n".join(ass))

# ---------------------------------------------------------------- assemble
parts = sorted(glob.glob(f"out/{slug}/part*.mp4"))
open(f"out/{slug}/list.txt", "w").write("".join(f"file '{os.path.basename(p)}'\n" for p in parts))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"out/{slug}/list.txt", "-c", "copy", f"out/{slug}/silent.mp4"], check=True)
for wm in (True, False):
    a = mix(wm)
    out = f"out/{slug}{'' if wm else '_nomusic'}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"out/{slug}/silent.mp4", "-i", a, "-filter_complex", f"[0:v]ass=out/{slug}.ass[v]",
                    "-map", "[v]", "-map", "1:a", "-t", f"{TOTAL:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-ac", "2", "-movflags", "+faststart", out], check=True)
    print("done", out, round(TOTAL, 2))
