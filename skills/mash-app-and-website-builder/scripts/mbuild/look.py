"""The looks: shape, type and density. One look gives the same feel on web, Expo and Flutter."""
import io
import json
import re
import tarfile
import urllib.request
from pathlib import Path

from . import Stop, color

LOOKS = {
    "calm": {"say": "Quiet and trustworthy. Health, finance, services.", "card": 18, "control": 12, "head": "Figtree", "body": "Figtree", "weight": 600,
             "track": -0.02, "tint": .007, "warm": None, "border": 0, "hero": "split", "gap": 1.0, "caps": False},
    "crisp": {"say": "Exact and compact. Tools, dashboards, B2B.", "card": 6, "control": 5, "head": "IBM Plex Sans", "body": "IBM Plex Sans", "weight": 600,
              "track": -0.015, "tint": .004, "warm": None, "border": 1, "hero": "split", "gap": .86, "caps": False},
    "bold": {"say": "Loud and square. Sport, events, fashion, music.", "card": 0, "control": 0, "head": "Archivo", "body": "Archivo", "weight": 800,
             "track": -0.035, "tint": .003, "warm": None, "border": 2, "hero": "poster", "gap": 1.05, "caps": False},
    "paper": {"say": "Warm and bookish. Food, craft, hotels, writing.", "card": 3, "control": 3, "head": "Bitter", "body": "Public Sans", "weight": 500,
              "track": -0.02, "tint": .012, "warm": 80, "border": 1, "hero": "wide", "gap": 1.15, "caps": False},
    "vivid": {"say": "Colourful and friendly. Learning, kids, social, delivery.", "card": 24, "control": 16, "head": "Bricolage Grotesque", "body": "Onest", "weight": 700,
              "track": -0.025, "tint": .018, "warm": None, "border": 0, "hero": "poster", "gap": 1.0, "caps": False},
    "glass": {"say": "Clear panes over pictures. Travel, music, premium products.", "card": 20, "control": 14, "head": "Sora", "body": "Hanken Grotesk", "weight": 600,
              "track": -0.03, "tint": .014, "warm": None, "border": 1, "hero": "pane", "gap": 1.0, "caps": False},
}
# Scripts that the fonts above do not have
SCRIPTS = {"bn": "Hind Siliguri", "as": "Hind Siliguri", "hi": "Hind", "mr": "Hind", "ar": "IBM Plex Sans Arabic", "ur": "IBM Plex Sans Arabic", "fa": "Vazirmatn",
           "ta": "Hind Madurai", "gu": "Hind Vadodara", "pa": "Hind Jalandhar", "he": "Rubik"}
RTL = {"ar", "ur", "fa", "he"}
WEIGHTS = {400: "Regular", 500: "Medium", 600: "SemiBold", 700: "Bold", 800: "ExtraBold"}
SPACE = [4, 8, 12, 16, 24, 32, 48, 72]


def look(plan):
    l = plan.get("look") or {}
    style = l.get("style", "calm")
    if style not in LOOKS:
        raise Stop("No look called %r. There are: %s" % (style, ", ".join(LOOKS)))
    o = {**LOOKS[style], "style": style}
    for k in ("card", "control", "head", "body", "weight", "hero", "border", "gap"):
        if k in l:
            o[k] = l[k]
    own = SCRIPTS.get(str(plan.get("lang", "en")).split("-")[0])
    if own and "head" not in l:
        o["head"] = own
        o["weight"] = min(o["weight"], 700)
        o["track"] = 0
    if own and "body" not in l:
        o["body"] = own
    o["colors"] = color.palette(l.get("brand", "#0b6e4f"), l.get("accent"), o["tint"], o["warm"])
    o["rtl"] = str(plan.get("lang", "en")).split("-")[0] in RTL
    return o


def faces(o):
    """(family, weight) for every font file that is used."""
    return list(dict.fromkeys([(o["head"], o["weight"]), (o["body"], 400), (o["body"], 600)]))


def file_of(family, weight):
    return "%s-%d.ttf" % (re.sub(r"\W", "", family), weight)


def fetch_fonts(o, folder, say=print):
    """Open licence fonts from the npm registry into folder. Returns the files that are there. No network: system fonts are used."""
    folder = Path(folder)
    got = {}
    for family in dict.fromkeys(f for f, _ in faces(o)):
        want = [w for f, w in faces(o) if f == family]
        if all((folder / file_of(family, w)).is_file() for w in want):
            got.update({(family, w): folder / file_of(family, w) for w in want})
            continue
        pkg = "@expo-google-fonts/" + re.sub(r"[^a-z0-9]+", "-", family.lower())
        try:
            with urllib.request.urlopen("https://registry.npmjs.org/%s/latest" % pkg, timeout=20) as r:
                url = json.load(r)["dist"]["tarball"]
            if not url.startswith("https://registry.npmjs.org/"):
                raise OSError("unexpected address")
            with urllib.request.urlopen(url, timeout=60) as r:
                tar = tarfile.open(fileobj=io.BytesIO(r.read()), mode="r:gz")
            folder.mkdir(parents=True, exist_ok=True)
            for m in tar.getmembers():
                hit = re.search(r"/(\d{3})\w+/\w+_(\d{3})[A-Za-z]+\.ttf$", m.name)
                if hit and int(hit[1]) in want:
                    (folder / file_of(family, int(hit[1]))).write_bytes(tar.extractfile(m).read())
                    got[family, int(hit[1])] = folder / file_of(family, int(hit[1]))
                elif m.name.endswith("LICENSE_FONT"):
                    (folder / ("LICENSE-%s.txt" % re.sub(r"\W", "", family))).write_bytes(tar.extractfile(m).read())
        except (OSError, KeyError, ValueError, tarfile.TarError) as e:
            say("Font %s not loaded (%s). The system font is used." % (family, e))
    return got
