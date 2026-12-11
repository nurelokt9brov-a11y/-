"""Music + SFX for the blinking short.  usage: blink_audio.py <vo.wav 48k> <out.wav>"""
import sys, wave
import math
import numpy as np

SR = 48000
DUR = 36.6
N = int(SR * DUR)
rng = np.random.default_rng(5)
music = np.zeros(N)
sfx = np.zeros(N)


def add(buf, sig, at, gain=1.0):
    i0 = int(at * SR)
    if i0 >= N:
        return
    if i0 < 0:
        sig = sig[-i0:]
        i0 = 0
    sig = sig[: N - i0]
    buf[i0:i0 + len(sig)] += sig * gain


def tt(d):
    return np.arange(int(d * SR)) / SR


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


def pluck(f, d):
    t = tt(d)
    s = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 3 * t) * np.exp(-t * 25)
    return s * np.minimum(1, t / 0.004) * np.exp(-t * 6)


def pad(f, d):
    t = tt(d)
    s = sum(np.sin(2 * np.pi * f * h * t + h) / h ** 1.6 for h in (1, 2, 3))
    a = min(0.5, d / 3)
    return s * np.minimum(1, t / a) * np.minimum(1, (d - t) / a)


def lowpass(x, k):
    return np.convolve(x, np.ones(k) / k, "same")


def thump(f=75):
    t = tt(0.22)
    return np.sin(2 * np.pi * (f - 30 * t) * t) * np.exp(-t * 20)


def click(f=1900):
    t = tt(0.05)
    n = rng.normal(0, 1, len(t))
    n = n - lowpass(n, 6)
    return (n * 0.8 + np.sin(2 * np.pi * f * t)) * np.exp(-t * 160)


def crack(n=4, spread=0.035):
    out = np.zeros(int(SR * (n * spread + 0.06)))
    for k in range(n):
        c = click(1500 + rng.uniform(-300, 600))
        i0 = int((k * spread + rng.uniform(0, 0.01)) * SR)
        out[i0:i0 + len(c)] += c * rng.uniform(0.6, 1.0)
    return out


def whoosh(d=0.3):
    n = int(d * SR)
    return lowpass(rng.normal(0, 1, n), 40) * np.sin(np.pi * np.arange(n) / n)


def heartbeat(at, g=0.5):
    add(sfx, thump(55), at, g)
    add(sfx, thump(48), at + 0.22, g * 0.7)


def zip_(d, f0, f1):
    t = tt(d)
    f = f0 + (f1 - f0) * (t / d) ** 1.5
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / 0.05) * np.minimum(1, (d - t) / 0.1)



def tick(f=2600):
    t = tt(0.03)
    return np.sin(2 * np.pi * f * t) * np.exp(-t * 220)


def chime(at, notes=(84, 88, 91), g=0.2):
    for k, m in enumerate(notes):
        add(sfx, pluck(hz(m), 1.0), at + 0.06 * k, g)


def shimmer(d):
    t = tt(d)
    s = sum(np.sin(2 * np.pi * f * t * (1 + 0.01 * np.sin(2 * np.pi * 6 * t))) for f in (1320, 1760, 2093, 2637))
    return s * np.sin(np.pi * t / d) * 0.25


def powerdown(d=0.5, f0=600, f1=120):
    t = tt(d)
    f = f0 * (f1 / f0) ** (t / d)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3) * np.minimum(1, t / 0.01)


