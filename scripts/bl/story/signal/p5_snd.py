"""python3 p5_snd.py <out.wav> : the giant's own sounds, every blow different, nothing reused. 6 s"""
import sys, subprocess, numpy as np
SR = 48000; N = int(6 * SR); t = np.arange(N) / SR; r = np.random.default_rng(3); out = np.zeros((N, 2)); sin = np.sin; pi2 = 2 * np.pi


def band(x, lo, hi):
    n = len(x); f = np.fft.rfftfreq(2 * n, 1 / SR); X = np.fft.rfft(x, 2 * n) / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4); return np.fft.irfft(X)[:n]


def env(*k):
    return np.interp(t, [a for a, _ in k], [b for _, b in k])


def add(x, g=1.0, pan=0.0):
    x = x / (np.abs(x).max() + 1e-9) * g; out[:, 0] += x * (1 - max(0, pan)); out[:, 1] += x * (1 + min(0, pan))


noise = lambda: r.normal(size=N)
def hit(a, dec, att=.002):
    u = t - a; return np.where(u < 0, 0, np.minimum(1, u / att) * np.exp(-np.maximum(u, 0) / dec))


def stones(a, b, n, lo, hi, g, pan=0, big=.1):
    k = np.zeros(N)
    for x in r.uniform(a, b, n):
        i = int(x * SR); m = min(int(r.uniform(.015, big) * SR), N - i)
        if m > 10: k[i:i + m] += r.normal(size=m) * np.exp(-np.arange(m) / m * 6) * r.uniform(.15, 1) * (1 - .6 * (x - a) / (b - a))
    add(band(k, lo, hi), g, pan)


def cut(at, d=.09, to=.04):                                                    # a breath of silence before a blow
    i1 = int(at * SR); i0 = i1 - int(d * SR); out[i0:i1] *= np.linspace(1, to, i1 - i0)[:, None]


# 1. the mountain wakes: earth hum, stone grinding, trickling grit, wind of the heights
add(band(noise(), 150, 800) * (.6 + .4 * sin(t * 1.7)) * env((0, 1), (1.55, 1), (1.62, .3), (2.2, .4), (6, .6)), .08)
add(band(noise(), 24, 80) * env((0, .1), (.4, 1), (1.5, .8), (1.62, .1), (2.2, .4), (2.8, .8), (3.3, .1), (6, 0)), .40)
gr = band(noise(), 70, 420) * np.clip(sin(pi2 * 17 * t + 4 * sin(t * 6)) * 3, 0, 1) * env((0, 0), (.25, .9), (1.2, .7), (1.6, 0), (6, 0)); add(gr, .26, -.2); stones(.2, 1.6, 60, 400, 3500, .10, .3, .04)
u = np.maximum(0, t - .45); add((sin(pi2 * (55 * u + 40 * u * u)) + .5 * sin(pi2 * (110.7 * u + 80 * u * u))) * env((0, 0), (.45, 0), (.9, 1), (1.55, .3), (1.6, 0), (6, 0)), .15)          # his eyes light up
# 2. close on the boy's eyes: almost silence, one heartbeat, then a bright ringing
add(sin(pi2 * 48 * t) * (hit(1.66, .07, .01) + .7 * hit(1.80, .06, .01)), .42)
u = np.maximum(0, t - 1.80); add(sum(sin(pi2 * f_ * u * (1 + .04 * u)) / (i + 1) for i, f_ in enumerate((880, 1318, 1760, 2637))) * env((0, 0), (1.8, 0), (2.02, 1), (2.2, .55), (2.75, 0), (6, 0)), .13); add(band(noise(), 3000, 9000) * env((0, 0), (1.8, 0), (2.0, 1), (2.2, 0), (6, 0)), .05)
# 3. the fist: air pressed by a house, falling pitch; it breaks the ROCK (dull, long, crumbling)
x = np.clip((t - 2.2) / .6, 0, 1); add(band(noise() * x ** 2 * (t < 2.8) * (t > 2.2), 60, 520), .50); f_ = 170 - 110 * x; add(sin(pi2 * np.cumsum(f_) / SR) * x ** 2 * (t < 2.8), .16); cut(2.8)
f_ = 34 + 40 * np.exp(-np.maximum(0, t - 2.8) * 9); add(sin(pi2 * np.cumsum(f_) / SR) * hit(2.8, .38), .85); add(band(noise() * hit(2.8, .14), 90, 900), .62); add(band(noise() * hit(2.83, .5), 40, 260), .40, .15); stones(2.86, 3.5, 70, 160, 1500, .34, -.15, .12)
def boom(a, f0, f1, k, g, att=.002):
    f_ = f0 + f1 * np.exp(-np.maximum(0, t - a) * 12); add(np.tanh(2 * sin(pi2 * np.cumsum(f_) / SR)) * hit(a, k, att), g)


