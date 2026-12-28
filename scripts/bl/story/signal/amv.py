"""python3 amv.py <scratch> <part k/n | still t,t,..> : a fast cut to music out of the pictures already drawn. Colour with single blows first, then the drop: black and white, a cut on every beat"""
import sys, os, bisect, numpy as np
from PIL import Image, ImageDraw, ImageFilter
SP = sys.argv[1]; W, H, FPS = 1440, 1080, 30; B = .61224; DROP = 16 * B; END = 28.9
DIR = dict(c="a_city", g="f_anim", t="a_top", o="a_out", p="x_p0", q="x_p1"); HAVE = {k: sorted(int(f[:4]) for f in os.listdir("%s/%s" % (SP, d)) if f[:4].isdigit()) for k, d in DIR.items()}
b = lambda n: n * B
# from second, set, picture from, to, middle of the crop x, y (0..1), zoom, extra
SH = [
    (0.00, "c", 0, 14, .47, .5, 1.05, "hit"), (.20, "c", 16, 17, .5, .5, 1.0, "raw"), (.30, "c", 24, 25, .5, .5, 1.1, "raw inv"), (.40, "c", 27, 60, .45, .55, 1.0, "hit"),
    (1.00, "c", 224, 290, .55, .5, 1.0, "teal pop bolt"),
    (b(4), "t", 114, 118, .5, .5, 1.05, "hit raw"), (b(4) + .13, "t", 119, 121, .5, .5, 1.2, "raw inv"), (b(4) + .22, "t", 122, 143, .5, .5, 1.0, "hit"),
    (3.06, "g", 52, 60, .60, .45, 1.0, "slow pop"), (4.28, "g", 60, 65, .55, .45, 1.0, "bolt pop teal"),
    (b(8), "g", 70, 78, .5, .6, 1.0, "hit strike"), (5.42, "g", 78, 83, .5, .6, 1.0, "slow pop heat"),
    (b(12), "g", 84, 85, .5, .5, 1.0, "raw hit"), (b(12) + .1, "g", 86, 96, .5, .55, 1.0, "hit"), (b(13), "g", 97, 107, .5, .5, 1.1, "hit teal"), (b(14), "g", 108, 118, .45, .5, 1.0, "hit"), (b(15), "g", 119, 128, .42, .5, 1.0, "hit bolt"), (b(15.6), "g", 128, 131, .42, .5, 1.25, "strobe bolt"),
    (b(16), "g", 132, 141, .42, .5, 1.0, "hit bw"), (b(17), "g", 141, 149, .42, .5, 1.0, "hit bw"), (b(18), "k", 0, 0, .5, .5, 1, "spark"), (b(18.5), "g", 148, 179, .5, .5, 1.0, "hit bw"),
    (b(20), "c", 841, 911, .5, .5, 1.0, "hit bw beat"),
    (b(24), "p", 176, 196, .45, .55, 1.15, "hit bw"), (b(25), "p", 212, 232, .45, .55, 1.15, "hit bw"), (b(26), "p", 236, 254, .45, .55, 1.2, "hit bw"), (b(27), "p", 281, 299, .45, .5, 1.05, "hit bw lines"),
    (b(28), "g", 60, 65, .55, .45, 1.0, "bw rush bolt"), (b(30), "t", 104, 116, .5, .5, 1.05, "bw rush"), (b(30.8), "t", 117, 118, .5, .5, 1.0, "raw hit"), (b(31), "t", 122, 143, .5, .5, 1.0, "hit bw"),
    (b(32), "t", 146, 183, .5, .5, 1.1, "hit bw dark"), (b(33), "t", 184, 221, .5, .5, 1.1, "hit bw dark"), (b(34), "t", 228, 293, .5, .5, 1.05, "hit bw beat"),
    (b(36), "p", 48, 74, .5, .5, 1.0, "hit bw"), (b(37), "p", 74, 118, .5, .5, 1.0, "hit bw beat"),
    (b(38), "t", 296, 380, .55, .55, 1.1, "hit bw slow"), (b(40), "t", 1012, 1090, .52, .5, 1.0, "hit bw beat"), (b(41.5), "t", 1100, 1180, .25, .75, 1.5, "bw"),
    (b(42), "q", 650, 668, .45, .5, 1.05, "hit bw"), (b(43), "q", 700, 722, .5, .5, 1.05, "hit bw"), (b(44), "p", 126, 146, .6, .5, 1.05, "hit bw"), (b(44.8), "o", 60, 100, .5, .5, 1.05, "hit bw lines"),
    (27.80, "g", 63, 64, .55, .45, 1.15, "raw inv bolt"), (27.93, "g", 63, 65, .55, .45, 1.0, "hit bw bolt"), (28.3, "k", 0, 0, .5, .5, 1, "")]
T0 = [s[0] for s in SH]; BEAT = [b(n) for n in range(16, 46)]; POPS = [1.5, 2.0, 2.3, 3.42, 4.0, 4.3, 4.6, 5.8, 6.4, 6.9, 7.2]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); scr = lambda a, c: 1 - (1 - np.clip(a, 0, 1)) * (1 - np.clip(c, 0, 1)); VIG = (1 - .38 * (np.hypot((xx - W / 2) / W, (yy - H / 2) / H) / .7) ** 2.5)[..., None]


