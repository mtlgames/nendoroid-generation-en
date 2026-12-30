"""The English disc: all text, the tightened font, credit sizes, redrawn graphics, the code edits of tools/patches.py
and the executable strings, moved where English is longer than the slot. The DLC sidecars go in build/ULJS00441.

`python -X utf8 tools/build.py` runs this.
"""
import check_rom
import compose
import credits
import extract
import fit_hook
import font
import gfx
import insert
import marker
import patches
from paths import BUILD, ROOT

def extras(rows):
    """{archive member: bytes} besides text: the font, credit sizes and redrawn graphics."""
    return {font.LAYOUT: font.tightened(), **credits.files(rows), **gfx.replacements()}


def texts():
    """(extracted blocks, script rows, {id: stored text}). A row with no English stops the build, unless it is one of
    the developers' placeholders (marker.excluded), which stays as it is."""
    blocks = extract.collect(extract.originals(), "en")
    extract.scripts(ROOT / "script", blocks, "en", True)
    script = [r for _, rows in compose.blocks() for r in rows]
    english = {r["id"]: r["en"] for r in script}
    out = {}
    for rows in blocks.values():
        for row in rows:
            if not english[row["id"]] and not marker.excluded(row):
                raise ValueError(f"{row['id']} has no English")
            out[row["id"]] = english[row["id"]] or row["jp"]
    return blocks, script, out


def build(output=BUILD, log=None):
    check_rom.check()
    blocks, script, stored = texts()
    moved = insert.write(output, blocks, stored, extras(script), patches.build, fit_hook.SIZE, log)
    print(f"{output}: {len(stored)} rows, {len(moved)} executable strings moved")
    return output


if __name__ == "__main__":
    build()
