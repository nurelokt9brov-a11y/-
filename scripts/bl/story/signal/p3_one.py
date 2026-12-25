"""Part 3, 0 - 9.0 s: first fight, the 500. Six punches into the air, one finger"""
from arena import *
import runner
B9 = CT[9]; HX = -.75; TAP = 91 / 15


def build(need):
    people(("laugh", "gasp"), ("laugh", "gasp")); hide(B9); build_arena(("laugh", "gasp")); AR["dust2"] = Rubble(40, M("#f0dcc0", shade="#b89aa0"), .55, "dust", 9, True); AR["bits"] = Rubble(70, M("#c08a68", shade="#744860"), .085, "bits", 11)


def base(**k):
    return dict(dict(grade="city", ink=.8, nums=[]), **k)


def wide(q):
    t = q.t; crowd_act(t); guard(B9, (1.7, 0, 0), -90, t); look(9, eyes="open", mouth="smirk", brows="down", look=(0, 0)); stand_pose(hero, 0, (-1.7, 0, 0), 90, headw=1.0, kind="wait", br=math.sin(t * 2)); return base(cam=((-3.4 + 1.0 * q.d, -14.6 + 3.2 * q.d, 7.4 - 2.4 * q.d), (.2, 1.5, 2.1 - .5 * q.d), -2, 24), nums=[(top(hero), "0", 10000 if q.d > 2 else 3), (top(B9), "500", 10001 if q.d > 2 else 4)], ink=.55)


def meet(q):
    """he grins, the number jumps"""
    t = q.t; crowd_act(t); guard(B9, (.2, 0, 0), -52, t, turn=10); hide(hero); look(9, eyes="closed" if q.n in (9, 10) else "open", mouth="smirk", brows="down", look=(0, 0)); h = Vector((.2, 0, 1.55)); return base(cam=(h + Vector((-1.35, -1.75 + .15 * q.d, -.55)), h + Vector((.10, 0, .13)), -4, 31), nums=[(top(B9), "500", 10000)], pop=pop(t, 1.30))


def laughing(q):
    a = R(62); c = Vector((math.cos(a), math.sin(a), 0)); crowd_act(q.t, "laugh", 1.4, near=c * (RAD + 3.2) + up * 3); return base(cam=(tuple(c * (RAD - 1.7 + .4 * q.d) + up * 3.75), tuple(c * (RAD + 4.6) + up * 4.05), 2, 30), nums=[(o.matrix_world @ AR["laugh"][i][1], "{:,}".format((120, 300, 80, 640, 210, 55, 900, 420, 150)[j % 9]), j) for j, (o, i, _, row, *_r) in enumerate(AR["aud"]) if row < 6 and (o.location - c * (RAD + 3)).length < 5.5], ink=.7)


def swings(q):
    """six real blows at a man who is never there: he slips under and beside every one of them"""
    t = q.t; crowd_act(t); ph = (round(t * 15) - 58) / 4; n = max(0, min(5, int(ph))); w = math.exp(-((ph - n - .55) / .26) ** 2); W_ = flurry(B9, (.52 - .16 * w, .02, 0), -90, ph); look(9, eyes="open", mouth="a" if ph % 1 > .15 else "frown", brows="down", look=(0, 0)); sd = -1 if n % 2 == 0 else 1; k = w * sd; lo = w * (.4 + .6 * (n in (2, 5)))
    d = {"upperleg01__L": (-22 - 30 * lo, 0, -10), "lowerleg01__L": (36 + 44 * lo, 0, 0), "upperleg01__R": (-6 - 26 * lo, 0, 11), "lowerleg01__R": (32 + 40 * lo, 0, 0), "foot__R": (-14, 0, 0), "spine05": (6 + 9 * lo, 15 * k, 0), "spine03": (4 + 9 * lo, 17 * k, 9 * k), "spine01": (3, 9 * k, 5 * k), "neck01": (-2 - 5 * lo, -7 * k, 0), "head": (-4 - 6 * lo, -17 * k, -10 * k)}; [P.fist(d, c, .25) for c in "LR"]
    pose(hero, (HX - .10 * w, -.03 - .07 * k, 0), 90, d, None, headw=1.0); f, s = P.fwd(90), P.side_r(90); arms(hero, 90, *[(P.bone_w(hero, "upperarm01." + c) - f * (.06 + .16 * w) - up * (.50 - .06 * w) + s * (g * .13 - .16 * k), P.bone_w(hero, "upperarm01." + c) + s * g * .5 - f * .8 - up * .3) for c, g in (("R", 1), ("L", -1))]); face(hero, eyes="calm", brows="calm", smile=.3, look=(.25 * k, 0))
    return ph, n, w, [(W_["R" if n % 2 == 0 else "L"], .075, (255, 226, 196))] if .3 < ph - n < .62 else []


