"""Sound effects for a film. All sounds are free (CC0) and come from the sounds folder. Every level is set against the voice, so effects always sit under it.
Write work/my_sfx.py like this, then run it from the engine folder:

    import sys; sys.path.insert(0, 'tools'); from sfx import *
    start('public/vo.wav')                                 # or start(None, seconds) when there is no voice
    place(0, 7.6, 'chirping_birds_2', -24, 'Garden birds')      # soft bed from 0 s to 7.6 s
    hit(4.3, 'whoosh-fast-soft', -15, 'Door swings')            # one sound at one moment
    steps(1.0, 2.6, 'wood', -16, 'Footsteps')                   # wood, snow, gravel
    knock([12.3, 12.6], 'Knock knock')
    door_open(13.0); door_shut(15.2); bell(20.0)
    silence(30.2, 32.0)                                    # total silence before a big moment
    finish()                                               # -> public/sfx.wav, out/Voice_and_SFX.mp3, out/SFX_timeline.html

dB guide: big story hit -3..-8, normal action -10..-14, small detail -15..-20, bed -20..-32."""
import numpy as np, subprocess, glob, os, json, base64
from scipy.signal import butter, sosfilt
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); SR = 48000; w = SR // 10
os.makedirs('work', exist_ok=True)
FILES = json.load(open('sounds/index.json')); _t = {}; _c = {}; LOG = []; used = {}; quiet = []
def names(word=''): return sorted(n for n in FILES if word in n)
def _dec(p, ch): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(np.float64)
def load(f):
    if f not in _c:
        if f not in FILES and not os.path.exists(f): raise SystemExit(f'No sound called "{f}". Close: {names(f.split("-")[0].split("_")[0])[:12]}')
        if f in FILES:   # many sounds share one track: [track, first sample, length]
            c, a, n = FILES[f]
            if c not in _t: _t[c] = _dec(f'sounds/{c}.ogg', 2).reshape(-1, 2)
            _c[f] = _t[c][a:a + n].copy()
        else: _c[f] = _dec(f, 2).reshape(-1, 2)
    return _c[f]
def strms(m): c = np.cumsum(np.r_[0, m * m]); return np.sqrt(np.maximum(0, (c[w:] - c[:-w]) / w)) if len(m) > w else np.array([np.sqrt((m * m).mean() + 1e-12)])
def start(vo='public/vo.wav', seconds=None):
    global V, N, VO, sfx, bed
    VO = _dec(vo, 1) if vo else np.zeros(int(seconds * SR)); N = len(VO); r = strms(VO); V = float(np.sqrt((r[r > r.max() * .1] ** 2).mean())) if vo else .1; sfx = np.zeros((N, 2)); bed = np.zeros((N, 2))
def flt(a, lo=None, hi=None):
    if hi: a = sosfilt(butter(2, hi, 'low', fs=SR, output='sos'), a, axis=0)
    if lo: a = sosfilt(butter(2, lo, 'high', fs=SR, output='sos'), a, axis=0)
    return a
