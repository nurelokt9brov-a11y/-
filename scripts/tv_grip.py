"""Natural arms and grips (own code). The forearm, wrist and hand are solved together, so the wrist
never bends past what a real one does; every object gets its own finger pose.

natural(arm, side, key, W, f, p)  - finds once (cached by key) the closest human pose to the wish
put(arm, side, sol, dW)           - applies it (small dW moves keep it alive)
"""
import math

import numpy as np

import tv_hands as T

bpy, Vector, Matrix = T.bpy, T.Vector, T.Matrix
SOL = {}


def _rot(axis, a):
    return np.array(Matrix.Rotation(a, 3, axis))


def natural(arm, side, key, W, f, p, slack=0.9, turn=28):
    """W = wished wrist point (character frame: x left, -y forward, z height above the feet), f = fingers, p = palm.
    Returns a dict in the character frame: W, f, p, pole and the wrist bend in degrees."""
    k = (arm.name, side, key)
    if k in SOL:
        return SOL[k]
    T._upd()
    w, pb = arm.matrix_world, arm.pose.bones
    inv = w.to_3x3().inverted()
    org = Vector((arm.location.x, arm.location.y, arm.location.z + arm["foot"]))
    S = np.array(inv @ ((w @ pb["upperarm01." + side].head) - org))
    l1 = pb["upperarm01." + side].length + pb["upperarm02." + side].length
    l2 = pb["lowerarm01." + side].length + pb["lowerarm02." + side].length
    sg = 1 if side == "L" else -1
    f = np.array(Vector(f).normalized())
    p = Vector(p)
    p = np.array((p - Vector(f) * p.dot(Vector(f))).normalized())
    c0 = np.cross(f, p) * sg
    B = np.stack([f, p, c0], 1)
    g = np.linspace(-slack, slack, 7)
    off = np.array([(x, y, z) for x in g for y in g for z in g])
    P = np.array(W) + off
    d = P - S
    L = np.linalg.norm(d, axis=1)
    ok = (L < (l1 + l2) * 0.97) & (L > abs(l1 - l2) + 0.8)
    if not ok.any():  # too far: come closer to the shoulder instead of a stretched arm
        c = np.array(W) - S
        n = np.linalg.norm(c)
        print("GRIP %s out of reach by %.1f" % (k, n - (l1 + l2)))
        return natural(arm, side, key, S + c / n * (l1 + l2) * 0.93, f, p, slack, turn)
    P, off, d, L = P[ok], off[ok], d[ok], L[ok]
    u = d / L[:, None]
    ca = np.clip((l1 ** 2 + L ** 2 - l2 ** 2) / (2 * l1 * L), -1, 1)
    best = None
    rots = [(a, b, e) for a in (-1, -.5, 0, .5, 1) for b in (-1, -.5, 0, .5, 1) for e in (-1, -.5, 0, .5, 1)]
    R = np.stack([_rot("X", math.radians(turn * a)) @ _rot("Y", math.radians(turn * b)) @ _rot("Z", math.radians(turn * e)) @ B for a, b, e in rots])
    rc = np.array([a * a + b * b + e * e for a, b, e in rots])
    ref = np.array((0.0, 0.0, -1.0))
    e1 = ref - u * (u @ ref)[:, None]
    e1 /= np.linalg.norm(e1, axis=1)[:, None] + 1e-9
    e2 = np.cross(u, e1)
    for phi in np.linspace(-math.pi * 0.6, math.pi * 0.6, 25):
        pv = e1 * math.cos(phi) + e2 * math.sin(phi)
        el = S + u * (l1 * ca)[:, None] + pv * (l1 * np.sqrt(1 - ca ** 2))[:, None]
        a = (P - el) / l2
        out = sg * el[:, 0]                      # elbow must stay outside the ribs, below the shoulder
        base = 0.55 * (off ** 2).sum(1) + 9 * np.clip(abs(S[0]) + 0.1 - out, 0, 9) ** 2 + 2.5 * np.clip(el[:, 2] - S[2] + 1.0, 0, 9) ** 2 \
            + 1.0 * np.clip(el[:, 1] - S[1] - 1.0, 0, 9) ** 2 + 0.25 * np.clip(out - abs(S[0]) - 1.0, 0, 9) ** 2
        th = S - el
        th = th - a * (th * a).sum(1)[:, None]
        th /= np.linalg.norm(th, axis=1)[:, None] + 1e-9
        for q in range(len(rots)):
            ff, pp, cc = R[q][:, 0], R[q][:, 1], R[q][:, 2]
            flex = np.degrees(np.arcsin(np.clip(a @ pp, -1, 1)))     # palm / back of the hand
            dev = np.degrees(np.arcsin(np.clip(a @ cc, -1, 1)))      # toward the thumb / little finger
            fwd = a @ ff
            t = -cc - a * (a @ -cc)[:, None]
            t /= np.linalg.norm(t, axis=1)[:, None] + 1e-9
            tw = np.degrees(np.arccos(np.clip((t * th).sum(1), -1, 1)))
            cost = base + 0.5 * rc[q] + (flex / 22) ** 2 + (dev / 14) ** 2 + 50 * (fwd < 0.3) + (np.clip(tw - 55, 0, 180) / 18) ** 2
            i = int(cost.argmin())
            if best is None or cost[i] < best[0]:
                best = (cost[i], P[i].copy(), ff.copy(), pp.copy(), pv[i].copy(), flex[i], dev[i], tw[i], off[i].copy())
    b = best
    SOL[k] = dict(W=Vector(b[1]), f=Vector(b[2]), p=Vector(b[3]), pole=Vector(b[4]), bend=(b[5], b[6], b[7]))
    print("GRIP %s cost %.1f flex %.0f dev %.0f twist %.0f moved %s" % (k, b[0], b[5], b[6], b[7], np.round(b[8], 1)))
    return SOL[k]


