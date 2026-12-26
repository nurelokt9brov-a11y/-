"""Part two, the top of the tower above the clouds: the old one waits, both blows meet, the tower splits, Mia stops the sky,
her number has no end, the strongest kneels, ships cover the sun, she stands before her brother"""
from p5_hero import *
import p5_town as FT
import p4_fall as PL, p4_face as PF
from p5_stone import *
RT, HT = 8.2, 150.0                                                          # radius of the floor on top, how far down the tower goes
TW = {}


def crack_at(y, z):
    return .55 * math.sin(y * .9 + z * .21) + .30 * math.sin(y * 2.3 + 1.7 + z * .5) + .9 * math.sin(z * .13 + 1)


BITES = ((-1.25, .20, 2.0, 5), (-.62, .26, 1.5, 9), (.10, .17, 2.3, 7), (.62, .13, 1.2, 4), (1.18, .22, 2.1, 12))       # where the edge has fallen: direction, half width, metres, how far down


def bite(z, a, sg=1):
    """how much of the edge is missing there: old towers are never round"""
    d = -z; a = a * sg + (.23 if sg < 0 else 0) + .06 * math.sin(d * .8) + .03 * math.sin(d * 2.9 + 1); w = 0
    for c, h, m, dn in BITES:
        k = max(0, 1 - abs(a - c) / h); w = max(w, m * min(1, k * 3.2) * (.82 + .18 * math.sin(a * 61)) * max(0, min(1, (dn - d) / 2.4)))
    st = int((a + 9) * 5.3); return max(w, .55 * ((st * 7919) % 13) / 13 * max(0, 1 - d / 30) + .10 * math.sin(a * 37))


def dress_(sg, o):
    """the stone skin of one half: paving, wall that was left standing, fallen stones, courses all the way down"""
    r = random.Random(5 + sg); S = Stones(); Fl = Stones(); up_ = (0, 0, 1)
    edge = lambda a: RT - bite(0, a, sg) - .25
    y = -RT; row = 0
    while y < RT:                                                              # paving: rows of flags of every length, joints never above each other
        w = r.uniform(.85, 1.25); x = -r.uniform(0, .9)
        while x < RT:
            l = r.uniform(1.0, 1.9); x0, x1 = max(x, .02), x + l; x += l
            if x1 - x0 < .25: continue
            cs = [(q, t) for q in (x0, x1) for t in (y, y + w)]
            if all(math.hypot(*q) < edge(math.atan2(q[1], max(q[0], .01))) for q in cs):
                a = r.gauss(0, .006); b = r.gauss(0, .006); Fl.add((((x0 + x1) / 2), y + w / 2, -.17 + r.uniform(-.016, .008)), ((1, 0, a), (0, 1, b), (-a, -b, 1)), ((x1 - x0) / 2 - .012, w / 2 - .012, .17), r.random(), .22, .035, .006, chip=.12, core=False)
        y += w
    for a0, a1, h in (((.62, 1.26, 1.9),) if sg > 0 else ((-.55, -.05, 1.6), (.60, 1.30, 5.6))):      # the wall: each course is shorter than the one below, so every stone lies on stones
        R0 = 7.05 - max(bite(0, a0 + (a1 - a0) * i / 8, sg) for i in range(9)) * .8; lo, hi = a0 * R0, a1 * R0; c = 0; z = -.03
        while z < h and hi - lo > .8:
            hh = r.uniform(.50, .64); x = lo - (.55 if c % 2 else 0)
            while x < hi - .15:
                l = r.uniform(.95, 1.25); b0, b1 = max(x, lo), min(x + l, hi); x += l
                if hi - b1 < .3: b1 = hi; x = hi
                if b1 - b0 < .2: continue
                a = (b0 + b1) / 2 / R0 + r.gauss(0, .003); e = (math.cos(a), math.sin(a), 0); f = (-math.sin(a), math.cos(a), 0); S.add((e[0] * (R0 + r.uniform(-.03, .03)), e[1] * R0, z + hh / 2), (f, e, up_), ((b1 - b0) / 2, .46, hh / 2 + .006), r.random(), .16, .055, .025, chip=.30)
            z += hh; c += 1; k = (hi - lo) * (.02 + .10 * r.random() ** 2) * (1 + 4.5 * (z / h) ** 5); g = r.uniform(.0, .25) if (a0 > .55) == (sg > 0) else r.uniform(.75, 1); lo += k * g; hi -= k * (1 - g)
        for _ in range(4):                                                     # what fell off lies at its foot
            a = r.uniform(a0, a1); q = R0 - r.uniform(1.0, 2.0); t = r.uniform(0, 3); H_ = (r.uniform(.28, .5), r.uniform(.22, .32), r.uniform(.18, .26)); S.add((q * math.cos(a), q * math.sin(a), H_[2] - .03), ((math.cos(t), math.sin(t), 0), (-math.sin(t), math.cos(t), 0), up_), H_, r.random(), .13, .06, .03, chip=.6, core=False)
    def warp(v):
        x = v[:, 0]; w = np.array([crack_at(a, b) for a, b in zip(v[:, 1], v[:, 2])]) * np.clip(1 - np.abs(x) / RT, 0, 1); return np.stack([x * sg + w, v[:, 1], v[:, 2]], 1)
    for q, n, m in ((S, "skin", TW["stone"]), (Fl, "paving", TW["pave"])):
        k = q.make(n, m, COL, warp); k.parent = o
        if sg < 0: k.data.flip_normals()
        if n == "paving": TW["flags"].append(k)
    g = np.random.default_rng(3 + sg); P_ = []
    for x in np.arange(-1.6, RT + 1.5, .95):
        for y in np.arange(-RT - 1.5, RT + 1.5, .95): P_.append((x + g.uniform(-.42, .42), y + g.uniform(-.42, .42)))
    P_ = [p for p in P_ if p[0] > .12]; P_ += [(-x, y) for x, y in P_ if x < 1.6]      # mirrored: the seam is a straight line
    pl = Plates("plates", P_, lambda c: .32, TW["pave"], COL, lambda q: q[:, 0].min() > -.01 and all(math.hypot(*t) < edge(math.atan2(t[1], max(t[0], .01))) + .1 for t in q), warp=warp, seed=8 + sg); pl.o.parent = o; TW["plates"].append(pl)
    if sg < 0: pl.o.data.flip_normals()


