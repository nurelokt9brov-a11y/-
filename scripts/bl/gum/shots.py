"""'What happens when you swallow gum' - 3D short on #9AD7F8 (transparent film, 24 fps).
usage: python3 shots.py <outdir> <from_frame> <to_frame> [scale] [samples]
       python3 shots.py <outdir> <t1,t2,...> [scale] [samples]      (stills)
"""
import sys, os, math, random
import bpy
from mathutils import Vector

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lie"))
from lib import (lerp, clamp, ease, eout, span, keys, C, mat, assign, sphere, box, cyl, unit_tube, set_tube,
                 parent, empty, reset, sun, area, Cam, render_setup, Char, _MATS)

FPS = 24
END = 30.6
R = math.radians


def upd():
    bpy.context.view_layer.update()


def bump(m, scale=40.0, strength=0.15):
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tx = nt.nodes.new("ShaderNodeTexNoise")
    tx.inputs["Scale"].default_value = scale
    bn = nt.nodes.new("ShaderNodeBump")
    bn.inputs["Strength"].default_value = strength
    nt.links.new(tx.outputs["Fac"], bn.inputs["Height"])
    nt.links.new(bn.outputs["Normal"], b.inputs["Normal"])
    return m


def glass(name, color, alpha, rough=0.2, emit=0.0):
    m = mat(name, color, rough, sheen=0.3, emit=emit)
    m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = alpha
    return m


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
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.75
    sun((-2, -3, 5), 3.4, (1.0, 0.95, 0.88), 6)
    area((2.5, -3, 2.5), (0, 0, 0.6), 260, 4, (0.9, 0.95, 1.0))


def floor():
    bpy.ops.mesh.primitive_plane_add(size=12, location=(0, 0, 0))
    bpy.context.object.is_shadow_catcher = True


class Shot:
    t0 = t1 = 0
    group = None


def make(cls, t0, t1, **kw):
    s = cls()
    s.t0, s.t1 = t0, t1
    for k, v in kw.items():
        setattr(s, k, v)
    return s


# ---------------- people ----------------
KSC = 0.78  # kid scale
KPOS = Vector((0.3, 0, 0))
MPOS = Vector((-0.38, 0.12, 0))


def chew(t, rate=0.19):
    return "talk" if int(t / rate) % 2 == 0 else "flat"


def talking(t, words, a, b):
    for (w0, w1, _) in words:
        if a <= w0 < b and w0 <= t < w1:
            return "talk" if int((t - w0) / 0.11) % 2 == 0 else "open"
    return "flat"


