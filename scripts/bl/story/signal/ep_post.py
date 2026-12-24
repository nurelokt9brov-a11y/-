"""python3 ep_post.py <indir> <outdir> [name,...] : ink, sky, grade, number labels"""
import sys, os, json, glob, math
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


TIERS = ((50, "#d6d2e2"), (500, "#86e096"), (1000, "#79c0ff"), (10 ** 9, "#ffd564"))


def crowd_nums(im, m, z):
    """a number over every visible head: bright, scaled by distance, moved so that it covers neither faces nor other numbers"""
    d = ImageDraw.Draw(im); L, F_, BIG = [], [], []; ppm = m["fx"] * W
    for x, y, zz, *_ in m.get("faces", []):
        if zz > 0:
            r = .17 * ppm / zz; F_.append((x * W - r, y * H - r, x * W + r, y * H + r))
    for x, y, zz, t, fx_, fy, idx in m["nums"]:
        if idx >= 10000:                                                     # the person the shot is about: a big number, always drawn
            sB = min(max(.30 * ppm / zz, 60), 170) * m.get("pop", 1); F_.append((x * W - .1 * ppm / zz, y * H, x * W + .1 * ppm / zz, y * H + .27 * ppm / zz)); BIG.append((sB, (x * W, y * H - .04 * ppm / zz), t, zz, (x * W - sB * .32 * len(t), y * H - sB, x * W + sB * .32 * len(t), y * H))) if sB > 8 else None; continue
        if zz < .3 or not (-.02 < x < 1.02 and 0 < fy < 1.05):
            continue
        a, b = int(min(max(fx_ * W, 0), W - 1)), int(min(max(fy * H, 0), H - 1)); r = .10 * ppm / zz; q = int(max(1, r * .7)); seen = np.mean(np.abs(z[max(0, b - q):b + q + 1, max(0, a - q):a + q + 1] - zz) < .45)
        if seen > .35:
            L.append((zz, x * W, y * H, t, idx)); F_.append((a - r, b - r * 1.2, a + r, b + r * 1.2))
    ov = lambda p, q: max(0, min(p[2], q[2]) - max(p[0], q[0])) * max(0, min(p[3], q[3]) - max(p[1], q[1])); B_ = list(BIG); lay, new = m.get("layout"), {}; old = json.load(open(lay)) if lay and os.path.exists(lay) else None
    size = lambda zz: min(max(.155 * ppm / zz, 13), 54); wid = lambda t, s: d.textlength(t, font=ImageFont.truetype(FB, int(s))) + s * .2
    if old is not None:                                                      # inside a shot every number keeps its place over its head
        for x, y, zz, t, _a, _b, idx in m["nums"]:
            if (str(idx) in old or m.get("grade") == "city") and zz > .3 and idx < 10000:
                if m.get("grade") == "city":                                 # people walk behind trees and each other: no number without a head
                    a, b = int(_a * W), int(_b * H); q = int(max(1, .07 * ppm / zz))
                    if not (0 <= a < W and 0 <= b < H) or np.mean(np.abs(z[max(0, b - q):b + q + 1, max(0, a - q):a + q + 1] - zz) < .45) < .15:
                        continue
                sc_, dx, dy = old.get(str(idx), (1, 0, 0)); s = max(size(zz) * sc_, 12); B_.append((s, (x * W + dx * wid(t, s) / 2, y * H - dy * s), t, zz, None))
        L = []
    for zz, x, y, t, idx in sorted(L):
        best = None
        for sc_ in (1, .85, .72):
            s = max(size(zz) * sc_, 12); w = wid(t, s)
            for dy in (0, .35, .7, 1.1):
                for dx in (0, -.35, .35, -.7, .7):
                    c = (x + dx * w / 2, y - dy * s); bx = (c[0] - w / 2, c[1] - s * .86, c[0] + w / 2, c[1]); A = w * s; k = 6 * sum(ov(bx, q) for *_, q in B_) / A + 2.2 * sum(ov(bx, q) for q in F_) / A + .25 * dy + .35 * abs(dx) + 1.0 * (1 - sc_)
                    if best is None or k < best[0]:
                        best = (k, s, c, t, bx, zz, (sc_, dx, dy))
        if sum(ov(best[4], q) for *_, q in B_) < .40 * best[1] * (best[4][2] - best[4][0]):
            B_.append((best[1], best[2], best[3], best[5], best[4])); new[idx] = best[6]
    if lay and old is None:
        json.dump(new, open(lay + ".tmp", "w")); os.replace(lay + ".tmp", lay)
    for s, c, t, zz, _ in sorted(B_, key=lambda q: -q[3]):
        v = int(t.replace(",", "")); col = next(k for n, k in TIERS if v < n); d.text((c[0], c[1]), t, font=ImageFont.truetype(FB, int(s)), fill=col, anchor="ms", stroke_width=max(2, int(s * .13)), stroke_fill="#1c1026")
    print("NUMS", len(B_), "of", len(L), "visible")


