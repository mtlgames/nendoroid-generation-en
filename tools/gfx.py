"""Text drawn as graphics: the textures of docs/re/graphics.md out to PNG, and the English PNGs back into the archive.

    python -X utf8 tools/gfx.py extract              work/gfx/orig/gNNNN.png (from the original disc)
    python -X utf8 tools/gfx.py ana gNNNN            how the .ana cuts the texture into sprites: rectangle, uses,
                                                     screen position of the centre, scale; + work/gfx/ana/gNNNN.png
    python -X utf8 tools/gfx.py records gNNNN        its sprite records numbered in file order (letters that move one by one)
    python -X utf8 tools/gfx.py draw [group ...]     run tools/gfx_<group>.py: work/gfx/out/gNNNN.png
    python -X utf8 tools/gfx.py check [gNNNN ...]    English PNGs: same size, nothing changed outside the declared rects,
                                                     sprite edits valid; with no ids, every row of the survey must be done

One group of textures = tools/gfx_<group>.py (draws; uses tools/letter.py), gfx/<group>.rects.tsv and, when sprites
move or change size, gfx/<group>.ana.tsv. The PNGs hold game art, so they stay in work/ and are redrawn from the disc.

    rects.tsv   gNNNN<TAB>x,y,w,h<TAB>x,y,w,h ...   parts of the texture that held Japanese and may change
    ana.tsv     gNNNN<TAB>x,y,w,h<TAB>x,y,w,h<TAB>dx,dy[<TAB>px,py]
                old sprite rectangle, new rectangle, move of the sprite's centre (right, up); every sprite that shows the
                old rectangle changes, or with px,py only those whose centre (rounded) is there, or with #12-19 only those
                record numbers. "hide" as the new rectangle makes the sprite invisible.

A row is done when its PNG is drawn and passes, or gfx/keep.tsv says why it stays Japanese.
"""
import importlib
import re
import sys
from functools import lru_cache

from paths import ROM, ROOT
from skill import SCRIPTS

sys.path.append(SCRIPTS)
import gim  # noqa: E402

import ana  # noqa: E402

SURVEY = ROOT / "docs/re/graphics.md"
WORK = ROOT / "work/gfx"
ORIG = WORK / "orig"
OUT = WORK / "out"
GFX = ROOT / "gfx"
KEEP = GFX / "keep.tsv"


@lru_cache(None)
def survey():
    """{id: [(archive member, offset)]} from the survey tables."""
    rows = {}
    for line in SURVEY.read_text("utf-8").splitlines():
        if m := re.match(r"\| `(g\d{4})` \|", line):
            cell = line.split("|")[4]
            rows[m[1]] = [(p, int(o, 16)) for p, o in re.findall(r"`([^`@]+)@0x([0-9a-f]+)`", cell)]
    return rows


@lru_cache(None)
def archive():
    import insert
    from build import DATAPACK
    from dplk import Archive

    return Archive(next(insert.read_iso(ROM, DATAPACK)))


@lru_cache(None)
def member(path):
    import insert

    return bytes(insert.lookup(archive(), path))


def source(gid):
    """(member bytes, offset) of a texture's first copy."""
    path, offset = survey()[gid][0]
    return member(path), offset


def image(data, offset):
    """(gim bytes, parsed image) of the texture that starts at offset."""
    size = 16 + 4 + int.from_bytes(data[offset + 0x14:offset + 0x18], "little")
    if data[offset:offset + 4] != b"MIG.":
        raise ValueError(f"no GIM at 0x{offset:x}")
    raw = data[offset:offset + size - 4]
    images = gim.parse(raw)
    return raw, images[0] if isinstance(images, (list, tuple)) else images


def original(gid):
    """The Japanese texture as an RGBA picture."""
    from PIL import Image

    raw, img = image(*source(gid))
    w, h, rows = gim.to_rgba(raw, img)
    return Image.frombytes("RGBA", (w, h), b"".join(bytes(r) for r in rows))


