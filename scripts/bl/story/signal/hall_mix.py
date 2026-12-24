"""python3 hall_mix.py <narr1.mp3> <sfx dir> <out.wav> : sound of the ceremony (voice, hall, scanner, laughter, one pair of hands)"""
import os, sys, subprocess, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
import scipy.io.wavfile as W
from hall_anim import N0, END, CUTS, CLOSE, BEEP, Z1, PULL2, Z2, FPS, fr
SR = 48000; N = int(END * SR); rng = np.random.default_rng(7); SX = sys.argv[2]


def load(p):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout; return np.frombuffer(r, np.float32).astype(float)


def bp(x, a, b):
    return sosfilt(butter(2, [a, b], "bandpass", fs=SR, output="sos"), x)


def lp(x, f):
    return sosfilt(butter(2, f, "lowpass", fs=SR, output="sos"), x)


def put(b, x, at, g=1.0, pan=0.0):
    i = int(at * SR); n = min(len(x), len(b) - i)
    if n > 0:
        b[i:i + n, 0] += x[:n] * g * (1 - max(0, pan)); b[i:i + n, 1] += x[:n] * g * (1 + min(0, pan))


def rms(x):
    f = x[np.abs(x) > .02]; return np.sqrt((f ** 2).mean())


T = lambda d: np.arange(int(d * SR)) / SR
nrm = lambda x: x / (np.abs(x).max() + 1e-9)
fade = lambda x, a=.01, b=.05: x * np.clip(np.arange(len(x)) / (a * SR), 0, 1) * np.clip((len(x) - np.arange(len(x))) / (b * SR), 0, 1)
vo, mu, fx = (np.zeros((N, 2)) for _ in range(3)); n1 = load(sys.argv[1]); a = int(N0 * SR); v = fade(n1[a:a + N]); put(vo, v * .16 / rms(v), 0); tt = np.arange(N) / SR
# a big room full of people: many soft voices far away; it hushes when the scanner beeps
mur = np.zeros(N)
for k in range(26):
    f = rng.uniform(170, 520); m = lp(np.abs(rng.standard_normal(N)), rng.uniform(2.5, 5)); m = np.clip((m - m.mean()) / m.std(), 0, 3); mur += bp(rng.standard_normal(N), f, f * 1.7) * m
hush = np.interp(tt, [0, 1.6, 3.4, 5.2, 6.1, 7.4, 8.4, 9.1, 9.6, 12.2, END], [1, 1.15, .8, .7, .22, .75, .5, .12, .10, .08, 0]); put(fx, nrm(mur) * hush, 0, .085)
hall_ir = rng.standard_normal(int(1.5 * SR)) * np.exp(-T(1.5) * 4.2); hall_ir = lp(hall_ir, 4500); hall_ir /= np.sqrt((hall_ir ** 2).sum())
wet = lambda x, k=.35: (lambda y: y + 0)(np.concatenate([x, np.zeros(len(hall_ir) - 1)]) + k * fftconvolve(x, hall_ir))
step = lambda s: nrm(bp(rng.standard_normal(int(.16 * SR)), 90, 1500) * np.exp(-T(.16) * 38) + .8 * np.sin(2 * np.pi * (74 + 6 * s) * T(.16)) * np.exp(-T(.16) * 28))
for k in range(1, 6):                                                        # a foot lands every .62 m of the walk (start .15 m, 1.28 m/s)
    at = (.62 * k - .31 - .15) / 1.28
    if 0 <= at < CUTS[1]:
        put(fx, wet(step(k % 2), .5), at, .10, -.35 + .10 * k)
servo = np.sin(2 * np.pi * np.cumsum(np.interp(T(.5), [0, .5], [240, 520])) / SR) * .5 + bp(rng.standard_normal(int(.5 * SR)), 900, 2600) * .5; put(fx, fade(servo, .05, .03), CLOSE - .5, .026)
clack = nrm(bp(rng.standard_normal(int(.2 * SR)), 1200, 7000) * np.exp(-T(.2) * 60) + sum(np.sin(2 * np.pi * f * T(.2)) * np.exp(-T(.2) * q) * g for f, q, g in ((140, 26, .9), (1870, 34, .25), (3120, 45, .15)))); put(fx, wet(clack, .3), CLOSE, .26); put(fx, clack[::1] * .4, CLOSE + .07, .16)
beep = lambda f, d: fade(np.sin(2 * np.pi * f * T(d)) + .25 * np.sin(4 * np.pi * f * T(d)), .004, .02)
for at in (BEEP, BEEP + .16):
    put(fx, wet(beep(1320, .09), .3), at, .075)
