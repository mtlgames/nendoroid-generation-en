r"""Turn a translator's plain line into the string the game draws, and back.

Translators write one line of prose per unique source string. This module adds what the game needs around it: the
[TALK name] tag with the English nameplate, the pixel wrap for the window, a trailing line break or [PAGE], and the
leading spaces that centre a title card. Repeated source strings share one translation ("twins").

    body(row)            the Japanese a translator sees
    build(row, text)     the stored English (`\n` in text is a forced break; other breaks are made here)
    plain(row, stored)   the prose again, for reviewers and fixes
"""
import json
import re
from functools import lru_cache

import font
import windows
from marker import excluded
from relocate import PINNED
from paths import ROOT

SCRIPT = ROOT / "script"
SPEAKERS = ROOT / "tbl/speakers.tsv"
TALK = re.compile(r"\[(TALK(?:_[LR])?)(?:[ 　]([^\]]*))?\]")
TOKEN = re.compile(r"\[[^\]\n]*\]")
TAIL = re.compile(r"(?:[\n 　]*\[PAGE\])?\n*\Z")
CENTRED = re.compile(r"(\n*)[ 　]{4,}")
# Rows allowed more room than their box, {id: (px, lines)}: the layout hook (tools/fit_hook.py) squeezes them in the
# skill list, the battle result, the mission details and the song list. One copyright line takes two lines, which the
# staff roll draws and spaces correctly.
ROOMIER = {
    # The chosen song on the dance panel: one line when it fits squeezed to 0.8, else two lines raised 8 px.
    "m2742b3c6_150": (290, 1), "m1db09151_150": (290, 1),
    "madfc2c77_150": (280, 2),"madfc2c77_160": (200, 2), "mc412a28f_150": (280, 2), "mc412a28f_160": (200, 2),
    # "Dance Song 180 BPM" in the song list: one line as in the original, squeezed to 0.87
    **{f"{table}_{row}0": (200, 1) for table in ("madfc2c77", "mc412a28f") for row in "abcde"},
    "mf423b4dd_1e0": (220, 1),"mff3a8f60_540": (283, 1), "mf8c3e138_20": (218, 1),
    "m49152664_1e0": (229, 1), "m49152664_e0": (233, 1), "m49152664_f0": (224, 1), "m90740923_3c0": (560, 2),
    "m90740923_3e0": (560, 3),  # "Produced by", a blank line and the company, the original's own three lines
    # The rest were seen on the built disc with tools/debug/windows_probe.py and screenshots (docs/re/text.md 4e).
    # "Black★Rock Shooter": right-aligned at x 478 in the battle HUD, left edge 333; inside the member list and plate.
    "m5d007e13_20": (192, 1),
    # Button captions before the next icon: "Switch" (character page, x 361), "Rotate" (equipment x 245, shop x 221),
    # "Skills" (skill tab), "Status" (member list), "Details" (shop, x 310).
    "mff3a8f60_40": (60, 1), "mff3a8f60_2c0": (63, 1), "mff3a8f60_2f0": (47, 1), "mb2cffb7d_250": (60, 1),
    "mc3f5d4d5_90": (63, 1), "mc3f5d4d5_a0": (63, 1),
    "mff3a8f60_400": (60, 1),  # "x0(1)" in the gear panel on the equipment page, x 343
    "mff3a8f60_580": (98, 1),  # "Gear Skills" button caption, x 227, clear of the next icon
    # The game menu in the character's room is centred on x 105 and about 150 px wide, not the 100 px of `room`.
    "mb2cffb7d_f0": (111, 1), "mb2cffb7d_100": (107, 1),
    # The shop's price is the original's own string, right-aligned at x 254: "12000G" starts at x 203, and the layout
    # hook ends the item names at x 201.
    "mc3f5d4d5_1c0": (98, 1),
}
# Rows over their box that nobody has seen drawn, {id: (px, lines, why)}: lint allows the width, so the check can run,
# and names each one on every run. Phase 8 or a PSP has to show them; neither width is a measurement.
UNVERIFIED = {
    "mb2cffb7d_140": (120, 1, '"Which mode?" is a locked minigame\'s menu; its layout is not known'),
    "pdb44abe0_158": (336, 1, "the download content's XMB title (PARAM.PBP) is drawn by the PSP's firmware"),
}
# Every string the executable builds with printf. Per conversion: a number (the digits a %d can show), a string (the
# value its caller always passes), or the file offsets (first, last) of the EBOOT rows a %s can name. The values come
# from the callers (docs/re/text.md 4f).
TITLES, PEOPLE, GAME = (0x21c598, 0x21c888), (0x21c948, 0x21cae0), (0x20ea74, 0x20ea74)
PRINTED = {
    # KB short of saving or installing; the install takes about 292 MB, so six digits.
    "e50035e6e_20d2d8": (6,), "e50035e6e_20d4b0": (6,),
    "e50035e6e_20dca8": (GAME,), "e50035e6e_21c4d4": (GAME,),
    "e50035e6e_21b934": (3,), "e50035e6e_21c068": (3,),  # MB the data install needs
    "e50035e6e_21b9b4": ("4",),  # minutes
    # KB the save-data warnings ask for
    "e50035e6e_21d068": ("320",), "e50035e6e_21d18c": ("320",), "e50035e6e_21d948": ("320",),
    "e50035e6e_21da34": ("320",), "e50035e6e_21de00": ("320",), "e50035e6e_21d554": ("352",),
    # chapter line or "Completed Scenario Data", hours, minutes, money, character, level
    "e50035e6e_21c504": (((0x21c540, 0x21c540), (0x21c89c, 0x21c89c)), 3, 2, 7, PEOPLE, 2),
    "e50035e6e_21c540": (1, 2, TITLES),
    # song, stage, character, score
    "e50035e6e_21c55c": ((0x21cb54, 0x21cc28), (0x21ccd4, 0x21cd28), PEOPLE, 6),
}
PRINTF = re.compile(r"%[-+ 0#]*\d*(?:\.\d+)?[cdiouxXeEfgGs]")
# Digits each number can show; three where nothing is listed.
DIGITS = {
    "MONEY": 7, "REWARD_MONEY": 7, "HOUR": 2, "MINUTE": 2, "SCORE": 6, "EXP": 5, "CHAPTER_NO": 1, "PARTY_MIN": 1,
    "PARTY_MAX": 1, "LV": 2, "LEVEL": 2, "ITEM_NUM": 2, "EQ_NUM": 1, "HP_BEFORE": 4, "HP_AFTER": 4,
    "NOW_NUM": 1, "TARGET_NUM": 1,  # no mission asks for more than 8 (docs/re/text.md)
}
GEAR = tuple((table, None) for table in ("accessory", "body", "leg", "hair", "martialarts", "gun", "rod", "sword", "pole"))
ITEMS = (("item", None), *GEAR)
CHARACTERS = (("character", None),)
# Message tables that fill each name variable, with the message numbers when only some of them can appear.
NAMES = {
    "CHARA_NAME": CHARACTERS, "CHARACTER": CHARACTERS, "CHARA": CHARACTERS, "ITEM_NAME": ITEMS, "TREASURE_NAME": ITEMS,
    "SKILL_NAME": tuple((f"skill_{kind}", range(0, 1000, 2)) for kind in (
        "gun", "martialarts", "performer", "pole", "rod", "special", "sword", "union")),
    "PACK_NAME": (("dlc", range(11, 33, 2)),), "STAGE_NAME": (("mapstage", None),), "BGM_NAME": (("bgm", None),),
    "TALENT_NAME": (("talent", range(23)),), "PRESENT": (("present", None), *ITEMS),
    # The mission tables ask for items 42-54 and for monsters and people of the free maps (docs/re/text.md).
    "TARGET_NAME": (("item", range(42, 55)), ("enemy", range(8, 11)), ("enemy", range(18, 31)), ("enemy", range(43, 47))),
}
GOODS = 90  # the shop's drawn "[STR GOODS]" is a price or a count, not a name


