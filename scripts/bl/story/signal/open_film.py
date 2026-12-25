"""opening of the episode (narr1 0 - 14.93 s), 30 pictures a second
python3 open_film.py list <outdir> <k> <n>  : drawings still to make, for worker k of n
python3 open_film.py post <rawdir> <outdir> : paint finished drawings and drop their heavy buffers, until all are there
python3 open_film.py film <outdir> <olddir> <metadir> <framedir>"""
import sys, os, glob, json, math, time
FPS = 30; NF = 448
A, B, C, D, E_, F_, G_, H_ = 46, 68, 112, 174, 242, 290, 354, 406       # hit, blast, hero, champion, two, face, rewind, days


def src(f):
    """picture -> number of the drawing"""
    if f < A: return round(f * 72 / 45.6)
    if f < B: return 72 + 2 * (f - A)
    if f < C: return 116 + 2 * (f - B)
    for a, b, n0, ct in ((C, D, 1000, 31), (D, E_, 1031, 34), (E_, F_, 1065, 24), (F_, G_, 1089, 32), (H_, NF, 1121, 21)):
        if a <= f < b: return n0 + min(ct - 1, (f - a) // 2)
    n = 202 - 4 * (f - G_); n = max(0, n)
    return n if n >= 72 else min(FIRST, key=lambda q: abs(q - n))


FIRST = [round(f * 72 / 45.6) for f in range(A)]
NEED = sorted({src(f) for f in range(NF)}); NEW = [n for n in NEED if n >= 54]
nm = lambda n: "d%03d" % n


def film(new, old, md, dst):
    from PIL import Image, ImageDraw
    os.makedirs(dst, exist_ok=True); W, H = 1920, 1080
    for f in range(int(os.environ.get("FROM", 0)), NF):
        n = src(f); pic = os.path.join(new, nm(n) + ".png")
        if not os.path.exists(pic):                                          # nothing new to paint: the finished picture stays
            assert os.path.exists("%s/f%04d.png" % (dst, f)), n; continue
        im = Image.open(pic).convert("RGB"); ph = f / FPS * 2 * math.pi; s, amp, fl = 1.0, 0, 0; rew = G_ <= f < H_
        tau = (n - 72) / 60 if n < 116 else .10 + (n - 116) / 60
        if rew:
            s, amp = 1.05, 7
        elif A <= f < B:
            amp = 44 * math.exp(-tau * 4); s = 1.03 + .07 * math.exp(-tau * 6); fl = {A + 3: .5, A + 4: .15}.get(f, 0)
        elif B <= f < C:
            amp = 13 + 34 * math.exp(-abs(tau - .72) * 4.5) - 11 * min(1, max(0, tau - 1.2)); s = 1.055
        elif C <= f < D:
            q = (f - C - 40) / FPS; amp = 3 + (16 * math.exp(-q * 9) if q >= 0 else 0); s = 1.02
        elif D <= f < E_:
            q = (f - D - 18) / FPS; amp = 2 + (22 * math.exp(-q * 7) if q >= 0 else 0); s = 1.03
        elif F_ <= f < G_:
            amp = 6; s = 1.02
        dx = amp * (.7 * math.sin(ph * 13.3) + .5 * math.sin(ph * 21.7 + 1)); dy = amp * .75 * (.7 * math.sin(ph * 15.1 + 2) + .5 * math.sin(ph * 24.9))
        if s != 1:
            w, h = W / s, H / s; x = min(max(0, (W - w) / 2 + dx), W - w); y = min(max(0, (H - h) / 2 + dy), H - h); im = im.resize((W, H), Image.BICUBIC, box=(x, y, x + w, y + h))
        if fl:
            im = Image.blend(im, Image.new("RGB", im.size, (255, 250, 235)), fl)
        if f >= G_:                                                          # time runs backwards: soft slanted light, two arrows, a turning clock hand
            k = min(1, (f - G_) / 5); L = Image.new("RGBA", (W, H), (60, 70, 150, int(34 * k) if rew else 0)); d = ImageDraw.Draw(L)
            for j in range(9):
                y = (j * 137 + f * 61 * (1 + j % 3)) % (H + 200) - 100; d.polygon([(0, y), (W, y - 60), (W, y - 60 + 5 + j % 4 * 4), (0, y + 5 + j % 4 * 4)], fill=(255, 246, 224, int(70 * k)))
            cx, cy, r = 430, 190, 92; ink, pap = (28, 16, 38, 255), (255, 244, 220, 255); d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=pap, outline=ink, width=12)
            for j in range(12):
                a = j * math.pi / 6; d.line([(cx + math.cos(a) * 70, cy + math.sin(a) * 70), (cx + math.cos(a) * 80, cy + math.sin(a) * 80)], fill=ink, width=6)
            for ln, sp, wd in ((62, 1.1, 8), (42, .27, 13)):
                a = -math.pi / 2 - (f - G_) * sp * (1 if rew else 1.6); d.line([(cx, cy), (cx + math.cos(a) * ln, cy + math.sin(a) * ln)], fill=ink if wd < 10 else (200, 50, 60, 255), width=wd)
            d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=ink)
            for j in (0, 1):
                x = 262 - j * 92 - 10 * ((f // 3) % 2); d.polygon([(x, cy - 52), (x, cy + 52), (x - 80, cy)], fill=(255, 210, 74, 255), outline=ink, width=9)
            im = Image.alpha_composite(im.convert("RGBA"), L).convert("RGB")
        if f >= NF - 6:                                                      # into the light, the city comes out of it
            im = Image.blend(im, Image.new("RGB", im.size, (255, 246, 226)), (f - NF + 7) / 6 * .95)
        im.save("%s/f%04d.png" % (dst, f), compress_level=1)


if __name__ == "__main__":
    if sys.argv[1] == "list":
        k, n = int(sys.argv[3]), int(sys.argv[4]); L = [q for q in NEW if not os.path.exists(os.path.join(sys.argv[2], nm(q) + ".png"))]; print(",".join(map(str, [q for i, q in enumerate(NEW) if (i // 4) % n == k and q in L])))
    elif sys.argv[1] == "post":
        import blast_post as P
        raw, out = sys.argv[2:4]; os.makedirs(out, exist_ok=True)
        while True:
            left = [n for n in NEW if not os.path.exists(os.path.join(out, nm(n) + ".png"))]
            if not left:
                break
            for n in left:
                p = os.path.join(raw, nm(n)); b = p + "_buf.npz"
                if os.path.exists(b) and time.time() - os.path.getmtime(b) > 4:
                    P.draw(p, os.path.join(out, "t.png")); os.replace(os.path.join(out, "t.png"), os.path.join(out, nm(n) + ".png")); [os.remove(q) for q in glob.glob(p + "_*") if not q.endswith("meta.json")]
            time.sleep(3)
        print("POSTED", len(NEW))
    else:
        film(*sys.argv[2:6]); print("FILMED")
