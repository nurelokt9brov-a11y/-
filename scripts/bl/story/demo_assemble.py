"""Assemble the 60 fps demo: upscale frames to 1080x1920, type-on HUD (reference style), encode H.264.
usage: python3 demo_assemble.py <frames_dir> <out.mp4>
"""
import sys, os, subprocess
from PIL import Image, ImageDraw, ImageFont

FPS = 60
W, H = 1080, 1920
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"


def hud(img, t):
    """typewriter HUD like the reference: big line types on, small line under it, then both hold"""
    lines = []
    if 0.25 <= t < 2.1:
        lines = [("03:00:00", 86, 0.25), ("EVERYTHING STOPPED", 34, 0.75)]
    elif 7.95 <= t < 9.2:
        lines = [("03:00:07", 86, 7.95), ("SOMETHING MOVED", 34, 8.35)]
    if not lines:
        return img
    d = ImageDraw.Draw(img)
    y = 1430
    for text, size, t0 in lines:
        n = int((t - t0) * 26)  # 26 characters / second
        if n <= 0:
            y += size + 22
            continue
        f = ImageFont.truetype(MONO, size)
        shown = text[:n]
        cursor = "|" if n < len(text) and int(t * 8) % 2 == 0 else ""
        for dx, dy in ((3, 3),):
            d.text((70 + dx, y + dy), shown, font=f, fill=(0, 0, 0))
        d.text((70, y), shown + cursor, font=f, fill=(242, 244, 250))
        y += size + 22
    return img


def main():
    src, out = sys.argv[1], sys.argv[2]
    frames = sorted(f for f in os.listdir(src) if f.startswith("f_") and f.endswith(".png"))
    enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                            "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p",
                            "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for i, name in enumerate(frames):
        im = Image.open(os.path.join(src, name)).convert("RGB")
        if im.size != (W, H):
            im = im.resize((W, H), Image.LANCZOS)
        im = hud(im, int(name[2:6]) / FPS)
        enc.stdin.write(im.tobytes())
    enc.stdin.close()
    enc.wait()
    print("frames", len(frames))


if __name__ == "__main__":
    main()
