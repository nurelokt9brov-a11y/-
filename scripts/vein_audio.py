"""Music + SFX for the blood-vessel short.  usage: vein_audio.py <vo.wav 48k> <out.wav>"""
import sys, wave
import math
import numpy as np

SR = 48000
DUR = 29.0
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


# ---- music: light, curious plucks (F / Dm / Bb / C), quieter inside the joint ----
B = 60 / 104
CH = [[65, 69, 72, 77], [62, 65, 69, 74], [58, 62, 65, 70], [60, 64, 67, 72]]
t = 0.0
i = 0
while t < 28.6:
    ch = CH[(i // 8) % 4]
    pat = [0, 2, 1, 3, 2, 1, 3, 2]
    g = 0.15 if not (9.9 <= t < 24.4) else 0.1
    add(music, pluck(hz(ch[pat[i % 8]]), B), t, g)
    if i % 4 == 0:
        add(music, pluck(hz(ch[0] - 24), B * 2) * 1.3, t, 0.22)
    if i % 8 == 0 and 9.9 <= t < 24.4:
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


# x-ray shimmer
t1 = tt(1.6)
add(sfx, sum(np.sin(2 * np.pi * f * t1) for f in (1320, 1760, 2093)) * np.sin(np.pi * t1 / 1.6) * 0.3, 0.6, 0.25)
for k in range(4):
    heartbeat(0.8 + k * 0.8, 0.35)
# vessel shoots out and runs away
add(sfx, whoosh(0.6), 3.4, 0.5)
add(sfx, zip_(6.3, 180, 900), 3.5, 0.12)
for at in (6.54, 7.44):
    add(sfx, pluck(hz(84), 0.7), at, 0.25)
add(sfx, thump(70), 8.58, 0.5)
for m in (60, 56):
    add(sfx, pluck(hz(m), 0.5), 8.62 + (0.18 if m == 56 else 0), 0.2)
# vessel types pop in
for k, at in enumerate((10.0, 10.3, 11.08, 11.98)):
    add(sfx, click(1200 + 300 * k), at, 0.35)
# Earth: wrap
add(sfx, whoosh(0.8), 12.5, 0.5)
add(sfx, zip_(5.4, 300, 1400), 12.7, 0.1)
for m in (72, 76, 79, 84):
    add(sfx, pluck(hz(m), 1.2), 18.1 + 0.05 * (m - 72) / 4, 0.18)
# capillary squeezes
c = 21.3
while c < 24.3:
    t2 = tt(0.18)
    sq = np.sin(2 * np.pi * np.cumsum(500 + 900 * t2 / 0.18) / SR) * np.sin(np.pi * t2 / 0.18)
    add(sfx, sq, c, 0.12)
    c += 0.5
# heart pumping to the end
k = 0
while 24.4 + k / 1.25 < 28.8:
    heartbeat(24.4 + k / 1.25 + 0.08, 0.6)
    k += 1
for c in (3.4, 9.9, 12.6, 19.0, 21.0, 24.4):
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
