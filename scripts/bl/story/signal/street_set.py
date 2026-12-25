"""The city where everybody wears a number: an avenue with a giant tower at its end, walking crowds, a carrier (40), a guard (500), a terrace (2,000) and three gates.
People face -y at yaw 0. Walkers step through a baked 16-drawing walk cycle, one drawing per film drawing, so feet never slide."""
from hall_set import *
import hall_set as HS
import room_set as RS
XF, NPH = 7.2, 16                                              # house fronts at x = +-XF; drawings and metres per walk cycle
SHOTS = ["st_wide", "st_wrist", "st_pop", "st_box", "st_guard", "st_tower", "st_gate"]
SIGNLIST = ["BAKERY", "300+ ONLY", "SCANNERS", "FLOWERS", "NO ZEROS", "BANK 500+", "CAFE"]
PAL = [("#c9694a", "#f2dfc0", "#2f8f8a"), ("#dcb878", "#a85c46", "#b83a3e"), ("#6a9c98", "#f0e2c8", "#d8822e"), ("#b9536a", "#f0dac2", "#3a5fa0"), ("#d8ccb6", "#6f86a8", "#b8452f"), ("#cf9048", "#f2e6ce", "#4a7f52")]


def tris(n):
    return [tuple(range(n))]


def fuse(objs, name):
    """many small parts as one mesh (own ink number per part), so a whole house can be repeated for free"""
    e = bpy.data.objects.new("fuse", None); COL.objects.link(e); dg = bpy.context.evaluated_depsgraph_get()
    for o in objs:
        if o.name.startswith("glint"):
            bpy.data.objects.remove(o, do_unlink=True); continue
        if o.type != "MESH":
            me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); q = bpy.data.objects.new("txt", me); COL.objects.link(q); q.matrix_world = o.matrix_world; bpy.data.objects.remove(o, do_unlink=True); o = q
        o.parent = e
    me = bake_uv(e, name); me.polygons.foreach_set("use_smooth", [False] * len(me.polygons))
    for o in list(e.children_recursive) + [e]:
        bpy.data.objects.remove(o, do_unlink=True)
    return me


def grab(f, name):
    b = set(bpy.data.objects); f(); return fuse([o for o in bpy.data.objects if o not in b], name)


def put(me, loc, rz=0.0, s=(1, 1, 1), name="set"):
    o = bpy.data.objects.new(name, me); COL.objects.link(o); o.location = loc; o.rotation_euler = (0, 0, R(rz)); o.scale = s; return o


def roof(w, h, k):
    T, W_, m = M("#d8c4ae", blotch=.3), M("#a8848c", blotch=.4), M("#8c6a5c", blotch=.4); box("rf", (w / 2, 3, h + .02), (w - .3, 5.7, .06), W_)
    for a, b, c, d in ((w / 2, .1, w, .22), (w / 2, 5.9, w, .22), (.1, 3, .22, 6), (w - .1, 3, .22, 6)):
        box("pa", (a, b, h + .25), (c, d, .5), T)
    if k % 3 == 0:
        [cyl("lg", (w * .6 + a, 3.4 + b, h + .6), .05, 1.2, T, n=8) for a in (-.6, .6) for b in (-.6, .6)]; cyl("tk", (w * .6, 3.4, h + 2.0), .95, 1.7, m, n=20); cyl("tc", (w * .6, 3.4, h + 3.1), 1.05, .55, T, n=20, r2=.05)
    elif k % 3 == 1:
        box("hut", (w * .35, 3.6, h + 1.0), (2.0, 1.8, 2.0), W_); box("hd", (w * .35, 2.68, h + .85), (.8, .08, 1.6), m); [box("ac", (w * .75, 2 + 1.3 * q, h + .5), (1.0, .8, .8), T, bev=.04) for q in range(2)]
    else:
        box("sky", (w * .5, 3.2, h + .35), (2.6, 1.6, .6), M("#7f9fb4", shade="#4a5a84")); [cyl("vt", (w * (.2 + .2 * q), 4.8, h + .5), .13, .9, T, n=10) for q in range(3)]


def houses():
    L_ = []; S.SIGNS = SIGNLIST
    for k, (w, h) in enumerate(((6.8, 12.2), (6.0, 10.0), (7.2, 14.4), (6.2, 11.4), (6.6, 13.2), (5.8, 9.6))):
        L_.append((w, grab(lambda: (S.facade(0, w, h, 0, *PAL[k], k), roof(w, h, k)), "house%d" % k)))
    return L_


BPAL = [("#c25b45", "#f0dcc0"), ("#e0b060", "#fff0d2"), ("#4f8f8c", "#f0e2c8"), ("#a8445e", "#f0dac2"), ("#5f7fae", "#efe6d8"), ("#d8c8ae", "#8a5a48"), ("#7a9a5e", "#f2e6ce"), ("#8a6aa0", "#f0e0d0"), ("#cf7a3e", "#f6ead2"), ("#8c4a40", "#e8d0b0")]


def block(k):
    """a house of the side streets with a front on all four sides and a roof people use: tank, garden, skylights, laundry or tiles"""
    r = random.Random(k * 7 + 1); w, d, h = r.uniform(8.5, 11), r.uniform(8.5, 11), (9, 13, 16, 11, 19, 12, 10, 15, 13, 22)[k]; col, trim = BPAL[k]; W_, T = M(col, blotch=.35, bscale=.5), M(trim, blotch=.25); g1, g2, dk, gr = M("#5a7fa4", shade="#33406e"), M("#ffd98c", shade="#d8965c"), M("#5c4a58"), M("#5f9a52", shade="#2f5f5a", blotch=.6, bscale=2, mix2="#8cc060"); rf = M(("#9a8a94", "#b87a68", "#7f8f9c", "#a89484", "#8a94a4")[k % 5], blotch=.45, bscale=.7)
    box("b", (0, 0, h / 2), (w, d, h), W_); box("c", (0, 0, h - .15), (w + .6, d + .6, .4), T); box("c2", (0, 0, 3.4), (w + .3, d + .3, .28), T); box("bs", (0, 0, 1.5), (w + .1, d + .1, 3.0), M(("#7a5a5c", "#6a7488", "#a88a70")[k % 3]))
    for sg in (-1, 1):
        for z in range(int((h - 4) / 2.5)):
            for q in range(4):
                for ax in (0, 1):
                    L_ = (w, d)[ax]; D_ = (d, w)[ax]; o = L_ * (-.36 + .24 * q); zz = 5.0 + 2.5 * z; g_ = g2 if r.random() < .22 else g1; at = (lambda a, e: (a, sg * (D_ / 2 + e), zz)) if ax == 0 else (lambda a, e: (sg * (D_ / 2 + e), a, zz)); sz = (lambda a, e, z_: (a, e, z_)) if ax == 0 else (lambda a, e, z_: (e, a, z_)); box("wf", at(o, .02), sz(1.45, .14, 1.85), T); box("wg", at(o, .07), sz(1.15, .12, 1.55), g_); box("wm", at(o, .12), sz(.09, .08, 1.55), T)
        for q in range(3):
            for ax in (0, 1):
                o = (w, d)[ax] * (-.32 + .32 * q); D_ = (d, w)[ax]; box("sh", (o, sg * (D_ / 2 + .06), 1.45) if ax == 0 else (sg * (D_ / 2 + .06), o, 1.45), (2.2, .12, 2.0) if ax == 0 else (.12, 2.2, 2.0), g1)
    if k in (1, 5, 8):                                                       # tiled hip roof
        e, t = .5, h + 2.6; A = [(-w / 2 - e, -d / 2 - e, h + .1), (w / 2 + e, -d / 2 - e, h + .1), (w / 2 + e, d / 2 + e, h + .1), (-w / 2 - e, d / 2 + e, h + .1), (0, -d * .2, t), (0, d * .2, t)]; tl = M(("#c2523e", "#a84a48", "#5a7484")[k % 3], blotch=.4, bscale=1.2); mesh("hip", A, [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5)], tl)
        for sg in (-1, 1):
            for q in range(1, 7):
                f = q / 7; a_, b_ = Vector(A[1 if sg > 0 else 0]).lerp(Vector(A[4]), f), Vector(A[2 if sg > 0 else 3]).lerp(Vector(A[5]), f); x = (b_ - a_); box("tl", (a_ + b_) / 2 + up * .03, (.10, x.length, .10), tl)
        box("ch", (w * .25, d * .1, h + 2.2), (.9, .9, 2.4), W_); box("cc", (w * .25, d * .1, h + 3.45), (1.1, 1.1, .2), T)
    else:
        box("r", (0, 0, h + .06), (w - .4, d - .4, .1), rf)
        for sg in (-1, 1):
            box("pa", (0, sg * (d / 2 - .1), h + .4), (w, .25, .8), T); box("pa", (sg * (w / 2 - .1), 0, h + .4), (.25, d, .8), T)
        box("hut", (w * .22, d * .2, h + 1.2), (2.4, 2.6, 2.4), W_); box("hr", (w * .22, d * .2, h + 2.45), (2.7, 2.9, .16), T); box("hd", (w * .22, d * .2 - 1.32, h + 1.0), (.9, .08, 1.8), dk)
        if k % 2 == 0:                                                       # water tank on legs
            [box("lg", (-w * .25 + a, -d * .18 + c, h + .8), (.14, .14, 1.6), dk) for a in (-.7, .7) for c in (-.7, .7)]; cyl("tk", (-w * .25, -d * .18, h + 2.5), 1.15, 2.0, M("#9a6248", blotch=.4, bscale=2), n=18); cyl("tc", (-w * .25, -d * .18, h + 3.85), 1.3, .7, M("#6a5a6c"), n=18, r2=.06); [box("ac", (-w * .3 + 1.5 * q, d * .3, h + .5), (1.0, 1.0, .8), M("#c8ccd4")) for q in range(2)]
        if k in (3, 4, 7):                                                   # roof garden
            for a, c in ((-.28, .28), (-.28, -.05), (-.05, -.32), (.25, -.30)):
                box("bd", (w * a, d * c, h + .3), (1.9, 1.5, .45), M("#8a5a44")); [S.leaf((w * a - .6 + .6 * q, d * c, h + .75), .55, r, "#5f9a52") for q in range(3)]
        if k in (0, 6, 9):
            for q in range(3):
                box("sk", (-w * .1 + q * 1.5 - 1, -d * .33, h + .35), (1.1, 1.8, .45), M("#8fc0d0", shade="#5a7aa0"))


