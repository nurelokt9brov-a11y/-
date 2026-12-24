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
    c, nm = ("#f2bf98", "mia_skin") if o is body else ("#ece2d2", "mia_shoes") if "shoe" in n else ("#51659a", "mia_pants") if "pant" in n else ("#dd7284", "mia_shirt")
    o.data.materials.clear(); o.data.materials.append(K.paint(nm, c, K.shade_of(c), at=.3)); smooth(o); o.name = nm
    if o is not body:
        d = o.modifiers.new("puff", "DISPLACE"); d.mid_level = 0; d.strength = .005 / o.matrix_world.to_scale().x
    q = o.modifiers.new("sub", "SUBSURF"); q.levels = q.render_levels = 1
bpy.context.view_layer.update()
ev = [parts["eyes"].matrix_world @ v.co for v in parts["eyes"].data.vertices]; L_ = [p for p in ev if p.x > 0]
rad = (max(p.x for p in L_) - min(p.x for p in L_)) / 2; ec = Vector((0, sum(p.y for p in L_) / len(L_), (min(p.z for p in L_) + max(p.z for p in L_)) / 2)); print("EYE", rad, ec)
pts = [body.matrix_world @ v.co for v in body.data.vertices]; H = max(p.z for p in pts); hd = [p for p in pts if p.z > ec.z - .02]; hw = max(p.x for p in hd); yb = max(p.y for p in hd); yf = min(p.y for p in hd)
bpy.data.objects.remove(parts["eyes"], do_unlink=True)
# ---- a new smooth head: soft cheeks, small chin, tiny nose; everything else is drawn on it
from mia_face import mia_png
chin = ec.z - .070; HX, HY, HZ = .080, .092, .106; HC = Vector((0, (yf + yb) / 2 - .002, chin + HZ * .985)); TEX = os.path.join(os.path.dirname(DST), "miatex"); os.makedirs(TEX, exist_ok=True)


def surf(x, y, z, k=1.0):
    """unit direction -> point on the head (k scales it for hair)"""
    w = 1 - .10 * max(0, -z - .30) ** 1.2 + .05 * math.exp(-((z + .42) / .30) ** 2) + .03 * max(0, z); f = max(0, -y)
    p = Vector((x * w * HX, y * (1 - .06 * f) * (1 - .10 * max(0, -z)) * HY, z * HZ)) * k
    if k < 1.01:
        zz = p.z / HZ / k; f0 = y < 0; br = 1 / (1 + math.exp((zz - .02) / .05)) / (1 + math.exp(-(zz + .385) / .018)); t = max(0, min(1, (.05 - zz) / .40))   # bridge, tip, lips, chin, eye hollows
        p.y -= f0 * ((.0025 + .0125 * t ** 1.5) * br * math.exp(-(p.x / (.0065 + .0045 * t)) ** 2) + .0030 * math.exp(-(p.x / .020) ** 2 - ((zz + .59) / .075) ** 2) + .0055 * math.exp(-(p.x / .020) ** 2 - ((zz + .84) / .12) ** 2) - .0035 * math.exp(-((abs(p.x) - .031) / .015) ** 2 - ((zz + .08) / .12) ** 2))
    return HC + p


bm = bmesh.new(); bm.from_mesh(body.data); mw = body.matrix_world                    # the old head goes, the neck stays
bmesh.ops.delete(bm, geom=[v for v in bm.verts if (mw @ v.co).z > chin + .022], context="VERTS")
ny, wi = HC.y + .010, mw.inverted()                                     # slim round neck that ends inside the new head, no old jaw left
for v in bm.verts:
    p = mw @ v.co; k = max(0, min(1, (p.z - (chin - .050)) / .030)); k = k * k * (3 - 2 * k)
    if k > 0 and abs(p.x) < .09:
        a = math.atan2(p.y - ny, p.x); r = math.hypot(p.x, p.y - ny); r2 = r + (min(r, .027) - r) * k; v.co = wi @ Vector((r2 * math.cos(a), ny + r2 * math.sin(a), p.z))
bm.to_mesh(body.data); bm.free()
sh, pa = bpy.data.objects["mia_shirt"], bpy.data.objects["mia_pants"]; ms = sh.matrix_world; tor = [v for v in sh.data.vertices if abs((ms @ v.co).x) < .11]; hem = min((ms @ v.co).z for v in tor); si = ms.inverted(); print("HEM", hem)
def prof(z, f):
    q = [f(ms @ v.co) for v in tor if abs((ms @ v.co).z - z) < .02]; return max(q) if q else None


