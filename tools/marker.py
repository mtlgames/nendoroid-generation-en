"""Build a tagged diagnostic ISO and optional DLC in build/marker/."""
import argparse
import re
import string
import subprocess
import sys
from itertools import count
from pathlib import Path

import check_rom
import extract
import insert
import windows
from dplk import Archive
from paths import ROM, ROOT
from skill import require

ISO = ROOT / "build/marker/marker.iso"
WORK = ROOT / "work/qa/marker"


def label(i):
    alphabet = string.digits + string.ascii_uppercase
    return "".join(alphabet[i // n % 36] for n in (1296, 36, 1))


def excluded(row):
    jp = row["jp"]
    return (not jp or jp in ("Test", "ラベル用", "ダミー", "チェック用ダミー")
            or jp.startswith(("1234567890", "説明メッセージはコーディネーター"))
            or bool(re.fullmatch(r"(中盤|終盤|クリア後)　性格\w+　のテキストメッセージ", jp)))


def suffix(room, widths):
    phrase = " Quick brown fox jumps over the lazy dog." * 2
    out = ""
    for c in phrase:
        if room - widths[c] < 12:
            break
        out += c
        room -= widths[c]
    # The font has advances from 6 through 16. Keep a visible right edge.
    while room >= 6:
        c = next(c for c in "WwHoadsrtI:Q-" if room == widths[c] or room - widths[c] >= 6)
        out += c
        room -= widths[c]
    return out


def marker(row, tag, groups, limits, widths):
    jp = row["jp"]
    if not groups:
        return jp
    prefix = f"({tag})" if groups[0] == "room-talk" else f"[{tag}]"
    if row["max"] is not None:
        # Keep metadata line boundaries and all printf conversions in order.
        pieces = [" ".join(re.findall(r"%\d*[ds]", line)) for line in jp.split("\n")]
        if any(pieces):
            return prefix + " " + "\n".join(pieces)
        extra = " Quick brown fox jumps over the lazy dog" if groups[0] == "firmware" else ""
        return (prefix + extra)[:row["max"]].strip()
    limit = min(limits[g][0] for g in groups if g != "speaker")
    if sum(map(widths.__getitem__, prefix)) > limit:
        prefix = tag
    room = limit - sum(map(widths.__getitem__, prefix))
    if room < 0:
        raise ValueError(f"{tag}: marker too wide")
    talk = re.match(r"\[(TALK(?:_[LR])?)(?:\s([^\]]*))?\]", jp)
    control = ""
    if talk:
        name = "A"+tag+"z" if talk[2] else ""
        control = f"[{talk[1]} {name}]" if talk[2] is not None else "[TALK]"
    codes = "".join(re.findall(r"\[CODE \w+\]", jp))
    body = prefix + codes + suffix(room - 16 * codes.count("[CODE"), widths)
    if groups[0] == "room-talk" and jp.endswith("[PAGE]"):
        body += "\n[PAGE]"
    return control + body


def display(s):
    s = re.sub(r"\[(?:TALK(?:_[LR])?|COL|STR|NUM|PAGE|CODE)(?:[ 　][^\]]*)?\]", "", s)
    return s.replace("\n", "\\n").replace("\t", " ")


def export(rows, widths, limits, folder):
    texts = {}
    small = count()
    tags = set()
    with (folder/"ids.tsv").open("w", encoding="utf-8") as f, \
            (folder/"text.tsv").open("w", encoding="utf-8") as out:
        for i, row in enumerate(rows):
            groups = [] if excluded(row) else list(windows.groups(row))
            tag = label(i)
            if groups and limits[groups[0]][0] < 48:
                tag = "i" + label(next(small))[1:]
            if tag in tags:
                raise ValueError(f"duplicate marker {tag}")
            tags.add(tag)
            texts[row["id"]] = text = marker(row, tag, groups, limits, widths)
            if groups and tag not in text:
                raise ValueError(f"missing marker {tag}")
            if re.findall(r"%\d*[ds]", text) != re.findall(r"%\d*[ds]", row["jp"]):
                raise ValueError(f"printf mismatch {tag}")
            print(tag, row["id"], row["source"], ",".join(groups) or "data",
                  text.replace("\n", "\\n"), sep="\t", file=f)
            for j, group in enumerate(groups):
                jp = row["speaker"] if group == "speaker" else row["jp"]
                en = "A"+tag+"z" if group == "speaker" else text
                if row["max"] is None:
                    width, lines = limits[group]
                    visible = display(en).removesuffix("\\n").split("\\n")
                    if len(visible) > lines:
                        raise ValueError(f"{tag}: too many lines in {group}")
                    for line in visible:
                        if sum(widths[c] for c in line) > width:
                            raise ValueError(f"{tag}: overflow in {group}")
                print(row["id"] + (f"#{j+1}" if j else ""), group, display(jp), display(en),
                      sep="\t", file=out)
    return texts


def build():
    check_rom.check()
    blocks = extract.collect(extract.originals(), "en")
    extract.scripts(ROOT/"script", blocks, "en", True)
    rows = sorted((r for block in blocks.values() for r in block), key=lambda r: r["id"])
    WORK.mkdir(parents=True, exist_ok=True)
    root = Archive(next(insert.read_iso(ROM, insert.DATAPACK)))
    widths = windows.font(insert.lookup(root, "pkdata/font_00.kpd::fontlayout_00.flo"))
    del root
    texts = export(rows, widths, windows.limits(), WORK)
    insert.write(ISO, blocks, texts)
    print(f"{ISO} ({ISO.stat().st_size:,} bytes), {len(rows)} rows")


def check():
    from debug import viewer

    def run(script, *args):
        subprocess.run([sys.executable, "-X", "utf8", script, *args], cwd=ROOT,
                       stdin=subprocess.DEVNULL, check=True)

    SCRIPTS = require()
    run(Path(SCRIPTS)/"emu.py", ISO, "--out", WORK/"smoke", "--route",
        "tools/routes/boot.txt", "--smoke")
    run("tools/debug/warp.py", "regen", "tools/debug/scenes.tsv", "--rom", ISO,
        "--out", WORK/"tour", "--jobs", "4")
    run("tools/debug/measure.py")
    s = "".join(map(chr, range(33, 127)))
    items = [
        ("right", "[TALK_R ABCDEFGHIJKLM]" + s[:23] + "  " + s[23:27] +
         "\n" + s[27:51] + "\n" + s[51:73]),
        ("left", "[TALK_L Test]" + s[73:] + "\nII  WW  [CODE SYS_CC]  [CODE SYS_CP]"),
        ("full", "[TALK_R Marker]" + "\n".join(["W"*20]*4)),
        ("short", "[TALK_R Odd]This is the short line.\nHi!"),
        ("last", "[TALK_R Final]" + "M"*20),
    ]
    viewer.view_strings(ISO, WORK/"glyph", items, raw=True, sheet=True)
    for row in windows.BOXES.read_text("utf-8").splitlines():
        if row and not row.startswith("#"):
            proof = ROOT/row.split("\t")[3]
            if proof.stat().st_mtime_ns < ISO.stat().st_mtime_ns or viewer.psp.blank(str(proof)):
                raise ValueError(f"stale or blank shot {proof}")
    run(Path(SCRIPTS)/"boxes.py", WORK/"text.tsv", windows.BOXES)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    build()
    if args.check:
        check()
