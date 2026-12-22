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
import tv_hands as T  # noqa: E402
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


def brick_mat(name="brick", rgb=(0.55, 0.22, 0.14), plane="YZ"):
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
    l.new(xyz.outputs["Y" if plane == "YZ" else "X"], yzx.inputs["X"])  # wall plane -> brick u,v
    l.new(xyz.outputs["Z"], yzx.inputs["Y"])
    l.new(xyz.outputs["X" if plane == "YZ" else "Y"], yzx.inputs["Z"])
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
                rgb=(0.05, 0.048, 0.045), seed=1, prewarm=True):
    """Plume of camera-facing cloud cards. path(frame) -> emitter world position."""
    import random
    rnd = random.Random(seed)
    sc = bpy.context.scene
    for i in range(n):
        s0 = f0 - life if prewarm else f0  # prewarm: the plume already exists on the first frame
        b = int(s0 + i * (f1 - s0) / max(1, n - 1))
        sc.frame_set(min(max(b, f0), f1))
        org = Vector(path(min(max(b, f0), f1)))
        bpy.ops.mesh.primitive_plane_add(size=2, location=org)
        o = bpy.context.active_object
        o.name = "smokecard"
        m = smoke_card_mat("smk%d_%d" % (seed, i), rgb, rnd.random() * 50)
        o.data.materials.append(m)
        c = o.constraints.new("TRACK_TO")
        c.target, c.track_axis, c.up_axis = cam, "TRACK_Z", "UP_Y"
        o.visible_shadow = o.visible_diffuse = o.visible_glossy = False  # sprite: seen by the lens only (no square shadows, faster)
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


# ---------------- cast (several people per shot) ----------------
CAST = {
    "arjun": dict(  # engineer, India
        targets=[("macrodetails/caucasian-male-young", 0.45), ("macrodetails/african-male-young", 0.25),
                 ("macrodetails/asian-male-young", 0.3),
                 ("macrodetails/proportions/male-young-averagemuscle-averageweight-idealproportions", 0.6),
                 ("macrodetails/height/male-young-averagemuscle-averageweight-maxheight", 0.2)],
        skin="skins/cutoff3d_indian_female_skin/indian_skin2e.png", eyes="eyes/materials/brown_eye.png",
        hair="hair/short04/short04", hair_tint=(0.03, 0.025, 0.02), brows="eyebrows/eyebrow001/eyebrow001",
        lashes="eyelashes/eyelashes01/eyelashes01",
        clothes=["clothes/male_worksuit01/male_worksuit01", "clothes/shoes03/shoes03"],
        cloth_tint={"male_worksuit01": (0.08, 0.32, 0.85)}, shirt=None, pants=None, arms_down=41, legs_in=1.5),
    "priya": dict(
        targets=[("macrodetails/caucasian-female-young", 0.45), ("macrodetails/african-female-young", 0.25),
                 ("macrodetails/asian-female-young", 0.3),
                 ("macrodetails/proportions/female-young-averagemuscle-averageweight-idealproportions", 0.6)],
        skin="skins/cutoff3d_indian_female_skin/indian_skin2e.png", eyes="eyes/materials/brown_eye.png",
        hair="hair/ponytail01/ponytail01", hair_tint=(0.03, 0.02, 0.015), brows="eyebrows/eyebrow001/eyebrow001",
        lashes="eyelashes/eyelashes01/eyelashes01",
        clothes=["clothes/male_casualsuit06/male_casualsuit06", "clothes/shoes02/shoes02"],
        cloth_tint={}, shirt=(0.95, 0.42, 0.05), pants=(0.07, 0.07, 0.09), arms_down=41, legs_in=1.5),
    "mia": dict(  # Kai's friend
        targets=[("macrodetails/caucasian-female-young", 0.7), ("macrodetails/caucasian-female-child", 0.3),
                 ("macrodetails/proportions/female-young-averagemuscle-averageweight-idealproportions", 0.6)],
        skin="skins/young_caucasian_female/young_lightskinned_female_diffuse.png", eyes="eyes/materials/blue_eye.png",
        hair="hair/ponytail01/ponytail01", hair_tint=(0.45, 0.16, 0.05), brows="eyebrows/eyebrow001/eyebrow001",
        lashes="eyelashes/eyelashes01/eyelashes01",
        clothes=["clothes/male_casualsuit06/male_casualsuit06", "clothes/shoes06/shoes06"],
        cloth_tint={}, shirt=(0.9, 0.12, 0.4), pants=None, arms_down=41, legs_in=1.5),
    "leo": dict(
        targets=[("macrodetails/african-male-young", 0.7), ("macrodetails/african-male-child", 0.3),
                 ("macrodetails/proportions/male-young-averagemuscle-averageweight-idealproportions", 0.6)],
        skin="skins/young_african_male/young_darkskinned_male_diffuse.png", eyes="eyes/materials/brown_eye.png",
        hair="hair/afro01/afro01", hair_tint=(0.03, 0.02, 0.015), brows="eyebrows/eyebrow001/eyebrow001",
        lashes="eyelashes/eyelashes01/eyelashes01",
        clothes=["clothes/male_casualsuit03/male_casualsuit03", "clothes/shoes05/shoes05"],
        cloth_tint={}, shirt=None, pants=None, arms_down=41, legs_in=1.5),
}


def person_blend(name, extra=()):
    """Build a person once into OUT/chars/<name>.blend (H.build wipes the scene, so each in turn)."""
    d = os.path.abspath(os.path.join(OUT, "chars"))
    os.makedirs(d, exist_ok=True)
    key = name + ("_" + "_".join("%s%.2f" % (os.path.basename(t), w) for t, w in extra) if extra else "")
    path = os.path.join(d, key.replace("/", "-") + ".blend")
    if os.path.exists(path):
        return path
    rec = F.kai_recipe(extra) if name == "kai" else dict(CAST[name], targets=CAST[name]["targets"] + list(extra))
    rec.setdefault("pose_fn", None)
    foot, top = H.build(rec, d)
    arm = bpy.data.objects["rig"]
    for o in list(bpy.data.objects):
        if o.type == "MESH" and o.parent is None:
            o.parent = arm
    arm["foot"], arm["top"] = foot, top
    arm.name = "rig_" + name
    bpy.ops.wm.save_as_mainfile(filepath=path, copy=True)
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    return path


def place_person(name, loc=(0, 0), yaw=0.0, extra=()):
    """Append a cached person; rig stands with feet on z=0 at loc. Returns (arm, height)."""
    path = person_blend(name, extra)
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        dst.objects = list(src.objects)
    arm = None
    for o in dst.objects:
        bpy.context.scene.collection.objects.link(o)
        if o.type == "ARMATURE":
            arm = o
    if name in ("arjun", "priya"):  # warm brown Indian skin (the CC0 texture is too pale)
        for o in dst.objects:
            for sl in getattr(o, "material_slots", []):
                m = sl.material
                if o.type == "MESH" and m and m.name.startswith("skin") and "tone" not in m.node_tree.nodes:
                    n, l = m.node_tree.nodes, m.node_tree.links
                    bc = n["Principled BSDF"].inputs["Base Color"]
                    src_ = bc.links[0].from_socket
                    mx = n.new("ShaderNodeMix")
                    mx.name, mx.data_type, mx.blend_type = "tone", "RGBA", "MULTIPLY"
                    mx.inputs["Factor"].default_value = 1.0
                    mx.inputs[7].default_value = (0.66, 0.47, 0.35, 1)
                    l.new(src_, mx.inputs[6])
                    l.new(mx.outputs[2], bc)
    arm.location = (loc[0], loc[1], -arm["foot"])
    arm.rotation_euler = (0, 0, yaw)
    bpy.context.view_layer.update()
    return arm, arm["top"] - arm["foot"]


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


def talk(a, f, amp=1.0, seed=0.0):
    """Jaw moves like speech (syllables ~5/s with pauses) - faces are never frozen."""
    u = f / 30.0 + seed
    syl = max(0.0, math.sin(u * 31.0)) * (0.55 + 0.45 * math.sin(u * 7.3)) * (1 if math.sin(u * 2.1) > -0.4 else 0.2)
    F.turn(a, "jaw", "X", amp * 11.0 * syl)


def fist_center(a, side):
    w, pbs = a.matrix_world, a.pose.bones
    c = sum((w @ pbs["finger%d-2.%s" % (i, side)].head for i in (2, 3, 4, 5)), Vector()) / 4
    wr = w @ pbs["wrist." + side].head
    return c + (c - wr).normalized() * -0.15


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


def follow_hand(obj, arm, side, f0, f1, step=1, out=0.0, flip=False):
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
        if flip:  # tip out of the thumb side (marker shown tip-up)
            d = -d
        F.key(obj, f, location=c + d * out, rotation_quaternion=d.to_track_quat("Z", "Y"))


