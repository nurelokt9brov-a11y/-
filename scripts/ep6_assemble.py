"""Join all ep6 shot frames, add word captions and the EN voice -> mp4 (720x1280, 30 fps).

Usage: python3 -I scripts/ep6_assemble.py <film_dir> <out.mp4>
"""
import glob
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

FILM, OUT = sys.argv[1], sys.argv[2]
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPS, OFF2 = 30, 470 / 30.0
FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 46)


def words(path, off):
    out = []
    for ln in open(path):
        if ln.startswith("#"):
            continue
        for t in ln.split():
            w, s = t.rsplit("@", 1)
            out.append((w, float(s) + off))
    return out


W = words(os.path.join(REPO, "public/ep6/voice_en_1.words.txt"), 0) + words(os.path.join(REPO, "public/ep6/voice_en_2.words.txt"), OFF2)
chunks = []  # (start, end, text): 1-3 words, break after punctuation-like pauses
i = 0
while i < len(W):
    j = i + 1
    while j < len(W) and j - i < 3 and W[j][1] - W[j - 1][1] < 0.45:
        j += 1
    end = W[j][1] if j < len(W) else W[-1][1] + 0.8
    chunks.append((W[i][1], end, " ".join(w for w, _ in W[i:j])))
    i = j

frames = {}
for f in glob.glob(os.path.join(FILM, "shot*", "f*.png")):
    frames[int(os.path.basename(f)[1:5])] = f
tmp = os.path.join(FILM, "final")
os.makedirs(tmp, exist_ok=True)
last = max(frames)
prev = None
for n in range(0, last + 1):
    src = frames.get(n, prev)
    prev = src
    im = Image.open(src).convert("RGB")
    t = n / FPS
    txt = next((c[2] for c in chunks if c[0] <= t < c[1]), None)
    if txt:
        d = ImageDraw.Draw(im)
        d.text((im.width // 2, int(im.height * 0.62)), txt, font=FONT, fill="white", anchor="mm",
               stroke_width=4, stroke_fill=(20, 20, 20))
    im.save(os.path.join(tmp, "c%04d.png" % n))
v1 = os.path.join(REPO, "public/ep6/voice_en_1.mp3")
v2 = os.path.join(REPO, "public/ep6/voice_en_2.mp3")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(tmp, "c%04d.png"),
                "-i", v1, "-i", v2, "-filter_complex",
                "[2:a]adelay=%d|%d[b];[1:a][b]amix=inputs=2:normalize=0[a]" % (OFF2 * 1000, OFF2 * 1000),
                "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
                "-c:a", "aac", "-b:a", "192k", "-shortest", OUT], check=True)
print("done", OUT)
