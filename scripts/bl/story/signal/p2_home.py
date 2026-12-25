"""Part 2, 26.0 - 30.0 s: Mia is twelve. A cake, one candle wish, and a nine over her head"""
from stage import *
import room_set as RS
from hall_set import lathe
from mia_face import mia_png
G_ = {}; C0 = Vector((-.02, -.62, 0))


def build(need):
    noshadow = lambda o: (setattr(o, "visible_shadow", False), o)[1]; g = dict(shot=None, noshadow=noshadow, mia=mia, hero=hero, sc=sc, hide=hide, CZ=[champ] * 6, ANIM=lambda api: G_.update(api)); g.update({k: v for k, v in globals().items() if k not in g}); RS.build_room(g); show(hero, mia); [setattr(o, "hide_render", True) for o in COL.objects if o.name.split(".")[0] in ("num", "ask")]
    for o in [o for o in bpy.data.objects if o.name.split(".")[0] in ("inf", "nib", "mk1", "mk2")]:
        bpy.data.objects.remove(o, do_unlink=True)
    cr, pk, ch = M("#fff0dc", shade="#c8a8b8"), M("#f08ca0", shade="#a8587c"), M("#8a5a44", shade="#54344a"); before = set(bpy.data.objects); lathe("plate", [(.0, 0), (.14, .0), (.165, .012), (.13, .014), (.0, .014)], (0, 0, 0), M("#e6eef4", shade="#a8a8c8")); lathe("cake", [(.0, .014), (.115, .014), (.118, .05), (.115, .085), (.0, .09)], (0, 0, 0), ch); lathe("icing", [(.123, .066), (.124, .092), (.10, .104), (.0, .106)], (0, 0, 0), pk)
    for i in range(10):
        a = i * .628; lathe("dab", [(.0, 0), (.016, .003), (.012, .016), (.0, .026)], (.098 * math.cos(a), .098 * math.sin(a), .102), cr, 12)
    G_["fl"] = []
    for i, x in enumerate((-.045, -.0, .045)):
        cyl("cndl", (x, .01 * (i % 2), .135), .0055, .066, (M("#79c0ff"), M("#ffd564"), M("#86e096"))[i], n=10); f = lathe("flame", [(.0, 0), (.0085, .010), (.006, .022), (.0, .036)], (x, .01 * (i % 2), .170), K.flat("flame", "#ffd878"), 12); f.visible_shadow = False; G_["fl"].append(f)
    e = bpy.data.objects.new("cakeE", None); COL.objects.link(e)
    for o in [o for o in bpy.data.objects if o not in before and o is not e]:
        o.parent = e; o.pass_index = 5
    G_["cake"] = e


def pair(q, hold=1.0, lean=0.0):
    """she holds the cake, he is down on one knee beside her"""
    t = q.t; b = math.sin(t * 2.5); k = 1.17; mia.scale = (k,) * 3; my = -8; d = {"upperleg01__L": (-3, 0, 2), "upperleg01__R": (3, 0, -2), "spine03": (3 + 1.2 * b + 9 * lean, 0, 0), "spine05": (3 * lean, 0, 0), "head": (6 + 8 * lean + (-14 * ss(t, 28.72, 28.95) if t > 28.7 else 0), 3 * b, 3), **{"finger%d-%d__%s" % (n, j, s): (14, 0, 0) for n in (2, 3, 4, 5) for j in (1, 2) for s in "LR"}}; pose(mia, tuple(C0 + Vector((-.20, 0, 0))), my, d, None, headw=1.10); f, s = P.fwd(my), P.side_r(my); c = (P.bone_w(mia, "upperarm01.L") + P.bone_w(mia, "upperarm01.R")) / 2 + f * .27 - up * .20; e = G_["cake"]; e.location = c; e.rotation_euler = (0, 0, R(my))
    arms(mia, my, *[(c - up * .028 + s * g * .135 - f * .02, P.bone_w(mia, "upperarm01." + sd) + s * g * .4 - up * .6, f * .8 - s * g * .45 + up * .1, s * g * .5 + up * .5 + f * .1) for sd, g in (("R", 1), ("L", -1))])
    hy = 20; d = {"upperleg01__L": (-88, 0, -10), "lowerleg01__L": (88, 0, 0), "upperleg01__R": (4, 0, 8), "lowerleg01__R": (92, 0, 0), "foot__R": (30, 0, 0), "spine05": (3, 0, 0), "spine03": (5 + b, 0, 0), "head": (4, 0, -5), **FC()}; pose(hero, tuple(C0 + Vector((.40, .30, 0))), hy, d, None, headw=1.0); S.ground(hero); bpy.context.view_layer.update(); hf, hs = P.fwd(hy), P.side_r(hy); S.turn(hero, "head", Matrix.Rotation(R(-34), 3, "Z")); kn = P.bone_w(hero, "lowerleg01.L"); u = P.bone_w(hero, "upperarm01.L"); ur = P.bone_w(hero, "upperarm01.R")
    arms(hero, hy, ((P.bone_w(mia, "upperarm01.L") + P.bone_w(mia, "upperarm01.R")) / 2 - f * .15 - up * .04, ur - hs * -.5 - up * .3 - hf * .2, -hs * .9 + hf * .3 - up * .2, up * .6 + hf * .6), (kn + up * .07 - hf * .04, u - hs * .5 - up * .4, hf * .8 - up * .5, hs)); return c


