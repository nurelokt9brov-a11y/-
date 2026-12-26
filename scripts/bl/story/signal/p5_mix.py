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
from real import Real, rec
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


def bed(n, a, d, g, rate=1.0, lo=20, hi=9000, pan=0, start=0, fin=.25, fout=.5):
    """a recording that lies under a scene, repeated if it is short"""
    L = len(rec(n)) / SR / rate - start / rate; x = 0.0
    while x < d - .05: k = min(L, d - x); X.play(n, a + x, g, rate, lo, hi, pan=pan, start=start, dur=k, fin=fin, fout=min(fout, k * .45)); x += k if x + k >= d - .05 else max(.4, k - fout)


def sub(a, d=1.1, g=.9, f=34, top=34):
    """the weight of a blow: only the deep part, it arrives alone and stays"""
    u = T(d); M.lay(a, np.tanh(2.2 * sin(pi2 * np.cumsum(f + top * np.exp(-u * 9)) / SR)) * np.minimum(1, u / .008) * np.exp(-u * 3.2 / d) * np.clip((d - u) / .12, 0, 1), g, .08)


BEEP = lambda a, f, d=.07, g=.12: beep(a, f, d, g)
if SET == "city":
    a, d = AT["finger"]                                                          # THE STREET: a fist on one finger, a held breath, then concrete, shop glass, bent iron and car alarms
    fire(a, .40, .28, -.2); hush(a + .32, a + .42); X.punch(a + .42, 1.0, 1.5, ("hit13", "hit33", "hit12"), sub=.9, tail=.9); sub(a + .43, .9, .8, 30); h = a + .84
    X.play("v_wall", h, .85, .62, 40, 2600, pan=-.3, hall=.5, soft=1.5); X.play("v_wall", h + .16, .6, .5, 40, 1800, pan=.5, hall=.5); sub(h, 1.6, 1.0, 28, 44); X.play("c_quake", h, .55, .8, 25, 700, fin=.02, fout=.6, dur=2.0)
    for x, n, g, k, p in ((.10, "v_glass1", .30, .80, -.6), (.28, "v_glass2", .28, .72, .6), (.52, "bfh1_glass_breaking_02", .22, .8, .2), (.22, "v_bend", .30, .60, .5), (.70, "v_bend", .20, .48, -.6), (.42, "v_wall", .42, .55, .3), (.74, "v_wall", .36, .46, -.4), (1.1, "v_wall", .28, .40, .2)): X.play(n, h + x, g, k, 50, 4200, pan=p, hall=.5)
    fire(a + .9, d - .9, .16, -.3); bed("v_alarm", h + .75, 4.6, .07, .97, 300, 2600, .6, fin=.3, fout=1.5)
    b, d = AT["tip"]; bed("v_drone2", b, d, .42, .8, 25, 700); [X.play("v_zap%d" % (1 + i % 2), b + x, .15, .8 + .1 * i, 300, 5200, start=.4 * i, dur=.45, fin=.03, fout=.2, pan=.3 * (-1) ** i) for i, x in enumerate((.15, .75, 1.35, 1.9))]; [sub(b + .35 + .8 * i, .5, .30, 40, 6) for i in range(3)]
    b, d = AT["gone"]; bed("v_siren", b, d + 1.2, .15, .92, 200, 1900, -.4, fin=.8, fout=1.6); bed("p3_wind", b, d, .20, .6, 60, 700); [X.play("v_wall", b + x, g, .42, 40, 900, pan=p, hall=.7) for x, g, p in ((.9, .30, .6), (2.3, .24, -.5), (3.4, .16, .3))]; bed("flame_0", b, d, .12, .8, 80, 1800, .3)
    b, d = AT["comes"]; bed("v_drone1", b, d, .30, .7, 25, 420); [X.play("v_stone", b + .35 + .82 * i, .34, .82, 50, 2600, pan=.12 * (-1) ** i, dur=.7, fout=.3, hall=.6) for i in range(3)]; X.play("v_cape", b + 1.1, .20, .7, 120, 3000, fin=.08, fout=.3)
    b, d = AT["digits"]; bed("p3_wind", b, d, .05, .7, 80, 500); [BEEP(b + x, f) for x, f in ((.02, 1200), (2.2, 1350), (7.8, 1800), (7.89, 2400))]; [BEEP(b + 4.4 + .05 * i, 1300 - 180 * i, .05) for i in range(6)]; [BEEP(b + 5.4 + .25 * i, 700, .03, .05) for i in range(7)]; sub(b + 7.8, 1.0, .6, 44, 30); u = T(1.8); put(b + 7.8, sum(sin(pi2 * f * u) for f in (523, 784, 1046)) * np.exp(-u * 2), .10)
    b, d = AT["fifty"]; bed("v_drone1", b, d, .38, .55, 22, 300, start=3); X.play("v_heart", b + .1, .60, .72, 25, 500, dur=2.4, fin=.01, fout=.3, hall=.5); sub(b + .25, 1.6, .7, 27, 30)
    b, d = AT["nine"]; X.play("v_box1", b + .5, .16, .82, 200, 5000, fin=.1, fout=.6, hall=.9); bed("p3_wind", b, d, .08, .5, 60, 500); X.play("v_cape", b + .1, .12, .6, 120, 2400, fin=.1, fout=.3)
    b, d = AT["through"]; hush(b + .05, b + .19)                                # TWELVE BLOCKS: every wall is made of something else
    K = (("v_wall", .70, .8), ("v_frame", .60, .75), ("v_glass2", .42, .62), ("v_bend", .42, .85), ("bfh1_rock_breaking_02", .55, .62), ("v_frame", .55, .52), ("v_glass1", .42, .55), ("v_wall", .65, .55)); W3 = (("hit10", "hit01", "hit05"), ("hit02", "hit28", "hit22"), ("hit21", "hit35", "hit30"))
    for i in range(12):
        x = b + (9.3 + 9 * i) / 46; g = 1 - .035 * i; p = .5 * (-1) ** i; n, q, k = K[i % 8]
        if x < b + d - .05: X.play(n, x, q * g, k, 45, 3800, pan=p, dur=.9, fout=.4, hall=.35); X.punch(x, .62 * g if i else 1.0, 1.3, W3[i % 3], -p * .5, sub=.35 if i else 1.1, tail=.35 if i else .8)
    bed("c_quake", b + .19, d - .19, .28, 1.1, 40, 700, fin=.05, fout=.3); X.play("v_wall", b + d - .35, .5, .42, 40, 1500, hall=.7)
    b, d = AT["bear"]; X.play("v_box2", b + .5, .14, .88, 250, 5000, fin=.4, fout=1.2, hall=.9); bed("v_siren", b, d, .05, .80, 200, 1100, .5, start=3, fin=1, fout=1.5); [X.play("bfh1_rock_falling_0%d" % (1 + i % 3), b + x, .10, .8, 150, 2400, pan=.5 * (-1) ** i) for i, x in enumerate((.1, 1.7, 3.6))]
    b, d = AT["alone"]; bed("p3_wind", b - .3, d + .3, .26, .8, 70, 1300, fin=.6, fout=.8); X.play("v_cape", b + 1.4, .08, .6, 120, 2000, fin=.1, fout=.3)
