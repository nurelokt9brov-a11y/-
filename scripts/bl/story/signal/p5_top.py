"""Part two, the top of the tower above the clouds: the old one waits, both blows meet, the tower splits, Mia stops the sky,
her number has no end, the strongest kneels, ships cover the sun, she stands before her brother"""
from p5_hero import *
import p4_fall as PL, p4_face as PF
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


def ruins(sg, o):
    """what is left of the wall that stood on top: courses of big stones, broken off at every height"""
    from mathutils import noise
    r_ = random.Random(5 + sg); vs, fs, rc, cav = [], [], [], []; P_ = ((-.12, .42, 2.2), (.40, .80, 5.2), (.95, 1.20, 1.4)) if sg > 0 else ((-.45, -.10, 1.5), (.08, .56, 3.6), (.74, 1.04, 6.2))
    for a0, a1, h in P_:
        have = {}
        for c in range(int(h / .62) + 1):
            n = max(2, int((a1 - a0) * 7.1 / 1.25))
            for i in range(-1, n + 1):
                u = (i + .5 + .5 * (c % 2)) / n; top = h * (1 - abs(2 * u - .85) ** 1.6) * (.75 + .4 * noise.noise(Vector((u * 6, sg * 3.1, h))))
                win = h > 3 and abs(u - .42) < .55 / n and 2 <= c <= 3                 # a window; the stone over it lies on its sides
                if not 0 <= u <= 1 or (c + .6) * .62 > top + .62 * (c == 0) or (c and sum(abs(v - u) < .6 / n for v in have.get(c - 1, ())) < 1):      # nothing hangs in the air
                    continue
                have.setdefault(c, []).append(u)
                if win:
                    continue
                a = a0 + (a1 - a0) * u; ln = (a1 - a0) * 7.1 / n * .485; R0 = 6.95 - bite(0, a, sg) * .55 + r_.uniform(-.07, .07); tw = a + r_.uniform(-.03, .03); e, f = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(tw), math.cos(tw), 0)); g = Vector((math.cos(tw), math.sin(tw), 0)); b = len(vs); s_ = r_.uniform(.94, 1.03)
                for z in (0, 1):
                    for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                        p = e * R0 + g * x * .46 * s_ + f * y * ln * s_ + up * (c * .62 + z * .60 - .04) + Vector([r_.uniform(-.045, .045) for _ in range(3)]); vs.append(Vector((p.x * sg, p.y, p.z))); rc.append(p * .055); cav.append(.7)
                q = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]; fs += [tuple(b + k for k in (t if sg > 0 else t[::-1])) for t in q]
    me = bpy.data.meshes.new("ruin"); me.from_pydata([tuple(v) for v in vs], [], fs); me.update(); at = me.attributes.new("rc", "FLOAT_VECTOR", "POINT"); at.data.foreach_set("vector", [c for v in rc for c in v]); at = me.attributes.new("cav", "FLOAT", "POINT"); at.data.foreach_set("value", cav)
    at = me.attributes.new("rn", "FLOAT_VECTOR", "POINT"); at.data.foreach_set("vector", [c for n in me.vertices for c in (n.normal[0], n.normal[1], n.normal[2] * .42)]); me.materials.append(GI["ISLE0"].data.materials[0]); q = bpy.data.objects.new("ruin", me); COL.objects.link(q); q.parent = o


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
            a = -math.pi / 2 + math.pi * j / na; r = (RT - bite(0, a, sg)) * i / nr; ring = int(r / 1.35); gap = (r / 1.35) % 1 < .045; n = max(3, ring * 4 + 3); g2 = ((a / math.pi + .5) * n + ring * .37) % 1 < .012 * n / max(r, .6) + .008; T_[i][j] = put(max(0, r * math.cos(a)), r * math.sin(a), -.035 if gap or g2 else 0, .1 if gap or g2 else .7)
    for i in range(nr):
        for j in range(na):
            q(T_[i][j], T_[i + 1][j], T_[i + 1][j + 1], T_[i][j + 1])
    ny = 60; C_ = [[put(0, (radius(z, math.pi / 2) - bite(z, math.pi / 2 * (1 if j > ny / 2 else -1), sg)) * (2 * j / ny - 1), z, .35) for j in range(ny + 1)] for z in zs]      # broken inside
    for i in range(len(zs) - 1):
        for j in range(ny):
            q(C_[i][j], C_[i][j + 1], C_[i + 1][j + 1], C_[i + 1][j])
    me = bpy.data.meshes.new("half"); me.from_pydata([tuple(v) for v in vs], [], fs); me.update(); a = me.attributes.new("rc", "FLOAT_VECTOR", "POINT"); a.data.foreach_set("vector", [c for v in rc for c in v]); a = me.attributes.new("cav", "FLOAT", "POINT"); a.data.foreach_set("value", cav)
    nn = [(n.normal[0], n.normal[1], n.normal[2] * .42) for n in me.vertices]; a = me.attributes.new("rn", "FLOAT_VECTOR", "POINT"); a.data.foreach_set("vector", [c for n in nn for c in n]); me.materials.append(GI["ISLE0"].data.materials[0]); o = bpy.data.objects.new("half", me); COL.objects.link(o); ruins(sg, o); return o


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
    TW["R"], TW["L"] = half(1), half(-1); PL.cloak(); hood_dark(); mia_fix()
    for i, (k, x, y, z, w, a) in enumerate(((0, -70, 118, -6, 3.0, 20), (1, -40, 170, 4, 2.6, 140), (2, 88, 150, 12, 3.4, 60), (1, -88, 76, -18, 1.7, 250), (0, 84, 90, -14, 1.7, 200), (1, 40, 185, -4, 3.0, 90))):
        isle(k, (x, y, z), w, a)
    r = random.Random(3); GI["cr"] = [(bpy.data.objects.new("crumb", rock_bit(i)), Vector((r.uniform(-9, 9), r.uniform(-6, 6), r.uniform(-4, 4))), r.uniform(0, 1.8), r.uniform(-2, 2), r.uniform(.35, 1.5)) for i in range(34)]; [COL.objects.link(q[0]) for q in GI["cr"]]; fleet(); TW["scan"] = Scanner(mia, "L", 1.05, "mscan"); across(TW["scan"])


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
B = lambda **k: dict(dict(grade="epic", ink=.8, sunaz=8, sea=-17, mist=FARM, nums=[], shake=0), **k)


