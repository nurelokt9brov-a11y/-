"""Join both narration takes in full (long version), trimming only over-long pauses.
usage: mystery_join.py vo1.wav vo2.wav out.wav"""
import subprocess, sys
import numpy as np

SR = 48000
def load(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()

def squeeze(x, maxgap=0.5):
    hop = int(0.01 * SR)
    n = len(x) // hop
    rms = np.sqrt(np.mean(x[: n * hop].reshape(n, hop) ** 2, axis=1) + 1e-12)
    quiet = rms < max(0.01, rms.max() * 0.03)
    out, i = [], 0
    while i < n:
        j = i
        while j < n and quiet[j] == quiet[i]: j += 1
        seg = x[i * hop: j * hop]
        if quiet[i] and (j - i) * hop > maxgap * SR:
            k = int(maxgap * SR / 2)
            seg = np.concatenate([seg[:k], seg[-k:]])
        out.append(seg); i = j
    out.append(x[n * hop:])
    return np.concatenate(out)

a, b = squeeze(load(sys.argv[1])), squeeze(load(sys.argv[2]))
y = np.concatenate([a, np.zeros(int(0.35 * SR), np.float32), b, np.zeros(int(0.6 * SR), np.float32)])
print("part2 at %.2f s, total %.2f s" % ((len(a) / SR) + 0.35, len(y) / SR))
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "pcm_s16le", sys.argv[3]], input=y.astype(np.float32).tobytes(), check=True)
