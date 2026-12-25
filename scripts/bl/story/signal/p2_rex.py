"""Part 2, 0 - 12.05 s: grown up, carrying boxes; Rex, a 300, punches him and breaks his own hand"""
from stage import *
import street_set as ST
from street_set import avenue, Folk, walk_pose, stand_pose, crate, GAIT, NPH, NUMS
SPX = os.environ["SPX"]; X, HITT = 1.1, 8.16; CR = []; G_ = {}


def crowd(seed, n, y0, y1, skip):
    """people walking behind the two, two streams"""
    for w in ST.WALK:
        bpy.data.objects.remove(w["o"], do_unlink=True)
    ST.WALK.clear(); r = random.Random(seed); used = []; c = 0
    while len(used) < n and c < 5000:
        c += 1; x, y = r.uniform(-6.3, 6.3), r.uniform(y0, y1)
        if any(abs(x - a) < .8 and abs(y - b) < 1.1 for a, b in used) or skip(x, y) or abs(abs(x) - 4.85) < .45:
            continue
        used.append((x, y)); ST.walker(1 + (len(used) * 3 + r.randrange(3)) % 7, x, y, (0 if x < -.3 else 180) + r.uniform(-4, 4), "{:,}".format(NUMS[r.randrange(len(NUMS))]), r.randrange(NPH), "walk", False, r.uniform(.95, 1.04), .16 if abs(x) > 4.6 else 0)


def step(n):
    W_ = []
    for q, w in enumerate(ST.WALK):
        me, tp = G_["fk"].get(w["i"], "walk", (w["k0"] + n) % NPH, False); w["o"].data = me; w["o"].location = w["p"] + P.fwd(w["yaw"]) * (GAIT["walk"] * w["s"] / NPH * n); W_.append((w["o"], tp, w["num"], q))
    bpy.context.view_layer.update(); return [(o.matrix_world @ t, num, q) for o, t, num, q in W_]


def build(need):
    s_ = sun((.42, .60, -.88), 3.6); s_.data.angle = .006; K.paint("h_gold", "#f2b84a", "#a8683e", at=.3, hi="#fff0b0", hi_at=.86); ST.noshadow = ST.RS.noshadow = ST.HS.noshadow = lambda o: (setattr(o, "visible_shadow", False), o)[1]; ST.mia = mia; avenue(["st_box"]); G_["fk"] = Folk(SPX + "/folk/w", ("walk",)); G_["dust"] = Rubble(26, M("#e6d2bc", shade="#b49aa4"), .34, "dust", 3, True); G_["blow"] = Rubble(46, M("#e8dccb", shade="#a694ae"), .62, "blow", 12, True); G_["bits"] = Rubble(60, M("#f0e4cc", shade="#a890a8"), .07, "bits", 14)
    G_["star"] = burst(); G_["star"].hide_render = True


def burst():
    """a drawn crack: jagged star, seen flat to the camera"""
    vs = [(0, 0, 0)]; r = random.Random(2)
    for i in range(22):
        a = i / 22 * 2 * math.pi; k = (1 if i % 2 == 0 else .42) * r.uniform(.75, 1.2); vs.append((math.cos(a) * k, math.sin(a) * k, 0))
    o = mesh("star", vs, [(0, 1 + i, 1 + (i + 1) % 22) for i in range(22)], K.flat("starm", "#fff1a8")); o.visible_shadow = False; return o


def load(yaw, sw=0):
    wipe("crate", "crt_"); f = P.fwd(yaw); c = (P.bone_w(hero, "wrist.L") + P.bone_w(hero, "wrist.R")) / 2; crate(c + f * .10 + up * .02, (.54, .40, .28), yaw + sw * .5); crate(c + f * .11 + up * .265, (.44, .36, .21), yaw + 6 + sw, 0, "#b07c50")


def s_walk():
    show(hero); crowd(21, 40, 3, 48, lambda x, y: abs(x - X) < 1.2 and y < 9)


def walk(q, side=False):
    W_ = step(q.f); n = q.f; go = GAIT["carry"] / NPH * n; p = Vector((X, 4.2 - go, 0)); face(hero, eyes="closed" if q.n in (15, 16) else "calm", brows="calm", smile=.25, look=(.2, 0)); walk_pose(hero, n % NPH / NPH, "carry", tuple(p), 0, headw=1.0, hp=2); load(0, 1.2 * math.sin(n / 8 * math.pi)); b = Vector((X, 4.2 - go * .9, 0)); h = top(hero)
    if not side:
        return dict(cam=(b + Vector((-.95 + .25 * q.d, -3.0, .72)), b + Vector((.10, 0, 1.60)), -1.5, 30), nums=W_ + [(h, "0", 10000)], pop=pop(q.t, .95))
    return dict(cam=(b + Vector((-3.35, -1.55 + .3 * q.d, 1.28)), b + Vector((.1, -.42, 1.36)), 1.0, 31), nums=W_ + [(h, "0", 10000)])


