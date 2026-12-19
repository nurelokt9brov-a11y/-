"""TopVerse (ep6) test shot: Kai at a school desk, smiling, teal studio, close camera.

Usage: python3 -I scripts/ep6_scene_desk.py <mh_root> <out_dir>
Uses the builder in ep6_human.py (realistic human from CC0 MakeHuman data).
"""
import math
import os
import sys

sys.argv = [sys.argv[0], sys.argv[1], sys.argv[2], "desk"]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ep6_human as H  # noqa: E402

bpy = H.bpy
np = H.np
from mathutils import Vector  # noqa: E402

E = "expression/units/caucasian/"


def aim_bone(arm, bone, d):
    """Turn a bone (about its head) so it points along world direction d."""
    from mathutils import Matrix

    pb = arm.pose.bones[bone]
    cur = (pb.tail - pb.head).normalized()
    q = cur.rotation_difference(Vector(d).normalized())
    p = pb.head.copy()
    pb.matrix = Matrix.Translation(p) @ q.to_matrix().to_4x4() @ Matrix.Translation(-p) @ pb.matrix
    bpy.context.view_layer.update()


def desk_pose(arm, rec):
    # upper arms hang down and a bit forward, forearms lie forward on the desk, hands toward each other
    for s, x in (("L", 1), ("R", -1)):
        aim_bone(arm, "upperarm01." + s, (0.18 * x, -0.35, -1))
        aim_bone(arm, "upperarm02." + s, (0.18 * x, -0.35, -1))
        aim_bone(arm, "lowerarm01." + s, (-0.45 * x, -1, -0.08))
        aim_bone(arm, "lowerarm02." + s, (-0.45 * x, -1, -0.08))
        aim_bone(arm, "wrist." + s, (-0.3 * x, -1, -0.15))
    H.rot_world(arm, "spine03", "X", -5)
    H.rot_world(arm, "head", "Y", 5)


REC = dict(H.KAI)
REC.update(
    clothes=["clothes/male_casualsuit06/male_casualsuit06", "clothes/shoes06/shoes06"],
    shirt=(0.16, 0.36, 0.78),
    pants=None,
    pose_fn=desk_pose,
)
REC["targets"] = [t for t in H.KAI["targets"] if "maxmuscle" not in t[0]] + [
    ("macrodetails/universal-male-young-averagemuscle-minweight", 0.45),
    (E + "mouth-corner-puller", 0.75),
    (E + "mouth-elevation", 0.15),
    (E + "eye-left-slit", 0.18),
    (E + "eye-right-slit", 0.18),
    (E + "eyebrows-left-inner-up", 0.35),
    (E + "eyebrows-right-inner-up", 0.35),
    ("eyes/l-eye-scale-incr", 0.35),
    ("eyes/r-eye-scale-incr", 0.35),
]


def wood():
    m = bpy.data.materials.new("wood")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.inputs["Scale"].default_value = 0.9
    wave.inputs["Distortion"].default_value = 6
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.45, 0.27, 0.13, 1)
    ramp.color_ramp.elements[1].color = (0.66, 0.45, 0.25, 1)
    nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.55
    return m


def plain(name, rgb, rough=0.6):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    return m


def box(name, loc, size, mat, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = size
    o.data.materials.append(mat)
    if bevel:
        m = o.modifiers.new("b", "BEVEL")
        m.width = bevel
        m.segments = 3
    return o


def main():
    out = sys.argv[2]
    os.makedirs(out, exist_ok=True)
    foot, top = H.build(REC, out)
    arm = bpy.data.objects["rig"]
    sc = bpy.context.scene
    # forearm height decides the desk top
    def wpos(b, tail=False):
        pb = arm.pose.bones[b]
        return arm.matrix_world @ (pb.tail if tail else pb.head)

    wl, wr = wpos("lowerarm02.L", True), wpos("lowerarm02.R", True)
    el = wpos("lowerarm01.L")
    top_z = min(wl.z, wr.z, el.z) - 0.35
    front_y = min(wl.y, wr.y) - 3.2
    back_y = el.y + 0.8
    dy = back_y - front_y
    W = 7.0
    wd = wood()
    box("desk", (0, (front_y + back_y) / 2, top_z - 0.2), (W, dy, 0.4), wd, 0.05)
    metal = plain("metal", (0.75, 0.77, 0.8), 0.35)
    for sx in (-1, 1):
        for y in (front_y + 0.3, back_y - 0.3):
            box("leg", (sx * (W / 2 - 0.3), y, (top_z + foot) / 2), (0.2, 0.2, top_z - foot), metal)
    box("book", (0.0, front_y + 0.9, top_z + 0.25), (2.0, 1.4, 0.5), plain("mint", (0.35, 0.7, 0.58), 0.7), 0.04)
    box("pencil", (2.2, front_y + 0.7, top_z + 0.06), (0.09, 1.3, 0.09), plain("pink", (0.95, 0.35, 0.6), 0.5))

    # teal studio: background by backdrop(), lights soft
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 160
    sc.cycles.use_denoising = True
    sc.render.film_transparent = True
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Base Contrast"
    w = bpy.data.worlds.new("w")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.25, 0.75, 0.78, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.8
    sc.world = w
    head = wpos("head", True)
    face = wpos("head")
    face = Vector((0, face.y, (face.z + head.z) / 2))

    def light(name, loc, power, size, color=(1, 1, 1)):
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy, ld.size, ld.color = power, size, color
        ob = bpy.data.objects.new(name, ld)
        ob.location = loc
        sc.collection.objects.link(ob)
        t = bpy.data.objects.new(name + "_t", None)
        t.location = face
        sc.collection.objects.link(t)
        ob.constraints.new("TRACK_TO").target = t

    light("key", face + Vector((-6, -9, 6)), 3000, 6, (1, 0.95, 0.88))
    light("fill", face + Vector((7, -7, 1)), 1100, 8, (0.85, 0.95, 1))
    light("rim", face + Vector((3, 9, 5)), 2400, 4, (0.8, 1, 1))

    cd = bpy.data.cameras.new("cam")
    cam = bpy.data.objects.new("cam", cd)
    sc.collection.objects.link(cam)
    sc.camera = cam
    cd.lens = 70
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    aim = bpy.data.objects.new("aim", None)
    aim.location = face + Vector((0, 0, -3.0))
    sc.collection.objects.link(aim)
    cam.location = face + Vector((1.0, -21.0, 2.6))
    cam.constraints.new("TRACK_TO").target = aim
    cd.dof.use_dof = True
    cd.dof.focus_distance = (cam.location - face).length
    cd.dof.aperture_fstop = 2.2
    p = os.path.join(out, "kai_desk.png")
    sc.render.filepath = p
    bpy.ops.render.render(write_still=True)
    teal(p)
    print("saved", p)


def teal(png):
    from PIL import Image

    im = Image.open(png).convert("RGBA")
    w, h = im.size
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.sqrt(((xx - w * 0.5) / w) ** 2 + ((yy - h * 0.3) / h) ** 2)
    t = np.clip(d / 0.75, 0, 1)[..., None]
    c0, c1 = np.array([118, 214, 218]), np.array([30, 160, 172])
    bg = (c0 * (1 - t) + c1 * t).astype(np.uint8)
    o = Image.fromarray(bg, "RGB").convert("RGBA")
    o.alpha_composite(im)
    o.convert("RGB").save(png)


main()
