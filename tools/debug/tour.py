"""Phase 8 menu tour: every menu, list, popup, card and flow screen of the built disc, each job from its own scene.

    tour.py [JOB ...] [--list] [--workers 5] [--jp]     frames, sheets and drawn-text logs in work/qa/tour/<job>/
    tour.py --sheets [JOB ...]                         only the contact sheets again

A job walks a real screen (full lists come from an inventory with every item of the disc's tables) or cycles all texts
of a window type through that window with Stage.put(). A job fails when a text it meant to show was never drawn.
States come from `warp.py regen tools/debug/scenes.tsv --out work/qa/tour_states`; the scenes__ jobs and the flow jobs
cold-boot instead. The dialogue has its own tour, talk_tour.py.
--jp runs the same jobs on the original disc, with its texts, into work/qa/tour_jp, for the reviewers to compare.
"""
import argparse
import os
import shutil
import struct
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from itertools import cycle as endless
from pathlib import Path

if "--jp" in sys.argv:
    os.environ["TOUR_LANG"] = "jp"  # stage.py reads it, in the worker processes too

import stage
import warp
from stage import BASE, ROOT, STATES, Stage

import compose
import gfx
import viewer
import windows
from paths import BUILD, ROM

JP = stage.JP
ISO = ROM if JP else BUILD
OUT = ROOT / ("work/qa/tour_jp" if JP else "work/qa/tour")
KINDS = ("item", "hair", "weapon_sword", "weapon_gun", "weapon_martialarts", "weapon_rod", "weapon_pole", "body", "leg",
         "accessory")  # inventory type = position
SCENES = {row[0]: row for row in warp.read_scenes(ROOT / "tools/debug/scenes.tsv")}
PANEL = 0, 30, 480, 242  # a menu without its header
WALK = dict(crop=PANEL, every=7)  # a list of 7 rows walked row by row
JOBS = {}


def job(state, **look):
    """Register a job: its start state and how its frames go on the sheets: crop (x, y, w, h), cols, rows, zoom, and
    every (only each Nth frame whole, all of them as a strip of the help line)."""
    def add(function):
        JOBS[function.__name__] = (function, state, look)
        return function
    return add


def flow(scene, seed=None, dlc=False, **look):
    """A job that cold-boots to a scene of scenes.tsv, logging text from the first frame, and goes on from there."""
    def add(function):
        def run(out):
            return cold(function, SCENES[scene], out, seed, dlc)

        JOBS[function.__name__] = (run, None, look)
        return function
    return add


def cold(function, row, out, seed=None, dlc=False):
    shutil.rmtree(out, ignore_errors=True)
    stages = []

    def follow(run):
        s = Stage(ISO, run.out, run=run)
        stages.append(s)
        function(s)
        stage.flush(run)

    packs = ISO.parent / "ULJS00441"
    if dlc and not packs.is_dir():
        raise RuntimeError(f"no download content in {packs}")
    error = warp.run_scene(ISO, out, row, follow=follow, begin=stage.watch, flags=stage.LOG, seed=seed and seed(),
                           dlc=packs if dlc else None)
    if error:
        raise RuntimeError(error)
    run_dir = out / "_run" / row[0]
    for file in [*run_dir.glob("[0-9]*.png"), run_dir / "ppsspp.log"]:
        file.replace(out / file.name)
    shutil.rmtree(out / "_run")
    stage.record(out)
    return stages[0]


# --- texts and tables
@lru_cache(None)
def table(name):
    """{message number: text} of a message table."""
    out = {}
    for r in stage.script():
        if r["source"].endswith(f"/msg_{name}_00.mwm") and r["en"]:
            out.setdefault(r["message"], r["en"])
    return out


@lru_cache(None)
def of_group(*groups, only=""):
    """Unique table texts drawn in these window types, in script order. Unique by the English in both languages, so that
    the original's sheets (--jp) hold the same tiles."""
    return list({r["en_stored"]: r["en"] for r in stage.script()
                 if r["source"].endswith(".mwm") and only in r["source"] and windows.group(r) in groups
                 and r["en"]}.values())


def number(name, english):
    """The message that holds this English line, in either language's table."""
    return next(r["message"] for r in stage.script()
                if r["source"].endswith(f"/msg_{name}_00.mwm") and r["en_stored"] == english)


def records(path):
    """The records of a .bin table of the disc, as bytes."""
    kpd = viewer.read_kpd_file(ROM, "pkdata/first_read_00.kpd")
    offset, _ = viewer.walk_dplk(kpd)[path]
    count, stride = struct.unpack_from("<II", kpd, offset + 12)
    return [kpd[offset + 20 + i * stride:][:stride] for i in range(count)]


@lru_cache(None)
def messages(t):
    """{inventory id: (name message, help message)} of an inventory type, without the enemies' gear: its records point
    at name 0."""
    family = t - 2 << 24 if 2 <= t <= 6 else 0  # a weapon's id also holds its kind
    out = {}
    for record in records(f"table/item/{KINDS[t]}_00.bin"):
        n, _, name, info = struct.unpack_from("<IIII", record)
        if name or not n:
            out[family | n] = name, info
    return out


def items(t):
    """{inventory id: name} of an inventory type."""
    return {i: table(KINDS[t].removeprefix("weapon_"))[name] for i, (name, _) in messages(t).items()}


def widest(t, count):
    """The inventory ids of a type's widest names, in English in both languages."""
    english = {r["message"]: r["en_stored"] for r in stage.script()
               if r["source"].endswith(f"/msg_{KINDS[t].removeprefix('weapon_')}_00.mwm")}
    return sorted(messages(t), key=lambda i: -compose.width(english[messages(t)[i][0]]))[:count]


def stock(types, count=99):
    return [(t, i, count) for t in types for i in items(t)]


def filled(text):
    from talk_tour import fill

    return fill(text).replace("[PAGE]", "").rstrip("\n")


def ready(s):
    path = s.out / "ready.ppst"
    s.save(path)
    return path


