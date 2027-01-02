"""Plan to web: a website of real pages, an installable web app, and one review file with both inside."""
import base64
import html
import io
import json
import re
import shutil
from pathlib import Path

from . import KITS, __version__, look as looks, plan as plans
from .plan import ICONS

MARK = "Made by MASH App and Website Builder"
FILES = ("text", "json", "css", "js", "php")


def e(x):
    return html.escape(str(x), quote=True)


def kebab(k):
    return re.sub(r"([A-Z])", lambda m: "-" + m[1].lower(), k)


def icon(name, more="", label=None):
    a = ' role="img" aria-label="%s"' % e(label) if label else ' aria-hidden="true"'
    return '<svg class="ic%s" viewBox="0 -960 960 960"%s><path d="%s"/></svg>' % (" " + more if more else "", a, ICONS[name]["d"])


def prose(t):
    return "".join("<p>%s</p>" % e(p.strip()).replace("\n", "<br>") for p in re.split(r"\n\s*\n", str(t)) if p.strip())


def js_json(x):
    return json.dumps(x, ensure_ascii=False).replace("<", "\\u003c")


def tokens_css(o, fonts=None):
    """fonts: {(family, weight): url}"""
    out = ["/* %s */" % MARK]
    for (fam, w), url in (fonts or {}).items():
        out.append('@font-face{font-family:"%s";font-weight:%d;font-display:swap;src:url(%s)}' % (fam, w, url))

    def block(sel, p):
        return sel + "{" + ";".join("--%s:%s" % (kebab(k), v) for k, v in p.items()) + ";--brand-solid:%s}" % p["brand"]
    fall = "system-ui,-apple-system,Segoe UI,Roboto,Noto Sans,sans-serif"
    head_fall = "Georgia,serif" if o["head"] == "Bitter" else fall
    out.append(":root{--head:'%s',%s;--body:'%s',%s;--head-weight:%d;--track:%sem;--card:%dpx;--control:%dpx;--bw:%dpx;--sec:calc(clamp(56px,7.4vw,112px)*%s)}"
               % (o["head"], head_fall, o["body"], fall, o["weight"], o["track"], o["card"], o["control"], o["border"], o["gap"]))
    dark, light = o["colors"]["dark"], o["colors"]["light"]
    out += [block(":root", light), "@media(prefers-color-scheme:dark){%s}" % block(":root:not([data-theme=light])", dark), block(":root[data-theme=dark]", dark)]
    return "\n".join(out) + "\n"


