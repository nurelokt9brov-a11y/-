"""Music + sound effects for "What Happens If You Escape the World's Most Secure Prison?" (60 fps).

usage: prison_audio.py <vo_trim.wav> <out.wav>
"""
import sys, wave
import numpy as np

SR = 48000
DUR = 3468 / 60
N = int(SR * DUR)
rng = np.random.default_rng(7)
music = np.zeros((N, 2))
sfx = np.zeros((N, 2))
CUTS = [0, 228, 318, 435, 576, 675, 777, 903, 1014, 1284, 1449, 1677, 1830, 1917, 2019, 2082, 2208, 2340, 2541, 2718, 2811, 2931, 3156, 3324]
S = lambda i: max(0, CUTS[i] - 4) / 60
END = lambda i: (CUTS[i + 1] if i + 1 < len(CUTS) else 3468) / 60 + 0.1
L = lambda i, fr: S(i) + fr / 60  # shot-local frame -> seconds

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


def pad(d, freqs, bright=0.3):
    n = int(d * SR)
    t = np.arange(n) / SR
    s = np.zeros(n)
    for f in freqs:
        for det in (-0.15, 0.15):
            ph = rng.uniform(0, 6.28)
            s += sum(np.sin(2 * np.pi * (f + det) * h * t + ph * h) * (bright ** (h - 1)) / h for h in (1, 2, 3, 4))
    return fades(s / len(freqs), min(1.5, d / 4), min(1.5, d / 4))


def kick():
    n = int(0.35 * SR)
    t = np.arange(n) / SR
    return np.sin(2 * np.pi * (48 + 80 * np.exp(-t * 28)) * t) * env(n, 0.001, 9)


def hat():
    n = int(0.06 * SR)
    return band(rng.standard_normal(n), 6000, 14000) * env(n, 0.0005, 70)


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



def pluck(f, d=0.35, bright=6):
    n = int(d * SR)
    t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * h * t) * np.exp(-t * bright * h) / h for h in (1, 2, 3, 4))
    return s * env(n, 0.002, 5)


def clunk():
    n = int(0.7 * SR)
    t = np.arange(n) / SR
    return (np.sin(2 * np.pi * (90 + 120 * np.exp(-t * 30)) * t) * env(n, 0.001, 7) + noise(0.7, 1500, 7000) * env(n, 0.0005, 45) * 0.6 + np.sin(2 * np.pi * 1700 * t) * env(n, 0.001, 18) * 0.15)


def tick():
    n = int(0.03 * SR)
    return band(rng.standard_normal(n), 2500, 9000) * env(n, 0.0003, 160)


def shutter():
    n = int(0.25 * SR)
    a = band(rng.standard_normal(n), 1500, 9000) * env(n, 0.0005, 60)
    b = np.roll(a, int(0.07 * SR)) * 0.7
    return a + b


def splash(d=1.6):
    n = int(d * SR)
    return noise(d, 300, 7000) * env(n, 0.003, 3.2) + noise(d, 40, 300) * env(n, 0.002, 5) * 0.8


def scrape(d, rate=1.75):
    n = int(d * SR)
    t = np.arange(n) / SR
    return noise(d, 1800, 6500) * np.clip(np.sin(2 * np.pi * rate * t), 0, 1) ** 1.5


def snore(d):
    n = int(d * SR)
    t = np.arange(n) / SR
    cyc = np.clip(np.sin(2 * np.pi * 0.45 * t), 0, 1) ** 2
    saw = 2 * ((38 * t) % 1) - 1
    return band(saw + noise(d, 80, 600) * 0.6, 50, 900) * cyc


def scratch():
    n = int(0.55 * SR)
    t = np.arange(n) / SR
    f = 300 + 900 * np.abs(np.sin(2 * np.pi * 3.5 * t))
    return band(np.sin(2 * np.pi * np.cumsum(f) / SR) + noise(0.55, 500, 4000) * 0.8, 200, 5000) * env(n, 0.002, 3)


def murmur(d):
    return fades(noise(d, 250, 1800) * 0.7 + noise(d, 100, 300) * 0.3, 0.3, 0.3)


