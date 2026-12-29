"""Phase 4 gate and synthetic negative cases that can run without a dump."""
import json
import subprocess
import sys
from pathlib import Path
from struct import pack

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from extract import check_other, collect, scripts
from insert import fixed, member
from paths import ROM, ROOT
from text_sources import Span, lua_spans, lua_text, mwm_spans, roundtrip, title_span


@pytest.mark.skipif(not ROM.is_file(), reason="no dump in rom/")
def test_original_coverage():
    subprocess.run([sys.executable, "-X", "utf8", "tools/extract.py", "--check"],
                   cwd=ROOT, check=True)


def mwm(offset=4, flags=0):
    return (pack("<4s4I", b"MWMS", 65536, 20, 3, 16)
            + pack("<4I", 11, flags, 4, 0)
            + pack("<4I", 18, flags, 0, 0)
            + pack("<4I", 33, flags, 2, offset)
            + "　桜 ".encode("utf-16le"))


def test_sparse_mwm_empty_alias_and_dlc():
    data = mwm(flags=7)
    spans = list(mwm_spans(data, 7))
    assert [s.message for s in spans] == [11, 18, 33]
    assert spans[0].offset == spans[1].offset == 68
    assert [roundtrip(data[s.offset:s.offset + s.size], "utf-16le")
            for s in spans] == ["　桜", "", " "]
    with pytest.raises(ValueError):
        list(mwm_spans(data))
    for invalid in [mwm(2), mwm(6), mwm() + b"\0", mwm()[:-1]]:
        with pytest.raises(ValueError):
            list(mwm_spans(invalid))


def lua_string(text):
    payload = text.encode() + b"\0"
    return pack("<I", len(payload)) + payload


def prototype(text, child=b""):
    return (bytes(20) + pack("<I", 4) + b"\0\1\1\3" + bytes(8) + b"\4" + lua_string(text)
            + pack("<I", int(bool(child))) + child + bytes(4)
            + pack("<I", 1) + lua_string("local") + bytes(8) + bytes(4))


def test_nested_lua_and_punctuation():
    data = bytes.fromhex("1b4c75615100010404040800") + prototype("func", prototype("[TALK ???]!"))
    values = [roundtrip(data[s.offset:s.offset + s.size]) for s in lua_spans(data)]
    assert values == ["func", "[TALK ???]!"]
    assert list(filter(lua_text, values)) == ["[TALK ???]!"]
    assert lua_text("[TALK ???]……")
    span = list(lua_spans(data))[1]
    row = dict(offset=span.offset, size=span.size, jp=values[1])
    assert member(data, [(row, "A much longer line!")], 0) == (
        data[:12] + prototype("func", prototype("A much longer line!")))
    for invalid in [data[:-1], data + b"\0", data.replace(b"func\0", b"func!")]:
        with pytest.raises(ValueError):
            list(lua_spans(invalid))


def test_message_resize_and_fixed_slots():
    edits = [({"message": n}, text) for n, text in [(11, "Bigger"), (18, ""), (33, "z")]]
    out = member(mwm(flags=7), edits, 7)
    a, b, c = mwm_spans(out, 7)
    assert a.offset == b.offset and c.offset == a.offset + 12
    assert out[a.offset:] == "Biggerz".encode("utf-16le")
    row = dict(offset=1, max=3, source="EBOOT.ELF", id="test")
    assert fixed(b"!abc\0!", [(row, "x")]) == b"!x\0\0\0!"
    with pytest.raises(ValueError, match="slot"):
        fixed(b"!abc\0!", [(row, "abcd")])


def test_sfo_outer_offsets_and_capacity():
    sfo = (pack("<4s4I", b"\0PSF", 257, 36, 44, 1)
           + pack("<HHIII", 0, 0x204, 4, 8, 0) + b"TITLE\0\0\0" + "桜".encode() + bytes(5))
    pbp = pack("<4sIII", b"\0PBP", 0, 40, 40 + len(sfo)) + bytes(24) + sfo
    assert title_span(sfo) == Span(44, 3, (32,), capacity=7)
    assert title_span(pbp) == Span(84, 3, (72,), capacity=7)
    with pytest.raises(ValueError):
        title_span(pbp[:-1])


@pytest.mark.parametrize("encoding", ["utf-8", "utf-16le"])
def test_whitespace_markup_and_unexpected_ranges(encoding):
    text = "　[TALK　未来戦士隊員]……\n[PAGE] "
    assert roundtrip(text.encode(encoding), encoding) == text
    with pytest.raises(ValueError):
        check_other("obj.bin", b"\xff" + "かなカナだ".encode(encoding) + b"\x01")


def test_dump_preserves_edits_and_check_rejects_stale_rows(tmp_path):
    data = mwm()
    rows = [("disc", "msg/shop.mwm", s, data[s.offset:s.offset + s.size].decode("utf-16le"))
            for s in mwm_spans(data)]
    blocks = collect(rows, "en")
    assert blocks["disc/msg.json"][1]["status"] == "data"
    with pytest.raises(FileNotFoundError):
        scripts(tmp_path, blocks, "en", check=True)
    scripts(tmp_path, blocks, "en", check=False)
    path = tmp_path / "disc/msg.json"
    saved = json.loads(path.read_text("utf-8"))
    saved[0]["en"] = " Sakura"
    path.write_text(json.dumps(saved), "utf-8")
    scripts(tmp_path, blocks, "en", check=False)
    assert json.loads(path.read_text("utf-8")) == saved
    for key in ("jp", "offset", "ptr", "id"):
        bad = [dict(saved[0], **{key: None}), *saved[1:]]
        path.write_text(json.dumps(bad), "utf-8")
        with pytest.raises(ValueError, match=key):
            scripts(tmp_path, blocks, "en", check=True)
    path.write_text(json.dumps(saved[1:]), "utf-8")
    with pytest.raises(ValueError, match="row count"):
        scripts(tmp_path, blocks, "en", check=True)
