"""python3 open_mix.py <narr1.mp3> <sfxdir> <out.wav> : sound of the opening (voice, the blow, falling houses, numbers, heart, time running back)"""
import sys, subprocess, numpy as np
VO, SFX, OUT_ = sys.argv[1:4]; sys.argv = ["x", SFX, OUT_]
src = open(__file__.replace("open_mix", "blast_mix")).read().split("# --- before")[0].replace("D = 11.9667", "D = 14.9333"); exec(src)          # the same recorded effects and tools as in the fight
import scipy.io.wavfile as W
FP = 30.; HIT, HOU, HERO, BIG, TWO, FACE, REW, DAYS = 46 / FP, 2.80, 112 / FP, 174 / FP, 242 / FP, 290 / FP, 354 / FP, 406 / FP
load = lambda p: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).astype(float)
m2f = lambda m: 440 * 2 ** ((m - 69) / 12); tt = np.arange(N) / SR
# the swing
put(rec("cheer", 1, trim=False)[:int(1.5 * SR)], 0, .30, -.3); put(rec("cheer2", .97, trim=False)[:int(1.5 * SR)], 0, .24, .4)
for at, g in ((.2, .28), (.57, .5), (1.01, .5), (1.37, .7)):
    put(rec("exps", 1.7, hi=900), at, g * .5); put(rec("rock1", .8, hi=1800), at, g * .16)
put(rec("whoosh", .62), HIT - .40, .8); put(rec("whoosh", 1.0), HIT - .20, .7); i0, i1 = int((HIT - .04) * SR), int(HIT * SR)
for ch in (L, R):
    ch[i0:i1] *= np.linspace(1, 0, i1 - i0); ch[i1:] = 0
# the blow, the wave, the houses
put(snap(.2), HIT, .9); put(rec("fist", .8), HIT, 1.3); put(rec("exp1", .85), HIT, 1.5); put(rec("exp2", .7), HIT + .02, .9); put(sub(140, 32, 1.5, 3), HIT, 1.5); put(rec("rock2", .55), HIT + .04, .7, -.3); put(rec("rock2", .7), HIT + .16, .55, .4); stones(HIT + .05, .9, 14, .32); put(rec("quake", .9), HIT + .10, .8)
g_ = rec("gust", 1.0, trim=False); put(g_ * np.minimum(1, np.arange(len(g_)) / SR / .25) * np.exp(-np.arange(len(g_)) / SR * .7), HIT + .08, .7); put(rec("gasp", 1), HIT + .22, .4)
H = HOU; put(rec("exp1", .7), H, 1.25, -.2); put(rec("exp2", .6), H + .20, .95, .4); put(rec("exp1", .95), H + .50, .7, -.5); put(sub(95, 28, 1.3, 3), H, 1.1); put(rec("quake", .75), H, .9); put(rumble(3.2, 420, .9, .1), H, .6); stones(H + .1, 2.0, 40, .36, (.35, .8))
duck(HERO, BIG - .3, .30); stones(HERO + .3, 3.2, 26, .13, (.35, .8)); stones(BIG, 4.5, 40, .10, (.35, .8))
air = rec("gust", .7, trim=False); k = len(air) / SR; e = np.minimum(1, np.arange(len(air)) / SR / .6) * np.minimum(1, (len(air) - np.arange(len(air))) / SR / .6)
for a in (4.0, 6.6, 9.2):
    put(air * e, a, .10)
FXL, FXR = L.copy(), R.copy(); L[:] = 0; R[:] = 0                             # numbers and music on their own bus
tone = lambda f, d, dec, h=(1, .4, .2): sum(a * np.sin(2 * np.pi * f * (j + 1) * T(d)) for j, a in enumerate(h)) * np.exp(-T(d) * dec) * np.minimum(1, T(d) / .004)
pop_ = lambda n: load(SFX + "/st_%s.wav" % n); pp, dg = nm(pop_("pop")), nm(pop_("ding"))
at = HERO + .53; put(pp, at, .30); put(tone(m2f(74), .3, 9), at, .10); put(tone(m2f(77), .4, 8), at + .10, .10)               # "?"
at = HERO + 1.33; put(pp, at, .30); put(sub(110, 40, 4, 1.4), at, .75); put(nm(load(SFX + "/buzz.wav")), at, .20); put(tone(m2f(38), 1.6, 2.4, (1, .7, .5, .3)), at, .22)   # "0"
at = BIG + .60; put(pp, at, .3); put(rec("exps", .8), at, .5); put(sub(90, 45, 3, 1.4), at, .55)
for m in (50, 57, 62, 66, 69):                                               # "9,999" : a wide golden chord
    put(F(sum(tone(m2f(m + d), 2.0, 1.4, (1, .6, .45, .3, .2)) for d in (-.06, .06)), 2600, "lowpass"), at, .055)