def radius(z, a):
    """outline of the tower: a floor with a cornice, a neck, a shaft that gets wider going down, courses of blocks, ribs"""
    d = -z; r = RT if d < .5 else RT - .35 if d < .8 else RT + .15 if d < 1.5 else RT - .35 - .45 * min(1, (d - 1.5) / 2.5) + max(0, d - 4) * .050
    if d > 1.5:
        r += .35 * max(0, math.cos(a * 12)) ** 6 + (.55 if d % 26 < 1.6 else 0); r -= .10 * (d % 2.2 < .16)
        if d % 26 > 6 and d % 26 < 17 and abs((a * 6 / math.pi + .5) % 1 - .5) < .17 - .10 * max(0, (d % 26 - 6) < 2): r -= .9          # tall dark windows
    elif .5 < d:
        r -= .06 * ((a * 24 / math.pi) % 1 < .06)
    return r


def half(sg):
    from mathutils import noise
    vs, fs, rc, cav = [], [], [], []; na = 170; zs = [0, -.12, -.3, -.5, -.52, -.8, -.82, -1.1, -1.5] + [-1.5 - (HT - 1.5) * (i / 330) ** 1.55 for i in range(1, 331)]
    def put(x, y, z, c=.7):
        w = crack_at(y, z) * max(0, 1 - abs(x) / RT); p = Vector((x * sg + w, y, z)); n = noise.noise(p * .7) * .10 + noise.noise(p * 2.3) * .04 if z < -.05 else noise.noise(p * 1.9) * .025; vs.append(p + Vector((n * sg, n, n * .5))); rc.append(p * .055); cav.append(c); return len(vs) - 1
    G_ = [[None] * (na + 1) for _ in zs]
    for i, z in enumerate(zs):
        for j in range(na + 1):
            a = -math.pi / 2 + math.pi * j / na; r = radius(z, a) - bite(z, a, sg) - (.55 if z < -3 and noise.noise(Vector((a * 7, z * .45, sg * 5))) > .33 else 0); G_[i][j] = put(max(0, r * math.cos(a)), r * math.sin(a), z, .75 if r > radius(z, .131) - .5 else .15)
    q = lambda a, b, c, d: fs.append((a, b, c, d) if sg > 0 else (d, c, b, a))
    for i in range(len(zs) - 1):
        for j in range(na):
            q(G_[i + 1][j], G_[i + 1][j + 1], G_[i][j + 1], G_[i][j])
    nr = 60; T_ = [[None] * (na + 1) for _ in range(nr + 1)]                    # the floor: rings of worn slabs
    for i in range(nr + 1):
        for j in range(na + 1):
            a = -math.pi / 2 + math.pi * j / na; r = (RT - bite(0, a, sg)) * i / nr; T_[i][j] = put(max(0, r * math.cos(a)), r * math.sin(a), -.07 * min(1, (nr - i) / 2), .7)
    for i in range(nr):
        for j in range(na):
            q(T_[i][j], T_[i + 1][j], T_[i + 1][j + 1], T_[i][j + 1])
    ny = 60; C_ = [[put(0, (radius(z, math.pi / 2) - bite(z, math.pi / 2 * (1 if j > ny / 2 else -1), sg)) * (2 * j / ny - 1), z, .35) for j in range(ny + 1)] for z in zs]      # broken inside
    for i in range(len(zs) - 1):
        for j in range(ny):
            q(C_[i][j], C_[i][j + 1], C_[i + 1][j + 1], C_[i + 1][j])
    me = bpy.data.meshes.new("half"); me.from_pydata([tuple(v) for v in vs], [], fs); me.update(); a = me.attributes.new("rc", "FLOAT_VECTOR", "POINT"); a.data.foreach_set("vector", [c for v in rc for c in v]); a = me.attributes.new("cav", "FLOAT", "POINT"); a.data.foreach_set("value", cav)
    nn = [(n.normal[0], n.normal[1], n.normal[2] * .42) for n in me.vertices]; a = me.attributes.new("rn", "FLOAT_VECTOR", "POINT"); a.data.foreach_set("vector", [c for n in nn for c in n]); me.materials.append(GI["ISLE0"].data.materials[0]); o = bpy.data.objects.new("half", me); COL.objects.link(o); dress_(sg, o); return o


