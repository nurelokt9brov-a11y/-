"""Part 3, 46.55 - 54.2 s: the open door, the empty room, the marker"""
from stage import *
import room_set as RS
from hall_set import lathe
G_ = {}; DY0, DY1, DH = -2.62, -1.28, 2.32                                   # the doorway in the left wall
MK = Vector((.10, -.72, .062))                                               # the marker on the rug


def build(need):
    ns = lambda o: (setattr(o, "visible_shadow", False), o)[1]; g = dict(shot=None, noshadow=ns, mia=mia, hero=hero, sc=sc, hide=hide, CZ=[champ] * 6, ANIM=lambda api: G_.update(api)); g.update({k: v for k, v in globals().items() if k not in g}); RS.build_room(g); show(hero)
    for o in [o for o in bpy.data.objects if o.name.split(".")[0] in ("inf", "nib", "mk1", "mk2", "left", "num", "ask", "cube")]:
        bpy.data.objects.remove(o, do_unlink=True)
    wb, tr, dr = K.paint("wallB", "#e0bc94", "#a18792", blotch=.20, bscale=.9), M("#f2e4cc", shade="#a493a8"), M("#8f5f48", shade="#54385a", blotch=.3, bscale=2.5); X = RS.XL - .1
    for a, b, c, d in ((RS.YF, DY0, 0, RS.ZC), (DY1, RS.YB, 0, RS.ZC), (DY0, DY1, DH, RS.ZC)):
        box("lw", (X, (a + b) / 2, (c + d) / 2), (.2, b - a, d - c), wb)
    for y in (DY0, DY1):
        box("dj", (X + .02, y, DH / 2), (.26, .08, DH), tr, bev=.01)
    box("dj", (X + .02, (DY0 + DY1) / 2, DH), (.26, DY1 - DY0 + .16, .09), tr, bev=.01); e = bpy.data.objects.new("hinge", None); COL.objects.link(e); e.location = (RS.XL + .02, DY1 - .04, 0); before = set(bpy.data.objects); w = DY1 - DY0 - .1
    box("dp", (0, -w / 2, DH / 2), (.045, w, DH - .05), dr, bev=.006); [box("dpp", (.026, -w / 2 + sg * w * .22, z), (.012, w * .32, h), M("#a6715a", shade="#64445e"), bev=.004) for sg in (-1, 1) for z, h in ((.55, .70), (1.45, .82))]; [lathe("kn", [(.0, 0), (.03, .01), (.012, .03), (.034, .055), (.0, .085)], (0, 0, 0), M("#e8b84a", shade="#a0703e")) for _ in (0,)]
    for o in [o for o in bpy.data.objects if o not in before and o is not e]:
        if o.name.startswith("kn"):
            o.rotation_euler = (0, R(90), 0); o.location = (.022, -w + .09, 1.0)
        o.parent = e
    G_["door"] = e; box("hw", (RS.XL - 1.9, -1.9, 1.4), (.1, 4, 2.8), M("#c9a07e", shade="#80607a")); box("hf", (RS.XL - 1.05, -1.9, -.02), (1.8, 4, .04), M("#a47050", shade="#64465a"))
    for sg in (-1, 1):
        box("hs", (RS.XL - 1.05, -1.9 + sg * 1.6, 1.4), (1.8, .1, 2.8), M("#b98f74", shade="#745670"))
    red, wh, cap = M("#d8304e", shade="#8c2848"), M("#f3e8d4", shade="#a493a8"), M("#a82440", shade="#6c1c3a"); ax = Vector((.92, .38, 0)).normalized(); q = ax.to_track_quat("Z", "Y").to_euler(); G_["mk"] = []        # the uncapped marker and its cap
    for a, b, r0, r1, m in ((-.075, .045, .0125, .0125, red), (.045, .058, .0125, .006, wh), (.058, .074, .005, .0025, K.flat("pink", "#d8304e")), (-.080, -.074, .0135, .0135, wh)):
        o = cyl("mkr", MK + ax * (a + b) / 2, r0, b - a, m, n=18, r2=r1); o.rotation_euler = q; o.pass_index = 5; G_["mk"].append(o)
    o = cyl("mkc", MK + Vector((.03, -.17, 0)), .0145, .05, cap, n=18); o.rotation_euler = Vector((.3, 1, 0)).to_track_quat("Z", "Y").to_euler(); o.pass_index = 5
    p = os.path.join(TMPD, "left_inf.png"); im = Image.new("RGB", (900, 620), "#fbf4e4"); d = ImageDraw.Draw(im); L = [(450 + 300 * math.cos(a) / (1 + math.sin(a) ** 2), 310 + 300 * math.sin(a) * math.cos(a) / (1 + math.sin(a) ** 2) * 1.25) for a in np.linspace(.15, 5.3, 200)]; d.line(L, fill="#d8304e", width=20, joint="curve"); x, y = L[-1]; d.line([(x, y), (x + 70, y + 130), (x + 210, y + 215)], fill="#d8304e", width=14, joint="curve"); im.save(p)      # the drawing she did not finish: the line runs off the sheet
    m = K.paint("infp", "#ffffff", "#a493a8", at=.1, img=p); o = mesh("infs", [(-.21, -.145, 0), (.21, -.145, 0), (.21, .145, .0), (-.21, .145, 0)], [(0, 1, 2, 3)], m); uv = o.data.uv_layers.new(); [setattr(uv.data[i], "uv", c) for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; o.location = MK + Vector((-.30, .10, -.006)); o.rotation_euler = (0, 0, R(12)); o.pass_index = 5
    box("st1", (1.02, -1.25, .17), (.36, .36, .04), M("#c9684f", shade="#7c4058"), (R(78), 0, R(24)), bev=.01); [cyl("st2", (1.02 + a, -1.42 + b, .14 + c), .017, .34, M("#a2694a", shade="#5e3f58"), (R(82), 0, R(24 + 6 * a * 10)), 10) for a in (-.13, .13) for b, c in ((-.02, .0), (.05, .26))]      # an overturned stool


def view(q, cam, nums=(), **k):
    return dict(dict(cam=cam, grade="room", fill=.20, ink=1.0, nums=list(nums), sun=list(RS.SUN), win=[RS.XW, *RS.WY, *RS.WZ], glow=[], bulbs=[]), **k)


def shut_num(q):
    return [(top(hero), "0", 10000)]


from street_set import walk_pose, stand_pose, NPH as NP


MID = (DY0 + DY1) / 2


def jamb(rig, z=1.30):
    """the place on the door frame his right hand takes hold of"""
    return Vector((RS.XL + .08, DY0 + .02, z))


def hold(rig, yaw, k, sway=0.0):
    """right hand goes to the door frame and leans on it, the left one hangs loose; k 0..1"""
    f, s = P.fwd(yaw), P.side_r(yaw); sR, sL = P.bone_w(rig, "upperarm01.R"), P.bone_w(rig, "upperarm01.L"); a = P.bone_w(rig, "lowerarm02.R", True).lerp(jamb(rig), k); T_ = {"R": (a, sR + s * .6 - up * .7 - f * .2), "L": (sL - up * (.50 - .02 * sway) + f * (.10 + .05 * sway) - s * .10, sL - s * .5 - f * .6 - up * .4)}
    F.hand_ik(rig, T_); bpy.context.view_layer.update(); k > .5 and S.aim_hand(rig, "R", Vector((.25, -.25, 1)).normalized(), Vector((-.6, .7, .2)).normalized()); S.aim_hand(rig, "L", (-up + f * .35).normalized(), (f + s * .4).normalized()); bpy.context.view_layer.update()


def come(q):
    """he hurries in from the corridor, stops on the threshold and catches the door frame"""
    n = q.n; G_["door"].rotation_euler = (0, 0, R(40 + 122 * ss(q.t, 46.45, 47.0))); x0, x1 = RS.XL - 1.45, RS.XL + .22; go = 1.44 / NP * n * 1.6; x = min(x1, x0 + go); st = ss(x0 + go, x1 - .12, x1 + .40)
    if st < .5:
        walk_pose(hero, n * 1.6 % NP / NP, "walk", (x, MID, 0), 90, headw=1.0, hy=10 * math.sin(q.u * 4), hp=2)
    else:
        lean_in(q.t, x1, ss(st, .5, 1), 22 * math.sin(q.u * 5), 6)
    face(hero, eyes="open", brows="up", smile=.2 if q.u < .4 else 0, look=(.35 * math.sin(q.u * 5), 0)); return view(q, ((1.55 - .12 * q.d, -2.95, 1.32), (RS.XL + .2, -1.60, 1.26), 1.5, 26), shut_num(q) if x > RS.XL - .45 else [])


def lean_in(t, x, k, hy, hp, sink=0.0, yaw=84):
    """he stands with his weight on one leg and on the hand at the door frame, out of breath, looks round"""
    b = math.sin(t * 7.5); d = {"upperleg01__L": (-22 * k, 4, 4), "lowerleg01__L": (24 * k + 4, 0, 0), "upperleg01__R": (6, -4, -3), "lowerleg01__R": (6 + 6 * sink, 0, 0), "foot__R": (-6, 0, 0), "spine05": (4 * k + 2 * sink, 0, 4), "spine03": (6 * k + 1.8 * b * (1 - .5 * sink) + 3 * sink, -8 + hy * .22, 3), "spine01": (1.4 * b + 2 * sink, hy * .15, 0), "neck01": (-4 + 2 * sink, hy * .15, 0), "head": (hp - 6 + 7 * sink, hy * .7, -5 + 4 * sink)}
    [P.fist(d, c, .28) for c in "LR"]; pose(hero, (x, MID - .24 * k, 0), yaw, d, None, headw=1.0); hold(hero, yaw, k, math.sin(t * 2.3))


def door(q):
    """the door is open: he looks for her, left, right, then he understands"""
    t = q.t; G_["door"].rotation_euler = (0, 0, R(162)); a = ss(q.u, .55, .95); hy = kf(q.u, [(0, -24), (.18, -26), (.42, 24), (.6, 20), (.95, 2), (2, 0)]); lean_in(t, RS.XL + .22, 1, hy, 2, a, 72); face(hero, eyes="closed" if .28 < q.u < .36 else "open" if a < .5 else "wide", brows="up" if a < .5 else "sad", smile=0, look=(hy / 40, -.35 * a)); h = P.bone_w(hero, "head")
    if q.n == 0 or "h" not in G_:
        G_["h"] = h.copy()
    h = G_["h"]; return view(q, (h + Vector((1.95 - .30 * q.d, -.85 + .05 * q.d, .02)), h + Vector((0, -.06, -.04)), -1.5, 31), shut_num(q))


def gone(q):
    """the whole room and nobody in it: two slow steps, and the strength leaves his shoulders"""
    G_["door"].rotation_euler = (0, 0, R(162)); show(hero); yaw = 128; f, s = P.fwd(yaw), P.side_r(yaw); g = min(1, q.u / .85); g = g * (1.6 - .6 * g); pos = Vector((-1.60, -1.80, 0)) + f * .80 * g; a = ss(q.u, .70, 1.25)
    if a <= 0:
        walk_pose(hero, (.10 + .55 * g) % 1, "slump", tuple(pos), yaw, headw=1.0, hy=16 * math.sin(q.u * 4), hp=-8)
    else:
        b = math.sin(q.t * 3); d = {"upperleg01__L": (-16, 4, 4), "lowerleg01__L": (22, 0, 0), "upperleg01__R": (4, -4, -3), "lowerleg01__R": (8, 0, 0), "foot__R": (-6, 0, 0), "spine05": (3 + 5 * a, 0, -4), "spine03": (5 + 9 * a + b, 3, 3), "spine01": (5 * a, 0, 0), "neck01": (6 * a, 0, 0), "head": (8 + 14 * a, 6 - 6 * a, 4)}; [P.fist(d, c, .28) for c in "LR"]; pose(hero, tuple(pos), yaw, d, None, headw=1.0); T_ = {}
        for sd, sg in (("R", 1), ("L", -1)):
            sh = P.bone_w(hero, "upperarm01." + sd); T_[sd] = (sh - up * .53 + f * (.07 + .05 * a + .012 * b) + s * sg * .07, sh + s * sg * .5 - f * .7 - up * .4)
        F.hand_ik(hero, T_); bpy.context.view_layer.update(); [S.aim_hand(hero, sd, (-up + f * .3).normalized(), (f - s * sg * .5).normalized()) for sd, sg in (("R", 1), ("L", -1))]; bpy.context.view_layer.update()
    return view(q, ((-1.95 + .15 * q.d, -4.6 + .35 * q.d, 1.62), (.35, .5, .92), -1, 24), shut_num(q))


def marker(q):
    """on the floor"""
    e = ss(q.d, 0, .9); hide(hero); return view(q, ((-.42 + .20 * e, -1.62 + .22 * e, .72 - .14 * e), (MK.x - .06, MK.y + .02, .04), 2 - 3 * e, 36), ink=.8)


def fist(q):
    """he kneels, the marker in his hand; the soft face is over"""
    t = q.t; u = q.u; c = ss(t, 53.35, 53.7); hy = 14; d = {"upperleg01__L": (-88, 0, -10), "lowerleg01__L": (88, 0, 0), "upperleg01__R": (4, 0, 8), "lowerleg01__R": (92, 0, 0), "foot__R": (30, 0, 0), "spine05": (6, 0, 0), "spine03": (8 + 1.2 * math.sin(t * 3), 0, 0), "head": (20 - 24 * c, 0, 0)}; P.fist(d, "R", .55 + .45 * c); pose(hero, (.05, -.30, 0), hy, d, None, headw=1.0); S.ground(hero); bpy.context.view_layer.update(); f, s = P.fwd(hy), P.side_r(hy); sR, sL = P.bone_w(hero, "upperarm01.R"), P.bone_w(hero, "upperarm01.L"); kn = P.bone_w(hero, "lowerleg01.L"); w = sR + f * .34 - up * .20 - s * .16; arms(hero, hy, (w, sR + s * .5 - up * .7, (-s * .7 + up * .5 + f * .4), (up * .9 + f * .2)), (kn + up * .07 - f * .04, sL - s * .5 - up * .4, f * .8 - up * .5, s)); g_ = P.bone_w(hero, "finger3-1.R"); wipe("hmk"); ax = (up * .92 + s * .25 - f * .1).normalized(); q_ = ax.to_track_quat("Z", "Y").to_euler()
    for a, b, r0, r1, m in ((-.075, .045, .0125, .0125, M("#d8304e", shade="#8c2848")), (.045, .058, .0125, .006, M("#f3e8d4", shade="#a493a8")), (.058, .074, .005, .0025, K.flat("pink", "#d8304e"))):
        o = cyl("hmk", g_ - up * .02 + f * .015 + ax * (a + b) / 2, r0, b - a, m, n=18, r2=r1); o.rotation_euler = q_; o.pass_index = 5
    [setattr(o, "hide_render", True) for o in G_["mk"]]; face(hero, eyes="closed" if 53.2 < t < 53.4 else "soft" if c < .5 else "open", brows="sad" if c < .5 else "down", smile=0, look=(0, -.5 * (1 - c))); h = P.bone_w(hero, "head")
    if q.n == 0 or "h3" not in G_:
        G_["h3"] = h.copy()
    h = G_["h3"]; return view(q, (h + Vector((-.62 + .10 * q.d, -1.75 + .35 * q.d, -.26)), h + Vector((-.03, -.05, -.05)), -2, 34), shut_num(q), shake=.004 * c)


SHOTS = [(46.55, lambda: show(hero), come), (48.3, lambda: show(hero), door), (49.55, None, gone), (50.95, None, marker), (52.75, lambda: show(hero), fist)]; END = 54.45
