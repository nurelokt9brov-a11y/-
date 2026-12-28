"""drawn energy over a finished picture: a burning coil round a fist, darkness, lightning, a long lens streak, the ragged white cross of a blow"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HOT, GOLD, RED, ICE = np.array([1, .98, .90]), np.array([1, .72, .25]), np.array([1, .28, .10]), np.array([.45, .75, 1.0])
scr = lambda a, b: 1 - (1 - np.clip(a, 0, 1)) * (1 - np.clip(b, 0, 1))


def glow(im, H, core, near, far, k=1.0):
    B = lambda s: np.asarray(im.filter(ImageFilter.GaussianBlur(s * H / 1080)), np.float32)[..., None] / 255
    return lambda out: scr(scr(scr(out, np.clip(B(42) * 1.5, 0, 1) * far * .8 * k), np.clip(B(9) * 1.3, 0, 1) * near * k), np.clip(B(1.1) * 1.3, 0, 1) * core * k)


DEPTH = []
MASK = []                                                                      # the people of this picture: 1 where somebody stands


def zap(out, items, W, H, f, yy, xx, noise, smp, t):
    fr = int(round(t * 30)); final = None
    for (x, y, d), kind, k, s in sorted(items, key=lambda q: (("night", "aura", "flash").index(q[1]) if q[1] in ("night", "aura", "flash") else 5, -q[0][2] if q[1] == "aura" else 0)):      # the farther fire stands behind the nearer one
        if d <= 0 or k <= 0: continue
        px, py, r = x * W, y * H, s * f / d; rn = np.random.default_rng(fr * 7 + 3)
        if kind == "aura" and r * 6 < W and xx.shape[1] == W and not (px - 3.2 * r <= 0 and px + 3.2 * r >= W):      # a small fire: only its own window is painted
            x0, x1, y0, y1 = (int(np.clip(v_, 0, m_)) for v_, m_ in ((px - 3.2 * r, W), (px + 3.2 * r, W), (py - 4.2 * r, H), (py + 1.9 * r, H)))
            if x1 - x0 > 8 and y1 - y0 > 8 and (x1 - x0) * (y1 - y0) < .8 * W * H: s_ = (slice(y0, y1), slice(x0, x1)); w_, h_ = x1 - x0, y1 - y0; out = out.copy(); out[s_] = zap(out[s_], [(((px - x0) / w_, (py - y0) / h_, d), kind, k, s)], w_, h_, f, yy[s_] - y0, xx[s_] - x0, noise, smp, t)[0]
            if (x1 - x0) * (y1 - y0) < .8 * W * H: continue
        if kind == "night":                                                      # everything sinks into dark blue, the bright parts keep a rim
            l = (np.clip(out, 0, 1) @ np.array([.3, .55, .15]))[..., None]; out = out * (1 - k) + (l ** 1.9 * np.array([.20, .26, .52]) + np.array([.008, .008, .025])) * k
        elif kind == "flash":
            out = scr(out, np.exp(-np.hypot(xx - px, yy - py) / max(r, 1))[..., None] * HOT * k * 1.6)
        elif kind == "aura":                                                     # the air round him burns: drawn flames in flat tones, black shreds torn off at the edge
            u, v = (xx - px) / r, (yy - py) / r; T = t * .62; h = np.clip((1.12 - v) / 3.5, 0, 1.4)                  # h: 0 at his feet, 1 at the tips
            bend = (smp(noise, u * .10 + .2, v * .10 + T * .8) - .5) * 1.5 * h; x_ = u + bend + .10 * np.sin(v * 2.4 + t * 10) * h; uu = np.abs(x_)
            tong = smp(noise, x_ * .62 + .3, v * .085 + T) - .5; fine = smp(noise, x_ * 1.5 + .7, v * .24 + T * 1.7) - .5; wd = (.50 + .62 * np.maximum(0, np.sin(np.pi * np.clip(h, 0, 1) ** .75)) ** .8) * (.4 + .6 * k)
            q = 1.0 - (uu / np.maximum(wd, .05)) ** 1.5 + (tong * 3.4 + fine * 1.3) * (.30 + 1.1 * h) - np.clip(h - (.22 + .30 * k), 0, 2) * 2.6 
            foot = 1.0 + .13 * np.sqrt(np.clip(1 - (u / 1.5) ** 2, 0, 1)); nb = smp(noise, u * 1.1 + .4, T * 1.3 + .7) - .5; low = np.clip((v - .15) / .6, 0, 1); hh = (.42 + 1.5 * nb + .9 * fine) * np.clip(1.25 - np.abs(u) / (1.25 + .25 * k), 0, 1) ** .7      # the fire grows out of the ground in a round patch: closed skirt of tongues, no gap below
            skirt = 1.45 * (1 - (foot - v) / np.maximum(.03, hh)); q = np.maximum(q * (1 - low) + np.maximum(q, .45 - np.abs(u) * .5) * low, np.where(hh > .03, skirt, -9)); q = np.minimum(q, (foot + .05 * fine + .03 * nb - v) / .035)
            st = lambda e, d_=.05: np.clip((q - e) / d_ + .5, 0, 1)[..., None]; shred = smp(noise, x_ * .8 + .15, v * .13 + T * 1.25 + .5) + fine * .35; ink = (np.clip((shred - .57) / .03, 0, 1) * np.clip((.55 - v) / .3, 0, 1))[..., None] * (1 - st(.95, .25)); al = min(1, k * 1.4)
            col = np.array([.34, .05, .02]) * (1 - st(.14)) + np.array([.90, .24, .03]) * st(.14); col = col * (1 - st(.52)) + np.array([1, .52, .06]) * st(.52); col = col * (1 - st(.98)) + np.array([1, .80, .30]) * st(.98); col = col * (1 - st(1.5, .2)) + np.array([1, .95, .72]) * st(1.5, .2); col = col * (1 - ink) + np.array([.05, .018, .03]) * ink
            out = scr(out, np.exp(-np.maximum(0, uu / 1.5) ** 2 - ((v + .4) / 1.9) ** 2)[..., None] * np.array([1, .42, .10]) * .55 * al); out = out * (1 - st(0) * al * .93) + col * st(0) * al * .93
            out = scr(out, np.exp(-(u / 1.9) ** 2 - ((v - 1.12) / .22) ** 2)[..., None] * np.array([1, .42, .10]) * .6 * al)      # its light lies on the ground
            im = Image.new("L", (W, H), 0); dr = ImageDraw.Draw(im); re = np.random.default_rng(77)
            for i in range(46):                                                  # embers go up with the hot air
                g, sp, ph = re.uniform(-1.3, 1.3), re.uniform(.5, 1.4), re.random(); z_ = (t * sp + ph) % 1; ex = px + (g + .25 * np.sin(z_ * 9 + i)) * r; ey = py + (1.0 - 3.6 * z_) * r; e_ = max(1, .018 * r * (1 - z_)); dr.ellipse([ex - e_, ey - e_ * 1.7, ex + e_, ey + e_ * 1.7], fill=int(255 * (1 - z_)))
            out = glow(im, H, HOT, GOLD, RED, al)(out)
        elif kind.startswith("comet"):                                           # a burning rock: fire in flat tones lies on its front and streams away behind; "comet|angle on the screen of its tail|length"
            _, an, ln, *tr_ = kind.split("|"); an, ln = float(an), float(ln); ca, sa = np.cos(an), np.sin(an); reach = r * (1.4 + ln * 1.15); x0, x1 = int(max(0, min(px - 1.9 * r, px + ca * reach - 1.7 * r))), int(min(W, max(px + 1.9 * r, px + ca * reach + 1.7 * r))); y0, y1 = int(max(0, min(py - 1.9 * r, py + sa * reach - 1.7 * r))), int(min(H, max(py + 1.9 * r, py + sa * reach + 1.7 * r)))
            if x1 - x0 < 3 or y1 - y0 < 3: continue
            s_ = (slice(y0, y1), slice(x0, x1)); X_, Y_ = (xx[s_] - px) / r, (yy[s_] - py) / r; v = X_ * ca + Y_ * sa; u = -X_ * sa + Y_ * ca; ds = np.hypot(X_, Y_); T = t * .9
            n1 = smp(noise, u * .16 + .3 + .05 * np.sin(v * 1.3 - t * 7), v * .045 - T) - .5; n2 = smp(noise, u * .42 + .6, v * .12 - T * 2.1) - .5; wd = np.where(v < 0, np.sqrt(np.clip(1.16 ** 2 - v * v, 0, 9)), 1.16 * np.clip(1 - v / ln, 0, 1) ** .75)
            q = (1 - np.abs(u) / np.maximum(wd, .02)) * 1.25 + (n1 * 3.0 + n2 * 1.5) * np.clip(.16 + .30 * np.maximum(v + .3, 0), 0, .8) + .10 - np.clip(v / ln, 0, 1) * .35; q = np.where(wd < .03, -1, q); hl = np.clip((3.2 - ln) / 1.2, 0, 1); g_ = np.arctan2(Y_, X_) / 6.2832; tg_ = smp(noise, g_ * 2 + .1, ds * .10 - T * 1.2) * .7 + smp(noise, g_ * 5, ds * .22 - T * 2.2) * .5 - .6; q = np.maximum(q, (1.12 + 1.7 * tg_ - ds) * 1.9 + .55) if hl > .5 and not tr_ else q      # seen from the front: tongues all round
            body = np.clip((1.0 - ds) / .10, 0, 1); rim = np.clip((ds - .74) / .24, 0, 1) * np.clip(.75 - v * .5, .25, 1); veil = 1 - body * (1 - .85 * rim * np.clip(.45 + n2 * 2.4 + n1, 0, 1))
            if DEPTH and DEPTH[0].shape == (H, W): veil = (DEPTH[0][s_] > min(d + s * .1, 185)) * 1.0 if tr_ else veil * (DEPTH[0][s_] > min(d - s * 1.05, 185))
            ed_ = np.minimum(np.minimum(xx[s_] - x0 if x0 else 1e6, x1 - xx[s_] if x1 < W else 1e6), np.minimum(yy[s_] - y0 if y0 else 1e6, y1 - yy[s_] if y1 < H else 1e6)) / r; ed_ = np.clip(ed_ / .5, 0, 1)[..., None]; st = lambda e, w_=.05: np.clip((q - e) / w_ + .5, 0, 1)[..., None]; al = (st(.02) * veil[..., None]) * min(1, k * 1.3); col = np.array([.36, .04, .03]) * (1 - st(.16)) + np.array([.92, .20, .04]) * st(.16); col = col * (1 - st(.42)) + np.array([1, .50, .07]) * st(.42); col = col * (1 - st(.72)) + np.array([1, .82, .34]) * st(.72); col = col * (1 - st(1.02, .1)) + np.array([1, .97, .82]) * st(1.02, .1)
            o_ = out[s_]; o_ = scr(o_, np.exp(-np.maximum(0, np.abs(u) / np.maximum(wd, .3) - .6) ** 2 * 3)[..., None] * np.array([1, .30, .06]) * .5 * k * (veil[..., None] * .7 + .3) * ed_ * np.clip(1.1 - v / ln, 0, 1)[..., None]); o_ = o_ * (1 - al * .95) + col * al * .95; out = out.copy(); out[s_] = o_
            if r > 14:
                im = Image.new("L", (W, H), 0); dr = ImageDraw.Draw(im); re = np.random.default_rng(31)
                for i in range(90):                                              # sparks torn off, they fall behind
                    a0, sp, ph = re.uniform(-1.25, 1.25), re.uniform(.6, 1.6), re.random(); z_ = (t * sp + ph) % 1; v_ = -.6 + z_ * ln * 1.1; u_ = a0 * (1 + .35 * z_ * np.sin(i)); ex, ey = px + (v_ * ca - u_ * sa) * r, py + (v_ * sa + u_ * ca) * r; e_ = max(1, .020 * r * (1 - z_)); l_ = e_ * 5; dr.line([ex, ey, ex + ca * l_, ey + sa * l_], fill=int(255 * (1 - z_)), width=max(1, int(e_)))
                out = glow(im, H, HOT, GOLD, RED, min(1, k))(out)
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
        elif kind == "ink":                                                      # the blow, drawn: k = drawings since it landed. A black flash with a white rim, white, black again, then brush strokes run outwards on white paper
            n = int(k) - 1; l = np.clip(out, 0, 1) @ np.array([.35, .5, .15]); a = np.arctan2(yy - py, (xx - px) * .8); q = np.hypot(xx - px, yy - py) / H; e = np.abs(np.gradient(l, axis=0)) + np.abs(np.gradient(l, axis=1)); e = np.maximum(e, np.maximum(np.roll(e, 1, 0), np.roll(e, 1, 1))); line = np.clip((e - .035) / .03, 0, 1); body = MASK[0] if MASK and MASK[0].shape == l.shape else np.zeros_like(l); hat = np.sin((xx * .8 + yy) * 6.283 / (H / 150)); tone = np.clip((.15 - l) / .02 + .5, 0, 1); tone = np.maximum(tone, np.clip((hat - .35) / .3, 0, 1) * np.clip((.27 - l) / .02, 0, 1))
            z_ = n // 2; th = a / 6.2832; st_ = smp(noise, th * 7.0 + z_ * .37, q * .10 + z_ * .21) * .6 + smp(noise, th * 23.0 + z_ * .11, q * .16 + z_ * .43) * .55; R0 = .05 + .115 * max(0, n - 2) ** .85; wd = .10 + .05 * n; ring = np.exp(-((q - R0) / wd) ** 2) + .8 * np.exp(-((q - R0 * .42) / (wd * .5)) ** 2) * (n > 6) + (.95 * np.clip((q - .30 - .05 * n) / .2, 0, 1) if n < 9 else 0)
            stroke = np.clip((st_ + ring * (.34 if n < 9 else .26) - .92) / .035, 0, 1); near = np.exp(-(q / .16) ** 2); ink_ = np.maximum(stroke * (1 - body * .9), np.maximum(line * np.clip(body + near, 0, 1), tone * body))
            if n == 0: v = line * np.clip(body + near * .8, 0, 1)                                                   # white lines on black
            elif n in (2, 3): v = np.maximum(np.clip((st_ + 1.25 * np.exp(-(q / .20) ** 1.3) - .98) / .05, 0, 1), 0); v = v * (1 - body) + body * (1 - line)
            else: v = 1 - ink_
            final = np.repeat(v[..., None], 3, 2) * np.array([.965, .955, .94]) + .01
        elif kind == "ring":                                                     # pressed air: white bands sweep off the place that was hit; k = seconds since, s = size
            for j, dl in enumerate((0, .07, .16)):
                a_ = k - dl
                if a_ <= 0 or a_ > .75: continue
                R0 = r * (.25 + 5.2 * a_ ** .8); e = np.hypot((xx - px) / .42, yy - py) / R0; ed = smp(noise, np.arctan2(yy - py, xx - px) * .35 + j * .3, a_ * .8) - .5; wd = .07 + .20 * a_; m = np.clip(1 - np.abs(e - 1 - ed * .12) / wd, 0, 1) ** .6 * (1 - a_ / .75) * (.85, .6, .45)[j]; m = m * (1 - .92 * MASK[0]) if MASK and MASK[0].shape == m.shape else m; out = out * (1 - m[..., None]) + np.array([1, .97, .92]) * m[..., None]
        elif kind == "rush":                                                     # flying body: the world behind it runs in lines out of one point, torn white air slides past
            a = np.arctan2(yy - py, xx - px); q = np.hypot(xx - px, yy - py) / H; keep = (MASK[0] if MASK and MASK[0].shape == q.shape else 0) ; b = np.zeros_like(out); amt = np.clip((q - .10) / .5, 0, 1) * .045 * k
            for j in range(9):
                f_ = 1 - amt * j / 8; X_ = np.clip(px + (xx - px) * f_, 0, W - 1).astype(np.int32); Y_ = np.clip(py + (yy - py) * f_, 0, H - 1).astype(np.int32); b += out[Y_, X_]
            m = (1 - keep)[..., None] if MASK else 1; out = out * (1 - m) + b / 9 * m; th = a / 6.2832; sl = smp(noise, th * 5.0 + .1, q * .16 - t * 2.6) * .40 + smp(noise, th * 19.0, q * .22 - t * 3.8 + .4) * .66; w_ = np.clip((sl - .75) / .05, 0, 1) * np.clip((q - .16) / .3, 0, 1) * .72 * k * (1 - keep); out = out * (1 - w_[..., None]) + np.array([1, .95, .88]) * w_[..., None]
        elif kind == "cross":                                                    # the blow: white bars torn out of black ink
            u, v = (xx - px) / H, (yy - py) / H; n = lambda a, b, z_: (smp(noise, a, b + z_) - .5) * 2 + (smp(noise, a * 4, b * 4 + z_) - .5) * .9; w = .10 + .10 * k
            e1 = np.abs(v) - w - (np.abs(u) * .10 + .02) * (1 + 3.2 * n(u * .16 + v * .9, v * .1, .1)); e2 = np.abs(u) - w * .8 - (np.abs(v) * .16 + .02) * (1 + 3.2 * n(v * .16 + u * .9, u * .1, .6)); q = np.minimum(e1, e2); final = np.repeat((1 / (1 + np.exp(np.clip(q * 420, -40, 40))))[..., None], 3, 2) * .95 + .02
    return out, final