def reading_order(rows):
    """Rows of one script archive in the order a player meets them: each talk_NN after the room that starts it."""
    names = []
    for r in rows:
        name = r["source"].split("::")[-1]
        if name not in names:
            names.append(name)
    table = order_table()
    names.sort(key=lambda n: table.get(n, (10 ** 6, 0)))
    place = {n: i for i, n in enumerate(names)}
    return sorted(rows, key=lambda r: place[r["source"].split("::")[-1]])


@lru_cache(None)
def order_table():
    path = ROOT / "tbl/story_order.tsv"
    if not path.exists():
        return {}
    lines = path.read_text("utf-8").splitlines()
    return {line: (i, 0) for i, line in enumerate(lines) if line and not line.startswith("#")}


def blocks():
    """(path, raw rows as stored in the file) in story order: main story, hub, side missions, DLC, then the tables."""
    def rank(path):
        name = path.relative_to(SCRIPT).as_posix()
        for i, part in enumerate(("main_scenario", "/normal/", "sub_mission", "dlc/")):
            if part in name:
                return i, name
        return 9, name
    for path in sorted(SCRIPT.rglob("*.json"), key=rank):
        yield path, json.loads(path.read_text("utf-8"))


def unit(row):
    """Rows with equal units share one translation."""
    return ("lbn" if row["source"].endswith(".lbn") else windows.group(row)), row["jp"]


