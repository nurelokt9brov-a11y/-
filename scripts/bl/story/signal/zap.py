"""drawn energy over a finished picture: a burning coil round a fist, darkness, lightning, a long lens streak, the ragged white cross of a blow"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HOT, GOLD, RED, ICE = np.array([1, .98, .90]), np.array([1, .72, .25]), np.array([1, .28, .10]), np.array([.45, .75, 1.0])
scr = lambda a, b: 1 - (1 - np.clip(a, 0, 1)) * (1 - np.clip(b, 0, 1))


def glow(im, H, core, near, far, k=1.0):
    B = lambda s: np.asarray(im.filter(ImageFilter.GaussianBlur(s * H / 1080)), np.float32)[..., None] / 255
    return lambda out: scr(scr(scr(out, np.clip(B(42) * 1.5, 0, 1) * far * .8 * k), np.clip(B(9) * 1.3, 0, 1) * near * k), np.clip(B(1.1) * 1.3, 0, 1) * core * k)


def zap(out, items, W, H, f, yy, xx, noise, smp, t):
    fr = int(round(t * 30)); final = None
    for (x, y, d), kind, k, s in sorted(items, key=lambda q: ("night", "aura", "flash").index(q[1]) if q[1] in ("night", "aura", "flash") else 5):
        if d <= 0 or k <= 0: continue
        px, py, r = x * W, y * H, s * f / d; rn = np.random.default_rng(fr * 7 + 3)
        if kind == "night":                                                      # everything sinks into dark blue, the bright parts keep a rim
            l = (np.clip(out, 0, 1) @ np.array([.3, .55, .15]))[..., None]; out = out * (1 - k) + (l ** 1.9 * np.array([.20, .26, .52]) + np.array([.008, .008, .025])) * k
        elif kind == "flash":
            out = scr(out, np.exp(-np.hypot(xx - px, yy - py) / max(r, 1))[..., None] * HOT * k * 1.6)
        elif kind == "aura":                                                     # the air round him burns: drawn flames in flat tones, black shreds torn off at the edge
            u, v = (xx - px) / r, (yy - py) / r; T = t * .62; h = np.clip((1.12 - v) / 3.5, 0, 1.4)                  # h: 0 at his feet, 1 at the tips
            bend = (smp(noise, u * .10 + .2, v * .10 + T * .8) - .5) * 1.5 * h; x_ = u + bend + .10 * np.sin(v * 2.4 + t * 10) * h; uu = np.abs(x_)
            tong = smp(noise, x_ * .62 + .3, v * .085 + T) - .5; fine = smp(noise, x_ * 1.5 + .7, v * .24 + T * 1.7) - .5; wd = (.50 + .62 * np.maximum(0, np.sin(np.pi * np.clip(h, 0, 1) ** .75)) ** .8) * (.4 + .6 * k)
            q = 1.0 - (uu / np.maximum(wd, .05)) ** 1.5 + (tong * 3.4 + fine * 1.3) * (.30 + 1.1 * h) - np.clip(h - (.22 + .30 * k), 0, 2) * 2.6 - np.clip(v - 1.0, 0, 9) * 5
            st = lambda e, d_=.05: np.clip((q - e) / d_ + .5, 0, 1)[..., None]; shred = smp(noise, x_ * .8 + .15, v * .13 + T * 1.25 + .5) + fine * .35; ink = np.clip((shred - .57) / .03, 0, 1)[..., None] * (1 - st(.95, .25)); al = min(1, k * 1.4)
            col = np.array([.34, .05, .02]) * (1 - st(.14)) + np.array([.90, .24, .03]) * st(.14); col = col * (1 - st(.52)) + np.array([1, .52, .06]) * st(.52); col = col * (1 - st(.98)) + np.array([1, .80, .30]) * st(.98); col = col * (1 - st(1.5, .2)) + np.array([1, .95, .72]) * st(1.5, .2); col = col * (1 - ink) + np.array([.05, .018, .03]) * ink
            out = scr(out, np.exp(-np.maximum(0, uu / 1.5) ** 2 - ((v + .4) / 1.9) ** 2)[..., None] * np.array([1, .42, .10]) * .55 * al); out = out * (1 - st(0) * al * .93) + col * st(0) * al * .93
            im = Image.new("L", (W, H), 0); dr = ImageDraw.Draw(im); re = np.random.default_rng(77)
            for i in range(46):                                                  # embers go up with the hot air
                g, sp, ph = re.uniform(-1.3, 1.3), re.uniform(.5, 1.4), re.random(); z_ = (t * sp + ph) % 1; ex = px + (g + .25 * np.sin(z_ * 9 + i)) * r; ey = py + (1.0 - 3.6 * z_) * r; e_ = max(1, .018 * r * (1 - z_)); dr.ellipse([ex - e_, ey - e_ * 1.7, ex + e_, ey + e_ * 1.7], fill=int(255 * (1 - z_)))
            out = glow(im, H, HOT, GOLD, RED, al)(out)
        elif kind == "coil":                                                     # ring of fire that turns, sparks thrown off along the turn
            a = np.arctan2(yy - py, xx - px); q = np.hypot(xx - px, yy - py) / r; tw = a / 6.2832 * 3 - q * 1.1 + t * 5.0
            n = smp(noise, tw / 3 * 1.0, q * .22 + t * .3); n2 = smp(noise, tw / 3 * 4 + .4, q * .5 - t * .6); ring = np.exp(-((q - 1 - (n - .5) * .55) / (.13 + .10 * n2)) ** 2); body = np.clip(ring * 1.5 * (.45 + 1.1 * n2), 0, 1)[..., None]; halo = np.exp(-((q - 1) / .7) ** 2)[..., None]
            hole = np.clip(1 - (q / .72) ** 4, 0, 1)[..., None] * .55 * k; out = out * (1 - hole); out = scr(out, halo * RED * .55 * k); out = scr(out, body * GOLD * 1.1 * k); out = scr(out, np.clip(body * 2.2 - .9, 0, 1) * HOT * k)
            im = Image.new("L", (W, H), 0); dr = ImageDraw.Draw(im)
            for i in range(int(150 * k)):
                g = rn.uniform(0, 6.283); q0 = 1 + abs(rn.normal()) * .75; ln = rn.uniform(.05, .30) * (1.4 / q0); tg = g + rn.uniform(.75, 1.25); p0 = (px + np.cos(g) * q0 * r, py + np.sin(g) * q0 * r); dr.line([p0, (p0[0] + np.cos(tg) * ln * r, p0[1] + np.sin(tg) * ln * r)], fill=int(rn.uniform(110, 255)), width=max(1, int(rn.uniform(.6, 1.9) * H / 540 * min(1.6, r / 90))))
            out = glow(im, H, HOT, GOLD, RED, k)(out)
        elif kind == "storm":                                                    # lightning crawling out of the wound
            im = Image.new("L", (W, H), 0); dr = ImageDraw.Draw(im); rs = np.random.default_rng(fr // 2 * 11 + 1)
            def bolt(p, g, ln, w, dep):
                n = 14; P = [p]
                for i in range(n):
                    g += rs.normal() * .42; p = (p[0] + np.cos(g) * ln / n, p[1] + np.sin(g) * ln / n); P.append(p)
                    if dep and rs.random() < .26: bolt(p, g + rs.choice((-1, 1)) * rs.uniform(.4, 1.1), ln * .45, w * .55, dep - 1)
                for i in range(n): dr.line(P[i:i + 2], fill=255, width=max(1, int(w * (1 - i / n * .75))))
            for i in range(9): bolt((px, py), i / 9 * 6.283 + rs.uniform(-.3, .3), r * rs.uniform(.6, 1.15), H / 150, 2)
            out = glow(im, H, np.array([.95, .98, 1]), ICE, np.array([.12, .25, 1.0]), k)(out)
        elif kind == "flare":
            u, v = np.abs(xx - px) / W, np.abs(yy - py) / H; e = np.exp(-(v / .0045) ** 1.2) * np.exp(-u / .42) + .5 * np.exp(-(v / .02) ** 1.2) * np.exp(-u / .22); c = np.exp(-np.hypot(xx - px, yy - py) / (H * .055)); out = scr(out, (e * k)[..., None] * ICE * 1.2); out = scr(out, (c * k)[..., None] * HOT * 1.5)
        elif kind == "cross":                                                    # the blow: white bars torn out of black ink
            u, v = (xx - px) / H, (yy - py) / H; n = lambda a, b, z_: (smp(noise, a, b + z_) - .5) * 2 + (smp(noise, a * 4, b * 4 + z_) - .5) * .9; w = .10 + .10 * k
            e1 = np.abs(v) - w - (np.abs(u) * .10 + .02) * (1 + 3.2 * n(u * .16 + v * .9, v * .1, .1)); e2 = np.abs(u) - w * .8 - (np.abs(v) * .16 + .02) * (1 + 3.2 * n(v * .16 + u * .9, u * .1, .6)); q = np.minimum(e1, e2); final = np.repeat((1 / (1 + np.exp(np.clip(q * 420, -40, 40))))[..., None], 3, 2) * .95 + .02
    return out, final
