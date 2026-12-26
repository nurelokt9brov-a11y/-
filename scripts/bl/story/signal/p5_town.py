"""A city that people live in: fronts with arches, balconies, bays, shutters, shops with awnings, corner turrets, slate roofs with dormers. The same house can be broken cell by cell. Street things (cars, lamps, wires, trees) that the wave throws about, birds, paper and sparks in the air"""
import bpy, math, random, os, numpy as np
from mathutils import Vector, Matrix
up = Vector((0, 0, 1)); FL = 3.0; TAU = 2 * math.pi
WALLS = [(.86, .46, .34), (.92, .76, .52), (.58, .70, .68), (.82, .52, .50), (.90, .84, .74), (.62, .58, .74), (.94, .66, .40), (.70, .76, .56), (.78, .40, .34), (.72, .78, .88)]
TRIM = [(1.0, .94, .84), (.98, .90, .78), (.86, .80, .82), (1.0, .98, .92)]; SLATE = [(.34, .32, .46), (.56, .30, .28), (.30, .42, .44), (.42, .34, .40)]; CLOTH = [(.86, .20, .18), (.16, .48, .52), (.96, .66, .16), (.30, .36, .66), (.36, .56, .28)]
WALL, GLASS, LIT, LEAF = 0, 1, 2, 3


