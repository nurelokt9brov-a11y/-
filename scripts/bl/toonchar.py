"""Blender (bpy) cartoon character in the reference style: wide smooth head with a painted face,
cylinder body with real clothing layers, thin black limbs, inverted-hull outlines, soft Cycles lighting.

usage: python3 toonchar.py <out.png> [scale]
"""
import math, sys, os
import bpy, bmesh
from mathutils import Vector
from PIL import Image, ImageDraw

OUT = sys.argv[1] if len(sys.argv) > 1 else "/tmp/char.png"
SCALE = float(sys.argv[2]) if len(sys.argv) > 2 else 0.5
TMP = os.path.dirname(os.path.abspath(OUT))

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
INK = (0.03, 0.025, 0.035, 1)


# ---------------- materials ----------------
def mat(name, color, rough=0.6, sheen=0.0, tex=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = color
    b.inputs["Roughness"].default_value = rough
    if sheen:
        b.inputs["Sheen Weight"].default_value = sheen
    if tex:
        im = nt.nodes.new("ShaderNodeTexImage")
        im.image = bpy.data.images.load(tex)
        nt.links.new(im.outputs["Color"], b.inputs["Base Color"])
    return m


def outline_mat():
    m = bpy.data.materials.new("outline")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = INK
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    nt.links.new(geo.outputs["Backfacing"], mix.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mix.inputs[1])
    nt.links.new(em.outputs["Emission"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return m


OUTLINE = outline_mat()


def finish(o, m, sub=2, outline=0.012, smooth=True):
    """assign material, smooth, subdivide, add inverted-hull outline"""
    o.data.materials.clear()
    o.data.materials.append(m)
    o.data.materials.append(OUTLINE)
    if sub:
        s = o.modifiers.new("sub", "SUBSURF")
        s.levels = sub
        s.render_levels = sub
    if smooth:
        for p in o.data.polygons:
            p.use_smooth = True
    if False and outline:
        so = o.modifiers.new("outline", "SOLIDIFY")
        so.thickness = outline
        so.offset = 1
        so.use_flip_normals = False
        so.use_rim = False
        so.material_offset = 1
    return o


def sphere(name, r, loc, scale=(1, 1, 1), seg=32, rings=16):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=seg, ring_count=rings, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    bpy.ops.object.transform_apply(scale=True)
    return o


def tube(name, a, b, r, verts=16):
    a, b = Vector(a), Vector(b)
    d = b - a
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d.length, vertices=verts, location=(a + b) / 2)
    o = bpy.context.object
    o.name = name
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    return o


# ---------------- face texture ----------------
FW, FH = 2048, 1024


def face_png(path, skin=(255, 244, 228)):
    im = Image.new("RGB", (FW, FH), skin)
    d = ImageDraw.Draw(im)
    cx, cy = FW * 0.25, FH * 0.555
    ink = (22, 18, 26)
    # eyes: half-lidded black ovals under a lid line (sly / unimpressed look)
    for s in (-1, 1):
        ex, ey = cx + s * 100, cy - 10
        rx, ry = 30, 38
        eye = Image.new("L", (FW, FH), 0)
        ImageDraw.Draw(eye).ellipse([ex - rx, ey - ry, ex + rx, ey + ry], fill=255)
        ImageDraw.Draw(eye).rectangle([0, 0, FW, ey - ry * 0.35], fill=0)
        im.paste(ink, (0, 0), eye)
        d.line([(ex - rx * 1.45, ey - ry * 0.3), (ex, ey - ry * 0.42), (ex + rx * 1.45, ey - ry * 0.3)], fill=ink, width=16, joint="curve")
        # thick brows, one raised
        lift = 22 if s > 0 else 0
        d.line([(ex - 62, ey - 92 - (8 if s < 0 else lift)), (ex, ey - 112 - lift), (ex + 62, ey - 98 - lift * 0.6)], fill=ink, width=30, joint="curve")
    # small smirk
    d.arc([cx - 46, cy + 40, cx + 62, cy + 120], start=20, end=150, fill=ink, width=14)
    im.save(path)


# ---------------- character ----------------
def character(loc=(0, 0, 0)):
    X, Y, Z = loc
    skin = (1.0, 0.95, 0.89, 1)
    face_png(os.path.join(TMP, "face.png"))
    m_face = mat("face", skin, 0.55, tex=os.path.join(TMP, "face.png"))
    m_ink = mat("ink", INK, 0.45)
    m_shirt = mat("shirt", (0.95, 0.94, 0.9, 1), 0.75, sheen=0.3)
    m_vest = mat("vest", (0.03, 0.05, 0.13, 1), 0.7, sheen=0.4)
    m_tie = mat("tie", (0.85, 0.42, 0.12, 1), 0.5)
    m_hair = mat("hair", (0.07, 0.03, 0.012, 1), 0.6)
    m_btn = mat("button", (0.85, 0.72, 0.35, 1), 0.3)

    hip = 0.72
    # ---- body: rounded cylinder (shirt) ----
    bpy.ops.mesh.primitive_cylinder_add(radius=0.175, depth=0.5, vertices=32, location=(X, Y, Z + hip + 0.25))
    body = bpy.context.object
    bm = bmesh.new()
    bm.from_mesh(body.data)
    bmesh.ops.bevel(bm, geom=[e for e in bm.edges if len(e.link_faces) == 2 and abs(e.link_faces[0].normal.z) > 0.9 or (len(e.link_faces) == 2 and abs(e.link_faces[1].normal.z) > 0.9)], offset=0.07, segments=4, affect="EDGES")
    bm.to_mesh(body.data)
    bm.free()
    finish(body, m_shirt, sub=1, outline=0.014)

    # ---- vest: open-front shell over the shirt ----
    bpy.ops.mesh.primitive_cylinder_add(radius=0.182, depth=0.44, vertices=48, location=(X, Y, Z + hip + 0.24), end_fill_type="NOTHING")
    vest = bpy.context.object
    bm = bmesh.new()
    bm.from_mesh(vest.data)
    # cut a V opening at the front (-Y)
    kill = [v for v in bm.verts if v.co.y < -0.12 and abs(v.co.x) < 0.05 + (v.co.z + 0.22) * 0.12]
    bmesh.ops.delete(bm, geom=kill, context="VERTS")
    bm.to_mesh(vest.data)
    bm.free()
    so = vest.modifiers.new("thick", "SOLIDIFY")
    so.thickness = 0.012
    finish(vest, m_vest, sub=1, outline=0.01)
    # buttons
    for i in range(3):
        b = sphere(f"btn{i}", 0.012, (X + 0.05, Y - 0.178, Z + hip + 0.12 + i * 0.1))
        finish(b, m_btn, sub=0, outline=0.004)

    # ---- tie + collar ----
    bm = bmesh.new()
    pts = [(-0.022, 0.46), (0.022, 0.46), (0.03, 0.2), (0, 0.15), (-0.03, 0.2)]
    vs = [bm.verts.new((X + x, Y - 0.181, Z + hip + z)) for x, z in pts]
    bm.faces.new(vs)
    me = bpy.data.meshes.new("tie")
    bm.to_mesh(me)
    tie = bpy.data.objects.new("tie", me)
    bpy.context.collection.objects.link(tie)
    so = tie.modifiers.new("thick", "SOLIDIFY")
    so.thickness = 0.008
    finish(tie, m_tie, sub=0, outline=0.006)
    for s in (-1, 1):
        bm = bmesh.new()
        vs = [bm.verts.new((X + x, Y - 0.17 + abs(x) * 0.25, Z + hip + z)) for x, z in [(s * 0.01, 0.5), (s * 0.1, 0.5), (s * 0.035, 0.42)]]
        bm.faces.new(vs)
        me = bpy.data.meshes.new("collar")
        bm.to_mesh(me)
        c = bpy.data.objects.new("collar", me)
        bpy.context.collection.objects.link(c)
        so = c.modifiers.new("thick", "SOLIDIFY")
        so.thickness = 0.01
        finish(c, m_shirt, sub=0, outline=0.006)

    # ---- head: wide squashed sphere with painted face ----
    hz = Z + hip + 0.5 + 0.03 + 0.21
    head = sphere("head", 0.25, (X, Y, hz), scale=(1.06, 1.0, 0.94), seg=48, rings=24)
    finish(head, m_face, sub=1, outline=0.016)
    # neck
    n = tube("neck", (X, Y, Z + hip + 0.48), (X, Y, hz - 0.15), 0.03)
    finish(n, m_ink, sub=0, outline=0)

    # ---- hair: cap with side part + swoop ----
    if os.environ.get("NOHAIR"): return
    hair = sphere("hair", 0.258, (X, Y + 0.004, hz + 0.008), scale=(1.06, 1.0, 0.94), seg=48, rings=24)
    bm = bmesh.new()
    bm.from_mesh(hair.data)
    def keep(v):
        x, y, z = v.co.x - X, v.co.y - Y, v.co.z - hz
        h = math.hypot(x, y) + 1e-6
        front = max(0.0, -y) / h  # 1 at the face, 0 at sides/back
        lim = 0.07 + front ** 1.5 * 0.1 - (0.025 if x < -0.04 else 0) * front
        return z > lim
    cut = [v for v in bm.verts if not keep(v)]
    bmesh.ops.delete(bm, geom=cut, context="VERTS")
    bm.to_mesh(hair.data)
    bm.free()
    so = hair.modifiers.new("thick", "SOLIDIFY")
    so.thickness = 0.02
    finish(hair, m_hair, sub=1, outline=0.012)


    # ---- arms (thin black, slight bend) + hands ----
    for s in (-1, 1):
        sh = Vector((X + s * 0.17, Y, Z + hip + 0.42))
        el = sh + Vector((s * 0.06, -0.02, -0.27))
        ha = el + Vector((s * 0.02, -0.08, -0.24))
        for a, b, nm in ((sh, el, "ua"), (el, ha, "fa")):
            t = tube(nm, a, b, 0.013)
            finish(t, m_ink, sub=0, outline=0)
        for p, r in ((el, 0.013), (ha, 0.038)):
            j = sphere("j", r, p)
            finish(j, m_ink, sub=0, outline=0)
    # ---- legs + feet ----
    for s in (-1, 1):
        a = Vector((X + s * 0.07, Y, Z + hip + 0.04))
        b = Vector((X + s * 0.075, Y, Z + 0.04))
        t = tube("leg", a, b, 0.014)
        finish(t, m_ink, sub=0, outline=0)
        f = sphere("foot", 0.042, (b.x, b.y - 0.03, Z + 0.035), scale=(1.0, 1.6, 0.7))
        finish(f, m_ink, sub=0, outline=0)


# ---------------- set: office/workshop wall, window light ----------------
def set_dressing():
    m_wall = mat("wall", (0.78, 0.82, 0.86, 1), 0.85)
    m_floor = mat("floor", (0.45, 0.33, 0.24, 1), 0.6)
    m_wood = mat("wood", (0.62, 0.42, 0.24, 1), 0.55)
    bpy.ops.mesh.primitive_plane_add(size=20, location=(0, 0, 0))
    fl = bpy.context.object
    fl.data.materials.append(m_floor)
    bpy.ops.mesh.primitive_plane_add(size=20, location=(0, 2.2, 5), rotation=(math.pi / 2, 0, 0))
    wall = bpy.context.object
    wall.data.materials.append(m_wall)
    # window frame (bright)
    m_win = mat("win", (1, 1, 1, 1), 0.2)
    m_win.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1, 0.97, 0.9, 1)
    m_win.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 3
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0.85, 2.18, 1.9), rotation=(math.pi / 2, 0, 0))
    w = bpy.context.object
    w.scale = (1.1, 1.3, 1)
    w.data.materials.append(m_win)
    for x in (0.3, 0.85, 1.4):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x, 2.16, 1.9))
        o = bpy.context.object
        o.scale = (0.04, 0.03, 1.32)
        finish(o, m_wall, sub=0, outline=0.006, smooth=False)
    for z in (1.25, 1.9, 2.55):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0.85, 2.16, z))
        o = bpy.context.object
        o.scale = (1.14, 0.03, 0.04)
        finish(o, m_wall, sub=0, outline=0.006, smooth=False)
    # workbench behind-right
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0.9, 0.9, 0.78))
    t = bpy.context.object
    t.scale = (1.2, 0.6, 0.05)
    finish(t, m_wood, sub=0, outline=0.01, smooth=False)
    for x in (0.38, 1.42):
        for y in (0.68, 1.12):
            bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, 0.38))
            o = bpy.context.object
            o.scale = (0.05, 0.05, 0.76)
            finish(o, m_wood, sub=0, outline=0.008, smooth=False)
    # paint cans
    for i, c in enumerate([(0.15, 0.35, 0.8, 1), (0.95, 0.8, 0.15, 1), (0.85, 0.2, 0.2, 1)]):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.07, depth=0.14, location=(0.55 + i * 0.2, 0.85, 0.88))
        o = bpy.context.object
        finish(o, mat(f"can{i}", c, 0.4), sub=0, outline=0.006)


