"""Minigame callouts of Nendoroid Communication (pkdata/ndch.kpd): Look-That-Way, the face quiz, the flag game, the
timing banners and the mood gauge. The callout words are placed by gfx/games.ana.tsv."""
from PIL import Image, ImageDraw

import gfx
from letter import clear, label

WHITE = (255, 255, 255)
DARK = (35, 35, 35)
ORANGE = [(249, 234, 20), (241, 92, 2)]
GREEN = [(250, 255, 102), (26, 255, 75)]
RED = [(254, 127, 217), (238, 12, 22)]
PALE = [(255, 255, 255), (175, 235, 255)]
CYAN = [(21, 238, 230), (21, 238, 230), (22, 111, 239)]
MG = [(250, 252, 105), (17, 207, 244)]
TEAL = [(177, 239, 214), (16, 114, 147)]

CALL = dict(font="extrabold", size=40, xscale=0.82, layers=[(2.5, DARK), (5.5, WHITE)],
            shadow=(2.5, 3, 0.8, (0, 0, 0, 190)))
FLAG = dict(CALL, size=34, xscale=0.98, layers=[(2.5, DARK), (5, WHITE)], shadow=(2, 2, 0.6, (0, 0, 0, 190)))
BANNER = dict(CALL, size=42, xscale=0.9)
RESULT = dict(font="extrabold", size=34, xscale=0.76, layers=[(2.5, DARK), (5, WHITE)],
              shadow=(2, 2, 1, (0, 0, 0, 110)))
MOOD = dict(font="extrabold", size=25, fill=(254, 173, 0), layers=[(2.5, (33, 33, 32)), (4.5, WHITE)])


def word(img, text, style, cell, dy=0.0):
    """Centre one word in cell = (x, y, w, h). Drawn on a larger canvas first, so an outline that doesn't fit raises
    instead of wrapping to the far edge."""
    x, y, w, h = cell
    pad = 20
    canvas = Image.new("RGBA", (w + 2 * pad, h + 2 * pad))
    label(canvas, text, style, (pad + 1, pad, w - 4, h), dy=dy)
    ink = canvas.getchannel("A").point(lambda v: 255 * (v > 24)).getbbox()
    if ink[0] < pad or ink[1] < pad or ink[2] > pad + w or ink[3] > pad + h:
        raise ValueError(f"{text!r}: ink {ink} leaves the cell {w}x{h} (pad {pad})")
    img.alpha_composite(canvas.crop((pad, pad, pad + w, pad + h)), (x, y))


def blank(gid, *boxes):
    img = gfx.original(gid)
    for box in boxes or [(0, 0, img.width, img.height)]:
        clear(img, box)
    return img


def g0387():
    img = blank("g0387", (0, 92, 148, 44))
    word(img, "Too bad...", dict(RESULT, fill=TEAL), (0, 92, 148, 44), dy=-2)
    gfx.save("g0387", img)


def g0388():
    img = blank("g0388")
    for text, colour, cell in (("Rock, Paper,", ORANGE, (0, 0, 256, 64)),
                               ("Scissors!", ORANGE, (0, 64, 166, 64)),
                               ("way!", GREEN, (166, 64, 90, 64)),
                               ("It's a tie!", ORANGE, (0, 128, 180, 64)),
                               ("Look", GREEN, (0, 192, 96, 64)),
                               ("that", GREEN, (96, 192, 92, 64))):
        word(img, text, dict(CALL, fill=colour), cell, dy=-3)
    gfx.save("g0388", img)


def g0389():
    img = blank("g0389")
    word(img, "Again!", dict(CALL, fill=ORANGE), (0, 0, 128, 64), dy=-3)
    gfx.save("g0389", img)


# flag calls: one cell per word
FLAG_WORDS = (("White", PALE, (0, 0, 128, 42)), ("lower!", CYAN, (128, 0, 128, 42)),
              ("raise!", CYAN, (0, 42, 128, 42)), ("down!", CYAN, (128, 42, 128, 42)),
              ("don't", CYAN, (0, 84, 128, 42)), ("Red", RED, (128, 84, 128, 42)))


