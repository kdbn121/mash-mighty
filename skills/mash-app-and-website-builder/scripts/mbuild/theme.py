"""The look as files for other tools: CSS, Tailwind, Compose, SwiftUI and design token JSON."""
import json
from pathlib import Path

from . import look as looks
from .web import MARK, kebab, tokens_css


def camel(k):
    return k[0].upper() + k[1:]


def write(plan, out):
    o, out = looks.look(plan), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    L, D = o["colors"]["light"], o["colors"]["dark"]
    (out / "tokens.css").write_text(tokens_css(o), encoding="utf-8")
    (out / "tailwind.css").write_text('/* %s. For Tailwind 4: put this after tokens.css. Then use bg-brand, text-muted, rounded-card, font-head */\n@import "tailwindcss";\n@theme inline {\n%s\n  --radius-card: var(--card);\n  --radius-control: var(--control);\n  --font-head: var(--head);\n  --font-sans: var(--body);\n}\n'
                                      % (MARK, "\n".join("  --color-%s: var(--%s);" % (kebab(k), kebab(k)) for k in L)), encoding="utf-8")
    hexes = lambda p: {k: {"$type": "color", "$value": v} for k, v in p.items()}
    size = lambda n: {"$type": "dimension", "$value": {"value": n, "unit": "px"}}
    (out / "tokens.json").write_text(json.dumps({"light": hexes(L), "dark": hexes(D), "radius": {"card": size(o["card"]), "control": size(o["control"])}, "space": {str(n): size(n) for n in looks.SPACE},
                                                 "font": {"head": {"$type": "fontFamily", "$value": o["head"]}, "body": {"$type": "fontFamily", "$value": o["body"]}}}, indent=1) + "\n", encoding="utf-8")
    roles = [("primary", "brand"), ("onPrimary", "onBrand"), ("primaryContainer", "soft"), ("onPrimaryContainer", "onSoft"), ("secondaryContainer", "soft"), ("onSecondaryContainer", "onSoft"), ("tertiary", "accent"), ("onTertiary", "onAccent"), ("background", "bg"),
             ("onBackground", "text"), ("surface", "bg"), ("onSurface", "text"), ("surfaceVariant", "surface"), ("onSurfaceVariant", "muted"), ("surfaceContainer", "raised"), ("outline", "edge"), ("outlineVariant", "line"), ("error", "bad")]
    k = lambda p: ",\n".join("    %s = Color(0xFF%s)" % (r, p[c][1:].upper()) for r, c in roles)
    (out / "Theme.kt").write_text("""// %s. Jetpack Compose, Material 3
package %s.ui

import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Shapes
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp

private val Light = lightColorScheme(
%s,
)
private val Dark = darkColorScheme(
%s,
)
private val Corners = Shapes(small = RoundedCornerShape(%d.dp), medium = RoundedCornerShape(%d.dp), large = RoundedCornerShape(%d.dp))

@Composable
fun AppTheme(dark: Boolean = isSystemInDarkTheme(), content: @Composable () -> Unit) {
    MaterialTheme(colorScheme = if (dark) Dark else Light, shapes = Corners, content = content)
}
""" % (MARK, plan.get("app_id") or "com.example.app", k(L), k(D), o["control"], o["card"], o["card"]), encoding="utf-8")
    (out / "Theme.swift").write_text("""// %s. SwiftUI
import SwiftUI
import UIKit

private func pair(_ light: UInt32, _ dark: UInt32) -> Color {
    Color(UIColor { $0.userInterfaceStyle == .dark ? UIColor(hex: dark) : UIColor(hex: light) })
}

private extension UIColor {
    convenience init(hex: UInt32) {
        self.init(red: CGFloat(hex >> 16 & 0xFF) / 255, green: CGFloat(hex >> 8 & 0xFF) / 255, blue: CGFloat(hex & 0xFF) / 255, alpha: 1)
    }
}

/// Color.kit.brand, RoundedRectangle(cornerRadius: Kit.card, style: .continuous)
enum Kit {
    static let card: CGFloat = %d
    static let control: CGFloat = %d
%s
}

extension Color { static let kit = Kit.self }
""" % (MARK, o["card"], o["control"], "\n".join("    static let %s = pair(0x%s, 0x%s)" % (n, L[n][1:].upper(), D[n][1:].upper()) for n in L)), encoding="utf-8")
    return ["tokens.css", "tailwind.css", "tokens.json", "Theme.kt", "Theme.swift"]
