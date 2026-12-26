"""recorded sounds laid under the pictures: fists (CC0, independent.nu), falling rock and boulders (CC0, opengameart: StarNinjas), earth, wind. Slower play = a bigger thing. No clicks, no shots: everything above 4 kHz is taken off a blow and its front is rounded"""
import os, subprocess, numpy as np
from mighty import SR, T, band
PK = os.environ.get("SPX", "/tmp/claude-0/-home-user--/1bb77a2a-702e-5f3f-b250-c3f3a3fcc492/scratchpad") + "/sfx/pk/"; C = {}


def rec(n):
    if n not in C:
        f = next(PK + q for q in sorted(os.listdir(PK)) if q.startswith(n + ".") or q == n); C[n] = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(float)
    return C[n]


def slow(x, k):
    m = int(len(x) / k); i = np.arange(m) * k; return np.stack([np.interp(i, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1)


class Real:
    def __init__(s, M): s.M = M

    def play(s, n, a, g, rate=1.0, lo=20, hi=15000, peak=False, pan=0, start=0, dur=None, fin=.004, fout=.05, hall=.25, soft=0):
        """peak=True: the loudest moment falls on second a"""
        x = slow(rec(n)[int(start * SR):], rate); x = np.stack([band(x[:, c], lo, hi) for c in (0, 1)], 1)
        if peak:
            e = np.convolve((x ** 2).sum(1), np.ones(240) / 240, "same"); p = int(e.argmax()); on = max(0, p - int(.05 * SR)); q = np.nonzero(e[on:p + 1] > e[p] * .06)[0]; b = on + (int(q[0]) if len(q) else 0); x = x[b:]
        if dur: x = x[:int(dur * SR)]
        u = np.arange(len(x)) / SR; x = x * (np.clip(u / fin, 0, 1) * np.clip((u[-1] - u) / fout, 0, 1))[:, None]; x[:, 0] *= 1 - max(0, pan); x[:, 1] *= 1 + min(0, pan)
        if soft: x = np.tanh(x / np.abs(x).max() * soft)
        s.M.lay(a, x, g, hall)

    def punch(s, a, g=1.0, size=1.0, which=("hit24", "hit36", "hit34"), pan=0, sub=.5, tail=.7):
        """knuckles into something that does not give way: the smack, the body behind it, the weight under it"""
        s.play(which[0], a, .85 * g, .95 / size ** .3, 45, 3200, True, pan, fin=.003, soft=1.6); s.play(which[1], a + .003, .80 * g, .70 / size ** .5, 30, 1500, True, pan, fin=.003, soft=2.0); s.play(which[2], a + .006, .85 * g, .48 / size ** .6, 25, 700, True, fin=.004, soft=2.2, hall=.4)
        if sub: u = T(tail); f = 34 + 38 * np.exp(-u * 9); s.M.lay(a + .004, np.tanh(1.8 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.minimum(1, u / .008) * np.exp(-u * 4 / tail) * np.clip((tail - u) / .1, 0, 1), sub * g, .1)

    def rocks(s, a, d, g, rate=.8, hi=2600, pan=0, start=.3, fin=.05): s.play("cave_in_-_starninjas_0", a, g, rate, 60, hi, False, pan, start, d, fin, min(.6, d * .4), .35)

    def boulder(s, a, g, rate=.7, pan=0): s.play("boulder_drop_0", a, g, rate, 25, 1800, True, pan, fin=.004, hall=.4, soft=1.4)

    def split(s, a, g, rate=.6, pan=0): s.play("rock_break_0", a, g, rate, 60, 2400, True, pan, fin=.003, hall=.35)
