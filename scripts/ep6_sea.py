"""ep6 underwater shots 2-6 (2.26-15.65 s): turtle in a net, net dumped from a boat,
pile of nets on the seabed, drifting net with a seal and fish, the "ghost net".

Usage: python3 -I scripts/ep6_sea.py <out_dir> <shot 2..6> [frames: a,b,c | all]
All props are built here from primitives (no external assets).
"""
import math
import os
import sys

OUT, SHOT = sys.argv[1], int(sys.argv[2])
FR = sys.argv[3] if len(sys.argv) > 3 else "mid"
sys.argv = [sys.argv[0], "/nonexistent", OUT, "x"]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ep6_film as F  # noqa: E402

bpy = F.bpy
np = F.np
from mathutils import Vector  # noqa: E402

# shot frame ranges on the global 30 fps timeline (voice-synced)
RANGES = {2: (68, 98), 3: (98, 210), 4: (210, 276), 5: (276, 407), 6: (407, 470)}
FOG_NEAR = (0.10, 0.52, 0.60)
FOG_DEEP = (0.02, 0.18, 0.30)


# ---------------- water look ----------------
def water_world(bright=1.0):
    sc = bpy.context.scene
    w = bpy.data.worlds.new("sea")
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.2
    ramp.color_ramp.elements[0].color = (*FOG_DEEP, 1)
    ramp.color_ramp.elements[1].position = 0.9
    ramp.color_ramp.elements[1].color = (0.45, 0.85, 0.88, 1)
    mid = ramp.color_ramp.elements.new(0.5)
    mid.color = (*FOG_NEAR, 1)
    mp = nt.nodes.new("ShaderNodeMapRange")
    mp.inputs["From Min"].default_value = -1
    mp.inputs["From Max"].default_value = 1
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], mp.inputs["Value"])
    nt.links.new(mp.outputs["Result"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = bright
    sc.world = w
    return bg


def add_fog(far=90.0, color=FOG_NEAR, skip=()):
    """Blend every material toward the water colour with camera distance."""
    for m in bpy.data.materials:
        if m.name in skip or not m.use_nodes:
            continue
        nt = m.node_tree
        out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
        src = out.inputs["Surface"].links[0].from_socket if out.inputs["Surface"].links else None
        if src is None:
            continue
        cd = nt.nodes.new("ShaderNodeCameraData")
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value = 0
        mr.inputs["From Max"].default_value = far
        pw = nt.nodes.new("ShaderNodeMath")
        pw.operation = "POWER"
        pw.inputs[1].default_value = 1.3
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = (*color, 1)
        em.name = "fog_emit"
        mix = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(cd.outputs["View Distance"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], pw.inputs[0])
        nt.links.new(pw.outputs["Value"], mix.inputs["Fac"])
        nt.links.new(src, mix.inputs[1])
        nt.links.new(em.outputs["Emission"], mix.inputs[2])
        nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])


def sun(power=4.0, rot=(0.35, 0.1, 0.3)):
    ld = bpy.data.lights.new("sun", "SUN")
    ld.energy = power
    ld.angle = math.radians(8)
    ld.color = (0.85, 1.0, 0.97)
    o = bpy.data.objects.new("sun", ld)
    o.rotation_euler = rot
    bpy.context.scene.collection.objects.link(o)
    return o


def specks(n=160, box=(40, 40, 24), center=(0, 0, 0), seed=3):
    rng = np.random.default_rng(seed)
    m = F.mat("speck", (0.85, 0.95, 0.95), 0.4)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.05)
    src = bpy.context.active_object
    src.data.materials.append(m)
    for i in range(n):
        o = src.copy()
        o.location = Vector(center) + Vector(((rng.random() - 0.5) * box[0], (rng.random() - 0.5) * box[1], (rng.random() - 0.5) * box[2]))
        s = 0.5 + rng.random()
        o.scale = (s, s, s)
        bpy.context.scene.collection.objects.link(o)
    bpy.data.objects.remove(src)


