"""One punch, full power: hit -> road splits -> pressure wave -> the houses behind burst and fly. 60 real drawings a second.
usage: python3 blast.py <chars.blend> <outdir> <width> [all | k/n | a,b,c]"""
import sys, os, json, math, random, time
CH, OD, W_ = sys.argv[1:4]
WHICH = sys.argv[4] if len(sys.argv) > 4 else "all"
sys.argv = ["still1.py", CH, os.path.join(OD, "x"), W_]
from still1 import *
import still1 as S
import numpy as np
S.FOLD_LIFT = .012
os.makedirs(OD, exist_ok=True)
up = Vector((0, 0, 1)); TI = 1.2; C0 = Vector((-.45, 0, 0)); VS = 15.0
rr = random.Random(3); rg = np.random.default_rng(4)
ease = lambda x: (lambda u: u * u * (3 - 2 * u))(max(0, min(1, x)))
lerp = lambda a, b, u: a + (b - a) * u
# frame -> (shot, time after the hit)
FPS = 60
FR = [("run", i / FPS - TI) for i in range(72)] + [("hit", i / FPS) for i in range(44)] + [("blast", .10 + i / FPS) for i in range(120)] + \
     [("champ", 1.7 + i / FPS) for i in range(52)] + [("end", 2.6 + i / FPS) for i in range(69)]
F0 = 3.75                                                 # the fight starts here; its own clock u = tau - F0
HITS = [(1.22, .045, .75), (1.50, .045, .75), (1.78, .06, .6), (2.32, .05, .6), (2.50, .045, .8), (2.66, .045, .8), (2.82, .08, 1.0), (3.92, .13, 1.6)]   # pose time, how long the blow "sticks", power


def warp(u):
    """screen clock -> pose clock: the bodies almost freeze for a moment on every hit"""
    v = u
    for h, st_, _ in HITS:
        off = sum(q[1] * .92 for q in HITS if q[0] < h); v -= .92 * max(0, min(st_, u - h - off))
    return v


for a_ in range(400):                                     # shots are cut on the pose clock
    v_ = warp(a_ / FPS)
    if v_ > 5.55:
        break
    FR.append(("f1" if v_ < 2.06 else "f2" if v_ < 3.12 else "f3" if v_ < 3.76 else "f4", F0 + a_ / FPS))


# opening of the episode: extra drawings, 15 a second, numbers from 1000
OPN = (("o_hero", 31, 1.62, 1.10), ("o_big", 34, 3.05, .60), ("o_two", 24, 3.30, .40), ("o_face", 32, 1.70, .75), ("o_days", 21, -1.2, 0))
OI = {}; FR_N = len(FR); FR += [FR[-1]] * (1000 - len(FR))
for q_, (nm_, ct_, a_, ln_) in enumerate(OPN):
    for i_ in range(ct_):
        OI[len(FR)] = (nm_, i_, ct_); FR.append((nm_, a_ + ln_ * i_ / (ct_ - 1)))
CUR = [0]


def key(t, ks):
    if t <= ks[0][0]:
        return ks[0][1]
    for (a, va), (b, vb) in zip(ks, ks[1:]):
        if t <= b:
            u = ease((t - a) / (b - a))
            return tuple(lerp(p, q, u) for p, q in zip(va, vb)) if isinstance(va, tuple) else lerp(va, vb, u)
    return ks[-1][1]


def slide(tau):
    return .42 * (1 - math.exp(-max(0, tau) * 4.2))


def press(tau):
    return ease((tau - 2.95) / .55)


def contact(tau):
    j = .012 * math.sin(tau * 75) * math.exp(-max(0, tau) * 3) + .004 * math.sin(tau * 41) * (tau < 2.9) if tau > 0 else 0
    return HIT + Vector((-slide(tau) + j + .06 * press(tau), 0, -.07 * key(tau, [(0, 0.), (.16, 1.), (1.4, .9), (2.4, .35), (2.9, .3)]) - .30 * press(tau)))


def wind(tau):
    """pressure on people and cloth"""
    return 0 if tau <= 0 else (1 - math.exp(-tau * 14)) * (.28 + .9 * math.exp(-tau * 1.1))


# ------------------------------------------------------------ one mesh for the whole town, moved piece by piece
class Pieces:
    def __init__(s):
        s.v, s.f, s.m, s.sm, s.ch, s.oid, s.mats = [], [], [], [], [], [], []
        s.n = 0; s.c, s.kind, s.house, s.ident = [], [], [], []

    def chunk(s, c, kind, house=0.0):
        s.c.append(tuple(c)); s.kind.append(kind); s.house.append(house); return len(s.c) - 1

    def add(s, vs, fs, mat, ch, smooth=False, same=None):
        b = s.n
        if mat not in s.mats:
            s.mats.append(mat)
        mi = s.mats.index(mat)
        s.v.extend(vs); s.n += len(vs); s.ch.extend([ch] * len(vs)); s.oid.extend([rr.random() if same is None else same] * len(vs))
        s.f.extend([tuple(b + i for i in q) for q in fs]); s.m.extend([mi] * len(fs)); s.sm.extend([smooth] * len(fs))

    def take(s, o, ch, same=None):
        dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); me = e.to_mesh(); mw = o.matrix_world
        s.add([tuple(mw @ v.co) for v in me.vertices], [tuple(p.vertices) for p in me.polygons], o.data.materials[0], ch,
              len(me.polygons) > 0 and me.polygons[0].use_smooth, same)
        e.to_mesh_clear()

    def build(s):
        me = bpy.data.meshes.new("town"); me.from_pydata(s.v, [], s.f)
        for m in s.mats:
            me.materials.append(m)
        me.polygons.foreach_set("material_index", s.m); me.polygons.foreach_set("use_smooth", s.sm)
        s.at = me.attributes.new("oid", "FLOAT", "POINT")
        s.o = bpy.data.objects.new("town", me); COL.objects.link(s.o); s.me = me
        s.v = np.array(s.v, np.float32); s.ch = np.array(s.ch); s.oid = np.array(s.oid, np.float32); s.c = np.array(s.c, np.float32)
        s.house = np.array(s.house, np.float32); K_ = np.array(s.kind); n = len(s.c)
        d = s.c - np.array([C0.x, C0.y, -2.2]); dist = np.hypot(s.c[:, 0] - C0.x, s.c[:, 1]); r3 = np.linalg.norm(d, axis=1)
        s.fly = np.isin(K_, ["wall", "prop", "shard"]); s.slab = K_ == "slab"; s.plate = K_ == "plate"; s.shard = K_ == "shard"
        s.ta = dist / VS + rg.uniform(0, .10, n) + np.maximum(0, s.c[:, 2]) * .012
        s.inner = np.array([k == "wall" and y > 9.6 for k, y in zip(s.kind, s.c[:, 1])]); s.ta[s.inner] += .10
        V = 15 * np.exp(-np.maximum(0, dist - 8.7) / 9) * rg.uniform(.45, 1.35, n)
        V[s.shard] *= 1.35
        V *= 1.35
        s.V = d / r3[:, None] * V[:, None]; s.V[:, 2] = np.abs(s.V[:, 2]) * .9 + rg.uniform(.5, 4.5, n) * np.clip(V / 9, 0, 1)
        s.V[:, 0] += rg.normal(0, 1.2, n) * np.clip(V / 9, .1, 1)
        keep = (s.fly & (dist > 27)) | (s.fly & ~s.shard & (s.c[:, 2] < 1.5) & (K_ == "wall") & (rg.random(n) < .55))
        s.ta[keep] = 1e9
        g = 9.8; vz = s.V[:, 2]; s.g = g
        s.uL = (vz + np.sqrt(vz ** 2 + 2 * g * np.maximum(.01, s.c[:, 2] - .22))) / g
        ax = rg.normal(size=(n, 3)); s.ax = ax / np.linalg.norm(ax, axis=1)[:, None]
        s.w = rg.uniform(-1, 1, n) * np.where(s.shard, 14, 4.2) * np.clip(V / 8, .25, 1)
        s.tilt = rg.uniform(-.28, .28, n) * np.exp(-np.maximum(0, dist - 2) / 6); s.lift = rg.uniform(.04, .24, n) * np.exp(-np.maximum(0, dist - 1.5) / 5)
        s.newid = rg.random(n).astype(np.float32); s.uid = rg.random(len(s.v)) * 0; s.n = n
        s.shiver = rg.uniform(0, 6.28, n)

    def move(s, tau):
        u = np.clip(tau - s.ta, 0, None); on = u > 0
        p = np.zeros((s.n, 3), np.float32); ang = np.zeros(s.n)
        uf = np.minimum(u, s.uL); k = (1 - np.exp(-.9 * uf)) / .9; f = s.fly
        p[f, 0] = (s.V[:, 0] * k)[f]; p[f, 1] = (s.V[:, 1] * k)[f]; p[f, 2] = (s.V[:, 2] * uf - .5 * s.g * uf ** 2)[f]
        ang[f] = (s.w * uf)[f]
        ax = s.ax.copy()
        q = s.slab | s.plate
        hop = np.maximum(0, (2.6 * u - 6.5 * u ** 2)) * np.exp(-np.hypot(s.c[:, 0], s.c[:, 1]) / 6) * (1 + s.w * .2)
        st = 1 - np.exp(-u * 11)
        p[q, 2] = (hop + s.lift * st)[q]; ang[q] = (s.tilt * st + hop * s.w * .16)[q]; ax[q, 2] = 0
        ax[q] /= np.linalg.norm(ax[q], axis=1)[:, None] + 1e-6
        # walls tremble just before the wave takes them
        pre = f & ~on & (tau > 0) & (s.ta < 50) & (s.ta - tau < .22)
        p[pre, 0] += (.02 * np.sin(tau * 90 + s.shiver))[pre]
        c, a = s.c[s.ch], ang[s.ch][:, None]; r = s.v - c; x = ax[s.ch].astype(np.float32); ca, sa = np.cos(a), np.sin(a)
        r = r * ca + np.cross(x, r) * sa + x * (x * r).sum(1)[:, None] * (1 - ca)
        sc_ = np.ones(s.n); sc_[s.shard] = on[s.shard] * (u[s.shard] < s.uL[s.shard]); sc_[s.plate & ~on] = 0
        co = c + r * sc_[s.ch][:, None] + p[s.ch]
        s.me.vertices.foreach_set("co", co.astype(np.float32).ravel())
        ids = np.where(on[s.ch], s.oid + s.newid[s.ch], s.oid)
        s.at.data.foreach_set("value", ids.astype(np.float32)); s.me.update()


T = Pieces()
BX = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]