# ---- music: light curious pizzicato -> tense drone -> heartbeat -> relief ----
B = 60 / 104
PROG = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]  # Am F C G
t = 0.0
i = 0
while t < 16.4:
    ch = PROG[(i // 8) % 4]
    fade = 1 - min(1, max(0.0, t - 15.4))
    g = 0.09 * fade * (0.8 if t > 10.6 else 1.0)
    add(music, pluck(hz(ch[[0, 1, 2, 1][i % 4]] + 12), B * 0.8), t, g)
    if i % 4 == 0:
        add(music, pluck(hz(ch[0] - 12), B * 2), t, g * 1.5)
    t += B / 2
    i += 1


def drone(f, d, wob=0.15):
    tq = tt(d)
    s = sum(np.sin(2 * np.pi * f * h * tq * (1 + 0.002 * np.sin(2 * np.pi * wob * tq + h))) / h ** 1.3 for h in (1, 2, 3, 4))
    a = min(1.5, d / 3)
    return s * np.minimum(1, tq / a) * np.minimum(1, (d - tq) / 0.8)


add(music, drone(hz(45), 16.9), 16.3, 0.06)        # A drone: things get worse
add(music, drone(hz(46), 10.8, 0.4), 22.4, 0.045)  # + B flat: wrong, uneasy
for k, at in enumerate((17.0, 18.6, 23.0, 24.6, 28.0, 29.6)):
    add(music, pluck(hz([76, 77, 76, 74, 72, 71][k]), 2.2), at, 0.045)
# relief: bright major chord after the blink
for k, m in enumerate((60, 64, 67, 72)):
    add(music, pad(hz(m), 3.0), 33.6, 0.03)
    add(music, pluck(hz(m + 12), 1.5), 33.6 + 0.07 * k, 0.07)


def pop_(at, g=0.25):
    t2 = tt(0.12)
    f = 300 + 900 * t2 / 0.12
    add(sfx, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t2 * 30), at, g)


def swish(at, g=0.12, d=0.18):
    add(sfx, whoosh(d) * 0.5, at, g)


def sizzle(at, d, g):
    n = int(d * SR)
    x = rng.normal(0, 1, n)
    x = x - lowpass(x, 3)
    env = np.minimum(1, np.arange(n) / (0.3 * SR)) * np.minimum(1, (n - np.arange(n)) / (0.2 * SR))
    add(sfx, x * env * (0.6 + 0.4 * (rng.random(n) > 0.97)), at, g)


def scrape(at, d=0.35, g=0.3):
    n = int(d * SR)
    x = rng.normal(0, 1, n)
    x = lowpass(x, 4) - lowpass(x, 30)
    am = 0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 38 * np.arange(n) / SR))
    add(sfx, x * am * np.sin(np.pi * np.arange(n) / n), at, g)


def drip(at, g=0.18):
    t2 = tt(0.15)
    f = 900 + 1400 * (t2 / 0.15)
    add(sfx, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t2 * 35), at, g)


def blip(at, f, g=0.12):
    t2 = tt(0.09)
    add(sfx, np.sin(2 * np.pi * f * (1 + 2 * t2) * t2) * np.exp(-t2 * 30) * np.sin(2 * np.pi * 30 * t2) ** 2, at, g)


# intro text pops
pop_(0.8)
pop_(1.62, 0.3)
pop_(3.76)
# normal blinks
for at in (3.32, 4.05, 4.62):
    swish(at, 0.1)
# eyelid wipes the tear film on
add(sfx, whoosh(0.45), 5.38, 0.3)
add(sfx, shimmer(1.4) * 0.5, 5.65, 0.25)
# time badges
for at in (8.44, 12.78, 16.64, 22.38, 27.12):
    add(sfx, tick(2200), at, 0.25)
    add(sfx, tick(3300), at + 0.07, 0.2)
# film breaks apart
add(sfx, crack(6, 0.05), 9.9, 0.35)
# burning
sizzle(10.9, 1.7, 0.05)
# watering: drips
for k in range(7):
    drip(14.75 + 0.24 * k + rng.uniform(0, 0.08), 0.12 + 0.02 * (k % 3))
# dry eye rolling, then sandpaper with every look
for at in (20.15, 20.75, 21.3, 21.85):
    scrape(at)
# cracks spread, bacteria crawl in
for k in range(6):
    add(sfx, crack(3, 0.03), 23.65 + 0.22 * k, 0.3)
for k in range(10):
    blip(25.7 + 0.13 * k, 300 + 60 * (k % 4), 0.13)
# 24 hours: heartbeat while the world fades
for k in range(7):
    heartbeat(27.4 + 0.75 * k, 0.32 + 0.03 * k)
add(sfx, zip_(2.6, 300, 90), 30.4, 0.05)
# BLINK! - a bright pop, then a happy wink ding
add(sfx, whoosh(0.3), 33.3, 0.2)
pop_(33.56, 0.32)
chime(35.65, (84, 88, 91, 96), 0.12)
for c in (5.15, 10.6, 16.5, 19.8, 22.3, 27.1):
    add(sfx, whoosh(), c - 0.15, 0.2)

# ---- voice + ducking ----
w = wave.open(sys.argv[1])
vo = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768
if w.getnchannels() == 2:
    vo = vo.reshape(-1, 2).mean(1)
v = np.zeros(N)
v[: min(N, len(vo))] = vo[:N]
env = lowpass(np.abs(v), int(0.15 * SR))
duck = 1 - 0.5 * np.clip(env / (env.max() * 0.25 + 1e-9), 0, 1)
mix = v + music * duck * 0.8 + sfx * 0.9
mix /= np.abs(mix).max() * 1.05
o = wave.open(sys.argv[2], "w")
o.setnchannels(2)
o.setsampwidth(2)
o.setframerate(SR)
o.writeframes((np.stack([mix, mix], 1) * 32767).astype(np.int16).tobytes())
o.close()
print("ok", DUR)