class Family(Shot):
    group = "family"

    def build(self):
        floor()
        self.kid = Char("KID", shirt="#e8473a", tie=None, hair="#7a3e16", hairstyle="short", body_r=0.15, body_h=0.42)
        self.mom = Char("MOM", dress="#3d9a6c", tie=None, hair="#4a2410", hairstyle="long", body_r=0.16, body_h=0.5)
        import json
        self.words = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "out", "gum", "words.json")))

    def frame(self, t, cam):
        k, m = self.kid, self.mom
        kr = -0.35
        mr = 0.55
        if t < 2.2:  # chew, gulp
            gulp = span(t, 0.85, 1.05) * (1 - span(t, 1.15, 1.5))
            k.pose(t, KPOS, kr * 0.3, KSC, squash=1 - 0.04 * gulp, head=(0.25 * gulp, 0, 0.04 * math.sin(t * 6) * (t < 0.85)),
                   handL=None, handR=(0.1, -0.22, 0.95) if t < 0.85 else None)
            if t < 0.85:
                k.set_face(eyes="happy", brows="flat", mouth=chew(t))
            elif t < 1.3:
                k.set_face(eyes="wide", brows="raised", mouth="o")
            else:
                k.set_face(eyes="wide", brows="raised", mouth="wavy", look=0.15)
            m.hide(True)
            cam.set(keys(t, [(0, (0.38, -1.25, 1.12)), (2.2, (0.36, -1.05, 1.08))]), (0.3, 0, 1.03), lens=50, fstop=2.8, t=t)
            return
        m.hide(False)
        if t < 5.4 or t >= 27.1:
            fin = t >= 27.1
            wag = 0.05 * math.sin(t * 16)
            if not fin:
                m.pose(t, MPOS, mr, 1.0, head=(0.22, 0, 0.05 * math.sin(t * 3)), handR=(0.3, -0.32, 1.3 + wag),
                       handL=(-0.22, -0.12, 0.8))
                m.set_face(eyes="half", brows="raised", mouth=talking(t, self.words, 2.2, 5.4))
                k.pose(t, KPOS, kr, KSC, head=(-0.2, 0, 0))
                if t < 4.15:
                    k.set_face(eyes="open", brows="sad", mouth="flat", look=-0.2)
                else:
                    k.set_face(eyes="wide", brows="sad", mouth="wavy", extra="sweat", look=-0.2)
                cam.set(keys(t, [(2.2, (0.0, -2.9, 1.15)), (5.4, (0.0, -2.6, 1.1))]), (-0.03, 0, 0.85), lens=40, fstop=4, t=t)
            else:
                shock = eout(span(t, 27.1, 27.4))
                m.pose(t, MPOS, mr, 1.0, squash=1 + 0.05 * shock * (1 - span(t, 27.4, 27.8)), head=(0.15, 0, 0),
                       handR=(0.2, -0.24, 1.38), handL=(-0.2, -0.24, 1.38))
                m.set_face(eyes="wide", brows="raised", mouth="o")
                smug = t > 28.5
                k.pose(t, KPOS, kr, KSC, head=(-0.2, 0, 0.12 * smug), handL=None,
                       handR=(0.22, -0.2, 1.05) if smug else None)
                k.set_face(eyes="happy" if smug else "open", brows="sly" if smug else "flat", mouth="grin" if smug else "smile", look=-0.2)
                cam.set(keys(t, [(27.1, (-0.05, -2.9, 1.1)), (END, (-0.03, -2.5, 1.05))]), (-0.05, 0, 0.85), lens=40, fstop=4, t=t)
            return
        # 5.4 - 7.0: kid looks at belly, camera dives into it
        m.pose(t, MPOS, mr, 1.0, head=(0.22, 0, 0))
        m.set_face(eyes="half", brows="raised", mouth="flat")
        k.pose(t, KPOS, kr * (1 - span(t, 5.4, 5.8)), KSC, head=(0.45 * ease(span(t, 5.5, 5.9)), 0, 0),
               handL=(-0.14, -0.2, 0.78), handR=(0.14, -0.2, 0.78))
        k.set_face(eyes="wide", brows="raised", mouth="o", look=0.0)
        u = span(t, 5.9, 7.0) ** 2.2
        pos = Vector((0.0, -2.6, 1.1)).lerp(Vector((0.3, -0.16, 0.66)), u)
        tg = Vector((-0.03, 0, 0.85)).lerp(Vector((0.3, 0, 0.64)), u)
        cam.set(pos, tg, lens=40, fstop=4, t=t)


