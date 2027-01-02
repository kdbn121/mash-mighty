"""One brand colour in, a full light and dark palette out. Every text colour is checked for contrast."""
import math
import re

from . import Stop


def _lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _gam(c):
    return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def rgb(h):
    h = str(h).strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if not re.fullmatch(r"[0-9a-fA-F]{6}", h):
        raise Stop("Not a colour: %r. Write it like #0b6e4f" % h)
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def to_lch(h):
    r, g, b = map(_lin, rgb(h))
    l = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    a = 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s
    bb = 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s
    return 0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s, math.hypot(a, bb), math.degrees(math.atan2(bb, a)) % 360


def _raw(L, C, H):
    a, b = C * math.cos(math.radians(H)), C * math.sin(math.radians(H))
    l, m, s = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3, (L - 0.1055613458 * a - 0.0638541728 * b) ** 3, (L - 0.0894841775 * a - 1.2914855480 * b) ** 3
    return (4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s, -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
            -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s)


def lch(L, C, H):
    """OKLCH to hex. Colour strength drops until the screen can show it."""
    L = min(1, max(0, L))
    while C > 0 and any(c < -0.0005 or c > 1.0005 for c in _raw(L, C, H)):
        C = max(0, C - 0.004)
    return "#" + "".join("%02x" % round(255 * min(1, max(0, _gam(max(0, c))))) for c in _raw(L, C, H))


def _lum(h):
    r, g, b = map(_lin, rgb(h))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    x, y = sorted((_lum(a), _lum(b)), reverse=True)
    return (x + 0.05) / (y + 0.05)


def readable(L, C, H, grounds, want=4.5):
    """The colour nearest to L that can be read on every ground."""
    dark_ground = sum(map(_lum, grounds)) / len(grounds) < 0.18
    step = 0.01 if dark_ground else -0.01
    while 0 < L < 1 and min(contrast(lch(L, C, H), g) for g in grounds) < want:
        L += step
    return lch(L, C, H)


def palette(brand, accent=None, tint=0.008, warm=None):
    """tint: how much colour the greys carry. warm: hue of the greys, else the brand's."""
    L, C, H = to_lch(brand)
    aL, aC, aH = to_lch(accent) if accent else (0.75, max(0.09, C * 0.8), (H + 150) % 360)
    nH = H if warm is None else warm
    out = {}
    for mode in ("light", "dark"):
        d = mode == "dark"
        bg, surface, raised = ((lch(0.175, tint * 1.1, nH), lch(0.215, tint * 1.3, nH), lch(0.26, tint * 1.5, nH)) if d
                               else (lch(0.985, tint * .32, nH), lch(0.958, tint * .8, nH), "#ffffff"))
        grounds = [bg, surface, raised]
        # the brand stays as given when white or near-black can be read on it
        main = lch(min(max(L, 0.62), 0.82), C, H) if d else "#" + "".join("%02x" % round(c * 255) for c in rgb(brand))
        on = max(("#ffffff", lch(0.17, min(C, .03), H)), key=lambda c: contrast(c, main))
        mL, mC, mH = to_lch(main)
        while contrast(on, main) < 4.5:  # middle tones: one small step away from the text colour
            mL += -0.005 if on == "#ffffff" else 0.005
            main = lch(mL, mC, mH)
        soft = lch(0.30, min(C, .07), H) if d else lch(0.935, min(C, .045), H)
        pop = lch(min(max(aL, .68), .85), aC, aH) if d else lch(aL, aC, aH)
        p = {"bg": bg, "surface": surface, "raised": raised,
             "line": lch(0.34, tint * 2, nH) if d else lch(0.895, tint * 1.5, nH),
             "edge": readable(0.5 if d else 0.66, tint * 2, nH, grounds, 3),
             "text": lch(0.955, tint, nH) if d else lch(0.21, tint * 2.5, nH),
             "muted": readable(0.72 if d else 0.52, tint * 2, nH, grounds),
             "brand": main, "onBrand": on, "link": readable(0.76 if d else min(L, 0.55), C, H, grounds),
             "soft": soft, "onSoft": readable(0.86 if d else 0.38, min(C, .1), H, [soft]),
             "accent": pop, "onAccent": max(("#ffffff", "#14110f"), key=lambda c: contrast(c, pop))}
        for name, hue in (("good", 152), ("warn", 75), ("bad", 25)):
            p[name] = readable(0.74 if d else 0.52, 0.15, hue, grounds)
            p[name + "Soft"] = lch(0.29, 0.05, hue) if d else lch(0.95, 0.035, hue)
            p["on" + name.title() + "Soft"] = readable(0.86 if d else 0.38, 0.09, hue, [p[name + "Soft"]])
        out[mode] = p
    return out


PAIRS = [("text", "bg"), ("text", "surface"), ("text", "raised"), ("muted", "bg"), ("muted", "surface"), ("muted", "raised"),
         ("link", "bg"), ("link", "raised"), ("onBrand", "brand"), ("onSoft", "soft"), ("onAccent", "accent"), ("bad", "raised"),
         ("onGoodSoft", "goodSoft"), ("onWarnSoft", "warnSoft"), ("onBadSoft", "badSoft")]


def weak(pal):
    """Pairs below 4.5 to 1. Empty is good."""
    return ["%s: %s on %s is %.1f" % (m, a, b, contrast(p[a], p[b])) for m, p in pal.items() for a, b in PAIRS if contrast(p[a], p[b]) < 4.5]
