#!/usr/bin/env python3
"""Makes a glass effect promo film: real 3D glass, ribbed light, frosted panes, a moving mouse and your own music.
  glassfilm.py doctor                                  what is installed, what is missing
  glassfilm.py new P --title "MASH|mighty"             a project folder with film.json to edit
  glassfilm.py screen P --url URL --steps steps.json   films a live page while a mouse works it
  glassfilm.py check P                                 one picture per scene, to look at before the film
  glassfilm.py film P [--music song.mp3]               the finished film, silent without --music
  glassfilm.py export P                                small copy, moving pictures and a link card
  glassfilm.py board board.json picture.jpg            a still picture: glass signs on a metal wall
  glassfilm.py world NAME [--seed 9] [--gpu]           renders a glass world again with other glass
Credit: MASHWOOD CREATIONS. MIT"""
import argparse, functools, http.server, importlib.util, json, math, multiprocessing as mp, os, re, shutil, subprocess, sys, tempfile, threading, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parent; PLAYER = ROOT / 'player'; WORLDS = ROOT / 'worlds'
CACHE = Path(os.environ.get('MASH_GLASS_CACHE', Path.home() / '.mash-glass')); FPS = 24; W, H = 1600, 900
NAMES = ['structure', 'metal', 'ribs', 'shield', 'blocks', 'rings', 'title']; OPEN = ('ribs', 'blocks', 'rings')
STYLES = ['crystal', 'gloss', 'frost', 'edge', 'ribbed', 'steel', 'chisel', 'vision', 'shatter']; COLORS = ['fire', 'red', 'orange', 'gold', 'sunset', 'pink', 'violet', 'green', 'aqua', 'blue', 'ice', 'prism']; WARM = ('fire', 'red', 'orange', 'gold', 'sunset', 'pink', 'prism')
many = lambda v: v if isinstance(v, list) else [v]; colour = lambda c: c is None or c in COLORS or (isinstance(c, str) and bool(re.fullmatch('#[0-9a-fA-F]{6}', c)))
for s in (sys.stdout, sys.stderr): getattr(s, 'reconfigure', lambda **k: 0)(encoding='utf-8', errors='replace')
def stop(m): sys.exit('STOP: ' + m)
def ff(*a): r = subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *map(str, a)], capture_output=True, text=True); r.returncode and stop('ffmpeg: ' + r.stderr[-600:])
def length(f): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)], capture_output=True, text=True).stdout or 0)

# ---- a browser that can draw 3D without a graphics card
def browser(p):
    args = ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--hide-scrollbars']; exe = os.environ.get('CHROME')
    for o in ([{'executable_path': exe}] if exe else [{}, {'channel': 'chrome'}, {'channel': 'msedge'}]):
        try: return p.chromium.launch(args=args, **o)
        except Exception as e: err = e
    stop('No browser. Run: python -m playwright install chromium\n' + str(err)[:300])

def doctor():
    ok = True
    for m, n in [('numpy', 'numpy'), ('cv2', 'opencv-python-headless'), ('playwright', 'playwright')]:
        have = importlib.util.find_spec(m); ok &= bool(have); print(('ok      ' if have else 'MISSING ') + n + ('' if have else f'     pip install {n}'))
    for t in ('ffmpeg', 'ffprobe'): have = shutil.which(t); ok &= bool(have); print(('ok      ' if have else 'MISSING ') + t)
    if importlib.util.find_spec('playwright'):
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p: b = browser(p); print('ok      browser', b.version); b.close()
    for w in ('structure', 'border', 'shield', 'blocks', 'rings'): have = (WORLDS / f'{w}.mp4').exists(); ok &= have; print(('ok      ' if have else 'MISSING ') + 'glass world ' + w)
    print('ok      Blender' if blender() else 'extra   Blender is not here. Only new glass scenes (world) need it, films do not.')
    print('READY' if ok else 'NOT READY: install what is marked MISSING.'); return 0 if ok else 1

