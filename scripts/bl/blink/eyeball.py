"""Big cut-away eyeball for 'What if you stopped blinking for 24 hours?'
Sclera, iris, pupil, cornea dome, tear film (breaks apart), upper eyelid, cracks, cloudiness, bacteria.
Every look-change is driven by Value nodes so a frame only sets numbers."""
import math, random
import bpy, bmesh
from mathutils import Vector, Matrix

R = math.radians


def _val(nt, label, v=0.0):
    n = nt.nodes.new("ShaderNodeValue")
    n.label = label
    n.outputs[0].default_value = v
    return n


def _new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, m.node_tree, m.node_tree.nodes["Principled BSDF"]


def _ramp(nt, src, a, b, ca=(0, 0, 0, 1), cb=(1, 1, 1, 1)):
    r = nt.nodes.new("ShaderNodeValToRGB")
    r.color_ramp.elements[0].position = a
    r.color_ramp.elements[0].color = ca
    r.color_ramp.elements[1].position = b
    r.color_ramp.elements[1].color = cb
    nt.links.new(src, r.inputs[0])
    return r


def _math(nt, op, a, b=None, clamp=False):
    n = nt.nodes.new("ShaderNodeMath")
    n.operation = op
    n.use_clamp = clamp
    for i, x in enumerate((a, b)):
        if x is None:
            continue
        if isinstance(x, (int, float)):
            n.inputs[i].default_value = x
        else:
            nt.links.new(x, n.inputs[i])
    return n.outputs[0]


def _mix(nt, fac, a, b):
    n = nt.nodes.new("ShaderNodeMix")
    n.data_type = "RGBA"
    for sock, x in ((n.inputs["Factor"], fac), (n.inputs[6], a), (n.inputs[7], b)):
        if isinstance(x, tuple):
            sock.default_value = x
        elif isinstance(x, (int, float)):
            sock.default_value = x
        else:
            nt.links.new(x, sock)
    return n.outputs[2]


def _iris_color(nt, co, r):
    """procedural green iris + pupil in eye object space (front = -Y); returns (colour, iris mask)"""
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(co.outputs["Object"], sep.inputs[0])
    rad = _math(nt, "POWER", _math(nt, "ADD", _math(nt, "POWER", sep.outputs["X"], 2), _math(nt, "POWER", sep.outputs["Z"], 2)), 0.5)
    ang = _math(nt, "ARCTAN2", sep.outputs["Z"], sep.outputs["X"])
    # radial fibres
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 2.0
    n.inputs["Detail"].default_value = 8
    cmb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(_math(nt, "MULTIPLY", ang, 9.0), cmb.inputs[0])
    nt.links.new(_math(nt, "MULTIPLY", rad, 6.0), cmb.inputs[1])
    nt.links.new(cmb.outputs[0], n.inputs["Vector"])
    fib = _ramp(nt, n.outputs["Fac"], 0.3, 0.75).outputs[0]
    inner = _mix(nt, fib, (0.16, 0.36, 0.1, 1), (0.48, 0.62, 0.22, 1))
    ring = _ramp(nt, rad, 0.17, 0.23).outputs[0]      # dark limbal ring at the edge
    col = _mix(nt, ring, inner, (0.04, 0.08, 0.04, 1))
    warm = _ramp(nt, rad, 0.07, 0.12, (1, 1, 1, 1), (0, 0, 0, 1)).outputs[0]  # golden collarette near the pupil
    col = _mix(nt, _math(nt, "MULTIPLY", warm, 0.6), col, (0.62, 0.48, 0.15, 1))
    pupil = _ramp(nt, rad, 0.072, 0.078, (1, 1, 1, 1), (0, 0, 0, 1)).outputs[0]
    col = _mix(nt, pupil, col, (0.005, 0.005, 0.006, 1))
    mask = _ramp(nt, rad, 0.236, 0.242, (1, 1, 1, 1), (0, 0, 0, 1)).outputs[0]
    front = _math(nt, "LESS_THAN", sep.outputs["Y"], 0.0)
    return col, _math(nt, "MULTIPLY", mask, front)