def world(arm, v):
    org = Vector((arm.location.x, arm.location.y, arm.location.z + arm["foot"]))
    return org + arm.matrix_world.to_3x3() @ Vector(v)


def put(arm, side, s, dW=(0, 0, 0), roll=0.0):
    T.ik(arm, side, world(arm, s["W"] + Vector(dW)), T.loc(arm, s["pole"]))
    T.orient(arm, side, T.loc(arm, s["f"]), T.loc(arm, s["p"]))


def mix(a, b, u):
    """Between two solutions (for moves from one place to another)."""
    n = lambda x, y: (x.lerp(y, u)).normalized()
    return dict(W=a["W"].lerp(b["W"], u), f=n(a["f"], b["f"]), p=n(a["p"], b["p"]), pole=n(a["pole"], b["pole"]))


def fingers(arm, side, angs, spread=0.0):
    """angs: {finger 2..5: (knuckle, middle, tip) degrees of curl}; spread fans them a little."""
    _, f, c, p = T.frame(arm, side)
    ax = f.cross(p)
    for i in T.FINGERS:
        if spread:
            T.rot_about(arm, "finger%d-1.%s" % (i, side), -p if side == "R" else p, math.radians(spread * (i - 3.5)))
        for j, a in enumerate(angs[i], 1):
            T.rot_about(arm, "finger%d-%d.%s" % (i, j, side), ax, math.radians(a))


def thumb_to(arm, side, target, ks=(0.75, 0.8, 0.9), lim=50):
    """Bends the thumb joint by joint until its tip touches target."""
    pb, w = arm.pose.bones, arm.matrix_world
    for _ in range(2):
        for j, k in zip((1, 2, 3), ks):
            n = "finger1-%d.%s" % (j, side)
            h, tip = w @ pb[n].head, w @ pb["finger1-3." + side].tail
            a, b = (tip - h).normalized(), (Vector(target) - h).normalized()
            x = a.cross(b)
            if x.length > 1e-3:
                T.rot_about(arm, n, x.normalized(), min(a.angle(b) * k, math.radians(lim)))
    return ((w @ pb["finger1-3." + side].tail) - Vector(target)).length


TH = math.radians(38)  # angle between the phone's long axis and the hand


def phone_f(side, up, face):
    """(f, p) of the hand that shows a phone with its top along `up` and the screen toward `face`."""
    z = Vector(face).normalized()
    u = Vector(up)
    u = (u - z * u.dot(z)).normalized()
    t = u.cross(z) * (1 if side == "R" else -1)   # toward the thumb
    return u * math.cos(TH) - t * math.sin(TH), z


PG = {}


