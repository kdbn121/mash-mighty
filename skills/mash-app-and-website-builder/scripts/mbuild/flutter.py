"""Plan to Flutter: a real project for iPhone, Android and web, with readable code and a test that opens every screen."""
import re
import shutil
import subprocess
from pathlib import Path

from . import KITS, Stop, look as looks, native, plan as plans
from .plan import ICONS
from .web import MARK, initial_icon


def s(x):
    """A Dart text."""
    return "'" + str(x).replace("\\", "\\\\").replace("'", "\\'").replace("$", "\\$").replace("\n", "\\n") + "'"


def num(x):
    return repr(x)


def call(widget, pos=(), _in=0, /, **kw):
    args = list(pos) + ["%s: %s" % (k, v) for k, v in kw.items() if v is not None]
    line = "%s(%s)" % (widget, ", ".join(args))
    if _in is None or len(line) + _in < 130:
        return line
    pad = " " * (_in + 2)
    return "%s(\n%s%s,\n%s)" % (widget, pad, (",\n" + pad).join(args), " " * _in)


def rows(items, ind):
    pad = " " * (ind + 2)
    return "[\n" + "".join("%s%s,\n" % (pad, i) for i in items) + " " * ind + "]"


def block(b, plan, pics, ind=8):
    """One block as Dart code."""
    k, g = b["block"], b.get
    t = lambda n: s(g(n)) if g(n) not in (None, "") else None
    pic = lambda x: s(pics[x["image"]]) if x.get("image") in pics else None
    ic = lambda x: "Icons." + ICONS[x["icon"]]["flutter"] if x.get("icon") else None
    opt = lambda x, n: s(x[n]) if x.get(n) not in (None, "") else None
    i2 = ind + 2

    def item(x):
        return call("Item", (), None, title=s(x.get("title", "")), text=opt(x, "text"), meta=opt(x, "meta"), price=opt(x, "price"), tag=opt(x, "tag"), icon=ic(x), image=pic(x), alt=opt(x, "alt") if pic(x) else None, to=opt(x, "to"))
    if k == "hero":
        return call("HeroBlock", (), ind, title=t("title"), text=t("text"), button=t("button"), to=t("to"), button2=t("button2"), to2=t("to2"), image=pic(b), alt=t("alt") if pic(b) else None)
    if k == "text":
        return call("Words", (), ind, title=t("title"), text=t("text"))
    if k == "button":
        return call("Action_", (), ind, label=t("label"), to=t("to"), kind="Kind." + g("kind") if g("kind") else None, icon=ic(b))
    if k in ("list", "cards"):
        return call("Rows" if k == "list" else "Cards", (), ind, title=t("title"), look="Look." + g("shape") if g("shape") else None, search=t("search"), empty=t("empty"), items=rows(map(item, b["items"]), i2))
    if k in ("steps", "gallery"):
        return call(native.NAMES[k], (), ind, title=t("title"), items=rows(map(item, b["items"]), i2))
    if k == "stats":
        return call("Stats", (), ind, title=t("title"), items="[%s]" % ", ".join("(%s, %s)" % (s(x["value"]), s(x["label"])) for x in b["items"]))
    if k == "chart":
        return call("Chart", (), ind, title=t("title"), unit=t("unit"), items="[%s]" % ", ".join("(%s, %s)" % (s(x["label"]), num(x["value"])) for x in b["items"]))
    if k == "form":
        f = [call("Field", (s(x["name"]), s(x["label"])), None, type="Type." + x["type"] if x.get("type", "text") != "text" else None, required="true" if x.get("required") else None, hint=opt(x, "hint"),
                  options="[%s]" % ", ".join(map(s, x["options"])) if x.get("options") else None) for x in b["fields"]]
        return call("Ask", (), ind, name=t("name"), title=t("title"), text=t("text"), fields=rows(f, i2), button=t("button"), done=t("done"))
    if k == "login":
        return call("Login", (), ind, mode="Account." + g("mode"), title=t("title"), text=t("text"), to=t("to"), links="{%s}" % ", ".join("Account.%s: %s" % (m, s(v)) for m, v in native.links(plan).items()))
    if k == "image":
        return call("Photo", (), ind, image=pic(b), alt=t("alt"), text=t("text"))
    if k == "quote":
        return call("Quote", (), ind, text=t("text"), who=t("who"))
    if k == "plans":
        return call("Plans", (), ind, title=t("title"), items=rows([call("Plan", (), None, name=s(x["name"]), price=s(x["price"]), per=opt(x, "per"), points="[%s]" % ", ".join(map(s, x["points"])) if x.get("points") else None,
                                                                 button=opt(x, "button"), to=opt(x, "to"), best="true" if x.get("best") else None) for x in b["items"]], i2))
    if k == "faq":
        return call("Faq", (), ind, title=t("title"), items=rows(["(%s, %s)" % (s(x["q"]), s(x["a"])) for x in b["items"]], i2))
    if k == "profile":
        return call("Profile", (), ind, name=t("name"), text=t("text"), image=pic(b), alt=t("alt") if pic(b) else None)
    if k == "settings":
        def one(x):
            kind = x.get("kind", "link")
            return call("Setting", (s(x["label"]),), None, icon=ic(x), to=opt(x, "to"), on=("true" if x.get("value") else "false") if kind == "switch" else None, value=opt(x, "value") if kind != "switch" else None, danger="true" if kind == "danger" else None)
        return call("Settings", (), ind, title=t("title"), items=rows(map(one, b["items"]), i2))
    if k == "slots":
        return call("Slots", (), ind, title=t("title"), days="[%s]" % ", ".join(map(s, b["days"])), times="[%s]" % ", ".join(map(s, b["times"])), button=t("button"), to=t("to"))
    if k == "chat":
        return call("Chat", (), ind, items=rows([call("Message", (s(x["text"]),), None, me="true" if x.get("me") else None, time=opt(x, "time")) for x in b["items"]], i2), placeholder=t("placeholder"))
    if k == "banner":
        return call("Banner_", (), ind, text=t("text"), tone="Tone." + g("tone") if g("tone") else None, button=t("button"), to=t("to"))
    if k == "cart":
        return call("Cart", (), ind, currency=t("currency"), items=rows([call("Line", (s(x["title"]), num(x["price"])), None, qty=str(int(x.get("qty", 1))), image=pic(x)) for x in b["items"]], i2), button=t("button"), to=t("to"))
    if k == "place":
        h = g("hours") or []
        return call("Place", (), ind, title=t("title"), address=t("address"), hours="[%s]" % ", ".join(map(s, h if isinstance(h, list) else [h])) if h else None, phone=t("phone"), email=t("email"), map=t("map"))
    return call("Show", (), ind, kind="Now." + g("kind"), title=t("title"), text=t("text"), button=t("button"), to=t("to"))


