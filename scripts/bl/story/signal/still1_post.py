"""ink + painted sky + drawn impact for still1. usage: python3 still1_post.py <prefix> <out.png>"""
import sys, json, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter as gf, zoom
import toonkit as K
pre, out = sys.argv[1:3]
rgb = np.asarray(Image.open(pre + "_rgb.png").convert("RGB")).astype(np.float32) / 255
H, W = rgb.shape[:2]
S = W / 1920
buf = np.load(pre + "_buf.npz")
hit = json.load(open(pre + "_meta.json"))["hit"]
cx, cy = hit[0] * W, hit[1] * H
rng = np.random.default_rng(5); rnd = random.Random(5)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)


def noise(scale, seed):
    r = np.random.default_rng(seed); a = 0; amp = 1
    for o in range(4):
        g = r.random((max(2, int(H / scale * 2 ** o)) + 2, max(2, int(W / scale / 2.2 * 2 ** o)) + 2))
        a = a + amp * zoom(g, (H / (g.shape[0] - 1) + 1e-3, W / (g.shape[1] - 1) + 1e-3), order=1)[:H, :W]; amp *= .5
    return a / 1.875


# sky: warm horizon to teal with flat painted clouds
hx = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
t = np.clip(yy / (H * .62), 0, 1)[..., None]
sky = hx("#4fa3c4") * (1 - t) + hx("#ffe2ae") * t
n = noise(260 * S, 3)
for th, c in ((.52, "#fff1d8"), (.60, "#ffd9b8"), (.66, "#fff8ea")):
    m = np.clip((n - th) * 40, 0, 1)[..., None]; sky = sky * (1 - m) + hx(c) * m
z = buf["i"][..., 2] * 200
zz = z.reshape(H, 2, W, 2).mean((1, 3))
g = np.clip((rgb[..., 1] - np.maximum(rgb[..., 0], rgb[..., 2]) - .15) * 1.6, 0, 1)
g = np.where(zz > 150, np.clip((rgb[..., 1] - np.maximum(rgb[..., 0], rgb[..., 2])) , 0, 1), 0)[..., None]
img = (rgb - g * np.array([0, 1, 0])) + g * sky
# air: distance melts into warm haze
f = (np.clip((zz - 9) / 70, 0, 1) ** .8 * .62 * (zz < 150))[..., None]
img = img * (1 - f) + hx("#ffdcb4") * f
wt = np.round(buf["i"][..., 1] * 10).reshape(H, 2, W, 2).max((1, 3))
people = gf((wt == 5).astype(np.float32), 1.2)[..., None]
# painted grain: soft vertical-ish strokes on the set
br = gf(rng.standard_normal((H, W)), (3.2 * S, 5 * S)); br /= br.std()
img *= 1 + br[..., None] * (.014 * (1 - people) + .004 * people)
# impact light behind the figures
d = np.hypot(xx - cx, yy - cy) / W
glow = np.exp(-(d / .16) ** 2)[..., None]
img = 1 - (1 - np.clip(img, 0, 1)) * (1 - glow * hx("#fff0c0") * .75 * (1 - people * .8))


def layer():
    return Image.new("RGBA", (W * 2, H * 2), (0, 0, 0, 0))


def over(img, lay, mask=None):
    a = np.asarray(lay.resize((W, H), Image.LANCZOS)).astype(np.float32) / 255
    al = a[..., 3:]
    if mask is not None:
        al = al * mask
    return img * (1 - al) + a[..., :3] * al


# drawn burst BEHIND the people: two offset stars, inked
lay = layer(); dr = ImageDraw.Draw(lay)


def star(r0, r1, n, col, rim, w):
    pts = []
    for i in range(n * 2):
        a = math.pi * i / n + rnd.uniform(-.05, .05); r = (r1 * rnd.uniform(.72, 1.25) if i % 2 == 0 else r0 * rnd.uniform(.85, 1.1)) * W * 2
        pts.append((cx * 2 + math.cos(a) * r, cy * 2 + math.sin(a) * r * .92))
    dr.polygon(pts, fill=col); dr.line(pts + pts[:2], fill=rim, width=int(w * S * 2), joint="curve")


star(.095, .215, 17, (255, 190, 70, 255), (30, 16, 34, 255), 6)
star(.068, .150, 15, (255, 226, 138, 255), (240, 130, 50, 255), 5)
behind = 1 - gf((wt >= 2).astype(np.float32), .8)[..., None]
star_a = np.asarray(lay.resize((W, H), Image.LANCZOS))[..., 3:].astype(np.float32) / 255 * behind
img = over(img, lay, behind)
# ink
ik = K.ink(buf, thick=15 * S, inner=6.0 * S, bg=4.0 * S, crease=.25)
ik = ik.reshape(H, 2, W, 2).mean((1, 3))[..., None]
setink = (1 - gf((wt >= 1).astype(np.float32), 1.0))[..., None]
ik = ik * (1 - star_a)                                    # the burst covers the set lines behind it
img = img * (1 - ik) + hx("#1c1026") * ik
# speed wedges from the frame edges, aimed at the hit, behind people
lay = layer(); dr = ImageDraw.Draw(lay)
for k in range(60):
    a = rnd.uniform(0, 2 * math.pi); r0 = rnd.uniform(.36, .52) * W * 2; r1 = 1.3 * W * 2; w = rnd.uniform(.003, .012)
    p = lambda an, r: (cx * 2 + math.cos(an) * r, cy * 2 + math.sin(an) * r)
    dr.polygon([p(a, r0), p(a - w, r1), p(a + w, r1)], fill=(255, 250, 236, 200))
img = over(img, lay, 1 - .85 * people)
# small shock strokes right at the palm, in front
lay = layer(); dr = ImageDraw.Draw(lay)
for k in range(13):
    a = -math.pi / 2 + rnd.uniform(-1.5, 1.5) + (math.pi if k % 3 == 0 else 0); r0 = rnd.uniform(.035, .045) * W * 2; r1 = r0 + rnd.uniform(.02, .055) * W * 2; w = .085
    if math.cos(a) < -.3:
        continue                                          # keep the hero's hand clean
    p = lambda an, r: (cx * 2 + math.cos(an) * r, cy * 2 + math.sin(an) * r)
    dr.polygon([p(a - w, r0), p(a, r1), p(a + w, r0), p(a, r0 * .93)], fill=(255, 255, 250, 255), outline=(28, 16, 38, 255), width=int(4 * S * 2))
img = over(img, lay)
# bloom + gentle grade
img = np.clip(img, 0, 1)
bl = np.stack([gf(np.clip(img[..., c] - .78, 0, 1), 16 * S) for c in range(3)], 2)
img = np.clip(img + bl * .55, 0, 1)
v = 1 - .22 * np.clip((np.hypot((xx - W / 2) / W, (yy - H / 2) / H) - .42) * 3, 0, 1)[..., None]
img = img * v
Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).save(out)
print("POSTOK")
