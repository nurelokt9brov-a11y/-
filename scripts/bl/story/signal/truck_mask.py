"""python3 truck_mask.py <fighters mask> <out> : the lorry of part 3 (drawing 395) joins the silhouettes, with a thin gap round the hero who holds it"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
m = Image.open(sys.argv[1]).convert("L"); W, H = m.size; k = W / 1200; T = Image.new("L", m.size, 0); d = ImageDraw.Draw(T); P = lambda *a: [(x * k, y * k) for x, y in a]; E = lambda x0, y0, x1, y1: d.ellipse([x0 * k, y0 * k, x1 * k, y1 * k], fill=255)
d.polygon(P((168, 160), (350, 73), (398, 90), (484, 57), (667, 128), (667, 212), (752, 245), (752, 340), (745, 365), (640, 360), (578, 352), (480, 352), (370, 352), (165, 362)), fill=255)
for h in (((392, 112), (474, 76), (474, 235), (392, 262)), ((494, 78), (655, 138), (655, 207), (575, 185), (494, 206))):
    d.polygon(P(*h), fill=0)
for b in ((184, 340, 252, 432), (252, 335, 332, 432), (352, 340, 420, 428), (420, 340, 480, 428), (463, 318, 592, 436), (640, 335, 756, 430)):
    E(*b)
a = np.asarray(m).copy(); X = np.arange(W) / k; hero = a.copy(); hero[:, X < 660] = 0; gap = np.asarray(Image.fromarray(hero).filter(ImageFilter.MaxFilter(9))) > 128; t = np.asarray(T) > 128
driver = a.copy(); driver[:, (X < 380) | (X > 560)] = 0; giant = a.copy(); giant[:, X > 166] = 0
Image.fromarray((((t & ~gap) | (hero > 128) | (driver > 128) | (giant > 128)) * 255).astype(np.uint8)).save(sys.argv[2])
