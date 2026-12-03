"""Frame-by-frame look analysis of reference shorts.

Decodes every frame at 30 fps (screen recordings are cropped to the video area
and resampled), then measures per frame:
  light/contrast: mean luma, std, p2/p98, dark and highlight fractions
  colour: saturation, warmth (R-B), dominant hue
  sharpness: Laplacian variance (motion blur / depth-of-field)
  camera: global dx, dy, zoom, rotation from tracked features (RANSAC affine)
and detects cuts (histogram + pixel difference), flashes and shake.
Writes <out>/<name>/frames.csv, shots.json and summary.json.

usage: analyze_shorts.py <out_dir> <video> [<video> ...]
"""
import csv, json, os, subprocess, sys
import cv2
import numpy as np

W = 270  # analysis width; height follows the (cropped) aspect
SCREENREC_CROP = "crop=730:1260:0:120"  # strip iOS status bar / app UI


def frames(path):
    crop = SCREENREC_CROP + "," if "screenrec" in os.path.basename(path) else ""
    vf = f"{crop}fps=30,scale={W}:-2:flags=area"
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
         "-of", "csv=p=0", "-i", path], capture_output=True, text=True).stdout.strip().split(",")
    w, h = int(probe[0]), int(probe[1])
    if crop:
        w, h = 730, 1260
    H = int(round(h * W / w / 2) * 2)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-vf", vf, "-pix_fmt", "bgr24", "-f", "rawvideo", "-"],
                         stdout=subprocess.PIPE)
    n = W * H * 3
    while True:
        buf = p.stdout.read(n)
        if len(buf) < n:
            break
        yield np.frombuffer(buf, np.uint8).reshape(H, W, 3)
    p.wait()


def hist(hsv):
    h = cv2.calcHist([hsv], [0, 1], None, [30, 16], [0, 180, 0, 256])
    return cv2.normalize(h, h).flatten()


def caption_mask(shape, screenrec):
    """Burned-in captions are static and would pin the motion estimate to zero."""
    m = np.full(shape, 255, np.uint8)
    h = shape[0]
    a, b = (0.58, 0.90) if screenrec else (0.62, 0.80)
    m[int(a * h):int(b * h), :] = 0
    return m


def motion(prev_g, g, mask=None):
    pts = cv2.goodFeaturesToTrack(prev_g, 300, 0.01, 6, mask=mask)
    if pts is None or len(pts) < 12:
        return None
    nxt, st, _ = cv2.calcOpticalFlowPyrLK(prev_g, g, pts, None, winSize=(21, 21), maxLevel=3)
    ok = st.flatten() == 1
    if ok.sum() < 12:
        return None
    M, inl = cv2.estimateAffinePartial2D(pts[ok], nxt[ok], method=cv2.RANSAC, ransacReprojThreshold=1.5)
    if M is None or inl.sum() < 10:
        return None
    s = float(np.hypot(M[0, 0], M[1, 0]))
    rot = float(np.degrees(np.arctan2(M[1, 0], M[0, 0])))
    # translation about the frame centre (so zoom does not leak into dx/dy)
    c = np.array([g.shape[1] / 2, g.shape[0] / 2])
    t = M[:, :2] @ c + M[:, 2] - c
    return float(t[0]), float(t[1]), s, rot, float(inl.sum() / ok.sum())