for a0, b0 in ((BEEP + .34, Z1), (PULL2 + .17, Z2)):                         # digits race: ticks that come faster and higher
    n = int((b0 - a0) * FPS / 1)
    for q in range(n):
        put(fx, beep(640 + 22 * q, .022), a0 + q * (b0 - a0) / n, .026 + .016 * q / n, .15 * (-1) ** q)
lever = nrm(np.sin(2 * np.pi * 92 * T(.28)) * np.exp(-T(.28) * 17) + bp(rng.standard_normal(int(.28 * SR)), 500, 3800) * np.exp(-T(.28) * 40) * .8); put(fx, wet(lever, .35), PULL2 + .12, .20, .2); put(fx, wet(lever, .3), BEEP + .02, .09, .2)
buzz = nrm(load(os.path.join(SX, "buzz.wav")))
for at, g in ((Z1, 1.0), (Z2, .8)):                                          # the number lands: deep hit, buzzer far back in the room
    t = T(1.3); hit = np.sin(2 * np.pi * (46 * t + 9 * (1 - np.exp(-t * 16)))) * np.exp(-t * 3.6) + .30 * bp(rng.standard_normal(len(t)), 60, 420) * np.exp(-t * 9); put(fx, wet(nrm(hit), .4), at - .02, .30 * g); put(fx, wet(lp(buzz, 3200), .5), at, .055 * g)
heart = nrm(np.sin(2 * np.pi * 52 * T(.22)) * np.exp(-T(.22) * 19))
for b in range(3):                                                           # his heart while nobody says a word
    put(fx, heart, CUTS[5] + .15 + b * .78, .20); put(fx, heart, CUTS[5] + .37 + b * .78, .13)
# laughter: the whole hall, then dull and far away while only her hands are clear
L1, L2, L3 = (nrm(load(os.path.join(SX, "laugh%d.wav" % k))) for k in (1, 2, 3)); la = np.zeros((N, 2)); s0 = CUTS[6] - .10
put(la, L1, s0, .62, -.35); put(la, L2, s0 + .12, .55, .35); put(la, L3, s0 + .35, .35, .1); far = np.stack([lp(la[:, c], 620) for c in (0, 1)], 1); w = np.clip((tt - CUTS[7] + .05) / .25, 0, 1)[:, None]; la = la * (1 - w) + far * w * .55; la *= np.clip((END - tt) / .5, 0, 1)[:, None]; fx += la * .20
cl = nrm(load(os.path.join(SX, "clap.wav"))); cl = nrm(cl + .0)
for i in range(fr(CUTS[7]), fr(END)):
    if i % 4 == 2:                                                           # the drawing on which the palms meet
        put(fx, wet(cl * rng.uniform(.8, 1.0), .22), i / FPS, .17, rng.uniform(-.08, .08))
# music: a held breath in minor, silence for the zero, one small warm chord for Mia
m2f = lambda m: 440 * 2 ** ((m - 69) / 12)


def pad(notes, a, b, g, lo=900):
    t = T(b - a); e = np.clip(t / .9, 0, 1) * np.clip((b - a - t) / .7, 0, 1); x = sum(np.sin(2 * np.pi * m2f(m + dt) * t) + .35 * np.sin(4 * np.pi * m2f(m + dt) * t) for m in notes for dt in (-.07, .07)); put(mu, lp(x, lo) * e, a, g)


pad((45, 52, 57, 60), 0, CUTS[2] + .6, .020); pad((41, 53, 57, 60), CUTS[2], Z1 + .05, .021); pad((40, 52, 56, 59), Z1 + .3, Z2 + .05, .019); pad((45, 52, 60), CUTS[5] - .2, CUTS[6] + .1, .017)
for q, m in enumerate((65, 69, 72, 76, 77, 81)):
    t = T(2.4); put(mu, sum(g * np.sin(2 * np.pi * m2f(m) * k * t) * np.exp(-t * (1.2 + k)) for k, g in ((1, 1), (2, .4), (3, .12))) * np.clip(t / .006, 0, 1), CUTS[7] + .15 + q * .52, .055, (-.2, .2)[q % 2])
pad((53, 60, 65, 69), CUTS[7] - .1, END, .013, 1400)
env = np.abs(vo).max(1); k = int(.12 * SR); env = np.convolve(env, np.ones(k) / k, "same"); q = np.clip(env / .06, 0, 1)[:, None]; mu *= 1 - .40 * q; fx *= 1 - .28 * q
x = vo + mu + fx; print("PEAK %.2f voice/bed %.1f dB" % (np.abs(x).max(), 20 * np.log10(np.sqrt((vo ** 2).mean()) / np.sqrt(((mu + fx) ** 2).mean())))); x *= min(1, .97 / np.abs(x).max()); W.write(sys.argv[3], SR, (np.clip(x, -1, 1) * 32767).astype(np.int16))
