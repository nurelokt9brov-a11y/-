"""Sound for blast: recorded effects (48 kHz mono c_*.wav in <sfxdir>) over synthesized sub-bass. No glass anywhere.
usage: python3 blast_mix.py <sfxdir> <out.wav>"""
import sys, wave, os
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000; D = 11.9667; TI = 1.2; rng = np.random.default_rng(3)
N = int(SR * D); L, R = np.zeros(N), np.zeros(N)
T = lambda d: np.arange(int(d * SR)) / SR
F = lambda x, f, k: sosfilt(butter(4, f, k, fs=SR, output="sos"), x)
nz = lambda d: rng.standard_normal(int(d * SR))
nm = lambda a: a / (np.abs(a).max() + 1e-9)


def rec(n, speed=1.0, lo=None, hi=None, a=0, b=None, trim=True):
    """recorded effect: slower speed = bigger and heavier"""
    w = wave.open(os.path.join(sys.argv[1], "c_%s.wav" % n)); x = np.frombuffer(w.readframes(w.getnframes()), "<i2") / 32768.
    x = x[int(a * SR):None if b is None else int(b * SR)]
    if trim:                                              # start exactly on the attack
        q = np.abs(x) > .08 * np.abs(x).max(); x = x[max(0, int(q.argmax()) - 60):]
    x = np.interp(np.arange(0, len(x) - 1, speed), np.arange(len(x)), x)
    if lo: x = F(x, lo, "highpass")
    if hi: x = F(x, hi, "lowpass")
    k = min(len(x) // 4, 2400); x[-k:] *= np.linspace(1, 0, k); return nm(x)


def put(x, at, g=1.0, pan=0.0):
    i = int(at * SR); n = min(len(x), N - i)
    if n > 0:
        L[i:i + n] += x[:n] * g * np.sqrt((1 - pan) / 2) * 1.414; R[i:i + n] += x[:n] * g * np.sqrt((1 + pan) / 2) * 1.414


def sub(f0, f1, dec, d=2.5):
    t = T(d); return nm(np.tanh(1.8 * np.sin(2 * np.pi * np.cumsum(f1 + (f0 - f1) * np.exp(-t * 7)) / SR) * np.exp(-t * dec)))


def snap(d=.12):
    t = T(d); return nm(F(nz(d), [500, 3800], "bandpass") * np.exp(-t * 60))


def rumble(d, hi, dec, att=.05):
    t = T(d); return nm(F(nz(d), hi, "lowpass") * np.minimum(1, t / att) * np.exp(-t * dec))


def duck(a, b, g, up_=.25):
    t = np.arange(N) / SR; k = 1 - (1 - g) * np.clip((t - a) / .05, 0, 1) * np.clip((b + up_ - t) / up_, 0, 1); L[:] *= k; R[:] *= k


def stones(at, d, n, g, spd=(.45, 1.0)):
    for _ in range(n):
        put(rec(rng.choice(["rock1", "rock2"]), rng.uniform(*spd), hi=3200), at + rng.gamma(2, d / 5), g * rng.uniform(.3, 1), rng.uniform(-.8, .8))


def blow(at, g, heavy=0.0):
    """a body blow: air, slap, flesh, weight"""
    put(rec("whoosh", 1.15), at - .20, .32 * g); put(snap(), at, .55 * g); put(rec("fist", 1.25 - .25 * heavy), at, 1.0 * g)
    put(rec("exps", 1.2 - .3 * heavy), at, .55 * g); put(sub(130, 45, 7 - 3 * heavy, .8), at, .9 * g)


# --- before: crowd, his run, the swing
c = np.concatenate([rec("cheer", 1, trim=False)[:int(1.3 * SR)]]); put(c, 0, .30, -.3); put(rec("cheer2", .97, trim=False)[:int(1.25 * SR)], 0, .24, .4)
for at, g in ((.16, .28), (.45, .5), (.80, .5), (1.08, .7)):
    put(rec("exps", 1.7, hi=900), at, g * .5); put(rec("rock1", .8, hi=1800), at, g * .16)
put(rec("whoosh", .7), .12, .22); put(rec("whoosh", .62), TI - .36, .8); put(rec("whoosh", 1.0), TI - .20, .7)
i0, i1 = int((TI - .04) * SR), int(TI * SR)
for ch in (L, R):
    ch[i0:i1] *= np.linspace(1, 0, i1 - i0); ch[i1:] = 0      # one breath of silence, then the hit
# --- the blow, the road, the wave
put(snap(.2), TI, .9); put(rec("fist", .8), TI, 1.3); put(rec("exp1", .85), TI, 1.5); put(rec("exp2", .7), TI + .02, .9); put(sub(140, 32, 1.5, 3), TI, 1.5)
put(rec("rock2", .55), TI + .04, .7, -.3); put(rec("rock2", .7), TI + .16, .55, .4); stones(TI + .05, .9, 14, .32)
put(rec("quake", .9), TI + .10, .8); g_ = rec("gust", 1.0, trim=False); g_ = g_ * np.minimum(1, T(3)[:len(g_)] / .25) * np.exp(-T(3)[:len(g_)] * .7); put(g_, TI + .08, .75, -.2); put(rec("gust", .8, trim=False)[:int(2.6 * SR)] * np.exp(-T(2.6) * .8), TI + .15, .5, .4)
put(rec("gasp", 1), TI + .22, .42)
# --- the houses go
H = 2.45
put(rec("exp1", .7), H, 1.35, -.2); put(rec("exp2", .6), H + .20, 1.0, .4); put(rec("exp1", .95), H + .50, .75, -.5); put(rec("exp2", .85), H + .78, .55, .5); put(sub(95, 28, 1.3, 3), H, 1.2)
put(rec("quake", .75), H, 1.0); put(rec("sand", .8)[::-1].copy(), H + .1, .5); put(rumble(3.4, 420, .8, .1), H, .7); stones(H + .1, 2.0, 46, .42, (.35, .8))
# --- his face: the world drops away, only the heart
duck(3.93, 4.78, .22); h_ = rec("heart", 1.35); put(h_[:int(.86 * SR)] * np.minimum(1, (.86 - T(.86)) / .1), 3.95, 1.3)
# --- the grip, down on one knee
put(rec("rock1", .5, hi=1500), 4.98, .4); put(rumble(.9, 220, 2.0, .5), 4.95, .5); put(rec("exps", .75), 5.62, .8); put(rec("rock2", .7, hi=2500), 5.63, .35); put(sub(90, 38, 5, .9), 5.62, .7)
air = rec("gust", .7, trim=False)
for a in (4.8, 8.0):
    put(air * np.minimum(1, np.arange(len(air)) / SR / .6) * np.minimum(1, (len(air) - np.arange(len(air))) / SR / .6), a, .14)
# --- the fight
put(rec("whoosh", .72), 6.383 - .10, .75, .2); put(rec("whoosh", .85), 6.80 - .08, .75, .2)          # two punches that only cut the air
blow(7.183, .85); blow(7.50, .85); blow(7.817, .65, .4); put(rec("sand", 1.6, b=1.2), 7.85, .22)          # third one is stopped by his arm, he slides
blow(8.417, .65, .4); blow(8.65, .9); blow(8.85, .9, .3); blow(9.05, 1.15, .8); put(rec("whoosh", .6), 9.08, .4)
duck(9.12, 9.95, .45, .2)
# --- coiling up: everything is pulled in
d = .66; t = T(d); put(nm(F(nz(d), [90, 700], "bandpass") * (t / d) ** 2.5), 9.42, .5); put(rec("sand", 1.5)[-int(.7 * SR):] * np.linspace(0, 1, int(.7 * SR)) ** 2, 9.42, .35); x = rec("heart", 1.3)[:int(.3 * SR)]; put(x, 9.50, .8); put(x, 9.78, 1.0)
put(rec("whoosh", .6), 10.217 - .30, .9)
i0, i1 = int((10.217 - .035) * SR), int(10.217 * SR)
for ch in (L, R):
    ch[i0:i1] *= np.linspace(1, 0, i1 - i0); ch[i1:] *= .25
# --- the last one
put(snap(.2), 10.217, 1.0); put(rec("fist", .72), 10.217, 1.4); put(rec("exp1", .75), 10.217, 1.6); put(rec("exp2", .75), 10.24, .9); put(sub(150, 30, 1.4, 1.7), 10.217, 1.6); put(rec("whoosh", .4), 10.36, .7, .5)
put(rec("exp2", .9), 10.95, 1.0, .5); put(rec("quake", 1.3), 10.95, .45, .5); stones(10.97, .6, 16, .32); put(rec("sand", 1.6, b=1.0)[::-1].copy(), 11.0, .22, .5)
# --- a little room, soft limiter
ir = nz(.9) * np.exp(-T(.9) * 7); ir = F(ir, [150, 3500], "bandpass"); ir /= np.sqrt((ir ** 2).sum())
t_ = np.arange(N) / SR; out = []
for ch, sd in ((L, 0), (R, 1)):
    wet = fftconvolve(F(ch, 120, "highpass"), np.roll(ir, sd * 311))[:N]; x = ch + .16 * wet; x = x - .62 * F(x, 95, "lowpass") + 1.5 * F(x, [260, 3200], "bandpass")      # audible on a phone speaker too
    x = np.tanh(x * .55)
    out.append(x * np.minimum(1, (D - t_) / .35))
st = np.stack(out, 1); st = st / np.abs(st).max() * .72
w = wave.open(sys.argv[2], "w"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype("<i2").tobytes()); w.close()
e = [float(np.sqrt((st[i:i + SR // 5] ** 2).mean())) for i in range(0, N, SR // 5)]; print("MIXOK", " ".join("%.1f:%d" % (i / 5, 20 * np.log10(v + 1e-6)) for i, v in enumerate(e)))