def house(x0, w, h, y, objs, wallm, dark, floorm):
    hid = rr.random(); cx = x0 + w / 2
    nx, nz = max(3, round(w / 1.25)), round(h / 1.2)
    G_ = [[(x0 + w * i / nx + (rr.uniform(-.26, .26) if 0 < i < nx else 0), h * j / nz + (rr.uniform(-.24, .24) if 0 < j < nz else 0)) for i in range(nx + 1)] for j in range(nz + 1)]
    fr = []
    for j in range(nz):
        for i in range(nx):
            q = [G_[j][i], G_[j][i + 1], G_[j + 1][i + 1], G_[j + 1][i]]; m = [sum(p[k] for p in q) / 4 for k in (0, 1)]
            ch = T.chunk((m[0], y + .25, m[1]), "wall"); fr.append((m[0], m[1], ch))
            T.add([(p[0], y, p[1]) for p in q] + [(p[0], y + .5, p[1]) for p in q],
                  [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], wallm, ch, same=hid)

    def bx(c, s_, mat, same):
        ch = T.chunk(c, "wall")
        T.add([(c[0] + a * s_[0] / 2, c[1] + b * s_[1] / 2, c[2] + k * s_[2] / 2) for a in (-1, 1) for b in (-1, 1) for k in (-1, 1)], BX, mat, ch, same=same)
    for sx in (x0 + .12, x0 + w - .12):
        for j in range(nz):
            for i in range(3):
                bx((sx, y + 1.25 + i * 1.5, h * (j + .5) / nz), (.22, 1.5, h / nz), wallm, hid + .1)
    for j in range(0, nz, 2):
        for i in range(3):
            bx((x0 + w * (i + .5) / 3, y + 5.1, h * (j + 1) / nz), (w / 3, .2, 2 * h / nz), dark, hid + .2)
    z = 3.9
    while z < h + 2:
        for i in range(3):
            bx((x0 + w * (i + .5) / 3, y + 2.8, min(z, h - .12)), (w / 3 - .02, 4.4, .2), floorm, hid + .3 + z * .01)
        z += 2.55
    near = lambda p: min(fr, key=lambda q: (q[0] - p.x) ** 2 + (q[1] - p.z) ** 2)[2]
    sign = None; bpy.context.view_layer.update()
    for o in objs:
        n = o.name.split(".")[0]
        if n == "wall":
            continue
        bb = [o.matrix_world @ Vector(b) for b in o.bound_box]; c = sum(bb, Vector()) / 8
        if n in ("sign", "ltr"):
            if sign is None:
                sign = T.chunk(c, "prop")
            T.take(o, sign)
        elif n in ("awn", "pot", "leaf", "ac", "fan", "knob"):
            T.take(o, T.chunk(c, "prop"))
        elif n in ("cornice", "cornice2", "plinth", "pipe", "shopf", "shopg"):   # long trims break up with the wall
            T.take(o, T.chunk(c, "prop"))
        else:
            T.take(o, near(c), hid + .5 if n == "glint" else (hid + .5 if n == "shopg" else None))
    for _ in range(26):                                                  # glass and brick splinters
        c = Vector((rr.uniform(x0, x0 + w), y + .1, rr.uniform(.8, h - .5))); a = rr.uniform(.05, .17)
        T.add([tuple(c + Vector((rr.uniform(-a, a), rr.uniform(-a, a), rr.uniform(-a, a)))) for _ in range(4)], [(0, 1, 2), (0, 2, 3), (0, 3, 1), (1, 3, 2)],
              rr.choice([M("#cfeaf0"), wallm, M("#a8d4de")]), T.chunk(c, "shard"))


def town():
    before = set(bpy.data.objects); fac = S.facade; HS = []

    def tracked(x0, w, h, y, wall, trim, awn, seed):
        b = set(bpy.data.objects); fac(x0, w, h, y, wall, trim, awn, seed)
        HS.append((x0, w, h, y, [o for o in bpy.data.objects if o not in b], M(wall, blotch=0.55, bscale=0.55, rough_edge=0.1)))
    S.facade = tracked
    street()
    dark, fl = M("#4a3a5c"), M("#a88a78", blotch=.4)
    for x0, w, h, y, objs, wm in HS:
        house(x0, w, h, y, objs, wm, dark, fl)
    hs = {o for q in HS for o in q[4]}
    bpy.context.view_layer.update()
    lamps = {}
    for o in [o for o in bpy.data.objects if o not in before and o not in hs]:
        n = o.name.split(".")[0]
        if n in ("road", "cable") or n.startswith("sky"):
            if n == "cable" or n.startswith("cable"):
                o.name = "wire"
            continue
        c = sum((o.matrix_world @ Vector(b) for b in o.bound_box), Vector()) / 8
        if n == "slab":
            T.take(o, T.chunk(c, "slab"))
        elif n in ("lamp", "lampb", "lampa", "lamph", "hyd", "hydt", "hyda", "trunk", "tree"):
            k = (n[:3], round(c.x)); 
            if k not in lamps:
                lamps[k] = T.chunk((c.x, 4.9, 2.4 if n[:3] in ("lam", "tru", "tre") else .5), "prop")
            T.take(o, lamps[k])
        else:
            T.take(o, T.chunk((0, 0, 0), "still"))
        hs.add(o)
    for o in hs:
        bpy.data.objects.remove(o, do_unlink=True)
    # road plates that the wave throws up
    a = M("#8d8698", shade="#453a66", blotch=.5, bscale=3, mix2="#a8a0ac"); nx, ny = 24, 9
    P_ = [[(-13 + 25 * i / nx + rr.uniform(-.38, .38), -5 + 9.3 * j / ny + rr.uniform(-.36, .36)) for i in range(nx + 1)] for j in range(ny + 1)]
    for j in range(ny):
        for i in range(nx):
            q = [P_[j][i], P_[j][i + 1], P_[j + 1][i + 1], P_[j + 1][i]]; m = [sum(p[k] for p in q) / 4 for k in (0, 1)]
            r = math.hypot(m[0] - C0.x, m[1])
            if r < 1.7 or rr.random() < .25 + r * .035 or (m[1] < -1 and abs(m[0]) < 2.4):
                continue
            z = -.05; sh = .96
            T.add([(m[0] + (p[0] - m[0]) * sh, m[1] + (p[1] - m[1]) * sh, z) for p in q] + [(p[0], p[1], z - .24) for p in q],
                  [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], a, T.chunk((m[0], m[1], z), "plate"))
    # beyond the houses: ground and a pale far quarter
    mesh("back", [(-120, 4.6, -.03), (90, 4.6, -.03), (90, 130, -.03), (-120, 130, -.03)], [(0, 1, 2, 3)], M("#c9b39e", shade="#8a7096", blotch=.6, bscale=.3))
    for i in range(26):
        h = rr.uniform(7, 19); x = -62 + i * 4.8
        T.add([(x + a_ * 2.3, 34 + b * 3 + (i % 3) * 5, (k + 1) / 2 * h) for a_ in (-1, 1) for b in (-1, 1) for k in (-1, 1)], BX,
              M(rr.choice(["#d8a08a", "#c9a0a8", "#e0bc94", "#a8a0b8"])), T.chunk((0, 0, 0), "still"))
    T.build()


def long_cracks():
    vs, fs = [], []

    def crack(p, a, ln, w, dep=0):
        n = 9; pts = [p.copy()]; a0 = a
        for i in range(n):
            a = a0 + rr.uniform(-.5, .5); p = p + Vector((math.cos(a), math.sin(a), 0)) * ln / n; pts.append(p.copy())
            if dep < 2 and i in (2, 4, 6) and rr.random() < .7:
                crack(p.copy(), a0 + rr.choice((-1, 1)) * rr.uniform(.4, .9), ln * .38, w * .55, dep + 1)
        for i in range(n):
            t = (pts[i + 1] - pts[i]).normalized(); q = Vector((-t.y, t.x, 0)); w0, w1 = w * (1 - i / n), w * (1 - (i + 1) / n); b = len(vs)
            vs.extend([pts[i] + q * w0, pts[i] - q * w0, pts[i + 1] - q * w1, pts[i + 1] + q * w1]); fs.append((b, b + 1, b + 2, b + 3))
    for k in range(13):
        a = 2 * math.pi * k / 13 + rr.uniform(-.2, .2); crack(C0 + Vector((math.cos(a), math.sin(a), 0)) * .3, a, rr.uniform(7, 12), rr.uniform(.13, .22))
    for v in vs:
        v.z = .008
    vs = [v if v.y < 4.5 else Vector((v.x, 4.5, v.z)) for v in vs]
    mesh("cracks_far", vs, fs, K.flat("crack2", "#2a1d3e"), ink=False)


# ------------------------------------------------------------ people
def reset(rig):
    for pb in rig.pose.bones:
        pb.location = (0, 0, 0); pb.scale = (1, 1, 1)


SHOT = "run"; PV = int(os.environ.get("PV", 0))


def sit(rig):
    """ground contact counting the knee as well as the boots"""
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); lo = 9
    for o in rig.children:
        if o.type == "MESH" and any(q in o.name.lower() for q in ("boot", "pant")):
            e = o.evaluated_get(dg); me = e.to_mesh(); lo = min(lo, min((e.matrix_world @ v.co).z for v in me.vertices)); e.to_mesh_clear()
    rig.location.z -= lo


