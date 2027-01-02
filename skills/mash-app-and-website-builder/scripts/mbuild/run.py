"""The jobs behind the commands and the MCP tools. Each returns text."""
import json
import re
import shutil
import subprocess
import sys
import zipfile
from collections import defaultdict
from pathlib import Path

from . import Stop, audit, look as looks, plan as plans, recipes


def new(kind, name, parts=("site", "app"), lang="en", brand=None, look=None, folder=None):
    if kind not in recipes.TYPES:
        raise Stop("No kind %r. There are:\n%s" % (kind, "\n".join("  %-11s %s" % (k, v["say"]) for k, v in recipes.TYPES.items())))
    p = recipes.new(kind, name, parts, lang, brand, look)
    bad, _ = plans.check(p)
    if bad:
        raise Stop("\n".join(bad))
    text = json.dumps(p, ensure_ascii=False, indent=1)
    if not folder:
        return text
    f = Path(folder) / "plan.json"
    if f.exists():
        raise Stop("%s is already there. I do not overwrite it" % f)
    (f.parent / "pictures").mkdir(parents=True, exist_ok=True)
    f.write_text(text + "\n", encoding="utf-8")
    return "Ready: %s\nNext: replace every [text] with the truth, put pictures into %s, then: make review %s" % (f, f.parent / "pictures", folder)


def blocks():
    t = ["BLOCKS (! = must be there)"]
    for n, (say, spec, item) in plans.BLOCKS.items():
        t.append("%-9s %s\n          fields: %s%s" % (n, say, spec, "\n          each %s: %s" % ("field" if n == "form" else "item", item) if item else ""))
    t.append("form field types: " + ", ".join(plans.FIELD_TYPES))
    t.append("LOOKS\n" + "\n".join("%-9s %s" % (k, v["say"]) for k, v in looks.LOOKS.items()))
    t.append("look also takes: brand, accent, card, control, head, body, weight, hero (split, poster, wide, pane), border")
    t.append("ICONS\n" + ", ".join(plans.ICONS))
    return "\n".join(t)


def plan_report(path):
    plan, folder = plans.load(path)
    bad, todo = plans.check(plan, folder)
    t = ["%d mistakes" % len(bad)] + ["- " + b for b in bad] if bad else ["The plan can be built."]
    if todo:
        t += ["Before launch:"] + ["- " + x for x in todo]
    return "\n".join(t)


