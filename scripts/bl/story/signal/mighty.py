"""the weight under the blows, all synthesised here: long overdriven bass drops, low brass, a choir, a ringing tone, a big hall, and a master that a phone speaker can still carry"""
import subprocess, numpy as np
SR = 48000; pi2 = 2 * np.pi; T = lambda d: np.arange(int(d * SR)) / SR


def band(x, lo, hi, p=4):
    n = len(x); f = np.fft.rfftfreq(2 * n, 1 / SR); return np.fft.irfft(np.fft.rfft(x, 2 * n) / (1 + (lo / np.maximum(f, 1)) ** p) / (1 + (f / hi) ** p))[:n]


class Mighty:
    def __init__(s, out, seed=5): s.out, s.N, s.r = out, len(out), np.random.default_rng(seed); s.send = np.zeros_like(out)

    def lay(s, a, x, g, hall=.3):
        """x: mono or (n, 2)"""
        x = x if x.ndim == 2 else np.stack([x, x], 1); i = int(a * SR); x = x[:max(0, s.N - i)]; x = x / (np.abs(x).max() + 1e-9) * g; s.out[i:i + len(x)] += x; s.send[i:i + len(x)] += x * hall

    def duck(s, a, d=.5, k=.35):
        """everything else steps back for the blow"""
        i = int(a * SR); u = T(d)[:s.N - i]; s.out[i:i + len(u)] *= (k + (1 - k) * (u / d) ** 1.5)[:, None]

    def drop(s, a, d, f0=70, f1=30, g=.9, drive=3.5):
        """the bass that falls and stays. Overdriven: its overtones reach small speakers"""
        u = T(d); f = f1 + (f0 - f1) * np.exp(-u * 3.2) + 90 * np.exp(-u * 45); x = np.sin(pi2 * np.cumsum(f) / SR); e = np.minimum(1, u / .002) * np.exp(-u * 1.9 / d) * np.clip((d - u) / .12, 0, 1); y = np.tanh(drive * x * (.35 + .65 * e)) * e
        h = np.tanh(9 * x + 2.5 * np.sin(pi2 * np.cumsum(f * 2.01) / SR)) * e; s.lay(a, y, g, .05); s.lay(a, band(h, 130, 900), g * .55, .25)

    def wall(s, a, d=1.4, g=.8, hi=6000):
        """an explosion: torn noise, bright at first, then only its body"""
        u = T(d); n = [s.r.normal(size=len(u)) for _ in (0, 1)]; f = lambda q: np.tanh(2.6 * (band(q, 90, 1100) * np.exp(-u * 3.4 / d) * 3 + band(q, 700, hi) * np.exp(-u * 11) * 1.6 + band(q, 45, 330) * np.exp(-u * 2.2 / d) * 3 * (.75 + .25 * np.sin(pi2 * 13 * u))))
        s.lay(a, np.stack([f(n[0] + .5 * n[1]), f(n[1] + .5 * n[0])], 1) * (np.minimum(1, u / .001) * np.clip((d - u) / .2, 0, 1))[:, None], g, .45)

    def brass(s, a, d, f=36.71, g=.6, att=.03, notes=(1, 1.5, 2, 3)):
        """a horn as big as a mountain; it opens and closes"""
        u = T(d); e = np.minimum(1, u / att) * np.exp(-u * 1.5 / d) * np.clip((d - u) / .15, 0, 1); L = []
        for c in (0, 1):
            x = sum((2 * ((f * n * (1 + dt * (1 + .3 * c)) * u + s.r.random()) % 1) - 1) / (1 + .35 * i) for i, n in enumerate(notes) for dt in (-.006, -.0025, .001, .0045, .007)); x = np.tanh(x * .5); lo, hi = band(x, 30, 260), band(x, 200, 2200, 2); L.append(np.tanh(1.6 * (lo + hi * 1.5 * e ** 1.4)) * e)
        s.lay(a, np.stack(L, 1), g, .5)

    def choir(s, a, d, notes, g=.35, att=.35, vowel=((620, 90), (1080, 110), (2500, 160))):
        """many low voices on one open vowel"""
        u = T(d); f_ = np.fft.rfftfreq(len(u), 1 / SR); F = sum(np.exp(-((f_ - c) / w) ** 2) * k for (c, w), k in zip(vowel, (1, .55, .22))) + .10 * np.exp(-(f_ / 420) ** 2); e = np.clip(u / att, 0, 1) ** 1.3 * np.clip((d - u) / min(.6, d * .3), 0, 1); L = []
        for c in (0, 1):
            x = 0
            for n in notes:
                for v in range(5): f = n * (1 + s.r.normal() * .005) * (1 + .007 * np.sin(pi2 * s.r.uniform(4.6, 6) * u + s.r.uniform(0, 6))); x = x + 2 * ((np.cumsum(f) / SR + s.r.random()) % 1) - 1
            L.append(np.fft.irfft(np.fft.rfft(x + s.r.normal(size=len(u)) * 1.2) * F, len(u)) * e)
        s.lay(a, np.stack(L, 1), g, .8)

    def ring(s, a, d, f=740, g=.16):
        u = T(d); s.lay(a, sum(np.sin(pi2 * f * k * u + .3 * np.sin(pi2 * 5 * u)) * w for k, w in ((1, 1), (1.003, .7), (2.01, .3), (3.02, .12))) * np.minimum(1, u / .02) * np.exp(-u * 2 / d) * np.clip((d - u) / .1, 0, 1), g, .5)

    def rise(s, b, d, f0=70, f1=560, g=.45):
        """grows until second b, then stops dead"""
        u = T(d); v = u / d; f = f0 * (f1 / f0) ** v; x = np.tanh(2 * sum((2 * ((np.cumsum(f * k) / SR) % 1) - 1) for k in (1, 1.007, 1.5))) * .6; n = s.r.normal(size=len(u)); s.lay(b - d, (band(x, 100, 3000) + band(n, 500, 7000) * v * .5) * v ** 2.4, g, .1)

    def finish(s, gates=(), lufs=-14.0, hall=.32, path=None, fade=.25, body=1.1, drive=1.25, cold=None):
        n = int(3.0 * SR); u = np.arange(n) / SR; ir = s.r.normal(size=(n, 2)) * (np.exp(-u * 2.3) * np.minimum(1, u / .03))[:, None]; dry = s.out + 0
        for c in (0, 1):
            w = np.fft.irfft(np.fft.rfft(s.out[:, c] * .25 + s.send[:, c], s.N + n) * np.fft.rfft(ir[:, c], s.N + n))[:s.N]; w = band(w, 140, 3800, 2); w *= 1 if cold is None else np.clip(1 - (np.arange(s.N) / SR - cold) / .03, 0, 1) + (np.arange(s.N) / SR > cold + 11.4);       # time stands still: no echo either
            dry[:, c] += w / (np.abs(w).max() + 1e-9) * hall
        m = dry.mean(1); lo = band(m, 20, 130); ex = band(np.tanh(lo / (np.abs(lo).max() + 1e-9) * 7), 160, 1300, 2) * np.abs(lo).max() * .8; dry += ex[:, None]          # overtones of the bass, for speakers that have none
        for c in (0, 1): dry[:, c] = band(dry[:, c], 24, 16000) + band(dry[:, c], 260, 5200, 2) * body
        t = np.arange(s.N) / SR; k = np.ones(s.N)
        for a, b, q in gates: k[(t >= a) & (t < b)] = q
        q_ = np.ones(1920) / 1920; k = np.minimum(k, np.convolve(np.pad(k, 1920, mode="edge"), q_, "same")[1920:-1920])       # 40 ms edges, no clicks
        dry *= (k * np.clip(t / .02, 0, 1) * np.clip((t[-1] - t) / fade, 0, 1))[:, None]; x = np.tanh(dry * drive / np.percentile(np.abs(dry), 99.7))
        for _ in range(3): x = lim(x * 10 ** ((lufs - loud(x)) / 20))
        path and subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", "-", path], input=x.astype(np.float32).tobytes(), check=True); return x


def lim(x, top=.86):
    """soft knee, never over the top"""
    a = np.abs(x); q = top * .6; return np.where(a > q, np.sign(x) * (q + (top - q) * np.tanh((a - q) / (top - q))), x)


def loud(x):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", "-", "-af", "ebur128", "-f", "null", "-"], input=x.astype(np.float32).tobytes(), capture_output=True).stderr.decode(); return float(e.rsplit("I:", 1)[1].split()[0])
