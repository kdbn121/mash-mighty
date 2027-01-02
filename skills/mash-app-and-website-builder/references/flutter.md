# Flutter

**The installed version decides.** `flutter --version`, then the docs of that version. `dart fix --apply` repairs most old names. From 3.47 on, `flutter analyze` tells you that `material.dart` is moving into its own package. That is a note, not a mistake: the app builds and runs.

## What you got
| Place | Holds |
|---|---|
| `lib/screens` | One file per screen, only blocks and words |
| `lib/kit/blocks.dart` | All blocks, `go()` to move, `enter()` for one-way doors |
| `lib/kit/theme.dart` | `Kit`: colours (light and dark), text styles, corners. `Kit.of(context).brand` |
| `lib/routes.dart` | Every screen by its key, and the tabs |
| `lib/data/server.dart` | The only file that talks to the server |
| `test/screens_test.dart` | Opens every screen on a small phone, with big text and on a tablet, light and dark, and checks that buttons have names |

First time, when the folder has no `android` and `ios`: run the `flutter create .` line from the project's README. It keeps the files that are there. Then `flutter pub get`, `flutter analyze`, `flutter test`, `flutter run`.

## From kit to product
1. **State:** `setState` inside a block, a `ChangeNotifier` or Riverpod for what screens share. One sealed class per screen for loading, empty, error and ready.
2. **Sign in:** token in `flutter_secure_storage`.
3. **Long lists:** `ListView.builder` or slivers. A `Column` of 500 rows is slow.
4. **Links and the web address bar:** `go_router`, with the keys from `routes.dart` as paths.
5. **Data without a network:** `drift` (SQLite). Small settings: `shared_preferences`.
6. **Real pictures from the web:** a cached image package, and `cacheWidth` so a thumbnail does not decode at full size.
7. **App icon:** `flutter_launcher_icons` with `assets/icon.png`.

## Mistakes that show
- Work or network calls inside `build`. It runs many times.
- `MediaQuery.of(context)` for one value: use `MediaQuery.sizeOf(context)`.
- Fixed heights around text: break with big letters. The tests catch it.
- Using `context` after `await` without `if (!context.mounted) return;`
- iPhone users notice Android habits: `.adaptive` for switches, sliders, progress and dialogs, and keep the edge swipe.
- Speed: only `flutter run --profile` on a real phone counts.
