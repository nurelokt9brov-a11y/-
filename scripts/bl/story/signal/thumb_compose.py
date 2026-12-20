"""Compose the YouTube thumbnail (1280x720): open gate background, big hero cutout, bold outlined title."""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W, H = 1280, 720
bg_p, hero_p, out = sys.argv[1:4]
bg = Image.open(bg_p).convert("RGB")
# crop so the open gate sits right of centre
bw, bh = bg.size
cx = float(sys.argv[4]) if len(sys.argv) > 4 else 0.42
crop_w = int(bh * W / H * 0.92)
x0 = max(0, min(bw - crop_w, int(bw * cx - crop_w / 2)))
y0 = int(bh * 0.04)
bg = bg.crop((x0, y0, x0 + crop_w, y0 + int(crop_w * H / W))).resize((W, H), Image.LANCZOS)
bg = ImageEnhance.Contrast(ImageEnhance.Color(bg).enhance(1.5)).enhance(1.25)
bright = bg.copy()
bg = ImageEnhance.Brightness(bg).enhance(0.5)
import numpy as _np
_a = _np.asarray(bg).astype(float); _a[..., 2] *= 1.25; _a[..., 0] *= 0.85
bg = Image.fromarray(_np.clip(_a, 0, 255).astype("uint8"))
# vignette + darken left for the hero, warm glow from the gate
v = Image.new("L", (W, H), 0)
d = ImageDraw.Draw(v)
for i in range(60):
    a = int(255 * (i / 60) ** 1.6)
    d.rectangle([i * 6, i * 4, W - i * 6, H - i * 4], outline=a, width=7)
v = v.filter(ImageFilter.GaussianBlur(60))
bg = Image.composite(bg, Image.new("RGB", (W, H), (0, 0, 0)), v.point(lambda p: 90 + p * 165 // 255))
glow = Image.new("RGB", (W, H), (0, 0, 0))
gd = ImageDraw.Draw(glow)
gd.ellipse([W * 0.36, H * 0.28, W * 0.74, H * 0.98], fill=(255, 240, 190))
glow = glow.filter(ImageFilter.GaussianBlur(110))
# the green world through the opening stays at full brightness
m = Image.new("L", (W, H), 0)
md = ImageDraw.Draw(m)
md.rectangle([int(W * float(sys.argv[7])), int(H * 0.33), int(W * float(sys.argv[8])), int(H * 0.78)], fill=255)
m = m.filter(ImageFilter.GaussianBlur(25))
bg = Image.composite(bright, bg, m)
from PIL import ImageChops
bg = ImageChops.screen(bg, ImageEnhance.Brightness(glow).enhance(0.45))
# hero cutout: crop to his bounding box, scale so he fills the left half
hero = Image.open(hero_p).convert("RGBA")
hero = hero.crop(hero.getbbox())
sc = H * 1.02 / hero.height * 1.12
hero = hero.resize((int(hero.width * sc), int(hero.height * sc)), Image.LANCZOS)
hx, hy = int(-hero.width * 0.06), int(H * 0.06)
# white rim / drop shadow so he pops off the background
a = hero.split()[3]
rim = Image.new("RGBA", hero.size, (255, 255, 255, 0))
rim.putalpha(a.filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(2)))
sh = Image.new("RGBA", hero.size, (0, 0, 0, 0))
sh.putalpha(a.filter(ImageFilter.GaussianBlur(18)).point(lambda p: p * 0.7))
can = bg.convert("RGBA")
can.alpha_composite(sh, (hx + 14, hy + 14))
can.alpha_composite(rim, (hx, hy))
can.alpha_composite(hero, (hx, hy))
# title
FB = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
dr = ImageDraw.Draw(can)
def line(txt, size, y, fill, right=W - 40):
    f = ImageFont.truetype(FB, size)
    tw = dr.textlength(txt, font=f)
    x = right - tw
    dr.text((x + 8, y + 10), txt, font=f, fill=(0, 0, 0, 160), stroke_width=16, stroke_fill=(0, 0, 0, 160))
    dr.text((x, y), txt, font=f, fill=fill, stroke_width=14, stroke_fill=(0, 0, 0))
line(sys.argv[5] if len(sys.argv) > 5 else "THE WALL", 118, 26, (255, 255, 255))
line(sys.argv[6] if len(sys.argv) > 6 else "WAS A LIE", 128, 150, (255, 214, 0))
# red arrow pointing at the opening
import math
def arrow(p0, p1, wdt=22, head=58, col=(235, 20, 20)):
    ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    bx, by = p1[0] - head * math.cos(ang), p1[1] - head * math.sin(ang)
    nx, ny = -math.sin(ang), math.cos(ang)
    for wd, c in ((wdt + 14, (0, 0, 0)), (wdt, col)):
        dr.line([p0, (bx, by)], fill=c, width=wd)
        hh = head * 0.75 + (7 if c == (0, 0, 0) else 0)
        dr.polygon([(p1[0] + (8 if c == (0, 0, 0) else 0) * math.cos(ang), p1[1] + (8 if c == (0, 0, 0) else 0) * math.sin(ang)),
                    (bx + nx * hh, by + ny * hh), (bx - nx * hh, by - ny * hh)], fill=c)
arrow((W * 0.93, H * 0.5), (W * 0.69, H * 0.6))
can.convert("RGB").save(out, quality=95)
