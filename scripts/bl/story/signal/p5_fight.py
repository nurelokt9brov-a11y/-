"""six seconds: he against the mountain"""
from p5_hero import *
HIT, GO, PUNCH = 2.80, .34, 4.40


def body_axes():
    m = hero.matrix_world.to_3x3(); return (m @ Vector((0, -1, 0))).normalized(), (m @ Vector((-1, 0, 0))).normalized()


def big():
    """the pieces the mountain will break into"""
    if "big" not in GI:
        r = random.Random(21); GI["big"] = [(bpy.data.objects.new("chunk", GI["cr"][i % 34][0].data), Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized() * r.uniform(.3, 1), r.uniform(-2.5, 2.5), r.random()) for i in range(54)]; [COL.objects.link(o[0]) for o in GI["big"]]
        r = random.Random(33); GI["stump"] = [(bpy.data.objects.new("stump", GI["cr"][(i * 5) % 34][0].data), Vector((r.gauss(0, 1), r.gauss(0, 1), 0)).normalized() * r.uniform(0, 4.6), r.uniform(2.6, 4.2), [r.uniform(0, 6) for _ in range(3)]) for i in range(26)]; [COL.objects.link(o[0]) for o in GI["stump"]]
    for o in GI["big"] + GI["stump"]: o[0].hide_render = True
    return GI["big"]


fist_ = lambda sd="R": (P.bone_w(hero, "finger3-1." + sd) + P.bone_w(hero, "wrist." + sd)) / 2


def wake(q):
    r_ = rise(q); hero_eyes(0); return r_


def look(q):
    """his eyes: dark, then white"""
    k = ss(q.d, .30, .62); r_ = frame(q, k, 0, True); c, t, a, l = r_["cam"]
    r_.update(cam=(tuple(Vector(c) + Vector((0, .22 * q.d, 0))), t, 2 - 2 * q.d, l), shake=.012 * k + .02 * (k > .5), zap=[(P.bone_w(hero, "head") + up * .02, "aura", k, .30), (P.bone_w(hero, "head"), "night", .45 * k, 1)] if k > 0 else []); return r_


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
    B_ = big(); Z = []
    if t > 0:                                                                 # small stones leave the ground round him and hang, as if they had forgotten to fall
        for o, v, w_, k_ in B_[:34]:
            x, y = HX + v.x * 4.2, HY + 1.4 + v.y * 3.2; o.hide_render = False; o.location = (x, y, gz - .25 + (1.1 + 2.6 * k_) * (1 - math.exp(-d * (2 + 2 * k_)))); o.scale = (.035 + .16 * k_ ** 3,) * 3; o.rotation_euler = (w_ * d, 2 * w_ * d, w_)
        Z += [(tg, "flash", math.exp(-d * 9), 9), (tg, "flare", math.exp(-d * 5), 1)]
    Z.append(aura(.55 + .45 * ss(t, 0, .2) + .35 * w, .95 + .25 * w))
    if a > -.16: Z.append((fist_(), "coil", min(1, (a + .16) * 4), .30))
    dust = [(tg + Vector((x, y, 1 + z + 5 * d)), (3 + 15 * (1 - math.exp(-d * 5))) * s_, .85 * max(0, 1 - d * .6), .8) for x, y, z, s_ in ((0, 0, 0, 1), (-10 * min(1, d * 6), 2, 1, .8), (10 * min(1, d * 6), 1, 1, .9))] if t > 0 else []
    wave = [Vector((HX, HY, gz + .3)), a * 1.2] if a >= 0 else ([tg, d * 1.1] if t >= 0 else None)
    return dict(grade="epic", ink=.8, sunaz=13, time=q.t, hot=ey, hotk=1, light=L, mist=FAR[:2] + dust, cam=(cam, (-2.0, 9, gz + 4.2 + 3.5 * ss(a, 0, .3)), 3, 19), shake=(.42 * math.exp(-t * 4) if t >= 0 else .05 * k), wave=wave, **(dict(bw=[tg, int(t > .033)]) if 0 <= t < .066 else dict(zap=Z)))


