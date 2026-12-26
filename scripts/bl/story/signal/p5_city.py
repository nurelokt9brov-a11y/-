"""Part two, the opening: the blow stopped with one finger, half the city is gone; through twelve blocks; the bear; out through the broken wall"""
from p5_top import *
from PIL import Image as I_, ImageDraw as D_
import p2_wall as W2
from p5_stone import *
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
    r = random.Random(seed); n = 5 if not torn else 11; vs, uv, fs = [], [], []; off = Vector((r.random() * 8, r.random() * 8, r.randrange(8) / 8 * 24))
    def topz(px, py):
        if not torn: return h
        v = noise.noise(Vector((px * .13 + seed, py * .13, 1))) * 1.7 + noise.noise(Vector((px * .45, py * .45, seed))) * .45; t = max(1.5, h * (1 - torn * min(1, max(0, .62 + v if torn < .7 else .86 + .32 * v)))); return math.ceil(t / 1.5) * 1.5
    per = [(x - w / 2 + w * i / n, y - l / 2) for i in range(n)] + [(x + w / 2, y - l / 2 + l * i / n) for i in range(n)] + [(x + w / 2 - w * i / n, y + l / 2) for i in range(n)] + [(x - w / 2, y + l / 2 - l * i / n) for i in range(n)]; m = len(per); nz = 10 if not torn else 3
    for i in range(m):                                                       # panel by panel: it breaks along the floors, with a ragged edge
        a_, b_ = per[i], per[(i + 1) % m]; t = topz((a_[0] + b_[0]) / 2, (a_[1] + b_[1]) / 2); b = len(vs); jag = [t + (r.uniform(-.5, .15) if torn and t < h - .1 else 0) for _ in (0, 1, 2)]
        for q_, (px, py) in enumerate((a_, ((a_[0] + b_[0]) / 2, (a_[1] + b_[1]) / 2), b_)):
            for j in range(nz + 1): v = Vector((px, py, jag[q_] * j / nz)); vs.append(v); uv.append(v + off)
        fs += [(b + g * (nz + 1) + j, b + (g + 1) * (nz + 1) + j, b + (g + 1) * (nz + 1) + j + 1, b + g * (nz + 1) + j + 1) for g in (0, 1) for j in range(nz)]
    o = mesh_("house", vs, fs, C["wall%d" % (seed % 3)], uv); C.setdefault("H", []).append(o); ex, ef = [], []; vs2, fs2 = [], []; g = 22                       # the roof, or the broken floors inside
    for lv in ([h - .6] if not torn else [k * 3.0 for k in range(1, int(h / 3))] ):
        b = len(vs2)
        for i in range(g + 1):
            for j in range(g + 1):
                px, py = x + w * (i / g - .5) * .995, y + l * (j / g - .5) * .995; vs2.append(Vector((px, py, lv)))
        fs2 += [(b + i * (g + 1) + j, b + (i + 1) * (g + 1) + j, b + (i + 1) * (g + 1) + j + 1, b + i * (g + 1) + j + 1) for i in range(g) for j in range(g) if not torn or all(topz(x + w * ((i + a_) / g - .5), y + l * ((j + b_) / g - .5)) > lv - .3 for a_ in (0, 1) for b_ in (0, 1))]
        if torn:                                                             # beams under every floor
            for (i0, i1, j0, j1) in [(f[0] - b) // (g + 1) % 4 == 1 and ((f[0] - b) // (g + 1), (f[0] - b) // (g + 1) + .55, (f[0] - b) % (g + 1), (f[0] - b) % (g + 1) + 1) or None for f in fs2 if f[0] >= b and (f[0] - b) // (g + 1) % 4 == 1] + [((f[0] - b) // (g + 1), (f[0] - b) // (g + 1) + 1, (f[0] - b) % (g + 1), (f[0] - b) % (g + 1) + .4) for f in fs2 if f[0] >= b and (f[0] - b) % (g + 1) % 7 == 2]:
                X = lambda u: x + w * (u / g - .5) * .99; Y = lambda u: y + l * (u / g - .5) * .99; k = len(ex); ex += [Vector((X(u), Y(v_), z_)) for z_ in (lv - .28, lv - .85) for u, v_ in ((i0, j0), (i1, j0), (i1, j1), (i0, j1))]; ef += [tuple(k + t for t in f) for f in ((4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0))]
    if ex: C["H"].append(mesh_("beams", ex, ef, C["conc"]))
    if fs2: q = mesh_("floors", vs2, fs2, C["conc"] if not torn else C["dark"]); C["H"].append(q); q.modifiers.new("t", "SOLIDIFY").thickness = .28
    if torn: o.modifiers.new("t", "SOLIDIFY").thickness = .32
    o["fl"] = q.name if fs2 else ""; o["bm"] = C["H"][-2].name if ex else ""
    return o


def rubble(n, box_, seed, s0=.15, s1=1.3, clear=None, depth=lambda x, y: 0):
    """heaps of broken concrete; every piece lies on the ground that is under it"""
    r = random.Random(seed); L = []
    for _ in range(n):
        x, y = r.uniform(box_[0], box_[1]), r.uniform(box_[2], box_[3]); s = s0 + (s1 - s0) * r.random() ** 3
        if not (clear and clear(x, y, s)): L.append((x, y, -max(depth(x + a, y + b) for a, b in ((0, 0), (s * .5, 0), (-s * .5, 0), (0, s * .5), (0, -s * .5))), s))
    return chunks("rubble", L, C["rubm"], COL, seed)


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
    C["dark"] = tex_mat("dark", TX + "concrete_wall_008/concrete_wall_008_diff_2k.jpg", .22, (.62, .56, .64), (.20, .16, .25)); C["roadm"] = stone_mat("roadm", (.74, .74, .80), (.22, .18, .28), k=.12, bump=.2); C["rubm"] = stone_mat("rubm", (.82, .82, .86), (.22, .17, .26), k=.33); C["conc"] = tex_mat("conc", TX + "concrete_wall_008/concrete_wall_008_diff_2k.jpg", .22, (.9, .84, .86)); C["road"] = tex_mat("road", TX + "gravel_concrete_03/gravel_concrete_03_diff_2k.jpg", .16, (.72, .66, .72)); r = random.Random(7)
    # the street: houses on both sides, whole behind the boy; behind the old one a wedge of the city is torn away to the horizon
    C["town"] = []; half_ = lambda y: 5.2 + max(0, y - 2) * .62
    for sd in (-1, 1):
        y = -14
        while y < 172:
            l = r.uniform(9, 15); w = r.uniform(10, 16); x = sd * (7.0 + w / 2)
            for ln in range(5):
                xx = x + sd * ln * 17; h = r.uniform(14, 34) + (14 if ln > 1 else 0); inn = abs(xx) - w / 2
                if inn < 75 and y > -14 + ln * 8:
                    gone = half_(y) - inn; sd_ = r.randrange(999); hit = not (y < 3 or gone < -9); f = house(xx, y, w, l, h, sd_, 0); C["town"].append((f, [], None) if not hit else (f, [house(xx, y, w, l, h, sd_, .55 if gone < 0 else (.93 if y < 70 or r.random() < .45 else .62))], y))
            y += l + (2.5 if r.random() < .7 else 6)
    cut = lambda x, y: 0 if y < 1.2 else min(1, (y - 1.2) / 5) * (.9 + .012 * y) * max(0, 1 - (abs(x) / half_(y)) ** 2) ** .8 * (1 + .22 * math.sin(math.atan2(x, y + 6) * 23 + .6 * math.sin(y * .13)) + .16 * math.sin(math.atan2(x, y + 6) * 57 + math.sin(y * .21)))
    for i in range(34):                                                         # the city goes on to the horizon
        x = -190 + 380 * (i + r.random()) / 34; y = r.uniform(185, 250); w = r.uniform(12, 20); h = r.uniform(34, 82); sd_ = r.randrange(999); C["town"].append((house(x, y, w, 14, h, sd_, 0), [house(x, y, w, 14, h, sd_, .5 + .3 * r.random())] if abs(x) < 120 else [], y if abs(x) < 120 else None))
    g = np.random.default_rng(4); P_ = []; y = -20.0
    while y < 185:                                                             # the road: plates, small here, big far away
        st = 1.35 + .045 * max(0, y); xs = np.arange(-6 - min(46, .62 * max(0, y) + 6), 6 + min(46, .62 * max(0, y) + 6), st); P_ += [(x + g.uniform(-.44, .44) * st, y + g.uniform(-.44, .44) * st) for x in xs]; y += st
    C["cut"] = cut; C["plates"] = Plates("plates", P_, lambda c: .22 + .012 * max(0, c[1]), C["roadm"], COL, gap=.018)
    C["ground"] = ground_mesh("ground", cut); C["ground"].location.z = -.55; C["rub"] = rubble(900, (-45, 45, 3, 150), 5, .2, 2.6, lambda x, y, s: abs(x) < half_(y) * .72 or abs(x) > half_(y) + 9, cut)
    C["rub2"] = rubble(260, (-7, 7, 1.5, 12), 6, .04, .35, lambda x, y, s: abs(x) < 1.2 and y < 4, cut); C["bear"] = W2.teddy((40, -200, 0)); C["bpos"] = [o.location - Vector((40, -200, 0)) for o in C["bear"]]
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


def ruin(t):
    """the city t seconds after the hit: the wave runs from the old one to the horizon. The road rises in plates, the houses go down into dust. Gives the dust back"""
    M = []; sp = 95.0; pl = C["plates"]; key = round(min(t, 6), 3)
    for o in (C["rub"], C["rub2"]): o.hide_render = t < .25
    d = np.hypot(pl.c[:, 0], pl.c[:, 1] - 1); cu = np.array([C["cut"](*c) for c in pl.c]) if "cu" not in C else C["cu"]; C["cu"] = cu; a = np.clip(t - d / sp, 0, None); k = 1 - np.exp(-a * 11); on = np.clip(cu / .5, 0, 1); w = k * np.exp(-a * 3.6) * (1.5 + .03 * d) * (1 + .6 * pl.h) * on
    nr = np.clip((np.hypot(np.maximum(0, np.abs(pl.c[:, 0] + .7) - .8), pl.c[:, 1] - 4.0) - 1.3) / .8, 0, 1)      # where the old one will stand the plates lie even
    pl.set(w - k * (cu * (.75 + .35 * pl.h) * nr + .45 * (1 - nr) * on), pl.g * ((k * on * .17 + w * .10) * (.06 + .94 * nr))[:, None], key)
    for n, (f, new, y) in enumerate(C["town"]):
        fl = bpy.data.objects.get(f["fl"]) if f["fl"] else None; a = -1 if y is None else t - max(0, y) / sp - .05 * (n % 4); down = 0 if a < 0 else min(1, (a / 1.15)) ** 1.7
        for o in (f, fl):
            if o: o.hide_render = down >= .93; o.location.z = -34 * down
        for q in new:
            for o in (q, bpy.data.objects.get(q["fl"]) if q["fl"] else None, bpy.data.objects.get(q["bm"]) if q["bm"] else None):
                if o: o.hide_render = a < .22
        if 0 < a < 4.5:
            c = f.data.vertices[0].co; k_ = 1 - math.exp(-a * 1.8); M.append((Vector((c.x + 6 + (n * 37 % 5), c.y - 3, 2 + 10 * k_)), 6 + 12 * k_, .95 * min(1, a * 6) * (1 - a / 4.5) ** .7, .75 + .2 * (n % 3 == 0)))
    if 0 < t < 5:                                                             # the front of the wave: dust off the road
        for i in range(12):
            y = 3 + min(120, t * sp) * ((i + .5) / 12) ** 1.4; a = t - y / sp; k_ = 1 - math.exp(-a * 2.5)
            if a > 0: M.append((Vector(((i * 7 % 5 - 2) * (.7 + .05 * y), y, .4 + 1.6 * k_)), 1.2 + .05 * y + 3.2 * k_, .85 * min(1, a * 9) * (1 - t / 5), .85))
    return sorted(sorted(M, key=lambda m: m[0].y)[:44], key=lambda m: -m[0].y)


def floor_(x, y):
    """how high the broken road is there"""
    ruin(99.0); pl = C["plates"]; v = np.empty(len(pl.v) * 3, np.float32); pl.o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3); i = int(np.argmin(np.hypot(pl.c[:, 0] - x, pl.c[:, 1] - y))); w = pl.own == i; return float(v[w][:, 2].max()) * .5 + float(np.median(v[w][:, 2])) * .5


