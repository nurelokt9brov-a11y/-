"""'What happens when a bee stings you' - Zack-D-style 3D short (own scenes and text).
usage: python3 shots.py <outdir> <from_frame> <to_frame> [scale] [samples]
Renders RGBA frames at 24 fps (transparent film); the assembler puts them on #9AD7F8.
"""
import sys, os, math, random
import numpy as np
import bpy, bmesh
from mathutils import Vector, Matrix

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lie"))
from lib import (lerp, clamp, ease, eout, span, keys, C, mat, assign, sphere, cyl, unit_tube, set_tube,
                 parent, empty, reset, sun, area, Cam, render_setup, _MATS)

FPS = 24
END = 28.1
R = math.radians


# ---------------- materials ----------------
def bump(m, scale=40.0, strength=0.15, kind="noise"):
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tx = nt.nodes.new("ShaderNodeTexNoise" if kind == "noise" else "ShaderNodeTexVoronoi")
    tx.inputs["Scale"].default_value = scale
    bn = nt.nodes.new("ShaderNodeBump")
    bn.inputs["Strength"].default_value = strength
    nt.links.new(tx.outputs["Distance" if kind != "noise" else "Fac"], bn.inputs["Height"])
    nt.links.new(bn.outputs["Normal"], b.inputs["Normal"])
    return m


def stripe_mat(name, c1, c2, freq, axis=0, thr=0.25):
    if (name,) in _MATS:
        return _MATS[(name,)]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sx = nt.nodes.new("ShaderNodeSeparateXYZ")
    mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = freq
    si = nt.nodes.new("ShaderNodeMath"); si.operation = "SINE"
    gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = thr
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
    nt.links.new(tc.outputs["Object"], sx.inputs[0])
    nt.links.new(sx.outputs[axis], mu.inputs[0])
    nt.links.new(mu.outputs[0], si.inputs[0])
    nt.links.new(si.outputs[0], gt.inputs[0])
    nt.links.new(gt.outputs[0], mx.inputs["Factor"])
    mx.inputs[6].default_value = c1
    mx.inputs[7].default_value = c2
    nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.7
    b.inputs["Sheen Weight"].default_value = 0.8
    _MATS[(name,)] = m
    return m


def glass_mat(name, color, alpha):
    m = mat(name, color, 0.15)
    m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = alpha
    return m


SKIN = "#e8976a"


def setup(scale, samples):
    render_setup(scale, samples)
    sc = bpy.context.scene
    sc.render.use_freestyle = False
    sc.render.film_transparent = True
    sc.render.image_settings.color_mode = "RGBA"
    sc.view_settings.look = "AgX - Punchy"
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.42, 0.68, 0.95, 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.75
    sun((-2, -3, 5), 3.6, (1.0, 0.95, 0.88), 6)
    area((2.5, -3, 2.5), (0, 0, 0), 260, 4, (0.9, 0.95, 1.0))


def upd():
    bpy.context.view_layer.update()


