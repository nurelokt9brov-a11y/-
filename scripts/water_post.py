"""day badges + head-pounding red pulse + day-7 dark vignette for the water short.  usage: water_post.py <in_dir> <out_dir>"""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FPS = 24
IN, OUT = sys.argv[1:3]
os.makedirs(OUT, exist_ok=True)
font = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf", 70)
BADGES = [(9.18, 12.7, "DAY 1"), (12.78, 16.45, "DAY 2"), (19.16, 22.0, "DAY 3"), (23.7, 25.9, "DAY 3"), (26.02, 29.75, "DAY 5"), (29.8, 33.0, "DAY 7")]
BG = (154, 215, 248, 255)
_c = {}


def badge(text):
    if text in _c:
        return _c[text]
    d = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    tw = d.textlength(text, font=font)
    w, h = int(tw + 90), 118
    im = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((20, 26, 20 + w, 26 + h), 59, fill=(0, 0, 0, 90))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    dr = ImageDraw.Draw(im)
    dr.rounded_rectangle((20, 20, 20 + w, 20 + h), 59, fill=(255, 255, 255, 245))
    dr.text((20 + w / 2, 20 + h / 2 + 2), text, font=font, fill=(226, 67, 58, 255), anchor="mm")
    _c[text] = im
    return im


def vignette(w, h, inner, outer):
    import math
    sm = Image.new("L", (w // 8, h // 8))
    px = sm.load()
    for y in range(sm.height):
        for x in range(sm.width):
            dx = (x / sm.width - 0.5) * 2
            dy = (y / sm.height - 0.5) * 2
            r = math.sqrt(dx * dx * 1.0 + dy * dy * 0.55)
            u = min(1.0, max(0.0, (r - inner) / (outer - inner)))
            px[x, y] = int(255 * u * u)
    return sm.resize((w, h), Image.BILINEAR)


_V = {}


def vig(size, k):
    if (size, k) not in _V:
        _V[(size, k)] = vignette(size[0], size[1], *((0.55, 1.25) if k == 1 else (0.3, 1.2)))
    return _V[(size, k)]

for f in sorted(os.listdir(IN)):
    if not f.endswith(".png"):
        continue
    t = int(f[1:6]) / FPS
    im = Image.open(os.path.join(IN, f)).convert("RGBA")
    # red pulse at the edges while his head pounds, dark closing vignette on day 7
    th = 0.0
    for a in (11.5, 11.95, 12.4):
        if a <= t < a + 0.35:
            x = (t - a) / 0.35
            th = max(th, min(1.0, x * 5) * (1 - x) ** 1.5)
    dk = 0.0
    if 30.3 <= t < 33.05:
        x = min(1.0, (t - 30.3) / 2.6)
        dk = x * x * (3 - 2 * x)
    if th > 0 or dk > 0:
        bg = Image.new("RGBA", im.size, BG)
        bg.alpha_composite(im)
        im = bg
        if th > 0:
            ov = Image.new("RGBA", im.size, (200, 20, 20, 0))
            ov.putalpha(vig(im.size, 1).point(lambda v: int(v * 0.75 * th)))
            im.alpha_composite(ov)
        if dk > 0:
            ov = Image.new("RGBA", im.size, (8, 12, 22, 0))
            ov.putalpha(vig(im.size, 2).point(lambda v: int(min(255, v * (0.35 + 0.9 * dk)) * dk)))
            im.alpha_composite(ov)
    for a, b, text in BADGES:
        if a <= t < b:
            bd = badge(text)
            k = min(1.0, (t - a) / 0.2, (b - t) / 0.15)
            k = max(0.0, k)
            s = 0.6 + 0.4 * k + 0.08 * (k < 1) * k
            bw, bh = int(bd.width * s), int(bd.height * s)
            if bw > 4:
                b2 = bd.resize((bw, bh), Image.LANCZOS)
                if k < 1:
                    al = b2.getchannel("A").point(lambda v: int(v * k))
                    b2.putalpha(al)
                im.alpha_composite(b2, ((im.width - bw) // 2, 150 - bh // 2 + 60))
    im.save(os.path.join(OUT, f))
