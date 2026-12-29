"""Group cards2: tutorial cards g0086-g0091, minigame rule cards g0390/g0392/g0397, boot screens g0420/g0421."""
from collections import Counter

from PIL import Image

import gfx
from gfx_cards import BODY, body, heading, restore, title
from letter import WHITE, fill_cols, label, margin, width

RED = dict(BODY, fill=(253, 46, 97))
SHOT = dict(font="extrabold", size=11.5, fill=WHITE, layers=[(1.2, (56, 56, 56))])


def line(img, x, y, parts, right=452):
    """One body line of several colours, [(text, style), ...]; y is its middle. Returns the right end."""
    for text, style in parts:
        label(img, text.strip(), style, (x, y - 10, right - x, 20), align="l", min_xscale=0.9)
        x += round(width(text.strip(), style) - 2 * margin(style)) + 4
    return x


# ---- tutorial cards -------------------------------------------------------------------------------------------------

def g0086():
    img = gfx.original("g0086")
    title(img, "The Performer's Role")
    restore(img, (72, 56, 130, 26))
    restore(img, (72, 86, 374, 144))
    heading(img, "Crystals", x=78)
    body(img, ["Some performances raise or lower", "the crystals of allies or enemies."], 77, 97, 368)
    body(img, ["You need crystals to use attack skills", "and performances. What's more,"], 77, 155, 368)
    for i, text in enumerate(["more crystals raise a character's abilities,", "and losing them lowers those abilities."]):
        line(img, 77, 193 + i * 19, [(text, RED)])
    gfx.save("g0086", img)


def g0087():
    img = gfx.original("g0087")
    title(img, "The Performer's Role")
    restore(img, (78, 62, 368, 66))
    restore(img, (78, 138, 260, 82))
    restore(img, (338, 138, 108, 30))
    body(img, ["At the end of each turn, crystals rise or fall", "on their own, back toward the base of 3.",
               "How much they change depends on Mood."], 83, 73, 363)
    body(img, ["Also, a Performer's \"Charge\""], 83, 150, 340)
    body(img, ["command raises how many", "crystals you gain at turn's end.",
               "*Only when below the base count."], 83, 169, 255)
    # the command name on the mini screenshot: its pale strip is one colour per column
    fill_cols(img, (398, 178, 36, 13))
    label(img, "Charge", SHOT, (394, 177, 42, 15))
    gfx.save("g0087", img)


def g0088():
    img = gfx.original("g0088")
    title(img, "The Performer's Role")
    restore(img, (78, 56, 120, 28))
    restore(img, (90, 89, 346, 43))
    restore(img, (78, 136, 120, 28))
    restore(img, (90, 170, 346, 62))
    heading(img, "Full Power!", x=83)
    body(img, ["When your crystals reach MAX,", "they won't decrease for a while."], 96, 100, 346)
    heading(img, "Crash!", y=148, x=83)
    body(img, ["Take a mental attack at zero crystals, and"], 96, 181, 350)
    line(img, 96, 200, [("you can't act for a while.", RED)])
    body(img, ["A single hit will also knock you out."], 96, 219, 350)
    gfx.save("g0088", img)


def g0089():
    img = gfx.original("g0089")
    title(img, "Union Skills")
    restore(img, (78, 70, 184, 138))
    body(img, ["A Union Skill is just", "what it sounds like:", "two or more allies",
               "team up to unleash", "a move with massive", "power. It's truly the",
               "strongest move of all!"], 83, 80, 180)
    gfx.save("g0089", img)


def g0090():
    img = gfx.original("g0090")
    title(img, "Union Skills")
    restore(img, (78, 56, 120, 28))
    restore(img, (90, 100, 356, 100))
    heading(img, "Tension", x=88)
    body(img, ["To unleash a Union Skill,"], 98, 110, 345)
    line(img, 98, 129, [("you must fill Tension all the way to MAX!", RED)])
    body(img, ["*Spend Tension on a Focus Attack"], 98, 167, 345)
    body(img, ["or a Union Skill? That's the key!"], 109, 186, 335)
    gfx.save("g0090", img)


