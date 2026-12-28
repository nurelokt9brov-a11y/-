"""The great outdoors of part two: photographed evening sky, sea of cloud, air between near and far, light round the edges"""
import os
import numpy as np
from PIL import Image
T = "/home/user/-/assets/ph/tex/"; _C = {}


def noise_tile(n=1024, p=1.75, seed=4):
    k = "n%d%s" % (seed, p)
    if k not in _C:
        r = np.random.default_rng(seed); f = np.hypot(np.fft.fftfreq(n)[:, None], np.fft.fftfreq(n)[None]); f[0, 0] = 1; a = np.fft.ifft2(np.fft.fft2(r.normal(size=(n, n))) / f ** p).real; a = (a - a.mean()) / a.std(); _C[k] = np.clip(.5 + a * .22, 0, 1).astype(np.float32)
    return _C[k]


def smp(a, x, y):
    """bilinear, wraps round; x, y in 0..1"""
    h, w = a.shape[:2]; x = (x % 1) * w; y = (y % 1) * h; i, j = np.floor(x).astype(int), np.floor(y).astype(int); u, v = (x - i), (y - j); i1, j1 = (i + 1) % w, (j + 1) % h; i, j = i % w, j % h
    if a.ndim == 3: u, v = u[..., None], v[..., None]
    return (a[j, i] * (1 - u) + a[j, i1] * u) * (1 - v) + (a[j1, i] * (1 - u) + a[j1, i1] * u) * v