# ---------------- bee ----------------
class Bee:
    HIPS = (0.022, 0.0, -0.022)

    def __init__(self, n="bee"):
        self.root = empty(n)
        fuzz = mat("bee_fuzz", C("#d98a10"), 0.85, sheen=1.0)
        dark = mat("bee_dark", C("#2a1a10"), 0.45, sheen=0.4)
        eye = mat("bee_eye", C("#0b0808"), 0.1)
        wing = glass_mat("bee_wing", C("#e8f4ff"), 0.32)
        amber = mat("bee_sac", C("#e9b44c"), 0.25, emit=0.08)
        strand = mat("bee_strand", C("#e8a07a"), 0.4)
        stripes = stripe_mat("bee_stripes", C("#f2b01a"), C("#22150c"), 2 * math.pi / 0.042, 0, 0.1)
        own = lambda o: (parent(o, self.root), o)[1]

        th = assign(sphere(n + "_th", 1, (0, 0, 0), (0.047, 0.042, 0.042)), fuzz); own(th)
        hd = assign(sphere(n + "_hd", 1, (0.066, 0, 0.004), (0.028, 0.034, 0.036)), dark); own(hd)
        for s in (1, -1):
            e = assign(sphere(n + "_eye", 1, (0.072, s * 0.024, 0.01), (0.017, 0.012, 0.026)), eye); own(e)
            a1 = assign(unit_tube(n + "_an", 0.0028, 8), dark); set_tube(a1, (0.088, s * 0.01, 0.025), (0.108, s * 0.022, 0.07)); own(a1)
            a2 = assign(unit_tube(n + "_an2", 0.0026, 8), dark); set_tube(a2, (0.108, s * 0.022, 0.07), (0.135, s * 0.03, 0.06)); own(a2)
        self.abp = empty(n + "_abp", (-0.035, 0, 0)); own(self.abp)
        ab = assign(sphere(n + "_ab", 1, (-0.105, 0, -0.008), (0.075, 0.047, 0.045)), stripes)
        parent(ab, self.abp)
        self.ab = ab
        self.abtip = empty(n + "_abtip", (-0.178, 0, -0.008)); parent(self.abtip, self.abp)
        self.sg = empty(n + "_sg", (-0.176, 0, -0.008)); parent(self.sg, self.abp)
        bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.0065, radius2=0, depth=0.05,
                                        location=(-0.176 - 0.025, 0, -0.008), rotation=(0, -math.pi / 2, 0))
        st = assign(bpy.context.object, dark); st.name = n + "_sting"; parent(st, self.sg)
        self.tip = empty(n + "_tip", (-0.226, 0, -0.008)); parent(self.tip, self.sg)
        self.sac = assign(sphere(n + "_sac", 0.017, (-0.168, 0, -0.002)), amber); parent(self.sac, self.sg)
        self.sac.hide_render = True
        self.sting_objs = [st]
        self.wound = assign(sphere(n + "_wound", 0.012, (-0.176, 0, -0.008)), mat("bee_wound", C("#5a1e14"), 0.4))
        parent(self.wound, self.abp)
        self.wound.hide_render = True
        self.strand = assign(unit_tube(n + "_strand", 0.0065, 10), strand)
        self.strand.hide_render = True
        self.wpiv = []
        for s in (1, -1):
            for (cx, cy, sx, sy, z) in ((-0.045, 0.045, 0.068, 0.025, 0.044), (-0.035, 0.032, 0.048, 0.018, 0.041)):
                p = empty(n + "_wp", (0.0, s * 0.018, 0.036)); own(p)
                w = assign(sphere(n + "_w", 1, (cx, s * cy, z), (sx, sy, 0.0018)), wing)
                w.rotation_euler = (0, 0, s * -0.45)
                parent(w, p)
                self.wpiv.append((p, s))
        self.legs = []
        for hx in self.HIPS:
            for s in (1, -1):
                a = assign(unit_tube(n + "_leg", 0.0034, 8), dark)
                b = assign(unit_tube(n + "_leg", 0.003, 8), dark)
                self.legs.append((hx, s, a, b))
        self.parts = [o for o in bpy.data.objects if o.name.startswith(n + "_") or o.name == n]

    def hide(self, h=True):
        for o in self.parts:
            if o.type == "MESH" and o not in (self.sac, self.wound, self.strand):
                if o.parent is self.sg and getattr(self, "detached", False):
                    continue
                o.hide_render = h
        if h:
            self.wound.hide_render = True
            self.strand.hide_render = True
        for (_, _, a, b) in self.legs:
            a.hide_render = h
            b.hide_render = h

    def pose(self, t, loc, yaw=0.0, pitch=0.0, roll=0.0, bend=0.0, flap=False, legs="stand", twitch=0.0):
        r = self.root
        r.location = loc
        r.rotation_euler = (roll, pitch, yaw)
        self.abp.rotation_euler = (0, -R(bend), 0)
        for (p, s) in self.wpiv:
            if flap:
                ang = R(35 + 40 * math.sin(t * 53.0 + (0.6 if s > 0 else 0)))
                p.rotation_euler = (s * ang, 0, s * R(25))
            else:
                p.rotation_euler = (s * R(4), 0, 0)
        upd()
        M = r.matrix_world
        for i, (hx, s, a, b) in enumerate(self.legs):
            k = self.HIPS.index(hx)
            hip = Vector((hx, s * 0.026, -0.028))
            if legs == "stand":
                dx = (0.04, 0.0, -0.045)[k]
                foot = Vector((hx + dx, s * 0.075, -0.072))
                knee = Vector((hx + dx * 0.5, s * 0.07, -0.03))
            elif legs == "fly":
                foot = Vector((hx - 0.035, s * 0.04, -0.085))
                knee = Vector((hx - 0.005, s * 0.05, -0.05))
            else:  # dead: curled in
                w = twitch * math.sin(t * 31 + i * 1.7)
                foot = Vector((hx + 0.01 * w, s * (0.025 + 0.012 * w), -0.068))
                knee = Vector((hx, s * 0.055, -0.048 + 0.008 * w))
            set_tube(a, M @ hip, M @ knee)
            set_tube(b, M @ knee, M @ foot)

    def detach(self):
        """leave the stinger (and sac) where it is in world space"""
        upd()
        Mw = self.sg.matrix_world.copy()
        self.sg.parent = None
        self.sg.matrix_world = Mw
        self.detached = True
        self.M0 = Mw


