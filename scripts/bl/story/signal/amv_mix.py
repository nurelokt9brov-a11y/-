"""python3 amv_mix.py <out.wav> : own music for the fast cut: single blows and a lone bell first, then the drop (98 beats a minute, bell line, torn bass, kick, clap, hats), one last blow and silence"""
import sys, subprocess, numpy as np
from mighty import Mighty, SR, band, lim, loud
from real import Real
B = .61224; END = 28.9; N = int(END * SR); fx = np.zeros((N, 2)); M = Mighty(fx); X = Real(M); mus = np.zeros((N, 2)); bass = np.zeros(N); rng = np.random.default_rng(4); DROP = 16 * B; LAST = 27.80


def put(o, a, x, g, pan=0):
    i = int(a * SR); x = x[:max(0, len(o) - i)]
    if o.ndim == 1: o[i:i + len(x)] += x * g
    else: o[i:i + len(x)] += (x * g)[:, None] * np.array([1 - max(0, pan), 1 + min(0, pan)])


def bell(f, d=.42):
    """two square tones a crooked fifth apart, struck"""
    u = np.arange(int(d * SR)) / SR; sq = lambda q: sum(np.sin(2 * np.pi * q * k * u) / k for k in (1, 3, 5, 7) if q * k < 15000); x = (sq(f) + .8 * sq(f * 1.504)) * (np.exp(-u * 26) * .6 + np.exp(-u * 8) * .5) * np.clip(u / .0015, 0, 1) * np.clip((d - u) / .03, 0, 1); return np.tanh(x * 1.6)


def kick(d=.34): u = np.arange(int(d * SR)) / SR; return np.tanh(3.2 * np.sin(2 * np.pi * (46 * u + 150 / 34 * (1 - np.exp(-u * 34)))) * np.exp(-u * 9)) * np.clip((d - u) / .04, 0, 1)
def low(f, d, f1=None): u = np.arange(int(d * SR)) / SR; q = f * (1 if f1 is None else (f1 / f) ** np.clip(u / d, 0, 1)); return np.tanh(4.5 * np.sin(2 * np.pi * np.cumsum(q * np.ones(len(u))) / SR) * np.exp(-u * 1.3)) * np.clip(u / .004, 0, 1) * np.clip((d - u) / .03, 0, 1)
def clap(): u = np.arange(int(.22 * SR)) / SR; return band(rng.normal(size=len(u)), 900, 7000) * (sum(np.exp(-np.abs(u - q) * 260) for q in (0, .011, .021)) + np.exp(-u * 22) * .7)
def hat(d=.05): u = np.arange(int(d * SR)) / SR; return band(rng.normal(size=len(u)), 7000, 16000) * np.exp(-u * 70)


hz = lambda n: 440 * 2 ** ((n - 69) / 12)
# the bell line, in eighths of a beat pair: (step of 32, note); F sharp minor with a flat second, written for this cut
LINE = [(0, 66), (3, 66), (6, 69), (8, 67), (11, 66), (14, 61), (16, 66), (19, 66), (22, 72), (24, 71), (27, 69), (30, 67)]
ALT = [(0, 66), (3, 66), (6, 69), (8, 67), (11, 66), (14, 61), (16, 64), (18, 66), (20, 69), (22, 73), (24, 72), (26, 69), (28, 67), (30, 65)]
ST = B / 4; PH = 8 * B                                                          # 32 steps = 8 beats
for a, n in ((1.5, 66), (2.0, 69), (2.3, 67), (3.42, 66), (4.0, 69), (4.3, 72), (4.6, 71), (5.8, 66), (6.4, 61), (6.9, 69), (7.2, 67)): x = bell(hz(n), .5); put(mus, a, x, .20); [put(mus, a + .23 * k, x, .20 * .42 ** k, (-.6, .6)[k % 2]) for k in (1, 2, 3)]
t = DROP; k = 0
while t < LAST - .01:
    for s, n in (LINE if k % 2 == 0 else ALT):
        if t + s * ST < LAST - .02:
            put(mus, t + s * ST, bell(hz(n)), .30, .15); put(mus, t + s * ST, bell(hz(n + 12), .25), .07, -.5)
    for s in range(0, 32):
        a = t + s * ST
        if a >= LAST - .02: break
        q = s % 16
        if q in (0, 3, 6, 10, 13): put(bass, a, kick(), .95)
        if q in (4, 12): put(mus, a, clap(), .60)
        if s % 2 == 0 or q in (7, 15): put(mus, a, hat(), .34, .4 if s % 4 else -.4)
    for s, n, d, e in ((0, 30, 6, None), (6, 30, 4, 33), (10, 29, 6, None), (16, 30, 6, None), (22, 25, 4, 30), (26, 28, 6, 23)):
        if t + s * ST < LAST - .1: put(bass, t + s * ST, low(hz(n), min(d * ST, LAST - t - s * ST), e and hz(e)), .62)
    t += PH; k += 1
