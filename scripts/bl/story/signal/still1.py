"""One finished key frame: the Champion's punch dies in the hero's open palm.
usage: python3 still1.py <chars.blend> <out_prefix> [width] ; then still1_post.py paints ink and effects"""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..")); sys.path.insert(0, os.path.join(HERE, "..", "..", "real"))
import bpy, bmesh
from mathutils import Vector, Matrix
R = math.radians
CH_TURN, HE_TURN = 28, -50
rnd = random.Random(12)
CHARS, OUT = sys.argv[1], sys.argv[2]
WID = int(sys.argv[3]) if len(sys.argv) > 3 else 960
import film as F
import power0 as P
import toonkit as K
bpy.ops.wm.open_mainfile(filepath=CHARS)
sc = K.setup(WID, WID * 9 // 16, 16 if WID < 1500 else 32)
COL = sc.collection
HIT = Vector((0.0, 0.0, 1.36))


# ------------------------------------------------------------ helpers
def mesh(name, vs, fs, mat, ink=True):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in vs], [], fs); me.materials.append(mat)
    o = bpy.data.objects.new(name, me); COL.objects.link(o)
    if not ink:
        o["noink"] = 1
    return o


def box(name, c, s, mat, rot=(0, 0, 0), bev=0.0):
    x, y, z = (v / 2 for v in s)
    vs = [(i * x, j * y, k * z) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]
    o = mesh(name, vs, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], mat)
    o.location = c; o.rotation_euler = rot
    if bev:
        b = o.modifiers.new("b", "BEVEL"); b.width = bev; b.segments = 2
    return o


def cyl(name, c, r, h, mat, rot=(0, 0, 0), n=20, r2=None):
    r2 = r if r2 is None else r2
    vs = [(math.cos(2 * math.pi * i / n) * q, math.sin(2 * math.pi * i / n) * q, z) for q, z in ((r, -h / 2), (r2, h / 2)) for i in range(n)]
    fs = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n))[::-1], tuple(range(n, 2 * n))]
    o = mesh(name, vs, fs, mat); o.location = c; o.rotation_euler = rot
    return o


_m = {}


def M(color, **k):
    key = color + str(sorted(k.items()))
    if key not in _m:
        _m[key] = K.paint("set_%d" % len(_m), color, **k)
    return _m[key]


# ------------------------------------------------------------ people
hero, champ = bpy.data.objects["HERO"], bpy.data.objects["CHAMP"]


def ground(rig, z=0.0):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    lo = 9
    for o in rig.children:
        if o.type == "MESH" and any(k in o.name.lower() for k in ("boot", "shoe", "flat")):
            e = o.evaluated_get(dg); me = e.to_mesh()
            lo = min(lo, min((e.matrix_world @ v.co).z for v in me.vertices)); e.to_mesh_clear()
    rig.location.z += z - lo


def turn(rig, bone, rot):
    """extra world-space rotation (Matrix 3x3) of one pose bone about its own head"""
    bpy.context.view_layer.update()
    pb = rig.pose.bones[bone]
    a = rig.matrix_world.to_3x3().normalized()
    q = (a.inverted() @ rot @ a).to_4x4()
    h = Matrix.Translation(pb.head)
    pb.matrix = h @ q @ h.inverted() @ pb.matrix
    bpy.context.view_layer.update()


def aim_hand(rig, sd, fingers, thumb):
    """point the fingers and the thumb side of the hand in world directions"""
    bpy.context.view_layer.update()
    w = lambda n: rig.matrix_world @ rig.pose.bones[n].head

    def frame(a, b):
        a = a.normalized(); c = a.cross(b).normalized(); b = c.cross(a)
        return Matrix((a, b, c)).transposed()
    cur = frame((w("finger3-1." + sd) + w("finger4-1." + sd)) / 2 - w("wrist." + sd), w("finger2-1." + sd) - w("finger5-1." + sd))
    turn(rig, "wrist." + sd, frame(Vector(fingers), Vector(thumb)) @ cur.inverted())


FREF = {}
FOLD_LIFT = .006


