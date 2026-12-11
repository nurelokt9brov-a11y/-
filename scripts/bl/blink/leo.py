"""Leo - the guy who stops blinking. MakeHuman body + eye-redness / cloudiness controls + tear drops."""
import math, random
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def _rig_since(before):
    return [o for o in bpy.data.objects if o.type == "ARMATURE" and o not in before][0]


def make_leo():
    import addon_utils
    addon_utils.enable("bl_ext.user_default.mpfb", default_set=True)
    import human
    from bl_ext.user_default.mpfb.services.faceservice import FaceService
    before = set(o for o in bpy.data.objects if o.type == "ARMATURE")
    body = human.make_person(gender=1.0, age=0.4, muscle=0.5, weight=0.45, skin="young_caucasian_male",
                             hair="short02", clothes=("toigo_basic_tucked_t-shirt", "cortu_cargo_pants", "shoes03"),
                             eye_mat="green")
    rig = _rig_since(before)
    human.tint("t-shirt", (0.25, 0.55, 0.95))
    human.tint("cargo", (0.32, 0.3, 0.28))
    human.tint("short02", (0.35, 0.25, 0.18))
    for o in bpy.data.objects:
        if "short02" in o.name:
            o.name = o.name.replace("short02", "leohair")
    FaceService.load_targets(body, load_microsoft_visemes=False, load_arkit_faceunits=True)
    FaceService.interpolate_targets(body)
    human.skin_detail(body)
    eye = next(o for o in bpy.data.objects if "high-poly" in o.name and o.type == "MESH")
    return human, body, rig, eye


class EyeLook:
    """red sclera with vessels + cloudy cornea on the MakeHuman eye material"""

    def __init__(self, eye_obj):
        m = eye_obj.material_slots[0].material
        nt = m.node_tree
        img = next(n for n in nt.nodes if n.type == "TEX_IMAGE")
        bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        tgt = bsdf.inputs["Base Color"]
        src = tgt.links[0].from_socket  # diffuseIntensity output
        bw = nt.nodes.new("ShaderNodeRGBToBW")
        nt.links.new(img.outputs["Color"], bw.inputs[0])
        rmp = nt.nodes.new("ShaderNodeValToRGB")
        rmp.color_ramp.elements[0].position = 0.16
        rmp.color_ramp.elements[1].position = 0.27
        nt.links.new(bw.outputs[0], rmp.inputs[0])
        scl = rmp.outputs[0]  # 1 on the white of the eye
        self.red = nt.nodes.new("ShaderNodeValue")
        self.cloud = nt.nodes.new("ShaderNodeValue")
        # vessels in UV space
        uv = nt.nodes.new("ShaderNodeTexCoord")
        w = nt.nodes.new("ShaderNodeTexWave")
        w.wave_type = "BANDS"
        w.bands_direction = "X"
        w.inputs["Scale"].default_value = 14
        w.inputs["Distortion"].default_value = 18
        w.inputs["Detail"].default_value = 6
        nt.links.new(uv.outputs["UV"], w.inputs["Vector"])
        lr = nt.nodes.new("ShaderNodeValToRGB")
        lr.color_ramp.elements[0].position = 0.0
        lr.color_ramp.elements[0].color = (1, 1, 1, 1)
        lr.color_ramp.elements[1].position = 0.09
        lr.color_ramp.elements[1].color = (0, 0, 0, 1)
        nt.links.new(w.outputs["Fac"], lr.inputs[0])

        def mul(a, b):
            n = nt.nodes.new("ShaderNodeMath")
            n.operation = "MULTIPLY"
            n.use_clamp = True
            for i, x in enumerate((a, b)):
                if isinstance(x, float):
                    n.inputs[i].default_value = x
                else:
                    nt.links.new(x, n.inputs[i])
            return n.outputs[0]

        def mix(f, a, b):
            n = nt.nodes.new("ShaderNodeMix")
            n.data_type = "RGBA"
            nt.links.new(f, n.inputs["Factor"])
            for sock, x in ((n.inputs[6], a), (n.inputs[7], b)):
                if isinstance(x, tuple):
                    sock.default_value = x
                else:
                    nt.links.new(x, sock)
            return n.outputs[2]

        sclr = mul(scl, self.red.outputs[0])
        col = mix(mul(sclr, 0.5), src, (0.95, 0.42, 0.4, 1))
        col = mix(mul(lr.outputs[0], mul(sclr, 1.0)), col, (0.55, 0.03, 0.05, 1))
        inv = nt.nodes.new("ShaderNodeMath")
        inv.operation = "SUBTRACT"
        inv.inputs[0].default_value = 1.0
        nt.links.new(scl, inv.inputs[1])
        col = mix(mul(inv.outputs[0], mul(self.cloud.outputs[0], 0.85)), col, (0.72, 0.74, 0.76, 1))
        nt.links.new(col, tgt)
        self.bsdf = bsdf
        self.set(0, 0)

    def set(self, red, cloud, wet=0.0):
        self.red.outputs[0].default_value = red
        self.cloud.outputs[0].default_value = cloud
        self.bsdf.inputs["Roughness"].default_value = 0.05 if wet else 0.12