def through(s, state, slots, trigger, name):
    """Every text of each slot's list, one after the other, in the slot's place on the screen.

    slots: [(message table, message number, texts)]; trigger: the buttons that make the screen ask for them again."""
    lists = [endless(texts) for _, _, texts in slots]
    for i in range(max(len(texts) for _, _, texts in slots)):
        s.load(state)
        for (tab, message, _), texts in zip(slots, lists):
            s.put(tab, message, filled(next(texts)))
        s.play(trigger)
        s.shot(f"{name}{i}")
    s.expected += [t for _, _, texts in slots for t in texts]


# --- cold-boot scenes, one job each, all on the same sheets
def scene_job(name):
    def show(s):
        s.shot(name)

    show.__name__ = f"scenes__{name}"
    flow(name, dlc=name == "dlc_list")(show)


for _name in SCENES:
    # mission_menu and ndch_select come up over another screen or without their texts (the missions and companion jobs
    # show them); the save lists show the seed save, which the original disc wrote (the saves job has an English one)
    if _name not in ("mission_menu", "ndch_select", "save_menu", "load_menu"):
        scene_job(_name)


# --- lists with everything in them
def item_tab(s, tab, types, wait=14):
    s.inventory(stock(types))
    s.poke("mode=8")
    s.play("180 down:30 circle:120")
    for _ in range((tab + 1) % 5):
        s.tap("rtrigger", 40)
    s.shot("row0")
    for i in range(1, len(stock(types))):
        s.tap("down", wait)
        s.shot(f"row{i}")
    s.expected += [name for t in types for name in items(t).values()]


@job("field_school", **WALK)
def items_consumable(s):
    item_tab(s, 4, [0])


@job("field_school", **WALK)
def items_blades(s):
    item_tab(s, 0, [2, 3], 26)


@job("field_school", **WALK)
def items_poles(s):
    item_tab(s, 0, [4, 5, 6], 26)


@job("field_school", **WALK)
def items_top(s):
    item_tab(s, 1, [7])


@job("field_school", **WALK)
def items_bottom(s):
    item_tab(s, 2, [8])


@job("field_school", **WALK)
def items_accessory(s):
    item_tab(s, 3, [9])


@job("field_school", crop=PANEL)
def items_other(s):
    """Gear that is in no item table of the disc (the download packs' and enemies' own), in the list of tops."""
    s.inventory([(7, 0, 99)])
    s.poke("mode=8")
    s.play("180 down:30 circle:120 rtrigger:40 rtrigger:40")
    slots = []
    for column, suffix in ((0, ""), (1, "_exp")):
        rest = []
        for t in range(1, 10):
            # the shop shows no help for hairstyles, and doesn't sell them all: they are here
            owned = {pair[column] for pair in messages(t).values()} if t != 1 else ()
            texts = table(KINDS[t].removeprefix("weapon_") + suffix)
            rest += [text for n, text in texts.items() if n not in owned]
        slots.append(("body" + suffix, 0, rest))
    through(s, ready(s), slots, "rtrigger:30 ltrigger:40", "gear")


@job("shop_menu")
def hairstyles(s):
    s.poke("phase=shop_hair")
    s.wait(200)
    s.shot("who")
    s.play("circle:120")
    for i in range(len(items(1))):
        s.shot(f"hair{i}")
        s.tap("down", 26)
    s.play("circle:90")
    s.shot("sure")
    s.play("circle:120")
    s.shot("changed")
    s.expected += [table("shopmenu")[n] for n in (15, 17)]


@job("field_school")
def shop_sell(s):
    """The sell lists: names in the narrower cell beside a price, then the sale and its question."""
    s.inventory(stock([2, 3, 0]) + [(t, i, 99) for t in (7, 8, 9) for i in widest(t, 20)])
    s.poke("mode=17")
    s.play("180 down:40 circle:120")
    menu = ready(s)
    for part, tabs in enumerate((2, 3, 1)):  # weapons (the bag holds swords and guns), outfits, items
        s.load(menu)
        s.play("down:40 " * part + "60")
        s.shot(f"part{part}")
        s.play("circle:120")
        tab = s.out / "tab.ppst"
        s.save(tab)
        s.play("circle:80")  # the first row: the game counts 0 of the ones further down in this made-up bag
        s.shot(f"part{part}_quantity")
        s.play("circle:80")
        s.shot(f"part{part}_sure")
        s.load(tab)
        for page in range(4 * tabs):
            if page and page % 4 == 0:
                s.tap("rtrigger", 60)
            s.shot(f"part{part}_{page}")
            for _ in range(5):
                s.tap("down", 14)


@job("shop_buy")
def shop_buy(s):
    for tab in range(5):
        for page in range(4):
            s.shot(f"tab{tab}_{page}")
            for _ in range(5):
                s.tap("down", 14)
        s.play("square:90")
        s.shot(f"tab{tab}_details")
        s.play("square:60 rtrigger:80")
    s.play("circle:80")
    s.shot("quantity")
    s.play("up:30 circle:80")
    s.shot("sure")
    s.play("left:30 circle:100")
    s.shot("bought")


# --- one window, every text
@job("char_menu", crop=PANEL)
def skills(s):
    """Every skill in the first Basic row of the character page, with its help line."""
    s.play("right:60 right:60")
    through(s, ready(s), [("skill_gun", 0, of_group("skill")), ("skill_gun", 1, of_group("skill-info"))],
            "left:40 right:50", "skill")


@job("char_menu")
def talents(s):
    first = number("talent", "Gunner")
    through(s, STATES / "char_menu.ppst",
            [("talent", first, of_group("talent")), ("talent", first + 23, of_group("talent-info"))],
            "right:50 left:50", "talent")


@job("battle_cmd", crop=(0, 40, 300, 190), cols=4, rows=5)
def battle_skills(s):
    """The same skills in the battle's skill window, where the help has up to three lines."""
    s.play("circle:60")
    names = [t for t in of_group("skill") if "[STR" not in t]  # name and level together are the character page's
    through(s, ready(s), [("skill_gun", 0, names), ("skill_gun", 1, of_group("skill-info"))], "circle:50", "skill")


@job("battle_cmd", crop=(200, 0, 280, 90), cols=5, rows=8)
def enemies(s):
    s.play("circle:60 circle:60")
    through(s, ready(s), [("enemy", number("enemy", "Black Skull"), of_group("target"))], "circle:60", "enemy")


