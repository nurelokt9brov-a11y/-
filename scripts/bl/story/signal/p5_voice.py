"""python3 p5_voice.py <scratch> <in.mp4 | -> <out> : lays the voices over the film. Every sentence is cut out of the recordings and stands at its own second of the picture;
the other sounds step back while somebody speaks. With '-' only the effects of the four sets are taken and a wav is written, to check the sound before the pictures are ready"""
import sys, subprocess, numpy as np
SR = 48000; SP, SRC, OUT = sys.argv[1:4]; VO = SP + "/vo2/"
# (recording, from, to, second of the film)
LINES = [
    ("alex_a", 0.00, 2.05, 1.00), ("alex_a", 2.20, 4.62, 3.30), ("alex_a", 4.80, 6.02, 6.10), ("alex_a", 6.18, 8.20, 7.60),
    ("old", 0.00, 1.40, 10.90),
    ("alex_a", 8.52, 10.36, 12.82), ("alex_a", 10.50, 14.45, 14.68), ("alex_a", 14.62, 16.30, 18.76), ("alex_a", 16.40, 18.14, 20.35), ("alex_a", 18.26, 20.12, 22.12),
    ("old", 1.62, 4.72, 24.60),
    ("alex_a", 20.22, 23.02, 28.30), ("alex_a", 23.20, 25.56, 31.20), ("alex_a", 25.76, 27.40, 33.80),
    ("mia", 0.00, 2.16, 36.40),
    ("alex_b", 0.00, 2.10, 39.50), ("alex_b", 2.28, 4.42, 41.80), ("alex_b", 4.60, 5.56, 44.10),
    ("alex_b", 5.74, 8.64, 45.60), ("alex_b", 8.88, 11.52, 49.70), ("alex_b", 11.70, 15.46, 52.80),
    ("alex_b", 15.62, 17.60, 56.95), ("alex_b", 17.76, 18.72, 60.15), ("alex_b", 18.76, 20.20, 62.02),
    ("alex_c", 0.00, 2.40, 63.45), ("alex_c", 2.56, 3.36, 65.76), ("alex_c", 3.48, 4.50, 66.98), ("alex_c", 4.68, 6.42, 70.55),
    ("mia", 2.36, 3.16, 72.54),
    ("alex_c", 6.42, 8.80, 73.95), ("alex_c", 9.02, 11.30, 76.40), ("alex_c", 11.30, 12.95, 79.10), ("alex_c", 12.95, 15.36, 80.85), ("alex_c", 15.52, 19.50, 83.55),
    ("alex_c", 19.68, 23.16, 87.70),
    ("old", 4.88, 6.62, 91.70), ("old", 6.72, 8.20, 93.75),
    ("alex_c", 23.32, 24.52, 95.35), ("alex_c", 24.64, 25.42, 97.00), ("alex_c", 25.42, 27.14, 98.20), ("alex_c", 27.40, 29.70, 100.40),
    ("mia", 3.38, 5.41, 105.10)]
AMP = {"alex_a": 1.0, "alex_b": 1.0, "alex_c": 1.0, "old": 1.12, "mia": .92}


def load(f, af="anull", ch=1): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-af", af, "-ac", str(ch), "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).astype(np.float64).reshape(-1, ch)


def smooth(x, k):
    """convolution through the spectrum, both ends held"""
    h = len(k) // 2; y = np.pad(x, h, "edge"); n = len(y) + len(k); return np.fft.irfft(np.fft.rfft(y, n) * np.fft.rfft(k, n), n)[2 * h:2 * h + len(x)]


def band(x, lo, hi):
    n = len(x); f = np.fft.rfftfreq(2 * n, 1 / SR); return np.fft.irfft(np.fft.rfft(x, 2 * n) / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4))[:n]


REC = {k: load(VO + k + ".mp3")[:, 0] for k in AMP}
# the stranger is old: three half-tones lower with the whole throat, at the same speed, and more chest
p = 2 ** (-3 / 12); REC["old"] = load(VO + "old.mp3", "aresample=48000,asetrate=%d,aresample=48000,atempo=%.6f,equalizer=f=140:t=q:w=.9:g=3,equalizer=f=3500:t=q:w=.8:g=-2" % (48000 * p, 1 / p))[:, 0]
for k, x in REC.items():
    e = np.sqrt(np.maximum(0, smooth(x ** 2, np.ones(4801) / 4801))); REC[k] = x / np.sqrt((x[e > .25 * e.max()] ** 2).mean()) * .115 * AMP[k]          # everybody equally loud while speaking
