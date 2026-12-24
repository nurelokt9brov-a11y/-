"""python3 street_mix.py <narr1.mp3> <sfx dir> <out.wav> : sound of the city (voice, street life, scanner, a jump sound on every number, light walking music)"""
import os, sys, subprocess, numpy as np
from scipy.signal import butter, sosfilt
import scipy.io.wavfile as W
N0, END, SR = 14.92, 14.20, 48000                                            # the hall starts at 29.10
C = [q - N0 for q in (14.92, 16.55, 18.22, 20.68, 22.54, 24.58, 26.75, 29.12)]
N = int(END * SR); rng = np.random.default_rng(3); SX = sys.argv[2]; tt = np.arange(N) / SR


def load(p):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout; return np.frombuffer(r, np.float32).astype(float)


flt = lambda x, f, kind: sosfilt(butter(2, f, kind, fs=SR, output="sos"), x); nrm = lambda x: x / (np.abs(x).max() + 1e-9); T = lambda d: np.arange(int(d * SR)) / SR
sx = lambda n: load(os.path.join(SX, "st_%s.wav" % n)); m2f = lambda m: 440 * 2 ** ((m - 69) / 12)


def put(b, x, at, g=1.0, pan=0.0):
    i = int(max(0, at) * SR); n = min(len(x), len(b) - i)
    if n > 0:
        b[i:i + n, 0] += x[:n] * g * (1 - max(0, pan)); b[i:i + n, 1] += x[:n] * g * (1 + min(0, pan))


def loop(x, n):
    """a bed longer than its recording: repeats overlap by .6 s"""
    k = int(.6 * SR); x = x / (np.sqrt((x ** 2).mean()) + 1e-9); w = np.ones(len(x)); w[:k] = np.sqrt(np.linspace(0, 1, k)); w[-k:] = np.sqrt(np.linspace(1, 0, k)); out = np.zeros(n + len(x)); i = -k
    while i < n:
        a = max(0, i); out[a:i + len(x)] += (x * w)[a - i:]; i += len(x) - k
    return out[:n]


vo, mu, fx = (np.zeros((N, 2)) for _ in range(3)); v = load(sys.argv[1])[int(N0 * SR):int(29.22 * SR)]; v = v[:N] * np.clip(np.arange(min(len(v), N)) / 480, 0, 1); f = v[np.abs(v) > .02]; put(vo, v * .16 / np.sqrt((f ** 2).mean()), 0)
cur = lambda *k: np.interp(tt, [q[0] for q in k], [q[1] for q in k])
near = cur((0, 1), (C[1] - .05, 1), (C[1] + .05, .45), (C[2] - .05, .45), (C[2] + .05, .8), (C[5] - .05, .9), (C[5] + .05, .12), (C[6] - .05, .12), (C[6] + .05, .9), (END - .3, .9), (END, 0))
put(fx, loop(sx("city"), N) * near, 0, .016, -.2); put(fx, loop(sx("murmur"), N) * near, 0, .013, .2); put(fx, loop(sx("feet"), N) * near, 0, .013)
up = cur((0, .35), (C[1], .2), (C[5] - .05, .25), (C[5] + .05, 1), (C[6] - .05, 1), (C[6] + .1, .25), (END, 0)); put(fx, loop(sx("birds"), N) * up, 0, .010, .3)
wind = flt(rng.standard_normal(N), [180, 900], "bandpass"); wind *= (1 + .5 * np.sin(2 * np.pi * .45 * tt)) * cur((0, 0), (C[5] - .05, 0), (C[5] + .15, 1), (C[6] - .1, 1), (C[6] + .05, 0), (END, 0)); put(fx, nrm(wind), 0, .045)
beep = lambda f, d: np.sin(2 * np.pi * f * T(d)) * np.clip(T(d) / .004, 0, 1) * np.clip((d - T(d)) / .02, 0, 1)
for k in range(8):                                                           # the display counts, then settles
    put(fx, beep(760 + 45 * k, .028), 16.85 - N0 + k * .072, .028, .15 * (-1) ** k)
