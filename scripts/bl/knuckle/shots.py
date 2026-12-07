"""'What happens when you crack your knuckles' - realistic people + inside-the-joint shots (transparent film, 24 fps).
usage: python3 shots.py <outdir> <from_frame> <to_frame> [scale] [samples]
       python3 shots.py <outdir> <t1,t2,...> [scale] [samples]      (stills)
"""
import sys, os, math, random, wave
import numpy as np
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "lie"))
sys.path.insert(0, os.path.join(HERE, "..", "real"))
import addon_utils
from lib import lerp, clamp, ease, eout, span, keys, C, mat, assign, sphere, cyl, Cam, reset, sun, area, render_setup

FPS = 24
END = 32.3
R = math.radians
ROOT = os.path.join(HERE, "..", "..", "..")

_w = wave.open(os.path.join(ROOT, "out", "knk", "vo48.wav"))
_a = np.frombuffer(_w.readframes(_w.getnframes()), np.int16).astype(np.float32) / 32768
_sr = _w.getframerate()


def vo_env(t):
    i = int(t * _sr)
    seg = _a[max(0, i - 1200): i + 1200]
    return float(min(1.0, np.sqrt(np.mean(seg ** 2)) * 7)) if len(seg) else 0.0


def blink(t, seed=0):
    rnd = random.Random(seed)
    tb = 0.6 + rnd.random()
    while tb < END:
        if tb <= t < tb + 0.13:
            return 1.0
        tb += 2.2 + rnd.random() * 1.8
    return 0.0


def base_setup(scale, samples, world=0.55):
    render_setup(scale, samples)
    sc = bpy.context.scene
    sc.render.use_freestyle = False
    sc.render.film_transparent = True
    sc.render.image_settings.color_mode = "RGBA"
    sc.view_settings.look = "AgX - Punchy"
    sc.cycles.transparent_max_bounces = 32
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.42, 0.68, 0.95, 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = world


def people_setup(scale, samples):
    base_setup(scale, samples)
    sun((-2.5, -2.5, 4), 5.0, (1, 0.94, 0.86), 3)
    area((2.5, -2.5, 1.8), (0, 0, 1.1), 120, 2.5)
    area((0.5, 3, 2.2), (0, 0, 1.2), 300, 2, (0.85, 0.92, 1))
    bpy.ops.mesh.primitive_plane_add(size=12, location=(0, 0, 0))
    bpy.context.object.is_shadow_catcher = True


def _rig_since(before):
    return [o for o in bpy.data.objects if o.type == "ARMATURE" and o not in before][0]


def person(kind):
    addon_utils.enable("bl_ext.user_default.mpfb", default_set=True)
    import human
    from bl_ext.user_default.mpfb.services.faceservice import FaceService
    before = set(o for o in bpy.data.objects if o.type == "ARMATURE")
    if kind == "kid":
        body = human.make_person(gender=1.0, age=0.19, skin="young_caucasian_male", hair="short02",
                                 clothes=("male_casualsuit06", "shoes01"), eye_mat="bluegreen")
    elif kind == "gran":
        body = human.make_person(gender=0.0, age=0.95, skin="old_caucasian_female", hair="toigo_curled_under_bob",
                                 eyebrows="eyebrow010", clothes=("toigo_fisherman_sweater", "toigo_wool_pants", "toigo_flats"),
                                 eye_mat="brownlight")
        human.gray_hair("curled")
        human.puff("sweater")
        human.puff("wool_pants", 0.006)
    else:
        body = human.make_person(gender=1.0, age=0.92, skin="old_caucasian_male", hair="short01",
                                 clothes=("male_elegantsuit01", "shoes02"), eye_mat="bluegreen")
        human.gray_hair("short01", mix=0.7)
    rig = _rig_since(before)
    FaceService.load_targets(body, load_microsoft_visemes=False, load_arkit_faceunits=True)
    FaceService.interpolate_targets(body)
    human.skin_detail(body)
    return human, body, rig


def head_pt(rig, bone="head"):
    bpy.context.view_layer.update()
    return rig.matrix_world @ rig.pose.bones[bone].head


