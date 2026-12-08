"""'How long are your blood vessels?' - realistic man with an x-ray vessel network, the vessel laid out across the land,
wrapped around the Earth, red cells squeezing through a capillary, beating heart (transparent film, 24 fps).
usage: python3 vein.py <outdir> <from_frame> <to_frame> [scale] [samples]
       python3 vein.py <outdir> <t1,t2,...> [scale] [samples]
"""
import sys, os, math, random, importlib.util
import bpy, bmesh
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "lie"))
sys.path.insert(0, os.path.join(HERE, "..", "real"))
_spec = importlib.util.spec_from_file_location("K", os.path.join(HERE, "..", "knuckle", "shots.py"))
K = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(K)
from lib import lerp, clamp, ease, eout, span, keys, C, mat, assign, sphere, cyl, Cam, reset, sun, area, render_setup

FPS = 24
END = 29.0
R = math.radians
HEART = Vector((0.035, -0.07, 1.31))


def blink(t, seed=0):
    rnd = random.Random(seed)
    tb = 0.5 + rnd.random()
    while tb < END:
        if tb <= t < tb + 0.13:
            return 1.0
        tb += 2.0 + rnd.random() * 1.8
    return 0.0


def idle(t, amt=1.0):
    """small living motion: breathing, weight shift, head drift"""
    b = math.sin(t * 2 * math.pi / 3.6)
    s = math.sin(t * 2 * math.pi / 5.3)
    sw = 1.5 * math.sin(t * 2 * math.pi / 3.6 + 0.5) * amt
    d = {"upperarm01__L": (sw, 0, 0), "upperarm01__R": (-sw * 0.8, 0, 0)}
    d.update({"spine03": (1.2 * b * amt, 0, 1.5 * s * amt), "spine01": (0.8 * b * amt, 0, 0),
            "spine05": (0, 1.2 * s * amt, 0), "neck01": (1.5 * math.sin(t * 1.1) * amt, 0, 2.0 * math.sin(t * 0.7 + 1) * amt),
            "head": (1.5 * math.sin(t * 0.9 + 2) * amt, 1.2 * math.sin(t * 0.6) * amt, 2.5 * math.sin(t * 0.5 + 0.4) * amt)})
    return d


def rest_arms(extra=None):
    """arms hanging relaxed at the sides (the rest pose has the forearms pointing forward)"""
    d = {"upperarm01__L": (2, 0, -33), "upperarm01__R": (2, 0, 33), "lowerarm01__L": (-32, 0, -6), "lowerarm01__R": (-32, 0, 6)}
    for side in ("L", "R"):
        for i in (2, 3, 4, 5):
            d[f"finger{i}-1__{side}"] = (18 * (0.6 + 0.12 * i), 0, 0)
            d[f"finger{i}-2__{side}"] = (18 * (0.9 + 0.12 * i), 0, 0)
            d[f"finger{i}-3__{side}"] = (18 * 0.6, 0, 0)
        d[f"finger1-2__{side}"] = (7, 0, 0)
    if extra:
        d.update(extra)
    return d


def merge(*ds):
    out = {}
    for d in ds:
        for k, v in d.items():
            if k in out:
                out[k] = tuple(a + b for a, b in zip(out[k], v))
            else:
                out[k] = v
    return out


def ground(scale=30000.0):
    """green grass ground that fades into the sky colour far away"""
    bpy.ops.mesh.primitive_plane_add(size=scale, location=(0, 0, 0))
    g = bpy.context.object
    m = bpy.data.materials.new("grass")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.9
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 0.6
    nz.inputs["Detail"].default_value = 6
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = C("#4f9a3a")
    ramp.color_ramp.elements[1].color = C("#7cc152")
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    # distance haze
    ln = nt.nodes.new("ShaderNodeVectorMath")
    ln.operation = "LENGTH"
    nt.links.new(tc.outputs["Object"], ln.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 14
    mr.inputs["From Max"].default_value = 260
    nt.links.new(ln.outputs["Value"], mr.inputs["Value"])
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.inputs[7].default_value = C("#a9d9ef")
    nt.links.new(mr.outputs["Result"], mx.inputs["Factor"])
    nt.links.new(ramp.outputs["Color"], mx.inputs[6])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    ms = nt.nodes.new("ShaderNodeMixShader")
    outn = nt.nodes["Material Output"]
    nt.links.new(mr.outputs["Result"], ms.inputs["Fac"])
    nt.links.new(b.outputs[0], ms.inputs[1])
    nt.links.new(tr.outputs[0], ms.inputs[2])
    nt.links.new(ms.outputs[0], outn.inputs["Surface"])
    g.data.materials.append(m)
    return g


def people_scene(scale, samples):
    K.base_setup(scale, samples)
    sun((-2.5, -2.5, 4), 4.5, (1, 0.95, 0.88), 3)
    area((2.5, -2.5, 1.8), (0, 0, 1.3), 80, 2.5)
    area((0.5, 3, 2.2), (0, 0, 1.2), 300, 2, (0.85, 0.92, 1))
    ground()


# ---------------------------------------------------------------- vessels
def vessel_mats():
    out = {}
    for name, col, em in (("artery", "#e0222c", 1.6), ("vein", "#2f5fe0", 1.3)):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        for n in list(nt.nodes):
            nt.nodes.remove(n)
        o = nt.nodes.new("ShaderNodeOutputMaterial")
        p = nt.nodes.new("ShaderNodeBsdfPrincipled")
        p.inputs["Base Color"].default_value = C(col)
        p.inputs["Roughness"].default_value = 0.35
        p.inputs["Emission Color"].default_value = C(col)
        # emission = em * (reveal mask) * (1 + pulse)
        tc = nt.nodes.new("ShaderNodeTexCoord")
        tc.object = bpy.data.objects.get("heart_ref")
        ln = nt.nodes.new("ShaderNodeVectorMath")
        ln.operation = "LENGTH"
        nt.links.new(tc.outputs["Object"], ln.inputs[0])
        rv = nt.nodes.new("ShaderNodeValue")
        rv.name = "reveal"
        rv.outputs[0].default_value = 5.0
        pt = nt.nodes.new("ShaderNodeValue")
        pt.name = "pulse_t"
        pa = nt.nodes.new("ShaderNodeValue")
        pa.name = "pulse_amt"

        def M(op, a, b=None, v=None):
            n = nt.nodes.new("ShaderNodeMath")
            n.operation = op
            nt.links.new(a, n.inputs[0])
            if b is not None:
                nt.links.new(b, n.inputs[1])
            if v is not None:
                n.inputs[1].default_value = v
            return n.outputs[0]
        vis = M("LESS_THAN", ln.outputs["Value"], rv.outputs[0])
        wave = M("SUBTRACT", M("MULTIPLY", ln.outputs["Value"], v=9.0), pt.outputs[0])
        pulse = M("POWER", M("MULTIPLY", M("ADD", M("SINE", wave), v=1.0), v=0.5), v=6.0)
        strength = M("MULTIPLY", M("ADD", M("MULTIPLY", pulse, pa.outputs[0]), v=1.0), v=em)
        nt.links.new(strength, p.inputs["Emission Strength"])
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mix = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(vis, mix.inputs["Fac"])
        nt.links.new(tr.outputs[0], mix.inputs[1])
        nt.links.new(p.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], o.inputs["Surface"])
        out[name] = m
    return out