# ---------------- stinger (big, for macro and section) ----------------
def stinger(name, L, Rr, nb=7, sac_r=0.0):
    root = empty(name)
    dark = mat("st_dark", C("#2c1b10"), 0.28)
    bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=0, radius2=Rr, depth=L, location=(0, 0, -L / 2))
    sh = assign(bpy.context.object, dark); sh.name = name + "_shaft"; parent(sh, root)
    for i in range(nb):
        z = -L * (0.2 + 0.72 * i / max(1, nb - 1))
        ri = Rr * (1 + z / L)
        for s in (1, -1):
            hb = ri * 0.55 + 0.004
            bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=hb, radius2=0, depth=hb * 3.2,
                                            location=(s * ri * 0.95, 0, z + hb * 0.9), rotation=(0, s * R(38), 0))
            b = assign(bpy.context.object, dark); b.name = name + "_barb"; parent(b, root)
    sac = None
    if sac_r:
        sac = assign(sphere(name + "_sac", sac_r, (0, 0, sac_r * 0.75)), mat("st_sac", C("#e9b44c"), 0.22, emit=0.1))
        bump(sac.data.materials[0], 6, 0.3)
        parent(sac, root)
    return root, sac


# ---------------- skin section ----------------
def layer_box(name, x0, x1, y0, y1, z0, z1, m, cuts=28):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = Vector((lerp(x0, x1, v.co.x + 0.5), lerp(y0, y1, v.co.y + 0.5), lerp(z0, z1, v.co.z + 0.5)))
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cuts, use_grid_fill=True)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    assign(o, m, smooth=False)
    return o


class Section:
    def __init__(self):
        epi = bump(mat("epi", C("#eea27a"), 0.55, sheen=0.3), 30, 0.25)
        der = bump(mat("der", C("#ec8a82"), 0.6), 14, 0.35)
        fat = bump(mat("fat", C("#f5cf63"), 0.45), 9, 0.6, "vor")
        self.layers = [layer_box("L_epi", -2.2, 2.2, -0.5, 0.6, -0.12, 0.0, epi),
                       layer_box("L_der", -2.2, 2.2, -0.5, 0.6, -0.72, -0.12, der),
                       layer_box("L_fat", -2.2, 2.2, -0.5, 0.6, -1.25, -0.72, fat)]
        self.base = []
        for o in self.layers:
            a = np.zeros(len(o.data.vertices) * 3)
            o.data.vertices.foreach_get("co", a)
            self.base.append(a.reshape(-1, 3))
        vm = mat("vessel", C("#b8141e"), 0.3)
        self.vessels = []
        for (z, r) in ((-0.36, 0.045), (-0.58, 0.06)):
            v = assign(unit_tube("vesX", r, 24), vm)
            set_tube(v, (-2.2, -0.5, z), (2.2, -0.5, z))
            self.vessels.append(v)
        for (x, z) in ((-1.25, -0.3), (1.2, -0.48), (-0.75, -0.62), (0.75, -0.25)):
            v = assign(unit_tube("vesY", 0.05, 24), vm)
            set_tube(v, (x, -0.53, z), (x, 0.6, z))
            self.vessels.append(v)
        self.vbase = [tuple(v.scale) for v in self.vessels]

    def deform(self, x0, amp, sigma):
        for o, b in zip(self.layers, self.base):
            c = b.copy()
            g = np.exp(-((c[:, 0] - x0) ** 2 + (c[:, 1] + 0.3) ** 2 * 0.3) / sigma ** 2) * np.exp(c[:, 2] / 0.7)
            c[:, 2] += amp * g
            o.data.vertices.foreach_set("co", c.ravel())
            o.data.update()

    def surf(self, x, x0, amp, sigma):
        return amp * math.exp(-((x - x0) ** 2 + 0.03) / sigma ** 2)

    def swell(self, k):
        for v, s in zip(self.vessels, self.vbase):
            v.scale = (s[0] * k, s[1] * k, s[2])