put(fx, beep(1320, .07), 17.42 - N0, .06); put(fx, beep(1760, .14), 17.42 - N0 + .08, .06)
pop_, ding, whoosh = nrm(sx("pop")), nrm(sx("ding")), nrm(load(os.path.join(SX, "whoosh.wav")))
for at, g, st in ((18.94, 1, 1.0), (20.82, .85, .80), (22.70, 1, 1.0), (24.76, 1.1, 1.26)):   # every number jumps out; bigger numbers ring higher
    n = int(len(ding) / st); d_ = np.interp(np.linspace(0, len(ding) - 1, n), np.arange(len(ding)), ding); put(fx, pop_, at - N0, .17 * g); put(fx, d_, at - N0 + .03, .085 * g)
for k in (1, 3, 4, 5, 6):
    put(fx, whoosh, C[k] - .12, .05, (-.4, .4)[k % 2])
box, step = nrm(sx("box")), nrm(sx("step")[:int(.45 * SR)] if True else 0)
put(fx, box, C[3] + .12, .10, .2)
thud = lambda: nrm(flt(rng.standard_normal(int(.16 * SR)), [80, 1100], "bandpass") * np.exp(-T(.16) * 36) + .7 * np.sin(2 * np.pi * 72 * T(.16)) * np.exp(-T(.16) * 26))
for k in range(4):                                                           # the heavy walk of the carrier: a foot every 8 drawings
    put(fx, thud(), C[3] + (5 + 8 * k) / 15 - .05, .11, -.1)
hit = nrm(np.sin(2 * np.pi * (55 * T(.7) + 5 * (1 - np.exp(-T(.7) * 18)))) * np.exp(-T(.7) * 6)); put(fx, hit, C[4], .15); put(fx, hit, C[6], .17)
# music: a light walking pulse (plucked fifths), brighter for the tower, darker for the three gates
BPM = 60 / .46


def pluck(m, at, g, pan=0, d=1.1, br=3.2):
    t = T(d); put(mu, sum(a * np.sin(2 * np.pi * m2f(m) * k * t) * np.exp(-t * (br + 1.6 * k)) for k, a in ((1, 1), (2, .45), (3, .2), (4, .08))) * np.clip(t / .004, 0, 1), at, g, pan)


def pad(notes, a, b, g, lo=1100):
    t = T(b - a); e = np.clip(t / .5, 0, 1) * np.clip((b - a - t) / .5, 0, 1); x = sum(np.sin(2 * np.pi * m2f(m + dt) * t) + .3 * np.sin(4 * np.pi * m2f(m + dt) * t) for m in notes for dt in (-.06, .06)); put(mu, flt(x, lo, "low") * e, a, g)


HARM = ((0, C[2], (50, 57, 62, 66)), (C[2], C[3], (55, 59, 62, 67)), (C[3], C[4], (47, 54, 59, 62)), (C[4], C[5], (52, 55, 59, 64)), (C[5], C[6], (50, 57, 62, 69)), (C[6], END, (46, 53, 58, 61)))
for a, b, ch in HARM:
    pad(ch, max(0, a - .2), min(END, b + .3), .0085 if ch[0] != 46 else .011, 1500 if ch[0] == 50 else 1000)
q = 0
while q * .23 < END - .4:
    t0 = q * .23; ch = next(h for a, b, h in HARM if a <= t0 < b); pluck(ch[(0, 2, 1, 3, 2, 1, 3, 2)[q % 8]] + 12, t0, .030 if q % 2 == 0 else .019, (-.3, .3)[q % 2]); q % 4 == 0 and pluck(ch[0] - 12, t0, .055, 0, .8, 4); q += 1
env = np.abs(vo).max(1); k = int(.12 * SR); env = np.convolve(env, np.ones(k) / k, "same"); q = np.clip(env / .06, 0, 1)[:, None]; mu *= 1 - .40 * q; fx *= 1 - .25 * q
x = vo + mu + fx; print("PEAK %.2f voice/bed %.1f dB" % (np.abs(x).max(), 20 * np.log10(np.sqrt((vo ** 2).mean()) / np.sqrt(((mu + fx) ** 2).mean())))); x *= min(1, .97 / np.abs(x).max()); W.write(sys.argv[3], SR, (np.clip(x, -1, 1) * 32767).astype(np.int16))
