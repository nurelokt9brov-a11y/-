"""python3 p5_edit.py <scratch> <out.mp4> [set,set] : puts the drawings of the sets one after another at 30 pictures a second (calm scenes hold each drawing twice) with their own sounds; says what is missing"""
import sys, os, subprocess
SP, OUT = sys.argv[1:3]; SETS = (sys.argv[3] if len(sys.argv) > 3 else "city,out,giant,top").split(","); DIR = dict(city="a_city", out="a_out", giant="f_anim", top="a_top"); L, W, miss = [], [], 0
for s in SETS:
    w = "%s/%s.wav" % (SP, s); n = int(round(float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", w])) * 30)); have = {int(f[:4]) for f in os.listdir("%s/%s" % (SP, DIR[s])) if f[:4].isdigit() and f.endswith(".png")}; last = min(have)
    for f in range(n):
        if f in have: last = f
        elif f - last > 1: miss += 1; miss < 12 and print("MISSING", s, f)
        L.append("file '%s/%s/%04d.png'\nduration 0.0333333" % (SP, DIR[s], last))
    W += ["-t", "%.5f" % (n / 30), "-i", w]
# one steady gain for the whole film: a leveller would lift the silence before the blows and flatten them
e = subprocess.run(["ffmpeg", "-hide_banner", *W, "-filter_complex", "".join("[%d:a]" % i for i in range(len(SETS))) + "concat=n=%d:v=0:a=1,ebur128" % len(SETS), "-f", "null", "-"], capture_output=True).stderr.decode(); gain = (-12.5 if len(L) < 600 else -14) - float(e.rsplit("I:", 1)[1].split()[0])
open(SP + "/edit.txt", "w").write("\n".join(L) + "\n"); k = len(SETS); fc = "".join("[%d:a]aresample=48000,apad,atrim=0:%.5f[a%d];" % (i + 1, float(W[4 * i + 1]), i) for i in range(k)) + "".join("[a%d]" % i for i in range(k)) + "concat=n=%d:v=0:a=1,volume=%.2fdB,alimiter=limit=.87:level=0[a]" % (k, gain)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", SP + "/edit.txt", *W, "-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-r", "30", "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-t", "%.4f" % (len(L) / 30), "-movflags", "+faststart", OUT], check=True); print("DONE", OUT, len(L) / 30, "s, missing", miss)
