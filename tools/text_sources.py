"""Original-file byte ranges for the ULJS00441 text formats."""
import re
from collections import defaultdict
from dataclasses import dataclass
from functools import lru_cache
from struct import iter_unpack, unpack_from

from tbl import Table


@dataclass(frozen=True)
class Span:
    offset: int
    size: int                  # payload only, in bytes
    ptr: tuple[int, ...]       # file offsets of index/length fields or ELF pointer words
    message: int | None = None
    capacity: int | None = None


TABLES = {"utf-8": Table([]), "utf-16le": Table([])}


@lru_cache(maxsize=65536)
def roundtrip(raw, encoding="utf-8"):
    # The game uses standard Unicode, including literal LF and bracket markup.
    # Populate one table per encoding from observed code points. Reject malformed
    # input or collisions with the table codec's [XX] syntax rather than lossy JP.
    native = raw.decode(encoding)
    table = TABLES[encoding]
    for ch in set(native):
        if ch in table.enc:
            continue
        key = ch.encode(encoding)
        table.dec[key] = ch
        table.enc[ch] = key
        table.keylen = max(table.keylen, len(key))
    text, used = table.decode(raw, length=len(raw))
    if used != len(raw) or text != native or table.encode(text) != raw:
        raise ValueError(f"{encoding} roundtrip failed for {native!r}")
    return text


def mwm_spans(data, pack=0):
    magic, version, index, count, stride = unpack_from("<4s4I", data)
    if (magic, version, index, stride) != (b"MWMS", 0x10000, 20, 16):
        raise ValueError("bad MWMS header")
    pool = index + count * stride
    cursor = 0
    seen = set()
    for ptr in range(index, pool, stride):
        mid, flags, size, rel = unpack_from("<4I", data, ptr)
        if mid in seen or flags != pack or size % 2 or rel > len(data) - pool:
            raise ValueError(f"invalid MWMS record at {ptr:#x}")
        seen.add(mid)
        # The empty shop message points back to zero and consumes no pool bytes.
        if size and rel != cursor:
            raise ValueError(f"MWMS gap or overlap before message {mid}")
        cursor += size
        yield Span(pool + rel, size, (ptr + 12,), mid)
    if pool + cursor != len(data):
        raise ValueError("MWMS pool length mismatch")


def lua_spans(data):
    """Visit all Lua 5.1 string constants in file order, including nested functions."""
    if data[:12] != bytes.fromhex("1b4c75615100010404040800"):
        raise ValueError("unexpected Lua header")
    pos = 12

    def take(n):
        nonlocal pos
        pos += n
        if pos > len(data):
            raise ValueError("truncated Lua prototype")
        return pos - n

    def integer():
        return unpack_from("<I", data, take(4))[0]

    def string(debug=False):
        n = integer()
        if debug and n == 0:
            return
        start = take(n)
        if not n or data[pos - 1]:
            raise ValueError(f"bad Lua string at {start:#x}")
        if debug and not data[start:pos - 1].isascii():
            raise ValueError(f"review non-ASCII Lua debug name at {start:#x}")
        return Span(start, n - 1, (start - 4,))

    def prototype():
        string(debug=True)  # source
        take(12)            # lines, nups, numparams, vararg, maxstacksize
        take(4 * integer())
        for _ in range(integer()):
            kind = data[take(1)]
            if kind == 4:
                yield string()
            elif kind in (0, 1, 3):
                take({0: 0, 1: 1, 3: 8}[kind])
            else:
                raise ValueError(f"unknown Lua constant {kind} at {pos - 1:#x}")
        for _ in range(integer()):
            yield from prototype()
        take(4 * integer())  # lineinfo
        for _ in range(integer()):
            string(debug=True)
            take(8)
        for _ in range(integer()):
            string(debug=True)

    yield from prototype()
    if pos != len(data):
        raise ValueError(f"unparsed Lua bytes at {pos:#x}")


