# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 9. v1.0 published 2026-12-31: https://github.com/mtlgames/nendoroid-generation-en/releases/tag/v1.0 (repo public).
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
  - Phase 7 passed with `python -X utf8 tools/inserted.py`: the build differs from the original only in PARAM.SFO's title,
    the executable's strings, moved pointers, `tools/patches.py` words and the layout hook, and the text, font, credit and
    graphics members of the archives and DLC packs; lint and tests pass; `docs/polish.md` is ticked. The layout items are
    solved by `tools/fit_hook.py` and `tools/patches.py` (`docs/re/text.md` §4d). All 30 scenes render on the build.
    Phase 6's check passes again (17 story verdicts on the final text).
    The phase 7 review's four Important findings are fixed: the build redraws every texture from tracked sources; the
    check compares the disc with the build's planned writes (`tools/romdiff.py`) and follows every executable pointer;
    save details are linted with their values (four lines, checked on an English save); the lint no longer widens a
    box to the Japanese length (measured exceptions in `compose.ROOMIER`, `docs/re/text.md` §4e). Its Minor 5 (a
    Japanese-text readback of the built disc, run from the pre-commit hook) is not done.
    The second phase 7 review's three Important findings are fixed: all 16 printf strings are linted with their values
    (the replay warning's line break moved); the two width exceptions nobody has seen are flagged unverified
    (`compose.UNVERIFIED`); the build and check run without the plugin (`tools/gim.py` vendored, skill looked up only
    by QA tools, Pillow in the README). Its Minor 4 is the readback above, still not done.
  - Phase 8 passed with `python -X utf8 tools/qa.py`: the disc boots, 21,043 of 21,072 texts were drawn in the game (the
    other 29 are waived with a reason, `docs/text_unshown.tsv`), centred text is centred, and all 1,120 contact sheets have a codex
    verdict. The tours are `tools/debug/tour.py` (95 jobs: every menu, popup, card and minigame, stress saves) and
    `tools/debug/talk_tour.py` (3,347 lines, no fault). Every redrawn texture was seen in the game; where is in
    `docs/re/graphics.md`. `docs/re/debug-leads.md` §7 has the steps of a round.
    Fixed on the way: place names, the song list and long equipment effects (`tools/fit_hook.py`), the battle's item
    counts, the paused minigame's question ("Quit?"), "joined the party" on a tutorial card, cavern floors ("B10").
    NG-1 is closed: a stick with the Japanese Data Install runs with the English disc (`tools/debug/old_install.py`).
    The current build has a recorded waiver: after the last tour only one card's texture changed (compared byte by byte).
  - Phase 9 passed with `python -X utf8 tools/release.py --version 1.0`:
    - Agent playtests ran across Chapters 1–6, Chapter 6 Finale, and Side Modes (NDCH room & Look Away! minigame, Intermission wheel), 320+ gameplay steps total (`docs/playtester-brief.md`, `work/playtest/pt_*`). Found and fixed one layout collision (`To Next LV` colliding with 6/7-digit EXP at LV 60 in `mff3a8f60_c0` -> `Next LV`), verified at LV 60 (`work/playtest/fix_verify/char_lv60_en.png`), re-toured all 6 affected jobs (`scenes__char_menu`, `stress__full`, `stress__low`, `gear_names`, `unions`, `uniques`) and passed 2-pass codex visual QA on all 12 changed sheets (`0 issues`), with all 3 exported entries in `docs/bugs.md` ticked.
    - 4 native 480×272 page screenshots committed in `docs/screenshots/` (`01-title.png`..`04-menu.png`).
    - `README.md`, `docs/release-readme.md`, `tools/jp_check.py`, and `tools/release.py` completed with full base ROM hashes, translation status table, known issues, and AI-assistance disclosure.
    - Full release gate green on final build `build/nendoroid_generation_en.iso` (816,513,024 bytes, CRC32 `D1268E0E`, SHA-1 `18678f14312ed613f8a34e655075c2f907160253`): build, 47 pytest tests, smoke (3.5s), `jp_left` (0 unexpected Japanese runs across ISO + DLC), `qa_gate` (1,120 visual-QA sheets + 17 story-pass chapters), `page_shots` (4/4), `textcover` (21,043/21,072 + 29 waived), `boxes` (0 problems), `polish`/`bugs` (0 unticked), `readme` (0 placeholders), `debug_off` (signed `~PSP` EBOOT, allowed patches only).
    - Release archive `release/Nendoroid_Generation_EN_v1.0.zip` packaged with `Nendoroid_Generation_EN_v1.0.xdelta` (3.8 MB), 12 optional DLC sidecar `.xdelta` patches (`DlcPack_01..11.EDAT`, `PARAM.PBP`), and filled `README.md`; every patch re-applied cleanly to the clean originals and passed `patchaudit.py` (`ok: no original data found in the patch`).
- **Next:** Player bug reports (GitHub issues). After the release cleanup, rebuild with `tools/build.py` and fetch the emulators again before any test.
- **Not seen in the game:** "Which mode?", the title of a locked minigame menu (its width is an estimate from its
  neighbours, `compose.UNVERIFIED`); the XMB title of the download content (PPSSPP has no XMB); the stat label "Charm",
  which no enemy has. `measure.py ndch_room` only fits the marker build; the tour covers that room.
- **Open bugs:** none. Use a clean memory stick for scripted runs.
- **Not checked:** keyboard input in the PPSSPP window (`tools/ppsspp/`, default settings). Input through `emu.py` / `psp.py` is proven.
- **Waiting on the user** (nothing blocks; the defaults below are in use):
  - Data Install still installs, but the English game no longer reads the installed copy, so it does not shorten
    loading (A13).
  - Stat codes (ATK, DEF, STR ...) beside numbers on the narrow panels are an exception to "no abbreviations" (A2 in `docs/decisions.md`).
  - Staff-roll names are romanised by the usual reading; most have no published spelling to check against.
  - The title logo and the Nendoroid brand logo stay as they are (A7).
  - `rom/ULJS00441/DlcPack_01..11.EDAT` sit outside the ISO (22 MWM + 545 LBN strings in sub-mission packs 07–11); defaulting to keeping them in scope as optional sidecar patches alongside the main ISO xdelta unless told disc-only.
