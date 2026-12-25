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
# 4. he takes off: a whip crack and a jet, dry and high
add(band(noise() * hit(3.14, .012, .0005), 1500, 9000), .50); add(band(noise() * hit(3.14, .16), 400, 2600), .30, .1); x = np.clip((t - 3.2) / 1.15, 0, 1); add(band(noise(), 500, 3200) * x ** 1.3 * (t > 3.2) * (t < 4.33) * (1 + .4 * sin(t * 60)), .24); f_ = 300 + 900 * x ** 2; add(sin(pi2 * np.cumsum(f_) / SR) * x ** 2 * (t < 4.33) * (t > 3.2), .07); stones(3.45, 4.1, 14, 200, 900, .10, .4, .2); cut(4.40, .10, .0)
# 5. the one blow: a hard crack, then the bottom falls out, the ink moment rings, then the roar and the mountain goes down
add(band(noise() * hit(4.40, .010, .0004), 900, 7000), .80); f_ = 26 + 90 * np.exp(-np.maximum(0, t - 4.40) * 14); add(np.tanh(2.2 * sin(pi2 * np.cumsum(f_) / SR)) * hit(4.40, .55), 1.0); add(band(noise() * (hit(4.42, .05) + .8 * hit(4.53, .06) + .6 * hit(4.61, .10)), 250, 2400), .55, -.1)
u = np.maximum(0, t - 4.42); add(sin(pi2 * 2900 * u) * np.exp(-u * 7) * (t > 4.42), .06)
u = np.maximum(0, t - 4.62); f_ = 72 - 26 * np.clip(u / 1.3, 0, 1) + 4 * sin(u * 31); ph = np.cumsum(f_) / SR; saw = 2 * (ph % 1) - 1; ro = (band(saw, 200, 520) + .8 * band(saw, 800, 1250) + .35 * band(noise(), 200, 900)) * (1 + .5 * sin(pi2 * 27 * t)) * env((0, 0), (4.62, 0), (4.8, 1), (5.3, .8), (5.9, 0), (6, 0)); add(ro, .34)
stones(4.7, 5.95, 150, 90, 1100, .42, .2, .20); add(band(noise(), 28, 130) * env((0, 0), (4.6, 0), (5.0, 1), (5.7, .8), (6, 0)), .45)
out *= np.interp(t, [0, .04, 5.75, 6], [0, 1, 1, 0])[:, None]; out = np.tanh(out * 1.15); out *= .80 / np.abs(out).max()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", "-", "-af", "loudnorm=I=-14:TP=-1.2:LRA=14", "-ar", str(SR), sys.argv[1]], input=out.astype(np.float32).tobytes())
