"""Music + sound effects for "The Ghost Army", mixed under the two narration parts.

usage: ghost_audio.py <vo_part1.wav> <vo_part2.wav> <out.wav>
Part 2 starts at 30.2 s. All times are seconds on the video timeline (see src/ghost/GhostVideo.tsx).
"""
import sys, wave
import numpy as np

SR = 48000
DUR = 2013 / 30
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


# ---------- music: jaunty march, 116 bpm, C major / A minor ----------
bpm = 116
beat = 60 / bpm
H = {"C3": 130.8, "D3": 146.8, "E3": 164.8, "F3": 174.6, "G3": 196.0, "A3": 220.0, "B3": 246.9,
     "C4": 261.6, "D4": 293.7, "E4": 329.6, "F4": 349.2, "G4": 392.0, "A4": 440.0, "G2": 98.0, "C2": 65.4, "F2": 87.3, "A2": 110.0}
mel = ["C4", "E4", "G4", "E4", "F4", "A4", "G4", "E4", "D4", "F4", "E4", "C4", "D4", "G3", "B3", "D4",
       "A3", "C4", "E4", "C4", "D4", "F4", "E4", "C4", "B3", "D4", "G4", "F4", "E4", "C4", "G3", "C4"]
bass = ["C3", "G2", "F2", "C3", "G2", "G2", "C3", "C3", "A2", "A2", "F2", "F2", "G2", "G2", "C3", "C3"]
cache = {}
END_MUSIC = 63.4
k = 0
tt = 0.15
while tt < END_MUSIC:
    m = mel[k % len(mel)]
    cache.setdefault(m, pluck(H[m], 0.42, 0.42))
    add(music, cache[m], tt, 0.15, pan=0.25 if k % 2 else -0.25)
    if k % 2 == 0:
        b = bass[(k // 2) % len(bass)]
        cache.setdefault("b" + b, pluck(H[b], 0.7, 0.2))
        add(music, cache["b" + b], tt, 0.24)
    # march drums: kick on 1 and 3, snare on 2 and 4, little roll every 4 bars
    beat_i = k // 2
    if k % 2 == 0:
        if beat_i % 2 == 0:
            add(music, kick(), tt, 0.28)
        else:
            add(music, snare(), tt, 0.10)
    if beat_i % 16 == 15 and k % 2 == 1:
        for j in range(4):
            add(music, snare(0.08), tt + j * beat / 8, 0.05)
    k += 1
    tt += beat / 2

# final sting after the deflate gag: tuba-ish "bwamp" + snare
def brass(f0, d, bend=0.0):
    n = int(d * SR)
    t = np.arange(n) / SR
    f = f0 * (1 + bend * t / d)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) + 0.6 * np.sin(2 * ph) + 0.35 * np.sin(3 * ph) + 0.2 * np.sin(4 * ph)) * np.minimum(1, t / 0.03) * np.exp(-t * 2.2)

add(music, brass(98, 0.5), 65.75, 0.16)
add(music, brass(65.4, 1.1, -0.06), 66.2, 0.2)

# ---------- ambience ----------
def wind(d, lo=150, hi=900):
    n = int(d * SR)
    x = band(rng.standard_normal(n), lo, hi)
    lfo = 0.6 + 0.4 * np.sin(np.arange(n) / SR * 2 * np.pi * 0.17)
    return x * lfo


def bird(f0=3200):
    n = int(0.16 * SR)
    t = np.arange(n) / SR
    f = f0 * (1 + 0.3 * np.sin(2 * np.pi * 18 * t))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / t[-1]) ** 2


outdoor = [(0, 24.35), (30.05, 41.95), (44.0, 51.05), (62.35, DUR)]
for a, b in outdoor:
    add(sfx, wind(b - a), a, 0.025)
    for at in np.arange(a + 0.6, b - 0.5, 1.7):
        if at < 51:
            add(sfx, bird(2800 + rng.uniform(0, 1400)), at + rng.uniform(0, 0.8), 0.018, pan=rng.uniform(-0.8, 0.8))


# ---------- sound effects ----------
def whoosh(d=0.35, lo=300, hi=3000):
    n = int(d * SR)
    return band(rng.standard_normal(n), lo, hi) * np.sin(np.pi * np.arange(n) / n) ** 2


def bell():
    n = int(0.9 * SR)
    t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 2350 * t) + 0.5 * np.sin(2 * np.pi * 3110 * t) + 0.3 * np.sin(2 * np.pi * 5200 * t)) * env(n, 0.001, 5)