def fingers(side, curl, which=(2, 3, 4, 5), thumb=None):
    d = {}
    for i in which:
        for j in (1, 2, 3):
            d[f"finger{i}-{j}__{side}"] = (curl, 0, 0)
    if thumb is not None:
        for j in (2, 3):
            d[f"finger1-{j}__{side}"] = (thumb, 0, 0)
    return d


def fist(side, c):
    """c=0 open hand ... c=90 tight fist"""
    p = {}
    for i in (2, 3, 4, 5):
        p[f"finger{i}-1__{side}"] = (c, 0, 0)
        p[f"finger{i}-2__{side}"] = (c * 1.1, 0, 0)
        p[f"finger{i}-3__{side}"] = (c * 0.8, 0, 0)
    p[f"finger1-1__{side}"] = (0, 0, (-30 if side == "L" else 30) * c / 92)
    p[f"finger1-2__{side}"] = (c * 0.35, 0, 0)
    p[f"finger1-3__{side}"] = (c * 0.45, 0, 0)
    return p


def crack_pose(u, c, twist=12):
    """two separate fists in front of the chest; u=1 squeezes them and pushes slightly forward (hands never touch)"""
    p = {"upperarm01__L": (lerp(22, 30, u), twist - 3 * u, -25), "upperarm01__R": (lerp(22, 30, u), -(twist - 3 * u), 25),
         "lowerarm01__L": (lerp(90, 80, u), 0, 0), "lowerarm01__R": (lerp(90, 80, u), 0, 0)}
    p.update(fist("L", c))
    p.update(fist("R", c))
    return p


class Shot:
    t0 = t1 = 0
    kind = "people"


def make(cls, t0, t1, **kw):
    s = cls()
    s.t0, s.t1 = t0, t1
    for k, v in kw.items():
        setattr(s, k, v)
    return s


KPOS = Vector((0.32, 0, 0))
GPOS = Vector((-0.38, 0.2, 0))


