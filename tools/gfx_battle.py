"""Battle textures: GAME OVER letters, HUD and result labels, ambush banners, stat and ailment words.

g0020 and g0028 are letters or word pieces that move one by one, so the drawing also writes gfx/battle.ana.tsv and
gfx/battle.rects.tsv from the layout it uses (main() writes both).
"""
from math import asin, cos, radians, sin

from PIL import Image

import gfx
from letter import clear, label, margin, width

WHITE = (255, 255, 255)

RECTS = {
    "g0020": [(0, 0, 104, 128), (104, 56, 24, 72)],
    "g0022": [(78, 98, 42, 20), (137, 98, 52, 20), (192, 112, 8, 8)],
    "g0026": [(2, 2, 100, 36)],
    "g0028": [(0, 0, 360, 128)],
    "g0038": [(0, 0, 128, 128)],
    "g0040": [(0, 0, 128, 128)],
    "g0046": [(70, 48, 58, 24), (0, 72, 102, 24), (0, 96, 110, 24)],
    "g0047": [(28, 0, 36, 22), (0, 22, 50, 20)],
}
SPRITES = []  # rows of battle.ana.tsv


def move(gid, old, new, dx, dy, which=""):
    row = [gid, ",".join(map(str, old)), ",".join(map(str, new)), f"{dx},{dy}"]
    SPRITES.append("\t".join(row + ([which] if which else [])))


# ---- g0020 GAME OVER ------------------------------------------------------------------------------------------------

GLOSS = [(214, 255, 255), (120, 254, 255), (80, 244, 254), (62, 226, 250), (112, 182, 255), (78, 144, 242), (52, 112, 224)]
GAME_OVER = dict(font="extrabold", size=54, xscale=0.545, fill=GLOSS,
                 layers=[(1.2, (78, 134, 228)), (2.8, (66, 88, 128)), (5, WHITE)], shadow=(0, 2, 0.8, (25, 32, 47, 190)))
TALL = 58


def g0020():
    old = gfx.original("g0020")
    img = old.copy()
    for box in RECTS["g0020"]:
        clear(img, box)

    w = {c: round(width(c, GAME_OVER)) + 1 for c in "GAMEOVR"}
    gap = 5  # transparent pixels between E and O: the word space
    cells, x = {}, 0
    for c in "GMV":
        cells[c] = (x, 0, w[c], TALL)
        x += w[c]
    assert x <= 104, f"first row is {x} wide"
    x = 0
    for c in "AR":
        cells[c] = (x, 62, w[c], TALL)
        x += w[c]
    eo = (x, 62, w["E"] + gap + w["O"], TALL)
    assert x + eo[2] <= 128, f"second row is {x + eo[2]} wide"
    cells["E"] = (x, 62, w["E"], TALL)
    for c, box in cells.items():
        label(img, c, GAME_OVER, box, min_xscale=0.5)
    label(img, "O", GAME_OVER, (x + w["E"] + gap, 62, w["O"], TALL), min_xscale=0.5)
    gfx.save("g0020", img)

    # The seven records of a frame, left to right. They sit on a circle of radius 288, 10 degrees apart (the last,
    # settled frame: 30, 20 .. -30 degrees). Place the English by moving each record along that circle.
    slots = [(0, 8, 56, 60), (56, 0, 48, 24), (56, 24, 50, 56), (0, 68, 50, 58), (56, 0, 48, 24), (56, 80, 56, 48),
             (56, 0, 48, 24)]
    pictures = [cells["G"], cells["A"], cells["M"], eo, cells["V"], cells["E"], cells["R"]]
    space = -4  # the white outlines overlap, so that only the E-O gap reads as a space
    centres, left = [], 0
    for p in pictures:
        centres.append(left + p[2] / 2)
        left += p[2] + space
    middle = (left - space) / 2
    # the English is narrower than the Japanese, so it takes a tighter circle whose slope still fits the letters' tilt
    radius = max(middle - centres[0], centres[-1] - middle) / sin(radians(27))
    for k, (slot, picture) in enumerate(zip(slots, pictures)):
        angle = radians(30 - 10 * k)
        was, now = -288 * sin(angle), centres[k] - middle
        dx = round(now - was)
        dy = round(radius * (cos(asin(now / radius)) - 1) - 288 * (cos(angle) - 1))
        for frame in range(22):
            move("g0020", slot, picture, dx, dy, f"#{frame * 7 + k}")


