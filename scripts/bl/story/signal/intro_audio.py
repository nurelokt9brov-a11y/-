"""Intro soundtrack: voice files 01-03 (02 through an old-radio filter), static, beep, whooshes, a dark sci-fi pad.
usage: python3 intro_audio.py <vo_dir> <out.wav>
"""
import sys, os, subprocess, wave
import numpy as np

SR = 48000
DUR = 46.0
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


voice = np.zeros(N)
place(voice, load(os.path.join(VO, "01_narrator.mp3")), 1.0)
radio = load(os.path.join(VO, "02_radio.mp3"),
             "highpass=f=450,lowpass=f=2800,acompressor=threshold=0.1:ratio=6,volume=2.2,"
             "aecho=0.6:0.4:18:0.25,acrusher=bits=10:mix=0.25")
place(voice, radio, 38.9, 0.9)
place(voice, load(os.path.join(VO, "03_narrator.mp3")), 42.6)

sfx = np.zeros(N)
# radio static: band-limited noise with crackles, rising from 30.9 s, ducked under the voice, cut dead at 42.2 s
noise = rng.standard_normal(N)
hiss = np.diff(np.concatenate([[0], noise])) * 0.5 + noise * 0.15
crk = (rng.random(N) < 0.0009) * rng.standard_normal(N) * 3
stat = (hiss + crk)
e = env(30.9, 42.2, 1.2, 0.002)
rise = np.clip((t - 30.9) / 2.5, 0, 1)
duck = 1 - 0.6 * env(38.9, 42.2, 0.1, 0.1)
sfx += stat * e * rise * duck * 0.07
# the clock flips to 02:17: two short beeps
for b in (29.4, 29.6):
    seg = env(b, b + 0.09, 0.005, 0.02)
    sfx += np.sin(2 * np.pi * 1760 * t) * seg * 0.12
# whooshes on the big cuts
for c in (7.2, 15.6, 24.7, 28.2):
    e = env(c - 0.45, c + 0.15, 0.4, 0.15)
    sweep = lowpass(rng.standard_normal(N) * e, 900) * 6
    sfx += sweep * 0.25
# low impact when the signal stops
imp = env(42.2, 44.6, 0.003, 2.0) * np.sin(2 * np.pi * (48 - 14 * np.clip(t - 42.2, 0, 1)) * t) * np.exp(-np.clip(t - 42.2, 0, None) * 1.4)
sfx += imp * 0.55

# dark sci-fi pad: D minor drone + slow swelling chord, cut to silence when the signal stops, tail after
music = np.zeros(N)
lfo = 0.5 + 0.5 * np.sin(2 * np.pi * t / 9.0)
for f, a in ((36.71, 0.35), (73.42, 0.22), (110.0, 0.08)):
    music += a * (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t + 1))
for f in (146.83, 174.61, 220.0, 293.66):  # D3 F3 A3 D4, detuned pairs
    for d in (-0.6, 0.6):
        music += 0.05 * np.sin(2 * np.pi * (f + d) * t) * (0.4 + 0.6 * lfo)
shimmer = np.sin(2 * np.pi * 880 * t) * 0.012 * (0.5 + 0.5 * np.sin(2 * np.pi * t / 3.1))
music += shimmer
m_env = np.clip(t / 3.0, 0, 1) * (1 - env(42.2, 43.8, 0.01, 0.01)) + env(43.8, DUR, 1.5, 1.0) * 0.6
m_env *= 1 - 0.35 * env(1.0, 38.6, 0.4, 0.4)  # sit under the narrator
m_env *= 1 + 0.5 * env(28.2, 38.9, 3.0, 0.3)  # tension builds at the station
music *= m_env * 0.32
music[-int(SR * 1.0):] *= np.linspace(1, 0, int(SR * 1.0))

mix = voice + sfx + music
mix = np.tanh(mix * 0.9) / 0.9
raw = os.path.join(TMP, "mix.raw")
mix.astype(np.float32).tofile(raw)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", raw,
                "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", str(SR), "-ac", "2", OUT], check=True)
print("wrote", OUT)
