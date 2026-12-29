"""In-game String Viewer for Nendoroid Generation (ULJS00441).

Cold-boots the ISO, hooks ConvertUtf8ToUtf16 (base + 0x0d1494) over PPSSPPHeadless WebSocket,
injects arbitrary UTF-8 strings (packed with [PAGE] tags into safe ring-slot scratch memory),
captures each rendered dialogue box, logs `TEXT <id>` lines for textcover.py, and builds a contact sheet.

Usage:
    python -X utf8 tools/debug/viewer.py --rom ISO --out work/qa/viewer
        (--text "Hello!" ... | --tsv FILE [--start 0 --limit 20] | --mwm SPEC ... | --lbn SPEC ...)
        [--sheet] [--raw]

MWM SPEC examples:
    msg/msg_chapter_00.mwm:1
    pkdata/first_read_00.kpd::msg/msg_item_00.mwm:1

LBN SPEC examples:
    pkdata/script/main_scenario/mainscenario00.kpd::ch00_Gakkou_main00.lbn:0
"""
from __future__ import annotations

import argparse
import base64
import re
import shutil
import struct
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from paths import ROM  # noqa: E402
from skill import SCRIPTS  # noqa: E402

sys.path.append(str(SCRIPTS))
import iso9660  # noqa: E402
import psp  # noqa: E402

BASE_ADDR = 0x08804000
BP_UTF8 = BASE_ADDR + 0x0D1494  # ConvertUtf8ToUtf16(this=$a0, utf8_ptr=$a1, out_len=$a2)
BOOT_ROUTE = ROOT / "tools/routes/boot.txt"
MAX_BATCH_BYTES = 1600  # fits safely inside the 2048-byte ring slot buffer


def walk_dplk(buf: bytes) -> dict[str, tuple[int, int]]:
    assert buf[:4] == b"DPLK", "not a DPLK archive"
    toc_off = struct.unpack_from("<Q", buf, 0x18)[0]
    data_off = struct.unpack_from("<Q", buf, 0x28)[0]
    files: dict[str, tuple[int, int]] = {}

    def rec(node_off: int, prefix: str) -> None:
        entries_off = struct.unpack_from("<I", buf, node_off + 4)[0]
        sub_off = struct.unpack_from("<Q", buf, node_off + 0x10)[0]
        rel_data = struct.unpack_from("<Q", buf, node_off + 0x20)[0]
        cnt = struct.unpack_from("<H", buf, node_off + 0x30)[0]
        for i in range(cnt):
            e = node_off + entries_off + i * 0x50
            is_file, off, sz = struct.unpack_from("<QQQ", buf, e)
            name = buf[e + 0x1A:e + 0x50].split(b"\x00", 1)[0].decode("ascii", errors="replace")
            full = f"{prefix}/{name}" if prefix else name
            if is_file:
                files[full] = (data_off + rel_data + off, sz)
            else:
                rec(node_off + sub_off + off, full)

    rec(toc_off, "")
    return files


