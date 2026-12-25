#!/usr/bin/env python3
"""Draws the winter sprites in game/assets/sprites: the valley's tree without its leaves (tree_bare), the snow lying on
its branches as it piles up (tree_snow_1 to tree_snow_3), and the snow on a bush (bush_snow_1 to bush_snow_3). The snow
sprites are drawn over the tree or bush. It also draws the ground that changes in winter: the stones laid on the road
(path_stone), the frozen pond (ice) with the one hole cut in it to fish through (ice_hole), and the dug-up square
under snow (dirt_dug_snow, from dirt_dug.png). Run it from the project root after changing a sprite here:

    python3 tools/winter-sprites.py

It needs Pillow (pip install pillow). The bush and the dug-up square are read from their sprites, so the snow follows
their shapes.
"""
import os
import sys

from PIL import Image

out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "game", "assets", "sprites")
_ = (0, 0, 0, 0)
O = (40, 36, 48, 255)        # the outline every sprite in the game uses
BARK = (104, 70, 40, 255)    # the summer tree's trunk
LIGHT = (132, 92, 56, 255)   # the lit side of the bark
SNOW = (242, 246, 252, 255)
SHADE = (204, 214, 234, 255)


def line(px, a, b, width):
    """Marks the pixels of a line from a to b, `width` pixels wide, in the set `px`."""
    (x0, y0), (x1, y1) = a, b
    n = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(n + 1):
        x = round(x0 + (x1 - x0) * i / n)
        y = round(y0 + (y1 - y0) * i / n)
        for w in range(width):
            px.add((x + w, y))


# The bare tree, 32 by 32 like tree.png, drawn on the same spot: a trunk splitting into two big boughs and a middle
# one, each forking into twigs.
wood = set()
for y in range(22, 32):
    for x in range(14, 18):
        wood.add((x, y))
for y in range(14, 22):
    for x in range(15, 17):
        wood.add((x, y))
for a, b, w in [
    ((15, 21), (9, 12), 2), ((9, 12), (5, 6), 1), ((9, 12), (11, 5), 1), ((7, 9), (3, 8), 1),
    ((16, 19), (22, 10), 2), ((22, 10), (26, 5), 1), ((22, 10), (20, 3), 1), ((24, 8), (28, 8), 1),
    ((15, 14), (15, 2), 1), ((15, 8), (12, 3), 1), ((16, 7), (18, 2), 1),
    ((14, 24), (10, 21), 1), ((17, 23), (21, 20), 1), ((11, 15), (5, 14), 1), ((20, 14), (26, 13), 1),
]:
    line(wood, a, b, w)
wood = {(x, y) for x, y in wood if 0 <= x < 32 and 0 <= y < 32}


def outlined(cells, colour_of):
    """An image of `cells` coloured by colour_of, with the outline around them."""
    im = Image.new('RGBA', (32, 32), _)
    for x, y in cells:
        im.putpixel((x, y), colour_of(x, y))
    for x, y in cells:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            p = (x + dx, y + dy)
            if 0 <= p[0] < 32 and 0 <= p[1] < 32 and p not in cells and im.getpixel(p)[3] == 0:
                im.putpixel(p, O)
    return im


# Light falls from the left, as on the summer tree: the left pixel of a bough is lighter.
outlined(wood, lambda x, y: LIGHT if (x - 1, y) not in wood and (x + 1, y) in wood else BARK).save(out + '/tree_bare.png')


def thin(x, y, stage):
    """Whether snow has reached the branch at (x, y) yet. It comes to a few places first, then to more."""
    share = [0, 0.35, 0.7, 1.01][stage]
    return ((x * 37 + y * 23 + x * y * 11) % 100) / 100 < share


def tree_snow(stage):
    """Snow lying on top of the branches: one pixel on each branch facing up, then two on the thick boughs."""
    snow = set()
    for x, y in wood:
        if (x, y - 1) in wood or y < 1 or not thin(x, y, stage):
            continue
        snow.add((x, y - 1))
        thick = (x, y + 1) in wood and (x + 1, y) in wood
        if stage == 3 and thick and y >= 2:
            snow.add((x, y - 2))
    # Snow lies on the bark, never in the air beside the trunk's top, so cells over bark only.
    snow = {p for p in snow if p not in wood}
    # The outline goes over the snow only: at its sides it would look like soot on the branches.
    im = Image.new('RGBA', (32, 32), _)
    for x, y in snow:
        im.putpixel((x, y), SHADE if (x, y + 1) not in wood and (x, y + 1) not in snow else SNOW)
        if y > 0 and (x, y - 1) not in snow and (x, y - 1) not in wood:
            im.putpixel((x, y - 1), O)
    return im


