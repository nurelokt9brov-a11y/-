"""'Can you stack books past the edge of a table?' - harmonic book stack, wooden table, Leo reactions.
usage: python3 books.py <outdir> <from_frame> <to_frame> [scale] [samples]
       python3 books.py <outdir> <t1,t2,...> [scale] [samples]
"""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "sleep"))
sys.path.insert(0, os.path.join(HERE, "..", "blink"))
sys.path.insert(0, os.path.join(HERE, "..", "water"))
_argv = sys.argv
sys.argv = ["x"]
import sleep as S
sys.argv = _argv
import leo as L
import bpy
from mathutils import Vector, Matrix
from lib import lerp, clamp, ease, eout, span, keys, Cam, reset, area, mat, C
from water import soft_lights, fast, blinks, throb

FPS = 60
END = 32.95
R = math.radians
merge, rest_arms, idle, text3d, pop = S.merge, S.rest_arms, S.idle, S.text3d, S.pop

BL, BW, BT = 0.24, 0.17, 0.036      # book length (overhang axis x), width, thickness
Z0 = 0.75                           # table top
EDGE = 0.0                          # table edge at x = 0 (table is x < 0)
COLS = ["#c8281a", "#1a3a8a", "#1d7a42", "#e39a0a", "#6a2a9a", "#0f7f86", "#d0501a", "#2a52b8", "#8a1f3a", "#4f7a12"]
NT = 20                             # books in the big tower


