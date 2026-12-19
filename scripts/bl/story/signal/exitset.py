"""Real-looking surfaces and props for the green world (CC0 Poly Haven textures/models):
textured terrain and path, the concrete city wall with pilasters, a steel door frame, a lit tunnel
mouth, floodlights, pipes, barriers, rocks and grass clumps around the exit."""
import math, os, random
import bpy
from mathutils import Vector
import world as W
import ph_fetch as PH

R = math.radians


def tex_mat(name, aid, size=4.0, tint=None, bump=1.0, macro=0.0):
    """PBR material from a Poly Haven texture, box-projected in world space (no UVs needed).
    size = metres per tile. macro adds large-scale colour variation so tiling disappears at distance."""
    t = PH.texture(aid)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    b = N["Principled BSDF"]
    geo = N.new("ShaderNodeNewGeometry")
    mp = N.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1 / size, 1 / size, 1 / size)
    L.new(geo.outputs["Position"], mp.inputs["Vector"])

    def img(key, non_color=False):
        tx = N.new("ShaderNodeTexImage")
        tx.image = bpy.data.images.load(t[key], check_existing=True)
        if non_color:
            tx.image.colorspace_settings.name = "Non-Color"
        tx.projection = "BOX"
        tx.projection_blend = 0.25
        L.new(mp.outputs["Vector"], tx.inputs["Vector"])
        return tx
    col = img("Diffuse").outputs["Color"]
    if "AO" in t:
        mx = N.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.blend_type = "MULTIPLY"
        mx.inputs["Factor"].default_value = 0.6
        L.new(col, mx.inputs[6])
        L.new(img("AO", True).outputs["Color"], mx.inputs[7])
        col = mx.outputs[2]
    if tint:
        mx = N.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.blend_type = "MULTIPLY"
        mx.inputs["Factor"].default_value = 1.0
        L.new(col, mx.inputs[6])
        mx.inputs[7].default_value = W.C(tint) if isinstance(tint, str) else tint
        col = mx.outputs[2]
    if macro:
        nz = N.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 0.02
        nz.inputs["Detail"].default_value = 3
        L.new(geo.outputs["Position"], nz.inputs["Vector"])
        mr = N.new("ShaderNodeMapRange")
        mr.inputs["To Min"].default_value = 1 - macro
        mr.inputs["To Max"].default_value = 1 + macro * 0.6
        L.new(nz.outputs["Fac"], mr.inputs["Value"])
        mx = N.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.blend_type = "MULTIPLY"
        mx.inputs["Factor"].default_value = 1.0
        L.new(col, mx.inputs[6])
        cm = N.new("ShaderNodeCombineColor")
        for i in range(3):
            L.new(mr.outputs[0], cm.inputs[i])
        L.new(cm.outputs[0], mx.inputs[7])
        col = mx.outputs[2]
    L.new(col, b.inputs["Base Color"])
    if "Rough" in t:
        L.new(img("Rough", True).outputs["Color"], b.inputs["Roughness"])
    if "nor_gl" in t and bump:
        nm = N.new("ShaderNodeNormalMap")
        nm.inputs["Strength"].default_value = bump
        L.new(img("nor_gl", True).outputs["Color"], nm.inputs["Color"])
        L.new(nm.outputs["Normal"], b.inputs["Normal"])
    return m


_PROTO = {}


def proto(aid, scale=1.0):
    """import a Poly Haven model once into a hidden collection; returns the collection to instance"""
    if aid in _PROTO:
        return _PROTO[aid]
    path = PH.model(aid)
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    col = bpy.data.collections.new("P_" + aid)
    for o in new:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        col.objects.link(o)
        if o.parent is None:
            o.scale = (o.scale[0] * scale, o.scale[1] * scale, o.scale[2] * scale)
    r = DECIM.get(aid)
    if r:
        for o in new:
            if o.type == "MESH" and len(o.data.polygons) > 2000:
                d = o.modifiers.new("dec", "DECIMATE")
                d.ratio = r
                with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o]):
                    bpy.ops.object.modifier_apply(modifier=d.name)
    _PROTO[aid] = col
    return col


DECIM = {"fir_sapling": 0.06, "boulder_01": 0.15, "concrete_road_barrier": 0.2, "grass_medium_01": 0.5, "flood_lights": 0.3}


