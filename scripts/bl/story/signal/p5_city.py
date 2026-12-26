"""Part two, the opening: the blow stopped with one finger, half the city is gone; through twelve blocks; the bear; out through the broken wall"""
from p5_top import *
from PIL import Image as I_, ImageDraw as D_
import p2_wall as W2
from p5_stone import *
import p5_town as TW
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


def house(x, y, w, l, h, seed, torn=0.0, lod=1):
    """a block with a parapet; torn 0..1 = how much of the top is bitten off"""
    from mathutils import noise
    r = random.Random(seed); n = 5 if not torn else 11; vs, uv, fs = [], [], []; off = Vector((r.random() * 8, r.random() * 8, r.randrange(8) / 8 * 24))
    def topz(px, py):
        if not torn: return h
        v = noise.noise(Vector((px * .13 + seed, py * .13, 1))) * 1.7 + noise.noise(Vector((px * .45, py * .45, seed))) * .45; t = max(1.5, h * (1 - torn * min(1, max(0, .62 + v if torn < .7 else .86 + .32 * v)))); return math.ceil(t / 1.5) * 1.5
    h = max(2, int(round(h / 3.0))) * 3.0; o = TW.house(x, y, w, l, h, seed, topz if torn else None, lod, C["tm"], COL, 1 if x > 0 else -1); C.setdefault("H", []).append(o); ex, ef = [], []; vs2, fs2 = [], []; g = 22                       # the roof, or the broken floors inside
    for lv in ([] if not torn else [k * 3.0 for k in range(1, int(h / 3))]):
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
    o["fl"] = q.name if fs2 else ""; o["bm"] = C["H"][-2].name if ex else ""
    return o


def gone_(x, y):
    """the place of a house that is not there any more"""
    o = mesh_("gone", [(x, y, 0)], [], C["conc"]); o["fl"] = o["bm"] = ""; return o


def rubble(n, box_, seed, s0=.15, s1=1.3, clear=None, depth=lambda x, y: 0):
    """heaps of broken concrete; every piece lies on the ground that is under it"""
    r = random.Random(seed); L = []
    for _ in range(n):
        x, y = r.uniform(box_[0], box_[1]), r.uniform(box_[2], box_[3]); s = s0 + (s1 - s0) * r.random() ** 3
        if not (clear and clear(x, y, s)): L.append((x, y, -max(depth(x + a, y + b) for a, b in ((0, 0), (s * .5, 0), (-s * .5, 0), (0, s * .5), (0, -s * .5))), s))
    return chunks("rubble", L, C["rubm"], COL, seed)


def ph_mesh(name):
    """a scanned thing as one mesh, feet on the ground"""
    b = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath="/home/user/-/assets/ph/mdl/%s/%s_1k.gltf" % (name, name)); L = [o for o in bpy.data.objects if o not in b]; M = [o for o in L if o.type == "MESH"]; vs, fs, uv, mi, ms = [], [], [], [], []
    for o in M:
        k = len(vs); vs += [tuple(o.matrix_world @ v.co) for v in o.data.vertices]; fs += [tuple(k + i for i in p.vertices) for p in o.data.polygons]; mb = len(ms); ms += [photo_(m) for m in o.data.materials]; mi += [mb + p.material_index for p in o.data.polygons]; uv += [c for l in o.data.uv_layers[0].data for c in l.uv]
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.uv_layers.new(name="u").data.foreach_set("uv", uv); [me.materials.append(m) for m in ms]; me.polygons.foreach_set("material_index", mi); me.update(); [bpy.data.objects.remove(o, do_unlink=True) for o in L]; return me