def tower():
    """the place where the big numbers live: stepped, ribbed, golden windows"""
    W_, D, G_, gl, li = M("#e8d6c0", shade="#8f7aa4", blotch=.25, bscale=.12), M("#b89a9c", shade="#6e5c8c"), M("#e8b050", shade="#a86c44"), M("#54709a", shade="#38406e"), M("#ffdf98", shade="#f0b468")
    for (w, z0, z1) in ((22, 0, 26), (17, 26, 46), (12, 46, 60), (7, 60, 68)):
        box("tw", (0, 0, (z0 + z1) / 2), (w, w, z1 - z0), W_); box("tb", (0, 0, z1), (w + 1.0, w + 1.0, .9), G_); box("tb2", (0, 0, z1 - 1.4), (w + .4, w + .4, .5), D); n = int(w / 2.4); r = random.Random(w)
        for sg in (-1, 1):
            for q in range(n + 1):
                x = -w / 2 + .5 + (w - 1) * q / n; box("fin", (x, sg * (w / 2 + .2), (z0 + z1) / 2), (.55, .7, z1 - z0 - .6), W_); box("fin", (sg * (w / 2 + .2), x, (z0 + z1) / 2), (.7, .55, z1 - z0 - .6), W_)
            for q in range(n):
                x = -w / 2 + .5 + (w - 1) * (q + .5) / n; z = z0 + 2
                while z < z1 - 2.4:
                    box("w", (x, sg * (w / 2 + .03), z), (1.2, .1, 1.7), li if r.random() < .45 else gl); box("w", (sg * (w / 2 + .03), x, z), (.1, 1.2, 1.7), li if r.random() < .45 else gl); z += 2.5
    box("door", (0, -11.3, 3.6), (6, .8, 7.2), G_); box("door2", (0, -11.75, 3.2), (4.6, .3, 6), li); cyl("sp", (0, 0, 73), 1.6, 10, G_, n=12, r2=.12); cyl("ring", (0, 0, 68.6), 3.4, 1.0, G_, n=24)