def folds(rig, parts, spec, mat):
    """hand-drawn cloth creases: tapered strokes laid on the visible surface around the joints
    spec: (bone, dx, dz, angle, length, bend) offsets in metres in the camera plane"""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get(); cam = sc.camera
    rt, upv = cam.matrix_world.to_3x3().col[0], cam.matrix_world.to_3x3().col[1]
    names = {o.name for o in parts}
    for o in [o for o in bpy.data.objects if o.name.startswith("fold_" + rig.name)]:
        bpy.data.curves.remove(o.data)

    def scr(bone):
        v = P.bone_w(rig, bone, True) - P.bone_w(rig, bone)
        return math.atan2(v.dot(upv), v.dot(rt))
    for bone, dx, dz, ang, ln, bend in spec:
        k0 = (rig.name, bone)
        if k0 not in FREF:
            FREF[k0] = scr(bone)
        da = scr(bone) - FREF[k0]; cs, sn = math.cos(da), math.sin(da)
        dx, dz = dx * cs - dz * sn, dx * sn + dz * cs
        c = P.bone_w(rig, bone) + rt * dx + upv * dz; a = R(ang) + da; n = 14; run = []
        for i in range(n):
            t = i / (n - 1); aa = a + bend * (t - .5)
            q = c + (rt * math.cos(aa) + upv * math.sin(aa)) * ln * (t - .5)
            o0 = cam.location; d = (q - o0).normalized()
            ok, loc, nr, _, ob, _ = sc.ray_cast(dg, o0, d)
            if ok and ob.name in names:
                run.append((loc - d * FOLD_LIFT, t))
            elif run:
                break
        if len(run) < 5:
            continue
        cu = bpy.data.curves.new("fold", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .0052; cu.bevel_resolution = 2
        sp = cu.splines.new("POLY"); sp.points.add(len(run) - 1)
        for p, (l, t) in zip(sp.points, run):
            p.co = (*l, 1); p.radius = max(.05, math.sin(math.pi * min(1, .12 + t * .88)))
        o = bpy.data.objects.new("fold_" + rig.name, cu); COL.objects.link(o); cu.materials.append(mat); o["noink"] = 1


CROWD = []


def crowd_pose(rec, k):
    """k = 0 quiet watching, 1 = full reaction to the hit"""
    rig, a, tw, hd_ = rec
    d = P.base_pose()
    d["spine03"] = ((-6 - 4 * (a == 1)) * k, 0, tw); d["head"] = (0, 0, hd_)
    d["upperleg01__R"] = (12 * k, 0, 5); d["upperleg01__L"] = (-8 * k, 0, -5)
    P.pose_rig(rig, d, {})
    up = Vector((0, 0, 1)); yw = math.degrees(rig.rotation_euler.z); f, s = P.fwd(yw), P.side_r(yw)
    sL, sR = P.bone_w(rig, "upperarm01.L"), P.bone_w(rig, "upperarm01.R")
    hd = P.bone_w(rig, "head", True)
    ik = {}
    if k <= 0:
        pass
    elif a == 1:    # both hands up, shielding
        ik = {"L": (sL + f * 0.34 + up * 0.10, sL - s * .5 - up * .5), "R": (sR + f * 0.30 + up * 0.2, sR + s * .5 - up * .5)}
    elif a == 2:  # hands on the head
        ik = {"L": (hd - s * 0.17 - up * 0.02, sL - s * 1 + up * .1), "R": (hd + s * 0.17 - up * 0.02, sR + s * 1 + up * .1)}
    elif a == 3:  # pointing
        ik = {"R": (sR + f * 0.52 + up * 0.03, sR + s * .5 - up * .5)}
    elif a == 4:  # hand to the mouth
        ik = {"R": (hd + f * 0.15 - up * 0.22, sR + s * .5 - up * .5)}
    F.hand_ik(rig, {q: (*v, k) for q, v in ik.items()})


def pose_people():
    champ.scale = (1.3,) * 3
    P.place(champ, (0.95, 0.02, 0), -90)
    d = P.base_pose(); P.fist(d, "L"); P.fist(d, "R")
    d["upperleg01__L"] = (-62, 0, -10); d["lowerleg01__L"] = (62, 0, 0); d["foot__L"] = (0, 0, 0)
    d["upperleg01__R"] = (34, 0, 14); d["lowerleg01__R"] = (22, 0, 0); d["foot__R"] = (-18, 0, 0)
    d["spine05"] = (6, 0, 0)
    d["spine03"] = (3, 0, 14); d["spine02"] = (2, 0, 14); d["spine01"] = (0, 0, 10)
    d["neck01"] = (-6, 0, -18); d["head"] = (-8, 0, -14)
    P.pose_rig(champ, d, {}); ground(champ)
    bpy.context.view_layer.update()
    f, s, up = P.fwd(-90), P.side_r(-90), Vector((0, 0, 1))
    sR, sL = P.bone_w(champ, "upperarm01.R"), P.bone_w(champ, "upperarm01.L")
    F.hand_ik(champ, {"R": (HIT - f * 0.015, sR + s * 0.4 - up * 0.7), "L": (sL - f * 0.16 - up * 0.56 - s * 0.14, sL - f * 1.6 - s * 0.5 - up * 0.5)})
    turn(champ, "clavicle.L", Matrix.Rotation(R(-14), 3, "X"))
    turn(champ, "head", Matrix.Rotation(R(CH_TURN), 3, "Z"))
    P.place(hero, (-0.56, -0.02, 0), 90)
    d = P.base_pose(); P.open_hand(d, "L")
    d["upperleg01__L"] = (-8, 0, -5); d["upperleg01__R"] = (6, 0, 6); d["foot__L"] = (4, 0, 0); d["foot__R"] = (-4, 0, 0)
    d["spine03"] = (0, 0, -6); d["wrist__L"] = (0, -20, 70)
    P.pose_rig(hero, d, {}); ground(hero)
    for b in ("upperarm01", "upperarm02", "lowerarm01", "lowerarm02"):
        for sd in "LR":
            hero.pose.bones["%s.%s" % (b, sd)].scale = (1.22, 1, 1.22) if b == "upperarm01" else (1, 1, 1)
    f, s = P.fwd(90), P.side_r(90)
    sL = P.bone_w(hero, "upperarm01.L")
    F.hand_ik(hero, {"L": (HIT + Vector((-0.035, 0, -0.10)), sL - s * 0.5 - up * 0.6)})
    aim_hand(hero, "L", (-.16, -.05, 1), (.6, .8, 0))
    hero.pose.bones["wrist.L"].scale = (1.3,) * 3
    turn(hero, "head", Matrix.Rotation(R(HE_TURN), 3, "Z"))
    # onlookers
    SHOES = [1, 0, 1, 0, 1, 1]
    base = [bpy.data.objects["CZ%d" % i] for i in range(6)]
    for i, rig in enumerate(base):  # tops hang over trousers, no feet poking through shoes
        for o in rig.children_recursive:
            n = o.name.lower(); m = o.modifiers.get("puff")
            if m:
                top = any(q in n for q in ("shirt", "sweater"))
                m.strength *= 3.4 if top else (1.6 if "shoe" in n else .7)
            elif "Human" in o.name or o.vertex_groups.get("body"):
                if SHOES[i]:
                    bm = bmesh.new(); bm.from_mesh(o.data)
                    bmesh.ops.delete(bm, geom=[v for v in bm.verts if (o.matrix_world @ v.co).z < .075], context="VERTS")
                    bm.to_mesh(o.data); bm.free()
    spots = [(-14 + .78 * k + rnd.uniform(-.1, .1), (5.55, 6.35)[k % 2] + rnd.uniform(-.1, .1)) for k in range(28)]
    tops = ["#3f8f6b", "#b8569a", "#e2a83c", "#4d7fc4", "#7a5cae", "#e8e0cc", "#d0573f", "#3a9aa0", "#c98a9a", "#5c6b8a", "#8fae4a"]
    for k, (x, y) in enumerate(spots):
        src = base[[0, 3, 4, 1, 2, 5, 1, 0, 5, 4, 3, 2][k % 12]]
        if src.get("used"):
            rig = src.copy(); COL.objects.link(rig)
            for pb in rig.pose.bones:            # the source's own arm IK must not come along
                for q in list(pb.constraints):
                    if q.type == "IK":
                        pb.constraints.remove(q)
            for o in src.children_recursive:
                c = o.copy(); COL.objects.link(c); c.parent = rig
                c.pass_index = 0
                for m in c.modifiers:
                    if m.type == "ARMATURE":
                        m.object = rig
                if any(q in o.name.lower() for q in ("shirt", "sweater")):
                    c.data = o.data.copy(); col = tops[(k * 7 + 3) % 11]
                    c.data.materials[0] = M(col, shade=K.shade_of(col))
        else:
            rig = src; src["used"] = 1
            for o in src.children_recursive:
                o.pass_index = 0
        P.place(rig, (x + rnd.uniform(-.15, .15), y, 0.16), math.degrees(math.atan2(-x, y)) * 0.8 + rnd.uniform(-8, 8))
        CROWD.append((rig, k % 5, rnd.uniform(-8, 8), rnd.uniform(-10, 10)))
        crowd_pose(CROWD[-1], 1.0)
    bpy.context.view_layer.update()


# ------------------------------------------------------------ street
SIGNS = ["BAKERY", "FLOWERS", "BOOKS", "COFFEE", "TOYS", "FRUIT", "SHOES", "TEA HOUSE"]


def facade(x0, w, h, y, wall, trim, awn, seed):
    r = random.Random(seed)
    W, T = M(wall, blotch=0.55, bscale=0.55, rough_edge=0.1), M(trim, blotch=0.4, bscale=1.5)
    glass, dark = M("#5f8fae", shade="#3a4d7c", blotch=0.8, bscale=0.8, mix2="#a8d4de"), M("#2c2a44")
    cx = x0 + w / 2
    box("wall", (cx, y + 3, h / 2), (w, 6, h), W)
    box("plinth", (cx, y - 0.06, 0.35), (w, 0.16, 0.7), T)
    box("cornice", (cx, y - 0.18, h - 0.1), (w + 0.2, 0.55, 0.34), T); box("cornice2", (cx, y - 0.08, h - 0.5), (w, 0.3, 0.2), T)
    # shop floor
    dx = x0 + (0.8 if r.random() < .5 else w - 0.8)
    box("door", (dx, y - 0.02, 1.35), (1.1, 0.12, 2.4), M(awn, blotch=.3)); box("doorg", (dx, y - 0.07, 1.6), (0.75, 0.1, 1.5), glass)
    box("knob", (dx + .4, y - 0.14, 1.2), (.06, .1, .2), M("#e8c05a"))
    gx0, gx1 = (x0 + 1.6, x0 + w - 0.3) if dx < cx else (x0 + 0.3, x0 + w - 1.6)
    gm = (gx0 + gx1) / 2; gw = gx1 - gx0
    box("shopf", (gm, y - 0.05, 1.65), (gw, 0.16, 2.1), T); box("shopg", (gm, y - 0.10, 1.65), (gw - 0.24, 0.12, 1.86), glass)
    for k in range(1, 3):
        box("mul", (gx0 + gw * k / 3, y - 0.15, 1.65), (0.07, 0.1, 1.86), T)
    for k in range(3):  # slanted glints
        a = gx0 + 0.3 + gw * k / 3
        mesh("glint", [(a, y - .17, .9), (a + .12, y - .17, .9), (a + .5, y - .17, 2.4), (a + .38, y - .17, 2.4)], [(0, 1, 2, 3)], M("#cfeaf0"), ink=False)
    # striped awning
    n = int(w / 0.42)
    for k in range(n):
        a, b = x0 + 0.1 + (w - 0.2) * k / n, x0 + 0.1 + (w - 0.2) * (k + 1) / n
        vs = [(a, y, 3.35), (b, y, 3.35), (b, y - 1.05, 2.85), (a, y - 1.05, 2.85), (b, y - 1.05, 2.62), ((a + b) / 2, y - 1.05, 2.54), (a, y - 1.05, 2.62)]
        mesh("awn", vs, [(3, 2, 1, 0), (6, 5, 4, 2, 3)], M(awn if k % 2 else "#f6ead2"), ink=(k % 2 == 0))
    box("sign", (cx, y - 0.14, 3.75), (w * 0.72, 0.18, 0.62), M(r.choice(["#2f4a6e", "#7a2f3e", "#2f5f55"]), blotch=.3), bev=.03)
    cu = bpy.data.curves.new("ltr", "FONT"); cu.body = SIGNS[seed % len(SIGNS)]; cu.size = .5; cu.align_x = "CENTER"; cu.align_y = "CENTER"
    cu.extrude = .025; cu.space_character = 1.12; cu.offset = .012
    o = bpy.data.objects.new("ltr", cu); COL.objects.link(o); cu.materials.append(M("#f8e9c0"))
    o.location = (cx, y - .26, 3.75); o.rotation_euler = (R(90), 0, 0)
    # upper windows
    nx = max(2, int(w / 1.9)); z = 5.3
    while z < h - 1.4:
        for k in range(nx):
            wx = x0 + w * (k + .5) / nx
            box("wf", (wx, y - .05, z), (1.14, .16, 1.7), T); box("wg", (wx, y - .10, z), (.92, .12, 1.48), glass if r.random() < .75 else M("#ffd98c", shade="#e09a5a"))
            box("wb", (wx, y - .15, z), (.92, .08, .07), T); box("wv", (wx, y - .15, z), (.06, .08, 1.48), T)
            box("sill", (wx, y - .2, z - .92), (1.34, .36, .12), T)
            q = r.random()
            if q < .22:
                box("ac", (wx, y - .4, z - .62), (.75, .5, .46), M("#cfd2d8", blotch=.4), bev=.03); cyl("fan", (wx, y - .66, z - .62), .17, .03, dark, (R(90), 0, 0))
            elif q < .42:
                box("pot", (wx, y - .3, z - .74), (.9, .24, .2), M("#b5563c"))
                for j in range(5):
                    leaf((wx - .36 + .18 * j, y - .32, z - .56), .15, r)
        z += 2.55
    if r.random() < .8:
        cyl("pipe", (x0 + w - .12, y - .12, h / 2), .07, h, M("#8a7f8c"), n=10)


def leaf(c, s, r, col="#4f9a56"):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=s)
    for v in bm.verts:
        v.co *= r.uniform(.8, 1.2)
    me = bpy.data.meshes.new("leaf"); bm.to_mesh(me); bm.free(); me.materials.append(M(col, blotch=.6, bscale=5, mix2="#86c060"))
    o = bpy.data.objects.new("leaf", me); COL.objects.link(o); o.location = c
    return o


