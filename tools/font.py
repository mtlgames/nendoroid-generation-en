"""Tighten the ASCII spacing of the game font without touching a glyph.

Every ASCII glyph is drawn 16 - left - right pixels wide, and most carry one or two blank columns. Moving those
columns into the FTLO trims narrows English by about a tenth and drops no ink. `python -X utf8 tools/font.py` writes
the resulting advances to tbl/font_widths.json, which the text tools read so they work without the ROM.
"""
import json
import sys
from struct import iter_unpack, pack_into

from paths import ROM, ROOT

KPD = "pkdata/font_00.kpd::"
LAYOUT = KPD + "fontlayout_00.flo"
WIDTHS = ROOT / "tbl/font_widths.json"
CELL, COLUMNS, PER_SHEET = 18, 28, 784


def tighten(flo, sheet):
    """The layout with each printable ASCII glyph trimmed to its inked columns (sheet: fonttexture0's GIM)."""
    from skill import SCRIPTS
    sys.path.append(SCRIPTS)
    import gim

    sheet = bytes(sheet)
    images = gim.parse(sheet)
    image = images[0] if isinstance(images, (list, tuple)) else images
    _, _, rows = gim.to_rgba(sheet, image)
    out = bytearray(flo)
    for i, (glyph, _, code, left, right) in enumerate(iter_unpack("<IIHBB", bytes(flo[24:]))):
        if not 0x21 <= code <= 0x7e:
            continue
        if glyph >= PER_SHEET or left:
            raise ValueError(f"unexpected cell for {chr(code)!r}")
        x, y = glyph % COLUMNS * CELL, glyph // COLUMNS * CELL
        width = 16 - right
        ink = [c for c in range(width) if any(rows[y + r][(x + c) * 4 + 3] for r in range(CELL))]
        first, last = ink[0], ink[-1]
        pack_into("BB", out, 24 + i * 12 + 10, first, 16 - last - 1)
    return bytes(out)


def tightened():
    """The new layout made from the original disc."""
    import insert
    from build import DATAPACK
    from dplk import Archive

    root = Archive(next(insert.read_iso(ROM, DATAPACK)))
    return tighten(insert.lookup(root, LAYOUT), insert.lookup(root, KPD + "fonttexture0_00.gim"))


def widths():
    return json.loads(WIDTHS.read_text("utf-8"))


if __name__ == "__main__":
    import windows

    table = windows.font(tightened())
    # Kanji and kana are all missing from English; keep what a translator may type.
    keep = {c: w for c, w in sorted(table.items()) if c < "\u3000"}
    WIDTHS.parent.mkdir(exist_ok=True)
    WIDTHS.write_text(json.dumps(keep, ensure_ascii=False, indent=0) + "\n", encoding="utf-8", newline="\n")
    print(f"{WIDTHS}: {len(keep)} glyphs, a={keep['a']} n={keep['n']} E={keep['E']} W={keep['W']}")