def _clear_glass(nt, tint=(1, 1, 1, 1), rough=0.02, ior=1.4, emit=None):
    """cheap 'glass': transparent + fresnel-weighted gloss (no refraction) -> (shader output, glossy node)"""
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = tint
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Roughness"].default_value = rough
    fr = nt.nodes.new("ShaderNodeFresnel")
    fr.inputs["IOR"].default_value = ior
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(fr.outputs[0], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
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
    return out, gl


class Eyeball:
    """eyeball of radius RAD centred at loc, looking at -Y"""
    RAD = 0.5

    def __init__(self, loc=(0, 0, 1.25)):
        self.loc = Vector(loc)
        self.root = bpy.data.objects.new("eyeroot", None)
        bpy.context.scene.collection.objects.link(self.root)
        self.root.location = self.loc
        self.v = {}
        self._sclera()
        self._cornea()
        self._film()
        self._lid()
        self._bacteria()
        for o in self.root.children_recursive:
            o.visible_shadow = False

    # -------------------------------------------------- parts
    def _obj(self, name, mesh_fn, mat_):
        bm = bmesh.new()
        mesh_fn(bm)
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        for p in me.polygons:
            p.use_smooth = True
        o = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(o)
        o.parent = self.root
        o.data.materials.append(mat_)
        return o

    def _sclera(self):
        m, nt, b = _new_mat("sclera")
        co = nt.nodes.new("ShaderNodeTexCoord")
        # blood vessels: thin noisy lines that start at the back and reach for the iris
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = 3.5
        n.inputs["Detail"].default_value = 6
        n.inputs["Distortion"].default_value = 0.6
        nt.links.new(co.outputs["Object"], n.inputs["Vector"])
        w = nt.nodes.new("ShaderNodeTexWave")
        w.wave_type = "BANDS"
        w.bands_direction = "Z"
        w.inputs["Scale"].default_value = 2.2
        w.inputs["Distortion"].default_value = 14
        w.inputs["Detail"].default_value = 5
        nt.links.new(co.outputs["Object"], w.inputs["Vector"])
        lines = _ramp(nt, w.outputs["Fac"], 0.0, 0.07, (1, 1, 1, 1), (0, 0, 0, 1)).outputs[0]  # 1 on the thin line
        # vessels are strong at the back (y>0), fade towards the cornea (y<0)
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(co.outputs["Object"], sep.inputs[0])
        back = _ramp(nt, sep.outputs["Y"], -0.42, 0.1).outputs[0]
        red = _val(nt, "red", 0.0)
        self.v["red"] = red
        reach = _math(nt, "ADD", back, _math(nt, "MULTIPLY", red.outputs[0], 0.8))
        vess = _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", lines, reach, True), _math(nt, "ADD", red.outputs[0], 0.35), True)
        base = _mix(nt, _ramp(nt, n.outputs["Fac"], 0.3, 0.75).outputs[0], (0.93, 0.9, 0.88, 1), (0.98, 0.95, 0.94, 1))
        pink = _mix(nt, _math(nt, "MULTIPLY", red.outputs[0], 0.55), base, (0.95, 0.55, 0.52, 1))
        col = _mix(nt, vess, pink, (0.62, 0.05, 0.06, 1))
        icol, imask = _iris_color(nt, co, self.RAD)
        col = _mix(nt, imask, col, icol)
        nt.links.new(col, b.inputs["Base Color"])
        dry = _val(nt, "dry", 0.0)
        self.v["sdry"] = dry
        nt.links.new(_math(nt, "ADD", _math(nt, "MULTIPLY", dry.outputs[0], 0.45), 0.18), b.inputs["Roughness"])
        r = self.RAD

        def mesh(bm):
            bmesh.ops.create_uvsphere(bm, u_segments=128, v_segments=96, radius=r)
        self.sclera = self._obj("sclera", mesh, m)

    def _cornea(self):
        r = self.RAD
        m, nt, b = _new_mat("cornea")
        b.inputs["Base Color"].default_value = (1, 1, 1, 1)
        b.inputs["Roughness"].default_value = 0.02
        b.inputs["Transmission Weight"].default_value = 1.0
        b.inputs["IOR"].default_value = 1.376
        cloud = _val(nt, "cloud", 0.0)
        crack = _val(nt, "crack", 0.0)
        dry = _val(nt, "cdry", 0.0)
        self.v.update(cloud=cloud, crack=crack, cdry=dry)
        glass, gl = _clear_glass(nt, rough=0.02, ior=1.45)
        nt.links.new(_math(nt, "ADD", _math(nt, "MULTIPLY", dry.outputs[0], 0.35), 0.02), gl.inputs["Roughness"])
        milky = nt.nodes.new("ShaderNodeBsdfPrincipled")
        milky.inputs["Base Color"].default_value = (0.86, 0.88, 0.9, 1)
        milky.inputs["Roughness"].default_value = 0.5
        co = nt.nodes.new("ShaderNodeTexCoord")
        cn = nt.nodes.new("ShaderNodeTexNoise")
        cn.inputs["Scale"].default_value = 4.0
        cn.inputs["Detail"].default_value = 5
        nt.links.new(co.outputs["Object"], cn.inputs["Vector"])
        cloud_fac = _math(nt, "MULTIPLY", cloud.outputs[0], _math(nt, "ADD", _math(nt, "MULTIPLY", cn.outputs["Fac"], 0.5), 0.6), True)
        mix = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(cloud_fac, mix.inputs[0])
        nt.links.new(glass, mix.inputs[1])
        nt.links.new(milky.outputs[0], mix.inputs[2])
        # cracks: voronoi edges, revealed by a noise mask as 'crack' grows
        vor = nt.nodes.new("ShaderNodeTexVoronoi")
        vor.feature = "DISTANCE_TO_EDGE"
        vor.inputs["Scale"].default_value = 9.0
        vor.inputs["Randomness"].default_value = 1.0
        vn = nt.nodes.new("ShaderNodeTexNoise")
        vn.inputs["Scale"].default_value = 3.0
        nt.links.new(co.outputs["Object"], vn.inputs["Vector"])
        warp = nt.nodes.new("ShaderNodeVectorMath")
        warp.operation = "ADD"
        sc = nt.nodes.new("ShaderNodeVectorMath")
        sc.operation = "SCALE"
        sc.inputs["Scale"].default_value = 0.08
        nt.links.new(vn.outputs["Color"], sc.inputs[0])
        nt.links.new(co.outputs["Object"], warp.inputs[0])
        nt.links.new(sc.outputs[0], warp.inputs[1])
        nt.links.new(warp.outputs[0], vor.inputs["Vector"])
        line = _ramp(nt, vor.outputs["Distance"], 0.0, 0.035, (1, 1, 1, 1), (0, 0, 0, 1)).outputs[0]
        mn = nt.nodes.new("ShaderNodeTexNoise")
        mn.inputs["Scale"].default_value = 2.2
        nt.links.new(co.outputs["Object"], mn.inputs["Vector"])
        # mask: noise below (crack*0.75) shows lines
        thr = _math(nt, "MULTIPLY", crack.outputs[0], 0.5)
        mask = _math(nt, "LESS_THAN", _math(nt, "SUBTRACT", mn.outputs["Fac"], 0.2), thr)
        cl = _math(nt, "MULTIPLY", line, mask, True)
        crk = nt.nodes.new("ShaderNodeBsdfPrincipled")
        crk.inputs["Base Color"].default_value = (0.35, 0.06, 0.04, 1)
        crk.inputs["Roughness"].default_value = 0.8
        mix2 = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(cl, mix2.inputs[0])
        nt.links.new(mix.outputs[0], mix2.inputs[1])
        nt.links.new(crk.outputs[0], mix2.inputs[2])
        nt.links.new(mix2.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
        cr = r * 0.52   # dome base radius
        h = r * 0.2     # dome height above the sclera opening

        def mesh(bm):
            # spherical cap through the sclera opening, bulging forward
            base_y = -r * 0.84
            R0 = (cr * cr + h * h) / (2 * h)
            seg, rings = 96, 24
            verts = []
            top = bm.verts.new((0, base_y - h, 0))
            prev = None
            for i in range(1, rings + 1):
                a = math.asin(min(1.0, cr / R0)) * i / rings
                ring = []
                for j in range(seg):
                    t = 2 * math.pi * j / seg
                    rr = R0 * math.sin(a)
                    y = base_y - h + R0 * (1 - math.cos(a))
                    ring.append(bm.verts.new((rr * math.cos(t), y, rr * math.sin(t))))
                if prev is None:
                    for j in range(seg):
                        bm.faces.new((top, ring[(j + 1) % seg], ring[j]))
                else:
                    for j in range(seg):
                        bm.faces.new((prev[j], prev[(j + 1) % seg], ring[(j + 1) % seg], ring[j]))
                prev = ring
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        self.cornea = self._obj("cornea", mesh, m)
        sol = self.cornea.modifiers.new("sol", "SOLIDIFY")
        sol.thickness = 0.012
        sol.offset = 1
        self.cornea_R0 = (cr * cr + h * h) / (2 * h)
        self.cornea_tip = Vector((0, -r * 0.84 - h, 0))

    def _film(self):
        """tear film: thin glossy shell over the front; 'gap' eats it away in patches; 'cover' reveals it top->down"""
        r = self.RAD
        m, nt, b = _new_mat("film")
        b.inputs["Base Color"].default_value = (0.3, 0.62, 1.0, 1)
        b.inputs["Roughness"].default_value = 0.0
        b.inputs["Transmission Weight"].default_value = 0.82
        b.inputs["Emission Color"].default_value = (0.35, 0.7, 1.0, 1)
        b.inputs["Emission Strength"].default_value = 0.12
        b.inputs["IOR"].default_value = 1.33
        b.inputs["Coat Weight"].default_value = 1.0
        b.inputs["Coat Roughness"].default_value = 0.0
        gap = _val(nt, "gap", 0.0)
        cover = _val(nt, "cover", 1.0)
        self.v.update(gap=gap, cover=cover)
        co = nt.nodes.new("ShaderNodeTexCoord")
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = 2.4
        n.inputs["Detail"].default_value = 3
        nt.links.new(co.outputs["Object"], n.inputs["Vector"])
        hole = _math(nt, "LESS_THAN", _math(nt, "SUBTRACT", n.outputs["Fac"], 0.18), _math(nt, "MULTIPLY", gap.outputs[0], 0.7))
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(co.outputs["Object"], sep.inputs[0])
        # cover: 1 = whole shell, 0 = nothing; boundary sweeps from the top (z=+r) down to z=-r
        edge = _math(nt, "SUBTRACT", r, _math(nt, "MULTIPLY", cover.outputs[0], 2.1 * r))
        shown = _math(nt, "GREATER_THAN", sep.outputs["Z"], edge)
        alpha = _math(nt, "MULTIPLY", shown, _math(nt, "SUBTRACT", 1.0, hole), True)
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mx = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(alpha, mx.inputs[0])
        nt.links.new(tr.outputs[0], mx.inputs[1])
        film, _ = _clear_glass(nt, tint=(0.72, 0.86, 1.0, 1), rough=0.0, ior=1.5, emit=((0.35, 0.7, 1.0, 1), 0.06))
        nt.links.new(film, mx.inputs[2])
        nt.links.new(mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])

        def mesh(bm):
            bmesh.ops.create_uvsphere(bm, u_segments=128, v_segments=96, radius=r)
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y > -r * 0.15], context="VERTS")
            for v in bm.verts:
                v.co = self.surface(v.co.x, v.co.z, 0.006)
        self.film = self._obj("film", mesh, m)

    def _lid(self):
        """upper eyelid: skin shell hinged at the eye centre; rotation 0 = closed, -105 deg = open (behind/above)"""
        r = self.RAD
        m, nt, b = _new_mat("lid")
        b.inputs["Base Color"].default_value = (0.92, 0.6, 0.5, 1)
        b.inputs["Roughness"].default_value = 0.5
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = 60
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.08
        nt.links.new(n.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs[0], b.inputs["Normal"])
        rr = r * 1.12

        def mesh(bm):
            # half shell covering the front (y<0) of the eye; its free edge lies on z=0 plane... rotated so edge sweeps
            bmesh.ops.create_uvsphere(bm, u_segments=192, v_segments=96, radius=rr)
            # clean planar cuts (deleting verts leaves a staircase edge)
            g = bm.verts[:] + bm.edges[:] + bm.faces[:]
            bmesh.ops.bisect_plane(bm, geom=g, plane_co=(0, 0, 0), plane_no=(0, 0, -1), clear_outer=True)
            g = bm.verts[:] + bm.edges[:] + bm.faces[:]
            bmesh.ops.bisect_plane(bm, geom=g, plane_co=(0, rr * 0.35, 0), plane_no=(0, 1, 0), clear_outer=True)
        self.lid = self._obj("lid", mesh, m)
        sol = self.lid.modifiers.new("sol", "SOLIDIFY")
        sol.thickness = 0.07
        sol.offset = 1.0  # grow outward so the inner face never cuts the cornea (jagged edges)
        bev = self.lid.modifiers.new("bev", "BEVEL")
        bev.width = 0.02
        bev.segments = 3
        bev.limit_method = "ANGLE"
        # lower lid: fixed, covers the bottom
        def mesh2(bm):
            bmesh.ops.create_uvsphere(bm, u_segments=192, v_segments=96, radius=rr)
            g = bm.verts[:] + bm.edges[:] + bm.faces[:]
            bmesh.ops.bisect_plane(bm, geom=g, plane_co=(0, 0, -r * 0.62), plane_no=(0, 0, 1), clear_outer=True)
            g = bm.verts[:] + bm.edges[:] + bm.faces[:]
            bmesh.ops.bisect_plane(bm, geom=g, plane_co=(0, rr * 0.35, 0), plane_no=(0, 1, 0), clear_outer=True)
        self.lid2 = self._obj("lid2", mesh2, m)
        sol = self.lid2.modifiers.new("sol", "SOLIDIFY")
        sol.thickness = 0.07
        sol.offset = 1.0
        self.set_lid(0.0)

    def set_lid(self, closed):
        """closed 0 = open, 1 = fully closed"""
        # closed: edge at z=-0.62r ... rotate the half shell about X. Rotation +a tilts the free edge (z=0, front) down
        open_a, closed_a = R(-68), R(52)
        self.lid.rotation_euler = (open_a + (closed_a - open_a) * closed, 0, 0)

    def _bacteria(self):
        m, nt, b = _new_mat("bact")
        b.inputs["Base Color"].default_value = (0.12, 0.55, 0.08, 1)
        b.inputs["Roughness"].default_value = 0.35
        b.inputs["Emission Color"].default_value = (0.2, 0.8, 0.1, 1)
        b.inputs["Emission Strength"].default_value = 0.15
        m2, nt2, b2 = _new_mat("bact2")
        b2.inputs["Base Color"].default_value = (0.45, 0.08, 0.6, 1)
        b2.inputs["Roughness"].default_value = 0.35
        b2.inputs["Emission Color"].default_value = (0.7, 0.3, 0.9, 1)
        b2.inputs["Emission Strength"].default_value = 0.12
        rnd = random.Random(7)
        self.bact = []
        for i in range(18):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.022, segments=16, ring_count=8)
            o = bpy.context.object
            o.name = "bact"
            o.scale = (1.0, 1.0, 2.2 if i % 3 else 1.0)
            o.data.materials.append(m if i % 4 else m2)
            for p in o.data.polygons:
                p.use_smooth = True
            o.parent = self.root
            # start outside the eye edge, travel toward a point on the cornea
            a0 = rnd.uniform(0, 2 * math.pi)
            a1 = a0 + rnd.uniform(-0.6, 0.6)
            self.bact.append(dict(o=o, a0=a0, r0=rnd.uniform(0.62, 0.8), a1=a1, r1=rnd.uniform(0.2, 0.46),
                                  t0=rnd.uniform(0.0, 0.5), sp=rnd.uniform(0.7, 1.2), ph=rnd.uniform(0, 6.28),
                                  el=2.2 if i % 3 else 1.0))
            o.scale = (1, 1, 1)
            o.hide_render = True

    def surface(self, x, z, lift=0.012):
        """point on the front surface (cornea or sclera) at local x,z (eye-space), slightly lifted"""
        r = self.RAD
        d = math.hypot(x, z)
        cr = r * 0.52
        if d < cr:
            R0 = self.cornea_R0
            cy = self.cornea_tip.y + R0  # sphere centre of the cap
            y = cy - math.sqrt(max(R0 * R0 - d * d, 0.0))
            n = Vector((x, y - cy, z)).normalized()
            return Vector((x, y, z)) + n * (lift + 0.012)
        y = -math.sqrt(max(r * r - d * d, 0.0))
        n = Vector((x, y, z)).normalized()
        return Vector((x, y, z)) + n * lift

    def set_bacteria(self, k, t):
        """k: 0 none .. 1 all arrived; t: time for wiggle"""
        r = self.RAD
        for bdat in self.bact:
            o = bdat["o"]
            u = max(0.0, min(1.0, (k * 1.6 - bdat["t0"]) * bdat["sp"]))
            o.hide_render = u <= 0.0
            if u <= 0:
                continue
            def at(uu):
                a = bdat["a0"] + (bdat["a1"] - bdat["a0"]) * uu + 0.12 * math.sin(t * 2.5 + bdat["ph"])
                rad = (bdat["r0"] + (bdat["r1"] - bdat["r0"]) * uu) * r
                return self.surface(rad * math.cos(a), rad * math.sin(a), 0.02)
            p = at(u)
            d = (at(min(u + 0.02, 1.0)) - at(max(u - 0.02, 0.0)))
            if d.length < 1e-6:
                d = Vector((0, 0, 1))
            z = d.normalized()
            n = (p - Vector((0, 0, 0))).normalized()
            x = n.cross(z).normalized()
            y = z.cross(x)
            o.location = p
            o.rotation_euler = Matrix((x, y, z)).transposed().to_euler()
            o.rotation_euler.z += 0.0
            s = min(1.0, u * 4)
            o.scale = (s, s, s * bdat["el"])

    def set(self, **kw):
        for k, v in kw.items():
            self.v[k].outputs[0].default_value = v

    def look(self, yaw=0.0, pitch=0.0):
        """turn the globe (sclera, iris, cornea, film, bacteria) - lids stay"""
        for o in (self.sclera, self.cornea, self.film):
            o.rotation_euler = (R(pitch), 0, R(yaw))