def cloud(name, c, rad, n, mat, r, flatz=.7, spread=(1, 1, .5), grp=None):
    """puffy drawn cloud: one mesh of merged balls so only its outer edge is inked"""
    bm = bmesh.new()
    for k in range(n):
        s = rad * r.uniform(.45, 1)
        off = Vector((r.uniform(-1, 1) * spread[0], r.uniform(-1, 1) * spread[1], r.uniform(0, 1) * spread[2])) * rad * 1.6
        bmesh.ops.create_icosphere(bm, subdivisions=3, radius=s, matrix=Matrix.Translation(off) @ Matrix.Diagonal((1, 1, flatz, 1)))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(name, me); COL.objects.link(o); o.location = c
    rm = o.modifiers.new("rm", "REMESH"); rm.mode = "VOXEL"; rm.voxel_size = max(.02, rad * .09); rm.use_smooth_shade = True
    return o


def street():
    asph = M("#77718a", shade="#3f3560", blotch=.7, bscale=.5, mix2="#8d8698", rough_edge=.06)
    mesh("road", [(-90, -14, 0), (60, -14, 0), (60, 4.6, 0), (-90, 4.6, 0)], [(0, 1, 2, 3)], asph)
    walk = [M("#cdb9a6", shade="#8a7096", blotch=.5, bscale=.9, mix2="#dccab4"), M("#c3ad9c", shade="#806890", blotch=.5, bscale=.9, mix2="#d2bda9")]
    box("kerb", (-15, 4.7, .08), (150, .3, .2), M("#e4d6c4", shade="#9a86a8", blotch=.4))
    for i in range(-24, 9):
        for j in range(3):
            box("slab", (i * 1.5 + .75 * (j % 2), 5.35 + j * 1.2, .06), (1.47, 1.17, .2), walk[(i + j) % 2])
    for i in range(-20, 8):  # lane dashes, worn
        x = i * 3.4 + 1.2
        if abs(x) > 1.5:
            mesh("dash", [(x, 2.2, .006), (x + 1.7, 2.2, .006), (x + 1.7, 2.42, .006), (x, 2.42, .006)], [(0, 1, 2, 3)], M("#f3e2b2", shade="#a48aa0", blotch=.7, bscale=3, mix2="#b8a8a0"))
    pal = [("#d8744e", "#f2dfc0", "#2f8f8a"), ("#efcf8e", "#b5654a", "#c23b3b"), ("#6fa8a0", "#f4e6cc", "#e08a2e"), ("#c9566a", "#f4dcc4", "#3a5fa0"),
           ("#e8dcc4", "#6f86a8", "#b8452f"), ("#d99a4a", "#f6ead2", "#4a7f52"), ("#8a78b8", "#efe0d0", "#d0503c"), ("#c86a48", "#f0e0c8", "#2f6f8f")]
    x = 11.0; k = 0
    while x > -75:
        w = rnd.uniform(5.6, 7.6); x -= w
        facade(x, w, rnd.uniform(9.5, 15.5), 8.7 + rnd.choice([0, 0, .25]), *pal[k % 8], k); k += 1
    # street furniture
    pole = M("#3d4a5e")
    for px in (-7.4, 6.4, -19, -31, -43):
        cyl("lamp", (px, 4.95, 2.6), .075, 5.2, pole, n=12); cyl("lampb", (px, 4.95, .35), .16, .6, pole, n=12)
        box("lampa", (px, 4.35, 5.15), (.09, 1.3, .09), pole); box("lamph", (px, 3.75, 5.08), (.3, .6, .14), pole, bev=.04)
    hy = M("#d8403a", blotch=.3)
    cyl("hyd", (-2.9, 4.95, .5), .15, .66, hy, n=14); cyl("hydt", (-2.9, 4.95, .9), .17, .16, hy, n=14, r2=.06); cyl("hyda", (-2.9, 4.95, .6), .07, .5, hy, (0, R(90), 0), n=10)
    for tx in (-10.2, -16.5, -24, -35):
        cyl("trunk", (tx, 5.2, 1.4), .14, 2.8, M("#7a5648"), n=10)
        o = cloud("tree", (tx, 5.2, 2.9), 1.15, 14, M("#5aa05a", shade="#2f5f6a", blotch=.7, bscale=1.6, mix2="#93c862"), rnd, .9, (.75, .75, 1.0))
    for a, b, z in ((-60, 11, 7.4), (-60, 11, 7.9)):  # cables
        cu = bpy.data.curves.new("cable", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .018
        sp = cu.splines.new("POLY"); n = 90; sp.points.add(n)
        for i in range(n + 1):
            t = i / n; xx = a + (b - a) * t; s_ = abs(math.sin(math.pi * xx / 12.4))
            sp.points[i].co = (xx, 4.9, z - .6 * s_, 1)
        o = bpy.data.objects.new("cable", cu); COL.objects.link(o); cu.materials.append(M("#2a2438"))
    # far skyline at the end of the avenue
    for i in range(16):
        h = rnd.uniform(14, 34)
        box("sky%d" % i, (-95 - rnd.uniform(0, 30), -34 + i * 4.6, h / 2), (8, 4.4, h), K.flat("sky%d" % i, rnd.choice(["#c98fa0", "#b98aa8", "#d8a098"])))


def damage():
    """cracked road under the hero, tilted plates, flying chunks, rolling dust"""
    ck = K.flat("crack", "#2a1d3e")
    c0 = Vector((-.45, 0, 0))
    vs, fs = [], []

    def crack(p, a, ln, w):
        n = 6
        pts = [p.copy()]
        for i in range(n):
            a += rnd.uniform(-.45, .45); p = p + Vector((math.cos(a), math.sin(a), 0)) * ln / n; pts.append(p.copy())
            if i in (2, 3) and w > .04 and rnd.random() < .75:
                crack(p.copy(), a + rnd.choice((-1, 1)) * rnd.uniform(.5, 1), ln * .45, w * .5)
        for i in range(n):
            t = (pts[i + 1] - pts[i]).normalized(); q = Vector((-t.y, t.x, 0)); w0, w1 = w * (1 - i / n), w * (1 - (i + 1) / n)
            b = len(vs); vs.extend([pts[i] + q * w0, pts[i] - q * w0, pts[i + 1] - q * w1, pts[i + 1] + q * w1]); fs.append((b, b + 1, b + 2, b + 3))
    for k in range(15):
        a = 2 * math.pi * k / 15 + rnd.uniform(-.15, .15)
        crack(c0 + Vector((math.cos(a), math.sin(a), 0)) * .25, a, rnd.uniform(1.8, 4.2), rnd.uniform(.05, .09))
    for v in vs:
        v.z = .01
    mesh("cracks", vs, fs, ck, ink=False)
    rock = M("#8d8698", shade="#453a66", blotch=.5, bscale=3, mix2="#a8a0ac")

    def plate(c, s, rot, th=.12):
        n = rnd.randint(5, 6); a0 = rnd.uniform(0, 6)
        P2 = [(math.cos(a0 + 2 * math.pi * i / n) * s * rnd.uniform(.75, 1.2), math.sin(a0 + 2 * math.pi * i / n) * s * rnd.uniform(.6, 1.1)) for i in range(n)]
        V = [(x, y, th / 2) for x, y in P2] + [(x * .88, y * .88, -th / 2) for x, y in P2]
        o = mesh("rock", V, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)], rock)
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
        bm = bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=2, use_grid_fill=True)
        for v in bm.verts:
            v.co += Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-.5, .5))) * s * .075
        bm.to_mesh(o.data); bm.free()
        o.location = c; o.rotation_euler = rot; o.pass_index = 2
    for k in range(17):  # plates heaved up around him
        a = 2 * math.pi * k / 17 + rnd.uniform(-.1, .1); d = rnd.uniform(.75, 1.15)
        q = c0 + Vector((math.cos(a) * d * 1.05, math.sin(a) * d, rnd.uniform(.02, .10)))
        if q.y < -.2 and abs(q.x - c0.x) < .25:
            continue
        plate(q, rnd.uniform(.16, .30), (rnd.uniform(-.1, .1), -rnd.uniform(.35, .7), a))
    for k in range(38):  # chunks in the air
        a = rnd.uniform(0, 2 * math.pi); d = rnd.uniform(1.2, 4.0)
        q = c0 + Vector((math.cos(a) * d, math.sin(a) * d * .8, rnd.uniform(.3, 2.9)))
        if q.y < 1.0 and -1.2 < q.x < 2.1:
            q.y = 1.1 + abs(q.y) * .6
        if q.y < -2.2:
            continue
        plate(q, rnd.uniform(.04, .15), (rnd.uniform(0, 6), rnd.uniform(0, 6), rnd.uniform(0, 6)), .07)
    dm = K.paint("dust", "#fbeed6", shade="#cdb0c0", at=.34, hi="#fff6e6", hi_at=.95)
    for k in range(26):
        a = 2 * math.pi * k / 26; d = rnd.uniform(1.9, 2.7)
        q = c0 + Vector((math.cos(a) * d * 1.25, math.sin(a) * d * .8, .05))
        if q.y < -.7:
            continue
        o = cloud("dust", q, rnd.uniform(.13, .25), 14, dm, rnd, .85, (1.1, .7, .75)); o.pass_index = 2


