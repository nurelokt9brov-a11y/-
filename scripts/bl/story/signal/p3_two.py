"""Part 3, 9.0 - 22.1 s: second fight, the 2,000 who is faster than a car. He listens, then breaks the arena in half"""
from arena import *
V9 = CT[10]; HIT_ = 18.42; G = {}


def build(need):
    sk = next(o for o in V9.children_recursive if o.name.startswith("ct10_skin") and "suit" not in o.name); sk.data.materials.append(M("#3a3448", shade="#241e38")); n = len(sk.data.materials) - 1        # a dark sports shirt under the jersey, down to the waist
    for p in sk.data.polygons:
        if .78 < p.center.z < 1.13 and abs(p.center.x) < .165:
            p.material_index = n
    people(("flat", "gasp")); build_arena(("flat", "gasp")); G["st"] = []
    for i in range(16):                                                      # streaks of her path round him
        o = mesh("streak", [(0, 0, 0)] * 40, [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(19)], (K.flat("stk1", "#f4ecff"), K.flat("stk2", "#8f7ae0"), K.flat("stk3", "#5a8ae8"))[i % 3]); o.visible_shadow = False; G["st"].append(o)


def base(**k):
    return dict(dict(grade="city", ink=.8, nums=[]), **k)


def off(*rk):
    def f():
        show(*rk); [AR[k].off() for k in ("dust", "rub")]; [setattr(o, "hide_render", True) for o in G["st"]]; broken(0)
        for o in V9.children_recursive:
            o.hide_render = V9 not in rk
    return f


def intro(q):
    t = q.t; crowd_act(t, "flat"); guard(V9, (0, 0, 0), -14, t, low=16, turn=0); look(10, eyes="closed" if q.n in (17, 18) else "half", mouth="smirk", brows="down", look=(0, .3)); h = P.bone_w(V9, "head")
    if q.n == 0 or "h" not in G:
        G["h"] = h.copy()
    h = G["h"]; return base(cam=(h + Vector((-1.05 + .2 * q.d, -1.95 + .15 * q.d, -.55)), h + Vector((.05, 0, .10)), -4, 31), nums=[(top(V9), "2,000", 10000)], pop=pop(t, 10.36))


def streaks(a, r, z, on=1.0):
    """bands on a circle, their heads at angle a (radians)"""
    rr = random.Random(int(a * 3) + 5)
    for i, o in enumerate(G["st"]):
        o.hide_render = on < .05
        ln = (.9 + 1.5 * rr.random()) * on; zz = z + (i / 16) * 1.55; ra = r + rr.uniform(-.14, .14); w = .012 + .035 * rr.random()
        for j in range(20):
            k = j / 19; b = a - ln * k - .1 * rr.random() * 0 - (i % 4) * .05
            for s in (0, 1):
                o.data.vertices[2 * j + s].co = (ra * math.cos(b), ra * math.sin(b), zz + (s * 2 - 1) * w * (1 - k) ** .7)
        o.data.update()


def run_(a, r=2.9, ph=0):
    """she sprints on the circle"""
    walk_pose(V9, ph % 1, "walk", (r * math.cos(a), r * math.sin(a), 0), math.degrees(a) + 180 - 0, headw=1.0); yaw = math.degrees(a) + 180; S.turn(V9, "spine05", Matrix.Rotation(R(26), 3, P.side_r(yaw) * -1)); bpy.context.view_layer.update()


def circle(q):
    """nobody can follow her"""
    t = q.t; crowd_act(t, "flat"); a = q.n * 1.02 + .4; run_(a, ph=q.n * .19); streaks(a - .10, 2.9, .12); look(10, eyes="open", mouth="flat", brows="down", look=(0, 0)); stand_pose(hero, 0, (0, 0, 0), 12, headw=1.0, kind="wait", hy=30 * math.sin(q.u * 3)); face(hero, eyes="open", brows="up", smile=0, look=(.8 * math.sin(q.u * 9), 0)); n = q.n % 5; AR["dust"].at(n / 15 + .04, (2.9 * math.cos((q.n - n) * 1.02 + .4), 2.9 * math.sin((q.n - n) * 1.02 + .4), .05), 2.6, .6, life=.35); return base(cam=((-1.2 + .8 * q.d, -8.6 + .5 * q.d, 2.6), (0, 0, 1.05), 2 - 3 * q.d, 30), nums=[(top(hero), "0", 3)], ink=.75)