def place(aid, loc, rot_z=0.0, scale=1.0, name=None):
    only = os.environ.get("EXIT_ONLY")
    if only is not None and aid not in only.split(","):
        return None
    col = proto(aid)
    e = bpy.data.objects.new(name or ("I_" + aid), None)
    e.instance_type = "COLLECTION"
    e.instance_collection = col
    e.location = loc
    e.rotation_euler = (0, 0, rot_z)
    e.scale = (scale, scale, scale)
    bpy.context.scene.collection.objects.link(e)
    return e


def proto_size(aid):
    col = proto(aid)
    lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3)
    for o in col.objects:
        if o.type != "MESH":
            continue
        for c in o.bound_box:
            p = o.matrix_world @ Vector(c)
            lo = Vector(map(min, lo, p))
            hi = Vector(map(max, hi, p))
    return lo, hi


def retexture(th, river_x):
    """swap the flat procedural materials of the green world for scanned textures"""
    grass = tex_mat("grass_t", "leafy_grass", size=3.5, tint=(0.8, 1.0, 0.62, 1), bump=0.6, macro=0.5)
    ter = bpy.data.objects["terrain"]
    ter.data.materials.clear()
    ter.data.materials.append(grass)
    dirt = tex_mat("dirt_t", "gravel_concrete_03", size=2.0, tint=(0.62, 0.58, 0.52, 1), bump=0.8, macro=0.25)
    for o in bpy.data.objects:
        if o.name.startswith("pth") and o.type == "MESH":
            o.data.materials.clear()
            o.data.materials.append(dirt)
    wall = tex_mat("wall_t", "precast_concrete_wall", size=7.0, tint=(0.52, 0.53, 0.56, 1), bump=1.0, macro=0.3)
    for n in ("owL", "owR", "owT"):
        o = bpy.data.objects[n]
        o.data.materials.clear()
        o.data.materials.append(wall)
    return wall, dirt