def champ_at(tau):
    t = tau + TI; reset(champ); champ.scale = (1.3,) * 3
    w = wind(tau); tr = (.014 * math.sin(tau * 75) * math.exp(-tau * 2.2) + .004 * math.sin(tau * 47)) if tau > 0 else 0
    bob = .5 + .5 * math.sin(t * 15) if t < .4 else 0
    P.place(champ, (key(t, [(0, 2.30), (.45, 2.55), (.8, 2.05), (TI - .03, .95), (TI + .12, 1.10), (9, 1.10)]) + tr - slide(tau) + .06 * press(tau), .02, 0), -90)
    d = P.base_pose(); P.fist(d, "L"); P.fist(d, "R")
    leg = lambda *v: key(t, list(zip((0, .45, .80, TI - .03, TI + .12, TI + .5), v)))
    d["upperleg01__L"] = leg((-30 - 6 * bob, 0, -10), (-20, 0, -10), (-74, 0, -8), (-62, 0, -10), (-70, 0, -10), (-64, 0, -10))
    d["lowerleg01__L"] = leg((36 + 12 * bob, 0, 0), (28, 0, 0), (76, 0, 0), (62, 0, 0), (76, 0, 0), (66, 0, 0))
    d["upperleg01__R"] = leg((14 - 6 * bob, 0, 12), (2, 0, 12), (22, 0, 12), (34, 0, 14), (28, 0, 14), (32, 0, 14))
    d["lowerleg01__R"] = leg((24 + 12 * bob, 0, 0), (48, 0, 0), (16, 0, 0), (22, 0, 0), (32, 0, 0), (25, 0, 0))
    pk = press(tau)
    d["foot__R"] = leg((-12, 0, 0), (-24, 0, 0), (-8, 0, 0), (-18, 0, 0), (-16, 0, 0), (-18, 0, 0))
    mixp = lambda n, v: d.__setitem__(n, tuple(lerp(p, q, pk) for p, q in zip(d[n], v)))
    mixp("upperleg01__L", (-84, 0, -14)); mixp("lowerleg01__L", (86, 0, 0)); mixp("upperleg01__R", (8, 0, 10)); mixp("lowerleg01__R", (92, 0, 0)); mixp("foot__R", (-40, 0, 0))
    tw = key(t, [(0, 0.), (.45, -15.), (.88, -16.), (TI - .02, 16.), (TI + .12, 11.), (TI + .4, 14.)])
    ln = key(t, [(0, 4.), (.45, -5.), (.85, 9.), (TI, 6.), (TI + .16, 2.), (TI + .5, 4.)]) - 2 * w + .8 * math.sin(t * 5) * (tau > .3) + 5 * pk
    d["spine05"] = (ln, 0, 0); d["spine03"] = (ln * .5, 0, tw); d["spine02"] = (2, 0, tw); d["spine01"] = (0, 0, tw * .7)
    hp = key(tau, [(0, 0.), (.10, .1), (.30, 1.2), (.6, 1.)]); nod = 1.2 * math.sin(tau * 31) * w
    d["neck01"] = (-6 - 5 * hp + nod, 0, -tw * 1.25); d["head"] = (-4 - 7 * hp + nod, 1.5 * w * math.sin(tau * 23), -tw)
    P.pose_rig(champ, d, {}); S.ground(champ) if pk <= 0 else sit(champ); bpy.context.view_layer.update()
    f, s = P.fwd(-90), P.side_r(-90); sR, sL = P.bone_w(champ, "upperarm01.R"), P.bone_w(champ, "upperarm01.L")
    guard = sR + f * .34 - up * (.06 + .05 * bob) - s * .05; cock = sR - f * .32 + up * .22 + s * .16; hit = HIT - f * .155
    if tau >= -.034:                                     # the palm is where the hero really holds it
        hw = P.bone_w(hero, "lowerarm02.L", True); hit = Vector((hw.x + .185, HIT.y, hw.z + .145))
    if t < .45:
        r_ = guard.lerp(cock, ease(t / .45))
    elif t < .97:
        r_ = cock - f * .05 * ease((t - .45) / .4)
    else:
        r_ = (cock - f * .05).lerp(hit, min(1, (t - .97) / .21) ** 1.8)
    if tau > 0:
        r_ = hit + Vector((0, .4 * tr, 0))
    lg = sL + f * .40 - up * .30 - s * .04; lh = sL - f * .16 - up * .56 - s * .14
    lw = sL - f * (.10 if PV else .02) - up * .60 - s * (.26 if PV else .32)              # after the hit the free arm is thrown out for balance
    l_ = lg.lerp(lh, ease((t - .85) / .3)).lerp(lw, ease((tau - .05) / .22) * (.55 + .45 * w)) + Vector((0, 0, .03 * math.sin(tau * 19) * w))
    l_ = l_.lerp(r_ + Vector((.17, -.05, .02)), pk)           # he grabs his own wrist and still cannot pull free
    pol = (sL + f * .1 - s * .5 - up * .8).lerp(sL - f * (.9 if PV else 1.3) - s * .35 - up * (1.5 if PV else 1.1), ease((t - .8) / .3))
    b = 1 - ease((t - .95) / .2)
    F.hand_ik(champ, {"R": (r_, sR + s * .4 - up * .7 - f * .9 * b + up * .9 * b * ease(t / .4)), "L": (l_, pol)})
    if tau >= -.034:                                     # the knuckles stay on the palm whatever the body does
        for _ in range(3):
            bpy.context.view_layer.update(); e = r_ - P.bone_w(champ, "lowerarm02.R", True)
            if e.length < .012:
                break
            champ.location.x += e.x * 1.02
    S.turn(champ, "clavicle.L", Matrix.Rotation(R(float(os.environ.get("CLX", 16)) * ease((t - .9) / .25)), 3, "X")); S.turn(champ, "clavicle.L", Matrix.Rotation(R(float(os.environ.get("CLY", 20)) * ease((t - .9) / .25)), 3, "Y"))
    S.turn(champ, "head", Matrix.Rotation(R(28 + 24 * ease(tau / .3) * (tau < 1.68 or SHOT == "blast") + 10 * ease((tau - 1.6) / .5) - 14 * pk), 3, "Z"))
    k = 1 - ease((tau - .08) / .14)
    for sg in (1, -1):
        cu = bpy.data.objects["ch_brow%d" % sg].data; n = len(cu.splines[0].points)
        if "b" not in cu:
            cu["b"] = [c for p in cu.splines[0].points for c in p.co[:3]]
        q = list(cu["b"])
        for i, p in enumerate(cu.splines[0].points):
            u = i / (n - 1); p.co = (q[3 * i], q[3 * i + 1] - .006 * k, q[3 * i + 2] + k * (-.024 * (1 - u) + .004 * u) + .003 * math.sin(tau * 40 + i) * w, 1)


def face_at(tau):
    t = tau + TI
    if any(abs(t - b) < .045 for b in (.30, 3.05, 4.62)):
        kw = dict(eyes="closed", brows="calm")
    elif t < .55:
        kw = dict(eyes="calm", brows="calm", smile=.3, look=(.35, 0))
    elif t < TI:
        kw = dict(eyes="open", brows="down", smile=0, look=(.3, 0))
    elif tau < .22:
        kw = dict(eyes="narrow", brows="down", mouth=.45)
    elif tau < 1.9:
        kw = dict(eyes="open", brows="down", smile=0, look=(.3, 0))
    elif tau < 2.95:
        kw = dict(eyes="calm", brows="calm", smile=0, look=(.35, -.1))
    else:
        kw = dict(eyes="calm", brows="down", smile=.9, look=(.4, .15))
    if kw != FACE.get("k"):
        FACE["k"] = kw; FACE["n"].image = bpy.data.images.load(H3.face_png(**kw), check_existing=True)


