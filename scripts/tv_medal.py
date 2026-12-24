"""TopVerse "This gold medal used to be a pile of old phones" (12 shots, 30 fps, 1080x1920).

Usage: python3 -I scripts/tv_medal.py <mh_root> <out_dir> <shot 1-12> [frames a,b | mid | all]
Reuses the street, people, hands and render helpers of tv_ink.py / tv_hands.py and the props of
tv_medal_props.py. 1 unit = 10 cm.
"""
import math
import os
import random
import sys

MH, OUT, SHOT = sys.argv[1], sys.argv[2], int(sys.argv[3])
FR = sys.argv[4] if len(sys.argv) > 4 else "mid"
sys.argv = [sys.argv[0], MH, OUT, "10"]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tv_ink as I  # noqa: E402
import tv_medal_props as P  # noqa: E402
import tv_grip as G  # noqa: E402

F, T, bpy, Vector, box = I.F, I.T, I.bpy, I.Vector, I.box
from mathutils import Matrix  # noqa: E402
E = F.E
HAPPY = [(E + "mouth-corner-puller", 1.0), (E + "eyebrows-left-up", 0.45), (E + "eyebrows-right-up", 0.45)]
SMILE = [(E + "mouth-corner-puller", 1.0), (E + "eyebrows-left-up", 0.45), (E + "eyebrows-right-up", 0.45)]

# EN voice: part 1 = 438 frames (shots 1-6), part 2 = 535 + 9 tail (shots 7-12)
LEN = {1: 47, 2: 48, 3: 86, 4: 82, 5: 69, 6: 106, 7: 45, 8: 68, 9: 109, 10: 113, 11: 103, 12: 106}
RANGES, _f = {}, 0
for _k in LEN:
    RANGES[_k] = (_f, _f + LEN[_k] - 1)
    _f += LEN[_k]

_base = dict(eyes="eyes/materials/brown_eye.png", brows="eyebrows/eyebrow001/eyebrow001",
             lashes="eyelashes/eyelashes01/eyelashes01", cloth_tint={}, shirt=None, pants=None, arms_down=41, legs_in=1.5)
_fem = "macrodetails/proportions/female-young-averagemuscle-averageweight-idealproportions"
_mal = "macrodetails/proportions/male-young-averagemuscle-averageweight-idealproportions"
I.CAST["yuki"] = dict(_base, targets=[("macrodetails/asian-female-young", 1.0), (_fem, 0.6)],
                      skin="skins/young_asian_female/young_lightskinned_female_diffuse3.png", hair="hair/long01/long01", hair_tint=(0.03, 0.022, 0.02),
                      clothes=["clothes/male_casualsuit06/male_casualsuit06", "clothes/shoes02/shoes02"])
I.CAST["yuki"]["shirt"] = (0.03, 0.55, 0.5)
I.CAST["ken"] = dict(_base, targets=[("macrodetails/asian-male-young", 1.0), (_mal, 0.6)],
                     skin="skins/young_asian_male/young_lightskinned_male_diffuse3.png", hair="hair/short02/short02", hair_tint=(0.03, 0.022, 0.02),
                     clothes=["clothes/male_casualsuit05/male_casualsuit05", "clothes/shoes05/shoes05"])
I.CAST["aya"] = dict(_base, targets=[("macrodetails/asian-female-young", 1.0), (_fem, 0.8)],
                     skin="skins/young_asian_female/young_lightskinned_female_diffuse3.png", hair="hair/ponytail01/ponytail01", hair_tint=(0.03, 0.022, 0.02),
                     clothes=["clothes/male_casualsuit06/male_casualsuit06", "clothes/shoes06/shoes06"])
I.CAST["aya"]["shirt"] = (0.9, 0.06, 0.05)
I.CAST["leo2"] = dict(I.CAST["leo"], clothes=["clothes/male_casualsuit06/male_casualsuit06", "clothes/shoes05/shoes05"], shirt=(0.04, 0.5, 0.15))
BIG = [(E + "mouth-corner-puller", 1.0), (E + "eyebrows-left-up", 0.45), (E + "eyebrows-right-up", 0.45)]


# ---------------- helpers ----------------
_hang = T.hang


def hang(arm, side, t=0.0):
    """Relaxed hanging hand: fingers half closed and the thumb resting against them, never splayed."""
    _hang(arm, side, t)
    G.fingers(arm, side, {i: (-8, -12, -6) for i in T.FINGERS})
    _, f, c, p = T.frame(arm, side)
    ax = f.cross(p)
    pb, w = arm.pose.bones, arm.matrix_world
    for n, k in (("finger1-1.", 0.3), ("finger1-2.", 0.25), ("finger1-3.", 0.2)):
        b = pb[n + side]
        d = ((w @ b.tail) - (w @ b.head)).normalized()
        goal = (f + p * 0.35).normalized()
        a = d.cross(goal)
        if a.length > 1e-3:
            T.rot_about(arm, n + side, a.normalized(), d.angle(goal) * k)


T.hang = hang

