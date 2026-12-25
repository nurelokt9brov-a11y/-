# Ep14 «He sold the only bridge»: folk bed that follows the story (river ambience, sly pluck hook, village folk dance, war drums at dusk,
# sneaky deal, angry village staccato, night hammering lullaby, tense dawn march, "weirder" bells, joyful raft folk reprise)
# ducked under the voice + sfx. Final mix is loudnormed to -14 LUFS after render.
import json, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
SR = 44100
W = json.load(open("public/ep14/words.json")); words = W["words"]; DUR = W["dur"] + 1.0
ws = lambda i: words[i]["s"]
rng = np.random.default_rng(14)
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
# river ambience all along (rushing water)
n = len(out); wv = sosfilt(butter(2, [150, 2500], "band", fs=SR, output="sos"), rng.standard_normal(n)); tt0 = np.arange(n) / SR
out += 0.035 * wv * (0.75 + 0.25 * np.sin(2*np.pi*0.21*tt0) ** 2)
MAJ = [62, 64, 66, 67, 69, 71, 73, 74]   # D major
MIN = [62, 64, 65, 67, 69, 70, 72, 74]   # D minor
secs = [(0, ws(16), "hook"), (ws(16), ws(36), "village"), (ws(36), ws(49), "war"), (ws(49), ws(73), "deal"), (ws(73), ws(90), "angry"), (ws(90), ws(103), "night"),
        (ws(103), ws(128), "march"), (ws(128), ws(142), "weird"), (ws(142), ws(164), "rafts"), (ws(164), DUR, "end")]