def avenue(ON):
    ns = RS.noshadow; walk = [M("#cdb9a6", shade="#8a7096", blotch=.5, bscale=.9, mix2="#dccab4"), M("#c3ad9c", shade="#806890", blotch=.5, bscale=.9, mix2="#d2bda9")]; ker, pole = M("#e4d6c4", shade="#9a86a8", blotch=.4), M("#3d4a5e")
    mesh("ground", [(-140, -160, -.03), (140, -160, -.03), (140, 160, -.03), (-140, 160, -.03)], tris(4), M("#c9b39e", shade="#8a7096", blotch=.5, bscale=.3)); mesh("road", [(-4.6, -60, 0), (4.6, -60, 0), (4.6, 100, 0), (-4.6, 100, 0)], tris(4), M("#8a8296", shade="#4a3f68", blotch=.6, bscale=.5, mix2="#9a92a2", rough_edge=.05))
    def slabs():
        for i in range(8):
            for j in range(2):
                box("s", (j * 1.3 + .65, i * 1.5 + .75, .08), (1.28, 1.48, .16), walk[(i + j) % 2])
        box("k", (-.08, 6, .09), (.18, 12, .18), ker)
    sl = grab(slabs, "slabs"); H_ = houses(); r = random.Random(4)
    for sg in (-1, 1):
        for i in range(13):
            put(sl, (4.68, -48 + 12 * i, 0), 0) if sg > 0 else put(sl, (-4.68, -36 + 12 * i, 0), 180)
        y, k = -46, 0 if sg > 0 else 3
        while y < 84:
            w, me = H_[k % 6]; put(me, (sg * XF, y + (w if sg > 0 else 0), 0), -90 * sg); y += w + .03; k += 1 if sg > 0 else 5
    for i in range(40):                                                      # crossings: stone paving bands on the carriageway
        mesh("band", [(-4.5, -40 + i * 3.2, .006), (4.5, -40 + i * 3.2, .006), (4.5, -39.86 + i * 3.2, .006), (-4.5, -39.86 + i * 3.2, .006)], tris(4), M("#a89eae", shade="#5a4c78"))
    B_ = [grab(lambda: block(k), "blk%d" % k) for k in range(10)]
    for sg in (-1, 1):
        gr_ = {}
        for i in range(6):
            for j in range(13):
                gr_[i, j] = r.choice([q for q in range(10) if q not in [gr_.get((i + a, j + b)) for a, b in ((-1, 0), (-2, 0), (0, -1), (0, -2), (-1, -1), (-1, 1))]]); o = put(B_[gr_[i, j]], (sg * (20 + i * 13 + r.uniform(-1, 1)), -50 + j * 13 + r.uniform(-1, 1), 0), 90 * r.randrange(4))
    for sg in (-1, 1):
        for j in range(5):
            put(B_[(j * 3 + (sg > 0)) % 10], (sg * (20 + j * 13), 118, 0), 0, (1, 1, 1.6))
    put(grab(tower, "tower"), (0, 100, 0), name="tower")
    def lamp():
        cyl("l", (0, 0, 2.6), .07, 5.2, pole, n=12); cyl("lb", (0, 0, .35), .15, .6, pole, n=12); box("la", (0, -.5, 5.15), (.08, 1.1, .08), pole); box("lh", (0, -1.0, 5.06), (.28, .55, .13), pole, bev=.03); box("lg", (0, -1.0, 4.98), (.2, .42, .05), M("#ffe8b0"))
    lp = grab(lamp, "lamp"); tr = None
    for i in range(12):
        for sg in (-1, 1):
            if "st_gate" in ON and sg > 0 and -8 < -35 + i * 11 < 22:
                continue
            put(lp, (sg * 4.95, -40 + i * 11 + (5 if sg > 0 else 0), .1), 90 * -sg if sg > 0 else 90)
    gate = "st_gate" in ON; wide = "st_wide" in ON
    if True:
        t = cloud_tree()
        for i in range(12):
            for sg in (-1, 1):
                ty = -34.5 + i * 11 + (5 if sg > 0 else 0)
                if (gate and sg > 0 and ty < 24) or (gate and -6 < ty < 19) or (wide and ty < -2):
                    continue
                put(t, (sg * 5.15, -34.5 + i * 11 + (5 if sg > 0 else 0), .1), i * 77, (1, 1, .9 + .2 * (i % 3) / 2))
    if "st_tower" in ON:                                                     # the city goes on to the horizon behind the camera of the other shots
        for sg in (-1, 1):
            for i in range(9):
                for j in range(3):
                    if math.hypot(14 + i * 14, 158 + j * 14) > 190:
                        continue
                    put(B_[(i * 7 + j * 3 + 5 * (sg > 0)) % 10], (sg * (7 + i * 14 + r.uniform(-1, 1)), -64 - j * 14 + r.uniform(-1, 1), 0), 90 * r.randrange(4), (1, 1, 1.05 + .2 * j + .2 * r.random()))
        put(B_[4], (0, -84, 0), 0, (1.5, 1.2, 1.7))
        for q in range(70):                                                  # green in the side streets
            put(t, (r.choice((-1, 1)) * (13.6 + 13 * r.randrange(4) + r.uniform(-.4, .4)), r.uniform(-60, 70), 0), r.uniform(0, 360), (1.5, 1.5, 1.4))
    for i, y in enumerate((9, 31, 53)):                                      # banners over the street
        if gate and i == 0:
            continue
        c = [(x, y, 7.9 - .5 * (1 - (x / 7.2) ** 2)) for x in np.linspace(-7.2, 7.2, 30)]; tube("wire", c, .02, pole)
        o = sheet("banner", lambda u, v: ((u - .5) * 6.2, y + .02 * math.sin(u * 9 + i), 6.15 + v * 1.25 + .5 * ((u - .5) * 6.2 / 7.2) ** 2), 40, 6, M(("#a83246", "#2f5f86", "#a83246")[i], blotch=.15)); cu = bpy.data.curves.new("bt", "FONT"); cu.font = bpy.data.fonts.load("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", check_existing=True); cu.body = ("KNOW YOUR NUMBER", "ONE CITY  ONE SCAN", "KNOW YOUR NUMBER")[i]; cu.size = .50; cu.align_x = cu.align_y = "CENTER"; cu.extrude = .01; cu.materials.append(M("#ffeccb")); q = bpy.data.objects.new("bt", cu); COL.objects.link(q); q["noink"] = 1; q.visible_shadow = False; q.location = (0, y - .05, 6.80); q.rotation_euler = (R(90), 0, 0)


def cloud_tree():
    def f():
        cyl("trunk", (0, 0, 1.4), .13, 2.8, M("#7a5648"), n=10); box("pit", (0, 0, .09), (1.0, 1.0, .06), M("#5a4a4a")); S.cloud("tree", (0, 0, 2.75), .62, 46, M("#5a9a58", shade="#2f5f6a", blotch=.6, bscale=1.6, mix2="#86b85e"), random.Random(3), .92, (1.05, 1.05, 1.75))
    me = grab(f, "treem"); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); return me


CRATE = {}


def crate(c, s, rz=0, tilt=0, col="#c08a54", name="crate"):
    """a cardboard box: flaps line, tape"""
    m, t = M(col, shade="#7c5060", blotch=.25, bscale=3), M("#e6cc9c", shade="#a8806c"); e = bpy.data.objects.new(name, None); COL.objects.link(e); x, y, z = s
    for q in (box("crt_b", (0, 0, 0), s, m, bev=.008), box("crt_t", (0, 0, z / 2 + .002), (.055, y + .006, .006), t), box("crt_u", (0, -y / 2 - .002, z * .32), (.055, .006, z * .36), t), box("crt_l", (x * .26, -y / 2 - .002, -z * .18), (x * .26, .004, z * .24), M("#f0e6d4"))):
        q.parent = e; q.pass_index = 5; q.name = "keep" if name == "keep" else q.name
    e.location = c; e.rotation_euler = (R(tilt), 0, R(rz)); return e


FCUP = lambda a=10, b=16: {"finger%d-%d__%s" % (n, j, q): (a + 4 * n if j == 1 else b + 3 * n, 0, 0) for n in (2, 3, 4, 5) for j in (1, 2) for q in "LR"}


def walk_pose(rig, u, kind="walk", loc=(0, 0, 0), yaw=0, headw=1.08, hy=0, hp=0):
    """u = place in the walk cycle, 0..1; kinds: walk, carry (both hands under a load), slump (tired), proud"""
    ph = u * 2 * math.pi; S_, C_ = math.sin(ph), math.cos(ph); k = lambda q: max(0, math.sin(q)); am = {"carry": 19, "slump": 11, "proud": 23}.get(kind, 24); lean = {"carry": -5, "slump": 13, "proud": 1}.get(kind, 4); hd = {"carry": 4, "slump": 16, "proud": -4}.get(kind, 2)
    d = {"upperleg01__L": (-3 - am * S_, 0, 2), "upperleg01__R": (-3 + am * S_, 0, -2), "lowerleg01__L": (6 + 46 * k(ph + 1.15) * (C_ > -.2), 0, 0), "lowerleg01__R": (6 + 46 * k(ph + 1.15 + math.pi) * (C_ < .2), 0, 0), "foot__L": (4 - 10 * C_, 0, 0), "foot__R": (4 + 10 * C_, 0, 0), "spine05": (lean * .5, 4 * S_, 0), "spine03": (lean * .7, -7 * S_ * (kind != "carry"), 0), "head": (hd + hp, 3 * S_ + hy, 0), **FCUP()}
    pose(rig, loc, yaw, d, None, headw=headw, floor=loc[2]); f, s = P.fwd(yaw), P.side_r(yaw); T_ = {}; A = {sd: P.bone_w(rig, "upperarm01." + sd) for sd in "LR"}; al = (P.bone_w(rig, "lowerarm01.R") - A["R"]).length + (P.bone_w(rig, "lowerarm02.R", True) - P.bone_w(rig, "lowerarm01.R")).length
    for sd, q in (("R", 1), ("L", -1)):
        sw = -S_ * q
        if kind == "carry":
            T_[sd] = ((A["L"] + A["R"]) / 2 + f * .40 - up * .47 + s * q * .30, A[sd] + s * q * .35 - up * .55 - f * .35)
        else:
            T_[sd] = (A[sd] + (-up * (.965 - .05 * abs(sw)) + f * (.06 + .36 * sw * (1 if kind != "slump" else .6)) + s * q * .13) * al, A[sd] + s * q * .4 - up * .4 - f * .7)
    F.hand_ik(rig, T_); bpy.context.view_layer.update()
    for sd, q in (("R", 1), ("L", -1)):
        S.aim_hand(rig, sd, *(((f - s * q * .12 - up * .10).normalized(), (up + f * .2 - s * q * .1).normalized()) if kind == "carry" else ((-up + f * (.25 - .35 * S_ * q)).normalized(), (f - s * q * .3).normalized())))
    bpy.context.view_layer.update()


