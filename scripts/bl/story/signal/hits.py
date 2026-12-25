"""Blows seen by the camera, 30 pictures a second over drawings made at 15: shaking, a punch of the zoom, streaks, two drawn impact pictures.
EV[part] = [(moment, force 0..1, how fast it calms down, impact pictures, centre of the blow x y)]"""
import sys, os, math
import numpy as np
from PIL import Image, ImageFilter, ImageDraw
EV = {"3": [(91 / 15, .85, 2.3, "gold", .5, .42), (6.94, .7, 3.2, 0, .5, .5), (18.42, 1.0, 2.0, "gold", .47, .82), (19.42, .7, 2.0, 0, .5, .6), (26.34, .75, 2.6, "gold", .56, .44), (30.72, 1.0, 2.2, "gold", .465, .58), (31.22, .6, 4, 0, .5, .5), (31.57, .6, 4, 0, .5, .5), (31.945, .7, 3, 0, .5, .5)],
      "4": [(5.05, .95, 2.2, "violet", .47, .49), (8.95, .85, 2.2, "violet", .39, .60)] + [(11.3 + (x + 31) / 41.0, .42, 5, 0, .5, .5) for x in (-22, -11, 0, 11, 22)] + [(25.95, 1.0, 1.9, "gold", .525, .50), (27.75, .95, 1.5, 0, .53, .72), (28.6, .5, 3, 0, .5, .5)], "1": [(46 / 30, .9, 2.4, "gold", .427, .38)], "2": [(15.05, .28, 7, 0, .4, .6), (18.33, .50, 4.5, 0, .4, .55), (19.78, .30, 6, 0, .45, .5), (8.16, .85, 2.3, "gold", .55, .46), (21.05, 1.0, 1.9, "gold", .362, .47), (22.2, .85, 1.7, 0, .5, .55), (32.95, .30, 7, 0, .4, .7), (34.05, .38, 6, 0, .4, .5), (38.75, .55, 4, 0, .5, .8)]}


def wob(t, s):
    """smooth, never repeating trembling, -1..1"""
    return .55 * math.sin(t * 71 + s) + .30 * math.sin(t * 43 + 2.1 * s) + .15 * math.sin(t * 113 + 3.7 * s)


def state(part, t):
    A = 0; hit = None
    for a, f, d, im, x, y in EV.get(part, []):
        if t >= a - 1e-6:
            e = f * math.exp(-(t - a) * d)
            if e > .012:
                A = max(A, e)
                if t - a < .24:
                    hit = (t - a, f, im, x, y)
    return A, hit


# ---- a mighty blow: the light gathers, one white ink picture, torn fire in flat colours, rings and lightning in the dark, then the world again
PRE = .50; INK = .067; FIRE = .233; DARK = .367; TAIL = 1.15
PAL = {"gold": ((255, 214, 40), (226, 44, 10), (70, 190, 255)), "violet": ((214, 120, 255), (120, 16, 190), (255, 90, 160))}
_C = {}


def field(seed, w=256, h=256, octs=(4, 8, 16, 32)):
    """soft noise that closes on itself from left to right"""
    k = (seed, w, h, octs)
    if k not in _C:
        r = np.random.default_rng(seed); o = np.zeros((h, w))
        for n, q in enumerate(octs):
            g = r.random((q + 1, q)); g = np.concatenate([g, g[:, :1]], 1); y, x = np.linspace(0, q - 1e-6, h), np.linspace(0, q - 1e-6, w); a, b = y.astype(int), x.astype(int); u, v = (y - a)[:, None], (x - b)[None]; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
            o += .55 ** n * ((g[a][:, b] * (1 - v) + g[a][:, b + 1] * v) * (1 - u) + (g[a + 1][:, b] * (1 - v) + g[a + 1][:, b + 1] * v) * u)
        _C[k] = (o - o.min()) / (o.max() - o.min())
    return _C[k]


def polar(W, H, x, y):
    k = ("p", W, H, x, y)
    if k not in _C:
        a, b = np.meshgrid((np.arange(W) + .5) / W - x, ((np.arange(H) + .5) / H - y) * H / W); _C[k] = (np.arctan2(b, a) / (2 * np.pi) + .5, np.hypot(a, b))
    return _C[k]


def smp(f, u, v):
    h, w = f.shape; y, x = np.clip(v, 0, 1) * (h - 1.001), (u % 1) * w; a, b = y.astype(int), x.astype(int); p, q = y - a, x - b; b %= w; c = (b + 1) % w
    return (f[a, b] * (1 - q) + f[a, c] * q) * (1 - p) + (f[a + 1, b] * (1 - q) + f[a + 1, c] * q) * p


