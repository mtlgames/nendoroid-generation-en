"""Save file capture, editor, and validator for Nendoroid Generation (ULJS00441).

Uses PPSSPP `[SystemParam] EncryptSave = False` (tools/debug/ppsspp-plain-save.ini) so SAVE.DAT is plain.

Usage:
    python -X utf8 tools/debug/save.py capture [--iso PATH] --out work/saves/base
    python -X utf8 tools/debug/save.py edit SRC DST [--money N] [--level N] [--hp N]
                                       [--party 0,1,2,3] [--bench 4,5,6] [--all-maps]
                                       [--unlock-missions] [--clear-main N] [--items TYPE:ID:QTY,...]
    python -X utf8 tools/debug/save.py check DIR
    python -X utf8 tools/debug/save.py make-cases [--iso PATH] [--out work/saves]
"""
from __future__ import annotations

import argparse
import base64
import shutil
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from paths import ROM  # noqa: E402
from skill import SCRIPTS  # noqa: E402

sys.path.append(str(SCRIPTS))
import psp  # noqa: E402

BASE_ADDR = 0x08804000
PLAIN_INI = Path(__file__).resolve().parent / "ppsspp-plain-save.ini"

SAVE_MAGIC = b"NNDG"
SAVE_VERSION = 0x00010000
SAVE_SIZE = 0x9B28
SYS_MAGIC = b"NNDS"
SYS_SIZE = 0x20

# Key offsets in SAVE.DAT
OFF_CHARS = 0x0018
CHAR_STRIDE = 0x154
PLAYABLE_SLOTS = [0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 22, 23]

OFF_ACTIVE_INIT = 0x3858
OFF_ACTIVE_IDS = 0x385C
OFF_ACTIVE_CNT = 0x386C
OFF_BENCH_IDS = 0x3870
OFF_BENCH_CNT = 0x38F0

OFF_MAIN_MISSIONS = 0x38F8
OFF_SUB_MISSIONS = 0x3978
OFF_FREE_MISSIONS = 0x39F8
OFF_MAP_FLAGS = 0x3A78
OFF_SYS_FLAGS = 0x3B78
OFF_EVT_FLAGS = 0x3B98
OFF_MONEY = 0x3C98
OFF_ITEMS = 0x3C9C
MAX_ITEM_SLOTS = 0x670


def calc_checksum(data: bytes) -> tuple[int, int]:
    """Exact port of EBOOT.ELF 0x1670e8(buf + 8, size - 8) -> (lo32, hi32)."""
    t0 = 0
    a3 = 1
    for idx, b in enumerate(data, start=1):
        t0 = (t0 + b * idx) & 0xFFFFFFFF
        a3 = (a3 * ((t0 + b) & 0xFFFFFFFF)) & 0xFFFFFFFF
    return a3, t0


def fix_checksum(buf: bytearray) -> bytearray:
    sz = struct.unpack_from("<I", buf, 0x10)[0]
    lo, hi = calc_checksum(bytes(buf[8:sz]))
    struct.pack_into("<II", buf, 0, lo, hi)
    return buf


def verify_save_bytes(raw: bytes) -> tuple[bool, str]:
    if len(raw) < 0x18:
        return False, f"too short ({len(raw)} bytes)"
    lo, hi, magic, ver, sz = struct.unpack_from("<II4sII", raw, 0)
    if magic not in (SAVE_MAGIC, SYS_MAGIC):
        return False, f"bad magic {magic!r} (encrypted save?)"
    if ver != SAVE_VERSION:
        return False, f"bad version {ver:#x}"
    if sz != len(raw):
        return False, f"size mismatch header={sz:#x} actual={len(raw):#x}"
    clo, chi = calc_checksum(raw[8:sz])
    if (lo, hi) != (clo, chi):
        return False, f"checksum mismatch stored=({lo:#x},{hi:#x}) calc=({clo:#x},{chi:#x})"
    return True, f"ok ({magic.decode()} {sz} bytes)"


def find_game_save(root: Path) -> Path:
    for cand in [root / "ULJS00441GAME0000" / "SAVE.DAT", root / "SAVE.DAT"]:
        if cand.is_file():
            return cand
    raise FileNotFoundError(f"no SAVE.DAT under {root}")


