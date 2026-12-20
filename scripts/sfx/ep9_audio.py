# Ep7 drawn short: quiet music bed that changes with the story (remark 43: theirs = soft bed, no drums, low beat),
# plus whoosh / punch / pop cut sounds. Writes public/ep9/{bed,sfx_whoosh,sfx_punch,sfx_pop}.wav
import json, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
SR = 44100
W = json.load(open("public/ep9/words.json")); words = W["words"]; DUR = W["dur"] + 0.8
ws = lambda i: words[i]["s"]
def note(f, d, kind="pluck", a=0.3):
    n = int(d * SR); t = np.arange(n) / SR
    if kind == "pluck": env = np.exp(-t * 7); s = np.sin(2*np.pi*f*t) + 0.4*np.sin(4*np.pi*f*t) + 0.15*np.sin(6*np.pi*f*t)
    elif kind == "marimba": env = np.exp(-t * 10); s = np.sin(2*np.pi*f*t) + 0.25*np.sin(2*np.pi*f*4*t)
    elif kind == "pad": env = np.minimum(1, t/0.3) * np.minimum(1, (d - t)/0.3); s = sum(np.sin(2*np.pi*f*k*t + k) / k for k in range(1, 6))
    elif kind == "bow": env = np.minimum(1, t/0.04) * np.exp(-t*3); s = sum(np.sin(2*np.pi*f*k*t) / k for k in range(1, 8))
    elif kind == "bell": env = np.exp(-t * 3); s = np.sin(2*np.pi*f*t) + 0.5*np.sin(2*np.pi*f*2.76*t) + 0.25*np.sin(2*np.pi*f*5.4*t)
    return a * env * s
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
out = np.zeros(int(DUR * SR) + SR)
def put(x, at):
    i = int(at * SR); out[i:i+len(x)] += x[:max(0, len(out)-i)]
secs = [(0, ws(39), "sneaky"), (ws(39), ws(76), "light"), (ws(76), ws(89), "light"), (ws(89), ws(120), "tension"), (ws(120), DUR, "end")]
for a, b, kind in secs:
    t = a
    if kind == "sneaky":  # pizzicato walk in A minor, 0.42 s steps, soft pad
        seq = [57, 60, 64, 62, 60, 59, 57, 52]; i = 0
        while t < b:
            put(note(hz(seq[i % 8] - 12), 0.4, "pluck", 0.32), t)
            if i % 2 == 0: put(note(hz(seq[(i+2) % 8]), 0.3, "pluck", 0.12), t + 0.21)
            t += 0.42; i += 1
        put(note(hz(45), b - a, "pad", 0.05), a)
    if kind == "tension":  # low drone + bowed tremolo + soft tick
        put(note(hz(38), b - a, "pad", 0.09), a); i = 0
        while t < b:
            put(note(hz([69, 70][(i // 8) % 2]), 0.12, "bow", 0.05), t)
            if i % 4 == 0: put(note(3000, 0.03, "marimba", 0.05), t)
            t += 0.125; i += 1
    if kind == "light":  # bouncy marimba arpeggio, major
        seq = [72, 76, 79, 76, 74, 77, 81, 77]; i = 0
        while t < b:
            put(note(hz(seq[i % 8]), 0.3, "marimba", 0.16), t)
            if i % 4 == 0: put(note(hz(48 + [0, 5, 7, 5][(i // 4) % 4]), 0.6, "pluck", 0.22), t)
            t += 0.18; i += 1
    if kind == "chase":  # fast low ostinato, minor
        seq = [45, 45, 48, 45, 50, 45, 48, 47]; i = 0
        while t < b: put(note(hz(seq[i % 8]), 0.14, "bow", 0.16), t); t += 0.115; i += 1
        put(note(hz(33), b - a, "pad", 0.07), a)
    if kind == "end":  # sparkle + final chord
        for k, m in enumerate([72, 76, 79, 84]): put(note(hz(m), 1.5, "bell", 0.12), a + k * 0.12)
        for m in [48, 55, 60, 64]: put(note(hz(m), max(0.5, b - a), "pad", 0.05), a)
# smooth section joins
out = sosfilt(butter(2, 7000, "low", fs=SR, output="sos"), out)
# sidechain duck under the voice
sr, v = wavfile.read("public/ep9/voice.wav"); v = v.astype(np.float32); v = v.mean(1) if v.ndim > 1 else v; v /= 32768 if np.abs(v).max() > 2 else 1
if sr != SR: v = np.interp(np.arange(int(len(v) * SR / sr)) / SR, np.arange(len(v)) / sr, v)
hop = 1024; n = len(v) // hop; env = np.sqrt((v[:n*hop].reshape(n, hop) ** 2).mean(1)); env = np.repeat(env / (env.max() + 1e-9), hop)
env = np.convolve(env, np.ones(4410) / 4410, "same"); duck = 1 - 0.45 * np.clip(env * 3, 0, 1)
out[:len(duck)] *= duck
vr = np.sqrt((v ** 2).mean()); br = np.sqrt((out[:len(v)] ** 2).mean()) + 1e-9
out *= (vr * 10 ** (-14 / 20)) / br   # bed 14 dB under the voice (theirs ~10-14 dB)
wavfile.write("public/ep9/bed.wav", SR, (np.clip(out, -1, 1) * 32767).astype(np.int16))
# cut sounds
def save(name, x): wavfile.write(f"public/ep9/{name}.wav", SR, (np.clip(x / (np.abs(x).max() + 1e-9) * 0.8, -1, 1) * 32767).astype(np.int16))
t = np.arange(int(0.35 * SR)) / SR; nz = np.random.default_rng(1).standard_normal(len(t))
wh = np.zeros_like(nz)
for i in range(0, len(t), 512):
    fc = 400 + 3500 * np.sin(np.pi * min(1, i / len(t))); seg = nz[i:i+512]
    wh[i:i+512] = sosfilt(butter(2, [fc * 0.7, fc * 1.3], "band", fs=SR, output="sos"), seg)
save("sfx_whoosh", wh * np.sin(np.pi * t / t[-1]) ** 2)
t2 = np.arange(int(0.25 * SR)) / SR; save("sfx_punch", np.sin(2 * np.pi * (120 * t2 - 200 * t2 ** 2)) * np.exp(-t2 * 18) + 0.3 * nz[:len(t2)] * np.exp(-t2 * 60))
t3 = np.arange(int(0.12 * SR)) / SR; save("sfx_pop", np.sin(2 * np.pi * (900 - 2500 * t3) * t3) * np.exp(-t3 * 35))
print("audio ok", round(len(out) / SR, 1))

# rain ambience (filtered noise with random drips) for the rainy-night opening
rng = np.random.default_rng(7); n = int(SR * 16)
x = rng.standard_normal(n).astype(np.float32)
from scipy.signal import butter, lfilter
b, a = butter(2, [800 / (SR / 2), 7000 / (SR / 2)], "band"); x = lfilter(b, a, x)
for _ in range(400):
    p = rng.integers(0, n - 2000); x[p:p + 600] += rng.standard_normal(600) * np.exp(-np.arange(600) / 80) * 2
x *= np.minimum(1, np.minimum(np.arange(n), n - np.arange(n)) / (SR * 0.8))
save("rain", x)
