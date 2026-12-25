"""Part 4, 25.4 - 45.8 s: the punch goes through him and the wall falls; Mia draws the circle without an end; someone waits outside"""
from gate_set import *
from champ_act import champ_stand, champ_eyes, brows, ctop
from room_set import tube, sheet
from p4_face import mface, base
G = {}; CY = Y - 3.4; HIT = 25.95; WT = 27.75; HP = Vector((0, Y - 6.2, 0))    # hits him, reaches the wall; where the hero kneels
FAR = Vector((.6, Y + 14, 0))


def build(need):
    build_gate(); G["scan"] = Scanner(CT[4], "R", 1.15, "oldscan"); [setattr(o, "hide_render", True) for o in G["scan"].root.children_recursive]; cloak()


def cloak():
    """a long worn cloak with a hood; under it only a dark face and a grey beard"""
    c, dk = M("#6a5a62", shade="#3c3048", blotch=.5, bscale=2.0), M("#2a2236", shade="#1c1628"); L = []
    def body(u, v):                                                          # u round, v from the ground up
        a = 2 * math.pi * u; r = .44 - .20 * v ** .8 + .035 * (1 - v) * math.sin(a * 9) + .02 * math.sin(a * 5 + v * 4); z = .04 + 1.44 * v + .03 * (1 - v) * math.sin(a * 7); sh = 1 + .32 * math.exp(-((v - .93) / .10) ** 2) * abs(math.cos(a)); return (r * sh * math.cos(a), r * .82 * math.sin(a), z)
    def hood(u, v):                                                          # open to -y
        h_ = 28 * (1 - v ** 3); a = R(-90 + h_ + (360 - 2 * h_) * u); b = v * math.pi * .60; r = .185 + .012 * math.sin(a * 6); x, y = r * math.cos(a) * math.cos(b * .98 - .25), r * 1.12 * math.sin(a) * math.cos(b * .98 - .25); return (x, y + .02 + .05 * v, 1.50 + .30 * math.sin(b) + .02)
    L.append(sheet("cloak", body, 120, 30, c, .015)); L.append(sheet("cloak", hood, 60, 24, c, .02)); L.append(lathe_("cloak", [(.0, 0), (.23, .0), (.20, .05), (.13, .10), (.0, .11)], (0, 0, 1.43), c)); G["cloak"] = L
    e = bpy.data.objects.new("cloakE", None); COL.objects.link(e); G["ce"] = e
    for o in L:
        o.parent = e; o.pass_index = 5
    sl = sheet("cloak", lambda u, v: ((.105 - .035 * v + .008 * math.sin(6 * math.pi * u)) * math.cos(2 * math.pi * u), (.105 - .035 * v) * math.sin(2 * math.pi * u), v), 40, 10, c, .008); sl.pass_index = 5; G["sleeve"] = sl


def lathe_(*a, **k):
    from hall_set import lathe
    return lathe(*a, **k)


def s_(*rk, wall=-1, old=False):
    def f():
        show(*rk); noise_off(); wall_at(wall); [setattr(o, "hide_render", not old) for o in G["cloak"] + [G["sleeve"]]]; [setattr(o, "hide_render", True) for o in G["scan"].root.children_recursive]; wipe("inf", "nib", "mk1", "mk2")
    return f