def set_vessels(mats, reveal=5.0, pulse_t=0.0, pulse_amt=0.0):
    for m in mats.values():
        nt = m.node_tree
        nt.nodes["reveal"].outputs[0].default_value = reveal
        nt.nodes["pulse_t"].outputs[0].default_value = pulse_t
        nt.nodes["pulse_amt"].outputs[0].default_value = pulse_amt


CHAINS = [  # (bones in order, trunk radius at start, at end)
    (["spine02", "spine03", "spine04", "spine05"], 0.011, 0.01),
    (["pelvis.L", "upperleg01.L", "upperleg02.L", "lowerleg01.L", "lowerleg02.L", "foot.L"], 0.008, 0.0035),
    (["pelvis.R", "upperleg01.R", "upperleg02.R", "lowerleg01.R", "lowerleg02.R", "foot.R"], 0.008, 0.0035),
    (["spine01", "neck01", "neck02", "neck03", "head"], 0.007, 0.004),
    (["clavicle.L", "shoulder01.L", "upperarm01.L", "upperarm02.L", "lowerarm01.L", "lowerarm02.L", "wrist.L"], 0.006, 0.0028),
    (["clavicle.R", "shoulder01.R", "upperarm01.R", "upperarm02.R", "lowerarm01.R", "lowerarm02.R", "wrist.R"], 0.006, 0.0028),
]


