"""Part two, the world behind the wall: islands in the sky, a sea of clouds and the giant made of a mountain.
Everything lies within 190 m of the camera (the depth buffer ends at 200 m): size comes from trees, falls, clouds and air, not from metres."""
from stage import *
GI = {}


def mats():
    if "st" not in GI:
        GI["st"] = [M(c, shade=s, blotch=.45, bscale=.16, mix2=m) for c, s, m in (("#a8948c", "#54466e", "#b8a698"), ("#9a8a8a", "#4b4068", "#aa9a94"), ("#b5a092", "#5f4f74", "#c4b0a0"))]; GI["gr"] = M("#7fb04a", shade="#3c6a55", blotch=.5, bscale=.3, mix2="#98c258"); GI["tr"] = M("#4f8f45", shade="#28524e", blotch=.4, bscale=.5); GI["cl"] = M("#fff6ec", shade="#d2bfdc"); GI["wa"] = M("#e8fbff", shade="#a5d4ec"); GI["fire"] = K.flat("g_fire", "#ffb52e", 1.6); GI["core"] = K.flat("g_core", "#fff3b0", 2.0)
    return GI


def stone(name, p, r, seed, q=(1, 1, 1), axis=None, moss=.62, n=26):
    """one block of the mountain, stretched along `axis`; what looks up is grown over with grass"""
    rr = random.Random(seed); bm = bmesh.new()
    for i in range(n):
        z = 1 - 2 * (i + .5) / n; a = i * 2.39996 + rr.uniform(-.4, .4); c = math.sqrt(1 - z * z); bm.verts.new(Vector((c * math.cos(a), c * math.sin(a), z)) * rr.uniform(.84, 1.08))
    h = bmesh.ops.convex_hull(bm, input=bm.verts); bmesh.ops.delete(bm, geom=[g for g in h["geom_interior"] if isinstance(g, bmesh.types.BMVert)], context="VERTS"); bmesh.ops.dissolve_limit(bm, angle_limit=R(11), verts=bm.verts, edges=bm.edges); m3 = (Vector(axis).to_track_quat("Z", "Y").to_matrix() if axis else Matrix.Identity(3)) @ Matrix.Diagonal(Vector(q) * r)
    for v in bm.verts:
        v.co = m3 @ v.co
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=.045 * r, segments=1, affect="EDGES", profile=.5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); g = mats()
    for f in bm.faces:
        f.smooth = False; f.normal_update(); f.material_index = 3 if f.normal.z > moss else (0, 0, 1, 2)[rr.randrange(4)]
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); [me.materials.append(m) for m in g["st"] + [g["gr"]]]; o = bpy.data.objects.new(name, me); COL.objects.link(o); o.location = p; return o


def tree_mesh():
    if "tm" not in GI:
        GI["tm"] = [puff("treeq", 70 + i, mats()["tr"], 9) for i in range(3)]
    return GI["tm"]


def grow(o, n, size, r):
    """little trees on the grass of a stone: they tell how big it is"""
    fs = [f for f in o.data.polygons if f.material_index == 3 and f.area > size * size * 2]
    for _ in range(n if fs else 0):
        f = r.choice(fs); w = [r.random() + .1 for _ in f.vertices]; p = sum((o.data.vertices[v].co * k for v, k in zip(f.vertices, w)), Vector()) / sum(w); t = bpy.data.objects.new("tree", r.choice(tree_mesh())); COL.objects.link(t); s = size * r.uniform(.6, 1.25); t.parent = o; t.location = p + Vector((0, 0, s * .5)); t.scale = (s * .8, s * .8, s)


def limb(name, a, b, ra, rb, k, seed, par):
    """a chain of blocks from a to b with smaller broken pieces on it"""
    a, b, r = Vector(a), Vector(b), random.Random(seed); d = b - a; L = []
    for i in range(k):
        t = (i + .5) / k; q = ra + (rb - ra) * t; L.append(stone(name, a + d * t + Vector([r.uniform(-.08, .08) * q for _ in range(3)]), q, seed * 31 + i, (1, 1, 1.05 * d.length / k / q * .72), d))
    for i in range(k * 7):
        t = r.uniform(.05, .95); q = ra + (rb - ra) * t; v = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))); v = (v - d * v.dot(d) / d.length_squared).normalized(); L.append(stone(name, a + d * t + v * q * r.uniform(.72, .92), q * r.uniform(.16, .38), seed * 77 + i, (1, 1, r.uniform(.8, 1.5)), v if r.random() < .5 else d, n=16))
    for o in L:
        o.parent = par; grow(o, 7, .42, r)
    return L


