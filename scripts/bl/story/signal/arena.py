"""The tournament arena: a round floor in two halves (so that it can break), stands full of people, banners, a big board"""
from stage import *
from hall_set import sit, bake_uv, inst
from room_set import sheet, tube
from street_set import grab, stand_pose, walk_pose, NPH
AR = {}; RAD = 13.0
EX = {"laugh": [("happy", "laugh", "up"), ("open", "laugh", "up"), ("half", "laugh", "calm")], "gasp": [("wide", "o", "up"), ("wide", "o", "up"), ("wide", "a", "up")], "flat": [("open", "flat", "calm"), ("wide", "flat", "up"), ("open", "frown", "calm")]}


def jag(y):
    """the line along which the floor will break (x as a function of y)"""
    return .55 * math.sin(y * 1.1) + .35 * math.sin(y * 2.7 + 1) + .22 * math.sin(y * 6.1 + 2)


def people(moods, near=()):
    """light seated people, for every mood two phases"""
    AR["near"] = {}
    for mood in moods:
        L = []
        for i in range(1, 8):
            r = CT[i]; hide(r, False); kd = {"laugh": ("belly", "slap", "point"), "gasp": ("watch", "lean", "watch"), "flat": ("watch", "lean", "watch")}[mood]
            for k in range(2):
                e, mo, br = EX[mood][(i + k) % 3]; f0 = bpy.data.materials["ct%d_face" % i]; f1 = f0.copy(); next(n for n in f1.node_tree.nodes if n.type == "TEX_IMAGE").image = bpy.data.images.load(pface(TMPD, SPEC[i], eyes=e, mouth=mo, brows=br, look=(0, 0)), check_existing=True); V_ = []
                for ph in ((0, 1) if mood == "laugh" else (0,)):
                    sit(r, kd[(i + k) % 3], i + k, ph); V_.append(bake_uv(r, "au", {f0.name: f1}, .13)); mood in near and AR["near"].__setitem__(V_[-1].name, bake_uv(r, "an", {f0.name: f1}, .75))
                L.append((V_, Vector(max(V_[0].vertices, key=lambda v: v.co.z).co)))
            hide(r)
        AR[mood] = L


