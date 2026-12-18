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
    # v2: cold-open hook (radio voice over the hero), title card, story re-cut without the grey fog shot
    "intro2": dict(
        dur=50.7,
        edl=[(1.1, 37.2, 38.3, 0), (1.0, 39.0, 40.0, 0), (1.2, 40.9, 42.1, 0), (0.4, 42.7, 43.1, 0), (2.0, None, None, 0),
             (6.2, 1.0, 7.2, 0), (3.6, 7.2, 10.8, 0), (4.75, 10.8, 15.55, 0), (2.5, 18.0, 20.5, 0), (0.9, 20.5, 21.4, 0),
             (2.4, 21.4, 23.8, 0), (3.4, 10.8, 7.4, 1), (21.25, 24.75, 46.0, 0)],
        dips=[20.25, 32.9],
        hud=[(6.1, 11.3, "YEAR 2197", "THE LAST CITY ON EARTH"), (33.2, 35.1, "02:17 AM", "COMMUNICATION STATION 7"),
             (35.9, 38.7, "SIGNAL DETECTED", "SOURCE: BEYOND THE WALL")],
        title=(3.75, 5.6, "THE SIGNAL", "BEYOND THE WALL"),
        grain=1.2, fade_in=0.15, fade_out=(49.7, 50.7)),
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


FT1, FT2 = ImageFont.truetype(FB, 120), ImageFont.truetype(FB, 64)


def title(im, t):
    if "title" not in cfg:
        return im
    a, b, l1, l2 = cfg["title"]
    if not (a <= t < b):
        return im
    k = min(1.0, (t - a) / 0.35, (b - t) / 0.35)
    d = ImageDraw.Draw(im)
    for txt, f, y, c in ((l1, FT1, 400, (235, 240, 255)), (l2, FT2, 560, (220, 40, 30))):
        w = d.textlength(txt, font=f)
        d.text(((W_ - w) / 2, y), txt, font=f, fill=tuple(int(v * k) for v in c))
    return im


def src_of(i):
    """Output frame -> (source frame index or None for black, mirror flag)."""
    if "edl" not in cfg:
        return i, 0
    t = i / FPS
    for dur, a, b, mir in cfg["edl"]:
        if t < dur - 1e-6:
            if a is None:
                return None, 0
            return int(round((a + (b - a) * t / dur) * FPS)), mir
        t -= dur
    return None, 0


def main():
    files = sorted(f for f in os.listdir(src) if f.startswith("f_") and f.endswith(".png"))
    n = int(round(cfg["dur"] * FPS))
    have = {int(f[2:6]) for f in files}
    need = {src_of(i)[0] for i in range(n)} - {None}
    missing = sorted(j for j in need if j not in have)
    if missing:
        print("MISSING", len(missing), missing[:10])
        sys.exit(1)
    tmp = out + "_frames"
    os.makedirs(tmp, exist_ok=True)
    rnd = np.random.default_rng(3)
    for i in range(n):
        t = i / FPS
        j, mir = src_of(i)
        if j is None:
            im = Image.new("RGB", (W_, H_))
        else:
            im = Image.open(os.path.join(src, "f_%04d.png" % min(j, max(have)))).convert("RGB")
            if im.size != (W_, H_):
                im = im.resize((W_, H_), Image.LANCZOS)
            if mir:
                im = im.transpose(Image.FLIP_LEFT_RIGHT)
        a = np.asarray(im).astype(np.float32)
        a *= vig
        a += rnd.normal(0, cfg.get("grain", 3.2), (H_ // 2, W_ // 2, 1)).repeat(2, 0).repeat(2, 1)  # soft film grain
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
        im = title(hud(im, t), t)
        im.save(os.path.join(tmp, "g_%04d.jpg" % i), quality=95)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(tmp, "g_%04d.jpg"), "-i", audio,
                    "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k",
                    "-shortest", "-movflags", "+faststart", out], check=True)
    print("wrote", out)


main()