def lua_text(text):
    # All other ASCII constants are identifiers, paths, or debug output.
    return not text.isascii() or "[" in text


def title_span(data):
    """SFO TITLE in either PARAM.SFO or a PBP. Return outer-file offsets."""
    base, end = 0, len(data)
    if data.startswith(b"\0PBP"):
        base, end = unpack_from("<II", data, 8)
    magic, _, keys, values, count = unpack_from("<4s4I", data, base)
    if magic != b"\0PSF" or not base < end <= len(data):
        raise ValueError("bad SFO")
    titles = []
    for i in range(count):
        ptr = base + 20 + i * 16
        key, fmt, n, cap, rel = unpack_from("<HHIII", data, ptr)
        start = base + values + rel
        if fmt != 0x204:
            continue
        if not 0 < n <= cap or start + cap > end or data[start + n - 1]:
            raise ValueError("bad SFO string bounds")
        if data.startswith(b"TITLE\0", base + keys + key):
            titles.append(Span(start, n - 1, (ptr + 12,), capacity=cap - 1))
        elif not data[start:start + n].isascii():
            raise ValueError("review extra localized SFO field")
    if len(titles) != 1:
        raise ValueError("expected one SFO TITLE")
    return titles[0]


# Known unreferenced, partly overwritten message tails in the original PRX.
# The last two hits are binary floating-point data that resemble one kanji.
RESIDUE = {
    0x20d36a: "。", 0x20d3d6: "。", 0x20d3e2: "。", 0x20d3ee: "。",
    0x20d3f8: "ん。", 0x20d404: "い。", 0x20d85c: "か？", 0x20dc40: "。",
    0x21bb6e: "。", 0x21bc44: "ん。", 0x21bfb2: "。", 0x21bfbe: "。",
    0x223d46: "濂", 0x223dd6: "濂",
}
JP_RUN = re.compile(rb"(?:[\xe3-\xe9\xef][\x80-\xbf]{2})+")


def elf_spans(data):
    """All Japanese strings in this PRX have direct R_MIPS_32 references.

    Scan the entire first segment's rodata and data independently of references.
    Any new hit (including a code-only target) must be investigated.
    """
    if data[:4] != b"\x7fELF" or len(data) != 3117992:
        raise ValueError("unexpected ULJS00441 ELF")
    ph = unpack_from("<I", data, 28)[0]
    segments = [unpack_from("<5I", data, ph + 32 * i) for i in range(3)]
    kind, rel, _, _, size = segments[2]
    if kind != 0x700000a0 or size != 0xae350:
        raise ValueError("bad PSP relocations")
    base = segments[0][1]
    refs = defaultdict(list)
    for address, info in iter_unpack("<II", data[rel:rel + size]):
        if info & 255 != 2:
            continue
        ptr = segments[(info >> 8) & 255][1] + address
        target = segments[info >> 16][2] + unpack_from("<I", data, ptr)[0]
        refs[target].append(ptr)

    first, last = 0x20a670, 0x246909
    covered = set()
    for address in sorted(refs):
        if not first <= address < last:
            continue
        start = base + address
        end = data.index(b"\0", start, base + last)
        raw = data[start:end]
        if not JP_RUN.search(raw) and raw != b"Beautiful World":
            continue
        try:
            raw.decode("utf-8")
        except UnicodeDecodeError:
            continue  # binary objects are still checked by the scan below
        if any(a in refs for a in range(address + 1, end - base + 1)):
            raise ValueError(f"interior pointer into ELF text at {address:#x}")
        covered.update(range(start, end))
        yield Span(start, len(raw), tuple(refs[address]), capacity=len(raw))

    residue = {}
    for match in JP_RUN.finditer(data, base + first, base + last):
        if match.start() not in covered:
            residue[match.start() - base] = match[0].decode()
    if residue != RESIDUE:
        raise ValueError(f"unexpected ELF text outside referenced spans: {residue!r}")
