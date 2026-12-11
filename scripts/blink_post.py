"""time badges + the 'world fades into a blur' effect for the blinking short.  usage: blink_post.py <in_dir> <out_dir>"""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FPS = 24
IN, OUT = sys.argv[1:3]
os.makedirs(OUT, exist_ok=True)
font = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf", 70)
BADGES = [(8.44, 12.7, "10 SECONDS"), (12.78, 16.5, "1 MINUTE"), (16.64, 22.3, "1 HOUR"), (22.38, 27.1, "10 HOURS"), (27.12, 33.15, "24 HOURS")]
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


for f in sorted(os.listdir(IN)):
    if not f.endswith(".png"):
        continue
    t = int(f[1:6]) / FPS
    im = Image.open(os.path.join(IN, f)).convert("RGBA")
    u = min(1.0, max(0.0, (t - 30.4) / 2.5)) if t < 33.2 else 0.0
    if u > 0:
        u = u * u * (3 - 2 * u)
        bg = Image.new("RGBA", im.size, BG)
        bg.alpha_composite(im)
        im = bg.filter(ImageFilter.GaussianBlur(2 + 34 * u))
        im = Image.blend(im, Image.new("RGBA", im.size, (235, 240, 245, 255)), 0.55 * u)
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
