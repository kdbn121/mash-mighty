# Choose the way, and how much structure

## First: does it need an app at all?
An app costs more to make, test, update and get installed. It earns its place when people use it weekly, need it without a network, need push messages, or need the camera, location or other parts of the phone. Otherwise make the website very good and offer the web app.

`B choose` scores this. The words: `found stores iphone android push offline device widgets drawn react dart kotlin swift fast cheap editors internal noma`.

| Way | Right when | Not when |
|---|---|---|
| Website | Found by search, read, compared, contacted | Used daily with an account |
| Web app | One build, no store, budget is small, staff tools | iPhone push matters much, Bluetooth, background location |
| Expo | iPhone and Android, team knows React or JavaScript, no Mac | Almost everything is drawn by hand |
| Flutter | Own look on every device, many drawn or animated screens, team knows Dart | The web version must be found by search |
| Compose / SwiftUI | One phone system, newest system features, watch, widgets, car | Both systems with a small team |

Two good answers often live together: website for finding, app for using. One plan makes both.

Both Expo and Flutter are safe choices. Take the one the team can read. Do not rewrite a working app to change sides.

## How much structure
Start with the smallest thing that keeps these five rules. Add a library when a real problem shows up, not before.

1. The screen shows the state. It does not decide anything.
2. Each piece of state has one owner.
3. Events go one way: tap, owner changes state, screen draws again.
4. Data comes through one small type (`server.ts`, `server.dart`), so tests can use a fake.
5. Loading, empty, error and ready are named states, not four booleans.

| Size | Expo | Flutter | Kotlin | Swift |
|---|---|---|---|---|
| A few screens | `useState`, one server file | `setState`, `ValueNotifier` | ViewModel + StateFlow | `@Observable` model |
| State shared by screens | Zustand or Jotai. Server data: TanStack Query | Riverpod or Provider | + repository, Hilt, Room | model in the environment |
| Many features, several teams | One folder or package per feature | Dart workspace, Bloc | Gradle modules | Swift packages |

Time to step up: two screens copy the same data by hand, a fix here breaks something there, or a test must start the whole app.

**Folders for a big app:** `app` (start, navigation) uses `features`, features use `core` (design, data, network, database). A feature never imports another feature: it only knows its address. `core` never imports a feature. Put a thing into `core` when a second feature needs it, not before.

## What to test
| Part | Test |
|---|---|
| State owner | Every change, also failure and answers in the wrong order |
| Data type | Server format to app format |
| Screen | Each state draws, each tap calls the right thing |
| The one way that earns money | From start to done on a real phone or emulator |

## Learn from others without copying
Before a screen type you do not know well, look at 5 to 10 real apps of that kind: store pictures, your own phone, open source apps (search GitHub for `topic:flutter-app`, `topic:react-native-app`, `topic:ios-app`, `topic:android-app` with the subject). Note the skeleton: order of things, which control, where the main button is, what is missing.

- Take the pattern, never pictures, words, icons, brand or a screen one to one.
- **Code has a licence.** MIT, BSD, Apache: may be used, keep its notice. GPL, AGPL: your app must be open too, and it does not fit the App Store well. No licence file: you may read it, not use it. "Free UI kit" says nothing until the licence does.
- Old sample apps teach layout, not today's code. Look at the date of the last change.