class Toilet(Shot):
    group = "toilet"

    def build(self):
        floor()
        white = mat("porcelain", C("#f4f6f8"), 0.15)
        bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=0.12, radius2=0.2, depth=0.36, location=(0, 0, 0.18))
        assign(bpy.context.object, white)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.19, minor_radius=0.035, location=(0, 0, 0.4))
        assign(bpy.context.object, white)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.19, minor_radius=0.025, location=(0, 0, 0.44))
        bpy.context.object.scale = (1, 1.15, 0.6)
        assign(bpy.context.object, white)
        box("tank", (0.44, 0.17, 0.38), (0, 0.27, 0.62), 0.03)
        assign(bpy.data.objects["tank"], white)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.03, depth=0.02, location=(0.15, 0.18, 0.78), rotation=(R(90), 0, 0))
        assign(bpy.context.object, mat("chrome", C("#b8c0c8"), 0.1))
        self.kid = Char("KID", shirt="#e8473a", tie=None, hair="#7a3e16", hairstyle="short", body_r=0.15, body_h=0.42)
        wm = glass("water", C("#7cc8f0"), 0.7, 0.05)
        rnd = random.Random(3)
        self.drops = []
        for i in range(10):
            d = assign(sphere("drop", 0.014), wm)
            self.drops.append((d, Vector((rnd.uniform(-1, 1), rnd.uniform(-0.6, 0.2), rnd.uniform(1.5, 2.5))).normalized(), rnd.uniform(0.6, 1.0)))

    def frame(self, t, cam):
        k = self.kid
        seat = 0.45
        loc = Vector((0, -0.04, seat - 0.72 * KSC))
        fz = 0.04 - loc.z / KSC
        plop = 25.85
        k.pose(t, loc, 0, KSC, head=(0.05 * math.sin(t * 2), 0, 0.06 * math.sin(t * 1.3)),
               handL=(-0.22, -0.18, 0.78), handR=(0.22, -0.18, 0.78),
               footL=(-0.1, -0.42, fz), footR=(0.1, -0.42, fz), squash=1 + 0.03 * math.sin(t * 9) * (t < plop))
        if t < plop:
            k.set_face(eyes="closed", brows="flat", mouth="flat")
        elif t < 26.4:
            k.set_face(eyes="wide", brows="raised", mouth="o")
        else:
            k.set_face(eyes="happy", brows="flat", mouth="smile")
        for d, v, sp in self.drops:
            u = (t - plop) / 0.55
            d.hide_render = not (0 < u < 1)
            if 0 < u < 1:
                d.location = Vector((0, -0.08, 0.32)) + Vector((v.x * 0.18, v.y * 0.1, 0)) * u * sp + Vector((0, 0, 0.5 * u * sp - 0.6 * u * u))
        cam.set(keys(t, [(24.2, (0.1, -2.3, 0.85)), (END, (0.05, -1.9, 0.8))]), (0, 0, 0.62), lens=40, fstop=4, t=t)


# ---------------- organs ----------------
STOM_C = Vector((0.2, 0, 0.25))


def polyline_len(pts):
    L = [0.0]
    for a, b in zip(pts, pts[1:]):
        L.append(L[-1] + (b - a).length)
    return L


def along(pts, L, d):
    d = clamp(d, 0, L[-1])
    for i in range(1, len(pts)):
        if d <= L[i]:
            u = (d - L[i - 1]) / max(1e-9, L[i] - L[i - 1])
            return pts[i - 1].lerp(pts[i], u)
    return pts[-1]


def gut_path():
    pts = [Vector((0.62, 0, -0.02)), Vector((0.72, 0, -0.18))]
    xs = (0.78, -0.55)
    z = -0.3
    left = True
    for row in range(4):
        x0, x1 = (xs[0], xs[1]) if left else (xs[1], xs[0])
        n = 14
        for i in range(n + 1):
            pts.append(Vector((lerp(x0, x1, i / n), 0, z + 0.02 * math.sin(i))))
        # half-turn
        cx = x1
        for j in range(1, 9):
            a = math.pi / 2 - math.pi * j / 8
            s = -1 if left else 1
            pts.append(Vector((cx + s * 0.13 * math.cos(a), 0, z - 0.13 + 0.13 * math.sin(a))))
        z -= 0.26
        left = not left
    return pts


