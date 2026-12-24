# Ep13 «Lighthouse that pulls ships in»: sea-shanty bed that follows the story (night pad + waves, coast plucks, comic harbor,
# pirate drums + low horn, rising climb, rumble at the lever, tense staccato slide, underwater pad, warm sunrise, shanty reprise)
# ducked under the voice + sfx. Final mix is loudnormed to -14 LUFS after render.
import json, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
SR = 44100
W = json.load(open("public/ep13/words.json")); words = W["words"]; DUR = W["dur"] + 1.0
ws = lambda i: words[i]["s"]
rng = np.random.default_rng(13)
def note(f, d, kind="pluck", a=0.3):
    n = int(d * SR); t = np.arange(n) / SR
    if kind == "pluck": env = np.exp(-t * 6); s = np.sin(2*np.pi*f*t) + 0.5*np.sin(4*np.pi*f*t) + 0.25*np.sin(6*np.pi*f*t) + 0.1*np.sin(8*np.pi*f*t)
    elif kind == "pad": env = np.minimum(1, t/0.5) * np.minimum(1, np.maximum(0, d - t)/0.5); s = sum(np.sin(2*np.pi*f*k*t + k) / k for k in range(1, 6))
    elif kind == "bell": env = np.exp(-t * 3); s = np.sin(2*np.pi*f*t) + 0.5*np.sin(2*np.pi*f*2.76*t) + 0.25*np.sin(2*np.pi*f*5.4*t)
    elif kind == "horn": env = np.minimum(1, t/0.15) * np.minimum(1, np.maximum(0, d - t)/0.3); s = sum(np.sin(2*np.pi*f*k*t) * (0.8 ** k) for k in range(1, 8))
    elif kind == "drum": env = np.exp(-t * 14); s = np.sin(2*np.pi*(f * (1 + 2*np.exp(-t*30)))*t) + 0.3*rng.standard_normal(n)*np.exp(-t*40)
    elif kind == "accord": env = np.minimum(1, t/0.03) * np.exp(-t * 2.2) * (1 + 0.15*np.sin(2*np.pi*6*t)); s = sum(np.sin(2*np.pi*f*k*t + 0.3*k) * (0.7 ** k) for k in range(1, 9))
    return a * env * s
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
out = np.zeros(int(DUR * SR) + SR)
def put(x, at):
    i = int(at * SR); x = x[:max(0, len(out) - i)]; out[i:i+len(x)] += x
# waves ambience all along
n = len(out); wv = sosfilt(butter(2, [80, 900], "band", fs=SR, output="sos"), rng.standard_normal(n)); tt0 = np.arange(n) / SR
out += 0.05 * wv * (0.55 + 0.45 * np.sin(2*np.pi*0.13*tt0) ** 2)
MIN = [57, 59, 60, 62, 64, 65, 67, 69]   # A minor
MAJ = [57, 59, 61, 62, 64, 66, 68, 69]   # A major
secs = [(0, ws(16), "night"), (ws(16), ws(40), "coast"), (ws(40), ws(54), "harbor"), (ws(54), ws(74), "pirates"), (ws(74), ws(87), "climb"), (ws(87), ws(108), "spin"),
        (ws(108), ws(127), "crash"), (ws(127), ws(146), "under"), (ws(146), ws(161), "rise"), (ws(161), DUR, "end")]
