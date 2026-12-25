"""python3 p34_mix.py <3|4> <narrator mp3> <sfx dir> <out.wav> [champ.mp3] : sound of part 3 (54.47 s) and part 4 (45.6 s); the tools come from p2_mix"""
import sys
PART = sys.argv.pop(1); CHAMP = sys.argv.pop(4) if len(sys.argv) > 4 else None; LEN = {"3": "54.4667", "4": "45.6"}[PART]; OFF = {"3": 0.0, "4": 4.2}[PART]; __file__ = __file__.replace("p34_mix", "p2_mix"); SRC_ = open(__file__).read()
exec(SRC_.split("# street, boxes, Rex")[0].replace("47.0667", LEN))
air = rec("gust", .7, trim=False); en = np.minimum(1, np.arange(len(air)) / SR / .8) * np.minimum(1, (len(air) - np.arange(len(air))) / SR / .8); LOUD = []
exec("def roll" + SRC_.split("def roll")[1].split("put(rec(")[0])


def one(n, at, g, pan=0, d=None, k=1.0):
    x = sx(n); x = np.interp(np.arange(0, len(x), k), np.arange(len(x)), x) if k != 1 else x; x = x[:int(d * SR)] if d else x; f = min(int(.05 * SR), len(x) // 4); x = x.copy(); x[-f:] *= np.linspace(1, 0, f); put(nm(x), at, g, pan)


def blow(at, g=1.0, big=False):
    """whoosh, fist, low end"""
    put(rec("whoosh", .8), at - .25, .7 * g); put(snap(), at, .6 * g); put(rec("fist", .8 if big else 1.0), at, 1.3 * g); put(rec("exps", .8), at, .9 * g); put(sub(140, 34, 2.4 if big else 3.5, 2.0 if big else 1.3), at, 1.2 * g); LOUD.append(at)
    if big:
        might(at, .85 * min(1, g), len(LOUD)); put(rec("exp1", .8), at, 1.4 * g); put(rec("exp2", .7), at + .05, .8 * g, .3); put(rec("quake", .85), at + .1, .8 * g)


def steps(a, b, dt, g=.2):
    k = 0
    while a + k * dt < b:
        put(thud(), a + k * dt, g, (-.1, .1)[k % 2]); k += 1


if PART == "3":
    # first fight
    bed("st_murmur", 0, 7.0, .050); bed("st_murmur", 9.0, 13.3, .035); put(rec("cheer", 1.0), .0, .38); number(1.30, 1.0, 1.2); one("p3_laugh", 2.10, .55, -.2, 4.2); one("p3_laugh2", 2.35, .45, .25, 3.6)
    for k in range(6):
        put(rec("whoosh", 1.25 + .05 * (k % 3)), 3.86 + .255 * k + .06, .55, (-.35, .35)[k % 2])
    
    for j in range(5):                                                       # both run, one in each ear
        put(dr(thud(), 2), 3.10 + j * .175, .55, -.8); put(dr(thud(), 2), 3.18 + j * .175, .60, .8)
    for j in range(4):
        put(dr(thud(), 2), 5.42 + j * .15, .75, -.7 + .15 * j); put(dr(thud(), 2), 5.49 + j * .15, .80, .7 - .15 * j)
    put(rec("whoosh", .55), 3.05, .7, -.8); put(rec("whoosh", .50), 3.10, .7, .8); put(rec("whoosh", .6), 5.40, .9, -.7); put(rec("whoosh", .55), 5.42, .9, .7)
    T1_ = 91 / 15; duck(5.98, 6.05, .5, .1); blow(T1_, 1.0, True); put(rec("whoosh", .7), 6.58, .8, -.2); put(rec("exp1", .95), 6.94, 1.1, .3); put(rec("rock1", 1.0), 7.0, .8, .3); put(sub(110, 34, 2.5, 1.6), 6.94, .9); stones(7.04, 1.0, 24, .30, (.3, .7)); LOUD.append(6.94); one("p3_cgasp", 7.70, .55); put(air * en, 7.6, .06)
    # second fight
    number(10.36, 1.0, 1.2); put(rec("cheer2", 1.0), 9.05, .30)
    for k in range(9):
        put(rec("whoosh", 1.3 + .1 * (k % 3)), 11.2 + k * .22, .48, .7 * np.sin(k * 1.9))
    put(rec("whoosh", .55), 13.05, .3)
    for a in (13.45, 14.25, 15.02):
        one("p3_heart", a, .55, 0, .75)
    for a, p in ((15.36, .7), (16.12, -.7), (16.92, 0)):
        put(rec("whoosh", 1.15), a - .16, .85, p); put(sub(120, 60, 9, .4), a, .3)
    duck(17.95, 18.38, .3, .1); blow(18.42, 1.1, True); put(nm(sx("p2_crack")), 18.50, .9); put(nm(sx("p2_crack")), 18.80, .7, .3); put(nm(sx("p2_crack")), 19.05, .7, -.3); roll(18.6, 3.0, .38, 45); put(rec("exp1", .62), 19.42, 1.2); put(rec("quake", .7), 19.45, 1.2); put(rec("rock1", .7), 19.9, .8, -.4); put(rec("rock2", .7), 20.3, .8, .4); stones(19.6, 2.2, 60, .40, (.35, .8)); put(sub(70, 26, 1.0, 2.6), 19.42, 1.0); one("p3_cgasp", 20.3, .5); LOUD.append(19.42)
    # third fight
    bed("st_murmur", 22.1, 26.0, .040); put(sub(90, 40, 3, 1.2), 22.15, .6); number(23.42, .8, 1.3); put(rec("rock2", .6), 24.62, .6); one("p3_truck", 24.45, .30, .1, 1.6); put(rec("whoosh", .5), 25.20, 1.0); put(rec("whoosh", .6), 25.75, .9)
    blow(26.34, 1.1, True); one("p3_skid", 26.38, .50, 0, .75); put(rec("rock2", .8), 26.36, .8); roll(26.95, 1.1, .12, 70); put(sub(80, 45, 6, .6), 28.10, .6); put(nm(sx("st_box")), 28.10, .45); put(pp, 29.55, .25); number(28.72, .9, .6); one("p3_laugh2", 29.6, .18, .2, 1.2)
    blow(30.72, 1.2, True); C_ = [31.0 + next(s / 200 for s in range(400) if 1.0 + 19.5 * min(s / 200 / 1.02, 1) ** .92 > wx - .8) for wx in (6.5, 13.2, 19.9)]
    for j, a in enumerate(C_):
        put(rec("exp1", 1.0 - .08 * j), a, 1.1, (-.4, 0, .4)[j]); put(rec("rock1", 1.0), a + .02, .9, (-.4, 0, .4)[j]); put(sub(120, 36, 3, 1.2), a, .9); stones(a + .05, .8, 18, .30, (.3, .7)); LOUD.append(a)
    # the tower
    for a in (33.1, 37.0, 41.0):
        put(air * en, a, .10)
    put(sub(70, 35, 1.5, 2), 33.12, .4); one("p3_page", 37.85, .60); put(nm(sx("p2_creak"))[:int(.6 * SR)], 37.50, .10); one("p3_page2", 40.52, .50, 0, 1.0); one("p3_page", 43.62, .60); number(39.15, zero=True, g=.9); put(rec("exps", .6), 41.0, .35); one("p3_heart", 42.9, .45); one("p3_heart", 44.2, .55, 0, 1.1); put(sub(100, 30, 1.6, 2.4), 45.36, 1.1); put(rec("exps", .6), 45.36, .6)
    # the empty room
    one("p3_door", 46.62, .42, -.3, 1.6); steps(46.7, 48.2, .533, .26); bed("st_birds", 46.6, 50.9, .010, .3); put(air * en, 49.4, .12); put(tone(m2f(74), 1.6, 2, (1, .15, .3)), 49.6, .06); put(tone(m2f(69), 1.8, 2, (1, .15, .3)), 50.1, .06); put(tone(m2f(65), 2.2, 1.6, (1, .15, .3)), 51.0, .07); one("p3_heart", 52.8, .5, 0, 1.4); put(rec("whoosh", .6), 53.25, .4); put(sub(120, 28, 1.3, 1.4), 53.45, 1.0)
else:
    # the wall
    for a in (0, 3.6, 38.6, 41.2):
        put(air * en, a, .16)
    bed("p3_wind", 0, 4.2, .030); steps(.05, 1.0, .53, .2); put(sub(80, 36, 1.8, 2), .05, .5); number(2.55, .7, 1.4); put(sub(100, 34, 2.4, 1.6), 2.55, .8); put(rec("exps", .7), 2.55, .5); duck(4.62, 4.98, .3, .1); blow(5.05, 1.35, True); put(nm(sx("p2_crack")), 5.12, .9); put(nm(sx("p2_crack")), 5.4, .6, .3); stones(5.15, 1.4, 40, .36, (.3, .8)); one("p3_heart", 7.0, .55, 0, 1.4)
    # buildings
    put(rec("whoosh", .6), 8.45, 1.0, -.4)
    for j, a in enumerate((8.95,)):
        blow(a, 1.0, True); put(rec("rock1", .8), a, .9)
    stones(9.0, 1.5, 44, .36, (.3, .8)); put(rec("quake", .8), 9.35, .8); put(rec("sand", 1.4, b=1.0), 10.35, .22); steps(10.8, 11.2, .3, .3)
    for j, x in enumerate((-22, -11, 0, 11, 22)):
        a = 11.3 + (x + 31) / 41.0; put(rec("exp1", 1.05 - .05 * j), a, 1.15, (-.5, -.25, 0, .25, .5)[j]); put(rec("rock1", 1.1 - .05 * j), a, .8, (-.5, -.25, 0, .25, .5)[j]); put(sub(130, 34, 3, 1.1), a, .9); LOUD.append(a)
    put(rec("whoosh", .5), 11.2, 1.0); put(rec("quake", .7), 12.4, .9); stones(11.6, 2.0, 60, .32, (.3, .8)); steps(13.6, 14.1, .3, .3)
    # the scanner
    t_ = 15.85; k = 0
    while t_ < 20.5:                                                         # ticks that run faster and higher with the number
        q = (t_ - 15.85) / 4.7; put(nm(np.sin(2 * np.pi * (620 + 900 * q) * T(.03)) * np.minimum(1, T(.03) / .004)), t_, .10 + .05 * q, .2 * (-1) ** k); t_ += .16 * (1 - q) + .034; k += 1
    d = 4.0; t = T(d); put(nm(np.sin(2 * np.pi * np.cumsum(70 + 260 * (t / d) ** 2) / SR) * (t / d) ** 1.6), 16.5, .28); put(nm(F(nz(d), [200, 2600], "bandpass") * (t / d) ** 2.4), 16.5, .30); number(20.55, 1.1, 1.3); put(rec("exps", .8), 20.55, .7); put(sub(110, 36, 2.4, 1.6), 20.55, .9)
    d = 1.6; t = T(d); put(nm(F(nz(d), [300, 5000], "bandpass") * (t / d) ** 2), 20.7, .26); i0, i1 = int(22.22 * SR), int(22.30 * SR)
    for ch in (L, R):
        ch[i0:i1] *= np.linspace(1, 0, i1 - i0); ch[i1:int(23.2 * SR)] *= .05
    number(22.33, zero=True, g=1.2); one("p3_heart", 23.35, .5, 0, 1.4)
    for j in range(4):
        put(nm(np.sin(2 * np.pi * 880 * T(.05))) * np.exp(-T(.05) * 40), 23.4 + j * .13, .12)
    number(24.02, 1.0, 1.3)
    # the punch, the wall
    duck(25.45, 25.88, .3, .1); blow(25.95, 1.5, True); put(rec("whoosh", .5), 26.1, 1.0); put(rec("quake", .7), 26.4, .8); roll(26.6, 1.2, .35, 45); blow(27.75, 1.3, True); put(rec("exp1", .6), 27.80, 1.5); put(rec("exp2", .55), 28.0, 1.1, -.3); put(rec("quake", .65), 28.0, 1.3); put(rec("exp1", .5), 28.6, 1.0, .4); put(rec("rock1", .6), 28.9, 1.0, -.4); put(rec("rock2", .6), 29.3, .9, .3); stones(27.9, 2.8, 90, .42, (.35, .9)); put(sub(64, 24, .8, 3.0), 27.8, 1.1); LOUD += [28.3]
    # Mia
    bed("st_birds", 30.6, 38.6, .012, .3); steps(30.6, 31.8, .2, .16); put(nm(sx("p2_pen"))[:int(.9 * SR)], 31.98, .45); put(nm(sx("p2_pen"))[:int(1.4 * SR)], 33.0, .45); put(pp, 36.05, .34); put(sub(100, 40, 2, 1.6), 36.05, .7)
    for j, m in enumerate((62, 66, 69, 74, 78, 81)):
        put(tone(m2f(m + 12), 2.2, 1.8, (1, .2, .3)), 36.05 + j * .07, .10, (-.3, .3)[j % 2])
    bed("p3_wind", 38.6, 45.4, .060); put(sub(70, 30, 1.0, 2.6), 38.68, .7); put(rec("sand", 1.6, b=.5), 41.45, .14)
    for a in (42.85, 43.25):
        put(nm(np.sin(2 * np.pi * 760 * T(.03)) * np.minimum(1, T(.03) / .004)), a, .12)
    number(43.70, zero=True, g=1.3); put(sub(90, 24, .9, 1.8), 43.70, 1.2)
exec(SRC_.split("FXL, FXR = L.copy()")[1].split("pad((50, 57, 62, 66), 0, 3.4")[0].join(("FXL, FXR = L.copy()", "")))
if PART == "3":
    pad((45, 52, 57, 60), 0, 3.9, .020); pulse((45, 57, 52, 60), 0, 5.6, .26, .070); pad((41, 48, 53, 57), 3.8, 5.8, .022); pad((38, 45, 50, 53), 7.6, 9.2, .018); pad((45, 52, 57, 60), 9.0, 11.3, .022); pulse((45, 45, 57, 52, 45, 60, 57, 52), 9.0, 13.1, .13, .070); pad((41, 48, 53, 57), 11.2, 13.3, .022); pad((33, 40, 45), 13.2, 18.2, .020, 500); pad((38, 45, 50, 53), 19.4, 22.2, .026, 900)
    pad((45, 52, 57, 60), 22.0, 26.2, .022); pulse((33, 45, 33, 40), 22.1, 26.2, .26, .100); pad((53, 60, 65, 69), 27.0, 30.4, .013, 1300); pulse((65, 69, 72, 69), 27.1, 30.2, .30, .040); pad((38, 45, 50, 53), 30.6, 33.2, .024); pad((33, 40, 45, 48), 33.1, 39.0, .026, 500); pad((32, 39, 44, 47), 38.9, 42.7, .026, 500); pad((33, 40, 45, 48), 42.6, 45.4, .028, 600); pad((26, 38, 45), 45.3, 46.7, .030, 500); pad((57, 60, 64, 69), 46.6, 49.7, .013, 1300); pad((53, 57, 60, 65), 49.6, 52.8, .016, 900); pad((38, 45, 50, 53), 52.6, 54.46, .032, 900); pulse((38, 38, 45, 38), 53.2, 54.4, .20, .11)
else:
    pad((38, 45, 50, 53), 0, 4.9, .028, 700); pulse((38, 38, 45, 38), 0, 4.6, .26, .085); pad((33, 40, 45, 48), 6.2, 8.6, .024, 600); pad((41, 48, 53, 57), 10.0, 11.4, .020); pulse((41, 53, 48, 57), 10.2, 11.2, .2, .07); pad((38, 45, 50, 53), 12.9, 14.5, .022); pad((45, 50, 57), 14.3, 16.0, .016, 700)
    for j, ch_ in enumerate(((45, 52, 57, 60), (48, 55, 60, 64), (50, 57, 62, 65), (52, 59, 64, 68))):
        pad(ch_, 15.8 + j * 1.2, 17.2 + j * 1.2, .024 + .003 * j, 900 + 300 * j)
    pulse((57, 60, 64, 69), 15.85, 20.5, .13, .075); pad((50, 57, 62), 23.3, 25.6, .020, 900); pulse((38, 50, 45, 50), 24.0, 25.4, .17, .11); pad((38, 45, 50, 54, 57), 28.3, 32.1, .024, 1300)
    for j, ch_ in enumerate(((50, 57, 62, 66), (47, 54, 59, 62), (43, 50, 55, 59), (45, 52, 57, 61))):
        pad(ch_, 30.6 + j * 1.35, 32.2 + j * 1.35, .020, 1500)
    pulse((62, 66, 69, 74), 30.6, 36.0, .27, .050); pad((38, 50, 57, 62, 66, 69), 36.0, 38.9, .030, 2200); pulse((62, 66, 69, 74, 78, 74, 69, 66), 36.05, 38.6, .16, .070); pad((33, 40, 45, 46), 38.6, 43.8, .028, 500); pad((26, 38, 44), 43.6, 45.55, .034, 600)
TAIL = "v = load(VO)" + SRC_.split("v = load(VO)")[1]
TAIL = TAIL.replace("v = np.pad(v[:N], (0, max(0, N - len(v))));", "v = place(v);").replace("for a in (H_, Q, 38.75)", "for a in LOUD").replace(".30 * np.clip(loud", ".12 * np.clip(loud").replace("range(47)", "range(int(N / SR))")


def place(v):
    """the narrator starts after the Champion's line in part 4"""
    o = np.zeros(N); i = int(OFF * SR); n = min(len(v), N - i); o[i:i + n] = v[:n]
    if CHAMP:
        c = load(CHAMP); r_ = lambda x: np.sqrt((x[np.abs(x) > .02] ** 2).mean()); c = c * r_(v) / r_(c) * 1.1; a = int(.25 * SR); m = min(len(c), int(3.6 * SR)); o[a:a + m] += c[:m]
    return o


env = np.ones(N); tt_ = np.arange(N) / SR                                    # every blow is loud for a quarter of a second, then it leaves room for the words
for a in LOUD:
    w = np.clip((tt_ - a - .22) / .12, 0, 1) * np.clip((a + 2.0 - tt_) / .6, 0, 1); hit_ = np.ones(N)
    for b in LOUD:
        hit_ *= 1 - np.clip((tt_ - b + .03) / .03, 0, 1) * np.clip((b + .30 - tt_) / .08, 0, 1)
    env = np.minimum(env, 1 - .68 * w * hit_)
L *= env; R *= env; HB = [h * (1 - .25 * (1 - env)) for h in HB]
exec(TAIL)
