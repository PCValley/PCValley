#!/usr/bin/env python3
"""Draws the villagers (villager_elsa, villager_oskar, villager_nina) and the cat toy (cat_toy) in
game/assets/sprites. The villagers are the customer sprites with new colours for hair, shirt and trousers, as the art
guide (docs/ART-GUIDE.md) asks of new people. Run it from the project root after changing a sprite here:

    python3 tools/valley-sprites.py

It needs Pillow (pip install pillow).
"""
import os
import sys

from PIL import Image

out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "game", "assets", "sprites")
_ = (0, 0, 0, 0)
O = (40, 36, 48, 255)

# The colours of the customer sprites that are swapped: shirt, hair and trousers.
BASE = {
    "customer_a": {"shirt": (90, 170, 110), "hair": (230, 200, 90), "legs": (60, 60, 60)},
    "customer_b": {"shirt": (160, 110, 200), "hair": (40, 30, 30), "legs": (90, 80, 70)},
}
VILLAGERS = {
    # Elsa fishes: red-brown hair, a blue jumper, dark trousers.
    "villager_elsa": ("customer_a", {"shirt": (70, 130, 190), "hair": (176, 84, 52), "legs": (50, 56, 90)}),
    # Oskar is retired: grey hair, a brown cardigan, brown trousers.
    "villager_oskar": ("customer_b", {"shirt": (150, 104, 64), "hair": (196, 196, 204), "legs": (84, 70, 56)}),
    # Nina is a kid gamer: dark hair, a pink hoodie, blue jeans.
    "villager_nina": ("customer_b", {"shirt": (226, 104, 150), "hair": (70, 40, 24), "legs": (62, 76, 136)}),
}

for name, (base, colours) in VILLAGERS.items():
    im = Image.open(os.path.join(out, base + '.png')).convert('RGBA')
    swap = {BASE[base][k]: colours[k] for k in colours}
    res = im.copy()
    for y in range(im.height):
        for x in range(im.width):
            p = im.getpixel((x, y))
            if p[3] and p[:3] in swap:
                res.putpixel((x, y), swap[p[:3]] + (255,))
    res.save(os.path.join(out, name + '.png'))

# The cat toy: a ball of red yarn with a loose end, lit from the top left, on the floor at the bottom of its tile.
RED = (206, 62, 62, 255)
LIGHT = (236, 110, 100, 255)
DARK = (150, 40, 48, 255)
im = Image.new('RGBA', (16, 16), _)
cx, cy, r = 7.5, 10.5, 4.6
for y in range(16):
    for x in range(16):
        d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
        if d <= r:
            c = RED
            if (x - cx) + (y - cy) < -2.5:
                c = LIGHT
            elif (x - cx) + (y - cy) > 2.5:
                c = DARK
            # The wound strands: diagonal lines across the ball.
            if (x + y) % 4 == 0 and d <= r - 1:
                c = DARK
            im.putpixel((x, y), c)
# The loose end, trailing off to the right along the floor.
for x, y in ((12, 13), (13, 14), (14, 14)):
    im.putpixel((x, y), RED)
res = im.copy()
for y in range(16):
    for x in range(16):
        if im.getpixel((x, y))[3] == 0 and any(
                0 <= x + dx < 16 and 0 <= y + dy < 16 and im.getpixel((x + dx, y + dy))[3]
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            res.putpixel((x, y), O)
res.save(os.path.join(out, 'cat_toy.png'))
