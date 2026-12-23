"""Sound for blast: run-up, hit, ground splitting, pressure wave, houses bursting, then hush. usage: python3 blast_mix.py out.wav"""
import sys, wave
import numpy as np
from scipy.signal import butter, sosfilt
SR = 48000; D = 6.4; TI = 1.2; rng = np.random.default_rng(3)
buf = np.zeros(int(SR * D))
T = lambda d: np.arange(int(d * SR)) / SR
F = lambda x, f, k: sosfilt(butter(4, f, k, fs=SR, output="sos"), x)
nz = lambda d: rng.standard_normal(int(d * SR))
nm = lambda a: a / (np.abs(a).max() + 1e-9)


def put(x, at, g=1.0):
    i = int(at * SR); n = min(len(x), len(buf) - i)
    if n > 0:
        buf[i:i + n] += x[:n] * g


def whoosh(d, lo, hi):
    t = T(d); return nm(F(nz(d), [lo, hi], "bandpass") * np.sin(np.pi * t / d) ** 2)


def boom(f0, f1, dec, d=2.5):
    t = T(d); s = np.sin(2 * np.pi * np.cumsum(f1 + (f0 - f1) * np.exp(-t * 7)) / SR) * np.exp(-t * dec)
    return nm(np.tanh(2.2 * (s + F(nz(d), 350, "lowpass") * np.exp(-t * 5) * .8)))


def crunch(d, dens, lo=300, dec=2.5):
    a = np.zeros(int(d * SR))
    for _ in range(int(dens * d)):
        i = rng.integers(0, len(a) - 900); L = int(rng.integers(60, 800)); a[i:i + L] += rng.standard_normal(L) * np.exp(-np.arange(L) / rng.uniform(15, 160)) * rng.uniform(.2, 1)
    return nm(F(a, lo, "highpass") * np.exp(-T(d) * dec))


def thud(f):
    t = T(.35); return nm(np.sin(2 * np.pi * np.cumsum(f * np.exp(-t * 9) + 35) / SR) * np.exp(-t * 13) + F(nz(.35), 900, "lowpass") * np.exp(-t * 28) * .7)


def tink():
    t = T(.22); f = rng.uniform(2600, 7500); return np.sin(2 * np.pi * f * t) * np.exp(-t * rng.uniform(18, 40)) + F(nz(.22), 4000, "highpass") * np.exp(-t * 60) * .5


# cheering crowd that is cut off by the blow
t = T(TI + .1); ch = sum(F(nz(TI + .1), [f * .85, f * 1.2], "bandpass") * (.6 + .4 * np.sin(2 * np.pi * (r * t + p))) for f, r, p in ((420, 2.1, 0), (700, 2.7, .3), (1150, 3.3, .6), (1900, 2.4, .8)))
put(nm(ch), 0, .16)
for at, g in ((.16, .22), (.45, .5), (.80, .45), (1.10, .8)):                 # his steps
    put(thud(90), at, g)
put(whoosh(.45, 180, 1400), .12, .28)                                      # wind-up
put(whoosh(.34, 500, 7000), TI - .27, .95)                                  # the fist
# BANG: a breath of silence, then everything
i0, i1 = int((TI - .035) * SR), int(TI * SR); buf[i0:i1] *= np.linspace(1, 0, i1 - i0)
t = T(.3); put(nm(F(nz(.3), 700, "highpass") * np.exp(-t * 48) + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 26)), TI, 1.3)
put(boom(150, 34, 1.7), TI, 1.7); put(boom(75, 27, 1.0, 3.2), TI + .03, 1.0)
put(crunch(1.5, 1100, 250, 2.0), TI + .05, .95)                               # the road splits
for k in range(16):
    put(thud(rng.uniform(60, 140)), TI + .08 + k * .055 + rng.uniform(0, .03), rng.uniform(.2, .5))
# pressure wave
d = 3.4; t = T(d); w = F(nz(d), [120, 900], "bandpass") * (np.minimum(1, t / .18) * np.exp(-t * .75)) * (1 + .4 * np.sin(2 * np.pi * 5.3 * t)); put(nm(w), TI + .10, .75)
w = F(nz(d), [900, 4200], "bandpass") * (np.minimum(1, t / .3) * np.exp(-t * 1.2)); put(nm(w), TI + .16, .32)
# windows, then the houses (screen time of the wide shot starts at 1.93 with tau .10)
H = 1.93 + .52
for k in range(260):
    put(tink(), H - .05 + rng.gamma(2, .22), rng.uniform(.05, .2))
put(boom(95, 30, 1.5), H, 1.15); put(boom(120, 36, 2.0), H + .22, .8); put(boom(80, 28, 1.6), H + .5, .8)
put(crunch(2.6, 1500, 160, 1.0), H, .95)
for k in range(70):
    put(thud(rng.uniform(45, 170)), H + .15 + rng.gamma(2.2, .42), rng.uniform(.12, .5))
put(nm(F(nz(3.2), 160, "lowpass") * np.exp(-T(3.2) * .8)), H - .1, .9)
# his face: the world drops out, ringing ears and a heartbeat
a, b = 4.13, 5.0; t_ = np.arange(len(buf)) / SR
g = 1 - .72 * np.clip((t_ - a) / .08, 0, 1) * np.clip((b + .25 - t_) / .25, 0, 1); low = F(buf, 420, "lowpass"); buf = buf * g + low * (1 - g) * .6
t = T(1.0); put((np.sin(2 * np.pi * 3150 * t) + .5 * np.sin(2 * np.pi * 3168 * t)) * np.minimum(1, t / .05) * np.exp(-t * 1.8), a, .05)
for at in (4.22, 4.42, 4.76, 4.94):
    x = T(.3); put(np.sin(2 * np.pi * np.cumsum(58 * np.exp(-x * 6) + 40) / SR) * np.exp(-x * 12), at, 1.0)
for k in range(46):                                                       # last bricks
    put(thud(rng.uniform(70, 200)), 5.0 + rng.uniform(0, 1.25), rng.uniform(.06, .26))
for k in range(40):
    put(tink(), 5.0 + rng.uniform(0, 1.2), rng.uniform(.02, .07))
put(nm(F(nz(1.4), [200, 900], "bandpass") * np.minimum(1, T(1.4) / .2)), 5.0, .14)
x = np.tanh(buf * .8); x *= np.minimum(1, (D - t_) / .25); dl = int(.011 * SR); R = np.concatenate([np.zeros(dl), F(x, 500, "highpass")[:-dl]])
st = np.stack([x + .18 * R, x - .18 * R], 1); st = st / np.abs(st).max() * .93
w = wave.open(sys.argv[1], "w"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype("<i2").tobytes()); w.close(); print("MIXOK")
