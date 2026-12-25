"""python3 cover_swap.py <the user's cover> <drawing> <mask> <out.jpg> : our Champion takes the place of the big figure on the left"""
import sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
U = Image.open(sys.argv[1]).convert("RGB"); W, H = U.size; A = np.asarray(U).astype(float)
OLD = [(478, 178), (520, 150), (575, 140), (770, 178), (806, 230), (812, 330), (785, 400), (730, 446), (712, 470), (760, 500), (830, 540), (872, 600), (912, 660), (942, 740), (940, 810), (915, 850), (870, 878), (800, 880), (812, 941), (240, 941), (255, 890), (212, 850), (245, 780), (262, 740), (205, 700), (165, 640), (95, 570), (58, 500), (62, 420), (92, 350), (150, 300), (215, 268), (300, 262), (385, 285), (470, 280), (456, 235)]
om = Image.new("L", (W, H), 0); ImageDraw.Draw(om).polygon(OLD, fill=255); om = om.filter(ImageFilter.MaxFilter(19)); crown = Image.new("L", (W, H), 0); ImageDraw.Draw(crown).polygon([(535, 0), (815, 0), (806, 60), (764, 180), (742, 178), (660, 146), (575, 140), (560, 120)], fill=255); M = (np.asarray(om) > 128) & ~(np.asarray(crown) > 128)
F_ = A.copy(); F_[M] = 0; w = (~M).astype(float); acc = np.zeros_like(A); left = np.ones((H, W))                    # smooth filling from the surroundings, from fine to coarse


def bl(x, r):
    """gaussian blur of a plain float array: three box blurs each way"""
    x = x.astype(float); n = max(1, int(r)); 
    for _ in range(3):
        for ax in (0, 1):
            y = np.concatenate([np.repeat(np.take(x, [0], ax), n + 1, ax), x, np.repeat(np.take(x, [-1], ax), n, ax)], ax).cumsum(ax); L = x.shape[ax]; x = (np.take(y, range(2 * n + 1, 2 * n + 1 + L), ax) - np.take(y, range(0, L), ax)) / (2 * n + 1)
    return x


for r in (8, 16, 32, 64, 128, 256):
    ww = bl(w, r); k = np.clip(ww * 3, 0, 1) * left; c = np.stack([bl(F_[..., i], r) for i in range(3)], -1) / (ww[..., None] + 1e-6); acc += c * k[..., None]; left = left * (1 - np.clip(ww * 3, 0, 1))
acc += left[..., None] * np.array([150, 10, 14.]); f = A * ~M[..., None] + acc * M[..., None]
d = A[:, 1385:1672][:, ::-1]; red = np.stack([d[..., 2], d[..., 1] * .42 + d[..., 0] * .5, d[..., 0] * .8], -1); red = np.asarray(Image.fromarray(red.clip(0, 255).astype("uint8")).resize((420, 1378), Image.LANCZOS)).astype(float)[200:200 + H]; full = np.zeros_like(A); full[:, 20:440] = red; fe = np.asarray(Image.fromarray((M * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(14))).astype(float) / 255; X = np.arange(W)[None, :]; fe = fe * np.clip((430 - X) / 70, 0, 1) * np.clip((X - 20) / 40, 0, 1); f = f * (1 - fe[..., None]) + full * fe[..., None]
pic = Image.open(sys.argv[2]).convert("RGB"); m = Image.open(sys.argv[3]).convert("L").filter(ImageFilter.MaxFilter(5)); kx, ky, ox, oy = [float(v) for v in sys.argv[5:9]]
size = (int(pic.width * kx), int(pic.height * ky)); pic = pic.resize(size, Image.LANCZOS); m = m.resize(size, Image.LANCZOS); P = Image.new("RGB", (W, H)); pic = Image.blend(pic, pic.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.7)), .72); P.paste(pic, (int(ox), int(oy))); K = Image.new("L", (W, H), 0); K.paste(m, (int(ox), int(oy)))
if len(sys.argv) > 9:
    P.save(sys.argv[9])
a = np.asarray(ImageEnhance.Contrast(ImageEnhance.Color(P).enhance(1.12)).enhance(1.16)).astype(float); mk = np.asarray(K).astype(float) / 255; inner = np.clip((1 - bl(np.asarray(K).astype(float), 7) / 255) * 2, 0, 1) * mk; a = a * np.array([1.0, .93, .95]) + inner[..., None] * np.array([190, 40, 30.])     # the red fire lights his edges
def scr(b, k, col):
    return 255 - (255 - b) * (1 - np.clip(k, 0, 1)[..., None] * np.array(col) / 255)


big = np.asarray(K.filter(ImageFilter.MaxFilter(15))).astype(float); f = scr(f, bl(big, 40) / 255 * .75, (255, 30, 22)); f = scr(f, bl(big, 13) / 255 * 1.2, (255, 110, 90)); e1 = np.asarray(K.filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(1.6))).astype(float)[..., None] / 255; e2 = np.asarray(K.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(.8))).astype(float)[..., None] / 255
o = f * (1 - e1) + np.array([255, 196, 180.]) * e1; o = o * (1 - e2) + np.array([22, 6, 12.]) * e2; o = o * (1 - mk[..., None]) + a * mk[..., None]; cr = np.asarray(crown.filter(ImageFilter.GaussianBlur(1.5))).astype(float)[..., None] / 255; lum = np.clip(A.max(-1, keepdims=True) / 200, 0, 1); cr = cr * np.clip(lum * 1.2, 0, 1); o = o * (1 - cr) + np.maximum(A, o * .0) * cr
hero = Image.new("L", (W, H), 0); ImageDraw.Draw(hero).rectangle([946, 0, W, H], fill=255); hm = np.asarray(hero.filter(ImageFilter.GaussianBlur(8))).astype(float)[..., None] / 255; o = o * (1 - hm) + A * hm
im = Image.fromarray(o.clip(0, 255).astype("uint8")); n = round(H * 16 / 9); im.crop((0, 0, min(W, n), H)).resize((1280, 720), Image.LANCZOS).save(sys.argv[4], quality=95)
