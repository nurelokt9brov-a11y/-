"""POWER 0 - 5.6 s 3D fight test v2: motion-captured jump and lunge punch, ink outlines on the city,
close-ups (eye, shock), irregular asphalt debris.
usage: python3 power0_v2.py <out_dir> [scale] [frames: even | mid | a,b,c] [worker k/n]"""
import sys, os, math, json, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, ".."))
import bpy
from mathutils import Vector, Quaternion
from bpy_extras.object_utils import world_to_camera_view
import film as F
import power0 as P
import power0_test as T0
from demo import ease, span, lerp, clamp

R = math.radians
FPS = 30
DUR = 5.6
HX, HY = T0.HX, T0.HY
HYAW = 180.0
CYAW = 180.0      # the retargeted clips face +y in rig space: turn them to face the hero (-y)
TI = 1.5          # impact
CY0 = HY + 1.55   # champion's feet after landing
MC = os.path.join(HERE, "..", "..", "..", "..", "assets", "mocap", "out")
SHOTS = [(0.0, 0.9, "c1_jump"), (0.9, TI, "c2_air"), (TI, 2.4, "c3_catch"), (2.4, 3.1, "c4_eye"),
         (3.1, 3.9, "c5_shock"), (3.9, DUR, "c6_street")]


def shot_at(t):
    for s in SHOTS:
        if s[0] <= t < s[1]:
            return s
    return SHOTS[-1]


def load_clip(name):
    D = json.load(open(os.path.join(MC, name)))
    D["Q"] = [{k: Quaternion(v) for k, v in fr["q"].items()} for fr in D["frames"]]
    D["O"] = [Vector(fr["off"]) for fr in D["frames"]]
    return D


def clip_at(D, tc, ref=None):
    """pose (bone -> Quaternion) and pelvis offset at clip time tc; xy of the offset relative to clip time ref"""
    n = len(D["Q"]) - 1
    u = clamp(tc * 60.0, 0, n)
    i = min(int(u), n - 1)
    f = u - i
    q = {k: D["Q"][i][k].slerp(D["Q"][i + 1][k], f) for k in D["Q"][i]}
    off = D["O"][i].lerp(D["O"][i + 1], f)
    if ref is not None:
        r = D["O"][min(n, int(ref * 60))]
        off = Vector((off.x - r.x, off.y - r.y, off.z))
    return q, off


def ink_city():
    """inverted-hull outline on every building: thick dark line like the hand-inked references"""
    m = bpy.data.materials.new("ink_hull")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (0.03, 0.025, 0.03, 1)
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(e.outputs[0], o.inputs[0])
    m.use_backface_culling = True
    done = set()
    for ob in bpy.data.objects:
        if ob.type != "MESH" or not ob.name.startswith("cb"):
            continue
        if ob.data.name not in done:
            ob.data.materials.append(m)
            done.add(ob.data.name)
        md = ob.modifiers.new("ink", "SOLIDIFY")
        md.thickness = 0.12
        md.offset = 1.0
        md.use_flip_normals = True
        md.use_rim = False
        md.material_offset = 100
        ob.visible_shadow = True


def champ_state(t):
    """-> pos, pose dict, ik dict, glow"""
    up = Vector((0, 0, 1))
    if t < 0.75:  # crouch and spring (clip 0.6 .. 1.45)
        q, off = clip_at(JUMP, lerp(0.6, 1.42, t / 0.75), ref=0.6)
        pos = Vector((HX, HY + 9.0, 0))
        return pos, q, off, None, 0.2 * span(t, 0.3, 0.75)
    if t < TI:  # the leap: a long arc onto the hero, tucked, fist chambered then thrown
        a = span(t, 0.75, TI)
        q, off = clip_at(JUMP, lerp(1.5, 1.68, min(1.0, a * 1.6)), ref=0.6)
        y = lerp(HY + 9.0, CY0, ease(a, 1.15) if False else a)
        z = 3.6 * 4 * a * (1 - a) + 0.25 * (1 - a)
        off = Vector((0, 0, off.z))
        pos = Vector((HX, y, z))
        return pos, q, off, ("air", ease(span(t, 1.25, TI))), 0.2 + 0.8 * span(t, 0.8, 1.3)
    # landed in the lunge, arm locked in the hero's palm, pushing
    q, off = clip_at(PUNCH, 2.62 + 0.15 * span(t, TI, 2.4), ref=2.62)
    off = Vector((0, 0, off.z))
    push = 0.04 * math.sin(min(1.0, (t - TI) / 0.9) * math.pi)
    return Vector((HX, CY0 - push, 0)), q, off, ("lock", 1.0), max(0.0, 1.0 - (t - TI) * 1.5)