def build_vessels(rig, mats, seed=3):
    """one curve object per bone and type, parented to the bone so the network follows the pose"""
    bpy.context.view_layer.update()
    rnd = random.Random(seed)
    objs = []
    for bones, r0, r1 in CHAINS:
        n = len(bones)
        for i, bn in enumerate(bones):
            pb = rig.pose.bones[bn]
            h = rig.matrix_world @ pb.head
            t = rig.matrix_world @ pb.tail
            ra = lerp(r0, r1, i / n)
            rb = lerp(r0, r1, (i + 1) / n)
            for kind, off in (("artery", Vector((0.006, -0.012, 0))), ("vein", Vector((-0.008, 0.006, 0)))):
                cu = bpy.data.curves.new(kind, "CURVE")
                cu.dimensions = "3D"
                cu.bevel_depth = 1.0
                cu.bevel_resolution = 2
                cu.use_fill_caps = True
                o_side = off.copy()
                if bn.endswith(".R"):
                    o_side.x = -o_side.x
                # trunk: wiggly, subdivided
                L = (t - h).length
                axis = (t - h).normalized() if L > 1e-4 else Vector((0, 0, 1))
                perp = axis.cross(Vector((0, -1, 0)))
                perp = perp.normalized() if perp.length > 1e-4 else Vector((1, 0, 0))
                ph = rnd.uniform(0, 6.28)
                n_sub = max(2, int(L / 0.03))
                sp = cu.splines.new("POLY")
                sp.points.add(n_sub)
                sag = Vector((0, 0, -0.025)) if bn.startswith("pelvis") else Vector((0, 0, 0))
                for j in range(n_sub + 1):
                    u = j / n_sub
                    wig = perp * 0.0035 * math.sin(ph + u * L * 60) if 0 < j < n_sub else Vector((0, 0, 0))
                    p = h.lerp(t, u) + o_side + wig + sag * math.sin(math.pi * u)
                    sp.points[j].co = (*p, 1)
                    sp.points[j].radius = lerp(ra, rb, u) * (0.85 if kind == "vein" else 1.0)

                def twig(p0, d, rr, seg, depth):
                    pts = [p0]
                    for _ in range(3):
                        d = (d + Vector((rnd.uniform(-0.5, 0.5), rnd.uniform(-0.5, 0.5), rnd.uniform(-0.5, 0.5)))).normalized()
                        pts.append(pts[-1] + d * seg)
                        seg *= 0.8
                    s2 = cu.splines.new("POLY")
                    s2.points.add(len(pts) - 1)
                    for j, q in enumerate(pts):
                        s2.points[j].co = (*q, 1)
                        s2.points[j].radius = rr * (1 - 0.6 * j / (len(pts) - 1))
                    if depth < 1:
                        for _ in range(rnd.randint(1, 2)):
                            jj = rnd.randint(1, len(pts) - 2)
                            nd = (d + Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)))).normalized()
                            twig(pts[jj], nd, rr * 0.55, seg * 0.9, depth + 1)
                dens = 2.2 if bn in ("head", "neck03", "neck02", "spine02", "spine01") else 1.0
                for k in range(int(L * (45 if kind == "artery" else 30) * dens) + 1):
                    u = rnd.random()
                    p0 = h.lerp(t, u) + o_side
                    side = axis.cross(Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)))).normalized()
                    d = (side * 0.6 + axis * rnd.uniform(-0.3, 1.0)).normalized()
                    twig(p0, d, lerp(ra, rb, u) * 0.45, rnd.uniform(0.012, 0.024), 0)
                # ribs: arcs around the chest from the spine; scalp branches on the head
                arcs = []
                if False:
                    for uu in (0.3, 0.8):
                        c0 = h.lerp(t, uu)
                        for sx in (-1, 1):
                            arcs.append([c0 + Vector((sx * 0.125 * math.cos(R(f)), -0.085 * math.sin(R(f)) + 0.02, -0.01 * f / 70))
                                         for f in range(-50, 75, 12)])
                if False:
                    c0 = h.lerp(t, 0.45)
                    for az in range(-150, 151, 30):
                        arcs.append([c0 + Vector((0.08 * math.sin(R(az)) * math.sin(R(e)), -0.088 * math.cos(R(az)) * math.sin(R(e)), 0.1 * math.cos(R(e))))
                                     for e in range(120, 35, -12)])
                for arc in arcs:
                    s3 = cu.splines.new("POLY")
                    s3.points.add(len(arc) - 1)
                    sh = o_side * 0.3
                    for j, q in enumerate(arc):
                        s3.points[j].co = (*(q + sh), 1)
                        s3.points[j].radius = 0.0022 * (1 - 0.5 * j / len(arc)) * (0.85 if kind == "vein" else 1.0)
                o = bpy.data.objects.new(kind + "_" + bn, cu)
                bpy.context.scene.collection.objects.link(o)
                o.data.materials.append(mats[kind])
                o.parent = rig
                o.parent_type = "BONE"
                o.parent_bone = bn
                bpy.context.view_layer.update()
                o.matrix_world = Matrix.Identity(4)
                objs.append(o)
    return objs


def xray(rig_objs):
    """insert a transparency mix in front of every material output on the person; returns setter"""
    mixes = []
    done = set()
    for ob in rig_objs:
        for sl in ob.material_slots:
            m = sl.material
            if not m or m.name in done or not m.use_nodes:
                continue
            done.add(m.name)
            nt = m.node_tree
            outn = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output), None)
            if outn is None or not outn.inputs["Surface"].is_linked:
                continue
            src = outn.inputs["Surface"].links[0].from_socket
            tr = nt.nodes.new("ShaderNodeBsdfTransparent")
            mx = nt.nodes.new("ShaderNodeMixShader")
            nt.links.new(src, mx.inputs[1])
            nt.links.new(tr.outputs[0], mx.inputs[2])
            nt.links.new(mx.outputs[0], outn.inputs["Surface"])
            mx.inputs["Fac"].default_value = 0.0
            mixes.append((m.name, mx))

    def setter(skin, clothes):
        for name, mx in mixes:
            low = name.lower()
            cl = any(k in low for k in ("suit", "shoe"))
            mx.inputs["Fac"].default_value = clothes if cl else skin
    return setter


def make_heart():
    import bpy as _b
    parts = []
    for loc, sc in (((-0.012, 0, 0.0), (0.03, 0.028, 0.036)), ((0.014, 0.004, 0.004), (0.028, 0.026, 0.034)),
                    ((0.0, 0.0, -0.03), (0.02, 0.02, 0.02))):
        o = sphere("hp", 1, loc, sc)
        parts.append(o)
    o = cyl("aorta", 0.008, 0.04, (-0.004, 0.006, 0.04))
    parts.append(o)
    bpy.ops.object.select_all(action="DESELECT")
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    bpy.ops.object.join()
    h = bpy.context.object
    rm = h.modifiers.new("rm", "REMESH")
    rm.mode = "VOXEL"
    rm.voxel_size = 0.0018
    bpy.ops.object.modifier_apply(modifier="rm")
    for p in h.data.polygons:
        p.use_smooth = True
    m = mat("heart", C("#c4161f"), 0.3, emit=1.2)
    h.data.materials.append(m)
    h.name = "heart"
    return h, m


# ---------------------------------------------------------------- shots
class Shot:
    t0 = t1 = 0
    kind = "man"


def make(cls, t0, t1, **kw):
    s = cls()
    s.t0, s.t1 = t0, t1
    for k, v in kw.items():
        setattr(s, k, v)
    return s