def ship(name, seed):
    """a long black hull with decks, fins and rows of cold lights; 1 long, front to -y"""
    r = random.Random(seed); bm = bmesh.new()
    def bx(c, s, taper=1.0):
        v = bmesh.ops.create_cube(bm, size=1)["verts"]
        for q in v:
            k = taper if q.co.y < 0 else 1; q.co = Vector((q.co.x * s[0] * k, q.co.y * s[1], q.co.z * s[2] * k)) + Vector(c)
    bx((0, .05, 0), (.17, .80, .075), .55); bx((0, -.42, -.01), (.085, .22, .045), .2); bx((0, .20, .055), (.10, .42, .05), .6); bx((0, .30, .10), (.05, .18, .06), .7); bx((0, .1, -.055), (.07, .55, .05), .4)
    for g in (-1, 1):
        bx((g * .13, .28, -.01), (.10, .34, .025), .35); bx((g * .19, .40, .0), (.02, .20, .10), .5); bx((g * .075, .46, 0), (.05, .08, .05), .8)
    for i in range(46):
        g = r.choice((-1, 1)); y = r.uniform(-.3, .42); bx((g * r.uniform(.0, .075), y, r.choice((-.045, .042)) + r.uniform(-.01, .01)), (r.uniform(.01, .04), r.uniform(.02, .10), r.uniform(.01, .03)))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(TW["hull"]); return me


def fleet():
    TW["hull"] = K.paint("hull", "#4a4258", "#17131f", at=.35); ms = [ship("ship%d" % i, i) for i in range(3)]; r = random.Random(12); TW["ships"] = []
    for i in range(64):
        big = i < 3; d = (95, 130, 150)[i] if big else r.uniform(110, 186); az = (4, -34, 38)[i] if big else r.gauss(0, 34); el = (31, 24, 21)[i] if big else 9 + 40 * r.random() ** 1.3; L_ = (70, 52, 46)[i] if big else r.uniform(5, 20) * (d / 150); o = bpy.data.objects.new("ship", ms[i % 3]); COL.objects.link(o)
        p = Vector((math.sin(R(az)) * math.cos(R(el)), math.cos(R(az)) * math.cos(R(el)), math.sin(R(el)))) * d; o.scale = (L_,) * 3; o.rotation_euler = (R(-4), 0, R(r.uniform(-8, 8) - az * .4)); o.visible_shadow = False; TW["ships"].append((o, p, r.random() * .8 if not big else .1 + .1 * i, L_))


def build(need):
    s_ = sun((.62, .30, -.52), 5.0); s_.data.angle = .02; load()
    for n in ("GIANT", "GIANT_firs", "CLIFF"):
        GI[n].hide_render = True
        for c in GI[n].children:
            c.hide_render = True
    TW["flags"], TW["plates"] = [], []; TW["stone"] = stone_mat("stone", moss=.42); TW["pave"] = stone_mat("pave", tint=(.98, .90, .92), moss=.74, k=.26)
    TW["R"], TW["L"] = half(1), half(-1); PL.cloak(); hood_dark(); mia_fix()
    for i, (k, x, y, z, w, a) in enumerate(((0, -70, 118, -6, 3.0, 20), (1, -40, 170, 4, 2.6, 140), (2, 88, 150, 12, 3.4, 60), (1, -88, 76, -18, 1.7, 250), (0, 84, 90, -14, 1.7, 200), (1, 40, 185, -4, 3.0, 90))):
        isle(k, (x, y, z), w, a)
    r = random.Random(3); GI["cr"] = [(bpy.data.objects.new("crumb", rock_bit(i)), Vector((r.uniform(-9, 9), r.uniform(-6, 6), r.uniform(-4, 4))), r.uniform(0, 1.8), r.uniform(-2, 2), r.uniform(.35, 1.5)) for i in range(34)]; [COL.objects.link(q[0]) for q in GI["cr"]]; fleet(); FT.falls(COL); TW["scan"] = Scanner(mia, "L", 1.05, "mscan"); across(TW["scan"])


