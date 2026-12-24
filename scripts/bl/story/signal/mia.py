"""Mia, a small human girl in the Champion's drawing style. python3 mia.py <in.blend> <out.blend>: adds armature MIA"""
import sys, math
SRC, DST = sys.argv[1:3]; sys.argv = ["x"]
from champ2 import *
import champ2 as C2
bpy.ops.wm.open_mainfile(filepath=SRC)
import human
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService as TS
LOOK = {"eyes/l-eye-scale-incr": 1.9, "eyes/r-eye-scale-incr": 1.9, "neck/measure-neck-circ-decr": 1.0, "head/head-round": .7, "nose/nose-scale-vert-decr": .5, "nose/nose-scale-horiz-decr": .5}
SMILE = {"mouth-corner-puller": .75, "eye-left-opened-up": .55, "eye-right-opened-up": .55, "eyebrows-left-inner-up": .35, "eyebrows-right-inner-up": .35}
before = set(bpy.data.objects); orig = HumanService.create_human


def patched(**kw):
    b = orig(**kw)
    for D, base in ((LOOK, ""), (SMILE, "expression/units/caucasian/")):
        for k, v in D.items():
            p = os.path.join(TG, base + k + ".target.gz")
            if os.path.exists(p):
                sk = TS.load_target(b, p, weight=v)
                if v > 1:
                    sk.slider_max = 3.0; sk.value = v
            else:
                print("NOTARGET", k)
    return b


HumanService.create_human = staticmethod(patched)
body = human.make_person(gender=0.0, age=.13, muscle=.45, weight=.45, height=.5, hair=None, clothes=("joepal_crude_t-shirt_female", "cortu_cargo_pants", "shoes02"), subdiv=0)
HumanService.create_human = staticmethod(orig)
new = [o for o in bpy.data.objects if o not in before]; TS.bake_targets(body); only_body(body)
parts = {"rig": next(o for o in new if o.type == "ARMATURE"), "body": body}; rig = parts["rig"]; rig.name = "MIA"
for o in new:
    if o.type != "MESH":
        continue
    n = o.name.lower()
    if any(k in n for k in ("eyebrow", "eyelash", "tongue", "teeth")):
        bpy.data.objects.remove(o, do_unlink=True); continue
    if "high-poly" in n:
        parts["eyes"] = o; continue
    c, nm = ("#f2bf98", "mia_skin") if o is body else ("#ffd24d", "mia_shoes") if "shoe" in n else ("#7a62b8", "mia_pants") if "pant" in n else ("#ff7fa8", "mia_shirt")
    o.data.materials.clear(); o.data.materials.append(K.paint(nm, c, K.shade_of(c), at=.3)); smooth(o); o.name = nm
    if o is not body:
        d = o.modifiers.new("puff", "DISPLACE"); d.mid_level = 0; d.strength = .005 / o.matrix_world.to_scale().x
    q = o.modifiers.new("sub", "SUBSURF"); q.levels = q.render_levels = 1
bpy.context.view_layer.update()
ev = [parts["eyes"].matrix_world @ v.co for v in parts["eyes"].data.vertices]; L_ = [p for p in ev if p.x > 0]
rad = (max(p.x for p in L_) - min(p.x for p in L_)) / 2; ec = Vector((0, sum(p.y for p in L_) / len(L_), (min(p.z for p in L_) + max(p.z for p in L_)) / 2)); print("EYE", rad, ec)
pts = [body.matrix_world @ v.co for v in body.data.vertices]; H = max(p.z for p in pts); hd = [p for p in pts if p.z > ec.z - .02]; hw = max(p.x for p in hd); yb = max(p.y for p in hd); yf = min(p.y for p in hd)
head(parts, H, "mia", "#7a3f2a", "short")                       # eyes, brows; the cap is replaced by one with a fringe
cp = next(o for o in bpy.data.objects if o.name.startswith("mia_haircap")); hairm = cp.data.materials[0]; bpy.data.objects.remove(cp, do_unlink=True)


