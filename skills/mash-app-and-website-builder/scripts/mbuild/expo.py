"""Plan to Expo: a real React Native project for iPhone, Android and web, with readable code."""
import json
import re
import shutil
import subprocess
from pathlib import Path

from . import KITS, Stop, look as looks, native, plan as plans
from .plan import ICONS
from .web import MARK, initial_icon


def js(x):
    return json.dumps(x, ensure_ascii=False)


class Raw(str):
    """Code, not text."""


def lit(x, ind=0):
    """A JavaScript value that is nice to read."""
    if isinstance(x, Raw):
        return str(x)
    if isinstance(x, dict):
        one = "{ " + ", ".join("%s: %s" % (k if re.fullmatch(r"[A-Za-z_]\w*", k) else js(k), lit(v)) for k, v in x.items()) + " }"
        return one
    if isinstance(x, list):
        if all(not isinstance(i, (dict, list)) for i in x):
            return "[" + ", ".join(lit(i) for i in x) + "]"
        pad = " " * (ind + 2)
        return "[\n" + "".join(pad + lit(i, ind + 2) + ",\n" for i in x) + " " * ind + "]"
    return js(x)


def images(x, pics):
    """Picture names become require() calls. Missing ones are left out, so a tinted panel shows."""
    if isinstance(x, dict):
        out = {}
        for k, v in x.items():
            if k == "image":
                if v in pics:
                    out[k] = Raw("require('@/assets/pictures/%s')" % pics[v])
            else:
                out[k] = images(v, pics)
        return out
    return [images(i, pics) for i in x] if isinstance(x, list) else x


def screen_code(key, plan, pics):
    s = plan["app"]["screens"][key]
    used = sorted({native.NAMES[b["block"]] for b in s["blocks"]} | {"Screen"})
    rows = []
    for b in s["blocks"]:
        attrs = []
        for k, v in images(native.props(b, plan), pics).items():
            if isinstance(v, str) and not isinstance(v, Raw) and not re.search(r'["\\\n{}<>&]', v):
                attrs.append('%s="%s"' % (k, v))
            elif v is True:
                attrs.append(k)
            else:
                attrs.append("%s={%s}" % (k, lit(v, 6)))
        line = "      <%s %s />" % (native.NAMES[b["block"]], " ".join(attrs))
        rows.append(line if len(line) < 130 else "      <%s\n%s\n      />" % (native.NAMES[b["block"]], "\n".join("        " + a.replace("\n", "\n  ") for a in attrs)))
    tab = key in (plan["app"].get("tabs") or [])
    name = "".join(p.capitalize() for p in key.split("-")) + "Screen"
    title = js(s["title"]) if re.search(r'["\\{}<>&]', s["title"]) else '"%s"' % s["title"]
    return "import { %s } from '@/kit/blocks';\n\nexport default function %s() {\n  return (\n    <Screen title=%s%s>\n%s\n    </Screen>\n  );\n}\n" % (
        ", ".join(used), name, "{%s}" % title if title != '"%s"' % s["title"] else title, " big" if tab and not native.full(s) else " full" if native.full(s) else "", "\n".join(rows))


def theme_ts(o, fonts):
    def fam(f, w):
        return "fontFamily: '%s'" % Path(looks.file_of(f, w)).stem if (f, w) in fonts else "fontWeight: '%d' as const" % w
    head, body, strong = fam(o["head"], o["weight"]), fam(o["body"], 400), fam(o["body"], 600)
    t = o["track"]
    rows = [("big", head, 36, 39, t), ("h1", head, 30, 34, t), ("h2", head, 21, 27, t / 2), ("h3", head, 17, 23, 0), ("body", body, 16, 24, 0), ("label", strong, 16, 22, 0), ("small", body, 14, 20, 0), ("tiny", strong, 12, 16, 0)]
    c = {m: {k: v for k, v in p.items()} for m, p in o["colors"].items()}
    return """// %s. One place for colours, type, shape and spacing.
import { useColorScheme } from 'react-native';

export const colors = {
  light: %s,
  dark: %s,
};
export const shape = { card: %d, control: %d, border: %d };
export const space = { s: 8, m: 16, l: 26, xl: 44 };
export const type = {
%s
};

export function useKit() {
  const dark = useColorScheme() === 'dark';
  return { dark, c: dark ? colors.dark : colors.light };
}
""" % (MARK, lit(c["light"]), lit(c["dark"]), o["card"], o["control"], o["border"],
       "\n".join("  %s: { %s, fontSize: %d, lineHeight: %d, letterSpacing: %s%s }," % (n, f, s, l, round(s * k, 2), ", fontVariant: ['tabular-nums' as const]" if n in ("h1", "label", "tiny") else "") for n, f, s, l, k in rows))