for stage in (1, 2, 3):
    tree_snow(stage).save(out + '/tree_snow_%d.png' % stage)

# Snow on the bush: its top fills with white under its outline, one row deep in patches at first, then a full cap
# two and three rows deep. The bush stays green below it.
bush = Image.open(os.path.join(out, 'bush.png')).convert('RGBA')
bw, bh = bush.size
for stage in (1, 2, 3):
    im = Image.new('RGBA', (bw, bh), _)
    for x in range(bw):
        top = None
        for y in range(bh):
            p = bush.getpixel((x, y))
            if p[3] and p[:3] != O[:3]:
                top = y
                break
        if top is None or (stage == 1 and not thin(x, top, 1)):
            continue
        deep = stage
        for y in range(top, min(top + deep, bh)):
            p = bush.getpixel((x, y))
            if p[3] == 0 or p[:3] == O[:3]:
                break
            im.putpixel((x, y), SHADE if y == top + deep - 1 and stage > 1 else SNOW)
    im.save(out + '/bush_snow_%d.png' % stage)


def noise(x, y, seed):
    """A fixed number from 0 to 1 for pixel (x, y), so the sprites come out the same every time."""
    return ((x * 73 + y * 151 + seed * 37 + x * y * 19) % 101) / 101


def shade(c, d):
    return tuple(max(0, min(255, v + d)) for v in c[:3]) + (255,)


# The road in winter: rounded grey stones in staggered rows, four pixels high, with dark mortar between them. Each
# row's joints are at the same places on both sides of the tile, so the stones run on from tile to tile.
MORTAR = (92, 88, 98, 255)
STONE = (152, 150, 158, 255)
joints = [[0, 5, 11], [3, 8, 13], [1, 6, 12], [4, 9, 14]]
im = Image.new('RGBA', (16, 16), _)
for y in range(16):
    band, row = y // 4, y % 4
    for x in range(16):
        cuts = joints[band]
        if row == 0 or x in cuts:
            im.putpixel((x, y), MORTAR)
            continue
        # Which stone this is, for a slightly different grey each, lit at its top left and shaded at its bottom right.
        start = max([c for c in cuts if c <= x] or [cuts[-1] - 16])
        stone = shade(STONE, int((noise(start, band, 1) - 0.5) * 20))
        end = min([c for c in cuts if c > x] or [cuts[0] + 16])
        if row == 1 or x == start + 1:
            stone = shade(stone, 16)
        elif row == 3 or x == end - 1:
            stone = shade(stone, -18)
        im.putpixel((x, y), stone)
im.save(out + '/path_stone.png')

# The frozen pond: pale blue ice, a little uneven, with a light streak running across it diagonally (it carries on
# into the next tile) and a thin crack.
ICE = (184, 212, 236, 255)


def ice_img():
    im = Image.new('RGBA', (16, 16), _)
    for y in range(16):
        for x in range(16):
            c = shade(ICE, int((noise(x, y, 2) - 0.5) * 8))
            if (x + y) % 16 in (5, 6):
                c = shade(c, 22)
            if (x - y) % 16 == 9 and 2 <= y <= 7:
                c = (150, 182, 214, 255)
            im.putpixel((x, y), c)
    return im


ice_img().save(out + '/ice.png')

# The hole in the ice: dark water in an oval, edged with broken white ice.
im = ice_img()
for y in range(16):
    for x in range(16):
        d = ((x - 7.5) / 5.2) ** 2 + ((y - 8) / 4.2) ** 2
        if d <= 1:
            deep = (34, 80, 140, 255) if y > 8 else (52, 104, 168, 255)
            im.putpixel((x, y), deep)
        elif d <= 1.45:
            im.putpixel((x, y), (236, 244, 252, 255) if y <= 9 else (206, 222, 240, 255))
for x, y in ((5, 6), (6, 6), (9, 7)):
    im.putpixel((x, y), (96, 150, 210, 255))
im.save(out + '/ice_hole.png')

# The dug-up square under snow: the grass around the hole is white, the hole itself the same.
dug = Image.open(os.path.join(out, 'dirt_dug.png')).convert('RGBA')
im = dug.copy()
for y in range(16):
    for x in range(16):
        r, g, b, a = dug.getpixel((x, y))
        if g > r + 40:
            v = g - 160
            im.putpixel((x, y), shade(SNOW, v * 2 - 6))
im.save(out + '/dirt_dug_snow.png')