def hero_at(tau):
    """loose at first, drops into a stance, takes the whole blow with the body, slides, then answers"""
    t = tau + TI; reset(hero); w = wind(tau); face_at(tau); pr_ = press(tau)
    st = ease((t - .42) / .42)                                                   # into the stance
    sq = key(tau, [(-.02, 0.), (.07, 1.), (.22, .80), (.42, .95), (1.1, .70), (1.9, .30), (2.9, .22), (3.1, .55), (3.5, .30)])   # how deep he sinks
    rb = math.exp(-max(0, tau) * 4) * math.sin(max(0, tau) * 17) if tau > 0 else 0        # body rebound
    br = math.sin(t * 4.2); sh = math.sin(t * 5.2) * (1 - st)                       # breath, weight from foot to foot
    trm = .7 * math.sin(tau * 43) * w
    root = -.51 - slide(tau) + .13 * sq * (tau > 0) + .10 * st * (tau < 0) * math.sin(math.pi * ease((t - .5) / .6)) + .10 * pr_
    P.place(hero, (root, -.02 + .015 * sh, 0), 90 - 14 * st * (1 - ease(tau / .06)))
    d = P.base_pose(); P.open_hand(d, "L"); P.fist(d, "R", st) if st > .02 else None
    step = math.sin(math.pi * max(0, min(1, (tau - 1.25) / .35)))                   # re-plants the back foot under the pressure
    d["upperleg01__L"] = (-7 + 5 * sh - 20 * st - 26 * sq - 16 * pr_, 0, -6 - 3 * st); d["lowerleg01__L"] = (4 - 5 * sh + 20 * st + 34 * sq + 14 * pr_, 0, 0); d["foot__L"] = (3 - 6 * sq, 0, 0)
    d["upperleg01__R"] = (6 - 5 * sh + 13 * st + 5 * sq - 26 * step + 6 * pr_, 0, 7 + 4 * st); d["lowerleg01__R"] = (4 + 6 * sh + 16 * st + 14 * sq + 44 * step, 0, 0); d["foot__R"] = (-6 - 14 * st - 8 * sq, 0, 0)
    d["spine05"] = (2 * st + 7 * sq + 1.0 * br + trm + 5 * pr_, 1.5 * sh, 0)
    d["spine03"] = (1.2 * br - 13 * rb - 6 * math.exp(-max(0, tau) * 5) * (tau > 0) + 5 * sq * ease((tau - .15) / .3) + trm, 2 * sh, 8 * st - 20 * ease((t - .88) / .28) + 7 * rb)
    d["spine02"] = (0, 0, 5 * st - 11 * ease((t - .88) / .28)); d["spine01"] = (1.0 * br, 0, 3 * st - 6 * ease((t - .88) / .28))
    d["neck01"] = (4 - 14 * rb - 3 * sq + 3 * sh, 3 * sh, 0); d["head"] = (-8 * rb, 0, 0)
    cl = ease((tau - 2.78) / .14)                                                # fingers close over the fist
    for i in (2, 3, 4, 5):
        for q, v in ((1, 34), (2, 44), (3, 26)):
            n = "finger%d-%d__L" % (i, q); a, b_, c_ = d[n]; sp = 6 * math.exp(-max(0, tau) * 9) * (tau > 0); d[n] = (a + v * cl - sp, b_, c_)
    P.pose_rig(hero, d, {}); S.ground(hero)
    for sd in "LR":
        hero.pose.bones["upperarm01." + sd].scale = (1.22, 1, 1.22)
    bpy.context.view_layer.update()
    s, f = P.side_r(90), P.fwd(90); sL, sR = P.bone_w(hero, "upperarm01.L"), P.bone_w(hero, "upperarm01.R"); tg = {}
    # catching hand: hangs, drops back a little, then sweeps up from below into the line of the punch
    rest = P.bone_w(hero, "lowerarm02.L", True); k = ease((t - .80) / .32); a0 = ease((t - .52) / .26)
    low = sL + f * (.10 - .16 * a0) - up * (.47 - .05 * a0) - s * .10
    if a0 > 0:
        c = rest.lerp(low, a0).lerp(contact(tau) + Vector((-.035, 0, -.10)), k) + Vector((.05, -.13, -.03)) * math.sin(math.pi * k)
        tg["L"] = (c, sL - s * (.5 - .2 * k) - up * .7 - f * .1, a0)
    # free hand: guard by the hip, flung back by the blow, then a calm fist
    guard = sR + f * .24 - up * (.27 + .012 * br) - s * .02
    back = sR - f * (.36 + .05 * math.sin(tau * 13) * w) + s * .20 - up * (.10 + .05 * math.sin(tau * 9) * w); hold = sR - f * .13 + s * .12 - up * (.44 - .01 * br)
    q = guard.lerp(back, ease((tau + .02) / .10)).lerp(hold, ease((tau - .75) / .8))
    wv_ = sR + f * (.10 + .10 * math.sin(t * 5.2)) - up * .47 + s * .08
    tg["R"] = (wv_.lerp(q, st), sR - f * .7 + s * .35 - up * .3, 1)
    F.hand_ik(hero, tg)
    if k > .35:
        S.aim_hand(hero, "L", (-.16 - .25 * pr_, -.05, 1), (.6, .8, 0))
    z = 1 + .22 * ease((k - .3) / .5); hero.pose.bones["wrist.L"].scale = (z,) * 3
    S.turn(hero, "head", Matrix.Rotation(R(-50 + 14 * st * (tau < 0) + 7 * rb - 12 * ease((tau - 2.6) / .4)), 3, "Z"))
    S.turn(hero, "head", Matrix.Rotation(R(3.5 * sh + 8 * pr_ + 1.2 * br - 9 * rb), 3, "Y"))
    # keep the head level whatever the back does: only a small, chosen tilt is left
    z_ = (bpy.data.objects["kai_head"].matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized(); tl = R(2.5 * sh - 16 * rb + 5 * sq * (tau > 0) - 5 * pr_)
    S.turn(hero, "head", z_.rotation_difference(Vector((math.sin(tl), 0, math.cos(tl)))).to_matrix())
    ribbon(tau)


RIB = {}


def ribbon(tau):
    """two long tails of the headband: they hang, sway with every move and stream out in the wave"""
    bpy.context.view_layer.update()
    hd = bpy.data.objects["kai_head"]; m = hd.matrix_world; b0 = m @ Vector((0, .98, .36)); out = (m.to_3x3() @ Vector((0, 1, 0))).normalized()
    t = tau + TI; w = wind(tau) if tau > 0 else .10 + .10 * math.sin(t * 3) + .25 * ease((t - .8) / .3)
    vs, fs = [], []
    for g_, (ph, ln, sd) in enumerate(((0, .64, .035), (1.7, .52, -.035))):
        p = b0 + Vector((0, sd * .4, 0)); n = 14; b = len(vs)
        for i in range(n + 1):
            u = i / n; h = min(1, .15 + 1.5 * w)
            fl = math.sin(t * (9 + 13 * h) - u * 7 + ph) * u * (.10 + .55 * h); fy = math.cos(t * (7 + 10 * h) - u * 5 + ph) * u * (.15 + .3 * h)
            dr = (out * (.55 * (1 - u)) + Vector((-1.5 * h, 0, -.95 * (1 - .85 * h)))).normalized() + Vector((0, fy, fl)); dr.normalize()
            wd = up * .023 * (1 - .3 * u) if h > .3 else (up * .3 + Vector((.6, -.6, 0))).normalized() * .023 * (1 - .3 * u)
            if i == n:
                vs += [p + wd * .1, p - wd * .1]
            else:
                vs += [p + wd, p - wd]
            p = p + dr * ln / n
        fs += [(b + 2 * i, b + 2 * i + 1, b + 2 * i + 3, b + 2 * i + 2) for i in range(n)]
    if "o" not in RIB:
        o = mesh("ribbon", vs, fs, bpy.data.materials["he_band"]); o.pass_index = 5; RIB["o"] = o
        q = o.modifiers.new("t", "SOLIDIFY"); q.thickness = .010; q.offset = 0
        for p_ in o.data.polygons:
            p_.use_smooth = True
    RIB["o"].data.vertices.foreach_set("co", [c for v in vs for c in v]); RIB["o"].data.update()


# ------------------------------------------------------------ the fight
E_ = {"s": ease, "i": lambda x: max(0, min(1, x)) ** 2.4, "o": lambda x: 1 - (1 - max(0, min(1, x))) ** 2.6, "l": lambda x: max(0, min(1, x))}
GU, GL = ("o", .42, -.05, -.10), ("o", .52, -.10, -.02)      # guard: rear hand, lead hand; o = from own shoulder in arm lengths (forward, outward, up)
# time, way into the key, x, y, crouch, lean, twist, rear hand R, lead hand L
HK = [(0, "s", -.80, 0, .30, 4, 8, GU, GL), (.30, "s", -.82, 0, .25, 2, 8, GU, GL), (.47, "o", -.74, -.02, 1.15, 24, 12, GU, GL), (.60, "s", -.68, -.05, 1.05, 22, 6, GU, GL),
      (.80, "s", -.70, -.16, .35, -4, -8, GU, GL), (.93, "o", -.66, -.22, .40, -12, -12, GU, GL), (1.08, "s", -.48, -.10, .85, 14, -30, ("o", -.30, .30, -.45), GL),
      (1.22, "i", -.16, -.02, .55, 16, 30, ("t", "gut"), GL), (1.34, "s", -.14, -.02, .60, 14, 34, ("o", .1, .2, -.3), ("o", .05, .35, -.30)), (1.50, "i", -.04, -.02, .40, 12, -32, GU, ("t", "chest")),
      (1.64, "s", -.16, -.02, .45, 4, 0, GU, GL), (1.78, "s", -.22, -.02, .55, 2, 6, ("o", .55, -.25, .05), ("o", .62, .08, .16)), (2.05, "o", -.74, -.02, .80, 12, 8, GU, ("o", .60, .05, .08)),
      (2.18, "s", -.66, -.02, .60, 8, 10, GU, GL), (2.32, "i", -.36, -.06, .45, 6, -12, ("o", -.1, .3, -.4), ("o", .72, .05, .52)), (2.40, "s", -.26, -.06, .70, 12, -28, ("o", -.30, .30, -.40), ("o", .55, .10, .40)),
      (2.50, "i", -.04, -.02, .55, 14, 30, ("t", "ribs"), GL), (2.58, "s", -.02, -.02, .60, 12, 32, ("o", .1, .2, -.3), ("o", 0, .3, -.3)), (2.66, "i", .06, -.02, .50, 13, -30, GU, ("t", "gut")),
      (2.74, "s", .08, -.02, .75, 10, -32, ("o", -.15, .30, -.55), GL), (2.82, "i", .22, -.02, .02, -4, 34, ("t", "jaw"), GL), (3.1199, "o", .20, -.02, .30, 4, 20, ("o", .45, .1, .1), GL),
      (3.12, "l", -.30, 0, .55, 8, -10, GU, GL), (3.55, "s", -.36, 0, 1.10, 20, -44, ("o", -.62, .30, -.30), ("o", .72, 0, .05)), (3.76, "s", -.38, 0, 1.20, 22, -48, ("o", -.66, .30, -.28), ("o", .74, 0, .08)),
      (3.80, "s", -.36, 0, 1.15, 22, -48, ("o", -.66, .30, -.28), ("o", .74, 0, .08)), (3.92, "i", .52, 0, .75, 20, 40, ("t", "chest"), ("o", -.35, .30, -.35)), (4.10, "o", .74, 0, .85, 24, 46, ("o", .97, -.10, .02), ("o", -.45, .30, -.35)),
      (4.55, "s", .74, 0, .80, 22, 44, ("o", .95, -.10, .0), ("o", -.42, .30, -.38)), (5.10, "s", .70, 0, .18, 2, 6, ("o", .12, .16, -.84), ("o", .02, .18, -.86)), (9, "s", .70, 0, .18, 2, 6, ("o", .12, .16, -.84), ("o", .02, .18, -.86))]
CG, CJ = ("o", .45, .05, -.08), ("o", .40, .14, -.40)      # his near hand stays low: the face must be seen
CK = [(0, "s", .95, 0, .75, 6, 4, CG, ("o", .0, .55, -.2)), (.28, "s", .90, 0, .45, -4, 34, CG, ("o", -.30, .62, .10)), (.50, "i", .66, 0, .50, 10, -34, CG, ("w", -.62, -.10, 1.70)), (.62, "o", .62, 0, .55, 12, -46, CG, ("w", -.20, .55, 1.50)),
      (.78, "s", .66, 0, .45, -2, -34, ("o", -.40, .40, .18), CJ), (.93, "i", .44, 0, .55, 12, 34, ("w", -.86, .16, 1.55), CJ), (1.08, "s", .52, 0, .55, 12, 32, ("w", -.80, .20, 1.52), CJ),
      (1.22, "s", .74, 0, .50, 6, 18, ("o", .5, .3, -.1), CJ), (1.32, "o", .92, 0, .62, 34, 8, ("o", .45, .40, -.30), ("o", -.15, .50, -.45)), (1.50, "s", .96, 0, .55, 24, 4, ("o", .3, .4, -.4), ("o", -.20, .55, -.40)),
      (1.58, "o", 1.08, 0, .45, -10, -12, ("o", .1, .55, .0), ("o", .1, .60, -.1)), (1.68, "s", 1.02, 0, .45, -2, -36, ("o", -.40, .40, .20), CJ), (1.78, "i", .60, 0, .55, 14, 34, ("t", "block"), CJ), (2.05, "o", .56, 0, .60, 16, 40, ("o", .95, -.2, .0), CJ),
      (2.18, "s", .62, 0, .30, -8, -34, ("o", -.35, .35, .55), CJ), (2.32, "i", .58, 0, .60, 16, 24, ("t", "block"), CJ), (2.42, "s", .66, 0, .60, 14, 24, ("t", "block"), CJ), (2.50, "s", .76, 0, .55, 8, 10, ("o", .6, .3, .3), CJ),
      (2.58, "o", .84, 0, .60, 22, -14, ("o", .4, .45, -.1), ("o", -.10, .55, -.35)), (2.66, "s", .86, 0, .60, 20, -8, ("o", .4, .4, -.2), ("o", -.15, .55, -.40)), (2.75, "o", .94, 0, .70, 36, 4, ("o", .4, .35, -.4), ("o", -.25, .50, -.50)), (2.82, "s", .92, 0, .85, 34, 4, ("o", .4, .35, -.4), ("o", -.25, .55, -.40)),
      (2.94, "o", 1.10, 0, .25, -24, -16, ("o", .2, .75, .10), ("o", .1, .80, .15)), (3.12, "s", 1.35, 0, .45, -10, -8, ("o", .2, .6, -.2), ("o", .1, .7, -.1)), (3.55, "s", 1.50, 0, .40, -4, 0, ("o", .5, .1, -.1), ("o", .5, .1, -.1)),
      (3.92, "s", 1.32, 0, .50, 4, 0, ("o", .55, -.1, .05), ("o", .55, -.1, .05)), (9, "s", 1.32, 0, .5, 4, 0, ("o", .55, -.1, .05), ("o", .55, -.1, .05))]
TGT = {}
CRASH = Vector((9.6, 3.6, 0)); TF = .62                      # where he lands and how long he flies


def pick(K_, v):
    for a, b in zip(K_, K_[1:]):
        if v <= b[0]:
            u = E_[b[1]]((v - a[0]) / (b[0] - a[0])); return [lerp(p, q, u) for p, q in zip(a[2:7], b[2:7])], a, b, u
    b = K_[-1]; return list(b[2:7]), b, b, 1


def last_hit(u):
    """index, age on the screen clock of the latest blow"""
    r_ = (-1, 9)
    for i, (h, _, _) in enumerate(HITS):
        a = u - h - sum(q[1] * .92 for q in HITS if q[0] < h)
        if a >= -1e-6:
            r_ = (i, a)
    return r_


def body(rig, K_, v, tau, big):
    (x, y, c, ln, tw), a, b, u = pick(K_, v); reset(rig); d = P.base_pose(); P.fist(d, "L"); P.fist(d, "R"); br = math.sin(tau * 9)
    ste = abs(b[2] - a[2]) * math.sin(math.pi * u)            # feet lift a little when he travels
    A, Z = "RL" if big else "LR"; g1, g2 = (1, -1) if big else (-1, 1)      # he leads with the far leg, so the hero is never hidden by it
    d["upperleg01__" + A] = (-24 - (34 if big else 42) * c - 40 * ste, 0, g1 * (7 + 3 * big)); d["lowerleg01__" + A] = (28 + (50 if big else 56) * c + 46 * ste, 0, 0); d["foot__" + A] = (-4 - (16 if big else 12) * c, 0, 0)
    d["upperleg01__" + Z] = (20 - 8 * c - 14 * ste, 0, g2 * (8 + 4 * big)); d["lowerleg01__" + Z] = (24 + 38 * c + 40 * ste, 0, 0); d["foot__" + Z] = (-20 - 8 * c, 0, 0)
    d["spine05"] = (ln * .6 + br, 0, tw * .1); d["spine03"] = (ln * .4, 0, tw * .45); d["spine02"] = (0, 0, tw * .35); d["spine01"] = (0, 0, tw * .25)
    d["neck01"] = (-ln * .4, 0, -tw * .6); d["head"] = (-ln * .3, 0, -tw * .45)
    return x, y, d, a, b, u


def fight_at(tau):
    u = tau - F0; v = warp(u); hi, age = last_hit(u); shake = .010 * math.sin(tau * 190) * (age < .06)
    champ.scale = (1.3,) * 3
    X = {}
    for rig, K_, yaw, big in ((hero, HK, 90, 0), (champ, CK, -90, 1)):
        x, y, d, a, b, q = body(rig, K_, v, tau, big); P.place(rig, (x + shake * (1 if big else -.4), y + (.06 if big else -.10), 0), yaw - (0 if big else 60 * ease((v - 4.72) / .45))); P.pose_rig(rig, d, {}); S.ground(rig); X[rig] = (a, b, q)
    for sd in "LR":
        hero.pose.bones["upperarm01." + sd].scale = (1.22, 1, 1.22)
    hero.location.z += .52 * math.sin(math.pi * max(0, min(1, (v - 2.69) / .38)))      # the uppercut leaves the ground
    fly = v - 3.92
    if fly > 0:
        q = min(1, fly / TF); p0 = Vector((1.32, 0, champ.location.z)); champ.location = p0.lerp(Vector((CRASH.x, CRASH.y, .35)), q); champ.location.z += 1.5 * math.sin(math.pi * q) * (1 - .3 * q)
        an = 82 * ease(fly / .22) + 6 * ease((fly - TF) / .1)
        if fly > TF:                                           # lands on his back, bounces once, skids to a stop
            w_ = fly - TF; champ.location += Vector((1.0, .38, 0)) * (1 - math.exp(-w_ * 5)); champ.location.z = .16 + .45 * abs(math.sin(math.pi * min(1, w_ / .3))) * (w_ < .3)
        champ.rotation_euler = (Matrix.Rotation(R(an), 3, Vector((-.35, 1, 0)).normalized()) @ Matrix.Rotation(R(-20 * ease(fly / .3)), 3, "Z") @ champ.rotation_euler.to_matrix()).to_euler()
    bpy.context.view_layer.update()
    B = lambda rig, n: P.bone_w(rig, n)
    toC, toH = Vector((-1, 0, 0)), Vector((1, 0, 0))
    TGT.update(gut=(B(champ, "spine03") + B(champ, "spine05")) / 2 + toC * .31, ribs=B(champ, "spine03") + toC * .30 - Vector((0, .10, 0)), chest=B(champ, "spine02") + toC * .34 - up * .05, jaw=B(champ, "head") + toC * .24 + up * .04)
    for rig, yaw in ((hero, 90 - 60 * ease((v - 4.72) / .45)), (champ, -90)):
        a, b, q = X[rig]; f, s = P.fwd(yaw), P.side_r(yaw); tg = {}; m = rig.matrix_world.to_3x3().normalized()
        if rig is champ and fly > 0:
            f, s = m @ Vector((0, -1, 0)), m @ Vector((-1, 0, 0))
        U = m @ Vector((0, 0, 1))
        if rig is champ:
            bpy.context.view_layer.update()
            TGT["block"] = P.bone_w(hero, "lowerarm02.L", True) + toH * .16 + up * .03
        for sd, k, sg in (("R", 7, 1), ("L", 8, -1)):
            sh = P.bone_w(rig, "upperarm01." + sd); al = (P.bone_w(rig, "lowerarm01." + sd) - sh).length + (P.bone_w(rig, "lowerarm02." + sd, True) - P.bone_w(rig, "lowerarm01." + sd)).length
            W3 = lambda h: sh + (f * h[1] + s * sg * h[2] + U * h[3]) * al if h[0] == "o" else Vector(h[1:]) if h[0] == "w" else TGT[h[1]]
            p = W3(a[k]).lerp(W3(b[k]), q)
            if rig is champ and fly > 0:                      # thrown: arms trail after the body
                k_ = ease(fly / .12); z_ = sh + (f * .75 + s * sg * (.35 + .1 * math.sin(tau * 21 + sg)) + U * .25) * al; p = p.lerp(z_, k_)
            elif b[k][0] == "o" and a[k][0] != "o" or a[k][0] == "o" and b[k][0] == "o":
                p = p + up * .010 * math.sin(tau * 11 + sg)
            tg[sd] = (p, sh + s * sg * .55 - U * .75 - f * .15)
        F.hand_ik(rig, tg)
    if fly > 0:
        J_ = math.sin(tau * 17) * (fly < TF)
        for n, an in (("upperleg01.L", -38 + 10 * J_), ("upperleg01.R", -52 - 10 * J_)):
            pass
    lv = 1 if fly <= 0 else 0
    # both keep their eyes on each other, faces a little open to the camera
    zz = (bpy.data.objects["kai_head"].matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized(); rc = math.exp(-age * 14) * .16 if hi in (2, 3) else 0
    S.turn(hero, "head", Matrix.Rotation(R(-44 + 4 * (SHOT == "f3") - 34 * ease((v - 4.78) / .4)), 3, "Z")); zz = (bpy.data.objects["kai_head"].matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()
    S.turn(hero, "head", zz.rotation_difference(Vector((.10 - rc, 0, 1)).normalized()).to_matrix())
    if lv:
        S.turn(champ, "head", Matrix.Rotation(R(34), 3, "Z"))
        if hi == 6 and age < .5:                              # the jaw blow snaps his head round
            S.turn(champ, "head", Matrix.Rotation(R(46 * math.exp(-age * 5) * ease(age / .05)), 3, "Y"))
    kw = dict(eyes="narrow", brows="down", mouth=.35) if v < 3.12 and age < .16 or abs(v - .5) < .12 else dict(eyes="open", brows="down", smile=0, look=(.35, 0)) if v < 3.76 else \
        dict(eyes="open", brows="down", mouth=.6) if v < 4.5 else dict(eyes="calm", brows="calm", smile=.6 * (v > 4.9), look=(.35, 0))
    if kw != FACE.get("k"):
        FACE["k"] = kw; FACE["n"].image = bpy.data.images.load(H3.face_png(**kw), check_existing=True)
    hero.pose.bones["wrist.R"].scale = (1.15,) * 3
    ribbon(tau)


def hit_pos(i):
    return HP.get(i)


HP = {}


def learn_hits():
    """where in the world every blow lands (needed on frames after it)"""
    for i, (h, _, pw) in enumerate(HITS):
        u = h + sum(q[1] * .92 for q in HITS if q[0] < h); fight_at(F0 + u); bpy.context.view_layer.update()
        k_ = ["gut", "chest", "block", "block", "ribs", "gut", "jaw", "chest"][i]; rig, sd = [(hero, "R"), (hero, "L"), (champ, "R"), (champ, "R"), (hero, "R"), (hero, "L"), (hero, "R"), (hero, "R")][i]
        K_ = HK if rig is hero else CK; j = next(q for q, z in enumerate(K_) if z[0] == h)
        for _ in range(4):                                # step in or out until the arm really reaches (almost straight, never through him)
            w_ = P.bone_w(rig, "lowerarm02." + sd, True); sh = P.bone_w(rig, "upperarm01." + sd); el = P.bone_w(rig, "lowerarm01." + sd)
            al = ((el - sh).length + (w_ - el).length) * .95; g_ = TGT[k_]; lat = (g_ - sh); need = math.sqrt(max(.0025, al * al - lat.y ** 2 - lat.z ** 2)); dx = (abs(lat.x) - need) * (1 if rig is hero else -1)
            dx = max(-.3, min(.3, dx))
            if abs(dx) < .01:
                break
            for q in (j, j + 1):
                K_[q] = K_[q][:2] + (K_[q][2] + dx,) + K_[q][3:]
            fight_at(F0 + u); bpy.context.view_layer.update()
        w_ = P.bone_w(rig, "lowerarm02." + sd, True)
        HP[i] = w_ + Vector((.09 if rig is hero else -.12, 0, 0)); print("BLOW", i, k_, "miss by %.3f" % (w_ - TGT[k_]).length, tuple(round(c, 2) for c in HP[i]), flush=True)


def crowd_at(tau):
    """everyone moves all the time: cheering before, shielding when it hits, then swept off by the wave"""
    t = tau + TI; J = []
    for i, (rig, a, tw, hd_) in enumerate(CROWD):
        p0, e0, ph, sp = CR[i]; dv = p0 - C0; dist = Vector((dv.x, dv.y)).length; ta = dist / VS + .10
        u = max(0, tau - ta); k = ease((tau - .04 - .1 * sp) / .2); dr = Vector((dv.x, dv.y, 0)).normalized()
        d = P.base_pose(); b = math.sin(t * (5 + 2 * sp) + ph); c = math.sin(t * (3.1 + sp) + ph * 2)
        fl = min(1, u / .12)
        d["spine05"] = (4 * k * (1 - fl), 0, 0); d["spine03"] = (2.5 * b * (1 - k) + 14 * k * (1 - fl) - 26 * fl, 4 * c, tw + 5 * c)
        d["head"] = (4 * b * (1 - k) + 12 * k * (1 - fl) - 14 * fl, 3 * c, hd_ + 6 * c)
        bend = (.5 + .5 * b) * 9 * (1 - k) + 26 * k * (1 - fl)
        wv_ = 38 * fl * math.sin(u * 13 + ph); d["upperleg01__L"] = (-bend * .6 - 24 * fl + wv_, 0, -7); d["lowerleg01__L"] = (bend * 1.2 + 34 * fl, 0, 0)
        d["upperleg01__R"] = (-bend * .6 - 24 * fl - wv_, 0, 7); d["lowerleg01__R"] = (bend * 1.2 + 34 * fl, 0, 0)
        d["foot__L"] = d["foot__R"] = (-bend * .6, 0, 0)
        F.apply_pose(rig, d)
        V = (7.5 + 3 * sp) * math.exp(-max(0, dist - 5.5) / 14); vz = 3.4 + 2.2 * sp
        kx = (1 - math.exp(-1.1 * u)) / 1.1; z = p0.z - .06 * bend / 26 * (tau > 0) + vz * u - 4.2 * u * u
        rig.location = p0 + dr * (V * kx - .10 * k * (1 - fl)); rig.location.z = z
        q = Matrix.Rotation(R(min(250, 330 * u) * (.5 + .7 * sp)), 3, Vector((-dr.y, dr.x, 0))) if u > 0 else Matrix.Identity(3)
        rig.rotation_euler = (q @ e0.to_matrix()).to_euler()
        gone = tau > 0 and (z < -.4 or u > 1.5)
        for o in rig.children_recursive:
            o.hide_render = gone
        J.append((rig, a, u, k, ph, b, t, gone))
    bpy.context.view_layer.update()
    for rig, a, u, k, ph, b, t, gone in J:
        if gone:
            continue
        m = rig.matrix_world.to_3x3().normalized(); f, s, U = m @ Vector((0, -1, 0)), m @ Vector((-1, 0, 0)), m @ Vector((0, 0, 1))
        sL, sR, hd = P.bone_w(rig, "upperarm01.L"), P.bone_w(rig, "upperarm01.R"), P.bone_w(rig, "head", True)
        if u > 0:                                         # flailing
            cl = lambda S_, sg, q: S_ + s * sg * (.30 + .10 * math.sin(q)) + U * (.30 * math.cos(q)) + f * .30 * math.sin(q * 1.3)
            ik = {"L": (cl(sL, -1, t * 17 + ph), sL - s * .5 - U * .4), "R": (cl(sR, 1, t * 15 + ph * 2), sR + s * .5 - U * .4)}
        elif k > .02:                                     # arms up in front of the face
            ik = {"L": (sL + f * .30 + U * .16 + s * .06, sL - s * .5 - U * .6, k), "R": (sR + f * .27 + U * .24 - s * .06, sR + s * .5 - U * .6, k)}
        elif a in (1, 3):                                 # fist pumping
            ik = {"R": (sR + s * .10 + U * (.42 + .10 * b) + f * .10, sR + s * .8 + U * .1)}
        elif a == 2:                                      # clapping / hands near the chest
            g = .10 + .06 * b; ik = {"L": (sL + f * .30 - U * .12 + s * (.16 - g), sL - s * .7 - U * .5), "R": (sR + f * .30 - U * .12 - s * (.16 - g), sR + s * .7 - U * .5)}
        else:
            ik = {}
        F.hand_ik(rig, ik)
    bpy.context.view_layer.update()


# ------------------------------------------------------------ build
import hero3 as H3
FACE = {"n": next(n for n in bpy.data.materials["he_face"].node_tree.nodes if n.type == "TEX_IMAGE")}
S.pose_people()
town(); long_cracks(); damage(); light_cam()
sc.render.use_persistent_data = True; sc.eevee.taa_render_samples = 8
cam = sc.camera; fm = K.flat("foldink", "#1c1026")
CR = [(r_[0].location.copy(), r_[0].rotation_euler.copy(), rr.uniform(0, 6.28), rr.random()) for r_ in CROWD]
for o in bpy.data.objects:                                # smoothing only when rendering: posing stays fast
    for m in o.modifiers:
        if m.type == "SUBSURF":
            m.show_viewport = False
rocks = [o for o in bpy.data.objects if o.name.startswith("rock")]
dust = [o for o in bpy.data.objects if o.name.startswith("dust") and o.type == "MESH"]
near_c, far_c = bpy.data.objects["cracks"], bpy.data.objects["cracks_far"]
dg = bpy.context.evaluated_depsgraph_get()
for o in dust:
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me
base_d = dust[:]
tan = K.paint("dust_tan", "#f0d6b4", shade="#b590a4", at=.34, hi="#fff0d8", hi_at=.95)
ROLL = []                                                 # the rolling ring of dust and the clouds where houses stood
for i in range(34):
    a = 2 * math.pi * i / 34; o = bpy.data.objects.new("roll", rr.choice(base_d).data); COL.objects.link(o); o.pass_index = 2
    ROLL.append((o, a + rr.uniform(-.06, .06), rr.uniform(.8, 1.5), rr.uniform(-1, 1)))
BILL = []
for i in range(40):
    o = bpy.data.objects.new("bill", rr.choice(base_d).data.copy()); o.data.materials.clear(); o.data.materials.append(tan); COL.objects.link(o); o.pass_index = 0
    BILL.append((o, Vector((-17 + 30 * i / 40 + rr.uniform(-.5, .5), rr.uniform(8.2, 13), rr.uniform(-.2, .9))), rr.uniform(2.4, 4.6), rr.uniform(-1, 1)))
JET = []
for i in range(30):
    o = bpy.data.objects.new("jet", rr.choice(base_d).data); COL.objects.link(o); o.pass_index = 2
    JET.append((o, rr.uniform(.5, 1), rr.uniform(-.35, 1.7), abs(rr.gauss(0, .45)), rr.uniform(.45, 1.15), rr.uniform(-1, 1), rr.uniform(0, .10)))
REST = {o.name: (o.location.copy(), o.rotation_euler.copy(), [rr.uniform(-1, 1) for _ in range(4)]) for o in rocks + dust}
STREAK = [(Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))), rr.uniform(0, 5), rr.uniform(.8, 2.8), rr.uniform(.012, .035))
          for a, e in ((rr.uniform(0, 6.28), abs(rr.gauss(0, .38))) for _ in range(170))]
