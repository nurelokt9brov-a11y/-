"""The city under the falling mountain: the street in its light, the boy on the roof, his leap, and the evening after"""
from p5_city import *
from p6_rock import *
import p5_city as CI
T_ = {}; RZ = 41.0


def build(need):
    CI.build({0}); rock(6)
    g = np.random.default_rng(2); pts = [(x + g.uniform(-.3, .3), y + g.uniform(-.3, .3)) for x in np.arange(-5.5, 5.6, 1.0) for y in np.arange(-6.5, 3.6, 1.0)]; T_["roof"] = Plates("roof", pts, lambda c: .22, C["roadm"], COL, gap=.02); T_["roof"].o.location = (0, 0, RZ)
    S = Stones(); r = random.Random(3); X = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
    for y0, x0, x1 in ((3.7, -6.2, 6.2),):                                      # the low wall along the edge
        x = x0
        while x < x1: l = r.uniform(1.0, 1.7); S.add((x + l / 2, y0, .16), X, (l / 2 - .01, .22, .30), r.random(), .2, .05, .03); x += l
    for x0 in (-6.2, 6.2):
        for i in range(8): S.add((x0, -6.4 + i * 1.35, .16), X, (.22, .66, .30), i + x0, .2, .05, .03)
    S.add((-4.4, 1.6, .75), X, (.75, .75, .85), 5, .2, .06, .02); S.add((-4.4, 1.6, 1.70), X, (.9, .9, .10), 6, .2, .04, .02); S.add((4.7, .4, .45), X, (.55, 1.2, .5), 7, .2, .05, .02); S.add((0, -1.4, -6.4), X, (6.3, 5.3, 6.1), 8, 1.2, .05, .03)
    T_["par"] = S.make("par", C["conc"] if False else C["roadm"], COL); T_["par"].location = (0, 0, RZ)


def sc_(roof=True):
    def f():
        scene(hero)(); RK["o"].hide_render = True
        for o in (T_["roof"].o, T_["par"]): o.hide_render = not roof
    return f


TINT = lambda k: (1 + .15 * k, 1 - .20 * k, 1 - .34 * k)
def B_(k=1.0, **a): d = CB(hit=-1.0, **a); d["tint"] = TINT(k); return d
def near_(cam, M, k): return Vector(cam[0]).lerp(M, k)                     # the same picture, less haze between
DN = Vector((.30, .55, .78)).normalized()


def street(q):
    """down in the street: the whole sky is one burning stone"""
    e = q.d; M = Vector((4, 118, 92)) + DN * 26 * (1 - e); place(M, 27, q.t * .08); hero.location = (0, 0, -900); hide(hero, True); cam = ((-1.6, -11.5 + 1.0 * e, 1.25), (.6, 30, 17 + 1.5 * e), 3, 17); M = near_(cam, M, .72); place(M, 27 * .72, q.t * .08); T_["roof"].o.hide_render = True
    return B_(.7 + .3 * e, time=q.t, cam=cam, shake=.012 + .05 * e, zap=[comet(cam, M, DN, 27 * .72, 1, 5)])


def roof(q):
    """he stands on the edge of a roof and looks at it. He is not in a hurry"""
    e = q.d; T_["roof"].set(np.zeros(len(T_["roof"].c)), np.zeros((len(T_["roof"].c), 2)), "flat"); M = Vector((9, 122, RZ + 58)) + DN * 40 * (1 - e); place(M, 29, q.t * .08); calm(q.t, (0, 1.6, RZ), 178, 0, 0, None, (1.4, -2.2, .5), chin=-12); cam = ((-1.7 + .5 * e, -4.6 + .9 * e, RZ + 1.0), (1.1, 14, RZ + 5.2 + .6 * e), 2 - 3 * e, 20); M = near_(cam, M, .45); place(M, 29 * .45, q.t * .08)
    return B_(1, time=q.t, cam=cam, shake=.006 + .022 * e, zap=[comet(cam, M, DN, 29 * .45, 1, 5)])