# ---------------- nets ----------------
def net(name, size=(16, 12), cells=(40, 30), thick=0.035, loc=(0, 0, 0), rot=(0, 0, 0), crumple=0.0, seed=0,
        wave=0.4, wave_speed=0.04, rgb=(0.20, 0.27, 0.25)):
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=cells[0], y_subdivisions=cells[1], size=1, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.scale = (size[0], size[1], 1)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if crumple:
        tex = bpy.data.textures.new(name + "_n", "CLOUDS")
        tex.noise_scale = 2.5
        d = o.modifiers.new("crumple", "DISPLACE")
        d.texture = tex
        d.strength = crumple
        d.texture_coords = "LOCAL"
    if wave:
        wv = o.modifiers.new("wave", "WAVE")
        wv.height = wave
        wv.width = 4.0
        wv.speed = wave_speed
        wv.use_normal = True
    wf = o.modifiers.new("wire", "WIREFRAME")
    wf.thickness = thick
    wf.use_replace = True
    o.data.materials.append(F.mat("nylon_" + name, rgb, 0.8))
    return o


def float_line(name, length, loc, rot):
    """Rope with orange floats along the top of a net."""
    rope = F.cyl(name + "_rope", loc, 0.06, length, F.mat("rope", (0.55, 0.45, 0.3), 0.9), rot)
    orange = F.mat("float", (0.95, 0.42, 0.08), 0.5)
    n = int(length // 3)
    for i in range(n):
        t = (i + 0.5) / n - 0.5
        d = rope.matrix_world.to_3x3() @ Vector((0, 0, t * length))
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.38, location=Vector(loc) + d)
        b = bpy.context.active_object
        b.scale = (1, 1, 0.75)
        b.data.materials.append(orange)
        bpy.ops.object.shade_smooth()
    return rope


# ---------------- animals ----------------
def ellip(name, loc, scale, m, parent=None, rot=(0, 0, 0), seg=32):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=1, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    o.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    if parent:
        o.parent = parent
        o.matrix_parent_inverse = parent.matrix_world.inverted()
    return o


