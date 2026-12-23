"""Assemble the TopVerse "car smoke -> ink" Short in one language from the master renders.

Each shot was rendered at max(EN, RU) length; this version takes the LAST n frames of every
shot (cut into the action), burns 1-3 word captions and lays the two voice parts.

Usage: python3 -I scripts/tv_ink_assemble.py <film_dir> <en|ru> <out.mp4>
"""
import glob
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

FILM, LANG, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VO = os.path.join(REPO, "public", "tv_ink")
FPS = 30
LEN = {
    "en": {1: 62, 2: 96, 3: 78, 4: 162, 5: 82, 6: 80, 7: 116, 8: 100, 9: 128, 10: 72},
    "ru": {1: 77, 2: 104, 3: 101, 4: 161, 5: 114, 6: 89, 7: 130, 8: 122, 9: 142, 10: 103},
}[LANG]
OFF2 = sum(LEN[k] for k in (1, 2, 3, 4)) / FPS  # part 2 starts with shot 5
FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 70)


def words(path, off):
    out = []
    for ln in open(path, encoding="utf-8"):
        if ln.startswith("#"):
            continue
        for k, t in enumerate(ln.split()):
            w, s = t.rsplit("@", 1)
            out.append((w, float(s) + off, k == 0))  # True: first word of a phrase
    return out


W = words(os.path.join(VO, "voice_%s_1.words.txt" % LANG), 0) + words(os.path.join(VO, "voice_%s_2.words.txt" % LANG), OFF2)
chunks, i = [], 0
while i < len(W):
    j = i + 1
    while j < len(W) and j - i < 3 and not W[j][2] and W[j][1] - W[j - 1][1] < 0.75 \
            and FONT.getlength(" ".join(w[0] for w in W[i:j + 1])) < 910:  # stay clear of the frame edges
        j += 1
    end = W[j][1] if j < len(W) else W[-1][1] + 0.8
    chunks.append((W[i][1], end, " ".join(w[0] for w in W[i:j])))
    i = j

# master frame list for this language
seq, cap_y = [], []
for k in range(1, 11):
    files = sorted(glob.glob(os.path.join(FILM, "shot%d" % k, "f*.png")))
    assert len(files) >= LEN[k], "shot %d: %d frames, need %d" % (k, len(files), LEN[k])
    seq += files[-LEN[k]:]
    cap_y += [{8: 0.50}.get(k, 0.62)] * LEN[k]  # shot 8: above the markers, not over them

tmp = os.path.join(FILM, "final_" + LANG)
os.makedirs(tmp, exist_ok=True)
for n, src in enumerate(seq):
    im = Image.open(src).convert("RGB")
    t = n / FPS
    txt = next((c[2] for c in chunks if c[0] <= t < c[1]), None)
    if txt:
        d = ImageDraw.Draw(im)
        d.text((im.width // 2, int(im.height * cap_y[n])), txt, font=FONT, fill="white", anchor="mm",
               stroke_width=6, stroke_fill=(20, 20, 20))
    im.save(os.path.join(tmp, "c%04d.png" % n), compress_level=1)
ms = int(OFF2 * 1000)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(tmp, "c%04d.png"),
                "-i", os.path.join(VO, "voice_%s_1.mp3" % LANG), "-i", os.path.join(VO, "voice_%s_2.mp3" % LANG),
                "-filter_complex", "[2:a]adelay=%d|%d[b];[1:a][b]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]" % (ms, ms),
                "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
                "-c:a", "aac", "-b:a", "192k", OUT], check=True)
print("done", OUT, len(seq), "frames")