def ease(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def linear(o):
    for fc in F._fcurves(o.animation_data.action):
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"


def bake(root):
    """Join a prop (empty + children, modifiers applied) into one mesh in the root's space."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    inv = root.matrix_world.inverted()
    vs, fs, mi, mats, sm = [], [], [], [], []
    kids = [o for o in root.children_recursive]
    for o in kids:
        if o.type != "MESH":
            continue
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        M, base = inv @ o.matrix_world, len(vs)
        vs += [M @ v.co for v in me.vertices]
        m = o.data.materials[0]
        if m not in mats:
            mats.append(m)
        k = mats.index(m)
        for p in me.polygons:
            fs.append([base + i for i in p.vertices])
            mi.append(k)
            sm.append(p.use_smooth)
        ev.to_mesh_clear()
    out = bpy.data.meshes.new(root.name)
    out.from_pydata(vs, [], fs)
    for m in mats:
        out.materials.append(m)
    out.polygons.foreach_set("material_index", mi)
    out.polygons.foreach_set("use_smooth", sm)
    out.update()
    for o in kids + [root]:
        bpy.data.objects.remove(o)
    return out


_PH = []


def phone_meshes():
    if not _PH:
        for mk, col in ((P.phone_bar, (0.05, 0.12, 0.4)), (P.phone_flip, (0.7, 0.06, 0.16)), (P.phone_smart, (0.9, 0.9, 0.92)),
                        (P.phone_bar, (0.06, 0.06, 0.07)), (P.phone_flip, (0.75, 0.77, 0.82)), (P.phone_smart, (0.03, 0.03, 0.035)),
                        (P.phone_bar, (0.85, 0.45, 0.04)), (P.phone_flip, (0.15, 0.45, 0.75)), (P.phone_bar, (0.6, 0.62, 0.66)),
                        (P.phone_flip, (0.06, 0.06, 0.08)), (P.phone_bar, (0.1, 0.45, 0.25))):
            _PH.append(bake(mk(col)))
    return _PH


def phone(i=0, at=(0, 0, 0), rot=(0, 0, 0), s=1.0):
    ms = phone_meshes()
    o = bpy.data.objects.new("phone", ms[i % len(ms)])
    bpy.context.scene.collection.objects.link(o)
    o.location, o.rotation_euler, o.scale = at, rot, (s, s, s)
    return o


def heap(cx, cy, R, H, n, seed=1, s=1.0, layers=2):
    """A mound of phones: random phones lying on a cone-like surface, a few layers deep."""
    rnd = random.Random(seed)
    height = lambda r: H * max(0.0, 1 - (r / R) ** 1.25)
    core = F.mat("heapcore", (0.03, 0.03, 0.04), 0.9)
    vs, fs, N = [(cx, cy, H - 0.35 * s)], [], 40
    for j in range(1, 9):
        r = R * j / 8
        vs += [(cx + r * math.cos(k * 2 * math.pi / N), cy + r * math.sin(k * 2 * math.pi / N), height(r) - 0.35 * s) for k in range(N)]
    fs += [(0, 1 + k, 1 + (k + 1) % N) for k in range(N)]
    for j in range(7):
        a, b = 1 + j * N, 1 + (j + 1) * N
        fs += [(a + k, b + k, b + (k + 1) % N, a + (k + 1) % N) for k in range(N)]
    me = bpy.data.meshes.new("core")
    me.from_pydata(vs, [], fs)
    me.materials.append(core)
    bpy.context.scene.collection.objects.link(bpy.data.objects.new("core", me))
    out = []
    for i in range(n):
        r, a = R * 1.04 * math.sqrt(rnd.random()), rnd.random() * 2 * math.pi
        slope = math.atan2(height(max(0, r - .1)) - height(r + .1), 0.2)
        M = Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(slope, 4, "Y") @ \
            Matrix.Rotation(rnd.gauss(0, 0.28), 4, "X") @ Matrix.Rotation(rnd.gauss(0, 0.28), 4, "Y") @ \
            Matrix.Rotation(rnd.random() * 6.28, 4, "Z")
        if rnd.random() < 0.3:
            M = M @ Matrix.Rotation(math.pi, 4, "X")
        z = height(r) + (rnd.random() * 0.25 * layers + 0.05) * s
        out.append(phone(rnd.randrange(99), (cx + r * math.cos(a), cy + r * math.sin(a), max(z, 0.1 * s)), M.to_euler(), s))
    return out, height


def fall(o, f_land, z0, spin, rnd, f0, dx=0.0, dy=0.0):
    """Phone drops from z0 onto its resting place, bounces a touch, then lies still."""
    p, r = o.location.copy(), Vector(o.rotation_euler)
    v = 0.11
    dur = max(4, int(math.sqrt(2 * max(0.1, z0 - p.z) / v)))
    for k in range(dur + 1):
        u = k / dur
        F.key(o, f_land - dur + k, location=(p.x + dx * (1 - u), p.y + dy * (1 - u), p.z + (z0 - p.z) * (1 - u * u)),
              rotation_euler=Vector(r) + Vector(spin) * (1 - u))
    F.key(o, f_land + 3, location=p + Vector((0, 0, 0.22)), rotation_euler=Vector(r) + Vector((0.12, 0.1, 0)))
    F.key(o, f_land + 6, location=p, rotation_euler=r)


def sakura(x, y, s=1.0):
    n0 = set(bpy.data.materials)
    I.tree(x, y, s)
    for m in set(bpy.data.materials) - n0:
        if m.name.startswith("leaves"):
            m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (1.0, 0.42, 0.6, 1)


def petals(center, size, n, f0, f1, seed=4):
    rnd = random.Random(seed)
    m = F.mat("petal", (1.0, 0.55, 0.7), 0.6)
    me = bpy.data.meshes.new("petal")
    me.from_pydata([(-.09, 0, 0), (0, -.06, .02), (.1, 0, 0), (0, .06, .02)], [], [(0, 1, 2, 3)])
    me.materials.append(m)
    for i in range(n):
        o = bpy.data.objects.new("petal", me)
        bpy.context.scene.collection.objects.link(o)
        p = Vector(center) + Vector([(rnd.random() - .5) * q for q in size])
        r = Vector([rnd.random() * 6 for _ in range(3)])
        F.key(o, f0, location=p, rotation_euler=r)
        F.key(o, f1, location=p + Vector((rnd.uniform(1, 4), rnd.uniform(-1, 1), -rnd.uniform(2, 5))) * (f1 - f0) / 80, rotation_euler=r + Vector((4, 3, 5)))
        linear(o)


def lantern(x, y, z, s=1.0):
    red = I.emit_mat("lantern", (1.0, 0.1, 0.03), 0.7)
    blk = F.mat("lantk", (0.03, 0.02, 0.02), 0.5)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=18, radius=1.5 * s, location=(x, y, z))
    o = bpy.context.active_object
    o.scale = (1, 1, 1.25)
    o.data.materials.append(red)
    bpy.ops.object.shade_smooth()
    for k in range(-4, 5):
        a = k / 5.0
        bpy.ops.mesh.primitive_torus_add(major_radius=1.5 * s * math.sqrt(1 - a * a) + 0.01, minor_radius=0.035 * s, location=(x, y, z + a * 1.87 * s))
        bpy.context.active_object.data.materials.append(red)
    for sg in (-1, 1):
        F.cyl("lk", (x, y, z + sg * 1.9 * s), 0.75 * s, 0.35 * s, blk, verts=24)
    F.cyl("lw", (x, y, z + 3.4 * s), 0.05, 2.8 * s, blk, verts=8)


def tokyo_street(wx=-5.2, near_y=-40):
    """The street of the ink film dressed as Japan: blossom, lanterns along the shops, red lattice tower."""
    I.city_street(wx, near_y=near_y)
    I.city_world()
    for y in (62, 110, 160, 230):
        sakura(wx + 24, y, 0.95)
    for i in range(9):
        lantern(wx + 3.4, 38 + i * 9, 27.5, 1.0)
    red = F.mat("towerred", (0.95, 0.16, 0.03), 0.5)
    wht = F.mat("towerw", (0.95, 0.95, 0.95), 0.5)
    tx, ty, H0 = wx + 62, 560, 330.0
    half = lambda z: 4 + 46 * (1 - z / H0) ** 2.2
    lv = [0, 45, 85, 120, 150, 178, 204, 228, 250, 270, 290, 310, 328]

    def bar(a, b, w, m):
        a, b = Vector(a), Vector(b)
        o = box("tb", (a + b) / 2, (w, w, (b - a).length), m)
        o.rotation_mode = "QUATERNION"
        o.rotation_quaternion = (b - a).to_track_quat("Z", "Y")
    for i in range(len(lv) - 1):
        a, b, ha, hb = lv[i], lv[i + 1], half(lv[i]), half(lv[i + 1])
        c = [(1, 1), (-1, 1), (-1, -1), (1, -1)]
        for k in range(4):
            (x0, y0), (x1, y1) = c[k], c[(k + 1) % 4]
            m = wht if i in (4, 8) else red
            bar((tx + x0 * ha, ty + y0 * ha, a), (tx + x0 * hb, ty + y0 * hb, b), 4, m)
            bar((tx + x0 * ha, ty + y0 * ha, a), (tx + x1 * hb, ty + y1 * hb, b), 2, m)
            bar((tx + x0 * hb, ty + y0 * hb, b), (tx + x1 * hb, ty + y1 * hb, b), 2, m)
    box("deck", (tx, ty, 150), (half(150) * 2.7, half(150) * 2.7, 14), wht, 1)
    box("deck2", (tx, ty, 250), (half(250) * 3, half(250) * 3, 8), wht, 1)
    F.cyl("ant", (tx, ty, H0 + 25), 1.6, 60, wht, verts=10)


def phone_in(arm, side, f, held, sol, dW=(0, 0, 0)):
    """Phone resting on the palm, screen free, fingertips round its edge."""
    G.put(arm, side, sol, dW)
    M = G.phone_grip(arm, side)
    held.rec[f] = held._wrist().inverted() @ M


class HeldM(T.Held):
    """Held with an explicit matrix (roll matters for phones)."""


def hang_medal(arm, side, f, p, md, sway=0.0, L=1.15):
    """Key the medal below fist point p (its ribbon runs up through the fist)."""
    F.key(md, f, location=p + Vector((0, 0, -L)), rotation_euler=(sway * 0.5, sway * 0.25, md["yaw"] + sway))


def held_medal(r, yaw, L=1.15):
    md = P.medal(r, ribbon=False)
    md["yaw"] = yaw
    blue, white = F.mat("ribb", (0.02, 0.13, 0.7), 0.7), F.mat("ribw", (0.92, 0.93, 0.95), 0.7)
    for sg in (-1, 1):
        g = P.empty("rib")
        g.parent, g.location, g.rotation_euler = md, (0, sg * 0.012, r * 1.16), (0, sg * math.radians(5), 0)
        h = L - r * 1.16 + 0.55
        box("rb", (0, 0, h / 2), (0.3, 0.016, h), blue, 0, g)
        box("rw", (0, 0, h / 2), (0.09, 0.02, h), white, 0, g)
    return md


def sparkle(loc, f_on, s=1.0, cam=None, life=12):
    """Four-point glint that flashes and turns."""
    m = I.emit_mat("spark", (1, 0.95, 0.75), 6)
    vs = [(0, 0, 0)]
    for k in range(8):
        r = (1.0 if k % 2 == 0 else 0.09)
        vs.append((r * math.sin(k * math.pi / 4), 0, r * math.cos(k * math.pi / 4)))
    me = bpy.data.meshes.new("spark")
    me.from_pydata(vs, [], [(0, 1 + k, 1 + (k + 1) % 8) for k in range(8)])
    me.materials.append(m)
    o = bpy.data.objects.new("spark", me)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    if cam:
        d = Vector(cam) - Vector(loc)
        o.rotation_euler = (0, 0, math.atan2(d.y, d.x) + math.pi / 2)
    rz = o.rotation_euler[2]
    for f, k in ((f_on - 1, 0.0), (f_on, 0.0), (f_on + life // 2, s), (f_on + life, 0.0)):
        F.key(o, f, scale=(k, k, k), rotation_euler=(0, (f - f_on) * 0.05, rz))
    return o


def small_lights(tgt, k, warm=(1, 0.95, 0.88)):
    """Same three-light setup for table-top shots."""
    t = P.empty("t")
    t.location = tgt
    F.area_light("key", Vector(tgt) + Vector((-3, -4, 5)) * k, 420 * k * k, 2.5 * k, t, warm)
    F.area_light("fill", Vector(tgt) + Vector((4, -3, 2.5)) * k, 160 * k * k, 3 * k, t, (0.85, 0.94, 1))
    F.area_light("rim", Vector(tgt) + Vector((1, 4, 4)) * k, 300 * k * k, 2 * k, t, (1, 0.97, 0.92))


def backdrop(y=24, tint=(0.62, 0.3, 0.18)):
    """Real room behind table-top shots: brick wall, window, shelf with boxes and plants."""
    box("bw", (0, y, 12), (120, 0.6, 70), I.brick_mat("bdbrick", tint, "XZ"))
    box("bwin", (9, y - 0.5, 16), (13, 0.3, 15), I.emit_mat("bdwin", (0.42, 0.7, 1.0), 1.5))
    fr = F.mat("bdf", (0.96, 0.96, 0.94), 0.4)
    for x, z, w, h in ((9, 23.6, 14, 0.8), (9, 8.4, 14, 0.8), (2.4, 16, 0.8, 15), (15.6, 16, 0.8, 15), (9, 16, 0.5, 15), (9, 16, 13, 0.5)):
        box("bf", (x, y - 0.8, z), (w, 0.5, h), fr, 0.05)
    wood = F.mat("bdshelf", (0.4, 0.2, 0.08), 0.5)
    cols = [(0.9, 0.2, 0.1), (0.1, 0.4, 0.9), (0.95, 0.7, 0.05), (0.1, 0.6, 0.3), (0.6, 0.2, 0.7)]
    for z in (7, 13, 19):
        box("bs", (-9, y - 2, z), (15, 3, 0.4), wood, 0.05)
        for j in range(5):
            h = 2.2 + (j * 7 + int(z)) % 3 * 0.7
            box("bb", (-14.4 + j * 2.7, y - 2, z + 0.2 + h / 2), (1.9, 2, h), F.mat("bdb", cols[(j + int(z)) % 5], 0.5), 0.15)


# ---------------- shots ----------------
def shot1(f0, f1):
    """Kai swings the gold medal up in front of the camera on a Tokyo street."""
    I.person_blend("kai", HAPPY)
    wx = -5.2
    kx, ky = wx + 16, 20
    arm, h = I.place_person("kai", (kx, ky), math.radians(-14), HAPPY)
    tokyo_street(wx)
    md = held_medal(0.62, math.radians(-16), 1.45)
    sc = bpy.context.scene
    T.light_view(True)
    for f in range(f0, f1 + 1):
        sc.frame_set(f)
        k = (f - f0) / 30.0
        up = ease((f - f0) / 9.0)

        def pose(a, f=f, k=k, up=up):
            I.alive(a, f, 0.9, 2.0)
            F.turn(a, "head", "X", 3 * math.sin(k * 6))
            F.turn(a, "head", "Z", 5)
            I.talk(a, f, 0.8)
            T.hang(a, "L", f / 9.0)
            sol = G.natural(a, "R", "medal", (-2.1, -3.0, h * 0.80), (0.35, -0.6, 0.5), (1, 0.4, 0))
            G.put(a, "R", sol, (0, 0, h * (-0.075 * (1 - up) + 0.006 * math.sin(k * 5))))
            p, _ = G.fist(a, "R")
            a["p"] = p
        F.key_pose(arm, f, pose)
        hang_medal(arm, "R", f, Vector(arm["p"]), md, 0.42 * math.exp(-k * 1.3) * math.sin(k * 7.0), 1.45)
    T.light_view(False)
    petals((kx, ky - 2, h * 0.8), (22, 26, 16), 60, f0, f1)
    cam, cd, aim = F.camera(lens=40)
    c1 = Vector((kx - 3.6, ky - 11.0, h * 0.82))
    F.key(cam, f0, location=(kx - 4.6, ky - 14.5, h * 0.80))
    F.key(cam, f1, location=c1)
    F.key(aim, f0, location=(kx - 0.7, ky - 2, h * 0.80))
    F.key(aim, f1, location=(kx - 1.0, ky - 2.5, h * 0.80))
    for i, fr in enumerate((14, 26, 38)):
        sparkle(Vector(arm["p"]) + Vector(((-.35, .3, .1)[i], -0.35, -1.45 + (.3, -.1, .35)[i])), f0 + fr, 0.75, c1)
    I.dof(cd, aim, 1.0)
    I.lights((kx, ky, h * 0.78), 0.4)


def shot2(f0, f1):
    """Phones rain down and bury the table: 'used to be a pile of old phones'."""
    P.table()
    I.city_world()
    rnd = random.Random(8)
    ph, _ = heap(0, 0, 5.2, 3.0, 950, 5, 1.0)
    order = sorted(ph, key=lambda o: Vector((o.location.x, o.location.y)).length + rnd.random() * 2)
    for i, o in enumerate(order[::3]):  # a third of them is still falling
        fall(o, f0 + 2 + int(i / len(order[::3]) * (f1 - f0 - 4)), 9 + rnd.random() * 2, [rnd.uniform(-4, 4) for _ in range(3)], rnd, f0,
             rnd.uniform(-.8, .8), rnd.uniform(-.8, .8))
    backdrop(22)
    cam, cd, aim = F.camera(lens=38)
    F.key(cam, f0, location=(-2.5, -8.2, 5.2))
    F.key(cam, f1, location=(1.6, -9.6, 6.0))
    aim.location = (0, 0, 2.0)
    I.dof(cd, aim, 0.5)
    small_lights((0, 0, 1.5), 2.6)


def shot3(f0, f1):
    """Yuki on a Tokyo street asks people for their old phones: talks, waves a flip phone at us."""
    I.person_blend("yuki", SMILE)
    wx = -5.2
    x0, y0 = wx + 16, 22
    arm, h = I.place_person("yuki", (x0, y0), math.radians(-8), SMILE)
    bx = P.donation_box()
    bx.location, bx.rotation_euler, bx.scale = (x0 + 7.6, y0 + 4, 0), (0, 0, math.radians(-14)), (1.25,) * 3
    tokyo_street(wx)
    ph = phone(1)
    held = HeldM(ph, arm, "R")
    sc = bpy.context.scene
    T.light_view(True)
    for f in range(f0, f1 + 2, 2):
        sc.frame_set(f)
        k = (f - f0) / 30.0

        def pose(a, f=f, k=k):
            I.alive(a, f, 1.1, 1.0)
            I.talk(a, f, 1.0)
            F.turn(a, "head", "X", 5 * math.sin(k * 4.2))
            F.turn(a, "head", "Z", 7 * math.sin(k * 1.9))
            g = math.sin(k * 3.6)
            offer = G.natural(a, "L", "offer", (2.6, -2.6, h * 0.62), (0.5, -1, 0.15), (-0.3, -0.35, 1))
            G.put(a, "L", offer, (0.35 * g, -0.1 * g, h * 0.018 * math.sin(k * 5)))
            G.relaxed(a, "L", 0.45)
            show = G.natural(a, "R", "show", (-1.9, -2.9, h * 0.73), *G.phone_f("R", (0.08, -0.1, 1), (0.12, -1, 0.05)))
            phone_in(a, "R", f, held, show, (0.12 * math.sin(k * 6), 0, h * 0.012 * math.sin(k * 5)))
        F.key_pose(arm, f, pose)
    held.finish(f0, f1)
    petals((x0, y0 - 2, h * 0.8), (24, 26, 18), 70, f0, f1, 6)
    cam, cd, aim = F.camera(lens=34)
    F.key(cam, f0, location=(x0 - 3.0, y0 - 21, h * 0.82))
    F.key(cam, f1, location=(x0 - 1.0, y0 - 17.5, h * 0.84))
    F.key(aim, f0, location=(x0 + 1.0, y0, h * 0.70))
    F.key(aim, f1, location=(x0 + 0.2, y0, h * 0.74))
    I.dof(cd, aim, 1.1)
    I.lights((x0, y0, h * 0.72), 0.42)


def trash_can(x, y):
    g = I.paint_mat("binm", (0.12, 0.35, 0.22), 0.5)
    d = F.mat("bind", (0.015, 0.015, 0.02), 0.9)
    F.cyl("bin", (x, y, 3.6), 2.0, 7.2, g, verts=48)
    F.cyl("binin", (x, y, 7.2), 1.75, 0.06, d, verts=48)
    bpy.ops.mesh.primitive_torus_add(major_radius=2.0, minor_radius=0.18, location=(x, y, 7.2), major_segments=48)
    bpy.context.active_object.data.materials.append(g)
    bpy.ops.object.shade_smooth()
    for i in range(24):
        a = i * math.pi / 12
        box("rib", (x + 2.02 * math.cos(a), y + 2.02 * math.sin(a), 3.5), (0.12, 0.12, 6.2), g)
    rnd = random.Random(2)
    pap = F.mat("paper", (0.9, 0.9, 0.88), 0.9)
    for i in range(7):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.55, location=(x + rnd.uniform(-1, 1), y + rnd.uniform(-1, 1), 7.2))
        bpy.context.active_object.data.materials.append(pap if i % 3 else F.mat("can", (0.85, 0.1, 0.08), 0.3))


def shot4(f0, f1):
    """Ken is about to bin his old phone, stops ('don't throw them away'), and turns to the yellow box instead."""
    I.person_blend("ken", SMILE)
    wx = -5.2
    x0, y0 = wx + 16, 22
    arm, h = I.place_person("ken", (x0, y0), 0, SMILE)
    trash_can(x0 - 4.5, y0 - 2.4)
    bx = P.donation_box()
    bx.location, bx.rotation_euler, bx.scale = (x0 + 6.1, y0 - 0.1, 0), (0, 0, math.radians(-62)), (1.25,) * 3
    tokyo_street(wx)
    held = HeldM(phone(0), arm, "R")
    sc = bpy.context.scene
    a1, a2 = f0 + 34, f0 + 54   # stops / over the box
    for f, y in ((f0, -52), (a1, -52), (a2, 78), (f1, 78)):
        F.key(arm, f, rotation_euler=(0, 0, math.radians(y)))

    T.light_view(True)
    for f in range(f0, f1 + 2, 2):
        sc.frame_set(f)
        k = (f - f0) / 30.0
        u = ease((f - a1) / (a2 - a1))
        tq = ease((f - f0 - 20) / 8.0) * (1 - u)  # shakes his head: no!

        def pose(a, f=f, k=k, u=u, tq=tq):
            I.alive(a, f, 1.0, 3.0)
            F.turn(a, "head", "Z", 10 * tq * math.sin(k * 15) - 30 * u - 8 * (1 - u))
            F.turn(a, "head", "X", 14 * (1 - tq) * (1 - u) + 6 * u)
            I.talk(a, f, 0.6 * max(tq, u))
            T.hang(a, "L", f / 9.0)
            b1 = G.natural(a, "R", "bin", (-1.2, -3.3, h * 0.57), *G.phone_f("R", (0.25, -0.75, 0.55), (0.2, 0.25, 0.95)))
            b2 = G.natural(a, "R", "slot", (-1.1, -2.4, 9.9), *G.phone_f("R", (0.35, -1, 0.0), (0.1, 0.1, 1)))
            push = ease((f - a2) / 22.0)
            dw = Vector((0, 0.5 * math.sin(math.pi * u) - 1.2 * push, 0.12 * math.sin(k * 5) + 0.9 * tq + 1.6 * math.sin(math.pi * u)))
            phone_in(a, "R", f, held, G.mix(b1, b2, u), dw)
        F.key_pose(arm, f, pose)
    held.finish(f0, f1)
    petals((x0, y0 - 2, h * 0.8), (24, 26, 18), 70, f0, f1, 9)
    cam, cd, aim = F.camera(lens=30)
    F.key(cam, f0, location=(x0 - 1.5, y0 - 19, h * 0.86))
    F.key(cam, f1, location=(x0 + 1.4, y0 - 17.5, h * 0.84))
    F.key(aim, f0, location=(x0 - 1.4, y0 - 1, h * 0.62))
    F.key(aim, a1, location=(x0 - 1.0, y0 - 1, h * 0.63))
    F.key(aim, f1, location=(x0 + 1.6, y0 - 1, h * 0.65))
    I.dof(cd, aim, 1.2)
    I.lights((x0, y0, h * 0.65), 0.42)


def shot5(f0, f1):
    """Yellow boxes all along the street, phones drop into the slot of the first one."""
    wx = -5.2
    tokyo_street(wx)
    xs = wx + 15
    for i in range(9):
        b = P.donation_box()
        b.scale = (1.25,) * 3
        b.location, b.rotation_euler = (xs - 0.6 * (i % 2), 16 + i * 13, 0), (0, 0, math.radians(18))
        s0 = f0 + 2 + i * 4  # they pop up one after another
        if i:
            for f, k in ((s0 - 1, 0.001), (s0, 0.001), (s0 + 5, 1.12), (s0 + 8, 1.0)):
                F.key(b, f, scale=(1.25 * k,) * 3)
        else:
            R = Matrix.Rotation(math.radians(18), 3, "Z")
            slot = Vector(b.location) + R @ (Vector((0, -2.2, 7.95)) * 1.25)
    n_ = R @ Vector((0, -1, 0))
    side = R @ Vector((1, 0, 0))
    for j in range(8):  # phones fly in, screen up, long axis across the slot's depth
        o = phone(j)
        t1 = f0 + 6 + j * 8
        dx = (-0.8, 0.7, 0.0, 0.9, -0.5, 0.4, -0.9, 0.2)[j]
        rz = math.radians(18 + (180 if j % 2 else 0))
        for k in range(19):
            u = k / 18
            dist = 9.5 * (1 - u) ** 1.2 - 1.5 * u
            q = slot + side * (dx + (1 - u) * dx * 3) + n_ * dist + Vector((0, 0, 3.6 * math.sin(math.pi * min(1, u * 1.05)) * (1 - u) - 1.5 * (1 - u) ** 2))
            F.key(o, t1 - 18 + k, location=q, rotation_euler=((1 - u) * 5.5, (1 - u) * (1.5 - j % 3), rz))
        I.keyvis(o, [(f0 - 30, False), (t1 - 18, True), (t1 + 1, False)])
    petals((xs, 10, 8), (24, 30, 14), 70, f0, f1, 12)
    cam, cd, aim = F.camera(lens=30)
    F.key(cam, f0, location=(xs + 5.0, -2.5, 12.5))
    F.key(cam, f1, location=(xs + 7.6, -4.5, 15.5))
    F.key(aim, f0, location=(xs + 0.6, 16, 8.6))
    F.key(aim, f1, location=(xs + 1.6, 18, 8.8))
    I.dof(cd, aim, 2.0)
    I.lights((xs, 14, 7), 0.35)


def shot6(f0, f1):
    """People toss their phones onto a mountain of phones that towers over the street."""
    for n_ in ("ken", "yuki"):
        I.person_blend(n_, SMILE)
    wx = -5.2
    tokyo_street(wx, near_y=-60)
    for o in list(bpy.data.objects):  # nothing may stick out of the mountain or stand in front of people
        if o.name.split(".")[0] in ("pole", "arm", "lamphead", "trunk", "Icosphere") and o.location.x < wx + 32 and o.location.y < 125:
            bpy.data.objects.remove(o)
    cx, cy, R, Hh = wx + 22, 62, 27, 34
    ph, hf = heap(cx, cy, R, Hh, 4600, 3, 2.1)
    rnd = random.Random(5)
    for i, o in enumerate(rnd.sample(ph, 420)):
        fall(o, f0 + 3 + int(i / 420 * (f1 - f0 + 22)), o.location.z + 26, [rnd.uniform(-5, 5) for _ in range(3)], rnd, f0,
             rnd.uniform(-5, 5), rnd.uniform(-6, 1))
    sc = bpy.context.scene
    who = [("ken", cx - 5.5, 22, 188, 5), ("yuki", cx + 6, 24, 172, 18)]
    rigs = [(I.place_person(n, (x, y), math.radians(w), SMILE), x, y, s) for n, x, y, w, s in who]
    T.light_view(True)
    throws = []
    for (arm, h), x, y, s in rigs:
        for f in range(f0, f1 + 2, 2):
            sc.frame_set(f)
            k = (f - f0) / 30.0
            c = ((f - f0 - s) % 34) / 34.0  # one throw per 34 frames
            up = ease(c / 0.3) * (1 - ease((c - 0.42) / 0.4)) if c >= 0 else 0

            def pose(a, f=f, k=k, up=up, h=h):
                I.alive(a, f, 1.2, h)
                F.turn(a, "head", "X", -14 - 8 * up)
                F.turn(a, "spine03", "X", 8 - 14 * up)
                for sd, sx in (("R", -1), ("L", 1)):
                    lo = G.natural(a, sd, "low", (sx * 1.1, -2.9, h * 0.56), (-sx * 0.1, -1, 0.25), (-sx * 0.6, 0.2, 0.8))
                    hi = G.natural(a, sd, "high", (sx * 1.3, -3.0, h * 0.88), (0, -0.6, 0.9), (-sx * 0.35, -0.7, 0.4))
                    G.put(a, sd, G.mix(lo, hi, up))
                    G.relaxed(a, sd, 0.9 - 0.6 * up)
            F.key_pose(arm, f, pose)
        for n in range(4):
            throws.append((arm, h, f0 + s + n * 34 + 11, n))
    T.light_view(False)
    for arm, h, t, n in throws:
        o = phone(n * 3 + int(h * 10), s=1.3)
        a = T.at(arm, 0, -3.4, h * 0.95)
        b = Vector((cx + rnd.uniform(-5, 5), cy - R * 0.62, 0))
        b.z = hf((Vector((b.x, b.y)) - Vector((cx, cy))).length) + 0.6
        hold = T.at(arm, 0, -3.0, h * 0.56)
        F.key(o, t - 11, location=hold, rotation_euler=(0.3, 0, 0))
        for k in range(23):
            u = k / 22
            F.key(o, t + k, location=a.lerp(b, u) + Vector((0, 0, 9 * 4 * u * (1 - u))), rotation_euler=(0.3 + u * 9, u * 3, u * 2))
        I.keyvis(o, [(f0 - 40, False), (t - 10, True)])
    petals((cx, 12, 14), (34, 30, 26), 70, f0, f1, 15)
    cam, cd, aim = F.camera(lens=26)
    F.key(cam, f0, location=(cx - 3, -2, 13))
    F.key(cam, f1, location=(cx + 3, -14, 19))
    F.key(aim, f0, location=(cx, 40, 15))
    F.key(aim, f1, location=(cx, 50, 18))
    I.lights((cx, 24, 14), 0.6)


def shot7(f0, f1):
    """An old phone comes apart in mid-air: shell, screen, keys, circuit board with gold tracks, battery."""
    I.workshop()
    tgt = Vector((0, -6, 14))
    root = P.empty("explode")
    root.location = tgt
    red = I.paint_mat("shell", (0.05, 0.2, 0.75), 0.3)
    drk = F.mat("shd", (0.03, 0.03, 0.035), 0.35)
    keyc = F.mat("shk", (0.9, 0.91, 0.94), 0.35)
    grn = F.mat("pcb", (0.01, 0.28, 0.1), 0.35)
    gold = F.mat("pcbgold", (1.0, 0.62, 0.12), 0.2, 1.0)
    met = F.mat("shmet", (0.75, 0.77, 0.8), 0.25, 1.0)
    S = 4.0

    def part(name, dep, y0=0.0):
        g = P.empty(name)
        g.parent = root
        for f, u in ((f0, 0.0), (f0 + 5, 0.0), (f0 + 19, 1.0), (f1, 1.12)):
            F.key(g, f, location=(0, y0 + (dep - y0) * u, 0))
        return g
    # depth axis = y (negative toward the camera)
    fr = part("front", -3.5, -0.34)
    for x in (-0.225, 0.225):
        box("fs", (x * S, 0, 0), (0.04 * S, 0.18, 1.1 * S), red, 0.05, fr)
    for z, hh in ((0.5, 0.1), (0.055, 0.08), (-0.52, 0.06)):
        box("fb", (0, 0, z * S), (0.48 * S, 0.18, hh * S), red, 0.05, fr)
    for x in (-0.07, 0.07):  # keypad web
        box("fv", (x * S, 0, -0.23 * S), (0.025 * S, 0.14, 0.52 * S), red, 0.02, fr)
    for k in range(3):
        box("fh", (0, 0, (-0.11 - k * 0.12) * S), (0.44 * S, 0.14, 0.022 * S), red, 0.02, fr)
    sc_ = part("lcdp", -2.4, -0.27)
    box("lcdf", (0, 0, 0.27 * S), (0.4 * S, 0.1, 0.36 * S), met, 0.03, sc_)
    box("lcdg", (0, -0.07, 0.27 * S), (0.36 * S, 0.04, 0.31 * S), I.emit_mat("lcdglow", (0.35, 0.85, 0.3), 0.9), 0, sc_)
    kp = part("keys", -1.6, -0.36)
    for r in range(4):
        for c in range(3):
            box("k", ((c - 1) * 0.135 * S, 0, (-0.05 - r * 0.12) * S), (0.11 * S, 0.2, 0.085 * S), keyc, 0.07, kp)
    pc = part("pcbp", -0.1, -0.05)
    box("pcb", (0, 0, 0), (0.44 * S, 0.08, 1.02 * S), grn, 0.02, pc)
    rnd = random.Random(4)
    for i in range(10):
        box("chip", (rnd.uniform(-.13, .13) * S, -0.08, (0.42 - i * 0.09) * S), (rnd.uniform(.06, .15) * S, 0.12, rnd.uniform(.04, .07) * S), drk if i % 3 else met, 0.02, pc)
    for i in range(13):  # the gold we are after
        x = (-0.195 + i * 0.0325) * S
        box("tr", (x, -0.05, 0.485 * S), (0.018 * S, 0.03, 0.05 * S), gold, 0, pc)
        box("tr", (x, -0.05, (-0.45 + 0.02 * (i % 3)) * S), (0.012 * S, 0.03, (0.1 + 0.04 * (i % 3)) * S), gold, 0, pc)
    for sx in (-1, 1):
        box("tl", (sx * 0.2 * S, -0.05, 0), (0.014 * S, 0.03, 0.85 * S), gold, 0, pc)
    bt = part("batt", 1.3, 0.2)
    box("bat", (0, 0, -0.1 * S), (0.36 * S, 0.22, 0.55 * S), F.mat("batm", (0.95, 0.75, 0.05), 0.4), 0.06, bt)
    box("batl", (0, -0.115, -0.05 * S), (0.36 * S, 0.02, 0.14 * S), drk, 0, bt)
    bk = part("back", 2.6, 0.25)
    box("bk", (0, 0, 0), (0.48 * S, 0.22, 1.1 * S), red, 0.09, bk)
    for sx in (-1, 1):
        for sz in (-1, 1):  # screws spin out
            g = P.empty("screw")
            g.parent = root
            for f, u in ((f0, 0.0), (f0 + 4, 0.0), (f0 + 17, 1.0), (f1, 1.1)):
                F.key(g, f, location=(sx * (0.19 + 0.16 * u) * S, -0.42 - 3.9 * u, sz * (0.46 + 0.1 * u) * S), rotation_euler=(0, u * 14, 0))
            F.cyl("sh", (0, 0, 0), 0.13, 0.08, met, (math.pi / 2, 0, 0), g, 20)
            F.cyl("ss", (0, 0.2, 0), 0.06, 0.4, met, (math.pi / 2, 0, 0), g, 12)
    F.key(root, f0, rotation_euler=(0.1, 0, math.radians(15)))
    F.key(root, f0 + 19, rotation_euler=(0.12, 0, math.radians(46)))
    F.key(root, f1, rotation_euler=(0.12, 0, math.radians(52)))
    I.city_world()
    I.dust(tgt, (16, 16, 12), 40, f0, f1, 5)
    cam, cd, aim = F.camera(lens=36)
    F.key(cam, f0, location=(0, -17.0, 16.5))
    F.key(cam, f0 + 19, location=(0.9, -24.0, 19.0))
    F.key(cam, f1, location=(1.1, -23.5, 19.2))
    aim.location = tgt + Vector((0.7, 0, 0))
    I.dof(cd, aim, 1.6)
    I.lights(tgt, 0.24)


def hot_mat(name, strength=7.0):
    """Molten metal: yellow-white core, orange skin, moving noise."""
    m, n, l, b = I.nodes_mat(name)
    tc, mp, ns, r = (n.new("ShaderNode" + k) for k in ("TexCoord", "Mapping", "TexNoise", "ValToRGB"))
    ns.inputs["Scale"].default_value = 1.6
    ns.inputs["Detail"].default_value = 5
    r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (1.0, 0.13, 0.0, 1), (1.0, 0.62, 0.12, 1)
    r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = 0.32, 0.66
    l.new(tc.outputs["Object"], mp.inputs[0])
    l.new(mp.outputs[0], ns.inputs["Vector"])
    l.new(ns.outputs[0], r.inputs[0])
    l.new(r.outputs[0], b.inputs["Emission Color"])
    b.inputs["Base Color"].default_value = (0.1, 0.02, 0, 1)
    b.inputs["Emission Strength"].default_value = strength
    return m, mp


def shot8(f0, f1):
    """Furnace hall: a tilting crucible pours glowing metal into a bar mould, sparks fly."""
    dk = F.mat("hallfloor", (0.16, 0.15, 0.16), 0.55)
    box("floor", (0, 20, -0.5), (160, 140, 1), dk)
    box("wall", (0, 34, 30), (160, 1, 70), I.brick_mat("hallbrick", (0.5, 0.2, 0.11), "XZ"))
    st = F.mat("beam", (0.12, 0.3, 0.5), 0.45, 0.6)
    for x in (-24, 24):
        box("col", (x, 30, 30), (3, 3, 62), st, 0.2)
    box("furn", (-15, 28, 11), (15, 10, 22), F.mat("furnm", (0.3, 0.31, 0.34), 0.5, 0.5), 0.6)
    box("mouth", (-15, 22.9, 10), (8, 0.4, 7), I.emit_mat("mouthglow", (1.0, 0.25, 0.02), 6))
    box("win", (15, 33.3, 34), (18, 0.4, 16), I.emit_mat("hallwin", (0.4, 0.65, 1.0), 1.6))
    for x in (9, 15, 21):
        box("wf", (x, 33, 34), (0.6, 0.6, 16), st)
    hot, mp = hot_mat("hot", 6.0)
    F_ = mp.inputs["Location"]
    for f, v in ((f0, 0), (f1, 1)):
        F_.default_value = (0, 0, 5.0 * v)
        F_.keyframe_insert("default_value", frame=f)
    clay = F.mat("clay", (0.33, 0.3, 0.3), 0.85)
    iron = F.mat("iron", (0.2, 0.2, 0.22), 0.45, 0.8)
    # crucible: lathe profile, pivot at the lip so the stream starts at a fixed point
    lip = Vector((-2.6, 0, 14.5))
    piv = P.empty("piv")
    piv.location = lip
    prof = [(0, 0), (2.0, 0), (2.5, 0.8), (2.9, 4.5), (3.0, 6.0), (2.6, 6.0), (2.5, 4.5), (2.1, 1.0), (0, 0.8)]
    N = 56
    vs, fs = [], []
    for r, z in prof:
        vs += [(r * math.cos(a * 2 * math.pi / N) - 2.8, r * math.sin(a * 2 * math.pi / N), z - 6.0) for a in range(N)]
    for j in range(len(prof) - 1):
        fs += [(j * N + a, j * N + (a + 1) % N, (j + 1) * N + (a + 1) % N, (j + 1) * N + a) for a in range(N)]
    me = bpy.data.meshes.new("cru")
    me.from_pydata(vs, [], fs)
    me.materials.append(clay)
    for p in me.polygons:
        p.use_smooth = True
    cr = bpy.data.objects.new("cru", me)
    bpy.context.scene.collection.objects.link(cr)
    cr.parent = piv
    for z in (-1.6, -4.2):
        bpy.ops.mesh.primitive_torus_add(major_radius=3.0 if z > -3 else 2.75, minor_radius=0.22, location=(-2.8, 0, z), major_segments=56)
        t = bpy.context.active_object
        t.data.materials.append(iron)
        t.parent = piv
    for sg in (-1, 1):
        F.cyl("trun", (-2.8, sg * 4.4, -1.6), 0.4, 3.0, iron, (math.pi / 2, 0, 0), piv)
    tilt0, tilt1 = math.radians(52), math.radians(74)
    for f, a in ((f0, tilt0), (f0 + 8, math.radians(62)), (f1, tilt1)):
        F.key(piv, f, rotation_euler=(0, a, 0))
    # melt surface inside: a disc kept level just under the lip
    pool = F.cyl("pool", (-3.6, 0, 14.42), 2.35, 0.1, hot, verts=48)
    pool.scale = (0.9, 1, 1)
    # stream: falls as a parabola from the lip to the mould, lumpy tube
    land = Vector((0.2, 0, 4.0))
    pts = [lip + Vector(((land.x - lip.x) * u, 0, -(lip.z - land.z) * u * u)) for u in [i / 16 for i in range(17)]]
    pts = [lip + Vector((-0.7, 0, 0.0))] + pts
    s = I.stroke([tuple(p) for p in pts], hot, 0.42)
    s.data.bevel_factor_end = 0
    for f, v in ((f0, 0.35), (f0 + 5, 1.0)):
        s.data.bevel_factor_end = v
        s.data.keyframe_insert("bevel_factor_end", frame=f)
    # ingot moulds in a row, first one fills
    for i, x in enumerate((-9.2, 0.5, 10.2)):
        for sg in (-1, 1):
            box("ms", (x, sg * 1.9, 2.8), (8.0, 0.7, 3.0), iron, 0.12)
            box("me", (x + sg * 3.8, 0, 2.8), (0.7, 4.0, 3.0), iron, 0.12)
        box("mb", (x, 0, 1.5), (8.0, 4.0, 0.5), iron)
        lv = box("melt", (x, 0, 0), (7.0, 3.2, 0.3), hot)
        for f, z in (((f0, 2.2), (f1, 3.95)) if i == 1 else ((f0, 3.9), (f1, 3.9))):
            F.key(lv, f, location=(x, 0, z))
        if i == 2:
            lv.hide_render = True
    box("bench", (0, 0, 0.6), (34, 7, 1.3), F.mat("benchst", (0.35, 0.36, 0.38), 0.5, 0.7), 0.1)
    # sparks: little ballistic streaks out of the splash
    rnd = random.Random(11)
    sm = I.emit_mat("sparkm", (1.0, 0.5, 0.1), 14)
    for i in range(150):
        t0 = f0 - 14 + rnd.random() * (f1 - f0 + 14)
        v = Vector((rnd.gauss(0, 0.22), rnd.gauss(-0.05, 0.2), rnd.uniform(0.25, 0.62)))
        o = box("sp", (0, 0, 0), (0.05, 0.05, 0.3), sm)
        o.rotation_mode = "QUATERNION"
        for k in range(0, 25, 4):
            q = land + v * k + Vector((0, 0, -0.5 * 0.03 * k * k))
            w = v + Vector((0, 0, -0.03 * k))
            z = max(0.0, 1 - k / 24)
            F.key(o, int(t0) + k, location=q, rotation_quaternion=w.to_track_quat("Z", "Y"), scale=(z, z, z))
        I.keyvis(o, [(f0 - 60, False), (int(t0), True), (int(t0) + 24, False)])
    w = bpy.data.worlds.new("hall")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.25, 0.4, 0.7, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
    bpy.context.scene.world = w
    cam, cd, aim = F.camera(lens=32)
    F.key(cam, f0, location=(6.5, -24, 13.5))
    F.key(cam, f1, location=(3.0, -19, 11.0))
    F.key(aim, f0, location=(-1.6, 0, 10.2))
    F.key(aim, f1, location=(-1.0, 0, 9.0))
    I.dof(cd, aim, 1.8)
    I.lights((0, 0, 9), 0.2)
    t = P.empty("t")
    t.location = (-2, 0, 14)
    F.area_light("glow", (0, -4, 5), 1500, 3, t, (1, 0.35, 0.06))


def scale_prop(readout):
    """Kitchen/jeweller scale with a segment display showing "6 g"."""
    root = P.empty("scale")
    wht = I.paint_mat("scw", (0.92, 0.93, 0.95), 0.3)
    box("sb", (0, 0, 0.35), (4.6, 4.2, 0.7), wht, 0.2, root)
    F.cyl("plate", (0, 0.35, 0.8), 1.55, 0.14, F.mat("plate", (0.8, 0.82, 0.85), 0.18, 1.0), parent=root, verts=64)
    d = P.empty("disp")
    d.parent, d.location, d.rotation_euler = root, (0, -2.25, 0.62), (math.radians(-20), 0, 0)
    box("db", (0, 0, 0), (2.5, 0.12, 0.95), F.mat("dbk", (0.01, 0.02, 0.015), 0.2), 0.05, d)
    dig = {}
    for k in range(0, 7):
        c = bpy.data.curves.new("dg", "FONT")
        c.body = "%d g" % k
        c.size, c.align_x, c.align_y, c.extrude = 0.85, "CENTER", "CENTER", 0.01
        o = bpy.data.objects.new("dg%d" % k, c)
        bpy.context.scene.collection.objects.link(o)
        o.parent, o.location, o.rotation_euler = d, (0, -0.08, 0), (math.pi / 2, 0, 0)
        c.materials.append(I.emit_mat("dgm", (0.2, 1.0, 0.45), 4))
        dig[k] = o
    for k, (a, b) in readout.items():
        I.keyvis(dig[k], [(0, False), (a, True)] + ([(b, False)] if b else []))
    return root


def nugget():
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=0.5)
    o = bpy.context.active_object
    o.scale = (1.15, 0.95, 0.62)
    tx = bpy.data.textures.new("nug", "CLOUDS")
    tx.noise_scale = 0.45
    md = o.modifiers.new("d", "DISPLACE")
    md.texture, md.strength = tx, 0.3
    o.data.materials.append(F.mat("nug", P.GOLD, 0.22, 1.0))
    bpy.ops.object.shade_smooth()
    return o


def shot9(f0, f1):
    """200 phones laid out in rows; they fly together and only a small gold nugget (6 g) is left on the scale."""
    P.table()
    I.city_world()
    backdrop(26)
    rnd = random.Random(7)
    t0 = f0 + 48   # 'to get 6 grams': they start flying
    land = Vector((0, 0.35, 1.2))
    cols, rows = 10, 20
    order = sorted([(i, j) for i in range(cols) for j in range(rows)], key=lambda q: rnd.random())
    for n, (i, j) in enumerate(order):
        p = Vector(((i - 4.5) * 1.1, (j - 9.5) * 1.5 + 2.6, 0.12))
        o = phone(rnd.randrange(99), p, (0, 0, rnd.gauss(0, 0.07)), 0.92)
        ta = t0 + int(n / 200 * 26)
        F.key(o, ta, location=p, rotation_euler=o.rotation_euler, scale=(0.92,) * 3)
        a0 = rnd.random() * 6.28
        for k in range(1, 7):
            u = k / 6
            ang = a0 + u * 5
            q = p.lerp(land + Vector((0, 0, 1.5)), u) + Vector((math.cos(ang), math.sin(ang), 0)) * 2.2 * math.sin(math.pi * u) + Vector((0, 0, 4.5 * math.sin(math.pi * u)))
            z = 0.92 * (1 - 0.93 * u ** 2)
            F.key(o, ta + k * 3, location=q, rotation_euler=(u * 5, u * 4, u * 3), scale=(z, z, z))
        I.keyvis(o, [(f0 - 1, True), (ta + 19, False)])
    ends = [t0 + 18 + k * 5 for k in range(7)]
    sc_ = scale_prop({k: (ends[k] if k else f0, ends[k + 1] if k < 6 else None) for k in range(7)})
    sc_.location = (0, 0, 0)
    for f, z in ((f0, -3.0), (t0 - 12, -3.0), (t0 - 2, 0.0)):
        F.key(sc_, f, scale=((0.001,) * 3 if z < 0 else (1, 1, 1)))
    ng = nugget()
    for f, k in ((t0 + 12, 0.001), (ends[6], 1.0), (ends[6] + 5, 1.12), (ends[6] + 9, 1.0)):
        F.key(ng, f, scale=(1.15 * k, 0.95 * k, 0.62 * k), location=land + Vector((0, 0, -0.33 + 0.3 * k)))
    F.key(ng, f1, rotation_euler=(0, 0, 0.8))
    F.key(ng, f0, rotation_euler=(0, 0, 0))
    I.keyvis(ng, [(f0 - 1, False), (t0 + 13, True)])
    cam, cd, aim = F.camera(lens=34)
    c1 = Vector((0.6, -8.2, 4.6))
    for f, c, a in ((f0, (0, -8, 27), (0, 1.8, 0)), (t0 - 4, (0, -11, 23), (0, 1.8, 0)), (t0 + 34, (0.4, -9.6, 5.6), (0, 0, 1.3)), (f1, c1, (0, 0, 1.15))):
        F.key(cam, f, location=c)
        F.key(aim, f, location=a)
    for i in range(3):
        sparkle(land + Vector(((-.35, .4, .05)[i], -0.5, (.35, .2, .5)[i])), ends[6] - 2 + i * 7, 0.7, c1)
    I.dof(cd, aim, 2.0)
    small_lights((0, 0, 1.0), 2.8)


def half_medal(r, side, core, skin):
    """Half of a medal cut down the middle (side -1/+1): silver body, thin gold skin; cut face at x=0 looks inward."""
    root = P.empty("half")
    N, t = 64, r * 0.117
    a = [(-math.pi / 2 + math.pi * k / N) for k in range(N + 1)]
    ring = [(side * r * math.cos(x), r * math.sin(x)) for x in a]
    vs = [(x, y_, z) for y_ in (-t, t) for x, z in ring]
    n = N + 1
    fs = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(k, k + 1, n + k + 1, n + k) for k in range(N)]
    me = bpy.data.meshes.new("half")
    vs = [(x if abs(x) > 1e-4 else -side * 0.006, y_, z) for x, y_, z in vs]
    me.from_pydata(vs, [], fs + [(0, n - 1, 2 * n - 1, n)])
    me.materials.append(skin)
    me.materials.append(core)
    me.polygons[len(me.polygons) - 1].material_index = 1
    o = bpy.data.objects.new("half", me)
    bpy.context.scene.collection.objects.link(o)
    o.parent = root
    g = 0.035 * r  # visible gold skin round the silver cut face
    for loc, size in (((-side * 0.012, -t + g / 2, 0), (0.012, g, 2 * r)), ((-side * 0.012, t - g / 2, 0), (0.012, g, 2 * r)),
                      ((-side * 0.012, 0, r - g / 2), (0.012, 2 * t, g)), ((-side * 0.012, 0, -r + g / 2), (0.012, 2 * t, g))):
        box("gs", loc, size, skin, 0, root)
    return root


