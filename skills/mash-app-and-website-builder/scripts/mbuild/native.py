"""What Expo and Flutter share: pictures, props and keys."""
import io
import re
from pathlib import Path

from . import plan as plans

NAMES = {"hero": "Hero", "text": "Words", "button": "Action", "list": "Rows", "cards": "Cards", "steps": "Steps", "stats": "Stats", "chart": "Chart", "form": "Ask", "login": "Login",
         "image": "Photo", "gallery": "Gallery", "quote": "Quote", "plans": "Plans", "faq": "Faq", "profile": "Profile", "settings": "Settings", "slots": "Slots", "chat": "Chat",
         "banner": "Banner", "cart": "Cart", "place": "Place", "state": "Show"}


def start(plan):
    app = plan["app"]
    return app.get("start") or (app.get("tabs") or list(app["screens"]))[0]


def links(plan):
    """mode -> key of the account screens."""
    return {b["mode"]: k for p, k, s in plans.parts(plan) if p == "app" for b in s["blocks"] if b["block"] == "login"}


def full(s):
    return len(s["blocks"]) == 1 and s["blocks"][0]["block"] == "hero"


def props(b, plan):
    """The fields of a block as the kits want them."""
    p = {k: v for k, v in b.items() if k != "block"}
    if b["block"] == "cards" and "shape" in p:
        p["look"] = p.pop("shape")
    if b["block"] == "login":
        p["links"] = links(plan)
    if b["block"] == "place" and isinstance(p.get("hours"), str):
        p["hours"] = [p["hours"]]
    return p


def copy_pictures(plan, folder, out):
    """Every picture the app uses, small enough for a phone. Returns name -> file name."""
    done = {}

    def walk(x):
        if isinstance(x, dict):
            if isinstance(x.get("image"), str):
                take(x["image"])
            for v in x.values():
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)

    def take(name):
        src = plans.picture(folder, name)
        if name in done or not src or src.suffix.lower() == ".svg":
            return
        stem = re.sub(r"[^a-z0-9]+", "_", Path(name).stem.lower()).strip("_") or "picture"
        while stem in {Path(v).stem for v in done.values()}:
            stem += "_2"
        data, suffix = src.read_bytes(), src.suffix.lower()
        try:
            from PIL import Image, ImageOps
            im = ImageOps.exif_transpose(Image.open(io.BytesIO(data)))
            if suffix != ".gif":
                im.thumbnail((1600, 1600))
                f = io.BytesIO()
                (im if im.mode in ("RGB", "RGBA") else im.convert("RGB")).save(f, "WEBP", quality=84)
                data, suffix = f.getvalue(), ".webp"
        except ImportError:
            pass
        out.mkdir(parents=True, exist_ok=True)
        (out / (stem + suffix)).write_bytes(data)
        done[name] = stem + suffix
    walk(plan["app"])
    return done
