"""Part two: one of the mountains opens its eyes"""
from giant_set import *
from street_set import stand_pose


def build(need):
    s_ = sun((.80, .10, -.62), 3.3); s_.data.angle = .01
    for i, (x, y, z, r_) in enumerate(((-3.2, 0, -3.2, 5.2), (2.6, 1, -4.2, 5.0), (-8, -3, -4.0, 5.4), (-2, -8, -4.4, 6.5), (7, -5, -5.2, 5.5), (-1.2, 3.2, -6.8, 5.0))):
        o = stone("cliff", (x, y, z), r_, 900 + i, (1.1, 1, .62), moss=.5)
    GI["J"] = giant((12, 86, -6), 1.42); r = random.Random(8)
    for i, (x, y, z, w) in enumerate(((-52, 118, 30, 30), (-30, 150, 6, 24), (72, 150, 34, 30), (-62, 95, -4, 20), (60, 96, 4, 17), (-20, 170, 46, 20), (-84, 160, 60, 26), (98, 170, 8, 34))):
        island((x, y, z), w, 1000 + 50 * i)
    for i in range(34):
        a = r.uniform(-1, 1); y = r.uniform(30, 180); cloud((a * (18 + y * .75), y, -17 - .02 * y + r.uniform(-3, 2)), r.uniform(16, 30) * (.6 + y / 160), 60 + i)
    for i, (x, y, z, w) in enumerate(((-14, 80, 12, 12), (42, 78, 24, 13), (-38, 74, 38, 9))):
        cloud((x, y, z), w, 200 + i, .3)


def crumbs(q):
    """stones that break off the lifted arm"""
    f = GI["J"]["fistR"]; bpy.context.view_layer.update(); p = f.matrix_world.translation; r = random.Random(3)
    if "cr" not in GI:
        GI["cr"] = [(stone("crumb", (0, 0, 0), r.uniform(.5, 1.7), 2000 + i, moss=2, n=14), Vector((r.uniform(-11, 11), r.uniform(-7, 7), 0)), r.uniform(0, 1.6), r.uniform(-2, 2)) for i in range(26)]
    for o, v, t0, w in GI["cr"]:
        a = (q.t + t0) % 1.6; o.location = p + v - up * (7 + 3 * a + 14 * a * a); o.rotation_euler = (w * a, w * 1.3 * a, 0)


def rise(q):
    crumbs(q)
    gz = bpy.context.scene.ray_cast(bpy.context.evaluated_depsgraph_get(), Vector((-3.4, 2.2, 4)), Vector((0, 0, -1)))[1].z if "gz" not in GI else GI["gz"]; GI["gz"] = gz; stand_pose(hero, 1, (-3.4, 2.2, gz), 172, headw=1.0, kind="wait", hy=0, hp=-26); h = GI["J"]["head"]; bpy.context.view_layer.update()
    return dict(grade="storm", sunat=(.60, .50), hot=[h.matrix_world @ Vector((sg * 2.45, -5.2, 4.35)) for sg in (-1, 1)], ink=.55, haze=.8, cam=((-1.2, -22, gz + 1.0), (-.2, 10, gz + 11.8), -4, 20.5), nums=[(h.matrix_world @ Vector((0, 0, 11)), "30,000", 10000)])


SHOTS = [(0, lambda: show(hero), rise)]; END = 2
