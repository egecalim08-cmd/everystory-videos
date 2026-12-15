import subprocess, os, re, numpy as np, wave
os.chdir("/home/claude/studio1")
os.makedirs("shots", exist_ok=True); os.makedirs("out", exist_ok=True); os.makedirs("audio", exist_ok=True)
NOMUSIC = os.environ.get("NOMUSIC") == "1"
SR = 48000

# name, file, real start, final duration, speed (2 = real footage at half speed -> sped back up), zoom, pad
SHOTS = [
    ("A", "ab", 6.54, 3.2, 2, 1.0),
    ("B", "ab", 14.21, 3.6, 2, 1.0),
    ("C", "cdf", 3.80, 1.8, 2, 1.0),
    ("D", "cdf", 10.80, 3.4, 2, 1.0),
    ("E", "eg", 3.13, 4.0, 2, 1.0),
    ("F", "cdf", 19.87, 2.1, 2, 1.0),
    ("G", "gi", 3.25, 3.75, 2, 1.0),
    ("H", "hi", 3.22, 2.0, 2, 1.0),
    ("I", "gi", 14.5, 2.8, 2, 1.0),
    ("J", "jk", 1.92, 6.1, 2, 1.3),
    ("K", "jk", 14.40, 5.4, 2, 1.0),
    ("L", "l", 2.05, 2.7, 2, 1.0),
]
TAIL = 1.6
starts = []; t = 0.0
for s in SHOTS: starts.append(t); t += s[3]
END = t; TOTAL = END + TAIL

def cut(name, f, ss, dur, spd, zoom):
    real = dur * spd
    crop = f"crop=ih*9/16/{zoom}:ih/{zoom}:(iw-ih*9/16/{zoom})/2:(ih-ih/{zoom})/2"
    vf = f"{crop},setpts=PTS/{spd},scale=1080:1920:flags=lanczos,unsharp=5:5:0.5,fps=30,tpad=stop_mode=clone:stop_duration=1,trim=duration={dur:.3f},setpts=PTS-STARTPTS,format=yuv420p"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{ss:.3f}", "-t", f"{real + 0.6:.3f}", "-i", f"raw/{f}.mp4", "-an", "-vf", vf,
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", f"shots/{name}.mp4"], check=True)

if not os.environ.get("SKIPCUT"):
    for s in SHOTS: cut(s[0], *s[1:])

# ------------------------------------------------------------------ voice
def readwav(path):
    d = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
    return np.frombuffer(d, dtype=np.float32).astype(np.float64)
TEXT = ["In this town... something isn't right.", "This morning, a piece of metal fell from the sky.", "It was a stage light.",
        "Then the sky... started falling apart.", "Behind it: cameras, cables, and a giant studio.", "Wait... what is going on?",
        "My whole life was a set. Everything was a script.", "So I walked inside.", "And there were other towns. Other studios.",
        "In one of them, a guy was dribbling a basketball all alone. Huss. Huss. Huss.", "Then a voice behind me said...",
        "You weren't supposed to find out.", "Part 2... coming soon."]
shot_of_line = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 10, 11]
vo_t = []
for i in range(13):
    st = starts[shot_of_line[i]] + 0.12
    if i == 11: st = starts[10] + 2.35
    vo_t.append(st)
N = int(TOTAL * SR) + SR
voice = np.zeros(N); vo_len = []
for i in range(13):
    x = readwav(f"vo/l{i:02d}.wav"); vo_len.append(len(x) / SR)
    j = int(vo_t[i] * SR); voice[j:j + len(x)] += x[:N - j]

# ------------------------------------------------------------------ sfx + music (synth)
rng = np.random.default_rng(4)
sfx = np.zeros(N); mus = np.zeros(N)
def tt(d): return np.arange(int(d * SR)) / SR
def add(buf, t0, sig, g=1.0):
    j = int(t0 * SR)
    if j >= len(buf): return
    k = min(len(sig), len(buf) - j); buf[j:j + k] += sig[:k] * g
def lp(x, k=20):
    return np.convolve(x, np.ones(k) / k, mode="same")
def noise(d): return rng.standard_normal(int(d * SR))
def whoosh(t0, d=0.35, g=0.25):
    x = tt(d); add(sfx, t0, lp(noise(d), 12) * np.sin(np.pi * x / d) ** 2, g)
def clang(t0, g=0.6):
    x = tt(2.5); s = np.zeros_like(x)
    for f, a, dk in ((523, 1, 3), (1307, 0.7, 4.5), (2211, 0.5, 6), (3170, 0.35, 8), (811, 0.6, 3.5)):
        s += a * np.sin(2 * np.pi * f * x) * np.exp(-x * dk)
    s += lp(noise(2.5), 3) * np.exp(-x * 25) * 1.5
    s += np.sin(2 * np.pi * 60 * x) * np.exp(-x * 8) * 1.2
    add(sfx, t0, s / 3, g)
