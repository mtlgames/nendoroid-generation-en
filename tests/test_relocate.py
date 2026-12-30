"""The moved executable strings: every pointer leads to its English."""
import sys
from pathlib import Path
from struct import unpack_from

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import english
import relocate
from insert import EXE, read_iso
from extract import original_elf
from paths import ROM


@pytest.mark.skipif(not ROM.exists(), reason="needs the original ISO")
def test_every_pointer_leads_to_its_text():
    blocks, _, stored = english.texts()
    rows = [r for block in blocks.values() for r in block if r["source"] == "EBOOT.ELF"]
    elf = original_elf(next(read_iso(ROM, EXE)))
    out, moved = relocate.write(elf, [(r, stored[r["id"]]) for r in rows])
    assert moved and len(out) == len(elf)
    for row in rows:
        for ptr in row["ptr"]:
            start = row["offset"] + unpack_from("<I", out, ptr)[0] - unpack_from("<I", elf, ptr)[0]
            assert out[start:out.index(b"\0", start)].decode() == stored[row["id"]], row["id"]
