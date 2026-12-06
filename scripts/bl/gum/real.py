"""Gum short, people shots with realistic MakeHuman characters (the organ shots stay in shots.py).
usage: python3 real.py <outdir> <from_frame> <to_frame> [scale] [samples]
       python3 real.py <outdir> <t1,t2,...> [scale] [samples]
"""
import sys, os, math, json, wave, random
import numpy as np
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "lie"))
sys.path.insert(0, os.path.join(HERE, "..", "real"))
import addon_utils
from lib import lerp, clamp, ease, eout, span, keys, C, mat, assign, sphere, box, Cam, reset, sun, area, render_setup

FPS = 24
END = 30.6
R = math.radians
ROOT = os.path.join(HERE, "..", "..", "..")

# ---- voice envelope (mom lip-sync) ----
_w = wave.open(os.path.join(ROOT, "out", "gum", "vo48.wav"))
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


def setup(scale, samples):
    render_setup(scale, samples)
    sc = bpy.context.scene
    sc.render.use_freestyle = False
    sc.render.film_transparent = True
    sc.render.image_settings.color_mode = "RGBA"
    sc.view_settings.look = "AgX - Punchy"
    sc.cycles.transparent_max_bounces = 16
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.42, 0.68, 0.95, 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.55
    sun((-2.5, -2.5, 4), 5.0, (1, 0.94, 0.86), 3)
    area((2.5, -2.5, 1.8), (0, 0, 1.1), 120, 2.5)
    area((0.5, 3, 2.2), (0, 0, 1.2), 300, 2, (0.85, 0.92, 1))
    bpy.ops.mesh.primitive_plane_add(size=12, location=(0, 0, 0))
    bpy.context.object.is_shadow_catcher = True


def people(with_mom=True):
    addon_utils.enable("bl_ext.user_default.mpfb", default_set=True)
    import human
    from bl_ext.user_default.mpfb.services.faceservice import FaceService
    arms0 = set(o for o in bpy.data.objects if o.type == "ARMATURE")
    kid = human.make_person(gender=1.0, age=0.19, skin="young_caucasian_male", hair="short02",
                            clothes=("male_casualsuit06", "shoes01"), eye_mat="bluegreen")
    krig = [o for o in bpy.data.objects if o.type == "ARMATURE" and o not in arms0][0]
    FaceService.load_targets(kid, load_microsoft_visemes=False, load_arkit_faceunits=True)
    FaceService.interpolate_targets(kid)
    human.skin_detail(kid)
    mom = mrig = None
    if with_mom:
        arms1 = set(o for o in bpy.data.objects if o.type == "ARMATURE")
        mom = human.make_person(gender=0.0, age=0.55, skin="middleage_caucasian_female", hair="ponytail01",
                                eyebrows="eyebrow010", clothes=("female_elegantsuit01", "shoes03"), eye_mat="brownlight")
        mrig = [o for o in bpy.data.objects if o.type == "ARMATURE" and o not in arms1][0]
        FaceService.load_targets(mom, load_microsoft_visemes=False, load_arkit_faceunits=True)
        FaceService.interpolate_targets(mom)
        human.skin_detail(mom)
    return human, kid, krig, mom, mrig


def head_pt(rig):
    bpy.context.view_layer.update()
    return rig.matrix_world @ rig.pose.bones["head"].head


class Shot:
    t0 = t1 = 0


def make(cls, t0, t1, **kw):
    s = cls()
    s.t0, s.t1 = t0, t1
    for k, v in kw.items():
        setattr(s, k, v)
    return s


KPOS = Vector((0.32, 0, 0))
MPOS = Vector((-0.4, 0.2, 0))


