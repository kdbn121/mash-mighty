---
name: mash-tube-glass-effect-promo
description: "Make a glass effect promo or demo film for a repo, app, website, product or channel: real 3D broken blue glass, solid 3D glass text in 9 styles and any colour (red, orange, gold, silver, chrome, rainbow), glass signs hanging on a dark metal wall, still pictures in the same look, a moving mouse with clicks, the real screen inside and your own music. Use for /mash-tube-glass-effect-promo, 'glass effect video', 'glass text effect', 'glass letters', '3D text effect', 'glassmorphism animation', 'demo video with mouse and click effect', 'animated README', 'YouTube intro in glass style', 'glass banner', 'glass cards infographic'. Makes an MP4, moving pictures, still boards and a link card. Bangla, English and other scripts. Not for karaoke or subtitles (mash-tube-video-skill)."
---

# MASH Tube Glass Effect Promo

Give it a name, a few short lines and a screen. It makes a 1600x900 film with your music and 3D glass text. By MASHWOOD CREATIONS. MIT. Works in Claude and MiniMax, on Windows, Mac and Linux. No paid service, no stock pictures: all glass was made in 3D for this skill.

`S` below is this folder's `scripts/`. `P` is the project folder.

## Before the first film
`python S/glassfilm.py doctor`, then install only what it marks MISSING (`pip install -r requirements.txt`, ffmpeg, `python -m playwright install chromium`). Blender is not needed. Only `world` (new glass scenes) uses it: 430 MB, so ask before installing it.

## Ask once, only if you cannot find out yourself
1. What is it for, and what is its name on the last picture?
2. Which real screen may be shown? A web address, a video or a picture.
3. Which credit line? Never use one user's name, logo or credit in another user's film.

Read the repo or page first and answer these from it when you can.

## The run
1. **Plan the words.** Read the product, choose 4 to 6 scenes, one idea each. At most 5 words a line, 3 lines. Only facts you checked: count things, do not guess.
2. **Start.** `python S/glassfilm.py new P --title "LINE 1|LINE 2"`, then edit `P/film.json` (table below).
3. **Real screen.** Write `steps.json`, then `python S/glassfilm.py screen P --url http://localhost:3000 --steps steps.json`. It films the page while a mouse works it. A ready video or picture works too: put its file name in `"screen"`. Hide private data first: real names, phone numbers, keys, bank details.
4. **Choose the letters.** Open `references/letter-styles.jpg`, pick a style and a colour for each big line (tables below). Usual mix: first line blue glass, second line in a warm colour. Every script works: Bangla, Hindi, Arabic, English.
5. **Look first.** `python S/glassfilm.py check P` makes `P/check.jpg`, one picture per scene. Open it and look: is everything readable, is anything cut off or covered, is the spelling right? For the moments between scenes: `check P --at 4.6,9.0`.
6. **Film.** `python S/glassfilm.py film P [--music song.mp3]`. A 24 second film takes 2 to 5 minutes on 2 cores. **Music:** use a track the user made or may use. Without `--music` the film is silent. The ringing and shattering glass sound is off: the owner of this skill found it annoying. Read the red check at the end.
7. **Copies.** `python S/glassfilm.py export P` makes `film-small.mp4` (under 4 MB, for README players and chat), `scene-N.webp` moving pictures and `link-card.jpg` (1280x640).
8. **Show the user the film before you publish it anywhere.** Then hand over the files.

## film.json
| Key | Meaning |
|---|---|
| `title` | The name. `\|` starts a new line. Two short lines look best |
| `colors` | Two colours of the ribbed light. Good pairs: `#0a5cff #05ffbd` (electric blue, aqua), `#00b7ff #7dff5c` (sky, lime), `#0fd3c4 #2f6bff` (teal, blue) |
| `cool` | `true` keeps the glass scenes blue. Letters keep their own colour. Leave it on |
| `sound` | `true` adds ringing and shattering glass. Off when you leave it out. Only when the user asks for it |
| `scenes` | The list. Each one ends with a mouse click that shatters into the next |

| Scene key | Meaning |
|---|---|
| `seconds` | 3.5 to 7 is good |
| `world` | `structure` broken glass (use it first, it is the signature look), `metal` dark punched steel wall (for `cards` and the last name), `ribs` ribbed light, `shield`, `blocks`, `rings` |
| `big` | Big glass letters, 1 to 3 lines (`\n`). Best on `structure`, which goes soft and dark behind them |
| `style` | Letter style, or a list with one for each line |
| `color` | Letter colour, or a list with one for each line. `null` keeps the blue glass |
| `font` | `wide`, `script`, `tech` or `round`. Each style brings its own, so leave it out first |
| `cards` | 2 to 4 numbered glass signs on steel cables, on `metal`: `[["Install", "One line."], ["Ask", "In your own words."]]`. For steps and comparisons |
| `cardColor` | The soft, dim light on the signs. Red when you leave it out. One colour or a list |
| `text` | Caption on a glass pane, bottom left. `*word*` colours a key word. `small: true` for a credit line |
| `accent` | Colour of the `*key word*` |
| `pane` | Look of the caption: `frost`, `frame` (cut corners and grid), `ribbed` |
| `word` | Big word on a pane in the middle. `mono: true` for commands |
| `screen` | Folder from the `screen` command, or a video or picture. `from`: start second |
| `border` | Broken glass around the edges. Already on for `ribs`, `blocks`, `rings` |
| `hue` | Turns the glass colour: `-0.35` greener, `0.35` more violet |
| `light` | `0.7` darker, `1.2` brighter |
| `click` | Where the mouse clicks at the end, `[x, y]` in 1600x900 |

