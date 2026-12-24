"""Props for the "gold medal from old phones" Short (built in code, 1 unit = 10 cm). Preview:

python3 -I scripts/tv_medal_props.py <mh_root> <out_dir> <phones|medal|box>
"""
import math
import os
import random
import sys

WHAT = sys.argv[3] if len(sys.argv) > 3 else ""
if __name__ == "__main__":
    sys.argv = [sys.argv[0], sys.argv[1], sys.argv[2], "10"]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tv_ink as I  # noqa: E402

F, bpy, Vector, box = I.F, I.bpy, I.Vector, I.box


def empty(name):
    o = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(o)
    return o


def screen_mat(name, rgb, on=0.0):
    m = F.mat(name, rgb, 0.06)
    if on:
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Emission Color"].default_value = (*rgb, 1)
        b.inputs["Emission Strength"].default_value = on
    return m


def key_grid(root, x0, y0, dx, dy, w, h, m, z, rows=4, cols=3):
    for r in range(rows):
        for c in range(cols):
            box("key", (x0 + (c - (cols - 1) / 2) * dx, y0 - r * dy, z), (w, h, 0.03), m, 0.012, root)


def phone_bar(rgb=(0.05, 0.12, 0.4)):
    """Early-2000s candybar phone; lies on its back, screen up (+Z), top = +Y. 11 x 4.8 cm."""
    root = empty("phone_bar")
    body = F.mat("ph_body%.2f%.2f%.2f" % rgb, rgb, 0.35)
    keys = F.mat("ph_keys", (0.85, 0.87, 0.9), 0.4)
    dark = F.mat("ph_dark", (0.03, 0.03, 0.035), 0.3)
    box("body", (0, 0, 0), (0.48, 1.1, 0.2), body, 0.09, root)
    box("bezel", (0, 0.255, 0.095), (0.38, 0.33, 0.03), dark, 0.03, root)
    box("lcd", (0, 0.26, 0.108), (0.31, 0.24, 0.02), screen_mat("lcd", (0.33, 0.5, 0.2)), 0.01, root)
    for x in (-0.13, 0.13):
        box("soft", (x, 0.02, 0.1), (0.13, 0.06, 0.03), keys, 0.02, root)
    box("ok", (0, 0.02, 0.1), (0.1, 0.09, 0.035), F.mat("ph_ok", (0.1, 0.55, 0.9), 0.3), 0.02, root)
    key_grid(root, 0, -0.09, 0.135, 0.105, 0.11, 0.07, keys, 0.1)
    for i in range(3):
        box("spk", (0, 0.462 + i * 0.018, 0.094), (0.13, 0.009, 0.012), dark, 0, root)
    F.cyl("ant", (0.17, 0.6, 0), 0.045, 0.16, dark, (math.pi / 2, 0, 0), root, 16)
    return root


def phone_flip(rgb=(0.7, 0.06, 0.16)):
    """Open flip phone."""
    root = empty("phone_flip")
    body = F.mat("ph_flip%.2f%.2f%.2f" % rgb, rgb, 0.25)
    keys = F.mat("ph_fkeys", (0.8, 0.82, 0.86), 0.25, 0.8)
    dark = F.mat("ph_dark", (0.03, 0.03, 0.035), 0.3)
    box("base", (0, -0.42, 0), (0.48, 0.86, 0.12), body, 0.055, root)
    key_grid(root, 0, -0.42, 0.135, 0.11, 0.115, 0.08, keys, 0.062)
    F.cyl("navi", (0, -0.2, 0.062), 0.11, 0.03, keys, parent=root, verts=32)
    lid = empty("lid")
    lid.parent, lid.location, lid.rotation_euler = root, (0, 0.02, 0.05), (math.radians(28), 0, 0)
    box("lidb", (0, 0.43, 0), (0.48, 0.84, 0.1), body, 0.05, lid)
    box("lidf", (0, 0.45, 0.047), (0.4, 0.6, 0.02), dark, 0.01, lid)
    box("lids", (0, 0.45, 0.056), (0.34, 0.46, 0.015), screen_mat("fliplcd", (0.08, 0.3, 0.75), 0.4), 0, lid)
    F.cyl("hinge", (0, 0.02, 0.03), 0.07, 0.46, keys, (0, math.pi / 2, 0), root, 24)
    return root