def CB(hit=99.0, mist=(), **k):
    return dict(dict(grade="epic", ink=.8, sunaz=8, sea=-600, air=150, nums=[], shake=0), mist=list(mist) + ruin(hit), **{a: b for a, b in k.items()})
SMOKE = [(Vector((-26, 70, 10)), 13, .5, .9), (Vector((30, 95, 14)), 16, .55, .9), (Vector((-8, 130, 8)), 26, .6, .5), (Vector((14, 48, 2)), 9, .35, .5)]


def finger(q):
    """everything he has, and the old one holds it with one finger. Then the camera goes back and we see the city"""
    t = q.u; e = ss(t, .5, 1.6); elder((0, 1.06, 0), 0, 1, q.t); fly(1.30, (-.10, -.36, .98), 180, pitch=6); hero_eyes(1); alive.dress(q.t + 3, Vector((.4, -2.4, .3)), long=1.7, wide=1.5); c = Vector((3.4, -1.7, 1.35)).lerp(Vector((3.6, -7.5, 2.1)), e); g = Vector((0, .55, 1.30)).lerp(Vector((.2, 9, 3.4)), e)
    return CB(hit=t - .42, time=q.t, cam=(c, g, 0, 34 - 12 * e), mist=[(p, w, a * e, f) for p, w, a, f in SMOKE] if e > .05 else [], light=lights(1, 1, c, *body_axes_()), zap=[aura(1, 1.0 + .25 * math.exp(-max(0, t - .42) * 3) * (t > .42))], shake=.02 + (.20 * math.exp(-(t - .42) * 2.2) if t > .42 else 0))


