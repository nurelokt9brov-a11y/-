"""Thumbnail cutout: the hero alone on a transparent background, big shocked face.
usage: python3 thumb_hero.py <out.png> [variant]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import bpy
from mathutils import Vector
import world as W
import film as F
import hero3 as H3

out = sys.argv[1]
col = W.setup(1.0, 32)
sc = bpy.context.scene
sc.render.film_transparent = True
sc.render.line_thickness = 5.0
hero = W.make_hero(col)
rig = hero.rig
rig.location = (0, 0, 0)
rig.rotation_euler = (0, 0, math.radians(float(os.environ.get("YAW", "200"))))
pose = H3.relaxed()
# shocked: left hand raised to the cheek, right arm out pointing back over the shoulder
pose.update({
    "upperarm01__L": (float(os.environ.get("UX", "62")), 0, -float(os.environ.get("UZ", "28"))),
    "lowerarm01__L": (float(os.environ.get("LX", "125")), 0, float(os.environ.get("LZ", "15"))), "wrist__L": (0, 0, 10),
    "upperarm01__R": (25, 0, 32), "lowerarm01__R": (35, 0, -5), "wrist__R": (0, 0, -10),
    "neck01": (-4, 0, 0), "head": (-6, 6, 0), "spine05": (-3, 0, 0),
})
F.apply_pose(rig, pose)
bpy.context.view_layer.update()
hb = rig.pose.bones["head"]
hc = rig.matrix_world @ ((hb.head + hb.tail) / 2)
print("HEAD", hc)
if os.environ.get("IK"):
    from mathutils import Matrix
    rot = Matrix.Rotation(rig.rotation_euler.z, 3, "Z")
    dx, dz, dy = [float(x) for x in os.environ.get("IKOFF", "0.27,-0.12,-0.05").split(",")]
    tg = {}
    for sd, sg in (("L", 1), ("R", -1)):
        w = hc + rot @ Vector((sg * dx, dy, dz))
        pl = hc + rot @ Vector((sg * 0.9, 0.1, -0.8))
        tg[sd] = (w, pl, 1.0)
    F.hand_ik(rig, tg)
hero.face(eyes="wide", brows="up", mouth=float(os.environ.get("MOUTH", "0.8")), look=(0.0, 0.0))
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
sc.collection.objects.link(cam)
sc.camera = cam
cam.data.lens = float(os.environ.get("LENS", "50"))
cp = Vector([float(x) for x in os.environ.get("CP", "0.6,-2.6,1.45").split(",")])
tp = Vector([float(x) for x in os.environ.get("TP", "0,0,1.25").split(",")])
cam.location = cp
cam.rotation_euler = (tp - cp).to_track_quat("-Z", "Y").to_euler()
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
