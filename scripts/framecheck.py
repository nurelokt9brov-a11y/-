#!/usr/bin/env python3
"""Frame check: every past mistake -> a measurable test.

Usage:
  python3 scripts/framecheck.py ref  <ref_clips_dir>  -> writes scripts/framecheck_ref.json (reference ranges)
  python3 scripts/framecheck.py test <video> [--secs 5] -> prints PASS/FAIL per check vs reference

Checks (error -> test):
  frozen_start   "завязка замерла"           : % of near-still frames in first N s
  motion         "всё стоит"                 : mean abs frame difference (0-255 scale, 160px gray)
  jitter         "камера дёргается/тряска"   : % frames where global motion reverses direction (back-and-forth)
  overshoot      "выходит за рамки значений" : same as jitter on per-region motion — direction reversals in the subject area
  clip_white     "рука белеет"               : % pixels blown to pure white (min channel >= 252), captions excluded
  ink            "нет обводки"               : % of near-black ink pixels (luma < 0.09)
  detail         "пусто, мало деталей"       : % of pixels with strong edges (gradient)
  compositions   "одна картинка"             : number of distinct compositions per 5 s (1 fps thumbnails, big change)
  saturation / brightness                     : mean HSV saturation / luma
"""
import sys, json, os, subprocess
import numpy as np

W = 160  # analysis width
HERE = os.path.dirname(os.path.abspath(__file__))
REF_JSON = os.path.join(HERE, "framecheck_ref.json")


def frames(path, secs, width=W):
    probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", path], capture_output=True, text=True).stdout.strip().split(",")
    w0, h0 = int(probe[0]), int(probe[1])
    h = int(round(h0 * width / w0 / 2) * 2)
    cmd = ["ffmpeg", "-nostdin", "-loglevel", "error", "-t", str(secs), "-i", path, "-vf", f"fps=30,scale={width}:{h}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(cmd, capture_output=True).stdout
    n = len(raw) // (width * h * 3)
    return np.frombuffer(raw[: n * width * h * 3], np.uint8).reshape(n, h, width, 3).astype(np.float32)


def luma(a):
    return 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]


def shift(a, b):
    """global translation between two gray frames via phase correlation (subpixel-ish)."""
    A = np.fft.fft2(a - a.mean()); B = np.fft.fft2(b - b.mean())
    R = A * np.conj(B); R /= np.abs(R) + 1e-6
    r = np.real(np.fft.ifft2(R))
    y, x = np.unravel_index(np.argmax(r), r.shape)
    h, w = r.shape
    if y > h // 2: y -= h
    if x > w // 2: x -= w
    return float(x), float(y)


def reversals(v, thr=0.75):
    """% of steps where motion flips direction while both sides are significant (back-and-forth shake)."""
    if len(v) < 3: return 0.0
    c = 0; n = 0
    for i in range(1, len(v)):
        a, b = v[i - 1], v[i]
        if np.linalg.norm(a) > thr and np.linalg.norm(b) > thr:
            n += 1
            if np.dot(a, b) < 0: c += 1
    return 100.0 * c / max(1, len(v) - 1)


def caption_mask(f):
    # white caption text with thick black stroke sits in the middle band; exclude rows 55-72 % from white-clip test
    h = f.shape[0]; m = np.ones(f.shape[:2], bool); m[int(h * 0.55): int(h * 0.72), :] = False; return m