def shell_mat():
    m = bpy.data.materials.new("shell")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.feature = "DISTANCE_TO_EDGE"
    vor.inputs["Scale"].default_value = 3.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.02
    ramp.color_ramp.elements[0].color = (0.10, 0.07, 0.03, 1)
    ramp.color_ramp.elements[1].position = 0.12
    ramp.color_ramp.elements[1].color = (0.42, 0.30, 0.12, 1)
    nt.links.new(vor.outputs["Distance"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.55
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.4
    nt.links.new(vor.outputs["Distance"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def turtle(loc=(0, 0, 0), s=1.0):
    root = bpy.data.objects.new("turtle", None)
    root.location = loc
    root.scale = (s, s, s)
    bpy.context.scene.collection.objects.link(root)
    skin = F.mat("tskin", (0.22, 0.26, 0.14), 0.55)
    ellip("shell", (0, 0, 0.1), (1.6, 1.25, 0.5), shell_mat(), root)
    ellip("belly", (0, 0, -0.12), (1.5, 1.15, 0.25), F.mat("belly", (0.82, 0.76, 0.55), 0.6), root)
    head = ellip("thead", (-2.0, 0, 0.12), (0.55, 0.42, 0.38), skin, root)
    ellip("tneck", (-1.5, 0, 0.05), (0.5, 0.38, 0.3), skin, root)
    eye = F.mat("eye", (0.02, 0.02, 0.02), 0.15)
    for y in (-0.28, 0.28):
        ellip("teye", (-2.28, y, 0.25), (0.08, 0.06, 0.08), eye, root)
    flips = {}
    for nm, x, y, sx, sy in (("FL", -0.7, -1.1, 0.5, 1.5), ("FR", -0.7, 1.1, 0.5, 1.5),
                             ("BL", 1.1, -0.8, 0.35, 0.7), ("BR", 1.1, 0.8, 0.35, 0.7)):
        piv = bpy.data.objects.new("piv" + nm, None)
        piv.location = (x, y * 0.7, 0)
        piv.parent = root
        bpy.context.scene.collection.objects.link(piv)
        f = ellip("flip" + nm, (0, 0, 0), (sx, sy, 0.08), skin, None)
        f.parent = piv
        f.location = (0.25, (sy * 0.85) * (1 if y > 0 else -1), 0)
        flips[nm] = piv
    return root, flips, head


def seal(loc=(0, 0, 0), s=1.0):
    root = bpy.data.objects.new("seal", None)
    root.location = loc
    root.scale = (s, s, s)
    bpy.context.scene.collection.objects.link(root)
    fur = F.mat("seal", (0.32, 0.31, 0.30), 0.45)
    ellip("sbody", (0, 0, 0), (2.6, 1.0, 1.0), fur, root)
    ellip("shead", (-2.7, 0, 0.25), (0.85, 0.75, 0.72), fur, root)
    ellip("ssnout", (-3.4, 0, 0.15), (0.35, 0.35, 0.3), F.mat("snout", (0.45, 0.43, 0.4), 0.5), root)
    eye = F.mat("seye", (0.01, 0.01, 0.01), 0.1)
    for y in (-0.38, 0.38):
        ellip("seye", (-3.18, y, 0.45), (0.14, 0.12, 0.14), eye, root)
    ellip("stail", (2.9, 0, 0), (0.7, 0.9, 0.12), fur, root)
    for y in (-1, 1):
        ellip("sflip", (-1.0, y * 0.95, -0.4), (0.7, 0.25, 0.1), fur, root)
    return root


def fish(name, loc, s=0.5, rgb=(0.85, 0.75, 0.25), rot=(0, 0, 0)):
    root = bpy.data.objects.new(name, None)
    root.location = loc
    root.rotation_euler = rot
    root.scale = (s, s, s)
    bpy.context.scene.collection.objects.link(root)
    m = F.mat(name, rgb, 0.35, 0.3)
    ellip(name + "_b", (0, 0, 0), (1.0, 0.25, 0.45), m, root)
    ellip(name + "_t", (1.15, 0, 0), (0.35, 0.05, 0.4), m, root)
    ellip(name + "_e", (-0.62, 0.2, 0.12), (0.09, 0.05, 0.09), F.mat("feye", (0.02, 0.02, 0.02), 0.1), root)
    ellip(name + "_e2", (-0.62, -0.2, 0.12), (0.09, 0.05, 0.09), F.mat("feye", (0.02, 0.02, 0.02), 0.1), root)
    return root


def seabed(z=-10.0):
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=120, y_subdivisions=120, size=400, location=(0, 0, z))
    o = bpy.context.active_object
    tex = bpy.data.textures.new("dunes", "CLOUDS")
    tex.noise_scale = 18
    d = o.modifiers.new("d", "DISPLACE")
    d.texture = tex
    d.strength = 2.5
    m = F.mat("sand", (0.42, 0.38, 0.28), 0.95)
    o.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    return o


def surface(z=30.0):
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=80, y_subdivisions=80, size=600, location=(0, 0, z))
    o = bpy.context.active_object
    wv = o.modifiers.new("w", "WAVE")
    wv.height = 0.6
    wv.width = 6
    wv.speed = 0.05
    m = bpy.data.materials.new("surf")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0.75, 0.97, 0.97, 1)
    em.inputs["Strength"].default_value = 1.0
    wvt = nt.nodes.new("ShaderNodeTexVoronoi")
    wvt.inputs["Scale"].default_value = 0.12
    tcs = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tcs.outputs["Object"], wvt.inputs["Vector"])
    rp = nt.nodes.new("ShaderNodeValToRGB")
    rp.color_ramp.elements[0].color = (0.9, 1.0, 1.0, 1)
    rp.color_ramp.elements[1].position = 0.6
    rp.color_ramp.elements[1].color = (0.35, 0.75, 0.8, 1)
    nt.links.new(wvt.outputs["Distance"], rp.inputs["Fac"])
    nt.links.new(rp.outputs["Color"], em.inputs["Color"])
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    o.data.materials.append(m)
    return o


def boat_hull(loc):
    """Fishing boat seen from below: dark hull silhouette at the surface."""
    root = bpy.data.objects.new("boat", None)
    root.location = loc
    bpy.context.scene.collection.objects.link(root)
    hull = F.mat("hull", (0.12, 0.10, 0.10), 0.7)
    h = F.box("hull", (0, 0, 0), (26, 8, 4), hull, 0, root)
    bv = h.modifiers.new("bv", "BEVEL")
    bv.width = 1.8
    bv.segments = 10
    sd = h.modifiers.new("taper", "SIMPLE_DEFORM")
    sd.deform_method = "TAPER"
    sd.factor = 0.5
    sd.deform_axis = "Z"
    F.box("keel", (0, 0, -2.2), (24, 0.6, 0.8), hull, 0.1, root)
    return root


