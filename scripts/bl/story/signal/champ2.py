"""The Champion, rebuilt: heroic anatomy (chest, back, shoulders, arms), a real drawn head with hair and brows,
tight tank top, hand wraps and belt cut from his own body so they follow the muscles."""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..")); sys.path.insert(0, os.path.join(HERE, "..", "..", "real"))
import bpy, bmesh
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
import toonkit as K
TG = "/root/.config/blender/5.3/extensions/user_default/mpfb/data/targets"
SKIN, SKIN_S = "#d9986c", "#9c5a56"

SHAPE = {"torso/torso-vshape-incr": 1.0, "torso/torso-muscle-pectoral-incr": 1.5, "torso/torso-muscle-dorsi-incr": 1.3,
         "torso/torso-scale-horiz-incr": 0.6, "torso/measure-shoulder-dist-incr": 0.6, "stomach/stomach-tone-incr": 0.9,
         "neck/measure-neck-circ-incr": 1.1, "chin/chin-width-incr": 0.6, "chin/chin-prominent-incr": 0.5, "chin/chin-bones-incr": 0.5,
         "head/head-square": 0.8, "eyebrows/eyebrows-trans-forward": 0.5}
for s in "lr":
    SHAPE.update({f"arms/{s}-upperarm-muscle-incr": 2.0, f"arms/{s}-upperarm-shoulder-muscle-incr": 1.8,
                  f"arms/{s}-lowerarm-muscle-incr": 1.9, f"hands/{s}-hand-scale-incr": 1.3,
                  f"legs/{s}-upperleg-muscle-incr": 1.0, f"legs/{s}-lowerleg-muscle-incr": 0.5})
EXPR = {"eye-left-opened-up": 0.9, "eye-right-opened-up": 0.9, "eyebrows-left-inner-up": 0.6, "eyebrows-right-inner-up": 0.6,
        "mouth-open": 0.55, "mouth-retraction": 0.4}


def smooth(o):
    for p in o.data.polygons:
        p.use_smooth = True


def only_body(o):
    """drop the helper geometry (joints, clothes helpers) for good"""
    gi = o.vertex_groups["body"].index
    bm = bmesh.new(); bm.from_mesh(o.data)
    dl = bm.verts.layers.deform.verify()
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if gi not in v[dl]], context="VERTS")
    bm.to_mesh(o.data); bm.free()
    for m in list(o.modifiers):
        if m.type == "MASK":
            o.modifiers.remove(m)


def isocut(bm, mw, field):
    """cut the mesh exactly along field = 0 and keep the positive side: clean garment edges"""
    val = {v: field(mw @ v.co) for v in bm.verts}
    for e in list(bm.edges):
        a, b = e.verts
        fa, fb = val[a], val[b]
        if fa * fb < 0:
            t = fa / (fa - fb)
            if 0.02 < t < 0.98:
                ne, nv = bmesh.utils.edge_split(e, a, t)
                val[nv] = 0.0
            else:
                val[a if t <= 0.02 else b] = 0.0
    zero = [v for v in bm.verts if val[v] == 0.0]
    for f in list(bm.faces):
        z = [v for v in f.verts if val[v] == 0.0]
        if len(z) == 2 and any(val[v] > 0 for v in f.verts) and any(val[v] < 0 for v in f.verts):
            try:
                bmesh.utils.face_split(f, z[0], z[1])
            except ValueError:
                pass
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if any(val[v] < 0 for v in f.verts)], context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")


def shell(body, name, field, push, mat, rim=0.012):
    """garment = the body's own faces, pushed out, cut along field(p) = 0"""
    o = body.copy(); o.data = body.data.copy(); o.name = name
    body.users_collection[0].objects.link(o)
    mw = o.matrix_world
    bm = bmesh.new(); bm.from_mesh(o.data)
    isocut(bm, mw, field)
    s = mw.to_scale().x
    for v in bm.verts:
        v.normal_update()
    nrm = {v: v.normal.copy() for v in bm.verts}
    for v in bm.verts:
        v.co += nrm[v] * push / s
    bm.to_mesh(o.data); bm.free()
    sd = o.modifiers.new("rim", "SOLIDIFY"); sd.thickness = rim / s; sd.offset = -1
    while o.modifiers[0] != sd:
        with bpy.context.temp_override(object=o):
            bpy.ops.object.modifier_move_up(modifier="rim")
    o.data.materials.clear(); o.data.materials.append(mat)
    return o


