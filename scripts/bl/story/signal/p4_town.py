"""Part 4, 8.5 - 25.4 s: through one building, through five, he gets up; the scanner climbs, 9,999, and then zero"""
from stage import *
from street_set import stand_pose, walk_pose, NPH
G = {}; HS = []; B = 1.55; FY = 0.0                                          # block size; the houses' fronts stand at y = 0 and look to -y
LINE = -.2; XS = (-22, -11, 0, 11, 22)


def build(need):
    s_ = sun((.45, .62, -.66), 3.6); s_.data.angle = .006; ns = lambda o: (setattr(o, "visible_shadow", False), o)[1]; r = random.Random(6)
    mesh("ground", [(-120, -60, 0), (120, -60, 0), (120, 120, 0), (-120, 120, 0)], [(0, 1, 2, 3)], M("#8a8296", shade="#4a3f68", blotch=.6, bscale=.5, mix2="#9a92a2")); mesh("walk", [(-120, -3.2, .02), (120, -3.2, .02), (120, 1, .02), (-120, 1, .02)], [(0, 1, 2, 3)], M("#cdb9a6", shade="#8a7096", blotch=.5, bscale=.9)); box("kerb", (0, -3.25, .04), (240, .2, .10), M("#e4d6c4", shade="#9a86a8"))
    trim, gl, gl2 = M("#f0e2c8", shade="#a18cb0"), M("#5f8aa8", shade="#3a5a88", blotch=.2), K.flat("litw", "#ffd98a"); COLS = (("#c9704e", "#7c3c58"), ("#d9b070", "#8c6a7c"), ("#6fa394", "#42647e"), ("#c98a8a", "#80527a"), ("#8a8ec4", "#50508c"))
    me = lambda f: (lambda b0: (f(), [o for o in bpy.data.objects if o not in b0])[1])(set(bpy.data.objects))
    from street_set import fuse
    for hi, x0 in enumerate(XS):
        c, sh = COLS[hi]; m = M(c, shade=sh, blotch=.35, bscale=1.0); nx, nz = 5, 5 + (hi * 2) % 3; w = nx * B; h = nz * B; kinds = []
        for kind in range(3):                                                # window dark, window lit, plain with a ledge
            def f(kind=kind):
                box("b", (0, .22, 0), (B - .02, .44, B - .02), m, bev=.03)
                if kind < 2:
                    box("b", (0, -.03, .05), (.84, .10, 1.06), trim, bev=.02); box("b", (0, -.07, .05), (.66, .06, .88), gl2 if kind else gl); box("b", (0, -.10, .05), (.05, .05, .88), trim); box("b", (0, -.12, -.54), (1.0, .22, .09), trim, bev=.02)
                else:
                    box("b", (0, -.03, 0), (B - .02, .08, .16), trim)
            kinds.append(fuse(me(f), "blk%d_%d" % (hi, kind)))
        H_ = dict(x=x0, w=w, h=h, bl=[]); core = box("core", (x0, 3.4, h / 2), (w - .1, 5.9, h), M("#4a3a58", shade="#2c2140", blotch=.4)); H_["core"] = core; ro = box("roof", (x0, 3.2, h + .12), (w + .3, 6.9, .28), trim, bev=.04); H_["roof"] = ro; H_["side"] = [box("sidew", (x0 + sg * (w / 2 - .12), 3.4, h / 2), (.26, 6.2, h), m) for sg in (-1, 1)]
        for i in range(nx):
            for j in range(nz):
                k = 2 if j == nz - 1 else (1 if r.random() < .3 else 0); o = bpy.data.objects.new("fb", kinds[k]); COL.objects.link(o); p = Vector((x0 - w / 2 + (i + .5) * B, FY, (j + .5) * B)); o.location = p; H_["bl"].append((o, p, Vector((r.uniform(-1, 1), r.uniform(.5, 1), r.uniform(0, 1))), r.uniform(-3, 3)))
        HS.append(H_)
    for i in range(26):                                                      # the city behind
        x = -90 + i * 7.3 + r.uniform(-1, 1); h = r.uniform(10, 26); c, sh = COLS[(i * 3) % 5]; ns(box("far", (x, 24 + r.uniform(0, 16), h / 2), (6.6, 6, h), M(c, shade=sh, blotch=.3))); 
        for j in range(int(h / 2.4)):
            for q in range(3):
                ns(box("farw", (x - 2 + 2 * q, 20.9 + 0, 1.6 + 2.4 * j), (.8, .05, 1.1), gl)) if False else None
    G["dust"] = [Rubble(16, M("#ecdccc", shade="#ae96a6"), .95, "dust", 3 + i, True) for i in range(5)]; G["rub"] = [Rubble(22, M(COLS[i][0], shade=COLS[i][1]), .34, "rub", 4 + i) for i in range(5)]; G["air"] = Rubble(30, M("#e8d8cc", shade="#a890a4"), .30, "dust", 21, True); G["scan"] = Scanner(hero, "L", 1.0); scan(False)
    G["heap"] = []                                                           # what is left lying round him
    for i in range(44):
        a = r.uniform(0, 2 * math.pi); d = r.uniform(1.1, 4.6); k = r.uniform(.14, .55); o = box("heap", (d * math.cos(a), d * math.sin(a) * .8, k * .3), (k * 1.5, k, k * .8), M(*[(q[0],) for q in COLS][i % 5], shade=COLS[i % 5][1]), (r.uniform(-.6, .6), r.uniform(-.6, .6), r.uniform(0, 3)), bev=.03); o["p"] = tuple(o.location); G["heap"].append(o)