def room_light(img, m, buf, people):
    """what the flat paint lacks: soft contact shade, falloff from the window, a real beam of dusty light"""
    h2, w2 = H // 2, W // 2; rs = lambda a: np.asarray(Image.fromarray(a.astype(np.float32)).resize((w2, h2), Image.BOX)); Z = np.asarray(Image.fromarray((buf["i"][..., 2] * 200).astype(np.float32)).resize((w2, h2), Image.NEAREST)); n = np.stack([rs(buf["n"][..., k].astype(np.float32)) for k in range(3)], 2) * 2 - 1
    C = np.array(m["cam"]); y, x = np.mgrid[0:h2, 0:w2].astype(np.float32); f = m["fx"] * w2; vx, vy = (x - w2 / 2) / f, -(y - h2 / 2) / f; Pv = np.stack([vx * Z, vy * Z, -Z], 2); occ, wt = np.zeros((h2, w2), np.float32), np.zeros((h2, w2), np.float32) + .01
    for rad, k in ((.05, 1.0), (.13, 1.0), (.32, .8)):                       # three sizes of contact shade
        px = np.clip(rad * f / max(np.median(Z), .3), 2, 90)
        for a in range(10):
            t = a * .6283 + rad * 9; dx, dy = int(round(px * math.cos(t))), int(round(px * math.sin(t))); q = np.roll(np.roll(Pv, -dy, 0), -dx, 1); D = q - Pv; L = np.sqrt((D ** 2).sum(2)) + 1e-4; c = (D * n).sum(2) / L; o = np.clip(c - .20, 0, 1) * np.clip(1.6 - L / (rad * 2.2), 0, 1)
            ok = np.ones((h2, w2), np.float32)
            if dx > 0: ok[:, -dx:] = 0
            elif dx < 0: ok[:, :-dx] = 0
            if dy > 0: ok[-dy:] = 0
            elif dy < 0: ok[:-dy] = 0
            occ += o * ok * k; wt += ok * k
    ao = np.clip(1 - gf(occ / wt, 1.5) * 2.6, .35, 1); Pw = Pv @ C[:3, :3].T + C[:3, 3]; xw, y0, y1, z0, z1 = m["win"]; ctr = np.array([xw, (y0 + y1) / 2, (z0 + z1) / 2]); d = np.sqrt(((Pw - ctr) ** 2).sum(2)); fall = np.clip(1.36 - .15 * d, .74, 1.22)
    S = np.array(m["sun"]); o = C[:3, 3]; dirs = Pw - o; beam = np.zeros((h2, w2), np.float32); N = 40; jit = np.random.default_rng(1).random((h2, w2)).astype(np.float32)
    for i in range(N):                                                       # is this bit of air in the sunlight that comes through the opening?
        t = ((i + jit) / N)[..., None]; q = o + dirs * t; u = (xw - q[..., 0]) / S[0]; py, pz = q[..., 1] + S[1] * u, q[..., 2] + S[2] * u; beam += ((q[..., 0] < xw) & (py > y0) & (py < y1) & (pz > z0) & (pz < z1) & (np.abs(py - (y0 + y1) / 2) > .04))
    beam = gf(beam * np.minimum(Z, 6) / N, 1.3); up = lambda a: np.asarray(Image.fromarray(a.astype(np.float32)).resize((W, H), Image.BICUBIC))[..., None]; ao, fall, beam = up(ao), up(gf(fall, 1)), up(beam); out = (np.asarray(Image.fromarray(Z).resize((W, H), Image.NEAREST)) > 7.5)[..., None]
    ao = ao * (1 - .35 * people) + .35 * people; img = np.where(out, img, img * (hx("#4c3560") * (1 - ao) + ao) * (fall * (1 - .4 * people) + .4 * people)); return img, np.clip(beam * .10, 0, .22)