# ---------------- shots ----------------
def flap(piv, f0, f1, period, amp, phase=0.0, axis=0):
    f = f0
    while f <= f1:
        a = amp * math.sin(2 * math.pi * (f - f0) / period + phase)
        r = [0, 0, 0]
        r[axis] = math.radians(a)
        piv.rotation_euler = r
        piv.keyframe_insert("rotation_euler", frame=f)
        f += max(1, period // 4)


def shot2(f0, f1):  # noqa: C901
    """Turtle struggling in a net, close."""
    root, flips, head = turtle((0, 0, 0), 1.0)
    for i, (nm, p) in enumerate(flips.items()):
        flap(p, f0, f1, 10, 35 if nm[0] == "F" else 20, i * 0.9, axis=0)
    for f, rz, rx in ((f0, -0.15, 0.05), (f0 + 12, 0.12, -0.08), (f0 + 24, -0.1, 0.06), (f1, 0.05, 0)):
        F.key(root, f, rotation_euler=(rx, 0, rz))
    t = net("trap", size=(4.5, 3.6), cells=(30, 24), thick=0.022, loc=(-0.3, 0, 0.75), crumple=0.9, wave=0.2, wave_speed=0.12,
            rgb=(0.12, 0.16, 0.15))
    t.parent = root
    t2 = net("trap2", size=(9, 8), cells=(44, 38), thick=0.025, loc=(2.5, 1.5, -0.5), rot=(0.5, 0.3, 0.2), crumple=1.4, wave=0.3,
             rgb=(0.12, 0.16, 0.15))
    specks(120, (20, 20, 14))
    cam, cd, aim = F.camera(lens=40)
    F.key(cam, f0, location=(-6.0, -9.0, 2.4))
    F.key(cam, f1, location=(-5.0, -7.6, 2.1))
    aim.location = (-0.5, 0, 0.1)
    cd.dof.use_dof = True
    cd.dof.focus_object = head
    cd.dof.aperture_fstop = 3.5
    sun(4.5, (0.3, 0.2, 0.6))
    return 140.0


def shot3(f0, f1):
    """From below: boat at the surface, an old net drops and opens as it sinks."""
    surface(30)
    boat_hull((0, 4, 30))
    n = net("dumped", size=(16, 12), cells=(30, 22), thick=0.14, loc=(-2, 2, 27), crumple=3.0, wave=0.8, wave_speed=0.06,
            rgb=(0.10, 0.13, 0.12))
    F.key(n, f0, location=(-4, 2, 28.0), rotation_euler=(0.4, 0.2, 0.0), scale=(0.45, 0.45, 0.45))
    F.key(n, f0 + 50, location=(-2, 1, 21), rotation_euler=(0.9, 0.4, 0.3), scale=(0.85, 0.85, 0.85))
    F.key(n, f1, location=(0, 0, 13), rotation_euler=(1.2, 0.5, 0.5), scale=(1.0, 1.0, 1.0))
    F.ease_all(n)
    specks(220, (50, 50, 40), (0, 0, 14))
    cam, cd, aim = F.camera(lens=24)
    F.key(cam, f0, location=(4, -20, 6))
    F.key(cam, f1, location=(2, -18, 3))
    F.key(aim, f0, location=(-2, 2, 25))
    F.key(aim, f1, location=(0, 0, 15))
    sun(5.0, (0.15, 0.1, 0.3))
    return 160.0


def shot4(f0, f1):
    """Seabed piled with lost nets, buoys and ropes."""
    seabed(-10)
    rng = np.random.default_rng(7)
    for i in range(9):
        x, y = (rng.random() - 0.5) * 22, (rng.random() - 0.5) * 16 + 4
        net("pile%d" % i, size=(10, 8), cells=(28, 22), thick=0.05, loc=(x, y, -8.6 + rng.random() * 1.6),
            rot=(rng.random() * 0.6, rng.random() * 0.6, rng.random() * 3), crumple=3.0 + rng.random() * 2, seed=i, wave=0.15,
            rgb=(0.16 + rng.random() * 0.1, 0.22 + rng.random() * 0.08, 0.2))
    float_line("fl1", 14, (-3, 2, -7.6), (0, 1.5, 0.4))
    float_line("fl2", 10, (6, 8, -7.4), (0.3, 1.5, -0.6))
    specks(200, (50, 50, 20), (0, 0, -2))
    cam, cd, aim = F.camera(lens=28)
    F.key(cam, f0, location=(-8, -30, 2))
    F.key(cam, f1, location=(-4, -20, -2))
    aim.location = (0, 4, -8)
    sun(4.0, (0.4, 0.1, 0.5))
    return 75.0


def ghost_scene(f0, f1, dim=False):
    """Drifting curtain net with a tangled seal and trapped fish."""
    n = net("curtain", size=(30, 14), cells=(70, 34), thick=0.04, loc=(0, 0, 0), rot=(math.pi / 2, 0, 0), crumple=1.2,
            wave=0.9, wave_speed=0.03)
    float_line("top", 30, (0, 0, 7.0), (0, math.pi / 2, 0))
    s = seal((1.0, 1.2, 0.5), 0.9)
    for f, rz, ry in ((f0, 0.1, 0.05), (f0 + 20, -0.15, -0.08), (f0 + 40, 0.12, 0.06), (f1, -0.05, 0)):
        F.key(s, f, rotation_euler=(0, ry, rz))
    rng = np.random.default_rng(11)
    cols = [(0.85, 0.75, 0.25), (0.75, 0.8, 0.85), (0.9, 0.5, 0.2)]
    for i in range(9):
        fx = (rng.random() - 0.5) * 26
        fx = fx + (6 if -4 < fx < 5 and fx >= 0.5 else (-6 if -4 < fx < 5 else 0))
        fo = fish("fish%d" % i, (fx, -0.3, (rng.random() - 0.5) * 9), 0.45 + rng.random() * 0.3,
                  cols[i % 3], (0, 0, rng.random() * 0.6 - 0.3 + (math.pi if i % 2 else 0)))
        for f in range(f0, f1 + 1, 6):
            fo.rotation_euler[2] += math.radians(12 * math.sin(f * 0.9 + i))
            fo.keyframe_insert("rotation_euler", frame=f)
    seabed(-14)
    specks(220, (60, 40, 30))
    sn = sun(4.0, (0.3, 0.15, 0.4))
    return n, sn


def shot5(f0, f1):
    ghost_scene(f0, f1)
    cam, cd, aim = F.camera(lens=30)
    F.key(cam, f0, location=(-14, -22, 3))
    F.key(cam, f1, location=(4, -18, 1))
    F.key(aim, f0, location=(-4, 0, 0))
    F.key(aim, f1, location=(2, 0, 0))
    return 130.0


def shot6(f0, f1):
    n, sn = ghost_scene(f0, f1)
    F.key(sn.data, f0, energy=4.0)
    F.key(sn.data, f1, energy=0.6)
    cam, cd, aim = F.camera(lens=30)
    F.key(cam, f0, location=(2, -26, 2))
    F.key(cam, f1, location=(0, -15, 1))
    aim.location = (0, 0, 0)
    return 110.0


def main():
    f0, f1 = RANGES[SHOT]
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    F.render_setup(samples=int(os.environ.get("SAMPLES", "20")))
    bpy.context.scene.view_settings.look = "AgX - Punchy"
    bg = water_world(1.0)
    far = globals()["shot%d" % SHOT](f0, f1)
    add_fog(far)
    if SHOT == 6:  # ghost: the water darkens around the net
        for m in bpy.data.materials:
            e = m.node_tree.nodes.get("fog_emit") if m.use_nodes else None
            if e:
                F.key(e.inputs["Color"], f0, default_value=(*FOG_NEAR, 1))
                F.key(e.inputs["Color"], f1, default_value=(*FOG_DEEP, 1))
        F.key(bg.inputs["Strength"], f0, default_value=1.0)
        F.key(bg.inputs["Strength"], f1, default_value=0.35)
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = f0, f1
    if FR == "all":
        frames = range(f0, f1 + 1)
    elif FR == "mid":
        frames = [f0, (f0 + f1) // 2, f1]
    else:
        frames = [int(x) for x in FR.split(",")]
    F.render_frames(os.path.join(OUT, "shot%d" % SHOT), frames)


if __name__ == "__main__":
    main()
