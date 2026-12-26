"""Part two: one of the mountains opens its eyes"""
from stage import *
from street_set import stand_pose
from mathutils import Quaternion
GI = {}; EP = os.environ["SPX"] + "/still/giant.blend"


def load():
    with bpy.data.libraries.load(EP) as (a, b):
        b.objects = list(a.objects)
    for o in b.objects:
        if o.name not in COL.objects:
            COL.objects.link(o)
        GI[o.name] = o
    for n in ("ISLE0", "ISLE1", "ISLE2", "CLIFF"):
        GI[n].hide_render = n != "CLIFF"
        for c in GI[n].children:
            c.hide_render = n != "CLIFF"


def isle(k, p, s, rz):
    for q in [GI["ISLE%d" % k]] + list(GI["ISLE%d" % k].children):
        o = bpy.data.objects.new("isl", q.data); COL.objects.link(o); o.location = p; o.scale = (s,) * 3; o.rotation_euler = (0, 0, R(rz)); o.visible_shadow = s > 2


def turnb(rig, n, q):
    pb = rig.pose.bones[n]; M_ = rig.matrix_world @ pb.matrix; c = M_.translation.copy(); pb.matrix = rig.matrix_world.inverted() @ (Matrix.Translation(c) @ q.to_matrix().to_4x4() @ Matrix.Translation(-c) @ M_); bpy.context.view_layer.update()


def aimb(rig, n, child, d):
    """turn bone n so that its child joint lies in direction d"""
    v = P.bone_w(rig, child) - P.bone_w(rig, n); turnb(rig, n, v.rotation_difference(Vector(d)))


def giant_pose(p, yaw=0, s=46, RA=((-.88, -.18, .30), (.10, -.62, .78)), LA=((.80, -.05, -.60), (.26, -.62, -.42)), lean=10, head=14, look=0):
    g = GI["GIANTRIG"]; g.location = p; g.scale = (s,) * 3; g.rotation_euler = (0, 0, R(yaw))
    for pb in g.pose.bones:
        pb.matrix_basis = Matrix()
    bpy.context.view_layer.update(); X = Vector((1, 0, 0)); Z = Vector((0, 0, 1)); [turnb(g, n, Quaternion(X, R(a))) for n, a in (("spine05", lean * .3), ("spine03", lean * .4), ("spine01", lean * .3), ("neck01", head * .4), ("head", head * .6))]; turnb(g, "head", Quaternion(Z, R(look)))
    for sd, (a, b) in (("R", RA), ("L", LA)):
        aimb(g, "upperarm01." + sd, "lowerarm01." + sd, a); aimb(g, "lowerarm01." + sd, "wrist." + sd, b)
    return g


def build(need):
    s_ = sun((.86, .06, -.50), 5.0); s_.data.angle = .02; load(); GI["CLIFF"].location = (0, 0, 0)
    for i, (k, x, y, z, w, a) in enumerate(((0, -58, 118, 30, 3.0, 20), (1, -34, 165, 14, 2.6, 140), (2, 84, 160, 44, 3.4, 60), (1, -72, 88, 2, 1.7, 250), (0, 78, 100, 8, 1.7, 200), (2, -22, 185, 62, 2.0, 10), (1, 110, 185, 20, 3.4, 90))):
        isle(k, (x, y, z), w, a)
    r = random.Random(3); GI["cr"] = [(bpy.data.objects.new("crumb", rock_bit(i)), Vector((r.uniform(-9, 9), r.uniform(-6, 6), r.uniform(-4, 4))), r.uniform(0, 1.8), r.uniform(-2, 2), r.uniform(.35, 1.5)) for i in range(34)]; [COL.objects.link(q[0]) for q in GI["cr"]]


def rock_bit(i):
    r = random.Random(i); bm = bmesh.new(); from mathutils import noise; bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1); pl = [(Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized(), r.uniform(.55, .85)) for _ in range(9)]; sx = Vector((r.uniform(.7, 1.3), r.uniform(.6, 1.0), r.uniform(.6, 1.0)))
    for v in bm.verts:
        n = v.co.normalized(); k = min([1.0] + [d / n.dot(a) for a, d in pl if n.dot(a) > .05]); f = noise.hetero_terrain(n * 2.3 + Vector((i, 0, 0)), 1.0, 2.1, 5, .6); v.co = n * k * (.94 + .07 * f) * sx
    [setattr(f, "smooth", True) for f in bm.faces]; me = bpy.data.meshes.new("cr"); bm.to_mesh(me); bm.free(); a = me.attributes.new("rc", "FLOAT_VECTOR", "POINT"); [setattr(a.data[j], "vector", v.co * .16 + Vector((i * .37, 0, 0))) for j, v in enumerate(me.vertices)]; c = me.attributes.new("cav", "FLOAT", "POINT"); [setattr(q, "value", .7) for q in c.data]; me.materials.append(GI["GIANT"].data.materials[0]); return me


