"""The Champion as an actor: proud stance, a pointing hand, eyes and heavy brows"""
from stage import *
EYE_ = {}


def champ_eyes(d=None):
    for sg in (1, -1):
        w, i = bpy.data.objects["ch_eye_w%d" % sg], bpy.data.objects["ch_eye_i%d" % sg]; EYE_.setdefault(sg, i.matrix_local.copy()); i.matrix_local = EYE_[sg]
        if d is not None:
            bpy.context.view_layer.update(); c = w.matrix_world.translation; p = i.matrix_world.translation; l = (p - c).length; q = (p - c).normalized().lerp(d.normalized(), .30).normalized(); m = i.matrix_world.copy(); m.translation = c + q * l; i.matrix_world = m


def brows(k=1.0, out=.004):
    for sg in (1, -1):
        cu = bpy.data.objects["ch_brow%d" % sg].data; n = len(cu.splines[0].points)
        if "b" not in cu:
            cu["b"] = [c for q in cu.splines[0].points for c in q.co[:3]]
        q = list(cu["b"])
        for j, p in enumerate(cu.splines[0].points):
            u = j / (n - 1); p.co = (q[3 * j], q[3 * j + 1] - .004 * k, q[3 * j + 2] + k * (-.023 * (1 - u) + out * u), 1)


def champ_stand(pos, yaw, t, head=0, tilt=6, brow=1.0, gaze=None, point=0.0, at=None, low=0.0, scale=1.3):
    """point 0..1 raises the right hand towards `at`"""
    b = math.sin(t * 2.4)
    for pb in champ.pose.bones:
        pb.matrix_basis = Matrix()
    champ.scale = (scale,) * 3; P.place(champ, tuple(pos), yaw); d = P.base_pose(); P.fist(d, "L"); P.fist(d, "R", 1 - .0 * point)
    if point > .3:
        for j in (1, 2, 3):
            d["finger2-%d__R" % j] = (4, 0, 0)
    d["upperleg01__L"], d["lowerleg01__L"], d["foot__L"] = (-9, 0, -13), (8, 0, 0), (0, 0, 0); d["upperleg01__R"], d["lowerleg01__R"], d["foot__R"] = (5, 0, 13), (7, 0, 0), (-9, 0, 0)
    d["spine05"] = (-3 + low, 0, 0); d["spine03"] = (-5 - 1.6 * b + low, 0, 4); d["spine02"] = (-2, 0, 3); d["spine01"] = (-1.2 * b, 0, 0); d["neck01"] = (6, 0, 0); d["head"] = (tilt + .8 * b, 0, 0); P.pose_rig(champ, d, {}); S.ground(champ, pos[2]); bpy.context.view_layer.update()
    f, s_ = P.fwd(yaw), P.side_r(yaw); tg = {}; k = scale / 1.3
    for sd, sg in (("R", 1), ("L", -1)):
        sh = P.bone_w(champ, "upperarm01." + sd); tg[sd] = (sh + (s_ * sg * (.21 + .012 * b) - up * (.63 - .012 * b) + f * .12) * k, sh + (s_ * sg * .9 - up * .35 - f * .7) * k)
    if point:
        sh = P.bone_w(champ, "upperarm01.R"); q = (Vector(at) - sh).normalized() if at else f; tg["R"] = (tg["R"][0].lerp(sh + q * .64 * k, point), tg["R"][1].lerp(sh + (s_ * .6 - up * .9) * k, point))
    F.hand_ik(champ, tg); S.turn(champ, "head", Matrix.Rotation(R(head), 3, "Z")); bpy.context.view_layer.update(); champ_eyes(gaze if gaze is not None else f * .8 - up * .35); brows(brow); bpy.context.view_layer.update(); return f, s_


def ctop():
    return P.bone_w(champ, "head") + up * .33
