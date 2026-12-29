"""Disc identity gate plus small, dump-independent tests of the same rebuild path."""
import struct
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import build  # noqa: E402
from dplk import Archive  # noqa: E402
from paths import ROM  # noqa: E402


@pytest.mark.skipif(not ROM.is_file(), reason="no dump in rom/")
def test_identity():
    # Keep the regular build intact and avoid retaining large ISOs in pytest's temp history.
    with TemporaryDirectory() as folder:
        out = Path(folder) / "identity.iso"
        build.build(out, identity=True)
        assert out.stat().st_size == ROM.stat().st_size


def sample(unit, first_name, first):
    """A directory with two files and sentinel bytes in the hash table."""
    toc = 64 if unit == 16 else 2048
    table = 160 if unit == 16 else 2048
    start = toc + 2048 + table
    data = first + bytes(-len(first) % unit) + b"end" + bytes(unit - 3)
    buf = bytearray(start)
    struct.pack_into("<4sI6Q", buf, 0, b"DPLK", 256, start + len(data), unit,
                     toc, start - toc, start, len(data))
    struct.pack_into("<II5Q3H", buf, toc, 1, 2048, table, 2048 + table, 0,
                     0, len(data), 2, unit, 997)
    buf[toc + 54:toc + 2048] = b"\xff" * 1994
    struct.pack_into("<QQQH54s", buf, toc + 2048, 1, 0, len(first), 65535, first_name)
    struct.pack_into("<QQQH54s", buf, toc + 2128, 1, len(data) - unit, 3, 65535, b"tail")
    return bytes(buf) + data


def test_nested_identity_and_edit():
    inner = sample(16, b"text/msg", b"one")
    outer = sample(2048, b"pk/a.kpd", inner)
    archive = Archive(outer)
    assert archive.repack() == outer
    changed = archive.repack({"pk/a.kpd::text/msg": b"longer"})
    # This compares both TOCs, both neighbors, the edited length and all padding.
    assert changed == sample(2048, b"pk/a.kpd", sample(16, b"text/msg", b"longer"))
    assert Archive(Archive(changed).read("pk/a.kpd")).read("text/msg") == b"longer"
    with pytest.raises(ValueError, match="unknown DPLK member"):
        archive.repack({"pk/a.kpd::typo": b"x"})
    with pytest.raises(ValueError, match="slot size"):
        archive.repack({"pk/a.kpd::text/msg": bytes(17)})
    grown = archive.repack({"pk/a.kpd::text/msg": b"x" * 4097}, resize=True)
    assert grown == sample(2048, b"pk/a.kpd", sample(16, b"text/msg", b"x" * 4097))
    assert Archive(grown).repack({"pk/a.kpd::text/msg": b"longer"}, resize=True) == changed


def test_bad_pointer():
    buf = bytearray(sample(16, b"abc", b"xyz"))
    struct.pack_into("<Q", buf, 64 + 2048 + 80 + 8, 0)
    with pytest.raises(ValueError, match="invalid file offset"):
        Archive(buf)


@pytest.mark.parametrize(("tail", "offset"), [(b"", "100000"), (b"1", "100000"), (b"01", "100001")])
def test_compare_detects_truncation_corruption_and_extra_data(tmp_path, tail, offset):
    a, b = tmp_path / "original", tmp_path / "rebuilt"
    prefix = bytes(1024 * 1024)
    a.write_bytes(prefix + b"0")
    b.write_bytes(prefix + tail)
    with pytest.raises(ValueError, match=f"identity mismatch at ISO offset 0x{offset}$"):
        build.compare(a, b)