def build_man(self):
    ref = bpy.data.objects.new("heart_ref", None)
    bpy.context.scene.collection.objects.link(ref)
    ref.location = HEART
    self.h, self.body, self.rig = _man()
    self.rig.rotation_euler = (0, 0, R(-8))
    self.h.pose(self.rig, **rest_arms())
    bpy.context.view_layer.update()
    ref.parent = self.rig
    ref.parent_type = "BONE"
    ref.parent_bone = "spine02"
    ref.matrix_world = Matrix.Translation(self.rig.matrix_world @ HEART)
    self.vm = vessel_mats()
    self.vessels = build_vessels(self.rig, self.vm)
    self.ppl = [o for o in bpy.data.objects if o.type == "MESH" and o.parent is self.rig and o not in self.vessels]
    self.xr = xray(self.ppl)
    self.heart, self.heart_m = make_heart()
    self.heart.location = self.rig.matrix_world @ HEART
    self.heart.parent = self.rig
    self.heart.parent_type = "BONE"
    self.heart.parent_bone = "spine02"
    bpy.context.view_layer.update()
    self.heart.matrix_world = Matrix.Translation(ref.matrix_world.translation)
    self.hd = K.head_pt(self.rig)


def _man():
    import addon_utils
    addon_utils.enable("bl_ext.user_default.mpfb", default_set=True)
    import human
    from bl_ext.user_default.mpfb.services.faceservice import FaceService
    before = set(o for o in bpy.data.objects if o.type == "ARMATURE")
    body = human.make_person(gender=1.0, age=0.5, muscle=0.55, skin="young_caucasian_male2", hair="short04",
                             clothes=("male_casualsuit03", "shoes02"), eye_mat="brownlight")
    rig = [o for o in bpy.data.objects if o.type == "ARMATURE" and o not in before][0]
    FaceService.load_targets(body, load_microsoft_visemes=False, load_arkit_faceunits=True)
    FaceService.interpolate_targets(body)
    human.skin_detail(body)
    return human, body, rig