# what comes before the drop: a growl that swells, and a held breath
u = np.arange(int(1.55 * SR)) / SR; w = band(rng.normal(size=len(u)), 300, 6000) * (u / u[-1]) ** 3; put(mus, DROP - 1.62, w, .35)
def hit(a, g=1.0, size=1.2): X.punch(a, g, size, ("hit24", "hit36", "hit34"), sub=.9, tail=1.2); X.boulder(a + .01, .6 * g, .55); put(bass, a, low(hz(30), .5, hz(22)), .9 * g)
[hit(a, g, z) for a, g, z in ((.02, 1.0, 1.2), (4 * B, 1.0, 1.2), (8 * B, 1.1, 1.6), (12 * B, 1.0, 1.7), (13 * B, .9, 1.2), (14 * B, .9, 1.1), (DROP, 1.3, 1.4), (LAST, 1.4, 1.8))]
[X.punch(a * B, .55, 1.0, h, sub=.2, tail=.6) for a, h in ((20, ("hit35", "hit21", "hit22")), (24, ("hit24", "hit36", "hit34")), (25, ("hit19", "hit37", "hit25")), (26, ("hit24", "hit36", "hit34")), (27, ("hit35", "hit02", "hit22")), (30.8, ("hit24", "hit36", "hit34")), (32, ("hit19", "hit37", "hit25")), (33, ("hit35", "hit21", "hit22")), (36, ("hit24", "hit36", "hit34")))]
[X.split(a * B, .5, .6, p) for a, p in ((18.5, .3), (21, -.3), (22, .3), (23, -.3), (34, .2), (37, -.2))]; X.rocks(18.6 * B, .9, .5); X.rocks(37 * B, 1.3, .5); X.rocks(34 * B, 1.2, .45)
for a, d in ((1.0, 1.4), (4.3, .6), (8 * B, .55), (15 * B, .55), (28 * B, 1.1), (LAST, .5)):           # electricity: short torn crackles
    for _ in range(int(d * 26)): q = int(rng.uniform(.004, .03) * SR); put(mus, a + rng.uniform(0, d), band(np.sign(np.sin(2 * np.pi * rng.uniform(60, 190) * np.arange(q) / SR)) * rng.normal(size=q), 1500, 11000) * np.hanning(q), .30, rng.uniform(-.7, .7))
bell_end = bell(hz(66), 1.0); [put(mus, LAST + .25 * k_, bell_end, .22 * .45 ** k_) for k_ in range(4)]
fx = X.M.out; send = X.M.send; T = np.arange(N) / SR; x = mus * 1.55 + bass[:, None] * .62 + fx * .85 + send * .10; x = np.stack([x[:, c] + band(x[:, c], 1500, 16000, 2) * 1.3 for c in (0, 1)], 1)
x[(T > 18 * B) & (T < 18.5 * B)] *= .10; x[(T > DROP - .10) & (T < DROP)] *= .02                                        # the black picture: almost nothing
on = (T >= DROP) & (T < LAST); x = np.tanh(x * np.where(on, 1.7, 1.25)[:, None]); x *= np.clip((END - T) / .45, 0, 1)[:, None]
for _ in range(3): x = lim(x * 10 ** ((-9 - loud(x)) / 20), .84)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", "-", sys.argv[1]], input=x.astype(np.float32).tobytes(), check=True); print("loud", loud(x), "peak", np.abs(x).max())
for a, c in ((0, 2.4), (2.45, 4.9), (4.9, 7.3), (7.35, 9.6), (DROP, 18), (18, LAST), (LAST, END)): m = x[int(a * SR):int(c * SR)].mean(1); f = np.abs(np.fft.rfft(m)) ** 2; q = np.fft.rfftfreq(len(m), 1 / SR); s = lambda l, h: 10 * np.log10(f[(q >= l) & (q < h)].sum() / f.sum() + 1e-9); print("%.1f-%.1f rms %.1f low %.0f mid %.0f high %.0f" % (a, c, 20 * np.log10(np.sqrt((m ** 2).mean())), s(20, 120), s(120, 2000), s(2000, 16000)))
