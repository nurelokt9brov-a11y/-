"""ep6 shot 1 (0.00-2.26 s, frames 0-67): Kai rides a skateboard toward camera,
brakes and looks down at the board ("This skateboard used to kill sea turtles").

Usage: python3 -I scripts/ep6_shot1.py <mh_root> <out_dir> [frames e.g. 0,34,66 or all]
"""
import math
import os
import sys

MH, OUT = sys.argv[1], sys.argv[2]
FR = sys.argv[3] if len(sys.argv) > 3 else "0,34,66"
sys.argv = [sys.argv[0], MH, OUT, "x"]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ep6_film as F  # noqa: E402

H, bpy = F.H, F.bpy
from mathutils import Vector  # noqa: E402

LAST = 67


def ride(arm, lean=0.0, arms_up=0.0, look_down=0.0, crouch=1.0):
    """Sideways stance on a board that runs along the rig's X axis."""
    a = F.aim_bone
    for s, x in (("L", 1), ("R", -1)):
        a(arm, "upperleg01." + s, (0.34 * x, -0.32 * crouch, -1))
        a(arm, "upperleg02." + s, (0.34 * x, -0.32 * crouch, -1))
        a(arm, "lowerleg01." + s, (0.22 * x, 0.30 * crouch, -1))
        a(arm, "lowerleg02." + s, (0.22 * x, 0.30 * crouch, -1))
        a(arm, "foot." + s, (0.15 * x, -1, -0.25))
        a(arm, "upperarm01." + s, (1.0 * x, -0.25, -0.75 + arms_up))
        a(arm, "upperarm02." + s, (1.0 * x, -0.25, -0.75 + arms_up))
        a(arm, "lowerarm01." + s, (1.0 * x, -0.45, -0.35 + arms_up * 0.8))
        a(arm, "lowerarm02." + s, (1.0 * x, -0.45, -0.35 + arms_up * 0.8))
    F.turn(arm, "spine03", "X", -6 + lean)
    F.turn(arm, "spine01", "Z", 22)
    F.turn(arm, "neck01", "Z", 25)
    F.turn(arm, "head", "Z", 30)
    if look_down:
        F.turn(arm, "neck01", "Y", look_down * 0.6)
        F.turn(arm, "head", "Y", look_down)


def main():
    rec = F.kai_recipe([
        (F.E + "mouth-corner-puller", 0.4),
        (F.E + "eyebrows-left-up", 0.35),
        (F.E + "eyebrows-right-up", 0.35),
        (F.E + "eye-left-opened-up", 0.25),
        (F.E + "eye-right-opened-up", 0.25),
    ])
    foot, top = H.build(rec, OUT)
    arm = bpy.data.objects["rig"]
    for o in bpy.data.objects:
        if o.type == "MESH":
            o.parent = arm
    F.render_setup(samples=int(os.environ.get("SAMPLES", "20")))

    # sole height under the riding pose -> stand the rig on the board
    F.reset_pose(arm)
    ride(arm)
    ank = min((arm.matrix_world @ arm.pose.bones["foot." + s].head).z for s in "LR")
    sole = ank - 0.75
    board_top = 1.0
    rig_z = board_top - sole

    board = F.skateboard()
    F.teal_studio(floor_z=0.0)

    # path: toward camera along -Y, brake to a stop
    yaw = -math.pi / 2
    path = [(0, 30.0), (38, 8.0), (50, 2.5), (58, 0.6), (LAST, 0.0)]
    for f, y in path:
        F.key(arm, f, location=(0, y, rig_z), rotation_euler=(0, 0, yaw))
        F.key(board, f, location=(0, y, board_top), rotation_euler=(0, 0, yaw))
    # small nose lift while braking (tail drag)
    F.key(board, 44, rotation_euler=(0, 0, yaw))
    F.key(board, 52, rotation_euler=(math.radians(-5), 0, yaw))
    F.key(board, 60, rotation_euler=(0, 0, yaw))

    F.key_pose(arm, 0, lambda a: ride(a))
    F.key_pose(arm, 36, lambda a: ride(a, crouch=1.1))
    F.key_pose(arm, 48, lambda a: ride(a, lean=10, arms_up=0.5, crouch=1.25))
    F.key_pose(arm, 58, lambda a: ride(a, lean=4, arms_up=0.15, look_down=20, crouch=0.9))
    F.key_pose(arm, LAST, lambda a: ride(a, lean=2, arms_up=0.1, look_down=28, crouch=0.85))
    F.ease_all(arm)
    F.ease_all(board)

    cam, cd, aim = F.camera(lens=24)
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = 2.8
    cd.dof.focus_object = aim
    chest = rig_z + (top - foot) * 0.6
    hgt = top - foot
    F.key(cam, 0, location=(-7.0, -6.0, 4.0))
    F.key(cam, 38, location=(-9.0, -15.0, 6.0))
    F.key(cam, LAST, location=(-7.0, -16.0, 13.0))
    F.key(aim, 0, location=(0, 30.0, rig_z + hgt * 0.42))
    F.key(aim, 38, location=(0, 8.0, rig_z + hgt * 0.36))
    F.key(aim, LAST, location=(0, 0.0, rig_z + hgt * 0.15))
    F.ease_all(cam)
    F.ease_all(aim)

    tgt = bpy.data.objects.new("light_tgt", None)
    tgt.location = (0, 0, chest)
    bpy.context.scene.collection.objects.link(tgt)
    F.area_light("key", (-22, -26, 30), 26000, 10, tgt, (1, 0.95, 0.88))
    F.area_light("fill", (20, -18, 12), 9000, 14, tgt, (0.85, 0.95, 1))
    F.area_light("rim", (8, 30, 26), 16000, 8, tgt, (0.85, 1, 1))

    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 0, LAST
    frames = range(0, LAST + 1) if FR == "all" else [int(x) for x in FR.split(",")]
    F.render_frames(os.path.join(OUT, "shot1"), frames)


main()