def flung(a, c0):
    """the Champion after the blow, a = seconds: he folds round the fist, is torn off the ground and turns over slowly in the air, everything loose trails behind him"""
    K = lambda *v: kf(a, list(zip((0, .07, .22, .55, 1.0, 1.55), v))); w = math.sin; wv = math.exp(-a * 5) * w(a * 34)
    for pb in champ.pose.bones:
        pb.matrix_basis = Matrix()
    d = P.base_pose(); d.update({"upperleg01__L": (K(-46, -58, -78, -62, -44, -58) + 6 * w(a * 5), 0, -14), "lowerleg01__L": (K(46, 40, 28, 44, 62, 50) + 9 * w(a * 6 + 1), 0, 0), "upperleg01__R": (K(28, -20, -66, -40, -62, -34) + 6 * w(a * 5.6 + 2), 0, 18), "lowerleg01__R": (K(16, 30, 20, 62, 40, 66) + 9 * w(a * 6.5), 0, 0), "foot__L": (K(0, 10, 26, 18, 10, 14), 0, 0), "foot__R": (K(0, 10, 24, 20, 14, 10), 0, 0),
                              "spine05": (K(10, 24, 30, 14, 2, 8) + 4 * wv, 0, K(8, 0, -6, -10, -6, 0)), "spine03": (K(6, 22, 26, 12, -2, 6) + 6 * wv, 0, K(14, 4, -8, -14, -8, 0)), "neck01": (K(-6, 14, 16, 4, -8, 2) + 8 * wv, 0, 0), "head": (K(-8, 22, 18, 2, -14, 0) + 10 * wv, 0, K(0, 8, 16, 20, 12, 8))})
    P.fist(d, "R", K(1, .8, .3, .15, .2, .3)); P.fist(d, "L", K(1, .7, .25, .2, .15, .3)); y = c0.y + .55 * (1 - math.exp(-a * 11)) + 1.05 * a; champ.scale = (1.3,) * 3; P.place(champ, (c0.x + .10 * a, y, 0), 0); P.pose_rig(champ, d, {}); S.ground(champ); champ.location.z += .10 * ss(a, .02, .2) + .85 * (1 - (1 - min(1, a / 1.25)) ** 2); bpy.context.view_layer.update()
    c = P.bone_w(champ, "spine05"); champ.matrix_world = Matrix.Translation(c) @ Matrix.Rotation(R(-K(0, 4, 18, 40, 62, 78)), 4, "X") @ Matrix.Rotation(R(K(0, 0, 6, 16, 26, 34)), 4, "Z") @ Matrix.Translation(-c) @ champ.matrix_world; bpy.context.view_layer.update()
    back = Vector((0, -1, 0)); T_ = {}                                       # the arms are left behind the body: they point back to where he came from and wave
    for sd, g in (("R", 1), ("L", -1)):
        sh = P.bone_w(champ, "upperarm01." + sd); o = P.bone_w(champ, "upperarm01." + ("L" if sd == "R" else "R")); out = (sh - o).normalized(); ln = .56 + .06 * w(a * 7 + g); T_[sd] = (sh + (back * K(.7, .9, 1, .9, .7, .6) + out * (.28 + .22 * w(a * 5 + 1.5 * g) + .4 * ss(a, .3, 1.2)) + up * (.10 + .30 * w(a * 4.4 + g) + K(0, 0, 0, .15, .35, .45))).normalized() * ln, sh + out * .7 - up * .5 + back * .1)
    F.hand_ik(champ, T_); bpy.context.view_layer.update(); return P.bone_w(champ, "head")


def through(q):
    """the punch does not stop at him: he folds, leaves the ground and sails to the wall in slowed time"""
    t = q.t - HIT; a = max(0, t); hit = Vector((.0, CY - .42, 1.52)); face(hero, eyes="strain" if t < .5 else "open", brows="hard" if t < .5 else "down", mouth=-1 if t < -.05 else -2 if t < .45 else 0, smile=0, look=(0, .3))
    strike(hero, (0, CY - 1.15, 0), 180, t, hit); e = ss(a, .1, 1.5); hd = Vector((0, CY, 1.9))
    if a < .02:
        champ_punch((0, CY, 0), 0, -.62 + min(0, t) * .2, hit); sL = P.bone_w(champ, "upperarm01.L"); o_ = -P.side_r(0); arms(champ, 0, None, (sL + o_ * (.36 + .10 * ss(t, -.5, 0)) - up * .40 + Vector((0, -.10, 0)), sL + o_ * .8 - up * .2 + Vector((0, .6, 0)))); champ_eyes(Vector((0, -1, -.3)))
    else:
        hd = flung(a, Vector((0, CY, 0))); champ_eyes(Vector((0, -1, .2))); brows(-1.4)
    DUST["d"].at(t, (0, CY - .3, .3), 10, 2.2, (90, 120), life=1.2); DUST["r"].at(t - .02, (0, CY + .1, .1), 7, 5.0, (90, 150), life=2.4) if t > .02 else None; [setattr(r_[0], "scale", r_[0].scale * (.22 + .06 * (n_ % 4))) for n_, r_ in enumerate(DUST["r"].o) if t > .02 and not r_[0].hide_render]
    return base(cam=((-4.3 + .5 * e, CY - 2.5 - .5 * e, .82 - .12 * e), (.05, CY - .25 + 1.05 * e, 1.50 + .30 * e), 2.5 - 6 * e, 27), shake=.20 * math.exp(-t * 4) if t >= 0 else 0, wave=[hit, a * 1.4] if -.01 <= t < .5 else None, nums=[(top(hero), "0", 10000)], ink=.8)