def cls(key):
    return "".join(p.capitalize() for p in key.split("-")) + "Screen"


def theme(o, fonts):
    names = list(o["colors"]["light"])

    def style(name, family, weight, size, line, track=0, nums=False):
        fam = "fontFamily: %s, " % s(family) if any(f == family for f, _ in fonts) else ""
        return "  static const %s = TextStyle(%sfontSize: %d, height: %.3f, fontWeight: FontWeight.w%d, letterSpacing: %.2f%s);" % (name, fam, size, line / size, weight, size * track, ", fontFeatures: [FontFeature.tabularFigures()]" if nums else "")
    t = o["track"]
    styles = [style("big", o["head"], o["weight"], 36, 39, t), style("h1", o["head"], o["weight"], 30, 34, t, True), style("h2", o["head"], o["weight"], 21, 27, t / 2), style("h3", o["head"], o["weight"], 17, 23), style("body", o["body"], 400, 16, 24),
              style("label", o["body"], 600, 16, 22, 0, True), style("small", o["body"], 400, 14, 20), style("tiny", o["body"], 600, 12, 16, 0, True)]
    vals = lambda p: "\n".join("    %s: Color(0xff%s)," % (n, p[n][1:]) for n in names)
    return """// %s. One place for colours, type and shape.
import 'package:flutter/material.dart';

class Kit extends ThemeExtension<Kit> {
  const Kit({%s});
  final Color %s;

  static const double card = %d, control = %d, border = %d;
%s

  static const light = Kit(
%s
  );
  static const dark = Kit(
%s
  );

  static Kit of(BuildContext context) => Theme.of(context).extension<Kit>()!;

  @override
  Kit copyWith() => this;

  @override
  Kit lerp(Kit? other, double t) => t < .5 ? this : other ?? this;

  static ThemeData theme(Brightness b) {
    final c = b == Brightness.dark ? dark : light;
    OutlineInputBorder box(Color color, [double width = 1]) => OutlineInputBorder(borderRadius: BorderRadius.circular(control), borderSide: BorderSide(color: color, width: width));
    return ThemeData(
      useMaterial3: true,
      brightness: b,
      extensions: [c],
      scaffoldBackgroundColor: c.bg,
      fontFamily: body.fontFamily,
      colorScheme: ColorScheme.fromSeed(seedColor: c.brand, brightness: b).copyWith(
          primary: c.brand, onPrimary: c.onBrand, secondaryContainer: c.soft, onSecondaryContainer: c.onSoft, surface: c.bg, onSurface: c.text, onSurfaceVariant: c.muted, outline: c.edge, outlineVariant: c.line, error: c.bad),
      textTheme: ThemeData(brightness: b).textTheme.apply(fontFamily: body.fontFamily, bodyColor: c.text, displayColor: c.text),
      appBarTheme: AppBarTheme(backgroundColor: c.bg, foregroundColor: c.text, elevation: 0, scrolledUnderElevation: 0, centerTitle: false, titleTextStyle: h3.copyWith(color: c.text, fontSize: 19)),
      navigationBarTheme: NavigationBarThemeData(
        backgroundColor: c.raised, indicatorColor: c.soft,
        labelTextStyle: WidgetStateProperty.resolveWith((s) => tiny.copyWith(color: s.contains(WidgetState.selected) ? c.link : c.muted)),
        iconTheme: WidgetStateProperty.resolveWith((s) => IconThemeData(color: s.contains(WidgetState.selected) ? c.onSoft : c.muted)),
      ),
      inputDecorationTheme: InputDecorationTheme(
        filled: true, fillColor: c.raised, hintStyle: body.copyWith(color: c.muted), errorStyle: small.copyWith(color: c.bad), contentPadding: const EdgeInsets.symmetric(horizontal: 14, vertical: 14),
        enabledBorder: box(c.edge), focusedBorder: box(c.link, 2), errorBorder: box(c.bad, 2), focusedErrorBorder: box(c.bad, 2),
      ),
    );
  }
}
""" % (MARK, ", ".join("required this." + n for n in names), ", ".join(names), o["card"], o["control"], o["border"], "\n".join(styles), vals(o["colors"]["light"]), vals(o["colors"]["dark"]))