# cloth in the wind
FLAP = []; tex = bpy.data.textures.new("flap", "CLOUDS"); tex.noise_scale = .16; emp = bpy.data.objects.new("flap", None); COL.objects.link(emp)
for rig in (champ, hero):
    for o in CL(rig):
        n = o.name.lower(); amt = .030 if any(q in n for q in ("tank", "polo", "shirt")) else .026 if "pant" in n else 0
        if amt:
            m = o.modifiers.new("flap", "DISPLACE"); m.texture = tex; m.texture_coords = "OBJECT"; m.texture_coords_object = emp; m.mid_level = .42
            FLAP.append((m, amt / o.matrix_world.to_scale().x))
prj = lambda p: (lambda q: [q.x, 1 - q.y, q.z])(wv(sc, cam, p))


PF = [(o, rr.uniform(0, 6.28), rr.uniform(.4, 1), rr.uniform(.5, 1.2), rr.uniform(-1, 1)) for o, *_ in JET]


def puffs(tau):
    """fight dust: small rings under quick feet, a burst behind the last punch, a big one where he lands"""
    u = tau - F0; ev = []
    for i, (h, _, pw) in enumerate(HITS):
        a = u - h - sum(q[1] * .92 for q in HITS if q[0] < h); p = HP[i].copy(); p.z = .05
        ev.append((a, p - Vector((.35, 0, 0)), .16 + .22 * (pw > 1.2), .9 + 1.4 * (pw > 1.2), 9))
    a = u - (3.92 + TF) - sum(q[1] * .92 for q in HITS); ev.append((a, CRASH, 1.15, 3.6, 30))
    ev = [e for e in ev if 0 < e[0] < 1.6]; e = ev[-1] if ev else None
    for i, (o, an, v_, s_, q) in enumerate(PF):
        o.hide_render = e is None or i >= e[4]
        if o.hide_render:
            continue
        a, p, sz, sp, _ = e; g_ = 1 - math.exp(-a * 5); big = sz > 1; k = s_ * sz * (.3 + g_) * max(0, 1 - max(0, a - (.7 if big else .15)) / (1.6 if big else .45))
        o.location = p + Vector((math.cos(an) * v_ * sp * g_, math.sin(an) * v_ * sp * g_ * .8, (.05 + (1.0 * v_ if big else .15) * g_))); o.scale = (k,) * 3; o.rotation_euler = (0, 0, q * 3 + q * a)
        o.hide_render = k < .05 or prj(o.location)[2] < 1.4


