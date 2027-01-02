"""The plan: one JSON file that says what the website and the app hold."""
import json
import re
from pathlib import Path

from . import KITS, Stop, color, look

ICONS = json.loads((KITS / "icons.json").read_text(encoding="utf-8"))
WORDS = json.loads((KITS / "words.json").read_text(encoding="utf-8"))
ITEM = "title! text meta price tag icon image alt to"
# name: (what it is for, its fields, the fields of one item). ! means: must be there
BLOCKS = {
    "hero": ("The first thing people see: one promise, one main button", "title! text button to button2 to2 image alt", ""),
    "text": ("A paragraph or two, with or without a heading", "title text!", ""),
    "button": ("One action. kind: main, soft or plain", "label! to! kind icon", ""),
    "list": ("Rows to choose from. search adds a working search field", "title items! search empty", ITEM),
    "cards": ("Things with pictures. shape: wide, tall or row (slides sideways)", "title items! search empty shape", ITEM),
    "steps": ("How it works, in order", "title items!", "title! text"),
    "stats": ("Two to four key numbers. Only real ones", "title items!", "value! label!"),
    "chart": ("Bars over time or per group", "title unit items!", "label! value!"),
    "form": ("Ask for data. Needs connect.forms to really send", "name! title text fields! button! done!", "name! label! type required hint options"),
    "login": ("Account screens. mode: login, signup or forgot", "mode! title text to", ""),
    "image": ("One picture", "image! alt! text", ""),
    "gallery": ("Many pictures", "title items!", "image! alt!"),
    "quote": ("Words of a real person. Never invent one", "text! who!", ""),
    "plans": ("Prices. Mark one as best at most", "title items!", "name! price! per points button to best"),
    "faq": ("Real questions, short answers", "title items!", "q! a!"),
    "profile": ("Who is signed in, or a person", "name! text image alt", ""),
    "settings": ("Rows that change or open something. kind: link, switch, value or danger", "title items!", "label! kind to value icon"),
    "slots": ("Choose a day and a time", "title days! times! button to", ""),
    "chat": ("Messages and a field to write", "items! placeholder", "text! me time"),
    "banner": ("A short notice. tone: info, good or warn", "text! tone button to", ""),
    "cart": ("Things to buy with amounts and a total that adds up", "items! currency button to", "title! price! qty image alt"),
    "place": ("Address, hours, phone, map link", "title address! hours phone email map", ""),
    "state": ("Nothing here, error, offline, loading or done", "kind! title! text button to", ""),
}
FIELD_TYPES = ("text", "email", "tel", "number", "date", "time", "password", "long", "choice", "check")
CHOICES = {("button", "kind"): ("main", "soft", "plain"), ("cards", "shape"): ("wide", "tall", "row"), ("login", "mode"): ("login", "signup", "forgot"),
           ("banner", "tone"): ("info", "good", "warn"), ("state", "kind"): ("empty", "error", "offline", "loading", "done")}
TOP = {"name", "short", "slogan", "version", "lang", "app_id", "look", "connect", "contact", "site", "app", "assumed", "type", "words"}


def names(spec):
    return [f.rstrip("!") for f in spec.split()]


def needed(spec):
    return [f[:-1] for f in spec.split() if f.endswith("!")]


