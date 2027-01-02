"""Read the code of any website or app and list what must be fixed before launch."""
import json
import re
from pathlib import Path

SKIP = {"node_modules", ".git", "build", "dist", ".expo", ".dart_tool", "Pods", ".gradle", ".next", "vendor", "__pycache__", "coverage", "DerivedData"}
CODE = {".js", ".jsx", ".ts", ".tsx", ".dart", ".kt", ".swift", ".html", ".php", ".vue", ".svelte", ".json", ".yaml", ".yml", ".xml", ".plist", ".env", ".gradle", ".kts", ".py", ".astro"}
UI = {".jsx", ".tsx", ".dart", ".kt", ".swift", ".html", ".vue", ".svelte", ".astro"}
# level, name, pattern, file types (None: all), what to do
RULES = [
    ("bad", "secret key", r"sk_live_\w{10}|rk_live_\w{10}|AKIA[0-9A-Z]{16}|-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY|ghp_\w{30}|github_pat_\w{30}|xox[bap]-\w{10}|sk-(proj|ant)-[\w-]{20}|AIza[\w-]{35}", None, "Take it out, make a new one, keep it on the server only"),
    ("bad", "database master key in the app", r"service_role", {".js", ".jsx", ".ts", ".tsx", ".dart", ".kt", ".swift", ".html", ".vue", ".svelte"}, "Only the public key belongs in an app. Use row level security"),
    ("bad", "password in the code", r"(?i)\b(password|passwd|secret|api_?secret)\b['\"]?\s*[:=]\s*['\"][^'\"\s{}$<]{8,}['\"]", {".js", ".ts", ".tsx", ".jsx", ".dart", ".kt", ".swift", ".php", ".py", ".env"}, "Move it to the server settings"),
    ("bad", "text from users as HTML", r"dangerouslySetInnerHTML|\.innerHTML\s*=(?!\s*['\"]{2})|v-html|\{@html|set:html", {".js", ".jsx", ".ts", ".tsx", ".html", ".vue", ".svelte", ".astro"}, "Show it as text, or clean it first"),
    ("bad", "eval", r"\beval\(|new Function\(", {".js", ".jsx", ".ts", ".tsx", ".html"}, "Remove it"),
    ("bad", "database text glued together", r"(?i)(query|execute|exec)\(\s*([`'\"])\s*(select|insert|update|delete)\b[^`'\"]*(\$\{|['\"]\s*\.\s*\$|['\"]\s*\+)", None, "Use placeholders (?) and pass the values"),
    ("bad", "sends without encryption", r"(fetch|post|get|Uri\.parse|URL)\(\s*['\"`]http://(?!localhost|127\.|10\.0\.2\.2|192\.168)", None, "Use https"),
    ("bad", "Android allows open traffic", r"usesCleartextTraffic\s*=\s*\"true\"", {".xml"}, "Remove it"),
    ("bad", "iPhone allows open traffic", r"NSAllowsArbitraryLoads</key>\s*<true", {".plist"}, "Remove it"),
    ("bad", "sign in token in open storage", r"(?i)(AsyncStorage|localStorage|SharedPreferences\w*)[\w.!?()]*\.(setItem|setString|putString)\(\s*['\"][\w-]*(token|jwt|session|password)", None, "Phone: secure storage. Web: an HttpOnly cookie set by the server"),
    ("bad", "placeholder text", r"(?i)lorem ipsum|>\s*\[[A-Z][^\]\n]{2,60}\]\s*<|['\"]\[[A-Z][a-zA-Z ,']{2,60}\]['\"]", UI, "Write the real text"),
    ("bad", "nothing is connected", r"(const (FORMS|LOGIN): string = \"\"|const String (forms|login) = '')", None, "Fill connect.forms and connect.login"),
    ("bad", "example app name", r"com\.example\.", {".json", ".gradle", ".kts", ".plist", ".yaml"}, "Choose the real app id before the first upload"),
    ("look", "picture without alt", r"<img(?![^>]*\balt\s*=)[^>]*>", {".html", ".jsx", ".tsx", ".vue", ".svelte", ".astro"}, "Say what it shows, or alt=\"\" when it only decorates"),
    ("look", "zoom is blocked", r"user-scalable\s*=\s*(no|0)|maximum-scale\s*=\s*1\b", {".html", ".jsx", ".tsx"}, "Let people zoom"),
    ("look", "focus ring removed", r"outline\s*:\s*(none|0)\b(?![^}]*box-shadow)", {".css", ".html"}, "Keep a visible :focus-visible style"),
    ("look", "click on something that is no button", r"<(div|span)[^>]*\bonClick=(?![^>]*role=)", {".jsx", ".tsx"}, "Use a button, so keyboards and screen readers work"),
    ("look", "left over debug output", r"\bconsole\.log\(|\bdebugPrint\(|^\s*print\(['\"]", {".js", ".jsx", ".ts", ".tsx", ".dart"}, "Remove it"),
    ("look", "old number of screens rebuilt by hand", r"Dimensions\.get\(", {".js", ".jsx", ".ts", ".tsx"}, "useWindowDimensions follows turning and folding"),
    ("look", "old Expo package", r"from ['\"]expo-av['\"]", {".js", ".jsx", ".ts", ".tsx"}, "Use expo-video and expo-audio"),
]
COLOR = re.compile(r"#[0-9a-fA-F]{6}\b|Color\(0x[fF]{2}[0-9a-fA-F]{6}\)")