class Tears:
    """tear streams: a thin wet streak from the lower lid down the cheek with a drop at its tip (ray-cast onto the skin)"""

    def __init__(self, body, eye_obj, seed=3):
        self.body, self.eye = body, eye_obj
        m = bpy.data.materials.new("tear")
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (0.95, 0.97, 1.0, 1)
        b.inputs["Roughness"].default_value = 0.02
        b.inputs["Transmission Weight"].default_value = 1.0
        b.inputs["IOR"].default_value = 1.33
        self.mat = m
        rnd = random.Random(seed)
        self.streams = []
        for side in (0, 1):
            for k in range(2):
                cu = bpy.data.curves.new("tearc", "CURVE")
                cu.dimensions = "3D"
                cu.bevel_depth = 0.0007
                cu.bevel_resolution = 3
                sp = cu.splines.new("POLY")
                sp.points.add(23)
                o = bpy.data.objects.new("tearstream", cu)
                bpy.context.scene.collection.objects.link(o)
                o.data.materials.append(m)
                o.visible_shadow = False
                o.hide_render = True
                bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=20, ring_count=12)
                dr = bpy.context.object
                dr.name = "tear"
                dr.data.materials.append(m)
                for p in dr.data.polygons:
                    p.use_smooth = True
                dr.visible_shadow = False
                dr.hide_render = True
                self.streams.append(dict(o=o, dr=dr, side=side, t0=k * 0.45 + rnd.uniform(0, 0.15),
                                         sp=rnd.uniform(0.05, 0.065), dx=(-0.004 if k == 0 else 0.003) + rnd.uniform(-0.001, 0.001),
                                         wob=rnd.uniform(0, 6.28)))

    def _eye_centres(self):
        dg = bpy.context.evaluated_depsgraph_get()
        ev = self.eye.evaluated_get(dg)
        me = ev.to_mesh()
        mw = self.eye.matrix_world
        pts = [mw @ v.co for v in me.vertices]
        ev.to_mesh_clear()
        left = [p for p in pts if p.x > 0]
        right = [p for p in pts if p.x <= 0]
        return [sum(s_, Vector()) / len(s_) for s_ in (right, left)]

    def update(self, t, k, t_start):
        for st in self.streams:
            st["o"].hide_render = True
            st["dr"].hide_render = True
        if k <= 0 or t < t_start:
            return
        dg = bpy.context.evaluated_depsgraph_get()
        bev = self.body.evaluated_get(dg)
        me = bev.to_mesh()
        mw = self.body.matrix_world
        verts = [mw @ v.co for v in me.vertices]
        polys = [tuple(p.vertices) for p in me.polygons]
        bev.to_mesh_clear()
        bvh = BVHTree.FromPolygons(verts, polys)
        cs = self._eye_centres()
        for st in self.streams:
            tt = t - t_start - st["t0"]
            if tt <= 0:
                continue
            c = cs[st["side"]]
            out = 1 if st["side"] == 1 else -1
            L = min(0.06, st["sp"] * tt ** 1.25)
            z0 = 0.0115
            pts = []
            n = len(st["o"].data.splines[0].points)
            for i in range(n):
                dz = z0 + L * i / (n - 1)
                x = out * (st["dx"] + 0.06 * (dz - z0)) + 0.0008 * math.sin(dz * 160 + st["wob"])
                hit, nrm, _, _ = bvh.ray_cast(c + Vector((x, -0.15, -dz)), Vector((0, 1, 0)), 0.3)
                if hit is None:
                    break
                pts.append((hit + nrm * 0.0004, nrm))
            if len(pts) < 2:
                continue
            spl = st["o"].data.splines[0]
            for i, p in enumerate(spl.points):
                q = pts[min(i, len(pts) - 1)][0]
                p.co = (q.x, q.y, q.z, 1)
                # thin at the lid, a bit fuller lower down
                p.radius = 0.6 + 0.6 * i / (n - 1)
            st["o"].hide_render = False
            tip, nrm = pts[-1]
            dr = st["dr"]
            dr.hide_render = False
            sz = 0.0016
            dr.location = tip + nrm * sz * 0.3
            dr.scale = (sz, sz * 0.55, sz * 1.5)
            dr.rotation_euler = nrm.to_track_quat("Y", "Z").to_euler()
