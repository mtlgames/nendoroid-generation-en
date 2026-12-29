# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 2. Debug tool is next. Phase 1 (research and recon) passed. No build exists yet.
- **Done:**
  - Phase 0: hooks, `tools/check.py`, `tools/smoke.py`, `rom.sha1`, PPSSPP, rulings D1–D9. Original boots to title menu with `tools/routes/boot.txt` (~5 s).
  - Phase 1: Full recon documented in `docs/re/` (`disc-and-archives.md`, `text.md`, `font.md`, `graphics.md`, `debug-leads.md`). Key verified facts:
    - `DATAPACK.KPD` (300 MB) and 451 nested `pkdata/*.kpd` archives are uncompressed `DPLK` v1.0 containers (4,534 top-level / 8,063 inner files). `EBOOT.BIN` decrypts and re-signs byte-identical via `pyeboot`.
    - All disc text (~6,600 unique strings) lives in three uncompressed sources: 144 `.mwm` (`MWMS` UTF-16LE, 5,416 total / 3,315 unique), 1,681 `.lbn` (Lua 5.1 bytecode UTF-8, 15,169 total / 3,139 unique), and `EBOOT.ELF` `.rodata` (~140 live UTF-8 strings, incl. save-file episode titles). Control tags (`[COL]`, `[STR]`, `[NUM]`, `[CODE]`, `[PAGE]`, `[TALK]`/`[TALK_L]`/`[TALK_R]`) are exhaustive; speaker names inside `[TALK ...]` must be translated.
    - Custom bitmap font in `pkdata/font_00.kpd` (`FTLO` + 3 GIMs, `18×18` cells, 28 cols) already has all 94 printable ASCII glyphs and native proportional VWF (`w = 16 - b0 - b1`, ASCII space = `8.0` px; MIPS-verified). No `sceFont` / ASM VWF patch needed.
    - Graphics-text survey complete: 48 unique Japanese GIMs (53 file occurrences, all pass `gim.py roundtrip`); 3 `.pmf` movies have no dialogue/credits/subtitles (no video re-encode needed); title logo kept Japanese per D5 (no official English logo exists; already carries `nendoroid generation` ribbon).
    - Duplicates mapped: `pkdata/dance.kpd` ↔ `dance/`, `pkdata/staffroll.kpd` ↔ `staffroll/`, `DATAPACK.KPD::save/` ↔ `USRDIR/data/save/`, and `INSDIR/DATAPACK.KPD` (`\0PGD` drm_type 1 data-install mirror).
    - `rom/ULJS00441/DlcPack_01..11.EDAT` are plain `DPLK` archives (22 MWM + 545 LBN strings in packs 07–11; all 11 preview `.ana`s art-only).
- **Next (phase 2):** build the debug tool (`tools/debug/scenes.tsv` + warp/save-editor + string viewer) and pass `scene_states.py regen`. See `docs/re/debug-leads.md`: `default.kvs` debug switches were stripped in retail, but Lua 5.1 scripts expose direct warp/scene/flag APIs (`Map_ChangeMap`, `Map_ChangeRoom`, `MissionMenu`, `StaffRoll`, `OnEventFlag`, etc.) and `EncryptSave = False` allows plain `SAVE.DAT` editing. Note: Phase 2 may benefit from an early `DPLK` patcher helper (also used in Phase 3 identity build) to inject a debug `.lbn` warp script into a scratch ISO.
- **Open bugs:** none.
- **Not checked:** keyboard input in the PPSSPP window (`tools/ppsspp/`, default settings). Input through `emu.py` is proven.
- **Waiting on the user:** non-blocking note — `rom/ULJS00441/DlcPack_01..11.EDAT` sit outside the ISO (22 MWM + 545 LBN strings in sub-mission packs 07–11); defaulting to keeping them in scope as optional sidecar patches alongside the main ISO xdelta unless told disc-only.
