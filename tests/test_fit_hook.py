"""The layout hook (tools/fit_hook.py): its code as a disassembler reads it, and the widths its table relies on."""
import sys
from pathlib import Path
from struct import iter_unpack

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

import compose  # noqa: E402
import fit_hook  # noqa: E402
import windows  # noqa: E402

BASE = 0x20d500


def test_every_instruction_disassembles_and_stays_inside():
    capstone = pytest.importorskip("capstone")
    md = capstone.Cs(capstone.CS_ARCH_MIPS, capstone.CS_MODE_MIPS32 + capstone.CS_MODE_LITTLE_ENDIAN)
    code = fit_hook.cave(BASE)
    end = len(code) - 8 * (len(fit_hook.FIT) + 1)
    found = list(md.disasm(code[:end], BASE))
    assert len(code) == fit_hook.SIZE and len(found) == end // 4
    for i in found:
        if i.mnemonic[0] == "b":
            assert BASE <= int(i.op_str.split(",")[-1].strip(), 16) < BASE + end, i


def test_far_addresses_and_table():
    code = fit_hook.cave(BASE)
    words = [w for w, in iter_unpack("<I", code)]
    targets = []
    for n, word in enumerate(words[:-1]):
        if word >> 16 == 0x3c19:  # lui $t9: ra is the address of this instruction
            targets.append((BASE + 4 * n - ((word & 0xffff) << 16 | words[n + 1] & 0xffff)) & 0xffffffff)
    assert targets == [fit_hook.WIDTH, fit_hook.NEXT]
    rows = list(iter_unpack("<hBBhh", code[-8 * (len(fit_hook.FIT) + 1):]))
    assert rows[-1][0] == fit_hook.END
    assert len({r[:3] for r in rows}) == len(rows)  # the first match wins, so no key may repeat
    assert fit_hook.call(BASE) == 0x0c000000 | BASE >> 2


def test_dance_panel_titles():
    """The panel joins a title that fits squeezed to 0.8 and leaves a longer one on two lines, each then squeezed."""
    width, = [f[3] for f in fit_hook.FIT if f[0] == 23]
    joined = compose.width("♪A Wonderful Generation") * 0.8  # size index 2
    assert joined * 0.8 <= width
    assert compose.width("♪Love-Colored Master Spark - Generation Edit.") * 0.8 * 0.6 > width


def test_place_names_take_one_line():
    """The band behind a place name is one line high: every name must join."""
    width, = [f[3] for f in fit_hook.FIT if f[0] == 120]
    names = [r["en"] for _, rows in compose.blocks() for r in rows if windows.group(r) == "area"]
    assert names and max(compose.width(n.replace("\n", " ")) for n in names) * 0.9 * 0.6 <= width  # size index 3
