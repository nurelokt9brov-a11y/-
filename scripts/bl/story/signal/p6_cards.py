"""python3 p6_cards.py <out dir> : the drawn flashes of the blow, 60 a second. a: red against cyan, blue rings on black, then white with one thin line and silence. b: fire on white, red flood"""
import sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from epic_post import noise_tile, smp
O = sys.argv[1]; os.makedirs(O, exist_ok=True); W, H = 1920, 1080; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); N = noise_tile(p=1.75); N2 = noise_tile(p=2.2, seed=7); cx, cy = W * .46, H * .54; X, Y = (xx - cx) / H, (yy - cy) / H; Q = np.hypot(X, Y); A = np.arctan2(Y, X) / 6.2832
c = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]); st = lambda v, e, w=.006: np.clip((v - e) / w + .5, 0, 1)[..., None]; mix = lambda a, b, k: a * (1 - k) + b * k
def save(im, n): Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)).save("%s/%s.png" % (O, n))
def rays(k, z, f=9.0): return smp(N, A * f / 9 * 3 + z, Q * .10 + z * .7) * .6 + smp(N, A * f + z * .3, Q * .22 + z) * .5
def split(k, a, b):
    e = X * .94 + Y * .34 + (smp(N, Y * .9 + k * .13, X * .16 + .2) - .5) * .30 + (smp(N, Y * 3 + k * .3, X * .5) - .5) * .10; im = mix(c(a), c(b), st(e, .02)); r = rays(k, k * .21); w = st(r - .20 * np.exp(-Q * 1.6) - .05, .62, .02) * np.clip((Q - .10) / .25, 0, 1)[..., None]; im = mix(im, np.where(e[..., None] > .02, c("ffffff"), c("ff8fb0")), w); im = mix(im, c("180410"), st(-np.abs(e - .02), -.012 - .03 * Q, .004) * (st(Q, .05, .01))); return mix(im, np.ones(3), st(-Q - (r - .5) * .35, -.13 - .02 * k))
for n in range(6): save(split(n, *(("ff1436", "12e2ff") if n < 4 else ("12e2ff", "ff1436"))), "a%03d" % n)
for n in range(11):                                                             # blue rings on black
    t = n / 11; im = np.zeros((H, W, 3)); g = np.zeros((H, W))
    for j, (r0, s, w) in enumerate(((.03, .20, .020), (.10, .55, .016), (.20, 1.1, .022), (.42, 1.9, .012))):
        r = r0 + s * t; br = smp(N, A * 2 + j * .3 + t * .2, r * .3 + j * .1); g = np.maximum(g, np.clip(1 - np.abs(Q - r - (br - .5) * .02) / w, 0, 1) ** .5 * (br > .40))
    b = Image.fromarray((g * 255).astype(np.uint8)); B = lambda s: np.asarray(b.filter(ImageFilter.GaussianBlur(s)), np.float32)[..., None] / 255; im = im + B(46) * 1.6 * c("0a3cff") + B(12) * 1.1 * c("1c7bff"); im = mix(im, c("d8f4ff"), np.clip(B(1) * 1.2, 0, 1)); save(im, "a%03d" % (6 + n))
rn = np.random.default_rng(5); P = []                                            # white, one thin line of a circle, a crack grows slowly out of it
def walk(p, g, m, w):
    for i in range(m):
        g += rn.normal() * .38; q = (p[0] + np.cos(g) * 15, p[1] + np.sin(g) * 15); P.append((p, q, w * (1 - i / m), i, m)); p = q
        if w > 2.5 and rn.random() < .22: walk(p, g + rn.choice((-1, 1)) * .8, int(m * .5), w * .5)
RR = H * .62; a0 = .35; p0 = (cx - RR * .55 + RR * np.cos(a0), cy + RR * np.sin(a0) - H * .1); [walk(p0, a0 + 3.14 + d, 20, 6.0) for d in (-.9, -.3, .35, 1.0)]
for n in range(26):
    e = n / 25; im = Image.new("L", (W * 2, H * 2), 250); d = ImageDraw.Draw(im); C = (cx - RR * .55, cy - H * .1); pt = [(C[0] + (RR + 3 * np.sin(a * 9)) * np.cos(a), C[1] + (RR + 3 * np.sin(a * 9)) * np.sin(a)) for a in np.linspace(-1.5, 1.45, 260)]
    for i, (p, q) in enumerate(zip(pt, pt[1:])):
        w = 1 + 9 * np.exp(-((i / 260 - .63) / .12) ** 2)
        if (i * 7919) % 23 > 3 or w > 3: d.line([p[0] * 2, p[1] * 2, q[0] * 2, q[1] * 2], fill=8, width=int(w * 2))
    for p, q, w, i, m in P:
        if i < m * (.15 + .85 * e): d.line([p[0] * 2, p[1] * 2, q[0] * 2, q[1] * 2], fill=8, width=max(1, int(w * 2)))
    save(np.asarray(im.resize((W, H), Image.LANCZOS), np.float32)[..., None].repeat(3, 2) / 255 * np.array([1, .99, .97]), "a%03d" % (17 + n))
for n in range(9):                                                              # fire thrown on white
    r = .10 + .115 * n; f = smp(N2, X * .55 + .2, Y * .55 + n * .012) * .9 + smp(N, A * 3 + .2, Q * .25 - n * .05) * .5; q = 1 - Q / r + (f - .7) * 2.2; im = np.ones((H, W, 3)) * .985
    for e, k in ((0, "1a0204"), (.16, "ff5a00"), (.42, "ffd21e"), (.80, "fff7c0")): im = mix(im, c(k), st(q, e, .03))
    h = smp(N2, X * .9 + .6, Y * .9 + .3 - n * .02); save(mix(im, c("1a0204"), st(h, .66, .02) * st(q, .1, .05)), "b%03d" % n)
for n in range(7):                                                              # red flood with white tongues
    v = Y + .5 - .16 * n; t_ = smp(N, X * .8 + .1, Y * .10 + n * .05) - .5 + .5 * (smp(N, X * 2.4, Y * .3 + n * .08) - .5); q = v + t_ * 1.5; im = mix(np.broadcast_to(c("f00a14"), (H, W, 3)), c("ff6a10"), np.clip(Y + .4, 0, 1)[..., None]); im = mix(im, c("c23cff"), st(q, .30, .01)); save(mix(im, np.ones(3), st(q, .335, .01)), "b%03d" % (9 + n))