for a, b, kind in secs:
    t = a; i = 0
    if kind == "hook":
        put(note(hz(50), b - a, "pad", 0.04), a)
        while t < b: put(note(hz(MIN[[0, 4, 3, 4, 0, 4, 5, 4][i % 8]]), 0.3, "pluck", 0.13), t); (i % 4 == 0) and put(note(hz(38), 0.5, "pluck", 0.2), t); t += 0.25; i += 1
    if kind == "village":
        seq = [0, 2, 4, 5, 4, 2, 4, 7]
        while t < b: put(note(hz(MAJ[seq[i % 8]]), 0.4, "accord", 0.1), t); (i % 2 == 0) and put(note(hz(MAJ[seq[i % 8]] - 24), 0.4, "pluck", 0.18), t); (i % 4 == 2) and put(note(90, 0.15, "drum", 0.08), t); t += 0.3; i += 1
    if kind == "war":
        for m in [38, 45, 50]: put(note(hz(m), b - a, "pad", 0.05), a)
        while t < b:
            put(note(55, 0.4, "drum", 0.36), t); (i % 2 == 1) and put(note(85, 0.2, "drum", 0.18), t + 0.22)
            (i % 4 == 0) and put(note(hz([38, 41, 36, 38][i // 4 % 4]), 1.7, "horn", 0.07), t); t += 0.48; i += 1
    if kind == "deal":
        put(note(hz(50), b - a, "pad", 0.035), a)
        while t < b: put(note(hz(MIN[[0, 2, 4, 2, 5, 4, 2, 1][i % 8]] + 12), 0.2, "pluck", 0.11), t); (i % 2 == 0) and put(note(hz(38 + [0, 7][i // 2 % 2]), 0.3, "pluck", 0.2), t); t += 0.24; i += 1
    if kind == "angry":
        for m in [38, 44]: put(note(hz(m), b - a, "pad", 0.05), a)
        while t < b: put(note(hz(MIN[(i * 5) % 8]), 0.14, "pluck", 0.12), t); (i % 2 == 0) and put(note(70, 0.2, "drum", 0.24), t); t += 0.2; i += 1
    if kind == "night":
        for m in [50, 57, 62]: put(note(hz(m), b - a, "pad", 0.045), a)
        while t < b: put(note(hz([74, 78, 81, 78][i % 4]), 1.0, "bell", 0.05), t); t += 0.75; i += 1
    if kind == "march":
        for m in [38, 45]: put(note(hz(m), b - a, "pad", 0.05), a)
        while t < b: put(note(60, 0.3, "drum", 0.3), t); (i % 4 == 0) and put(note(hz(50), 1.2, "horn", 0.06), t); put(note(hz(MIN[[0, 0, 1, 0][i % 4]]), 0.2, "pluck", 0.08), t + 0.25); t += 0.5; i += 1
    if kind == "weird":
        for m in [50, 56, 61]: put(note(hz(m), b - a, "pad", 0.05), a)
        while t < b: put(note(hz([80, 75, 82, 74][i % 4]), 1.2, "bell", 0.05), t); t += 0.6; i += 1
    if kind == "rafts":
        for m in [50, 57, 62, 66]: put(note(hz(m), b - a, "pad", 0.04), a)
        seq = [0, 2, 4, 7, 4, 5, 4, 2]
        while t < b: put(note(hz(MAJ[seq[i % 8]] + 12), 0.35, "accord", 0.11), t); (i % 2 == 0) and put(note(hz(MAJ[seq[i % 8]] - 24), 0.4, "pluck", 0.2), t); (i % 2 == 1) and put(note(110, 0.12, "drum", 0.08), t); t += 0.26; i += 1
    if kind == "end":
        put(note(hz(50), b - a, "pad", 0.04), a)
        while t < b: put(note(hz(MIN[[0, 4, 3, 4, 0, 4, 5, 4][i % 8]]), 0.3, "pluck", 0.13), t); (i % 4 == 0) and put(note(hz(38), 0.5, "pluck", 0.2), t); t += 0.25; i += 1
out = sosfilt(butter(2, 7000, "low", fs=SR, output="sos"), out)
sr, v = wavfile.read("public/ep14/voice.wav"); v = v.astype(np.float32); v = v.mean(1) if v.ndim > 1 else v; v /= 32768
if sr != SR: v = np.interp(np.arange(int(len(v) * SR / sr)) / SR, np.arange(len(v)) / sr, v)
hop = 1024; n = len(v) // hop; env = np.sqrt((v[:n*hop].reshape(n, hop) ** 2).mean(1)); env = np.repeat(env / (env.max() + 1e-9), hop)
env = np.convolve(env, np.ones(4410) / 4410, "same"); duck = 1 - 0.45 * np.clip(env * 3, 0, 1)
out[:len(duck)] *= duck
vr = np.sqrt((v ** 2).mean()); br = np.sqrt((out[:len(v)] ** 2).mean()) + 1e-9
out *= (vr * 10 ** (-13 / 20)) / br
wavfile.write("public/ep14/bed.wav", SR, (np.clip(out, -1, 1) * 32767).astype(np.int16))
def save(name, x): x = x / (np.abs(x).max() + 1e-9) * 0.9; wavfile.write(f"public/ep14/{name}.wav", SR, (x * 32767).astype(np.int16))
tt = lambda d: np.arange(int(d * SR)) / SR
bp = lambda x, lo, hi: sosfilt(butter(2, [lo, hi], "band", fs=SR, output="sos"), x)
d = tt(0.45); save("sfx_whoosh", bp(rng.standard_normal(len(d)), 300, 3000) * np.sin(np.pi * d / 0.45) ** 2)
d = tt(0.6); save("sfx_stamp", 1.2*np.sin(2*np.pi*(80 - 40*d)*d)*np.exp(-d*12) + bp(rng.standard_normal(len(d)), 200, 3000) * np.exp(-d * 40))
lg = np.zeros(int(2.0 * SR))
for k in range(5):
    st = int((0.05 + k * 0.3 + rng.random() * 0.1) * SR); d = tt(0.5); x = sum(np.sin(2*np.pi*f*d) * np.exp(-d * (9 + j * 4)) for j, f in enumerate([140, 330, 610, 900])) + 0.4 * bp(rng.standard_normal(len(d)), 300, 2500) * np.exp(-d * 20)
    lg[st:st+len(x)] += x[:max(0, len(lg) - st)]
save("sfx_logs", lg)
d = tt(14.0); dr = np.zeros(len(d))
for k in range(int(14 / 0.48)):
    st = int(k * 0.48 * SR); x = note(55 if k % 2 == 0 else 70, 0.4, "drum", 1.0); dr[st:st+len(x)] += x[:max(0, len(dr) - st)]
save("sfx_drums", dr + 0.15 * bp(rng.standard_normal(len(d)), 100, 900) * (0.5 + 0.5 * (np.sin(2*np.pi*1.04*d) > 0)))
d = tt(3.5); cr = np.zeros(len(d))
for k in range(9):
    st = int((0.1 + k * 0.36) * SR); dd = tt(0.3); x = 0.6 * np.sin(2*np.pi*np.cumsum(220 + 140*np.sin(2*np.pi*4*dd)) / SR) * np.sin(np.pi*dd/0.3) + 0.6 * np.sin(2*np.pi*(120 - 60*dd)*dd) * np.exp(-dd*10)
    cr[st:st+len(x)] += x[:max(0, len(cr) - st)]
save("sfx_creak", cr)
d = tt(5.5); cw = np.zeros(len(d))
for v0 in range(9):
    f0 = 120 + rng.random() * 160
    for k in range(9):
        st = int((rng.random() * 5.0) * SR); dd = tt(0.25 + rng.random() * 0.3); src = np.sign(np.sin(2*np.pi*(f0 * (1 + 0.2*np.sin(2*np.pi*3*dd)))*dd))
        x = (bp(src, 500, 900) + 0.6 * bp(src, 1000, 1600)) * np.abs(np.sin(np.pi * dd / dd[-1])) ** 1.5; cw[st:st+len(x)] += x[:max(0, len(cw) - st)]
save("sfx_crowd", cw * np.minimum(1, d / 0.3) * np.minimum(1, (5.5 - d) / 0.8))
d = tt(0.7); save("sfx_bonk", 1.2*np.sin(2*np.pi*(300 - 200*d)*d)*np.exp(-d*9) + 0.5*np.sin(2*np.pi*620*d)*np.exp(-d*14) + 0.3*bp(rng.standard_normal(len(d)), 400, 3000)*np.exp(-d*40))
d = tt(10.0); hm = np.zeros(len(d))
for k in range(int(10 / 0.5)):
    st = int((k * 0.5 + rng.random() * 0.05) * SR); dd = tt(0.3); x = sum(np.sin(2*np.pi*f*dd) * np.exp(-dd * (14 + j * 6)) for j, f in enumerate([180, 520, 1240])) + 0.5 * bp(rng.standard_normal(len(dd)), 800, 5000) * np.exp(-dd * 60)
    hm[st:st+len(x)] += x[:max(0, len(hm) - st)]
save("sfx_hammer", hm)
save("sfx_horn", np.concatenate([note(hz(45), 1.0, "horn", 1), note(hz(50), 1.4, "horn", 1)]))
d = tt(1.0); save("sfx_ding", sum(np.sin(2 * np.pi * f * d) * np.exp(-d * (3 + k)) / (k + 1) for k, f in enumerate([880, 1320, 1760])))
g = np.zeros(int(12 * SR))
for k in range(40):
    st = int(rng.random() * 11.5 * SR); dd = tt(0.12 + rng.random() * 0.15); f = 2600 + 1400 * rng.random() + 600 * np.sin(2*np.pi*(18 + rng.random()*10)*dd); x = np.sin(2*np.pi*np.cumsum(f) / SR) * np.sin(np.pi * dd / dd[-1]); g[st:st+len(x)] += x[:max(0, len(g) - st)]
save("sfx_birds", g)
c = np.zeros(int(1.5 * SR))
for k in range(12):
    st = int((k * 0.06 + rng.random() * 0.4) * SR); dd = tt(0.3); x = sum(np.sin(2*np.pi*f*dd) * np.exp(-dd * 18) for f in [2400 + rng.random()*800, 3900 + rng.random()*900]); c[st:st+len(x)] += x[:max(0, len(c) - st)]
save("sfx_coins", c)
print("ep14 audio ok", round(len(out) / SR, 1))
