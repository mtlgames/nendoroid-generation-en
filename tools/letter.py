"""English lettering for redrawn textures: outlined, glowing, gradient-filled labels, drawn 4x and scaled down.

    from letter import label, width, fill_rows, fill_cols, clear
    STYLE = dict(font="extrabold", size=15, fill=[(255, 224, 64), (255, 128, 0)], layers=[(1.5, (64, 32, 0)), (3, WHITE)])
    label(image, "Attacker", STYLE, (8, 100, 60, 16), align="c")

Style keys (sizes in texture pixels):
    font    bold | extrabold (M PLUS Rounded 1c) | fredoka (weight=600, and wdth=75..125 for a condensed cut)
    size    em size; capitals are about 0.73 of it
    fill    one colour, or a list of colours for a top-to-bottom gradient over the capitals
    layers  [(outline width, colour)] from the inside out
    glow    (radius, colour)          soft halo under everything
    shadow  (dx, dy, radius, colour)  soft copy of the outermost outline
    xscale  horizontal squeeze (1.0); label() squeezes further on its own, never below min_xscale (0.72)
    skew    lean to the right, as a fraction of the height (0.15)
    track   extra pixels between letters

The baseline is placed so that the capitals are centred in the box, so labels in one row line up whatever letters they
have. A label that doesn't fit raises, with the width it needs: pick a smaller size for the whole label class.
"""
from functools import lru_cache

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

from paths import ROOT

FONTS = {"bold": "MPLUSRounded1c-Bold.ttf", "extrabold": "MPLUSRounded1c-ExtraBold.ttf", "fredoka": "Fredoka.ttf"}
WHITE, BLACK = (255, 255, 255), (0, 0, 0)
SS = 4


@lru_cache(None)
def face(name, size, weight, wdth):
    f = ImageFont.truetype(str(ROOT / "fonts" / FONTS[name]), size)
    if name == "fredoka":
        f.set_variation_by_axes([weight, wdth])
    return f


def _face(style):
    return face(style["font"], round(style["size"] * SS), style.get("weight", 600), style.get("wdth", 100))


def _advance(text, style):
    return _face(style).getlength(text) + style.get("track", 0) * SS * (len(text) - 1)


def margin(style):
    """Pixels the outline adds on each side of the letters (glow and shadow not counted)."""
    return max([w for w, _ in style.get("layers", [])], default=0)


def width(text, style):
    """Width in texture pixels, outline included, before any extra squeeze."""
    return _advance(text, style) / SS * style.get("xscale", 1.0) + 2 * margin(style)


def _colour(c):
    return tuple(c) + (255,) if len(c) == 3 else tuple(c)


