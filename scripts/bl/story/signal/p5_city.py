"""Part two, the opening: the blow stopped with one finger, half the city is gone; through twelve blocks; the bear; out through the broken wall"""
from p5_top import *
from PIL import Image as I_, ImageDraw as D_
import p2_wall as W2
C = {}; TX = "/home/user/-/assets/ph/tex/"


def win_png():
    """a wall of windows: concrete, frames, dark glass, here and there a light"""
    p = os.path.join(TMPD, "win_%d.png" % os.getpid())
    if not os.path.exists(p):
        r = random.Random(2); im = I_.open(TX + "precast_concrete_wall/precast_concrete_wall_diff_2k.jpg").convert("RGB").resize((1024, 1024)); d = D_.Draw(im); n = 8
        for i in range(n):
            for j in range(n):
                x, y = i * 128 + 22, j * 128 + 24; g = r.choice(((24, 26, 40), (34, 36, 54), (46, 44, 66), (30, 26, 34), (255, 196, 110) if r.random() < .25 else (28, 30, 46))); d.rectangle([x - 6, y - 6, x + 90, y + 86], fill=(92, 84, 92)); d.rectangle([x, y, x + 84, y + 78], fill=g); d.rectangle([x + 40, y, x + 45, y + 78], fill=(80, 74, 84)); d.rectangle([x - 9, y + 84, x + 93, y + 92], fill=(150, 140, 142)); d.polygon([(x + 4, y + 4), (x + 30, y + 4), (x + 8, y + 40)], fill=tuple(min(255, v + 26) for v in g))
            d.rectangle([0, i * 128 + 122, 1024, i * 128 + 127], fill=(74, 66, 76))
        im.save(p)
    return p