def debris(tau):
    on = tau >= -1e-6; tp = max(0, tau)
    for o, sp, r0 in ((near_c, 14, .35), (far_c, 7, .06)):
        o.hide_render = not on; q = r0 + (1 - r0) * (1 - math.exp(-tp * sp)); o.scale = (q, q, 1); o.location = C0 * (1 - q)
    g = 1 - math.exp(-tp * 14); st = .75 * (1 - math.exp(-tp * 7)) + .30 * min(tp, 3.7)
    hs = [(prj(p), r_) for p, r_ in ((HIT, .10), (P.bone_w(champ, "head", True), .11), (P.bone_w(hero, "head", True), .10))]
    for o in rocks:
        p, e, rv = REST[o.name]; o.hide_render = not on
        if p.z <= .3:
            o.location = p + up * (-.16 * (1 - g)); o.rotation_euler = (e[0], e[1] * g, e[2])
            o.hide_render |= -1.75 < p.x - C0.x < -.45 and p.y < .45; continue      # his path back stays clear
        u = st / .85; z = p.z * u * (1 + .55 * (1 - u)) - (max(0, u - 1) ** 2) * 2.5
        o.location = (C0.x + (p.x - C0.x) * u, C0.y + (p.y - C0.y) * u, max(.05, z)); o.rotation_euler = tuple(e[i] + rv[i] * 6 * min(st, 1.5) for i in range(3))
        c = prj(o.location)
        if c[2] < 1.2 or any(c[2] < h[2] + .6 and math.hypot(c[0] - h[0], (c[1] - h[1]) * .5625) < r_ for h, r_ in hs):
            o.hide_render = True
    for o in dust:
        p, e, rv = REST[o.name]; u = 1 - math.exp(-tp * 6); o.hide_render = not on or u < .05
        k = (.35 + .75 * u) * (1 + .1 * rv[0]) * max(.0, 1 - .45 * max(0, tp - .4)); o.hide_render |= k < .08; o.scale = (k,) * 3
        o.location = C0 + (p - C0) * (.35 + .72 * u + .9 * tp); o.location.z = p.z + .12 * tp; o.rotation_euler.z = rv[1] * tau
    r = 1.6 + VS * .62 * (1 - math.exp(-tp * 1.35))
    for o, a, s_, q in ROLL:
        o.location = (C0.x + math.cos(a) * r * 1.15, math.sin(a) * r, .1); k = s_ * (.4 + 1.9 * (1 - math.exp(-tp * 2.2))) * max(0, 1 - max(0, tp - 1.5) / 1.6)
        o.scale = (k, k, k * 1.15); o.rotation_euler = (0, 0, a + q * tp * 1.5); c = prj(o.location)
        o.hide_render = tau < .06 or k < .1 or o.location.y < .6 or c[2] < 2
    for o, v, y, z, s_, q, dl in JET:
        u = max(0, tau - .03 - dl); g_ = 1 - math.exp(-u * 5.5); k = s_ * (.25 + 1.25 * g_) * max(0, 1 - max(0, u - .35) / .75)
        o.location = (-1.0 - slide(tau) - 5.2 * v * g_, y * (.35 + 1.5 * g_), .10 + z * (.3 + 1.6 * g_)); o.scale = (k * 1.35, k, k); o.rotation_euler = (0, q * u * 2, q * 3)
        c = prj(o.location); o.hide_render = tau < 0 or u <= 0 or k < .22 or c[2] < 3.0 or SHOT != "hit" and SHOT != "blast"
    if tau >= F0:
        puffs(tau)
    for o, p, s_, q in BILL:
        ta = math.hypot(p.x - C0.x, p.y) / VS + .22; u = max(0, tp - ta); k = s_ * (1 - math.exp(-u * 1.5))
        o.location = p + Vector(((p.x - C0.x) * .05 * u, 1.6 * u, .35 * u)); o.scale = (k,) * 3; o.rotation_euler = (0, 0, q * 3 + q * .4 * u); o.hide_render = u <= .02 or tau < 0
    for o in bpy.data.objects:
        if o.name.startswith("wire"):
            o.hide_render = tau > .55
    T.move(tau if on else -1)
    w = wind(tau)
    for m, amt in FLAP:
        m.strength = amt * w; m.show_render = m.show_viewport = w > .02
    emp.location = (-tau * 2.6, 0, tau * .8)


