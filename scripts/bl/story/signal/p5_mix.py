"""python3 p5_mix.py city|out|top <out.wav> : own sounds for the other scenes; each fight has its own material. The street: slap, glass, one finger ringing. The tower: whistles, body blows, metal, thunder"""
import re, sys, subprocess, numpy as np
SR = 48000; pi2 = 2 * np.pi; sin = np.sin; SET, OUT = sys.argv[1:3]
src = open(__file__.replace("p5_mix", "p5_" + SET)).read(); cut_ = src[src.rindex("CUT = ["):]; NAMES = [(n, float(d)) for n, d in re.findall(r'\("(\w+)", .*?, (\d+\.?\d*)\)(?=, \("|\])', cut_)]; AT = {}; x = 0.0
for n, d in NAMES: AT[n] = (x, d); x = round((x + d) * 30) / 30
N = int(x * SR); t = np.arange(N) / SR; r = np.random.default_rng(len(SET) + 40); out = np.zeros((N, 2))


def band(x, lo, hi):
    n = len(x); f = np.fft.rfftfreq(2 * n, 1 / SR); X = np.fft.rfft(x, 2 * n) / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4); return np.fft.irfft(X)[:n]


def put(a, x, g=1.0, pan=0.0):
    """x starts at second a"""
    i = int(a * SR); x = x[:max(0, N - i)]; x = x / (np.abs(x).max() + 1e-9) * g; out[i:i + len(x), 0] += x * (1 - max(0, pan)); out[i:i + len(x), 1] += x * (1 + min(0, pan))


T = lambda d: np.arange(int(d * SR)) / SR
no = lambda d: r.normal(size=int(d * SR))
dec = lambda d, k, att=.002: np.minimum(1, T(d) / att) * np.exp(-T(d) / k)
sw = lambda d, f0, f1, p=1.0: sin(pi2 * np.cumsum(f0 + (f1 - f0) * (T(d) / d) ** p) / SR)
bell = lambda d: np.sin(np.pi * T(d) / d)


def boom(a, f=30, top=80, k=.4, g=.8, drive=1.5):
    u = T(k * 5); put(a, np.tanh(drive * sin(pi2 * np.cumsum(f + top * np.exp(-u * 12)) / SR)) * np.exp(-u / k), g)


def crack(a, lo, hi, k, g, pan=0): put(a, band(no(k * 6 + .02) * dec(k * 6 + .02, k, .0005), lo, hi), g, pan)


def bits(a, d, n, lo, hi, g, pan=0, big=.1):
    k = np.zeros(int(d * SR) + SR)
    for x in r.uniform(0, d, n):
        i = int(x * SR); m = int(r.uniform(.01, big) * SR); k[i:i + m] += r.normal(size=m) * np.exp(-np.arange(m) / m * 6) * r.uniform(.15, 1) * (1 - .7 * x / d)
    put(a, band(k, lo, hi), g, pan)


def glass(a, d, n, g, pan=0):
    k = np.zeros(int((d + .6) * SR))
    for x in r.uniform(0, d, n) ** 1.0:
        i = int(x * SR); u = T(.4); f = r.uniform(2200, 8200); k[i:i + len(u)] += (sin(pi2 * f * u) + .6 * sin(pi2 * f * 1.51 * u) + .3 * sin(pi2 * f * 2.32 * u)) * np.exp(-u / r.uniform(.02, .11)) * r.uniform(.1, 1) * (1 - .6 * x / d)
    put(a, k, g, pan)


def wind(a, d, lo, hi, g, rate=.5): u = T(d); put(a, band(no(d), lo, hi) * (.6 + .4 * sin(u * rate * pi2 + 1)) * np.clip(np.minimum(u / .15, (d - u) / .15), 0, 1), g)


def metal(a, d, fs, g, pan=0): u = T(d); put(a, sum(sin(pi2 * f * u + 2 * sin(u * 9)) * np.exp(-u * (1.5 + i)) for i, f in enumerate(fs)) * np.minimum(1, u / .01), g, pan)


from mighty import Mighty
from real import Real
M = Mighty(out); X = Real(M); GATES = []


def hush(a, b, k=.012):
    """a held breath before the blow: everything drops away"""
    GATES.append((a, b - .025, k))


