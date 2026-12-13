"""Kai - TopVerse's own story hero (second-person "you" videos) + a night-street set for look tests.
usage: python3 kai.py <out.png> <shot> [scale] [samples]     shot: portrait | full | street
"""
import sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
for d in ("sleep", "blink", "water", "real", "lie"):
    sys.path.insert(0, os.path.join(HERE, "..", d))
_argv = sys.argv
sys.argv = ["x"]
import sleep as S
sys.argv = _argv
import bpy, bmesh
from mathutils import Vector
from lib import Cam, reset, area, point, C
from water import fast, soft_lights

R = math.radians


def make_kai():
    """dark messy hair, mustard knit sweater, charcoal trousers, ankle boots - readable against navy night sets"""
    import addon_utils
    addon_utils.enable("bl_ext.user_default.mpfb", default_set=True)
    import human
    from bl_ext.user_default.mpfb.services.faceservice import FaceService
    before = set(o for o in bpy.data.objects if o.type == "ARMATURE")
    body = human.make_person(gender=1.0, age=0.36, muscle=0.5, weight=0.42, height=0.55, skin="young_asian_male",
                             hair=os.environ.get("KAI_HAIR", "short01"),
                             clothes=("toigo_fisherman_sweater", "toigo_wool_pants", "toigo_ankle_boots_male"),
                             eye_mat="brownlight")
    rig = [o for o in bpy.data.objects if o.type == "ARMATURE" and o not in before][0]
    human.tint("fisherman", (0.85, 0.6, 0.18))
    human.tint("wool_pants", (0.12, 0.12, 0.14))
    human.tint("ankle_boots", (0.16, 0.1, 0.07))
    human.tint(os.environ.get("KAI_HAIR", "short01"), (0.05, 0.04, 0.035))
    FaceService.load_targets(body, load_microsoft_visemes=False, load_arkit_faceunits=True)
    FaceService.interpolate_targets(body)
    human.skin_detail(body)
    return human, body, rig


# ---------------------------------------------------------------- night street set
def m_simple(name, col, rough=0.5, emit=0.0, ecol=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = C(col)
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = C(ecol or col)
        b.inputs["Emission Strength"].default_value = emit
    return m


def m_facade(seed):
    """dark wall with a grid of windows, ~1/3 lit warm"""
    m = bpy.data.materials.new("facade%d" % seed)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeNewGeometry")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.0
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = 0.9
    br.inputs["Mortar Smooth"].default_value = 0.0
    br.inputs["Brick Width"].default_value = 2.5
    br.inputs["Row Height"].default_value = 3.2
    br.inputs["Color1"].default_value = (1, 1, 1, 1)
    br.inputs["Color2"].default_value = (0, 0, 0, 1)
    br.inputs["Mortar"].default_value = (0, 0, 0, 1)
    mp = nt.nodes.new("ShaderNodeMapping")
    nt.links.new(tc.outputs["Position"], mp.inputs["Vector"])
    mp.inputs["Location"].default_value = (seed * 0.37, 0, seed * 0.11)
    xz = nt.nodes.new("ShaderNodeCombineXYZ")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(mp.outputs[0], sep.inputs[0])
    nt.links.new(sep.outputs[0], xz.inputs[0])
    nt.links.new(sep.outputs[2], xz.inputs[1])
    nt.links.new(sep.outputs[1], xz.inputs[2])
    nt.links.new(xz.outputs[0], br.inputs["Vector"])
    # window = mortar==0 region inverted: brick fac is 1 on mortar
    inv = nt.nodes.new("ShaderNodeMath")
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1.0
    nt.links.new(br.outputs["Fac"], inv.inputs[1])
    # which windows are lit: brick colour noise
    nz = nt.nodes.new("ShaderNodeTexWhiteNoise")
    nz.noise_dimensions = "3D"
    fl = nt.nodes.new("ShaderNodeVectorMath")
    fl.operation = "SNAP"
    fl.inputs[1].default_value = (2.5, 3.2, 1.0)
    nt.links.new(xz.outputs[0], fl.inputs[0])
    nt.links.new(fl.outputs[0], nz.inputs["Vector"])
    gt = nt.nodes.new("ShaderNodeMath")
    gt.operation = "GREATER_THAN"
    gt.inputs[1].default_value = 0.68
    nt.links.new(nz.outputs["Value"], gt.inputs[0])
    lit = nt.nodes.new("ShaderNodeMath")
    lit.operation = "MULTIPLY"
    nt.links.new(inv.outputs[0], lit.inputs[0])
    nt.links.new(gt.outputs[0], lit.inputs[1])
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.inputs[6].default_value = C("#1c2236")
    mx.inputs[7].default_value = C("#0d1424")
    nt.links.new(inv.outputs[0], mx.inputs["Factor"])
    nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.7
    b.inputs["Emission Color"].default_value = C("#ffb35a")
    em = nt.nodes.new("ShaderNodeMath")
    em.operation = "MULTIPLY"
    em.inputs[1].default_value = 3.0
    nt.links.new(lit.outputs[0], em.inputs[0])
    nt.links.new(em.outputs[0], b.inputs["Emission Strength"])
    return m


def box(name, size, loc, m):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = size
    o.data.materials.append(m)
    return o


def rain(n=2200, region=((-3.5, 3.5), (-3, 7), (0, 4.5)), seed=3):
    """frozen raindrops: one mesh of small stretched drops"""
    rnd = random.Random(seed)
    bm = bmesh.new()
    for _ in range(n):
        x = rnd.uniform(*region[0])
        y = rnd.uniform(*region[1])
        z = rnd.uniform(*region[2])
        r = rnd.uniform(0.0025, 0.0045)
        ret = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r)
        for v in ret["verts"]:
            v.co.z *= 6.0
            v.co += Vector((x, y, z))
    me = bpy.data.meshes.new("rain")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("rain", me)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(m_simple("drop", "#c9d6ff", 0.05, 0.6, "#9fb6ff"))
    o.visible_shadow = False
    return o