class Page:
    """Draws blocks. single: all screens live in one document and links only switch them."""

    def __init__(self, plan, o, part, folder, out=None, single=False, review=False):
        self.plan, self.o, self.part, self.folder, self.out, self.single, self.review = plan, o, part, folder, out, single, review
        self.w, self.n, self.pics = plans.words(plan), 0, {}
        self.login = ((plan.get("connect") or {}).get("login") or "").rstrip("/")

    def id(self, name="f"):
        self.n += 1
        return "%s%d" % (name, self.n)

    def href(self, to):
        if plans.outside(to):
            return 'href="%s"%s' % (e(to), ' rel="noopener"' if to.startswith("http") else "")
        if to == "back" or self.single:
            return 'href="#%s" data-to="%s"' % (e(to), e(to))
        return 'href="%s"' % ("index.html" if to == "home" else e(to) + ".html")

    def pic(self, x, more="", eager=False, inner="", fallback="image"):
        got = self.picture(x.get("image")) if x.get("image") else None
        if not got:
            return '<div class="pic none %s"%s>%s%s</div>' % (more, ' role="img" aria-label="%s"' % e(x["alt"]) if x.get("alt") else "", icon(x.get("icon") or fallback), inner)
        url, w, h = got
        return '<div class="pic %s"><img src="%s" alt="%s"%s%s>%s</div>' % (more, url, e(x.get("alt", "")), ' width="%d" height="%d"' % (w, h) if w else "",
                                                                         ' fetchpriority="high"' if eager else ' loading="lazy" decoding="async"', inner)

    def picture(self, name):
        if name in self.pics:
            return self.pics[name]
        src = plans.picture(self.folder, name)
        if not src:
            return None
        data, suffix, size = src.read_bytes(), src.suffix.lower(), (0, 0)
        if suffix != ".svg":
            try:
                from PIL import Image, ImageOps
                im = ImageOps.exif_transpose(Image.open(io.BytesIO(data)))
                if suffix != ".gif":
                    im.thumbnail((1000, 1000) if self.review else (1800, 1800))
                    f = io.BytesIO()
                    (im if im.mode in ("RGB", "RGBA") else im.convert("RGBA" if "A" in im.mode or "transparency" in im.info else "RGB")).save(f, "WEBP", quality=80 if self.review else 84)
                    data, suffix = f.getvalue(), ".webp"
                size = im.size
            except ImportError:
                pass
        if self.out:
            to = self.out / "pictures" / (re.sub(r"[^\w.-]+", "-", Path(name).stem) + suffix)
            to.parent.mkdir(parents=True, exist_ok=True)
            to.write_bytes(data)
            url = "pictures/" + to.name
        else:
            kind = {".jpg": "jpeg", ".jpeg": "jpeg", ".svg": "svg+xml"}.get(suffix, suffix[1:])
            url = "data:image/%s;base64,%s" % (kind, base64.b64encode(data).decode())
        self.pics[name] = (url, *size)
        return self.pics[name]

    # blocks
    def draw(self, b, first=False):
        body = getattr(self, "b_" + b["block"])(b, first)
        return body

    def sec(self, b, body, cls="", tag="section"):
        h = "<h2>%s</h2>" % e(b["title"]) if b.get("title") else ""
        return '<%s class="b %s">%s%s</%s>' % (tag, cls, h, body, tag)

    def acts(self, b):
        a = '<a class="btn" %s>%s</a>' % (self.href(b["to"]), e(b["button"])) if b.get("button") else ""
        if b.get("button2"):
            a += '<a class="btn line" %s>%s</a>' % (self.href(b["to2"]), e(b["button2"]))
        return '<div class="acts">%s</div>' % a if a else ""

    def b_hero(self, b, first):
        kind = self.o["hero"]
        text = "<p>%s</p>" % e(b["text"]) if b.get("text") else ""
        say = '<div class="say"><h1>%s</h1><div class="more">%s%s</div></div>' % (e(b["title"]), text, self.acts(b))
        pic = self.pic(b, eager=True) if b.get("image") else ""
        order = pic + say if self.part == "app" or kind == "pane" else say + pic
        return '<section class="b hero %s%s">%s</section>' % (kind, " has-pic" if pic else "", order)

    def b_text(self, b, first):
        return self.sec(b, prose(b["text"]), "prose")

    def b_button(self, b, first):
        cls = {"main": "", "soft": " soft", "plain": " plain"}[b.get("kind", "main")]
        return '<div class="b"><a class="btn%s" %s>%s%s</a></div>' % (cls, self.href(b["to"]), icon(b["icon"]) if b.get("icon") else "", e(b["label"]))

    def finder(self, b, rows):
        if not b.get("search"):
            return rows
        i = self.id("find")
        return ('<div class="find">%s<label class="sr" for="%s">%s</label><input id="%s" type="search" data-find placeholder="%s" autocomplete="off"></div><p class="sr" role="status" data-count></p>%s'
                '<p class="muted" data-none hidden>%s</p>' % (icon("search"), i, e(b["search"]), i, e(b["search"]), rows, e(b.get("empty") or self.w["none"])))

    def words_of(self, r):
        return ' data-words="%s"' % e(" ".join(str(r.get(k, "")) for k in ("title", "text", "meta", "tag", "price")).lower())

    def b_list(self, b, first):
        rows = []
        for r in b["items"]:
            lead = self.pic(r) if r.get("image") else icon(r["icon"], "lead") if r.get("icon") else ""
            title = '<a class="cover" %s>%s</a>' % (self.href(r["to"]), e(r["title"])) if r.get("to") else e(r["title"])
            end = "".join(x for x in ('<div class="price">%s</div>' % e(r["price"]) if r.get("price") else "", '<div class="muted">%s</div>' % e(r["meta"]) if r.get("meta") else "",
                                      '<span class="tag">%s</span>' % e(r["tag"]) if r.get("tag") else ""))
            rows.append('<li class="row"%s>%s<div class="mid"><h3>%s</h3>%s</div>%s%s</li>' % (self.words_of(r), lead, title, "<p>%s</p>" % e(r["text"]) if r.get("text") else "",
                                                                                         '<div class="end">%s</div>' % end if end else "", icon("next", "go") if r.get("to") else ""))
        return self.sec(b, self.finder(b, '<ul class="rows">%s</ul>' % "".join(rows)))

    def b_cards(self, b, first):
        cards = []
        for r in b["items"]:
            title = '<a class="cover" %s>%s</a>' % (self.href(r["to"]), e(r["title"])) if r.get("to") else e(r["title"])
            tag = '<span class="tag">%s</span>' % e(r["tag"]) if r.get("tag") else ""
            low = "".join(x for x in ('<span class="price">%s</span>' % e(r["price"]) if r.get("price") else "", '<span class="muted">%s</span>' % e(r["meta"]) if r.get("meta") else ""))
            cards.append('<li class="card"%s>%s<div class="in"><h3>%s</h3>%s%s</div></li>' % (self.words_of(r), self.pic(r, inner=tag), title,
                                                                                       "<p>%s</p>" % e(r["text"]) if r.get("text") else "", '<div class="low">%s</div>' % low if low else ""))
        shape = b.get("shape", "wide")
        # a sideways list must be reachable with the keyboard
        more = ' tabindex="0" role="region" aria-label="%s"' % e(b.get("title") or "") if shape == "row" else ""
        ul = '<ul class="%s">%s</ul>' % ("slide" if shape == "row" else "grid n%d" % len(cards) if len(cards) < 4 and not b.get("search") else "grid", "".join(cards))
        if more:
            ul = ul.replace('<ul class="slide">', '<ul class="slide" tabindex="0"%s>' % (' aria-label="%s"' % e(b["title"]) if b.get("title") else ""))
        return self.sec(b, self.finder(b, ul), "tall" if shape == "tall" else "")

    def b_steps(self, b, first):
        return self.sec(b, '<ol class="steps">%s</ol>' % "".join("<li><h3>%s</h3>%s</li>" % (e(r["title"]), "<p>%s</p>" % e(r["text"]) if r.get("text") else "") for r in b["items"]))

    def b_stats(self, b, first):
        return self.sec(b, '<dl class="stats">%s</dl>' % "".join("<div><dt>%s</dt><dd>%s</dd></div>" % (e(r["label"]), e(r["value"])) for r in b["items"]))

    def b_chart(self, b, first):
        top = max([float(r["value"]) for r in b["items"]] + [0]) or 1
        u = e(b.get("unit", ""))
        return self.sec(b, '<div class="chart"><ul class="bars">%s</ul></div>' % "".join(
            '<li><b class="num">%s%s</b><i style="--v:%.3f"></i><span>%s</span></li>' % (e(r["value"]), " " + u if u and len(u) > 1 else u, max(0, r["value"]) / top, e(r["label"])) for r in b["items"]))

    def field(self, f):
        i, t, req = self.id(), f.get("type", "text"), f.get("required")
        auto = {"email": "email", "tel": "tel", "name": "name", "address": "street-address", "postcode": "postal-code"}
        a = 'id="%s" name="%s"%s' % (i, e(f["name"]), " required" if req else "")
        opt = "" if req else ' <span class="muted">(%s)</span>' % e(self.w["optional"])
        hint = "<small>%s</small>" % e(f["hint"]) if f.get("hint") else ""
        if t == "check":
            return '<label class="fld check" for="%s"><input type="checkbox" value="yes" %s><b>%s</b></label>' % (i, a, e(f["label"]))
        if t == "long":
            box = '<textarea rows="5" %s></textarea>' % a
        elif t == "choice":
            box = '<select %s><option value="">%s</option>%s</select>' % (a, e(self.w["pick"]), "".join("<option>%s</option>" % e(x) for x in f["options"]))
        else:
            ac = f.get("auto") or auto.get(t) or auto.get(f["name"])
            box = '<input type="%s" %s%s%s>' % (t, a, ' autocomplete="%s"' % ac if ac else "", ' inputmode="decimal"' if t == "number" else "")
            if t == "password":
                box = '<span class="secret">%s<button type="button" class="icon-btn" data-peek aria-pressed="false" aria-label="%s">%s</button></span>' % (box, e(self.w["show"]), icon("eye"))
        return '<div class="fld"><label for="%s"><b>%s%s</b></label>%s%s</div>' % (i, e(f["label"]), opt, hint, box)

    def b_form(self, b, first):
        trap = '<div class="trap" aria-hidden="true"><label>Website <input name="website_url" tabindex="-1" autocomplete="off"></label></div><input type="hidden" name="form" value="%s">' % e(b["name"])
        text = '<p class="lead-in">%s</p>' % e(b["text"]) if b.get("text") else ""
        url = "" if self.review else plans.send_url(self.plan)
        act = ' action="%s" method="post"' % e(url) if url else ""
        return self.sec(b, '%s<form class="form" novalidate%s data-done="%s">%s%s<button class="btn" type="submit">%s</button></form>' % (
            text, act, e(b["done"]), trap, "".join(map(self.field, b["fields"])), e(b["button"])))

    def b_login(self, b, first):
        m, w = b["mode"], self.w
        mail = {"name": "email", "label": w["mail"], "type": "email", "required": True, "auto": "username"}
        fields = {"login": [mail, {"name": "password", "label": w["pass"], "type": "password", "required": True, "auto": "current-password"}],
                  "signup": [{"name": "name", "label": w["name"], "required": True}, mail, {"name": "password", "label": w["newpass"], "type": "password", "required": True, "auto": "new-password", "hint": w["short"]}],
                  "forgot": [mail]}[m]
        keys = {b2["mode"]: k for p, k, s in plans.parts(self.plan) if p == self.part for b2 in s["blocks"] if b2["block"] == "login"}
        forgot = '<a class="forgot" %s>%s</a>' % (self.href(keys["forgot"]), e(w["forgot"])) if m != "forgot" else ""
        other = {"login": ("signup", "nohave"), "signup": ("login", "have"), "forgot": ("login", "login")}[m]
        links = '<div class="links"><a %s>%s</a></div>' % (self.href(keys[other[0]]), e(w[other[1]])) if other[0] in keys else ""
        act = ' action="%s/%s" method="post"' % (e(self.login), m) if self.login and not self.review else ""
        text = '<p class="lead-in">%s</p>' % e(b["text"]) if b.get("text") else ""
        go = ' data-go="%s"' % e(b["to"] if b.get("to") != "home" or self.single else "index") if b.get("to") and m != "forgot" else ""
        return self.sec(b, '%s<form class="form" novalidate%s data-login="%s"%s data-done="%s">%s%s<button class="btn" type="submit">%s</button>%s</form>' % (
            text, act, m, go, e(w["resetdone"]), "".join(map(self.field, fields)), forgot if m == "login" else "", e(w[{"forgot": "reset"}.get(m, m)]), links))

    def b_image(self, b, first):
        return '<figure class="b one">%s%s</figure>' % (self.pic(b, eager=first), "<figcaption>%s</figcaption>" % e(b["text"]) if b.get("text") else "")

    def b_gallery(self, b, first):
        return self.sec(b, '<ul class="gallery">%s</ul>' % "".join("<li>%s</li>" % self.pic(r) for r in b["items"]))

    def b_quote(self, b, first):
        return '<figure class="b quote"><blockquote>%s</blockquote><figcaption>%s</figcaption></figure>' % (e(b["text"]), e(b["who"]))

    def b_plans(self, b, first):
        out = []
        for r in b["items"]:
            pts = "".join("<li>%s<span>%s</span></li>" % (icon("check"), e(x)) for x in r.get("points") or [])
            btn = '<a class="btn%s" %s>%s</a>' % ("" if r.get("best") else " line", self.href(r["to"]), e(r["button"])) if r.get("button") else ""
            out.append('<li class="plan%s"><h3>%s</h3><p><span class="big">%s</span> <span class="muted">%s</span></p>%s%s</li>' % (
                " best" if r.get("best") else "", e(r["name"]), e(r["price"]), e(r.get("per", "")), "<ul>%s</ul>" % pts if pts else "", btn))
        return self.sec(b, '<ul class="plans">%s</ul>' % "".join(out))

    def b_faq(self, b, first):
        return self.sec(b, '<div class="faq">%s</div>' % "".join("<details><summary>%s%s</summary>%s</details>" % (e(r["q"]), icon("down"), prose(r["a"])) for r in b["items"]))

    def b_profile(self, b, first):
        face = self.pic(b) if b.get("image") else '<div class="face" aria-hidden="true">%s</div>' % e("".join(x[0] for x in re.findall(r"\w+", b["name"])[:2]).upper())
        return '<div class="b profile">%s<div><h2>%s</h2>%s</div></div>' % (face, e(b["name"]), '<p class="muted">%s</p>' % e(b["text"]) if b.get("text") else "")

    def b_settings(self, b, first):
        out = []
        for r in b["items"]:
            k, lead = r.get("kind", "link"), icon(r["icon"], "lead") if r.get("icon") else ""
            if k == "switch":
                i = self.id("s")
                out.append('<li class="row">%s<label class="mid" for="%s">%s</label><input class="switch" type="checkbox" role="switch" id="%s"%s></li>' % (lead, i, e(r["label"]), i, " checked" if r.get("value") else ""))
                continue
            name = '<a class="cover" %s>%s</a>' % (self.href(r["to"]), e(r["label"])) if r.get("to") else e(r["label"])
            out.append('<li class="row%s">%s<span class="mid">%s</span>%s%s</li>' % (" danger" if k == "danger" else "", lead, name, '<span class="end muted">%s</span>' % e(r["value"]) if r.get("value") else "",
                                                                                 icon("next", "go") if r.get("to") and k == "link" else ""))
        return self.sec(b, '<ul class="rows">%s</ul>' % "".join(out))

    def b_slots(self, b, first):
        def group(name, label, rows):
            return "<fieldset><legend>%s</legend><div class=\"opts\">%s</div></fieldset>" % (e(label), "".join(
                '<label><input type="radio" name="%s" value="%s"><span>%s</span></label>' % (name, e(x), e(x)) for x in rows))
        go = ' data-go="%s"' % e(b["to"] if b.get("to") != "home" or self.single else "index") if b.get("to") else ""
        return self.sec(b, '<form data-slots novalidate%s>%s%s<button class="btn" type="submit">%s</button></form>' % (
            go, group("day", self.w["day"], b["days"]), group("time", self.w["time"], b["times"]), e(b.get("button") or self.w["send"])), "slots")

    def b_chat(self, b, first):
        rows = "".join('<li class="%s">%s%s</li>' % ("me" if r.get("me") else "", e(r["text"]), "<small>%s</small>" % e(r["time"]) if r.get("time") else "") for r in b["items"])
        i = self.id("c")
        return ('<div class="b chat"><ul>%s</ul><form data-chat><label class="sr" for="%s">%s</label><input id="%s" placeholder="%s" autocomplete="off"><button class="btn" type="submit" aria-label="%s">%s</button></form></div>'
                % (rows, i, e(b.get("placeholder") or self.w["send"]), i, e(b.get("placeholder", "")), e(self.w["send"]), icon("send", "flip")))

    def b_banner(self, b, first):
        t = b.get("tone", "info")
        link = '<a %s>%s</a>' % (self.href(b["to"]), e(b["button"])) if b.get("button") else ""
        return '<div class="b banner %s">%s<p>%s</p>%s</div>' % (t, icon({"good": "check", "warn": "warning"}.get(t, "info")), e(b["text"]), link)

    def b_cart(self, b, first):
        cur, w = b.get("currency", "£"), self.w
        rows = "".join('<li class="row" data-price="%s">%s<div class="mid"><h3>%s</h3><p class="num">%s%.2f</p></div><div class="count"><button type="button" class="icon-btn" data-step="-1" aria-label="%s: %s">%s</button>'
                       '<output>%d</output><button type="button" class="icon-btn" data-step="1" aria-label="%s: %s">%s</button></div></li>' % (
                           r["price"], self.pic(r) if r.get("image") else "", e(r["title"]), e(cur), r["price"], e(w["less"]), e(r["title"]), icon("minus"), int(r.get("qty", 1)), e(w["more"]), e(r["title"]), icon("plus"))
                       for r in b["items"])
        total = sum(round(r["price"] * 100) * int(r.get("qty", 1)) for r in b["items"]) / 100
        btn = '<a class="btn" %s>%s</a>' % (self.href(b["to"]), e(b["button"])) if b.get("button") and b.get("to") else ""
        return '<div class="b cart" data-cur="%s"><ul class="rows">%s</ul><p class="total"><span>%s</span><span class="num" data-total aria-live="polite">%s%.2f</span></p>%s</div>' % (e(cur), rows, e(w["total"]), e(cur), total, btn)

    def b_place(self, b, first):
        rows = [("pin", e(b["address"]) + ('<br><a href="%s" rel="noopener">%s</a>' % (e(b["map"]), e(self.w["map"])) if str(b.get("map", "")).startswith("https://") else ""))]
        if b.get("hours"):
            rows.append(("clock", "<br>".join(map(e, b["hours"] if isinstance(b["hours"], list) else [b["hours"]]))))
        if b.get("phone"):
            rows.append(("phone", '<a href="tel:%s">%s</a>' % (re.sub(r"[^\d+]", "", b["phone"]), e(b["phone"]))))
        if b.get("email"):
            rows.append(("mail", '<a href="mailto:%s">%s</a>' % (e(b["email"]), e(b["email"]))))
        return self.sec(b, '<ul class="place">%s</ul>' % "".join("<li>%s<div>%s</div></li>" % (icon(i), t) for i, t in rows))

    def b_state(self, b, first):
        k = b["kind"]
        top = '<div class="spin" role="status" aria-label="%s"></div>' % e(self.w["loading"]) if k == "loading" else icon({"empty": "search", "done": "check", "error": "error", "offline": "offline"}[k])
        btn = '<a class="btn" %s>%s</a>' % (self.href(b["to"]), e(b["button"])) if b.get("button") and b.get("to") else ""
        return '<section class="b state %s">%s<h2>%s</h2>%s%s</section>' % (k, top, e(b["title"]), "<p>%s</p>" % e(b["text"]) if b.get("text") else "", btn)

    # whole screens
    def blocks(self, s):
        out, rows = [], s["blocks"]
        for n, b in enumerate(rows):
            out.append(self.draw(b, n == 0))
            if n and b["block"] == "place" and rows[n - 1]["block"] == "form" and self.part == "site":
                out[-2:] = ['<div class="duo">%s%s</div>' % tuple(out[-2:])]
        return "\n".join(out)

    def theme_btn(self):
        return '<button type="button" class="icon-btn" data-theme-btn aria-label="%s">%s</button>' % (e(self.w["theme"]), icon("moon"))

    def header(self, now):
        site = self.plan["site"]
        pages = site["pages"]
        cur = lambda k: ' aria-current="page"' if k == now else ""
        nav = "".join("<li><a %s%s>%s</a></li>" % (self.href(k), cur(k), e(pages[k]["title"] if k != "home" else self.w_home())) for k in site.get("menu") or [] if k != "home")
        btn = site.get("button") or {}
        cta = '<a class="btn cta" %s>%s</a>' % (self.href(btn["to"]), e(btn["label"])) if btn.get("to") and btn.get("label") else ""
        return ('<header class="top"><div class="wrap"><a class="brand" %s>%s</a>%s%s%s<button type="button" class="icon-btn burger" aria-expanded="false" aria-label="%s">%s</button></div></header>'
                % (self.href("home"), e(self.plan["name"]), '<nav aria-label="%s"><ul>%s</ul></nav>' % (e(self.w["menu"]), nav) if nav else "", cta, self.theme_btn(), e(self.w["menu"]), icon("menu")))

    def w_home(self):
        return self.plan["site"]["pages"]["home"]["title"]

    def footer(self):
        p, c = self.plan, self.plan.get("contact") or {}
        menu = p["site"].get("menu") or []
        rest = [k for k in p["site"]["pages"] if k not in menu and k != "home" and k in ("privacy", "terms", "cookies", "imprint", "accessibility")]
        links = "".join("<li><a %s>%s</a></li>" % (self.href(k), e(p["site"]["pages"][k]["title"])) for k in rest)
        if c.get("email"):
            links = '<li><a href="mailto:%s">%s</a></li>' % (e(c["email"]), e(c["email"])) + links
        return '<footer class="foot"><div class="wrap"><strong>%s</strong><nav><ul>%s</ul></nav><span class="muted ver">%s</span></div></footer>' % (e(p["name"]), links, e(plans.version(p)))

    def site_page(self, key):
        s = self.plan["site"]["pages"][key]
        h1 = "" if any(b["block"] == "hero" for b in s["blocks"]) else '<h1 class="b page">%s</h1>' % e(s["title"])
        return '<main id="main" class="wrap">%s%s</main>' % (h1, self.blocks(s))

    def app_screen(self, key):
        app = self.plan["app"]
        s, tabs = app["screens"][key], app.get("tabs") or []
        tab, full = key in tabs, bool(s["blocks"]) and s["blocks"][0]["block"] == "hero" and len(s["blocks"]) == 1
        start = app.get("start") or (tabs[0] if tabs else next(iter(app["screens"])))
        if full:
            bar = '<div class="bar" style="justify-content:flex-end">%s</div>' % self.theme_btn() if key == start else '<div class="bar sub">%s</div>' % self.back(s)
        elif tab:
            bar = '<header class="bar"><h1>%s</h1>%s</header>' % (e(s["title"]), self.theme_btn())
        else:
            bar = '<header class="bar sub">%s<h1>%s</h1></header>' % (self.back(s) if key != start else "", e(s["title"]))
        nav = ""
        if tab:
            nav = '<nav class="tabs" aria-label="%s">%s</nav>' % (e(self.w["menu"]), "".join('<a %s%s>%s%s</a>' % (
                self.href(t), ' aria-current="page"' if t == key else "", icon(app["screens"][t]["icon"]), e(app["screens"][t].get("tab") or app["screens"][t]["title"])) for t in tabs))
        return '<div class="screen%s%s" data-screen="%s" data-title="%s" data-kind="%s"%s%s hidden>%s<main>%s</main>%s</div>' % (
            " full" if full else "", " has-tabs" if tab else "", key, e(s["title"]), e(s.get("kind", "push")), " data-tab" if tab else "", " data-start" if key == start else "", bar, self.blocks(s), nav)

    def back(self, s):
        m = s.get("kind") == "modal"
        return '<a class="icon-btn" href="#back" data-to="back" aria-label="%s">%s</a>' % (e(self.w["close" if m else "back"]), icon("close" if m else "back", "" if m else "flip"))

    def start(self):
        app = self.plan.get("app") or {}
        return "home" if self.part == "site" else app.get("start") or (app.get("tabs") or list(app["screens"]))[0]

    def config(self, **more):
        keep = ("found", "need", "tick", "email", "short", "choose", "wait", "fail", "nopass", "noform", "nologin")
        return '<script type="application/json" id="kit">%s</script>' % js_json({"part": self.part, "start": self.start(), "review": self.review, "words": {k: self.w[k] for k in keep}, **more})

    def html(self, head, body, tail):
        return ('<!DOCTYPE html>\n<html lang="%s"%s>\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1%s">\n%s\n</head>\n<body class="%s">\n%s\n%s\n</body>\n</html>\n'
                % (e(self.plan.get("lang", "en")), ' dir="rtl"' if self.o["rtl"] else "", ", viewport-fit=cover" if self.part == "app" else "", head, self.part, body, tail))


