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
import batches
import compose
import gfx
import patches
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


def test_variables_are_as_wide_as_their_widest_english_name():
    names = [r["en"].strip("\n") for r in rows().values() if "/msg_skill_" in r["source"] or "/msg_item_" in r["source"]]
    assert "Jeweled Sword Zelretch" in names
    assert compose.token_width("[STR SKILL_NAME]") >= compose.width("Jeweled Sword Zelretch")
    assert compose.token_width("[STR TALENT_NAME]") >= compose.width("Assistant's Analysis")
    assert compose.token_width("[STR CHARACTER]") >= compose.width("Black★Rock Shooter")
    assert compose.token_width("[NUM LEVEL]") == 2 * compose.width("0")


def test_skill_level_message_fits_the_result_window():
    row = rows()["mf8c3e138_50"]
    assert compose.box(row)[0] == compose.limits()["result"][0]  # no allowance for the Japanese or a squeezed list
    line = row["en"].strip("\n").replace("[STR SKILL_NAME]", "Jeweled Sword Zelretch").replace("[NUM LEVEL]", "24")
    assert "[" not in line and compose.width(line) <= compose.box(row)[0]


def test_talent_row_fits_the_character_panel():
    row = rows()["mff3a8f60_180"]
    assert compose.box(row)[0] == compose.limits()["trait"][0]
    line = compose.TOKEN.sub("", row["en"].strip("\n").replace("[STR TALENT_NAME]", "Assistant's Analysis"))
    assert "Assistant's Analysis" in line and compose.width(line) <= compose.box(row)[0]


def test_nameplates_are_checked_for_width_and_names():
    units, _, _ = batches.load()
    terms = [(["中佐"], ["Lieutenant Colonel"], [])]
    assert batches.speaker_problems({"中佐": "Lieutenant Colonel"}, units, terms) == []
    problems = "\n".join(batches.speaker_problems({"中佐": "Lt. Colonel", "凛": "W" * 40}, units, terms))
    assert "glossary has 中佐 -> Lieutenant Colonel" in problems
    assert "calls 中佐 Lieutenant Colonel" in problems
    assert "px over the" in problems


def test_each_name_keeps_its_own_honorific():
    row = rows()["l32d3fcab_5809"]  # イセコッツ様 and ネガクライ様 in one line
    terms = batches.glossary()

    def honorifics(isekotts, negakurai):
        text = (f"Then {isekotts} could zoom past the [COL SYS_NAM]Four Heavenly Kings[COL SYS_DEF] and be "
                f"{negakurai} right hand! It's no DREAM!")
        return [p for p in batches.problems(row, compose.build(row, text), terms) if "honorific" in p]

    one, two = "[COL SYS_CHR]Isekotts[COL SYS_DEF]", "[COL SYS_CHR]Negakurai[COL SYS_DEF]"
    assert honorifics(f"{one}-sama", f"{two}-sama's") == []
    assert honorifics(f"the great {one}", f"{two}-sama's") == ["honorific イセコッツ様 needs Isekotts-sama"]
    assert honorifics(f"{one}-sama", f"{two}'s") == ["honorific ネガクライ様 needs Negakurai-sama"]
    # The longer name wins, and a glossary term that ends like an honorific isn't one.
    names = [(["凛"], ["Rin"], []), (["遠坂凛"], ["Rin Tohsaka"], []), (["お嬢"], ["Miss"], []), (["お嬢様"], ["Young Lady"], [])]
    assert batches.honorific_problems("遠坂凛さん", "Rin Tohsaka-san", names) == []
    assert batches.honorific_problems("お嬢様", "Young Lady", names) == []


def test_a_changed_line_is_not_a_fixed_line():
    assert review.state("a", "a", None) == "unchanged"
    assert "not confirmed" in review.state("a", "b", None)
    assert "not confirmed" in review.state("a", "c", ("ok", "b", ""))  # the ok was about older English
    assert "rejected" in review.state("a", "b", ("issue", "b", "lost the thank-you"))
    assert review.state("a", "b", ("ok", "b", "")) == ""


def test_code_edits_check_the_original_word():
    elf = bytearray(patches.ELF_HEADER + 0x10)
    elf[patches.ELF_HEADER + 4:patches.ELF_HEADER + 8] = pack("<I", 0x34040006)
    edits = {4: (0x34040006, 0x34040005)}
    done = patches.apply(elf, edits)
    assert unpack_from("<I", done, patches.ELF_HEADER + 4)[0] == 0x34040005 and len(done) == len(elf)
    with pytest.raises(ValueError):
        patches.apply(done, edits)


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
