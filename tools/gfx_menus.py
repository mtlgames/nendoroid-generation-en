"""Menu words (g0385 and its DLC copy g0230), field HUD prompts (g0379), intermission area names (g0232) and the Data
Install screen (g0247)."""
from PIL import Image

import gfx
from letter import clear, label

WHITE = (255, 255, 255)

# Menu atlas: white round letters, dark grey outline, soft fade.
DARK = (49, 49, 51)
WORD = dict(font="extrabold", size=13, fill=WHITE, layers=[(1.5, DARK)], glow=(1, (47, 47, 47, 120)))
TAB = dict(WORD, size=14.5, layers=[(2, DARK)])
STAMP = dict(font="extrabold", size=18, fill=WHITE)

# Field HUD: white with a black outline.
HUD = dict(font="extrabold", size=12.5, fill=WHITE, layers=[(1.4, (0, 0, 0))])

# Area names: gradient, brown outline inside a white one, black shadow.
BROWN = (48, 31, 0)
ORANGE = [(250, 236, 19), (255, 130, 1)]
PURPLE = [(133, 93, 255), (236, 70, 255)]
BLUEGREY = [(63, 84, 142), (155, 148, 227)]
AREA = dict(font="extrabold", size=15.5, layers=[(1.6, BROWN), (3.8, WHITE)], shadow=(1, 1.5, 0.6, (0, 0, 0, 150)))

# Data Install: white with a grey outline.
GREY = (76, 76, 76)
PROMPT = dict(font="extrabold", size=12.5, fill=WHITE, layers=[(1.5, GREY)], glow=(1, (80, 80, 80, 120)))


PAD = 8


def tile(text, style, w, h, inset=(0, 0), **kw):
    """One label on its own w x h picture, inset = (left, right) pixels kept free. Nothing reaches the neighbouring
    sprites. It is drawn with a margin and cut out, because label()'s outline wraps around the picture's edges."""
    big = Image.new("RGBA", (w + 2 * PAD, h + 2 * PAD))
    label(big, text, style, (PAD + inset[0], PAD, w - sum(inset), h), **kw)
    out = big.crop((PAD, PAD, PAD + w, PAD + h))
    solid = big.getchannel("A").point(lambda v: 255 * (v > 160))
    solid.paste(0, (PAD, PAD, PAD + w, PAD + h))
    if solid.getbbox():
        raise ValueError(f"{text!r} is cut off by its {w}x{h} rectangle")
    return out


def put(img, text, style, box, **kw):
    x, y, w, h = box
    img.alpha_composite(tile(text, style, w, h, **kw), (x, y))


def words(img):
    """The words both menu atlases have, at the same places."""
    for box in [(112, 22, 56, 17), (78, 112, 44, 14), (106, 216, 36, 16), (240, 48, 16, 16), (136, 50, 36, 20),
                (176, 50, 36, 20), (214, 50, 36, 20), (56, 126, 56, 28), (56, 156, 56, 26), (110, 184, 64, 16),
                (106, 200, 68, 16)]:
        clear(img, box)
    # "Party Members" is one line cut into two sprites: 56 px at (112,23) and 44 px at (78,112).
    line = tile("Party Members", WORD, 100, 16, align="l", dy=-1)
    img.paste(line.crop((0, 0, 56, 16)), (112, 23))
    img.paste(line.crop((56, 1, 100, 15)), (78, 112))
    put(img, "Stats", TAB, (136, 50, 36, 20))
    put(img, "Gear", TAB, (176, 50, 36, 20))
    put(img, "Skills", TAB, (214, 50, 36, 20))
    put(img, "Accept", STAMP, (57, 126, 54, 28))
    put(img, "Give Up", STAMP, (56, 156, 56, 26))
    put(img, "Attacker", WORD, (110, 184, 64, 16))
    put(img, "Performer", WORD, (106, 200, 68, 16))


def g0385():
    img = gfx.original("g0385")
    # pieces no sprite shows any more
    for box in [(116, 216, 26, 16), (4, 24, 28, 10), (4, 78, 28, 10), (204, 24, 52, 16), (28, 112, 28, 16)]:
        clear(img, box)
    words(img)
    put(img, "Main", WORD, (106, 216, 36, 16), align="r")
    put(img, "Sub", WORD, (28, 112, 28, 16), align="r")
    put(img, "Mission", WORD, (204, 24, 52, 16))
    gfx.save("g0385", img)


def g0230():
    """The DLC copy: dlc.ana shows none of these words, so no sprite edits."""
    img = gfx.original("g0230")
    clear(img, (118, 216, 24, 16))
    words(img)
    gfx.save("g0230", img)


def g0379():
    img = gfx.original("g0379")
    for box in [(0, 12, 56, 16), (56, 12, 32, 16), (0, 30, 54, 14), (56, 28, 32, 16)]:
        clear(img, box)
    # one baseline for all four, a pixel up so the outline under "p" stays inside
    put(img, "Examine", HUD, (0, 12, 56, 16), align="l", dy=-1)
    put(img, "Up", HUD, (56, 12, 32, 16), align="l", dy=-1)
    put(img, "Menu", HUD, (0, 30, 54, 14), align="l", dy=-0.5)
    put(img, "Down", HUD, (56, 28, 32, 16), align="l", dy=-1)
    gfx.save("g0379", img)


def g0232():
    img = gfx.original("g0232")
    for text, fill, box in [
        ("Nendoro Academy", ORANGE, (0, 0, 128, 32)),
        ("Nendoro Forest", ORANGE, (128, 0, 128, 32)),
        ("Nendoro Cave", ORANGE, (0, 32, 128, 32)),
        ("Nendoro Temple", ORANGE, (130, 66, 124, 28)),
        ("Real Forest", PURPLE, (8, 96, 112, 32)),
        ("Mysterious Cavern", BLUEGREY, (0, 160, 138, 30)),
        ("Negakurai Castle", PURPLE, (0, 192, 128, 32)),
        ("Negakurai Labyrinth", PURPLE, (0, 224, 136, 32)),
    ]:
        clear(img, box)
        x, y, w, h = box
        clear(img, box)
        put(img, text, dict(AREA, fill=fill), box, inset=(1, 2), dy=-0.5, min_xscale=0.7)
    gfx.save("g0232", img)


def vertical(img, lines, box, pitch):
    """Lines of text turned a quarter clockwise into box = (x, y, w, h); the first line ends up on the right."""
    x, y, w, h = box
    flat = Image.new("RGBA", (h, w))
    top = (w - pitch * len(lines)) // 2
    for i, text in enumerate(lines):
        put(flat, text, PROMPT, (0, top + i * pitch, h, pitch))
    clear(img, box)
    img.paste(flat.transpose(Image.Transpose.ROTATE_270), (x, y))


def g0247():
    img = gfx.original("g0247")
    clear(img, (154, 0, 38, 20))
    put(img, "Next", PROMPT, (154, 0, 38, 20), align="l")
    clear(img, (197, 238, 59, 18))
    put(img, "Cancel", PROMPT, (197, 238, 59, 18), align="l")
    vertical(img, ["Saving.", "Do not remove the storage media."], (206, 2, 38, 226), 18)
    vertical(img, ["Save complete."], (170, 88, 18, 148), 18)
    gfx.save("g0247", img)


def main():
    for texture in (g0385, g0230, g0379, g0232, g0247):
        texture()
