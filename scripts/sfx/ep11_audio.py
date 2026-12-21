# Ep11 «Number on your forehead»: quiet music bed that follows the story + soft sfx (boing stretch, tweet, cheer, whoosh, pop).
import json, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
SR = 44100
W = json.load(open("public/ep11/words.json")); words = W["words"]; DUR = W["dur"] + 1.2
ws = lambda i: words[i]["s"]
def note(f, d, kind="pluck", a=0.3):
    n = int(d * SR); t = np.arange(n) / SR
    if kind == "pluck": env = np.exp(-t * 7); s = np.sin(2*np.pi*f*t) + 0.4*np.sin(4*np.pi*f*t) + 0.15*np.sin(6*np.pi*f*t)
    elif kind == "marimba": env = np.exp(-t * 10); s = np.sin(2*np.pi*f*t) + 0.25*np.sin(2*np.pi*f*4*t)
    elif kind == "pad": env = np.minimum(1, t/0.4) * np.minimum(1, np.maximum(0, d - t)/0.4); s = sum(np.sin(2*np.pi*f*k*t + k) / k for k in range(1, 6))
    elif kind == "bell": env = np.exp(-t * 3); s = np.sin(2*np.pi*f*t) + 0.5*np.sin(2*np.pi*f*2.76*t) + 0.25*np.sin(2*np.pi*f*5.4*t)
    elif kind == "flute": env = np.minimum(1, t/0.06) * np.minimum(1, np.maximum(0, d - t)/0.1); s = np.sin(2*np.pi*f*t*(1 + 0.004*np.sin(2*np.pi*5*t))) + 0.1*np.sin(4*np.pi*f*t)
    return a * env * s
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
out = np.zeros(int(DUR * SR) + SR)
def put(x, at):
    i = int(at * SR); out[i:i+len(x)] += x[:max(0, len(out)-i)]