def g0091():
    img = gfx.original("g0091")
    title(img, "Union Skills")
    restore(img, (78, 74, 196, 140))
    body(img, ["Once you use a", "Union Skill, Tension", "drops back to zero."], 83, 84, 190)
    body(img, ["So we recommend", "saving it for the", "moment that counts!"], 83, 160, 190)
    gfx.save("g0091", img)


# ---- minigame rule cards --------------------------------------------------------------------------------------------

def panel(img, top, bottom=225):
    """Empty the dark panel: each row is one colour in the middle and fades into the card at both ends."""
    old = img.copy().load()
    px = img.load()

    def middle(y):
        return Counter(old[i, y] for i in range(96, 420) if old[i, y][1] - old[i, y][0] > 40
                       and old[i, y][0] < 100).most_common(1)[0][0]

    ref, edge, mid = bottom - 1, old[70, bottom - 1], middle(bottom - 1)
    fade = {x: min(max((old[x, ref][1] - edge[1]) / (mid[1] - edge[1]), 0), 1) for x in range(72, 440)}
    for y in range(top, bottom):
        a, b = old[70, y], middle(y)
        for x, t in fade.items():
            px[x, y] = tuple(round(p + (q - p) * t) for p, q in zip(a, b))


def icon(img, source, box, x=None, y=None):
    """Put the button cut from box of the original back with its left edge at x and its middle at y."""
    bare = source.copy()
    panel(bare, box[1], box[1] + box[3])
    bx, by, bw, bh = box
    old, under = source.load(), bare.load()
    cut = Image.new("RGBA", (bw, bh))
    for j in range(bh):
        for i in range(bw):
            p, q = old[bx + i, by + j], under[bx + i, by + j]
            if sum(abs(a - b) for a, b in zip(p[:3], q[:3])) > 14:
                cut.putpixel((i, j), p)
    l, t, r, b = cut.getbbox()
    cut = cut.crop((l, t, r, b))
    x = bx + l if x is None else x
    y = by + (t + b) // 2 if y is None else y
    img.alpha_composite(cut, (x, y - cut.height // 2))
    return x + cut.width


def button(img, source, box, text, x=None, y=None):
    """A button and what it does: "(icon) ... text"."""
    right = icon(img, source, box, x, y)
    middle = box[1] + box[3] // 2 if y is None else y
    return line(img, right + 2, middle, [("\u2026" + text, BODY)])


def g0390():
    img = gfx.original("g0390")
    src = img.copy()
    title(img, "Basic Rules")
    restore(img, (72, 56, 164, 30))
    restore(img, (78, 86, 368, 45))
    panel(img, 136)
    heading(img, "Look Away!", x=78)
    body(img, ["Face a Nendoroid character at Look Away!", "The more you win, the higher their Mood!!"],
         88, 97, 362)
    rows = [146, 163, 180, 197, 214]
    line(img, 88, rows[0], [("Rock-Paper-Scissors", RED)])
    button(img, src, (178, 139, 22, 19), "Rock", 122, rows[1])
    button(img, src, (255, 139, 22, 19), "Scissors", 208, rows[1])
    button(img, src, (348, 139, 22, 19), "Paper", 326, rows[1])
    line(img, 88, rows[2], [("Look Away!", RED)])
    button(img, src, (218, 160, 22, 19), "Look left", 208, rows[2])
    button(img, src, (325, 160, 19, 19), "Look up", 326, rows[2])
    button(img, src, (218, 182, 22, 19), "Look right", 208, rows[3])
    button(img, src, (325, 182, 19, 19), "Look down", 326, rows[3])
    button(img, src, (262, 204, 34, 19), "End minigame", 281, rows[4])
    gfx.save("g0390", img)


def g0392():
    img = gfx.original("g0392")
    src = img.copy()
    title(img, "Basic Rules")
    restore(img, (72, 56, 164, 30))
    restore(img, (78, 86, 368, 62))
    panel(img, 152)
    heading(img, "Face Quiz", x=78)
    body(img, ["Don't let the body language fool you:", "read the character's face!!",
               "Watch out, since some won't match!"], 90, 98, 358)
    for box, text, x in [((137, 162, 19, 20), "Joy", 98), ((197, 162, 21, 20), "Anger", 170),
                         ((263, 162, 21, 20), "Sorrow", 257), ((329, 162, 19, 20), "Fun", 355)]:
        button(img, src, box, text, x, 172)
    button(img, src, (223, 196, 34, 19), "End minigame", 260, 205)
    gfx.save("g0392", img)


def g0397():
    img = gfx.original("g0397")
    src = img.copy()
    title(img, "Basic Rules")
    restore(img, (72, 56, 164, 30))
    restore(img, (78, 86, 368, 62))
    panel(img, 152)
    heading(img, "Flag Game", x=78)
    body(img, ["Move your flags quickly to match the calls!", "The higher your score,",
               "the more the character's Mood goes UP!!"], 90, 98, 358)
    button(img, src, (95, 156, 20, 20), "Raise white flag")
    button(img, src, (95, 177, 20, 20), "Lower white flag")
    button(img, src, (260, 156, 22, 20), "Raise red flag")
    button(img, src, (260, 177, 22, 20), "Lower red flag")
    button(img, src, (254, 200, 30, 19), "End minigame", 257, 210)
    gfx.save("g0397", img)


# ---- boot screens ---------------------------------------------------------------------------------------------------

def g0420():
    img = gfx.original("g0420")
    for x, y, w, h in [(96, 32, 292, 66), (97, 98, 301, 114), (130, 214, 232, 34)]:
        img.paste((255, 255, 255, 255), (x, y, x + w, y + h))
    grey = dict(font="bold", size=12.5, fill=(82, 82, 82))
    red = dict(grey, fill=(207, 0, 0))
    head = dict(font="extrabold", size=17, fill=(207, 0, 0))
    joke = dict(head, size=15)
    label(img, "Notice", head, (96, 31, 292, 22))
    rows = [
        [("Distributing or transmitting game software", grey)],
        [("over the Internet without the permission", grey)],
        [("of the rights holder is ", grey), ("an illegal act that", red)],
        [("violates Article 113, Paragraph 1 of the", red)],
        [("Copyright Act", red), (". Also, under the amended", grey)],
        [("Copyright Act, as of January 2010, downloading", grey)],
        [("what you know is an illegal Internet distribution", grey)],
        [("no longer counts as copying for private use,", grey)],
        [("and is now against the law.", grey)],
        [("We ask for your understanding and cooperation.", grey)],
    ]
    for i, parts in enumerate(rows):
        x, y = 98.0, 58 + i * 15.5
        for text, style in parts:
            label(img, text.rstrip(), style, (round(x), round(y) - 8, 398 - round(x), 16), align="l", min_xscale=0.9)
            x += width(text, style)
    label(img, "Illegal copies are a no-no, guma!!!", joke, (128, 220, 262, 24))
    gfx.save("g0420", img)


def g0421():
    img = gfx.original("g0421")
    last = img.crop((0, 203, 480, 221))
    black = (0, 0, 0, 255)
    for y, h in [(71, 19), (165, 56)]:
        img.paste(black, (0, y, 480, y + h))
    img.paste(last, (0, 222))
    style = dict(font="bold", size=15, fill=(255, 255, 255))
    for x, y, text in [(12, 80, "\u00a9Team Shanghai Alice"),
                       (12, 174, "\u00a92006 Nagaru Tanigawa, Noizi Ito / SOS Brigade"),
                       (12, 193, "\u00a92008 Noboru Yamaguchi, Media Factory /"),
                       (30, 212, "The Familiar of Zero Production Committee")]:
        label(img, text, style, (x, y - 10, 468 - x, 20), align="l")
    gfx.save("g0421", img)


CARDS = [g0086, g0087, g0088, g0089, g0090, g0091, g0390, g0392, g0397, g0420, g0421]


def main():
    for card in CARDS:
        card()