elif SET == "out":
    b, d = AT["out"]; bed("v_desert", b, d, .26, 1, 60, 2600, fin=.8, fout=.6)     # THE WORLD OUTSIDE: gravel under his shoes, then only height
    X.play("v_gravel", b + .15, .30, .92, 90, 4200, dur=3.2, fin=.1, fout=.3); [X.play("bfh1_rock_falling_0%d" % (1 + i), b + 3.4 + .5 * i, .10, .9, 200, 3000, pan=.4 * (-1) ** i) for i in range(2)]
    b, d = AT["islands"]; bed("v_snow1", b - .2, d + .5, .30, .85, 60, 2200, fin=.5, fout=.8); X.play("v_crow", b + 1.0, .09, .9, 300, 4500, pan=.5, fin=.2, fout=.8, dur=3.4, hall=.9); M.choir(b + .4, d, (65.4, 98.0, 130.8, 196.0), .26, 1.6); u = T(d + 7); put(b, band(no(d + 7), 350, 1500) * np.clip(np.minimum(u / 2, (d + 7 - u) / 3), 0, 1), .035)
    b, d = AT["eyes"]; bed("c_quake", b, d, .38, .55, 22, 420, fin=1.2, fout=1.0); X.play("move_boulder_0", b + .5, .50, .42, 30, 1100, fin=.3, fout=.8, hall=.6); X.rocks(b + .8, 3.2, .34, .62, 2200, -.3); hush(b + .86, b + .95); M.brass(b + .95, 3.2, 36.71, .60, .06); sub(b + .95, 2.2, .9, 30, 24); X.play("move_boulder_0", b + 3.0, .42, .34, 28, 900, fin=.5, fout=.9, pan=.3, hall=.6); X.rocks(b + 3.6, 3.0, .28, .55, 1900, .4); X.play("v_crow", b + .7, .10, 1.05, 300, 4500, pan=-.4, start=3, dur=2.6, fin=.05, fout=.8, hall=.9)
