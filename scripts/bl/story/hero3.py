"""KAI v3 - 2D graphic-novel look (approved reference style: drawn round head, thin long neck, skinny real body,
drawn hands): hard 2-tone cel with tinted shadows + Freestyle ink lines. Based on v2: a REAL human body (MakeHuman: anatomical arms, hands with
five fingers, legs, rigged) + a big pale round head with a painted minimal face, no ears, red headband.
Cel shading (Shader-to-RGB ramp) + inverted-hull ink outlines, rendered in EEVEE.
usage: python3 hero2.py <out.png> <shot> [scale]      shot: portrait | full | wide | reach
"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "real"))
sys.path.insert(0, os.path.join(HERE, "..", "lie"))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "sleep"))
sys.path.insert(0, os.path.join(HERE, ".."))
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


def cel(name, color, shade=None, img=None, at=0.32):
    """hard two-tone cel: lit colour / tinted shadow colour, one crisp terminator"""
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
    ramp.color_ramp.interpolation = "CONSTANT"
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.0, (0, 0, 0, 1)
    e[1].position, e[1].color = at, (1, 1, 1, 1)
    nt.links.new(bw.outputs[0], ramp.inputs[0])
    lit = nt.nodes.new("ShaderNodeMix")
    lit.data_type = "RGBA"
    if img:
        tx = nt.nodes.new("ShaderNodeTexImage")
        tx.image = bpy.data.images.load(img, check_existing=True)
        base = tx.outputs["Color"]
        tint = nt.nodes.new("ShaderNodeMix")
        tint.data_type = "RGBA"
        tint.blend_type = "MULTIPLY"
        tint.inputs["Factor"].default_value = 1.0
        nt.links.new(base, tint.inputs[6])
        tint.inputs[7].default_value = hexc(shade)
        nt.links.new(tint.outputs[2], lit.inputs[6])
        nt.links.new(base, lit.inputs[7])
    else:
        lit.inputs[6].default_value = hexc(shade)
        lit.inputs[7].default_value = hexc(color)
    nt.links.new(ramp.outputs[0], lit.inputs[0])
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(lit.outputs[2], em.inputs[0])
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
    im = Image.new("RGB", (FW, FH), (245, 236, 232))
    d = ImageDraw.Draw(im)
    cx, cy = FW * 0.25, FH * 0.56
    ink = (24, 30, 62)  # navy, like the sheet
    lx, ly = look[0] * 16, look[1] * 12
    for s in (-1, 1):
        x, y = cx + s * 140, cy + 8
        rx, ry = 50, 62
        opn = {"calm": 0.95, "open": 0.85, "wide": 1.15, "closed": 0.0, "narrow": 0.22, "soft": 1.0, "strain": 0.72}[eyes] * (1 - blink)
        lid = y + ry - 2 * ry * opn
        if opn > 0.03:
            mask = Image.new("L", im.size, 0)
            md = ImageDraw.Draw(mask)
            md.ellipse([x + lx - rx, y + ly - ry, x + lx + rx, y + ly + ry], fill=255)
            md.rectangle([0, 0, FW, lid], fill=0)
            im.paste(ink, mask=mask)
            hx, hy = x + lx - rx * 0.35, max(y + ly - ry * 0.35, lid + 12)
            d.ellipse([hx - 7, hy - 7, hx + 7, hy + 7], fill=(250, 250, 252))
        if eyes == "soft" and opn > 0.03:                     # friendly: the lid follows the round eye
            d.line([(x + lx + rx * 1.28 * math.sin(q), y + ly + 6 - ry * 1.22 * math.cos(q)) for q in [i / 12 * 2.3 - 1.15 for i in range(13)]], fill=ink, width=10, joint="curve"); d.line([(x + 44 * q / 6, y - 112 + 14 * (q / 6) ** 2) for q in range(-6, 7)], fill=ink, width=12, joint="curve")
            continue
        if eyes == "soft":                                    # closed: a calm downward arc under the same brow
            d.line([(x + lx + 62 * q / 8, y + ly + 34 - 20 * (q / 8) ** 2) for q in range(-8, 9)], fill=ink, width=12, joint="curve"); d.line([(x + 44 * q / 6, y - 106 + 14 * (q / 6) ** 2) for q in range(-6, 7)], fill=ink, width=12, joint="curve")
            continue
        d.line([(x - rx * 1.45, lid + 6), (x - rx * 0.3, lid - 3), (x + rx * 0.6, lid - 2), (x + rx * 1.4, lid + 5)],
               fill=ink, width=11, joint="curve")
        d.line([(x - rx * 1.1, lid - 22), (x, lid - 27), (x + rx * 1.1, lid - 21)], fill=(120, 110, 130), width=5,
               joint="curve")  # lid crease
        by = y - 92
        if brows == "up":
            d.line([(x - 46, by - 6), (x, by - 22), (x + 46, by - 6)], fill=ink, width=16, joint="curve")
        elif brows == "hard":                                 # full effort: heavy, deep brows and the folds between them
            d.polygon([(x + s * 62, by - 24), (x - s * 44, by + 26), (x - s * 40, by + 44), (x + s * 60, by + 2)], fill=ink); d.line([(cx + s * 16, by - 6), (cx + s * 24, by + 30)], fill=(90, 70, 100), width=7); d.line([(x - 40, y + 82), (x, y + 92), (x + 40, y + 82)], fill=(120, 100, 130), width=6, joint="curve")
        elif brows == "down":
            d.line([(x + s * 46, by - 10), (x - s * 40, by + 14)], fill=ink, width=16)
        elif brows == "sad":
            d.line([(x + s * 46, by + 10), (x - s * 40, by - 14)], fill=ink, width=16)
        else:
            d.line([(x - 36, by + 2), (x, by - 5), (x + 38, by + 1)], fill=(70, 70, 100), width=6, joint="curve")
    my = cy + 165
    if mouth <= -1:                                           # -1 clenched teeth, -2 a shout; sweat in both
        w, a_, b_ = (86, 30, 34) if mouth > -1.5 else (78, 62, 74); out = [(cx - w, my + 8), (cx - w * .55, my - a_), (cx + w * .55, my - a_), (cx + w, my + 8), (cx + w * .60, my + b_), (cx - w * .60, my + b_)]; d.polygon(out, fill=(250, 248, 244) if mouth > -1.5 else (96, 24, 36))
        if mouth > -1.5:
            d.line([(cx - w, my + 5), (cx + w, my + 5)], fill=ink, width=6); [d.line([(cx + q * 27, my - a_), (cx + q * 27, my + b_)], fill=ink, width=5) for q in (-2, -1, 0, 1, 2)]
        else:
            d.polygon([(cx - w * .62, my - a_ + 6), (cx + w * .62, my - a_ + 6), (cx + w * .50, my - a_ + 26), (cx - w * .50, my - a_ + 26)], fill=(250, 248, 244)); d.ellipse([cx - 40, my + 26, cx + 40, my + 78], fill=(206, 88, 96)); d.polygon([(cx - 60, my + b_ + 3), (cx + 60, my + b_ + 3), (cx + 60, my + b_ + 30), (cx - 60, my + b_ + 30)], fill=(245, 236, 232))
        d.line(out + out[:2], fill=ink, width=11, joint="curve")
        for x, y in ((cx - 235, cy - 70), (cx + 228, cy - 20), (cx + 250, cy + 90), (cx - 215, cy + 70)):
            d.polygon([(x, y - 30), (x + 13, y), (x - 13, y)], fill=(150, 200, 236)); d.ellipse([x - 14, y - 12, x + 14, y + 16], fill=(150, 200, 236)); d.ellipse([x - 7, y - 4, x - 1, y + 4], fill=(255, 255, 255))
    elif mouth > 0.08:
        w, h = 26 + mouth * 8, 10 + mouth * 32
        d.ellipse([cx - w, my - h, cx + w, my + h], fill=(80, 22, 30), outline=ink, width=10)
    elif eyes == "soft":
        d.line([(cx + 58 * q / 8, my + smile * (14 - 24 * (q / 8) ** 2)) for q in range(-8, 9)], fill=ink, width=11, joint="curve")
    else:
        d.line([(cx - 22, my - smile * 6), (cx, my + smile * 12), (cx + 22, my - smile * 6)], fill=ink, width=9, joint="curve")
    path = path or os.path.join(TMP, f"face_{eyes}_{brows}_{mouth:.2f}_{smile:.2f}_{look[0]:.2f}_{look[1]:.2f}_{blink:.2f}.png")
    if not os.path.exists(path):
        im.save(path + ".%d.png" % os.getpid()); os.replace(path + ".%d.png" % os.getpid(), path)
    return path


# ---------------------------------------------------------------- hero
class Hero:
    def __init__(self):
        import human
        self.h = human
        before = set(bpy.data.objects)
        body = human.make_person(gender=1.0, age=0.3, muscle=0.5, weight=0.22, height=0.8, skin="young_caucasian_male",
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
        cut = (self.rig.matrix_world @ self.rig.data.bones["neck03"].head_local).z  # keep the lower neck
        # vertex heights with the body shape (shape keys) applied but no subdivision: indices match the base mesh
        saved = [(m, m.show_viewport) for m in body.modifiers if m.type in ("SUBSURF", "MULTIRES", "MASK")]
        for m, _ in saved:
            m.show_viewport = False
        bpy.context.view_layer.update()
        ev_ = body.evaluated_get(bpy.context.evaluated_depsgraph_get())
        me_ = ev_.to_mesh()
        wpts = [mw @ v.co for v in me_.vertices]
        zs = [p_.z for p_ in wpts]
        # find the neck from the geometry: the narrowest slice between shoulders and head
        H_ = max(zs)
        best = None
        z_ = 0.78 * H_
        while z_ < 0.95 * H_:
            sl = [abs(p_.x) for p_ in wpts if z_ <= p_.z < z_ + 0.006]
            if sl:
                wdt = max(sl)
                if best is None or wdt < best[1]:
                    best = (z_, wdt)
            z_ += 0.004
        cut = best[0] - 0.085  # cut edge hides under the collar
        self.neck_half = best[1]
        print("NECKCUT", H_, best)
        ev_.to_mesh_clear()
        for m, v in saved:
            m.show_viewport = v
        bm = bmesh.new()
        bm.from_mesh(body.data)
        bm.verts.ensure_lookup_table()
        assert len(zs) == len(bm.verts), (len(zs), len(bm.verts))
        kill = [bm.verts[i] for i, z in enumerate(zs) if z > cut + 0.004]
        bmesh.ops.delete(bm, geom=kill, context="VERTS")
        bm.to_mesh(body.data)
        bm.free()
        # materials
        skin = cel("skin", "#f5ece8", "#e2d6dc")  # near-flat, like the approved sheet
        cols = {"shirt": ("#8ea2cb", "#7a8db6"), "polo": ("#8ea2cb", "#7a8db6"), "cargo": ("#283356", "#1f2847"),
                "shoes": ("#f6f6f8", "#dcdde6")}
        for o in [o for o in bpy.data.objects if o not in before and o.type == "MESH"]:
            if o is body:
                o.data.materials.clear()
                o.data.materials.append(skin)
            else:
                key = next((k for k in cols if k in o.name), None)
                o.data.materials.clear()
                o.data.materials.append(cel("cl_" + o.name, *cols.get(key, ("#888888", "#555555"))))
            pass  # lines come from Freestyle
        # the pants waistband pokes through the back of the shirt: trim pants above the shirt hem
        dg = bpy.context.evaluated_depsgraph_get()
        new = [o for o in bpy.data.objects if o not in before]
        shirt = next((o for o in new if o.type == "MESH" and ("polo" in o.name or "shirt" in o.name)), None)
        pants = next((o for o in new if o.type == "MESH" and "cargo" in o.name), None)
        if shirt and pants:
            se = shirt.evaluated_get(dg).to_mesh()
            hem = min((shirt.matrix_world @ v.co).z for v in se.vertices)
            shirt.evaluated_get(dg).to_mesh_clear()
            hi = {v.index for v in pants.data.vertices if (pants.matrix_world @ v.co).z > hem + 0.05 and (pants.matrix_world @ v.co).y > 0.03}  # back only
            n_ev = len(pants.data.vertices)
            if hi:
                bm = bmesh.new()
                bm.from_mesh(pants.data)
                bm.verts.ensure_lookup_table()
                bmesh.ops.delete(bm, geom=[bm.verts[i] for i in hi], context="VERTS")
                bm.to_mesh(pants.data)
                bm.free()
            print("PANTS_TRIM", hem, len(hi), n_ev, len(pants.data.vertices))
        # head: big sphere on the head bone
        bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=1.0)
        head = bpy.context.object
        head.name = "kai_head"
        for p in head.data.polygons:
            p.use_smooth = True
        self.face_mat = cel("face", "#ffffff", "#e8dee6", img=face_png(), at=0.16)
        head.data.materials.append(self.face_mat)
        # head ink comes from Freestyle (an inverted hull drew a stray arc across the neck)
        hr = 0.132  # ~6.3 heads tall, as on the approved sheet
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
        rad = max(((p - base).to_2d().length for p in ring), default=0.04)
        print("NECKRAD", rad)
        # thin drawn neck (reference look): tapered tube from inside the collar up into the head
        neck_len = 0.13
        hr = 0.11 * (top + neck_len)  # head = 18% of body height, as on the approved sheet
        print("HR", hr)
        nb = top - 0.04
        nt_ = top + neck_len
        bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=self.neck_half * 1.0, radius2=self.neck_half * 0.85, depth=nt_ - nb, end_fill_type="TRIFAN",
                                        location=(base.x, base.y + 0.004, (nb + nt_) / 2))
        neck = bpy.context.object
        neck.name = "kai_neck"
        for p in neck.data.polygons:
            p.use_smooth = True
        neck.data.materials.append(skin)
        nmw = neck.matrix_world.copy()
        neck.parent = self.rig
        neck.parent_type = "BONE"
        neck.parent_bone = "neck03"
        bpy.context.view_layer.update()
        neck.matrix_world = nmw
        self.neck = neck
        centre = Vector((base.x, base.y + 0.006, nt_ + hr * 0.86))
        print("NECKTOP", top, base)
        head.parent = self.rig
        head.parent_type = "BONE"
        head.parent_bone = "head"
        bpy.context.view_layer.update()
        from mathutils import Matrix
        head.matrix_world = Matrix.Translation(centre) @ Matrix.Diagonal((hr * 1.03, hr, hr * 1.0, 1.0))
        self.head = head
        # red headband: open cylinder + knot + tails, parented to the head sphere
        red = cel("band", "#d8262e", "#8e1a2a")
        bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=1.0, depth=0.16, end_fill_type="NOTHING")
        band = bpy.context.object
        band.data.materials.append(red)
        band.parent = head
        band.location = (0, 0, 0.36)  # band ~28% down the head, as on the sheet
        band.scale = (0.94, 0.94, 0.95)  # thin band, as on the user's sheet
        so = band.modifiers.new("thick", "SOLIDIFY")
        so.thickness = 0.03
        pass
        for sd in (-1, 1):
            # bow at the back: two small lobes
            bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=1.0)
            lobe = bpy.context.object
            lobe.data.materials.append(red)
            lobe.parent = head
            # heart knot (user's sheet): two tilted lobes + a point below
            lobe.location = (sd * 0.095, 0.95, 0.39)
            lobe.rotation_euler = (0, sd * R(40), 0)
            lobe.scale = (0.095, 0.06, 0.14)
            # no ears, no nose: user asked for a clean round head
        self.band = band

    def face(self, **kw):
        tex = next(n for n in self.face_mat.node_tree.nodes if n.type == "TEX_IMAGE")  # skin tint lives in the texture
        tex.image = bpy.data.images.load(face_png(**kw), check_existing=True)

    def pose(self, **bones):
        self.h.pose(self.rig, **bones)


# ---------------------------------------------------------------- test scene
def relaxed(uaz=44, lax=-26):
    """approved-sheet stance: arms hang close to the body, soft open hands, feet under the hips"""
    d = {}
    for side, sg in (("L", -1), ("R", 1)):
        d[f"upperarm01__{side}"] = (3, 0, sg * uaz)
        d[f"lowerarm01__{side}"] = (lax, 0, sg * 12)  # +z brings the hand in toward the thigh
        d[f"clavicle__{side}"] = (0, 0, 0)
        d[f"wrist__{side}"] = (0, 0, sg * float(os.environ.get("WZ", "-14")))
        for i in (2, 3, 4, 5):
            d[f"finger{i}-1__{side}"] = (4 + 2 * i, 0, 0)
            d[f"finger{i}-2__{side}"] = (6 + 2 * i, 0, 0)
            d[f"finger{i}-3__{side}"] = (3, 0, 0)
        d[f"finger1-2__{side}"] = (5, 0, 0)
        d[f"upperleg01__{side}"] = (0, 0, -sg * 2.5)
    return d


def studio():
    """character-sheet backdrop: flat pale blue-grey, one warm key + cool fill"""
    sc = bpy.context.scene
    w = bpy.data.worlds.new("studio")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = hexc("#c9d8f4")
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0
    bpy.ops.object.light_add(type="SUN", rotation=(R(55), 0, R(-35)))
    bpy.context.object.data.energy = 4.0
    bpy.context.object.data.color = (1.0, 0.95, 0.88)
    bpy.ops.object.light_add(type="SUN", rotation=(R(70), 0, R(140)))
    bpy.context.object.data.energy = 0.6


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
    sc.render.use_freestyle = True
    sc.render.line_thickness_mode = "ABSOLUTE"
    sc.render.line_thickness = 4.0 * scale  # ~4 px at 1080 wide, like the reference ink
    vl = sc.view_layers[0]
    vl.use_freestyle = True
    fs = vl.freestyle_settings
    ls = fs.linesets[0] if fs.linesets else fs.linesets.new("ink")
    ls.select_by_visibility = True
    ls.select_by_edge_types = True
    ls.select_silhouette = ls.select_border = ls.select_crease = True
    ls.select_by_collection = False  # ink on everything: the street is drawn too
    st = ls.linestyle or bpy.data.linestyles.new("ink")
    ls.linestyle = st
    st.color = (0.05, 0.06, 0.14)  # dark navy ink
    st.thickness = 1.0
    st.chaining = "PLAIN"
    fs.crease_angle = math.radians(80)  # fewer fold lines, cleaner like the sheet


def main():
    out, shot = sys.argv[1], sys.argv[2]
    scale = float(sys.argv[3]) if len(sys.argv) > 3 else 0.5
    bpy.ops.wm.read_factory_settings(use_empty=True)
    setup(scale)
    turn = shot == "turn"
    if turn:
        studio()
    else:
        import kai as K
        K.night_street()
    hero = Hero()
    hero.rig.location = (0.3, 1.6, 0.0)
    hero.rig.rotation_euler = (0, 0, R(float(sys.argv[4]) if turn else 10))
    import sleep as S
    arms = relaxed(float(os.environ.get("UAZ", "34")), float(os.environ.get("LAX", "-38")))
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
    elif turn:
        cam.set(Vector((0.3, -3.2, 0.95)), Vector((0.3, 1.6, 0.86)), lens=50, fstop=11, shake=0)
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
    if not turn:
        street_tune(bpy.context.scene.camera.matrix_world.translation.copy())
    bpy.context.scene.render.filepath = out
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