@job("obeya_equip", crop=(180, 0, 300, 272), cols=4, rows=4)
def gear_skills(s):
    """Every gear skill in the first row of the equipment page's gold panel, with its help line."""
    row = number("equip_skill", "Luck +5")
    through(s, STATES / "obeya_equip.ppst",
            [("equip_skill", row, of_group("effect")), ("equip_skill", row + 1, of_group("help", only="equip_skill"))],
            "square:45", "effect")


@job("obeya_mission")
def missions(s):
    """The mission list, then each mission's page as the game fills it."""
    for i in range(95):
        if i % 6 == 0:
            s.shot(f"list{i}")
        s.play("circle:45")
        s.shot(f"mission{i}")
        s.play("cross:35")
        s.tap("down", 14)


@job("obeya_mission")
def mission_texts(s):
    """All missions of the table through the first mission's page: title and client's words."""
    through(s, STATES / "obeya_mission.ppst", mission_slots("mission", "request"), "circle:45", "mission")


@job("obeya_mission", crop=(268, 34, 200, 132), cols=4, rows=10)
def mission_objectives(s):
    """All missions' objectives in the Request box and areas under it, which change when the cursor moves in the list."""
    slots = [*mission_slots("objective"),
             ("mapstage", number("mapstage", "Negakurai Labyrinth"), of_group("value"))]
    through(s, STATES / "obeya_mission.ppst", slots, "down:25 up:25", "objective")


def mission_slots(*groups):
    """The first mission's messages of these kinds, each with the texts of all missions."""
    texts, first = table("mission"), number("mission", "Otherworld Labyrinth")
    kinds = {r["message"]: windows.group(r) for r in stage.script() if r["source"].endswith("/msg_mission_00.mwm")}
    return [("mission", n, [texts[k] for k in texts if kinds[k] == kinds[n]]) for n in range(first, first + 3)
            if kinds[n] in groups]


@job("obeya_mission", crop=(0, 0, 320, 50), cols=4, rows=16)
def places(s):
    """Every place name on the band that slides in when the map comes back."""
    s.play("cross:350")
    through(s, ready(s), [("map", number("map", "Nendoro Academy\n1F Hallway"), of_group("area"))], "200", "place")


def speeches(part, parts):
    """A share of the character room's speeches in its balloon. They are typed slowly, so the jobs run side by side."""
    def show(s):
        s.play("circle:160")
        state = ready(s)
        texts = of_group("room-talk")[part::parts]
        for i, text in enumerate(texts):
            s.load(state)
            for n in range(3):  # the greeting is one of three
                s.put("ndchdialog00", n, text.replace("[PAGE]", ""))
            s.wait(470)
            s.shot(f"speech{i}")
        s.expected += texts

    show.__name__ = f"room_talk__{part}"
    job("ndch_room", crop=(100, 0, 380, 90), cols=3, rows=9)(show)


for _part in range(4):
    speeches(_part, 4)


@job("ndch_room", cols=4)
def room_menus(s):
    """Room menu entries no flag brings up (Rest, Wake Up, Endless) in the room's menus."""
    s.poke("games=3")
    s.put("ndch", number("ndch", "Pat"), table("ndch")[number("ndch", "Rest")])
    s.put("ndch", number("ndch", "Talk"), table("ndch")[number("ndch", "Wake Up")])
    for old, new in (("Look Away!", "Normal"), ("Flag Game", "Endless")):
        s.put("ndch", number("ndch", old), table("ndch")[number("ndch", new)])
    s.play("circle:220 200 200 100")
    s.shot("rest")
    s.play("down:30 down:30 circle:100")
    s.shot("mode")
    s.expected += [table("ndch")[number("ndch", t)] for t in ("Rest", "Wake Up", "Endless")]


@flow("intermission", cols=4)
def companion(s):
    """The hub's Communication room: Switch, the character list and its question."""
    s.play("down:45 circle:200 200")
    s.shot("room")
    s.play("down:30 down:30 circle:400")
    s.shot("select")
    s.play("down:40")
    s.shot("select2")
    s.play("circle:90")
    s.shot("sure")
    s.expected += [table("ndch")[n] for n in (31, 48, 49)]


@job("intermission", cols=5)
def requirements(s):
    """Going out with the wrong party for a mission: the conditions' popup, page by page. No mission on the disc sets the
    party's size, so the conditions are written into the first sub mission."""
    prog = s.word(BASE + warp.G["prog"])
    old = s.read(prog + 0x10, 0x180)
    ram = b"".join(s.read(a, 0x400000) for a in range(*stage.USER_RAM, 0x400000))
    place = stage.USER_RAM[0] + ram.index(records("table/mission/submission_00.bin")[0][:100])
    nobody, first = [0xFFFFFFFF] * 4, True
    for need, bar, low, high in (((8, 10), (0,), 2, 2), ((8, 10, 11, 12), (), 1, 3), ((), (0, 1, 2, 3), 4, 4)):
        s.load(STATES / "intermission.ppst")
        s.write(place + 54 * 4, struct.pack("<8IHH", *(list(need) + nobody)[:4], *(list(bar) + nobody)[:4], low, high))
        s.write(prog + 0x10, bytes(b & ~1 | (i == 0x88) for i, b in enumerate(old)))
        s.play("circle:150 circle:60")
        if first:
            s.shot("caution")
        first = False
        for i in range(3):
            s.play("circle:60")
            s.shot(f"page{i}")
    s.expected += [table("immenu")[n] for n in range(6, 13)]


@job("intermission", cols=5)
def areas(s):
    """The area wheel of Go Out: its names are graphics."""
    s.play("circle:150")
    for i in range(12):
        s.shot(f"area{i}")
        s.play("right:60")


@job("field_school", cols=4)
def exits(s):
    """Leaving a map: the question and its answers, then the answers of the save points in the same window."""
    s.walk(0, -1, 120)
    s.wait(120)  # the question is typed letter by letter
    s.shot("ask")
    state = ready(s)
    s.play("circle:60")
    s.shot("answers")
    words = [r["en"] for r in stage.script() if r["source"].endswith(".lbn") and windows.group(r) == "choice"]
    words = list(dict.fromkeys(words))
    for i in range(0, len(words), 2):
        s.load(state)
        pair = (words[i:i + 2] * 2)[:2]
        s.say(pair)
        s.shot(f"pair{i}")
    s.expected += words