def stroke(points, m, depth=0.16, flat_x=None):
    cu = bpy.data.curves.new("stroke", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = depth
    cu.bevel_resolution = 3
    cu.bevel_factor_mapping_end = "SPLINE"  # ink length follows the pen by distance, not by point count
    # sharp corners: extra points right beside each corner keep the full line width on diagonals
    P = [Vector(q) for q in points]
    dense = [P[0]]
    for a_, b_, c_ in zip(P, P[1:], P[2:]):
        if (b_ - a_).angle(c_ - b_, 0) > 0.6:
            dense += [b_ + (a_ - b_).normalized() * 0.03, b_, b_ + (c_ - b_).normalized() * 0.03]
        else:
            dense.append(b_)
    points = [tuple(q) for q in dense + [P[-1]]]
    cu.use_fill_caps = True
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
        [(7.1, zt), (7.1, zb)],                                   # I
        [(6.0, zb), (6.0, zt), (4.3, zb), (4.3, zt)],             # N
        [(3.0, zt), (3.0, zb)], [(1.3, zt), (3.0, (zb + zt) / 2), (1.2, zb)],  # K
    ]
    m = ink_mat()
    letters = [[(7.3 - y, z) for y, z in L] for L in letters]  # camera sees +y on the right
    strokes = [stroke([(wx, y, z) for y, z in L], m, 0.17, flat_x=wx + 0.02) for L in letters]
    lens = [sum((Vector(L[i + 1]) - Vector(L[i])).length for i in range(len(L) - 1)) for L in letters]
    total = sum(lens) + 1.2 * (len(letters) - 1)  # pen-up hops count as time too
    d0, d1 = f0 + 2, f0 + 44
    yaw0, yaw1 = math.radians(-90), math.radians(17)
    arm.rotation_euler = (0, 0, yaw0)
    arm.keyframe_insert("rotation_euler", frame=f0)
    arm.keyframe_insert("rotation_euler", frame=d1 + 3)
    arm.rotation_euler = (0, 0, yaw1)
    arm.keyframe_insert("rotation_euler", frame=d1 + 16)
    arm.location = (wx + 4.5, 2.2, arm.location.z)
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

    held, miss = T.Held(marker_obj(), arm, "R"), []
    T.light_view(True)
    for f in range(f0, f1 + 1):
        dist = total * min(1.0, max(0.0, (f - d0) / (d1 - d0)))
        pos, prog = pen_at(dist)
        for o, p in zip(strokes, prog):
            o.data.bevel_factor_end = p
            o.data.keyframe_insert("bevel_factor_end", frame=f)
        if f <= d1:
            bpy.context.scene.frame_set(f)
            tip = Vector((wx + 0.05, pos.x, pos.y))

            def body(a, f=f, pos=pos):
                alive(a, f, 0.8)
                F.turn(a, "head", "X", 4 - 5 * (pos.y - hgt * 0.8))

            F.key_pose(arm, f, lambda a, f=f, tip=tip: miss.append(T.draw_pose(a, f, tip, held, body)))
    print("shot1 pen miss max %.4f" % max(miss))

    def show_body(a, f):
        k = (f - (d1 + 14)) / 30.0
        alive(a, f, 1.0, 3.0)
        F.turn(a, "head", "X", 6 * math.sin(k * 6.0))  # nods while "talking"
    for f in range(d1 + 14, f1 + 2, 2):
        sc_ = bpy.context.scene
        sc_.frame_set(f)
        k = (f - d1) / 30.0
        F.key_pose(arm, f, lambda a, f=f, k=k: T.show_pose(a, f, hgt, held, z=0.755 + 0.012 * math.sin(k * 5),
                                                           body=lambda a_: show_body(a_, f)))
    held.finish(f0, f1)
    city_world()
    dust((wx + 6, 2, hgt * 0.7), (16, 26, 14), 45, f0, f1, 7)
    cam, cd, aim = F.camera(lens=32)
    dof(cd, aim, 0.6)
    F.key(cam, f0, location=(6.5, -14.5, hgt * 0.84))
    F.key(cam, f1, location=(3.6, -12.5, hgt * 0.84))
    F.key(aim, f0, location=(wx + 1.9, 3.0, hgt * 0.77))
    F.key(aim, f1, location=(wx + 3.9, 1.6, hgt * 0.78))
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


def point_hand(arm, side="R", k=1.0):
    """Index finger out, the rest curled."""
    from mathutils import Quaternion
    for pb in arm.pose.bones:
        n = pb.name
        if n.startswith("finger") and n.endswith("." + side) and not n.startswith(("finger1", "finger2")):
            seg = n.split("-")[1][0]
            ang = {"1": 65, "2": 80, "3": 55}.get(seg, 0) * k
            pb.rotation_mode = "QUATERNION"
            pb.rotation_quaternion = Quaternion((1, 0, 0), math.radians(ang)) @ pb.rotation_quaternion
    bpy.context.view_layer.update()


def bone_world(arm, bone, end="head"):
    pb = arm.pose.bones[bone]
    return arm.matrix_world @ (pb.head if end == "head" else pb.tail)


def shot3(f0, f1):
    """Kai on the pavement; a truck rolls past and its smoke rolls over him: he coughs, waves it away."""
    wx = -5.2
    kx, ky = wx + 14, 30
    arm, hgt = place_person("kai", (kx, ky), math.radians(-22),
                            [(F.E + "eyebrows-left-down", 0.22), (F.E + "eyebrows-right-down", 0.22),
                             (F.E + "eye-left-slit", 0.35), (F.E + "eye-right-slit", 0.35),
                             (F.E + "mouth-compression", 0.05)])
    city_street(wx)
    city_world()
    hit = f0 + 38  # smoke reaches his face
    face = Vector((kx, ky, hgt * 0.92))

    def walk_by(a, f):  # stands on the kerb, greets a friend
        alive(a, f, 1.2, 5.0)
        F.turn(a, "head", "Z", 22 * math.sin((f - f0) / 30.0 * 2.2))
        T.hang(a, "L", f / 8.0)
        # waves hello to someone down the street
        w_ = math.sin((f - f0) * 0.42)
        T.hand_to(a, "R", T.at(a, -2.75 - 0.4 * w_, -3.0, hgt * 0.80), (-0.1 - 0.32 * w_, -0.15, 1), (0.1, -1, 0.05), (-0.8, 0.2, -1), 0.3)

    def coughing(a, f):
        cough = max(0.0, math.sin((f - hit) * 0.62)) ** 2
        alive(a, f, 0.8, 5.0)
        F.turn(a, "spine03", "X", 5 + 12 * cough)
        F.turn(a, "neck01", "X", 4 + 9 * cough)
        F.turn(a, "head", "X", 6 * cough)
        F.turn(a, "jaw", "X", 9 * cough)
        w, pb = a.matrix_world, a.pose.bones
        mouth = w @ pb["jaw"].tail
        # right fist in front of the mouth: forearm comes from below, thumb side to the lips
        fd, pd = T.loc(a, (0.75, -0.25, 0.55)), T.loc(a, (0.1, 0.75, -0.55))
        fist = mouth + T.loc(a, (0.05, -0.62, -0.12))
        wr = fist - fd.normalized() * 0.95 - pd.normalized() * 0.25
        T.ik(a, "R", wr, T.loc(a, (-0.6, -0.2, -1)))
        T.orient(a, "R", fd, pd)
        grip(a, "R", 0.95)
        # left palm fans the smoke away in front of the shoulder
        wave = math.sin((f - hit) * 0.55)
        T.hand_to(a, "L", T.at(a, 2.9 + 0.7 * wave, -3.4, hgt * (0.80 + 0.02 * wave)), (0.25 + 0.35 * wave, -0.45, 1),
                  (0.35, -1, -0.3), (0.7, 0.3, -1), 0.25)
    sc = bpy.context.scene
    T.light_view(True)
    for f in range(f0, f1 + 2, 2):
        sc.frame_set(f)
        F.key_pose(arm, f, lambda a, f=f: T.blend(a, lambda b: walk_by(b, f), lambda b: coughing(b, f), (f - hit + 6) / 9.0))
    T.light_view(False)
    # the truck passes behind him on the road, its smoke blows onto the pavement
    root, top_local = truck()
    road_x = wx + 30 + 70 * 0.3
    root.rotation_euler = (0, 0, math.radians(-90))  # cab faces +y
    F.key(root, f0, location=(road_x, -40, 0))
    F.key(root, f1, location=(road_x, 150, 0))
    for fc in F._fcurves(root.animation_data.action):
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
    cam, cd, aim = F.camera(lens=38)

    def stack_at(f):
        sc.frame_set(f)
        return root.matrix_world @ top_local
    # plume trails back and sinks toward the pavement behind him
    smoke_cards(stack_at, f0, f1, cam, n=80, life=60, drift=(-14, 6, 3), r0=2.0, r1=11, opacity=0.9, seed=3)
    # dark puffs reach him only after the truck is beside him; they roll past, the face stays readable
    for k_, off in enumerate(((7, 3.0, 1.0), (6, 2.5, -2.5), (6.5, -2.5, -4.0))):
        smoke_cards(lambda f, off=off: face + Vector(off), hit - 14, f1, cam, n=26, life=36, drift=(-15, 0.5, 4.0),
                    r0=1.2, r1=4.6, opacity=0.8, rgb=(0.05, 0.048, 0.046), seed=4 + k_, prewarm=False)
    F.key(cam, f0, location=(kx - 7, ky - 18, hgt * 0.86))
    F.key(cam, f1, location=(kx - 5, ky - 13.5, hgt * 0.88))
    F.key(aim, f0, location=(kx - 0.5, ky, hgt * 0.76))
    F.key(aim, hit, location=(kx + 0.7, ky, hgt * 0.77))
    F.key(aim, f1, location=(kx + 0.7, ky, hgt * 0.80))
    dof(cd, aim, 0.6)
    lights((kx, ky, hgt * 0.75), 0.4)


