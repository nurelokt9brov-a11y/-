"""Jerk check without rendering: python3 -I tv_motion_check.py <mh> <out> <shot>. Prints the worst wrist/hand jumps."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tv_medal as M
bpy, sc = M.bpy, M.bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
M.F.render_setup(samples=1); f0, f1 = M.RANGES[M.SHOT]
getattr(M, "shot%d" % M.SHOT)(f0, f1)
M.T.light_view(True)
arms = [o for o in sc.objects if o.type == "ARMATURE"]
tr = {}
for f in range(f0, f1 + 1):
    sc.frame_set(f)
    for a in arms:
        for s in "RL":
            m = a.matrix_world @ a.pose.bones["wrist." + s].matrix
            tr.setdefault((a.name, s), []).append((m.translation.copy(), m.to_quaternion()))
for k, v in tr.items():
    sp = [(v[i + 1][0] - v[i][0]).length for i in range(len(v) - 1)]
    ro = [math.degrees(v[i + 1][1].rotation_difference(v[i][1]).angle) for i in range(len(v) - 1)]
    ro = [min(r, 360 - r) for r in ro]
    ac = [(v[i + 1][0] - 2 * v[i][0] + v[i - 1][0]).length for i in range(1, len(v) - 1)]
    print("MOVE shot%d %s speed %.2f@%d accel %.2f@%d turn %.0f@%d" % (M.SHOT, k, max(sp), sp.index(max(sp)), max(ac), ac.index(max(ac)) + 1, max(ro), ro.index(max(ro))))
