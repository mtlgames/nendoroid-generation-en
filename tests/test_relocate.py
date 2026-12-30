"""The moved executable strings: every pointer leads to its English, outside the layout hook."""
import sys
from pathlib import Path
from struct import unpack_from

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import english
import fit_hook
import inserted
import patches
import relocate
from insert import EXE, read_iso
from extract import original_elf
from paths import ROM


@pytest.mark.skipif(not ROM.exists(), reason="needs the original ISO")
def test_every_pointer_leads_to_its_text():
    blocks, _, stored = english.texts()
    rows = [r for block in blocks.values() for r in block if r["source"] == "EBOOT.ELF"]
    elf = original_elf(next(read_iso(ROM, EXE)))
    out, moved, block = relocate.write(elf, [(r, stored[r["id"]]) for r in rows], fit_hook.SIZE)
    out = patches.build(out, block)
    assert moved and len(out) == len(elf)
    assert inserted.pointers(elf, out, rows, stored, block) == []
    # A pointer of a moved string put back to its original value leads into the hook that took its slot.
    broken = bytearray(out)
    broken[0x21c8e8:0x21c8ec] = elf[0x21c8e8:0x21c8ec]
    assert unpack_from("<I", out, 0x21c8e8) != unpack_from("<I", broken, 0x21c8e8)
    assert any("e50035e6e_21c678" in p for p in inserted.pointers(elf, broken, rows, stored, block))
