#!/usr/bin/env python3
"""Draws the Christmas sprites in game/assets/sprites: the tree (xmas_tree, and xmas_tree_lit with its lights the other
way), the Santa hats (santa_hat for Mars, santa_hat_front for John), the tiles and hills of snow lying in the valley
(snow_*), and the marks snowballs leave (snowball_dent, snowball_splat). Run it from the project root
after changing a sprite here:

    python3 tools/christmas-sprites.py

It needs Pillow (pip install pillow).
"""
import os
import sys

from PIL import Image

out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "game", "assets", "sprites")
O=(40,36,48,255); G=(60,150,70,255); D=(40,110,55,255); B=(170,90,60,255); Y=(255,220,90,255)
R=(220,60,60,255); Bl=(90,150,240,255); W=(245,240,230,255); P=(240,160,60,255); _=(0,0,0,0)
tree = [
"........*.......",
".......***......",
"........o.......",
".......ogo......",
"......oggdo.....",
".....ogg1gdo....",
"......oggdo.....",
".....og2ggdo....",
"....oggggd3o....",
".....oggggdo....",
"....og4gggddo...",
"...oggggg5gddo..",
"...ooooooooooo..",
"......obbo......",
"......obbo......",
"......oooo......",
]
def tree_img(lit):
    cols = [R, Y, Bl, P, W] if lit == 0 else [Bl, W, R, Y, P]
    im = Image.new('RGBA', (16, 16), _)
    for y, row in enumerate(tree):
        for x, c in enumerate(row):
            col = {'.': _, '*': Y, 'o': O, 'g': G, 'd': D, 'b': B}.get(c)
            if c.isdigit(): col = cols[int(c) - 1]
            im.putpixel((x, y), col)
    return im
tree_img(0).save(out + '/xmas_tree.png')
tree_img(1).save(out + '/xmas_tree_lit.png')
# Mars's Santa hat, from the side as he faces right: its top flops back over his head and hangs down behind it, ending
# in a white pompom, on a white brim. season.va places it on each of his sprites (SANTA_HAT) and mirrors it when he
# faces left. Drawn in John's hat's colours, which are defined further down, so they're spelled out here.
cat_hat = [
    ".....OOO..",
    "....ORRRO.",
    "..OODRRRRO",
    ".OWODRRRRO",
    ".OWWOWWWWO",
    "..OOOWWGGO",
    "....OOOOO.",
]
im = Image.new('RGBA', (10, 7), _)
for y, row in enumerate(cat_hat):
    for x, c in enumerate(row):
        im.putpixel((x, y), {'.': _, 'O': O, 'R': R, 'D': (170, 40, 45, 255), 'W': W, 'G': (205, 200, 195, 255)}[c])
im.save(out + '/santa_hat.png')

# Snow lying on the ground, as a layer that joins up across tiles. Each sprite is one tile for a set of snowy
# neighbours (mask: 1 north, 2 east, 4 south, 8 west). Where a side has no snow next to it, the layer ends there in an
# uneven edge, and two such sides round the corner off. When the south side is open, the layer's side shows as a band
# of shadow, 1 to 3 pixels tall by how deep the snow is: snow_<mask>_<depth>. With snow to the south there is no side
# to see: snow_<mask>.
TOP = (246, 249, 255, 255); SHADE = (231, 237, 249, 255); EDGE = (214, 223, 240, 255)
SIDE = (176, 190, 216, 255); SIDE_DARK = (150, 165, 196, 255); SPARK = (255, 255, 255, 255)
def hv(x, y, s):
    return ((x * 374761393 + y * 668265263 + s * 2147483647) ^ 0x5bd1e995) * 1274126177 % 1000 / 1000
