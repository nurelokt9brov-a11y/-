"""Assemble the TopVerse "medal from old phones" Short from the master renders.

Burns 1-4 word captions and lays the two voice parts.

Usage: python3 -I scripts/tv_medal_assemble.py <film_dir> <en|ru> <out.mp4>
"""
import glob
import os
import subprocess
import sys

from concurrent.futures import ProcessPoolExecutor

from PIL import Image, ImageDraw, ImageFont

FILM, LANG, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VO = os.path.join(REPO, "public", "tv_medal")
FPS = 30
LEN = {1: 47, 2: 48, 3: 86, 4: 82, 5: 69, 6: 106, 7: 45, 8: 68, 9: 109, 10: 113, 11: 103, 12: 106}
TEMPO = {"en": (1.0, 1.0), "ru": (1.04, 1.05)}[LANG]  # RU voice sped up a little to fit the same frames
OFF2 = sum(LEN[k] for k in range(1, 7)) / FPS  # part 2 starts with shot 7
FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 70)


def words(path, off, tempo):
    out = []
    for ln in open(path, encoding="utf-8"):
        if ln.startswith("#"):
            continue
        for k, t in enumerate(ln.split()):
            w, s = t.rsplit("@", 1)
            out.append((w, float(s) / tempo + off, k == 0))  # True: first word of a phrase
    return out


W = words(os.path.join(VO, "voice_%s_1.words.txt" % LANG), 0, TEMPO[0]) + words(os.path.join(VO, "voice_%s_2.words.txt" % LANG), OFF2, TEMPO[1])
chunks, i = [], 0
while i < len(W):
    j = i + 1
    while j < len(W) and j - i < 4 and not W[j][2] and W[j][1] - W[j - 1][1] < 1.1 \
            and FONT.getlength(" ".join(w[0] for w in W[i:j + 1])) < 910:  # stay clear of the frame edges
        j += 1
    end = W[j][1] if j < len(W) else W[-1][1] + 0.8
    chunks.append((W[i][1], end, " ".join(w[0] for w in W[i:j])))
    i = j

print(" | ".join(c[2] for c in chunks))

# master frame list for this language
seq, cap_y = [], []
for k in range(1, 13):
    files = sorted(glob.glob(os.path.join(FILM, "shot%d" % k, "f*.png")))
    assert len(files) >= LEN[k], "shot %d: %d frames, need %d" % (k, len(files), LEN[k])
    seq += files[-LEN[k]:]
    cap_y += [0.62] * LEN[k]

tmp = os.path.join(FILM, "final_" + LANG)
os.makedirs(tmp, exist_ok=True)


def burn(n):
    src = seq[n]
    im = Image.open(src).convert("RGB")
    t = n / FPS
    txt = next((c[2] for c in chunks if c[0] <= t < c[1]), None)
    if txt:
        d = ImageDraw.Draw(im)
        d.text((im.width // 2, int(im.height * cap_y[n])), txt, font=FONT, fill="white", anchor="mm",
               stroke_width=6, stroke_fill=(20, 20, 20))
    im.save(os.path.join(tmp, "c%04d.png" % n), compress_level=1)


with ProcessPoolExecutor() as ex:
    list(ex.map(burn, range(len(seq)), chunksize=16))
ms = int(OFF2 * 1000)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(tmp, "c%04d.png"),
                "-i", os.path.join(VO, "voice_%s_1.mp3" % LANG), "-i", os.path.join(VO, "voice_%s_2.mp3" % LANG),
                "-filter_complex", "[2:a]atempo=%s,adelay=%d|%d[b];[1:a]atempo=%s[a0];[a0][b]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]" % (TEMPO[1], ms, ms, TEMPO[0]),
                "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
                "-c:a", "aac", "-b:a", "192k", OUT], check=True)
print("done", OUT, len(seq), "frames")