def crash(t0, g=0.5):
    d = 1.2; x = tt(d)
    s = lp(noise(d), 6) * np.exp(-x * 5) + np.sin(2 * np.pi * 48 * x) * np.exp(-x * 6) * 1.5
    s += lp(noise(d), 2) * np.exp(-x * 30) * 0.8
    add(sfx, t0, s / 2, g)
def boom(t0, g=0.8, d=3.0):
    x = tt(d); f = 55 * np.exp(-x * 0.6)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 1.2) + lp(noise(d), 40) * np.exp(-x * 2) * 0.6
    add(sfx, t0, s, g)
def rumble(t0, d, g=0.3):
    x = tt(d); add(sfx, t0, lp(noise(d), 60) * 3 * np.minimum(1, x / 0.3) * np.minimum(1, (d - x) / 0.5), g)
def thud(t0, g=0.5):
    x = tt(0.25); add(sfx, t0, np.sin(2 * np.pi * 95 * np.exp(-x * 4) * x) * np.exp(-x * 22) + lp(noise(0.25), 4) * np.exp(-x * 60) * 0.3, g)
def heartbeat(t0, d, bpm=80, g=0.5):
    k = 0
    while k * 60 / bpm < d:
        for off, a in ((0, 1.0), (0.22, 0.7)):
            x = tt(0.3); add(sfx, t0 + k * 60 / bpm + off, np.sin(2 * np.pi * 50 * x) * np.exp(-x * 14) * a, g)
        k += 1
def riser(t0, d, g=0.25):
    x = tt(d); f = 200 + 900 * (x / d) ** 2
    add(sfx, t0, (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.4 + lp(noise(d), 4) * 0.5) * (x / d) ** 2, g)
def hit(t0, g=0.7):
    boom(t0, g, 2.0); clang(t0, g * 0.25)

# -- cues
for k in range(1, len(SHOTS)): whoosh(starts[k] - 0.12, 0.3, 0.12)
sB = starts[1]; clang(sB + 1.68, 0.8); rumble(sB + 1.68, 0.8, 0.25)
sD = starts[3]
for k, o in enumerate((0.3, 0.75, 1.3, 1.8, 2.4, 2.9)): crash(sD + o, 0.35 + 0.05 * (k % 2))
rumble(sD, 3.6, 0.35)
sE = starts[4]; boom(sE + 0.05, 0.9)
sJ = starts[9]
per = 0.62
t0 = sJ + 0.05
while t0 < starts[11]:
    thud(t0 + 0.0, 0.55 if t0 < starts[10] else 0.25); t0 += per
sK = starts[10]; heartbeat(sK + 1.6, 3.8, 84, 0.55); riser(sK + 0.2, 2.1, 0.18)
sL = starts[11]; hit(sL + 0.02, 0.7); hit(END, 0.9)

# -- music: soft mysterious pulse (A minor) until the reveal; party bass (muffled) on the huss set; drone in the studio
def note(buf, t0, f, d=0.5, g=0.1):
    x = tt(d); add(buf, t0, (np.sin(2 * np.pi * f * x) + 0.3 * np.sin(2 * np.pi * 2 * f * x)) * np.exp(-x * 4) * np.minimum(1, x / 0.01), g)
def pad(buf, t0, d, fs, g=0.05):
    x = tt(d); s = sum(np.sin(2 * np.pi * f * x + i) for i, f in enumerate(fs))
    add(buf, t0, s * np.minimum(1, x / 1.0) * np.minimum(1, (d - x) / 1.0), g)
bpm = 96; beat = 60 / bpm
seq = [440, 523.25, 659.25, 523.25, 440, 523.25, 698.46, 523.25]
k = 0; t0 = 0.05
while t0 < sE - 0.1:
    note(mus, t0, seq[k % 8], 0.45, 0.07 + (0.03 if sD < t0 else 0)); t0 += beat / 2; k += 1
pad(mus, 0.0, sE, [110, 164.8, 220], 0.035)
pad(mus, sE + 0.8, starts[9] - sE, [73.4, 110, 146.8, 155.6], 0.04)     # eerie studio drone
# muffled party kick + bass in the huss set
t0 = sJ
while t0 < starts[11]:
    x = tt(0.3); add(mus, t0, np.sin(2 * np.pi * 60 * np.exp(-x * 6) * x) * np.exp(-x * 9), 0.35 if t0 < sK else 0.15)
    t0 += 0.5
pad(mus, sK, END - sK + 0.5, [65.4, 98, 103.8], 0.05)
if NOMUSIC: mus[:] = 0

mix = voice * 1.0 + sfx + mus * 0.9
# duck music+sfx a bit under voice
env = lp(np.abs(voice), 2400); duck = 1 - 0.45 * np.clip(env / 0.05, 0, 1)
mix = voice + (sfx + mus * 0.9) * duck
mix = mix[:int(TOTAL * SR)]
mix = mix / max(1e-6, np.max(np.abs(mix))) * 0.89
pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
wname = "audio/mix_nomusic.wav" if NOMUSIC else "audio/mix.wav"
with wave.open(wname, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())