def rex_in(q):
    """he steps into the way"""
    W_ = step(q.f); a = min(1, q.u / .74); face(hero, eyes="open", brows="calm", smile=0, look=(0, .2)); stand_pose(hero, 0, (X, .55, 0), 0, headw=1.0, kind="wait"); f = P.fwd(0); s = P.side_r(0); c = (P.bone_w(hero, "upperarm01.L") + P.bone_w(hero, "upperarm01.R")) / 2
    arms(hero, 0, *[(c + f * .40 - up * .47 + s * k * .30, P.bone_w(hero, "upperarm01." + sd) + s * k * .35 - up * .55 - f * .35, f - s * k * .12 - up * .1, up + f * .2 - s * k * .1) for sd, k in (("R", 1), ("L", -1))]); load(0); n = int(a * 11)
    look(8, eyes="closed" if q.n in (17, 18) else "half", mouth="smirk" if q.u > 1.0 else "flat", brows="down", look=(0, .1))
    if a < 1:
        walk_pose(CT[8], (n + 3) / NPH, "walk", (X + 1.05 * (1 - a) - .02, -.95, 0), -90 - 25 * a, headw=1.0)
    else:
        stand_pose(CT[8], 0, (X - .02, -.95, 0), -115 - 65 * ss(q.u, .74, 1.08), headw=1.0, kind="belt", br=1.2 * math.sin(q.t * 2.2), hp=4)
    return dict(cam=((X + 1.32 - .08 * q.d, 2.05 - .18 * q.d, 1.70), (X - .02, -.80, 1.45), 1.5, 32), nums=W_ + ([(top(CT[8]), "300", 10001)] if False else []))


def s_rex():
    show(hero, CT[8]); crowd(9, 44, -44, -4, lambda x, y: abs(x - X) < 1.3 and y > -9)


def s_rex2():
    wipe("crate", "crt_"); show(CT[8]); crowd(12, 34, 3, 44, lambda x, y: abs(x - X) < 1.6 and y < 12)


def rex_low(q):
    W_ = step(q.f); r = 7 * math.sin(q.u * 2.3); look(8, eyes="closed" if q.n in (12, 13) else "open", mouth="smirk", brows="down", look=(0, .5)); stand_pose(CT[8], 1, (X, 0, 0), 0, headw=1.0, kind="belt", br=1.4 * math.sin(q.t * 2.4), hp=5, hy=r); return dict(cam=((X - .72 + .14 * q.d, -2.05 + .2 * q.d, .78), (X + .02, 0, 1.62), -4, 31), nums=W_ + [(top(CT[8]), "300", 10000)], pop=pop(q.t, 5.98))


def s_two():
    wipe("crate", "crt_", "keep"); show(hero, CT[8]); G_["blow"].off(); G_["bits"].off(); crowd(31, 40, -30, 30, lambda x, y: x > -2.6 and x < 5 and True); [crate((X - .95, .9, .14 + z), sz, rz, name="keep") for z, sz, rz in ((0, (.54, .40, .28), 24), (.25, (.44, .36, .21), 31))]


def s_two2():
    s_two()


CHEST = lambda: (P.bone_w(hero, "upperarm01.L") + P.bone_w(hero, "upperarm01.R")) / 2 - up * .13 + P.fwd(0) * .135


def hero_take(t, hy=0, hp=0, turn=0):
    """he simply stands there and takes it; the chest gives way for a moment"""
    k = math.exp(-max(0, t) * 6) * (t >= 0); stand_pose(hero, 0, (X, .10, 0), 0, headw=1.0, kind="wait", br=1.0 * math.sin(t * 2.3) - 5 * k * math.cos(t * 14), hy=hy, hp=hp + 5 * k); return k


def punch(q):
    t = q.t - HITT; W_ = step(q.f); hero_take(t, hp=-2); h = CHEST(); face(hero, eyes="calm" if t < -.5 else "open", brows="calm", smile=0, look=(0, 0)); look(8, eyes="open", mouth="frown" if t < -.3 else "a", brows="down", look=(0, 0)); strike(CT[8], (X - .03, -1.14, 0), 180, t, h - P.fwd(180) * .085)
    G_["dust"].at(t, (X, .1, .1), 2.6, .5, life=.9); sh = .05 * math.exp(-t * 7) if t >= 0 else 0
    return dict(cam=((X + 3.55 - .25 * q.d, -.62, 1.30), (X, -.36, 1.30), -1.5 - 2 * q.d, 33), nums=W_, shake=sh)


