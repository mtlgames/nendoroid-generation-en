"""PSP debug-tool warp driver and savestate regenerator for Nendoroid Generation (ULJS00441).

PSP equivalent of scene_states.py (PPSSPP has no Lua; drives PPSSPPHeadless over psp.py's WebSocket).

Usage:
    python -X utf8 tools/debug/warp.py regen tools/debug/scenes.tsv --rom ISO --out work/states
        [--jobs 4] [--resume] [--scene NAME] [--sav-cases "work/saves/sav_*"] [--timeout 90]

Each scene cold-boots the ISO, reaches the target screen via RAM/phase/input control, verifies the
active Phase pointer and non-blank final frame, and writes OUT/<scene>.ppst + OUT/<scene>.png.
Each --sav-cases folder cold-boots with EncryptSave=False, loads Slot 1 through Title > Continue,
and verifies RAM money & level match the edited SAVE.DAT.
"""
from __future__ import annotations

import argparse
import base64
import glob
import shutil
import struct
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools/debug"))
from paths import ROM  # noqa: E402
from skill import lazy  # noqa: E402
import save as savemod  # noqa: E402

pool, psp = lazy("pool"), lazy("psp")

BASE_ADDR = 0x08804000
PLAIN_INI = Path(__file__).resolve().parent / "ppsspp-plain-save.ini"
BOOT_ROUTE = ROOT / "tools/routes/boot.txt"

# Singleton global pointer offsets relative to BASE_ADDR (verified in EBOOT.ELF 0x2feec..0x30040)
G = {
    "app": 0x225DF8,
    "gdata": 0x234538,
    "prog": 0x234540,
    "boot": 0x2386F0,
    "title": 0x238F14,
    "option": 0x234268,
    "install": 0x238710,
    "dlc": 0x2261E0,
    "im": 0x226290,
    "map": 0x226370,
    "battle": 0x2264C8,
    "ndch_sel": 0x2287A4,
    "ndch": 0x2289C8,
    "main_menu": 0x22DBA0,
    "char_menu": 0x22C33C,
    "item_menu": 0x22CDE4,
    "mission_menu": 0x22E444,
    "obeya_main": 0x2315D8,
    "obeya_equip": 0x2309B0,
    "obeya_party": 0x232390,
    "obeya_mission": 0x22F29C,
    "mission_clear": 0x22DE64,
    "shop": 0x23590C,
    "shop_buy": 0x236CA0,
    "shop_hair": 0x235380,
    "dance_menu": 0x237F14,
    "dance": 0x237F20,
    "staffroll": 0x238F30,
    "save": 0x234840,
    "load": 0x234810,
    "talk": 0x226228,
    "movie": 0x226320,
}


def r32(run: psp.Run, addr: int) -> int:
    return struct.unpack("<I", run.ws.mem(addr, 4))[0]


def w32(run: psp.Run, addr: int, val: int) -> None:
    run.ws.call("memory.write", address=addr, base64=base64.b64encode(struct.pack("<I", val)).decode())


def tap(run: psp.Run, key: str, wait_after: int = 45, hold: int = 6) -> None:
    f0 = run.frame()
    run.press({key})
    run.run_to(f0 + hold)
    run.press(set())
    if wait_after > 0:
        run.run_to(f0 + hold + wait_after)


def top_phase(run: psp.Run) -> int:
    app = r32(run, BASE_ADDR + G["app"])
    return r32(run, app + 0x294 + 0x14) if app else 0


def phase_ptr(run: psp.Run, key: str) -> int:
    return r32(run, BASE_ADDR + G[key])


def boot_to_title_menu(run: psp.Run) -> None:
    """Cold-boot fresh memstick through system-data dialog + logos + earth movie to Title Menu."""
    steps = psp.parse_route(BOOT_ROUTE.read_text(encoding="utf-8"))
    for f, _, keys in psp.plan(steps, sum(n for n, _ in steps), set()):
        run.run_to(f)
        run.press(keys)


