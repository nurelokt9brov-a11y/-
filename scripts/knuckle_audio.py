"""Music + SFX for the knuckle short.  usage: knuckle_audio.py <vo.wav 48k> <out.wav>"""
import sys, wave
import math
import numpy as np

SR = 48000
DUR = 32.3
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
while t < 31.6:
    ch = CH[(i // 8) % 4]
    pat = [0, 2, 1, 3, 2, 1, 3, 2]
    g = 0.15 if not (7.0 <= t < 23.3) else 0.1
    add(music, pluck(hz(ch[pat[i % 8]]), B), t, g)
    if i % 4 == 0:
        add(music, pluck(hz(ch[0] - 24), B * 2) * 1.3, t, 0.22)
    if i % 8 == 0 and 7.0 <= t < 23.3:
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


# kid's crack
add(sfx, crack(5), 1.18, 0.7)
# grandma "hmm" sting under "arthritis"
for m in (62, 65, 68):
    add(sfx, pad(hz(m), 1.1), 3.85, 0.07)
# dive into the finger
t2 = tt(1.3)
add(sfx, lowpass(rng.normal(0, 1, len(t2)), 30) * (t2 / 1.3) ** 2, 5.8, 0.6)
# stretch creak while the joint is pulled
t3 = tt(1.7)
f = 110 + 40 * t3
cr = np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.6 + 0.4 * lowpass(rng.normal(0, 1, len(t3)), 60)) * np.sin(np.pi * t3 / 1.7)
add(sfx, cr, 12.95, 0.25)
# pressure drop: falling tone
t4 = tt(1.0)
add(sfx, np.sin(2 * np.pi * np.cumsum(300 * np.exp(-t4 * 2) + 60) / SR) * np.sin(np.pi * t4), 15.4, 0.18)
# bubble forms: rising sweep + fizz
t5 = tt(1.35)
add(sfx, np.sin(2 * np.pi * np.cumsum(200 + 600 * (t5 / 1.35) ** 2) / SR) * np.minimum(1, t5 / 0.3) * (1 - t5 / 1.35) ** 0.3, 16.75, 0.12)
fz = rng.normal(0, 1, len(t5)) * (rng.random(len(t5)) < 0.04)
add(sfx, fz * (t5 / 1.35), 16.75, 0.2)
# THE POP
t6 = tt(0.4)
pop = np.sin(2 * np.pi * np.cumsum(900 * np.exp(-t6 * 30) + 140) / SR) * np.exp(-t6 * 14)
add(sfx, pop, 19.45, 0.8)
add(sfx, crack(3, 0.02), 19.45, 0.6)
add(sfx, thump(90), 19.45, 0.5)
# stopwatch ticks
c = 20.5
while c < 23.2:
    add(sfx, click(3200), c, 0.25)
    c += 0.125
add(sfx, pluck(hz(84), 0.6), 23.2, 0.2)
# doctor cracks his hand, again and again
k = 0
while 25.4 + (k + 0.5) / 1.6 < 28.5:
    add(sfx, crack(3), 25.4 + (k + 0.5) / 1.6, 0.45)
    k += 1
# both hands fine: ding
for m in (79, 84):
    add(sfx, pluck(hz(m), 1.0), 28.75, 0.25)
# grandma's shock + kid's last crack
add(sfx, thump(60), 30.0, 0.4)
add(sfx, crack(5), 31.25, 0.6)
for c in (2.3, 5.0, 7.0, 9.15, 12.85, 16.5, 20.2, 23.3, 25.1, 28.55, 30.0):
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
