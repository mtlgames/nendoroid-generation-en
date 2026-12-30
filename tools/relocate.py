"""Write the executable's strings, moving those that no longer fit their slot.

Every movable string is reached only through R_MIPS_32 pointers, so a long one can go into the space that shorter
English left free in other slots. Strings whose address is also built in code (PINNED) neither move nor give
space. A HI16/LO16 pair that reaches any other part of the pool stops the build.
"""
from struct import iter_unpack, pack_into, unpack_from

ELF_HEADER = 0xa0  # file offset = address + this, in the first segment
# Rows whose address is also built in code (HI16/LO16): they stay in their original slot, so bytes count.
PINNED = {0x21bc7c, 0x21bcf0, 0x21bd28, 0x21bfe4, 0x21bfac, 0x21c754, 0x21c740, 0x21c720}


def code_targets(elf):
    """Addresses that instructions build from a relocated HI16/LO16 pair."""
    ph = unpack_from("<I", elf, 28)[0]
    segments = [unpack_from("<5I", elf, ph + 32 * i) for i in range(3)]
    _, rel, _, _, size = segments[2]
    high, targets = None, set()
    for address, info in iter_unpack("<II", elf[rel:rel + size]):
        kind = info & 255
        if kind not in (5, 6):
            continue
        base = segments[(info >> 8) & 255]
        word = unpack_from("<I", elf, base[1] + address)[0]
        if kind == 5:
            high = word & 0xffff
        elif high is not None:
            low = word & 0xffff
            value = (high << 16) + low - (0x10000 if low & 0x8000 else 0)
            targets.add(segments[info >> 16][2] + value)
    return targets


def clear_block(data, movable, size):
    """(start, end, ids): the run of neighbouring movable slots, holding the least English, that leaves `size` bytes
    at a 4-byte boundary once its strings move elsewhere. Only alignment zeros may lie between neighbours."""
    slots = sorted((row["offset"], row["offset"] + row["max"] + 1, len(text.encode()), row["id"])
                   for row, text in movable)
    best = None
    for i, (start, _, _, _) in enumerate(slots):
        aligned = start + (-(start - ELF_HEADER) % 4)
        used, ids, end = 0, set(), start
        for pos, stop, length, rid in slots[i:]:
            if pos < end or pos - end > 3 or any(data[end:pos]):
                break
            used, end = used + length, stop
            ids.add(rid)
            if end - aligned >= size:
                if best is None or used < best[0]:
                    best = used, start, end, ids
                break
    if best is None:
        raise ValueError(f"no run of movable strings holds {size} bytes")
    return best[1:]


def write(data, edits, reserve=0):
    """data: the original ELF. edits: [(row, text)] for every executable row. Returns (ELF, ids moved), and with
    reserve=N also the file offset of N zero bytes at a 4-byte boundary, taken from the string pool for new code."""
    out = bytearray(data)
    movable = [(row, text) for row, text in edits if row["ptr"] and row["offset"] - ELF_HEADER not in PINNED]
    slots = [(row["offset"], row["offset"] + row["max"] + 1) for row, _ in movable]
    for target in code_targets(data):
        for start, end in slots:
            if start <= target + ELF_HEADER < end:
                raise ValueError(f"code builds an address inside the movable slot at {start:#x}: add it to PINNED")

    free, long = [], []
    start, end, cleared = clear_block(data, movable, reserve) if reserve else (0, 0, ())
    block = start + (-(start - ELF_HEADER) % 4)
    if reserve:
        out[start:end] = bytes(end - start)
        free.append([block + reserve, end])
    for row, text in edits:
        pos, cap, raw = row["offset"], row["max"], text.encode()
        if b"\0" in raw:
            raise ValueError(f"{row['id']} contains NUL")
        if row["id"] in cleared:
            long.append((row, raw))
        elif len(raw) <= cap:
            out[pos:pos + cap + 1] = raw.ljust(cap + 1, b"\0")
            if (row, text) in movable:
                free.append([pos + len(raw) + 1, pos + cap + 1])
        elif (row, text) in movable:
            out[pos:pos + cap + 1] = bytes(cap + 1)
            free.append([pos, pos + cap + 1])
            long.append((row, raw))
        else:
            raise ValueError(f"{row['id']} exceeds its slot of {cap} bytes and cannot move")

    merged = []
    for start, end in sorted(free):
        if merged and start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)
        elif start < end:
            merged.append([start, end])

    for row, raw in sorted(long, key=lambda item: -len(item[1])):
        need = len(raw) + 1
        fits = [span for span in merged if span[1] - span[0] >= need]
        if not fits:
            raise ValueError(f"no room to relocate {row['id']} ({need} bytes)")
        span = min(fits, key=lambda s: s[1] - s[0])
        new = span[0]
        out[new:new + need] = raw + b"\0"
        span[0] += need
        for ptr in row["ptr"]:
            pack_into("<I", out, ptr, unpack_from("<I", data, ptr)[0] + new - row["offset"])
    moved = [row["id"] for row, _ in long]
    return (out, moved, block) if reserve else (out, moved)
