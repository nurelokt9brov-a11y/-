"""Music + sound effects for "What Was Life Really Like 500 Years Ago?" (60 fps).

usage: prison_audio.py <vo_trim.wav> <out.wav>
"""
import sys, wave
import numpy as np

SR = 48000
DUR = 3636 / 60
N = int(SR * DUR)
rng = np.random.default_rng(7)
music = np.zeros((N, 2))
sfx = np.zeros((N, 2))
CUTS = [0, 213, 396, 525, 627, 744, 981, 1077, 1257, 1371, 1542, 1638, 1785, 1848, 1956, 2109, 2250, 2343, 2544, 2673, 2904, 3168, 3381]
S = lambda i: max(0, CUTS[i] - 4) / 60
END = lambda i: (CUTS[i + 1] if i + 1 < len(CUTS) else 3636) / 60 + 0.1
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



def crow():
    d = 1.3
    n = int(d * SR)
    t = np.arange(n) / SR
    f = np.interp(t, [0, 0.15, 0.35, 0.6, 1.0, 1.3], [600, 900, 820, 980, 760, 500])
    s = np.sin(2 * np.pi * np.cumsum(f) / SR)
    s = np.sign(s) * np.abs(s) ** 0.5 + 0.3 * np.sin(2 * np.pi * np.cumsum(f * 2) / SR)
    am = np.interp(t, [0, 0.12, 0.15, 0.3, 0.34, 1.1, 1.3], [0, 1, 0.3, 1, 0.5, 0.9, 0])
    return band(s * am, 300, 5000)


def oink():
    n = int(0.35 * SR)
    t = np.arange(n) / SR
    f = 180 + 120 * np.sin(np.pi * t / 0.35)
    saw = 2 * ((np.cumsum(f) / SR) % 1) - 1
    return band(saw + noise(0.35, 200, 1500) * 0.5, 120, 2000) * env(n, 0.01, 6)


def tambo():
    n = int(0.12 * SR)
    return band(rng.standard_normal(n), 4000, 12000) * env(n, 0.001, 30)


def bell(f=440, d=3.0):
    n = int(d * SR)
    t = np.arange(n) / SR
    return sum(np.sin(2 * np.pi * f * r * t) * np.exp(-t * (1.2 + r)) * a for r, a in ((1, 1), (2.76, 0.5), (5.4, 0.25), (0.5, 0.4)))


def cheer(d):
    return fades(noise(d, 400, 4000) * (0.6 + 0.4 * np.abs(np.sin(np.arange(int(d * SR)) / SR * 9))), 0.2, 0.5)


def scream(d=1.2):
    n = int(d * SR)
    t = np.arange(n) / SR
    f = 520 + 140 * np.sin(2 * np.pi * 6 * t) + 200 * np.exp(-t * 3)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR)
    return band(np.tanh(s * 3) + noise(d, 800, 5000) * 0.3, 300, 6000) * env(n, 0.02, 1.4)


def blowout():
    n = int(0.5 * SR)
    return noise(0.5, 300, 3000) * env(n, 0.03, 7)


def fly(d):
    n = int(d * SR)
    t = np.arange(n) / SR
    f = 210 + 30 * np.sin(2 * np.pi * 3 * t)
    saw = 2 * ((np.cumsum(f) / SR) % 1) - 1
    return band(saw, 150, 3000) * (0.6 + 0.4 * np.sin(2 * np.pi * 1.3 * t))


def lute(f, d=0.5):
    n = int(d * SR)
    t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * h * t) * np.exp(-t * (3 + h * 2.5)) / h ** 0.8 for h in range(1, 7))
    return s * env(n, 0.002, 2.5)