def stand_pose(rig, i=0, loc=(0, 0, 0), yaw=0, headw=1.08, br=0, hy=0, hp=0, kind="wait", lift=0):
    """kinds: wait, belt (guard), wrist (looks at the bracelet), rail (hands on a railing)"""
    a = (-1) ** i; w = {"wait": 1, "belt": 0, "wrist": .7, "rail": .8}[kind]; d = {"upperleg01__L": (-9 * w * (a > 0) - 2, 6, 3 + 7 * (kind == "belt")), "lowerleg01__L": (15 * w * (a > 0) + 2, 0, 0), "upperleg01__R": (-9 * w * (a < 0) - 2, -6, -3 - 7 * (kind == "belt")), "lowerleg01__R": (15 * w * (a < 0) + 2, 0, 0), "spine05": (2, 0, -3 * a * w), "spine03": (5 * (kind != "belt") + br, 4 * a * w, 3 * a * w), "head": ({"wrist": 24, "belt": -2, "rail": 4}.get(kind, 8 + 5 * (i % 3)) + hp, hy + (9 * a if kind == "wait" else 0), 4 * a * w), **FCUP(14, 20)}
    pose(rig, loc, yaw, d, None, headw=headw, floor=loc[2]); f, s = P.fwd(yaw), P.side_r(yaw); A = {sd: P.bone_w(rig, "upperarm01." + sd) for sd in "LR"}; al = (P.bone_w(rig, "lowerarm01.R") - A["R"]).length + (P.bone_w(rig, "lowerarm02.R", True) - P.bone_w(rig, "lowerarm01.R")).length; T_, H_ = {}, {}
    for sd, q in (("R", 1), ("L", -1)):
        T_[sd] = (A[sd] + (-up * .96 + f * .10 + s * q * .14) * al, A[sd] + s * q * .4 - up * .4 - f * .7); H_[sd] = ((-up + f * .2).normalized(), (f - s * q * .4).normalized())
        if kind == "belt":                                                   # thumbs on the belt, elbows out
            T_[sd] = (P.bone_w(rig, "upperleg01." + sd) + up * .155 + f * .135 + s * q * .075, A[sd] + s * q * .9 - up * .30 - f * .25); H_[sd] = ((-up * .75 - s * q * .55 + f * .2).normalized(), (up * .5 - s * q * .6 + f * .2).normalized())
        elif kind == "rail":
            if sd == "L":                                                    # one hand rests on the railing beside her
                T_[sd] = (Vector((A[sd].x + f.x * .20, loc[1] - .46, 1.115)), A[sd] - f * .5 - up * .5); H_[sd] = ((f * .8 - s * .5 - up * .12).normalized(), (f * .3 + s * .9).normalized())
            else:                                                            # the other one holds a glass
                T_[sd] = (A[sd] + f * .27 - up * (.20 - lift) - s * .02, A[sd] + s * .45 - up * .55 - f * .1); H_[sd] = ((f * .9 - s * .25 + up * .25).normalized(), (up * .9 - f * .2).normalized()); d_ = [d.update({"finger%d-%d__R" % (n, k): ((52, 48, 30)[k - 1], 0, 0)}) for n in (2, 3, 4, 5) for k in (1, 2, 3)]
    if kind == "wrist":
        c = (A["L"] + A["R"]) / 2; T_["L"] = (c + f * .33 - up * .13 + s * .02, A["L"] - s * .45 - up * .5 - f * .05); H_["L"] = ((s + f * .15 - up * .05).normalized(), (f * .3 + up * .9).normalized() if False else (-f * .9 + up * .25).normalized())
    F.hand_ik(rig, T_); bpy.context.view_layer.update(); [S.aim_hand(rig, sd, *H_[sd]) for sd in "LR"]; bpy.context.view_layer.update()


GAIT = {"walk": 1.44, "proud": 1.38, "carry": 1.16, "slump": .68}              # metres per cycle that fit the swing of the legs


class Folk:
    """baked townspeople: (person, kind, drawing) -> light mesh, made on demand"""
    def __init__(s, lib=None, kinds=("walk",)):
        s.c = {}; s.top = {}
        for f in (sorted(glob.glob(lib + "*.blend")) if lib else []):        # walk cycles made once by STREET_BAKE
            with bpy.data.libraries.load(f) as (a, b):
                b.meshes = [n for n in a.meshes if n.startswith("fk|") and n.split("|")[2] in kinds]
            for me in b.meshes:
                _, i, kind, k, near = me.name.split("|"); [me.materials.__setitem__(q, bpy.data.materials.get(m.name.split(".0")[0]) or m) for q, m in enumerate(me.materials)]; key = (int(i), kind, int(k), near == "1"); s.c[key] = me; s.top[key] = Vector(me["top"])

    def bake_all(s, path, k, n):
        todo = [(i, kd, q) for kd, who in (("walk", range(1, 8)), ("slump", range(1, 8)), ("carry", (2, 4)), ("proud", (1,))) for i in who for q in range(NPH)][k::n]; out = set()
        for i, kd, q in todo:
            rig = bpy.data.objects["CT%d" % i]; hide(rig, False); walk_pose(rig, q / NPH, kd); full = bake_uv(rig, "full"); hide(rig); t = bpy.data.objects.new("t", full); COL.objects.link(t); m = t.modifiers.new("d", "DECIMATE"); tp = tuple(max(full.vertices, key=lambda v: v.co.z).co)
            for near, ra in ((1, .55), (0, .14)):
                if near or kd in ("walk", "slump"):
                    m.ratio = ra; bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.name = "fk|%d|%s|%d|%d" % (i, kd, q, near); me["top"] = tp; me.use_fake_user = True; out.add(me)
            bpy.data.objects.remove(t); bpy.data.meshes.remove(full)
        bpy.data.libraries.write(path, out, fake_user=True); print("BAKED", len(out), flush=True)

    def get(s, i, kind, k, near):
        key = (i, kind, k, near)
        if key not in s.c:
            rig = bpy.data.objects["CT%d" % i]; h0 = rig.hide_render; hide(rig, False); (walk_pose(rig, k / NPH, kind) if kind in ("walk", "carry", "slump", "proud") else stand_pose(rig, k, kind=kind)); me = bake_uv(rig, "f%d%s%d" % (i, kind, k), None, .55 if near else .14); s.c[key] = me; s.top[key] = Vector(max(me.vertices, key=lambda v: v.co.z).co); hide(rig, h0)
        return s.c[key], s.top[key]


WALK = []


def side_png(txt, col):
    """a display read along the arm"""
    p = num_png(txt, col, 380, 512, "#1c1a34"); q = p[:-4] + "_side.png"; Image.open(p).rotate(90, expand=True).save(q); return q


def walker(i, x, y, yaw, num, k0=0, kind="walk", near=False, s=1.0, z=0.0):
    o = bpy.data.objects.new("folk", None if False else bpy.data.meshes.new("e")); COL.objects.link(o); o.pass_index = 5 if near else 0; o.scale = (s,) * 3; o.rotation_euler = (0, 0, R(yaw)); WALK.append(dict(o=o, i=i, p=Vector((x, y, z)), yaw=yaw, num=num, k0=k0, kind=kind, near=near, s=s)); return o


def guard_uniform(rig):
    """dark blue uniform, cap with a peak, belt, badge, shoulder straps"""
    navy, dk, br = K.paint("gd_navy", "#34466e", "#1c2446", at=.3, blotch=.10, bscale=5), K.paint("gd_dk", "#23263c", "#14152a", at=.3), K.paint("gd_brass", "#e8bc58", "#a87440", at=.3, hi="#fff2b8", hi_at=.85)
    su = next(o for o in rig.children if "suit" in o.name); su.data.materials.clear() if False else [su.data.materials.__setitem__(q, navy) for q in range(len(su.data.materials))]; return navy, dk, br