def g0394():
    img = blank("g0394")
    for text, colour, cell in FLAG_WORDS:
        word(img, text, dict(FLAG, fill=colour), cell)
    gfx.save("g0394", img)


def g0395():
    img = blank("g0395")
    word(img, "up!", dict(FLAG, fill=CYAN), (0, 0, 128, 64), dy=-3)
    gfx.save("g0395", img)


# face quiz buttons: centre of each disc, the word, the ring and the letter colour
FACES = (("Joy", (61.5, 22), (255, 208, 65), (254, 225, 128), 17),
         ("Anger", (22, 61), (255, 93, 63), (252, 140, 145), 14),
         ("Sorrow", (101.5, 61), (64, 167, 254), (150, 200, 252), 13),
         ("Fun", (61.5, 101.5), (168, 255, 86), (126, 253, 130), 17))
INNER = (255, 249, 244)


def disc_face(img, src, cx, cy, ring):
    """Remove the kanji: redraw the coloured ring and the pale face, and mend the white rim where its outline covered
    it with the pixels the rim has at the same radius beside the disc's middle."""
    z = 8
    size = 40
    ox, oy = int(cx) - 20, int(cy) - 20
    face = Image.new("RGBA", (size * z, size * z))
    d = ImageDraw.Draw(face)
    for radius, colour in ((15.6, ring), (13.6, INNER)):
        d.ellipse(((cx - ox + .5 - radius) * z, (cy - oy + .5 - radius) * z,
                   (cx - ox + .5 + radius) * z, (cy - oy + .5 + radius) * z), fill=colour + (255,))
    face = face.resize((size, size), Image.BOX)
    px, old = img.load(), src.load()
    for y in range(oy, oy + size):
        for x in range(ox, ox + size):
            r = ((x - cx) ** 2 + (y - cy) ** 2) ** .5
            red, green, blue, alpha = old[x, y]
            if 15.2 < r <= 18 and abs(x - cx) < 14 and abs(y - cy) < 14 and alpha > 250 and max(red, green, blue) < 150:
                sx = cx + (r if x >= cx else -r)
                px[x, y] = old[round(sx), round(cy)]
    for y in range(oy, oy + size):
        for x in range(ox, ox + size):
            r, g, b, a = face.getpixel((x - ox, y - oy))
            if a:
                under = px[x, y]
                px[x, y] = tuple(round(n * a / 255 + u * (1 - a / 255)) for n, u in zip((r, g, b), under[:3])) + (
                    max(a, under[3]),)


def g0391():
    src = gfx.original("g0391")
    img = src.copy()
    for text, (cx, cy), ring, fill, size in FACES:
        disc_face(img, src, cx, cy, ring)
    for text, (cx, cy), ring, fill, size in FACES:
        style = dict(font="extrabold", size=size, fill=fill, layers=[(1, (0, 0, 0)), (2, (0, 0, 0))], xscale=0.9)
        wide = 37
        label(img, text, style, (round(cx + .5 - wide / 2), round(cy) - 11, wide, 22), min_xscale=0.68)
    gfx.save("g0391", img)


def g0399():
    img = blank("g0399", (0, 0, 156, 64), (0, 64, 204, 64), (0, 128, 156, 64))
    word(img, "Finish", dict(BANNER, fill=MG), (2, 0, 152, 64), dy=-3)
    word(img, "Ready...", dict(BANNER, fill=MG), (2, 64, 200, 64), dy=-3)
    word(img, "Go!", dict(BANNER, fill=MG), (2, 128, 152, 62), dy=-3)
    gfx.save("g0399", img)


def g0402():
    img = blank("g0402", (80, 192, 80, 34))
    word(img, "Mood", MOOD, (80, 192, 80, 31))
    gfx.save("g0402", img)


TEXTURES = [g0387, g0388, g0389, g0391, g0394, g0395, g0399, g0402]


def main():
    for texture in TEXTURES:
        texture()
