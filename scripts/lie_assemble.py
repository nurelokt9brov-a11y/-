"""Upscale 30 fps frames to 1080x1920, burn word captions, encode 60 fps iPhone-friendly mp4.
usage: lie_assemble.py <frames_dir> <words.json> <mix.wav> <out.mp4> [first] [last]"""
import sys, json, subprocess, os
from PIL import Image, ImageDraw, ImageFont

FR, WJ, AUD, OUT = sys.argv[1:5]
A = int(sys.argv[5]) if len(sys.argv) > 5 else 0
Z = int(sys.argv[6]) if len(sys.argv) > 6 else 1416
FPS = 30
W, H = 1080, 1920
font = ImageFont.truetype("/usr/share/fonts/opentype/inter/InterDisplay-Black.otf", 118)
HOT = {"shorter", "pop", "centimeter", "cat", "zero", "friends", "liked", "tall", "lie", "yes", "amazing", "ugly", "bad", "completely"}

words = json.load(open(WJ))
# group into chunks of <= 2 words, breaking at punctuation
chunks, cur = [], []
for w in words:
    cur.append(w)
    txt = w[2]
    if len(cur) >= 2 or txt[-1:] in ".,?!…" or (len(cur) == 1 and len(txt) > 9):
        chunks.append(cur)
        cur = []
if cur:
    chunks.append(cur)
CH = []
for i, c in enumerate(chunks):
    a = c[0][0]
    b = chunks[i + 1][0][0] if i + 1 < len(chunks) else c[-1][1] + 0.4
    b = min(b, c[-1][1] + 0.6)
    CH.append((a, b, [x[2].strip(".,?!…\"") for x in c]))


def caption(im, t):
    for a, b, ws in CH:
        if a <= t < b:
            d = ImageDraw.Draw(im)
            text = " ".join(ws).upper() if False else " ".join(ws).lower()
            pop = min(1.0, (t - a) / 0.08)
            f = font if pop >= 1 else ImageFont.truetype(font.path, int(118 * (0.85 + 0.15 * pop)))
            tw = d.textlength(text, font=f)
            if tw > W - 120:
                f = ImageFont.truetype(font.path, int(f.size * (W - 120) / tw))
                tw = d.textlength(text, font=f)
            x = (W - tw) / 2
            y = 1330
            for wd in ws:
                piece = wd.lower() + " "
                col = (255, 220, 40) if wd.lower() in HOT else (255, 255, 255)
                d.text((x, y), piece, font=f, fill=col, stroke_width=14, stroke_fill=(10, 8, 12))
                x += d.textlength(piece, font=f)
            return


p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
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
    im = Image.open(last).convert("RGB").resize((W, H), Image.LANCZOS)
    caption(im, f / FPS)
    p.stdin.write(im.tobytes())
p.stdin.close()
p.wait()
print("wrote", OUT)
