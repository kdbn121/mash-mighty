"""Words on the picture. MASHWOOD CREATIONS, MIT.

Songs: three lines, the active one large and filling with gold, a gold dot that hops over the word being sung, four dots that
count in, a golden opening and ending. Dramas, films and shorts: quiet white subtitles. No fill, no dot, no count-in.
"""
import math, os, re
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, features

FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fonts")
WIDE = dict(w=1920, h=1080, y=(836, 950, 1032), fs=132, max=1700, small=(.47, .40), dots=620, big=(800, 905, 975), sub=960)
TALL = dict(w=1080, h=1920, y=(1330, 1456, 1546), fs=118, max=870, small=(.52, .44), dots=1110, big=(1300, 1420, 1500), sub=1430)
GOLD = ((0, (255, 243, 191)), (.5, (255, 213, 79)), (1, (247, 154, 31))); CREAM = (255, 250, 240); BEAT = .55
clamp = lambda x, a=0., b=1.: a if x < a else b if x > b else x
ease = lambda x: (lambda u: u * u * (3 - 2 * u))(clamp(x))
lerp = lambda a, b, t: a + (b - a) * t
bangla = lambda s: bool(re.search(r"[\u0980-\u09ff]", s or ""))
joined = lambda s: bool(re.search(r"[\u0590-\u08ff\u0900-\u0dff]", s or ""))


def font(size, galada=False):
    f = ImageFont.truetype(os.path.join(FONTS, "Galada-Regular.ttf" if galada else "BalooDa2.ttf"), max(8, int(round(size))))
    if not galada: f.set_variation_by_axes([800])
    return f


def width(t, size, galada=False): return font(100, galada).getlength(t) * size / 100
def weight(w): return max(1, len(re.sub(r"[\u0981-\u0983\u09bc-\u09cd\u09d7]", "", w)))


def split_words(line):
    """Word times. Real ones when the lyrics carry them, otherwise shared out by the length of each word."""
    if line.get("words"): return [dict(w) for w in line["words"]]
    ws = line["text"].split(); n = [weight(w) for w in ws]; k = (line["end"] - line["start"]) / max(1, sum(n)); at = line["start"]; out = []
    for w, c in zip(ws, n): out.append(dict(text=w, start=at, end=at + c * k)); at += c * k
    return out


def picture(t, size, fill, edge, glow, galada=False, soft=30, scale=1.):
    """Letters with a thin dark edge and a soft shadow, as premultiplied BGRA. fill: one colour or a gradient."""
    f = font(size, galada); pad = int(size * .5); w = int(f.getlength(t)) + 2 * pad; h = int(size * 1.9) + 2 * pad; by = pad + size * 1.22; sw = max(1, round(size * .0375)); m = lambda s: (lambda i: (ImageDraw.Draw(i).text((pad, by), t, font=f, fill=255, anchor="ls", stroke_width=s), i)[1])(Image.new("L", (w, h)))
    body, rim = m(0), m(sw); out = Image.new("RGBA", (w, h)); lay = lambda col, mask, a: out.alpha_composite(Image.merge("RGBA", [Image.new("L", (w, h), v) for v in col] + [mask.point(lambda v: int(v * a))]))
    for c, r, a in glow: lay(c, rim.filter(ImageFilter.GaussianBlur(r * scale)), a)
    lay(edge[0], rim, edge[1])
    if isinstance(fill[0], tuple):
        y = np.clip((np.arange(h) - (by - size * .85)) / (size * 1.05), 0, 1); g = np.stack([np.interp(y, [s[0] for s in fill], [s[1][i] for s in fill]) for i in range(3)], -1); col = Image.fromarray(np.repeat(g[:, None], w, 1).astype("u1"), "RGB"); col.putalpha(body); out.alpha_composite(col)
    else: lay(fill, body, 1)
    a = np.asarray(out).astype("f4"); al = a[..., 3:] / 255; return np.concatenate([a[..., 2::-1] * al, al], -1), pad, by


def blit(g, s, x, y, a):
    """Premultiplied picture s on frame g at x, y with strength a."""
    H, W = g.shape[:2]; h, w = s.shape[:2]; x, y = int(round(x)), int(round(y)); x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if a < .01 or x1 <= x0 or y1 <= y0: return
    p = s[y0 - y:y1 - y, x0 - x:x1 - x]; r = g[y0:y1, x0:x1]; r[:] = np.clip(r * (1 - p[..., 3:] * a) + p[..., :3] * a, 0, 255).astype(np.uint8)


