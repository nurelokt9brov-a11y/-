"""TopVerse "This marker is made from car smoke" (EN 35.5 s / RU 40.25 s, 30 fps, 720x1280).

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

LEN_EN = {1: 74, 2: 97, 3: 84, 4: 183, 5: 86, 6: 88, 7: 127, 8: 107, 9: 136, 10: 84}
LEN_RU = {1: 88, 2: 108, 3: 107, 4: 174, 5: 120, 6: 88, 7: 137, 8: 128, 9: 146, 10: 112}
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
    noise.inputs["Scale"].default_value = 2.2
    noise.inputs["Detail"].default_value = 6
    noise.inputs["Roughness"].default_value = 0.6
    l.new(tc.outputs["Object"], noise.inputs["Vector"])
    # fade to zero at the puff edge (sphere radius 1 in object space)
    ln = n.new("ShaderNodeVectorMath")
    ln.operation = "LENGTH"
    l.new(tc.outputs["Object"], ln.inputs[0])
    edge = n.new("ShaderNodeMapRange")
    edge.inputs["From Min"].default_value = 1.0
    edge.inputs["From Max"].default_value = 0.35
    l.new(ln.outputs["Value"], edge.inputs["Value"])
    ramp = n.new("ShaderNodeMapRange")
    ramp.inputs["From Min"].default_value = 0.42
    ramp.inputs["From Max"].default_value = 0.68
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


def truck(name="truck", body_rgb=(0.9, 0.18, 0.02)):
    """Cab-over diesel truck (decimetres), facing -X, exhaust stack behind the cab.
    Returns (root, stack_top world position)."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    paint = paint_mat("cabpaint", body_rgb)
    dark = F.mat("chassis", (0.06, 0.06, 0.065), 0.6, 0.3)
    chrome = F.mat("chrome", (0.9, 0.9, 0.92), 0.12, 1.0)
    glass = F.mat("glass", (0.05, 0.08, 0.1), 0.05, 0.0)
    cargo = paint_mat("cargo", (0.86, 0.86, 0.84), 0.5)
    # chassis rails
    box("rail", (14, 0, 6.5), (66, 9, 2.2), dark, 0.1, root)
    # cab
    box("cab", (-12, 0, 18.5), (18, 24, 22), paint, 1.2, root)
    box("windshield", (-21.05, 0, 23), (0.3, 20, 9), glass, 0.3, root)
    for y in (-12.05, 12.05):
        box("sidewin", (-14, y, 23), (9, 0.2, 7), glass, 0.3, root)
        seam = F.mat("seam", (0.08, 0.03, 0.01), 0.5)
        sy_ = y * 1.004
        box("seamF", (-18.2, sy_, 17), (0.18, 0.1, 18), seam, 0, root)
        box("seamB", (-6.2, sy_, 17), (0.18, 0.1, 18), seam, 0, root)
        box("handle", (-8, y * 1.02, 18), (2.2, 0.4, 0.5), chrome, 0.1, root)
        box("step", (-16, y * 1.05, 7.8), (5, 1.6, 0.5), chrome, 0.05, root)
        box("mirrorarm", (-21.5, y * 1.12, 25), (0.4, 2.5, 0.4), dark, 0.05, root)
        box("mirror", (-21.8, y * 1.2, 23.5), (0.6, 1.2, 4.5), dark, 0.2, root)
    box("grille", (-21.1, 0, 12.5), (0.4, 16, 6.5), dark, 0.2, root)
    for i in range(6):
        box("grilleslat", (-21.35, 0, 10 + i * 1.0), (0.2, 15, 0.35), chrome, 0.05, root)
    box("bumper", (-21.5, 0, 7.5), (1.6, 24.5, 2.5), chrome, 0.3, root)
    lamp = bpy.data.materials.new("lamp")
    lamp.use_nodes = True
    lb = lamp.node_tree.nodes["Principled BSDF"]
    lb.inputs["Emission Color"].default_value = (1, 0.95, 0.8, 1)
    lb.inputs["Emission Strength"].default_value = 3
    for y in (-9.5, 9.5):
        F.cyl("headlight", (-21.3, y, 10.5), 1.4, 0.5, lamp, (0, math.pi / 2, 0), root)
    box("visor", (-21.4, 0, 28.3), (2, 22, 0.6), paint, 0.2, root)
    # cargo box
    box("cargo", (22, 0, 22), (46, 25, 26), cargo, 0.6, root)
    stripe = paint_mat("stripe", (0.9, 0.18, 0.02), 0.4)
    for y in (-12.56, 12.56):
        box("stripe", (22, y, 15), (45, 0.1, 2.2), stripe, 0, root)
    for i in range(9):
        box("rib", (0 + i * 5.5, 12.6, 22), (0.5, 0.3, 26), F.mat("ribm", (0.7, 0.7, 0.68), 0.5), 0.05, root)
    # fuel tank + wheels
    F.cyl("tank", (-2, -9.5, 7.5), 2.4, 9, chrome, (math.pi / 2, 0, math.pi / 2), root)
    for x in (-12, 26, 36):
        for y in (-10.5, 10.5):
            wheel("wheel", (x, y, 5.0), 5.0, 3.0, root)
    for x in (-12, 31):
        box("fender", (x, 0, 10.5), (12 if x > 0 else 11, 25, 0.6), dark, 0.2, root)
    # exhaust stack behind the cab (right side, -Y), chrome with a heat shield
    sx, sy = -2.0, -10.0
    F.cyl("stack", (sx, sy, 21), 0.8, 30, chrome, parent=root)
    F.cyl("shield", (sx, sy, 22), 1.05, 9, F.mat("shield", (0.55, 0.55, 0.57), 0.35, 1.0), parent=root, verts=24)
    F.cyl("stackcap", (sx, sy, 36.2), 0.86, 0.6, chrome, parent=root)
    return root, Vector((sx, sy, 36.5))


