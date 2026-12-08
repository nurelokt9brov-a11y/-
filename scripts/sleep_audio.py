"""Music + SFX for the 11-days-awake short.  usage: sleep_audio.py <vo.wav 48k> <out.wav>"""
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


# ---- music: curious plucks (C / Am / F / G), softer and darker while he falls apart ----
B = 60 / 100
CH = [[60, 64, 67, 72], [57, 60, 64, 69], [53, 57, 60, 65], [55, 59, 62, 67]]
t = 0.0
i = 0
while t < 36.2:
    ch = CH[(i // 8) % 4]
    pat = [0, 2, 1, 3, 2, 1, 3, 2]
    dark = 20.3 <= t < 28.7
    g = 0.15 if not dark else 0.09
    add(music, pluck(hz(ch[pat[i % 8]] - (12 if dark and i % 2 else 0)), B), t, g)
    if i % 4 == 0:
        add(music, pluck(hz(ch[0] - 24), B * 2) * 1.3, t, 0.22)
    if i % 8 == 0 and 8.5 <= t < 32.6:
        add(music, pad(hz(ch[0] - 12), B * 4), t, 0.1)
    t += B / 2
    i += 1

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


# 1964 pop, clock appears, hours fly by
add(sfx, click(1500), 0.15, 0.4)
add(sfx, click(1200), 3.0, 0.4)
c = 4.0
while c < 5.9:  # accelerating then slowing ticks
    add(sfx, tick(2600 if int(c * 20) % 2 else 2100), c, 0.25)
    u = (c - 4.0) / 1.9
    c += 0.03 + 0.12 * (1 - math.sin(math.pi * u)) ** 2
chime(6.45, (79, 84, 88), 0.22)
# day 1: blur wobble
add(sfx, whoosh(0.9), 9.9, 0.25)
add(sfx, zip_(1.4, 420, 300), 10.0, 0.06)
# day 3: grumpy thump, letters fall and clatter
add(sfx, thump(80), 12.55, 0.45)
for k in range(5):
    add(sfx, click(1700 + 150 * k), 13.65 + 0.06 * k, 0.25)
    add(sfx, click(900 + 120 * k), 14.85 + 0.09 * k + rng.uniform(0, 0.05), 0.3)
add(sfx, pluck(hz(70), 0.6), 14.5, 0.2)
# day 4: hallucination shimmer, the sign turns into a man
add(sfx, shimmer(1.4), 17.9, 0.5)
chime(18.7, (76, 80, 83), 0.16)
# day 11: typing, then counting
for k in range(14):
    add(sfx, click(2400 + rng.uniform(-200, 200)), 21.35 + k * 0.068, 0.18)
for at in (22.75, 23.15, 23.55, 23.95, 24.3):
    add(sfx, click(1300), at, 0.3)
# brain regions switching off
for k in range(9):
    add(sfx, powerdown(0.45, 700 - 30 * k, 150), 25.3 + k * 0.33, 0.18)
# sleep: soft snore-ish breaths, clock spins 14 h
for k in range(3):
    t2 = tt(1.0)
    add(sfx, lowpass(rng.normal(0, 1, len(t2)), 60) * np.sin(np.pi * t2) ** 2, 29.0 + k * 1.3, 0.2)
c = 30.0
while c < 31.9:
    add(sfx, tick(2300), c, 0.2)
    c += 0.06
chime(31.95, (72, 76, 79), 0.2)
# recovered: bright sparkle
add(sfx, shimmer(0.9), 32.8, 0.45)
chime(32.9, (84, 88, 91, 96), 0.2)
# doctor: tsk tsk
for at in (34.85, 35.15):
    add(sfx, click(3200), at, 0.3)
for c in (8.5, 11.7, 15.3, 20.3, 24.5, 28.7, 32.6, 34.0):
    add(sfx, whoosh(), c - 0.15, 0.3)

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