def hit(q):
    t = q.t - HITT; W_ = step(q.f); k = hero_take(t, hp=-2); h = CHEST(); face(hero, eyes="calm", brows="calm", smile=0, look=(0, .3)); look(8, eyes="open", mouth="a", brows="down", look=(0, 0)); strike(CT[8], (X - .03, -1.14, 0), 180, t, h - P.fwd(180) * .085); G_["dust"].off()                                                         # the blow goes out as wind on both sides of him: dust along the street, litter torn along
    G_["blow"].at(t, (X, .25, .15), 11, .9, (90, 125), life=1.5); G_["bits"].at(t, (X, .2, .7), 8, 3.6, (90, 120), life=2.4)
    return dict(cam=((X + 2.05 + .15 * q.d, -2.0 - .10 * q.d, 1.62), (X + .0, -.32, 1.36), 3, 33), nums=W_, shake=.10 * math.exp(-t * 4) * (t >= 0), wave=[h, max(0, t) * 1.5] if t >= -.03 else None, speed=[*prj_later(h), math.exp(-t * 3)])


def prj_later(p):
    return [.5, .45]


def crackle(q):
    """close on the fist"""
    t = q.t - HITT; W_ = step(q.f); hero_take(t); h = CHEST(); u = q.t - 9.14; tr = .006 * math.sin(q.t * 60) * (u > 0); strike(CT[8], (X - .03, -1.14, 0), 180, t, h - P.fwd(180) * .085 + Vector((tr, 0, tr))); look(8, eyes="wide" if u > .25 else "open", mouth="o" if u > .25 else "frown", brows="up" if u > .25 else "down", look=(0, -.6)); face(hero, eyes="calm", brows="calm", smile=0, look=(0, -.4))
    st = G_["star"]; c = Vector((X + 1.18 - .10 * q.d, -.72, 1.54)); f_ = h + Vector((0, -.10, .0)); st.hide_render = not 0 <= u < .42; k = .15 * (1 - max(0, u) / .5) * (1.25 if int(u * 15) % 2 else .85); st.scale = (k, k, k); st.location = f_.lerp(c, .10); st.rotation_euler = (c - f_).to_track_quat("Z", "Y").to_euler(); st.rotation_euler.rotate_axis("Z", int(max(0, u) * 15) * .7)
    G_["dust"].off(); return dict(cam=(c, h + Vector((0, -.17, .05)), 3, 38 + 5 * q.d), nums=[], shake=.012 * math.exp(-max(0, u) * 5) if u >= 0 else 0, ink=.95)


def ouch(q):
    """it was his own hand"""
    G_["star"].hide_render = True; W_ = step(q.f); u = q.u; face(hero, eyes="closed" if q.n in (14, 15) else "calm", brows="up" if u > .8 else "calm", smile=0, look=(0, -.3)); stand_pose(hero, 0, (X, .10, 0), 0, headw=1.0, kind="wait", br=math.sin(q.t * 2.3), hp=6 * ss(u, .5, 1.0), hy=0)
    r = CT[8]; sh = 2.2 * math.sin(u * 34) * math.exp(-u * .8); b = ss(u, 0, .35); d = {"upperleg01__L": (-28 * b - 6, 0, -8), "lowerleg01__L": (46 * b + 8, 0, 0), "upperleg01__R": (-14 * b, 0, 9), "lowerleg01__R": (40 * b + 8, 0, 0), "spine05": (13 * b, 0, sh), "spine03": (17 * b + sh, 0, 0), "head": (-14 * b + 3, sh, 5), **{"finger%d-%d__R" % (n, k): (24, 0, 0) for n in (2, 3, 4, 5) for k in (1, 2)}, **{"finger%d-%d__L" % (n, k): (38, 0, 0) for n in (2, 3, 4, 5) for k in (1, 2)}}; Y = 128
    pose(r, (X + .12, -1.02 - .48 * b, 0), Y, d, None, headw=1.0); f, s = P.fwd(Y), P.side_r(Y); c = (P.bone_w(r, "upperarm01.L") + P.bone_w(r, "upperarm01.R")) / 2 + f * .34 - up * (.20 - .012 * math.sin(u * 30)); arms(r, Y, (c, P.bone_w(r, "upperarm01.R") + s * .5 - up * .6, up * .75 - s * .35 + f * .3, -s + up * .1), (c - up * .055 - s * .03, P.bone_w(r, "upperarm01.L") - s * .5 - up * .6, s * .8 + up * .5, up - s * .4)); look(8, eyes="wide" if u < .7 or u > 1.0 else "closed", mouth="a" if u < 1.2 else "o", brows="sad" if u > .5 else "up", look=(0, -.5 if u < .9 else .6))
    return dict(cam=((X + 2.15 - .18 * q.d, -2.35 + .15 * q.d, 1.45), (X + .02, -.62, 1.66), 2, 27), nums=W_ + [(top(hero), "0", 10000), (top(r), "300", 10001)])


SHOTS = [(0, s_walk, walk), (1.62, s_walk, lambda q: walk(q, True)), (3.32, s_rex, rex_in), (5.42, s_rex2, rex_low), (6.95, s_two, punch), (8.16, s_two2, hit), (9.0, s_two, crackle), (10.36, s_two, ouch)]; END = 12.05