class Family(Shot):
    def build(self):
        self.h, self.kid, self.krig = person("kid")
        _, self.gran, self.grig = person("gran")
        self.krig.location = KPOS
        self.krig.rotation_euler = (0, 0, R(-25))
        self.grig.location = GPOS
        self.grig.rotation_euler = (0, 0, R(35))
        self.h.pose(self.krig, **self.h.arms_down())
        self.h.pose(self.grig, **self.h.arms_down())
        self.kh0 = head_pt(self.krig)
        self.gh0 = head_pt(self.grig)

    def frame(self, t, cam):
        h, kid, k, gran, g = self.h, self.kid, self.krig, self.gran, self.grig
        kb = blink(t, 1)
        gb = blink(t, 2)
        if t < 2.3:  # kid cracks his knuckles, smug
            squeeze = 0.5 + 0.5 * math.sin(t * 9) if t < 0.9 else 1.0
            push = eout(span(t, 0.95, 1.22))
            curl = lerp(45, 65, squeeze) * (1 - push) + 92 * push
            h.pose(k, **dict(crack_pose(push, curl), head=(4 - 6 * push, 0, -6 * push), neck01=(4, 0, 0)))
            h.face_all(kid, mouthSmile_=0.35 + 0.35 * push, mouthSmileLeft=0.6 * push, cheekSquint_=0.3 * push,
                       eyeSquint_=0.25 + 0.2 * push, browDownLeft=0.3, browOuterUpRight=0.4 * push, eyeLookDown_=0.5 * (1 - push),
                       eyeBlink_=kb * push, mouthPress_=0.4 * (1 - push))
            h.pose(g, **h.arms_down())
            kh = self.kh0
            cam.set(keys(t, [(0, (kh.x - 0.28, kh.y - 0.95, kh.z - 0.1)), (2.3, (kh.x - 0.22, kh.y - 0.78, kh.z - 0.08))]),
                    (kh.x - 0.02, kh.y, kh.z - 0.16), lens=50, fstop=3.2, t=t, shake=0.003)
            return
        if t < 5.0:  # grandma wags her finger, kid rolls his eyes
            wag = 7 * math.sin(t * 13)
            up = eout(span(t, 2.3, 2.65))
            gp = h.arms_down({"upperarm01__L": (45 * up, 0, -32 + 22 * up), "lowerarm01__L": (10 * up + abs(wag) * up, 0, -8),
                              "head": (8, 0, 4 * math.sin(t * 3)), "neck01": (6, 0, 0)})
            gp.update(fingers("L", 85 * up, which=(3, 4, 5), thumb=40 * up))
            h.pose(g, **gp)
            e = vo_env(t) if 2.35 < t < 4.95 else 0.0
            h.face_all(gran, jawOpen=0.38 * e, mouthFunnel=0.2 * e * (0.5 + 0.5 * math.sin(t * 17)),
                       browDown_=0.75, eyeSquint_=0.35, mouthFrown_=0.35 * (1 - e), eyeBlink_=gb)
            roll = span(t, 3.7, 4.3)
            h.pose(k, **h.arms_down({"head": (-4, 0, 0)}))
            h.face_all(kid, eyeLookUp_=0.9 * math.sin(math.pi * roll), mouthPress_=0.5, mouthSmileLeft=0.3,
                       browInnerUp=0.3, eyeBlink_=kb * (roll == 0))
            cam.set(keys(t, [(2.3, (0.0, -3.0, 1.15)), (5.0, (-0.02, -2.6, 1.1))]), (-0.04, 0, 0.95), lens=42, fstop=4.5, t=t)
            return
        if t < 7.0:  # kid lifts his hand and looks at it; camera dives into the knuckle
            up = eout(span(t, 5.0, 5.45))
            kp = h.arms_down({"upperarm01__R": (60 * up, 0, 32 - 32 * up), "lowerarm01__R": (30 * up, 0, 8 - 8 * up),
                              "head": (14 * up, 0, -10 * up), "neck01": (6 * up, 0, 0)})
            kp.update(fingers("R", 18 * up, thumb=10))
            h.pose(k, **kp)
            h.face_all(kid, browInnerUp=0.6 * up, eyeWide_=0.4 * up, eyeLookDown_=0.4 * up, eyeLookInRight=0.3 * up,
                       mouthFunnel=0.25 * up, jawOpen=0.08 * up, eyeBlink_=kb * (1 - up))
            h.pose(g, **h.arms_down({"head": (8, 0, 0)}))
            h.face_all(gran, browDown_=0.5, eyeBlink_=gb)
            knk = head_pt(k, "finger3-1.R")
            u = span(t, 5.9, 7.0) ** 2.2
            pos = Vector((-0.02, -2.4, 1.15)).lerp(knk + Vector((0.02, -0.2, 0.04)), u)
            tg = Vector((0.05, 0, 1.15)).lerp(knk, u)
            cam.set(pos, tg, lens=45, fstop=lerp(4.5, 8, u), t=t)
            return
        if t < 25.1:  # "So... arthritis?" grandma, suspicious
            h.pose(k, **h.arms_down({"head": (-3, 0, 0)}))
            h.face_all(kid, mouthSmile_=0.2, eyeLookOutLeft=0.4, eyeLookInRight=0.4, eyeBlink_=kb)
            h.pose(g, **h.arms_down({"head": (10, 0, -8), "neck01": (4, 0, 0)}))
            e = vo_env(t) if 23.35 < t < 24.95 else 0.0
            h.face_all(gran, jawOpen=0.35 * e, browDownLeft=0.8, browOuterUpRight=0.7, eyeSquintLeft=0.6, eyeSquintRight=0.2,
                       mouthPressLeft=0.4 * (1 - e), eyeLookOutRight=0.35, eyeLookInLeft=0.35, eyeBlink_=gb)
            gh = self.gh0
            cam.set(keys(t, [(23.3, (gh.x + 0.3, gh.y - 0.9, gh.z - 0.05)), (25.1, (gh.x + 0.25, gh.y - 0.75, gh.z - 0.04))]),
                    (gh.x + 0.02, gh.y, gh.z - 0.06), lens=50, fstop=3.2, t=t, shake=0.002)
            return
        # 30.0 -> end: grandma shocked, kid cracks again, smug
        shock = eout(span(t, 30.0, 30.25))
        h.pose(g, **h.arms_down({"upperarm01__L": (45 * shock, 0, -32 + 20 * shock), "upperarm01__R": (45 * shock, 0, 32 - 20 * shock),
                                 "lowerarm01__L": (125 * shock, 0, -10), "lowerarm01__R": (125 * shock, 0, 10),
                                 "head": (6 - 8 * shock, 0, 0)}))
        h.face_all(gran, eyeWide_=1.0 * shock, browInnerUp=1.0 * shock, browOuterUp_=0.9 * shock, jawOpen=0.5 * shock,
                   mouthFunnel=0.3 * shock, eyeBlink_=gb * (1 - shock))
        push = eout(span(t, 31.05, 31.3))
        h.pose(k, **dict(crack_pose(push, lerp(45, 92, push)), head=(-4, 0, 6 * push)))
        h.face_all(kid, mouthSmile_=0.5 + 0.3 * push, cheekSquint_=0.4 * push, eyeSquint_=0.35 * push,
                   browDownLeft=0.4, browOuterUpRight=0.5 * push, eyeBlink_=kb)
        cam.set(keys(t, [(30.0, (-0.05, -2.8, 1.15)), (END, (-0.03, -2.35, 1.12))]), (-0.04, 0, 1.0), lens=42, fstop=4.5, t=t)