class Man(Shot):
    """0-3.4 x-ray reveal  |  3.4-9.9 the vessel laid out across the land  |  24.4-END heart pulse + amazed"""

    def build(self):
        people_scene(*self.rs)
        build_man(self)
        # the long vessel laid on the ground
        cu = bpy.data.curves.new("line", "CURVE")
        cu.dimensions = "3D"
        cu.bevel_depth = 0.02
        cu.bevel_resolution = 3
        cu.use_fill_caps = True
        sp = cu.splines.new("POLY")
        d = Vector((0.45, -1, 0)).normalized()
        pts = [HEART + Vector((0, -0.02, 0)), Vector((0.1, -0.15, 0.6)), Vector((0.2, -0.3, 0.03))]
        for k in range(1, 60):
            pts.append(Vector((0.2, -0.3, 0.03)) + d * (1.5 * (1.16 ** k)))
        sp.points.add(len(pts) - 1)
        for j, p in enumerate(pts):
            sp.points[j].co = (*p, 1)
            sp.points[j].radius = (1.0 + 0.06 * (p - pts[2]).length) if j > 1 else 0.6
        self.line = bpy.data.objects.new("line", cu)
        bpy.context.scene.collection.objects.link(self.line)
        self.line.data.materials.append(mat("linem", C("#e0222c"), 0.35, emit=1.4))
        self.line_pts = pts
        self.cum = [0.0]
        for a, b in zip(pts, pts[1:]):
            self.cum.append(self.cum[-1] + (b - a).length)
        cu.bevel_factor_mapping_end = "SPLINE"
        # distance signs
        self.signs = []
        for dist, txt in ((10, "10 m"), (1000, "1 km")):
            p = Vector((0.2, -0.3, 0.03)) + d * dist + Vector((0, 0, 0))
            sc = max(1.0, dist ** 0.62 / 2.5)
            pole = cyl("pole", 0.04 * sc, 2.4 * sc, p + Vector((0.6 * sc, 0, 1.2 * sc)))
            assign(pole, mat("polem", C("#f4f4f4"), 0.4))
            bpy.ops.object.text_add(location=p + Vector((0.6 * sc, 0, 2.7 * sc)))
            tx = bpy.context.object
            tx.data.body = txt
            tx.data.align_x = "CENTER"
            tx.data.size = 0.9 * sc
            tx.data.extrude = 0.06 * sc
            assign(tx, mat("signm", C("#ffffff"), 0.3, emit=0.6))
            self.signs.append((pole, tx, dist))

    def line_frac(self, dist):
        """bevel factor that shows the line up to `dist` metres from the man"""
        base = self.cum[2]
        tot = self.cum[-1]
        return clamp((base + dist) / tot)

    def frame(self, t, cam):
        h, b, r = self.h, self.body, self.rig
        bl = blink(t, 5)
        cam_tg = None
        if t < 3.4:  # x-ray reveal from the heart outward
            xr = ease(span(t, 0.5, 1.4))
            self.xr(0.72 * xr, 0.9 * xr)
            set_vessels(self.vm, reveal=0.02 + 1.4 * ease(span(t, 0.8, 2.4)), pulse_t=t * 8, pulse_amt=0.6)
            self.heart.hide_render = xr < 0.2
            self.line.hide_render = True
            h.pose(r, **merge(rest_arms(), idle(t), {"head": (8 * ease(span(t, 1.6, 2.2)), 0, 0)}))
            look = ease(span(t, 1.6, 2.2))
            h.face_all(b, eyeWide_=0.5 * look, browInnerUp=0.5 * look, eyeLookDown_=0.6 * look, jawOpen=0.08 * look,
                       mouthFunnel=0.2 * look, eyeBlink_=bl * (1 - look))
            hd = self.hd
            cam.set(keys(t, [(0, (0.15, -3.4, 1.25)), (3.4, (0.1, -2.6, 1.15))]), (0, 0, 1.0), lens=38, fstop=5.6, t=t)
            for p, tx, _ in self.signs:
                p.hide_render = tx.hide_render = True
            return
        if t < 9.9:  # the vessel shoots out of his chest and runs off across the land
            fade = ease(span(t, 5.6, 6.4))  # body stays x-ray while the vessels are pulled out
            self.xr(0.72 * (1 - fade), 0.9 * (1 - fade))
            set_vessels(self.vm, reveal=1.4 * (1 - ease(span(t, 3.5, 5.8))) + 0.001, pulse_t=t * 8, pulse_amt=0.6)
            self.heart.hide_render = fade > 0.8
            self.line.hide_render = False
            # metres of line already out (grows faster and faster)
            u = span(t, 3.5, 9.9)
            dist = 0.5 + (10 ** (u * 4.3)) * 0.9
            self.line.data.bevel_factor_end = self.line_frac(dist)
            h.pose(r, **merge(rest_arms({"head": (12, 0, -18 * ease(span(t, 4.0, 4.8)))}), idle(t)))
            h.face_all(b, eyeWide_=0.7, browInnerUp=0.6, browOuterUp_=0.4, jawOpen=0.12, eyeLookDown_=0.4,
                       eyeLookOutRight=0.3, eyeLookInLeft=0.3, eyeBlink_=bl)
            for p, tx, dd in self.signs:
                p.hide_render = tx.hide_render = dist < dd
            d = Vector((0.45, -1, 0)).normalized()
            if t < 6.5:
                cam.set(keys(t, [(3.4, (1.9, -3.9, 1.5)), (6.5, (2.6, -2.2, 2.6))]), Vector((0.2, -0.3, 0.9)).lerp(d * 9, ease(span(t, 4.2, 6.5))),
                        lens=30, fstop=8, t=t)
            elif t < 8.5:
                pos = keys(t, [(6.5, (6, -4, 9)), (8.5, (-20, 40, 180))])
                cam.set(pos, Vector((0, 0, 0)).lerp(d * 600, span(t, 6.5, 8.5)), lens=30, fstop=22, t=t, shake=0)
            else:
                pos = keys(t, [(8.5, (-20, 40, 180)), (9.9, (-60, 120, 520))])
                cam.set(pos, d * 900, lens=30, fstop=22, t=t, shake=0)
            # keep the land and the line readable when the camera climbs high
            hz = max(0.0, cam.obj.location.z)
            mr = [n for n in bpy.data.materials["grass"].node_tree.nodes if n.type == "MAP_RANGE"][0]
            mr.inputs["From Min"].default_value = max(14.0, hz * 0.8)
            mr.inputs["From Max"].default_value = max(260.0, hz * 7.0)
            self.line.data.bevel_depth = 0.02 * max(1.0, hz / 40.0)
            for p, tx, _ in self.signs:
                tx.rotation_euler = (Vector(cam.obj.location) - tx.location).to_track_quat("Z", "Y").to_euler()
            return
        # 24.4 -> END: heart beats, pulse runs through the network; he looks at his hands, amazed
        mr = [n for n in bpy.data.materials["grass"].node_tree.nodes if n.type == "MAP_RANGE"][0]
        mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 14.0, 260.0
        self.line.hide_render = True
        for p, tx, _ in self.signs:
            p.hide_render = tx.hide_render = True
        self.xr(0.72, 0.9)
        self.heart.hide_render = False
        beat = (t * 1.25) % 1.0
        pump = math.exp(-((beat - 0.1) / 0.06) ** 2) + 0.6 * math.exp(-((beat - 0.3) / 0.06) ** 2)
        self.heart.scale = (1 + 0.12 * pump,) * 3
        self.heart_m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 1.2 + 3 * pump
        set_vessels(self.vm, reveal=5, pulse_t=(t - 24.4) * 1.25 * 2 * math.pi * 1.0 + 0.0, pulse_amt=1.5)
        up = eout(span(t, 26.9, 27.5))
        p = rest_arms({"upperarm01__L": (lerp(2, 15, up), 0, lerp(-33, -36, up)), "upperarm01__R": (lerp(2, 15, up), 0, lerp(33, 36, up)),
                         "lowerarm01__L": (lerp(-32, 62, up), 0, lerp(-6, -8, up)), "lowerarm01__R": (lerp(-32, 62, up), 0, lerp(6, 8, up)),
                         "head": (16 * up, 0, 0), "neck01": (6 * up, 0, 0)})
        h.pose(r, **merge(p, idle(t)))
        h.face_all(b, eyeWide_=0.3 + 0.6 * up, browInnerUp=0.4 + 0.5 * up, browOuterUp_=0.5 * up, jawOpen=0.08 + 0.22 * up,
                   mouthFunnel=0.25 * up, eyeLookDown_=0.6 * up, eyeBlink_=bl * (1 - up))
        hd = self.hd
        cam.set(keys(t, [(24.4, (0.35, -1.2, 1.35)), (26.9, (0.2, -1.9, 1.3)), (END, (0.15, -2.3, 1.25))]),
                keys(t, [(24.4, tuple(HEART)), (26.9, (0.0, 0.0, 1.25)), (END, (0.0, 0.0, 1.2))]), lens=40, fstop=5.6, t=t)


