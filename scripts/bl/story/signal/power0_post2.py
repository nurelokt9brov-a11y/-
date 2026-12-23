"""POWER 0 v2 - 2D post for the 5.6 s 3D test: grade, shake, flash, inverted frame, speed lines,
drawn impact burst, cartoon smoke puffs, sparks, power tags.
usage: python3 power0_post2.py <render_dir> <audio.wav> <out.mp4>"""
import sys, os, json, math, random, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageEnhance

RD, AUD, OUT = sys.argv[1:4]
FPS, DUR = 30, 5.6
W, H = 1920, 1080
TI = 1.5
FB = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
LAST = 166
font = lambda s: ImageFont.truetype(FB, s)
rnd = random.Random(1)


def src(f):
    f = min(f // 2 * 2, LAST)
    while f > 0 and not os.path.exists(os.path.join(RD, "f_%04d.png" % f)):
        f -= 2
    return f


def load(f):
    im = Image.open(os.path.join(RD, "f_%04d.png" % f)).convert("RGB").resize((W, H), Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(1.6, 60, 2))
    a = np.asarray(im).astype(np.float32) / 255
    a = a ** 0.86                                   # lift: the references are bright
    g = a.mean(axis=2, keepdims=True)
    a = g + (a - g) * 1.18                          # punchier colour
    a = a * np.array([1.03, 1.0, 0.97])
    return np.clip(a, 0, 1)


def tagmeta(f):
    p = os.path.join(RD, "f_%04d.json" % f)
    return json.load(open(p)) if os.path.exists(p) else {}


def speed_lines(cx, cy, n=90, alpha=150, inner=0.28):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for k in range(n):
        a = rnd.uniform(0, 2 * math.pi)
        r0 = rnd.uniform(inner, inner + 0.2) * W
        r1 = W * 1.2
        w = rnd.uniform(0.004, 0.02)
        p0 = (cx + math.cos(a) * r0, cy + math.sin(a) * r0)
        pa = (cx + math.cos(a - w) * r1, cy + math.sin(a - w) * r1)
        pb = (cx + math.cos(a + w) * r1, cy + math.sin(a + w) * r1)
        d.polygon([p0, pa, pb], fill=(255, 255, 255, alpha))
    return ov


def tag(d, x, y, text, col, glitch=False):
    f = font(40)
    tw = d.textlength(text, font=f)
    x0, y0 = x - tw / 2 - 22, y - 70
    d.rounded_rectangle([x0, y0, x0 + tw + 44, y0 + 62], 14, fill=(12, 14, 24, 215), outline=col, width=4)
    ox = rnd.randint(-6, 6) if glitch else 0
    d.text((x0 + 22 + ox, y0 + 6), text, font=f, fill=col)
    d.polygon([(x - 12, y0 + 62), (x + 12, y0 + 62), (x, y0 + 78)], fill=col)



def burst(d, cx, cy, k):
    """drawn anime impact: thick white tapered spikes with ink edges"""
    n = 22
    for i in range(n):
        ang = 2 * math.pi * i / n + rnd.uniform(-0.1, 0.1)
        r0 = 40 + 30 * k
        r1 = rnd.uniform(260, 520) * (1 + 0.6 * k)
        w = rnd.uniform(0.05, 0.11)
        p = [(cx + math.cos(ang - w) * r0, cy + math.sin(ang - w) * r0), (cx + math.cos(ang) * r1, cy + math.sin(ang) * r1),
             (cx + math.cos(ang + w) * r0, cy + math.sin(ang + w) * r0)]
        d.polygon(p, fill=(255, 252, 240, 240), outline=(20, 15, 15, 255))


def sparks(d, cx, cy, u):
    for i in range(26):
        ang = rnd.uniform(0, 2 * math.pi)
        r = (120 + rnd.uniform(0, 520)) * u
        L = rnd.uniform(30, 90) * (1 - u)
        x, y = cx + math.cos(ang) * r, cy + math.sin(ang) * r
        d.line([(x, y), (x + math.cos(ang) * L, y + math.sin(ang) * L)], fill=(255, 220, 120, int(255 * (1 - u))), width=5)


def puffs(d, x0, y0, u, side):
    """cartoon smoke: cream circles with dark rims rolling outward along the ground"""
    pr = random.Random(7 + side)
    for i in range(34):
        q = pr.uniform(0, 1)
        dx = side * (30 + q * 950 * (0.25 + u))
        dy = -pr.uniform(0, 160) * (0.3 + u) * (1 - 0.5 * q)
        r = (55 + pr.uniform(30, 110)) * (0.45 + 1.1 * u) * (1.15 - 0.4 * q)
        a = int(205 * (1 - u) ** 0.9)
        x, y = x0 + dx, y0 + dy
        sh = 0.9 + 0.1 * pr.uniform(-1, 1)
        d.ellipse([x - r, y - r * sh, x + r, y + r * sh], fill=(int(214 * sh), int(200 * sh), int(184 * sh), a),
                  outline=(90, 72, 64, a // 2), width=3)


GLOW = {}


def glow_xy(a, fx, fy):
    """centre of the fist's golden glow in the rendered frame (bright, warm, low-blue pixels); fallback fx, fy"""
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    m = (r > 0.85) & (g > 0.72) & (b < 0.75) & (r - b > 0.22)
    m[:int(H * 0.08)] = False
    ys, xs = np.nonzero(m)
    if len(xs) < 400:
        return fx, fy
    return float(np.median(xs)), float(np.median(ys))


def frame(f):
    t = f / FPS
    sf = src(f)
    a = load(sf)
    meta = tagmeta(sf)
    A = 34 * math.exp(-(t - TI) * 5.0) if t >= TI else 0.0
    if 0.75 <= t < 0.95:
        A += 10  # take-off thud
    if A > 0.5:
        dx, dy = int(rnd.uniform(-A, A)), int(rnd.uniform(-A, A))
        a = np.roll(np.roll(a, dy, axis=0), dx, axis=1)
    im = Image.fromarray((a * 255).astype(np.uint8))
    sid = meta.get("sid", "")
    tg = meta.get("tags", {})
    if 0.9 <= t < TI:
        sl = speed_lines(W / 2, H * 0.45, alpha=120)
        im.paste(sl, (0, 0), sl)
    if TI <= t < TI + 0.35:
        sl = speed_lines(W / 2, H * 0.45, alpha=190, inner=0.2)
        im.paste(sl, (0, 0), sl)
    d = ImageDraw.Draw(im, "RGBA")
    if sid == "c3_catch" and tg:
        hx, hy = tg["hero"][0] * W, tg["hero"][1] * H
        cx_, cy_ = tg["champ"][0] * W, tg["champ"][1] * H
        px, py = glow_xy(a, (hx + cx_) / 2, max(hy, cy_) + 0.3 * H)  # fist-in-palm: the glowing fist
        k = (t - TI) * FPS
        if 1 <= k < 6:
            burst(d, px, py, k / 6)
        if t - TI < 0.45:
            sparks(d, px, py, (t - TI) / 0.45)
        u = min(1.0, (t - TI) / 0.9)
        puffs(d, px, H * 0.97, u, -1)
        puffs(d, px, H * 0.97, u, 1)
    if sid in ("c1_jump", "c3_catch", "c6_street") and tg:
        pos = {kk: list(tg[kk]) for kk in ("champ", "hero")}
        gap = abs(pos["champ"][0] - pos["hero"][0]) * W
        if gap < 330:  # keep the two tags apart: champion's to his side, hero's to his
            sgn = 1 if pos["hero"][0] >= pos["champ"][0] else -1
            pos["hero"][0] += sgn * (330 - gap) / 2 / W
            pos["champ"][0] -= sgn * (330 - gap) / 2 / W
        for kk, txt, col in (("champ", "POWER 9,999", (255, 205, 80)), ("hero", "POWER 0", (255, 80, 80))):
            x, y, z = pos[kk]
            if z > 0 and 0.05 < x < 0.95 and 0.12 < y < 1.0:
                tag(d, x * W, y * H, txt, col)
    k = int(round((t - TI) * FPS))
    if 0 <= k < 2:
        im = Image.blend(im, Image.new("RGB", (W, H), (255, 250, 235)), 0.92 - 0.3 * k)
    elif k == 2:
        g = ImageOps.invert(ImageOps.grayscale(im)).point(lambda v: 255 if v > 120 else 0)
        im = g.convert("RGB")
    return im


def main():
    n = int(DUR * FPS)
    cmd = ["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", str(FPS),
           "-i", "-", "-i", AUD, "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-shortest", OUT]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(n):
        p.stdin.write(frame(f).convert("RGB").tobytes())
    p.stdin.close()
    p.wait()
    print("done", OUT)


if __name__ == "__main__":
    main()