def pic(k, f, cx, cy, z, dx, dy, rot):
    l = HAVE[k]; f = l[max(0, bisect.bisect_right(l, f) - 1)]; im = Image.open("%s/%s/%04d.%s" % (SP, DIR[k], f, "jpg" if k in "pq" else "png")).convert("RGB"); w, h = im.size; ch = h / z; cw = ch * W / H
    x = np.clip(cx * w + dx * w, cw / 2, w - cw / 2) - cw / 2; y = np.clip(cy * h + dy * h, ch / 2, h - ch / 2) - ch / 2
    if abs(rot) > .05: im = im.rotate(rot, Image.BICUBIC, center=(x + cw / 2, y + ch / 2))
    return np.asarray(im.resize((W, H), Image.BICUBIC, box=(x, y, x + cw, y + ch)), np.float32) / 255


def bolts(rn, a, c, n=5, amp=.16, width=9):
    """forked lightning from point a to point c"""
    im = Image.new("L", (W, H)); d = ImageDraw.Draw(im)
    def go(p, q, w, dep):
        pts = [np.array(p, float), np.array(q, float)]; am = amp * np.hypot(*(pts[1] - pts[0]))
        for _ in range(6):
            o = [pts[0]]
            for u, v in zip(pts, pts[1:]): m = (u + v) / 2; e = v - u; nrm = np.array([-e[1], e[0]]) / (np.hypot(*e) + 1e-6); o += [m + nrm * rn.normal() * am, v]
            pts = o; am *= .52
        for i, (u, v) in enumerate(zip(pts, pts[1:])): d.line([tuple(u), tuple(v)], fill=255, width=max(1, int(w * (1 - .6 * i / len(pts)))))
        if dep:
            for _ in range(3): j = rn.integers(8, len(pts) - 8); e = pts[-1] - pts[0]; an = rn.uniform(-1, 1); go(pts[j], pts[j] + .38 * np.array([e[0] * np.cos(an) - e[1] * np.sin(an), e[0] * np.sin(an) + e[1] * np.cos(an)]), w * .5, dep - 1)
    for _ in range(n): go(a(), c(), width, 1)
    return im


