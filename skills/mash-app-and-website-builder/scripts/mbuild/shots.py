"""Look at the real thing: pictures at phone, tablet and computer size, and measured faults."""
import functools
import http.server
import os
import shutil
import threading
from pathlib import Path

from . import Stop

SIZES = {"phone": (390, 844), "tablet": (820, 1100), "computer": (1360, 850)}
# Measured in the page: sideways scrolling, small buttons, cut words, weak contrast, broken pictures, unnamed buttons
MEASURE = r"""() => {
 const out = [], seen = el => { const r = el.getBoundingClientRect(), s = getComputedStyle(el); return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && +s.opacity > 0.05 && !el.closest('[hidden],.sr,.trap,[aria-hidden=true]'); };
 const say = el => (el.getAttribute('aria-label') || el.textContent || el.id || el.tagName).trim().replace(/\s+/g, ' ').slice(0, 40);
 const de = document.documentElement;
 if (de.scrollWidth > innerWidth + 1) out.push(['bad', 'the page scrolls sideways by ' + (de.scrollWidth - innerWidth) + 'px']);
 const px = c => { const k = document.createElement('canvas').getContext('2d', { willReadFrequently: true }); k.fillStyle = c; k.fillRect(0, 0, 1, 1); return [...k.getImageData(0, 0, 1, 1).data]; };
 const memo = {}, rgba = c => memo[c] || (memo[c] = px(c));
 const lum = c => { const f = v => (v /= 255) <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; return .2126 * f(c[0]) + .7152 * f(c[1]) + .0722 * f(c[2]); };
 for (const el of document.querySelectorAll('a[href],button,input:not([type=hidden]),select,textarea,summary')) {
  if (!seen(el)) continue;
  if (!(el.getAttribute('aria-label') || el.textContent.trim() || (el.labels && el.labels.length) || el.querySelector('img[alt]:not([alt=""])'))) out.push(['bad', 'no name for screen readers: <' + el.tagName.toLowerCase() + '>']);
  const cover = getComputedStyle(el, '::after').position === 'absolute', box = cover ? el.closest('li') || el : (el.labels && el.labels[0] && el.type.match(/radio|checkbox/)) ? el.labels[0] : el, r = box.getBoundingClientRect();
  if ((r.height < 24 || r.width < 24)) out.push(['bad', 'too small to tap (' + Math.round(r.width) + 'x' + Math.round(r.height) + '): ' + say(el)]);
  else if (r.height < 44 && innerWidth < 900 && getComputedStyle(el).display !== 'inline') out.push(['look', 'under 44px high (' + Math.round(r.height) + '): ' + say(el)]);
 }
 for (const el of document.querySelectorAll('h1,h2,h3,p,a,button,span,li,label,summary,dd,dt,b,small,figcaption')) {
  if (!seen(el) || ![...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) continue;
  const s = getComputedStyle(el);
  if (el.scrollWidth > el.clientWidth + 2 && s.overflowX !== 'visible' && el.clientWidth) out.push(['look', 'cut off: ' + say(el)]);
  let p = el, bg = null, pic = false;
  while (p && !bg) { const c = rgba(getComputedStyle(p).backgroundColor); if (getComputedStyle(p).backgroundImage !== 'none') pic = true; if (c[3] > 200) bg = c; p = p.parentElement; }
  if (pic || !bg) continue;
  const a = lum(rgba(s.color)), b = lum(bg), k = (Math.max(a, b) + .05) / (Math.min(a, b) + .05), big = parseFloat(s.fontSize) >= 24 || (parseFloat(s.fontSize) >= 18.6 && +s.fontWeight >= 700);
  if (k < (big ? 3 : 4.5) - .05 && !el.closest('[disabled],[aria-disabled=true]')) out.push(['bad', 'hard to read (' + k.toFixed(1) + ' to 1): ' + say(el)]);
 }
 for (const i of document.images) { if (!i.hasAttribute('alt')) out.push(['bad', 'picture without alt: ' + i.src.slice(-40)]); const r = i.getBoundingClientRect(); if (!i.closest('[hidden]') && i.offsetParent && (r.width < 8 || r.height < 8)) out.push(['bad', 'picture has no size: ' + (i.alt || i.src).slice(0, 50)]); if (i.complete && !i.naturalWidth && seen(i)) out.push(['bad', 'broken picture: ' + i.src.slice(-60)]); }
 const h1 = [...document.querySelectorAll('h1')].filter(seen).length; if (h1 > 1) out.push(['look', h1 + ' main headings on one page']);
 return [...new Map(out.map(x => [x.join(), x])).values()];
}"""


def browser(p):
    for exe in (os.environ.get("CHROME"), *map(shutil.which, ("google-chrome", "chromium", "chromium-browser", "msedge", "chrome")), None):
        if exe is None or Path(exe).is_file():
            try:
                return p.chromium.launch(executable_path=exe) if exe else p.chromium.launch()
            except Exception:
                continue
    for channel in ("chrome", "msedge"):
        try:
            return p.chromium.launch(channel=channel)
        except Exception:
            pass
    raise Stop("No browser. Run: python -m playwright install chromium")


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve(folder):
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(folder)))
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s, "http://127.0.0.1:%d/" % s.server_port


def run(folder, out, sizes=("phone", "computer"), themes=("light", "dark"), limit=40):
    """Every page or screen of a built folder. Returns [(where, level, text)]."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        raise Stop("Needs Playwright: pip install playwright, then python -m playwright install chromium")
    folder, out = Path(folder), Path(out)
    if not (folder / "index.html").is_file():
        raise Stop("No index.html in %s. For Expo use the folder from: npx expo export --platform web" % folder)
    out.mkdir(parents=True, exist_ok=True)
    server, base = serve(folder)
    found = []
    try:
        with sync_playwright() as p:
            b = browser(p)
            for size in sizes:
                for theme in themes:
                    page = b.new_page(viewport=dict(zip(("width", "height"), SIZES[size])), color_scheme=theme, reduced_motion="reduce")
                    errors = []
                    page.on("pageerror", lambda x: errors.append(str(x)[:160]))
                    page.goto(base + "index.html", wait_until="networkidle")
                    screens = page.evaluate("() => [...document.querySelectorAll('[data-screen]')].map(s => s.dataset.screen)")
                    stops = [("#" + s, s) for s in screens] or [(f.name, f.stem) for f in sorted(folder.glob("*.html")) if f.name != "404.html"]
                    for url, name in stops[:limit]:
                        if screens:
                            page.goto("about:blank")
                        page.goto(base + ("index.html" if screens else "") + url, wait_until="networkidle")
                        page.evaluate("async () => { await document.fonts.ready; await Promise.all([...document.images].map(i => { i.loading = 'eager'; return i.decode().catch(() => 0); })); }")
                        where = "%s %s %s" % (name, size, theme)
                        found += [(where, *x) for x in page.evaluate(MEASURE)]
                        page.screenshot(path=str(out / ("%s-%s-%s.png" % (name, size, theme))), full_page=not screens)
                    found += [("%s %s" % (size, theme), "bad", "script error: " + x) for x in dict.fromkeys(errors)]
                    page.close()
            b.close()
    finally:
        server.shutdown()
    return found
