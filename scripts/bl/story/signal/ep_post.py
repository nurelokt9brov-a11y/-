"""python3 ep_post.py <indir> <outdir> [name,...] : ink, sky, grade, number labels"""
import sys, os, json, glob
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import blast_post as B
from blast_post import W, H, hx, fit, gf, yy, xx, K
G, SK = B.grain(), B.noise(260, 3)
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def label(im, x, y, txt, col, s):
    d = ImageDraw.Draw(im, "RGBA"); f = ImageFont.truetype(FB, int(s)); w = d.textlength(txt, font=f); p = s * .42; h = s * 1.36
    x = min(max(x, w / 2 + p + 12), W - w / 2 - p - 12); y = max(y, h + 14); b = [x - w / 2 - p, y - h, x + w / 2 + p, y]
    d.polygon([(x - s * .3, y - 2), (x + s * .3, y - 2), (x, y + s * .42)], fill=(28, 16, 38, 255)); d.rounded_rectangle(b, s * .3, fill=(28, 16, 38, 255), outline=col, width=max(3, int(s * .09))); d.text((x, y - h / 2), txt, font=f, fill=col, anchor="mm")


def draw(pre, out):
    m = json.load(open(pre + "_meta.json")); img = np.asarray(Image.open(pre + "_rgb.png").convert("RGB").resize((W, H), Image.BICUBIC)).astype(np.float32) / 255
    buf = dict(np.load(pre + "_buf.npz")); z = fit(buf["i"][..., 2] * 200); wt = np.round(buf["i"][..., 1] * 10); people = gf(fit((wt == 5).astype(np.float32)), 1.2)[..., None]
    t = np.clip(yy / (H * .62), 0, 1)[..., None]; sky = hx("#4fa3c4") * (1 - t) + hx("#ffe2ae") * t
    for th, col in ((.52, "#fff1d8"), (.60, "#ffd9b8"), (.66, "#fff8ea")):
        q = np.clip((SK - th) * 40, 0, 1)[..., None]; sky = sky * (1 - q) + hx(col) * q
    g = np.where(z > 150, np.clip(img[..., 1] - np.maximum(img[..., 0], img[..., 2]), 0, 1), 0)[..., None]; img = (img - g * np.array([0, 1, 0])) + g * sky
    gr = m.get("grade")
    if not gr:
        f = (np.clip((z - 9) / 70, 0, 1) ** .8 * .62 * (z < 150))[..., None]; img = img * (1 - f) + hx("#ffdcb4") * f
    if gr == "warm":
        img = img * np.array([1.0, .93, .84]); d = np.hypot((xx / W - .78) * 1.5, yy / H - .42)[..., None]; img = img * (.80 + .34 * np.exp(-(d / .55) ** 2))
    if gr == "hall":                                         # spotlight on the stage, the rest sinks into violet
        cx, cy, r = m.get("spot", [.5, .5, .5]); d = np.hypot((xx / W - cx) * 1.6, yy / H - cy)[..., None]; k = np.clip(1.15 - d / r * .55, .0, 1); k = np.maximum(k, people * m.get("lift", 0)); img = img * (hx("#6a5aa8") * .75 * (1 - k) + np.array([1.04, 1.0, .95]) * k)
    img *= 1 + G[..., None] * (.014 * (1 - people) + .004 * people); s = buf["i"].shape[1] / 3840 * 1.1; lw = m.get("ink", 1.0)
    ik = K.ink(buf, thick=lw * 15 * s, inner=lw * 6 * s, bg=(.5 + .5 * lw) * 4 * s, crease=.25); ik = np.asarray(Image.fromarray((ik * 255).astype(np.uint8)).resize((W, H), Image.LANCZOS)).astype(np.float32)[..., None] / 255
    img = np.clip(img * (1 - ik) + hx("#1c1026") * ik, 0, 1); bl = np.stack([gf(np.clip(img[..., q] - .78, 0, 1), 16) for q in range(3)], 2); img = np.clip(img + bl * .55, 0, 1)
    img *= 1 - .24 * np.clip((np.hypot((xx - W / 2) / W, (yy - H / 2) / H) - .42) * 3, 0, 1)[..., None]
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
    for x, y, zz, txt, col, s_ in m["labels"]:
        if zz > 0:
            label(im, x * W, y * H, txt, col, s_)
    im.save(out)


if __name__ == "__main__":
    os.makedirs(sys.argv[2], exist_ok=True)
    for p in sorted(glob.glob(sys.argv[1] + "/*_buf.npz")):
        n = os.path.basename(p)[:-8]
        if len(sys.argv) < 4 or n in sys.argv[3].split(","):
            draw(p[:-8], os.path.join(sys.argv[2], n + ".png")); print("OK", n)