def tex_mat(name, path, k, tint=(1, 1, 1), amb=(.20, .16, .24), attr="uvw"):
    """lit photograph: box projection of a stored place"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes, nt.links; at = N.new("ShaderNodeAttribute"); at.attribute_name = attr; mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (k,) * 3; L.new(at.outputs["Vector"], mp.inputs[0]); t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(path, check_existing=True); t.projection = "BOX"; t.projection_blend = .05; L.new(mp.outputs[0], t.inputs[0])
    def mul(a, c):
        v = N.new("ShaderNodeVectorMath"); v.operation = "MULTIPLY"; L.new(a, v.inputs[0]); v.inputs[1].default_value = c; return v.outputs[0]
    c = mul(t.outputs[0], tint); d = N.new("ShaderNodeBsdfDiffuse"); L.new(c, d.inputs[0]); e = N.new("ShaderNodeEmission"); L.new(mul(c, amb), e.inputs[0]); e.inputs[1].default_value = 1.5; s = N.new("ShaderNodeAddShader"); L.new(d.outputs[0], s.inputs[0]); L.new(e.outputs[0], s.inputs[1]); o = N.new("ShaderNodeOutputMaterial"); L.new(s.outputs[0], o.inputs[0]); return m


def mesh_(name, vs, fs, mat, uvw=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in vs], [], fs); me.update(); a = me.attributes.new("uvw", "FLOAT_VECTOR", "POINT"); a.data.foreach_set("vector", [c for v in (uvw or vs) for c in v]); me.materials.append(mat); o = bpy.data.objects.new(name, me); COL.objects.link(o); return o


def house(x, y, w, l, h, seed, torn=0.0):
    """a block with a parapet; torn 0..1 = how much of the top is bitten off"""
    from mathutils import noise
    r = random.Random(seed); n = 14; vs, uv, fs = [], [], []; off = Vector((r.random() * 8, r.random() * 8, r.randrange(8) / 8 * 24))
    def topz(px, py):
        if not torn: return h
        v = noise.noise(Vector((px * .16 + seed, py * .16, 1))) * 1.6 + noise.noise(Vector((px * .6, py * .6, seed))) * .5; return max(.8, h * (1 - torn * min(1, max(0, .55 + v))))
    per = [(x - w / 2 + w * i / n, y - l / 2) for i in range(n)] + [(x + w / 2, y - l / 2 + l * i / n) for i in range(n)] + [(x + w / 2 - w * i / n, y + l / 2) for i in range(n)] + [(x - w / 2, y + l / 2 - l * i / n) for i in range(n)]; m = len(per); nz = 10
    for px, py in per:
        t = topz(px, py)
        for j in range(nz + 1):
            v = Vector((px, py, t * j / nz)); vs.append(v); uv.append(v + off)
    for i in range(m):
        a, b = i * (nz + 1), (i + 1) % m * (nz + 1); fs += [(a + j, b + j, b + j + 1, a + j + 1) for j in range(nz)]
    o = mesh_("house", vs, fs, C["wall%d" % (seed % 3)], uv); C.setdefault("H", []).append(o); vs2, fs2 = [], []; g = 12                       # the roof, or the broken floors inside
    for lv in ([h - .6] if not torn else [k * 3.0 for k in range(1, int(h / 3))] ):
        b = len(vs2)
        for i in range(g + 1):
            for j in range(g + 1):
                px, py = x + w * (i / g - .5) * .995, y + l * (j / g - .5) * .995; vs2.append(Vector((px, py, min(lv, topz(px, py) - .05))))
        fs2 += [(b + i * (g + 1) + j, b + (i + 1) * (g + 1) + j, b + (i + 1) * (g + 1) + j + 1, b + i * (g + 1) + j + 1) for i in range(g) for j in range(g)]
    if fs2: C["H"].append(mesh_("floors", vs2, fs2, C["conc"]))
    return o


def rubble(n, box_, seed, s0=.15, s1=1.3, clear=None):
    """heaps of broken concrete, one mesh"""
    r = random.Random(seed); vs, fs = [], []
    for _ in range(n):
        x, y = r.uniform(box_[0], box_[1]), r.uniform(box_[2], box_[3]); s = s0 + (s1 - s0) * r.random() ** 3
        if clear and clear(x, y, s): continue
        M_ = Matrix.Rotation(r.uniform(0, 6.3), 3, Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized()); b = len(vs); e = Vector((r.uniform(.5, 1.3), r.uniform(.4, 1), r.uniform(.12, .6))) * s; vs += [M_ @ Vector((i * e.x * r.uniform(.7, 1), j * e.y * r.uniform(.7, 1), k * e.z)) + Vector((x, y, s * .22)) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]; fs += [tuple(b + q for q in f) for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
    return mesh_("rubble", vs, fs, C["conc"])


def ground_mesh(name, cut):
    """a road of slabs; cut(x, y) = how deep the ground is torn away there"""
    from mathutils import noise
    vs, fs = [], []; nx, ny = 150, 260
    for i in range(nx + 1):
        for j in range(ny + 1):
            u, v = i / nx * 2 - 1, j / ny; x, y = 60 * u * abs(u) ** .8, -18 + 200 * v ** 1.6; d = cut(x, y); vs.append(Vector((x, y, -d + noise.noise(Vector((x, y, 0)) * .35) * .10 * (1 + d * 2) + noise.noise(Vector((x, y, 3)) * 1.7) * .05 * min(1, d * 3 + .25))))
    fs = [(i * (ny + 1) + j, (i + 1) * (ny + 1) + j, (i + 1) * (ny + 1) + j + 1, i * (ny + 1) + j + 1) for i in range(nx) for j in range(ny)]; return mesh_(name, vs, fs, C["road"])


def build(need):
    s_ = sun((.30, .72, -.62), 5.0); s_.data.angle = .02; load(); PL.cloak(); hood_dark(); mia_fix()
    for n in ("GIANT", "GIANT_firs", "CLIFF"):
        GI[n].hide_render = True
        for c in GI[n].children: c.hide_render = True
    for i, t in enumerate(((1.0, .90, .88), (.86, .80, .90), (1.0, .82, .70))):
        C["wall%d" % i] = tex_mat("wall%d" % i, win_png(), 1 / 24, t)
    C["conc"] = tex_mat("conc", TX + "concrete_wall_008/concrete_wall_008_diff_2k.jpg", .22, (.9, .84, .86)); C["road"] = tex_mat("road", TX + "gravel_concrete_03/gravel_concrete_03_diff_2k.jpg", .16, (.72, .66, .72)); r = random.Random(7)
    # the street: houses on both sides, whole behind the boy; behind the old one a wedge of the city is torn away to the horizon
    half_ = lambda y: 5.2 + max(0, y - 2) * .62
    for sd in (-1, 1):
        y = -14
        while y < 172:
            l = r.uniform(9, 15); w = r.uniform(10, 16); x = sd * (7.0 + w / 2)
            for ln in range(5):
                xx = x + sd * ln * 17; h = r.uniform(14, 34) + (14 if ln > 1 else 0); inn = abs(xx) - w / 2
                if inn < 75 and y > -14 + ln * 8:
                    gone = half_(y) - inn; t_ = 0 if y < 3 or gone < -9 else .55 if gone < 0 else 1.5
                    if t_ < 1: house(xx, y, w, l, h, r.randrange(999), t_)
            y += l + (2.5 if r.random() < .7 else 6)
    cut = lambda x, y: 0 if y < 1.2 else min(1, (y - 1.2) / 5) * (1.6 + .03 * y) * max(0, 1 - (abs(x) / half_(y)) ** 2) ** .8 * (1 + .22 * math.sin(math.atan2(x, y + 6) * 23 + .6 * math.sin(y * .13)) + .16 * math.sin(math.atan2(x, y + 6) * 57 + math.sin(y * .21)))
    C["ground"] = ground_mesh("ground", cut); C["rub"] = rubble(900, (-45, 45, 3, 150), 5, .2, 2.6, lambda x, y, s: abs(x) < half_(y) * .72 or abs(x) > half_(y) + 9)
    C["rub2"] = rubble(260, (-7, 7, 1.5, 12), 6, .04, .35, lambda x, y, s: abs(x) < 1.2 and y < 4); C["bear"] = W2.teddy((40, -200, 0)); C["bpos"] = [o.location - Vector((40, -200, 0)) for o in C["bear"]]
    GI["cr"] = [(bpy.data.objects.new("crumb", rock_bit(i)), Vector((r.uniform(-9, 9), r.uniform(-6, 6), r.uniform(-4, 4))), r.uniform(0, 1.8), r.uniform(-2, 2), r.uniform(.35, 1.5)) for i in range(34)]; [COL.objects.link(q[0]) for q in GI["cr"]]
    # the twelve blocks: slabs of wall across a second street, far to the side
    C["scan"] = Scanner(hero, "L", 1.0, "hscan"); across(C["scan"], .042); C["slab"] = []
    for i in range(12):
        o = holed(i); o.location = (0, -400 - i * 9.0, 0); C["slab"].append(o)


def holed(i):
    """a wall of a house with the hole he leaves in it"""
    r = random.Random(i + 50); n = 140; W_, H_ = 28, 30; vs, fs, uv = [], [], []
    for a in range(n + 1):
        for b in range(n + 1):
            x, z = W_ * (a / n - .5), H_ * b / n - 12; vs.append(Vector((x, 0, z))); uv.append(Vector((x + i * 7, 0, z + i * 3)))
    for a in range(n):
        for b in range(n):
            x, z = W_ * ((a + .5) / n - .5), H_ * (b + .5) / n - 12; an = math.atan2(z - 3.2, x); rr = 1.9 + .35 * math.sin(an * 5 + i) + .30 * math.sin(an * 9 + 2 * i) 
            if math.hypot(x, z - 3.2) > rr: q = a * (n + 1) + b; fs.append((q, q + n + 1, q + n + 2, q + 1))
    for q, v in enumerate(vs):                                               # broken edge, not a staircase
        an = math.atan2(v.z - 3.2, v.x); rr = 1.9 + .35 * math.sin(an * 5 + i) + .30 * math.sin(an * 9 + 2 * i); d = math.hypot(v.x, v.z - 3.2)
        if abs(d - rr) < .34:
            k = (rr + .10 * math.sin(an * 31) + .05 * math.sin(an * 67)) / max(d, .1); vs[q] = Vector((v.x * k, 0, 3.2 + (v.z - 3.2) * k))
    o = mesh_("slab", vs, fs, C["wall%d" % (i % 3)], uv); k = o.modifiers.new("t", "SOLIDIFY"); k.thickness = .45; return o


def scene(*who, old=False, bear=False, scan=False):
    def f():
        show(*who); [setattr(o, "hide_render", True) for o, *_ in GI["cr"]]; [setattr(o, "hide_render", not old) for o in PL.G["cloak"] + [PL.G["sleeve"]]]; [setattr(o, "hide_render", not bear) for o in C["bear"]]; [setattr(o, "hide_render", not scan) for o in C["scan"].root.children_recursive]
    return f


CB = lambda **k: dict(dict(grade="epic", ink=.8, sunaz=8, sea=-600, air=150, mist=[], nums=[], shake=0), **k)
SMOKE = [(Vector((-26, 70, 10)), 13, .5, .9), (Vector((30, 95, 14)), 16, .55, .9), (Vector((-8, 130, 8)), 26, .6, .5), (Vector((14, 48, 2)), 9, .35, .5)]


def finger(q):
    """everything he has, and the old one holds it with one finger. Then the camera goes back and we see the city"""
    t = q.u; e = ss(t, .5, 1.6); elder((0, 1.06, 0), 0, 1, q.t); fly(1.30, (-.10, -.36, .98), 180, pitch=6); hero_eyes(1); alive.dress(q.t + 3, Vector((.4, -2.4, .3)), long=1.7, wide=1.5); c = Vector((3.4, -1.7, 1.35)).lerp(Vector((3.6, -7.5, 2.1)), e); g = Vector((0, .55, 1.30)).lerp(Vector((.2, 9, 3.4)), e)
    return CB(time=q.t, cam=(c, g, 0, 34 - 12 * e), mist=[(p, w, a * e, f) for p, w, a, f in SMOKE] if e > .05 else [], light=lights(1, 1, c, *body_axes_()), shake=.02)


def gone(q):
    """from above: half of the city is not there any more"""
    elder((0, 1.06, 0), 0, 1, q.t); fly(1.30, (-.10, -.36, .98), 180, pitch=6); hero_eyes(1); alive.dress(q.t + 3, Vector((.4, -2.0, .3)), long=1.7, wide=1.5); return CB(time=q.t, cam=((.5 + 1.0 * q.d, -11 - 4 * q.d, 9.0 + 17 * q.d), (0, 17 + 4 * q.d, 0), 0, 17), mist=SMOKE, air=95)


def through(q):
    """one hit. Twelve blocks"""
    t = q.u; y = -391 - 46 * t; fly(.2, (0, y, 3.1), 0, pitch=-72, roll=20 * t); hero_eyes(0); alive.dress(q.t + 3, Vector((0, 3.2, .4)), long=1.7, wide=1.5); n = int((-400 - y) / 9.0); h = Vector((0, -400 - n * 9.0, 3.1)); d = (-400 - y) / 9.0 - n; crumbs(h, max(.02, d * .14 + .02), 1.0, k_=.42, dir_=(0, -26, 0)); return CB(time=q.t, sunaz=170, cam=((.6, y - 5.4, 2.7), (0, y + 6, 3.4), 6 * math.sin(t * 9), 19), mist=[(Vector((x, -400 - k * 9.0 - 1, 3.2)), 2.6, .8, .9) for k in range(max(0, n - 2), n + 1) for x in (-.8, 1.0)], shake=.10)


def bear(q):
    """only her teddy bear is left"""
    for o, p in zip(C["bear"], C["bpos"]): o.location = p + Vector((0, 2.2, -.10))
    return CB(time=q.t, cam=((-.75 + .3 * q.d, -.35 + .25 * q.d, .20), (.25, 3.2, .78), 0, 26), mist=SMOKE)


def comes(q):
    """I came for the girl"""
    t = q.t; elder((0, 4.4 - .5 * q.u, 0), 0, 0, t); girl((1.25, -1.2, 0), 180, t, 4); calm(t, (-1.15, -1.0, 0), 180, 0, 0, None, BREEZE(t), chin=2); return CB(time=t, cam=((.12 - .2 * q.d, -4.6, .62), (.03, 6, 1.75), 0, 25), mist=SMOKE)


def digits(q):
    """four digits. After 9,999 it starts again from zero"""
    t = q.u; T = [(0, "9,998"), (1.2, "9,999"), (3.2, "0,000"), (6.2, "10,000")]; s_ = [b for a, b in T if t >= a][-1]; i = [b for a, b in T].index(s_); pose(hero, (0, -.8, 0), 0, {"spine03": (6, 0, 0), "head": (24, 0, 0)}, None, headw=1.0); hero.rotation_mode = "XYZ"; d = {}; f, s = P.fwd(0), P.side_r(0); sh = P.bone_w(hero, "upperarm01.L"); arms(hero, 0, None, (sh + f * .30 - up * .20 + s * .24, sh - s * .6 + f * .1 - up * .25, s * .95 + up * .05, up * .9 + f * .3)); hero_eyes(0); alive.dress(t + 3, BREEZE(t), long=1.7, wide=1.5); sc = C["scan"]; sc.show(s_, ("#ffd23c", "#ffd23c", "#ff5a4a", "#ffffff")[i]); sc.follow(f * .9 + up * .35, .78); c = sc.root.location.copy(); fl = math.exp(-(t - T[i][0]) * 8); L = []
    if i == 3:
        L = [([c + f * .05 + Vector((math.cos(a), 0, math.sin(a))) * d_ for d_ in (.08, .10 + .30 * (1 - fl))], .003, fl, 1) for a in [2 * math.pi * j / 14 for j in range(14)]]
    return CB(time=q.t, sunaz=170, cam=(c + f * (.80 - .10 * q.d) + up * .20 - s * .05, c + up * .03, -2, 42), light=L, shake=.03 * fl if i else 0)


def point(k=1):
    """the old hand: only the first finger is out"""
    m = CT[4]
    for a in (1, 2, 3, 4, 5):
        for b in (1, 2, 3):
            n = "finger%d-%d.R" % (a, b)
            if n in m.pose.bones: m.pose.bones[n].rotation_mode = "QUATERNION"; m.pose.bones[n].rotation_quaternion = Matrix.Rotation(R({1: 16, 2: 2}.get(a, 66) * k), 3, "X").to_quaternion()
    bpy.context.view_layer.update()


def tip(q):
    """close: a burning fist, and one old finger that does not even bend"""
    elder((0, 1.16, 0), 0, 1, q.t); fly(1.30, (-.10, -.36, .98), 180, pitch=6); hero_eyes(1); alive.dress(q.t + 3, Vector((.4, -2.4, .3)), long=1.7, wide=1.5); L = None; m_ = CT[4]; f_, s_ = P.fwd(0), P.side_r(0); sh = P.bone_w(m_, "upperarm01.R"); a = P.bone_w(hero, "finger3-1.R"); goal = a + Vector((.012, .002, -.012)); T = goal - f_ * .20
    for _ in range(5):                                                       # the hand is led until the finger tip stands on the fist
        arms(m_, 0, (T, sh + s_ * .5 - up * .8, f_ + up * .10, up * .8 - s_ * .5)); point(); e_ = goal - P.bone_w(m_, "finger2-3.R", True); T = T + e_
    print("TIP off by", round(e_.length, 4)); el, wr = P.bone_w(m_, "lowerarm01.R"), P.bone_w(m_, "lowerarm02.R", True); o = PL.G["sleeve"]; A, B_ = sh.lerp(el, .25), el.lerp(wr, .45); o.location = A; o.rotation_euler = (B_ - A).to_track_quat("Z", "Y").to_euler(); o.scale = (1.15, 1.15, (B_ - A).length); bpy.context.view_layer.update()
    c = a + Vector((.95 - .12 * q.d, -.02, .10)); rn = random.Random(int(q.t * 15)); L = lights(1, 0, c, *body_axes_()); h = goal
    L += [([h + Vector((0, math.cos(g), math.sin(g))) * r_ * rn.uniform(.8, 1.2) + Vector((.04, 0, 0)) for r_ in (.05, .10, .16, .24)], .0022, .9, 1) for g in [rn.uniform(0, 6.28) for _ in range(9)]]
    return CB(time=q.t, cam=(c, a + Vector((0, .13, 0)), 0, 38), light=L, shake=.006, wave=[h, (q.u * .8) % .9])


def fifty(q):
    """he is 50,000"""
    t = q.t; elder((0, 4.4, 0), 0, 0, t); return CB(time=t, cam=((-.9 + .25 * q.d, .55 + .2 * q.d, .42), (.12, 4.4, 1.62), -3, 24), nums=[(Vector((0, 4.4, 2.32)), "50,000", 10000)] if q.u > .25 else [], mist=SMOKE)


def nine(q):
    """did anyone ever check what comes before her nine"""
    t = q.t; elder((-1.5, 3.6, 0), 24, ss(q.u, .1, .7), t); point(.9); girl((.55, 1.0, 0), 200, t, 5); return CB(time=t, cam=((1.25 - .2 * q.d, -1.8 + .15 * q.d, .95), (-.42, 3, 1.30), 0, 29), nums=[(Vector((.55, 1.0, 1.42)), "9", 10000)], mist=SMOKE)


def alone(q):
    """he stands before the bear in the empty street"""
    t = q.t
    calm(t, (.10, .55, 0), 180, 0, 0, None, BREEZE(t), chin=-14); h_ = P.bone_w(hero, "finger3-1.L")
    for o, p in zip(C["bear"], C["bpos"]): o.location = p * 1.0 + h_ - up * .50 - Vector((0, .02, 0))
    return CB(time=t, cam=((-1.9 + .3 * q.d, -3.6 - .5 * q.d, 1.5 + .4 * q.d), (.15, 6, .95 + .5 * q.d), 0, 25), mist=SMOKE)


E_ = lambda **k: scene(hero, CT[4], old=True, **k)
CUT = [("finger", E_(), finger, 3.0), ("tip", E_(), tip, 2.4), ("gone", E_(), gone, 4.4), ("comes", scene(hero, mia, CT[4], old=True), comes, 3.0), ("digits", scene(hero, scan=True), digits, 8.6), ("fifty", scene(CT[4], old=True), fifty, 2.6), ("nine", scene(mia, CT[4], old=True), nine, 4.0), ("through", scene(hero), through, 2.4), ("bear", scene(bear=True), bear, 5.0), ("alone", scene(hero, bear=True), alone, 3.6)]
SHOTS, STEP, END = timeline(CUT, ("finger", "through"))