def photo_(m):
    """scanned colours in this light"""
    im = next((n.image for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image and "diff" in n.image.name), None); q = bpy.data.materials.new("ph"); q.use_nodes = True; N, L = q.node_tree.nodes, q.node_tree.links; N.clear(); o = N.new("ShaderNodeOutputMaterial"); d = N.new("ShaderNodeBsdfDiffuse"); e = N.new("ShaderNodeEmission"); e.inputs[1].default_value = .3; s = N.new("ShaderNodeAddShader")
    if im: t = N.new("ShaderNodeTexImage"); t.image = im; L.new(t.outputs[0], d.inputs[0]); L.new(t.outputs[0], e.inputs[0])
    L.new(d.outputs[0], s.inputs[0]); L.new(e.outputs[0], s.inputs[1]); L.new(s.outputs[0], o.inputs[0]); return q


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
    C["tm"] = TW.mats(TX + "concrete_wall_008/concrete_wall_008_diff_2k.jpg")
    for i, t in enumerate(((1.0, .90, .88), (.86, .80, .90), (1.0, .82, .70))):
        C["wall%d" % i] = tex_mat("wall%d" % i, win_png(), 1 / 24, t)
    C["dark"] = tex_mat("dark", TX + "concrete_wall_008/concrete_wall_008_diff_2k.jpg", .22, (.62, .56, .64), (.20, .16, .25)); C["roadm"] = stone_mat("roadm", (.74, .74, .80), (.22, .18, .28), k=.12, bump=.2); C["rubm"] = stone_mat("rubm", (.82, .82, .86), (.22, .17, .26), k=.33); C["conc"] = tex_mat("conc", TX + "concrete_wall_008/concrete_wall_008_diff_2k.jpg", .22, (.9, .84, .86)); C["road"] = tex_mat("road", TX + "gravel_concrete_03/gravel_concrete_03_diff_2k.jpg", .16, (.72, .66, .72)); r = random.Random(7)
    # the street: houses on both sides, whole behind the boy; behind the old one a wedge of the city is torn away to the horizon
    C["town"] = []; half_ = lambda y: 5.2 + max(0, y - 2) * 1.05
    fly_ = set(need) <= {7}                                                   # the flight through the blocks needs no street, the street needs no blocks
    for sd in (-1, 1):
        y = -14 if not fly_ else 999
        while y < 172:
            l = r.uniform(9, 15); w = r.uniform(10, 16); x = sd * (7.0 + w / 2)
            for ln in range(5):
                xx = x + sd * ln * 17; h = r.uniform(14, 34) + (14 if ln > 1 else 0); inn = abs(xx) - w / 2
                if inn < 75 and y > -14 + ln * 8:
                    gone = half_(y) - inn; sd_ = r.randrange(999); hit = not (y < 3 or gone < -16); dead = hit and 0 not in need; lod = 2 if ln == 0 and y < 30 else 1 if ln < 2 and y < 90 else 0; f = house(xx, y, w, l, h, sd_, 0, lod) if not dead else gone_(xx, y); C["town"].append((f, [], None) if not hit else (f, [house(xx, y, w, l, h, sd_, .74 if gone < 0 else (.93 if y < 90 or r.random() < .6 else .8), min(lod, 1) if y > 30 else lod)], y))
            y += l + (2.5 if r.random() < .7 else 6)
    cut = lambda x, y: 0 if y < 1.2 else min(1, (y - 1.2) / 5) * (.9 + .012 * y) * max(0, 1 - (abs(x) / half_(y)) ** 2) ** .8 * (1 + .22 * math.sin(math.atan2(x, y + 6) * 23 + .6 * math.sin(y * .13)) + .16 * math.sin(math.atan2(x, y + 6) * 57 + math.sin(y * .21)))
    for i in range(34 if not fly_ else 0):                                                         # the city goes on to the horizon
        x = -190 + 380 * (i + r.random()) / 34; y = r.uniform(185, 250); w = r.uniform(12, 20); h = r.uniform(34, 82); sd_ = r.randrange(999); C["town"].append((house(x, y, w, 14, h, sd_, 0, 0) if abs(x) >= 120 or 0 in need else gone_(x, y), [house(x, y, w, 14, h, sd_, .5 + .3 * r.random(), 0)] if abs(x) < 120 else [], y if abs(x) < 120 else None))
    g = np.random.default_rng(4); P_ = []; y = -20.0
    while y < (185 if not fly_ else -12):                                                             # the road: plates, small here, big far away
        st = 1.35 + .045 * max(0, y); xs = np.arange(-6 - min(46, .62 * max(0, y) + 6), 6 + min(46, .62 * max(0, y) + 6), st); P_ += [(x + g.uniform(-.44, .44) * st, y + g.uniform(-.44, .44) * st) for x in xs]; y += st
    C["cut"] = cut; C["plates"] = Plates("plates", P_, lambda c: .22 + .012 * max(0, c[1]), C["roadm"], COL, gap=.018)
    C["ground"] = ground_mesh("ground", cut); C["ground"].location.z = -.55; C["rub"] = rubble(1300 if not fly_ else 9, (-60, 60, 3, 130), 5, .25, 3.4, lambda x, y, s: abs(x) < half_(y) * .72 or abs(x) > half_(y) + 9, cut)
    C["rub2"] = rubble(260, (-7, 7, 1.5, 12), 6, .04, .35, lambda x, y, s: abs(x) < 1.2 and y < 4, cut); C["bear"] = W2.teddy((40, -200, 0)); C["bpos"] = [o.location - Vector((40, -200, 0)) for o in C["bear"]]
    GI["cr"] = [(bpy.data.objects.new("crumb", rock_bit(i)), Vector((r.uniform(-9, 9), r.uniform(-6, 6), r.uniform(-4, 4))), r.uniform(0, 1.8), r.uniform(-2, 2), r.uniform(.35, 1.5)) for i in range(34)]; [COL.objects.link(q[0]) for q in GI["cr"]]
    C["street"] = TW.Street(C["tm"], COL, ph_mesh, cut, lambda x, y: x > 0 and -8.5 < y < 1.5, not fly_); C["life"] = TW.Life(C["tm"], COL)
    # the twelve blocks: slabs of wall across a second street, far to the side
    C["scan"] = Scanner(hero, "L", 1.0, "hscan"); across(C["scan"], .042); C["slab"], C["with"], C["rooms"] = [], [], []; l_ = bpy.data.lights.new("lamp", "POINT"); l_.energy = 800; l_.color = (1, .82, .62); l_.shadow_soft_size = .3; C["lamp"] = bpy.data.objects.new("lamp", l_); COL.objects.link(C["lamp"]); ph_ = {}
    if 7 not in need: return
    for n, h in (("painted_wooden_chair_01", 0), ("wooden_bookshelf_worn", 0), ("potted_plant_02", 0), ("hanging_picture_frame_01", 1.6), ("book_encyclopedia_set_01", .9), ("vintage_wooden_drawer_01", 0), ("throw_pillows_01", .5)):
        if os.path.isdir("/home/user/-/assets/ph/mdl/" + n): ph_[n] = (ph_mesh(n), h)
    for i in range(14): C["slab"].append(blockwall(i))
    C["with"] = [bpy.data.objects.new("with", GI["cr"][i][0].data) for i in range(22)]; [COL.objects.link(o) for o in C["with"]]; C["rooms"] = [room(i, ph_) for i in range(13)]


