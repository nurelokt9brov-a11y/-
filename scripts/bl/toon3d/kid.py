"""Stylized 3D cartoon kid built from scratch in Blender: sculpted head (voxel-remeshed union),
3D eyes with procedural irises, rotating eyelids, curve brows, a parametric mouth projected onto the face.

usage (test sheet): python3 kid.py <outdir> [scale]
"""
import math, os, sys
import bpy, bmesh
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

R = math.radians


def lin(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1,)


def new_mat(name, color, rough=0.5, sss=0.0, sheen=0.0, coat=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = color
    b.inputs["Roughness"].default_value = rough
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = (1.0, 0.35, 0.2)
        b.inputs["Subsurface Scale"].default_value = 0.012
    if sheen:
        b.inputs["Sheen Weight"].default_value = sheen
    if coat:
        b.inputs["Coat Weight"].default_value = coat
    return m


def link(o):
    bpy.context.scene.collection.objects.link(o)
    return o


def smooth(o, sub=1):
    for p in o.data.polygons:
        p.use_smooth = True
    if sub:
        m = o.modifiers.new("sub", "SUBSURF")
        m.levels = sub
        m.render_levels = sub
    return o


def uv_sphere(name, r, seg=48, rings=32):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=r)
    bm.to_mesh(me)
    bm.free()
    return link(bpy.data.objects.new(name, me))


def skin_material(blush_attr="blush"):
    m = new_mat("toon_skin", lin("#f3c4a4"), 0.42, sss=0.35, sheen=0.15)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    at = nt.nodes.new("ShaderNodeAttribute")
    at.attribute_name = blush_attr
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.inputs[6].default_value = lin("#f3c4a4")
    mx.inputs[7].default_value = lin("#ee8f86")
    nt.links.new(at.outputs["Fac"], mx.inputs["Factor"])
    nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    return m