def shot10(f0, f1):
    """The nugget becomes the medal's thin gold skin; then the medal is cut in half - silver inside."""
    I.city_world()
    red = I.paint_mat("drape", (0.55, 0.02, 0.06), 0.9)
    for i in range(46):  # heavy stage curtain in folds
        c_ = F.cyl("fold", (-20.7 + i * 0.92, 10 + 0.25 * (i % 2), 4), 0.62, 50, red, verts=24)
    ped = F.mat("marble", (0.93, 0.92, 0.9), 0.25)
    F.cyl("ped", (0, 0, -3.35), 2.3, 1.2, ped, verts=96)
    F.cyl("ped2", (0, 0, -4.6), 2.8, 1.4, ped, verts=96)
    r = 1.9
    c = Vector((0, 0, 0))
    cut = f0 + 62   # 'And inside'
    silver = F.mat("silvercore", (0.86, 0.88, 0.93), 0.24, 1.0)
    b = silver.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = (0.7, 0.8, 1.0, 1)
    b.inputs["Emission Strength"].default_value = 0.12
    whole = P.medal(r, ribbon=False)
    whole.location, whole.scale = c, (1, 1.6, 1)
    skin = bpy.data.materials.get(next(m.name for m in bpy.data.materials if m.name.startswith("medal1")))
    F.key(whole, f0, rotation_euler=(0, 0, math.radians(-200)))
    F.key(whole, f0 + 40, rotation_euler=(0, 0, math.radians(12)))
    F.key(whole, cut, rotation_euler=(0, 0, 0))
    I.keyvis(whole, [(f0 - 1, True), (cut + 3, False)])
    # the halves carry the same relief: a second medal split by a boolean would be heavy, so clip its parts by side
    for sg in (-1, 1):
        h = half_medal(r * 0.96, sg, silver, skin)
        rel = P.medal(r, ribbon=False)
        for o in list(rel.children_recursive):
            md = o.modifiers.new("bis", "BOOLEAN")
            bx = box("cutter", (sg * 5, 0, 0), (10, 10, 10), silver)
            bx.hide_render = True
            bx.hide_viewport = False
            bx.display_type = "WIRE"
            bx.parent = rel
            md.object, md.operation = bx, "INTERSECT"
        rel.parent = h
        rel.scale = (1, 1.6, 1)
        F.key(h, cut + 2, location=c, rotation_euler=(0, 0, 0))
        F.key(h, cut + 16, location=c + Vector((sg * 0.75, 0, 0)), rotation_euler=(0, 0, sg * math.radians(46)))
        F.key(h, f1, location=c + Vector((sg * 0.85, 0, 0)), rotation_euler=(0, 0, sg * math.radians(52)))
        I.keyvis(h, [(f0 - 1, False), (cut + 3, True)])
    for o in bpy.data.objects:
        if o.name.startswith("cutter"):
            o.animation_data_clear()
            o.hide_render = True
    # the cut: a white-hot line sweeps down
    ln = box("laser", (0, -0.6, 0), (0.05, 0.05, 1.2), I.emit_mat("laserm", (0.6, 0.9, 1.0), 30))
    F.key(ln, cut - 10, location=(0, -0.6, 3.4))
    F.key(ln, cut + 2, location=(0, -0.6, -3.0))
    linear(ln)
    I.keyvis(ln, [(f0 - 1, False), (cut - 10, True), (cut + 3, False)])
    cam, cd, aim = F.camera(lens=50)
    c1 = Vector((0, -13.5, 1.0))
    F.key(cam, f0, location=(-2.5, -14.5, 0.8))
    F.key(cam, cut, location=(0, -12.8, 0.6))
    F.key(cam, f1, location=c1)
    aim.location = (0, 0, -0.2)
    for i in range(4):
        sparkle(c + Vector(((-1.1, 1.2, -.4, .9)[i], -0.5, (1.1, .5, -1.0, 1.3)[i])), f0 + 6 + i * 13, 1.0, c1)
    for i in range(3):
        sparkle(Vector(((-.9, .95, -.8)[i], -0.8, (.9, -.5, -1.0)[i])), cut + 18 + i * 9, 0.55, c1)
    small_lights((0, 0, 0), 3.0)