def kit(name):
    return (KITS / "web" / name).read_text(encoding="utf-8")


def one_file(plan, o, part, folder, fonts):
    """A whole website or app in one document, for the review file."""
    p = Page(plan, o, part, folder, single=True, review=True)
    urls = {k: "data:font/ttf;base64," + base64.b64encode(Path(f).read_bytes()).decode() for k, f in fonts.items()}
    if part == "site":
        body = p.header("home") + "".join('<div data-screen="%s" data-title="%s" hidden>%s</div>' % (k, e(s["title"]), p.site_page(k).replace(' id="main"', "")) for k, s in plan["site"]["pages"].items()) + p.footer()
    else:
        body = "".join(p.app_screen(k) for k in plan["app"]["screens"])
    head = "<title>%s</title><style>%s%s</style>" % (e(plan["name"]), tokens_css(o, urls), kit("kit.css"))
    return p.html(head, body, p.config() + "<script>%s</script>" % kit("kit.js"))


def review(path, fonts, todo):
    plan, folder = plans.load(path)
    o = looks.look(plan)
    docs = {p: one_file(plan, o, p, folder, fonts) for p in ("site", "app") if plan.get(p)}
    lists = {p: [[k, s["title"]] for q, k, s in plans.parts(plan) if q == p] for p in docs}
    data = {"name": plan["name"], "version": plans.version(plan), "docs": docs, "lists": lists, "todo": todo, "assumed": plan.get("assumed") or []}
    return kit("review.html").replace("__TITLE__", e("%s %s" % (plan["name"], plans.version(plan)))).replace("__DATA__", js_json(data))