CZ = 3.2
RIM = lambda i: (lambda an: 1.95 + .35 * math.sin(an * 5 + i) + .30 * math.sin(an * 9 + 2 * i) + .10 * math.sin(an * 31) + .06 * math.sin(an * 53 + i))
PAPER = [((.36, .56, .54), (.92, .86, .74)), ((.78, .46, .36), (.96, .88, .78)), ((.50, .48, .70), (.90, .86, .88)), ((.88, .70, .40), (.98, .92, .80)), ((.56, .66, .46), (.94, .90, .80))]


def blockwall(i):
    """wall number i, whole and with the hole he leaves in it: even ones are fronts of houses, odd ones the far wall of a room"""
    out = []
    for hole in (False, True):
        r = random.Random(i * 7 + 3); g = TW.G(); y = -400 - i * 9.0; P0 = TW.frame_(Vector((14, y, -11.8)), Vector((-1, 0, 0)), Vector((0, 1, 0)))
        if i % 2 == 0:
            S = dict(wall=TW.WALLS[(i * 3 + 1) % 10], trim=TW.TRIM[i // 2 % 4], arch=i % 4 == 0, win=(1.2, 1.6, 1.4)[i // 2 % 3], tall=i % 3 == 0, lit=.35, fr=((.16, .14, .20), (.94, .90, .86))[i // 2 % 2], balc=1 if i % 4 == 2 else 0, shut=i % 4 == 0, shc=((.20, .40, .42), (.46, .20, .20), (.26, .30, .48))[i // 2 % 3], awn=TW.CLOTH[i // 2 % 5], shopk=i)
            for f in range(10):
                for b in range(10): TW.window(g, TW.frame_(Vector((14 - 2.8 * b, y, -11.8 + 3.0 * f)), Vector((-1, 0, 0)), Vector((0, 1, 0))), 2.8, S, r, 2 if 2 <= f <= 7 and 1 < b < 8 else 1, floor=f)
                if f % 3 == 1: g.box(P0, 0, 28, 3.0 * f - .26, 3.0 * f + .04, 0, .22, S["trim"])
        else:                                                                # striped paper, panels, pictures, a door, a lamp
            a_, b_ = PAPER[i // 2 % 5]; w = .56
            for q in range(50): g.poly([P0(q * w, 11, 0), P0(q * w + w, 11, 0), P0(q * w + w, 19.5, 0), P0(q * w, 19.5, 0)], a_ if q % 2 else tuple(v * .86 + .06 for v in a_))
            g.box(P0, 0, 28, 12.6, 13.75, 0, .06, b_); g.box(P0, 0, 28, 13.7, 13.82, .0, .12, tuple(v * .8 for v in b_)); [g.box(P0, q * 1.4 + .15, q * 1.4 + 1.25, 12.8, 13.55, .06, .10, tuple(v * .92 for v in b_)) for q in range(20)]
            for x, z, w_, h_ in ((10.6, 14.6, 1.0, 1.3), (12.4, 15.4, .7, .7), (16.3, 14.5, 1.3, .9), (17.9, 15.3, .6, .8)): c = r.choice(TW.CLOTH); g.box(P0, x, x + w_, z, z + h_, 0, .08, (.36, .24, .18)); g.poly([P0(x + .1, z + .1, .09), P0(x + w_ - .1, z + .1, .09), P0(x + w_ - .1, z + h_ - .1, .09), P0(x + .1, z + h_ - .1, .09)], (.94, .88, .76)); g.poly([P0(x + .1, z + .1, .10), P0(x + w_ - .1, z + .1, .10), P0(x + w_ * .6, z + h_ * .7, .10)], c)
            g.box(P0, 19.6, 20.9, 12.6, 15.2, 0, .14, (.44, .28, .22)); [g.box(P0, 19.75, 20.75, z, z + .9, .14, .18, (.54, .36, .28)) for z in (12.9, 14.05)]; TW.window(g, TW.frame_(Vector((5.6, y + .02, .9)), Vector((-1, 0, 0)), Vector((0, 1, 0))), 2.2, dict(wall=a_, trim=b_, arch=True, win=1.3, tall=False, lit=1, fr=(.9, .86, .8), balc=0, shut=False, shc=a_, awn=a_, shopk=0), r, 2, floor=1)
        if hole: TW.bite(g, RIM(i), CZ, y)
        out.append(g.mesh("slab%d" % hole, C["tm"], COL))
    return out


def room(i, ph_):
    """between two walls: a room somebody lives in, or a yard with washing on the lines. Gives the things that will fly"""
    r = random.Random(i + 90); g = TW.G(); y = -400 - i * 9.0; a_, b_ = PAPER[i // 2 % 5]; L = []; wood = (.62, .40, .27)
    def thing(me, p, s=1.0, rz=0): o = bpy.data.objects.new("thing", me); COL.objects.link(o); o.scale = (s,) * 3; L.append((o, Vector(p), R(rz), Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1))), r.uniform(.6, 1.4)))
    if i % 2 == 0:
        for q in range(22): x = -5.5 + .5 * q; c = tuple(v * r.uniform(.85, 1.12) for v in wood); g.poly([(x, y - .4, .80), (x + .48, y - .4, .80), (x + .48, y - 9, .80), (x, y - 9, .80)], c)
        g.poly([(-5.5, y - .4, 7.6), (5.5, y - .4, 7.6), (5.5, y - 9, 7.6), (-5.5, y - 9, 7.6)], (.92, .86, .80)); g.poly([(-1.9, y - 2, .82), (1.9, y - 2, .82), (1.9, y - 7, .82), (-1.9, y - 7, .82)], TW.CLOTH[i // 2 % 5]); g.poly([(-1.6, y - 2.3, .83), (1.6, y - 2.3, .83), (1.6, y - 6.7, .83), (-1.6, y - 6.7, .83)], (.94, .84, .66))
        for sd in (-1, 1):                                                   # side walls with tall windows
            P = TW.frame_(Vector((5.4 * sd, y - .4 if sd > 0 else y - 9, .8)), Vector((0, -sd, 0)), Vector((-sd, 0, 0)))
            for b in range(3): TW.window(g, lambda a, b_2, d, P=P, b=b: P(a + b * 2.85, b_2 * 2.2, d), 2.85, dict(wall=a_, trim=b_, arch=False, win=1.5, tall=True, lit=.5, fr=(.92, .88, .82), balc=0, shut=False, shc=a_, awn=a_, shopk=0), r, 2, floor=1)
        for x, y_ in ((-2.2, 3), (2.3, 5.5)): g.box(TW.frame_(Vector((x, y - y_, 5.6)), Vector((1, 0, 0)), Vector((0, 1, 0))), -.012, .012, 0, 2, -.012, .012, (.2, .18, .2), back=True); [g.poly([(x + .1 * math.cos(q * .785), y - y_ + .1 * math.sin(q * .785), 5.7), (x + .1 * math.cos(q * .785 + .785), y - y_ + .1 * math.sin(q * .785 + .785), 5.7), (x + .42 * math.cos(q * .785 + .785), y - y_ + .42 * math.sin(q * .785 + .785), 5.25), (x + .42 * math.cos(q * .785), y - y_ + .42 * math.sin(q * .785), 5.25)], (1, .9, .7), TW.LIT) for q in range(8)]
        K = list(ph_.values())
        for q in range(9 if K else 0): me, h = K[(q + i) % len(K)]; sd = 1 if q % 2 else -1; thing(me, (sd * r.uniform(1.3, 3.6), y - 1.2 - q * .8, .82 + h), 1.15, r.uniform(0, 360))
    else:
        for q in range(4):                                                   # washing lines from house to house
            z = 1.4 + 1.5 * q; yy = y - 2 - 1.5 * q; g.box(TW.frame_(Vector((-9, yy, z + 1.2)), Vector((1, 0, 0)), Vector((0, 1, 0))), 0, 18, 0, .025, 0, .025, (.2, .18, .22), back=True)
            for a in range(13):
                x = -8 + a * 1.25 + r.uniform(-.2, .2); w = r.uniform(.45, .8); h = r.uniform(.6, 1.1); sh = TW.G(); c = r.choice(TW.CLOTH + TW.TRIM + TW.WALLS[:4]); sh.poly([(-w / 2, 0, 0), (0, .10, -.02), (0, .16, -h * .6), (-w / 2, .05, -h * .55)], c); sh.poly([(0, .10, -.02), (w / 2, 0, 0), (w / 2, -.05, -h * .55), (0, .16, -h * .6)], c); sh.poly([(-w / 2, .05, -h * .55), (0, .16, -h * .6), (0, .05, -h), (-w / 2, -.06, -h)], c); sh.poly([(0, .16, -h * .6), (w / 2, -.05, -h * .55), (w / 2, .06, -h), (0, .05, -h)], c); o = sh.mesh("wash", C["tm"], COL); L.append((o, Vector((x, yy, z + 1.2)), 0, Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1))), 1.2))
    return g.mesh("room", C["tm"], COL), L