class Doctor(Shot):
    def build(self):
        self.h, self.body, self.rig = person("doc")
        self.rig.rotation_euler = (0, 0, R(-12))
        self.h.pose(self.rig, **self.h.arms_down())
        self.hd = head_pt(self.rig)

    def frame(self, t, cam):
        h, b, r = self.h, self.body, self.rig
        db = blink(t, 3)
        if t < 28.55:  # cracking his left hand, again and again
            up = eout(span(t, 25.1, 25.4))
            cyc = (t - 25.4) * 1.6
            ph = cyc - math.floor(cyc) if t > 25.4 else 0.0
            curl = 45 + 47 * ease(span(ph, 0.0, 0.5)) * (1 - ease(span(ph, 0.6, 1.0)))
            pump = ease(span(ph, 0.35, 0.55)) * (1 - ease(span(ph, 0.7, 1.0)))
            cp = crack_pose(0.6 * pump, curl, twist=15)
            p = h.arms_down({"head": (10, 0, 6), "neck01": (4, 0, 0)})
            for kk, v in cp.items():
                d = p.get(kk, (0, 0, 0))
                p[kk] = tuple(lerp(a, b, up) for a, b in zip(d, v))
            h.pose(r, **p)
            h.face_all(b, mouthSmile_=0.35, cheekSquint_=0.2, eyeLookDown_=0.45, eyeSquint_=0.2, browInnerUp=0.2, eyeBlink_=db)
            hd = self.hd
            cam.set(keys(t, [(25.1, (hd.x - 0.35, hd.y - 1.5, hd.z - 0.2)), (28.55, (hd.x - 0.25, hd.y - 1.15, hd.z - 0.15))]),
                    (hd.x + 0.02, hd.y, hd.z - 0.28), lens=45, fstop=3.5, t=t)
            return
        # 28.55 -> 30.0: both hands up, totally fine, proud smile
        up = eout(span(t, 28.55, 28.95))
        p = h.arms_down({"upperarm01__L": (40 * up, 0, -32 + 12 * up), "upperarm01__R": (40 * up, 0, 32 - 12 * up),
                         "lowerarm01__L": (40 * up, 0, -8 + 8 * up), "lowerarm01__R": (40 * up, 0, 8 - 8 * up),
                         "head": (-3, 0, 0)})
        p.update(fingers("L", 4, thumb=0))
        p.update(fingers("R", 4, thumb=0))
        h.pose(r, **p)
        h.face_all(b, mouthSmile_=0.3 + 0.5 * up, cheekSquint_=0.4 * up, eyeSquint_=0.3 * up, browInnerUp=0.3 * up,
                   jawOpen=0.08 * up, eyeBlink_=db)
        hd = self.hd
        cam.set(keys(t, [(28.55, (hd.x - 0.1, hd.y - 2.0, hd.z - 0.3)), (30.0, (hd.x - 0.08, hd.y - 1.75, hd.z - 0.28))]),
                (hd.x, hd.y, hd.z - 0.32), lens=40, fstop=4, t=t)


