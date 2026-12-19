"""the old scientist as a 3D hologram: built with the hero's own builder (round head, cel face),
grey hair, glasses, long white coat - rendered as a translucent blue projection that talks and gestures"""
import os, math
import bpy
from mathutils import Vector
from PIL import Image, ImageDraw
import hero3 as H
import world as W

TMP = W.TMP
HOLO = (0.35, 0.78, 1.0)


def _face(mouth=0.0, blink=0.0, brows="calm"):
    """hero face sheet + grey hair ring, bald crown, round glasses, moustache"""
    path = os.path.join(TMP, "sci_face_%.2f_%.2f_%s.png" % (mouth, blink, brows))
    if os.path.exists(path):
        return path
    im = Image.open(H.face_png(eyes="calm", brows=brows, mouth=mouth, blink=blink)).convert("RGB")
    d = ImageDraw.Draw(im)
    FW, FH = im.size
    hair = (190, 192, 198)
    # hair only around the sides and back (bald crown), like an old professor
    for x0, x1 in ((FW * 0.40, FW), (0, FW * 0.10)):
        d.rectangle([x0, FH * 0.30, x1, FH * 0.55], fill=hair)
    for k in range(30):
        x = FW * (0.40 + 0.7 * k / 30) % FW
        d.ellipse([x - 40, FH * 0.26, x + 40, FH * 0.36], fill=hair)
    cx, cy = FW * 0.25, FH * 0.56
    ink = (24, 30, 62)
    for s in (-1, 1):  # glasses drawn on the face too, so they read in every angle
        x = cx + s * 140
        d.ellipse([x - 88, cy + 8 - 82, x + 88, cy + 8 + 82], outline=ink, width=14)
    d.line([(cx - 52, cy - 4), (cx + 52, cy - 4)], fill=ink, width=12)
    # moustache
    d.chord([cx - 70, cy + 100, cx + 70, cy + 160], 180, 360, fill=hair)
    im.save(path)
    return path


