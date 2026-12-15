"""TopVerse story - 60 fps animation test with the approved hero (hero3).
Reference rules (measured frame by frame): the camera never stops, every move eases in/out, cuts every ~1.5-2 s,
one whip move, animation on every frame. Hero: walk-in -> stop -> look up at the frozen rain -> blink / eyes widen ->
reach for a hanging drop -> sharp turn -> wide crane up.
usage: python3 demo.py <out_dir> <first_frame> <last_frame> [scale]   or   <out_dir> <f,f,f> - [scale]       (frames already on disk are skipped)
"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy, bmesh
from mathutils import Vector, Euler
import hero3 as H
from hero3 import R

FPS = 60
DUR = 11.0
SHOTS = [0.0, 2.2, 4.0, 5.5, 7.6, 9.2, DUR]  # cut times


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(u):
    u = clamp(u)
    return u * u * (3 - 2 * u)


def eout(u):
    u = clamp(u)
    return 1 - (1 - u) ** 3


def back(u, s=1.8):  # ease out with overshoot
    u = clamp(u) - 1
    return u * u * ((s + 1) * u + s) + 1


def span(t, a, b):
    return clamp((t - a) / (b - a))


def lerp(a, b, u):
    if isinstance(a, (int, float)):
        return a + (b - a) * u
    return Vector(a).lerp(Vector(b), u)


# ---------------------------------------------------------------- hero motion
WALK_T = 1.05           # seconds per full cycle (two steps)
LEG = 0.93
SWING = 24.0
X0, Y0 = 0.3, 6.0
STOP_A, STOP_B = 2.2, 2.95   # decelerate to a stop


def walk_amp(t):
    return 1.0 - ease(span(t, STOP_A, STOP_B))


def speed_full():
    return 2 * LEG * math.sin(math.radians(SWING)) / (WALK_T / 2) * 0.82


def hero_y(t):
    # integral of speed * amp (numerically, fine-grained)
    n = max(1, int(t * 240))
    dt = t / n
    return Y0 - sum(speed_full() * walk_amp((i + 0.5) * dt) for i in range(n)) * dt


def phase(t):
    # phase advances with the walk amplitude so the stride slows down naturally
    n = max(1, int(t * 240))
    dt = t / n
    return sum((0.35 + 0.65 * walk_amp((i + 0.5) * dt)) for i in range(n)) * dt * 2 * math.pi / WALK_T


def pose_at(t):
    d = H.relaxed(34, -38)
    a = walk_amp(t)
    p = phase(t)
    s, c = math.sin(p), math.cos(p)
    sw = SWING * a
    # legs (x+ swings the leg back; knee flexion is x+)
    d["upperleg01__L"] = (-sw * s, 0, d["upperleg01__L"][2])
    d["upperleg01__R"] = (sw * s, 0, d["upperleg01__R"][2])
    d["lowerleg01__L"] = (a * (6 + 38 * max(0.0, c)), 0, 0)
    d["lowerleg01__R"] = (a * (6 + 38 * max(0.0, -c)), 0, 0)
    d["foot__L"] = (a * (-10 * max(0.0, -s)), 0, 0)
    d["foot__R"] = (a * (-10 * max(0.0, s)), 0, 0)
    # arms counter-swing (x+ brings the arm forward)
    ua = d["upperarm01__L"]
    d["upperarm01__L"] = (ua[0] - 16 * a * s, ua[1], ua[2])
    ua = d["upperarm01__R"]
    d["upperarm01__R"] = (ua[0] + 16 * a * s, ua[1], ua[2])
    for side, sg in (("L", -1), ("R", 1)):
        la = d[f"lowerarm01__{side}"]
        d[f"lowerarm01__{side}"] = (la[0] - 8 * a * abs(s), la[1], la[2])
    # torso: twist with the stride, breathing always
    br = math.sin(2 * math.pi * t / 3.4)
    d["spine03"] = (1.2 * br + 3 * a, 5 * a * s, 0)
    d["spine01"] = (0.8 * br, 0, 0)
    head = [0.0, -3 * a * s, 0.0]
    # stop: weight settles forward then back (follow-through)
    settle = math.sin(math.pi * span(t, 2.75, 3.35)) * (1 - span(t, 3.35, 3.6))
    d["spine03"] = (d["spine03"][0] + 4 * settle, d["spine03"][1], 0)
    # look up at the frozen rain (head x- = up), with overshoot, then hold with a tiny drift
    up = back(span(t, 3.05, 3.55)) * (1 - ease(span(t, 7.4, 7.9)))
    head[0] -= 20 * up
    d["spine01"] = (d["spine01"][0] - 5 * up, 0, 0)
    # close-up: slight curious tilt
    head[2] += 6 * ease(span(t, 4.3, 5.0)) * (1 - ease(span(t, 7.4, 7.8)))
    # reach for the drop with the right hand
    r = ease(span(t, 5.75, 6.7)) * (1 - ease(span(t, 6.95, 7.5)))
    ua = d["upperarm01__R"]
    d["upperarm01__R"] = (lerp(ua[0], 72, r), 0, lerp(ua[2], 18, r))
    la = d["lowerarm01__R"]
    d["lowerarm01__R"] = (lerp(la[0], 18, r), 0, lerp(la[2], 4, r))
    d["wrist__R"] = (lerp(0, -12, r), 0, d["wrist__R"][2])
    for i in (2, 3, 4, 5):
        for j, k in ((1, 0.25), (2, 0.25), (3, 1.0)):
            key = f"finger{i}-{j}__R"
            v = d[key]
            d[key] = (lerp(v[0], v[0] * k, r), 0, 0)
    head[0] += 10 * r  # looks at the hand
    # sharp turn toward a sound (yaw) with overshoot
    turn = back(span(t, 7.85, 8.25), 2.2)
    head[1] -= 38 * turn
    d["spine03"] = (d["spine03"][0], d["spine03"][1] + 10 * turn, 0)
    d["head"] = tuple(head)
    d["neck02"] = (head[0] * 0.3, head[1] * 0.3, head[2] * 0.3)
    return d


def face_at(t):
    blink = 0.0
    for tb in (1.4, 4.25, 6.95, 8.6):
        u = (t - tb) / 0.16
        if 0 <= u <= 1:
            blink = round(math.sin(math.pi * u) * 4) / 4
    eyes, brows, mouth = "calm", "calm", 0.0
    if 4.7 <= t < 7.7:
        eyes, brows = "open", "up"
    if 7.95 <= t < 9.2:
        eyes, brows, mouth = "wide", "up", 0.25
    look = (0.0, -0.4) if 3.2 <= t < 4.6 else (0.0, 0.0)
    return dict(eyes=eyes, brows=brows, mouth=mouth, blink=blink, look=look)


def hero_root(t):
    y = hero_y(t)
    a = walk_amp(t)
    p = phase(t)
    drop = LEG * (1 - math.cos(math.radians(SWING * a * abs(math.sin(p)))))
    yaw = -12 * back(span(t, 7.9, 8.35), 1.5)  # body follows the head turn a little
    return Vector((X0, y, -drop)), yaw


# ---------------------------------------------------------------- camera (never still)
def cam_at(t, hp, chest, face):
    k = next(i for i in range(len(SHOTS) - 1) if SHOTS[i] <= t < SHOTS[i + 1] or i == len(SHOTS) - 2)
    u = span(t, SHOTS[k], SHOTS[k + 1])
    if k == 0:   # low front tracking, slow push in
        pos = Vector((hp.x - 0.9, hp.y - lerp(3.6, 2.6, ease(u)), 0.75))
        return pos, chest + Vector((0, 0, 0.1)), 32
    if k == 1:   # 3/4 from the right, orbiting while he stops and looks up
        ang = math.radians(lerp(-35, -15, ease(u)))
        dist = lerp(2.3, 1.8, ease(u))
        pos = chest + Vector((math.sin(-ang) * dist, -math.cos(ang) * dist, lerp(-0.25, -0.45, ease(u))))
        return pos, chest + Vector((0, 0, lerp(0.1, 0.25, ease(u)))), 35
    if k == 2:   # close-up face, slow push
        pos = face + Vector((lerp(0.12, 0.05, ease(u)), -lerp(0.95, 0.72, ease(u)), -0.08))
        return pos, face + Vector((0, 0, -0.03)), 50
    if k == 3:   # side profile medium on the reach, dolly along
        pos = chest + Vector((lerp(1.55, 1.35, ease(u)), lerp(-0.85, -0.55, ease(u)), 0.2))
        return pos, chest + Vector((-0.05, -0.3, 0.25)), 32
    if k == 4:   # low angle, fast whip pan that lands on him
        w = eout(span(t, 7.6, 7.95))
        pos = chest + Vector((-0.8, -1.5, -0.5))
        tgt = lerp(chest + Vector((1.4, 0.6, 0.7)), face + Vector((0, 0, -0.18)), w)
        pos.x += 0.08 * ease(u)
        return pos, tgt, 28
    # wide crane up: tiny hero on the frozen street
    pos = Vector((hp.x + lerp(2.2, 2.6, ease(u)), hp.y - lerp(3.0, 3.6, ease(u)), lerp(2.0, 5.0, ease(u))))
    return pos, Vector((hp.x, hp.y + 0.6, 0.8)), 24


# ---------------------------------------------------------------- scene
def cull_near_camera(rain, radius=1.1):
    """geometry nodes: drop the raindrop geometry within `radius` of the camera (no giant streaks across the lens)"""
    ng = bpy.data.node_groups.new("cull_cam", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N = ng.nodes
    gi, go = N.new("NodeGroupInput"), N.new("NodeGroupOutput")
    oi = N.new("GeometryNodeObjectInfo")
    oi.transform_space = "ORIGINAL"
    oi.name = "camobj"
    pos = N.new("GeometryNodeInputPosition")
    dist = N.new("ShaderNodeVectorMath")
    dist.operation = "DISTANCE"
    cmp_ = N.new("FunctionNodeCompare")
    cmp_.data_type = "FLOAT"
    cmp_.operation = "LESS_THAN"
    cmp_.inputs[1].default_value = radius
    dele = N.new("GeometryNodeDeleteGeometry")
    dele.domain = "POINT"
    L = ng.links
    L.new(pos.outputs[0], dist.inputs[0])
    L.new(oi.outputs["Location"], dist.inputs[1])
    L.new(dist.outputs["Value"], cmp_.inputs[0])
    L.new(gi.outputs[0], dele.inputs["Geometry"])
    L.new(cmp_.outputs[0], dele.inputs["Selection"])
    L.new(dele.outputs[0], go.inputs[0])
    mod = rain.modifiers.new("cull", "NODES")
    mod.node_group = ng
    return oi


def build(scale):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    H.setup(scale)
    sc = bpy.context.scene
    sc.render.fps = FPS
    sc.eevee.taa_render_samples = int(os.environ.get("TAA", "6"))  # flat cel look: few samples are enough
    import kai as K
    K.night_street()
    hero = H.Hero()
    H.street_tune(None)
    # rain is not inked (too many tiny lines): exclude it from Freestyle
    nofs = bpy.data.collections.new("nofs")
    sc.collection.children.link(nofs)
    rain = bpy.data.objects["rain"]
    for col in list(rain.users_collection):
        col.objects.unlink(rain)
    nofs.objects.link(rain)
    cull_near_camera(rain)
    ls = sc.view_layers[0].freestyle_settings.linesets[0]
    ls.select_by_collection = True
    ls.collection = nofs
    ls.collection_negation = "EXCLUSIVE"
    # one big hanging drop for the reach shot
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=0.022)
    drop = bpy.context.object
    drop.name = "bigdrop"
    drop.scale = (1, 1, 1.35)
    m = bpy.data.materials.new("bigdrop")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs[0].default_value = (0.75, 0.84, 1.0, 1)
    em.inputs[1].default_value = 1.2
    nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs[0])
    drop.data.materials.append(m)
    from lib import Cam
    cam = Cam()
    bpy.data.node_groups["cull_cam"].nodes["camobj"].inputs["Object"].default_value = cam.obj
    # place the drop exactly where the middle fingertip arrives at full reach
    root, yaw = hero_root(6.75)
    hero.rig.location = root
    hero.rig.rotation_euler = (0, 0, R(yaw))
    hero.pose(**pose_at(6.75))
    bpy.context.view_layer.update()
    pb = hero.rig.pose.bones["finger3-3.R"]
    tip = hero.rig.matrix_world @ pb.tail
    fwd = (hero.rig.matrix_world @ pb.tail) - (hero.rig.matrix_world @ pb.head)
    drop.location = tip + fwd.normalized() * 0.03
    return hero, cam, drop


def frame(hero, cam, drop, t):
    root, yaw = hero_root(t)
    hero.rig.location = root
    hero.rig.rotation_euler = (0, 0, R(yaw))
    hero.pose(**pose_at(t))
    hero.face(**face_at(t))
    bpy.context.view_layer.update()
    hp = hero.rig.location
    face = hero.head.matrix_world.translation.copy()
    chest = hero.rig.matrix_world @ hero.rig.pose.bones["spine01"].head
    drop.hide_render = not (5.3 <= t < 7.8)
    pos, tgt, lens = cam_at(t, hp, chest, face)
    # constant subtle handheld drift: the camera is never perfectly still
    pos = pos + Vector((math.sin(t * 1.1) * 0.006, 0, math.sin(t * 1.7 + 1) * 0.004))
    cam.set(pos, tgt, lens=lens, fstop=4.0, shake=0)


def main():
    out = sys.argv[1]
    if "," in sys.argv[2]:
        frames = [int(x) for x in sys.argv[2].split(",")]
    else:
        frames = range(int(sys.argv[2]), int(sys.argv[3]) + 1)
    scale = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
    os.makedirs(out, exist_ok=True)
    hero, cam, drop = build(scale)
    sc = bpy.context.scene
    import time
    for f in frames:
        path = os.path.join(out, f"f_{f:04d}.png")
        if os.path.exists(path) and os.path.getsize(path) > 0:
            continue
        t0 = time.time()
        frame(hero, cam, drop, f / FPS)
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        print("FRAME", f, round(time.time() - t0, 1), flush=True)


if __name__ == "__main__":
    main()