@job("shop_buy", crop=(60, 60, 360, 150), cols=4, rows=7)
def popups(s):
    """Every message box text in the shop's question box."""
    s.play("circle:60")
    texts = of_group("popup", "reset", "dance-result", "dance-learned")
    through(s, ready(s), [("shopmenu", 42, texts)], "circle:70", "popup")


@job("obeya_party", crop=PANEL)
def members(s):
    """Every character name in the party list and over it."""
    through(s, STATES / "obeya_party.ppst",
            [("character", number("character", "Black★Rock Shooter"), of_group("party", "member"))],
            "down:30 circle:90", "member")
    s.load(STATES / "obeya_party.ppst")
    s.play("down:30 circle:90 down:40")
    s.shot("list")
    s.play("circle:90")
    s.shot("swap")


@job("dance_menu")
def dance(s):
    song, state = number("bgm", "A Wonderful\nGeneration"), STATES / "dance_menu.ppst"
    through(s, state, [("bgm", song, of_group("music"))], "circle:80", "list")
    through(s, state, [("bgm", song, of_group("music"))], "circle:80 circle:80", "song")
    through(s, state, [("dancestage", number("dancestage", "House Stage"), of_group("stage"))], "down:30 circle:80",
            "stage")
    s.load(state)
    for i in range(4):
        s.shot(f"menu{i}")
        s.tap("down", 40)


@job("char_menu")
def characters(s):
    """Stats, gear and skills page of each party member."""
    for who in range(4):
        for page in range(3):
            s.shot(f"who{who}_{page}")
            s.play("right:60")
        s.play("rtrigger:80")


@job("field_school")
def item_messages(s):
    """Use every item from the menu: the question, and the message in the help line."""
    for n in items(0):
        s.load(STATES / "field_school.ppst")
        s.inventory([(0, n, 9)])
        s.poke("mode=8")
        s.play("180 down:30 circle:120 circle:60 circle:60")
        s.shot(f"used{n}")
    slot = number("mainmenu", "You used the item.")
    texts = [table("mainmenu")[n] for n in range(69, 81)]
    for i, text in enumerate(texts):  # the messages this party can't get: its stats are at their limit
        s.load(STATES / "field_school.ppst")
        s.inventory([(0, list(items(0))[35], 9)])  # Mood Jelly: always of use
        s.poke("mode=8")
        s.play("180 down:30 circle:120 circle:60")
        for n in (slot, *range(69, 81)):
            s.put("mainmenu", n, filled(text))
        s.play("circle:60")
        s.shot(f"message{i}")
    s.expected += texts


@job("field_school", crop=PANEL)
def unions(s):
    """The character page's union skill rows: the help line names the members, and scrolls."""
    for n in range(7):
        s.load(STATES / "field_school.ppst")
        s.poke(f"union={n}")
        s.poke("mode=8")
        s.play("180 circle:150 right:60 right:60" + " down:20" * 6)
        for i in range(3):
            s.shot(f"union{n}_{i}")
            s.wait(150)
    s.expected += [t for t in table("skill_union").values()] + [table("mainmenu")[n] for n in (83, 84, 85)]


@job("field_school", crop=PANEL)
def uniques(s):
    """The characters' own unique skills in their rows of the character page."""
    root = s.word(BASE + 0x234538)
    for n in range(0, 38, 2):
        s.load(STATES / "field_school.ppst")
        s.write(root + 0x118, struct.pack("<II", n, n + 1))
        s.poke("mode=8")
        s.play("180 circle:150 right:60 right:60" + " down:20" * 4)
        s.shot(f"unique{n}")
        s.play("down:30")
        s.shot(f"unique{n}b")


@job("obeya_equip", cols=4, rows=4)
def equipment(s):
    """Each slot of the equipment page with its list, (Remove Gear), the sort button and the comparison."""
    for slot in range(8):
        s.load(STATES / "obeya_equip.ppst")
        s.play("down:30 " * slot + "circle:80")
        s.shot(f"slot{slot}")
        s.play("down:30")
        s.shot(f"slot{slot}_next")
        s.play("triangle:60")
        s.shot(f"slot{slot}_triangle")
        s.play("circle:80")
        s.shot(f"slot{slot}_on")


@job("obeya_equip", crop=(0, 246, 480, 26), cols=2, rows=36)
def labels(s):
    """Short labels of the menu tables in the help line: also those no screen asks for (their widths are linted)."""
    names = ("mainmenu", "shopmenu")
    texts = [t for name in names for n, t in table(name).items()
             if any(r["message"] == n and windows.group(r) in ("command", "button", "count", "trait", "gear", "member")
                    for r in stage.script() if r["source"].endswith(f"/msg_{name}_00.mwm"))]
    texts += [table(name)[number(name, english)] for name, english in (
        ("mainmenu", "Party Members"), ("mainmenu", "Performer"), ("missionmenu", "Goal"),
        ("missionmenu", "Details of the mission you are on."), ("shopmenu", "Buy this item? (○ to confirm)"))]
    # the page picks its texts when it opens
    through(s, STATES / "obeya_party.ppst", [("mainmenu", number("mainmenu", "Choose the gear to equip."), texts)],
            "circle:60 circle:170 circle:60", "label")


# --- battle
@job("battle_cmd", crop=(0, 40, 300, 190), cols=4, rows=5)
def battle_items(s):
    """Every item in the battle's item list, whose help box has three lines."""
    s.play("circle:60 down:40 down:40")
    through(s, ready(s), [("item", number("item", "Genki Capsule X"), of_group("item")),
                          ("item_exp", number("item", "Genki Capsule X"), list(table("item_exp").values()))],
            "circle:50", "item")