def scan(show_, txt="0", out=None, col="#ff5a4a"):
    for o in G["scan"].root.children_recursive:
        o.hide_render = not show_
    if show_:
        [setattr(o, "rotation_euler", (0, R(90), 0)) for o in G["scan"].root.children if "band" not in o.name]; G["scan"].show(txt, col); G["scan"].follow(out, .84)


def house(i, t):
    """t < 0: whole. After it the front bursts to the street from the line of flight, then the rest sinks into the dust"""
    H_ = HS[i]; x0 = H_["x"]; dn = ss(t, .35, 1.25)
    for o, p, v, z in H_["bl"]:
        d = math.hypot(p.x - x0, p.z - 1.6); a = max(0, t - .05 * d); hi = p.z > 3.4; q = p.copy(); o.hide_render = False
        if a > 0:
            vz = 1.0 + 3 * v.z * (not hi); ld = (vz + math.sqrt(vz * vz + 19.6 * max(0, p.z - .3))) / 9.8; a = a if a < ld else ld + .28 * (1 - math.exp(-(a - ld) * 4)); sp = (7.5 * v.y) / (1 + .16 * d); q = p + Vector((v.x * 2.4 + 3.2 * (not hi), -sp, 1.0 + 3 * v.z * (not hi))) * a - up * 4.9 * a * a; o.rotation_euler = (z * a * .7, z * .4 * a, z * .3 * a)
            if q.z < .3:
                q.z = .3; o.rotation_euler = (z * .5, z * .3, z * .3)
        else:
            o.rotation_euler = (0, 0, 0)
        o.location = q
    H_["core"].location.z = H_["h"] / 2 - dn * (H_["h"] - 1.2); H_["roof"].location.z = H_["h"] + .12 - dn * (H_["h"] - 1.1); H_["roof"].rotation_euler = (R(9 * dn), R(-7 * dn), 0)
    for o in H_["side"]:
        o.location.z = H_["h"] / 2 - dn * (H_["h"] - 1.6)
    G["dust"][i].at(t, (x0, -.4, .5), 9, 5.5, (270, 100), life=2.0); G["rub"][i].at(t, (x0, -.2, 1.6), 7, 6, (285, 80), life=3)


def clear(key, *views):
    """take away what lies between the camera and him; views = ((camera, his feet), ...) of the beginning and the end of a shot"""
    if key not in G:
        now = [(o, o.location.copy(), o.rotation_euler.copy()) for H_ in HS for o, *_ in H_["bl"]]; [house(i, 9) for i in range(5)]; G[key] = []
        for o in [o for o, *_ in now] + G["heap"]:
            rad = 1.2 if o not in G["heap"] else .75 * max(o.dimensions); c = o.location
            for cam, ft in views:
                for z in (.3, .9, 1.6):
                    a, b = Vector(cam), Vector(ft) + up * z; k = min(1, max(0, (c - a).dot(b - a) / (b - a).length_squared))
                    if (a + (b - a) * k - c).length < rad and o not in G[key]:
                        G[key].append(o)
        for o, l, e in now:
            o.location = l; o.rotation_euler = e
    [setattr(o, "hide_render", True) for o in G[key]]


