"""Staff roll sizes: a credit line too wide for its size is drawn in the next smaller one instead of being shortened.

staffroll/bin/staffroll_00.bin ("STFR", two copies): header 4s magic, u32 version, u32 records offset 0x14, u32 count, u32
record size 0x2c; a record is i32 number, 0, 0, message file 00-06, message number, -1, f32 gap above, f32 x, u32 centred,
u32 size, -1. Sizes seen: 7 names, 4 job titles, 5 and 6 headings, 8 single large lines, 3 copyright lines.
"""
import re
from struct import pack_into, unpack_from

import compose

MEMBERS = ("pkdata/staffroll.kpd::bin/staffroll_00.bin", "staffroll/bin/staffroll_00.bin")
ROOM = {7: 364, 5: 364, 6: 364, 8: 364, 4: 456, 3: 560}  # text px that fit on the 480 px screen at each size
SMALLER = (4, 3)


def files(rows):
    """{archive member: bytes}; rows are the script rows, English in `en`."""
    import gfx

    widths = {}
    for row in rows:
        if m := re.search(r"msg_staffroll(\d\d)_00\.mwm", row["source"]):
            text = row["en"] or row["jp"]
            wide = compose.width if row["en"] else compose.jp_width
            widths[int(m[1]), row["message"]] = max(map(wide, text.split("\n")))
    out = {}
    for name in MEMBERS:
        data = bytearray(gfx.member(name))
        if data[:4] != b"STFR":
            raise ValueError(f"{name} is not a staff roll table")
        start, count, size = unpack_from("<3I", data, 8)
        for o in range(start, start + count * size, size):
            wide, style = widths.get(unpack_from("<2i", data, o + 12), 0), unpack_from("<i", data, o + 36)[0]
            if style in ROOM and wide > ROOM[style]:
                fit = [s for s in SMALLER if ROOM[s] >= wide]
                if not fit:
                    raise ValueError(f"credit line {unpack_from('<2i', data, o + 12)} is {wide} px, over {ROOM[SMALLER[-1]]}")
                pack_into("<i", data, o + 36, fit[0])
        out[name] = bytes(data)
    return out