def initial_icon(o, name, size, font=None, pad=0.0, clear=False):
    """A first app icon: the initial on the brand colour. Replace it before launch."""
    from PIL import Image, ImageDraw, ImageFont
    c = o["colors"]["light"]
    im = Image.new("RGBA" if clear else "RGB", (size, size), (0, 0, 0, 0) if clear else c["brand"])
    d = ImageDraw.Draw(im)
    px = int(size * (.62 - pad))
    f = ImageFont.truetype(str(font), px) if font else ImageFont.load_default(px)
    d.text((size / 2, size / 2), (re.findall(r"\w", name) or ["A"])[0].upper(), font=f, fill=c["onBrand"], anchor="mm")
    return im


def base_files(plan, o, out, fonts):
    """Styles, behaviour, fonts and icons that every web output shares."""
    urls = {}
    for (fam, w), f in fonts.items():
        (out / "fonts").mkdir(exist_ok=True)
        name, data = Path(f).name, Path(f).read_bytes()
        try:  # smaller files when fonttools and brotli are there
            from fontTools.ttLib import TTFont
            t, buf = TTFont(io.BytesIO(data)), io.BytesIO()
            t.flavor = "woff2"
            t.save(buf)
            name, data = name[:-4] + ".woff2", buf.getvalue()
        except ImportError:
            pass
        (out / "fonts" / name).write_bytes(data)
        urls[fam, w] = "fonts/" + name
        for lic in Path(f).parent.glob("LICENSE-*.txt"):
            shutil.copy(lic, out / "fonts" / lic.name)
    (out / "tokens.css").write_text(tokens_css(o, urls), encoding="utf-8")
    (out / "kit.css").write_text(kit("kit.css"), encoding="utf-8")
    (out / "kit.js").write_text(kit("kit.js"), encoding="utf-8")
    c = o["colors"]["light"]
    letter = e((re.findall(r"\w", plan["name"]) or ["A"])[0].upper())
    (out / "icon.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="%d" fill="%s"/><text x="32" y="45" text-anchor="middle" font-family="system-ui,sans-serif" font-size="38" font-weight="700" fill="%s">%s</text></svg>'
                                  % (min(o["control"], 16), c["brand"], c["onBrand"], letter), encoding="utf-8")
    icons = [{"src": "icon.svg", "sizes": "any", "type": "image/svg+xml"}]
    try:
        for s in (192, 512):
            initial_icon(o, plan["name"], s, fonts.get((o["head"], o["weight"]))).save(out / ("icon-%d.png" % s))
            icons.append({"src": "icon-%d.png" % s, "sizes": "%dx%d" % (s, s), "type": "image/png", "purpose": "any maskable"})
    except ImportError:
        pass
    return icons