@job("battle_cmd", cols=4, rows=4)
def battle_wheel(s):
    """Both command wheels, then Run."""
    for i in range(4):
        s.shot(f"party{i}")
        s.tap("down", 40)
    s.play("circle:60")
    for i in range(6):
        s.shot(f"member{i}")
        s.tap("down", 40)
    s.load(STATES / "battle_cmd.ppst")
    run, words = number("battlemenu", "Skills"), list(table("battlemenu").values())
    s.play("cross:30")
    state = ready(s)
    for i, word in enumerate(words):
        s.load(state)
        s.put("battlemenu", run, word)
        s.play("circle:60")
        s.shot(f"word{i}")
    s.expected += words
    s.load(STATES / "battle_cmd.ppst")
    s.play("down:40 circle:60")
    for i in range(4):
        s.shot(f"run{i}")
        s.wait(40)


@job("battle_cmd", crop=(0, 130, 480, 142), cols=3, rows=7)
def level_up(s):
    """The lines of a level-up in the result box, with their highest values."""
    s.play(MASH)
    s.poke("enemy_out=1")
    for _ in range(23):  # as victory(), up to the lines about the first member
        s.wait(100)
        s.tap("circle", 10)
    state = ready(s)
    learned = number("battleresult", 'Learned "[STR SKILL_NAME]"!')
    texts = [t for n, t in table("battleresult").items() if n not in (0, 1)]
    for i, text in enumerate(texts):
        s.load(state)
        s.put("battleresult", learned, filled(text))
        s.wait(420)  # typed letter by letter
        s.shot(f"line{i}")
    s.expected += texts


MASH = "circle:55 " * 13  # everyone attacks; ends in the first actor's quote


@job("battle_cmd")
def victory(s):
    s.play(MASH)
    s.poke("enemy_out=1")
    for i in range(30):
        s.wait(100)
        s.shot(f"win{i}")
        s.tap("circle", 10)


@job("battle_cmd", crop=(120, 0, 240, 200), cols=4, rows=3)
def battle_labels(s):
    """The drawn labels over a fighter: stats up and down (g0038) and ailments (g0040). Nanoha's attack, the first one,
    gets each effect at 100%: 1-8 stats down, 10-18 up, 19-26 ailments."""
    ram = b"".join(s.read(a, 0x400000) for a in range(*stage.USER_RAM, 0x400000))
    part = records("table/skill/attackerrod_00.bin")[0][4 * 4:15 * 4]  # the game fills in fields around it
    assert ram.count(part) == 1, f"{ram.count(part)} attack records"
    attack = stage.USER_RAM[0] + ram.index(part) - 4 * 4
    for effect in (*range(1, 9), *range(10, 27)):
        s.load(STATES / "battle_cmd.ppst")
        s.write(attack + 10 * 4, struct.pack("<4if", effect, 0, 0, 0, 100.0))  # four effects and the chance
        s.play(MASH)
        s.wait(548)
        for i in range(3):
            s.wait(16)
            s.shot(f"effect{effect}_{i}")


@job("field_school", cols=3, rows=4)
def focus_attack(s):
    """Tension: the team wheel with Focus Attack and Union Skills, the union skill list, a focus attack with its outfit
    odds (g0026) and the outfit in the results (g0046)."""
    flags = s.word(s.word(s.word(BASE + warp.G["prog"]) + 0x5EB8))
    s.write(flags, struct.pack("<I", s.word(flags) | 0xC0000))  # the story unlocks the two commands
    ram = b"".join(s.read(a, 0x400000) for a in range(*stage.USER_RAM, 0x400000))
    parties = records("table/char/enemy_party_freemap_00.bin")
    place = stage.USER_RAM[0] + ram.index(b"".join(parties[:3]))
    dressed = 0x01000000  # enemy 0: a focus attack needs one who wears something
    rows_ = [struct.unpack("<11i", p) for p in parties]
    s.write(place, b"".join(struct.pack("<11i", *r[:7], *(dressed if e != -1 else -1 for e in r[7:])) for r in rows_))
    s.poke("mode=1")
    s.wait(650)
    gauge = s.word(warp.phase_ptr(s.run, "battle") + 0xD4) + 0x4DF4
    s.write(gauge, struct.pack("<I", 10000))
    s.play("circle:60 cross:60 down:40")  # out and in again: the wheel is made anew
    wheel = ready(s)
    s.shot("focus")
    s.play("down:40")
    s.shot("union")
    s.play("circle:60")
    s.shot("unions")
    s.load(wheel)
    s.play("circle:60")
    s.shot("target")
    s.play("circle:60 circle:60")
    for i in range(24):
        s.play("circle:12 cross:12 square:12 triangle:12")  # one of them is the just hit
        s.shot(f"hit{i}")
    for i in range(42):
        s.wait(100)
        if 26 <= i < 36:  # the next round's attacks have begun; before that the game sets it back
            s.poke("enemy_out=1")
        if i > 35:
            s.shot(f"result{i}")
        s.tap("circle", 10)


@job("battle_cmd")
def defeat(s):
    s.play(MASH)
    s.poke("party_out=1")
    for i in range(30):
        s.wait(70)
        s.shot(f"lose{i}")


def tutorial(s, battle, cards):
    s.poke(f"battle={battle}")
    s.poke("mode=1")
    s.wait(850)
    for i in range(cards):
        s.shot(f"card{i}")
        s.play("circle:60")


@job("field_school", cols=2, rows=3)
def tutorial_basics(s):
    tutorial(s, 1000, 7)


@job("field_school", cols=2, rows=3)
def tutorial_performer(s):
    tutorial(s, 1001, 5)


@job("field_school", cols=2, rows=3)
def tutorial_union(s):
    tutorial(s, 1501, 3)


@job("field_school")
def openings(s):
    """First Strike and Surprise Attack."""
    for who in (1, 2):
        s.load(STATES / "field_school.ppst")
        s.poke(f"opening={who}")
        s.poke("mode=1")
        s.wait(280)
        for i in range(6):
            s.wait(20)
            s.shot(f"opening{who}_{i}")


@job("field_school")
def mission_clear(s):
    s.poke("push=mission_clear")
    for i in range(8):
        s.wait(60)
        s.shot(f"clear{i}")
    for i in range(3):
        s.play("circle:60")
        s.shot(f"reward{i}")


# --- the character's room
def minigame(s, row):
    s.poke("games=3")
    s.play("circle:220 200 200 100 down:30 down:30 circle:100" + " down:30" * row)
    s.shot("games")
    s.play("circle:100")
    s.shot("rules")
    s.play("circle:100")
    for i in range(16):
        s.shot(f"play{i}")
        s.wait(45)
    s.play("start:60")
    s.shot("pause")


