"""ep6 land shots 7-12 (15.67-35.7 s): fisherman paid for old nets, washing and
shredding, pellets, hot press makes the deck, wheels go on and Kai rides, final.

Usage: python3 -I scripts/ep6_land.py <mh_root> <out_dir> <shot 7..12> [frames a,b | mid | all]
"""
import math
import os
import sys

MH, OUT, SHOT = sys.argv[1], sys.argv[2], int(sys.argv[3])
FR = sys.argv[4] if len(sys.argv) > 4 else "mid"
sys.argv = [sys.argv[0], MH, OUT, "x"]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ep6_film as F  # noqa: E402

sys.argv = [sys.argv[0], OUT, "2", "none"]
import ep6_sea as S  # noqa: E402

H, bpy, np = F.H, F.bpy, F.np
from mathutils import Vector  # noqa: E402

RANGES = {7: (470, 607), 8: (607, 700), 9: (700, 749), 10: (749, 841), 11: (841, 977), 12: (977, 1071)}
NET_RGB = (0.12, 0.17, 0.16)
DECK_RGB = (0.10, 0.16, 0.22)  # recycled-net plastic: dark blue-grey


def deck_mat():
    """Dark recycled plastic with lighter flecks (it was made of nets)."""
    m = bpy.data.materials.new("recycled")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 60
    rp = nt.nodes.new("ShaderNodeValToRGB")
    rp.color_ramp.elements[0].position = 0.55
    rp.color_ramp.elements[0].color = (*DECK_RGB, 1)
    rp.color_ramp.elements[1].position = 0.62
    rp.color_ramp.elements[1].color = (0.25, 0.42, 0.45, 1)
    nt.links.new(nz.outputs["Fac"], rp.inputs["Fac"])
    nt.links.new(rp.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.6
    return m


def studio_lights(target_loc, k=1.0):
    t = bpy.data.objects.new("lt", None)
    t.location = target_loc
    bpy.context.scene.collection.objects.link(t)
    F.area_light("key", Vector(target_loc) + Vector((-22, -26, 30)), 26000 * k, 10, t, (1, 0.95, 0.88))
    F.area_light("fill", Vector(target_loc) + Vector((20, -18, 12)), 9000 * k, 14, t, (0.85, 0.95, 1))
    F.area_light("rim", Vector(target_loc) + Vector((8, 30, 26)), 16000 * k, 8, t, (0.85, 1, 1))


def keyvis(o, frames_on):
    """frames_on: list of (frame, visible)."""
    for f, v in frames_on:
        o.hide_render = not v
        o.keyframe_insert("hide_render", frame=f)
        for ch in o.children_recursive:
            ch.hide_render = not v
            ch.keyframe_insert("hide_render", frame=f)


# ---------------- shot 7: fisherman ----------------
def fisherman_rec():
    rec = dict(H.KAI)
    rec.update(
        targets=[("macrodetails/caucasian-male-old", 0.55), ("macrodetails/caucasian-male-young", 0.45),
                 ("macrodetails/universal-male-young-averagemuscle-maxweight", 0.45),
                 (F.E + "mouth-corner-puller", 0.6), (F.E + "eye-left-slit", 0.2), (F.E + "eye-right-slit", 0.2)],
        skin="skins/old_caucasian_male/old_lightskinned_male_diffuse.png",
        eyes="eyes/materials/brown_eye.png",
        hair="hair/short01/short01",
        brows="eyebrows/eyebrow004/eyebrow004",
        clothes=["clothes/male_worksuit01/male_worksuit01", "clothes/shoes03/shoes03"],
        shirt=None, pants=None, hair_tint=(0.55, 0.52, 0.5),
        cloth_tint={"male_worksuit01": (1.0, 0.45, 0.12)},
        pose_fn=lambda a, r: None,
    )
    return rec


def hold(arm, reach=0.0, cash=0.0):
    a = F.aim_bone
    for s, x in (("L", 1), ("R", -1)):
        a(arm, "upperarm01." + s, (0.25 * x, -0.55 - reach, -1 + reach))
        a(arm, "upperarm02." + s, (0.25 * x, -0.55 - reach, -1 + reach))
        a(arm, "lowerarm01." + s, (-0.35 * x, -1, 0.1 + reach))
        a(arm, "lowerarm02." + s, (-0.35 * x, -1, 0.1 + reach))
    if cash:
        a(arm, "upperarm01.R", (-0.5, -0.4, 0.15 * cash - 0.4))
        a(arm, "upperarm02.R", (-0.5, -0.4, 0.15 * cash - 0.4))
        a(arm, "lowerarm01.R", (-0.2, -0.3, 1))
        a(arm, "lowerarm02.R", (-0.2, -0.3, 1))
    F.turn(arm, "head", "X", -4)


def shot7(f0, f1):
    foot, top = H.build(fisherman_rec(), OUT)
    arm = bpy.data.objects["rig"]
    for o in bpy.data.objects:
        if o.type == "MESH":
            o.parent = arm
    hgt = top - foot
    arm.location = (0, 0, -foot)
    F.key_pose(arm, f0, lambda a: hold(a))
    F.key_pose(arm, f0 + 30, lambda a: hold(a, reach=0.3))
    F.key_pose(arm, f0 + 48, lambda a: hold(a, reach=0.1))
    F.key_pose(arm, f0 + 62, lambda a: hold(a, cash=1.0))
    F.key_pose(arm, f1, lambda a: hold(a, cash=1.2))
    F.ease_all(arm)
    # pier planks
    wood = F.mat("plank", (0.45, 0.32, 0.2), 0.8)
    for i in range(14):
        F.box("plank", (0, -14 + i * 2.05, -0.15), (16, 1.9, 0.3), wood, 0.03)
    # bundle of old nets in his arms, then dropped into the crate
    bundle = S.net("bundle", size=(6, 5), cells=(24, 20), thick=0.04, crumple=2.2, wave=0.1, rgb=NET_RGB)
    hz = hgt * 0.55
    F.key(bundle, f0, location=(0, -2.6, hz), scale=(0.7, 0.7, 0.7))
    F.key(bundle, f0 + 30, location=(-2.5, -4.0, hz - 1), scale=(0.7, 0.7, 0.7))
    F.key(bundle, f0 + 46, location=(-5.5, -3.5, 2.0), scale=(0.7, 0.7, 0.7))
    crate = F.box("crate", (-5.5, -3.5, 1.3), (4.5, 4.5, 2.6), F.mat("crate", (0.2, 0.45, 0.75), 0.6), 0.1)
    for i in range(3):
        S.net("old%d" % i, size=(5, 4), cells=(20, 16), thick=0.04, loc=(-5.5 + i * 0.4, -3.5, 2.4 + i * 0.3),
              rot=(0.3 * i, 0.2, i), crumple=2.0, wave=0.05, rgb=NET_RGB)
    # cash appears in his raised right hand on "paying"
    cash = bpy.data.objects.new("cash", None)
    bpy.context.scene.collection.objects.link(cash)
    green = F.mat("bill", (0.16, 0.38, 0.16), 0.7)
    for i in range(5):
        b = F.box("bill", (0, 0, 0), (1.3, 0.03, 2.8), green, 0, cash)
        b.location = (0, -0.05 * i, 1.0)
        b.rotation_euler = (0, math.radians(-35 + i * 17), 0)
    sc = bpy.context.scene
    for f in range(f0, f1 + 1, 2):
        sc.frame_set(f)
        pb = arm.pose.bones["finger3-1.R"] if "finger3-1.R" in arm.pose.bones else arm.pose.bones["wrist.R"]
        F.key(cash, f, location=arm.matrix_world @ pb.head + Vector((0, -0.5, 0)))
    keyvis(cash, [(f0, False), (f0 + 60, False), (f0 + 61, True)])
    F.teal_studio(floor_z=-0.3)
    cam, cd, aim = F.camera(lens=30)
    F.key(cam, f0, location=(-9, -22, hgt * 0.7))
    F.key(cam, f1, location=(-6, -17, hgt * 0.65))
    F.key(aim, f0, location=(-2, 0, hgt * 0.5))
    F.key(aim, f1, location=(-1, 0, hgt * 0.62))
    studio_lights((0, 0, hgt * 0.6))
    return hgt


# ---------------- shot 8: wash + shred ----------------
def shot8(f0, f1):
    steel = F.mat("steel", (0.62, 0.65, 0.68), 0.35, 1.0)
    paint = F.mat("machine", (0.85, 0.28, 0.18), 0.5)
    # washing drum (left), shredder (right)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=3.2, depth=6, location=(-7, 1, 5.6), rotation=(math.pi / 2, 0, 0),
                                        end_fill_type="NOTHING")
    drum = bpy.context.active_object
    drum.data.materials.append(steel)
    so = drum.modifiers.new("t", "SOLIDIFY")
    so.thickness = 0.25
    bpy.ops.object.shade_smooth()
    F.cyl("drumback", (-7, 3.9, 5.6), 3.2, 0.2, steel, (math.pi / 2, 0, 0), verts=48)
    F.box("water", (-7, 1.2, 3.4), (5.0, 5.4, 1.4), F.mat("water", (0.25, 0.62, 0.75), 0.1), 0)
    F.box("drumbase", (-7, 0, 1.2), (7, 5, 2.4), paint, 0.15)
    sh = F.box("shredder", (6, 0, 4.5), (6, 5, 5), paint, 0.2)
    F.box("hopper", (6, 0, 8.0), (7, 6, 2.0), steel, 0.1)
    rollers = []
    for x in (5.2, 6.8):
        r = F.cyl("roller", (x, 0, 7.3), 0.8, 4.6, steel, (math.pi / 2, 0, 0), verts=12)
        rollers.append(r)
    for i, r in enumerate(rollers):
        F.key(r, f0, rotation_euler=(math.pi / 2, 0, 0))
        F.key(r, f1, rotation_euler=(math.pi / 2, (1 if i else -1) * 18, 0))
        for fc in F._fcurves(r.animation_data.action):
            for k in fc.keyframe_points:
                k.interpolation = "LINEAR"
    # net chunk tumbling in the drum, then dropped into the hopper
    chunk = S.net("chunk", size=(4, 3), cells=(18, 14), thick=0.04, crumple=1.5, wave=0.1, rgb=NET_RGB)
    F.key(chunk, f0, location=(-7, 0.5, 5.0), rotation_euler=(0, 0, 0), scale=(1.1, 1.1, 1.1))
    F.key(chunk, f0 + 30, location=(-7, 0.5, 5.0), rotation_euler=(1, 4, 1), scale=(1.1, 1.1, 1.1))
    F.key(chunk, f0 + 44, location=(0, 0, 11), rotation_euler=(5, 2, 1))
    F.key(chunk, f0 + 56, location=(6, 0, 8.5), rotation_euler=(6, 2.5, 1), scale=(0.8, 0.8, 0.8))
    keyvis(chunk, [(f0, True), (f0 + 60, False)])
    # flakes pour out of the shredder into a bin
    F.box("bin", (11.5, 0, 1.4), (4, 4, 2.8), F.mat("bin", (0.2, 0.5, 0.8), 0.6), 0.1)
    flake_m = F.mat("flake", (0.18, 0.24, 0.24), 0.7)
    rng = np.random.default_rng(4)
    bpy.ops.mesh.primitive_cube_add(size=1)
    src = bpy.context.active_object
    src.data.materials.append(flake_m)
    for i in range(320):
        o = src.copy()
        bpy.context.scene.collection.objects.link(o)
        s = 0.2 + rng.random() * 0.2
        o.scale = (s, s * 0.6, 0.04)
        start = f0 + 36 + int(rng.random() * (f1 - f0 - 40))
        x0 = 9.3 + rng.random() * 0.6
        F.key(o, start, location=(x0, (rng.random() - 0.5) * 2, 3.2), rotation_euler=(0, 0, 0))
        F.key(o, start + 12, location=(10.5 + rng.random() * 2, (rng.random() - 0.5) * 3, 2.8 + rng.random() * 0.4),
              rotation_euler=(rng.random() * 6, rng.random() * 6, 0))
        keyvis(o, [(f0, False), (start, True)])
    bpy.data.objects.remove(src)
    F.box("chute", (9.4, 0, 3.4), (1.2, 2.5, 0.2), steel, 0.05)
    F.teal_studio(floor_z=0.0)
    cam, cd, aim = F.camera(lens=28)
    F.key(cam, f0, location=(-6, -12, 6))
    F.key(cam, f0 + 30, location=(-3, -13, 8))
    F.key(cam, f0 + 40, location=(6, -13, 9))
    F.key(cam, f1, location=(10, -11, 5))
    F.key(aim, f0, location=(-7, 0, 4.5))
    F.key(aim, f0 + 30, location=(-5, 0, 6))
    F.key(aim, f0 + 40, location=(6, 0, 6.5))
    F.key(aim, f1, location=(10.5, 0, 3))
    F.ease_all(cam)
    F.ease_all(aim)
    studio_lights((2, 0, 4))
    return 0