def heap(c=None, only=99):
    for o in G["heap"]:
        o.hide_render = c is None
        if c is not None:
            o.location = Vector(o["p"]) + Vector(c)


def base(**k):
    return dict(dict(grade="city", ink=.75, nums=[]), **k)


def s_(*rk, whole=True):
    def f():
        show(*rk); heap(); G["air"].off(); scan(False); [house(i, -1) for i in range(5)]; [d.off() for d in G["dust"] + G["rub"]]
    return f


def fly(x, z=1.55, y=-.9, t=0):
    d = {"upperleg01__L": (-62, 0, -12), "lowerleg01__L": (38, 0, 0), "upperleg01__R": (-44, 0, 12), "lowerleg01__R": (26, 0, 0), "spine05": (22, 0, 0), "spine03": (18, 0, 0), "head": (14, 0, 0)}; pose(hero, (x, y, 0), -90, d, {"R": (.8, .35, .1 + .1 * math.sin(t * 20)), "L": (.8, .35, .25)}, headw=1.0, hz=z); face(hero, eyes="narrow", brows="down", smile=0, look=(0, 0))


def one(q):
    """through a building"""
    u = q.u; T0 = .45; x = -13 + 13 * u / T0 if u < T0 else 1.5 + 11 * (1 - math.exp(-(u - T0) * 2.5)); fly(x, 1.35 if u < T0 else 1.35 - .9 * ss(u, T0, 1.4), .4 if u < T0 else -1.4, q.t); house(2, u - T0); return base(cam=((5.6 - .5 * q.d, -14.6 + .8 * q.d, 2.3), (.9, 0, 3.6), -2, 25), shake=.20 * math.exp(-(u - T0) * 3) if u > T0 else 0, nums=[(top(hero), "0", 3)])


def rise(q, c=(1.6, -4.2, 0), dirty=1):
    """on one knee, then up"""
    k = ss(q.d, .12, .72); d = {"upperleg01__L": (-88 + 74 * k, 0, -10), "lowerleg01__L": (88 - 70 * k, 0, 0), "upperleg01__R": (4 - 6 * k, 0, 8), "lowerleg01__R": (96 - 82 * k, 0, 0), "foot__R": (34 * (1 - k), 0, 0), "spine05": (24 * (1 - k), 0, 0), "spine03": (22 * (1 - k) + 1.5 * math.sin(q.t * 5), 0, 0), "head": (10 * (1 - k) - 3, 0, 0)}; [P.fist(d, a, .8) for a in "LR"]; yw = -18; pose(hero, c, yw, d, None, headw=1.0); S.ground(hero); bpy.context.view_layer.update(); f, s = P.fwd(yw), P.side_r(yw); sR, sL = P.bone_w(hero, "upperarm01.R"), P.bone_w(hero, "upperarm01.L"); kn = P.bone_w(hero, "lowerleg01.L"); fl = Vector(c) + f * .34 + s * .30 + up * .10
    arms(hero, yw, (fl.lerp(sR - up * .47 + s * .14 + f * .10, k), sR + s * .5 - f * .5 - up * .3), ((kn + up * .08).lerp(sL - up * .47 - s * .14 + f * .10, k), sL - s * .5 - f * .5 - up * .3)); face(hero, eyes="narrow" if k < .4 else "open", brows="down", smile=0, look=(0, -.2 * (1 - k)))


def up1(q):
    rise(q); house(2, 1.5 + q.u); heap((1.6, -4.2, 0)); clear("c1", ((-.7, -8.2, .95), (1.6, -4.2, 0)), ((-.55, -7.9, .95), (1.6, -4.2, 0))); return base(cam=((-.7 + .15 * q.d, -8.2 + .3 * q.d, .95), (1.75, -4.0, 1.10 + .12 * q.d), 2, 31), nums=[(top(hero), "0", 10000)])


def five(q):
    """one after another"""
    u = q.u; v = 41.0; x = -31 + v * u; fly(x, 1.35, .4, q.t); sh = 0
    for i, x0 in enumerate(XS):
        a = u - (x0 + 31) / v; house(i, a); sh += .16 * math.exp(-a * 6) if a > 0 else 0
    cx = -20 + 33 * ss(u, 0, 1.5); return base(cam=((cx + 7, -21.5, 6.4), (cx + 1.5, 0, 3.6), -1.5 + 3 * q.d, 24), shake=sh, ink=.6)


