#!/usr/bin/env python3
"""Makes the program's icons. The results are in the repository, so run this only after changing the picture:

    python3 tools/make-icons.py     (needs Pillow)

Large sizes show docs/logo.png. Its text can't be read at taskbar size, so sizes below 128 pixels use a simpler
32x32 picture of the same valley, drawn here. Every icon is a square with rounded corners.

  packaging/pcvalley.ico            Windows: built into pcvalley.exe
  packaging/pcvalley.icns           macOS: the icon of PCValley.app
  game/assets/sprites/icon.png      Linux: the window's icon, and the one for the applications menu
  packaging/ps4/icon0.png           PS4: the game's tile on the home screen (512x512, square: the PS4 shapes it)
  packaging/android/.../icon_picture.png  Android: the app's icon (432x432; the phone cuts its own shape out of it)
  packaging/android/.../icon_mono.png     Android: its shape alone, which some phones tint to match the wallpaper
"""
import os

from PIL import Image, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

YELLOW, TOWER, LIGHT, SLOT = "#ffdc78", "#2d2f38", "#5cf27a", "#55536a"
LETTERS = {
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "C": [".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."],
}


def small_picture():
    """32x32: the sky, the hills, "PC" in the logo's colours and the computer on the grass. Everything starts on an even
    pixel, so it stays sharp at 16x16 too."""
    im = Image.new("RGBA", (32, 32))
    d = ImageDraw.Draw(im)
    top, low = (74, 134, 194), (150, 182, 208)
    for y in range(0, 20, 2):
        k = y / 18
        d.rectangle([0, y, 31, y + 1], fill=tuple(round(a + (b - a) * k) for a, b in zip(top, low)))
    for x in range(32):
        d.line([x, 16 + (x // 6) % 2 * 2, x, 31], fill="#649468")
    d.rectangle([0, 20, 31, 31], fill="#4f8d3c")
    for letter, left in (("P", 4), ("C", 18)):
        for y, row in enumerate(LETTERS[letter]):
            for x, c in enumerate(row):
                if c == "#":
                    d.rectangle([left + x * 2, 2 + y * 2, left + x * 2 + 1, 3 + y * 2], fill=YELLOW)
    d.rectangle([10, 18, 21, 29], fill=TOWER)
    d.rectangle([12, 20, 19, 21], fill=LIGHT)
    d.rectangle([12, 24, 19, 25], fill=SLOT)
    return im


SMALL = small_picture()
LOGO = Image.open(os.path.join(ROOT, "docs", "logo.png")).convert("RGBA")
# The bottom 2 rows of the logo are black. Grass goes over them, so the icons have no dark edge.
LOGO.paste(LOGO.getpixel((0, 900)), (0, LOGO.height - 2, LOGO.width, LOGO.height))


def picture(size):
    if size >= 128:
        return LOGO.resize((size, size), Image.LANCZOS)
    if size % 32 == 0:
        return SMALL.resize((size, size), Image.NEAREST)
    # Not a whole multiple of 32: scale up sharply first, then average down.
    big = SMALL.resize((size * 32, size * 32), Image.NEAREST)
    return big.resize((size, size), Image.BOX)


def rounded(size):
    """The picture as a square with rounded corners, in the proportions macOS uses."""
    im = picture(size)
    mask = Image.new("L", (size * 4, size * 4))
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, size * 4 - 1, size * 4 - 1], radius=size * 4 * 185 / 824, fill=255)
    im.putalpha(mask.resize((size, size), Image.LANCZOS))
    return im


def mac_picture(size):
    """macOS icons have a clear margin around the rounded square. Elsewhere it fills the whole icon."""
    side = round(size * 824 / 1024)
    out = Image.new("RGBA", (size, size))
    out.paste(rounded(size).resize((side, side), Image.LANCZOS), ((size - side) // 2,) * 2)
    return out


def save(images, path, **options):
    """Writes the largest image, with the others inside the same file."""
    images[-1].save(os.path.join(ROOT, path), append_images=images[:-1], **options)


def main():
    ico = [16, 20, 24, 32, 40, 48, 64, 128, 256]
    save([rounded(s) for s in ico], "packaging/pcvalley.ico", sizes=[(s, s) for s in ico])
    save([mac_picture(s) for s in (32, 64, 128, 256, 512, 1024)], "packaging/pcvalley.icns")
    rounded(256).save(os.path.join(ROOT, "game/assets/sprites/icon.png"), optimize=True)
    ps4_icon()
    android_icon()


def android_icon():
    """Android cuts a circle, or another shape, out of the middle two thirds. So the picture is small and centred, and its
    edges are stretched outwards to fill the rest."""
    k, size = 7, 432
    edge = (size - 32 * k) // 2
    out = Image.new("RGB", (size, size))
    big = SMALL.resize((32 * k, 32 * k), Image.NEAREST).convert("RGB")
    for y in range(size):
        for x in range(size):
            px = min(max(x - edge, 0), 32 * k - 1), min(max(y - edge, 0), 32 * k - 1)
            out.putpixel((x, y), big.getpixel(px))
    out.save(os.path.join(ROOT, "packaging/android/res/drawable-nodpi/icon_picture.png"), optimize=True)

    # The same picture in one colour, for phones that tint icons to match the wallpaper. Only the shape counts: "PC" and
    # the computer, with holes for its light and slot.
    mono = Image.new("RGBA", (size, size))
    d = ImageDraw.Draw(mono)

    def block(x0, y0, x1, y1, fill):
        d.rectangle([edge + x0 * k, edge + y0 * k, edge + (x1 + 1) * k - 1, edge + (y1 + 1) * k - 1], fill=fill)

    for letter, left in (("P", 4), ("C", 18)):
        for y, row in enumerate(LETTERS[letter]):
            for x, c in enumerate(row):
                if c == "#":
                    block(left + x * 2, 2 + y * 2, left + x * 2 + 1, 3 + y * 2, "white")
    block(10, 18, 21, 29, "white")
    block(12, 20, 19, 21, (0, 0, 0, 0))
    block(12, 24, 19, 25, (0, 0, 0, 0))
    mono.save(os.path.join(ROOT, "packaging/android/res/drawable-nodpi/icon_mono.png"), optimize=True)


def ps4_icon():
    os.makedirs(os.path.join(ROOT, "packaging/ps4"), exist_ok=True)
    picture(512).convert("RGB").save(os.path.join(ROOT, "packaging/ps4/icon0.png"), optimize=True)


if __name__ == "__main__":
    main()
