"""Scenes of parts 2-4, cut to the narrator, 15 drawings a second.
python3 stage.py <chars6.blend> <tmp dir> <out dir> <module> still <t,t,...>        : key drawings (seconds of the narrator)
python3 stage.py <chars6.blend> <tmp dir> <out dir> <module> anim <k>:<n>[:a-b]     : every n-th drawing of the scene from k on, skips finished ones
A module gives SHOTS = [(start, setup or None, draw)], END, build(needed shot numbers). draw(q) returns what the camera sees; q has t (narrator), u (since the cut), d (0..1), n (drawing in the shot)."""
import sys, os, json, time, importlib
import numpy as np
CH, OD, OUTD, MOD, MODE, JOB = sys.argv[1:7]; os.makedirs(OD, exist_ok=True); os.makedirs(OUTD, exist_ok=True); PID = "%s_%d" % (MOD, os.getpid() if MODE == "still" else int(JOB.split(":")[0])); sys.argv = ["x", CH, os.path.join(OD, PID), "960"]
import ep_cast as E
from ep_cast import *
from people_face import face as pface
import ep_post
FPS = 15; mia = bpy.data.objects.get("MIA"); CT = {int(o.name[2:]): o for o in bpy.data.objects if o.type == "ARMATURE" and o.name[:2] == "CT"}; SPEC = {i: eval(c["spec"]) for i, c in CT.items()}


def ss(t, a, b):
    x = min(1, max(0, (t - a) / (b - a))); return x * x * (3 - 2 * x)


def kf(t, ks):
    """smooth way through (time, value) pairs; values may be tuples"""
    if t <= ks[0][0]:
        return ks[0][1]
    for (a, p), (b, q) in zip(ks, ks[1:]):
        if t <= b:
            k = ss(t, a, b); return tuple(x + (y - x) * k for x, y in zip(p, q)) if isinstance(p, tuple) else p + (q - p) * k
    return ks[-1][1]


def pop(t, t0):
    """size of a number that jumps out at t0"""
    k = int(round((t - t0) * FPS)); return 0 if k < 0 else (.45, 1.36, 1.18, .93, 1.02)[k] if k < 5 else 1.0


def tex(m, p):
    next(n for n in bpy.data.materials[m].node_tree.nodes if n.type == "TEX_IMAGE").image = bpy.data.images.load(p, check_existing=True)


def look(i, **k):
    tex("ct%d_face" % i, pface(TMPD, SPEC[i], **k))


def show(*rigs):
    for r in [hero, champ, mia] + list(CT.values()):
        if r:
            hide(r, r not in rigs)


def wipe(*pre):
    for o in [q for q in COL.objects if q.name.startswith(pre)]:
        me = o.data; bpy.data.objects.remove(o, do_unlink=True)
        if me and me.users == 0:
            (bpy.data.meshes if isinstance(me, bpy.types.Mesh) else bpy.data.curves).remove(me)


def top(rig):
    """height of the crown over the head joint, measured once"""
    if "crown" not in rig:
        bpy.context.view_layer.update(); hb = P.bone_w(rig, "head"); dg = bpy.context.evaluated_depsgraph_get(); z = hb.z
        for o in rig.children_recursive:
            if o.type == "MESH" and any(k in o.name.lower() for k in ("head", "hair", "bun", "skin")):
                e = o.evaluated_get(dg); z = max([z] + [(e.matrix_world @ v.co).z for v in e.data.vertices])
        rig["crown"] = (z - hb.z)
    return P.bone_w(rig, "head") + up * rig["crown"]