def six_a(q):
    """through his eyes: the fists come right into the picture"""
    ph, n, w, sm = swings(q); hide(hero); return base(cam=((-.66 + .03 * q.d, -.03 + .13 * w * (1 if n % 2 == 0 else -1), 1.50 - .06 * w), (.45, .02, 1.42), 9 * w * (1 if n % 2 == 0 else -1), 18), smear=sm, shake=.012 + .02 * w)


def six_b(q):
    """beside his head: a fist whips past on each side"""
    ph, n, w, sm = swings(q); return base(cam=((-.95 + .25 * q.d, -1.55, 1.36), (-.42, 0, 1.44), -6 + 9 * q.d, 27), smear=sm, shake=.012)


def six_c(q):
    """from the floor, behind his shoulder"""
    ph, n, w, sm = swings(q); return base(cam=((-1.75 + .2 * q.d, -1.25 - .2 * q.d, .42), (.02, 0, 1.22), 7 - 8 * q.d, 21), smear=sm, shake=.018)


def sprint(rig, x, yaw, ph, run="09_01", cock=0.0, lean=0.0, y=0.0):
    """the run of a living human being (recorded), feet stand on the ground when his stood, both in the air when his were. cock 0..1 = the right arm goes back for the blow"""
    for c in "RL":
        rig.pose.bones["wrist." + c].scale = (1, 1, 1)
    d = {}; P.fist(d, "L", .75); P.fist(d, "R", .75 + .25 * cock); pose(rig, (x, y, 0), yaw, d, None, headw=1.0); z0 = rig.location.z; _, hip = runner.run(rig, run, ph); f, s = P.fwd(yaw), P.side_r(yaw)
    if lean:
        S.turn(rig, "spine05", Matrix.Rotation(R(lean), 3, -s)); S.turn(rig, "neck01", Matrix.Rotation(R(-lean * .7), 3, -s))
    bpy.context.view_layer.update(); mid = (P.bone_w(rig, "upperleg01.L") + P.bone_w(rig, "upperleg01.R")) / 2; rig.location.z += hip - mid.z; bpy.context.view_layer.update(); z = rig.location.z; S.ground(rig); rig.location.z = max(z, rig.location.z); bpy.context.view_layer.update()
    if cock:
        sh = P.bone_w(rig, "upperarm01.R"); w = P.bone_w(rig, "lowerarm02.R", True); F.hand_ik(rig, {"R": (w.lerp(sh - f * .30 - up * .06 + s * .20, cock), sh - f * 1.0 - up * .1 + s * .5)}); bpy.context.view_layer.update()
    return f, s


def trail(x, yaw, n, key):
    """dust kicked up behind a runner, a fresh cloud with every step"""
    f = P.fwd(yaw); b = (n % 4) / 15 + .14; AR[key].at(b, tuple(Vector((x, 0, .05)) - f * (.10 + 10.0 * b)), 10, 3.4, (math.degrees(math.atan2(-f.y, -f.x)), 50), life=.45)


def charge(q, X0, X1, zoom):
    """both of them run at each other, one from each side of the picture"""
    t = q.t; crowd_act(t, "laugh", 1.2); k = q.u / q.len; k = k * (.80 + .20 * k); D_ = (X0 - X1) * k; xs = X0 - D_; ck = ss(q.d, .35, .95) * zoom          # sprinters: 10 metres a second, long leaps between the steps
    sprint(hero, -xs, 90, .10 + .35 * zoom + D_ / 1.25 / runner.stride(hero, "09_01"), "09_01", cock=.55 * ck, lean=15); sprint(B9, xs, -90, .62 + D_ / 1.25 / runner.stride(B9, "16_45"), "16_45", cock=ck, lean=17)
    face(hero, eyes="calm", brows="down", smile=0, look=(.2, 0)); look(9, eyes="open", mouth="a", brows="down", look=(0, 0)); trail(-xs, 90, q.n, "dust"); trail(xs, -90, q.n + 2, "dust2"); return t, xs


def wall(x, sg, D_, V):
    """the sand he tore up: a wall that stands where he was and swells the longer ago it is"""
    for i, (o, a, v, w, z, r_) in enumerate(AR["dust"].o):
        s_ = .30 * math.floor(D_ / .30) - .30 * i * .62 + .1 * math.sin(i * 7.3); g = (D_ - s_) / V; k = .16 + .86 * (1 - math.exp(-g * 6)); o.hide_render = g < .035; o.scale = (k * (.75 + .5 * w),) * 3; o.location = (x + sg * (D_ - s_), (v - .6) * 1.1 * k, k * (.35 + 1.15 * w * (i % 3) / 2)); o.rotation_euler = (a, a * 2 + g * 2, r_)


