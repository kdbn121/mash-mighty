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

## Light
One big white soft box above, thin tilted strips of white and cyan, a few blue and aqua patches, everything else nearly black. Glass only looks like glass when it has something bright and something dark to reflect.

## Motion
Slow and calm: pieces drift about 2 percent of the picture and come back, one loop is 5 seconds. Fast only at the click: ribs of glass run over the picture for about one second, the border flies out and gathers again.

## New 3D scenes
`scripts/glass3d.py MODE OUT --only 0 --size 640x360` renders one test picture in a few seconds. Look at it before a full render. Keep each piece's movement small: 32 pictures are rendered and the in-between ones are calculated.

## Fonts
Archivo (SIL Open Font License), Space Mono (SIL OFL), Baloo Da 2 for Bangla (SIL OFL).
