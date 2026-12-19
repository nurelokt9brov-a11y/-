"""the transmitter on the northern tower platform: a real-looking relay cabinet with a nameplate,
dials, switches, cables up to the dish and a big guarded red TRANSMIT button"""
import os, math
import bpy
from mathutils import Vector
import world as W
import screens as SC

R = math.radians


def _tube(name, pts, r, mat):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r
    cu.bevel_resolution = 3
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(pts) - 1)
    for p, c in zip(sp.bezier_points, pts):
        p.co = c
        p.handle_left_type = p.handle_right_type = "AUTO"
    o = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(mat)
    return o


def _stripes_png():
    from PIL import Image, ImageDraw
    p = os.path.join(W.TMP, "hazard_stripes.png")
    if os.path.exists(p):
        return p
    im = Image.new("RGB", (512, 512), (240, 190, 20))
    d = ImageDraw.Draw(im)
    for k in range(-8, 8):
        x = k * 80
        d.polygon([(x, 512), (x + 40, 512), (x + 552, 0), (x + 512, 0)], fill=(25, 25, 25))
    im.save(p)
    return p


def build(NT, pz, dish_pos):
    x0, y0 = NT[0] + 1.6, NT[1] + 3.2
    fy = y0 - 0.36  # front face
    body = W.pbr("cab", "#4a5a50", "#36443b", rough=0.55, metal=0.6, scale=3, bump=0.15)
    dark = W.pbr("cabdark", "#1e2224", rough=0.5, metal=0.5, scale=4)
    chrome = W.pbr("cabchrome", "#b8bcc0", rough=0.25, metal=1.0, scale=4)
    rubber = W.pbr("cabcable", "#151515", rough=0.7, scale=4)
    # cabinet body, plinth, roof and side vents
    W.box("cabinet", (1.3, 0.72, 2.2), (x0, y0, pz + 1.2), body, bevel=0.03)
    W.box("cabplinth", (1.4, 0.8, 0.1), (x0, y0, pz + 0.05), dark)
    W.box("cabroof", (1.42, 0.84, 0.06), (x0, y0, pz + 2.33), dark, bevel=0.01)
    for k in range(7):
        for sx in (-1, 1):
            W.box("vent%d%d" % (k, sx), (0.02, 0.5, 0.025), (x0 + sx * 0.66, y0, pz + 0.9 + k * 0.08), dark)
    # nameplate
    plate = W.text_png(["NORTH RELAY", "LONG-RANGE TRANSMITTER"], os.path.join(W.TMP, "nrelay.png"), (1024, 300),
                       fg=(250, 250, 245), bg=(160, 30, 24), font=68, glow=False)
    W.panel("cabplate", 1.0, 0.25, (x0, fy - 0.005, pz + 2.1), W.emis("cabplatem", "#ffffff", 0.9, img=plate))
    # screen in a bezel
    W.box("devbezel", (0.72, 0.03, 0.48), (x0, fy - 0.01, pz + 1.7), dark, bevel=0.01)
    W.panel("devscr", 0.62, 0.4, (x0, fy - 0.03, pz + 1.7), W.emis("devscr", "#88ffaa", 1.4,
            img=SC.term(["SAT LINK: READY", "TOWERS: 9", "", "[ TRANSMIT ]"], "dev0", font=60)))
    # dials and toggle switches on the left/right of the button
    for i in range(3):
        W.cyl("dial%d" % i, 0.045, 0.04, (x0 - 0.55 + i * 0.12, fy - 0.03, pz + 1.3), chrome, rot=(R(90), 0, 0), verts=20)
        W.box("dialmk%d" % i, (0.008, 0.005, 0.04), (x0 - 0.55 + i * 0.12, fy - 0.052, pz + 1.32), W.emis("dialmk", "#ffffff", 2))
    for i in range(3):
        W.box("tgl%d" % i, (0.02, 0.06, 0.02), (x0 + 0.3 + i * 0.11, fy - 0.04, pz + 1.3), chrome, rot=(R(-25), 0, 0))
        W.box("tled%d" % i, (0.03, 0.01, 0.02), (x0 + 0.3 + i * 0.11, fy - 0.01, pz + 1.38), W.emis("tled%d" % i, "#5cff8a", 6))
    # big red mushroom button inside a yellow-black guard ring, flip cover hinged open above
    bx, bz = x0, pz + 1.25
    haz = W.emis("hazard", "#ffffff", 0.8, img=_stripes_png())
    W.box("btnplate", (0.42, 0.02, 0.3), (bx, fy - 0.015, bz), haz)
    W.cyl("btnring", 0.13, 0.06, (bx, fy - 0.05, bz), W.pbr("btnringm", "#e8c020", rough=0.4, scale=4), rot=(R(90), 0, 0), verts=32)
    W.cyl("btnstem", 0.06, 0.06, (bx, fy - 0.09, bz), dark, rot=(R(90), 0, 0), verts=24)
    W.cyl("devbtn", 0.095, 0.05, (bx, fy - 0.13, bz), W.emis("devbtn", "#ff4020", 3), rot=(R(90), 0, 0), verts=32)
    cov = W.box("btncover", (0.3, 0.02, 0.26), (bx, fy - 0.2, bz + 0.2), W.pbr("btncov", "#cfd6dc", rough=0.15, metal=0.0, scale=4),
                rot=(R(-60), 0, 0))
    lbl = W.text_png(["TRANSMIT"], os.path.join(W.TMP, "transmit.png"), (512, 120), fg=(255, 255, 255), bg=(30, 30, 30), font=80, glow=False)
    W.panel("btnlbl", 0.3, 0.07, (bx, fy - 0.03, bz - 0.21), W.emis("btnlblm", "#ffffff", 1.0, img=lbl))
    # antenna mast on the roof + thick cables from the cabinet to the dish and down the tower
    W.cyl("cabmast", 0.025, 1.6, (x0 + 0.5, y0 + 0.2, pz + 3.15), chrome, verts=8)
    W.cyl("cabmasttip", 0.05, 0.05, (x0 + 0.5, y0 + 0.2, pz + 3.97), W.emis("cabtip", "#ff3020", 10), verts=8)
    dx, dy, dz = dish_pos
    _tube("cable1", [Vector((x0 - 0.55, y0 + 0.1, pz + 2.25)), Vector((x0 - 1.4, y0 + 0.3, pz + 2.4)), Vector((dx + 0.3, dy + 0.1, pz + 1.0)),
                     Vector((dx, dy, pz + 1.6))], 0.035, rubber)
    _tube("cable2", [Vector((x0 - 0.55, y0 - 0.1, pz + 0.3)), Vector((x0 - 1.2, y0 - 0.2, pz + 0.04)), Vector((dx + 0.4, dy - 0.2, pz + 0.04)),
                     Vector((dx + 0.1, dy, pz + 0.5))], 0.03, rubber)
    _tube("cable3", [Vector((x0 + 0.6, y0 + 0.3, pz + 0.2)), Vector((x0 + 1.4, y0 + 0.6, pz + 0.04)), Vector((NT[0] + 4.0, NT[1] + 4.0, pz + 0.1)),
                     Vector((NT[0] + 4.0, NT[1] + 4.0, pz - 3.0))], 0.03, rubber)
    W.light("POINT", (x0, fy - 0.5, pz + 1.6), 0.0, (0.45, 1.0, 0.6), 0.3).name = "devglow"
    W.light("SPOT", (x0 - 0.6, fy - 1.6, pz + 2.6), 60, (1.0, 0.85, 0.65), 0.2, target=(x0, fy, pz + 1.3)).data.spot_size = R(55)
    return dict(button=Vector((bx, fy - 0.16, bz)))


