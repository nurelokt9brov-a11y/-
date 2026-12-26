"""Joins voice/1..8.mp3 into engine/public/vo.wav with short pauses. Writes voice/timing.json ([start, end, text]) for film.js.
Needs engine/work/timingN.json (tools/studio.py timing). Voice speed is never changed."""
import json, subprocess, numpy as np, wave, os
H = os.path.dirname(os.path.abspath(__file__)); SR = 48000
def load(i):
    r = subprocess.run(['ffmpeg','-v','error','-i',f'{H}/voice/{i}.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout
    return np.frombuffer(r, np.float32)
A = {i: load(i) for i in range(1, 9)}; T = {i: json.load(open(f'{H}/engine/work/timing{i}.json')) for i in A}
seq = [(i, a, b, s) for i in T for a, b, s in T[i]]
pick = lambda i, k: next((i, a, b, s) for a, b, s in T[i] if s.startswith(k))
out = []
for q in seq:
    out.append(q)
    if q[0] == 8 and q[3].startswith('She says,') and q[1] > 20: out.append(pick(7, 'Click'))
    if q[0] == 8 and q[3].startswith('Mama stops'): out.append(pick(1, 'Did you brush'))
LONG = {'One small shoe': .75, 'Pip is inside': .6, "And then it's quiet": .7, 'Is it later': .7, 'There should be': .8, 'I was tired': .65, 'Give me two': .8, 'You put down the phone': .55}  # pause BEFORE the line
aud = []; tim = []; t = 0.0; prev = None
for i, a, b, s in out:
    if prev:
        raw = a - prev[2] if prev[0] == i and a >= prev[2] else .6
        gap = next((v for k, v in LONG.items() if s.startswith(k)), min(raw, .3 if raw < .55 else .44))
        aud.append(np.zeros(int(gap * SR), np.float32)); t = sum(map(len, aud)) / SR
    pa, pb = .03, .07; x = A[i][int(max(0, a - pa) * SR):int((b + pb) * SR)].copy(); f = int(.012 * SR); x[:f] *= np.linspace(0, 1, f); x[-f * 3:] *= np.linspace(1, 0, f * 3)
    tim.append([round(t + min(pa, a), 2), round(t + len(x) / SR - pb, 2), s]); aud.append(x); prev = (i, a, b)
aud.append(np.zeros(SR, np.float32)); y = np.concatenate(aud)
os.makedirs(f'{H}/engine/public', exist_ok=True); w = wave.open(f'{H}/engine/work/raw.wav', 'wb'); w.setparams((1, 2, SR, 0, 'NONE', '')); w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
subprocess.run(['ffmpeg','-y','-v','error','-i',f'{H}/engine/work/raw.wav','-af','loudnorm=I=-16:TP=-1.5:LRA=11','-ar','48000',f'{H}/engine/public/vo.wav'],check=True)
json.dump(tim, open(f'{H}/voice/timing.json', 'w'), indent=0); print(len(y) / SR)
for a, b, s in tim: print(a, b, s)
