"""Part 2, 12.05 - 26.0 s: the old quarry at night. One ton rolls like a ball, ten tons go over his head, the cliff disappears"""
from stage import *
from hall_set import lathe
import street_set as ST
from street_set import walk_pose, stand_pose, NPH, untwist
G_ = {}; BL = []; HITQ = 21.02; SCALE = {}


def height(x, y):
    """floor of the pit, then terraces cut into the hill"""
    d = max(0, abs(x) - 9.5, -y - 13) ; k = int(d / 4.2 + .999) if d > 0 else 0; return min(k, 5) * 2.6 + .10 * math.sin(x * 1.3 + y) * math.cos(y * 1.1) * (d <= 0)


def rock(name, c, r, mat, seed, sub=4, amp=.16):
    """a big faceted boulder"""
    from mathutils import noise
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1); rr = random.Random(seed); pl = [(Vector((rr.gauss(0, 1), rr.gauss(0, 1), rr.gauss(0, 1))).normalized(), rr.uniform(.80, .95)) for _ in range(16)]
    for v in bm.verts:
        n = v.co.normalized(); k = 1.0
        for a, d in pl:                                                      # cut flat faces into the ball
            c_ = n.dot(a)
            if c_ > .05:
                k = min(k, d / c_)
        v.co = n * k * (1 + .02 * noise.noise(n * 5 + Vector((seed, 0, 0))))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat); o = bpy.data.objects.new(name, me); COL.objects.link(o); o.scale = (r,) * 3; o.location = c; o["r"] = r; return o


def boulder(name, r, mats, seed, n=30):
    """a heavy broken stone: large flat planes, worn edges, a few chips"""
    rr = random.Random(seed); bm = bmesh.new()
    for i in range(n):
        z = 1 - 2 * (i + .5) / n; a = i * 2.39996 + rr.uniform(-.35, .35); c = math.sqrt(1 - z * z); bm.verts.new(Vector((c * math.cos(a), c * math.sin(a) * .94, z * .92)) * rr.uniform(.86, 1.05))
    h = bmesh.ops.convex_hull(bm, input=bm.verts); bmesh.ops.delete(bm, geom=[g for g in h["geom_interior"] if isinstance(g, bmesh.types.BMVert)], context="VERTS"); bmesh.ops.dissolve_limit(bm, angle_limit=R(9), verts=bm.verts, edges=bm.edges); bmesh.ops.bevel(bm, geom=bm.edges[:], offset=.014, segments=1, affect="EDGES", profile=.5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.smooth = False; f.material_index = (0, 0, 2)[rr.randrange(3)]
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); [me.materials.append(m) for m in mats]; o = bpy.data.objects.new(name, me); COL.objects.link(o); o.scale = (r,) * 3; o["r"] = r; return o