# ---------------- workshop ----------------
def workshop(cx=0.0, cy=0.0):
    """Bright engineering workshop: back wall + window, pegboard with tools, shelves, bench."""
    floor = F.mat("concrete", (0.55, 0.57, 0.6), 0.45)
    box("wfloor", (cx, cy + 20, -0.25), (160, 120, 0.5), floor, 0)
    box("backwall", (cx, cy + 30, 40), (160, 1, 80), brick_mat("wbrick", (0.62, 0.3, 0.18), "XZ"), 0)
    box("wainscot", (cx, cy + 29.3, 7), (160, 0.4, 14), paint_mat("wainscot", (0.93, 0.9, 0.82), 0.8), 0)
    box("sidewall", (cx - 60, cy, 40), (1, 120, 80), paint_mat("wall2", (0.95, 0.75, 0.2), 0.85), 0)
    # window with sky light
    glass = emit_mat("windowsky", (0.35, 0.62, 1.0), 0.9)
    box("window", (cx + 30, cy + 29.4, 38), (34, 0.3, 26), glass, 0)
    fr = F.mat("wframe", (0.95, 0.95, 0.95), 0.4)
    for z in (25, 51):
        box("wf", (cx + 30, cy + 29.2, z), (36, 0.8, 1.2), fr, 0.1)
    for x in (13, 30, 47):
        box("wf", (cx + x, cy + 29.2, 38), (1.2, 0.8, 27), fr, 0.1)
    # pegboard + tools
    peg = F.mat("pegboard", (0.75, 0.6, 0.42), 0.7)
    box("pegboard", (cx - 22, cy + 29.3, 34), (30, 0.4, 16), peg, 0.1)
    tool = F.mat("toolred", (0.85, 0.08, 0.05), 0.4)
    steel = F.mat("steel", (0.75, 0.76, 0.78), 0.25, 1.0)
    for i, (dx, dz, w, h, m) in enumerate(((-32, 36, 0.8, 7, steel), (-29, 35, 1.0, 9, tool), (-26, 37, 0.8, 6, steel),
                                           (-22, 35, 2.5, 1.2, tool), (-18, 36, 0.8, 8, steel), (-15, 34, 1.2, 10, tool),
                                           (-11, 36, 0.8, 7, steel))):
        box("tool", (cx + dx + 10, cy + 29.0, dz), (w, 0.6, h), m, 0.15)
    # shelves with colourful boxes
    shelf = F.mat("shelf", (0.2, 0.22, 0.25), 0.5, 0.5)
    cols = [(0.9, 0.2, 0.1), (0.1, 0.4, 0.9), (0.95, 0.7, 0.05), (0.1, 0.6, 0.3)]
    for z in (12, 24, 36):
        box("shelf", (cx - 52, cy + 20, z), (12, 18, 0.6), shelf, 0.05)
        for j in range(3):
            box("bin", (cx - 52, cy + 14 + j * 6, z + 2.2), (8, 5, 3.8), F.mat("bin", cols[(j + z) % 4], 0.5), 0.3)
    # workbench
    wood = F.mat("benchtop", (0.55, 0.33, 0.15), 0.55)
    box("benchtop", (cx, cy + 6, 9.4), (34, 12, 0.9), wood, 0.1)
    for x in (-16, 16):
        for y in (1, 11):
            box("benchleg", (cx + x, cy + y, 4.5), (0.8, 0.8, 9), shelf, 0.05)
    box("vice", (cx - 13, cy + 3, 10.8), (3, 2.5, 2), F.mat("vice", (0.1, 0.35, 0.75), 0.4, 0.5), 0.2)
    lap = F.mat("laptop", (0.6, 0.62, 0.66), 0.3, 0.8)
    box("laptopbase", (cx + 11, cy + 8, 10.0), (6, 4.2, 0.25), lap, 0.05)
    scr = box("laptopscreen", (cx + 11, cy + 10.1, 12.1), (6, 0.2, 4.2), lap, 0.05)
    scr.rotation_euler = (math.radians(-12), 0, 0)
    box("screenglow", (cx + 11, cy + 9.95, 12.1), (5.6, 0.05, 3.8), emit_mat("scr", (0.3, 0.7, 1.0), 1.5), 0).rotation_euler = (math.radians(-12), 0, 0)
    for i in range(6):
        F.cyl("bolt", (cx - 6 + i * 0.9, cy + 4, 10.0), 0.2, 0.5, steel, verts=12)