def empty(p, par=None):
    e = bpy.data.objects.new("gj", None); COL.objects.link(e); e.location = p; e.parent = par; return e


def fist(par, seed, s=1.25):
    r = random.Random(seed); L = [stone("gfist", (0, 0, 0), 6.0 * s, seed, (1.05, .92, .95))]
    for i in range(4):                                                       # knuckles and folded fingers, towards -y
        x = (i - 1.5) * 2.9 * s; L += [stone("gfist", (x, -4.2 * s, 2.7 * s), 2.0 * s, seed + 3 + i, (.82, 1.15, .95), n=18), stone("gfist", (x, -5.5 * s, -.4 * s), 1.75 * s, seed + 13 + i, (.84, .9, 1.25), n=18)]
    L += [stone("gfist", (3.6 * s, -5.6 * s, -3.0 * s), 1.9 * s, seed + 40, (1.7, .9, .85), n=18), stone("gfist", (5.6 * s, -2.8 * s, -1.6 * s), 2.1 * s, seed + 41, (.9, 1.3, .9), n=18)]
    for o in L:
        o.parent = par


def giant(p, s=1.0, up_=1.0):
    """he faces -y; joints are empties, so that he can be moved like a man"""
    g = mats(); J = {"root": empty(p)}; J["root"].scale = (s,) * 3; T_ = J["root"]; r = random.Random(4)
    limb("gb", (0, 1, -16), (0, 0, 6), 12.5, 11.5, 2, 1, T_); J["chest"] = empty((0, 0, 6), T_); c = J["chest"]
    for i, (q, w, k) in enumerate((((-7.5, -3, 13), 9.6, (1.05, .85, .9)), ((7.5, -3, 13), 9.6, (1.05, .85, .9)), ((0, 2.5, 11), 12.5, (1.25, .9, .95)), ((-15.5, 1, 18), 7.6, (1.1, 1, .9)), ((15.5, 1, 18), 7.6, (1.1, 1, .9)), ((0, 2, 21), 7.2, (1.5, 1, .7)), ((-4.6, -4.5, 1), 5.2, (1, .8, .8)), ((4.6, -4.5, 1), 5.2, (1, .8, .8)))):
        o = stone("gb", q, w, 100 + i, k); o.parent = c; grow(o, 26, .45, r)
    for i in range(46):
        a = r.uniform(0, 6.283); z = r.uniform(3, 22); o = stone("gb", (16.5 * math.cos(a) * (1 - abs(z - 14) * .02), -abs(10.5 * math.sin(a)), z), r.uniform(1.2, 3.0), 300 + i, (1, 1, r.uniform(.7, 1.4)), n=16); o.parent = c; grow(o, 5, .40, r)
    h = J["head"] = empty((0, -6.5, 24.0), c); h.scale = (1.3,) * 3; h.rotation_euler = (R(16), 0, R(-6))
    for i, (q, w, k) in enumerate((((0, 0, 4.4), 6.0, (.98, .95, 1.02)), ((-2.7, -4.9, 6.35), 2.0, (1.55, .85, .62)), ((2.7, -4.9, 6.35), 2.0, (1.55, .85, .62)), ((0, -5.6, 3.7), 1.35, (.8, 1.0, 1.7)), ((0, -3.6, -.7), 3.0, (1.55, .95, .62)), ((-4.6, -2.9, 2.4), 2.1, (.8, 1, 1.1)), ((4.6, -2.9, 2.4), 2.1, (.8, 1, 1.1)), ((-3.2, .6, 9.3), 2.4, (.8, .8, 1.5)), ((3.4, .4, 9.0), 2.1, (.8, .8, 1.6)), ((.4, -.4, 10.0), 2.2, (.8, .8, 1.5)))):
        o = stone("gh", q, w, 500 + i, k, n=22); o.parent = h; i in (1, 2) and setattr(o, "rotation_euler", (0, R(20 if i == 1 else -20), 0)); i in (0, 7, 8, 9) and grow(o, 6, .42, r)
    for sg in (-1, 1):                                                       # burning eyes deep under the brow
        for nm, w, y in (("fire", 1.10, -4.75), ("core", .58, -5.35)):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=1); o = bpy.context.object; o.name = "geye"; o.data.materials.append(g[nm]); o.scale = (w * 1.5, w * .7, w * .50); o.location = (sg * 2.45, y, 4.35); o.rotation_euler = (0, -sg * R(18), 0); o.parent = h; o.visible_shadow = False
    for sd, sg in (("R", -1), ("L", 1)):
        a, b, w = POSE[sd]; a, b, w = Vector(a), Vector(b), Vector(w); limb("ga", a, b, 6.4, 5.4, 2, 20 + sg, c); limb("ga", b, w, 6.2, 5.0, 2, 30 + sg, c); f = J["fist" + sd] = empty(w + (w - b).normalized() * 4.5, c); f.rotation_euler = POSE["rot" + sd]; fist(f, 700 + sg * 20)
    return J


