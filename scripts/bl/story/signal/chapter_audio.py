"""Soundtrack of one chapter from its meta.json: voice files, filters (recording / radio), ambience, sfx on cuts, a synth score
that follows the chapter's mood, ducking under the voice, loudnorm -14 LUFS.
usage: python3 chapter_audio.py <chapter> <vo_dir> <out.wav>
"""
import sys, os, json, subprocess
import numpy as np

SR = 48000
ch, VO, OUT = sys.argv[1:4]
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
meta = json.load(open(os.path.join(ROOT, "out", "signal", ch, "meta.json")))
DUR = meta["dur"]
N = int(SR * DUR)
t = np.arange(N) / SR
import zlib
rng = np.random.default_rng(zlib.crc32(ch.encode()) % 1000)
TMP = os.path.join(os.path.dirname(OUT), "aud_tmp")
os.makedirs(TMP, exist_ok=True)

FILTERS = {
    "radio": "highpass=f=450,lowpass=f=2800,acompressor=threshold=0.1:ratio=6,volume=2.2,aecho=0.6:0.4:18:0.25,acrusher=bits=10:mix=0.25",
    "record": "highpass=f=300,lowpass=f=3600,acompressor=threshold=0.1:ratio=5,volume=1.8,acrusher=bits=11:mix=0.2",
    "holo": "highpass=f=140,lowpass=f=6500,aecho=0.7:0.5:35:0.22,volume=1.1",
    "pa": "highpass=f=180,lowpass=f=5000,aecho=0.8:0.6:120|260:0.3|0.18,volume=1.2",
}


def load(path, filt=None):
    out = os.path.join(TMP, ch + "_" + os.path.basename(path) + (filt or "") [:6] + ".raw")
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", path]
    if filt:
        cmd += ["-af", FILTERS[filt]]
    cmd += ["-ac", "1", "-ar", str(SR), "-f", "f32le", out]
    subprocess.run(cmd, check=True)
    return np.fromfile(out, dtype=np.float32).astype(np.float64)


def place(buf, x, at, gain=1.0):
    i = int(at * SR)
    if i >= len(buf):
        return
    n = min(len(x), len(buf) - i)
    buf[i:i + n] += x[:n] * gain


def env(a, b, fi=0.05, fo=0.05):
    e = np.zeros(N)
    i0, i1 = max(0, int(a * SR)), min(N, int(b * SR))
    if i1 <= i0:
        return e
    e[i0:i1] = 1.0
    k = min(int(fi * SR), i1 - i0)
    if k:
        e[i0:i0 + k] *= np.linspace(0, 1, k)
    k = min(int(fo * SR), i1 - i0)
    if k:
        e[i1 - k:i1] *= np.linspace(1, 0, k)
    return e


def lowpass(x, fc):
    k = max(1, int(SR / fc / 2))
    return np.convolve(x, np.ones(k) / k, mode="same")


# ---------------------------------------------------------------- voice
voice = np.zeros(N)
vmask = np.zeros(N)
filt_for = {"07_scientist": "record", "15_scientist": "holo", "17_scientist": "holo", "22_scientist": "pa", "25_mother": "radio"}
for name, at in meta["clips"]:
    x = load(os.path.join(VO, name + ".mp3"), filt_for.get(name))
    place(voice, x, at, 0.95 if name in filt_for else 1.0)
    vmask += env(at, at + len(x) / SR, 0.15, 0.3)
vmask = np.clip(vmask, 0, 1)

# ---------------------------------------------------------------- ambience by set
cuts = meta["cuts"] + [DUR]
sets = meta["sets"]
amb = np.zeros(N)
noise = rng.standard_normal(N)
brown = np.cumsum(noise)
brown = brown - lowpass(brown, 2.0)
brown /= np.max(np.abs(brown)) + 1e-9
hum = 0.5 * np.sin(2 * np.pi * 60 * t) + 0.25 * np.sin(2 * np.pi * 120 * t)
wind = lowpass(noise, 500) * (0.6 + 0.4 * np.sin(2 * np.pi * t / 7.0))
crowdn = lowpass(noise, 900) * (0.7 + 0.3 * np.sin(2 * np.pi * t * 0.6))
for i, s in enumerate(sets):
    a, b = cuts[i], cuts[i + 1]
    e = env(a, b, 0.08, 0.08)
    if s == "station":
        amb += e * (hum * 0.012 + brown * 0.05)
    elif s == "lab":
        amb += e * (hum * 0.02 + brown * 0.08)
    elif s == "tunnel":
        amb += e * (brown * 0.12 + lowpass(noise, 200) * 0.05)
    elif s == "green":
        amb += e * wind * 0.05
        # birdsong: short chirps
        for k in range(int((b - a) * 1.5)):
            c0 = a + rng.uniform(0, b - a)
            f0 = rng.uniform(2800, 4200)
            ee = env(c0, c0 + 0.12, 0.01, 0.05)
            amb += np.sin(2 * np.pi * (f0 + 1500 * np.sin(2 * np.pi * 18 * (t - c0))) * t) * ee * 0.02 * (ch != "ch6")
    elif s == "city":
        amb += e * (crowdn * 0.06 + brown * 0.03)

# ---------------------------------------------------------------- sfx
sfx = np.zeros(N)
for i in range(1, len(sets)):
    c = cuts[i]
    if sets[i] != sets[i - 1] and sets[i] != "black":
        e = env(c - 0.45, c + 0.15, 0.4, 0.15)
        sfx += lowpass(rng.standard_normal(N) * e, 900) * 6 * 0.2


def beep(at, f=1760, d=0.08, g=0.08):
    global sfx
    sfx += np.sin(2 * np.pi * f * t) * env(at, at + d, 0.005, 0.02) * g


