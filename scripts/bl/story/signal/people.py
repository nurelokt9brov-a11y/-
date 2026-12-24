"""Townspeople with natural heads. python3 people.py <i> <out dir> : builds person i -> <out>/p<i>.blend (armature CT<i>) and a sheet"""
import sys, os, math
IDX, OD = int(sys.argv[1]), sys.argv[2]; sys.argv = ["x"]; os.makedirs(OD, exist_ok=True)
from champ2 import *
import champ2 as C2
import numpy as np, random
from PIL import Image, ImageFilter
from people_face import face
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.preferences.addon_enable(module="bl_ext.user_default.mpfb")
import human
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService as TS
SPECS = [
    dict(g=1, age=.72, weight=.55, height=.56, cl=("male_elegantsuit01", "shoes04"), skin="#efc3a0", hair="#a59aa6", tint="#5a4468", st="part", old=1, glasses=1, stache=1, iris="#5a6a78"),            # the clerk
    dict(g=0, age=.52, weight=.45, height=.52, cl=("female_elegantsuit01", "shoes06"), skin="#f3c8a6", hair="#7c3f28", st="bun", tint="#3f5a6a"),
    dict(g=1, age=.50, weight=.55, height=.55, top="#c9793a", cl=("male_casualsuit02", "shoes02"), skin="#9c6748", hair="#271a22", st="short", beard="full"),
    dict(g=0, age=.42, weight=.42, height=.50, top="#5f9a86", cl=("female_casualsuit01", "shoes05"), skin="#f0c39c", hair="#d8a850", brow="#a87838", st="long", iris="#4f7a88"),
    dict(g=1, age=.40, weight=.45, height=.54, top="#d8c49a", cl=("male_casualsuit04", "shoes01"), skin="#eebd96", hair="#8a4a28", st="messy"),
    dict(g=0, age=.48, weight=.55, height=.48, top="#b8486a", cl=("female_casualsuit01", "shoes02"), skin="#865638", hair="#20151c", st="curly"),
    dict(g=1, age=.60, weight=.80, height=.52, cl=("male_worksuit01", "toigo_ankle_boots_male"), skin="#e8b08a", hair="#4a2c26", st="bald", stache=1),
    dict(g=1, age=.52, weight=.50, height=.58, cl=("male_casualsuit05", "shoes03"), skin="#d39a72", hair="#2c1c22", st="slick", beard="stubble"),
    dict(g=1, age=.45, weight=.66, muscle=1.0, height=.80, top="#a8323c", cl=("male_casualsuit02", "toigo_ankle_boots_male"), skin="#dfa27c", hair="#2a1a20", st="short", beard="full", bw=.060),            # 8 Rex, 300
    dict(g=1, age=.40, weight=.50, muscle=.85, height=.62, cl=("male_casualsuit05", "shoes03"), top="#e0922e", skin="#e9b48c", hair="#c8642c", st="messy", beard="stubble", bw=.050),          # 9 first fight, 500
    dict(g=0, age=.42, weight=.42, muscle=.80, height=.56, cl=("female_sportsuit01", "shoes02"), skin="#d9a27c", hair="#3a2a5a", st="bun", iris="#7a5aa8"),                                     # 10 second fight, 2,000
    dict(g=1, age=.55, weight=.92, muscle=1.0, height=.95, cl=("male_worksuit01", "toigo_ankle_boots_male"), skin="#b87a56", hair="#201820", st="bald", beard="full", bw=.066),                 # 11 third fight, 6,000
]
sp = SPECS[IDX]; sp["i"] = IDX; fem = sp["g"] < .5; TEX = os.path.join(OD, "tex"); os.makedirs(TEX, exist_ok=True)


