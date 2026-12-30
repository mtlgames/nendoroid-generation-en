"""Build the English PSP ISO (tools/english.py). `--identity` checks the unmodified rebuild instead."""
import argparse
import hashlib
import mmap
from collections import Counter
from contextlib import ExitStack
from pathlib import Path
from tempfile import TemporaryDirectory

import check_rom
import iso9660
from dplk import Archive
from paths import BUILD, DLC, ROM

DATAPACK = "/PSP_GAME/USRDIR/DATAPACK.KPD"


def _rebuild(output):
    """Read and reinsert all files. Keep encrypted files as opaque disc members."""
    counts = Counter()
    with ExitStack() as stack:
        source = stack.enter_context(ROM.open("rb"))
        image = stack.enter_context(mmap.mmap(source.fileno(), 0, access=mmap.ACCESS_READ))
        view = stack.enter_context(memoryview(image))
        files = {}
        for path, lba, size, _ in iso9660.listing(source):
            start = lba * 2048
            files[path] = stack.enter_context(view[start:start + size])
        files[DATAPACK] = Archive(files[DATAPACK]).repack(counts=counts)
        counts["iso_files"] = len(files)
        iso9660.patch(ROM, output, files)
    return counts


def compare(original, rebuilt):
    """Compare every byte, including the final sector and gaps outside files."""
    digest = hashlib.sha1()
    with original.open("rb") as src, rebuilt.open("rb") as dst:
        while True:
            a, b = src.read(1024 * 1024), dst.read(1024 * 1024)
            if a != b:
                index = next((i for i, pair in enumerate(zip(a, b)) if pair[0] != pair[1]),
                             min(len(a), len(b)))
                raise ValueError(f"identity mismatch at ISO offset {src.tell() - len(a) + index:#x}")
            if not a:
                return digest.hexdigest()
            digest.update(b)


def check_dlc(folder):
    """Optional plain DPLK packs are separate inputs. Never add them to the ISO."""
    counts = Counter()
    for path in sorted(folder.glob("DlcPack_*.EDAT")):
        data = path.read_bytes()
        if Archive(data).repack(counts=counts) != data:
            raise ValueError(f"identity mismatch in {path.name}")
        counts["packs"] += 1
    return counts


def build(output, *, identity=False):
    check_rom.check()
    if output.resolve() == ROM.resolve():
        raise ValueError("refusing to overwrite the original ISO")
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as temp:
        candidate = Path(temp) / output.name
        counts = _rebuild(candidate)
        print(f"Repacked {counts['iso_files']} ISO files, {counts['archives']} DPLK archives, "
              f"{counts['files']} DPLK entries")
        sha1 = compare(ROM, candidate)
        if identity:
            if counts != {"iso_files": 30, "archives": 452, "files": 12597}:
                raise ValueError(f"incomplete identity build: {counts}")
            dlc = check_dlc(DLC)
            print(f"Optional DLC verified: {dlc['packs']} packs, {dlc['archives']} archives, "
                  f"{dlc['files']} entries")
        candidate.replace(output)
    print(f"Byte-identical: {output} ({output.stat().st_size} bytes, SHA-1 {sha1})")
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--identity", action="store_true",
                        help="verify full unmodified archive coverage and any available DLC packs")
    args = parser.parse_args()
    if args.identity:
        build(BUILD.parent / "identity" / "identity.iso", identity=True)
    else:
        import english

        english.build()
