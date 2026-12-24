"""The great hall where twelve-year-olds get their number: stage, machine, board, balconies, and an audience of seated townspeople"""
from room_set import *
import room_set as RS
from people_face import face as pface
SZ = 1.0                                                                     # stage height
WOOD, WOOD2, RED, GOLD, CREAM, DARK = "#a2623c", "#7a4430", "#b23440", "#e6ae4e", "#e8d3b2", "#4a3148"
TIERS = ((50, "#b8b4c4", "#7d7896"), (500, "#7fd08a", "#4a8a6e"), (1000, "#6db4f0", "#3f6cb0"), (99999, "#ffcf5c", "#c98a34"))
NUMS = [12, 40, 27, 55, 80, 120, 150, 210, 300, 340, 420, 500, 640, 900, 1200, 2000, 35, 60, 180, 75]


def bake_uv(rig, name, swap=None, ratio=None):
    """a posed person as one light mesh around the feet, clothes textures kept"""
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); inv = Matrix.Rotation(-rig.rotation_euler.z, 4, "Z") @ Matrix.Translation(-rig.location); bm = bmesh.new(); MT = []; ids = []
    for k, o in enumerate(rig.children_recursive):
        if o.type != "MESH" or o.hide_render:
            continue
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); me.transform(inv @ o.matrix_world); src = [m for m in o.data.materials]
        if me.uv_layers:
            me.uv_layers[0].name = "uv"; [me.uv_layers.remove(u) for u in list(me.uv_layers)[1:]]
        else:
            me.uv_layers.new(name="uv")
        mi = np.zeros(len(me.polygons), int); me.polygons.foreach_get("material_index", mi); mp = []
        for m in src:
            m = (swap or {}).get(m.name, m)
            if m not in MT:
                MT.append(m)
            mp.append(MT.index(m))
        me.polygons.foreach_set("material_index", np.array(mp)[np.minimum(mi, len(mp) - 1)]); n0 = len(bm.verts); bm.from_mesh(me); ids += [(k * .137) % 1] * (len(bm.verts) - n0); bpy.data.meshes.remove(me)
    out = bpy.data.meshes.new(name); bm.to_mesh(out); bm.free(); at = out.attributes.new("oid", "FLOAT", "POINT"); at.data.foreach_set("value", ids)
    for a in [a.name for a in out.attributes if a.name.startswith(".") is False and a.domain == "POINT" and a.name not in ("position", "oid")]:
        out.attributes.remove(out.attributes[a])
    [out.materials.append(m) for m in MT]; out.polygons.foreach_set("use_smooth", [True] * len(out.polygons))
    if ratio:
        t = bpy.data.objects.new("t", out); COL.objects.link(t); m = t.modifiers.new("d", "DECIMATE"); m.ratio = ratio; bpy.context.view_layer.update(); o2 = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(t); return o2
    return out


def sit(rig, kind, i=0, ph=0):
    """seated person; kinds: watch, lean (elbows on the knees), belly, clap, point, slap"""
    d = {"upperleg01__L": (-82, 0, -1), "upperleg01__R": (-82, 0, 1), "lowerleg01__L": (84, 0, 0), "lowerleg01__R": (80, 0, 0), "foot__L": (0, 0, 0), "foot__R": (4, 0, 0)}; b = {"watch": 3, "lean": 17, "belly": 9, "clap": 4, "point": 0, "slap": 13}[kind]; hd = {"watch": 0, "lean": -14, "belly": -30, "clap": -4, "point": -8, "slap": -30}[kind]
    b += 7 * ph; hd -= 9 * ph; d["spine03"] = (b, 0, (-4, 5, 0)[i % 3] + 2 * ph); d["spine05"] = (b * .4, 0, 0); d["head"] = (hd, 0, (6, -8, 3)[i % 3])
    for n in (2, 3, 4, 5):
        for s in "LR":
            d["finger%d-1__%s" % (n, s)] = (10 + 5 * n, 0, 0); d["finger%d-2__%s" % (n, s)] = (16 + 5 * n, 0, 0)
    if kind == "point":
        P.fist(d, "R"); [d.update({"finger2-%d__R" % q: (4, 0, 0)}) for q in (1, 2, 3)]
    for pb in rig.pose.bones:
        pb.matrix_basis = Matrix()
    P.place(rig, (0, 0, 0), 0); P.pose_rig(rig, d, {}); rig.pose.bones["head"].scale = (1.10,) * 3; rig.location.z += .56 - P.bone_w(rig, "upperleg01.L").z; bpy.context.view_layer.update()
    f, s = P.fwd(0), P.side_r(0); W_ = lambda n, sd: P.bone_w(rig, "%s.%s" % (n, sd)); T_ = {}; ch = (W_("upperarm01", "L") + W_("upperarm01", "R")) / 2
    for sd, q in (("R", 1), ("L", -1)):
        hp, kn, sh = W_("upperleg01", sd), W_("lowerleg01", sd), W_("upperarm01", sd); pole = sh + s * q * .55 - f * .15 - up * .5
        T_[sd] = (hp.lerp(kn, .72 if kind != "lean" else .95) + up * .10 + s * q * .055, pole)
        if kind == "clap":
            T_[sd] = (ch + f * .30 - up * (.10 + .03 * (i % 2)) + s * q * .045, pole)
        elif kind == "belly" and sd == "R":
            T_[sd] = (ch + f * .20 - up * .30, pole)
        elif kind == "point" and sd == "R":
            T_[sd] = (sh + f * .50 + up * (.06 + .09 * ph) - s * .04, pole)
        elif kind == "slap" and sd == "L":
            T_[sd] = (hp.lerp(kn, .9) + up * (.30 - .19 * ph), pole)
    F.hand_ik(rig, T_); bpy.context.view_layer.update()
    for sd, q in (("R", 1), ("L", -1)):
        if kind == "clap":
            S.aim_hand(rig, sd, (f * .5 + up * .85 - s * q * .12).normalized(), (f * -.8 + up * .4).normalized())
        elif kind == "point" and sd == "R":
            S.aim_hand(rig, sd, (f + up * .12).normalized(), (up - s * .3).normalized())
        elif kind == "belly" and sd == "R":
            S.aim_hand(rig, sd, (-s * q).normalized(), up)
        else:
            S.aim_hand(rig, sd, (f - up * .30 + s * q * .04).normalized(), (-s * q).normalized())
    bpy.context.view_layer.update()


