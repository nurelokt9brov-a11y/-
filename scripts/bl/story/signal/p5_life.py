"""test: the hero close, standing alive in the wind under the giant"""
from p5_giant import *
import alive


def near(q, new=True, side=1):
    gz = ground(HX, HY); g = giant_pose((13, 86, -60), s=56, RA=((-.88, -.18, .30), (.10, -.62, .78)), LA=((.80, -.05, -.60), (.26, -.62, -.42)), lean=10, head=14); y = 205
    hbase(y); z0 = hero.location.z; _, _, oz = runner.clip(hero, "straight", .10 + q.t * .55); lo = min(P.bone_w(hero, "foot." + s, True).z for s in "LR"); hero.location += Vector((HX, HY, gz + .04 - lo)); bpy.context.view_layer.update()
    S.turn(hero, "spine03", Matrix.Rotation(R(1.6 * math.sin(q.t * 3.4)), 3, P.side_r(y))); S.turn(hero, "head", Matrix.Rotation(R(16 + 3 * math.sin(q.t * 1.9)), 3, P.side_r(y))); bpy.context.view_layer.update()
    face(hero, eyes="open", brows="down", smile=0, look=(.1, .3)); alive.dress(q.t + 3, (1.5 + .5 * math.sin(q.t * 2.3), -.2, .15)); hc, q3, ey = eyes_of(g); h = P.bone_w(hero, "head")
    c = dict(back=((h.x + 1.5, h.y - 2.5, h.z - .35), (h.x + .55, h.y + 4, h.z + .25), 0, 27), front=((h.x - .75, h.y + 2.3, h.z - .30), (h.x + .05, h.y, h.z - .28), 0, 30))["back" if side else "front"]
    return dict(grade="epic", ink=.8, sunaz=13 if side else 180, time=q.t, hot=ey, hotk=1, mist=[], cam=c, shake=.0)


SHOTS = [(0, lambda: show(hero), near), (1, lambda: show(hero), lambda q: near(q, side=0))]; END = 2
