"""Blows seen by the camera, 30 pictures a second over drawings made at 15: shaking, a punch of the zoom, streaks, two drawn impact pictures.
EV[part] = [(moment, force 0..1, how fast it calms down, impact pictures, centre of the blow x y)]"""
import sys, os, math
import numpy as np
from PIL import Image, ImageFilter
EV = {"2": [(19.78, .30, 6, 0, .45, .5), (8.16, .32, 6, 0, .52, .5), (21.05, 1.0, 1.9, 1, .33, .52), (22.2, .85, 1.7, 0, .5, .55), (32.95, .30, 7, 0, .4, .7), (34.05, .38, 6, 0, .4, .5), (38.75, .55, 4, 0, .5, .8)]}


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


def shot(im, part, t):
    """one picture of the film at the moment t"""
    A, hit = state(part, t)
    if A <= 0:
        return im
    W, H = im.size
    if hit and hit[2] and hit[0] < .06:                                      # two drawn pictures: pale, then dark, only shapes
        g = np.asarray(im.convert("L").filter(ImageFilter.GaussianBlur(.8))).astype(float) / 255; x, y = np.meshgrid(np.arange(W) / W - hit[3], (np.arange(H) / H - hit[4]) * H / W); an = np.arctan2(y, x); d = np.hypot(x, y); ray = (np.sin(an * 23 + 4 * np.sin(an * 7)) * .5 + .5) * np.clip((d - .08) * 3.2, 0, .55); k = np.clip((g - .36 + .10 * np.exp(-(d / .05) ** 2) + ray * .5) * 9, 0, 1)
        k = k if hit[0] < .03 else 1 - k; lo, hi = np.array([16, 12, 40.]), np.array([255, 248, 226.]); im = Image.fromarray((lo + (hi - lo) * k[..., None]).astype(np.uint8))
    z = 1.012 + .058 * A + (.07 * hit[1] * math.exp(-hit[0] * 16) if hit else 0); dx, dy, ro = 40 * A * wob(t, 1), 34 * A * wob(t, 5), .95 * A * wob(t * .8, 9)
    def look(z, dx=dx, dy=dy):
        a = math.radians(ro); c, s = math.cos(a) / z, math.sin(a) / z; cx, cy = W / 2, H / 2; return im.transform((W, H), Image.AFFINE, (c, s, cx - c * (cx + dx) - s * (cy + dy), -s, c, cy + s * (cx + dx) - c * (cy + dy)), Image.BICUBIC)
    if hit and not (hit[2] and hit[0] < .06):                                # streaks from the blow
        k = .055 * hit[1] * (1 - hit[0] / .24); n = 5; return Image.fromarray(np.mean([np.asarray(look(z + k * i / n)).astype(np.float32) for i in range(n)], 0).astype(np.uint8))
    return look(z)