def build_exit(th):
    """detail around the small door in the outer wall (door centre x=0, outer face y=-60)"""
    rnd = random.Random(17)
    wall = bpy.data.materials["wall_t"]
    rust = tex_mat("rust_t", "metal_plate", size=2.0, tint=(0.32, 0.34, 0.33, 1), bump=0.8, macro=0.2)
    leafm = tex_mat("leaf_t", "painted_metal_shutter", size=2.5, tint=(0.45, 0.48, 0.46, 1), bump=0.8)
    floor = tex_mat("tfloor_t", "concrete_floor_worn_001", size=3.0, tint=(0.45, 0.45, 0.47, 1), bump=0.7)
    gravel = bpy.data.materials["dirt_t"]
    # pilasters and ledges break the flat face (outer face of the wall is y = -60)
    for i in range(-40, 41):
        x = i * 14.0
        if abs(x) < 6:
            continue
        W.box("opil%d" % i, (2.2, 1.6, 260), (x, -59.4, 130), wall)
    for z in (38.0, 96.0, 180.0):
        W.box("oledge%d" % int(z), (2400, 1.2, 1.0), (0, -59.6, z), wall)
    W.box("ocope", (2400, 3.0, 2.0), (0, -60.0, 261), wall)
    # steel door frame with hazard stripes, the door leaf slid aside
    hz = W.stripes_mat("hazard", "#e0b020", "#1a1a1a", 0.25) if hasattr(W, "stripes_mat") else _stripes()
    W.box("dframeL", (0.7, 1.0, 5.6), (-2.85, -59.6, 2.8), rust)
    W.box("dframeR", (0.7, 1.0, 5.6), (2.85, -59.6, 2.8), rust)
    W.box("dframeT", (6.4, 1.0, 0.8), (0, -59.6, 5.2), rust)
    W.box("dhazL", (0.06, 0.5, 4.6), (-2.48, -59.25, 2.3), hz)
    W.box("dhazR", (0.06, 0.5, 4.6), (2.48, -59.25, 2.3), hz)
    W.box("dleaf", (4.8, 0.3, 4.5), (-5.4, -59.2, 2.25), leafm)
    W.box("dtrack", (12, 0.25, 0.25), (-2.5, -59.1, 4.75), rust)
    # tunnel mouth: walls, ceiling, worn floor, fluorescent strips going into the dark
    W.box("tmL", (0.3, 40, 4.6), (-2.65, -80, 2.3), floor)
    W.box("tmR", (0.3, 40, 4.6), (2.65, -80, 2.3), floor)
    W.box("tmC", (5.6, 40, 0.3), (0, -80, 4.75), floor)
    W.box("tmF", (5.6, 40, 0.2), (0, -80, -0.08), floor)
    for k in range(6):
        y = -63 - k * 6.5
        W.box("tlamp%d" % k, (0.25, 1.4, 0.06), (0, y, 4.55), W.emis("tlampm", "#e8f2ff", 6.0) if k == 0 else bpy.data.materials["tlampm"])
        W.light("POINT", (0, y, 4.2), 30.0 * (1 - k / 7), (0.85, 0.92, 1.0), 0.3)
    # floodlights above the door, pipes along the wall, signage lamp
    try:
        for x in (-7.0, 7.0):
            place("flood_lights", (x, -59.0, 7.5), rot_z=R(180), scale=2.0)
        place("modular_industrial_pipes_01", (-16, -58.8, 0.0), rot_z=0, scale=1.6)
        place("modular_industrial_pipes_01", (14, -58.8, 0.0), rot_z=0, scale=1.6)
    except Exception as e:
        print("PROPS skip", e)
    # gravel apron at the foot of the wall, following the ground
    import bmesh
    bm = bmesh.new()
    nx, ny = 40, 8
    vs = []
    for j in range(ny + 1):
        row = []
        for i in range(nx + 1):
            x = -40 + 80 * i / nx
            y = -60 + 7 * j / ny + 0.2
            row.append(bm.verts.new((x, y, th(x, y) + 0.04)))
        vs.append(row)
    for j in range(ny):
        for i in range(nx):
            bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
    me = bpy.data.meshes.new("apron")
    bm.to_mesh(me)
    bm.free()
    ap = bpy.data.objects.new("apron", me)
    bpy.context.scene.collection.objects.link(ap)
    ap.data.materials.append(gravel)
    # barriers, rocks, grass clumps and young firs
    try:
        for x, rz in ((-6.5, 0.1), (-10.0, -0.05), (7.0, 0.05), (11.5, 0.2)):
            place("concrete_road_barrier", (x, -56.5, th(x, -56.5)), rot_z=rz)
        for k in range(14):
            x = rnd.choice((-1, 1)) * rnd.uniform(4, 30)
            y = rnd.uniform(-58, -30)
            place("boulder_01", (x, y, th(x, y) - 0.2), rot_z=rnd.uniform(0, 6.28), scale=rnd.uniform(0.5, 1.6))
        for k in range(int(os.environ.get('NGRASS', '160'))):
            x = rnd.uniform(-25, 25)
            y = rnd.uniform(-58, -20)
            if abs(x) < 1.6:
                continue
            place("grass_medium_01", (x, y, th(x, y) - 0.02), rot_z=rnd.uniform(0, 6.28), scale=rnd.uniform(0.8, 1.6))
        for k in range(6):
            x = rnd.choice((-1, 1)) * rnd.uniform(8, 35)
            y = rnd.uniform(-50, 0)
            place("fir_sapling", (x, y, th(x, y) - 0.05), rot_z=rnd.uniform(0, 6.28), scale=rnd.uniform(1.5, 2.6))
    except Exception as e:
        print("PROPS skip", e)
    for c in _PROTO.values():  # prototypes live only as instances
        if c.name not in bpy.context.scene.collection.children:
            pass


def _stripes():
    m = bpy.data.materials.new("hazard")
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    b = N["Principled BSDF"]
    geo = N.new("ShaderNodeNewGeometry")
    sep = N.new("ShaderNodeSeparateXYZ")
    L.new(geo.outputs["Position"], sep.inputs[0])
    add = N.new("ShaderNodeMath")
    add.operation = "ADD"
    L.new(sep.outputs[2], add.inputs[0])
    L.new(sep.outputs[0], add.inputs[1])
    mul = N.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = 2.5
    L.new(add.outputs[0], mul.inputs[0])
    fr = N.new("ShaderNodeMath")
    fr.operation = "FRACT"
    L.new(mul.outputs[0], fr.inputs[0])
    gt = N.new("ShaderNodeMath")
    gt.operation = "GREATER_THAN"
    gt.inputs[1].default_value = 0.5
    L.new(fr.outputs[0], gt.inputs[0])
    mx = N.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    L.new(gt.outputs[0], mx.inputs[0])
    mx.inputs[6].default_value = W.C("#1a1a1a")
    mx.inputs[7].default_value = W.C("#d9a81c")
    L.new(mx.outputs[2], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.6
    return m