def manifest(plan, o, icons, start):
    c = o["colors"]["light"]
    return json.dumps({"name": plan["name"], "short_name": plan.get("short") or plan["name"][:12], "description": plan.get("slogan", ""), "lang": plan.get("lang", "en"), "start_url": start, "scope": "./",
                       "display": "standalone", "background_color": c["bg"], "theme_color": c["bg"], "icons": icons}, ensure_ascii=False, indent=1)


HTACCESS = """# %s
Options -Indexes
ErrorDocument 404 /404.html
<IfModule mod_headers.c>
Header set X-Content-Type-Options "nosniff"
Header set Referrer-Policy "strict-origin-when-cross-origin"
Header set X-Frame-Options "SAMEORIGIN"
Header set Permissions-Policy "camera=(), microphone=(), geolocation=()"
Header set Content-Security-Policy "default-src 'self'; img-src 'self' data: https:; style-src 'self' 'unsafe-inline'; connect-src 'self'%s; frame-ancestors 'self'; base-uri 'self'; form-action 'self'%s"
<FilesMatch "\\.(woff2|ttf|webp|jpg|png|svg)$">
Header set Cache-Control "public, max-age=31536000"
</FilesMatch>
<FilesMatch "\\.(html|css|js|webmanifest)$">
Header set Cache-Control "no-cache"
</FilesMatch>
</IfModule>
<IfModule mod_deflate.c>
AddOutputFilterByType DEFLATE text/html text/css application/javascript application/json image/svg+xml font/ttf
</IfModule>
"""