@lru_cache(None)
def speakers():
    lines = SPEAKERS.read_text("utf-8").splitlines()
    return dict(line.split("\t")[:2] for line in lines if line and not line.startswith("#"))


def speaker(row):
    jp = row["speaker"]
    return speakers()[jp] if jp else ""


def tag(row):
    """The exact English [TALK ..] prefix of a row, "" when it has none."""
    m = TALK.match(row["jp"])
    if not m:
        return ""
    if m[2] is None:
        return "[TALK]"
    return f"[{m[1]} {speaker(row)}]"


def body(row):
    jp = row["jp"]
    if m := TALK.match(jp):
        jp = jp[m.end():]
    jp = jp[:TAIL.search(jp).start()]
    if m := CENTRED.match(jp):
        jp = jp[m.end():]
    return jp


@lru_cache(None)
def widths():
    return font.widths()


@lru_cache(None)
def limits():
    return windows.limits()


@lru_cache(None)
def tables():
    """{message table: [(message number, Japanese, English)]} of every table that fills a variable."""
    wanted = {table for sources in NAMES.values() for table, _ in sources}
    out = {}
    for _, rows in blocks():
        for row in rows:
            name = row["source"].rsplit("/", 1)[-1]
            if name.endswith(".mwm") and (table := name[4:-7]) in wanted and not skip(row):
                out.setdefault(table, []).append((row["message"], row["jp"], row["en"]))
    return out


@lru_cache(None)
def widest(variable):
    """The widest English name a variable can draw, from the tables that fill it."""
    return max(width(line) for table, numbers in NAMES[variable] for number, jp, en in tables()[table]
               if numbers is None or number in numbers for line in (en or jp).split("\n"))


def variable(token):
    """ITEM_NAME for [STR ITEM_NAME_2], CHARA for [STR chara1]."""
    return re.sub(r"_?\d+$", "", token[1:-1].split(" ")[-1].upper())


def token_width(token):
    name = token[1:-1].split(" ")[-1].upper()
    if token.startswith("[CODE"):
        return 16
    if token.startswith(("[STR", "[NUM")):
        if variable(token) in NAMES:
            return widest(variable(token))
        if name == "GOODS":
            return GOODS
        return DIGITS.get(name, 3) * widths()["0"]
    return 0


def width(line):
    """Advance of one line in font units: tokens count as the widest value they draw, unknown characters as a cell."""
    w = widths()
    return sum(map(token_width, TOKEN.findall(line))) + sum(w.get(c, 16) for c in TOKEN.sub("", line))


@lru_cache(None)
def executable_rows():
    """{file offset: row} of the executable's strings."""
    return {r["offset"]: r for _, rows in blocks() for r in rows if r["source"] == "EBOOT.ELF"}


def printed(row, stored):
    """A printf string as it can be at its longest: each %d with its caller's value or the widest digit, each %s with
    the longest English it can name (itself expanded). None for a string that isn't built this way."""
    if row["id"] not in PRINTED:
        return None
    digit = max("0123456789", key=widths().__getitem__)
    fills = iter(PRINTED[row["id"]])

    def fill(match):
        what = next(fills)
        if isinstance(what, int):
            return digit * what
        if isinstance(what, str):
            return what
        ranges = what if isinstance(what[0], tuple) else (what,)
        found = [r for offset, r in executable_rows().items() for a, b in ranges if a <= offset <= b]
        texts = [printed(r, r["en"] or r["jp"]) or r["en"] or r["jp"] for r in found]
        return max(texts, key=lambda t: (t.count("\n"), max(map(width, t.split("\n")))))

    return PRINTF.sub(fill, stored)


