"""python3 runs_bake.py : recorded human runs (CMU motion capture, free to use) -> runs.json: joint places of one whole stride, 48 steps, metres for a leg of 1, running to -Y"""
import json, os, numpy as np
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../../assets/mocap/"); SIDE = {"L": "Left", "R": "Right"}


def read(p):
    head, mo = open(p).read().split("MOTION"); J = []; st = []; tok = head.split(); i = 0
    while i < len(tok):
        t = tok[i]
        if t in ("ROOT", "JOINT"):
            J.append(dict(n=tok[i + 1], p=st[-1] if st else -1, ch=[])); i += 1; cur = len(J) - 1
        elif t == "End":
            J.append(dict(n=J[st[-1]]["n"] + "_end", p=st[-1], ch=[])); i += 1; cur = len(J) - 1
        elif t == "{":
            st.append(cur)
        elif t == "}":
            st.pop()
        elif t == "OFFSET":
            J[st[-1]]["o"] = np.array([float(x) for x in tok[i + 1:i + 4]]); i += 3
        elif t == "CHANNELS":
            n = int(tok[i + 1]); J[st[-1]]["ch"] = tok[i + 2:i + 2 + n]; i += 1 + n
        i += 1
    M = np.array([[float(x) for x in l.split()] for l in mo.split("\n")[3:] if l.strip()])[2:]; F = len(M); W = {}; c = 0
    def rot(ax, a):
        a = np.radians(a); s, k = np.sin(a), np.cos(a); m = np.zeros((F, 3, 3)); i, j, l = {"X": (0, 1, 2), "Y": (1, 2, 0), "Z": (2, 0, 1)}[ax]; m[:, i, i] = 1; m[:, j, j] = k; m[:, l, l] = k; m[:, l, j] = s; m[:, j, l] = -s; return m
    for q, j in enumerate(J):
        t = np.repeat(j["o"][None], F, 0).astype(float); r = np.repeat(np.eye(3)[None], F, 0)
        for ch in j["ch"]:
            v = M[:, c]; c += 1
            if ch.endswith("position"):
                t[:, "XYZ".index(ch[0])] = v if j["p"] < 0 else t[:, "XYZ".index(ch[0])] + v
            else:
                r = r @ rot(ch[0], v)
        W[q] = (t, r) if j["p"] < 0 else (W[j["p"]][0] + np.einsum("fij,fj->fi", W[j["p"]][1], t), W[j["p"]][1] @ r)
    return {j["n"]: W[q][0] for q, j in enumerate(J)}


def points(name):
    A = read(D + name + ".bvh"); A = {k: np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1) for k, v in A.items()}; P = {}; h = lambda n: A[n]
    for s, S in SIDE.items():
        P.update({"hip" + s: h(S + "UpLeg"), "knee" + s: h(S + "Leg"), "ankle" + s: h(S + "Foot"), "toe" + s: h(S + "ToeBase"), "sh" + s: h(S + "Arm"), "elbow" + s: h(S + "ForeArm"), "wrist" + s: h(S + "Hand"), "hand" + s: h(S + "HandIndex1")})
    P.update(pelvis=(P["hipL"] + P["hipR"]) / 2, sp_low=h("Spine"), sp_mid=h("Spine1"), neck=h("Neck1"), head=h("Head"), headtop=h("Head_end")); leg = np.mean([np.linalg.norm(P["hip" + s] - P["knee" + s], axis=1).mean() + np.linalg.norm(P["knee" + s] - P["ankle" + s], axis=1).mean() for s in "LR"]); return {k: v[::2] / leg for k, v in P.items()}


def clip(name, t0, t1, hits):
    """a piece of a fight, 60 a second. hits = [(moment, hand)]: the blows go to -Y, the hips are over 0 at the first of them"""
    P = points(name); d = sum((P["wrist" + s][int(t * 60)] - P["sh" + s][int(t * 60)]) for t, s in hits); y = np.arctan2(d[0], -d[1]); best = None
    for a in (y, -y):
        c, s = np.cos(a), np.sin(a); Rz = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]); v = Rz @ d
        if best is None or v[1] < best[0]:
            best = (v[1], Rz)
    P = {k: v @ best[1].T for k, v in P.items()}; a, b = int(t0 * 60), int(t1 * 60); o = P["pelvis"][int(hits[0][0] * 60)].copy(); o[2] = np.percentile(np.minimum(P["toeL"][a:b, 2], P["toeR"][a:b, 2]), 10)
    print(name, "dir", np.round(best[0], 2), "frames", b - a, "hips", np.round(P["pelvis"][a] - o, 2), np.round(P["pelvis"][b] - o, 2), "reach", [np.round((P["wrist" + s][int(t * 60)] - P["pelvis"][int(t * 60)]), 2).tolist() for t, s in hits]); return dict(hits=[(round(t - t0, 3), s) for t, s in hits], P=[{k: [round(float(x), 4) for x in v[i] - o] for k, v in P.items()} for i in range(a, b)])