def squeal(f0, f1, d):
    n = int(d * SR)
    t = np.arange(n) / SR
    f = f0 + (f1 - f0) * t / d
    s = np.sin(2 * np.pi * np.cumsum(f * (1 + 0.04 * np.sin(2 * np.pi * 23 * t))) / SR)
    return s * np.minimum(1, t / 0.02) * np.minimum(1, (d - t) / 0.08)


def boing():
    n = int(0.7 * SR)
    t = np.arange(n) / SR
    f = 140 * (1 + 0.6 * np.exp(-t * 6) * np.sin(2 * np.pi * 9 * t))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.003, 4.5)


def hiss(d):
    n = int(d * SR)
    return band(rng.standard_normal(n), 3000, 11000) * np.minimum(1, np.arange(n) / SR / 0.05) * np.minimum(1, (n - np.arange(n)) / SR / 0.2)


def rumble(d):
    n = int(d * SR)
    t = np.arange(n) / SR
    eng = np.sin(2 * np.pi * 48 * t) * 0.5 + np.sin(2 * np.pi * 97 * t + np.sin(2 * np.pi * 7 * t)) * 0.3
    return (band(rng.standard_normal(n), 40, 420) * 0.7 + eng * 0.5) * np.minimum(1, t / 0.4) * np.minimum(1, (d - t) / 0.5)


def beep(d=0.09, f=780):
    n = int(d * SR)
    t = np.arange(n) / SR
    return np.sin(2 * np.pi * f * t) * np.minimum(1, t / 0.004) * np.minimum(1, (d - t) / 0.004)


def thud():
    n = int(0.35 * SR)
    t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 70 * t) + band(rng.standard_normal(n), 200, 2000) * 0.4) * env(n, 0.001, 14)


def ding(f=1568):
    n = int(1.0 * SR)
    t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.76 * t)) * env(n, 0.001, 3.5)


cuts = [138, 228, 366, 519, 630, 730, 901, 1018, 1099, 1258, 1320, 1407, 1474, 1531, 1665, 1767, 1870]
for c in cuts:
    add(sfx, whoosh(), c / 30 - 0.18, 0.045)

add(sfx, whoosh(0.5, 150, 1200), 0.25, 0.12)            # tank swung overhead
add(sfx, thud(), 1.05, 0.25)
add(sfx, bell(), 8.0, 0.12, pan=-0.3)                     # bicycle bell
add(sfx, bell(), 8.35, 0.1, pan=-0.3)
add(sfx, squeal(2600, 2300, 0.45) * 0.5, 9.6, 0.06)       # brakes
add(sfx, whoosh(0.5, 150, 1200), 12.6, 0.1)              # tank lifted
add(sfx, boing(), 21.55, 0.3)                             # poke
add(sfx, hiss(2.0), 22.35, 0.07, pan=-0.4)               # valve
for i, at in enumerate(np.arange(34.1, 36.6, 0.7)):      # foot pump
    add(sfx, squeal(900, 600, 0.12) * 0.5, at, 0.06, pan=0.3)
    add(sfx, hiss(0.3), at + 0.05, 0.03, pan=-0.2)
add(sfx, rumble(5.2), 36.75, 0.22)                        # loudspeakers: army noises
for at in np.arange(37.2, 41.6, 0.9):
    add(sfx, thud() * 0.5, at, 0.08)
morse = ".-. .- -.. .. --- / ... .- -.-- ..."            # radio: fake traffic
at = 42.1
for ch in morse:
    if ch == ".":
        add(sfx, beep(0.07), at, 0.05); at += 0.12
    elif ch == "-":
        add(sfx, beep(0.2), at, 0.05); at += 0.25
    else:
        at += 0.15
    if at > 43.9:
        break
add(sfx, ding(), 44.45, 0.12)                             # patch reveal
add(sfx, whoosh(0.6, 200, 2500), 49.0, 0.1)               # binocular zoom
add(sfx, hiss(1.2) * 0.6, 51.3, 0.05)                     # flares
add(sfx, rumble(4.0), 51.4, 0.12)
for at in (55.65, 56.5, 57.5):                            # map arrows
    add(sfx, whoosh(0.3, 800, 5000), at, 0.06)
add(sfx, thud(), 59.85, 0.4)                              # TOP SECRET stamp
# finale: the tank deflates with a long falling squeal
add(sfx, squeal(620, 160, 2.3) * 0.6 + hiss(2.3) * 0.3, 63.4, 0.11, pan=-0.3)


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
for path, at in ((sys.argv[1], 0.0), (sys.argv[2], 30.2)):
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