def flatter(path, top=False):
    """garment photo texture -> painted: median, a few tones"""
    p = os.path.join(TEX, "g%d_%d_%s.png" % (top, IDX, os.path.basename(path).split(".")[0]))
    im = Image.open(path).convert("RGB"); im = im.resize((1024, 1024), Image.LANCZOS).filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.MedianFilter(5)); a = np.asarray(im).astype(float) / 255; g = a.mean(2, keepdims=True); a = g + (a - g) * 1.25; a = np.clip((np.round(a * 14) / 14) ** .82 * 1.08, 0, 1)
    if top:                                                        # plain tee in the person's own colour, no print
        mx_, mn = a.max(2), a.min(2); m = (a[..., 2] >= mx_ - 1e-3) & (mx_ - mn > .42 * mx_) & (a[..., 2] - a[..., 0] > .28); f = lambda q, w: np.asarray(Image.fromarray((q * 255).astype("uint8")).resize((256, 256)).filter(w)) > 127
        q = f(f(m, ImageFilter.MaxFilter(25)), ImageFilter.MinFilter(25)); q = np.asarray(Image.fromarray((q * 255).astype("uint8")).resize((1024, 1024))) > 127; l = a.mean(2); b0 = np.median(l[m]); l = np.where(m, l, b0) / b0; c = np.array([int(sp["top"][i:i + 2], 16) for i in (1, 3, 5)]) / 255; a = np.where((m | q)[..., None], np.clip(c * np.clip(l, .7, 1.25)[..., None], 0, 1), a)
    if sp.get("tint"):                                                       # pure black cloth gets a colour of its own
        c = np.array([int(sp["tint"][i:i + 2], 16) for i in (1, 3, 5)]) / 255; g = a.mean(2, keepdims=True); k = np.clip((.42 - g) / .18, 0, 1); a = a * (1 - k) + c * (g / .22) ** .45 * k; a = np.clip(a, 0, 1)
    Image.fromarray((a * 255).astype("uint8")).filter(ImageFilter.SMOOTH).save(p); return p


body = human.make_person(gender=sp["g"], age=sp["age"], muscle=sp.get('muscle', .5), weight=sp["weight"], height=sp["height"], hair=None, clothes=sp["cl"], subdiv=0)
new = list(bpy.data.objects); TS.bake_targets(body); only_body(body); rig = next(o for o in new if o.type == "ARMATURE"); rig.name = "CT%d" % IDX; pre = "ct%d_" % IDX; eyes = None; SKS = K.shade_of(sp["skin"], .80, (.96, .82, .86)); SK2 = K.paint(pre + "skin", sp["skin"], SKS, at=.22)
for o in new:
    if o.type != "MESH":
        continue
    n = o.name.lower()
    if any(k in n for k in ("eyebrow", "eyelash", "tongue", "teeth")):
        bpy.data.objects.remove(o, do_unlink=True); continue
    if "high-poly" in n:
        eyes = o; continue
    img = None
    if o is not body:
        for m in o.data.materials:
            for nd in (m.node_tree.nodes if m and m.use_nodes else []):
                if nd.type == "TEX_IMAGE" and nd.image and not any(q in nd.image.filepath.lower() for q in ("normal", "_n.", "bump", "spec")):
                    img = img or bpy.path.abspath(nd.image.filepath)
        print("CLOTH", n, img and os.path.basename(img), len(o.data.vertices))
    o.data.materials.clear(); o.data.materials.append(SK2 if o is body else K.paint(pre + n[-12:], "#ffffff", "#9d8fb6", img=flatter(img), at=.26) if img else K.paint(pre + n[-12:], "#5a4a48", at=.28)); smooth(o)
    if sp.get("top") and "suit" in n:                                        # tee and trousers are separate shells: only the tee is recoloured
        o.data.materials.append(K.paint(pre + "top", "#ffffff", "#9d8fb6", img=flatter(img, True), at=.26)); bm = bmesh.new(); bm.from_mesh(o.data); left = set(bm.verts); parts_ = []
        while left:
            st_ = [left.pop()]; c = [st_[0]]
            while st_:
                for e in st_.pop().link_edges:
                    for w in e.verts:
                        if w in left:
                            left.discard(w); st_.append(w); c.append(w)
            parts_.append(c)
        zs = [sum((o.matrix_world @ v.co).z for v in c) / len(c) for c in parts_]; mid = (min(zs) + max(zs)) / 2; print("SHELLS", [(len(c), round(z, 2)) for c, z in zip(parts_, zs)])
        for c, z in zip(parts_, zs):
            for v in c:
                for f_ in v.link_faces:
                    f_.material_index = int(z > mid)
        bm.to_mesh(o.data); bm.free()
    o.name = pre + ("skin" if o is body else "shoes" if "shoe" in n or "boot" in n else "suit")
    if o is not body:
        d = o.modifiers.new("puff", "DISPLACE"); d.mid_level = 0; d.strength = .005 / o.matrix_world.to_scale().x
