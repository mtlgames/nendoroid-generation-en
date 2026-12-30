"""What the phase 7 check (tools/inserted.py) must catch: a graphics cache that isn't complete, a changed volume size,
and a save detail that only fits before its values are filled in."""
import os
import subprocess
import sys
from pathlib import Path
from struct import pack_into

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import compose  # noqa: E402
import gfx  # noqa: E402
import insert  # noqa: E402
import iso9660  # noqa: E402
import romdiff  # noqa: E402


def record(name, lba, size, flags=0):
    out = bytearray(33 + len(name) + (len(name) + 1) % 2)
    out[0] = len(out)
    out[2:10], out[10:18] = iso9660.both(lba), iso9660.both(size)
    out[25], out[32] = flags, len(name)
    out[33:33 + len(name)] = name
    return bytes(out)


def disc():
    """A 21-sector image: the volume descriptor, the root directory and one file of one sector in each of 19 and 20."""
    image = bytearray(21 * 2048)
    image[16 * 2048 + 1:16 * 2048 + 6] = b"CD001"
    image[16 * 2048 + 80:16 * 2048 + 88] = iso9660.both(21)
    image[16 * 2048 + 156:16 * 2048 + 190] = record(b"\0", 18, 2048, 2)
    records = record(b"A;1", 19, 100) + record(b"B;1", 20, 100)
    image[18 * 2048:18 * 2048 + len(records)] = records
    return bytes(image)


def test_raw_writes_cover_the_patch_and_nothing_else(tmp_path):
    source, built = tmp_path / "a.iso", tmp_path / "b.iso"
    source.write_bytes(disc())
    files = {"/A": b"x" * 5000, "/B": b"y" * 10}  # A moves to the end, B stays
    iso9660.patch(source, built, files)
    writes = insert.iso_writes(source, files)
    original, patched = source.read_bytes(), bytearray(built.read_bytes())
    assert romdiff.check(original, bytes(patched), [], writes)[0] == []
    for offset in (16 * 2048 + 80, 16 * 2048, 19 * 2048):  # volume size, descriptor, the sector A left
        broken = bytearray(patched)
        broken[offset] ^= 1
        assert romdiff.check(original, bytes(broken), [], writes)[0], hex(offset)


def test_an_undrawn_texture_stops_the_build(tmp_path, monkeypatch):
    monkeypatch.setattr(gfx, "OUT", tmp_path)
    monkeypatch.setattr(gfx, "draw", lambda: None)
    with pytest.raises(ValueError, match="graphics"):
        gfx.redraw.__wrapped__()


def test_save_detail_is_measured_with_its_values():
    row = compose.executable_rows()[0x21c540]
    assert compose.width(compose.printed(row, 'Chapter %d, Episode %d: "%s"')) > compose.box(row)[0]
    built = compose.printed(row, row["en"])
    assert "Holy Tree" in built and max(map(compose.width, built.split("\n"))) <= compose.box(row)[0]


def test_every_printf_string_is_measured_with_values():
    rows = compose.executable_rows().values()
    assert {r["id"] for r in rows if compose.PRINTF.search(r["jp"])} == set(compose.PRINTED)


def test_replay_warning_is_measured_with_its_size():
    row = compose.executable_rows()[0x21de00]
    old = compose.printed(row, "Saving replay data needs at least %dKB")
    assert "320KB" in old and compose.width(old) > compose.box(row)[0]
    built = compose.printed(row, row["en"])
    assert max(map(compose.width, built.split("\n"))) <= compose.box(row)[0]


def test_build_and_check_import_without_the_skill(tmp_path):
    env = dict(os.environ, TRANSLATE_SKILL=str(tmp_path / "absent"))
    code = ("import sys; sys.path[:0] = ['tools', 'tools/debug']; "
            "import build, inserted, batches, marker, smoke, save, warp, viewer")
    subprocess.run([sys.executable, "-X", "utf8", "-c", code], cwd=ROOT, env=env, stdin=subprocess.DEVNULL, check=True)


def test_every_volume_byte_is_part_of_a_write(tmp_path):
    source = tmp_path / "a.iso"
    source.write_bytes(disc())
    image = bytearray(source.read_bytes())
    pack_into("<I", image, 16 * 2048 + 80, 20)
    assert romdiff.check(source.read_bytes(), bytes(image), [], insert.iso_writes(source, {}))[0]