def shot11(f0, f1):
    """Podium: three athletes with their medals, arms up, confetti, a stadium full of people."""
    who = [("aya", 0, 6.2, 0), ("leo2", -7.2, 4.2, 14), ("mia", 7.2, 3.0, -14)]
    ex = {"leo2": BIG, "aya": BIG, "mia": BIG}
    for n, *_ in who:
        I.person_blend(n, ex.get(n, SMILE))
    I.city_world()
    wh = I.paint_mat("podium", (0.95, 0.95, 0.97), 0.25)
    gd, sl, br = F.mat("pg", (1.0, 0.62, 0.1), 0.25, 1), F.mat("ps", (0.8, 0.82, 0.86), 0.25, 1), F.mat("pb", (0.75, 0.33, 0.12), 0.3, 1)
    grass = F.mat("track", (0.75, 0.16, 0.07), 0.9)
    box("ground", (0, 40, -0.5), (300, 260, 1), grass)
    for i in range(-8, 9):
        box("lane", (i * 9, 40, 0.02), (0.4, 260, 0.05), F.mat("lanew", (0.95, 0.95, 0.95), 0.8))
    box("field", (0, 80, 0.05), (300, 60, 0.1), F.mat("grass", (0.08, 0.45, 0.07), 0.95))
    # stands with a cheering crowd: instanced coloured people blobs that bounce
    rnd = random.Random(1)
    con = F.mat("stand", (0.2, 0.24, 0.34), 0.8)
    cols = [F.mat("cr%d" % i, c, 0.8) for i, c in enumerate(((0.9, 0.1, 0.1), (0.05, 0.3, 0.9), (0.98, 0.75, 0.05), (0.95, 0.95, 0.95), (0.05, 0.6, 0.3), (0.95, 0.4, 0.6)))]
    skn = F.mat("crs", (0.8, 0.5, 0.35), 0.7)
    protos = []
    for m in cols:
        g = P.empty("fan")
        box("b", (0, 0, 2.6), (2.4, 1.4, 3.6), m, 0.6, g)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.95, location=(0, 0, 5.4))
        o = bpy.context.active_object
        o.data.materials.append(skn)
        o.parent = g
        for s in (-1, 1):
            a = box("a", (s * 1.7, 0, 5.2), (0.55, 0.55, 3.2), m, 0.2, g)
            a.rotation_euler = (0, s * 0.35, 0)
        protos.append(bake(g))
    for r in range(11):
        box("step", (0, 122 + r * 6, r * 5 + 2.5), (300, 6, r * 10 + 5), con)
        for i in range(46):
            if rnd.random() < 0.9:
                o = bpy.data.objects.new("fan", rnd.choice(protos))
                bpy.context.scene.collection.objects.link(o)
                x, z, ph_ = (i - 23) * 4.1 + rnd.random(), r * 10 + 7.5 - r * 2.5 + r * 0 , rnd.random() * 6
                z = r * 5 + 2.5 + (r * 10 + 5) / 2
                for f in range(f0, f1 + 5, 5):
                    F.key(o, f, location=(x, 121 + r * 6, z + 0.9 * abs(math.sin(f * 0.28 + ph_))))
    font_c = {}
    for (n, x, z, yw), num, m in zip(who, ("1", "2", "3"), (gd, sl, br)):
        box("pod", (x, 0.5, z / 2), (7.1, 7, z), wh, 0.12)
        box("podt", (x, 0.5, z + 0.02), (7.2, 7.1, 0.25), m, 0.05)
        c = bpy.data.curves.new("n", "FONT")
        c.body, c.size, c.align_x, c.align_y, c.extrude = num, 3.0, "CENTER", "CENTER", 0.08
        o = bpy.data.objects.new("num", c)
        bpy.context.scene.collection.objects.link(o)
        o.location, o.rotation_euler = (x, -3.05, z * 0.5), (math.pi / 2, 0, 0)
        c.materials.append(m)
    sc = bpy.context.scene
    T.light_view(True)
    rigs = []
    for i, (n, x, z, yw) in enumerate(who):
        arm, h = I.place_person(n, (x, 0.3), math.radians(yw), ex.get(n, SMILE))
        zb = arm.location.z + z + 0.15
        rigs.append((arm, h, z + 0.15, zb, i))
    for arm, h, z, zb, i in rigs:
        for f in range(f0, f1 + 2, 2):
            k = (f - f0) / 30.0
            hop = max(0.0, math.sin(k * 6.0 + i * 1.4)) * 0.45 * (1 if i == 0 else 0.6)
            F.key(arm, f, location=(arm.location.x, arm.location.y, zb + hop))
        for f in range(f0, f1 + 2, 2):
            sc.frame_set(f)
            k = (f - f0) / 30.0

            def pose(a, f=f, k=k, h=h, i=i):
                zz = a.location.z - zb + z
                I.alive(a, f, 1.0, i * 2.0)
                I.talk(a, f, 1.1, i)
                F.turn(a, "head", "X", -6 + 4 * math.sin(k * 5 + i))
                w = math.sin(k * 8 + i * 2)
                for sd, sx in (("R", -1), ("L", 1)):
                    if i == 0 or sd == ("R" if i == 1 else "L"):  # winner both arms up, the others wave the outer... inner arm
                        sol = G.natural(a, sd, "wave", (sx * 2.9, -0.9, h * 1.07), (sx * 0.15, -0.1, 1), (0, -1, 0.1))
                        G.put(a, sd, sol, (sx * 0.3 * w, 0, h * 0.012 * w))
                        G.relaxed(a, sd, 0.25)
                    else:
                        T.hang(a, sd, f / 9.0)
            F.key_pose(arm, f, pose)
    T.light_view(False)
    for (arm, h, z, zb, i), col in zip(rigs, (P.GOLD, P.SILVER, (0.8, 0.36, 0.14))):
        md = P.medal(0.55, col, ribbon=False)
        blue = F.mat("ribb", (0.02, 0.13, 0.7), 0.7)
        md.scale = (1.25,) * 3
        sc.frame_set(f0)
        base = Vector((arm.location.x, arm.location.y, arm.location.z - zb + z + h * 0.70))
        fwd = T.loc(arm, (0, -1, 0)).normalized()
        md.location = (0, 0, -99)
        bpy.context.view_layer.update()
        ds = []
        for dz in (0, -0.5, 0.6):  # medals lie on the chest: distance measured by a ray
            hit, q, *_ = sc.ray_cast(bpy.context.evaluated_depsgraph_get(), base + Vector((0, 0, dz)) + fwd * 4, -fwd)
            if hit:
                ds.append((q - base).dot(fwd))
        depth = max(ds, default=1.3)
        print("chest depth", arm.name, ds)
        for f in range(f0, f1 + 2, 2):
            sc.frame_set(f)
            ch = arm.matrix_world @ arm.pose.bones["spine01"].head
            fwd = T.loc(arm, (0, -1, 0))
            q = Vector((arm.location.x, arm.location.y, arm.location.z - zb + z + h * 0.70)) + fwd * (depth + 0.16)
            F.key(md, f, location=q, rotation_euler=(-0.08, 0.1 * math.sin(f * 0.3 + i), arm.rotation_euler[2]))
        for sg in (-1, 1):  # ribbon runs up over the chest to the neck
            a, b_ = Vector((sg * 0.05, 0.0, 0.62)), Vector((sg * 0.6, 0.35, h * 0.095))
            o = box("nr", (a + b_) / 2, (0.32, 0.03, (b_ - a).length), blue, 0, md)
            o.rotation_mode = "QUATERNION"
            o.rotation_quaternion = (b_ - a).to_track_quat("Z", "Y")
    # confetti
    cm = [F.mat("cf%d" % i, c, 0.5) for i, c in enumerate(((1, .75, .05), (.95, .1, .2), (.1, .5, 1), (.1, .8, .35), (1, 1, 1), (1, .4, .7)))]
    for i in range(330):
        o = box("cf", (0, 0, 0), (0.32, 0.02, 0.2), cm[i % 6]) if i < 6 else None
        if o is None:
            o = bpy.data.objects.new("cf", bpy.data.objects["cf"].data if i % 6 == 0 else _cf[i % 6])
            bpy.context.scene.collection.objects.link(o)
        else:
            _cf[i] = o.data
        p = Vector((rnd.uniform(-15, 15), rnd.uniform(-11, 12), rnd.uniform(8, 46)))
        r_ = Vector([rnd.random() * 6 for _ in range(3)])
        F.key(o, f0, location=p, rotation_euler=r_)
        F.key(o, f1, location=p + Vector((rnd.uniform(-3, 3), 0, -rnd.uniform(14, 22))), rotation_euler=r_ + Vector([rnd.uniform(10, 26) for _ in range(3)]))
        linear(o)
    cam, cd, aim = F.camera(lens=30)
    F.key(cam, f0, location=(-7, -25, 13))
    F.key(cam, f1, location=(4, -33, 17.5))
    F.key(aim, f0, location=(0, 0, 17.5))
    F.key(aim, f1, location=(0, 0, 14.5))
    I.dof(cd, aim, 1.6)
    I.lights((0, 0, 17), 0.6)