ROOT = """import { useFonts } from 'expo-font';
import { DarkTheme, DefaultTheme, Stack, ThemeProvider } from 'expo-router';
import * as SplashScreen from 'expo-splash-screen';
import { useEffect } from 'react';
import { Pressable } from 'react-native';

import { go, Icon } from '@/kit/blocks';
import { useKit } from '@/kit/theme';
import { words as w } from '@/data/words';

SplashScreen.preventAutoHideAsync();

export default function RootLayout() {
  const { dark, c } = useKit();
  const [ready, failed] = useFonts({%s});
  useEffect(() => { if (ready || failed) SplashScreen.hideAsync(); }, [ready, failed]);
  if (!ready && !failed) return null;
  const base = dark ? DarkTheme : DefaultTheme;
  const close = () => <Pressable accessibilityRole="button" accessibilityLabel={w.close} onPress={() => go('back')} style={{ width: 44, height: 44, alignItems: 'center', justifyContent: 'center' }}><Icon name="close" /></Pressable>;
  return (
    <ThemeProvider value={{ ...base, colors: { ...base.colors, primary: c.link, background: c.bg, card: c.bg, text: c.text, border: c.line } }}>
      <Stack screenOptions={{ headerShadowVisible: false, headerBackButtonDisplayMode: 'minimal', contentStyle: { backgroundColor: c.bg }%s }}>
%s
      </Stack>
    </ThemeProvider>
  );
}
"""
TABS = """import { NativeTabs } from 'expo-router/native-tabs';

import { useKit } from '@/kit/theme';

// The real tab bar of iOS and Android. The web version is in _layout.web.tsx
export default function TabsLayout() {
  const { c } = useKit();
  return (
    <NativeTabs backgroundColor={c.raised} tintColor={c.link} iconColor={{ default: c.muted, selected: c.link }} labelStyle={{ default: { color: c.muted }, selected: { color: c.link } }} indicatorColor={c.soft}>
%s
    </NativeTabs>
  );
}
"""
TABS_WEB = """import { Tabs } from 'expo-router/js-tabs';

import { Icon } from '@/kit/blocks';
import { useKit } from '@/kit/theme';

export default function TabsLayout() {
  const { c } = useKit();
  return (
    <Tabs screenOptions={{ headerShown: false, tabBarActiveTintColor: c.link, tabBarInactiveTintColor: c.muted, tabBarStyle: { backgroundColor: c.raised, borderTopColor: c.line, height: 62, paddingTop: 6 } }}>
%s
    </Tabs>
  );
}
"""