## Letter styles
| `style` | Looks like | Good for |
|---|---|---|
| `crystal` | Thick ice blocks with light streaks | Names, first line. The safe choice |
| `steel` | Silver glass with straight light cuts | Names, serious titles. With `fire` or `orange`: hot metal |
| `chisel` | Cut like a gem, sharp ridges | Names, Bangla titles |
| `gloss` | Round candy glass in handwriting | One warm word under a `steel` or `crystal` line |
| `frost` | Milky glass sign with a slanted light cut | Short, calm words |
| `edge` | Navy glass with a silver rim | Serious products |
| `vision` | Chrome with a horizon | Film titles |
| `shatter` | Broken stained glass. With `prism`: rainbow | Bold openings |
| `ribbed` | Behind ribbed glass. No colour: black letters on bright ribs. With a colour: glowing ribs in the letters | Posters, one or two short words |

| `color` | |
|---|---|
| Warm | `fire` (red to orange), `red`, `orange`, `gold`, `sunset`, `pink` |
| Cool | `ice`, `blue`, `aqua`, `green`, `violet` |
| Special | `prism` (rainbow, only with `shatter`), or your own like `"#ff6a00"` |

Example: `{"seconds": 4.6, "world": "structure", "big": "MASH\nMIGHTY", "style": ["crystal", "crystal"], "color": [null, "fire"]}`

**Order that works:** `structure` + `big` (what it is), `metal` + `cards` (how it works), `ribs` + `screen` two to four times (proof), `shield` (why trust it), `metal` + `big` (name and credit).

## Still pictures for a page
Tables, lists, numbers and steps in a README or on a website: `python S/glassfilm.py board board.json picture.jpg` draws glass signs on the metal wall, 2560 pixels wide.

```json
{"title": "How it works", "sub": "Three steps.", "flow": true, "foot": "One line at the bottom.",
 "signs": [{"title": "Install", "lines": ["One line in the terminal."]},
           {"title": "Ask", "lines": ["In your own words."], "color": "orange"},
           {"number": "78", "title": "Agents", "lines": ["reviewer", "planner"], "mono": true, "color": "aqua"}]}
```
`flow` puts arrows between the signs. `rows` (a list of sign lists) makes more than one row. `huge` is for a banner title. `*word*` in the title glows orange. At most 6 signs in a row. Use this look for every table style picture, never flat coloured boxes.

**steps.json:** `[{"wait": 0.5}, {"type": ["#search", "video"]}, {"click": "text=Open"}, {"scroll": 500}, {"press": "Enter"}, {"move": "#total"}]`

## House rules
- The glass is blue. Red, orange and gold belong to the letters, key words and the small lights on the signs, never to the background.
- **Never melting or liquid letters, never neon glow or glowing outlines around letters.** The owner of this skill rejected both. Letters are hard, clean, solid glass with a thin white edge and a dark shadow. Do not add such styles again, also not when a sample picture shows them.
- **The lights on the signs stay dim and soft: a faint wash of colour, never a bright dot or a strong lamp.**
- One warm line in a scene is enough. Two styles in a scene at most.
- No flat cartoon people, no emoji.
- Captions stay clear of the subject: the mouse, the shield and the screen must be visible.
- No stock pictures with watermarks and no copied film scenes or logos.
- People in pictures: never sindoor.
- No long dashes in captions.
- Never put a real phone number or private data in a film.

## With other MASH skills
**Songs never get glass.** Karaoke, lyric and music videos open and end in the Dol Dol style (`mash-tube-font-doldoldolini-style`): golden brush letters on the picture. Glass, crystal or neon letters break that look. Make the video with that skill or with `mash-tube-video-skill`. Voice: `voiceover-script`. Thumbnail: `thumbnail-design` on `link-card.jpg`.

## When something goes wrong
| You see | Do |
|---|---|
| `No browser` | `python -m playwright install chromium`, or set `CHROME` to the path of Chrome or Edge |
| `Only N of M pictures were made` | Not enough memory: `film P --workers 1` |
| `Nothing on the page matches` | Wrong selector. Try `text=Words on the button` |
| Screen text too small to read | `screen ... --size 960x540`, everything becomes bigger |
| Letters hard to read | Shorter line, or style `crystal`. `ribbed` and `shatter` need few letters |
| No terminal in this agent | Write `film.json` and `steps.json`, give the user the commands of steps 5 to 7 |

New glass for every film: `glassfilm.py world structure --seed 12` renders the scene again with other pieces (about 20 minutes on 2 cores). More in `references/glass-look.md`.
