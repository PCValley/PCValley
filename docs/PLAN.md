# PCValley — Plan

A top-down 2D farming/crafting sim in the spirit of Stardew Valley, where you run a
small PC shop: buy parts, build machines for customers, sell them, fish on the side,
and decorate your home. The look is Terraria-style pixel art, seen from above.

This document fills in everything that was not specified yet. Items marked **DECIDED**
were chosen by me; change them and the plan adapts.

## 1. Gaps and decisions

| Gap | Decision |
|---|---|
| Source code | None existed. Built from scratch in this repo. |
| VaLang | No spec or compiler was found on this machine. **DECIDED:** VaLang is a small, dynamically typed, C-like scripting language implemented inside the engine (section 4). If you have a real VaLang spec, only `engine/src/script/` needs replacing; the game scripts are the only consumers. |
| Engine language | C++17, CMake. No third-party libraries: window via X11 (Xlib), PNG screenshots written by hand. |
| Graphics assets | Terraria's art belongs to Re-Logic and can't be reused. **DECIDED:** all sprites are generated procedurally in code (`render/Art.cpp`) with a Terraria-like palette. Swap them later by dropping PNGs in `game/assets/` (loader to be added). |
| Platform | Linux/X11 first (runs under XWayland). A headless mode renders frames to PNG for testing without a display. |
| Resolution | Native 480×270, scaled 3× to a 1440×810 window. Tiles are 16×16. |
| Controls | WASD/arrows to move, E to interact, Space for fishing bar, Tab for the build menu, Esc to close menus, F5 to save. |
| Economy | Start with $1000. Parts are bought from a supplier crate. Customers arrive during shop hours with a budget and a minimum performance need. |
| Day length | 120 seconds per in-game day; shop open for the first 90 seconds. |
| Save | Single save file `save.txt` written by the engine via a VaLang host call. Saves on F5 and at the end of each day. |
| Music/sound | Out of scope for the MVP. Host API has a stub so scripts can call it later. |

## 2. Core loop

1. Open the shop in the morning. Customers arrive with a request ("gaming, $900, needs score 60").
2. Buy parts from the supplier crate in the shop.
3. Assemble a PC on the workbench (CPU, GPU, RAM, motherboard, PSU, case).
4. Hand a finished PC to a matching customer for the sale price.
5. Fish at the pond to earn extra cash when parts run low.
6. Spend profit on home furniture, which gives a small mood bonus.

## 3. Architecture

```
PCValley/
  CMakeLists.txt
  docs/PLAN.md, engine/docs/VALANG.md
  engine/src/
    main.cpp               entry point, argument parsing (--headless N out.png)
    core/Engine.*          fixed-timestep loop, owns subsystems, calls script hooks
    render/Canvas.*        RGBA framebuffer, rects, sprites, text, scaling
    render/Font.*          built-in 5x7 bitmap font
    render/Art.*           procedural sprite generation (by name)
    render/Png.*           PNG writer (zlib "stored" blocks, no deps)
    platform/Platform.h    window/input interface
    platform/X11.cpp       real window backend
    platform/Headless.cpp  offscreen backend for tests and screenshots
    script/VaLang.*        lexer, parser, interpreter
    script/Host.*          engine functions exposed to VaLang
  game/
    scripts/main.va        entry: init(), update(dt), draw()
    scripts/data.va        parts catalog, prices, fish table
    scripts/world.va       maps, tiles, player movement, camera
    scripts/shop.va        supplier, workbench, customers, selling
    scripts/fishing.va     fishing mini-game
    scripts/home.va        furniture placement
    scripts/ui.va          HUD, menus, dialog boxes
    scripts/save.va        save/load
```

Rule: the engine knows nothing about PCs or fishing. Anything about the game lives in
`game/scripts/` and is written in VaLang. The engine only exposes primitives
(draw, input, file I/O, randomness, time).

## 4. VaLang (summary; full reference in `engine/docs/VALANG.md`)

- Dynamic values: `nil`, `bool`, `number` (double), `string`, `array`, `map`, `function`.
- Statements: `let`, assignment (`= += -= *= /=`), `if/else`, `while`, `for x in a..b`,
  `for x in array`, `fn`, `return`, `break`, `continue`, `import "file.va"`.
- Comments: `//`.
- Modules: `import` runs another file's top-level code into the same global scope, once.
- Errors report `file:line`, and the engine shows them on screen instead of crashing.

## 5. Milestones

1. **Engine skeleton**: window, loop, framebuffer, input, PNG screenshots.
2. **VaLang**: lexer, parser, interpreter, host bindings, tests.
3. **Art + text**: procedural tiles, sprites, bitmap font.
4. **Playable MVP**: outdoor map, shop interior, customers, building, selling, fishing, save.
5. **Polish later**: real art, audio, more parts, seasons, NPC dialogue.
