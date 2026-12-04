"""Music + sound effects for "10 Secrets of the Pyramids", mixed under the two narration parts.

usage: pyramid_audio.py <vo_part1.wav> <vo_part2.wav> <out.wav>
Part 2 starts at 36.3 s. All times are seconds on the video timeline (see src/pyramid/PyramidVideo.tsx).
"""
import sys, wave
import numpy as np

SR = 48000
DUR = 2325 / 30
N = int(SR * DUR)
rng = np.random.default_rng(7)
music = np.zeros((N, 2))
sfx = np.zeros((N, 2))


def add(buf, sig, at, gain=1.0, pan=0.0):
    i0 = int(at * SR)
    if i0 >= N or i0 < 0:
        return
    sig = sig[: N - i0]
    l, r = np.sqrt((1 - pan) / 2) * 1.41, np.sqrt((1 + pan) / 2) * 1.41
    buf[i0:i0 + len(sig), 0] += sig * gain * l
    buf[i0:i0 + len(sig), 1] += sig * gain * r


def band(x, lo, hi):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X[(f < lo) | (f > hi)] = 0
    y = np.fft.irfft(X, len(x))
    return y / (np.abs(y).max() + 1e-9)


def env(n, a=0.005, d=3.0):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t * d)


def pluck(freq, dur=0.45, bright=0.45):
    n = int(dur * SR)
    p = max(2, int(SR / freq))
    buf = rng.uniform(-1, 1, p)
    out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % p]
        buf[i % p] = bright * buf[i % p] + (1 - bright) * 0.5 * (buf[i % p] + buf[(i + 1) % p]) * 0.996
    return out * env(n, 0.002, 3)


def snare(d=0.18):
    n = int(d * SR)
    t = np.arange(n) / SR
    return (band(rng.standard_normal(n), 1500, 9000) * 0.8 + np.sin(2 * np.pi * 190 * t) * 0.4) * env(n, 0.001, 22)


def kick():
    n = int(0.25 * SR)
    t = np.arange(n) / SR
    return np.sin(2 * np.pi * (55 + 90 * np.exp(-t * 30)) * t) * env(n, 0.001, 12)


# ---------- music: mysterious Egyptian groove, Hijaz on D, 96 bpm ----------
bpm = 96
beat = 60 / bpm
D3 = 146.83
semis = [0, 1, 4, 5, 7, 8, 10, 12]  # D Eb F# G A Bb C D
note = lambda deg, octv=0: D3 * 2 ** ((semis[deg % 8] + 12 * (octv + deg // 8)) / 12)
mel = [0, 1, 2, 1, 3, 2, 1, 0, 4, 5, 4, 3, 2, 1, 2, 0, 7, 6, 5, 4, 5, 4, 3, 2, 3, 2, 1, 2, 1, 0, -1, 0]
cache = {}
END_MUSIC = DUR - 3.2


def frame_drum(low=True):
    n = int(0.4 * SR)
    t = np.arange(n) / SR
    if low:  # doum
        return np.sin(2 * np.pi * (70 + 40 * np.exp(-t * 25)) * t) * env(n, 0.002, 9)
    return band(rng.standard_normal(n), 1800, 7000) * env(n, 0.001, 35)  # tek


def drone(d, f0):
    n = int(d * SR)
    t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f0 * h * t + h) / h for h in (1, 2, 3, 4, 5))
    lfo = 0.75 + 0.25 * np.sin(2 * np.pi * 0.12 * t)
    return s * lfo * np.minimum(1, t / 2.0) * np.minimum(1, (d - t) / 2.0)


add(music, drone(END_MUSIC + 2, D3 / 2), 0, 0.05)
add(music, drone(END_MUSIC + 2, D3 * 0.75), 0, 0.025)  # A
pattern = "D..T.TD.D..T.T.."  # 16th grid, doum/tek
k = 0
tt = 1.2
while tt < END_MUSIC:
    if k % 2 == 0:
        deg = mel[(k // 2) % len(mel)]
        key = ("m", deg)
        cache.setdefault(key, pluck(note(deg, 1) if deg >= 0 else note(7, 0) / 2 * 2 ** (10 / 12), 0.5, 0.5))
        add(music, cache[key], tt, 0.13, pan=0.2 if (k // 2) % 2 else -0.2)
    if k % 8 == 0:
        cache.setdefault("b", pluck(D3 / 2, 0.9, 0.25))
        add(music, cache["b"], tt, 0.2)
    p = pattern[k % 16]
    if p == "D":
        add(music, frame_drum(True), tt, 0.3)
    elif p == "T":
        add(music, frame_drum(False), tt, 0.06, pan=0.3)
    k += 1
    tt += beat / 4

# ---------- ambience: desert wind (day scenes), crickets at night ----------
def wind(d, lo=150, hi=900):
    n = int(d * SR)
    x = band(rng.standard_normal(n), lo, hi)
    lfo = 0.6 + 0.4 * np.sin(np.arange(n) / SR * 2 * np.pi * 0.17)
    return x * lfo


add(sfx, wind(DUR), 0, 0.03)


def cricket():
    n = int(0.05 * SR)
    t = np.arange(n) / SR
    return np.sin(2 * np.pi * 4300 * t) * np.sin(np.pi * t / t[-1])


for at in np.arange(58.4, 64.1, 0.31):
    add(sfx, cricket(), at, 0.012, pan=rng.uniform(-0.7, 0.7))


# ---------- sound effects ----------
def whoosh(d=0.35, lo=300, hi=3000):
    n = int(d * SR)
    return band(rng.standard_normal(n), lo, hi) * np.sin(np.pi * np.arange(n) / n) ** 2


def ding(f=1568):
    n = int(1.0 * SR)
    t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.76 * t)) * env(n, 0.001, 3.5)


def boom(d=2.5):
    n = int(d * SR)
    t = np.arange(n) / SR
    return (np.sin(2 * np.pi * (40 + 30 * np.exp(-t * 4)) * t) + band(rng.standard_normal(n), 30, 300) * 0.5) * env(n, 0.01, 1.6)


def scrape(d):
    n = int(d * SR)
    t = np.arange(n) / SR
    return band(rng.standard_normal(n), 200, 1600) * (0.7 + 0.3 * np.sin(2 * np.pi * 3 * t)) * np.minimum(1, t / 0.3) * np.minimum(1, (d - t) / 0.3)


def tick():
    n = int(0.02 * SR)
    return band(rng.standard_normal(n), 3000, 9000) * env(n, 0.0005, 200)


def shimmer(d):
    n = int(d * SR)
    t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * t) for f in (1760, 2217, 2637, 3520))
    return s * np.minimum(1, t / 0.4) * np.exp(-t * 1.2)


def hum(d, f=110):
    n = int(d * SR)
    t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 1.5 * t)) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.8 * t)) * np.minimum(1, t / 0.8) * np.minimum(1, (d - t) / 0.8)


