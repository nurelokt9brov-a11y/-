"""Part 3, 22.1 - 33.1 s: third fight, the 6,000 throws a truck. It is put down gently, because of the driver's lunch"""
from arena import *
from truck import build_truck
BG, DR = CT[11], CT[6]; G = {}; THROW, CATCH, DOWN = 25.36, 26.34, 28.10; GY = 6.6


def build(need):
    people(("flat", "gasp")); build_arena(("flat", "gasp")); G["tr"] = build_truck(); K_ = need & {6}
    if 6 in need:
        walls()


def base(**k):
    return dict(dict(grade="city", ink=.8, nums=[]), **k)


def hid(o, h):
    for c in [o] + list(o.children_recursive):
        c.hide_render = h


def off(tr, *rk, wall=False):
    def f():
        show(*rk); [AR[k].off() for k in ("dust", "rub")]; hid(G["tr"], not tr)
        for o in COL.objects:
            if o.name.split(".")[0] in ("wl", "wlb"):
                o.hide_render = not wall
        if wall is not None:
            for h in AR["half"]:
                hid(h, wall)
            broken(0)
            if wall:
                [setattr(o, "hide_render", True) for o in AR["whole"]]
    return f


def driver(t, scared=1, face_=None):
    """he sits at the wheel, a sandwich in his hand; everything in the truck's own space"""
    e = G["tr"]; M4 = e.matrix_world.copy(); d = {"upperleg01__L": (-82, 0, -4), "upperleg01__R": (-82, 0, 4), "lowerleg01__L": (66, 0, 0), "lowerleg01__R": (66, 0, 0), "spine05": (-4, 0, 0), "spine03": (6, 0, 0), "head": (2, 0, 0), **{"finger%d-%d__%s" % (a, b, c): (34, 0, 0) for a in (2, 3, 4, 5) for b in (1, 2) for c in "LR"}}; pose(DR, (-.45, -.74, 0), 0, d, None, headw=1.0, hz=0); z = P.bone_w(DR, "upperleg01.L").z; DR.location.z += 1.12 - z; bpy.context.view_layer.update(); c = (P.bone_w(DR, "upperarm01.L") + P.bone_w(DR, "upperarm01.R")) / 2; f, s = P.fwd(0), P.side_r(0)
    sw = c + f * .30 + up * .02 + s * .04; arms(DR, 0, (sw + s * .05 - up * .02, P.bone_w(DR, "upperarm01.R") + s * .4 - up * .6, -s + up * .5, up), (sw - s * .09 - up * .02, P.bone_w(DR, "upperarm01.L") - s * .4 - up * .6, s + up * .5, up)); wipe("lun"); [box("lun", sw + up * (.03 + z_), sz, M(m), (0, R(8), 0), bev=.008).__setattr__("pass_index", 5) for z_, sz, m in ((0, (.15, .10, .028), "#e8c08a"), (.024, (.158, .105, .016), "#6fae58"), (.040, (.15, .10, .014), "#d8505a"), (.062, (.15, .10, .030), "#e8c08a"))]
    DR.matrix_world = M4 @ DR.matrix_world
    for o in COL.objects:
        if o.name.startswith("lun"):
            bpy.context.view_layer.update(); o.matrix_world = M4 @ o.matrix_world
    look(6, **(face_ or dict(eyes="wide", mouth="o", brows="up", look=(0, 0)))); bpy.context.view_layer.update()


def intro(q):
    t = q.t; crowd_act(t, "flat"); BG.scale = (1.28,) * 3; stand_pose(BG, 1, (0, 0, 0), -10, headw=.95, kind="belt", br=1.4 * math.sin(t * 2.2), hp=8, hy=3 * math.sin(t * 1.5)); look(11, eyes="closed" if q.n in (12, 13) else "open", mouth="frown", brows="down", look=(0, -.2)); return base(cam=((-1.15 + .2 * q.d, -3.6 + .25 * q.d, .55), (.05, 0, 1.92), -4, 27), nums=[(top(BG), "6,000", 10000)], pop=pop(t, 23.42))