zs = [hem + .24 * i / 24 for i in range(25)]; xw = [prof(z, lambda p: abs(p.x)) or .09 for z in zs]; yf_ = [prof(z, lambda p: HC.y - p.y) or .05 for z in zs]; TW, TF = min(.088, max(xw[2:14])), min(yf_[8:18]); print("TORSO", TW, TF)
for v in tor:                                                            # a straight, loose child's tee: no waist, flat front
    p = ms @ v.co; i = max(0, min(24, round((p.z - hem) / .01))); k = max(0, min(1, (hem + .20 - p.z) / .05))
    p.x *= 1 + (TW / max(xw[i], .05) - 1) * k * (xw[i] < TW)
    if p.y < HC.y:
        lim = HC.y - TF - .004; p.y = max(p.y, lim)
    v.co = si @ p
for v in tor:                                                            # an even hem that hangs clear of the trousers
    p = ms @ v.co; t = max(0, min(1, (hem + .10 - p.z) / .10))
    if p.z < hem + .012:
        p.z = hem - .006
    v.co = si @ Vector((p.x * (1 + .09 * t), HC.y + (p.y - HC.y) * (1 + .09 * t), p.z))
armg = {g.index for g in sh.vertex_groups if any(q in g.name.lower() for q in ("arm", "shoulder", "clavicle", "breast"))}; keep = {}
for v in tor:                                                            # the sides of the tee do not follow the arms
    z = (ms @ v.co).z; k = max(0, min(1, (hem + .25 - z) / .05))
    if k > 0:
        gs = [(g.group, g.weight) for g in v.groups]; body_ = sum(w for g, w in gs if g not in armg)
        for g, w in gs:
            if g in armg:
                sh.vertex_groups[g].add([v.index], w * (1 - k), "REPLACE")
            elif body_ > .001:
                sh.vertex_groups[g].add([v.index], w * (1 + k * (1 - body_) / body_), "REPLACE")
bm = bmesh.new(); bm.from_mesh(pa.data); mp = pa.matrix_world; bmesh.ops.delete(bm, geom=[v for v in bm.verts if (mp @ v.co).z > hem + .035], context="VERTS"); bm.to_mesh(pa.data); bm.free()
nu, nv = 128, 96; vs, fs = [], []
for j in range(nv + 1):
    e = -math.pi / 2 + math.pi * j / nv
    for i in range(nu):
        a = 2 * math.pi * i / nu; vs.append(surf(math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)))
fs = [(j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i) for j in range(nv) for i in range(nu)]
SKIN_ = "#f4c29e"; body.data.materials.clear(); skm = K.paint("mia_skin2", SKIN_, "#cb8670", at=.24); body.data.materials.append(skm)
fm_ = K.paint("mia_face", "#ffffff", "#d4b0b4", img=mia_png(TEX), at=.16)


def add(name, vs, fs, mat):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in vs], [], fs); me.materials.append(mat); o = bpy.data.objects.new(name, me); body.users_collection[0].objects.link(o); smooth(o); bpy.context.view_layer.update(); to_bone(o, rig, "head"); return o


hd_ = add("mia_head", vs, fs, fm_); uv = hd_.data.uv_layers.new(); hd_.data.materials.append(K.paint("mia_skin3", SKIN_, "#cb8670", at=.16))
for p in hd_.data.polygons:
    back = sum(vs[i].y for i in p.vertices) / 4 > HC.y - .02; p.material_index = int(back)
    for li, vi in zip(p.loop_indices, p.vertices):
        q = vs[vi] - HC; uv.data[li].uv = (.5 + q.x / HX / 2, .5 + q.z / HZ / 2)
for sg in (-1, 1):                                                       # ears
    E_ = [HC + Vector((sg * (.076 + .008 * math.cos(a) * math.cos(e)), .006 + .016 * math.cos(a) * math.sin(e) + .016 * math.sin(a) * 0, -.030 + .024 * math.sin(a))) for a in [-math.pi / 2 + math.pi * j / 10 for j in range(11)] for e in [2 * math.pi * i / 16 for i in range(16)]]
    add("mia_ear%d" % sg, E_, [(j * 16 + i, j * 16 + (i + 1) % 16, (j + 1) * 16 + (i + 1) % 16, (j + 1) * 16 + i) for j in range(10) for i in range(16)], bpy.data.materials["mia_skin3"])
hairm = K.paint("mia_hair", "#6b4030", "#40283a", at=.30)
vs, fs = [], []; nu, nv = 120, 30                                          # skull cap with a parting
for i in range(nu):
    a = 2 * math.pi * i / nu; f = max(0, -math.sin(a)); lo = math.radians(-34 + 72 * ease_h(f)) if False else math.radians(-38 + 78 * max(0, min(1, f / .75)) ** 1.3)
    for j in range(nv + 1):
        e = lo + (math.pi / 2 - lo) * j / nv; k = 1.07 + .012 * math.sin(a * 22) * math.cos(e) * (1 - j / nv) - .05 * (j == 0); vs.append(surf(math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e), k))