def build(need):
    s_ = sun((.55, .62, -.60), 3.2); s_.data.angle = .01; G_["sun"] = s_; noshadow = lambda o: (setattr(o, "visible_shadow", False), o)[1]
    ST.noshadow = ST.RS.noshadow = ST.HS.noshadow = noshadow; r = random.Random(5); st_ = [M(c, shade=s, blotch=.45, bscale=.7, mix2=m) for c, s, m in (("#a99c96", "#5d5478", "#b9aba0"), ("#9c9092", "#544c70", "#aea09c"), ("#b3a598", "#665a7c", "#c2b3a4"), ("#93888e", "#4e476a", "#a3979a"))]; G_["st"] = st_
    fl = M("#9a8e8c", shade="#524a6c", blotch=.6, bscale=.35, mix2="#aa9c96", rough_edge=.04); n = 70; g_ = [(-70 + 2 * i, -45 + 2 * j) for j in range(80) for i in range(n + 1)]; mesh("floor", [(x, y, .05 * math.sin(x * .7) * math.cos(y * .9)) for x, y in g_], [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(79) for i in range(n)], fl)
    def side(sg):                                                            # cut blocks: four steps up on both sides
        for k in range(4):
            y = -24
            while y < 46:
                w = r.uniform(2.2, 4.6); x = 9.5 + 4.0 * k + r.uniform(-.25, .25); h = 2.5 + r.uniform(-.12, .15); box("bl", (sg * (x + 6), y + w / 2, 2.55 * k + h / 2 - .1), (12, w - .07, h), r.choice(st_), (0, 0, R(r.uniform(-1.6, 1.6))), bev=.10); y += w
    for sg in (-1, 1):
        o = bpy.data.objects.new("s", ST.grab(lambda: side(sg), "side%d" % sg)); COL.objects.link(o)
    def cliff():                                                             # the wall that will be gone
        z = 0; below = [(-99, 99)]
        while z < 15:
            h = r.uniform(1.5, 2.3); x = -13.5 + r.uniform(-1, 0); row = []
            while x < 13.5:
                w = r.uniform(1.3, 4.0)
                if r.random() < (z - 8) * .11 * (z > 9) or sum(max(0, min(x + w, b) - max(x, a)) for a, b in below) < .93 * w:      # nothing may hang in the air
                    x += w; continue
                row.append((x, x + w))
                o = box("cliff", (x + w / 2, 17.2 + .28 * z + r.uniform(-.55, .55) * (z > 3), z + h / 2), (w - .05, 4.4, h - .05), r.choice(st_), (R(r.uniform(-1.5, 1.5)), 0, R(r.uniform(-2, 2))), bev=.09); BL.append((o, o.location.copy(), o.rotation_euler.copy(), Vector((r.uniform(-1, 1), r.uniform(.1, 1), r.uniform(.1, 1))), r.uniform(-4, 4))); x += w
            z += h; below = row
    cliff(); hill = M("#6d6486", shade="#433c62", blotch=.4, bscale=.1)
    for i, (x, y, w, h) in enumerate(((-52, 95, 40, 17), (46, 100, 46, 21), (0, 120, 60, 10), (-20, 112, 30, 13), (22, 116, 34, 12))):                       # far hills and the lights of the city behind the cliff
        o = S.cloud("hill%d" % i, (x, y, -6), w * .42, 9, hill, random.Random(i), .5, (1.2, .3, .15)); noshadow(o)
    lit, tw = K.flat("cl_lit", "#ffd98a"), M("#4d4a78", shade="#38345e", blotch=.1)
    for i in range(46):
        x = r.gauss(0, 15); h = r.uniform(4, 9) + 15 * math.exp(-(x / 7) ** 2) * r.random(); w = r.uniform(1.6, 3); c = Vector((x, 78 + r.uniform(-6, 6), 0)); noshadow(box("cty", (c.x, c.y, h / 2), (w, w, h), tw))
        for j in range(int(h * 1.6)):
            noshadow(box("cwin", (c.x + r.uniform(-.4, .4) * w, c.y - w / 2 - .02, r.uniform(1.2, h - .5)), (.22, .02, .32), lit))
    wood, iron = M("#8a6248", shade="#4c3654"), M("#5a5870", shade="#38345a"); 
    for p, rz, k in (((-6.6, 6.5, 0), 24, 1), ((6.9, -4.5, 0), -60, 1)):       # an old crane post and an ore cart
        c = Vector(p); box("cart", c + Vector((0, 0, .82)), (1.9, 1.15, .85), iron, (0, 0, R(rz)), bev=.05); [cyl("wh", c + Matrix.Rotation(R(rz), 3, "Z") @ Vector((a, b, .24)), .24, .10, wood, (R(90), 0, R(rz)), 18) for a in (-.6, .6) for b in (-.5, .5)]
        [rock("ore", c + Vector((q * .42 - .4, .1 * (-1) ** q, 1.30)), .30, st_[q], q + 3, 3) for q in range(3)]
    c = Vector((-7.6, 11.5, 0)); box("cr1", c + up * 3.2, (.34, .34, 6.4), wood); box("cr2", c + Vector((1.5, 0, 6.2)), (4.6, .26, .26), wood); box("cr3", c + Vector((.8, 0, 5.4)), (.16, .16, 2.3), wood, (0, R(48), 0)); tube_(c + Vector((3.4, 0, 6.1)), c + Vector((3.4, 0, 3.3)), iron); lathe("lampq", [(.0, 0), (.26, .04), (.12, .30), (.0, .32)], c + Vector((3.4, 0, 3.0)), iron); noshadow(cyl("lq", c + Vector((3.4, 0, 3.02)), .19, .05, K.flat("lampl", "#ffe2a0"), n=20)); G_["lamp"] = c + Vector((3.4, 0, 3.0))
    for i in range(26):
        x, y = r.uniform(-9, 9), r.uniform(-12, 14)
        if abs(x) > 3.4:
            rock("peb%d" % i, (x, y, .1), r.uniform(.12, .42), r.choice(st_), i, 2)
    bm_ = [M("#a39a9c", shade="#4f4870", blotch=.5, bscale=1.4, mix2="#b4a9a4"), M("#c9bfc2", shade="#6f6690", blotch=.3), M("#958c92", shade="#474067", blotch=.5, bscale=1.4, mix2="#a59b9c")]; G_["r1"], G_["r5"], G_["r10"] = boulder("rock1", .80, bm_, 11, 46), boulder("rock5", 1.75, bm_, 22, 54), boulder("rock10", 2.1, bm_, 35, 60); G_["dust"] = Rubble(34, M("#d6ccd6", shade="#9a8fb2"), .20, "dust", 3, True); G_["big"] = Rubble(60, M("#d0c4cc", shade="#8f84aa"), 1.15, "dustb", 8, True); G_["rub"] = Rubble(70, st_[0], .42, "rub", 4); G_["scan"] = Scanner(hero, "L", 1.0)
    G_["wall"] = Rubble(64, M("#cfc3cf", shade="#8b80a8"), 3.2, "dustw", 12, True); G_["fly"] = Rubble(46, st_[1], 1.05, "fly", 9); pf = [puff("ring", 300 + j, M("#d6cad4", shade="#8f84ac")) for j in range(4)]; G_["ring"] = []
    for i in range(64):
        o = bpy.data.objects.new("ringp", pf[i % 4]); COL.objects.link(o); o.visible_shadow = False; o.hide_render = True; G_["ring"].append((o, 2 * math.pi * (i + r.uniform(-.4, .4)) / 64, r.uniform(.8, 1.35), r.uniform(.88, 1.06)))
    ck = K.flat("crackm", "#1c1838"); G_["ck"] = []; rc = random.Random(77)
    for j in range(15):                                                      # the floor bursts from his feet: jagged dark strips
        a = R(-172 + 24 * j + rc.uniform(-6, 6)) + math.pi; ln = rc.uniform(8, 20); w0 = rc.uniform(.10, .26); n = int(ln / .55); p, dr, pts = Vector((0, 0)), a, []
        for i in range(n):
            pts.append(p.copy()); dr = a + rc.uniform(-.55, .55); p = p + Vector((math.cos(dr), math.sin(dr))) * .55
        vs = []; [vs.extend([(c.x - math.sin(a) * w, c.y + math.cos(a) * w, 0), (c.x + math.sin(a) * w, c.y - math.cos(a) * w, 0)]) for i, c in enumerate(pts) for w in [w0 * (1 - i / n) ** .8 * rc.uniform(.5, 1.3) + .012]]
        o = mesh("ckf", vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n - 1)], ck); o.location = (0, 13.9, .075); o.visible_shadow = False; o.hide_render = True; G_["ck"].append(o)


