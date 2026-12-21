"""TopVerse "This marker is made from car smoke" (EN 32.55 s / RU 38.1 s, voice pauses cut, 30 fps, 720x1280).

Every shot is rendered once at the longer of its EN/RU lengths (master frame numbers);
each language version takes the LAST n frames of the shot (cut into the action), see
scripts/tv_ink_assemble.py.

 1  Kai tags INK on a wall, turns to camera with the marker
 2  truck exhaust stack puffs black soot
 3  Kai on the pavement, smoke rolls over him, he coughs
 4  engineer at a workbench turns the exhaust pipe, gets the idea
 5  device clips onto the exhaust pipe
 6  smoke goes in black, comes out clear
 7  black powder pours into a vat, gets mixed
 8  ink fills a marker, 45-minute timer
 9  Kai and friends paint a big wall
10  Kai shows the marker to camera

Usage: python3 -I scripts/tv_ink.py <mh_root> <out_dir> <shot> [frames a,b | mid | all]
"""
import math
import os
import sys

MH, OUT, SHOT = sys.argv[1], sys.argv[2], int(sys.argv[3])
FR = sys.argv[4] if len(sys.argv) > 4 else "mid"
sys.argv = [sys.argv[0], MH, OUT, "x"]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ep6_film as F  # noqa: E402

H, bpy, np = F.H, F.bpy, F.np
from mathutils import Vector  # noqa: E402

LEN_EN = {1: 62, 2: 96, 3: 78, 4: 162, 5: 82, 6: 80, 7: 116, 8: 100, 9: 128, 10: 72}
LEN_RU = {1: 77, 2: 104, 3: 101, 4: 161, 5: 114, 6: 89, 7: 130, 8: 122, 9: 142, 10: 103}
RANGES = {}
_f = 0
for _k in range(1, 11):
    _n = max(LEN_EN[_k], LEN_RU[_k])
    RANGES[_k] = (_f, _f + _n - 1)
    _f += _n


# ---------------- materials ----------------
def nodes_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, m.node_tree.nodes, m.node_tree.links, m.node_tree.nodes["Principled BSDF"]


def paint_mat(name, rgb, rough=0.35, flake=0.0):
    """Car paint: clearcoat, slight colour noise so big panels are not flat."""
    m, n, l, b = nodes_mat(name)
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = 0.6
    b.inputs["Coat Roughness"].default_value = 0.08
    noise = n.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 3.0
    mix = n.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (*rgb, 1)
    mix.inputs["B"].default_value = (*(c * 0.8 for c in rgb), 1)
    l.new(noise.outputs["Fac"], mix.inputs["Factor"])
    l.new(mix.outputs["Result"], b.inputs["Base Color"])
    return m


def rubber_mat():
    m, n, l, b = nodes_mat("rubber")
    b.inputs["Base Color"].default_value = (0.025, 0.025, 0.028, 1)
    b.inputs["Roughness"].default_value = 0.85
    return m


