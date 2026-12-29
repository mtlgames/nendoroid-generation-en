"""Tutorial cards and minigame rule cards (512x256, drawn as three strips covering x 58-455, y 18-241)."""
import gfx
from letter import fill_rows, label

OUTLINE = (56, 56, 56)
WHITE = (255, 255, 255)
TITLE = dict(font="extrabold", size=18, fill=WHITE, layers=[(2, OUTLINE)], shadow=(1, 1, 1, OUTLINE + (160,)))
HEADING = dict(font="extrabold", size=17, fill=[(255, 214, 40), (255, 140, 0)], layers=[(2, OUTLINE)],
               shadow=(1, 1, 1, OUTLINE + (160,)))
BODY = dict(font="extrabold", size=14.5, fill=WHITE, layers=[(2, OUTLINE)], shadow=(1, 1, 1, OUTLINE + (160,)))
LINE = 19  # body line pitch


def title(img, text):
    """Rainbow header."""
    fill_rows(img, (130, 24, 250, 24))
    label(img, text, TITLE, (66, 24, 382, 22))


def restore(img, box, clean_x=70):
    """The card's open background: every row is one colour, taken from a column that never holds text."""
    x, y, w, h = box
    px = img.load()
    for j in range(y, y + h):
        for i in range(x, x + w):
            px[i, j] = px[clean_x, j]


def heading(img, text, y=68, x=82):
    label(img, text, HEADING, (x, y - 11, 360, 22), align="l")
    from PIL import ImageDraw
    from letter import width
    right = x + round(width(text, HEADING))
    ImageDraw.Draw(img).rectangle((x + 1, y + 10, right, y + 12), fill=OUTLINE + (255,))
    ImageDraw.Draw(img).line((x + 2, y + 11, right - 1, y + 11), fill=(255, 160, 0, 255))


def body(img, lines, x, y, w):
    """Left-aligned lines; y is the middle of the first one."""
    for i, line in enumerate(lines):
        if line:
            label(img, line, BODY, (x, y - 10 + i * LINE, w, 20), align="l", min_xscale=0.9)


def g0078():
    img = gfx.original("g0078")
    title(img, "Battle Basics")
    restore(img, (78, 56, 100, 28))
    restore(img, (90, 96, 205, 106))
    restore(img, (290, 134, 86, 44))
    heading(img, "Victory and Defeat")
    body(img, ["Defeat every enemy to win."], 94, 108, 200)
    body(img, ["But if the HP (life force)", "of all your characters", "drops to zero, you lose."], 94, 146, 200)
    gfx.save("g0078", img)


CARDS = [g0078]


def main():
    for card in CARDS:
        card()
