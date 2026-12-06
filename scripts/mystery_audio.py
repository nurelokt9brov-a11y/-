"""Music + sound effects for "10 Mysterious Disappearances" (long version), mixed under the narration.

usage: mystery_audio.py <vo_long.wav> <out.wav>
Times are seconds on the video timeline (see src/mystery/MysteryVideo.tsx; shots start 4 frames before each cut).
"""
import sys, wave
import numpy as np

SR = 48000
DUR = 3015 / 30
N = int(SR * DUR)
rng = np.random.default_rng(11)
music = np.zeros((N, 2))
sfx = np.zeros((N, 2))
CUTS = [0, 163, 273, 434, 562, 667, 830, 1058, 1213, 1283, 1583, 1856, 2098, 2346, 2531, 2601, 2890]
S = lambda i: max(0, CUTS[i] - 4) / 30  # shot start (s)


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


def fades(x, a=0.5, b=0.5):
    n = len(x)
    t = np.arange(n) / SR
    return x * np.minimum(1, t / a) * np.minimum(1, (n / SR - t) / b)


# ---------- music: dark pulse in D minor, 100 bpm ----------
bpm = 100
beat = 60 / bpm
D2 = 73.42
END_MUSIC = DUR - 1.5


def pad(d, freqs, bright=0.3):
    n = int(d * SR)
    t = np.arange(n) / SR
    s = np.zeros(n)
    for f in freqs:
        for det in (-0.15, 0.15):
            ph = rng.uniform(0, 6.28)
            s += sum(np.sin(2 * np.pi * (f + det) * h * t + ph * h) * (bright ** (h - 1)) / h for h in (1, 2, 3, 4))
    return fades(s / len(freqs), 1.5, 1.5)


chords = [[D2 * 2, D2 * 2 * 1.189, D2 * 3], [D2 * 2 * 1.335, D2 * 2 * 1.587, D2 * 4], [D2 * 2 * 1.122, D2 * 2 * 1.335, D2 * 2 * 1.682], [D2 * 2 * 0.944, D2 * 2 * 1.122, D2 * 2 * 1.414]]  # Dm Bb Gm A
bar = beat * 4
tt, k = 0.0, 0
while tt < END_MUSIC:
    add(music, pad(bar * 2 + 1.0, chords[k % 4]), tt, 0.05)
    tt += bar * 2
    k += 1


def pulse_note(f, d=0.22):
    n = int(d * SR)
    t = np.arange(n) / SR
    saw = 2 * ((f * t) % 1) - 1
    return band(saw, 40, 1400) * env(n, 0.003, 9)


def kick():
    n = int(0.35 * SR)
    t = np.arange(n) / SR
    return np.sin(2 * np.pi * (48 + 80 * np.exp(-t * 28)) * t) * env(n, 0.001, 9)


def hat():
    n = int(0.06 * SR)
    return band(rng.standard_normal(n), 6000, 14000) * env(n, 0.0005, 70)


roots = [D2, D2 * 1.26, D2 * 1.335 / 1.5 * 1.5 * 0.749, D2 * 1.122]
pc = {}
k = 0
tt = 2.6
while tt < END_MUSIC:
    root = [D2, D2 * 0.794 * 2, D2 * 0.749 * 2 / 1.0, D2 * 0.841 * 2][(int(tt / (bar * 2))) % 4] / (2 if k % 4 else 1)
    key = round(root, 1)
    pc.setdefault(key, pulse_note(root))
    add(music, pc[key], tt, 0.09 if k % 2 == 0 else 0.05)
    if k % 8 == 0:
        add(music, kick(), tt, 0.32)
    if k % 8 == 4 and tt > 4.5:
        add(music, kick(), tt, 0.18)
    if k % 2 == 1 and tt > 4.5:
        add(music, hat(), tt, 0.025, pan=0.3)
    k += 1
    tt += beat / 2

# ---------- ambience per scene ----------
def noise(d, lo, hi):
    return band(rng.standard_normal(int(d * SR)), lo, hi)


def waves(d, rate=0.18):
    n = int(d * SR)
    t = np.arange(n) / SR
    surf = np.clip(np.sin(2 * np.pi * rate * t + rng.uniform(0, 6)), 0, 1) ** 2
    return fades(noise(d, 200, 2500) * (0.25 + 0.75 * surf) + noise(d, 40, 200) * 0.5, 0.4, 0.4)


