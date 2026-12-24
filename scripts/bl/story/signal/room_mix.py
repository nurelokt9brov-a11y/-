"""python3 room_mix.py <narr1.mp3> <mia1.mp3> <out.wav> : sound of the bedroom scene (voices, warm music, marker, paper, room)"""
import sys, subprocess, numpy as np
from scipy.signal import butter, sosfilt
import scipy.io.wavfile as W
from room_anim import MIA0, NAR0, NCUT, END, CUTS
SR = 48000; N = int(END * SR); rng = np.random.default_rng(4)


def load(p):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout; return np.frombuffer(r, np.float32).astype(float)


def bp(x, a, b):
    return sosfilt(butter(2, [a, b], "bandpass", fs=SR, output="sos"), x)


def put(b, x, at, g=1.0, pan=0.0):
    i = int(at * SR); n = min(len(x), len(b) - i)
    if n > 0:
        b[i:i + n, 0] += x[:n] * g * (1 - max(0, pan)); b[i:i + n, 1] += x[:n] * g * (1 + min(0, pan))


def rms(x):
    f = x[np.abs(x) > .02]; return np.sqrt((f ** 2).mean())


vo, mu, fx = (np.zeros((N, 2)) for _ in range(3)); n1, m1 = load(sys.argv[1]), load(sys.argv[2]); fade = lambda x, a=.01, b=.05: x * np.clip(np.arange(len(x)) / (a * SR), 0, 1) * np.clip((len(x) - np.arange(len(x))) / (b * SR), 0, 1)
nv = fade(n1[int(NCUT * SR):]); put(vo, m1 * .16 / rms(m1), MIA0); put(vo, nv * .16 / rms(nv), NAR0)


def piano(f, d=2.6, v=1.0):                                                  # felt piano: soft hammer, few partials
    t = np.arange(int(d * SR)) / SR; x = sum(a * np.sin(2 * np.pi * f * k * (1 + .0004 * k * k) * t) * np.exp(-t * (1.1 + .9 * k)) for k, a in ((1, 1), (2, .42), (3, .16), (4, .07))); x += bp(rng.standard_normal(len(t)), 300, 1400) * np.exp(-t * 60) * .10
    return x * np.clip(t / .008, 0, 1) * np.clip((d - t) / .3, 0, 1) * v


m2f = lambda m: 440 * 2 ** ((m - 69) / 12); beat = END / 16
for b, ch in enumerate(((53, 60, 64, 69), (55, 59, 62, 67), (52, 59, 64, 67), (57, 60, 64, 72))):                  # F G Em Am, one bar each
    for j, k in enumerate((0, 1, 2, 3)):
        put(mu, piano(m2f(ch[k] + (12 if j == 3 else 0)), v=.8 if j == 0 else .55), (b * 4 + j) * beat, .10, (-.3, .1, .3, -.1)[j])
    t = np.arange(int((4 * beat + 1.2) * SR)) / SR; e = np.clip(t / 1.0, 0, 1) * np.clip((t[-1] - t) / 1.2, 0, 1)
    for q, m in enumerate(ch):
        for dt in (-.12, .12):
            put(mu, np.sin(2 * np.pi * m2f(m + dt) * t) * e, b * 4 * beat, .010, dt * 4)
air = bp(rng.standard_normal(N), 90, 700); put(fx, air, 0, .0035); t = np.arange(N) / SR                          # quiet room
for k in range(5):                                                           # two birds outside the window, far away
    a = (.5, 2.7, 4.4, 5.2, 7.9)[k]
    for r in range(3):
        tt = np.arange(int(.07 * SR)) / SR; put(fx, np.sin(2 * np.pi * (3300 + 500 * k % 900 + 5200 * tt) * tt) * np.sin(np.pi * tt / .07) ** 2, a + r * .11, .010, .6)
for a, b in ((.1, 2.1), (CUTS[2] + .1, CUTS[2] + 1.75)):                     # felt marker on a smooth head
    n = int((b - a) * SR); tt = np.arange(n) / SR; s = bp(rng.standard_normal(n), 1800, 5200) * (.45 + .55 * np.abs(np.sin(2 * np.pi * 2.3 * tt))) ; put(fx, fade(s, .05, .1), a, .020, -.1)
for q in range(14):                                                          # sheets land on the wall: flick + tap of the pin
    tt = np.arange(int(.12 * SR)) / SR; s = bp(rng.standard_normal(len(tt)), 900, 6500) * np.exp(-tt * 45) * .6 + np.sin(2 * np.pi * (190 + 14 * (q % 5)) * tt) * np.exp(-tt * 55) * .5; put(fx, s, CUTS[3] + .30 + q * .105, .085, -.5 + q / 13)
env = np.abs(vo).max(1); k = int(.12 * SR); env = np.convolve(env, np.ones(k) / k, "same"); duck = 1 - .45 * np.clip(env / .06, 0, 1); mu *= duck[:, None]; mu *= np.clip((END - t) / .7, 0, 1)[:, None]
x = vo + mu * 1.15 + fx; W.write(sys.argv[3], SR, (np.clip(x, -1, 1) * 32767).astype(np.int16))
