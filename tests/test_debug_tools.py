"""Unit tests for Phase 2 debug tools (warp.py scene list & viewer.py parsers/chunking)."""
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools/debug"))
import viewer  # noqa: E402
import warp  # noqa: E402


def test_scenes_tsv_valid():
    rows = warp.read_scenes(ROOT / "tools/debug/scenes.tsv")
    assert len(rows) >= 25
    names = [r[0] for r in rows]
    assert len(names) == len(set(names)), "duplicate scene names in scenes.tsv"
    for name, kind, proof, frames, _arg in rows:
        assert proof in warp.G, f"{name}: unknown proof_phase {proof!r}"
        assert frames > 0


def test_viewer_mwm_parser():
    s0 = "Hello".encode("utf-16le")
    s1 = "World!".encode("utf-16le")
    hdr = struct.pack("<4sIIII", b"MWMS", 0x00010000, 0x14, 2, 0x10)
    tbl = struct.pack("<IIII", 10, 0, len(s0), 0) + struct.pack("<IIII", 25, 0, len(s1), len(s0))
    parsed = viewer.parse_mwm(hdr + tbl + s0 + s1)
    assert parsed == {10: "Hello", 25: "World!"}


def test_viewer_batch_chunking():
    items = [(f"id_{i}", "A" * 500) for i in range(10)]
    batches = viewer.chunk_batches(items, raw=False)
    assert len(batches) >= 3
    for b in batches:
        combined = "[PAGE]".join(t for _, t in b)
        assert len(combined.encode("utf-8")) + 1 < 2048
    assert sum(len(b) for b in batches) == 10