def build_arena(moods=("laugh",), dense=1.0):
    s_ = sun((.50, .66, -.70), 3.6); s_.data.angle = .006; ns = lambda o: (setattr(o, "visible_shadow", False), o)[1]; gold = K.paint("h_gold", "#f2b84a", "#a8683e", at=.3, hi="#fff0b0", hi_at=.86); sand, rim, wall, dk, step = M("#dcb98e", shade="#96708a", blotch=.55, bscale=.35, mix2="#e8caa0", rough_edge=.03), M("#c98a62", shade="#7c4c66", blotch=.3), M("#b86a58", shade="#6c3a5c", blotch=.35, bscale=.8), M("#5a3a5c", shade="#38244a"), M("#d8bca4", shade="#8c7096", blotch=.3)
    H = AR["half"] = [bpy.data.objects.new("half%d" % k, None) for k in (0, 1)]; [COL.objects.link(o) for o in H]; ys = np.linspace(-RAD, RAD, 90); AR["aud"] = []; r = random.Random(4)
    for k, sg in ((0, -1), (1, 1)):                                          # floor halves: thick plates with a broken edge
        vs, fs = [], []; edge = [(jag(y), y) for y in ys]; arc = [(sg * RAD * math.cos(a), RAD * math.sin(a)) for a in np.linspace(math.pi / 2, -math.pi / 2, 60)]; ring = edge + arc[1:-1]; n = len(ring); vs = [(x, y, 0) for x, y in ring] + [(x - sg * 0 + sg * (.25 + .3 * abs(math.sin(5 * y))) * (i < len(edge)), y, -3.2) for i, (x, y) in enumerate(ring)]
        o = mesh("plate", vs, [tuple(range(n)) if sg < 0 else tuple(range(n))[::-1]], sand); o.parent = H[k]; q = mesh("plate_e", vs, [(i, i + 1, n + i + 1, n + i) for i in range(len(edge) - 1)], M("#a8705c", shade="#5c3458", blotch=.6, bscale=1.0)); q.parent = H[k]
        for rr in (4.2, 8.4):                                                # circles drawn on the sand
            A = [a for a in np.linspace(-math.pi / 2, math.pi / 2, 80) if sg * (sg * rr * math.cos(a) - jag(rr * math.sin(a))) > .02]; c = mesh("ring", [(sg * (rr + d) * math.cos(a), (rr + d) * math.sin(a), .006) for a in A for d in (0, .14)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(A) - 1)], M("#f2e2c4", shade="#a88ca0")); c.parent = H[k]
    AR["cut"] = [o for o in bpy.data.objects if o.name.split(".")[0] in ("plate", "plate_e", "ring")]; A = np.linspace(0, 2 * math.pi, 121)[:-1]; AR["whole"] = [mesh("wholef", [(RAD * math.cos(a), RAD * math.sin(a), 0) for a in A], [tuple(range(120))], sand)] + [mesh("wholer", [((rr + d) * math.cos(a), (rr + d) * math.sin(a), .006) for a in A for d in (0, .14)], [(2 * i, 2 * i + 1, (2 * i + 3) % 240, (2 * i + 2) % 240) for i in range(120)], bpy.data.materials[AR["cut"][-1].data.materials[0].name]) for rr in (4.2, 8.4)]
    before = set(bpy.data.objects)
    def ring_(prof, mat, a0, a1, n=90, name="st"):
        A = np.linspace(R(a0), R(a1), n); m = len(prof); return mesh(name, [(q * math.cos(a), q * math.sin(a), z) for a in A for q, z in prof], [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(n - 1) for j in range(m - 1)], mat)
    for k, (a0, a1) in enumerate(((90, 270), (-90, 90))):
        L = [ring_([(RAD, -3), (RAD, 2.5), (RAD + .35, 2.5), (RAD + .35, 2.2)], wall, a0, a1, name="stw"), ring_([(RAD - .03, 2.18), (RAD - .03, 2.40)], gold, a0, a1, name="stg"), ring_([(RAD + 11.6, 7.7), (RAD + 11.6, 12.5), (RAD + 12.2, 12.5)], wall, a0, a1, name="stb")]; pr = [(RAD + .35, 1.8)]
        for i in range(9):
            pr += [(RAD + .9 + 1.18 * i, 1.8 + .66 * i), (RAD + .9 + 1.18 * i, 1.8 + .66 * (i + 1))]
        pr.append((RAD + 11.7, 7.75)); L.append(ring_(pr, step, a0, a1)); riser = M("#a87c80", shade="#64466e"); L += [ring_([(RAD + .885 + 1.18 * i, 1.8 + .66 * i), (RAD + .885 + 1.18 * i, 1.8 + .66 * (i + 1) - .07)], riser, a0, a1) for i in range(9)]
        for q in range(9):                                                   # arches and flags on top
            a = R(a0 + 10 + 20 * q); c = Vector((math.cos(a), math.sin(a), 0)) * (RAD + 11.5); p = cyl("stp", (c.x, c.y, 11.4), .13, 7.6, dk, n=10); L.append(p); col = ("#b02a44", "#2f5f86", "#d8932e")[(q + k) % 3]
            L.append(sheet("stf", lambda u, v, c=c, a=a, q=q: (c.x - math.sin(a) * (.1 + 2.3 * u), c.y + math.cos(a) * (.1 + 2.3 * u), 13.4 + 1.5 * v + .16 * math.sin(u * 6 + q)), 12, 4, M(col, blotch=.12), .02))
        for i in range(9):
            rad = RAD + 1.55 + 1.18 * i; n = int(math.pi * rad / .74)
            for j in range(n):
                if r.random() > dense * .93:
                    continue
                a = R(a0) + math.pi * (j + .5 + r.uniform(-.1, .1)) / n; o = bpy.data.objects.new("aud", None if False else bpy.data.meshes.new("e") if False else AR[moods[0]][0][0][0]); COL.objects.link(o); o.location = (rad * math.cos(a), rad * math.sin(a), 1.8 + .66 * (i + 1) - .42); rz = math.degrees(a) - 90; o.rotation_euler = (0, 0, R(rz)); o.parent = H[k]; o.visible_shadow = False; AR["aud"].append((o, r.randrange(14), r.random(), i, o.location.copy(), R(rz)))
        for o in L:
            o.parent = H[k]
    for a, w in ((90, 1.9), (270, 1.9)):                                     # two gates for the fighters
        c, s = math.cos(R(a)), math.sin(R(a)); g_ = box("gate", (0, s * (RAD - .04), 1.12), (2 * w, .16, 2.24), dk, bev=.05); g_.parent = H[1]; [setattr(cyl("gb", (x, s * (RAD - .16), 1.1), .05, 2.2, M("#8a8098", shade="#4c466c"), n=10), "parent", H[1]) for x in np.linspace(-w + .3, w - .3, 8)]
    AR["dust"] = Rubble(46, M("#f0dcc0", shade="#b89aa0"), .55, "dust", 3, True); AR["rub"] = Rubble(60, M("#c08a68", shade="#744860"), .30, "rub", 5); AR["n"] = len(AR["aud"]); print("AUDIENCE", AR["n"], flush=True); broken(0)