def origins(plan):
    found = []
    for u in (plan.get("connect") or {}).values():
        m = re.match(r"https://[\w.-]+(:\d+)?", u or "")
        if m:
            found.append(m[0])
    return "".join(" " + x for x in dict.fromkeys(found))


def fresh(out):
    """An empty folder, but never wipe a folder this tool did not make."""
    out = Path(out)
    if out.exists() and any(out.iterdir()):
        if not (out / ".mash-build").is_file():
            from . import Stop
            raise Stop("%s is not empty and was not made by this tool. Choose another --out" % out)
        shutil.rmtree(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / ".mash-build").write_text("%s %s. This folder is made new on every build: change plan.json, not these files.\n" % (MARK, __version__), encoding="utf-8")
    return out


def site(plan, folder, out, fonts):
    o, out = looks.look(plan), fresh(out)
    icons = base_files(plan, o, out, fonts)
    url = str(plan["site"].get("url") or "").rstrip("/")
    url = url if url.startswith("https://") else ""
    p = Page(plan, o, "site", folder, out)
    (out / "site.webmanifest").write_text(manifest(plan, o, icons, "index.html"), encoding="utf-8")
    c = o["colors"]
    pages = plan["site"]["pages"]
    for key, s in pages.items():
        main = p.site_page(key)
        title = plan["name"] + (": " + plan["slogan"] if plan.get("slogan") else "") if key == "home" else "%s | %s" % (s["title"], plan["name"])
        here = url + ("/" if key == "home" else "/%s.html" % key) if url else ""
        hero = next((b["image"] for b in s["blocks"] if b.get("image")), None)
        pic = p.picture(hero) if hero else None
        ld = [{"@context": "https://schema.org", "@type": "Organization", "name": plan["name"], **({"url": url} if url else {}), **{k: v for k, v in (plan.get("contact") or {}).items() if k in ("email",) and v}}] if key == "home" else []
        qa = [r for b in s["blocks"] if b["block"] == "faq" for r in b["items"]]
        if qa:
            ld.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": r["q"], "acceptedAnswer": {"@type": "Answer", "text": r["a"]}} for r in qa]})
        head = ["<title>%s</title>" % e(title), '<meta name="description" content="%s">' % e(s.get("description") or plan.get("slogan", "")), '<meta name="theme-color" media="(prefers-color-scheme: light)" content="%s">' % c["light"]["bg"],
                '<meta name="theme-color" media="(prefers-color-scheme: dark)" content="%s">' % c["dark"]["bg"], '<meta property="og:title" content="%s">' % e(title),
                '<meta property="og:description" content="%s">' % e(s.get("description") or ""), '<meta property="og:type" content="website">', '<link rel="icon" href="icon.svg">', '<link rel="manifest" href="site.webmanifest">',
                '<link rel="stylesheet" href="tokens.css"><link rel="stylesheet" href="kit.css">']
        if here:
            head += ['<link rel="canonical" href="%s">' % e(here), '<meta property="og:url" content="%s">' % e(here)]
            if pic:
                head.append('<meta property="og:image" content="%s/%s">' % (e(url), pic[0]))
        head += ['<script type="application/ld+json">%s</script>' % js_json(x) for x in ld]
        body = '<a class="skip" href="#main">%s</a>\n%s\n%s\n%s' % (e(p.w["skip"]), p.header(key), main, p.footer())
        (out / ("index.html" if key == "home" else key + ".html")).write_text(p.html("\n".join(head), body, p.config() + '\n<script src="kit.js"></script>'), encoding="utf-8")
    lost = '<main id="main" class="wrap"><section class="b state"><h1>%s</h1><a class="btn" href="/">%s</a></section></main>' % (e(p.w["notfound"]), e(p.w["home"]))
    (out / "404.html").write_text(p.html('<title>%s</title><meta name="robots" content="noindex"><link rel="stylesheet" href="/tokens.css"><link rel="stylesheet" href="/kit.css">' % e(p.w["notfound"]), lost, ""), encoding="utf-8")
    (out / "robots.txt").write_text("User-agent: *\nAllow: /\n" + ("Sitemap: %s/sitemap.xml\n" % url if url else ""), encoding="utf-8")
    if url:
        (out / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">%s</urlset>\n' % "".join(
            "<url><loc>%s%s</loc></url>" % (e(url), "/" if k == "home" else "/%s.html" % k) for k in pages), encoding="utf-8")
    (out / ".htaccess").write_text(HTACCESS % (MARK, origins(plan), origins(plan)), encoding="utf-8")
    if (plan.get("connect") or {}).get("forms") == "php":
        (out / "form.php").write_text(form_php(plan), encoding="utf-8")
    return out


