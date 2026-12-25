---
name: mash-tube-glass-effect-promo
description: "Make a glass effect promo or demo film for a repo, app, website, product, channel or song: real 3D broken blue glass, ribbed light, frosted glass panes, a moving mouse with clicks, the real screen inside, thick glass letters and glass sound. Use for /mash-tube-glass-effect-promo, 'glass effect video', 'glass promo', 'glassmorphism animation', 'futuristic glass intro', 'demo video with mouse and click effect', 'animated README', 'YouTube intro in glass style'. Makes an MP4 plus moving pictures and a link card. Bangla and English. Not for karaoke or subtitles (mash-tube-video-skill)."
---

# MASH Tube Glass Effect Promo

Give it a name, a few short lines and a screen. It makes a 1600x900 film with sound. By MASHWOOD CREATIONS. MIT. Works in Claude and MiniMax, on Windows, Mac and Linux. No paid service, no stock pictures: all glass was made in 3D for this skill.

`S` below is this folder's `scripts/`. `P` is the project folder.

## Before the first film
`python S/glassfilm.py doctor`, then install only what it marks MISSING (`pip install -r requirements.txt`, ffmpeg, `python -m playwright install chromium`). Blender is optional and big (430 MB): tell the user the size and ask before installing it on their computer.

## Ask once, only if you cannot find out yourself
1. What is it for, and what is its name on the last picture?
2. Which real screen may be shown? A web address, a video or a picture.
3. Which credit line? Never use one user's name, logo or credit in another user's film.

Read the repo or page first and answer these from it when you can.

## The run
1. **Plan the words.** Read the product, choose 4 to 6 scenes, one idea each. At most 5 words a line, 3 lines. Only facts you checked: count things, do not guess.
2. **Start.** `python S/glassfilm.py new P --title "LINE 1|LINE 2"`, then edit `P/film.json` (table below).
3. **Real screen.** Write `steps.json`, then `python S/glassfilm.py screen P --url http://localhost:3000 --steps steps.json`. It films the page while a mouse works it. A ready video or picture works too: put its file name in `"screen"`. Hide private data first: real names, phone numbers, keys, bank details.
4. **3D letters.** `python S/glassfilm.py title P` (about 7 minutes on 2 cores, `--gpu` is much faster). Skip it when Blender is not there or the name is Bangla, Hindi or Arabic: the film then shows the name on a glass pane with correct letters.
5. **Look first.** `python S/glassfilm.py check P` makes `P/check.jpg`, one picture per scene. Open it and look: is everything readable, is anything cut off or covered, is the spelling right? For the moments between scenes: `check P --at 4.6,9.0`.
6. **Film.** `python S/glassfilm.py film P [--music song.mp3]`. A 24 second film takes 2 to 4 minutes on 2 cores. Use music only when the user made it or may use it. Read the red check at the end.
7. **Copies.** `python S/glassfilm.py export P` makes `film-small.mp4` (under 4 MB, for README players and chat), `scene-N.webp` moving pictures and `link-card.jpg` (1280x640).
8. **Show the user the film before you publish it anywhere.** Then hand over the files.

## film.json
| Key | Meaning |
|---|---|
| `title` | The name. `\|` starts a new line. Two short lines look best |
| `colors` | Two colours of the ribbed light. Good pairs: `#0a5cff #05ffbd` (electric blue, aqua), `#00b7ff #7dff5c` (sky, lime), `#0fd3c4 #2f6bff` (teal, blue) |
| `cool` | `true` keeps red out of every glass scene. Leave it on unless the user asks for warm colours |
| `sound` | `false` for a film without glass sound |
| `scenes` | The list. Each one ends with a mouse click that shatters into the next |

| Scene key | Meaning |
|---|---|
| `seconds` | 3.5 to 7 is good |
| `world` | `structure` broken glass (use it first, it is the signature look), `ribs` ribbed light, `shield`, `blocks`, `rings`, `title` the 3D name |
| `text` | Caption on a glass pane, bottom left. `small: true` for a credit line |
| `word` | Big word on a pane in the middle. `mono: true` for commands |
| `screen` | Folder from the `screen` command, or a video or picture. `from`: start second |
| `border` | Broken glass around the edges. Already on for `ribs`, `blocks`, `rings` |
| `hue` | Turns the glass colour: `-0.35` greener, `0.35` more violet |
| `light` | `0.7` darker, `1.2` brighter |
| `click` | Where the mouse clicks at the end, `[x, y]` in 1600x900 |

**Order that works:** `structure` (what it is), `ribs` + `word` (the one thing to remember), `ribs` + `screen` (proof), `shield`, `blocks` or `rings` (why trust it, steps, sound), `title` (name and credit).

**steps.json:** `[{"wait": 0.5}, {"type": ["#search", "video"]}, {"click": "text=Open"}, {"scroll": 500}, {"press": "Enter"}, {"move": "#total"}]`

## House rules
- Glass, light and depth do the work. No red or reddish colours, no flat cartoon people, no emoji.
- Captions stay clear of the subject: the mouse, the shield and the screen must be visible.
- No stock pictures with watermarks and no copied film scenes or logos.
- People in pictures: never sindoor.
- No long dashes in captions.
- Never put a real phone number or private data in a film.

## With other MASH skills
Karaoke, lyrics or a song: make the video with `mash-tube-video-skill` and use this skill for the intro. Voice: `voiceover-script`. Thumbnail: `thumbnail-design` on `link-card.jpg`.

## When something goes wrong
| You see | Do |
|---|---|
| `No browser` | `python -m playwright install chromium`, or set `CHROME` to the path of Chrome or Edge |
| `Only N of M pictures were made` | Not enough memory: `film P --workers 1` |
| `Nothing on the page matches` | Wrong selector. Try `text=Words on the button` |
| Screen text too small to read | `screen ... --size 960x540`, everything becomes bigger |
| `Blender` errors | The film still works without 3D letters. Say so and go on |
| No terminal in this agent | Write `film.json` and `steps.json`, give the user the commands of steps 5 to 7 |

New glass for every film: `glassfilm.py world structure --seed 12` renders the scene again with other pieces (about 20 minutes on 2 cores). More in `references/glass-look.md`.
