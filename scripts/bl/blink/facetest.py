import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "sleep")); sys.path.insert(0, HERE)
argv = sys.argv; sys.argv = ["x"]
import sleep as S
import leo as L
import bpy
from mathutils import Vector
from lib import Cam, reset
out = argv[1]; os.makedirs(out, exist_ok=True)
reset()
S.scene_setup(float(argv[2]), 24)
h, body, rig, eye = L.make_leo()
look = L.EyeLook(eye)
tears = L.Tears(body, eye)
cam = Cam()
h.pose(rig, **S.rest_arms())
hp = S.K.head_pt(rig)
for name, red, cloud, cry, face in [("full", 0, 0, 0, None), ("normal", 0, 0, 0, dict(eyeWide_=0.5)),
                                     ("red", 0.8, 0, 1, dict(eyeWide_=0.3, browInnerUp=0.6, eyeSquint_=0.3)),
                                     ("cloud", 1, 1, 0, dict(eyeWide_=0.3))]:
    look.set(red, cloud, cry)
    h.face_all(body, **(face or {}))
    tears.update(1.5, cry, 0.0)
    if name == "full":
        cam.set((0.2, -3.2, 1.1), (0, 0, 1.0), lens=35, fstop=11)
    else:
        tgt = hp + Vector((0, -0.08, 0.07))
        cam.set(tgt + Vector((0.03, -0.55, 0.0)), tgt, lens=50, fstop=4)
    bpy.context.scene.render.filepath = os.path.join(out, name + ".png")
    bpy.ops.render.render(write_still=True)
