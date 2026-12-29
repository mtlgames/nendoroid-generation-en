"""The translation tools: the whole script against the glossary and boxes, and the pieces the game is picky about."""
import subprocess
import sys
from functools import lru_cache
from pathlib import Path
from struct import pack, unpack_from

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import ana
import compose
import gfx
import review


@lru_cache(None)
def rows():
    return {r["id"]: r for _, block in compose.blocks() for r in block}


def test_script_lint():
    p = subprocess.run([sys.executable, "-X", "utf8", "tools/batches.py", "lint"], cwd=ROOT, capture_output=True,
                       text=True, encoding="utf-8", stdin=subprocess.DEVNULL)
    assert p.returncode == 0, p.stdout[-2000:]


def test_message_is_never_only_a_variable():
    """The shop's buy list froze on one (docs/re/text.md)."""
    count = rows()["mc3f5d4d5_160"]
    assert count["jp"] == "[STR ITEM_NUM]コ"
    assert compose.build(count, "[STR ITEM_NUM]").strip("\n") == "[STR ITEM_NUM] "
    frozen = [r["id"] for r in rows().values() if r["en"] and compose.bare(r["en"]) and not compose.bare(r["jp"])]
    assert frozen == []


def test_help_bar_keeps_words_apart():
    row = next(r for r in rows().values() if compose.in_help_bar(r) and "\n" in r["jp"].strip("\n"))
    stored = compose.build(row, "Restores HP.\\nCures ailments.")
    assert "Restores HP. \nCures ailments." in stored
    assert compose.plain(row, stored) in ("Restores HP.\\nCures ailments.", "Restores HP. Cures ailments.")


def test_stored_lines_survive_a_review_fix():
    changed = [r["id"] for r in rows().values() if r["en"] and compose.build(r, compose.plain(r, r["en"])) != r["en"]]
    assert changed == []


def sprite(tex, rect, centre):
    x, y, w, h = rect
    return pack("<4I", tex, 0, 1, 1) + pack("<14f", x, y, x + w, y + h, *centre, 0, 0, w / 2, h / 2, *centre, 1, 1) + bytes(24)


def sheet(*sprites):
    """An .ana with one texture table entry at 0x1000 and the records from 0x40."""
    head = bytearray(0x40)
    head[8:12], head[0x20:0x24], head[0x30:0x34] = pack("<I", 0x40), pack("<I", 1), pack("<I", 0x1000)
    return bytearray(bytes(head) + b"".join(sprites))


def test_moving_and_hiding_sprites():
    data = sheet(sprite(0, (0, 0, 40, 20), (10, 5)), sprite(0, (50, 0, 20, 20), (90, 5)))
    assert [s[2:4] for s in ana.sprites(bytes(data))] == [((0, 0, 40, 20), (10, 5)), ((50, 0, 20, 20), (90, 5))]
    left = gfx.move_sprites(data, 0x1000, [((0, 0, 40, 20), (0, 0, 60, 20), (4, 0), None),
                                           ((50, 0, 20, 20), None, (0, 0), None),
                                           ((99, 0, 20, 20), None, (0, 0), None)])
    first, second = ana.sprites(bytes(data))
    assert first[2:] == ((0, 0, 60, 20), (14, 5), (1, 1))
    assert unpack_from("<2f", data, first[0] + 0x10) == (14, 5)
    assert second[4] == (0, 0)
    assert [r[0] for r in left] == [(99, 0, 20, 20)]  # another copy of the texture has that one


def test_sprite_edit_needs_a_sprite():
    with pytest.raises(ValueError):
        ana.edit(sheet(sprite(0, (0, 0, 40, 20), (10, 5))), 0, [((1, 1, 4, 4), None, (0, 0), None)])


def test_reviewed_text_is_read_back():
    pairs = "## menu\n>> m00000001_10 | menu | はい\n   Yes\n>> m00000001_20 | menu | いいえ\n   No\n## END - 2 entries\n"
    assert review.reviewed(pairs) == {"m00000001_10": "Yes", "m00000001_20": "No"}