def close(q):
    """eyes shut; the noise goes away"""
    t = q.t; crowd_act(t, "flat", 0); stand_pose(hero, 0, (0, 0, 0), 8, headw=1.0, kind="wait", br=1.2 * math.sin(t * 2.2), hp=4 * ss(q.u, .4, .9)); face(hero, eyes="open" if q.u < .28 else "narrow" if q.u < .42 else "closed", brows="calm", smile=0, look=(0, 0)); a = q.n * 1.02 + 2; streaks(a, 2.2, .55, .8); h = Vector((0, 0, P.bone_w(hero, "head").z)); return base(cam=(h + Vector((-.30 + .06 * q.d, -1.75 + .42 * q.d, .02)), h + Vector((.02, 0, .10)), 1.5, 36), nums=[])


AT = ((15.36, (.78, -.12), -90, 1), (16.12, (-.78, -.12), 90, -1), (16.92, (.10, .80), 0, 0))              # when, from where, her direction, which side of the picture


def listen(q):
    """left, right, behind you: every time he is already somewhere else"""
    t = q.t; crowd_act(t, "flat", 0); act = [(a, p, y, s) for a, p, y, s in AT if a - .16 <= t]; lean = 0; fw = 0
    for a, p, y, s in AT:
        k = ss(t, a - .10, a + .06) * (1 - ss(t, a + .34, a + .52)); lean += k * s; fw += k * (s == 0)
    d = {"upperleg01__L": (-10 - 22 * fw, 0, -7), "lowerleg01__L": (14 + 30 * fw, 0, 0), "upperleg01__R": (-3 - 22 * fw, 0, 8), "lowerleg01__R": (12 + 34 * fw, 0, 0), "spine05": (18 * fw, 15 * lean, 0), "spine03": (20 * fw, 17 * lean, 0), "head": (3 - 8 * fw, -14 * lean, 0), **{"finger%d-%d__%s" % (a, b, c): (16, 0, 0) for a in (2, 3, 4, 5) for b in (1, 2) for c in "LR"}}; pose(hero, (0, 0, 0), 0, d, None, headw=1.0); f, s_ = P.fwd(0), P.side_r(0); arms(hero, 0, *[(P.bone_w(hero, "upperarm01." + c) - up * .49 + s_ * g * (.09 + .10 * abs(lean)) + f * .08, P.bone_w(hero, "upperarm01." + c) + s_ * g * .5 - f * .6 - up * .3) for c, g in (("R", 1), ("L", -1))]); face(hero, eyes="closed", brows="calm", smile=0, look=(0, 0))
    vis = False
    if act:
        a, p, y, s = act[-1]; u = t - a; vis = u < .40
        if vis:
            back = Vector((p[0], p[1], 0)); away = Vector((math.sin(R(y)), -math.cos(R(y)), 0)); pos = back - away * (1.7 * (1 - ss(u, -.16, 0))) + away * .9 * ss(u, .24, .40) ** 2; hh = P.bone_w(hero, "head").z; tgt = Vector((0, 0, 1.55)) + away * .55 + (Vector((0, -.35, 0)) if s else Vector((.34, 0, .05))); strike(V9, tuple(pos), y, min(.02, u), tgt, back=lambda x: tgt)
    for o in V9.children_recursive:
        o.hide_render = not vis
    streaks(q.n * 1.02, 2.2, .2, .7 if not vis else 0); look(10, eyes="open" if t - (act[-1][0] if act else 0) < .12 else "wide", mouth="a", brows="down", look=(0, 0)); return base(cam=((.0 + .12 * math.sin(q.d * 5), -3.35 + .2 * q.d, 1.42), (0, 0, 1.40), 0, 32), nums=[], ink=.85, wave=None)


def floor_(q):
    """down, not at her"""
    t = q.t - HIT_; crowd_act(q.t, "flat" if t < .1 else "gasp", 0); w = ss(t, -.62, -.28); h = ss(t, -.14, 0) ** 1.4; dn = ss(t, -.16, 0); d = {}; P.fist(d, "R"); P.open_hand(d, "L"); d.update({"upperleg01__L": (-16 - 78 * dn, 0, -9), "lowerleg01__L": (22 + 84 * dn, 0, 0), "upperleg01__R": (0 - 8 * dn, 0, 10), "lowerleg01__R": (18 + 96 * dn, 0, 0), "foot__R": (-6 + 34 * dn, 0, 0), "spine05": (-6 * w + 30 * h, 0, 0), "spine03": (-9 * w + 30 * h, 0, -10 * w + 24 * h), "head": (6 * w - 30 * h, 0, 0)}); pose(hero, (0, 0, 0), -20, d, None, headw=1.0); S.ground(hero); bpy.context.view_layer.update(); f, s = P.fwd(-20), P.side_r(-20); sR, sL = P.bone_w(hero, "upperarm01.R"), P.bone_w(hero, "upperarm01.L"); tg = Vector((0, 0, 0)) + f * .52 + s * .10 + up * .085; arms(hero, -20, ((sR - up * .42 + f * .1 + s * .05).lerp(sR + up * .42 - f * .12 + s * .1, w).lerp(tg, h), sR + s * .6 - f * .5 + up * (.5 - 1.0 * h)), (sL - up * .42 - s * .16 - f * .12 * h + up * .25 * h, sL - s * .7 - f * .4)); face(hero, eyes="closed" if t < -.35 else "open", brows="down", smile=0, look=(0, -.2)); 
    AR["dust"].at(t, tuple(f * .5 + up * .05), 9, 1.2, life=1.0); AR["rub"].at(t, tuple(f * .5 + up * .05), 4, 6, life=2); cracks(t); [setattr(o, "hide_render", True) for o in G["st"]]; return base(cam=((-1.55 + .15 * q.d, -3.15 + .15 * q.d, .72), (.05, -.12, .98 - .22 * dn), -3, 28), shake=.12 * math.exp(-t * 5) if t >= 0 else 0, wave=[Vector(f * .5 + up * .05), t * 1.3] if t >= -.01 else None)