bg = load(SRC, ch=2) if SRC != "-" else np.concatenate([load("%s/%s.wav" % (SP, s), ch=2) for s in ("city", "out", "giant", "top")]); N = len(bg); vo = np.zeros(N); wet = np.zeros(N); talk = np.zeros(N); end = 0
for i, (k, a, b, at) in enumerate(LINES):
    x = REC[k][int(a * SR):int(b * SR)].copy(); f = int(.012 * SR); x[:f] *= np.linspace(0, 1, f); x[-f * 3:] *= np.linspace(1, 0, f * 3); shout = k == "mia" and a == 2.36
    loud = np.where(np.abs(x) > .02)[0]; s0, s1 = at + loud[0] / SR, at + loud[-1] / SR
    if s0 < end + .05: print("TOO CLOSE", i, k, a, "at %.2f, the one before ends %.2f" % (s0, end))
    end = s1; print("%6.2f - %6.2f  %s %.2f" % (s0, s1, k, a)); j = int(at * SR)
    if shout: x = np.tanh(x * 2.4) * .62
    x = x[:max(0, N - j)]; vo[j:j + len(x)] += x; wet[j:j + len(x)] += x * (1.6 if shout else .34 if k == "old" else .30 if k == "mia" and a > 3 else .05); talk[int(s0 * SR):int(s1 * SR)] = 1
rng = np.random.default_rng(3); n = int(2.4 * SR); u = np.arange(n) / SR; ir = rng.normal(size=(n, 2)) * (np.exp(-u * 3.2) * np.minimum(1, u / .02))[:, None]; hall = np.stack([band(np.fft.irfft(np.fft.rfft(wet, N + n) * np.fft.rfft(ir[:, c], N + n))[:N], 180, 5200) for c in (0, 1)], 1); hall *= .20 * np.sqrt((wet ** 2).sum() / max(1e-9, (hall ** 2).mean(1).sum())) * 2
H = lambda q: np.hanning(2 * q + 1) / np.hanning(2 * q + 1).sum(); d = np.clip(smooth(talk, H(int(.16 * SR))), 0, 1)
lv = np.sqrt(np.maximum(0, smooth((bg ** 2).mean(1), np.ones(9601) / 9601))); want = .115 * 10 ** (-13 / 20); cut = np.minimum(1, want / np.maximum(lv, 1e-6)); cut = np.maximum(cut, 10 ** (-15 / 20))                 # never nearer than 13 dB to the voice, and never pushed down more than 15
cut = smooth(cut, H(int(.10 * SR))); bg = bg * (1 - d + d * cut)[:, None]
o = bg + vo[:, None] * 1.0 + hall; wav = SP + "/voiced.f32"; o.astype(np.float32).tofile(wav)
raw = ["-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", wav]; m = subprocess.run(["ffmpeg", "-hide_banner", *raw, "-af", "ebur128", "-f", "null", "-"], capture_output=True).stderr.decode(); g = -14 - float(m.rsplit("I:", 1)[1].split()[0]); af = "volume=%.2fdB,alimiter=limit=.87:level=0" % g
for t0 in np.arange(0, N / SR, 10): i, j = int(t0 * SR), min(N, int((t0 + 10) * SR)); tk = talk[i:j] > 0; print("%3d s  voice %5.1f dB  rest under it %5.1f dB" % (t0, 10 * np.log10((vo[i:j][tk] ** 2).mean() + 1e-9), 10 * np.log10((bg[i:j][tk] ** 2).mean() + 1e-9))) if tk.any() else None
if SRC == "-": subprocess.run(["ffmpeg", "-v", "error", "-y", *raw, "-af", af, OUT], check=True)
else: subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, *raw, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", af, "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", OUT], check=True)
print("DONE %.2f s, gain %.1f dB" % (N / SR, g))
