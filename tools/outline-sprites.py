#!/usr/bin/env python3
"""Gives the furniture sprites in game/assets/sprites the outline every standing thing in the game has (see
docs/ART-GUIDE.md), and draws the joined versions of the pieces that stand side by side. Run it from the project root
after repainting one of these sprites:

    python3 tools/outline-sprites.py

It needs Pillow (pip install pillow). Running it again changes nothing, so it is safe to run after any change.

- A sprite with empty space all round it (the cat bed, the candle) gets the outline drawn around it.
- A sprite that fills its tile (the counter, the table, the bed...) gets the outline on its own edge pixels.
- Counters, tables, shelves and supplier crates often stand in a row or a column, and then join into one piece:
  <name>_<n> keeps the outline only on the sides where the same piece doesn't stand next to it. n is which sides
  have one: 1 above, 2 to the right, 4 below, 8 to the left (as the carpets, tools/carpet-sprites.py).
"""
import os
import sys

from PIL import Image

out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "game", "assets", "sprites")
O = (40, 36, 48, 255)

OUTLINED = ["bed", "candle", "catbed", "counter", "crate", "fish_stall", "shelf", "sofa", "supplier", "table",
            "workbench"]
JOINED = ["counter", "shelf", "supplier", "table"]


def solid(im, x, y):
    return 0 <= x < im.width and 0 <= y < im.height and im.getpixel((x, y))[3] > 0


def sides(x, y):
    return ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))


def outline(im):
    w, h = im.size
    fills = any(solid(im, x, y) for x in range(w) for y in (0, h - 1)) or \
        any(solid(im, x, y) for y in range(h) for x in (0, w - 1))
    res = im.copy()
    if fills:
        # The pixels on the edge of the shape, including the tile's own edge, become the outline.
        for y in range(h):
            for x in range(w):
                if solid(im, x, y) and any(not solid(im, *p) for p in sides(x, y)):
                    res.putpixel((x, y), O)
        return res
    # Space all round: the outline goes around the shape, unless it has one already.
    edge = [(x, y) for y in range(h) for x in range(w) if solid(im, x, y) and any(not solid(im, *p) for p in sides(x, y))]
    if all(im.getpixel(p) == O for p in edge):
        return res
    for y in range(h):
        for x in range(w):
            if not solid(im, x, y) and any(solid(im, *p) for p in sides(x, y)):
                res.putpixel((x, y), O)
    return res


def joined(im, mask):
    """The piece with its outline taken off the sides that join another: the row or column next to the edge is
    copied over it, so the piece's pattern runs on."""
    res = im.copy()
    w, h = im.size
    if mask & 8:
        for y in range(h):
            res.putpixel((0, y), res.getpixel((1, y)))
    if mask & 2:
        for y in range(h):
            res.putpixel((w - 1, y), res.getpixel((w - 2, y)))
    if mask & 1:
        for x in range(w):
            res.putpixel((x, 0), res.getpixel((x, 1)))
    if mask & 4:
        for x in range(w):
            res.putpixel((x, h - 1), res.getpixel((x, h - 2)))
    return res


for name in OUTLINED:
    path = os.path.join(out, name + '.png')
    im = outline(Image.open(path).convert('RGBA'))
    im.save(path)
    if name in JOINED:
        for mask in range(1, 16):
            joined(im, mask).save(os.path.join(out, '%s_%d.png' % (name, mask)))
