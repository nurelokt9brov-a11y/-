"""Retarget a CMU motion-capture clip (BVH) onto the hero's MakeHuman rig and bake one loopable cycle.

Frame-alignment retarget: for every mapped bone a frame is built from joint positions (bone direction +
a side line: hips or shoulders) on both skeletons; the target bone is rotated so its rest frame lands on
the source frame. Rest-pose differences (T-pose vs A-pose) cancel out.

usage (Blender python): python3 mocap.py <clip.bvh> <out.json> [start_s end_s] [--cycle]
"""
import sys, os, json, math
sys.path.insert(0, os.path.dirname(__file__))
sys.argv = [sys.argv[0]] + sys.argv[1:]
ARGS = [a for a in sys.argv[1:] if a not in ("--cycle", "--face")]
CYCLE = "--cycle" in sys.argv
FACE = "--face" in sys.argv
import film  # noqa: E402  (sets sys.path for hero3 / human)
import bpy  # noqa: E402
from mathutils import Vector, Matrix, Quaternion  # noqa: E402
import hero3 as H  # noqa: E402

SIDES = ("L", "R")
SRC_SIDE = {"L": "Left", "R": "Right"}


def frame_of(p, s):
    y = p.normalized()
    x = (s - y * s.dot(y))
    if x.length < 1e-6:
        x = Vector((1, 0, 0)) - y * y.x
    x.normalize()
    z = x.cross(y)
    return Matrix((x, y, z)).transposed()  # columns x, y, z


def tgt_points(rig):
    b = rig.data.bones
    P = {}
    for s in SIDES:
        P["hip" + s] = b["upperleg01." + s].head_local
        P["knee" + s] = b["lowerleg01." + s].head_local
        P["ankle" + s] = b["foot." + s].head_local
        P["toe" + s] = b["foot." + s].tail_local
        P["sh" + s] = b["upperarm01." + s].head_local
        P["elbow" + s] = b["lowerarm01." + s].head_local
        P["wrist" + s] = b["wrist." + s].head_local
        P["hand" + s] = b["metacarpal3." + s].tail_local if "metacarpal3." + s in b else b["wrist." + s].tail_local
    P["pelvis"] = (P["hipL"] + P["hipR"]) / 2
    P["sp_low"] = b["spine03"].head_local
    P["sp_mid"] = b["spine01"].head_local
    P["neck"] = b["neck01"].head_local
    P["head"] = b["head"].head_local
    P["headtop"] = b["head"].tail_local
    return {k: Vector(v) for k, v in P.items()}


def src_points(arm):
    """world joint positions of the imported BVH armature at the current frame"""
    mw = arm.matrix_world
    pb = arm.pose.bones

    def h(n):
        return mw @ pb[n].head

    def t(n):
        return mw @ pb[n].tail
    P = {}
    for s in SIDES:
        S = SRC_SIDE[s]
        P["hip" + s] = h(S + "UpLeg")
        P["knee" + s] = h(S + "Leg")
        P["ankle" + s] = h(S + "Foot")
        P["toe" + s] = t(S + "ToeBase")
        P["sh" + s] = h(S + "Arm")
        P["elbow" + s] = h(S + "ForeArm")
        P["wrist" + s] = h(S + "Hand")
        P["hand" + s] = t(S + "Hand")
    P["pelvis"] = (P["hipL"] + P["hipR"]) / 2
    P["sp_low"] = h("Spine")
    P["sp_mid"] = h("Spine1")
    P["neck"] = h("Neck1") if "Neck1" in pb else h("Neck")
    P["head"] = h("Head")
    P["headtop"] = t("Head")
    return P


def recipes():
    hip = ("hipL", "hipR")
    sh = ("shL", "shR")
    r = {"root": (("pelvis", "sp_low"), hip),
         "spine03": (("sp_low", "sp_mid"), "avg"),
         "spine01": (("sp_mid", "neck"), sh),
         "neck01": (("neck", "head"), sh),
         "head": (("head", "headtop"), sh)}
    for s in SIDES:
        r["upperleg01." + s] = (("hip" + s, "knee" + s), hip)
        r["lowerleg01." + s] = (("knee" + s, "ankle" + s), hip)
        r["foot." + s] = (("ankle" + s, "toe" + s), hip)
        r["upperarm01." + s] = (("sh" + s, "elbow" + s), sh)
        r["lowerarm01." + s] = (("elbow" + s, "wrist" + s), sh)
        pass  # wrists stay relaxed (captured hand ends read as flexed, spread hands)
    return r


def frame_from(P, rec):
    (a, b), sec = rec
    p = P[b] - P[a]
    if sec == "avg":
        s = (P["hipL"] - P["hipR"]) + (P["shL"] - P["shR"])
    else:
        s = P[sec[0]] - P[sec[1]]
    return frame_of(p, s)


