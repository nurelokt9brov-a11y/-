"""The blow at the falling mountain, above the clouds"""
from p6_rock import *
import p5_town as TW
R0 = 26.0; S_ = {}


def build(need):
    s_ = sun((.80, .10, -.55), 5.0); s_.data.angle = .02; load(); S_["sun"] = s_
    for n in list(GI):
        o = GI[n]
        if hasattr(o, "hide_render"): o.hide_render = True; [setattr(c, "hide_render", True) for c in o.children]
    r = random.Random(3); GI["cr"] = [(bpy.data.objects.new("crumb", rock_bit(i)), Vector((r.uniform(-9, 9), r.uniform(-6, 6), r.uniform(-4, 4))), r.uniform(0, 1.8), r.uniform(-2, 2), r.uniform(.35, 1.5)) for i in range(34)]; [COL.objects.link(q[0]) for q in GI["cr"]]
    rock(7 if set(need) - {0} else 4); shards()


def sc_(who=True):
    def f():
        show(*([hero] if who else [])); RK["o"].hide_render = True; [setattr(o, "hide_render", True) for o, *_ in RK["sh"]]; [setattr(o, "hide_render", True) for o, *_ in GI["cr"]]
    return f


def sunto(d): S_["sun"].rotation_euler = Vector(d).to_track_quat("-Z", "Y").to_euler()
RED = lambda k: (1 + .12 * k, 1 - .22 * k, 1 - .34 * k)


def look(q):
    """he looks up at it. His eyes: dark, then white"""
    sunto((.80, .10, -.55)); k = ss(q.d, .42, .70); L = calm(q.t, (0, 0, 0), -6, k, 0, (0, -3, 1.2), wind=(1.6, .8, .5 + 2.0 * k), chin=-10); h = P.bone_w(hero, "head"); e = q.d
    L = lights(k, 0, (h.x - .1, h.y - 1.25, h.z), P.fwd(-6), P.side_r(-6)) if k > 0 else []
    return dict(grade="epic", ink=.8, sunaz=13, time=q.t, sea=-60, light=L, tint=RED(.5 + .5 * e), cam=((h.x - .10, h.y - 1.25 + .16 * e, h.z - .04), (h.x, h.y, h.z + .13), 3 - 5 * e, 58), shake=.004 + .012 * k, zap=[(h + up * .02, "aura", k, .30), (h, "night", .45 * k, 1)] if k > 0 else [])


V_ = Vector((0, .72, .69)).normalized()                                       # the way from him up to it


def climb(q):
    """straight up through the cloud, it fills the sky"""
    sunto((.55, .60, -.58)); e = q.d; M = Vector((3, 0, 0)) + V_ * 152 * (1 - .40 * e) + Vector((0, 0, 4)); p = Vector((0, 0, -6)) + V_ * (58 * e ** 1.15) + Vector((1.3 * math.sin(q.u * 5), 0, 0)); v = (M - p).normalized(); s = v.cross(up).normalized(); w = s.cross(v)
    fly(.75 + .30 * e, p, 172, pitch=34 - 10 * e, roll=16 * math.sin(q.u * 4)); hero_eyes(1); alive.dress(q.t + 3, -v * 3.4 + up * .2, long=1.7, wide=1.5); place(M, R0, q.t * .10); cam = (p - v * (4.6 - .6 * e) + s * (3.6 - .5 * e) - w * 1.3, p + v * 5.5 - s * (1.2 + .4 * e) + w * .9, -10 + 14 * e, 20)
    mist = [(p + v * (24 * i / 6 - (q.u * 70 + i * 9) % 30) + s * (3.4 * (-1) ** i) + w * (i % 3 - 1) * 2, 2.6, .75 * (1 - ss(e, .25, .6)), .8) for i in range(6)] if e < .6 else []
    return dict(grade="epic", ink=.8, sunaz=0, time=q.t, sea=-26, tint=RED(.6), light=lights(1, 0, cam[0], *body_axes()), mist=mist, cam=cam, shake=.03 + .05 * e, zap=[comet(cam, M, V_ + Vector((.5, 0, .6)), R0, 1, 5), comet(cam, (P.bone_w(hero, "upperleg01.L") + P.bone_w(hero, "head")) / 2 + v * .1, -v + s * .15, .72, 1, 6.5, "|t"), (fist_(), "coil", .5 + .5 * e, .40 + .2 * e), (p + v * 9, "rush", .55 + .45 * e, 1)])


