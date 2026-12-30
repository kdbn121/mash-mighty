"""Rendered glass pictures -> a smooth 120 picture loop -> one small world file, and back. Credit: MASHWOOD CREATIONS. MIT"""
import subprocess, tempfile
from pathlib import Path
import cv2, numpy as np
N, FPS = 120, 24

def smooth(folder):
    """In-between pictures that follow the glass as it moves, so 32 rendered pictures play like 120."""
    F = [cv2.imdecode(np.fromfile(str(f), np.uint8), cv2.IMREAD_UNCHANGED) for f in sorted(Path(folder).glob('*.png'))]
    if len(F) < 2: raise SystemExit(f'No glass pictures in {folder}')
    if F[0].shape[2] == 4 and F[0][..., 3].min() > 250: F = [f[..., :3] for f in F]  # nothing is see-through
    n, (h, w) = len(F), F[0].shape[:2]
    grey = lambda f: cv2.cvtColor((f[..., :3] * (f[..., 3:] / 255.)).astype(np.uint8) if f.shape[2] == 4 else f, cv2.COLOR_BGR2GRAY)
    G, D = [grey(f) for f in F], cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); last = -1
    warp = lambda I, f, s: cv2.remap(I, X - f[..., 0] * s, Y - f[..., 1] * s, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    for i in range(N):
        p = i * n / N; a = int(p); b = (a + 1) % n; k = p - a
        if a != last: f1, f2, last = D.calc(G[a], G[b], None), D.calc(G[b], G[a], None), a
        yield cv2.addWeighted(warp(F[a], f1, k), 1 - k, warp(F[b], f2, 1 - k), k, 0) if k > 1e-6 else F[a]

def pack(folder, target, crf=20):
    """The border is see-through: its colour sits on top and its transparency underneath, in one picture."""
    ff = None
    for p in smooth(folder):
        p = np.vstack([p[..., :3], cv2.cvtColor(p[..., 3], cv2.COLOR_GRAY2BGR)]) if p.shape[2] == 4 else p
        if ff is None: ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{p.shape[1]}x{p.shape[0]}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', str(crf), '-pix_fmt', 'yuv420p', str(target)], stdin=subprocess.PIPE)
        ff.stdin.write(cv2.cvtColor(p, cv2.COLOR_BGR2RGB).tobytes())
    ff.stdin.close()
    if ff.wait(): raise SystemExit('ffmpeg could not write ' + str(target))

def unpack(video, folder, name):
    folder = Path(folder); done = folder / f'{name}.ok'; stamp = str(Path(video).stat().st_size)
    if done.exists() and done.read_text() == stamp: return
    folder.mkdir(parents=True, exist_ok=True); cap = cv2.VideoCapture(str(video)); i = 0
    while True:
        ok, p = cap.read()
        if not ok: break
        if name == 'border': h = p.shape[0] // 2; p = np.dstack([p[:h], cv2.cvtColor(p[h:], cv2.COLOR_BGR2GRAY)]); ext, opt = '.webp', [cv2.IMWRITE_WEBP_QUALITY, 88]
        else: ext, opt = '.jpg', [cv2.IMWRITE_JPEG_QUALITY, 94]
        cv2.imencode(ext, p, opt)[1].tofile(str(folder / f'{name}-{i:03d}{ext}')); i += 1
    if i != N: raise SystemExit(f'{video} gave {i} pictures, expected {N}. Copy the file again.')
    done.write_text(stamp)