def plates(a, g=1.0, pan=0):
    """a floor of stone comes apart: boulders under it, slabs that split one after another, then they settle"""
    X.boulder(a, .85 * g, .5, pan); X.boulder(a + .03, .55 * g, .75, -.4); [X.split(a + x, q * g, k, p_) for x, q, k, p_ in ((.01, .5, .52, .2), (.12, .38, .66, -.5), (.23, .32, .58, .5), (.37, .26, .72, -.2), (.55, .20, .62, .4))]; X.rocks(a + .05, 2.6, .55 * g, .70, 2600, pan)
    for i in range(6): X.boulder(a + .35 + .19 * i + r.uniform(0, .08), (.34 - .04 * i) * g, r.uniform(.7, 1.05), r.uniform(-.7, .7))


def house_falls(a, g, pan, far):
    """floors land on each other, then the whole heap slides; far away only the low part is left"""
    hi = 2800 * (1 - .75 * far); X.rocks(a, 2.9, .75 * g, .55 + .1 * r.random(), hi, pan, .8, .15); [X.boulder(a + .15 + .21 * i + r.uniform(0, .06), (.55 - .07 * i) * g, .45 + .06 * i, pan) for i in range(4)]
    if far < .5: X.play("bfh1_glass_breaking_0%d" % r.integers(1, 4), a + .15, .10 * g, .8, 300, 5000, pan=pan)


def fire(a, d, g, pan=0):
    """the burning air round him: a steady low roar"""
    X.play("flame_0", a, g * .5, .55, 40, 1200, pan=pan, dur=d, fin=.08, fout=.15); X.play("c_quake", a, g * .5, 1.3, 70, 900, pan=pan, dur=d, fin=.12, fout=min(.4, d * .4), start=.4)


def beep(a, f, d=.07, g=.12): u = T(d); put(a, np.sign(sin(pi2 * f * u)) * .5 * bell(d) + sin(pi2 * f * u) * bell(d), g)