def boot_seeded_to_load(run: psp.Run) -> None:
    """Cold-boot a memstick seeded with SYSTEM + GAME0000 saves to CLoadPhase (Title > Continue)."""
    # 1. Advance past boot logos + earth.pmf until TITLE::cTitlePhase is active
    # (read phase_ptr inside the loop because singletons are still 0 at frame 0!)
    run.run_to(120)
    while run.frame() < 2600:
        title_p = phase_ptr(run, "title")
        if title_p and top_phase(run) == title_p:
            break
        tap(run, "start", 50)
    title_p = phase_ptr(run, "title")
    load_p = phase_ptr(run, "load")
    if not title_p or top_phase(run) != title_p:
        raise RuntimeError(f"never reached TITLE::cTitlePhase (top={top_phase(run):#x} title={title_p:#x})")
    # 2. Wait for PRESS START fade-in, press Start -> Title menu (つづきから), then Circle -> CLoadPhase!
    run.run_to(run.frame() + 140)
    for _ in range(10):
        if top_phase(run) == load_p:
            return
        tap(run, "start", 60)
        if top_phase(run) == load_p:
            return
        tap(run, "circle", 80)
    if top_phase(run) != load_p:
        raise RuntimeError(f"never reached CLoadPhase (top={top_phase(run):#x} load={load_p:#x})")


def boot_from_save(run: psp.Run) -> int:
    """Load Slot 1 via CLoadPhase so all C++ managers, models, party, items, and maps initialize cleanly."""
    boot_seeded_to_load(run)
    # PSP system Load dialog: Slot 1 (circle) -> Confirm Yes (left + circle) -> OK (circle)
    run.run_to(run.frame() + 60)
    tap(run, "circle", 80)
    tap(run, "left", 25)
    tap(run, "circle", 200)
    tap(run, "circle", 180)
    map_p = phase_ptr(run, "map")
    talk_p = phase_ptr(run, "talk")
    # Wait until game exits CLoadPhase into CMapPhase (or CTalkPhase over CMapPhase)
    load_p = phase_ptr(run, "load")
    for _ in range(25):
        tp = top_phase(run)
        if tp == map_p:
            break
        if tp == talk_p:
            # Advance past any save-point talk line cleanly
            tap(run, "circle", 40)
            continue
        if tp == load_p:
            tap(run, "circle", 50)
            continue
        run.run_to(run.frame() + 30)
    return map_p


def read_scenes(path: Path) -> list[tuple[str, str, str, int, str]]:
    rows = []
    for ln in path.read_text(encoding="utf-8").splitlines():
        ln = ln.split("#", 1)[0].strip()
        if not ln:
            continue
        parts = ln.split("\t")
        if len(parts) != 5:
            raise ValueError(f"{path}: expected 5 tab-separated cols, got {parts!r}")
        rows.append((parts[0], parts[1], parts[2], int(parts[3]), parts[4]))
    return rows


def ensure_seed_save(iso: Path) -> Path:
    sav_dir = ROOT / "work/saves/sav_all_unlocked"
    if not (sav_dir / "ULJS00441GAME0000/SAVE.DAT").is_file():
        savemod.make_cases(iso, ROOT / "work/saves")
    return sav_dir