def aim(pos, tg, roll, lens):
    pos, tg = Vector(pos), Vector(tg); cam.location = pos
    cam.rotation_euler = (tg - pos).to_track_quat("-Z", "Y").to_euler(); cam.rotation_euler.rotate_axis("Z", R(roll)); cam.data.lens = lens


def camera(shot, tau):
    if shot == "run":
        p = ease((tau + TI) / TI); aim(Vector((.60, -6.5, 1.35)).lerp(Vector((-.05, -5.0, 1.18)), p), Vector((.95, 0, 1.17)).lerp(Vector((.50, 0, 1.18)), p), -1 - p, 34.5)
    elif shot == "hit":
        aim((-.35 - .5 * slide(tau), -4.35 + .5 * tau, 1.10), (.22 - .8 * slide(tau), 0, 1.12), -4 - tau, 34.5)
    elif shot == "blast":
        u = ease((tau - .1) / 2.2); b = math.exp(-abs(tau - .62) * 6)
        aim((1.0 + .5 * u, -8.0 - 1.3 * u, 1.15 + .25 * u), (.2, 3, 3.3 + .4 * u), 2 - 3 * u + .8 * b, 25)
    elif shot == "champ":
        h = P.bone_w(champ, "head"); u = (tau - 1.7) / .87
        aim(h + Vector((-1.15 + .20 * u, -1.12 + .18 * u, -.12)), h + Vector((.03, 0, .12)), 6 - 3 * u, 38)
    elif shot[0] == "f":
        v = warp(tau - F0); hx = (P.bone_w(hero, "spine03").x + min(1.6, P.bone_w(champ, "spine03").x)) / 2
        if shot == "f1":
            u = v / 2.06; aim((-.55 + .5 * u + .5 * hx, -4.9 + .5 * u, .95), (.12 + .6 * hx, 0, 1.18), 2 - 4 * u, 32)
        elif shot == "f2":
            u = (v - 2.06) / 1.06; aim((1.25 - .5 * u, -4.35 - .1 * u, .62 + .1 * u), (.22 + .16 * u, 0, 1.36), -4 + 3 * u, 31)
        elif shot == "f3":
            u = ease((v - 3.12) / .64); aim((1.05 - .22 * u, -2.25 + .25 * u, 1.0 - .1 * u), (-.30, 0, 1.12 - .10 * u), 4 + 3 * u, 32)
        else:
            u = ease((v - 3.92) / .7); e = ease((v - 4.62) / .85); aim(Vector((-1.75, -3.55, .80)).lerp(Vector((-1.55, -3.15, .85)), u).lerp(Vector((-.62, -1.75, 1.18)), e), Vector((1.0, 0, 1.15)).lerp(Vector((3.2, 1.6, 1.35)), u).lerp(Vector((2.35, 1.5, 1.22)), e), -3 + 3 * u, 25)
    else:
        u = ease((tau - 2.6) / 1.8); aim((-.75 + .25 * u, -4.7 + .75 * u, .80 + .12 * u), (-.28, 0, 1.22 - .14 * u), 3 - 2 * u, 31)


hero_at(.01); champ_at(.01); camera("hit", 0); bpy.context.view_layer.update()
folds(champ, CL(champ), CH_FOLDS, fm); folds(hero, CL(hero), HE_FOLDS, fm)
N_ = list(range(FR_N))
def tuck(rig, words=("shirt", "tee", "top"), rim_=.035):
    """skin that lies under the shirt is not drawn at all, so it can never poke through"""
    from mathutils.bvhtree import BVHTree
    top = [o for o in rig.children if o.type == "MESH" and any(q in o.name.lower() for q in words)]
    body = max((o for o in rig.children if o.type == "MESH" and o not in top and ("." not in o.name or o.name in ("Human.001", "Human.002"))), key=lambda o: len(o.data.vertices))
    print("TUCK", [o.name for o in rig.children if o.type == "MESH"], body.name, [o.name for o in top], flush=True)
    if not top:
        return
    import bmesh
    sh = top[0]; bm = bmesh.new(); bm.from_mesh(sh.data); bv = BVHTree.FromBMesh(bm)
    rim = [sh.matrix_world @ v.co for v in bm.verts if v.is_boundary]; from mathutils.kdtree import KDTree
    kd = KDTree(len(rim)); [kd.insert(p, i) for i, p in enumerate(rim)]; kd.balance()
    vg = "under_" + words[0]; g = body.vertex_groups.new(name=vg); inv = sh.matrix_world.inverted(); ids = []
    for v in body.data.vertices:
        w = body.matrix_world @ v.co; h = bv.find_nearest(inv @ w, .05)
        if h[0] is not None and (not rim or kd.find(w)[2] > rim_):
            ids.append(v.index)
    g.add(ids, 1, "REPLACE"); m = body.modifiers.new(vg, "MASK"); m.vertex_group = vg; m.invert_vertex_group = True
    while body.modifiers[0] != m:
        body.modifiers.move(len(body.modifiers) - 1 if body.modifiers[-1] == m else list(body.modifiers).index(m), 0)
    print("HIDDEN", len(ids), len(body.data.vertices), len(rim), flush=True); bm.free()


def pose_all(tau):
    if tau >= F0:
        fight_at(tau)
    else:
        hero_at(tau); champ_at(tau)


EYE = {}


def eyes(d=None):
    """slide the pupils over the eyeballs; no direction puts them back"""
    for sg in (1, -1):
        w, i = bpy.data.objects["ch_eye_w%d" % sg], bpy.data.objects["ch_eye_i%d" % sg]; EYE.setdefault(sg, i.matrix_local.copy()); i.matrix_local = EYE[sg]
        if d is not None:
            bpy.context.view_layer.update(); c = w.matrix_world.translation; p = i.matrix_world.translation; l = (p - c).length; q = (p - c).normalized().lerp(d.normalized(), .30).normalized(); m = i.matrix_world.copy(); m.translation = c + q * l; i.matrix_world = m


def proud(x, yaw, i, look, tilt):
    """the champion stands like a monument: chest out, arms heavy, fists closed"""
    b = math.sin(i / 15 * 2.6); reset(champ); champ.scale = (1.3,) * 3; P.place(champ, (x, .02, 0), yaw); d = P.base_pose(); P.fist(d, "L"); P.fist(d, "R")
    d["upperleg01__L"], d["lowerleg01__L"], d["foot__L"] = (-9, 0, -13), (8, 0, 0), (0, 0, 0); d["upperleg01__R"], d["lowerleg01__R"], d["foot__R"] = (5, 0, 13), (7, 0, 0), (-9, 0, 0)
    d["spine05"] = (-3, 0, 0); d["spine03"] = (-5 - 1.6 * b, 0, 4); d["spine02"] = (-2, 0, 3); d["spine01"] = (-1.2 * b, 0, 0); d["neck01"] = (6, 0, 0); d["head"] = (tilt + .8 * b, 0, 0); P.pose_rig(champ, d, {}); S.ground(champ); bpy.context.view_layer.update()
    f, s_ = P.fwd(yaw), P.side_r(yaw); tg = {}
    for sd, sg in (("R", 1), ("L", -1)):
        sh = P.bone_w(champ, "upperarm01." + sd); tg[sd] = (sh + s_ * sg * (.21 + .012 * b) - up * (.63 - .012 * b) + f * .12, sh + s_ * sg * .9 - up * .35 - f * .7)
    F.hand_ik(champ, tg); S.turn(champ, "head", Matrix.Rotation(R(look), 3, "Z"))
    bpy.context.view_layer.update(); eyes(f * .8 - up * .55 + s_ * .1)
    for sg in (1, -1):                                       # calm heavy brows
        cu = bpy.data.objects["ch_brow%d" % sg].data; n = len(cu.splines[0].points)
        if "b" not in cu:
            cu["b"] = [c for q in cu.splines[0].points for c in q.co[:3]]
        q = list(cu["b"])
        for k, p in enumerate(cu.splines[0].points):
            u = k / (n - 1); p.co = (q[3 * k], q[3 * k + 1] - .004, q[3 * k + 2] - .023 * (1 - u) + .004 * u, 1)


HN = {o.name for o in hero.children_recursive}


def cast_in(nm):
    for o in list(hero.children_recursive) + list(champ.children_recursive) + [q for r_ in CROWD for q in r_[0].children_recursive]:
        if nm == "o_days" or nm == "o_big" and o.name in HN:
            if not o.hide_render:
                o["was"] = 1; o.hide_render = True
        elif o.get("was"):
            o.hide_render = False; del o["was"]
    if "o" in RIB:
        RIB["o"].hide_render = nm in ("o_days", "o_big")


