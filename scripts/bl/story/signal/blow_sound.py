"""The mighty blow, built in layers: python3 blow_sound.py <sfx dir> <out.npz> [test.wav]
charge -> a blink of silence -> crack + fist + explosion -> the big low hit that rolls for seconds, thunder and debris wide on both sides.
low (under 170 Hz) and top are kept apart: under the narrator only the top steps back, the ground goes on shaking."""
import sys, subprocess, numpy as np
from scipy.signal import butter, sosfiltfilt, fftconvolve
SR = 48000; HIT = 1.25; N = int(7.0 * SR); r = np.random.default_rng(5)
load = lambda p: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).astype(float)
nm = lambda x: x / (np.abs(x).max() + 1e-9); lp = lambda x, f: sosfiltfilt(butter(4, f, fs=SR, output="sos"), x); hp = lambda x, f: sosfiltfilt(butter(4, f, "highpass", fs=SR, output="sos"), x); dr = lambda x, k: np.tanh(nm(x) * k)


def onset(x):
    e = np.convolve(np.abs(x), np.ones(480) / 480, "same"); return max(0, int(np.argmax(e > .55 * e[:int(3 * SR)].max())) - 480)


def make(sfx):
    s = lambda n: load("%s/%s.wav" % (sfx, n)); from_hit = lambda x: x[onset(x):]; M = np.zeros(N); S = [np.zeros(N), np.zeros(N)]; t = np.arange(N) / SR - HIT
    def put(b, x, at, g):
        i = int((HIT + at) * SR); x = x[max(0, -i):]; i = max(0, i); n = min(len(x), N - i); b[i:i + n] += x[:n] * g
    sp = lambda x, v: np.interp(np.arange(0, len(x) - 1, v), np.arange(len(x)), x)
    # before
    c = nm(s("k_charge")); k = int(1.15 * SR); c = c[int(1.05 * SR):][:k]; c = np.pad(c, (k - len(c), 0)) if len(c) < k else c; u = np.linspace(0, 1, k); M_pre = np.zeros(N); put(M_pre, c * u ** 1.6, -1.15 - .05, .55)
    w = 2 * np.pi * np.cumsum(36 + 60 * u ** 2) / SR; put(M_pre, np.tanh(2.4 * np.sin(w)) * u ** 2.4, -1.15 - .05, .50); q = nm(hp(r.standard_normal(k), 900)) * u ** 5; put(S[0], q, -1.2, .20); put(S[1], np.roll(q, 901), -1.2, .20); M_pre[t > -.05] = 0; S = [np.where(t > -.045, 0, x) for x in S]
    # the blow
    im = nm(from_hit(s("k_impact"))); body = np.zeros(N); put(body, dr(im, 3.0), 0, 1.0); put(body, dr(from_hit(s("k_sub1")), 2.2), .0, .55); put(body, dr(s("k_reveal"), 2.0), .02, .50); put(body, dr(from_hit(s("k_sub3")), 2), .10, .35)
    crack = np.zeros(N); put(crack, dr(from_hit(s("fist")), 4), 0, .80); put(crack, dr(sp(from_hit(s("exp1")), .7), 3), .015, .80); put(crack, dr(hp(from_hit(s("k_cargo")[int(.2 * SR):]), 300), 2), 0, .35); put(crack, dr(from_hit(s("k_thunder1")), 3), .01, .6)
    n = int(.03 * SR); put(crack, nm(hp(r.standard_normal(n), 1800)) * np.exp(-np.arange(n) / SR * 170), 0, .9)
    wide = np.zeros(N); put(wide, dr(from_hit(s("k_thunder2")), 2.5), .05, .75); put(wide, dr(sp(s("quake"), .9), 2), .25, .40); put(wide, dr(from_hit(s("exps")), 2.5), .12, .55); put(wide, dr(s("sand"), 1.5), .40, .25)
    out = []
    for j in (0, 1):                                                         # two different halls, one for each ear
        L = int(1.9 * SR); g = np.random.default_rng(31 + j); ir = hp(lp(g.standard_normal(L), 5200), 130) * np.exp(-np.arange(L) / SR * 3.0); ir[:int((.008 + .011 * j) * SR)] = 0; ir /= np.sqrt((ir ** 2).sum()); d = int(.013 * SR) * j
        out.append(crack * .9 + .55 * np.roll(wide, d) + .85 * fftconvolve(crack * .55 + wide, ir)[:N] + S[j])
    low = lp(body + .5 * crack, 170) + lp(M_pre, 170); top = [x - lp(x, 170) + (body - lp(body, 170)) * .8 + (M_pre - lp(M_pre, 170)) for x in out]
    a = np.maximum(0, t); low = np.tanh(nm(low) * 2.1) * np.where(t < 0, 1, .62 + .38 * np.exp(-a * 3)) * np.clip((5.2 - t) / 2.4, 0, 1); k = max(np.abs(x).max() for x in top); top = [np.tanh(x / k * 2.4) * np.exp(-np.maximum(0, a - .25) * 1.1) for x in top]
    return low, top


def push(m, blows, top=.86, sr=SR):
    """the first third of a second of every blow is pressed dense and loud, as in the cinema; the rest keeps its shape. blows: (time, force)"""
    t = np.arange(len(m)) / sr
    for at, g in blows:
        w = np.clip((t - at + .004) / .004, 0, 1) * np.clip((at + .85 - t) / .55, 0, 1); i = w > 0; k = 1 + 2.4 * g * w[i][:, None]; m[i] = (1 - w[i][:, None]) * m[i] + w[i][:, None] * top * np.tanh(m[i] * k / top)
    return m


if __name__ == "__main__":
    low, top = make(sys.argv[1]); np.savez(sys.argv[2], low=low, l=top[0], r=top[1], hit=HIT)
    if len(sys.argv) > 3:
        import scipy.io.wavfile as W
        x = np.stack([low * .62 + q * .42 for q in top], 1); print("peak", np.abs(x).max()); W.write(sys.argv[3], SR, (np.clip(x, -1, 1) * 32767).astype(np.int16))
