"""Paint ink, impact and motion strokes on every drawing of blast, then add camera shake.
usage: python3 blast_post.py draw <indir> <outdir> [k/n | a,b]   |   python3 blast_post.py film <outdir> <framedir>"""
import sys, os, json, math, random, glob
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter as gf, zoom
import toonkit as K
W, H = 1920, 1080
hx = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)


def noise(scale, seed):
    r = np.random.default_rng(seed); a = 0; amp = 1
    for o in range(4):
        g = r.random((max(2, int(H / scale * 2 ** o)) + 2, max(2, int(W / scale / 2.2 * 2 ** o)) + 2))
        a = a + amp * zoom(g, (H / (g.shape[0] - 1) + 1e-3, W / (g.shape[1] - 1) + 1e-3), order=1)[:H, :W]; amp *= .5
    return a / 1.875


def fit(a, order=1):
    return np.asarray(Image.fromarray(a.astype(np.float32)).resize((W, H), Image.BILINEAR if order else Image.NEAREST))


def grain():
    b = gf(np.random.default_rng(5).standard_normal((H, W)), (3.2, 5)); return b / b.std()


class Lay:
    def __init__(s):
        s.im = Image.new("RGBA", (W * 2, H * 2), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im)

    def over(s, img, mask=None):
        a = np.asarray(s.im.resize((W, H), Image.LANCZOS)).astype(np.float32) / 255
        al = a[..., 3:] * (1 if mask is None else mask)
        return img * (1 - al) + a[..., :3] * al, al


def star(L, c, r0, r1, n, col, rim, w, rnd):
    pts = []
    for i in range(n * 2):
        a = math.pi * i / n + rnd.uniform(-.05, .05); r = (r1 * rnd.uniform(.72, 1.25) if i % 2 == 0 else r0 * rnd.uniform(.85, 1.1)) * W * 2
        pts.append((c[0] * 2 + math.cos(a) * r, c[1] * 2 + math.sin(a) * r * .92))
    L.d.polygon(pts, fill=col); L.d.line(pts + pts[:2], fill=rim, width=int(w * 2), joint="curve")


def wedge(L, c, a, r0, r1, w, col, rim=None):
    p = lambda an, r: (c[0] * 2 + math.cos(an) * r * W * 2, c[1] * 2 + math.sin(an) * r * W * 2)
    q = [p(a - w, r0), p(a, r1), p(a + w, r0), p(a, r0 * .93)]
    L.d.polygon(q, fill=col, **({"outline": rim, "width": 8} if rim else {}))


INK = (28, 16, 38, 255)
G = SK = None