def broken(t):
    """the floor t seconds after the hit; below zero it is still whole"""
    for o in TW["flags"]: o.hide_render = t >= 0
    for p, sg in zip(TW["plates"], (1, -1)):
        p.o.hide_render = t < 0
        if t < 0: continue
        d = np.hypot(p.c[:, 0], p.c[:, 1] - .3); a = np.clip(t - d / 19, 0, None); far = np.clip((d - 3.6) / 3.2, 0, 1); k = 1 - np.exp(-a * 14); w = k * np.exp(-a * 5.5) * (.42 + .3 * p.h) * np.clip(d / 1.6, .1, 1); end = k * (.035 * p.h * (1 - far) - .02 + far * (.10 + .20 * p.h)); u = p.c / np.maximum(d, .5)[:, None]
        p.set(w + end, p.g * (k * (.018 + .10 * far) + w * .35)[:, None] - u * (w * .55)[:, None], round(min(t, 3), 3))


def split(k):
    """k metres between the halves, they lean apart"""
    for o, g in ((TW["R"], 1), (TW["L"], -1)):
        o.location = (g * k * .5, 0, -.10 * k); o.rotation_euler = (0, R(g * k * .55), 0)


def scene(*who, old=False, ships=None, scan=False):
    def f():
        show(*who); split(0); [setattr(o, "hide_render", True) for o, *_ in GI["cr"]]; [setattr(o, "hide_render", not old) for o in PL.G["cloak"] + [PL.G["sleeve"]]]; [setattr(o, "hide_render", not ships) for o, *_ in TW["ships"]]; [setattr(o, "hide_render", not scan) for o in TW["scan"].root.children_recursive]
    return f


def across(sc, off=0.0):
    """the display lies along the arm, big enough to read"""
    for o in sc.root.children:
        if "band" not in o.name:
            o.location.y -= off
            o.rotation_mode = "XYZ"; o.rotation_euler = (0, R(90), 0) if "case" in o.name else o.rotation_euler; o.scale = (1.5, 1, 1.5)
            if "lcd" in o.name and not o.get("rt"):
                o["rt"] = 1; bpy.context.view_layer.update(); o.rotation_euler = (Matrix.Rotation(R(90), 3, "Y") @ o.rotation_euler.to_matrix()).to_euler()


def hood_dark():
    """nothing but darkness in the hood, no sky through it"""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=1); o = bpy.context.object; o.name = "cloak_dark"; o.scale = (.158, .160, .165); o.location = (0, .055, 1.60); o.data.materials.append(M("#1d1729", shade="#140f1e")); [setattr(p, "use_smooth", True) for p in o.data.polygons]; o.parent = PL.G["ce"]; o.pass_index = 5; PL.G["cloak"].append(o)


def elder(pos, yaw, lift=0.0, t=0.0, kneel=0.0):
    """the old one in his cloak; lift = the right arm rises; kneel 0..1 = he goes down"""
    PL.FAR = Vector(pos); r_ = PL.old(t, lift, yaw); e = PL.G["ce"]; e.scale = (1.22 + .06 * kneel, 1.22 + .34 * kneel, 1.22 * (1 - .32 * kneel)); e.rotation_euler = (Matrix.Rotation(R(yaw), 3, "Z") @ Matrix.Rotation(R(20 * kneel), 3, "X")).to_euler()
    for o in PL.G["cloak"][:1]:
        if "b0" not in TW.setdefault(o.name, {}):
            TW[o.name]["b0"] = np.array([v.co[:] for v in o.data.vertices], np.float32)
        b = TW[o.name]["b0"]; h = np.clip(1 - b[:, 2] / 1.45, 0, 1) ** 1.7; an = np.arctan2(b[:, 1], b[:, 0]); c = b.copy(); wd = Matrix.Rotation(R(-yaw), 3, "Z") @ Vector((.85, .30, 0)); w_ = h * (.42 + .10 * math.sin(t * 2.2)) * (1 - .95 * kneel) + h * .09 * (1 - .7 * kneel) * np.sin(t * 6 - b[:, 2] * 5 + an * 2); w_ = w_ * (.25 + .75 * np.clip(np.cos(an - math.atan2(wd.y, wd.x)) + .25, 0, 1)); c[:, 0] += wd.x * w_; c[:, 1] += wd.y * w_; c[:, 2] += h * .10 * np.clip(np.cos(an - math.atan2(wd.y, wd.x)), 0, 1) * (1 + .5 * np.sin(t * 5 + an * 3)); o.data.vertices.foreach_set("co", c.ravel()); o.data.update()
    if kneel > .3 or lift < .05:
        PL.G["sleeve"].hide_render = True
        for o in CT[4].children_recursive:
            o.hide_render = True
    else:
        PL.G["sleeve"].hide_render = False
    bpy.context.view_layer.update(); return r_


