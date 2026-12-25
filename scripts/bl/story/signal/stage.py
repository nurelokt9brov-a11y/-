"""Scenes of parts 2-4, cut to the narrator, 15 drawings a second.
python3 stage.py <chars6.blend> <tmp dir> <out dir> <module> still <t,t,...>        : key drawings (seconds of the narrator)
python3 stage.py <chars6.blend> <tmp dir> <out dir> <module> anim <k>:<n>[:a-b]     : every n-th drawing of the scene from k on, skips finished ones
A module gives SHOTS = [(start, setup or None, draw)], END, build(needed shot numbers). draw(q) returns what the camera sees; q has t (narrator), u (since the cut), d (0..1), n (drawing in the shot)."""
import sys, os, json, time, importlib
import numpy as np
CH, OD, OUTD, MOD, MODE, JOB = sys.argv[1:7]; os.makedirs(OD, exist_ok=True); os.makedirs(OUTD, exist_ok=True); PID = "%s_%d" % (MOD, os.getpid() if MODE in ("still", "mask") else int(JOB.split(":")[0])); sys.argv = ["x", CH, os.path.join(OD, PID), "960"]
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


def on_hips(rig, hip):
    """the hips as high as the living man had them, but no sole under the floor"""
    mid = (P.bone_w(rig, "upperleg01.L") + P.bone_w(rig, "upperleg01.R")) / 2; rig.location.z += hip - mid.z; bpy.context.view_layer.update(); z = rig.location.z; S.ground(rig, rig.get("floor", 0.0)); rig.location.z = max(z, rig.location.z); bpy.context.view_layer.update()


def boxer(rig, pos, yaw, name, tc, headw=1.0, floor=0.0):
    """a recorded boxer in this body at the moment tc of his recording"""
    import runner
    for c in "RL":
        rig.pose.bones["wrist." + c].scale = (1, 1, 1)
    d = {}; [P.fist(d, c) for c in "LR"]; rig["floor"] = floor; pose(rig, tuple(pos), yaw, d, None, headw=headw, floor=floor); a, b, h = runner.clip(rig, name, tc); f, s = P.fwd(yaw), P.side_r(yaw); rig.location += f * a + s * b; bpy.context.view_layer.update(); on_hips(rig, h + floor); return f, s


def strike(rig, pos, yaw, t, hit, headw=1.0, big=1.0, back=None, floor=0.0, clip="straight"):
    """a real boxer's right (recorded): t -1.2 .. 0 he loads and throws himself behind it, 0 = fist on `hit` (world), after it the arm stays (back(t) moves the fist)"""
    import runner
    T0 = runner.CLIPS[clip]["hits"][0][0]; tc = T0 + t if t <= 0 else T0 + .035 * (1 - math.exp(-t * 6)) + .004 * math.sin(t * 9); f, s = boxer(rig, pos, yaw, clip, max(.02, tc), headw, floor); hit = Vector(hit); w = ss(t, -.14, 0); w0 = P.bone_w(rig, "lowerarm02.R", True); r_ = w0.lerp(back(t) if back and t > 0 else hit, w)
    if w > 0:
        if not back or t <= 0:
            sh = P.bone_w(rig, "upperarm01.R"); al = (P.bone_w(rig, "lowerarm01.R") - sh).length + (w0 - P.bone_w(rig, "lowerarm01.R")).length; gap = r_ - sh; e = gap.normalized() * (gap.length - al * .97); e.z = 0; rig.location += e * w; bpy.context.view_layer.update()      # the whole body comes along, the arm is never stretched
        el = P.bone_w(rig, "lowerarm01.R"); F.hand_ik(rig, {"R": (r_, el + (el - (P.bone_w(rig, "upperarm01.R") + r_) / 2) * 3 - up * .05)}); bpy.context.view_layer.update()
    return f, s


