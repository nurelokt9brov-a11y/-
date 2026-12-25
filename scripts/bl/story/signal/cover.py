"""python3 cover.py <drawing> <mask> <out.jpg> : the cover of the film, 1280 x 720 (painted at 1920)"""
import sys, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance, ImageChops
W, H = 1920, 1080; HIT = (int(sys.argv[5]), int(sys.argv[6])) if len(sys.argv) > 6 else (805, 462); F = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
pic = Image.open(sys.argv[1]).convert("RGB").resize((W, H), Image.LANCZOS); mask = Image.open(sys.argv[2]).convert("L").resize((W, H), Image.LANCZOS)
mask = mask.filter(ImageFilter.MaxFilter(5)); r = random.Random(11); X, Y = np.meshgrid(np.arange(W), np.arange(H)); D = np.hypot((X - HIT[0]) / 1.25, Y - HIT[1]); u = np.clip((X - 500) / 900, 0, 1)[..., None]
blue, red = np.array([28, 40, 150.]), np.array([190, 22, 40.]); base = blue * (1 - u) + red * u; g = np.clip(1.25 - D / 900, .16, 1.25)[..., None]; bg = base * g; A = np.arctan2(Y - HIT[1], X - HIT[0])
ray = (np.sin(A * 23 + 1.2 * np.sin(A * 7)) > .35)[..., None] * np.clip(D / 700, 0, 1)[..., None]; bg = bg * (1 + .45 * ray) + np.exp(-(D / 250) ** 2)[..., None] * np.array([255, 190, 90.]) * .9; bg = Image.fromarray(bg.clip(0, 255).astype("uint8")).filter(ImageFilter.GaussianBlur(3))


def rock(d, x, y, s, col):
    n = r.randint(5, 7); a0 = r.random() * 6; P = [(x + s * math.cos(a0 + i / n * 6.283) * r.uniform(.7, 1.1), y + s * math.sin(a0 + i / n * 6.283) * r.uniform(.7, 1.1)) for i in range(n)]; d.polygon(P, fill=col[0], outline="#0c0716", width=max(3, int(s / 11))); d.polygon([P[0], P[1], P[2], (x, y)], fill=col[1])


d = ImageDraw.Draw(bg)
for i in range(34):                                                          # broken stone thrown outward from the blow
    a = r.uniform(0, 6.283); q = r.uniform(330, 1150); x, y = HIT[0] + q * math.cos(a) * 1.2, HIT[1] + q * math.sin(a) * .8; k = min(1, max(0, (x - 500) / 900)); rock(d, x, y, r.uniform(14, 30 + q / 16), (("#2b2f74", "#5a66c8") if k < .45 else ("#5e1a34", "#d8553c")))


def glow(im, m, col, rad, power=1.0):
    b = np.asarray(m.filter(ImageFilter.GaussianBlur(rad))).astype(float)[..., None] / 255 * power; return Image.fromarray((255 - (255 - np.asarray(im).astype(float)) * (1 - b.clip(0, 1) * np.array(col) / 255)).clip(0, 255).astype("uint8"))


wide = mask.filter(ImageFilter.MaxFilter(9)); L = Image.fromarray((np.asarray(wide) * (X < HIT[0] + 60)).astype("uint8")); Rr = Image.fromarray((np.asarray(wide) * (X >= HIT[0] + 60)).astype("uint8")); bg = glow(bg, L, (90, 200, 255), 38, 1.3); bg = glow(bg, Rr, (255, 120, 50), 38, 1.2)
fig = ImageEnhance.Contrast(ImageEnhance.Color(pic).enhance(1.22)).enhance(1.14); a = np.asarray(fig).astype(float); m = np.asarray(mask).astype(float) / 255
gx = np.asarray(mask.filter(ImageFilter.GaussianBlur(9))).astype(float) / 255; rim = ((1 - gx) * 2 * m).clip(0, 1)[..., None]; a = a + rim * np.where((X < HIT[0] + 60)[..., None], np.array([60, 150, 230.]), np.array([240, 110, 40.])) * .26; near = np.exp(-(D / 330) ** 2)[..., None]; a = a + near * np.array([42, 24, 0.])      # the light of the blow on both of them
im = Image.composite(Image.fromarray(a.clip(0, 255).astype("uint8")), bg, mask)


def star(c, r0, r1, n, seed):
    q = random.Random(seed); P = []
    for i in range(2 * n):
        t = i / (2 * n) * 6.283 + q.uniform(-.05, .05); s = r1 * q.uniform(.75, 1.25) if i % 2 == 0 else r0 * q.uniform(.85, 1.1); P.append((c[0] + s * math.cos(t), c[1] + s * math.sin(t)))
    return P


b = Image.new("L", (W, H), 0); ImageDraw.Draw(b).polygon(star(HIT, 60, 170, 13, 3), fill=255); im = glow(im, b, (255, 190, 90), 26, .9)


