"""Word start times for a voice mp3 (faster-whisper base, int8) -> .words.txt
Usage: python3 scripts/voice_words.py <in.mp3> <out.words.txt> <lang> "<header>"
"""
import subprocess, sys
import numpy as np
from faster_whisper import WhisperModel

src, out, lang, head = sys.argv[1:5]
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                     capture_output=True, check=True).stdout
audio = np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0
segs, _ = WhisperModel("base", compute_type="int8").transcribe(audio, language=lang, word_timestamps=True)
with open(out, "w") as f:
    f.write("# %s\n" % head)
    for s in segs:
        f.write(" ".join("%s@%.2f" % (w.word.strip().strip(".,!?…:;—"), w.start) for w in s.words if w.word.strip(".,!?…:;— ")) + "\n")
print(open(out).read())
