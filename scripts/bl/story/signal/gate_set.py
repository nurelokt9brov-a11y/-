"""The end of the city: the street, the great wall out of single stones that can fall, the gate, the waste land behind it"""
from p2_law import *
Y = 27.0; BL = []; DUST = {}


def build_gate():
    common(True); wipe("banner", "wire", "bt"); W_ = [M(c, shade=s, blotch=.35, bscale=.5) for c, s in (("#b9a89c", "#6c5c86"), ("#c2b1a2", "#74638a"), ("#ae9d95", "#65567f"))]; D, gold = M("#5e5a74", shade="#36325a", blotch=.3), bpy.data.materials["h_gold"]; OW, OH = 3.6, 7.6; r = random.Random(3); z = 0; i = 0
    for o in [o for o in COL.objects if o.name.startswith(("set", "tower")) and o.location.y > Y - 3]:
        bpy.data.objects.remove(o, do_unlink=True)
    while z < 22:                                                            # stones
        h = 1.9; x = -16 - (i % 2) * 1.3
        while x < 16:
            w = r.uniform(2.3, 3.4); a, b = x, x + w; x = b
            if z < OH and b > -OW and a < OW:
                if a < -OW: b = -OW
                elif b > OW: a = OW
                else: continue
            if b - a > .3:
                o = box("ws", ((a + b) / 2, Y + .8 + r.uniform(-.06, .06), z + h / 2), (b - a - .05, 1.6, h - .05), W_[r.randrange(3)], bev=.05); BL.append([o, o.location.copy(), Vector((r.uniform(-1, 1), r.uniform(.2, 1), r.uniform(0, 1))), r.uniform(-3, 3)])
        z += h; i += 1
    for sg in (-1, 1):
        o = box("ws", (sg * 1.8, Y + 1.0, OH / 2), (3.55, .34, OH), D, bev=.04); BL.append([o, o.location.copy(), Vector((sg * .5, 1, .4)), sg * 2.0])
        for zz in (.5, 2.6, 4.8, 7.0):
            q = box("ws", (sg * 1.8, Y + .80, zz), (3.4, .12, .34), M("#8a8098", shade="#4c466c"), bev=.03); BL.append([q, q.location.copy(), Vector((sg * .5, 1, .4)), sg * 2.0])
        q = box("ws", (sg * (OW + .25), Y - .15, OH / 2), (.6, .7, OH), D, bev=.05); BL.append([q, q.location.copy(), Vector((sg, .5, .2)), 1.4 * sg])
    mesh("waste", [(-90, Y + .5, -.01), (90, Y + .5, -.01), (90, 190, -.01), (-90, 190, -.01)], [(0, 1, 2, 3)], M("#b08474", shade="#6a4c68", blotch=.6, bscale=.15)); rk = random.Random(9)
    from p2_quarry import rock
    for i in range(34):
        x, y = rk.uniform(-34, 34), Y + rk.uniform(9, 90)
        if abs(x) > 3.5:
            rock("rk", (x, y, -.1), rk.uniform(.5, 1.6) * (1 + y / 90), M("#9a7068", shade="#5c4460"), i + 40, 3).visible_shadow = False
    for i in range(16):                                                      # far table hills
        a = R(rk.uniform(48, 132)); d = rk.uniform(120, 160); w, h = rk.uniform(14, 34), rk.uniform(7, 24); o = box("mesa", (d * math.cos(a), Y + d * math.sin(a), h / 2 - 1), (w, 12, h), M("#a86a66", shade="#6e4a70", blotch=.4, bscale=.1), (0, 0, R(rk.uniform(-20, 20))), bev=1.6); o.visible_shadow = False
    DUST["d"] = Rubble(44, M("#e4d0c0", shade="#a88c9c"), .60, "dust", 3, True); DUST["w"] = Rubble(64, M("#e4d0c0", shade="#a88c9c"), 1.5, "dustw", 8, True); DUST["r"] = Rubble(60, W_[0], .30, "rub", 4)
    [setattr(q[0], "pass_index", 0) for q in BL]