def cracks(k, at=(0, 13.9)):
    for o in G_["ck"]:
        o.location = (*at, .075)
        o.hide_render = k <= 0; o.scale = (max(k, .001), max(k, .001), 1)


def ring(t):
    """a wall of dust running outwards over the whole pit and its terraces"""
    d = 5 + 40 * (1 - math.exp(-max(0, t) * 1.35))
    for o, a, z, v in G_["ring"]:
        o.hide_render = t <= 0
        if t > 0:
            x, y = d * v * math.cos(a), 15 + d * v * math.sin(a); k = z * (1.0 + 2.2 * min(1, t * 1.3)); o.location = (x, y, height(x, y) + k * .5); o.scale = (k * 1.15, k * 1.15, k); o.rotation_euler = (0, 0, a + t)


def tube_(a, b, m):
    from room_set import tube
    return tube("rope", [a, b], .025, m)


def base(**k):
    sk = Vector((-26, 100, 46)); return dict(dict(grade="night", moon=sk, lamp=G_["lamp"], ink=.8), **k)


def s0(*rk):
    def f():
        show(hero); [G_[k].off() for k in ("dust", "big", "rub", "wall", "fly")]; cracks(0); ring(0)
        for k in ("r1", "r5", "r10"):
            G_[k].hide_render = k not in rk
        for o, p, e, *_ in BL:
            o.hide_render = False; o.location = p; o.rotation_euler = e
    return f


def scan(show_, txt="0", out=None, col="#ff5a4a"):
    for o in G_["scan"].root.children_recursive:
        o.hide_render = not show_
    if show_:
        [setattr(o, "rotation_euler", (0, R(90), 0)) for o in G_["scan"].root.children if "band" not in o.name]; G_["scan"].show(txt, col); G_["scan"].follow(out, .84)