# ---- the project
def new(P, title, seconds=24):
    P.mkdir(parents=True, exist_ok=True); f = P / 'film.json'
    if f.exists(): stop(f'{f} is already there. Edit it, or choose another folder.')
    f.write_text(json.dumps({'title': title, 'colors': ['#0a5cff', '#05ffbd'], 'cool': True, 'scenes': [
        {'seconds': 4.4, 'world': 'structure', 'text': 'What it is.\nIn two short lines.'},
        {'seconds': 4.2, 'world': 'structure', 'big': 'One big\nword', 'style': ['crystal', 'gloss'], 'color': [None, 'orange']},
        {'seconds': 6.8, 'world': 'ribs', 'screen': 'screen', 'text': 'The real screen.'},
        {'seconds': 4.0, 'world': 'shield', 'text': 'Why it\nis safe.'},
        {'seconds': 4.6, 'world': 'structure', 'big': title.replace('|', '\n'), 'style': ['crystal', 'crystal'], 'color': [None, 'fire'], 'text': 'Free on GitHub', 'small': True}]}, indent=2, ensure_ascii=False), encoding='utf-8'); print('Edit', f)

def load(P):
    f = P / 'film.json'; f.exists() or stop(f'No {f}. Run: glassfilm.py new {P} --title "NAME"')
    try: F = json.loads(f.read_text(encoding='utf-8-sig'))
    except ValueError as e: stop(f'film.json is not valid: {e}')
    for i, q in enumerate(F.get('scenes') or stop('film.json has no scenes'), 1):
        if q.get('world') not in NAMES: stop(f'Scene {i}: world must be one of ' + ', '.join(NAMES))
        if not 1.5 <= q.get('seconds', 0) <= 60: stop(f'Scene {i}: seconds must be 1.5 to 60')
        for k in many(q.get('style') or []):
            if k not in STYLES: stop(f'Scene {i}: style must be one of ' + ', '.join(STYLES))
        for c in many(q.get('color')) + many(q.get('accent')) + many(q.get('cardColor')):
            if not colour(c): stop(f'Scene {i}: "{c}" is no colour. Use ' + ', '.join(COLORS) + ' or "#ff6a00"')
        if q.get('font') not in (None, 'wide', 'script', 'tech', 'round'): stop(f'Scene {i}: font must be wide, script, tech or round')
        if q.get('pane') not in (None, 'frost', 'frame', 'ribbed'): stop(f'Scene {i}: pane must be frost, frame or ribbed')
        if len(q.get('big', '').split('\n')) > 3: stop(f'Scene {i}: big has at most 3 lines')
        if q.get('cards') and not (2 <= len(q['cards']) <= 4 and all(isinstance(c, list) and len(c) == 2 for c in q['cards'])): stop(f'Scene {i}: cards needs 2 to 4 pairs like ["Title", "One short line"]')
        words = len((q.get('text', '') + ' ' + q.get('word', '') + ' ' + q.get('big', '') + ' ' + ' '.join(' '.join(c) for c in q.get('cards', []))).split())
        if words / (4 if q.get('cards') else 2.6) > q['seconds'] - .9: print(f'NOTE scene {i}: {words} words in {q["seconds"]} s is hard to read. Fewer words or more seconds.')
        if '\u2014' in q.get('text', '') or '\u2013' in q.get('text', ''): print(f'NOTE scene {i}: has a long dash. House rule: use a comma or a full stop.')
    if len(F.get('colors', [])) != 2 or not all(re.fullmatch('#[0-9a-fA-F]{6}', c) for c in F['colors']): stop('colors must be two values like "#0a5cff"')
    return F

