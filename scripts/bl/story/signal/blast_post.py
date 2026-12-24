"""Paint ink, impact and motion strokes on every drawing of blast, then add camera shake.
usage: python3 blast_post.py draw <indir> <outdir> [k/n | a,b]   |   python3 blast_post.py film <outdir> <framedir> <metadir>"""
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
    m = json.load(open(pre + "_meta.json")); n = int(os.path.basename(pre)[1:]); rnd = random.Random(n // 4 * 7 + 1)
    tau, shot = m["tau"], m["shot"]; dn = int(tau * 15 + 1e-4)
    c = (m["hit"][0] * W, m["hit"][1] * H)
    fight = shot[0] == "f"; age = m["age"] if fight else tau; pw = m["power"] / 1.6 if fight else 1.0; big = pw > .95; struck = (shot == "hit" or fight) and -.001 <= age < 1.1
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
    if struck:
            fade = math.exp(-age * (7 if big else 13)) * (.4 + .6 * pw)
            glow = np.exp(-(np.hypot(xx - c[0], yy - c[1]) / W / (.16 * (.35 + .65 * pw))) ** 2)[..., None] * fade
            img = 1 - (1 - np.clip(img, 0, 1)) * (1 - glow * hx("#fff0c0") * .75 * (1 - people * .8))
            core = math.exp(-age * (17 if big else 26))                                  # white-hot point, gone in a blink
            if core > .02:
                d_ = np.hypot(xx - c[0], (yy - c[1]) * 1.15) / W
                img = 1 - (1 - np.clip(img, 0, 1)) * (1 - np.clip((np.exp(-(d_ / (.035 * (.5 + .5 * pw))) ** 2) * 1.3 + np.exp(-(d_ / (.15 * pw)) ** 2) * .55) * core, 0, 1)[..., None] * hx("#fff6dc"))
    lw = .62 if shot == "blast" else .8 if shot in ("end", "f1", "f2", "f4", "o_two", "o_days") else 1.0       # finer ink when the figures are small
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
    if fight and 0 < m["next"][0] < .10:          # strokes trailing whichever fist is on its way
        L = Lay(); _, sg, fx, fy = m["next"]; fx, fy = fx * W * 2, fy * H * 2; k = 1 - m["next"][0] / .10; q = 1.5 if shot == "f4" else .8
        for j in range(7):
            o = (j - 3) * 15 * q + rnd.uniform(-6, 6); ln = rnd.uniform(200, 460) * q * (.4 + .6 * k)
            L.d.polygon([(fx - sg * 50, fy + o - 6 * q), (fx - sg * (50 + ln), fy + o * 1.4), (fx - sg * 50, fy + o + 6 * q)], fill=(255, 252, 240, 235), outline=INK, width=3)
        img, _ = L.over(img, 1 - front)
    if struck and big:
            L = Lay()
            for _ in range(60):
                a = rnd.uniform(0, 2 * math.pi); r0 = rnd.uniform(.36, .52) - .1 * (age < .27); w = rnd.uniform(.003, .012) * (1.6 if age < .27 else 1)
                p = lambda an, r: (c[0] * 2 + math.cos(an) * r * W * 2, c[1] * 2 + math.sin(an) * r * W * 2)
                L.d.polygon([p(a, r0), p(a - w, 1.3), p(a + w, 1.3)], fill=(255, 250, 236, int(200 * max(.0, 1 - age / 1.1))))
            img, _ = L.over(img, 1 - .85 * people)
    if tau >= -.001 and m["air"]:         # rings of squeezed air around the punch, half behind and half in front of the men
        for front_half in (0, 1):
            L = Lay()
            for pts, u in m["air"]:
                if not front_half and min(q_[2] for q_ in pts) > .5:            # the squeezed air itself is a little milky
                    L.d.polygon([(q_[0] * W * 2, q_[1] * H * 2) for q_ in pts], fill=(255, 252, 240, int(70 * math.exp(-u * 9))))
                al = max(0, 1 - u / .62) ** 1.3; Wd = (5 + 34 * math.exp(-u * 7)) * 2
                for i in range(60):
                    (x0, y0, z0, f0), (x1, y1, z1, f1) = pts[i], pts[i + 1]
                    if (f0 or f1) != front_half or min(z0, z1) < .5 or max(abs(x0), abs(x1)) > 3:
                        continue
                    wd = max(1, int(Wd * (.35 + .65 * abs(math.sin(i / 60 * 2 * math.pi + u * 5))) * (.7 + .5 * front_half)))
                    a, b = (x0 * W * 2, y0 * H * 2), (x1 * W * 2, y1 * H * 2)
                    L.d.line([a, b], fill=(255, 254, 248, int(225 * al)), width=wd); L.d.ellipse([a[0] - wd / 2, a[1] - wd / 2, a[0] + wd / 2, a[1] + wd / 2], fill=(255, 254, 248, int(225 * al)))
            img, _ = L.over(img, None if front_half else 1 - .95 * people)
    if struck and age < .75:                                 # chips thrown off the contact
        L = Lay(); rs = random.Random(77 + int(c[0]) if False else 77 + round((tau - age) * 60)); zs = .30 + .70 * pw
        for _ in range(int(95 * pw ** 1.2)):
            a = rs.uniform(0, 2 * math.pi); v = rs.uniform(.25, 1.5); life = rs.uniform(.18, .7); dr = rs.uniform(4, 8); q = rs.uniform(1.5, 5)
            if age > life * (.5 + .5 * pw):
                continue
            pos = lambda u: (c[0] * 2 + math.cos(a) * v * (1 - math.exp(-dr * u)) / dr * W * 5.2 * zs, c[1] * 2 + (math.sin(a) * v * .8 * (1 - math.exp(-dr * u)) / dr + .28 * u * u) * W * 5.2 * zs)
            A_, B_ = pos(max(0, age - .035)), pos(age); dx, dy = B_[0] - A_[0], B_[1] - A_[1]; l = math.hypot(dx, dy) + 1e-3; q *= 2 * max(.1, 1 - .6 * age / life) * (.6 + .4 * pw); nx, ny = -dy / l * q, dx / l * q
            M_ = (A_[0] + dx * .7, A_[1] + dy * .7)
            L.d.polygon([A_, (M_[0] + nx, M_[1] + ny), B_, (M_[0] - nx, M_[1] - ny)], fill=(255, 250, 232, 255), **({"outline": INK, "width": 4} if q > 5 and l > 60 else {}))
        img, _ = L.over(img)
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
    if shot in ("champ", "o_face"):               # nerves: sweat drops and tremble strokes
        L = Lay(); hx_, hy = m["chead"][0] * W * 2, m["chead"][1] * H * 2
        u = m["tau"] - 1.7 if shot == "champ" else m["i"][0] / 15 * .45
        for (dx, dy, s_) in ((-330, 330, 34), (330, 260, 42), (-250, 90, 26)):
            x, y = hx_ + dx, hy + dy + 330 * max(0, u - .1) ** 1.3 * 1.6
            L.d.polygon([(x, y - s_ * 2.0), (x + s_ * .86, y), (x - s_ * .86, y)], fill=INK); L.d.ellipse([x - s_, y - s_ * .7, x + s_, y + s_ * 1.3], fill=INK)
            q = s_ * .74
            L.d.polygon([(x, y - q * 2.0), (x + q * .86, y), (x - q * .86, y)], fill=(170, 226, 255, 255)); L.d.ellipse([x - q, y - q * .7, x + q, y + q * 1.3], fill=(170, 226, 255, 255))
            L.d.ellipse([x - q * .5, y - q * .1, x - q * .05, y + q * .6], fill=(255, 255, 255, 255))
        img, _ = L.over(img)
    if shot == "o_days":              # days race backwards: noon, dusk, night with lit windows, dawn
        a = (m["i"][0] * 3 / m["i"][1]) % 1; k = .5 - .5 * math.cos(2 * math.pi * a); lum = img.mean(2, keepdims=True); warm = np.clip((img[..., :1] - img[..., 2:]) * 3 - .9, 0, 1) * np.clip((lum - .55) * 4, 0, 1) * (z < 150)[..., None]
        img = img * (1 - k) + (img * hx("#5a64b0") * .72 + warm * hx("#ffcf70") * .5) * k
    img = np.clip(img, 0, 1)
    bl = np.stack([gf(np.clip(img[..., q] - .78, 0, 1), 16) for q in range(3)], 2)
    img = np.clip(img + bl * .55, 0, 1)
    img *= 1 - .22 * np.clip((np.hypot((xx - W / 2) / W, (yy - H / 2) / H) - .42) * 3, 0, 1)[..., None]
    fr = round(age * m["fps"])
    if (shot in ("hit", "blast") or fight and big) and 5 <= fr and age < .55:              # the air itself bends where the front passes
        d_ = np.hypot(xx - c[0], yy - c[1]) + 1e-3; Rr = (.05 + 1.5 * age) * W * (1 if shot != "blast" else .6); wd = .035 * W * (1 + 2 * age)
        q = np.exp(-((d_ - Rr) / wd) ** 2) * 26 * math.exp(-age * 3.5)
        from scipy.ndimage import map_coordinates as mc
        Y, X = yy - (yy - c[1]) / d_ * q, xx - (xx - c[0]) / d_ * q
        img = np.stack([mc(img[..., k_], [Y, X], order=1, mode="nearest") for k_ in range(3)], 2) + (np.exp(-((d_ - Rr) / (wd * .5)) ** 2) * .10 * math.exp(-age * 4))[..., None]
    if struck and (big and fr < 5 or .6 < pw < .95 and fr < 2):              # impact drawings: silhouettes and ink splinters, then the same reversed
        pm = soft(wt0 == 5, .7); rk = soft(wt0 == 2, .7)
        L = Lay(); rs = random.Random(5 + fr // 3)
        for k_ in range(120):
            a = rs.gauss(0, .42) + (math.pi if k_ % 2 else 0) if k_ % 5 else rs.uniform(0, 2 * math.pi)
            r0 = rs.uniform(.0, .07); r1 = r0 + rs.uniform(.08, .55) * (1.2 if k_ % 5 else .55); wedge(L, c, a, r0, r1, rs.uniform(.012, .06), (0, 0, 0, 255))
        _, sp = L.over(img); sp = sp * (1 - pm)
        lum = img.mean(2, keepdims=True); bgl = np.clip((.36 - lum) * 14, 0, 1) * .16
        hm = pre + "_hero.png"
        left = (np.asarray(Image.open(hm).resize((W, H), Image.BILINEAR)) > 100)[..., None] if os.path.exists(hm) else (xx < c[0] - .004 * W)[..., None]                                      # the hero stays light, the attacker is a black shape
        paper, dark = hx("#f3e6cb"), hx("#1b1838")
        base = paper * (1 - bgl) + dark * bgl
        base = base * (1 - np.maximum(sp, rk * .92)) + dark * np.maximum(sp, rk * .92)
        fig = np.where(left, hx("#fffdf6"), dark); base = base * (1 - pm) + fig * pm
        ln = np.where((pm > .5) & ~left, 0, ik) * pm; base = base * (1 - ln) + dark * ln
        edge = np.where(~left, ik * pm, 0); base = base * (1 - edge * .8) + paper * edge * .8
        img = base if fr < (3 if big else 1) else (1 - base) * .92 + hx("#3a1420") * .10
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
    if m.get("nums"):
        import ep_post as E
        for q in m["nums"]:
            x, y, zz = q["p"]; ppm = m["fx"] * W; sz = min(max(.30 * ppm / zz, 90), 190) * q["pop"]; y_ = max(y * H, 200)
            if q["t"] == "?":
                ImageDraw.Draw(im).text((x * W, y_), "?", font=E.ImageFont.truetype(E.FB, int(sz)), fill="#fff4e0", anchor="ms", stroke_width=int(sz * .13), stroke_fill="#1c1026")
            else:
                v = int(q["t"].replace(",", "")); col = "#ff5a5a" if v == 0 else "#ffd24a" if v > 9000 else "#ffffff"; ImageDraw.Draw(im).text((x * W, y_), q["t"], font=E.ImageFont.truetype(E.FB, int(sz)), fill=col, anchor="ms", stroke_width=max(2, int(sz * .13)), stroke_fill="#1c1026")
    im.save(out)


def film(src, dst):
    """camera shake, punch-in and flash on every frame"""
    os.makedirs(dst, exist_ok=True); D = sorted(glob.glob(src + "/d*.png")); rng = random.Random(8)
    for fr in range(len(D)):
        m = json.load(open(os.path.join(sys.argv[4], "d%03d_meta.json" % fr))); tau, shot = m["tau"], m["shot"]
        im = Image.open(D[fr]).convert("RGB"); s = 1.0; fl = 0; A = 0; ph = fr / m["fps"] * 2 * math.pi
        if shot == "hit":
            A = 44 * math.exp(-tau * 4); s = 1.03 + .07 * math.exp(-tau * 6); fl = {5: .55, 6: .25, 7: .1}.get(round(tau * m["fps"]), 0)
        elif shot == "blast":                      # second peak when the houses go
            A = 13 + 34 * math.exp(-abs(tau - .72) * 4.5) - 11 * min(1, max(0, tau - 1.2)); s = 1.055
        elif shot == "champ":
            A = 7; s = 1.02
        elif shot == "end":
            A = 5 * math.exp(-(tau - 2.6) * 3) + 15 * math.exp(-max(0, tau - 3.42) * 7) * (tau > 3.42); s = 1.02
        elif shot[0] == "f":
            q = m["power"] / 1.6; A = 3 + 46 * q ** 1.6 * math.exp(-m["age"] * 6); s = 1.025 + .06 * q * q * math.exp(-m["age"] * 8)
            if q > .95:
                fl = {5: .5, 6: .22, 7: .1}.get(round(m["age"] * m["fps"]), 0); v = m["age"] - .13 * .08 - .62; A += 30 * math.exp(-abs(v) * 6) * (v > -.02)      # he hits the ground
        dx = A * (.7 * math.sin(ph * 13.3) + .5 * math.sin(ph * 21.7 + 1)); dy = A * .75 * (.7 * math.sin(ph * 15.1 + 2) + .5 * math.sin(ph * 24.9))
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