# ---------------- arm ----------------
ARM_TOP = 0.255


def arm():
    bpy.ops.mesh.primitive_cylinder_add(radius=0.3, depth=6, vertices=72, location=(0, 0, 0), rotation=(0, math.pi / 2, 0))
    o = bpy.context.object
    o.name = "arm"
    o.scale = (1, 1, 1)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    for v in o.data.vertices:
        v.co.z *= 0.85
        k = 1 + 0.04 * math.sin(v.co.x * 1.3)
        v.co.y *= k
        v.co.z *= k
    m = bump(mat("armskin", C(SKIN), 0.5, sheen=0.35), 90, 0.06)
    assign(o, m)
    return o


def bee_sting_pose(bee, t=0.0, bend=None):
    loc = Vector((0.08, 0, ARM_TOP + 0.071))
    if bend is None:
        lo, hi = 0.0, 70.0
        for _ in range(22):
            mid = (lo + hi) / 2
            bee.pose(t, loc, 0, -R(8), 0, mid)
            upd()
            if bee.tip.matrix_world.translation.z > ARM_TOP - 0.012:
                lo = mid
            else:
                hi = mid
        bend = hi
    bee.pose(t, loc, 0, -R(8), 0, bend)
    return bend


# ---------------- shots ----------------
class Shot:
    t0 = t1 = 0
    def build(self): ...
    def frame(self, t, cam): ...


def bez(p0, p1, p2, p3, u):
    p0, p1, p2, p3 = map(Vector, (p0, p1, p2, p3))
    a = 1 - u
    return a ** 3 * p0 + 3 * a * a * u * p1 + 3 * a * u * u * p2 + u ** 3 * p3