def php(x):
    if isinstance(x, bool):
        return "true" if x else "false"
    if isinstance(x, dict):
        return "[" + ", ".join("%s => %s" % (php(k), php(v)) for k, v in x.items()) + "]"
    if isinstance(x, (list, tuple)):
        return "[" + ", ".join(map(php, x)) + "]"
    return "'" + str(x).replace("\\", "\\\\").replace("'", "\\'") + "'"


def form_php(plan):
    forms = {b["name"]: {f["name"]: (f["label"], f.get("type", "text"), bool(f.get("required"))) for f in b["fields"]} for _, _, s in plans.parts(plan) for b in s["blocks"] if b["block"] == "form"}
    host = re.sub(r"^https://(www\.)?|[/:].*$", "", str((plan.get("site") or {}).get("url") or "")) or plan["contact"]["email"].split("@")[1]
    text = kit("form.php")
    for k, v in (("__TO__", plan["contact"]["email"]), ("__FROM__", "website@" + host), ("__SITE__", plan["name"]), ("__FORMS__", forms)):
        text = text.replace(k, php(v), 1)
    return text


SW = """// Keeps the app usable without a network. The name changes with every build.
const NAME = '%s', FILES = %s;
self.addEventListener('install', e => e.waitUntil(caches.open(NAME).then(c => c.addAll(FILES)).then(() => self.skipWaiting())));
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(k => Promise.all(k.filter(n => n.startsWith('mash-') && n !== NAME).map(n => caches.delete(n)))).then(() => clients.claim())));
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET' || new URL(e.request.url).origin !== location.origin) return;
  e.respondWith(fetch(e.request).catch(() => caches.match(e.request, { ignoreSearch: true }).then(r => r || caches.match('index.html'))));
});
"""


