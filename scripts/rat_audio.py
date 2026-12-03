"""Music bed + sound effects for the Rat Effect short, mixed under the narration.

usage: rat_audio.py <voice.wav> <out.wav>
All times are in seconds on the video timeline (30 fps, see src/rat/RatVideo.tsx).
"""
import sys, wave
import numpy as np

SR = 48000
DUR = 1815 / 30
# SFX below were spotted on the first cut; remap them onto the current cut points
OLD = [0, 5.2, 8.1, 11.3, 14.0, 17.5, 23.2, 28.3, 33.9, 36.1, 39.2, 42.1, 48.1, 52.8, 57.7]
NEW = [x / 30 for x in [0, 162, 231, 323, 398, 498, 683, 860, 997, 1082, 1173, 1302, 1485, 1629, 1800]]
M = lambda x: float(np.interp(x, OLD, NEW))
N = int(SR * DUR)
t = np.arange(N) / SR
rng = np.random.default_rng(11)
mix = np.zeros((N, 2))


def add(sig, at, gain=1.0, pan=0.0, raw=False):
    i0 = int((at if raw else M(at)) * SR)
    if i0 >= N:
        return
    sig = sig[: N - i0]
    l, r = np.sqrt((1 - pan) / 2), np.sqrt((1 + pan) / 2)
    mix[i0:i0 + len(sig), 0] += sig * gain * l * 1.41
    mix[i0:i0 + len(sig), 1] += sig * gain * r * 1.41


def band(x, lo, hi):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X[(f < lo) | (f > hi)] = 0
    y = np.fft.irfft(X, len(x))
    return y / (np.abs(y).max() + 1e-9)


def pluck(freq, dur=0.5, bright=0.5):
    """Karplus-Strong plucked string."""
    n = int(dur * SR)
    p = max(2, int(SR / freq))
    buf = rng.uniform(-1, 1, p)
    out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % p]
        buf[i % p] = bright * buf[i % p] + (1 - bright) * 0.5 * (buf[i % p] + buf[(i + 1) % p]) * 0.996
    return out * np.exp(-np.arange(n) / SR * 3)


# ---- music: playful minor-key pizzicato, 112 bpm, stops for the ending ----
bpm = 112
beat = 60 / bpm
notes = {"A3": 220.0, "C4": 261.6, "D4": 293.7, "E4": 329.6, "G4": 392.0, "A4": 440.0, "B3": 246.9, "F3": 174.6, "E3": 164.8, "A2": 110.0, "D3": 146.8, "G3": 196.0}
melody = ["A3", "C4", "E4", "C4", "D4", "F3", "A3", "D4", "E4", "G4", "E4", "C4", "B3", "E3", "G3", "B3"]
bass = ["A2", "A2", "D3", "D3", "E3", "E3", "E3", "E3"]
cache = {}
k = 0
tt = 0.3
while tt < M(52.4):
    m = melody[k % len(melody)]
    if m not in cache:
        cache[m] = pluck(notes[m], 0.45, 0.4)
    add(cache[m], tt, 0.16, pan=-0.3 if k % 2 else 0.3, raw=True)
    if k % 2 == 0:
        b = bass[(k // 2) % len(bass)]
        key = "b" + b
        if key not in cache:
            cache[key] = pluck(notes[b], 0.8, 0.2)
        add(cache[key], tt, 0.22, raw=True)
    # soft shaker on off-beats
    if k % 2 == 1:
        add(band(rng.standard_normal(int(0.05 * SR)), 4000, 9000) * np.exp(-np.arange(int(0.05 * SR)) / SR * 80), tt, 0.03, raw=True)
    k += 1
    tt += beat / 2

# ending: descending "womp womp"
for i, (f0, at) in enumerate([(233, 53.4), (220, 54.1), (207, 54.8), (196, 55.6)]):
    n = int((1.2 if i == 3 else 0.6) * SR)
    tt_ = np.arange(n) / SR
    vib = 1 + (0.012 * np.sin(2 * np.pi * 5.5 * tt_) if i == 3 else 0)
    f = f0 * vib * (1 - (0.04 * tt_ if i == 3 else 0))
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.3 * np.sin(3 * ph)) * np.minimum(1, tt_ / 0.03) * np.exp(-tt_ * (1.5 if i == 3 else 3))
    add(s, at, 0.12)

# ---- sound effects ----
def whoosh(d=0.35):
    n = int(d * SR)
    x = band(rng.standard_normal(n), 300, 3000)
    e = np.sin(np.pi * np.arange(n) / n) ** 2
    return x * e


def squeak(f0=2600, d=0.12):
    n = int(d * SR)
    tt_ = np.arange(n) / SR
    f = f0 * (1 + 0.35 * np.sin(np.pi * tt_ / d))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt_ / d) ** 0.5