def trim_legs(body, z, sx):
    mw = body.matrix_world
    arm = {g.index for g in body.vertex_groups if any(k in g.name for k in ("arm", "wrist", "finger", "metacarpal", "hand"))}
    bm = bmesh.new(); bm.from_mesh(body.data)
    dl = bm.verts.layers.deform.verify()
    kill = [v for v in bm.verts if (mw @ v.co).z < z and not any(g in arm and w > 0.05 for g, w in v[dl].items())]
    bmesh.ops.delete(bm, geom=kill, context="VERTS")
    bm.to_mesh(body.data); bm.free()


def to_bone(o, rig, bone):
    mw = o.matrix_world.copy()
    o.parent = rig; o.parent_type = "BONE"; o.parent_bone = bone
    bpy.context.view_layer.update()
    o.matrix_world = mw


def build():
    import human
    from bl_ext.user_default.mpfb.services.humanservice import HumanService
    from bl_ext.user_default.mpfb.services.targetservice import TargetService as TS
    before = set(bpy.data.objects)
    orig = HumanService.create_human

    def patched(**kw):
        b = orig(**kw)
        for k, v in SHAPE.items():
            sk = TS.load_target(b, os.path.join(TG, k + ".target.gz"), weight=v)
            if v > 1:
                sk.slider_max = 3.0
                sk.value = v
        for k, v in EXPR.items():
            TS.load_target(b, os.path.join(TG, "expression/units/caucasian", k + ".target.gz"), weight=v)
        return b
    HumanService.create_human = staticmethod(patched)
    try:
        body = human.make_person(gender=1.0, age=0.5, muscle=1.0, weight=0.62, height=0.72, hair=None,
                                 clothes=("cortu_cargo_pants", "toigo_ankle_boots_male"), subdiv=0)
    finally:
        HumanService.create_human = staticmethod(orig)
    new = [o for o in bpy.data.objects if o not in before]
    rig = next(o for o in new if o.type == "ARMATURE")
    TS.bake_targets(body)
    only_body(body)
    parts = {"rig": rig, "body": body}
    for o in new:
        if o.type != "MESH" or o is body:
            continue
        n = o.name.lower()
        if any(k in n for k in ("eyebrow", "eyelash")):
            bpy.data.objects.remove(o, do_unlink=True)
        elif "high-poly" in n:
            parts["eyes"] = o
        elif "teeth" in n:
            parts["teeth"] = o
        elif "tongue" in n:
            parts["tongue"] = o
        elif "pant" in n:
            parts["pants"] = o
        elif "boot" in n:
            parts["boots"] = o
    M = lambda k, m: (parts[k].data.materials.clear(), parts[k].data.materials.append(m))
    M("body", K.paint("ch_skin", SKIN, SKIN_S, at=0.30, hi="#eeb482", hi_at=0.84))
    M("pants", K.paint("ch_pants", "#3b3f58", "#20203a", at=0.3))
    M("boots", K.paint("ch_boots", "#2b2730", "#15121d", at=0.3, hi="#5a5468", hi_at=0.8))
    M("teeth", K.flat("ch_teeth", "#f7f1e4")); M("tongue", K.flat("ch_tongue", "#b0484c"))
    pts = [body.matrix_world @ v.co for v in body.data.vertices]
    H = max(p.z for p in pts)
    J = lambda b: rig.matrix_world @ rig.data.bones[b].head_local
    sh, nk, pel = J("upperarm01.L"), J("neck01"), J("upperleg01.L")
    sx = abs(sh.x)
    trim_legs(body, pel.z + 0.0, sx)
    red = K.paint("ch_tank", "#d42a33", "#7c1236", at=0.3, hi="#f2564f", hi_at=0.9)

    def tank(p):
        # arm holes: an ellipse around each shoulder; scoop: an ellipse at the neck; hem at the hips
        hole = (((abs(p.x) - sx * 1.12) / (sx * 0.42)) ** 2 + ((p.z - sh.z - 0.01) / 0.17) ** 2) - 1
        depth = 0.17 if p.y < sh.y else 0.09
        neck = ((p.x / (sx * 0.56)) ** 2 + ((p.z - nk.z - 0.05) / (depth + 0.05)) ** 2) - 1
        side = (sx * 1.12 - abs(p.x)) * 4
        return min(hole, neck, side, (p.z - pel.z - 0.03) * 8, (nk.z + 0.04 - p.z) * 8)
    parts["tank"] = shell(body, "ch_tank", tank, 0.010, red)
    parts["belt"] = shell(body, "ch_belt", lambda p: min(p.z - pel.z - 0.045, pel.z + 0.115 - p.z, 0.27 - abs(p.x)), 0.034,
                          K.paint("ch_belt", "#f0b73a", "#a4642c", at=0.3, hi="#ffe08a", hi_at=0.85))
    for sd in "LR":
        el, wr = J("lowerarm01." + sd), J("wrist." + sd)
        ax = (wr - el); ln = ax.length; ax.normalize()
        parts["wrap" + sd] = shell(body, "ch_wrap" + sd, lambda p, el=el, ax=ax, ln=ln: min((p - el).dot(ax) - 0.45 * ln, 1.12 * ln - (p - el).dot(ax),
                                                                              0.14 - ((p - el) - ax * (p - el).dot(ax)).length), 0.007,
                                   K.paint("ch_wrap" + sd, "#f3ead8", "#a893b4", at=0.3))
    for k in ("body", "tank", "belt", "wrapL", "wrapR", "pants", "boots"):
        o = parts[k]; smooth(o)
        m = o.modifiers.new("sub", "SUBSURF"); m.levels = m.render_levels = 1
    smooth(parts["eyes"])
    head(parts, H)
    for o in bpy.data.objects:
        if o not in before:
            o.pass_index = 5
    return parts


