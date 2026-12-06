# Whisper (faster-whisper) -> SRT, one cue per sentence using word timestamps.
import sys
from faster_whisper import WhisperModel
m = WhisperModel("small", device="cpu", compute_type="int8")
segs, _ = m.transcribe(sys.argv[1], language="ru", beam_size=5, vad_filter=True,
                       word_timestamps=True, initial_prompt="Стикворлд — мультфильм про человечка.")
words = [w for s in segs for w in s.words]
cues, cur = [], []
for w in words:
    cur.append(w)
    if w.word.strip()[-1:] in ".!?":
        cues.append(cur); cur = []
if cur: cues.append(cur)
def ts(x):
    h, r = divmod(x, 3600); mm, s = divmod(r, 60)
    ms = int(round(x * 1000)) % 1000
    return f"{int(h):02}:{int(mm):02}:{int(s):02},{ms:03}"
with open(sys.argv[2], "w") as f:
    for i, c in enumerate(cues, 1):
        text = "".join(w.word for w in c).strip()
        a, b = c[0].start, c[-1].end + 0.25
        if i < len(cues): b = min(b, cues[i][0].start - 0.02)
        f.write(f"{i}\n{ts(a)} --> {ts(b)}\n{text}\n\n")
        print(f"{a:5.2f}-{b:5.2f} {text}")
