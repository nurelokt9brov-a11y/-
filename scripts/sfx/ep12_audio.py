# Ep12 «Honey castle»: medieval-quirky bed that follows the story (lute plucks + march drum, map pluck, sunrise horn, tense climb,
# hot shimmer, bee chase tremolo, comic gallop, warm end) ducked under the voice + sfx. Final mix is loudnormed to -14 LUFS after render.
import json, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
SR = 44100
W = json.load(open("public/ep12/words.json")); words = W["words"]; DUR = W["dur"] + 1.0
ws = lambda i: words[i]["s"]
rng = np.random.default_rng(7)
def note(f, d, kind="pluck", a=0.3):
    n = int(d * SR); t = np.arange(n) / SR
    if kind == "pluck": env = np.exp(-t * 6); s = np.sin(2*np.pi*f*t) + 0.5*np.sin(4*np.pi*f*t) + 0.25*np.sin(6*np.pi*f*t) + 0.1*np.sin(8*np.pi*f*t)
    elif kind == "pad": env = np.minimum(1, t/0.4) * np.minimum(1, np.maximum(0, d - t)/0.4); s = sum(np.sin(2*np.pi*f*k*t + k) / k for k in range(1, 6))
    elif kind == "bell": env = np.exp(-t * 3); s = np.sin(2*np.pi*f*t) + 0.5*np.sin(2*np.pi*f*2.76*t) + 0.25*np.sin(2*np.pi*f*5.4*t)
    elif kind == "horn": env = np.minimum(1, t/0.12) * np.minimum(1, np.maximum(0, d - t)/0.3); s = sum(np.sin(2*np.pi*f*k*t) * (0.8 ** k) for k in range(1, 8))
    elif kind == "drum": env = np.exp(-t * 18); s = np.sin(2*np.pi*(f * (1 + 2*np.exp(-t*30)))*t) + 0.3*rng.standard_normal(n)*np.exp(-t*40)
    elif kind == "trem": env = np.minimum(1, t/0.05) * np.minimum(1, np.maximum(0, d - t)/0.05) * (0.6 + 0.4*np.sin(2*np.pi*14*t)); s = sum(np.sin(2*np.pi*f*k*t) / k for k in range(1, 6))
    return a * env * s
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
out = np.zeros(int(DUR * SR) + SR)
def put(x, at):
    i = int(at * SR); x = x[:max(0, len(out) - i)]; out[i:i+len(x)] += x
DOR = [62, 64, 65, 67, 69, 71, 72, 74]
secs = [(0, ws(55), "march"), (ws(55), ws(90), "map"), (ws(90), ws(105), "rise"), (ws(105), ws(131), "hot"), (ws(131), ws(149), "bees"), (ws(149), ws(162), "gallop"), (ws(162), DUR, "end")]
for a, b, kind in secs:
    t = a; i = 0
    if kind == "march":
        put(note(hz(50), b - a, "pad", 0.04), a); seq = [0, 2, 4, 2, 3, 1, 4, 7]
        while t < b:
            put(note(hz(DOR[seq[i % 8]] - 12), 0.4, "pluck", 0.22), t)
            if i % 2 == 0: put(note(70, 0.25, "drum", 0.3), t)
            if i % 4 == 3: put(note(hz(DOR[seq[(i + 2) % 8]]), 0.3, "pluck", 0.1), t + 0.15)
            t += 0.3; i += 1
    if kind == "map":
        put(note(hz(50), b - a, "pad", 0.04), a); seq = [4, 5, 7, 5, 4, 2, 3, 1]
        while t < b:
            put(note(hz(DOR[seq[i % 8]]), 0.3, "pluck", 0.14), t)
            if i % 4 == 0: put(note(hz(DOR[seq[i % 8]] - 24), 0.5, "pluck", 0.2), t)
            t += 0.26; i += 1
    if kind == "rise":
        for m in [50, 57, 62]: put(note(hz(m), b - a, "pad", 0.05), a)
        put(note(hz(62), 1.2, "horn", 0.12), a + 0.1); put(note(hz(69), 1.6, "horn", 0.12), a + 1.3)
        while t < b: put(note(60, 0.3, "drum", 0.28), t); t += 0.5
    if kind == "hot":
        put(note(hz(53), b - a, "pad", 0.05), a); put(note(hz(60), b - a, "pad", 0.03), a)
        while t < b: put(note(hz([77, 76, 74, 72][i % 4]), 1.2, "bell", 0.05), t); put(note(55, 0.25, "drum", 0.15), t); t += 0.6; i += 1
    if kind == "bees":
        while t < b: put(note(hz([62, 63, 62, 65][i % 4]), 0.25, "trem", 0.09), t); put(note(hz(38), 0.25, "pluck", 0.2), t); put(note(80, 0.15, "drum", 0.2), t); t += 0.25; i += 1
    if kind == "gallop":
        while t < b:
            for dt in (0, 0.11, 0.22): put(note(75, 0.12, "drum", 0.25), t + dt)
            put(note(hz(DOR[(i * 3) % 8] + 12), 0.25, "pluck", 0.12), t); t += 0.4; i += 1
    if kind == "end":
        for m in [50, 57, 62, 66]: put(note(hz(m), b - a, "pad", 0.04), a)
        while t < b: put(note(hz([74, 69, 66, 69, 71, 74][i % 6]), 0.6, "pluck", 0.12), t); t += 0.4; i += 1
