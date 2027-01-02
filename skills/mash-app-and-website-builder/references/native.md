# Kotlin with Compose, Swift with SwiftUI

The tool gives the theme and the clickable review file, not the screens. Write these by hand and build them in Android Studio or Xcode. Say clearly to the user that nothing here was compiled by the tool.

`B make theme P` writes `Theme.kt`, `Theme.swift`, `tokens.css`, `tailwind.css`, `tokens.json` (design tokens, for design tools too).

## Compose
- New project: Empty Activity. Put `Theme.kt` into the `ui` package.
- A screen is two functions: `BasketRoute` takes the ViewModel, `BasketScreen(state, onEvent)` only draws. Previews use the second one: light, dark, big text, tablet.
- `ViewModel` holds one `StateFlow<BasketUiState>` (sealed interface). Read it with `collectAsStateWithLifecycle()`.
- Repository is the only way to data. With a network: the database is the truth, the network fills it.
- Lists: `LazyColumn` with `key`. Edge to edge: take the insets from `Scaffold`.
- Big screens: window size classes, list and details side by side from 840 dp.
- Modules only when the build is slow or teams get in each other's way: `app`, `feature:x`, `core:design`, `core:data`.

## SwiftUI
- New project: App. Add `Theme.swift`. Use `Color.kit.brand`.
- `@Observable` model per screen, owned with `@State`, passed down. Data behind a protocol with a fake for previews and tests.
- `NavigationStack` with a path of values. `.sheet` for a small job with its own end.
- System first: `List`, `Form`, `Toggle`, `.searchable`, `.refreshable`, `ContentUnavailableView` for empty. They bring dark mode, big text and the newest system look with them.
- Text styles (`.title2`, `.body`), not fixed sizes. `.monospacedDigit()` for changing numbers.
- Animation: `withAnimation(.snappy)` for state, `matchedGeometryEffect` when a thing becomes another. Respect `accessibilityReduceMotion`.

Older UIKit app: keep it, put new screens in with `UIHostingController`, one at a time.
