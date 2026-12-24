"""Close-ups of every visible hand of a tv_medal shot (full-resolution crop round each wrist).
python3 -I tv_hand_check.py <mh_root> <out_dir> <shot> <offsets a,b>   ->  <out_dir>/hands_s<shot>.jpg"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
a = sys.argv
OFF = [int(x) for x in a[4].split(",")]
import tv_medal as M
from bpy_extras.object_utils import world_to_camera_view as W2C
from PIL import Image
bpy, sc = M.bpy, M.bpy.context.scene
M.F.render_setup(samples=10)
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.resolution_percentage = int(os.environ.get("PCT", "100"))
sc.cycles.use_adaptive_sampling, sc.cycles.adaptive_threshold = True, 0.06
sc.cycles.max_bounces = 3
for o in list(bpy.data.objects):
    if o.name in ("Cube", "Light", "Camera"): bpy.data.objects.remove(o)
f0, f1 = M.RANGES[M.SHOT]
getattr(M, "shot%d" % M.SHOT)(f0, f1)
sc.render.use_border = sc.render.use_crop_to_border = True
tiles = []
for off in OFF:
    sc.frame_set(f0 + off)
    for arm in [o for o in sc.objects if o.type == "ARMATURE"]:
        for s in ("R", "L"):
            pts = [arm.matrix_world @ arm.pose.bones[b + s].head for b in ("wrist.", "finger3-1.", "lowerarm02.")]
            q = [W2C(sc, sc.camera, p) for p in pts]
            if not (0 < q[1].x < 1 and 0 < q[1].y < 1 and q[1].z > 0): continue
            hw = 1.5 * abs((W2C(sc, sc.camera, pts[1] + sc.camera.matrix_world.to_3x3() @ M.Vector((1, 0, 0)))).x - q[1].x)
            hh = hw * 1080 / 1920
            r = sc.render
            r.border_min_x, r.border_max_x = max(0, q[1].x - hw), min(1, q[1].x + hw)
            r.border_min_y, r.border_max_y = max(0, q[1].y - hh), min(1, q[1].y + hh)
            r.filepath = os.path.join(M.OUT, "h%d_%d_%s%s.png" % (M.SHOT, off, arm.name, s))
            bpy.ops.render.render(write_still=True)
            tiles.append(Image.open(r.filepath).convert("RGB").resize((480, 480), Image.LANCZOS))
c = Image.new("RGB", (490 * len(tiles), 480))
for i, t in enumerate(tiles): c.paste(t, (i * 490, 0))
c.save(os.path.join(M.OUT, "hands_s%d.jpg" % M.SHOT)); print("tiles", len(tiles))