def impact(at, g=0.5):
    global sfx
    sfx += env(at, at + 2.4, 0.003, 2.0) * np.sin(2 * np.pi * (48 - 14 * np.clip(t - at, 0, 1)) * t) * np.exp(-np.clip(t - at, 0, None) * 1.4) * g


def rumble(a, b, g=0.25):
    global sfx
    sfx += lowpass(rng.standard_normal(N), 120) * env(a, b, 0.6, 0.8) * g * 3


def typing(a, b):
    global sfx
    k = a
    while k < b:
        sfx += lowpass(rng.standard_normal(N), 4000) * env(k, k + 0.025, 0.001, 0.02) * 0.08
        k += rng.uniform(0.08, 0.2)


SFX = {
    "ch1": lambda: (typing(42.9, 48.0), [beep(x) for x in (51.6, 54.1, 55.3)], beep(56.7, 880, 0.3), impact(61.4, 0.45)),
    "ch2": lambda: (typing(0.1, 1.8), beep(1.95, 1320), [beep(x, 990) for x in (6.3,)], beep(8.95, 660, 0.2),
                    impact(31.4, 0.4), [beep(40.5 + 0.2 * i, 1400, 0.04, 0.05) for i in range(10)]),
    "ch3": lambda: (rumble(11.4, 14.0, 0.35), impact(14.2, 0.35)),
    "ch4": lambda: (rumble(5.9, 8.0, 0.15), beep(18.6, 1046, 0.12), beep(18.9, 1318, 0.12), [beep(53.2 + i * 0.5, 740, 0.25, 0.07) for i in range(8)],
                    impact(57.7, 0.4)),
    "ch5": lambda: (impact(15.3, 0.25), impact(36.6, 0.3), beep(48.0, 880, 0.2)),
    "ch6": lambda: (beep(17.5, 1500, 0.15), impact(17.5, 0.5), [beep(33.0 + 0.6 * i, 620, 0.3, 0.09) for i in range(14)]),
    "final": lambda: (impact(6.0, 0.5), rumble(50.3, 53.5, 0.5), impact(66.6, 0.55)),
}
SFX.get(ch, lambda: None)()
# radio static where a radio/device speaks
if ch == "final":
    sfx += lowpass(rng.standard_normal(N), 5000) * env(53.0, 66.6, 0.3, 0.002) * 0.012
if ch == "ch6":
    puls = (np.sin(2 * np.pi * 2.0 * t) > 0.6).astype(float)
    sfx += np.sin(2 * np.pi * 220 * t) * lowpass(puls, 30) * env(18.8, 28.0, 0.5, 1.0) * 0.05

# ---------------------------------------------------------------- score
MOOD = {  # root Hz, chord (semitones), brightness, pulse bpm (0 = none), level
    "ch1": (73.42, (0, 3, 7, 10), 0.5, 0, 0.9),
    "ch2": (69.30, (0, 3, 6, 10), 0.4, 72, 1.0),
    "ch3": (73.42, (0, 4, 7, 11, 14), 0.9, 0, 1.0),
    "ch4": (65.41, (0, 3, 6, 9), 0.35, 60, 0.9),
    "ch5": (73.42, (0, 3, 7, 10, 15), 0.6, 0, 0.95),
    "ch6": (77.78, (0, 4, 7, 9, 14), 0.8, 96, 1.1),
    "final": (73.42, (0, 4, 7, 11, 14), 0.9, 0, 1.1),
}
root, chord, bright, bpm, lvl = MOOD[ch]
music = np.zeros(N)
lfo = 0.5 + 0.5 * np.sin(2 * np.pi * t / 8.0)
music += 0.3 * (np.sin(2 * np.pi * root / 2 * t) + 0.3 * np.sin(2 * np.pi * root * t + 1))
for st in chord:
    f = root * 2 * 2 ** (st / 12)
    for d in (-0.5, 0.5):
        music += 0.06 * np.sin(2 * np.pi * (f + d) * t) * (0.4 + 0.6 * lfo)
# slow arpeggio (bright moods)
step = 0.36
k = 0
while k * step < DUR:
    st = chord[k % len(chord)] + 12 * ((k // len(chord)) % 2)
    f = root * 4 * 2 ** (st / 12)
    a = k * step
    e = env(a, a + 1.2, 0.01, 1.1) * np.exp(-np.clip(t - a, 0, None) * 2.5)
    music += np.sin(2 * np.pi * f * t) * e * 0.035 * bright
    k += 1
if bpm:
    period = 60.0 / bpm
    k = 0
    while k * period < DUR:
        a = k * period
        music += np.sin(2 * np.pi * (55 - 20 * np.clip(t - a, 0, 0.3)) * t) * env(a, a + 0.35, 0.003, 0.3) * np.exp(-np.clip(t - a, 0, None) * 9) * 0.35
        k += 1
m_env = np.clip(t / 2.0, 0, 1) * np.clip((DUR - t) / 1.5, 0, 1)
m_env *= 1 - 0.45 * vmask
if ch == "final":
    m_env *= 1 + 0.6 * env(36.0, 50.3, 3.0, 2.0) + 0.4 * env(69.0, 80.0, 2.0, 1.0)
    m_env *= 1 - 0.85 * env(66.4, 68.2, 0.05, 0.6)  # the signal ends: silence, then the structure
if ch == "ch6":
    m_env *= 1 + 0.6 * env(17.0, 30.0, 1.0, 2.0)
music *= m_env * 0.3 * lvl

mix = voice + amb + sfx + music
mix = np.tanh(mix * 0.9) / 0.9
raw = os.path.join(TMP, ch + "_mix.raw")
mix.astype(np.float32).tofile(raw)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", raw,
                "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", str(SR), "-ac", "2", OUT], check=True)
print("wrote", OUT)
