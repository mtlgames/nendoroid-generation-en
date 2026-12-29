# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 3. Identity build is next. Phase 2 (debug tool) passed. No build exists yet.
- **Done:**
  - Phase 0: hooks, `tools/check.py`, `tools/smoke.py`, `rom.sha1`, PPSSPP, rulings D1–D9. Original boots to title menu with `tools/routes/boot.txt` (~5 s).
  - Phase 1: Full recon documented in `docs/re/` (`disc-and-archives.md`, `text.md`, `font.md`, `graphics.md`, `debug-leads.md`). Key facts: uncompressed `DPLK` v1.0 containers (`DATAPACK.KPD` + 451 nested KPDs), `pyeboot`-roundtrippable `EBOOT.BIN`, 3 uncompressed text sources (`.mwm` UTF-16LE, `.lbn` Lua 5.1 UTF-8, `EBOOT.ELF` `.rodata` UTF-8), custom `FTLO` bitmap font with native ASCII + proportional VWF, 48 unique Japanese GIMs (0 PMF edits needed), 11 plain-`DPLK` DLC EDATs outside the ISO.
  - Phase 2: Full PSP WebSocket debug tool (`tools/debug/`), verified 34/34 green on the original ISO:
    - `tools/debug/save.py` + `tools/debug/save_layout.md` + `tools/debug/ppsspp-plain-save.ini`: captures real unencrypted `SAVE.DAT` (`EncryptSave = False`), edits money/levels/HP/stats/party/bench/maps/missions/items/flags, and recalculates the exact `EBOOT.ELF` `0x1670e8` 64-bit checksum (`tests/test_save.py`). All 3 edited save cases (`work/saves/sav_rich`, `sav_midgame`, `sav_all_unlocked`) load cleanly via `Title -> Continue` and match RAM values.
    - `tools/debug/warp.py` + `tools/debug/scenes.tsv`: PSP equivalent of `scene_states.py` (PPSSPP has no Lua; uses `psp.py` WebSocket + `pool.run_cmd`). All 30 scenes (boot notice/copyright, title, options, data install, DLC list, Ch1 talk & chapter card, field map, intermission, main/char/item/mission/obeya/save/load menus, shop & buy list, battle encounter/cmd/action, dance menu, NDCH select & room, scrolling credits) cold-boot, pass RAM phase verification (`SCENE_OK`), and write `.ppst` + non-blank `.png` proof shots to `work/states/`.
    - `tools/debug/viewer.py`: in-game String Viewer hooking `ConvertUtf8ToUtf16` (`BASE + 0x0d1494`) via safe ring-slot scratch memory (`a0 + 0x4940 + ((slot + 2) & 3) * 0x800`), packing `[PAGE]` batches of literal UTF-8, `.mwm`, `.lbn`, or `.tsv` strings through the game's real dialogue box with `cover.log` + `--sheet` (`tests/test_debug_tools.py`).
- **Next (phase 3):** build the identity unpack/repack pipeline (`tools/build.py`, `DPLK` packer/patcher, `EBOOT.BIN` decrypt/re-sign, `INSDIR/DATAPACK.KPD` PGD drm_type 1 roundtrip) and prove a byte-identical ISO rebuild test (`tests/test_identity.py`). Note: `tools/debug/warp.py` can immediately regenerate `work/states/` on `build/nendoroid_generation_en.iso` once builds exist.
- **Open bugs:** none.
- **Not checked:** keyboard input in the PPSSPP window (`tools/ppsspp/`, default settings). Input through `emu.py` / `psp.py` is proven.
- **Waiting on the user:** non-blocking note — `rom/ULJS00441/DlcPack_01..11.EDAT` sit outside the ISO (22 MWM + 545 LBN strings in sub-mission packs 07–11); defaulting to keeping them in scope as optional sidecar patches alongside the main ISO xdelta unless told disc-only.