def water(d):
    n = int(d * SR)
    t = np.arange(n) / SR
    return band(rng.standard_normal(n), 300, 2500) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 0.7 * t))) * np.minimum(1, t / 0.5) * np.minimum(1, (d - t) / 0.5)


def scratch(d):
    n = int(d * SR)
    t = np.arange(n) / SR
    return band(rng.standard_normal(n), 2500, 8000) * (np.sin(2 * np.pi * 5 * t) > 0.2)


cuts = [160, 240, 428, 580, 660, 798, 950, 1089, 1318, 1544, 1752, 1924, 2209]
for c in cuts:
    add(sfx, whoosh(), c / 30 - 0.18, 0.05)
for c in (240, 428, 580, 798, 950, 1089, 1318, 1544, 1752, 1924):  # number badge pops
    add(sfx, ding(1318 if c < 1089 else 1568), c / 30 + 0.07, 0.07)

add(sfx, hum(5.3, 98), 0.0, 0.05)                          # hook: chambers glow
add(sfx, shimmer(2.5), 1.4, 0.04)                          # hidden room pulses
add(sfx, shimmer(3.0), 8.6, 0.05)                          # casing shines
add(sfx, whoosh(1.2, 100, 900), 16.0, 0.08)                # crane up
add(sfx, scrape(2.7), 19.5, 0.09)                          # sledge
add(sfx, whoosh(0.4, 600, 4000), 23.4, 0.05)               # cheer
add(sfx, scratch(2.0), 27.8, 0.03)                         # brush paint
for i, at in enumerate(np.arange(32.0, 35.3, 0.07)):       # counter
    add(sfx, tick(), at, 0.05 * (1 - i / 60) + 0.01)
add(sfx, scrape(6.0), 36.4, 0.09)                          # granite drag
add(sfx, boom(1.5), 39.1, 0.12)                            # "80 tons"
add(sfx, water(7.2), 43.9, 0.05)                           # Nile
add(sfx, scratch(3.5), 52.2, 0.025)                        # scribe writing
add(sfx, shimmer(3.5), 59.5, 0.05)                         # pole star
for at in np.arange(65.8, 70.2, 0.55):                     # muon scan sweep
    add(sfx, ding(2093) * 0.4, at, 0.025)
add(sfx, boom(3.0), 70.4, 0.2)                             # void found
add(sfx, hum(4.0, 73), 73.6, 0.06)                         # finale
add(sfx, boom(2.5), 75.3, 0.16)                            # "Yet."


# ---------- voice + ducking ----------
def load(path):
    with wave.open(path) as w:
        sr, ch = w.getframerate(), w.getnchannels()
        v = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    if ch == 2:
        v = v.reshape(-1, 2).mean(1)
    if sr != SR:
        v = np.interp(np.arange(int(len(v) * SR / sr)) * sr / SR, np.arange(len(v)), v)
    return v


voice = np.zeros(N)
for path, at in ((sys.argv[1], 0.0), (sys.argv[2], 36.3)):
    v = load(path)
    i0 = int(at * SR)
    voice[i0:i0 + len(v)] += v[: N - i0]
win = int(0.15 * SR)
e = np.convolve(np.abs(voice), np.ones(win) / win, "same")
duck = 1 - 0.5 * np.clip(e / (e.max() * 0.25 + 1e-9), 0, 1)
mix = music * duck[:, None] + sfx * (0.6 + 0.4 * duck[:, None]) + voice[:, None] * 0.9
t = np.arange(N) / SR
mix *= np.clip((DUR - t) / 0.6, 0, 1)[:, None]
mix /= np.abs(mix).max() / 0.89
with wave.open(sys.argv[3], "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((mix * 32767).astype("<i2").tobytes())
print("ok", round(DUR, 2))