@job("ndch_room")
def game_look(s):
    minigame(s, 0)


@job("ndch_room", cols=4, rows=5, crop=(0, 0, 400, 272))
def look_calls(s):
    """Look Away! with each hand: one of the three is a draw ("Again!", g0389), a loss shows "Too bad..." (g0387). Then
    the game ended from its pause menu."""
    s.poke("games=3")
    s.play("circle:220 200 200 100 down:30 down:30 circle:100 circle:100 circle:100")
    s.wait(140)
    state = s.out / "call.ppst"
    s.save(state)
    for hand in ("left", "up", "right"):
        s.load(state)
        s.tap(hand, 10)
        for i in range(16):
            s.wait(28)
            s.shot(f"{hand}{i}")
    s.load(state)
    s.play("start:60 up:20 circle:4")
    for i in range(12):
        s.shot(f"end{i}")
        s.wait(12)


def patterns(s, path, swaps):
    """In the loaded .ana file at path, draw pattern {shown: wanted}. A pattern is a list of sprite numbers that ends at
    -1; the @ANT block has a table of offsets to them, but running animations point at the lists, so those change. A
    longer list runs over the next one."""
    data = gfx.member(path)
    block = data.index(b"@ANT")
    count, at, end = (struct.unpack_from("<I", data, block + o)[0] for o in (0x0C, 0x18, 0x1C))
    offsets = struct.unpack_from(f"<{count}I", data, block + at)
    lists = data[block + offsets[0]:block + end]
    ram = b"".join(s.read(a, 0x400000) for a in range(*stage.USER_RAM, 0x400000))
    if ram.count(lists) != 1:
        raise RuntimeError(f"{ram.count(lists)} times in RAM: {path}")
    for shown, wanted in swaps.items():
        s.write(stage.USER_RAM[0] + ram.index(lists) + offsets[shown] - offsets[0],
                data[block + offsets[wanted]:block + offsets[wanted + 1]])


@job("ndch_room", cols=3)
def drawn_words(s):
    """Drawn words no route brings up, in the place of others of their file: "Finish!" for "Ready..." (g0399), and the
    map's Examine, Up and Down for its Menu prompt (g0379)."""
    s.poke("games=3")
    s.play("circle:220 200 200 100 down:30 down:30 circle:100 circle:100")
    patterns(s, "pkdata/ndch.kpd::2d/mg.ana", {2: 9})  # each word flies in, stands and fades: three patterns
    s.play("circle:20")
    for i in range(6):
        s.shot(f"finish{i}")
        s.wait(16)
    for name, wanted in (("examine", 12), ("up", 18), ("down", 24)):
        s.load(STATES / "field_school.ppst")
        patterns(s, "pkdata/mapcommon.kpd::ana/fd_menu.ana", dict.fromkeys(range(3, 9), wanted))
        s.wait(20)
        s.shot(name)


@job("ndch_room")
def game_flags(s):
    minigame(s, 1)


@job("ndch_room", cols=2, rows=7, crop=(40, 20, 400, 100))
def flag_calls(s):
    """A flag game played well, for its eight calls (g0394, g0395). At each call every answer is tried from a state, and
    the one that brings another call is kept; a wrong one ends the game."""
    from PIL import Image

    def look():
        """call: white letter edges, not the solid white of the character's bubble; over: no orange score panel."""
        s.run.shot("look.png")
        with Image.open(s.out / "look.png") as im:
            im = im.convert("RGB")
            band = im.crop((110, 50, 300, 100)).tobytes()
            white = bytes(min(band[i:i + 3]) > 250 for i in range(0, len(band), 3))
            if white.count(1) > 200 and bytes([1] * 30) not in white:
                return "call"
            return "" if abs(im.getpixel((50, 42))[2] - 105) < 40 else "over"

    def until(*wanted):
        last = None
        for _ in range(80):
            s.wait(8)
            now = look()
            if now in wanted and now == last:  # twice: a bubble that is still growing looks like a call
                return now
            last = now
        raise RuntimeError(f"never came: {wanted}")

    s.poke("games=3")
    s.play("circle:220 200 200 100 down:30 down:30 circle:100 down:30 circle:100 circle:200")
    until("call")
    state = s.out / "call.ppst"
    for i in range(40):  # the "don't" calls start at the 29th
        s.wait(8)
        s.shot(f"call{i}")
        s.save(state)
        for answer in ("", "up", "down", "triangle", "cross"):
            s.load(state)
            if answer:
                s.tap(answer, 1)
            until("", "over")
            if until("call", "over") == "call":
                break
        else:
            raise RuntimeError(f"no answer to call {i} was right")


@job("ndch_room")
def game_faces(s):
    minigame(s, 2)


@flow("intermission")
def hub(s):
    """The hub's wheel, and the character select as the player meets it."""
    for i in range(4):
        s.shot(f"hub{i}")
        s.tap("down", 45)
    s.play("down:45 circle:200")
    s.shot("select")
    s.play("circle:90")
    s.shot("sure")


# --- title and system software
@flow("option_menu")
def options(s):
    for i in range(6):
        s.shot(f"row{i}")
        s.tap("down", 40)
    s.play("up:40 circle:60")
    s.shot("default")


@flow("dlc_list", dlc=True)
def packs(s):
    for i in range(12):
        s.shot(f"pack{i}")
        s.tap("down", 40)


@flow("data_install", cols=4, rows=5)
def install(s):
    """Data Install on a fresh memory stick, then New Game from the installed stick (NG-1)."""
    s.shot("about")
    for i in range(2):
        s.play("circle:90")
        s.shot(f"ask{i}")
    s.play("left:30 circle:90")
    for i in range(7):
        s.shot(f"saving{i}")
        s.wait(200)
    for i in range(3):
        s.play("square:100 circle:100")
        s.shot(f"after{i}")
    s.play("left:30 left:30 left:30 circle:700")
    for i in range(4):
        s.shot(f"newgame{i}")
        s.play("circle:60 circle:60")


