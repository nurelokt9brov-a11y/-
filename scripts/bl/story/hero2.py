"""KAI v2 - story hero in the reference spirit: a REAL human body (MakeHuman: anatomical arms, hands with
five fingers, legs, rigged) + a big pale round head with a painted minimal face, no ears, red headband.
Cel shading (Shader-to-RGB ramp) + inverted-hull ink outlines, rendered in EEVEE.
usage: python3 hero2.py <out.png> <shot> [scale]      shot: portrait | full | wide | reach
"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "real"))
sys.path.insert(0, os.path.join(HERE, "..", "lie"))
sys.path.insert(0, HERE)
import bpy, bmesh
from mathutils import Vector
from PIL import Image, ImageDraw

R = math.radians
TMP = os.environ.get("STORY_TMP", "/tmp/story_tex")
os.makedirs(TMP, exist_ok=True)
INK = (0.02, 0.02, 0.035, 1)


def hexc(h, a=1.0):
    h = h.lstrip("#")
    srgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb]
    return (*lin, a)


# ---------------------------------------------------------------- toon materials
def toon(name, color, img=None, steps=((0.0, 0.42), (0.28, 0.72), (0.62, 1.0)), rim=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    dif = nt.nodes.new("ShaderNodeBsdfDiffuse")
    s2r = nt.nodes.new("ShaderNodeShaderToRGB")
    nt.links.new(dif.outputs[0], s2r.inputs[0])
    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(s2r.outputs[0], bw.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "EASE"  # soft cel: smooth 3D-cartoon falloff, no hard bands
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = steps[0][0], (steps[0][1],) * 3 + (1,)
    els[1].position, els[1].color = steps[1][0], (steps[1][1],) * 3 + (1,)
    for pos, v in steps[2:]:
        e = els.new(pos)
        e.color = (v,) * 3 + (1,)
    nt.links.new(bw.outputs[0], ramp.inputs[0])
    mul = nt.nodes.new("ShaderNodeMix")
    mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 1.0
    if img:
        tx = nt.nodes.new("ShaderNodeTexImage")
        tx.image = bpy.data.images.load(img, check_existing=True)
        nt.links.new(tx.outputs["Color"], mul.inputs[6])
    else:
        mul.inputs[6].default_value = hexc(color)
    nt.links.new(ramp.outputs[0], mul.inputs[7])
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(mul.outputs[2], em.inputs[0])
    nt.links.new(em.outputs[0], out.inputs[0])
    return m


def ink_mat():
    m = bpy.data.materials.get("ink")
    if m:
        return m
    m = bpy.data.materials.new("ink")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    nt.nodes.remove(b)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs[0].default_value = INK
    nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs[0])
    m.use_backface_culling = True
    return m


def outline(o, w=0.006):
    """inverted hull: solidify with flipped normals + ink material in the next slot"""
    ink = ink_mat()
    if ink.name not in [s.material.name for s in o.material_slots if s.material]:
        o.data.materials.append(ink)
    idx = len(o.data.materials) - 1
    so = o.modifiers.new("ink", "SOLIDIFY")
    so.thickness = w
    so.offset = 1.0
    so.use_flip_normals = True
    so.use_rim = False
    so.material_offset = idx


# ---------------------------------------------------------------- face texture
FW, FH = 2048, 1024


def face_png(eyes="calm", brows="calm", mouth=0.0, smile=0.0, look=(0.0, 0.0), blink=0.0, path=None):
    """equirect texture for a UV sphere; front (-Y in Blender) is at u = 0.25"""
    S = 2
    im = Image.new("RGB", (FW, FH), (246, 246, 249))
    d = ImageDraw.Draw(im)
    cx, cy = FW * 0.25, FH * 0.56
    ink = (14, 14, 22)
    lx, ly = look[0] * 16, look[1] * 12
    for s in (-1, 1):
        x, y = cx + s * 150, cy - 10
        rx, ry = 46, 54
        opn = {"calm": 0.42, "open": 0.85, "wide": 1.15, "closed": 0.0, "narrow": 0.22}[eyes] * (1 - blink)
        lid = y + ry - 2 * ry * opn
        if opn > 0.03:
            mask = Image.new("L", im.size, 0)
            md = ImageDraw.Draw(mask)
            md.ellipse([x + lx - rx, y + ly - ry, x + lx + rx, y + ly + ry], fill=255)
            md.rectangle([0, 0, FW, lid], fill=0)
            im.paste(ink, mask=mask)
            hx, hy = x + lx - rx * 0.35, max(y + ly - ry * 0.35, lid + 12)
            d.ellipse([hx - 9, hy - 9, hx + 9, hy + 9], fill=(250, 250, 252))
        d.line([(x - rx * 1.5, lid + 4), (x, lid - 4), (x + rx * 1.5, lid + 4)], fill=ink, width=14, joint="curve")
        by = y - 100
        if brows == "up":
            d.line([(x - 46, by - 6), (x, by - 22), (x + 46, by - 6)], fill=ink, width=16, joint="curve")
        elif brows == "down":
            d.line([(x + s * 46, by - 10), (x - s * 40, by + 14)], fill=ink, width=16)
        elif brows == "sad":
            d.line([(x + s * 46, by + 10), (x - s * 40, by - 14)], fill=ink, width=16)
        else:
            d.line([(x - 58, by), (x + 58, by - 4)], fill=ink, width=20)
    my = cy + 118
    if mouth > 0.08:
        w, h = 26 + mouth * 8, 10 + mouth * 32
        d.ellipse([cx - w, my - h, cx + w, my + h], fill=(80, 22, 30), outline=ink, width=10)
    else:
        d.line([(cx - 34, my - smile * 6), (cx, my + smile * 14), (cx + 34, my - smile * 6)], fill=ink, width=12, joint="curve")
    path = path or os.path.join(TMP, f"face_{eyes}_{brows}_{mouth:.2f}_{smile:.2f}_{look[0]:.2f}_{look[1]:.2f}_{blink:.2f}.png")
    if not os.path.exists(path):
        im.save(path)
    return path


# ---------------------------------------------------------------- hero
class Hero:
    def __init__(self):
        import human
        self.h = human
        before = set(bpy.data.objects)
        body = human.make_person(gender=1.0, age=0.3, muscle=0.55, weight=0.38, height=0.55, skin="young_caucasian_male",
                                 hair=None, clothes=("namuhekam_male_polo_shirt", "cortu_cargo_pants", "shoes01"))
        self.body = body
        self.rig = [o for o in bpy.data.objects if o.type == "ARMATURE" and o not in before][0]
        new = [o for o in bpy.data.objects if o not in before]
        # drop the real face parts; the head is replaced by a sphere
        for o in new:
            if any(k in o.name for k in ("eyebrow", "eyelash", "high-poly", "teeth", "tongue")):
                bpy.data.objects.remove(o, do_unlink=True)
        # cut the head off the body mesh above the neck
        mw = body.matrix_world
        cut = (self.rig.matrix_world @ self.rig.data.bones["neck03"].head_local).z
        bm = bmesh.new()
        bm.from_mesh(body.data)
        kill = [v for v in bm.verts if (mw @ v.co).z > cut + 0.004]
        bmesh.ops.delete(bm, geom=kill, context="VERTS")
        bm.to_mesh(body.data)
        bm.free()
        # materials
        skin = toon("skin", "#f1f1f4", steps=((0.0, 0.6), (0.3, 0.84), (0.62, 1.0)))
        cols = {"shirt": "#8f9cb3", "polo": "#8f9cb3", "cargo": "#262d44", "shoes": "#f0efec"}
        for o in [o for o in bpy.data.objects if o not in before and o.type == "MESH"]:
            if o is body:
                o.data.materials.clear()
                o.data.materials.append(skin)
            else:
                key = next((k for k in cols if k in o.name), None)
                o.data.materials.clear()
                o.data.materials.append(toon("cl_" + o.name, cols.get(key, "#888888")))
            outline(o, 0.0045 if o is body else 0.005)
        # head: big sphere on the head bone
        bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=1.0)
        head = bpy.context.object
        head.name = "kai_head"
        for p in head.data.polygons:
            p.use_smooth = True
        self.face_mat = toon("face", "#ffffff", img=face_png(), steps=((0.0, 0.66), (0.3, 0.88), (0.6, 1.0)))
        head.data.materials.append(self.face_mat)
        outline(head, 0.012)
        hr = 0.155
        bpy.context.view_layer.update()
        # actual top of the (deformed) neck in the mesh
        dg = bpy.context.evaluated_depsgraph_get()
        ev = body.evaluated_get(dg)
        me = ev.to_mesh()
        pts = [body.matrix_world @ v.co for v in me.vertices]
        ev.to_mesh_clear()
        top = max(p.z for p in pts)
        ring = [p for p in pts if p.z > top - 0.02]
        base = sum(ring, Vector()) / len(ring)
        centre = Vector((base.x, base.y, top + hr * 0.93))  # sphere just covers the cut, a thin neck stays visible
        print("NECKTOP", top, base)
        head.parent = self.rig
        head.parent_type = "BONE"
        head.parent_bone = "head"
        bpy.context.view_layer.update()
        from mathutils import Matrix
        head.matrix_world = Matrix.Translation(centre) @ Matrix.Diagonal((hr * 1.03, hr, hr * 1.0, 1.0))
        self.head = head
        # red headband: open cylinder + knot + tails, parented to the head sphere
        red = toon("band", "#d8262e")
        bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=1.0, depth=0.16, end_fill_type="NOTHING")
        band = bpy.context.object
        band.data.materials.append(red)
        band.parent = head
        band.location = (0, 0, 0.42)
        band.scale = (0.925, 0.925, 1)
        so = band.modifiers.new("thick", "SOLIDIFY")
        so.thickness = 0.03
        outline(band, 0.02)
        for sd in (-1, 1):
            bpy.ops.mesh.primitive_cube_add(size=1)
            tail = bpy.context.object
            tail.data.materials.append(red)
            tail.parent = head
            tail.location = (sd * 0.05, 0.98, 0.28)
            tail.rotation_euler = (R(-35), sd * R(20), 0)
            tail.scale = (0.12, 0.025, 0.42)
            outline(tail, 0.02)
        self.band = band

    def face(self, **kw):
        tex = next(n for n in self.face_mat.node_tree.nodes if n.type == "TEX_IMAGE")
        tex.image = bpy.data.images.load(face_png(**kw), check_existing=True)

    def pose(self, **bones):
        self.h.pose(self.rig, **bones)


# ---------------------------------------------------------------- test scene
def street_tune(avoid=None):
    """matte road, thin frozen streaks instead of snow-like dots"""
    import random
    a = bpy.data.materials["asphalt"].node_tree.nodes["Principled BSDF"]
    a.inputs["Roughness"].default_value = 0.85
    old = bpy.data.objects.get("rain")
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    rnd = random.Random(3)
    bm = bmesh.new()
    for _ in range(1500):
        x, y, z = rnd.uniform(-3.5, 3.5), rnd.uniform(-1, 9), rnd.uniform(0.05, 4.5)
        if avoid is not None and (Vector((x, y, z)) - avoid).length < 0.7:
            continue
        ret = bmesh.ops.create_cone(bm, cap_ends=True, segments=5, radius1=0.0011, radius2=0.0011,
                                    depth=rnd.uniform(0.04, 0.08))
        for v in ret["verts"]:
            v.co += Vector((x, y, z))
    me = bpy.data.meshes.new("rain")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("rain", me)
    bpy.context.scene.collection.objects.link(o)
    m = bpy.data.materials.new("streak")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs[0].default_value = (0.55, 0.65, 0.95, 1)
    em.inputs[1].default_value = 0.6
    nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs[0])
    o.data.materials.append(m)
    o.visible_shadow = False


def setup(scale):
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.eevee.taa_render_samples = 16
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    sc.render.resolution_percentage = int(scale * 100)
    sc.view_settings.view_transform = "Standard"
    sc.render.image_settings.file_format = "PNG"


def main():
    out, shot = sys.argv[1], sys.argv[2]
    scale = float(sys.argv[3]) if len(sys.argv) > 3 else 0.5
    bpy.ops.wm.read_factory_settings(use_empty=True)
    setup(scale)
    import kai as K
    K.night_street()
    hero = Hero()
    hero.rig.location = (0.3, 1.6, 0.0)
    hero.rig.rotation_euler = (0, 0, R(10))
    import sleep as S
    arms = dict(S.rest_arms())
    if shot == "reach":
        arms.update({"upperarm01__R": (-70, 0, 40), "lowerarm01__R": (0, 0, 20)})
        hero.face(eyes="wide", brows="up", mouth=0.3)
    if shot == "hands":
        # right hand raised in front of the chest, fingers spread: checks the five-finger hand
        arms.update({"upperarm01__R": (38, 0, 26), "lowerarm01__R": (30, 0, 0), "wrist__R": (0, 0, 0)})
        for k in [k for k in arms if k.startswith("finger") and k.endswith("__R")]:
            arms[k] = (4, 0, 0)  # open hand, slight natural curl
        arms["finger1-1__R"] = (0, 0, -12)  # thumb out
    hero.pose(**arms)
    from lib import Cam
    cam = Cam()
    bpy.context.view_layer.update()
    hp = hero.head.matrix_world.translation
    if shot == "portrait":
        cam.set(hp + Vector((-0.15, -0.95, -0.05)), hp + Vector((0, 0, -0.08)), lens=45, fstop=2.8, shake=0)
    elif shot == "full":
        cam.set(Vector((-0.4, -2.4, 1.0)), Vector((0.3, 1.6, 0.85)), lens=35, fstop=4, shake=0)
    elif shot == "hands":
        hero.pose(**arms)
        bpy.context.view_layer.update()
        lh = hero.rig.matrix_world @ hero.rig.pose.bones["wrist.R"].head
        mid = (lh + hp) / 2
        cam.set(mid + Vector((-1.0, -1.3, 0.05)), mid, lens=40, fstop=5.6, shake=0)
    elif shot == "reach":
        cam.set(hp + Vector((-0.9, -1.4, 0.0)), hp + Vector((0.1, 0, -0.25)), lens=35, fstop=4, shake=0)
    else:
        cam.set(Vector((-1.2, -4.5, 0.55)), Vector((0.2, 3, 1.4)), lens=24, fstop=8, shake=0)
    street_tune(bpy.context.scene.camera.matrix_world.translation.copy())
    bpy.context.scene.render.filepath = out
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
