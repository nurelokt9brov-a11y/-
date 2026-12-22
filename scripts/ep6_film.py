"""TopVerse ep6 "Ghost nets -> skateboard": shared helpers for the shot scripts.

Builds on ep6_human.py (realistic human from CC0 MakeHuman data, own code).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ep6_human as H  # noqa: E402

bpy = H.bpy
np = H.np
from mathutils import Euler, Matrix, Vector  # noqa: E402

E = "expression/units/caucasian/"
FPS = 30
W, HGT = 720, 1280  # upload version is 720p (remark 15)


def kai_recipe(extra_targets=()):
    rec = dict(H.KAI)
    rec.update(
        clothes=["clothes/male_casualsuit06/male_casualsuit06", "clothes/shoes06/shoes06"],
        shirt=(0.16, 0.36, 0.78),
        pants=None,
        pose_fn=lambda arm, rec: None,
    )
    rec["targets"] = [t for t in H.KAI["targets"] if "maxmuscle" not in t[0]] + [
        ("macrodetails/universal-male-young-averagemuscle-minweight", 0.45),
        ("eyes/l-eye-scale-incr", 0.35),
        ("eyes/r-eye-scale-incr", 0.35),
    ] + list(extra_targets)
    return rec


# ---------------- posing ----------------
def reset_pose(arm):
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion = (1, 0, 0, 0)
        pb.location = (0, 0, 0)
        pb.scale = (1, 1, 1)
    bpy.context.view_layer.update()


def aim_bone(arm, bone, d):
    """Turn a bone about its head so it points along direction d (armature space)."""
    pb = arm.pose.bones[bone]
    cur = (pb.tail - pb.head).normalized()
    q = cur.rotation_difference(Vector(d).normalized())
    p = pb.head.copy()
    pb.matrix = Matrix.Translation(p) @ q.to_matrix().to_4x4() @ Matrix.Translation(-p) @ pb.matrix
    pb.scale = (1, 1, 1)  # matrix round-trips must not accumulate scale
    bpy.context.view_layer.update()


def turn(arm, bone, axis, deg):
    H.rot_world(arm, bone, axis, deg)


def key_pose(arm, frame, fn):
    """Apply pose fn from rest and keyframe every bone at frame."""
    reset_pose(arm)
    fn(arm)
    for pb in arm.pose.bones:
        pb.keyframe_insert("rotation_quaternion", frame=frame)
        pb.keyframe_insert("location", frame=frame)


def ease_all(obj):
    ad = obj.animation_data
    if ad and ad.action:
        for fc in _fcurves(ad.action):
            for k in fc.keyframe_points:
                k.interpolation = "BEZIER"
                k.easing = "AUTO"


def _fcurves(action):
    if hasattr(action, "fcurves") and len(getattr(action, "fcurves", [])):
        return action.fcurves
    out = []
    for layer in getattr(action, "layers", []):
        for strip in layer.strips:
            for bag in strip.channelbags:
                out.extend(bag.fcurves)
    return out


def ride(arm, lean=0.0, arms_up=0.0, look_down=0.0, crouch=1.0):
    """Sideways stance on a board that runs along the rig's X axis."""
    a = aim_bone
    for s, x in (("L", 1), ("R", -1)):
        a(arm, "upperleg01." + s, (0.34 * x, -0.32 * crouch, -1))
        a(arm, "upperleg02." + s, (0.34 * x, -0.32 * crouch, -1))
        a(arm, "lowerleg01." + s, (0.22 * x, 0.30 * crouch, -1))
        a(arm, "lowerleg02." + s, (0.22 * x, 0.30 * crouch, -1))
        a(arm, "foot." + s, (0.15 * x, -1, -0.25))
        a(arm, "upperarm01." + s, (0.55 * x, -0.2, -1.0 + arms_up))
        a(arm, "upperarm02." + s, (0.55 * x, -0.2, -1.0 + arms_up))
        a(arm, "lowerarm01." + s, (0.5 * x, -0.45, -0.7 + arms_up * 0.8))
        a(arm, "lowerarm02." + s, (0.5 * x, -0.45, -0.7 + arms_up * 0.8))
    turn(arm, "spine03", "X", -6 + lean)
    turn(arm, "spine01", "Z", 22)
    turn(arm, "neck01", "Z", 25)
    turn(arm, "head", "Z", 30)
    if look_down:
        turn(arm, "neck01", "Y", look_down * 0.6)
        turn(arm, "head", "Y", look_down)