def cut(f, a=0, b=None, pitch=1, lo=60, hi=None, fi=.004, fo=.06):
    x = load(f)[int(a * SR):None if b is None else int(b * SR)].copy()
    if pitch != 1: n = int(len(x) / pitch); t = np.arange(n) * pitch; i = np.minimum(t.astype(int), len(x) - 2); u = (t - i)[:, None]; x = x[i] * (1 - u) + x[i + 1] * u
    x = flt(x, lo, hi); A, B = max(1, int(fi * SR)), max(1, min(int(fo * SR), len(x) // 2)); x[:A] *= np.linspace(0, 1, A)[:, None]; x[-B:] *= np.linspace(1, 0, B)[:, None]; return x
def hit(T, f, g=-12, name=None, pan=0, **k):   # a, b: use only this part of the file. pitch, lo, hi (Hz), fi, fo (fades)
    x = cut(f, **k); x *= V * 10 ** (g / 20) / (strms(np.abs(x).max(axis=1)).max() + 1e-9); s = int(T * SR)
    if name: LOG.append([T, len(x) / SR, name, f, x.copy()])
    if s < 0: x = x[-s:]; s = 0
    n = min(len(x), N - s); used[f] = used.get(f, 0) + 1
    if n > 0: sfx[s:s + n] += x[:n] * [1 - max(0, pan) * .5, 1 + min(0, pan) * .5]
def place(T0, T1, f, g=-24, name=None, a=0, b=None, fi=.12, fo=.12, hi=None, lo=70, env=None):   # env: [(second, dB), ...] to rise and fall
    x = cut(f, a, b, hi=hi, lo=lo, fi=.001, fo=.001); X = min(int(.6 * SR), len(x) // 3); n = int((min(T1, N / SR) - T0) * SR); y = np.zeros((n + 2 * len(x) + X, 2)); p = 0; ra = np.sqrt(np.linspace(0, 1, X))[:, None]; z = x.copy(); z[:X] *= ra; z[-X:] *= ra[::-1]
    while p < n + X: y[p:p + len(z)] += z; p += len(z) - X
    y = y[X:X + n]; y *= V * 10 ** (g / 20) / (np.sqrt((x.mean(1) ** 2).mean()) + 1e-9); A, B = max(1, int(fi * SR)), max(1, int(fo * SR)); y[:A] *= np.linspace(0, 1, A)[:len(y), None]; y[-B:] *= np.linspace(1, 0, B)[-len(y):, None]
    if env: t = T0 + np.arange(n) / SR; y *= (10 ** (np.interp(t, *zip(*env)) / 20))[:, None]
    s = int(T0 * SR); bed[s:s + n] += y; used[f] = used.get(f, 0) + 1
    if name: LOG.append([T0, T1 - T0, name, f, y[:4 * SR].copy()])
STEP = {'wood': [('footsteps_2', .33, .55), ('footsteps_2', 2.33, 2.58), ('footsteps_2', 2.9, 3.1), ('footsteps_2', 1.7, 1.95)], 'snow': [('footsteps_5', .2, .5), ('footsteps_5', 1.15, 1.4), ('footsteps_5', 1.52, 1.8), ('footsteps_5', 2.45, 2.8), ('footsteps_5', 4.38, 4.62)], 'gravel': [('footsteps_1', .4, .62), ('footsteps_1', 1.38, 1.62), ('footsteps_1', 2.83, 3.05), ('footsteps_1', 3.68, 3.95)]}
def steps(T0, T1, ground='wood', g=-16, name='Footsteps', dt=.4, **k):   # dt: .4 walking, .22 running
    t = T0; i = 0
    while t < T1: f, a, b = STEP[ground][i % len(STEP[ground])]; hit(t, f, g - i % 2, name if i == 0 else None, a=a, b=b, pitch=1 + .05 * ((i * 7) % 3 - 1), **k); t += dt; i += 1
KNOCK = {'door': [('door_wood_knock_7', .48, .72), ('door_wood_knock_7', .98, 1.2), ('door_wood_knock_7', 1.46, 1.72)], 'heavy': [('door_wood_knock_8', .02, .24), ('door_wood_knock_8', .5, .7), ('door_wood_knock_8', .98, 1.18)], 'soft': [('door_wood_knock_6', .14, .36), ('door_wood_knock_6', .38, .6), ('door_wood_knock_6', .63, .86)]}
def knock(times, name='Knocks', kind='door', g=-6, pitch=1, hi=None):
    for i, t in enumerate(times): f, a, b = KNOCK[kind][i % 3]; hit(t - .012, f, g, name if i == 0 else None, a=a, b=b, pitch=pitch * (1 + .03 * (i % 2)), hi=hi, fo=.05)
def door_open(T, g=-17, name='Door opens'):
    i = sum(1 for l in LOG if l[2].startswith('Door')); hit(T - .06, ['mechanical-latch-light', 'mechanical-lock-light', 'click-latch-soft'][i % 3], g + 3, name); f, a, b, p = [('door_wood_creaks_5', 0, .95, 1), ('door_wood_creaks_1', .75, 1.5, 1.05), ('door_wood_creaks_3', 1.5, 2.5, 1.1)][i % 3]; hit(T, f, g, a=a, b=b, pitch=p, hi=5200, fi=.05, fo=.2)
def door_shut(T, g=-8, name='Door shuts'): hit(T, 'impact-medium-firm', g, name, hi=2600); hit(T + .03, 'mechanical-latch-heavy', g - 6)
def bell(T, g=-10, name='Midnight bell'): hit(T, 'church_bells_3', g, name, a=1.55, b=4.6, fo=1.8)
def gavel(T, g=-5, name='Gavel'): hit(T - .01, 'door_wood_knock_8', g, name, a=.02, b=.24, pitch=1.25); hit(T, 'impact-medium-firm', g - 6, hi=2500)
def bleat(T, g=-13, name='Goat bleats', young=True): hit(T, 'sheep_1', g, name, a=.78, b=1.62, pitch=1.38 if young else .95, lo=220, hi=6000, fo=.12)
def baby_cry(T, g=-11, name='Baby cries'): hit(T, 'crying_baby_2', g, name, a=.52, b=1.24, hi=6500, fi=.03, fo=.08)
def thunder(T, g=-11, name='Thunder'): hit(T, 'thunderstorm_4', g, name, a=.82, b=3.8, lo=35, fo=1.5)
def silence(a, b): quiet.append((a, b))
def finish(gain=1.0, title='Sound effects'):
    os.makedirs('out', exist_ok=True); k = SR // 5; c = np.cumsum(np.r_[np.zeros(k), np.abs(VO)]); e = (c[k:] - c[:-k]) / k; e = np.roll(e, -k // 2); sp = np.clip(e / (V * .25), 0, 1) if VO.any() else np.zeros(N); k = SR // 6; c = np.cumsum(np.r_[np.zeros(k), sp]); sp = np.roll((c[k:] - c[:-k]) / k, -k // 2)[:N]
    out = (bed * (10 ** (-4 * sp / 20))[:, None] + sfx * (10 ** (-1.5 * sp / 20))[:, None]) * 1.26 * gain
    for a, b in quiet: q0, q1, q2 = int((a - .3) * SR), int(a * SR), int(b * SR); q0 = max(0, q0); out[q0:q1] *= np.linspace(1, 0, q1 - q0)[:, None]; out[q1:q2] = 0
    pk = np.abs(np.stack([VO, VO], 1) + out).max(); g = min(1, .97 / pk); out *= g; m = np.stack([VO, VO], 1) * g + out
    sv = lambda p, x, *o: subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', *o, p], input=x.astype(np.float32).tobytes(), check=True)
    sv('public/sfx.wav', out, '-c:a', 'pcm_s16le'); sv('out/Voice_and_SFX.mp3', m, '-b:a', '192k'); act = sp > .5
    db = lambda x: 20 * np.log10(V / (np.sqrt((x ** 2).mean()) + 1e-9)) if len(x) else 0
    print(f'{len(used)} different sounds, {len(LOG)} named cues. Effects sit {db(out[act]):.0f} dB under the voice while it speaks (aim for 14 to 20). Peak {20*np.log10(np.abs(m).max()+1e-9):.1f} dB')
    many = [f'{a} x{b}' for a, b in used.items() if b > 14 and not a.startswith('foot')]; print('Repeats a lot, consider variety:', ', '.join(many)) if many else None
    T = json.load(open('work/timing.json')) if os.path.exists('work/timing.json') else []; rows = []
    for t, d, n, f, x in sorted(LOG, key=lambda l: l[0]):
        y = x[:int(4 * SR)] / (np.abs(x).max() + 1e-9) * .5; mp = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-ac', '1', '-b:a', '64k', '-f', 'mp3', '-'], input=y.astype(np.float32).tobytes(), capture_output=True).stdout; line = next((s for a, b, s in T if a - .4 <= t <= b + .4), ''); rows.append((max(0, t), d, n, line.replace('<', '&lt;'), base64.b64encode(mp).decode()))
    vb = base64.b64encode(open('out/Voice_and_SFX.mp3', 'rb').read()).decode()
    open('out/SFX_timeline.html', 'w').write('<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width"><title>' + title + '</title><style>body{font:16px/1.4 system-ui;background:#fff8ec;color:#2c0c72;max-width:820px;margin:0 auto;padding:20px}h1{font-size:24px}audio{width:100%}button{display:grid;grid-template-columns:64px 1fr;gap:10px;width:100%;text-align:left;border:0;border-radius:12px;background:#fff;color:inherit;font:inherit;padding:10px 14px;margin:7px 0;cursor:pointer}button:hover,button.on{background:#ffe9a8}b{color:#c2321d}small{color:#6b5a86;display:block}</style><h1>' + title + '</h1><p>Tap a row to hear that sound alone (played louder than in the film). The player has the real mix with the voice.</p><audio id=m controls src="data:audio/mp3;base64,' + vb + '"></audio>' + ''.join(f'<button data-a="{a}"><b>{int(t//60)}:{t%60:04.1f}</b><span>{n}<small>{l}</small></span></button>' for t, d, n, l, a in rows) + '<script>let p;document.querySelectorAll("button").forEach(b=>b.onclick=()=>{p&&p.pause();document.querySelectorAll(".on").forEach(x=>x.classList.remove("on"));b.classList.add("on");p=new Audio("data:audio/mp3;base64,"+b.dataset.a);p.onended=()=>b.classList.remove("on");p.play()})</script>')
    print('public/sfx.wav, out/Voice_and_SFX.mp3, out/SFX_timeline.html')