def brick_mat(name="brick", rgb=(0.55, 0.22, 0.14)):
    m, n, l, b = nodes_mat(name)
    tc = n.new("ShaderNodeTexCoord")
    br = n.new("ShaderNodeTexBrick")
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = 0.04
    br.inputs["Brick Width"].default_value = 2.4
    br.inputs["Row Height"].default_value = 0.8
    br.inputs["Color1"].default_value = (*rgb, 1)
    br.inputs["Color2"].default_value = (*(c * 0.75 for c in rgb), 1)
    br.inputs["Mortar"].default_value = (0.62, 0.6, 0.56, 1)
    xyz = n.new("ShaderNodeSeparateXYZ")
    l.new(tc.outputs["Object"], xyz.inputs[0])
    yzx = n.new("ShaderNodeCombineXYZ")
    l.new(xyz.outputs["Y"], yzx.inputs["X"])
    l.new(xyz.outputs["Z"], yzx.inputs["Y"])
    l.new(xyz.outputs["X"], yzx.inputs["Z"])
    sep = n.new("ShaderNodeVectorMath")
    sep.operation = "SCALE"
    sep.inputs["Scale"].default_value = 0.75
    l.new(yzx.outputs[0], sep.inputs[0])
    l.new(sep.outputs[0], br.inputs["Vector"])
    noise = n.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 1.5
    mul = n.new("ShaderNodeMix")
    mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 0.35
    l.new(br.outputs["Color"], mul.inputs["A"])
    l.new(noise.outputs["Color"], mul.inputs["B"])
    l.new(mul.outputs["Result"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.9
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.4
    l.new(br.outputs["Fac"], bump.inputs["Height"])
    l.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def soot_mat(density=3.0, rgb=(0.02, 0.02, 0.022)):
    """Billowing black smoke: volume, density from moving noise (object space)."""
    m = bpy.data.materials.new("soot")
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.remove(n["Principled BSDF"])
    out = n["Material Output"]
    vol = n.new("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = (*rgb, 1)
    vol.inputs["Anisotropy"].default_value = 0.2
    tc = n.new("ShaderNodeTexCoord")
    noise = n.new("ShaderNodeTexNoise")
    noise.noise_dimensions = "4D"
    noise.inputs["Scale"].default_value = 0.9
    noise.inputs["Detail"].default_value = 5
    noise.inputs["Roughness"].default_value = 0.62
    noise.inputs["Distortion"].default_value = 0.6
    l.new(tc.outputs["Object"], noise.inputs["Vector"])
    # fade to zero at the puff edge (sphere radius 1 in object space)
    ln = n.new("ShaderNodeVectorMath")
    ln.operation = "LENGTH"
    l.new(tc.outputs["Object"], ln.inputs[0])
    edge = n.new("ShaderNodeMapRange")
    edge.inputs["From Min"].default_value = 1.0
    edge.inputs["From Max"].default_value = 0.1
    l.new(ln.outputs["Value"], edge.inputs["Value"])
    ramp = n.new("ShaderNodeMapRange")
    ramp.inputs["From Min"].default_value = 0.46
    ramp.inputs["From Max"].default_value = 0.72
    l.new(noise.outputs["Fac"], ramp.inputs["Value"])
    mul = n.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    l.new(ramp.outputs["Result"], mul.inputs[0])
    l.new(edge.outputs["Result"], mul.inputs[1])
    mul2 = n.new("ShaderNodeMath")
    mul2.operation = "MULTIPLY"
    mul2.inputs[1].default_value = density
    l.new(mul.outputs["Value"], mul2.inputs[0])
    l.new(mul2.outputs["Value"], vol.inputs["Density"])
    m["dens"] = mul2.name
    m["noise"] = noise.name
    l.new(vol.outputs["Volume"], out.inputs["Volume"])
    m["noise_w"] = noise.name
    return m


# ---------------- props ----------------
def box(name, loc, size, m, bevel=0.0, parent=None):
    """Box with real-size bevel (scale applied before the bevel modifier)."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(m)
    if bevel:
        md = o.modifiers.new("b", "BEVEL")
        md.width = bevel
        md.segments = 3
        md.limit_method = "ANGLE"
    if parent:
        o.parent = parent
    return o


def wheel(name, loc, r, width, parent, rim_rgb=(0.75, 0.76, 0.78)):
    rub, rim = rubber_mat(), F.mat("rim", rim_rgb, 0.25, 1.0)
    rot = (math.pi / 2, 0, 0)
    t = F.cyl(name + "_tire", loc, r, width, rub, rot, parent, 48)
    md = t.modifiers.new("b", "BEVEL")
    md.width, md.segments = r * 0.22, 4
    y = loc[1] + (width / 2 + 0.02) * (1 if loc[1] > 0 else -1)
    F.cyl(name + "_rim", (loc[0], y, loc[2]), r * 0.58, 0.12, rim, rot, parent, 48)
    F.cyl(name + "_hub", (loc[0], y + 0.08 * (1 if loc[1] > 0 else -1), loc[2]), r * 0.2, 0.2,
          F.mat("hub", (0.3, 0.3, 0.32), 0.4, 1.0), rot, parent, 24)
    for i in range(8):  # lug nuts / spokes
        a = i * math.pi / 4
        box(name + "_spoke", (loc[0] + math.cos(a) * r * 0.38, y, loc[2] + math.sin(a) * r * 0.38),
              (0.25, 0.14, 0.25), rim, 0.03, parent)
    return t


def emit_mat(name, rgb, strength):
    m, n, l, b = nodes_mat(name)
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Emission Color"].default_value = (*rgb, 1)
    b.inputs["Emission Strength"].default_value = strength
    return m


def wedge(name, loc, size, m, slope_front=0.0, slope_top=0.0, bevel=0.0, parent=None):
    """Box whose top-front edge is pulled back by slope_front (x) and down by slope_top (z)."""
    o = box(name, loc, size, m, 0, parent)
    for v in o.data.vertices:
        if v.co.z > 0 and v.co.x < 0:
            v.co.x += slope_front
            v.co.z -= slope_top
    if bevel:
        md = o.modifiers.new("b", "BEVEL")
        md.width, md.segments, md.limit_method = bevel, 3, "ANGLE"
    return o


def truck(name="truck", body_rgb=(0.95, 0.3, 0.02), trailer_rgb=(0.92, 0.93, 0.95), stripe_rgb=(0.02, 0.25, 0.75)):
    """Semi tractor with box trailer (decimetres). Faces -X; ground z=0.
    Returns (root, top of the right-hand exhaust stack in root space)."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    P = root
    paint = paint_mat("cabpaint", body_rgb, 0.3)
    chrome = F.mat("chrome", (0.92, 0.92, 0.95), 0.08, 1.0)
    dark = F.mat("chassis", (0.035, 0.035, 0.04), 0.55, 0.2)
    plast = F.mat("blackplastic", (0.02, 0.02, 0.022), 0.45)
    glass = F.mat("glass", (0.02, 0.035, 0.05), 0.02, 0.0)
    head = emit_mat("headlamp", (1.0, 0.97, 0.9), 4.0)
    amber = emit_mat("amber", (1.0, 0.45, 0.02), 3.0)
    red = emit_mat("taillamp", (0.9, 0.02, 0.01), 2.0)
    # frame
    box("rail", (14, 0, 7), (74, 9, 2.4), dark, 0.15, P)
    # cab body + sleeper fairing
    box("cab", (-14, 0, 24), (20, 25, 30), paint, 1.4, P)
    wedge("fairing", (-9, 0, 42.5), (20, 24, 7), paint, slope_front=9, slope_top=0, bevel=1.0, parent=P)
    box("sleeper", (-1, 0, 25), (6, 24.6, 32), paint, 1.0, P)
    # windshield (2 panes, centre pillar), visor with amber lights
    for y in (-6.1, 6.1):
        g = box("windshield", (-24.15, y, 30.5), (0.25, 11.6, 8.5), glass, 0.2, P)
        g.rotation_euler = (0, math.radians(-7), 0)
    box("pillar", (-24.3, 0, 30.5), (0.4, 0.7, 8.6), paint, 0.1, P)
    vis = box("visor", (-25.2, 0, 35.6), (2.6, 24, 0.5), paint, 0.15, P)
    vis.rotation_euler = (0, math.radians(8), 0)
    for i in range(5):
        box("roofamber", (-26.3, -6 + i * 3, 35.3), (0.5, 1.2, 0.5), amber, 0.1, P)
    box("wiper", (-24.4, -3, 26.4), (0.3, 7, 0.25), plast, 0, P).rotation_euler = (math.radians(12), 0, 0)
    box("wiper", (-24.4, 6, 26.4), (0.3, 7, 0.25), plast, 0, P).rotation_euler = (math.radians(12), 0, 0)
    # grille, badge, headlights, bumper
    box("grilleframe", (-24.4, 0, 16.5), (0.8, 15, 13), chrome, 0.6, P)
    box("grillein", (-24.55, 0, 16.5), (0.5, 13, 11), plast, 0.2, P)
    for i in range(8):
        box("grillebar", (-24.85, 0, 11.6 + i * 1.4), (0.3, 12.6, 0.4), chrome, 0.08, P)
    box("badge", (-24.95, 0, 21.2), (0.3, 3.2, 1.2), chrome, 0.2, P)
    for y in (-9.6, 9.6):
        box("bezel", (-24.3, y, 15), (0.7, 5.6, 3.2), chrome, 0.3, P)
        box("headlight", (-24.6, y, 15), (0.3, 4.8, 2.4), head, 0.2, P)
        box("indicator", (-24.5, y * 1.08, 12.6), (0.4, 2.2, 0.9), amber, 0.1, P)
    box("bumper", (-25, 0, 9), (2.6, 25.5, 3.6), F.mat("bumper", (0.6, 0.6, 0.63), 0.25, 1.0), 0.6, P)
    for y in (-8, 8):
        F.cyl("foglight", (-26.3, y, 9), 0.9, 0.4, head, (0, math.pi / 2, 0), P, 24)
    # sides: door windows, seams, handles, steps, mirrors, side fairing, tanks, stacks
    for sg in (-1, 1):
        y = 12.55 * sg
        box("sidewin", (-17, y, 31), (8.5, 0.15, 6.5), glass, 0.3, P)
        seam = F.mat("seam", (0.25, 0.05, 0.0), 0.5)
        box("seam", (-22.6, y * 1.004, 22), (0.15, 0.1, 22), seam, 0, P)
        box("seam", (-11.2, y * 1.004, 22), (0.15, 0.1, 22), seam, 0, P)
        box("handle", (-12.6, y * 1.02, 24), (2.2, 0.35, 0.5), chrome, 0.1, P)
        for z in (5.5, 9.5):
            box("step", (-17, y * 1.02, z), (5, 1.8, 0.45), chrome, 0.08, P)
        box("mirrorarm", (-23.5, y * 1.1, 29), (0.35, 3.5, 0.35), plast, 0.05, P)
        box("mirrorarm", (-23.5, y * 1.1, 23), (0.35, 3.5, 0.35), plast, 0.05, P)
        box("mirror", (-24, y * 1.24, 26), (1.2, 1.8, 7), plast, 0.4, P)
        box("mirrorglass", (-23.35, y * 1.24, 26), (0.1, 1.5, 6.4), chrome, 0.1, P)
        box("sidefairing", (-2, y, 13), (12, 0.6, 9), paint, 0.3, P)
        F.cyl("tank", (-6, 9.6 * sg, 8.5), 3.0, 9, chrome, (0, math.pi / 2, 0), P, 32)
        sx, sy = 4.0, 11.6 * sg
        F.cyl("stack", (sx, sy, 28), 0.85, 40, chrome, parent=P)
        F.cyl("shield", (sx, sy, 30), 1.1, 12, F.mat("shield", (0.7, 0.7, 0.72), 0.3, 1.0), parent=P, verts=24)
        F.cyl("stackcap", (sx, sy, 48.2), 0.9, 0.5, chrome, parent=P)
    box("fifthwheel", (24, 0, 10.5), (9, 16, 1.0), dark, 0.2, P)
    # trailer
    tr = paint_mat("trailer", trailer_rgb, 0.45)
    box("trailer", (86, 0, 28), (128, 25.6, 32), tr, 0.5, P)
    box("trailerrail", (86, 0, 11.4), (128, 25.6, 1.4), dark, 0.1, P)
    st = paint_mat("stripe", stripe_rgb, 0.4)
    for sg in (-1, 1):
        y = 12.85 * sg
        box("stripe", (86, y, 18), (124, 0.1, 2.6), st, 0, P)
        box("stripe2", (86, y, 21.5), (124, 0.1, 0.8), paint_mat("stripe3", body_rgb, 0.4), 0, P)
        box("logo", (70, y, 31), (40, 0.12, 11), st, 0.3, P)
        box("logo2", (70, y * 1.001, 31), (36, 0.12, 2), paint_mat("logoline", (1, 1, 1), 0.4), 0, P)
        box("skirt", (98, y * 0.96, 8.5), (60, 0.5, 5), dark, 0.1, P)
        for i in range(12):
            box("rib", (26 + i * 11, y * 1.005, 28), (0.35, 0.15, 31), F.mat("ribm", (0.8, 0.8, 0.82), 0.35, 0.6), 0, P)
        box("leg", (30, y * 0.6, 6), (1.2, 1.2, 10), dark, 0.1, P)
        box("tail", (150.2, y * 0.82, 13), (0.4, 3.5, 1.6), red, 0.1, P)
        box("flap", (40, y * 0.85, 4.5), (0.3, 6, 7), plast, 0.05, P)
        box("flap", (143, y * 0.85, 4.5), (0.3, 6, 7), plast, 0.05, P)
    box("doors", (150.1, 0, 28), (0.4, 25, 31), paint_mat("doorpaint", (0.85, 0.86, 0.88), 0.45), 0.2, P)
    for y in (-0.15, 0.15):
        box("doorseam", (150.35, y, 28), (0.1, 0.12, 30), dark, 0, P)
    for z in (16, 40):
        for y in (-12, 12):
            box("hinge", (150.4, y, z), (0.3, 1.2, 0.8), chrome, 0.05, P)
    # wheels: steer axle, tandem drive axles, trailer tandem
    for x in (-17, 24, 34, 126, 136):
        for sg in (-1, 1):
            wheel("wheel", (x, 10.6 * sg, 5.2), 5.2, 3.6, P)
    box("arch", (-17, 0, 11.4), (12, 26, 0.6), plast, 0.3, P)
    return root, Vector((4.0, -11.6, 48.5))


def smoke_stream(origin, f0, f1, n=10, life=40, rise=(1.0, 0.6, 9.0), r0=1.2, r1=7.0, density=3.0,
                 rgb=(0.02, 0.02, 0.022), fade=False):
    """Puffs born every (f1-f0)/n frames at origin, drifting by `rise` (dm/frame*life) and growing."""
    m = soot_mat(density, rgb)
    puffs = []
    step = max(1, (f1 - f0 + life) // n)
    for i in range(n):
        b = f0 - life + i * step  # some puffs already in the air at f0
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=24, ring_count=12, location=origin)
        o = bpy.context.active_object
        o.name = "puff"
        o.data.materials.append(m)
        o.display_type = "WIRE"
        for f, t in ((b, 0.0), (b + life, 1.0)):
            j = i + int(b) * 7  # vary the drift per puff even when called with n=1
            p = Vector(origin) + Vector(rise) * t + Vector((math.sin(j * 1.7) * 3.0 * t, math.cos(j * 2.3) * 3.0 * t, 0))
            s = r0 + (r1 - r0) * (t ** 0.55)
            o.location = p
            o.scale = (s, s, s * 0.85)
            o.rotation_euler = (j * 0.5, j * 0.3, j * 0.9 + t * 1.2)
            for k in ("location", "scale", "rotation_euler"):
                o.keyframe_insert(k, frame=f)
        if fade:  # thick at the pipe, thinning out as it grows (n=1: own material)
            sock = m.node_tree.nodes[m["dens"]].inputs[1]
            for f, k in ((b, 1.0), (b + int(life * 0.5), 0.7), (b + life, 0.0)):
                sock.default_value = density * k
                sock.keyframe_insert("default_value", frame=f)
            wsock = m.node_tree.nodes[m["noise"]].inputs["W"]
            for f, w in ((b, b * 0.173), (b + life, b * 0.173 + 1.4)):  # billows churn while they rise
                wsock.default_value = w
                wsock.keyframe_insert("default_value", frame=f)
        o.hide_render = True
        o.keyframe_insert("hide_render", frame=b - 1)
        o.hide_render = False
        o.keyframe_insert("hide_render", frame=b)
        o.hide_render = True
        o.keyframe_insert("hide_render", frame=b + life)
        for fc in F._fcurves(o.animation_data.action):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR" if fc.data_path != "hide_render" else "CONSTANT"
        puffs.append(o)
    return puffs


def smoke_card_mat(name, rgb, seed):
    """Soft cloud sprite: fractal noise inside a radial falloff; alpha drives the look."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.blend_method = "BLEND" if hasattr(m, "blend_method") else None
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = 1.0
    b.inputs["Specular IOR Level"].default_value = 0.0
    tc = n.new("ShaderNodeTexCoord")
    noise = n.new("ShaderNodeTexNoise")
    noise.noise_dimensions = "4D"
    noise.inputs["Scale"].default_value = 2.6
    noise.inputs["Detail"].default_value = 8
    noise.inputs["Roughness"].default_value = 0.6
    noise.inputs["Distortion"].default_value = 0.4
    noise.inputs["W"].default_value = seed
    l.new(tc.outputs["Generated"], noise.inputs["Vector"])
    cen = n.new("ShaderNodeVectorMath")
    cen.operation = "SUBTRACT"
    cen.inputs[1].default_value = (0.5, 0.5, 0.5)
    l.new(tc.outputs["Generated"], cen.inputs[0])
    ln = n.new("ShaderNodeVectorMath")
    ln.operation = "LENGTH"
    l.new(cen.outputs[0], ln.inputs[0])
    rad = n.new("ShaderNodeMapRange")
    rad.inputs["From Min"].default_value = 0.5
    rad.inputs["From Max"].default_value = 0.08
    l.new(ln.outputs["Value"], rad.inputs["Value"])
    cl = n.new("ShaderNodeMapRange")
    cl.inputs["From Min"].default_value = 0.35
    cl.inputs["From Max"].default_value = 0.68
    l.new(noise.outputs["Fac"], cl.inputs["Value"])
    mul = n.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    l.new(cl.outputs["Result"], mul.inputs[0])
    l.new(rad.outputs["Result"], mul.inputs[1])
    op = n.new("ShaderNodeMath")
    op.operation = "MULTIPLY"
    op.inputs[1].default_value = 1.0
    l.new(mul.outputs[0], op.inputs[0])
    l.new(op.outputs[0], b.inputs["Alpha"])
    # light grey where the noise is thin (sun catches the edges), dark core
    shade = n.new("ShaderNodeMix")
    shade.data_type = "RGBA"
    shade.inputs["A"].default_value = (rgb[0] * 2.6, rgb[1] * 2.6, rgb[2] * 2.6, 1)
    shade.inputs["B"].default_value = (*rgb, 1)
    l.new(mul.outputs[0], shade.inputs["Factor"])
    l.new(shade.outputs["Result"], b.inputs["Base Color"])
    m["opacity"] = op.name
    m["noise"] = noise.name
    return m


def smoke_cards(path, f0, f1, cam, n=90, life=60, drift=(8, 30, 40), r0=2.0, r1=18.0, opacity=0.9,
                rgb=(0.05, 0.048, 0.045), seed=1):
    """Plume of camera-facing cloud cards. path(frame) -> emitter world position."""
    import random
    rnd = random.Random(seed)
    sc = bpy.context.scene
    for i in range(n):
        b = int(f0 - life + i * (f1 - f0 + life) / max(1, n - 1))
        sc.frame_set(min(max(b, f0), f1))
        org = Vector(path(min(max(b, f0), f1)))
        bpy.ops.mesh.primitive_plane_add(size=2, location=org)
        o = bpy.context.active_object
        o.name = "smokecard"
        m = smoke_card_mat("smk%d_%d" % (seed, i), rgb, rnd.random() * 50)
        o.data.materials.append(m)
        c = o.constraints.new("TRACK_TO")
        c.target, c.track_axis, c.up_axis = cam, "TRACK_Z", "UP_Y"
        jit = Vector(((rnd.random() - 0.5) * 6, (rnd.random() - 0.5) * 6, (rnd.random() - 0.5) * 4))
        for f, t in ((b, 0.0), (b + life * 0.5, 0.5), (b + life, 1.0)):
            o.location = org + Vector(drift) * t + jit * t
            sz = r0 + (r1 - r0) * (t ** 0.6)
            o.scale = (sz, sz, sz)
            for k in ("location", "scale"):
                o.keyframe_insert(k, frame=int(f))
        sock = m.node_tree.nodes[m["opacity"]].inputs[1]
        for f, k in ((b, 0.0), (b + 3, opacity), (b + life * 0.45, opacity * 0.8), (b + life, 0.0)):
            sock.default_value = k
            sock.keyframe_insert("default_value", frame=int(f))
        w = m.node_tree.nodes[m["noise"]].inputs["W"]
        w0 = w.default_value
        for f, k in ((b, 0.0), (b + life, 1.2)):
            w.default_value = w0 + k
            w.keyframe_insert("default_value", frame=int(f))
        o.hide_render = True
        o.keyframe_insert("hide_render", frame=b - 1)
        o.hide_render = False
        o.keyframe_insert("hide_render", frame=b)
        o.hide_render = True
        o.keyframe_insert("hide_render", frame=int(b + life))
        for fc in F._fcurves(o.animation_data.action):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT" if fc.data_path == "hide_render" else "LINEAR"


def street_floor(y0=-200, y1=200):
    asphalt = F.mat("asphalt", (0.16, 0.17, 0.18), 0.9)
    return box("road", (0, 0, -0.5), (400, 400, 1), asphalt)


# ---------------- city street ----------------
_PREFAB = {}


def _prefab(key, make):
    """Build a prefab once (hidden), return linked copies after that."""
    if key not in _PREFAB:
        objs = make()
        for o in objs:
            o.hide_render = o.hide_viewport = True
        _PREFAB[key] = objs
    out = []
    for o in _PREFAB[key]:
        c = o.copy()
        c.hide_render = c.hide_viewport = False
        bpy.context.scene.collection.objects.link(c)
        out.append(c)
    return out


def _join(objs, name):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.active_object
    o.name = name
    return o


def window_prefab(w=9.0, h=13.0, frame_rgb=(0.92, 0.9, 0.85)):
    glass = F.mat("winglass", (0.1, 0.14, 0.18), 0.05, 0.3)
    fr = F.mat("winframe", frame_rgb, 0.5)
    parts = [box("wg", (0, -0.25, 0), (0.1, w, h), glass, 0)]
    t = 0.7
    parts += [box("wf", (0.25, 0, (h - t) / 2), (0.5, w + t, t), fr, 0.05),
              box("wf", (0.25, 0, -(h - t) / 2), (0.5, w + t, t), fr, 0.05),
              box("wf", (0.25, (w - t) / 2, 0), (0.5, t, h), fr, 0.05),
              box("wf", (0.25, -(w - t) / 2, 0), (0.5, t, h), fr, 0.05),
              box("wf", (0.25, 0, 0), (0.3, 0.35, h), fr, 0.0),
              box("sill", (0.7, 0, -h / 2 - 0.5), (1.4, w + 1.6, 0.8), fr, 0.08)]
    return [_join(parts, "window")]


def building(x_face, y0, width, floors, rgb, side=1, shop_rgb=(0.85, 0.25, 0.2), brick=False):
    """Facade on the plane x=x_face facing +x*side; spans y0..y0+width. Floors are 32 dm."""
    fh = 32.0
    hgt = floors * fh + 8
    depth = 60.0
    mat_ = brick_mat("brick%d" % int(y0), rgb) if brick else paint_mat("facade%d" % int(y0), rgb, 0.8)
    body = box("bld", (x_face - side * depth / 2, y0 + width / 2, hgt / 2), (depth, width, hgt), mat_, 0.2)
    trim = F.mat("trim", (0.9, 0.88, 0.82), 0.6)
    box("cornice", (x_face + side * 0.8, y0 + width / 2, hgt - 1.5), (3, width + 2, 3), trim, 0.3)
    box("band", (x_face + side * 0.4, y0 + width / 2, fh + 2), (1.2, width, 1.4), trim, 0.1)
    # upper floors: windows
    nwin = max(1, int(width // 16))
    for fl in range(1, floors):
        for i in range(nwin):
            y = y0 + (i + 0.5) * width / nwin
            for o in _prefab("win", window_prefab):
                o.location = (x_face + side * 0.05, y, fl * fh + fh * 0.5 + 2)
                o.rotation_euler = (0, 0, 0 if side > 0 else math.pi)
    # ground floor: shop window, awning, door
    glass = F.mat("shopglass", (0.12, 0.16, 0.2), 0.04, 0.4)
    box("shopwin", (x_face + side * 0.1, y0 + width * 0.42, 13), (0.3, width * 0.55, 16), glass, 0)
    box("shopframe", (x_face + side * 0.3, y0 + width * 0.42, 4.5), (0.8, width * 0.58, 1.2), trim, 0.1)
    box("door", (x_face + side * 0.1, y0 + width * 0.85, 11), (0.4, 9, 22), F.mat("doorw", (0.25, 0.15, 0.1), 0.6), 0.1)
    aw = box("awning", (x_face + side * 4, y0 + width * 0.42, 23.5), (8, width * 0.6, 0.6), paint_mat("awn%d" % int(y0), shop_rgb, 0.7), 0.2)
    aw.rotation_euler = (0, side * math.radians(-14), 0)
    return body


def tile_mat():
    """Warm square pavers."""
    m, n, l, b = nodes_mat("pavers")
    tc = n.new("ShaderNodeTexCoord")
    br = n.new("ShaderNodeTexBrick")
    br.inputs["Scale"].default_value = 0.25
    br.inputs["Mortar Size"].default_value = 0.03
    br.inputs["Brick Width"].default_value = 1.0
    br.inputs["Row Height"].default_value = 1.0
    br.offset = 0.0
    br.inputs["Color1"].default_value = (0.62, 0.46, 0.34, 1)
    br.inputs["Color2"].default_value = (0.5, 0.36, 0.27, 1)
    br.inputs["Mortar"].default_value = (0.3, 0.27, 0.24, 1)
    l.new(tc.outputs["Object"], br.inputs["Vector"])
    l.new(br.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.8
    return m


def lamp_post(x, y):
    m = F.mat("lampm", (0.12, 0.13, 0.14), 0.45, 0.6)
    F.cyl("pole", (x, y, 24), 0.45, 48, m, verts=16)
    box("arm", (x - 3, y, 47.5), (6, 0.6, 0.6), m, 0.1)
    box("lamphead", (x - 5.5, y, 47), (3, 2, 1), m, 0.2)


def tree(x, y, s=1.0):
    bark = F.mat("bark", (0.22, 0.15, 0.1), 0.9)
    F.cyl("trunk", (x, y, 12 * s), 0.9 * s, 24 * s, bark, verts=12)
    leaf, n, l, b = nodes_mat("leaves")
    b.inputs["Base Color"].default_value = (0.12, 0.45, 0.06, 1)
    b.inputs["Roughness"].default_value = 0.8
    for i, (dx, dy, dz, r) in enumerate(((0, 0, 30, 9), (4, 3, 27, 7), (-4, -2, 27, 7), (1, -4, 34, 6))):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=r * s, location=(x + dx * s, y + dy * s, dz * s))
        o = bpy.context.active_object
        o.data.materials.append(leaf)
        tex = bpy.data.textures.new("lt%d" % i, "CLOUDS")
        tex.noise_scale = 1.2
        md = o.modifiers.new("d", "DISPLACE")
        md.texture, md.strength = tex, 2.2 * s
        bpy.ops.object.shade_smooth()


def city_world(sky_top=(0.06, 0.3, 0.95), sky_low=(0.45, 0.7, 1.0), sun_deg=(52, 0, 35)):
    """Bright blue sky with fluffy clouds (world shader) + warm sun."""
    sc = bpy.context.scene
    sc.render.film_transparent = False
    w = bpy.data.worlds.new("sky")
    w.use_nodes = True
    n, l = w.node_tree.nodes, w.node_tree.links
    bg = n["Background"]
    tc = n.new("ShaderNodeTexCoord")
    sep = n.new("ShaderNodeSeparateXYZ")
    l.new(tc.outputs["Generated"], sep.inputs[0])
    ramp = n.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.5
    ramp.color_ramp.elements[0].color = (*sky_low, 1)
    ramp.color_ramp.elements[1].position = 0.68
    ramp.color_ramp.elements[1].color = (*sky_top, 1)
    l.new(sep.outputs["Z"], ramp.inputs["Fac"])
    # clouds: noise on the view direction, flattened toward the horizon
    vm = n.new("ShaderNodeVectorMath")
    vm.operation = "DIVIDE"
    l.new(tc.outputs["Generated"], vm.inputs[0])
    zz = n.new("ShaderNodeCombineXYZ")
    mz = n.new("ShaderNodeMath")
    mz.operation = "ADD"
    mz.inputs[1].default_value = 0.15
    l.new(sep.outputs["Z"], mz.inputs[0])
    for c in ("X", "Y", "Z"):
        l.new(mz.outputs[0], zz.inputs[c])
    l.new(zz.outputs[0], vm.inputs[1])
    noise = n.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 1.6
    noise.inputs["Detail"].default_value = 8
    noise.inputs["Roughness"].default_value = 0.55
    l.new(vm.outputs[0], noise.inputs["Vector"])
    cl = n.new("ShaderNodeMapRange")
    cl.inputs["From Min"].default_value = 0.52
    cl.inputs["From Max"].default_value = 0.68
    l.new(noise.outputs["Fac"], cl.inputs["Value"])
    above = n.new("ShaderNodeMapRange")
    above.inputs["From Min"].default_value = 0.02
    above.inputs["From Max"].default_value = 0.12
    l.new(sep.outputs["Z"], above.inputs["Value"])
    mul = n.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    l.new(cl.outputs["Result"], mul.inputs[0])
    l.new(above.outputs["Result"], mul.inputs[1])
    mix = n.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    l.new(mul.outputs[0], mix.inputs["Factor"])
    l.new(ramp.outputs["Color"], mix.inputs["A"])
    mix.inputs["B"].default_value = (1.0, 1.0, 1.0, 1)
    l.new(mix.outputs["Result"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 1.15
    sc.world = w
    sd = bpy.data.lights.new("sun", "SUN")
    sd.energy, sd.angle, sd.color = 4.0, math.radians(3), (1.0, 0.93, 0.8)
    so = bpy.data.objects.new("sun", sd)
    so.rotation_euler = tuple(math.radians(a_) for a_ in sun_deg)
    sc.collection.objects.link(so)


def dust(center, size=(40, 60, 30), n=120, f0=0, f1=100, seed=1):
    """Sunlit specks drifting in the air (read as bokeh with DOF)."""
    import random
    rnd = random.Random(seed)
    m = bpy.data.materials.new("dust")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (1, 0.95, 0.85, 1)
    b.inputs["Emission Color"].default_value = (1, 0.92, 0.75, 1)
    b.inputs["Emission Strength"].default_value = 1.2
    b.inputs["Alpha"].default_value = 0.5
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.035)
    proto = bpy.context.active_object
    proto.data.materials.append(m)
    for i in range(n):
        o = proto.copy()
        bpy.context.scene.collection.objects.link(o)
        p = Vector(center) + Vector(((rnd.random() - 0.5) * size[0], (rnd.random() - 0.5) * size[1], (rnd.random() - 0.3) * size[2]))
        v = Vector(((rnd.random() - 0.5) * 0.06, (rnd.random() - 0.5) * 0.06, 0.02 + rnd.random() * 0.04))
        F.key(o, f0, location=p)
        F.key(o, f1, location=p + v * (f1 - f0))
        for fc in F._fcurves(o.animation_data.action):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
    bpy.data.objects.remove(proto)


def city_street(wall_x=-5.2, near_y=-40, far_y=420, road_w=70.0):
    """Street running along +y: sidewalk + buildings on the wall side (x<wall_x),
    road, far sidewalk and buildings across (x>...). Returns nothing."""
    pave = tile_mat()
    asphalt = F.mat("asphalt", (0.07, 0.075, 0.09), 0.85)
    curb = F.mat("curb", (0.72, 0.72, 0.7), 0.8)
    paint = F.mat("lane", (0.95, 0.93, 0.85), 0.7)
    sw = 30.0  # sidewalk width
    L = far_y - near_y
    yc = (near_y + far_y) / 2
    box("sidewalk", (wall_x + sw / 2, yc, -0.3), (sw, L, 0.6), pave, 0.05)
    box("curb", (wall_x + sw, yc, -0.3), (1.2, L, 1.2), curb, 0.1)
    box("road", (wall_x + sw + road_w / 2, yc, -0.9), (road_w, L, 0.6), asphalt)
    for y in range(int(near_y), int(far_y), 40):
        box("dash", (wall_x + sw + road_w / 2, y, -0.58), (1.0, 18, 0.05), paint)
    x2 = wall_x + sw + road_w
    box("sidewalk2", (x2 + sw / 2, yc, -0.3), (sw, L, 0.6), pave, 0.05)
    box("curb2", (x2, yc, -0.3), (1.2, L, 1.2), curb, 0.1)
    cols = [(0.85, 0.32, 0.06), (0.08, 0.38, 0.78), (0.92, 0.66, 0.08), (0.78, 0.16, 0.24), (0.1, 0.55, 0.35),
            (0.45, 0.2, 0.7), (0.95, 0.5, 0.55)]
    shops = [(0.05, 0.3, 0.75), (0.85, 0.12, 0.08), (0.06, 0.5, 0.25), (0.95, 0.55, 0.02), (0.6, 0.1, 0.6)]
    # wall side (the tagged brick wall is the first building)
    y, i = 34.0, 0
    while y < far_y:
        wdt = 44 + (i * 17) % 24
        building(wall_x, y, wdt, 3 + (i % 3), cols[i % len(cols)], 1, shops[i % len(shops)], brick=(i % 3 == 1))
        y += wdt
        i += 1
    # across the street
    y, i = near_y, 2
    while y < far_y:
        wdt = 40 + (i * 13) % 26
        building(x2 + sw, y, wdt, 3 + ((i + 1) % 3), cols[i % len(cols)], -1, shops[i % len(shops)], brick=(i % 3 == 0))
        y += wdt
        i += 1
    for y in range(20, int(far_y), 70):
        lamp_post(wall_x + sw - 3, y)
        tree(x2 + 6, y + 35, 1.0)


def dof(cd, focus_obj, fstop=0.5):
    cd.dof.use_dof = True
    cd.dof.focus_object = focus_obj
    cd.dof.aperture_fstop = fstop


# ---------------- shots ----------------
def lights(target, k=1.0):
    t = bpy.data.objects.new("lt", None)
    t.location = target
    bpy.context.scene.collection.objects.link(t)
    F.area_light("key", Vector(target) + Vector((-22, -26, 30)), 26000 * k, 10, t, (1, 0.95, 0.88))
    F.area_light("fill", Vector(target) + Vector((20, -18, 12)), 9000 * k, 14, t, (0.85, 0.95, 1))
    F.area_light("rim", Vector(target) + Vector((8, 30, 26)), 16000 * k, 8, t, (0.85, 1, 1))


def kai_build(extra):
    rec = F.kai_recipe(extra)
    foot, top = H.build(rec, OUT)
    arm = bpy.data.objects["rig"]
    for o in bpy.data.objects:
        if o.type == "MESH" and o.parent is None:
            o.parent = arm
    arm.location = (0, 0, -foot)
    bpy.context.view_layer.update()
    return arm, top - foot


def relax_left(arm):
    a = F.aim_bone
    a(arm, "upperarm01.L", (0.3, -0.05, -1))
    a(arm, "upperarm02.L", (0.3, -0.05, -1))
    a(arm, "lowerarm01.L", (0.12, -0.3, -1))
    a(arm, "lowerarm02.L", (0.12, -0.3, -1))
    grip(arm, "L", 0.3)


def grip(arm, side="R", k=1.0):
    """Curl the fingers around a marker."""
    from mathutils import Quaternion
    for pb in arm.pose.bones:
        n = pb.name
        if n.startswith("finger") and n.endswith("." + side) and not n.startswith("finger1"):
            seg = n.split("-")[1][0]
            ang = {"1": 60, "2": 75, "3": 55}.get(seg, 0) * k  # +X curls toward the palm (measured)
            pb.rotation_mode = "QUATERNION"
            pb.rotation_quaternion = Quaternion((1, 0, 0), math.radians(ang)) @ pb.rotation_quaternion
    bpy.context.view_layer.update()


def reach(arm, side, target_world, bend=(0, 0, -0.35)):
    """Point the arm so the wrist lands on target_world (elbow slightly down)."""
    a = F.aim_bone
    inv = arm.matrix_world.inverted()
    t = inv @ Vector(target_world)
    sh = arm.pose.bones["upperarm01." + side].head
    d = t - sh
    for b in ("upperarm01.", "upperarm02."):
        a(arm, b + side, d.normalized() + Vector(bend))
    el = arm.pose.bones["lowerarm01." + side].head
    for b in ("lowerarm01.", "lowerarm02."):
        a(arm, b + side, t - el)


def alive(a, t, amp=1.0, seed=0.0):
    """Never a mannequin: breathing, weight shift, torso sway, head bobs (t in frames)."""
    u = t / 30.0 + seed
    F.turn(a, "spine01", "Z", amp * 4.0 * math.sin(u * 1.3))
    F.turn(a, "spine03", "X", amp * 2.5 * math.sin(u * 2.1 + 0.7))
    F.turn(a, "spine03", "Y", amp * 2.0 * math.sin(u * 0.9 + 1.3))
    F.turn(a, "neck01", "X", amp * 3.0 * math.sin(u * 2.6 + 0.2))
    F.turn(a, "head", "Z", amp * 6.0 * math.sin(u * 1.1 + 2.0))
    F.turn(a, "head", "Y", amp * 3.5 * math.sin(u * 1.7 + 0.5))


def marker_obj():
    root = bpy.data.objects.new("marker", None)
    bpy.context.scene.collection.objects.link(root)
    body = F.mat("markerbody", (0.92, 0.92, 0.9), 0.45)
    black = F.mat("markercap", (0.03, 0.03, 0.035), 0.3)
    red = F.mat("markerstripe", (0.75, 0.08, 0.06), 0.45)
    s_ = 1.25  # a touch larger than life so it reads on a phone
    F.cyl("mk_body", (0, 0, -0.1 * s_), 0.13 * s_, 1.25 * s_, body, parent=root)
    F.cyl("mk_stripe", (0, 0, 0.05 * s_), 0.135 * s_, 0.32 * s_, red, parent=root)
    F.cyl("mk_end", (0, 0, -0.76 * s_), 0.125 * s_, 0.1 * s_, black, parent=root)
    F.cyl("mk_cone", (0, 0, 0.6 * s_), 0.1 * s_, 0.18 * s_, black, parent=root)
    F.cyl("mk_tip", (0, 0, 0.76 * s_), 0.045 * s_, 0.2 * s_, black, parent=root)
    cap = F.cyl("mk_cap", (0, 0, -0.95 * s_), 0.14 * s_, 0.42 * s_, black, parent=root)
    box("mk_clip", (0.16 * s_, 0, -0.95 * s_), (0.04 * s_, 0.07 * s_, 0.36 * s_), black, 0.01, root)
    return root


def follow_hand(obj, arm, side, f0, f1, step=1, out=0.0):
    """Key obj in the fist every `step` frames: through the curled fingers, tip out of the pinky side."""
    sc = bpy.context.scene
    obj.rotation_mode = "QUATERNION"
    for f in range(f0, f1 + 1, step):
        sc.frame_set(f)
        w, pbs = arm.matrix_world, arm.pose.bones
        c = sum((w @ pbs["finger%d-2.%s" % (i, side)].head for i in (2, 3, 4, 5)), Vector()) / 4
        wr = w @ pbs["wrist." + side].head
        c = c + (c - wr).normalized() * -0.15
        d = (w @ pbs["finger5-1." + side].head - w @ pbs["finger2-1." + side].head).normalized()
        F.key(obj, f, location=c + d * out, rotation_quaternion=d.to_track_quat("Z", "Y"))


def stroke(points, m, depth=0.16, flat_x=None):
    cu = bpy.data.curves.new("stroke", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = depth
    cu.bevel_resolution = 3
    sp = cu.splines.new("POLY")
    sp.points.add(len(points) - 1)
    for i, p in enumerate(points):
        sp.points[i].co = (*p, 1)
    o = bpy.data.objects.new("stroke", cu)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(m)
    if flat_x is not None:  # paint on the wall plane x=flat_x: squash the tube flat
        for p_ in sp.points:
            p_.co = (0, p_.co[1], p_.co[2], 1)
        o.location.x = flat_x
        o.scale.x = 0.04
    return o


def ink_mat():
    m = F.mat("ink", (0.012, 0.012, 0.014), 0.25)
    return m


def shot1(f0, f1):
    """Kai tags INK on a brick wall, then turns to camera holding the marker."""
    arm, hgt = kai_build([(F.E + "mouth-corner-puller", 0.55), (F.E + "eyebrows-left-up", 0.4),
                          (F.E + "eyebrows-right-up", 0.4), (F.E + "eye-left-opened-up", 0.2),
                          (F.E + "eye-right-opened-up", 0.2)])
    wx = -5.2  # wall face plane (x)
    box("wall", (wx - 30, -11, 50), (60, 90, 100), brick_mat(), 0.05)
    city_street(wx)
    # letters I N K on the wall (y, z), drawn left to right as seen from camera (+y -> -y)
    zb, zt = hgt * 0.68, hgt * 0.92
    letters = [
        [(7.0, zt), (7.0, zb)],                                   # I
        [(5.6, zb), (5.6, zt), (3.6, zb), (3.6, zt)],             # N
        [(2.2, zt), (2.2, zb)], [(0.4, zt), (2.2, (zb + zt) / 2), (0.3, zb)],  # K
    ]
    m = ink_mat()
    letters = [[(7.3 - y, z) for y, z in L] for L in letters]  # camera sees +y on the right
    strokes = [stroke([(wx, y, z) for y, z in L], m, 0.21, flat_x=wx + 0.02) for L in letters]
    lens = [sum((Vector(L[i + 1]) - Vector(L[i])).length for i in range(len(L) - 1)) for L in letters]
    total = sum(lens) + 1.2 * (len(letters) - 1)  # pen-up hops count as time too
    d0, d1 = f0 + 2, f0 + 44
    yaw0, yaw1 = math.radians(-90), math.radians(17)
    arm.rotation_euler = (0, 0, yaw0)
    arm.keyframe_insert("rotation_euler", frame=f0)
    arm.keyframe_insert("rotation_euler", frame=d1 + 3)
    arm.rotation_euler = (0, 0, yaw1)
    arm.keyframe_insert("rotation_euler", frame=d1 + 16)
    arm.location = (wx + 6.6, 3.6, arm.location.z)
    arm.keyframe_insert("location", frame=f0)

    def pen_at(dist):
        """Pen position after travelling `dist` along the letters; also stroke progress list."""
        prog = []
        rem = dist
        pos = Vector(letters[0][0])
        for L, ln in zip(letters, lens):
            if rem <= 0:
                prog.append(0.0)
                continue
            t = min(rem, ln)
            prog.append(t / ln)
            acc = 0.0
            for i in range(len(L) - 1):
                a_, b_ = Vector(L[i]), Vector(L[i + 1])
                sl = (b_ - a_).length
                if acc + sl >= t:
                    pos = a_ + (b_ - a_) * ((t - acc) / sl)
                    break
                acc += sl
            else:
                pos = Vector(L[-1])
            rem -= ln + 1.2
        return pos, prog

    for f in range(f0, f1 + 1):
        dist = total * min(1.0, max(0.0, (f - d0) / (d1 - d0)))
        pos, prog = pen_at(dist)
        for o, p in zip(strokes, prog):
            o.data.bevel_factor_end = p
            o.data.keyframe_insert("bevel_factor_end", frame=f)
        if f <= d1 and f % 2 == 0:
            tgt = Vector((wx + 1.3, pos.x, pos.y))

            bpy.context.scene.frame_set(f)

            def pose_draw(a, tgt=tgt, f=f):
                relax_left(a)
                alive(a, f, 0.8)
                reach(a, "R", tgt)
                grip(a)
            F.key_pose(arm, f, pose_draw)

    def show(a, f):
        k = (f - (d1 + 16)) / 30.0
        relax_left(a)
        alive(a, f, 1.0, 3.0)
        lift = 0.12 * math.sin(k * 5.0)  # presents the marker, small pumps on the beat
        F.aim_bone(a, "upperarm01.R", (-0.25, -0.35 - lift, -1))
        F.aim_bone(a, "upperarm02.R", (-0.25, -0.35 - lift, -1))
        F.aim_bone(a, "lowerarm01.R", (0.25 + 0.1 * math.sin(k * 3.3), -0.8, 0.6 + lift))
        F.aim_bone(a, "lowerarm02.R", (0.25 + 0.1 * math.sin(k * 3.3), -0.8, 0.6 + lift))
        grip(a)
        F.turn(a, "head", "X", 6 * math.sin(k * 6.0))  # nods while "talking"
    for f in range(d1 + 16, f1 + 1, 3):
        F.key_pose(arm, f, lambda a, f=f: show(a, f))
    mk = marker_obj()
    follow_hand(mk, arm, "R", f0, f1, 1, out=0.35)
    city_world()
    dust((wx + 6, 2, hgt * 0.7), (16, 26, 14), 45, f0, f1, 7)
    cam, cd, aim = F.camera(lens=32)
    dof(cd, aim, 0.6)
    F.key(cam, f0, location=(9, -20, hgt * 0.78))
    F.key(cam, f1, location=(7, -15, hgt * 0.76))
    F.key(aim, f0, location=(wx + 3, 3.5, hgt * 0.74))
    F.key(aim, f1, location=(wx + 5, 3.0, hgt * 0.72))
    lights((wx + 4, 3, hgt * 0.7), 0.45)


def shot2(f0, f1):
    """Truck rolls down the street toward us, stack puffing black soot (low angle from the sidewalk)."""
    wx = -5.2
    city_street(wx)
    root, top_local = truck()
    road_x = wx + 30 + 70 * 0.3
    root.rotation_euler = (0, 0, math.radians(90))  # cab faces -y (toward camera)
    F.key(root, f0, location=(road_x, 150, 0))
    F.key(root, f1, location=(road_x, 112, 0))
    for fc in F._fcurves(root.animation_data.action):
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
    sc = bpy.context.scene
    sc.frame_set((f0 + f1) // 2)
    top_mid = root.matrix_world @ top_local
    cam, cd, aim = F.camera(lens=30)

    def stack_at(f):
        sc.frame_set(f)
        return root.matrix_world @ top_local
    t0, t1 = stack_at(f0), stack_at(f1)
    smoke_cards(stack_at, f0, f1, cam, n=150, life=64, drift=(30, 14, 40), r0=1.6, r1=14, opacity=0.9)
    city_world()
    F.key(cam, f0, location=(wx + 92, 44, 8))
    F.key(cam, f1, location=(wx + 88, 52, 9))
    F.key(aim, f0, location=t0 + Vector((0, 0, -4)))
    F.key(aim, f1, location=t1 + Vector((0, 0, 2)))
    dof(cd, aim, 0.8)
    lights(top_mid + Vector((0, 0, -12)), 0.5)


def grade(png, sat=1.18, bloom=0.22):
    """Fresh bright look: a touch more colour and a soft glow around highlights."""
    from PIL import Image, ImageEnhance, ImageFilter
    im = Image.open(png).convert("RGB")
    im = ImageEnhance.Color(im).enhance(sat)
    a = np.asarray(im).astype(np.float32) / 255.0
    hi = np.clip((a.max(axis=2, keepdims=True) - 0.72) / 0.28, 0, 1) * a
    glow = Image.fromarray((hi * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(im.width / 45))
    g = np.asarray(glow).astype(np.float32) / 255.0
    out = 1 - (1 - a) * (1 - g * bloom)  # screen blend
    Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).save(png)


def render(out_dir, frames):
    sc = bpy.context.scene
    os.makedirs(out_dir, exist_ok=True)
    for f in frames:
        path = os.path.join(out_dir, "f%04d.png" % f)
        if os.environ.get("SKIP_DONE") and os.path.exists(path):
            continue
        sc.frame_set(f)
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        if sc.render.film_transparent:
            F.teal_bg(path)
        grade(path)
        print("saved", path, flush=True)


def main():
    F.render_setup(samples=int(os.environ.get("SAMPLES", "24")))
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    sc.cycles.volume_step_rate = 2.0
    sc.cycles.transparent_max_bounces = 96
    f0, f1 = RANGES[SHOT]
    {1: shot1, 2: shot2}[SHOT](f0, f1)
    sc.frame_start, sc.frame_end = f0, f1
    if FR == "all":
        frames = range(f0, f1 + 1)
    elif FR == "mid":
        frames = [(f0 + f1) // 2]
    else:
        frames = [int(x) for x in FR.split(",")]
    render(os.path.join(OUT, "shot%d" % SHOT), frames)


if __name__ == "__main__":
    main()