def heave(q):
    """the truck goes up over his head and flies"""
    t = q.t; crowd_act(t, "flat" if t < THROW else "gasp"); BG.scale = (1.28,) * 3; k = ss(t, 24.45, 24.72); th = ss(t, THROW - .10, THROW + .08); d = {"upperleg01__L": (-30 - 10 * th, 0, -12), "lowerleg01__L": (36, 0, 0), "upperleg01__R": (4 + 14 * th, 0, 13), "lowerleg01__R": (22, 0, 0), "spine05": (-9 + 24 * th, 0, 0), "spine03": (-9 + 24 * th, 0, 0), "head": (2, 0, 0)}; [P.open_hand(d, c) for c in "LR"]; pose(BG, (0, GY, 0), 0, d, None, headw=.95); f, s = P.fwd(0), P.side_r(0); c = (P.bone_w(BG, "upperarm01.L") + P.bone_w(BG, "upperarm01.R")) / 2; h = c + up * (.62 - .25 * th) + f * (-.05 + .55 * th); a = max(0, t - THROW); e = G["tr"]; e.location = (h + Vector((0, .1, .0)) - up * .50) if a <= 0 else Vector((0, GY - .5, 0)) + Vector((0, -11.0 * a, c.z + .1 + 3.2 * a - 4.6 * a * a)); e.rotation_euler = (R(-6 * (1 - th) - 10 * min(a * 3, 1)), R(3 * math.sin(t * 20) * (a <= 0)), 0); bpy.context.view_layer.update()
    arms(BG, 0, *[(h + s * g * .52, P.bone_w(BG, "upperarm01." + sd) + s * g * 1.0 - f * .3, up * .5 + f * .4, -s * g + up * .2) for sd, g in (("R", 1), ("L", -1))]); look(11, eyes="open", mouth="a", brows="down", look=(0, 0)); driver(t); AR["dust"].at(t - 24.68, (0, GY, .05), 5, .6, life=.8); return base(cam=((-3.1 + .3 * q.d, -4.2, .95), (-.2, GY, 2.7), -2.5, 25), nums=[(top(BG), "6,000", 3)], shake=.03 * math.exp(-max(0, t - 24.7) * 6) * (t > 24.7) + .02 * (a > .2), ink=.7)


def catch(q):
    """one hand; his shoes draw two lines in the sand"""
    t = q.t; a = t - CATCH; crowd_act(t, "gasp", 0); sl = .9 * (1 - math.exp(-max(0, a) * 6)); y = -.6 - sl; e = G["tr"]; fl = min(0, a); e.location = (0, y + 3.05 - 11.5 * fl, .55 - 2.0 * fl - 5 * fl * fl if a < 0 else .55 * 1 + .0); e.rotation_euler = (R(-8 + 8 * ss(a, -.2, .15)), 0, 0); bpy.context.view_layer.update(); k = ss(a, -.35, -.05); hold_pose(y, k, e, hy=0); driver(t); AR["dust"].at(a, (0, y + .3, .05), 5, 1.0, (270, 90), life=1.0); AR["rub"].at(a, (0, y + .3, .05), 3, 3, (270, 80), life=1.2); BG.scale = (1.28,) * 3; stand_pose(BG, 0, (0, GY + 3.4, 0), 0, headw=.95, kind="wait"); look(11, eyes="wide", mouth="o", brows="up", look=(0, 0)); face(hero, eyes="open", brows="down" if a < .1 else "calm", smile=0, look=(0, .2)); return base(cam=((-4.6 + .3 * q.d, -3.2, 1.05), (.1, y + 1.5, 1.35), 2, 25), nums=[(top(hero), "0", 3)], shake=.14 * math.exp(-a * 5) if a >= 0 else 0, wave=[Vector((0, y + .45, 1.4)), a * 1.2] if a >= -.01 else None, ink=.75)


def hold_pose(y, k, e, hy=0, low=0.0):
    """both hands under the bumper, or one hand against the nose of the truck"""
    d = {"upperleg01__L": (-34 * k - 6 - 40 * low, 0, -7), "lowerleg01__L": (36 * k + 6 + 50 * low, 0, 0), "upperleg01__R": (20 * k - 30 * low, 0, 8), "lowerleg01__R": (14 * k + 6 + 60 * low, 0, 0), "foot__R": (-22 * k, 0, 0), "spine05": (9 * k + 12 * low, 0, 0), "spine03": (8 * k + 12 * low, 0, 0), "head": (-14 * k - 16 * low, 0, 0)}; [P.open_hand(d, c) for c in "LR"]; pose(hero, (0, y - .12, 0), 180, d, None, headw=1.0); f, s = P.fwd(180), P.side_r(180); w = lambda p: e.matrix_world @ Vector(p); sR, sL = P.bone_w(hero, "upperarm01.R"), P.bone_w(hero, "upperarm01.L"); rest = lambda a, g: a - up * .47 + s * g * .12
    arms(hero, 180, (rest(sR, 1).lerp(w((.30, -2.72, 1.02 if low < .01 else .62)), k), sR + s * .6 - up * .6, up * .9 + f * .2, -s), (rest(sL, -1).lerp(w((-.30, -2.72, .92 if low < .01 else .62)), k), sL - s * .6 - up * .6, up * .9 + f * .2, s)); return f, s