def measure(path, secs=5.0):
    F = frames(path, secs)
    n = len(F)
    G = luma(F)
    d = np.abs(np.diff(G, axis=0)).mean(axis=(1, 2))
    # global motion (camera) and subject-centre motion
    sh = [shift(G[i], G[i + 1]) for i in range(n - 1)]
    hh, ww = G.shape[1:]
    # local blocks (3x4 grid): catches a body/cloth swinging past its pose and back, invisible to global shift
    bh, bw = hh // 4, ww // 3
    blocks = [(slice(r * bh, (r + 1) * bh), slice(c * bw, (c + 1) * bw)) for r in range(4) for c in range(3)]
    over = []
    for (ry, rx) in blocks:
        v = [shift(G[i][ry, rx], G[i + 1][ry, rx]) for i in range(n - 1)]
        over.append(reversals(v, thr=0.5))
    # jerk: spikes in motion energy (sudden starts/stops) relative to average motion
    dd = np.abs(np.diff(d, 2)) if len(d) > 3 else np.zeros(1)
    spikes = float((dd > np.maximum(1.0, 3 * np.median(dd) + 0.3)).mean() * 100)
    # per-frame image stats (every 5th frame)
    S = F[::5] / 255.0
    mx = S.max(-1); mn = S.min(-1)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    L = luma(S)
    cm = caption_mask(S[0])
    clip = np.mean([((s.min(-1) >= 252 / 255) & cm).sum() / cm.sum() for s in S]) * 100
    gy, gx = np.gradient(L, axis=(1, 2))
    edge = (np.hypot(gx, gy) > 0.08).mean() * 100
    # compositions: 1 fps thumbnails, count big changes vs previous kept composition
    T = [np.asarray(G[i][::8, ::8]) for i in range(0, n, 30)]
    comp = 1; ref = T[0]
    for t in T[1:]:
        if np.abs(t - ref).mean() > 22: comp += 1; ref = t
    return {
        "frozen_start": float((d < 0.6).mean() * 100),
        "motion": float(d.mean()),
        "jitter": reversals(sh),
        "overshoot": float(np.mean(over)),
        "jerk": spikes,
        "clip_white": float(clip),
        "ink": float((L < 0.09).mean() * 100),
        "detail": float(edge),
        "compositions": float(comp * 5.0 / max(secs, n / 30)),
        "saturation": float(sat.mean() * 100),
        "brightness": float(L.mean() * 100),
    }


# which side is "bad" for each metric
BAD = {"frozen_start": "high", "motion": "low", "jitter": "high", "overshoot": "high", "jerk": "high", "clip_white": "high", "ink": "low", "detail": "low", "compositions": "low", "saturation": "out", "brightness": "out"}
LABEL = {
    "frozen_start": ("Замершие кадры, %", "«завязка замерла»"),
    "motion": ("Движение в кадре", "«все стоят, камера тоже»"),
    "jitter": ("Тряска камеры (развороты), %", "«камера дёргается»"),
    "overshoot": ("Перелёт и откат (по участкам), %", "«выходит за рамки значений»"),
    "jerk": ("Рывки скорости, % кадров", "«тряска вместо игры»"),
    "clip_white": ("Пересвет в чисто белый, %", "«рука белеет»"),
    "ink": ("Чёрная обводка, % пикселей", "«нет обводки»"),
    "detail": ("Плотность деталей, %", "«пусто, мало деталей»"),
    "compositions": ("Композиций за 5 с", "«одна картинка»"),
    "saturation": ("Насыщенность", "«блёкло»"),
    "brightness": ("Яркость", "—"),
}


def verdict(k, v, r):
    lo, hi = r["p10"], r["p90"]
    b = BAD[k]
    if b == "high": return v <= hi
    if b == "low": return v >= lo
    return lo <= v <= hi


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "ref":
        d = sys.argv[2]
        names = sys.argv[3].split(",")
        rows = {nm: measure(os.path.join(d, nm + ".mp4")) for nm in names}
        ref = {}
        for k in BAD:
            vals = np.array([rows[nm][k] for nm in names])
            ref[k] = {"p10": float(np.percentile(vals, 10)), "median": float(np.median(vals)), "p90": float(np.percentile(vals, 90))}
        json.dump({"clips": rows, "ref": ref}, open(REF_JSON, "w"), indent=1, ensure_ascii=False)
        for k in BAD: print(f"{k:14s} p10={ref[k]['p10']:7.2f} med={ref[k]['median']:7.2f} p90={ref[k]['p90']:7.2f}")
    else:
        path = sys.argv[2]
        secs = float(sys.argv[sys.argv.index("--secs") + 1]) if "--secs" in sys.argv else 5.0
        ref = json.load(open(REF_JSON))["ref"]
        m = measure(path, secs)
        ok_all = True
        for k in BAD:
            ok = verdict(k, m[k], ref[k]); ok_all &= ok
            print(f"{'PASS' if ok else 'FAIL'}  {k:14s} ours={m[k]:7.2f}  theirs p10..p90={ref[k]['p10']:.2f}..{ref[k]['p90']:.2f} (med {ref[k]['median']:.2f})")
        print(json.dumps(m))
        sys.exit(0 if ok_all else 1)
