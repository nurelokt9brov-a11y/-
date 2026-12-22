"""POWER 0 test - 2D post: grade, shake, impact flashes, speed lines, power tags, scanner insert, rewind.
usage: python3 power0_post.py <render_dir> <audio.wav> <out.mp4>"""
import sys, os, json, math, random, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageEnhance

RD, AUD, OUT = sys.argv[1:4]
FPS, DUR = 30, 15.6
W, H = 1920, 1080
T1, T2 = 1.6, 7.8
SCAN = (9.8, 11.8)
FB = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
LAST = 400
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


def scanner(t):
    u = t - SCAN[0]
    err = t >= 11.15
    bg = Image.new("RGB", (W, H), (6, 10, 22))
    d = ImageDraw.Draw(bg)
    for y in range(0, H, 6):  # scanlines
        d.line([(0, y), (W, y)], fill=(10, 16, 32))
    col = (255, 60, 60) if err else (120, 230, 255)
    z = 1.0 + 0.05 * u
    cx, cy = W / 2, H / 2
    bw, bh = 1100 * z, 640 * z
    d.rounded_rectangle([cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2], 40, outline=col, width=8, fill=(8, 14, 30))
    d.text((cx - bw / 2 + 50, cy - bh / 2 + 34), "POWER SCANNER", font=font(int(52 * z)), fill=col)
    d.text((cx + bw / 2 - 270 * z, cy - bh / 2 + 34), "ID 0417", font=font(int(52 * z)), fill=(90, 110, 140))
    if not err:
        # three scans: the bar sweeps, the number stays 0
        ph = (u % 0.45) / 0.45
        y = cy - bh / 2 + 120 * z + ph * (bh - 160 * z)
        d.rectangle([cx - bw / 2 + 20, y, cx + bw / 2 - 20, y + 10], fill=(120, 230, 255))
        txt, fs = "0", int(330 * z)
        if (u % 0.45) < 0.08:
            col = (255, 255, 255)
    else:
        txt, fs = "ERROR", int(230 * z)
    f = font(fs)
    tw = d.textlength(txt, font=f)
    d.text((cx - tw / 2, cy - fs * 0.62), txt, font=f, fill=col)
    a = np.asarray(bg).astype(np.float32) / 255
    if err:  # glitch: shifted slices + red split
        for k in range(10):
            y0 = rnd.randint(0, H - 40)
            h = rnd.randint(8, 50)
            a[y0:y0 + h] = np.roll(a[y0:y0 + h], rnd.randint(-80, 80), axis=1)
        a[..., 0] = np.roll(a[..., 0], 8, axis=1)
    return a


def frame(f):
    t = f / FPS
    if SCAN[0] <= t < SCAN[1]:
        a = scanner(t)
        meta = {}
    else:
        sf = src(f)
        if 12.5 <= t < 13.3:  # rewind: run the fight backwards, fast
            back = 12.5 - (t - 12.5) * 9.0
            if SCAN[0] <= back < SCAN[1]:
                back = SCAN[0] - 0.1 - (SCAN[1] - back) * 0.2
            sf = src(int(back * FPS))
        elif t >= 13.3:
            sf = src(int(12.4 * FPS))
        a = load(sf)
        meta = tagmeta(sf)
    # shake after impacts
    A = 0.0
    for T, amp in ((T1, 30), (T2, 46)):
        if t >= T:
            A += amp * math.exp(-(t - T) * 5.5)
    if A > 0.5:
        dx, dy = int(rnd.uniform(-A, A)), int(rnd.uniform(-A, A))
        a = np.roll(np.roll(a, dy, axis=0), dx, axis=1)
    im = Image.fromarray((a * 255).astype(np.uint8))
    sid = meta.get("sid", "")
    # speed lines: the leap, the catch, the charge, the hit
    for (a0, a1, al) in ((1.0, 1.6, 110), (T1, T1 + 0.3, 170), (6.8, T2, 120), (T2, T2 + 0.35, 190)):
        if a0 <= t < a1:
            im.paste(speed_lines(W / 2, H * 0.46, alpha=al), (0, 0), speed_lines(W / 2, H * 0.46, alpha=al))
    # power tags over heads
    d = ImageDraw.Draw(im, "RGBA")
    if sid in ("s3_catch", "s7_roar", "s9_hit2", "s10_crater", "s1_wide") and meta.get("tags"):
        for k, txt, col in (("champ", "POWER 9,999", (255, 205, 80)), ("hero", "POWER 0", (255, 80, 80))):
            x, y, z = meta["tags"][k]
            if z > 0 and 0.05 < x < 0.95 and 0.12 < y < 1.0 and not (sid == "s1_wide" and k == "champ" and t < 0.3):
                tag(d, x * W, y * H, txt, col, glitch=(k == "hero" and t > T2))
    # impact flashes: white, then an inverted ink frame
    for T, n in ((T1, 2), (T2, 3)):
        k = int(round((t - T) * FPS))
        if 0 <= k < n:
            im = Image.blend(im, Image.new("RGB", (W, H), (255, 250, 235)), 0.92 - 0.25 * k)
        elif k == n:
            g = ImageOps.invert(ImageOps.grayscale(im)).point(lambda v: 255 if v > 120 else 0)
            im = g.convert("RGB")
    # rewind look + title
    if t >= 12.5:
        u = min(1.0, (t - 12.5) / 0.4)
        im = ImageEnhance.Color(im).enhance(1 - 0.85 * u)
        d = ImageDraw.Draw(im, "RGBA")
        if t < 13.3:
            for k in range(6):
                y = rnd.randint(0, H)
                d.rectangle([0, y, W, y + rnd.randint(3, 14)], fill=(255, 255, 255, 90))
            d.text((70, 60), "<< REWIND", font=font(64), fill=(255, 255, 255, 230))
        else:
            v = min(1.0, (t - 13.3) / 0.3)
            f2 = font(130)
            txt = "30 DAYS EARLIER"
            tw = d.textlength(txt, font=f2)
            d.text((W / 2 - tw / 2 + 6, H * 0.78 + 6), txt, font=f2, fill=(0, 0, 0, int(200 * v)))
            d.text((W / 2 - tw / 2, H * 0.78), txt, font=f2, fill=(255, 255, 255, int(255 * v)))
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