# ---------------- vessel types + Earth
def earth_material():
    m = bpy.data.materials.new("earth")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.6
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 1.6
    nz.inputs["Detail"].default_value = 8
    nz.inputs["Roughness"].default_value = 0.6
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.elements[0].position = 0.0
    cr.elements[0].color = C("#1c5aa8")
    cr.elements[1].position = 1.0
    cr.elements[1].color = C("#c9b27a")
    for pos, col in ((0.5, C("#2a74c4")), (0.53, C("#e8d9a0")), (0.56, C("#4f9a3a")), (0.68, C("#2f7a32")), (0.8, C("#8c7a4e"))):
        e = cr.elements.new(pos)
        e.color = col
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    # polar ice
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    ab = nt.nodes.new("ShaderNodeMath")
    ab.operation = "ABSOLUTE"
    nt.links.new(sep.outputs["Z"], ab.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.93
    mr.inputs["From Max"].default_value = 0.96
    nt.links.new(ab.outputs[0], mr.inputs["Value"])
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.inputs[7].default_value = C("#f4f8fb")
    nt.links.new(mr.outputs["Result"], mx.inputs["Factor"])
    nt.links.new(ramp.outputs["Color"], mx.inputs[6])
    nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    return m


def cloud_material():
    m = bpy.data.materials.new("clouds")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (1, 1, 1, 1)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 3.5
    nz.inputs["Detail"].default_value = 6
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.55
    mr.inputs["From Max"].default_value = 0.7
    nt.links.new(nz.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], b.inputs["Alpha"])
    return m


def atmo_material():
    m = bpy.data.materials.new("atmo")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.35
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = C("#8fd0ff")
    em.inputs["Strength"].default_value = 2.0
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    pw = nt.nodes.new("ShaderNodeMath")
    pw.operation = "POWER"
    pw.inputs[1].default_value = 2.5
    nt.links.new(lw.outputs["Facing"], pw.inputs[0])
    nt.links.new(pw.outputs[0], mx.inputs["Fac"])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], o.inputs["Surface"])
    return m


def tube(name, r_out, r_in, length, verts=64):
    """open-ended cut-away vessel wall (hollow cylinder) along X"""
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r_out, depth=length, rotation=(0, R(90), 0))
    o = bpy.context.object
    o.name = name
    so = o.modifiers.new("wall", "SOLIDIFY")
    so.thickness = r_out - r_in
    so.offset = -1
    # remove the caps so we see inside
    bm = bmesh.new()
    bm.from_mesh(o.data)
    caps = [f for f in bm.faces if len(f.verts) > 4]
    bmesh.ops.delete(bm, geom=caps, context="FACES")
    bm.to_mesh(o.data)
    bm.free()
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def rbc(name, r=1.0):
    """red blood cell: biconcave disc in the XZ plane facing Y"""
    o = sphere(name, r, seg=48, rings=24)
    for v in o.data.vertices:
        x, y, z = v.co
        rr = math.sqrt(x * x + z * z) / r
        th = 0.36 * r * (0.35 + 0.65 * rr ** 2) * math.sqrt(max(0.0, 1 - rr ** 2)) + 0.02 * r
        v.co.y = math.copysign(th, y)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