def build(P):
    """Collects everything the player needs in P/build."""
    import cv2; sys.path.insert(0, str(HERE)); import loops
    F, B = load(P), P / 'build'; B.mkdir(exist_ok=True)
    for i, q in enumerate(F['scenes']):
        if q['world'] == 'title' and not (P / 'title.mp4').exists(): q.update(world='structure', light=q.get('light', .75), big=F['title'].replace('|', '\n'), style=q.get('style', ['crystal']))
        q['border'] = q.get('border', q['world'] in OPEN)
        for w in ([q['world']] if q['world'] not in ('ribs', 'metal') else []) + (['border'] if q['border'] else []):
            src = P / 'title.mp4' if w == 'title' else WORLDS / f'{w}.mp4'; src.exists() or stop(f'{src} is missing')
            loops.unpack(src, B if w == 'title' else CACHE, w)
        if q.get('screen'):
            s = P / q['screen']; name = f'shot{i}-'; s.exists() or stop(f'Scene {i + 1}: {s} is not there. Give a video, a picture, or run: glassfilm.py screen')
            for old in B.glob(name + '*'): old.unlink()
            if s.is_dir():
                for n, f in enumerate(sorted(s.glob('*.jpg'))[int(q.get('from', 0) * 15):][:int(q['seconds'] * 15)]): shutil.copy(f, B / f'{name}{n:04d}.jpg')
            elif s.suffix.lower() in ('.png', '.jpg', '.jpeg', '.webp'): ff('-i', s, '-vf', "scale='min(1440,iw)':-2", '-q:v', 2, '-frames:v', 1, '-start_number', 0, B / f'{name}%04d.jpg')
            else: ff('-ss', q.get('from', 0), '-t', q['seconds'], '-i', s, '-vf', "fps=15,scale='min(1440,iw)':-2", '-q:v', 2, '-start_number', 0, B / f'{name}%04d.jpg')
            shots = sorted(B.glob(name + '*')); shots or stop(f'Scene {i + 1}: nothing to show from {s}'); h, w = cv2.imread(str(shots[0])).shape[:2]; q['shots'] = {'name': name, 'count': len(shots), 'w': w, 'h': h}
    (B / 'film.json').write_text(json.dumps(F, ensure_ascii=False), encoding='utf-8'); return F, B

class Files(http.server.BaseHTTPRequestHandler):
    where = []; types = {'.html': 'text/html; charset=utf-8', '.json': 'application/json', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.woff2': 'font/woff2', '.js': 'text/javascript'}
    def log_message(self, *a): pass
    def do_GET(self):
        n = Path(self.path.split('?')[0]).name or 'player.html'; f = next((d / n for d in self.where if (d / n).is_file()), None)
        if not f: self.send_error(404); return
        d = f.read_bytes(); self.send_response(200); self.send_header('Content-Type', self.types.get(f.suffix, 'application/octet-stream')); self.send_header('Content-Length', str(len(d))); self.send_header('Cache-Control', 'max-age=600'); self.end_headers()
        try: self.wfile.write(d)
        except ConnectionError: pass

def shoot(B, times, out, tell=None):
    """Photographs the player at the given times. out(i) is the file for picture i."""
    from playwright.sync_api import sync_playwright
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), type('F', (Files,), {'where': [B, PLAYER, CACHE]})); threading.Thread(target=srv.serve_forever, daemon=True).start(); errs = []
    with sync_playwright() as p:
        b = browser(p); g = b.new_page(viewport={'width': W, 'height': H}); g.on('pageerror', lambda e: errs.append(str(e))); g.goto(f'http://127.0.0.1:{srv.server_port}/'); info = g.evaluate('() => window.ready')
        for n, (i, t) in enumerate(times): g.evaluate('(t) => window.seek(t)', t); g.screenshot(path=str(out(i)), type='jpeg', quality=95); tell and n % 48 == 0 and print(f'  {tell}: {n} of {len(times)}', flush=True)
        b.close()
    srv.shutdown(); errs and stop('The player reported: ' + errs[0]); return info

def part(B, times, folder, name): shoot(Path(B), times, lambda i: Path(folder) / f'{i:05d}.jpg', name)

def starts(F): t, L = 0, []; [L.append(t := t + (F['scenes'][i - 1]['seconds'] if i else 0)) for i in range(len(F['scenes']))]; return L

def check(P, times=None):
    import cv2, numpy as np
    F, B = build(P); L = starts(F); T = times or [s + q['seconds'] * .62 for s, q in zip(L, F['scenes'])]
    shoot(B, list(enumerate(T)), lambda i: P / f'check-{i + 1}.jpg'); I = [cv2.resize(cv2.imread(str(P / f'check-{i + 1}.jpg')), (800, 450), interpolation=cv2.INTER_AREA) for i in range(len(T))]
    I += [np.zeros_like(I[0])] * (len(I) % 2); cv2.imwrite(str(P / 'check.jpg'), np.vstack([np.hstack(I[i:i + 2]) for i in range(0, len(I), 2)])); print('Look at', P / 'check.jpg')