# ---------------- shot 9: melt into pellets ----------------
def shot9(f0, f1):
    paint = F.mat("machine", (0.85, 0.28, 0.18), 0.5)
    steel = F.mat("steel", (0.62, 0.65, 0.68), 0.35, 1.0)
    F.cyl("barrel", (-3, 0, 6), 1.5, 12, steel, (0, math.pi / 2, 0), verts=32)
    F.box("extruder", (-9, 0, 4), (4, 4, 8), paint, 0.2)
    F.cyl("die", (3.2, 0, 6), 1.2, 0.6, F.mat("hot", (0.9, 0.35, 0.08), 0.4), (0, math.pi / 2, 0))
    F.box("tray", (6, 0, 0.6), (6, 5, 1.2), steel, 0.08)
    pel = F.mat("pellet", (0.12, 0.2, 0.26), 0.45)
    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.11, depth=0.16)
    src = bpy.context.active_object
    src.data.materials.append(pel)
    rng = np.random.default_rng(9)
    for i in range(260):
        o = src.copy()
        bpy.context.scene.collection.objects.link(o)
        start = f0 + int(rng.random() * (f1 - f0 - 10))
        end = (4.5 + rng.random() * 3, (rng.random() - 0.5) * 3.5, 1.3 + rng.random() * 0.6)
        F.key(o, start, location=(3.6, (rng.random() - 0.5) * 0.6, 6), rotation_euler=(0, 0, 0))
        F.key(o, start + 8, location=end, rotation_euler=(rng.random() * 6, rng.random() * 6, 0))
        keyvis(o, [(f0, False), (start, True)])
    # pellets already in the tray
    for i in range(160):
        o = src.copy()
        bpy.context.scene.collection.objects.link(o)
        o.location = (4.0 + rng.random() * 4, (rng.random() - 0.5) * 4, 1.25 + rng.random() * 0.3)
        o.rotation_euler = (rng.random() * 6, rng.random() * 6, 0)
    bpy.data.objects.remove(src)
    F.teal_studio(floor_z=0.0)
    cam, cd, aim = F.camera(lens=50)
    F.key(cam, f0, location=(10, -12, 7))
    F.key(cam, f1, location=(8, -9, 5))
    F.key(aim, f0, location=(4, 0, 3))
    F.key(aim, f1, location=(5, 0, 1.6))
    cd.dof.use_dof = True
    cd.dof.focus_object = aim
    cd.dof.aperture_fstop = 2.8
    studio_lights((4, 0, 2))
    return 0


