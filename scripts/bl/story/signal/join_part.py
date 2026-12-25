"""python3 join_part.py <2|3|4> <scratch> <sound.wav> <out.mp4> : all drawings of a part in their order (15 a second, shown twice), with sound; stops if one is missing or broken"""
import sys, os, glob, subprocess
from PIL import Image
P, SP, WAV, OUT = sys.argv[1:5]; F = {}
for p in glob.glob("%s/fr_p%s_*/[0-9]*.png" % (SP, P)):
    b = os.path.basename(p)[:-4]
    if b.isdigit():
        F.setdefault(int(b), []).append(p)
n = {"2": 706, "3": 817, "4": 684}[P]; miss = [i for i in range(n) if i not in F]; twice = [i for i in F if len(F[i]) > 1]
if miss or twice:
    sys.exit("MISSING %d: %s  TWICE %s" % (len(miss), miss[:40], twice[:20]))
for i in range(n):
    Image.open(F[i][0]).verify()
L = SP + "/film%s.txt" % P; open(L, "w").write("".join("file '%s'\nduration 0.0666666667\n" % F[i][0] for i in range(n)) + "file '%s'\n" % F[n - 1][0])
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", L, "-i", WAV, "-map", "0:v", "-map", "1:a", "-vf", "fps=30,scale=1920:1080:flags=lanczos,format=yuv420p", "-frames:v", str(n * 2), "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-threads", "2", "-af", "apad", "-t", "%.4f" % (n / 15), "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", OUT], check=True); print("FILM", OUT, n)