# ---------------------------------------------------------------- inside the joint
def glass(name, color, alpha, rough=0.2, emit=0.0):
    m = mat(name, color, rough, sheen=0.3, emit=emit)
    m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = alpha
    return m


def fade(m, a):
    m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = a


def joint_setup(scale, samples):
    base_setup(scale, samples, 0.75)
    sun((-2, -3, 5), 3.4, (1.0, 0.95, 0.88), 6)
    area((2.5, -3, 2.5), (0, 0, 0.3), 260, 4, (0.9, 0.95, 1.0))
    area((-1, 3, 1.5), (0, 0, 0), 180, 3, (1, 0.9, 0.85))


GAP0, GAP1 = 0.05, 0.24


class Joint(Shot):
    kind = "joint"

    def build(self):
        self.bone = mat("bone", C("#f1e7d0"), 0.45, sheen=0.2)
        self.cart = mat("cart", C("#dcedf2"), 0.18)
        self.cap_m = glass("capsule", C("#f08a96"), 0.32, 0.25)
        self.fluid_m = glass("fluid", C("#f5df7a"), 0.38, 0.1, emit=0.15)
        self.skin_m = glass("skin", C("#f2b49c"), 0.16, 0.35)
        self.lig_m = mat("lig", C("#fbf3ea"), 0.4, sheen=0.3)
        # proximal bone (metacarpal) and its head
        self.pb = assign(cyl("pbone", 0.27, 3.2, (-2.1, 0, 0), rot=(0, R(90), 0)), self.bone)
        self.ph = assign(sphere("phead", 1, scale=(0.46, 0.4, 0.4)), self.bone)
        self.pc = assign(sphere("pcart", 1, scale=(0.1, 0.36, 0.36)), self.cart)
        # distal bone (phalanx) and its base
        self.db = assign(cyl("dbone", 0.24, 2.0, (1.5, 0, 0), rot=(0, R(90), 0)), self.bone)
        self.dh = assign(sphere("dhead", 1, scale=(0.4, 0.36, 0.36)), self.bone)
        self.dc = assign(sphere("dcart", 1, scale=(0.09, 0.33, 0.33)), self.cart)
        # next joint + fingertip bone (static, for context)
        assign(sphere("j2a", 1, (2.55, 0, 0), (0.3, 0.27, 0.27)), self.bone)
        assign(sphere("j2b", 1, (2.95, 0, 0), (0.28, 0.24, 0.24)), self.bone)
        assign(cyl("tip", 0.18, 1.0, (3.5, 0, 0), rot=(0, R(90), 0)), self.bone)
        assign(sphere("tipend", 1, (4.0, 0, 0), (0.22, 0.2, 0.18)), self.bone)
        # capsule + fluid
        self.cap = assign(sphere("capsule", 1, seg=48, rings=24), self.cap_m)
        self.fl = assign(sphere("fluid", 1, seg=48, rings=24), self.fluid_m)
        # ligaments (bands over the joint)
        self.ligs = []
        # finger skin
        sk = assign(sphere("skin", 1, (0.6, 0, 0), (3.75, 0.85, 0.85), seg=64, rings=32), self.skin_m)
        self.skin = [sk]
        self.root = bpy.data.objects.new("root", None)
        bpy.context.scene.collection.objects.link(self.root)
        self.root.rotation_euler = (0, R(-72), 0)
        for o in list(bpy.data.objects):
            if o.type == "MESH" and o.parent is None:
                o.parent = self.root
        # dissolved gas specks + bubble
        rnd = random.Random(4)
        self.spm = mat("speck", C("#ffffff"), 0.1, emit=0.6)
        self.specks = []
        for i in range(46):
            d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)))
            d = Vector((d.x * 0.25, d.y * 0.5, d.z * 0.5))
            o = assign(sphere("speck", rnd.uniform(0.012, 0.022), seg=10, rings=6), self.spm)
            self.specks.append((o, d, rnd.uniform(0, 6.28)))
        self.bub_m = mat("bubble", C("#d8f0ff"), 0.04, emit=1.6)
        self.bub_m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.9
        self.bub_m.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value = 1.0
        self.bub = assign(sphere("bubble", 1, seg=48, rings=24), self.bub_m)
        self.mini = []
        for i in range(10):
            o = assign(sphere("mini", 1, seg=16, rings=8), self.bub_m)
            self.mini.append((o, Vector((rnd.uniform(-0.05, 0.05), rnd.uniform(-0.4, 0.4), rnd.uniform(-0.4, 0.4))), rnd.uniform(0.6, 1)))
        # pop ring + flash
        self.ring_m = mat("ring", C("#fff6c8"), 0.3, emit=6.0)
        bpy.ops.mesh.primitive_torus_add(major_radius=1, minor_radius=0.03, location=(0, 0, 0), rotation=(R(90), 0, 0))
        self.ring = assign(bpy.context.object, self.ring_m)
        self.flash = assign(sphere("flash", 1), mat("flash", C("#fffbe6"), 0.5, emit=8.0))
        # pull arrows
        self.arr_m = mat("arrow", C("#ff3b30"), 0.4, emit=2.5)
        self.arrows = []
        for s in (-1, 1):
            body = assign(cyl("arrow_b", 0.07, 0.5, (0, 0, 0), verts=16, rot=(0, R(90), 0)), self.arr_m)
            bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.17, radius2=0, depth=0.3, rotation=(0, R(90 * s), 0))
            head = assign(bpy.context.object, self.arr_m)
            body.parent = head.parent = self.root
            self.arrows.append((s, body, head))
        for o, _, _ in self.specks:
            o.parent = self.root
        self.bub.parent = self.root
        for o, _, _ in self.mini:
            o.parent = self.root
        # stopwatch
        self.watch = []
        face = assign(cyl("wface", 0.36, 0.06, (0, 0, 0), verts=48, rot=(R(90), 0, 0)), mat("wface", C("#fbfbfb"), 0.3))
        rim = assign(cyl("wrim", 0.41, 0.05, (0, 0.015, 0), verts=48, rot=(R(90), 0, 0)), mat("wrim", C("#2b3a4a"), 0.3))
        btn = assign(cyl("wbtn", 0.06, 0.12, (0, 0.015, 0.47), verts=16), mat("wrim", C("#2b3a4a"), 0.3))
        hand = assign(cyl("whand", 0.018, 0.3, (0, 0, 0), verts=8), mat("arrow", C("#ff3b30"), 0.4, emit=2.5))
        self.watch = [face, rim, btn]
        self.hand = hand
        bpy.ops.object.text_add(location=(0, 0, 0), rotation=(R(90), 0, 0))
        tx = bpy.context.object
        tx.data.body = "20 min"
        tx.data.align_x = "CENTER"
        tx.data.size = 0.3
        tx.data.extrude = 0.02
        assign(tx, mat("wtext", C("#ffffff"), 0.3, emit=0.8))
        self.text = tx

    def frame(self, t, cam):
        # joint gap: pulled apart 12.9 -> 14.6, released around 20.3
        gap = GAP0 + (GAP1 - GAP0) * ease(span(t, 12.95, 14.6)) * (1 - ease(span(t, 20.25, 20.9)))
        if t > 19.45:  # the pop snaps it a little
            gap -= 0.03 * math.exp(-(t - 19.45) * 9) * math.sin((t - 19.45) * 40)
        x = gap / 2
        self.ph.location = (-(x + 0.46), 0, 0)
        self.pc.location = (-(x + 0.07), 0, 0)
        self.pb.location = (-(x + 0.46) - 1.6, 0, 0)
        self.dh.location = (x + 0.4, 0, 0)
        self.dc.location = (x + 0.065, 0, 0)
        self.db.location = (x + 0.4 + 1.0, 0, 0)
        stretch = (gap - GAP0) / (GAP1 - GAP0)
        self.cap.scale = (0.62 + x, 0.55 - 0.04 * stretch, 0.55 - 0.04 * stretch)
        self.fl.scale = (0.5 + x, 0.47 - 0.04 * stretch, 0.47 - 0.04 * stretch)
        for o, a in self.ligs:
            o.location = (0, 0.5 * math.cos(a), 0.5 * math.sin(a))
            o.rotation_euler = (a, R(90), 0)
            o.scale = (1, 1, 1.0 + x * 1.6)
        # pressure drop: fluid gets a touch darker
        dim = span(t, 15.4, 16.2) * (1 - span(t, 19.4, 19.6))
        self.fluid_m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.15 - 0.1 * dim
        # skin visible only in the opening wide shot
        sk = 1 - span(t, 8.3, 9.0)
        for o in self.skin:
            o.hide_render = sk <= 0
        fade(self.skin_m, 0.24 * sk)
        # gas specks drift, then rush into the gap to form the bubble
        form = ease(span(t, 16.55, 17.9))
        for o, d, ph in self.specks:
            wob = Vector((0.03 * math.sin(t * 1.3 + ph), 0.04 * math.sin(t * 0.9 + ph * 2), 0.04 * math.cos(t * 1.1 + ph)))
            p = (Vector((d.x + 0.0, d.y, d.z)) + wob) * (1 - form)
            o.location = p
            o.hide_render = form >= 0.98
        grow = eout(span(t, 16.75, 18.1))
        shrink = ease(span(t, 20.5, 23.2))
        r = 0.2 * grow * (1 - shrink) * (1 + 0.04 * math.sin(t * 7))
        if 19.45 < t < 19.7:  # pop
            r *= 1 + 0.35 * math.sin(math.pi * span(t, 19.45, 19.7))
        self.bub.scale = (max(min(r * 0.6, x + 0.01), 1e-4), max(r * 1.45, 1e-4), max(r * 1.45, 1e-4))
        self.bub.hide_render = r < 0.003
        for o, off, sp in self.mini:
            u = span(t, 20.5, 23.2)
            s = 0.04 * sp * math.sin(math.pi * u)
            o.scale = (s, s, s)
            o.location = off * (0.6 + u * 0.8)
            o.hide_render = s < 0.002
        # pop ring + flash
        pu = span(t, 19.45, 19.95)
        self.ring.hide_render = not (0 < pu < 1)
        self.ring.scale = (0.2 + 1.6 * eout(pu),) * 3
        self.ring_m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 6 * (1 - pu)
        fu = span(t, 19.45, 19.62)
        self.flash.hide_render = not (0 < fu < 1)
        self.flash.scale = (0.15 + 0.35 * fu,) * 3
        fade(self.flash.material_slots[0].material, 0.6 * (1 - fu))
        # pull arrows
        av = span(t, 12.9, 13.2) * (1 - span(t, 15.2, 15.5))
        for s, body, head in self.arrows:
            push = 0.1 * math.sin(t * 8)
            bx = s * (x + 1.05 + push)
            body.location = (bx, -0.75, 0)
            head.location = (bx + s * 0.38, -0.75, 0)
            body.hide_render = head.hide_render = av <= 0
            body.scale = head.scale = (max(av, 0.01),) * 3
        # stopwatch
        wv = eout(span(t, 20.2, 20.55)) * (1 - span(t, 23.25, 23.3))
        wc = Vector((-0.1, -1.0, 0.98))
        for o in self.watch:
            o.hide_render = wv <= 0
        self.watch[0].location = wc
        self.watch[1].location = wc + Vector((0, 0.025, 0))
        self.watch[2].location = wc + Vector((0, 0, 0.45 * 0.75 * max(wv, 0.01)))
        for o in self.watch:
            o.scale = (max(wv * 0.75, 0.01),) * 3
        ang = -2 * math.pi * 3.5 * span(t, 20.5, 23.2)
        self.hand.hide_render = wv <= 0
        self.hand.rotation_euler = (0, ang, 0)
        self.hand.location = wc + Vector((-0.11 * math.sin(-ang) * wv, -0.035, 0.11 * math.cos(-ang) * wv))
        self.hand.scale = (max(wv * 0.75, 0.01),) * 3
        self.text.hide_render = wv <= 0
        self.text.location = wc + Vector((0, -0.05, -0.5))
        self.text.scale = (max(wv * 0.8, 0.01),) * 3
        # cameras (hard cuts between beats)
        if t < 9.15:
            u = ease(span(t, 7.0, 9.15))
            cam.set(Vector((1.0, -11.0, 1.2)).lerp(Vector((0.3, -3.6, 0.3)), u), Vector((0.25, 0, 0.7)).lerp(Vector((0, 0, 0)), u),
                    lens=38, fstop=11, t=t, shake=0.01)
        elif t < 12.85:
            a = R(lerp(-110, -72, span(t, 9.15, 12.85)))
            cam.set((3.4 * math.cos(a), 3.4 * math.sin(a), 0.6), (0, 0, 0.05), lens=40, fstop=9, t=t, shake=0.01)
        elif t < 16.5:
            cam.set(keys(t, [(12.85, (0.3, -3.9, 0.4)), (16.5, (0.15, -3.2, 0.3))]), (0, 0, 0.05), lens=40, fstop=9, t=t, shake=0.01)
        elif t < 20.2:
            sh = 0.06 * math.exp(-(t - 19.45) * 6) if t > 19.45 else 0.0
            p = Vector(keys(t, [(16.5, (0.7, -3.9, 0.35)), (19.45, (0.35, -3.1, 0.15))])) + Vector((sh * math.sin(t * 90), 0, sh * math.cos(t * 77)))
            cam.set(p, (0, 0, 0), lens=48, fstop=8, t=t, shake=0.008)
        else:
            cam.set(keys(t, [(20.2, (0.25, -3.9, 0.6)), (23.3, (0.1, -3.4, 0.55))]), (0, 0, 0.45), lens=40, fstop=10, t=t, shake=0.008)