def holo_mat(name, img=None, k=1.0, lo=0.38, hi=1.6):
    """translucent blue projection: fresnel-bright edges, moving scanlines, optional texture lines"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        pass
    m.use_backface_culling = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    N = nt.nodes.new
    out = N("ShaderNodeOutputMaterial")
    lw = N("ShaderNodeLayerWeight")
    lw.inputs[0].default_value = 0.35
    # scanlines along world Z, scrolled by a value node driven per frame
    tc = N("ShaderNodeTexCoord")
    sep = N("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    scroll = N("ShaderNodeValue")
    scroll.name = "scroll"
    scroll.label = "scroll"
    add = N("ShaderNodeMath")
    add.operation = "ADD"
    nt.links.new(sep.outputs[2], add.inputs[0])
    nt.links.new(scroll.outputs[0], add.inputs[1])
    mul = N("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = 140.0
    nt.links.new(add.outputs[0], mul.inputs[0])
    sn = N("ShaderNodeMath")
    sn.operation = "SINE"
    nt.links.new(mul.outputs[0], sn.inputs[0])
    sl = N("ShaderNodeMapRange")  # sine -> 0.72..1.0
    sl.inputs["To Min"].default_value = 0.72
    sl.inputs["To Max"].default_value = 1.0
    sl.inputs["From Min"].default_value = -1.0
    nt.links.new(sn.outputs[0], sl.inputs["Value"])
    # brightness = (0.35 + 1.1 * facing-edge) * scan * texture
    fr = N("ShaderNodeMapRange")
    fr.inputs["To Min"].default_value = lo
    fr.inputs["To Max"].default_value = hi
    nt.links.new(lw.outputs["Facing"], fr.inputs["Value"])
    b = N("ShaderNodeMath")
    b.operation = "MULTIPLY"
    nt.links.new(fr.outputs[0], b.inputs[0])
    nt.links.new(sl.outputs[0], b.inputs[1])
    last = b.outputs[0]
    if img:
        tex = N("ShaderNodeTexImage")
        tex.name = "face"
        tex.image = bpy.data.images.load(img, check_existing=True)
        bw = N("ShaderNodeRGBToBW")
        nt.links.new(tex.outputs["Color"], bw.inputs[0])
        lift = N("ShaderNodeMapRange")  # dark ink lines stay dark, skin glows
        lift.inputs["To Min"].default_value = 0.12
        nt.links.new(bw.outputs[0], lift.inputs["Value"])
        b2 = N("ShaderNodeMath")
        b2.operation = "MULTIPLY"
        nt.links.new(last, b2.inputs[0])
        nt.links.new(lift.outputs[0], b2.inputs[1])
        last = b2.outputs[0]
    kk = N("ShaderNodeMath")
    kk.operation = "MULTIPLY"
    kk.inputs[1].default_value = k
    nt.links.new(last, kk.inputs[0])
    em = N("ShaderNodeEmission")
    em.name = "em"
    em.inputs["Color"].default_value = (*HOLO, 1)
    gain = N("ShaderNodeValue")
    gain.name = "gain"
    gain.outputs[0].default_value = 2.0
    g2 = N("ShaderNodeMath")
    g2.operation = "MULTIPLY"
    nt.links.new(kk.outputs[0], g2.inputs[0])
    nt.links.new(gain.outputs[0], g2.inputs[1])
    nt.links.new(g2.outputs[0], em.inputs["Strength"])
    tr = N("ShaderNodeBsdfTransparent")
    sh = N("ShaderNodeAddShader")
    nt.links.new(tr.outputs[0], sh.inputs[0])
    nt.links.new(em.outputs[0], sh.inputs[1])
    nt.links.new(sh.outputs[0], out.inputs["Surface"])
    return m


class Scientist:
    def __init__(self, loc=(0, 33.3, 0.13), scale=1.04):
        import human
        orig = human.make_person
        human.make_person = lambda **kw: orig(**{**kw, "gender": 1.0, "subdiv": 0, "height": 0.85, "weight": 0.5,
                                                 "clothes": ("male_elegantsuit01", "shoes01")})
        before = set(bpy.data.objects)
        try:
            h = H.Hero()
        finally:
            human.make_person = orig
        new = [o for o in bpy.data.objects if o not in before]
        for o in list(new):  # the headband is only the hero's
            if o.type == "MESH" and o.parent is h.head:
                new.remove(o)
                bpy.data.objects.remove(o, do_unlink=True)
        self.h, self.rig, self.head = h, h.rig, h.head
        self.mats = []
        self.face_m = holo_mat("sci_face", _face(), k=1.1)
        self.mats.append(self.face_m)
        body_m = holo_mat("sci_body", k=0.9)
        coat_m = holo_mat("sci_coat", k=1.15)
        self.mats += [body_m, coat_m]
        for o in new:
            if o.type != "MESH":
                continue
            o.data.materials.clear()
            o.data.materials.append(self.face_m if o is h.head else body_m if o in (h.body, h.neck) else coat_m)
            o.visible_shadow = False
        # 3D round glasses + a long lab-coat skirt below the jacket
        R = math.radians
        self.extra = []
        for s in (-1, 1):
            bpy.ops.mesh.primitive_torus_add(major_radius=0.27, minor_radius=0.03, major_segments=32, minor_segments=8)
            g = bpy.context.object
            g.parent = h.head
            g.location = (s * 0.29, -0.93, 0.02)
            g.rotation_euler = (R(90), 0, 0)
            g.data.materials.append(coat_m)
            self.extra.append(g)
        bpy.ops.mesh.primitive_cone_add(vertices=40, radius1=0.33, radius2=0.25, depth=0.55, end_fill_type="NOTHING")
        sk = bpy.context.object
        sk.data.materials.append(coat_m)
        pb = self.rig.pose.bones.get("spine05") or self.rig.pose.bones.get("root")
        sk.parent = self.rig
        sk.parent_type = "BONE"
        sk.parent_bone = pb.name
        bl = self.rig.data.bones[pb.name].length
        sk.location = (0, -bl - 0.18, 0)  # bone space: y runs along the bone, skirt hangs below the hips
        sk.rotation_euler = (R(-90), 0, 0)
        sk.scale = (1.0, 0.78, 1.0)
        self.extra.append(sk)
        col = bpy.data.collections.new("scientist")
        bpy.context.scene.collection.children.link(col)
        for o in new + self.extra:
            for c in list(o.users_collection):
                c.objects.unlink(o)
            col.objects.link(o)
        self.col = col
        self.rig.location = loc
        self.rig.scale = (scale,) * 3
        self.base = Vector(loc)
        self._face_key = None

    def show(self, on):
        self.col.hide_render = not on
        self.col.hide_viewport = not on

    def update(self, t, hv=1.0):
        """talking: mouth flaps, slow head nods, the right hand explains, little projector glitches"""
        R = H.relaxed(30, -20)
        g = 0.5 + 0.5 * math.sin(t * 0.9)
        R["upperarm01__R"] = (-8 - 22 * g, 0, 34)
        R["lowerarm01__R"] = (-62 - 18 * math.sin(t * 2.3), 0, 40)
        R["wrist__R"] = (0, 0, 20 * math.sin(t * 1.7))
        R["upperarm01__L"] = (0, 0, -40)
        R["lowerarm01__L"] = (-14, 0, -14)
        R["neck01"] = (3 * math.sin(t * 1.3), 4 * math.sin(t * 0.7), 0)
        R["head"] = (4 * math.sin(t * 2.1) + 2, 6 * math.sin(t * 0.55), 2 * math.sin(t * 0.8))
        R["spine03"] = (0, 2 * math.sin(t * 0.5), 0)
        self.h.pose(**R)
        m = abs(math.sin(t * 9.0)) * (0.5 + 0.5 * math.sin(t * 2.7)) if (t % 3.1) < 2.6 else 0.0
        m = round(min(1.0, m) * 4) / 4
        blink = 1.0 if (t % 3.7) < 0.12 else 0.0
        key = (m, blink)
        if key != self._face_key:
            self._face_key = key
            tex = self.face_m.node_tree.nodes["face"]
            tex.image = bpy.data.images.load(_face(mouth=m * 0.9, blink=blink), check_existing=True)
        gl = math.sin(t * 17.0) + math.sin(t * 5.3)
        jit = 0.03 * math.sin(t * 61) if gl > 1.7 else 0.0
        self.rig.location = self.base + Vector((jit, 0, 0))
        flick = (0.92 + 0.08 * math.sin(t * 31)) * (0.55 if gl > 1.85 else 1.0)
        for mt in self.mats:
            nt = mt.node_tree.nodes
            nt["scroll"].outputs[0].default_value = -t * 0.08
            nt["gain"].outputs[0].default_value = 2.0 * hv * flick