def open_at(n):
    nm, i, ct = OI[n]; tau = FR[n][1]; cast_in(nm)
    if nm in ("o_hero", "o_face"):
        eyes(); hero_at(tau); champ_at(tau)
    elif nm == "o_big":
        hero_at(-1.19); proud(1.0, -52, i, 0, 10)
    elif nm == "o_two":
        hero_at(-1.19 + i / 15 * .28); proud(1.62, -72, i, 8, 14)
    else:
        a = -1.1 + 2.2 * ((i * 3 / ct) % 1); bpy.data.objects["sun"].rotation_euler = Vector((a, .72, -.62)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.view_layer.update()


def open_cam(n):
    nm, i, ct = OI[n]; u = i / (ct - 1); e = u * u * (3 - 2 * u)
    if nm == "o_hero":
        h = P.bone_w(hero, "head"); q = CUR[0] = CUR[0] or h.copy(); aim(q + Vector((1.18 - .10 * u, -1.62 + .16 * u, .02)), q + Vector((.12, 0, .17)), 3 - 2 * u, 34)
    elif nm == "o_big":
        aim((-.55 + .10 * e, -2.35 + .22 * e, .42 + .06 * e), (.92, 0, 1.82), 5 - 3 * u, 25)
    elif nm == "o_two":
        aim((.55, -5.0 + .45 * e, .82), (.55, 0, 1.55), -2 + 1.5 * u, 26)
    elif nm == "o_face":
        h = P.bone_w(champ, "head"); aim(h + Vector((-1.12 + .22 * e, -1.22 + .26 * e, -.10)), h + Vector((.03, 0, .16 - .05 * e)), 5 - 4 * u, 34)
    else:
        aim((-.05 + .5 * e, -5.0 - 3.5 * e, 1.18 + 1.6 * e), (.5, 0, 1.18 + 3.4 * e), -2 + 2 * e, 34.5 - 6 * e)


def open_nums(n):
    nm, i, ct = OI[n]; t = i / 15; ps = lambda a: (0 if t < a - 1e-6 else (.45, 1.36, 1.18, .93, 1.02, 1)[min(5, round((t - a) * 15))]); H_ = lambda rig, k: P.bone_w(rig, "head") + up * k; W_ = dict(o_hero=((hero, .40, "?", .53, 1.33), (hero, .40, "0", 1.33, 9)), o_big=((champ, .44, "9,999", .60, 9),), o_two=((champ, .50, "9,999", -1, 9), (hero, .43, "0", .80, 9)), o_face=((champ, .33, "9,999", -1, 9),), o_days=())[nm]
    return [dict(p=prj(H_(rig, k)), t=tx, pop=ps(a)) for rig, k, tx, a, b in W_ if t < b - 1e-6 and ps(a)]


def sketch(n, path, w=480, h=270):
    """a one-second software drawing of the two men: enough to judge a pose before the heavy render"""
    from PIL import Image, ImageDraw
    (open_cam(n) if n in OI else camera(*FR[n])); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); im = Image.new("RGB", (w, h), (225, 218, 205)); dr = ImageDraw.Draw(im)
    for m, _ in FLAP:
        m.show_viewport = False
    dg.update(); dg = bpy.context.evaluated_depsgraph_get(); M_ = np.array(cam.matrix_world.inverted()); fl_ = cam.data.lens / cam.data.sensor_width * w; T_ = []

    def pj(co):
        q = co @ M_[:3, :3].T + M_[:3, 3]; z = np.maximum(-q[:, 2], .05); return np.stack([w / 2 + q[:, 0] / z * fl_, h / 2 - q[:, 1] / z * fl_, z], 1)
    for gx in np.arange(-6, 14, 1.0):
        a = pj(np.array([[gx, -1.5, 0], [gx, 4, 0]])); dr.line([tuple(a[0, :2]), tuple(a[1, :2])], fill=(190, 180, 170))
    for o in list(hero.children_recursive) + list(champ.children_recursive) + [RIB["o"]]:
        if o.type != "MESH" or o.hide_render:
            continue
        nm_ = o.name.lower(); e = o.evaluated_get(dg); me = e.to_mesh(); nv = len(me.vertices); co = np.empty(nv * 3); me.vertices.foreach_get("co", co); mw = np.array(o.matrix_world); co = co.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]
        me.calc_loop_triangles(); t = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); t = t.reshape(-1, 3); e.to_mesh_clear(); s2 = pj(co); isH = o in hero.children_recursive
        nrm = np.cross(co[t[:, 1]] - co[t[:, 0]], co[t[:, 2]] - co[t[:, 0]]); nrm /= np.linalg.norm(nrm, axis=1)[:, None] + 1e-9; sh = .55 + .45 * np.clip(nrm @ np.array([-.4, -.6, .7]), 0, 1)
        c = (200, 40, 50) if any(q in nm_ for q in ("ribbon", "tank")) else (70, 80, 110) if any(q in nm_ for q in ("pant", "boot")) else (70, 130, 220) if "polo" in nm_ else (245, 240, 240) if isH else (205, 140, 95)
        if len(t) > 16000:
            t, sh = t[::1], sh
        for tri, k in zip(t, sh):
            T_.append((s2[tri, 2].mean(), s2[tri, :2], k, c))
    T_.sort(key=lambda q: -q[0])
    for _, p, k, c in T_:
        dr.polygon([tuple(q) for q in p], fill=tuple(int(v * k) for v in c))
    dr.text((4, 4), "%d %s %.2f" % (n, FR[n][0], warp(FR[n][1] - F0)), fill=(0, 0, 0)); im.save(path)


tuck(hero); tuck(hero, ("pant",), .05)


def hero_mask(path, w=960, h=540):
    """which pixels belong to the hero: the impact drawings paint the two men in opposite tones"""
    from PIL import Image, ImageDraw
    dg = bpy.context.evaluated_depsgraph_get(); im = Image.new("L", (w, h)); dr = ImageDraw.Draw(im); M_ = np.array(cam.matrix_world.inverted()); fl_ = cam.data.lens / cam.data.sensor_width * w
    for o in list(hero.children_recursive) + [RIB["o"]]:
        if o.type != "MESH" or o.hide_render:
            continue
        e = o.evaluated_get(dg); me = e.to_mesh(); co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co); mw = np.array(o.matrix_world); co = co.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]
        me.calc_loop_triangles(); t = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); e.to_mesh_clear(); q = co @ M_[:3, :3].T + M_[:3, 3]; z = np.maximum(-q[:, 2], .05)
        p = np.stack([w / 2 + q[:, 0] / z * fl_, h / 2 - q[:, 1] / z * fl_], 1)
        for a in t.reshape(-1, 3):
            dr.polygon([tuple(p[i]) for i in a], fill=255)
    im.save(path)


if os.environ.get("SKETCH"):
    learn_hits()
    for n in [int(v) for v in os.environ["SKETCH"].split(",")]:
        SHOT, tau = FR[n]; (open_at(n) if n in OI else pose_all(tau)); sketch(n, os.path.join(OD, "s%03d.png" % n)); print("SK", n, flush=True)
    sys.exit()
if os.environ.get("DRY"):                       # poses only: how far does every joint travel between neighbouring drawings
    pv = None
    for n in range(int(os.environ["DRY"].split(":")[0]), int(os.environ["DRY"].split(":")[1])):
        SHOT, tau = FR[n]; pose_all(tau); bpy.context.view_layer.update()
        q = {("H" if k is hero else "C") + b: P.bone_w(k, b, True).copy() for k in (hero, champ) for b in ("head", "lowerarm02.L", "lowerarm02.R", "upperarm02.L", "lowerleg02.L", "lowerleg02.R", "spine05", "upperleg02.L")}
        gap = (P.bone_w(champ, "lowerarm02.R", True) - P.bone_w(hero, "lowerarm02.L", True)).length
        print("POSE", n, SHOT, "%.4f" % tau, "%.3f" % gap, *("%s=%.4f,%.4f,%.4f" % ((k,) + tuple(v)) for k, v in q.items()), flush=True)
    sys.exit()
todo = N_ if WHICH == "all" else N_[int(WHICH.split("/")[0])::int(WHICH.split("/")[1])] if "/" in WHICH else [int(v) for v in WHICH.split(",")]
if any(FR[n][1] >= F0 for n in todo):
    learn_hits()
print("PIECES", T.n, len(T.v), flush=True)
for n in todo:
    pre = os.path.join(OD, "d%03d" % n)
    if os.path.exists(pre + "_buf.npz"):
        continue
    t0 = time.time(); shot, tau = FR[n]; SHOT = shot
    crowd_at(tau); cast_in(shot); (open_at(n) if n in OI else pose_all(tau)); CUR[0] = CUR[0] if shot == "o_hero" else 0
    if shot == "o_hero" and not CUR[0]:
        open_at(1000); open_cam(1000); open_at(n)
    (open_cam(n) if n in OI else camera(shot, tau)); bpy.context.view_layer.update(); debris(tau); bpy.context.view_layer.update()
    folds(champ, CL(champ), CH_FOLDS, fm); folds(hero, CL(hero), HE_FOLDS, fm)
    front = r_ = VS * max(0, tau); L = []
    for dv, lag, ln, wd in STREAK:
        a, b = front - lag * 1.6 + 1, front - lag * 1.6 + 1 + ln * 1.6
        if a < 1.2 or a > 26:
            continue
        o_ = C0 + up * .9; p, q = prj(o_ + dv * a), prj(o_ + dv * b)
        if p[2] > .5 and q[2] > .5:
            L.append([p[0], p[1], q[0], q[1], wd / p[2], 1 if dv.y > -.05 else 0])
    ring = [[prj(C0 + Vector((math.cos(a) * q, math.sin(a) * q, .12))) for a in [2 * math.pi * i / 72 for i in range(73)]] for q in (front, front * .8) if .5 < q < 22]
    air = []; cc = contact(tau); ht, hp, sc_ = tau, 1.6, 1.0; nx = [9, 0]
    if tau >= F0:
        i_, ht = last_hit(tau - F0); cc = HP[max(i_, 0)]; hp = HITS[max(i_, 0)][2]; sc_ = .38 * hp if hp < 1.2 else .62
        v_ = warp(tau - F0); w_ = [(h - v_, q) for q, (h, _, _) in enumerate(HITS) if h > v_ + 1e-6]
        if w_:
            rg_, sd_ = [(hero, "R"), (hero, "L"), (champ, "R"), (champ, "R"), (hero, "R"), (hero, "L"), (hero, "R"), (hero, "R")][w_[0][1]]; nx = [w_[0][0], 1 if rg_ is hero else -1] + prj(P.bone_w(rg_, "finger3-1." + sd_))[:2]
    for i, (dl, vx, rs) in enumerate(((0, -.2, 1.0), (.035, -1.5, .8), (.07, 1.1, .62), (.11, -2.9, .62))):
        if tau >= F0 and (hp < .7 or hp < 1.2 and i > 1):
            continue
        u = (ht - dl) / (1 if hp > 1.2 else .55)
        if 0 <= u < .62:
            g_ = 1 - math.exp(-u * 7); rad = (.12 + 2.3 * g_) * rs * sc_; x = cc.x + vx * g_ * sc_
            air.append([[prj(Vector((x + .10 * math.sin(2 * a + i), math.sin(a) * rad, cc.z + math.cos(a) * rad))) + [1 if math.sin(a) < 0 else 0] for a in [2 * math.pi * q / 60 for q in range(61)]], u])
    json.dump({"nums": open_nums(n) if n in OI else [], "i": OI.get(n, (0, 0, 1))[1:], "fx": cam.data.lens / 36, "n": n, "air": air, "age": ht, "power": hp, "next": nx, "fps": FPS, "c": prj(cc)[:2], "hx": prj(P.bone_w(hero, "head"))[0], "t": tau + TI, "tau": tau, "shot": shot, "hit": prj(cc)[:2], "fist": prj(P.bone_w(champ, "finger3-1.R"))[:2], "chead": prj(P.bone_w(champ, "head", True))[:2],
               "streaks": L, "ring": ring, "size": abs(prj(HIT + up * .5)[1] - prj(HIT)[1])}, open(pre + "_meta.json", "w"))
    print("GAP", n, round((P.bone_w(champ, "lowerarm02.R", True) - P.bone_w(hero, "lowerarm02.L", True)).length, 3))
    if tau >= F0 and ht < .1:
        hero_mask(pre + "_hero.png")
    t1 = time.time(); K.render(pre, 2)
    print("DRAWN", n, round(t1 - t0, 1), round(time.time() - t1, 1), flush=True)
print("BLASTOK")