secs = [(0, 8.6, "quirky"), (8.6, ws(44), "air"), (ws(44), 23.0, "tense"), (23.0, 31.9, "sad"), (31.9, 35.8, "dusk"), (35.8, ws(108), "music_box"), (ws(108), ws(129), "warm"), (ws(129), DUR, "end")]
for a, b, kind in secs:
    t = a
    if kind == "air":
        put(note(hz(52), b - a, "pad", 0.05), a); i = 0
        while t < b: put(note(hz([76, 79, 83, 81][i % 4]), 1.2, "bell", 0.06), t); t += 0.6; i += 1
    if kind == "quirky":
        seq = [60, 64, 67, 64, 62, 65, 69, 65]; i = 0
        while t < b:
            put(note(hz(seq[i % 8] - 12), 0.35, "pluck", 0.24), t)
            if i % 2 == 1: put(note(hz(seq[(i + 3) % 8] + 12), 0.25, "marimba", 0.09), t)
            t += 0.3; i += 1
    if kind == "tense":  # low pulse + falling minor bells (number dropping)
        put(note(hz(45), b - a, "pad", 0.07), a); i = 0
        while t < b:
            put(note(hz(33), 0.3, "pluck", 0.22), t)
            if i % 2 == 0: put(note(hz([76, 75, 72, 71][(i // 2) % 4]), 0.9, "bell", 0.05), t)
            t += 0.45; i += 1
    if kind == "sad":
        put(note(hz(45), b - a, "pad", 0.06), a)
        for m in [76, 74, 72, 71, 69, 71, 72, 69, 67, 69, 71]:
            if t >= b: break
            put(note(hz(m), 0.8, "flute", 0.06), t); t += 0.85
    if kind == "dusk":
        for m in [48, 55, 60]: put(note(hz(m), b - a, "pad", 0.045), a)
        i = 0
        while t < b: put(note(hz([67, 64, 60, 62][i % 4]), 0.9, "pluck", 0.1), t); t += 0.5; i += 1
    if kind == "music_box":  # tender music box over a warm pad
        for m in [53, 60]: put(note(hz(m), b - a, "pad", 0.045), a)
        seq = [72, 76, 79, 77, 76, 74, 72, 74]; i = 0
        while t < b: put(note(hz(seq[i % 8] + 12), 0.9, "bell", 0.05), t); t += 0.4; i += 1
    if kind == "warm":
        put(note(hz(48), b - a, "pad", 0.06), a); put(note(hz(55), b - a, "pad", 0.04), a); i = 0
        while t < b: put(note(hz([60, 64, 67, 72, 67, 64][i % 6]), 0.6, "pluck", 0.12), t); t += 0.36; i += 1
    if kind == "end":
        for k, m in enumerate([72, 76, 79, 84]): put(note(hz(m), 1.6, "bell", 0.08), a + k * 0.14)
        for m in [48, 55, 60, 64]: put(note(hz(m), max(0.5, b - a), "pad", 0.05), a)
out = sosfilt(butter(2, 7000, "low", fs=SR, output="sos"), out)
sr, v = wavfile.read("public/ep11/voice.wav"); v = v.astype(np.float32); v = v.mean(1) if v.ndim > 1 else v; v /= 32768 if np.abs(v).max() > 2 else 1
if sr != SR: v = np.interp(np.arange(int(len(v) * SR / sr)) / SR, np.arange(len(v)) / sr, v)
hop = 1024; n = len(v) // hop; env = np.sqrt((v[:n*hop].reshape(n, hop) ** 2).mean(1)); env = np.repeat(env / (env.max() + 1e-9), hop)
env = np.convolve(env, np.ones(4410) / 4410, "same"); duck = 1 - 0.45 * np.clip(env * 3, 0, 1)
out[:len(duck)] *= duck
vr = np.sqrt((v ** 2).mean()); br = np.sqrt((out[:len(v)] ** 2).mean()) + 1e-9
out *= (vr * 10 ** (-14 / 20)) / br
wavfile.write("public/ep11/bed.wav", SR, (np.clip(out, -1, 1) * 32767).astype(np.int16))
def save(name, x): wavfile.write(f"public/ep11/{name}.wav", SR, (np.clip(x / (np.abs(x).max() + 1e-9) * 0.8, -1, 1) * 32767).astype(np.int16))
rng = np.random.default_rng(1)
t = np.arange(int(0.35 * SR)) / SR; nz = rng.standard_normal(len(t)); wh = np.zeros_like(nz)
for i in range(0, len(t), 512):
    fc = 400 + 3500 * np.sin(np.pi * min(1, i / len(t))); wh[i:i+512] = sosfilt(butter(2, [fc * 0.7, fc * 1.3], "band", fs=SR, output="sos"), nz[i:i+512])
save("sfx_whoosh", wh * np.sin(np.pi * t / t[-1]) ** 2)
t3 = np.arange(int(0.12 * SR)) / SR; save("sfx_pop", np.sin(2 * np.pi * (900 - 2500 * t3) * t3) * np.exp(-t3 * 35))
# boing: rising spring glide with wobble (cartoon stretch)
tb = np.arange(int(0.6 * SR)) / SR; fb = 180 + 520 * (1 - np.exp(-tb * 6)) + 40 * np.sin(2 * np.pi * 14 * tb) * np.exp(-tb * 3)
save("sfx_boing", np.sin(2 * np.pi * np.cumsum(fb) / SR) * np.exp(-tb * 4))
# shrink: falling glide
save("sfx_shrink", np.sin(2 * np.pi * np.cumsum(700 - 450 * (1 - np.exp(-tb * 5))) / SR) * np.exp(-tb * 5))
# tweet: two chirps
tt = np.arange(int(0.09 * SR)) / SR; ch = np.sin(2 * np.pi * np.cumsum(3200 + 1800 * np.sin(np.pi * tt / tt[-1])) / SR) * np.sin(np.pi * tt / tt[-1])
save("sfx_tweet", np.concatenate([ch, np.zeros(int(0.06 * SR)), ch * 0.8]))
# cheer: crowd noise swell
tc = np.arange(int(1.8 * SR)) / SR; cz = sosfilt(butter(2, [500, 3500], "band", fs=SR, output="sos"), rng.standard_normal(len(tc)))
save("sfx_cheer", cz * np.minimum(1, tc / 0.25) * np.exp(-np.maximum(0, tc - 0.6) * 2) * (1 + 0.3 * np.sin(2 * np.pi * 7 * tc)))
print("ep11 audio ok", round(len(out) / SR, 1))

# ---- sfx ----
def save(name, x): x = x / (np.abs(x).max() + 1e-9) * 0.9; wavfile.write(f"public/ep11/{name}.wav", SR, (x * 32767).astype(np.int16))
tt = lambda d: np.arange(int(d * SR)) / SR
rng = np.random.default_rng(3)
d = tt(0.5); save("sfx_whoosh", sosfilt(butter(2, [300, 3000], "band", fs=SR, output="sos"), rng.standard_normal(len(d))) * np.sin(np.pi * d / 0.5) ** 2)
d = tt(1.0); save("sfx_drop", np.sin(2 * np.pi * (520 * np.exp(-d * 1.6)) * d) * np.exp(-d * 2.2) + 0.5 * np.sin(2 * np.pi * 65 * d) * np.exp(-d * 4))
d = tt(1.4); save("sfx_chime", sum(np.sin(2 * np.pi * f * d) * np.exp(-d * (2 + k)) / (k + 1) for k, f in enumerate([1046, 1318, 1568, 2093])))
d = tt(2.4); save("sfx_sparkle", sum(np.sin(2 * np.pi * (1500 + 900 * rng.random()) * (d - s)) * np.exp(-np.maximum(0, d - s) * 9) * (d > s) for s in np.sort(rng.random(14) * 2.0)))
d = tt(1.6); save("sfx_steam", sosfilt(butter(2, [1500, 7000], "band", fs=SR, output="sos"), rng.standard_normal(len(d))) * np.minimum(1, d / 0.3) * np.exp(-d * 1.4))
d = tt(0.8); save("sfx_squeak", np.sin(2 * np.pi * (900 + 400 * np.sin(2 * np.pi * 7 * d)) * d) * np.sin(np.pi * d / 0.8) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 7 * d))) * 0.6)