def webapp(plan, folder, out, fonts):
    """The app screens as an installable web app for any web server."""
    import hashlib
    o, out = looks.look(plan), fresh(out)
    icons = base_files(plan, o, out, fonts)
    p = Page(plan, o, "app", folder, out, single=True)
    (out / "app.webmanifest").write_text(manifest(plan, o, icons, "./"), encoding="utf-8")
    body = "\n".join(p.app_screen(k) for k in plan["app"]["screens"])
    c = o["colors"]
    head = ('<title>%s</title><meta name="description" content="%s"><meta name="theme-color" media="(prefers-color-scheme: light)" content="%s"><meta name="theme-color" media="(prefers-color-scheme: dark)" content="%s">'
            '<link rel="icon" href="icon.svg"><link rel="apple-touch-icon" href="icon-192.png"><link rel="manifest" href="app.webmanifest"><link rel="stylesheet" href="tokens.css"><link rel="stylesheet" href="kit.css">'
            % (e(plan["name"]), e(plan.get("slogan", "")), c["light"]["bg"], c["dark"]["bg"]))
    (out / "index.html").write_text(p.html(head, body, p.config(sw=True) + '\n<script src="kit.js"></script>'), encoding="utf-8")
    files = sorted(f.relative_to(out).as_posix() for f in out.rglob("*") if f.is_file() and not f.name.startswith((".", "LICENSE")))
    sign = hashlib.sha256(b"".join((out / f).read_bytes() for f in files)).hexdigest()[:12]
    (out / "sw.js").write_text(SW % ("mash-" + sign, json.dumps(files)), encoding="utf-8")
    (out / ".htaccess").write_text((HTACCESS % (MARK, origins(plan), origins(plan))).replace("ErrorDocument 404 /404.html\n", ""), encoding="utf-8")
    return out