# ---------- music: bouncy medieval jig in D dorian (6/8), 132 bpm dotted ----------
D3 = 146.83
scale = [1, 1.122, 1.189, 1.335, 1.498, 1.682, 1.782, 2]  # D E F G A B C D
tune = [0, 2, 4, 2, 4, 5, 4, 3, 2, 3, 1, -1, 0, 2, 4, 7, 6, 4, 5, 4, 3, 2, 1, 0]
bass_roots = [0, 0, 6, 6, 3, 3, 4, 4]
step = 60 / 132 / 2  # eighth note
SAD0, SAD1 = 1.7 * 0 + 48.4, 52.8  # lifespan / graves: soft & slow
tt, k = 0.0, 0
while tt < DUR - 0.6:
    sad = SAD0 <= tt < SAD1
    night = 42.4 <= tt < 44.55
    deg = tune[k % len(tune)]
    oct_ = 2 if deg >= 0 else 1
    f = D3 * scale[deg % 8] * oct_
    if not sad:
        add(music, lute(f, 0.45), tt, 0.11 if tt > 0.4 else 0.06, pan=-0.15)
        if k % 3 == 0:
            r = bass_roots[(k // 6) % 8]
            add(music, lute(D3 / 2 * scale[r], 0.9), tt, 0.13, pan=0.1)
            add(music, kick() * 0.6, tt, 0.12)
        if k % 3 == 2:
            add(music, tambo(), tt, 0.035 if not night else 0.06, pan=0.35)
    else:
        if k % 6 == 0:
            add(music, pad(step * 6 + 0.5, [D3, D3 * 1.189, D3 * 1.498], 0.35), tt, 0.04)
    k += 1
    tt += step

# ---------- sfx ----------
cut = lambda i: CUTS[i] / 60
# 0 village morning
add(sfx, birds(END(0)), 0, 0.02)
for x in np.arange(0.4, END(0), 0.5):
    add(sfx, thump() * 0.4, x, 0.03)
add(sfx, oink(), L(0, 120), 0.05, pan=-0.4)
# 1 year stamp
add(sfx, clunk(), L(1, 78), 0.16)
# 2 rooster
add(sfx, birds(END(2) - S(2)), S(2), 0.015)
add(sfx, crow(), L(2, 72), 0.22)
# 3 4AM wake up jolt
add(sfx, hit(), L(3, 14), 0.1)
add(sfx, pop(), L(3, 8), 0.06)
# 4 sleeping: snore
add(sfx, snore(END(4) - S(4)), S(4), 0.05)
# 5 family pops in + pig
add(sfx, snore(END(5) - S(5)), S(5), 0.06)
for j in range(5):
    add(sfx, pop(), L(5, 88 + j * 6), 0.05)
add(sfx, oink(), L(5, 190), 0.12)
add(sfx, oink(), L(5, 205), 0.08)
# 6 fleas scratching
for x in np.arange(S(6), END(6), 0.3):
    add(sfx, scratch() * 0.5, x, 0.04)
add(sfx, clunk(), L(6, 30), 0.12)
# 7 bread knocks, gulp
for fr in (52, 66, 80):
    add(sfx, thump() * 1.4, L(7, fr), 0.12)
add(sfx, noise(0.6, 200, 900) * env(int(0.6 * SR), 0.05, 4), L(7, 140), 0.05)
# 8 cheers, clink
add(sfx, ping(2400) * 0.6, L(8, 40), 0.06)
add(sfx, cheer(1.4), L(8, 30), 0.03)
add(sfx, clunk() * 0.5, L(8, 10), 0.1)
# 9 field: hoe hits, counter ticks
for x in np.arange(S(9) + 0.1, END(9), 60 / 7 / 60 * 6.28 / 2 / 3.14):
    add(sfx, thump() * 0.8, x, 0.05, pan=rng.uniform(-0.3, 0.3))
for x in np.arange(L(9, 60), L(9, 100), 0.06):
    add(sfx, tick(), x, 0.05)
add(sfx, hit(), L(9, 100), 0.07)
add(sfx, birds(END(9) - S(9)), S(9), 0.02)
# 10 bucket: flies
add(sfx, fly(END(10) - S(10)), S(10), 0.03)
add(sfx, clunk() * 0.6, L(10, 30), 0.1)
# 11 jump + splash + swimming
add(sfx, whoosh(0.5, 300, 4000), L(11, 30), 0.08)
add(sfx, splash(), L(11, 60), 0.25)
for x in np.arange(L(11, 70), END(11), 0.28):
    add(sfx, splash(0.3), x, 0.05, pan=rng.uniform(-0.2, 0.2))
add(sfx, birds(END(11) - S(11)), S(11), 0.02)
# 12 next summer: flies + stamp
add(sfx, fly(END(12) - S(12)), S(12), 0.04)
add(sfx, clunk(), L(12, 4), 0.12)
# 13 toothache groan + footsteps
for x in np.arange(L(13, 40), END(13), 0.45):
    add(sfx, thump() * 0.5, x, 0.04)
# 14 snipping
for x in np.arange(S(14) + 0.1, L(14, 82), 0.19):
    add(sfx, tick() * 2.5, x, 0.05)
add(sfx, ping(700) * 0.6, L(14, 84), 0.05)
# 15 yank + scream
add(sfx, scream(1.4), L(15, 70), 0.12)
add(sfx, pop(), L(15, 72), 0.12)
add(sfx, clunk(), L(15, 74), 0.12)
# 16 happy
add(sfx, shimmer(1.5), S(16) + 0.1, 0.05)
add(sfx, birds(END(16) - S(16)), S(16), 0.02)
# 17 church bells + feast chatter
for j, x in enumerate(np.arange(S(17) + 0.05, S(17) + 2.6, 0.65)):
    add(sfx, bell([392, 330][j % 2]), x, 0.06)
add(sfx, murmur(END(17) - S(17)), S(17), 0.03)
add(sfx, cheer(1.6), L(17, 120), 0.03)
# 18 dancing at night: fire crackle, cheers, claps
add(sfx, noise(END(18) - S(18), 1500, 7000) * (rng.random(int((END(18) - S(18)) * SR)) > 0.9985), S(18), 0.4)
add(sfx, cheer(END(18) - S(18)), S(18), 0.04)
# 19 sunset: crickets, candle blow-out
n19 = int((END(19) - S(19)) * SR)
add(sfx, band(rng.standard_normal(n19), 4000, 6000) * (np.sin(np.arange(n19) / SR * 2 * np.pi * 22) > 0.6), S(19), 0.012)
add(sfx, blowout(), L(19, 174), 0.12)
add(sfx, clunk(), L(19, 132), 0.1)
# 20 counter 30, bell toll
add(sfx, bell(196, 4.0), S(20) + 0.2, 0.05)
for x in np.arange(L(20, 96), L(20, 136), 0.05):
    add(sfx, tick(), x, 0.05)
add(sfx, hit(), L(20, 136), 0.07)
# 21 counter 60, kids laughing feet
for x in np.arange(S(21) + 0.1, END(21), 0.25):
    add(sfx, thump() * 0.3, x, 0.03)
for x in np.arange(L(21, 164), L(21, 204), 0.05):
    add(sfx, tick(), x, 0.05)
add(sfx, hit(), L(21, 204), 0.07)
# 22 modern times: sparkle + title
add(sfx, shimmer(2.0), L(22, 128), 0.06)
add(sfx, pop(), L(22, 130), 0.07)
for c in CUTS[1:]:
    add(sfx, whoosh(0.3), c / 60 - 0.15, 0.035)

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
