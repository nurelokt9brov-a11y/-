"""Assemble a chapter: upscale frames to 1920x1080, film grade (vignette + grain), dips at big transitions,
typewriter HUD captions, fade in/out, mux the soundtrack.
usage: python3 assemble.py <chapter> <frames_dir> <audio.wav> <out.mp4>      chapter: intro
"""
import sys, os, subprocess, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

FPS = 24
CH = {
    "intro": dict(
        dur=46.0,
        dips=[15.6, 28.2],
        hud=[(1.4, 6.6, "YEAR 2197", "THE LAST CITY ON EARTH"), (28.5, 30.4, "02:17 AM", "COMMUNICATION STATION 7"),
             (31.2, 34.0, "SIGNAL DETECTED", "SOURCE: BEYOND THE WALL")],
        fade_in=0.8, fade_out=(45.0, 46.0)),
}
chapter, src, audio, out = sys.argv[1:5]
cfg = CH[chapter]
W_, H_ = 1920, 1080
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
F1, F2 = ImageFont.truetype(FB, 54), ImageFont.truetype(FB, 26)

yy, xx = np.mgrid[0:H_, 0:W_]
vig = 1 - 0.38 * (((xx - W_ / 2) / (W_ / 2)) ** 2 + ((yy - H_ / 2) / (H_ / 2)) ** 2) ** 1.3
vig = np.clip(vig, 0.45, 1)[..., None]


def hud(im, t):
    for a, b, big, small in cfg["hud"]:
        if not (a <= t < b):
            continue
        d = ImageDraw.Draw(im)
        n1 = int((t - a) * 22)
        n2 = max(0, int((t - a - len(big) / 22 - 0.2) * 30))
        alpha = min(1.0, (b - t) / 0.3)
        col = tuple(int(c * alpha) for c in (235, 240, 255))
        cur = "_" if int(t * 3) % 2 == 0 else ""
        x, y = 110, 820
        for dx, dy, c in ((3, 3, (0, 0, 0)), (0, 0, col)):
            d.text((x + dx, y + dy), big[:n1] + (cur if n1 < len(big) else ""), font=F1, fill=c)
            if n2:
                d.text((x + dx, y + 72 + dy), small[:n2], font=F2, fill=c if c != col else tuple(int(v * 0.8) for v in col))
        d.rectangle([x, y - 14, x + 60 * min(1, (t - a) * 3), y - 10], fill=(220, 40, 30))
    return im


def main():
    files = sorted(f for f in os.listdir(src) if f.startswith("f_") and f.endswith(".png"))
    n = int(round(cfg["dur"] * FPS))
    have = {int(f[2:6]) for f in files}
    missing = [i for i in range(n) if i not in have]
    if missing:
        print("MISSING", len(missing), missing[:10])
        sys.exit(1)
    tmp = out + "_frames"
    os.makedirs(tmp, exist_ok=True)
    rnd = np.random.default_rng(3)
    for i in range(n):
        t = i / FPS
        im = Image.open(os.path.join(src, "f_%04d.png" % i)).convert("RGB")
        if im.size != (W_, H_):
            im = im.resize((W_, H_), Image.LANCZOS)
        a = np.asarray(im).astype(np.float32)
        a *= vig
        a += rnd.normal(0, 3.2, (H_ // 2, W_ // 2, 1)).repeat(2, 0).repeat(2, 1)  # soft film grain
        k = 1.0
        for c in cfg["dips"]:
            if abs(t - c) < 0.25:
                k = min(k, abs(t - c) / 0.25)
        if t < cfg["fade_in"]:
            k = min(k, t / cfg["fade_in"])
        fa, fb = cfg["fade_out"]
        if t >= fa:
            k = min(k, max(0.0, (fb - t) / (fb - fa)))
        a *= k
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
        im = hud(im, t)
        im.save(os.path.join(tmp, "g_%04d.jpg" % i), quality=95)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(tmp, "g_%04d.jpg"), "-i", audio,
                    "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k",
                    "-shortest", "-movflags", "+faststart", out], check=True)
    print("wrote", out)


main()