def smash(y, t):
    """he is at y: walls he has gone through are torn, things in the rooms are thrown out of his way"""
    for i, (w, h) in enumerate(C["slab"]): d = -400 - i * 9.0 - (y - .7); w.hide_render = d >= 0 or d < -30; h.hide_render = d < 0 or d > 24
    r = random.Random(5)
    for i, o in enumerate(C["with"]):                                         # stones of the last wall fly along with him, slowly left behind
        g, ph, s, k = i / len(C["with"]) * 6.283 + r.uniform(-.3, .3), r.random(), r.uniform(.10, .34), r.uniform(.7, 1.3); a = (t * 1.5 + ph) % 1; o.hide_render = y > -400.6; R_ = .75 + 2.6 * a * k; o.location = (R_ * math.cos(g) * 1.25, y - 1.6 + 5.2 * a, 3.1 + R_ * math.sin(g) - .5 * a * a); o.scale = (s * min(1, a * 8),) * 3; o.rotation_euler = (t * 7 * k + i, t * 5 * k, i)
    for i, (g, L) in enumerate(C["rooms"]):
        far = abs(-404.5 - i * 9.0 - y) > 24; g.hide_render = far
        for o, p, rz, v, k in L:
            a = (p.y - (y - 2.2)) / 46; o.hide_render = far
            if a <= 0: o.location = p; o.rotation_euler = (0, 0, rz); continue
            o_ = Vector((p.x, 0, p.z - 3.1)); o_ = o_ / max(.6, o_.length) + v * .4; q = p + (o_ * 11 * k + Vector((0, -20 * k, 3))) * (1 - math.exp(-a * 3)) / 3 - up * 4.9 * a * a; o.location = q; o.rotation_euler = (v.x * 14 * a, v.y * 14 * a, rz + v.z * 10 * a)