def exhaust_pipe(name="pipe"):
    """A section of exhaust pipe with a flange and a bend (origin at its middle, axis X)."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    m = F.mat("pipemetal", (0.55, 0.52, 0.5), 0.35, 1.0)
    soot = F.mat("pipesoot", (0.02, 0.02, 0.02), 0.9)
    F.cyl("pipe", (0, 0, 0), 0.3, 5.2, m, (0, math.pi / 2, 0), root, 32)
    F.cyl("flange", (-2.65, 0, 0), 0.58, 0.18, m, (0, math.pi / 2, 0), root, 32)
    F.cyl("mouth", (2.6, 0, 0), 0.25, 0.06, soot, (0, math.pi / 2, 0), root, 32)
    return root


def bulb_fx(loc, f_on, f_end):
    """Idea light bulb pops in (eased, no overshoot) with glowing rays."""
    root = bpy.data.objects.new("bulbfx", None)
    bpy.context.scene.collection.objects.link(root)
    glow = emit_mat("bulbglow", (1.0, 0.85, 0.2), 12.0)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, location=(0, 0, 0.6))
    b = bpy.context.active_object
    b.data.materials.append(glow)
    b.parent = root
    bpy.ops.object.shade_smooth()
    F.cyl("bulbbase", (0, 0, -0.7), 0.5, 0.8, F.mat("bulbbase", (0.7, 0.7, 0.72), 0.3, 1.0), parent=root, verts=24)
    for i in range(8):
        a = i * math.pi / 4
        r = box("ray", (math.cos(a) * 2.0, 0, 0.6 + math.sin(a) * 2.0), (0.9, 0.12, 0.25), glow, 0.05, root)
        r.rotation_euler = (0, -a, 0)
    root.location = loc
    for f, sc_ in ((f0_ := f_on - 1, 0.001), (f_on, 0.001), (f_on + 8, 1.0), (f_end, 1.0)):
        root.scale = (sc_, sc_, sc_)
        root.keyframe_insert("scale", frame=f)
    return root


def shot4(f0, f1):
    """Workshop in India: Arjun turns an exhaust pipe in his hands while Priya talks; the idea hits him."""
    E1 = [(F.E + "eyebrows-left-down", 0.35), (F.E + "eyebrows-right-down", 0.35), (F.E + "mouth-compression", 0.25)]  # thinking
    E1b = [(F.E + "mouth-corner-puller", 0.95), (F.E + "eyebrows-left-up", 0.6), (F.E + "eyebrows-right-up", 0.6)]  # eureka
    E2 = [(F.E + "mouth-corner-puller", 0.75), (F.E + "eyebrows-left-up", 0.35), (F.E + "eyebrows-right-up", 0.35)]
    for n_, e_ in (("arjun", E1), ("arjun", E1b), ("priya", E2)):
        person_blend(n_, e_)  # build all before anything is in the scene (building wipes it)
    workshop()
    idea = f0 + 100
    arjs = [place_person("arjun", (-3.6, 0), math.radians(18), E1), place_person("arjun", (-3.6, 0), math.radians(18), E1b)]
    h1 = arjs[0][1]
    keyvis(arjs[0][0], [(f0, True), (idea, False)])
    keyvis(arjs[1][0], [(f0, False), (idea, True)])
    pri, h2 = place_person("priya", (3.5, 0.4), math.radians(-25), E2)
    pipe = exhaust_pipe()
    sc = bpy.context.scene
    held = T.Held(pipe, arjs[0][0], "L", axis="X")
    rigs = [a for a, _ in arjs]

    def pipe_line(a, f):
        k = (f - f0) / 30.0
        d = T.loc(a, (1, 0.10 * math.sin(k * 1.7), 0.18 + 0.22 * math.sin(k * 1.3)))
        return T.at(a, 0.1 + 0.15 * math.sin(k * 1.1), -3.0, h1 * (0.635 + 0.012 * math.sin(k * 2.1))), d.normalized()

    def left_hold(a, f):
        c, d = pipe_line(a, f)
        T.hold_cylinder(a, "L", c + d * 1.15, d, 0.3, T.loc(a, (0, -0.35, -1)), T.loc(a, (-0.1, -1, 0.35)), T.loc(a, (0.6, 0.3, -1)))
        held.put(f, c, d)

    def studies(a, f):  # both hands round the pipe, he turns it and frowns at it
        k = (f - f0) / 30.0
        alive(a, f, 0.8, 1.0)
        F.turn(a, "neck01", "X", 7)
        F.turn(a, "head", "X", 15 + 3 * math.sin(k * 2.4))
        left_hold(a, f)
        c, d = pipe_line(a, f)
        T.hold_cylinder(a, "R", c - d * 1.15, d, 0.3, T.loc(a, (0, -0.35, -1)), T.loc(a, (0.1, -1, 0.35)), T.loc(a, (-0.6, 0.3, -1)))

    def eureka(a, f):  # keeps the pipe in the left hand, right index finger shoots up
        k = (f - idea) / 30.0
        alive(a, f, 1.0, 1.0)
        F.turn(a, "head", "Z", 24)
        F.turn(a, "head", "X", -4 + 4 * math.sin(k * 7))
        talk(a, f, 1.0, 3.0)
        left_hold(a, f)
        T.ik(a, "R", T.at(a, -2.1, -2.7, h1 * (0.80 + 0.012 * math.sin(k * 9))), T.loc(a, (-0.5, 0.2, -1)))
        T.orient(a, "R", T.loc(a, (0.05, -0.12, 1)), T.loc(a, (0.45, -1, 0)))
        point_hand(a, "R")

    def explains(a, f):  # talks with the hand, palm up, looks from the pipe to him
        k = (f - f0) / 30.0
        alive(a, f, 1.1, 4.0)
        talk(a, f, 1.0, 0.0)
        F.turn(a, "head", "Z", -24 + 9 * math.sin(k * 1.4))
        F.turn(a, "head", "X", 6 + 4 * math.sin(k * 2.9))
        T.hang(a, "L", f / 9.0)
        g, v = math.sin(k * 3.1), math.sin(k * 4.3)
        T.hand_to(a, "R", T.at(a, -1.9 + 0.5 * g, -2.7, h2 * (0.66 + 0.02 * v)), (-0.25 + 0.3 * g, -1, 0.35),
                  (0.35, -0.35, 1), (-0.5, 0.3, -1), 0.45)

    def claps(a, f):  # laughs and claps
        k = (f - idea) / 30.0
        alive(a, f, 1.1, 4.0)
        F.turn(a, "head", "Z", -26)
        F.turn(a, "head", "X", -5 + 4 * math.sin(k * 8))
        talk(a, f, 0.9, 1.5)
        gap = 0.19 + 0.55 * (0.5 - 0.5 * math.cos(k * 2 * math.pi * 2.6))
        for sd, sx in (("R", -1), ("L", 1)):
            T.hand_to(a, sd, T.at(a, sx * gap, -2.7, h2 * 0.68), (0, -0.75, 0.75), (-sx, 0, 0), (sx * 0.8, 0.3, -1), 0.15)

    T.light_view(True)
    for f in range(f0, f1 + 2, 2):
        sc.frame_set(f)
        for a_ in reversed(rigs):  # rig 0 last: it owns the pipe
            F.key_pose(a_, f, lambda a, f=f: T.blend(a, lambda b: studies(b, f), lambda b: eureka(b, f), (f - idea + 4) / 9.0))
        F.key_pose(pri, f, lambda a, f=f: T.blend(a, lambda b: explains(b, f), lambda b: claps(b, f), (f - idea - 4) / 9.0))
        # after a blend the grip is re-read from the final pose
        c, d = pipe_line(rigs[0], f)
        held.put(f, c, d)
    held.finish(f0, f1)
    bulb_fx((-2.0, 1.0, h1 * 1.18), idea + 2, f1)
    city_world()  # sky through the window, sun light
    cam, cd, aim = F.camera(lens=32)
    F.key(cam, f0, location=(2.5, -25, h1 * 0.84))
    F.key(cam, idea, location=(1.2, -20.5, h1 * 0.84))
    F.key(cam, f1, location=(0.8, -20, h1 * 0.88))
    F.key(aim, f0, location=(-0.2, 0, h1 * 0.72))
    F.key(aim, idea, location=(-0.7, 0, h1 * 0.78))
    F.key(aim, f1, location=(-0.9, 0, h1 * 0.86))
    dof(cd, aim, 0.9)
    lights((0, 0, h1 * 0.7), 0.55)


# ---------------- the device and the ink ----------------
def keyvis(o, pairs):
    for f, v in pairs:
        for x in [o] + list(o.children_recursive):
            x.hide_render = not v
            x.keyframe_insert("hide_render", frame=f)


def device(clear_shell=False):
    """Soot catcher that clips onto an exhaust pipe (origin at its bottom centre, axis Z)."""
    root = bpy.data.objects.new("device", None)
    bpy.context.scene.collection.objects.link(root)
    if clear_shell:
        shell = bpy.data.materials.new("shellglass")
        shell.use_nodes = True
        b = shell.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (0.6, 0.8, 1.0, 1)
        b.inputs["Transmission Weight"].default_value = 1.0
        b.inputs["Roughness"].default_value = 0.05
        b.inputs["Alpha"].default_value = 0.35
    else:
        shell = paint_mat("devicebody", (0.05, 0.12, 0.35), 0.35)
    metal = F.mat("devmetal", (0.8, 0.8, 0.82), 0.2, 1.0)
    band = paint_mat("devband", (1.0, 0.45, 0.02), 0.4)
    F.cyl("dev_body", (0, 0, 3.4), 1.6, 5.2, shell, parent=root, verts=48)
    F.cyl("dev_band", (0, 0, 2.2), 1.63, 0.6, band, parent=root, verts=48)
    F.cyl("dev_top", (0, 0, 6.1), 1.65, 0.3, metal, parent=root, verts=48)
    for i in range(4):
        F.cyl("dev_grill", (0, 0, 6.3 + i * 0.001), 1.4 - i * 0.32, 0.08, metal, parent=root, verts=48)
    F.cyl("dev_neck", (0, 0, 0.5), 1.05, 1.0, metal, parent=root, verts=48)
    if not clear_shell:
        slot = F.mat("devslot", (0.01, 0.01, 0.012), 0.6)
        for i in range(16):
            a = i * math.pi / 8
            box("dev_slot", (1.6 * math.cos(a), 1.6 * math.sin(a), 5.15), (0.1, 0.22, 1.0), slot, 0.03, root).rotation_euler = (0, 0, a)
    for sg in (-1, 1):  # clamp jaws
        j = box("dev_jaw", (sg * 1.15, 0, 0.35), (0.3, 1.6, 0.7), metal, 0.05, root)
        j.name = "dev_jaw_%s" % ("L" if sg < 0 else "R")
    led_r = F.cyl("dev_led_r", (0, -1.62, 4.6), 0.14, 0.1, emit_mat("ledred", (1, 0.05, 0.02), 6), (math.pi / 2, 0, 0), root, 16)
    led_g = F.cyl("dev_led_g", (0, -1.63, 4.6), 0.14, 0.1, emit_mat("ledgreen", (0.1, 1, 0.2), 8), (math.pi / 2, 0, 0), root, 16)
    return root, led_r, led_g


def parked_truck_stack():
    """Truck parked on the street; returns (root, stack top world pos)."""
    wx = -5.2
    city_street(wx)
    root, top_local = truck()
    root.rotation_euler = (0, 0, math.radians(90))
    root.location = (wx + 30 + 70 * 0.3, 70, 0)
    bpy.context.view_layer.update()
    return root, root.matrix_world @ top_local


def shot5(f0, f1):
    """Close on the exhaust stack: the device comes down, clamps on, LED goes green, black smoke stops."""
    root, top = parked_truck_stack()
    city_world()
    cam, cd, aim = F.camera(lens=55)
    land = f0 + 62
    dev, led_r, led_g = device()
    F.key(dev, f0, location=top + Vector((0, 0, 14)), rotation_euler=(0, 0, 0))
    F.key(dev, land - 10, location=top + Vector((0, 0, 2.2)), rotation_euler=(0, 0, math.radians(90)))
    F.key(dev, land, location=top + Vector((0, 0, -0.9)), rotation_euler=(0, 0, math.radians(120)))
    F.key(dev, f1, location=top + Vector((0, 0, -0.9)), rotation_euler=(0, 0, math.radians(120)))
    for j in dev.children:
        if j.name.startswith("dev_jaw"):
            sg = -1 if j.name.endswith("L") else 1
            F.key(j, land + 2, location=(sg * 1.6, 0, 0.35))
            F.key(j, land + 8, location=(sg * 1.0, 0, 0.35))
    keyvis(led_r, [(f0, True), (land + 12, False)])
    keyvis(led_g, [(f0, False), (land + 12, True)])
    # black smoke until the device lands, then only faint clean wisps from its top
    smoke_cards(lambda f: top + Vector((0, 0, 0.5)), f0, land, cam, n=110, life=40, drift=(9, 4, 24),
                r0=1.5, r1=8, opacity=1.0, rgb=(0.02, 0.02, 0.02), seed=11)
    F.cyl("stackhole", top + Vector((0, 0, 0.06)), 0.62, 0.12, F.mat("sootyhole", (0.004, 0.004, 0.004), 0.95), verts=32)
    smoke_cards(lambda f: top + Vector((0, 0, 6.6)), land + 14, f1, cam, n=24, life=30, drift=(8, 2, 14),
                r0=1.0, r1=5, opacity=0.18, rgb=(0.8, 0.82, 0.85), seed=12)
    F.key(cam, f0, location=top + Vector((16, -18, 6)))
    F.key(cam, f1, location=top + Vector((12, -14, 3)))
    F.key(aim, f0, location=top + Vector((0, 0, 5)))
    F.key(aim, land, location=top + Vector((0, 0, 2)))
    F.key(aim, f1, location=top + Vector((0, 0, 2.5)))
    dof(cd, aim, 1.4)
    lights(top, 0.4)


def shot6(f0, f1):
    """Cut-away: soot streams up into the device and sticks to charged plates; clean air leaves the top."""
    import random
    rnd = random.Random(6)
    root, top = parked_truck_stack()
    city_world()
    cam, cd, aim = F.camera(lens=60)
    dev, led_r, led_g = device(clear_shell=True)
    dev.location = top + Vector((0, 0, -0.9))
    keyvis(led_r, [(f0, False)])
    for o in dev.children:
        if o.name.startswith("dev_band"):
            o.hide_render = True
    base = top + Vector((0, 0, -0.9))
    plate = F.mat("plate", (0.75, 0.76, 0.8), 0.25, 1.0)
    arcs = emit_mat("arc", (0.35, 0.75, 1.0), 10.0)
    plates = []
    for i in range(4):
        a = i * math.pi / 2 + math.pi / 4
        p = box("plate", base + Vector((math.cos(a) * 0.95, math.sin(a) * 0.95, 3.5)), (0.06, 0.9, 4.2), plate, 0.02)
        p.rotation_euler = (0, 0, a)
        plates.append((p, a))
        for k in range(5):  # flickering arcs along each plate edge
            e = box("arc", base + Vector((math.cos(a) * 0.82, math.sin(a) * 0.82, 1.8 + k * 0.8)), (0.03, 0.5, 0.04), arcs, 0)
            e.rotation_euler = (rnd.random(), 0, a + rnd.random() - 0.5)
            on = [(f, rnd.random() < 0.45) for f in range(f0, f1 + 1, 2)]
            keyvis(e, on)
    # soot particles: rise from the stack, drift to the nearest plate, stick
    soot = F.mat("sootgrain", (0.01, 0.01, 0.01), 0.9)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.045)
    proto = bpy.context.active_object
    proto.data.materials.append(soot)
    for i in range(700):
        o = proto.copy()
        bpy.context.scene.collection.objects.link(o)
        b = f0 + int(rnd.random() * (f1 - f0 - 12))
        p0 = base + Vector(((rnd.random() - 0.5) * 0.8, (rnd.random() - 0.5) * 0.8, -3.0))
        a = plates[i % 4][1]
        p1 = base + Vector((math.cos(a) * 0.88 + (rnd.random() - 0.5) * 0.2, math.sin(a) * 0.88 + (rnd.random() - 0.5) * 0.2,
                            1.5 + rnd.random() * 3.8))
        o.location = p0
        o.keyframe_insert("location", frame=b)
        o.location = p1
        o.keyframe_insert("location", frame=b + 12)
        keyvis(o, [(f0, False), (b, True)])
    bpy.data.objects.remove(proto)
    smoke_cards(lambda f: base + Vector((0, 0, 6.9)), f0, f1, cam, n=30, life=30, drift=(7, 2, 12),
                r0=0.8, r1=4, opacity=0.15, rgb=(0.85, 0.88, 0.9), seed=13)
    F.key(cam, f0, location=base + Vector((7, -10, 4.5)))
    F.key(cam, f1, location=base + Vector((5.5, -8, 3.5)))
    F.key(aim, f0, location=base + Vector((0, 0, 3.4)))
    F.key(aim, f1, location=base + Vector((0, 0, 3.2)))
    dof(cd, aim, 2.0)
    lights(base, 0.3)


def lab_bench():
    """Close bench set for the ink: steel top, tiled wall behind."""
    box("labtop", (0, 4, -0.3), (60, 40, 0.6), F.mat("labsteel", (0.7, 0.72, 0.75), 0.3, 0.9), 0.05)
    wall = bpy.data.materials.new("tiles")
    wall.use_nodes = True
    n, l = wall.node_tree.nodes, wall.node_tree.links
    b = n["Principled BSDF"]
    br = n.new("ShaderNodeTexBrick")
    br.inputs["Scale"].default_value = 0.3
    br.inputs["Mortar Size"].default_value = 0.02
    br.inputs["Brick Width"].default_value = 1.0
    br.inputs["Row Height"].default_value = 1.0
    br.offset = 0
    br.inputs["Color1"].default_value = (0.05, 0.5, 0.55, 1)
    br.inputs["Color2"].default_value = (0.06, 0.55, 0.6, 1)
    br.inputs["Mortar"].default_value = (0.9, 0.9, 0.88, 1)
    tc = n.new("ShaderNodeTexCoord")
    xyz = n.new("ShaderNodeSeparateXYZ")
    l.new(tc.outputs["Object"], xyz.inputs[0])
    c = n.new("ShaderNodeCombineXYZ")
    l.new(xyz.outputs["X"], c.inputs["X"])
    l.new(xyz.outputs["Z"], c.inputs["Y"])
    l.new(c.outputs[0], br.inputs["Vector"])
    l.new(br.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.25
    box("labwall", (0, 18, 15), (60, 1, 32), wall, 0)
    city_world()


def ink_liquid_mat():
    m, n, l, b = nodes_mat("inkliquid")
    b.inputs["Base Color"].default_value = (0.005, 0.005, 0.007, 1)
    b.inputs["Roughness"].default_value = 0.04
    b.inputs["Coat Weight"].default_value = 1.0
    return m


def mixing_mat(f0, f1):
    """Clear water that soot turns black: a ragged stain grows from the pour point and swirls with the mixer."""
    m = bpy.data.materials.new("mixing")
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.16

    def math_(op, a, c=None):
        k = n.new("ShaderNodeMath")
        k.operation = op
        for j, v in enumerate((a, c)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                k.inputs[j].default_value = v
            else:
                l.new(v, k.inputs[j])
        return k.outputs[0]

    def value(keys):
        k = n.new("ShaderNodeValue")
        for f, v in keys:
            k.outputs[0].default_value = v
            k.outputs[0].keyframe_insert("default_value", frame=f)
        return k.outputs[0]
    tc = n.new("ShaderNodeTexCoord")
    ln = n.new("ShaderNodeVectorMath")
    ln.operation = "LENGTH"
    l.new(tc.outputs["Object"], ln.inputs[0])
    r = ln.outputs["Value"]
    spin = value(((f0, 0.0), (f0 + 66, 0.3), (f1, 7.0)))
    rot = n.new("ShaderNodeVectorRotate")
    rot.rotation_type = "Z_AXIS"
    l.new(tc.outputs["Object"], rot.inputs["Vector"])
    l.new(math_("MULTIPLY", spin, math_("SUBTRACT", 1.25, math_("MULTIPLY", r, 0.25))), rot.inputs["Angle"])
    ns = n.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 0.8
    ns.inputs["Detail"].default_value = 5
    ns.inputs["Distortion"].default_value = 1.2
    l.new(rot.outputs[0], ns.inputs["Vector"])
    front = value(((f0 + 14, -0.8), (f0 + 58, 3.0), (f0 + 74, 4.2), (f0 + 104, 8.0)))
    edge = math_("SUBTRACT", math_("ADD", front, math_("MULTIPLY", math_("SUBTRACT", ns.outputs[0], 0.5), 5.0)), r)
    fac = n.new("ShaderNodeMapRange")
    fac.interpolation_type = "SMOOTHSTEP"
    l.new(edge, fac.inputs["Value"])
    fac.inputs["From Max"].default_value = 1.6
    mix = n.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    l.new(fac.outputs[0], mix.inputs["Factor"])
    c = [q for q in mix.inputs if q.type == "RGBA"]
    c[0].default_value = (0.42, 0.72, 0.82, 1)
    c[1].default_value = (0.004, 0.004, 0.006, 1)
    l.new([q for q in mix.outputs if q.type == "RGBA"][0], b.inputs["Base Color"])
    # ripples: rings from the falling soot, then the whirl
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.25
    l.new(ns.outputs[0], bump.inputs["Height"])
    l.new(bump.outputs[0], b.inputs["Normal"])
    return m


def shot7(f0, f1):
    """Black powder pours into a vat of clear water; the stain spreads, the mixer swirls it into ink."""
    import random
    rnd = random.Random(7)
    lab_bench()
    steel = F.mat("vat", (0.62, 0.64, 0.68), 0.38, 1.0)
    # vat: open tube (no caps) with wall thickness + floor, so the ink inside is seen from above
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=4.2, depth=6.4, location=(0, 4, 3.2), end_fill_type="NOTHING")
    vat = bpy.context.active_object
    vat.data.materials.append(steel)
    sol = vat.modifiers.new("sol", "SOLIDIFY")
    sol.thickness = 0.22
    bpy.ops.object.shade_smooth()
    F.cyl("vatfloor", (0, 4, 0.15), 4.1, 0.3, F.mat("vatin", (0.3, 0.3, 0.32), 0.45, 1.0), verts=64)
    F.cyl("ink", (0, 4, 4.6), 3.98, 0.2, mixing_mat(f0, f1), verts=64)
    # cartridge tilted, pouring
    cart = bpy.data.objects.new("cart", None)
    bpy.context.scene.collection.objects.link(cart)
    F.cyl("cartbody", (0, 0, 0), 1.3, 5, paint_mat("cartpaint", (0.05, 0.12, 0.35), 0.35), parent=cart, verts=40)
    F.cyl("cartband", (0, 0, 0.8), 1.33, 0.6, paint_mat("cartband", (1.0, 0.45, 0.02), 0.4), parent=cart, verts=40)
    F.key(cart, f0, location=(-6, 4, 14), rotation_euler=(0, math.radians(30), 0))
    F.key(cart, f0 + 10, location=(-3.2, 4, 11.5), rotation_euler=(0, math.radians(118), 0))
    F.key(cart, f0 + 58, location=(-3.2, 4, 11.5), rotation_euler=(0, math.radians(125), 0))
    F.key(cart, f0 + 72, location=(-8, 4, 15), rotation_euler=(0, math.radians(40), 0))
    # powder stream: many falling grains
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.065)
    proto = bpy.context.active_object
    proto.data.materials.append(F.mat("grain", (0.008, 0.008, 0.008), 1.0))
    for i in range(1300):
        o = proto.copy()
        bpy.context.scene.collection.objects.link(o)
        b = f0 + 10 + int(rnd.random() * 46)
        p0 = Vector((-1.2 + (rnd.random() - 0.5) * 0.5, 4 + (rnd.random() - 0.5) * 0.5, 9.8))
        p1 = Vector(((rnd.random() - 0.5) * 2.0, 4 + (rnd.random() - 0.5) * 2.0, 4.65))
        o.location = p0
        o.keyframe_insert("location", frame=b)
        o.location = p1
        o.keyframe_insert("location", frame=b + 9)
        keyvis(o, [(f0, False), (b, True), (b + 10, False)])
    bpy.data.objects.remove(proto)
    # mixer paddle spins in once the ink rises; glossy swirl
    mix = bpy.data.objects.new("mixer", None)
    bpy.context.scene.collection.objects.link(mix)
    shaft = F.mat("shaft", (0.85, 0.85, 0.88), 0.15, 1.0)
    F.cyl("shaft", (0, 0, 5), 0.2, 10, shaft, parent=mix, verts=16)
    for a in (0, math.pi / 2):
        box("blade", (0, 0, 0.6), (3.0, 0.15, 0.9), shaft, 0.05, mix).rotation_euler = (0.4, 0, a)
    F.key(mix, f0, location=(0.6, 4, 22), rotation_euler=(0, 0, 0))
    F.key(mix, f0 + 60, location=(0.6, 4, 22), rotation_euler=(0, 0, 0))
    F.key(mix, f0 + 72, location=(0.6, 4, 2.0), rotation_euler=(0, 0, math.radians(200)))
    F.key(mix, f1, location=(0.6, 4, 2.0), rotation_euler=(0, 0, math.radians(200 + 14 * (f1 - f0 - 72))))
    cam, cd, aim = F.camera(lens=40)
    F.key(cam, f0, location=(3, -11, 21))
    F.key(cam, f1, location=(2, -8, 19))
    F.key(aim, f0, location=(-1, 4, 5))
    F.key(aim, f1, location=(0, 4, 3))
    dof(cd, aim, 2.2)
    lights((0, 4, 5), 0.35)


def stopwatch(loc, f_start, f_end, minutes=45):
    """Stopwatch: hand sweeps `minutes` (60 = full turn) with a growing orange sector."""
    root = bpy.data.objects.new("watch", None)
    bpy.context.scene.collection.objects.link(root)
    root.location = loc
    root.rotation_euler = (math.radians(90), 0, 0)
    F.cyl("w_case", (0, 0, 0), 3.0, 0.8, paint_mat("wcase", (0.9, 0.12, 0.08), 0.3), parent=root, verts=64)
    F.cyl("w_face", (0, 0, 0.42), 2.7, 0.05, F.mat("wface", (0.97, 0.97, 0.95), 0.4), parent=root, verts=64)
    F.cyl("w_crown", (0, 3.3, 0), 0.4, 0.7, F.mat("wcrown", (0.8, 0.8, 0.82), 0.2, 1.0), (math.pi / 2, 0, 0), root, 16)
    for i in range(12):
        a = i * math.pi / 6
        box("tick", (math.sin(a) * 2.35, math.cos(a) * 2.35, 0.46), (0.12, 0.4 if i % 3 else 0.6, 0.02),
            F.mat("tickm", (0.1, 0.1, 0.12), 0.5), 0, root).rotation_euler = (0, 0, -a)
    # growing sector: a disc with a screw (spin) of `minutes`
    bpy.ops.mesh.primitive_circle_add(vertices=3, radius=0.001, location=(0, 0, 0))
    sec = bpy.context.active_object
    me = bpy.data.meshes.new("sector")
    sec.data = me
    sec.name = "sector"
    sec.parent = root
    sec.location = (0, 0, 0.45)
    sec.data.materials.append(emit_mat("sectorm", (1.0, 0.45, 0.02), 1.5))
    N = 90
    sc = bpy.context.scene

    def sector_mesh(frac):
        verts = [(0, 0, 0)] + [(math.sin(2 * math.pi * frac * k / N) * 2.5, math.cos(2 * math.pi * frac * k / N) * 2.5, 0)
                               for k in range(N + 1)]
        faces = [(0, k + 1, k + 2) for k in range(N)]
        return verts, faces
    hand = box("hand", (0, 1.1, 0.5), (0.14, 2.3, 0.05), F.mat("handm", (0.05, 0.05, 0.06), 0.4), 0.02, root)
    pivot = bpy.data.objects.new("pivot", None)
    sc.collection.objects.link(pivot)
    pivot.parent = root
    pivot.location = (0, 0, 0)
    hand.parent = pivot
    hand.location = (0, 1.1, 0.5)
    F.key(pivot, f_start, rotation_euler=(0, 0, 0))
    F.key(pivot, f_end, rotation_euler=(0, 0, -2 * math.pi * minutes / 60))
    # sector frames as shape keys would be heavy; rebuild via frame handler at render time
    sec["f_start"], sec["f_end"], sec["frac"] = f_start, f_end, minutes / 60
    v, fcs = sector_mesh(0.0001)
    me.from_pydata(v, [], fcs)

    def upd(scene, depsgraph=None):
        t = min(1.0, max(0.0, (scene.frame_current - f_start) / max(1, f_end - f_start)))
        frac = max(0.0001, t * minutes / 60)
        vv, ff = sector_mesh(frac)
        m2 = bpy.data.meshes.new("sector")
        m2.from_pydata(vv, [], ff)
        m2.materials.append(sec.data.materials[0])
        old = sec.data
        sec.data = m2
        bpy.data.meshes.remove(old)
    bpy.app.handlers.frame_change_pre.append(upd)
    return root


def shot8(f0, f1):
    """Ink flows from a nozzle into a row of markers; a stopwatch runs to 45 minutes."""
    lab_bench()
    rack = F.mat("rack", (0.1, 0.35, 0.8), 0.4)
    box("rack", (0, 4, 0.6), (13.5, 4, 1.2), rack, 0.2)
    clear = bpy.data.materials.new("barrel")
    clear.use_nodes = True
    b = clear.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.95, 0.95, 0.95, 1)
    b.inputs["Transmission Weight"].default_value = 1.0
    b.inputs["Roughness"].default_value = 0.0
    b.inputs["IOR"].default_value = 1.06  # thin plastic tube, not a solid glass rod
    ink = ink_liquid_mat()
    red = F.mat("mstripe", (0.75, 0.08, 0.06), 0.45)
    fills = []
    for i in range(5):
        x = -4.8 + i * 2.4
        F.cyl("barrel", (x, 4, 4.6), 0.75, 7, clear, verts=40)
        F.cyl("bstripe", (x, 4, 6.3), 0.77, 0.9, red, verts=40)
        lvl = F.cyl("level", (x, 4, 1.25), 0.68, 0.1, ink, verts=40)
        fills.append(lvl)
    nozzle = bpy.data.objects.new("nozzle", None)
    bpy.context.scene.collection.objects.link(nozzle)
    steel = F.mat("noz", (0.82, 0.82, 0.85), 0.15, 1.0)
    F.cyl("nozbody", (0, 0, 3), 0.6, 4, steel, parent=nozzle, verts=24)
    F.cyl("noztip", (0, 0, 0.7), 0.2, 0.8, steel, parent=nozzle, verts=16)
    stream = F.cyl("stream", (0, 0, -2.5), 0.08, 5.0, ink, parent=nozzle, verts=12)
    seg = (f1 - f0 - 10) / 5.0
    for i, lvl in enumerate(fills):
        a = f0 + 6 + i * seg
        x = -4.8 + i * 2.4
        F.key(nozzle, int(a), location=(x, 4, 10.8))
        F.key(nozzle, int(a + seg - 3), location=(x, 4, 10.8))
        F.key(lvl, int(a + 2), scale=(1, 1, 1), location=(x, 4, 1.25))
        F.key(lvl, int(a + seg - 4), scale=(1, 1, 60), location=(x, 4, 1.25 + 2.95))
    keyvis(stream, [(f0, False)] + [(int(f0 + 6 + i * seg + 2), True) for i in range(5)] +
           [(int(f0 + 6 + (i + 1) * seg - 4), False) for i in range(5)])
    stopwatch(Vector((0, 2, 18.6)), f0 + 20, f1 - 6, 45).scale = (0.8, 0.8, 0.8)
    cam, cd, aim = F.camera(lens=36)
    F.key(cam, f0, location=(-1.5, -24, 12))
    F.key(cam, f1, location=(0.5, -21, 11.5))
    F.key(aim, f0, location=(-0.5, 3, 10.3))
    F.key(aim, f1, location=(0, 3, 10.9))
    dof(cd, aim, 2.2)
    lights((0, 4, 5), 0.35)


def draw_strokes(arm, h, polylines, wall_x, d0, d1, depth=0.17, seed=0.0, f_end=None):
    """Person draws `polylines` [(y, z), ...] on the wall plane x=wall_x (facing +x) from d0 to d1.
    Strokes grow under the pen; the arm follows; the body keeps moving."""
    m = ink_mat()
    strokes = [stroke([(wall_x, y, z) for y, z in L], m, depth, flat_x=wall_x + 0.02) for L in polylines]
    lens = [max(1e-3, sum((Vector(L[i + 1]) - Vector(L[i])).length for i in range(len(L) - 1))) for L in polylines]
    hop = 1.0
    total = sum(lens) + hop * (len(polylines) - 1)
    sc = bpy.context.scene
    f_end = f_end or d1 + 20

    def pen_at(dist):
        prog, rem, pos = [], dist, Vector(polylines[0][0])
        for L, ln in zip(polylines, lens):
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
                    pos = a_ + (b_ - a_) * ((t - acc) / max(sl, 1e-4))
                    break
                acc += sl
            else:
                pos = Vector(L[-1])
            rem -= ln + hop
        return pos, prog

    held, miss = T.Held(marker_obj(), arm, "R"), []
    T.light_view(True)
    for f in range(d0 - 2, f_end + 1):
        dist = total * min(1.0, max(0.0, (f - d0) / (d1 - d0)))
        pos, prog = pen_at(dist)
        for o, p_ in zip(strokes, prog):
            o.data.bevel_factor_end = p_
            o.data.keyframe_insert("bevel_factor_end", frame=f)
        sc.frame_set(f)
        if f <= d1:
            tip = Vector((wall_x + 0.05, pos.x, pos.y))
            F.key_pose(arm, f, lambda a, f=f, tip=tip: miss.append(T.draw_pose(a, f, tip, held, lambda b: alive(b, f, 0.8, seed))))
        elif f >= d1 + 14 and (f - d1) % 2 == 0:  # turned round: shows the marker, laughing and chatting
            def body(b, f=f):
                alive(b, f, 1.2, seed)
                talk(b, f, 0.9, seed)
            F.key_pose(arm, f, lambda a, f=f: T.show_pose(a, f, h, held, z=0.755 + 0.015 * math.sin(f / 5.0 + seed), body=body))
    print("draw pen miss max %.4f" % max(miss))
    held.finish(d0 - 2, f_end)
    return strokes


def mural_wall(wx, y0, y1, h=34):
    """Cream wall with a colourful painted mural already on it (flat discs and bands)."""
    plaster = paint_mat("plaster", (0.93, 0.88, 0.78), 0.85)
    box("muralwall", (wx - 1.5, (y0 + y1) / 2, h / 2), (3, y1 - y0, h), plaster, 0.05)
    shapes = [((-62 + 6, 22), 5.5, (1.0, 0.75, 0.05)), ((-62 + 20, 8), 7.0, (0.05, 0.5, 0.95)),
              ((-62 + 33, 25), 4.5, (0.95, 0.2, 0.5)), ((-62 + 44, 12), 6.0, (0.1, 0.75, 0.4)),
              ((-62 + 14, 28), 3.5, (0.6, 0.25, 0.9))]
    for (y, z), r, c in shapes:
        d = F.cyl("paint", (wx + 0.03, y, z), r, 0.04, paint_mat("mur", c, 0.7), (0, math.pi / 2, 0), verts=48)
        bpy.ops.object.shade_flat()  # flat painted disc, not a bulging ball
    box("band", (wx + 0.03, (y0 + y1) / 2, 2.5), (0.04, y1 - y0, 1.6), paint_mat("muralband", (0.05, 0.55, 0.6), 0.7), 0)


def shot9(f0, f1):
    """Kai, Mia and Leo draw a big mural with the smoke ink."""
    EK = [(F.E + "mouth-corner-puller", 0.7), (F.E + "eye-left-slit", 0.15), (F.E + "eye-right-slit", 0.15)]
    EM = [(F.E + "mouth-corner-puller", 0.8), (F.E + "eyebrows-left-up", 0.3), (F.E + "eyebrows-right-up", 0.3)]
    EL = [(F.E + "mouth-corner-puller", 0.65)]
    for n_, e_ in (("kai", EK), ("mia", EM), ("leo", EL)):
        person_blend(n_, e_)
    wx = -5.2
    city_street(wx, near_y=-120)
    city_world()
    mural_wall(wx, -95, 34)
    yaw = math.radians(-90)
    kai, hk = place_person("kai", (wx + 4.5, -36), yaw, EK)
    mia, hm = place_person("mia", (wx + 4.3, -26), yaw, EM)
    leo, hl = place_person("leo", (wx + 4.5, -46), yaw, EL)
    # what they draw (y, z) on the wall - everything inside the real reach of the right arm
    top = [(-32.6 + 2.0 * math.cos(t / 40 * math.pi), 14.2 + 2.6 * math.sin(t / 40 * math.pi) * (0.8 + 0.35 * abs(math.sin(t / 40 * math.pi * 3.5))))
           for t in range(41)]
    cloud = [top + [(-34.6, 14.2), (-30.6, 14.2)]]
    sy, sz = -24.0, 13.4
    sun = [[(sy + 0.9 * math.cos(t / 16 * 2 * math.pi), sz + 0.9 * math.sin(t / 16 * 2 * math.pi)) for t in range(17)]] + \
          [[(sy + 1.25 * math.cos(a), sz + 1.25 * math.sin(a)), (sy + 1.7 * math.cos(a), sz + 1.7 * math.sin(a))]
           for a in [i * math.pi / 4 for i in range(8)]]
    air = [[(-44.9, 12.4), (-44.2, 15.6), (-43.5, 12.4)], [(-44.6, 13.6), (-43.8, 13.6)],    # A (camera sees +y to the right)
           [(-42.8, 15.6), (-42.8, 12.4)],                                                    # I
           [(-42.1, 12.4), (-42.1, 15.6), (-41.1, 14.9), (-42.1, 14.2), (-41.1, 12.4)]]       # R
    d0, d1 = f0 + 2, f0 + 86
    for k_, (rig, yaw1) in enumerate(((leo, -235), (kai, -241), (mia, -247))):  # done: they turn round to us, grinning
        F.key(rig, d1 + 2 + k_, rotation_euler=(0, 0, yaw))
        F.key(rig, d1 + 16, rotation_euler=(0, 0, math.radians(yaw1)))
    draw_strokes(kai, hk, cloud, wx + 0.05, d0, d1, seed=1.0, f_end=f1 + 1)
    draw_strokes(mia, hm, sun, wx + 0.05, d0, d1, seed=2.5, f_end=f1 + 1)
    draw_strokes(leo, hl, air, wx + 0.05, d0, d1, seed=4.0, f_end=f1 + 1)
    # the big picture grows above them in the same ink: skyline, birds, a tree of smoke turning into leaves
    ink = ink_mat()
    sky = [(-58, 19.6), (-54, 19.6), (-54, 25), (-51.5, 25), (-51.5, 21.6), (-49, 21.6), (-49, 28), (-47.6, 30), (-46.2, 28),
           (-46.2, 22.4), (-43.5, 22.4), (-43.5, 26), (-40, 26), (-40, 20.8), (-37.6, 20.8), (-37.6, 24), (-34.2, 27), (-30.8, 24),
           (-30.8, 20.8), (-28, 20.8), (-28, 29), (-24.5, 29), (-24.5, 22), (-21.5, 22), (-21.5, 25.4), (-18, 25.4), (-18, 19.6), (-8, 19.6)]
    big = [([sky], f0, f0 + 78, 0.24)]
    for n_, (by, bz, r_) in enumerate(((-43, 29.5, 1.5), (-38.5, 31.2, 1.2), (-33, 30.2, 1.6), (-52.5, 29.6, 1.2), (-22, 31.6, 1.3))):
        arc = lambda c_, sgn: [(c_ + r_ * math.cos(math.pi * q / 10), bz + 0.55 * r_ * math.sin(math.pi * q / 10)) for q in range(10, -1, -1)]
        big.append(([arc(by - r_, 1) + arc(by + r_, 1)], f0 + 34 + 8 * n_, f0 + 48 + 8 * n_, 0.16))
    for win_y in (-52.7, -47.6, -41.7, -26.2, -19.8):
        big.append(([[(win_y - 0.6, 22.9), (win_y - 0.6, 24.1), (win_y + 0.6, 24.1), (win_y + 0.6, 22.9), (win_y - 0.62, 22.9)]],
                    f0 + 40, f0 + 70, 0.12))
    for lines, a0, a1, dep in big:
        for L in lines:
            o = stroke([(wx, y, z) for y, z in L], ink, dep, flat_x=wx + 0.07)
            for f_, v_ in ((f0 - 1, 0.0), (a0, 0.0), (a1, 1.0)):
                o.data.bevel_factor_end = v_
                o.data.keyframe_insert("bevel_factor_end", frame=f_)
    dust((wx + 8, -36, 14), (16, 40, 16), 40, f0, f1, 9)
    cam, cd, aim = F.camera(lens=30)
    F.key(cam, f0, location=(wx + 20, -21, 15.5))
    F.key(cam, d1, location=(wx + 34, -21, 15.5))
    F.key(cam, f1, location=(wx + 34.5, -22.5, 15.0))
    F.key(aim, f0, location=(wx + 1.5, -33.5, 15.0))
    F.key(aim, d1, location=(wx + 1.5, -35.6, 16.5))
    F.key(aim, f1, location=(wx + 2.5, -35.6, 15.5))
    dof(cd, aim, 2.0)
    lights((wx + 4, -36, 14), 0.45)


def shot10(f0, f1):
    """Kai close: shows the marker, points it at a smoking truck behind, back to camera smiling."""
    EK = [(F.E + "mouth-corner-puller", 0.85), (F.E + "eyebrows-left-up", 0.35), (F.E + "eyebrows-right-up", 0.35)]
    person_blend("kai", EK)
    wx = -5.2
    kx, ky = wx + 16, 20
    arm, hgt = place_person("kai", (kx, ky), math.radians(-30), EK)
    city_street(wx)
    city_world()
    root, top_local = truck()
    road_x = wx + 30 + 18
    root.rotation_euler = (0, 0, math.radians(90))  # comes toward us behind him
    F.key(root, f0, location=(road_x, 175, 0))
    F.key(root, f1, location=(road_x, 100, 0))
    for fc in F._fcurves(root.animation_data.action):
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
    sc = bpy.context.scene
    cam, cd, aim = F.camera(lens=42)

    def stack_at(f):
        sc.frame_set(f)
        return root.matrix_world @ top_local
    smoke_cards(stack_at, f0, f1, cam, n=90, life=60, drift=(-26, 24, 16), r0=1.6, r1=13, opacity=0.9, seed=21)
    p0, p1 = f0 + 46, f0 + 72
    held = T.Held(marker_obj(), arm, "R")

    def body(a, f):
        k = (f - f0) / 30.0
        alive(a, f, 1.0, 7.0)
        F.turn(a, "head", "X", 5 * math.sin(k * 5.5))
        if p0 <= f < p1:  # glances back at the smoking truck, then grins at us again
            u = math.sin(math.pi * (f - p0) / (p1 - p0))
            F.turn(a, "head", "Z", 38 * u)
            F.turn(a, "spine03", "Z", 10 * u)
    T.light_view(True)
    for f in range(f0, f1 + 2, 2):
        sc.frame_set(f)
        k = (f - f0) / 30.0
        F.key_pose(arm, f, lambda a, f=f, k=k: T.show_pose(a, f, hgt, held, x=-0.9, y=-2.9, z=0.765 + 0.012 * math.sin(k * 4.5),
                                                           body=lambda b: body(b, f)))
    held.finish(f0, f1)
    dust((kx, ky - 6, hgt * 0.8), (14, 14, 10), 30, f0, f1, 10)
    F.key(cam, f0, location=(kx - 5.5, ky - 17, hgt * 0.84))
    F.key(cam, f1, location=(kx - 4, ky - 11.5, hgt * 0.86))
    F.key(aim, f0, location=(kx + 1.0, ky, hgt * 0.80))
    F.key(aim, f1, location=(kx + 0.5, ky, hgt * 0.83))
    dof(cd, aim, 0.7)
    lights((kx, ky, hgt * 0.75), 0.4)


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
    sc.render.resolution_percentage = int(os.environ.get("PCT", "100"))
    sc.cycles.volume_step_rate = 2.0
    sc.cycles.transparent_max_bounces = 96
    # speed without visible loss: adaptive sampling + fewer useless bounces, OIDN denoise stays on
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.04
    sc.cycles.max_bounces = 4
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 2
    sc.cycles.volume_bounces = 0
    sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.cycles.blur_glossy = 1.0
    sc.cycles.sample_clamp_indirect = 8.0
    sc.render.use_persistent_data = True
    for o in list(bpy.data.objects):  # default startup Cube/Light/Camera must not leak into shots
        if o.name in ("Cube", "Light", "Camera"):
            bpy.data.objects.remove(o)
    f0, f1 = RANGES[SHOT]
    {1: shot1, 2: shot2, 3: shot3, 4: shot4, 5: shot5, 6: shot6, 7: shot7, 8: shot8, 9: shot9, 10: shot10}[SHOT](f0, f1)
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