def wall_at(t, src=Vector((0, 27, 1.5))):
    """t < 0: it stands; then the stones leave the city, the lower ones first, all fall outwards"""
    for o, p, v, z in BL:
        d = (p - src).length; a = max(0, t - d * .035); o.hide_render = False
        if a <= 0:
            o.location = p; o.rotation_euler = (0, 0, 0); continue
        sp = 17 / (1 + .055 * d); q = p + Vector((v.x * 2.6 + (p.x - src.x) * .12, sp * (.8 + .4 * v.y), 1.2 + 3.5 * v.z)) * a - up * 5.6 * a * a; flo = .55 + .25 * abs(z); o.rotation_euler = (-1.2 * a + .3 * z * a, z * .3 * a, z * .2 * a)
        if q.z < flo:                                                        # lies on the ground, half sunk in
            q.z = flo - .35
            b = max(0, (1.2 + 3.5 * v.z + math.sqrt((1.2 + 3.5 * v.z) ** 2 + 4 * 5.6 * max(p.z - flo, 0))) / 11.2); q.x = p.x + (v.x * 2.6 + (p.x - src.x) * .12) * b; q.y = p.y + sp * (.8 + .4 * v.y) * (b + .10 * (1 - math.exp(-(a - b) * 4))); o.rotation_euler = (-1.2 * b + .3 * z * b, z * .3 * b, z * .2 * b)
        o.location = q


def noise_off():
    [d.off() for d in DUST.values()]


def champ_punch(pos, yaw, t, hit, scale=1.3):
    """his right fist: t -.9 .. -.35 wind-up, 0 = on the target"""
    from champ_act import champ_eyes, brows
    k = lambda *v: kf(t, list(zip((-1.0, -.38, -.10, 0, .16), v)))
    for pb in champ.pose.bones:
        pb.matrix_basis = Matrix()
    champ.scale = (scale,) * 3; P.place(champ, tuple(pos), yaw); d = P.base_pose(); P.fist(d, "L"); P.fist(d, "R"); d["upperleg01__L"], d["lowerleg01__L"] = k((-20, 0, -10), (-12, 0, -10), (-52, 0, -9), (-46, 0, -9), (-48, 0, -9)), k((24, 0, 0), (20, 0, 0), (52, 0, 0), (46, 0, 0), (48, 0, 0)); d["upperleg01__R"], d["lowerleg01__R"], d["foot__R"] = k((8, 0, 12), (2, 0, 12), (22, 0, 12), (30, 0, 12), (28, 0, 12)), k((20, 0, 0), (38, 0, 0), (14, 0, 0), (16, 0, 0), (18, 0, 0)), k((-10, 0, 0), (-18, 0, 0), (-10, 0, 0), (-16, 0, 0), (-16, 0, 0)); tw, ln = k(0., -20., -4., 20., 18.), k(4., -6., 10., 12., 10.)
    d["spine05"], d["spine03"], d["spine02"], d["spine01"], d["head"] = (ln, 0, 0), (ln * .6, 0, tw), (2, 0, tw), (0, 0, tw * .6), (-ln * .8, 0, -tw * 1.6); P.pose_rig(champ, d, {}); S.ground(champ, pos[2]); bpy.context.view_layer.update(); f, s = P.fwd(yaw), P.side_r(yaw); sR, sL = P.bone_w(champ, "upperarm01.R"), P.bone_w(champ, "upperarm01.L"); g_, c = sR + f * .42 - up * .10, sR - f * .40 + up * .16 + s * .28; hit = Vector(hit)
    r_ = g_.lerp(c, ss(t, -.95, -.40)) if t < -.22 else c.lerp(hit, min(1, (t + .22) / .22) ** 1.7); b = 1 - ss(t, -.22, 0); F.hand_ik(champ, {"R": (r_, sR + s * .6 - up * .9 - f * 1.1 * b), "L": ((sL + f * .42 - up * .2).lerp(sL - f * .1 - up * .55 - s * .3, ss(t, -.3, .05)), sL - s * .8 - up * 1.0)}); bpy.context.view_layer.update()
    if t >= -.03:
        for _ in range(3):
            e = r_ - P.bone_w(champ, "lowerarm02.R", True); champ.location.x += e.x; champ.location.y += e.y; bpy.context.view_layer.update()
    champ_eyes(f * .8 - up * .2); brows(1.3); return f, s
