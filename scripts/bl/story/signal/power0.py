"""POWER 0 - fight test helpers: the Champion (a big rival built with the hero's own builder), fight poses
through IK, scanner on the hero's wrist, and 3D impact effects (shockwave rings, glass, debris, crater)."""
import os, math, random
import bpy
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont
import hero3 as H
import world as W
import film as F

R = math.radians
TMP = W.TMP
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
for _f in ("/usr/share/fonts/opentype/inter/Inter-Black.otf",):
    if os.path.exists(_f):
        FONT = _f

CH_SKIN = "#c98d68"
CH_HAIR = "#1c1414"


def _hex(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def champ_face(**kw):
    """the hero's face drawing re-skinned for the Champion: tan skin, short black hair painted on"""
    key = "_".join("%s%s" % (k, v) for k, v in sorted(kw.items())).replace(" ", "").replace(",", "_")
    path = os.path.join(TMP, "champ_face_%s.png" % key)
    if os.path.exists(path):
        return path
    im = Image.open(H.face_png(**kw)).convert("RGB")
    skin = _hex(CH_SKIN)
    px = im.load()
    base = (245, 236, 232)
    for y in range(im.height):
        for x in range(im.width):
            p = px[x, y]
            if abs(p[0] - base[0]) < 6 and abs(p[1] - base[1]) < 6 and abs(p[2] - base[2]) < 6:
                px[x, y] = skin
    d = ImageDraw.Draw(im)
    FW, FH = im.size
    hc = _hex(CH_HAIR)
    top = 0.27 * FH
    d.rectangle([0, 0, FW, top], fill=hc)
    for k in range(20):  # spiky hairline
        x0 = FW * (0.07 + 0.36 * k / 20)
        d.polygon([(x0 - 26, top - 4), (x0 + 26, top - 4), (x0 + 4, top + 34)], fill=hc)
    for x0, x1 in ((FW * 0.42, FW), (0, FW * 0.08)):
        d.rectangle([x0, 0, x1, 0.4 * FH], fill=hc)
    # a scar over the left brow: he has fought a lot
    cx = FW * 0.25
    d.line([(cx + 120, FH * 0.36), (cx + 175, FH * 0.47)], fill=(150, 70, 60), width=9)
    im.save(path)
    return path


def build_champion(hero_col):
    """the hero builder with a big muscular body, red sleeveless top, no headband"""
    import human
    orig = human.make_person
    human.make_person = lambda **kw: orig(**{**kw, "gender": 1.0, "age": 0.55, "muscle": 1.0, "weight": 0.9, "height": 0.75,
                                             "clothes": ("elvs_crude_t-shirt_male", "cortu_cargo_pants", "toigo_ankle_boots_male"),
                                             "subdiv": 0})
    before = set(bpy.data.objects)
    try:
        h = H.Hero()
    finally:
        human.make_person = orig
    new = [o for o in bpy.data.objects if o not in before]
    for o in list(new):  # the headband is only the hero's
        if o.type == "MESH" and o.parent is h.head:
            new.remove(o)
            bpy.data.objects.remove(o, do_unlink=True)
    face_mat = H.cel("champ_face", "#ffffff", "#e3dae2", img=champ_face(eyes="narrow", brows="down"), at=0.16)
    for o in new:
        if o.type != "MESH":
            continue
        n = o.name.lower()
        if o is h.body or o is h.neck:
            o.data.materials.clear()
            o.data.materials.append(H.cel("champ_skin", CH_SKIN, "#9a6248"))
        elif o is h.head:
            o.data.materials.clear()
            o.data.materials.append(face_mat)
        else:
            if any(k in n for k in ("shoe", "boot")):
                c, s = "#17171b", "#0c0c10"
            elif any(k in n for k in ("pant", "cargo")):
                c, s = "#24262e", "#15161c"
            else:
                c, s = "#c4222c", "#82121c"
            o.data.materials.clear()
            o.data.materials.append(H.cel("champ_%s" % o.name[:10], c, s))
    for o in new:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        hero_col.objects.link(o)
    h.face_mat = face_mat
    h.rig.scale = (1.2, 1.2, 1.0)
    # gold power band on the right wrist and a gold belt line: reads at any size
    return h


def set_champ_face(h, **kw):
    tex = next(n for n in h.face_mat.node_tree.nodes if n.type == "TEX_IMAGE")
    tex.image = bpy.data.images.load(champ_face(**kw), check_existing=True)


# ---------------------------------------------------------------- poses
def bone_w(rig, name, tail=False):
    pb = rig.pose.bones[name]
    return rig.matrix_world @ (pb.tail if tail else pb.head)


def fist(d, sd, k=1.0):
    for i in (2, 3, 4, 5):
        d["finger%d-1__%s" % (i, sd)] = (75 * k, 0, 0)
        d["finger%d-2__%s" % (i, sd)] = (95 * k, 0, 0)
        d["finger%d-3__%s" % (i, sd)] = (70 * k, 0, 0)
    d["finger1-2__%s" % sd] = (30 * k, 0, 20 * k)
    d["finger1-3__%s" % sd] = (40 * k, 0, 0)


def open_hand(d, sd):
    for i in (2, 3, 4, 5):
        d["finger%d-1__%s" % (i, sd)] = (3, 0, (i - 3.5) * 4)
        d["finger%d-2__%s" % (i, sd)] = (4, 0, 0)
        d["finger%d-3__%s" % (i, sd)] = (2, 0, 0)


def stance(d, wide=1.0, bend=1.0, lunge=0.0):
    """legs: feet apart, knees bent; lunge > 0 puts the left foot forward (fighting stance)"""
    d["upperleg01__L"] = (-14 * bend - 30 * lunge, 0, -7 * wide)
    d["upperleg01__R"] = (-14 * bend + 18 * lunge, 0, 7 * wide)
    d["lowerleg01__L"] = (26 * bend + 20 * lunge, 0, 0)
    d["lowerleg01__R"] = (26 * bend + 10 * lunge, 0, 0)
    d["foot__L"] = (-10 * bend, 0, 0)
    d["foot__R"] = (-10 * bend, 0, 0)
    d["spine01"] = (8 * bend, 0, 0)


def base_pose():
    d = H.relaxed(34, -38)
    d["neck01"] = (4, 0, 0)
    return d


def pose_rig(rig, d, ik=None):
    F.apply_pose(rig, d)
    bpy.context.view_layer.update()
    F.hand_ik(rig, ik or {})
    bpy.context.view_layer.update()


def place(rig, pos, yaw):
    rig.location = Vector(pos)
    rig.rotation_euler = (0, 0, R(yaw))
    bpy.context.view_layer.update()


def fwd(yaw):
    return Vector((math.sin(R(yaw)), -math.cos(R(yaw)), 0))


def side_r(yaw):
    """the character's own right"""
    return Vector((-math.cos(R(yaw)), -math.sin(R(yaw)), 0))


def champ_pose(ch, kind, u=1.0, tgt=None, yaw=0.0):
    """kind: idle | windup | punch | air | recoil | roar ; u = 0..1 progress; tgt = world wrist target for the punch"""
    rig = ch.rig
    d = base_pose()
    fist(d, "L")
    fist(d, "R")
    ik = {}
    sR = bone_w(rig, "upperarm01.R")
    sL = bone_w(rig, "upperarm01.L")
    f, s = fwd(yaw), side_r(yaw)
    up = Vector((0, 0, 1))
    if kind == "idle":
        stance(d, 1.2, 0.6, 0.3)
        d["upperarm01__L"] = (40, 0, -55)
        d["lowerarm01__L"] = (-70, 0, -30)
        d["upperarm01__R"] = (40, 0, 55)
        d["lowerarm01__R"] = (-70, 0, 30)
    elif kind in ("windup", "punch", "air", "recoil"):
        stance(d, 1.3, 0.9, 0.8 if kind != "air" else 0.0)
        if kind == "air":
            d["upperleg01__L"] = (-70, 0, -8)
            d["lowerleg01__L"] = (95, 0, 0)
            d["upperleg01__R"] = (-20, 0, 8)
            d["lowerleg01__R"] = (100, 0, 0)
        # right arm: chamber behind the shoulder -> straight out to the target
        back = sR - f * 0.45 + s * 0.25 - up * 0.15
        out = tgt if tgt is not None else sR + f * 0.95 * rig.scale[0] * 0.78
        if kind in ("windup", "air"):
            w = back
            twist = -28
        elif kind == "recoil":
            w = out.lerp(sR + f * 0.35 + s * 0.15, u)
            twist = 18 - 10 * u
        else:
            w = back.lerp(out, u)
            twist = -28 + 50 * u
        ik["R"] = (w, sR + s * 0.6 - up * 0.6 - f * 0.2)
        # left guard in front of the chin / pulled back to the hip on the punch
        gL = sL + f * 0.35 - s * 0.05 + up * 0.05
        hipL = sL + f * 0.05 - up * 0.45 - s * 0.05
        ik["L"] = (gL.lerp(hipL, u if kind == "punch" else 0.0), sL - s * 0.6 - up * 0.6)
        d["spine03"] = (6, 0, twist * 0.5)
        d["spine02"] = (4, 0, twist * 0.5)
        d["spine01"] = (d["spine01"][0], 0, twist * 0.3)
        d["neck01"] = (6, 0, -twist * 0.6)
        d["head"] = (4, 0, -twist * 0.5)
    elif kind == "roar":  # both fists down, chest out, power up
        stance(d, 1.4, 0.8)
        d["upperarm01__L"] = (-10, 0, -50)
        d["lowerarm01__L"] = (-60, 0, -20)
        d["upperarm01__R"] = (-10, 0, 50)
        d["lowerarm01__R"] = (-60, 0, 20)
        d["spine03"] = (-10, 0, 0)
        d["neck01"] = (-12, 0, 0)
        d["head"] = (-10, 0, 0)
    pose_rig(rig, d, ik)


def hero_pose(hero, kind, u=1.0, tgt=None, yaw=180.0, t=0.0):
    """kind: stand | catch | take (a hit lands on the chest; he does not move) | look"""
    rig = hero.rig
    d = base_pose()
    ik = {}
    f, s = fwd(yaw), side_r(yaw)
    up = Vector((0, 0, 1))
    br = math.sin(t * 2 * math.pi / 3.6)
    d["spine03"] = (4 + 1.2 * br, 0, 0)
    d["upperleg01__L"] = (-2, 0, -6)
    d["upperleg01__R"] = (-2, 0, 6)
    d["foot__L"] = (0, 0, 0)
    if kind in ("catch",):
        sL = bone_w(rig, "upperarm01.L")
        rest = sL + f * 0.12 - up * 0.42 - s * 0.05
        w = rest.lerp(tgt, u) if tgt is not None else rest
        ik["L"] = (w, sL - s * 0.5 - up * 0.5)
        open_hand(d, "L")
        d["wrist__L"] = (0, -20 * u, 70 * u)  # palm turned to the fist
    pose_rig(rig, d, ik)


# ---------------------------------------------------------------- effects
def fx_mat(name, color, strength=4.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs[0].default_value = (*color, 1)
    em.inputs[1].default_value = strength
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    mx.inputs[0].default_value = 1.0
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        pass
    return m, mx.inputs[0]


def torus(name, minor, mat, segs=96):
    bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=minor, major_segments=segs, minor_segments=10)
    o = bpy.context.object
    o.name = name
    o.data.materials.append(mat)
    o.visible_shadow = False
    return o


def crack_png():
    path = os.path.join(TMP, "p0_crater.png")
    if os.path.exists(path):
        return path
    S = 1024
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = S / 2
    for r in range(int(S * 0.2), 0, -4):  # dark caved centre
        a = int(200 * (1 - r / (S * 0.2)) ** 0.5)
        d.ellipse([c - r, c - r, c + r, c + r], fill=(18, 16, 18, a))
    rnd = random.Random(7)
    for k in range(26):
        ang = rnd.uniform(0, 2 * math.pi)
        x, y = c, c
        L = rnd.uniform(0.25, 0.5) * S
        w = 14
        for i in range(10):
            ang += rnd.uniform(-0.45, 0.45)
            nx, ny = x + math.cos(ang) * L / 10, y + math.sin(ang) * L / 10
            d.line([(x, y), (nx, ny)], fill=(12, 10, 12, 235), width=max(2, int(w)))
            if rnd.random() < 0.25:
                a2 = ang + rnd.choice((-1, 1)) * rnd.uniform(0.5, 1.1)
                d.line([(nx, ny), (nx + math.cos(a2) * L / 8, ny + math.sin(a2) * L / 8)], fill=(12, 10, 12, 220), width=max(2, int(w * 0.5)))
            x, y, w = nx, ny, w * 0.8
    im.save(path)
    return path


class FX:
    def __init__(self, P1, P2, hero_xy):
        import numpy as np
        self.np = np
        self.P1, self.P2 = Vector(P1), Vector(P2)
        gold = (1.0, 0.78, 0.35)
        self.r1m, self.r1a = fx_mat("ring1", (1.0, 0.95, 0.8), 3.0)
        self.r1 = torus("ring1", 0.035, self.r1m)
        self.r2m, self.r2a = fx_mat("ring2", gold, 5.0)
        self.r2 = torus("ring2", 0.02, self.r2m)
        self.gdm, self.gda = fx_mat("gdust", (0.82, 0.74, 0.66), 1.4)
        self.gd = torus("gdust", 0.18, self.gdm)
        self.gd.scale = (1, 1, 0.35)
        self.glm, self.gla = fx_mat("fistglow", gold, 3.0)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=24, ring_count=12)
        self.glow = bpy.context.object
        self.glow.data.materials.append(self.glm)
        self.glow.visible_shadow = False
        self.flash = W.light("POINT", tuple(P1), 0.0, gold, size=0.3)
        self.flash.data.shadow_soft_size = 0.3
        self.fistl = W.light("POINT", tuple(P1), 0.0, gold, size=0.2)
        # crater decal
        bpy.ops.mesh.primitive_plane_add(size=7.0, location=(hero_xy[0], hero_xy[1], 0.06))
        self.crater = bpy.context.object
        cm = bpy.data.materials.new("crater")
        cm.use_nodes = True
        nt = cm.node_tree
        bs = nt.nodes["Principled BSDF"]
        tx = nt.nodes.new("ShaderNodeTexImage")
        tx.image = bpy.data.images.load(crack_png())
        nt.links.new(tx.outputs["Color"], bs.inputs["Base Color"])
        nt.links.new(tx.outputs["Alpha"], bs.inputs["Alpha"])
        try:
            cm.surface_render_method = "BLENDED"
        except Exception:
            pass
        self.crater.data.materials.append(cm)
        self.crater.hide_render = True
        rock = W.pbr("p0rock", "#4a4a50", "#2c2c31", rough=0.9)
        rnd = random.Random(11)
        self.slabs = []
        for k in range(16):
            a = 2 * math.pi * k / 16 + rnd.uniform(-0.15, 0.15)
            r = rnd.uniform(1.3, 2.1)
            o = W.box("slab%d" % k, (rnd.uniform(0.35, 0.6), rnd.uniform(0.25, 0.4), 0.1),
                      (hero_xy[0] + math.cos(a) * r, hero_xy[1] + math.sin(a) * r, 0.0), rock)
            o.rotation_euler = (0, R(rnd.uniform(-28, -42)), a)  # tilted up, outward
            o["z1"] = rnd.uniform(0.18, 0.38)
            o.hide_render = True
            self.slabs.append(o)
        # flying debris and glass: one mesh each, vertices moved every frame
        self.deb = self._chunks(60, hero_xy, rnd, rock)
        self.glass = self._glass(rnd)

    def _chunks(self, n, xy, rnd, mat):
        np = self.np
        base = np.array([(x, y, z) for x in (-0.5, 0.5) for y in (-0.5, 0.5) for z in (-0.5, 0.5)])
        faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        verts, fs, parts = [], [], []
        for i in range(n):
            a = rnd.uniform(0, 2 * math.pi)
            r = rnd.uniform(0.3, 1.8)
            p0 = np.array([xy[0] + math.cos(a) * r, xy[1] + math.sin(a) * r, 0.05])
            v = np.array([math.cos(a) * rnd.uniform(1.5, 5), math.sin(a) * rnd.uniform(1.5, 5), rnd.uniform(4, 11)])
            sz = rnd.uniform(0.06, 0.24)
            ax = np.array([rnd.uniform(-1, 1) for _ in range(3)])
            ax /= np.linalg.norm(ax)
            # irregular asphalt chunk: flat-ish slab with every corner pushed in or out
            jit = np.array([[rnd.uniform(0.55, 1.2), rnd.uniform(0.55, 1.2), rnd.uniform(0.6, 1.1)] for _ in range(8)])
            shp = base * jit * sz * np.array([1, rnd.uniform(0.6, 1.3), rnd.uniform(0.3, 0.55)])
            parts.append((p0, v, shp, ax, rnd.uniform(4, 14)))
            o = len(verts)
            verts += [tuple(b) for b in base * sz]
            fs += [tuple(o + k for k in f) for f in faces]
        me = bpy.data.meshes.new("debris")
        me.from_pydata(verts, [], fs)
        ob = bpy.data.objects.new("debris", me)
        bpy.context.scene.collection.objects.link(ob)
        ob.data.materials.append(mat)
        return dict(obj=ob, parts=parts, nv=8)

    def _glass(self, rnd):
        np = self.np
        fac = []
        for o in bpy.data.objects:
            if o.name.startswith("cb") and o.type == "MESH" and abs(o.location.x) < 45 and -10 < o.location.y < 110:
                sx = o.dimensions.x / 2
                xf = o.location.x - math.copysign(sx, o.location.x)
                fac.append((xf, o.location.y, o.dimensions.y, o.dimensions.z, -math.copysign(1, o.location.x)))
        parts, verts, fs = [], [], []
        for k in range(700):
            if not fac:
                break
            xf, yc, wy, hz, nx = rnd.choice(fac)
            p0 = np.array([xf + nx * 0.1, yc + rnd.uniform(-wy / 2, wy / 2), rnd.uniform(2.0, min(hz, 26))])
            v = np.array([nx * rnd.uniform(3, 11), rnd.uniform(-2, 2), rnd.uniform(-1, 4)])
            s = rnd.uniform(0.12, 0.35)
            tri = np.array([(0, 0, s), (s * 0.8, 0, -s * 0.5), (-s * 0.7, 0, -s * 0.6)])
            ax = np.array([rnd.uniform(-1, 1) for _ in range(3)])
            ax /= np.linalg.norm(ax)
            parts.append((p0, v, tri, ax, rnd.uniform(6, 20)))
            o = len(verts)
            verts += [tuple(t) for t in tri]
            fs.append((o, o + 1, o + 2))
        me = bpy.data.meshes.new("glass")
        me.from_pydata(verts, [], fs)
        ob = bpy.data.objects.new("glass", me)
        bpy.context.scene.collection.objects.link(ob)
        gm, ga = fx_mat("glassm", (0.72, 0.88, 1.0), 2.5)
        ga.default_value = 0.85
        ob.data.materials.append(gm)
        ob.visible_shadow = False
        return dict(obj=ob, parts=parts, nv=3)

    def _move(self, sys_, t, t0, origin=None, speed=None, floor=True):
        np = self.np
        out = []
        for p0, v, shape, ax, w in sys_["parts"]:
            ts = t0
            if origin is not None:
                ts += np.linalg.norm(p0[:2] - origin[:2]) / speed
            dt = t - ts
            if dt <= 0:
                out.append(np.zeros_like(shape) + np.array([0, 0, -50]))
                continue
            p = p0 + v * dt + np.array([0, 0, -9.8 * 0.5 * dt * dt])
            ang = w * dt
            if floor and p[2] < 0.05:
                p[2] = 0.05
                ang = w * min(dt, 1.0)
            c, s_ = math.cos(ang), math.sin(ang)
            K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
            Rm = np.eye(3) + s_ * K + (1 - c) * K @ K
            out.append(shape @ Rm.T + p)
        co = np.concatenate(out).astype("f4").ravel()
        sys_["obj"].data.vertices.foreach_set("co", co)
        sys_["obj"].data.update()

    def update(self, t, T1, T2, fist_w=None, glow=0.0):
        np = self.np
        # impact 1: rings around the fist-palm contact, along the punch axis (y)
        d1 = t - T1
        for o, a, delay, rmax in ((self.r1, self.r1a, 0.0, 7.0), (self.r2, self.r2a, 0.07, 4.5)):
            dd = d1 - delay
            if 0 <= dd < 0.7:
                r = 0.15 + rmax * (1 - math.exp(-dd * 6))
                o.location = self.P1
                o.rotation_euler = (R(90), 0, 0)
                o.scale = (r, r, r)
                a.default_value = (1 - dd / 0.7) ** 1.5
                o.hide_render = False
            else:
                o.hide_render = True
        # ground dust ring: impact 1 and impact 2
        g = None
        for T, rm in ((T1, 30.0), (T2, 14.0)):
            if 0 <= t - T < 1.4:
                g = (t - T, rm, T)
        if g:
            dd, rm, T = g
            r = 0.5 + rm * (1 - math.exp(-dd * 2.6))
            self.gd.location = (self.P1.x, self.P1.y, 0.12)
            self.gd.scale = (r, r, 0.35 + 0.6 * dd)
            self.gda.default_value = 0.65 * (1 - dd / 1.4)
            self.gd.hide_render = False
        else:
            self.gd.hide_render = True
        # impact flash light
        e = 0.0
        for T, P in ((T1, self.P1), (T2, self.P2)):
            if 0 <= t - T < 0.5:
                e = max(e, 4e4 * math.exp(-(t - T) * 9))
                self.flash.location = P
        self.flash.data.energy = e
        # fist glow
        if fist_w is not None and glow > 0:
            self.glow.location = fist_w
            s = 0.18 + 0.05 * math.sin(t * 40)
            self.glow.scale = (s, s, s)
            self.gla.default_value = 0.45 * glow
            self.glow.hide_render = False
            self.fistl.location = fist_w
            self.fistl.data.energy = 900 * glow
        else:
            self.glow.hide_render = True
            self.fistl.data.energy = 0
        # crater, slabs, debris (impact 2)
        d2 = t - T2
        self.crater.hide_render = d2 < 0
        for o in self.slabs:
            o.hide_render = d2 < 0
            if d2 >= 0:
                o.location.z = -0.25 + (o["z1"] + 0.25) * min(1, d2 / 0.12)
        self._move(self.deb, t, T2)
        self._move(self.glass, t, T1, origin=np.array(self.P1), speed=55.0)