def enter(q):
    """alone between the cut walls"""
    n = q.n; walk_pose(hero, n % NPH / NPH, "walk", (.4, -5.2 + 1.44 / NPH * n, 0), 180, headw=1.0); face(hero, eyes="calm", brows="calm", smile=0, look=(0, 0)); scan(False)
    return base(cam=((-3.6 + .5 * q.d, -15.4 + 1.2 * q.d, 4.6 - .5 * q.d), (.6, 8, 4.3 - .4 * q.d), -1.5, 23), nums=[(top(hero), "0", 3)], ink=.55)


def push_pose(x, yaw, k, one=False, low=0):
    """leaning into the stone: k = effort 0..1"""
    d = {"upperleg01__L": (-40 - 14 * k, 0, -5), "lowerleg01__L": (44 + 14 * k, 0, 0), "upperleg01__R": (18 + 12 * k, 0, 6), "lowerleg01__R": (14, 0, 0), "foot__R": (-26, 0, 0), "spine05": (12 + 9 * k + low, 0, 0), "spine03": (8 + 6 * k + low, 0, 0), "head": (-16 - 6 * k, 0, 0)}
    if one:
        d.update({"upperleg01__L": (-16, 0, -5), "lowerleg01__L": (18, 0, 0), "upperleg01__R": (8, 0, 6), "foot__R": (-8, 0, 0), "spine05": (4, 0, -8), "spine03": (2, 0, -12), "head": (-2, 0, 14)})
    pose(hero, x, yaw, d, None, headw=1.0); return P.fwd(yaw), P.side_r(yaw)


def roll(o, x0, dist, y=0.0):
    o.location = (x0 + dist, y, o["r"] * .90); o.rotation_euler = (0, dist / o["r"], 0)


def touch(o, p, d):
    """where a hand coming from p in the direction d meets the stone"""
    m = o.matrix_world.inverted(); ok, c, *_ = o.ray_cast(m @ p, (m.to_3x3() @ d).normalized()); return o.matrix_world @ c if ok else p + d * .5