class G:
    def __init__(s): s.v, s.f, s.m, s.c = [], [], [], []

    def poly(s, P, col, mat=WALL):
        b = len(s.v); s.v += [tuple(p) for p in P]; s.c += [col] * len(P); s.f.append(tuple(range(b, b + len(P)))); s.m.append(mat)

    def box(s, P, a0, a1, b0, b1, d0, d1, col, mat=WALL, back=False):
        """P(a, b, d): along the wall, up, outward"""
        q = [P(a, b, d) for d in (d0, d1) for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))]; b = len(s.v); s.v += [tuple(p) for p in q]; s.c += [col] * 8
        F = [(4, 5, 6, 7), (0, 4, 7, 3), (1, 2, 6, 5), (3, 7, 6, 2), (0, 1, 5, 4)] + ([(0, 3, 2, 1)] if back else []); s.f += [tuple(b + i for i in f) for f in F]; s.m += [mat] * len(F)

    def mesh(s, name, mats, col):
        me = bpy.data.meshes.new(name); me.from_pydata(s.v, [], s.f); v = np.array(s.v, np.float32).reshape(-1, 3); c = np.ones((len(v), 4), np.float32); c[:, :3] = np.array(s.c, np.float32).reshape(-1, 3)
        me.attributes.new("uvw", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", v.ravel()); me.attributes.new("col", "FLOAT_COLOR", "POINT").data.foreach_set("color", c.ravel()); [me.materials.append(m) for m in mats]; me.polygons.foreach_set("material_index", s.m); me.update(); o = bpy.data.objects.new(name, me); col.objects.link(o); return o


def frame_(o, u, n): return lambda a, b, d: o + u * a + up * b + n * d


def window(g, P, w, S, r, lod, shop=False, floor=1):
    """one cell of a front: wall with a real opening in it"""
    H = FL; wc, tc = S["wall"], S["trim"]; k = 1 + r.uniform(-.05, .05); wc = tuple(min(1, x * k) for x in wc)
    if shop: a0, a1, b0, b1, arch = w * .10, w * .90, .35, 2.45, S["arch"] and r.random() < .5
    else: ww = min(w * .62, S["win"]); a0, a1, b0, b1, arch = (w - ww) / 2, (w + ww) / 2, .75 if not S["tall"] else .28, 2.35, S["arch"]
    lit = r.random() < S["lit"] + (.25 if shop else 0); m = LIT if lit else GLASS; dk = (.20, .16, .22); lc = r.choice(((1, .72, .34), (1, .82, .50), (1, .60, .28))) if lit else r.choice(((.9, .9, 1), (.7, .8, 1), (1, .9, .9)))
    n = 6 if arch and lod else 1; ra = (a1 - a0) / 2; top = [(a0 + (a1 - a0) * i / n, b1 - (0 if not arch else .42 * ra * (1 - math.cos(0)) + .62 * ra * (abs(2 * i / n - 1) ** 2.2))) for i in range(n + 1)]
    if not lod:
        g.poly([P(0, 0, 0), P(w, 0, 0), P(w, H, 0), P(0, H, 0)], wc); g.poly([P(a0, b0, .03), P(a1, b0, .03), P(a1, b1, .03), P(a0, b1, .03)], lc, m); return
    g.poly([P(0, 0, 0), P(a0, 0, 0), P(a0, H, 0), P(0, H, 0)], wc); g.poly([P(a1, 0, 0), P(w, 0, 0), P(w, H, 0), P(a1, H, 0)], wc); g.poly([P(a0, 0, 0), P(a1, 0, 0), P(a1, b0, 0), P(a0, b0, 0)], wc)
    for (x0, z0), (x1, z1) in zip(top, top[1:]): g.poly([P(x0, z0, 0), P(x1, z1, 0), P(x1, H, 0), P(x0, H, 0)], wc); g.poly([P(x0, z0, -.28), P(x1, z1, -.28), P(x1, z1, 0), P(x0, z0, 0)], tc)
    D = -.28; g.poly([P(a0, b0, 0), P(a0, b0, D), P(a0, top[0][1], D), P(a0, top[0][1], 0)], tc); g.poly([P(a1, b0, D), P(a1, b0, 0), P(a1, top[-1][1], 0), P(a1, top[-1][1], D)], tc); g.poly([P(a0, b0, 0), P(a1, b0, 0), P(a1, b0, D), P(a0, b0, D)], tc)
    g.poly([P(a0, b0, D), P(a1, b0, D)] + [P(x, z, D) for x, z in reversed(top)], lc, m)
    if lod < 2: g.box(P, a0 - .12, a1 + .12, b0 - .14, b0, 0, .16, tc); return
    fr = S["fr"]; md = (a0 + a1) / 2; hb = b0 + (b1 - b0) * .66; g.box(P, md - .035, md + .035, b0, b1 - .02, D, D + .07, fr); g.box(P, a0, a1, hb - .03, hb + .03, D, D + .07, fr)
    if not shop:
        if r.random() < .55:                                                 # curtains, or somebody's plant
            q = r.choice(((.95, .88, .80), (.86, .40, .36), (.50, .62, .70))); e = r.uniform(.16, .34) * (a1 - a0); g.poly([P(a0 + .02, b0, D + .02), P(a0 + e, b0, D + .02), P(a0 + e * .55, b1 - .3, D + .02), P(a0 + .02, b1 - .3, D + .02)], q); g.poly([P(a1 - e, b0, D + .02), P(a1 - .02, b0, D + .02), P(a1 - .02, b1 - .3, D + .02), P(a1 - e * .55, b1 - .3, D + .02)], q)
        t_ = .13
        for x in (a0 - t_, a1): g.box(P, x, x + t_, b0, top[0][1] + .05, 0, .07, tc)
        for (x0, z0), (x1, z1) in zip(top, top[1:]):
            g.poly([P(x0, z0, .08), P(x1, z1, .08), P(x1, z1 + .20, .08), P(x0, z0 + .20, .08)], tc); g.poly([P(x0, z0 + .20, .08), P(x1, z1 + .20, .08), P(x1, z1 + .20, 0), P(x0, z0 + .20, 0)], tc); g.poly([P(x0, z0, 0), P(x1, z1, 0), P(x1, z1, .08), P(x0, z0, .08)], tc)
        balc = S["balc"] and (floor % 2 == S["balc"] % 2) and r.random() < .75
        if balc:
            x0, x1, dp = .12, w - .12, .95; g.box(P, x0, x1, -.02, .12, 0, dp, tc); [g.box(P, x, x + .14, -.5, -.02, 0, .55, tc) for x in (x0 + .15, x1 - .29)]; g.box(P, x0, x1, 1.02, 1.09, dp - .07, dp, fr); nb = 9
            for i in range(nb + 1): x = x0 + (x1 - x0 - .03) * i / nb; g.box(P, x, x + .03, .12, 1.02, dp - .05, dp - .02, fr)
            for x in (x0, x1 - .04): g.box(P, x, x + .04, 1.02, 1.09, 0, dp, fr); [g.box(P, x, x + .03, .12, 1.02, dp * j / 4, dp * j / 4 + .03, fr) for j in (1, 2, 3)]
            if r.random() < .5: tuft(g, P, r, x0 + .25, x1 - .25, .95, dp + .05, 16)
            if r.random() < .3:                                              # washing on the rail
                [g.poly([P(x, .35, dp + .03), P(x + .34, .35 + r.uniform(-.1, .05), dp + .06), P(x + .34, 1.06, dp + .02), P(x, 1.06, dp + .02)], r.choice(CLOTH + TRIM)) for x in np.arange(x0 + .2, x1 - .5, .45)]
        else:
            g.box(P, a0 - .22, a1 + .22, b0 - .13, b0, 0, .22, tc)
            if S["shut"]:
                for x in (a0 - .13 - ra * .85, a1 + .13): g.box(P, x, x + ra * .85, b0 + .02, top[0][1] + .02, .02, .07, S["shc"]); [g.box(P, x + .05, x + ra * .85 - .05, b0 + .15 + j * .24, b0 + .20 + j * .24, .07, .095, tuple(v * .8 for v in S["shc"])) for j in range(int((top[0][1] - b0 - .2) / .24))]
            elif r.random() < .30: g.box(P, a0, a1, b0, b0 + .20, .02, .24, (.55, .30, .22)); tuft(g, P, r, a0, a1, b0 + .22, .14, 14)
    else:
        c = S["awn"]; ns = 8; dp = 1.25
        if S["shopk"] % 3 < 2:
            for i in range(ns):                                              # striped awning with a scalloped edge
                x0, x1 = w * .04 + w * .92 * i / ns, w * .04 + w * .92 * (i + 1) / ns; q = c if i % 2 else (.98, .94, .86); g.poly([P(x0, 2.10, dp), P(x1, 2.10, dp), P(x1, 2.66, .05), P(x0, 2.66, .05)], q); g.poly([P(x0, 2.10, dp), P((x0 + x1) / 2, 1.84, dp + .02), P(x1, 2.10, dp)], q)
        g.box(P, w * .06, w * .94, 2.56, 2.95, 0, .16, S["shc"]); r2 = random.Random(int(w * 1000) + floor)
        x = w * .16
        while x < w * .80: e = r2.uniform(.10, .26); g.box(P, x, x + e, 2.66, 2.85, .16, .19, (1, .88, .56)); x += e + r2.uniform(.05, .12)     # letters nobody can read from here
        g.box(P, a0, a1, 0, .35, 0, .10, tuple(v * .7 for v in S["shc"]))


def tuft(g, P, r, a0, a1, b, d, n):
    for _ in range(n):
        a, h = r.uniform(a0, a1), r.uniform(.12, .34); e = r.uniform(-.14, .14); z = d + r.uniform(-.1, .12); g.poly([P(a - .07, b, z), P(a + .07, b, z), P(a + e, b + h, z + r.uniform(-.1, .16))], r.choice(((.34, .56, .26), (.46, .66, .30), (.26, .46, .30), (.90, .36, .40), (.98, .76, .30))), LEAF)


def house(x, y, w, l, h, seed, tz, lod, mats, col, street=0):
    """tz(px, py) = height the wall still has there (None: whole). street = -1 / 1: on which side of the house the street runs"""
    r = random.Random(seed * 13 + 5); g = G(); q = r.random(); S = dict(wall=WALLS[seed % len(WALLS)], trim=TRIM[seed // 7 % 4], arch=r.random() < .5, win=r.uniform(1.15, 1.7), tall=r.random() < .45, lit=.22 if tz is None else .05, fr=r.choice(((.16, .14, .20), (.94, .90, .86), (.20, .30, .32))), balc=r.choice((0, 1, 1, 2)), shut=r.random() < .45, shc=r.choice(((.20, .40, .42), (.46, .20, .20), (.26, .30, .48), (.30, .42, .28))), awn=r.choice(CLOTH), shopk=r.randrange(9))
    nf = max(2, int(round(h / FL))); h = nf * FL; X0, X1, Y0, Y1 = x - w / 2, x + w / 2, y - l / 2, y + l / 2; ch = r.choice((1.3, 2.0, 2.6)); rnd = r.random() < .5
    def corner(cx, cy, sx, sy):
        """cut or rounded corner, in order"""
        k = 4 if rnd and lod else 1; c = Vector((cx - sx * ch, cy - sy * ch)); return [(c.x + sx * ch * math.sin(a), c.y + sy * ch * math.cos(a)) for a in [i / k * math.pi / 2 for i in range(k + 1)]] if rnd else [(cx - sx * ch, cy), (cx, cy - sy * ch)]
    ring = []                                                                # counter-clockwise from the south west
    for cx, cy, sx, sy, cutit in ((X0, Y0, -1, -1, street < 0 or 1), (X1, Y0, 1, -1, 1), (X1, Y1, 1, 1, 0), (X0, Y1, -1, 1, 0)):
        c = corner(cx, cy, sx, sy) if (cutit and ((sx > 0) == (street > 0) or not street)) else [(cx, cy)]; ring += c if (sx * sy > 0) != (sx > 0 or True) else c
    c_ = Vector((x, y)); ring = sorted(set((round(a, 4), round(b, 4)) for a, b in ring), key=lambda p: math.atan2(p[1] - y, p[0] - x)); m = len(ring); tower = lod and tz is None and r.random() < .55; bay = r.random() < .6; dent = r.random() < .6; mid = r.choice((1, 2, 3))
    for i in range(m):
        A, B = Vector((*ring[i], 0)), Vector((*ring[(i + 1) % m], 0)); L = (B - A).length; u = (B - A) / L; n = Vector((u.y, -u.x, 0)); seen = lod >= 2 and (n.x * -street > -.2 or not street) ; ld = lod if seen or lod < 2 else 1; nb = max(1, int(round(L / r.uniform(2.6, 3.3)))); cw = L / nb
        for b in range(nb):
            o = A + u * cw * b; ce = o + u * cw / 2; t = h if tz is None else tz(ce.x, ce.y); out_ = .75 if bay and ld and nb >= 3 and b % 3 == 1 else 0
            for f in range(nf):
                z = f * FL; of = out_ if f else 0; P = frame_(o + up * z + n * of, u, n)
                if z + FL * .55 > t:
                    if z < t + FL:                                           # the broken edge: teeth of masonry
                        k = 4; hs = [max(0, min(FL, (t - z) + r.uniform(-.2, 1.5))) for _ in range(k + 1)]; [g.poly([P(cw * j / k, 0, 0), P(cw * (j + 1) / k, 0, 0), P(cw * (j + 1) / k, hs[j + 1], 0), P(cw * j / k, hs[j], 0)], tuple(v * .8 for v in S["wall"])) for j in range(k)]
                    break
                window(g, P, cw, S, r, ld, shop=(f == 0 and lod >= 1 and nb > 1), floor=f)
                if of: g.poly([P(0, 0, -of), P(0, 0, 0), P(0, FL, 0), P(0, FL, -of)], S["wall"]); g.poly([P(cw, 0, 0), P(cw, 0, -of), P(cw, FL, -of), P(cw, FL, 0)], S["wall"]); f == 1 and g.poly([P(0, 0, -of), P(cw, 0, -of), P(cw, 0, 0), P(0, 0, 0)], S["trim"]); f == nf - 1 and g.poly([P(0, FL, 0), P(cw, FL, 0), P(cw * .8, FL + .7, -of), P(cw * .2, FL + .7, -of)], SLATE[seed % 4])
        if tz is None or lod:
            P = frame_(A, u, n)
            for f, d_, e in ((1, .22, .26), (mid + 1, .14, .18)) + (((nf, .55, .34),) if tz is None else ()):
                if f <= nf and (tz is None or min(tz(A.x, A.y), tz(B.x, B.y)) > f * FL + .5): g.box(P, -d_ * .6, L + d_ * .6, f * FL - e, f * FL + .04, 0, d_, S["trim"])
            if tz is None and dent and ld == 2: [g.box(P, a, a + .16, nf * FL - .62, nf * FL - .34, 0, .34, S["trim"]) for a in np.arange(.1, L - .2, .42)]
    if tz is None:                                                           # the roof
        k = seed % 4 if lod else seed % 2; sl = SLATE[seed // 3 % 4]; R0 = [Vector((*p, h)) for p in ring]; cc = Vector((x, y, h)); o_ = [p + (p - cc).normalized() * .35 for p in R0]
        if k in (0, 1):                                                      # slate, steep then flat
            i1 = [cc + Vector(((p.x - x) * .74, (p.y - y) * .74, 2.7)) for p in R0]; i2 = [cc + Vector(((p.x - x) * .30, (p.y - y) * .30, 3.9 if k else 3.0)) for p in R0]
            for a, b in ((o_, i1), (i1, i2)): [g.poly([a[i], a[(i + 1) % m], b[(i + 1) % m], b[i]], sl) for i in range(m)]
            g.poly(i2, sl)
            for i in range(m):
                A, B = o_[i], o_[(i + 1) % m]; L = (B - A).length
                if L < 5 or not lod: continue
                u = (B - A).normalized(); n = Vector((u.y, -u.x, 0))
                for a in np.arange(1.8, L - 1.4, 3.2):
                    P = frame_(A + u * a + up * .15 - n * .55, u, n); lt = r.random() < .5; g.box(P, 0, 1.3, 0, 1.45, -1.6, 0, S["trim"]); g.poly([P(.2, .2, .02), P(1.1, .2, .02), P(1.1, 1.3, .02), P(.2, 1.3, .02)], (1, .74, .40) if lt else (.8, .85, 1), LIT if lt else GLASS); g.poly([P(-.15, 1.45, .12), P(1.45, 1.45, .12), P(.65, 2.15, .12)], S["trim"]); g.poly([P(-.15, 1.45, .12), P(.65, 2.15, .12), P(.65, 2.15, -1.6), P(-.15, 1.45, -1.6)], sl); g.poly([P(.65, 2.15, .12), P(1.45, 1.45, .12), P(1.45, 1.45, -1.6), P(.65, 2.15, -1.6)], sl)
        else:                                                                # a terrace people use
            g.poly(R0, (.60, .54, .56))
            for i in range(m): A, B = R0[i], R0[(i + 1) % m]; L = (B - A).length; u = (B - A) / L; n = Vector((u.y, -u.x, 0)); g.box(frame_(A, u, n), 0, L, 0, .75, -.22, .02, S["trim"], back=True)
            P = frame_(cc, Vector((1, 0, 0)), Vector((0, -1, 0)))
            if k == 2:                                                       # water tank on legs
                [g.box(P, a - .08, a + .08, 0, 1.9, b - .08, b + .08, (.24, .20, .24), back=True) for a in (-.8, .8) for b in (-.8, .8)]; q = 14; c0 = [cc + Vector((1.35 * math.cos(TAU * i / q), 1.35 * math.sin(TAU * i / q), 1.9)) for i in range(q)]; [g.poly([c0[i], c0[(i + 1) % q], c0[(i + 1) % q] + up * 2.3, c0[i] + up * 2.3], (.62, .38, .28)) for i in range(q)]; [g.poly([c0[i] + up * 2.3 + (c0[i] - cc - up * 1.9) * .1, c0[(i + 1) % q] + up * 2.3 + (c0[(i + 1) % q] - cc - up * 1.9) * .1, cc + up * 5.3], (.36, .30, .36)) for i in range(q)]
            else:                                                            # hut, garden, sunshade
                g.box(P, -1.6, 1.4, 0, 2.5, -1.3, 1.3, S["wall"], back=True); g.box(P, -1.9, 1.7, 2.5, 2.7, -1.6, 1.6, sl, back=True); [tuft(g, frame_(cc + Vector((a, b, .1)), Vector((1, 0, 0)), Vector((0, -1, 0))), r, -1, 1, .4, 0, 40) for a, b in ((-w * .3, -l * .3), (w * .3, -l * .3), (w * .3, l * .3))]
            a = Vector((w * .22, -l * .2, 0)); g.box(frame_(cc + a, Vector((1, 0, 0)), Vector((0, -1, 0))), -.025, .025, 0, 5.2, -.025, .025, (.2, .18, .22), back=True); [g.box(frame_(cc + a, Vector((1, 0, 0)), Vector((0, -1, 0))), -e, e, z, z + .04, -.02, .02, (.2, .18, .22), back=True) for e, z in ((.7, 4.6), (.5, 4.0), (.35, 3.5))]
        for _ in range(2): a, b = r.uniform(-.28, .28) * w, r.uniform(-.28, .28) * l; g.box(frame_(cc + Vector((a, b, 1.2)), Vector((1, 0, 0)), Vector((0, -1, 0))), -.45, .45, 0, 3.0, -.32, .32, (.66, .38, .32), back=True); g.box(frame_(cc + Vector((a, b, 4.2)), Vector((1, 0, 0)), Vector((0, -1, 0))), -.55, .55, 0, .18, -.42, .42, S["trim"], back=True)
        if tower:                                                            # a round corner tower with a cap
            p = Vector((X0 if street > 0 else X1, Y0, 0)) + Vector((.9 if street > 0 else -.9, .9, 0)); rad = 2.0; q = 10; z1 = nf + r.choice((1, 1, 2)); V = [p + Vector((rad * math.cos(TAU * i / q), rad * math.sin(TAU * i / q), 0)) for i in range(q)]
            for f in range(1, z1):
                for i in range(q):
                    A, B = V[i], V[(i + 1) % q]; L = (B - A).length; u = (B - A) / L; n = Vector((u.y, -u.x, 0)); S2 = dict(S, balc=0, shut=False, win=.72, arch=True); window(g, frame_(A + up * f * FL, u, n), L, S2, r, min(lod, 2), floor=f)
                    if f == z1 - 1: g.box(frame_(A + up * (z1 * FL), u, n), -.12, L + .12, -.2, .12, 0, .32, S["trim"])
            g.poly([v + up * FL for v in reversed(V)], S["trim"]); z = z1 * FL + .12; prof = r.choice((((2.35, 0), (1.5, 1.6), (.7, 3.6), (.06, 6.4)), ((2.3, 0), (2.35, .9), (1.9, 2.0), (1.0, 2.9), (.12, 3.4), (.05, 5.0))))
            for (r0, z0), (r1, z2) in zip(prof, prof[1:]): [g.poly([p + Vector((r0 * math.cos(TAU * i / 14), r0 * math.sin(TAU * i / 14), z + z0)), p + Vector((r0 * math.cos(TAU * (i + 1) / 14), r0 * math.sin(TAU * (i + 1) / 14), z + z0)), p + Vector((r1 * math.cos(TAU * (i + 1) / 14), r1 * math.sin(TAU * (i + 1) / 14), z + z2)), p + Vector((r1 * math.cos(TAU * i / 14), r1 * math.sin(TAU * i / 14), z + z2))], sl) for i in range(14)]
    return g.mesh("house", mats, col)


def mats(tex):
    """wall photo times paint; glass with the evening in it; lit rooms; leaves"""
    M = []
    for k, name in enumerate(("hwall", "hglass", "hlit", "hleaf")):
        m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes, nt.links; at = N.new("ShaderNodeAttribute"); at.attribute_name = "col"; o = N.new("ShaderNodeOutputMaterial"); m.use_backface_culling = False
        def mul(a, c):
            v = N.new("ShaderNodeVectorMath"); v.operation = "MULTIPLY"; L.new(a, v.inputs[0])
            if isinstance(c, tuple): v.inputs[1].default_value = c
            else: L.new(c, v.inputs[1])
            return v.outputs[0]
        ge = N.new("ShaderNodeNewGeometry")
        if k in (0, 3):
            p = N.new("ShaderNodeAttribute"); p.attribute_name = "uvw"; c = at.outputs["Color"]
            if k == 0: mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (.24,) * 3; L.new(p.outputs["Vector"], mp.inputs[0]); t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(tex, check_existing=True); t.projection = "BOX"; t.projection_blend = .1; L.new(mp.outputs[0], t.inputs[0]); hs = N.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = .25; hs.inputs["Value"].default_value = 2.0; L.new(t.outputs[0], hs.inputs["Color"]); c = mul(c, hs.outputs[0])
            d = N.new("ShaderNodeBsdfDiffuse"); L.new(c, d.inputs[0]); e = N.new("ShaderNodeEmission"); L.new(mul(c, (.21, .17, .26)), e.inputs[0]); e.inputs[1].default_value = 1.5; s = N.new("ShaderNodeAddShader"); L.new(d.outputs[0], s.inputs[0]); L.new(e.outputs[0], s.inputs[1]); L.new(s.outputs[0], o.inputs[0])
        else:                                                                # glass: sky below the horizon line of the reflection, clouds of it broken by panes
            rf = N.new("ShaderNodeTexCoord"); ns = N.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 1.6 if k == 1 else .9; L.new(ge.outputs["Position"], ns.inputs["Vector"]); rm = N.new("ShaderNodeValToRGB"); L.new(ns.outputs[0], rm.inputs[0]); E = rm.color_ramp.elements; E[0].position, E[1].position = .38, .66; E[0].color, E[1].color = (((.030, .035, .085, 1), (.30, .20, .28, 1)) if k == 1 else ((.55, .30, .10, 1), (1.3, .85, .40, 1))); e = N.new("ShaderNodeEmission"); L.new(mul(rm.outputs[0], at.outputs["Color"]), e.inputs[0]); L.new(e.outputs[0], o.inputs[0])
        M.append(m)
    return M


def car(k, M, col):
    """a small round town car, about 3.9 m; x across, y along"""
    c = [(.80, .22, .18), (.20, .46, .54), (.94, .72, .24), (.86, .84, .80), (.32, .36, .58), (.42, .58, .36)][k % 6]; g = G(); dk = (.13, .12, .16)
    prof = [(-1.95, .42, .78), (-1.90, .80, .82), (-1.30, .92, .84), (-.98, .97, .84), (.95, .98, .84), (1.55, .92, .82), (1.93, .74, .78), (1.97, .42, .74)]; cab = [(-.98, .95, .78), (-.42, 1.42, .66), (.55, 1.48, .66), (1.22, .97, .76)]
    for (y0, z0, w0), (y1, z1, w1) in zip(prof, prof[1:]): g.poly([Vector((-w0 * .94, y0, z0)), Vector((w0 * .94, y0, z0)), Vector((w1 * .94, y1, z1)), Vector((-w1 * .94, y1, z1))], c); [g.poly([Vector((s * w0, y0, .30)), Vector((s * w1, y1, .30)), Vector((s * w1, y1, z1 - .10)), Vector((s * w0, y0, z0 - .10))], c) for s in (-1, 1)]; [g.poly([Vector((s * w0, y0, z0 - .10)), Vector((s * w1, y1, z1 - .10)), Vector((s * w1 * .94, y1, z1)), Vector((s * w0 * .94, y0, z0))], c) for s in (-1, 1)]
    for (y0, z0, w0), (y1, z1, w1) in zip(cab, cab[1:]):
        gl = z1 != 1.48; g.poly([Vector((-w0, y0, z0)), Vector((w0, y0, z0)), Vector((w1, y1, z1)), Vector((-w1, y1, z1))], (.8, .9, 1) if gl else c, GLASS if gl else WALL)
    for s in (-1, 1):
        g.poly([Vector((s * w_, y_, z_)) for y_, z_, w_ in cab], c); g.poly([Vector((s * (w_ + .012), y_ * .86 + .02, z_ * .92 + .045)) for y_, z_, w_ in cab], (.8, .9, 1), GLASS)
        for y in (-1.22, 1.22):                                              # wheels
            q = 14; V = [Vector((s * .86, y + .33 * math.cos(TAU * i / q), .33 + .33 * math.sin(TAU * i / q))) for i in range(q)]; g.poly(V, dk); [g.poly([V[i], V[(i + 1) % q], V[(i + 1) % q] - Vector((s * .24, 0, 0)), V[i] - Vector((s * .24, 0, 0))], dk) for i in range(q)]; g.poly([Vector((s * .872, y + .18 * math.cos(TAU * i / 10), .33 + .18 * math.sin(TAU * i / 10))) for i in range(10)], (.72, .70, .74))
    for s in (-1, 1): g.poly([Vector((s * .52 + .15 * math.cos(TAU * i / 10), -1.955, .62 + .13 * math.sin(TAU * i / 10))) for i in range(10)], (1, .92, .70), LIT); g.poly([Vector((s * .56 + .11 * math.cos(TAU * i / 8), 1.985, .62 + .08 * math.sin(TAU * i / 8))) for i in range(8)], (.9, .16, .10))
    P = frame_(Vector((0, 0, 0)), Vector((1, 0, 0)), Vector((0, -1, 0))); g.box(P, -.80, .80, .30, .44, 1.90, 2.05, (.70, .68, .72), back=True); g.box(P, -.80, .80, .30, .44, -2.05, -1.93, (.70, .68, .72), back=True); o = g.mesh("car%d" % k, M, col); return o


def tree(k, M, col, burnt=False):
    """a plane tree: forked trunk, crown of leaf clusters"""
    r = random.Random(k); g = G()
    def limb(a, b, ra, rb, n=6):
        d = (b - a).normalized(); s = d.orthogonal().normalized(); t = d.cross(s); [g.poly([a + (s * math.cos(TAU * i / n) + t * math.sin(TAU * i / n)) * ra, a + (s * math.cos(TAU * (i + 1) / n) + t * math.sin(TAU * (i + 1) / n)) * ra, b + (s * math.cos(TAU * (i + 1) / n) + t * math.sin(TAU * (i + 1) / n)) * rb, b + (s * math.cos(TAU * i / n) + t * math.sin(TAU * i / n)) * rb], (.40, .29, .28) if not burnt else (.16, .13, .15)) for i in range(n)]
    tip = []; top = Vector((r.uniform(-.2, .2), r.uniform(-.2, .2), 2.3)); limb(Vector((0, 0, -.2)), top, .19, .13)
    for i in range(6):
        a = TAU * i / 6 + r.random(); e = top + Vector((math.cos(a) * r.uniform(.7, 1.3), math.sin(a) * r.uniform(.7, 1.3), r.uniform(.9, 2.0))); limb(top, e, .09, .05, 5); tip.append(e)
        for _ in range(2): f = e + Vector((r.uniform(-.8, .8), r.uniform(-.8, .8), r.uniform(.2, .9))); limb(e, f, .045, .015, 4); tip.append(f)
    if not burnt:
        for e in tip:
            for _ in range(58): p = e + Vector((r.gauss(0, .42), r.gauss(0, .42), r.gauss(.1, .30))); s = r.uniform(.10, .20); a = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized(); b = a.orthogonal().normalized(); q = .7 + .5 * min(1, max(0, (p.z - 2.6) / 2.4)); g.poly([p - a * s, p + b * s * .5, p + a * s, p - b * s * .5], tuple(v * q for v in r.choice(((.40, .58, .26), (.50, .66, .28), (.72, .62, .26), (.86, .52, .24)))), LEAF)
    return g.mesh("tree", M, col)


class Street:
    """everything that stands in the street. After the wave a thing flies away from the old one, tumbles and lies where it fell"""
    def __init__(s, M, col, ph, cut, keep, full=True):
        s.L = []; s.cut = cut
        if not full: return
        r = random.Random(12); s.cut = cut; cars = [car(k, M, col) for k in range(6)]; trees = [tree(k, M, col) for k in range(3)]; lamp = ph("street_lamp_01"); hyd = ph("fire_hydrant"); [setattr(o, "hide_render", True) for o in cars + trees]
        def put(me, x, y, rz, m, sc=1.0, z=0.0):
            o = bpy.data.objects.new("prop", me); col.objects.link(o); o.scale = (sc,) * 3; s.L.append((o, Vector((x, y, z)), math.radians(rz), m, r.random(), r.uniform(-1, 1)))
        for sd in (-1, 1):
            y = -16.0
            while y < 78:
                if y < -9 or not keep(sd * 5.35, y): put(cars[r.randrange(6)].data, sd * (5.35 + r.uniform(-.1, .1)), y, r.choice((0, 180)) + r.uniform(-3, 3), 1.0)
                y += r.choice((4.7, 5.0, 9.5))
            for y in np.arange(-13, 80, 9.0): put(trees[r.randrange(3)].data, sd * 6.45, y + 1.0, r.uniform(0, 360), .55, r.uniform(1.0, 1.35))
            for y in np.arange(-10.5, 80, 13.5): lamp and put(lamp, sd * 6.2, y, 90 if sd > 0 else -90, .8)
            for y in np.arange(-8, 60, 8.3): hyd and r.random() < .4 and put(hyd, sd * 6.1, y + 3, 0, .5)
        s.L += []; put(cars[2].data, -2.4, 15, 172, 1.0); put(cars[0].data, 2.3, 24, 4, 1.0); put(cars[4].data, -2.2, 33, 184, 1.0); put(cars[3].data, 2.5, 44, 3, 1.0)

    def set(s, t, sp=95.0):
        for o, p, rz, m, k, j in s.L:
            d = math.hypot(p.x, p.y - 1); a = t - d / sp - .02
            if p.y < 2.5 or a <= 0: o.location = p; o.rotation_euler = (0, 0, rz); continue
            v = Vector((p.x * .25 + j * 2.5, 9 + 9 * k, 0)) * (1.25 - .4 * m); vz = (9 + 6 * k) * (1.2 - .35 * m); T = 2 * vz / 9.8; b = min(a, T); q = p + v * b + up * (vz * b - 4.9 * b * b); g_ = -s.cut(q.x, q.y) - .1; w = (1.0 + 2.2 * k) * (1.5 - .6 * m); e = 1 if a < T else max(0, 1 - 1.0)
            if a >= T: q.z = g_ + .25 * m                                   # lies on its side or its roof
            fin = Vector((math.pi * round(w * T / math.pi) + j * .35, j * .5, rz + 2 * j * T)); tum = Vector((w * b, j * 1.6 * b, rz + 2 * j * b)); u = min(1, b / T) ** 3; o.location = q; o.rotation_euler = tum.lerp(fin, u) if a < T else fin


class Life:
    """birds, scraps of paper or leaves, sparks: one mesh each, moved by a formula"""
    def __init__(s, M, col, nb=34, np_=130, ne=170, leaf=False):
        s.leaf = leaf
        s.r = np.random.default_rng(6); s.nb, s.np, s.ne = nb, np_, ne; s.B = s.new("birds", nb * 6, [(6 * i + a, 6 * i + b, 6 * i + c) for i in range(nb) for a, b, c in ((0, 1, 2), (0, 2, 3), (4, 0, 2), (0, 5, 2))], (.10, .08, .13), M[LEAF], col); s.P = s.new("paper", np_ * 4, [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(np_)], None, M[LEAF], col); s.E = s.new("embers", ne * 4, [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(ne)], (1, .55, .16), M[LIT], col)
        s.q = s.r.random((max(nb, np_, ne), 8))

    def new(s, name, n, F, c, m, col):
        me = bpy.data.meshes.new(name); me.from_pydata([(0, 0, -900)] * n, [], F); a = np.ones((n, 4), np.float32); s.r = np.random.default_rng(6)
        if c: a[:, :3] = c
        else: P_ = np.array(((.86, .52, .22), (.72, .60, .24), (.50, .60, .26), (.80, .36, .22), (.94, .74, .36))) if s.leaf else np.array(((.98, .94, .86), (.92, .86, .78), (.86, .60, .30), (.70, .74, .84), (.62, .60, .30))); a[:, :3] = P_[s.r.integers(0, 5, n // 4)].repeat(4, 0)
        me.attributes.new("col", "FLOAT_COLOR", "POINT").data.foreach_set("color", a.ravel()); me.materials.append(m); o = bpy.data.objects.new(name, me); col.objects.link(o); return o

    def set(s, t, c, f, wind=(1.6, .5, .25), paper=1.0, embers=1.0, birds=None, size=1.0, box=(5.5, 9, 3.2)):
        """c = camera place, f = direction it looks (the scraps fly in the space before it). birds = (centre, radius, height, count)"""
        q = s.q; f = np.array(f, float); f /= np.linalg.norm(f); sd = np.array((f[1], -f[0], 0)); sd /= np.linalg.norm(sd) + 1e-6; bx = np.array(box); W_ = np.array(wind)
        def swarm(n, sp, sz, ob, k, rise=0):
            u = q[:n]; w = W_ * sp; loc = np.array((w @ sd, w @ np.array((f[0], f[1], 0)), w[2] + rise)); a = (u[:, :3] + loc[None] * t / (2 * bx) * (.6 + .8 * u[:, 3:4])) % 1; x = (a[:, 0] * 2 - 1) * bx[0] + .25 * np.sin(t * 2.3 + u[:, 4] * 9); y = 1.1 + a[:, 1] * bx[1] * 1.6; z = (a[:, 2] * 2 - .75) * bx[2] + .2 * np.sin(t * 3.1 + u[:, 5] * 9); p = np.array(c)[None] + sd[None] * x[:, None] * (.35 + y[:, None] / bx[1]) + np.array((f[0], f[1], 0))[None] * y[:, None] + np.array((0, 0, 1))[None] * z[:, None]
            g1, g2 = t * (3 + 5 * u[:, 6]) + u[:, 4] * 9, t * (2 + 4 * u[:, 7]) + u[:, 5] * 9; e1 = np.stack([np.cos(g1), np.sin(g1), .5 * np.sin(g2)], 1); e2 = np.stack([-np.sin(g1) * np.cos(g2), np.cos(g1) * np.cos(g2), np.sin(g2)], 1); h = (sz * (.5 + u[:, 3]))[:, None] * (u[:, 7:8] < k); V = np.stack([p - e1 * h * 1.3, p - e2 * h * .55 + e1 * h * .2, p + e1 * h * 1.3, p + e2 * h * .55 + e1 * h * .2], 1) if s.leaf and ob is s.P else np.stack([p - e1 * h - e2 * h * .7, p + e1 * h - e2 * h * .7, p + e1 * h + e2 * h * .7, p - e1 * h + e2 * h * .7], 1); ob.data.vertices.foreach_set("co", V.astype(np.float32).ravel()); ob.data.update(); ob.hide_render = k <= 0
        swarm(s.np, 1.0, .045 * size, s.P, paper); swarm(s.ne, .55, .011 * size, s.E, embers, .9)
        s.B.hide_render = birds is None
        if birds is not None:
            bc, br, bh, bn = birds; u = q[:s.nb]; a = u[:, 0] * TAU + t * (.35 + .12 * u[:, 1]); R_ = br * (.55 + .6 * u[:, 2]); p = np.array(bc)[None] + np.stack([R_ * np.cos(a), R_ * np.sin(a) * .7, bh * (u[:, 3] - .5) + bh * .15 * np.sin(t * 1.3 + 9 * u[:, 4])], 1); d = np.stack([-np.sin(a), np.cos(a) * .7, 0 * a], 1); d /= np.linalg.norm(d, axis=1, keepdims=True); si = np.stack([d[:, 1], -d[:, 0], 0 * a], 1); fl = np.sin(t * (11 + 5 * u[:, 5]) + 9 * u[:, 6])[:, None]; z = np.array((0, 0, 1.0))[None]; h = br * .034 * (.7 + .6 * u[:, 7:8]) * (np.arange(s.nb)[:, None] < bn)
            V = np.stack([p + d * h * .5, p + si * h * .25, p - d * h * .5, p - si * h * .25, p + si * h * 1.5 + z * h * fl - d * h * .3, p - si * h * 1.5 + z * h * fl - d * h * .3], 1); s.B.data.vertices.foreach_set("co", V.astype(np.float32).ravel()); s.B.data.update()


LIFE = {}


def air(d, col, birds=None, wind=(1.6, .5, .25), paper=.6, embers=0, size=1.0, box=(5.5, 9, 3.2), t=None):
    """leaves and birds in a scene that is already described; gives the description back"""
    if "l" not in LIFE: LIFE["l"] = Life(mats(os.path.join("/home/user/-/assets/ph/tex/", "concrete_wall_008/concrete_wall_008_diff_2k.jpg")), col, leaf=True)
    c, g = Vector(d["cam"][0]), Vector(d["cam"][1]); LIFE["l"].set(d.get("time", 0) if t is None else t, c, g - c, wind, paper, embers, birds, size, box); return d


def falls(col, per=2):
    """water runs off the edge of every hanging island; the islands breathe up and down"""
    m = bpy.data.materials.new("water"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); at = N.new("ShaderNodeAttribute"); at.attribute_name = "uvw"; mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (5, .9, 1); L.new(at.outputs["Vector"], mp.inputs[0]); ns = N.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 2.2; L.new(mp.outputs[0], ns.inputs["Vector"]); rm = N.new("ShaderNodeValToRGB"); L.new(ns.outputs[0], rm.inputs[0]); E = rm.color_ramp.elements; E[0].position, E[1].position = .40, .62; E[0].color, E[1].color = (.36, .33, .52, 1), (.92, .76, .74, 1); e = N.new("ShaderNodeEmission"); L.new(rm.outputs[0], e.inputs[0]); o = N.new("ShaderNodeOutputMaterial"); L.new(e.outputs[0], o.inputs[0]); LIFE["w"] = mp; LIFE["isl"] = []; r = random.Random(8)
    for q in [o for o in bpy.data.objects if o.name.startswith("isl") and o.type == "MESH" and not o.parent]:
        n = len(q.data.vertices); v = np.empty(n * 3, np.float32); q.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3); W = np.array(q.matrix_basis); w = v @ W[:3, :3].T; sz = float(np.ptp(w[:, 0])); hi = np.quantile(w[:, 2], .80); top = w[(w[:, 2] > hi - .12 * np.ptp(w[:, 2])) & (w[:, 2] < hi + .05 * np.ptp(w[:, 2]))]; vs, uv, fs = [], [], []; LIFE["isl"].append((q, q.location.copy(), r.uniform(0, 6)))
        if not len(top): continue
        for j in range(per):
            x0 = r.uniform(-.30, .30) * sz; near = top[np.abs(top[:, 0] - x0) < .06 * sz]
            if not len(near): continue
            p = near[np.argmin(near[:, 1])]; wd = sz * r.uniform(.018, .040); H = sz * r.uniform(.9, 1.5); k = 16; b = len(vs)
            for i in range(k + 1):
                f = i / k; y = p[1] - sz * (.012 + .05 * min(1, f * 4) ** .5); z = p[2] + .01 * sz - H * f ** 1.5; ww = wd * (1 + .5 * f) * (1 - max(0, f - .55) / .45 * .96)
                for g in range(5): a = g / 2 - 1; vs.append((p[0] + a * ww, y - .3 * ww * (1 - a * a), z)); uv.append((a * .5 + j, -f * H / sz * 6, r.random() * .01))
            fs += [(b + i * 5 + g, b + i * 5 + g + 1, b + i * 5 + g + 6, b + i * 5 + g + 5) for i in range(k) for g in range(4)]
        me = bpy.data.meshes.new("fall"); me.from_pydata([tuple(c) for c in vs], [], fs); me.attributes.new("uvw", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", [c for u in uv for c in u]); me.materials.append(m); o = bpy.data.objects.new("fall", me); col.objects.link(o); LIFE["isl"][-1] += (o,)


def flow(t):
    if "w" in LIFE: LIFE["w"].inputs["Location"].default_value = (0, t * 2.2, t * .15)
    for q, p, ph, *f in LIFE.get("isl", []):
        q.location = p + up * (.35 * q.scale.x * math.sin(t * .55 + ph))
        for o in f: o.location = q.location; o.hide_render = q.hide_render


def bite(g, rr, cz, y=0.0):
    """tear a hole with the outline rr(angle) round (0, cz) out of a wall that stands in the plane y"""
    V, F, MT, CL = [], [], [], []
    def put(P, c, m):
        b = len(V); V.extend(P); CL.extend(c); F.append(tuple(range(b, b + len(P)))); MT.append(m)
    def cut(P, c, m, dep=0):
        x = [p[0] for p in P]; z = [p[2] - cz for p in P]; a = [math.hypot(i, j) for i, j in zip(x, z)]; sz = max(max(x) - min(x), max(z) - min(z)); cx, cz_ = sum(x) / len(x), sum(z) / len(z); d = math.hypot(cx, cz_); R_ = rr(math.atan2(cz_, cx))
        if d - sz * .75 > R_ + .5: return put(P, c, m)
        if sz > .22 and dep < 13:
            if len(P) != 4: C = tuple(sum(p[i] for p in P) / len(P) for i in range(3)); [cut([P[i], P[(i + 1) % len(P)], C], [c[0]] * 3, m, dep + 3) if len(P) == 3 else cut([P[i], P[(i + 1) % len(P)], C, C], [c[0]] * 4, m, dep + 1) for i in range(len(P))] if dep < 3 else (d > R_ and put(P, c, m)); return
            M = [tuple((P[i][k] + P[(i + 1) % 4][k]) / 2 for k in range(3)) for i in range(4)]
            if max(math.dist(P[0], P[1]), math.dist(P[2], P[3])) > max(math.dist(P[1], P[2]), math.dist(P[3], P[0])): cut([P[0], M[0], M[2], P[3]], c, m, dep + 1); cut([M[0], P[1], P[2], M[2]], c, m, dep + 1)
            else: cut([P[0], P[1], M[1], M[3]], c, m, dep + 1); cut([M[3], M[1], P[2], P[3]], c, m, dep + 1)
            return
        if d > R_:                                                          # its corners are drawn out to the torn line: no steps
            Q = []
            for p in P: e = math.hypot(p[0], p[2] - cz); k = rr(math.atan2(p[2] - cz, p[0])) / max(e, .01); Q.append((p[0] * k, p[1], cz + (p[2] - cz) * k) if abs(e - k * e) < .24 else p)
            put(Q, c, m)
    for f, m in zip(g.f, g.m): cut([g.v[i] for i in f], [g.c[i] for i in f], m)
    g.v, g.f, g.m, g.c = V, F, MT, CL; n = 72; r = random.Random(3); br = [(.62, .34, .28), (.70, .42, .32), (.54, .30, .28), (.80, .74, .70)]; at = lambda a, k, d: ((rr(a) + k) * math.cos(a), y + d, cz + (rr(a) + k) * math.sin(a))
    for i in range(n):                                                       # the torn edge: broken bricks as thick as the wall
        a, b = TAU * i / n, TAU * (i + 1) / n; c = br[r.randrange(4)]; k0, k1 = -r.uniform(.02, .30), r.uniform(.10, .42); g.poly([at(a, k0, .03), at(b, k0, .03), at(b, k1, .03), at(a, k1, .03)], c); g.poly([at(a, k0, .03), at(b, k0, .03), at(b, k0, -.42), at(a, k0, -.42)], tuple(v * .72 for v in c)); g.poly([at(a, k0, .03), at(a, k1, .03), at(a, k1, -.4), at(a, k0, -.4)], tuple(v * .6 for v in c)); g.poly([at(b, k0, .03), at(b, k1, .03), at(b, k1, -.4), at(b, k0, -.4)], tuple(v * .6 for v in c))