def run_scene(iso: Path, out_dir: Path, row: tuple[str, str, str, int, str], timeout: int = 90,
              *, seed=None, follow=None, dlc=None, flags=(), begin=None) -> str | None:
    """follow(run) replaces saving the state; begin(run) is called at frame 0; flags go to the emulator."""
    name, kind, proof_phase, frames, arg = row
    run_dir = out_dir / "_run" / name
    shutil.rmtree(run_dir, ignore_errors=True)
    run_dir.mkdir(parents=True, exist_ok=True)
    state_tmp = run_dir / f"{name}.ppst"

    needs_save = kind.startswith("save_") or kind == "title_load"
    ms = run_dir / "memstick"
    if dlc:
        shutil.copytree(dlc, ms / "PSP/GAME/ULJS00441")
    extra = []
    if needs_save:
        sav_dir = seed or ensure_seed_save(iso)
        psp.seed_saves(str(ms), str(sav_dir))
        extra = [f"--appendconfig={PLAIN_INI}"]

    run = psp.Run(psp.find_emu(None), str(iso), str(run_dir), memstick=str(ms), extra=[*extra, *flags])
    run.ws.s.settimeout(min(timeout, 25))
    try:
        if begin:
            begin(run)
        if kind == "boot_frame":
            for f, k in [(200, set()), (206, {"left"}), (246, set()), (252, {"circle"}), (258, set())]:
                run.run_to(f)
                run.press(k)
            run.run_to(258 + frames)
        elif kind == "title_start":
            steps = psp.parse_route(BOOT_ROUTE.read_text(encoding="utf-8"))[:-2]
            for f, _, keys in psp.plan(steps, sum(n for n, _ in steps), set()):
                run.run_to(f)
                run.press(keys)
            run.run_to(run.frame() + frames)
        elif kind == "title_menu":
            boot_to_title_menu(run)
            run.run_to(run.frame() + frames)
        elif kind == "title_menu_opt":
            boot_to_title_menu(run)
            for _ in range(int(arg)):
                tap(run, "right", 35)
            tap(run, "circle", frames)
        elif kind == "title_replace_clean":
            boot_to_title_menu(run)
            app = r32(run, BASE_ADDR + G["app"])
            pm = app + 0x294
            w32(run, pm + 0x10, phase_ptr(run, proof_phase))
            w32(run, pm + 0x0C, 2)
            run.run_to(run.frame() + frames)
        elif kind == "title_load":
            boot_seeded_to_load(run)
            run.run_to(run.frame() + frames)
        elif kind == "newgame_talk":
            boot_to_title_menu(run)
            tap(run, "left", 30)
            tap(run, "circle", frames)
        elif kind == "chapter_card":
            boot_to_title_menu(run)
            tap(run, "left", 30)
            tap(run, "circle", 360)
            app = r32(run, BASE_ADDR + G["app"])
            pm = app + 0x294
            talk_p = phase_ptr(run, "talk")
            map_p = phase_ptr(run, "map")
            for _ in range(15):
                tp = top_phase(run)
                if tp == talk_p:
                    w32(run, pm + 0x0C, 4)  # skip Gumako disclaimer -> triggers Ch1 chapter card!
                    run.run_to(run.frame() + 60)
                    continue
                if tp == map_p:
                    break
                run.run_to(run.frame() + 30)
            run.run_to(run.frame() + frames)
        elif kind == "save_map":
            map_p = boot_from_save(run)
            run.run_to(run.frame() + frames)
        elif kind == "save_replace":
            boot_from_save(run)
            app = r32(run, BASE_ADDR + G["app"])
            pm = app + 0x294
            w32(run, pm + 0x10, phase_ptr(run, proof_phase))
            w32(run, pm + 0x0C, 2)
            run.run_to(run.frame() + frames)
        elif kind == "save_push":
            boot_from_save(run)
            app = r32(run, BASE_ADDR + G["app"])
            pm = app + 0x294
            w32(run, pm + 0x10, phase_ptr(run, proof_phase))
            w32(run, pm + 0x0C, 1)
            run.run_to(run.frame() + frames)
        elif kind == "save_map_mode":
            map_p = boot_from_save(run)
            w32(run, map_p + 0x1AD0, int(arg))
            run.run_to(run.frame() + frames)
        elif kind == "save_main_sub":
            map_p = boot_from_save(run)
            w32(run, map_p + 0x1AD0, 8)
            run.run_to(run.frame() + 180)
            for _ in range(int(arg)):
                tap(run, "down", 30)
            tap(run, "circle", 60)
            if int(arg) == 0:
                tap(run, "circle", frames)
            else:
                run.run_to(run.frame() + frames)
        elif kind == "save_obeya_sub":
            map_p = boot_from_save(run)
            w32(run, map_p + 0x1AD0, 2)
            run.run_to(run.frame() + 180)
            for _ in range(int(arg)):
                tap(run, "down", 30)
            tap(run, "circle", 60)
            if int(arg) == 0:
                tap(run, "circle", frames)
            else:
                run.run_to(run.frame() + frames)
        elif kind == "save_shop_sub":
            map_p = boot_from_save(run)
            w32(run, map_p + 0x1AD0, 17)
            run.run_to(run.frame() + 180)
            for _ in range(int(arg)):
                tap(run, "down", 30)
            tap(run, "circle", 80)
            tap(run, "circle", frames)
        elif kind == "save_battle_win":
            map_p = boot_from_save(run)
            w32(run, map_p + 0x1AD0, 1)
            run.run_to(run.frame() + 650)
            # Party is Lv99 vs Ch1 enemy -> select attacks for all 4 chars and wait for Victory Result!
            for _ in range(20):
                tap(run, "circle", 55)
            run.run_to(run.frame() + frames)
        elif kind == "save_staffroll":
            map_p = boot_from_save(run)
            w32(run, map_p + 0x1AD0, 0xB)
            app = r32(run, BASE_ADDR + G["app"])
            pm = app + 0x294
            movie_p = phase_ptr(run, "movie")
            for _ in range(30):
                run.run_to(run.frame() + 30)
                if r32(run, pm + 0x14) == movie_p:
                    w32(run, pm + 0x0C, 4)  # pop ending.pmf -> scrolling credits!
                    break
            run.run_to(run.frame() + frames)
        else:
            raise ValueError(f"unknown scene kind {kind!r}")

        fin = run.shot("final.png")
        tp = top_phase(run)
        want = phase_ptr(run, proof_phase)
        phase_ok = (tp == want) if want else (tp != 0)
        if proof_phase == "boot":
            phase_ok = tp in (want, phase_ptr(run, "movie"), phase_ptr(run, "title"))
        is_blank = psp.blank(fin)
        status_word = "SCENE_OK" if (phase_ok and not is_blank) else "SCENE_FAIL"
        (run_dir / "log.txt").write_text(
            f"{status_word} scene={name} top={tp:#x} want={want:#x} blank={is_blank}\n",
            encoding="utf-8",
        )
        if not phase_ok:
            return f"{name}: phase mismatch top={tp:#x} want={want:#x} ({proof_phase}) ({run_dir})"
        if is_blank:
            return f"{name}: blank final frame ({run_dir})"

        if follow is not None:
            follow(run)
            return None
        run.save_state(str(state_tmp))
        if not state_tmp.is_file():
            return f"{name}: no savestate written"
        shutil.move(str(state_tmp), str(out_dir / f"{name}.ppst"))
        shutil.copy(fin, str(out_dir / f"{name}.png"))
        (run_dir / "scene.txt").write_text(repr(row), encoding="utf-8")
        return None
    except Exception as e:
        return f"{name}: {e} ({run_dir})"
    finally:
        run.close()