def thrown(rig, x, y, yaw, a, hc, pitch, headw=1.0, seed=0, limp=0.0):
    """someone torn off his feet, a = seconds since the blow: he folds round it, then arms, legs and head trail behind and wave.
    x, y = where his hips are, hc = their height, pitch = how far he has tipped backwards (90 = on his back), limp 0..1 = he lies"""
    w = math.sin; o = seed * 1.7; K = lambda *v: (lambda e: e + 0)(kf(a, list(zip((0, .07, .20, .50, .95, 1.6), v)))); wv = math.exp(-a * 5) * w(a * 34); m = 1 - limp
    d = {"upperleg01__L": (K(-24, -50, -82, -60, -40, -54) * m - 12 * limp + 9 * m * w(a * 8 + o), 0, -14), "lowerleg01__L": (K(28, 34, 26, 48, 66, 46) * m + 20 * limp + 12 * m * w(a * 9 + 1 + o), 0, 0), "upperleg01__R": (K(4, -30, -68, -38, -64, -36) * m - 34 * limp + 9 * m * w(a * 8.6 + 2 + o), 0, 18), "lowerleg01__R": (K(20, 30, 20, 62, 38, 62) * m + 52 * limp + 12 * m * w(a * 9.5 + o), 0, 0), "foot__L": (K(0, 10, 26, 18, 10, 14), 0, 0), "foot__R": (K(0, 10, 24, 20, 14, 10), 0, 0),
         "spine05": ((K(10, 26, 32, 14, 2, 8) + 4 * wv) * m, 0, 10 * m * w(a * 4 + o)), "spine03": ((K(6, 24, 28, 12, -2, 6) + 6 * wv) * m, 0, 12 * m * w(a * 4 + .6 + o)), "neck01": ((K(-4, 14, 16, 4, -8, 2) + 8 * wv) * m, 0, 0), "head": ((K(-4, 22, 18, 2, -14, 0) + 10 * wv) * m, 0, 14 * w(a * 5 + o) + 16 * limp)}
    P.fist(d, "R", K(1, .7, .3, .2, .2, .3)); P.fist(d, "L", K(1, .7, .25, .2, .2, .3)); pose(rig, (x, y, 0), yaw, d, None, headw=headw); f, s = P.fwd(yaw), P.side_r(yaw); c = P.bone_w(rig, "spine05"); z = c.z + (hc - c.z) * ss(a, 0, .22)
    rig.matrix_world = Matrix.Translation(Vector((x, y, z))) @ Matrix.Rotation(R(26 * w(a * 2.2 + o) * ss(a, .1, .8) * m), 4, "Z") @ Matrix.Rotation(R(pitch), 4, up.cross(-f)) @ Matrix.Translation(-c) @ rig.matrix_world; bpy.context.view_layer.update(); T_ = {}
    for sd, g in (("R", 1), ("L", -1)):
        sh, oo = P.bone_w(rig, "upperarm01." + sd), P.bone_w(rig, "upperarm01." + ("L" if sd == "R" else "R")); out = (sh - oo).normalized(); T_[sd] = (sh + (f * K(.7, .9, 1, .9, .7, .6) * m + out * (.30 + .24 * m * w(a * 9 + 1.5 * g + o) + .4 * ss(a, .25, 1.0)) + up * ((.05 + .34 * w(a * 8 + g + o) + K(0, 0, 0, .15, .3, .4)) * m - .25 * limp)).normalized() * (.46 + .06 * w(a * 9 + g)), sh + out * .7 - up * .5 + f * .1)
    F.hand_ik(rig, T_); bpy.context.view_layer.update()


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
    elif MODE in ("still", "mask"):
        todo = [int(round(float(t) * FPS)) for t in JOB.split(",")]
    else:
        k, n, *ab = JOB.split(":"); a, b = [int(q) for q in ab[0].split("-")] if ab else (f0, f1); L = [f for f in range(a, b)]; todo = [f for i, f in enumerate(L) if (i // 6) % int(n) == int(k)]      # runs of six neighbours, so that both workers share every shot
    path = lambda f: os.path.join(OUTD, "%s%04d.png" % (MOD[:2] + MOD[-1] if MODE == "x" else "", f)); todo = [f for f in todo if MODE in ("still", "dry", "mask") or not os.path.exists(path(f))]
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
        if os.environ.get("QUICK"):                                          # a fast look at the movement: no crowd, few samples
            [setattr(o, "hide_render", True) for o, *_ in getattr(sys.modules.get("arena"), "AR", {}).get("aud", [])]; sc.eevee.taa_render_samples = 4
        if MODE == "mask":                                                   # only the fighters, as a flat cut-out for the impact picture
            aim(p, t, roll, lens); keep = {o for r_ in [hero, champ, mia] + list(CT.values()) if r_ for o in r_.children_recursive}; back_ = [(o, o.hide_render) for o in bpy.data.objects if o.type in ("MESH", "CURVE", "FONT") and o not in keep and not o.hide_render]; [setattr(o, "hide_render", True) for o, _ in back_]; taa = sc.eevee.taa_render_samples; sc.eevee.taa_render_samples = 1
            pre = os.path.join(OD, PID); K.render(pre, 2); g_ = np.load(pre + "_buf.npz")["i"][..., 2]; sc.eevee.taa_render_samples = taa; [setattr(o, "hide_render", h) for o, h in back_]; from PIL import Image as I_
            I_.fromarray(((g_ < 4) * 255).astype(np.uint8)).resize((1920, 1080), I_.LANCZOS).save(os.path.join(OUTD, "%s_%04d.png" % (MOD[1], f))); print("MASK", f, float((g_ < 4).mean()), float(g_.min()), float(g_.max()), flush=True); continue
        aim(p, t, roll, lens); nums = [[*prj(p_ + up * .06), t_, *prj(p_ - up * .13)[:2], i_] for p_, t_, i_ in r.pop("nums", [])]; pre = os.path.join(OD, PID); T1 = time.time(); r["faces"] = [prj(v) for v in r.get("faces", [])]; r.update({k: prj(r[k]) for k in ("lamp", "moon") if isinstance(r.get(k), Vector)}); r.update({k: [prj(v) for v in r[k]] for k in ("glow", "bulbs") if r.get(k) and isinstance(r[k][0], Vector)}); r.get("wave") and r.update(wave=[*prj(r["wave"][0])[:2], r["wave"][1]]); r.get("part") and r.update(part=[prj(r["part"][0]), r["part"][1]]); r["labels"] = [[*prj(v), *w] for v, *w in r.get("labels", [])]
        if r.get("smear"):
            r["smear"] = [[[prj(v) for v in L_], [abs(prj(L_[-1] + sc.camera.matrix_world.to_3x3() @ Vector((w_, 0, 0)))[0] - prj(L_[-1])[0])], c_] for L_, w_, c_ in r["smear"]]
        json.dump(dict(dict(grade="city", ink=.8, pop=1), **r, set=MOD, nums=nums, cam=[list(v) for v in sc.camera.matrix_world], fx=sc.camera.data.lens / 36, layout=os.path.join(OUTD, "layout%d.json" % i) if MODE != "still" else None), open(pre + "_meta.json", "w")); K.render(pre, 2); T2 = time.time(); ep_post.draw(pre, path(f)[:-4] + ".tmp%d.png" % os.getpid()); os.replace(path(f)[:-4] + ".tmp%d.png" % os.getpid(), path(f))
        print("FRAME", f, "shot", i, "act %.1f render %.1f post %.1f" % (T1 - T0, T2 - T1, time.time() - T2), flush=True)
    print("DONE", MOD, MODE, JOB, flush=True)
