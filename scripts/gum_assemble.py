"""Gum short: RGBA 24 fps frames over #9AD7F8, documentary-style captions, 60 fps iPhone-friendly mp4.
usage: gum_assemble.py <frames_dir> <words.json> <mix.wav> <out.mp4> [first] [last]
Captions: small white sentence-case text, 2-3 words per chunk, soft drop shadow, low in the frame.
"""
import sys, json, subprocess, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FR, WJ, AUD, OUT = sys.argv[1:5]
A = int(sys.argv[5]) if len(sys.argv) > 5 else 0
Z = int(sys.argv[6]) if len(sys.argv) > 6 else 734
FPS = int(os.environ.get("FPS_IN", "24"))
W, H = 1080, 1920
font = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf", 62)
Y = int(H * 0.78)

words = json.load(open(WJ))
chunks, cur = [], []
for w in words:
    cur.append(w)
    txt = w[2]
    if len(cur) >= 3 or txt[-1:] in ".,?!…" or (len(cur) >= 2 and len(" ".join(x[2] for x in cur)) > 16):
        chunks.append(cur)
        cur = []
if cur:
    chunks.append(cur)
CH = []
for i, c in enumerate(chunks):
    a = c[0][0]
    b = chunks[i + 1][0][0] if i + 1 < len(chunks) else c[-1][1] + 0.5
    b = min(b, c[-1][1] + 0.7)
    text = " ".join(x[2] for x in c).strip().rstrip(",.")
    CH.append((a, b, text))

_cache = {}


def caption_layer(text):
    if text in _cache:
        return _cache[text]
    layer = Image.new("RGBA", (W, 200), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    tw = d.textlength(text, font=font)
    x = (W - tw) / 2
    sh = Image.new("RGBA", (W, 200), (0, 0, 0, 0))
    ds = ImageDraw.Draw(sh)
    ds.text((x + 3, 63), text, font=font, fill=(0, 0, 0, 200))
    sh = sh.filter(ImageFilter.GaussianBlur(5))
    layer.alpha_composite(sh)
    d.text((x, 60), text, font=font, fill=(255, 255, 255, 255), stroke_width=1, stroke_fill=(40, 40, 40, 120))
    _cache[text] = layer
    return layer


def caption(im, t):
    for a, b, text in CH:
        if a <= t < b:
            im.alpha_composite(caption_layer(text), (0, Y - 60))
            return


yy, xx = np.mgrid[0:H, 0:W]
grad = 0.86 + 0.2 * (yy / H)  # slightly deeper blue at the top, lighter at the bottom
rr = np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H * 0.45) / H) ** 2)
base = np.array([0x9A, 0xD7, 0xF8], float)
g = (base[None, None, :] * (grad - 0.08 * rr + 0.04)[..., None]).clip(0, 255).astype(np.uint8)
BG = Image.fromarray(g, "RGB").convert("RGBA")

p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                      "-ss", str(A / FPS), "-i", AUD, "-map", "0:v", "-map", "1:a",
                      "-vf", "fps=60", "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-maxrate", "20M", "-bufsize", "40M",
                      "-profile:v", "high", "-level", "4.2", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709",
                      "-colorspace", "bt709", "-tag:v", "avc1", "-r", "60",
                      "-c:a", "aac", "-b:a", "192k", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-shortest", "-movflags", "+faststart", OUT],
                     stdin=subprocess.PIPE)
last = None
for f in range(A, Z):
    path = os.path.join(FR, "f%05d.png" % f)
    if os.path.exists(path):
        last = path
    if last is None:
        raise SystemExit("missing first frame %d" % f)
    fg = Image.open(last).convert("RGBA").resize((W, H), Image.LANCZOS)
    im = BG.copy()
    im.alpha_composite(fg)
    caption(im, f / FPS)
    p.stdin.write(im.convert("RGB").tobytes())
p.stdin.close()
p.wait()
print("wrote", OUT)