def save(gid, picture):
    OUT.mkdir(parents=True, exist_ok=True)
    picture.save(OUT / f"{gid}.png")


def encoded(gid):
    """The texture with the English pixels, same byte length."""
    from PIL import Image

    raw, img = image(*source(gid))
    new = Image.open(OUT / f"{gid}.png").convert("RGBA")
    w, h, _ = gim.to_rgba(raw, img)
    if new.size != (w, h):
        raise ValueError(f"{gid}: {new.size}, the texture is {(w, h)}")
    px = new.tobytes()
    rows = [px[y * w * 4:(y + 1) * w * 4] for y in range(h)]
    out = bytes(gim.encode(raw, img, rows))  # keeps the palette unless the new colours fit it badly
    if len(out) != len(raw):
        raise ValueError(f"{gid}: {len(out)} bytes, was {len(raw)}")
    return out


def done():
    return sorted(p.stem for p in OUT.glob("g*.png"))


def kept():
    if not KEEP.exists():
        return {}
    rows = [x.split("\t") for x in KEEP.read_text("utf-8").splitlines() if x and not x.startswith("#")]
    return {r[0]: r[1] for r in rows}


@lru_cache(None)
def redraw():
    """Draw every texture afresh from the disc and the tracked sources, once per process: work/gfx/out is only an output,
    so a missing, stale or partial PNG never reaches a build. Every survey texture but gfx/keep.tsv's must pass."""
    for path in OUT.glob("g*.png"):
        path.unlink()
    draw()
    if not survey() or check([]):
        raise ValueError("graphics are incomplete or wrong (listed above)")


def move_sprites(data, offset, rows):
    """Apply the sprite edits this copy of a texture has sprites for; returns the rows it has none for."""
    tex = ana.texture_index(data, offset)
    found = [s for s in ana.sprites(bytes(data)) if s[1] == tex]
    fits = [r for r in rows if ana.chosen(found, r[0], r[3])]
    ana.edit(data, tex, fits)
    return [r for r in rows if r not in fits]


def replacements():
    """{archive member: bytes} for every redrawn texture and moved sprite, all copies."""
    redraw()
    files, moved = {}, ana.edits(GFX)
    for gid in sorted(set(survey()) - set(kept())):
        new = encoded(gid)
        for path, offset in survey()[gid]:
            data = files.setdefault(path, bytearray(member(path)))
            data[offset:offset + len(new)] = new
            if gid in moved:
                move_sprites(data, offset, moved[gid])
    return {p: bytes(d) for p, d in files.items()}


def show_ana(gid):
    from PIL import Image, ImageDraw

    path, offset = survey()[gid][0]
    if not path.endswith(".ana"):
        sys.exit(f"{gid} is a plain texture, drawn whole")
    data, seen, zoom = member(path), {}, 4
    for _, tex, rect, pos, scale in ana.sprites(data):
        if tex == ana.texture_index(data, offset):
            seen.setdefault(rect, []).append((pos, scale))
    picture = original(gid)
    big = Image.new("RGBA", picture.size, (40, 40, 40, 255))
    big.alpha_composite(picture)
    big = big.resize((picture.width * zoom, picture.height * zoom), Image.NEAREST)
    d = ImageDraw.Draw(big)
    for (x, y, w, h), uses in sorted(seen.items(), key=lambda t: (t[0][1], t[0][0])):
        d.rectangle((min(x, x + w) * zoom, min(y, y + h) * zoom, max(x, x + w) * zoom - 1, max(y, y + h) * zoom - 1),
                    outline=(255, 0, 255))
        where = list(dict.fromkeys((round(p[0]), round(p[1])) for p, _ in uses))
        scales = list(dict.fromkeys((round(s[0], 2), round(s[1], 2)) for _, s in uses))
        print(f"{x:g},{y:g},{w:g},{h:g}\tn={len(uses)}\tcentre {where[:6]}{' ..' if len(where) > 6 else ''}\tscale {scales[:4]}")
    (WORK / "ana").mkdir(parents=True, exist_ok=True)
    big.save(WORK / f"ana/{gid}.png")
    print(f"{WORK / 'ana' / gid}.png: the rectangles on the texture, {zoom}x")


