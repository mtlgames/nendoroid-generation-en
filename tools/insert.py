"""Insert replacements keyed by original row, including relocated DPLK members."""
from collections import defaultdict
from pathlib import Path
from struct import pack, pack_into
from tempfile import TemporaryDirectory

import iso9660
import relocate
from build import DATAPACK
from dplk import Archive
from extract import original_elf
from paths import DLC, ROM
from text_sources import lua_spans, mwm_spans, title_span

EXE = "/PSP_GAME/SYSDIR/EBOOT.BIN"
TITLE = "/PSP_GAME/PARAM.SFO"


def member(data, edits, number):
    if data.startswith(b"MWMS"):
        spans = list(mwm_spans(data, number))
        pool = 20 + len(spans) * 16
        out = bytearray(data[:pool])
        if len(edits) != len(spans):
            raise ValueError("incomplete message table")
        for s, (row, text) in zip(spans, edits):
            raw = text.encode("utf-16le")
            if row["message"] != s.message or bool(raw) != bool(s.size):
                raise ValueError(row["id"])
            if raw:
                pack_into("<II", out, s.ptr[0] - 4, len(raw), len(out) - pool)
                out.extend(raw)
        list(mwm_spans(out, number))
        return out

    # Rewrite only selected string constants. Offsets refer to the input chunk.
    cursor = 0
    out = bytearray()
    for row, text in edits:
        start, n = row["offset"], row["size"]
        if start - 4 < cursor or data[start:start+n] != row["jp"].encode():
            raise ValueError(row["id"])
        raw = text.encode() + b"\0"
        out.extend(data[cursor:start-4])
        out.extend(pack("<I", len(raw)) + raw)
        cursor = start + n + 1
    out.extend(data[cursor:])
    list(lua_spans(out))
    return out


def fixed(data, edits):
    out = bytearray(data)
    for row, text in edits:
        pos, size = row["offset"], row["max"]
        raw = text.encode()
        if len(raw) > size or b"\0" in raw:
            raise ValueError(f"{row['id']} exceeds slot of {size} bytes or contains NUL")
        out[pos:pos+size+1] = raw.ljust(size+1, b"\0")
        if row["source"].startswith("PARAM."):
            pack_into("<I", out, row["ptr"][0] - 8, len(raw)+1)
            if title_span(out).size != len(raw):
                raise ValueError("bad title")
    return out


def signed(elf):
    import pyeboot

    with TemporaryDirectory() as temp:
        src, dst = Path(temp)/"EBOOT.ELF", Path(temp)/"EBOOT.BIN"
        src.write_bytes(elf)
        pyeboot.sign(str(src), str(dst), "1")
        result = dst.read_bytes()
        if not result.startswith(b"~PSP") or original_elf(result) != elf:
            raise ValueError("signed EBOOT did not round trip")
        return result


def read_iso(iso, *names):
    with iso.open("rb") as f:
        index = {path: (lba, n) for path, lba, n, _ in iso9660.listing(f)}
        for name in names:
            lba, n = index[name]
            f.seek(lba * 2048)
            yield f.read(n)


def lookup(root, path):
    for name in path.split("::"):
        data = root.read(name)
        if name.endswith(".kpd"):
            root = Archive(data)
    return data


def repack(data, groups, number, extra=()):
    root = Archive(data)
    changes = {name: member(lookup(root, name), edits, number)
               for name, edits in groups.items()}
    changes.update(extra)
    output = root.repack(changes, resize=True)
    check = Archive(output)
    for name, expected in changes.items():
        if lookup(check, name) != expected:
            raise ValueError(f"repack readback failed for {name}")
    return output


def iso_writes(image, files):
    """[(offset, original bytes, new bytes, name)]: every byte that putting `files` into the original disc `image` may
    write, for romdiff.check. Derived from the original's directory, not from the built disc: a file that no longer fits
    its sectors goes on the end, in the order of `files`; bytes past the original's end count as 0xFF."""
    with image.open("rb") as f:
        index = {path: (lba, n, pos) for path, lba, n, pos in iso9660.listing(f)}
        size = end = f.seek(0, 2)
        out = []

        def put(offset, new, name):
            f.seek(offset)
            old = f.read(max(0, min(len(new), size - offset)))
            out.append((offset, old + b"\xff" * (len(new) - len(old)), new, name))

        for path, data in files.items():
            lba, n, pos = index[path]
            room = -(-n // 2048) * 2048
            if len(data) <= room:
                put(lba * 2048, data.ljust(room, b"\0"), path)
            else:
                lba, grown = end // 2048, -(-len(data) // 2048) * 2048
                put(end, data.ljust(grown, b"\0"), path)
                end += grown
            put(pos + 2, iso9660.both(lba), f"{path} extent")
            put(pos + 10, iso9660.both(len(data)), f"{path} length")
        put(16 * 2048 + 80, iso9660.both(end // 2048), "volume size")
    return out


def write(output, blocks, replacements, extra=(), patch=bytes, reserve=0, log=None):
    """extra: {disc archive member: new bytes} for fonts and graphics. patch: edits the executable's code; with
    reserve=N it is called as patch(elf, offset) with the file offset of N free bytes for new code. log: a dict that
    gets the expected output, "iso": iso_writes() and {sidecar name: bytes}, for tools/inserted.py."""
    if output.resolve() == ROM.resolve():
        raise ValueError("refusing to overwrite the original ISO")
    groups = defaultdict(lambda: defaultdict(list))
    for name, rows in blocks.items():
        scope = Path(name).stem if name.startswith("dlc/") else "disc"
        for row in rows:
            groups[scope][row["source"]].append((row, replacements[row["id"]]))
    disc = groups.pop("disc")
    sfo, eboot, data = read_iso(ROM, TITLE, EXE, DATAPACK)
    elf, moved, *block = relocate.write(original_elf(eboot), disc.pop("EBOOT.ELF"), reserve)
    elf = patch(elf, *block)
    files = {TITLE: fixed(sfo, disc.pop("PARAM.SFO")), EXE: signed(elf),
             DATAPACK: repack(data, disc, 0, extra)}
    output.parent.mkdir(parents=True, exist_ok=True)
    iso9660.patch(ROM, output, files)
    for name, actual in zip(files, read_iso(output, *files)):
        if files[name] != actual:
            raise ValueError(f"ISO readback failed for {name}")
    if log is not None:
        log["iso"] = iso_writes(ROM, files)
    directory = output.parent / "ULJS00441"
    for scope, sources in groups.items():
        directory.mkdir(exist_ok=True)
        if scope == "dlc":
            name = "PARAM.PBP"
            data = fixed((DLC/name).read_bytes(), sources[name])
        else:
            name = f"DlcPack_{scope[-2:]}.EDAT"
            data = repack((DLC/name).read_bytes(), sources, int(scope[-2:]))
        (directory/name).write_bytes(data)
        if log is not None:
            log[name] = bytes(data)
    return moved