def film(P, music=None, workers=None):
    F, B = build(P); L = starts(F); total = L[-1] + F['scenes'][-1]['seconds']; n = round(total * FPS); k = workers or max(1, min(4, (os.cpu_count() or 2))); t0 = time.time()
    with tempfile.TemporaryDirectory(dir=P) as d:
        size = math.ceil(n / k); jobs = [mp.get_context('spawn').Process(target=part, args=(str(B), [(i, i / FPS) for i in range(w * size, min(n, (w + 1) * size))], d, f'part {w + 1}')) for w in range(k)]
        [j.start() for j in jobs]; [j.join() for j in jobs]; got = len(list(Path(d).glob('*.jpg')))
        if got != n: stop(f'Only {got} of {n} pictures were made. Try: --workers 1')
        ff('-framerate', FPS, '-i', Path(d) / '%05d.jpg', '-c:v', 'libx264', '-preset', 'slow', '-crf', 19, '-maxrate', '9M', '-bufsize', '18M', '-pix_fmt', 'yuv420p', P / 'silent.mp4')
    A = []
    if F.get('sound', False): subprocess.run([sys.executable, str(HERE / 'sound.py'), str(P / 'glass.wav'), str(total), '55', ','.join(f'{x:.2f}' for x in L)], check=True); A.append(P / 'glass.wav')
    if music: Path(music).exists() or stop(f'{music} is not there'); A.append(Path(music))
    if len(A) == 2: sound = ['-filter_complex', f'[1:a]volume=.4[a];[2:a]atrim=0:{total},afade=t=out:st={max(0, total - 1.5)}:d=1.5[b];[a][b]amix=2:duration=first:normalize=0,alimiter=limit=.95[s]', '-map', '0:v', '-map', '[s]']
    elif music: sound = ['-af', f'afade=t=out:st={max(0, total - 1.5)}:d=1.5', '-map', '0:v', '-map', '1:a']
    else: sound = []
    ff('-i', P / 'silent.mp4', *[x for a in A for x in ('-i', a)], *sound, '-c:v', 'copy', *(['-c:a', 'aac', '-b:a', '192k'] if A else []), '-t', total, '-movflags', '+faststart', P / 'film.mp4')
    got = length(P / 'film.mp4'); abs(got - total) > .3 and stop(f'The film is {got:.1f} s, it should be {total:.1f} s'); print(f'Film: {P / "film.mp4"}  {got:.1f} s  {(P / "film.mp4").stat().st_size / 1e6:.1f} MB  made in {(time.time() - t0) / 60:.1f} min'); red(P)

def red(P):
    """House look: no red anywhere. Measures the strongest red share of all scenes."""
    import cv2
    F = load(P); c = cv2.VideoCapture(str(P / 'film.mp4')); worst = 0
    for t in range(int(length(P / 'film.mp4'))):
        c.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, p = c.read()
        if ok: p = cv2.resize(p, (400, 225), interpolation=cv2.INTER_AREA).astype(int); worst = max(worst, ((p[..., 2] > p[..., 1] + 25) & (p[..., 2] > p[..., 0] + 10)).mean() * 100)
    warm = any(c in WARM or str(c).startswith('#') for q in F['scenes'] for c in many(q.get('color')) + many(q.get('accent')) + many(q.get('cardColor')) if c)
    print(f'Red check: at most {worst:.2f}% of a picture is reddish' + (' (your warm letters)' if warm else '' if worst < 1 or F.get('cool') is False else '. Look at your own screen pictures, the glass itself has none.'))