TH = lambda: [o for g, L in C["rooms"] for o in [g] + [q[0] for q in L]] + C["with"] + [o for p in C["slab"] for o in p]


def scene(*who, old=False, bear=False, scan=False):
    def f():
        show(*who); C["lamp"].hide_render = True; [setattr(o, "hide_render", True) for o in TH()]; [setattr(o, "hide_render", True) for o, *_ in GI["cr"]]; [setattr(o, "hide_render", not old) for o in PL.G["cloak"] + [PL.G["sleeve"]]]; [setattr(o, "hide_render", not bear) for o in C["bear"]]; [setattr(o, "hide_render", not scan) for o in C["scan"].root.children_recursive]
    return f


def ruin(t):
    """the city t seconds after the hit: the wave runs from the old one to the horizon. The road rises in plates, the houses go down into dust. Gives the dust back"""
    M = []; sp = 95.0; pl = C["plates"]; key = round(min(t, 6), 3)
    for o in (C["rub"], C["rub2"]): o.hide_render = t < .25
    d = np.hypot(pl.c[:, 0], pl.c[:, 1] - 1); cu = np.array([C["cut"](*c) for c in pl.c]) if "cu" not in C else C["cu"]; C["cu"] = cu; a = np.clip(t - d / sp, 0, None); k = 1 - np.exp(-a * 11); on = np.clip(cu / .5, 0, 1); w = k * np.exp(-a * 3.6) * (1.5 + .03 * d) * (1 + .6 * pl.h) * on
    nr = np.clip((np.hypot(np.maximum(0, np.abs(pl.c[:, 0] + .7) - .8), pl.c[:, 1] - 4.0) - 1.3) / .8, 0, 1)      # where the old one will stand the plates lie even
    pl.set(w - k * (cu * (.75 + .35 * pl.h) * nr + .45 * (1 - nr) * on), pl.g * ((k * on * .17 + w * .10) * (.06 + .94 * nr))[:, None], key)
    C["street"].set(t, sp)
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
    cam = k["cam"]; c, g_ = Vector(cam[0]), Vector(cam[1]); T_ = k.get("time", 0); quiet = hit > 50; mist = [(p + Vector((1.2 * math.sin(T_ * .5 + i * 2), 0, .9 * math.sin(T_ * .37 + i))), w * (1 + .10 * math.sin(T_ * .6 + i)), *z) for i, (p, w, *z) in enumerate(mist)]
    C["life"].set(T_, c, g_ - c, (1.8, 1.4, .3) if quiet else (1.5, 9, 1.5), 1 if hit > .05 else .35, 1 if hit > .05 else .3, (Vector((2, 60, 24)) if quiet else Vector((0, 40, 22)) + Vector((0, 14, 5)) * max(0, hit), 26, 12, 34))
    zp = list(k.pop("zap", []))
    if hit > 2.2 and k.pop("fires", True): zp += [(Vector(p), "aura", .62 + .1 * math.sin(T_ * 3 + i), s_) for i, (p, s_) in enumerate((((-5.2, 13, .6), 1.5), ((6.4, 19, .8), 1.9), ((-10, 34, 1.5), 3.0)))]
    return dict(dict(grade="epic", ink=.8, sunaz=8, sea=-600, air=150, nums=[], shake=0), zap=zp, mist=list(mist) + ruin(hit), **{a: b for a, b in k.items()})