# ------------------------------------------------------------------ captions (ASS)
def fmt(t): h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60; return f"{h}:{m:02d}:{s:05.2f}"
FW = {"a", "an", "the", "to", "in", "on", "of", "my", "it", "i", "and", "so", "but", "you", "was", "be", "is", "at", "all"}
hot = {"isn't", "right.", "metal", "sky.", "stage", "light.", "sky...", "apart.", "cameras,", "cables,", "giant", "studio.", "what", "going", "set.",
       "script.", "inside.", "other", "towns.", "studios.", "basketball", "alone.", "huss.", "voice", "weren't", "find", "out.", "part", "2...", "soon."}
ev = []
for i, txt in enumerate(TEXT):
    s, e = vo_t[i] + 0.02, vo_t[i] + vo_len[i] - 0.05
    words = txt.split(); ch = []; j = 0
    while j < len(words):
        w = words[j]
        if j + 1 < len(words) and w.lower() in FW and not re.search(r"[.,?!:]$", w) and len(words[j + 1]) <= 9:
            ch.append(w + " " + words[j + 1]); j += 2
        else:
            ch.append(w); j += 1
    wt = [len(c.replace(" ", "")) + 1.5 + (2.5 if re.search(r"[.,?!:]$", c) else 0) for c in ch]; tot = sum(wt); t = s
    for c, x in zip(ch, wt):
        dd = (e - s) * x / tot; ev.append((t, t + dd, c, i)); t += dd
ass = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "", "[V4+ Styles]",
       "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
       "Style: W,Archivo Black,104,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,1,0,1,9,4,5,60,60,0,1",
       "Style: Y,Archivo Black,104,&H0040E8FF,&H0040E8FF,&H00000000,&H64000000,0,0,0,0,100,100,1,0,1,9,4,5,60,60,0,1",
       "Style: R,Archivo Black,104,&H004040FF,&H004040FF,&H00000000,&H64000000,0,0,0,0,100,100,1,0,1,9,4,5,60,60,0,1",
       "Style: T,Archivo Black,64,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,2,0,1,6,0,5,60,60,0,1",
       "Style: P,Archivo Black,150,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,2,0,1,10,0,5,60,60,0,1",
       "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
for (a, b, c, i) in ev:
    st = "R" if i == 11 else ("Y" if any(w.lower() in hot for w in c.split()) else "W")
    ass.append(f"Dialogue: 0,{fmt(a)},{fmt(b)},{st},,0,0,0,,{{\\pos(540,1320)\\fscx80\\fscy80\\t(0,80,\\fscx106\\fscy106)\\t(80,140,\\fscx100\\fscy100)}}{c.upper()}")
sG = starts[6]
ass.append(f"Dialogue: 1,{fmt(sG + 0.3)},{fmt(sG + SHOTS[6][3])},T,,0,0,0,,{{\\pos(540,430)\\fad(200,100)}}SCENE 1 · TAKE 47\\NTOWN SET — DAY")
ass.append(f"Dialogue: 1,{fmt(starts[0])},{fmt(starts[0] + 2.2)},T,,0,0,0,,{{\\pos(540,380)\\fad(150,250)}}IN THIS TOWN...")
ass.append(f"Dialogue: 2,{fmt(END)},{fmt(TOTAL)},P,,0,0,0,,{{\\pos(540,880)\\fscx70\\fscy70\\t(0,120,\\fscx100\\fscy100)}}PART 2")
ass.append(f"Dialogue: 2,{fmt(END + 0.25)},{fmt(TOTAL)},T,,0,0,0,,{{\\pos(540,1040)\\fad(150,0)}}FOLLOW SO YOU DON'T MISS IT")
open("captions.ass", "w").write("\n".join(ass))

# ------------------------------------------------------------------ assemble
inputs = []; fc = []
for k, s in enumerate(SHOTS):
    inputs += ["-i", f"shots/{s[0]}.mp4"]
    fc.append(f"[{k}:v]setpts=PTS-STARTPTS[v{k}]")
NS = len(SHOTS)
inputs += ["-f", "lavfi", "-t", f"{TAIL}", "-i", "color=c=black:s=1080x1920:r=30"]
fc.append(f"[{NS}:v]format=yuv420p[vb]")
fc.append("".join(f"[v{k}]" for k in range(NS)) + f"[vb]concat=n={NS + 1}:v=1:a=0[vcat]")
fc.append("[vcat]ass=captions.ass,fade=t=in:st=0:d=0.12[vout]")
OUT = "out/studio_p1_nomusic.mp4" if NOMUSIC else "out/studio_p1.mp4"
cmd = ["ffmpeg", "-v", "error", "-y"] + inputs + ["-i", wname, "-filter_complex", ";".join(fc), "-map", "[vout]", "-map", f"{NS + 1}:a",
       "-t", f"{TOTAL:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
       "-af", "aformat=channel_layouts=stereo", "-movflags", "+faststart", OUT]
subprocess.run(cmd, check=True)
print("done", OUT, round(TOTAL, 2), [round(x, 2) for x in starts])
