"""Map source records to the layouts used by the game, independently of file order."""
from pathlib import Path
from struct import iter_unpack

from paths import ROOT

BOXES = ROOT / "docs/boxes.tsv"


def limits():
    result = {}
    for line in BOXES.read_text("utf-8").splitlines():
        if not line or line.startswith("#"):
            continue
        key, kind, width, shot, note = line.split("\t")
        lines = int(note.split()[0])
        if kind != "px" or key in result or min(lines, int(width)) <= 0 or not shot:
            raise ValueError(line)
        result[key] = int(width), lines
    return result


def font(data):
    w = {chr(code): 16 - left - right for _, _, code, left, right
         in iter_unpack("<IIHBB", data[24:])}
    w.update({" ": 8, "\u3000": 16})
    if data[:4] != b"FTLO" or not all(0 < w[chr(i)] <= 16 for i in range(32, 127)):
        raise ValueError("incomplete font")
    return w


def group(row):
    jp = row["jp"]
    name = Path(row["source"]).name
    if name.startswith("PARAM."):
        return "title"
    if name == "EBOOT.ELF":
        address = row["offset"] - 0xa0
        if address == 0x20e9d4:
            return "title"
        if 0x21c2d8 <= address <= 0x21cc88:
            if address < 0x21c434:
                return "save-label"
            return "save-detail" if address < 0x21c4f8 else "save-value"
        return "firmware"
    if name.endswith(".lbn"):
        if jp in ("はい", "いいえ", "セーブ", "ロード", "やめる", "なし"):
            return "choice"
        if jp.startswith("[TALK_L "):
            return "talk-left"
        if jp.startswith("[TALK_R "):
            return "talk-right"
        if row["speaker"]:
            return "talk"
        if jp.endswith(("か？", "か?")) and "[TALK" not in jp:
            return "prompt"
        return "narration"
    n = row["message"]
    key = name[4:-7]  # msg_<table>_NN.mwm
    if key.startswith("staffroll"):
        return "credits"
    if key.startswith("battlechara"):
        return "battle-quote"
    if key.startswith("ndchdialog"):
        return "room-talk"
    if key == "item_exp":
        return "skill-info"  # a battle's item list has the skill list's help box
    if key.endswith("_exp"):
        return "help"
    if key in ("accessory", "body", "leg", "hair", "martialarts", "gun", "rod", "sword", "pole"):
        return "gear"
    if key == "equip_skill":
        return "help" if n % 2 or n == 374 else "effect"
    if key.startswith("skill_"):
        return "skill-info" if n % 2 else "skill"
    if key == "mission":
        return ("mission", "request", "objective")[n % 3]
    if key == "talent":
        return "talent" if n < 23 else "talent-info"
    if key == "dlc":
        if 11 <= n <= 32:
            return "pack" if n % 2 else "pack-info"
        return {0: "heading", 1: "button", 2: "help"}.get(n, "popup")
    if key == "systemmessage":
        return "choice" if n < 2 else "popup"
    if key == "immenu":
        return "hub" if n < 6 else {7: "notice", 8: "terms", 9: "terms"}.get(n, "popup")
    if key == "optionmenu":
        if n in (1, 2):
            return "button"
        if 3 <= n <= 4:
            return "choice"
        if 5 <= n <= 9:
            return "setting"
        if 16 <= n <= 21:
            return "help"
        return {0: "heading", 22: "reset"}.get(n, "option")
    if key == "mainmenu":
        if n in (0, 1, 2, 42, 43, 44, 45):
            return "button"
        if 9 <= n <= 21:
            return "stat" if n not in (10, 12) else "attribute"
        if n in (7, 8):
            return "time" if n == 7 else "gold"
        if n in (60, 61):
            return "choice"
        if n in (23, 24, 39, 47, 48, 49, 50, 55, 56, 57, 58, 68) or 69 <= n <= 80:  # 39, 69-80: an item was used
            return "help"
        if 83 <= n <= 85:
            return "partners"
        return {37: "popup", 22: "trait", 36: "heading", 46: "gear", 54: "member",
                62: "count", 82: "skill", 86: "hint"}.get(n, "command")
    if key == "missionmenu":
        if n in (1, 2):
            return "button"
        if 4 <= n <= 8:
            return "field"
        if n in (9, 10):
            return "choice"
        if n in (17, 27):
            return "help"
        if n in (18, 19, 22, 23, 24, 25, 26):
            return "popup"
        return {0: "heading", 3: "request"}.get(n, "value")
    if key == "shopmenu":
        if n in (3, 4, 7, 8, 27):
            return "button"
        if n in (5, 15, 17, 18, 22, 23, 40, 41):  # 15 asks in the one-line help bar
            return "help"
        if n in (16, 42, 43):
            return "popup"
        if n in (19, 26):
            return "price"
        return {6: "heading", 10: "count", 13: "stat", 14: "stat", 20: "gear", 28: "gold",
                29: "count"}.get(n, "command")
    if key == "dance":
        if 1 <= n <= 4:
            return "pause"
        if n in (5, 6):
            return "choice"
        if n in (9, 10):
            return "button"
        if 11 <= n <= 14:
            return "heading"
        if 27 <= n <= 38:
            return "help"
        if n in (7, 8, 49, 50):
            return "popup"
        if n in (39, 40, 46):
            return "dance-learned"
        if n == 26 or n >= 41:
            return "dance-result"
        return {19: "track", 20: "score", 21: "score"}.get(n, "dance")
    if key == "ndch":
        if n in (1, 2):  # 28, the question of a paused minigame, is the title of a small menu like the others
            return "popup"
        if n in (29, 30):
            return "choice"
        if 32 <= n <= 35:
            return "button"
        if 36 <= n <= 47:
            return "attribute" if n == 38 else "stat"
        return {31: "heading", 48: "help", 49: "help", 50: "popup"}.get(n, "room")
    return {"battlemenu": "battle", "battlesystem": "battle-quote",
            "battleresult": "loot" if n == 0 else "result", "character": "party",
            "enemy": "target", "chapter": "heading", "face": "member",
            "npc": "value", "mapstage": "value", "map": "area",
            "item": "item", "present": "popup", "bgm": "music",
            "dancestage": "stage"}[key]


def groups(row):
    first = group(row)
    yield first
    if first == "party":
        yield from ("member", "name", "room-name", "battle-name")
    if first == "gear":
        yield "stock"
    if first == "skill-info":
        yield "help"
    if first == "skill":
        yield "technique"
    if first == "item":
        yield "loot"
    if row["speaker"]:
        yield "speaker"
