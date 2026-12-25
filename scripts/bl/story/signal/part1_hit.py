"""python3 part1_hit.py <part1.mp4> <sfx dir> <work dir> <out.mp4> : the mighty blow laid over the finished part 1 (picture and sound)"""
import sys, os, subprocess, shutil
import numpy as np
from PIL import Image, ImageFilter
import hits
SRC, SFX, WD, OUT = sys.argv[1:5]; HIT, FPS = 46, 30; D = WD + "/p1hit"; os.makedirs(D, exist_ok=True); A_, B_ = HIT - 16, HIT + 60
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-vf", "select='between(n,%d,%d)'" % (A_, B_), "-vsync", "0", "-start_number", str(A_), D + "/s%05d.png"], check=True)
ink = Image.open(D + "/s%05d.png" % HIT).convert("RGB"); a = np.asarray(ink.filter(ImageFilter.GaussianBlur(1))).astype(int); from scipy import ndimage as nd
white = (a.min(-1) > 232); dark = a.max(-1) < 92; W, H = ink.size; X, Y = np.meshgrid(np.arange(W) / W, np.arange(H) / H)
def biggest(m, box):
    m = nd.binary_opening(m & (X > box[0]) & (X < box[1]), iterations=6); L, n = nd.label(m); s = nd.sum(m, L, range(1, n + 1)); m = np.isin(L, [k + 1 for k in range(n) if s[k] > 900]); q = np.pad(m, 12, mode="edge"); return nd.binary_fill_holes(nd.binary_closing(nd.binary_dilation(q, iterations=2), iterations=8))[12:-12, 12:-12]
fig = biggest(white, (.10, .45)) | biggest(dark, (.40, .90)); hd = (X > .525) & (X < .605) & (Y < .165); q_ = np.pad(nd.binary_opening(dark & hd, iterations=1), 24, mode="edge"); fig = fig | (nd.binary_opening(nd.binary_fill_holes(nd.binary_closing(q_, iterations=12)), iterations=7)[24:-24, 24:-24] & hd); figs = Image.fromarray((fig * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5)); figs.save(D + "/mask.png")
def one(i):
    if os.path.exists(D + "/o%05d.png" % i):                                 # drawn by an earlier run
        return
    im = Image.open(D + "/s%05d.png" % i).convert("RGB"); t = i / FPS; u = (i - HIT) / FPS; ev = hits.EV["1"][0]
    if 0 <= u < hits.INK - .001:
        o = ink
    else:
        cx, cy = (ev[4], ev[5]) if i < 68 else (.44, .64); o = hits.mighty(im, u, ev[1], cx, cy, ev[3], 15, figs) if -hits.PRE < u + 1e-6 < hits.TAIL else im
    if u >= 0:
        k, hits.near = hits.near, lambda *a: None; o = hits.shot(o, "1", t); hits.near = k
    o.save(D + "/o%05d.png" % i)
AF = "aresample=192000,alimiter=limit=.74:level=false:attack=4:release=80,aresample=48000"
AAC = ["-c:a", "aac", "-b:a", "320k", "-aac_coder", "fast", "-aac_tns", "0", "-aac_is", "0", "-aac_ms", "0"]


if __name__ == "__main__":
    from multiprocessing import Pool
    if not os.environ.get("SOUND_ONLY"):
        with Pool(2) as p:
            p.map(one, range(A_, B_ + 1))
    import scipy.io.wavfile as wf
    snd = """import sys\nsys.argv = ['p2_mix.py', %r, %r, %r]\n__file__ = %r\nsrc = open(__file__).read().split('# the blows end here')[0]\nexec(src.replace('47.0667', '55.4667'))\nmight(%r, 1.0)\nimport numpy as np\nnp.save(%r, np.stack([L + HB[0], R + HB[1]], 1))""" % (os.path.dirname(SRC) + "/../vo_power0/narr1.mp3", SFX, D + "/x.wav", os.path.join(os.path.dirname(os.path.abspath(__file__)), "p2_mix.py"), HIT / FPS, D + "/fx.npy"); open(D + "/snd.py", "w").write(snd); subprocess.run([sys.executable, D + "/snd.py"], check=True, cwd=os.path.dirname(os.path.abspath(__file__)))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-ac", "2", "-ar", "48000", D + "/in.wav"], check=True); sr, w = wf.read(D + "/in.wav"); w = w.astype(float) / 32768; fx = np.load(D + "/fx.npy"); n = min(len(w), len(fx)); t = np.arange(n) / sr; duck = 1 - .55 * np.clip((t - HIT / FPS + .02) / .02, 0, 1) * np.clip((HIT / FPS + .5 - t) / .35, 0, 1); m = w.copy(); vo = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.dirname(os.path.abspath(__file__)) + "/../../../../out/vo_power0/narr1.mp3", "-ac", "1", "-ar", "48000", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).astype(float); vo = np.pad(vo[:n], (0, max(0, n - len(vo)))); vo *= .16 / np.sqrt((vo[np.abs(vo) > .02] ** 2).mean())
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    from blow_sound import push
    f_ = push(fx[:n] * .85 + vo[:, None], [(HIT / FPS, 1.0)], .84, voice=vo) - vo[:, None]; m[:n] = w[:n] * duck[:, None] + f_                                # the roar steps back under the words
    pk = maximum_filter1d(np.abs(m).max(1), 960); m *= uniform_filter1d(np.minimum(1, .84 / np.maximum(pk, 1e-6)), 960)[:, None]; wf.write(D + "/out.wav", sr, (m * 32767).astype(np.int16))
    if os.environ.get("SOUND_ONLY"):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", OUT, "-i", D + "/out.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", AF] + AAC + ["-movflags", "+faststart", "-shortest", OUT + ".new.mp4"], check=True); os.replace(OUT + ".new.mp4", OUT); print("OK sound", OUT); sys.exit()
    L = WD + "/p1h"; shutil.rmtree(L, ignore_errors=True); os.makedirs(L); N_ = len(os.listdir(WD + "/p1"))          # the drawings themselves (part1.sh left them in <work>/p1), the blow in their middle
    for i in range(N_):
        os.symlink(D + "/o%05d.png" % i if A_ <= i <= B_ else os.path.realpath(WD + "/p1/%05d.png" % i), L + "/%05d.png" % i)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "30", "-i", L + "/%05d.png", "-i", D + "/out.wav", "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-threads", "3", "-pix_fmt", "yuv420p", "-af", AF] + AAC + ["-movflags", "+faststart", "-shortest", OUT], check=True); print("OK", OUT)
