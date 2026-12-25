"""python3 p2_mix.py <narr2.mp3> <sfx dir> <out.wav> : sound of part 2 (47.05 s)"""
import sys, subprocess, numpy as np
VO, SFX, OUT_ = sys.argv[1:4]; sys.argv = ["x", SFX, OUT_]
exec(open(__file__.replace("p2_mix", "blast_mix")).read().split("# --- before")[0].replace("D = 11.9667", "D = 47.0667"))
import scipy.io.wavfile as W
load = lambda p: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).astype(float)
sx = lambda n: load("%s/%s.wav" % (SFX, n)); m2f = lambda m: 440 * 2 ** ((m - 69) / 12); tt = np.arange(N) / SR; RMS = lambda x: x / (np.sqrt((x ** 2).mean()) + 1e-9)


def bed(name, a, b, g, pan=0, lo=None):
    """a recording repeated without seams between two moments"""
    x = RMS(sx(name)); n = int((b - a) * SR); k = min(int(.5 * SR), len(x) // 4); w = np.ones(len(x)); w[:k] = np.sqrt(np.linspace(0, 1, k)); w[-k:] = np.sqrt(np.linspace(1, 0, k)); o = np.zeros(n + len(x)); i = -k
    while i < n:
        s = max(0, i); o[s:i + len(x)] += (x * w)[s - i:]; i += len(x) - k
    o = o[:n]; f = int(.12 * SR); o[:f] *= np.linspace(0, 1, f); o[-f:] *= np.linspace(1, 0, f); put(F(o, lo, "lowpass") if lo else o, a, g, pan)


tone = lambda f, d, dec, h=(1, .4, .2): sum(a * np.sin(2 * np.pi * f * (j + 1) * T(d)) for j, a in enumerate(h)) * np.exp(-T(d) * dec) * np.minimum(1, T(d) / .004)
thud = lambda: nm(F(nz(.16), [80, 1100], "bandpass") * np.exp(-T(.16) * 36) + .7 * np.sin(2 * np.pi * 72 * T(.16)) * np.exp(-T(.16) * 26)); pp, dg = nm(sx("st_pop")), nm(sx("st_ding"))


def number(at, hi=1.0, g=1.0, zero=False):
    put(pp, at, .34 * g)
    if zero:
        put(nm(sx("buzz")), at, .14 * g); put(sub(100, 42, 4, 1.2), at, .45 * g)
    else:
        n = int(len(dg) / hi); put(np.interp(np.linspace(0, len(dg) - 1, n), np.arange(len(dg)), dg), at + .03, .22 * g)


# the big one has its own way to the ear, past the soft bus: it may be far louder than all the rest
HB = [np.zeros(N), np.zeros(N)]


def big(x, at, g, pan=0.0):
    i = int(at * SR); n = min(len(x), N - i); HB[0][i:i + n] += x[:n] * g * np.sqrt((1 - pan) / 2) * 1.414; HB[1][i:i + n] += x[:n] * g * np.sqrt((1 + pan) / 2) * 1.414




dr = lambda x, k=2.5: nm(np.tanh(nm(x) * k)); hb = lambda n, sp: nm(np.interp(np.arange(0, len(sx(n)) - 1, sp), np.arange(len(sx(n))), sx(n)))


def zap(d, up=False, seed=3):
    """electric crackle: short bright bursts, thick at the start (or at the end)"""
    r = np.random.default_rng(seed); n = int(d * SR); x = np.zeros(n); q = r.random(int(90 * d)); q = 1 - q ** 2 if up else q ** 2
    for p in q:
        i = int(p * n); m_ = min(n - i, int(r.uniform(.004, .022) * SR)); x[i:i + m_] += r.uniform(.3, 1) * r.standard_normal(m_) * np.exp(-np.arange(m_) / SR * 190)
    t = np.arange(n) / n; hum = np.sign(np.sin(2 * np.pi * 96 * np.arange(n) / SR)) * r.random(n) * .16; return nm(F(x + hum, [700, 7500], "bandpass") * (t ** 1.5 if up else (1 - t) ** 1.6))


def might(at, g=1.0, k=0):
    """a mighty blow: the air is sucked in and crackles, a hard crack on the white picture, then the whole weight at once"""
    # the deep air of a big film blow, made here: a low growl swells, a blink of silence, and after the blow the ground goes on rolling
    d = .85; t = np.arange(int(d * SR)) / SR; sw = 2 * np.pi * np.cumsum(34 + 44 * (t / d) ** 2) / SR; r_ = np.random.default_rng(21 + k); gr = np.tanh(2.6 * np.sin(sw) + 1.1 * np.sin(2.01 * sw)) + .55 * nm(F(r_.standard_normal(len(t)), [60, 420], "bandpass")); big(nm(gr) * (t / d) ** 2.2 * np.clip((d - t) / .012, 0, 1), at - .06 - d, .55 * g)
    d = 2.4; t = np.arange(int(d * SR)) / SR; sw = 2 * np.pi * np.cumsum(30 + 62 * np.exp(-t * 2.2)) / SR; gr = np.tanh(2.2 * np.sin(sw)) * (.8 + .2 * np.sin(2 * np.pi * 7.3 * t)) + .7 * nm(F(r_.standard_normal(len(t)), [45, 260], "bandpass")); big(nm(gr) * np.clip(t / .03, 0, 1) * np.exp(-t * 1.5) * np.clip((d - t) / .4, 0, 1), at + .05, .50 * g)
    put(zap(.32, True, 5 + k), at - .32, .34 * g); d = .32; t = np.arange(int(d * SR)) / SR; put(nm(F(np.random.default_rng(8 + k).standard_normal(len(t)), [160, 3200], "bandpass") * (t / d) ** 3), at - d, .42 * g); big(snap(.2), at, .75 * g)
    for x, dt, a, p in ((dr(rec("fist", .6), 4), 0, .85, 0), (dr(hb("h_boom", .75)), .05, 1.0, 0), (dr(hb("h_beam", .7)), .06, .65, 0), (dr(rec("exp1", .62), 3), .07, .95, -.2), (dr(sub(150, 26, 1.0, 2.6), 3), .05, 1.0, 0), (dr(hb("h_trem", .8)), .10, .5, .2)):
        t = np.arange(len(x)) / SR; big(x * (.10 + .90 * np.exp(-np.maximum(0, t - .20) * 5)), at + dt, a * g, p)
    big(zap(.95, False, 11 + k), at + .20, .30 * g, .15)


# the blows end here
# street, boxes, Rex
for n, g, p in (("st_city", .030, -.2), ("st_murmur", .026, .2), ("st_feet", .026, 0)):
    bed(n, 0, 11.95, g, p)
for j in range(7):
    put(thud(), .12 + j * .533, .24, (-.1, .1)[j % 2])
put(nm(sx("st_box")), .06, .16); number(.95, zero=True, g=.7); put(rec("whoosh", 1.0), 1.55, .16)
for a in (3.42, 3.75, 4.06):
    put(thud(), a, .50); put(sub(80, 45, 9, .5), a, .30)
number(5.98, .8, 1.2); put(rec("whoosh", .9), 5.34, .2); put(rec("whoosh", .8), 7.55, .45); H_ = 8.16
put(rec("whoosh", 1.0), H_ - .22, .7); might(H_, .85, 3); put(rec("whoosh", .62), H_ + .10, 1.0, -.4); put(rec("whoosh", .55), H_ + .22, .8, .4); put(rec("sand", 1.5, b=1.2), H_ + .05, .35); duck(8.31, 8.56, .30, .06); duck(8.62, 9.10, .3, .1); put(nm(sx("p2_crack")), 9.12, 1.1); put(nm(sx("p2_crack")), 9.34, .45, .2); put(rec("whoosh", .7), 10.24, .3); put(rec("gasp", 1.0), 10.42, .35)
# the quarry at night
bed("p2_cricket", 12.0, 21.0, .030, .25); bed("p2_cricket", 23.4, 26.0, .022, .25); air = rec("gust", .7, trim=False); en = np.minimum(1, np.arange(len(air)) / SR / .8) * np.minimum(1, (len(air) - np.arange(len(air))) / SR / .8)
for a in (12.0, 15.5, 22.3):
    put(air * en, a, .11)
for j in range(4):
    put(rec("sand", 2.2, b=.4), 12.2 + j * .533, .16, (-.1, .1)[j % 2]); put(thud(), 12.2 + j * .533, .12)


def roll(a, d, g, f):
    t = T(d); x = F(nz(d), [f, f * 9], "bandpass") * (1 + .7 * np.sin(2 * np.pi * np.cumsum(3 + 3.5 * t / d) / SR)) * np.minimum(1, t / .15) * np.minimum(1, (d - t) / .25); put(nm(x), a, g); put(nm(F(nz(d), f * 2, "lowpass") * np.minimum(1, t / .1) * np.minimum(1, (d - t) / .2)), a, g)


put(rec("rock1", .6), 15.04, .6); roll(15.05, .95, .30, 90)
for j, a in enumerate((16.02, 16.62, 17.22)):
    put(rec("rock1", .8), a, .55 - .1 * j); put(sub(90, 50, 9, .5), a, .5 - .1 * j)
roll(16.0, 1.5, .20, 120); put(rec("whoosh", 1.0), 14.36, .3); put(rec("fist", 1.1), 14.50, .4); put(rec("sand", 1.3, b=.8), 14.55, .14); big(dr(rec("exps", .7)), 15.05, .28); put(rec("fist", 1.0), 17.50, .45); put(rec("sand", 1.2, b=.8), 17.75, .22); put(nm(sx("p2_creak"))[:int(.5 * SR)], 17.80, .14); big(dr(rec("exp1", .75)) * np.exp(-np.arange(len(rec("exp1", .75))) / SR * 5), 18.33, .45); put(rec("rock2", .55), 18.32, .7); roll(18.35, .60, .42, 60); put(sub(80, 38, 4, 1), 18.35, .5); t = T(1.1); put(nm(F(nz(1.1), [45, 260], "bandpass") * (t / 1.1) ** .7 * (1 + .6 * np.sin(2 * np.pi * 14 * t))), 18.76, .42); put(sub(60, 34, 1.6, 1.3), 18.80, .55); put(rec("rock2", .6), 18.95, .35); put(rec("sand", 1.3, b=.8), 19.0, .16); put(nm(sx("p2_creak"))[:int(.8 * SR)], 19.0, .16); put(rec("whoosh", .75), 19.55, .5); put(rec("exps", .7), 19.78, .85); put(sub(85, 36, 4, 1), 19.78, .9); put(rec("rock1", .7), 19.80, .4)
d = .8; t = T(d); put(nm(F(nz(d), [90, 700], "bandpass") * (t / d) ** 2.5), 20.20, .40); put(rec("whoosh", .62), 21.02 - .30, .8); Q = 21.02; i0, i1 = int((Q - .05) * SR), int(Q * SR)
for ch in (L, R):
    ch[i0:i1] *= np.linspace(1, 0, i1 - i0); ch[i1:int(23.4 * SR)] *= .15
put(snap(.2), Q, .9); put(rec("fist", .72), Q, 1.3); put(rec("exp1", .8), Q, 1.6); put(rec("exp2", .65), Q + .05, 1.0, .3); put(sub(140, 28, 1.3, 2.8), Q, 1.5); put(rec("quake", .8), Q + .1, 1.0); put(rec("exp1", .6), Q + .35, .8, -.4); stones(Q + .1, 1.8, 46, .42, (.35, .8)); put(rumble(2.4, 420, 1.0, .1), Q, .6); put(rec("rock1", .9), 23.0, .16, -.5)
W2 = 22.2
big(dr(hb("h_boom", .75)), Q, 1.0); big(dr(rec("fist", .6), 4), Q, .9); big(dr(hb("h_beam", .7)), Q + .01, .7); big(dr(rec("exp1", .7), 3), Q + .02, .9, -.2); big(dr(sub(150, 30, 1.1, 2.6), 3), Q, .95); big(snap(.2), Q, .7); put(zap(.32, True), Q - .30, .45); big(zap(.95), Q + .20, .34, .15)
big(dr(rec("exp2", .55), 3), W2, 1.0, .2); big(dr(rec("exp1", .5), 3), W2 + .04, .85, -.3); big(dr(sub(110, 24, .9, 3), 3), W2, 1.0); big(dr(hb("h_trem", .8)) * np.exp(-np.arange(len(dr(hb("h_trem", .8)))) / SR * .9), W2 + .05, .75); big(dr(hb("h_boom", .55)), W2, .8)
for j in range(26):
    big(rec(("rock1", "rock2")[j % 2], .5 + .02 * j, hi=3600), Q + .35 + .075 * j + .03 * (j % 3), .30 - .006 * j, ((j * 7) % 13 - 6) / 8)
e_ = np.ones(N); e_[int(Q * SR):] *= .11 + .89 * np.exp(-np.maximum(0, tt[int(Q * SR):] - Q - .12) * 7); e_[int((W2 - .12) * SR):] = 1; e_[int(W2 * SR):] *= np.exp(-np.maximum(0, tt[int(W2 * SR):] - 23.0) * 5.5) * (.13 + .87 * np.exp(-np.maximum(0, tt[int(W2 * SR):] - W2 - .16) * 6)); HB = [h * e_ for h in HB]
d = .75; t = T(d); put(nm(F(nz(d), [200, 2600], "bandpass") * (t / d) ** 4), Q - .80, .55)
for k in range(9):
    put(nm(np.sin(2 * np.pi * (760 + 45 * (k % 5)) * T(.03)) * np.minimum(1, T(.03) / .004)), 23.96 + k * .105, .09, .15 * (-1) ** k)
number(24.94, zero=True, g=1.0)
# birthday
bed("st_birds", 26.0, 30.0, .018, .3); put(nm(sx("p2_blow"))[:int(1.2 * SR)], 27.12, .45)
for j, (m, a) in enumerate(((67, 0), (67, .28), (69, .42), (67, .84), (72, 1.26), (71, 1.68))):       # six notes of a music box
    put(tone(m2f(m + 12), 1.4, 3.2, (1, .15, .3)), 26.05 + a * .75, .10, (-.2, .2)[j % 2])
number(28.82, .9, .9); put(tone(m2f(69), 1.1, 3), 29.0, .05); put(tone(m2f(65), 1.3, 3), 29.35, .06)
# the law
bed("st_murmur", 30.0, 32.2, .045); bed("st_city", 30.0, 32.2, .020); put(sub(110, 40, 3, 1.6), 30.02, .8)
for m in (45, 52, 57, 60):
    put(F(sum(tone(m2f(m + d_), 2.6, 1.0, (1, .7, .5, .35, .2)) for d_ in (-.06, .06)), 1500, "lowpass"), 30.02, .075)
put(rec("whoosh", .8), 32.08, .3); put(pp, 32.95, .30); put(sub(100, 45, 4, 1), 32.95, .6); put(rec("exps", .7), 34.05, .9); put(sub(110, 36, 2.6, 1.6), 34.05, 1.1); put(nm(sx("buzz")), 34.05, .18)
bed("st_feet", 34.95, 37.65, .050, 0, 1800)
for a in (34.95, 36.4, 38.0):
    put(air * en, a, .22)
put(nm(sx("p2_creak"))[:int(1.3 * SR)], 37.62, .30); roll(37.75, 1.0, .35, 55); put(rec("exp1", .75), 38.75, 1.0); put(sub(90, 30, 2, 2), 38.75, 1.2); put(rec("exps", .6), 38.76, .8); put(tone(m2f(33), 2.0, 1.4, (1, .8, .5, .4)), 38.77, .10)
# the poster and the list
for n, g, p in (("st_city", .024, -.2), ("st_murmur", .020, .2), ("st_feet", .018, 0)):
    bed(n, 39.8, 47.0, g, p)
put(rec("whoosh", 1.0), 41.60, .25); put(tone(m2f(62), 1.6, 2), 42.9, .05); put(tone(m2f(69), 1.6, 2), 43.4, .05); pen = nm(sx("p2_pen")); put(pen[:int(.52 * SR)], 44.78, .75); put(pen[int(.9 * SR):int(1.45 * SR)], 45.32, .85); put(nm(sx("st_box")), 45.98, .22); put(sub(110, 38, 3, 1.4), 46.42, .8); put(rec("whoosh", .7), 45.75, .2)
FXL, FXR = L.copy(), R.copy(); L[:] = 0; R[:] = 0


def pad(notes, a, b, g, lo=900):
    t = T(b - a); e = np.minimum(1, t / .5) * np.minimum(1, (b - a - t) / .5); put(F(sum(np.sin(2 * np.pi * m2f(m + d_) * t) + .35 * np.sin(4 * np.pi * m2f(m + d_) * t) for m in notes for d_ in (-.07, .07)), lo, "lowpass") * e, a, g)


def pulse(notes, a, b, stp, g):
    q = 0
    while a + q * stp < b:
        t = T(.9); m = notes[q % len(notes)]; put(sum(k_ * np.sin(2 * np.pi * m2f(m) * j * t) * np.exp(-t * (3.4 + 1.6 * j)) for j, k_ in ((1, 1), (2, .45), (3, .2))) * np.minimum(1, t / .004), a + q * stp, g * (1.3 if q % 4 == 0 else 1), (-.25, .25)[q % 2]); q += 1


pad((50, 57, 62, 66), 0, 3.4, .016); pulse((50, 62, 57, 66), 0, 3.3, .23, .055); pad((45, 52, 57, 60), 3.3, 8.1, .020, 700); pulse((33, 33, 45, 33), 5.4, 8.0, .30, .13); pad((38, 45, 50), 10.4, 12.2, .02)
pad((38, 45, 50, 53), 12.0, 14.4, .022, 700); pad((41, 48, 53, 57), 14.2, 17.7, .020); pad((43, 50, 55, 59), 17.5, 19.3, .022); pad((45, 52, 57, 61), 19.1, 21.0, .026, 1300); pulse((50, 53, 57, 62), 14.3, 20.9, .23, .060); pad((38, 45, 50, 53), 23.3, 26.1, .020, 700)
pad((53, 60, 65, 69), 26.0, 28.7, .013, 1400); pad((50, 57, 60, 65), 28.6, 30.1, .014); pad((45, 52, 57, 60), 32.1, 35.0, .022, 800); pulse((33, 33, 33, 45), 32.2, 34.0, .30, .11); pad((38, 45, 50, 53), 34.8, 39.9, .024, 700); pad((46, 53, 58, 62), 39.7, 41.9, .018); pad((48, 55, 60, 64), 41.7, 44.6, .019, 1200); pad((50, 57, 62, 66), 44.4, 47.05, .024, 1500); pulse((50, 57, 62, 66), 41.8, 46.9, .23, .060)
v = load(VO); v = np.pad(v[:N], (0, max(0, N - len(v)))); f_ = v[np.abs(v) > .02]; v *= .16 / np.sqrt((f_ ** 2).mean()); en_ = np.convolve(np.abs(v), np.ones(5760) / 5760, "same"); dk = np.clip(en_ / .06, 0, 1); ir = nz(.9) * np.exp(-T(.9) * 7); ir = F(ir, [150, 3500], "bandpass"); ir /= np.sqrt((ir ** 2).sum()); loud = sum(np.exp(-np.maximum(0, tt - a) * 1.4) * (tt >= a - .02) for a in (H_, Q, 38.75)); out = []
for a, b, sd in ((FXL, L, 0), (FXR, R, 1)):
    wet = fftconvolve(F(a, 120, "highpass"), np.roll(ir, sd * 311))[:N]; x = a + .16 * wet; x = x - .62 * F(x, 95, "lowpass") + 1.1 * F(x, [260, 3200], "bandpass"); x = np.tanh(x * .55) * .30; out.append(v + x * (1 - (.55 - .30 * np.clip(loud, 0, 1)) * dk) + b * .50 * (1 - .50 * dk))
st = np.stack([o + h * .95 for o, h in zip(out, HB)], 1); be = st - v[:, None]; print("PEAK %.2f" % np.abs(st).max(), " ".join("%d:%+.0f" % (s, 10 * np.log10((v[s * SR:(s + 1) * SR] ** 2).mean() + 1e-9) - 10 * np.log10((be[s * SR:(s + 1) * SR] ** 2).mean() + 1e-9)) for s in range(47))); from scipy.ndimage import maximum_filter1d, uniform_filter1d
pk = maximum_filter1d(np.abs(st).max(1), 480); gr_ = uniform_filter1d(np.minimum(1, .89 / np.maximum(pk, 1e-6)), 480); st *= gr_[:, None]; W.write(OUT_, SR, (np.clip(st, -1, 1) * 32767).astype(np.int16))
