"""Assemble a chapter: frames rendered on twos (missing odd frames repeat the previous one), black shots, chapter card,
end card, vignette + light grain, short fades, mux the chapter soundtrack.
usage: python3 assemble_ch.py <chapter> <audio.wav> <out.mp4>
"""
import sys, os, json, subprocess
from PIL import Image, ImageDraw, ImageFont
import numpy as np

FPS = 24
ch, audio, out = sys.argv[1:4]
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
src = os.path.join(ROOT, "out", "signal", ch)
meta = json.load(open(os.path.join(src, "meta.json")))
W_, H_ = 1920, 1080
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
F1, F2, FE = ImageFont.truetype(FB, 30), ImageFont.truetype(FB, 72), ImageFont.truetype(FB, 96)
yy, xx = np.mgrid[0:H_, 0:W_]
vig = 1 - 0.34 * (((xx - W_ / 2) / (W_ / 2)) ** 2 + ((yy - H_ / 2) / (H_ / 2)) ** 2) ** 1.3
vig = np.clip(vig, 0.5, 1)[..., None]


def card(im, t):
    for t0, txt in meta["titles"]:
        a, b = t0 + 0.3, t0 + 3.0
        if not (a <= t < b):
            continue
        top, big = txt.split("|")
        d = ImageDraw.Draw(im)
        k = min(1.0, (t - a) / 0.25, (b - t) / 0.4)
        n = int((t - a) * 26)
        x, y = 110, 800
        c1 = tuple(int(v * k) for v in (220, 40, 30))
        c2 = tuple(int(v * k) for v in (240, 244, 255))
        d.rectangle([x, y - 16, x + int(80 * min(1, (t - a) * 3)), y - 11], fill=c1)
        d.text((x + 3, y + 3), top, font=F1, fill=(0, 0, 0))
        d.text((x, y), top, font=F1, fill=c1)
        d.text((x + 3, y + 48), big[:n], font=F2, fill=(0, 0, 0))
        d.text((x, y + 45), big[:n], font=F2, fill=c2)
    return im


def endcard(im, t):
    for a, b in meta["black"]:
        if a <= t < b:
            d = ImageDraw.Draw(im)
            txt = "TO BE CONTINUED..."
            n = int((t - a - 0.4) * 14)
            if n > 0:
                w = d.textlength(txt, font=FE)
                d.text(((W_ - w) / 2, 480), txt[:n], font=FE, fill=(235, 240, 255))
    return im


def is_black(t):
    return any(a <= t < b for a, b in meta["black"])


def main():
    n = int(round(meta["dur"] * FPS))
    tmp = out + "_frames"
    os.makedirs(tmp, exist_ok=True)
    rnd = np.random.default_rng(5)
    last = None
    miss = 0
    for i in range(n):
        t = i / FPS
        if is_black(t):
            im = Image.new("RGB", (W_, H_))
        else:
            p = None
            for j in (i, i - 1, i - 2):
                q = os.path.join(src, "f_%04d.png" % j)
                if j >= 0 and os.path.exists(q):
                    p = q
                    break
            if p is None:
                miss += 1
                im = last.copy() if last is not None else Image.new("RGB", (W_, H_))
            else:
                im = Image.open(p).convert("RGB")
                if im.size != (W_, H_):
                    im = im.resize((W_, H_), Image.LANCZOS)
            last = im
        a = np.asarray(im).astype(np.float32) * vig
        a += rnd.normal(0, 1.2, (H_ // 2, W_ // 2, 1)).repeat(2, 0).repeat(2, 1)
        k = min(1.0, t / 0.25, (meta["dur"] - t) / 0.25)
        a *= max(0.0, k)
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
        im = endcard(card(im, t), t)
        im.save(os.path.join(tmp, "g_%04d.jpg" % i), quality=93)
    if miss:
        print("WARNING missing frames:", miss)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(tmp, "g_%04d.jpg"), "-i", audio,
                    "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k",
                    "-shortest", "-movflags", "+faststart", out], check=True)
    print("wrote", out)


main()