# ---------------- shot 10: hot press ----------------
def deck_obj(name, loc=(0, 0, 0)):
    return F.deck_shape(name, loc, deck_mat())


def shot10(f0, f1):
    steel = F.mat("steel", (0.62, 0.65, 0.68), 0.35, 1.0)
    paint = F.mat("machine", (0.85, 0.28, 0.18), 0.5)
    hot = F.mat("hotplate", (0.75, 0.32, 0.12), 0.45, 0.6)
    F.box("base", (0, 0, 2), (14, 8, 4), paint, 0.2)
    lower = F.box("mold_low", (0, 0, 4.25), (11, 4.5, 0.5), hot, 0.06)
    for x in (-6.5, 6.5):
        F.cyl("column", (x, 0, 9), 0.45, 10, steel)
    F.box("crown", (0, 0, 14), (15, 5, 1.6), paint, 0.2)
    upper = F.box("mold_up", (0, 0, 11), (11, 4.5, 0.6), hot, 0.06)
    ram = F.cyl("ram", (0, 0, 12.6), 1.0, 3, steel)
    # pellets on the mold, then the deck
    pel = F.mat("pellet", (0.12, 0.2, 0.26), 0.45)
    rng = np.random.default_rng(2)
    pile = bpy.data.objects.new("pile", None)
    bpy.context.scene.collection.objects.link(pile)
    for i in range(120):
        p = F.cyl("p", ((rng.random() - 0.5) * 8, (rng.random() - 0.5) * 1.8, 4.6 + rng.random() * 0.4), 0.11, 0.16, pel,
                  (rng.random() * 6, rng.random() * 6, 0), pile, verts=8)
    deck = deck_obj("deck", (0, 0, 4.57))
    press_down, press_up = f0 + 16, f0 + 56
    for o, z0, z1 in ((upper, 11, 4.9), (ram, 12.6, 6.5)):
        F.key(o, f0, location=(0, 0, z0))
        F.key(o, press_down, location=(0, 0, z1))
        F.key(o, press_down + 28, location=(0, 0, z1))
        F.key(o, press_up, location=(0, 0, z0))
        F.ease_all(o)
    keyvis(pile, [(f0, True), (press_down, False)])
    keyvis(deck, [(f0, False), (press_down, True)])
    # deck lifts out of the mold toward camera on "deck"
    F.key(deck, press_up, location=(0, 0, 4.57), rotation_euler=(0, 0, 0))
    F.key(deck, f1, location=(0, -4, 7.5), rotation_euler=(math.radians(-55), 0, math.radians(8)))
    F.ease_all(deck)
    F.teal_studio(floor_z=0.0)
    cam, cd, aim = F.camera(lens=32)
    F.key(cam, f0, location=(-6, -20, 9))
    F.key(cam, f1, location=(-2, -14, 8))
    F.key(aim, f0, location=(0, 0, 6))
    F.key(aim, f1, location=(0, -3, 6.5))
    F.ease_all(cam)
    studio_lights((0, 0, 6))
    return 0