class ArmShot(Shot):
    """A 0-4.2 landing+sting, F 17.3-19.2 red bump, G 19.2-23.9 tear-off"""
    def build(self):
        arm()
        self.bee = Bee()
        self.bend = bee_sting_pose(self.bee)
        self.bee.detach() if self.mode != "A" else None
        bm1 = mat("bump_red", C("#e3685a"), 0.45, sheen=0.2)
        bm2 = mat("bump_core", C("#f4c4aa"), 0.4, sheen=0.3)
        sp = self.bee.tip.matrix_world.translation.copy() if self.mode != "A" else Vector((0, 0, 0))
        self.sp = sp
        self.b1 = assign(sphere("bump1", 1, (sp.x, 0, ARM_TOP - 0.04), (0.17, 0.14, 0.05)), bm1)
        self.b2 = assign(sphere("bump2", 1, (sp.x, 0, ARM_TOP - 0.03), (0.075, 0.065, 0.04)), bm2)
        self.puff = [assign(sphere("puff", 0.006), mat("puffm", C("#f2d9a0"), 0.6)) for _ in range(8)]
        rnd = random.Random(4)
        self.pdir = [Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 0.3), rnd.uniform(-0.2, 1))).normalized() for _ in self.puff]
        for o in self.puff + [self.b1, self.b2]:
            o.hide_render = True

    def frame(self, t, cam):
        b = self.bee
        if self.mode == "A":
            if t < 1.9:
                u = eout(t / 1.9)
                p = bez((-1.15, -0.4, 1.0), (-0.55, -0.55, 0.35), (-0.1, 0.15, 0.7), (0.08, 0, ARM_TOP + 0.071), u)
                p.z += 0.03 * math.sin(t * 9) * (1 - u)
                d = bez((-1.15, -0.4, 1.0), (-0.55, -0.55, 0.35), (-0.1, 0.15, 0.7), (0.08, 0, ARM_TOP + 0.071), min(1, u + 0.02)) - p
                yaw = math.atan2(d.y, d.x) * (1 - span(t, 1.3, 1.9)) if d.length > 1e-5 else 0
                b.pose(t, p, yaw, -R(8) * span(t, 1.3, 1.9), 0, 0, flap=t < 1.95, legs="fly" if t < 1.6 else "stand")
            else:
                bend = self.bend * eout(span(t, 2.55, 2.95))
                bend += 3 * math.sin(t * 40) * span(t, 2.95, 3.0) * (1 - span(t, 3.0, 3.6))
                b.pose(t, Vector((0.08, 0, ARM_TOP + 0.071)), 0, -R(8), 0, bend, flap=False, legs="stand")
            if t < 2.92:
                cam.set(keys(t, [(0, (0.0, -1.9, 0.8)), (1.9, (0.1, -1.25, 0.5))]),
                        keys(t, [(0, (-0.3, 0, 0.45)), (1.9, (0.0, 0, 0.33))]), lens=40, fstop=4, t=t)
            else:
                u = eout(span(t, 2.92, 3.25))
                pos = Vector((0.1, -1.25, 0.5)).lerp(Vector((0.06, -1.0, 0.44)), u)
                tg = Vector((0.0, 0, 0.33)).lerp(Vector((0.06, 0, 0.33)), u)
                pos += Vector((0.02, 0.03, 0.0)) * (t - 3.25) * (t > 3.25)
                cam.set(pos, tg, lens=50, fstop=3.2, t=t, shake=0.01 * (1 - span(t, 2.92, 3.4)) + 0.002)
            return
        sp = self.sp
        if self.mode == "F":
            b.hide(True)
            for o in (self.b1, self.b2):
                o.hide_render = False
            g = eout(span(t, 17.3, 18.7))
            self.b1.scale = (0.3 + 0.7 * g,) * 3
            self.b2.scale = (0.3 + 0.7 * g, 0.3 + 0.7 * g, 0.2 + 0.8 * g)
            b.sac.hide_render = False
            pulse = 1 + 0.15 * math.sin(t * 2 * math.pi * 2.4)
            b.sac.scale = (pulse,) * 3
            cam.set(keys(t, [(17.3, (0.15, -0.8, 0.5)), (19.2, (0.1, -0.62, 0.42))]), (sp.x, 0, ARM_TOP + 0.03),
                    lens=50, fstop=3.5, t=t)
            return
        # G: tear-off
        b.hide(False)
        loc = Vector((0.08, 0, ARM_TOP + 0.071))
        yaw = -R(22) * span(t, 19.3, 19.8) * (1 - span(t, 20.2, 20.6))
        lift = 0.03 * eout(span(t, 20.3, 21.4))
        pull = eout(span(t, 21.4, 22.9))
        fly = span(t, 22.9, 23.9)
        pos = loc + Vector((0.0, 0, lift)) + Vector((0.12, -0.02, 0.17)) * pull + Vector((0.6, -0.1, 0.9)) * ease(fly)
        pos.z += 0.012 * math.sin(t * 23) * (t > 20.3)
        bend = self.bend * (1 - span(t, 22.9, 23.3))
        b.pose(t, pos, yaw, -R(8) - R(15) * pull, 0, bend, flap=t > 20.3, legs="stand" if t < 20.5 else "fly")
        upd()
        torn = t >= 22.9
        b.sac.hide_render = not torn
        b.wound.hide_render = not torn
        if torn:
            b.sac.scale = (1 + 0.15 * math.sin(t * 2 * math.pi * 2.4),) * 3
        a = b.abtip.matrix_world.translation
        c = b.M0.translation
        b.strand.hide_render = not (20.4 < t < 22.9)
        if not b.strand.hide_render:
            set_tube(b.strand, c, a)
            th = 1 - 0.6 * pull
            b.strand.scale = (th, th, b.strand.scale.z)
        for o, d in zip(self.puff, self.pdir):
            k = span(t, 22.9, 23.4)
            o.hide_render = not (0 < k < 1)
            o.location = c.lerp(a, 0.5) + d * 0.06 * eout(k)
            o.scale = (1.5 * (1 - k) + 0.01,) * 3
        cam_t = Vector((0.02, 0, ARM_TOP + 0.08)).lerp(Vector((0.1, 0, ARM_TOP + 0.18)), ease(span(t, 21.4, 23.0)))
        cam.set(keys(t, [(19.2, (0.15, -1.25, 0.55)), (21.4, (0.1, -1.05, 0.5)), (23.0, (0.15, -1.3, 0.7))]), cam_t,
                lens=45, fstop=4, t=t)


