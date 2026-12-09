"""pose grid: Mark reaching to the panel with the left arm"""
import sys, os, importlib.util, math
import bpy
HERE = os.path.dirname(os.path.abspath(__file__))
sys.argv = [sys.argv[0], "x", "0"] + sys.argv[1:]
spec = importlib.util.spec_from_file_location("E", os.path.join(HERE, "elev.py"))
E = importlib.util.module_from_spec(spec); spec.loader.exec_module(E)
out = sys.argv[3]
E.reset()
E.lift_setup(0.35, 8)
cab = E.Cabin("A"); cab.set_doors(1.0)
h, body, rig = E.P.person("mark")
rig.location = (E.MARK_AT[0], E.MARK_AT[1], E.FL)
rig.rotation_euler = (0, 0, math.radians(32))
cam = E.Cam()
cam.set((-0.5, 0.1, 1.75), (0.4, 0.6, 1.3), lens=22, fstop=11)
cab.set_doors(0.0)
grid = [(30, 0, 10, -20, 0, 0), (50, 0, 10, -20, 0, 0), (60, 0, 0, -10, 0, 0), (45, 0, 25, -15, 0, 0),
        (55, 20, 10, -15, 0, 0), (55, -20, 10, -15, 0, 0), (40, 0, 10, 20, 0, 0), (70, 0, 5, -5, 0, 0)]
for i, (a, b, c, d, e, f) in enumerate(grid):
    p = E.rest_arms({"upperarm01__L": (a, b, c), "lowerarm01__L": (d, e, f)})
    h.pose(rig, **p)
    bpy.context.scene.render.filepath = os.path.join(out, f"g{i}.png")
    bpy.ops.render.render(write_still=True)
