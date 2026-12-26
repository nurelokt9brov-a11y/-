"""Part two: out through the broken wall. Islands as big as cities; one of the mountains opens its eyes"""
from p5_fight import *
import p5_fight as FI
from p5_stone import *
import p5_town as TN
W_ = {}


def build(need):
    FI.build(need); hole = lambda an: 2.55 + .40 * math.sin(an * 3 + 1) + .30 * math.sin(an * 7); r = random.Random(4); S = Stones(); z = -8.0; c = 0
    while z < 17:                                                              # a wall of big stones; the hole goes along their joints, the ones round it are cracked and pushed out
        h = r.uniform(.85, 1.10); x = -17 - (1.0 if c % 2 else 0)
        while x < 17:
            l = r.uniform(1.5, 2.3); cx, cz = x + l / 2, z + h / 2; x += l; d = math.hypot(cx, cz - 1.7) - hole(math.atan2(cz - 1.7, cx))
            if d < -.05: continue
            n = 1 if d > .9 else 2                                             # near the hole the stones are split
            for i in range(n):
                q = cx + (i - (n - 1) / 2) * l / n
                if n > 1 and math.hypot(q, cz - 1.7) < hole(math.atan2(cz - 1.7, q)) - .15: continue
                t = r.gauss(0, .035 if d < .9 else .004); S.add((q, .9 + r.gauss(0, .035 if d > .9 else .10), cz), ((math.cos(t), 0, math.sin(t)), (0, 1, 0), (-math.sin(t), 0, math.cos(t))), (l / n / 2, .9, h / 2), r.random(), .2, .07, .05, chip=.25 if d > .9 else .85)
        z += h; c += 1
    W_["w"] = S.make("wall", stone_mat("wallm", amb=(.30, .23, .36)), COL)
    TN.falls(COL); import toonkit; dk = bpy.data.meshes.new("dark"); dk.from_pydata([(-14, 0, -8), (14, 0, -8), (14, 0, 14), (-14, 0, 14)], [], [(0, 1, 2, 3)]); dk.materials.append(toonkit.flat("dark", "#1a1424")); W_["d"] = bpy.data.objects.new("dark", dk); COL.objects.link(W_["d"]); W_["d"].hide_render = True      # inside the wall: darkness


def A(q, d, birds, **k):
    """wind with leaves, birds, falling water"""
    TN.flow(q.t); return TN.air(d, COL, birds, **k)


def scene(wall):
    def f():
        show(hero); W_["w"].hide_render = not wall; W_["d"].hide_render = True; [setattr(o, "hide_render", True) for o, *_ in GI["cr"]]
    return f


ASLEEP = dict(RA=((-.55, -.35, -.75), (.30, -.50, -.80)), LA=((.62, -.30, -.72), (-.20, -.55, -.80)))


def out(q):
    """he walks out of the dark"""
    t = q.u; y0 = HY - 5.2; gz = ground(HX, HY); W_["w"].location = (HX, HY - 3.0, gz - .5); W_["d"].location = (HX, HY - 5.5, gz); W_["d"].hide_render = t < 3.3
    if t >= 3.3:                                                              # he stops at the edge: seen from outside, the broken wall behind him
        e = (t - 3.3) / 2.1; hero_eyes(0); calm(q.t, (HX, HY, gz), 178, 0, 0, None, BREEZE(q.t), chin=8)
        return A(q, dict(grade="epic", ink=.7, sunaz=13, time=q.t, cam=((HX + 1.1 - .4 * e, HY + 3.7 - .7 * e, gz + 1.15), (HX - .1, HY, gz + 1.32), 0, 30), shake=0), None, wind=(1.5, -1.6, .3), paper=.8, size=.8)
    giant_pose((13, 86, -66 + .7 * math.sin(q.t * 1.5)), s=56, lean=30 + 1.6 * math.sin(q.t * 1.5), head=52 - 2.0 * math.sin(q.t * 1.5 - .5), **ASLEEP); p, g_ = stroll(t, HX, y0, 178); hero_eyes(0); alive.dress(q.t + 3, BREEZE(q.t), long=1.7, wide=1.5)
    return A(q, dict(grade="epic", ink=.7, sunaz=13, time=q.t, mist=FAR, cam=((HX - .5 + .3 * q.d, HY - 9.6 + 1.2 * q.d, gz + 1.0), (HX + .25, HY + 8, gz + 2.0), 0, 20), shake=0), (Vector((HX + 6, HY + 38, gz + 9)), 12, 7, 34), wind=(.8, -1.8, .3))


def islands(q):
    """there is a whole world outside"""
    t = q.u; gz = ground(HX, HY); giant_pose((13, 86, -66 + .7 * math.sin(q.t * 1.5)), s=56, lean=30 + 1.6 * math.sin(q.t * 1.5), head=52 - 2.0 * math.sin(q.t * 1.5 - .5), **ASLEEP); calm(q.t, (HX, HY, gz), 178, 0, 0, None, BREEZE(q.t), chin=8); e = q.d
    return A(q, dict(grade="epic", ink=.7, sunaz=13, time=q.t, mist=FAR, cam=((HX + 1.6 - .6 * e, HY - 5 - 9 * e, gz + 1.0 + 1.6 * e), (HX + 1, HY + 10, gz + 2.6 + 1.4 * e), 0, 16), shake=0), (Vector((HX - 4, HY + 34, gz + 9)), 13, 8, 34), wind=(1.8, .5, .3), paper=.8)


def eyes(q):
    """one of the mountains opens its eyes"""
    t = q.u; k = ss(t, .5, 2.0); e = ss(t, .9, 1.25); k2 = ss(t, 2.0, 7.2); br = math.sin(q.t * 1.5); g = giant_pose((13, 86, -66 + 4 * k), s=56, lean=30 - 8 * k, head=52 - 18 * k, **ASLEEP); m0 = sum(eyes_of(g)[2], Vector()) / 2; g = giant_pose((13, 86, -66 + 4 * k + 4 * k2 + .5 * br), s=56, lean=30 - 8 * k - 7 * k2 + br, head=52 - 18 * k - 12 * k2 - 1.5 * br, **ASLEEP); hero.location = (0, 0, -900); hc, q3, ey = eyes_of(g); crumbs(hc - up * 5, t, trickle=True); m = (ey[0] + ey[1]) / 2
    return A(q, dict(grade="epic", ink=.6, sunaz=13, time=q.t, hot=ey if e > .02 else [], hotk=e * (1 + .6 * math.exp(-((t - 1.25) / .12) ** 2)), mist=[(m + Vector((-14, -14, -9)), 14, .6)], cam=(m0 + Vector((-9 + 5 * q.d, -37 + 5 * q.d, -8)), m0.lerp(m, .55) + up * (1 + 1 * k), 2 - 4 * q.d, 30), shake=.05 * k, nums=[(hc + up * 11, "30,000", 10000)] if t > 1.7 else []), (hc + up * (6 + 9 * max(0, t - .5)), 9 + 9 * max(0, t - .5), 8, 34), paper=0)


CUT = [("out", scene(True), out, 5.4), ("islands", scene(False), islands, 5.0), ("eyes", scene(False), eyes, 7.4)]
SHOTS, STEP, END = timeline(CUT)
