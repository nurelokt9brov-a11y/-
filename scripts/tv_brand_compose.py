"""Compose TopVerse avatar (800x800) and banner (2560x1440, safe strip 1546x423) from tv_brand.py renders.

Usage: python3 -I scripts/tv_brand_compose.py <render_dir> <out_dir>
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

SRC, OUT = sys.argv[1], sys.argv[2]
INTER = "/usr/share/fonts/opentype/inter/Inter-%s.otf"


def bright(im, gain=1.3, sat=1.2, gamma=1.0, warm=0.0, contrast=0.0):
    im = im.convert("RGBA")
    a = im.getchannel("A")
    x = np.asarray(im.convert("RGB")).astype(np.float32) / 255
    x = 1 - np.exp(-1.15 * gain * x ** gamma)  # lifts mids, soft shoulder keeps highlights
    x /= 1 - np.exp(-1.15 * gain)
    x = np.clip(x, 0, 1)
    x = x * (1 - contrast) + contrast * x * x * (3 - 2 * x)  # S-curve
    x = x * np.array([1 + warm, 1, 1 - 1.6 * warm], np.float32)
    out = ImageEnhance.Color(Image.fromarray((np.clip(x, 0, 1) * 255).astype(np.uint8))).enhance(sat).convert("RGBA")
    out.putalpha(a)
    return out


def outlined(im, w, rgb=(255, 255, 255)):
    """White sticker outline + soft shadow."""
    a = im.getchannel("A")
    big = a.filter(ImageFilter.GaussianBlur(w / 2)).point(lambda v: min(255, max(0, (v - 10) * 12)))
    base = Image.new("RGBA", im.size, (0, 0, 0, 0))
    base.paste(Image.new("RGBA", im.size, (*rgb, 255)), (0, 0), big)
    base.alpha_composite(im)
    return base


def radial(size, c0, c1, center=(0.5, 0.42)):
    y, x = np.mgrid[0:size, 0:size] / size
    d = np.clip(np.hypot(x - center[0], y - center[1]) / 0.75, 0, 1)[..., None]
    return Image.fromarray((np.array(c0) * (1 - d) + np.array(c1) * d).astype(np.uint8)).convert("RGBA")


# ---- avatar ----
S = 1600
av = radial(S, (255, 226, 60), (255, 150, 0))
rays = Image.new("RGBA", (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(rays)
for i in range(12):
    a0, a1 = np.radians(i * 30 - 5), np.radians(i * 30 + 10)
    c = (S * 0.5, S * 0.5)
    d.polygon([c, (c[0] + 1600 * np.cos(a0), c[1] + 1600 * np.sin(a0)), (c[0] + 1600 * np.cos(a1), c[1] + 1600 * np.sin(a1))],
              fill=(255, 255, 255, 46))
av.alpha_composite(rays)
face = bright(Image.open(os.path.join(SRC, "face.png")), 1.0, 1.35, 1.0, 0.03, 0.4).resize((S, S), Image.LANCZOS)
av.alpha_composite(outlined(face, 26))
av.convert("RGB").resize((800, 800), Image.LANCZOS).save(os.path.join(OUT, "topverse_ru_avatar.png"))

# ---- banner ----
W, H = 2560, 1440
bg = bright(Image.open(os.path.join(SRC, "street.png")), 1.5, 1.5, 1.05, 0.0, 0.7).resize((W, H), Image.LANCZOS)
bg = bg.filter(ImageFilter.GaussianBlur(3))
sh = np.zeros((H, W, 4), np.uint8)
xs = np.clip(1 - (np.arange(W) - 1050) / 520, 0, 1) ** 1.2
sh[..., :3] = (4, 24, 96)
sh[..., 3] = (xs * 175).astype(np.uint8)[None, :]
bg.alpha_composite(Image.fromarray(sh))
k = bright(Image.open(os.path.join(SRC, "kai.png")), 1.0, 1.35, 1.0, 0.03, 0.4)
k = outlined(k.resize((1240, 1240), Image.LANCZOS), 14)
bg.alpha_composite(k, (1590 - 620, H - 1238))
d = ImageDraw.Draw(bg)
X = 530
f1 = ImageFont.truetype(INTER % "Black", 150)
y = 545
d.text((X, y), "Top", font=f1, fill="white", anchor="lt")
d.text((X + d.textlength("Top", font=f1), y), "Verse", font=f1, fill=(255, 208, 30), anchor="ls" if False else "lt")
f2 = ImageFont.truetype(INTER % "ExtraBold", 50)
tw = d.textlength("НА РУССКОМ", font=f2)
d.rounded_rectangle((X + 4, 712, X + 4 + tw + 56, 792), 40, fill=(235, 40, 45))
d.text((X + 32, 752), "НА РУССКОМ", font=f2, fill="white", anchor="lm")
f3 = ImageFont.truetype(INTER % "Bold", 46)
d.text((X + 4, 850), "Невероятные факты в 3D", font=f3, fill="white", anchor="lm")
bg.convert("RGB").save(os.path.join(OUT, "topverse_ru_banner.png"))
# preview: how the pictures are cropped
pv = Image.new("RGB", (1280, 720 + 300), (255, 255, 255))
g = bg.convert("RGB").copy()
ImageDraw.Draw(g).rectangle((507, 508, 2053, 931), outline=(255, 0, 0), width=5)
pv.paste(g.resize((1280, 720)), (0, 0))
small = av.convert("RGB")
for s_, x_ in ((240, 40), (98, 340), (48, 500)):
    m = Image.new("L", (s_ * 4, s_ * 4), 0)
    ImageDraw.Draw(m).ellipse((0, 0, s_ * 4, s_ * 4), fill=255)
    pv.paste(small.resize((s_, s_), Image.LANCZOS), (x_, 750), m.resize((s_, s_)))
pv.paste(bg.convert("RGB").crop((507, 508, 2053, 931)).resize((640, 175)), (600, 780))
pv.save(os.path.join(SRC, "check.png"))
