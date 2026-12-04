"""Cut the two narration takes down to <=60 s: keep chosen phrases, shrink pauses.
usage: mystery_cut.py vo1.wav w1.json vo2.wav w2.json out.wav"""
import json, subprocess, sys
import numpy as np

SR = 48000
def load(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()

a1, a2 = load(sys.argv[1]), load(sys.argv[3])
w1, w2 = json.load(open(sys.argv[2])), json.load(open(sys.argv[4]))
norm = lambda s: "".join(ch for ch in s.lower() if ch.isalnum())

def quietest(audio, a, b):
    # time of the quietest 10 ms frame in [a, b]
    hop = int(0.01 * SR)
    a = min(a, b - 0.04)
    i0, i1 = int(a * SR), int(b * SR)
    seg = audio[i0:i1]
    n = max(1, len(seg) // hop)
    rms = np.sqrt(np.mean(seg[: n * hop].reshape(n, hop) ** 2, axis=1))
    return a + (int(np.argmin(rms)) + 0.5) * 0.01

def phrase(words, text, after=0.0, audio=None):
    toks = [norm(t) for t in text.split()]
    for i in range(len(words)):
        if words[i]["s"] < after: continue
        if [norm(w["w"]) for w in words[i:i + len(toks)]] == toks:
            nxt = words[i + len(toks)]["s"] if i + len(toks) < len(words) else words[i + len(toks) - 1]["e"] + 0.3
            prv = words[i - 1]["e"] if i > 0 else 0.0
            e = words[i + len(toks) - 1]["e"]
            st = quietest(audio, max(prv + 0.02, words[i]["s"] - 0.35), words[i]["s"] - 0.01) if i > 0 else 0.0
            en = quietest(audio, e - 0.06, max(e + 0.05, min(nxt + 0.08, e + 0.45)))
            return st, en
    raise SystemExit(f"not found: {text}")

P1 = [
    "Ships, planes, even entire colonies, gone without a trace.",
    "One, Roanoke, 1590.", "one word carved into a post, Croatoan.",
    "Two, the Mary Celeste, 1872.", "The crew, gone.",
    "Three, the Franklin Expedition.", "Two ships and 129 men disappeared into the Arctic ice.",
    "Four, Flannan Isles, 1900.", "Three lighthouse keepers vanished.",
    "Five, SS Waratah, 1909.", "Not a single piece was ever found.",
]
P2 = [
    "6. USS Cyclops, 1918,", "306 people vanished",
    "7. Percy Fawcett, 1925,", "He walked into the Amazon to find a lost city and never came back.",
    "8. Amelia Earhart, 1937,", "Her last radio message came over the Pacific.",
    "9. Flight 19, 1945,", "Five bombers vanished over the Bermuda Triangle.",
    "10. Flight MH370, 2014,", "A modern jet with 239 people on board.", "And still, no answer.",
    "Follow for more!",
]

def squeeze(x, maxgap=0.13):
    # shorten internal silences longer than maxgap
    hop = int(0.01 * SR)
    n = len(x) // hop
    rms = np.sqrt(np.mean(x[: n * hop].reshape(n, hop) ** 2, axis=1) + 1e-12)
    quiet = rms < max(0.012, rms.max() * 0.04)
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

def fade(x, ms=12):
    k = int(SR * ms / 1000)
    x = x.copy(); x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k)
    return x

parts, after = [], 0.0
for words, audio, lst in ((w1, a1, P1), (w2, a2, P2)):
    after = 0.0
    for text in lst:
        s, e = phrase(words, text, after, audio)
        after = s + 0.01
        seg = fade(squeeze(audio[int(s * SR): int(e * SR)]))
        gap = 0.22 if text[0].isdigit() or text.split()[0] in ("One,", "Two,", "Three,", "Four,", "Five,", "Follow") else 0.12
        parts += [np.zeros(int(gap * SR), np.float32), seg]
y = np.concatenate(parts + [np.zeros(int(0.5 * SR), np.float32)])
TEMPO = 1.1
print("duration %.2f s" % (len(y) / SR / TEMPO))
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", f"atempo={TEMPO}", sys.argv[5]], input=y.astype(np.float32).tobytes(), check=True)
