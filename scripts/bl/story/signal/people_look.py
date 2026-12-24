"""python3 people_look.py <p.blend> <out.png>: face front, face 3/4 laughing, whole body"""
import sys, os, math
BL, OUTP = sys.argv[1:3]; sys.argv = ["x"]; HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(HERE, q)) for q in ("", "..", "../../real")]
import bpy, numpy as np, film as F, power0 as P, toonkit as K
from mathutils import Vector
from PIL import Image
from people_face import face
bpy.ops.wm.open_mainfile(filepath=BL); sc = K.setup(640, 640, 6); rig = next(o for o in bpy.data.objects if o.type == "ARMATURE"); sp = eval(rig["spec"]); pre = "ct%d_" % sp["i"]
c = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(c); sc.camera = c; c.data.clip_start = .02; sc.world = bpy.data.worlds.new("w"); K.sky_flat(sc.world, "#c9c2cc"); s = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN")); s.data.energy = 3.3; sc.collection.objects.link(s); s.rotation_euler = Vector((.35, .80, -.55)).to_track_quat("-Z", "Y").to_euler()
P.pose_rig(rig, P.base_pose(), {}); rig.pose.bones["head"].scale = (1.12,) * 3; bpy.context.view_layer.update(); h = P.bone_w(rig, "head"); n = next(q for q in bpy.data.materials[pre + "face"].node_tree.nodes if q.type == "TEX_IMAGE"); ims = []; T = os.path.join(os.path.dirname(OUTP), "tex"); os.makedirs(T, exist_ok=True)
for i, (p, t, l, e) in enumerate(((h + Vector((.06, -1.0, .10)), h + Vector((0, 0, .075)), 70, {}), (h + Vector((-.70, -.75, .16)), h + Vector((0, 0, .075)), 70, dict(eyes="happy", mouth="laugh", brows="up")), (Vector((-1.0, -3.0, 1.2)), Vector((0, 0, h.z * .56)), 44, {}))):
    n.image = bpy.data.images.load(face(T, sp, **e)); c.location = p; c.rotation_euler = (t - p).to_track_quat("-Z", "Y").to_euler(); c.data.lens = l; q = OUTP[:-4] + "_%d" % i; K.render(q, 2); k = K.ink(np.load(q + "_buf.npz"), thick=8, inner=3, bg=2)[..., None]; im = np.asarray(Image.open(q + "_rgb.png").convert("RGB").resize((k.shape[1], k.shape[0]), Image.BICUBIC)).astype(float); ims.append(im * (1 - k) + np.array([28, 16, 38]) * k)
Image.fromarray(np.concatenate(ims, 1).astype("uint8")).resize((1920, 640), Image.LANCZOS).save(OUTP); print("LOOKOK")