def falls(q):
    """the wall: one crack, then everything goes, and light comes in"""
    t = q.t - WT; wall_at(t); strike(hero, (-.95, CY - 1.15, 0), 180, 1.5 + max(0, t), (-.95, CY - .42, 1.50), back=lambda x: Vector((-.95, CY - .46, 1.50)) - up * .34 * ss(t, .5, 1.8) - Vector((0, .16, 0)) * ss(t, .5, 1.8))
    if t < .10:                                                              # slowed time is over: he goes into the wall like a shell
        y = CY + 1.4 + (Y - .55 - CY - 1.4) * min(1, max(0, (t + .30) / .30)) ** 1.6; flung(1.0 + (t + .3), Vector((.05, y - .55 - 1.05 * (1.3 + t), .0)))
    else:
        hide(champ)
    DUST["w"].at(t - .1, (0, Y + 1.0, .5), 22, 7, (90, 150), life=2.6); DUST["r"].at(t, (0, Y, 1.5), 10, 8, (90, 90), life=3); return base(cam=((-1.7 + .3 * q.d, CY - 13.5 - 1.6 * q.d, 1.9 + .5 * q.d), (.2, Y, 6.6 - 1.6 * ss(q.d, .3, 1)), -1.5, 22), shake=.16 * math.exp(-max(0, t) * 1.2) if t >= 0 else 0, nums=[(top(hero), "0", 10000)], ink=.6)


def mia_run(q):
    """she runs into his arms"""
    from street_set import walk_pose, NPH
    t = q.t; u = q.u; k = ss(u, .95, 1.25); kneel(ss(u, .1, .8), t, hug=ss(u, .9, 1.3)); y = HP.y + 5.6 - 4.9 * min(1, u / 1.2); mia.scale = (1.17,) * 3; ph = u * 2.6; sw = math.sin(ph * 2 * math.pi); yaw = 0
    d = {"upperleg01__L": (-22 - 46 * sw, 0, 0), "lowerleg01__L": (34 + 34 * max(0, -math.cos(ph * 2 * math.pi)), 0, 0), "upperleg01__R": (-22 + 46 * sw, 0, 0), "lowerleg01__R": (34 + 34 * max(0, math.cos(ph * 2 * math.pi)), 0, 0), "spine05": (10, 0, 0), "spine03": (6, 0, 0), "head": (-6, 0, 0)} if k < .5 else {"upperleg01__L": (-10, 0, 0), "lowerleg01__L": (14, 0, 0), "spine05": (10, 0, 0), "spine03": (8, 0, 0)}
    pose(mia, (.16, max(y, HP.y + .62), 0), yaw, d, None, headw=1.12); f, s = P.fwd(yaw), P.side_r(yaw); sR, sL = P.bone_w(mia, "upperarm01.R"), P.bone_w(mia, "upperarm01.L"); e = lambda sh, g, z: (sh - up * .12 + f * .16 * z + s * g * .08).lerp(sh + f * .30 + up * .06 + s * g * .05, ss(u, .7, 1.1)); arms(mia, yaw, (e(sR, 1, sw), sR + s * .4 - up * .4 - f * .3), (e(sL, -1, -sw), sL - s * .4 - up * .4 - f * .3)); mface(eyes="happy" if u > 1.0 else "open", mouth="laugh", brows="up", look=(0, 0)); return base(cam=((-2.9 + .25 * q.d, HP.y - 2.5 + .2 * q.d, 1.12), (.0, HP.y + .9 - .5 * q.d, .98), 1.5, 29), nums=[(top(hero), "0", 3), (top(mia), "9", 4)])


