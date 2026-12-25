"""six seconds: he against the mountain"""
from p5_hero import *
HIT, GO, PUNCH = 2.80, .34, 4.40


def body_axes():
    m = hero.matrix_world.to_3x3(); return (m @ Vector((0, -1, 0))).normalized(), (m @ Vector((-1, 0, 0))).normalized()


def wake(q):
    r_ = rise(q); hero_eyes(0); return r_


def look(q):
    """his eyes: dark, then white"""
    k = ss(q.d, .30, .62); r_ = frame(q, k, 0, True); c, t, a, l = r_["cam"]
    r_.update(cam=(tuple(Vector(c) + Vector((0, .22 * q.d, 0))), t, 2 - 2 * q.d, l), shake=.012 * k); return r_


def smash(q):
    """the fist comes down like a falling house. He does not move. Then he goes up through the dust"""
    t = q.t - HIT; gz = ground(HX, HY); tg = Vector((-1.5, 17, gz + 2.5)); k = ss(t, -.65, 0) ** 2.0
    g = giant_pose((9, 52, -74 - 8 * k), s=56, lean=16 + 22 * k, head=14 + 8 * k); top_ = P.bone_w(g, "upperarm01.R") + Vector((-10, -20, 33))
    F.hand_ik(g, {"R": (top_.lerp(tg + Vector((0, 6, 6)), k), P.bone_w(g, "upperarm01.R") + Vector((-40, 5, 18)))}); bpy.context.view_layer.update()
    a = t - GO; d = max(t, 0); w = math.exp(-d * 3.5) if t > 0 else 0; cam = (-3.5, .1, gz + .55); W = Vector(BREEZE(q.t)) + Vector((.3, -4.5, .8)) * w; ring = ss(t, .04, .22)
    if a < -.16:
        L = calm(q.t, (HX, HY, gz), 178, 1, ring, cam, W, chin=12)
    else:
        leap(.93 + 2.0 * (a + .16) if a < 0 else 1.25 + min(.25, a), (HX, HY + max(0, a) * 10, gz + max(0, a) * 26), 178, cock=1.2); hero_eyes(1)
        alive.dress(q.t + 3, W - up * (3 if a > 0 else 0), long=1.7, wide=1.5); L = lights(1, ring, cam, *body_axes())
    crumbs(tg, t, 1.3, dir_=(0, -5, 5)); hc, q3, ey = eyes_of(g)
    dust = [(tg + Vector((x, y, 1 + z + 5 * d)), (3 + 15 * (1 - math.exp(-d * 5))) * s_, .85 * max(0, 1 - d * .6), .8) for x, y, z, s_ in ((0, 0, 0, 1), (-10 * min(1, d * 6), 2, 1, .8), (10 * min(1, d * 6), 1, 1, .9))] if t > 0 else []
    wave = [Vector((HX, HY, gz + .3)), a * 1.2] if a >= 0 else ([tg, d * 1.1] if t >= 0 else None)
    return dict(grade="epic", ink=.8, sunaz=13, time=q.t, hot=ey, hotk=1, light=L, mist=FAR[:2] + dust, cam=(cam, (-2.0, 9, gz + 4.2 + 3.5 * ss(a, 0, .3)), 3, 19), shake=(.30 * math.exp(-t * 5) if t >= 0 else .05 * k), wave=wave)


def flight(q):
    r_ = soar(q); hero_eyes(1); alive.dress(q.t + 3, Vector((0, -3, -.6)), long=1.7, wide=1.5); r_["light"] = lights(1, 1, r_["cam"][0], *body_axes()); return r_


def blow(q):
    """one blow. A moment of black and white. The mountain breaks and goes down"""
    t = q.t - PUNCH; d = max(0, t); k = 1 - math.exp(-d * 7)
    po = lambda k_, d_: giant_pose((9, 52 + 4 * k_, -80 + 2 * k_ - 13 * d_ * d_), s=56, lean=30 - 26 * k_, head=-12 - 30 * k_, look=-24 * k_)
    if "m0" not in GI:
        h0, q0, e0 = eyes_of(po(0, 0)); c0 = h0 + q0 @ (Vector((0, -.05, .030)) * 56); st = c0 + Vector((-1, -30, -2)); hero.location = (0, 0, -900); bpy.context.view_layer.update()
        ok, hp_, *_ = bpy.context.scene.ray_cast(bpy.context.evaluated_depsgraph_get(), st, (c0 - st).normalized()); GI["m0"] = hp_ if ok else c0
    g = po(k, max(0, d - .25)); hc, q3, ey = eyes_of(g); m = GI["m0"]; n = Vector((-.25, -1, .1)).normalized()
    fly(1.27 + min(t, .10) if t > -.4 else .87, m + n * (1.05 + max(0, -t) * 26) - up * .45 + n * min(d, .5) * 1.5, 168, pitch=30 - 26 * ss(d, .5, 1.0)); hero_eyes(1)
    alive.dress(q.t + 3, Vector((.2, -3, .3)) if t < 0 else Vector((-.3, -3.2 * math.exp(-d * 2) - .5, .5)), long=1.7, wide=1.5); crumbs(m, t, 1.5, k_=1.15, dir_=(0, 8, 4))
    c = m + Vector((19 + 2 * q.d, -13 - 2 * q.d, -3.5)); L = lights(1, 1 if t < 1.0 else max(0, 1 - (t - 1.0) * 3), c, *body_axes()); r_ = 14 + 90 * d
    M = [(m + Vector((0, 4 * k, 1)), 2 + 12 * k, .9 * max(0, 1 - d * .8), .85)] + [(Vector((m.x + r_ * math.cos(a), 52 + r_ * math.sin(a) * .8, m.z - 22)), 5 + 9 * d, .55 * max(0, 1 - d * .8), .35) for a in (.4, 1.1, 1.8, 2.5, 3.2, 3.9)] if t > 0 else []
    out = dict(grade="epic", ink=.8, sunaz=-58, time=q.t, hot=ey if k < .97 else [], hotk=1.2 * (1 - k), light=L, mist=M, cam=(c, m + Vector((0, 3.0 + 2 * k, .8 + 1.5 * k - 3 * max(0, d - .3))), -5, 27), shake=.45 * math.exp(-t * 5) if t >= 0 else 0, wave=[m, d * 1.1] if t >= .13 else None)
    if -.001 <= t < .13:
        out.update(bw=[m, int(t > .06)], light=[], mist=[])
    return out


SHOTS = [(0, lambda: show(hero), wake), (1.6, lambda: show(hero), look), (2.2, lambda: show(hero), smash), (3.45, lambda: show(hero), flight), (4.15, lambda: show(hero), blow)]; END = 6.0