def cap_on(rig, navy, dk, br):
    """the cap hangs on the head bone, belt and badge on the body: placed again for every drawing"""
    for o in [o for o in COL.objects if o.name.startswith("gd_")]:
        bpy.data.objects.remove(o, do_unlink=True)
    hd = next(o for o in rig.children if o.name.endswith("_head")); dg = bpy.context.evaluated_depsgraph_get(); e = hd.evaluated_get(dg); M4 = e.matrix_world; vs = [M4 @ v.co for v in e.data.vertices]; B = (rig.matrix_world @ rig.pose.bones["head"].matrix).to_3x3(); u = (P.bone_w(rig, "head", True) - P.bone_w(rig, "head")).normalized(); yaw = math.degrees(rig.rotation_euler.z); return vs, u


def build_street(g):
    globals()["mia"] = g["mia"]; ns = g["noshadow"]; RS.noshadow = HS.noshadow = ns; globals()["noshadow"] = ns; sc = g["sc"]; ON = g["ONLY"] or SHOTS; s_ = sun((.42, .60, -.88), 3.6); s_.data.angle = .006; K.paint("h_gold", GOLD, "#a8683e", at=.3, hi="#fff0b0", hi_at=.86); avenue(ON) if not os.environ.get("STREET_BAKE") else None
    CT = [bpy.data.objects["CT%d" % i] for i in range(8)]; hide(hero); hide(mia); [hide(c) for c in CT]; bk = os.environ.get("STREET_BAKE")
    if bk:
        f, k, n = bk.split(":"); return Folk().bake_all(f + k + ".blend", int(k), int(n))
    FK = Folk(os.environ.get("FOLK"), ("walk",) * (ON != ["st_gate"]) + ("carry",) * ("st_box" in ON) + ("walk", "slump", "proud") * ("st_gate" in ON)); MAT0 = {(c.name, q): m for c in CT for o in c.children if "suit" in o.name for q, m in enumerate(o.data.materials)}; sp = [eval(c["spec"]) for c in CT]; LIVE = []
    tex = lambda m, p: setattr(next(n for n in bpy.data.materials[m].node_tree.nodes if n.type == "TEX_IMAGE"), "image", bpy.data.images.load(p, check_existing=True))
    look = lambda i, **k: tex("ct%d_face" % i, pface(TMPD, sp[i], **k)); [look(i, eyes="open", mouth="flat", brows="calm", look=(0, 0)) for i in range(8)]

    def crowd(n=0):
        """n = drawing number since the start of the shot"""
        W_ = []
        for q, w in enumerate(WALK):
            go = w["kind"] in ("walk", "carry", "slump", "proud"); me, top_ = FK.get(w["i"], w["kind"], (w["k0"] + n) % NPH if go else w["k0"], w["near"]); w["o"].data = me; w["o"].location = w["p"] + P.fwd(w["yaw"]) * (GAIT[w["kind"]] * w["s"] / NPH * n if go else 0); W_.append((w["o"], top_, w["num"], q))
        bpy.context.view_layer.update(); return [(o.matrix_world @ t, num, q) for o, t, num, q in W_ if not o.hide_render]

    def view(name, p, t, roll, lens, who, **k):
        if g.get("DRY"):
            return
        aim(p, t, roll, lens); g["shot_any" if os.environ.get("STREET_ANIM") else "shot"](name, grade="city", cam=[list(v) for v in sc.camera.matrix_world], fx=sc.camera.data.lens / 36, nums=[[*prj(p_ + up * .06), t_, *prj(p_ - up * .13)[:2], i_] for p_, t_, i_ in who], faces=[], **k)

    def clear():
        for w in WALK:
            bpy.data.objects.remove(w["o"], do_unlink=True)
        WALK.clear()

    def street_crowd(seed, n, y0, y1, near_y=-99, skip=lambda x, y: False, xs=(-6.3, 6.3), no=None):
        """two streams of people, never inside each other"""
        r = random.Random(seed); used = []; c = 0
        while len(used) < n and c < 6000:
            c += 1; x, y = r.uniform(*xs), r.uniform(y0, y1)
            if any(abs(x - a) < .75 and abs(y - b) < 1.0 for a, b in used) or skip(x, y) or abs(abs(x) - 4.85) < .45:
                continue
            i = 1 + (len(used) * 3 + r.randrange(3)) % 7; i = i if i != no else 1 + i % 7; to = x < -.3 if r.random() < .8 else r.random() < .5; used.append((x, y)); walker(i, x, y, (0 if to else 180) + r.uniform(-4, 4), "{:,}".format(NUMS[r.randrange(len(NUMS))]), r.randrange(NPH), "walk", y < near_y, r.uniform(.95, 1.04), .16 if abs(x) > 4.6 else 0)

    def wipe(*pre):
        for o in [q for q in COL.objects if q.name.startswith(pre)]:
            me = o.data; bpy.data.objects.remove(o, do_unlink=True)
            if me and me.users == 0:
                (bpy.data.meshes if isinstance(me, bpy.types.Mesh) else bpy.data.curves).remove(me)

    A = {}                                                                   # what the current shot keeps between drawings

    def wide(n, d, t):
        if n is None:
            return street_crowd(3, 104, -9.5, 60, -1.5)
        view("st_wide", (-1.6 + .3 * d, -14.5 + 1.5 * d, 3.9 - .25 * d), (.4, 12, 6.6 - .7 * d), -1.2, 23, crowd(n), ink=.5, **LAY)

    def youth(n, wrist):
        """the young man with the bracelet; tl = seconds of the narrator"""
        j = CT[4]
        if n is None:
            hide(j, False); street_crowd(8, 26, 3, 45, 9, lambda x, y: abs(x) < 1.6 and y < 14, no=4); return
        T_ = t0 + n / 15; W_ = [] if wrist else crowd(n + 24); hide(j, False); raise_ = 0 if wrist else sst(T_, 18.85, 19.25); br = 1.1 * math.sin(T_ * 2.4); blink = int(T_ * 15) in (281, 282, 301, 302)
        look(4, eyes="closed" if blink else "wide" if .2 < raise_ and T_ < 19.6 else "open", mouth=("smirk" if raise_ > .5 else "flat"), brows="up", look=(0, .7 - 1.4 * raise_)); stand_pose(j, 0, (0, 0, 0), 14, kind="wrist", br=br, hp=-34 * raise_, hy=2 * math.sin(T_ * 1.7)); wipe("cuff", "half", "case", "hinge", "piv", "cable"); c = cuff(j, "L", 0, .84); c.scale = (1.12,) * 3
        lcd = "120" if T_ >= 17.42 else "%03d" % random.Random(n // 2 * 5 + 1).randrange(100, 999) if T_ >= 16.85 else "- -"; screen_img("cuff_lcd", side_png(lcd, "#8cf0a0" if lcd == "120" else "#ffb45a" if T_ >= 16.85 else "#6a6890")); bpy.context.view_layer.update(); wipe("cable"); w = c.matrix_world.translation.copy(); f = P.fwd(14); s1 = P.side_r(14); h = P.bone_w(j, "head") + up * .30
        if wrist:
            w = A.setdefault("w", w); view("st_wrist", w + f * (.34 - .05 * d) + up * (.46 - .06 * d) - s1 * (.09 - .05 * d), w + up * .01, 3 - 2 * d, 42, [])
        else:
            w, q = A.setdefault("w", (w, h.copy())); k = pop(n, 18.94 - t0); view("st_pop", w + f * (1.90 - .16 * d) + up * .42 - s1 * (.60 - .10 * d), q - up * .20, -1.5, 37, W_ + [(h + up * .05 * raise_, "120", 10000)], pop=k, **LAY)

    def boxes(n, d, t):
        j = CT[6]; BY = 8
        if n is None:
            hide(j, False); street_crowd(5, 22, 6, 50, 10, lambda x, y: (x > 2.2 or abs(x + .8) < 1.2) and y < 13, xs=(-6.3, 4), no=6); [walker(i, x, y, yw, nm, k0, "carry", True, 1, z) for i, x, y, yw, nm, k0, z in ((2, -.75, 6.0, 6, "40", 3, 0), (4, 5.75, 9.6, 2, "35", 9, .16))]
            for a, b, z, sz, rz in ((5.6, .2, .16, (.62, .5, .5), 8), (6.3, .4, .16, (.6, .5, .46), -5), (5.9, .3, .66, (.58, .46, .42), 14), (5.5, 1.3, .16, (.5, .5, .4), 30), (6.4, 1.4, .16, (.62, .5, .5), 4), (6.35, 1.35, .66, (.5, .42, .36), 20), (5.9, .35, 1.08, (.4, .36, .3), -12)):
                crate((a, b, z + sz[2] / 2), sz, rz, name="keep")
            return
        W_ = crowd(n); hide(j, False); wipe("crate", "crt_"); f, s = P.fwd(BY), P.side_r(BY); go = GAIT["carry"] / NPH * n; p = Vector((1.2, 1.0, 0)) + f * go; look(6, eyes="closed" if n in (9, 10) else "half", mouth="frown", brows="sad", look=(-.3, .2)); walk_pose(j, (n + 3) % NPH / NPH, "carry", tuple(p), BY, hp=2, hy=-16); c = (P.bone_w(j, "wrist.L") + P.bone_w(j, "wrist.R")) / 2; sw = 1.2 * math.sin(n / 8 * math.pi)
        crate(c + f * .10 + up * .02, (.54, .40, .28), BY + sw * .5); crate(c + f * .11 + up * .265, (.44, .36, .21), BY + 6 + sw, 0, "#b07c50")
        for w in WALK:
            if w["kind"] == "carry":
                q = w["o"].matrix_world @ (Vector((0, -.50, 1.0))); crate(q, (.54, .40, .30), w["yaw"]); crate(q + up * .29, (.42, .34, .26), w["yaw"] + 6, 0, "#b07c50")
        h = P.bone_w(j, "head") + up * .29; b = Vector((1.2, 1.0, 0)) + f * go * .86; view("st_box", b + Vector((-1.55 + .25 * d, -3.75, 1.30)), b + Vector((.30, .2, 1.28)), -1.5, 32, W_ + [(h, "40", 10000)], pop=pop(n, 20.82 - t0), **LAY)

    def guard(n, d, t):
        j = CT[7]
        if n is None:
            hide(j, False); A["u"] = guard_uniform(j); return street_crowd(11, 34, 3.0, 50, 8, lambda x, y: abs(x - .2) < 1.7 and y < 11, no=7)
        W_ = crowd(n); hide(j, False); a = -16 + 34 * sst(n / 15, .35, 1.25); look(7, eyes="closed" if n in (12, 13) else "open", mouth="frown", brows="calm", look=(-.5 + .6 * sst(n / 15, .2, .8), 0)); stand_pose(j, 0, (0, 0, 0), 12, kind="belt", hy=a, br=1.3 * math.sin(n / 15 * 2.3)); wipe("gd_"); gear(j, A["u"]); h = P.bone_w(j, "head") + up * .40; view("st_guard", (-1.35 + .22 * d, -3.25 + .30 * d, .80 + .10 * d), (.10, 0, 1.50), 2.5 - 1.5 * d, 30, W_ + [(h, "500", 10000)], pop=pop(n, 22.70 - t0), **LAY)

    def terr(n, d, t):
        j = CT[1]
        if n is None:
            s_.rotation_euler = Vector((.55, .50, -.62)).to_track_quat("-Z", "Y").to_euler(); hide(j, False); terrace(j); return street_crowd(2, 90, -30, 70, no=1)
        crowd(n); hide(j, False); q = n / 15; look(1, eyes="closed" if n in (17, 18) else "open" if n > 18 else "half", mouth="smirk", brows="calm", look=(.3, .3)); stand_pose(j, 1, (TX + .25, TY + .30, 0), -92, kind="rail", hy=6 - 14 * sst(q, .3, 1.5), hp=-13 + 5 * sst(q, .3, 1.5), br=1.2 * math.sin(q * 2.2), lift=.05 * sst(q, .9, 1.8)); j.location.z += TZ; bpy.context.view_layer.update(); wipe("vgl")
        w_ = P.bone_w(j, "wrist.R"); v_ = (P.bone_w(j, "finger3-1.R") - w_).normalized(); gs = lathe("vgl", [(.0, 0), (.036, .003), (.008, .012), (.007, .10), (.030, .135), (.043, .18), (.038, .225), (.0, .215)], w_ + v_ * .115 - up * .075, M("#f6d27a", shade="#c88a5a")); gs.pass_index = 5; h = P.bone_w(j, "head") + up * .36
        view("st_tower", (TX - 1.95 + .55 * d, TY + 2.70 - .12 * d, TZ + 1.80 + .08 * d), (TX + .30 + .22 * d, TY - 1.2, TZ + 1.10), -1.5, 27, [(h, "2,000", 10000)], ink=.55, haze=.62, pop=pop(n, 24.76 - t0), **LAY)

    def gate(n, d, t):
        if n is None:
            gates(); r = random.Random(6)
            for q in range(30):                                              # the weak: a long tired queue, two by two
                walker(1 + (q * 3) % 7, -4.27 + .74 * (q % 2) + r.uniform(-.04, .04), 17.6 - (q // 2) * 1.14 + (q % 2) * .3 + r.uniform(-.1, .1), 180 + r.uniform(-1, 1), str((12, 40, 27, 55, 80, 35, 60, 75, 18, 90)[q * 7 % 10]), r.randrange(NPH), "slump", q > 14, r.uniform(.96, 1.03))
            for q in range(7):
                walker(1 + (q * 5 + 2) % 7, .35 + r.uniform(-.2, .2), 14.6 - q * 2.3, 180, str((210, 640, 300, 900, 500, 340, 120)[q]), q * 5 % NPH, "walk", q > 4)
            return walker(1, 4.0, 10.6, 180, "2,000", 3, "proud", True)
        view("st_gate", (.7 - .2 * d, -4.4 + .9 * d, 4.5 + .9 * d), (.10, 14, 2.75), 1.0 - 1.4 * d, 28, crowd(n), ink=.7, **LAY)

    SH = dict(st_wide=wide, st_wrist=lambda n, d, t: youth_(n, d, True), st_pop=lambda n, d, t: youth_(n, d, False), st_box=boxes, st_guard=guard, st_tower=terr, st_gate=gate); an = os.environ.get("STREET_ANIM"); LAY = {}

    def youth_(n, d_, w):
        nonlocal d
        d = d_; return youth(n, w)
    d = 0; t0 = 0
    if an:
        import ep_post as E, time
        out, *pick = an.split(":"); pick = [int(q) for q in pick[0].split(",")] if pick and pick[0] else None; os.makedirs(out, exist_ok=True)
    for name in ON:
        k = SHOTS.index(name); a, b = fr(CUTS[k]), fr(CUTS[k + 1]); todo = [b - a - 1 if name != "st_wide" else 0] if not an else [i - a for i in range(a, b) if (pick is None or i in pick) and not os.path.exists(os.path.join(out, "c%04d.png" % i))]; t0 = N0 + CUTS[k]
        if not todo:
            continue
        A.clear(); t0 = N0 + a / 15; SH[name](None, 0, 0); LAY = dict(layout=os.path.join(out, "layout%d.json" % k)) if an else {}
        if an and k in (1, 2) and "w" not in A:                              # the camera hangs on the first drawing of the shot, also after a restart
            g["DRY"] = True; SH[name](0, 0, 0); g["DRY"] = False
        for n in todo:
            T0 = time.time() if an else 0; SH[name](n, n / max(1, b - a - 1), n / 15)
            if an:
                T1 = time.time(); pre = os.path.join(g["OD"], name); dst = os.path.join(out, "c%04d.png" % (a + n)); E.draw(pre, dst + ".tmp.png"); os.replace(dst + ".tmp.png", dst); print("FRAME", a + n, name, "render %.1f post %.1f" % (T1 - T0, time.time() - T1), flush=True)
        for c in CT:                                                         # the borrowed uniform and dress go back
            hide(c); [o.data.materials.__setitem__(q, MAT0[c.name, q]) for o in c.children if "suit" in o.name for q in range(len(o.data.materials))]
        clear(); wipe("crate", "crt_", "gd_", "cuff", "half", "case", "hinge", "piv", "keep")


N0 = 14.92                                                                   # narr1: "In this city" ... "your whole life."
CUTS = [q - N0 for q in (14.92, 16.55, 18.22, 20.68, 22.54, 24.58, 26.75, 29.10)]


def fr(t):
    return int(round(t * 15))


def pop(n, t):
    """size of a number that jumps out t seconds into the shot"""
    k = n - fr(t); return 0 if k < 0 else (.45, 1.36, 1.18, .93, 1.02)[k] if k < 5 else 1.0


def sst(t, a, b):
    x = min(1, max(0, (t - a) / (b - a))); return x * x * (3 - 2 * x)


TX, TY, TZ = 0.0, 84.6, 26.4                                                  # the terrace juts out of the tower over the avenue


def terrace(j):
    fl, gold, st, cr = M("#d8c4b0", shade="#8c7498", blotch=.3), bpy.data.materials["h_gold"], M("#efe2d0", shade="#a48cac"), K.paint("vip", "#a83250", "#5a1c48", at=.3, blotch=.12, bscale=3)
    box("tf", (TX, TY + 3.6, TZ - .15), (11, 8, .3), fl); [box("tj", (TX - 5.4 + 1.2 * k, TY + 3.6, TZ + .004), (.03, 8, .004), M("#a08a94")) for k in range(10)]; box("te", (TX, TY - .42, TZ - .12), (11.3, .3, .5), st)
    for k in range(10):
        box("tp", (TX - 5.4 + 1.2 * k, TY - .22, TZ + .52), (.055, .055, 1.04), gold)
    box("tr", (TX, TY - .22, TZ + 1.06), (11, .11, .06), gold, bev=.015); [box("tr2", (TX, TY - .22, TZ + z), (11, .03, .03), gold) for z in (.12, .36, .60, .84)]
    cyl("tb", (TX + 1.55, TY + .75, TZ + .70), .34, .04, st, n=28); cyl("tl", (TX + 1.55, TY + .75, TZ + .35), .035, .70, gold, n=12); cyl("tl2", (TX + 1.55, TY + .75, TZ + .02), .22, .03, gold, n=24)
    lathe("vase", [(.0, 0), (.06, .01), (.10, .10), (.07, .20), (.05, .24)], (TX + 1.68, TY + .86, TZ + .72), M("#4f7f9a"))
    for k in range(7):
        cushion("fl", (TX + 1.68 + .07 * math.cos(k), TY + .86 + .07 * math.sin(k * 1.7), TZ + 1.0 + .03 * (k % 3)), (.10, .10, .09), M(("#d8506a", "#f0b8b0")[k % 2]), n=6)
    lathe("pot", [(.0, 0), (.20, 0), (.30, .42), (.33, .46), (.27, .46), (.0, .40)], (TX + 2.9, TY + .45, TZ), M("#c86a4c")); t = S.cloud("bush", (TX + 2.9, TY + .45, TZ + .72), .42, 12, M("#5a9a58", shade="#2f5f6a", blotch=.6, bscale=4, mix2="#86b85e"), random.Random(5), .9, (.5, .5, .8))
    su = next(o for o in j.children if "suit" in o.name); [su.data.materials.__setitem__(q, cr) for q in range(len(su.data.materials))]


def gear(j, m_):
    navy, dk, br = m_; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); hd = next(o for o in j.children if o.name.endswith("_hair")); e = hd.evaluated_get(dg); pts = np.array([tuple(e.matrix_world @ v.co) for v in e.data.vertices]); hb, ht = P.bone_w(j, "head"), P.bone_w(j, "head", True)
    f = (j.matrix_world.to_3x3() @ (j.pose.bones["head"].matrix.to_3x3() @ j.data.bones["head"].matrix_local.to_3x3().inverted()) @ Vector((0, 0, 1))); base = P.fwd(math.degrees(j.rotation_euler.z)); Q = j.pose.bones["head"].matrix @ j.data.bones["head"].matrix_local.inverted(); u = (j.matrix_world.to_3x3() @ Q.to_3x3() @ (j.matrix_world.to_3x3().inverted() @ up)).normalized(); f = (j.matrix_world.to_3x3() @ Q.to_3x3() @ (j.matrix_world.to_3x3().inverted() @ base)).normalized(); s = f.cross(u); U = np.array(u); F_ = np.array(f); Sd = np.array(s)
    a, b, c = pts @ Sd, pts @ F_, pts @ U; ca, cb = (a.min() + a.max()) / 2, (b.min() + b.max()) / 2; ra, rb = (a.max() - a.min()) / 2 + .012, (b.max() - b.min()) / 2 + .014; zt = c.max(); cen = s * float(ca) + f * float(cb); B3 = Matrix((s, f, u)).transposed().to_4x4(); hide_ = hd; hide_.hide_render = False
    E_ = bpy.data.objects.new("gd_cap", None); COL.objects.link(E_); E_.matrix_world = Matrix.Translation(cen + u * float(zt)) @ B3
    def ring(nm, prof, mat):
        n = 40; vs = [(ra * k * math.cos(2 * math.pi * i / n), rb * k * math.sin(2 * math.pi * i / n) + sh, z + tl * math.sin(2 * math.pi * i / n)) for k, z, sh, tl in prof for i in range(n)]; o = smooth(mesh("gd_" + nm, vs, [(q * n + i, q * n + (i + 1) % n, (q + 1) * n + (i + 1) % n, (q + 1) * n + i) for q in range(len(prof) - 1) for i in range(n)], mat)); o.parent = E_; o.pass_index = 5; return o
    ring("band", [(.99, -.115, 0, -.012), (1.03, -.112, 0, -.012), (1.03, -.055, 0, -.008), (1.0, -.05, 0, -.008)], dk); ring("crown", [(1.0, -.055, 0, -.008), (1.10, -.02, .004, .004), (1.27, .025, .012, .012), (1.25, .043, .012, .014), (.9, .055, .01, .014), (.0, .058, .01, .010)], navy); ring("pipe", [(1.035, -.062, 0, -.008), (1.05, -.057, 0, -.008), (1.035, -.052, 0, -.008)], br)
    n = 18; vs = []
    for k in range(n + 1):                                                   # the peak
        t = R(28 + 124 * k / n); vs += [(ra * 1.0 * math.cos(t), rb * 1.0 * math.sin(t), -.105 - .010 * math.sin(t)), (ra * 1.03 * math.cos(t), (rb + .068 * math.sin((t - R(28)) / R(124) * math.pi) ** .7) * math.sin(t) + .0, -.122 - .030 * math.sin((t - R(28)) / R(124) * math.pi))]
    pk = mesh("gd_peak", vs, [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(n)], dk); so = pk.modifiers.new("s", "SOLIDIFY"); so.thickness = .006; pk.parent = E_; pk.pass_index = 5
    bd = cyl("gd_bdg", (0, rb * 1.10 + .006, -.012), .024, .008, br, (R(80), 0, 0), n=6); bd.parent = E_; bd.pass_index = 5
    # belt round the waist, badge and radio on the chest: measured on the posed clothes
    su = next(o for o in j.children if "suit" in o.name); es = su.evaluated_get(dg); V_ = np.array([tuple(es.matrix_world @ v.co) for v in es.data.vertices]); hz = P.bone_w(j, "upperleg01.L").z + .115; w = V_[np.abs(V_[:, 2] - hz) < .05]; c0 = np.array(P.bone_w(j, "spine05"))[:2]; w = w[np.hypot(*(w[:, :2] - c0).T) < .26]; ang = np.arctan2(w[:, 1] - c0[1], w[:, 0] - c0[0]); rr = np.hypot(*(w[:, :2] - c0).T); n = 48; rad = np.array([max([.10] + list(rr[np.abs((ang - t + math.pi) % (2 * math.pi) - math.pi) < .22])) for t in np.linspace(-math.pi, math.pi, n, endpoint=False)]); rad = np.array([rad[[(i + d) % n for d in range(-2, 3)]].mean() for i in range(n)]) + .012
    vs = [(c0[0] + (rad[i] + dr) * math.cos(-math.pi + 2 * math.pi * i / n), c0[1] + (rad[i] + dr) * math.sin(-math.pi + 2 * math.pi * i / n), hz + z) for z, dr in ((-.027, -.01), (-.027, .004), (.027, .004), (.027, -.01)) for i in range(n)]; o = smooth(mesh("gd_belt", vs, [(q * n + i, q * n + (i + 1) % n, (q + 1) * n + (i + 1) % n, (q + 1) * n + i) for q in range(3) for i in range(n)], dk)); o.pass_index = 5
    yaw = math.degrees(j.rotation_euler.z); fw, sd = P.fwd(yaw), P.side_r(yaw); at = lambda v, off: c0 + (lambda t: np.array([math.cos(t), math.sin(t)]) * (rad[int(round((t + math.pi) / (2 * math.pi) * n)) % n] + off))(math.atan2(v.y, v.x))
    p = at(fw, .008); q = box("gd_buckle", (p[0], p[1], hz), (.055, .012, .044), br, (0, 0, R(yaw)), bev=.004); q.pass_index = 5
    p = at(-sd + fw * .1, .03); q = cyl("gd_baton", (p[0], p[1], hz - .20), .017, .46, dk, (R(5), R(4), 0), n=14); q.pass_index = 5
    for sg, z, sz, mt in ((-1, -.17, (.05, .012, .055), br), (1, -.16, (.06, .022, .09), dk)):
        a_ = P.bone_w(j, "upperarm01.L").lerp(P.bone_w(j, "upperarm01.R"), .5) + up * z + sd * sg * .095; d_, nrm, hit = None, None, None; hits = [np.dot(v - np.array(a_), np.array(fw)) for v in V_ if abs(np.dot(v - np.array(a_), np.array(sd))) < .03 and abs(v[2] - a_.z) < .03]; k = max(hits) if hits else .14; q = box("gd_pin", a_ + fw * (k + .008), sz, mt, (R(-8), 0, R(yaw)), bev=.004); q.pass_index = 5


def gates():
    """a wall across the avenue with three doors; the number decides which one you may use"""
    Y = 18.4; W_, D, gold = M("#c9b6a4", shade="#7c6890", blotch=.35, bscale=.8), M("#7c7486", shade="#463e62", blotch=.4), bpy.data.materials["h_gold"]; X = [(-7.2, -4.75, 6.4), (-3.05, -.95, 6.4), (1.65, 2.45, 6.4), (5.55, 7.2, 6.4)]
    for a, b, h in X:
        box("gw", ((a + b) / 2, Y, h / 2), (b - a, 1.0, h), W_); box("gp", ((a + b) / 2, Y - .52, .35), (b - a, .12, .7), D)
    for a, b, z in ((-4.75, -3.05, 2.35), (-.95, 1.65, 3.2), (2.45, 5.55, 4.6)):
        box("gl", ((a + b) / 2, Y, (z + 6.4) / 2), (b - a, 1.0, 6.4 - z), W_)
    box("gc", (0, Y, 6.55), (14.6, 1.3, .35), D); box("gc2", (0, Y - .1, 6.25), (14.4, 1.2, .14), W_)
    [box("gm", (-7 + k * .8, Y, 6.95), (.42, .9, .5), W_) for k in range(18)]
    for a, b, z, m, t in ((-4.75, -3.05, 2.35, D, .10), (-.95, 1.65, 3.2, M("#4f7ea8", shade="#34507c"), .14), (2.45, 5.55, 4.6, gold, .24)):
        [box("gj", (x, Y - .5, z / 2), (t, .16, z), m, bev=.02) for x in (a, b)]; box("gt", ((a + b) / 2, Y - .5, z), (b - a + t, .16, t), m, bev=.02)
    for x, z, w, h, txt, bg, fg, sz in ((-3.9, 3.15, 2.5, 1.15, "1-99", "#4c4658", "#f2ecf6", .86), (.35, 4.1, 3.5, 1.15, "100-999", "#24507e", "#f0f8ff", .82), (4.0, 5.55, 3.4, 1.25, "1,000+", "#8c2338", "#ffe28a", .92)):
        box("gs", (x, Y - .60, z), (w, .10, h), M(bg), bev=.03); cu = bpy.data.curves.new("gt", "FONT"); cu.font = bpy.data.fonts.load("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", check_existing=True); cu.body = txt; cu.size = sz; cu.align_x = cu.align_y = "CENTER"; cu.extrude = .015; cu.materials.append(K.flat("gt" + txt, fg)); o = bpy.data.objects.new("gtx", cu); COL.objects.link(o); o["noink"] = 1; o.visible_shadow = False; o.location = (x, Y - .68, z); o.rotation_euler = (R(90), 0, 0)
    mesh("carpet", [(3.1, -12, .012), (4.9, -12, .012), (4.9, Y + 3, .012), (3.1, Y + 3, .012)], tris(4), M("#b8324a", shade="#6c1f48", blotch=.15)); [mesh("cedge", [(x, -12, .014), (x + .09, -12, .014), (x + .09, Y + 3, .014), (x, Y + 3, .014)], tris(4), gold) for x in (3.1, 4.81)]
    for x in (2.75, 5.25):
        for k in range(8):
            y = Y - 2 - k * 2.4; lathe("post", [(.16, 0), (.16, .03), (.03, .06), (.03, .95), (.06, 1.0), (.0, 1.06)], (x, y, 0), gold, 16)
            if k:
                tube("rope", [(x, y + 2.4 * q / 12, .92 - .22 * math.sin(math.pi * q / 12)) for q in range(13)], .028, M("#a02c48"))
    for x in (-4.75, -2.85):                                                 # a plain fence squeezes the queue
        [cyl("fp", (x, Y - 1.6 - 1.6 * k, .5), .035, 1.0, D, n=8) for k in range(11)]; [tube("fr", [(x, Y - 1.6, z), (x, Y - 17.6, z)], .025, D) for z in (.5, .98)]


def untwist(hero, sd="L"):
    """the turn of the hand is shared out along the forearm, so that the skin does not wring at the wrist"""
    bpy.context.view_layer.update(); w = P.bone_w; fi = ((w(hero, "finger3-1." + sd) + w(hero, "finger4-1." + sd)) / 2 - w(hero, "wrist." + sd)).normalized(); th = (w(hero, "finger2-1." + sd) - w(hero, "finger5-1." + sd)).normalized(); r = hero.pose.bones["wrist." + sd].matrix_basis.to_quaternion(); a = 2 * math.atan2(r.y, r.w); a = (a + math.pi) % (2 * math.pi) - math.pi
    for n, k in (("lowerarm01.", .30), ("lowerarm02.", .40)):
        b = hero.pose.bones[n + sd]; b.matrix_basis = b.matrix_basis @ Matrix.Rotation(a * k, 4, "Y")
    bpy.context.view_layer.update(); S.aim_hand(hero, sd, fi, th); bpy.context.view_layer.update(); print("TWIST", round(math.degrees(a)))