# ---------------------------------------------------------------- materials
def wood_mat():
    m = bpy.data.materials.new("wood")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.6, 7.0, 7.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    w = nt.nodes.new("ShaderNodeTexWave")
    w.wave_type = "BANDS"
    w.bands_direction = "X"
    w.inputs["Scale"].default_value = 2.2
    w.inputs["Distortion"].default_value = 7
    w.inputs["Detail"].default_value = 3
    nt.links.new(mp.outputs[0], w.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 40
    nt.links.new(mp.outputs[0], nz.inputs["Vector"])
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "FLOAT"
    mx.inputs["Factor"].default_value = 0.25
    nt.links.new(w.outputs["Fac"], mx.inputs[2])
    nt.links.new(nz.outputs["Fac"], mx.inputs[3])
    rp = nt.nodes.new("ShaderNodeValToRGB")
    rp.color_ramp.elements[0].color = C("#8a5a32")
    rp.color_ramp.elements[1].color = C("#c48a55")
    nt.links.new(mx.outputs[0], rp.inputs[0])
    nt.links.new(rp.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.6
    return m


def pages_mat():
    m = bpy.data.materials.new("pages")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    w = nt.nodes.new("ShaderNodeTexWave")
    w.wave_type = "BANDS"
    w.bands_direction = "Z"
    w.inputs["Scale"].default_value = 260
    w.inputs["Distortion"].default_value = 1.5
    nt.links.new(tc.outputs["Object"], w.inputs["Vector"])
    rp = nt.nodes.new("ShaderNodeValToRGB")
    rp.color_ramp.elements[0].color = C("#d9cfb4")
    rp.color_ramp.elements[1].color = C("#f4eedd")
    nt.links.new(w.outputs["Fac"], rp.inputs[0])
    nt.links.new(rp.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.8
    return m


def emit_mat(name, hexc, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = C(hexc)
    b.inputs["Emission Color"].default_value = C(hexc)
    b.inputs["Emission Strength"].default_value = strength
    return m


def link(o):
    bpy.context.scene.collection.objects.link(o)
    return o


def cube_obj(name, size, loc, m, bevel=0.0, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
    o = bpy.context.object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.location = loc
    if bevel:
        b = o.modifiers.new("bev", "BEVEL")
        b.width = bevel
        b.segments = 3
        b.limit_method = "ANGLE"
    o.data.materials.append(m)
    for p in o.data.polygons:
        p.use_smooth = True
    if parent:
        o.parent = parent
    return o


# ---------------------------------------------------------------- props
def make_table(wood):
    top = cube_obj("tabletop", (1.6, 1.0, 0.045), (-0.8, 0.0, Z0 - 0.0225), wood, bevel=0.006)
    legm = mat("leg", C("#6b4426"), 0.5)
    for x in (-1.5, -0.12):
        for y in (-0.42, 0.42):
            cube_obj("leg", (0.06, 0.06, Z0 - 0.045), (x, y, (Z0 - 0.045) / 2), legm, bevel=0.004)
    return top


class Book:
    def __init__(self, i, col):
        self.root = bpy.data.objects.new("book%d" % i, None)
        link(self.root)
        cov = mat("cover_" + col, C(col), 0.55)
        band = mat("band", C("#e9c46a"), 0.3)
        pg = PAGES
        c = 0.0035
        cube_obj("ctop", (BL, BW, c), (0, 0, BT / 2 - c / 2), cov, 0.0012, self.root)
        cube_obj("cbot", (BL, BW, c), (0, 0, -BT / 2 + c / 2), cov, 0.0012, self.root)
        cube_obj("spine", (BL, c * 1.4, BT), (0, -BW / 2 + c * 0.7, 0), cov, 0.0015, self.root)
        cube_obj("pages", (BL - 0.008, BW - 0.008, BT - 2 * c), (0, 0.001, 0), pg, 0.0, self.root)
        for dx in (-BL * 0.36, BL * 0.36):
            cube_obj("band", (0.008, 0.0012, BT * 0.8), (dx, -BW / 2 - 0.0002, 0), band, 0.0, self.root)
        self.yoff = random.uniform(-0.012, 0.012)
        self.rz = random.uniform(-1.8, 1.8)

    def place(self, right, level, rot_y=0.0, extra=(0, 0, 0)):
        self.root.hide_render = False
        for c in self.root.children:
            c.hide_render = False
        self.root.location = Vector((right - BL / 2, self.yoff, Z0 + BT / 2 + level * BT)) + Vector(extra)
        self.root.rotation_euler = (0, rot_y, R(self.rz))

    def hide(self):
        for c in self.root.children:
            c.hide_render = True


def harmonic(n):
    """right-edge x of each book (top first) in an n-book max-overhang stack"""
    out = []
    for k in range(1, n + 1):
        out.append(sum(BL / (2 * j) for j in range(k, n + 1)))
    return out


# ---------------------------------------------------------------- scene
class Scene:
    def build(self, scale, samples):
        S.scene_setup(scale, samples)
        sc = bpy.context.scene
        fast(sc)
        global PAGES
        PAGES = pages_mat()
        area((0.6, -1.4, 1.6), (0.05, 0, 0.85), 90, 1.2, (1, 0.96, 0.9))
        area((-1.0, -0.6, 1.4), (0.0, 0, 0.85), 45, 1.4, (0.9, 0.95, 1))
        soft_lights()
        random.seed(7)
        self.table = make_table(wood_mat())
        self.books = [Book(i, COLS[i % len(COLS)]) for i in range(NT)]
        self.books[0].rz, self.books[1].rz, self.books[2].rz, self.books[3].rz = 0.6, -0.8, 0.9, -0.5
        for b in self.books[:4]:
            b.yoff *= 0.4
        red = emit_mat("laser", "#ff2a1a", 6.0)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.0016, depth=1.0, location=(0, 0, 0))
        self.laser = bpy.context.object
        self.laser.data.materials.append(red)
        self.laser.visible_shadow = False
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0075, location=(0, 0, 0))
        self.dot = bpy.context.object
        self.dot.data.materials.append(red)
        self.dot.visible_shadow = False
        # overhang brackets + labels
        self.bar = []
        for i in range(3):
            bpy.ops.mesh.primitive_cube_add(size=1)
            o = bpy.context.object
            o.data.materials.append(emit_mat("bar%d" % i, "#ff3b2a", 2.5))
            o.visible_shadow = False
            self.bar.append(o)
        self.labels = {k: text3d(k, (0, 0, 0), 0.04, "#e8231a", emit=0.8, extrude=0.004, name="lbl" + k)
                       for k in ("1/2", "1/4", "1/6", "1/8")}
        for o in self.labels.values():
            o.visible_shadow = False
        # Leo behind the table
        self.h, self.body, self.rig, self.eye = L.make_leo()
        self.rig.location = (-0.66, 0.8, 0)
        self.rig.rotation_euler = (0, 0, R(-12))
        self.leo_objs = [self.rig] + list(self.rig.children_recursive)

    # ------------------------------------------------ helpers
    def hide_all(self):
        for b in self.books:
            b.hide()
        self.laser.hide_render = True
        self.dot.hide_render = True
        for o in self.bar:
            o.hide_render = True
        for o in self.labels.values():
            o.hide_render = True
        self.leo(False)

    def leo(self, on):
        for o in self.leo_objs:
            o.hide_render = not on

    def set_laser(self, k, h=0.34):
        if k <= 0.001:
            return
        self.laser.hide_render = False
        hh = h * k
        self.laser.scale = (1, 1, hh)
        self.laser.location = (EDGE, -BW / 2 - 0.02, Z0 + hh / 2)

    def bracket(self, t, t_in, t_out, x0, x1, z, key, below=False):
        """red measuring bar from x0 to x1 at height z on the front, label above (or below)"""
        k = pop(self.labels[key], t, t_in, t_out)
        if k <= 0.001:
            return
        y = -BW / 2 - 0.022
        w = (x1 - x0) * min(1.0, k)
        b, l, r = self.bar
        for o in self.bar:
            o.hide_render = False
        b.scale = (w, 0.003, 0.003)
        b.location = (x0 + w / 2, y, z)
        for o, x in ((l, x0), (r, x0 + w)):
            o.scale = (0.003, 0.003, 0.022)
            o.location = (x, y, z)
        dz = (-0.05 if key == "1/8" else -0.026) if below else 0.024   # 1/8 sits lower: clear of the tabletop slab
        self.labels[key].location = ((x0 + x1) / 2 + (0.006 if key == "1/8" else 0.0), y, z + dz)

    def leo_pose(self, t, mode):
        h, r, body = self.h, self.rig, self.body
        h.pose(r, **merge(rest_arms(), idle(t, 0.6)))
        if mode == "doubt":     # "most people would say no" - small head shake + skeptical face
            u = span(t, 4.75, 5.75)
            shake = math.sin(u * math.pi * 3) * (1 - u) * 9 if u > 0 else 0.0
            h.pose(r, **merge(rest_arms(), idle(t, 0.5), {"head": (2, 0, shake), "neck01": (0, 0, shake * 0.4)}))
            h.face_all(body, browDown_=0.3, mouthPress_=0.35, mouthRollLower=0.15, mouthLeft=0.25, cheekSquint_=0.15,
                       browOuterUp_=0.2, eyeSquint_=0.2, eyeBlink_=blinks(t, [4.5]))
            return
        if mode == "intrigued":
            w = ease(span(t, 21.2, 21.6))
            h.pose(r, **merge(rest_arms(), idle(t, 0.4), {"head": (4 * w, 0, -3 * w)}))
            h.face_all(body, browInnerUp=0.55 * w, browOuterUp_=0.5 * w, eyeWide_=0.3 * w, mouthPucker=0.2 * w,
                       jawOpen=0.06 * w, mouthSmile_=0.12)
            return
        if mode == "shock":
            w = ease(span(t, 27.45, 27.8))
            h.pose(r, **merge(rest_arms(), idle(t, 0.3), {"head": (-3 * w, 0, 0)}))
            h.face_all(body, browInnerUp=0.8 * w, browOuterUp_=0.8 * w, eyeWide_=0.6 * w, jawOpen=0.28 * w,
                       mouthFunnel=0.2 * w, eyeBlink_=blinks(t, [28.5]))
            return
        if mode == "smile":
            w = ease(span(t, 30.4, 31.0))
            h.pose(r, **merge(rest_arms(), idle(t, 0.6), {"head": (3, 0, -8)}))
            h.face_all(body, mouthSmile_=0.25 + 0.4 * w, cheekSquint_=0.25 * w, browInnerUp=0.35 * (1 - w) + 0.15,
                       eyeWide_=0.2 * (1 - w), jawOpen=0.03, eyeBlink_=blinks(t, [31.8]))
            return

    def face_cam(self, t, cam, dist=0.55, dx=0.0, dz=0.06, fstop=4.0):
        hp = S.K.head_pt(self.rig)
        tgt = hp + Vector((0, -0.08, dz))
        cam.set(tgt + Vector((dx, -dist, 0.0)), tgt, lens=50, fstop=fstop, t=t, shake=0.0015)

    # ------------------------------------------------ book states
    def stack(self, rights, start_level=0):
        """rights: top-first list of right edges, bottom book at level start_level + len-1 ... """
        n = len(rights)
        for i, x in enumerate(rights):
            self.books[i].place(x, start_level + n - 1 - i)

    def tower(self, n):
        for i, x in enumerate(harmonic(n)):
            self.books[i].place(x, n - 1 - i)

    def grow(self, nf):
        """tower growing from 4 to nf books (float): newest book slides in under, everything above lifts + shifts"""
        n = int(nf)
        u = nf - n
        a = harmonic(n)
        if u < 1e-4:
            return self.tower(n)
        b = harmonic(n + 1)
        uu = ease(u)
        lift = ease(clamp(u / 0.35))
        for i in range(n):
            # level n-1-i -> n-i  (lift first), x a[i] -> b[i]
            self.books[i].place(lerp(a[i], b[i], ease(clamp((u - 0.3) / 0.7))), n - 1 - i + lift)
        nb = self.books[n]
        nb.place(lerp(-0.6, b[n], ease(clamp(u / 0.7))), 0)

    # ------------------------------------------------ main timeline
    def frame(self, t, cam):
        self.hide_all()
        A, B, Cb, D = self.books[:4]
        T2 = harmonic(2)
        T3 = harmonic(3)
        T4 = harmonic(4)
        if t < 2.1:   # hook: the big tower, low angle dolly
            self.tower(NT)
            u = span(t, 0, 2.1)
            p = keys(t, [(0, (0.22, -1.55, 0.7)), (2.1, (0.14, -1.3, 0.84))])
            cam.set(p, (0.1, 0, 1.08), lens=35, fstop=9, t=t, shake=0.002)
            return
        if t < 4.3:   # 4-book stack, laser line shows the top book is past the edge
            self.tower(4)
            self.set_laser(ease(span(t, 2.5, 3.1)), 0.32)
            p = keys(t, [(2.1, (0.2, -0.95, 0.92)), (4.3, (0.12, -0.62, 0.9))])
            cam.set(p, (0.08, 0, 0.86), lens=50, fstop=7, t=t, shake=0.0015)
            return
        if t < 5.8:   # Leo doubts
            self.leo(True)
            self.leo_pose(t, "doubt")
            self.face_cam(t, cam, dist=0.62 - 0.05 * span(t, 4.3, 5.8))
            return
        if t < 9.85:  # one book
            if t < 9.2:
                drop = span(t, 5.8, 6.15)
                z = 0.28 * (1 - drop * drop)
                bounce = 0.008 * math.sin(math.pi * span(t, 6.15, 6.32))
                x = keys(t, [(7.3, -0.06), (8.9, BL / 2), (9.2, BL / 2 + 0.004)])
                A.place(x, 0, extra=(0, 0, z + bounce))
                if t > 7.1:
                    self.set_laser(ease(span(t, 7.1, 7.4)), 0.22)
                    self.dot.hide_render = False
                    self.dot.scale = (eout(span(t, 7.2, 7.45)),) * 3
                    self.dot.location = (x - BL / 2, A.root.location.y - BW / 2 - 0.004, Z0 + BT / 2)
                if t < 7.1:
                    cam.set(keys(t, [(5.8, (-0.25, -0.75, 1.15)), (7.1, (-0.18, -0.62, 1.05))]), (-0.07, 0, 0.78),
                            lens=50, fstop=6, t=t, shake=0.0015)
                else:
                    cam.set(keys(t, [(7.1, (0.02, -0.7, 0.86)), (9.2, (0.04, -0.6, 0.85))]), (0.03, 0, 0.78),
                            lens=50, fstop=7, t=t, shake=0.001)
                return
            # tip over the edge and fall
            u = t - 9.2
            th = min(R(85), 9.0 * u * u)
            piv = Vector((EDGE, 0, Z0))
            off = Vector((BL / 2 + 0.004 - BL / 2, A.yoff, BT / 2))
            Ry = Matrix.Rotation(th, 3, "Y")
            c = piv + Ry @ off
            fall = max(0.0, u - 0.28)
            c += Vector((0.35 * fall, 0, -4.9 * fall * fall))
            A.place(0, 0)
            A.root.location = c
            A.root.rotation_euler = (0, th, R(A.rz))
            self.set_laser(1.0, 0.22)
            cam.set((0.16, -0.62, 0.86), (0.06, 0, 0.72), lens=45, fstop=7, t=t, shake=0.003)
            return
        if t < 16.7:  # two books
            if t < 11.45:
                lift = ease(span(t, 10.05, 10.25))
                A.place(-0.02, lift)
                B.place(keys(t, [(10.0, -0.75), (10.7, -0.02)]), 0)
                cam.set(keys(t, [(9.85, (-0.42, -0.72, 1.05)), (11.45, (-0.32, -0.66, 1.0))]), (-0.12, 0, 0.8),
                        lens=45, fstop=6, t=t, shake=0.0015)
                return
            if t < 14.3:
                xa = keys(t, [(11.5, -0.02), (13.3, -0.02 + BL / 2)])
                A.place(xa, 1)
                B.place(-0.02, 0)
                self.bracket(t, 12.75, None, -0.02, -0.02 + BL / 2, Z0 + 2 * BT + 0.012, "1/2")
                cam.set(keys(t, [(11.45, (0.02, -0.72, 0.92)), (14.3, (0.05, -0.62, 0.9))]), (0.05, 0, 0.82),
                        lens=50, fstop=7, t=t, shake=0.0012)
                return
            d = keys(t, [(14.6, 0.0), (16.0, T2[1] + 0.02)])
            A.place(-0.02 + BL / 2 + d, 1)
            B.place(-0.02 + d, 0)
            self.set_laser(ease(span(t, 14.35, 14.6)), 0.2)
            self.bracket(t, 15.6, None, EDGE, -0.02 + d, Z0 - 0.014, "1/4", True)
            cam.set(keys(t, [(14.3, (0.36, -0.62, 0.84)), (16.7, (0.3, -0.55, 0.86))]), (0.08, 0, 0.82),
                    lens=45, fstop=7, t=t, shake=0.0015)
            return
        if t < 23.7:  # three books: C slides in under (right edge at the table edge), then all shift L/6
            lift = ease(span(t, 16.75, 17.0))
            xc = keys(t, [(16.75, -0.7), (17.45, EDGE)])
            d = keys(t, [(17.9, 0.0), (19.3, BL / 6)])
            A.place(T2[0] + d, 1 + lift)
            B.place(T2[1] + d, lift)
            Cb.place(xc + d, 0)
            if t < 17.7:
                cam.set(keys(t, [(16.7, (-0.3, -0.6, 0.88)), (17.7, (-0.24, -0.55, 0.88))]), (-0.06, 0, 0.82),
                        lens=45, fstop=6, t=t, shake=0.0015)
                return
            if t < 19.8:
                self.set_laser(1.0, 0.24)
                self.bracket(t, 18.95, None, EDGE, EDGE + d, Z0 - 0.014, "1/6", True)
                cam.set(keys(t, [(17.7, (0.05, -0.74, 0.9)), (19.8, (0.07, -0.64, 0.9))]), (0.07, 0, 0.84),
                        lens=50, fstop=7, t=t, shake=0.0012)
                return
            if t < 21.2:  # orbit wide
                a = lerp(R(-35), R(-10), ease(span(t, 19.8, 21.2)))
                p = Vector((0.05 + 0.9 * math.sin(a), -0.9 * math.cos(a), 1.0))
                cam.set(p, (0.02, 0, 0.84), lens=40, fstop=8, t=t, shake=0.0015)
                return
            if t < 22.0:
                self.leo(True)
                self.leo_pose(t, "intrigued")
                self.face_cam(t, cam, dist=0.58, dx=0.04)
                return
            # low angle looks along the edge: the laser would float off the table here, so keep it hidden
            cam.set(keys(t, [(22.0, (0.42, -0.5, 0.74)), (23.7, (0.36, -0.42, 0.76))]), (0.08, 0, 0.86),
                    lens=35, fstop=7, t=t, shake=0.0015)
            return
        if t < 28.9:  # four books: D slides in under, then all shift L/8
            if t < 25.0:
                lift = ease(span(t, 23.75, 23.95))
                xd = keys(t, [(23.75, -0.6), (24.25, EDGE)])
                d = keys(t, [(24.3, 0.0), (24.95, BL / 8)])
                for i, bk in enumerate((A, B, Cb)):
                    bk.place(T3[i] + d, 2 - i + lift)
                D.place(xd + d, 0)
                self.set_laser(1.0, 0.28)
                if t >= 24.3:
                    self.bracket(t, 24.5, None, EDGE, EDGE + d, Z0 - 0.014, "1/8", True)
                cam.set(keys(t, [(23.7, (0.1, -0.85, 0.95)), (25.0, (0.1, -0.78, 0.95))]), (0.08, 0, 0.86),
                        lens=45, fstop=8, t=t, shake=0.0012)
                return
            self.tower(4)
            if t < 27.4:  # hero: camera slides under the floating top book
                self.set_laser(1.0, 0.32)
                p = keys(t, [(25.0, (0.06, -0.62, 0.9)), (27.4, (0.02, -0.42, 0.87))])
                cam.set(p, keys(t, [(25.0, (0.06, 0, 0.84)), (27.4, (0.015, 0, 0.865))]), lens=50, fstop=8, t=t, shake=0.0008)
                return
            self.leo(True)
            self.leo_pose(t, "shock")
            self.face_cam(t, cam, dist=0.6 - 0.08 * ease(span(t, 27.4, 28.9)), dx=-0.03)
            return
        # 28.9 - END: tower grows, pull back to Leo + tower
        nf = 4 + 16 * ease(span(t, 29.0, 31.2))
        self.grow(min(nf, NT - 1e-6) if nf < NT else NT)
        if nf >= NT:
            self.tower(NT)
        self.leo(True)
        self.leo_pose(t, "smile")
        p = keys(t, [(28.9, (0.08, -1.8, 1.0)), (31.5, (-0.05, -2.35, 1.0)), (32.95, (-0.08, -2.45, 1.0))])
        cam.set(p, keys(t, [(28.9, (-0.13, 0, 0.93)), (31.5, (-0.13, 0, 0.86))]), lens=35, fstop=10, t=t, shake=0.0015)


SC = Scene()


def main():
    out = sys.argv[1]
    if "," in sys.argv[2] or "." in sys.argv[2]:
        frames = sorted(int(round(float(x) * FPS)) for x in sys.argv[2].split(","))
        rest = sys.argv[3:]
    else:
        frames = range(int(sys.argv[2]), int(sys.argv[3]))
        rest = sys.argv[4:]
    scale = float(rest[0]) if len(rest) > 0 else 1.0
    samples = int(rest[1]) if len(rest) > 1 else 16
    os.makedirs(out, exist_ok=True)
    import time
    built = False
    cam = None
    for f in frames:
        path = os.path.join(out, "f%05d.png" % f)
        if os.path.exists(path):
            continue
        t = f / FPS
        if t > END:
            continue
        if not built:
            reset()
            cam = Cam()
            SC.build(scale, samples)
            built = True
        t0 = time.time()
        SC.frame(t, cam)
        t1 = time.time()
        bpy.context.scene.render.filepath = path
        bpy.ops.render.render(write_still=True)
        print("TIMING frame %d setup %.1fs render %.1fs" % (f, t1 - t0, time.time() - t1), flush=True)


if __name__ == "__main__":
    main()