def ding(f=1568):
    n = int(1.2 * SR)
    tt_ = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * tt_) + 0.4 * np.sin(2 * np.pi * f * 2.76 * tt_)) * np.exp(-tt_ * 3)


def clank():
    n = int(0.25 * SR)
    tt_ = np.arange(n) / SR
    return (band(rng.standard_normal(n), 800, 6000) * 0.6 + np.sin(2 * np.pi * 420 * tt_)) * np.exp(-tt_ * 25)


def thump():
    n = int(0.2 * SR)
    tt_ = np.arange(n) / SR
    return np.sin(2 * np.pi * 80 * tt_ * (1 - tt_)) * np.exp(-tt_ * 22)


def snip():
    n = int(0.08 * SR)
    tt_ = np.arange(n) / SR
    return band(rng.standard_normal(n), 2500, 9000) * np.exp(-tt_ * 70)


cuts = [5.2, 8.1, 11.3, 14.0, 17.5, 23.2, 28.3, 33.9, 36.1, 39.2, 42.1, 48.1, 52.8]
for c in cuts:
    add(whoosh(), c - 0.18, 0.05)

for i, at in enumerate(np.arange(11.5, 13.9, 0.27)):
    add(squeak(2300 + rng.uniform(-400, 600)), at + rng.uniform(0, 0.1), 0.06, pan=rng.uniform(-0.7, 0.7))
add(clank(), 15.0, 0.25)
add(squeak(2800, 0.2), 15.25, 0.12)
add(squeak(3000, 0.15), 15.5, 0.1)
add(ding(), 24.07, 0.18)
add(ding(2093) * 0.6, 26.62, 0.2)  # coin
add(thump(), 30.3, 0.35)
for at in np.arange(34.0, 36.0, 0.11):  # tails dropping
    add(thump() * 0.5, at + rng.uniform(0, 0.05), 0.08)
for at in np.arange(39.3, 42.0, 0.3):
    add(squeak(2500 + rng.uniform(-300, 500)), at, 0.06, pan=rng.uniform(-0.6, 0.6))
add(snip(), 44.07, 0.35)
add(squeak(3200, 0.18), 44.12, 0.12)
add(whoosh(0.3), 45.27, 0.12)
for i in range(7):
    add(squeak(3600 + i * 120, 0.08), 46.4 + i * 0.13, 0.07, pan=-0.6 + i * 0.2)
for at in np.arange(51.5, 52.8, 0.12):
    add(squeak(2400 + rng.uniform(-400, 800), 0.1), at, 0.06, pan=rng.uniform(-0.8, 0.8))

# ---- voice + ducking ----
with wave.open(sys.argv[1]) as w:
    sr = w.getframerate()
    ch = w.getnchannels()
    v = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    if ch == 2:
        v = v.reshape(-1, 2).mean(1)
if sr != SR:
    idx = np.arange(int(len(v) * SR / sr)) * sr / SR
    v = np.interp(idx, np.arange(len(v)), v)
voice = np.zeros(N)
voice[: min(N, len(v))] = v[:N]
env = np.convolve(np.abs(voice), np.ones(int(0.15 * SR)) / int(0.15 * SR), "same")
duck = 1 - 0.45 * np.clip(env / (env.max() * 0.25 + 1e-9), 0, 1)
mix *= duck[:, None]
mix += voice[:, None] * 0.9
fade = np.clip((DUR - t) / 0.6, 0, 1)
mix *= fade[:, None]
mix /= np.abs(mix).max() / 0.89
with wave.open(sys.argv[2], "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((mix * 32767).astype("<i2").tobytes())
print("ok", round(DUR, 2))
