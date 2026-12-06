# Background bed for StickWorldWave: city ambience, soft music pad, footsteps synced to the walk.
import sys, wave, numpy as np
SR, DUR, FPS = 48000, 15.0, 30
N = int(SR * DUR); t = np.arange(N) / SR
rng = np.random.default_rng(7)

def band(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X[(f < lo) | (f > hi)] = 0
    y = np.fft.irfft(X, len(x)); return y / (np.abs(y).max() + 1e-9)

def env(a, b, fade):
    return np.clip(np.minimum((t - a) / fade, (b - t) / fade), 0, 1)

out = np.zeros((N, 2))
# City rumble + air
rumble = band(rng.standard_normal(N), 30, 220)
air = band(rng.standard_normal(N), 800, 5000)
base = 0.10 * rumble + 0.025 * air
out += base[:, None]
# Two distant cars passing (swell + pan)
for c, (a, b, p) in enumerate([(1.5, 5.5, -1), (9.0, 13.5, 1)]):
    car = band(rng.standard_normal(N), 80, 900)
    e = np.clip(np.sin(np.pi * (t - a) / (b - a)), 0, None) ** 2 * ((t > a) & (t < b))
    pan = p * np.clip((t - a) / (b - a) * 2 - 1, -1, 1)
    out[:, 0] += 0.07 * car * e * (1 - pan) / 2
    out[:, 1] += 0.07 * car * e * (1 + pan) / 2
# Bird chirps
for ct in [2.2, 2.45, 6.8, 7.0, 12.3, 12.55]:
    m = (t >= ct) & (t < ct + 0.09); tt = t[m] - ct
    f = 3800 + 2200 * tt / 0.09
    s = 0.05 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / 0.09)
    out[m, 0] += s * 0.6; out[m, 1] += s
# Music pad: Am - F - C - G, slow attack/release
chords = [[220, 261.63, 329.63], [174.61, 220, 261.63], [196, 261.63, 329.63], [196, 246.94, 293.66]]
seg = DUR / 4
for i, ch in enumerate(chords):
    a = i * seg; e = env(a - 0.3, a + seg + 0.3, 0.8)
    for k, f in enumerate(ch):
        for det, side in [(-0.6, 0), (0.6, 1)]:
            out[:, side] += 0.018 * e * (np.sin(2 * np.pi * (f + det) * t) + 0.3 * np.sin(4 * np.pi * (f + det) * t))
# Sparkle "ding" when he starts waving (~9.7 s)
for k, f in enumerate([1318.5, 1760, 2093]):
    a = 9.7 + k * 0.08; m = t >= a; tt = t[m] - a
    out[m] += (0.05 * np.sin(2 * np.pi * f * tt) * np.exp(-tt * 4))[:, None]
# Footsteps: contact when |sin(phase)| peaks, phase from the same scroll curve as the video
WALK, S0, S1, STRIDE = 9, 228, 262, 168.75
def scroll(fr):
    if fr <= S0: return WALK * fr
    d = min(fr - S0, S1 - S0); return WALK * S0 + WALK * (d - d * d / (2 * (S1 - S0)))
frames = np.arange(0, 270, 0.05)
ph = np.array([scroll(f) for f in frames]) / STRIDE * 2 * np.pi
k = np.floor((ph - np.pi / 2) / np.pi)
steps = frames[1:][np.diff(k) > 0] / FPS
for i, st in enumerate(steps):
    n = int(0.12 * SR); i0 = int(st * SR); tt = np.arange(n) / SR
    click = band(rng.standard_normal(n), 300, 3000) * np.exp(-tt * 60)
    thump = np.sin(2 * np.pi * 90 * tt) * np.exp(-tt * 35)
    vol = 0.22 if st < 7.6 else 0.15
    s = vol * (0.5 * click + thump)
    end = min(N, i0 + n); side = i % 2
    out[i0:end, side] += s[: end - i0]; out[i0:end, 1 - side] += 0.7 * s[: end - i0]
print("steps:", len(steps), "last at", round(steps[-1], 2), file=sys.stderr)
# Fades
fade = np.clip(np.minimum(t / 0.4, (DUR - t) / 0.6), 0, 1)
out *= fade[:, None]; out /= np.abs(out).max() / 0.6
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype("<i2").tobytes())