class Types(Shot):
    """9.9-12.6: artery / vein / capillary cut-aways, 12.6-19.0: Earth wrapped 2.5 times"""
    kind = "fx"

    def build(self):
        K.base_setup(*self.rs, world=0.75)
        sun((-2, -3, 5), 3.6, (1.0, 0.96, 0.9), 4)
        area((2.5, -3, 2.5), (0, 0, 0.3), 260, 4, (0.9, 0.95, 1.0))
        area((-1, 3, 1.5), (0, 0, 0), 180, 3, (1, 0.9, 0.85))
        self.cell_m = mat("cell", C("#c8141d"), 0.3, sheen=0.3, emit=0.15)
        rows = []
        for i, (name, ro, ri, wall, ln) in enumerate((("artery", 0.3, 0.21, "#d8343c", 1.3), ("vein", 0.28, 0.24, "#3a64d6", 1.3),
                                                      ("capillary", 0.06, 0.047, "#e88a92", 1.3))):
            o = tube(name, ro, ri, ln)
            m = mat(name + "_wall", C(wall), 0.4, sheen=0.4)
            o.data.materials.append(m)
            o.location = (0.15, 0, 0.95 - i * 0.82)
            o.rotation_euler = (0, R(90), R(-38))
            cells = []
            n = 7 if i < 2 else 0
            rnd = random.Random(i)
            for k in range(n):
                c = rbc("cell", 0.085)
                c.data.materials.append(self.cell_m)
                cells.append((c, rnd.uniform(-0.6, 0.6), rnd.uniform(-0.09, 0.09), rnd.uniform(-0.09, 0.09), rnd.uniform(0, 6.28)))
            rows.append((o, cells))
        self.rows = rows
        self.labels = []
        for i, (txt, tt) in enumerate((("artery", 10.3), ("vein", 11.08), ("capillary", 11.98))):
            bpy.ops.object.text_add(location=(-0.55, -0.1, 0.95 - i * 0.82 + (0.36 if i < 2 else 0.12)), rotation=(R(82), 0, R(18)))
            tx = bpy.context.object
            tx.data.body = txt
            tx.data.align_x = "CENTER"
            tx.data.size = 0.21
            tx.data.extrude = 0.01
            tx.data.font = bpy.data.fonts.load("/usr/share/fonts/opentype/inter/Inter-Bold.otf", check_existing=True)
            assign(tx, mat("label", C("#ffffff"), 0.3, emit=4.0))
            self.labels.append((tx, tt))
        # Earth
        self.earth = sphere("earth", 1.0, seg=128, rings=64)
        self.earth.data.materials.append(earth_material())
        for p in self.earth.data.polygons:
            p.use_smooth = True
        self.clouds = sphere("clouds", 1.012, seg=96, rings=48)
        self.clouds.data.materials.append(cloud_material())
        self.atmo = sphere("atmo", 1.06, seg=96, rings=48)
        self.atmo.data.materials.append(atmo_material())
        for o in (self.clouds, self.atmo):
            for p in o.data.polygons:
                p.use_smooth = True
        cu = bpy.data.curves.new("wrap", "CURVE")
        cu.dimensions = "3D"
        cu.bevel_depth = 0.022
        cu.bevel_resolution = 3
        cu.use_fill_caps = True
        sp = cu.splines.new("POLY")
        N = 900
        sp.points.add(N - 1)
        for k in range(N):
            th = 2.5 * 2 * math.pi * k / (N - 1)
            view = Vector((0.3, -0.9, 0.35)).normalized()
            n = Matrix.Rotation(th * 0.16, 3, view) @ Vector((0.55, -0.35, 0.75)).normalized()
            u_ = n.cross(Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))).normalized()
            v_ = n.cross(u_)
            v = (u_ * math.cos(th) + v_ * math.sin(th)) * 1.022
            sp.points[k].co = (*v, 1)
        cu.bevel_factor_mapping_end = "SPLINE"
        self.wrap = bpy.data.objects.new("wrap", cu)
        bpy.context.scene.collection.objects.link(self.wrap)
        self.wrap.data.materials.append(mat("wrapm", C("#ff1a22"), 0.35, emit=1.2))
        self.globe = [self.earth, self.clouds, self.atmo, self.wrap]
        self.estart = Vector((0, 0, 30))
        for o in self.globe:
            o.location = self.estart

    def frame(self, t, cam):
        if t < 12.6:
            for o in self.globe:
                o.hide_render = True
            for i, (o, cells) in enumerate(self.rows):
                appear = eout(span(t, 9.86 + i * 0.25, 10.36 + i * 0.25))
                o.hide_render = appear <= 0
                o.scale = (1, max(appear, 0.01), max(appear, 0.01))
                for c, x0, y0, z0, ph in cells:
                    x = ((x0 + (t - 9.9) * (0.35 if i == 0 else 0.18) + 0.6) % 1.2) - 0.6
                    ax = Vector((math.cos(R(-38)), math.sin(R(-38)), 0))
                    c.location = Vector(o.location) + ax * x + Vector((-ax.y, ax.x, 0)) * y0 + Vector((0, 0, z0))
                    c.rotation_euler = (ph + t, ph, 0)
                    c.hide_render = appear <= 0
            for tx, tt in self.labels:
                a = eout(span(t, tt, tt + 0.25))
                tx.hide_render = a <= 0
                tx.scale = (max(a, 0.01),) * 3
            cam.set(keys(t, [(9.9, (1.9, -4.1, 0.75)), (12.6, (1.6, -3.7, 0.65))]), (0.0, 0, 0.15), lens=40, fstop=16, t=t)
            return
        for o, cells in self.rows:
            o.hide_render = True
            for c, *_ in cells:
                c.hide_render = True
        for tx, _ in self.labels:
            tx.hide_render = True
        for o in self.globe:
            o.hide_render = False
        g = ease(span(t, 12.65, 18.1))
        self.wrap.data.bevel_factor_end = max(0.001, g)
        self.earth.rotation_euler = (0, 0, R(10 * (t - 12.6)))
        self.clouds.rotation_euler = (0, 0, R(13 * (t - 12.6)))
        c = self.estart
        cam.set(keys(t, [(12.6, tuple(c + Vector((0.8, -3.9, 1.2)))), (15.0, tuple(c + Vector((1.2, -4.6, 1.6)))), (19.0, tuple(c + Vector((0.9, -5.0, 1.75))))]),
                c, lens=40, fstop=22, t=t, shake=0.003)