class StingerShot(Shot):
    def build(self):
        self.root, sac = stinger("big", 2.0, 0.15, 8, 0.26)
        self.root.location = (-0.85, 0, 0.45)
        self.root.rotation_euler = (0, -R(68), 0)

    def frame(self, t, cam):
        self.root.rotation_euler = (R(12) * math.sin(t * 0.8), -R(68), 0)
        u = span(t, 6.6, 7.3)
        pos = keys(t, [(4.2, (-0.35, -3.0, 0.5)), (6.6, (0.0, -2.7, 0.3)), (7.3, (0.45, -1.3, 0.0)), (8.0, (0.5, -1.15, -0.03))])
        tg = keys(t, [(4.2, (-0.25, 0, 0.6)), (6.6, (0.1, 0, 0.4)), (7.3, (0.45, 0, 0.12)), (8.0, (0.48, 0, 0.1))])
        cam.set(pos, tg, lens=40 + 10 * u, fstop=3.2, t=t)


class SectionShot(Shot):
    X0 = 0.0
    TILT = -R(12)
    LBELOW = 0.62
    LTOT = 0.9

    def build(self):
        self.sec = Section()
        self.st, self.sac = stinger("sst", self.LTOT, 0.05, 6, 0.13)
        self.sac.hide_render = True
        self.base_pt = Vector((self.X0, -0.52, 0)) + Matrix.Rotation(self.TILT, 3, "Y") @ Vector((0, 0, self.LTOT - self.LBELOW))
        self.st.location = self.base_pt
        self.st.rotation_euler = (0, self.TILT, 0)
        upd()
        self.tip = self.st.matrix_world @ Vector((0, 0, -self.LTOT))
        ab = assign(sphere("bigab", 1, (0, 0, 0), (0.42, 0.42, 0.85)),
                    stripe_mat("bigstripes", C("#f2b01a"), C("#22150c"), 2 * math.pi / 0.42, 2, 0.1))
        ab.location = self.base_pt + Matrix.Rotation(self.TILT, 3, "Y") @ Vector((0, 0, 0.8))
        ab.rotation_euler = (0, self.TILT, 0)
        self.ab = ab
        self.ab0 = ab.location.copy()
        vm = mat("venom", C("#cdf43c"), 0.3, emit=0.7)
        rnd = random.Random(7)
        self.venom = []
        for i in range(40):
            o = assign(sphere("venom", 1, seg=16, rings=8), vm)
            ang = rnd.uniform(-math.pi, math.pi)
            d = Vector((math.cos(ang) * 1.3, 0, math.sin(ang) * 0.75))
            self.venom.append((o, 11.5 + i * 0.075, d, rnd.uniform(0.25, 0.7), rnd.uniform(0.04, 0.075)))
        rc = mat("rbc", C("#d3232b"), 0.35)
        self.cells = []
        vpos = [(-1.25, -0.3), (1.2, -0.48), (-0.75, -0.62), (0.75, -0.25), (-1.6, -0.36), (1.7, -0.58)]
        for i in range(26):
            o = assign(sphere("rbc", 1, seg=16, rings=8, scale=(0.035, 0.035, 0.014)), rc)
            x, z = vpos[i % len(vpos)]
            self.cells.append((o, 15.3 + rnd.uniform(0, 1.2), Vector((x + rnd.uniform(-0.1, 0.1), -0.53, z)),
                               Vector((self.tip.x + rnd.uniform(-0.6, 0.6), -0.53, self.tip.z + rnd.uniform(-0.1, 0.45))),
                               Vector((rnd.random(), rnd.random(), rnd.random()))))

    def frame(self, t, cam):
        pull = 0.0
        for (a, b) in ((8.85, 9.35), (9.45, 9.95), (10.0, 10.45)):
            k = span(t, a, b)
            pull = max(pull, math.sin(math.pi * k) ** 0.7 * 0.2)
        bumpamp = 0.24 * eout(span(t, 15.3, 17.0))
        amp = pull * 0.85 + bumpamp
        sig = 0.32 if t < 10.5 else 0.75
        self.sec.deform(self.X0, amp, sig)
        rise = pull * 0.95 + self.sec.surf(self.base_pt.x, self.X0, bumpamp, 0.75)
        self.st.location = self.base_pt + Vector((0, 0, rise))
        self.ab.hide_render = t >= 10.5
        self.ab.location = self.ab0 + Vector((0, 0, rise))
        self.sac.hide_render = t < 10.5
        p = 1 + 0.16 * math.sin(t * 2 * math.pi * 2.4) * (t > 10.9)
        self.sac.scale = (p, p, p)
        tip = self.tip + Vector((0, 0, rise))
        for (o, tb, d, dist, r) in self.venom:
            k = (t - tb) / 1.6
            o.hide_render = k <= 0
            if k > 0:
                e = eout(min(1, k))
                o.location = tip + d * dist * e + Vector((0, -0.01, 0))
                o.location.z = clamp(o.location.z, -0.68, -0.15)
                o.scale = (r * (0.3 + 0.7 * e),) * 3
        self.sec.swell(1 + 0.75 * eout(span(t, 15.2, 16.4)))
        for (o, tb, a, b, rot) in self.cells:
            k = span(t, tb, tb + 1.4)
            o.hide_render = k <= 0
            o.location = a.lerp(b, eout(k))
            o.rotation_euler = (rot.x * 6 + t * 2, rot.y * 6, rot.z * 6)
        if t < 10.5:
            cam.set(keys(t, [(8.0, (0.35, -3.1, 0.6)), (10.5, (0.3, -2.8, 0.5))]), (0.0, 0, 0.05), lens=35, fstop=5.6, t=t)
        elif t < 15.1:
            cam.set(keys(t, [(10.5, (0.45, -2.4, 0.15)), (15.1, (0.35, -2.0, 0.0))]), (0.08, 0, -0.3), lens=35, fstop=5.6, t=t)
        else:
            cam.set(keys(t, [(15.1, (-0.4, -2.9, 0.5)), (17.3, (-0.3, -2.6, 0.4))]), (0.05, 0, -0.2), lens=35, fstop=5.6, t=t)