def lathe(name, prof, c, mat, n=28, flute=0):
    """turned column / post: prof = [(radius, z)]"""
    vs = [((r + (flute * (i % 2) if 2 < j < len(prof) - 3 else 0)) * math.cos(2 * math.pi * i / n), (r + (flute * (i % 2) if 2 < j < len(prof) - 3 else 0)) * math.sin(2 * math.pi * i / n), z) for j, (r, z) in enumerate(prof) for i in range(n)]
    o = mesh(name, vs, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(prof) - 1) for i in range(n)], mat); o.location = c; return smooth(o) if not flute else o


def inst(src, name, loc, rz=0.0, sx=1.0):
    o = bpy.data.objects.new(name, src.data if hasattr(src, "data") else src); COL.objects.link(o); o.location = loc; o.rotation_euler = (0, 0, R(rz)); o.scale = (sx, 1, 1); return o


def architecture():
    wd, wd2, red, gold, cream = K.paint("h_wood", WOOD, "#6a3a44", at=.3, blotch=.16, bscale=2), K.paint("h_wood2", WOOD2, "#4c2a3e", at=.3, blotch=.14, bscale=2), K.paint("h_red", RED, "#6c1f40", at=.28, blotch=.12, bscale=3), K.paint("h_gold", GOLD, "#a8683e", at=.3, hi="#fff0b0", hi_at=.86), K.paint("h_cream", CREAM, "#a4849a", at=.28, blotch=.14, bscale=1.5)
    # stage: planks, a panelled front with gold mouldings, footlights
    for i in range(46):
        x = -9.2 + i * .4; box("plank", (x + .2, 3.2, SZ - .04), (.392, 9.0, .08), M(("#b8744a", "#ae6a42", "#c07c50", "#a8643e")[(i * 7) % 4], shade="#6c3c4a", blotch=.18, bscale=2), bev=.004)
    box("front", (0, -1.22, SZ / 2 - .05), (18.4, .16, SZ - .1), wd2); box("lip", (0, -1.30, SZ - .05), (18.4, .22, .11), gold, bev=.02); box("lip2", (0, -1.32, .08), (18.4, .14, .16), wd, bev=.02)
    for i in range(12):
        x = -8.25 + i * 1.5; box("pan", (x, -1.33, .52), (1.18, .06, .56), wd, bev=.03); o = lathe("ros", [(.0, 0), (.10, .01), (.13, .03), (.10, .05), (.05, .05), (.0, .08)], (x, -1.36, .52), gold); o.rotation_euler = (R(90), 0, 0)
    for i in range(15):
        x = -6.3 + i * .9; o = cyl("foot", (x, -1.02, SZ + .05), .07, .10, gold, n=16); b = lathe("footb", [(.0, 0), (.05, .02), (.055, .06), (.03, .10), (.0, .11)], (x, -1.02, SZ + .08), K.flat("h_bulb", "#fff0c0")); b["noink"] = 1; LAMPS.append(Vector((x, -1.02, SZ + .14)))
    # proscenium: fluted columns, arch beam with coffers, heavy curtains in real pleats
    for sg in (-1, 1):
        for x, y in ((6.1, -.5), (7.0, -.5)):
            lathe("pcol", [(.44, 0), (.44, .16), (.36, .24), (.30, .34), (.30, 3.4), (.27, 6.4), (.30, 6.5), (.40, 6.7), (.46, 6.8), (.46, 7.0)], (sg * x, y, SZ - .02), cream, 32, .022); lathe("pring", [(.34, 0), (.37, .05), (.34, .10)], (sg * x, y, SZ + .5), gold); lathe("pring", [(.33, 0), (.36, .05), (.33, .10)], (sg * x, y, SZ + 6.2), gold)
        def cur(u, v, sg=sg):
            pin = 1 - .42 * math.exp(-((v - .34) / .16) ** 2); q = u * 1.9 * pin; return (sg * (5.75 - q), .55 + .10 * math.sin(u * 2 * math.pi * 7) * (.6 + .4 * (1 - v)), SZ + .02 + v * 6.6)
        sheet("drape", cur, 140, 40, red); o = tube("tie", [(sg * (5.75 - 1.9 * .58 * k / 10), .40 - .06 * math.sin(math.pi * k / 10), SZ + 2.26 - .10 * math.sin(math.pi * k / 10)) for k in range(11)], .045, gold)
        lathe("tassel", [(.0, 0), (.09, .02), (.075, .26), (.05, .30), (.07, .36), (.0, .42)], (sg * 5.70, .36, SZ + 1.74), gold)
    for sg in (-1, 1):                                                       # the wall the stage opening is cut into
        noshadow(mesh("pwall", [(sg * 5.7, -.1, 0), (sg * 12, -.1, 0), (sg * 12, -.1, 11), (sg * 5.7, -.1, 11)], [(0, 1, 2, 3)], K.paint("h_wall", "#c08a72", "#6e4468", at=.25, blotch=.2, bscale=1.2))); box("pdado", (sg * 9.6, -.18, .8), (4.2, .12, 1.6), wd); box("prail", (sg * 9.6, -.22, 1.64), (4.2, .2, .12), gold, bev=.03)
        for a, b in ((8.0, 3.0), (8.0, 7.6)):
            box("pmol", (sg * 9.3, -.16, a if a < 1 else b), (2.8, .08, .10), gold, bev=.03)
        for x in (7.95, 10.65):
            box("pmol", (sg * x, -.16, 5.3), (.10, .08, 4.7), gold, bev=.03)
    noshadow(mesh("pwall", [(-12, -.1, 8.6), (12, -.1, 8.6), (12, -.1, 11), (-12, -.1, 11)], [(0, 1, 2, 3)], bpy.data.materials["h_wall"]))
    for sg in (-1, 1):
        noshadow(mesh("wing", [(sg * 5.72, -.1, SZ), (sg * 5.72, 7.5, SZ), (sg * 5.72, 7.5, 9.4), (sg * 5.72, -.1, 9.4)], [(0, 1, 2, 3)], K.paint("h_wing", "#5a2a44", "#3c1c3a", at=.3)))
    box("beam", (0, -.5, 8.35), (18, 1.0, .75), cream); box("beam2", (0, -.5, 7.93), (18, 1.16, .12), gold, bev=.03); box("beam3", (0, -.5, 8.76), (18, 1.2, .14), gold, bev=.03)
    for i in range(23):
        box("dent", (-6.6 + i * .6, -1.04, 8.35), (.34, .10, .36), wd, bev=.03)
    def val(u, v):                                                           # scalloped valance
        x = (u - .5) * 11.6; k = abs(math.sin(u * 5 * math.pi)); return (x, .28 + .07 * math.sin(u * 2 * math.pi * 34) * (1.1 - v), 7.95 - (1 - v) * (.55 + .85 * k))
    sheet("valance", val, 260, 14, red); tube("fringe", [Vector(val(i / 200, 0)) + Vector((0, -.05, 0)) for i in range(201)], .04, gold)
    def back(u, v):
        x = (u - .5) * 13.0; return (x, 7.3 + .13 * math.sin(u * 2 * math.pi * 26), SZ + v * 8.4)
    sheet("back", back, 300, 6, K.paint("h_back", "#8c2c48", "#521a40", at=.3, blotch=.1, bscale=2))
    # the hall: side walls with arches and sconces, two balconies, coffered ceiling
    for sg in (-1, 1):
        X = 11.6; mesh("wall", [(sg * X, -20, 0), (sg * X, 8, 0), (sg * X, 8, 11), (sg * X, -20, 11)], [(0, 1, 2, 3)], K.paint("h_wall", "#c08a72", "#6e4468", at=.25, blotch=.2, bscale=1.2)); box("dado", (sg * (X - .06), -6, .8), (.12, 28, 1.6), wd); box("rail", (sg * (X - .10), -6, 1.64), (.2, 28, .12), gold, bev=.03); box("corn", (sg * (X - .2), -6, 10.4), (.5, 28, .4), cream, bev=.08); box("corn2", (sg * (X - .3), -6, 10.12), (.4, 28, .10), gold, bev=.03)
        for i in range(7):
            y = -18.2 + i * 3.3; lathe("wcol", [(.36, 0), (.36, .3), (.28, .4), (.26, .5), (.26, 5), (.23, 9.2), (.26, 9.3), (.36, 9.7), (.38, 9.9)], (sg * (X - .25), y, 0), cream, 28, .018)
            ys = y + 1.65; n = 18; arc = [(ys - .95, 5.6)] + [(ys - .95 * math.cos(math.pi * k / n), 8.0 + .95 * math.sin(math.pi * k / n)) for k in range(n + 1)] + [(ys + .95, 5.6)]; tube("arch", [(sg * (X - .08), a, b) for a, b in arc], .09, gold); mesh("glass", [(sg * (X - .03), a, b) for a, b in arc], [tuple(range(len(arc)))], K.flat("h_win", "#ffd9a0"), ink=False)
            for k in (-.32, .32):
                box("mull", (sg * (X - .06), ys + k, 7.1), (.05, .05, 3.4), wd2)
            for z in (6.3, 7.2, 8.0):
                box("mull", (sg * (X - .06), ys, z), (.05, 1.9, .05), wd2)
            box("arm", (sg * (X - .50), y, 2.65), (.4, .05, .05), gold); lathe("scon", [(.02, 0), (.10, .05), (.13, .22), (.10, .34)], (sg * (X - .72), y, 2.62), K.flat("h_glow", "#ffe2a0")); LAMPS.append(Vector((sg * (X - .72), y, 2.85)))
        box("balc", (sg * 10.2, -8.6, 4.15), (2.8, 16.6, .26), wd2, bev=.03); balcony([(sg * 8.8, -16.9 + .5 * k) for k in range(34)], 4.28, wd, gold, cream)
    mesh("floor", [(-12, -20, 0), (12, -20, 0), (12, -1.2, 0), (-12, -1.2, 0)], [(0, 1, 2, 3)], K.paint("h_floor", "#8c3a44", "#54223e", at=.25, blotch=.2, bscale=2)); mesh("rearw", [(-12, -19.6, 0), (12, -19.6, 0), (12, -19.6, 11), (-12, -19.6, 11)], [(0, 1, 2, 3)], bpy.data.materials["h_wall"]); box("rearb", (0, -17.6, 4.15), (17.8, 4.0, .26), wd2, bev=.03); balcony([(-8.6 + .5 * k, -15.55) for k in range(35)], 4.28, wd, gold, cream)
    cl_ = bpy.data.materials["h_cream"]
    for x in (-9, -5.4, -1.8, 1.8, 5.4, 9):
        lathe("rcol", [(.36, 0), (.36, .3), (.28, .4), (.26, .5), (.26, 5), (.23, 9.2), (.26, 9.3), (.36, 9.7), (.38, 9.9)], (x, -19.35, 0), cl_, 28, .018)
    for x in (-7.2, -3.6, 0, 3.6, 7.2):
        n = 18; arc = [(x - .95, 5.6)] + [(x - .95 * math.cos(math.pi * k / n), 8.0 + .95 * math.sin(math.pi * k / n)) for k in range(n + 1)] + [(x + .95, 5.6)]; tube("arch", [(a, -19.52, b) for a, b in arc], .09, gold); mesh("glass", [(a, -19.57, b) for a, b in arc], [tuple(range(len(arc)))], bpy.data.materials["h_win"], ink=False)
        for k in (-.32, .32):
            box("mull", (x + k, -19.54, 7.1), (.05, .05, 3.4), wd2)
        for z in (6.3, 7.2, 8.0):
            box("mull", (x, -19.54, z), (1.9, .05, .05), wd2)
    box("corn", (0, -19.4, 10.4), (24, .5, .4), cl_, bev=.08)
    for sg in (-1, 1):
        box("rdoor", (sg * 3.2, -19.5, 1.5), (2.0, .12, 3.0), wd, bev=.03); box("rframe", (sg * 3.2, -19.52, 1.6), (2.4, .10, 3.3), gold, bev=.03)
    noshadow(mesh("ceil", [(-12, -20, 11), (12, -20, 11), (12, 8, 11), (-12, 8, 11)], [(0, 1, 2, 3)], K.paint("h_ceil", "#b08078", "#6a4468", at=.2, blotch=.2, bscale=1)))
    for i in range(7):
        noshadow(box("cb", (0, -18 + i * 3.3, 10.82), (24, .32, .34), wd))
    for i in range(9):
        noshadow(box("cb", (-10.4 + i * 2.6, -6, 10.84), (.28, 28, .28), wd))
    for y in (-10.5, -4.5):                                                  # chandeliers
        tube("chain", [(0, y, 10.9), (0, y, 9.4)], .035, gold)
        for r, z, n in ((1.25, 8.5, 16), (.75, 9.05, 10)):
            noshadow(tube("ring", [(r * math.cos(2 * math.pi * k / 48), y + r * math.sin(2 * math.pi * k / 48), z) for k in range(48)], .05, gold, True))
            for k in range(n):
                a = 2 * math.pi * k / n; p = (r * math.cos(a), y + r * math.sin(a), z + .04); o = noshadow(lathe("cand", [(.045, 0), (.045, .14), (.075, .20), (.05, .32), (0, .40)], p, K.flat("h_glow", "#ffe2a0"), 12)); LAMPS.append(Vector(p) + up * .25)
            for k in range(4):
                a = math.pi / 2 * k; noshadow(tube("wire", [(0, y, 9.5), (r * math.cos(a), y + r * math.sin(a), z)], .015, gold))


    for o in COL.objects:                                                    # nothing above the stage may cut hard teeth into the curtain
        if o.name.split(".")[0] in ("beam", "beam2", "beam3", "dent", "valance", "fringe", "back", "drape"):
            noshadow(o)