def arrive(q):
    """the tower over the clouds, the old one waits, the boy comes down"""
    t = q.t; elder((-3.2, 2.6, 0), 51, 0, t); calm(t, (2.8, -2.2, 0), 231, 0, 0, None, BREEZE(t), chin=0); e = q.d
    return B(time=t, cam=((-20 + 3 * e, -29 + 3 * e, 3.4 - .8 * e), (1.0, 4, .6), 0, 25), nums=[(Vector((-3.2, 2.6, 2.35)), "50,000", 10000), (top(hero), "10,000", 10000)])


def clash(q):
    """both blows meet: ring, light, and the floor breaks between them"""
    t = q.u; h = ss(t, 0, .22) ** 2; d = max(0, t - .22); x = 1.02; elder((0, .92, 0), 0, 1, q.t); y0 = -4.0 + (4.0 - x + .72) * h; fly(1.10 + min(.27, t * .8), (-.10, y0 - .08, 1.02), 180); hero_eyes(1); alive.dress(q.t + 3, Vector((.4, -3.2, .3)), long=1.7, wide=1.5); m = Vector((0, .30, 1.42)); crumbs(m - up * 1.4, d, .35, k_=.16); split(.9 * ss(d, .10, .8)); c = Vector((6.4 + .5 * q.d, -2.4, .75))
    r_ = B(time=q.t, sunaz=-66, cam=(c, (0, .1, 1.20), 3, 30), light=lights(1, 1, c, *body_axes_()), shake=.14 * math.exp(-d * 4) if d > 0 else 0, wave=[m, d * .9] if d > .12 else None)
    if 0 < d <= .13:
        r_.update(bw=[m, int(d > .06)], light=[])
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
    for a0, e0, a1, e1, w in ((-46, 25, 48, 33, 1.5), (-12, 29, -26, 44, .7), (14, 30, 24, 46, .7), (30, 32, 44, 20, .5)):
        n = 16; rip.append(([Vector((math.sin(R(a)) * math.cos(R(e)), math.cos(R(a)) * math.cos(R(e)), math.sin(R(e)))) * D for a, e in [(a0 + (a1 - a0) * i / n + r.uniform(-1, 1) * 1.6, e0 + (e1 - e0) * i / n + r.uniform(-1, 1) * 1.8) for i in range(max(2, int(n * k) + 1))]], w * 1.6, k, 2))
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
    if hit in (T[3], T[6]) and d < .06: r_.update(bw=[m, int(d > .03)], light=[])
    return r_


def hide(q):
    """I didn't come to take her. I came to hide her"""
    t = q.u; split(1.0); elder((2.55, 1.5, 0), 0, 0, q.t, 1); girl((2.4, -.35, 0), 180, q.t, 2)
    return B(time=q.t, cam=((3.15 - .12 * q.d, -1.55 + .15 * q.d, 1.42), (2.50, 1.5, 1.22), 0, 34))


O_ = dict(old=True)
CUT = [("arrive", scene(hero, CT[4], **O_), arrive, 3.4), ("clash", scene(hero, CT[4], **O_), clash, 1.4), ("trade", scene(hero, CT[4], **O_), trade, 2.6), ("splits", scene(hero, CT[4], **O_), splits, 2.4), ("stop", scene(hero, mia, CT[4], **O_), stop, 3.6), ("wrist", scene(mia, scan=True), wrist, 10.6), ("kneels", scene(mia, CT[4], **O_), kneels, 4.4), ("hide", scene(mia, CT[4], **O_), hide, 5.0), ("opens", scene(hero, mia, CT[4], old=True, ships=True), opens, 8.0), ("protect", scene(hero, mia, ships=True), protect, 5.0)]
SHOTS, STEP, END = timeline(CUT, ("clash", "trade", "splits"))
