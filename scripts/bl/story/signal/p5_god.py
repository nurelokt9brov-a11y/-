"""the hero awakened: the burning 0 behind his back, light in the cracks of his skin, a headband like a cape"""
from p5_giant import *
GLOW = {}


def turnw(n, a, ax):
    S.turn(hero, n, Matrix.Rotation(R(a), 3, ax))


def robe(t):
    """black and gold instead of the T-shirt"""
    for n, k in (("he_shirt", (.13, .10, .20)), ("he_pants", (.55, .45, .75))):
        nt = bpy.data.materials[n].node_tree
        if "robe" not in nt.nodes:
            e = next(x for x in nt.nodes if x.type == "EMISSION"); l = e.inputs["Color"].links[0].from_socket; v = nt.nodes.new("ShaderNodeVectorMath"); v.name = "robe"; v.operation = "MULTIPLY"; v.inputs[1].default_value = k; nt.links.new(l, v.inputs[0]); nt.links.new(v.outputs[0], e.inputs["Color"])


def raycast_body(o, d):
    best = None; dg = bpy.context.evaluated_depsgraph_get(); ob = next(c for c in hero.children_recursive if "shirt" in c.name); ev = ob.evaluated_get(dg); mi = ob.matrix_world.inverted(); ok, p, n, _ = ev.ray_cast(mi @ o, (mi.to_3x3() @ d).normalized()); return ob.matrix_world @ p + (-d) * .012 if ok else None


def skirts(t, wind, f, s):
    """long tails of the coat from the belt: they open in front, stream behind him; gold runs along their edges"""
    w0 = (P.bone_w(hero, "upperleg01.L") + P.bone_w(hero, "upperleg01.R")) / 2 + up * .13; W = Vector(wind); vs, fs, L = [], [], []; n = 18; m_ = 6; AZ = [(78, 128), (120, 178), (182, 240), (232, 282)]
    for ip, (a0, a1) in enumerate(AZ):
        b0 = len(vs); ed_ = ([], [])
        for i in range(n + 1):
            u = i / n
            for j in range(m_ + 1):
                a = R(a0 + (a1 - a0) * j / m_); back = -math.cos(a); o = (f * math.cos(a) * .105 + s * math.sin(a) * .150); d = o.normalized(); fl = math.sin(t * 5 - u * 5 + ip * 1.4 + j * .35) * .09 * u; p = w0 + o * (1 + .15 * u) + d * (.30 + .22 * max(0, back)) * u ** 1.4 + W * .20 * u ** 1.8 - up * (.86 + .10 * back) * u + d * fl + s * fl * .4 + up * .10 * abs(math.sin(a)) * u * u
                if i == n and j in (0, m_): p = p + up * .06
                vs.append(p); j == 0 and ed_[0].append(p + d * .006); j == m_ and ed_[1].append(p + d * .006)
        q = m_ + 1; fs += [(b0 + i * q + j, b0 + i * q + j + 1, b0 + (i + 1) * q + j + 1, b0 + (i + 1) * q + j) for i in range(n) for j in range(m_)]; hem = [v + up * .004 for v in vs[b0 + n * q:b0 + n * q + q]]
        L += [(ed_[0] + hem + ed_[1][::-1], .008, .85, 1)]
    new = "he_coat" not in alive.O; o = alive._mesh("he_coat", vs, fs, bpy.data.materials["he_shirt"], 5)
    if new:
        k = o.modifiers.new("t", "SOLIDIFY"); k.thickness = .010; k.offset = 0
    bl = [w0 + up * .01 + f * math.cos(a) * .128 + s * math.sin(a) * .172 for a in [2 * math.pi * i / 40 for i in range(41)]]; L.append((bl, .014, .9, 1)); return L