def idle(name, t0, t1):
    """a person who only stands (60 a second), facing -Y; the middle of the feet is 0"""
    P = points(name); a, b = int(t0 * 60), int(t1 * 60); d = (P["hipL"] - P["hipR"])[a:b].mean(0); y = np.arctan2(d[1], d[0]); c, s = np.cos(-y), np.sin(-y); Rz = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]); P = {k: v @ Rz.T for k, v in P.items()}
    o = (P["ankleL"][a:b] + P["ankleR"][a:b]).mean(0) / 2; o[2] = np.minimum(P["toeL"], P["toeR"])[a:b, 2].min(); tw = np.mean((P["toeL"] + P["toeR"] - P["ankleL"] - P["ankleR"])[a:b], 0); print(name, "toes point to", np.round(tw[:2], 2), "ankles apart", np.round((P["ankleL"] - P["ankleR"])[a], 2)); return dict(P=[{k: [round(float(x), 4) for x in v[i] - o] for k, v in P.items()} for i in range(a, b)])


def bake(name, lo=68, hi=100):
    A = read(D + name + ".bvh"); A = {k: np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1) for k, v in A.items()}; P = {}; h = lambda n: A[n]          # up = z
    for s, S in SIDE.items():
        P.update({"hip" + s: h(S + "UpLeg"), "knee" + s: h(S + "Leg"), "ankle" + s: h(S + "Foot"), "toe" + s: h(S + "ToeBase"), "sh" + s: h(S + "Arm"), "elbow" + s: h(S + "ForeArm"), "wrist" + s: h(S + "Hand"), "hand" + s: h(S + "HandIndex1")})
    P.update(pelvis=(P["hipL"] + P["hipR"]) / 2, sp_low=h("Spine"), sp_mid=h("Spine1"), neck=h("Neck1"), head=h("Head"), headtop=h("Head_end")); leg = np.mean([np.linalg.norm(P["hip" + s] - P["knee" + s], axis=1).mean() + np.linalg.norm(P["knee" + s] - P["ankle" + s], axis=1).mean() for s in "LR"]); d = P["pelvis"][-1] - P["pelvis"][0]; y = np.arctan2(d[0], -d[1]); c, s = np.cos(y), np.sin(y); Rz = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
    # turn so that he runs to -Y
    P = {k: (v @ Rz.T) / leg for k, v in P.items()}; d = P["pelvis"][-1] - P["pelvis"][0]; d[2] = 0
    if -d[1] < .9 * np.linalg.norm(d):
        Rz = Rz.T @ Rz.T; P = {k: v @ Rz.T for k, v in P.items()}
    sg = P["ankleR"][:, 1] - P["ankleL"][:, 1]; n = len(sg); best = min(((sum(np.abs((P[k][a + T] - P["pelvis"][a + T]) - (P[k][a] - P["pelvis"][a])).sum() for k in P), a, T) for T in range(lo, min(hi, n - 8)) for a in range(2, n - T - 4)))
    e, a, T = best; pel = P["pelvis"]; stride = float(np.linalg.norm((pel[a + T] - pel[a])[:2])); fl = min(P["toe" + s][a:a + T, 2].min() for s in "LR"); out = []
    for i in range(48):
        u = a + i / 48 * T; j = int(u); f = u - j; w = i / 48; line = pel[a] + (pel[a + T] - pel[a]) * w; line[2] = fl; g = lambda v: v[j] * (1 - f) + v[j + 1] * f; err = lambda v: (v[a + T] - pel[a + T]) - (v[a] - pel[a]); out.append({k: [round(float(x), 5) for x in g(v) - line - err(v) * w] for k, v in P.items()})
    print(name, "stride %.2f legs, %.2f s, seam error %.3f, pelvis z %.2f..%.2f" % (stride, T / 120, e / len(P), min(o["pelvis"][2] for o in out), max(o["pelvis"][2] for o in out)), "left ankle y", [round(o["ankleL"][1], 2) for o in out[::8]]); return dict(stride=stride, T=T / 120, P=out)


if __name__ == "__main__":
    json.dump({**{n: bake(n) for n in ("09_01", "16_45", "35_22", "09_05")}, "walk": bake("07_01", 105, 160)}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "runs.json"), "w"))

    json.dump({"six": clip("143_23", .75, 5.6, [(1.15, "R"), (1.88, "L"), (2.62, "R"), (3.43, "L"), (4.23, "R"), (5.0, "L")]), "straight": clip("13_17", .7, 2.9, [(1.97, "R")]), "hook": clip("14_01", 36.3, 38.2, [(37.38, "R")]), "swing": clip("14_03", 24.3, 26.2, [(25.32, "R")]), "calm_girl": idle("113_21", 1.7, 11.3), "calm_man": idle("137_41", 20.3, 23.9)}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "clips.json"), "w"))
