"""Part two: out through the broken wall. Islands as big as cities; one of the mountains opens its eyes"""
from p5_fight import *
import p5_fight as FI
W_ = {}


def build(need):
    from mathutils import noise
    FI.build(need); n = 260; m_ = 90; vs, fs, rc, cav = [], [], [], []; hole = lambda an: 2.7 + .45 * math.sin(an * 3 + 1) + .30 * math.sin(an * 7) + .14 * math.sin(an * 17 + 2) + .07 * math.sin(an * 41)
    for a in range(n + 1):                                                    # the wall round a hole: rings from the edge outwards, thick
        an = 2 * math.pi * a / n
        for b in range(m_):
            r0 = hole(an); back = b < 14; k = (b - 14) / (m_ - 15); r_ = r0 + (0 if back else k ** 1.35 * 16); y = (1 - b / 14) * 1.8 if back else 0; v = Vector((r_ * math.cos(an), y, 1.7 + r_ * math.sin(an))); q = noise.noise(v * .9) * .22 + noise.noise(v * 3) * .07; co = min(abs((v.z / 1.5) % 1), abs((v.x / 2.6 + int(v.z / 1.5) * .5) % 1)); vs.append(v + Vector((q, -q + (.10 if co < .05 and not back else 0), q))); rc.append(v * .06); cav.append(.2 if co < .05 else .7)
    fs = [(a * m_ + b, a * m_ + b + 1, (a + 1) * m_ + b + 1, (a + 1) * m_ + b) for a in range(n) for b in range(m_ - 1)]
    me = bpy.data.meshes.new("wall"); me.from_pydata([tuple(v) for v in vs], [], fs); me.update(); at = me.attributes.new("rc", "FLOAT_VECTOR", "POINT"); at.data.foreach_set("vector", [c for v in rc for c in v]); at = me.attributes.new("cav", "FLOAT", "POINT"); at.data.foreach_set("value", cav); at = me.attributes.new("rn", "FLOAT_VECTOR", "POINT"); at.data.foreach_set("vector", [0.0] * len(vs) * 3); me.materials.append(GI["ISLE0"].data.materials[0]); W_["w"] = bpy.data.objects.new("wall", me); COL.objects.link(W_["w"]); [setattr(p, "use_smooth", True) for p in me.polygons]
    import toonkit; dk = bpy.data.meshes.new("dark"); dk.from_pydata([(-14, 0, -8), (14, 0, -8), (14, 0, 14), (-14, 0, 14)], [], [(0, 1, 2, 3)]); dk.materials.append(toonkit.flat("dark", "#1a1424")); W_["d"] = bpy.data.objects.new("dark", dk); COL.objects.link(W_["d"]); W_["d"].hide_render = True      # inside the wall: darkness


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
        return dict(grade="epic", ink=.7, sunaz=13, time=q.t, cam=((HX + 1.1 - .4 * e, HY + 3.7 - .7 * e, gz + 1.15), (HX - .1, HY, gz + 1.32), 0, 30), shake=0)
    giant_pose((13, 86, -66), s=56, lean=30, head=52, **ASLEEP); p, g_ = stroll(t, HX, y0, 178); hero_eyes(0); alive.dress(q.t + 3, BREEZE(q.t), long=1.7, wide=1.5)
    return dict(grade="epic", ink=.7, sunaz=13, time=q.t, mist=FAR, cam=((HX - .5 + .3 * q.d, HY - 9.6 + 1.2 * q.d, gz + 1.0), (HX + .25, HY + 8, gz + 2.0), 0, 20), shake=0)


def islands(q):
    """there is a whole world outside"""
    t = q.u; gz = ground(HX, HY); giant_pose((13, 86, -66), s=56, lean=30, head=52, **ASLEEP); calm(q.t, (HX, HY, gz), 178, 0, 0, None, BREEZE(q.t), chin=8); e = q.d
    return dict(grade="epic", ink=.7, sunaz=13, time=q.t, mist=FAR, cam=((HX + 1.6 - .6 * e, HY - 5 - 9 * e, gz + 1.0 + 1.6 * e), (HX + 1, HY + 10, gz + 2.6 + 1.4 * e), 0, 16), shake=0)


def eyes(q):
    """one of the mountains opens its eyes"""
    t = q.u; k = ss(t, .5, 2.0); e = ss(t, .9, 1.25); g = giant_pose((13, 86, -66 + 4 * k), s=56, lean=30 - 8 * k, head=52 - 18 * k, **ASLEEP); hero.location = (0, 0, -900); hc, q3, ey = eyes_of(g); crumbs(hc - up * 5, t, trickle=True); m = (ey[0] + ey[1]) / 2
    return dict(grade="epic", ink=.6, sunaz=13, time=q.t, hot=ey if e > .02 else [], hotk=e * (1 + .6 * math.exp(-((t - 1.25) / .12) ** 2)), mist=[(m + Vector((-14, -14, -9)), 14, .6)], cam=(m + Vector((-9 + 2 * q.d, -36 + 3 * q.d, -7)), m + up * (1 + 1 * k), 0, 30), shake=.05 * k, nums=[(hc + up * 11, "30,000", 10000)] if t > 1.7 else [])


CUT = [("out", scene(True), out, 5.4), ("islands", scene(False), islands, 5.0), ("eyes", scene(False), eyes, 7.4)]
SHOTS, STEP, END = timeline(CUT)