def gently(q):
    """slowly down, like a cup of tea"""
    t = q.t; crowd_act(t, "gasp", 0); lo = ss(t, 26.95, DOWN); y = -1.5; e = G["tr"]; e.location = (0, y + 3.05, .55 * (1 - lo)); e.rotation_euler = (R(-3 * (1 - lo)), 0, 0); bpy.context.view_layer.update(); hold_pose(y, 1 - .75 * ss(t, DOWN + .1, DOWN + .4), e, low=.75 * lo * (1 - ss(t, DOWN + .15, DOWN + .5))); face(hero, eyes="soft" if t > DOWN else "open", brows="calm", smile=.6 if t > DOWN else 0, look=(0, .4)); driver(t, face_=dict(eyes="closed" if q.n in (14, 15) else "wide", mouth="flat", brows="up", look=(0, -.2))); a = t - DOWN; AR["dust"].at(a, (0, y + 1.4, .05), 1.6, .3, life=.5); return base(cam=((-3.5 + .4 * q.d, -4.3 + .2 * q.d, 1.45), (-.05, y + 1.1, 1.25), 1, 27), nums=[(top(hero), "0", 3)], ink=.75)


def lunch(q):
    """the lunch is fine"""
    t = q.t; crowd_act(t, "gasp", 0); e = G["tr"]; e.location = (0, 1.55, 0); e.rotation_euler = (0, 0, 0); bpy.context.view_layer.update(); ch = t > 29.25; driver(t, face_=dict(eyes="wide" if t < 29.1 else "happy" if t > 29.55 else "open", mouth="o" if t < 29.0 else "flat" if t < 29.55 else "smirk", brows="up", look=(0, -.8 if t < 29.1 else 0))); h = P.bone_w(DR, "head"); return base(cam=(h + Vector((-.55 + .08 * q.d, -1.95 + .18 * q.d, -.10)), h + Vector((.10, 0, -.10)), 1.5, 36), nums=[(top(DR), "40", 10000)], pop=.8, ink=.9)


def walls():
    """three brick walls in a row"""
    br, mo, dk = M("#b8604c", shade="#6c3454", blotch=.35, bscale=1.4), M("#d8b8a0", shade="#8c6c8a"), K.flat("wlhole", "#3a2036"); r = random.Random(8); G["wl"] = []
    for k in range(3):
        x = 6.5 + 6.7 * k; L = []
        for i in range(11):
            for j in range(13):
                y, z = -6 + j * 1.0 + (i % 2) * .5, .2 + i * .42; o = box("wl", (x, y, z), (.42, .96, .39), (br, mo, br, br)[(i * 5 + j * 3) % 4], bev=.03); dd = math.hypot(y - 0, z - 1.35); L.append((o, o.location.copy(), dd, Vector((r.uniform(.4, 1.2), (y) * .5 + r.uniform(-.3, .3), (z - 1.2) * .5 + r.uniform(0, .6))), r.uniform(-8, 8)))
        G["wl"].append((x, L))


SEND = 30.72