out = sosfilt(butter(2, 7000, "low", fs=SR, output="sos"), out)
sr, v = wavfile.read("public/ep12/voice.wav"); v = v.astype(np.float32); v = v.mean(1) if v.ndim > 1 else v; v /= 32768
if sr != SR: v = np.interp(np.arange(int(len(v) * SR / sr)) / SR, np.arange(len(v)) / sr, v)
hop = 1024; n = len(v) // hop; env = np.sqrt((v[:n*hop].reshape(n, hop) ** 2).mean(1)); env = np.repeat(env / (env.max() + 1e-9), hop)
env = np.convolve(env, np.ones(4410) / 4410, "same"); duck = 1 - 0.45 * np.clip(env * 3, 0, 1)
out[:len(duck)] *= duck
vr = np.sqrt((v ** 2).mean()); br = np.sqrt((out[:len(v)] ** 2).mean()) + 1e-9
out *= (vr * 10 ** (-13 / 20)) / br
wavfile.write("public/ep12/bed.wav", SR, (np.clip(out, -1, 1) * 32767).astype(np.int16))
def save(name, x): x = x / (np.abs(x).max() + 1e-9) * 0.9; wavfile.write(f"public/ep12/{name}.wav", SR, (x * 32767).astype(np.int16))
tt = lambda d: np.arange(int(d * SR)) / SR
d = tt(0.45); save("sfx_whoosh", sosfilt(butter(2, [300, 3000], "band", fs=SR, output="sos"), rng.standard_normal(len(d))) * np.sin(np.pi * d / 0.45) ** 2)
d = tt(2.4); save("sfx_horn", note(hz(50), 1.0, "horn", 1) .tolist() and np.concatenate([note(hz(50), 1.0, "horn", 1), note(hz(57), 1.4, "horn", 1)]))
d = tt(0.9); save("sfx_clank", sum(np.sin(2*np.pi*f*d) * np.exp(-d * (8 + k * 3)) for k, f in enumerate([620, 1430, 2350, 3170])) + 0.4 * rng.standard_normal(len(d)) * np.exp(-d * 30))
d = tt(0.6); sq = sosfilt(butter(2, [200, 900], "band", fs=SR, output="sos"), rng.standard_normal(len(d))); save("sfx_stick", sq * np.exp(-d * 5) * (1 + np.sin(2*np.pi*30*d)) + 0.6*np.sin(2*np.pi*(300 - 200*d)*d)*np.exp(-d*6))
d = tt(1.4); save("sfx_slide", np.sin(2 * np.pi * np.cumsum(900 * np.exp(-d * 1.6) + 120) / SR) * np.minimum(1, d / 0.05) * np.exp(-d * 1.2))
d = tt(9.0); bz = np.sign(np.sin(2 * np.pi * np.cumsum(220 + 18 * np.sin(2*np.pi*0.7*d) + 9 * rng.standard_normal(len(d)).cumsum() / 4000) / SR))
save("sfx_buzz", sosfilt(butter(2, [180, 2500], "band", fs=SR, output="sos"), bz) * np.minimum(1, d / 0.8) * np.minimum(1, np.maximum(0, 9 - d) / 1.5) * (0.7 + 0.3 * np.sin(2*np.pi*3*d)))
d = tt(2.5); save("sfx_sizzle", sosfilt(butter(2, [2500, 9000], "band", fs=SR, output="sos"), rng.standard_normal(len(d))) * np.minimum(1, d / 0.5) * np.exp(-d * 0.8) * (0.6 + 0.4 * (rng.random(len(d)) > 0.97)))
d = tt(1.0); save("sfx_ding", sum(np.sin(2 * np.pi * f * d) * np.exp(-d * (3 + k)) / (k + 1) for k, f in enumerate([880, 1320, 1760])))
print("ep12 audio ok", round(len(out) / SR, 1))
