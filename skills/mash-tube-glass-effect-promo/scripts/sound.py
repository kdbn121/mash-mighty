"""Sound for a glass film: soft air pad, glass chimes, a shatter on every click.   python sound.py OUT.wav LENGTH root_hz start1,start2,...   Credit: MASHWOOD CREATIONS"""
import sys, wave, numpy as np
out, L, root, st = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), [float(x) for x in sys.argv[4].split(',')]
SR = 44100; n = int(L * SR); t = np.arange(n) / SR; r = np.random.default_rng(9); m = np.zeros((n, 2))
def add(at, x, pan=.5):
    a = int(at * SR); x = x[max(0, -a):]; a = max(0, a); x = x[:max(0, n - a)]; m[a:a + len(x), 0] += x * (1 - pan) * 1.4; m[a:a + len(x), 1] += x * pan * 1.4
def band(x, lo, hi):  # keeps the part of a noise between two pitches
    f = np.fft.rfftfreq(len(x), 1 / SR) + 1e-9; return np.fft.irfft(np.fft.rfft(x) / np.sqrt(1 + (lo / f) ** 4) / np.sqrt(1 + (f / hi) ** 4), len(x))
def glass(f, a, d):  # a struck glass: uneven partials that die at different speeds
    u = np.arange(int(d * SR)) / SR; return a * sum(g * np.sin(2 * np.pi * f * k * u + r.random() * 6) * np.exp(-u * q / d * 3) for k, g, q in [(1, 1, 1.6), (2.32, .55, 2.2), (4.25, .35, 3.2), (6.63, .2, 5), (9.38, .1, 8)]) * np.minimum(1, u / .002)
scale = [1, 9 / 8, 5 / 4, 3 / 2, 5 / 3, 2]
for i, k in enumerate([1, 1.5, 2, 2.5, 3]):
    for c in (0, 1): m[:, c] += .05 / (1 + i * .5) * np.sin(2 * np.pi * root * k * (1 + .002 * c) * t + i) * (.6 + .4 * np.sin(2 * np.pi * (.06 + .02 * i) * t + c * 2 + i))
for x in np.arange(.4, L - 1.5, .62): add(x + r.uniform(-.04, .04), glass(root * 8 * scale[int(r.integers(6))], .055, 2.2), r.uniform(.15, .85))
for j, s in enumerate(st):
    if j:
        u = np.arange(int(1.1 * SR)) / SR / 1.1; add(s - 1.1, band(r.normal(size=len(u)), 2200, 9000) * u ** 3 * .16, .3 + .4 * (j % 2))
        u = np.arange(int(1.6 * SR)) / SR; add(s, .55 * np.sin(2 * np.pi * (44 * u + 9 * (1 - np.exp(-u * 12)))) * np.exp(-u * 3.4)); add(s, band(r.normal(size=len(u)), 2500, 14000) * np.exp(-u * 26) * .5)
        for _ in range(46): add(s + r.exponential(.16), glass(r.uniform(1800, 7200), .06 * r.uniform(.3, 1), r.uniform(.12, .6)), r.random())
    for k, q in enumerate([0, 2, 3, 5]): add(s + .5 + k * .11, glass(root * 8 * scale[q], .11, 2.6), .3 + .13 * k)
d = int(.31 * SR); wet = np.zeros_like(m)
for k in range(1, 6): wet[d * k:] += m[:-d * k][:, ::-1] * .42 ** k
m += wet; m *= np.minimum(1, t / .5)[:, None] * np.minimum(1, (L - t) / 1.2)[:, None]; m = np.tanh(m * 1.2); m *= .84 / np.abs(m).max()
with wave.open(out, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype('<i2').tobytes())
