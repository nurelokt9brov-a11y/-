"""Aggregate per-video analysis into one table.

Screen recordings: the last shot is the iOS control centre and 06 starts with an
app menu, so those ranges are excluded; the first and last remaining shots of a
recording are cut off by the recording, so they are left out of shot-length stats.
usage: aggregate_shorts.py <analysis_dir> > table.json
"""
import csv, glob, json, os, sys
import numpy as np

an = sys.argv[1]
TRIM_START = {"06_screenrec_tree_beside_road": 1.2}
out = []
for d in sorted(glob.glob(os.path.join(an, "*/"))):
    name = os.path.basename(d.rstrip("/"))
    rec = "screenrec" in name
    rows = list(csv.DictReader(open(d + "frames.csv")))
    shots = json.load(open(d + "shots.json"))
    trs = json.load(open(d + "transitions.json"))
    t0 = TRIM_START.get(name, 0.0)
    t1 = shots[-1]["start"] if rec else 1e9
    fr = [r for r in rows if t0 <= float(r["t"]) < t1]
    sh = [s for s in shots if s["start"] >= t0 and s["start"] < t1]
    full = sh[1:-1] if rec else sh
    tr = [t for t in trs if t0 < t["t"] < t1]
    f = lambda k: np.array([float(r[k]) for r in fr])
    durs = np.array([s["dur"] for s in full])
    secs = len(fr) / 30
    moves = {}
    for s in full:
        for c in s["camera"]:
            moves[c] = moves.get(c, 0) + 1
    real_tr = [t for t in tr if not t["kind"].startswith("light")]
    luma = f("luma")
    out.append(dict(
        name=name, source="screen recording" if rec else "original file",
        seconds=round(secs, 1), shots=len(sh),
        shot_len_avg=round(float(durs.mean()), 2), shot_len_median=round(float(np.median(durs)), 2),
        shot_len_p10=round(float(np.percentile(durs, 10)), 2), shot_len_p90=round(float(np.percentile(durs, 90)), 2),
        cuts_per_10s=round(10 * len(real_tr) / secs, 2),
        transitions={k: sum(1 for t in real_tr if t["kind"] == k) for k in sorted({t["kind"] for t in real_tr})},
        dissolve_frames_median=float(np.median([t["frames"] for t in real_tr if t["kind"] == "dissolve/effect"] or [0])),
        light_changes=sum(1 for t in tr if t["kind"].startswith("light")),
        shots_moving_pct=round(100 * sum(1 for s in full if s["camera"] != ["static/drift"]) / max(1, len(full))),
        push_in_pct=round(100 * moves.get("push-in", 0) / max(1, len(full))),
        pull_out_pct=round(100 * moves.get("pull-out", 0) / max(1, len(full))),
        pan_pct=round(100 * (moves.get("pan-left", 0) + moves.get("pan-right", 0)) / max(1, len(full))),
        tilt_pct=round(100 * (moves.get("tilt-up", 0) + moves.get("tilt-down", 0)) / max(1, len(full))),
        shake_pct=round(100 * moves.get("shake", 0) / max(1, len(full))),
        whip_pct=round(100 * moves.get("whip", 0) / max(1, len(full))),
        roll_pct=round(100 * moves.get("roll", 0) / max(1, len(full))),
        cam_speed_median=round(float(np.median([s["speed_px_per_frame"] for s in full])), 2),
        zoom_per_shot_median=round(float(np.median([s["zoom"] for s in full])), 3),
        zoom_rate_per_s_median=round(float(np.median([abs(np.log(s["zoom"])) / max(s["dur"], 0.1) for s in full])), 3),
        luma=round(float(luma.mean()), 1), luma_shot_range=[round(float(np.percentile([s["luma"] for s in full], q)), 1) for q in (10, 90)],
        contrast=round(float(f("contrast").mean()), 1),
        black_p2=round(float(f("p2").mean()), 1), white_p98=round(float(f("p98").mean()), 1),
        dark_pct=round(100 * float(f("dark").mean()), 1), clipped_pct=round(100 * float(f("bright").mean()), 2),
        saturation=round(float(f("sat").mean()), 1), warmth=round(float(f("warmth").mean()), 1),
        flashes=sum(1 for s in sh for x in s["flashes"]),
    ))
json.dump(out, sys.stdout, indent=1)