def draw(pre, out):
    m = json.load(open(pre + "_meta.json")); img = np.asarray(Image.open(pre + "_rgb.png").convert("RGB").resize((W, H), Image.BICUBIC)).astype(np.float32) / 255
    buf = dict(np.load(pre + "_buf.npz")); z = fit(buf["i"][..., 2] * 200); wt = np.round(buf["i"][..., 1] * 10); people = gf(fit((wt == 5).astype(np.float32)), 1.2)[..., None]
    t = np.clip(yy / (H * .62), 0, 1)[..., None]; sky = hx("#4fa3c4") * (1 - t) + hx("#ffe2ae") * t
    if m.get("grade") == "room":
        sky = hx("#9ccbd6") * (1 - t) + hx("#ffeccc") * t
    for th, col in ((.52, "#fff1d8"), (.60, "#ffd9b8"), (.66, "#fff8ea")):
        q = np.clip((SK - th) * 40, 0, 1)[..., None]; sky = sky * (1 - q) + hx(col) * q
    g = np.where(z > 198, np.clip(img[..., 1] - np.maximum(img[..., 0], img[..., 2]), 0, 1), 0)[..., None]; img = (img - g * np.array([0, 1, 0])) + g * sky
    gr = m.get("grade")
    if not gr or gr == "city":
        f = (np.clip((z - 9) / 70, 0, 1) ** .8 * .62 * m.get("haze", 1) * (z < 198))[..., None]; img = img * (1 - f) + hx("#ffdcb4") * f
    if gr == "warm":
        img = img * np.array([1.0, .93, .84]); d = np.hypot((xx / W - .78) * 1.5, yy / H - .42)[..., None]; img = img * (.80 + .34 * np.exp(-(d / .55) ** 2))
    if gr == "city":                                         # late sun: deeper shade, warm light
        img = np.clip(img * np.array([1.05, .99, .93]), 0, 1); img = img + (img * img * (3 - 2 * img) - img) * .55
    beam = None
    if gr == "room":
        img, beam = room_light(img, m, buf, people); img = img * np.array([1.10, 1.01, .94]); img = np.clip(img, 0, 1); img = img + (img * img * (3 - 2 * img) - img) * .35
    if gr == "hall":                                         # spotlight on the stage, the rest sinks into violet
        cx, cy, r = m.get("spot", [.5, .5, .5]); d = np.hypot((xx / W - cx) * 1.6, yy / H - cy)[..., None]; k = np.clip(1.15 - d / r * .55, .0, 1); k = np.maximum(k, people * m.get("lift", 0)); img = img * (hx("#6a5aa8") * .75 * (1 - k) + np.array([1.04, 1.0, .95]) * k)
    img *= 1 + G[..., None] * (.014 * (1 - people) + .004 * people); s = buf["i"].shape[1] / 3840 * 1.1; lw = m.get("ink", 1.0)
    ik = K.ink(buf, thick=lw * 15 * s, inner=lw * 6 * s, bg=(.5 + .5 * lw) * 4 * s, crease=.25); ik = np.asarray(Image.fromarray((ik * 255).astype(np.uint8)).resize((W, H), Image.LANCZOS)).astype(np.float32)[..., None] / 255
    wide = np.clip(gf((people[..., 0] > .02).astype(np.float32), 5) * 3, 0, 1)[..., None]; line_c = hx("#1c1026") if gr != "room" else hx("#1c1026") * wide + hx("#46284e") * (1 - wide); img = np.clip(img * (1 - ik) + line_c * ik, 0, 1)
    if beam is not None:
        img = 1 - (1 - img) * (1 - beam * hx("#ffdca0"))
        for x, y, zz in m.get("bulbs", []):
            if zz > 0:
                img = np.clip(img + (np.exp(-((xx - x * W) ** 2 + (yy - y * H) ** 2) / (2 * (W * .011) ** 2)) * .20)[..., None] * hx("#ffc070"), 0, 1)
        for x, y, zz in m.get("glow", []):
            r_ = W * .05 * 2.2 / zz; img = np.clip(img + (np.exp(-((xx - x * W) ** 2 + (yy - y * H) ** 2) / (2 * r_ ** 2)) * .26)[..., None] * hx("#ff6a4a") * (1 - .6 * people), 0, 1)
    if gr == "hall":
        for x, y, zz, rad, col, a_ in m.get("glow", []):                     # coloured light in the air round the lamps and the number
            if zz > 0:
                r_ = rad * m["fx"] * W / zz; img = 1 - (1 - np.clip(img, 0, 1)) * (1 - (np.exp(-((xx - x * W) ** 2 + (yy - y * H) ** 2) / (2 * r_ ** 2)) * a_)[..., None] * hx(col))
    bl = np.stack([gf(np.clip(img[..., q] - .78, 0, 1), 16) for q in range(3)], 2); img = np.clip(img + bl * .55, 0, 1)
    img *= 1 - .24 * np.clip((np.hypot((xx - W / 2) / W, (yy - H / 2) / H) - .42) * 3, 0, 1)[..., None]
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
    if m.get("nums"):
        crowd_nums(im, m, z)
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