def phone_grip(arm, side, width=0.48, thick=0.2, height=1.1):
    """Phone on the palm; every finger is searched so that it goes round the body, never through it.
    Returns the phone matrix (Y = top, Z = screen)."""
    pb, w = arm.pose.bones, arm.matrix_world
    W, f, c, p = T.frame(arm, side)
    ax = f.cross(p)
    u = (f * math.cos(TH) - c * math.sin(TH)).normalized()
    x = u.cross(p).normalized()
    o = W + f * 0.98 - c * 0.04 + p * (T.PALM + thick / 2 + 0.03) + u * 0.18
    fs = 1 if x.dot(c) > 0 else -1          # the fingers come round this edge
    B = np.array(Matrix((x, u, p)))          # world -> phone axes
    half = np.array((width / 2, height / 2, thick / 2)) + 0.055
    key = (arm.name, side)
    if key not in PG:
        PG[key] = {}
        for i in T.FINGERS:
            h0 = np.array(w @ pb["finger%d-1.%s" % (i, side)].head)
            seg = [np.array((w @ pb["finger%d-%d.%s" % (i, j, side)].tail) - (w @ pb["finger%d-%d.%s" % (i, j, side)].head)) for j in (1, 2, 3)]
            best = None
            for a in range(-24, 61, 4):
                for b in range(-10, 91, 5):
                    for sp in (-8, 0, 8):
                        R0 = np.array(Matrix.Rotation(math.radians(sp), 3, p))
                        t = 0.65 * b
                        angs, P, pts = (a, a + b, a + b + t), h0, []
                        for v, g in zip(seg, angs):
                            d = R0 @ np.array(Matrix.Rotation(math.radians(g), 3, ax)) @ v
                            pts += [P + d * q for q in (0.25, 0.5, 0.75, 1.0)]
                            P = P + d
                        q = (np.array(pts) - np.array(o)) @ B.T
                        pen = np.clip((half - np.abs(q)).min(1), 0, None).sum()
                        tip = q[-1]
                        goal = np.array((fs * (width / 2 + 0.02), tip[1], thick / 2 + 0.07))
                        e = 60 * pen + np.linalg.norm(tip - goal) + 0.004 * abs(sp) + 0.002 * abs(a) + 0.5 * max(0, abs(tip[1]) - height / 2)
                        if best is None or e < best[0]:
                            best = (e, a, b, t, sp, pen)
            PG[key][i] = best
        print("PHONE", key, {i: tuple(round(float(q), 2) for q in v) for i, v in PG[key].items()})
    for i, (_, a, b, t, sp, _) in PG[key].items():
        for j, g in enumerate((a, b, t), 1):
            T.rot_about(arm, "finger%d-%d.%s" % (i, j, side), ax, math.radians(g))
        T.rot_about(arm, "finger%d-1.%s" % (i, side), p, math.radians(sp))
    thumb_to(arm, side, o - x * fs * (width / 2 + 0.03) + p * (thick / 2 + 0.05) + u * 0.02)
    M = Matrix((x, u, p)).transposed().to_4x4()
    M.translation = o
    return M


def fist(arm, side):
    """Closed fist round a thin thing. Returns (centre, axis toward the thumb side)."""
    fingers(arm, side, {2: (66, 88, 48), 3: (70, 92, 50), 4: (74, 92, 50), 5: (78, 90, 48)})
    W, f, c, p = T.frame(arm, side)
    w, pb = arm.matrix_world, arm.pose.bones
    m = sum(((w @ pb["finger%d-2.%s" % (i, side)].head) + (w @ pb["finger%d-2.%s" % (i, side)].tail) for i in (2, 3)), Vector()) / 4
    thumb_to(arm, side, m + (m - (W + f * 0.7)).normalized() * 0.17)
    ctr = W + f * 0.86 + p * 0.30
    return ctr, -c


def relaxed(arm, side, k=1.0):
    fingers(arm, side, {2: (10 * k, 18 * k, 10 * k), 3: (15 * k, 22 * k, 12 * k), 4: (20 * k, 26 * k, 14 * k), 5: (24 * k, 28 * k, 14 * k)})
    W, f, c, p = T.frame(arm, side)
    thumb_to(arm, side, W + f * 1.15 - c * 0.62 + p * (0.28 + 0.1 * k), (0.4, 0.5, 0.5))


def local(arm, P):
    """World point -> character frame used by natural()."""
    org = Vector((arm.location.x, arm.location.y, arm.location.z + arm["foot"]))
    return arm.matrix_world.to_3x3().inverted() @ (Vector(P) - org)