def write(plan, folder, out, fonts):
    """Write the app into a fresh Expo project folder."""
    o, app, out = looks.look(plan), plan["app"], Path(out)
    src = out / "src"
    for old in ("app", "components", "constants", "hooks", "kit", "data"):
        shutil.rmtree(src / old, ignore_errors=True)
    (src / "global.css").unlink(missing_ok=True)
    tabs, start = app.get("tabs") or [], native.start(plan)

    def put(path, text):
        p = src / path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
    shutil.rmtree(out / "assets/pictures", ignore_errors=True)
    pics = native.copy_pictures(plan, folder, out / "assets/pictures")
    (out / "assets/fonts").mkdir(parents=True, exist_ok=True)
    for (f, w), file in fonts.items():
        shutil.copy(file, out / "assets/fonts" / looks.file_of(f, w))
        for lic in Path(file).parent.glob("LICENSE-*.txt"):
            shutil.copy(lic, out / "assets/fonts" / lic.name)
    used = {x["icon"] for _, k, s in plans.parts({"app": app}) for x in [s, *s["blocks"], *[i for b in s["blocks"] for i in (b.get("items") or []) if isinstance(i, dict)]] if x.get("icon")}
    used |= {"search", "image", "next", "down", "check", "close", "minus", "plus", "eye", "eye-off", "error", "offline", "send", "pin", "clock", "phone", "mail"}
    put("kit/icons.ts", "// SF Symbols on iPhone, Material Symbols on Android and web\nexport const symbols = {\n%s\n} as const;\nexport type IconName = keyof typeof symbols;\n" % "\n".join(
        "  %s: { ios: '%s', android: '%s', web: '%s' }," % (js(k).replace('"', "'"), ICONS[k]["sf"], ICONS[k]["material"], ICONS[k]["material"]) for k in sorted(used)))
    put("kit/blocks.tsx", (KITS / "expo/blocks.tsx").read_text(encoding="utf-8"))
    put("kit/theme.ts", theme_ts(o, fonts))
    c = plan.get("connect") or {}
    put("data/server.ts", (KITS / "expo/server.ts").read_text(encoding="utf-8").replace("__FORMS__", js(plans.send_url(plan, native=True))).replace("__LOGIN__", js((c.get("login") or "").rstrip("/"))))
    put("data/routes.ts", "export const start = %s;\nexport const tabs: string[] = %s;\n" % (js(start), js(tabs)))
    put("data/words.ts", "// Small texts of the kit, in one place for translation\nexport const words = {\n%s\n};\n" % "\n".join("  %s: %s," % (k, js(v)) for k, v in plans.words(plan).items()))
    for key in app["screens"]:
        put(("app/(tabs)/%s.tsx" if key in tabs else "app/%s.tsx") % key, screen_code(key, plan, pics))
    put("app/index.tsx", "import { Redirect, type Href } from 'expo-router';\n\nimport { start } from '@/data/routes';\n\n// Signed in people can go straight to their first tab from here\nexport default function Index() {\n  return <Redirect href={('/' + start) as Href} />;\n}\n")
    rows = ["        <Stack.Screen name=\"index\" options={{ headerShown: false }} />"] + (['        <Stack.Screen name="(tabs)" options={{ headerShown: false }} />'] if tabs else [])
    for k, s in app["screens"].items():
        if k in tabs:
            continue
        opt = ["title: %s" % js(s["title"])]
        if native.full(s) or k == start:
            opt.append("headerShown: false")
        elif s.get("kind") == "modal":
            opt += ["presentation: 'modal'", "headerLeft: close"]
        rows.append("        <Stack.Screen name=\"%s\" options={{ %s }} />" % (k, ", ".join(opt)))
    fam = (", headerTitleStyle: { fontFamily: '%s' }" % Path(looks.file_of(o["head"], o["weight"])).stem) if (o["head"], o["weight"]) in fonts else ""
    put("app/_layout.tsx", ROOT % (" " + ", ".join("'%s': require('@/assets/fonts/%s')" % (Path(looks.file_of(*k)).stem, looks.file_of(*k)) for k in fonts) + " " if fonts else "", fam, "\n".join(rows)))
    if tabs:
        label = lambda t: app["screens"][t].get("tab") or app["screens"][t]["title"]
        put("app/(tabs)/_layout.tsx", TABS % "\n".join('      <NativeTabs.Trigger name="%s">\n        <NativeTabs.Trigger.Icon sf="%s" md="%s" />\n        <NativeTabs.Trigger.Label>{%s}</NativeTabs.Trigger.Label>\n      </NativeTabs.Trigger>' % (
            t, ICONS[app["screens"][t]["icon"]]["sf"], ICONS[app["screens"][t]["icon"]]["material"], js(label(t))) for t in tabs))
        put("app/(tabs)/_layout.web.tsx", TABS_WEB % "\n".join('      <Tabs.Screen name="%s" options={{ title: %s, tabBarIcon: ({ focused }) => <Icon name="%s" tone={focused ? \'link\' : \'muted\'} /> }} />' % (t, js(label(t)), app["screens"][t]["icon"]) for t in tabs))
    config(plan, o, out, fonts)
    return out