bpy.context.view_layer.update()
ev = [eyes.matrix_world @ v.co for v in eyes.data.vertices]; ec = Vector((0, 0, (min(p.z for p in ev) + max(p.z for p in ev)) / 2)); mw = body.matrix_world; pts = [mw @ v.co for v in body.data.vertices]; hd = [p for p in pts if p.z > ec.z - .02]; yb = max(p.y for p in hd); yf = min(p.y for p in hd); bpy.data.objects.remove(eyes, do_unlink=True)
HX, HY, HZ = (.0715, .092, .1115) if fem else (.0755, .097, .1155); chin = ec.z - (.104 if fem else .108); HC = Vector((0, (yf + yb) / 2 - .002, chin + HZ * .985)); JW = -.03 if fem else .07 + .10 * max(0, sp["weight"] - .5); TP = .20 if fem else .15


def surf(x, y, z, k=1.0):
    w = 1 - TP * max(0, min(1, (-z - .15) / .60)) ** 1.3 + .04 * max(0, z) + JW * math.exp(-((z + .52) / .24) ** 2); f = max(0, -y)
    p = Vector((x * w * HX, y * (1 - .05 * f) * (1 - .08 * max(0, -z)) * HY, z * HZ)) * k
    if k < 1.01:
        zz = p.z / HZ / k; f0 = y < 0; br = 1 / (1 + math.exp((zz - .06) / .05)) / (1 + math.exp(-(zz + .41) / .018)); t = max(0, min(1, (.06 - zz) / .44)); nz = .80 if fem else 1.12
        p.y -= f0 * (nz * (.0040 + .0165 * t ** 1.3) * br * math.exp(-(p.x / (.0075 + .0060 * t)) ** 2) + .0030 * math.exp(-(p.x / .022) ** 2 - ((zz + .635) / .08) ** 2) + (.0050 if fem else .0085) * math.exp(-(p.x / .024) ** 2 - ((zz + .87) / .13) ** 2) - .0045 * math.exp(-((abs(p.x) - .030) / .014) ** 2 - ((zz + .03) / .10) ** 2) + .0022 * (not fem) * math.exp(-((zz - .13) / .06) ** 2) * (abs(p.x) < .06))
    return HC + p


bm = bmesh.new(); bm.from_mesh(body.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if (mw @ v.co).z > chin + .055], context="VERTS"); ny, wi, NR = HC.y + .014, mw.inverted(), .046 if fem else .056
for v in bm.verts:
    p = mw @ v.co; k = max(0, min(1, (p.z - (chin - .048)) / .028)); k = k * k * (3 - 2 * k)
    if k > 0 and abs(p.x) < .13:
        a = math.atan2(p.y - ny, p.x); r = math.hypot(p.x, p.y - ny); r2 = r + (min(r, NR) - r) * k; v.co = wi @ Vector((r2 * math.cos(a), ny + r2 * math.sin(a), p.z))
