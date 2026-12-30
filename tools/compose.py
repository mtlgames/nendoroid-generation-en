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
    "mf423b4dd_1e0": (220, 1), "mff3a8f60_540": (283, 1), "mf8c3e138_20": (218, 1),
    "m49152664_1e0": (229, 1), "m49152664_e0": (233, 1), "m49152664_f0": (224, 1), "m90740923_3c0": (560, 2),
}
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
def widest(variable, english):
    """The widest name a variable can draw, English or Japanese, from the tables that fill it."""
    measure = width if english else jp_width
    return max(measure(line) for table, numbers in NAMES[variable] for number, jp, en in tables()[table]
               if numbers is None or number in numbers for line in ((en or jp) if english else jp).split("\n"))


def variable(token):
    """ITEM_NAME for [STR ITEM_NAME_2], CHARA for [STR chara1]."""
    return re.sub(r"_?\d+$", "", token[1:-1].split(" ")[-1].upper())


def draws_name(line):
    return any(variable(t) in NAMES for t in TOKEN.findall(line))


def token_width(token, english=True):
    name = token[1:-1].split(" ")[-1].upper()
    if token.startswith("[CODE"):
        return 16
    if token.startswith(("[STR", "[NUM")):
        if variable(token) in NAMES:
            return widest(variable(token), english)
        if name == "GOODS":
            return GOODS
        return DIGITS.get(name, 3) * widths()["0"]
    return 0


def width(line):
    """Advance of one line in font units: tokens count as the widest value they draw, unknown characters as a cell."""
    w = widths()
    return sum(map(token_width, TOKEN.findall(line))) + sum(w.get(c, 16) for c in TOKEN.sub("", line))


def jp_width(line):
    """Width of the original line with its widest Japanese values. Kana and kanji advance by 16 less a small trim; 15 is
    close enough for a floor."""
    w = widths()
    return sum(token_width(t, False) for t in TOKEN.findall(line)) + sum(w.get(c, 15) for c in TOKEN.sub("", line))


def box(row):
    """(widest line, lines) for the English of a row: the tightest window that shows it. A one-line label may be as
    wide as the Japanese it replaces, which the original game already draws there. A line with a name in it may not:
    nobody has seen the original draw its longest name."""
    sizes = [limits()[g] for g in windows.groups(row) if g != "speaker"]
    wide, high = min(s[0] for s in sizes), sizes[0][1]
    if high == 1:
        wide = max([wide, *(jp_width(line) for line in body(row).split("\n") if not draws_name(line))])
        high = max(high, body(row).count("\n") + 1)
    more = ROOMIER.get(row["id"], (0, 0))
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
    if bare(text) and not bare(body(row)):
        text += " "
    return tag(row) + text + tail


def in_help_bar(row):
    """The menus' bottom bar draws a text's lines end to end on one row, so each join keeps a space and the whole
    text has to fit the `help` width; a battle window shows the same text on separate lines."""
    return "help" in windows.groups(row)


def bare(text):
    """Only variables. The game hangs when the shop's "[STR ITEM_NUM]コ" becomes that (docs/re/text.md); a space is
    enough to prevent it, so build() adds one wherever the Japanese had text of its own."""
    return bool(TOKEN.search(text)) and not TOKEN.sub("", text)


def plain(row, stored):
    r"""Prose with only the forced breaks left, as `\n`."""
    text = stored[len(tag(row)):] if stored.startswith(tag(row)) else stored
    text = text[:TAIL.search(text).start()].strip("\n").replace(" \n", "\n")
    if CENTRED.match(body_raw(row)) or bare(text.strip(" ")):
        text = text.strip(" ")
    joined = text.replace("\n", " ")
    return joined if build(row, joined) == stored else text.replace("\n", "\\n")


def body_raw(row):
    jp = row["jp"]
    return jp[m.end():] if (m := TALK.match(jp)) else jp


def skip(row):
    """Developer placeholders: they keep the Japanese (docs/re/marker.md)."""
    return excluded(row)
