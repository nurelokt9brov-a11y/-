"""TopVerse channel art renders (own 3D only): Kai portrait on alpha + street plate.

Usage: python3 -I scripts/tv_brand.py <mh_root> <out_dir> <kai|face|street>
"""
import math
import os
import sys

WHAT = sys.argv[3]
sys.argv = [sys.argv[0], sys.argv[1], sys.argv[2], "10"]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tv_ink as I  # noqa: E402

F, T, bpy, Vector = I.F, I.T, I.bpy, I.Vector
OUT = I.OUT
F.render_setup(samples=int(os.environ.get("SAMPLES", "48")))
sc = bpy.context.scene
for o in list(bpy.data.objects):
    if o.name in ("Cube", "Light", "Camera"):
        bpy.data.objects.remove(o)
sc.cycles.transparent_max_bounces = 64
sc.render.resolution_percentage = int(os.environ.get("PCT", "100"))
if WHAT in ("kai", "face"):
    EK = [(F.E + "mouth-corner-puller", 1.0), (F.E + "eyebrows-left-up", 0.45), (F.E + "eyebrows-right-up", 0.45)]
    arm, h = I.place_person("kai", (0, 0), math.radians(-14), EK)
    I.city_world()
    held = T.Held(I.marker_obj(), arm, "R")

    def body(a):
        F.turn(a, "head", "Z", 8)
        F.turn(a, "head", "Y", -5)
        F.turn(a, "spine03", "Z", -4)
    for f in (0, 2):
        sc.frame_set(f)
        F.key_pose(arm, f, lambda a, f=f: T.show_pose(a, f, h, held, x=-1.0 if WHAT == "face" else -1.15, y=-2.7, z=0.845 if WHAT == "face" else 0.80, body=lambda b: body(b)))
    held.finish(0, 2)
    cam, cd, aim = F.camera(lens=185 if WHAT == "face" else 75)
    cam.location = (-1.5, -26, h * 0.90)
    aim.location = (-0.55, 0, h * 0.905) if WHAT == "face" else (-0.35, 0, h * 0.845)
    I.lights((0, 0, h * 0.8), 0.5)
    sc.render.film_transparent = True
    sc.render.resolution_x = sc.render.resolution_y = 1500
else:
    wx = -5.2
    I.city_street(wx)
    I.city_world()
    root, top = I.truck()
    root.rotation_euler = (0, 0, math.radians(90))
    root.location = (wx + 62, 70, 0)
    bpy.context.view_layer.update()
    cam, cd, aim = F.camera(lens=30)
    cam.location = (wx + 22, -28, 13)
    aim.location = (wx + 44, 90, 24)
    I.smoke_cards(lambda f: root.matrix_world @ top, 0, 60, cam, n=90, life=60, drift=(-34, 20, 26), r0=1.8, r1=15, opacity=0.95, seed=5)
    sc.render.resolution_x, sc.render.resolution_y = 2560, 1440
sc.frame_set(40 if WHAT == "street" else 1)
sc.render.filepath = os.path.join(OUT, WHAT + ".png")
bpy.ops.render.render(write_still=True)
print("saved", sc.render.filepath)
