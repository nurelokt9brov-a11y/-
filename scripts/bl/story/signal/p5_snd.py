"""python3 p5_snd.py <blow.wav> <out.wav> : sound of the giant test, 5.2 s"""
import sys, subprocess, numpy as np
SR = 48000; N = int(5.2 * SR); t = np.arange(N) / SR; r = np.random.default_rng(3); out = np.zeros((N, 2))


def band(x, lo, hi):
    f = np.fft.rfftfreq(len(x), 1 / SR); X = np.fft.rfft(x); X *= 1 / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4); return np.fft.irfft(X, len(x))


def env(*k):
    return np.interp(t, [a for a, _ in k], [b for _, b in k])


def add(x, g=1.0, pan=0.0):
    x = x / (np.abs(x).max() + 1e-9) * g; out[:, 0] += x * (1 - max(0, pan)); out[:, 1] += x * (1 + min(0, pan))


raw = subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True).stdout; blow = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(float); pk = int(np.abs(blow).max(1).argmax()); print("blow", len(blow) / SR, "peak at", pk / SR)
add(band(r.normal(size=N), 120, 700) * (.6 + .4 * np.sin(t * 1.7)), .10)                                    # wind of the heights
g = band(r.normal(size=N), 25, 95) * env((0, .2), (.3, 1), (1.4, .8), (1.75, .5), (2.7, .9), (3.2, .3), (5.2, .1)); add(g, .42)     # the mountain moves
k = np.zeros(N); at = r.uniform(.05, 1.6, 90)
for a in at:                                                                 # stone on stone
    i = int(a * SR); n = int(r.uniform(.02, .09) * SR); k[i:i + n] += r.normal(size=n)[:max(0, N - i)] * np.exp(-np.arange(n) / n * 5)[:max(0, N - i)] * r.uniform(.2, 1)
add(band(k, 180, 1600), .30, -.2); gr = band(r.normal(size=N), 60, 380) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 23 * t + 3 * np.sin(t * 7)))) * env((0, 0), (.2, .8), (1.3, .7), (1.7, 0), (5.2, 0)); add(gr, .24)
ey = np.sin(2 * np.pi * (70 * t + 60 * np.maximum(0, t - .4) ** 2)) * env((0, 0), (.38, 0), (.75, 1), (1.3, .15), (1.7, 0), (5.2, 0)); add(ey + .4 * np.sin(2 * np.pi * 142 * t) * env((0, 0), (.6, 0), (.75, 1), (1.4, 0), (5.2, 0)), .16)
for a, b, lo, hi, g_ in ((1.8, 2.70, 90, 900, .55), (2.95, 3.95, 250, 2600, .26), (3.95, 4.10, 300, 3200, .34)):                      # the fist, the flight, the last dash
    u = np.clip((t - a) / (b - a), 0, 1); w = r.normal(size=N) * u ** 2.2 * (t < b) * (t > a); add(band(w, lo, hi), g_)
for a, g_ in ((2.72, .95), (4.12, 1.0)):                                     # silence for a breath, then the blow
    i0 = int((a - .05) * SR); i1 = int(a * SR); out[i0:i1] *= np.linspace(1, .05, i1 - i0)[:, None]; s = i1 - pk; j = max(0, -s); s = max(0, s); L = min(N - s, len(blow) - j); out[s:s + L] += blow[j:j + L] / np.abs(blow).max() * g_
    n = N - i1; q = np.zeros(n)
    for _ in range(60):                                                      # stones rain down
        b = int(r.uniform(.12, 1.0) * SR); m_ = int(r.uniform(.02, .10) * SR)
        if b + m_ < n: q[b:b + m_] += r.normal(size=m_) * np.exp(-np.arange(m_) / m_ * 5) * r.uniform(.1, 1)
    z = np.zeros(N); z[i1:] = q; add(band(z, 140, 1500), .22, .2)
out *= np.interp(t, [0, .05, 4.7, 5.2], [0, 1, 1, 0])[:, None]; out = np.tanh(out * 1.25); out *= .88 / np.abs(out).max(); print("rms", np.sqrt((out ** 2).mean()))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", "-", sys.argv[2]], input=out.astype(np.float32).tobytes())