def gone(q):
    """from above: half of the city is not there any more"""
    elder((0, 1.06, 0), 0, 1, q.t); fly(1.30, (-.10, -.36, .98), 180, pitch=6); hero_eyes(1); alive.dress(q.t + 3, Vector((.4, -2.0, .3)), long=1.7, wide=1.5); return CB(time=q.t, cam=((.5 + 1.0 * q.d, -11 - 4 * q.d, 9.0 + 17 * q.d), (0, 17 + 4 * q.d, 0), 0, 17), mist=SMOKE, air=95)


def through(q):
    """one hit. Twelve blocks"""
    t = q.u; y = -391 - 46 * t; fly(.2, (0, y, 3.1), 0, pitch=-72, roll=20 * t); hero_eyes(0); alive.dress(q.t + 3, Vector((0, 3.2, .4)), long=1.7, wide=1.5); n = int((-400 - y) / 9.0); h = Vector((0, -400 - n * 9.0, 3.1)); d = (-400 - y) / 9.0 - n; crumbs(h, max(.02, d * .14 + .02), 1.0, k_=.42, dir_=(0, -26, 0)); return CB(time=q.t, sunaz=170, cam=((.6, y - 5.4, 2.7), (0, y + 6, 3.4), 6 * math.sin(t * 9), 19), mist=[(Vector((x, -400 - k * 9.0 - 1, 3.2)), 2.6, .8, .9) for k in range(max(0, n - 2), n + 1) for x in (-.8, 1.0)], shake=.10)


