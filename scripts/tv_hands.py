"""Hands that really hold things (own code): 2-bone arm IK, palm orientation, fingers wrapped
around a cylinder and a writing (tripod) grip. All vectors are WORLD space unless noted.
"""
import math

import ep6_film as F

bpy = F.bpy
from mathutils import Matrix, Quaternion, Vector  # noqa: E402

FLESH = 0.085  # half thickness of a finger (scene units, 1 = 10 cm)
PALM = 0.16    # bone plane of the hand -> palm skin
FINGERS = (2, 3, 4, 5)


def _upd():
    bpy.context.view_layer.update()


def rot_about(arm, bone, axis_w, ang):
    """Rotate a bone about its own head around a world axis (radians)."""
    pb = arm.pose.bones[bone]
    ax = (arm.matrix_world.to_3x3().inverted() @ Vector(axis_w)).normalized()
    p = pb.head.copy()
    pb.matrix = Matrix.Translation(p) @ Matrix.Rotation(ang, 4, ax) @ Matrix.Translation(-p) @ pb.matrix
    pb.scale = (1, 1, 1)  # hundreds of small turns must not accumulate scale
    _upd()


def ik(arm, side, target, pole):
    """Wrist exactly on `target`, elbow bent toward the direction `pole`. Returns the miss (0 = reached)."""
    w = arm.matrix_world
    pb = arm.pose.bones
    inv3 = w.to_3x3().inverted()
    for _ in range(3):  # shoulder deforms a bit, so converge
        s = w @ pb["upperarm01." + side].head
        l1 = pb["upperarm01." + side].length + pb["upperarm02." + side].length
        l2 = pb["lowerarm01." + side].length + pb["lowerarm02." + side].length
        d = Vector(target) - s
        L = min(d.length, (l1 + l2) * 0.985)
        u = d.normalized()
        pv = Vector(pole) - u * Vector(pole).dot(u)
        pv.normalize()
        ca = (l1 * l1 + L * L - l2 * l2) / (2 * l1 * L)
        ca = max(-1.0, min(1.0, ca))
        el = s + u * l1 * ca + pv * l1 * math.sqrt(1 - ca * ca)
        for b in ("upperarm01.", "upperarm02."):
            F.aim_bone(arm, b + side, inv3 @ (el - s))
        el2 = w @ pb["lowerarm01." + side].head
        for b in ("lowerarm01.", "lowerarm02."):
            F.aim_bone(arm, b + side, inv3 @ (Vector(target) - el2))
    return ((w @ pb["wrist." + side].head) - Vector(target)).length


def frame(arm, side):
    """(wrist, f, c, p): f wrist->knuckles, c index->pinky, p out of the palm."""
    w, pb = arm.matrix_world, arm.pose.bones
    W = w @ pb["wrist." + side].head
    k = [w @ pb["finger%d-1.%s" % (i, side)].head for i in FINGERS]
    f = (sum(k, Vector()) / 4 - W).normalized()
    c = k[3] - k[0]
    c = (c - f * c.dot(f)).normalized()
    p = c.cross(f) if side == "L" else f.cross(c)  # checked on the mesh: thumb and curl lie on +p
    return W, f, c, p


def orient(arm, side, f, p):
    """Turn the hand so the fingers run along f and the palm looks along p; the forearm shares the twist."""
    f = Vector(f).normalized()
    p = Vector(p)
    p = (p - f * p.dot(f)).normalized()
    w, pb = arm.matrix_world, arm.pose.bones
    # forearm twist first (as a real radius/ulna does)
    ax = (w.to_3x3() @ (pb["lowerarm02." + side].tail - pb["lowerarm02." + side].head)).normalized()
    p0 = frame(arm, side)[3]
    a0, a1 = p0 - ax * p0.dot(ax), p - ax * p.dot(ax)
    tw = 0.0
    if a0.length > 0.2 and a1.length > 0.2:
        a0.normalize(), a1.normalize()
        tw = math.atan2(ax.dot(a0.cross(a1)), a0.dot(a1))
        rot_about(arm, "lowerarm01." + side, ax, tw * 0.35)
        rot_about(arm, "lowerarm02." + side, ax, tw * 0.4)
    _, f0, c0, p0 = frame(arm, side)
    M0 = Matrix((f0, p0, f0.cross(p0))).transposed()
    M1 = Matrix((f, p, f.cross(p))).transposed()
    q = (M1 @ M0.inverted()).to_quaternion()
    rot_about(arm, "wrist." + side, q.axis, q.angle)
    return math.degrees(tw), math.degrees(q.angle)  # forearm twist, wrist bend: keep both human