def strike(rig, pos, yaw, t, hit, headw=1.0, big=1.0, back=None, floor=0.0):
    """a straight right punch: t -1.2 .. -0.45 guard and wind-up, 0 = fist on `hit` (world), after it the arm stays (back(t) moves the fist)"""
    k = lambda *v: kf(t, list(zip((-1.2, -.42, -.12, 0, .14), v))); d = {}; [P.fist(d, q) for q in "LR"]; bob = .5 + .5 * math.sin(t * 13) if t < -.9 else 0
    d["upperleg01__L"] = k((-24 - 5 * bob, 0, -8), (-14, 0, -8), (-50, 0, -8), (-46, 0, -8), (-50, 0, -8)); d["lowerleg01__L"] = k((28 + 8 * bob, 0, 0), (22, 0, 0), (54, 0, 0), (46, 0, 0), (52, 0, 0)); d["foot__L"] = (-4, 0, 0)
    d["upperleg01__R"] = k((8, 0, 10), (0, 0, 11), (20, 0, 11), (28, 0, 12), (26, 0, 12)); d["lowerleg01__R"] = k((22 + 8 * bob, 0, 0), (40, 0, 0), (16, 0, 0), (18, 0, 0), (22, 0, 0)); d["foot__R"] = k((-10, 0, 0), (-20, 0, 0), (-12, 0, 0), (-18, 0, 0), (-18, 0, 0))
    tw, ln = k(0., -15., -2., 15., 13.), k(5., -5., 9., 9., 7.); d["spine05"] = (ln, 0, 0); d["spine03"] = (ln * .5, 0, tw); d["spine02"] = (2, 0, tw); d["spine01"] = (0, 0, tw * .7); d["neck01"] = (-5, 0, -tw * 1.2); d["head"] = (-4, 0, -tw)
    pose(rig, pos, yaw, d, None, headw=headw, floor=floor); f, s = P.fwd(yaw), P.side_r(yaw); sR, sL = P.bone_w(rig, "upperarm01.R"), P.bone_w(rig, "upperarm01.L"); hit = Vector(hit); guard = sR + (f * .30 - up * .08 - s * .06) * big; cock = sR + (-f * .24 + up * .10 + s * .16) * big
    r_ = guard.lerp(cock, ss(t, -1.0, -.45)) if t < -.24 else cock.lerp(hit, min(1, (t + .24) / .24) ** 1.8); b = 1 - ss(t, -.24, 0)
    if back and t > 0:
        r_ = back(t)
    l_ = (sL + (f * .34 - up * .16 + s * .02) * big).lerp(sL + (-f * .04 - up * .50 - s * .20) * big, ss(t, -.3, .05))
    F.hand_ik(rig, {"R": (r_, sR + (s * .4 - up * .7 - f * .9 * b) * big), "L": (l_, sL + (-s * .5 - up * .9 - f * .5 * ss(t, -.3, .05)) * big)}); bpy.context.view_layer.update()
    if t >= -.02 and not back:
        for _ in range(4):                                                   # the knuckles end exactly on the target
            e = r_ - P.bone_w(rig, "lowerarm02.R", True)
            if e.length < .01:
                break
            rig.location.x += e.x; rig.location.y += e.y; bpy.context.view_layer.update()
    return f, s


def arms(rig, yaw, R_=None, L_=None):
    """each side: (target, pole, fingers direction, thumb direction)"""
    T_ = {q: v[:2] for q, v in (("R", R_), ("L", L_)) if v}; F.hand_ik(rig, T_); bpy.context.view_layer.update()
    for q, v in (("R", R_), ("L", L_)):
        if v and len(v) > 2:
            S.aim_hand(rig, q, Vector(v[2]).normalized(), Vector(v[3]).normalized())
    bpy.context.view_layer.update()


def puff(name, seed, mat, n=22):
    """a curly ball of dust: every point lies on the outermost of n little spheres"""
    r = random.Random(seed); L = [(Vector((0, 0, 0)), .62)]
    for i in range(n):
        z = 1 - 2 * (i + .5) / n; a = i * 2.39996 + r.uniform(-.3, .3); d = Vector((math.sqrt(1 - z * z) * math.cos(a), math.sqrt(1 - z * z) * math.sin(a), z)); L.append((d * r.uniform(.50, .66), r.uniform(.30, .44)))
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1)
    for v in bm.verts:
        d = v.co.normalized(); b = .3
        for c, q in L:
            k = c.dot(d); w = k * k - c.length_squared + q * q
            if w > 0:
                b = max(b, k + math.sqrt(w))
        v.co = d * b
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat); [setattr(p, "use_smooth", True) for p in me.polygons]; return me