else:
    b, d = AT["arrive"]; bed("v_snow2", b, d, .30, 1, 90, 3000, fin=.4, fout=.3); [X.play("v_cape", b + x, .13, .75, 120, 3000, pan=p, fin=.05, fout=.3) for x, p in ((.5, -.3), (1.7, .3), (2.7, -.2))]; bed("v_drone2", b, d, .18, .6, 25, 300)     # THE TOWER: high wind, cloth, and thunder that answers every blow
    b, d = AT["clash"]; fire(b, .20, .30, -.4); hush(b + .10, b + .22); X.punch(b + .22, 1.15, 1.3, ("hit31", "hit27", "hit20"), sub=1.1, tail=1.0); X.play("k_thunder1", b + .24, .55, .55, 25, 1300, fin=.02, fout=.6); plates(b + .54, .7); sub(b + .54, 1.2, .8, 30, 30); X.play("v_zap2", b + .56, .13, .9, 300, 5000, dur=.8, fin=.03, fout=.4)
    b, d = AT["trade"]                                                          # six blows, six pairs of fists, none comes twice
    for i, (h, w, z, g) in enumerate(((.42, ("hit08", "hit07", "hit18"), .8, .85), (.80, ("hit17", "hit26", "hit29"), 1.0, .8), (1.15, ("hit23", "hit16", "hit14"), 1.4, 1.1), (1.46, ("hit03", "hit04", "hit11"), .9, .8), (1.74, ("hit32", "hit09", "hit15"), 1.1, .95), (2.0, ("hit06", "hit30", "hit19"), 1.9, 1.25))):
        p = .45 * (-1) ** i; hush(b + h - .07, b + h, .06); X.punch(b + h, g, z, w, p, sub=.55 + .12 * i, tail=.5 + .1 * i); i % 2 and X.play("v_roll%d" % (1 + (i // 2) % 2), b + h + .03, .26 + .04 * i, .9, 28, 900, start=.6 * i, dur=.8, fin=.03, fout=.5, pan=-p)
    X.play("k_thunder1", b + 2.02, .50, .8, 30, 1800, fin=.02, fout=.6); sub(b + 2.0, 1.4, .9, 28, 36)
    b, d = AT["splits"]; hush(b - .08, b); [X.play("bfh1_rock_breaking_0%d" % (1 + i % 3), b + x, g, k, 30, 2200, pan=p, hall=.6, soft=1.4) for i, (x, g, k, p) in enumerate(((0, .85, .42, -.3), (.35, .65, .50, .4), (.75, .55, .38, -.2), (1.2, .45, .46, .5)))]; [X.play("bfh1_rock_falling_0%d" % (1 + i % 3), b + .5 + .4 * i, .40 - .05 * i, .5, 40, 1800, pan=.5 * (-1) ** i, hall=.6) for i in range(5)]; bed("v_roll1", b, d, .45, .7, 24, 700, fin=.03, fout=.4); sub(b, 2.0, 1.0, 26, 40)
    b, d = AT["stop"]; i0 = int((b + .02) * SR); out[i0:] *= 0; M.send[i0:] *= 0; X.play("v_freeze", b + .02, .22, .8, 250, 6000, fin=.01, fout=1.0, hall=.8); w = AT["wrist"]; e = d + w[1]; [X.play("v_heart", b + .9 + 3.6 * i, .50, .85, 25, 420, fin=.02, fout=.3, hall=.3, dur=min(3.6, e - .9 - 3.6 * i)) for i in range(4) if .9 + 3.6 * i < e - .4]; u = T(e); put(b + .1, sin(pi2 * 44 * u) * np.minimum(1, u / 2) * np.clip((e - u) / .4, 0, 1), .07)
    b, d = w; BEEP(b + .05, 1200); [BEEP(b + 3.0 + .06 * i, 1200 + 200 * i, .05) for i in range(3)]; [BEEP(b + 4.6 + .045 * i, 1200 + 170 * i, .04) for i in range(9)]; [BEEP(b + 6.0 + sum(.30 * .86 ** j for j in range(i)), 1500 + 60 * i, .03, .08) for i in range(14)]; X.play("v_zap1", b + 7.95, .45, 1.0, 200, 6000, dur=2.2, fin=.01, fout=.8); sub(b + 8.0, 1.6, .7, 40, 60); v = T(2.6); put(b + 8.0, sum(sin(pi2 * f_ * v) * (1 + .2 * sin(v * 5 + f_)) for f_ in (261.6, 392, 523.3, 784)) * np.exp(-v * .7), .16)
    b, d = AT["kneels"]; bed("v_snow2", b, d + AT["hide"][1], .12, .7, 80, 1200, fin=1, fout=.8); X.play("v_cape", b + .3, .22, .62, 100, 2600, fin=.08, fout=.4); X.play("v_body", b + 1.15, .45, .8, 35, 1500, hall=.5); X.play("v_stone", b + 1.22, .34, .6, 45, 1800, dur=.9, fout=.4, hall=.6); sub(b + 1.2, .9, .4, 36, 16)
    b, d = AT["hide"]; M.choir(b, d, (98.0, 146.8, 196.0), .13, 1.4)
    b, d = AT["opens"]; hush(b - .06, b + .06, .1); X.play("v_roll1", b + .08, .85, .72, 24, 2200, fin=.02, fout=1.5, hall=.5); X.play("v_roll2", b + 2.4, .55, .62, 24, 1500, fin=.4, fout=1.5, pan=-.3, hall=.5); sub(b + .1, 2.4, 1.0, 27, 44); v = T(d + AT["protect"][1]); saw = lambda f_: 2 * ((f_ * v) % 1) - 1; put(b + .5, band(sum(saw(f_) for f_ in (36.7, 36.9, 55.1, 73.6)), 30, 420) * np.clip(v / 4, 0, 1) * (1 + .2 * sin(v * 3)), .42)
    for i, x in enumerate((1.3, 2.5, 3.6, 5.0, 6.4)): sub(b + x, 1.6, .45 + .06 * i, 24 + 3 * i, 24); X.play("v_drone1", b + x, .22 + .03 * i, .5 + .06 * i, 24, 600, pan=.5 * (-1) ** i, dur=2.4, fin=.5, fout=1.2, start=i)
    b, d = AT["protect"]; M.choir(b + .5, d - .5, (130.8, 196.0, 261.6, 329.6, 392.0), .42, 1.2); X.play("v_heart", b + .2, .40, .9, 25, 420, dur=3.4, fin=.05, fout=.4); X.play("v_cape", b + .1, .14, .8, 120, 3000, fin=.05, fout=.3); sub(b + .85, 1.6, .7, 34, 40)
out[:] = M.finish(GATES, dict(city=-17, out=-19, top=-15.5)[SET], .22, OUT, body=.6, drive=.8, cold=AT["stop"][0] + .02 if "stop" in AT else None)
rms = [20 * np.log10(np.sqrt((out[int(a * SR):int((a + d) * SR)] ** 2).mean()) + 1e-9) for a, d in AT.values()]; print(SET, "%.2f s" % (N / SR), " ".join("%s@%.1f:%.0fdB" % (n, AT[n][0], v) for n, v in zip(AT, rms)))
