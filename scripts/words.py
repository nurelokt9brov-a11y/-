"""faster-whisper -> JSON list of words with start/end seconds (for captions and shot timing).
usage: words.py <audio> <out.json> [language]"""
import json, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel

# decode with ffmpeg (avoids PyAV version mismatches)
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True, check=True).stdout
audio = np.frombuffer(raw, np.float32)
m = WhisperModel("small", device="cpu", compute_type="int8")
segs, _ = m.transcribe(audio, language=sys.argv[3] if len(sys.argv) > 3 else "en",
                       beam_size=5, word_timestamps=True, vad_filter=False,
                       initial_prompt=sys.argv[4] if len(sys.argv) > 4 else "Hanoi, 1902. Rat tails, rat catchers, rat farms.")
words = [dict(w=w.word.strip(), s=round(w.start, 3), e=round(w.end, 3)) for s in segs for w in s.words]
json.dump(words, open(sys.argv[2], "w"), indent=0)
print(len(words), "words")
print(" ".join(f"{w['w']}@{w['s']}" for w in words))
