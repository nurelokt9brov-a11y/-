"""Music + SFX for 'What If Every Lie Made You Shorter?'  usage: lie_audio.py <vo.wav> <out.wav>"""
import sys, wave
import numpy as np

SR = 48000
DUR = 47.4
N = int(SR * DUR)
rng = np.random.default_rng(3)
music = np.zeros(N)
sfx = np.zeros(N)
POPS = [2.95, 8.68, 16.58, 43.16]


def add(buf, sig, at, gain=1.0):
    i0 = int(at * SR)
    if i0 < 0 or i0 >= N:
        return
    sig = sig[: N - i0]
    buf[i0:i0 + len(sig)] += sig * gain


def note(f, d, kind="pluck"):
    n = int(d * SR)
    t = np.arange(n) / SR
    if kind == "pluck":  # marimba-ish
        s = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 30)
        return s * np.minimum(1, t / 0.003) * np.exp(-t * 7)
    if kind == "bass":
        s = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 2 * t)
        return s * np.minimum(1, t / 0.01) * np.exp(-t * 4)
    if kind == "pad":
        s = sum(np.sin(2 * np.pi * f * h * t + h) / h ** 1.5 for h in (1, 2, 3))
        a = min(0.4, d / 3)
        return s * np.minimum(1, t / a) * np.minimum(1, (d - t) / a)


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


BPM = 112
B = 60 / BPM
# happy section chords (C F G C / Am F G C), sad: Am Dm E Am, tense: single drone
HAPPY = [[60, 64, 67], [65, 69, 72], [67, 71, 74], [60, 64, 67], [57, 60, 64], [65, 69, 72], [67, 71, 74], [60, 64, 67]]
SAD = [[57, 60, 64], [62, 65, 69], [64, 68, 71], [57, 60, 64]]


def section(t0, t1, chords, kind="happy", gain=1.0):
    t = t0
    i = 0
    while t < t1 - 0.05:
        ch = chords[(i // 4) % len(chords)]
        beat = i % 4
        if kind == "happy":
            pat = [ch[0] + 12, ch[1] + 12, ch[2] + 12, ch[1] + 12]
            add(music, note(hz(pat[beat]), B * 0.9), t, 0.22 * gain)
            if beat in (0, 2):
                add(music, note(hz(ch[0] - 24 + (7 if beat == 2 else 0)), B * 1.8, "bass"), t, 0.35 * gain)
            # off-beat shaker
            sh = rng.normal(0, 1, int(0.05 * SR)) * np.exp(-np.arange(int(0.05 * SR)) / SR * 80)
            add(music, sh, t + B / 2, 0.05 * gain)
        else:
            if beat == 0:
                for m in ch:
                    add(music, note(hz(m), B * 4, "pad"), t, 0.08 * gain)
                add(music, note(hz(ch[0] - 24), B * 3.5, "bass"), t, 0.3 * gain)
            add(music, note(hz(ch[beat % 3] + 12), B * 0.9), t, 0.1 * gain)
        t += B
        i += 1


section(0.0, 30.4, HAPPY, "happy")
section(30.4, 35.2, SAD, "sad")
# tense hold for the boss question: low drone + ticking
n = int(8.0 * SR)
tt = np.arange(n) / SR
drone = (np.sin(2 * np.pi * hz(45) * tt) + 0.5 * np.sin(2 * np.pi * hz(52) * tt)) * np.minimum(1, tt / 1.0) * np.minimum(1, (8.0 - tt) / 0.1)
add(music, drone, 35.2, 0.12)
for k in range(16):
    add(music, note(1800, 0.05), 35.2 + k * 0.5, 0.05)
section(43.4, DUR, HAPPY, "happy", 0.8)


def pop():
    n = int(0.25 * SR)
    t = np.arange(n) / SR
    f = 900 * np.exp(-t * 14) + 180
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 18)
    click = np.zeros(n)
    click[:200] = rng.normal(0, 1, 200) * np.linspace(1, 0, 200)
    return s + 0.5 * click


def shrink():
    n = int(0.45 * SR)
    t = np.arange(n) / SR
    f = 1200 * np.exp(-t * 6) + 120
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / t[-1]) * 0.6


for p in POPS:
    add(sfx, pop(), p - 0.02, 0.7)
    add(sfx, shrink(), p, 0.25)
# whoosh on cuts
for c in (4.3, 10.45, 17.2, 19.8, 22.2, 25.2, 26.9, 27.9, 30.4, 35.1):
    n = int(0.3 * SR)
    w = rng.normal(0, 1, n)
    w = np.convolve(w, np.ones(40) / 40, "same") * np.sin(np.pi * np.arange(n) / n)
    add(sfx, w, c - 0.15, 0.25)

# voice + ducking
w = wave.open(sys.argv[1])
vo = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768
if w.getnchannels() == 2:
    vo = vo.reshape(-1, 2).mean(1)
v = np.zeros(N)
v[: min(N, len(vo))] = vo[:N]
envv = np.convolve(np.abs(v), np.ones(int(0.15 * SR)) / int(0.15 * SR), "same")
duck = 1 - 0.55 * np.clip(envv / (envv.max() * 0.25 + 1e-9), 0, 1)
mix = v * 1.0 + music * duck * 0.8 + sfx
mix /= np.abs(mix).max() * 1.05
st = np.stack([mix, mix], 1)
o = wave.open(sys.argv[2], "w")
o.setnchannels(2)
o.setsampwidth(2)
o.setframerate(SR)
o.writeframes((st * 32767).astype(np.int16).tobytes())
o.close()
print("ok", N / SR)