def light_cam():
    K.sky_flat(sc.world or bpy.data.worlds.new("w"), "#ffffff")
    if sc.world is None:
        sc.world = bpy.data.worlds[0]
    # painted sky dome colour comes from post; here a plain key so post can replace it
    K.sky_flat(sc.world, "#00ff00")
    s = bpy.data.lights.new("sun", "SUN"); s.energy = 3.3; s.angle = .004
    s.shadow_maximum_resolution = .002 if hasattr(s, "shadow_maximum_resolution") else 0
    o = bpy.data.objects.new("sun", s); COL.objects.link(o)
    o.rotation_euler = (Vector((.62, .72, -.62))).to_track_quat("-Z", "Y").to_euler()
    c = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", c); COL.objects.link(cam); sc.camera = cam
    pos, tg = Vector((-.35, -4.0, 1.12)), Vector((.30, 0, 1.13))
    cam.location = pos; cam.rotation_euler = (tg - pos).to_track_quat("-Z", "Y").to_euler(); cam.rotation_euler.rotate_axis("Z", R(-4)); c.lens = 34.5
    bpy.context.view_layer.update()
    from bpy_extras.object_utils import world_to_camera_view as wv
    import json
    h = wv(sc, cam, HIT)
    json.dump({"hit": [h.x, 1 - h.y]}, open(OUT + "_meta.json", "w"))