def side(q):
    """from far away: a mountain of fire comes down, one spark goes up to meet it"""
    sunto((-.62, .30, -.55)); e = q.d; D = Vector((0, .62, .78)).normalized(); M = Vector((0, 30, 44)) + D * 62 * (1 - e); p = Vector((0, 30, 44)) - D * (R0 + 1 + 37 * (1 - e) ** 1.1); hero.location = (0, 0, -900); hide(hero, True); place(M, R0, q.t * .10); cam = ((112 - 8 * e, -6, 16), (0, 14 + 10 * e, 40 - 6 * e), -4 + 3 * e, 24)
    tr = [p - D * j * 1.8 for j in range(26)]; L = [([a, b_], .55 * (1 - j / 26) ** 1.3 + .02, 1 - j / 27, 1) for j, (a, b_) in enumerate(zip(tr, tr[1:]))]
    return dict(grade="epic", ink=.8, sunaz=-82, time=q.t, sea=-14, tint=RED(.35), light=L, cam=cam, shake=.10 + .5 * e ** 4, zap=[comet(cam, M, D, R0, 1, 5.5), (p, "flare", .6 + .4 * e, 1), (p, "flash", .55, 2.2)], mist=[(Vector((20, 0, -8)), 16, .5, .5), (Vector((-20, 60, -6)), 24, .5, .5)])


C0 = Vector((0, 34, 40)); N_ = -Vector((-.12, .80, .58)).normalized()


def wound():
    """the place his fist lands and the cracks that start there"""
    if "m" not in S_:
        place(C0, R0, .9); bpy.context.view_layer.update(); o = RK["o"]; im = o.matrix_world.inverted()
        def ray(d_): ok, p_, *_ = o.ray_cast(im @ (C0 + d_ * R0 * 2), (im.to_3x3() @ -d_).normalized()); return o.matrix_world @ p_ if ok else None
        S_["m"] = ray(N_); r = random.Random(9); a = N_.cross(up).normalized(); b = a.cross(N_); CK = S_["ck"] = []; lay = [(i / 11 * 6.283 + r.uniform(-.2, .2), 0.0, 0, 34, 1.0, None) for i in range(11)]
        while lay:
            g, th, n0, n1, w_, pos = lay.pop(); L_ = []; x, y = pos or (0, 0)
            for n_ in range(n0, n1):
                g += r.gauss(0, .34); x += math.cos(g) * .058; y += math.sin(g) * .058; l = math.hypot(x, y); d_ = N_ * math.cos(l) + (a * x + b * y) / max(l, 1e-6) * math.sin(l); p_ = ray(d_)
                if p_ is None: break
                L_.append((p_ + d_ * .30, n_))
                if r.random() < .13 and w_ > .5: lay.append((g + r.choice((-1, 1)) * .8, 0, n_, min(n1, n_ + 10), w_ * .55, (x, y)))
            len(L_) > 1 and CK.append((L_, w_))
    return S_["m"]


def fist(q):
    """darkness and one burning fist, a metre from the stone"""
    sunto((.55, .60, -.58)); m = wound(); place(C0, R0, .9); t = q.u - q.len; fly(.87 + .3 * q.d, m + N_ * (1.15 - t * 7) - up * .45, 176, pitch=24); hero_eyes(1); alive.dress(q.t + 3, N_ * 3 + up * .3, long=1.7, wide=1.5); F_ = fist_(); c = F_ + Vector((3.2, -2.6, -.3)); return dict(grade="epic", ink=.8, sunaz=0, time=q.t, sea=-14, light=lights(1, 0, c, *body_axes()), cam=(c, F_.lerp(m, .3), -6 + 6 * q.d, 30), shake=.05, zap=[(F_, "night", .90, 1), aura(.9, .7), (F_, "coil", 1, .72 + .10 * math.sin(q.t * 40)), (F_, "flare", .8, 1)])