_cf = {}


def shot12(f0, f1):
    """Kai pulls open a drawer at home, takes out an old phone, realises and grins at us."""
    I.person_blend("kai", HAPPY)
    # room
    box("floor", (0, 0, -0.25), (80, 70, 0.5), F.mat("rfloor", (0.42, 0.22, 0.1), 0.45))
    for i in range(14):
        box("plank", (0, -30 + i * 4.6, 0.01), (80, 0.07, 0.03), F.mat("gap", (0.14, 0.07, 0.03), 0.8))
    wall = I.paint_mat("rwall", (0.1, 0.5, 0.62), 0.85)
    box("wb", (0, 16, 24), (80, 0.5, 50), wall)
    for i in range(24):
        box("ws", (-36 + i * 3.2, 15.72, 24), (0.7, 0.05, 50), F.mat("wstripe", (0.16, 0.58, 0.7), 0.85))
    box("skirt", (0, 15.6, 0.7), (80, 0.3, 1.4), F.mat("skirt", (0.95, 0.95, 0.93), 0.5), 0.05)
    box("win", (9, 15.6, 15), (11, 0.2, 13), I.emit_mat("wsky", (0.42, 0.7, 1.0), 1.7))
    fr = F.mat("rframe", (0.96, 0.96, 0.94), 0.4)
    for x, z, w, hh in ((9, 21.7, 12.4, .8), (9, 8.3, 12.4, .8), (3.2, 15, .8, 14), (14.8, 15, .8, 14), (9, 15, .4, 13), (9, 15, 12, .4)):
        box("wf", (x, 15.4, z), (w, 0.5, hh), fr, 0.05)
    for x, c in ((2.0, 0), (16.0, 1)):
        for i in range(5):
            F.cyl("curt", (x + (i - 2) * 0.55, 14.9, 14.5), 0.42, 17, F.mat("curt", (0.98, 0.55, 0.08), 0.9), verts=16)
    for i, (x, z, c) in enumerate(((-8.5, 17.5, (0.95, 0.25, 0.15)), (-3.6, 18.6, (0.98, 0.8, 0.1)), (-4.0, 13.4, (0.45, 0.2, 0.75)))):
        box("post", (x, 15.65, z), (4.2, 0.1, 4.6), F.mat("pst", c, 0.6), 0.03)
        box("posti", (x, 15.58, z), (2.4, 0.06, 2.6), F.mat("psti", (0.97, 0.96, 0.9), 0.6), 0.6)
    # dresser: drawers open toward +x (Kai's side)
    wood = I.paint_mat("dress", (0.92, 0.9, 0.84), 0.45)
    top = F.mat("dtop", (0.5, 0.27, 0.1), 0.4)
    dx, dy, zt = -5.6, 0.0, 10.6
    for sg in (-1, 1):
        box("ds", (dx, dy + sg * 4.4, zt / 2), (5.0, 0.35, zt), wood, 0.05)
    box("db", (dx - 2.4, dy, zt / 2), (0.3, 8.8, zt), wood)
    box("dt", (dx, dy, zt + 0.15), (5.4, 9.6, 0.4), top, 0.1)
    for i, z in enumerate((1.7, 4.9)):
        box("dfr", (dx + 2.5, dy, z + 0.2), (0.35, 8.4, 3.0), wood, 0.08)
        F.cyl("kn", (dx + 2.85, dy, z + 0.3), 0.3, 0.35, F.mat("knob", (1, .65, .2), 0.25, 1), (0, math.pi / 2, 0), verts=24)
    dw = P.empty("drawer")
    zb = 7.9
    box("f", (2.5, 0, 0.75), (0.35, 8.4, 2.3), wood, 0.08, dw)
    F.cyl("kn", (2.85, 0, 0.8), 0.3, 0.35, F.mat("knob", (1, .65, .2), 0.25, 1), (0, math.pi / 2, 0), dw, 24)
    box("bt", (0.2, 0, -0.3), (4.6, 8.0, 0.15), top, 0, dw)
    for sg in (-1, 1):
        box("s", (0.2, sg * 4.0, 0.5), (4.6, 0.18, 1.6), top, 0, dw)
    rnd = random.Random(3)
    for i in range(9):  # drawer junk: other phones, cables, batteries
        o = phone(i, (rnd.uniform(-0.6, 1.9), -3.2 + i * 0.8, 0.0 + 0.12 * (i % 2)), (0, 0, rnd.random() * 6))
        o.parent = dw
    op = f0 + 14
    for f, x in ((f0, dx + 1.2), (f0 + 2, dx + 1.25), (op, dx + 2.8)):
        F.key(dw, f, location=(x, dy, zb))
    F.cyl("lampb", (dx, 3.0, zt + 0.5), 0.9, 0.4, F.mat("knob", (1, .65, .2), 0.25, 1), verts=32)
    F.cyl("lampp", (dx, 3.0, zt + 2.0), 0.13, 3.0, F.mat("knob", (1, .65, .2), 0.25, 1), verts=12)
    bpy.ops.mesh.primitive_cone_add(vertices=40, radius1=1.7, radius2=1.0, depth=2.2, location=(dx, 3.0, zt + 4.2))
    bpy.context.active_object.data.materials.append(I.emit_mat("shade", (1.0, 0.72, 0.35), 1.8))
    for i, c in enumerate(((0.9, 0.2, 0.15), (0.1, 0.4, 0.85), (0.98, 0.75, 0.1), (0.1, 0.55, 0.3))):
        box("bk", (dx, -1.2 - i * 0.62, zt + 1.6), (2.0, 0.55, 2.5), F.mat("bkm", c, 0.6), 0.05)
    kx, ky = 1.9, 0.6
    arm, h = I.place_person("kai", (kx, ky), math.radians(-62), HAPPY)
    g0, g1, up = f0 + 18, f0 + 30, f0 + 50
    ph = phone(0)
    held = HeldM(ph, arm, "R")
    sc = bpy.context.scene
    F.key(arm, up - 12, rotation_euler=(0, 0, math.radians(-62)))
    F.key(arm, up + 6, rotation_euler=(0, 0, math.radians(-26)))
    T.light_view(True)
    for f in range(f0, f1 + 2, 2):
        sc.frame_set(f)
        k = (f - f0) / 30.0
        u = ease((f - g1) / (up - g1))
        down = 1 - u
        lk = ease((f - up - 6) / 20.0)  # from the phone to us

        def pose(a, f=f, k=k, u=u, down=down, lk=lk):
            I.alive(a, f, 0.8, 5.0)
            F.turn(a, "spine03", "X", 24 * down)
            F.turn(a, "neck01", "X", 12 * down)
            F.turn(a, "head", "X", 14 * down + 8 * u * (1 - lk) + 3 * math.sin(k * 5) * lk)
            F.turn(a, "head", "Z", -10 * u * (1 - lk) + 22 * lk)
            I.talk(a, f, 0.7 * u)
            # left hand hooks over the drawer front, pulls it out, then sinks to the side
            edge = Vector((dx + 1.2 + 1.6 * ease((f - f0 - 2) / 12.0) + 2.5, dy - 1.9, zb + 2.0)) + Vector((1.05, 0, 0.95))
            pull = G.natural(a, "L", "pull", G.local(a, edge), (0, -0.95, -0.3), (0, -0.3, -0.95), slack=0.5)
            pull.setdefault("d", pull["W"] - G.local(a, edge))
            rest = G.natural(a, "L", "rest", (2.4, -0.45, h * 0.47), (-0.05, -0.25, -1), (-1, 0.3, 0), slack=0.5)
            dn = ease((f - up + 16) / 24.0)
            here = G.local(a, edge) if f < up - 12 else pull["last"]   # stays where it was in the body frame
            pull["last"] = here
            G.put(a, "L", G.mix(dict(pull, W=here + pull["d"]), rest, dn))
            G.relaxed(a, "L", 0.8)
            grab = Vector((dx + 4.3, dy + 1.0, zb + 1.5))
            low = G.natural(a, "R", "grab", G.local(a, grab), (0.1, -0.85, -0.55), (0.15, -0.55, -0.85), slack=0.7)
            look = G.natural(a, "R", "look", (-1.5, -3.1, h * 0.68), *G.phone_f("R", (0.2, -0.45, 0.9), (0.35, 0.45, 0.6)))
            show = G.natural(a, "R", "show", (-1.8, -3.0, h * 0.73), *G.phone_f("R", (0.08, -0.1, 1), (0.25, -1, 0.05)))
            sol = G.mix(G.mix(low, look, u), show, lk)
            lift = 1 - ease((f - f0 - 8) / 14.0)
            phone_in(a, "R", f, held, sol, (0, 0.8 * lift, 2.2 * lift + 0.008 * h * math.sin(k * 5) * u))
        F.key_pose(arm, f, pose)
    held.finish(f0, f1)
    I.keyvis(ph, [(f0 - 1, False), (g0 + 4, True)])
    I.dust((0, -3, 13), (16, 14, 12), 40, f0, f1, 8)
    I.city_world()
    cam, cd, aim = F.camera(lens=32)
    c1 = Vector((1.4, -13.0, h * 0.84))
    F.key(cam, f0, location=(1.6, -17.5, 16.5))
    F.key(cam, g1, location=(1.4, -16.0, 15.5))
    F.key(cam, f1, location=c1)
    F.key(aim, f0, location=(-0.6, 0, 10.0))
    F.key(aim, g1, location=(-0.4, 0, 10.4))
    F.key(aim, f1, location=(0.4, 0, h * 0.80))
    I.dof(cd, aim, 1.2)
    I.lights((0.5, 0, h * 0.7), 0.4)


