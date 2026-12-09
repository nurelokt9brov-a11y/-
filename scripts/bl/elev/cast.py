"""cast test for the elevator short: Mark, young dad, young mom side by side"""
import sys, os, importlib.util, math
import bpy
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("S", os.path.join(HERE, "..", "sleep", "sleep.py"))
S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
from mathutils import Vector
import elev_people as P

S.reset()
S.scene_setup(0.5, 16)
cam = S.Cam()
for i, kind in enumerate(("mark", "dad", "mom")):
    h, body, rig = P.person(kind)
    rig.location = ((i - 1) * 0.75, 0, 0)
    h.pose(rig, **S.rest_arms())
    h.face_all(body, mouthSmile_=0.3)
cam.set((0, -3.6, 1.3), (0, 0, 1.1), lens=35, fstop=11, t=0)
bpy.context.scene.render.resolution_x = 1600
bpy.context.scene.render.resolution_y = 1000
bpy.context.scene.render.resolution_percentage = 60
bpy.context.scene.render.filepath = sys.argv[1]
bpy.ops.render.render(write_still=True)