class Capillary(Shot):
    """19.0-21.0 fly into a branching network, 21.0-24.4 cells squeeze through one at a time"""
    kind = "fx"

    def build(self):
        K.base_setup(*self.rs, world=0.75)
        sun((-2, -3, 5), 3.4, (1.0, 0.95, 0.88), 6)
        area((2.5, -3, 2.5), (0, 0, 0.3), 260, 4, (0.9, 0.95, 1.0))
        area((-1, 3, 1.5), (0, 0, 0), 180, 3, (1, 0.9, 0.85))
        # branching network
        rnd = random.Random(11)
        cu = bpy.data.curves.new("net", "CURVE")
        cu.dimensions = "3D"
        cu.bevel_depth = 1.0
        cu.bevel_resolution = 2
        cu.use_fill_caps = True

        def branch(p, d, r, depth):
            pts = [p]
            seg = 0.5 * r / 0.06
            for _ in range(4):
                d = (d + Vector((rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3)))).normalized()
                pts.append(pts[-1] + d * seg * 0.25)
            sp = cu.splines.new("POLY")
            sp.points.add(len(pts) - 1)
            for j, q in enumerate(pts):
                sp.points[j].co = (*q, 1)
                sp.points[j].radius = r * (1 - 0.25 * j / len(pts))
            if depth < 6:
                for _ in range(2 if depth else 3):
                    nd = (d + Vector((rnd.uniform(-0.9, 0.9), rnd.uniform(-0.9, 0.9), rnd.uniform(-0.9, 0.9)))).normalized()
                    branch(pts[-1], nd, r * 0.62, depth + 1)
        branch(Vector((-1.6, 0, -0.6)), Vector((1, 0, 0.3)).normalized(), 0.1, 0)
        branch(Vector((1.6, 0.2, 0.8)), Vector((-1, 0, -0.3)).normalized(), 0.09, 0)
        branch(Vector((0.2, 0.6, -1.6)), Vector((0, -0.2, 1)).normalized(), 0.08, 0)
        branch(Vector((-0.4, 0.8, 1.7)), Vector((0.2, -0.3, -1)).normalized(), 0.07, 0)
        self.net = bpy.data.objects.new("net", cu)
        bpy.context.scene.collection.objects.link(self.net)
        self.net.data.materials.append(mat("netm", C("#d8262f"), 0.35, sheen=0.3, emit=0.4))
        # capillary close-up, far away from the network
        self.cap_c = Vector((0, 0, -40))
        cap = tube("cap", 0.24, 0.2, 7.0)
        cap.location = self.cap_c
        m = mat("capwall", C("#f19aa2"), 0.35, sheen=0.4)
        m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.45
        cap.data.materials.append(m)
        self.cap = cap
        # wider arteriole feeding it from the left
        art = tube("art", 0.55, 0.48, 3.0)
        art.location = self.cap_c + Vector((-4.9, 0, 0))
        m2 = mat("artwall", C("#e0606a"), 0.35, sheen=0.4)
        m2.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.4
        art.data.materials.append(m2)
        bpy.ops.mesh.primitive_cone_add(vertices=64, radius1=0.55, radius2=0.24, depth=0.9, location=self.cap_c + Vector((-3.05, 0, 0)),
                                        rotation=(0, R(90), 0), end_fill_type="NOTHING")
        cone = bpy.context.object
        cone.data.materials.append(m2)
        self.art = [art, cone]
        self.cells = []
        cm = mat("cell", C("#c8141d"), 0.3, sheen=0.3, emit=0.15)
        for k in range(9):
            c = rbc("cell", 0.3)
            c.data.materials.append(cm)
            self.cells.append(c)

    def frame(self, t, cam):
        if t < 21.0:
            self.net.hide_render = False
            u = ease(span(t, 19.0, 21.0))
            cam.set(Vector((0.2, -4.2, 0.3)).lerp(Vector((0.6, -0.7, 0.4)), u), Vector((0, 0, 0.1)).lerp(Vector((0.9, 0.2, 0.5)), u),
                    lens=35, fstop=8, t=t, shake=0.004)
            for c in self.cells:
                c.hide_render = True
            return
        self.net.hide_render = True
        cc = self.cap_c
        for k, c in enumerate(self.cells):
            c.hide_render = False
            x = -6.2 + (t - 21.0) * 1.7 + k * 0.85 - 3.0
            x = x if x < 3.6 else 99
            squeeze = clamp((x + 2.9) / 0.6)  # 0 in the arteriole, 1 inside the capillary
            sy = lerp(1.0, 0.62, squeeze)  # disc radius shrinks across the tube
            sx = lerp(1.0, 1.45, squeeze)  # stretched along the flow
            c.location = cc + Vector((x, 0, 0.1 * math.sin(k * 2.1) * (1 - squeeze)))
            c.rotation_euler = (0, R((1 - squeeze) * 30 * math.sin(k * 1.3)), 0)
            c.scale = (sx, 1, sy)
        cam.set(keys(t, [(21.0, tuple(cc + Vector((-2.6, -4.6, 1.0)))), (24.4, tuple(cc + Vector((-0.6, -4.0, 0.8))))]),
                keys(t, [(21.0, tuple(cc + Vector((-2.8, 0, 0)))), (24.4, tuple(cc + Vector((-0.8, 0, 0))))]), lens=40, fstop=11, t=t, shake=0.004)


SHOTS = [
    make(Man, 0.0, 9.9),
    make(Types, 9.9, 19.0),
    make(Capillary, 19.0, 24.4),
    make(Man, 24.4, END),
]


def main():
    out = sys.argv[1]
    if "," in sys.argv[2] or "." in sys.argv[2]:
        frames = sorted(int(round(float(x) * FPS)) for x in sys.argv[2].split(","))
        rest = sys.argv[3:]
    else:
        frames = range(int(sys.argv[2]), int(sys.argv[3]))
        rest = sys.argv[4:]
    scale = float(rest[0]) if len(rest) > 0 else 1.0
    samples = int(rest[1]) if len(rest) > 1 else 48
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
        if cur is not None and shot is not cur and type(shot) is type(cur) is Man:
            for k in ("h", "body", "rig", "vm", "vessels", "ppl", "xr", "heart", "heart_m", "hd", "line", "signs", "line_pts", "cum"):
                setattr(shot, k, getattr(cur, k))
        elif shot is not cur:
            reset()
            shot.rs = (scale, samples)
            cam = Cam()
            shot.build()
        cur = shot
        shot.frame(t, cam)
        bpy.context.scene.render.filepath = path
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