put(dg, at + .03, .20); put(rec("whoosh", 1.1), BIG - .12, .25); put(rec("whoosh", 1.0), TWO - .12, .25, -.4); at = TWO + .80; put(pp, at, .28); put(tone(m2f(50), .5, 6), at, .16); put(tone(m2f(45), .9, 4), at + .12, .18)
h_ = rec("heart", 1.35)
for j in range(3):
    x = h_[:int(.72 * SR)] * np.minimum(1, (.72 - T(.72)[:int(.72 * SR)]) / .1); put(x, FACE + .02 + j * .70, .75 + .1 * j)
put(nm(F(nz(2.1), [1800, 5200], "bandpass") * np.linspace(0, 1, int(2.1 * SR)) ** 2), FACE, .035)
pads = ((HERO, BIG + .1, (38, 45, 50, 53)), (TWO, FACE + .1, (38, 45, 50, 53)), (FACE, REW, (37, 44, 49, 52)))
for a, b, ch in pads:
    t = T(b - a); en = np.minimum(1, t / .4) * np.minimum(1, (b - a - t) / .3); put(F(sum(np.sin(2 * np.pi * m2f(m + d) * t) + .4 * np.sin(4 * np.pi * m2f(m + d) * t) for m in ch for d in (-.07, .07)), 900, "lowpass") * en, a, .020)
# time runs back: the same noise reversed, a tape that speeds up, a clock, then light
seg = lambda ch: ch[int((HIT - .25) * SR):int((HIT + 2.6) * SR)][::-1]; a, b = seg(FXL), seg(FXR); q = np.linspace(0, len(a) - 1, int((DAYS - REW) * SR) + 4800); env = np.minimum(1, np.arange(len(q)) / 2400) * np.minimum(1, (len(q) - np.arange(len(q))) / 4800); i = int(REW * SR); n = min(len(q), N - i)
L[i:i + n] += (np.interp(q, np.arange(len(a)), a) * env)[:n] * .34; R[i:i + n] += (np.interp(q, np.arange(len(b)), b) * env)[:n] * .34
d = 14.93 - REW; t = T(d); f = 300 + 900 * (t / d) ** 2; put(nm(np.sin(2 * np.pi * np.cumsum(f * (1 + .06 * np.sin(2 * np.pi * 9 * t))) / SR)) * np.minimum(1, t / .1) * (.4 + .6 * t / d), REW, .022); put(nm(F(nz(d), [500, 5000], "bandpass") * (t / d) ** 2.2), REW, .16)
at, st_ = REW + .06, .20
while at < 14.85:
    put(nm(F(nz(.04), [2200, 6500], "bandpass") * np.exp(-T(.04) * 140)) + .5 * tone(1900, .04, 90)[:int(.04 * SR)], at, .17, .3 * (-1) ** int(at * 10)); at += st_; st_ = max(.055, st_ * .955)
put(pp, REW, .2); put(rec("whoosh", .8), REW - .05, .5)
for j, m in enumerate((62, 66, 69, 74, 78, 81)):
    put(tone(m2f(m), .9, 4), DAYS + .10 + j * .19, .05, (-.3, .3)[j % 2])
MUL, MUR = L.copy(), R.copy()
v = load(VO)[:N].copy(); v[int(14.70 * SR):] *= np.linspace(1, 0, len(v) - int(14.70 * SR)) if len(v) > 14.7 * SR else 1; v = np.pad(v, (0, N - len(v))); f_ = v[np.abs(v) > .02]; v *= .16 / np.sqrt((f_ ** 2).mean())
en = np.convolve(np.abs(v), np.ones(5760) / 5760, "same"); dk = np.clip(en / .06, 0, 1); ir = nz(.9) * np.exp(-T(.9) * 7); ir = F(ir, [150, 3500], "bandpass"); ir /= np.sqrt((ir ** 2).sum()); out = []; loud = np.exp(-np.maximum(0, tt - HIT) * 1.1) * (tt >= HIT - .02)
for a, b, sd in ((FXL, MUL, 0), (FXR, MUR, 1)):
    wet = fftconvolve(F(a, 120, "highpass"), np.roll(ir, sd * 311))[:N]; x = a + .16 * wet; x = x - .62 * F(x, 95, "lowpass") + 1.2 * F(x, [260, 3200], "bandpass"); x = np.tanh(x * .55) * .30; out.append(v + x * (1 - (.62 - .35 * loud) * dk) + b * .50 * (1 - .55 * dk))
st = np.stack(out, 1); bed = st - v[:, None]; act = en > .02
print("PEAK %.2f" % np.abs(st).max(), "voice minus bed by second:", " ".join("%d:%+.0f" % (s, 10 * np.log10((v[s * SR:(s + 1) * SR] ** 2).mean() + 1e-9) - 10 * np.log10((bed[s * SR:(s + 1) * SR] ** 2).mean() + 1e-9)) for s in range(15)))
st *= min(1, .97 / np.abs(st).max()); W.write(OUT_, SR, (np.clip(st, -1, 1) * 32767).astype(np.int16))
