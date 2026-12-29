"""Build build/draft/draft.iso: every translated line so far with the tightened font and the code edits of
tools/patches.py, Japanese where there is no English.

For looking at translations in the emulator before phase 7. Executable strings longer than their slot stay Japanese and
are listed. `python -X utf8 tools/draft.py`
"""
import check_rom
import compose
import credits
import extract
import font
import gfx
import insert
import patches
from paths import ROOT

ISO = ROOT / "build/draft/draft.iso"


def extras(rows):
    """{archive member: bytes} besides text: the font, credit sizes and redrawn graphics."""
    return {font.LAYOUT: font.tightened(), **credits.files(rows), **gfx.replacements()}


def build(output=ISO):
    check_rom.check()
    blocks = extract.collect(extract.originals(), "en")
    extract.scripts(ROOT / "script", blocks, "en", True)
    script = [r for _, rows in compose.blocks() for r in rows]
    english = {r["id"]: r["en"] for r in script}
    texts, long = {}, []
    for rows in blocks.values():
        for row in rows:
            text = english[row["id"]] or row["jp"]
            if row["max"] is not None and len(text.encode()) > row["max"]:
                long.append(f"{row['id']}: {len(text.encode())} bytes, slot {row['max']}: {text!r}")
                text = row["jp"]
            texts[row["id"]] = text
    insert.write(output, blocks, texts, extras(script), patches.apply)
    print(f"{output}: {sum(map(bool, english.values()))} of {len(texts)} rows in English")
    print(f"{len(long)} executable strings wait for relocation")
    return long


if __name__ == "__main__":
    print("\n".join(build()[:20]))
