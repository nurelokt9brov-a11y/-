"""Music + SFX for the elevator short.  usage: elev_audio.py <vo.wav 48k> <out.wav>"""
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


# ---- music: cheesy elevator muzak that warps on "Down", then a dark drone ----
B = 60 / 96
MZ = [[62, 66, 69, 73], [59, 62, 66, 69], [64, 67, 71, 74], [57, 61, 64, 67]]  # Dmaj7 Bm7 Em7 A7
t = 0.0
i = 0
WARP = 5.7
while t < WARP + 0.6:
    ch = MZ[(i // 4) % 4]
    k = max(0.0, t - WARP)          # pitch sags after "Down."
    bend = 2 ** (-k * 2.5 / 12)
    g = 0.11 * (1 - min(1, k / 0.6))
    add(music, pluck(hz(ch[[0, 2, 1, 3][i % 4]]) * bend, B * 0.9), t, g)
    if i % 2 == 0:
        add(music, pluck(hz(ch[0] - 24) * bend, B * 1.5), t, g * 1.4)
    t += B / 2
    i += 1


def drone(f, d, wob=0.15):
    tq = tt(d)
    s = sum(np.sin(2 * np.pi * f * h * tq * (1 + 0.002 * np.sin(2 * np.pi * wob * tq + h))) / h ** 1.3 for h in (1, 2, 3, 4))
    a = min(1.5, d / 3)
    return s * np.minimum(1, tq / a) * np.minimum(1, (d - tq) / 0.8)


add(music, drone(hz(38), 30.2), 6.2, 0.07)          # low D drone for the descent
add(music, drone(hz(45), 12.0, 0.3), 6.4, 0.05)      # A on top, uneasy
add(music, drone(hz(46), 7.5, 0.4), 23.2, 0.06)      # minor second at -13: wrong
for k, at in enumerate((7.2, 9.6, 12.9, 14.8, 17.2, 19.0)):
    add(music, pluck(hz([74, 77, 73, 74, 70, 69][k]), 2.0), at, 0.05)  # sparse music-box notes


def ding(at, g=0.22, detune=1.0):
    for k2, m in enumerate((88, 84)):
        add(sfx, pluck(hz(m) * detune, 1.4), at + 0.22 * k2, g)


def doors(at, d=0.6, g=0.22):
    n = int(d * SR)
    hum = np.sin(2 * np.pi * 95 * np.arange(n) / SR) * 0.5 + lowpass(rng.normal(0, 1, n), 25)
    add(sfx, hum * np.sin(np.pi * np.arange(n) / n), at, g)


def rumble(at, d, g):
    n = int(d * SR)
    r = lowpass(rng.normal(0, 1, n), 300) * 6
    env = np.minimum(1, np.arange(n) / (0.5 * SR)) * np.minimum(1, (n - np.arange(n)) / (0.5 * SR))
    add(sfx, r * env, at, g)


# lobby, buttons vanish one by one, DOWN lights up
for k in range(8):
    add(sfx, click(1400 + 90 * k), 3.15 + 0.2 * k, 0.18)
add(sfx, pluck(hz(81), 0.5), 5.72, 0.2)
add(sfx, thump(60), 5.72, 0.35)
# descent: rumble under everything, a ding + jolt at each floor
rumble(6.0, 17.6, 0.05)
rumble(23.0, 10.6, 0.065)
for at in (6.4, 11.96, 16.34):
    ding(at)
    add(sfx, thump(70), at, 0.3)
ding(23.28, 0.24, 2 ** (-1.2 / 12))  # out of tune at -13
add(sfx, thump(50), 23.28, 0.45)
# doors
for at in (8.0, 10.95, 12.3, 15.75, 16.75):
    doors(at)
doors(24.6, 1.7, 0.26)    # slow creepy opening
doors(32.35, 1.1, 0.26)
add(sfx, thump(65), 33.45, 0.5)  # doors shut
# reaction: a soft heartbeat
heartbeat(18.6, 0.35)
heartbeat(19.4, 0.35)
# panic: button slaps, then the lights buzz and flicker
for k in range(9):
    add(sfx, click(900), 20.4 + 0.3125 * (k + 0.5), 0.35)
    add(sfx, thump(110), 20.4 + 0.3125 * (k + 0.5), 0.15)
bz = tt(1.25)
add(sfx, np.sign(np.sin(2 * np.pi * 120 * bz)) * 0.25 * (rng.random(len(bz)) > 0.3), 21.95, 0.12)
# -13: heartbeat while the doors open, a stinger on "there was Mark"
for k in range(4):
    heartbeat(24.7 + 0.55 * k, 0.4 + 0.05 * k)
add(sfx, whoosh(0.5), 26.3, 0.4)
add(sfx, thump(45), 26.6, 0.7)
add(sfx, shimmer(1.6) * 0.6, 26.6, 0.35)
# scream: rising tone into the doors closing
add(sfx, zip_(2.4, 200, 900), 30.95, 0.08)
# end: deep drop + a final eerie ding at PART 2?
add(sfx, powerdown(2.5, 160, 35), 33.6, 0.5)
rumble(33.6, 3.0, 0.09)
ding(34.55, 0.2, 2 ** (-1.2 / 12))
for c in (3.0, 6.3, 18.5, 20.3, 23.2, 30.9, 33.6):
    add(sfx, whoosh(), c - 0.15, 0.22)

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
