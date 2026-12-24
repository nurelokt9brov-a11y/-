"""Grip close-ups: python3 -I tv_grip_lab.py <mh> <out>"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.argv = [sys.argv[0], sys.argv[1], sys.argv[2], "1"] + sys.argv[3:]
only = sys.argv[4:]
sys.argv = sys.argv[:4]
import tv_medal as M, tv_grip as G
T, F, bpy, Vector = M.T, M.F, M.bpy, M.Vector
from PIL import Image
sc = bpy.context.scene
F.render_setup(samples=10)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sc.render.resolution_x = sc.render.resolution_y = 420
M.I.city_world()
arm, h = M.I.place_person("kai", (0, 0), 0, M.HAPPY)
ph = M.phone(0); md = M.held_medal(0.62, 0, 1.45)
cam, cd, aim = F.camera(lens=50)
M.I.lights((0, 0, h * .75), 0.4)
P = {
 "show": ("R", "phone", (-2.9, -2.4, h * .70), *G.phone_f("R", (0.05, 0, 1), (0.1, -1, 0.05))),
 "low": ("R", "phone", (-2.4, -3.2, h * .56), *G.phone_f("R", (0.1, -.5, .8), (0.15, -.6, .8))),
 "fist": ("R", "fist", (-2.4, -2.9, h * .78), (0.35, -0.6, 0.5), (1, 0.4, 0)),
 "wave": ("R", "open", (-3.2, -1.0, h * 1.12), (-.2, -.1, 1), (0.1, -1, 0)),
 "offer": ("L", "open", (2.7, -2.7, h * .60), (0.45, -1, 0.1), (-0.3, -.35, 1)),
}
tiles = []
for n, (sd, g, W, f, p) in P.items():
    if only and n not in only: continue
    F.reset_pose(arm)
    s = G.natural(arm, sd, n, W, f, p); G.put(arm, sd, s)
    T.hang(arm, "L" if sd == "R" else "R", 0)
    ph.location = md.location = (0, 0, -50)
    if g == "phone":
        ph.rotation_mode = "QUATERNION"; X = G.phone_grip(arm, sd); ph.location = X.translation; ph.rotation_quaternion = X.to_quaternion()
    elif g == "fist":
        c, ax = G.fist(arm, sd); md.location = c - Vector((0, 0, 1.45))
    else: G.relaxed(arm, sd)
    T._upd()
    W_, f_, c_, p_ = T.frame(arm, sd); ctr = W_ + f_ * .6
    for v, (dx, dy, dz, dist) in enumerate(((-.12, -1, .05, 9), (-.8, -.6, .1, 9), (.9, -.45, .1, 9), (-.1, -1, .05, 24))):
        a = Vector(ctr) if v < 3 else Vector((0, 0, h * .72))
        aim.location = a; cam.location = a + Vector((dx, dy, dz)).normalized() * dist
        sc.render.filepath = os.path.join(M.OUT, "lab.png"); bpy.ops.render.render(write_still=True)
        tiles.append(Image.open(sc.render.filepath).convert("RGB"))
c = Image.new("RGB", (4 * 424, 424 * (len(tiles) // 4)))
for i, t in enumerate(tiles): c.paste(t, ((i % 4) * 424, i // 4 * 424))
c.save(os.path.join(M.OUT, "lab.jpg"))
