"""The Signal Beyond the Wall - chapters 1-6 + final. One engine: sets, a living hero, a shot table per chapter.
usage: python3 film.py <chapter> <set> [scale] [step] [frames]
   chapter: ch1..ch6, final     set: station | city | tunnel | green | lab
   renders every <step>-th frame (2 = animation on twos) of the shots that use <set> into out/signal/<chapter>/
   frames: optional comma list (shot checks)
"""
import sys, os, math, random, time, zlib
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import world as W  # noqa: E402
import hero3 as H  # noqa: E402
import test_frames as TF  # noqa: E402
import screens as SC  # noqa: E402
import bpy, bmesh  # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402
from demo import ease, back, span, lerp, clamp  # noqa: E402

R = math.radians
FPS = W.FPS
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
OUT = os.environ.get("SIGNAL_OUT", os.path.join(ROOT, "out", "signal"))


def yaw_to(dx, dy):
    return math.degrees(math.atan2(dx, -dy))


def V(*a):
    return Vector(a)


# ================================================================== terrain (green world)
def th(x, y):
    r = 9 * math.sin(x / 110 + 0.7) * math.cos(y / 140) + 6 * math.sin(y / 90 + 1.3) + 22 * math.sin(x / 400) * math.sin(y / 330 + 0.5)
    if y < 1000:  # the hero's route from the wall stays gentle
        k = clamp(abs(x) / 70)
        r *= 0.15 + 0.85 * k * k
    if y < 40:
        r *= clamp((y + 60) / 100) ** 2
    r += 55 * math.exp(-((x - 260) ** 2 + (y - 1300) ** 2) / (2 * 110 ** 2))  # hill of the northern tower
    rx = river_x(y)
    r -= 7 * math.exp(-((x - rx) / 25) ** 2) if 150 < y < 1700 else 0
    if y > 2100:  # mountains beyond
        m = clamp((y - 2100) / 600)
        r += m * (260 + 120 * math.sin(x / 230) + 90 * math.sin(x / 97 + 2)) * (0.6 + 0.4 * math.sin(y / 180))
    return r


def river_x(y):
    return -170 + 70 * math.sin(y / 260)


# ================================================================== shared material helpers
def set_image(mat, path):
    for n in bpy.data.materials[mat].node_tree.nodes:
        if n.type == "TEX_IMAGE":
            n.image = bpy.data.images.load(path, check_existing=True)


def set_emit(mat, s):
    for n in bpy.data.materials[mat].node_tree.nodes:
        if n.type == "EMISSION":
            n.inputs[1].default_value = s