def wind(d, lo=180, hi=1100):
    n = int(d * SR)
    t = np.arange(n) / SR
    return fades(noise(d, lo, hi) * (0.55 + 0.45 * np.sin(2 * np.pi * 0.21 * t + 1)), 0.4, 0.4)


def rain(d):
    return fades(noise(d, 1500, 9000), 0.3, 0.3)


def thunder(d=3.2, near=True):
    n = int(d * SR)
    t = np.arange(n) / SR
    crack = noise(d, 800, 6000) * env(n, 0.001, 18) if near else 0
    rumble = noise(d, 25, 220) * (np.minimum(1, t / 0.08)) * np.exp(-t * 1.1) * (0.7 + 0.3 * np.sin(2 * np.pi * 3.1 * t))
    return crack * 0.6 + rumble


def engine(d, f=82, jet=False):
    n = int(d * SR)
    t = np.arange(n) / SR
    if jet:
        return fades(noise(d, 300, 5000) * 0.6 + noise(d, 60, 300) * 0.4, 0.6, 0.6)
    s = sum(np.sin(2 * np.pi * f * h * t + h) / h for h in (1, 2, 3, 4, 6)) * (0.8 + 0.2 * np.sin(2 * np.pi * 9 * t))
    return fades(s * 0.6 + noise(d, 100, 700) * 0.3, 0.5, 0.5)


def creak():
    n = int(0.6 * SR)
    t = np.arange(n) / SR
    f = 180 + 60 * np.sin(2 * np.pi * 2 * t)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * (np.sin(2 * np.pi * 40 * t) > 0) * np.sin(np.pi * t / t[-1]) * 0.7


def birds(d):
    out = np.zeros(int(d * SR))
    for at in np.arange(0.3, d - 0.5, 0.7):
        m = int(0.18 * SR)
        t = np.arange(m) / SR
        f0 = rng.uniform(2400, 4200)
        ch = np.sin(2 * np.pi * np.cumsum(f0 + 900 * np.sin(2 * np.pi * 22 * t)) / SR) * np.sin(np.pi * t / t[-1])
        i = int((at + rng.uniform(0, 0.3)) * SR)
        out[i:i + m] += ch[: len(out) - i] * rng.uniform(0.3, 1)
    return out


def ping(f=1320):
    n = int(1.2 * SR)
    t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 2 * t)) * env(n, 0.002, 4.5)


def whoosh(d=0.35, lo=300, hi=3000):
    n = int(d * SR)
    return noise(d, lo, hi) * np.sin(np.pi * np.arange(n) / n) ** 2


def hit():
    n = int(1.2 * SR)
    t = np.arange(n) / SR
    return (np.sin(2 * np.pi * (60 + 50 * np.exp(-t * 20)) * t) + noise(1.2, 2000, 8000) * env(n, 0.001, 30) * 0.4) * env(n, 0.001, 3.5)


def boom(d=3.0):
    n = int(d * SR)
    t = np.arange(n) / SR
    return (np.sin(2 * np.pi * (36 + 25 * np.exp(-t * 3)) * t) + noise(d, 25, 250) * 0.5) * env(n, 0.01, 1.3)


def shimmer(d):
    n = int(d * SR)
    t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * t + i) for i, f in enumerate((880, 1109, 1319, 1760)))
    return s * np.minimum(1, t / 0.6) * np.exp(-t * 0.9)


def fadeout_tone(d, f=220):
    n = int(d * SR)
    t = np.arange(n) / SR
    return np.sin(2 * np.pi * f * t * (1 - 0.15 * t / d)) * np.exp(-t * 2.2)


END = lambda i: (CUTS[i + 1] if i + 1 < len(CUTS) else 3015) / 30 + 0.15
sea = [0, 4, 5, 7, 9, 10, 12, 13, 14, 15, 16]
storm = [0, 7, 9, 10, 13, 14]
for i in sea:
    add(sfx, waves(END(i) - S(i), 0.12 + 0.03 * i), S(i), 0.09 if i in storm else 0.05, pan=rng.uniform(-0.3, 0.3))
