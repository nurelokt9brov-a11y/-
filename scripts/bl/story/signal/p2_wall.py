"""Part 2, 34.95 - 39.75 s: the weak walk out through the great wall, then the doors shut"""
from p2_law import *
Y = 27.0; LOW = (12, 40, 27, 9, 35, 18, 44, 30, 22, 48)


def build(need):
    common(True); wipe("banner", "wire", "bt"); W_, D, gold = M("#b9a89c", shade="#6c5c86", blotch=.35, bscale=.5), M("#5e5a74", shade="#36325a", blotch=.3), bpy.data.materials["h_gold"]; HW, HH, OW, OH = 15, 24, 3.6, 7.6
    def wall():
        r = random.Random(3); z = 0; i = 0                                   # big cut stones
        while z < HH:
            h = 1.9; x = -HW - (i % 2) * 1.3
            while x < HW:
                w = r.uniform(2.3, 3.4); a, b = x, x + w; x = b
                if z < OH and b > -OW and a < OW:                            # leave the gateway open
                    if a < -OW: b = -OW
                    elif b > OW: a = OW
                    else: continue
                box("ws", ((a + b) / 2, Y + .8 + r.uniform(-.06, .06), z + h / 2), (b - a - .05, 1.6, h - .05), W_, bev=.05)
            z += h; i += 1
        for sg in (-1, 1):
            box("jb", (sg * (OW + .25), Y - .15, OH / 2), (.6, .7, OH), D, bev=.05); box("butt", (sg * 6.4, Y - .8, 9), (1.8, 2.4, 18), W_, bev=.08); box("butt2", (sg * 6.4, Y - .9, 18.3), (2.2, 2.8, .7), D, bev=.05)
        box("lt", (0, Y - .15, OH + .3), (2 * OW + 1.1, .7, .6), D, bev=.05); [box("cr", (-HW + k * 1.6, Y + .6, HH + .6), (.9, 1.6, 1.2), W_, bev=.04) for k in range(20)]
    o = bpy.data.objects.new("wall", grab(wall, "wall")); COL.objects.link(o); mesh("waste", [(-40, Y + 1.6, .0), (40, Y + 1.6, .0), (40, 110, .0), (-40, 110, .0)], [(0, 1, 2, 3)], M("#8a6a6a", shade="#54405c", blotch=.6, bscale=.3))
    for o in [o for o in COL.objects if o.name.startswith(("set", "tower")) and o.location.y > Y - 3]:                                  # nothing of the city stands behind the wall
        bpy.data.objects.remove(o, do_unlink=True)
    mesh("fog", [(-30, Y + 46, -1), (30, Y + 46, -1), (30, Y + 46, 40), (-30, Y + 46, 40)], [(0, 1, 2, 3)], K.flat("fogm", "#c87a5c")); [setattr(rock_((x, Y + d, 0), s, i), "visible_shadow", False) for i, (x, d, s) in enumerate(((-3.4, 14, 1.3), (2.9, 20, 1.9), (-1.8, 30, 2.6), (4.8, 34, 4)))]
    G_["doors"] = []
    for sg in (-1, 1):
        before = set(bpy.data.objects); w = OW; box("dr", (0, 0, OH / 2), (w, .34, OH), D, bev=.04); [box("dr2", (0, -.20, z), (w - .1, .12, .34), M("#8a8098", shade="#4c466c"), bev=.03) for z in (.5, 2.6, 4.8, 7.0)]; [cyl("riv", (x, -.28, z), .07, .06, gold, (R(90), 0, 0), 10) for z in (.5, 2.6, 4.8, 7.0) for x in (-1.4, -.7, 0, .7, 1.4)]; me = fuse([o for o in bpy.data.objects if o not in before], "door"); o = bpy.data.objects.new("door", me); COL.objects.link(o); o["sg"] = sg; G_["doors"].append(o)
    p = os.path.join(TMPD, "days.png"); im = Image.new("RGB", (1100, 340), "#2a1838"); wrap(im, "30 DAYS", 170, 230, "#ff5a5a"); im.save(p); box("sgb", (0, Y - .55, OH + 2.0), (6.6, .3, 2.3), M("#3a3a58", shade="#24223e"), bev=.06); s = pic_panel("scr", 6.2, 1.92, pic_mat("days", p)); s.location = (0, Y - .72, OH + 2.0); G_["fk"] = Folk(SPX + "/folk/w", ("slump",)); r = random.Random(6)
    for i in range(46):                                                      # two by two, no end
        w = i // 2; ST.walker(1 + (i * 3 + w) % 7, -.95 + 1.9 * (i % 2) + r.uniform(-.3, .3), Y + 9 - w * 1.55 + r.uniform(-.25, .25), 180 + r.uniform(-3, 3), str(LOW[(i * 7 + w) % 10]), r.randrange(NPH), "slump", False, r.uniform(.94, 1.04) * (.74 if i % 9 == 4 else 1))
    G_["bear"] = teddy((.40, Y - 5.7, 0)); [setattr(o, "hide_render", True) for o in G_["bear"]]