def run_sav_case(iso: Path, out_dir: Path, sav_dir: Path, timeout: int = 90) -> str | None:
    """Cold-boot edited save with EncryptSave=False, load Slot 1, verify RAM money & level match SAVE.DAT!"""
    sav_file = savemod.find_game_save(sav_dir)
    raw = sav_file.read_bytes()
    ok, msg = savemod.verify_save_bytes(raw)
    if not ok:
        return f"{sav_dir}: invalid SAVE.DAT ({msg})"
    want_money = struct.unpack_from("<I", raw, savemod.OFF_MONEY)[0]
    want_lv = struct.unpack_from("<H", raw, savemod.OFF_CHARS + 8)[0]

    run_dir = out_dir / "_sav" / sav_dir.name
    shutil.rmtree(run_dir, ignore_errors=True)
    ms = run_dir / "memstick"
    psp.seed_saves(str(ms), str(sav_dir))
    run = psp.Run(psp.find_emu(None), str(iso), str(run_dir), memstick=str(ms),
                  extra=[f"--appendconfig={PLAIN_INI}"])
    run.ws.s.settimeout(min(timeout, 25))
    try:
        boot_from_save(run)
        fin = run.shot("final.png")
        prog = r32(run, BASE_ADDR + G["prog"])
        gdata = r32(run, BASE_ADDR + G["gdata"])
        got_money = r32(run, prog + 0x3B0)
        got_lv = struct.unpack("<H", run.ws.mem(gdata + 8, 2))[0]
        tp = top_phase(run)
        in_game = tp in (phase_ptr(run, "map"), phase_ptr(run, "talk"), phase_ptr(run, "im"))
        if psp.blank(fin):
            return f"{sav_dir}: blank final frame ({run_dir})"
        if not in_game or got_money != want_money or got_lv != want_lv:
            return (f"{sav_dir}: load mismatch in_game={in_game} top={tp:#x} "
                    f"money={got_money}!=want({want_money}) lv={got_lv}!=want({want_lv}) ({run_dir})")
        return None
    except Exception as e:
        return f"{sav_dir}: {e} ({run_dir})"
    finally:
        run.close()