from bpy_extras.object_utils import world_to_camera_view as wv
CL = lambda rig: [o for o in rig.children_recursive if o.type == "MESH"]
fm = K.flat("foldink", "#1c1026")
legs = [(b, dx, dz, a, l, c) for sd in "LR" for b, dx, dz, a, l, c in (
    ("lowerleg01." + sd, -.02, .05, 25, .15, .8), ("lowerleg01." + sd, -.01, -.02, -10, .13, -.7), ("lowerleg01." + sd, .02, -.08, -30, .12, .6),
    ("upperleg01." + sd, .0, -.06, -40, .17, .7), ("upperleg01." + sd, .02, -.13, -25, .15, .6),
    ("foot." + sd, .0, .12, 12, .12, .7), ("foot." + sd, .01, .17, -14, .11, -.6))]
CH_FOLDS = legs + [("spine03", .02, -.10, 60, .24, .7), ("spine03", .10, -.12, 72, .20, .5), ("spine03", -.06, -.16, 40, .16, .6),
      ("upperarm01.L", .05, -.12, 100, .13, .9), ("lowerarm01.L", 0, .10, 70, .10, .8)]
HE_FOLDS = legs + [("spine03", 0, -.10, 65, .18, .7), ("spine03", .05, -.13, 110, .16, -.6), ("spine03", -.04, -.18, 50, .13, .6),
      ("upperarm01.R", .06, -.08, 120, .12, .7), ("spine02", .05, .06, 20, .13, .7)]


if __name__ == "__main__":
    pose_people()
    if "nostreet" not in sys.argv:
        street()
    damage()
    light_cam()
    keep_clear = [(wv(sc, sc.camera, p), rad) for p, rad in ((HIT, .10), (P.bone_w(champ, "head", True), .10), (P.bone_w(hero, "head", True), .09))]
    for o in [o for o in bpy.data.objects if o.name.startswith("rock") and o.location.z > .3]:  # nothing floats over faces and hands
        q = wv(sc, sc.camera, o.location)
        if any(math.hypot(q.x - c.x, (q.y - c.y) * .5625) < rad for c, rad in keep_clear):
            bpy.data.objects.remove(o)
    folds(champ, CL(champ), CH_FOLDS, fm)
    folds(hero, CL(hero), HE_FOLDS, fm)
    K.render(OUT, 2)
    print("STILLOK")