def mia_fix():
    """the trousers never show through the shirt: their waist goes in, the hem of the shirt comes down and out over it (once, in the rest pose)"""
    sh, pa = bpy.data.objects["mia_shirt"], bpy.data.objects["mia_pants"]
    if sh.get("fixed"):
        return
    sh["fixed"] = 1; S_ = [sh.matrix_world @ v.co for v in sh.data.vertices]; hem = min(v.z for v in S_); c = Vector((sum(v.x for v in S_) / len(S_), 0, 0)); low = [v for v in S_ if v.z < hem + .06]; c.y = (min(v.y for v in low) + max(v.y for v in low)) / 2
    for o, f in ((sh, lambda p, k: Vector((c.x + (p.x - c.x) * (1 + .06 * k), c.y + (p.y - c.y) * (1 + .10 * k), p.z - .022 * k))), (pa, lambda p, k: Vector((c.x + (p.x - c.x) * (1 - .12 * k), c.y + (p.y - c.y) * (1 - .16 * k), p.z)))):
        m = o.matrix_world.copy(); i = m.inverted()
        for v in o.data.vertices:
            p = m @ v.co; k = max(0, min(1, 1 - (p.z - hem) / .07)) if o is sh else max(0, min(1, (p.z - hem + .02) / .03)); v.co = i @ f(p, k)
        o.data.update()


def girl(pos, yaw, t, look=8, arms_=0.0):
    """Mia: she stands as if nothing in the world could move her. arms_ 1 = both arms spread, she covers her brother"""
    mia.scale = (1.17,) * 3; pose(mia, tuple(pos), yaw, {"spine03": (1 + math.sin(t * 2.4), 0, 0), "head": (-look, 0, 0), "upperleg01__L": (-2, 0, 5), "upperleg01__R": (-9, 0, -4), "lowerleg01__L": (3, 0, 0), "lowerleg01__R": (13, 0, 0), **{"finger%d-%d__%s" % (a, b, c): (18 - 12 * arms_, 0, 0) for a in (2, 3, 4, 5) for b in (1, 2) for c in "LR"}}, None, headw=1.12); f, s = P.fwd(yaw), P.side_r(yaw)
    still(mia, "calm_girl", t, pos); S.turn(mia, "head", Matrix.Rotation(R(look * .7), 3, s)); bpy.context.view_layer.update(); A_ = []
    if arms_ < .01:
        return f, s
    for q, g in (("R", 1), ("L", -1)):
        sh = P.bone_w(mia, "upperarm01." + q); lo_, hi_ = P.bone_w(mia, "wrist." + q), sh + s * g * .37 + up * (.03 + .01 * math.sin(t * 3 + g)) + f * .05; A_.append((lo_.lerp(hi_, arms_), sh + s * g * .3 - up * .4 - f * .3, (s * g * arms_ - up * (1 - arms_)).normalized(), (f * .6 + up * .8 * arms_).normalized()))
    arms(mia, yaw, *A_); return f, s


def eight(c, s, w, n=100, a0=0, tilt=0):
    """the sign without an end, w wide, standing at c across the direction s"""
    P_ = []
    for i in range(n + 1):
        a = a0 + 2 * math.pi * i / n; k = 1 / (1 + math.sin(a) ** 2); P_.append(c + s * (w * .5 * math.cos(a) * k) + up * (w * .62 * math.sin(a) * math.cos(a) * k))
    return P_


FARM = [(Vector((-30, 80, -10)), 26, .5), (Vector((40, 90, -12)), 26, .5)]
def B(hit=9.0, **k):
    broken(hit); b = k.pop("birds", (Vector((-14, 46, 16)), 16, 9, 34)); w = k.pop("wind", (2.2, .7, .35)); pa = k.pop("paper", .7); d = dict(dict(grade="epic", ink=.8, sunaz=8, sea=-17, mist=FARM, nums=[], shake=0), **k); T_ = d.get("time", 0); FT.flow(T_); return FT.air(d, COL, b, w, pa)


def swoop(q):
    """from far above the clouds down behind the boy's shoulder, always towards the old one"""
    k = q.d * q.d * (3 - 2 * q.d); A, Z = (2, -37, 18.5), (4.6, -10.5, 3.2)
    return Vector(A).lerp(Vector(Z), k), Vector((0, 1.5, -3.0)).lerp(Vector((-.6, .8, 1.3)), k)


def arrive(q):
    """the tower over the clouds, the old one waits, the boy comes down"""
    t = q.t; elder((-3.2, 2.6, 0), 51, 0, t); calm(t, (2.8, -2.2, 0), 231, 0, 0, None, BREEZE(t), chin=0); e = q.d
    return B(hit=-1, time=t, numin=36, cam=(*swoop(q), 0, 25), nums=[(Vector((-3.2, 2.6, 2.5)), "50,000", 10000), (top(hero) + up * .15, "10,000", 10000)])