def cracks(t):
    """the first cracks run away from his fist along the line where the floor will part"""
    if "cr" not in G:
        r = random.Random(4); L = []; K_ = K.flat("crk", "#3a2036")
        for sg in (-1, 1):
            for j in range(26):
                y0, y1 = sg * j * .5, sg * (j + 1) * .5; w0, w1 = .10 * (1 - j / 34), .10 * (1 - (j + 1) / 34); o = mesh("crk", [(jag(y0) - jag(0) - w0, y0, .012), (jag(y0) - jag(0) + w0, y0, .012), (jag(y1) - jag(0) + w1, y1, .012), (jag(y1) - jag(0) - w1, y1, .012)], [(0, 1, 2, 3)], K_); L.append((o, j * .5))
        for j in range(16):
            a = r.uniform(0, 2 * math.pi); p = Vector((0, 0, .012)); 
            for i in range(5):
                a += r.uniform(-.5, .5); e = p + Vector((math.cos(a), math.sin(a), 0)) * r.uniform(.2, .5); n = Vector((-math.sin(a), math.cos(a), 0)) * .035 * (1 - i / 5); o = mesh("crk", [p - n, p + n, e + n * .7, e - n * .7], [(0, 1, 2, 3)], K_); L.append((o, e.length)); p = e
        G["cr"] = L
    for o, d_ in G["cr"]:
        o.hide_render = t < 0 or d_ > t * 22; o.location = (.02, -.45, 0)


def split(q):
    """the arena falls into two halves; she slides, he stands up between them"""
    t = q.t - 19.35; k = kf(t, [(0, 0), (.25, .12), (1.0, 1.0), (1.25, .93), (1.5, 1.0), (9, 1.0)]); [setattr(o, "hide_render", True) for o, _ in G.get("cr", [])]; crowd_act(q.t, "gasp", 0); broken(k); AR["dust"].at(t, (jag(0), 0, -.4), 12, 3.0, life=1.6); AR["rub"].at(t, (jag(2), 1.5, .1), 5, 8, life=2.4); H = AR["half"]; hp = H[0].matrix_world @ Vector((-1.5, -.8, 0)); stand_pose(hero, 1, tuple(hp), 60, headw=1.0, kind="wait"); face(hero, eyes="open", brows="calm", smile=0, look=(0, 0)); sl = ss(t, .25, 1.2); vp = H[1].matrix_world @ Vector((2.0 + 1.6 * sl, .3, 0)); d = {"upperleg01__L": (-88, 0, -14), "lowerleg01__L": (62, 0, 0), "upperleg01__R": (-74, 0, 12), "lowerleg01__R": (78, 0, 0), "spine05": (-14, 0, 0), "spine03": (4, 0, 0), "head": (6, 0, 0)}
    pose(V9, tuple(vp), -80, d, {"R": (-.42, .42, -.62), "L": (-.42, .42, -.62)}, headw=1.0, hz=0); z = min(P.bone_w(V9, "upperleg01.L").z, P.bone_w(V9, "upperleg01.R").z); V9.location.z += vp.z + .13 - z; bpy.context.view_layer.update(); look(10, eyes="wide", mouth="o", brows="up", look=(0, .2)); return base(cam=((-1.0 + .3 * q.d, -13.0 + 1.2 * q.d, 6.4 - .5 * q.d), (.15, 1.6, .75), -1.5 + 2 * q.d, 24), shake=.10 * math.exp(-t * 1.6), nums=[(top(hero), "0", 3)] + ([(top(V9), "2,000", 4)] if t > .8 else []), ink=.6)


SHOTS = [(9.0, off(V9), intro), (11.2, off(hero, V9), circle), (13.2, off(hero), close), (15.12, off(hero, V9), listen), (17.62, off(hero), floor_), (19.35, off(hero, V9), split)]; END = 22.1