def hair(p):
    fr = (p.y - yf) / (yb - yf); a = p.x / hw                       # fringe with soft locks in front, over the ears at the sides, down to the nape behind
    front = ec.z + rad * 2.3 + .010 * abs(math.sin(a * 5.2 + .6)) 
    k = max(0, min(1, (fr - .22) / .30)); k = k * k * (3 - 2 * k); return p.z - (front * (1 - k) + (ec.z - rad * 2.6) * k)


for o in list(bpy.data.objects):                                   # thin soft brows, big dark eyes
    if o in before:
        continue
    if o.name.startswith("ch_brow"):
        o.data.bevel_depth *= .5
    elif o.name.startswith("ch_eye_i"):
        for v in o.data.vertices:
            v.co.x *= 1.55; v.co.z *= 1.55; v.co.y *= .8
bm = bmesh.new(); bm.from_mesh(body.data); bm.transform(body.matrix_world); tree = BVHTree.FromBMesh(bm); bm.free()
J = lambda n: rig.matrix_world @ rig.data.bones[n].head_local
lip = min((p for p in pts if abs(p.x) < .004 and ec.z - .075 < p.z < ec.z - .045), key=lambda p: p.y).z; mz = ec.z - .0455
ink_ = K.flat("mia_mouth", "#5a1e2c")
for nm, half, sag, dep in (("smile", .0165, .0065, .0017),):
    cu = bpy.data.curves.new(nm, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = dep; cu.bevel_resolution = 2; sp = cu.splines.new("POLY"); n = 15; sp.points.add(n - 1)
    for k in range(n):
        u = 2 * k / (n - 1) - 1; x = u * half; z = mz - sag * (1 - u * u); h_ = tree.ray_cast(Vector((x, yf - .2, z)), Vector((0, 1, 0)))[0] or Vector((x, yf, z)); sp.points[k].co = (*(h_ + Vector((0, -.0012, 0))), 1); sp.points[k].radius = .55 + .6 * (1 - u * u)
    o = bpy.data.objects.new("mia_mouth", cu); body.users_collection[0].objects.link(o); cu.materials.append(ink_); bpy.context.view_layer.update(); to_bone(o, rig, "head")
spark = K.flat("mia_spark", "#ffffff"); irs = [o for o in bpy.data.objects if o not in before and o.name.startswith("ch_eye_i")]
for o in irs:                                                     # a white spark gives the eyes life
    c = sum((o.matrix_world @ v.co for v in o.data.vertices), Vector()) / len(o.data.vertices); r = max((o.matrix_world @ v.co - c).length for v in o.data.vertices); bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=r * .30, location=c + Vector((-r * .30, -r * .60, r * .36))); q = bpy.context.object; q.name = "mia_spark"; q.data.materials.append(spark); bpy.context.view_layer.update(); to_bone(q, rig, "head")
print("LIPS", lip - ec.z, mz - ec.z)
cp = shell(body, "mia_cap", hair, .013, hairm, rim=.009); smooth(cp)
tie = K.paint("mia_tie", "#ff4f8a", "#a83068", at=.3)
for sg in (-1, 1):
    c = Vector((sg * hw * 1.0, (yf + yb) / 2 + .02, ec.z + rad * 3.2))
    for nm, off, r, m in (("tie", (0, 0, 0), (.020, .020, .020), tie), ("bun", (sg * .040, .012, -.030), (.032, .032, .062), hairm)):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=18, radius=1, location=c + Vector(off)); o = bpy.context.object; o.name = "mia_%s%d" % (nm, sg); o.scale = r; o.rotation_euler = (0, math.radians(-sg * 28), 0) if nm == "bun" else (0, 0, 0)
        if nm == "bun":                                              # a drop: thin at the tie, full at the end
            for v in o.data.vertices:
                s_ = 1 - .45 * max(0, v.co.z); v.co.x *= s_; v.co.y *= s_
        smooth(o); o.data.materials.append(m); bpy.context.view_layer.update(); to_bone(o, rig, "head")
for o in bpy.data.objects:
    if o not in before:
        o.pass_index = 5
        for c in o.users_collection:
            pass
rig.location = (0, 0, 0); print("MIA height", H)
bpy.ops.wm.save_as_mainfile(filepath=DST, compress=True); print("MIAOK")