def _line_dist(x, o, d):
    v = x - o
    return (v - d * v.dot(d)).length


def wrap(arm, side, o, d, r):
    """Curl every finger until its phalanges lie on the cylinder (axis point o, direction d, radius r)."""
    w, pb = arm.matrix_world, arm.pose.bones
    d = Vector(d).normalized()
    _, f, c, p = frame(arm, side)
    ax = f.cross(p)  # + turns f toward p = curl
    R = r + FLESH
    for i in FINGERS:
        for j in (1, 2, 3):
            n = "finger%d-%d.%s" % (i, j, side)
            h, t = w @ pb[n].head, w @ pb[n].tail
            best = None
            for a in range(-15, 101, 3):
                tt = h + Matrix.Rotation(math.radians(a), 3, ax) @ (t - h)
                mid = (h + tt) / 2
                if _line_dist(mid, o, d) < R * 0.93 or _line_dist(tt, o, d) < R * 0.93:
                    continue
                e = _line_dist(tt, o, d) + 0.001 * a
                if best is None or e < best[0]:
                    best = (e, a)
            if best:
                rot_about(arm, n, ax, math.radians(best[1]))
    # thumb closes from the other side
    for j in (1, 2, 3):
        n = "finger1-%d.%s" % (j, side)
        h, t = w @ pb[n].head, w @ pb[n].tail
        best = None
        for ax_ in (ax, f, c, -f, -c):
            for a in range(0, 61, 5):
                tt = h + Matrix.Rotation(math.radians(a), 3, ax_) @ (t - h)
                if min(_line_dist(tt, o, d), _line_dist((h + tt) / 2, o, d)) < R * 0.97:
                    continue
                e = _line_dist(tt, o, d) + 0.003 * a
                if best is None or e < best[0]:
                    best = (e, a, ax_)
        if best:
            rot_about(arm, n, best[2], math.radians(best[1]))


def hold_cylinder(arm, side, at, d, r, palm, fdir, pole):
    """Close the hand around a cylinder at point `at` (axis d, radius r). palm = where the palm looks."""
    d = Vector(d).normalized()
    p = Vector(palm)
    p = (p - d * p.dot(d)).normalized()
    f = Vector(fdir)
    f = (f - d * f.dot(d) - p * f.dot(p)).normalized()
    info = None
    pb = arm.pose.bones
    klen = pb["metacarpal2." + side].length + pb["metacarpal2." + side].head.__sub__(pb["wrist." + side].head).length
    wr = Vector(at) - p * (r + PALM) - f * klen * 0.86
    miss = ik(arm, side, wr, pole)
    info = orient(arm, side, f, p)
    wrap(arm, side, Vector(at), d, r)
    return miss, info


PEN = {}  # cached local finger rotations of the writing grip, per side