def wob(i, s):
    # How far an open edge sits in from the tile's side at position i, 0 to 2 pixels, changing gently along it.
    return int(round(1 + 0.8 * ((hv(i // 3, 0, s) - 0.5) * 2)))
# Soft hollows: a smoothed noise field that wraps at 16 pixels, so the surface joins up across tiles, cut at 12%.
def _field(x, y):
    return sum(hv((x + dx) % 16, (y + dy) % 16, 31) for dx in (-1, 0, 1) for dy in (-1, 0, 1))
_vals = sorted(_field(x, y) for x in range(16) for y in range(16))
_cut = _vals[int(0.12 * 256)]
def hollow(x, y):
    return _field(x, y) < _cut
def snow_tile(mask, depth):
    n, e, so, w = mask & 1, mask & 2, mask & 4, mask & 8
    lip = 0 if so else depth
    im = Image.new('RGBA', (16, 16), _)
    for y in range(16):
        for x in range(16):
            left = 0 if w else wob(y, 11)
            right = 15 if e else 15 - wob(y, 12)
            top = 0 if n else wob(x, 13)
            bottom = 15 if so else 15 - wob(x, 14)
            if x < left or x > right or y < top or y > bottom:
                continue
            # Round off a corner where two open sides meet.
            r = 3
            cx = cy = None
            if not n and not w and x < left + r and y < top + r: cx, cy = left + r, top + r
            if not n and not e and x > right - r and y < top + r: cx, cy = right - r, top + r
            if not so and not w and x < left + r and y > bottom - r: cx, cy = left + r, bottom - r
            if not so and not e and x > right - r and y > bottom - r: cx, cy = right - r, bottom - r
            if cx is not None and (x - cx) ** 2 + (y - cy) ** 2 > (r + 0.3) ** 2:
                continue
            if y > bottom - lip:
                col = SIDE_DARK if y == bottom else SIDE
            else:
                col = TOP
                edge_l = not w and x == left
                edge_r = not e and x == right
                edge_t = not n and y == top
                if edge_l or edge_r: col = EDGE
                if edge_t: col = SPARK
                elif col == TOP:
                    # Soft hollows in the surface, and now and then a glint.
                    if hollow(x, y): col = SHADE
                    elif hv(x, y, 22) < 0.025: col = SPARK
            im.putpixel((x, y), col)
    return im
import glob
for old in glob.glob(out + '/snow_*.png'):
    os.remove(old)
for mask in range(16):
    if mask & 4:
        snow_tile(mask, 0).save(out + '/snow_%d.png' % mask)
    else:
        for depth in (1, 2, 3):
            snow_tile(mask, depth).save(out + '/snow_%d_%d.png' % (mask, depth))


# Hills of snow that build up on some tiles once the snow is deep: snow_hill_1 to snow_hill_3, from a small heap to a
# mound nearly as wide as a tile. Each is a dome, lit from the top left, with a shadow side, a darker outline on that
# side, and a shadow on the snow at its foot. They're drawn over the snow on their tile, standing on its lower part.
HILL_LIGHT = (255, 255, 255, 255)
HILL_FOOT = (196, 208, 230, 255)
for size, (hw, hh) in enumerate([(9, 5), (12, 7), (15, 9)], start=1):
    im = Image.new('RGBA', (16, 16), _)
    cx = 7.5
    base = 13  # the row the dome stands on
    rx = hw / 2
    def inside(x, y):
        dx = (x - cx) / rx
        dy = (base - y) / hh
        return y <= base and dx * dx + dy * dy <= 1
    # The shadow at its foot: a flat ellipse, shifted right, the way the light falls.
    for y in range(16):
        for x in range(16):
            dx = (x - cx - 1.5) / (rx + 0.5)
            dy = (y - base - 0.5) / 1.8
            if dx * dx + dy * dy <= 1:
                im.putpixel((x, y), HILL_FOOT)
    for y in range(16):
        for x in range(16):
            if not inside(x, y):
                continue
            dx = (x - cx) / rx
            dy = (base - y) / hh
            # An outline where the dome meets what's behind it, on the shadow side and along the bottom.
            edge = not inside(x + 1, y) or not inside(x, y + 1) or (y == base)
            shade = dx * 0.6 - dy * 0.8
            if edge and (shade > -0.3 or y == base):
                col = SIDE_DARK if shade > 0.1 else SIDE
            elif shade < -0.45:
                col = HILL_LIGHT
            elif shade > 0.2:
                col = SIDE
            elif shade > -0.05:
                col = EDGE
            else:
                col = TOP
            im.putpixel((x, y), col)
    im.save(out + '/snow_hill_%d.png' % size)


# John's Santa hat, seen from the front: a red hat whose top flops over to his left and hangs down beside his head,
# ending in a white pompom, on a white brim over the top of his hair. Drawn 1 pixel right of and 7 pixels above the
# top left of his sprite.
HAT_DARK = (170, 40, 45, 255)
FUR_SHADE = (205, 200, 195, 255)
john_hat = [
    "....OOOOO........",
    "...ORRRRROOO.....",
    "..ORRRRRRRRROO...",
    "..ORRRRRRRRRDDO..",
    ".ORRRRRRRRRDOODO.",
    ".ORRRRRRRRDO.ODO.",
    "OWWWWWWWWWWWO.OWO",
    "OWWWWWWWWWGGO.OWWO",
    ".OOOOOOOOOOO.OWWGO",
    "..............OOO.",
]
im = Image.new('RGBA', (max(len(r) for r in john_hat), len(john_hat)), _)
for y, row in enumerate(john_hat):
    for x, c in enumerate(row):
        im.putpixel((x, y), {'.': _, 'O': O, 'R': R, 'D': HAT_DARK, 'W': W, 'G': FUR_SHADE}[c])
im.save(out + '/santa_hat_front.png')

# Where a snowball lands. In snow it leaves a dent: a small hollow with its rim lit on one side and shadowed on the
# other. On bare ground, a path or a wall it leaves a splat of white.
dent = [
    "..aaaa..",
    ".abbbba.",
    "abccccba",
    ".bccccb.",
    "..bbbb..",
]
im = Image.new('RGBA', (8, 5), _)
for y, row in enumerate(dent):
    for x, c in enumerate(row):
        im.putpixel((x, y), {'.': _, 'a': SPARK, 'b': EDGE, 'c': SIDE}[c])
im.save(out + '/snowball_dent.png')
splat = [
    "..s.ss..",
    ".swwwws.",
    "swwwwwws",
    ".swwwws.",
    "s.ssss.s",
]
im = Image.new('RGBA', (8, 5), _)
for y, row in enumerate(splat):
    for x, c in enumerate(row):
        im.putpixel((x, y), {'.': _, 'w': TOP, 's': EDGE}[c])
im.save(out + '/snowball_splat.png')