# ---------------- materials / props ----------------
def mat(name, rgb, rough=0.6, metal=0.0, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
    return m


def box(name, loc, size, m, bevel=0.0, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = size
    o.data.materials.append(m)
    if bevel:
        md = o.modifiers.new("b", "BEVEL")
        md.width = bevel
        md.segments = 3
        md.affect = "EDGES"
    if parent:
        o.parent = parent
    return o


def cyl(name, loc, r, depth, m, rot=(0, 0, 0), parent=None, verts=32):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    if parent:
        o.parent = parent
    return o


def deck_shape(name, loc, m, parent=None, length=8.6, width=2.1, thick=0.14):
    """Popsicle deck: a slab with round nose and tail, as one object."""
    r = width / 2
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
    mid = bpy.context.active_object
    mid.scale = (length - width, width, thick)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    parts = [mid]
    for x in (-(length - width) / 2, (length - width) / 2):
        bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=r, depth=thick * 0.97, location=(x, 0, 0))
        parts.append(bpy.context.active_object)
    bpy.ops.object.select_all(action="DESELECT")
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = mid
    bpy.ops.object.join()
    mid.name = name
    mid.location = loc
    mid.data.materials.clear()
    mid.data.materials.append(m)
    if parent:
        mid.parent = parent
    return mid


def skateboard(name="board", deck_rgb=(0.12, 0.2, 0.32)):
    """Deck along local X (8 dm), top surface at z=0, wheels below."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    deck = deck_shape(name + "_deck", (0, 0, -0.07), mat("deck", deck_rgb, 0.7), root)
    box(name + "_grip", (0, 0, 0.005), (6.6, 1.9, 0.01), mat("grip", (0.04, 0.04, 0.045), 0.95), 0.0, root)
    steel = mat("steel", (0.7, 0.72, 0.75), 0.3, 1.0)
    wheel = mat("wheel", (0.95, 0.93, 0.85), 0.5)
    for x in (-2.9, 2.9):
        box(name + "_truck", (x, 0, -0.32), (0.5, 1.7, 0.25), steel, 0.04, root)
        for y in (-0.85, 0.85):
            cyl(name + "_wheel", (x, y, -0.55), 0.3, 0.32, wheel, (math.pi / 2, 0, 0), root)
    return root


# ---------------- studio ----------------
def teal_studio(floor_z=0.0, floor_rgb=(0.55, 0.85, 0.86), sky=(0.16, 0.62, 0.68)):
    sc = bpy.context.scene
    w = bpy.data.worlds.new("w")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (*sky, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
    sc.world = w
    bpy.ops.mesh.primitive_plane_add(size=4000, location=(0, 0, floor_z))
    fl = bpy.context.active_object
    fl.name = "floor"
    fl.data.materials.append(mat("floor", floor_rgb, 0.85))
    fl.is_shadow_catcher = True
    bpy.context.scene.render.film_transparent = True
    return fl


def area_light(name, loc, power, size, target, color=(1, 1, 1)):
    sc = bpy.context.scene
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy, ld.size, ld.color = power, size, color
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    sc.collection.objects.link(ob)
    c = ob.constraints.new("TRACK_TO")
    c.target = target
    return ob


def render_setup(samples=20):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 6
    sc.render.use_persistent_data = True
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Punchy"
    sc.render.resolution_x, sc.render.resolution_y = W, HGT
    sc.render.fps = FPS
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"


def camera(lens=35):
    sc = bpy.context.scene
    cd = bpy.data.cameras.new("cam")
    cam = bpy.data.objects.new("cam", cd)
    sc.collection.objects.link(cam)
    sc.camera = cam
    cd.lens = lens
    aim = bpy.data.objects.new("aim", None)
    sc.collection.objects.link(aim)
    cam.constraints.new("TRACK_TO").target = aim
    return cam, cd, aim


def key(obj, frame, **kw):
    for k, v in kw.items():
        setattr(obj, k, v)
        obj.keyframe_insert(k, frame=frame)


def render_frames(out_dir, frames):
    sc = bpy.context.scene
    os.makedirs(out_dir, exist_ok=True)
    for f in frames:
        path = os.path.join(out_dir, "f%04d.png" % f)
        if os.environ.get("SKIP_DONE") and os.path.exists(path):
            continue
        if f % int(os.environ.get("STEP", "1")):
            continue
        sc.frame_set(f)
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        if sc.render.film_transparent:
            teal_bg(sc.render.filepath)
        print("saved", sc.render.filepath, flush=True)


def teal_bg(png, cy=0.38):
    """Their look: saturated teal studio, lighter glow behind the subject."""
    from PIL import Image

    im = Image.open(png).convert("RGBA")
    w, h = im.size
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.sqrt(((xx - w * 0.5) / w) ** 2 + ((yy - h * cy) / h) ** 2)
    t = np.clip(d / 0.8, 0, 1)[..., None]
    c0, c1 = np.array([112, 212, 216]), np.array([22, 150, 166])
    bg = (c0 * (1 - t) + c1 * t).astype(np.uint8)
    o = Image.fromarray(bg, "RGB").convert("RGBA")
    o.alpha_composite(im)
    o.convert("RGB").save(png)