def pen_grip(arm, side, r=0.16):
    """Tripod grip: index and thumb pinch the pen, the middle finger supports it, the rest curl."""
    pb, w = arm.pose.bones, arm.matrix_world
    names = ["finger%d-%d.%s" % (i, j, side) for i in range(1, 6) for j in (1, 2, 3)]
    key = (arm.name.split(".")[0], side)
    if key not in PEN:
        _, f, c, p = frame(arm, side)
        ax = f.cross(p)
        for i, angs in ((2, (42, 38, 12)), (3, (52, 48, 25)), (4, (66, 66, 40)), (5, (72, 72, 45))):
            for j, a in enumerate(angs, 1):
                rot_about(arm, "finger%d-%d.%s" % (i, j, side), ax, math.radians(a))
        it = w @ pb["finger2-3." + side].tail
        # thumb tip goes to the other side of the pen: random search over its three joints
        import random
        rnd = random.Random(3)
        base = {n: pb[n].rotation_quaternion.copy() for n in names[:3]}
        tgt = it - c * (2 * r + 2 * FLESH) * 0.72 + p * 0.10 - f * 0.12
        cur, best = [0.0] * 5, 1e9

        def put(v):
            for n in names[:3]:
                pb[n].rotation_quaternion = base[n]
            _upd()
            rot_about(arm, names[0], ax, v[0])
            rot_about(arm, names[0], f, v[1])
            rot_about(arm, names[0], c.cross(ax) if abs(c.dot(ax)) < 0.9 else p, v[2])
            rot_about(arm, names[1], ax, v[3])
            rot_about(arm, names[2], ax, v[4])
            return ((w @ pb[names[2]].tail) - tgt).length + 0.03 * sum(x * x for x in v)
        for k in range(260):
            s = 0.5 if k < 120 else 0.12
            v = [max(-0.9, min(0.9, x + rnd.gauss(0, s))) for x in cur]
            e = put(v)
            if e < best:
                best, cur = e, v
        put(cur)
        PEN[key] = {n: pb[n].rotation_quaternion.copy() for n in names}
        print("pen grip %s: thumb miss %.3f" % (key, best))
    for n in names:
        pb[n].rotation_quaternion = PEN[key][n]
    _upd()


def pen_axis(arm, side):
    """(pinch point, direction toward the tip) of a pen lying in the tripod grip."""
    w, pb = arm.matrix_world, arm.pose.bones
    pinch = ((w @ pb["finger2-3." + side].tail) + (w @ pb["finger1-3." + side].tail)) / 2
    web = ((w @ pb["finger2-1." + side].head) + (w @ pb["finger1-2." + side].head)) / 2
    _, f, c, p = frame(arm, side)
    web = web - p * 0.10 - c * 0.10  # the pen lies on top of the web, not inside it
    return pinch, (pinch - web).normalized()


def write_at(arm, side, tip, f, palm, pole, reach_out=0.42):
    """Pen tip exactly on `tip`: solve the wrist, then return (pen origin on the pinch, direction)."""
    tip = Vector(tip)
    wr = tip - Vector(f).normalized() * 1.5
    for _ in range(4):
        ik(arm, side, wr, pole)
        info = orient(arm, side, f, palm)
        pen_grip(arm, side)
        pinch, d = pen_axis(arm, side)
        err = tip - (pinch + d * reach_out)
        if err.length < 0.01:
            break
        wr = wr + err
    pinch, d = pen_axis(arm, side)
    return pinch, d, (tip - (pinch + d * reach_out)).length, info


def loc(arm, v):
    """Character-local direction (x = their left, -y = forward, z = up) -> world."""
    return arm.matrix_world.to_3x3() @ Vector(v)


def at(arm, x, y, z):
    """World point: x, y in the character's frame, z = height above the floor."""
    p = Vector((arm.location.x, arm.location.y, 0)) + loc(arm, (x, y, 0))
    p.z = z
    return p


def curl(arm, side, k):
    """Loose natural finger curl, a bit more toward the little finger."""
    _, f, c, p = frame(arm, side)
    ax = f.cross(p)
    for i in FINGERS:
        for j, a in enumerate((28, 34, 20), 1):
            rot_about(arm, "finger%d-%d.%s" % (i, j, side), ax, math.radians(a * k * (0.85 + 0.1 * (i - 2))))


def hand_to(arm, side, target, f, palm, pole, fingers=0.4):
    """Wrist on a world point, hand oriented in the character's frame."""
    ik(arm, side, target, loc(arm, pole))
    info = orient(arm, side, loc(arm, f), loc(arm, palm))
    curl(arm, side, fingers)
    return info