def analyze(path, out):
    rows, prev, prev_g, prev_h = [], None, None, None
    H, G, mask = [], [], None
    screenrec = "screenrec" in os.path.basename(path)
    for i, f in enumerate(frames(path)):
        if mask is None:
            mask = caption_mask(f.shape[:2], screenrec)
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
        b, gr, r = [f[..., k].astype(np.float32).mean() for k in range(3)]
        hh = hist(hsv)
        H.append(hh)
        G.append(cv2.resize(g, (68, int(68 * g.shape[0] / g.shape[1])), interpolation=cv2.INTER_AREA).astype(np.float32))
        sat = hsv[..., 1]
        hue = hsv[..., 0][sat > 60]
        row = dict(
            frame=i, t=round(i / 30, 3),
            luma=float(g.mean()), contrast=float(g.std()),
            p2=float(np.percentile(g, 2)), p98=float(np.percentile(g, 98)),
            dark=float((g < 40).mean()), bright=float((g > 225).mean()),
            sat=float(sat.mean()), warmth=float(r - b),
            hue=float(np.bincount(hue // 10, minlength=18).argmax() * 20) if hue.size > 50 else -1,
            sharp=float(cv2.Laplacian(g, cv2.CV_64F).var()),
            hdiff=0.0, pdiff=0.0, dx=float('nan'), dy=float('nan'), zoom=float('nan'), rot=float('nan'), track=0.0,
        )
        if prev is not None:
            row["hdiff"] = float(1 - cv2.compareHist(prev_h, hh, cv2.HISTCMP_CORREL))
            row["pdiff"] = float(cv2.absdiff(prev_g, g).mean())
            m = motion(prev_g, g, mask)
            if m:
                row.update(dx=m[0], dy=m[1], zoom=m[2], rot=m[3], track=m[4])
        rows.append(row)
        prev, prev_g, prev_h = f, g, hh

    n = len(rows)
    pd = np.array([r["pdiff"] for r in rows])
    L = 4  # compare frame i-L with i+L: catches cuts and dissolves up to ~8 frames
    D = np.zeros(n)
    for i in range(L, n - L):
        D[i] = 1 - cv2.compareHist(H[i - L], H[i + L], cv2.HISTCMP_CORREL)
    base = float(np.median(pd[1:])) if n > 1 else 0.0
    transitions = []
    i = 0
    while i < n:
        lo, hi = max(0, i - 10), min(n, i + 11)
        if D[i] > 0.45 and D[i] == D[lo:hi].max():
            # How the change is spread over the frames: a cut puts it in one step,
            # a dissolve / effect transition spreads it over several.
            w0, w1 = max(1, i - 10), min(n - 1, i + 10)
            total = float(np.abs(G[min(n - 1, i + 8)] - G[max(0, i - 8)]).mean()) + 1e-6
            steps = np.array([float(np.abs(G[j] - G[j - 1]).mean()) for j in range(w0, w1 + 1)])
            loc = np.median(steps)
            act = np.where(steps > max(0.15 * total, 2.0 * loc, 1.5))[0]
            if act.size:
                # keep the contiguous run around the strongest step
                pk = int(steps.argmax())
                a_i = b_i = pk
                while a_i - 1 in act or a_i - 2 in act:
                    a_i -= 1 if a_i - 1 in act else 2
                while b_i + 1 in act or b_i + 2 in act:
                    b_i += 1 if b_i + 1 in act else 2
                a, b = w0 + a_i, w0 + b_i
            else:
                a = b = i
            # blend fraction of each frame between the two shots (A = before, B = after)
            A, B = G[max(0, i - 10)], G[min(n - 1, i + 10)]
            BA = (B - A).ravel(); den = float(BA @ BA) + 1e-6
            alphas = [float(((G[j] - A).ravel() @ BA) / den) for j in range(max(0, i - 10), min(n, i + 11))]
            mixed = sum(1 for x in alphas if 0.12 < x < 0.88)
            span = rows[a:b + 1]
            nf = max(1, mixed) if mixed <= 14 else b - a + 1
            share = float(steps.max() / total)
            mn = min(r["luma"] for r in span)
            mx = max(r["luma"] for r in span)
            edge = min(rows[a - 1]["luma"], rows[min(n - 1, b + 1)]["luma"])
            # Structure check: same edges before/after = lighting/colour change inside one shot.
            ea, eb = G[max(0, a - 3)], G[min(n - 1, b + 3)]
            def edges(x):
                gx = cv2.Sobel(x, cv2.CV_32F, 1, 0); gy = cv2.Sobel(x, cv2.CV_32F, 0, 1)
                m = np.hypot(gx, gy); return (m - m.mean()) / (m.std() + 1e-6)
            ecorr = float((edges(ea) * edges(eb)).mean())
            if ecorr > 0.55:
                kind = "light change (same shot)"
            elif nf <= 2 and share > 0.55:
                kind = "hard cut"
            elif mn < 15 and mn < edge - 15:
                kind = "dip to black"
            elif mx > edge + 60:
                kind = "flash/white"
            else:
                kind = "dissolve/effect"
            if not transitions or a > transitions[-1]["b"] + 3:
                transitions.append(dict(a=a, b=b, peak=i, frames=nf, kind=kind, strength=round(float(D[i]), 3), step_share=round(share, 2), edge_corr=round(ecorr, 2)))
            i = max(i + 1, b + 4)
            continue
        i += 1
    light_changes = [t for t in transitions if t["kind"].startswith("light")]
    transitions = [t for t in transitions if not t["kind"].startswith("light")]
    cuts = [0] + [t["peak"] for t in transitions]
    in_tr = np.zeros(n, bool)
    for t in transitions:
        in_tr[t["a"]:t["b"] + 1] = True
    for i in range(n):
        if in_tr[i]:
            rows[i].update(dx=float("nan"), dy=float("nan"), zoom=float("nan"), rot=float("nan"))
    for i, r in enumerate(rows):
        r["cut"] = int(i in cuts[1:])
        r["in_transition"] = int(in_tr[i])

    luma = np.array([r["luma"] for r in rows])
    flashes = [i for i in range(2, n - 3)
               if luma[i] - luma[i - 2] > 25 and luma[i] - luma[min(n - 1, i + 3)] > 15]

    shots = []
    bounds = cuts + [n]
    for k in range(len(cuts)):
        a, b = bounds[k], bounds[k + 1]
        seg = rows[a:b]
        def series(key, default):
            v = np.array([r[key] for r in seg[1:]], float) if b - a > 1 else np.array([default], float)
            ok = ~np.isnan(v)
            if ok.sum() == 0:
                return np.full_like(v, default), 0.0
            v[~ok] = np.interp(np.flatnonzero(~ok), np.flatnonzero(ok), v[ok])
            return v, float(ok.mean())
        dx, cov = series("dx", 0.0)
        dy, _ = series("dy", 0.0)
        zm, _ = series("zoom", 1.0)
        rt, _ = series("rot", 0.0)
        k5 = np.ones(5) / 5
        jitter = float(np.hypot(dx - np.convolve(dx, k5, "same"), dy - np.convolve(dy, k5, "same")).std()) if dx.size > 6 else 0.0
        tot = dict(pan_x=float(dx.sum()), pan_y=float(dy.sum()), zoom=float(np.prod(zm)), rot=float(rt.sum()))
        sp = float(np.hypot(dx, dy).mean())
        dur = (b - a) / 30
        z = tot["zoom"]
        kinds = []
        if z > 1.04: kinds.append("push-in")
        if z < 0.96: kinds.append("pull-out")
        if abs(tot["pan_x"]) > 0.12 * W: kinds.append("pan-" + ("left" if tot["pan_x"] > 0 else "right"))
        if abs(tot["pan_y"]) > 0.12 * W: kinds.append("tilt-" + ("up" if tot["pan_y"] > 0 else "down"))
        if abs(tot["rot"]) > 2: kinds.append("roll")
        peak = float(np.hypot(dx, dy).max()) if dx.size else 0.0
        if peak > 15: kinds.append("whip")
        if jitter > 1.0 and cov > 0.8: kinds.append("shake")
        if not kinds: kinds.append("static/drift")
        shots.append(dict(
            idx=k, start=round(a / 30, 2), end=round(b / 30, 2), dur=round(dur, 2), frames=b - a,
            camera=kinds, speed_px_per_frame=round(sp, 2), jitter=round(jitter, 2), track_coverage=round(cov, 2), peak_speed=round(peak, 1),
            **{k2: round(v, 3) for k2, v in tot.items()},
            luma=round(float(np.mean([r["luma"] for r in seg])), 1),
            contrast=round(float(np.mean([r["contrast"] for r in seg])), 1),
            dark=round(float(np.mean([r["dark"] for r in seg])), 3),
            bright=round(float(np.mean([r["bright"] for r in seg])), 3),
            sat=round(float(np.mean([r["sat"] for r in seg])), 1),
            warmth=round(float(np.mean([r["warmth"] for r in seg])), 1),
            sharp=round(float(np.median([r["sharp"] for r in seg])), 1),
            min_sharp=round(float(np.min([r["sharp"] for r in seg])), 1),
            flashes=[round(i / 30, 2) for i in flashes if a <= i < b],
        ))

    name = os.path.splitext(os.path.basename(path))[0]
    d = os.path.join(out, name)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "frames.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        for r in rows:
            w.writerow({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()})
    with open(os.path.join(d, "shots.json"), "w") as fh:
        json.dump(shots, fh, indent=1)
    for t in transitions:
        t["t"] = round(t["peak"] / 30, 2)
    for t in light_changes:
        t["t"] = round(t["peak"] / 30, 2)
    with open(os.path.join(d, "transitions.json"), "w") as fh:
        json.dump(transitions + light_changes, fh, indent=1)
    durs = np.array([s["dur"] for s in shots])
    moving = sum(1 for s in shots if s["camera"] != ["static/drift"])
    summary = dict(
        name=name, frames=n, seconds=round(n / 30, 2), shots=len(shots),
        avg_shot=round(float(durs.mean()), 2), median_shot=round(float(np.median(durs)), 2),
        min_shot=round(float(durs.min()), 2), max_shot=round(float(durs.max()), 2),
        cuts_per_10s=round(10 * (len(shots) - 1) / (n / 30), 2),
        shots_with_camera_move=moving,
        camera_kinds={k: sum(1 for s in shots if k in s["camera"])
                      for k in sorted({c for s in shots for c in s["camera"]})},
        luma=round(float(luma.mean()), 1),
        contrast=round(float(np.mean([r["contrast"] for r in rows])), 1),
        p2=round(float(np.mean([r["p2"] for r in rows])), 1),
        p98=round(float(np.mean([r["p98"] for r in rows])), 1),
        dark=round(float(np.mean([r["dark"] for r in rows])), 3),
        bright=round(float(np.mean([r["bright"] for r in rows])), 3),
        sat=round(float(np.mean([r["sat"] for r in rows])), 1),
        warmth=round(float(np.mean([r["warmth"] for r in rows])), 1),
        flashes=len(flashes),
        light_changes=len(light_changes),
        transition_kinds={k: sum(1 for t in transitions if t["kind"] == k) for k in sorted({t["kind"] for t in transitions})},
        transition_frames_median=float(np.median([t["frames"] for t in transitions])) if transitions else 0,
    )
    with open(os.path.join(d, "summary.json"), "w") as fh:
        json.dump(summary, fh, indent=1)
    print(json.dumps(summary), flush=True)


if __name__ == "__main__":
    for v in sys.argv[2:]:
        analyze(v, sys.argv[1])