def _sub_worker(args_list: list[str], log_path: Path, timeout: int) -> tuple[int, str]:
    """Run one worker via pool.run_cmd (kills process tree on timeout; ignores emulator-slot queue time)."""
    log_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [sys.executable, "-X", "utf8", __file__, *args_list]
    for attempt in range(2):
        rc = pool.run_cmd(cmd, str(log_path), timeout)
        out = log_path.read_text(encoding="utf-8", errors="replace").strip() if log_path.is_file() else ""
        if rc == 0 or attempt == 1:
            return rc, out or (f"timeout after {timeout}s" if rc == 124 else f"exit {rc}")
    return 1, "unknown error"


def same_picture(out_dir: Path, rows: list[tuple[str, str, str, int, str]]) -> list[list[str]]:
    by: dict[bytes, list[str]] = {}
    for name, *_ in rows:
        p = out_dir / f"{name}.png"
        if p.is_file():
            by.setdefault(p.read_bytes(), []).append(name)
    return [g for g in by.values() if len(g) > 1]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_reg = sub.add_parser("regen")
    p_reg.add_argument("scenes", type=Path)
    p_reg.add_argument("--rom", type=Path, default=ROM)
    p_reg.add_argument("--out", type=Path, default=ROOT / "work/states")
    p_reg.add_argument("--jobs", type=int, default=4)
    p_reg.add_argument("--resume", action="store_true")
    p_reg.add_argument("--scene", help="run only this single scene name")
    p_reg.add_argument("--sav-cases", help="glob of edited save folders to boot-check")
    p_reg.add_argument("--verify-viewer", action="store_true", help="also verify tools/debug/viewer.py renders strings in-game")
    p_reg.add_argument("--timeout", type=int, default=90)

    p_one = sub.add_parser("_one-scene")
    p_one.add_argument("scenes", type=Path)
    p_one.add_argument("name")
    p_one.add_argument("--rom", type=Path, required=True)
    p_one.add_argument("--out", type=Path, required=True)
    p_one.add_argument("--timeout", type=int, default=90)

    p_sav = sub.add_parser("_one-sav")
    p_sav.add_argument("sav_dir", type=Path)
    p_sav.add_argument("--rom", type=Path, required=True)
    p_sav.add_argument("--out", type=Path, required=True)
    p_sav.add_argument("--timeout", type=int, default=90)

    a = ap.parse_args(argv)
    if a.cmd == "_one-scene":
        rows = {r[0]: r for r in read_scenes(a.scenes)}
        miss = run_scene(a.rom, a.out, rows[a.name], timeout=a.timeout)
        if miss:
            print(miss)
            return 1
        print(f"ok {a.name}")
        return 0

    if a.cmd == "_one-sav":
        miss = run_sav_case(a.rom, a.out, a.sav_dir, timeout=a.timeout)
        if miss:
            print(miss)
            return 1
        print(f"ok {a.sav_dir.name}")
        return 0

    rows = read_scenes(a.scenes)
    if a.scene:
        rows = [r for r in rows if r[0] == a.scene]
        if not rows:
            sys.exit(f"unknown scene {a.scene!r}")
    a.out.mkdir(parents=True, exist_ok=True)
    ensure_seed_save(a.rom)

    rom_mtime = max(a.rom.stat().st_mtime, Path(__file__).stat().st_mtime)
    todo_rows = []
    for r in rows:
        name = r[0]
        done = a.out / f"{name}.ppst"
        stamp = a.out / "_run" / name / "scene.txt"
        if (a.resume and done.is_file() and done.stat().st_mtime >= rom_mtime
                and stamp.is_file() and stamp.read_text(encoding="utf-8") == repr(r)):
            print(f"[skip] {name}", flush=True)
            continue
        todo_rows.append(r)

    saves = sorted(Path(p) for p in glob.glob(a.sav_cases) if Path(p).is_dir()) if a.sav_cases else []
    if a.sav_cases and not saves:
        sys.exit(f"--sav-cases {a.sav_cases!r}: no matching folders")

    jobs: list[tuple[str, list[str], Path]] = []
    for r in todo_rows:
        jobs.append((r[0], ["_one-scene", str(a.scenes), r[0], "--rom", str(a.rom), "--out", str(a.out), "--timeout", str(a.timeout)],
                     a.out / "_run" / f"{r[0]}.worker.log"))
    for s in saves:
        jobs.append((f"sav:{s.name}", ["_one-sav", str(s), "--rom", str(a.rom), "--out", str(a.out), "--timeout", str(a.timeout)],
                     a.out / "_sav" / f"{s.name}.worker.log"))

    misses = []
    t0 = time.time()
    with ThreadPoolExecutor(max(1, a.jobs)) as ex:
        futs = {ex.submit(_sub_worker, cmd, logp, a.timeout): label for label, cmd, logp in jobs}
        for i, fut in enumerate(as_completed(futs), 1):
            label = futs[fut]
            rc, out = fut.result()
            if rc != 0:
                misses.append(f"{label}: {out}")
                print(f"[{i}/{len(jobs)}] FAIL {label}: {out}", flush=True)
            else:
                print(f"[{i}/{len(jobs)}] ok {label}", flush=True)

    total = len(rows) + len(saves)
    if a.verify_viewer:
        v_out = a.out / "_viewer"
        v_log = a.out / "_viewer.worker.log"
        v_cmd = [
            sys.executable, "-X", "utf8", str(Path(__file__).resolve().parent / "viewer.py"),
            "--rom", str(a.rom), "--out", str(v_out),
            "--text", "[TALK_R Gumako][COL SYS_DEF]Viewer check: ASCII VWF ok!",
            "--mwm", "pkdata/first_read_00.kpd::msg/msg_mission_00.mwm:0",
            "--sheet",
        ]
        v_rc = pool.run_cmd(v_cmd, str(v_log), a.timeout)
        v_txt = v_log.read_text(encoding="utf-8", errors="replace").strip() if v_log.is_file() else ""
        total += 1
        if v_rc != 0:
            misses.append(f"viewer: {v_txt}")
            print(f"[viewer] FAIL: {v_txt}", flush=True)
        else:
            print(f"[viewer] ok -> {v_out}", flush=True)
    print(f"{total - len(misses)}/{total} ok in {time.time() - t0:.1f}s -> {a.out}")
    for m in misses:
        print("MISS", m)
    for g in same_picture(a.out, rows):
        print("SAME PICTURE", *g)
    return 1 if misses else 0


if __name__ == "__main__":
    sys.exit(main())