def leap_(q):
    """the roof breaks under him and he is gone"""
    pl = T_["roof"]; t = q.u; GO = .52; a = t - GO; M = Vector((-20, 112, RZ + 64)); place(M, 30, 2.4 + q.t * .08); d = np.hypot(pl.c[:, 0], pl.c[:, 1] - 1.0); k = 0 if a < -.12 else 1 - math.exp(-(a + .12) * 9); on = np.exp(-(d / 2.9) ** 2); w = max(0, a + .12)
    pl.set(on * (-.42 * k + (.55 * pl.h + .5) * math.exp(-w * 3) * min(1, w * 9) * (d > 1.0)), pl.g * (on * k * .30)[:, None])
    p = Vector((0, 1.0, RZ)); z0 = -.40 * k if a < 0 else 0
    leap(.45 + .60 * ss(t, 0, GO - .12) if a < -.12 else (1.05 + 1.6 * (a + .12) if a < 0 else 1.25 + min(.3, a * 1.2)), p + Vector((0, max(0, a) * 9, z0 + max(0, a) * 34)), 178, cock=1.2); hero_eyes(1); alive.dress(q.t + 3, Vector((1.2, -1.5, .8)) + Vector((0, 0, -4.0 if a > 0 else 1.5)), long=1.7, wide=1.5)
    cam = ((3.5, -3.9, RZ + .55), (-.5, 3.0, RZ + 1.7 + 4.5 * ss(a, .0, .28)), -4, 19); M = near_(cam, M, .45); place(M, 30 * .45, 2.4 + q.t * .08); fs = p + up * .1; dust = [(fs + Vector((math.cos(g) * (1 + 5 * k_), math.sin(g) * (1 + 5 * k_), .3)), .7 + 2.6 * k_, .9 * max(0, 1 - a * .9), .8) for g in np.arange(0, 6.2, 1.05) for k_ in [1 - math.exp(-max(0, a) * 5)]] if a > 0 else []
    L = lights(1, 0, cam[0], *body_axes()); crumbs(fs + up * .2, a, .35, k_=.16, dir_=(0, 0, 9)); Z = [comet(cam, M, Vector((-.2, .6, .8)), 30 * .45, 1, 5)] + ([aura(.6 + .4 * ss(t, 0, .4), .95)] if a < .02 else [comet(cam, (P.bone_w(hero, "upperleg01.L") + P.bone_w(hero, "head")) / 2, -up, .75, 1, 3 + 30 * min(a, .2), "|t"), (fs, "flash", math.exp(-a * 9), 2.5)])
    return B_(1, time=q.t, cam=cam, light=L, mist=dust, shake=.02 + (.16 * math.exp(-a * 5) if a > 0 else .02 * k), zap=Z)


def after(q):
    """burning crumbs of it fall behind the horizon like a rain of stars; he stands on the same roof"""
    pl = T_["roof"]; d = np.hypot(pl.c[:, 0], pl.c[:, 1] - 1.0); on = np.exp(-(d / 2.9) ** 2); pl.set(on * (-.42 + .12 * pl.h), pl.g * (on * .30)[:, None], "broken"); e = q.d; RK["o"].hide_render = True; calm(q.t, (-.1, 2.4, RZ + .02), 178, 0, 0, None, (1.9, -.6, .3), chin=-4); r = random.Random(11); cam = ((-1.5 - .3 * e, -3.6 - 1.5 * e, RZ + 1.25 + .35 * e), (.9, 14, RZ + 3.7), -1 + 2 * e, 21); Z = []
    for i in range(26):
        x, y, z = r.uniform(-95, 100), r.uniform(105, 165), r.uniform(30, 118); w = Vector((x * .22, r.uniform(2, 9), -r.uniform(13, 22))); p = Vector((x, y, RZ + z)) + w * (q.u - .4); s = r.uniform(.35, 1.0) * (1.9 if i % 6 == 0 else 1)
        if p.z > RZ - 26: Z.append(comet(cam, p, -w, s, 1, r.uniform(7, 13), "|t"))
    return B_(.35 * (1 - e), time=q.t, cam=cam, shake=.004, zap=Z)


CUT = [("street", sc_(False), street, 1.4), ("roof", sc_(), roof, 2.4), ("leap", sc_(), leap_, .95), ("after", sc_(), after, 3.2)]
SHOTS, STEP, END = timeline(CUT, [c[0] for c in CUT])