def rock_(c, r, seed):
    from p2_quarry import rock
    return rock("rk", c, r, M("#7a5a62", shade="#4c3856"), seed + 40, 3)


def teddy(c):
    """a toy bear left sitting on the road, it looks to the camera"""
    b, l, k = M("#c08a54", shade="#7c5058"), M("#e6c69a", shade="#a88a80"), K.flat("bear_k", "#241828"); L = []; K_ = 1.25; T_ = Matrix.Rotation(R(-14), 3, "Z")
    for (x, y, z), s, m in (((0, 0, .13), (.105, .09, .13), b), ((0, -.055, .12), (.066, .05, .085), l), ((0, -.02, .325), (.098, .088, .088), b), ((.078, -.005, .400), (.034, .020, .034), b), ((-.078, -.005, .400), (.034, .020, .034), b), ((0, -.095, .302), (.042, .034, .032), l), ((0, -.128, .315), (.014, .008, .010), k), ((.036, -.098, .345), (.010, .007, .012), k), ((-.036, -.098, .345), (.010, .007, .012), k),
                         ((.075, -.13, .045), (.046, .10, .044), b), ((-.075, -.13, .045), (.046, .10, .044), b), ((.075, -.225, .05), (.030, .012, .032), l), ((-.075, -.225, .05), (.030, .012, .032), l), ((.115, -.045, .155), (.034, .040, .078), b), ((-.115, -.045, .155), (.034, .040, .078), b)):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, location=Vector(c) + T_ @ Vector((x, y, z)) * K_); o = bpy.context.object; o.scale = Vector(s) * K_; o.rotation_euler = (0, 0, R(-14)); o.data.materials.append(m); [setattr(p, "use_smooth", True) for p in o.data.polygons]; [q.objects.unlink(o) for q in list(o.users_collection)]; COL.objects.link(o); o.pass_index = 5; L.append(o)
    return L


def step(n):
    out = []
    for q, w in enumerate(ST.WALK):
        me, tp = G_["fk"].get(w["i"], "slump", (w["k0"] + n) % NPH, False); w["o"].data = me; w["o"].location = w["p"] + P.fwd(w["yaw"]) * (GAIT["slump"] * w["s"] / NPH * n); out.append((w["o"], tp, w["num"], q))
    bpy.context.view_layer.update(); return [(o.matrix_world @ t, num, q) for o, t, num, q in out if not o.hide_render and o.location.y < Y]


def doors(k):
    for o in G_["doors"]:
        o.location = (o["sg"] * (1.8 + 3.75 * (1 - k)), Y + 1.0, 0)


def leave(q):
    doors(0); [setattr(o, "hide_render", True) for o in G_["bear"]]; [setattr(w["o"], "hide_render", False) for w in ST.WALK]; return dict(cam=((-2.6 + .3 * q.d, 6.0 + 1.3 * q.d, 3.3 + .5 * q.d), (.25, Y, 4.6 + .5 * q.d), -1.0, 21), nums=step(q.f), ink=.65)


def shut(q):
    """nobody is left on this side, only the toy; the doors close"""
    t = q.t; k = ss(t, 37.75, 38.75) ; hit = math.exp(-max(0, t - 38.75) * 7) * (t >= 38.75); doors(k)
    for w in ST.WALK:
        w["o"].hide_render = True
    vis = [w for w in ST.WALK[:12]]
    for i, w in enumerate(vis):
        w["o"].hide_render = False
    step(q.f - 30); [setattr(o, "hide_render", False) for o in G_["bear"]]; 
    for i, w in enumerate(vis):
        w["o"].location.y += 1.8
    return dict(cam=((.10 + .1 * q.d, Y - 8.6 + .3 * q.d, .52), (.25, Y, 2.0 - .2 * q.d), 1.5, 24), nums=[], ink=.8, shake=.05 * hit)


def old_road(q):
    """old photograph 1 (for the Champion's file): a man seen from behind before the gate, zero over his head"""
    doors(0); [setattr(w["o"], "hide_render", True) for w in ST.WALK]; [setattr(o, "hide_render", True) for o in G_["bear"]]; m = CT[4]; show(m); stand_pose(m, 1, (0, Y - 7, 0), 180, headw=1.0, kind="wait"); return dict(cam=((-.9, Y - 11.4, 1.25), (.15, Y, 3.0), 0, 26), nums=[(top(m), "0", 10000)], ink=.8)


def old_out(q):
    """old photograph 2: the doors are shut and he stands outside"""
    doors(1); [setattr(w["o"], "hide_render", True) for w in ST.WALK]; [setattr(o, "hide_render", True) for o in G_["bear"]]; m = CT[4]; show(m); stand_pose(m, 0, (1.3, Y + 9, 0), 0, headw=1.0, kind="wait", hp=14); return dict(cam=((-1.6, Y + 19, 1.3), (.3, Y, 5.4), 0, 24), nums=[(top(m), "0", 3)], ink=.7)


SHOTS = [(34.95, None, leave), (37.65, None, shut), (90, None, old_road), (91, None, old_out)]; END = 92; FILM = 39.75