def export(P):
    v = P / 'film.mp4'; v.exists() or stop('Make the film first'); F = load(P); L = starts(F); total = length(v); E = P / 'export'; E.mkdir(exist_ok=True); rate = int(3.5e6 * 8 / total / 1000 - 128)
    if rate < 300: print('NOTE: a long film. The small copy will look soft.')
    with tempfile.TemporaryDirectory() as d:
        for n in (1, 2): ff('-i', v, '-vf', 'scale=1280:-2', '-c:v', 'libx264', '-preset', 'slow', '-b:v', f'{max(rate, 200)}k', '-maxrate', f'{max(rate, 200) * 2}k', '-bufsize', f'{max(rate, 200) * 3}k', '-pix_fmt', 'yuv420p', '-pass', n, '-passlogfile', Path(d) / 'p', *(['-an', '-f', 'mp4', os.devnull] if n == 1 else ['-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', E / 'film-small.mp4']))
    for i, (s, q) in enumerate(zip(L, F['scenes']), 1): ff('-ss', s + min(1.2, q['seconds'] / 3), '-t', min(3.2, q['seconds'] - 1.4 if q['seconds'] > 2.4 else 1), '-i', v, '-vf', 'fps=12,scale=900:-2', '-c:v', 'libwebp_anim', '-q:v', 62, '-loop', 0, '-an', E / f'scene-{i}.webp')
    ff('-ss', L[-1] + F['scenes'][-1]['seconds'] * .6, '-i', v, '-frames:v', 1, '-vf', 'scale=1280:720,crop=1280:640', '-q:v', 2, E / 'link-card.jpg'); [print(f'{f.name:16} {f.stat().st_size / 1e6:.2f} MB') for f in sorted(E.iterdir())]

def board(src, out):
    """A still picture for a page: glass signs on a metal wall."""
    from playwright.sync_api import sync_playwright
    try: json.loads(src.read_text(encoding='utf-8-sig'))
    except (OSError, ValueError) as e: stop(f'{src}: {e}')
    with tempfile.TemporaryDirectory() as d:
        shutil.copy(src, Path(d) / 'board.json'); srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), type('F', (Files,), {'where': [Path(d), PLAYER]})); threading.Thread(target=srv.serve_forever, daemon=True).start(); errs = []
        with sync_playwright() as p:
            b = browser(p); g = b.new_page(viewport={'width': 1280, 'height': 720}, device_scale_factor=2); g.on('pageerror', lambda e: errs.append(str(e))); g.goto(f'http://127.0.0.1:{srv.server_port}/board.html'); g.evaluate('() => window.ready'); errs and stop(errs[0]); g.locator('#wall').screenshot(path=str(out), **({'type': 'jpeg', 'quality': 90} if out.suffix.lower() in ('.jpg', '.jpeg') else {})); b.close()
        srv.shutdown()
    print('Picture:', out, f'{out.stat().st_size / 1e6:.2f} MB')

# ---- films a live page with a mouse
MOUSE = """() => { if (document.getElementById('__m')) return; const m = document.createElement('div'); m.id = '__m'; m.style.cssText = 'position:fixed;left:0;top:0;z-index:2147483647;pointer-events:none;width:30px;height:40px;filter:drop-shadow(0 3px 5px #0008)'; m.innerHTML = '<svg viewBox="0 0 22 30" width="30" height="40"><path d="M2 1.5v22l5.4-5 3.6 8.6 4.2-1.8-3.6-8.4 7.4-.5z" fill="#fff" stroke="#04204a" stroke-width="1.8" stroke-linejoin="round"/></svg><i style="position:absolute;left:-18px;top:-18px;width:40px;height:40px;border-radius:50%;border:3px solid #35c8ff;opacity:0"></i>'; document.documentElement.append(m); }"""
def screen(P, url, steps, size='1280x720'):
    from playwright.sync_api import sync_playwright
    try: todo = json.loads(Path(steps).read_text(encoding='utf-8-sig'))
    except (OSError, ValueError) as e: stop(f'steps: {e}')
    out = P / 'screen'; out.mkdir(parents=True, exist_ok=True); [f.unlink() for f in out.glob('*.jpg')]; w, h = map(int, size.split('x')); at, n = [w * .7, h * .8], 0; ease = lambda k: k * k * (3 - 2 * k)
    with sync_playwright() as p:
        b = browser(p); g = b.new_page(viewport={'width': w, 'height': h}); g.goto(url, wait_until='load'); g.wait_for_timeout(700)
        def snap(ring=0):
            nonlocal n; g.evaluate(MOUSE); g.evaluate("([x, y, r]) => { const m = document.getElementById('__m'); m.style.transform = `translate(${x}px,${y}px) scale(${r ? 1 - .25 * (1 - r) : 1})`; const i = m.lastChild; i.style.opacity = r ? 1 - r : 0; i.style.transform = `scale(${.4 + r * 1.8})`; }", [*at, ring]); g.screenshot(path=str(out / f'p{n:04d}.jpg'), type='jpeg', quality=92); n += 1
        def go(sel):
            nonlocal at; l = g.locator(sel).first
            try: l.scroll_into_view_if_needed(timeout=5000); q = l.bounding_box()
            except Exception: stop(f'Nothing on the page matches: {sel}')
            a, z = at[:], [q['x'] + min(q['width'] / 2, 260), q['y'] + q['height'] / 2]
            for i in range(1, 11): k = ease(i / 10); at = [a[0] + (z[0] - a[0]) * k, a[1] + (z[1] - a[1]) * k]; snap()
            g.mouse.move(*at)
        snap()
        for s in todo:
            (k, v), = s.items()
            if k == 'wait': [snap() for _ in range(max(1, round(v * 15)))]
            elif k == 'move': go(v)
            elif k == 'click': go(v); g.mouse.click(*at); [snap(i / 6) for i in range(1, 7)]
            elif k == 'type': go(v[0]); g.mouse.click(*at); [(g.keyboard.type(c), snap(), snap()) for c in v[1]]
            elif k == 'press': g.keyboard.press(v); snap(); snap()
            elif k == 'scroll':
                d = 0
                for i in range(1, 19): e = v * ease(i / 18); g.evaluate('(y) => scrollBy(0, y)', e - d); d = e; snap()
            else: stop(f'Unknown step "{k}". Use wait, move, click, type, press or scroll.')
        b.close()
    print(f'{n} pictures, {n / 15:.1f} s, in {out}')