def kneel(k, t, hug=0.0, yaw=180, turn=0):
    d = {"upperleg01__L": (-10 - 78 * k, 0, -9), "lowerleg01__L": (12 + 76 * k, 0, 0), "upperleg01__R": (4 * k, 0, 9), "lowerleg01__R": (12 + 80 * k, 0, 0), "foot__R": (32 * k, 0, 0), "spine05": (5, 0, 0), "spine03": (6 + 1.2 * math.sin(t * 3), 0, 0), "head": (2, 0, 0), **{"finger%d-%d__%s" % (a, b, c): (14, 0, 0) for a in (2, 3, 4, 5) for b in (1, 2) for c in "LR"}}; pose(hero, tuple(HP), yaw, d, None, headw=1.0); S.ground(hero); bpy.context.view_layer.update(); f, s = P.fwd(yaw), P.side_r(yaw); sR, sL = P.bone_w(hero, "upperarm01.R"), P.bone_w(hero, "upperarm01.L"); kn = P.bone_w(hero, "lowerleg01.L"); r0, l0 = sR - up * .47 + s * .13 + f * .10, (sL - up * .47 - s * .13 + f * .10).lerp(kn + up * .07, k)
    arms(hero, yaw, (r0.lerp(sR + f * .42 - s * .06 - up * .10, hug), sR + s * .5 - up * .5 - f * .3), (l0.lerp(sL + f * .42 + s * .06 - up * .16, hug), sL - s * .5 - up * .5 - f * .3))
    if turn:
        S.turn(hero, "head", Matrix.Rotation(R(turn), 3, "Z")); bpy.context.view_layer.update()
    face(hero, eyes="soft", brows="calm", smile=1.4, look=(0, 0)); return f, s


D0, D1 = 31.95, 34.85


