#!/usr/bin/env python3
"""Keeps the two Interslavic tables in game/scripts/language.va the same.

Interslavic is translated once, in the Latin alphabet (the "isv" table). The Cyrillic table ("isv_cyrl") is made from
it, letter by letter, so it is never edited by hand. After changing the "isv" table, run this from the project root:

    python3 tools/interslavic.py

tools/check-translations.py reports an error when the Cyrillic table is out of date.
"""
import os
import re
import sys

LANGUAGE_FILE = os.path.join(os.path.dirname(__file__), "..", "game", "scripts", "language.va")

# Two-letter sounds come first, so "LJ" doesn't become two letters.
PAIRS = [("DŽ", "ДЖ"), ("LJ", "Љ"), ("NJ", "Њ")]
LETTERS = dict(zip("ABCČDEĚFGHIJKLMNOPRSŠTUVYZŽ", "АБЦЧДЕЄФГХИЈКЛМНОПРСШТУВЫЗЖ"))

# Names, and units that are written the same in both alphabets.
KEEP = {"PC", "VALLEY", "RGB", "GERALD", "MAUREEN", "DWIGHT", "PRISCILLA", "ROY", "BEVERLY", "CLIVE", "DOLORES",
        "NORM", "GLORIA"}


def word_to_cyrillic(word):
    # A word with a digit in it is a size, such as 8GB or 450W.
    if word in KEEP or re.search(r"\d", word):
        return word
    for latin, cyrillic in PAIRS:
        word = word.replace(latin, cyrillic)
    return "".join(LETTERS.get(c, c) for c in word)


def to_cyrillic(text):
    """The Cyrillic spelling of a translation. Placeholders such as {0} and {E} stay, and so does {DPAD_V|...}, but the
    label after its bar is converted."""
    out = []
    for piece in re.split(r"(\{[^{}|]*\||\{[^{}|]*\}|\\.)", text):
        if piece.startswith("{") or piece.startswith("\\"):
            out.append(piece)
        else:
            out.append(re.sub(r"\w+", lambda m: word_to_cyrillic(m.group()), piece))
    return "".join(out)


def cyrillic_table(language_text):
    """(the Cyrillic table as it is in the file, the table as it should be)"""
    latin = re.search(r'^    "isv": \{\n(.*?)^    \},\n', language_text, re.S | re.M).group(1)
    current = re.search(r'^    "isv_cyrl": \{\n(.*?)^    \},\n', language_text, re.S | re.M).group(1)
    lines = []
    for line in latin.splitlines(keepends=True):
        m = re.match(r'(\s*"(?:[^"\\]|\\.)*": ")((?:[^"\\]|\\.)*)(",?\n)$', line)
        lines.append(m.group(1) + to_cyrillic(m.group(2)) + m.group(3) if m else line)
    return current, "".join(lines)


def main():
    with open(LANGUAGE_FILE, encoding="utf-8") as f:
        text = f.read()
    current, wanted = cyrillic_table(text)
    if current == wanted:
        print("the Cyrillic table is up to date")
        return 0
    head = '    "isv_cyrl": {\n'
    with open(LANGUAGE_FILE, "w", encoding="utf-8") as f:
        f.write(text.replace(head + current, head + wanted))
    print("updated the Cyrillic table")
    return 0


if __name__ == "__main__":
    sys.exit(main())
