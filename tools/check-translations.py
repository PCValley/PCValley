#!/usr/bin/env python3
"""Checks the game's translations for problems that don't need a native speaker.

It reads game/scripts/language.va (the STRINGS table) and the game's English text, and reports:

  - MISSING     English text the scripts use that a language has no translation for
  - PLACEHOLDER a {0}, {1}, {E}, {ESC}, ... in the English text that the translation lacks, or adds
  - GLYPH       a character the classic or large font can't draw (it would show as a box)
  - SCRIPT      a word that mixes Cyrillic and Latin letters
  - SPACING     a double space inside a sentence, or a space before . , ! ? : ;
  - EMPTY       an empty translation
  - STALE       the Cyrillic Interslavic table doesn't match the Latin one (run tools/interslavic.py)

It doesn't judge the wording. A translation can pass every check and still be wrong, so native review is
still needed for the languages that ship. Run it from the project root:

    python3 tools/check-translations.py

Exit status is 1 when any problem is found, so it can run in CI.
"""
import glob
import os
import re
import sys

sys.dont_write_bytecode = True  # no __pycache__ in tools/
import interslavic

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SCRIPTS = os.path.join(ROOT, "game", "scripts")
RENDER = os.path.join(ROOT, "engine", "src", "render")

# Text in the scripts that is not shown to the player: meows, map art, product and company names, tags.
# Each one is kept in English in every language on purpose (see the translation notes).
NOT_TRANSLATED = {
    "MRRP", "MRAOWWW", "MROEWWW", "MRAAAOOWWWWWW", "MRWA", "macOS", "Windows", "WINDOWS", "DEV ", " DEV",
    "PC VALLEY", "PC VALLEY TECH", "CATENGINE ", "NORDIC FORGE", "VEXA SYSTEMS", "TAURO LABS",
    "PCVL00001",  # the PS4 title ID, looked up in the Homebrew Store list
}
MAP_ART = re.compile(r"^[WFTtSCKQVBYPJLhoOZgwsrEXVp ]+$")


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def english_texts():
    """Every quoted string in the scripts (outside language.va) that looks like shown text."""
    found = set()
    for path in sorted(glob.glob(os.path.join(SCRIPTS, "*.va"))):
        if path.endswith("language.va"):
            continue
        text = re.sub(r"(?<!:)//[^\n]*", "", read(path))  # not the // in "https://"
        for m in re.finditer(r'"((?:[^"\\]|\\.)*)"', text):
            t = m.group(1)
            if not re.search(r"[A-Z]{2,}", t) or re.fullmatch(r"[a-z_0-9]+", t):
                continue
            if t in NOT_TRANSLATED or MAP_ART.match(t) or "://" in t:  # web addresses aren't shown
                continue
            found.add(t)
    return found


def tables():
    """The STRINGS table: {language code: {english: translation}}."""
    text = read(os.path.join(SCRIPTS, "language.va"))
    start = text.index("let STRINGS")
    out, cur = {}, None
    for line in text[start:].split("\n"):
        m = re.match(r'\s*"(\w+)": \{\s*$', line)
        if m:
            cur = m.group(1)
            out[cur] = {}
            continue
        if cur is None:
            continue
        m = re.match(r'\s*"((?:[^"\\]|\\.)*)": "((?:[^"\\]|\\.)*)",?\s*$', line)
        if m:
            out[cur][m.group(1)] = m.group(2)
    return out


def font_glyphs():
    """Code points each font can draw: the large font table and the classic font (table plus fallback)."""
    def codes(path):
        return {int(x, 16) for x in re.findall(r"\{0x([0-9A-Fa-f]{4}),", read(path))}
    large = codes(os.path.join(RENDER, "LargeFont.inc"))
    classic = codes(os.path.join(RENDER, "ClassicFallback.inc")) | codes(os.path.join(RENDER, "Canvas.cpp"))
    return large, classic


def placeholders(s):
    # {DPAD_V|UP/DOWN} is the placeholder {DPAD_V} with a label, so the label is not compared.
    return sorted(re.sub(r"\|[^{}]*", "", p) for p in re.findall(r"\{[^{}]*\}", s))


def main():
    problems = []
    eng = english_texts()
    tbl = tables()
    large, classic = font_glyphs()
    # Letters the fonts draw by hand, plus printable ASCII, are always fine.
    ascii_ok = set(range(0x20, 0x7F))

    for code in tbl:
        t = tbl[code]
        for e in sorted(eng):
            if e not in t:
                problems.append((code, "MISSING", e, ""))
                continue
            v = t[e]
            if placeholders(e) != placeholders(v):
                problems.append((code, "PLACEHOLDER", e, v))
        for e, v in t.items():
            if not v.strip():
                problems.append((code, "EMPTY", e, v))
            if "  " in v.strip() and "  " not in e:
                problems.append((code, "SPACING", e, v))
            if re.search(r"\s[,.!?:;]", v):
                problems.append((code, "SPACING", e, v))
            for word in re.findall(r"\S+", re.sub(r"\{[^{}]*\}", " ", v)):
                if re.search(r"[Ѐ-ӿ]", word) and re.search(r"[A-Za-z]{2,}", word):
                    problems.append((code, "SCRIPT", e, v))
            missing_large = sorted({c for c in map(ord, v) if c > 0x7F and c not in large and c not in ascii_ok})
            missing_classic = sorted({c for c in map(ord, v) if c > 0x7F and c not in classic and c not in ascii_ok})
            if missing_large:
                problems.append((code, "GLYPH", e, "large font lacks " + " ".join(chr(c) for c in missing_large)))
            if missing_classic:
                problems.append((code, "GLYPH", e, "classic font lacks " + " ".join(chr(c) for c in missing_classic)))

    current, wanted = interslavic.cyrillic_table(read(os.path.join(SCRIPTS, "language.va")))
    if current != wanted:
        problems.append(("isv_cyrl", "STALE", "run python3 tools/interslavic.py", ""))

    # The problems that show up in more than one language are listed once per language, so count them.
    counts = {}
    for code, kind, e, v in problems:
        counts[(code, kind)] = counts.get((code, kind), 0) + 1
    for code, kind, e, v in problems:
        print("%-3s %-12s %s%s" % (code, kind, e, ("  ->  " + v) if v else ""))
    print()
    print("english strings: %d, languages: %d, problems: %d" % (len(eng), len(tbl), len(problems)))
    for key in sorted(counts):
        print("  %s %-12s %d" % (key[0], key[1], counts[key]))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
