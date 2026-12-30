"""Battle tutorial cards g0048, g0079-g0085 (plain 512x256 textures, no sprite edits)."""
from collections import Counter
from functools import lru_cache

import gfx
from gfx_cards import BODY, LINE, body, heading, restore, title
from letter import WHITE, fill_cols, fill_rows, label, width

# ---- Gumako's speech bubble: a checker that repeats every 32 rows and fades towards the middle ----------------------

BUBBLE = (83, 70, 200, 144)
BUBBLE_CARDS = ("g0048", "g0083", "g0084")


def _bubble_colour(c):
    return 185 < c[0] <= 232 and c[1] > 225 and c[2] > 232


def _cell(y):
    """0 or 1: which half of the 32-row checker a row is in (cells start at rows 5 and 21 of each 32)."""
    return (y - 5) % 32 // 16


@lru_cache(None)
def _bubble_samples():
    """{(x, cell): the commonest clean colour} over all three bubble cards."""
    seen = {}
    for gid in BUBBLE_CARDS:
        px = gfx.original(gid).load()
        for y in range(58, 220):
            for x in range(BUBBLE[0], BUBBLE[0] + BUBBLE[2]):
                if _bubble_colour(px[x, y]):
                    seen.setdefault((x, _cell(y)), Counter())[px[x, y]] += 1
    return {k: v.most_common(1)[0][0] for k, v in seen.items()}


def bubble(img):
    px, clean = img.load(), _bubble_samples()
    x, y, w, h = BUBBLE
    for j in range(y, y + h):
        for i in range(x, x + w):
            px[i, j] = clean[i, _cell(j)]


def speech(img, lines, y):
    body(img, lines, 89, y, 192)


# ---- g0079's dark teal panel: one colour per row, fading into the card at both ends ---------------------------------

def panel(img, box):
    px, src = img.load(), gfx.original("g0079").load()
    x, y, w, h = box

    def middle(row):
        for r in (row, row - 1, row + 1, row - 2, row + 2, row - 3, row + 3):
            teal = Counter(src[i, r] for i in range(90, 425 if r > 195 else 336)
                           if src[i, r][0] == 40 and src[i, r][1] > 80)
            if teal:
                return teal.most_common(1)[0][0]
        raise ValueError(f"no clean panel pixel near row {row}")

    ref_row, edge = 124, 65  # a row with no text; a column left of the panel
    ref_mid, ref_bg = middle(ref_row), src[edge, ref_row]
    for j in range(y, y + h):
        mid, bg = middle(j), src[edge, j]
        for i in range(x, x + w):
            a = 1.0
            if i < 90:
                a = min(max((ref_bg[1] - src[i, ref_row][1]) / (ref_bg[1] - ref_mid[1]), 0), 1)
            px[i, j] = tuple(round(b + (m - b) * a) for m, b in zip(mid, bg))


def line(img, text, x, y, w=None):
    label(img, text, BODY, (x, y - 10, w or width(text, BODY) + 2, 20), align="l", min_xscale=0.9)


# ---- mini screenshots -----------------------------------------------------------------------------------------------

DARK = (48, 48, 48)
MINI = dict(font="extrabold", size=10, fill=WHITE, layers=[(1.2, DARK)])


# ---- the cards ------------------------------------------------------------------------------------------------------

def g0048():
    img = gfx.original("g0048")
    title(img, "Battle Basics")
    bubble(img)
    speech(img, ["Whoa, it feels like they'll", "pounce any second, guma!", "",
                 "We can't just sit here", "and take it, guma!", "We'll fight back too, guma!"], 92)
    gfx.save("g0048", img)


def g0079():
    img = gfx.original("g0079")
    title(img, "Battle Basics")
    dpad = img.crop((93, 90, 113, 111))
    restore(img, (72, 56, 180, 30))
    restore(img, (78, 88, 240, 26))
    heading(img, "Team Commands", y=70)
    line(img, "Use", 94, 101)
    at = 94 + round(width("Use", BODY)) + 4
    img.paste(dpad, (at, 90))
    line(img, "to choose your team's action.", at + 24, 101)
    panel(img, (80, 127, 263, 66))
    panel(img, (80, 193, 320, 25))
    for y, command, what in ((137, "Fight", "Battle the enemy"), (161, "Run", "Flee from the enemy"),
                             (204, "Focus Attack", "All Attackers gang up on one")):
        line(img, command, 84, y)
        line(img, "... " + what, 181, y)
    line(img, "(This can fail)", 196, 180)
    # the "Fight" tag of the mini screenshot
    fill_rows(img, (401, 150, 36, 10))
    label(img, "Fight", MINI, (401, 149, 36, 12))
    gfx.save("g0079", img)