def main():
    argv_shot = SHOT
    F.render_setup(samples=int(os.environ.get("SAMPLES", "24")))
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    sc.render.resolution_percentage = int(os.environ.get("PCT", "100"))
    cy = sc.cycles
    cy.transparent_max_bounces = 32
    cy.use_adaptive_sampling, cy.adaptive_threshold = True, 0.04
    cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transmission_bounces, cy.volume_bounces = 4, 2, 3, 2, 0
    cy.caustics_reflective = cy.caustics_refractive = False
    cy.denoiser = "OPENIMAGEDENOISE"
    cy.blur_glossy, cy.sample_clamp_indirect = 1.0, 8.0
    sc.render.use_persistent_data = True
    for o in list(bpy.data.objects):
        if o.name in ("Cube", "Light", "Camera"):
            bpy.data.objects.remove(o)
    f0, f1 = RANGES[argv_shot]
    globals()["shot%d" % argv_shot](f0, f1)
    sc.frame_start, sc.frame_end = f0, f1
    if FR == "all":
        frames = range(f0, f1 + 1)
    elif FR == "mid":
        frames = [(f0 + f1) // 2]
    else:  # offsets inside the shot: 0,20,end
        frames = [f1 if x == "end" else f0 + int(x) for x in FR.split(",")]
    I.render(os.path.join(OUT, "shot%d" % argv_shot), frames)


if __name__ == "__main__":
    main()
