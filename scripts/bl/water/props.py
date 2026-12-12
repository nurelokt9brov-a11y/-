"""Props for 'What if you stopped drinking water for 7 days?':
a giant 2 L bottle, a glass of water, a blood vessel with red cells / toxins, and a floating set of organs."""
import math, random
import bpy, bmesh
from mathutils import Vector, Matrix

R = math.radians


# ------------------------------------------------------------------ small helpers
def new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, m.node_tree, m.node_tree.nodes["Principled BSDF"]


def plain(name, col, rough=0.4, coat=0.0, emit=0.0):
    m, nt, b = new_mat(name)
    b.inputs["Base Color"].default_value = col
    b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = coat
    if emit:
        b.inputs["Emission Color"].default_value = col
        b.inputs["Emission Strength"].default_value = emit
    return m, b


def clear_glass(name, tint=(1, 1, 1, 1), rough=0.03, ior=1.45, emit=None, opacity=0.0, base=(1, 1, 1, 1)):
    """cheap glass: transparent + fresnel gloss (+ optional milky body) - no refraction, renders fast"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    outn = nt.nodes["Material Output"]
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = tint
    body = tr.outputs[0]
    if opacity > 0:
        df = nt.nodes.new("ShaderNodeBsdfPrincipled")
        df.inputs["Base Color"].default_value = base
        df.inputs["Roughness"].default_value = 0.3
        mo = nt.nodes.new("ShaderNodeMixShader")
        mo.inputs[0].default_value = opacity
        nt.links.new(tr.outputs[0], mo.inputs[1])
        nt.links.new(df.outputs[0], mo.inputs[2])
        body = mo.outputs[0]
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Roughness"].default_value = rough
    fr = nt.nodes.new("ShaderNodeFresnel")
    fr.inputs["IOR"].default_value = ior
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(fr.outputs[0], mx.inputs[0])
    nt.links.new(body, mx.inputs[1])
    nt.links.new(gl.outputs[0], mx.inputs[2])
    out = mx.outputs[0]
    if emit:
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = emit[0]
        em.inputs["Strength"].default_value = emit[1]
        ad = nt.nodes.new("ShaderNodeAddShader")
        nt.links.new(out, ad.inputs[0])
        nt.links.new(em.outputs[0], ad.inputs[1])
        out = ad.outputs[0]
    nt.links.new(out, outn.inputs["Surface"])
    return m


def water_mat(name="water"):
    """deep blue, glossy, partly see-through water (reads well on the light-blue background)"""
    return clear_glass(name, tint=(0.55, 0.8, 1.0, 1), rough=0.02, ior=1.33, opacity=0.55, base=(0.05, 0.38, 0.9, 1),
                       emit=((0.1, 0.45, 1.0, 1), 0.25))


def link(o):
    bpy.context.scene.collection.objects.link(o)
    return o


def mesh_obj(name, verts, faces, mat=None, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    o = link(bpy.data.objects.new(name, me))
    if mat:
        me.materials.append(mat)
    return o


def lathe(prof, n=64, cap_bottom=True, cap_top=False):
    """profile [(r, z), ...] bottom->top revolved about Z -> (verts, faces)"""
    verts, faces = [], []
    m = len(prof)
    for i in range(n):
        a = 2 * math.pi * i / n
        c, s = math.cos(a), math.sin(a)
        for r, z in prof:
            verts.append((r * c, r * s, z))
    for i in range(n):
        j = (i + 1) % n
        for k in range(m - 1):
            faces.append((i * m + k, j * m + k, j * m + k + 1, i * m + k + 1))
    if cap_bottom:
        verts.append((0, 0, prof[0][1]))
        c0 = len(verts) - 1
        for i in range(n):
            j = (i + 1) % n
            faces.append((c0, j * m, i * m))
    if cap_top:
        verts.append((0, 0, prof[-1][1]))
        c1 = len(verts) - 1
        for i in range(n):
            j = (i + 1) % n
            faces.append((c1, i * m + m - 1, j * m + m - 1))
    return verts, faces


def _interp_r(prof, z):
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
        if z0 <= z <= z1:
            u = 0 if z1 == z0 else (z - z0) / (z1 - z0)
            return r0 + (r1 - r0) * u
    return prof[-1][0]


class Vessel_:  # container with a liquid level (bottle / glass)
    def _set_level(self, lv):
        """lv 0..1 of the inner height"""
        z0, z1 = self.inner[0][1], self.inner[-1][1]
        zl = z0 + (z1 - z0) * max(0.0, min(1.0, lv))
        prof = [p for p in self.inner if p[1] < zl - 1e-4] + [(_interp_r(self.inner, zl), zl)]
        v, f = lathe(prof, self.n, cap_bottom=True, cap_top=True)
        me = self.water.data
        me.clear_geometry()
        me.from_pydata(v, [], f)
        for p in me.polygons:
            p.use_smooth = True
        me.update()
        self.water.hide_render = lv <= 0.005


class Bottle(Vessel_):
    """giant 2-litre water bottle, ~1.1 m tall, standing on the floor at loc"""

    def __init__(self, loc, height=1.1):
        s = height / 1.08
        self.n = 72
        outer = [(0.17, 0.0), (0.2, 0.03), (0.2, 0.6), (0.185, 0.7), (0.13, 0.82), (0.075, 0.92), (0.068, 0.96), (0.068, 1.0)]
        outer = [(r * s, z * s) for r, z in outer]
        self.inner = [(r * 0.94, z + 0.012 * s) for r, z in outer[:-2]]
        self.root = link(bpy.data.objects.new("bottle", None))
        self.root.location = loc
        v, f = lathe(outer, self.n, cap_bottom=True)
        self.glass = mesh_obj("bottle_glass", v, f, clear_glass("bottle_glass", tint=(0.92, 0.97, 1.0, 1), rough=0.04,
                                                                   emit=((0.85, 0.95, 1, 1), 0.05)))
        self.glass.parent = self.root
        self.glass.visible_shadow = False
        # cap
        cv, cf = lathe([(0.0, 0.99 * s), (0.078 * s, 0.99 * s), (0.08 * s, 1.0 * s), (0.08 * s, 1.07 * s), (0.07 * s, 1.08 * s)],
                       48, cap_bottom=False, cap_top=True)
        cap, _ = plain("bottle_cap", (0.05, 0.25, 0.75, 1), 0.35)
        self.cap = mesh_obj("bottle_cap", cv, cf, cap)
        self.cap.parent = self.root
        # label band
        lv, lf = lathe([(0.203 * s, 0.3 * s), (0.203 * s, 0.48 * s)], self.n, cap_bottom=False)
        lab, _ = plain("bottle_label", (0.95, 0.96, 0.98, 1), 0.45)
        self.label = mesh_obj("bottle_label", lv, lf, lab)
        self.label.parent = self.root
        self.water = mesh_obj("bottle_water", [], [], water_mat("bottle_water"))
        self.water.parent = self.root
        self.water.visible_shadow = False
        self.s = s

    def set(self, level, scale=1.0):
        self._set_level(level)
        self.root.scale = (scale,) * 3
        self.root.hide_render = scale <= 0.001
        for o in (self.glass, self.cap, self.label, self.water):
            o.hide_render = scale <= 0.001 or (o is self.water and level <= 0.005)


class Glass(Vessel_):
    """drinking glass (~13 cm) full of water"""

    def __init__(self, loc):
        self.n = 64
        outer = [(0.031, 0.0), (0.033, 0.004), (0.038, 0.12), (0.039, 0.125)]
        self.inner = [(0.029, 0.008), (0.0355, 0.115)]
        self.root = link(bpy.data.objects.new("glass", None))
        self.root.location = loc
        # thick walls: outer + inner surface joined at the rim
        v, f = lathe(outer, self.n, cap_bottom=True)
        self.glass = mesh_obj("glass_glass", v, f, clear_glass("glass_glass", tint=(0.97, 0.99, 1, 1), rough=0.05, ior=1.3,
                                                                 emit=((0.9, 0.97, 1, 1), 0.04)))
        self.glass.parent = self.root
        self.glass.visible_shadow = False
        self.water = mesh_obj("glass_water", [], [], clear_glass("glass_water", tint=(0.5, 0.78, 1.0, 1), rough=0.03, ior=1.33,
                                                                   opacity=0.7, base=(0.08, 0.45, 0.95, 1),
                                                                   emit=((0.15, 0.5, 1.0, 1), 0.3)))
        self.water.parent = self.root
        self.water.visible_shadow = False
        self._set_level(0.88)

    def set(self, scale, level=0.88):
        self._set_level(level)
        self.root.scale = (max(scale, 0.001),) * 3
        for o in (self.glass, self.water):
            o.hide_render = scale <= 0.001


# ------------------------------------------------------------------ blood vessel
def rbc_mesh():
    """biconcave red blood cell, radius 1"""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=18, radius=1.0)
    for v in bm.verts:
        r2 = v.co.x ** 2 + v.co.y ** 2
        v.co.z *= 0.16 + 0.26 * r2
    me = bpy.data.meshes.new("rbc")
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return me


def spiky_mesh():
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    rnd = random.Random(2)
    corners = set()
    ico = bmesh.new()
    bmesh.ops.create_icosphere(ico, subdivisions=1, radius=1.0)
    pts = [v.co.copy() for v in ico.verts]
    ico.free()
    for v in bm.verts:
        d = min((v.co - p).length for p in pts)
        v.co *= 1.0 + 0.55 * max(0.0, 1 - d / 0.35) ** 2
    me = bpy.data.meshes.new("toxin")
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return me


class BloodVessel:
    """vertical artery segment centred at loc (flow goes up +Z); red cells + toxins inside"""
    RV = 0.4      # tube radius
    LEN = 3.2     # visible length

    def __init__(self, loc=(0, 0, 1.2), n_cells=170, n_tox=34, seed=4):
        self.loc = Vector(loc)
        rnd = random.Random(seed)
        L, rv = self.LEN, self.RV
        # wall: two coaxial shells so it reads as a tube with thickness
        wall = clear_glass("vessel_wall", tint=(1.0, 0.82, 0.8, 1), rough=0.12, ior=1.5, opacity=0.18,
                           base=(0.95, 0.55, 0.55, 1), emit=((1.0, 0.55, 0.55, 1), 0.06))
        prof = [(rv, -L / 2 + i * L / 24) for i in range(25)]
        v, f = lathe(prof, 64, cap_bottom=False)
        self.wall = mesh_obj("vessel_wall", v, f, wall)
        self.wall.location = self.loc
        self.wall.visible_shadow = False
        # plasma: faint warm tint inside
        plasma = clear_glass("plasma", tint=(1.0, 0.9, 0.82, 1), rough=0.3, ior=1.05, opacity=0.06, base=(1, 0.7, 0.5, 1))
        v, f = lathe([(rv * 0.97, p[1]) for p in prof], 48, cap_bottom=False)
        self.plasma = mesh_obj("plasma", v, f, plasma)
        self.plasma.location = self.loc
        self.plasma.visible_shadow = False
        cellm, self.cell_bsdf = plain("rbc", (0.62, 0.025, 0.035, 1), 0.32, coat=0.25)
        me = rbc_mesh()
        me.materials.append(cellm)
        self.cells = []
        for i in range(n_cells):
            o = link(bpy.data.objects.new("rbc", me))
            a = rnd.uniform(0, 2 * math.pi)
            rr = (rv - 0.1) * math.sqrt(rnd.random())
            self.cells.append(dict(o=o, x=rr * math.cos(a), y=rr * math.sin(a), z0=rnd.uniform(0, 1),
                                   v=rnd.uniform(0.85, 1.15), ax=Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized(),
                                   rot0=rnd.uniform(0, 6.28), spin=rnd.uniform(0.6, 1.4), size=rnd.uniform(0.075, 0.09)))
        rnd.shuffle(self.cells)
        tm, self.tox_bsdf = plain("toxin", (0.2, 0.75, 0.05, 1), 0.35, emit=0.5)
        tme = spiky_mesh()
        tme.materials.append(tm)
        self.tox = []
        for i in range(n_tox):
            o = link(bpy.data.objects.new("toxin", tme))
            a = rnd.uniform(0, 2 * math.pi)
            rr = (rv - 0.08) * math.sqrt(rnd.random())
            self.tox.append(dict(o=o, x=rr * math.cos(a), y=rr * math.sin(a), z0=rnd.uniform(0, 1), v=rnd.uniform(0.8, 1.2),
                                 rot0=rnd.uniform(0, 6.28), size=rnd.uniform(0.055, 0.075), pop=rnd.uniform(0, 1)))

    def set(self, dist, n_vis, pulse, tox_k, t):
        """dist: integrated flow distance; n_vis: cells shown; pulse 0..1 (vessel swells); tox_k 0..1 toxins shown"""
        L = self.LEN + 0.4
        sw = 1.0 + 0.035 * pulse
        self.wall.scale = (sw, sw, 1)
        self.plasma.scale = (sw, sw, 1)
        for i, c in enumerate(self.cells):
            o = c["o"]
            if i >= n_vis:
                o.hide_render = True
                continue
            o.hide_render = False
            z = ((c["z0"] * L + dist * c["v"]) % L) - L / 2
            o.location = self.loc + Vector((c["x"] * sw, c["y"] * sw, z))
            ang = c["rot0"] + c["spin"] * dist * 2.2
            o.rotation_euler = (Matrix.Rotation(ang, 4, c["ax"]) @ Matrix.Rotation(c["rot0"], 4, "X")).to_euler()
            o.scale = (c["size"],) * 3
        for k, c in enumerate(self.tox):
            o = c["o"]
            a = max(0.0, min(1.0, (tox_k * 1.25 - c["pop"] * 0.25) * 4 - c["pop"] * 3))
            if a <= 0.01:
                o.hide_render = True
                continue
            o.hide_render = False
            z = ((c["z0"] * L + dist * 0.8 * c["v"]) % L) - L / 2
            o.location = self.loc + Vector((c["x"], c["y"], z))
            o.rotation_euler = (c["rot0"] + t * 1.3, c["rot0"] * 0.5 + t * 0.9, t * 0.7)
            s = c["size"] * min(1.0, a) * (1 + 0.12 * math.sin(t * 9 + c["rot0"]))
            o.scale = (s,) * 3


# ------------------------------------------------------------------ organs
def _mball(name, elems, mat, res=0.03):
    mb = bpy.data.metaballs.new(name)
    mb.resolution = res
    mb.render_resolution = res * 0.5
    mb.threshold = 0.6
    for (x, y, z), r, sc in elems:
        e = mb.elements.new()
        e.co = (x, y, z)
        e.radius = r
        e.stiffness = 2.0
        if sc:
            e.type = "ELLIPSOID"
            e.size_x, e.size_y, e.size_z = sc
    o = link(bpy.data.objects.new(name, mb))
    mb.materials.append(mat)
    return o


def _kidney_mesh():
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=32, radius=1.0)
    for v in bm.verts:
        z = v.co.z
        # C-shape: bow the middle outward (+X) and dent the inner side (hilum)
        v.co.x = v.co.x * 0.62 + 0.28 * (1 - z * z)
        if v.co.x < 0.05:
            v.co.x += 0.22 * max(0.0, 1 - (z / 0.45) ** 2) * (1 - max(0.0, v.co.x + 0.6) / 0.65)
        v.co.y *= 0.42
    me = bpy.data.meshes.new("kidney")
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return me


class Organs:
    """stylised floating organ set (body-centred at x=0): lungs, heart, liver, stomach, kidneys.
    each organ: alive -> 'dead' (grey, shrunk, sagging)"""

    def __init__(self, z0=0.0):
        self.parts = {}
        G = (0.36, 0.34, 0.33, 1)
        self.grey = G

        def reg(key, objs, col, rough=0.35, coat=0.5):
            m, b = plain("org_" + key, col, rough, coat=coat)
            b.inputs["Emission Color"].default_value = (1.0, 0.1, 0.05, 1)
            b.inputs["Emission Strength"].default_value = 0.0
            for o in objs:
                if o.data.materials:
                    o.data.materials[0] = m
                else:
                    o.data.materials.append(m)
            piv = Vector((sum(o.location.x for o in objs) / len(objs), 0, sum(o.location.z for o in objs) / len(objs)))
            self.parts[key] = dict(objs=objs, col=col, bsdf=b, base=[(o.location.copy(), o.scale.copy()) for o in objs], piv=piv)

        dummy = bpy.data.materials.new("tmp")
        # lungs (pink, two tall lobes)
        lungs = []
        for sx in (-1, 1):
            o = _mball("lung", [((0, 0, 0.12), 0.32, (0.7, 0.55, 1.0)), ((0.03 * sx, 0, -0.12), 0.36, (0.85, 0.6, 1.0)),
                                ((-0.06 * sx, 0, -0.3), 0.3, (0.8, 0.55, 0.6))], dummy)
            o.location = (0.36 * sx, 0.08, z0 + 1.72)
            o.scale = (0.75, 0.75, 0.85)
            lungs.append(o)
        reg("lungs", lungs, (0.88, 0.45, 0.47, 1), 0.45, 0.2)
        # heart (red, two lobes + apex + aorta arch)
        h = _mball("heart", [((-0.02, 0, 0.0), 0.25, (0.85, 0.75, 1.0)), ((0.06, 0, -0.16), 0.16, (0.8, 0.75, 1.0)),
                             ((0.1, 0, -0.26), 0.08, None), ((-0.13, -0.02, 0.08), 0.13, None)], dummy)
        h.location = (0.06, -0.2, z0 + 1.6)
        h.rotation_euler = (0, R(-22), 0)
        cu = bpy.data.curves.new("aorta", "CURVE")
        cu.dimensions = "3D"
        cu.bevel_depth = 0.055
        cu.bevel_resolution = 4
        cu.use_fill_caps = True
        sp = cu.splines.new("BEZIER")
        sp.bezier_points.add(2)
        for bp, co in zip(sp.bezier_points, [(0.02, 0.02, 0.1), (-0.04, 0.03, 0.3), (-0.17, 0.05, 0.2)]):
            bp.co = co
            bp.handle_left_type = bp.handle_right_type = "AUTO"
        ao = link(bpy.data.objects.new("aorta", cu))
        ao.location = h.location
        cu.materials.append(dummy)
        reg("heart", [h, ao], (0.62, 0.04, 0.06, 1), 0.3, 0.6)
        # liver (big dark wedge on the body's right = screen left)
        lv = _mball("liver", [((-0.12, 0, 0.02), 0.34, (1.0, 0.45, 0.5)), ((0.14, 0, 0.04), 0.24, (1.0, 0.45, 0.42)),
                              ((-0.2, 0, -0.06), 0.22, (0.9, 0.5, 0.5))], dummy)
        lv.location = (-0.12, -0.08, z0 + 1.2)
        reg("liver", [lv], (0.4, 0.07, 0.05, 1), 0.3, 0.6)
        # stomach (beige-pink bean, screen right)
        st = _mball("stomach", [((0, 0, 0.05), 0.22, (0.85, 0.7, 1.0)), ((-0.1, 0, -0.1), 0.2, (1.0, 0.7, 0.8)),
                                ((-0.24, 0, -0.1), 0.13, (1.0, 0.7, 0.7))], dummy)
        st.location = (0.3, -0.02, z0 + 1.16)
        reg("stomach", [st], (0.9, 0.58, 0.5, 1), 0.4, 0.3)
        # kidneys (bean shaped, lower back)
        km = _kidney_mesh()
        kids = []
        for sx in (-1, 1):
            o = link(bpy.data.objects.new("kidney", km.copy()))
            o.location = (0.27 * sx, 0.05, z0 + 0.8)
            o.scale = (0.12 * (-sx), 0.12, 0.16)
            o.rotation_euler = (0, R(-10 * sx), 0)
            kids.append(o)
        reg("kidneys", kids, (0.55, 0.1, 0.08, 1), 0.3, 0.6)
        for o in [o for p in self.parts.values() for o in p["objs"]]:
            o.visible_shadow = False

    def show(self, key, on):
        for o in self.parts[key]["objs"]:
            o.hide_render = not on

    def set(self, key, dead=0.0, beat=0.0, breath=0.0, flash=0.0, t=0.0):
        p = self.parts[key]
        col = tuple(a + (b - a) * dead for a, b in zip(p["col"], self.grey))
        p["bsdf"].inputs["Base Color"].default_value = col
        p["bsdf"].inputs["Roughness"].default_value = 0.35 + 0.4 * dead
        p["bsdf"].inputs["Emission Strength"].default_value = 2.5 * flash
        s = 1.0 - 0.1 * dead
        for o, (loc, sc) in zip(p["objs"], p["base"]):
            k = s
            kx = ky = kz = k
            if key == "heart":
                kx = ky = kz = k * (1 + 0.07 * beat)
            if key == "lungs":
                kx = k * (1 + 0.05 * breath)
                kz = k * (1 + 0.03 * breath)
            o.scale = (sc.x * kx, sc.y * ky, sc.z * kz)
            o.location = p["piv"] + (loc - p["piv"]) * k + Vector((0, 0, -0.04 * dead))