class Rubble:
    """stones or dust balls thrown from a point; the same every time"""
    def __init__(s, n, mat, size, name="rub", seed=1, flat=False):
        r = random.Random(seed); s.o = []; s.r = r; s.flat = flat
        PF = [puff(name, seed * 10 + j, mat) for j in range(4)] if flat else []
        for i in range(n):
            if flat:
                me = PF[i % 4]
            else:
                bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1)
                for v in bm.verts:
                    v.co *= 1 + r.uniform(-.28, .22)
                me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat)
            o = bpy.data.objects.new(name, me); COL.objects.link(o); o.hide_render = True
            if flat:
                o.visible_shadow = False
            a = r.uniform(0, 2 * math.pi); s.o.append((o, a, r.uniform(.25, 1), r.uniform(.4, 1), size * r.uniform(.4, 1) ** 1.6, r.uniform(-9, 9)))

    def at(s, t, p, speed=5, lift=5, arc=None, floor=0.0, life=1.6):
        """arc = (middle angle, half width) of the directions in degrees"""
        for o, a, v, w, z, q in s.o:
            o.hide_render = not 0 < t < life + 1
            if o.hide_render:
                continue
            an = a if arc is None else R(arc[0]) + (a / math.pi - 1) * R(arc[1]); g_ = (1 - math.exp(-t * 4)) / 4 if s.flat else t; h = w * lift * (g_ if s.flat else t) - (0 if s.flat else 4.9 * t * t)
            k = z * ((.25 + 4 * g_) * max(0, 1 - max(0, t - life * .3) / (life * .9)) if s.flat else 1); o.location = Vector(p) + Vector((math.cos(an), math.sin(an), 0)) * v * speed * g_ + up * h; o.location.z = max(o.location.z, floor + (.1 * k if s.flat else z * .5)); o.scale = (max(k, .001),) * 3; o.rotation_euler = (q * t * (not s.flat), q * .7 * t * (not s.flat), a)

    def off(s):
        for o, *_ in s.o:
            o.hide_render = True