def clash(q):
    """both blows meet: ring, light, and the floor breaks between them"""
    t = q.u; h = ss(t, 0, .22) ** 2; d = max(0, t - .22); x = 1.02; elder((0, .92, 0), 0, 1, q.t); y0 = -4.0 + (4.0 - x + .72) * h; fly(1.10 + min(.27, t * .8), (-.10, y0 - .08, 1.02), 180); hero_eyes(1); alive.dress(q.t + 3, Vector((.4, -3.2, .3)), long=1.7, wide=1.5); m = Vector((0, .30, 1.42)); crumbs(m - up * 1.4, d, .35, k_=.16); split(.9 * ss(d, .10, .8)); c = Vector((6.4 + .5 * q.d, -2.4, .75))
    dust = [(Vector((-math.cos(g_) * (1 + 6 * k_), math.sin(g_) * (1 + 6 * k_) + .3, .35 + .5 * k_)), .9 + 2.6 * k_, .75 * min(1, d * 12) * (1 - .55 * k_), .9) for k_ in [1 - math.exp(-d * 3)] for g_ in (-1.3, -.8, -.3, .2, .7, 1.2, 1.7)] if d > .1 else []
    n = int(round((t - .22) * 30)); r_ = B(hit=t - .54, mist=FARM + dust, time=q.t, sunaz=-66, cam=(c, (0, .1, 1.20), 3, 30), light=lights(1, 1, c, *body_axes_()), zap=[aura(1, .95 + .3 * math.exp(-d * 4) * (d > 0))] + ([(m, 'flare', math.exp(-d * 3), 1), (m, 'flash', math.exp(-d * 7), 1.6), (m, 'storm', max(0, 1.4 - d * 1.8), 2.6), (m, 'ring', d - .28, .6)] if d > .13 else []), shake=.14 * math.exp(-d * 4) if d > 0 else 0, wave=[m, (d - .3) * .9] if d > .34 else None)
    if 0 <= n < 10: r_.update(light=[], zap=[(m, 'ink', n + 1, 1)])
    return r_


def body_axes_():
    m = hero.matrix_world.to_3x3(); return (m @ Vector((0, -1, 0))).normalized(), (m @ Vector((-1, 0, 0))).normalized()


def splits(q):
    """from far away: the whole tower opens from top to bottom"""
    t = q.u; k = ss(t, 0, 1.3); split(7.5 * k ** 1.3); fly(1.3, (-1.6 - 5 * k, -.9 - 2 * k, 1.4 + 6 * k), 180); hero_eyes(1); alive.dress(q.t + 3, Vector((-2, -2, 1)), long=1.7, wide=1.5); elder((1.6 + 4 * k, 1.2 + 2 * k, 2.4 + 5 * k), 0, 0, q.t); crumbs(Vector((0, 0, -4)), .1 + t * .8, 1.2, k_=1.6); L = []
    for z0, z1 in ((0, -20), (-18, -48), (-46, -90)):
        L.append(([Vector((crack_at(-RT, z), -RT - .4 + (-z) * -.045, z)) for z in np.linspace(z0, z1, 40)], .30 * (1 - k * .7) + .05, 1 - k * .6, 0))
    return B(time=q.t, sea=-74, cam=((-32, -84, -20), (0, 0, -24), -3 + 3 * q.d, 27), mist=FARM + [(Vector((x * (1 + k), -6, -60 - 5 * abs(x) / 8)), 9 + 10 * k, .8 * k, .7) for x in (-9, 0, 9)], shake=.25 * math.exp(-t * 2))


def stop(q):
    """STOP. Everything hangs where it was"""
    t = q.u; k = ss(t, 0, .12); split(3.2); T0 = .55; girl((2.4, -3.1, 0), 180, 0, 6, k); PF.mface(eyes="open", mouth="o", brows="down", look=(0, 0)); crumbs(Vector((2, 11, -1)), T0 + .004 * t, 1.0, k_=.9); fly(1.30, (-1.2, 4.4, 3.4), 200, pitch=20); hero_eyes(1); alive.dress(3, Vector((-2, -1.5, 1)), long=1.7, wide=1.5); elder((6.0, 5.6, 3.1), 20, 0, 0); r_ = 3 + 120 * max(0, t) ** 1.2; c = Vector((2.4, -3.1, .08)); L = [([c + Vector((math.cos(R(8 + 164 * i / 120)), math.sin(R(8 + 164 * i / 120)), 0)) * r_ * m_ for i in range(121)], .03 * m_ * max(1, r_ * .05), 0, 0) for m_ in ()]
    return B(time=.3, still=k, cam=((1.85, -7.1 + .35 * q.d, 1.02), (2.55, 4, 2.35), 0, 23), light=L, shake=.10 * math.exp(-t * 6))