def phone_smart(rgb=(0.9, 0.9, 0.92), cracked=False):
    """First-generation smartphone with one round button."""
    root = empty("phone_smart")
    rim = F.mat("ph_rim", (0.75, 0.76, 0.8), 0.2, 1.0)
    face = F.mat("ph_face%.2f%.2f%.2f" % rgb, rgb, 0.08)
    dark = F.mat("ph_dark", (0.03, 0.03, 0.035), 0.3)
    box("rim", (0, 0, 0), (0.62, 1.18, 0.1), rim, 0.045, root)
    box("face", (0, 0, 0.045), (0.595, 1.155, 0.02), face, 0.01, root)
    box("scr", (0, 0.03, 0.054), (0.52, 0.8, 0.008), screen_mat("smartscr", (0.012, 0.015, 0.025)), 0, root)
    F.cyl("home", (0, -0.475, 0.054), 0.052, 0.01, dark if rgb[0] > 0.5 else rim, parent=root, verts=32)
    box("ear", (0, 0.505, 0.055), (0.13, 0.018, 0.008), dark, 0, root)
    if cracked:
        line = F.mat("crackm", (0.75, 0.8, 0.85), 0.4)
        rnd = random.Random(3)
        c = Vector((0.12, 0.2, 0.0595))
        for i in range(9):
            a, p = i * 2 * math.pi / 9 + rnd.uniform(-.2, .2), c.copy()
            for _ in range(5):
                q = p + Vector((math.cos(a), math.sin(a), 0)) * rnd.uniform(0.05, 0.12)
                if abs(q.x) > 0.255 or not -0.36 < q.y < 0.42:
                    break
                o = box("crack", (p + q) / 2, ((q - p).length, 0.005, 0.002), line, 0, root)
                o.rotation_euler = (0, 0, a)
                p, a = q, a + rnd.uniform(-.5, .5)
    return root


GOLD, SILVER = (1.0, 0.6, 0.16), (0.8, 0.82, 0.86)


def medal(r=0.45, rgb=GOLD, ribbon=True):
    """Own medal design (no Olympic marks): raised rim, laurel wreath, star. Faces -Y, hangs from +Z."""
    root = empty("medal")
    m = F.mat("medal%.2f" % rgb[0], rgb, 0.2, 1.0)
    rough = F.mat("medalbg%.2f" % rgb[0], tuple(c * 0.92 for c in rgb), 0.38, 1.0)
    if rgb is GOLD:  # warm glow keeps the gold from picking up green/blue sky
        for mm, e in ((m, 0.1), (rough, 0.16)):
            b = mm.node_tree.nodes["Principled BSDF"]
            b.inputs["Emission Color"].default_value = (1.0, 0.42, 0.03, 1)
            b.inputs["Emission Strength"].default_value = e
    rx = (math.pi / 2, 0, 0)
    F.cyl("disc", (0, 0, 0), r * 0.97, r * 0.15, rough, rx, root, 128)
    bpy.ops.mesh.primitive_torus_add(major_radius=r * 0.94, minor_radius=r * 0.075, major_segments=128, minor_segments=20, rotation=rx)
    t = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    t.data.materials.append(m)
    t.parent = root
    # star, bevelled to a ridge
    vs = [(0, -r * 0.17, 0)] + [((r * (0.4 if k % 2 == 0 else 0.17)) * math.sin(k * math.pi / 5), -r * 0.07,
                                 (r * (0.4 if k % 2 == 0 else 0.17)) * math.cos(k * math.pi / 5)) for k in range(10)]
    me = bpy.data.meshes.new("star")
    me.from_pydata(vs, [], [(0, 1 + (k + 1) % 10, 1 + k) for k in range(10)])
    me.materials.append(m)
    st = bpy.data.objects.new("star", me)
    bpy.context.scene.collection.objects.link(st)
    st.parent = root
    for sg in (-1, 1):  # laurel: leaves in pairs along an arc
        for k in range(9):
            a = math.radians(169 - k * 15.5) if sg > 0 else -math.radians(169 - k * 15.5)
            for side in (-1, 1):
                bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=1)
                lf = bpy.context.active_object
                bpy.ops.object.shade_smooth()
                rr = r * (0.66 + side * 0.055)
                lf.location = (rr * math.sin(a), -r * 0.075, rr * math.cos(a))
                lf.scale = (r * 0.035, r * 0.028, r * 0.095)
                lf.rotation_euler = (0, a - sg * math.radians(90 + side * 28), 0)
                lf.data.materials.append(m)
                lf.parent = root
    bpy.ops.mesh.primitive_torus_add(major_radius=r * 0.15, minor_radius=r * 0.035, location=(0, 0, r * 1.12), rotation=rx)
    lp = bpy.context.active_object
    lp.data.materials.append(m)
    lp.parent = root
    if ribbon:
        blue, white = F.mat("ribb", (0.02, 0.13, 0.7), 0.7), F.mat("ribw", (0.92, 0.93, 0.95), 0.7)
        for sg in (-1, 1):
            g = empty("rib")
            g.parent, g.location, g.rotation_euler = root, (0, sg * 0.004, r * 1.18), (0, sg * math.radians(17), 0)
            box("rb", (0, 0, r * 1.9), (r * 0.5, 0.012, r * 3.8), blue, 0, g)
            box("rk", (0, 0, -r * 0.02), (r * 0.42, 0.03, r * 0.12), blue, 0.01, g)
            box("rw", (0, 0, r * 1.9), (r * 0.14, 0.016, r * 3.8), white, 0, g)
    return root