def epic(img, z, m, people, W, H, gf, yy, xx):
    s_ = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1)); C = np.array(m["cam"]); f = m["fx"] * W; D = np.stack([(xx - W / 2) / f, -(yy - H / 2) / f, -np.ones_like(xx, dtype=np.float32)], 2) @ C[:3, :3].T; o = C[:3, 3]; t = m.get("time", 0)
    if "sky" not in _C:
        im = Image.open(T + "the_sky_is_on_fire/sky.jpg"); im.draft("RGB", (4096, 2048)); a = np.asarray(im.convert("RGB").resize((4096, 2048))).astype(np.float32) / 255; _C["sky"] = a
    az = np.arctan2(D[..., 0], D[..., 1]); el = np.arctan2(D[..., 2], np.hypot(D[..., 0], D[..., 1])); sun = np.radians(m.get("sunaz", 8)); q = m.get("skyzoom", .72); da = (az - sun + np.pi) % (2 * np.pi) - np.pi; lim = 1.0; da = np.where(np.abs(da) > lim, np.sign(da) * (2 * lim - np.abs(da)), da); da = np.where(np.abs(da) > lim, -np.sign(da) * lim, da); sky = smp(_C["sky"], .664 + da * q / 6.2832, .478 - np.clip(el + .02, 0, 1.4) * q / 3.1416); near = np.exp(-(((az - sun) / .55) ** 2 + ((el - .10) / .42) ** 2))[..., None]
    sky = sky ** 1.35 * np.array([1.10, .92, .98]); sky = sky * (.70 + .75 * near) + near ** 2 * np.array([.30, .17, .08]); sky = 1 - np.exp(-sky * np.array([1.5, 1.35, 1.4])); hi = s_(.55, .95, sky[..., 1:2]); sky = sky * (1 - hi * .8) + np.array([1.0, .84, .62]) * hi * .8; far = np.array([.50, .30, .42]) * (1 - near) + np.array([1.0, .60, .34]) * near; lw = (1 - s_(-.03, .045, el))[..., None]; sky = sky * (1 - lw) + far * (.92 + .10 * near) * lw; solid = (z < 198)[..., None]
    if m.get("bolt"): sky = sky + m["bolt"] * np.array([.35, .38, .55])
    # stone: dusk between us and it
    a = img * np.array([1.10, .96, .98]); a = np.clip(a, 0, 1.4); lm = a.mean(2, keepdims=True); st = np.clip((z - 12) / 10, 0, 1)[..., None]; a = a * (1 + st * (np.clip(lm / .34, 0, 1.7) ** .55 - 1)); edge = gf((z > 198).astype(np.float32), 1.5)[..., None]; a[..., 1:2] = np.where(edge > .02, np.minimum(a[..., 1:2], (a[..., 0:1] + a[..., 2:3]) * .5), a[..., 1:2]); hz = (1 - np.exp(-np.clip(z - 14, 0, 200) / m.get("air", 330)))[..., None]; a = a * (1 - hz) + far * hz * .92 + a * hz * .08; rim = (gf((z > 198).astype(np.float32), 5) * (z > 24))[..., None]; a = a + rim * np.array([1.0, .52, .22]) * (.10 + .75 * near); out = np.where(solid, a, sky)
    # the sea of cloud: a landscape of billows, looked through step by step at half size
    L = m.get("sea", o[2] - 17); nz = noise_tile(p=2.0); ns = noise_tile(p=2.7, seed=9); d2 = D[::2, ::2]; Z2 = np.where(z < 198, z, 1e6)[::2, ::2]
    def hgt(X, Y_, fine=True):
        a = smp(ns, X / 420 + t * .004, Y_ / 420); b = np.abs(smp(nz, X / 230 - t * .005, Y_ / 230) - .5) * 2; h = (a - .5) * 34 + (1 - b) * 11 - 7
        return h + (1 - np.abs(smp(nz, X / 74 + .3, Y_ / 74 + t * .008) - .5) * 2) * 3.6 if fine else h
    hit = np.full(Z2.shape, 1e6); pt = 14.0; ys = np.where((d2[..., 2] < .16).any(1))[0]; y0 = ys[0] if len(ys) else 0; ds = d2[y0:]; hs = hit[y0:]
    fl = ds.reshape(-1, 3); hf = np.full(len(fl), 1e6); pv = np.zeros(len(fl)); T_ = [14 * (90 ** (i / 63)) for i in range(65)]
    for i in range(64 if L > -300 else 0):                                    # over the city there is no cloud below
        tt = T_[i]; low = o[2] + np.minimum(fl[:, 2] * tt, fl[:, 2] * T_[i + 1]) < L + 25; q_ = np.nonzero(low & (hf > 9e5))[0]        # only where the ray is low enough to meet a billow now or at the next step, and has met none yet
        if not len(q_): pt = tt; continue
        g = fl[q_]; e = o[2] + g[:, 2] * tt - (L + hgt(o[0] + g[:, 0] * tt, o[1] + g[:, 1] * tt) * min(1, .25 + tt / 160)); n_ = e < 0
        if i: p_ = pv[q_[n_]]; hf[q_[n_]] = pt + (tt - pt) * np.clip(p_ / np.maximum(p_ - e[n_], 1e-4), 0, 1)
        pv[q_] = e; pt = tt
    hs[:] = hf.reshape(hs.shape)
    X, Y_ = o[0] + d2[..., 0] * np.minimum(hit, 1300), o[1] + d2[..., 1] * np.minimum(hit, 1300); sx, sy = np.sin(sun), np.cos(sun); c0 = hgt(X, Y_); sl = (c0 - hgt(X + sx * 10, Y_ + sy * 10)) / 10; li = np.clip(.42 + sl * 1.15 + (c0 - 2) * .022, 0, 1); fd = np.exp(-np.minimum(hit, 1300) / 520); dn = (hit < 9e5) * (1 - np.exp(-np.clip(Z2 - hit, 0, 500) / 7)) * s_(18, 40, hit)
    rs = lambda a: np.asarray(Image.fromarray(gf(a.astype(np.float32), .8) if a.shape == Z2.shape else a).resize((W, H), Image.BICUBIC))[..., None]; li, fd, dens = rs(li), rs(fd), rs(dn); sea = np.array([.30, .20, .40]) * (1 - li) + np.array([1.0, .70, .58]) * li; sea = sea * (.72 + .5 * near); sea = sea * fd + far * (1 - fd); out = out * (1 - dens) + sea * dens
    for x, y, d, w, al, *rt in m.get("mist", []):                                 # shreds of mist, each at its own depth
        if d > 1:
            r = w * f / d; u, v = (xx - x * W) / r, (yy - y * H) / (r * (rt[0] if rt else .30)); b = np.exp(-(u * u + v * v)); n = s_(.40, .72, smp(nz, u * .16 + x * 3 + t * .01, v * (.055 if not rt else .16 * rt[0]) + y * 5) + b * (.10 if not rt else .34)); e = (b * n * al * s_(-6, 10, np.where(z < 198, z, 1e6) - d))[..., None]; c = np.array([.62, .46, .60]) * (1 - near) + np.array([1.0, .74, .56]) * near; out = out * (1 - e) + c * e
    for x, y, d in m.get("hot", []):
        if d > 0:
            r = 2.6 * f / d; e = np.exp(-((xx - x * W) ** 2 + ((yy - y * H) * 1.5) ** 2) / (2 * r * r))[..., None]; r2 = r * .30; e2 = np.exp(-((xx - x * W) ** 2 + ((yy - y * H) * 1.6) ** 2) / (2 * r2 * r2))[..., None]; out = 1 - (1 - np.clip(out, 0, 1)) * (1 - e * min(1, .60 * m.get("hotk", 1)) * np.array([1.0, .42, .10])) * (1 - e2 * min(1, .85 * m.get("hotk", 1)) * np.array([1, .80, .42]))
    p = people; w_ = img * np.array([.88, .80, .96]); w_ = w_ + (w_ * w_ * (3 - 2 * w_) - w_) * .4; out = out * (1 - p) + w_ * p                     # people keep their clean paint in evening shade
    if m.get("tint"): out = np.clip(out, 0, 1.2) * np.array(m["tint"])           # the light of a burning sky on everything
    if m.get("dark"):                                                         # the ships stand before the sun
        out = out * (1 - m["dark"] * np.array([.62, .66, .50]))
    if m.get("still"):                                                        # time has stopped: cold, without colour
        g_ = np.clip(out, 0, 1) @ np.array([.3, .55, .15]); out = out * (1 - .82 * m["still"]) + g_[..., None] * np.array([.72, .90, 1.12]) * .82 * m["still"]
    if m.get("zap"):                                                          # darkness first, so that living light stays bright in it
        from zap import zap; b4n = out; out, _ = zap(out, [q_ for q_ in m["zap"] if q_[1] == "night"], W, H, f, yy, xx, noise_tile(), smp, t)
        out = out * (1 - p * .45) + b4n * p * .45
    if m.get("light"):                                                        # lines of living light: a sharp white-hot core and a wide golden glow
        from PIL import ImageDraw, ImageFilter
        for front in (2, 0, 1, 3):
            im = Image.new("L", (W, H), 0); dr = ImageDraw.Draw(im)
            for l_, w_, k_, fr in m["light"]:
                if fr == front:
                    P_ = [(x * W, y * H, max(1.0, w_ * f / d)) for x, y, d in l_ if d > 0]
                    if fr == 3:                                               # a shape full of light (an eye), smooth at the edges
                        h_ = min(W - 1, max(0, int(np.mean([a[0] for a in P_])))), min(H - 1, max(0, int(np.mean([a[1] for a in P_])))); d3 = np.mean([x[2] for x in l_])
                        if z[h_[1], h_[0]] > d3 - .10:
                            b4 = Image.new("L", (W * 4, H * 4), 0); ImageDraw.Draw(b4).polygon([(a[0] * 4, a[1] * 4) for a in P_], fill=int(255 * k_)); im.paste(b4.resize((W, H), Image.LANCZOS), mask=b4.resize((W, H), Image.LANCZOS))
                        continue
                    for a, b, d_ in zip(P_, P_[1:], [x[2] for x in l_ if x[2] > 0][1:]):
                        X_, Y_ = int(np.clip((a[0] + b[0]) / 2, 0, W - 1)), int(np.clip((a[1] + b[1]) / 2, 0, H - 1))
                        if front and z[Y_, X_] < d_ - .10:                    # something stands before it
                            continue
                        dr.line([a[:2], b[:2]], fill=int(255 * k_), width=max(1, round((a[2] + b[2]) / 2))); q = b[2] / 2; q > 1.2 and dr.ellipse([b[0] - q, b[1] - q, b[0] + q, b[1] + q], fill=int(255 * k_))
            if im.getbbox():
                B = lambda s: np.asarray(im.filter(ImageFilter.GaussianBlur(s * H / 1080)), np.float32) / 255; g_ = B(1.0)[..., None] * np.array([1, .96, .80]); e_ = np.clip(B(9) * 1.1, 0, 1)[..., None] * np.array([1.0, .66, .20]) * .85; h_ = np.clip(B(48) * 1.6, 0, 1)[..., None] * np.array([1.0, .45, .12]) * .75; v_ = 1 if front in (1, 3) else 1 - people if front == 0 else (z >= 189)[..., None] * 1.0; o_ = 1 - (1 - np.clip(out, 0, 1)) * (1 - np.clip(e_, 0, 1) * v_) * (1 - np.clip(h_, 0, 1) * v_); c_ = np.clip(B(.8) * 1.15, 0, 1)[..., None] * v_; out = o_ * (1 - c_) + np.array([1, .97, .84]) * c_
    if m.get("zap"):
        import zap as Z_; Z_.MASK[:] = [p[..., 0]]; Z_.DEPTH[:] = [z]; b4_ = np.clip(out, 0, 1); out, fin = zap(out, [q_ for q_ in m["zap"] if q_[1] != "night"], W, H, f, yy, xx, noise_tile(), smp, t)
        if fin is not None: return fin
        out = out * (1 - p * .95) + b4_ * p * .95                             # the one who burns is not burnt out himself
    if m.get("bw"):                                                           # the blow itself: one moment of pure ink
        x0, y0, _ = m["bw"][0]; a_ = np.arctan2(yy - y0 * H, xx - x0 * W); d_ = np.hypot(xx - x0 * W, yy - y0 * H) / H; rn = np.random.default_rng(5).random(720); s1 = rn[((a_ + np.pi) / (2 * np.pi) * 719).astype(int)]; l_ = np.clip(out, 0, 1) @ np.array([.35, .5, .15]); v = (l_ > np.median(l_)) * 1.0; v = np.where(d_ > .22 + .75 * s1, 0.0, v); v = np.where(d_ < .10 + .16 * s1 ** 3, 1.0, v); v = 1 - v if m["bw"][1] else v; v = np.where(p[..., 0] > .5, m["bw"][1] * 1.0, v); return np.repeat(v[..., None], 3, 2) * .97 + .015
    out = np.clip(out, 0, 1); return out + (out * out * (3 - 2 * out) - out) * .30