def bolt(p, q, wd, seed):
    z = random.Random(seed); P = [p]; n = 9
    for i in range(1, n):
        t = i / n; P.append((p[0] + (q[0] - p[0]) * t + z.uniform(-34, 34), p[1] + (q[1] - p[1]) * t + z.uniform(-34, 34)))
    return P + [q]


for i, (q, wd) in enumerate((((640, 95), 9), ((1010, 40), 10), ((930, 900), 9), ((1130, 760), 7), ((1090, 230), 6))):
    P = bolt(HIT, q, wd, 40 + i); b = Image.new("L", (W, H), 0); ImageDraw.Draw(b).line(P, fill=255, width=wd * 2, joint="curve"); b = Image.composite(Image.new("L", (W, H), 0), b, mask); im = glow(im, b, (120, 210, 255), 12, 1.6); e = Image.new("L", (W, H), 0); ImageDraw.Draw(e).line(P, fill=255, width=wd, joint="curve"); im.paste("#ffffff", mask=Image.composite(Image.new("L", (W, H), 0), e, mask))


def shape(im, P, col, wd=0):                                                 # smooth edges: drawn three times as large
    x0, y0 = [int(min(q[i] for q in P)) - 14 for i in (0, 1)]; x1, y1 = [int(max(q[i] for q in P)) + 14 for i in (0, 1)]; Q = [((x - x0) * 3, (y - y0) * 3) for x, y in P]
    for w_, co in ((wd, "#1a0a1c"), (0, col)):
        t = Image.new("L", ((x1 - x0) * 3, (y1 - y0) * 3), 0); e = ImageDraw.Draw(t); e.polygon(Q, fill=255); w_ and e.line(Q + Q[:2], fill=255, width=w_ * 6, joint="curve"); im.paste(co, (x0, y0), t.resize((x1 - x0, y1 - y0), Image.LANCZOS))


for a_, b_, co, w_ in ((46, 138, "#ff9a1e", 6), (35, 94, "#ffe35a", 0), (23, 57, "#ffffff", 0)):
    shape(im, star(HIT, a_, b_, 13, 3), co, w_)
for x, y, s, t in [[float(v) for v in q.split(",")] for q in sys.argv[7:]]:    # drops of sweat
    P = [(math.sin(u) * (1 - math.cos(u)) * .62 * s, (.9 * math.cos(u) + .1) * -s if False else -math.cos(u) * s) for u in np.linspace(0, 6.283, 40)]; P = [(px, py) for px, py in P]; ca, sa = math.cos(t), math.sin(t); Q = [(x + px * ca - (py) * sa, y + px * sa + (py) * ca) for px, py in P]; shape(im, Q, "#8fe4ff", 4); shape(im, [(x + (px * .35 - .18 * s) * ca - (py * .4 + .25 * s) * sa, y + (px * .35 - .18 * s) * sa + (py * .4 + .25 * s) * ca) for px, py in P], "#ffffff")


def word(im, c, s, size, top_, bot, col, tilt):
    f = ImageFont.truetype(F, size); x0, y0, x1, y1 = f.getbbox(s, stroke_width=size // 9); w, h = x1 - x0 + 120, y1 - y0 + 120; t = Image.new("L", (w, h), 0); ImageDraw.Draw(t).text((60 - x0, 60 - y0), s, font=f, fill=255, stroke_width=0); t = t.transform((w, h), Image.AFFINE, (1, .14, -.07 * h, 0, 1, 0), Image.BICUBIC); o = t.filter(ImageFilter.MaxFilter(2 * (size // 13) + 1)); wh = t.filter(ImageFilter.MaxFilter(2 * (size // 40) + 1))
    gr = Image.fromarray(np.repeat((np.linspace(0, 1, h)[:, None, None] * (np.array(bot) - np.array(top_)) + np.array(top_)).astype("uint8"), w, 1)); rot = lambda q: q.rotate(tilt, expand=True, resample=Image.BICUBIC); t, o, wh, gr = map(rot, (t, o, wh, gr)); p = (int(c[0] - t.width / 2), int(c[1] - t.height / 2)); full = Image.new("L", (W, H), 0); full.paste(o, p); im = glow(im, full, col, 34, 1.5); im.paste("#12061a", (p[0] + 6, p[1] + 9), o); im.paste("#12061a", p, o); im.paste("#ffffff", p, wh); im.paste(gr, p, t); return im


if len(sys.argv) > 4:
    im = word(im, (250, 190), "0", 330, (255, 90, 80), (235, 0, 30), (255, 40, 50), 7); im = word(im, (1130, 128), "9,999", 176, (255, 250, 90), (255, 165, 0), (255, 170, 40), 4)
v = np.clip(1.12 - np.hypot((X - W / 2) / W, (Y - H / 2) / H) * .55, 0, 1)[..., None]; im = Image.fromarray((np.asarray(im) * v).clip(0, 255).astype("uint8")); im = im.resize((1280, 720), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.4, 60, 2)); im.save(sys.argv[3], quality=95)