for a, b, kind in secs:
    t = a; i = 0
    if kind == "night":
        for m in [45, 52, 57]: put(note(hz(m), b - a, "pad", 0.05), a)
        while t < b: put(note(hz([69, 72, 76, 74][i % 4]), 1.0, "bell", 0.05), t); t += 0.9; i += 1
    if kind == "coast":
        put(note(hz(45), b - a, "pad", 0.04), a); seq = [0, 2, 4, 2, 5, 4, 2, 1]
        while t < b: put(note(hz(MIN[seq[i % 8]]), 0.45, "accord", 0.12), t); (i % 2 == 0) and put(note(hz(MIN[seq[i % 8]] - 24), 0.5, "pluck", 0.18), t); t += 0.36; i += 1
    if kind == "harbor":
        seq = [4, 2, 4, 6, 7, 6, 4, 2]
        while t < b: put(note(hz(MAJ[seq[i % 8]]), 0.25, "pluck", 0.14), t); (i % 2 == 0) and put(note(hz(45 + [0, 7][i // 2 % 2]), 0.3, "pluck", 0.22), t); t += 0.22; i += 1
    if kind == "pirates":
        for m in [33, 40, 45]: put(note(hz(m), b - a, "pad", 0.05), a)
        while t < b:
            put(note(55, 0.4, "drum", 0.34), t); (i % 2 == 1) and put(note(80, 0.2, "drum", 0.2), t + 0.25)
            (i % 4 == 0) and put(note(hz([45, 48, 43, 45][i // 4 % 4]), 1.6, "horn", 0.07), t); t += 0.5; i += 1
    if kind == "climb":
        put(note(hz(45), b - a, "pad", 0.04), a)
        while t < b: put(note(hz(57 + (i % 12)), 0.2, "pluck", 0.12), t); put(note(90, 0.12, "drum", 0.15), t); t += 0.19; i += 1
    if kind == "spin":
        for m in [33, 39, 45]: put(note(hz(m), b - a, "pad", 0.06), a)
        while t < b: put(note(hz([69, 68, 69, 71, 72, 71][i % 6]), 0.18, "pluck", 0.12), t); (i % 2 == 0) and put(note(60, 0.25, "drum", 0.25), t); t += 0.2; i += 1
    if kind == "crash":
        put(note(hz(40), b - a, "pad", 0.05), a)
        while t < b: put(note(hz(MIN[(i * 3) % 8] + 12), 0.16, "pluck", 0.1), t); (i % 2 == 0) and put(note(70, 0.25, "drum", 0.28), t); t += 0.25; i += 1
    if kind == "under":
        for m in [48, 55, 60, 64]: put(sosfilt(butter(2, 900, "low", fs=SR, output="sos"), note(hz(m), b - a, "pad", 0.06)), a)
        while t < b: put(note(hz([76, 79, 84, 79][i % 4]), 1.4, "bell", 0.04), t); t += 1.1; i += 1
    if kind == "rise":
        for m in [45, 52, 57, 61]: put(note(hz(m), b - a, "pad", 0.05), a)
        put(note(hz(57), 1.2, "horn", 0.08), a + 0.2); put(note(hz(64), 1.6, "horn", 0.08), a + 1.4)
        while t < b: put(note(hz(MAJ[[0, 2, 4, 7, 4, 2][i % 6]] + 12), 0.5, "pluck", 0.1), t); t += 0.3; i += 1
    if kind == "end":
        put(note(hz(45), b - a, "pad", 0.05), a); seq = [0, 2, 4, 2, 5, 4, 2, 1]
        while t < b: put(note(hz(MIN[seq[i % 8]]), 0.45, "accord", 0.13), t); (i % 2 == 0) and put(note(hz(MIN[seq[i % 8]] - 24), 0.5, "pluck", 0.2), t); (i % 2 == 0) and put(note(70, 0.2, "drum", 0.18), t); t += 0.33; i += 1
out = sosfilt(butter(2, 7000, "low", fs=SR, output="sos"), out)
sr, v = wavfile.read("public/ep13/voice.wav"); v = v.astype(np.float32); v = v.mean(1) if v.ndim > 1 else v; v /= 32768
if sr != SR: v = np.interp(np.arange(int(len(v) * SR / sr)) / SR, np.arange(len(v)) / sr, v)
hop = 1024; n = len(v) // hop; env = np.sqrt((v[:n*hop].reshape(n, hop) ** 2).mean(1)); env = np.repeat(env / (env.max() + 1e-9), hop)
env = np.convolve(env, np.ones(4410) / 4410, "same"); duck = 1 - 0.45 * np.clip(env * 3, 0, 1)
out[:len(duck)] *= duck
vr = np.sqrt((v ** 2).mean()); br = np.sqrt((out[:len(v)] ** 2).mean()) + 1e-9
out *= (vr * 10 ** (-13 / 20)) / br
wavfile.write("public/ep13/bed.wav", SR, (np.clip(out, -1, 1) * 32767).astype(np.int16))
def save(name, x): x = x / (np.abs(x).max() + 1e-9) * 0.9; wavfile.write(f"public/ep13/{name}.wav", SR, (x * 32767).astype(np.int16))
tt = lambda d: np.arange(int(d * SR)) / SR
bp = lambda x, lo, hi: sosfilt(butter(2, [lo, hi], "band", fs=SR, output="sos"), x)
d = tt(0.45); save("sfx_whoosh", bp(rng.standard_normal(len(d)), 300, 3000) * np.sin(np.pi * d / 0.45) ** 2)
# laughter: "ha" bursts — voiced pulses through two formants, several voices
lg = np.zeros(int(2.4 * SR))
for v0, f0 in enumerate([180, 240, 300]):
    for k in range(7):
        st = int((0.05 + k * 0.28 + v0 * 0.09) * SR); d = tt(0.18); src = np.sign(np.sin(2*np.pi*(f0 * (1 - 0.15*d/0.18))*d))
        x = (bp(src, 650, 1000) + 0.6 * bp(src, 1100, 1500)) * np.sin(np.pi * d / 0.18) ** 1.5 * (1 - k / 9); lg[st:st+len(x)] += x[:max(0, len(lg) - st)]
save("sfx_laugh", lg)
save("sfx_horn", np.concatenate([note(hz(45), 1.0, "horn", 1), note(hz(52), 1.4, "horn", 1)]))
d = tt(0.9); save("sfx_clank", sum(np.sin(2*np.pi*f*d) * np.exp(-d * (8 + k * 3)) for k, f in enumerate([420, 980, 1750, 2600])) + 0.5 * rng.standard_normal(len(d)) * np.exp(-d * 25) + 0.8*np.sin(2*np.pi*(90 - 40*d)*d)*np.exp(-d*5))
d = tt(2.5); save("sfx_hum", sum(np.sin(2*np.pi*f*d) / (k + 1) for k, f in enumerate([110, 220, 330, 440, 660])) * np.minimum(1, d / 0.6) * np.minimum(1, (2.5 - d) / 0.8) * (0.8 + 0.2*np.sin(2*np.pi*5*d)))
d = tt(18.0); sw = bp(rng.standard_normal(len(d)), 60, 500) * (0.6 + 0.4*np.sin(2*np.pi*0.6*d)) + 0.5*np.sin(2*np.pi*(40 + 6*np.sin(2*np.pi*0.3*d))*d)
save("sfx_whirl", sw * np.minimum(1, d / 1.5) * np.minimum(1, np.maximum(0, 18 - d) / 2))
d = tt(1.8); cr = bp(rng.standard_normal(len(d)), 200, 3500) * np.exp(-d * 6) * (1 + (rng.random(len(d)) > 0.995) * 6) + 1.2*np.sin(2*np.pi*(70 - 30*d)*d)*np.exp(-d*4)
cr += 0.4 * np.sin(2*np.pi*np.cumsum(180 + 60*np.sin(2*np.pi*3*d)) / SR) * np.exp(-((d - 0.8) / 0.35) ** 2)   # creak
cr += 0.5 * bp(rng.standard_normal(len(d)), 1500, 6000) * np.exp(-((d - 0.25) / 0.3) ** 2)                    # splash
save("sfx_crunch", cr)
b = np.zeros(int(4 * SR))
for k in range(26):
    st = int(rng.random() * 3.6 * SR); d = tt(0.08 + rng.random() * 0.08); f = 400 + rng.random() * 900; x = np.sin(2*np.pi*np.cumsum(f * (1 + 2*d/0.16)) / SR) * np.exp(-d * 30); b[st:st+len(x)] += x[:max(0, len(b) - st)]
save("sfx_bubbles", b + 0.3 * sosfilt(butter(2, 300, "low", fs=SR, output="sos"), rng.standard_normal(len(b))))
g = np.zeros(int(6 * SR))
for k in range(6):
    st = int((0.3 + k * 0.9 + rng.random() * 0.3) * SR); d = tt(0.5); f = 1800 - 900 * d / 0.5 + 300*np.sin(2*np.pi*14*d); x = np.sin(2*np.pi*np.cumsum(f) / SR) * np.sin(np.pi * d / 0.5) * (0.5 + 0.5*np.sin(2*np.pi*28*d) ** 2); g[st:st+len(x)] += x[:max(0, len(g) - st)]
save("sfx_gulls", g)
d = tt(1.0); save("sfx_ding", sum(np.sin(2 * np.pi * f * d) * np.exp(-d * (3 + k)) / (k + 1) for k, f in enumerate([880, 1320, 1760])))
print("ep13 audio ok", round(len(out) / SR, 1))