def dish(name, loc, radius, mat, tilt=R(-35), yaw=0.0, post=2.4, post_mat=None):
    """parabolic shell on a post with a feed arm"""
    x, y, z = loc
    if post:
        W.cyl(name + "post", 0.15, post, (x, y, z - post / 2), post_mat or mat, verts=10)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=20, radius=1, location=(0, 0, 0))
    d = bpy.context.object
    d.name = name
    me = d.data
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y > -0.45], context="VERTS")
    for v in bm.verts:
        v.co.y += 1.0  # rim near y=0.55, bowl opening toward +y
    bm.to_mesh(me)
    bm.free()
    d.scale = (radius, radius * 0.9, radius)
    sol = d.modifiers.new("s", "SOLIDIFY")
    sol.thickness = 0.04
    d.data.materials.append(mat)
    d.location = (x, y, z)
    d.rotation_euler = (tilt, 0, yaw)
    bpy.ops.object.shade_smooth()
    W.cyl(name + "feed", 0.04, radius * 1.1, (0, 0, 0), post_mat or mat, verts=8)
    f = bpy.data.objects[name + "feed"]
    f.parent = d
    f.location = (0, 0.55 + 0.45, 0)
    f.rotation_euler = (R(90), 0, 0)
    f.scale = (1 / radius, 1 / (radius * 0.9), 1 / radius)
    return d