def lights_camera():
    world = bpy.data.worlds.new("w")
    scene.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.75, 0.82, 0.92, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy = 3.2
    sun.color = (1.0, 0.95, 0.86)
    sun.angle = math.radians(8)
    so = bpy.data.objects.new("sun", sun)
    so.rotation_euler = (Vector((0, 0, 1)) - Vector((-3, -4, 5))).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(so)
    area = bpy.data.lights.new("fill", "AREA")
    area.energy = 120
    area.size = 3
    ao = bpy.data.objects.new("fill", area)
    ao.location = (-2.2, -2.5, 2.4)
    ao.rotation_euler = (Vector((0, 0, 1.2)) - ao.location).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(ao)
    cam = bpy.data.cameras.new("cam")
    cam.lens = 50
    cam.dof.use_dof = True
    cam.dof.focus_distance = 2.9
    cam.dof.aperture_fstop = 2.8
    co = bpy.data.objects.new("cam", cam)
    co.location = (0.35, -2.85, 1.26)
    d = Vector((0, 0, 1.04)) - co.location
    co.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(co)
    scene.camera = co


character()
set_dressing()
lights_camera()

r = scene.render
r.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 48
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 4
r.resolution_x, r.resolution_y = 1080, 1920
r.resolution_percentage = int(SCALE * 100)
r.film_transparent = False
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
r.use_freestyle = True
r.line_thickness_mode = "ABSOLUTE"
r.line_thickness = 5.0 * SCALE
vl = scene.view_layers[0]
vl.use_freestyle = True
fs = vl.freestyle_settings
ls = fs.linesets[0] if fs.linesets else fs.linesets.new("lines")
ls.select_by_visibility = True
ls.select_by_edge_types = True
ls.select_silhouette = True
ls.select_border = True
ls.select_crease = False
ls.select_external_contour = True
if ls.linestyle is None:
    ls.linestyle = bpy.data.linestyles.new("ink")
ls.linestyle.color = (0.03, 0.025, 0.035)
ls.linestyle.thickness = 3.0
r.filepath = OUT
bpy.ops.render.render(write_still=True)
print("saved", OUT)