def bolt(d, rnd, p, q, w, col, dep=0):
    """one drawn lightning from p to q with side branches"""
    P_ = [p, q]
    for n in range(6):
        P_ = [c for a, b in zip(P_, P_[1:]) for c in (a, ((a[0] + b[0]) / 2 + rnd.uniform(-.24, .24) * (b[1] - a[1]), (a[1] + b[1]) / 2 + rnd.uniform(-.24, .24) * (b[0] - a[0])))] + [P_[-1]]
    m = len(P_)
    for n in range(m - 1):
        d.line([P_[n], P_[n + 1]], fill=col, width=max(1, int(w * (1 - .75 * n / m))))
    if dep < 2:
        for n in range(3 - dep):
            c = P_[rnd.randrange(m // 5, m - 4)]; ln = math.hypot(q[0] - p[0], q[1] - p[1]) * rnd.uniform(.2, .42); an = math.atan2(q[1] - p[1], q[0] - p[0]) + rnd.choice((-1, 1)) * rnd.uniform(.4, 1.0); bolt(d, rnd, c, (c[0] + ln * math.cos(an), c[1] + ln * math.sin(an)), w * .5, col, dep + 1)


def light(im, core, col, rad):
    """add a drawn mask as light: hard bright core with a coloured glow around it"""
    W, H = im.shape[1], im.shape[0]; s = core.resize((W // 4, H // 4), Image.BILINEAR); g = sum(np.asarray(s.filter(ImageFilter.GaussianBlur(r_)).resize((W, H), Image.BILINEAR)).astype(np.float32) * k for r_, k in ((rad / 4, 2.2), (rad, 1.6))) / 255
    c = np.asarray(core).astype(np.float32)[..., None] / 255; im = im + np.minimum(g, 1.1)[..., None] * np.array(col, np.float32); return im * (1 - c) + 255 * c


def flare(a, X, Y, k, col, sc):
    """a long thin bar of light through the point, over the whole width, with a hot core"""
    H, W = a.shape[:2]; dy = np.abs(np.arange(H) - Y)[:, None] / sc; dx = np.abs(np.arange(W) - X)[None] / sc; b = np.exp(-dy / (5 + 9 * k)) * np.exp(-dx / (820 * k + 60)) + .40 * np.exp(-dy / (34 * k + 4)) * np.exp(-dx / (380 * k + 40)); w = np.exp(-dy / 3.2) * np.exp(-dx / (460 * k + 30))
    return a + (np.clip(b, 0, 1.3) * k)[..., None] * np.array(col, np.float32) + (w * k * 255)[..., None]


def swirl(a, X, Y, e, seed, u, c1, c2, sc):
    """sparks that run round and into the fist: a turning ring with a dark heart"""
    import random
    H, W = a.shape[:2]; r = random.Random(seed); L = [Image.new("L", (W, H), 0) for _ in range(2)]; D = [ImageDraw.Draw(m) for m in L]
    for n in range(int(90 + 240 * e)):
        z, r0, a0, w = r.uniform(.3, 1), r.uniform(.4, 1) ** 1.5, r.uniform(0, 6.283), r.uniform(6, 11); p = (r.random() - u * r.uniform(1.4, 2.6)) % 1; P_ = []
        for j in range(5):
            q = min(1, p + j * .05); R_ = sc * (80 + 300 * r0 * q ** 1.5) * (.45 + .55 * e); t = a0 + u * w + 2.6 * (1 - q); P_.append((X + R_ * math.cos(t), Y + R_ * .92 * math.sin(t)))
        D[n % 3 == 0].line(P_, fill=int(255 * min(1, e * 1.5) * z * (1 - p * .6)), width=max(1, int(sc * 6.5 * z * (1 - .5 * p))))
    dy, dx = np.ogrid[:H, :W]; d = np.hypot(dx - X, dy - Y) / sc; a = a * (1 - .85 * e * np.exp(-(d / 74) ** 4))[..., None]; a = light(a, L[0], c2, 20 * sc); return light(a, L[1], c1, 30 * sc)


def mighty(im, u, f, x, y, pal, seed, figures=None):
    """im = the drawing of this moment, u = seconds from the blow"""
    import random
    c1, c2, c3 = PAL[pal]; W, H = im.size; A, D = polar(W, H, x, y); X, Y = x * W, y * H; k30 = int(round(u * 30)); rnd = random.Random(seed * 97 + k30 // 2); a = np.asarray(im).astype(np.float32); core = Image.new("L", (W, H), 0); d = ImageDraw.Draw(core); sc = W / 1920
    if u < 0:                                                                # the light goes out of the world and into the fist
        e = (1 + u / PRE) ** 1.6; dim = 1 - e * .80 * np.clip((D - .03) * 4.5, 0, 1); a = a * dim[..., None] * (1 - e * np.array([0, .10, -.12])[None, None] * np.clip(D * 5, 0, 1)[..., None])
        for n in range(3):
            r = ((1 - (u / PRE + 1 + n / 3) % 1) * .34 + .015) * W; b = rnd.uniform(0, 360); [d.arc([X - r, Y - r, X + r, Y + r], b + j * 120, b + j * 120 + 78 * e, fill=int(255 * e), width=max(1, int(7 * sc * e))) for j in range(3)]
        for n in range(int(2 + 5 * e)):
            an = rnd.uniform(0, 6.28); r = W * rnd.uniform(.05, .10 + .16 * e); bolt(d, rnd, (X, Y), (X + r * math.cos(an), Y + r * math.sin(an)), 7 * sc, 255, 1)
        g_ = a.mean(-1, keepdims=True); a = a + (g_ * np.array(c2, np.float32) / 150 - a) * (.55 * e * np.clip(D * 3, 0, 1))[..., None]; a = swirl(a, X, Y, e * f, seed, u, c1, c2, sc); return Image.fromarray(np.clip(flare(light(a, core, c1, 46 * sc), X, Y, .75 * e * f, c3, sc), 0, 255).astype(np.uint8))
    tear = smp(field(seed + 3), A, np.clip(np.log(D * 9 + .12) * .20 + .45 - u * .9, 0, 1)); fine = smp(field(seed + 5, 512, 256, (16, 32, 64)), A, np.clip(D * .9, 0, 1) ** .5 * .99)
    if u < INK - .001:                                                       # white paper: only the ink of the last drawing, a broken ring, drops
        g = np.asarray(im.convert("L").filter(ImageFilter.GaussianBlur(1.2 * sc))).astype(np.float32); gx = np.abs(np.roll(g, 2, 1) - np.roll(g, -2, 1)) + np.abs(np.roll(g, 2, 0) - np.roll(g, -2, 0)); ink = np.clip((gx - 44) / 30, 0, 1) * (D < .34 + .2 * tear) + (g < 38) * (D < .36 + .16 * fine) * 1.0; R0 = .20 + .5 * u / INK * .3
        if figures is not None:                                              # only the fighters are drawn, the crowd stays out of the white
            ink = ink * (np.asarray(figures.filter(ImageFilter.MaxFilter(9))) > 128)
            g_ = np.asarray(figures) > 128; ink = np.maximum(ink, (np.asarray(figures.filter(ImageFilter.MaxFilter(7))) > 128) & ~g_)      # and their outline is always whole, also where dust hid it
        ink = np.maximum(ink, (np.abs(D - R0) < .016 * np.clip(fine * 2.2 - .9, 0, 1)) * 1.0); ink = np.maximum(ink, (D > .30) * (smp(field(seed + 9, 720, 4, (180,)), A, 0 * D) > .90) * (tear > .35) * 1.0); k = np.clip(ink, 0, 1)[..., None]; return Image.fromarray((np.array([252, 251, 245.]) * (1 - k) + np.array([12, 10, 24.]) * k).astype(np.uint8))
    if u < FIRE - .001:                                                      # torn fire in flat colours, the fighter a black cut-out in front of it
        q = (u - INK) / (FIRE - INK); R_ = (.24 + .20 * q) * (.6 + .4 * f); n0 = A * 26 + 1.1 * smp(field(seed + 7), A, 0 * D + .3); tri = np.abs(n0 % 1 - .5) * 2; ln = smp(field(seed + 11, 720, 8, (26,)), A, 0 * D + .5); n1 = A * 61 + 2 * ln; tr2 = np.abs(n1 % 1 - .5) * 2
        rim = R_ * (.62 + 1.5 * ln * (1 - tri) ** 1.5 + .35 * (1 - tr2) ** 2 + .30 * (tear - .5) + .10 * (fine - .5)); v = D / rim; o = np.empty_like(a); o[:] = (16, 8, 22); an = np.abs((A * 90 + 3 * ln) % 1 - .5); o[(an < .16 * np.clip(D * 2 - .2, 0, 1)) & (ln > .42)] = c2
        o[v < 1.50] = c2; o[v < 1.16] = c1; o[v < .84] = (255, 253, 240); o[(np.abs(D - R_ * 1.9) < .010 + .012 * fine) & (tear > .38)] = (255, 253, 240)
        if figures is not None:                                              # the figures are known: a ready mask
            o[np.asarray(figures.filter(ImageFilter.MaxFilter(9))) > 128] = c1; o[np.asarray(figures) > 128] = (10, 6, 16); return Image.fromarray(o.astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8 * sc))
        p = np.asarray(im.filter(ImageFilter.GaussianBlur(1.5 * sc))).astype(np.float32); g = p.mean(-1); m = (((g < 54) | (p[..., 2] - p[..., 0] > 62) | (g > 122)) & (D < .36)).astype(np.uint8) * 255; M_ = Image.fromarray(m).resize((W // 4, H // 4), Image.BILINEAR).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5)); m = np.asarray(M_) > 127
        from scipy import ndimage as nd
        L_, cnt = nd.label(m); DQ = np.asarray(Image.fromarray(D.astype(np.float32)).resize((W // 4, H // 4))); sz = nd.sum(m, L_, range(1, cnt + 1)) if cnt else []; keep = np.zeros_like(m)
        for n in range(cnt):
            keep |= (L_ == n + 1) if sz[n] > .003 * m.size and not ((L_[:H // 100] == n + 1).any() or DQ[L_ == n + 1].min() > .10) else False
        K_ = Image.fromarray((nd.binary_fill_holes(np.pad(nd.binary_closing(np.pad(keep, 8, mode='edge'), iterations=4)[8:-8, 8:-8], ((0, 1), (0, 0)), mode='edge'))[:-1] * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(2.5 * sc)); k = np.asarray(K_); ed = np.asarray(K_.filter(ImageFilter.MaxFilter(9))); o[ed > 128] = c1; o[k > 128] = (10, 6, 16)
        return Image.fromarray(o.astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8 * sc))
    s = f * math.exp(-max(0, u - DARK) * 3.0)                                # rings, lightning and burning splinters; first in the dark, then over the world
    if u < DARK - .001:
        a = a * .16 * (1 - .5 * np.clip(D * 2, 0, 1))[..., None]
    else:
        b = min(1, .42 + (u - DARK) * 1.15); a = a * (b + (1 - b) * np.clip(1 - D * 2.2, 0, 1))[..., None]; a = a + np.clip(1 - D / (.34 + u * .5), 0, 1)[..., None] ** 2 * np.array(c1) * .55 * s
    for n in range(4):
        r = W * (.05 + (u - INK) * (1.55 - .30 * n) - .05 * n); wd = int(sc * (26 - 5 * n) * s)
        if r > 0 and wd > 0:
            b = (seed * 40 + n * 77) % 360; [d.arc([X - r, Y - r, X + r, Y + r], b + j * 90 + 9 * j, b + j * 90 + 88 - 16 * n + 6 * j, fill=int(255 * min(1, s * 1.3)), width=max(1, int(wd * (.35 + .65 * ((j + n) % 2))))) for j in range(4)]
    for n in range(int(9 * s)):
        an = rnd.uniform(0, 6.28); r0 = W * .03; r = W * rnd.uniform(.18, .55) * (.5 + s * .6); bolt(d, rnd, (X + r0 * math.cos(an), Y + r0 * math.sin(an)), (X + r * math.cos(an), Y + r * math.sin(an)), 11 * sc * (.4 + s), 255)
    a = flare(light(a, core, np.array(c3) * min(1, .3 + s), 40 * sc), X, Y, min(1, 1.25 * s), c3, sc); sp = Image.new("L", (W, H), 0); d = ImageDraw.Draw(sp); r2 = random.Random(seed)
    for n in range(int(150 * f)):                                            # splinters fly straight out and fall
        an, v0, z = r2.uniform(0, 6.28), r2.uniform(.12, 1.25), r2.uniform(.4, 1.0); e = (1 - math.exp(-(u) * 3.2)) / 3.2; e2 = (1 - math.exp(-(u - .035) * 3.2)) / 3.2; w = (1 - u / TAIL) * z
        if w > .05:
            d.line([(X + W * v0 * e2 * math.cos(an), Y + W * v0 * e2 * math.sin(an) + W * .16 * u * u), (X + W * v0 * e * math.cos(an), Y + W * v0 * e * math.sin(an) + W * .17 * u * u)], fill=int(255 * min(1, w * 1.6)), width=max(1, int(8 * sc * w)))
    a = light(a, sp, c1, 18 * sc); return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


TOUCH = {("3", 18.42), ("3", 91 / 15), ("3", 30.72), ("4", 5.05), ("4", 25.95)}


def pic(part, m):
    """the drawing the impact pictures are made of: the last one before the blow, or, where a gap would be seen between fist and body, the first one that touches"""
    return max(0, math.ceil(m[0] * 15 - 1e-6) - (0 if any(p == part and abs(t - m[0]) < 1e-3 for p, t in TOUCH) else 1))


def near(part, t):
    """the mighty blow that rules this moment"""
    b = [e for e in EV.get(part, []) if e[3] and -PRE < t - e[0] + 1e-6 and t - e[0] < TAIL]
    after = [e for e in b if t - e[0] > -1e-6]; return max(after, key=lambda e: e[0]) if after else (b[0] if b else None)


RUSH = {"3": [(46 / 15, 3.80, .8), (5.40, 88 / 15, 1.0)]}                    # both fighters run in from the two sides: from, till, force


def rushing(part, t):
    return next((r for r in RUSH.get(part, []) if r[0] - 1e-6 <= t < r[1] - 1e-6), None)


def rush(im, t, r):
    """air torn on both sides: long thin wedges that shoot from the edges towards the middle, thicker the nearer the meeting"""
    import random
    W, H = im.size; k = (t - r[0]) / (r[1] - r[0]); sc = W / 1920; rn = random.Random(int(round(t * 30))); L = Image.new("L", (W, H), 0); D = Image.new("L", (W, H), 0); dl, dd = ImageDraw.Draw(L), ImageDraw.Draw(D)
    for n in range(int(70 + 90 * k * r[2])):
        y = rn.random() ** .8 * H if n % 2 else H - rn.random() ** .8 * H; e = abs(y / H - .5) * 2; l = W * rn.uniform(.06, .16 + .17 * e) * (.6 + .6 * k); h = sc * rn.uniform(1.5, 7 + 7 * k); s = rn.random() < .5; x0, x1 = (-5, l) if s else (W + 5, W - l); (dl if n % 4 else dd).polygon([(x0, y - h), (x0, y + h), (x1, y)], fill=int(rn.uniform(120, 235)))
    a = np.asarray(im).astype(np.float32); b = np.mean([np.roll(a, int(sc * o), 1) for o in (-54, -36, -18, 0, 18, 36, 54)], 0); e = np.clip((np.abs(np.linspace(-1, 1, W)) - .42 + .1 * k) * 2.2, 0, .85)[None, :, None]; yy = np.clip((np.abs(np.linspace(-1, 1, H) + .05) - .30) * 3, .0, 1)[:, None, None]; e = e * (.45 + .55 * yy); a = a * (1 - e) + b * e; d = np.asarray(D).astype(np.float32)[..., None] / 255; a = a * (1 - .75 * d); return Image.fromarray(np.clip(light(a, L, (255, 236, 200), 9 * sc), 0, 255).astype(np.uint8))


def shot(im, part, t, figures=None):
    """one picture of the film at the moment t"""
    A, hit = state(part, t); m = near(part, t); W, H = im.size; r_ = rushing(part, t); im = rush(im, t, r_) if r_ else im
    if m:
        im = mighty(im, max(0, t - m[0]) if t > m[0] - 1e-6 else t - m[0], m[1], m[4], m[5], m[3], int(m[0] * 10) % 89, figures)
    if A <= 0:
        return im
    z = 1.012 + .058 * A + (.07 * hit[1] * math.exp(-hit[0] * 16) if hit else 0); dx, dy, ro = 40 * A * wob(t, 1), 34 * A * wob(t, 5), .95 * A * wob(t * .8, 9)
    def look(z, dx=dx, dy=dy):
        a = math.radians(ro); c, s = math.cos(a) / z, math.sin(a) / z; cx, cy = W / 2, H / 2; return im.transform((W, H), Image.AFFINE, (c, s, cx - c * (cx + dx) - s * (cy + dy), -s, c, cy + s * (cx + dx) - c * (cy + dy)), Image.BICUBIC)
    if hit and not (hit[2] and hit[0] < FIRE):                                # streaks from the blow
        k = .055 * hit[1] * (1 - hit[0] / .24); n = 5; return Image.fromarray(np.mean([np.asarray(look(z + k * i / n)).astype(np.float32) for i in range(n)], 0).astype(np.uint8))
    return look(z)
