# Miko-style thumbnail: big character left, cracked floor, 2-3 huge words with heavy outline on the right.
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import sys
src, out = sys.argv[1], sys.argv[2]
im = Image.open(src).convert("RGB").resize((1920, 1080))
im = ImageEnhance.Color(im).enhance(1.25)
im = ImageEnhance.Contrast(im).enhance(1.1)
W, H = im.size
F = "/root/.fonts/Anton-Regular.ttf"

def text_layer(txt, size, fill, stroke=18, rot=0, shadow=True):
    f = ImageFont.truetype(F, size)
    l, t, r, b = f.getbbox(txt, stroke_width=stroke)
    pad = 40
    L = Image.new("RGBA", (r - l + pad * 2, b - t + pad * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    if shadow:
        S = Image.new("RGBA", L.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(S)
        ds.text((pad - l + 10, pad - t + 14), txt, font=f, fill=(0, 0, 0, 200), stroke_width=stroke, stroke_fill=(0, 0, 0, 200))
        L = Image.alpha_composite(L, S.filter(ImageFilter.GaussianBlur(6))); d = ImageDraw.Draw(L)
    d.text((pad - l, pad - t), txt, font=f, fill=fill, stroke_width=stroke, stroke_fill=(10, 6, 14))
    return L.rotate(rot, resample=Image.BICUBIC, expand=True)

def paste(L, cx, cy):
    im.paste(L, (int(cx - L.width / 2), int(cy - L.height / 2)), L)

paste(text_layer("100x", 330, (255, 214, 0), stroke=22, rot=6), 1500, 330)
paste(text_layer("GRAVITY", 170, (255, 255, 255), stroke=16, rot=6), 1490, 590)
# red tag
tag = text_layer("10 YEARS", 110, (255, 255, 255), stroke=0, rot=0, shadow=False)
bg = Image.new("RGBA", (tag.width + 10, tag.height - 30), (0, 0, 0, 0))
ImageDraw.Draw(bg).rounded_rectangle((0, 0, bg.width - 1, bg.height - 1), 22, fill=(226, 36, 52), outline=(10, 6, 14), width=10)
bg.paste(tag, (5, -15), tag)
bg = bg.rotate(-4, resample=Image.BICUBIC, expand=True)
paste(bg, 1480, 800)
im.save(out, quality=92)