# ---- g0022, g0026 HUD ------------------------------------------------------------------------------------------------

SKILL = dict(font="extrabold", size=14, fill=WHITE, layers=[(2, (21, 20, 17))])


def g0022():
    img = gfx.original("g0022")
    for box in RECTS["g0022"]:  # the second one is the small counter word, left empty
        clear(img, box)
    # 42 px cannot hold the words: the sprite moves to a wider free cell and grows to the left of the Japanese
    label(img, "Skill Lv.", SKILL, (137, 98, 52, 20))
    move("g0022", (78, 98, 42, 20), (137, 98, 52, 20), -2, 0)  # clear of the screen's left edge
    gfx.save("g0022", img)


OUTFIT = dict(font="extrabold", size=27, skew=0.18, fill=[(130, 130, 130), (195, 195, 195), (255, 255, 255)],
              layers=[(2.5, (50, 50, 50)), (4.8, WHITE)], shadow=(1.5, 2, 0.7, (20, 10, 20, 120)))


def g0026():
    img = gfx.original("g0026")
    clear(img, (2, 2, 100, 36))
    label(img, "OUTFIT", OUTFIT, (2, 2, 97, 33))
    gfx.save("g0026", img)


# ---- g0028 ambush banners --------------------------------------------------------------------------------------------

SURPRISE = dict(font="extrabold", size=50, xscale=0.78,
                fill=[(255, 184, 124), (255, 112, 40), (254, 84, 39), (190, 84, 130), (104, 112, 255)],
                layers=[(3.2, (81, 22, 65)), (6.6, WHITE)])
FIRST = dict(font="extrabold", size=50, xscale=0.8, skew=0.15,
             fill=[(250, 252, 104), (214, 246, 126), (130, 228, 180), (24, 209, 240), (6, 200, 250)],
             layers=[(3.2, (0, 47, 117)), (6.6, WHITE)])
# Cut as Sur|prise |At|tack|! : the fifth sprite stays "!" alone, as the game tilts it.
SURPRISE_TEXT = "Surprise Attack!"
SETTLED = [(-133, 2), (-56, -13), (22, 3), (92, -13), (155, 7)]  # where the five sprites come to rest, at scale 1.1


def g0028():
    img = gfx.original("g0028")
    clear(img, (0, 0, 360, 128))
    # one line of lettering, cut into the five sprites between letters and set edge to edge where they come to rest
    squeeze = label(img, SURPRISE_TEXT, SURPRISE, (0, 0, 360, 64), min_xscale=0.6)

    def advance(text):
        return (width(text, SURPRISE) - 2 * margin(SURPRISE)) * squeeze / SURPRISE["xscale"]

    left = (360 - advance(SURPRISE_TEXT)) / 2
    ends = [advance("Sur"), (advance("Surprise") + advance("Surprise ")) / 2, advance("Surprise At"),
            advance("Surprise Attack")]
    cuts = [0] + [round(left + e) for e in ends] + [360]
    for i, (x, y) in enumerate(SETTLED):
        u, w = cuts[i], cuts[i + 1] - cuts[i]
        assert w > 0
        move("g0028", (72 * i, 0, 72, 64), (u, 0, w, 64), round(1.1 * (u + w / 2 - 180) - x, 2), -3 - y)
    label(img, "First Strike!", FIRST, (0, 64, 360, 64))
    gfx.save("g0028", img)


# ---- g0038, g0040 words drawn by code from fixed rectangles ----------------------------------------------------------

STAT = dict(font="extrabold", size=16.5, fill=(0, 117, 39), layers=[(2, WHITE)], shadow=(0, 1.5, 0.4, (10, 69, 30)))