def shove(t, o, x0, y, T0, T1, T2, hz, deep, gow, keep=False, up_=0):
    """a whole body push along +x. T0 the palms hit the stone, until T1 he strains and it only rocks, then it breaks loose and he drives after it till T2"""
    ln = T2 - T1; ks = [T0 - .24, T0 - .08, T0, T0 + .5 * (T1 - T0), T1, T1 + .30 * ln, T1 + .62 * ln, T2]; K_ = lambda *v: kf(t, list(zip(ks, v))); st = ss(t, T0, T0 + .12) * (1 - ss(t, T1, T1 + .12)); tb = lambda a, b: st * (.6 * math.sin(t * 57 + a) + .4 * math.sin(t * 35 + b)); gone_ = gow * max(0, t - T1) ** 1.7; near = keep and t > T1
    roll(o, x0, gone_ + .04 * st * math.sin((t - T0) * 13) * ss(t, T0, T1), y); bpy.context.view_layer.update(); le = K_(20, 42, 50, 64, 72, 66, 68 if keep else 48, 66 if keep else 28) + deep
    lt, lk, rt, rk = K_(-26, -56, -66, -78, -84, -4, 30, -70 if keep else -20), K_(22, 52, 66, 80, 84, 26, 14, 72 if keep else 26), K_(6, 18, 26, 32, 40, -50, -80, 36 if keep else 14), K_(18, 32, 22, 14, 2, 76, 78, 8 if keep else 18)
    for n_ in range(4 if t < T1 + .01 else 1):
        d = {"upperleg01__L": (lt, 0, -6), "lowerleg01__L": (lk, 0, 0), "foot__L": (max(-40, min(12, -(lt + lk))), 0, 0), "upperleg01__R": (rt, 0, 7), "lowerleg01__R": (rk, 0, 0), "foot__R": (max(-42, min(12, -(rt + rk) + 6)), 0, 0),
             "spine05": (le * .5 + tb(0, 1), 0, K_(8, -6, 0, 5, -3, -8, 8, -5)), "spine03": (le * .40 + 1.2 * tb(3, 2), K_(-14, -6, 0, 3, 0, 8, -8, 6), K_(-5, 0, 2, -3, 2, 5, -4, 2)), "neck01": (-6, 0, 0), "head": (K_(-14, -24, -22, -10, -16, -36, -32, -34 if keep else -16) - up_ + 1.5 * tb(1, 5), 0, 3 * tb(2, 2))}
        pose(hero, (x0 - 3, y, 0), 90, d, None, headw=1.0); dz = P.bone_w(hero, "foot.L").z - P.bone_w(hero, "foot.R").z
        if t >= T1 + .01 or dz < .02:
            break
        lt += dz * 62; lk -= dz * 62                                         # both soles stay on the ground
    f, s = P.fwd(90), P.side_r(90); shd = [P.bone_w(hero, "upperarm01." + q) for q in "LR"]; c0 = (shd[0] + shd[1]) / 2; reach = K_(.80, .58, .46, .42, .46, .48, .50, .48 if keep else .95) + .006 * up_ * (t < T1); far = Vector((x0 - 4, y, hz)); con = touch(o, far, f); hero.location.x += (con.x if keep or t < T1 else min(con.x, x0 - .2 + .55 * (T2 - T1))) - reach - c0.x; bpy.context.view_layer.update(); tg = {}
    for sd, g in (("R", 1), ("L", -1)):
        sh = P.bone_w(hero, "upperarm01." + sd); on_ = touch(o, far + s * g * .20 + up * .04 * g, f) - f * .10; free = sh + f * K_(.30, .42, .4, .4, .4, .46, .46, .40) + up * K_(.05, .0, 0, 0, 0, -.10, -.12, -.22) + s * g * .04; w = ss(t, T0 - .08, T0) * (1 if keep else 1 - ss(t, T1 + .42 * ln, T1 + .75 * ln)); tg[sd] = (free.lerp(on_, w), sh + s * g * K_(.6, .7, .8, .8, .7, .5, .5, .5) - up * .6 - f * .25, up * (.85 - .35 * (1 - w)) + f * (.45 + .4 * (1 - w)) - s * g * .1, -s * g + f * .2)
    arms(hero, 90, tg["R"], tg["L"]); scan(False); a = t - T1; ft = P.bone_w(hero, "foot.R"); G_["foot"] = ft.copy(); r_ = o["r"]
    G_["dust"].at(a, (x0 - .5 * r_, y, .05), 6 + 2 * r_, 1.4 + r_, (180, 80), life=1.2) if a > 0 else G_["dust"].at((t - T0) % .3 + .03, (ft.x, ft.y, .02), 2.6, .8, (180, 50), life=.35) if t > T0 else G_["dust"].off()
    G_["big"].at(a, (x0 + .5, y + 1.3, .1), 5.0 * r_, .8 * r_, (20, 150), life=2.0) if a > 0 and r_ > 1 else G_["big"].off(); G_["rub"].at(a, (x0 - .3 * r_, y, .1), 5, 3.4, (180, 95), life=2); [setattr(r2[0], "scale", r2[0].scale * (.16 + .06 * (n_ % 4))) for n_, r2 in enumerate(G_["rub"].o) if not r2[0].hide_render]; cracks((.10 * ss(t, T0, T1) + .06 * ss(t, T1, T1 + .1)) * r_, (x0 - .1, y))
    grit = T0 <= t < T1; face(hero, eyes="strain" if t < T1 + .5 * ln or keep else "wide", brows="hard" if T0 - .05 < t and (keep or t < T1 + .4 * ln) else "down" if t < T1 else "up", mouth=-1 if grit else -2 if t >= T1 and (keep or t < T1 + .4 * ln) else 0, smile=0, look=(0, .1)); return a


def push1(q):
    """one ton: he throws himself against it, it rocks, then it runs away from him"""
    t = q.t; a = shove(t, G_["r1"], 0, 0, 14.50, 15.05, 15.95, .92, 4, 2.9); e = ss(t, 15.05, 15.9)
    return base(cam=((-.55 + .7 * e, -4.35 + .1 * q.d, .72), (-.22 + .72 * e, 0, .92), 1.5, 29), labels=[(G_["r1"].location + up * .98, "1 TON", "#ffd564", 58)] if t < 15.7 else [], wave=[Vector((-.6, 0, .9)), a * .9] if 0 <= a < .4 else None)