def ground(x, y):
    k = (x, y)
    if k not in GI:
        o = GI["CLIFF"]; bpy.context.view_layer.update(); ok, p, *_ = o.ray_cast(o.matrix_world.inverted() @ Vector((x, y, 30)), Vector((0, 0, -1))); GI[k] = (o.matrix_world @ p).z
    return GI[k]


import runner, alive
JUMP = json.load(open("/home/user/-/assets/mocap/out/jump_49_02.json"))["frames"]; HX, HY = -2.6, 4.6


def hbase(yaw, cock=1.0):
    hero.rotation_mode = "XYZ"; d = {}; P.fist(d, "L", cock); P.fist(d, "R", cock); pose(hero, (0, 0, 0), yaw, d, None, headw=1.0); return P.bone_w(hero, "upperleg01.L").z - hero.location.z


def leap(t, pos, yaw, cock=1.0, blend=None):
    """a recorded jump: t seconds into it (deepest crouch .93, off the ground 1.25, highest 1.6); pos = under his feet while he stands"""
    hbase(yaw + 180, cock); u = min(max(0, t * 60), len(JUMP) - 1.01); i = int(u); f = u - i; A, B = JUMP[i], JUMP[i + 1]
    for n, v in A["q"].items():
        if n.startswith("finger"):                                            # the fists stay fists
            continue
        b = hero.pose.bones[n]; b.matrix_basis = Matrix.Translation(b.location) @ Quaternion(v).slerp(Quaternion(B["q"][n]), f).to_matrix().to_4x4() @ Matrix.Diagonal(b.scale).to_4x4()
    z = A["off"][2] * (1 - f) + B["off"][2] * f; hero.location = Vector(pos) + up * ((z + .10) if t < 1.2 else .10 + .04); bpy.context.view_layer.update()
    if t < 1.2:                                                              # feet stay on the rock while he bends
        lo = min(P.bone_w(hero, "toe1-1." + s).z if "toe1-1." + s in hero.pose.bones else P.bone_w(hero, "foot." + s, True).z for s in "LR"); hero.location.z += pos[2] + .03 - lo
    bpy.context.view_layer.update()


def fly(t, hips, yaw, name="straight", pitch=0, roll=0):
    """a recorded blow in the air; hips = place of his hips"""
    hbase(yaw); runner.clip(hero, name, t); q = Matrix.Rotation(R(yaw), 4, "Z") @ Matrix.Rotation(R(pitch), 4, "X") @ Matrix.Rotation(R(roll), 4, "Y"); hero.rotation_mode = "QUATERNION"; hero.rotation_quaternion = q.to_quaternion(); bpy.context.view_layer.update(); c = (P.bone_w(hero, "upperleg01.L") + P.bone_w(hero, "upperleg01.R")) / 2; hero.location += Vector(hips) - c; bpy.context.view_layer.update()


def eyes_of(g, s=56):
    hc = P.bone_w(g, "head"); q3 = (g.matrix_world.to_3x3() @ g.pose.bones["head"].matrix.to_3x3() @ g.data.bones["head"].matrix_local.to_3x3().inverted()).normalized(); return hc, q3, [hc + q3 @ (Vector(g["eyes"][3 * j:3 * j + 3]) * s) for j in (0, 1)]


def crumbs(p, t, sp=1.0, trickle=False, k_=1.0, dir_=(0, 0, 0)):
    """stones thrown from a point t seconds ago, or trickling from it"""
    r = random.Random(6)
    for o, v, t0, w, k in GI["cr"]:
        o.hide_render = False; o.scale = (k * k_ * (1 if trickle else min(1, max(.05, t * 7))),) * 3
        if trickle:
            a = (t + t0) % 1.8; o.location = p + v - up * (2 + 3 * a + 13 * a * a)
        else:
            a = max(t, 0); o.hide_render = t < 0; d = Vector((r.gauss(0, 1), r.gauss(0, 1), abs(r.gauss(0, 1)) * 1.2)).normalized() * r.uniform(6, 26) * sp + Vector(dir_); o.location = p + d * (1 - math.exp(-a * 2.2)) / 2.2 * 1.6 - up * 4.9 * a * a
        o.rotation_euler = (w * a * 1.5, w * 1.9 * a, w)


mixd = lambda a, b, k: tuple(x + (y - x) * k for x, y in zip(a, b))
FAR = [(Vector((-10, 70, 8)), 26, .55), (Vector((40, 72, 14)), 24, .6), (Vector((10, 66, -4)), 40, .7), (Vector((-46, 60, 30)), 20, .4)]