def g0080():
    img = gfx.original("g0080")
    title(img, "Focus Attack")
    restore(img, (78, 54, 231, 60))
    restore(img, (78, 114, 362, 45))
    restore(img, (78, 186, 362, 45))
    body(img, ["All your Attackers gang up", "on a single enemy."], 82, 66, 228)
    body(img, ["Besides damaging the enemy, you", "may also get outfit items."], 82, 124, 360)
    body(img, ["* This needs a set amount of Tension.", "(Build it up by landing hits and so on.)"], 82, 196, 360)
    gfx.save("g0080", img)


def g0081():
    img = gfx.original("g0081")
    title(img, "Focus Attack")
    restore(img, (72, 62, 186, 29))
    restore(img, (78, 91, 181, 80))
    restore(img, (78, 174, 219, 50))
    heading(img, "Just Hit Input", y=74)
    body(img, ["Just before a hit", "lands, press the", "button shown on", "the screen."], 82, 101, 177)
    body(img, ["Succeed to boost", "damage and outfit odds."], 82, 185, 213)
    # the banner of the mini screenshot: "Outfit" before GET!?
    fill_cols(img, (299, 190, 47, 15))
    label(img, "Outfit", dict(font="extrabold", size=11.5, fill=DARK, layers=[(1.5, WHITE)],
                              shadow=(1, 1, 0.5, (96, 64, 128, 150))), (300, 190, 46, 14), align="r")
    gfx.save("g0081", img)


def g0082():
    img = gfx.original("g0082")
    title(img, "Focus Attack")
    restore(img, (72, 58, 128, 30))
    restore(img, (78, 98, 189, 44))
    restore(img, (78, 152, 366, 66))
    heading(img, "Outfit GET!", y=71)
    body(img, ["You receive outfits", "on the results screen."], 82, 112, 185)
    body(img, ["A top? A skirt? Which outfit will it be?", "Finding out after the battle", "is part of the fun."],
         82, 166, 360)
    # the mini result screen
    fill_rows(img, (274, 89, 33, 13))
    label(img, "EXP", dict(MINI, fill=(80, 230, 150)), (275, 89, 32, 13), align="l")
    fill_rows(img, (274, 106, 40, 12))
    label(img, "Outfit", dict(MINI, fill=(255, 216, 40)), (275, 105, 40, 13), align="l")
    fill_cols(img, (338, 106, 66, 11))
    label(img, "Sailor Skirt", MINI, (336, 105, 70, 13))
    gfx.save("g0082", img)


def g0083():
    img = gfx.original("g0083")
    title(img, "Battle Basics")
    bubble(img)
    speech(img, ["Use all sorts of", "commands as you", "battle on, guma!", "",
                 "Now, when you're ready,", "let's try a real fight,", "gumaaa!"], 81)
    gfx.save("g0083", img)


def g0084():
    img = gfx.original("g0084")
    title(img, "The Performer's Role")
    bubble(img)
    speech(img, ["Haruhi-chan, a new", "\"Performer\", has joined", "the party, guma!", "",
                 "Haruhi-chan's support", "is super powerful,", "you know, guma!"], 82)
    gfx.save("g0084", img)


def g0085():
    img = gfx.original("g0085")
    title(img, "The Performer's Role")
    restore(img, (72, 56, 124, 30))
    restore(img, (94, 98, 204, 60))
    restore(img, (94, 158, 300, 46))
    heading(img, "Performer", y=69)
    body(img, ["Characters who have", "no combat ability,", "like Haruhi, can", "support their allies",
               "by putting on a \"performance\"."], 99, 109, 290)
    gfx.save("g0085", img)


CARDS = [g0048, g0079, g0080, g0081, g0082, g0083, g0084, g0085]
assert LINE == 19


def main():
    for card in CARDS:
        card()