# ---- 3D
def blender():
    if importlib.util.find_spec('bpy'): return [sys.executable]
    b = os.environ.get('BLENDER') or shutil.which('blender'); return [b, '-b', '-P'] if b else None
def glass(mode, target, gpu=False, **o):
    sys.path.insert(0, str(HERE)); import loops
    b = blender() or stop('Blender is not here. pip install bpy (430 MB, needs the matching Python version) or install it from blender.org and set BLENDER to its path.')
    with tempfile.TemporaryDirectory() as d:
        r = subprocess.Popen([*b, str(HERE / 'glass3d.py'), *(['--'] if len(b) > 1 else []), mode, d, *(['--gpu'] if gpu else []), *[x for k, v in o.items() if v is not None for x in (f'--{k}', str(v))]], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors='replace'); tail = []
        for l in r.stdout: tail = (tail + [l])[-12:]; (l.startswith(('picture', 'GPU'))) and print(' ', l.strip(), flush=True)
        r.wait() and stop('Blender: ' + ''.join(tail)); loops.pack(d, target)
    print('Glass:', target)
def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = a.add_subparsers(dest='do', required=True); s.add_parser('doctor')
    q = s.add_parser('new'); q.add_argument('P', type=Path); q.add_argument('--title', required=True)
    q = s.add_parser('screen'); q.add_argument('P', type=Path); q.add_argument('--url', required=True); q.add_argument('--steps', required=True); q.add_argument('--size', default='1280x720')
    q = s.add_parser('check'); q.add_argument('P', type=Path); q.add_argument('--at', help='times, like 2,4.8,9')
    q = s.add_parser('film'); q.add_argument('P', type=Path); q.add_argument('--music'); q.add_argument('--workers', type=int)
    q = s.add_parser('export'); q.add_argument('P', type=Path)
    q = s.add_parser('board'); q.add_argument('json', type=Path); q.add_argument('out', type=Path)
    q = s.add_parser('world'); q.add_argument('name', choices=['structure', 'border', 'shield', 'blocks', 'rings']); q.add_argument('--seed', type=int, default=9); q.add_argument('--gpu', action='store_true')
    v = a.parse_args()
    if v.do == 'doctor': sys.exit(doctor())
    if v.do == 'new': new(v.P, v.title)
    if v.do == 'screen': screen(v.P, v.url, v.steps, v.size)
    if v.do == 'check': check(v.P, [float(x) for x in v.at.split(',')] if v.at else None)
    if v.do == 'film': film(v.P, v.music, v.workers)
    if v.do == 'export': export(v.P)
    if v.do == 'board': board(v.json, v.out)
    if v.do == 'world': glass(v.name, WORLDS / f'{v.name}.mp4', v.gpu, seed=v.seed)
if __name__ == '__main__': main()
