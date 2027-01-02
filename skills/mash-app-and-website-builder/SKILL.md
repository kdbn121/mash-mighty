---
name: "mash-app-and-website-builder"
description: "Plan, design, write, build, check and launch a whole app, a website or both from one plan: clickable review file first, then a website of real pages, an installable web app, a real Expo (React Native) app and a real Flutter app with the same look, plus themes for Tailwind, Jetpack Compose and SwiftUI. Use for /mash-app-and-website-builder, 'build me an app', 'make an app and a website', 'mobile app for my shop', 'iPhone and Android app', 'turn my website into an app', 'app design', 'app prototype', 'which framework', 'Flutter or React Native', 'make my app look native', 'check my app before launch', 'publish to App Store or Google Play', 'booking, shop, restaurant, learning, finance, social app'. Writes the texts, chooses the look, measures the result in a real browser, audits any code. Not for editing one existing small page, and not for a film-like scroll website alone (mash-websitemaker-all-in-one)."
---

# MASH App and Website Builder

One plan in, website and apps out. By MASHWOOD CREATIONS. MIT. Works in Claude, MiniMax, Codex, Gemini, Cursor and others.

`B` below is `python <this folder>/scripts/builder.py`. `P` is the project folder. First time: `B doctor`, then install only what the job needs.

## Pick the job

| The user wants | Do |
|---|---|
| A new app, website or both | **Build**, all steps below |
| To know which way to build | `B choose NEEDS...`, then `references/choose.md` |
| A better looking or more native app that exists | `references/design.md`, then the file for its stack, then `B look` or `B audit` |
| A check before launch | `B audit FOLDER`, `B look FOLDER`, then `references/launch.md` |
| An editor for people who cannot code, or an internal tool | `references/visual-builders.md` |
| A feature in an app that exists | Read its code first and keep its stack and style. Use the kits as patterns only |

## Build

**1. Know enough.** Ask at most three things, in one message, and only what changes the result: who uses it and for what one thing, app or website or both, the name and colour. Guess the rest and write every guess into `assumed` in the plan. Does the user have a website, menu, price list or logo? Read that first.

**2. Choose the way.** `B choose found stores react ...`. Say the pick, the reason and the risk in two lines.

**3. Write the plan.** `B new P --type restaurant --name "Name" --brand "#0f5f56"`, then edit `P/plan.json`. This is the real work:
- **Screens:** `references/screens.md`. Draw the way from opening to done. Delete what does not serve it.
- **Look:** `references/design.md`. Choose the look for this subject, not out of habit.
- **Words and pictures:** `references/content.md`. Replace every `[text]`. Only true prices, reviews, numbers and people. Pictures into `P/pictures`.
- `B blocks` lists all blocks, looks and icons. `B plan P` lists mistakes.

**4. Review file first.** `B make review P` gives one HTML file with website and app in it: phone, tablet and computer size, light and dark, every button works, open points at the side. Look at it yourself, fix the two weakest things, then show it. **Stop here and wait for a yes** before building apps or uploading anything.

**5. Build.**

| `B make ...` | Gives |
|---|---|
| `site P` | Website of real pages: search texts, sitemap, security headers, mail form for PHP hosting |
| `webapp P` | The app for any web server. Installs on phones, opens without a network |
| `expo P` | React Native project in TypeScript: `references/expo.md` |
| `flutter P` | Flutter project with a test for every screen: `references/flutter.md` |
| `theme P` | Colours and shapes for Tailwind, Compose, SwiftUI, design tokens: `references/native.md` |

`site` and `webapp` are made new each time: change the plan. `expo` and `flutter` belong to the user after the first build and are never overwritten: change their code.

**6. Make it real.** The kit has screens, forms, states and navigation. It has no server. Connect accounts, data, payment and messages with `references/backend.md`. Until then it says "not connected" by itself. Never fake a success.

**7. Prove it.**
- `B look P/site` and `B look P/webapp`: pictures of every page, phone and computer, light and dark, with measured faults. Open the pictures. Score with the table in `references/design.md`, fix everything under 8.
- Expo: `npx tsc --noEmit`, `npx expo export --platform all`, then a real phone. Flutter: `flutter analyze`, `flutter test`, then a real phone.
- `B audit FOLDER`: secrets, open doors, leftovers. Every FIX must be gone.
- Never say a check was done when it was not. Say what you could not test, for example a real iPhone.

**8. Hand over or launch.** `B pack P/site` makes a zip with the version in its name. `references/launch.md` for hosting and both stores. Tell the user what is done, what is open, and the one next step.

## House rules

- Every login has sign up, **Forgot password** and, in an app, a way to delete the account.
- Version number in the footer and in the zip name. Raise it at every release.
- Light and dark, phone and computer, big text, keyboard and screen reader: always, not as an extra.
- Every list has an empty, loading and error state. Every form says what went wrong beside the field.
- No secret key in an app or web page. Ever.
- No long dashes, no filler words, no invented proof.
- Study other apps for how they solve a problem, never copy their pictures, words, code or brand: `references/choose.md`, last part.
- Uploading, publishing and paying happen only after the user says yes to exactly that.

## Without a terminal

With MCP: the tools `choose_way`, `new_plan`, `list_blocks`, `check_plan`, `make`, `audit_code`, `look_at` do the same. With neither: write the plan from `references/screens.md`, build a single HTML review file by hand with the rules in `references/design.md`, and give the user the commands.

## With other MASH skills

Use them when they are installed: `mash-websitemaker-all-in-one` for walk-in and film-like websites, `mash-logo-maker` for the logo and app icon, `mash-local-image-photo-gen` for pictures, `mash-ai-bot` for a chat helper, `mash-seo-eco-ux-ui-webchecker` and `mash-website-qa` before launch, `mash-tube-glass-effect-promo` for the promo film.

## When something goes wrong

| You see | Do |
|---|---|
| `The plan has N mistakes` | Each line says where and what is allowed |
| `Font ... not loaded` | No network. System fonts are used. Run it again later |
| `create-expo-app did not work` | `B doctor`. Node 20 or newer, and free disk space |
| `... is already there` | Apps are not overwritten. New `--out`, or edit the code |
| A type error after an update | The installed version decides. Read its docs, `references/expo.md` |