bm.to_mesh(body.data); bm.free()
from mathutils.bvhtree import BVHTree                                     # skin under cloth is thrown away: nothing can poke through
from mathutils.kdtree import KDTree
bm = bmesh.new(); bm.from_mesh(body.data); gone = set()
for o in [q for q in rig.children_recursive if q.type == "MESH" and q is not body]:
    b2 = bmesh.new(); b2.from_mesh(o.data); b2.transform(o.matrix_world); bv = BVHTree.FromBMesh(b2); rim = [v.co.copy() for v in b2.verts if v.is_boundary] or [Vector((0, 0, 9))]; kd = KDTree(len(rim)); [kd.insert(p, i) for i, p in enumerate(rim)]; kd.balance()
    for v in bm.verts:
        p = mw @ v.co; h = bv.find_nearest(p, .05)
        if h[0] is not None and h[3] < .034 and kd.find(p)[2] > .046 and not (abs(p.x) < .115 and p.z > chin - .20):
            gone.add(v)
    b2.free()
print("UNDER", len(gone), "of", len(bm.verts)); bmesh.ops.delete(bm, geom=[v for v in gone if (mw @ v.co).z < chin - .02], context="VERTS"); bm.to_mesh(body.data); bm.free()
nu, nv = 96, 72; vs = []
for j in range(nv + 1):
    e = -math.pi / 2 + math.pi * j / nv
    for i in range(nu):
        a = 2 * math.pi * i / nu; vs.append(surf(math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)))
fs = [(j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i) for j in range(nv) for i in range(nu)]


def add(name, vs, fs, mat):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in vs], [], fs); me.materials.append(mat); o = bpy.data.objects.new(name, me); body.users_collection[0].objects.link(o); smooth(o); bpy.context.view_layer.update(); to_bone(o, rig, "head"); return o


hd_ = add(pre + "head", vs, fs, K.paint(pre + "face", "#ffffff", "#d8b4b8", img=face(TEX, sp), at=.16)); uv = hd_.data.uv_layers.new(); hd_.data.materials.append(K.paint(pre + "skin3", sp["skin"], SKS, at=.16))
for p in hd_.data.polygons:
    p.material_index = int(sum(vs[i].y for i in p.vertices) / 4 > HC.y - .012)
    for li, vi in zip(p.loop_indices, p.vertices):
        q = vs[vi] - HC; uv.data[li].uv = (.5 + q.x / HX / 2, .5 + q.z / HZ / 2)
for sg in (-1, 1):
    E_ = [HC + Vector((sg * (HX * .97 + .010 * math.cos(a) * math.cos(e)), .008 + .018 * math.cos(a) * math.sin(e), -.012 + .031 * math.sin(a))) for a in [-math.pi / 2 + math.pi * j / 10 for j in range(11)] for e in [2 * math.pi * i / 16 for i in range(16)]]
    add(pre + "ear%d" % sg, E_, [(j * 16 + i, j * 16 + (i + 1) % 16, (j + 1) * 16 + (i + 1) % 16, (j + 1) * 16 + i) for j in range(10) for i in range(16)], bpy.data.materials[pre + "skin3"])
hairm = K.paint(pre + "hair", sp["hair"], K.shade_of(sp["hair"], .58, (.86, .74, 1.0)), at=.28); st = sp["st"]; rn = random.Random(IDX); D = math.radians


def cap(front, side, back, k0=1.03, k1=1.08, wav=.010, top=90):
    """hair volume: hairline height (degrees above the head's middle) at the front, over the ears, at the nape"""
    vs, nu, nv = [], 144, 28
    for i in range(nu):
        a = 2 * math.pi * i / nu; s_ = -math.sin(a); f = max(0, s_); b = max(0, -s_); t = min(1, f / .62); t = t * t * (3 - 2 * t); lo = side + (front - side) * t + (back - side) * min(1, b * 1.4) + .7 * math.sin(a * 9 + IDX) * (.4 + f)
        for j in range(nv + 1):
            e = D(lo + (top - lo) * j / nv); u = j / nv; k = (.92 if st == "bald" and f > .25 else 1) * (k0 + (k1 - k0) * min(1, u * 5) ** .7 + wav * math.sin(a * 20 + 3 * u) * math.cos(e) * (1 - u)); vs.append(surf(math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e), k if k < 1 else max(k, 1.0101)))
    return add(pre + "cap", vs, [(i * (nv + 1) + j, ((i + 1) % nu) * (nv + 1) + j, ((i + 1) % nu) * (nv + 1) + j + 1, i * (nv + 1) + j + 1) for i in range(nu) for j in range(nv)], hairm)