def _tint(mask, colour):
    r, g, b, a = _colour(colour)
    layer = Image.new("RGBA", mask.size, (r, g, b, 0))
    layer.putalpha(mask.point(lambda v: v * a // 255))
    return layer


def _gradient(size, colours, top, bottom):
    img = Image.new("RGBA", size)
    d = ImageDraw.Draw(img)
    stops = [_colour(c) for c in colours]
    for y in range(size[1]):
        t = min(max((y - top) / max(bottom - top, 1), 0), 1) * (len(stops) - 1)
        i = min(int(t), len(stops) - 2)
        d.line([(0, y), (size[0], y)], fill=tuple(round(a + (b - a) * (t - i)) for a, b in zip(stops[i], stops[i + 1])))
    return img


def label(img, text, style, box, align="c", dy=0.0, min_xscale=0.72):
    """Draw one line of text onto img (RGBA) inside box = (x, y, w, h). Returns the horizontal squeeze used."""
    x, y, w, h = box
    f, m = _face(style), margin(style)
    squeeze = style.get("xscale", 1.0)
    skew = style.get("skew", 0)
    cap = -f.getbbox("H", anchor="ls")[1]
    lean = skew * cap / SS
    room = w - 2 * m - lean
    natural = _advance(text, style) / SS
    if natural * squeeze > room:
        squeeze = room / natural
    if squeeze < min_xscale - 1e-6:
        raise ValueError(f"{text!r} needs {natural * min_xscale + 2 * m + lean:.0f} px at the tightest squeeze, the box has {w}")

    pad = 16 * SS
    mask = Image.new("L", (round(_advance(text, style)) + 2 * pad, round(style["size"] * SS * 1.6) + 2 * pad))
    d, cx, base = ImageDraw.Draw(mask), pad, pad + round(style["size"] * SS * 1.1)
    if style.get("track"):
        for ch in text:
            d.text((cx, base), ch, font=f, fill=255, anchor="ls")
            cx += f.getlength(ch) + style["track"] * SS
    else:
        d.text((cx, base), text, font=f, fill=255, anchor="ls")
    if skew:
        mask = mask.transform(mask.size, Image.AFFINE, (1, skew, -skew * base, 0, 1, 0), Image.BICUBIC)

    # The label at SS scale on a layer the size of the picture, so every edge is antialiased once.
    used = natural * squeeze + lean
    left = {"l": x + m, "c": x + (w - used) / 2, "r": x + w - m - used}[align]
    top = y + (h + cap / SS) / 2 + dy - base / SS
    big = Image.new("L", (img.width * SS, img.height * SS))
    scaled = mask.resize((max(1, round(mask.width * squeeze)), mask.height), Image.LANCZOS)
    big.paste(scaled, (round(left * SS - pad * squeeze), round(top * SS)))

    def grown(radius):
        r = radius * SS
        blurred = big
        while r > 0:
            step = min(r, 6)
            blurred = _dilate(blurred, step)
            r -= step
        return blurred

    out = Image.new("RGBA", big.size)
    outer = grown(m) if m else big
    if "glow" in style:
        radius, colour = style["glow"]
        halo = _dilate(outer, radius * SS / 2).filter(ImageFilter.GaussianBlur(radius * SS / 2))
        out.alpha_composite(_tint(halo, colour))
    if "shadow" in style:
        dx, sdy, radius, colour = style["shadow"]
        soft = ImageChops.offset(outer, round(dx * SS), round(sdy * SS)).filter(ImageFilter.GaussianBlur(radius * SS))
        out.alpha_composite(_tint(soft, colour))
    for radius, colour in sorted(style.get("layers", []), key=lambda t: -t[0]):
        out.alpha_composite(_tint(grown(radius), colour))
    fill = style["fill"]
    if isinstance(fill, list):
        bottom = round(top * SS) + base
        paint = _gradient(big.size, fill, bottom - cap, bottom)
        paint.putalpha(big)
        out.alpha_composite(paint)
    else:
        out.alpha_composite(_tint(big, fill))
    img.alpha_composite(_shrink(out, img.size))
    return squeeze


def _dilate(mask, r):
    """Round dilation by r (at SS scale)."""
    r = max(1, round(r))
    out = mask
    for dy in range(-r, r + 1):
        half = int((r * r - dy * dy) ** 0.5)
        row = ImageChops.offset(mask, 0, dy)
        if half:
            row = row.filter(_Row(half))
        out = ImageChops.lighter(out, row)
    return out


class _Row(ImageFilter.Filter):
    """Horizontal maximum over 2 * half + 1 pixels, by doubling shifts."""
    name = "RowMax"

    def __init__(self, half):
        self.half = half

    def filter(self, image):
        from PIL import Image as I

        im = I.Image()._new(image)
        span, total = 1, 2 * self.half + 1
        out = im
        while span < total:
            step = min(span, total - span)
            out = ImageChops.lighter(out, ImageChops.offset(out, step, 0))
            span += step
        return ImageChops.offset(out, -self.half, 0).im


def _shrink(big, size):
    """Scale down with colours weighted by alpha, so outlines don't pick up dark fringes."""
    return big.convert("RGBa").resize(size, Image.BOX).convert("RGBA")


# ---- removing the Japanese ------------------------------------------------------------------------------------------

def clear(img, box):
    """Make box = (x, y, w, h) fully transparent (labels on their own, not over artwork)."""
    x, y, w, h = box
    img.paste((0, 0, 0, 0), (x, y, x + w, y + h))


def fill_rows(img, box):
    """Fill box from the pixels just left and right of it, row by row (panels and vertical gradients)."""
    x, y, w, h = box
    px = img.load()
    for j in range(y, y + h):
        a, b = px[max(x - 1, 0), j], px[min(x + w, img.width - 1), j]
        for i in range(w):
            t = (i + 1) / (w + 1)
            px[x + i, j] = tuple(round(p + (q - p) * t) for p, q in zip(a, b))


def fill_cols(img, box):
    """Fill box from the pixels just above and below it, column by column."""
    x, y, w, h = box
    px = img.load()
    for i in range(x, x + w):
        a, b = px[i, max(y - 1, 0)], px[i, min(y + h, img.height - 1)]
        for j in range(h):
            t = (j + 1) / (h + 1)
            px[i, y + j] = tuple(round(p + (q - p) * t) for p, q in zip(a, b))