if SET == "city":
    a, d = AT["finger"]; e = AT["comes"][0]                                      # the slap of a fist against one finger is small, dry; the ring grows out of it, the wave goes on without him
    wind(0, AT["through"][0], 90, 500, .06, .21); X.punch(a + .02, .85, .85, ('hit13', 'hit25', 'hit33'), sub=.5); u = T(d + 2.4); put(a + .05, (sin(pi2 * 1244 * u) + .5 * sin(pi2 * 1251 * u) + .3 * sin(pi2 * 3111 * u)) * np.exp(-u * .55), .06)
    fire(a, .42, .30, -.2); hush(a + .30, a + .42); fire(a + .50, d - .50, .20, -.3); plates(a + .42, 1.5); X.punch(a + .42, .9, 2.4, ('hit35', 'hit02', 'hit22'), sub=1.2, tail=1.4); [house_falls(a + .42 + x, g * .55, p, f) for x, g, p, f in ((.12, .9, -.6, 0), (.38, .75, .6, .15), (.70, .6, -.3, .4), (1.10, .5, .4, .6), (1.6, .42, -.2, .8), (2.1, .34, .2, 1))]
    b, d = AT["tip"]; u = T(d); put(b, band(no(d), 2500, 9000) * (r.uniform(0, 1, len(u) // 400 + 1).repeat(400)[:len(u)] > .72), .12); put(b, sin(pi2 * 62 * u) * (.7 + .3 * sin(pi2 * 9 * u)) * bell(d), .30); put(b, sin(pi2 * 2490 * u) * bell(d), .04)
    b, d = AT["gone"]; wind(b, d, 40, 260, .30, .3); bits(b + .3, 3.2, 30, 90, 700, .22, .4, .25); boom(b + 1.7, 28, 20, .7, .28)
    b, d = AT["comes"]; wind(b, d, 200, 900, .07, .6); put(b, sin(pi2 * 41 * T(d)) * bell(d), .22)
    b, d = AT["digits"]; wind(b, d, 100, 400, .035, .2); [beep(b + x, f) for x, f in ((.02, 1200), (1.2, 1350), (6.2, 1800), (6.29, 2400))]; [beep(b + 3.2 + .05 * i, 1300 - 180 * i, .05) for i in range(6)]; put(b + 5.4, sw(.8, 180, 900, 2) * (T(.8) / .8) ** 2, .12); boom(b + 6.2, 50, 40, .35, .45, 1); u = T(1.8); put(b + 6.2, sum(sin(pi2 * f * u) for f in (523, 784, 1046)) * np.exp(-u * 2), .10)
    b, d = AT["fifty"]; boom(b + .25, 27, 50, .8, .75); put(b, sin(pi2 * 36 * T(d)) * (1 + .5 * sin(pi2 * 36.7 * T(d))) * bell(d), .25)
    b, d = AT["nine"]; put(b + .1, band(no(.7), 300, 1400) * bell(.7), .10); u = T(2.6); put(b + .9, (sin(pi2 * 1568 * u) + .4 * sin(pi2 * 3140 * u)) * np.exp(-u * 1.7), .07); wind(b, d, 80, 300, .06)
    b, d = AT["through"]; hush(b - .10, b); X.punch(b, 1.1, 1.4, ('hit28', 'hit02', 'hit22'), sub=1.0, tail=1.0)
    for i in range(int(46 * d / 9) + 1):                                         # every wall has another voice: plaster, brick, glass, planks...
        x = b + (9 + 9 * (i - 1) if i else 9) / 46 if i else b + .19; q = i % 4; p = .5 * (-1) ** i; g = .62 - .02 * i
        if x < b + d - .05: X.boulder(x, g * .7, (.8, .6, 1.0, .7)[q], p); X.split(x, g * .7, (.75, .6, .9, .5)[q], p); X.play('bfh1_rock_breaking_0%d' % (1 + i % 3), x, g * .5, .7, 60, 2600, pan=-p); q == 2 and X.play('bfh1_glass_breaking_0%d' % (1 + i % 3), x, .16, .9, 300, 5000, pan=p)
    wind(b, d, 200, 1100, .10, .3); X.rocks(b + d - .5, 3.0, .35, .6, 2200); b, d = AT["bear"]; boom(b, 32, 60, .28, .55); bits(b + .1, 2.2, 26, 200, 1600, .13, .2, .06); wind(b, d + AT["alone"][1], 110, 520, .055, .17); u = T(d); put(b + 1.2, sum(sin(pi2 * f * T(d)) * np.exp(-((T(d) - s) % 9) * 2.4) * (T(d) > s) for f, s in ((880, 0), (1108, .55), (988, 1.1), (740, 1.75))), .06)
elif SET == "out":
    b, d = AT["out"]; wind(b, d, 60, 260, .10, .13)
    for i in range(int(d / .56)): crack(b + .2 + i * .56, 120 + 40 * (i % 2), 1100, .035, .20, .1 * (-1) ** i); bits(b + .24 + i * .56, .12, 5, 900, 5000, .05, 0, .02)
    b, d = AT["islands"]; wind(b, d + AT["eyes"][1], 140, 1100, .14, .19); put(b, sum(sin(pi2 * f * T(d)) * (1 + .3 * sin(T(d) * (1 + i))) for i, f in enumerate((65.4, 98, 130.8, 196))) * bell(d), .20); boom(b, 40, 20, .9, .35, 1); bits(b + 2, 2.4, 9, 90, 500, .10, .5, .3)
    b, d = AT["eyes"]; u = T(d); put(b, band(no(d), 24, 90) * np.clip(u / 2, 0, 1), .40); put(b + .4, band(no(2), 70, 420) * np.clip(sin(pi2 * 15 * T(2)) * 3, 0, 1) * bell(2), .30); boom(b + 1.05, 38, 70, .6, .75); v = T(3.5); put(b + .95, (sin(pi2 * 73 * v) + .6 * sin(pi2 * 110.4 * v) + .3 * sin(pi2 * 147.5 * v)) * np.minimum(1, v / .25) * np.exp(-v * .8), .34); bits(b + 1, 4, 70, 150, 1600, .16, -.3, .14); boom(b + 1.75, 30, 20, .5, .3)
else:
    b, d = AT["arrive"]; wind(b, d, 300, 1900, .13, .3); boom(b + 2.2, 45, 20, .5, .3)
    b, d = AT["clash"]; fire(b, .22, .32, -.4); hush(b + .10, b + .22); X.punch(b + .22, 1.15, 1.3, sub=1.0, tail=1.3); X.punch(b + .225, .5, 1.0, ("hit19", "hit37", "hit25"), sub=0); plates(b + .24, .8); fire(b + .35, d - .35, .20, -.2); M.brass(b + .24, 1.3, 36.71, .30, .05)
    b, d = AT["trade"]                                                          # six blows, six recorded fists; nothing whistles between them
    for i, (h, w, z, g) in enumerate(((.42, ("hit08", "hit20", "hit07"), .8, .8), (.80, ("hit17", "hit26", "hit33"), 1.0, .75), (1.15, ("hit24", "hit36", "hit34"), 1.4, 1.05), (1.46, ("hit16", "hit31", "hit27"), .9, .75), (1.74, ("hit35", "hit29", "hit21"), 1.1, .9), (2.0, ("hit19", "hit37", "hit34"), 1.9, 1.2))):
        p = .45 * (-1) ** i; X.punch(b + h, g, z, w, p, sub=.45 + .12 * i, tail=.5 + .1 * i); i in (2, 5) and (X.boulder(b + h + .01, .6, .5), X.split(b + h + .03, .35, .55, -p))
    X.play("k_thunder1", b + 2.02, .45, .8, 30, 1800, fin=.02, fout=.6)
    b, d = AT["splits"]; hush(b - .10, b); plates(b, 1.0, -.2); house_falls(b + .5, .7, .4, .3); house_falls(b + 1.2, .6, -.4, .5); X.play('c_quake', b, .5, .7, 25, 600, dur=2.4, fin=.05, fout=.8); X.play('move_boulder_0', b + .3, .4, .4, 30, 900, fin=.1, fout=.4); boom(b + .9, 26, 40, .8, .6)
    b, d = AT["stop"]; i0 = int((b + .02) * SR); out[i0:] *= 0; boom(b + .02, 50, 90, .10, .8); u = T(d + AT["wrist"][1]); put(b + .15, (sin(pi2 * 3520 * u) + .5 * sin(pi2 * 3527 * u)) * np.exp(-u * .5), .025); put(b + .1, sin(pi2 * 44 * u) * np.minimum(1, u / 2), .10)
    for i in range(int((d + AT["wrist"][1]) / 1.05)): boom(b + 1.0 + 1.05 * i, 46, 10, .06, .34, 1); boom(b + 1.22 + 1.05 * i, 42, 10, .05, .22, 1)
    b, d = AT["wrist"]; beep(b + .05, 1200); [beep(b + 3.0 + .06 * i, 1200 + 200 * i, .05) for i in range(3)]; [beep(b + 4.6 + .045 * i, 1200 + 170 * i, .04) for i in range(9)]; u = T(2.6); put(b + 5.4, sw(2.6, 220, 1900, 2.2) * (u / 2.6) ** 2, .16); crack(b + 8.0, 1200, 9000, .03, .6); k = no(2.4); put(b + 8.0, band(k * (np.abs(band(no(2.4), 5, 40)) > .035), 1800, 9000) * np.exp(-T(2.4) * .9), .22); glass(b + 8.02, .5, 26, .16); v = T(2.6); put(b + 8.0, sum(sin(pi2 * f_ * v) * (1 + .2 * sin(v * 5 + f_)) for f_ in (261.6, 392, 523.3, 784)) * np.exp(-v * .7), .20)
    b, d = AT["kneels"]; wind(b, d + AT["hide"][1], 180, 1000, .06, .2); put(b + .3, band(no(1), 250, 1500) * bell(1), .12); boom(b + 1.25, 55, 40, .14, .6); bits(b + 1.27, .5, 14, 300, 2200, .10, 0, .04); v = T(6); put(b, sum(sin(pi2 * f_ * v) for f_ in (130.8, 196, 293.7)) * np.sin(np.pi * v / 6), .12)
    b, d = AT["opens"]; X.play("k_thunder1", b + .1, .9, .6, 25, 2400, fin=.02, fout=.8); boom(b + .12, 27, 40, 1.0, .8, 1.5); X.play("c_quake", b + .15, .5, .7, 25, 700, fin=.2, fout=1.5)
    v = T(d + AT["protect"][1]); saw = lambda f_: 2 * ((f_ * v) % 1) - 1; put(b + .5, band(sum(saw(f_) for f_ in (36.7, 36.9, 55.1, 73.6)), 30, 420) * np.clip(v / 4, 0, 1) * (1 + .2 * sin(v * 3)), .55)
    for i, x in enumerate((1.3, 2.5, 3.6, 5.0, 6.4)): boom(b + x, 24 + 3 * i, 24, .7, .45 + .06 * i); metal(b + x + .1, 1.6, (58, 87 + 5 * i, 131, 207), .20, .5 * (-1) ** i)
    b, d = AT["protect"]; put(b + .1, band(no(.6), 300, 1500) * bell(.6), .12); v = T(d - .8); put(b + .8, sum(sin(pi2 * f_ * v) * (1 + .15 * sin(v * 6 + f_)) for f_ in (261.6, 329.6, 392, 523.3, 784)) * np.minimum(1, v / .9), .30); boom(b + .85, 34, 60, .9, .8)
out[:] = M.finish(GATES, dict(city=-17, out=-19, top=-15.5)[SET], .22, OUT, body=.6, drive=.8, cold=AT["stop"][0] + .02 if "stop" in AT else None)
rms = [20 * np.log10(np.sqrt((out[int(a * SR):int((a + d) * SR)] ** 2).mean()) + 1e-9) for a, d in AT.values()]; print(SET, "%.2f s" % (N / SR), " ".join("%s@%.1f:%.0fdB" % (n, AT[n][0], v) for n, v in zip(AT, rms)))
