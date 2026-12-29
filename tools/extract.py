"""Extract original PSP text into script/ or verify its source fields without writing."""
import argparse
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory

import check_rom
import iso9660
from build import DATAPACK
from dplk import Archive
from paths import DLC, ROM, ROOT
from text_sources import elf_spans, lua_spans, lua_text, mwm_spans, roundtrip, title_span


# MWM files, MWM entries, Lua files, string constants, Lua text entries.
INVENTORY = {
    "disc": (144, 5416, 1681, 416106, 15171),
    **{f"dlc{i:02}": (1, 2, 0, 0, 0) for i in range(1, 7)},
    "dlc07": (1, 2, 15, 3754, 137),
    "dlc08": (1, 2, 12, 3072, 109),
    "dlc09": (1, 2, 13, 3025, 95),
    "dlc10": (1, 2, 13, 3071, 104),
    "dlc11": (1, 2, 12, 2839, 100),
}
SPEAKER = re.compile(r"\[TALK(?:_[LR])?[ 　]([^\]]*)\]")
KANA8 = re.compile(rb"\xe3[\x81-\x83][\x80-\xbf](?:\xe3[\x81-\x83][\x80-\xbf]){2,}")
# Start the search on the common high byte to skip large binary files quickly.
KANA16 = re.compile(rb"\x30(?<=[\x41-\xfa]\x30)(?:[\x41-\xfa]\x30){4,}")


def leaves(blob, prefix=""):
    archive = Archive(blob)
    for name in archive.entries:
        path = prefix + name
        data = archive.read(name)
        if data.startswith(b"DPLK"):
            yield from leaves(data, path + "::")
        else:
            yield path, data


def check_other(path, data):
    """Check for missed kana runs even in non-script archive members."""
    if data.startswith((b"MWMS", b"\x1bLua")):
        raise ValueError(f"{path}: unhandled text container")
    if path == "im/script/im.luc":  # developer comments in the im_test Lua source
        return
    for hit in KANA8.finditer(data):
        if path.endswith(".gmo") and hit[0].decode() in ("マップ", "オブジェクト"):
            continue  # material and object labels in models
        raise ValueError(f"{path}: unexpected UTF-8 kana at {hit.start():#x}")
    if hit := KANA16.search(data):
        raise ValueError(f"{path}: unexpected UTF-16 kana near {hit.start():#x}")


def archive_text(blob, scope):
    totals = Counter()
    pack = 0 if scope == "disc" else int(scope[3:])
    for path, data in leaves(blob):
        suffix = Path(path).suffix
        if suffix not in (".mwm", ".lbn"):
            check_other(path, data)
            continue
        mwm = suffix == ".mwm"
        totals[suffix] += 1
        cursor = 0
        try:
            spans = mwm_spans(data, pack) if mwm else lua_spans(data)
            for span in spans:
                end = span.offset + span.size
                raw = data[span.offset:end]
                if mwm:
                    text = roundtrip(raw, "utf-16le")
                    totals["messages"] += 1
                else:
                    if KANA8.search(data, cursor, span.offset):
                        raise ValueError("kana outside Lua constants")
                    cursor = end
                    totals["constants"] += 1
                    text = roundtrip(raw)
                    if not lua_text(text):
                        continue
                    totals["dialogue"] += 1
                yield path, span, text
            if not mwm and KANA8.search(data, cursor):
                raise ValueError("kana after last Lua constant")
        except ValueError as exc:
            raise ValueError(f"{scope}/{path}: {exc}") from exc
    counts = tuple(totals[k] for k in (".mwm", "messages", ".lbn", "constants", "dialogue"))
    if counts != INVENTORY[scope]:
        raise ValueError(f"{scope} inventory {counts}, expected {INVENTORY[scope]}")
    print(f"{scope}: {counts[1]} MWMS messages, {counts[4]} text / {counts[3]} Lua constants")


def original_elf(eboot):
    import pyeboot

    with TemporaryDirectory() as folder:
        src = Path(folder) / "EBOOT.BIN"
        dst = Path(folder) / "EBOOT.ELF"
        src.write_bytes(eboot)
        if not pyeboot.decrypt(str(src), str(dst)):
            raise ValueError("could not read the original EBOOT")
        return dst.read_bytes()


