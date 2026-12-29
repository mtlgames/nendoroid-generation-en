"""Title menu (g0425), Mission Clear (g0380), credits logo (g0418) and the arc title cards (g0248, g0249)."""
from PIL import Image

import gfx
from letter import label, width

WHITE, BLACK = (255, 255, 255), (0, 0, 0)
PAD = 16  # spare canvas round every label: label()'s outline wraps from one edge of its picture to the other

MENU = dict(font="extrabold", size=17.5, fill=[WHITE, (236, 236, 236), (130, 130, 130)], layers=[(3, (26, 10, 8))])

BROWN, SHADE = (48, 31, 0), (64, 64, 64, 191)
CLEAR = dict(font="extrabold", size=53, fill=[(250, 236, 18), (254, 190, 10), (254, 128, 0)],
             layers=[(3.5, BROWN), (7.5, WHITE)], shadow=(2, 4, 0.3, SHADE))
PALE = (255, 255, 220)
GLOW = dict(font="extrabold", size=53, fill=PALE, glow=(3, PALE + (215,)))

DARK = (20, 20, 20)
ARC = dict(font="fredoka", weight=700, wdth=75, size=40, track=0.5, fill=[(255, 240, 62), (250, 154, 62)],
           layers=[(3.75, DARK), (6.5, WHITE)])
WORLD = dict(ARC, fill=[(255, 165, 63), (250, 140, 62), (246, 65, 61)])
SMALL = dict(ARC, size=31)  # the "Arc" that stands for the small 編
SMALL_WORLD = dict(WORLD, size=31)

LOGO = dict(font="fredoka", weight=600, size=54, fill=BLACK)


def canvas(size, text, style, box, **kw):
    """One label on its own transparent picture of the given size; box is inside that picture."""
    w, h = size
    big = Image.new("RGBA", (w + 2 * PAD, h + 2 * PAD))
    x, y, bw, bh = box
    label(big, text, style, (x + PAD, y + PAD, bw, bh), **kw)
    return big


def fits(big, rect, what):
    """The part of a padded canvas that is rect = (x, y, w, h) of the label's picture; nothing may lie outside it."""
    x, y, w, h = rect
    ink = big.getchannel("A").point(lambda v: 255 * (v > 8)).getbbox()
    left, top, right, bottom = (v - PAD for v in ink)
    if left < x or top < y or right > x + w or bottom > y + h:
        raise ValueError(f"{what}: ink {(left, top, right, bottom)} leaves {rect}")
    return big.crop((x + PAD, y + PAD, x + PAD + w, y + PAD + h))


def g0425():
    img = gfx.original("g0425")
    for text, (x, y, w, h) in [("Downloadable Content", (0, 98, 208, 22)), ("Data Install", (0, 120, 168, 24)),
                               ("Options", (0, 144, 104, 24)), ("Continue", (0, 168, 104, 24)),
                               ("New Game", (0, 192, 104, 24))]:
        # One baseline relative to each sprite's middle, high enough to leave room for the p of Options.
        big = canvas((w, h), text, MENU, (0, 0, w, h), dy=-2.25 + (24 - h) / 2)
        img.paste(fits(big, (0, 0, w, h), text), (x, y))
    img.paste((0, 0, 0, 0), (0, 96, 208, 98))  # the top of the old outline, above the sprite
    gfx.save("g0425", img)


def g0380():
    img = gfx.original("g0380")
    # The last two are bits of the old shadow and glow that lie just outside the sprites.
    for rect in [(0, 0, 232, 64), (0, 64, 232, 64), (0, 130, 232, 60), (12, 192, 220, 64), (232, 0, 8, 64),
                 (0, 128, 232, 2)]:
        img.paste((0, 0, 0, 0), (rect[0], rect[1], rect[0] + rect[2], rect[1] + rect[3]))
    # The pale copy is the orange letters 128 px lower in the texture, as in the original.
    for text, y, pale in [("Mission", 0, (0, 130, 232, 60)), ("Clear!", 64, (12, 192, 220, 64))]:
        big = canvas((232, 64), text, CLEAR, (0, 0, 232, 64), dy=-2)
        img.paste(fits(big, (0, 0, 232, 64), text), (0, y))
        glow = canvas((232, 64), text, GLOW, (0, 0, 232, 64), dy=-2)
        local = (pale[0], pale[1] - y - 128, pale[2], pale[3])
        img.paste(fits(glow, local, text + " glow"), (pale[0], pale[1]))
    gfx.save("g0380", img)


def g0418():
    img = gfx.original("g0418")
    img.paste((255, 255, 255, 255), (68, 0, 294, 64))  # the chick icon ends left of this
    big = canvas((226, 64), "Nendoron", LOGO, (0, 0, 226, 64))
    img.alpha_composite(fits(big, (0, 0, 226, 64), "Nendoron"), (68, 0))
    gfx.save("g0418", img)


def arc_title(img, text, style, rect, left, right):
    """A title filling left..right of its sprite. It ends where the Japanese did, so "Arc" keeps its place after it."""
    x, y, w, h = rect
    img.paste((0, 0, 0, 0), (x, y, x + w, y + h))
    room = right - left
    stretch = min((room - 13) / (width(text, style) - 13), 1.15)
    big = canvas((w, h), text, dict(style, xscale=stretch), (left, 0, room, h), align="r", min_xscale=0.65)
    img.paste(fits(big, (0, 0, w, h), text), (x, y))


def arc_word(img, style, big_style, rect):
    """"Arc" in the sprite of the 編, on the titles' baseline."""
    x, y, w, h = rect
    img.paste((0, 0, 0, 0), (x, y, x + w, y + h))
    drop = 0.70 * (big_style["size"] - style["size"]) / 2
    big = canvas((w, h), "Arc", style, (8, 0, 56, h), dy=drop)
    img.paste(fits(big, (0, 0, w, h), "Arc"), (x, y))


def g0248():
    img = gfx.original("g0248")
    arc_title(img, "School Rumors", ARC, (0, 0, 256, 64), 4, 224)
    arc_title(img, "The Games", ARC, (0, 64, 256, 64), 18, 237)
    arc_title(img, "Treasure Hunt", ARC, (0, 128, 192, 64), 3, 184)
    arc_word(img, SMALL, ARC, (192, 128, 64, 64))
    arc_title(img, "Cake Making", ARC, (0, 192, 256, 64), 20, 234)
    gfx.save("g0248", img)


def g0249():
    img = gfx.original("g0249")
    arc_title(img, "Nendoro World", WORLD, (0, 0, 448, 64), 68, 378)
    arc_word(img, SMALL_WORLD, WORLD, (448, 0, 64, 64))
    gfx.save("g0249", img)


TEXTURES = [g0425, g0380, g0418, g0248, g0249]


def main():
    for texture in TEXTURES:
        texture()