def cloth(a, d, g, pan=0):
    """sleeve and headband: quick dry flaps"""
    u = np.clip((t - a) / d, 0, 1); add(band(noise(), 500, 4200) * np.sin(np.pi * u) * (.35 + .65 * (sin(pi2 * (17 + 22 * u) * t) > 0)) * (t > a) * (t < a + d), g, pan)


def whoosh(a, d, f0, f1, g, pan=0):
    u = np.clip((t - a) / d, 0, 1); on = (t > a) * (t < a + d); w_ = u ** 2.2 * on; x_ = noise(); add(band(x_, f0 * .7, f0 * 2) * (1 - u) * w_ + band(x_, f1 * .7, f1 * 2) * u * w_, g, pan)


def sparks(a, b, n, g, lo=2200, hi=9500, dense=1.0):
    """electricity: tiny sharp ticks, more and more of them"""
    k = np.zeros(N)
    for x in a + (b - a) * r.random(n) ** dense:
        i = int(x * SR); m = min(int(r.uniform(.0008, .009) * SR), N - i); k[i:i + m] += r.normal(size=m) * r.uniform(.2, 1) * np.exp(-np.arange(m) / m * 4)
    add(band(k, lo, hi), g)


# 3b. the ground under him: slabs, small stones that rise and tick against each other
for i in range(8): x = 2.86 + .055 * i; add(band(noise() * hit(x, .035), 180 + 60 * i, 1600), .34 - .025 * i, .5 * (-1) ** i)
sparks(2.95, 3.6, 40, .10, 1400, 5200); add(sin(pi2 * 61 * t) * env((0, 0), (2.9, 0), (3.1, 1), (3.45, 0), (6, 0)), .16)
# 3c. the air round him catches fire: a deep whump, then a flapping roar with crackle until the darkness swallows it
boom(1.80, 40, 60, .22, .34, .02); add(band(noise() * hit(1.81, .13, .03), 160, 1400), .34); f_ = np.interp(t, [0, 1.80, 1.95, 2.2, 2.65, 2.85, 3.2, 4.1, 4.16, 6], [0, 0, 1, .7, .55, 1, .8, .9, 0, 0]); fl = .55 + .25 * sin(pi2 * 11.3 * t + 3 * sin(t * 5)) + .20 * sin(pi2 * 17.9 * t + 2 * sin(t * 7)); add(band(noise(), 90, 950) * fl * f_, .20); add(band(noise(), 1200, 5200) * fl ** 3 * f_, .07); sparks(1.85, 4.12, 170, .10, 900, 6500)
# 4. he takes off: cloth, whip crack, a burst of air; the fire on the fist lights and turns faster and faster
cloth(2.98, .20, .16, -.2); add(band(noise() * hit(3.14, .012, .0005), 1500, 9000), .55); add(band(noise() * hit(3.14, .18), 300, 2600), .42, .1); boom(3.14, 52, 70, .16, .45); stones(3.2, 3.9, 26, 300, 1800, .14, .4, .10)
v = np.clip((t - 3.05) / 1.12, 0, 1); spin = pi2 * np.cumsum(7 + 34 * v ** 2) / SR; on = (t > 3.05) * (t < 4.16); fire = band(noise(), 350, 2400) * (.35 + .65 * np.maximum(0, sin(spin)) ** 2) * v * on; add(fire, .36); add(band(noise(), 60, 260) * (.5 + .5 * sin(spin * .5)) * v * on, .26)
f_ = 180 + 620 * v ** 2; add((sin(pi2 * np.cumsum(f_) / SR) + .5 * sin(pi2 * np.cumsum(f_ * 1.498) / SR)) * v ** 1.6 * on * (1 + .5 * sin(spin)), .10); sparks(3.1, 4.16, 130, .16, 2500, 9000, .6); cloth(3.45, .65, .12, .3)
cut(4.17, .05, .0)
# 4b. darkness. Only the ring, far away as if under water, one beat of a heart, one indrawn breath
on = (t > 4.17) * (t < 4.385); add(band(noise(), 200, 700) * np.maximum(0, sin(pi2 * 41 * t)) * on, .045); boom(4.20, 44, 12, .05, .34, .008); u = np.clip((t - 4.19) / .195, 0, 1); add(band(noise(), 900, 6000) * u ** 4 * on, .13); cut(4.40, .02, .0)
# 5. the blow, twelve layers in a tenth of a second
add(band(noise() * hit(4.40, .006, .0003), 1800, 11000), .85); add(band(noise() * hit(4.402, .022), 500, 2600), .85, -.15); add(band(noise() * hit(4.405, .05), 160, 900), .80, .15); boom(4.40, 58, 150, .10, .85); boom(4.41, 27, 60, .55, .80)
add(band(noise() * hit(4.425, .012, .0005), 900, 5000), .55, .4); cloth(4.40, .16, .15); add(sum(sin(pi2 * f_ * t) / (1 + i) for i, f_ in enumerate((431, 677, 1093, 1789))) * hit(4.41, .10), .16)
# 5b. light runs through the stone: buzzing, ticking, the mountain cracks, closer and closer together
on = env((0, 0), (4.46, 0), (4.52, .5), (4.88, 1), (4.895, 0), (6, 0)); ph = np.cumsum(98 + 60 * np.clip((t - 4.5) / .4, 0, 1)) / SR; add(band((2 * (ph % 1) - 1) * (.5 + .5 * (r.random(N // 600 + 1).repeat(600)[:N] > .35)), 300, 5200) * on, .26); sparks(4.46, 4.89, 260, .34, 1800, 9500, .7)
for i in range(13): x = 4.50 + .385 * (1 - (1 - i / 13) ** 1.7); add(band(noise() * hit(x, .022, .0005), 260, 3600), .30 + .03 * i, .7 * (-1) ** i)
f_ = 60 + 190 * np.clip((t - 4.5) / .4, 0, 1) ** 2; add(sin(pi2 * np.cumsum(f_) / SR) * on, .22); cut(4.90, .045, .0)
# 5c. the head bursts: a wall of sound, its own low bottom, a cut-off roar, whole rocks that hum past, a long fall into the clouds
boom(4.90, 24, 95, .75, .95); add(np.tanh(2.5 * band(noise() * hit(4.90, .16, .001), 70, 1700)), .95); add(band(noise() * hit(4.90, .05, .0005), 1500, 8000), .55); add(band(noise() * hit(4.95, .55), 110, 900), .60, .2)
u = np.maximum(0, t - 4.93); f_ = 88 - 40 * np.clip(u / .5, 0, 1) + 6 * sin(u * 37); ph = np.cumsum(f_) / SR; saw = 2 * (ph % 1) - 1; add((band(saw, 220, 560) + .8 * band(saw, 850, 1350)) * (1 + .5 * sin(pi2 * 29 * t)) * env((0, 0), (4.93, 0), (5.0, 1), (5.25, .6), (5.5, 0), (6, 0)), .30)
for i, x in enumerate((5.08, 5.21, 5.36, 5.5)): whoosh(x, .30, 240 + 60 * i, 110, .20 - .02 * i, .8 * (-1) ** i)
stones(4.95, 5.95, 170, 130, 1700, .50, .2, .16); add(band(noise(), 28, 130) * env((0, 0), (4.95, 0), (5.2, 1), (5.75, .8), (6, 0)), .32)
# the space between the mountains answers
from numpy.fft import rfft, irfft
n_ = int(1.6 * SR); e_ = r.normal(size=(n_, 2)) * np.exp(-np.arange(n_) / SR * 3.2)[:, None]; e_[:int(.07 * SR)] = 0
for c in (0, 1): w_ = irfft(rfft(out[:, c], N + n_) * rfft(e_[:, c], N + n_))[:N]; w_ = band(w_, 180, 2600); w_ *= np.clip(1 - .93 * ((t > 4.12) & (t < 4.40)) - .9 * ((t > 4.86) & (t < 4.90)), 0, 1); out[:, c] += w_ / (np.abs(w_).max() + 1e-9) * .20
out *= np.interp(t, [0, .04, 5.75, 6], [0, 1, 1, 0])[:, None]; out = np.tanh(out * 1.15); out *= .80 / np.abs(out).max()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", "-", "-af", "loudnorm=I=-14:TP=-1.2:LRA=14", "-ar", str(SR), sys.argv[1]], input=out.astype(np.float32).tobytes())