def donation_box():
    """Yellow street box with a slot and a phone pictogram (front = -Y), 9 units tall."""
    root = empty("donation")
    y = I.paint_mat("boxyellow", (1.0, 0.6, 0.0), 0.35)
    dark = F.mat("boxdark", (0.02, 0.02, 0.025), 0.5)
    white = F.mat("boxwhite", (0.93, 0.93, 0.92), 0.5)
    green = F.mat("boxgreen", (0.04, 0.5, 0.2), 0.5)
    box("bx", (0, 0, 4.5), (5.2, 4.2, 8.4), y, 0.35, root)
    box("base", (0, 0, 0.2), (5.5, 4.5, 0.4), dark, 0.08, root)
    box("top", (0, 0, 8.8), (5.5, 4.5, 0.4), y, 0.15, root)
    box("slotrim", (0, -2.12, 7.95), (3.4, 0.14, 0.95), white, 0.06, root)
    box("slot", (0, -2.2, 7.95), (2.9, 0.06, 0.55), dark, 0.02, root)
    box("label", (0, -2.11, 3.9), (3.6, 0.05, 4.6), white, 0.02, root)
    box("pic", (0, -2.15, 4.1), (1.35, 0.05, 2.5), dark, 0.02, root)
    box("pics", (0, -2.18, 4.25), (1.1, 0.04, 1.7), F.mat("picscr", (0.1, 0.6, 0.95), 0.3), 0, root)
    for i in range(3):  # recycling arrows around the phone
        g = empty("arr")
        g.parent, g.location, g.rotation_euler = root, (0, -2.16, 4.05), (0, i * math.radians(120) + 0.5, 0)
        for k in range(7):
            a = math.radians(-34 + k * 10)
            o = box("ar", (1.55 * math.sin(a), 0, 1.55 * math.cos(a)), (0.3, 0.04, 0.2), green, 0, g)
            o.rotation_euler = (0, a, 0)
        bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=0.3, depth=0.04, rotation=(math.pi / 2, 0, 0))
        o = bpy.context.active_object
        o.data.materials.append(green)
        o.parent = g
        a = math.radians(40)
        o.location, o.rotation_euler = (1.55 * math.sin(a), 0, 1.55 * math.cos(a)), (math.pi / 2, a + math.pi / 2, 0)
    return root


def table(z=0.0):
    m, n, l, b = I.nodes_mat("wood")
    tc, mp, ns, r = (n.new("ShaderNode" + k) for k in ("TexCoord", "Mapping", "TexNoise", "ValToRGB"))
    mp.inputs["Scale"].default_value = (0.35, 5.0, 1.0)
    ns.inputs["Detail"].default_value = 6
    r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (0.24, 0.1, 0.035, 1), (0.52, 0.27, 0.1, 1)
    r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = 0.35, 0.65
    l.new(tc.outputs["Object"], mp.inputs[0])
    l.new(mp.outputs[0], ns.inputs["Vector"])
    l.new(ns.outputs[0], r.inputs[0])
    l.new(r.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.4
    return box("table", (0, 0, z - 0.5), (60, 40, 1), m)


def main():
    F.render_setup(samples=int(os.environ.get("SAMPLES", "24")))
    sc = bpy.context.scene
    for o in list(bpy.data.objects):
        if o.name in ("Cube", "Light", "Camera"):
            bpy.data.objects.remove(o)
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1080
    sc.render.resolution_percentage = int(os.environ.get("PCT", "100"))
    I.city_world()
    cam, cd, aim = F.camera(lens=60)
    if WHAT == "phones":
        table()
        for o, x, y, rz in ((phone_bar(), -0.85, 0, 14), (phone_flip(), 0.0, 0.05, -4), (phone_smart(cracked=True), 0.9, 0, -14)):
            o.location, o.rotation_euler = (x, y, 0.1), (0, 0, math.radians(rz))
        cam.location, aim.location = (0, -3.6, 4.0), (0, 0.02, 0)
        tgt, k = (0, 0, 0), 0.012
    elif WHAT == "medal":
        medal().location = (0, 0, 0)
        box("wall", (0, 3, 0), (40, 0.2, 40), F.mat("warm", (0.75, 0.3, 0.12), 0.8))
        cam.location, aim.location = (-0.5, -3.6, 0.25), (0, 0, 0.12)
        tgt, k = (0, 0, 0), 0.012
    else:
        I.city_street(-5.2)
        d = donation_box()
        d.location, d.rotation_euler = (4, 40, 0), (0, 0, math.radians(12))
        cam.location, aim.location = (8, 14, 8.5), (4.6, 40, 5)
        tgt, k = (4, 40, 5), 0.25
    if k < 0.1:
        for loc, p, s in (((-3, -4, 5), 420, 2.5), ((4, -3, 2.5), 160, 3), ((1, 4, 4), 260, 2)):
            t = empty("t")
            t.location = tgt
            F.area_light("l", Vector(loc), p, s, t, (1, 0.96, 0.9))
    else:
        I.lights(tgt, k)
    sc.render.filepath = os.path.join(I.OUT, WHAT + ".png")
    bpy.ops.render.render(write_still=True)
    I.grade(sc.render.filepath)
    print("saved", sc.render.filepath)


if __name__ == "__main__":
    main()