def box(row):
    """(widest line, lines) for the English of a row: the tightest measured window that shows it, or the measured
    exception in ROOMIER (or the unverified one in UNVERIFIED). The length of the Japanese is no limit: some windows scale or hold narrower fields."""
    sizes = [limits()[g] for g in windows.groups(row) if g != "speaker"]
    wide, high = min(s[0] for s in sizes), sizes[0][1]
    more = ROOMIER.get(row["id"]) or UNVERIFIED.get(row["id"], (0, 0))
    return max(wide, more[0]), max(high, more[1])


def _fill(words, limit):
    lines, cur = [], ""
    for word in words:
        trial = f"{cur} {word}" if cur else word
        if cur and width(trial) > limit:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    return lines + [cur]


def _words(text):
    """Split at spaces that aren't inside a [CODE arg] token."""
    return re.findall(r"(?:\[[^\]\n]*\]|[^\s\[]|\[)+", text)


def wrap(text, limit):
    """Greedy lines; when that leaves an orphan, the narrowest fill with the same number of lines."""
    words = _words(text)
    if not words:
        return text
    lines = _fill(words, limit)
    if len(lines) > 1 and width(lines[-1]) < limit * 0.3:
        low, high = limit // 2, limit
        while low < high:
            mid = (low + high) // 2
            if len(_fill(words, mid)) <= len(lines):
                high = mid
            else:
                low = mid + 1
        lines = _fill(words, low)
    return "\n".join(lines)


def build(row, text):
    text = text.strip(" ")
    if m := TALK.match(text):  # already tagged: the tag is rebuilt from the table
        text = text[m.end():]
    text = text.replace("\\n", "\n")
    jp = row["jp"]
    rest = jp[m.end():] if (m := TALK.match(jp)) else jp
    tail = TAIL.search(rest)[0].replace(" ", "").replace("\u3000", "")
    if text.endswith("[PAGE]"):
        text = text[:-6]
    text = text.strip("\n")
    wide, high = box(row)
    if centred := CENTRED.match(rest):
        first, *more = text.split("\n")
        across = max(map(width, more)) if more else wide  # a credit's first line is centred over the ones below it
        pad = " " * max(0, int((across - width(first)) / 2 // widths()[" "]))
        return tag(row) + centred[1] + pad + text + tail
    if high > 1:
        text = "\n".join(wrap(part, wide) for part in text.split("\n"))
    if in_help_bar(row):
        text = text.replace("\n", " \n")
    if follows_help(row):
        text = "  " + text
    if bare(text) and not bare(body(row)):
        text += " "
    return tag(row) + text + tail


def in_help_bar(row):
    """The menus' bottom bar draws a text's lines end to end on one row, so each join keeps a space and the whole
    text has to fit the `help` width; a battle window shows the same text on separate lines."""
    return "help" in windows.groups(row)


def follows_help(row):
    """The help bar draws a union skill's members after its help, one blank too early, so this text starts with two."""
    return windows.group(row) == "partners"


def bare(text):
    """Only variables. The game hangs when the shop's "[STR ITEM_NUM]コ" becomes that (docs/re/text.md); a space is
    enough to prevent it, so build() adds one wherever the Japanese had text of its own."""
    return bool(TOKEN.search(text)) and not TOKEN.sub("", text)


def plain(row, stored):
    r"""Prose with only the forced breaks left, as `\n`."""
    text = stored[len(tag(row)):] if stored.startswith(tag(row)) else stored
    text = text[:TAIL.search(text).start()].strip("\n").replace(" \n", "\n")
    if CENTRED.match(body_raw(row)) or bare(text.strip(" ")) or follows_help(row):
        text = text.strip(" ")
    joined = text.replace("\n", " ")
    return joined if build(row, joined) == stored else text.replace("\n", "\\n")


def body_raw(row):
    jp = row["jp"]
    return jp[m.end():] if (m := TALK.match(jp)) else jp


def skip(row):
    """Developer placeholders: they keep the Japanese (docs/re/marker.md)."""
    return excluded(row)