def band(k, deg):
    """the red sign on his headband, k = how much of it is drawn; deg = the direction it looks to (as a yaw); returns the last point and the way out"""
    hb = next(o for o in hero.children_recursive if o.name.startswith("Cylinder")); c = sum((hb.matrix_world @ Vector(v) for v in hb.bound_box), Vector()) / 8; n = (hb.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized(); fw = P.fwd(deg); fw = (fw - n * n.dot(fw)).normalized(); rt = n.cross(fw).normalized(); b_ = part(hero, "kai_head"); mi = b_.matrix_world.inverted(); m3 = mi.to_3x3()
    def on_(a, h):
        d_ = fw * math.cos(R(a)) - rt * math.sin(R(a)); st = c + n * h + d_ * .6; ok, l_, *_r = b_.ray_cast(mi @ st, (m3 @ -d_).normalized()); return (b_.matrix_world @ l_ if ok else c + d_ * .16) + d_ * .005
    N = max(3, int(91 * k)); pts = [on_(29 * math.sin(x), .062 + .029 * math.sin(2 * x)) for x in [2 * math.pi * i / 90 * 1.01 + 4.94 for i in range(N)]]; o = tube("inf", pts, .0068, K.flat("marker_ink", "#d8304e")); o["noink"] = 1; o.visible_shadow = False; return pts[-1], (pts[-1] - c).normalized(), c, n


def draws(q, lift=0.0):
    """she draws the circle that has no end"""
    t = q.t; k = min(1, max(.02, (t - D0) / (D1 - D0))); wipe("inf", "nib", "mk1", "mk2"); kneel(1, t, yaw=205); f, s = P.fwd(205), P.side_r(205); face(hero, eyes="soft", brows="calm", smile=1.5, look=(0, .3)); tip, od, c, n = band(k, 180 - 180 + 205 - 0); mp = HP + P.fwd(205) * .62 + P.side_r(205) * .20; my = 205 - 180 + 8; mia.scale = (1.17,) * 3; dd = {"upperleg01__L": (-3, 0, 0), "lowerleg01__L": (5, 0, 0), "spine03": (3, 0, 0), "head": (2, 0, 0)}; P.fist(dd, "R", .6); pose(mia, (mp.x, mp.y, 0), my, dd, None, headw=1.12); mf, ms = P.fwd(my), P.side_r(my)
    if t > D1 + .05:
        tip = tip + od * (.16 * ss(t, D1, D1 + .3)) - up * .12 * ss(t, D1, D1 + .3)
    sR, sL = P.bone_w(mia, "upperarm01.R"), P.bone_w(mia, "upperarm01.L"); dr = (sR - up * .02 - tip).normalized(); wr = tip + dr * .115 - up * .035; arms(mia, my, (wr, sR + ms * .45 - up * .5), (P.bone_w(hero, "upperarm01.R") + up * .06 + (sL - P.bone_w(hero, "upperarm01.R")).normalized() * .05, sL - ms * .4 - up * .5)); g_ = (P.bone_w(mia, "finger2-1.R") + P.bone_w(mia, "finger1-3.R", True)) / 2; a = tip + od * .003; ax = (g_ - a).normalized(); L_ = max((g_ - a).length + .045, .19); qq = ax.to_track_quat("Z", "Y").to_euler()
    for nm, u0, u1, r0, r1, cc in (("nib", 0, .014, .0025, .006, K.flat("marker_ink", "#d8304e")), ("mk1", .014, .040, .0085, .0095, M("#d8304e", shade="#8c2848")), ("mk2", .040, L_, .0095, .0095, M("#f3e8d4", shade="#a493a8"))):
        o = cyl(nm, a + ax * (u0 + u1) / 2, r0, u1 - u0, cc, n=16, r2=r1); o.rotation_euler = qq; o.pass_index = 5
    mface(eyes="happy" if t > D1 else "open", mouth="smile" if t > D1 else "flat", brows="up", look=(0, .3)); return tip, c


def draw_(q):
    tip, c = draws(q); f, s = P.fwd(205), P.side_r(205)
    if q.n == 0 or "dc" not in G:
        G["dc"] = c.copy()
    c = G["dc"]; e = ss(q.d, 0, 1); return base(cam=(c + f * (1.45 - .35 * e) - s * (1.25 - .15 * e) + up * (.10 + .05 * e), c + f * .16 - s * .03 - up * .07, 2 - 3 * q.d, 34), nums=[(top(hero), "0", 10000)] if False else [])


def pair_(q, sm=1.5):
    t = q.t; q2 = type("Q", (), dict(t=max(t, D1 + 1), n=q.n, d=q.d, u=q.u)); draws(q2); wipe("nib", "mk1", "mk2"); yh = 24; d = {"upperleg01__L": (-8, 0, -5), "lowerleg01__L": (13, 0, 0), "spine03": (1.2 * math.sin(t * 2.4), 0, 0), "head": (0, 0, 0), **{"finger%d-%d__%s" % (a, b, c): (16, 0, 0) for a in (2, 3, 4, 5) for b in (1, 2) for c in "LR"}}; H_ = Vector((-.10, HP.y, 0)); wipe("inf"); pose(hero, tuple(H_), yh * .3, d, None, headw=1.0); mia.scale = (1.17,) * 3; M_ = H_ + Vector((.52, -.02, 0)); pose(mia, tuple(M_), -14, {"upperleg01__L": (-3, 0, 1), "lowerleg01__L": (5, 0, 0), "spine03": (2 + math.sin(t * 2.8), 0, 0), "head": (-10, -4, 0)}, None, headw=1.12); f, s = P.fwd(yh * .3), P.side_r(yh * .3); mf, ms = P.fwd(-14), P.side_r(-14); sR, sL = P.bone_w(hero, "upperarm01.R"), P.bone_w(hero, "upperarm01.L"); mR, mL = P.bone_w(mia, "upperarm01.R"), P.bone_w(mia, "upperarm01.L")
    arms(hero, yh * .3, (sR - up * .47 + s * .13 + f * .08, sR + s * .5 - f * .6 - up * .3), (mL.lerp(mR, .15) + up * .05 - mf * .06, sL - s * .3 - up * .5 - f * .3, -s * .9 + f * .2 - up * .3, up * .5 + f * .6)); arms(mia, -14, (mR - up * .30 + ms * .07 + mf * .06, mR + ms * .4 - mf * .4 - up * .3), (mL - up * .30 - ms * .07 + mf * .06, mL - ms * .4 - mf * .4 - up * .3)); band(1, yh * .3); face(hero, eyes="soft", brows="calm", smile=sm, look=(.5 if t < 36.7 else 0, -.3 if t < 36.7 else 0)); return H_


def never(q):
    """you were never zero: the zero over his head turns into the sign"""
    t = q.t; pair_(q); mface(eyes="closed" if q.n in (12, 13) else "open", mouth="smile", brows="up", look=(-.4, .6)); T0 = 36.05; h = Vector((.10, HP.y, 1.52)); return base(cam=(h + Vector((-.75 + .15 * q.d, -3.0 + .25 * q.d, -.02)), h + Vector((.06, 0, .10)), 1, 31), nums=[(top(hero), "0" if t < T0 else "∞", 10000)], pop=1 - .75 * ss(t, T0 - .2, T0) if t < T0 else max(.3, pop(t, T0)))


def strong(q):
    """too strong to count"""
    t = q.t; H_ = pair_(q, 1.2); mface(eyes="happy", mouth="smile", brows="up", look=(0, 0)); e = ss(q.d, 0, 1); return base(cam=((-1.9 + .9 * e, H_.y - 5.6 - 1.2 * e, .55 + .25 * e), (.25, H_.y + 1, 1.95 + .25 * e), 0, 26), nums=[(top(hero), "∞", 10000), (top(mia), "9", 4)], pop=1 + .04 * math.sin(t * 5), haze=1.0)


def old(t, lift=0.0, yaw=0):
    """the one who was sent away fifty years ago"""
    m = CT[4]; stand_pose(m, 0, tuple(FAR), yaw, headw=1.0, kind="wait", hp=10 - 6 * lift); f, s = P.fwd(yaw), P.side_r(yaw); sh = P.bone_w(m, "upperarm01.R")
    if lift > 0:
        arms(m, yaw, ((sh - up * .45 + s * .16 + f * .06).lerp(sh + up * .21 + f * .27 + s * .06, lift), (sh + s * .6 - up * .5).lerp(sh + f * .6 - up * .8 + s * .12, lift), up * .9 + f * .1 - s * .1, -s * .8 + f * .5))
    for o in m.children_recursive:                                           # only the hand is seen, all the rest is in the cloak
        o.hide_render = not ("skin" in o.name.lower() or "body" in o.name.lower() or "arm" in o.name.lower()) or "head" in o.name.lower()
    e = G["ce"]; e.location = FAR + Vector((0, .02, 0)); e.rotation_euler = (0, 0, R(yaw)); el, wr = P.bone_w(m, "lowerarm01.R"), P.bone_w(m, "lowerarm02.R", True); a, b = sh.lerp(el, .25), el.lerp(wr, .62 - .42 * ss(lift, .6, 1)); ax = b - a; o = G["sleeve"]; o.location = a; o.rotation_euler = ax.to_track_quat("Z", "Y").to_euler(); o.scale = (1.15, 1.15, ax.length); return m, el, wr, f, s


def road(key, *views):
    """the stones between the camera and the old one are taken away, and those round him"""
    if key not in G:
        G[key] = []
        for o, *_ in BL:
            rad = .62 * max(o.dimensions) + .25; c = o.location
            for cam, ft in views:
                for z in (.2, 1.0, 1.8):
                    a, b = Vector(cam), Vector(ft) + up * z; k = min(1, max(0, (c - a).dot(b - a) / (b - a).length_squared))
                    if ((a + (b - a) * k - c).length < rad or (Vector((c.x, c.y, 0)) - FAR).length < rad + 1.2) and o not in G[key]:
                        G[key].append(o)
    [setattr(o, "hide_render", True) for o in G[key]]


def waiting(q):
    """beyond the fallen stones, in the red light"""
    t = q.t; [setattr(o, "hide_render", True) for o in (G["sleeve"],)]; old(t); stand_pose(hero, 1, (-.10, HP.y + 8.6, 0), 180, headw=1.0, kind="wait", br=1.4 * math.sin(t * 2.3)); band(1, 180); DUST["w"].off(); road("r1", ((-1.55, HP.y + 5.4, 1.6), FAR), ((-1.30, HP.y + 5.9, 1.6), FAR), ((-1.4, HP.y + 5.4, 1.6), (-.10, HP.y + 8.6, 0))); return base(cam=((-1.55 + .25 * q.d, HP.y + 5.4 + .5 * q.d, 1.60), (.45, FAR.y, 1.55), 0, 36), nums=[(top(hero), "∞", 10000)], haze=1.5, ink=.8)


def raises(q):
    t = q.t; [setattr(o, "hide_render", False) for o in (G["sleeve"],)]; k = ss(t, 41.45, 42.3); m, el, wr, f, s = old(t, k); sc_(True, m, el, wr, f, s); road("r2", ((FAR.x - 1.15, FAR.y - 3.4, 1.05), FAR), ((FAR.x - 1.0, FAR.y - 3.05, 1.05), FAR)); return base(cam=((FAR.x - 1.15 + .15 * q.d, FAR.y - 3.4 + .35 * q.d, 1.05), (FAR.x - .06, FAR.y, 1.36), -2, 31), nums=[], haze=1.2)


def sc_(on, m, el, wr, f, s, txt="0"):
    G["scan"].root.scale = (1.15,) * 3
    for o in G["scan"].root.children_recursive:
        o.hide_render = not on
    [setattr(o, "rotation_euler", (0, 0, 0)) for o in G["scan"].root.children if "band" not in o.name]; G["scan"].show(txt, "#ff5a4a"); G["scan"].follow(f * .95 + up * .1, .80)


def last(q):
    """his scanner says zero"""
    t = q.t; m, el, wr, f, s = old(t, 1); G["sleeve"].hide_render = False; sc_(True, m, el, wr, f, s, "0" if t > 43.7 or (q.n // 3) % 2 == 0 else ""); c = G["scan"].root.location.copy(); road("r3", ((c.x, c.y - 1.2, c.z), FAR)); e = ss(q.d, 0, .6); return base(cam=(c + f * (1.0 - .42 * e) - s * .10 + up * .03, c + up * (.09 - .06 * e), 0, 42), nums=[], ink=1.0, haze=1.0)


SHOTS = [(25.4, s_(hero, champ), through), (27.45, s_(hero, champ), falls), (30.55, s_(hero, mia, wall=20), mia_run), (32.0, s_(hero, mia, wall=20), draw_), (35.25, s_(hero, mia, wall=20), never), (36.65, s_(hero, mia, wall=20), strong), (38.65, s_(hero, CT[4], wall=20, old=True), waiting), (41.2, s_(CT[4], wall=20, old=True), raises), (42.75, s_(CT[4], wall=20, old=True), last)]; END = 45.6