def dash(q, rig, sg, run, X0, X1, ph0):
    """one runner: his face fills the picture, then the camera is thrown back and there is the whole man, flying over the sand with a wall of dust behind him"""
    t = q.t; crowd_act(t, "laugh", 1.2); D_ = (X0 - X1) * q.u / q.len; x = sg * (X0 - D_); yw = -90 * sg; sprint(rig, x, yw, ph0 + D_ / 1.25 / runner.stride(rig, run), run, lean=38); f = P.fwd(yw); hd = P.bone_w(rig, "head"); k = ss(q.n, .4, 4.6) ** .8; n = q.n
    AR["dust2"].off(); wall(x, sg, D_ + 4, (X0 - X1) / q.len)
    near = hd + f * .16 + Vector((0, -.62, .06)); far = Vector((x, 0, 0)) - f * .15 + Vector((0, -4.5, .62)); tn, tf = hd + f * .10 + up * .07, Vector((x, 0, 1.02)) + f * .10; return base(cam=(near.lerp(far, k), tn.lerp(tf, k), sg * (4 - 9 * k), 26), shake=.02 + .02 * k, ink=.8)


def dash_h(q):
    face(hero, eyes="calm", brows="down", smile=0, look=(.3, 0)); return dash(q, hero, -1, "09_01", 9.6, 5.0, .30)


def dash_e(q):
    look(9, eyes="open", mouth="a", brows="down", look=(0, 0)); return dash(q, B9, 1, "16_45", 9.6, 4.4, .05)


def rush2(q):
    t, xs = charge(q, 5.2, .92, 1); return base(cam=((-.15, -7.2 + 3.7 * ss(q.d, -.1, 1), .80), (-.05, 0, 1.28), -3 + 2 * q.d, 27), shake=.045, ink=.8)


def tap(q):
    """they meet: his whole fist passes the head, one finger stops him"""
    import punch
    t = q.t; crowd_act(t, "laugh" if t < TAP + .1 else "gasp", .6); a = t - TAP; e = a if a < 0 else .22 * a if a < .27 else .06 + 1.25 * (a - .27)
    b_, tw, ln, off = punch.body(min(a, .3) if a > -.03 else a * 1.6); P.fist(b_, "L"); f, s = P.fwd(90), P.side_r(90); hx = HX - .10 - 4.2 * max(0, -a); pose(hero, (hx + off * .4, 0, 0), 90, b_, None, headw=1.0)
    if a < 0:
        strike(B9, (.44 - 3.6 * a, .02, 0), -90, min(-.02, a * .9), (HX + .02, .30, 1.62), big=1.0); look(9, eyes="wide" if a > -.10 else "open", mouth="a", brows="down", look=(0, 0))
    else:
        thrown(B9, .36 + 9 * e * e + 4.5 * e, .02, -90, max(.03, e * 1.3), 1.10 + .5 * e, 46 * ss(e, .05, .34), seed=1); look(9, eyes="wide" if a < .27 else "closed", mouth="a", brows="up", look=(0, -.4))
    sR, sL = P.bone_w(hero, "upperarm01.R"), P.bone_w(hero, "upperarm01.L"); tgt = Vector((-.10, -.10, 1.33)); r_ = (sR - f * .20 - up * .20 + s * .16).lerp(tgt, ss(a, -.21, 0)) + f * .06 * ss(a, 0, .3); curl(hero, "R"); l_ = sL + (f * .34 - up * .12).lerp(-f * .20 - up * .40 - s * .18, ss(a, -.18, .02)); arms(hero, 90, (r_, sR + s * .6 - up * .5, f - up * .02, up * .5 - s * .8), (l_, sL - f * 1.0 - s * .4 - up * .3))
    face(hero, eyes="calm", brows="down" if a < .3 else "calm", smile=0, look=(.2, 0)); AR["dust"].at(a, (-.1, 0, .06), 7, 1.0, (0, 180), life=1.0); AR["dust2"].at(a - .03, (.1, .5, .06), 9, 2.2, (90, 150), life=1.2); AR["bits"].at(a, (.0, .15, .05), 5.5, 5.5, (60, 170), life=1.2)
    ax = max(0, a - .27); return base(cam=((-.32 + .5 * ax, -3.35 - .9 * ax, 1.02), (-.05 + .8 * ax, 0, 1.36), -2 + 5 * max(0, a), 31), shake=.10 * math.exp(-a * 4) if a >= 0 else .03, ink=.8)


def curl(rig, sd):
    """all fingers but the first one closed"""
    for n in (3, 4, 5):
        for j in (1, 2, 3):
            b = rig.pose.bones["finger%d-%d.%s" % (n, j, sd)]; b.matrix_basis = b.matrix_basis @ Matrix.Rotation(R((55, 80, 60)[j - 1]), 4, "X")
    bpy.context.view_layer.update()