POSE = {"R": ((-19, 0, 19), (-37, -3, 25), (-31, -25, 30)), "L": ((19, 0, 17), (30, -1, 4), (27, -13, -8)), "rotR": (R(16), R(-6), R(20)), "rotL": (R(20), R(0), R(-14))}


def cloud(p, w, seed, flat=.42):
    if "pf" not in GI:
        GI["pf"] = [puff("cloudq", 40 + i, mats()["cl"], 20) for i in range(5)]
    r = random.Random(seed)
    for i in range(6):
        o = bpy.data.objects.new("cloud", GI["pf"][r.randrange(5)]); COL.objects.link(o); k = r.uniform(.35, .62) * (1 - .10 * abs(i - 2.5)); o.scale = (w * k, w * k * .8, w * k * flat * 1.5); o.location = Vector(p) + Vector(((i - 2.5) * w * .36, r.uniform(-.2, .2) * w, r.uniform(-.06, .06) * w)); o.rotation_euler = (0, 0, r.uniform(0, 6)); o.visible_shadow = False


def island(p, w, seed, fall=True, trees=60):
    """a piece of land in the sky: green on top, hanging rock below, a river that falls off its edge"""
    r = random.Random(seed); P0 = Vector(p); L = [stone("isl", P0 + Vector((0, 0, -w * .13)), w * .5, seed, (1.15, .9, .30), moss=.35, n=30), stone("isl", P0 + Vector((r.uniform(-.1, .1) * w, 0, -w * .36)), w * .33, seed + 1, (1.05, .9, .95), moss=2)]
    for i in range(9):
        a = r.uniform(0, 6.283); q = r.uniform(.12, .40) * w; L.append(stone("isl", P0 + Vector((q * math.cos(a) * 1.1, q * math.sin(a) * .85, -w * (.62 - q / w * .95) * r.uniform(.7, 1.0))), w * r.uniform(.09, .17), seed + 5 + i, (.8, .8, r.uniform(1.2, 2.2)), moss=2, n=16))
    for i in range(4):
        a = r.uniform(0, 6.283); q = r.uniform(.05, .3) * w; L.append(stone("isl", P0 + Vector((q * math.cos(a), q * math.sin(a), w * .03)), w * r.uniform(.05, .10), seed + 30 + i, (1, 1, 1.2), moss=.5, n=14))
    grow(L[0], trees, w * .022, r); [setattr(o, "visible_shadow", w > 20) for o in L]
    if fall:
        x = P0.x + r.uniform(-.25, .25) * w; y = P0.y - w * .43; n = 14; V = [(x + sg * w * (.028 + .012 * j / n + .004 * math.sin(j * 2.1 + sg)), y - w * .05 * math.sin(min(1, j / 4) * 1.57), P0.z - w * .02 - j / n * w * 1.5) for j in range(n + 1) for sg in (-1, 1)]; mesh("fall", V, [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(n)], mats()["wa"]).visible_shadow = False