def pop():
    n = int(0.25 * SR)
    t = np.arange(n) / SR
    return np.sin(2 * np.pi * np.cumsum(500 + 900 * np.exp(-t * 25)) / SR) * env(n, 0.001, 18)


def thump():
    n = int(0.3 * SR)
    t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 110 * t) + noise(0.3, 400, 2500) * 0.4) * env(n, 0.001, 22)


# ---------- music: sneaky pizzicato heist in C minor, 112 bpm ----------
bpm = 112
beat = 60 / bpm
C2 = 65.41
TWIST = 46.80   # "Tomorrow" — the music stops dead
line = [1, 1.189, 1.335, 1.498, 1.587, 1.498, 1.335, 1.189]  # C Eb F G Ab G F Eb
pad_ch = [[C2 * 2, C2 * 2 * 1.189, C2 * 3], [C2 * 2 * 1.335, C2 * 2 * 1.587, C2 * 4], [C2 * 2 * 1.587, C2 * 4, C2 * 2 * 2.378], [C2 * 2 * 1.498, C2 * 2 * 1.888, C2 * 2 * 2.245]]
tt, k = 0.0, 0
while tt < TWIST - 0.3:
    bar_i = int(tt / (beat * 4))
    root = [1, 1.335, 1.587, 1.498][bar_i % 4]
    f = C2 * root * line[k % 8] / line[0] * (1 if k % 2 == 0 else 2)
    add(music, pluck(f, 0.3), tt, 0.16 if tt > 3.6 else 0.08)
    if k % 4 == 0 and tt > 3.6:
        add(music, kick(), tt, 0.22)
    if k % 2 == 1 and tt > 3.6:
        add(music, hat(), tt, 0.03, pan=0.3)
    if k % 8 == 0:
        add(music, pad(beat * 4 + 0.6, pad_ch[bar_i % 4]), tt, 0.035)
    k += 1
    tt += beat / 2