def dot(g, x, y, r, col, a, shadow=5):
    n = int(r * 2 + shadow * 6); yy, xx = np.mgrid[0:n, 0:n] - (n - 1) / 2; d = np.hypot(xx, yy); disc = np.clip(r + .5 - d, 0, 1); sh = np.exp(-(np.clip(d - r, 0, None) / shadow) ** 2) * .7; al = disc + sh * (1 - disc); blit(g, np.concatenate([disc[..., None] * np.float32(col[::-1]), al[..., None]], -1).astype("f4"), x - n / 2, y - n / 2, a)


class Words:
    def __init__(s, W, H, lines=(), mode="mark", title="", brand="", credit="", duration=0., said=(), language=""):
        s.L = TALL if H > W else WIDE; s.k = W / s.L["w"]; s.mode, s.dur, s.said = mode, duration, list(said); s.store = {}; s.lines = []; s.blocks = []; s.title = []; s.end = []; s.quiet = []
        every = [title, brand, credit] + [l["text"] for l in lines] + [x[2] for x in said]
        if any(map(joined, every)) and not features.check("raqm"): raise SystemExit("This Pillow cannot join Bangla letters. Run: pip install --upgrade pillow")
        s.bn = any(bangla(x) for x in every) or language == "Bangla"; song = bool(lines)
        if mode == "mark": s._lay(lines)
        elif mode == "plain" and song: s.said = [(l["start"], l["end"], l["text"]) for l in lines]
        first = lines[0]["start"] if song else 99.; last = lines[-1]["end"] if song else 0.; H0 = s.L["h"]; big, y0 = (170, H0 * .60)
        if title:
            b = min(first - (2.2 if first > 5 else .9), 9. if song else 4., duration * .45)
            if b > 2: s.title = [(.5, b, title, big, y0, True), *([(1., b, "মিউজিক ভিডিও" if s.bn else "Music video", 46, y0 + 92, False)] if song and mode == "mark" else []), *([(1.4, b, credit, 36, y0 + 156, False)] if credit else [])]
        if s.title and s.blocks: q = s.blocks[0]; q["a"] = min(max(q["a"], s.title[0][1] - .1), q["s"] - .25)      # the opening is gone before the words come
        if song and duration - last > 3.2:
            a = last + 1.2; s.end = [(a, duration, "ধন্যবাদ" if s.bn else "Thank you", 170, y0, True), *([(a + .4, duration, brand, 52, y0 + 98, False)] if brand else []), (a + .8, duration, "লাইক • শেয়ার • সাবস্ক্রাইব" if s.bn else "Like • Share • Subscribe", 40, y0 + 166, False)]
        if mode == "mark" and song:
            s.quiet = [(p["b"] + .3, n["a"] - .2) for p, n in zip(s.blocks, s.blocks[1:]) if n["a"] - p["b"] > 3]

    def _lay(s, lines):
        L = s.L; tall = L is TALL
        for l in lines:
            ws = split_words(l); w = width(l["text"], L["fs"]); parts = [ws]
            if tall and w > L["max"] * 1.4 and len(ws) > 3:
                k = min(range(1, len(ws)), key=lambda i: abs(width(" ".join(x["text"] for x in ws[:i]), L["fs"]) / w - .5) - (.15 if re.search(r"[,;।]$", ws[i - 1]["text"]) else 0)); parts = [ws[:k], ws[k:]]
            for p in parts:
                t = " ".join(x["text"] for x in p); fs = L["fs"] * min(1, L["max"] / width(t, L["fs"])); at = 0
                for x in p: at = t.index(x["text"], at); x["x0"] = width(t[:at], fs); at += len(x["text"]); x["x1"] = width(t[:at], fs)
                s.lines.append(dict(text=t, words=p, start=p[0]["start"], end=p[-1]["end"], fs=fs, w=width(t, fs)))
        for l in s.lines:
            if s.blocks and l["start"] - s.blocks[-1]["e"] < 3.2: s.blocks[-1]["L"].append(l); s.blocks[-1]["e"] = l["end"]
            else: s.blocks.append(dict(L=[l], s=l["start"], e=l["end"]))
        for i, b in enumerate(s.blocks):
            b["a"] = min(max(s.blocks[i - 1]["b"] + .2 if i else 0, b["s"] - BEAT * 4 - .3), b["s"] - .25); b["b"] = b["e"] + 1.1; b["turn"] = [clamp(l["start"] - .3, q["end"] - .08, max(q["end"] - .08, l["start"] - .12)) for q, l in zip(b["L"], b["L"][1:])]

    def art(s, key, *a, **k):
        if key not in s.store:
            if len(s.store) > 14: s.store.pop(next(iter(s.store)))
            s.store[key] = picture(*a, **k)
        return s.store[key]

    def line(s, g, l, d, t, a):
        """d: 0 active, 1 next, 2 waiting, below 0 sung and leaving."""
        import cv2
        L = s.L; via = lambda v: v[0] if d <= 0 else lerp(v[0], v[1], d) if d < 1 else lerp(v[1], v[2], d - 1) if d < 2 else v[2]; m = min(1.25, L["fs"] / l["fs"]); sc = via((1, L["small"][0] * m, L["small"][1] * m)); y = via(L["y"]) + (d * 46 if d < 0 else (d - 2) * 16 if d > 2 else 0); al = clamp(1 + d * 1.9) if d < 0 else .42 * clamp(3 - d) if d > 2 else via((1, .72, .42))
        if al * a < .01: return
        z = l["fs"] * s.k; e = ((16, 8, 4), .62); white, pad, by = s.art(("w", id(l)), l["text"], z, CREAM, e, [((0, 0, 0), 15, .95), ((0, 0, 0), 6, .7)], scale=s.k); x = 0.
        for w in l["words"]:
            if t >= w["end"]: x = w["x1"]; continue
            if t >= w["start"]: x = lerp(w["x0"], w["x1"], (t - w["start"]) / max(.05, w["end"] - w["start"]))
            break
        x *= s.k; p = white
        if x > 0:
            gold = s.art(("g", id(l)), l["text"], z, GOLD, ((74, 34, 4), .85), [((255, 176, 62), 13, .6)], scale=s.k)[0]; f = 16 * s.k; u = np.clip((pad + x + f - np.arange(white.shape[1])) / (2 * f), 0, 1).astype("f4")[None, :, None] if x < l["w"] * s.k - 1 else 1.; p = white * (1 - u) + gold * u
        sx = s.k * L["w"] / 2 - (l["w"] * s.k / 2 + pad) * sc; sy = y * s.k - by * sc
        if sc < .999: p = cv2.resize(p, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA)
        blit(g, p, sx, sy, al * a)
        if abs(d) < .3 and (w := next((q for q in l["words"] if q["start"] <= t < q["end"]), None)): dot(g, sx + pad + x, sy + by - l["fs"] * s.k * 1.02 - 12 * s.k * abs(math.sin((t - w["start"]) * 5)), 11 * s.k, (255, 213, 79), a, 5 * s.k)

    def text(s, g, t, size, y, a, gold=False):
        size *= min(1, s.L["w"] * .88 / width(t, size, gold)) * s.k
        p, pad, by = s.art((t, round(size), gold), t, size, *((((0, (255, 247, 214)), (.5, (255, 205, 84)), (1, (240, 138, 38))), ((62, 28, 6), .95), [((0, 0, 0), 12, .8)]) if gold else (CREAM, ((10, 8, 8), .7), [((0, 0, 0), 7, .85)])), galada=gold, scale=s.k); blit(g, p, s.k * s.L["w"] / 2 - p.shape[1] / 2, y * s.k - by, a)

    def dark(s, t):
        """How much the lower part of the picture steps back at time t, 0 to 1."""
        k = .35 if s.mode == "mark" and s.lines else 0.
        for b in s.blocks: k = max(k, min(ease((t - b["a"]) / .5), ease((b["b"] - t) / .7)))
        for a, b, *_ in s.title + s.end: k = max(k, min(ease((t - a) / .7), ease((b - t) / .6)))
        for a, b, _ in s.said: k = max(k, .6 * min(ease((t - a) / .3), ease((b - t) / .3)))
        return k

    def draw(s, g, t):
        for a, b, x, size, y, gold in s.title + s.end:
            if a <= t < b: s.text(g, x, size, y, min(ease((t - a) / .8), 1 if b >= s.dur - .01 else ease((b - t) / .6)), gold)
        for a, b, x in s.said:
            if a <= t < b: s.text(g, x, 54, s.L["sub"], min(ease((t - a) / .15), ease((b - t) / .15)))
        for a, b in s.quiet:
            if a <= t < b: s.text(g, "♪ মিউজিক ♪" if s.bn else "♪ Music ♪", 50, s.L["y"][1], .7 * min(ease((t - a) / .5), ease((b - t) / .5)))
        b = next((b for b in s.blocks if b["a"] <= t < b["b"]), None)
        if not b: return
        a = min(ease((t - b["a"]) / .5), ease((b["b"] - t) / .7)); p = 0.
        for i, u in enumerate(b["turn"]):
            if t >= u: p = i + ease((t - u) / .38)
        for j, l in sorted(enumerate(b["L"]), key=lambda q: -abs(q[0] - p)):
            if -1 < j - p < 3: s.line(g, l, j - p, t, a)
        if t < b["s"] and b["s"] - b["a"] > BEAT * 2:
            for i in range(4): on = (b["s"] - t) / BEAT < 4 - i; dot(g, (s.L["w"] / 2 + (i - 1.5) * 64) * s.k, s.L["dots"] * s.k, (15 if on else 9) * s.k, (255, 213, 79) if on else CREAM, a * (1 if on else .45), 7 * s.k)