def eye_material(name, iris_hex):
    """sclera / iris / pupil from object-space radius around the -Y axis"""
    m = new_mat(name, (1, 1, 1, 1), 0.05, coat=1.0)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    # r = sqrt(x^2 + z^2) / R ; front only (y < 0)
    def op(o, a, bb=None, v=None):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation = o
        nt.links.new(a, n.inputs[0])
        if bb is not None:
            nt.links.new(bb, n.inputs[1])
        if v is not None:
            n.inputs[1].default_value = v
        return n.outputs[0]
    x2 = op("MULTIPLY", sep.outputs["X"], sep.outputs["X"])
    z2 = op("MULTIPLY", sep.outputs["Z"], sep.outputs["Z"])
    r = op("DIVIDE", op("SQRT", op("ADD", x2, z2)), v=1.0)
    back = op("GREATER_THAN", sep.outputs["Y"], v=0.0)
    rr = op("ADD", r, op("MULTIPLY", back, v=5.0))
    m["_r_socket"] = 0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.elements[0].position = 0.0
    cr.elements[0].color = (0.005, 0.004, 0.004, 1)
    cr.elements[1].position = 0.3
    cr.elements[1].color = (0.005, 0.004, 0.004, 1)
    iris = lin(iris_hex)
    for pos, col in ((0.32, tuple(c * 0.55 for c in iris[:3]) + (1,)), (0.5, iris), (0.6, tuple(c * 0.7 for c in iris[:3]) + (1,)),
                     (0.64, (0.05, 0.04, 0.05, 1)), (0.68, (0.95, 0.93, 0.92, 1)), (1.0, (0.97, 0.96, 0.95, 1))):
        e = cr.elements.new(pos)
        e.color = col
    nt.links.new(rr, ramp.inputs["Fac"])
    # radial iris streaks
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 60
    nz.inputs["Detail"].default_value = 3
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.35
    nt.links.new(ramp.outputs["Color"], mix.inputs[6])
    nt.links.new(nz.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    m["_scale_nodes"] = 1
    return m, r


class Kid:
    """head is ~0.13 m radius; face looks toward -Y; origin at the neck base"""

    def __init__(self, loc=(0, 0, 0), shirt="#2f8fd8", hair="#5a3420", iris="#4a8fd6", name="kid"):
        self.name = name
        self.root = link(bpy.data.objects.new(name + "_root", None))
        self.root.location = loc
        self.HR = 0.13
        self.HC = Vector((0, 0, 0.17))  # head centre relative to root
        self.skin = skin_material()
        self._head()
        self._eyes(iris)
        self._brows(hair)
        self._mouth()
        self._hair(hair)
        self._body(shirt)
        self.set_face()

    # ---------- head ----------
    def _head(self):
        HR, HC = self.HR, self.HC
        h = uv_sphere(self.name + "_head", 1.0, 96, 64)
        for v in h.data.vertices:
            p = v.co.copy()
            x, y, z = p
            s = Vector((1.0, 0.94, 1.04))
            q = Vector((x * s.x, y * s.y, z * s.z))
            if z < 0:  # jaw tapers, chin forward
                k = -z
                q.x *= 1 - 0.2 * k ** 1.5
                q.y *= 1 - 0.1 * k
                q.y -= 0.06 * k ** 2 * max(0.0, -y)
            if z > 0.25:  # rounder skull
                q *= 1 + 0.03 * (z - 0.25)
            for sx in (-1, 1):  # cheeks
                d = (Vector((x, y, z)) - Vector((0.55 * sx, -0.72, -0.28))).length
                q += Vector((0.35 * sx, -1, 0)).normalized() * 0.07 * math.exp(-(d / 0.3) ** 2)
            v.co = q * HR + HC
        parts = [h]
        nose = uv_sphere("nose", 1.0, 32, 16)
        nose.scale = (0.19 * HR, 0.17 * HR, 0.15 * HR)
        nose.location = HC + Vector((0, -0.93 * HR, -0.2 * HR))
        parts.append(nose)
        for sx in (-1, 1):
            e = uv_sphere("ear", 1.0, 32, 16)
            e.scale = (0.12 * HR, 0.26 * HR, 0.34 * HR)
            e.location = HC + Vector((sx * 0.97 * HR, 0.05 * HR, -0.08 * HR))
            e.rotation_euler = (0, 0, R(-20 * sx))
            parts.append(e)
        neck = uv_sphere("neck", 1.0, 32, 16)
        neck.scale = (0.36 * HR, 0.33 * HR, 0.75 * HR)
        neck.location = HC + Vector((0, 0.1 * HR, -0.95 * HR))
        parts.append(neck)
        bpy.ops.object.select_all(action="DESELECT")
        for o in parts:
            o.select_set(True)
        bpy.context.view_layer.objects.active = h
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
        bpy.ops.object.join()
        rm = h.modifiers.new("remesh", "REMESH")
        rm.mode = "VOXEL"
        rm.voxel_size = 0.0028
        bpy.ops.object.modifier_apply(modifier="remesh")
        sm = h.modifiers.new("smooth", "CORRECTIVE_SMOOTH")
        sm.iterations = 8
        bpy.ops.object.modifier_apply(modifier="smooth")
        # blush
        attr = h.data.color_attributes.new("blush", "FLOAT_COLOR", "POINT")
        for v in h.data.vertices:
            c = 0.0
            for sx in (-1, 1):
                d = (v.co - (HC + Vector((0.6 * sx, -0.75, -0.25)) * HR)).length / HR
                c = max(c, 0.45 * math.exp(-(d / 0.2) ** 2))
            dn = (v.co - (HC + Vector((0, -0.98, -0.2)) * HR)).length / HR
            c = max(c, 0.25 * math.exp(-(dn / 0.12) ** 2))
            attr.data[v.index].color = (c, c, c, 1)
        h.data.materials.append(self.skin)
        smooth(h, 1)
        h.parent = self.root
        self.head = h
        self.bvh = BVHTree.FromObject(h, bpy.context.evaluated_depsgraph_get(), deform=False)

    def surf(self, x, z, off=0.0):
        """point on the face surface at (x, z) (relative to root), pushed out along the normal"""
        hit, n, _, _ = self.bvh.ray_cast(Vector((x, -1.0, z)), Vector((0, 1, 0)))
        if hit is None:
            return Vector((x, -0.1, z)), Vector((0, -1, 0))
        return hit + n * off, n

    # ---------- eyes ----------
    def _eyes(self, iris):
        HR, HC = self.HR, self.HC
        self.ER = 0.034
        em, _ = eye_material(self.name + "_eye", iris)
        # scale the object-space radius ramp: coordinates are in metres -> divide by ER
        nt = em.node_tree
        for n in nt.nodes:
            if n.type == "MATH" and n.operation == "DIVIDE":
                n.inputs[1].default_value = self.ER
        self.eyes, self.lids = [], []
        for sx in (-1, 1):
            c = HC + Vector((sx * 0.36 * HR, -0.7 * HR, 0.12 * HR))
            e = uv_sphere(self.name + "_eye", self.ER, 48, 32)
            e.data.materials.append(em)
            smooth(e, 1)
            e.location = c
            e.parent = self.root
            self.eyes.append(e)
            pair = []
            for top in (True, False):
                me = bpy.data.meshes.new("lid")
                bm = bmesh.new()
                bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=32, radius=self.ER * 1.025)
                kill = [v for v in bm.verts if (v.co.z < -1e-6 if top else v.co.z > 1e-6)]
                bmesh.ops.delete(bm, geom=kill, context="VERTS")
                bm.to_mesh(me)
                bm.free()
                lid = link(bpy.data.objects.new("lid", me))
                lid.data.materials.append(self.skin)
                so = lid.modifiers.new("thick", "SOLIDIFY")
                so.thickness = 0.0016
                so.offset = 1
                smooth(lid, 1)
                lid.location = c
                lid.parent = self.root
                pair.append(lid)
                if top:  # lashes along the lid edge
                    lc = bpy.data.curves.new("lash", "CURVE")
                    lc.dimensions = "3D"
                    lc.bevel_depth = 0.0011
                    lc.use_fill_caps = True
                    sp = lc.splines.new("POLY")
                    n = 18
                    sp.points.add(n - 1)
                    for k in range(n):
                        a = R(-75 + 150 * k / (n - 1)) * 1.0
                        rr = self.ER * 1.05
                        sp.points[k].co = (rr * math.sin(a) * sx * -1 if False else rr * math.sin(a), -rr * math.cos(a), 0.0008, 1)
                        sp.points[k].radius = 0.5 + 0.8 * math.sin(math.pi * k / (n - 1))
                    lo_ = link(bpy.data.objects.new("lash", lc))
                    lo_.data.materials.append(new_mat("lash", lin("#2a1a14"), 0.6))
                    lo_.parent = lid
            self.lids.append(pair)
            # lashes: a thin dark band on the upper lid edge
        self.lash_m = new_mat("lash", lin("#2a1a14"), 0.6)

    # ---------- brows ----------
    def _brows(self, hair):
        self.brow_m = new_mat("brow", lin(hair), 0.7)
        self.brows = []
        for sx in (-1, 1):
            cu = bpy.data.curves.new("brow", "CURVE")
            cu.dimensions = "3D"
            cu.bevel_depth = 0.0042
            cu.bevel_resolution = 4
            cu.use_fill_caps = True
            sp = cu.splines.new("BEZIER")
            sp.bezier_points.add(2)
            for p in sp.bezier_points:
                p.handle_left_type = p.handle_right_type = "AUTO"
            o = link(bpy.data.objects.new("brow", cu))
            o.data.materials.append(self.brow_m)
            o.parent = self.root
            self.brows.append((sx, o))

    # ---------- mouth ----------
    def _mouth(self):
        self.mouth_m = new_mat("mouth", lin("#5b1d22"), 0.6)
        self.teeth_m = new_mat("teeth", lin("#f7f4ee"), 0.25)
        self.tongue_m = new_mat("tongue", lin("#d8646a"), 0.45)
        self.lip_m = new_mat("lip", lin("#d98679"), 0.4, sss=0.3)
        self.mouth = link(bpy.data.objects.new("mouth", bpy.data.meshes.new("mouth")))
        for m in (self.mouth_m, self.teeth_m, self.tongue_m):
            self.mouth.data.materials.append(m)
        self.mouth.parent = self.root
        cu = bpy.data.curves.new("lips", "CURVE")
        cu.dimensions = "3D"
        cu.bevel_depth = 0.0028
        cu.bevel_resolution = 4
        cu.use_fill_caps = True
        self.lips = link(bpy.data.objects.new("lips", cu))
        self.lips.data.materials.append(self.lip_m)
        self.lips.parent = self.root

    # ---------- hair ----------
    def _hair(self, hair):
        HR, HC = self.HR, self.HC
        mb = bpy.data.metaballs.new("hair")
        mb.resolution = 0.006
        mb.render_resolution = 0.003
        mb.threshold = 0.6
        o = link(bpy.data.objects.new(self.name + "_hair", mb))
        import random
        rnd = random.Random(7)
        n = 0
        for i in range(140):
            u, v = rnd.uniform(-1, 1), rnd.uniform(0, 2 * math.pi)
            d = Vector((math.sqrt(1 - u * u) * math.cos(v), math.sqrt(1 - u * u) * math.sin(v), u))
            front = d.y < -0.2
            if d.z < (0.62 if front else -0.3):
                continue
            if abs(d.x) > 0.75 and d.z < 0.25:
                continue
            e = mb.elements.new()
            e.co = HC + d * HR * 0.9
            e.radius = HR * rnd.uniform(0.34, 0.42)
        # fringe: a few big swooping tufts
        for k in range(5):
            a = -0.5 + k * 0.25
            e = mb.elements.new()
            e.type = "ELLIPSOID"
            e.co = HC + Vector((math.sin(a) * 0.8 * HR + 0.06 * HR, -math.cos(a) * 0.82 * HR, (0.72 - 0.05 * k) * HR))
            e.radius = HR * 0.3
            e.size_x, e.size_y, e.size_z = 1.3, 0.75, 0.6
            e.rotation = Matrix.Rotation(R(-25), 4, "Y").to_quaternion()
        # top swirl
        for k in range(3):
            e = mb.elements.new()
            e.co = HC + Vector((-0.1 * HR + 0.12 * HR * k, -0.1 * HR, 1.0 * HR))
            e.radius = HR * 0.3
        m = new_mat("hair", lin(hair), 0.45, sheen=0.4)
        nt = m.node_tree
        b = nt.nodes["Principled BSDF"]
        wv = nt.nodes.new("ShaderNodeTexWave")
        wv.wave_type = "BANDS"
        wv.bands_direction = "Z"
        wv.inputs["Scale"].default_value = 70
        wv.inputs["Distortion"].default_value = 2
        wv.inputs["Detail"].default_value = 3
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.08
        nt.links.new(wv.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.inputs[6].default_value = lin(hair)
        mx.inputs[7].default_value = tuple(min(1, c * 1.7) for c in lin(hair)[:3]) + (1,)
        mx.inputs["Factor"].default_value = 0.0
        nt.links.new(wv.outputs["Fac"], mx.inputs["Factor"])
        nt.links.new(mx.outputs[2], b.inputs["Base Color"])
        o.data.materials.append(m)
        o.parent = self.root
        self.hair = o

    # ---------- body ----------
    def _body(self, shirt):
        HR = self.HR
        sm = new_mat("shirt", lin(shirt), 0.65, sheen=0.5)
        t = uv_sphere("torso", 1.0, 48, 32)
        t.scale = (1.55 * HR, 0.95 * HR, 1.75 * HR)
        t.location = (0, 0.01, -0.17)
        t.data.materials.append(sm)
        smooth(t, 1)
        t.parent = self.root
        bpy.ops.mesh.primitive_torus_add(major_radius=0.42 * HR, minor_radius=0.05 * HR, location=(0, 0.005, 0.03))
        c = bpy.context.object
        c.scale = (1, 0.92, 1)
        c.data.materials.append(sm)
        smooth(c, 1)
        c.parent = self.root
        self.torso = t

    # ---------- face controls ----------
    def set_face(self, look=(0.0, 0.0), lid=0.0, low=0.0, brow=0.0, brow_in=0.0, brow_asym=0.0,
                 smile=0.25, open_=0.0, width=1.0, mouth_asym=0.0, teeth=1.0, blink=0.0):
        """lid: -1 wide .. 0 normal .. 1 closed;  low: 0 normal .. 1 squint;  brow/brow_in: raise (+) / lower (-);
        smile: -1 frown .. 1 big smile;  open_: 0 .. 1;  width: mouth width factor"""
        HR, HC = self.HR, self.HC
        for i, e in enumerate(self.eyes):
            e.rotation_euler = (R(look[1] * 25), 0, R(-look[0] * 30))
            up, lo = self.lids[i]
            a = lerp(-32, 82, clamp(lid + blink * 2)) if lid >= 0 else lerp(-32, -58, -lid)
            up.rotation_euler = (R(a), 0, 0)
            lo.rotation_euler = (R(lerp(40, 6, clamp(low)) if blink < 0.5 else 20), 0, 0)
        # brows
        for sx, o in self.brows:
            sp = o.data.splines[0]
            bz = HC.z + 0.5 * HR + brow * 0.07 * HR
            asym = brow_asym * sx * 0.08 * HR
            for j, (fx, dz) in enumerate(((0.14, brow_in * 0.09 * HR), (0.37, 0.025 * HR), (0.6, -0.04 * HR - brow_in * 0.02 * HR))):
                pt, _ = self.surf(sx * fx * HR, bz + dz + asym, 0.006)
                sp.bezier_points[j].co = pt
                sp.bezier_points[j].radius = (1.25, 1.15, 0.6)[j]
        # mouth
        w = 0.24 * HR * width
        zc = HC.z - 0.48 * HR
        o_ = open_ * 0.2 * HR
        cs = 0.11 * HR
        N = 28
        up, lo = [], []
        for k in range(N + 1):
            u = -1 + 2 * k / N
            s = smile + mouth_asym * u
            zu = zc + s * cs * u * u + o_ * 0.25 * (1 - u * u) - smile * 0.02 * HR
            zl = zc + s * cs * u * u - o_ * (1 - u * u) ** 0.8 - max(smile, 0) * 0.06 * HR * (1 - u * u) * (0.3 + open_)
            up.append((u * w, zu))
            lo.append((u * w, min(zl, zu)))
        bm = bmesh.new()
        vu = [bm.verts.new(self.surf(x, z, 0.0015)[0]) for x, z in up]
        vl = [bm.verts.new(self.surf(x, z, 0.0015)[0]) for x, z in lo]
        for k in range(N):
            if lo[k][1] < up[k][1] - 1e-5 or lo[k + 1][1] < up[k + 1][1] - 1e-5:
                f = bm.faces.new((vu[k], vu[k + 1], vl[k + 1], vl[k]))
                f.material_index = 0
        # teeth band under the upper lip, tongue on the floor
        if open_ > 0.05:
            for idx, (frac, off, mi) in enumerate(((0.32 * teeth, 0.0022, 1), (0.3, 0.0021, 2))):
                vs = []
                for k in range(N + 1):
                    x, zu = up[k]
                    zl = lo[k][1]
                    if mi == 1:
                        a, b = zu, zu - (zu - zl) * frac
                    else:
                        a, b = zl + (zu - zl) * frac, zl
                    vs.append((bm.verts.new(self.surf(x, a, off)[0]), bm.verts.new(self.surf(x, b, off)[0])))
                for k in range(N):
                    if lo[k][1] < up[k][1] - 1e-4 and lo[k + 1][1] < up[k + 1][1] - 1e-4:
                        f = bm.faces.new((vs[k][0], vs[k + 1][0], vs[k + 1][1], vs[k][1]))
                        f.material_index = mi
        bm.to_mesh(self.mouth.data)
        bm.free()
        for p in self.mouth.data.polygons:
            p.use_smooth = True
        # lips: one curve along the upper edge, one along the lower edge
        cu = self.lips.data
        cu.splines.clear()
        for pts, th in ((up, 1.0), (lo, 1.25)):
            sp = cu.splines.new("POLY")
            sp.points.add(len(pts) - 1)
            for k, (x, z) in enumerate(pts):
                p, _ = self.surf(x, z, 0.0022)
                taper = 0.35 + 0.65 * math.sin(math.pi * k / N)
                sp.points[k].co = (p.x, p.y, p.z, 1)
                sp.points[k].radius = th * taper


def lerp(a, b, t):
    return a + (b - a) * t


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


# ------------------------------------------------------------------ test sheet
EMOTIONS = {
    "happy": dict(smile=0.7, open_=0.35, low=0.45, brow=0.3),
    "surprised": dict(lid=-1, brow=1.0, brow_in=0.6, smile=0.0, open_=0.8, width=0.55),
    "scared": dict(lid=-0.7, brow=0.5, brow_in=1.0, smile=-0.6, open_=0.45, width=1.1, look=(0.3, 0)),
    "smug": dict(lid=0.45, low=0.3, brow_asym=0.8, smile=0.45, mouth_asym=0.5, look=(-0.35, 0)),
    "angry": dict(lid=0.25, low=0.5, brow=-0.5, brow_in=-1.0, smile=-0.6, open_=0.15),
    "laughing": dict(lid=0.9, low=1.0, brow=0.5, smile=1.0, open_=1.0, width=1.2),
}


def scene_setup(scale):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 48
    sc.cycles.use_denoising = True
    sc.render.film_transparent = True
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1080
    sc.render.resolution_percentage = int(scale * 100)
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Punchy"
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.42, 0.68, 0.95, 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6

    def area(loc, energy, size, color=(1, 1, 1)):
        l = bpy.data.lights.new("a", "AREA")
        l.energy, l.size, l.color = energy, size, color
        o = link(bpy.data.objects.new("a", l))
        o.location = loc
        o.rotation_euler = (Vector((0, 0, 0.17)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    area((-0.9, -1.2, 0.9), 60, 1.2, (1, 0.95, 0.9))
    area((1.0, -0.8, 0.3), 18, 1.5, (0.85, 0.92, 1))
    area((0.3, 1.0, 0.8), 70, 0.8, (0.9, 0.95, 1))
    cam = bpy.data.cameras.new("c")
    cam.lens = 85
    cam.dof.use_dof = True
    cam.dof.aperture_fstop = 4
    co = link(bpy.data.objects.new("c", cam))
    sc.camera = co
    return co


def main():
    out = sys.argv[1]
    scale = float(sys.argv[2]) if len(sys.argv) > 2 else 0.5
    os.makedirs(out, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    cam = scene_setup(scale)
    kid = Kid()
    tgt = Vector((0, 0, 0.16))
    for name, face in EMOTIONS.items():
        kid.set_face(**face)
        pos = Vector((0.12, -0.75, 0.2)) if name != "smug" else Vector((0.2, -0.72, 0.2))
        cam.location = pos
        cam.rotation_euler = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
        cam.data.dof.focus_distance = (tgt - pos).length - 0.1
        bpy.context.scene.render.filepath = os.path.join(out, name + ".png")
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