def make(what, path, out=None, install=True):
    from . import expo, flutter, theme, web
    plan, folder, todo = plans.ready(path)
    o = looks.look(plan)
    say = []
    out = Path(out) if out else folder / {"review": "review.html"}.get(what, what)
    if what == "theme":
        return "Ready: %s\n%s" % (out, ", ".join(theme.write(plan, out)))
    need = {"site": "site", "webapp": "app", "expo": "app", "flutter": "app"}.get(what)
    if what not in ("review", "site", "webapp", "expo", "flutter"):
        raise Stop("I can make: review, site, webapp, expo, flutter, theme")
    if need and not plan.get(need):
        raise Stop("The plan has no part called %s" % need)
    fonts = looks.fetch_fonts(o, folder / "fonts", say.append)
    if what == "review":
        out.write_text(web.review(path, fonts, todo), encoding="utf-8")
        say.append("Ready: %s (%d KB). Open it in a browser. Show it before you build or upload anything." % (out, out.stat().st_size // 1024))
    elif what == "site":
        say.append("Ready: %s. Next: look %s" % (web.site(plan, folder, out, fonts), out))
    elif what == "webapp":
        say.append("Ready: %s. Needs https on the real server. Next: look %s" % (web.webapp(plan, folder, out, fonts), out))
    elif what == "expo":
        say.append("Ready: %s. Next, in that folder: npx expo start" % expo.make(plan, folder, out, fonts, install))
    else:
        where, done = flutter.make(plan, folder, out, fonts)
        say.append("Ready: %s. Next, in that folder: %sflutter pub get, flutter analyze, flutter test, flutter run" % (where, "" if done else "%s, " % flutter.create(plan)))
    if todo:
        say += ["Before launch:"] + ["- " + x for x in todo]
    return "\n".join(say)


def look_at(folder, out=None):
    from . import shots
    out = Path(out) if out else Path(folder).resolve().parent / ("shots-" + Path(folder).resolve().name)
    groups = defaultdict(list)
    for where, level, text in shots.run(folder, out):
        groups[level, text].append(where)
    t = ["Pictures: %s (%d). Open them and look: measuring does not see taste." % (out, len(list(out.glob("*.png"))))]
    for (level, text), places in sorted(groups.items()):
        t.append("%s %s  [%s%s]" % ("FIX " if level == "bad" else "look", text, places[0], ", %d more" % (len(places) - 1) if len(places) > 1 else ""))
    if not groups:
        t.append("No measured faults on any page, phone and computer, light and dark.")
    return "\n".join(t), sum(1 for k in groups if k[0] == "bad")


def audit_report(folder):
    if not Path(folder).is_dir():
        raise Stop("No folder at %s" % folder)
    found, n = audit.run(folder)
    t = ["%d files read. %d must be fixed, %d to look at." % (n, sum(f[0] == "bad" for f in found), sum(f[0] == "look" for f in found))]
    groups = defaultdict(list)
    for l, name, where, fix in found:
        groups[l, name, fix].append(where)
    t += ["%s %s\n     %s%s\n     %s" % ("FIX " if l == "bad" else "look", name, ", ".join(w[:3]), " and %d more files" % (len(w) - 3) if len(w) > 3 else "", fix) for (l, name, fix), w in groups.items()]
    t.append("This finds known patterns only. Who may see what on the server must be checked by hand.")
    return "\n".join(t), sum(f[0] == "bad" for f in found)


def pack(folder, path=None):
    """A zip with the version in its name, ready for a hosting file manager."""
    folder = Path(folder).resolve()
    if not folder.is_dir():
        raise Stop("No folder at %s" % folder)
    plan, _ = plans.load(path or folder.parent)
    name = re.sub(r"[^A-Za-z0-9]+", "-", plan["name"]).strip("-") or "app"
    out = folder.parent / ("%s-%s-%s.zip" % (name, folder.name, plans.version(plan)))
    if out.exists():
        raise Stop("%s is already there. Raise the version in plan.json, then build and pack again" % out.name)
    skip = audit.SKIP - {"build", "dist", "vendor"}
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(folder.rglob("*")):
            rel = p.relative_to(folder)
            if p.is_file() and not p.is_symlink() and not skip & set(rel.parts) and p.name != ".mash-build" and not p.name.startswith(".env"):
                z.write(p, rel.as_posix())
    return "Ready: %s (%d KB)" % (out, out.stat().st_size // 1024)


def doctor():
    def ver(cmd, *args):
        exe = shutil.which(cmd)
        if not exe:
            return None
        try:
            r = subprocess.run([exe, *args], capture_output=True, text=True, timeout=60, encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
            return ((r.stdout or r.stderr).strip().splitlines() or ["yes"])[0][:60]
        except (OSError, subprocess.SubprocessError):
            return "there, but it does not answer"

    def has(mod):
        import importlib.util
        return "yes" if importlib.util.find_spec(mod) else None
    rows = [("Python", sys.version.split()[0], "everything", ""), ("Pillow", has("PIL"), "pictures and app icons", "pip install pillow"),
            ("Playwright", has("playwright"), "look", "pip install playwright, then python -m playwright install chromium"), ("fonttools, brotli", "yes" if has("fontTools") and has("brotli") else None, "smaller web fonts (optional)", "pip install fonttools brotli"),
            ("Node.js", ver("node", "--version"), "make expo", "https://nodejs.org (LTS)"), ("Flutter", ver("flutter", "--version"), "make flutter", "https://docs.flutter.dev/get-started/install"),
            ("Java", ver("java", "-version"), "Android builds on this computer", "comes with Android Studio: https://developer.android.com/studio"), ("Git", ver("git", "--version"), "saving versions", "https://git-scm.com/downloads")]
    if sys.platform == "darwin":
        rows.append(("Xcode", ver("xcodebuild", "-version"), "iPhone builds on this computer", "Mac App Store"))
    return "\n".join("%-8s %-18s %-34s %s" % ("ok" if v else "MISSING", n, "for " + why, v or get) for n, v, why, get in rows) + "\nNo Mac is needed for iPhone: npx eas-cli@latest build works in the cloud."
