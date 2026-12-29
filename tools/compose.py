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
from paths import ROOT

SCRIPT = ROOT / "script"
SPEAKERS = ROOT / "tbl/speakers.tsv"
TALK = re.compile(r"\[(TALK(?:_[LR])?)(?:[ 　]([^\]]*))?\]")
TOKEN = re.compile(r"\[[^\]\n]*\]")
TAIL = re.compile(r"(?:[\n 　]*\[PAGE\])?\n*\Z")
CENTRED = re.compile(r"(\n*)[ 　]{4,}")
# Rows whose address is also built in code (HI16/LO16): they stay in their original slot, so bytes count.
PINNED = {0x21bc7c, 0x21bcf0, 0x21bd28, 0x21bfe4, 0x21bfac, 0x21c754, 0x21c740, 0x21c720}
# Rows allowed more room than their box, {id: (px, lines)}: Jeweled Sword Zelretch is kept in full and phase 7 draws it
# squeezed (docs/polish.md); one copyright line takes two lines, which the staff roll draws and spaces correctly.
ROOMIER = {"mf423b4dd_1e0": (220, 1), "m90740923_3c0": (560, 2)}
# Widest value each variable can draw, in font units.
VARIABLES = {
    "CHARA_NAME": 184, "CHARACTER": 184, "CHARA": 184, "ITEM_NAME": 170, "TREASURE_NAME": 170, "GOODS": 90,
    "SKILL_NAME": 190, "PACK_NAME": 232, "STAGE_NAME": 160, "BGM_NAME": 176, "TALENT_NAME": 144, "TARGET_NAME": 170,
    "MONEY": 84, "REWARD_MONEY": 84, "HOUR": 24, "MINUTE": 24, "PRESENT": 180, "SCORE": 72, "EXP": 60, "CHAPTER_NO": 12,
    "PARTY_MIN": 12, "PARTY_MAX": 12, "LV": 24, "LEVEL": 24, "ITEM_NUM": 22, "EQ_NUM": 12, "NOW_NUM": 24, "TARGET_NUM": 24,
}
# The longest Japanese character name is wider than any English one, so a label that fitted it has room to spare.
JP_CHARA = 203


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


def token_width(token):
    name = token[1:-1].split(" ")[-1]
    if token.startswith("[CODE"):
        return 16
    if token.startswith("[STR"):
        return VARIABLES.get(re.sub(r"_?\d+$", "", name).upper(), 100)
    if token.startswith("[NUM"):
        return VARIABLES.get(name.upper(), 36)
    return 0


def width(line):
    """Advance of one line in font units: tokens count as the widest value they draw, unknown characters as a cell."""
    w = widths()
    return sum(map(token_width, TOKEN.findall(line))) + sum(w.get(c, 16) for c in TOKEN.sub("", line))


def jp_width(line):
    """Width of the original line. Kana and kanji advance by 16 less a small trim; 15 is close enough for a floor."""
    w = widths()
    tokens = sum(JP_CHARA if "[STR CHARA" in t else token_width(t) for t in TOKEN.findall(line))
    return tokens + sum(w.get(c, 15) for c in TOKEN.sub("", line))


def box(row):
    """(widest line, lines) for the English of a row: the tightest window that shows it. A one-line label may be as
    wide as the Japanese it replaces, which the original game already draws there."""
    sizes = [limits()[g] for g in windows.groups(row) if g != "speaker"]
    wide, high = min(s[0] for s in sizes), sizes[0][1]
    if high == 1:
        wide = max(wide, max(jp_width(line) for line in body(row).split("\n")))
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
