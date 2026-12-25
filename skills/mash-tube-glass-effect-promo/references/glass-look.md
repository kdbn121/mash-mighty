# The glass look

Use this when you make a page, a slide, a picture prompt or a new 3D scene that must match the film.

## Colours
| Use | Colour |
|---|---|
| Ground | navy black `#020818` |
| Main light | electric blue `#0a5cff` |
| Edge light | cyan `#35c8ff` |
| Accent | aqua `#17ffc4` |
| Highlight and text | ice `#e8f7ff` |

## The five looks
- **Broken structure:** many thin flat pieces, 3 to 5 corners, mostly turned 42 degrees or square to that, long square beams between them, dark mirror pieces next to clear ones. Bright thin edges, steel blue sky behind.
- **Ribbed light:** upright ribs, each one shows a shifted slice of a soft glowing wave. Bright on the left of a rib, dark on its right.
- **Thick blocks:** rounded slabs in a row, each turned a little more, with a glass ring set in them.
- **Rings:** round plates one on another, dark blue below, aqua on top.
- **Frosted pane:** `backdrop-filter: blur(16px) saturate(1.5)`, a white line on the top and left edge, a cyan line on the bottom and right edge, big soft shadow.

- **Metal wall:** dark steel punched with small round holes in a honeycomb, pale light from above, deep violet navy at the edges. Glass signs hang on ribbed steel cables: grey see-through glass, the upper part lighter with a slanted cut, four screws, a number plate with a cut corner, a very soft, dim wash of red under it, with no bright centre, faint on the side edges too, thin capital letters with a line below.

## Light
One big white soft box above, thin tilted strips of white and cyan, a few blue and aqua patches, everything else nearly black. Glass only looks like glass when it has something bright and something dark to reflect.

## Motion
Slow and calm: pieces drift about 2 percent of the picture and come back, one loop is 5 seconds. Fast only at the click: ribs of glass run over the picture for about one second, the border flies out and gathers again.

## New 3D scenes
`scripts/glass3d.py MODE OUT --only 0 --size 640x360` renders one test picture in a few seconds. Look at it before a full render. Keep each piece's movement small: 32 pictures are rendered and the in-between ones are calculated.

## Letters
`player/letters.js` turns any word into a height map and bends the scene behind it. What makes letters look like glass: a thin bright rim, a bevel that mirrors long lamps, the scene behind shown shifted inside the letter, thick coloured sides that swing a little, a soft dark shadow, straight cuts of light. No waves, no drips, no glow around the letters.
Colours have three steps, shadow, middle and light: fire `#3d0400 #f5260a #ff9d1f`, red `#35000a #e60f22 #ff5a3c`, orange `#401200 #ff6a00 #ffc04a`, gold `#3a1e00 #f0a010 #ffe27a`.

## Fonts
All under the SIL Open Font License: Archivo (wide), Lobster (script), Audiowide (tech), Unbounded (round), Space Mono (commands), Baloo Da 2 (Bangla).