# twist: low drone under the bad news
add(music, pad(5.6, [C2, C2 * 1.06, C2 * 1.5], 0.5), 48.6, 0.06)
# ending: light, cheeky major plucks
tt, k = 52.65, 0
melody = [1, 1.26, 1.498, 2, 1.498, 1.26, 1.335, 1.498]
while tt < DUR - 0.8:
    add(music, pluck(C2 * 4 * melody[k % 8], 0.35, 4), tt, 0.1)
    if k % 2 == 0:
        add(music, pluck(C2 * [1, 1.335, 1.498, 1][(k // 4) % 4], 0.4), tt, 0.14)
    if k % 4 == 0:
        add(music, kick(), tt, 0.15)
    k += 1
    tt += beat / 2

# ---------- sfx ----------
# 1 hook: storm
add(sfx, rain(END(0)), 0, 0.06)
add(sfx, waves(END(0), 0.15), 0, 0.08)
add(sfx, wind(END(0)), 0, 0.05)
for fr in (14, 150):
    add(sfx, thunder(3.0), L(0, fr) + 0.04, 0.22, pan=rng.uniform(-0.4, 0.4))
# cell hum
for i in (1, 7, 10):
    n = int((END(i) - S(i)) * SR); t = np.arange(n) / SR
    add(sfx, fades(np.sin(2 * np.pi * 100 * t) * 0.5 + np.sin(2 * np.pi * 200 * t) * 0.2, 0.2, 0.2), S(i), 0.012)
# 3 mugshot flashes
for fr in (8, 56):
    add(sfx, shutter(), L(2, fr), 0.12)
# 5/6 counters tick up
for i, a, b in ((4, 10, 55), (5, 14, 64)):
    for x in np.arange(L(i, a), L(i, b), 0.045):
        add(sfx, tick(), x, 0.05)
    add(sfx, hit(), L(i, b), 0.08)
for x in np.arange(S(4) + 0.1, END(4), 0.42):  # marching boots
    add(sfx, thump(), x, 0.05, pan=rng.uniform(-0.3, 0.3))
for x in (0.3, 0.9):  # monitor beeps
    add(sfx, ping(1800) * 0.5, S(5) + x, 0.02)
# 7 triple lock
for fr in (66, 80, 94):
    add(sfx, clunk(), L(6, fr), 0.22)
for x in np.arange(S(6) + 0.4, END(6), 0.6):
    add(sfx, ping(990)[: int(0.25 * SR)], x, 0.02)
# 9 spoon scraping, ruler pop
add(sfx, scrape(END(8) - S(8)), S(8), 0.06)
add(sfx, pop(), L(8, 172), 0.08)
# 10 yard: footsteps + trickle
for x in np.arange(S(9) + 0.2, END(9), 0.33):
    add(sfx, thump() * 0.5, x, 0.04)
add(sfx, noise(END(9) - S(9), 3000, 9000) * 0.3, S(9), 0.02)
add(sfx, birds(END(9) - S(9)), S(9), 0.015)
# 11 dummy items
for fr in (92, 138, 194):
    add(sfx, pop(), L(10, fr), 0.09)
add(sfx, whoosh(0.4, 600, 5000), L(10, 202), 0.06)
# 12 three years later -> wall breaks
add(sfx, hit(), L(11, 2), 0.1)
add(sfx, scrape(1.6, 2.2), S(11) + 0.2, 0.05)
add(sfx, boom(2.5), L(11, 106), 0.22)
add(sfx, noise(1.4, 400, 6000) * env(int(1.4 * SR), 0.002, 3), L(11, 106), 0.12)
# 13 vent crawling
for x in np.arange(S(12) + 0.1, END(12), 0.22):
    add(sfx, thump() * 0.7, x, 0.05)
# 14 snoring guard + tiptoes
add(sfx, snore(END(13) - S(13)), S(13), 0.06)
for x in np.arange(S(13) + 0.2, END(13), 0.4):
    add(sfx, tick() * 2, x, 0.03)
# 15 fence rattle in the rain
add(sfx, rain(END(14) - S(14)), S(14), 0.05)
for x in np.arange(S(14), END(14), 0.18):
    add(sfx, noise(0.12, 2000, 8000) * env(int(0.12 * SR), 0.001, 30), x, 0.05)
# 16 dive
add(sfx, waves(END(15) - S(15), 0.2), S(15), 0.07)
add(sfx, rain(END(15) - S(15)), S(15), 0.04)
add(sfx, whoosh(0.6, 300, 4000), L(15, 34), 0.1)
add(sfx, splash(), L(15, 72), 0.25)
# 17 swimming in black water
add(sfx, waves(END(16) - S(16), 0.18), S(16), 0.08)
for x in np.arange(S(16) + 0.1, END(16), 0.63):
    add(sfx, splash(0.4), x, 0.05, pan=rng.uniform(-0.2, 0.2))
add(sfx, pop(), L(16, 6), 0.06)
# 18 sunrise shore
add(sfx, waves(END(17) - S(17), 0.1), S(17), 0.05)
add(sfx, birds(END(17) - S(17)), S(17), 0.02)
add(sfx, shimmer(2.5), L(17, 158), 0.05)
# 19 cafe
add(sfx, murmur(END(18) - S(18)), S(18), 0.025)
add(sfx, ping(2600) * 0.4, L(18, 70), 0.03)
add(sfx, noise(0.5, 1500, 8000) * env(int(0.5 * SR), 0.01, 6), L(18, 106), 0.05)
# 20 date: marker squeak
add(sfx, scratch() * 0.3, L(19, 40), 0.04)
# 21 twist: record scratch, music already stopped
add(sfx, scratch(), TWIST - 0.05, 0.12)
add(sfx, hit(), L(20, 62), 0.09)
# 22 gavel + stamp
add(sfx, clunk(), L(21, 82), 0.2)
add(sfx, boom(2.0), L(21, 107), 0.2)
add(sfx, clunk(), L(21, 107), 0.15)
# 23/24 sea
add(sfx, waves(END(23) - S(22), 0.12), S(22), 0.05)
for x in np.arange(S(23) + 0.1, END(23) - 0.5, 0.63):
    add(sfx, splash(0.4), x, 0.04)
for c in CUTS[1:]:
    add(sfx, whoosh(0.3), c / 60 - 0.15, 0.04)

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