def flight(q):
    r_ = soar(q); hero_eyes(1); alive.dress(q.t + 3, Vector((0, -3, -.6)), long=1.7, wide=1.5); r_["light"] = lights(1, 1, r_["cam"][0], *body_axes()); big(); r_["zap"] = [aura(.8, .75), (fist_(), "night", .55 * ss(q.d, .3, 1), 1), (fist_(), "coil", .55 + .45 * q.d, .42 + .30 * q.d), (fist_(), "flare", .5 * q.d, 1)]; return r_


BURST = .50


def blow(q):
    """darkness and one burning fist. The blow. Light runs through the mountain in cracks. Then its head is not there any more"""
    t = q.t - PUNCH; d = max(0, t); b = max(0, t - BURST)
    po = lambda k_, d_: giant_pose((9, 52 + 4 * k_, -80 + 2 * k_ - 15 * d_ * d_), s=56, lean=30 - 26 * k_, head=-12 - 30 * k_, look=-24 * k_)
    if "m0" not in GI:
        h0, q0, e0 = eyes_of(po(0, 0)); c0 = h0 + q0 @ (Vector((0, -.05, .030)) * 56); st = c0 + Vector((-1, -30, -2)); hero.location = (0, 0, -900); big(); [setattr(o[0], "hide_render", True) for o in GI["cr"]]; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); g_ = GI["GIANT"].evaluated_get(dg); im_ = g_.matrix_world.inverted()
        def ray(a_, v_):
            ok, p_, *_ = g_.ray_cast(im_ @ a_, (im_.to_3x3() @ v_).normalized()); return g_.matrix_world @ p_ if ok else None
        GI["m0"] = ray(st, c0 - st) or c0; m = GI["m0"]; eye_ = m + Vector((19, -13, -3.5)); r = random.Random(9); CK = GI["cracks"] = []; X = Vector((.56, .83, 0)); lay = [(a_ / 11 * 6.283 + r.uniform(-.2, .2), Vector((0, 0)), 0, 17, 1) for a_ in range(11)]
        while lay:                                                            # cracks walk over the stone away from the wound and fork
            g0, u_, n0, n1, w_ = lay.pop(); L_ = []
            for n_ in range(n0, n1):
                g0 += r.gauss(0, .38); u_ = u_ + Vector((math.cos(g0), math.sin(g0))) * .85; tgt = m + X * u_.x + up * u_.y; p_ = ray(eye_, tgt - eye_)
                if p_ is None or (p_ - tgt).length > 9: break
                L_.append((p_ + (eye_ - p_).normalized() * .75, n_)); (r.random() < .13 and w_ > .5) and lay.append((g0 + r.choice((-1, 1)) * .8, u_.copy(), n_, min(n1, n_ + 7), w_ * .55))
            len(L_) > 1 and CK.append((L_, w_))
        print("CRACKS", len(CK), sum(len(c_[0]) for c_ in CK), flush=True)
    k = 1 - math.exp(-b * 5); g = po(k, max(0, b - .12)); hc, q3, ey = eyes_of(g); m = GI["m0"]; n = Vector((-.25, -1, .1)).normalized()
    if b > 0:
        for bn in ("head",): g.pose.bones[bn].scale = (.03,) * 3
        bpy.context.view_layer.update(); nk = P.bone_w(g, "head")
        for o, v, s_, e_ in GI["stump"]:                                      # what is left of the neck: a broken crown of rock
            o.hide_render = False; o.location = nk + v + up * (.6 - .30 * v.length ** 1.3 + .35 * math.sin(e_[0] * 9)); o.scale = (s_,) * 3; o.rotation_euler = e_
    fly(1.27 + min(t, .10) if t > -.4 else .87, m + n * (1.05 + max(0, -t) * 9) - up * .45 + n * min(b, .6) * 5, 168, pitch=30 - 26 * ss(b, .2, .7)); hero_eyes(1)
    alive.dress(q.t + 3, Vector((.2, -3, .3)) if t < 0 else Vector((-.3, -3.2 * math.exp(-b * 2) - .5, .5)), long=1.7, wide=1.5); crumbs(m, b if b > 0 else -1, 1.5, k_=1.3, dir_=(0, 8, 4)); F_ = fist_(); c0 = m + Vector((0, 5.5, 4))
    for o, v, w_, k_ in big():
        if b > 0:
            v = Vector((v.x, abs(v.y), v.z)); o.hide_render = False; o.location = c0 + v * 5.5 + (v * 26 + Vector((0, 15, 10))) * (1 - math.exp(-b * 1.9)) / 1.9 - up * 4.9 * b * b; o.scale = (.9 + 3.1 * k_ ** 2,) * 3; o.rotation_euler = (w_ * b, 1.6 * w_ * b, w_ * 2)
    e_ = ss(b, .02, .55); near = F_ + Vector((3.2, -3.4, .5)); far_ = m + Vector((19 + 9 * e_, -13 - 15 * e_, -3.5 + 5 * e_)); c = near if t < 0 else far_; at = F_.lerp(m, .3) if t < 0 else m + Vector((0, 3.0 + 3 * e_, .8 - 4 * e_)); L = lights(1, 1 if b < .5 else max(0, 1 - (b - .5) * 3), c, *body_axes()); Z = []; r_ = 14 + 95 * b; run = 1 + 17 * ss(t, .10, .42)
    if t < 0: Z = [(F_, "night", .93, 1), aura(.9, .7), (F_, "coil", 1, .72 + .10 * math.sin(q.t * 40)), (F_, "flare", .8, 1)]
    elif b <= 0:
        Z = [(m, "night", .80, 1), (m, "storm", 1, 7 + 9 * ss(t, .10, .45)), (m, "flare", 1, 1)]
        L += [([p_ for p_, n_ in L_ if n_ <= run], .13 * w_ + .22 * ss(t, .3, BURST), 1, 1) for L_, w_ in GI["cracks"] if L_[0][1] < run - 1]
    else: Z = [(m, "night", .80 * max(0, 1 - b * 3), 1), (m + Vector((0, 4, 3)), "flash", math.exp(-b * 6), 16), (m, "flare", math.exp(-b * 4), 1), (m, "storm", max(0, .8 - b * 4), 15)]
    M = [(m + Vector((x_, 5 + 4 * k, z_)), 4 + 13 * k, .95 * max(0, 1 - b * .75), .85) for x_, z_ in ((0, 2), (-6 * k, -3), (6 * k, 5))] + [(Vector((m.x + r_ * math.cos(a), 52 + r_ * math.sin(a) * .8, m.z - 22)), 6 + 11 * b, .7 * max(0, 1 - b * .7), .35) for a in np.arange(.2, 6.28, .55)] if b > 0 else []
    out = dict(grade="epic", ink=.8, sunaz=-58, time=q.t, hot=ey if b <= 0 else [], hotk=1.2, light=L, mist=M, zap=Z, cam=(c, at, -5, 27 if t >= 0 else 30), shake=.5 * math.exp(-b * 4) if b > 0 else .05 + .10 * (t > 0), wave=[m, b * 1.1] if b > .02 else None)
    if -.001 <= t < .066: out.update(zap=[(m, "cross", max(.15, t / .066), 1)], light=[], mist=[])
    elif 0 < t < .13: out.update(bw=[m, 1], light=[], mist=[], zap=[])
    return out


SHOTS = [(0, lambda: show(hero), wake), (1.6, lambda: show(hero), look), (2.2, lambda: show(hero), smash), (3.45, lambda: show(hero), flight), (4.15, lambda: show(hero), blow)]; END = 6.0
