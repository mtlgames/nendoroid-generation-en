"""Release-gate helpers for Nendoroid Generation (ULJS00441).

    python -X utf8 tools/jp_check.py --jp-left    read back the built disc & DLC for leftover Japanese
    python -X utf8 tools/jp_check.py --boxes      export 4-column box table and run skill boxes.py
    python -X utf8 tools/jp_check.py --debug-off  verify BUILT has signed EBOOT and only release patches
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

import compose
import extract
import fit_hook
import insert
import inserted
import marker
import text_sources
import windows
from build import DATAPACK
from dplk import Archive
from paths import BUILD, DLC, ROM, ROOT
from skill import require

JP = re.compile(r"[\u3040-\u30ff\u4e00-\u9fff\uff66-\uff9f]")


def _scan_kpd(data, pack, prefix, hits):
    archive = Archive(data)
    for name in archive.entries:
        blob = archive.read(name)
        path = f"{prefix}{name}"
        if name.endswith(".kpd"):
            _scan_kpd(blob, pack, path + "::", hits)
        elif name.endswith(".mwm"):
            for sp in text_sources.mwm_spans(blob, pack):
                text = blob[sp.offset:sp.offset + sp.size].decode("utf-16le")
                if JP.search(text) and not marker.excluded({"jp": text}):
                    hits.append(f"{path} msg {sp.message}: {text[:60]!r}")
        elif name.endswith(".lbn"):
            for sp in text_sources.lua_spans(blob):
                text = blob[sp.offset:sp.offset + sp.size].decode("utf-8", "replace")
                if JP.search(text) and not marker.excluded({"jp": text}):
                    hits.append(f"{path} @0x{sp.offset:x}: {text[:60]!r}")


def check_jp_left():
    """Read back every text container in BUILD and build/ULJS00441; fail on any Japanese outside known exclusions."""
    hits = []
    sfo, eboot, dp = insert.read_iso(BUILD, insert.TITLE, insert.EXE, DATAPACK)
    if not eboot.startswith(b"~PSP"):
        hits.append("EBOOT.BIN: not ~PSP signed")
    sp = text_sources.title_span(sfo)
    title = sfo[sp.offset:sp.offset + sp.size].decode("utf-8")
    if JP.search(title):
        hits.append(f"PARAM.SFO TITLE: {title!r}")

    elf = extract.original_elf(eboot)
    for m in text_sources.JP_RUN.finditer(elf, 0xa0 + 0x20a670, 0xa0 + 0x246909):
        addr = m.start() - 0xa0
        text = m.group().decode("utf-8")
        if text_sources.RESIDUE.get(addr) != text:
            hits.append(f"EBOOT.ELF @0x{addr:x}: {text[:60]!r}")

    _scan_kpd(dp, 0, "", hits)

    dlc_dir = BUILD.parent / "ULJS00441"
    if (dlc_dir / "PARAM.PBP").is_file():
        pbp = (dlc_dir / "PARAM.PBP").read_bytes()
        sp = text_sources.title_span(pbp)
        title = pbp[sp.offset:sp.offset + sp.size].decode("utf-8")
        if JP.search(title):
            hits.append(f"PARAM.PBP TITLE: {title!r}")
    for edat in sorted(dlc_dir.glob("DlcPack_*.EDAT")):
        pack = int(edat.stem.split("_")[-1])
        _scan_kpd(edat.read_bytes(), pack, edat.name + "::", hits)

    for h in hits[:40]:
        print(h)
    print(f"jp_left: {len(hits)} unexpected Japanese runs")
    return 1 if hits else 0


def check_boxes():
    """Export all live script rows as id<TAB>group<TAB>jp<TAB>en and run the skill's boxes.py against docs/boxes.tsv."""
    out = ROOT / "build/boxes_text.tsv"
    out.parent.mkdir(parents=True, exist_ok=True)
    rows = [r for _, block in compose.blocks() for r in block]
    with out.open("w", encoding="utf-8", newline="\n") as f:
        for row in rows:
            if marker.excluded(row):
                continue
            for j, grp in enumerate(windows.groups(row)):
                jp = row["speaker"] if grp == "speaker" else row["jp"]
                en = row["en"]
                if grp == "speaker":
                    m = compose.TALK.match(en)
                    en = m[2] if m and m[2] else ""
                f.write(f"{row['id']}{f'#{j + 1}' if j else ''}\t{grp}\t{marker.display(jp)}\t{marker.display(en)}\n")
    return subprocess.run(
        [sys.executable, "-X", "utf8", str(Path(require()) / "boxes.py"), str(out), str(ROOT / "docs/boxes.tsv")],
        cwd=ROOT,
        stdin=subprocess.DEVNULL,
    ).returncode


def check_debug_off():
    """Verify BUILT has a signed ~PSP EBOOT and only the allowed release patches/strings (no debug hooks compiled in)."""
    import english

    blocks, _, stored = english.texts()
    (orig_eboot,) = insert.read_iso(ROM, insert.EXE)
    (built_eboot,) = insert.read_iso(BUILD, insert.EXE)
    problems = []
    if not built_eboot.startswith(b"~PSP"):
        problems.append("EBOOT.BIN is not ~PSP signed")
    rows = [r for block in blocks.values() for r in block if r["source"] == "EBOOT.ELF"]
    problems += inserted.executable(extract.original_elf(orig_eboot), extract.original_elf(built_eboot), rows, stored)
    for p in problems[:20]:
        print(p)
    print("debug_off: OK" if not problems else f"debug_off: {len(problems)} problems")
    return 1 if problems else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--jp-left", action="store_true")
    g.add_argument("--boxes", action="store_true")
    g.add_argument("--debug-off", action="store_true")
    a = ap.parse_args(argv)
    if a.jp_left:
        return check_jp_left()
    if a.boxes:
        return check_boxes()
    return check_debug_off()


if __name__ == "__main__":
    sys.exit(main())
