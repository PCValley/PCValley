# Sprites

To draw sprites in the game's style, see the art guide, [`docs/ART-GUIDE.md`](../../../docs/ART-GUIDE.md).

Every `.png` in this folder replaces the generated sprite with the same file name.
Repaint any file in an editor that keeps transparency (Aseprite, GIMP, Krita), save it
back under the same name, and restart the game. Sprites can be any size.

Re-export the built-in set at any time with:

    ./build/pcvalley --export-sprites game/assets/sprites

Player: `player.png`, one front-facing 16×16 sprite used for every direction. Walking
doesn't change the sprite; the game bounces it up and down by up to 3 pixels while you
move (see `world.va`).

`player_shadow.png`: a 16×8 soft shadow drawn under the feet. It's drawn before the player
and doesn't bounce. Use a semi-transparent dark color.

`icon.png`: the game's icon for the taskbar on Linux. `tools/make-icons.py` makes it, together with the Windows and macOS
icons, so change the picture there.

`mouse.png`: the mouse icon, a 14×14 screwdriver. Its top left pixel is the one that points. Delete the
file to get the system's normal pointer back.

Controller glyphs: `glyph_xbox_*.png` and `glyph_ps_*.png`, the 9×9 buttons the hints show when a gamepad is used,
one set for each layout (`a`, `b`, `x`, `y` by the button's place on the pad, plus `lb`, `rb`, `start`, `select` and
`dpad`). They start as the engine's own drawings, exported here so they can be repainted like the rest.