# ---------------- shots 11-12: wheels on, Kai rides; final ----------------
def kai_build(extra):
    rec = F.kai_recipe(extra)
    foot, top = H.build(rec, OUT)
    arm = bpy.data.objects["rig"]
    for o in bpy.data.objects:
        if o.type == "MESH":
            o.parent = arm
    return arm, foot, top


def shot11(f0, f1):
    arm, foot, top = kai_build([(F.E + "mouth-corner-puller", 0.7), (F.E + "eye-left-slit", 0.15), (F.E + "eye-right-slit", 0.15)])
    hgt = top - foot
    F.reset_pose(arm)
    F.ride(arm)
    ank = min((arm.matrix_world @ arm.pose.bones["foot." + s].head).z for s in "LR")
    rig_z = 1.0 - (ank - 0.75)
    board = F.skateboard(deck_rgb=DECK_RGB)
    for c in board.children:
        if c.name.startswith("board_deck"):
            c.data.materials.clear()
            c.data.materials.append(deck_mat())
    # part A (f0..f0+38): wheels drop onto the upside-down deck, close up
    wheels = [c for c in board.children if "wheel" in c.name or "truck" in c.name]
    ride_start = f0 + 40
    F.key(board, f0, location=(0, 60, 0.12), rotation_euler=(math.pi, 0, -math.pi / 2))
    for w in wheels:
        z = w.location.z
        F.key(w, f0, location=(w.location.x, w.location.y, z - 3.0))
        F.key(w, f0 + 22, location=(w.location.x, w.location.y, z))
    keyvis(arm, [(f0, False), (ride_start, True)])
    # part B: Kai rides past camera (rolls @ ~930)
    yaw = -math.pi / 2
    F.key(board, ride_start - 1, location=(0, 60, 0.12), rotation_euler=(math.pi, 0, yaw))
    for f, y in ((ride_start, 30.0), (930, -2.0), (f1, -18.0)):
        F.key(arm, f, location=(0, y, rig_z), rotation_euler=(0, 0, yaw))
        F.key(board, f, location=(0, y, 1.0), rotation_euler=(0, 0, yaw))
    F.key_pose(arm, ride_start, lambda a: F.ride(a))
    F.key_pose(arm, f1, lambda a: F.ride(a, crouch=1.15))
    # glue the board under his feet on every frame (separate curves drift apart)
    sc0 = bpy.context.scene
    for f in range(ride_start, f1 + 1):
        sc0.frame_set(f)
        F.key(board, f, location=(0, arm.location.y, 1.0), rotation_euler=(0, 0, yaw))
    F.teal_studio(floor_z=0.0)
    cam, cd, aim = F.camera(lens=26)
    # close on the deck for the wheels, then low side camera as he rolls past
    F.key(cam, f0, location=(-4, 52, 6))
    F.key(cam, ride_start - 1, location=(-4, 52, 6))
    F.key(aim, f0, location=(0, 60, 0.6))
    F.key(aim, ride_start - 1, location=(0, 60, 0.6))
    sc = bpy.context.scene
    for f in range(ride_start, f1 + 1, 3):
        sc.frame_set(f)
        y = arm.location.y
        F.key(aim, f, location=(0, y - 1.5, 1.0 + hgt * 0.5))
        F.key(cam, f, location=(-17, y - 9, 6.5))
    # street: lane dashes and a curb show the motion
    paint = F.mat("lane", (0.95, 0.95, 0.9), 0.7)
    curb = F.mat("curb", (0.7, 0.72, 0.72), 0.8)
    for i in range(-8, 14):
        F.box("dash", (4.5, i * 6.0, 0.02), (0.35, 3.0, 0.04), paint)
    F.box("curb", (-9.0, 10, 0.4), (1.2, 120, 0.8), curb, 0.05)
    studio_lights((0, 10, 8))
    return hgt