def pose_champ(ch, t):
    pos, q, off, arm, glow = champ_state(t)
    rig = ch.rig
    P.place(rig, pos, CYAW)
    F.apply_pose(rig, q)
    # fists
    d = {}
    P.fist(d, "L")
    P.fist(d, "R")
    for k, v in d.items():
        pb = rig.pose.bones.get(k.replace("__", "."))
        if pb:
            pb.rotation_quaternion = F._euler_q(v)
    from mathutils import Matrix
    rig.location = pos + Matrix.Rotation(R(CYAW), 3, "Z") @ Vector((off.x * 1.2, off.y * 1.2, off.z))
    bpy.context.view_layer.update()
    f = P.fwd(CYAW)
    s = P.side_r(CYAW)
    up = Vector((0, 0, 1))
    sR = P.bone_w(rig, "upperarm01.R")
    contact = Vector((HX, HY + 0.62, 1.12))
    ik = {}
    if arm is not None:
        kind, u = arm
        back = sR - f * 0.45 + s * 0.25 - up * 0.1
        if kind == "air":
            w = back.lerp(contact + Vector((0, 0.1, 0)), u)
        else:
            w = contact + Vector((0, 0.1, 0))
        ik["R"] = (w, sR + s * 0.6 - up * 0.6 - f * 0.2)
    F.hand_ik(rig, ik)
    bpy.context.view_layer.update()
    return glow


def build(scale):
    hero, set_tint, cam, ch, ch_tint, fx = T0.build(scale)
    ink_city()
    return hero, set_tint, cam, ch, ch_tint, fx


