"""one rendered still of FACILITY A - a research complex outside the city (dish, towers, labs, fence)
used as the base picture of the old recording on the CRT and the photos in the lab corridor.
usage: python3 facility3d.py <out.png> [view 0|1|2]"""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
import world as W  # noqa: E402

R = math.radians


def build():
    W.setup(1.0, 32)
    sc = bpy.context.scene
    sc.render.film_transparent = False
    try:
        sc.render.use_freestyle = False
    except Exception:
        pass
    W.world_sky("#5d86b8", "#e8c79a", 1.2)
    sun = W.light("SUN", (0, 0, 30), 4.0, (1.0, 0.9, 0.78), 0.5, rot=(R(55), 0, R(-35)))
    sun.data.angle = R(2)
    grass = W.pbr("fgrass", "#4f7a3a", "#3b5e2c", rough=0.95, scale=0.6, bump=0.3)
    conc = W.pbr("fconc", "#c9cbc6", "#aeb1ab", rough=0.8, scale=1.5, bump=0.1)
    dark = W.pbr("fdark", "#3a3f45", rough=0.6, metal=0.3, scale=2)
    white = W.pbr("fwhite", "#e8ebee", "#d5d9dd", rough=0.45, metal=0.1, scale=1)
    red = W.pbr("fred", "#b8322a", rough=0.5, scale=1)
    road = W.pbr("froad", "#4a4a48", "#3c3c3a", rough=0.9, scale=1, bump=0.1)
    glass = W.windows_mat("fwin", seed=3, lit=0.15, base="#2d3e4f", bay=2.2, floor=3.2)
    # rolling ground
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=120, y_subdivisions=120, size=900)
    g = bpy.context.object
    for v in g.data.vertices:
        x, y = v.co.x, v.co.y
        d = math.hypot(x, y)
        v.co.z = max(0, d - 90) * 0.05 * (1 + 0.6 * math.sin(x * 0.012) * math.cos(y * 0.015)) + math.sin(x * 0.03) * 0.6
    g.data.materials.append(grass)
    bpy.ops.object.shade_smooth()
    # far hills
    rnd = random.Random(5)
    for i in range(14):
        a = R(rnd.uniform(20, 160))
        r = rnd.uniform(260, 380)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1, location=(math.cos(a) * r, math.sin(a) * r, -20))
        o = bpy.context.object
        o.scale = (rnd.uniform(60, 120), rnd.uniform(40, 80), rnd.uniform(35, 70))
        o.data.materials.append(W.pbr("fhill%d" % i, "#5f7f6a", "#506d5a", rough=1, scale=0.05))
        bpy.ops.object.shade_smooth()
    # main lab blocks (stepped, glass bands)
    W.box("main", (46, 22, 12), (0, 20, 6), conc, bevel=0.2)
    W.box("mainwin", (46.2, 22.2, 3.2), (0, 20, 5.0), glass)
    W.box("mainwin2", (46.2, 22.2, 3.2), (0, 20, 9.4), glass)
    W.box("wingL", (20, 30, 8), (-34, 26, 4), conc, bevel=0.2)
    W.box("wingLw", (20.2, 30.2, 2.6), (-34, 26, 4.6), glass)
    W.box("wingR", (18, 16, 16), (31, 14, 8), conc, bevel=0.2)
    for k in range(3):
        W.box("wingRw%d" % k, (18.2, 16.2, 2.4), (31, 14, 3.5 + k * 4.2), glass)
    W.box("roofbox", (10, 6, 3), (-8, 22, 13.5), dark)
    W.box("entr", (12, 5, 4.5), (0, 7.5, 2.25), glass)
    W.box("canopy", (16, 7, 0.5), (0, 7, 4.8), white)
    # big radar dish on a lattice tower
    tx, ty = 26, 44
    for sx in (-1, 1):
        for sy in (-1, 1):
            W.cyl("leg%d%d" % (sx, sy), 0.35, 26, (tx + sx * 3, ty + sy * 3, 13), dark, rot=(sy * R(-5), sx * R(5), 0), verts=8)
    for k in range(5):
        W.box("ring%d" % k, (6.6 - k * 0.3, 6.6 - k * 0.3, 0.3), (tx, ty, 3 + k * 5.5), dark)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1, location=(tx, ty - 1, 32))
    dish = bpy.context.object
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="DESELECT")
    bpy.ops.object.mode_set(mode="OBJECT")
    for v in dish.data.vertices:
        v.select = v.co.y > 0.35
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.delete(type="VERT")
    bpy.ops.object.mode_set(mode="OBJECT")
    dish.scale = (11, 6, 11)
    dish.rotation_euler = (R(-35), 0, R(20))
    sol = dish.modifiers.new("s", "SOLIDIFY")
    sol.thickness = 0.03
    dish.data.materials.append(white)
    bpy.ops.object.shade_smooth()
    W.cyl("feed", 0.3, 7, (tx + 1.2, ty - 4.5, 34.5), dark, rot=(R(-35 + 90), 0, R(20)), verts=12)
    # two antenna masts with red tips + a water tower
    for i, (x, y, hgt) in enumerate(((-30, 52, 48), (-48, 10, 36))):
        W.cyl("mast%d" % i, 0.5, hgt, (x, y, hgt / 2), white, verts=12)
        for k in range(0, int(hgt), 8):
            W.cyl("mstripe%d_%d" % (i, k), 0.55, 4, (x, y, k + 2), red, verts=12)
        W.cyl("mtip%d" % i, 0.9, 0.9, (x, y, hgt + 0.4), W.emis("mtipm%d" % i, "#ff3020", 12), verts=12)
    W.cyl("tank", 5, 6, (-14, 50, 22), white, verts=40)
    for k in range(4):
        a = R(45 + 90 * k)
        W.cyl("tleg%d" % k, 0.3, 19, (-14 + 4 * math.cos(a), 50 + 4 * math.sin(a), 9.5), dark, verts=8)
    # domes
    for i, (x, y, r) in enumerate(((44, 36, 7), (-22, -2, 5))):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=r, location=(x, y, 0))
        o = bpy.context.object
        o.data.materials.append(white)
        bpy.ops.object.shade_smooth()
    # road, car park lines, perimeter fence with posts and lamps
    W.box("road", (8, 160, 0.1), (0, -70, 0.05), road)
    W.box("plaza", (70, 22, 0.1), (0, -3, 0.06), road)
    fy = -16
    for x in range(-70, 71, 4):
        if abs(x) < 6:
            continue
        W.cyl("fp%d" % x, 0.08, 3.2, (x, fy, 1.6), dark, verts=6)
    for side in (-1, 1):
        for z in (1.0, 2.0, 3.0):
            W.box("fw%d_%s" % (side, z), (64, 0.04, 0.04), (side * 38, fy, z), dark)
    W.box("gatehouse", (4, 3.5, 3), (8, fy - 3, 1.5), white)
    W.box("gatebar", (6, 0.15, 0.15), (2.8, fy, 1.1), red)
    for x in (-60, -36, -12, 12, 36, 60):
        W.cyl("lp%d" % x, 0.12, 8, (x, fy + 1.5, 4), dark, verts=6)
        W.box("lph%d" % x, (1.2, 0.5, 0.25), (x, fy + 1.5, 8), W.emis("lphm", "#fff2d0", 3))
    # sign by the road
    sign = os.path.join(W.TMP, "fac_sign.png")
    W.text_png(["FACILITY A", "RESEARCH COMPLEX"], sign, size=(1024, 384), fg=(240, 245, 250), bg=(20, 50, 90), font=88, glow=False)
    W.box("signb", (9.4, 0.3, 3.8), (-9, -21, 3.2), dark)
    W.panel("signp", 9, 3.4, (-9, -21.2, 3.2), W.emis("signm", "#ffffff", 1.2, img=sign))
    W.cyl("signl1", 0.15, 1.4, (-12.5, -21, 0.7), dark, verts=6)
    W.cyl("signl2", 0.15, 1.4, (-5.5, -21, 0.7), dark, verts=6)
    # trees around
    tr = W.pbr("ftree", "#2f5a2a", "#244a22", rough=1, scale=1, bump=0.4)
    for i in range(70):
        a = rnd.uniform(0, 6.28)
        r = rnd.uniform(70, 160)
        x, y = math.cos(a) * r, math.sin(a) * r + 30
        if y < -10 and abs(x) < 40:
            continue
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1, location=(x, y, 3))
        o = bpy.context.object
        s = rnd.uniform(3, 6)
        o.scale = (s, s, s * 1.4)
        o.data.materials.append(tr)
    return sc


def main():
    out = sys.argv[1]
    view = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    sc = build()
    cams = [((-30, -78, 14), (2, 18, 10), 30), ((40, -60, 8), (0, 20, 12), 35), ((-60, -40, 25), (0, 25, 8), 28)]
    loc, tgt, lens = cams[view % 3]
    cd = bpy.data.cameras.new("c")
    cd.lens = lens
    cd.clip_end = 2000
    c = bpy.data.objects.new("c", cd)
    sc.collection.objects.link(c)
    c.location = loc
    c.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    sc.camera = c
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1024, 768, 100
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