def set_bit(buf: bytearray, base_off: int, bit_idx: int, value: bool = True) -> None:
    byte_off = base_off + (bit_idx // 8)
    mask = 1 << (bit_idx % 8)
    if value:
        buf[byte_off] |= mask
    else:
        buf[byte_off] &= ~mask


def edit_save_bytes(
    raw: bytes,
    *,
    money: int | None = None,
    level: int | None = None,
    hp: int | None = None,
    stats: int | None = None,
    party: list[int] | None = None,
    bench: list[int] | None = None,
    all_maps: bool = False,
    unlock_missions: bool = False,
    clear_main: int | None = None,
    items: list[tuple[int, int, int]] | None = None,
    sys_flags: list[int] | None = None,
    evt_flags: list[int] | None = None,
) -> bytes:
    ok, msg = verify_save_bytes(raw)
    if not ok:
        raise ValueError(f"input SAVE.DAT invalid: {msg}")
    buf = bytearray(raw)

    if money is not None:
        struct.pack_into("<I", buf, OFF_MONEY, money)

    if level is not None or hp is not None or stats is not None:
        for slot in PLAYABLE_SLOTS:
            off = OFF_CHARS + slot * CHAR_STRIDE
            if level is not None:
                struct.pack_into("<H", buf, off + 8, level)
            if hp is not None:
                struct.pack_into("<HH", buf, off + 10, hp, hp)
            if stats is not None:
                struct.pack_into("<6H", buf, off + 16, *([stats] * 6))

    if party is not None:
        if not (1 <= len(party) <= 4):
            raise ValueError("party must have 1..4 member IDs")
        padded = party + [0xFFFFFFFF] * (4 - len(party))
        struct.pack_into("<I4II", buf, OFF_ACTIVE_INIT, 1, *padded, len(party))

    if bench is not None:
        if len(bench) > 32:
            raise ValueError("bench max 32")
        padded = bench + [0xFFFFFFFF] * (32 - len(bench))
        struct.pack_into("<32II", buf, OFF_BENCH_IDS, *padded, len(bench))

    if all_maps:
        for m in range(16):
            buf[OFF_MAP_FLAGS + m] |= 0x07

    if unlock_missions:
        for i in range(33):
            buf[OFF_MAIN_MISSIONS + i] |= 0x02
        for i in range(62):
            buf[OFF_SUB_MISSIONS + i] |= 0x02
        for i in range(11):
            buf[OFF_FREE_MISSIONS + i] |= 0x02

    if clear_main is not None:
        for i in range(min(clear_main, 33)):
            buf[OFF_MAIN_MISSIONS + i] = (buf[OFF_MAIN_MISSIONS + i] & ~0x01) | 0x0E  # unlocked+inspected+cleared

    if items:
        # Find first empty slot (type == 0xffffffff) or update existing matching (type, id)
        existing: dict[tuple[int, int], int] = {}
        first_free = 0
        for s in range(MAX_ITEM_SLOTS):
            t, iid, _cnt = struct.unpack_from("<III", buf, OFF_ITEMS + s * 12)
            if t == 0xFFFFFFFF:
                first_free = s
                break
            existing[(t, iid)] = s
            first_free = s + 1
        for itype, iid, qty in items:
            if (itype, iid) in existing:
                slot = existing[(itype, iid)]
            else:
                slot = first_free
                first_free += 1
            if slot < MAX_ITEM_SLOTS:
                struct.pack_into("<III", buf, OFF_ITEMS + slot * 12, itype, iid, qty)

    for bit in sys_flags or ():
        set_bit(buf, OFF_SYS_FLAGS, bit, True)
    for bit in evt_flags or ():
        set_bit(buf, OFF_EVT_FLAGS, bit, True)

    return bytes(fix_checksum(buf))


def capture_base_save(iso: Path, out_dir: Path) -> Path:
    """Cold-boot ISO with EncryptSave=False, open CSavePhase from Ch1 start, save real SAVE.DAT."""
    tmp = ROOT / "work/qa/_capture_save"
    shutil.rmtree(tmp, ignore_errors=True)
    emu = psp.find_emu(None)
    run = psp.Run(emu, str(iso), str(tmp), extra=[f"--appendconfig={PLAIN_INI}"])

    def r32(addr: int) -> int:
        return struct.unpack("<I", run.ws.mem(addr, 4))[0]

    def w32(addr: int, val: int) -> None:
        run.ws.call("memory.write", address=addr, base64=base64.b64encode(struct.pack("<I", val)).decode())

    try:
        steps = psp.parse_route((ROOT / "tools/routes/boot.txt").read_text(encoding="utf-8"))
        frames = sum(n for n, _ in steps)
        for f, _, keys in psp.plan(steps, frames, set()):
            run.run_to(f)
            run.press(keys)

        # New Game (left + circle)
        f0 = run.frame()
        for df, k in [(0, {"left"}), (6, set()), (40, {"circle"}), (46, set()), (240, set())]:
            run.run_to(f0 + df)
            run.press(k)

        # Push CSavePhase cleanly onto PhaseManager
        app = r32(BASE_ADDR + 0x225DF8)
        pm = app + 0x294
        save_p = r32(BASE_ADDR + 0x234840)
        w32(pm + 0x10, save_p)
        w32(pm + 0x0C, 1)

        f0 = run.frame()
        for df, k in [
            (130, {"circle"}), (136, set()),
            (230, {"circle"}), (236, set()),
            (330, {"left"}), (336, set()),
            (360, {"circle"}), (366, set()),
            (570, {"circle"}), (576, set()),
            (700, set()),
        ]:
            run.run_to(f0 + df)
            run.press(k)

        sd = tmp / "memstick/PSP/SAVEDATA"
        game_sav = sd / "ULJS00441GAME0000/SAVE.DAT"
        if not game_sav.is_file():
            raise RuntimeError(f"CSavePhase did not write {game_sav}")
        ok, msg = verify_save_bytes(game_sav.read_bytes())
        if not ok:
            raise RuntimeError(f"captured SAVE.DAT failed check: {msg}")
        shutil.rmtree(out_dir, ignore_errors=True)
        shutil.copytree(sd, out_dir)
        print(f"captured base save -> {out_dir} ({msg})")
        return out_dir
    finally:
        run.close()


def edit_save_dir(src: Path, dst: Path, **kwargs) -> Path:
    shutil.rmtree(dst, ignore_errors=True)
    shutil.copytree(src, dst)
    sav = find_game_save(dst)
    edited = edit_save_bytes(sav.read_bytes(), **kwargs)
    sav.write_bytes(edited)
    ok, msg = verify_save_bytes(edited)
    assert ok, msg
    return dst


def make_cases(iso: Path, out_root: Path) -> list[Path]:
    base = out_root / "base"
    if not (base / "ULJS00441GAME0000/SAVE.DAT").is_file():
        capture_base_save(iso, base)

    cases = [
        ("sav_rich", dict(money=999999, level=50, hp=5000, stats=150, party=[0, 1, 2, 3], bench=[4, 5, 6, 7, 8])),
        ("sav_midgame", dict(money=250000, level=65, hp=6500, stats=200, party=[0, 1, 4, 7],
                             bench=[2, 3, 5, 6, 8, 10, 11, 12], all_maps=True, clear_main=15)),
        ("sav_all_unlocked", dict(
            money=9999999, level=99, hp=9999, stats=999,
            party=[0, 1, 2, 3],
            bench=[s for s in PLAYABLE_SLOTS if s not in (0, 1, 2, 3)],
            all_maps=True, unlock_missions=True, clear_main=30,
            items=[(0, i, 99) for i in range(1, 25)],
        )),
    ]
    made = []
    for name, kw in cases:
        p = edit_save_dir(base, out_root / name, **kw)
        print(f"wrote {p}")
        made.append(p)
    return made


def parse_items(spec: str) -> list[tuple[int, int, int]]:
    out = []
    for tok in spec.split(","):
        if not tok.strip():
            continue
        t, i, q = (int(x, 0) for x in tok.split(":"))
        out.append((t, i, q))
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_cap = sub.add_parser("capture")
    p_cap.add_argument("--iso", type=Path, default=ROM)
    p_cap.add_argument("--out", type=Path, default=ROOT / "work/saves/base")

    p_ed = sub.add_parser("edit")
    p_ed.add_argument("src", type=Path)
    p_ed.add_argument("dst", type=Path)
    p_ed.add_argument("--money", type=int)
    p_ed.add_argument("--level", type=int)
    p_ed.add_argument("--hp", type=int)
    p_ed.add_argument("--stats", type=int)
    p_ed.add_argument("--party", help="comma-separated char slots (1..4)")
    p_ed.add_argument("--bench", help="comma-separated bench slots")
    p_ed.add_argument("--all-maps", action="store_true")
    p_ed.add_argument("--unlock-missions", action="store_true")
    p_ed.add_argument("--clear-main", type=int)
    p_ed.add_argument("--items", help="TYPE:ID:QTY,...")

    p_chk = sub.add_parser("check")
    p_chk.add_argument("path", type=Path)

    p_mk = sub.add_parser("make-cases")
    p_mk.add_argument("--iso", type=Path, default=ROM)
    p_mk.add_argument("--out", type=Path, default=ROOT / "work/saves")

    a = ap.parse_args(argv)
    if a.cmd == "capture":
        capture_base_save(a.iso, a.out)
        return 0
    if a.cmd == "edit":
        kw = dict(
            money=a.money, level=a.level, hp=a.hp, stats=a.stats,
            party=[int(x) for x in a.party.split(",")] if a.party else None,
            bench=[int(x) for x in a.bench.split(",")] if a.bench else None,
            all_maps=a.all_maps, unlock_missions=a.unlock_missions,
            clear_main=a.clear_main,
            items=parse_items(a.items) if a.items else None,
        )
        edit_save_dir(a.src, a.dst, **kw)
        print(f"edited -> {a.dst}")
        return 0
    if a.cmd == "check":
        sav = a.path if a.path.is_file() else find_game_save(a.path)
        ok, msg = verify_save_bytes(sav.read_bytes())
        print(f"{sav}: {msg}")
        return 0 if ok else 1
    if a.cmd == "make-cases":
        make_cases(a.iso, a.out)
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
