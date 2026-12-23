"""One punch, full power: hit -> road splits -> pressure wave -> the houses behind burst and fly. 30 real drawings a second.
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
FR = [("run", i / 30 - TI) for i in range(36)] + [("hit", i / 30) for i in range(22)] + [("blast", .10 + i / 30) for i in range(66)] + \
     [("champ", 1.7 + i / 30) for i in range(26)] + [("end", 2.7 + i / 30) for i in range(42)]


def key(t, ks):
    if t <= ks[0][0]:
        return ks[0][1]
    for (a, va), (b, vb) in zip(ks, ks[1:]):
        if t <= b:
            u = ease((t - a) / (b - a))
            return tuple(lerp(p, q, u) for p, q in zip(va, vb)) if isinstance(va, tuple) else lerp(va, vb, u)
    return ks[-1][1]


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
        g = 7.5; vz = s.V[:, 2]; s.g = g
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


def champ_at(tau):
    t = tau + TI; reset(champ); champ.scale = (1.3,) * 3
    w = wind(tau); tr = (.014 * math.sin(tau * 75) * math.exp(-tau * 2.2) + .004 * math.sin(tau * 47)) if tau > 0 else 0
    bob = .5 + .5 * math.sin(t * 15) if t < .4 else 0
    P.place(champ, (key(t, [(0, 2.30), (.45, 2.55), (.8, 2.05), (TI - .03, .95), (TI + .25, 1.0), (9, 1.0)]) + tr, .02, 0), -90)
    d = P.base_pose(); P.fist(d, "L"); P.fist(d, "R")
    leg = lambda *v: key(t, list(zip((0, .45, .80, TI - .03, TI + .12, TI + .5), v)))
    d["upperleg01__L"] = leg((-30 - 6 * bob, 0, -10), (-20, 0, -10), (-74, 0, -8), (-62, 0, -10), (-70, 0, -10), (-64, 0, -10))
    d["lowerleg01__L"] = leg((36 + 12 * bob, 0, 0), (28, 0, 0), (76, 0, 0), (62, 0, 0), (76, 0, 0), (66, 0, 0))
    d["upperleg01__R"] = leg((14 - 6 * bob, 0, 12), (2, 0, 12), (22, 0, 12), (34, 0, 14), (28, 0, 14), (32, 0, 14))
    d["lowerleg01__R"] = leg((24 + 12 * bob, 0, 0), (48, 0, 0), (16, 0, 0), (22, 0, 0), (32, 0, 0), (25, 0, 0))
    d["foot__R"] = leg((-12, 0, 0), (-24, 0, 0), (-8, 0, 0), (-18, 0, 0), (-16, 0, 0), (-18, 0, 0))
    tw = key(t, [(0, 0.), (.45, -15.), (.88, -16.), (TI - .02, 16.), (TI + .12, 11.), (TI + .4, 14.)])
    ln = key(t, [(0, 4.), (.45, -5.), (.85, 9.), (TI, 6.), (TI + .16, 2.), (TI + .5, 4.)]) - 2 * w + .8 * math.sin(t * 5) * (tau > .3)
    d["spine05"] = (ln, 0, 0); d["spine03"] = (ln * .5, 0, tw); d["spine02"] = (2, 0, tw); d["spine01"] = (0, 0, tw * .7)
    hp = key(tau, [(0, 0.), (.10, .1), (.30, 1.2), (.6, 1.)]); nod = 1.2 * math.sin(tau * 31) * w
    d["neck01"] = (-6 - 5 * hp + nod, 0, -tw * 1.25); d["head"] = (-4 - 7 * hp + nod, 1.5 * w * math.sin(tau * 23), -tw)
    P.pose_rig(champ, d, {}); ground(champ); bpy.context.view_layer.update()
    f, s = P.fwd(-90), P.side_r(-90); sR, sL = P.bone_w(champ, "upperarm01.R"), P.bone_w(champ, "upperarm01.L")
    guard = sR + f * .34 - up * (.06 + .05 * bob) - s * .05; cock = sR - f * .32 + up * .22 + s * .16; hit = HIT - f * .155
    if tau >= -.034:                                     # the palm is where the hero really holds it
        hit.x = P.bone_w(hero, "lowerarm02.L", True).x + .185
    if t < .45:
        r_ = guard.lerp(cock, ease(t / .45))
    elif t < .97:
        r_ = cock - f * .05 * ease((t - .45) / .4)
    else:
        r_ = (cock - f * .05).lerp(hit, min(1, (t - .97) / .21) ** 1.8)
    if tau > 0:
        r_ = hit + Vector((tr * 1.4, .4 * tr, .7 * tr))
    lg = sL + f * .40 - up * .30 - s * .04; lh = sL - f * .16 - up * .56 - s * .14
    lw = sL + f * .02 - up * .46 - s * .42              # after the hit the free arm is thrown out for balance
    l_ = lg.lerp(lh, ease((t - .85) / .3)).lerp(lw, ease((tau - .05) / .22) * (.55 + .45 * w)) + Vector((0, 0, .03 * math.sin(tau * 19) * w))
    pol = (sL + f * .1 - s * .5 - up * .8).lerp(sL - f * 1.6 - s * .5 - up * .5, ease((t - .8) / .3))
    b = 1 - ease((t - .95) / .2)
    F.hand_ik(champ, {"R": (r_, sR + s * .4 - up * .7 - f * .9 * b + up * .9 * b * ease(t / .4)), "L": (l_, pol)})
    if tau >= -.034:                                     # the knuckles stay on the palm whatever the body does
        for _ in range(3):
            bpy.context.view_layer.update(); e = r_ - P.bone_w(champ, "lowerarm02.R", True)
            if e.length < .004:
                break
            champ.location.x += e.x * 1.02
    S.turn(champ, "clavicle.L", Matrix.Rotation(R(-14 * ease((t - .9) / .25)), 3, "X"))
    S.turn(champ, "head", Matrix.Rotation(R(28 + 10 * ease((tau - 1.6) / .5)), 3, "Z"))
    k = 1 - ease((tau - .08) / .14)
    for sg in (1, -1):
        cu = bpy.data.objects["ch_brow%d" % sg].data; n = len(cu.splines[0].points)
        if "b" not in cu:
            cu["b"] = [c for p in cu.splines[0].points for c in p.co[:3]]
        q = list(cu["b"])
        for i, p in enumerate(cu.splines[0].points):
            u = i / (n - 1); p.co = (q[3 * i], q[3 * i + 1] - .006 * k, q[3 * i + 2] + k * (-.024 * (1 - u) + .004 * u) + .003 * math.sin(tau * 40 + i) * w, 1)


def hero_at(tau):
    t = tau + TI; reset(hero); w = wind(tau)
    P.place(hero, (-.51 - .07 * (1 - math.exp(-max(0, tau) * 9)), -.02, 0), 90)
    d = P.base_pose(); P.open_hand(d, "L")
    br = math.sin(t * 3.2); sq = key(tau, [(-.15, 0.), (.06, 1.), (.5, .45), (1.5, .15)])      # breath; he gives a little and stands
    d["upperleg01__L"] = (-8 - 20 * sq, 0, -6); d["lowerleg01__L"] = (30 * sq, 0, 0); d["foot__L"] = (4 - 10 * sq, 0, 0)
    d["upperleg01__R"] = (10 - 4 * sq, 0, 8); d["lowerleg01__R"] = (3 + 26 * sq, 0, 0); d["foot__R"] = (-8 - 18 * sq, 0, 0)
    d["spine05"] = (3 * sq + .6 * br, 0, 0); d["spine03"] = (.8 * br - 4 * sq, 0, -9 * ease((t - .8) / .3)); d["spine02"] = (0, 0, -4 * ease((t - .8) / .3))
    d["neck01"] = (4 - 3 * sq, 0, 0)
    P.pose_rig(hero, d, {}); ground(hero)
    for sd in "LR":
        hero.pose.bones["upperarm01." + sd].scale = (1.22, 1, 1.22)
    bpy.context.view_layer.update()
    s, f = P.side_r(90), P.fwd(90); sL, sR = P.bone_w(hero, "upperarm01.L"), P.bone_w(hero, "upperarm01.R")
    k = ease((t - .86) / .26); tg = {}
    if k > 0:
        rest = P.bone_w(hero, "lowerarm02.L", True); j = .010 * math.sin(tau * 75) * math.exp(-max(0, tau) * 3) * (tau > 0)
        tg["L"] = (rest.lerp(HIT + Vector((-.035 + j, 0, -.10)), k) + Vector((.10, -.05, 0)) * math.sin(math.pi * k), sL - s * .5 - up * .6, min(1, k * 4))
    if tau > 0:                                          # the free hand swings back and settles
        q = math.exp(-tau * 1.6); tg["R"] = (sR - f * (.06 + .20 * q) + s * (.10 + .08 * q) - up * (.50 - .06 * q) + f * .02 * math.sin(tau * 11) * q, sR - f * .8 + s * .3 - up * .2, ease(tau / .12))
    F.hand_ik(hero, tg)
    if k > .5:
        S.aim_hand(hero, "L", (-.16, -.05, 1), (.6, .8, 0)); hero.pose.bones["wrist.L"].scale = (1.3,) * 3
    S.turn(hero, "head", Matrix.Rotation(R(-50 - 14 * ease((tau - 3.0) / .5)), 3, "Z"))
    S.turn(hero, "head", Matrix.Rotation(R(5 * ease((tau - 3.0) / .5) + 1.5 * br), 3, "Y"))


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


def debris(tau):
    on = tau >= -1e-6; tp = max(0, tau)
    for o, sp, r0 in ((near_c, 14, .35), (far_c, 7, .06)):
        o.hide_render = not on; q = r0 + (1 - r0) * (1 - math.exp(-tp * sp)); o.scale = (q, q, 1); o.location = C0 * (1 - q)
    g = 1 - math.exp(-tp * 14); st = .75 * (1 - math.exp(-tp * 7)) + .30 * tp
    hs = [(prj(p), r_) for p, r_ in ((HIT, .10), (P.bone_w(champ, "head", True), .11), (P.bone_w(hero, "head", True), .10))]
    for o in rocks:
        p, e, rv = REST[o.name]; o.hide_render = not on
        if p.z <= .3:
            o.location = p + up * (-.16 * (1 - g)); o.rotation_euler = (e[0], e[1] * g, e[2]); continue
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
        aim((-.35 + .05 * tau, -4.0 + .4 * tau, 1.12), (.28, 0, 1.15), -4 - tau, 34.5)
    elif shot == "blast":
        u = ease((tau - .1) / 2.2); b = math.exp(-abs(tau - .62) * 6)
        aim((1.0 + .5 * u, -8.0 - 1.3 * u, 1.15 + .25 * u), (.2, 3, 3.3 + .4 * u), 2 - 3 * u + .8 * b, 25)
    elif shot == "champ":
        h = P.bone_w(champ, "head"); u = (tau - 1.7) / .87
        aim(h + Vector((-1.15 + .20 * u, -1.12 + .18 * u, -.12)), h + Vector((.03, 0, .12)), 6 - 3 * u, 38)
    else:
        u = ease((tau - 2.7) / 1.4); aim((-.45 + .30 * u, -4.5 + .5 * u, .74 + .12 * u), (.12, 0, 1.28), 3 - 2 * u, 31)


hero_at(.01); champ_at(.01); camera("hit", 0); bpy.context.view_layer.update()
folds(champ, CL(champ), CH_FOLDS, fm); folds(hero, CL(hero), HE_FOLDS, fm)
N_ = list(range(len(FR)))
todo = N_ if WHICH == "all" else N_[int(WHICH.split("/")[0])::int(WHICH.split("/")[1])] if "/" in WHICH else [int(v) for v in WHICH.split(",")]
print("PIECES", T.n, len(T.v), flush=True)
for n in todo:
    pre = os.path.join(OD, "d%03d" % n)
    if os.path.exists(pre + "_buf.npz"):
        continue
    t0 = time.time(); shot, tau = FR[n]
    hero_at(tau); champ_at(tau); crowd_at(tau); camera(shot, tau); bpy.context.view_layer.update(); debris(tau); bpy.context.view_layer.update()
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
    json.dump({"n": n, "t": tau + TI, "tau": tau, "shot": shot, "hit": prj(HIT)[:2], "fist": prj(P.bone_w(champ, "finger3-1.R"))[:2], "chead": prj(P.bone_w(champ, "head", True))[:2],
               "streaks": L, "ring": ring, "size": abs(prj(HIT + up * .5)[1] - prj(HIT)[1])}, open(pre + "_meta.json", "w"))
    print("GAP", n, round((P.bone_w(champ, "lowerarm02.R", True) - P.bone_w(hero, "lowerarm02.L", True)).length, 3))
    t1 = time.time(); K.render(pre, 2)
    print("DRAWN", n, round(t1 - t0, 1), round(time.time() - t1, 1), flush=True)
print("BLASTOK")