SHOTS = [
    make(Family, 0.0, 7.0),
    make(Joint, 7.0, 23.3),
    make(Family, 23.3, 25.1),
    make(Doctor, 25.1, 30.0),
    make(Family, 30.0, END),
]


def main():
    out = sys.argv[1]
    if "," in sys.argv[2] or "." in sys.argv[2]:
        frames = sorted(int(round(float(x) * FPS)) for x in sys.argv[2].split(","))
        rest = sys.argv[3:]
    else:
        frames = range(int(sys.argv[2]), int(sys.argv[3]))
        rest = sys.argv[4:]
    scale = float(rest[0]) if len(rest) > 0 else 0.6
    samples = int(rest[1]) if len(rest) > 1 else 16
    os.makedirs(out, exist_ok=True)
    cur = None
    cam = None
    for f in frames:
        path = os.path.join(out, "f%05d.png" % f)
        if os.path.exists(path):
            continue
        t = f / FPS
        shot = next((s for s in SHOTS if s.t0 <= t < s.t1), None)
        if shot is None:
            continue
        if shot is not cur and not (cur is not None and type(cur) is type(shot) and shot.kind == "people" and type(shot) is Family):
            reset()
            (joint_setup if shot.kind == "joint" else people_setup)(scale, samples)
            cam = Cam()
            shot.build()
        elif shot is not cur:  # another Family block: reuse the built characters
            for k in ("h", "kid", "krig", "gran", "grig", "kh0", "gh0"):
                setattr(shot, k, getattr(cur, k))
        cur = shot
        shot.frame(t, cam)
        bpy.context.scene.render.filepath = path
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