def holo_mat(name, img):
    """additive hologram: transparent + emission from the image"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        pass
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(img, check_existing=True)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs[1].default_value = 2.2
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    add = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(tex.outputs["Color"], em.inputs["Color"])
    nt.links.new(tr.outputs[0], add.inputs[0])
    nt.links.new(em.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], out.inputs["Surface"])
    return m


def sky_nodes():
    """returns (ramp, background) of the world made by W.world_sky"""
    nt = bpy.context.scene.world.node_tree
    ramp = next(n for n in nt.nodes if n.type == "VALTORGB")
    return ramp, nt.nodes["Background"]


def set_sky(top, hor, strength):
    ramp, bg = sky_nodes()
    ramp.color_ramp.elements[0].color = W.C(hor)
    ramp.color_ramp.elements[1].color = W.C(top)
    bg.inputs["Strength"].default_value = strength


# ================================================================== sets
G = {}  # handles to dynamic things of the built set


def station_set():
    TF.station()
    W.text_png(["02:16"], os.path.join(W.TMP, "clock16.png"), (512, 200), fg=(255, 60, 40), bg=(10, 4, 4), font=150)
    W.text_png(["05:42"], os.path.join(W.TMP, "clock542.png"), (512, 200), fg=(255, 60, 40), bg=(10, 4, 4), font=150)
    W.light("POINT", (-0.45, 0.75, 1.02), 0.0, (1.0, 0.62, 0.25), 0.1).name = "radioglow"
    dark = bpy.data.materials["darkmetal"]
    # terminal monitor on top of the rack
    W.box("term", (0.52, 0.4, 0.4), (0.75, 1.22, 1.62), dark, bevel=0.02)
    W.panel("termglass", 0.44, 0.32, (0.75, 1.016, 1.63), W.emis("termscr", "#88ffaa", 1.6, img=SC.records(0)))
    W.light("POINT", (0.75, 0.75, 1.62), 0.0, (0.45, 1.0, 0.6), 0.2).name = "termglow"
    # papers and tape reels: hours of searching
    paper = W.pbr("paper", "#e8e4d8", "#cfc9b8", rough=0.9, scale=3)
    rnd = random.Random(4)
    for i in range(14):
        W.box("pp%d" % i, (0.21, 0.29, 0.002), (rnd.uniform(-0.1, 1.3), rnd.uniform(0.75, 0.9), 0.792 + i * 0.002), paper,
              rot=(0, 0, rnd.uniform(-0.6, 0.6)))
    for i in range(3):
        W.cyl("reel%d" % i, 0.09, 0.025, (1.25 + i * 0.05, 0.9, 0.81 + i * 0.026), W.pbr("reel", "#2a2a2e", rough=0.4, metal=0.5))
    W.light("POINT", (0.75, 0.2, 2.6), 8, (0.7, 0.78, 1.0), 0.6)  # soft fill on the hero
    # keyboard tray on the front of the rack (the hero types here)
    W.box("kbtray", (0.62, 0.26, 0.025), (0.75, 0.865, 0.985), dark, bevel=0.004)
    kb = SC.keyboard_png() if hasattr(SC, "keyboard_png") else None
    W.box("kbd", (0.46, 0.16, 0.022), (0.75, 0.84, 1.008), W.pbr("kbcase", "#2c2e33", rough=0.6, scale=4), bevel=0.004)
    if kb:
        W.panel("kbkeys", 0.44, 0.14, (0.75, 0.84, 1.0195), W.emis("kbkeys", "#ffffff", 0.35, img=kb)).rotation_euler = (0, 0, 0)


def crowd(n=150, seed=3, avoid=None):
    """simple figures (round heads, coats) walking along the avenue; returns list of dicts"""
    rnd = random.Random(seed)
    coats = ["#3b4250", "#5a4a3c", "#2f3a33", "#6b6f78", "#4a3540", "#7a6a55", "#2c3448", "#55606a"]
    skins = ["#e9c7a5", "#c99a78", "#a87656", "#f0d3b8", "#7d5238"]
    out = []
    for i in range(n):
        x = rnd.uniform(-7.2, 7.2)
        y = rnd.uniform(-6, 125)
        if avoid and abs(x - avoid[0]) < 0.9 and avoid[1] - 3 < y < avoid[2] + 3:
            x += 1.8 if x > avoid[0] else -1.8
        hgt = rnd.uniform(1.6, 1.85)
        coat = W.pbr("coat%d" % (i % 8), coats[i % 8], rough=0.8, scale=6) if ("coat%d" % (i % 8)) not in bpy.data.materials \
            else bpy.data.materials["coat%d" % (i % 8)]
        skin = bpy.data.materials.get("skinc%d" % (i % 5)) or W.pbr("skinc%d" % (i % 5), skins[i % 5], rough=0.6, scale=3)
        pants = bpy.data.materials.get("pantc") or W.pbr("pantc", "#1d2026", rough=0.8, scale=5)
        root = bpy.data.objects.new("fig%d" % i, None)
        bpy.context.scene.collection.objects.link(root)
        parts = []
        b = W.cyl("figb%d" % i, 0.2, hgt * 0.42, (0, 0, hgt * 0.68), coat, verts=12)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.13, location=(0, 0, hgt * 0.93))
        hd = bpy.context.object
        hd.data.materials.append(skin)
        bpy.ops.object.select_all(action="DESELECT")
        legs = []
        for sd in (-1, 1):
            lg = W.cyl("figl%d_%d" % (i, sd), 0.075, hgt * 0.47, (0, 0, 0), pants, verts=8)
            for v in lg.data.vertices:
                v.co.z -= hgt * 0.235
            lg.location = (sd * 0.1, 0, hgt * 0.47)
            legs.append(lg)
        for o in [b, hd] + legs:
            o.parent = root
        out.append(dict(root=root, legs=legs, x=x, y=y, dir=rnd.choice((-1, 1)), sp=rnd.uniform(1.0, 1.5),
                        ph=rnd.uniform(0, 6.28), face=rnd.uniform(-20, 20)))
    return out


def city_set():
    TF.city_wall(day=False)
    TF.screens_tower()
    for nm in ("butt0",):
        if nm in bpy.data.objects:
            bpy.data.objects.remove(bpy.data.objects[nm], do_unlink=True)
    rnd = random.Random(21)
    k = 0
    for gx in range(-300, 301, 28):
        for gy in range(-120, 300, 28):
            if abs(gx) < 26 or gy > 236 or rnd.random() < 0.18:
                continue
            w = rnd.uniform(10, 20)
            h = rnd.uniform(18, 70)
            W.box("cb%d" % k, (w, w, h), (gx + rnd.uniform(-3, 3), gy + rnd.uniform(-3, 3), h / 2),
                  W.windows_mat("cf%d" % (k % 24), seed=k % 24, lit=0.22, bay=1.8, floor=3.3))
            k += 1
    W.box("avend", (70, 20, 90), (0, -48, 45), W.windows_mat("avendm", seed=3, lit=0.25, bay=1.8, floor=3.3))
    # more screens along the avenue
    gov = os.path.join(W.TMP, "gov.png")
    W.box("s2back", (0.5, 12.6, 7.3), (-7.9, 72, 22), bpy.data.materials["scrframe"])
    W.panel("scr2", 12, 6.75, (-7.6, 72, 22), W.emis("scr2", "#ffffff", 1.6, img=gov), face="+X")
    W.box("s3back", (0.5, 12.6, 7.3), (7.9, 96, 28), bpy.data.materials["scrframe"])
    W.panel("scr3", 12, 6.75, (7.6, 96, 28), W.emis("scr3", "#ffffff", 1.6, img=gov), face="+X", rot_z=R(180))
    W.box("s4back", (30.6, 1.0, 17.5), (-1, 161, 55), bpy.data.materials["scrframe"])
    W.panel("scr4", 30, 16.9, (-1, 160.4, 55), W.emis("scr4", "#ffffff", 1.6, img=gov))
    # the gate in the wall (opens in the final) + daylight behind it
    import gateset
    G["gate"] = gateset.build()
    W.light("SUN", (0, 0, 60), 0.0, (1.0, 0.95, 0.85), rot=(R(40), 0, R(200))).name = "daysun"
    if os.environ.get("OLDCROWD"):
        G["crowd"] = crowd(150, avoid=(1.0, 0, 30))
    else:
        import citizens
        G["crowd"] = citizens.build_crowd(int(os.environ.get("NCROWD", "110")), avoid=(1.0, 0, 30))
        G["crowd_tint"] = W.tint_hero(bpy.data.collections["crowd"])
    G["lamps"] = [o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type in ("POINT", "SPOT")]


def city_tod(mode):
    day = mode == "day"
    if day:
        set_sky("#8aa6cc", "#f0dcb8", 1.7)
    else:
        set_sky("#060a16", "#1c2642", 0.6)
    bpy.data.objects["daysun"].data.energy = 6.0 if day else 0.0
    for o in G["lamps"]:
        if o.name not in ("daysun",) and o.data.type == "SPOT":
            o.data.energy = 0.0 if day else 4e6
    G["mist"]("#c9c4b8" if day else "#1a2440", 60 if day else 40, 1600 if day else 1400, 0.55 if day else 0.75)


def crowd_update(t, mode="walk", gather=None):
    if G["crowd"] and "rig" in G["crowd"][0]:
        return crowd_update2(t, mode, gather)
    for c in G["crowd"]:
        r = c["root"]
        if mode == "walk":
            y = c["y"] + c["dir"] * c["sp"] * t
            y = -6 + (y + 6) % 131
            ph = c["ph"] + t * c["sp"] * 5.6
            r.location = (c["x"], y, abs(math.sin(ph)) * 0.04)
            r.rotation_euler = (0, 0, 0 if c["dir"] > 0 else R(180))
            sw = 26 * math.sin(ph)
            c["legs"][0].rotation_euler = (R(sw), 0, 0)
            c["legs"][1].rotation_euler = (R(-sw), 0, 0)
        else:  # gathered, standing, facing the screen/wall (+y), tiny sway
            r.location = (c["x"], c["y"] * 0.55 + 8, 0)
            look = c["face"] * (1 - gather) if gather is not None else c["face"]
            r.rotation_euler = (0, R(1.5 * math.sin(t * 0.8 + c["ph"])), R(look))
            for lg in c["legs"]:
                lg.rotation_euler = (0, 0, 0)


def crowd_update2(t, mode="walk", gather=None):
    for c in G["crowd"]:
        r = c["rig"]
        r.scale = (c["sc"],) * 3
        if mode == "walk" and not c["idle"]:
            y = c["y"] + c["dir"] * c["sp"] * t
            y = -6 + (y + 6) % 131
            ph = c["ph"] + t * c["sp"] / WALK_V * (2 * math.pi / WALK_T)
            r.location = (c["x"], y, 0)
            r.rotation_euler = (0, 0, R(180 if c["dir"] > 0 else 0))
            if MOCAP:
                ps = mocap_walk(ph, 1.0)
                r.location = Vector(r.location) + Matrix.Rotation(r.rotation_euler.z, 3, "Z") @ ps["_off"]
                apply_pose(r, ps)
            else:
                __import__("human").pose(r, **walk_pose(ph, 0.85))
        else:
            if mode == "walk":  # a few people stand and chat on the avenue
                r.location = (c["x"], c["y"], 0)
                yaw = 90 if c["x"] < 0 else -90
                yaw += c["face"]
            else:  # gathered, facing the screens / the wall (+y)
                r.location = (c["x"], c["y"] * 0.55 + 8, 0)
                look = c["face"] * (1 - gather) if gather is not None else c["face"]
                yaw = 180 + look
            r.rotation_euler = (0, 0, R(yaw))
            d = H.relaxed(34, -38)
            sw = math.sin(t * 0.8 + c["ph"])
            d["spine03"] = (2, 1.5 * sw, 0)
            d["head"] = (4 if mode != "walk" else 0, 0, 6 * math.sin(t * 0.5 + c["ph"] * 2))
            apply_pose(r, d)


def tunnel_set():
    W.world_sky("#020304", "#05070a", 0.1)
    conc = W.pbr("tconc", "#4b4d50", "#36383b", rough=0.85, scale=1.2, bump=0.35)
    wet = W.pbr("twet", "#1c1d1f", "#26282b", rough=0.18, scale=1.5, bump=0.1, rough_var=0.4)
    metal = W.pbr("tmetal", "#5d636b", "#3c4148", rough=0.45, metal=0.85, scale=2, bump=0.15)
    W.box("tfloor", (4.4, 66, 0.1), (0, 31, -0.05), wet)
    W.box("twallL", (0.3, 66, 3.8), (-2.2, 31, 1.9), conc)
    W.box("twallR", (0.3, 66, 3.8), (2.2, 31, 1.9), conc)
    W.box("tceil", (4.4, 66, 0.3), (0, 31, 3.8), conc)
    W.box("tback", (4.4, 0.3, 3.8), (0, -1.5, 1.9), conc)
    for sd in (-1, 1):
        for z in (2.9, 3.15):
            W.cyl("pipe%d_%.2f" % (sd, z), 0.08, 66, (sd * 1.9, 31, z), metal, rot=(R(90), 0, 0), verts=12)
    G["tl"] = []
    for i, y in enumerate(range(3, 58, 6)):
        W.box("tlamp%d" % i, (0.7, 0.18, 0.06), (0, y, 3.62), W.emis("tlampm%d" % (i % 3), "#ffe1b0", 12))
        l = W.light("POINT", (0, y, 3.4), 70, (1.0, 0.8, 0.55), 0.3)
        G["tl"].append(l)
    # the massive metal door
    W.box("dframe", (4.4, 0.6, 0.5), (0, 60, 3.55), metal)
    W.box("tdoor", (4.0, 0.35, 3.4), (0, 60.1, 1.7), W.pbr("doorm", "#4a4f56", "#33373d", rough=0.5, metal=0.9, scale=1.5, bump=0.4))
    for z in (0.6, 1.7, 2.8):
        W.box("drib%.1f" % z, (4.0, 0.1, 0.12), (0, 59.88, z), metal)
    W.box("wheel", (0.7, 0.1, 0.7), (0, 59.85, 1.7), W.pbr("wheelm", "#8a2a20", rough=0.5, metal=0.6))
    W.panel("exitsign", 1.6, 0.4, (0, 59.7, 3.25), W.emis("exitm", "#ffffff", 3,
            img=W.text_png(["EXIT 7  AUTHORIZED ONLY"], os.path.join(W.TMP, "exit7.png"), (1024, 256), fg=(255, 230, 200), bg=(120, 20, 10), font=70)))
    W.panel("outlight", 4.2, 3.6, (0, 60.6, 1.8), W.emis("outm", "#f4fbff", 40))
    l = W.light("AREA", (0, 60.4, 1.8), 0.0, (1.0, 0.97, 0.9), 3.5, target=(0, 40, 1.2))  # opened: 1200 W
    l.name = "outarea"


def lattice_tower(name, x, y, h, z0=None, blink="blinkA"):
    z0 = th(x, y) if z0 is None else z0
    st = bpy.data.materials.get("steel") or W.pbr("steel", "#4b4f55", "#3a3d42", rough=0.55, metal=0.8, scale=3)
    w = h * 0.12
    legs = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            a = Vector((x + sx * w, y + sy * w, z0))
            b = Vector((x + sx * w * 0.15, y + sy * w * 0.15, z0 + h))
            c = (a + b) / 2
            o = W.cyl(name + "leg%d%d" % (sx, sy), h * 0.006 + 0.08, (b - a).length, c, st, verts=6)
            o.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    for i in range(1, 7):
        z = z0 + h * i / 7
        ww = w * (1 - 0.85 * i / 7)
        for sd in range(4):
            ang = sd * math.pi / 2
            cx, cy = x + math.cos(ang) * ww, y + math.sin(ang) * ww
            o = W.box(name + "cb%d%d" % (i, sd), (ww * 2, 0.12, 0.12), (cx, cy, z), st, rot=(0, 0, ang + math.pi / 2))
    bm = bpy.data.materials.get(blink) or W.emis(blink, "#ff2a18", 40)
    W.cyl(name + "top", 0.45, 0.9, (x, y, z0 + h + 0.45), bm, verts=12)
    W.cyl(name + "dish", h * 0.04, 0.3, (x + w * 0.2, y, z0 + h * 0.8), st, rot=(R(80), 0, R(20)), verts=16)
    return Vector((x, y, z0 + h))


TOWERS = [(20, 330, 42), (-80, 420, 36), (120, 520, 48), (-160, 600, 40), (90, 780, 44), (-60, 1050, 50), (200, 950, 38),
          (-260, 900, 46), (330, 700, 40)]
NT = (260.0, 1300.0)  # the northern tower


def green_set():
    W.world_sky("#4f86c6", "#cfe3f0", 1.0)
    rnd = random.Random(9)
    # terrain
    bm = bmesh.new()
    nx, ny = 170, 200
    x0, x1, y0, y1 = -1500, 1500, -120, 3400
    vs = []
    for j in range(ny + 1):
        row = []
        y = y0 + (y1 - y0) * (j / ny) ** 1.0
        for i in range(nx + 1):
            u = i / nx
            x = x0 + (x1 - x0) * u
            row.append(bm.verts.new((x, y, th(x, y))))
        vs.append(row)
    for j in range(ny):
        for i in range(nx):
            bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
    me = bpy.data.meshes.new("terrain")
    bm.to_mesh(me)
    bm.free()
    ter = bpy.data.objects.new("terrain", me)
    bpy.context.scene.collection.objects.link(ter)
    for p in me.polygons:
        p.use_smooth = True
    ter.data.materials.append(W.pbr("grass", "#4d7a32", "#6d8f3c", rough=0.95, scale=0.08, bump=0.3, rough_var=0.1))
    # finer ground near the route (the coarse grid would show facets in close shots)
    W.box("path", (5, 1000, 0.05), (0, 450, th(0, 450) * 0 + 0.0), W.pbr("dirt", "#7b6a4f", "#65563f", rough=0.95, scale=0.6, bump=0.3))
    bpy.data.objects["path"].hide_render = True  # route is built as strips below
    dirt = bpy.data.materials["dirt"]
    for k in range(0, 1000, 10):
        y = k - 30
        W.box("pth%d" % k, (2.4, 10.4, 0.2), (0, y + 5, th(0, y + 5) - 0.07), dirt, rot=(math.atan2(th(0, y + 10) - th(0, y), 10), 0, 0))
    # river
    water = W.pbr("water", "#2b5a70", "#356f88", rough=0.05, metal=0.0, scale=0.2, bump=0.05, rough_var=0.05)
    bm = bmesh.new()
    prev = None
    for k in range(0, 161):
        y = 150 + k * 10
        x = river_x(y)
        a = bm.verts.new((x - 14, y, th(x, y) + 1.2))
        b = bm.verts.new((x + 14, y, th(x, y) + 1.2))
        if prev:
            bm.faces.new((prev[0], prev[1], b, a))
        prev = (a, b)
    me = bpy.data.meshes.new("river")
    bm.to_mesh(me)
    bm.free()
    rv = bpy.data.objects.new("river", me)
    bpy.context.scene.collection.objects.link(rv)
    rv.data.materials.append(water)
    # tree prototypes -> instances
    proto = bpy.data.collections.new("trees")
    leaf = [W.pbr("leaf%d" % i, c, rough=0.85, scale=2, bump=0.4) for i, c in enumerate(("#2f5a24", "#3c6b2a", "#4a7a30"))]
    bark = W.pbr("tbark", "#4a3a2a", rough=0.9, scale=4)
    protos = []
    for k in range(3):
        objs = []
        tr = W.cyl("pt_trunk%d" % k, 0.35, 4, (0, 0, 2), bark, verts=8)
        objs.append(tr)
        for m in range(3):
            bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=3.2 - m * 0.8 + k * 0.3, depth=5 - m, location=(0, 0, 4 + m * 2.4 + k * 0.4))
            c = bpy.context.object
            c.data.materials.append(leaf[(k + m) % 3])
            objs.append(c)
        if k == 2:  # broadleaf: a blob crown
            for o in objs[1:]:
                bpy.data.objects.remove(o, do_unlink=True)
            objs = objs[:1]
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=4.2, location=(0, 0, 6.5))
            c = bpy.context.object
            c.scale = (1, 1, 0.8)
            c.data.materials.append(leaf[1])
            objs.append(c)
        sub = bpy.data.collections.new("treeP%d" % k)
        for o in objs:
            for cc in list(o.users_collection):
                cc.objects.unlink(o)
            sub.objects.link(o)
        protos.append(sub)
    n = 0
    tries = 0
    while n < 1900 and tries < 9000:
        tries += 1
        x, y = rnd.uniform(-1100, 1100), rnd.uniform(60, 2300)
        if abs(x) < 22 and y < 1000:
            continue
        if abs(x - river_x(y)) < 30:
            continue
        if (x + 40) ** 2 + (y - 700) ** 2 < 45 ** 2 or (x - NT[0]) ** 2 + (y - NT[1]) ** 2 < 60 ** 2:
            continue
        if any((x - a) ** 2 + (y - b) ** 2 < 30 ** 2 for a, b, _ in TOWERS):
            continue
        if 150 < x < 280 and 1150 < y < 1320 and abs((y - 1210) - (x - 205) * 1.2) < 40:
            continue
        if 1650 < y < 2050 and abs(x) < 330 and rnd.random() < 0.7:
            continue
        e = bpy.data.objects.new("tree%d" % n, None)
        e.instance_type = "COLLECTION"
        e.instance_collection = protos[rnd.randrange(3)]
        s = rnd.uniform(0.7, 1.5)
        e.scale = (s, s, s * rnd.uniform(0.9, 1.3))
        e.location = (x, y, th(x, y) - 0.3)
        e.rotation_euler = (0, 0, rnd.uniform(0, 6.28))
        bpy.context.scene.collection.objects.link(e)
        n += 1
    # near-route trees (detail for close shots), a few dozen
    for i in range(70):
        y = rnd.uniform(40, 980)
        x = rnd.choice((-1, 1)) * rnd.uniform(9, 40)
        e = bpy.data.objects.new("ntree%d" % i, None)
        e.instance_type = "COLLECTION"
        e.instance_collection = protos[rnd.randrange(3)]
        s = rnd.uniform(0.8, 1.4)
        e.scale = (s, s, s)
        e.location = (x, y, th(x, y) - 0.3)
        bpy.context.scene.collection.objects.link(e)
    # keep the ch4 opening view (camera -> hero -> lab door) clear of trees
    import mathutils as _mu
    a_, b_ = _mu.Vector((-14, 655)), _mu.Vector((-40, 692))
    for o in [o for o in bpy.context.scene.collection.objects if o.name.startswith(("tree", "ntree"))]:
        q = _mu.Vector(o.location[:2])
        t_ = max(0.0, min(1.0, (q - a_).dot(b_ - a_) / (b_ - a_).length_squared))
        if (q - (a_ + (b_ - a_) * t_)).length < 9.0:
            bpy.data.objects.remove(o)
    # the city wall seen from outside, with the small door the hero came through
    wallm = W.pbr("owall", "#5d5f63", "#4a4c50", rough=0.9, scale=0.08, bump=0.4)
    W.box("owL", (1200, 40, 260), (-602.5, -80, 130), wallm)
    W.box("owR", (1200, 40, 260), (602.5, -80, 130), wallm)
    W.box("owT", (5, 40, 255.5), (0, -80, 132.25), wallm)
    W.box("odark", (5, 1, 4.5), (0, -99, 2.25), W.emis("odarkm", "#2a2c30", 1))
    red = bpy.data.materials.get("warnout") or W.emis("warnout", "#ff2a1a", 40)
    for i in range(-30, 31):
        W.box("owl%d" % i, (2, 2, 2), (i * 40, -62, 262), red)
    if not os.environ.get("NOEXIT"):
        import exitset
        exitset.retexture(th, river_x)
        exitset.build_exit(th)
    # ruins of a modern city in the distance, overgrown
    rmat = W.pbr("ruin", "#6c706c", "#4f5a4c", rough=0.95, scale=0.15, bump=0.5)
    for i in range(80):
        x, y = rnd.uniform(-330, 330), rnd.uniform(1680, 2050)
        w = rnd.uniform(14, 34)
        h = rnd.uniform(25, 150)
        W.box("ruin%d" % i, (w, w, h), (x, y, th(x, y) + h / 2 - 3), rmat, rot=(rnd.uniform(-0.06, 0.06), rnd.uniform(-0.06, 0.06), rnd.uniform(0, 1)))
    # communication towers (blink in three phases)
    G["towers"] = []
    for i, (x, y, h) in enumerate(TOWERS):
        G["towers"].append(lattice_tower("tw%d" % i, x, y, h, blink="blink%s" % "ABC"[i % 3]))
    # the northern tower with a platform, a cabinet (the device) and a satellite dish
    z0 = th(*NT)
    G["ntop"] = lattice_tower("ntower", NT[0], NT[1], 70, z0=z0, blink="blinkA")
    pz = z0 + 12
    G["pz"] = pz
    st = bpy.data.materials["steel"]
    W.box("platform", (9, 9, 0.35), (NT[0], NT[1], pz - 0.18), st)
    for sx, sy, lx, ly in ((0, 4.4, 9, 0.08), (0, -4.4, 9, 0.08), (4.4, 0, 0.08, 9), (-4.4, 0, 0.08, 9)):
        W.box("rail%.1f%.1f" % (sx, sy), (lx, ly, 0.06), (NT[0] + sx, NT[1] + sy, pz + 1.05), st)
    for k in range(-4, 5, 2):
        for sx, sy in ((k, 4.4), (k, -4.4), (4.4, k), (-4.4, k)):
            W.box("post%d%.1f%.1f" % (k, sx, sy), (0.06, 0.06, 1.05), (NT[0] + sx, NT[1] + sy, pz + 0.52), st)
    for sx in (-1, 1):
        for sy in (-1, 1):
            W.cyl("pleg%d%d" % (sx, sy), 0.25, 12, (NT[0] + sx * 4, NT[1] + sy * 4, z0 + 6), st, verts=8)
    import towerdev
    towerdev.dish("bigdish", (NT[0] - 2.5, NT[1] + 2.5, pz + 2.6), 2.0, W.pbr("dishm", "#d8dcde", rough=0.4, metal=0.2, scale=2),
                  tilt=R(-30), yaw=R(200), post=2.6, post_mat=st)
    G["dev"] = towerdev.build(NT, pz, (NT[0] - 2.5, NT[1] + 2.5, pz))
    # the research facility
    fz = th(-40, 700)
    fac = W.pbr("facility", "#8a8c86", "#6e706a", rough=0.85, scale=0.6, bump=0.3)
    W.box("facil", (40, 20, 8), (-40, 700, fz + 4), fac)
    W.box("facroof", (42, 22, 0.6), (-40, 700, fz + 8.3), W.pbr("froof", "#5a5c58", rough=0.8, scale=1))
    W.box("facdoor", (2.2, 0.2, 2.6), (-40, 689.9, fz + 1.3), W.pbr("fdoor", "#6a6458", "#55503f", rough=0.9, scale=2, bump=0.5))
    W.panel("facsign", 4, 0.8, (-40, 689.75, fz + 3.6), W.emis("facsign", "#ffffff", 0.6,
            img=W.text_png(["FACILITY A"], os.path.join(W.TMP, "facsign.png"), (1024, 200), fg=(40, 40, 40), bg=(190, 185, 170), font=110, glow=False)))
    W.cyl("facdish", 3, 0.4, (-30, 703, fz + 11), fac, rot=(R(55), 0, R(160)), verts=24)
    # birds
    bmat = W.pbr("bird", "#1a1a1a", rough=0.8)
    G["birds"] = []
    for i in range(18):
        wings = []
        root = bpy.data.objects.new("bird%d" % i, None)
        bpy.context.scene.collection.objects.link(root)
        root.scale = (3, 3, 3)
        for sd in (-1, 1):
            o = W.box("bw%d%d" % (i, sd), (0.9, 0.3, 0.04), (0, 0, 0), bmat)
            for v in o.data.vertices:
                v.co.x += sd * 0.45
            o.parent = root
            wings.append((o, sd))
        W.box("bb%d" % i, (0.15, 0.5, 0.15), (0, 0, 0), bmat).parent = root
        G["birds"].append(dict(root=root, wings=wings, p=Vector((rnd.uniform(-60, 60), rnd.uniform(-10, 160), rnd.uniform(25, 70))),
                               v=Vector((rnd.uniform(6, 9), rnd.uniform(-2, 2), 0)), ph=rnd.uniform(0, 6)))
    # lights across the landscape (chapter 6), in 6 waves by distance from the tower
    lm = [W.emis("glow%d" % k, "#ffd9a0", 0.0) for k in range(6)]
    for i in range(700):
        a, r_ = rnd.uniform(0, 6.28), rnd.uniform(40, 1300)
        x, y = NT[0] + math.cos(a) * r_, NT[1] + math.sin(a) * r_
        if y < -40:
            continue
        k_ = min(5, int(r_ / 220))
        o = W.cyl("gl%d" % i, 0.9, 0.9, (x, y, th(x, y) + 1.2), lm[k_], verts=6)
        G.setdefault("glows", []).append((o, k_))
    if os.environ.get("GLOWDBG"):
        for k in range(6):
            for n in lm[k].node_tree.nodes:
                if n.type == "EMISSION":
                    n.inputs[0].default_value = (1, 0, 1, 1)
    # pulse rings from the towers (chapter 6)
    G["rings"] = []
    for i, top in enumerate(G["towers"] + [G["ntop"]]):
        bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.015, location=top)
        o = bpy.context.object
        o.data.materials.append(W.emis("ringm%d" % i, "#7fe8ff", 0.0))
        o.rotation_euler = (0, 0, 0)
        G["rings"].append((o, i * 0.37))
    # the distant structure beyond the mountains (final)
    stm = W.emis("structm", "#bfe8ff", 0.0)
    smat = W.pbr("structb", "#2c3038", rough=0.4, metal=0.8)
    bpy.ops.mesh.primitive_torus_add(major_radius=260, minor_radius=16, location=(120, 4200, 760))
    ring = bpy.context.object
    ring.rotation_euler = (R(90), 0, 0)
    G["sobjs"] = [ring]
    ring.data.materials.append(smat)
    G["sobjs"].append(W.cyl("spire", 18, 1100, (120, 4200, 550), smat, verts=16))
    G["slights"] = []
    for k in range(24):
        a = k / 24 * 2 * math.pi
        m = bpy.data.materials.get("sl%d" % (k % 8)) or W.emis("sl%d" % (k % 8), "#bfe8ff", 0.0)
        G["sobjs"].append(W.box("sl%d" % k, (14, 14, 14), (120 + math.cos(a) * 260, 4180, 760 + math.sin(a) * 260), m))
    for k in range(8):
        G["sobjs"].append(W.box("spl%d" % k, (24, 24, 24), (120, 4180, 300 + k * 110), bpy.data.materials["sl%d" % k]))
    sd = W.cyl("sundisk", 160, 1, (-300, 6000, 200), W.emis("sunm", "#ffd9a0", 8), rot=(R(90), 0, 0), verts=32)
    G["sun"] = W.light("SUN", (0, 0, 100), 4.0, (1.0, 0.96, 0.88), rot=(R(50), 0, R(150)))


def green_tod(mode):
    sun = G["sun"]
    sd = bpy.data.objects["sundisk"]
    if mode == "day":
        set_sky("#4f86c6", "#d8e8f2", 1.0)
        sun.data.energy, sun.data.color, sun.rotation_euler = 4.0, (1.0, 0.96, 0.88), (R(48), 0, R(150))
        G["mist"]("#cddde8", 120, 2600, 0.6)
        sd.hide_render = True
    elif mode == "dusk":
        set_sky("#151a3a", "#d0705a", 0.55)
        sun.data.energy, sun.data.color, sun.rotation_euler = 1.0, (1.0, 0.5, 0.32), (R(84), 0, R(210))
        G["mist"]("#5a4a64", 90, 2400, 0.65)
        sd.hide_render = True
    else:  # sunrise in the north (+y)
        set_sky("#36598a", "#ffb478", 0.95)
        sun.data.energy, sun.data.color, sun.rotation_euler = 3.0, (1.0, 0.72, 0.48), (R(-80), 0, R(8))
        G["mist"]("#f0b88c", 100, 2600, 0.55)
        sd.hide_render = False


def green_update(t, ex):
    for b in G["birds"]:
        p = b["p"] + b["v"] * t
        p.x = -80 + (p.x + 80) % 200
        b["root"].location = p
        b["root"].rotation_euler = (0, 0, math.atan2(b["v"].y, b["v"].x) - math.pi / 2)
        f = math.sin(t * 9 + b["ph"]) * 35
        for o, sd in b["wings"]:
            o.rotation_euler = (0, R(sd * f), 0)
    for k, m in enumerate("ABC"):
        on = (math.sin(t * 3.3 + k * 2.1) > 0.2) or ex.get("tod") == "day" and False
        set_emit("blink" + m, 60 if on else 2)
    lights = ex.get("lights", 0.0)  # 0..6 waves on
    dbg = bool(os.environ.get("GLOWDBG"))
    for k in range(6):
        set_emit("glow%d" % k, 60 if dbg else 25 * clamp(lights - k))
    for o, k in G.get("glows", []):
        o.hide_render = not dbg and clamp(lights - k) <= 0
    rings = ex.get("rings", 0.0)
    for i, (o, off) in enumerate(G["rings"]):
        if rings <= 0:
            o.hide_render = True
            continue
        o.hide_render = False
        u = ((t * 0.5 + off) % 1.0)
        s = 2 + 45 * u
        o.scale = (s, s, s * 0.3)
        set_emit("ringm%d" % i, 8 * rings * (1 - u) ** 1.5)
    dev = ex.get("device", 0.0)
    set_emit("devscr", 1.4 + 1.5 * dev)
    set_emit("devbtn", 3 + 20 * dev)
    bpy.data.objects["devglow"].data.energy = 15 * dev
    if "devimg" in ex:
        set_image("devscr", ex["devimg"])
    for o in G["sobjs"]:
        o.hide_render = "struct" not in ex
    sl = ex.get("struct", 0.0)  # 0..8
    for k in range(8):
        set_emit("sl%d" % k, 80 * clamp(sl - k))


def lab_set():
    W.world_sky("#020304", "#04060a", 0.05)
    conc = W.pbr("lconc", "#5a5c5a", "#444644", rough=0.9, scale=1.0, bump=0.35)
    tile = W.pbr("ltile", "#6a6c68", "#52544f", rough=0.6, scale=2, bump=0.2)
    dust = W.pbr("ldust", "#7a7468", "#5e594f", rough=0.95, scale=3, bump=0.3)
    W.box("lfloor", (14, 44, 0.1), (0, 20, -0.05), tile)
    W.box("lcL", (0.3, 24, 3.0), (-1.7, 12, 1.5), conc)
    W.box("lcR", (0.3, 24, 3.0), (1.7, 12, 1.5), conc)
    W.box("lceil", (14, 44, 0.3), (0, 20, 3.1), conc)
    W.box("lroomL", (0.3, 18, 3.0), (-6.5, 33, 1.5), conc)
    W.box("lroomR", (0.3, 18, 3.0), (6.5, 33, 1.5), conc)
    W.box("lroomB", (13, 0.3, 3.0), (0, 41.5, 1.5), conc)
    W.box("lroomF1", (4.8, 0.3, 3.0), (-4.1, 24, 1.5), conc)
    W.box("lroomF2", (4.8, 0.3, 3.0), (4.1, 24, 1.5), conc)
    W.box("lstart", (3.4, 0.3, 3.0), (0, -0.2, 1.5), conc)
    rnd = random.Random(12)
    G["flick"] = []
    for i, y in enumerate(range(2, 24, 4)):
        W.box("llamp%d" % i, (0.5, 0.25, 0.08), (1.45, y, 2.6), W.emis("llm%d" % i, "#ff6a2a", 8))
        l = W.light("POINT", (1.2, y, 2.4), 25, (1.0, 0.42, 0.18), 0.2)
        G["flick"].append((l, "llm%d" % i, rnd.uniform(0, 10)))
    dk = W.pbr("ldesk", "#3a3c40", rough=0.6, metal=0.4, scale=3)
    scr = W.emis("lscrdead", "#101418", 1)
    for i in range(8):
        x, y = rnd.choice((-4.5, -2.6, 2.6, 4.5)), rnd.uniform(26, 39)
        if abs(x) < 3 and 31 < y < 38:
            continue
        W.box("ld%d" % i, (1.4, 0.7, 0.05), (x, y, 0.75), dk)
        mon = W.box("lm%d" % i, (0.5, 0.35, 0.4), (x, y, 0.98), dk, rot=(rnd.uniform(-0.3, 0.3) if i % 3 == 0 else 0, 0, rnd.uniform(-0.4, 0.4)))
        W.box("ll%d" % i, (0.05, 0.6, 0.73), (x - 0.6, y, 0.37), dk)
    paper = W.pbr("lpaper", "#d8d2c2", rough=0.9, scale=3)
    for i in range(60):
        W.box("lp%d" % i, (0.21, 0.29, 0.003), (rnd.uniform(-6, 6), rnd.uniform(1, 41), 0.003 + i * 0.0002), paper,
              rot=(0, 0, rnd.uniform(0, 3)))
    for i in range(10):
        W.box("lj%d" % i, (rnd.uniform(0.3, 0.8),) * 2 + (rnd.uniform(0.2, 0.6),), (rnd.uniform(-1.2, 1.2) if i < 5 else rnd.uniform(-6, 6), rnd.uniform(2, 40), 0.2), dust,
              rot=(0, 0, rnd.uniform(0, 3)))
    # old photographs pinned on the corridor wall and the room wall
    frame_m = W.pbr("lframe", "#1c1a18", rough=0.5, metal=0.3, scale=3)
    for i in range(9):  # big framed prints, each under its own small lamp, so they read on a phone
        img = SC.facility_png("ph%d" % i, i) if i % 3 else SC.family_photo()
        y, z, rz = 6 + i * 1.6, 1.55 + 0.06 * math.sin(i), rnd.uniform(-0.04, 0.04)
        W.box("phfr%d" % i, (0.03, 0.98, 0.76), (-1.535, y, z), frame_m, rot=(rz, 0, 0))
        W.panel("photo%d" % i, 0.9, 0.68, (-1.515, y, z), W.emis("phm%d" % i, "#ffffff", 1.1, img=img), face="+X", rot_z=rz)
        W.box("phlamp%d" % i, (0.12, 0.5, 0.05), (-1.45, y, z + 0.55), W.emis("phlm%d" % i, "#ffe2b8", 3))
        W.light("SPOT", (-1.2, y, z + 0.75), 18, (1.0, 0.86, 0.66), 0.1, target=(-1.55, y, z - 0.1)).data.spot_size = math.radians(70)
    # central computer + hologram projector
    W.box("console", (2.4, 0.9, 1.0), (0, 36.2, 0.5), dk, bevel=0.02)
    W.panel("cscr", 1.4, 0.8, (0, 35.74, 1.45), W.emis("cscr", "#88ccff", 1.6, img=SC.plain((5, 8, 12), "dark")))
    W.box("cbtn", (0.16, 0.12, 0.05), (0.5, 35.72, 1.02), W.emis("cbtn", "#40ff80", 4))
    W.cyl("projector", 0.6, 0.12, (0, 33.3, 0.06), dk, verts=32)
    W.cyl("projglow", 0.45, 0.02, (0, 33.3, 0.13), W.emis("projm", "#7fd0ff", 0.0), verts=32)
    G["holo"] = W.panel("holo", 2.6, 2.6, (0, 33.3, 1.75), holo_mat("holom", SC.plain((0, 0, 0), "black")))
    if not os.environ.get("NOSCI"):
        import scientist
        G["sci"] = scientist.Scientist()
        G["sci"].show(False)
    if not os.environ.get("NOHCITY"):
        import holocity
        G["hcity"] = holocity.HoloCity(label_mat=holo_mat("hclabel", SC.plain((0, 0, 0), "black")))
    W.light("POINT", (0, 32.6, 1.7), 0.0, (0.45, 0.75, 1.0), 0.8).name = "hololight"
    W.light("POINT", (0, 30, 2.8), 6, (0.6, 0.7, 0.9), 1.0)
    for i, (x, y) in enumerate(((-5, 27), (5, 30), (-4, 38), (4.5, 39))):  # emergency lights in the room
        W.box("rlamp%d" % i, (0.4, 0.2, 0.08), (x, y, 2.85), W.emis("rlm%d" % i, "#ff6a2a", 8))
        l = W.light("POINT", (x, y, 2.6), 40, (1.0, 0.45, 0.2), 0.3)
        G["flick"].append((l, "rlm%d" % i, 3.0 + i))
    W.light("AREA", (0, 38, 2.9), 25, (0.5, 0.65, 1.0), 4, target=(0, 33, 0))
    # floating dust motes in the light
    G["motes"] = []
    mm = W.emis("mote", "#ffe0c0", 1.5)
    for i in range(90):
        p = Vector((rnd.uniform(-1.4, 1.4), rnd.uniform(1, 38), rnd.uniform(0.3, 2.6)))
        o = W.cyl("mote%d" % i, 0.006, 0.012, p, mm, verts=4)
        G["motes"].append((o, p, rnd.uniform(0, 6)))


def lab_update(t, ex):
    for l, m, ph in G["flick"]:
        v = 1.0
        x = math.sin(t * 7.3 + ph) + math.sin(t * 13.1 + ph * 2)
        if x > 1.5:
            v = 0.15
        if ex.get("alarm"):
            v *= 0.5 + 0.5 * (math.sin(t * 8) > 0)
        l.data.energy = 25 * v
        set_emit(m, 8 * v)
    for o, p, ph in G["motes"]:
        o.location = p + Vector((math.sin(t * 0.3 + ph) * 0.2, 0, math.sin(t * 0.21 + ph) * 0.15 + 0.03 * t))
    hv = ex.get("holo", 0.0)
    h = G["holo"]
    h.scale = (2.6, 2.6 * max(0.02, hv), 1)
    bpy.data.objects["hololight"].data.energy = 30 * hv
    set_emit("projm", 6 * hv)
    for n in bpy.data.materials["holom"].node_tree.nodes:
        if n.type == "EMISSION":
            n.inputs[1].default_value = 2.2 * hv * (0.92 + 0.08 * math.sin(t * 31))
    sci = G.get("sci")
    hc = G.get("hcity")
    if hc:
        hc.update(ex.get("holokey"), ex.get("_tl", 0.0), t, hv, set_image)
    if hc and ex.get("holokey") in ("city_past", "wall_build", "isolate"):
        h.hide_render = True
        if sci:
            sci.show(False)
    elif sci and ex.get("holokey") == "sci":
        sci.show(hv > 0.01)
        sci.update(t, hv)
        h.hide_render = True  # the 3D figure replaces the flat picture
    else:
        if sci:
            sci.show(False)
        h.hide_render = False
        if "holoimg" in ex:
            set_image("holom", ex["holoimg"])
    set_image("cscr", ex.get("cscr", SC.term(["PLAYING: REC 01"], "holo1", fg=(140, 200, 255), bg=(4, 8, 18), font=56)))
    set_emit("cscr", ex.get("cscr_on", 1.6))


# ================================================================== the hero: living poses
def walk_pose(ph, a=1.0):
    d = H.relaxed(34, -38)
    s, c = math.sin(ph), math.cos(ph)
    sw = 24.0 * a
    d["upperleg01__L"] = (-sw * s, 0, d["upperleg01__L"][2])
    d["upperleg01__R"] = (sw * s, 0, d["upperleg01__R"][2])
    d["lowerleg01__L"] = (a * (6 + 38 * max(0.0, c)), 0, 0)
    d["lowerleg01__R"] = (a * (6 + 38 * max(0.0, -c)), 0, 0)
    d["foot__L"] = (a * (-10 * max(0.0, -s)), 0, 0)
    d["foot__R"] = (a * (-10 * max(0.0, s)), 0, 0)
    ua = d["upperarm01__L"]
    d["upperarm01__L"] = (ua[0] - 16 * a * s, ua[1], ua[2])
    ua = d["upperarm01__R"]
    d["upperarm01__R"] = (ua[0] + 16 * a * s, ua[1], ua[2])
    for side in ("L", "R"):
        la = d[f"lowerarm01__{side}"]
        d[f"lowerarm01__{side}"] = (la[0] - 8 * a * abs(s), la[1], la[2])
    d["spine03"] = (3 * a, 5 * a * s, 0)
    d["head"] = (0, -3 * a * s, 0)
    return d


WALK_T = 1.05
WALK_V = 1.15
MOCAP = None
_mc = os.environ.get("MOCAP_WALK", os.path.join(ROOT, "assets", "mocap", "out", "walk_07_01.json"))
if os.path.exists(_mc) and not os.environ.get("NOMOCAP"):
    import json as _json
    from mathutils import Quaternion
    MOCAP = _json.load(open(_mc))
    MOCAP["Q"] = [{k: Quaternion(v) for k, v in fr["q"].items()} for fr in MOCAP["frames"]]
    MOCAP["O"] = [Vector(fr["off"]) for fr in MOCAP["frames"]]
    _ts = float(os.environ.get("MOCAP_TSCALE", "1.12"))  # a touch calmer than the captured stride
    WALK_T = MOCAP["cycle_t"] * _ts
    WALK_V = MOCAP["speed"] / _ts


def _euler_q(e):
    from mathutils import Euler
    return Euler(tuple(math.radians(x) for x in e), "XYZ").to_quaternion()


def mocap_walk(ph, a=1.0):
    """captured walk cycle at phase ph (radians), blended toward the relaxed stance by (1-a)"""
    Q, O = MOCAP["Q"], MOCAP["O"]
    n = len(Q) - 1  # last frame == first step of next cycle
    u = (ph / (2 * math.pi)) % 1.0 * n
    i = int(u)
    f = u - i
    j = (i + 1) % n if i + 1 >= n else i + 1
    rel = {k.replace("__", "."): _euler_q(v) for k, v in H.relaxed(34, -38).items()}
    pose = {}
    for k in set(Q[i]) | set(rel):
        if k in Q[i]:
            q = Q[i][k].slerp(Q[j][k], f)
            if a < 1.0:
                q = rel.get(k, Quaternion()).slerp(q, a)
        else:
            q = rel[k]
        pose[k] = q
    # upright chest and steady head: keep the captured twist / side sway, drop the walker's back arch
    for k, lean in (("spine03", 2.0), ("spine01", 1.5), ("root", None)):
        if k in pose:
            e = pose[k].to_euler("XYZ")
            if lean is not None:
                e.x = math.radians(lean)
                e.y *= 0.8
                e.z *= 0.6
            pose[k] = e.to_quaternion() if lean is not None else pose[k]
    pose["neck01"] = _euler_q((3, 0, 0))
    pose["head"] = _euler_q((4, 0, 0))
    # soft, closed hands while walking (spread fingers read as claws)
    for side, sg in (("L", -1), ("R", 1)):
        for k in (2, 3, 4, 5):
            pose[f"finger{k}-1.{side}"] = _euler_q((22 + 3 * k, 0, 0))
            pose[f"finger{k}-2.{side}"] = _euler_q((34 + 3 * k, 0, 0))
            pose[f"finger{k}-3.{side}"] = _euler_q((20, 0, 0))
        pose[f"finger1-2.{side}"] = _euler_q((15, 0, sg * 10))
        pose[f"wrist.{side}"] = _euler_q((-6, 0, sg * -8))
    off = O[i].lerp(O[j], f) * a
    pose["_off"] = off
    return pose


def hand_ik(rig, targets):
    """hands that really touch things: IK on the forearm chain toward world-space wrist targets
    targets = {"R": ((x, y, z) wrist, (x, y, z) elbow pole), "L": ...}; sides not listed are FK"""
    ik = G.setdefault("ik", {})
    for sd in ("L", "R"):
        key = (rig.name, sd)
        if key not in ik:
            tg = bpy.data.objects.new("ikt_%s" % sd, None)
            pl = bpy.data.objects.new("ikp_%s" % sd, None)
            for o in (tg, pl):
                bpy.context.scene.collection.objects.link(o)
            c = rig.pose.bones["lowerarm02.%s" % sd].constraints.new("IK")
            c.target, c.pole_target = tg, pl
            c.chain_count = 4
            c.use_tail = True
            c.pole_angle = math.radians(-90)
            ik[key] = (c, tg, pl)
        c, tg, pl = ik[key]
        if sd in targets:
            tg.location, pl.location = targets[sd][0], targets[sd][1]
            c.influence = targets[sd][2] if len(targets[sd]) > 2 else 1.0
        else:
            c.influence = 0.0


def apply_pose(rig, pose):
    """pose values: Quaternion or (x, y, z) degrees; keys 'name' or 'name__L'"""
    from mathutils import Quaternion
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion = (1, 0, 0, 0)
    for n, v in pose.items():
        if n.startswith("_"):
            continue
        pb = rig.pose.bones.get(n.replace("__", "."))
        if pb is None:
            continue
        pb.rotation_quaternion = v if isinstance(v, Quaternion) else _euler_q(v)


def hero_at(sh, t, tl):
    """shot hero spec -> (pos, yaw, pose, face, tint)"""
    hs = sh["hero"]
    act = hs.get("act", "stand")
    yaw = hs.get("yaw", 180.0)
    if "yaw1" in hs:
        yaw = lerp(yaw, hs["yaw1"], ease(span(tl, *hs.get("yt", (0, sh["t1"] - sh["t0"])))))
    p_ = hs.get("pos", (0, 0, 0))
    pos = Vector((p_[0], p_[1], 0.0 if isinstance(p_[2], str) else p_[2]))
    br = math.sin(t * 2 * math.pi / 3.6)
    sway = math.sin(t * 2 * math.pi / 5.3)
    if act == "walk":
        a = 1.0 - ease(span(tl, hs.get("stop", 99), hs.get("stop", 99) + 0.7))
        a = a * ease(span(tl, hs.get("start", -1), hs.get("start", -1) + 0.6)) if "start" in hs else a
        fd = Vector((math.sin(R(yaw)), -math.cos(R(yaw)), 0))
        # distance integrates the amplitude (fine steps)
        n = max(1, int(tl * 48))
        dist, ph = 0.0, 0.0
        for i in range(n):
            u = (i + 0.5) * tl / n
            aa = 1.0 - ease(span(u, hs.get("stop", 99), hs.get("stop", 99) + 0.7))
            if "start" in hs:
                aa *= ease(span(u, hs["start"], hs["start"] + 0.6))
            dist += WALK_V * aa * tl / n
            ph += (0.35 + 0.65 * aa) * tl / n * 2 * math.pi / WALK_T
        pos = pos + fd * dist
        if MOCAP:
            pose = mocap_walk(ph + hs.get("ph", 0), a)
        else:
            pose = walk_pose(ph + hs.get("ph", 0), a)
            pose["spine03"] = (pose["spine03"][0] + 1.2 * br, pose["spine03"][1], 0)
    else:
        pose = H.relaxed(34, -38)
        pose.update({"upperleg01__L": (-6, 0, 4), "lowerleg01__L": (14, 0, 0), "spine05": (0, 0, 2.5 + sway),
                     "spine03": (5 + 1.2 * br, 0, -2), "spine01": (1 + 0.8 * br, 0, -1.5), "neck01": (4, 0, 0)})
        if act == "work":  # right hand on a knob of the top rack unit, turning it
            knob = math.sin(t * 5.0) * 4
            pose.update({"upperarm01__R": (40, 0, 30), "lowerarm01__R": (25, 0, 8 + knob), "wrist__R": (28, 0, 14 + 6 * knob)})
            for i in (2, 3, 4, 5):
                pose["finger%d-1__R" % i] = (30, 0, 0)
                pose["finger%d-2__R" % i] = (40, 0, 0)
            pose["_ik"] = {"R": (Vector((0.63, 0.83, 1.15)), Vector((1.35, 0.35, 0.7)))}
        elif act == "type":  # both hands on the keyboard tray in front of the rack
            ik = {}
            for sd, sg in (("L", -1), ("R", 1)):
                k = max(0.0, math.sin(t * 11 + (0 if sd == "L" else 1.7)))
                pose[f"upperarm01__{sd}"] = (42, 0, sg * 26)
                pose[f"lowerarm01__{sd}"] = (30, 0, sg * 10)
                pose[f"wrist__{sd}"] = (-8, 0, sg * 6)
                ik[sd] = (Vector((0.75 + sg * 0.11, 0.765, 1.05 + 0.012 * k)), Vector((0.75 + sg * 0.6, 0.35, 0.7)))
            pose["_ik"] = ik
            pose["spine03"] = (9 + br, 0, 0)
        elif act == "reach":
            r = ease(span(tl, *hs.get("rt", (0.3, 1.2))))
            pose["upperarm01__R"] = (3 + 62 * r, 0, 34 - 20 * r)
            pose["lowerarm01__R"] = (-38 + 58 * r, 0, 12)
            pose["wrist__R"] = (-10 * r, 0, 0)
            if G.get("dev") and hs.get("btn"):
                pose["wrist__R"] = (55 * r, 0, 0)  # palm forward, fingers up  # the palm lands on the big red button
                b = G["dev"]["button"]
                push = 0.03 * clamp((tl - 0.5) / 0.3) if hs.get("press") else 0.0
                for i in (2, 3, 4, 5):
                    pose["finger%d-1__R" % i] = (12, 0, 0)
                    pose["finger%d-2__R" % i] = (14, 0, 0)
                pose["_ik"] = {"R": (b + Vector((0.02, -0.11 + push, -0.07)), b + Vector((0.6, -0.4, -0.7)), r)}
        elif act == "hold":  # a hand at the chest (emotional)
            pose["upperarm01__R"] = (28, 0, 30)
            pose["lowerarm01__R"] = (95, 0, 30)
        hd = list(hs.get("head", (4, 0, 0)))
        if "head1" in hs:
            h1 = hs["head1"]
            u = back(span(tl, *hs.get("ht", (0.5, 1.2))), 1.3)
            hd = [lerp(hd[i], h1[i], u) for i in range(3)]
        hd[0] += 1.5 * math.sin(t * 0.9)
        hd[1] += 2.0 * math.sin(t * 0.53 + 1)
        pose["head"] = tuple(hd)
        pose["neck02"] = (hd[0] * 0.3, hd[1] * 0.3, hd[2] * 0.3)
        lean = hs.get("lean", 0.0)
        if lean:
            s3 = pose["spine03"]
            pose["spine03"] = (s3[0] + lean * ease(span(tl, 0, 1.5)), s3[1], s3[2])
    # face timeline
    face = {"eyes": "calm", "brows": "calm"}
    for tt, fd_ in hs.get("face", []):
        if tl >= tt:
            face = dict(fd_)
    blink = 0.0
    for k in range(-1, 40):
        b = k * 3.1 + (zlib.crc32(sh["id"].encode()) % 100) / 60.0
        if b <= tl < b + 0.16:
            blink = 1 - abs((tl - b) / 0.08 - 1)
    face["blink"] = blink
    face.setdefault("look", (0.0, 0.0))
    tint = hs.get("tint", sh.get("tint", (1, 1, 1)))
    return pos, yaw, pose, face, tint


# ================================================================== chapters: clips and shots
# clip placement (chapter time) - the voice files are laid out in the audio script with the same numbers
CLIPS = {
    "ch1": [("04_narrator", 0.6), ("05_narrator", 43.3)],
    "ch2": [("06_narrator", 0.6), ("07_scientist", 24.4), ("08_narrator", 31.9)],
    "ch3": [("09_narrator", 0.6), ("10_narrator", 20.3), ("11_narrator", 38.5)],
    "ch4": [("12_narrator", 0.6), ("13_narrator", 25.4), ("14_narrator", 53.5)],
    "ch5": [("15_scientist", 0.6), ("16_narrator", 32.8), ("17_scientist", 51.4)],
    "ch6": [("18_narrator", 0.6), ("19_narrator", 16.8), ("20_narrator", 33.5)],
    "final": [("21_narrator", 0.6), ("22_scientist", 20.0), ("23_narrator", 26.2), ("24_narrator", 50.3), ("25_mother", 59.3),
              ("26_narrator", 66.9)],
}
DUR = {"ch1": 64.4, "ch2": 46.3, "ch3": 55.6, "ch4": 62.3, "ch5": 56.6, "ch6": 48.0, "final": 80.0}

# station positions
ST_RACK = (0.75, 0.45, 0)
ST_FACE = (0.62, 0.52, 0)
COOL = (0.72, 0.75, 0.88)
TERM = (0.74, 0.95, 0.8)
DAY = (1.0, 0.97, 0.92)
GREEN_DAY = (1.0, 0.98, 0.92)
DUSK = (0.95, 0.72, 0.66)
DAWN = (1.0, 0.8, 0.62)
HOLO = (0.62, 0.8, 1.08)
LAB = (0.97, 0.9, 0.84)


def cam_abs(p0, p1, g0, g1, l0, l1=None):
    return dict(kind="abs", p=(p0, p1), g=(g0, g1), lens=(l0, l1 or l0))


def cam_rel(d0, d1, side=0.3, z=-0.05, gz=-0.05, lens=40, ahead=0.0, lens1=None):
    return dict(kind="rel", d=(d0, d1), side=side, z=z, gz=gz, lens=(lens, lens1 or lens), ahead=ahead)


def F(*base, **k):
    d = {}
    for b in base:
        d.update(b)
    d.update(k)
    return d


def shots_for(ch):
    S = []

    def add(t0, t1, set_, cam, hero=None, **ex):
        S.append(dict(id="%s_%02d" % (ch, len(S)), t0=t0, t1=t1, set=set_, cam=cam, hero=hero, ex=ex))

    wide_station = cam_abs((2.1, -2.3, 1.55), (1.75, -1.95, 1.45), (0.3, 0.85, 1.2), (0.2, 0.85, 1.2), 26)
    term_cu = lambda a, b: cam_abs((0.75, 0.34, 1.62), (0.75, 0.45, 1.62), (0.75, 1.02, 1.62), (0.75, 1.02, 1.62), a * 0.8, b * 0.8)  # noqa
    face_rack = F(pos=(0.75, 0.15, 0), yaw=180, act="stand", tint=TERM)

    if ch == "ch1":
        add(0.0, 5.3, "station", wide_station, F(pos=ST_FACE, yaw=180, act="work", tint=COOL), scope="flat", title="CHAPTER 1|THE CITY")
        add(5.3, 7.6, "station", cam_abs((1.15, 0.35, 1.3), (1.1, 0.45, 1.25), (0.55, 0.97, 1.08), (0.6, 0.97, 1.08), 42),
            F(pos=ST_FACE, yaw=180, act="work", tint=COOL), scope="flat")
        add(7.6, 9.4, "station", cam_abs((-0.98, 0.38, 1.04), (-1.02, 0.62, 1.01), (-1.05, 0.95, 1.0), (-1.05, 0.95, 1.0), 35), None, scope="static")
        add(9.4, 11.5, "station", cam_rel(1.15, 0.95, side=0.35, lens=45),
            F(pos=ST_FACE, yaw=242, act="stand", tint=COOL, face=[(0, dict(eyes="calm", brows="calm", look=(-0.3, 0.2)))]), scope="flat")
        add(11.5, 14.7, "station", cam_rel(-1.25, -1.05, side=0.45, z=0.08, gz=-0.1, lens=30, ahead=2.0),
            F(pos=(-1.75, -0.6, 0), yaw=270, act="stand", tint=(0.6, 0.68, 0.92), head=(-4, 0, 0)), scope="flat")
        add(14.7, 17.95, "city", cam_abs((3, -14, 30), (2, -8, 26), (0, 40, 2), (0, 46, 2), 24), F(pos=(1.0, 6.0, 0), yaw=180, act="walk"), tod="day",
            crowd="walk")
        add(17.95, 21.2, "city", cam_rel(3.4, 3.0, side=0.5, z=0.0, gz=-0.1, lens=35), F(pos=(1.0, 10.0, 0), yaw=180, act="walk", tint=DAY),
            tod="day", crowd="walk")
        add(21.2, 25.35, "city", cam_abs((2.5, -2, 1.6), (2.5, -1.5, 1.7), (0, 30, 3), (-1, 46, 27), 22), F(pos=(1.0, 16, 0), yaw=180, act="walk"),
            tod="day", crowd="walk", tilt=True)
        add(25.35, 26.7, "city", cam_abs((2, 60, 18), (2.5, 62, 18.5), (-7.6, 72, 22), (-7.6, 72, 22), 35), None, tod="day", crowd="walk")
        add(26.7, 28.1, "city", cam_abs((-2, 84, 24), (-2.5, 86, 24.5), (7.6, 96, 28), (7.6, 96, 28), 35), None, tod="day", crowd="walk")
        add(28.1, 32.85, "city", cam_abs((-1, 28, 24), (-1, 32.5, 26.3), (-1, 46, 30), (-1, 46, 30), 35), None, tod="day", crowd="walk")
        add(32.85, 34.95, "city", cam_abs((3.5, 30, 0.9), (3.2, 28.5, 0.9), (-2, 45, 1.6), (-2, 45, 1.6), 28), None, tod="day", crowd="walk")
        hero_still = F(pos=(1.0, 14.0, 0), yaw=180, act="stand", tint=DAY, head=(-6, 0, 0),
                       face=[(0, dict(eyes="calm", brows="sad", look=(0.0, -0.3)))])
        add(34.95, 37.6, "city", cam_rel(2.7, 2.1, side=0.3, z=-0.1, lens=40), hero_still, tod="day", crowd="walk")
        add(37.6, 40.3, "city", cam_rel(-1.5, -1.3, side=0.45, z=0.1, gz=0.4, lens=30, ahead=60), hero_still, tod="day", crowd="walk")
        add(40.3, 42.7, "city", cam_abs((1, 140, 1.7), (1, 156, 2.2), (0, 330, 120), (0, 330, 125), 24), None, tod="day", crowd="walk")
        add(42.7, 48.2, "station", cam_abs((-0.5, -0.7, 1.7), (-0.25, -0.45, 1.65), (0.75, 1.0, 1.5), (0.75, 1.0, 1.55), 28),
            F(pos=ST_RACK, yaw=180, act="type", tint=TERM), term="records", clock="clock542")
        add(48.2, 49.6, "station", cam_abs((0.32, 0.55, 2.05), (0.2, 0.95, 2.18), (0.1, 1.45, 2.25), (0.1, 1.45, 2.25), 40), None, clock="clock542")
        add(49.6, 51.5, "station", term_cu(38, 44), None, term="records_stop")
        add(51.5, 54.0, "station", term_cu(36, 40), None, term="match0")
        add(54.0, 55.2, "station", term_cu(42, 44), None, term="match1")
        add(55.2, 56.6, "station", term_cu(44, 46), None, term="match2")
        add(56.6, 58.9, "station", term_cu(34, 46), None, term="date")
        add(58.9, 61.4, "station", cam_rel(0.75, 0.6, side=0.25, z=-0.05, lens=45),
            F(face_rack, face=[(0, dict(eyes="open", brows="calm")), (1.2, dict(eyes="wide", brows="up"))], tint=TERM), term="date")
        add(61.4, 62.9, "station", term_cu(38, 44), None, term="name")
        add(62.9, 64.4, "station", cam_rel(0.85, 0.6, side=-0.2, z=-0.05, lens=48),
            F(face_rack, face=[(0, dict(eyes="wide", brows="up", mouth=0.25))], tint=TERM, head=(4, 0, 0), head1=(10, 0, -3)), term="name")

    elif ch == "ch2":
        add(0.0, 1.9, "station", cam_abs((1.9, -0.2, 1.55), (1.8, -0.05, 1.55), (0.75, 0.6, 1.4), (0.75, 0.65, 1.4), 32),
            F(pos=ST_RACK, yaw=180, act="type", tint=TERM), term="restr0", title="CHAPTER 2|THE SECRET FILE")
        add(1.9, 3.4, "station", term_cu(36, 40), None, term="restr0")
        add(3.4, 6.2, "station", term_cu(40, 44), None, term="restr1")
        add(6.2, 7.6, "station", term_cu(44, 50), None, term="restr2")
        add(7.6, 8.9, "station", cam_rel(0.7, 0.55, side=0.25, lens=45), F(face_rack, face=[(0, dict(eyes="open", brows="up"))], lean=6), term="restr2")
        add(8.9, 13.0, "station", term_cu(34, 40), None, term="facility")
        add(13.0, 16.3, "station", cam_rel(0.8, 0.7, side=-0.3, lens=45),
            F(face_rack, face=[(0, dict(eyes="open", brows="calm", look=(0.0, 0.1)))], tint=(0.6, 0.95, 0.7)), term="facility")
        add(16.3, 20.5, "station", term_cu(38, 42), None, term="report")
        add(20.5, 23.9, "station", term_cu(34, 40), None, term="sci_rec")
        add(23.9, 27.8, "station", term_cu(40, 48), None, term="sci_rec")
        add(27.8, 29.6, "station", cam_rel(0.8, 0.7, side=0.3, lens=45),
            F(face_rack, face=[(0, dict(eyes="wide", brows="up"))], tint=(0.6, 0.95, 0.7)), term="sci_rec")
        add(29.6, 31.4, "station", term_cu(48, 52), None, term="sci_rec")
        add(31.4, 34.0, "station", wide_station, F(pos=ST_RACK, yaw=180, act="stand", tint=COOL, head=(10, 0, 0)), term="noise")
        add(34.0, 37.0, "station", cam_rel(1.0, 0.75, side=0.2, lens=45),
            F(pos=ST_RACK, yaw=200, act="stand", tint=COOL, face=[(0, dict(eyes="open", brows="down"))]), term="noise")
        add(37.0, 40.4, "station", cam_rel(-1.25, -1.05, side=-0.4, z=0.08, gz=-0.1, lens=30, ahead=2.0),
            F(pos=(-1.75, -0.6, 0), yaw=270, act="stand", tint=(0.6, 0.68, 0.92)))
        add(40.4, 43.3, "station", term_cu(40, 44), None, term="coords")
        add(43.3, 46.3, "station", cam_abs((1.9, -3.4, 1.2), (1.8, -3.3, 1.2), (0.8, 0.0, 1.35), (1.1, -1.2, 1.4), 30),
            F(pos=(0.6, 0.5, 0), yaw=15, act="walk", tint=COOL, face=[(0, dict(eyes="calm", brows="down"))]))

    elif ch == "ch3":
        add(0.0, 5.0, "tunnel", cam_rel(-3.2, -3.2, side=0.4, z=0.25, gz=-0.2, lens=28, ahead=6),
            F(pos=(0, 4, 0), yaw=180, act="walk", tint=(0.95, 0.85, 0.7)), title="CHAPTER 3|BEYOND THE WALL")
        add(5.0, 8.5, "tunnel", cam_abs((1.3, 40, 1.2), (1.2, 42, 1.25), (0, 60, 2.2), (0, 60, 2.2), 24), F(pos=(0, 46, 0), yaw=180, act="walk", tint=(0.95, 0.85, 0.7)))
        add(8.5, 11.1, "tunnel", cam_rel(1.15, 0.95, side=0.3, lens=45),
            F(pos=(0, 57.3, 0), yaw=180, act="stand", tint=(0.9, 0.85, 0.75), head=(-6, 0, 0), face=[(0, dict(eyes="open", brows="calm", look=(0, 0.2)))]))
        add(11.1, 14.2, "tunnel", cam_abs((0.5, 53.2, 1.5), (0.4, 54.5, 1.5), (0, 60, 1.9), (0, 61, 1.7), 26),
            F(pos=(0, 57.3, 0), yaw=180, act="walk", start=1.5, tint=(0.95, 0.9, 0.85)), door=True)
        add(14.2, 17.1, "green", cam_abs((2.5, -46, 1.5), (2.2, -48, 1.6), (0, -59, 1.6), (0, -58, 1.7), 30),
            F(pos=(0, -60.5, 0), yaw=180, act="walk", tint=GREEN_DAY, stop=2.0), tod="day", white=True)
        add(17.1, 20.0, "green", cam_rel(1.05, 0.9, side=0.25, lens=45),
            F(pos=(0, -57.5, 0), yaw=180, act="stand", tint=GREEN_DAY, head=(-4, 0, 0),
              face=[(0, dict(eyes="wide", brows="up", mouth=0.2)), (1.6, dict(eyes="wide", brows="up", mouth=0.3))]), tod="day")
        add(20.0, 24.4, "green", cam_abs((0.7, -59.6, 1.75), (0.0, -59.0, 14), (0, 200, 15), (0, 500, 10), 24),
            F(pos=(0, -57.5, 0), yaw=180, act="stand", tint=GREEN_DAY), tod="day")
        add(24.4, 26.6, "green", cam_abs((-30, 100, 22), (-28, 104, 22), (-220, 520, 30), (-230, 520, 28), 50), None, tod="day")
        add(26.6, 29.4, "green", cam_abs((0, -30, 1.6), (0, -28, 1.6), (10, 100, 55), (14, 100, 57), 30), None, tod="day")
        add(29.4, 33.9, "green", cam_abs((3, -35, 2.2), (3, -35, 2.4), (0, 1850, 60), (0, 1850, 60), 60, 75), None, tod="day")
        add(33.9, 35.0, "green", cam_rel(0.9, 0.85, side=-0.25, lens=45),
            F(pos=(0, -55, 0), yaw=180, act="stand", tint=GREEN_DAY, face=[(0, dict(eyes="open", brows="up", smile=0.6))]), tod="day")
        add(35.0, 38.0, "green", cam_abs((-22, -52, 18), (-18, -50, 21), (0, 60, 0), (0, 70, 0), 26), F(pos=(0, -55, 0), yaw=180, act="walk"), tod="day")
        add(38.0, 41.7, "green", cam_rel(0.6, 0.9, side=-3.4, z=-0.3, gz=-0.3, lens=35), F(pos=(0, 78, 0), yaw=180, act="walk", tint=GREEN_DAY), tod="day")
        add(41.7, 45.8, "green", cam_abs((-24, 150, 12), (-22, 154, 12), (0, 166, 1), (0, 170, 1), 35), F(pos=(0, 164, 0), yaw=180, act="walk"), tod="day")
        add(45.8, 48.9, "green", cam_abs((34, 312, th(34, 312) + 1.5), (35, 313, th(35, 313) + 1.6), (20, 330, th(20, 330) + 40), (20, 330, th(20, 330) + 41), 22),
            None, tod="day")
        add(48.9, 51.5, "green", cam_abs((44, 312, th(20, 330) + 34), (45, 313, th(20, 330) + 34.5), (20, 330, th(20, 330) + 41), (20, 330, th(20, 330) + 41), 50),
            None, tod="day")
        add(51.5, 55.6, "green", cam_rel(-2.4, -2.0, side=0.6, z=0.35, gz=0.5, lens=28, ahead=200),
            F(pos=(0, 286, 0), yaw=190, act="stand", tint=GREEN_DAY), tod="day")

    elif ch == "ch4":
        fz = th(-40, 700)
        add(0.0, 5.9, "green", cam_abs((-14, 655, fz + 3.5), (-17, 660, fz + 3.5), (-40, 692, fz + 3), (-40, 692, fz + 2.5), 26),
            F(pos=(-31, 670, fz), yaw=206, act="walk", tint=(1.0, 0.95, 0.9), stop=4.2), tod="day", title="CHAPTER 4|THE ABANDONED LAB")
        add(5.9, 8.2, "green", cam_abs((-38.2, 686.2, fz + 1.7), (-38.5, 686.8, fz + 1.7), (-40, 690, fz + 1.6), (-40, 690, fz + 1.8), 32), None, tod="day")
        add(8.2, 13.0, "lab", cam_rel(3.2, 3.4, side=0.3, z=0.1, lens=30), F(pos=(0, 2.0, 0), yaw=180, act="walk", tint=LAB), alarm=False)
        add(13.0, 15.5, "lab", cam_abs((5.5, 25.5, 1.7), (2.0, 25.5, 1.7), (3, 39, 0.9), (-3, 39, 0.9), 26), None)
        add(15.5, 18.1, "lab", cam_abs((-0.4, 7.5, 1.55), (-0.5, 9.5, 1.55), (-1.54, 9.0, 1.5), (-1.54, 11.0, 1.5), 32), None)
        add(18.1, 20.2, "lab", cam_abs((1.5, 33.5, 1.6), (1.45, 33.7, 1.6), (0.3, 35.6, 1.2), (0.3, 35.6, 1.2), 30),
            F(pos=(0.1, 34.9, 0), yaw=180, act="reach", rt=(0.2, 1.0), tint=LAB), cscr="boot")
        add(20.2, 22.4, "lab", cam_abs((2.4, 28.5, 1.6), (2.2, 28.8, 1.6), (0, 33.3, 1.6), (0, 33.3, 1.6), 26),
            F(pos=(0, 30.6, 0), yaw=180, act="stand", tint=HOLO, head=(-4, 0, 0)), holo=(0.0, 1.2), holoimg="city_past", cscr="holo")
        add(22.4, 25.0, "lab", cam_abs((0.2, 31.2, 1.7), (0.2, 31.6, 1.7), (0, 33.3, 1.75), (0, 33.3, 1.75), 32), None, holo=1, holoimg="city_past")
        add(25.0, 28.2, "lab", cam_abs((0.3, 31.0, 1.65), (0.2, 31.5, 1.7), (0, 33.3, 1.8), (0, 33.3, 1.8), 34), None, holo=1, holoimg="sci")
        add(28.2, 31.0, "lab", cam_abs((0.2, 31.2, 1.7), (0.2, 31.4, 1.7), (0, 33.3, 1.75), (0, 33.3, 1.75), 32), None, holo=1, holoimg="wall_build")
        add(31.0, 34.4, "lab", cam_abs((-0.2, 31.3, 1.6), (-0.2, 31.6, 1.65), (0, 33.3, 1.75), (0, 33.3, 1.75), 32), None, holo=1, holoimg="isolate")
        add(34.4, 38.0, "lab", cam_rel(1.0, 0.8, side=0.3, lens=45),
            F(pos=(0, 30.6, 0), yaw=180, act="stand", tint=HOLO, face=[(0, dict(eyes="open", brows="up"))]), holo=1, holoimg="isolate")
        add(38.0, 40.3, "lab", cam_abs((0.3, 31.0, 1.65), (0.2, 31.4, 1.7), (0, 33.3, 1.8), (0, 33.3, 1.8), 34), None, holo=1, holoimg="sci")
        add(40.3, 42.6, "lab", cam_abs((-2.8, 27.5, 1.8), (-2.5, 27.9, 1.8), (0, 33.0, 1.5), (0, 33.0, 1.5), 26),
            F(pos=(0, 30.6, 0), yaw=180, act="stand", tint=HOLO), holo=1, holoimg="sci")
        add(42.6, 45.1, "lab", cam_rel(0.95, 0.7, side=-0.25, lens=48),
            F(pos=(0, 30.6, 0), yaw=180, act="stand", tint=HOLO, face=[(0, dict(eyes="open", brows="down"))]), holo=1, holoimg="sci")
        add(45.1, 47.5, "lab", cam_abs((0.2, 31.2, 1.7), (0.2, 31.5, 1.7), (0, 33.3, 1.75), (0, 33.3, 1.75), 32), None, holo=1, holoimg="recovered")
        add(47.5, 50.0, "lab", cam_abs((0.2, 31.2, 1.7), (0.2, 31.5, 1.7), (0, 33.3, 1.75), (0, 33.3, 1.75), 32), None, holo=1, holoimg="isolate")
        add(50.0, 53.0, "lab", cam_rel(0.9, 0.75, side=0.3, lens=48),
            F(pos=(0, 30.6, 0), yaw=180, act="stand", tint=HOLO, face=[(0, dict(eyes="wide", brows="down"))], head=(2, 0, 0), head1=(8, 0, 0)),
            holo=1, holoimg="isolate")
        add(53.0, 57.7, "lab", cam_abs((2.6, 28.4, 1.7), (2.4, 28.8, 1.7), (0, 33.5, 1.4), (0, 33.5, 1.4), 28),
            F(pos=(0, 30.6, 0), yaw=180, act="stand", tint=LAB, head=(0, 0, 0), head1=(0, -25, 0), ht=(1.0, 1.6)), holo=(1, 0), holoimg="isolate",
            cscr="newrec", alarm=True)
        add(57.7, 59.8, "lab", cam_abs((0.0, 34.3, 1.45), (0.0, 34.6, 1.45), (0, 35.7, 1.45), (0, 35.7, 1.45), 35), None, cscr="name_b")
        add(59.8, 62.3, "lab", cam_rel(0.9, 0.7, side=0.25, lens=48),
            F(pos=(0, 34.0, 0), yaw=180, act="stand", tint=(0.6, 0.75, 1.0), face=[(0, dict(eyes="wide", brows="up", mouth=0.15))]), cscr="name_b")

    elif ch == "ch5":
        hp = F(pos=(0, 30.6, 0), yaw=180, act="stand", tint=HOLO)
        holo_cu = cam_abs((0.15, 30.6, 1.72), (0.1, 30.95, 1.74), (0, 33.3, 1.75), (0, 33.3, 1.75), 32)
        add(0.0, 3.1, "lab", cam_abs((-1.6, 27.0, 1.8), (-1.4, 27.6, 1.8), (0, 33.2, 1.6), (0, 33.2, 1.6), 26), hp, holo=1, holoimg="sci",
            title="CHAPTER 5|THE MESSAGE")
        add(3.1, 7.3, "lab", holo_cu, None, holo=1, holoimg="sci")
        add(7.3, 11.1, "lab", cam_rel(1.0, 0.85, side=0.3, lens=45), F(hp, face=[(0, dict(eyes="open", brows="up"))]), holo=1, holoimg="sci")
        add(11.1, 12.8, "lab", holo_cu, None, holo=1, holoimg="sci")
        add(12.8, 15.3, "lab", cam_rel(1.0, 0.65, side=-0.25, lens=48), F(hp, face=[(0, dict(eyes="wide", brows="up", mouth=0.2))], head=(4, 0, 0), head1=(-4, 0, 3)),
            holo=1, holoimg="sci")
        add(15.3, 18.3, "lab", holo_cu, None, holo=1, holoimg="parents")
        add(18.3, 21.4, "lab", holo_cu, None, holo=1, holoimg="sci")
        add(21.4, 23.9, "lab", holo_cu, None, holo=1, holoimg="parents_glitch")
        add(23.9, 27.4, "lab", cam_rel(0.95, 0.8, side=0.3, lens=48), F(hp, face=[(0, dict(eyes="open", brows="sad"))], head=(8, 0, 0), act="hold"),
            holo=1, holoimg="sci")
        add(27.4, 29.8, "lab", holo_cu, None, holo=1, holoimg="sci")
        add(29.8, 32.3, "lab", cam_abs((2.2, 29.2, 1.6), (2.1, 29.5, 1.6), (0, 32.2, 1.6), (0, 32.2, 1.6), 28), F(hp, face=[(0, dict(eyes="calm", brows="sad"))]),
            holo=1, holoimg="sci")
        add(32.3, 35.0, "lab", cam_abs((0.2, 30.2, 1.7), (0.2, 30.8, 1.7), (0, 33.3, 1.7), (0, 33.3, 1.7), 30), F(hp, face=[(0, dict(eyes="open", brows="up"))]),
            holo=1, holoimg="family")
        add(35.0, 36.6, "lab", cam_abs((0.0, 31.4, 1.75), (0.0, 31.6, 1.75), (0, 33.3, 1.75), (0, 33.3, 1.75), 34), None, holo=1, holoimg="family")
        add(36.6, 40.1, "lab", cam_abs((0.0, 31.5, 1.6), (0.0, 32.3, 1.45), (0, 33.3, 1.5), (0, 33.3, 1.4), 34, 50), None, holo=1, holoimg="family")
        add(40.1, 42.6, "lab", cam_rel(0.85, 0.75, side=0.2, lens=48), F(hp, face=[(0, dict(eyes="open", brows="sad", mouth=0.1))]), holo=1, holoimg="family")
        add(42.6, 45.3, "lab", cam_abs((1.3, 29.4, 1.6), (1.25, 29.5, 1.6), (0, 31.2, 1.6), (0, 31.2, 1.6), 35), F(hp, face=[(0, dict(eyes="calm", brows="sad"))]),
            holo=1, holoimg="family")
        add(45.3, 48.0, "lab", cam_abs((1.5, 26.0, 2.2), (2.2, 24.6, 2.4), (0, 31.5, 1.3), (0, 31.5, 1.3), 28), hp, holo=1, holoimg="family")
        add(48.0, 51.0, "lab", holo_cu, None, holo=1, holoimg="map_glitch")
        add(51.0, 53.9, "lab", holo_cu, None, holo=1, holoimg="map")
        add(53.9, 56.6, "lab", cam_rel(0.95, 0.75, side=-0.3, lens=48),
            F(hp, face=[(0, dict(eyes="calm", brows="down"))], head=(4, 0, 0), head1=(0, 0, 0)), holo=1, holoimg="map")

    elif ch == "ch6":
        pz = None  # filled at render time (platform height)
        add(0.0, 4.4, "green", cam_rel(0.6, 1.2, side=-3.6, z=-0.2, gz=-0.3, lens=35),
            F(pos=(196, 1228, th(196, 1228)), yaw=yaw_to(1, 1.2), act="walk", tint=DUSK, ground=True), tod="dusk", title="CHAPTER 6|THE NORTHERN TOWER")
        add(4.4, 7.6, "green", cam_abs((150, 1150, th(150, 1150) + 5), (156, 1160, th(156, 1160) + 8), (260, 1300, th(*NT) + 40), (260, 1300, th(*NT) + 42), 28),
            None, tod="dusk")
        add(7.6, 9.8, "green", cam_abs((NT[0] + 6, NT[1] - 7, th(*NT) + 2), (NT[0] + 6, NT[1] - 7, th(*NT) + 2.2), (NT[0], NT[1], th(*NT) + 60), (NT[0], NT[1], th(*NT) + 64), 20),
            None, tod="dusk")
        add(9.8, 12.1, "green", cam_abs((NT[0] + 0.1, NT[1] - 0.2, "P1.7"), (NT[0] + 0.5, NT[1] + 0.6, "P1.6"), (NT[0] + 1.2, NT[1] + 3.0, "P1.5"), (NT[0] + 1.4, NT[1] + 3.0, "P1.45"), 24),
            None, tod="dusk")
        add(12.1, 16.3, "green", cam_abs((NT[0] - 1.5, NT[1] - 1.5, "P1.7"), (NT[0] - 1.3, NT[1] - 1.2, "P1.7"), (NT[0] + 1.6, NT[1] + 2.6, "P1.4"), (NT[0] + 1.6, NT[1] + 2.6, "P1.4"), 30),
            F(pos=(NT[0] + 1.45, NT[1] + 2.3, "P"), yaw=yaw_to(0.1, 1), act="reach", rt=(1.5, 3.0), btn=True, tint=DUSK, face=[(0, dict(eyes="open", brows="up"))]),
            tod="dusk", device=0.2)
        add(16.3, 18.8, "green", cam_abs((NT[0] + 2.7, NT[1] + 1.2, "P1.5"), (NT[0] + 2.65, NT[1] + 1.35, "P1.5"), (NT[0] + 1.5, NT[1] + 2.84, "P1.3"), (NT[0] + 1.5, NT[1] + 2.84, "P1.3"), 30),
            F(pos=(NT[0] + 1.45, NT[1] + 2.3, "P"), yaw=yaw_to(0.1, 1), act="reach", rt=(-1, 0), btn=True, press=True, tint=DUSK), tod="dusk", device="press")
        add(18.8, 21.6, "green", cam_abs((NT[0] - 1, NT[1] - 3.6, "P2.5"), (NT[0] - 1.5, NT[1] - 3.9, "P3.5"), (NT[0] - 300, NT[1] - 700, 0), (NT[0] - 310, NT[1] - 690, 0), 24),
            None, tod="dusk", lights="ramp", device=1)
        add(21.6, 25.0, "green", cam_abs((60, 260, 30), (70, 270, 32), (0, 600, 30), (0, 610, 30), 24), None, tod="dusk", lights=6, rings=1)
        add(25.0, 28.0, "green", cam_abs((NT[0] - 2, NT[1] - 3, "P2.0"), (NT[0] - 2, NT[1] - 3.5, "P2.0"), (0, -70, 120), (0, -70, 120), 55), None, tod="dusk", lights=6, rings=1)
        add(28.0, 30.5, "station", cam_abs((-0.15, 0.05, 1.25), (-0.28, 0.25, 1.18), (-0.5, 1.05, 0.98), (-0.5, 1.05, 0.98), 30), None, scope="voice", dial=1)
        add(30.5, 33.0, "station", cam_abs((-1.4, 0.4, 1.4), (-1.6, 0.1, 1.5), (-2.45, -0.6, 1.9), (-2.45, -0.6, 1.9), 30), None, scope="voice", dial=1)
        add(33.0, 36.3, "city", cam_abs((-1, 28, 24), (-1, 32, 26), (-1, 46, 30), (-1, 46, 30), 35), None, tod="night", screens="noise_warn", crowd="walk")
        add(36.3, 38.9, "city", cam_abs((2.5, -2, 1.6), (2.5, 2, 1.8), (0, 60, 20), (0, 90, 30), 22), None, tod="night", screens="warn", crowd="walk")
        add(38.9, 41.8, "city", cam_abs((-1, 29, 26), (-1, 33, 27), (-1, 46, 30), (-1, 46, 30), 35), None, tod="night", screens="warn", crowd="walk")
        add(41.8, 44.8, "green", cam_rel(-2.2, -1.9, side=0.6, z=0.35, gz=0.0, lens=35, ahead=300),
            F(pos=(NT[0] - 0.5, NT[1] - 3.2, "P"), yaw=yaw_to(-NT[0], -NT[1]), act="stand", tint=DUSK), tod="dusk", lights=6, rings=1)
        add(44.8, 48.0, "green", cam_rel(0.95, 0.75, side=0.3, lens=48),
            F(pos=(NT[0] - 0.5, NT[1] - 3.2, "P"), yaw=yaw_to(-NT[0], -NT[1]), act="stand", tint=DUSK, face=[(0, dict(eyes="calm", brows="down"))]),
            tod="dusk", lights=6, rings=1)

    elif ch == "final":
        add(0.0, 5.2, "city", cam_abs((3, -14, 30), (2, -9, 27), (0, 40, 2), (0, 44, 2), 24), None, tod="day", crowd="stand", screens="gov",
            title="FINAL CHAPTER|THE TRUTH")
        add(5.2, 7.9, "city", cam_abs((3, 10, 6), (3, 12, 6.5), (-1, 46, 28), (-1, 46, 29), 30), None, tod="day", crowd="stand", screens="black@0.8")
        add(7.9, 9.7, "city", cam_abs((-1, 26, 22), (-1, 28, 23), (-1, 46, 30), (-1, 46, 30), 35), None, tod="day", crowd="stand", screens="green_on")
        add(9.7, 12.4, "city", cam_abs((4, 8, 7), (3.5, 11, 7.5), (-1, 46, 28), (-1, 46, 28), 28), None, tod="day", crowd="stand", screens="green")
        add(12.4, 13.5, "green", cam_abs((-30, 100, 22), (-28, 104, 22), (-220, 520, 30), (-230, 520, 28), 50), None, tod="day")
        add(13.5, 14.5, "green", cam_abs((river_x(600) + 30, 560, th(river_x(600), 560) + 14), (river_x(600) + 30, 566, th(river_x(600), 566) + 14),
                                          (river_x(700), 700, th(river_x(700), 700)), (river_x(710), 710, th(river_x(710), 710)), 35), None, tod="day")
        add(14.5, 15.7, "green", cam_abs((0, 1450, 330), (5, 1460, 332), (0, 2900, 330), (10, 2900, 330), 35), None, tod="day")
        add(15.7, 16.8, "green", cam_abs((0, -30, 1.6), (0, -28, 1.6), (10, 100, 55), (14, 100, 57), 30), None, tod="day")
        add(16.8, 19.5, "city", cam_abs((4, 8, 7), (3.5, 11, 7.5), (-1, 46, 28), (-1, 46, 28), 28), None, tod="day", crowd="stand", screens="sci")
        add(19.5, 25.6, "city", cam_abs((-1, 30, 26), (-1, 35, 28), (-1, 46, 30), (-1, 46, 30), 35), None, tod="day", crowd="stand", screens="sci")
        add(25.6, 28.8, "city", cam_abs((6, 1, 0.9), (5.5, 2, 0.95), (-2, 40, 2.5), (-2, 40, 2.5), 28), None, tod="day", crowd="stand", screens="sci_off")
        add(28.8, 32.0, "city", cam_abs((0.5, -4, 2.2), (0.5, -2, 2.4), (0, 330, 100), (0, 330, 110), 28), None, tod="day", crowd="turn", screens="sci_off")
        add(32.0, 36.1, "city", cam_abs((-3, 20, 1.7), (-2.5, 26, 1.8), (0, 330, 90), (0, 330, 95), 30), None, tod="day", crowd="wall", screens="sci_off")
        add(36.1, 40.0, "green", cam_abs((NT[0] - 14, NT[1] - 20, "P5"), (NT[0] - 13, NT[1] - 19, "P6"), (NT[0], NT[1] + 3, "P1.5"), (NT[0], NT[1] + 3, "P1.5"), 40),
            F(pos=(NT[0], NT[1] + 3.0, "P"), yaw=180, act="stand", tint=DAWN), tod="sunrise")
        add(40.0, 45.8, "green", cam_rel(1.0, 0.7, side=0.3, lens=45),
            F(pos=(NT[0], NT[1] + 3.0, "P"), yaw=180, act="stand", tint=DAWN, face=[(0, dict(eyes="calm", brows="calm"))]), tod="sunrise")
        add(45.8, 48.8, "green", cam_abs((NT[0] - 1, NT[1] - 4, "P1.8"), (NT[0] - 1, NT[1] - 4.3, "P1.8"), (0, -70, 110), (0, -70, 110), 50), None, tod="sunrise")
        add(48.8, 50.3, "green", cam_rel(0.9, 0.8, side=-0.25, lens=48),
            F(pos=(NT[0], NT[1] + 3.0, "P"), yaw=180, act="stand", tint=DAWN, face=[(0, dict(eyes="calm", brows="calm", smile=0.7))]), tod="sunrise")
        add(50.3, 53.0, "city", cam_abs((0.5, 180, 3), (0.5, 186, 4), (0, 309, 22), (0, 309, 24), 26), None, tod="day", crowd="wall", gate=(0.3, 2.7), screens="sci_off")
        add(53.0, 55.2, "green", cam_abs((NT[0] + 2.3, NT[1] + 1.1, "P1.4"), (NT[0] + 2.2, NT[1] + 1.25, "P1.4"), (NT[0] + 1.6, NT[1] + 2.84, "P1.0"), (NT[0] + 1.6, NT[1] + 2.84, "P1.0"), 32),
            None, tod="sunrise", device="voice")
        add(55.2, 57.0, "green", cam_rel(0.95, 0.85, side=0.35, lens=45),
            F(pos=(NT[0], NT[1] + 3.0, "P"), yaw=180, act="stand", tint=DAWN, head=(0, 0, 0), head1=(0, -40, 0), ht=(0.2, 0.8),
              face=[(0, dict(eyes="calm")), (0.3, dict(eyes="wide", brows="up"))]), tod="sunrise", device="voice")
        add(57.0, 58.9, "green", cam_abs((NT[0] + 1.9, NT[1] + 1.5, "P1.3"), (NT[0] + 1.85, NT[1] + 1.65, "P1.3"), (NT[0] + 1.6, NT[1] + 2.84, "P1.1"), (NT[0] + 1.6, NT[1] + 2.84, "P1.1"), 30),
            None, tod="sunrise", device="voice")
        add(58.9, 62.5, "green", cam_rel(0.9, 0.7, side=0.3, lens=48),
            F(pos=(NT[0] + 0.6, NT[1] + 1.4, "P"), yaw=yaw_to(1, 1.4), act="hold", tint=DAWN, face=[(0, dict(eyes="wide", brows="up")), (1.5, dict(eyes="open", brows="sad", mouth=0.1))]),
            tod="sunrise", device="voice")
        add(62.5, 66.4, "green", cam_abs((NT[0] - 1.9, NT[1] - 0.6, "P2.0"), (NT[0] - 1.5, NT[1] - 0.1, "P1.95"), (NT[0] + 1.0, NT[1] + 2.4, "P1.35"), (NT[0] + 1.0, NT[1] + 2.4, "P1.35"), 28),
            F(pos=(NT[0] + 0.6, NT[1] + 1.4, "P"), yaw=yaw_to(1, 1.4), act="reach", rt=(0.5, 2.5), tint=DAWN), tod="sunrise", device="voice")
        add(66.4, 69.6, "green", cam_abs((NT[0] - 7, NT[1] - 5, "P3"), (NT[0] - 7.5, NT[1] - 5.5, "P3.3"), (NT[0], NT[1] + 2, "P1.2"), (NT[0], NT[1] + 2, "P1.2"), 30),
            F(pos=(NT[0] + 0.6, NT[1] + 1.4, "P"), yaw=yaw_to(1, 1.4), act="stand", tint=DAWN), tod="sunrise", device="off")
        add(69.6, 76.1, "green", cam_abs((NT[0] - 2, NT[1] + 4, "P2"), (NT[0] - 2, NT[1] + 4.5, "P2.2"), (120, 4200, 760), (120, 4200, 780), 40, 50), None,
            tod="sunrise", struct="ramp", mist=("#f0b88c", 400, 9000, 0.45))
        add(76.1, 80.0, "black", None, None, endcard=True)
    return S


# ================================================================== screens per shot
def term_img(key, tl, t):
    if key == "records":
        return SC.records(int(t * 6))
    if key == "records_stop":
        return SC.records(int(min(tl, 0.8) * 6) + 13)
    if key.startswith("match"):
        return SC.match(int(key[-1]))
    if key == "date":
        return SC.date_big()
    if key == "name":
        return SC.name_screen()
    if key.startswith("restr"):
        return SC.restricted(int(key[-1]))
    if key == "facility":
        return SC.facility_png("facility", int(t * 8) % 12)
    if key == "report":
        return SC.term(["FACILITY A  STATUS REPORT", "", "ABANDONED: 2174", "PERSONNEL: 41", ("ALL MISSING", (255, 90, 60))], "report",
                       title="OFFICIAL REPORT", font=44)
    if key == "sci_rec":
        return SC.sci3d(int(t * 12), holo=False)
    if key == "noise":
        return SC.facility_png("noise", 100 + int(t * 12) % 6) if tl < 0.4 else SC.plain((2, 6, 4), "termoff")
    if key == "coords":
        n = min(10, int(tl * 5))
        return SC.term(["FACILITY A", "61.42 N  24.87 E", "", "COPY TO DRIVE", "[" + "#" * n + "-" * (10 - n) + "] %d%%" % (n * 10)], "coords%d" % n,
                       title="COORDINATES", font=50)
    return SC.records(0)


def holo_img(key, tl, t):
    if key == "sci":
        return SC.sci3d(int(t * 12), holo=True)
    if key == "family":
        return SC.family_photo()
    if key == "parents":
        return SC.holo_image("parents", int(tl * 8))
    if key == "parents_glitch":
        return SC.holo_image("parents", int(tl * 8) + 24) if tl < 1.8 else SC.facility_png("hnoise", 200 + int(t * 12) % 6)
    if key == "wall_build":
        return SC.holo_image("wall_build", min(30, int(tl * 12)))
    if key == "map_glitch":
        return SC.facility_png("hnoise", 200 + int(t * 12) % 6) if tl < 0.8 else SC.holo_image("map")
    return SC.holo_image(key)


def city_screen_img(key, tl, t):
    gov = os.path.join(W.TMP, "gov.png")
    if key in (None, "gov"):
        return gov
    if key == "warn":
        return SC.warning()
    if key == "noise_warn":
        return SC.facility_png("snoise", 300 + int(t * 12) % 6) if tl < 1.6 else SC.warning()
    if key.startswith("black@"):
        return gov if tl < float(key[6:]) else SC.plain((0, 0, 0), "black")
    if key in ("green_on", "green"):
        if key == "green_on" and tl < 0.6:
            return SC.facility_png("snoise", 300 + int(t * 12) % 6)
        stills = [os.path.join(OUT, "ch3", "f_%04d.png" % f) for f in (500, 620, 800, 1100)]
        k = int(tl / 1.2) % 4
        return SC.still(stills[k], "gstill%d" % k)
    if key == "sci":
        return SC.sci3d(int(t * 12), holo=True)
    if key == "sci_off":
        return SC.plain((0, 0, 0), "black")
    return gov


# ================================================================== frame
def cam_place(sh, tl, hp, face_dir, pz):
    c = sh["cam"]
    u = ease(clamp(tl / max(0.01, sh["t1"] - sh["t0"])))

    def P(v):
        v = list(v)
        if isinstance(v[2], str):
            v[2] = pz + float(v[2][1:] or 0)
        return Vector(v)

    if c["kind"] == "abs":
        pos = P(c["p"][0]).lerp(P(c["p"][1]), u)
        tgt = P(c["g"][0]).lerp(P(c["g"][1]), u)
    else:
        side = Vector((-face_dir.y, face_dir.x, 0))
        d = lerp(c["d"][0], c["d"][1], u)
        pos = hp + face_dir * d + side * c["side"] + Vector((0, 0, c["z"]))
        tgt = hp + Vector((0, 0, c["gz"])) + face_dir * c.get("ahead", 0.0)
    lens = lerp(c["lens"][0], c["lens"][1], u)
    return pos, tgt, lens


def frame(sh, t, ch, hero, set_tint, cam, set_name):
    tl = t - sh["t0"]
    ex = sh["ex"]
    hp = Vector((0, 0, 1.5))
    fd = Vector((0, -1, 0))
    pz = G.get("pz", 0.0)
    if hero is not None:
        if sh["hero"]:
            hs = sh["hero"]
            pos, yaw, pose, face, tint = hero_at(sh, t, tl)
            if isinstance(hs.get("pos", (0, 0, 0))[2], str):
                pos.z = pz
            elif set_name == "green":
                pos.z = th(pos.x, pos.y) + 0.02
            hero.rig.location = pos
            hero.rig.rotation_euler = (0, 0, R(yaw))
            if "_off" in pose:
                hero.rig.location = pos + Matrix.Rotation(R(yaw), 3, "Z") @ pose["_off"]
            apply_pose(hero.rig, pose)
            hand_ik(hero.rig, pose.get("_ik", {}))
            hero.face(**face)
            set_tint(tint)
            for o in G["hero_objs"]:
                o.hide_render = False
            bpy.context.view_layer.update()
            hp = hero.head.matrix_world.translation.copy()
            fd = Vector((math.sin(R(yaw)), -math.cos(R(yaw)), 0))
        else:
            for o in G["hero_objs"]:
                o.hide_render = True
    if set_name == "station":
        scope = ex.get("scope", "flat")
        import intro as I
        bpy.data.materials["scope"]  # noqa
        set_image("scope", I.scope_png(t, scope))
        set_image("clock", os.path.join(W.TMP, ex.get("clock", "clock") + ".png") if ex.get("clock") else os.path.join(W.TMP, "clock.png"))
        term = ex.get("term")
        if term:
            set_image("termscr", term_img(term, tl, t))
            bpy.data.objects["termglow"].data.energy = 4.0
        else:
            bpy.data.objects["termglow"].data.energy = 1.5
        dial = 0.4
        if ex.get("dial"):
            dial = 2.0 + 1.2 * abs(math.sin(t * 13) * math.sin(t * 3.1 + 1))
        set_emit("dial", dial)
        bpy.data.objects["radioglow"].data.energy = 6.0 * (dial - 0.4)
    elif set_name == "city":
        city_tod(ex.get("tod", "day"))
        if G.get("crowd_tint"):  # the crowd is cel-shaded like the hero: scene light colours it the same way
            G["crowd_tint"](DAY if ex.get("tod", "day") == "day" else (0.5, 0.55, 0.75))
        cm = ex.get("crowd", "walk")
        if cm == "walk":
            crowd_update(t, "walk")
        else:
            g = 1.0 if cm == "stand" else 0.0
            if cm == "turn":
                g = 1 - ease(span(tl, 0.3, 2.5))
            crowd_update(t, "stand", gather=g)
        img = city_screen_img(ex.get("screens"), tl, t)
        for m in ("gov", "scr2", "scr3", "scr4"):
            set_image(m, img)
            set_emit(m, 1.6)
        gt = ex.get("gate")
        import gateset
        gateset.update(G["gate"], ease(span(tl, *gt)) if gt else 0.0, t)
    elif set_name == "tunnel":
        op = ease(span(tl, 0.4, 2.6)) if ex.get("door") else 0.0
        bpy.data.objects["tdoor"].location.z = 1.7 + 3.5 * op
        bpy.data.objects["outarea"].data.energy = 1200 * op
        set_emit("outm", 14 * op + 1)
        for i, l in enumerate(G["tl"]):
            fl = 1.0
            if i == 4 and math.sin(t * 9.1) + math.sin(t * 15.7) > 1.4:
                fl = 0.1
            l.data.energy = 70 * fl
    elif set_name == "green":
        green_tod(ex.get("tod", "day"))
        e2 = dict(ex)
        if ex.get("lights") == "ramp":
            e2["lights"] = 6 * ease(span(tl, 0.0, 2.6))
        dv = ex.get("device", 0)
        if dv == "press":
            e2["device"] = 0.2 + 0.8 * (tl > 1.2)
            e2["devimg"] = SC.term(["SAT LINK: READY", "TOWERS: 9", "", ("[ TRANSMITTING ]", (255, 220, 90))], "dev1", font=60) if tl > 1.2 else \
                SC.term(["SAT LINK: READY", "TOWERS: 9", "", "[ TRANSMIT ]"], "dev0", font=60)
        elif dv == "voice":
            e2["device"] = 0.6 + 0.4 * abs(math.sin(t * 11) * math.sin(t * 2.7))
            e2["devimg"] = SC.term(["INCOMING", "", ("VOICE SIGNAL", (255, 220, 90))], "dev2", font=64)
        elif dv == "off":
            e2["device"] = max(0.0, 1 - tl / 0.6)
            e2["devimg"] = SC.term(["SIGNAL LOST"], "dev3", font=64) if tl > 0.6 else SC.term(["INCOMING", "", ("VOICE SIGNAL", (255, 220, 90))], "dev2", font=64)
        elif dv == 1:
            e2["devimg"] = SC.term(["SAT LINK: ACTIVE", "TOWERS: 9/9", "", ("[ TRANSMITTING ]", (255, 220, 90))], "dev1b", font=56)
        if ex.get("struct") == "ramp":
            e2["struct"] = 8 * ease(span(tl, 1.0, 5.5))
        green_update(t, e2)
        if "mist" in ex:
            G["mist"](*ex["mist"])
        if ex.get("white"):
            G["mist"]("#ffffff", 0, 30, 0.95 * (1 - ease(span(tl, 0.0, 1.8))) + 0.0)
    elif set_name == "lab":
        e2 = dict(ex)
        hv = ex.get("holo", 0)
        if isinstance(hv, tuple):
            e2["holo"] = lerp(hv[0], hv[1], ease(span(tl, 0.2, 1.4)))
        if "holoimg" in ex:
            e2["holokey"] = ex["holoimg"]
            e2["_tl"] = tl
            if ex["holoimg"] not in ("sci", "city_past", "wall_build", "isolate"):
                e2["holoimg"] = holo_img(ex["holoimg"], tl, t)
            else:
                del e2["holoimg"]
        cs = ex.get("cscr")
        if cs == "boot":
            e2["cscr"] = SC.term(["CENTRAL COMPUTER", "BOOTING..."] + (["MEMORY OK", "HOLO MODULE OK"] if tl > 0.9 else []), "boot%d" % (tl > 0.9),
                                 fg=(140, 200, 255), bg=(4, 8, 18), font=56) if tl > 0.6 else SC.plain((5, 8, 12), "dark")
        elif cs == "holo":
            e2["cscr"] = SC.term(["PLAYING: REC 01"], "holo1", fg=(140, 200, 255), bg=(4, 8, 18), font=56)
        elif cs == "newrec":
            e2["cscr"] = SC.term(["NEW RECORDING", "", ("FOR: STATION 7", (255, 220, 90)), ("TECHNICIAN", (255, 220, 90))], "newrec",
                                 fg=(140, 200, 255), bg=(4, 8, 18), font=56) if tl > 1.0 else SC.term(["PLAYING: REC 01"], "holo1", fg=(140, 200, 255), bg=(4, 8, 18), font=56)
        elif cs == "name_b":
            e2["cscr"] = SC.name_screen()
        lab_update(t, e2)
    if sh["cam"] is not None:
        pos, tgt, lens = cam_place(sh, tl, hp, fd, pz)
        if os.environ.get("CAMDBG"):  # debug view: x,y,z,tx,ty,tz,lens
            v = [float(x) for x in os.environ["CAMDBG"].split(",")]
            pos, tgt, lens = Vector(v[:3]), Vector(v[3:6]), v[6]
        pos = pos + Vector((math.sin(t * 0.9) * 0.012, math.sin(t * 0.7 + 2) * 0.008, math.sin(t * 1.3 + 1) * 0.008)) * (6 if set_name in ("city", "green") else 1)
        cam.set(pos, tgt, lens=lens, fstop=4.0 if set_name in ("station", "lab") else 11, shake=0)


def build(set_name, scale, taa):
    col = W.setup(scale, taa=taa)
    from lib import Cam
    cam = Cam()
    cam.cam.clip_start, cam.cam.clip_end = 0.05, 15000
    if set_name == "station":
        station_set()
    elif set_name == "city":
        city_set()
    elif set_name == "tunnel":
        tunnel_set()
    elif set_name == "green":
        green_set()
    elif set_name == "lab":
        lab_set()
    G["mist"] = W.mist_comp()
    if set_name not in ("city", "green"):
        G["mist"]("#000000", 0, 100, 0.0)
    if set_name == "green":
        G["pz"] = th(*NT) + 12.0
    hero, set_tint = None, None
    if set_name != "black":
        hero = W.make_hero(col)
        set_tint = W.tint_hero(col)
        G["hero_objs"] = list(col.objects)
    if not os.environ.get("NOSPLIT"):
        W.split_ink()
    return hero, set_tint, cam


def meta(ch):
    import json
    S = shots_for(ch)
    m = dict(dur=DUR[ch], clips=CLIPS[ch], cuts=[s["t0"] for s in S], sets=[s["set"] for s in S],
             titles=[(s["t0"], s["ex"]["title"]) for s in S if "title" in s["ex"]], black=[(s["t0"], s["t1"]) for s in S if s["set"] == "black"])
    os.makedirs(os.path.join(OUT, ch), exist_ok=True)
    json.dump(m, open(os.path.join(OUT, ch, "meta.json"), "w"))
    print("meta", ch, len(S), "shots")


def main():
    chs, set_name = sys.argv[1].split(","), sys.argv[2]
    if set_name == "meta":
        for ch in chs:
            meta(ch)
        return
    scale = float(sys.argv[3]) if len(sys.argv) > 3 else 0.5
    step = int(sys.argv[4]) if len(sys.argv) > 4 else 2
    jobs = []
    for ch in chs:
        S = shots_for(ch)
        n = int(round(DUR[ch] * FPS))

        def shot_of(f, S=S):
            t = f / FPS
            for s_ in S:
                if s_["t0"] <= t < s_["t1"]:
                    return s_
            return S[-1]
        if len(sys.argv) > 5 and sys.argv[5] == "mid":
            frames = [int((s_["t0"] + s_["t1"]) / 2 * FPS) // 2 * 2 for s_ in S]
        elif len(sys.argv) > 5:
            frames = [int(x) for x in sys.argv[5].split(",")]
        else:
            frames = list(range(0, n, step))
        for f in frames:
            if shot_of(f)["set"] == set_name:
                jobs.append((ch, f, shot_of(f)))
    if not jobs:
        print("no frames")
        return
    hero, set_tint, cam = build(set_name, scale, int(os.environ.get("TAA", "6")))
    sc = bpy.context.scene
    for ch, f, sh in jobs:
        out = os.path.join(OUT, ch)
        os.makedirs(out, exist_ok=True)
        path = os.path.join(out, "f_%04d.png" % f)
        if os.path.exists(path):
            continue
        t0 = time.time()
        frame(sh, f / FPS, ch, hero, set_tint, cam, set_name)
        sc.render.filepath = path
        if set_name == "city" and "crowd" in bpy.data.collections:
            import citizens
            citizens.set_ink(sc.camera.matrix_world.translation.z < 6.0)
            citizens.cull(sc.camera)
        bpy.ops.render.render(write_still=True)
        print("FRAME", ch, f, sh["id"], round(time.time() - t0, 1), flush=True)


if __name__ == "__main__":
    main()