MAIN = """import 'package:flutter/material.dart';

import 'kit/theme.dart';
import 'routes.dart';

void main() => runApp(const App());

class App extends StatelessWidget {
  const App({super.key});

  @override
  Widget build(BuildContext context) => MaterialApp(
        title: %s,
        debugShowCheckedModeBanner: false,
        theme: Kit.theme(Brightness.light),
        darkTheme: Kit.theme(Brightness.dark),
%s        onGenerateInitialRoutes: (_) => [routeTo(start)],
        onGenerateRoute: (s) => routeTo((s.name ?? '').replaceFirst('/', '')),
      );
}
"""
SHELL = """
bool shellOpen = false;

/// The tabs. Each one keeps its place.
class Shell extends StatefulWidget {
  const Shell({super.key});

  @override
  State<Shell> createState() => _ShellState();
}

class _ShellState extends State<Shell> {
  @override
  void initState() {
    super.initState();
    shellOpen = true;
  }

  @override
  void dispose() {
    shellOpen = false;
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => ValueListenableBuilder(
        valueListenable: tab,
        builder: (context, now, _) {
          final wide = MediaQuery.sizeOf(context).width >= 800;
          final body = IndexedStack(index: now, children: [for (final t in tabs) screens[t]!()]);
          if (wide) {
            return Scaffold(
              body: Row(children: [
                SafeArea(child: NavigationRail(labelType: NavigationRailLabelType.all, selectedIndex: now, onDestinationSelected: (i) => tab.value = i, destinations: [for (final (icon, label) in _tabs) NavigationRailDestination(icon: Icon(icon), label: Text(label))])),
                Expanded(child: body),
              ]),
            );
          }
          return Scaffold(
            body: body,
            bottomNavigationBar: NavigationBar(selectedIndex: now, onDestinationSelected: (i) => tab.value = i, destinations: [for (final (icon, label) in _tabs) NavigationDestination(icon: Icon(icon), label: label)]),
          );
        },
      );
}
"""