def smoke_stream(origin, f0, f1, n=10, life=40, rise=(1.0, 0.6, 9.0), r0=1.2, r1=7.0, density=3.0,
                 rgb=(0.02, 0.02, 0.022)):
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
            p = Vector(origin) + Vector(rise) * t + Vector((math.sin(i * 1.7) * 2.0 * t, math.cos(i * 2.3) * 2.0 * t, 0))
            s = r0 + (r1 - r0) * (t ** 0.7)
            o.location = p
            o.scale = (s, s, s * 0.85)
            o.rotation_euler = (0, 0, i * 0.9 + t * 1.2)
            for k in ("location", "scale", "rotation_euler"):
                o.keyframe_insert(k, frame=f)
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


def street_floor(y0=-200, y1=200):
    asphalt = F.mat("asphalt", (0.16, 0.17, 0.18), 0.9)
    return box("road", (0, 0, -0.5), (400, 400, 1), asphalt)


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


def marker_obj():
    root = bpy.data.objects.new("marker", None)
    bpy.context.scene.collection.objects.link(root)
    body = F.mat("markerbody", (0.04, 0.04, 0.045), 0.35)
    label = F.mat("markerlabel", (0.92, 0.92, 0.9), 0.5)
    F.cyl("mk_body", (0, 0, 0), 0.11, 1.3, body, parent=root)
    F.cyl("mk_label", (0, 0, 0.05), 0.115, 0.6, label, parent=root)
    F.cyl("mk_cap", (0, 0, -0.72), 0.105, 0.16, body, parent=root)
    F.cyl("mk_tip", (0, 0, 0.75), 0.05, 0.22, F.mat("nib", (0.01, 0.01, 0.01), 0.8), parent=root)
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


