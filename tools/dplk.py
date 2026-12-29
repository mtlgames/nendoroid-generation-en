"""Read and rebuild the game's fixed-name DPLK archives. Offsets are in bytes."""
from dataclasses import dataclass
from struct import Struct, pack_into


HEADER = Struct("<4sI6Q")
NODE = Struct("<II5Q3H")
RECORD = Struct("<QQQH54s")


@dataclass(frozen=True)
class Entry:
    name: str
    offset: int       # absolute within this archive
    size: int
    record: int       # TOC record to rewrite
    first: int        # index of the directory's first descendant file


def align(size, boundary):
    return size + (-size % boundary)


class Archive:
    """Index one KPD or plain DLC pack without copying its file data."""

    def __init__(self, data):
        if len(data) < HEADER.size:
            raise ValueError("truncated DPLK header")
        magic, version, total, unit, toc, toc_size, start, size = HEADER.unpack_from(data)
        if (magic != b"DPLK" or version != 0x100 or total != len(data)
                or (unit, toc) not in ((2048, 2048), (16, 64))
                or toc + toc_size != start or start + size != total):
            raise ValueError("unsupported DPLK header or inconsistent lengths")
        self.data = data
        self.unit = unit
        self.start = start
        self.entries = {}
        self.directories = {}
        self._directory(toc, toc_size, "", start, size)

    def _directory(self, pos, span, prefix, base, length):
        if span < 2048 or pos + span > self.start:
            raise ValueError(f"{prefix}: invalid DPLK directory span")
        (_, entries, table_size, sub, children_size, rel, size,
         count, unit, buckets) = NODE.unpack_from(self.data, pos)
        # rel is relative to the archive data start, even at depth > 1.
        if (entries != 2048 or buckets != 997 or unit != self.unit
                or table_size != align(count * RECORD.size, unit)
                or sub != entries + table_size or sub + children_size != span
                or self.start + rel != base or size != length):
            raise ValueError(f"{prefix}: inconsistent DPLK directory layout")
        first = len(self.entries)
        cursor = base
        child = pos + sub
        for i in range(count):
            record = pos + entries + i * RECORD.size
            kind, offset, n, _, raw = RECORD.unpack_from(self.data, record)
            name = prefix + raw.split(b"\0", 1)[0].decode("cp932")
            if kind == 0:
                if pos + sub + offset != child or child + n > pos + span or n < 2048:
                    raise ValueError(f"{name}: invalid subdirectory")
                child_size = NODE.unpack_from(self.data, child)[6]
                self._directory(child, n, name + "/", cursor, child_size)
                child += n
                cursor += child_size
            elif kind == 1:
                if base + offset != cursor or name in self.entries:
                    raise ValueError(f"{name}: invalid file offset or duplicate path")
                self.entries[name] = Entry(name, cursor, n, record, first)
                cursor += align(n, unit)
            else:
                raise ValueError(f"{name}: unknown DPLK entry type {kind}")
        if child != pos + span or cursor != base + length:
            raise ValueError(f"{prefix}: directory contents do not cover declared spans")
        self.directories[pos] = first, len(self.entries)

    def read(self, name):
        e = self.entries[name]
        return self.data[e.offset:e.offset + e.size]

    def repack(self, edits=None, *, counts=None, resize=False):
        """Re-emit every member, including nested archives. Use outer.kpd::path for edits.

        Keep TOC layout, filenames and hash chains fixed. Opt into resize to
        move members and recompute all ancestor directory offsets and sizes.
        """
        pending = dict(edits or {})
        result = self._pack("", pending, counts, resize)
        if pending:
            raise ValueError(f"unknown DPLK member: {next(iter(pending))}")
        return result

    def _pack(self, prefix, pending, counts, resize):
        if counts is not None:
            counts["archives"] += 1
            counts["files"] += len(self.entries)
        out = bytearray(self.data[:self.start])
        # Directory ranges are half-open in depth-first member order, even
        # for empty subdirectories or adjacent zero-length files.
        boundaries = [self.start]
        for name, e in self.entries.items():
            path = prefix + name
            if name.lower().endswith(".kpd"):
                payload = Archive(self.read(name))._pack(path + "::", pending, counts, resize)
            elif path in pending:
                payload = pending.pop(path)
            else:
                payload = self.read(name)
            if not resize and align(len(payload), self.unit) != align(e.size, self.unit):
                raise ValueError(f"{path}: edit changes the aligned slot size")
            base = boundaries[e.first]
            pack_into("<QQ", out, e.record + 8, len(out) - base, len(payload))
            out.extend(payload)
            out.extend(bytes(-len(payload) % self.unit))
            boundaries.append(len(out))
        for pos, (first, end) in self.directories.items():
            pack_into("<QQ", out, pos + 32, boundaries[first] - self.start,
                      boundaries[end] - boundaries[first])
        pack_into("<Q", out, 8, len(out))
        pack_into("<Q", out, 0x30, len(out) - self.start)
        return out