def ball(q):
    """it runs like a ball, towards us; he looks at his own hands"""
    u = q.u; o = G_["r1"]; y = -.2 - 3.7 * u; hop = abs(math.sin(u * 5.2)) * .30 * math.exp(-u * .9); o.location = (1.35, y, o["r"] * .88 + hop); o.rotation_euler = (3.7 * u / o["r"], .3, 0); w = ss(u, .55, .95); f, s = push_pose((-.2, 1.7, 0), 0, 0, True); L_, R_ = P.bone_w(hero, "upperarm01.L"), P.bone_w(hero, "upperarm01.R"); c = (L_ + R_) / 2
    arms(hero, 0, *[((c + f * .33 - up * .30 + s * g * .13).lerp(P.bone_w(hero, "upperarm01." + sd) - up * .46 + f * .12 + s * g * .10, 1 - w), P.bone_w(hero, "upperarm01." + sd) + s * g * .55 - up * .6 - f * .2, f * .75 + up * .35 - s * g * .2, s * g + up * .3) for sd, g in (("R", 1), ("L", -1))]); S.turn(hero, "head", Matrix.Rotation(R(17 * w), 3, "X")); face(hero, eyes="wide", brows="up", smile=.2 + .3 * w, look=(.3 - .3 * w, -.2 - .5 * w)); scan(False); G_["dust"].at((u * 1.65) % .6, (.9, -.2 - 3.7 * (u // .6048) * .6048, .05), 1.2, .3, life=.35)
    return base(cam=((-.75 + .1 * q.d, -3.6, .95), (.10, .9, 1.22), -2, 29))


def five(t, up_=0, hz=1.04):
    return shove(t, G_["r5"], .6, 0, 17.50, 18.32, 18.74, hz, 2, 4.2, True, up_)


def push5(q):
    """five tons: the stone is twice his height. He lies against it with the whole body"""
    five(q.t); return base(cam=((-1.7 + .2 * q.d, -6.3 + .3 * q.d, .62), (-.15, 0, 1.52), 2.5, 25), labels=[(G_["r5"].location + up * 1.62 - Vector((0, .6, 0)), "5 TONS", "#ffd564", 66)])


def foot5(q):
    """close: the back foot digs itself into the ground"""
    five(q.t); w = G_["foot"]; return base(cam=((w.x - .72, w.y - 1.12, .17), (w.x + .30 - .05 * q.d, w.y, .24), -4, 34), ink=1.0, shake=.006)


def face5(q):
    """close: teeth"""
    five(q.t, 34, .80); S.turn(hero, "head", Matrix.Rotation(R(-40), 3, "Z")); bpy.context.view_layer.update(); h = P.bone_w(hero, "head"); return base(cam=(h + Vector((.62 - .05 * q.d, -1.50 + .16 * q.d, -.12)), h + Vector((.12, 0, .10)), 5, 36), ink=1.0, shake=.008)


def go5(q):
    """it gives way: he drives it before him in a cloud of dust"""
    a = five(q.t); e = q.d; return base(cam=((-2.7 + .7 * e, -5.6, .42), (.05 + .65 * e, 0, 1.42), -3, 24), wave=[Vector((-1.0, 0, 1.2)), a * 1.2] if a >= 0 else None)


def lift10(q):
    """ten tons: crouched under it, it will not move; the legs drive, it shakes, the arms push it out over his head"""
    u = q.u; K_ = lambda *v: kf(u, list(zip((0, .28, .62, .90, 1.08, 1.6), v))); th, kn, le, hd = K_(-98, -102, -52, -30, -16, -12), K_(118, 124, 70, 44, 20, 14), K_(27, 31, 24, 6, -5, -3), K_(26, 30, 14, -2, -16, -13); tr = (.4 + .6 * ss(u, .1, .5)) * (1 - .8 * ss(u, 1.0, 1.35)); sh_ = lambda a, b: tr * (.6 * math.sin(u * 61 + a) + .4 * math.sin(u * 37 + b)); sw = K_(0, 2, -4, 5, -1, 0)
    d = {"upperleg01__L": (th + 1.6 * sh_(0, 1), 0, -15), "lowerleg01__L": (kn, 0, 0), "foot__L": (-(th + kn), 0, 0), "upperleg01__R": (th + 6 + 1.6 * sh_(3, 2), 0, 15), "lowerleg01__R": (kn - 4, 0, 0), "foot__R": (-(th + kn) - 2, 0, 0), "spine05": (le * .5, 0, sw * .6), "spine03": (le * .5 + 1.4 * sh_(5, 1), 0, sw * .4), "head": (hd, 0, 2 * sh_(2, 4))}
    pose(hero, (0, 0, 0), 24, d, None, headw=1.0); ft = (P.bone_w(hero, "foot.L") + P.bone_w(hero, "foot.R")) / 2; hero.location.x -= ft.x; hero.location.y -= ft.y; bpy.context.view_layer.update(); f, s = P.fwd(24), P.side_r(24); c = (P.bone_w(hero, "upperarm01.L") + P.bone_w(hero, "upperarm01.R")) / 2
    a_ = K_(.20, .20, .24, .36, .53, .56); top_ = P.bone_w(hero, "head", True); z = max(c.z + a_, top_.z + .10) + .008 * sh_(1, 7); ct = Vector((c.x, c.y, 0)) * .55 - f * K_(.16, .16, .10, .03, 0, 0); side_ = K_(.46, .46, .42, .36, .31, .31)
    arms(hero, 24, *[(Vector((c.x, c.y, z - .05)) + s * g * side_ + f * .10, P.bone_w(hero, "upperarm01." + sd) + s * g * .9 - up * .35 - f * .15, up * .25 - f * .55 + s * g * .5, -s * g + up * .1) for sd, g in (("R", 1), ("L", -1))]); o = G_["r10"]; o.rotation_euler = (.2 + R(1.2 * sh_(4, 4)), .4 + R(sw * .8), .1); bpy.context.view_layer.update(); lo = min((o.matrix_world.to_3x3() @ v.co).z for v in o.data.vertices); o.location = (ct.x, ct.y, z - lo)
    face(hero, eyes="strain" if u < 1.08 else "open", brows="hard" if u < 1.1 else "up", mouth=-1 if u < .75 else -2 if u < 1.08 else 0, smile=0 if u < 1.08 else .5, look=(0, .3 if u < .9 else .7)); scan(False); cracks(.035 + .10 * ss(u, .2, .75) + .05 * ss(u, 1.0, 1.1), (0, 0)); G_["dust"].at(u - 1.02, (0, 0, .05), 4.2, .7, life=.9) if u > 1.02 else G_["dust"].off(); G_["rub"].at(u - .22, (ct.x, ct.y + .35, z + .35), 2.2, .5, (90, 105), life=2) if u > .22 else G_["rub"].off(); [(setattr(r_[0], "scale", r_[0].scale * (.16 + .03 * (n_ % 4))), setattr(r_[0].location, "z", r_[0].location.z + .5 * math.sin(n_ * 2.4) * (r_[0].location.z > .4)), n_ % 5 and setattr(r_[0], "hide_render", True)) for n_, r_ in enumerate(G_["rub"].o)]
    return base(cam=((-1.8 + .25 * q.d, -4.9 + .1 * q.d, .40), (.04, 0, 1.55 + .45 * ss(u, .3, 1.05)), -2.5, 23), labels=[(o.location + up * .2 - Vector((0, 1.9, 0)), "10 TONS", "#ffd564", 70)], ink=.85)


def wind(q):
    """one step in front of the wall, one punch"""
    t = q.t - HITQ; strike(hero, (.0, 13.75, 0), 180, t, (-.12, 14.72, 1.42)); face(hero, eyes="narrow" if t < -.25 else "open", brows="down", smile=0, look=(0, 0)); scan(False); G_["dust"].off(); crackit(t); cracks(.22 * ss(t, 0, .2))
    return base(cam=((-3.75 + .35 * q.d, 13.05 + .1 * q.d, 1.02), (-.05, 14.0, 1.42), 2.5, 28), wave=[Vector((-.12, 14.7, 1.42)), t * 1.6] if t >= -.01 else None)


def crackit(t):
    """the first moments: the blocks jump apart from the fist"""
    for o, p, e, v, z in BL:
        d = (p - Vector((-.1, 15, 1.4))).length; a = max(0, t - d * .018); j = min(a * 5, .5) if t > 0 else 0; o.location = p + Vector((v.x * .25, .9, v.z * .16)) * j; o.rotation_euler = (e.x + .05 * z * j, e.y + .04 * z * j, e.z + .03 * z * j)


def fly_wall(t):
    u = t + .10
    for i, (o, p, e, v, z) in enumerate(BL):
        d = p - Vector((-.1, 13.5, 1.4)); a = max(0, u - d.length * .016); sp = 46 / (1 + .10 * d.length); dr = Vector((d.x * .05 + v.x * .35, 1.0, .16 + .26 * v.z))
        if i % 6 == 0 and p.z > 5 and abs(p.x) > 3:                          # some come back over his head
            dr = Vector((d.x * .06 + v.x * .1, -.62, .30 + .2 * v.z))
        o.location = p + dr * sp * a - up * 5.2 * a * a; o.rotation_euler = (e.x + z * a, e.y + z * .8 * a, e.z + z * .5 * a); o.hide_render = o.location.z < -3 or o.location.y < -9


def still(t):
    strike(hero, (.0, 13.75, 0), 180, max(0, t), (-.12, 14.72, 1.42), back=lambda x: Vector((-.12, 14.72, 1.42)) - up * .10 * ss(x, .8, 2.2)); scan(False)


def gone(q):
    """close behind him: the wall bursts, stones come back over his head, the floor breaks up to the camera"""
    t = q.t - HITQ; fly_wall(t); still(t); G_["dust"].off(); G_["big"].at(t - .05, (0, 16.2, .2), 24, 5.0, (90, 100), life=2.6); G_["wall"].at(t - .02, (0, 21, .5), 40, 24, (90, 105), life=3.4); G_["rub"].at(t, (0, 15.2, 1.4), 13, 7, (90, 85), life=2.6); G_["fly"].at(t, (0, 16.5, 3.0), 15, 8, (-90, 88), life=2.6); cracks(.25 + .75 * ss(t, .1, .7)); w = Vector((-.1, 15, 3))
    return base(cam=((-1.55 + .25 * q.d, 7.6 - .9 * q.d, .72 + .15 * q.d), (.55, 17, 4.0), 2.5, 21), wave=[Vector((-.1, 15, 1.4)), t], ink=.7, part=[w, .10 + .9 * t])


def wide(q):
    """from high above: the ring of dust runs over the whole quarry, where the mountain stood is a hole"""
    t = q.t - HITQ; fly_wall(t); still(t); [G_[k].off() for k in ("dust", "fly", "rub")]; G_["big"].at(t - .05, (0, 17, .2), 24, 6, (90, 100), life=3.2); G_["wall"].at(t - .02, (0, 26, .5), 44, 34, (90, 180), life=4.5); cracks(1.0 + .25 * q.d); ring(t - .55)
    return base(cam=((-6.5 + 1.0 * q.d, -13.5 - 1.6 * q.d, 13.5 + 1.2 * q.d), (.8, 24, 4.6), -3, 21), wave=[Vector((0, 16, 1)), (t - .95) * .55], ink=.55, part=[Vector((0, 30, 14)), .22 + .5 * max(0, t - 1.0)])


def after():
    s0()()
    for o, *_ in BL:
        o.hide_render = True
    G_["rub"].at(3.0, (0, 15.2, 1.4), 11, 6, (90, 80), life=4)


def wrist(q):
    """his bracelet thinks, then the same zero"""
    t = q.t; z = t >= 24.94; stand_pose(hero, 0, (0, 13.2, 0), 14, headw=1.0, kind="wrist", br=1.0 * math.sin(t * 2.4)); untwist(hero); w = P.bone_w(hero, "lowerarm02.L", True); f, s = P.fwd(14), P.side_r(14); out = (up * .85 + f * .45 - s * .1); scan(True, "0" if t < 23.95 or z else "%04d" % random.Random(q.n // 2 * 5 + 1).randrange(1000, 9999), out, "#ff5a4a" if t < 23.95 or z else "#ffd564"); c = G_["scan"].root.location.copy(); face(hero, eyes="open", brows="calm", smile=0, look=(0, -.8))
    return base(cam=(c + up * .37 + f * .31 - s * .10 + s * .05 * q.d, c + up * .01, 4 - 3 * q.d, 45), shake=.004 if z and t < 25.05 else 0)


def zero(q):
    t = q.t; h0 = -16 + 16 * ss(t, 25.25, 25.65); stand_pose(hero, 0, (0, 13.2, 0), 14, headw=1.0, kind="wrist", br=1.0 * math.sin(t * 2.4), hp=h0 * .9); f = P.fwd(14); s = P.side_r(14); scan(True, "0", up * .85 + f * .45 - s * .1); face(hero, eyes="closed" if q.n in (9, 10) else "open", brows="up" if t > 25.3 else "calm", smile=0, look=(0, -.5 if t < 25.2 else .1)); h = P.bone_w(hero, "head"); return base(cam=(h + f * 2.0 - s * (.95 - .12 * q.d) + up * .10, h - up * .02 + s * .12, -1.5, 34), nums=[(top(hero), "0", 10000)], pop=pop(t, 25.06))


SHOTS = [(12.05, s0(), enter), (14.24, s0("r1"), push1), (16.0, s0("r1"), ball), (17.3333, s0("r5"), push5), (17.8, s0("r5"), foot5), (18.0667, s0("r5"), face5), (18.3333, s0("r5"), go5), (18.7333, s0("r10"), lift10), (20.2667, s0(), wind), (21.22, s0(), gone), (22.2, s0(), wide), (23.5, after, wrist), (25.0, after, zero)]; END = 26.0
