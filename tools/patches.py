"""Instruction edits in the executable, by ELF address (docs/re/text.md). Every edit names the original word, so a wrong
address or an already patched file fails instead of being damaged.
"""
from struct import pack_into, unpack_from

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
ALL = {**NAMEPLATE, **INSTALL}


def apply(elf, edits=None):
    out = bytearray(elf)
    for address, (old, new) in (ALL if edits is None else edits).items():
        found = unpack_from("<I", out, address + ELF_HEADER)[0]
        if found != old:
            raise ValueError(f"0x{address:x} holds {found:08x}, not {old:08x}")
        pack_into("<I", out, address + ELF_HEADER, new)
    return bytes(out)