def night_street():
    sc = bpy.context.scene
    w = bpy.data.worlds.new("night")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = C("#1b2547")
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.35
    asphalt = m_simple("asphalt", "#15171d", 0.5)
    walk = m_simple("walk", "#2b2f3a", 0.6)
    box("road", (14, 30, 0.1), (0, 4, -0.05), asphalt)
    box("walkL", (3, 30, 0.14), (-3.2, 4, 0.02), walk)
    box("walkR", (3, 30, 0.14), (3.2, 4, 0.02), walk)
    rnd = random.Random(5)
    y = -2.0
    k = 0
    while y < 22:
        wd = rnd.uniform(3, 5)
        h = rnd.uniform(9, 22)
        box("bL%d" % k, (2, wd, h), (-5.8, y + wd / 2, h / 2), m_facade(k))
        box("bR%d" % k, (2, wd, h), (5.8, y + wd / 2 + 1.3, h / 2), m_facade(k + 50))
        y += wd + 0.15
        k += 1
    # street lamps: warm pools
    lampm = m_simple("lamp", "#ffcf8a", 0.3, 12.0)
    pole = m_simple("pole", "#20232b", 0.4)
    for i, yy in enumerate((1.5, 9.0, 16.5)):
        x = -1.9 if i % 2 == 0 else 1.9
        box("pole%d" % i, (0.08, 0.08, 4.2), (x, yy, 2.1), pole)
        box("head%d" % i, (0.5, 0.22, 0.1), (x * 0.86, yy, 4.2), lampm)
        p = point((x * 0.86, yy, 4.0), 900, (1.0, 0.72, 0.42), 0.3)
    # cool moon/back rim
    area((1.5, 9, 5), (0.3, 1.6, 1.3), 500, 2, (0.55, 0.65, 1.0))
    # low cool fill from camera side
    area((-2, -4, 2.5), (0.3, 1.6, 1.4), 60, 2, (0.6, 0.7, 1.0))
    rain()
    soft_lights()


def setup(scale, samples):
    from lib import render_setup
    render_setup(scale, samples)
    sc = bpy.context.scene
    sc.render.use_freestyle = False
    sc.render.film_transparent = False
    sc.render.image_settings.color_mode = "RGB"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.view_settings.exposure = -0.3
    fast(sc)


def main():
    out, shot = sys.argv[1], sys.argv[2]
    scale = float(sys.argv[3]) if len(sys.argv) > 3 else 0.5
    samples = int(sys.argv[4]) if len(sys.argv) > 4 else 16
    reset()
    cam = Cam()
    setup(scale, samples)
    night_street()
    h, body, rig = make_kai()
    rig.location = (0.3, 1.6, 0.0)
    rig.rotation_euler = (0, 0, R(8))
    h.pose(rig, **S.merge(S.rest_arms(), {"head": (0, 0, -6)}))
    h.face_all(body, browInnerUp=0.25, mouthPress_=0.2, eyeWide_=0.15)
    hp = S.K.head_pt(rig)
    if shot == "portrait":
        cam.set(hp + Vector((-0.12, -0.75, 0.02)), hp + Vector((0, 0, -0.06)), lens=50, fstop=2.2, shake=0)
    elif shot == "full":
        cam.set(Vector((-0.6, -3.2, 1.1)), Vector((0.3, 1.6, 0.95)), lens=35, fstop=4, shake=0)
    else:
        cam.set(Vector((-1.2, -4.5, 0.55)), Vector((0.2, 3, 1.6)), lens=24, fstop=8, shake=0)
    bpy.context.scene.render.filepath = out
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