def write(plan, folder, out, fonts):
    o, app, out = looks.look(plan), plan["app"], Path(out)
    lib, tabs, start = out / "lib", app.get("tabs") or [], native.start(plan)
    shutil.rmtree(lib, ignore_errors=True)
    shutil.rmtree(out / "test", ignore_errors=True)

    def put(path, text):
        p = out / path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
    pics = native.copy_pictures(plan, folder, out / "assets/pictures")
    (out / "assets/fonts").mkdir(parents=True, exist_ok=True)
    fam = {}
    for (f, w), file in fonts.items():
        shutil.copy(file, out / "assets/fonts" / looks.file_of(f, w))
        fam.setdefault(f, []).append(w)
        for lic in Path(file).parent.glob("LICENSE-*.txt"):
            shutil.copy(lic, out / "assets/fonts" / lic.name)
    put("lib/kit/blocks.dart", (KITS / "flutter/blocks.dart").read_text(encoding="utf-8"))
    put("lib/kit/theme.dart", theme(o, fonts))
    c = plan.get("connect") or {}
    put("lib/data/server.dart", (KITS / "flutter/server.dart").read_text(encoding="utf-8").replace("__FORMS__", s(plans.send_url(plan, native=True))).replace("__LOGIN__", s((c.get("login") or "").rstrip("/"))))
    put("lib/data/words.dart", "// Small texts of the kit, in one place for translation\nconst words = <String, String>{\n%s\n};\n" % "\n".join("  %s: %s," % (s(k), s(v)) for k, v in plans.words(plan).items()))
    for key, x in app["screens"].items():
        file = key.replace("-", "_")
        args = [s(x["title"])] + (["big: true"] if key in tabs and not native.full(x) else []) + (["full: true"] if native.full(x) else []) + (["modal: true"] if x.get("kind") == "modal" else [])
        body = "".join("          %s,\n" % block(b, plan, pics, 10) for b in x["blocks"])
        put("lib/screens/%s.dart" % file, "import 'package:flutter/material.dart' hide Page;\n\n%simport '../kit/blocks.dart';\n\nclass %s extends StatelessWidget {\n  const %s({super.key});\n\n  @override\n  Widget build(BuildContext context) => const Page(\n        title: %s,\n        children: [\n%s        ],\n      );\n}\n" % (
            "import '../data/server.dart';\n" if any(b["block"] == "login" for b in x["blocks"]) else "", cls(key), cls(key), ",\n        ".join(args), body))
    modals = [k for k, x in app["screens"].items() if x.get("kind") == "modal"]
    label = lambda t: app["screens"][t].get("tab") or app["screens"][t]["title"]
    put("lib/routes.dart", "import 'package:flutter/material.dart';\n\n%s\n// For links from the web into the app, add the package go_router and give every key here a path.\nconst start = %s;\nconst tabs = <String>[%s];\nconst modals = <String>{%s};\nfinal tab = ValueNotifier<int>(0);\n%s\nfinal screens = <String, Widget Function()>{\n%s\n};\n\nRoute<void> routeTo(String key) => MaterialPageRoute(\n      settings: RouteSettings(name: '/$key'),\n      fullscreenDialog: modals.contains(key),\n      builder: (_) => tabs.contains(key) ? %s : (screens[key] ?? screens[start]!)(),\n    );\n%s" % (
        "".join("import 'screens/%s.dart';\n" % k.replace("-", "_") for k in sorted(app["screens"])), s(start), ", ".join(map(s, tabs)), ", ".join(map(s, modals)),
        "const _tabs = <(IconData, String)>[%s];\n" % ", ".join("(Icons.%s, %s)" % (ICONS[app["screens"][t]["icon"]]["flutter"], s(label(t))) for t in tabs) if tabs else "",
        "\n".join("  %s: () => const %s()," % (s(k), cls(k)) for k in app["screens"]), "const Shell()" if tabs else "screens[key]!()", SHELL if tabs else "\nbool shellOpen = false;\n"))
    rtl = "        builder: (context, child) => Directionality(textDirection: TextDirection.rtl, child: child!),\n" if o["rtl"] else ""
    put("lib/main.dart", MAIN % (s(plan["name"]), rtl))
    name = project(plan)
    v = (re.sub(r"^\D*", "", str(plan.get("version", "1.00"))).split(".") + ["0", "0"])[:3]
    fam_yaml = "  fonts:\n" + "".join("    - family: %s\n      fonts:\n%s" % (f, "".join("        - asset: assets/fonts/%s\n          weight: %d\n" % (looks.file_of(f, w), w) for w in ws)) for f, ws in fam.items()) if fam else ""
    put("pubspec.yaml", "name: %s\ndescription: %s\npublish_to: none\nversion: %s+1\n\nenvironment:\n  sdk: ^3.6.0\n\ndependencies:\n  flutter:\n    sdk: flutter\n  http: ^1.2.0\n  url_launcher: ^6.3.0\n\ndev_dependencies:\n  flutter_test:\n    sdk: flutter\n  flutter_lints: ^5.0.0\n\nflutter:\n  uses-material-design: true\n%s%s" % (
        name, '"%s"' % (plan.get("slogan") or plan["name"]).replace("\\", "").replace('"', "'"), ".".join(str(int(x)) for x in v), "  assets:\n    - assets/pictures/\n" if pics else "", fam_yaml))
    put("analysis_options.yaml", "include: package:flutter_lints/flutter.yaml\n\nlinter:\n  rules:\n    camel_case_types: false\n    curly_braces_in_flow_control_structures: false\n")
    put("test/screens_test.dart", """import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:%s/kit/theme.dart';
import 'package:%s/main.dart';
import 'package:%s/routes.dart';

void main() {
  for (final key in screens.keys) {
    for (final (name, size, scale) in [('small phone', const Size(360, 640), 1.0), ('big text', const Size(390, 844), 1.6), ('tablet', const Size(1024, 768), 1.0)]) {
      for (final b in Brightness.values) {
        testWidgets('$key on $name, ${b.name}', (t) async {
          t.view.physicalSize = size;
          t.view.devicePixelRatio = 1;
          addTearDown(t.view.reset);
          await t.pumpWidget(MaterialApp(theme: Kit.theme(b), home: MediaQuery(data: MediaQueryData(size: size, textScaler: TextScaler.linear(scale)), child: screens[key]!())));
          await t.pump(const Duration(milliseconds: 300));
          expect(t.takeException(), isNull);
          await expectLater(t, meetsGuideline(labeledTapTargetGuideline));
        });
      }
    }
  }

  testWidgets('the app starts', (t) async {
    await t.pumpWidget(const App());
    await t.pump(const Duration(milliseconds: 300));
    expect(t.takeException(), isNull);
  });
}
""" % (name, name, name))
    try:
        initial_icon(o, plan["name"], 1024, fonts.get((o["head"], o["weight"]))).save(out / "assets/icon.png")
    except ImportError:
        pass
    put("README.md", "# %s\n\n%s\n\n```\nflutter pub get\nflutter run\n```\n\n%sScreens: `lib/screens`. Look: `lib/kit/theme.dart`. Server: `lib/data/server.dart`. Check: `flutter analyze`, `flutter test`.\n\nApp icon: `assets/icon.png` is a first draft. Replace it, then use the package flutter_launcher_icons.\n\n%s\n" % (
        plan["name"], plan.get("slogan", ""), "" if (out / "android").is_dir() else "First time: `%s`\n\n" % create(plan), MARK))
    return out


def project(plan):
    n = re.sub(r"[^a-z0-9]+", "_", plan["name"].lower()).strip("_")
    return n if re.match("[a-z]", n) else "app_" + n if n else "app"


def create(plan):
    ident = (plan.get("app_id") or "com.example.app").split(".")
    return "flutter create . --project-name %s --org %s --platforms android,ios,web" % (project(plan), ".".join(ident[:-1]))


def make(plan, folder, out, fonts):
    out = Path(out)
    if out.exists() and any(out.iterdir()):
        raise Stop("%s is already there. An app is yours after the first build, so it is never overwritten. Choose another --out" % out)
    out.mkdir(parents=True, exist_ok=True)
    tool = shutil.which("flutter")
    if tool:
        r = subprocess.run([tool] + create(plan).split()[1:], cwd=out, text=True, capture_output=True, encoding="utf-8", errors="replace")
        if r.returncode:
            raise Stop("flutter create did not work:\n" + (r.stdout + r.stderr)[-1500:])
    return write(plan, folder, out, fonts), bool(tool)