SMOKE = [(Vector((-26, 70, 10)), 13, .5, .9), (Vector((30, 95, 14)), 16, .55, .9), (Vector((-8, 130, 8)), 26, .6, .5), (Vector((14, 48, 2)), 9, .35, .5)]


def finger(q):
    """everything he has, and the old one holds it with one finger. Then the camera goes back and we see the city"""
    t = q.u; e = ss(t, .86, 1.8); _, h_, _ = reach(q, 1.24); n = int(round((t - .42) * 30)); d = t - .84; c = Vector((3.4, -1.7, 1.35)).lerp(Vector((3.6, -7.5, 2.1)), e); g = Vector((0, .45, .98)).lerp(Vector((.2, 9, 3.4)), e)
    return CB(hit=d, time=q.t, cam=(c, g, 0, 27 - 5 * e), mist=[(p, w, a * e, f) for p, w, a, f in SMOKE] if e > .05 else [], light=lights(1, 1, c, *body_axes_()) if not 0 <= n < 13 else [], zap=[(h_, "ink", n + 1, 1)] if 0 <= n < 13 else [aura(1, 1.0 + .25 * math.exp(-max(0, d) * 3) * (d > 0))] + ([(h_, "ring", d + .05, .55)] if d > -.02 else []), shake=.05 * math.exp(-n * .3) if 0 <= n < 13 else .02 + (.24 * math.exp(-d * 2.0) if d > 0 else 0))