class Family(Shot):
    def build(self):
        self.h, self.kid, self.krig, self.mom, self.mrig = people(True)
        self.krig.location = KPOS
        self.krig.rotation_euler = (0, 0, R(-25))
        self.mrig.location = MPOS
        self.mrig.rotation_euler = (0, 0, R(35))
        self.h.pose(self.krig, **self.h.arms_down())
        self.h.pose(self.mrig, **self.h.arms_down())
        self.kh0 = head_pt(self.krig)
        self.mh0 = head_pt(self.mrig)

    def frame(self, t, cam):
        h, kid, krig, mom, mrig = self.h, self.kid, self.krig, self.mom, self.mrig
        kb = blink(t, 1)
        mb = blink(t, 2)
        if t < 2.2:  # chewing, gulp, shock
            chew = 0.5 + 0.5 * math.sin(2 * math.pi * 2.6 * t) if t < 0.85 else 0.0
            gulp = span(t, 0.85, 1.0) * (1 - span(t, 1.15, 1.45))
            shock = eout(span(t, 1.1, 1.35))
            h.pose(krig, **h.arms_down({"head": (12 * gulp - 4 * shock, 0, 3 * math.sin(t * 5) * (t < 0.85)),
                                        "neck01": (6 * gulp, 0, 0)}))
            h.face_all(kid, jawOpen=0.2 * chew * (1 - shock) + 0.28 * shock, mouthClose=0.15 * chew,
                       mouthPress_=0.6 * gulp, eyeWide_=0.9 * shock, browInnerUp=0.9 * shock,
                       browOuterUp_=0.5 * shock, mouthFunnel=0.3 * shock, eyeBlink_=kb * (1 - shock) + 0.4 * gulp,
                       mouthSmile_=0.25 * (1 - shock) * (t < 0.85), cheekSquint_=0.15 * (t < 0.85))
            kh = self.kh0
            cam.set(keys(t, [(0, (kh.x - 0.25, kh.y - 0.75, kh.z + 0.05)), (2.2, (kh.x - 0.2, kh.y - 0.6, kh.z + 0.04))]),
                    (kh.x, kh.y, kh.z + 0.06), lens=55, fstop=2.8, t=t, shake=0.002)
            return
        if t < 5.4:  # mom lectures, wagging finger
            wag = 6 * math.sin(t * 14)
            raise_ = eout(span(t, 2.2, 2.6))
            h.pose(mrig, **h.arms_down({"upperarm01__L": (38 * raise_, 0, -32 + 22 * raise_),
                                        "lowerarm01__L": (62 * raise_, 0, -8 + wag * raise_),
                                        "head": (10, 0, 4 * math.sin(t * 3)), "neck01": (6, 0, 0)}))
            e = vo_env(t) if 2.25 < t < 4.95 else 0.0
            h.face_all(mom, jawOpen=0.42 * e, mouthFunnel=0.2 * e * (0.5 + 0.5 * math.sin(t * 17)),
                       browDown_=0.65, eyeSquint_=0.3, mouthFrown_=0.3 * (1 - e), eyeBlink_=mb)
            scared = eout(span(t, 4.1, 4.4))
            h.pose(krig, **h.arms_down({"head": (-8, 0, 0)}))
            h.face_all(kid, browInnerUp=0.7 + 0.3 * scared, mouthFrown_=0.4 * (1 - scared), eyeLookUp_=0.35,
                       eyeLookOutRight=0.3, eyeLookInLeft=0.3, eyeWide_=0.9 * scared, jawOpen=0.22 * scared,
                       mouthStretch_=0.3 * scared, eyeBlink_=kb * (1 - scared))
            cam.set(keys(t, [(2.2, (0.0, -3.0, 1.15)), (5.4, (-0.02, -2.6, 1.1))]), (-0.04, 0, 0.95), lens=42, fstop=4.5, t=t)
            return
        if t < 7.0:  # kid looks down at his belly, camera dives in
            look = ease(span(t, 5.45, 5.9))
            h.pose(krig, **h.arms_down({"head": (25 * look, 0, 0), "neck01": (15 * look, 0, 0), "spine05": (6 * look, 0, 0),
                                        "upperarm01__L": (25 * look, 0, -32), "upperarm01__R": (25 * look, 0, 32),
                                        "lowerarm01__L": (40 * look, 0, -30 * look), "lowerarm01__R": (40 * look, 0, 30 * look)}))
            h.face_all(kid, eyeWide_=0.7, browInnerUp=0.8, eyeLookDown_=0.8 * look, jawOpen=0.15, mouthFunnel=0.3)
            h.pose(mrig, **h.arms_down({"head": (10, 0, 0)}))
            h.face_all(mom, browDown_=0.5, eyeBlink_=mb)
            belly = Vector((KPOS.x, -0.05, 0.85))
            u = span(t, 5.9, 7.0) ** 2.2
            pos = Vector((-0.02, -2.6, 1.1)).lerp(belly + Vector((0.0, -0.22, 0.02)), u)
            tg = Vector((-0.04, 0, 0.95)).lerp(belly, u)
            cam.set(pos, tg, lens=42, fstop=4.5, t=t)
            return
        # 27.1 -> end: mom shocked, kid smug
        shock = eout(span(t, 27.1, 27.35))
        h.pose(mrig, **h.arms_down({"upperarm01__L": (45 * shock, 0, -32 + 20 * shock), "upperarm01__R": (45 * shock, 0, 32 - 20 * shock),
                                    "lowerarm01__L": (125 * shock, 0, -10), "lowerarm01__R": (125 * shock, 0, 10),
                                    "head": (6 - 8 * shock, 0, 0)}))
        h.face_all(mom, eyeWide_=1.0 * shock, browInnerUp=1.0 * shock, browOuterUp_=0.9 * shock, jawOpen=0.55 * shock,
                   mouthFunnel=0.25 * shock, eyeBlink_=mb * (1 - shock))
        smug = eout(span(t, 28.5, 28.8))
        h.pose(krig, **h.arms_down({"head": (-6, 0, 6 * smug)}))
        h.face_all(kid, mouthSmile_=0.75 * smug + 0.1, cheekSquint_=0.4 * smug, eyeSquint_=0.35 * smug,
                   browDownLeft=0.4 * smug, browOuterUpRight=0.5 * smug, eyeBlink_=kb)
        cam.set(keys(t, [(27.1, (-0.05, -2.8, 1.15)), (END, (-0.03, -2.3, 1.12))]), (-0.04, 0, 1.0), lens=42, fstop=4.5, t=t)