def frame(t, hero, set_tint, cam, ch, ch_tint, fx):
    s0, s1, sid = shot_at(t)
    tl = t - s0
    glow = pose_champ(ch, t)
    P.place(hero.rig, (HX, HY, 0), HYAW)
    fistw = P.bone_w(ch.rig, "lowerarm02.R", tail=True)
    if t >= TI - 0.1:
        P.hero_pose(hero, "catch", ease(span(t, TI - 0.1, TI)), tgt=fistw + Vector((0, -0.13, 0)), yaw=HYAW, t=t)
    else:
        P.hero_pose(hero, "stand", 1.0, yaw=HYAW, t=t)
    # faces
    if t < TI:
        P.set_champ_face(ch, eyes="narrow", brows="down", mouth=1.0 if t > 0.8 else 0.4)
    elif t < 3.1:
        P.set_champ_face(ch, eyes="narrow", brows="down", mouth=0.4)
    else:
        P.set_champ_face(ch, eyes="wide", brows="up", mouth=0.2 + 0.5 * span(t, 3.25, 3.6))
    hero.face(eyes="calm", brows="calm", mouth=0.0, smile=0.0, look=(0.0, 0.3))
    tint = (0.68, 0.6, 0.56)
    set_tint(tint)
    ch_tint(tint)
    fx.update(t, TI, TI, fist_w=fistw, glow=glow)  # one impact: rings, glass AND the cracked ground
    crowd(t)
    bpy.context.view_layer.update()
    hh = hero.head.matrix_world.translation.copy()
    chh = ch.head.matrix_world.translation.copy()
    up = Vector((0, 0, 1))
    if sid == "c1_jump":  # very low, behind the hero's shoulder: the champion crouches down the avenue and springs
        u = ease(tl / 0.9)
        pos = Vector((HX + 0.9, HY - 2.2 + 0.3 * u, 0.35))
        tg, lens = Vector((HX - 0.2, HY + 9, 1.2 + 2.0 * span(t, 0.7, 0.9))), 24
    elif sid == "c2_air":  # from the street, under the flying champion, he comes at the lens
        pos = Vector((HX + 1.6, HY - 0.6, 0.3))
        tg, lens = chh - up * 0.4, 22
    elif sid == "c3_catch":  # side, low, slow push-in: fist in palm
        u = ease(tl / 0.9)
        pos = Vector((HX - 2.5 + 0.45 * u, HY - 1.5 + 0.3 * u, 0.7))  # 3/4 from the hero's side: the ring reads as a ring
        tg, lens = Vector((HX, HY + 0.7, 1.15)), 28
    elif sid == "c4_eye":  # extreme close-up: the hero's calm eyes
        f = P.fwd(HYAW)
        s = P.side_r(HYAW)
        pos = hh + f * (0.52 - 0.05 * tl) - s * 0.08 - up * 0.04
        tg, lens = hh - up * 0.05, 55
    elif sid == "c5_shock":  # the champion's face, over the locked arm
        f = Vector((0, -1, 0))  # the champion faces the hero (-y)
        s = Vector((-1, 0, 0))
        pos = chh + f * (0.72 - 0.06 * tl) + Vector((0.45, 0, -0.12))
        tg, lens = chh - up * 0.03, 40
    else:  # c6: wide from the crowd's sidewalk, glass still raining
        u = ease(tl / (DUR - 3.9))
        pos = Vector((HX - 6.0 + 0.6 * u, HY - 2.6, 0.9))
        tg, lens = Vector((HX, HY + 0.8, 1.5)), 28
    cam.set(pos, tg, lens=lens, fstop=11, shake=0)
    sc = bpy.context.scene
    bpy.context.view_layer.update()
    tags = {}
    for k, v in (("hero", hh + up * 0.28), ("champ", chh + up * 0.42)):
        p = world_to_camera_view(sc, sc.camera, v)
        tags[k] = [p.x, 1 - p.y, p.z]
    return sid, tags


def crowd(t):
    T0.T1, T0.T2 = TI, 99.0
    T0.update_crowd(t)


JUMP = load_clip("jump_49_02.json")
PUNCH = load_clip("punch_135_07.json")


def main():
    out = sys.argv[1]
    scale = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
    sel = sys.argv[3] if len(sys.argv) > 3 else "even"
    k, n = (int(x) for x in (sys.argv[4] if len(sys.argv) > 4 else "0/1").split("/"))
    N = int(DUR * FPS)
    if sel == "even":
        frames = list(range(0, N, 2))
    elif sel == "mid":
        frames = [int((a + b) / 2 * FPS) // 2 * 2 for a, b, i in SHOTS]
    else:
        frames = [int(x) for x in sel.split(",")]
    frames = frames[k::n]
    os.makedirs(out, exist_ok=True)
    hero, set_tint, cam, ch, ch_tint, fx = build(scale)
    T0.setup_light()
    import citizens
    sc = bpy.context.scene
    for f in frames:
        path = os.path.join(out, "f_%04d.png" % f)
        if os.path.exists(path):
            continue
        t0 = time.time()
        sid, tags = frame(f / FPS, hero, set_tint, cam, ch, ch_tint, fx)
        citizens.set_ink(sc.camera.matrix_world.translation.z < 6.0)
        citizens.cull(sc.camera)
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        json.dump(dict(sid=sid, tags=tags), open(path[:-4] + ".json", "w"))
        print("FRAME", f, sid, round(time.time() - t0, 1), flush=True)


if __name__ == "__main__":
    main()
