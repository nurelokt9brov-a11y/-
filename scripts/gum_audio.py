"""Music + SFX for the gum short.  usage: bee_audio.py <vo.wav 48k> <out.wav>"""
import sys, wave
import math
import numpy as np

SR = 48000
DUR = 30.6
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


# ---- music: playful plucks (C / Am / F / G), bouncy bass ----
B = 60 / 108
CH = [[60, 64, 67, 72], [57, 60, 64, 69], [53, 57, 60, 65], [55, 59, 62, 67]]
t = 0.0
i = 0
while t < 30.2:
    ch = CH[(i // 8) % 4]
    pat = [0, 2, 1, 3, 2, 1, 3, 2]
    g = 0.15 if not (7.0 <= t < 24.2) else 0.1
    add(music, pluck(hz(ch[pat[i % 8]]), B), t, g)
    if i % 4 == 0:
        add(music, pluck(hz(ch[0] - 24), B * 2) * 1.3, t, 0.22)
    if i % 8 == 0 and 7.0 <= t < 24.2:
        add(music, pad(hz(ch[0] - 12), B * 4), t, 0.1)
    t += B / 2
    i += 1


def squish(d=0.12, f=180):
    t = tt(d)
    n = lowpass(rng.normal(0, 1, len(t)), 12)
    return (np.sin(2 * np.pi * f * t * (1 + 2 * t)) * 0.5 + n) * np.sin(np.pi * t / d)


def thump(f=75):
    t = tt(0.22)
    return np.sin(2 * np.pi * (f - 30 * t) * t) * np.exp(-t * 20)


# chewing
c = 0.0
while c < 0.85:
    add(sfx, squish(0.1, 220), c, 0.25)
    c += 0.19
# gulp
t1 = tt(0.3)
add(sfx, np.sin(2 * np.pi * np.cumsum(500 * np.exp(-t1 * 8) + 120) / SR) * np.exp(-t1 * 9), 0.9, 0.5)
# "seven years" sting
for m in (62, 65, 68):
    add(sfx, pad(hz(m), 1.2), 4.15, 0.08)
# dive whoosh
t2 = tt(1.3)
add(sfx, lowpass(rng.normal(0, 1, len(t2)), 30) * (t2 / 1.3) ** 2, 5.8, 0.6)
# slide down the throat
c = 7.0
while c < 9.3:
    add(sfx, squish(0.16, 140), c, 0.22)
    c += 0.33
# splash into acid
t3 = tt(0.5)
add(sfx, lowpass(rng.normal(0, 1, len(t3)), 5) * np.exp(-t3 * 7) + np.sin(2 * np.pi * 300 * t3 * (1 - t3)) * np.exp(-t3 * 10), 10.05, 0.45)
# fizz
t4 = tt(5.0)
fz = rng.normal(0, 1, len(t4)) * (rng.random(len(t4)) < 0.05)
add(sfx, fz * np.minimum(1, t4 / 0.5) * np.minimum(1, (5.0 - t4) / 0.5), 11.0, 0.18)
# squeezing stomach
c = 16.2
while c < 19.8:
    add(sfx, squish(0.35, 90), c, 0.35)
    c += 0.8
# intestine ride
c = 20.7
while c < 24.2:
    add(sfx, squish(0.12, 160 + 40 * math.sin(c)), c, 0.18)
    c += 0.27
# plop + flush
add(sfx, squish(0.18, 400), 25.85, 0.55)
add(sfx, thump(120), 25.85, 0.4)
t5 = tt(1.2)
add(sfx, lowpass(rng.normal(0, 1, len(t5)), 8) * np.minimum(1, t5 / 0.2) * np.exp(-t5 * 2), 26.5, 0.25)
# shock + ding
add(sfx, thump(60), 27.1, 0.4)
for m in (79, 84):
    add(sfx, pluck(hz(m), 1.0), 28.6, 0.25)
for c in (7.0, 11.0, 16.2, 19.8, 24.2, 27.1):
    n = int(0.3 * SR)
    w = lowpass(rng.normal(0, 1, n), 40) * np.sin(np.pi * np.arange(n) / n)
    add(sfx, w, c - 0.15, 0.3)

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