def stroke(points, m, depth=0.16):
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
    box("wall", (wx - 1.5, 4, 14), (3, 30, 30), brick_mat(), 0.05)
    box("sidewalk", (0, 4, -0.15), (30, 40, 0.3), F.mat("pave", (0.58, 0.58, 0.56), 0.85), 0.05)
    # letters I N K on the wall (y, z), drawn left to right as seen from camera (+y -> -y)
    zb, zt = hgt * 0.68, hgt * 0.92
    letters = [
        [(7.0, zt), (7.0, zb)],                                   # I
        [(5.6, zb), (5.6, zt), (3.6, zb), (3.6, zt)],             # N
        [(2.2, zt), (2.2, zb)], [(0.4, zt), (2.2, (zb + zt) / 2), (0.3, zb)],  # K
    ]
    m = ink_mat()
    letters = [[(7.3 - y, z) for y, z in L] for L in letters]  # camera sees +y on the right
    strokes = [stroke([(wx + 0.05, y, z) for y, z in L], m, 0.09) for L in letters]
    lens = [sum((Vector(L[i + 1]) - Vector(L[i])).length for i in range(len(L) - 1)) for L in letters]
    total = sum(lens) + 1.2 * (len(letters) - 1)  # pen-up hops count as time too
    d0, d1 = f0 + 2, f0 + 44
    yaw0, yaw1 = math.radians(-90), math.radians(12)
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

            def pose_draw(a, tgt=tgt):
                relax_left(a)
                reach(a, "R", tgt)
                grip(a)
            F.key_pose(arm, f, pose_draw)

    def show(a):
        relax_left(a)
        F.aim_bone(a, "upperarm01.R", (-0.25, -0.3, -1))
        F.aim_bone(a, "upperarm02.R", (-0.25, -0.3, -1))
        F.aim_bone(a, "lowerarm01.R", (0.25, -0.8, 0.6))
        F.aim_bone(a, "lowerarm02.R", (0.25, -0.8, 0.6))
        grip(a)
        F.turn(a, "head", "Z", -8)
    F.key_pose(arm, d1 + 16, show)
    F.key_pose(arm, f1, show)
    mk = marker_obj()
    follow_hand(mk, arm, "R", f0, f1, 1, out=0.35)
    F.teal_studio(floor_z=-0.3)
    cam, cd, aim = F.camera(lens=32)
    F.key(cam, f0, location=(9, -20, hgt * 0.78))
    F.key(cam, f1, location=(7, -15, hgt * 0.76))
    F.key(aim, f0, location=(wx + 3, 3.5, hgt * 0.74))
    F.key(aim, f1, location=(wx + 5, 3.0, hgt * 0.72))
    lights((wx + 4, 3, hgt * 0.7))


def shot2(f0, f1):
    """Truck exhaust stack puffs black soot (low angle, stack against teal)."""
    root, top = truck()
    root.rotation_euler = (0, 0, math.radians(-25))
    bpy.context.view_layer.update()
    top = root.matrix_world @ top
    smoke_stream(top, f0, f1, n=60, life=44, rise=(4.0, 1.5, 26.0), r0=0.9, r1=8.0, density=1.6, rgb=(0.035, 0.035, 0.038))
    F.teal_studio(floor_z=0.0)
    cam, cd, aim = F.camera(lens=30)
    F.key(cam, f0, location=top + Vector((-58, -70, -14)))
    F.key(cam, f1, location=top + Vector((-48, -60, -10)))
    F.key(aim, f0, location=top + Vector((6, 0, -6)))
    F.key(aim, f1, location=top + Vector((4, 0, 0)))
    lights(top + Vector((0, 0, -10)))


def main():
    F.render_setup(samples=int(os.environ.get("SAMPLES", "24")))
    sc = bpy.context.scene
    sc.cycles.volume_step_rate = 2.0
    f0, f1 = RANGES[SHOT]
    {1: shot1, 2: shot2}[SHOT](f0, f1)
    sc.frame_start, sc.frame_end = f0, f1
    if FR == "all":
        frames = range(f0, f1 + 1)
    elif FR == "mid":
        frames = [(f0 + f1) // 2]
    else:
        frames = [int(x) for x in FR.split(",")]
    F.render_frames(os.path.join(OUT, "shot%d" % SHOT), frames)


if __name__ == "__main__":
    main()