def english_save():
    """A save made by this build, then edited to big numbers: what the save lists show is written when saving."""
    folder = OUT / "saves_seed"
    base = warp.savemod.capture_base_save(ISO, folder / "base")
    return warp.savemod.edit_save_dir(base, folder / "full", money=9999999, level=99, hp=9999, stats=999,
                                      party=[0, 1, 2, 3], all_maps=True, clear_main=30)


@flow("field_school", seed=english_save)
def saves(s):
    """Save over the slot, so that this build writes the list's texts, then a second save and the load list."""
    for mode, name in ((12, "save"), (12, "again"), (13, "load")):
        s.poke(f"mode={mode}")
        s.wait(200)
        s.shot(f"{name}_list")
        s.play("circle:90")
        s.shot(f"{name}_ask")
        s.play("left:30 circle:250")
        s.shot(f"{name}_done")
        s.play("circle:90 cross:90 cross:120")
        s.shot(f"{name}_after")


# --- stress: every cell with its longest name and its largest or smallest number
STRESS = {
    "full": dict(money=9999999, level=99, hp=9999, stats=999, all_maps=True, unlock_missions=True, clear_main=33),
    "low": dict(money=0, level=1, hp=1, stats=1, party=[0], all_maps=True, clear_main=30),  # past the first talk
}


def stress_save(case):
    """work/saves/stress_<case>, made from a save this build wrote."""
    edits, english = dict(STRESS[case]), {}
    if case == "full":
        for r in stage.script():
            if r["source"].endswith("/msg_character_00.mwm"):
                english[r["message"]] = compose.width(r["en_stored"])
        edits["party"] = sorted((n for n in range(22) if n in english), key=lambda n: -english[n])[:4]
        edits["items"] = [(t, i, 99) for t in range(10) for i in widest(t, 12)]
    else:
        edits["items"] = [(t, widest(t, 1)[0], 1) for t in (0, 7)]
    base = warp.savemod.capture_base_save(ISO, OUT / f"stress_seed_{case}")
    return warp.savemod.edit_save_dir(base, (OUT if JP else ROOT / "work/saves") / f"stress_{case}", **edits)


def stress(case):
    def walk(s):
        field = ready(s)

        def go(mode, *steps):
            s.load(field)
            s.poke(f"mode={mode}")
            s.wait(200)
            s.shot(f"mode{mode}")
            for step in steps:
                s.play(step)
                s.shot(f"mode{mode}")

        go(8, "circle:150", *["right:60", "right:60", "right:60 rtrigger:80"] * 4)  # each member's three pages
        go(8, "down:30 circle:120", *["rtrigger:50"] * 4)
        go(8, "down:30 down:30 circle:150", "circle:60")
        go(2, "circle:80", "circle:200", "circle:80", "cross:60 down:30 circle:80", "cross:60 square:60")
        go(2, "down:30 circle:120", "circle:90", "down:40")
        go(17, "circle:150", "circle:80", "up:30 circle:80")
        go(17, "down:30 circle:150", "circle:150", "circle:80", "up:30 circle:80")
        go(17, "down:30 down:30 circle:200", "circle:120", "circle:90")
        go(14, "circle:60")
        go(12)
        s.load(field)
        s.poke("mode=1")
        s.wait(650)
        s.shot("battle")
        for step in ("circle:60", "circle:60", "cross:60 down:40 down:40 circle:60"):
            s.play(step)
            s.shot("battle")

    walk.__name__ = f"stress__{case}"
    flow("field_school", seed=lambda: stress_save(case), cols=3, rows=4)(walk)


for _case in STRESS:
    stress(_case)


@job("obeya_party", cols=4)
def gear_names(s):
    """The widest gear names where the party's own gear stands: the equipment page's slots and lists, then the character
    menu."""
    own = (("gun", "★RockCannon"), ("body", "★RockCoat"), ("leg", "★RockPants"))
    kinds = {KINDS[t].removeprefix("weapon_"): t for t in range(1, 10)}
    for state, steps, name in (("obeya_party", "circle:200", "equip"),
                               ("field_school", "", "character")):
        for i in range(6):
            s.load(STATES / f"{state}.ppst")
            for kind, english in own:
                t = kinds[kind]
                s.put(kind, number(kind, english), items(t)[widest(t, 6)[i]])
            if name == "character":
                s.poke("mode=8")
                s.play("180 circle:150 right:60")
            else:
                s.play("circle:60")
                s.shot(f"member{i}")
            s.play(steps)
            s.shot(f"{name}{i}")
            if name == "equip":
                s.play("circle:80")
                s.shot(f"{name}{i}_list")


@job("dance_menu")
def dance_play(s):
    s.play("down:40 down:40 down:40 circle:500")
    s.shot("dance")
    s.play("start:60")
    s.shot("pause")
    s.play("down:40")
    s.shot("pause2")
    s.play("circle:200")
    for i in range(8):
        s.shot(f"end{i}")
        s.play("90 down:30")


@job("dance_menu", cols=4)
def dance_results(s):
    """A dance to its end, every message of its result box, and the results menu's help lines."""
    helps = [table("dance")[n] for n in range(27, 39)]
    through(s, STATES / "dance_menu.ppst", [("dance", 28, helps)], "down:30 up:30", "help")


@job("dance_menu", cols=4)
def dance_end(s):
    """The result box after a whole dance. Its texts are made ready while the dance loads, so put() comes too late."""
    s.play("down:40 down:40 down:40 circle:500")
    for i in range(6):
        s.shot(f"dance{i}")
        s.wait(400)
    s.wait(50)
    for i in range(3):
        s.shot(f"message{i}")
        s.wait(40)
    s.expected.append(table("dance")[41])


@job("talk_ch1", cols=4, rows=5)
def chapter_cards(s):
    """The arc cards, one after the other in place of the first."""
    manager = s.word(BASE + warp.G["app"]) + 0x294
    for n in range(8):
        s.load(STATES / "talk_ch1.ppst")
        s.poke(f"card={n}")
        for _ in range(15):  # skip the opening lines until the map starts the card
            top = warp.top_phase(s.run)
            if top == warp.phase_ptr(s.run, "map"):
                break
            if top == warp.phase_ptr(s.run, "talk"):
                warp.w32(s.run, manager + 0x0C, 4)
            s.wait(60)
        for i in range(3):
            s.wait(45)
            s.shot(f"card{n}_{i}")


