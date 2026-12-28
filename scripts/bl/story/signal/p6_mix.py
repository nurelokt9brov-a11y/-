"""python3 p6_mix.py snd <out.wav> | film <wav> <out.mp4> : the meteor clip, 60 pictures a second. Sounds only, no music: fire, wind, rock, one blow, silence, the burst"""
import sys, os, subprocess, numpy as np
from mighty import Mighty, SR, T, band
from real import Real
SP = os.environ.get("SPX", "/tmp/claude-0/-home-user--/1bb77a2a-702e-5f3f-b250-c3f3a3fcc492/scratchpad")
TOWN = dict(street=(0, 84), roof=(84, 228), leap=(228, 285), after=(285, 477)); SKY = dict(look=(0, 90), climb=(90, 186), side=(186, 264), fist=(264, 294), cracks=(294, 336), shatter=(336, 492))
ORDER = ["street", "roof", "look", "leap", "climb", "side", "fist", "A", "cracks", "B", "shatter", "after"]; L = []; AT = {}
for n in ORDER:
    AT[n] = len(L) / 60; L += [("cards", "a%03d" % i) for i in range(43)] if n == "A" else [("cards", "b%03d" % i) for i in range(16)] if n == "B" else [("m_town", "%04d" % i) for i in range(*TOWN[n])] if n in TOWN else [("m_sky", "%04d" % i) for i in range(*SKY[n])]
END = len(L) / 60


def snd(path):
    out = np.zeros((int(END * SR) + 1, 2)); M = Mighty(out); X = Real(M); a = AT; HIT = a["A"]; WHITE = HIT + 17 / 60; CR = a["cracks"]; BOOM = a["B"]; GO = a["leap"] + .52; r = np.random.default_rng(4)
    def roar(t0, t1, g0, g1, lo=40, hi=1500, seed=0):                             # the burning mountain: torn low noise that comes nearer
        u = T(t1 - t0); n = [np.random.default_rng(seed + c).normal(size=len(u)) for c in (0, 1)]; fl = band(np.random.default_rng(seed + 5).normal(size=len(u)), 1, 9); fl = 1 + .45 * fl / (np.abs(fl).max() + 1e-9); env = (g0 + (g1 - g0) * (u / u[-1]) ** 1.6) / max(g0, g1) * fl * np.clip(u / .15, 0, 1) * np.clip((u[-1] - u) / .06, 0, 1); M.lay(t0, np.stack([np.tanh(2 * band(q, lo, hi) / np.std(band(q, lo, hi)) * .5) * env for q in n], 1), max(g0, g1), .3)
    from real import rec, slow
    def fire(t0, t1, g0, g1, rate=.7, hi=3200, seed=0):                          # one short recorded flame laid over itself again and again: a fire that goes on
        q = np.random.default_rng(seed); n = int((t1 - t0) * SR); y = np.zeros((n, 2)); i = -int(.2 * SR)
        while i < n:
            z = slow(rec("flame_0"), rate * q.uniform(.8, 1.25)); z = z * (np.sin(np.pi * np.arange(len(z)) / len(z)) ** 1.2)[:, None] * q.uniform(.7, 1.1); z = z[:, ::-1] if q.random() < .5 else z; j = max(0, i); z = z[j - i:][:max(0, n - j)]; y[j:j + len(z)] += z; i += int(len(slow(rec("flame_0"), rate)) * .33)
        y = np.stack([band(y[:, c], 70, hi) for c in (0, 1)], 1); u = np.arange(n) / n; M.lay(t0, y * ((g0 + (g1 - g0) * u) / max(g0, g1) * np.clip(u * n / SR / .08, 0, 1) * np.clip((1 - u) * n / SR / .08, 0, 1))[:, None], max(g0, g1), .2)
    # the city, the roof
    X.play("p3_wind", 0, .13, 1, 60, 1600, dur=5.6, fin=.05, fout=.4, start=2); roar(0, GO, .20, .46, 35, 900, 1); X.play("c_quake", 0, .34, .55, 25, 420, dur=5.6, fin=.3, fout=.4); fire(0, a["look"] + .7, .16, .30, .6, 2800, 1)
    M.drop(a["look"] + .72, 1.1, 58, 30, .45, 2.5); fire(a["look"] + .66, GO, .40, .50, .8, 3600, 2)        # his eyes light up
    # the roof breaks, he is gone
    X.rocks(a["leap"] + .38, .5, .30, .8, 2600, 0, .3, .05); [X.split(a["leap"] + t, g, q, p) for t, g, q, p in ((.40, .40, .6, -.3), (.47, .5, .5, .3))]
    X.punch(GO, .95, 1.6, ("hit35", "hit21", "hit22"), sub=.8, tail=1.1); X.boulder(GO + .01, .85, .55); M.wall(GO, .9, .40, 4200); X.rocks(GO + .05, 1.0, .40, .8, 2800, -.3)
    # up through the clouds
    X.play("p3_wind", GO + .1, .55, 1.7, 120, 4200, dur=a["fist"] - GO - .1, fin=.2, fout=.08, start=1); roar(a["climb"], a["side"], .34, .62, 45, 2000, 11); fire(GO, a["fist"], .42, .62, .85, 3800, 3)
    roar(a["side"], a["fist"], .55, .95, 28, 1100, 21); X.play("c_quake", a["side"], .55, .7, 25, 500, dur=1.3, fin=.1, fout=.06, start=.6)
    u = T(HIT - a["fist"]); M.lay(a["fist"], band(r.normal(size=len(u)), 90, 1500) * (u / u[-1]) ** 2.2, .55, .1); M.lay(a["fist"], np.sin(2 * np.pi * np.cumsum(38 + 60 * (u / u[-1]) ** 2) / SR) * (u / u[-1]) ** 1.5, .55, .05)
    # ONE blow
    X.punch(HIT, 1.30, 1.5, ("hit24", "hit36", "hit34"), sub=1.2, tail=.9); X.punch(HIT + .004, .8, 2.4, ("hit19", "hit37", "hit25"), sub=0); X.boulder(HIT + .004, .9, .45); M.drop(HIT, .9, 95, 28, 1.0, 3.0); M.wall(HIT, .5, .45, 5000)
    # after the silence: it cracks, nearer and nearer
    for i, t in enumerate(np.cumsum([.03, .13, .11, .09, .075, .06, .05, .04, .035])): X.split(CR + t, .26 + .075 * i, .85 - .045 * i, (-.5, .4, -.2, .5, -.4, .1, .4, -.3, 0)[i])
    X.play("c_quake", CR, .62, .7, 25, 600, dur=.72, fin=.4, fout=.03, start=.8)
    # and is not there any more
    M.drop(BOOM, 3.0, 85, 24, 1.25, 3.2); M.wall(BOOM, 2.8, 1.05, 6000); X.punch(BOOM, 1.0, 2.6, ("hit35", "hit02", "hit22"), sub=.8, tail=1.6); X.boulder(BOOM + .01, 1.1, .35); X.boulder(BOOM + .07, .8, .5, .4)
    X.rocks(BOOM + .05, 2.8, .85, .55, 2600, -.2, 1.0, .03); X.rocks(BOOM + .20, 2.4, .50, .8, 3400, .4, 1.3, .1); [X.boulder(BOOM + t, g, q, p) for t, g, q, p in ((.42, .5, .6, -.5), (.75, .42, .7, .5), (1.12, .36, .62, -.3), (1.6, .28, .75, .4), (2.1, .2, .7, -.4))]; fire(BOOM + .1, a["after"] + 1.2, .55, .03, .6, 3000, 4)
    # crumbs fall far away, wind on the roof
    X.play("p3_wind", a["after"] - .5, .16, 1, 60, 1800, dur=END - a["after"] + .5, fin=.6, fout=.8, start=6); [X.boulder(a["after"] + t, g, q, p) for t, g, q, p in ((.7, .10, .42, -.6), (1.5, .08, .38, .6), (2.3, .06, .4, -.2))]
    for t, p in ((.3, -.6), (1.0, .5), (1.8, -.2)): u = T(1.1); M.lay(a["after"] + t, band(r.normal(size=len(u)), 180, 1100) * np.sin(np.pi * u / 1.1) ** 2, .045, .5)
    x = M.finish(((WHITE, CR - .015, .004), (END - .02, 99, 0)), -12.5, .24, path, body=.7, drive=.85, fade=.8); print("length %.2f" % END, {k: round(v, 2) for k, v in a.items()})