def lock(pts, w, th, flat=None):
    n = 18; P_ = []
    for i in range(n + 1):
        t = i / n * (len(pts) - 1); k = min(int(t), len(pts) - 2); u = t - k; g = lambda q: Vector(pts[max(0, min(len(pts) - 1, q))]); p0, p1, p2, p3 = g(k - 1), g(k), g(k + 1), g(k + 2)
        P_.append(.5 * (2 * p1 + (p2 - p0) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (3 * p1 - p0 - 3 * p2 + p3) * u ** 3))
    vs, m = [], 12
    for i, p in enumerate(P_):
        t = i / n; T_ = (P_[min(n, i + 1)] - P_[max(0, i - 1)]).normalized(); N_ = (p - HC).normalized() if flat is None else Vector(flat); s_ = T_.cross(N_).normalized(); N_ = s_.cross(T_); ww = w * (.5 + .5 * math.sin(math.pi / 2 * min(1, t / .45))) if t < .45 else w * max(.03, math.cos(math.pi / 2 * (t - .45) / .55) ** .8)
        vs += [p + s_ * math.cos(2 * math.pi * q / m) * ww + N_ * math.sin(2 * math.pi * q / m) * th * ww / w for q in range(m)]
    return add("lk", vs, [(i * m + q, i * m + (q + 1) % m, (i + 1) * m + (q + 1) % m, (i + 1) * m + q) for i in range(n) for q in range(m)] + [tuple(range(m))[::-1], tuple(range(n * m, n * m + m))], hairm)


def fuse(name, L, vox=0):
    bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active = L[0]; bpy.ops.object.join(); L[0].name = name
    if vox:
        r = L[0].modifiers.new("r", "REMESH"); r.mode = "VOXEL"; r.voxel_size = vox; r.use_smooth_shade = True; s = L[0].modifiers.new("s", "SMOOTH"); s.iterations = 3
    return L[0]


def on(x, z, k):
    return surf(x, -math.sqrt(max(0, 1 - min(.99, x * x + z * z))), z, k)


if st in ("part", "slick", "short", "messy"):
    L = [cap(*{"part": (43, 4, -30), "slick": (45, 4, -30), "short": (42, 6, -26), "messy": (38, 0, -34)}[st], k1={"short": 1.055, "messy": 1.12}.get(st, 1.08))]
    if st == "part":
        for x1, x2, z2, w in ((.05, -.22, .60, .017), (-.12, -.44, .52, .018), (-.30, -.64, .40, .018), (.36, .56, .56, .015), (.48, .74, .40, .015)):
            x0 = .22 if x1 < .3 else .30; L.append(lock([on(x0, .92, 1.07), on((x0 + x1) / 2, .86, 1.11), on(x1, .74, 1.13), on(x2, z2, 1.06)], w, .007))
    elif st == "slick":
        for x in (-.55, -.36, -.18, 0, .18, .36, .55):
            L.append(lock([on(x, .66 - .15 * abs(x), 1.05), on(x * .95, .82, 1.10), surf(x * .8, .2, .96, 1.10), surf(x * .7, .7, .66, 1.08)], .017, .008))
    elif st == "messy":
        for q in range(13):
            x = -.72 + q * .12; z = .62 - .34 * abs(x); L.append(lock([on(x * .6, .90, 1.10), on(x * .85, .80, 1.14), on(x + .06, max(z + .10, .3), 1.13), on(x + .02 + .10 * rn.uniform(-1, 1), z - .10 - .10 * rn.random(), 1.08)], .016, .009))
        for q in range(9):
            a = D(20 + q * 40); L.append(lock([surf(math.cos(a) * .3, math.sin(a) * .3, .95, 1.10), surf(math.cos(a) * .5, math.sin(a) * .5, .90, 1.22), surf(math.cos(a + .3) * .75, math.sin(a + .3) * .75, .72, 1.20)], .018, .010))
    fuse(pre + "hair", L)