def solve(rig, Ps, RT):
    """local pose quaternions for every mapped bone, given source points Ps (already in the rig's space)"""
    bones = rig.data.bones
    rec = recipes()
    Ft = {n: frame_from(RT, rec[n]) for n in rec}
    Fs = {n: frame_from(Ps, rec[n]) for n in rec}
    Mr = {b.name: b.matrix_local.to_3x3() for b in bones}
    P = {}
    out = {}
    order = []

    def walk(b):
        order.append(b)
        for c in b.children:
            walk(c)
    for b in bones:
        if b.parent is None:
            walk(b)
    for b in order:
        n = b.name
        rest_rel = (Mr[b.parent.name].inverted() @ Mr[n]) if b.parent else Mr[n]
        base = (P[b.parent.name] @ rest_rel) if b.parent else rest_rel
        if n in rec:
            want = Fs[n] @ Ft[n].inverted() @ Mr[n]
            L = base.inverted() @ want
            q = L.to_quaternion()
            out[n] = q
            P[n] = base @ L
        else:
            P[n] = base
    return out


def main():
    bvh, outp = ARGS[0], ARGS[1]
    t0 = float(ARGS[2]) if len(ARGS) > 2 else None
    t1 = float(ARGS[3]) if len(ARGS) > 3 else None
    cycle = CYCLE
    bpy.ops.wm.read_factory_settings(use_empty=True)
    hero = H.Hero()
    rig = hero.rig
    RT = tgt_points(rig)
    before = set(bpy.data.objects)
    bpy.ops.import_anim.bvh(filepath=bvh, axis_forward="-Z", axis_up="Y", update_scene_fps=False, update_scene_duration=True)
    arm = [o for o in bpy.data.objects if o not in before and o.type == "ARMATURE"][0]
    act = arm.animation_data.action
    f0, f1 = [int(x) for x in act.frame_range]
    fps_src = 120.0
    sc = bpy.context.scene
    # sample at 60 Hz
    frames = list(range(f0, f1 + 1, 2))
    if t0 is not None:
        frames = [f for f in frames if t0 <= (f - f0) / fps_src <= t1]
    pts = []
    for f in frames:
        sc.frame_set(f)
        pts.append({k: v.copy() for k, v in src_points(arm).items()})
    # scale source to the hero (leg length) and face the walk toward -Y
    leg_s = sum(((p["hipL"] - p["kneeL"]).length + (p["kneeL"] - p["ankleL"]).length) for p in pts) / len(pts)
    leg_t = (RT["hipL"] - RT["kneeL"]).length + (RT["kneeL"] - RT["ankleL"]).length
    k = leg_t / leg_s
    d = pts[-1]["pelvis"] - pts[0]["pelvis"]
    d.z = 0
    yaw = math.atan2(d.x, -d.y) if d.length > 0.05 else 0.0  # rotate so motion goes to -Y
    if FACE:  # face -Y by the hips line of the first frame (for in-place moves: punches, jumps)
        sl = pts[0]["hipL"] - pts[0]["hipR"] + pts[0]["shL"] - pts[0]["shR"]
        sl.z = 0
        fw = Vector((-sl.y, sl.x, 0))  # left x up -> forward
        yaw = math.atan2(fw.x, -fw.y)
    Y = Matrix.Rotation(yaw, 3, "Z")
    o = pts[0]["pelvis"].copy()
    o.z = 0
    rp = [{kk: Y @ ((v - o) * k) for kk, v in p.items()} for p in pts]
    # cycle: two successive peaks of (left foot - right foot) along the walk direction
    res = {"fps": 60.0, "scale": k}
    if cycle:
        sig = [-(p["ankleL"].y - p["ankleR"].y) for p in rp]
        n = len(sig)
        peaks = [i for i in range(2, n - 2) if sig[i] == max(sig[i - 2:i + 3]) and sig[i] > 0.6 * max(sig)]
        mid = [i for i in peaks if 0.2 * n < i < 0.85 * n] or peaks
        a = mid[0]
        b = next(i for i in peaks if i > a + 10)
        rp = rp[a:b + 1]
        dist = -(rp[-1]["pelvis"].y - rp[0]["pelvis"].y)
        T = (b - a) / 60.0
        res.update(cycle_t=T, speed=dist / T)
        print("CYCLE", a, b, T, dist / T)
    # pelvis offset relative to straight-line motion (bob / sway), in rig space
    base0 = rp[0]["pelvis"]
    n = len(rp)
    res["frames"] = []
    for i, p in enumerate(rp):
        lin = base0 + (rp[-1]["pelvis"] - base0) * (i / max(1, n - 1)) if cycle else base0
        off = p["pelvis"] - lin
        off.z = p["pelvis"].z - RT["pelvis"].z
        q = solve(rig, p, RT)
        res["frames"].append({"q": {b: list(v) for b, v in q.items()}, "off": list(off)})
    json.dump(res, open(outp, "w"))
    print("SAVED", outp, len(res["frames"]))


main()
