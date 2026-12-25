"""Part 2, 39.75 - 47.05 s: the poster on the wall, the list, the zero"""
from p2_law import *
WX, PY, PZ = 4.0, 4.0, 1.72                                                  # a free-standing notice wall on the road side; it faces -y


def build(need):
    common(); wl, tr = M("#cdb39a", shade="#86688e", blotch=.35, bscale=1.2), M("#8a5a4c", shade="#54344e"); box("nw", (0, PY + .2, 1.55), (6.4, .3, 3.1), wl); box("nt", (0, PY + .2, 3.16), (6.7, .5, .16), tr, bev=.03); box("nb", (0, PY + .2, .12), (6.6, .5, .24), tr, bev=.03); [box("np", (x, PY + .15, 1.55), (.24, .46, 3.1), tr, bev=.03) for x in (-3.2, 3.2)]
    pm = pic_mat("poster", poster()); G_["ps"] = []
    for x, z, k, rz in ((0, 1.72, 1.0, 0), (-1.95, 1.62, .78, 2), (2.0, 1.60, .78, -1.5)):
        o = pic_panel("ps", 1.5 * k, 2.13 * k, pm); o.location = (x, PY + .035, z); o.rotation_euler = (0, R(rz), 0); o.visible_shadow = False
    G_["fk"] = Folk(SPX + "/folk/w", ("walk",)); G_["tab"] = desk()


def desk():
    b = set(bpy.data.objects); wd, cl = M("#9a6a4c", shade="#5c3c54"), M("#b02a44", shade="#5a1838", blotch=.12, bscale=3); T_ = Vector((0, 0, 0)); box("tb", (0, .1, .86), (2.0, 1.0, .06), wd, bev=.01); box("tc", (0, .1, .62), (2.04, 1.04, .50), cl, bev=.02); G_["lm"] = pic_mat("list", sheet_png(0)); o = mesh("lst", [(-.30, -.33, .8925), (.30, -.33, .8925), (.30, .42, .8925), (-.30, .42, .8925)], [(0, 1, 2, 3)], G_["lm"]); uv = o.data.uv_layers.new(); [setattr(uv.data[i], "uv", c) for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; box("clip", (0, .06, .888), (.66, .82, .006), M("#6a4a3e", shade="#44304a"))
    return [o for o in bpy.data.objects if o not in b]


def folk(seed, n, y0, y1, skip):
    import p2_rex
    p2_rex.G_["fk"] = G_["fk"]; p2_rex.crowd(seed, n, y0, y1, skip); G_["step"] = p2_rex.step


def on(names, desk_=False):
    [setattr(o, "hide_render", not desk_) for o in G_["tab"]]
    [setattr(o, "hide_render", desk_) for o in COL.objects if o.name.split(".")[0] in ("nw", "nt", "nb", "np", "ps")]; wipe("pen"); show(*names)


def s0():
    on([hero]); folk(4, 26, -14, 2.0, lambda x, y: abs(x) < 2.6 or y > -1)


def see(q):
    t = q.t; W_ = G_["step"](q.f); stand_pose(hero, 1, (.55, 1.55, 0), 180 + 4, headw=1.0, kind="wait", br=math.sin(t * 2.2), hp=-6); return dict(cam=((-.95 + .3 * q.d, -1.35 + .35 * q.d, 1.52), (.22, PY, 1.72), 1.5, 29), nums=[(top(hero), "0", 10000)], pop=1)


def s1():
    on([hero]); folk(4, 6, -14, -6, lambda x, y: abs(x) < 3)


def read(q):
    """slowly down the poster to the last line"""
    e = ss(q.d, .30, .72); G_["step"](q.f); hide(hero); return dict(cam=((.10 - .06 * q.d, PY - 2.15 + .45 * e, PZ + .16 - .72 * e), (0, PY, PZ + .30 - 1.02 * e), 3 - 3 * e, 38 + 6 * e), nums=[], ink=.6)


def s2():
    on([hero], True); folk(8, 30, 3, 40, lambda x, y: abs(x) < 1.4 and y < 6)


def bend(t):
    """bent over the desk, the pen in his right hand; the sheet lies turned to him (he stands on its lower side, -y)"""
    k = min(1, max(0, (t - 44.78) / 1.0)); u, v = zero_pt(k); tip = Vector((-.30 + .60 * u, -.33 + .75 * v, .893 + (.018 if .5 < k < .55 or k >= 1 else 0))); d = {"upperleg01__L": (-10, 0, -4), "lowerleg01__L": (12, 0, 0), "upperleg01__R": (-2, 0, 6), "spine05": (16, 0, 0), "spine03": (20, 0, 0), "spine01": (8, 0, 0), "head": (12, 0, 0)}
    P.fist(d, "R", .62); pose(hero, (-.02, -.80, 0), 180, d, None, headw=1.0); f, s = P.fwd(180), P.side_r(180); ax = Vector((.35, -.52, .80)).normalized(); wr = tip + Vector((.075, -.135, .075)); L_ = P.bone_w(hero, "upperarm01.L"); arms(hero, 180, (wr, P.bone_w(hero, "upperarm01.R") + s * .7 - up * .5, tip + Vector((-.01, .0, .03)) - wr, Vector((-.75, .3, .45))), (Vector((-.42, -.22, .95)), L_ - s * .6 - up * .4, f * .9 - s * -.2, s + f * .1)); wipe("pen"); q = ax.to_track_quat("Z", "Y").to_euler()
    for nm, a, b, r0, r1, c in (("pen1", 0, .018, .0015, .006, K.flat("pink", "#d8304e")), ("pen2", .018, .125, .0075, .0085, M("#d8304e", shade="#8c2848")), ("pen3", .125, .15, .0085, .006, M("#f3e8d4", shade="#a493a8"))):
        o = cyl(nm, tip + ax * (a + b) / 2, r0, b - a, c, n=14, r2=r1); o.rotation_euler = q; o.pass_index = 5
    next(n for n in G_["lm"].node_tree.nodes if n.type == "TEX_IMAGE").image = bpy.data.images.load(sheet_png(k), check_existing=True); return tip


def write(q):
    W_ = G_["step"](q.f); bend(q.t); face(hero, eyes="open", brows="calm", smile=0, look=(0, -.8)); return dict(cam=((.02 + .06 * q.d, -.17, 1.37 - .03 * q.d), (.02 + .06 * q.d, .055, .89), -3, 26), nums=[], ink=.85)


def stare(q):
    """he puts the pen down and looks up"""
    t = q.t; W_ = G_["step"](q.f); a = ss(t, 46.0, 46.35); stand_pose(hero, 0, (-.02, -.75, 0), 180, headw=1.0, kind="wait", br=1.2 * math.sin(t * 2.4), hp=16 - 20 * a); face(hero, eyes="closed" if t < 45.98 else "open", brows="down", smile=0, look=(0, -.4 + .4 * a)); wipe("pen"); h = P.bone_w(hero, "head")
    if q.n == 0 or "h" not in G_:
        G_["h"] = h.copy()
    h = G_["h"]; return dict(cam=(h + Vector((.52 - .1 * q.d, 1.62 - .32 * q.d, -.20)), h + Vector((-.04, 0, .06)), 2, 33), nums=W_ + [(top(hero), "0", 10000)], pop=1)


def s3():
    on([hero], True); folk(14, 34, -40, -3, lambda x, y: abs(x) < 1.2 and y > -6)


SHOTS = [(39.75, s0, see), (41.72, s1, read), (44.5, s2, write), (45.86, s3, stare)]; END = 47.05
