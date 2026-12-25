#!/usr/bin/env python3
"""Draws the joined carpet tiles in game/assets/sprites, carpet_0 to carpet_15, from carpet.png. Carpets laid next to
each other join into one: a tile keeps its gold border only on the sides where no other carpet lies. The number is
which sides have a carpet next to them: 1 above, 2 to the right, 4 below, 8 to the left. Run it from the project root
after changing carpet.png:

    python3 tools/carpet-sprites.py

It needs Pillow (pip install pillow).
"""
import os
import sys

from PIL import Image

out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "game", "assets", "sprites")
base = Image.open(os.path.join(out, 'carpet.png')).convert('RGBA')
GOLD = base.getpixel((0, 0))
size = base.size[0]
last = size - 1

for mask in range(16):
    up, right, down, left = (mask & 1) != 0, (mask & 2) != 0, (mask & 4) != 0, (mask & 8) != 0
    im = base.copy()
    for y in range(size):
        for x in range(size):
            edge = x in (0, last) or y in (0, last)
            if not edge:
                continue
            border = (x == 0 and not left) or (x == last and not right) or (y == 0 and not up) or (y == last and not down)
            if border:
                im.putpixel((x, y), GOLD)
            else:
                # Where the border is gone, the weave goes on. Its stripes run diagonally (x + y stays the same
                # along one), so the pixel comes from inside the carpet along the same stripe, or the nearest one
                # for the two corners whose stripe has no inside.
                k = min(max(x + y, 2), 2 * (last - 1))
                sx = min(max(x, 1, k - (last - 1)), last - 1, k - 1)
                sy = k - sx
                im.putpixel((x, y), base.getpixel((sx, sy)))
    im.save(os.path.join(out, 'carpet_%d.png' % mask))
