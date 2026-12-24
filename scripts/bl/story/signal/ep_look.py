"""quick character sheet: python3 ep_look.py <blend> <outprefix> <rigname>"""
import sys, os
CH, OP, NM = sys.argv[1:4]; sys.argv = ["x", CH, OP, "960"]
from ep_cast import *
r_ = bpy.data.objects[NM]
for o in bpy.data.objects:
    if o.type == "ARMATURE" and o is not r_:
        hide(o)
cam_new(); sun((.35, .80, -.55)); d = P.base_pose(); pose(r_, (0, 0, 0), 0, d, headw=1.26); mesh("fl", [(-3, -3, 0), (3, -3, 0), (3, 3, 0), (-3, 3, 0)], [(0, 1, 2, 3)], M("#b8a0a0")); h = P.bone_w(r_, "head"); bpy.data.scenes[0].eevee.taa_render_samples = 6
ims = []
for i, (p, t, l) in enumerate(((h + Vector((.25, -.95, .08)), h + Vector((0, 0, .05)), 50), (Vector((-.8, -2.6, .9)), Vector((0, 0, .58)), 48))):
    aim(p, t, 0, l); K.render(OP + str(i), 2); im = np_ = None
    import numpy as np
    im = np.asarray(Image.open(OP + "%d_rgb.png" % i).convert("RGB")).astype(float); k = K.ink(np.load(OP + "%d_buf.npz" % i), thick=6, inner=2.6, bg=1.6)[..., None]; g = (im[..., 1] - im[..., [0, 2]].max(2) > 150)[..., None]; im = np.where(g, 215, im); ims.append(im * (1 - k) + np.array([28, 16, 38]) * k)
Image.fromarray(np.concatenate(ims, 1).astype("uint8")).save(OP + ".png"); print("LOOKOK")