def show_records(gid):
    """Every sprite record of the texture in file order, runs of the same rectangle and place on one line."""
    path, offset = survey()[gid][0]
    data = member(path)
    found = [s for s in ana.sprites(data) if s[1] == ana.texture_index(data, offset)]
    runs = []
    for n, (o, _, rect, pos, scale) in enumerate(found):
        if runs and runs[-1][2:4] == [rect, pos] and o - runs[-1][5] == 0x60:
            runs[-1][1], runs[-1][5] = n, o
        else:
            runs.append([n, n, rect, pos, o, o, scale])
    for first, last, rect, pos, o, _, scale in runs:
        print(f"#{first}-{last}\t{','.join(f'{c:g}' for c in rect)}\tcentre {pos[0]:.0f},{pos[1]:.0f}\tscale {scale[0]:.2f},{scale[1]:.2f}\t0x{o:x}")


def rects():
    out = {}
    for path in sorted(GFX.glob("*.rects.tsv")):
        for line in path.read_text("utf-8").splitlines():
            if line and not line.startswith("#"):
                gid, *boxes = line.split("\t")
                out[gid] = [tuple(map(int, b.split(","))) for b in boxes if b]
    return out


def problems(gid):
    from PIL import Image, ImageChops

    old, new = original(gid), Image.open(OUT / f"{gid}.png").convert("RGBA")
    if new.size != old.size:
        return [f"size {new.size}, the texture is {old.size}"]
    allowed = rects().get(gid)
    if not allowed:
        return ["no rects in gfx/*.rects.tsv"]
    out = []

    def outside(picture):
        flat = Image.new("RGBA", picture.size)  # a transparent pixel's colour doesn't show
        flat.paste(picture, (0, 0), picture.getchannel("A").point(lambda v: 255 * (v > 0)))
        for x, y, w, h in allowed:
            flat.paste((0, 0, 0, 0), (x, y, x + w, y + h))
        return flat

    if box := ImageChops.difference(outside(old), outside(new)).getbbox(alpha_only=False):
        out.append(f"pixels changed outside the declared rects, within {box}")
    if new.tobytes() == old.tobytes():
        out.append("identical to the Japanese")
    encoded(gid)
    if rows := ana.edits(GFX).get(gid):
        missing = [move_sprites(bytearray(member(path)), offset, rows) for path, offset in survey()[gid]]
        for old, _, _, which in rows:
            if all(any((r[0], r[3]) == (old, which) for r in m) for m in missing):
                out.append(f"no sprite shows {old}" + (f" at {which}" if which else ""))
    return out


def check(ids):
    todo = ids or sorted(survey())
    bad = 0
    keep = kept()
    for gid in todo:
        if gid in keep:
            continue
        found = problems(gid) if (OUT / f"{gid}.png").exists() else ["not redrawn"]
        bad += bool(found)
        for p in found:
            print(f"{gid}: {p}")
    print(f"{len(todo)} textures, {len(keep)} kept Japanese, {bad} with problems")
    return 1 if bad else 0


def extract():
    ORIG.mkdir(parents=True, exist_ok=True)
    for gid in survey():
        original(gid).save(ORIG / f"{gid}.png")
    print(f"{len(survey())} textures in {ORIG}")


def draw(names=()):
    for name in names or sorted(p.stem.removeprefix("gfx_") for p in (ROOT / "tools").glob("gfx_*.py")):
        importlib.import_module(f"gfx_{name}").main()


if __name__ == "__main__":
    command, *rest = sys.argv[1:] or [""]
    if command == "extract":
        extract()
    elif command == "ana" and rest:
        for g in rest:
            show_ana(g)
    elif command == "records" and rest:
        for g in rest:
            show_records(g)
    elif command == "draw":
        draw(rest)
    elif command == "check":
        sys.exit(check(rest))
    else:
        sys.exit(__doc__)