def FC():
    return {"finger%d-%d__%s" % (n, j, q): (12 + 3 * n, 0, 0) for n in (2, 3, 4, 5) for j in (1, 2) for q in "LR"}


def mface(**k):
    tex("mia_face", mia_png(TMPD, **k))


def view(q, cam, nums=(), **k):
    return dict(dict(cam=cam, grade="room", fill=.32, ink=1.0, nums=list(nums), sun=list(RS.SUN), win=[RS.XW, *RS.WY, *RS.WZ], glow=[], bulbs=list(G_.get("bulbs", []))), **k)


def wish(q):
    t = q.t; blow = ss(t, 27.15, 27.4) * (1 - ss(t, 27.85, 28.0)); c = pair(q, lean=blow); out = t > 27.55
    for i, o in enumerate(G_["fl"]):
        o.hide_render = out; fl = 1 + .22 * math.sin(t * 23 + i * 2); o.scale = (1, 1, fl * (1 - .5 * blow))
    mface(eyes="closed" if 26.75 < t < 27.95 else "happy" if t > 27.95 else "open", mouth="o" if blow > .4 else "laugh" if out else "smile", brows="up", look=(0, -.4)); face(hero, eyes="soft", brows="calm", smile=1.5, look=(-.6, 0)); m = (P.bone_w(mia, "head") * 1.3 + P.bone_w(hero, "head") * .7) / 2
    if "m" not in G_ or q.n == 0:
        G_["m"] = Vector((-.02, -.45, m.z))
    m = G_["m"]; return view(q, (m + Vector((-.35 + .12 * q.d, -1.85 + .16 * q.d, .06)), m + Vector((0, 0, .02)), 1.5, 30), [(top(hero), "0", 3)])


def nine(q):
    t = q.t; pair(q); [setattr(o, "hide_render", True) for o in G_["fl"]]; mface(eyes="closed" if q.n in (15, 16) else "open", mouth="o" if 28.75 < t < 29.35 else "smile", brows="up", look=(0, .7) if 28.8 < t < 29.4 else (.5, .1)); face(hero, eyes="soft" if t < 29.3 else "open", brows="calm" if t < 29.3 else "sad", smile=1.2 if t < 29.3 else .3, look=(-.5, .5)); h = P.bone_w(mia, "head")
    if "h" not in G_ or q.n == 0:
        G_["h"] = h.copy()
    h = G_["h"]; return view(q, (h + Vector((-.34 + .08 * q.d, -1.20 + .10 * q.d, .06)), h + Vector((.13, 0, .10)), -1.5, 35), [(top(hero), "0", 3), (top(mia), "9", 10000)], pop=pop(t, 28.82))


SHOTS = [(26.0, lambda: show(hero, mia), wish), (28.42, lambda: show(hero, mia), nine)]; END = 30.0
