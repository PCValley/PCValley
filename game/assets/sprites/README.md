# Sprites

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