def read_kpd_file(iso: Path, spec_path: str) -> bytes:
    """Read a file from DATAPACK.KPD inside ISO (supports `outer.kpd::inner/path`) without loading 300 MB."""
    with open(iso, "rb") as f:
        files = {p.lstrip("/"): (lba, ln) for p, lba, ln, _ in iso9660.listing(f)}
        lba, ln = files["PSP_GAME/USRDIR/DATAPACK.KPD"]
        base_off = lba * 2048
        f.seek(base_off)
        hdr = f.read(0x40)
        assert hdr[:4] == b"DPLK"
        toc_off, toc_size, data_off = struct.unpack_from("<QQQ", hdr, 0x18)
        f.seek(base_off + toc_off)
        toc = f.read(toc_size)

        def walk_toc(node_rel: int, prefix: str, out: dict[str, tuple[int, int]]) -> None:
            entries_off = struct.unpack_from("<I", toc, node_rel + 4)[0]
            sub_off = struct.unpack_from("<Q", toc, node_rel + 0x10)[0]
            rel_data = struct.unpack_from("<Q", toc, node_rel + 0x20)[0]
            cnt = struct.unpack_from("<H", toc, node_rel + 0x30)[0]
            for i in range(cnt):
                e = node_rel + entries_off + i * 0x50
                is_file, off, sz = struct.unpack_from("<QQQ", toc, e)
                name = toc[e + 0x1A:e + 0x50].split(b"\x00", 1)[0].decode("ascii", errors="replace")
                full = f"{prefix}/{name}" if prefix else name
                if is_file:
                    out[full] = (data_off + rel_data + off, sz)
                else:
                    walk_toc(node_rel + sub_off + off, full, out)

        top: dict[str, tuple[int, int]] = {}
        walk_toc(0, "", top)
        if "::" in spec_path:
            outer, inner = spec_path.split("::", 1)
            o, s = top[outer]
            f.seek(base_off + o)
            sub = f.read(s)
            sub_idx = walk_dplk(sub)
            io, isz = sub_idx[inner]
            return sub[io:io + isz]
        o, s = top[spec_path]
        f.seek(base_off + o)
        return f.read(s)


def parse_mwm(buf: bytes) -> dict[int, str]:
    magic, _ver, toff, cnt, stride = struct.unpack_from("<4sIIII", buf, 0)
    assert magic == b"MWMS", f"not MWMS: {magic!r}"
    pool = toff + cnt * stride
    out = {}
    for i in range(cnt):
        mid, _fl, blen, off = struct.unpack_from("<IIII", buf, toff + i * stride)
        out[mid] = buf[pool + off:pool + off + blen].decode("utf-16le")
    return out


def parse_lbn_strings(buf: bytes) -> list[str]:
    """Extract all LUA_TSTRING constants from a Lua 5.1 bytecode chunk (.lbn)."""
    assert buf[:5] == b"\x1bLuaQ", "not a Lua 5.1 chunk"
    pos = 12
    out: list[str] = []

    def r_u32() -> int:
        nonlocal pos
        v = struct.unpack_from("<I", buf, pos)[0]
        pos += 4
        return v

    def r_str() -> bytes:
        nonlocal pos
        n = r_u32()
        if n == 0:
            return b""
        s = buf[pos:pos + n - 1]
        pos += n
        return s

    def parse_proto() -> None:
        nonlocal pos
        r_str()  # source
        pos += 12  # linedefined, lastlinedefined, nups/numparams/is_vararg/maxstacksize
        code_n = r_u32()
        pos += code_n * 4
        const_n = r_u32()
        for _ in range(const_n):
            t = buf[pos]
            pos += 1
            if t == 0:
                pass
            elif t == 1:
                pos += 1
            elif t == 3:
                pos += 8
            elif t == 4:
                raw = r_str()
                try:
                    out.append(raw.decode("utf-8"))
                except UnicodeDecodeError:
                    pass
            else:
                raise ValueError(f"unknown Lua const type {t}")
        proto_n = r_u32()
        for _ in range(proto_n):
            parse_proto()
        line_n = r_u32()
        pos += line_n * 4
        loc_n = r_u32()
        for _ in range(loc_n):
            r_str()
            pos += 8
        up_n = r_u32()
        for _ in range(up_n):
            r_str()

    parse_proto()
    return out