elif st == "bald":
    vs = cap(20, 2, -30, 1.012, 1.045, .006, top=9)
elif st == "curly":
    L = [cap(34, -14, -40, 1.03, 1.14)]
    for q in range(150):
        z = 1 - 2 * (q + .5) / 150; a = q * 2.39996; r = math.sqrt(1 - z * z); x, y = r * math.cos(a), r * math.sin(a)
        if z < -.62 or (y < -.30 and z < .52) or (y < .15 and z < -.45):
            continue
        c = surf(x, y, z, 1.20 + .04 * rn.random()); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=.021 + .006 * rn.random(), location=c); o = bpy.context.object; o.data.materials.append(hairm); bpy.context.view_layer.update(); to_bone(o, rig, "head"); L.append(o)
    fuse(pre + "hair", L)
else:                                                                        # bun, long
    L = [cap(38, -2 if st == "bun" else -20, -36, 1.03, 1.08)]; s0 = 1 if IDX % 2 else -1
    for x1, x2, z2, w in ((.04, -.24, .50, .016), (-.12, -.46, .38, .017), (-.30, -.68, .20, .017), (.38, .58, .44, .015), (.52, .80, .16, .015)):
        x0 = .20 if x1 < .3 else .28; L.append(lock([on(x0 * s0, .92, 1.07), on((x0 + x1) / 2 * s0, .86, 1.11), on(x1 * s0, .72, 1.13), on(x2 * s0, z2, 1.07)], w, .007))
    if st == "bun":
        fuse(pre + "hair", L); c = surf(0, .72, .72, 1.22); vs = [c + Vector((math.cos(e) * math.cos(a) * .036, math.cos(e) * math.sin(a) * .034, math.sin(e) * .030)) * (1 + .05 * math.sin(3 * a + 4 * e)) for e in [-math.pi / 2 + math.pi * j / 20 for j in range(21)] for a in [2 * math.pi * i / 32 for i in range(32)]]; add(pre + "bun", vs, [(j * 32 + i, j * 32 + (i + 1) % 32, (j + 1) * 32 + (i + 1) % 32, (j + 1) * 32 + i) for j in range(20) for i in range(32)], hairm)
        for sg in (-1, 1):
            lock([surf(sg * .72, -.52, .50, 1.07), surf(sg * .95, -.38, .10, 1.09), surf(sg * .94, -.36, -.40, 1.10), surf(sg * .86, -.44, -.70, 1.06)], .006, .004)
    else:
        for q in range(17):                                                  # a curtain of long strands falling on the back and shoulders
            a = D(-14 + q * 208 / 16); c, s_ = math.cos(a), math.sin(a); o_ = lambda k, dz: Vector((HC.x + c * HX * k, HC.y + s_ * HY * k, HC.z + dz)); L.append(lock([surf(c * .55, s_ * .55, .80, 1.05), surf(c * .9, s_ * .9, .30, 1.10), o_(1.13, -.02), o_(1.12, -.09), o_(1.06 + .06 * max(0, s_), -.17), o_(.98 + .16 * max(0, s_), -.235 - .02 * rn.random())], .024, .010))
        fuse(pre + "hair", L)
for o in list(bpy.data.objects):
    if o.name.startswith("lk"):
        o.name = pre + "lk"
    o.pass_index = 5
bpy.context.view_layer.update(); rig.location = (0, 0, 0); rig["spec"] = str(sp); print("PERSON", IDX, "height", round(max((o.matrix_world @ Vector(c)).z for o in rig.children_recursive for c in o.bound_box), 2)); bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OD, "p%d.blend" % IDX), compress=True)
