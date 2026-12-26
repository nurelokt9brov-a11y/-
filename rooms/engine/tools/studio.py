#!/usr/bin/env python3
"""One command per production step. Run from the engine folder.
  python3 tools/studio.py setup                       install what is missing
  python3 tools/studio.py timing VOICE.mp3 [SCRIPT.txt]   -> public/vo.wav + work/timing.json (never trims the voice)
  python3 tools/studio.py cast kobi mina grandma ...  -> out/cast_sheet.jpg
  python3 tools/studio.py look 0 12.5 40              -> out/look.jpg  (single moments, big)
  python3 tools/studio.py check [FPS]                 -> out/check_*.jpg (contact sheets of the whole film)
  python3 tools/studio.py board                       -> out/Storyboard.pdf + out/board_*.jpg
  python3 tools/studio.py preview                     -> out/Moving_storyboard.mp4 (12 fps, with voice)
  python3 tools/studio.py final                       -> out/FINAL.mp4 (full size, 24 fps)
  python3 tools/studio.py pack "Film Name"            -> out/Film_Name_HD_project.zip for the user's own Windows PC
Long renders stop by themselves after about 9 minutes and print MORE. Run the same command again: it continues where it stopped."""
import sys, os, json, base64, subprocess, time, glob, shutil, textwrap, hashlib, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); os.makedirs('out', exist_ok=True); os.makedirs('work', exist_ok=True)
BUDGET = float(os.environ.get('BUDGET', 540)); T0 = time.time()
run = lambda *a, **k: subprocess.run(list(a), check=True, **k)
def chrome():
    for p in [os.environ.get('BROWSER_EXE'), '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser', *glob.glob(os.path.expanduser('~/.cache/ms-playwright/chromium-*/chrome-linux*/chrome')), *glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome')]:
        if p and os.path.exists(p): return p
    return None
def setup():
    if not os.path.exists('node_modules/three'): run('npm', 'install', '--no-audit', '--no-fund')
    need = [m for m, i in (('playwright', 'playwright'), ('numpy', 'numpy'), ('scipy', 'scipy'), ('pillow', 'PIL')) if subprocess.run([sys.executable, '-c', f'import {i}'], capture_output=True).returncode]
    if need: run(sys.executable, '-m', 'pip', 'install', '--break-system-packages', '-q', *need)
    if not chrome(): subprocess.run([sys.executable, '-m', 'playwright', 'install', 'chromium'])
    if not chrome(): sys.exit('No Chrome found and it could not be installed. Give the user the project zip (pack) and let them render on their PC.')
def bundle():
    js = f'work/page.js'; run('node_modules/.bin/esbuild', 'tools/page.js', '--bundle', '--format=iife', '--outfile=' + js, '--log-level=error'); return js, hashlib.md5(open(js, 'rb').read()).hexdigest()[:10]
class Page:
    def __init__(s, js):
        from playwright.sync_api import sync_playwright
        s.p = sync_playwright().start(); s.b = s.p.chromium.launch(executable_path=chrome(), args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']); s.g = s.b.new_page()
        s.g.on('pageerror', lambda e: print('ERR', str(e)[:500], flush=True)); s.g.set_content('<canvas></canvas>'); s.g.add_script_tag(path=js)
    def ev(s, x): return s.g.evaluate(x)
    def close(s): s.b.close(); s.p.stop()
def jpg(d, path):
    if d.startswith('ERR'): print('PROBLEM', d, flush=True); return False
    open(path + '.tmp', 'wb').write(base64.b64decode(d.split(',')[1])); os.replace(path + '.tmp', path); return True
def info(js):
    p = Page(js); i = p.ev('info()'); p.close(); return i
def worker(js, folder, w, h, ss, budget, times):   # times: "name:time,name:time"
    p = Page(js); p.ev(f'go({w},{h},{ss})'); t0 = time.time(); n = 0
    for q in open(times).read().split(','):
        name, t = q.split(':'); f = f'{folder}/{name}.jpg'
        if os.path.exists(f): continue
        if time.time() - t0 > float(budget): break
        jpg(p.ev(f'fr({t},.94)'), f); n += 1
    p.close(); print(f'  {n} frames, {(time.time()-t0)/max(1,n):.2f} s each', flush=True)
def frames(js, folder, w, h, ss, items):   # returns True when every frame exists
    os.makedirs(folder, exist_ok=True); todo = [i for i in items if not os.path.exists(f'{folder}/{i[0]}.jpg')]
    if todo:
        k = min(max(1, min(4, (os.cpu_count() or 2))), len(todo)); size = (len(todo) + k - 1) // k; ps = []
        for j in range(k):
            part = todo[j * size:(j + 1) * size]
            if not part: continue
            f = f'work/part{j}.txt'; open(f, 'w').write(','.join(f'{a}:{b}' for a, b in part)); ps.append(subprocess.Popen([sys.executable, __file__, '_worker', js, folder, str(w), str(h), str(ss), str(BUDGET - (time.time() - T0)), f]))
        for q in ps: q.wait()
    left = [i for i in items if not os.path.exists(f'{folder}/{i[0]}.jpg')]
    if left: print(f'MORE: {len(items)-len(left)} of {len(items)} frames done. Run the same command again to continue.')
    return not left
def font(n, bold=1):
    from PIL import ImageFont
    for f in ([f'/usr/share/fonts/truetype/dejavu/DejaVuSans{"-Bold" if bold else ""}.ttf', f'/usr/share/fonts/truetype/liberation/LiberationSans-{"Bold" if bold else "Regular"}.ttf']):
        if os.path.exists(f): return ImageFont.truetype(f, n)
    return ImageFont.load_default(n)
INK, BG = '#2c0c72', '#fff8ec'
def small(i, w): r = i['H'] / i['W']; return w, int(round(w * r / 2) * 2)

def timing(vo, script=None):
    run('ffmpeg', '-y', '-v', 'error', '-i', vo, '-af', 'apad=pad_dur=1.0', '-ar', '48000', 'public/vo.wav'); run('ffmpeg', '-y', '-v', 'error', '-i', vo, '-ac', '1', '-ar', '16000', 'work/vo16.wav')
    out = []
    try:
        from faster_whisper import WhisperModel
        m = WhisperModel('small.en', compute_type='int8'); seg, _ = m.transcribe('work/vo16.wav', word_timestamps=True, vad_filter=False)
        for s in seg:
            cur = []
            for w in s.words:
                cur.append(w)
                if re.search(r'[.?!,:;]["\']?$', w.word.strip()): out.append([round(cur[0].start, 2), round(cur[-1].end, 2), ''.join(x.word for x in cur).strip()]); cur = []
            if cur: out.append([round(cur[0].start, 2), round(cur[-1].end, 2), ''.join(x.word for x in cur).strip()])
    except Exception as e:
        print('faster-whisper not usable here (', str(e)[:90], '), using sherpa-onnx from GitHub'); out = sherpa()
    json.dump(out, open('work/timing.json', 'w'), indent=0)
    for a, b, s in out: print(f'{a:7.2f} {b:7.2f}  {s}')
    if script:
        norm = lambda s: re.findall(r"[a-z0-9']+", s.lower()); have = set(norm(' '.join(x[2] for x in out))); print('\nLines of the script that may be missing or changed in the voice-over:'); bad = 0
        for l in open(script, encoding='utf-8').read().split('\n'):
            w = norm(l)
            if len(w) > 2 and sum(q in have for q in w) / len(w) < .6: print('  ?', l.strip()); bad += 1
        if not bad: print('  none')
def sherpa():
    try: import sherpa_onnx
    except ImportError: run(sys.executable, '-m', 'pip', 'install', '--break-system-packages', '-q', 'sherpa-onnx')
    import sherpa_onnx, numpy as np, wave
    d = os.environ.get('SHERPA_DIR') or 'work/sherpa-onnx-whisper-small.en'
    if not os.path.exists(d):
        n = 'sherpa-onnx-whisper-small.en.tar.bz2'; run('curl', '-sSLf', '-o', 'work/' + n, 'https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/' + n); run('tar', 'xjf', 'work/' + n, '-C', 'work')
    f = lambda k: sorted(glob.glob(f'{d}/*{k}'))[0]; r = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=f('encoder.int8.onnx'), decoder=f('decoder.int8.onnx'), tokens=f('tokens.txt'), language='en', num_threads=2)
    w = wave.open('work/vo16.wav'); sr = 16000; a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768; h = 160; e = np.array([np.sqrt((a[i:i + 400] ** 2).mean()) for i in range(0, len(a) - 400, h)]); v = e > max(.006, np.percentile(e, 95) * .05); S = []; i = 0
    while i < len(v):
        if v[i]:
            j = i; g = 0
            while j < len(v) and g < 22: g = 0 if v[j] else g + 1; j += 1
            S.append((i * h / sr, (j - g) * h / sr + .02)); i = j
        else: i += 1
    O = []
    for s, t in S:
        if t - s < .1: continue
        st = r.create_stream(); q = a[int(max(0, s - .08) * sr):int((t + .1) * sr)]; st.accept_waveform(sr, np.concatenate([np.zeros(3200, np.float32), q, np.zeros(4800, np.float32)])); r.decode_stream(st); O.append([round(s, 2), round(t, 2), st.result.text.strip()])
    return O

def cast(keys):
    from PIL import Image
    js, _ = bundle(); p = Page(js); keys = keys or p.ev('cast()'); im = []
    for k in keys:
        if jpg(p.ev(f'sheet({json.dumps(k)})'), f'work/sheet_{k}.jpg'): im.append(Image.open(f'work/sheet_{k}.jpg'))
    p.close(); n = len(im); C = 1 if n < 2 else 2; R = (n + C - 1) // C; W, H = 1500, 833; o = Image.new('RGB', (C * (W + 20) + 20, R * (H + 20) + 20), BG)
    for i, m in enumerate(im): o.paste(m.resize((W, H), Image.LANCZOS), (20 + i % C * (W + 20), 20 + i // C * (H + 20)))
    o.save('out/cast_sheet.jpg', quality=90); print('out/cast_sheet.jpg', o.size)
def look(ts):
    from PIL import Image, ImageDraw
    js, _ = bundle(); i = info(js); w, h = small(i, 960 if i['W'] >= i['H'] else 540); p = Page(js); p.ev(f'go({w},{h},1)'); C = 2 if w > h else 4; R = (len(ts) + C - 1) // C; o = Image.new('RGB', (C * w, R * h))
    for k, t in enumerate(ts):
        if jpg(p.ev(f'fr({float(t)},.94)'), 'work/look.jpg'): m = Image.open('work/look.jpg'); ImageDraw.Draw(m).text((10, h - 40), f'{float(t):.2f}s', fill='white', stroke_width=3, stroke_fill='black', font=font(26)); o.paste(m, (k % C * w, k // C * h))
    p.close(); o.save('out/look.jpg', quality=90); print('out/look.jpg')
def check(fps=2):
    from PIL import Image, ImageDraw
    js, v = bundle(); i = info(js); land = i['W'] >= i['H']; w, h = small(i, 480 if land else 270); fd = f'work/c_{v}'; it = [(f'{k:05d}', round((k + .5) / fps, 4)) for k in range(int(i['dur'] * fps))]
    if not frames(js, fd, w, h, 1, it): return
    C = 8 if land else 14; tw = 300 if land else 172; th = tw * h // w; N = C * (12 if land else 7)
    for f in glob.glob('out/check_*.jpg'): os.remove(f)
    for pg in range((len(it) + N - 1) // N):
        a = it[pg * N:pg * N + N]; o = Image.new('RGB', (C * tw, th * ((len(a) + C - 1) // C)))
        for k, (n, t) in enumerate(a): m = Image.open(f'{fd}/{n}.jpg').resize((tw, th)); ImageDraw.Draw(m).text((4, th - 18), f'{t:.2f}', fill='white', stroke_width=2, stroke_fill='black', font=font(13)); o.paste(m, (k % C * tw, k // C * th))
        o.save(f'out/check_{pg}.jpg', quality=88); print(f'out/check_{pg}.jpg')
def board():
    from PIL import Image, ImageDraw
    js, v = bundle(); i = info(js); land = i['W'] >= i['H']; w, h = small(i, 960 if land else 540); it = [(f'{k:03d}', round(s['t'] + s['dur'] * s['still'], 4)) for k, s in enumerate(i['shots'])]
    if not frames(js, f'work/b_{v}', w, h, 1, it): return
    C, R, cw = (3, 3, 800) if land else (6, 2, 390); ch = cw * h // w; tx = 110 if land else 150; P = C * R; W = min(C, max(len(it), 2)) * (cw + 30) + 30; pages = []; N = (len(it) + P - 1) // P
    for f in glob.glob('out/board_*.jpg'): os.remove(f)
    for pg in range(N):
        rows = (min(len(it), pg * P + P) - pg * P + C - 1) // C; o = Image.new('RGB', (W, 130 + rows * (ch + tx)), BG); d = ImageDraw.Draw(o); d.text((30, 24), i['title'] or 'Storyboard', font=font(44), fill=INK); d.text((30, 82), f"Storyboard {pg+1} of {N}   |   {i['W']}x{i['H']}   |   {len(it)} shots   |   {int(i['dur']//60)}:{i['dur']%60:04.1f}", font=font(24, 0), fill='#5c4a78')
        for k in range(pg * P, min(len(it), pg * P + P)):
            s = i['shots'][k]; q = k - pg * P; x = 30 + q % C * (cw + 30); y = 125 + q // C * (ch + tx); o.paste(Image.open(f'work/b_{v}/{k:03d}.jpg').resize((cw, ch), Image.LANCZOS), (x, y)); d.rectangle((x, y, x + cw, y + ch), outline=INK, width=4); d.rounded_rectangle((x, y + ch - 42, x + 70, y + ch), 8, fill=INK); d.text((x + 35, y + ch - 21), str(k + 1), font=font(26), fill='white', anchor='mm'); d.text((x, y + ch + 8), f"{int(s['t']//60)}:{s['t']%60:04.1f}", font=font(21), fill='#d23a24')
            off = 95 if land else 0
            for j, l in enumerate(textwrap.wrap(s['line'], 46 if land else 27)[:2 if land else 4]): d.text((x + off, y + ch + 6 + (0 if land else 28) + j * 28), l, font=font(23 if land else 21, 0), fill=INK)
        o.save(f'out/board_{pg}.jpg', quality=88); pages.append(o)
    pages[0].save('out/Storyboard.pdf', save_all=True, append_images=pages[1:], quality=88); print(f'out/Storyboard.pdf  {N} pages, {len(it)} shots')
def encode(i, fd, fps, out, extra):
    a = []; f = []
    if i['audio']: a += ['-i', 'public/' + i['audio']]; f.append('[1:a]aresample=48000,aformat=channel_layouts=stereo[v]')
    if i['sfx'] and os.path.exists('public/' + i['sfx']): a += ['-i', 'public/' + i['sfx']]; f.append(f"[{len(a)//2}:a]aresample=48000,aformat=channel_layouts=stereo,volume={i['sfxVolume']}[s]")
    m = (['-filter_complex', ';'.join(f) + (';[v][s]amix=2:normalize=0,alimiter=limit=.97:level=0[o]' if len(f) == 2 else ''), '-map', '0:v', '-map', '[o]' if len(f) == 2 else ('[v]' if i['audio'] else '[s]'), '-c:a', 'aac', '-b:a', '192k'] if f else [])
    run('ffmpeg', '-y', '-v', 'error', '-framerate', str(fps), '-i', f'{fd}/%05d.jpg', *a, *m, '-c:v', 'libx264', '-pix_fmt', 'yuv420p', *extra, '-t', f"{i['dur']:.3f}", '-movflags', '+faststart', out); print(out, f'{os.path.getsize(out)/1e6:.0f} MB')
def video(final):
    js, v = bundle(); i = info(js); land = i['W'] >= i['H']; fps = i['fps'] if final else 12; w, h = (i['W'], i['H']) if final else small(i, 960 if land else 540); ss = float(os.environ.get('SS', 1)); fd = f'work/{"f" if final else "p"}_{v}'
    if frames(js, fd, w, h, ss, [(f'{k:05d}', round(k / fps, 5)) for k in range(int(round(i['dur'] * fps)))]): encode(i, fd, fps, 'out/FINAL.mp4' if final else 'out/Moving_storyboard.mp4', ['-crf', '16', '-preset', 'medium'] if final else ['-b:v', '1800k'])
def pack(name):
    js, _ = bundle(); i = info(js); n = re.sub(r'[^A-Za-z0-9]+', '_', name).strip('_'); d = f'work/{n}_HD_project'; shutil.rmtree(d, ignore_errors=True); os.makedirs(d + '/public')
    for f in ('package.json', 'package-lock.json'): shutil.copy(f, d)
    shutil.copytree('src', d + '/src', ignore=shutil.ignore_patterns('examples')); shutil.copytree('scripts', d + '/scripts')
    for f in (i['audio'], i['sfx']):
        if f: shutil.copy('public/' + f, d + '/public')
    a = min(int(i['dur'] / 3 * i['fps']), max(0, int((i['dur'] - 10) * i['fps']))); b = min(int(i['dur'] * i['fps']) - 1, a + 10 * i['fps']); head = '@echo off\ncd /d "%~dp0"\nwhere node >nul 2>nul || (echo Install Node.js LTS from nodejs.org first & pause & exit /b 1)\nif not exist node_modules call npm install || (pause & exit /b 1)\nif not exist out mkdir out\n'
    B = {'1_TEST_10_SECONDS.bat': head + f'call npx remotion render src/index.js Film out/test_10_seconds.mp4 --frames={a}-{b} --scale=0.6667 --gl=angle --concurrency=2 --crf=18 --timeout=300000\nif errorlevel 1 (echo Test failed. Send a photo of this window to Claude.) else (echo Done & start "" out)\npause\n', '2_RENDER_FULL_VIDEO.bat': head + f'call npx remotion render src/index.js Film out/{n}_HD.mp4 --gl=angle --concurrency=2 --crf=16 --timeout=300000\nif errorlevel 1 (echo Render failed. Send a photo of this window to Claude.) else (echo Done: out\\{n}_HD.mp4 & start "" out)\npause\n', '3_PREVIEW_IN_BROWSER.bat': head + 'call npx remotion studio src/index.js\npause\n',
         'README.txt': f"{name}\n{i['W']}x{i['H']}, {i['fps']} fps, {int(i['dur']//60)} min {int(i['dur']%60)} s\n\n1. Install Node.js LTS from nodejs.org (only once).\n2. Unzip this folder. Do not run it from inside the zip.\n3. Double-click 1_TEST_10_SECONDS.bat. Keep the internet on the first time.\n4. If the test looks right, double-click 2_RENDER_FULL_VIDEO.bat.\n5. The video appears in the out folder: {n}_HD.mp4\n\nSound effects louder or softer: src/film/film.js, sfxVolume (0.7 softer, 1.3 louder, 0 off).\nSlow PC: src/Film.jsx, change 1.5 to 1 in the SS line.\n"}
    for f, t in B.items(): open(f'{d}/{f}', 'w', newline='').write(t.replace('\n', '\r\n'))
    z = f'out/{n}_HD_project'; shutil.make_archive(z, 'zip', 'work', os.path.basename(d)); print(z + '.zip', f'{os.path.getsize(z + ".zip")/1e6:.0f} MB')
if __name__ == '__main__':
    a = sys.argv[1:] or ['help']; c = a[0]
    if c == '_worker': worker(*a[1:]); sys.exit()
    if c in ('help', '-h', '--help'): print(__doc__); sys.exit()
    if c != 'timing': setup()
    {'setup': lambda: print('ready, browser:', chrome()), 'timing': lambda: timing(*a[1:]), 'cast': lambda: cast(a[1:]), 'look': lambda: look(a[1:]), 'check': lambda: check(float(a[1]) if len(a) > 1 else 2), 'board': board, 'preview': lambda: video(False), 'final': lambda: video(True), 'pack': lambda: pack(a[1])}[c]()