def cracks(q):
    """light runs through the whole mountain. No sound"""
    sunto((.55, .60, -.58)); m = wound(); place(C0, R0, .9); fly(1.30, m + N_ * 1.05 - up * .45, 176, pitch=24); hero_eyes(1); alive.dress(3, N_ * 2.4, long=1.7, wide=1.5); e = q.d; run = 2 + 34 * e ** 1.3; cam = (m + Vector((34 + 10 * e, -26 - 14 * e, -6)), m + Vector((0, 9, 8)), -5, 24); L = [([p_ for p_, n_ in L_ if n_ <= run], .20 * w_ + .34 * e ** 3, 1, 1) for L_, w_ in S_["ck"] if L_[0][1] < run - 1]
    return dict(grade="epic", ink=.8, sunaz=-52, time=q.t, sea=-14, light=L, cam=cam, shake=.04 + .5 * e ** 3, zap=[(m, "night", .86, 1), (m, "storm", 1, 9 + 16 * e), (m, "flare", 1, 1)])


def shatter(q):
    """then it is not there any more"""
    sunto((.55, .60, -.58)); m = wound(); t = q.u; RK["o"].hide_render = True; b = t; ex = (1 - math.exp(-b * 1.55)) / 1.55
    for o, v, w_, k_ in RK["sh"]:
        o.hide_render = False; w = v.normalized(); o.location = C0 + v * R0 * .86 + (w * (44 + 80 * k_) + V_ * 34) * ex - up * 2.6 * b * b; o.scale = (R0 * (.10 + .24 * (1 - k_) ** 2),) * 3; o.rotation_euler = (w_ * (1 + b * 1.3), 1.6 * w_ * b, w_ * 2)
    fly(1.30, m + N_ * (1.05 + 7 * (1 - math.exp(-b * 1.2))) - up * .45, 176, pitch=24 - 20 * ss(b, .3, 1.2)); hero_eyes(1); alive.dress(q.t + 3, N_ * 3.2 * math.exp(-b) + Vector((.8, 0, .4)), long=1.7, wide=1.5); crumbs(m, b + .02, 2.0, k_=1.3, dir_=tuple(-N_ * 14)); e = ss(b, 0, 1.4); cam = (m + Vector((44 + 16 * e, -40 - 26 * e, -6 + 4 * e)), m + Vector((0, 11 - 4 * e, 9 - 5 * e)), -5 + 3 * e, 24)
    Z = [(C0, "flash", 1.0 * math.exp(-b * 2.0), 40), (C0, "flare", math.exp(-b * 1.6), 1), (C0, "storm", max(0, .9 - b * 1.6), 34)] + [(o.location.copy(), None, 0, 0) for o in []]; big_ = sorted(RK["sh"], key=lambda s: s[3])[:26]
    for o, v, w_, k_ in big_: Z.append(comet(cam, o.location, (C0 - o.location) if (C0 - o.location).length > 1 else up, o.scale[0] * (.55 + .4 * ((k_ * 37) % 1)) * (1 - .55 * ss(b, .5, 2.4)), min(1, b * 2.5), (3.0 + 5.5 * ((k_ * 91) % 1)) * min(1, .5 + b), "|t"))
    M_ = [(C0 + Vector((x, y, z)) * (1 + 1.6 * ex), 11 + 17 * ex, .85 * max(0, 1 - b * .42), .85) for x, y, z in ((0, 10, 0), (-14, 4, 8), (12, 6, -9), (4, -8, 14))]
    return dict(grade="epic", ink=.8, sunaz=-52, time=q.t, sea=-14, cam=cam, shake=1.1 * math.exp(-b * 3), mist=M_, zap=Z, wave=[C0, b * .8] if b > .03 else None)


CUT = [("look", sc_(), look, 1.5), ("climb", sc_(), climb, 1.6), ("side", sc_(False), side, 1.3), ("fist", sc_(), fist, .5), ("cracks", sc_(), cracks, .7), ("shatter", sc_(), shatter, 2.6)]
SHOTS, STEP, END = timeline(CUT, [c[0] for c in CUT])