@job("staffroll", cols=4, rows=4)
def credits(s):
    for i in range(150):
        s.shot(f"roll{i}")
        s.wait(120)


def firmware(out):
    """Every message the game hands to the PSP's own dialog, in the first dialog of a cold boot."""
    rows = [r for r in stage.script() if r["source"] == "EBOOT.ELF" and windows.group(r) == "firmware"]
    texts = list(dict.fromkeys(r["en"] for r in rows))
    first = next(r["en"] for r in rows if r["en_stored"].startswith("No system data was found."))
    with Stage(ISO, out) as s:
        s.wait(30)
        state = ready(s)
        ram = s.read(BASE, 0x260000)

        def address(text):
            place = ram.find(text.encode() + b"\0")
            if place < 0:
                raise RuntimeError(f"not in RAM: {text!r}")
            return BASE + place

        word = struct.pack("<I", address(first))
        pointers = [BASE + i for i in range(0, len(ram), 4) if ram[i:i + 4] == word]
        for i, text in enumerate(texts):
            s.load(state)
            s.write(address(text), text.replace("%d", "999").replace("%s", "Nendoroid Generation").encode() + b"\0")
            for pointer in pointers:
                s.write(pointer, struct.pack("<I", address(text)))
            s.wait(190)
            s.shot(f"dialog{i}")
        s.also = texts
    return s


JOBS["firmware"] = (firmware, None, dict(crop=(90, 20, 300, 230), cols=5))


# --- running
def run_job(name):
    function, state, _ = JOBS[name]
    t0, trouble = time.time(), ""
    out = folder(name)
    for attempt in range(2):
        try:
            if state:
                with Stage(ISO, out, state=STATES / f"{state}.ppst") as s:
                    function(s)
            else:
                s = function(out)
            break
        except Exception as error:
            trouble = f"{type(error).__name__}: {error}"
    else:
        return name, 0, round(time.time() - t0), trouble
    for left in out.glob("*.ppst"):
        left.unlink()
    shown = {int(line.split()[1], 16) for line in (out / "log.txt").read_text("utf-8").splitlines()}
    drawn = (out / "drawn.txt").read_text("utf-8")  # a name can be the start of a longer line: "Triple Burst LV 1"
    missing = [t for t in dict.fromkeys(s.expected) if stage.key(t) not in shown
               and compose.TOKEN.sub("", t).strip() and repr(t)[:-1] not in drawn]
    trouble = f"{len(missing)} texts were not drawn: {missing[:3]}" if missing else ""
    return name, len(s.shots), round(time.time() - t0), trouble


def sheet(files, out, crop=(0, 0, 480, 272), cols=3, rows=4, zoom=1, limit=(1000, 768)):
    """Contact sheets of cropped frames, OUT_NNN.png. Returns how many. They hold at most cols x rows frames and `limit`
    pixels: a picture over 2048 x 768 is shrunk before the reviewer sees it, and each goes out beside the original's."""
    from PIL import Image

    x, y, w, h = crop
    size = round(w * zoom), round(h * zoom)
    cols, frames = min(cols, max(1, limit[0] // (size[0] + 6))), cols * rows
    rows = min(-(-frames // cols), limit[1] // (size[1] + 6))
    parts = range(0, len(files), cols * rows)
    for number_, part in enumerate(parts):
        some = files[part:part + cols * rows]
        page = Image.new("RGB", (cols * (size[0] + 6), -(-len(some) // cols) * (size[1] + 6)), (90, 0, 90))
        for i, f in enumerate(some):
            with Image.open(f) as im:
                tile = im.convert("RGB").crop((x, y, x + w, y + h))
            if zoom != 1:
                tile = tile.resize(size, Image.LANCZOS)
            page.paste(tile, (i % cols * (size[0] + 6), i // cols * (size[1] + 6)))
        page.save(f"{out}_{number_:03d}.png")
    return len(parts)


def folder(name):
    """Where a job's frames go. Jobs named GROUP__x share the sheets of GROUP, whose folder theirs are in: qa_gate.py
    takes the first folder as the scene when it works out what to tour again."""
    return OUT / name.replace("__", "/")


def sheets(jobs):
    """Rewrites the sheets of these jobs: sheet_NNN.png in the job's or group's folder."""
    total = 0
    for group in dict.fromkeys(name.split("__")[0] for name in jobs):
        same = [name for name in JOBS if name.split("__")[0] == group]
        frames = [f for name in same for f in sorted(folder(name).glob("[0-9]*.png"))]
        for old in (OUT / group).glob("sheet_*.png"):
            old.unlink()
        look = dict(JOBS[same[0]][2])
        every = look.pop("every", 1)
        if every > 1:  # a list walked row by row: one frame per page of the list, and every row's help line
            total += sheet(frames, OUT / group / "sheet_help", crop=(0, 246, 480, 26), cols=2, rows=36)
        total += sheet(frames[::every], OUT / group / "sheet", **look)
    print(f"{total} sheets")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jobs", nargs="*", help="job names; scenes = all the scenes__ jobs")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--workers", type=int, default=5)
    ap.add_argument("--jp", action="store_true")
    ap.add_argument("--sheets", action="store_true", help="only build the sheets")
    a = ap.parse_args()
    unknown = [n for n in a.jobs if not any(n in (j, j.split("__")[0]) for j in JOBS)]
    if unknown:
        ap.error(f"no such job: {unknown}")
    jobs = [n for n in JOBS if not a.jobs or n in a.jobs or n.split("__")[0] in a.jobs]
    if a.list:
        print(*jobs, sep="\n")
        return 0
    failed = 0
    if not a.sheets:
        with ProcessPoolExecutor(a.workers) as pool:
            for name, shots, seconds, trouble in pool.map(run_job, jobs):
                print(f"{name}: {shots} shots ({seconds}s){' FAIL ' if trouble else ''}{trouble}", flush=True)
                failed += bool(trouble)
    sheets(jobs)
    return int(bool(failed))


if __name__ == "__main__":
    sys.exit(main())
