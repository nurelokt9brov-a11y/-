"""Drawings for the cover: the hardest blow in the world lands on the hero's head, and he is only bored"""
from p4_face import *
CY0 = CY - 2.0


def build(need):
    build_gate(); wall_at(-1)


def bored(yaw, hd, look, tilt=0, roll=0, bl=.42):
    stand_pose(hero, 1, (0, CY0, 0), yaw, headw=1.0, kind="wait", hy=hd, hp=-8 + tilt); face(hero, eyes="calm", brows="calm", smile=.45, look=look, blink=bl)


def blow(hit, yaw, reach=.74, drop=.02, back=.10, brow=-1.6, jaw=.95, tilt=-2, head=12, look=(-.8, -1, -.25)):
    """he faces us, his right arm goes out sideways and the fist stops dead on the hero's head"""
    hit = Vector(hit); a = dict(head=head, tilt=tilt, low=2, wide=.6, side=-4, tw=8, gaze=Vector(look), brow=brow, jaw=jaw); champ_stand((2, CY0, 0), yaw, 1.0, **a); sh = P.bone_w(champ, "upperarm01.R"); pos = Vector((2, CY0, 0)) + hit + Vector((reach, back, drop)) - sh; champ_stand(tuple(pos), yaw, 1.0, **a); sh = P.bone_w(champ, "upperarm01.R"); d = (hit - sh).normalized(); f = P.fwd(yaw); arms(champ, yaw, (hit - d * .20, sh - up * .5 - f * .5, d, (up * .5 + f).normalized()), None); w = champ.pose.bones["wrist.R"]; w.matrix_basis = w.matrix_basis @ Matrix.Scale(1.45, 4); bpy.context.view_layer.update(); champ_eyes(Vector(look))


def side_blow(q):
    bored(8, -4, (.6, .1)); h = P.bone_w(hero, "head"); blow(h + Vector((.235, .04, .12)), -14, reach=.79, back=.62, drop=-.03, head=-16, look=(-1, -.75, -.22)); return base(cam=(h + Vector((.06, -1.72, -.14)), h + Vector((.36, 0, .035)), -5, 32))


SHOTS = [(0, s_(hero, champ), side_blow)]; END = 2
