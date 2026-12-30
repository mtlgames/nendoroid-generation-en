"""Instruction edits in the executable, by ELF address (docs/re/text.md). Every edit names the original word, so a wrong
address or an already patched file fails instead of being damaged.
"""
from struct import pack_into, unpack_from

import fit_hook

ELF_HEADER = 0xa0  # file offset = address + this

# address: (original word, new word)
NAMEPLATE = {
    # The name under a portrait: text size 6 (1.2x) -> 5 (1.1x), and its centre 4 px further from the screen's edge.
    # At the original size "Fake Black★Gold Saw" loses its first letter on the left and its last on the right.
    0xd38f8: (0x34070070, 0x34070074),  # left portrait: ori $a3, $zero, 112 -> 116
    0xd3918: (0x34040006, 0x34040005),
    0xd3948: (0x3407016f, 0x3407016b),  # right portrait: 367 -> 363
    0xd3968: (0x34040006, 0x34040005),
}
# The pattern of the files that Data Install redirects to the memory stick, "DATAPACK\.KPD" -> "DATAPACK\.NOD". The
# installed copy is the Japanese disc's archive (encrypted, with its offsets), so the game must go on reading the disc
# (docs/bugs.md NG-1).
INSTALL = {0x20e920: (0x504b2e5c, 0x4f4e2e5c)}
# The text width function (0xd54e4) counts 16 px for every glyph in text mode 2, which the menus use and draw
# proportionally, so English tab labels were centred as if monospaced and slid off the screen. Mode 2 is now measured by
# the glyph widths like mode 0 (docs/re/text.md 4c).
MEASURE = {0xd56a4: (0x14950003, 0x10000003)}  # bne $a0, $s5, +3 -> b +3
# The character's speech in her room starts at y 18, on top of the place name; 26 keeps two lines inside the balloon.
BALLOON = {0x102ef0: (0x3c044190, 0x3c0441d0)}  # lui $a0, 18.0f -> 26.0f
# The battle's item list has 40 px free after its counts, and long item names need them: the counts end at x 244.
COUNTS = {0xb2b18: (0x3c04435c, 0x3c044374)}  # lui $a0, 220.0f -> 244.0f
# The name of the one who gets the item, over the portrait: x 376 is also the mission page's value column, which
# fit_hook.FIT moves. 378 keeps the name out of that and nearer the middle of its plate.
CHIP = {0x1202d0: (0x3c0543bc, 0x3c0543bd)}  # lui $a1, 376.0f -> 378.0f
ALL = {**NAMEPLATE, **INSTALL, **MEASURE, **BALLOON, **COUNTS, **CHIP}


def build(elf, block):
    """Every edit, with the layout hook (tools/fit_hook.py) written into the free bytes at file offset `block`."""
    address = block - ELF_HEADER
    code = fit_hook.cave(address)
    if len(code) != fit_hook.SIZE or any(elf[block:block + len(code)]):
        raise ValueError(f"the hook's space at 0x{address:x} is not free")
    out = bytearray(elf)
    out[block:block + len(code)] = code
    site, old = fit_hook.CALL
    return apply(out, {**ALL, site: (old, fit_hook.call(address))})


def apply(elf, edits=None):
    out = bytearray(elf)
    for address, (old, new) in (ALL if edits is None else edits).items():
        found = unpack_from("<I", out, address + ELF_HEADER)[0]
        if found != old:
            raise ValueError(f"0x{address:x} holds {found:08x}, not {old:08x}")
        pack_into("<I", out, address + ELF_HEADER, new)
    return bytes(out)