def head(parts, H, pre="ch", hair="#2a1d2e", style="spiky", wide=1.0):
    rig, body, eyes = parts["rig"], parts["body"], parts["eyes"]
    bpy.context.view_layer.update()
    ev = [eyes.matrix_world @ v.co for v in eyes.data.vertices]
    C = {}
    for sd, sg in (("L", 1), ("R", -1)):
        q = [p for p in ev if p.x * sg > 0]
        c = (Vector((min(p[i] for p in q) for i in range(3))) + Vector((max(p[i] for p in q) for i in range(3)))) / 2
        rad = max(p.x for p in q) - c.x
        C[sg] = (c, rad)
    # simple drawn eyes: white ball, dark iris
    # the clear cornea mesh is replaced by clean spheres
    bpy.data.objects.remove(eyes, do_unlink=True)
    white, iris = K.paint("ch_eyew", "#fffaf0", "#c9bcd8", at=0.12), K.flat("ch_iris", "#1a1420")
    col = body.users_collection[0]
    parts["eyes"] = []
    for sg, (c, rad) in C.items():
        for nm, r, off, mt in (("w", rad * 1.0, 0, white), ("i", rad * 0.40, rad * 0.72, iris)):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=r, location=c + Vector((0, -off, 0)))
            o = bpy.context.object; o.name = "ch_eye_%s%d" % (nm, sg); smooth(o)
            o.data.materials.append(mt)
            to_bone(o, rig, "head"); parts["eyes"].append(o)
    bm = bmesh.new(); bm.from_mesh(body.data); bm.transform(body.matrix_world)
    tree = BVHTree.FromBMesh(bm); bm.free()
    hairm = K.paint(pre + "_hair", hair, "#120c1a" if pre == "ch" else None, at=0.3, hi="#5a4568" if pre == "ch" else None, hi_at=0.75)
    # brows: tapered strokes lying on the brow ridge
    for sg, (c, rad) in C.items():
        cu = bpy.data.curves.new("brow", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.0085; cu.bevel_resolution = 3
        sp = cu.splines.new("POLY"); n = 9; sp.points.add(n - 1)
        for k in range(n):
            u = k / (n - 1)
            x = c.x + sg * rad * (-1.05 + 2.7 * u)
            z = c.z + rad * (1.55 + 0.75 * math.sin(math.pi * min(1, 0.25 + u * 0.75)) - 0.35 * u)
            hit = tree.ray_cast(Vector((x, c.y - 0.3, z)), Vector((0, 1, 0)))[0] or Vector((x, c.y - 0.02, z))
            sp.points[k].co = (*(hit + Vector((0, -0.001, 0))), 1)
            sp.points[k].radius = (0.75 + 0.6 * math.sin(math.pi * u)) * (1 - 0.6 * u)
        o = bpy.data.objects.new("ch_brow%d" % sg, cu); col.objects.link(o); cu.materials.append(hairm); to_bone(o, rig, "head")
    # hair: a cap cut from the skull and chunky swept-back locks
    ec = (C[1][0] + C[-1][0]) / 2
    rad = C[1][1]
    hc = Vector((0, ec.y + 0.085, ec.z + 0.03))

    def cap(p):
        fr = (p.y - ec.y)
        drop = {"spiky": 0.1, "short": 0.1, "bob": 0.22}[style]
        line = ec.z + 0.062 - drop * max(0, min(1, (fr - 0.05) / 0.09))
        return p.z - line
    cp = shell(body, pre + "_haircap", cap, {"spiky": 0.006, "short": 0.016, "bob": 0.024}[style], hairm); smooth(cp); cp.pass_index = 5
    if pre == "ch":
        tv = [parts["teeth"].matrix_world @ v.co for v in parts["teeth"].data.vertices]
        mz = (min(p.z for p in tv) + max(p.z for p in tv)) / 2

        def beard(p):
            lip = ((p.x / .036) ** 2 + ((p.z - mz) / .024) ** 2) - 1.0 if p.y < ec.y + .03 else 9
            top = mz + .030 + max(0, p.y - ec.y - .01) * .75 - p.z      # moustache line rising to the sideburns
            low = p.z - (mz - .085 + max(0, p.y - ec.y - .02) * .55)
            back = ec.y + .088 - p.y
            return min(lip * .02, top, low, back)
        bd = shell(body, "ch_beard", beard, .009, hairm, rim=.008); smooth(bd); bd.pass_index = 5
        parts["beard"] = bd
    if style != "spiky":
        return
    rnd = random.Random(4)
    vs, fs = [], []
    for row, (el, cnt, L) in enumerate(((28, 9, 0.075), (45, 11, 0.09), (62, 10, 0.095), (80, 7, 0.09), (100, 7, 0.08))):
        for k in range(cnt):
            az = math.radians(-78 + 156 * k / (cnt - 1) + rnd.uniform(-5, 5))
            e = math.radians(el + rnd.uniform(-4, 4))
            d = Vector((math.sin(az) * math.cos(e), -math.cos(az) * math.cos(e), math.sin(e))).normalized()
            hit, nr, _, _ = tree.ray_cast(hc + d * 0.4, -d)
            if hit is None or cap(hit) < -0.004:
                continue
            g = (nr * 0.75 + Vector((0.12 * math.sin(az), 0.55, 0.55))).normalized()
            sidev = g.cross(nr).normalized()
            l = L * rnd.uniform(0.85, 1.2); w = 0.021
            b = len(vs)
            for j, (s_, wk) in enumerate(((0.0, 1.0), (0.4, 0.95), (0.75, 0.55))):
                q = hit - nr * 0.006 + g * l * s_ + Vector((0, 0.03, -0.012)) * s_ * s_
                for m in range(6):
                    a = 2 * math.pi * m / 6
                    vs.append(q + (sidev * math.cos(a) + nr * 0.6 * math.sin(a)) * w * wk)
                if j:
                    for m in range(6):
                        a0, a1 = b + (j - 1) * 6 + m, b + (j - 1) * 6 + (m + 1) % 6
                        fs.append((a0, a1, a1 + 6, a0 + 6))
            vs.append(hit + g * l + Vector((0, 0.03, -0.012)))
            for m in range(6):
                fs.append((b + 12 + m, b + 12 + (m + 1) % 6, len(vs) - 1))
    me = bpy.data.meshes.new("ch_locks"); me.from_pydata([tuple(v) for v in vs], [], fs); me.materials.append(hairm)
    o = bpy.data.objects.new("ch_locks", me); col.objects.link(o)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    to_bone(o, rig, "head")


def citizen(i, g, clothes, cols, skin, hair, style, age=0.5, weight=0.5, height=0.5):
    """onlooker with the same drawn treatment"""
    import human
    from bl_ext.user_default.mpfb.services.humanservice import HumanService
    from bl_ext.user_default.mpfb.services.targetservice import TargetService as TS
    before = set(bpy.data.objects)
    orig = HumanService.create_human

    def patched(**kw):
        b = orig(**kw)
        for k, v in EXPR.items():
            TS.load_target(b, os.path.join(TG, "expression/units/caucasian", k + ".target.gz"), weight=v * (0.5 + 0.17 * (i % 4)))
        return b
    HumanService.create_human = staticmethod(patched)
    try:
        body = human.make_person(gender=g, age=age, muscle=0.5, weight=weight, height=height, hair=None, clothes=clothes, subdiv=0)
    finally:
        HumanService.create_human = staticmethod(orig)
    new = [o for o in bpy.data.objects if o not in before]
    TS.bake_targets(body)
    only_body(body)
    parts = {"rig": next(o for o in new if o.type == "ARMATURE"), "body": body}
    pre = "cz%d" % i
    for o in new:
        if o.type != "MESH":
            continue
        n = o.name.lower()
        if any(k in n for k in ("eyebrow", "eyelash", "tongue", "teeth")):
            bpy.data.objects.remove(o, do_unlink=True)
            continue
        if "high-poly" in n:
            parts["eyes"] = o
            continue
        c = skin if o is body else "#f4ece0" if "teeth" in n else cols[2] if any(k in n for k in ("shoe", "flat", "boot")) else \
            cols[1] if "pant" in n else cols[0]
        o.data.materials.clear()
        o.data.materials.append(K.paint(pre + "_" + n[-14:], c, K.shade_of(c), at=0.3))
        smooth(o)
        if o is not body:
            d = o.modifiers.new("puff", "DISPLACE"); d.mid_level = 0; d.strength = 0.006 / o.matrix_world.to_scale().x
    pts = [body.matrix_world @ v.co for v in body.data.vertices]
    head(parts, max(p.z for p in pts), pre, hair, style)
    # onlookers are small in frame: a third of the body mesh is plenty
    m = body.modifiers.new("dec", "DECIMATE"); m.ratio = 0.33
    with bpy.context.temp_override(object=body, active_object=body):
        bpy.ops.object.modifier_move_to_index(modifier="dec", index=0); bpy.ops.object.modifier_apply(modifier="dec")
    return parts["rig"]


SPECS = [
    (1.0, ("elvs_crude_t-shirt_male", "cortu_cargo_pants", "shoes02"), ("#3f8f6b", "#4a5068", "#e9e4dc"), "#e8b48c", "#6b3a22", "spiky"),
    (0.0, ("joepal_crude_t-shirt_female", "toigo_wool_pants", "toigo_flats"), ("#b8569a", "#31406e", "#4a3a34"), "#f0c6a0", "#a8552a", "bob"),
    (1.0, ("toigo_fisherman_sweater", "toigo_wool_pants", "shoes03"), ("#e2a83c", "#4a4f5c", "#e8e8ea"), "#9a6244", "#1d1620", "short"),
    (0.0, ("toigo_fisherman_sweater", "toigo_wool_pants", "toigo_flats"), ("#4d7fc4", "#5a3f58", "#2a2a2e"), "#d99e74", "#2b1a20", "bob"),
    (1.0, ("elvs_crude_t-shirt_male", "toigo_wool_pants", "shoes02"), ("#7a5cae", "#38465a", "#d8d4cc"), "#f0c49c", "#d8b050", "spiky"),
    (0.0, ("toigo_basic_tucked_t-shirt", "cortu_cargo_pants", "shoes02"), ("#e8e0cc", "#a04a44", "#e8e8ea"), "#7d5238", "#1a1218", "bob"),
]


def hero():
    """the hero in the same paint: pale round head, red band, blue shirt"""
    import hero3 as H
    before = set(bpy.data.objects)
    h = H.Hero()
    face = H.face_png(eyes="calm", brows="calm", smile=0.35, look=(0.0, 0.0))
    body = K.paint("he_skin", "#f6ece6", "#b9a6cc", at=0.3)
    for o in bpy.data.objects:
        if o in before or o.type != "MESH":
            continue
        o.pass_index = 5
        n = o.name.lower()
        if o is h.head:
            m = K.paint("he_face", "#ffffff", "#c0aed2", img=face, at=0.3)
        elif o is h.body or o is h.neck:
            m = body
        elif o.parent is h.head:
            m = bpy.data.materials.get("he_band") or K.paint("he_band", "#e23a34", "#8a1a40", at=0.3)
        elif "polo" in n or "shirt" in n:
            m = K.paint("he_shirt", "#4b86d8", "#2f4a98", at=0.3, hi="#76adf0", hi_at=0.88)
        elif "cargo" in n:
            m = K.paint("he_pants", "#39436b", "#1f2145", at=0.3)
        else:
            m = K.paint("he_shoes", "#f7f4ee", "#a99fc4", at=0.3)
        o.data.materials.clear(); o.data.materials.append(m)
    h.rig.name = "HERO"
    return h


def save_chars(path):
    """build everyone once and keep them in a .blend: scene iterations then load in seconds"""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    hero()
    p = build(); p["rig"].name = "CHAMP"
    for i, sp in enumerate(SPECS):
        citizen(i, *sp, age=(0.5, 0.45, 0.6, 0.5, 0.42, 0.55)[i], weight=(0.45, 0.4, 0.6, 0.5, 0.35, 0.5)[i],
                height=(0.6, 0.45, 0.65, 0.4, 0.7, 0.5)[i]).name = "CZ%d" % i
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=False)
    print("CHARSOK")