def load_items(iso: Path, args: argparse.Namespace) -> list[tuple[str, str]]:
    items: list[tuple[str, str]] = []
    for i, t in enumerate(args.text or ()):
        items.append((f"txt_{i:03d}", t.replace("\\n", "\n")))
    for spec in args.mwm or ():
        path, sid = spec.rsplit(":", 1)
        tbl = parse_mwm(read_kpd_file(iso, path))
        mid = int(sid, 0)
        if mid not in tbl:
            raise KeyError(f"{path}: missing MWM id {mid}")
        items.append((f"mwm_{Path(path).stem}_{mid}", tbl[mid]))
    for spec in args.lbn or ():
        path, sidx = spec.rsplit(":", 1)
        strs = parse_lbn_strings(read_kpd_file(iso, path))
        idx = int(sidx, 0)
        items.append((f"lbn_{Path(path).stem}_{idx}", strs[idx]))
    if args.tsv:
        rows = []
        for ln in Path(args.tsv).read_text(encoding="utf-8").splitlines():
            if not ln.strip() or ln.startswith("#"):
                continue
            parts = ln.split("\t")
            rows.append((parts[0], parts[1].replace("\\n", "\n")))
        if args.ids:
            want = set(args.ids.split(","))
            rows = [r for r in rows if r[0] in want]
        else:
            rows = rows[args.start:args.start + args.limit]
        items.extend(rows)
    if not items:
        raise ValueError("provide at least one --text, --mwm, --lbn, or --tsv")
    return items


def format_for_box(item_id: str, text: str, raw: bool) -> str:
    if raw:
        return text
    if text.startswith("[TALK"):
        return text
    return f"[TALK_R {item_id[:20]}][COL SYS_DEF]{text}"


def chunk_batches(items: list[tuple[str, str]], raw: bool) -> list[list[tuple[str, str]]]:
    """Group items into [PAGE]-joined UTF-8 batches under MAX_BATCH_BYTES."""
    batches: list[list[tuple[str, str]]] = []
    cur: list[tuple[str, str]] = []
    cur_len = 0
    for item_id, text in items:
        formatted = format_for_box(item_id, text, raw)
        # Strip trailing [PAGE] so we join cleanly with exactly one [PAGE] per item boundary
        formatted = re.sub(r"\[PAGE\]\s*$", "", formatted)
        blen = len(formatted.encode("utf-8")) + 8
        if cur and cur_len + blen > MAX_BATCH_BYTES:
            batches.append(cur)
            cur, cur_len = [], 0
        cur.append((item_id, formatted))
        cur_len += blen
    if cur:
        batches.append(cur)
    return batches