class Toilet(Shot):
    def build(self):
        white = mat("porcelain", C("#f4f6f8"), 0.15)
        bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=0.13, radius2=0.2, depth=0.36, location=(0, 0, 0.18))
        assign(bpy.context.object, white)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.19, minor_radius=0.035, location=(0, 0, 0.4))
        bpy.context.object.scale = (1, 1.15, 1)
        assign(bpy.context.object, white)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.19, minor_radius=0.022, location=(0, 0, 0.44))
        bpy.context.object.scale = (1, 1.15, 0.6)
        assign(bpy.context.object, white)
        assign(box("tank", (0.44, 0.17, 0.38), (0, 0.3, 0.64), 0.03), white)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.03, depth=0.02, location=(0.15, 0.21, 0.8), rotation=(R(90), 0, 0))
        assign(bpy.context.object, mat("chrome", C("#b8c0c8"), 0.1))
        self.h, self.kid, self.krig, _, _ = people(False)
        k = self.krig
        sit = {"upperleg01__L": (-88, 0, -4), "upperleg01__R": (-88, 0, 4), "lowerleg01__L": (88, 0, 0), "lowerleg01__R": (88, 0, 0),
               "upperarm01__L": (22, 0, -24), "upperarm01__R": (22, 0, 24), "lowerarm01__L": (18, 0, -6), "lowerarm01__R": (18, 0, 6)}
        self.sit = sit
        self.h.pose(k, **self.h.arms_down(sit))
        bpy.context.view_layer.update()
        pel = k.matrix_world @ k.pose.bones["pelvis.L"].head
        k.location = (0, 0.06, 0.47 - pel.z)
        wm = mat("water", C("#7cc8f0"), 0.05)
        rnd = random.Random(3)
        self.drops = []
        for i in range(10):
            d = assign(sphere("drop", 0.014), wm)
            self.drops.append((d, Vector((rnd.uniform(-1, 1), rnd.uniform(-0.6, 0.2), rnd.uniform(1.5, 2.5))).normalized(), rnd.uniform(0.6, 1.0)))
        self.kh0 = head_pt(k)

    def frame(self, t, cam):
        h, kid, k = self.h, self.kid, self.krig
        plop = 25.85
        strain = 1.0 if t < plop else 0.0
        h.pose(k, **h.arms_down(dict(self.sit, head=(4 * math.sin(t * 2), 0, 3 * math.sin(t * 1.3)))))
        surprise = span(t, plop, plop + 0.12) * (1 - span(t, 26.35, 26.6))
        happy = eout(span(t, 26.4, 26.7))
        h.face_all(kid, eyeBlink_=0.95 * strain, browDown_=0.6 * strain, mouthPress_=0.7 * strain, noseSneer_=0.35 * strain,
                   cheekSquint_=0.3 * strain + 0.4 * happy, eyeWide_=0.8 * surprise, jawOpen=0.3 * surprise, browInnerUp=0.8 * surprise,
                   mouthSmile_=0.8 * happy, eyeSquint_=0.3 * happy)
        for d, v, sp in self.drops:
            u = (t - plop) / 0.55
            d.hide_render = not (0 < u < 1)
            if 0 < u < 1:
                d.location = Vector((0, -0.12, 0.36)) + Vector((v.x * 0.2, v.y * 0.1, 0)) * u * sp + Vector((0, 0, 0.5 * u * sp - 0.6 * u * u))
        kh = self.kh0
        cam.set(keys(t, [(24.2, (0.25, -2.2, 0.95)), (27.1, (0.2, -1.8, 0.9))]), (0, 0, 0.72), lens=42, fstop=4.5, t=t)


SHOTS = [
    make(Family, 0.0, 7.0),
    make(Toilet, 24.2, 27.1),
    make(Family, 27.1, END),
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
        if shot is not cur:
            reset()
            setup(scale, samples)
            cam = Cam()
            shot.build()
            cur = shot
        shot.frame(t, cam)
        bpy.context.scene.render.filepath = path
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