if __name__ == "__main__" and sys.argv[1] == "chars":
    save_chars(sys.argv[2])
elif __name__ == "__main__":  # lab
    bpy.ops.wm.read_factory_settings(use_empty=True)
    out = sys.argv[1]
    sc = K.setup(960, 960, 8)
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = K.lin("#cfe0ee")
    p = build()
    s = bpy.data.lights.new("s", "SUN"); s.energy = 3.0; s.angle = 0.01
    so = bpy.data.objects.new("s", s); so.rotation_euler = (math.radians(48), 0, math.radians(-40)); sc.collection.objects.link(so)
    sc.world.light_settings if hasattr(sc.world, "light_settings") else None
    K.sky_flat(w, "#cfe0ee")
    c = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("c", c); sc.collection.objects.link(cam); sc.camera = cam
    import human
    human.pose(p["rig"], **human.arms_down())
    from PIL import Image
    import numpy as np
    tiles = []
    for nm, pos, tg, ln in (("a", (1.6, -4.2, 1.2), (0, 0, 1.0), 50), ("b", (0.35, -1.0, 1.75), (0, 0, 1.72), 50)):
        cam.location = Vector(pos); cam.rotation_euler = (Vector(tg) - Vector(pos)).to_track_quat("-Z", "Y").to_euler(); c.lens = ln
        K.render(out + nm)
        im = np.asarray(Image.open(out + nm + "_rgb.png").convert("RGB")).astype(float)
        ik = K.ink(np.load(out + nm + "_buf.npz"))
        ik = ik.reshape(960, 2, 960, 2).mean((1, 3))[..., None]
        tiles.append(im * (1 - ik) + np.array([22, 14, 28]) * ik)
    Image.fromarray(np.concatenate(tiles, 1).astype("uint8")).save(out + "lab.png")
    print("LABOK")