def film(wav, mp4):
    from PIL import Image, ImageFilter
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080", "-r", "60", "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", "-shortest", mp4], stdin=subprocess.PIPE); miss = 0; b0 = round(AT["shatter"] * 60)
    for i, (d, n) in enumerate(L):
        f = "%s/%s/%s.png" % (SP, d, n)
        if not os.path.exists(f): miss += 1; f = "%s/%s/%04d.png" % (SP, d, int(n) - 1)
        im = np.asarray(Image.open(f).convert("RGB"), np.float32) / 255; k = 0
        if d == "m_sky" and int(n) >= 336: k = 1 - min(1, max(0, (i - b0 - 32) / 26))                     # the burst: black and white, then the colour comes back
        if d == "m_sky" and 294 <= int(n) < 336: k = 1
        if k: g = im @ np.array([.42, .48, .10], np.float32); dk = d == 'm_sky' and int(n) < 336; g = np.clip(g * 1.5, 0, 1) ** .62 if dk else np.clip((g - .5) * 1.55 + .47, 0, 1); g = g if dk else g * g * (3 - 2 * g); im = im * (1 - k) + g[..., None] * k
        if i > len(L) - 24: im = im * (1 - (i - len(L) + 24) / 24)
        p.stdin.write((im * 255 + .5).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait(); print("pictures", len(L), "missing", miss)


if __name__ == "__main__": snd(sys.argv[2]) if sys.argv[1] == "snd" else film(*sys.argv[2:4])