def stroll(t, x, y0, yaw, z=None):
    """a calm recorded walk to meet it: he is as sure as a god. -> how far he has come"""
    st = runner.stride(hero, "walk"); T = runner.RUNS["walk"]["T"] * 1.12; d = t / T * st; f = P.fwd(yaw); p = Vector((x, y0, 0)) + f * d; hbase(yaw, .35); _, hip = runner.run(hero, "walk", t / T + .1); gz = ground(p.x, p.y)
    mid = (P.bone_w(hero, "upperleg01.L") + P.bone_w(hero, "upperleg01.R")) / 2; hero.location += Vector((p.x, p.y, gz + .04 + hip)) - mid; bpy.context.view_layer.update(); return p, gz


def stand(t, yaw=178, up_=14, turned=180):
    """he stands, loose arms, chest breathing, chin up"""
    leap(.05 + .12 * math.sin(t * 1.3) ** 2, (HX, HY, ground(HX, HY)), yaw, cock=.35); s = P.side_r(yaw); S.turn(hero, "spine03", Matrix.Rotation(R(3 + 1.5 * math.sin(t * 3.2)), 3, s)); S.turn(hero, "head", Matrix.Rotation(R(up_), 3, s)); bpy.context.view_layer.update()


BREEZE = lambda t: (1.1 + .5 * math.sin(t * 2.3), -.5, .15 + .15 * math.sin(t * 3.7))
WALK = 1.75


def rise(q):
    """the mountain wakes; he walks to meet it, without hurry"""
    k = ss(q.t, .05, 1.5); e = ss(q.t, .45, .9); g = giant_pose((13, 86, -60 - 4 * (1 - k)), s=56, RA=(mixd((-.86, -.12, -.40), (-.88, -.18, .30), k), mixd((-.10, -.75, .10), (.10, -.62, .78), k)), LA=((.80, -.05, -.60), (.26, -.62, -.42)), lean=22 - 12 * k, head=34 - 20 * k, look=10 * (1 - k)); crumbs(P.bone_w(g, "wrist.R"), q.t, trickle=True)
    gz = ground(HX, HY); stroll(q.t, HX, HY - 2.6, 178); S.turn(hero, "head", Matrix.Rotation(R(10 * k), 3, P.side_r(178))); face(hero, eyes="calm", brows="calm", smile=0, look=(0, .4)); alive.dress(q.t + 3, BREEZE(q.t)); hc, q3, ey = eyes_of(g); cz = gz + 2.5                                                              # high enough to see over the crest he walks behind
    return dict(grade="epic", ink=.6, sunaz=13, time=q.t, hot=ey if e > .02 else [], hotk=e * (1 + .5 * math.exp(-((q.t - .9) / .10) ** 2)), mist=FAR, cam=((-1.9 + .2 * q.d, -9.5 + 1.8 * q.d, cz - .1), (-.2, 14, cz + 5.6 + 1.3 * q.d), 0, 17.5), nums=[(hc + up * 14.5, "30,000", 10000)] if q.t > 1.05 else [], shake=.03 * k)


HIT = 2.95; GO = .36


def smash(q):
    """the fist comes down like a falling house. He does not move a finger. Then he goes up through the dust"""
    t = q.t - HIT; gz = ground(HX, HY); tg = Vector((-1.5, 17, gz + 2.5)); k = ss(t, -.9, 0) ** 2.2; g = giant_pose((9, 52, -74 - 8 * k), s=56, lean=16 + 22 * k, head=14 + 8 * k); top_ = P.bone_w(g, "upperarm01.R") + Vector((-10, -20, 33)); h = top_.lerp(tg + Vector((0, 6, 6)), k); F.hand_ik(g, {"R": (h, P.bone_w(g, "upperarm01.R") + Vector((-40, 5, 18)))}); bpy.context.view_layer.update()
    a = t - GO; d = max(t, 0); w = math.exp(-d * 3.5) if t > 0 else 0
    if a < -.16:
        stand(q.t)
    else:
        leap(.93 + 2.0 * (a + .16) if a < 0 else 1.25 + min(.25, a), (HX, HY + max(0, a) * 10, gz + max(0, a) * 26), 178, cock=1)
    alive.dress(q.t + 3, Vector(BREEZE(q.t)) + Vector((.3, -4.5, .8)) * w + Vector((0, 0, -3.0 if a > 0 else 0))); face(hero, eyes="calm", brows="calm", smile=0, look=(0, .4)); crumbs(tg, t, 1.3, dir_=(0, -5, 5)); hc, q3, ey = eyes_of(g)
    return dict(grade="epic", ink=.8, sunaz=13, time=q.t, hot=ey, hotk=1, mist=FAR[:2] + ([(tg + Vector((x, y, 1 + z + 5 * d)), (3 + 15 * (1 - math.exp(-d * 5))) * s_, .85 * max(0, 1 - d * .6), .8) for x, y, z, s_ in ((0, 0, 0, 1), (-10 * min(1, d * 6), 2, 1, .8), (10 * min(1, d * 6), 1, 1, .9))] if t > 0 else []), cam=((-3.5, .1, gz + .55), (-2.0, 9, gz + 4.2 + 3.5 * ss(a, 0, .3)), 3, 19), shake=(.30 * math.exp(-t * 5) if t >= 0 else .05 * k), wave=[tg, d * 1.1] if t >= 0 and a < 0 else ([Vector((HX, HY, gz + .3)), a * 1.2] if a >= 0 else None))