def g0038():
    img = gfx.original("g0038")
    clear(img, (0, 0, 128, 128))
    for text, box in [("Attack", (0, 0, 64, 32)), ("Defense", (64, 0, 64, 32)), ("Agility", (0, 32, 64, 32)),
                      ("Evasion", (64, 32, 64, 32)), ("Mind", (0, 64, 44, 32)), ("Charm", (44, 64, 40, 32)),
                      ("Luck", (84, 64, 44, 32)), ("Accuracy", (0, 96, 64, 32)), ("Critical", (64, 96, 64, 32))]:
        label(img, text, STAT, box, min_xscale=0.65)
    gfx.save("g0038", img)


AILMENTS = [  # text, rectangle, gradient, outline
    ("Smitten", (18, 0, 94, 24), [(255, 200, 250), (252, 161, 244), (248, 112, 238)], (118, 19, 116)),
    ("Timid", (8, 24, 48, 24), [(110, 214, 236), (54, 162, 214), (90, 136, 238), (130, 174, 244)], (4, 53, 108)),
    ("Angry", (64, 24, 48, 24), [(240, 248, 56), (242, 170, 36), (241, 108, 30)], (110, 24, 6)),
    ("Crying", (8, 48, 48, 24), [(70, 244, 226), (44, 224, 212), (34, 170, 186)], (10, 75, 110)),
    ("Tinnitus", (56, 48, 72, 24), [(84, 44, 196), (138, 24, 208), (214, 44, 242)], (43, 2, 87)),
    ("Motivated", (8, 72, 72, 24), [(228, 244, 56), (170, 218, 62), (100, 192, 88)], (34, 83, 3)),
    ("Asleep", (80, 72, 48, 24), [(46, 80, 108), (92, 126, 146), (130, 170, 184)], (9, 40, 70)),
    ("Shocked", (16, 96, 88, 24), [(224, 90, 204), (130, 80, 194), (37, 102, 216)], (43, 2, 87)),
]


def g0040():
    img = gfx.original("g0040")
    clear(img, (0, 0, 128, 128))
    for text, box, fill, edge in AILMENTS:
        style = dict(font="extrabold", size=18, fill=fill, layers=[(1.8, edge)])
        label(img, text, style, box, min_xscale=0.65)
    gfx.save("g0040", img)


# ---- g0046, g0047 battle result --------------------------------------------------------------------------------------

def result_style(fill):
    return dict(font="extrabold", size=15, fill=fill, layers=[(1.7, (53, 53, 53)), (3.2, WHITE)],
                shadow=(0, 1, 0.6, (30, 20, 30, 140)))


def g0046():
    img = gfx.original("g0046")
    for box in RECTS["g0046"]:
        clear(img, box)
    label(img, "EXP", result_style([(120, 247, 183), (63, 244, 153), (55, 200, 125)]), (70, 48, 58, 24))
    label(img, "Outfits Won", result_style([(255, 224, 90), (255, 212, 63), (214, 170, 40)]), (1, 72, 100, 24), align="l")
    move("g0046", (0, 72, 76, 24), (0, 72, 102, 24), 13, 0)  # wider, same left edge on the screen
    label(img, "Items Won", result_style([(255, 176, 110), (255, 150, 78), (214, 116, 56)]), (1, 96, 108, 24), align="l")
    gfx.save("g0046", img)


BUTTON = dict(font="extrabold", size=15, fill=WHITE, layers=[(2, (66, 66, 66))])


def g0047():
    img = gfx.original("g0047")
    for box in RECTS["g0047"]:
        clear(img, box)
    label(img, "End", BUTTON, (28, 0, 36, 22))
    label(img, "Next", BUTTON, (0, 22, 50, 20))
    gfx.save("g0047", img)


def main():
    SPRITES.clear()
    for draw in (g0020, g0022, g0026, g0028, g0038, g0040, g0046, g0047):
        draw()
    rows = ["\t".join([g] + [",".join(map(str, b)) for b in boxes]) for g, boxes in RECTS.items()]
    (gfx.GFX / "battle.rects.tsv").write_text("\n".join(rows) + "\n", "utf-8", newline="\n")
    head = "# written by tools/gfx_battle.py (g0020: one row per letter record; g0028: the five flying pieces)\n"
    (gfx.GFX / "battle.ana.tsv").write_text(head + "\n".join(SPRITES) + "\n", "utf-8", newline="\n")