def gone(q):
    """from above: half of the city is not there any more"""
    reach(q, 1.24); return CB(time=q.t, cam=((.5 + 1.0 * q.d, -11 - 4 * q.d, 9.0 + 17 * q.d), (0, 17 + 4 * q.d, 0), 0, 17), mist=SMOKE, air=95)


def through(q):
    """one hit. Twelve blocks"""
    t = q.u; y = -391 - 46 * t; smash(y, t); fly(.2, (0, y, 3.1), 180, pitch=-72, roll=20 * t); hero_eyes(0); alive.dress(q.t + 3, Vector((0, 3.2, .4)), long=1.7, wide=1.5); C["lamp"].hide_render = False; C["lamp"].location = (1.2, y + 3.4, 4.9); n = int((-400 - y) / 9.0); h = Vector((0, -400 - n * 9.0, 3.1)); d = (-400 - y) / 9.0 - n; crumbs(h, max(.02, d * .14 + .02), 1.0, k_=.42, dir_=(0, -26, 0)); return CB(time=q.t, sunaz=8, cam=((.5 * math.sin(t * 3), y + 4.7, 3.5), (0, y - 6, 2.95), 6 * math.sin(t * 9), 25), mist=[(Vector((x, -400 - k * 9.0 + 1.2, 2.6 + .8 * (x > 0))), 1.6 + 2.2 * min(1, -400 - k * 9.0 - y > 0 and (-400 - k * 9.0 - y) / 9), .75, .9) for k in range(max(0, n - 1), n + 1) for x in (-1.9, 2.0)] if y < -400 else [], zap=[(Vector((0, y, 3.1)), "ink", int((-400.3 - y) / 46 * 30) + 1, 1)] if 0 <= (-400.3 - y) / 46 * 30 < 4 else [(Vector((0, y - 3, 3.0)), "rush", 1, 1)], shake=.10 + .16 * math.exp(-max(0, d) * 4) * (y < -400))


def bear(q):
    """only her teddy bear is left"""
    for o, p in zip(C["bear"], C["bpos"]): o.location = p + Vector((0, 2.2, floor_(0, 2.2) - .02))
    return CB(time=q.t, cam=((-.75 + .3 * q.d, -.35 + .25 * q.d, .20), (.25, 3.2, .78), 0, 26), mist=SMOKE)


def comes(q):
    """I came for the girl"""
    t = q.t; elder((0, 4.4 - .5 * q.u, floor_(0, 4.1)), 0, 0, t); girl((1.25, -1.2, 0), 180, t, 4); calm(t, (-1.15, -1.0, 0), 180, 0, 0, None, BREEZE(t), chin=2); return CB(time=t, cam=((.12 - .2 * q.d, -4.6, .62), (.03, 6, 1.75), 0, 25), mist=SMOKE)