def wrist(q, txt=None):
    """9 ... 10,009 ... 1,000,009 ... and then the scanner cannot say it"""
    t = q.u; T = (("9", 0), ("10,009", 3.0), ("1,000,009", 4.6), ("∞", 8.0)); s_ = [a for a, b in T if t >= b][-1]; i = [a for a, b in T].index(s_); split(3.2); f, s = girl((2.4, -3.1, 0), 0, 0, 0, 0); PF.mface(eyes="open", mouth="flat", brows="calm", look=(0, .3)); sh = P.bone_w(mia, "upperarm01.L"); arms(mia, 0, None, (sh + f * .19 - up * .19 + s * .17, sh - s * .6 + f * .1 - up * .22, s * .95 + up * .1, up * .9 + f * .3)); sc = TW["scan"]; sc.show(s_, ("#ffd23c", "#ffd23c", "#fff0b0", "#ffffff")[i]); sc.follow(f * .9 + up * .35, .78); c = sc.root.location.copy(); fl = math.exp(-(t - T[i][1]) * 7) if i else 0; L = []
    if i == 3:
        r = random.Random(int(t * 15)); L = [([c + f * .06 + Vector((r.uniform(-.05, .05), 0, r.uniform(-.04, .04))) + Vector((math.cos(a), 0, math.sin(a))) * d_ * r.uniform(.6, 1.2) for d_ in (.02, .07, .12, .18)], .0016, .9, 1) for a in [2 * math.pi * j / 9 + r.uniform(0, .5) for j in range(9)]]
    return B(time=.3, still=1, sunaz=160, cam=(c + f * (.62 - .10 * q.d) + up * .16 + s * .05, c + up * .02, 2, 44), light=L, shake=.02 * fl + (.02 if i == 3 else 0), ink=.9)


def kneels(q):
    """the strongest goes down on one knee before a little girl"""
    t = q.u; k = ss(t, .3, 1.3); split(1.0); elder((2.55, 1.5, 0), 0, 0, q.t, k); girl((2.4, -.9, 0), 180, q.t, 2 + 6 * (1 - k)); ring = eight(Vector((2.4, -.6, 2.05)), Vector((1, 0, 0)), 1.0)
    return B(time=q.t * .3, still=.3, cam=((-.1 + .3 * q.d, -4.5, .95), (2.75, 1.6, 1.12), 0, 30), nums=[(Vector((2.55, 1.5, 2.5 - .75 * k)), "50,000", 10000)], light=[(ring, .035, 1, 0)])


def opens(q):
    """he points up. The sky tears, ships come out until they cover the sun"""
    t = q.u; k = ss(t, .1, .7); split(.8); elder((2.3, 2.0, 0), 200, ss(t, 0, .4), q.t); calm(q.t, (-2.9, .6, 0), 182, 0, 0, None, BREEZE(t), chin=24); girl((-1.75, .2, 0), 180, q.t, 22); rip = []; r = random.Random(8); D = 189
    on = lambda a, e: Vector((math.sin(R(a)) * math.cos(R(e)), math.cos(R(a)) * math.cos(R(e)), math.sin(R(e)))) * D

    def tear(a0, e0, a1, e1, w, grow, amp, twigs):
        """a crack in glass: broken again and again at every size, thick in the middle, nothing at the tips"""
        off = [0.0, 0.0]; j = amp
        for _ in range(5): off = [v for x, y in zip(off, off[1:]) for v in (x, (x + y) / 2 + r.uniform(-1, 1) * j)] + [off[-1]]; j *= .56
        n = len(off) - 1; l = math.hypot(a1 - a0, e1 - e0); nx, ny = -(e1 - e0) / l, (a1 - a0) / l; P = [(a0 + (a1 - a0) * i / n + nx * o, e0 + (e1 - e0) * i / n + ny * o) for i, o in enumerate(off)]; m = n * grow
        for i in range(n):
            if i < m: wd = w * (.12 + .88 * math.sin(math.pi * min(1, (i + .5) / max(1, m))) ** .8) * (.75 + .5 * r.random()); rip.append(([on(*P[i]), on(*P[i + 1])], wd, 1, 2))
            else: r.random()
        for i in twigs:
            q0 = P[int(n * i)]; g = math.atan2(e1 - e0, a1 - a0) + r.choice((-1, 1)) * r.uniform(.5, 1.2); ln = l * r.uniform(.14, .30); st_ = r.getstate(); gr = min(1, max(0, (grow - i) * 3)); gr > 0 and tear(q0[0], q0[1], q0[0] + math.cos(g) * ln, q0[1] + math.sin(g) * ln, w * .38, gr, ln * .10, ()); r.setstate(st_)

    tear(-46, 27, 48, 32, 1.9, k, 7, (.12, .24, .33, .45, .52, .63, .74, .86)); tear(-10, 29, -24, 45, .9, k, 2.4, (.3, .6)); tear(13, 31, 25, 47, .9, k, 2.6, (.35, .7)); tear(30, 31, 45, 19, .7, k, 2.2, (.4,))
    for o, p, d_, L_ in TW["ships"]:
        u = ss(t, .35 + d_ * 1.6, 1.5 + d_ * 1.6); o.hide_render = u <= 0; o.location = p * 1.0 + Vector((0, 60 * (1 - u) * .3, 26 * (1 - u))) - Vector((0, 2.2 * t, 0)); o.scale = (L_ * (.25 + .75 * u),) * 3
    return B(time=q.t, dark=.55 * ss(t, .8, 3.2), cam=((-.5, -6.6 + .5 * q.d, .55), (.1, 9, 5.9), 0, 19), light=rip, shake=.03 + .05 * k * math.exp(-t))