def crowd_act(t, mood="laugh", energy=1.0, near=None):
    L = AR[mood]
    for o, i, q, row, loc, rz in AR["aud"]:
        V_, _ = L[i]; b = t * (3.2 + 1.2 * q) + q * 7; me = V_[int(b * 2) % len(V_)] if energy > .2 else V_[0]
        if near and row < 5 and (loc - near).length < 5.5:
            me = AR["near"].get(me.name, me)
        if o.data is not me:
            o.data = me
        o.location = loc + up * (.05 * energy * abs(math.sin(b * math.pi)) if mood == "laugh" else 0); o.rotation_euler = (R(1.4 * math.sin(t * 1.4 + 9 * q)), R(1.6 * math.sin(t * 1.1 + 5 * q)), rz + R(3 * math.sin(t * .9 + 7 * q)))


def broken(k):
    """k 0..1: the two halves of the arena fall apart"""
    [setattr(o, "hide_render", k > 0) for o in AR["whole"]]; [setattr(o, "hide_render", k <= 0) for o in AR["cut"]]
    for h, sg in zip(AR["half"], (-1, 1)):
        h.rotation_euler = (0, R(sg * 9 * k), R(sg * 1.2 * k)); h.location = (sg * 1.25 * k, 0, -.55 * k)
    bpy.context.view_layer.update()


def guard(rig, pos, yaw, t, headw=1.0, big=1.0, low=0.0, turn=0):
    """a fighter bouncing on his toes, fists up"""
    b = .5 + .5 * math.sin(t * 9); d = {}; [P.fist(d, q) for q in "LR"]; d.update({"upperleg01__L": (-30 - 7 * b - low, 0, -8), "lowerleg01__L": (38 + 12 * b + low, 0, 0), "upperleg01__R": (8 - 5 * b - low * .3, 0, 10), "lowerleg01__R": (28 + 12 * b + low, 0, 0), "foot__R": (-10, 0, 0), "foot__L": (-6, 0, 0), "spine05": (9 + low * .3, 0, 0), "spine03": (7, 0, -10), "head": (-8, 0, 8)}); pose(rig, pos, yaw, d, None, headw=headw, floor=pos[2]); f, s = P.fwd(yaw), P.side_r(yaw); F.hand_ik(rig, {sd: (P.bone_w(rig, "upperarm01." + sd) + (f * (.27 if sd == "R" else .38) + up * (-.045 + .03 * b) - s * g * .055) * big, P.bone_w(rig, "upperarm01." + sd) + (s * g * .12 - up * 1.0 + f * .1) * big) for sd, g in (("R", 1), ("L", -1))}); 
    if turn:
        S.turn(rig, "head", Matrix.Rotation(R(turn), 3, "Z"))
    bpy.context.view_layer.update(); return f, s


def flurry_t(ph):
    """count of punches -> moment of the recording; n + .5 = the n-th fist is all the way out"""
    import runner
    H_ = [h for h, _ in runner.CLIPS["six"]["hits"]]; k = [(-.5, 0)]
    for n, h in enumerate(H_):
        k += [(n + .22, h - .16), (n + .5, h - .005), (n + .75, h + .05)]                             # slow back, quick out, and the arm stays out for a moment
    k.append((6.5, H_[-1] + .55))
    for (a, x), (b, y) in zip(k, k[1:]):
        if ph <= b:
            return x + (y - x) * max(0, (ph - a) / (b - a))
    return k[-1][1]


def flurry(rig, pos, yaw, ph, aim_=None, big=1.0, headw=1.0):
    """a real man hitting right, left, right with all his strength (recorded). -> the ways of both fists in the last moment"""
    W_ = {"R": [], "L": []}
    for dt in (.24, .16, .08, 0):
        boxer(rig, pos, yaw, "six", flurry_t(ph - dt), headw, pos[2]); [W_[c].append(P.bone_w(rig, "wrist." + c, True)) for c in "RL"]
    n = max(0, min(5, int(ph))); w = max(0, 1 - abs(ph - n - .6) / .34); sd = "R" if n % 2 == 0 else "L"
    for c in "RL":
        rig.pose.bones["wrist." + c].scale = (1 + .38 * w,) * 3 if c == sd else (1, 1, 1)                  # the hand that hits is drawn bigger, as a painter would do it
    bpy.context.view_layer.update(); return W_