def god(t, pos, yaw, k=1.0, wind=(1.2, .6, .25), rx=.80, rz=1.12):
    """he floats at pos (his feet). -> the lines of light"""
    leap(.05 + .12 * math.sin(t * 1.3) ** 2, (0, 0, 0), yaw, cock=1); f, s = P.fwd(yaw), P.side_r(yaw); br = math.sin(t * 2.1)
    robe(t); turnw("spine03", 6 + 1.2 * br, s); turnw("neck01", -4, s); turnw("head", 2, s)
    for n_, k_ in (("spine01", 1.13),):
        b_ = hero.pose.bones.get(n_)
        if b_: b_.scale = (k_,) * 3
    hero.pose.bones["neck01"].scale = (1 / 1.13,) * 3; bpy.context.view_layer.update()
    for sd, g in (("R", 1), ("L", -1)):
        turnw("upperarm01." + sd, -g * (21 + 2 * br), f); turnw("lowerarm01." + sd, 6, s); turnw("upperleg01." + sd, g * 1.5, f)
    turnw("upperleg01.R", 13, s); turnw("lowerleg01.R", -30, s); [turnw("foot." + sd, -40, s) for sd in "LR"]; bpy.context.view_layer.update()
    lo = min(P.bone_w(hero, "foot." + s_, True).z for s_ in "LR"); hero.location += Vector(pos) + up * (.05 * math.sin(t * 1.7)) - Vector((0, 0, lo)); bpy.context.view_layer.update()
    face(hero, eyes="narrow", brows="down", smile=0, look=(0, 0)); alive.dress(t + 3, wind, long=2.8, wide=2.4); L = skirts(t, wind, f, s); ch = P.bone_w(hero, "spine01", True) + up * .10 - f * .34; r = random.Random(4)
    E = lambda a, x, z: ch + s * math.cos(a) * x + up * math.sin(a) * z
    L.append(([E(2 * math.pi * i / 90, rx, rz) for i in range(91)], .060, k, 0))                          # the 0
    for i in range(3):                                                        # a thin broken ring that turns
        a0 = t * .5 + i * 2.094; L.append(([E(a0 + 1.45 * j / 24, rx * 1.22, rz * 1.17) for j in range(25)], .012, .8 * k, 0))
    for i in range(36):                                                       # marks like on a scanner
        a = 2 * math.pi * i / 36 - t * .25; b = 1.10 if i % 3 else 1.14; L.append(([E(a, rx * 1.07, rz * 1.05), E(a, rx * b, rz * (b - .02))], .010, .75 * k, 0))
    c = P.bone_w(hero, "spine01", True) - up * .15 + f * .30; hit = [raycast_body(c + s * math.cos(a) * .050 + up * math.sin(a) * .072, -f) for a in [2 * math.pi * i / 28 for i in range(29)]]; L.append(([h for h in hit if h], .013, k, 1))      # the same 0 burns on the chest
    cam_d = Vector(GLOW["cam"]) if "cam" in GLOW else f * 5
    for sd in "LR":                                                           # cracks of light run down the arms
        A = [P.bone_w(hero, "upperarm02." + sd), P.bone_w(hero, "lowerarm01." + sd), P.bone_w(hero, "wrist." + sd), P.bone_w(hero, "finger3-1." + sd)]; pts = []; q = []
        for i in range(19):
            u = i / 18 * 3; j = min(2, int(u)); c = A[j].lerp(A[j + 1], u - j); d = (cam_d - c).normalized(); ax = (A[j + 1] - A[j]).normalized(); w = d.cross(ax).normalized(); o = r.uniform(-1, 1) * .020 * (1 - .5 * i / 18); pts.append(c + d * (.052 - .016 * u / 3 * 2) + w * o)
            if i % 4 == 2:
                q.append([pts[-1]] + [pts[-1] + w * r.choice((-1, 1)) * .012 * m_ + ax * .016 * m_ for m_ in (1, 2)])
        L.append((pts[3:], .010, k, 1)); L += [(x, .005, .9 * k, 1) for x in q[1:]]
    hd = bpy.data.objects["kai_head"]; m = hd.matrix_world; R0 = max(v.co.length for v in hd.data.vertices)
    for g in (-1, 1):                                                         # the eyes
        a = 360 * 140 / H3.FW; e = -.06 * 180 - 180 * 54 / H3.FH; c = m @ (alive._dir(g * a, e) * R0 * 1.02); x = m.to_3x3().col[0].normalized() * g; L.append(([c - x * .036 + up * -.004, c - x * .012 + up * .004, c + x * .014 + up * .013, c + x * .040 + up * .026], .021, k, 1)); L.append(([c - x * .030 - up * .010, c + x * .030 + up * .012], .016, k, 1))
        L.append(([m @ (alive._dir(g * (a + 4 + 3.5 * i * .8), e - 14 - 7 * i + (3 if i % 2 else -2)) * R0 * 1.01) for i in range(5)], .006, .8 * k, 1))
    return L


def card(q):
    gz = ground(HX, HY); GI["GIANT"].hide_render = True; bpy.data.objects["GIANT_firs"].hide_render = True; p = Vector((HX, HY - .3, gz + .42)); c = Vector((HX - .9, HY - 5.0, gz + .75)); GLOW["cam"] = c; L = god(q.t + .4, p, 8); r = random.Random(9)
    for o, v, t0, w, k in GI["cr"]:                                           # stones lose their weight around him
        a = r.uniform(0, 6.28); d = r.uniform(.9, 2.0); o.hide_render = False; o.scale = (r.uniform(.02, .075),) * 3; o.location = p + Vector((math.cos(a) * d, abs(math.sin(a)) * d * .8 - .1, r.uniform(-.35, 1.5) + .05 * math.sin(q.t * 2 + a))); o.rotation_euler = (w + q.t * .4, w * 2, w * 3 + q.t * .3)
    return dict(grade="epic", ink=.8, sunaz=13, time=q.t, mist=FAR[:1], light=L, cam=(c, (HX + .42, HY, gz + 1.52), 0, 33), shake=0)


SHOTS = [(0, lambda: show(hero), card)]; END = 1