def up2(q):
    rise(q, (27.5, -3.6, 0)); [house(i, 1.6 + q.u) for i in range(5)]; heap((27.5, -3.6, 0)); clear("c2", ((29.5, -7.4, .7), (27.5, -3.6, 0)), ((29.35, -7.2, .7), (27.5, -3.6, 0))); G["air"].at(.4 + q.u, (26.5, -2.4, .1), 3, 1.0, life=2.5); return base(cam=((29.5 - .15 * q.d, -7.4 + .2 * q.d, .70), (27.2, -3.3, 1.22 + .10 * q.d), -2.5, 30), nums=[(top(hero), "0", 10000)])


PL = (0, -7.5, 0)


def ruins():
    [house(i, 3.4) for i in range(5)]; heap(PL); [d.off() for d in G["dust"]]


NT = 15.85                                                                   # the scanner moves (narrator 11.65)


def val(t):
    """the number over him: 0, then faster and faster to 9,999"""
    if t < NT:
        return 0
    return int(min(9999, 1 + 9998 * ((t - NT) / (20.55 - NT)) ** 2.6))


def untwist(sd="L"):
    """the turn of the hand is shared out along the forearm, so that the skin does not wring at the wrist"""
    bpy.context.view_layer.update(); w = P.bone_w; fi = ((w(hero, "finger3-1." + sd) + w(hero, "finger4-1." + sd)) / 2 - w(hero, "wrist." + sd)).normalized(); th = (w(hero, "finger2-1." + sd) - w(hero, "finger5-1." + sd)).normalized(); r = hero.pose.bones["wrist." + sd].matrix_basis.to_quaternion(); a = 2 * math.atan2(r.y, r.w); a = (a + math.pi) % (2 * math.pi) - math.pi
    for n, k in (("lowerarm01.", .30), ("lowerarm02.", .40)):
        b = hero.pose.bones[n + sd]; b.matrix_basis = b.matrix_basis @ Matrix.Rotation(a * k, 4, "Y")
    bpy.context.view_layer.update(); S.aim_hand(hero, sd, fi, th); bpy.context.view_layer.update(); print("TWIST", round(math.degrees(a)))


def wrist(q):
    t = q.t; ruins(); w = val(t); stand_pose(hero, 0, PL, 14, headw=1.0, kind="wrist", br=1.0 * math.sin(t * 2.4)); untwist(); f, s = P.fwd(14), P.side_r(14); fl = .004 * (t > NT) * math.sin(t * 70); scan(True, "%d" % w if w else "0", up * .85 + f * .45 - s * .1, "#ff5a4a" if not w else "#ffd564"); c = G["scan"].root.location.copy(); face(hero, eyes="open" if t < NT else "wide", brows="calm" if t < NT else "up", smile=0, look=(0, -.8)); return base(cam=(c + up * .35 + f * .30 - s * .10 + s * .05 * q.d, c + up * .01, 4 - 3 * q.d, 45), shake=.003 * (t > NT))


def climb(q):
    """it climbs"""
    t = q.t; ruins(); w = val(t); stand_pose(hero, 0, PL, 10, headw=1.0, kind="wait", br=2 * math.sin(t * 4), hp=-4); face(hero, eyes="open", brows="down", smile=0, look=(0, 0)); lift(t - 16.6); clear("c3", ((-1.5, -11.1, .55), PL), ((-1.2, -10.6, .55), PL)); return base(cam=((PL[0] - 1.5 + .3 * q.d, PL[1] - 3.6 + .5 * q.d, .55), (PL[0] + .05, PL[1], 1.42), 3, 27), nums=[(top(hero), "{:,}".format(w), 10000)], pop=1 + .06 * math.sin(t * 40))


def lift(a):
    """small stones leave the ground round him"""
    for i, o in enumerate(G["heap"]):
        if o.dimensions.x < .62 and a > 0:
            h = min(2.6, .55 * a * a * (.6 + (i % 5) * .2)); o.location = Vector(o["p"]) + Vector(PL) + up * (h + .05 * math.sin(a * 5 + i) * min(1, a)); o.rotation_euler.z += .06; o.rotation_euler.x += .03
    G["air"].at(max(.01, (a % 1.1)), (PL[0], PL[1], .05), 3.4, 1.6, life=.9)