def config(plan, o, out, fonts):
    f = out / "app.json"
    j = json.loads(f.read_text(encoding="utf-8"))
    e, c = j["expo"], o["colors"]
    slug = re.sub(r"[^a-z0-9]+", "-", plan["name"].lower()).strip("-") or "app"
    num = re.sub(r"^\D*", "", str(plan.get("version", "1.00"))).split(".")
    e.update(name=plan["name"], slug=slug, scheme=re.sub("[^a-z0-9]", "", slug) or "app", version=".".join(str(int(x)) for x in (num + ["0", "0"])[:3]), userInterfaceStyle="automatic", orientation="default")
    ident = plan.get("app_id") or "com.example.app"
    e["ios"] = {"bundleIdentifier": ident, "supportsTablet": True}
    e["android"] = {"package": ident, "adaptiveIcon": {"backgroundColor": c["light"]["brand"]}}
    e["web"] = {"output": "single", "favicon": "./assets/images/icon.png", "bundler": "metro"}
    splash = {"backgroundColor": c["light"]["bg"], "dark": {"backgroundColor": c["dark"]["bg"]}}
    try:
        img = out / "assets/images"
        shutil.rmtree(img, ignore_errors=True)
        shutil.rmtree(out / "assets/expo.icon", ignore_errors=True)
        img.mkdir(parents=True)
        font = fonts.get((o["head"], o["weight"]))
        initial_icon(o, plan["name"], 1024, font).save(img / "icon.png")
        initial_icon(o, plan["name"], 1024, font, pad=.2, clear=True).save(img / "android-front.png")
        e["icon"] = "./assets/images/icon.png"
        e["android"]["adaptiveIcon"]["foregroundImage"] = "./assets/images/android-front.png"
        mark = initial_icon(o, plan["name"], 512, font)
        mark.save(img / "splash.png")
        splash.update(image="./assets/images/splash.png", imageWidth=96)
    except ImportError:
        raise Stop("App icons need Pillow: pip install pillow")
    keep = [p for p in e.get("plugins") or [] if (p[0] if isinstance(p, list) else p) not in ("expo-splash-screen",)]
    e["plugins"] = keep + [["expo-splash-screen", splash]]
    f.write_text(json.dumps(j, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    pk = json.loads((out / "package.json").read_text(encoding="utf-8"))
    pk["name"] = slug
    pk.get("scripts", {}).pop("reset-project", None)
    (out / "package.json").write_text(json.dumps(pk, indent=2) + "\n", encoding="utf-8")
    shutil.rmtree(out / "scripts", ignore_errors=True)
    (out / "README.md").write_text("# %s\n\n%s\n\n```\nnpm install\nnpx expo start\n```\n\nScan the code with Expo Go, or press w for the web. Screens: `src/app`. Look: `src/kit/theme.ts`. Server: `src/data/server.ts`.\n\nStore builds: `npx eas-cli@latest build`\n\n%s\n" % (
        plan["name"], plan.get("slogan", ""), MARK), encoding="utf-8")


def make(plan, folder, out, fonts, install=True):
    out = Path(out)
    if out.exists() and any(out.iterdir()):
        if not (out / "src/kit/blocks.tsx").is_file():
            raise Stop("%s is not empty and is not an app made by this tool. Choose another --out" % out)
        raise Stop("%s is already there. An app is yours after the first build, so it is never overwritten. Change its code, or build into a new --out" % out)
    npx = shutil.which("npx")
    if not npx:
        raise Stop("Node.js is missing. Get it from https://nodejs.org, then run this again")
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = [npx, "--yes", "create-expo-app@latest", str(out), "--template", "default", "--yes"] + ([] if install else ["--no-install"])
    r = subprocess.run(cmd, text=True, capture_output=True, encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
    if r.returncode or not (out / "app.json").is_file():
        raise Stop("create-expo-app did not work:\n" + (r.stdout + r.stderr)[-1500:])
    return write(plan, folder, out, fonts)
