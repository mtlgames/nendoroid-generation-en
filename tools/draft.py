"""Build build/draft/draft.iso: every translated line so far with the tightened font, Japanese where there is none.

For looking at translations in the emulator before phase 7. Executable strings longer than their slot stay Japanese and
are listed. `python -X utf8 tools/draft.py`
"""
import check_rom
import compose
import extract
import font
import insert
from paths import ROOT

ISO = ROOT / "build/draft/draft.iso"


def extras():
    """{archive member: bytes} besides text: the font, and redrawn graphics once there are any."""
    out = {font.LAYOUT: font.tightened()}
    try:
        import gfx
    except ImportError:
        return out
    out.update(gfx.replacements())
    return out


def build(output=ISO):
    check_rom.check()
    blocks = extract.collect(extract.originals(), "en")
    extract.scripts(ROOT / "script", blocks, "en", True)
    english = {r["id"]: r["en"] for _, rows in compose.blocks() for r in rows}
    texts, long = {}, []
    for rows in blocks.values():
        for row in rows:
            text = english[row["id"]] or row["jp"]
            if row["max"] is not None and len(text.encode()) > row["max"]:
                long.append(f"{row['id']}: {len(text.encode())} bytes, slot {row['max']}: {text!r}")
                text = row["jp"]
            texts[row["id"]] = text
    insert.write(output, blocks, texts, extras())
    print(f"{output}: {sum(map(bool, english.values()))} of {len(texts)} rows in English")
    print(f"{len(long)} executable strings wait for relocation")
    return long


if __name__ == "__main__":
    print("\n".join(build()[:20]))