def flying(q):
    """the 500 leaves through the wall; nobody laughs any more"""
    t = q.t; u = q.u; HITW = .34; crowd_act(t, "gasp" if u > HITW + .1 else "laugh", .2); x = -6 + 18.6 * min(1, u / HITW); stand_pose(hero, 1, (-6.6, 0, 0), 90, headw=1.0, kind="wait"); B9.hide_render = u > HITW
    for o in B9.children_recursive:
        o.hide_render = u > HITW + .02
    if u <= HITW + .02:
        thrown(B9, x, 0, -90, .30 + u, 1.2 + .55 * math.sin(math.pi * min(1, u / HITW)), 50 + 250 * u, seed=1); look(9, eyes="wide", mouth="a", brows="up", look=(0, 0))
    AR["rub"].at(u - HITW, (12.7, 0, 1.4), 6, 5, (180, 65), life=3); AR["dust"].at(u - HITW, (12.6, 0, .9), 9, 2.4, (180, 85), life=1.5); G["hole"].hide_render = u < HITW; return base(cam=((-9.4 + .5 * q.d, -1.55 + .1 * q.d, 1.9), (6, .75, 2.05), 1.5, 27), nums=[(top(hero), "0", 10000)], shake=.10 * math.exp(-(u - HITW) * 5) if u > HITW else 0, ink=.65)


G = {}


def s_fly():
    far_ring(False); show(hero, B9); AR["dust2"].off(); AR["bits"].off()
    if "hole" not in G:                                                      # a broken dark opening in the wall
        r = random.Random(2); n = 18; o = mesh("hole", [(0, 0, 0)] + [(0, math.cos(2 * math.pi * i / n) * r.uniform(.9, 1.5), math.sin(2 * math.pi * i / n) * r.uniform(.75, 1.15)) for i in range(n)], [(0, 1 + (i + 1) % n, 1 + i) for i in range(n)], K.flat("holem", "#2a1a30")); o.location = (12.90, 0, 1.25); G["hole"] = o


def far_ring(off):
    """from low down the far circle on the sand breaks into dashes: away with it"""
    if off and "ringo" not in G:
        G["ringo"] = [(o, o.hide_render) for o in bpy.data.objects if o.name.startswith(("ring", "wholer")) and o.type == "MESH" and max(abs(v.co.x) + abs(v.co.y) for v in o.data.vertices) > 7]
        [setattr(o, "hide_render", True) for o, _ in G["ringo"]]
    elif not off and "ringo" in G:
        [setattr(o, "hide_render", h) for o, h in G.pop("ringo")]


def s_rush():
    s_all(); far_ring(True)


def s_all():
    far_ring(False); show(hero, B9); "hole" in G and setattr(G["hole"], "hide_render", True); [AR[k].off() for k in ("dust", "dust2", "rub", "bits")]


def silent(q):
    a = R(118); c = Vector((math.cos(a), math.sin(a), 0)); near = c * (RAD + 3.2) + up * 3
    if "mix" not in G:                                                       # no two alike side by side
        G["mix"] = 1; A = AR["aud"]; got = []
        for j in sorted(range(len(A)), key=lambda j: (A[j][4] - near).length):
            if (A[j][4] - near).length > 8:
                break
            by = [(A[k][1] // 2, (A[k][4] - A[j][4]).length) for k in got]; b = max(range(1, 7), key=lambda i: (min([d for g, d in by if g == i], default=99), (i * 5 + j) % 7)); A[j] = (A[j][0], 2 * b + j % 2, *A[j][2:]); got.append(j)
    crowd_act(q.t, "gasp", 0, near=near); bpy.context.view_layer.update(); return base(cam=(tuple(c * (RAD - 2.2 + .5 * q.d) + up * 3.9), tuple(c * (RAD + 4.6) + up * 4.25), -1.5, 31), nums=[(o.matrix_world @ AR["gasp"][i][1], "{:,}".format((120, 300, 80, 640, 210, 55, 900, 420, 150)[j % 9]), j) for j, (o, i, _, row, *_r) in enumerate(AR["aud"]) if row < 6 and (o.location - c * (RAD + 3)).length < 6.5], ink=.7)


SHOTS = [(0, s_all, wide), (1.05, s_all, meet), (2.12, s_all, laughing), (2.80, s_rush, dash_h), (49 / 15, s_rush, dash_e), (3.80, s_rush, six_a), (4.40, s_rush, six_b), (74 / 15, s_rush, six_c), (5.40, s_rush, rush2), (5.867, s_rush, tap), (6.60, s_fly, flying), (7.72, s_all, silent)]; END = 9.0
