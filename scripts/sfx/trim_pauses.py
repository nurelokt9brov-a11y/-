"""Shorten every pause in a voice file to ~0.1 s. usage: trim_pauses.py in.mp3 out.wav"""
import re, subprocess, sys
src, dst = sys.argv[1], sys.argv[2]
log = subprocess.run(["ffmpeg", "-i", src, "-af", "silencedetect=noise=-35dB:d=0.12", "-f", "null", "-"], capture_output=True, text=True).stderr
st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src], capture_output=True, text=True).stdout)
keep, t = [], 0.0
for a, b in zip(st, en):
    a2, b2 = a + 0.05, b - 0.05
    if b2 > a2: keep.append((t, a2)); t = b2
keep.append((t, dur)); keep = [(a, b) for a, b in keep if b - a > 0.02]
f = "".join(f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.008,afade=t=out:st={max(0,b-a-0.008):.3f}:d=0.008[s{i}];" for i, (a, b) in enumerate(keep))
f += "".join(f"[s{i}]" for i in range(len(keep))) + f"concat=n={len(keep)}:v=0:a=1[o]"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-filter_complex", f, "-map", "[o]", "-ar", "48000", dst], check=True)
print(len(keep), "pieces", dur, "->", subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", dst], capture_output=True, text=True).stdout.strip())