def digits(q):
    """four digits. After 9,999 it starts again from zero"""
    t = q.u; T = [(0, "9,998"), (2.2, "9,999"), (4.4, "0,000"), (7.8, "10,000")]; s_ = [b for a, b in T if t >= a][-1]; i = [b for a, b in T].index(s_); pose(hero, (0, -.8, 0), 0, {"spine03": (6, 0, 0), "head": (24, 0, 0)}, None, headw=1.0); hero.rotation_mode = "XYZ"; d = {}; f, s = P.fwd(0), P.side_r(0); sh = P.bone_w(hero, "upperarm01.L"); arms(hero, 0, None, (sh + f * .30 - up * .20 + s * .24, sh - s * .6 + f * .1 - up * .25, s * .95 + up * .05, up * .9 + f * .3)); hero_eyes(0); alive.dress(t + 3, BREEZE(t), long=1.7, wide=1.5); sc = C["scan"]; sc.show(s_, ("#ffd23c", "#ffd23c", "#ff5a4a", "#ffffff")[i]); sc.follow(f * .9 + up * .35, .78); c = sc.root.location.copy(); fl = math.exp(-(t - T[i][0]) * 8); L = []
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


def reach(q, y=1.16):
    """the old arm is stretched out until the tip of one finger stands on the fist"""
    elder((0, y, 0), 0, 1, q.t); fly(1.30, (-.10, -.36, .98), 180, pitch=6); hero_eyes(1); alive.dress(q.t + 3, Vector((.4, -2.4, .3)), long=1.7, wide=1.5); m_ = CT[4]; f_, s_ = P.fwd(0), P.side_r(0); sh = P.bone_w(m_, "upperarm01.R"); a = P.bone_w(hero, "finger3-1.R"); goal = a + Vector((.012, .002, -.012)); T = goal - f_ * .20
    for _ in range(5):                                                       # the hand is led until the finger tip stands on the fist
        arms(m_, 0, (T, sh + s_ * .5 - up * .8, f_ + up * .10, up * .8 - s_ * .5)); point(); e_ = goal - P.bone_w(m_, "finger2-3.R", True); T = T + e_
    el, wr = P.bone_w(m_, "lowerarm01.R"), P.bone_w(m_, "lowerarm02.R", True); o = PL.G["sleeve"]; A, B_ = sh.lerp(el, .25), el.lerp(wr, .45); o.location = A; o.rotation_euler = (B_ - A).to_track_quat("Z", "Y").to_euler(); o.scale = (1.15, 1.15, (B_ - A).length); bpy.context.view_layer.update(); return a, goal, round(e_.length, 4)


def tip(q):
    """close: a burning fist, and one old finger that does not even bend"""
    a, goal, off = reach(q); print("TIP off by", off)
    c = a + Vector((.95 - .12 * q.d, -.02, .10)); rn = random.Random(int(q.t * 15)); L = lights(1, 0, c, *body_axes_()); h = goal
    L += [([h + Vector((0, math.cos(g), math.sin(g))) * r_ * rn.uniform(.8, 1.2) + Vector((.04, 0, 0)) for r_ in (.05, .10, .16, .24)], .0022, .9, 1) for g in [rn.uniform(0, 6.28) for _ in range(9)]]
    return CB(time=q.t, cam=(c, a + Vector((0, .13, 0)), 0, 38), light=L, shake=.006, zap=[(h, "ring", (q.u * 1.1) % .95, .075)])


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
CUT = [("finger", E_(), finger, 3.0), ("gone", E_(), gone, 4.4), ("tip", E_(), tip, 2.4), ("comes", scene(hero, mia, CT[4], old=True), comes, 3.0), ("digits", scene(hero, scan=True), digits, 8.6), ("fifty", scene(CT[4], old=True), fifty, 2.6), ("nine", scene(mia, CT[4], old=True), nine, 4.0), ("through", scene(hero), through, 2.4), ("bear", scene(bear=True), bear, 5.0), ("alone", scene(hero, bear=True), alone, 3.6)]
SHOTS, STEP, END = timeline(CUT, ("finger", "through"))
