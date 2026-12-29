"""Unit tests for tools/debug/save.py checksum and SAVE.DAT editor."""
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools/debug"))
import save as savemod  # noqa: E402


def _make_synthetic_save() -> bytes:
    buf = bytearray(savemod.SAVE_SIZE)
    struct.pack_into("<4sII", buf, 8, savemod.SAVE_MAGIC, savemod.SAVE_VERSION, savemod.SAVE_SIZE)
    for s in range(savemod.MAX_ITEM_SLOTS):
        struct.pack_into("<III", buf, savemod.OFF_ITEMS + s * 12, 0xFFFFFFFF, 0xFFFFFFFF, 0)
    return bytes(savemod.fix_checksum(buf))


def test_checksum_roundtrip_and_corruption():
    raw = _make_synthetic_save()
    ok, _ = savemod.verify_save_bytes(raw)
    assert ok
    bad = bytearray(raw)
    bad[0x100] ^= 1
    ok2, msg2 = savemod.verify_save_bytes(bytes(bad))
    assert not ok2 and "checksum mismatch" in msg2


def test_edit_save_fields():
    raw = _make_synthetic_save()
    edited = savemod.edit_save_bytes(
        raw,
        money=123456,
        level=77,
        hp=4444,
        stats=321,
        party=[0, 1, 2, 3],
        bench=[4, 5],
        all_maps=True,
        unlock_missions=True,
        clear_main=5,
        items=[(0, 7, 12)],
    )
    ok, msg = savemod.verify_save_bytes(edited)
    assert ok, msg
    assert struct.unpack_from("<I", edited, savemod.OFF_MONEY)[0] == 123456
    lv, hp, mhp = struct.unpack_from("<HHH", edited, savemod.OFF_CHARS + 8)
    assert (lv, hp, mhp) == (77, 4444, 4444)
    assert struct.unpack_from("<4II", edited, savemod.OFF_ACTIVE_IDS) == (0, 1, 2, 3, 4)
    assert struct.unpack_from("<II", edited, savemod.OFF_BENCH_IDS) == (4, 5)
    assert struct.unpack_from("<I", edited, savemod.OFF_BENCH_CNT)[0] == 2
    assert edited[savemod.OFF_MAP_FLAGS] & 0x07 == 0x07
    assert edited[savemod.OFF_MAIN_MISSIONS + 4] & 0x08 == 0x08
    assert struct.unpack_from("<III", edited, savemod.OFF_ITEMS) == (0, 7, 12)