def draw(pre, out):
    global G, SK
    if G is None:
        G, SK = grain(), noise(260, 3)
    m = json.load(open(pre + "_meta.json")); n = int(os.path.basename(pre)[1:]); rnd = random.Random(n // 3 * 7 + 1)
    tau, shot = m["tau"], m["shot"]; dn = int(tau * 15 + 1e-4)
    c = (m["hit"][0] * W, m["hit"][1] * H)
    img = np.asarray(Image.open(pre + "_rgb.png").convert("RGB").resize((W, H), Image.BICUBIC)).astype(np.float32) / 255
    buf = dict(np.load(pre + "_buf.npz"))
    z = fit(buf["i"][..., 2] * 200)
    wt0 = np.round(buf["i"][..., 1] * 10)
    soft = lambda q, s=1.0: gf(fit(q.astype(np.float32)), s)[..., None]
    people, front = soft(wt0 == 5, 1.2), soft(wt0 >= 2, .8)
    t = np.clip(yy / (H * .62), 0, 1)[..., None]
    sky = hx("#4fa3c4") * (1 - t) + hx("#ffe2ae") * t
    for th, col in ((.52, "#fff1d8"), (.60, "#ffd9b8"), (.66, "#fff8ea")):
        q = np.clip((SK - th) * 40, 0, 1)[..., None]; sky = sky * (1 - q) + hx(col) * q
    g = np.where(z > 150, np.clip(img[..., 1] - np.maximum(img[..., 0], img[..., 2]), 0, 1), 0)[..., None]
    img = (img - g * np.array([0, 1, 0])) + g * sky
    f = (np.clip((z - 9) / 70, 0, 1) ** .8 * .62 * (z < 150))[..., None]
    img = img * (1 - f) + hx("#ffdcb4") * f
    img *= 1 + G[..., None] * (.014 * (1 - people) + .004 * people)
    cover = 0
    if shot in ("run", "hit"):
        if -.30 < tau < -.001:      # the world smears while he flies in
            k = 1 + tau / .30
            L = Lay()
            for _ in range(int(46 * k) + 8):
                y = rnd.uniform(0, H) * 2; x = rnd.uniform(-.2, .9) * W * 2; ln = rnd.uniform(.12, .5) * W * 2; h = rnd.uniform(1.5, 7) * 2
                L.d.polygon([(x, y), (x + ln, y - h), (x + ln, y + h)], fill=(255, 248, 230, int(210 * k)))
            img, _ = L.over(img, 1 - .9 * people)
        if tau >= -.001:
            fade = max(0, 1 - max(0, tau - .75) / .35)
            glow = np.exp(-(np.hypot(xx - c[0], yy - c[1]) / W / .16) ** 2)[..., None] * fade
            img = 1 - (1 - np.clip(img, 0, 1)) * (1 - glow * hx("#fff0c0") * .75 * (1 - people * .8))
            k = (.55, 1.32, 1.18, 1.06)[dn] if dn < 4 else 1.0 + .02 * math.sin(dn * 2)
            k *= fade ** .7
            if k > .08:
                L = Lay()
                star(L, c, .095 * k, .215 * k, 17, (255, 190, 70, 255), INK, 6, rnd)
                star(L, c, .068 * k, .150 * k, 15, (255, 226, 138, 255), (240, 130, 50, 255), 5, rnd)
                img, cover = L.over(img, 1 - front)
    lw = .62 if shot == "blast" else .8 if shot == "end" else 1.0       # finer ink when the figures are small
    ik = K.ink(buf, thick=lw * 15 * buf["i"].shape[1] / 3840 * 1.1, inner=lw * 6.0 * buf["i"].shape[1] / 3840 * 1.1, bg=(.5 + .5 * lw) * 4.0 * buf["i"].shape[1] / 3840 * 1.1, crease=.25)
    ik = np.asarray(Image.fromarray((ik * 255).astype(np.uint8)).resize((W, H), Image.LANCZOS)).astype(np.float32)[..., None] / 255
    ik = ik * (1 - cover)
    img = img * (1 - ik) + hx("#1c1026") * ik
    if shot in ("run", "hit"):
        if -.22 < tau < -.001:       # strokes trailing the fist
            L = Lay(); fx, fy = m["fist"][0] * W * 2, m["fist"][1] * H * 2
            for j in range(9):
                o = (j - 4) * 15 + rnd.uniform(-6, 6); ln = rnd.uniform(260, 620)
                L.d.polygon([(fx + 60, fy + o - 7), (fx + 60 + ln, fy + o * 1.5 - 14), (fx + 60, fy + o + 7)], fill=(255, 252, 240, 235), outline=INK, width=4)
            img, _ = L.over(img, 1 - front)
        if tau >= -.001:
            L = Lay()
            for _ in range(60):
                a = rnd.uniform(0, 2 * math.pi); r0 = rnd.uniform(.36, .52) - .1 * (dn < 4); w = rnd.uniform(.003, .012) * (1.6 if dn < 4 else 1)
                p = lambda an, r: (c[0] * 2 + math.cos(an) * r * W * 2, c[1] * 2 + math.sin(an) * r * W * 2)
                L.d.polygon([p(a, r0), p(a - w, 1.3), p(a + w, 1.3)], fill=(255, 250, 236, int(200 * max(.0, 1 - tau / 1.1))))
            img, _ = L.over(img, 1 - .85 * people)
            if 1 <= dn <= 11:
                L = Lay(); k = .8 + .06 * dn
                for j in range(13):
                    a = -math.pi / 2 + rnd.uniform(-1.5, 1.5) + (math.pi if j % 3 == 0 else 0)
                    if math.cos(a) > -.3:
                        r0 = rnd.uniform(.035, .045) * k; wedge(L, c, a, r0, r0 + rnd.uniform(.02, .055), .085, (255, 255, 250, 255), INK)
                img, _ = L.over(img)
            if dn <= 7:               # shock ring racing outward
                r = (.05 + .13 * dn) * W * 2; L = Lay()
                for wd, col in ((26 - 2 * dn, INK), (14 - dn, (255, 253, 244, 255))):
                    L.d.ellipse([c[0] * 2 - r, c[1] * 2 - r * .62, c[0] * 2 + r, c[1] * 2 + r * .62], outline=col, width=max(3, wd) * 2)
                img, _ = L.over(img, (1 - .9 * front) * max(.25, 1 - dn / 9))
    if shot in ("blast", "champ") or (shot == "hit" and tau > .15):      # the pressure wave, drawn
        for back in (1, 0):
            L = Lay()
            for x0, y0, x1, y1, wd, fr in m["streaks"]:
                if fr == back:
                    continue
                a, b = np.array([x0 * W, y0 * H]) * 2, np.array([x1 * W, y1 * H]) * 2; d = b - a; l = np.hypot(*d) + 1e-3; q = np.array([-d[1], d[0]]) / l * min(26, wd * W * 1.6)
                e = a + d * .72
                L.d.polygon([tuple(a), tuple(e + q), tuple(b), tuple(e - q)], fill=(255, 252, 242, 215 if shot != "champ" else 170))
            img, _ = L.over(img, 1 - .95 * front if back else 1 - .85 * people)
        if shot != "champ":
            L = Lay(); al = max(0, 1 - tau / 1.25)
            for i, rg_ in enumerate(m["ring"]):
                run = []
                for x, y, zz_ in rg_ + [[0, 0, -1]]:
                    if zz_ > .6 and abs(x) < 3 and abs(y) < 3:
                        run.append((x * W * 2, y * H * 2))
                    else:
                        if len(run) > 1:
                            wd = int((30 - 14 * i) * (1 if shot == "blast" else 1.3)); L.d.line(run, fill=(255, 253, 244, int(235 * al)), width=wd, joint="curve")
                        run = []
            img, _ = L.over(img, 1 - .95 * front)
    if shot == "champ":               # nerves: sweat drops and tremble strokes
        L = Lay(); hx_, hy = m["chead"][0] * W * 2, m["chead"][1] * H * 2
        u = m["tau"] - 1.7
        for (dx, dy, s_) in ((-330, 330, 34), (330, 260, 42), (-250, 90, 26)):
            x, y = hx_ + dx, hy + dy + 330 * max(0, u - .1) ** 1.3 * 1.6
            L.d.polygon([(x, y - s_ * 2.0), (x + s_ * .86, y), (x - s_ * .86, y)], fill=INK); L.d.ellipse([x - s_, y - s_ * .7, x + s_, y + s_ * 1.3], fill=INK)
            q = s_ * .74
            L.d.polygon([(x, y - q * 2.0), (x + q * .86, y), (x - q * .86, y)], fill=(170, 226, 255, 255)); L.d.ellipse([x - q, y - q * .7, x + q, y + q * 1.3], fill=(170, 226, 255, 255))
            L.d.ellipse([x - q * .5, y - q * .1, x - q * .05, y + q * .6], fill=(255, 255, 255, 255))
        img, _ = L.over(img)
    img = np.clip(img, 0, 1)
    bl = np.stack([gf(np.clip(img[..., q] - .78, 0, 1), 16) for q in range(3)], 2)
    img = np.clip(img + bl * .55, 0, 1)
    img *= 1 - .22 * np.clip((np.hypot((xx - W / 2) / W, (yy - H / 2) / H) - .42) * 3, 0, 1)[..., None]
    if shot == "hit" and n in (36, 37):    # impact drawing: two-colour negative
        lum = img.mean(2, keepdims=True); hot = np.clip((lum - .42) * 9, 0, 1)
        img = hx("#1c1026") * hot + hx("#ffd23c") * (1 - hot)
        img = np.where(people > .5, hx("#fffdf2") * np.clip((lum - .25) * 6, 0, 1) + hx("#d8232c") * (1 - np.clip((lum - .25) * 6, 0, 1)), img)
        img = img * (1 - ik) + hx("#1c1026") * ik
    Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).save(out)