def load(path):
    path = Path(path)
    if path.is_dir():
        path = path / "plan.json"
    try:
        plan = json.loads(path.read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        raise Stop("No plan at %s. Start one: builder.py new FOLDER --type shop --name \"My shop\"" % path)
    except ValueError as e:
        raise Stop("%s is not valid JSON: %s" % (path, e))
    if not isinstance(plan, dict):
        raise Stop("The plan must be a JSON object")
    return plan, path.parent


def parts(plan):
    """('site' or 'app', key, screen) for everything that can be opened."""
    for part, sub in (("site", "pages"), ("app", "screens")):
        for key, s in ((plan.get(part) or {}).get(sub) or {}).items():
            yield part, key, s


def words(plan):
    return {**WORDS["en"], **WORDS.get(str(plan.get("lang", "en")).split("-")[0], {}), **(plan.get("words") or {})}


def version(plan):
    v = str(plan.get("version", "1.00"))
    return v if re.search("[A-Za-z]", v) else "v" + v


def send_url(plan, native=False):
    """Where forms go: "" when nothing is connected."""
    f = (plan.get("connect") or {}).get("forms") or ""
    url = str((plan.get("site") or {}).get("url") or "").rstrip("/")
    return f if f != "php" else (url + "/form.php" if native and url.startswith("https://") else "" if native else "form.php")


def outside(to):
    return bool(re.match(r"(https://|http://|mailto:|tel:)", to))


def strings(x, where=""):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from strings(v, where + "." + str(k) if where else str(k))
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from strings(v, "%s[%d]" % (where, i + 1))
    elif isinstance(x, str):
        yield where, x


def check(plan, folder=None):
    """Two lists: what stops the build, and what must be fixed before launch."""
    bad, todo = [], []
    if not isinstance(plan.get("name"), str) or not plan.get("name").strip():
        bad.append("name is missing")
    for k in set(plan) - TOP:
        bad.append("unknown part %r. Known: %s" % (k, ", ".join(sorted(TOP))))
    if not plan.get("site") and not plan.get("app"):
        bad.append("a plan needs site, app or both")
    if not re.fullmatch(r"([A-Za-z]{1,6}-)?v?\d+(\.\d+){1,2}", str(plan.get("version", "1.00"))):
        bad.append("version must look like 1.00 or CL-v1.00")
    if "app_id" in plan and not re.fullmatch(r"[a-z][a-z0-9]*(\.[a-z][a-z0-9]*){1,}", str(plan["app_id"])):
        bad.append("app_id must look like com.company.app: small letters and digits only")
    lang = str(plan.get("lang", "en")).split("-")[0]
    if not re.fullmatch(r"[a-z]{2,3}(-[A-Za-z0-9]{2,8})*", str(plan.get("lang", "en"))):
        bad.append("lang must be a language code like en, bn or en-GB")
    if set(plan.get("words") or {}) - set(WORDS["en"]):
        bad.append("words: unknown names %s" % sorted(set(plan["words"]) - set(WORDS["en"])))
    if lang not in WORDS and set(WORDS["en"]) - set(plan.get("words") or {}):
        todo.append("words: translate the small texts (Back, Search, Forgot password ...) into %s. Names: builder.py words" % lang)
    forms = (plan.get("connect") or {}).get("forms") or ""
    if forms and forms != "php" and not forms.startswith("https://"):
        bad.append("connect.forms must be php or an https address")
    if forms == "php" and not re.fullmatch(r"[^@\s\[\]]+@[^@\s\[\]]+\.[^@\s\[\]]+", str((plan.get("contact") or {}).get("email", ""))):
        bad.append("connect.forms is php, so contact.email must be the real mailbox")
    if (plan.get("connect") or {}).get("login") and not plan["connect"]["login"].startswith("https://"):
        bad.append("connect.login must be an https address")
    try:
        todo += color.weak(look.look(plan)["colors"])
    except Stop as e:
        bad.append(str(e))
    keys = {p: {k for q, k, _ in parts(plan) if q == p} for p in ("site", "app")}
    modes = {p: set() for p in keys}
    for part, key, s in parts(plan):
        at = "%s/%s" % (part, key)
        if not re.fullmatch(r"[a-z][a-z0-9-]*", key) or key in ("404", "index"):
            bad.append("%s: use small letters, digits and - for the key" % at)
        if not isinstance(s, dict) or not isinstance(s.get("blocks"), list):
            bad.append("%s needs a list called blocks" % at)
            continue
        if not s.get("title"):
            bad.append("%s needs a title" % at)
        for f in set(s) - {"title", "blocks", *(("description",) if part == "site" else ("icon", "tab", "kind"))}:
            bad.append("%s: unknown field %r" % (at, f))
        if s.get("kind", "push") not in ("push", "modal"):
            bad.append("%s: kind must be push or modal" % at)
        if part == "site" and not s.get("description"):
            todo.append("%s: write a description for search engines" % at)
        if s.get("icon") and s["icon"] not in ICONS:
            bad.append("%s: no icon called %r" % (at, s["icon"]))

        def target(to, where):
            if not isinstance(to, str) or not (outside(to) or to == "back" or to in keys[part]):
                bad.append("%s: %r goes nowhere. Use a key of this part, back, or https://, mailto:, tel:" % (where, to))
        for n, b in enumerate(s["blocks"], 1):
            kind = b.get("block") if isinstance(b, dict) else None
            here = "%s block %d (%s)" % (at, n, kind)
            if kind not in BLOCKS:
                bad.append("%s: no such block. There are: %s" % (here, ", ".join(BLOCKS)))
                continue
            _, spec, item = BLOCKS[kind]
            for f in set(b) - set(names(spec)) - {"block"}:
                bad.append("%s: unknown field %r. Known: %s" % (here, f, " ".join(names(spec))))
            for f in needed(spec):
                if b.get(f) in (None, "", []):
                    bad.append("%s: %s is missing" % (here, f))
            for (bk, f), ok in CHOICES.items():
                if bk == kind and b.get(f) is not None and b[f] not in ok:
                    bad.append("%s: %s must be one of %s" % (here, f, ", ".join(ok)))
            rows = b.get("fields" if kind == "form" else "items") or []
            if not isinstance(rows, list):
                bad.append("%s: items must be a list" % here)
                rows = []
            for i, r in enumerate(rows, 1):
                if not isinstance(r, dict):
                    bad.append("%s item %d must be an object" % (here, i))
                    continue
                for f in set(r) - set(names(item)):
                    bad.append("%s item %d: unknown field %r. Known: %s" % (here, i, f, " ".join(names(item))))
                for f in needed(item):
                    if r.get(f) in (None, ""):
                        bad.append("%s item %d: %s is missing" % (here, i, f))
                if kind == "form" and r.get("type", "text") not in FIELD_TYPES:
                    bad.append("%s field %d: type must be one of %s" % (here, i, ", ".join(FIELD_TYPES)))
                if kind == "form" and r.get("type") == "choice" and not r.get("options"):
                    bad.append("%s field %d: a choice needs options" % (here, i))
                if kind in ("chart", "cart") and not isinstance(r.get("value" if kind == "chart" else "price"), (int, float)):
                    bad.append("%s item %d: needs a plain number" % (here, i))
            for x in [b, *[r for r in rows if isinstance(r, dict)]]:
                for f in ("to", "to2"):
                    if x.get(f) is not None:
                        target(x[f], here)
                if x.get("icon") and x["icon"] not in ICONS:
                    bad.append("%s: no icon called %r" % (here, x["icon"]))
                if x.get("image"):
                    if not x.get("alt"):
                        todo.append("%s: the picture %s needs alt text" % (here, x["image"]))
                    if folder and not picture(folder, x["image"]):
                        todo.append("%s: picture not found: %s. A tinted panel is shown" % (here, x["image"]))
                for lab, to in (("button", "to"), ("button2", "to2")):
                    if kind not in ("form", "state", "slots", "cart") and x.get(lab) and not x.get(to):
                        bad.append("%s: %s has no %s" % (here, lab, to))
            if kind == "login":
                modes[part].add(b.get("mode"))
            if kind == "form" and not (plan.get("connect") or {}).get("forms"):
                todo.append("%s: this form cannot send yet (connect.forms is empty)" % here)
        if sum(1 for b in s["blocks"] if isinstance(b, dict) and b.get("block") == "hero") > 1:
            bad.append("%s: one hero on a page, not more" % at)
    for part, m in modes.items():
        if m & {"login", "signup"} and "forgot" not in m:
            bad.append("%s: a login needs a screen with a login block, mode forgot" % part)
        if m and not (plan.get("connect") or {}).get("login"):
            todo.append("%s: sign in is only a preview (connect.login is empty)" % part)
        if "signup" in m and part == "app" and not any(i.get("kind") == "danger" and "delete" in i.get("label", "").lower() or i.get("to") == "delete-account"
                                                      for _, k, s in parts(plan) for b in s.get("blocks") or [] if isinstance(b, dict) and b.get("block") == "settings"
                                                      for i in b.get("items") or [] if isinstance(i, dict)):
            todo.append("app: people can sign up, so both stores want a way to delete the account inside the app")
    app, site = plan.get("app") or {}, plan.get("site") or {}
    if app:
        tabs = app.get("tabs") or []
        if not keys["app"]:
            bad.append("app needs screens")
        if len(tabs) not in (0, 2, 3, 4, 5):
            bad.append("app.tabs: two to five tabs, or none")
        for t in tabs:
            if t not in keys["app"]:
                bad.append("app.tabs: no screen called %r" % t)
            elif not app["screens"][t].get("icon"):
                bad.append("app/%s is a tab and needs an icon" % t)
        if app.get("start") and app["start"] not in keys["app"]:
            bad.append("app.start: no screen called %r" % app["start"])
        if not plan.get("app_id") or "example" in plan["app_id"]:
            todo.append("app_id: choose the real one before the first store upload. It can never change")
    if site:
        if "home" not in keys["site"]:
            bad.append("site needs a page called home")
        for t in site.get("menu") or []:
            if t not in keys["site"]:
                bad.append("site.menu: no page called %r" % t)
        if "privacy" not in keys["site"]:
            todo.append("site: add a page called privacy. Stores and UK and EU law ask for it")
        if not str(site.get("url", "")).startswith("https://"):
            todo.append("site.url: the real https address is missing, so there is no sitemap yet")
    gaps = [w for w, t in strings(plan) if re.search(r"\[[^\]]{2,}\]|lorem ipsum", t, re.I)]
    if gaps:
        todo.append("%d texts are still [placeholders]: %s%s" % (len(gaps), ", ".join(gaps[:4]), " ..." if len(gaps) > 4 else ""))
    dash = [w for w, t in strings(plan) if re.search("[\u2013\u2014]", t)]
    if dash:
        todo.append("long dashes in %s" % ", ".join(dash[:5]))
    return list(dict.fromkeys(bad)), list(dict.fromkeys(todo))


def picture(folder, name):
    """The file of a picture, only from inside the project."""
    root = Path(folder).resolve()
    for base in (root / "pictures", root):
        p = (base / str(name)).resolve()
        if p.is_file() and root in p.parents and p.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp", ".svg", ".gif"):
            return p


def ready(path):
    """Load and stop with a clear list when the plan cannot be built."""
    plan, folder = load(path)
    bad, todo = check(plan, folder)
    if bad:
        raise Stop("The plan has %d mistakes:\n- %s" % (len(bad), "\n- ".join(bad)))
    return plan, folder, todo