def protect(q):
    """This time, I'll protect you"""
    t = q.u; split(.8); k = ss(t, .1, .7)
    for o, p, d_, L_ in TW["ships"]:
        o.hide_render = False; o.location = p - Vector((0, 9 + 2.0 * t, 2)); o.scale = (L_,) * 3
    girl((2.4, -.6, 0), 180, q.t, 14, k); calm(q.t, (3.35, -2.1, 0), 178, 0, 0, None, BREEZE(q.t), chin=10); g = ss(t, .8, 1.7); L = [(eight(Vector((2, 60, 27)), Vector((1, 0, 0)), 52, 160)[:max(2, int(161 * g))], 1.5, 1, 0)] if g > 0 else []
    return B(time=q.t, dark=.55, cam=((1.5 + .2 * q.d, -5.0 + .5 * q.d, .55), (2.75, 9, 4.6), 0, 21), light=L, shake=.02)


def trade(q):
    """from far away: two sparks race round the tower and the sky cracks where they meet"""
    t = q.u; V = [Vector(v) for v in ((-6, 0, 3), (9, -4, 9), (-13, 2, 15), (15, -2, 4), (-9, -8, -9), (12, -9, -20), (-2, -12, 12), (0, -9, 1))]; T = [0, .42, .80, 1.15, 1.46, 1.74, 2.0, 2.6]; at = lambda s, o: next(V[i].lerp(V[i + 1], ss(s, a, b)) + Vector((o * math.sin(math.pi * (s - a) / (b - a)) * 2.5, 0, o * math.sin(math.pi * (s - a) / (b - a)) * 3.5)) for i, (a, b) in enumerate(zip(T, T[1:])) if s <= b)
    split(.9); t = min(t, 2.58); L = []; hit = max([a for a in T[1:-1] if a <= t], default=None); i = T.index(hit) if hit else 0; d = t - hit if hit else 9
    for o, w in ((1, .30), (-1, .22)):
        tr = [at(max(0, t - .02 * j), o) for j in range(14)]; L += [(tr[j:j + 2], w * (1 - j / 14), 1 - j / 14, 1) for j in range(13)]
    fly(1.27, at(t, 1), 180 if i % 2 else 0, pitch=30); hero_eyes(1); alive.dress(q.t + 3, Vector((0, -3, 0)), long=1.7, wide=1.5); elder(tuple(at(t, -1) - Vector((0, 0, 1))), 40, 0, q.t); m = V[i]
    if d < .20:
        r = random.Random(i); L += [([m + Vector((math.cos(a), 0, math.sin(a))) * d_ * r.uniform(.7, 1.3) for d_ in (.6, 2, 4 + 14 * d, 7 + 30 * d)], .16 * (1 - d * 4), 1 - d * 4, 1) for a in [r.uniform(0, 6.28) for _ in range(11)]]
    r_ = B(time=q.t, cam=((-3 + 5 * q.d, -46, 4), (0, 0, 2.0), -5 + 10 * q.d, 24), light=L, shake=.35 * math.exp(-d * 9) if hit else 0, wave=[m, d * 1.4] if hit and .06 < d < .3 else None)
    n = int(round(d * 30))
    if hit and n < (6 if hit in (T[3], T[6]) else 3): r_.update(zap=[(m, 'ink', n + 1, 1)], light=[])
    elif hit: r_.update(zap=[(m, 'ring', d - .05, 1.3), (m, 'flare', math.exp(-d * 8), 1)])
    return r_


def hide(q):
    """I didn't come to take her. I came to hide her"""
    t = q.u; split(1.0); elder((2.55, 1.5, 0), 0, 0, q.t, 1); girl((2.4, -.35, 0), 180, q.t, 2)
    return B(time=q.t, cam=((3.15 - .12 * q.d, -1.55 + .15 * q.d, 1.42), (2.50, 1.5, 1.22), 0, 34))


O_ = dict(old=True)
CUT = [("arrive", scene(hero, CT[4], **O_), arrive, 3.4), ("clash", scene(hero, CT[4], **O_), clash, 1.4), ("trade", scene(hero, CT[4], **O_), trade, 2.6), ("splits", scene(hero, CT[4], **O_), splits, 2.4), ("stop", scene(hero, mia, CT[4], **O_), stop, 3.6), ("wrist", scene(mia, scan=True), wrist, 10.6), ("kneels", scene(mia, CT[4], **O_), kneels, 4.4), ("hide", scene(mia, CT[4], **O_), hide, 5.0), ("opens", scene(hero, mia, CT[4], old=True, ships=True), opens, 8.0), ("protect", scene(hero, mia, ships=True), protect, 5.0)]
SHOTS, STEP, END = timeline(CUT, ("arrive", "clash", "trade", "splits"))