def faster(q):
    """he walks; the number runs"""
    t = q.t; ruins(); w = val(t); walk_pose(hero, (q.n * .075) % 1, "walk", (PL[0], PL[1] - 1.6 * q.u, 0), 0, headw=1.0); face(hero, eyes="open", brows="down", smile=0, look=(0, 0)); lift(t - 16.6); y = PL[1] - 1.6 * q.u; clear("c4", *[((0, PL[1] - 1.6 * u - 3.4, 1.0), (0, PL[1] - 1.6 * u, 0)) for u in (0, .6, 1.2, 1.9)]); return base(cam=((.35 * math.sin(q.u * 2), y - 3.3 + .3 * q.d, 1.05 - .1 * q.d), (0, y, 1.62), 0 - 2 * q.d, 30), nums=[(top(hero), "{:,}".format(w), 10000)], pop=1.05 + .10 * math.sin(t * 50), shake=.012 + .02 * q.d)


def both(q):
    """it reaches his number: 9,999 against 9,999"""
    from champ_act import champ_stand, ctop, champ_eyes
    t = q.t; ruins(); w = val(t); heap(); clear("c5", *[((-.05, y_, 1.45), (x_, -8, 0)) for y_ in (-14.4, -13.9) for x_ in (-1.15, 1.15)]); face(hero, eyes="open", brows="down", smile=0, look=(0, 0)); stand_pose(hero, 1, (-1.15, -8, 0), 82, headw=1.0, kind="wait", br=2 * math.sin(t * 4)); champ_stand((1.15, -8, 0), -82, t * 1.4, head=0, tilt=16, low=3, gaze=Vector((-1, 0, -.55)), brow=1.2); return base(cam=((-.05, -14.4 + .5 * q.d, 1.45), (.0, -8, 1.72), 0, 29), nums=[(top(hero), "{:,}".format(w), 10000), (ctop(), "9,999", 10001)], pop=1 + .10 * (w < 9999) * math.sin(t * 50), shake=.01)


ZT = 22.3


def zero(q):
    """and then, zero"""
    t = q.t; ruins(); lift(4.4) if t < ZT else [setattr(o, "location", Vector(o["p"]) + Vector(PL)) for o in G["heap"]]; stand_pose(hero, 0, PL, 8, headw=1.0, kind="wait", br=1.4 * math.sin(t * 2)); face(hero, eyes="open" if t < ZT + .3 else "calm", brows="down" if t < ZT else "calm", smile=0 if t < ZT + .5 else .25, look=(0, 0)); h = P.bone_w(hero, "head")
    if q.n == 0 or "hz" not in G:
        G["hz"] = h.copy()
    h = G["hz"]; G["air"].off(); clear("c6", ((-.45, -9.8, 1.5), PL), ((-.35, -9.5, 1.5), PL)); return base(cam=(h + Vector((-.45 + .1 * q.d, -2.3 + .3 * q.d, -.10)), h + Vector((.02, 0, .13)), 0, 32), nums=[(top(hero), "9,999" if t < ZT else "0", 10000)], pop=(1.12 + .10 * math.sin(t * 60)) if t < ZT else pop(t, ZT) if t > ZT + .03 else .45, shake=.02 if t < ZT else 0)


def digits(q):
    """four digits: the one in front does not fit on the screen"""
    t = q.t; ruins(); stand_pose(hero, 0, PL, 14, headw=1.0, kind="wrist", br=.6 * math.sin(t * 2.4)); untwist(); f, s = P.fwd(14), P.side_r(14); scan(True, "0000", up * .85 + f * .45 - s * .1, "#ff5a4a"); c = G["scan"].root.location.copy(); face(hero, eyes="open", brows="calm", smile=0, look=(0, -.8)); k = q.u > .75; L = [(c + up * .085, "10,000", "#ffd564", 100)] if k else []; return base(cam=(c + up * .29 + f * .25 - s * .085 + s * .04 * q.d, c + up * .015, 3 - 2 * q.d, 45), labels=L)


SHOTS = [(8.5, s_(hero), one), (10.2, s_(hero), up1), (11.3, s_(hero), five), (12.95, s_(hero), up2), (14.35, s_(hero), wrist), (16.75, s_(hero), climb), (18.05, s_(hero), faster), (19.95, s_(hero, champ), both), (21.3, s_(hero), zero), (23.25, s_(hero), digits)]; END = 25.4