def files(root):
    for p in sorted(root.rglob("*")):
        rel = p.relative_to(root)
        if p.is_file() and not p.is_symlink() and not SKIP & set(rel.parts[:-1]) and (p.suffix in CODE | {".css"} or p.name.startswith(".env")) and p.stat().st_size < 600_000 and not re.search(r"(-lock\.json|\.min\.js|lock\.yaml|metadata\.json)$", p.name):
            yield rel, p


def run(folder):
    """[(level, name, place, what to do)], the worst first."""
    root = Path(folder).resolve()
    out, pages, loose = [], {}, 0
    everything = []
    for rel, p in files(root):
        text = p.read_text(encoding="utf-8", errors="replace")
        ext = p.suffix or ".env"
        everything.append((rel, text))
        test = re.search(r"(^|[/\\])(test|tests|__tests__|fixtures)[/\\]|\.(test|spec)\.|_test\.dart$", str(rel))
        for level, name, pat, kinds, fix in RULES:
            if kinds and ext not in kinds or (test and name not in ("secret key",)):
                continue
            hits = list(re.finditer(pat, text, re.M))
            if hits:
                where = "%s:%d" % (rel.as_posix(), text.count("\n", 0, hits[0].start()) + 1)
                out.append((level, name, where + (" and %d more" % (len(hits) - 1) if len(hits) > 1 else ""), fix))
        if ext in UI and not re.search(r"(?i)theme|tokens|colors|palette", p.name):
            loose += len(set(COLOR.findall(text)))
        if ext == ".html":
            pages[rel] = text
    whole = "\n".join(t for r, t in everything if r.suffix in CODE)
    if re.search(r"(?i)type=[\"']password|obscureText: true|secureTextEntry|autoComplete=\"current-password|current-password", whole) and not re.search(r"(?i)forgot|reset.{0,12}password|password.{0,12}reset|পাসওয়ার্ড ভুলে", whole):
        out.append(("bad", "sign in without a way back", "whole project", "Add a Forgot password link and screen"))
    if loose > 12:
        out.append(("look", "%d loose colours in the screens" % loose, "whole project", "Put them in the theme, or dark mode breaks"))
    for rel, t in pages.items():
        need = [("a title", r"<title>\s*\S"), ("a language (html lang)", r"<html[^>]*\blang="), ("a viewport", r"name=[\"']viewport"), ("a description", r"name=[\"']description[\"']\s+content=[\"']\S")]
        miss = [n for n, pat in need if not re.search(pat, t, re.I)]
        if miss and rel.name not in ("404.html", "review.html") and "<body" in t:
            out.append(("look", "page without " + ", ".join(miss), rel.as_posix(), "Add it to the head"))
    names = {r.as_posix() for r, _ in everything}
    if "index.html" in names and not any("privacy" in n.lower() for n in names) and "data-screen" not in pages.get(Path("index.html"), ""):
        out.append(("look", "no privacy page", "whole website", "Add one: who you are, what you keep, why, how long"))
    env = [n for n in names if re.search(r"(^|/)\.env(\.(local|production|development))?$", n)]
    ignore = (root / ".gitignore").read_text(encoding="utf-8", errors="replace") if (root / ".gitignore").is_file() else ""
    if env and ".env" not in ignore:
        out.append(("bad", "settings file could be published", ", ".join(env), "Add .env* to .gitignore"))
    if (root / "app.json").is_file():
        try:
            e = json.loads((root / "app.json").read_text(encoding="utf-8")).get("expo") or {}
            if e and not (e.get("ios") or {}).get("bundleIdentifier"):
                out.append(("look", "no iPhone app id", "app.json", "Set expo.ios.bundleIdentifier"))
            if e and not (e.get("android") or {}).get("package"):
                out.append(("look", "no Android app id", "app.json", "Set expo.android.package"))
        except (ValueError, AttributeError):
            out.append(("bad", "app.json is not valid", "app.json", "Fix the JSON"))
    return sorted(dict.fromkeys(out), key=lambda x: x[0] != "bad"), len(everything)