if __name__ == "__main__":
    sys.modules["stage"] = sys.modules["__main__"]; tuck(hero, ("shirt",), .035); tuck(hero, ("pant",)); pt = next(o for o in hero.children if "cargo_pants" in o.name); wa = [v for v in pt.data.vertices if v.co.z > .93]; cw = sum((v.co for v in wa), Vector()) / len(wa)
    for v in wa:                                                             # the waist of the trousers sits a little deeper, so it never looks through the shirt
        v.co.x = cw.x + (v.co.x - cw.x) * .93; v.co.y = cw.y + (v.co.y - cw.y) * .91; v.co.z = min(v.co.z, 1.03)
    cam_new(); show(); m = importlib.import_module(MOD); TS_ = [s[0] for s in m.SHOTS]; f0, f1 = int(round(TS_[0] * FPS)), int(round(getattr(m, "FILM", m.END) * FPS)); of = lambda f: max(i for i, t in enumerate(TS_) if f >= int(round(t * FPS)))
    DRY = MODE == "dry"
    if DRY:                                                                  # every scene acted, nothing drawn: finds mistakes in a minute
        todo = list(range(f0, f1, int(JOB)))
    elif MODE == "still":
        todo = [int(round(float(t) * FPS)) for t in JOB.split(",")]
    else:
        k, n, *ab = JOB.split(":"); a, b = [int(q) for q in ab[0].split("-")] if ab else (f0, f1); L = [f for f in range(a, b)]; todo = [f for i, f in enumerate(L) if (i // 6) % int(n) == int(k)]      # runs of six neighbours, so that both workers share every shot
    path = lambda f: os.path.join(OUTD, "%s%04d.png" % (MOD[:2] + MOD[-1] if MODE == "x" else "", f)); todo = [f for f in todo if MODE in ("still", "dry") or not os.path.exists(path(f))]
    if todo:
        m.build({of(f) for f in todo})
    def away():                                                              # nobody keeps a place from the shot before: who is not posed in this one is out of sight
        for r_ in [hero, champ, mia] + list(CT.values()):
            if r_:
                r_.location = (0, 0, -60)
    cur = None
    for f in todo:
        i = of(f); T0 = time.time(); a = int(round(TS_[i] * FPS)); b = TS_[i + 1] if i + 1 < len(TS_) else m.END; b = int(round((min(b, getattr(m, "FILM", b)) if TS_[i] < getattr(m, "FILM", 1e9) else b) * FPS)); mk = lambda f: type("Q", (), dict(t=f / FPS, n=f - a, u=(f - a) / FPS, d=(f - a) / max(1, b - a - 1), f=f, len=(b - a) / FPS)); q = mk(f)
        if i != cur:
            cur = i; away(); show(); m.SHOTS[i][1] and m.SHOTS[i][1]()
            if f != a:                                                       # play the first drawing too, so that every worker keeps the same remembered positions
                m.SHOTS[i][2](mk(a)); away(); show(); m.SHOTS[i][1] and m.SHOTS[i][1]()
        r = m.SHOTS[i][2](q); lost = [r_.name for r_ in [hero, champ, mia] + list(CT.values()) if r_ and r_.location.z < -40 and any(not o.hide_render for o in r_.children_recursive if o.type == "MESH")]
        lost and print("UNPOSED", MOD, f, "shot", i, lost, flush=True)
        if DRY:
            continue
        p, t, roll, lens = r.pop("cam"); sh = r.pop("shake", 0)
        if sh:
            rn = random.Random(f); p, t = [Vector(v) + Vector([rn.uniform(-1, 1) * sh for _ in range(3)]) for v in (p, t)]
        aim(p, t, roll, lens); nums = [[*prj(p_ + up * .06), t_, *prj(p_ - up * .13)[:2], i_] for p_, t_, i_ in r.pop("nums", [])]; pre = os.path.join(OD, PID); T1 = time.time(); r["faces"] = [prj(v) for v in r.get("faces", [])]; r.update({k: prj(r[k]) for k in ("lamp", "moon") if isinstance(r.get(k), Vector)}); r.update({k: [prj(v) for v in r[k]] for k in ("glow", "bulbs") if r.get(k) and isinstance(r[k][0], Vector)}); r.get("wave") and r.update(wave=[*prj(r["wave"][0])[:2], r["wave"][1]]); r.get("part") and r.update(part=[prj(r["part"][0]), r["part"][1]]); r["labels"] = [[*prj(v), *w] for v, *w in r.get("labels", [])]
        json.dump(dict(dict(grade="city", ink=.8, pop=1), **r, set=MOD, nums=nums, cam=[list(v) for v in sc.camera.matrix_world], fx=sc.camera.data.lens / 36, layout=os.path.join(OUTD, "layout%d.json" % i) if MODE != "still" else None), open(pre + "_meta.json", "w")); K.render(pre, 2); T2 = time.time(); ep_post.draw(pre, path(f)[:-4] + ".tmp%d.png" % os.getpid()); os.replace(path(f)[:-4] + ".tmp%d.png" % os.getpid(), path(f))
        print("FRAME", f, "shot", i, "act %.1f render %.1f post %.1f" % (T1 - T0, T2 - T1, time.time() - T2), flush=True)
    print("DONE", MOD, MODE, JOB, flush=True)
