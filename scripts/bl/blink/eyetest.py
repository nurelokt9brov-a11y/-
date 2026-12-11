import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "sleep")); sys.path.insert(0, HERE)
argv = sys.argv; sys.argv = ["x"]
import sleep as S
import eyeball as EB
import bpy
from mathutils import Vector
from lib import Cam, reset
out = argv[1]; os.makedirs(out, exist_ok=True)
reset()
S.scene_setup(float(argv[2]) if len(argv) > 2 else 0.4, 24)
e = EB.Eyeball((0, 0, 1.25))
cam = Cam()
states = [
 ("open", dict(), 0.0, 0),
 ("half", dict(cover=0.5), 0.6, 0),
 ("gap", dict(gap=0.7, cdry=0.4), 0.0, 0),
 ("dry", dict(gap=1.0, sdry=1, cdry=1, red=0.5), 0.0, 0),
 ("crack", dict(gap=1.0, sdry=1, cdry=1, red=0.8, crack=1), 0.0, 1),
 ("cloud", dict(gap=1.0, sdry=1, cdry=1, red=1, crack=0.6, cloud=1), 0.0, 0),
]
for name, kw, lid, bac in states:
    base = dict(red=0, sdry=0, cdry=0, gap=0, cover=1, crack=0, cloud=0); base.update(kw)
    e.set(**base); e.set_lid(lid); e.set_bacteria(bac, 1.0)
    cam.set((0.25, -2.6, 1.45), (0, 0, 1.22), lens=50, fstop=11)
    bpy.context.scene.render.filepath = os.path.join(out, name + ".png")
    bpy.ops.render.render(write_still=True)