def soar(q):
    """up past the arm, straight at the burning eyes"""
    g = giant_pose((9, 52, -80), s=56, lean=30, head=-4 - 8 * q.d, look=-6); F.hand_ik(g, {"R": (Vector((-1.5, 23, 6)), P.bone_w(g, "upperarm01.R") + Vector((-40, 5, 18)))}); bpy.context.view_layer.update(); hc, q3, ey = eyes_of(g); m = (ey[0] + ey[1]) / 2; a = Vector((3, -2, 9)); b = m + Vector((1.5, -13, 0)); p = a.lerp(b, q.d ** .85) + up * 3.5 * math.sin(q.d * math.pi); fly(.75 + .30 * q.d, p, 172, pitch=58 - 20 * q.d, roll=12 - 10 * q.d); face(hero, eyes="calm", brows="calm", smile=0, look=(0, .3)); alive.dress(q.t + 3, -(b - a).normalized() * 3.2 + up * .2); crumbs(p + Vector((0, 6, -2)), .25 + q.u * .5, .9, k_=.7); v = (m - p).normalized(); s = Vector((v.y, -v.x, 0)).normalized()
    return dict(grade="epic", ink=.8, sunaz=13, time=q.t, hot=ey, hotk=1.2, mist=FAR[:2], cam=(p - v * (5.6 - 1.4 * q.d) + s * 1.7 - up * 1.1, p + v * 8 - s * .9 + up * .7, -8 + 5 * q.d, 19), shake=.05)


PUNCH = 4.72


def crack(q):
    """one blow: the head of the mountain goes back"""
    t = q.t - PUNCH; d = max(0, t); k = 1 - math.exp(-d * 7); g = giant_pose((9, 52 + 4 * k, -80 + 2 * k), s=56, lean=30 - 26 * k, head=-12 - 30 * k, look=-24 * k); hc, q3, ey = eyes_of(g)
    if "m0" not in GI:
        g0 = giant_pose((9, 52, -80), s=56, lean=30, head=-12); h0, q0, e0 = eyes_of(g0); c0 = h0 + q0 @ (Vector((0, -.05, .030)) * 56); hd_ = GI["GIANT"]; dg = bpy.context.evaluated_depsgraph_get(); st = c0 + Vector((-1, -30, -2)); hero.location = (0, 0, -900); bpy.context.view_layer.update(); ok, hp_, _, _, ob, _ = bpy.context.scene.ray_cast(bpy.context.evaluated_depsgraph_get(), st, (c0 - st).normalized()); GI["m0"] = hp_ if ok else c0; print("FACE", ok, ob and ob.name, tuple(hp_), flush=True); return crack(q)
    m = GI["m0"]; n = Vector((-.25, -1, .1)).normalized(); fly(1.27 + min(t, .10) * 1.0 if t > -.4 else .87, m + n * (1.05 + max(0, -t) * 26) - up * .45 + n * d * 1.5, 168, pitch=30); face(hero, eyes="calm", brows="calm", smile=0, look=(0, .1)); alive.dress(q.t + 3, Vector((.2, -3, .3)) if t < 0 else Vector((-.3, -3.2 * math.exp(-d * 2) - .5, .5))); crumbs(m, t, 1.5, k_=1.15, dir_=(0, 8, 4))
    return dict(grade="epic", ink=.8, sunaz=-58, time=q.t, hot=ey, hotk=1.2 * (1 - .8 * k), mist=[(m + Vector((0, 4 * k, 1)), 2 + 12 * k, .9 * max(0, 1 - d * .8), .85)] if t > 0 else [], cam=(m + Vector((19 + 3 * q.d, -13 - 2 * q.d, -3.5)), m + Vector((0, 3.0 + 2 * k, .8 + 1.5 * k)), -5, 27), shake=.45 * math.exp(-t * 5) if t >= 0 else 0, wave=[m, d * 1.1] if t >= 0 else None)


SHOTS = [(0, lambda: show(hero), rise), (1.95, lambda: show(hero), smash), (3.70, lambda: show(hero), soar), (4.50, lambda: show(hero), crack)]; END = 6.0
