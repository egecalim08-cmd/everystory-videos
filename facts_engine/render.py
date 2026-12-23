"""Generic renderer: python3 render.py <slug> stills|video [part k n]"""
import sys, os, json, subprocess, numpy as np, cv2, importlib
sys.path.insert(0, os.path.dirname(__file__))
os.chdir(os.path.dirname(os.path.abspath(__file__)))
FPS = 30
GAP = 0.18
TAIL = 1.4

slug = sys.argv[1]; mode = sys.argv[2]
SCRIPTS = json.load(open("scripts.json"))
TEXT = SCRIPTS[slug]
if slug.startswith("space"):
    import vspace as V; from space import new_frame, bloom, vignette, W, H
    SC = {"space_size": V.V1, "space_life": V.V2, "space_weird": V.V3}[slug]
else:
    import vpsy2 as V; from space import new_frame, W, H
    SC = V.VIDEOS[slug]
assert len(SC) == len(TEXT), (len(SC), len(TEXT))

dpath = f"vo/{slug}/durs.json"
if os.path.exists(dpath): DURS = json.load(open(dpath))
else: DURS = [0.36 * len(t.split()) + 0.4 for t in TEXT]
STARTS = []; t = 0.0
for d in DURS: STARTS.append(t); t += d + GAP
END = t - GAP; TOTAL = END + TAIL
SHOT = [d + GAP for d in DURS]; SHOT[-1] = DURS[-1] + TAIL

def frame_at(t):
    i = 0
    while i + 1 < len(STARTS) and t >= STARTS[i + 1]: i += 1
    lt = t - STARTS[i]
    f = new_frame()
    SC[i](f, lt, SHOT[i])
    if slug.startswith("space"):
        bloom(f, 200, 0.35); vignette(f)
    # quick flash on cut
    if lt < 0.08 and i > 0:
        a = 0.35 * (1 - lt / 0.08)
        f[:, :, :3] = np.clip(f[:, :, :3].astype(np.float32) * (1 - a) + 255 * a, 0, 255).astype(np.uint8)
    return f

if mode == "stills":
    os.makedirs(f"out/{slug}", exist_ok=True)
    ims = []
    for i, s in enumerate(STARTS):
        for frac in (0.25, 0.8):
            f = frame_at(s + SHOT[i] * frac)
            im = cv2.resize(f[:, :, :3], (216, 384), interpolation=cv2.INTER_AREA)
            cv2.putText(im, f"{i}", (5, 22), 0, 0.7, (0, 0, 255), 2); ims.append(im)
    while len(ims) % 8: ims.append(np.zeros_like(ims[0]))
    cv2.imwrite(f"out/{slug}/sheet.jpg", np.vstack([np.hstack(ims[k:k + 8]) for k in range(0, len(ims), 8)]))
    print("total", round(TOTAL, 2))
elif mode == "frame":
    os.makedirs(f"out/{slug}", exist_ok=True)
    for tt in sys.argv[3:]:
        f = frame_at(float(tt)); cv2.imwrite(f"out/{slug}/f_{tt}.jpg", f[:, :, :3])
elif mode == "video":
    os.makedirs(f"out/{slug}", exist_ok=True)
    k, n = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0, 1)
    N = int(round(TOTAL * FPS)); step = (N + n - 1) // n
    a, b = k * step, min(N, (k + 1) * step)
    out = f"out/{slug}/part{k}.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for fi in range(a, b):
        p.stdin.write(frame_at(fi / FPS).tobytes())
    p.stdin.close(); p.wait(); print("done", out, a, b)
json.dump({"starts": STARTS, "durs": DURS, "end": END, "total": TOTAL}, open(f"out/{slug}_timing.json", "w")) if os.path.isdir("out") else None
