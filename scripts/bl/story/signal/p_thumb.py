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


def crossed(yaw, t=1.0, **a):
    """he stands over the small one, arms folded, and looks down on him"""
    champ_stand((0, CY0, 0), yaw, t, **a); f, s = P.fwd(yaw), P.side_r(yaw); sR, sL = P.bone_w(champ, "upperarm01.R"), P.bone_w(champ, "upperarm01.L"); c = (sR + sL) / 2
    arms(champ, yaw, (c - s * .05 + f * .38 - up * .36, sR + s * .8 - up * .8 + f * .15, (-s + up * .35 - f * .12).normalized(), (up + f * .2).normalized()), (c + s * .15 + f * .31 - up * .40, sL - s * .7 - up * .8 + f * .25, (s + up * .15 - f * .1).normalized(), (up + f * .2).normalized())); return f, s


def boss(q):
    k = 42; crossed(k, head=4, tilt=19, low=6, wide=.6, gaze=Vector((1, -.6, -1.0)), brow=2.1, jaw=0); champ_eyes(Vector((1, -.72, -.5))); h = P.bone_w(champ, "head"); return base(cam=(h + Vector((.05, -3.0, -.75)), h + Vector((.05, 0, -.28)), 0, 50))


def lathe(name, prof, c, mat, n=32):
    vs = [(r * math.cos(6.28318 * i / n), r * math.sin(6.28318 * i / n), z) for r, z in prof for i in range(n)]; me = bpy.data.meshes.new(name); me.from_pydata(vs, [], [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(prof) - 1) for i in range(n)]); me.materials.append(mat); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.location = c; return o


def cup(at, mouth):
    """a paper cup with a lid; the straw reaches the mouth"""
    c = Vector(at); lathe("cup_b", [(0, -.085), (.036, -.085), (.047, .07), (0, .07)], c, K.paint("cp1", "#ff3b3b", "#a3123a", at=.3)); lathe("cup_w", [(.0395, -.04), (.0455, .03), (.044, .03), (.038, -.04)], c, K.paint("cp2", "#fff6e8", "#c9b2d6", at=.3)); lathe("cup_l", [(0, .068), (.052, .068), (.052, .082), (.040, .092), (0, .092)], c, K.paint("cp2", "#fff6e8", "#c9b2d6", at=.3))
    a = c + up * .085; d = Vector(mouth) - a; bpy.ops.mesh.primitive_cylinder_add(radius=.0062, depth=d.length, location=a + d / 2, rotation=d.to_track_quat("Z", "Y").to_euler()); o = bpy.context.object; o.name = "straw"; o.data.materials.append(K.paint("cp3", "#ffd21f", "#d08a00", at=.3))


def shatter(q):
    """the cover: he sips juice, the strongest fist in the world breaks on his cheek"""
    y = 4; bored(y, -2, (.35, -.05), bl=.46); h = P.bone_w(hero, "head"); f, s = P.fwd(y), P.side_r(y); m = h + f * .205 - up * .085; g = m + f * .05 - up * .20 + s * .06
    arms(hero, y, (g + s * .045 - up * .01, g + s * .40 - up * .45, (-s * .55 + up * .6 + f * .3).normalized(), (f * .6 + s * .4).normalized()), None); cup(g, m)
    blow(h + Vector((.235, .02, .0)), -16, reach=.72, back=.50, drop=.02, head=-14, look=(-1, -.8, -.2), brow=-2.2, jaw=1.25); return base(cam=(h + Vector((.10, -1.36, -.16)), h + Vector((.33, 0, -.01)), -6, 30))


SHOTS = [(0, s_(hero, champ), side_blow), (2, s_(champ), boss), (4, s_(hero, champ), shatter)]; END = 6