def send(q):
    """one calm punch"""
    t = q.t - SEND; crowd_act(q.t, "gasp", 0); BG.scale = (1.28,) * 3; tgt = Vector((-.02, 0, 1.42)); strike(hero, (-.60, 0, 0), 90, t, tgt); face(hero, eyes="open", brows="down", smile=0, look=(0, .2)); a = max(0, t); look(11, eyes="wide", mouth="a" if t < 0 else "o", brows="up", look=(0, -.3)); d = {"upperleg01__L": (-22, 0, -9), "lowerleg01__L": (26, 0, 0), "upperleg01__R": (-4, 0, 9), "lowerleg01__R": (20, 0, 0), "spine05": (6 + 1.5 * math.sin(q.t * 5), 0, 0), "spine03": (4, 0, 0), "head": (6, 0, 0)}
    if a <= .01:                                                             # he throws his arms up in front of him, too late
        pose(BG, (.42, 0, 0), -90, d, {"R": (.4, .4, .1 + .1 * math.sin(q.t * 7)), "L": (.4, .4, .2)}, headw=.95)
    else:
        thrown(BG, .55 + 5.5 * max(0, a - .04), 0, -90, a, 1.45, 34 * ss(a, .06, .3), headw=.95, seed=2); look(11, eyes="closed", mouth="a", brows="up", look=(0, -.3))
    AR["dust"].at(t, (-.5, 0, .05), 5, .8, life=.7); return base(cam=((-.5 + .5 * q.d, -5.3 + .2 * q.d, .95), (.15, 0, 1.55), -2, 28), nums=[(top(BG), "6,000", 3)] if t < .1 else [], shake=.12 * math.exp(-t * 6) if t >= 0 else 0, wave=[tgt, a * 1.3] if t >= -.01 else None)


def through(q):
    """one, two, three"""
    u = q.u; x = 1.0 + 19.5 * min(u / 1.02, 1.0) ** .92; 
    if u > 1.02:
        x += 3.0 * (1 - math.exp(-(u - 1.02) * 3))
    BG.scale = (1.28,) * 3; fl = ss(u, .98, 1.16); thrown(BG, x, 0, -90, .28 + u, 1.55 + (.34 - 1.55) * fl + .28 * math.sin(math.pi * min(1, max(0, (u - 1.16) / .3))), 34 + 410 * ss(u, -.25, 1.2), headw=.95, seed=2, limp=ss(u, 1.1, 1.5)); look(11, eyes="wide", mouth="a", brows="up", look=(0, 0)); sh = 0
    for wx, L in G["wl"]:
        t0 = next((s / 200 for s in range(400) if 1.0 + 19.5 * min(s / 200 / 1.02, 1) ** .92 > wx - .8), 9); a = u - t0; sh += .10 * math.exp(-a * 6) if a >= 0 else 0
        for o, p, dd, v, z in L:
            if a <= 0 or dd > 1.75 + .5 * abs(math.sin(z * 3)):
                j = .06 * math.exp(-max(0, a) * 4) * (a > 0) * max(0, 1 - dd / 5); o.location = p + Vector((j, 0, 0)); o.rotation_euler = (0, 0, 0)
            else:
                k = 9 * (1 - dd / 4); o.location = p + Vector((v.x * k * a, v.y * 3 * a, v.z * 4 * a - 4.9 * a * a)); o.location.z = max(.18, o.location.z); s_ = a if o.location.z > .19 else a; o.rotation_euler = (z * a, z * .7 * a, 0)
    ev = [(u - next((s / 200 for s in range(400) if 1.0 + 19.5 * min(s / 200 / 1.02, 1) ** .92 > wx - .8), 9), wx) for wx, _ in G["wl"]]; ev = [e for e in ev if e[0] > 0]; ev and AR["dust"].at(ev[-1][0], (ev[-1][1], 0, .5), 6, 2.4, (0, 120), life=1.0); cx = 3.5 + 20.0 * (.55 * ss(u, .0, .95) + .45 * ss(u, .45, 1.35)); return base(cam=((cx - 1.5, -9.0, 2.5), (cx + 1.5, 0, 1.75), 1.5, 24), nums=[], shake=sh, ink=.7)


def ground_():
    off(False, BG, wall=True)()
    if "gr" not in G:
        G["gr"] = mesh("wlb", [(-30, -20, 0), (60, -20, 0), (60, 40, 0), (-30, 40, 0)], [(0, 1, 2, 3)], M("#dcb98e", shade="#96708a", blotch=.5, bscale=.3)); G["bk"] = box("wlb", (15, 9, 4), (90, .5, 8), M("#c98a62", shade="#7c4c66", blotch=.3, bscale=.5)); [box("wlb", (-10 + i * 5, 8.6, 3.6), (.7, .5, 7.2), M("#b8705a", shade="#6c3a5c"), bev=.05) for i in range(12)]


SHOTS = [(22.1, off(False, BG), intro), (24.42, off(True, BG, DR), heave), (25.98, off(True, hero, BG, DR), catch), (26.95, off(True, hero, DR), gently), (28.62, off(True, DR), lunch), (30.15, off(False, hero, BG), send), (31.0, ground_, through)]; END = 33.1
