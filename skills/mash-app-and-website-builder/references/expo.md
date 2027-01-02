# Expo and React Native

**The installed version decides, not your memory.** Names and imports move with every SDK. Before you use an API: read `AGENTS.md` in the project, the types in `node_modules/<package>`, or `https://docs.expo.dev/versions/v<number>.0.0/`. Install with `npx expo install NAME`, never with plain npm, so versions fit together.

## What you got
| Place | Holds |
|---|---|
| `src/app` | One file is one screen. `(tabs)/_layout.tsx` is the real system tab bar, `_layout.web.tsx` the one for the web |
| `src/kit/blocks.tsx` | All blocks, `go()` to move, `enter()` for one-way doors |
| `src/kit/theme.ts` | Colours, type, corners, spacing. `useKit()` follows dark mode |
| `src/data/server.ts` | The only file that talks to the server |
| `src/data/words.ts` | Small texts for translation |

Run: `npx expo start`, scan with Expo Go. Check: `npx tsc --noEmit`, `npx expo-doctor`. Store build without a Mac: `npx eas-cli@latest build`.

## From kit to product
1. **Data:** TanStack Query for everything from the server (cache, retry, refresh). Show old data while the new one loads.
2. **Sign in:** keep the token in `expo-secure-store`, never in AsyncStorage. Hide the signed-in screens with `Stack.Protected`.
3. **Lists over about 50 rows:** FlashList or FlatList with steady keys. `ScrollView` draws all of them at once.
4. **Small settings:** a small key-value store. Bigger data without a network: `expo-sqlite`.
5. **Movement with the finger:** Gesture Handler and Reanimated, only on the UI thread, with the finger's speed handed to the spring.
6. **Keyboard:** test every form on a small phone with the keyboard open. `react-native-keyboard-controller` when the built-in way is not enough.
7. **Links:** every screen already has an address. Add your domain for universal links and app links.

## Mistakes that show
- `Dimensions.get()` instead of `useWindowDimensions()`: breaks on folding phones and split screen.
- Fixed numbers for the notch: use safe area insets.
- Judging speed in Expo Go or a development build. Measure a release build on the slowest phone you support.
- `useMemo` everywhere. Measure first, fix the one slow thing, measure again.
- Editing `ios/` or `android/` by hand when they are made by prebuild. Put it into `app.json` or a config plugin.
- Updates over the air are for fixes in JavaScript, not for new native parts or a different app.
