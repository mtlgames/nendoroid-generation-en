"""The sprite records of .ana files (docs/re/graphics.md): which rectangle of a texture is drawn where, and changing that.

A record: u32 texture, 0, flags, flags; f32 u0 v0 u1 v1, x y 0 0, half width, half height, x y, scale x y, colour.
Screen coordinates have their origin in the centre: x -240..240, y up.
"""
from struct import pack_into, unpack_from


def sprites(data):
    """[(offset, texture index, (x, y, w, h) in the texture, (cx, cy) on the screen, (sx, sy))]"""
    start, count = unpack_from("<I", data, 8)[0], unpack_from("<I", data, 0x20)[0]
    out, o = [], start
    while o + 0x50 <= len(data):
        tex, _, a, b = unpack_from("<4I", data, o)
        if tex < count and a < 16 and b < 16:
            v = unpack_from("<14f", data, o + 16)
            u0, v0, u1, v1, _, _, _, _, hw, hh, x, y, sx, sy = v
            if (all(0 <= c <= 512 for c in v[:4]) and hw >= .5 and hh >= .5 and abs(abs(u1 - u0) / 2 - hw) < .51
                    and abs(abs(v1 - v0) / 2 - hh) < .51 and max(map(abs, v)) < 5000):
                out.append((o + 16, tex, (u0, v0, u1 - u0, v1 - v0), (x, y), (sx, sy)))
                o += 0x60
                continue
        o += 4
    return out


def texture_index(data, offset):
    """Which entry of the texture table the GIM at offset is."""
    for i in range(unpack_from("<I", data, 0x20)[0]):
        if unpack_from("<I", data, 0x30 + 16 * i)[0] == offset:
            return i
    raise ValueError(f"no texture table entry for 0x{offset:x}")


def edits(folder):
    """{texture id: [(old rect, new rect or None to hide, (dx, dy), which)]} from the *.ana.tsv files.

    which: None = every sprite with the old rect, (px, py) = those centred there, range = those with these record numbers
    (written "#12-19"; the numbers of gfx.py records)."""
    def numbers(text, cast=float):
        return tuple(map(cast, text.split(",")))

    def selector(text):
        if text.startswith("#"):
            first, _, last = text[1:].partition("-")
            return range(int(first), int(last or first) + 1)
        return numbers(text, int)

    out = {}
    for path in sorted(folder.glob("*.ana.tsv")):
        for line in path.read_text("utf-8").splitlines():
            if line and not line.startswith("#"):
                gid, old, new, move, *at = line.split("\t")
                out.setdefault(gid, []).append((numbers(old), None if new == "hide" else numbers(new), numbers(move),
                                                selector(at[0]) if at and at[0] else None))
    return out


def chosen(found, old, which):
    """The sprites of one texture that an edit row means."""
    return [s for n, s in enumerate(found) if s[2] == old and (
        which is None or (n in which if isinstance(which, range) else (round(s[3][0]), round(s[3][1])) == which))]


def edit(data, tex, rows):
    """Apply one texture's sprite edits to a bytearray; every row must match at least one sprite."""
    found = [s for s in sprites(bytes(data)) if s[1] == tex]
    for old, new, (dx, dy), which in rows:
        hits = chosen(found, old, which)
        if not hits:
            raise ValueError(f"no sprite shows {old}" + (f" at {which}" if which else ""))
        for o, _, _, (x, y), _ in hits:
            if new is None:
                pack_into("<2f", data, o + 0x30, 0.0, 0.0)  # scale
                continue
            u, v, w, h = new
            x0, y0 = unpack_from("<2f", data, o + 0x10)
            pack_into("<4f", data, o, u, v, u + w, v + h)
            pack_into("<2f", data, o + 0x10, x0 + dx, y0 + dy)
            pack_into("<4f", data, o + 0x20, abs(w) / 2, abs(h) / 2, x + dx, y + dy)
