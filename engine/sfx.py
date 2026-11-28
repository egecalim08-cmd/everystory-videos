"""Procedural SFX/ambience for EveryStory episodes (no external assets)."""
import numpy as np, wave

SR = 48000

class Track:
    def __init__(self, dur):
        self.n = int(dur * SR)
        self.buf = np.zeros(self.n, dtype=np.float64)
        self.rng = np.random.default_rng(7)

    def add(self, t0, sig, gain=1.0):
        i = int(t0 * SR)
        if i >= self.n:
            return
        j = min(self.n, i + len(sig))
        self.buf[i:j] += sig[:j - i] * gain

    def t(self, d):
        return np.arange(int(d * SR)) / SR

    def lowpass(self, x, k=40):
        c = np.cumsum(np.concatenate([np.zeros(k), x]))
        return (c[k:] - c[:-k]) / k

    # ---- sounds
    def drone(self, t0, d, gain=0.10):
        t = self.t(d)
        lfo = 0.6 + 0.4 * np.sin(2 * np.pi * 0.07 * t)
        s = (np.sin(2 * np.pi * 55 * t) + 0.6 * np.sin(2 * np.pi * 82.4 * t + 1) +
             0.3 * np.sin(2 * np.pi * 110.3 * t)) * lfo
        n = self.lowpass(self.rng.standard_normal(len(t)), 200) * 3
        env = np.minimum(1, t / 2.0) * np.minimum(1, (d - t) / 1.0)
        self.add(t0, (s * 0.5 + n) * env, gain)

    def knock(self, t0, gain=0.8):
        d = 0.35
        t = self.t(d)
        env = np.exp(-t * 28)
        body = np.sin(2 * np.pi * 95 * t) * env
        n = self.lowpass(self.rng.standard_normal(len(t)), 12) * np.exp(-t * 60) * 2.5
        self.add(t0, body + n, gain)

    def buzz(self, t0, d, gain=0.25):
        t = self.t(d)
        gate = ((t % 0.6) < 0.4).astype(float)
        s = np.sign(np.sin(2 * np.pi * 175 * t)) * 0.5 + np.sin(2 * np.pi * 350 * t) * 0.3
        self.add(t0, self.lowpass(s, 6) * gate, gain)

    def alert(self, t0, gain=0.16):
        for i in range(6):
            f = 880 if i % 2 == 0 else 1046
            t = self.t(0.22)
            env = np.minimum(1, t / 0.01) * np.minimum(1, (0.22 - t) / 0.02)
            self.add(t0 + i * 0.24, np.sin(2 * np.pi * f * t) * env, gain)

    def power_down(self, t0, gain=0.4):
        d = 0.6
        t = self.t(d)
        f = 220 * np.exp(-t * 4) + 30
        ph = 2 * np.pi * np.cumsum(f) / SR
        self.add(t0, np.sin(ph) * np.exp(-t * 3), gain)
        self.knock(t0, 0.3)

    def heartbeat(self, t0, d, bpm=72, gain=0.5):
        k = 0.0
        while k < d:
            for off, g in ((0, 1.0), (0.18, 0.7)):
                t = self.t(0.25)
                self.add(t0 + k + off, np.sin(2 * np.pi * 48 * t) * np.exp(-t * 22) * g, gain)
            k += 60 / bpm

    def steps(self, t0, d, every=0.14, gain=0.25):
        k = 0.0
        while k < d:
            t = self.t(0.08)
            n = self.lowpass(self.rng.standard_normal(len(t)), 8) * np.exp(-t * 70)
            self.add(t0 + k, n * 2, gain)
            k += every

    def stinger(self, t0, gain=0.9):
        d = 3.0
        t = self.t(d)
        boom = np.sin(2 * np.pi * 38 * t) * np.exp(-t * 1.4)
        n = self.lowpass(self.rng.standard_normal(len(t)), 30) * np.exp(-t * 3) * 3
        self.add(t0, boom + n, gain)
        # rising whoosh before
        w = 1.0
        tw = self.t(w)
        nw = self.lowpass(self.rng.standard_normal(len(tw)), 20) * (tw / w) ** 2 * 2
        self.add(max(0, t0 - w), nw, gain * 0.6)

    def save(self, path, peak_db=-6.0):
        x = self.buf
        m = np.max(np.abs(x)) or 1
        x = x / m * (10 ** (peak_db / 20))
        st = np.stack([x, x], axis=1)
        pcm = (st * 32767).astype(np.int16)
        with wave.open(path, 'wb') as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes(pcm.tobytes())