def bear(q):
    """only her teddy bear is left"""
    for o, p in zip(C["bear"], C["bpos"]): o.location = p + Vector((0, 2.2, floor_(0, 2.2) - .02))
    return CB(time=q.t, cam=((-.75 + .3 * q.d, -.35 + .25 * q.d, .20), (.25, 3.2, .78), 0, 26), mist=SMOKE)


def comes(q):
    """I came for the girl"""
    t = q.t; elder((0, 4.4 - .5 * q.u, floor_(0, 4.1)), 0, 0, t); girl((1.25, -1.2, 0), 180, t, 4); calm(t, (-1.15, -1.0, 0), 180, 0, 0, None, BREEZE(t), chin=2); return CB(time=t, cam=((.12 - .2 * q.d, -4.6, .62), (.03, 6, 1.75), 0, 25), mist=SMOKE)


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
    t = q.t; elder((0, 4.4, floor_(0, 4.4)), 0, 0, t); return CB(time=t, cam=((-.9 + .25 * q.d, .55 + .2 * q.d, .42), (.12, 4.4, 1.62), -3, 24), nums=[(Vector((0, 4.4, 2.32)), "50,000", 10000)] if q.u > .25 else [], mist=SMOKE)


def nine(q):
    """did anyone ever check what comes before her nine"""
    t = q.t; elder((-1.5, 3.6, floor_(-1.5, 3.6)), 24, ss(q.u, .1, .7), t); point(.9); girl((.55, 1.0, 0), 200, t, 5); return CB(time=t, cam=((1.25 - .2 * q.d, -1.8 + .15 * q.d, .95), (-.42, 3, 1.30), 0, 29), nums=[(Vector((.55, 1.0, 1.42)), "9", 10000)], mist=SMOKE)


def alone(q):
    """he stands before the bear in the empty street"""
    t = q.t
    calm(t, (.10, .55, 0), 180, 0, 0, None, BREEZE(t), chin=-14); h_ = P.bone_w(hero, "finger3-1.L")
    for o, p in zip(C["bear"], C["bpos"]): o.location = p * 1.0 + h_ - up * .50 - Vector((0, .02, 0))
    return CB(time=t, cam=((-1.9 + .3 * q.d, -3.6 - .5 * q.d, 1.5 + .4 * q.d), (.15, 6, .95 + .5 * q.d), 0, 25), mist=SMOKE)


E_ = lambda **k: scene(hero, CT[4], old=True, **k)
CUT = [("finger", E_(), finger, 3.0), ("tip", E_(), tip, 2.4), ("gone", E_(), gone, 4.4), ("comes", scene(hero, mia, CT[4], old=True), comes, 3.0), ("digits", scene(hero, scan=True), digits, 8.6), ("fifty", scene(CT[4], old=True), fifty, 2.6), ("nine", scene(mia, CT[4], old=True), nine, 4.0), ("through", scene(hero), through, 2.4), ("bear", scene(bear=True), bear, 5.0), ("alone", scene(hero, bear=True), alone, 3.6)]
SHOTS, STEP, END = timeline(CUT, ("finger", "through"))