def lit(o, im, near, k=1.0):
    g = lambda s, q: np.clip(np.asarray(im.resize((W // 4, H // 4)).filter(ImageFilter.GaussianBlur(s / 4)).resize((W, H)), np.float32)[..., None] / 255 * q, 0, 1)
    return scr(scr(scr(o, g(60, 2.2) * near * .75 * k), g(14, 1.7) * near * k), np.asarray(im, np.float32)[..., None] / 255 * k)


def streaks(rn, slope=-.32, n=70):
    """long lines of speed over the whole picture"""
    im = Image.new("L", (W, H)); d = ImageDraw.Draw(im)
    for _ in range(n):
        x = rn.uniform(-W, W); y = rn.uniform(-.3 * H, 1.3 * H); L = rn.uniform(.4, 1.6) * W; w = rn.choice([2, 3, 5, 9, 18], p=[.3, .3, .2, .13, .07]); d.polygon([(x, y), (x + L * .5, y + slope * L * .5 - w / 2), (x + L, y + slope * L), (x + L * .5, y + slope * L * .5 + w / 2)], fill=int(rn.uniform(90, 255)))
    return np.asarray(im.filter(ImageFilter.GaussianBlur(1.2)), np.float32)[..., None] / 255


def rays(rn, cx, cy, n=110, r0=.42):
    im = Image.new("L", (W, H)); d = ImageDraw.Draw(im)
    for _ in range(n):
        a = rn.uniform(0, 6.283); r = H * rn.uniform(r0, r0 + .35); w = rn.uniform(.002, .014); d.polygon([(cx + r * np.cos(a), cy + r * np.sin(a)), (cx + 2 * W * np.cos(a - w), cy + 2 * W * np.sin(a - w)), (cx + 2 * W * np.cos(a + w), cy + 2 * W * np.sin(a + w))], fill=255)
    return np.asarray(im.filter(ImageFilter.GaussianBlur(.8)), np.float32)[..., None] / 255


def frame(n):
    t = n / FPS; i = max(0, bisect.bisect_right(T0, t + 1e-4) - 1); t0, k, f0, f1, cx, cy, z, fx = SH[i]; t1 = T0[i + 1] if i + 1 < len(SH) else END; u = np.clip((t - t0) / (t1 - t0), 0, 1); a = t - t0; fx = fx.split(); rn = np.random.default_rng(n * 13 + 5); fr = n - int(np.ceil(t0 * FPS - 1e-3)); on = t >= DROP - 1e-3
    if k == "k":
        o = np.zeros((H, W, 3), np.float32)
        if "spark" in fx:
            r = np.hypot(xx - W * (.2 + .6 * u), yy - H * (.62 - .3 * u)); o = scr(o, (np.exp(-r / 14) * 2.2 + np.exp(-r / 90) * .5 + np.exp(-np.abs(yy - H * (.62 - .3 * u)) / 3 - np.abs(xx - W * (.2 + .6 * u)) / 260))[..., None])
        return o
    last = max([p for p in (BEAT if on and "beat" in fx else POPS if "pop" in fx else []) if p <= t + 1e-3] + [t0 if "hit" in fx or "strobe" in fx else -9]); e = max(0, t - last); kick = np.exp(-e * 9); sh = np.exp(-e * 7) * (.022 if "hit" in fx or "beat" in fx else .006) + (.007 if "rush" in fx else 0) + .0012
    v = u ** .75 if "hit" in fx else u; o = pic(k, int(round(f0 + (f1 - f0) * v)), cx, cy, max(1.0, z * (1.03 + .05 * u + (.20 if "hit" in fx else .10) * kick)), *(rn.normal(size=2) * sh), rn.normal() * sh * 55)
    if "raw" not in fx:
        if kick > .25 and ("hit" in fx or "pop" in fx):                      # the colours come apart for a moment
            s = int(26 * kick); o = np.stack([np.roll(o[..., 0], s, 1), o[..., 1], np.roll(o[..., 2], -s, 1)], 2)
        if not on:
            l = o.mean(2, keepdims=True); o = np.clip(l + (o - l) * 1.45, 0, 1); o = np.clip((o - .5) * 1.22 + .5, 0, 1)
            if "teal" in fx: l = o.mean(2, keepdims=True); o = o * .45 + .55 * np.clip(np.concatenate([l ** 2.2 * .75, l ** 1.05 * 1.05, l ** .95 * 1.0], 2), 0, 1)
            if "heat" in fx: o = np.clip(o * np.array([1.18, .92, .72]), 0, 1)
        if "lines" in fx: o = np.clip(o - .0, 0, 1); o = scr(o, rays(rn, W * .5, H * .45) * .9)
        if "rush" in fx: s = streaks(rn); o = scr(o * (1 - .55 * np.clip(np.abs(yy / H - .48) * 2.2, 0, 1))[..., None], s * np.clip(np.hypot((xx / W - .5) / .36, (yy / H - .5) / .42) - .55, 0, 1)[..., None])
    if on and "raw" not in fx:
        l = (o @ np.array([.30, .56, .14], np.float32))[..., None]; lo, hi = np.percentile(l[::8, ::8], (4, 97)); l = np.clip((l - lo) / max(.2, hi - lo), 0, 1); l = l * l * (3 - 2 * l) * .55 + l * .45
        if "dark" in fx: l = l * np.clip(.12 + (yy / H - .30) * 2.6, .10, 1)[..., None]
        o = np.repeat(l, 3, 2)
    if "bolt" in fx and (rn.random() < .75 or kick > .4):
        ang = rn.uniform(0, 6.283); C = (W * .5, H * .5); pt = lambda r0, r1: (lambda q, r: (C[0] + W * r * np.cos(q), C[1] + H * r * np.sin(q)))(rn.uniform(0, 6.283), rn.uniform(r0, r1))
        o = lit(o, bolts(rn, lambda: pt(.30, .45), lambda: pt(.62, .85), 5, .13, 8), np.array([1, 1, 1]) if on else np.array([.15, 1, .85]), .95)
    if "strike" in fx and fr < 12: o = lit(o * (.35 if fr % 4 < 2 else 1), bolts(rn, lambda: (W * rn.uniform(.35, .7), -60), lambda: (W * rn.uniform(.44, .56), H * .72), 2, .10, 24), np.array([.2, 1, .8]), 1.0 - .05 * fr)
    if "strobe" in fx and fr % 4 < 2: o = 1 - o
    if "inv" in fx: o = 1 - o.mean(2, keepdims=True).repeat(3, 2)
    if "hit" in fx and "raw" not in fx or "beat" in fx:                          # a blow: a negative, then light
        j = int(round(e * FPS)); big = "hit" in fx and last == t0
        if j == 0 and big: o = 1 - o if on else scr(o, .75)
        elif j == 1: o = scr(o, .45 if big else .22)
        elif j == 2: o = scr(o, .18)
    o = o * VIG + rn.normal(size=(H // 2, W // 2, 1)).repeat(2, 0).repeat(2, 1) * (.030 if on else .014)
    return o


if __name__ == "__main__":
    save = lambda n, p: Image.fromarray((np.clip(frame(n), 0, 1) * 255).astype(np.uint8)).save(p, quality=96, subsampling=0)
    if sys.argv[2] == "still": [save(int(round(float(x) * FPS)), "%s/amv_s/%03d.jpg" % (SP, j)) for j, x in enumerate(sys.argv[3].split(","))]
    else:
        k, m = map(int, sys.argv[2].split("/")); [save(n, "%s/amv/%04d.jpg" % (SP, n)) for n in range(k, int(END * FPS), m) if not os.path.exists("%s/amv/%04d.jpg" % (SP, n))]