class FallShot(Shot):
    def build(self):
        bpy.ops.mesh.primitive_plane_add(size=8, location=(0, 0, 0))
        g = bpy.context.object
        g.is_shadow_catcher = True
        self.bee = Bee()
        for o in self.bee.sting_objs:
            o.hide_render = True
        self.bee.wound.hide_render = False

    def frame(self, t, cam):
        land = 25.0
        if t < land:
            u = span(t, 23.9, land)
            pos = Vector((-0.25 + 0.25 * u + 0.05 * math.sin(t * 7), 0.05 * math.cos(t * 6), lerp(0.95, 0.047, u ** 1.6)))
            roll = math.pi * ease(span(t, 24.3, land))
            self.bee.pose(t, pos, R(30) * math.sin(t * 3), R(10) * math.sin(t * 5), roll, 0,
                          flap=t < 24.6, legs="fly")
        else:
            bounce = 0.03 * abs(math.sin((t - land) * 9)) * math.exp(-(t - land) * 6)
            tw = 1 - span(t, 25.0, 26.8)
            self.bee.pose(t, Vector((0, 0, 0.047 + bounce)), 0, R(4) * tw * math.sin(t * 13), math.pi, 0,
                          flap=False, legs="dead", twitch=tw)
        bz = self.bee.root.location.z
        cam.set(keys(t, [(23.9, (0.0, -1.3, 0.75)), (25.0, (0.04, -1.0, 0.3)), (END, (0.02, -0.62, 0.2))]),
                (self.bee.root.location.x * (1 - span(t, 25, 26)), 0, max(0.05, bz)), lens=50, fstop=2.8, t=t)


def make(cls, t0, t1, **kw):
    s = cls()
    s.t0, s.t1 = t0, t1
    for k, v in kw.items():
        setattr(s, k, v)
    return s


SHOTS = [
    make(ArmShot, 0.0, 4.2, mode="A"),
    make(StingerShot, 4.2, 8.0),
    make(SectionShot, 8.0, 17.3),
    make(ArmShot, 17.3, 19.2, mode="F"),
    make(ArmShot, 19.2, 23.9, mode="G"),
    make(FallShot, 23.9, END),
]


def main():
    out = sys.argv[1]
    if "," in sys.argv[2] or "." in sys.argv[2]:
        frames = [int(round(float(x) * FPS)) for x in sys.argv[2].split(",")]
        a = None
    else:
        frames = range(int(sys.argv[2]), int(sys.argv[3]))
        a = 0
    rest = sys.argv[3:] if a is None else sys.argv[4:]
    scale = float(rest[0]) if len(rest) > 0 else 0.6667
    samples = int(rest[1]) if len(rest) > 1 else 16
    os.makedirs(out, exist_ok=True)
    cur = None
    cam = None
    a = 0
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