for i in storm + [8]:
    add(sfx, wind(END(i) - S(i)), S(i), 0.06)
for i in (7, 8):
    add(sfx, rain(END(i) - S(i)), S(i), 0.035)
add(sfx, wind(END(3) - S(2), 120, 600), S(2), 0.04)              # Roanoke breeze
add(sfx, wind(END(6) - S(6), 300, 2200), S(6), 0.07)             # Arctic wind
add(sfx, birds(END(11) - S(11)), S(11), 0.02)                    # jungle
for at in (S(4) + 1.0, S(5) + 0.8, S(5) + 3.0):
    add(sfx, creak(), at, 0.05)                                  # ghost ship creaks

# thunder at the lightning strikes (shot-local frames)
for shot, fr in ((0, 8), (0, 62), (0, 110), (7, 20), (7, 96), (8, 30), (9, 70), (10, 100), (13, 40), (13, 150), (14, 38)):
    add(sfx, thunder(3.0), S(shot) + fr / 30 + 0.05, 0.22 if shot in (0, 14) else 0.16, pan=rng.uniform(-0.5, 0.5))

add(sfx, engine(5.0, 70), S(0) + 0.2, 0.025, pan=0.4)            # plane in the hook
add(sfx, engine(END(12) - S(12), 88), S(12), 0.05)               # Electra
add(sfx, engine(END(13) - S(13), 62), S(13), 0.07)               # five Avengers
add(sfx, engine(END(14) - S(14), 74)[: int(1.4 * SR)], S(14), 0.07)  # Mariner, cut by the flash
add(sfx, engine(5.0, 0, jet=True), S(15), 0.05)                  # jet at night
for k in range(4):                                               # radar pings, the last ones fading
    add(sfx, ping(1320), S(15) + 140 / 30 + k * 1.1, 0.06 * (1 if k < 2 else 0.5 / (k - 0.5)))
add(sfx, fadeout_tone(2.5, 1320), S(15) + 245 / 30, 0.025)

for c in CUTS[1:]:
    add(sfx, whoosh(), c / 30 - 0.18, 0.05)
for i in (2, 4, 6, 7, 9, 10, 11, 12, 13, 15):                    # case number badges
    add(sfx, hit(), CUTS[i] / 30 + 0.07, 0.11)
add(sfx, shimmer(2.5), S(3) + 100 / 30, 0.04)                    # CROATOAN glows
for at in (112, 124, 136):                                       # keepers fade
    add(sfx, shimmer(1.2) * 0.6, S(7) + at / 30, 0.03)
add(sfx, shimmer(2.0) * 0.5, S(8) + 0.3, 0.03)                   # the coat
add(sfx, boom(2.5), 27.4, 0.14)                                  # "The crew? Gone."
add(sfx, boom(2.5), 57.4, 0.12)                                  # "306"
add(sfx, boom(3.0), S(13) + 122 / 30, 0.16)                      # into the vortex
add(sfx, boom(2.5), S(14) + 38 / 30, 0.14)                       # rescue plane gone
add(sfx, boom(3.5), 94.9, 0.2)                                   # "...no answer"

# ---------- voice + ducking ----------
with wave.open(sys.argv[1]) as w:
    sr, ch = w.getframerate(), w.getnchannels()
    v = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
if ch == 2:
    v = v.reshape(-1, 2).mean(1)
if sr != SR:
    v = np.interp(np.arange(int(len(v) * SR / sr)) * sr / SR, np.arange(len(v)), v)
voice = np.zeros(N)
voice[: min(N, len(v))] = v[:N]
win = int(0.15 * SR)
e = np.convolve(np.abs(voice), np.ones(win) / win, "same")
duck = 1 - 0.5 * np.clip(e / (e.max() * 0.25 + 1e-9), 0, 1)
mix = music * duck[:, None] + sfx * (0.6 + 0.4 * duck[:, None]) + voice[:, None] * 0.9
t = np.arange(N) / SR
mix *= np.clip((DUR - t) / 0.6, 0, 1)[:, None]
mix /= np.abs(mix).max() / 0.89
with wave.open(sys.argv[2], "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((mix * 32767).astype("<i2").tobytes())
print("ok", round(DUR, 2))