def stand_with_board(arm, nose):
    """Kai stands, left arm relaxed, right hand resting on the nose of an upright board."""
    a = F.aim_bone
    a(arm, "upperarm01.L", (0.32, -0.05, -1))
    a(arm, "upperarm02.L", (0.32, -0.05, -1))
    a(arm, "lowerarm01.L", (0.12, -0.25, -1))
    a(arm, "lowerarm02.L", (0.12, -0.25, -1))
    for b in ("upperarm01.R", "upperarm02.R"):
        sh = arm.pose.bones[b].head
        d = Vector(nose) - sh
        a(arm, b, (d.x * 0.55, d.y * 0.7 + 0.3, d.z))
    for b in ("lowerarm01.R", "lowerarm02.R"):
        el = arm.pose.bones[b].head
        a(arm, b, Vector(nose) - el)
    F.turn(arm, "head", "Y", 5)
    F.turn(arm, "head", "Z", -6)


def shot12(f0, f1):
    from mathutils import Matrix

    arm, foot, top = kai_build([(F.E + "mouth-corner-puller", 0.85), (F.E + "eye-left-slit", 0.2), (F.E + "eye-right-slit", 0.2),
                                (F.E + "eyebrows-left-up", 0.25), (F.E + "eyebrows-right-up", 0.25)])
    hgt = top - foot
    arm.location = (0, 0, -foot)
    bpy.context.view_layer.update()
    # upright board at his right side, bottom (recycled plastic) to camera
    nose_local = Vector((-3.6, -1.2, 8.75 - (-foot)))  # armature space (rig sits at z=-foot)
    nose_world = Vector((-3.6, -1.2, 8.75))
    F.key_pose(arm, f0, lambda a: stand_with_board(a, nose_local))
    F.key_pose(arm, f1, lambda a: (stand_with_board(a, nose_local), F.turn(a, "head", "Y", 3)))
    board = F.skateboard(deck_rgb=DECK_RGB)
    for c in board.children:
        if c.name.startswith("board_deck"):
            c.data.materials.clear()
            c.data.materials.append(deck_mat())
    rot = Matrix(((0, 1, 0), (0, 0, 1), (1, 0, 0))).to_euler()
    board.rotation_euler = rot
    board.location = nose_world + Vector((0, 0.35, -4.3))
    F.teal_studio(floor_z=0.0)
    cam, cd, aim = F.camera(lens=35)
    F.key(cam, f0, location=(-2.5, -24, hgt * 0.58))
    F.key(cam, f1, location=(-2.0, -19, hgt * 0.6))
    aim.location = (-1.2, 0, hgt * 0.55)
    cd.dof.use_dof = True
    cd.dof.focus_distance = 18
    cd.dof.aperture_fstop = 5
    studio_lights((0, 0, hgt * 0.6))
    return hgt


def main():
    f0, f1 = RANGES[SHOT]
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    F.render_setup(samples=int(os.environ.get("SAMPLES", "20")))
    globals()["shot%d" % SHOT](f0, f1)
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = f0, f1
    if FR == "all":
        frames = range(f0, f1 + 1)
    elif FR == "mid":
        frames = [f0, (f0 + f1) // 2, f1]
    else:
        frames = [int(x) for x in FR.split(",")]
    F.render_frames(os.path.join(OUT, "shot%d" % SHOT), frames)


main()