class Organs(Shot):
    group = "organs"

    def build(self):
        wall = bump(glass("wall", C("#f0798a"), 0.4, 0.3), 12, 0.2)
        eso = cyl("eso", 0.075, 1.1, (0.03, 0, 1.17))
        eso.rotation_euler = (0, R(3), 0)
        assign(eso, wall)
        self.stom = assign(sphere("stomach", 1, (0, 0, 0), (0.5, 0.32, 0.36), seg=48, rings=24), wall)
        self.stom.location = STOM_C
        self.stom.rotation_euler = (0, R(22), 0)
        pyl = assign(sphere("pylorus", 1, (0.6, 0, -0.0), (0.13, 0.11, 0.1)), wall)
        acid = glass("acid", C("#c9ec3a"), 0.42, 0.1, emit=0.2)
        self.liq = assign(sphere("acid", 1, (0, 0, 0), (0.42, 0.26, 0.17), seg=48, rings=24), acid)
        self.liq.location = STOM_C + Vector((0, 0, -0.15))
        self.liq.rotation_euler = (0, R(12), 0)
        # intestines
        self.path = gut_path()
        self.L = polyline_len(self.path)
        cu = bpy.data.curves.new("gut", "CURVE")
        cu.dimensions = "3D"
        cu.bevel_depth = 0.07
        cu.bevel_resolution = 6
        cu.use_fill_caps = True
        sp = cu.splines.new("POLY")
        sp.points.add(len(self.path) - 1)
        for p, v in zip(sp.points, self.path):
            p.co = (v.x, v.y, v.z, 1)
        gut = bpy.data.objects.new("gut", cu)
        bpy.context.collection.objects.link(gut)
        gut.data.materials.append(bump(glass("gutwall", C("#f39a7c"), 0.38, 0.3), 14, 0.2))
        # gum
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=0.06)
        g = bpy.context.object
        g.name = "gum"
        rnd = random.Random(2)
        for v in g.data.vertices:
            v.co *= 1 + 0.12 * math.sin(v.co.x * 90 + 1) * math.sin(v.co.y * 70) + 0.05 * rnd.random()
        g.scale = (1.15, 0.95, 0.85)
        assign(g, mat("gum", C("#ff4fa0"), 0.35, sheen=0.3, emit=0.15))
        self.gum = g
        # bread bits that dissolve
        bread = bump(mat("bread", C("#e9c88a"), 0.8), 30, 0.4)
        self.bread = []
        for p in ((0.0, -0.05, 0.12), (0.32, 0.02, 0.08), (0.25, -0.08, 0.18)):
            b = box("bread", (0.07, 0.07, 0.07), p, 0.015)
            assign(b, bread)
            b.location = STOM_C + Vector(p) - Vector((0.2, 0, 0.25)) + Vector((0, 0, 0.0))
            b.rotation_euler = (rnd.random() * 3, rnd.random() * 3, 0)
            self.bread.append(b)
        bm_ = glass("bubble", C("#f4ffd0"), 0.55, 0.05)
        self.bubbles = []
        for i in range(36):
            o = assign(sphere("bub", 0.011, seg=12, rings=6), bm_)
            self.bubbles.append((o, Vector((rnd.uniform(-0.3, 0.3), rnd.uniform(-0.15, 0.05), 0)), rnd.random(), rnd.uniform(0.5, 1.0)))
        self.drops = []
        for i in range(8):
            o = assign(sphere("drop", 0.015, seg=12, rings=6), acid)
            self.drops.append((o, Vector((rnd.uniform(-1, 1), rnd.uniform(-0.4, 0.4), rnd.uniform(1.2, 2))).normalized()))
        food = mat("food", C("#b9874a"), 0.6)
        self.food = [assign(sphere("food", 0.045, seg=16, rings=8, scale=(1.2, 1, 0.9)), food) for _ in range(7)]

    def frame(self, t, cam):
        g = self.gum
        top = Vector((0.0, 0, 1.75))
        bot = Vector((0.06, 0, 0.66))
        rest = STOM_C + Vector((-0.06, 0, -0.12))
        surf = STOM_C.z - 0.15 + 0.16
        for o, _ in self.drops:
            o.hide_render = True
        # stomach squeeze
        sq = 0.0
        if 16.2 <= t < 19.8:
            sq = 0.5 + 0.5 * math.sin(2 * math.pi * 1.25 * (t - 16.2) - math.pi / 2)
        self.stom.scale = (1 - 0.1 * sq, 1 - 0.05 * sq, 1 + 0.05 * sq)
        self.liq.scale = (1 - 0.1 * sq, 1, 1 + 0.08 * sq)
        for b in self.bread:
            k = 1 - 0.85 * ease(span(t, 11.4, 15.2))
            b.scale = (k, k, k)
            b.hide_render = t < 10.6 or t > 19.8
        for o, off, ph, sp in self.bubbles:
            on = 10.8 < t < 19.8
            o.hide_render = not on
            if on:
                u = (t * 0.5 * sp + ph) % 1.0
                o.location = STOM_C + Vector((0, 0, -0.27)) + off + Vector((0.03 * math.sin(t * 5 + ph * 9), 0, 0.3 * u))
                o.scale = (0.5 + u,) * 3
        for o in self.food:
            o.hide_render = t < 19.8
        if t < 9.3:
            u = ease(span(t, 7.0, 9.3))
            p = top.lerp(bot, u)
            g.location = p
            g.rotation_euler = (0, t * 2, 0)
            g.scale = (1.0, 0.95, 1.2)
        elif t < 10.1:
            u = span(t, 9.3, 10.1)
            p = bot.lerp(rest, u) + Vector((0, 0, 0.12 * math.sin(math.pi * u) * 0))
            g.location = p
            g.rotation_euler = (0, t * 3, 0)
            g.scale = (1.15, 0.95, 0.85)
        elif t < 16.2:
            g.location = rest + Vector((0, 0, 0.012 * math.sin(t * 3)))
            g.rotation_euler = (0.2 * math.sin(t), t * 0.4, 0)
            for o, d in self.drops:
                u = span(t, 9.95, 10.6)
                o.hide_render = not (0 < u < 1)
                o.location = Vector((rest.x, 0, surf)) + Vector((d.x * 0.2, d.y * 0.1, 0)) * u + Vector((0, 0, d.z * 0.35 * u - 0.7 * u * u))
        elif t < 19.8:
            w = (t - 16.2) * 3.2
            g.location = STOM_C + Vector((-0.02 + 0.14 * math.cos(w), 0, -0.13 + 0.06 * math.sin(w)))
            g.rotation_euler = (w, w * 0.6, 0)
        else:
            d = 0.0
            if t < 20.7:
                u = ease(span(t, 19.8, 20.7))
                g.location = (STOM_C + Vector((0.12, 0, -0.13))).lerp(self.path[0], u)
            else:
                d = 3.2 * ease(span(t, 20.7, 24.2)) ** 0.9
                g.location = along(self.path, self.L, d)
            g.rotation_euler = (t * 2, 0, t)
            for i, o in enumerate(self.food):
                off = (i - 3) * 0.17 + (0.08 if i >= 3 else 0)
                o.location = along(self.path, self.L, max(0.0, d + off)) + Vector((0, 0.0, 0.01 * math.sin(t * 4 + i)))
                if t < 20.7:
                    o.location = along(self.path, self.L, max(0.0, off + 0.6))
        # cameras
        if t < 11.0:
            cam.set(keys(t, [(7.0, (0.45, -3.2, 1.35)), (9.2, (0.35, -3.0, 0.95)), (11.0, (0.35, -2.6, 0.7))]),
                    keys(t, [(7.0, (0.1, 0, 1.2)), (9.2, (0.15, 0, 0.6)), (11.0, (0.15, 0, 0.35))]), lens=40, fstop=5.6, t=t)
        elif t < 16.2:
            cam.set(keys(t, [(11.0, (0.25, -1.05, 0.3)), (16.2, (0.2, -0.85, 0.25))]), rest + Vector((0.02, 0, 0.02)),
                    lens=45, fstop=4, t=t)
        elif t < 19.8:
            cam.set(keys(t, [(16.2, (0.3, -2.1, 0.45)), (19.8, (0.3, -1.9, 0.4))]), STOM_C + Vector((0.0, 0, -0.05)),
                    lens=40, fstop=5.6, t=t)
        else:
            gp = g.location
            tg = Vector((gp.x * 0.7, 0, gp.z + 0.05))
            cam.set(tg + Vector((0.05, -1.7, 0.2)), tg, lens=40, fstop=5.6, t=t)


SHOTS = [
    make(Family, 0.0, 7.0),
    make(Organs, 7.0, 24.2),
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
    scale = float(rest[0]) if len(rest) > 0 else 0.6667
    samples = int(rest[1]) if len(rest) > 1 else 16
    os.makedirs(out, exist_ok=True)
    cur = None
    cam = None
    for f in frames:
        path = os.path.join(out, "f%05d.png" % f)
        if os.path.exists(path):
            continue
        t = f / FPS
        shot = next(s for s in SHOTS if s.t0 <= t < s.t1)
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
