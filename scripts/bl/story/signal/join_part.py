"""python3 join_part.py <2|3|4> <scratch> <sound.wav> <out.mp4> : all drawings of a part in their order (15 a second, shown twice), with sound; stops if one is missing or broken"""
import sys, os, glob, subprocess, shutil, math, hits
from multiprocessing import Pool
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
D = SP + "/hits%s" % P; shutil.rmtree(D, ignore_errors=True); os.makedirs(D)


def one(i):
    p = F[i // 2][0]
    m = hits.near(P, i / 30)
    if hits.state(P, i / 30)[0] <= 0 and not m and not hits.rushing(P, i / 30):
        return p
    if m and -1e-6 < i / 30 - m[0] < hits.FIRE:                                            # the impact pictures are drawn from the last moment before it
        p = F[max(0, math.ceil(m[0] * 15 - 1e-6) - 1)][0]
    o = "%s/%05d.jpg" % (D, i); im = Image.open(p).convert("RGB"); fg = "%s/fig/%s_%04d.png" % (SP, P, max(0, math.ceil(m[0] * 15 - 1e-6) - 1)) if m else ""; hits.shot(im, P, i / 30, Image.open(fg).convert("L").resize(im.size) if fg and os.path.exists(fg) else None).save(o, quality=96, subsampling=0); return o


with Pool(3) as pool:
    G = pool.map(one, range(n * 2), chunksize=8)
L = SP + "/film%s" % P; shutil.rmtree(L, ignore_errors=True); os.makedirs(L)
for i, p in enumerate(G):                                                    # one kind of picture for ffmpeg: jpg copies would lose colour, so links with one name each
    os.symlink(p, "%s/%05d%s" % (L, i, os.path.splitext(p)[1]))
open(L + ".txt", "w").write("".join("file '%s/%05d%s'\nduration 0.0333333333\n" % (L, i, os.path.splitext(p)[1]) for i, p in enumerate(G))); L += ".txt"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", L, "-i", WAV, "-map", "0:v", "-map", "1:a", "-vf", "fps=30,scale=1920:1080:flags=lanczos,format=yuv420p", "-frames:v", str(n * 2), "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-threads", "2", "-af", "aresample=192000,alimiter=limit=.74:level=false:attack=4:release=80,aresample=48000,apad", "-t", "%.4f" % (n / 15), "-c:a", "aac", "-b:a", "320k", "-aac_coder", "fast", "-aac_tns", "0", "-aac_is", "0", "-aac_ms", "0", "-ar", "48000", "-movflags", "+faststart", OUT], check=True); print("FILM", OUT, n)
