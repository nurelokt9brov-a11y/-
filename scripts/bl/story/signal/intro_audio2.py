"""Intro soundtrack: voice files 01-03 (02 through an old-radio filter), static, beep, whooshes, a dark sci-fi pad.
usage: python3 intro_audio.py <vo_dir> <out.wav>
"""
import sys, os, subprocess, wave
import numpy as np

SR = 48000
DUR = 50.7
VO = sys.argv[1]
OUT = sys.argv[2]
TMP = os.path.join(os.path.dirname(OUT), "aud_tmp")
os.makedirs(TMP, exist_ok=True)
N = int(SR * DUR)
rng = np.random.default_rng(7)
t = np.arange(N) / SR


def load(path, filt=None):
    out = os.path.join(TMP, os.path.basename(path) + ".raw")
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", path]
    if filt:
        cmd += ["-af", filt]
    cmd += ["-ac", "1", "-ar", str(SR), "-f", "f32le", out]
    subprocess.run(cmd, check=True)
    return np.fromfile(out, dtype=np.float32)


def place(buf, x, at, gain=1.0):
    i = int(at * SR)
    n = min(len(x), len(buf) - i)
    buf[i:i + n] += x[:n] * gain


def env(a, b, fade_in=0.05, fade_out=0.05):
    e = np.zeros(N)
    i0, i1 = int(a * SR), int(b * SR)
    e[i0:i1] = 1.0
    fi, fo = int(fade_in * SR), int(fade_out * SR)
    if fi:
        e[i0:i0 + fi] *= np.linspace(0, 1, fi)
    if fo:
        e[i1 - fo:i1] *= np.linspace(1, 0, fo)
    return e


def lowpass(x, fc):
    k = max(1, int(SR / fc / 2))
    return np.convolve(x, np.ones(k) / k, mode="same")


S = 4.7  # story shift: the cold open + title card come first
voice = np.zeros(N)
radio = load(os.path.join(VO, "02_radio.mp3"),
             "highpass=f=450,lowpass=f=2800,acompressor=threshold=0.1:ratio=6,volume=2.2,"
             "aecho=0.6:0.4:18:0.25,acrusher=bits=10:mix=0.25")
place(voice, radio, 0.15, 0.9)            # hook: the voice from beyond the wall
place(voice, load(os.path.join(VO, "01_narrator.mp3")), 1.0 + S)
place(voice, radio, 38.9 + S, 0.9)
place(voice, load(os.path.join(VO, "03_narrator.mp3")), 42.6 + S)

sfx = np.zeros(N)
noise = rng.standard_normal(N)
hiss = np.diff(np.concatenate([[0], noise])) * 0.5 + noise * 0.15
crk = (rng.random(N) < 0.0007) * rng.standard_normal(N) * 3
stat = hiss + crk
# static only where the story needs it, short and quiet
sfx += stat * env(0.0, 3.55, 0.05, 0.002) * 0.025          # thin crackle under the hook voice
sfx += stat * env(33.2 + S, 35.4 + S, 0.5, 0.4) * 0.04     # "at first, it sounded like static"
sfx += stat * env(38.7 + S, 42.2 + S, 0.2, 0.002) * 0.018  # faint bed under the voice, cut dead
for b in (29.4 + S, 29.6 + S):
    sfx += np.sin(2 * np.pi * 1760 * t) * env(b, b + 0.09, 0.005, 0.02) * 0.12
for c in (5.7, 15.6 + S, 24.7 + S, 28.2 + S, 11.9, 20.25 - 0.0):
    e = env(c - 0.45, c + 0.15, 0.4, 0.15)
    sfx += lowpass(rng.standard_normal(N) * e, 900) * 6 * 0.22


def impact(at, gain):
    return env(at, at + 2.4, 0.003, 2.0) * np.sin(2 * np.pi * (48 - 14 * np.clip(t - at, 0, 1)) * t) * \
        np.exp(-np.clip(t - at, 0, None) * 1.4) * gain


sfx += impact(3.7, 0.7)          # hard cut to the title
sfx += impact(42.2 + S, 0.55)    # the signal stops

music = np.zeros(N)
lfo = 0.5 + 0.5 * np.sin(2 * np.pi * t / 9.0)
for f, a in ((36.71, 0.35), (73.42, 0.22), (110.0, 0.08)):
    music += a * (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t + 1))
for f in (146.83, 174.61, 220.0, 293.66):
    for d in (-0.6, 0.6):
        music += 0.05 * np.sin(2 * np.pi * (f + d) * t) * (0.4 + 0.6 * lfo)
music += np.sin(2 * np.pi * 880 * t) * 0.012 * (0.5 + 0.5 * np.sin(2 * np.pi * t / 3.1))
m_env = (0.5 * env(0.0, 3.7, 0.3, 0.01) + env(3.7, 42.2 + S, 1.2, 0.01)) + env(43.8 + S, DUR, 1.5, 1.0) * 0.6
m_env *= 1 - 0.35 * env(1.0 + S, 38.6 + S, 0.4, 0.4)
m_env *= 1 + 0.5 * env(28.2 + S, 38.9 + S, 3.0, 0.3)
music *= m_env * 0.32
music[-int(SR * 1.0):] *= np.linspace(1, 0, int(SR * 1.0))

mix = voice + sfx + music
mix = np.tanh(mix * 0.9) / 0.9
raw = os.path.join(TMP, "mix.raw")
mix.astype(np.float32).tofile(raw)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", raw,
                "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", str(SR), "-ac", "2", OUT], check=True)
print("wrote", OUT)