def hang(arm, side, t=0.0):
    """Arm hangs loose beside the thigh, swinging a little."""
    s = 1 if side == "L" else -1
    d = 0.10 * math.sin(t)
    for b, v in (("upperarm01.", (0.17 * s, 0.03 + d, -1)), ("upperarm02.", (0.15 * s, 0.03 + d, -1)),
                 ("lowerarm01.", (0.05 * s, -0.24 + d, -1)), ("lowerarm02.", (0.05 * s, -0.24 + d, -1))):
        F.aim_bone(arm, b + side, v)
    orient(arm, side, loc(arm, (-0.02 * s, -0.2, -1)), loc(arm, (-s, 0.35, 0)))
    curl(arm, side, 0.95)


def blend(arm, fa, fb, u):
    """Pose = slerp(fa, fb, u): smooth change from one action to another."""
    u = max(0.0, min(1.0, u))
    u = u * u * (3 - 2 * u)
    if u <= 0 or u >= 1:
        (fa if u <= 0 else fb)(arm)
        return
    fa(arm)
    q = {b.name: b.rotation_quaternion.copy() for b in arm.pose.bones}
    F.reset_pose(arm)
    fb(arm)
    for b in arm.pose.bones:
        b.rotation_quaternion = q[b.name].slerp(b.rotation_quaternion, u)
    _upd()


class Held:
    """An object carried by a hand: stored relative to the wrist, so it can never drift out of the grip."""

    def __init__(self, obj, arm, side, axis="Z"):
        self.o, self.a, self.s, self.ax, self.rec = obj, arm, side, axis, {}
        obj.rotation_mode = "QUATERNION"

    def _wrist(self):
        return self.a.matrix_world @ self.a.pose.bones["wrist." + self.s].matrix

    def put(self, f, origin, d):
        q = Vector(d).normalized().to_track_quat(self.ax, "Y" if self.ax == "Z" else "Z")
        self.rec[f] = self._wrist().inverted() @ (Matrix.Translation(origin) @ q.to_matrix().to_4x4())

    def finish(self, f0, f1):
        ks = sorted(self.rec)
        light_view(True)
        for f in range(f0, f1 + 1):
            bpy.context.scene.frame_set(f)
            a = max([k for k in ks if k <= f], default=ks[0])
            b = min([k for k in ks if k >= f], default=ks[-1])
            u = 0 if a == b else (f - a) / (b - a)
            A, B = self.rec[a], self.rec[b]
            M = Matrix.LocRotScale(A.to_translation().lerp(B.to_translation(), u),
                                   A.to_quaternion().slerp(B.to_quaternion(), u), None)
            W = self._wrist() @ M
            F.key(self.o, f, location=W.to_translation(), rotation_quaternion=W.to_quaternion())
        light_view(False)


_hidden = []


def light_view(on):
    """Only skeletons and empties stay live while posing - everything heavy is out of the depsgraph."""
    global _hidden
    if on and not _hidden:
        _hidden = [o for o in bpy.context.scene.objects if o.type not in ("ARMATURE", "EMPTY", "CAMERA") and not o.hide_viewport]
        for o in _hidden:
            o.hide_viewport = True
    elif not on:
        for o in _hidden:
            o.hide_viewport = False
        _hidden = []


# ---- marker actions shared by the shots ----
TIP = 0.86 * 1.25  # marker origin -> tip


def draw_pose(arm, f, tip, held, body=None):
    """Writes with the pen tip exactly on `tip` (world); the free arm hangs."""
    if body:
        body(arm)
    hang(arm, "L", f / 9.0)
    _, d, miss, _ = write_at(arm, "R", tip, loc(arm, (0.25, -1, 0.25)), loc(arm, (0.75, 0.1, -0.65)),
                             loc(arm, (-0.7, 0.2, -1)))
    held.put(f, Vector(tip) - d * TIP, d)
    return miss


def show_pose(arm, f, h, held, x=-1.0, y=-2.7, z=0.74, tilt=(0.12, -0.12, 1), body=None):
    """Holds the marker upright in the fist and presents it."""
    if body:
        body(arm)
    hang(arm, "L", f / 9.0)
    d = loc(arm, tilt).normalized()
    p = at(arm, x, y, h * z)
    hold_cylinder(arm, "R", p, d, 0.16, loc(arm, (1, 0.25, 0)), loc(arm, (0.25, -1, 0.1)), loc(arm, (-0.5, 0.4, -1)))
    held.put(f, p + d * 0.45, d)
