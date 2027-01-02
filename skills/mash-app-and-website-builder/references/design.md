# Design

## Direction first
Write three lines before any colour: **Subject** (a bakery that opens at seven), **feeling** (warm, quick), **the one thing people remember** (the loaf fills the screen). Every choice must serve them. If a choice would fit any other product just as well, it is a habit, not a decision.

## Looks
| `style` | Character | First view (`hero`) |
|---|---|---|
| `calm` | Quiet, trust. Health, money, services | `split` |
| `crisp` | Exact, compact. Tools, B2B | `split` |
| `bold` | Loud, square. Sport, events, fashion | `poster` |
| `paper` | Warm, bookish. Food, craft, hotels | `wide` |
| `vivid` | Colourful, friendly. Learning, delivery, social | `poster` |
| `glass` | Clear pane over a picture. Travel, music | `pane` |

Change single things in `look`: `brand`, `accent`, `card` and `control` (corner sizes), `head` and `body` (any Google Fonts family), `weight`, `border`, `hero`, `gap`. Two websites for two customers must not look like sisters: change at least the look, the font and the first view.

The tool makes all colours from `brand` and checks every text pair for 4.5 to 1, light and dark. Do not add loose colours to screens. Status colours mean something: never decorate with green or red.

## Rules that make it look made by a person
- One accent, one family of greys, one set of corner sizes, one icon family.
- Big difference between heading and text. Left aligned. Lines of 45 to 75 letters.
- Group by distance before you use boxes. No box in a box.
- Real pictures of the real thing, same light, same style. No picture is better than a wrong one.
- Uneven is fine: one big thing and three small ones beats four equal cards.

**Signs of a template. Take them out:** violet to blue gradients, glowing edges, glass on everything, small capital words over every heading, three equal icon cards, emoji as icons, a pill badge over the headline, numbers nobody measured, every part fading in on scroll, text in the middle everywhere, "Empower, Seamless, Elevate".

## Feels native
- Touch fields 44 to 48 high. Feedback the moment the finger lands.
- System switches, pickers, menus and share sheet. Do not rebuild them.
- SF Symbols on iPhone, Material Symbols on Android (the Expo kit does this).
- Respect safe areas, text size up to 200%, dark mode, turning and folding.
- Numbers that change or stand in columns: figures of equal width. Write 1.4k, not 1,438.27, unless it is money.

## Motion
Ask in this order: How often is it seen? A hundred times a day: none. Does it explain something (where it came from, what changed, that it worked)? If not, delete it.

| What | How |
|---|---|
| Press | 100 to 150 ms, scale .97 on buttons, lighter background on rows |
| Something the finger moves | Spring that starts with the finger's speed, can be caught again |
| Something the app starts | Under 300 ms, fast start, soft end. Leaving is faster than coming |
| Rare happy moment | May be bigger, once |

Move only position, size by scale, and opacity. Nothing waits for an animation. Reduced motion turns movement into a fade: always test it.

## Score
Give 0 to 2 for each. Look at the pictures, not at the code. Under 8: fix the lowest first, build, look again.

| | 0 | 2 |
|---|---|---|
| Clear | Main action must be searched | Seen in two seconds |
| Own character | Fits any company | Only fits this one |
| Order | Everything equally loud | One thing leads, then the next |
| Care | Broken with long text, dark or empty | All states designed |
| True | Filler, invented proof | Real words, real pictures |
