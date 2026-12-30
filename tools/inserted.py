"""Phase 7 check: build the English disc, then only the allowed things may differ from the original, the text lints, the
tests pass and the polish list is empty. Exit 1 when any part fails.

    python -X utf8 tools/inserted.py

Allowed: PARAM.SFO's title; in the executable, the string slots, the pointers to moved strings, the words of
tools/patches.py and the layout hook; in DATAPACK.KPD and the DLC packs, the members that hold text, the tightened font,
the credit sizes and the redrawn graphics; in PARAM.PBP the title.
"""
import subprocess
import sys
from struct import unpack_from

import english
import extract
import fit_hook
import insert
import iso9660
import patches
from build import DATAPACK
from dplk import Archive
from paths import BUILD, DLC, ROM, ROOT


def changed_members(old, new, prefix=""):
    """Paths (outer.kpd::inner) of the archive members that differ."""
    a, b = Archive(old), Archive(new)
    if a.entries.keys() != b.entries.keys():
        raise ValueError(f"{prefix or 'archive'}: members added or removed")
    for name in a.entries:
        before, after = a.read(name), b.read(name)
        if before == after:
            continue
        if name.endswith(".kpd"):
            yield from changed_members(before, after, f"{prefix}{name}::")
        else:
            yield prefix + name


def stray_bytes(old, new, spans):
    """Offsets that differ outside the allowed (start, end) spans."""
    if len(old) != len(new):
        raise ValueError(f"size changed from {len(old)} to {len(new)}")
    allowed = bytearray(len(old))
    for start, end in spans:
        allowed[start:end] = b"\1" * (end - start)
    return [i for i, (a, b) in enumerate(zip(old, new)) if a != b and not allowed[i]]


def executable(old, new, rows):
    """Problems of the built executable."""
    site, original = fit_hook.CALL
    word = unpack_from("<I", new, site + patches.ELF_HEADER)[0]
    address = (word & 0x3ffffff) << 2
    block = address + patches.ELF_HEADER
    spans = [(r["offset"], r["offset"] + r["max"] + 1) for r in rows]
    spans += [(p, p + 4) for r in rows for p in r["ptr"]]
    spans += [(a + patches.ELF_HEADER, a + patches.ELF_HEADER + 4) for a in (*patches.ALL, site)]
    spans.append((block, block + fit_hook.SIZE))
    out = [f"EBOOT: unexpected change at file offset 0x{i:x}" for i in stray_bytes(old, new, spans)[:10]]
    for where, (_, want) in {**patches.ALL, site: (original, fit_hook.call(address))}.items():
        if unpack_from("<I", new, where + patches.ELF_HEADER)[0] != want:
            out.append(f"EBOOT: 0x{where:x} does not hold its patch")
    if word == original or new[block:block + fit_hook.SIZE] != fit_hook.cave(address):
        out.append("EBOOT: the layout hook is missing or altered")
    return out


def disc(blocks, extras):
    problems = []
    with ROM.open("rb") as a, BUILD.open("rb") as b:
        old = {p: (lba, n) for p, lba, n, _ in iso9660.listing(a)}
        new = {p: (lba, n) for p, lba, n, _ in iso9660.listing(b)}
        if old.keys() != new.keys():
            return ["ISO: files added or removed"]

        def read(f, entry):
            f.seek(entry[0] * 2048)
            return f.read(entry[1])

        for path in old:
            if path not in (DATAPACK, insert.EXE, insert.TITLE) and read(a, old[path]) != read(b, new[path]):
                problems.append(f"ISO: {path} changed")
        sources = {r["source"] for name, rows in blocks.items() if not name.startswith("dlc/") for r in rows}
        allowed = sources | set(extras)
        for member in changed_members(read(a, old[DATAPACK]), read(b, new[DATAPACK])):
            if member not in allowed:
                problems.append(f"DATAPACK: {member} changed")
        rows = [r for rows in blocks.values() for r in rows if r["source"] == "EBOOT.ELF"]
        problems += executable(extract.original_elf(read(a, old[insert.EXE])),
                               extract.original_elf(read(b, new[insert.EXE])), rows)
        sfo = [r for rows in blocks.values() for r in rows if r["source"] == "PARAM.SFO"]
        problems += titles("PARAM.SFO", read(a, old[insert.TITLE]), read(b, new[insert.TITLE]), sfo)
    return problems


def titles(name, old, new, rows):
    spans = [s for r in rows for s in ((r["offset"], r["offset"] + r["max"] + 1), (r["ptr"][0] - 8, r["ptr"][0] - 4))]
    return [f"{name}: unexpected change at 0x{i:x}" for i in stray_bytes(old, new, spans)[:10]]


def downloads(blocks):
    """The DLC sidecars beside the ISO against the original packs."""
    problems = []
    for name, rows in blocks.items():
        if not name.startswith("dlc/"):
            continue
        scope = name.split("/")[1].removesuffix(".json")
        if scope == "dlc":
            file = "PARAM.PBP"
            problems += titles(file, (DLC / file).read_bytes(), (BUILD.parent / "ULJS00441" / file).read_bytes(), rows)
            continue
        file = f"DlcPack_{scope[-2:]}.EDAT"
        sources = {r["source"] for r in rows}
        for member in changed_members((DLC / file).read_bytes(), (BUILD.parent / "ULJS00441" / file).read_bytes()):
            if member not in sources:
                problems.append(f"{file}: {member} changed")
    return problems


def main():
    english.build()
    blocks, script, _ = english.texts()
    problems = disc(blocks, english.extras(script)) + downloads(blocks)
    for command in (["tools/batches.py", "lint"], ["tools/check.py"]):
        if subprocess.run([sys.executable, "-X", "utf8", *command], cwd=ROOT, stdin=subprocess.DEVNULL).returncode:
            problems.append(f"{command[0]} failed")
    unticked = (ROOT / "docs/polish.md").read_text("utf-8").count("- [ ]")
    if unticked:
        problems.append(f"docs/polish.md has {unticked} unticked lines")
    print("\n".join(problems) or "Phase 7: only allowed differences, lint and tests pass, polish list done")
    return int(bool(problems))


if __name__ == "__main__":
    sys.exit(main())
