# PC Valley art guide

How to draw sprites that look like they belong in PC Valley. Read this before you make a new sprite or repaint an
old one. If something here and an existing sprite disagree, follow this guide; the [known exceptions](#known-exceptions)
at the end list the sprites that don't follow it yet.

## Where sprites live

- Every sprite is a PNG in [`game/assets/sprites/`](../game/assets/sprites/). The file name is the sprite's name: the
  game draws `plant.png` wherever the code asks for `"plant"`.
- Save as **RGBA PNG** with real transparency. No JPG, no GIF, no indexed colour with a fake background colour.
- To try a sprite, save it over the old file and restart the game. A new sprite also needs a line of code that draws
  it; ask in your pull request if you need one.
- Some sprites are drawn by Python scripts in [`tools/`](../tools/). Don't edit those PNGs by hand, because the
  script will overwrite your change the next time it runs. Change the script instead, or ask for the script to be
  changed:
  - `christmas-sprites.py`: the Santa hats, the snow layer (`snow_*`) and the snowball marks. (The Christmas tree,
    `xmas_tree` and `xmas_tree_lit`, is an ordinary PNG.)
  - `winter-sprites.py`: the bare tree, snow on the trees and bushes, the stone road, the ice and the snowy hole.
  - `carpet-sprites.py`: the joined carpets (`carpet_0` to `carpet_15`), made from `carpet.png`. Repaint
    `carpet.png`, then run the script.
  - `outline-sprites.py`: puts the outline on the furniture (the bed, cat bed, candle, counter, crate, fish stall,
    shelf, sofa, supplier crate, table and workbench), and draws the joined counters,
    tables, shelves and supplier crates (`counter_1` to `counter_15` and so on). You can repaint those sprites by hand,
    without the outline if you like, and then run the script: it adds the outline and redraws the joined versions.
    Running it again changes nothing.
  - `valley-sprites.py`: the villagers (`villager_elsa`, `villager_oskar`, `villager_nina`), recoloured from the
    customer sprites, and the cat toy.
  - `make-icons.py`: the app icons (`icon.png` and the files in `packaging/`).

## Size and grid

The world is a grid of **16×16 pixel tiles**. The game scales everything up by a whole number (2×, 3×, 4×…) with
no smoothing, so one pixel you draw is always one crisp square on screen.

| What | Size |
|---|---|
| Floor and wall tiles | 16×16, and they must tile seamlessly with themselves |
| Characters (John, customers, the shopkeeper) | 16×16 |
| Mars, the cat | 16×12 (16×9 asleep, 16×16 when he's round) |
| Small furniture and props | 16×16 |
| Wide furniture (sofa, rug, workbench) | 32×16 |
| Bed | 16×32 |
| Trees | 32×32, with the trunk in the middle of the bottom edge |
| Part icons in menus | 12×12 |
| Achievement icons | 8×8 |
| Controller button glyphs | 9×9 |
| Flags | 24×16 |

Rules for every sprite:

- **No anti-aliasing and no blur.** Every pixel is either fully opaque or fully transparent. The only exceptions are
  soft shadows (`player_shadow`) and water ripples, which use partial transparency on purpose.
- **No sub-pixel detail.** If a detail can't be drawn with whole pixels at 1×, leave it out.
- Things that stand on the ground touch the **bottom edge** of their canvas, so they stand on the tile instead of
  floating above it.

## View and light

- The camera looks **down at the world from the front and above**. You see the top of a table and a little of its
  front, the front of a house and a bit of its roof, and people from the front.
- **Light comes from the top left.** Highlights go on the top and left edges, and shading on the bottom and right.
  The leafy tree, the bare tree, the bush and the rock all do this.
- Shading is **1 to 2 steps**: one lighter and one darker version of the base colour. No gradients.

## Outlines

Things that **stand in the world** have a **1-pixel outline** in the shared outline colour **`#282430`**
(a dark blue-grey, RGB 40, 36, 48). That covers characters, trees, bushes, rocks, plants, the Christmas tree, the Santa
hats and anything else you could walk up to and bump into.

- The outline goes all the way round, including the bottom.
- Don't use pure black. Always `#282430`, so every outline in the game matches.
- Lines *inside* the shape (a sleeve, a drawer, a fold) use a darker shade of the colour around them, not the outline
  colour.

Things that are **part of the ground** have **no outline**: grass, sand, the road, floors, carpets, rugs, water,
ice, snow on the ground, and marks on it (snowball dents, footprints).

A piece that fills its whole tile (a counter, a table, the bed) has its outline on its own edge pixels, since there's
no room around it. Doors are part of their building and have no outline. The door sprite is only the door and its thin frame, with transparency around it: the game draws the wall beside the door behind it, so one door fits every wall. Pieces that stand side by side, such as a row of
counters, join into one piece with the outline only round the outside; the game picks the joined version.

**Buildings and walls are not outlined**, and they don't all have to look alike: the shop, the house and the repair
shop each have their own walls on purpose.

## Colour

- Use **few colours per sprite**: about 3 to 6 for a prop or character, not counting the outline.
- Colours are **bright and slightly warm**, never neon and never grey-muddy. Take colours from the sprites already in
  the game before you invent new ones.
- **Ground textures** (grass, sand, road, wood floor) are one base colour with tiny random changes in brightness, a
  few points up or down per pixel, plus a few darker or lighter specks. Make sure the edges join when the tile
  repeats.

Colours used in the game, to start from:

| Use | Colours |
|---|---|
| Outline | `#282430` |
| Leaves (light, mid, dark) | `#489642`, `#388238`, `#286e32` |
| Grass | around `#5ca444` |
| Wood (light, mid, dark) | `#bc8c60`, `#a07044`, `#805024` |
| Tree bark | `#684628`, lit side `#845c38` |
| Skin, hair | `#f0c496`; `#462818` |
| John's shirt and trousers | `#e65a3c`; `#323c6e` |
| Stone (rock) | `#96969e`, light `#b4b4bc` |
| Sand, road | around `#e3d197`; around `#ceba8e` |
| Water | `#3878c8`, light `#60a0f0` |
| Roof | around `#b64c3e` |
| Snow, its shadow | `#f2f6fc`; `#ccd6ea` |
| Ice | around `#b8d4ec` |

## Characters

- 16×16, facing the viewer. The game uses one sprite for every walking direction and bounces it up and down by up to
  3 pixels while walking, so don't draw walking frames for people.
- The head is about the top half, with 1-pixel dark eyes and no mouth. The body and legs are the lower half, and the
  feet touch the bottom row.
- Don't draw a shadow into the sprite. The game draws `player_shadow` under people.
- New customers should reuse the shapes of `customer_a.png` and change only the colours of hair, skin, shirt and
  trousers, so the crowd looks like one family of sprites.

## Animation and variants

- Every frame of an animation has the same canvas size and the same anchor (the bottom middle), so it doesn't jump.
- Name frames and variants with a suffix: `mars_walk1`, `mars_walk2`; `xmas_tree`, `xmas_tree_lit`; `snow_hill_1` to
  `snow_hill_3` for growing stages.
- Seasonal versions of a sprite keep its exact shape and size and change only what the season changes, so the
  game can swap them. The bare winter tree, for example, is the leafy tree's canvas and trunk with the leaves taken off.

## Text and the user interface

- Don't put words into sprites. The game draws all text itself in its own pixel font, in 20 languages.
- Text in the world sits on a dark plate (`#141824`, mostly opaque) or has a 1-pixel dark shadow, so it stays
  readable over snow, trees or water.

## Checklist before you send a sprite

1. The size matches the table above, and standing things touch the bottom edge.
2. Every pixel is fully opaque or fully transparent (unless it's a shadow or ripple).
3. It's lit from the top left, with one highlight and one shade.
4. A standing thing has the `#282430` outline all round; a ground thing has none.
5. It uses about 3 to 6 colours, taken from the table or from existing sprites where possible.
6. A tile repeats without visible seams.
7. You've looked at it in the game, next to the sprites around it, at the game's normal size.

## Known exceptions

These sprites differ from the guide on purpose. Keep them as they are:

- **Mars's outline** is warm brown (`#281e19`) instead of `#282430`.
- **Dark machines** (the PC tower, the server rack and the CPU, GPU and RAM icons) use near-black greys as their body
  colour instead of an outline.
- **Flags** use the real flag colours, and **`engine_cat`** (the CatEngine logo) and the app icon follow their own
  designs.
