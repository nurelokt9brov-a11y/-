"""Music + SFX for the bee short.  usage: bee_audio.py <vo.wav 48k> <out.wav>"""
import sys, wave
import numpy as np

SR = 48000
DUR = 28.1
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


# ---- music: curious plucks (Dm add9 / Bb / F / C), darker from the section, sad tail ----
B = 60 / 96
CH = [[62, 65, 69, 76], [58, 62, 65, 72], [65, 69, 72, 77], [60, 64, 67, 74]]
t = 0.0
i = 0
while t < 23.9:
    ch = CH[(i // 8) % 4]
    pat = [0, 2, 1, 3, 2, 1, 3, 2]
    g = 0.16 if t < 8.0 or t > 17.3 else 0.11
    add(music, pluck(hz(ch[pat[i % 8]]), B), t, g)
    if i % 8 == 0:
        add(music, pad(hz(ch[0] - 24), B * 8), t, 0.18)
    t += B / 2
    i += 1
# sad tail
for k, ch in enumerate([[57, 60, 64], [53, 57, 60], [52, 56, 59]]):
    for m in ch:
        add(music, pad(hz(m), 1.6), 23.9 + k * 1.4, 0.07)
add(music, pluck(hz(69), 2.0), 26.9, 0.12)
add(music, pluck(hz(64), 2.0), 27.3, 0.1)


# ---- sfx ----
def buzz(d, f0=210, f1=None, amp=1.0):
    t = tt(d)
    f1 = f0 if f1 is None else f1
    f = np.linspace(f0, f1, len(t)) * (1 + 0.03 * np.sin(2 * np.pi * 7 * t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = (2 * ((ph / (2 * np.pi)) % 1) - 1) * 0.5 + 0.5 * np.sin(ph)
    s = lowpass(s, 6)
    env = np.minimum(1, t / 0.25) * np.minimum(1, (d - t) / 0.3)
    return s * env * amp


add(sfx, buzz(2.1, 220, 205), 0.0, 0.16)
add(sfx, buzz(3.7, 205, 240), 20.3, 0.17)
add(sfx, buzz(1.2, 240, 120), 23.9, 0.15)


def stab():
    t = tt(0.35)
    f = 2400 * np.exp(-t * 30) + 300
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 20)
    thud = np.sin(2 * np.pi * 70 * t) * np.exp(-t * 14)
    return 0.6 * s + thud


add(sfx, stab(), 2.92, 0.6)


def creak(d=0.45):
    t = tt(d)
    n = rng.normal(0, 1, len(t))
    f = 140 + 60 * np.sin(np.pi * t / d)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.6 + 0.4 * lowpass(n, 30))
    return s * np.sin(np.pi * t / d)


for a in (8.85, 9.45, 10.0):
    add(sfx, creak(), a, 0.3)


def thump():
    t = tt(0.2)
    return np.sin(2 * np.pi * (75 - 30 * t) * t) * np.exp(-t * 22)


p = 10.95
while p < 17.3:
    add(sfx, thump(), p, 0.45)
    p += 1 / 2.4
# swelling whoosh for the bump
t5 = tt(2.0)
sw = lowpass(rng.normal(0, 1, len(t5)), 60) * np.minimum(1, t5 / 1.6) * np.minimum(1, (2.0 - t5) / 0.2)
add(sfx, sw, 15.2, 0.5)


def rip():
    t = tt(0.4)
    n = rng.normal(0, 1, len(t))
    crack = (rng.random(len(t)) < 0.02) * rng.normal(0, 3, len(t))
    return (lowpass(n, 4) + crack) * np.exp(-t * 9)


add(sfx, rip(), 22.88, 0.55)
add(sfx, thump(), 25.0, 0.35)
for c in (4.2, 8.0, 10.5, 15.1, 17.3, 19.2, 23.9):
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