def view_strings(iso: Path, out_dir: Path, items: list[tuple[str, str]], raw: bool = False, sheet: bool = False) -> int:
    shutil.rmtree(out_dir, ignore_errors=True)
    out_dir.mkdir(parents=True, exist_ok=True)
    batches = chunk_batches(items, raw)
    cover_lines: list[str] = []
    shot_idx = 0

    emu = psp.find_emu(None)
    # Run each batch on a clean cold boot (or sequential lines within 1 boot — Ch1 intro has 2 back-to-back Talk lines!)
    for b_idx, batch in enumerate(batches):
        b_dir = out_dir / f"_b{b_idx:03d}"
        run = psp.Run(emu, str(iso), str(b_dir))
        run.ws.s.settimeout(25)

        def r32(a: int) -> int:
            return struct.unpack("<I", run.ws.mem(a, 4))[0]

        def wbytes(a: int, b: bytes) -> None:
            run.ws.call("memory.write", address=a, base64=base64.b64encode(b).decode())

        try:
            steps = psp.parse_route(BOOT_ROUTE.read_text(encoding="utf-8"))
            for f, _, keys in psp.plan(steps, sum(n for n, _ in steps), set()):
                run.run_to(f)
                run.press(keys)
            # New Game -> Ch1 opening Gumako dialogue!
            f0 = run.frame()
            run.press({"left"}); run.run_to(f0 + 6); run.press(set()); run.run_to(f0 + 40)
            run.press({"circle"}); run.run_to(f0 + 46); run.press(set())

            run.ws.call("cpu.breakpoint.add", address=BP_UTF8, enabled=True)
            target_us = run.base + round((run.frame() + 600) * psp.FRAME_US)
            swapped = False
            combined = "[PAGE]".join(txt for _, txt in batch)
            payload = combined.encode("utf-8") + b"\x00"
            assert len(payload) < 2048, f"batch too long ({len(payload)} B)"

            while True:
                st = run.ws.call("cpu.status")
                if st["pc"] == BP_UTF8:
                    regs = run.ws.call("cpu.getAllRegs")["categories"][0]["uintValues"]
                    a0 = regs[4]
                    slot = r32(a0 + 0x6940) & 3
                    scratch = a0 + 0x4940 + (((slot + 2) & 3) << 11)
                    wbytes(scratch, payload)
                    run.ws.call("cpu.setReg", name="a1", value=scratch)
                    swapped = True
                    break
                if st["us"] >= target_us - 100:
                    break
                if st["stepping"]:
                    run.ws.call("cpu.runUntilTime", us=target_us)
                run.wait_stop(target_us)

            run.ws.call("cpu.breakpoint.remove", address=BP_UTF8)
            if not swapped:
                raise RuntimeError(f"batch {b_idx}: BP_UTF8 never hit")

            # Step through every page in this batch: finish typewriter with Circle -> shoot -> advance with Circle!
            for item_id, txt in batch:
                # An individual item might itself contain internal [PAGE] tags!
                sub_pages = txt.count("[PAGE]") + 1
                for sp in range(sub_pages):
                    run.run_to(run.frame() + 20)
                    f1 = run.frame()
                    run.press({"circle"}); run.run_to(f1 + 6); run.press(set())  # instant complete typewriter
                    run.run_to(f1 + 26)
                    safe_id = re.sub(r"[^A-Za-z0-9_-]", "_", item_id)[:40]
                    sfx = f"_p{sp}" if sub_pages > 1 else ""
                    shot_name = f"v{shot_idx:04d}_{safe_id}{sfx}.png"
                    png = run.shot(shot_name)
                    if psp.blank(png):
                        raise RuntimeError(f"{item_id}: blank shot {png}")
                    shutil.copy(png, out_dir / shot_name)
                    shot_idx += 1
                    # Advance to next page
                    f2 = run.frame()
                    run.press({"circle"}); run.run_to(f2 + 6); run.press(set())
                    run.run_to(f2 + 24)
                cover_lines.append(f"TEXT {item_id}")
        finally:
            run.close()

    (out_dir / "cover.log").write_text("\n".join(cover_lines) + "\n", encoding="utf-8")
    if sheet:
        subprocess.run(
            [sys.executable, "-X", "utf8", str(Path(SCRIPTS) / "sheet.py"),
             str(out_dir / "v*.png"), "--out", str(out_dir / "sheet.png"), "--cols", "2"],
            check=True,
        )
    print(f"viewer ok: {len(items)} strings ({shot_idx} pages) -> {out_dir}")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rom", type=Path, default=ROM)
    ap.add_argument("--out", type=Path, default=ROOT / "work/qa/viewer")
    ap.add_argument("--text", action="append", help="literal UTF-8 string to render")
    ap.add_argument("--mwm", action="append", help="MWM spec: path:id or outer.kpd::inner.mwm:id")
    ap.add_argument("--lbn", action="append", help="LBN spec: path:idx or outer.kpd::inner.lbn:idx")
    ap.add_argument("--tsv", type=Path, help="TSV file of id<TAB>text")
    ap.add_argument("--ids", help="comma-separated IDs to filter from --tsv")
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--limit", type=int, default=20)
    ap.add_argument("--raw", action="store_true", help="do not auto-prepend [TALK_R id] to plain strings")
    ap.add_argument("--sheet", action="store_true", help="build contact sheet.png")
    a = ap.parse_args(argv)
    items = load_items(a.rom, a)
    return view_strings(a.rom, a.out, items, raw=a.raw, sheet=a.sheet)


if __name__ == "__main__":
    sys.exit(main())