add("mia_cap", vs, [(i * (nv + 1) + j, ((i + 1) % nu) * (nv + 1) + j, ((i + 1) % nu) * (nv + 1) + j + 1, i * (nv + 1) + j + 1) for i in range(nu) for j in range(nv)], hairm)


def lock(name, pts, w, th, flat=None, mat=hairm):
    """a tapered strand along a smooth path; w = half width profile (start, middle, tip)"""
    n = 22; P_ = []
    for i in range(n + 1):
        t = i / n * (len(pts) - 1); k = min(int(t), len(pts) - 2); u = t - k; g = lambda q: Vector(pts[max(0, min(len(pts) - 1, q))]); p0, p1, p2, p3 = g(k - 1), g(k), g(k + 1), g(k + 2)
        P_.append(.5 * (2 * p1 + (p2 - p0) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (3 * p1 - p0 - 3 * p2 + p3) * u ** 3))
    vs, m = [], 14
    for i, p in enumerate(P_):
        t = i / n; T_ = (P_[min(n, i + 1)] - P_[max(0, i - 1)]).normalized(); N_ = (p - HC).normalized() if flat is None else Vector(flat); s_ = T_.cross(N_).normalized(); N_ = s_.cross(T_)
        ww = (w[0] + (w[1] - w[0]) * math.sin(math.pi / 2 * min(1, t / .45)) if t < .45 else w[1] * max(.02, math.cos(math.pi / 2 * (t - .45) / .55) ** .8 * (1 - w[2]) + w[2] * (1 - t)))
        vs += [p + s_ * math.cos(2 * math.pi * q / m) * ww + N_ * math.sin(2 * math.pi * q / m) * th * (ww / w[1]) for q in range(m)]
    return add(name, vs, [(i * m + q, i * m + (q + 1) % m, (i + 1) * m + (q + 1) % m, (i + 1) * m + q) for i in range(n) for q in range(m)] + [tuple(range(m))[::-1], tuple(range(n * m, n * m + m))], mat)


def on(x, z, k):                                                        # a point above the front of the head
    y = -math.sqrt(max(.0, 1 - min(.99, x * x + z * z))); return surf(x, y, z, k)


def fuse(name, L):                                                     # one drawn mass, not separate petals
    bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active = L[0]; bpy.ops.object.join(); L[0].name = name


fr = []                                                                  # side-swept fringe from a parting above her left eye
for i, (x1, x2, z2, w) in enumerate(((.02, -.18, .30, .014), (-.10, -.34, .24, .015), (-.22, -.50, .20, .015), (-.36, -.66, .12, .015), (-.50, -.80, -.02, .014), (.34, .44, .34, .013), (.44, .62, .22, .014), (.56, .80, .02, .014))):
    x0 = .24 if x1 < .3 else .28; fr.append(lock("fr%d" % i, [on(x0, .90, 1.075), on((x0 + x1) / 2, .78, 1.11), on(x1, .56, 1.12), on(x2, z2, 1.08)], (.010, w, .12), .005))
fuse("mia_fringe", fr)
for sg in (-1, 1):
    lock("mia_side%d" % sg, [surf(sg * .70, -.45, .56, 1.08), surf(sg * .93, -.32, .18, 1.10), surf(sg * .96, -.28, -.20, 1.09), surf(sg * .92, -.34, -.60, 1.06)], (.007, .0080, .10), .005)
    c = surf(sg * .74, .62, .02, 1.12); tie = K.paint("mia_tie%d" % sg, "#d8505e", "#8c3048", at=.3)
    bpy.ops.mesh.primitive_torus_add(major_radius=.0105, minor_radius=.0055, major_segments=28, minor_segments=12, location=c, rotation=(0, math.radians(sg * 60), 0)); o = bpy.context.object; o.name = "mia_tie%d" % sg; smooth(o); o.data.materials.append(tie); bpy.context.view_layer.update(); to_bone(o, rig, "head"); T_ = []
    for q, (dx, dy, ln, w) in enumerate(((0, 0, 1.0, .017), (.010, -.010, .86, .012), (-.006, .012, .93, .012), (.004, -.014, 1.06, .009), (.012, .006, .76, .010))):
        o_ = lambda a, b_, z: c + Vector((sg * a, b_, z * ln)); T_.append(lock("t%d" % q, [o_(-.004, 0, 0), o_(.022 + dx * .6, dy * .6, -.004), o_(.036 + dx, dy, -.044), o_(.032 + dx, dy * 1.3, -.095), o_(.026 + dx * 1.6, dy * 1.6, -.145)], (.008, w, .06), w * .85, flat=(0, -1, 0)))
    fuse("mia_tail%d" % sg, T_)
for o in bpy.data.objects:
    if o not in before:
        o.pass_index = 5
        for c in o.users_collection:
            pass
rig.location = (0, 0, 0); print("MIA height", H)
bpy.ops.wm.save_as_mainfile(filepath=DST, compress=True); print("MIAOK")