def film(src, dst):
    """camera shake, punch-in and flash on every frame"""
    os.makedirs(dst, exist_ok=True); D = sorted(glob.glob(src + "/d*.png")); rng = random.Random(8)
    for fr in range(len(D)):
        im = Image.open(D[fr]).convert("RGB"); s = 1.0; dx = dy = 0; fl = 0; sg = 1 if fr % 2 else -1; A = 0
        if 36 <= fr < 58:
            tau = (fr - 36) / 30; A = 46 * math.exp(-tau * 4); s = 1.03 + .07 * math.exp(-tau * 6); fl = {38: .85, 39: .35}.get(fr, 0)
        elif 58 <= fr < 124:                      # the blow keeps rolling: second peak when the houses go
            tau = .1 + (fr - 58) / 30; A = 15 + 40 * math.exp(-abs(tau - .72) * 4.5) - 12 * min(1, max(0, tau - 1.2)); s = 1.055
        elif 124 <= fr < 150:
            A = 9; s = 1.02
        elif fr >= 150:
            A = 7 * math.exp(-(fr - 150) / 12); s = 1.015
        dx, dy = A * sg * rng.uniform(.5, 1), A * -sg * rng.uniform(.3, .8)
        if s != 1 or dx or dy:
            w, h = W / s, H / s; x = min(max(0, (W - w) / 2 + dx), W - w); y = min(max(0, (H - h) / 2 + dy), H - h)
            im = im.resize((W, H), Image.BICUBIC, box=(x, y, x + w, y + h))
        if fl:
            im = Image.blend(im, Image.new("RGB", im.size, (255, 250, 235)), fl)
        im.save("%s/f%04d.png" % (dst, fr), compress_level=1)


if __name__ == "__main__":
    if sys.argv[1] == "film":
        film(sys.argv[2], sys.argv[3])
    else:
        L = sorted(p[:-len("_buf.npz")] for p in glob.glob(sys.argv[2] + "/d*_buf.npz")); os.makedirs(sys.argv[3], exist_ok=True)
        if len(sys.argv) > 4:
            k, n = map(int, sys.argv[4].split("/")); L = L[k::n]
        for p in L:
            draw(p, sys.argv[3] + "/" + os.path.basename(p) + ".png")
    print("OK")