def originals():
    with ROM.open("rb") as f:
        files = {name: (lba, size) for name, lba, size, _ in iso9660.listing(f)}

        def read(name):
            lba, size = files[name]
            f.seek(lba * 2048)
            return f.read(size)

        for row in archive_text(read(DATAPACK), "disc"):
            yield "disc", *row
        elf = original_elf(read("/PSP_GAME/SYSDIR/EBOOT.BIN"))
        spans = list(elf_spans(elf))
        if len(spans) != 149:
            raise ValueError(f"expected 149 ELF strings, found {len(spans)}")
        for span in spans:
            yield "disc", "EBOOT.ELF", span, roundtrip(elf[span.offset:span.offset + span.size])
        sfo = read("/PSP_GAME/PARAM.SFO")
        span = title_span(sfo)
        yield "disc", "PARAM.SFO", span, roundtrip(sfo[span.offset:span.offset + span.size])

    for pack in sorted(DLC.glob("DlcPack_*.EDAT")):
        scope = "dlc" + pack.stem.split("_")[-1]
        for row in archive_text(pack.read_bytes(), scope):
            yield scope, *row
    pbp = DLC / "PARAM.PBP"
    if pbp.exists():
        data = pbp.read_bytes()
        span = title_span(data)
        yield "dlc", pbp.name, span, roundtrip(data[span.offset:span.offset + span.size])


def block_name(scope, path):
    if scope != "disc":
        return f"dlc/{scope}.json"
    outer, nested, _ = path.partition("::")
    block = outer if nested else path.rpartition("/")[0] or path
    return f"disc/{block}.json"


def collect(rows, lang):
    blocks = defaultdict(list)
    ids = set()
    for scope, path, span, jp in rows:
        kind = Path(path).suffix[1:].lower()
        key = hashlib.sha1(f"{scope}/{path}".encode()).hexdigest()[:8]
        # Empty MWMS records can share a pool address with another string.
        address = span.ptr[0] if span.message is not None else span.offset
        line_id = f"{kind[0]}{key}_{address:x}"
        if line_id in ids:
            raise ValueError(f"duplicate ID {line_id} at {scope}/{path}")
        ids.add(line_id)
        speaker = SPEAKER.search(jp)
        row = dict(id=line_id, source=path, offset=span.offset, ptr=list(span.ptr))
        if span.message is not None:
            row["message"] = span.message
        row.update(size=span.size, max=span.capacity, box=kind,
                   speaker=speaker[1] if speaker else "", jp=jp,
                   status="new" if jp else "data", notes="")
        if not re.fullmatch("[a-z][a-z0-9_-]*", lang) or lang in row:
            raise ValueError(f"invalid target language field {lang!r}")
        row[lang] = ""
        blocks[block_name(scope, path)].append(row)
    return blocks


def verify(path, expected, lang):
    rows = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(rows, list) or len(rows) != len(expected):
        raise ValueError(f"{path}: wrong row count")
    for wanted, row in zip(expected, rows):
        for key, value in wanted.items():
            if key in (lang, "notes") or (key in ("status", "box") and wanted["jp"]):
                if not isinstance(row.get(key), str):
                    raise ValueError(f"{path}: {wanted['id']} missing {key}")
            elif row.get(key) != value or key not in row:
                raise ValueError(f"{path}: {wanted['id']} mismatched {key}")


def scripts(root, blocks, lang, check):
    for name, rows in blocks.items():
        path = root / name
        if not check and not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("x", encoding="utf-8", newline="\n") as f:
                json.dump(rows, f, ensure_ascii=False, indent=1)
                f.write("\n")
        verify(path, rows, lang)
    # Optional packs absent on this machine cannot be checked against original bytes.
    optional = {f"dlc/{scope}.json" for scope in INVENTORY if scope != "disc"}
    optional.add("dlc/dlc.json")
    for path in root.rglob("*.json"):
        name = path.relative_to(root).as_posix()
        if name not in blocks:
            if name in optional:
                print(f"Skipped {name} (optional original absent)")
            else:
                raise ValueError(f"unmatched script block {name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="require existing JSON and verify every source row")
    parser.add_argument("--lang", default="en", help="target field for new files and verification")
    args = parser.parse_args()
    check_rom.check()
    blocks = collect(originals(), args.lang)
    scripts(ROOT / "script", blocks, args.lang, args.check)
    print(f"Roundtrip and coverage OK: {sum(map(len, blocks.values()))} rows in {len(blocks)} blocks")


if __name__ == "__main__":
    main()
