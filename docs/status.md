# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 7. Insert, fit, check. Phase 6 (translation and graphics) passed.
- **Done:**
  - Phase 0: hooks, `tools/check.py`, `tools/smoke.py`, `rom.sha1`, PPSSPP, rulings D1–D9. Original boots to title menu with `tools/routes/boot.txt` (~5 s).
  - Phase 1: Full recon documented in `docs/re/` (`disc-and-archives.md`, `text.md`, `font.md`, `graphics.md`, `debug-leads.md`). Key facts: uncompressed `DPLK` v1.0 containers (`DATAPACK.KPD` + 451 nested KPDs), `pyeboot`-roundtrippable `EBOOT.BIN`, 3 uncompressed text sources (`.mwm` UTF-16LE, `.lbn` Lua 5.1 UTF-8, `EBOOT.ELF` `.rodata` UTF-8), custom `FTLO` bitmap font with native ASCII + proportional VWF, 48 unique Japanese GIMs (0 PMF edits needed), 11 plain-`DPLK` DLC EDATs outside the ISO.
  - Phase 2: Full PSP WebSocket debug tool (`tools/debug/`), verified 34/34 green on the original ISO:
    - `tools/debug/save.py` + `tools/debug/save_layout.md` + `tools/debug/ppsspp-plain-save.ini`: captures real unencrypted `SAVE.DAT` (`EncryptSave = False`), edits money/levels/HP/stats/party/bench/maps/missions/items/flags, and recalculates the exact `EBOOT.ELF` `0x1670e8` 64-bit checksum (`tests/test_save.py`). All 3 edited save cases (`work/saves/sav_rich`, `sav_midgame`, `sav_all_unlocked`) load cleanly via `Title -> Continue` and match RAM values.
    - `tools/debug/warp.py` + `tools/debug/scenes.tsv`: PSP equivalent of `scene_states.py` (PPSSPP has no Lua; uses `psp.py` WebSocket + `pool.run_cmd`). All 30 scenes (boot notice/copyright, title, options, data install, DLC list, Ch1 talk & chapter card, field map, intermission, main/char/item/mission/obeya/save/load menus, shop & buy list, battle encounter/cmd/action, dance menu, NDCH select & room, scrolling credits) cold-boot, pass RAM phase verification (`SCENE_OK`), and write `.ppst` + non-blank `.png` proof shots to `work/states/`.
    - `tools/debug/viewer.py`: in-game String Viewer hooking `ConvertUtf8ToUtf16` (`BASE + 0x0d1494`) via safe ring-slot scratch memory (`a0 + 0x4940 + ((slot + 2) & 3) * 0x800`), packing `[PAGE]` batches of literal UTF-8, `.mwm`, `.lbn`, or `.tsv` strings through the game's real dialogue box with `cover.log` + `--sheet` (`tests/test_debug_tools.py`).
  - Phase 3 passed with `python -X utf8 tools/build.py --identity`. All 30 ISO files were reinserted, including the recursively rebuilt USRDIR archive (452 DPLKs, 12,597 entries). The entire 816,513,024-byte ISO matched SHA-1 `bd436139bc9cbf149759f6d7ba99ccebf5802d19` and passed a byte comparison. All 11 optional DLC packs matched separately. All 13 tests passed. PPSSPP cold-booted to the title menu (`work/qa/smoke/final.png`).
  - Phase 4 passed with `python -X utf8 tools/extract.py --check` against the original ISO, all 11 DLC packs and PARAM.PBP. Verified 20,737 disc rows and 568 DLC rows in 132 JSON blocks. See `docs/re/text.md` for the schema, address conventions, non-text exclusions and coverage limits. The check uses pyeboot 0.3.0 and runs in `tools/check.py` when the ISO is present.
  - Phase 5 passed with `python -X utf8 tools/marker.py --check`. Signed diagnostic ISO in `build/marker/marker.iso`, sidecars in `build/marker/ULJS00441`. Verified cold boot, 30 scenes, detail views, fresh save metadata, DLC list, 5 glyph pages, 64 layouts and zero boxes.py problems. Keep native FTLO. See [marker notes](re/marker.md) for measured budgets, exclusions and coverage limits.
  - Phase 6 passed with `python -X utf8 tools/translated.py`: 6,768 unique lines translated with 0 lint problems, no Critical or Important codex finding open (two answered in `docs/review-rulings.tsv`; every other fix confirmed by codex, `review.py verify`), all 17 chapters with a current story-pass verdict, 46 of 48 textures redrawn (2 logos kept, `gfx/keep.tsv`).
    The second phase review's one Important finding is fixed: Isekotts-sama in `l32d3fcab_5809`. `lint` now looks for each
    honorific on its own name (177 in the script, no other was wrong), and chapters 3 and 5a have new story verdicts.
    Four Important findings of the first phase review are fixed: nameplates match the glossary and the battle names, and `lint` compares them; the lost draft note is back; portrait nameplates are checked for width and drawn at 1.1x (`tools/patches.py`); drawn variables count as wide as their widest English name.
- **Phase 7 so far:** `tools/build.py` makes the English disc and DLC sidecars (`tools/english.py`); the 13 long
  executable strings are moved (`tools/relocate.py`); [NG-1](bugs.md) is fixed; all Minor wording findings are applied or
  answered in `docs/polish.md`. The build boots to Options in the emulator; no full tour of it yet.
- **Next (phase 7)**
  - The 10 open layout items in `docs/polish.md`. Tab-label notes: `docs/re/text.md` §4c.
  - **Phase 6's check fails until this is done:** the wording changes made all 17 story-pass verdicts stale. Run
    `batches.py chapters`, `qa_gate.py init`, `review.py story 01 ... 17`, act on the findings, `qa_gate.py verdict`, then
    `tools/translated.py`. Do it after the last text change.
  - Write the phase 7 check: build, then confirm that only the allowed things differ from the original (PARAM.SFO; in the
    executable the string slots, moved pointers and `patches.py` words; in the archive the text, font, credit and graphics
    members), plus `batches.py lint`, `tools/check.py` and no `- [ ]` left in `docs/polish.md`.
- **Not seen in the game yet (phase 8 must reach them):** the face and flag minigames (`???` in the Play menu; Mood 600 doesn't unlock them), whose flag callouts have many moved sprites (`gfx/games.ana.tsv`, g0394 and g0395); GAME OVER; Mission Clear; First Strike and Surprise Attack banners; tutorial cards; arc cards after the first. Look Away! was played: route from `ndch_room` in `tools/debug/measure.py`, `circle:220 200 200 100 down down circle:100 60 circle:100 circle:100`.
- **Open bugs:** none. Use a clean memory stick for scripted runs.
- **Not checked:** keyboard input in the PPSSPP window (`tools/ppsspp/`, default settings). Input through `emu.py` / `psp.py` is proven.
- **Waiting on the user** (nothing blocks; the defaults below are in use):
  - Data Install still installs, but the English game no longer reads the installed copy, so it does not shorten
    loading (A13).
  - Stat codes (ATK, DEF, STR ...) beside numbers on the narrow panels are an exception to "no abbreviations" (A2 in `docs/decisions.md`).
  - Staff-roll names are romanised by the usual reading; most have no published spelling to check against.
  - The title logo and the Nendoroid brand logo stay as they are (A7).
  - `rom/ULJS00441/DlcPack_01..11.EDAT` sit outside the ISO (22 MWM + 545 LBN strings in sub-mission packs 07–11); defaulting to keeping them in scope as optional sidecar patches alongside the main ISO xdelta unless told disc-only.