def balcony(pts, z, wd, gold, cream):
    """a curved-looking parapet: panels, turned balusters, a padded rail"""
    a, b = Vector((*pts[0], 0)), Vector((*pts[-1], 0)); d = (b - a); L_ = d.length; ang = math.atan2(d.y, d.x); c = (a + b) / 2; box("bal0", (c.x, c.y, z + .06), (L_, .22, .14), gold, (0, 0, ang), .03); box("bal1", (c.x, c.y, z + .88), (L_, .24, .12), M("#9a3044", shade="#5c1c40"), (0, 0, ang), .04); src = lathe("balu", [(.07, 0), (.045, .05), (.085, .20), (.09, .30), (.04, .46), (.035, .56), (.07, .64), (.07, .70)], (*pts[0], z + .12), cream, 12)
    for p in pts[1:]:
        inst(src, "balu", (*p, z + .12))


def board_png(txt, col="#ff5548"):
    """the big indicator: warm bulbs on a dark plate"""
    p = os.path.join(TMPD, "board2_%s_%s.png" % (txt, col[1:]))
    if not os.path.exists(p):
        W_, H_ = 1280, 640; im = Image.new("RGB", (W_, H_), "#2a1c38"); d = ImageDraw.Draw(im); m = Image.new("L", (W_, H_), 0); ImageDraw.Draw(m).text((W_ / 2, H_ / 2), txt, font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 560 if len(txt) < 3 else 400), fill=255, anchor="mm"); m = np.asarray(m.filter(ImageFilter.BoxBlur(11))); c = tuple(int(col[i:i + 2], 16) for i in (1, 3, 5)); st = 26; el = lambda x, y, a, b: (abs(x - W_ / 2) / a) ** 2.5 + (abs(y - H_ / 2) / b) ** 2.5
        for y in range(H_ // 2 - 11 * st, H_ - 10, st):
            for x in range(W_ // 2 - 23 * st, W_ - 10, st):
                on_ = (el(x, y, 150, 240) < 1 < el(x, y, 74, 164)) if txt == "0" else m[y, x] > 128; r = 11 if on_ else 8; d.ellipse([x - r, y - r, x + r, y + r], fill=c if on_ else (66, 46, 78))
                if on_:
                    d.ellipse([x - 5, y - 6, x + 2, y + 1], fill=(255, 232, 200))
        im.save(p)
    return p


def machine():
    """what measures people: the board with its frame, and brass apparatus on both sides"""
    gold, wd, dk = bpy.data.materials["h_gold"], bpy.data.materials["h_wood2"], M("#54486a", shade="#33284a", blotch=.14); box("bframe", (0, 6.75, 5.35), (5.7, .34, 3.1), wd, bev=.08); 
    for x, z, w, h in ((0, 6.93, 5.9, .16), (0, 3.77, 5.9, .16), (-2.88, 5.35, .16, 3.3), (2.88, 5.35, .16, 3.3)):
        box("btrim", (x, 6.60, z), (w, .20, h), gold, bev=.05)
    o = panel("board", 5.4, 2.7); o.location = (0, 6.56, 5.35)
    for sg in (-1, 1):
        for x, h, r in ((3.7, 3.4, .42), (4.6, 2.5, .34)):
            lathe("tank", [(r * 1.2, 0), (r * 1.2, .2), (r, .28), (r, h), (r * .8, h + .25), (r * .3, h + .42), (0, h + .46)], (sg * x, 6.2, SZ), M("#c0814c", shade="#7a4550", hi="#f4c888", hi_at=.86, blotch=.12)); [lathe("hoop", [(r + .01, 0), (r + .045, .05), (r + .01, .10)], (sg * x, 6.2, SZ + z), gold) for z in (.7, h * .55, h - .3)]
            g = cyl("dial", (sg * x, 6.2 - r - .03, SZ + h * .72), .20, .08, gold, (R(90), 0, 0), 28); q = cyl("dialf", (sg * x, 6.2 - r - .08, SZ + h * .72), .165, .02, K.flat("h_dial", "#f8ecd0"), (R(90), 0, 0), 28); box("needle", (sg * x + .04, 6.2 - r - .10, SZ + h * .72 + .05), (.02, .01, .14), M("#a02838"), (0, R(38 * sg), 0))
        tube("pipe", [(sg * 3.7, 6.2, SZ + 3.8), (sg * 3.7, 6.2, 5.6), (sg * 3.5, 6.3, 5.9), (sg * 2.9, 6.6, 5.9)], .07, gold); tube("pipe", [(sg * 4.6, 6.2, SZ + 2.9), (sg * 4.6, 6.2, 5.0), (sg * 4.4, 6.3, 5.3), (sg * 2.9, 6.6, 5.3)], .055, gold)
    # the small pulpit where the hand goes
    z = SZ + PZ; lathe("pedb", [(.40, 0), (.40, PZ - .02), (.38, PZ), (0, PZ)], (PED.x, PED.y, SZ), gold, 36); lathe("ped", [(.30, 0), (.30, .06), (.24, .10), (.13, .18), (.11, .34), (.13, .50), (.10, .56), (.14, .60)], (PED.x, PED.y, z), wd, 28); lathe("pedr", [(.135, 0), (.16, .03), (.135, .06)], (PED.x, PED.y, z + .30), gold); box("cons", (PED.x, PED.y, z + .655), (.46, .40, .13), wd, bev=.03); box("cont", (PED.x, PED.y, z + .725), (.49, .43, .03), gold, bev=.012)
    d = cyl("gd", (PED.x + .13, PED.y - .205, z + .655), .05, .02, gold, (R(90), 0, 0), 24); cyl("gdf", (PED.x + .13, PED.y - .217, z + .655), .040, .006, K.flat("h_dial", "#f8ecd0"), (R(90), 0, 0), 24)
    for k in range(7):
        t = R(-60 + 40 * k + 30); box("tick", (PED.x + .13 + .031 * math.cos(t), PED.y - .221, z + .655 + .031 * math.sin(t)), (.010, .003, .004), M("#3a2a48"), (0, -t, 0))
    box("ndl", (PED.x + .122, PED.y - .223, z + .665), (.004, .003, .040), M("#a02838"), (0, R(-28), 0)); cyl("plug", (PED.x - .10, PED.y - .10, z + .745), .018, .03, gold, n=20)
    ball = lambda r_, n=9: [(r_ * math.sin(math.pi * k / n), r_ - r_ * math.cos(math.pi * k / n)) for k in range(n + 1)]
    for k in range(3):                                                       # three signal lamps in brass sockets
        x, y = PED.x + .07 + .055 * k, PED.y + .15; lathe("tbs", [(.024, 0), (.024, .015), (.019, .02), (.019, .035)], (x, y, z + .74), gold, 20); smooth(lathe("tb", ball(.021), (x, y, z + .768), K.paint("h_lamp%d" % k, ("#ff6a4a", "#ffb84a", "#7fd08a")[k], ("#b8344a", "#c8703a", "#3f8a70")[k], hi="#fff4d8", hi_at=.8), 20))
    LV = bpy.data.objects.new("lever", None); COL.objects.link(LV); LV.location = (PED.x + .17, PED.y - .02, z + .74); o = tube("lev", [(0, 0, 0), (.02, 0, .16)], .009, gold); o.parent = LV; o = smooth(lathe("levk", ball(.026), (.02, 0, .145), M("#c83a44", shade="#7a2040"), 22)); o.parent = LV


PED = Vector((.33, 2.68, 0)); PZ = .08; LAMPS = []


from PIL import ImageFilter


def cuff(rig, sd, opening, u=.86):
    """the bracelet: two hinged half rings, a small display on the upper one, a cable to the pulpit"""
    a, b = P.bone_w(rig, "lowerarm01." + sd), P.bone_w(rig, "lowerarm02." + sd, True); z = (b - a).normalized(); y = (up - z * z.dot(up)).normalized(); x = y.cross(z); E_ = bpy.data.objects.new("cuff", None); COL.objects.link(E_); E_.matrix_world = Matrix.Translation(a.lerp(b, u)) @ Matrix((x, y, z)).transposed().to_4x4(); m1, m2 = K.paint("cf1", "#e8e2ea", "#9c8cb4", at=.3), K.paint("cf2", "#3c3f66", "#25223f", at=.3)
    r0, r1, h = .036, .046, .046; n = 16
    for k, s_ in enumerate((1, -1)):
        piv = bpy.data.objects.new("piv", None); COL.objects.link(piv); piv.parent = E_; piv.location = (-(r0 + r1) / 2, 0, 0); piv.rotation_euler = (0, 0, R(opening * (1 if k == 0 else -.45))); vs = [((r0 if q in (0, 3) else r1) * math.cos(math.pi * i / n) + (r0 + r1) / 2, s_ * (r0 if q in (0, 3) else r1) * math.sin(math.pi * i / n), (-h if q < 2 else h) / 2) for i in range(n + 1) for q in range(4)]
        o = mesh("half", vs, [(i * 4 + q, i * 4 + (q + 1) % 4, (i + 1) * 4 + (q + 1) % 4, (i + 1) * 4 + q) for i in range(n) for q in range(4)] + [(0, 1, 2, 3), (n * 4 + 3, n * 4 + 2, n * 4 + 1, n * 4)], m1); bv = o.modifiers.new("b", "BEVEL"); bv.width = .004; bv.segments = 2; o.parent = piv; o.pass_index = 5
        if k == 0:
            c = box("case", ((r0 + r1) / 2, r1 + .006, 0), (.054, .020, .062), m2, bev=.006); c.parent = piv; c.pass_index = 5; l = panel("cuff_lcd", .050, .037); l.parent = piv; l.location = ((r0 + r1) / 2, r1 + .0172, 0); l.rotation_euler = (R(180), 0, 0); l.pass_index = 5
    q = cyl("hinge", (-(r0 + r1) / 2 - .004, 0, 0), .008, .052, bpy.data.materials["h_gold"], n=14); q.parent = E_; q.pass_index = 5; bpy.context.view_layer.update(); p = E_.matrix_world @ Vector((-.062, -.01, 0)); t = Vector((PED.x - .10, PED.y - .10, SZ + PZ + .74)); tube("cable", [p.lerp(t, k / 14) - up * .05 * math.sin(math.pi * k / 14) + Vector((-.05 * math.sin(math.pi * k / 14), 0, 0)) for k in range(15)], .008, m2); return E_


def numeral(txt, size, loc, col=None):
    key = "nm_%s_%.2f_%s" % (txt, size, col); cu = bpy.data.curves.get(key)
    if not cu:
        cu = bpy.data.curves.new(key, "FONT"); cu.body = txt; cu.font = bpy.data.fonts.load("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", check_existing=True); cu.size = size; cu.extrude = size * .07; cu.bevel_depth = size * .018; cu.align_x = "CENTER"; cu.align_y = "CENTER"; v = int(txt.replace(",", "")); a, b = ("#ff6a58", "#e04a4c") if col else next((c, d) for t, c, d in TIERS if v < t or t == 99999); mt = bpy.data.materials.get("num" + a) or K.paint("num" + a, a, b); cu.materials.append(mt)
    o = bpy.data.objects.new("numeral", cu); COL.objects.link(o); noshadow(o); o.location = loc; o.pass_index = 5; NUM.append(o); return o


NUM = []


def audience(laugh, near=3, skip=()):
    """rows on an arc round the stage; the first rows are full models, the rest light ones"""
    rn = random.Random(5); kinds = ("belly", "slap", "point", "lean", "clap") if laugh else ("watch", "lean", "watch"); TP = []; ex = [("happy", "laugh", "up"), ("open", "laugh", "up"), ("half", "laugh", "calm")] if laugh else [("open", "flat", "calm"), ("open", "flat", "up"), ("open", "smirk", "calm")]
    for i in range(1, 8):
        rig = bpy.data.objects["CT%d" % i]; sp = eval(rig["spec"]); L_ = []
        for k in range(3 if laugh else 2):
            kd = kinds[(i + k * 2) % len(kinds)]; kd = "belly" if kd == "clap" else kd; e, mo, br = ex[(i + k) % 3]; f0 = bpy.data.materials["ct%d_face" % i]; f1 = f0.copy(); next(n for n in f1.node_tree.nodes if n.type == "TEX_IMAGE").image = bpy.data.images.load(pface(TMPD, sp, eyes=e, mouth=mo, brows=br, look=((-.4, 0), (.3, 0), (0, 0))[k % 3]), check_existing=True); V_ = []
            for ph in ((0, 1) if laugh else (0,)):
                sit(rig, kd, i + k, ph); full = bake_uv(rig, "s%d%d%d" % (i, k, ph), {f0.name: f1}); t = bpy.data.objects.new("t", full); COL.objects.link(t); m = t.modifiers.new("d", "DECIMATE"); m.ratio = .16; bpy.context.view_layer.update(); lo = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(t); V_.append((full, lo, tuple(max(full.vertices, key=lambda v: v.co.z).co)))
            L_.append(V_)
        TP.append(L_); hide(rig)
    print("TEMPL", [len(t[0][0][0].vertices) for t in TP], [len(t[0][0][1].vertices) for t in TP], flush=True)
    red, wd = bpy.data.materials["h_red"], bpy.data.materials["h_wood2"]; a = cushion("sb", (0, 0, 0), (.50, .13, .62), red, n=14); a.rotation_euler = (R(8), 0, 0); b = cushion("ss", (0, 0, 0), (.50, .46, .14), red, n=14); w1 = box("sa", (0, 0, 0), (.05, .42, .06), wd, bev=.015); w2 = box("sf", (0, 0, 0), (.05, .36, .60), wd); a.hide_render = b.hide_render = w1.hide_render = w2.hide_render = True; SEAT = []

    def seat(p, rz, person, near_):
        c, s_ = math.cos(R(rz)), math.sin(R(rz)); w = lambda x, y, z: Vector((p.x + c * x - s_ * y, p.y + s_ * x + c * y, p.z + z)); q = inst(a, "sb", w(0, .27, .78), rz); q.rotation_euler = (R(-8), 0, R(rz)); inst(b, "ss", w(0, .02, .42), rz); inst(w1, "sa", w(.29, 0, .64), rz); inst(w2, "sf", w(.29, 0, .31), rz)
        if person:
            t = TP[rn.randrange(7)] if not laugh else TP[(seat.k * 3 + seat.k // 7) % 7]; seat.k += 1; v = t[rn.randrange(len(t))]; o = inst(v[0][0 if near_ else 1], "aud", p + Vector((0, 0, 0)), rz + rn.uniform(-9, 9), 1); s = rn.uniform(.95, 1.04); o.scale = (s,) * 3; o.pass_index = 5 if near_ else 0; o["row"] = seat.row; SEAT.append((o, [(q[0 if near_ else 1], Vector(q[2])) for q in v], rn.random(), o.location.copy(), o.rotation_euler.z)); return o
    seat.k = 0; seat.row = (-1, 0); C = Vector((0, 4, 0)); ROWS = 13
    for i in range(ROWS):
        r = 7.6 + i * .98; z = .15 * i; n = int(R(37) * r / .62); 
        if i:
            for sg in (-1, 1):
                pts = [C + Vector((sg * (.95 / r + R(41) * k / 20 if True else 0), 0, 0)) for k in range(21)]; ar = [.72 / r + (R(44) - .72 / r) * k / 24 for k in range(25)]; vs = [(C.x + sg * (r + dr) * math.sin(t), C.y - (r + dr) * math.cos(t), zz) for dr, zz in ((-.55, 0), (-.55, z), (.45, z)) for t in ar]; mesh("step", vs, [(q * 25 + k, q * 25 + k + 1, (q + 1) * 25 + k + 1, (q + 1) * 25 + k) for q in range(2) for k in range(24)], bpy.data.materials["h_floor"])
        for sg in (-1, 1):
            for k in range(n):
                t = sg * ((1.02 + k * .62) / r); p = C + Vector((r * math.sin(t), -r * math.cos(t), z))
                if abs(p.x) > 10.4:
                    continue
                seat.row = (i, sg * (k + 1)); seat(p, 180 + math.degrees(t), rn.random() < .97 and (i, sg * (k + 1)) not in skip, i < near)
        inst(box("carp", (0, 0, 0), (1.5, 1.0, .16), M("#c83c48", shade="#7a2448"), bev=.02) if i == 0 else bpy.data.objects["carp"], "carpet", (0, 4 - r, z - .07))
    seat.row = (-1, 0)
    for sg in (-1, 1):
        for y in range(18):
            for q in range(2):
                seat(Vector((sg * (9.5 + q * .95), -16.2 + y * .82, 4.28 + q * .25)), 180 - sg * 90 + sg * 25, True, False)
    for k in range(24):
        for q in range(3):
            seat(Vector((-7.6 + k * .66, -16.4 - q * .95, 4.28 + q * .28)), 180, True, False)
    print("SEATS", len(SEAT), flush=True); return SEAT


def build_hall(g):
    globals()["mia"] = g["mia"]; shot, noshadow, sc = g["shot"], g["noshadow"], g["sc"]; RS.noshadow = noshadow; globals()["noshadow"] = noshadow; ON = g["ONLY"] or ["hall_wide", "hall_crowd", "hall_scan", "hall_zero", "hall_laugh", "hall_mia"]; laugh = any(q in ON for q in ("hall_laugh", "hall_mia")); s_ = sun((.30, .72, -.62), 3.6); s_.data.angle = .02; architecture(); machine(); clerk = bpy.data.objects["CT0"]
    for i in range(1, 8):
        hide(bpy.data.objects["CT%d" % i], False)
    MROW, MK = 1, 1; SEAT = audience(laugh, 3 if laugh or "hall_wide" not in ON else 0, {(MROW, MK)}) if not (set(ON) <= {"hall_scan", "hall_zero", "hall_pose"}) else []; [hide(bpy.data.objects["CT%d" % i]) for i in range(1, 8)]
    csp = eval(clerk["spec"]); from mia_face import mia_png; LV = bpy.data.objects["lever"]; STATE = {}
    tex = lambda m, p: setattr(next(n for n in bpy.data.materials[m].node_tree.nodes if n.type == "TEX_IMAGE"), "image", bpy.data.images.load(p, check_existing=True)); swp = lambda q, a, b: min(1, max(0, (q - a) / (b - a)))

    def boy(walk=None, breath=0, hy=0, hp=0, hr=0, flinch=0, fing=0, **_):
        """walk = distance walked in metres (None: standing at the pulpit, arm in the cradle)"""
        f, s = P.fwd(4), P.side_r(4)
        if walk is not None:
            ph = walk / .62 * math.pi; S_, C_ = math.sin(ph), math.cos(ph); k = lambda q: max(0, math.sin(q)); d = {"upperleg01__L": (-3 - 25 * S_, 0, 3), "upperleg01__R": (-3 + 25 * S_, 0, -3), "lowerleg01__L": (6 + 46 * k(ph + 1.15 + math.pi * .0) * (C_ > -.2), 0, 0), "lowerleg01__R": (6 + 46 * k(ph + 1.15 + math.pi) * (C_ < .2), 0, 0), "foot__L": (4 - 10 * C_, 0, 0), "foot__R": (4 + 10 * C_, 0, 0), "spine05": (5, 5 * S_, 0), "spine03": (6, -7 * S_, 0), "head": (6 + hp, 3 * S_ + hy, hr)}
            for n in (2, 3, 4, 5):
                for q in "LR":
                    d["finger%d-1__%s" % (n, q)] = (22 + 4 * n, 0, 0); d["finger%d-2__%s" % (n, q)] = (28, 0, 0)
            pose(hero, (-2.75 + walk, 3.02, 0), 84, d, None, floor=SZ); f, s = P.fwd(84), P.side_r(84); T_ = {}
            for sd, q in (("R", 1), ("L", -1)):
                a = P.bone_w(hero, "upperarm01." + sd); sw = -S_ * q; T_[sd] = (a - up * (.47 - .05 * abs(sw)) + f * (.05 + .20 * sw) + s * q * .07, a + s * q * .4 - up * .4 - f * .7)
            F.hand_ik(hero, T_); bpy.context.view_layer.update(); [S.aim_hand(hero, sd, (-up + f * (.25 - .35 * S_ * q)).normalized(), (f - s * q * .3).normalized()) for sd, q in (("R", 1), ("L", -1))]; return
        d = {"upperleg01__L": (-13, 14, 3), "lowerleg01__L": (20, 0, 0), "foot__L": (-7, 0, 0), "upperleg01__R": (1, 0, -5), "lowerleg01__R": (1, 0, 0), "spine05": (3 + breath * .4 - flinch * 3, 0, -5), "spine03": (8 + breath - flinch * 6, 6, 4), "spine01": (6, 5, 3), "head": (5 + hp - flinch * 8, -10 + hy, 8 + hr)}
        for n in (2, 3, 4, 5):
            d["finger%d-1__L" % n] = (1 + n + fing * 22, 0, 0); d["finger%d-2__L" % n] = (3 + 2 * n + fing * 26, 0, 0); d["finger%d-1__R" % n] = (24 + 4 * n, 0, 0); d["finger%d-2__R" % n] = (30, 0, 0)
        pose(hero, (0, 3.02, 0), 4, d, None, floor=SZ); sh = P.bone_w(hero, "upperarm01.L"); w = Vector((PED.x - .115, PED.y - .06, SZ + PZ + .815)); shr = P.bone_w(hero, "upperarm01.R"); F.hand_ik(hero, {"L": (w, sh - s * .7 - up * .5 - f * .1), "R": (P.bone_w(hero, "upperleg01.R") + f * .135 + up * (.07 + .004 * breath) - s * .035, shr + s * .55 - up * .45 - f * .25)}); bpy.context.view_layer.update(); S.aim_hand(hero, "L", (f - up * .12).normalized(), (s + up * .5).normalized()); S.aim_hand(hero, "R", (-up * .75 - s * .6 + f * .1).normalized(), (up * .4 - s * .5 + f * .3).normalized())

    def man(lever=0, cbreath=0, chy=0, chp=0, chr_=0, **_):
        """lever 0..1: he pulls it towards himself"""
        LV.rotation_euler = (0, R(34 * lever), 0); bpy.context.view_layer.update(); kn = LV.matrix_world @ Vector((.02, 0, .17)); d = {"spine05": (13 - 2 * lever, 0, 0), "spine03": (10 + cbreath - 3 * lever, 0, 3 * lever), "upperleg01__L": (-2, 0, -2), "upperleg01__R": (4, 0, 2), "head": (chp, chy, chr_)}
        for n in (2, 3, 4, 5):
            for q in "LR":
                d["finger%d-1__%s" % (n, q)] = (22 + 5 * n, 0, 0); d["finger%d-2__%s" % (n, q)] = (28 + 4 * n, 0, 0)
        cy = -72; pose(clerk, (.96, 2.92, 0), cy, d, None, headw=1.10, floor=SZ, tilt=0); cf, cs = P.fwd(cy), P.side_r(cy); a, b = P.bone_w(clerk, "upperarm01.R"), P.bone_w(clerk, "upperarm01.L"); F.hand_ik(clerk, {"R": (kn + Vector((.035, -.03, -.075)), a + cs * .5 - up * .5 - cf * .2), "L": (Vector((PED.x + .20, PED.y - .19, SZ + PZ + .755)), b - cs * .5 - up * .5 - cf * .2)}); bpy.context.view_layer.update(); S.aim_hand(clerk, "R", (cf - up * .25).normalized(), (up - cs * .4).normalized()); S.aim_hand(clerk, "L", (cf - up * .1).normalized(), (up + cs * .6).normalized())

    r = 7.6 + MROW * .98; t = 1.02 / r; mp = Vector((r * math.sin(t), 4 - r * math.cos(t), .15 * MROW))

    def girl(gap=.034, hop=0, mhy=0, mhp=0, mhr=0, mbr=0, **_):
        """Mia up on her seat, the only one who claps; gap = distance of the palms from the middle"""
        d = {"spine03": (4 + mbr, 0, 0), "head": (mhp, mhy, mhr), "upperleg01__L": (-14 * (hop < 0), 0, 0), "upperleg01__R": (-14 * (hop < 0), 0, 0), "lowerleg01__L": (26 * (hop < 0), 0, 0), "lowerleg01__R": (26 * (hop < 0), 0, 0), "foot__L": (-12 * (hop < 0), 0, 0), "foot__R": (-12 * (hop < 0), 0, 0), **{"finger%d-%d__%s" % (n, j, q): (3, 0, 0) for n in (2, 3, 4, 5) for j in (1, 2, 3) for q in "LR"}}; my = 180 + math.degrees(t) - 6; pose(mia, (mp.x, mp.y, 0), my, d, None, headw=1.17, floor=mp.z + .47 + max(0, hop)); mf, ms = P.fwd(my), P.side_r(my); ch = (P.bone_w(mia, "upperarm01.L") + P.bone_w(mia, "upperarm01.R")) / 2
        F.hand_ik(mia, {q: (ch + mf * .21 - up * (.13 - .3 * (gap - .03)) + ms * k * (.021 + gap), P.bone_w(mia, "upperarm01." + q) + ms * k * .5 - up * .45) for q, k in (("R", 1), ("L", -1))}); bpy.context.view_layer.update(); [S.aim_hand(mia, q, (mf * .55 + up * .8 + ms * k * (gap - .034) * 5).normalized(), (-mf * .85 + up * .4).normalized()) for q, k in (("R", 1), ("L", -1))]

    def crowd(t=0, **_):
        """everybody moves on their own beat: laughing people shake between two drawings, watching ones only sway"""
        WHO.clear()
        for k, (o, V_, rnd, loc, rz) in enumerate(SEAT):
            q = 2 * math.pi * rnd; ph = 0
            if laugh:
                b = t * (3.3 + 1.1 * rnd) + rnd * 7; ph = int(b * 2) % 2 if math.sin(t * 1.9 + q) > -.75 else 0; o.location = loc + up * .012 * math.sin(b * 2 * math.pi); o.rotation_euler = (R(1.6 * math.sin(t * 2.6 + q)), R(2.2 * math.sin(t * 2.1 + 2 * q)), rz + R(3 * math.sin(t * 1.3 + q)))
            else:
                o.rotation_euler = (R(.9 * math.sin(t * 1.5 + q)), R(1.3 * math.sin(t * 1.1 + 2 * q)), rz + R(3.0 * math.sin(t * .8 + q)))
            me, top_ = V_[min(ph, len(V_) - 1)]
            if o.data is not me:
                o.data = me
        bpy.context.view_layer.update()
        for k, (o, V_, *_r) in enumerate(SEAT):                              # everybody has a number, only Mia has none yet
            if not o.hide_render:
                WHO.append((o.matrix_world @ next(h for m, h in V_ if m is o.data), "{:,}".format(NUMS[(k * 7 + k // 20 * 3) % len(NUMS)]), k))
        hq = P.bone_w(clerk, "head"); WHO.append((hq + up * STATE["ctop"], "300", 9999))
    WHO = []; zero = numeral("0", .40, (0, 0, 9), "red")

    def act(**kw):
        boy(**kw); man(**kw); girl(**kw); bpy.context.view_layer.update()
        if "ctop" not in STATE:                                              # things measured once, in the resting pose
            hq = P.bone_w(clerk, "head"); STATE["ctop"] = max((o.matrix_world @ Vector(c)).z for o in clerk.children_recursive if o.type == "MESH" and "hair" in o.name for c in o.bound_box) - hq.z; h0 = P.bone_w(hero, "head"); STATE["htop"] = max((part(hero, "kai_head").matrix_world @ Vector(v)).z for v in part(hero, "kai_head").bound_box) - h0.z
            a, b = P.bone_w(hero, "lowerarm01.L"), P.bone_w(hero, "lowerarm02.L", True); ax = (b - a).normalized(); sx = ax.cross(up).normalized(); uy = sx.cross(ax)
            for u in (.55, 1.12):                                            # the padded cradle
                c = a.lerp(b, u) + uy * .006; tube("crad", [c + sx * .043 * math.cos(t_) + uy * .043 * math.sin(t_) for t_ in [math.pi + math.pi * k / 20 for k in range(21)]], .009, bpy.data.materials["h_gold"]); q = c - uy * .05; tube("cradl", [(q.x, q.y, q.z), (q.x, q.y, SZ + PZ + .73)], .011, bpy.data.materials["h_gold"])
        crowd(**kw); hc = P.bone_w(hero, "head"); zero.location = (hc.x, hc.y, hc.z + STATE["htop"] + .19 + kw.get("num", 0))

    def view(name, p, t, roll, lens, light=(.30, .72, -.62), brd="0", opening=0, lcd="", num=1, cuffed=True, hf=None, cf=None, mf=None, glow=(), **k):
        """num = size of the number over his head, 0 hides it"""
        if name not in ON and not os.environ.get("HALL_ANIM"):
            return
        s_.rotation_euler = Vector(light).to_track_quat("-Z", "Y").to_euler(); screen_img("board", board_png(brd)); face(hero, **(hf or dict(eyes="open", brows="sad", smile=0, look=(0, 0)))); tex("ct0_face", pface(TMPD, csp, **(cf or {}))); tex("mia_face", mia_png(TMPD, **(mf or dict(mouth="laugh", brows="up", look=(0, .3))))); c = cuff(hero, "L", opening) if cuffed else None
        if c:
            screen_img("cuff_lcd", num_png(lcd, "#ff5a4a", 512, 380, "#1c1a34") if lcd else num_png("-", "#6a6890", 512, 380, "#1c1a34"))
        zero.hide_render = num < .02; zero.scale = (max(num, .02),) * 3; aim(p, t, roll, lens); C_ = sc.camera.location; zero.rotation_euler = (R(90), 0, math.atan2(C_.y - zero.location.y, C_.x - zero.location.x) + R(90)); bpy.context.view_layer.update()
        g["shot_"](name, grade="hall", cam=[list(v) for v in sc.camera.matrix_world], fx=sc.camera.data.lens / 36, glow=[[*prj(q), rad, col, a] for q, rad, col, a in glow], nums=[[*prj(p_ + up * .05), t_, *prj(p_ - up * .13)[:2], i_] for p_, t_, i_ in WHO], faces=[prj(p_) for p_ in (P.bone_w(hero, "head") + up * .1, P.bone_w(mia, "head") + up * .08)], **k)
        if c:
            for o in [q for q in COL.objects if q.name.split(".")[0] == "cable"] + list(c.children_recursive) + [c]:
                me = o.data; bpy.data.objects.remove(o, do_unlink=True)
                if me and me.users == 0:
                    (bpy.data.meshes if isinstance(me, bpy.types.Mesh) else bpy.data.curves).remove(me)
    g["shot_"] = g["shot"] if not os.environ.get("HALL_ANIM") else g["shot_any"]; act(); V = Vector; q = P.bone_w(mia, "head") + up * .02
    if os.environ.get("HALL_ANIM"):
        import hall_anim
        return hall_anim.run(g, dict(act=act, view=view, zero=zero, seat=SEAT, mia0=q, laugh=laugh))
    view("hall_wide", (-1.9, -14.6, 3.75), (.35, 3.0, 3.55), -1.5, 27, brd=" ", num=0, look="stage", ink=.42)
    view("hall_crowd", (1.05, 5.0, 2.95), (-.55, -8, 2.05), 1.5, 24, light=(-.28, -.80, -.52), num=0, look="crowd", spot=[.5, .55, .75], lift=.8)
    view("hall_pose", (-1.35, -.05, 2.05), (.42, 2.95, 2.10), 0, 33, lcd="0", hf=dict(eyes="open", brows="sad", smile=-.6, look=(.5, -.4)), look="stage")
    view("hall_scan", (-.34, 1.92, SZ + 1.26), (PED.x - .06, PED.y - .02, SZ + PZ + .84), -4, 46, opening=48, look="close")
    view("hall_zero", (-1.6, -1.6, 2.15), (.12, 4.2, 3.12), -1.5, 28, lcd="0", hf=dict(eyes="wide", brows="sad", smile=-.8, look=(.5, .5)), cf=dict(eyes="wide", mouth="o", brows="up", look=(-.4, -.4)), look="stage")
    view("hall_laugh", (.9, -1.2, 1.95), (-2.3, -5.9, 1.42), 2, 36, light=(-.35, -.78, -.52), look="crowd", spot=[.5, .55, .75], lift=.8)
    view("hall_mia", q + V((-1.0, 1.75, .10)), q + V((.03, 0, -.13)), -1.5, 40, light=(-.35, -.78, -.52), look="mia", spot=[.5, .5, .62], lift=.75)
