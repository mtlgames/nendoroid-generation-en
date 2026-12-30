# Nendoroid Generation (PSP) English translation

Skill: translate-retro-game (Claude Code: plugin, enabled in .claude/settings.json; other agents: `~/.claude/plugins/marketplaces/retro-translation/skills/translate-retro-game/SKILL.md`). `python tools/skill.py` prints its folder; `python tools/skill.py X.py ...` runs one of its scripts. Read SKILL.md before ROM, text or QA work.

## Commands (run from repo root)
- Build:    `python -X utf8 tools/build.py` -> build/nendoroid_generation_en.iso, the English disc, with DLC sidecars in build/ULJS00441. `--identity` checks the unmodified rebuild and available DLC. Keep `check_rom.check()` first.
- Marker:   `python -X utf8 tools/marker.py --check` -> build/marker/marker.iso and work/qa/marker/. Leave Data Install off (NG-1). See docs/re/marker.md.
- Check:    `python -X utf8 tools/check.py`  (tests + lint; the pre-commit hook runs this)
- Text:     `python -X utf8 tools/batches.py lint | fix FILE [--dry] | fit "text" --id ID` (review fixes are id<TAB>English rows; `tools/compose.py` adds tags, wrap and codes)
- Graphics: `python -X utf8 tools/gfx.py draw | check` (work/gfx/out/ is redrawn from the disc by `tools/gfx_*.py` and `gfx/`)
- Reviews:  `python -X utf8 tools/review.py batch bNNN | story NN | verify | open` (`verify` after any fix of a finding); `tools/translated.py` is the whole phase 6 check
- Layout:   `python -X utf8 tools/debug/windows_probe.py ISO SCENE "steps" [--boot]` prints each window string's X, alignment and size; limits live in `tools/fit_hook.py` (docs/re/text.md §4d). `tools/inserted.py` is the phase 7 check.
- Views:    `python -X utf8 tools/debug/measure.py --iso build/nendoroid_generation_en.iso --out work/qa/en [scene[=steps]]`
- Tours:    `python -X utf8 tools/debug/tour.py [JOB ...]` (every menu, popup and card), `tools/debug/talk_tour.py` (every dialogue line) -> work/qa/tour; `--jp` makes the original's sheets. A whole review round: docs/re/debug-leads.md §7
- QA:       `python -X utf8 tools/qa.py` (the whole phase 8 check); `tools/qa.py init` first takes new sheets into its manifest
- Smoke:    `python -X utf8 tools/smoke.py` (built ISO, cold boot to the title menu); `tools/smoke.py rom` does the original
- Emulator: `python -X utf8 tools/skill.py emu.py IMAGE --out work/qa/NAME --route tools/routes/boot.txt --sheet` (never pipe it: the exit code is the result)
- Warp:     `python -X utf8 tools/debug/warp.py regen tools/debug/scenes.tsv --rom ISO --out work/states --jobs 4 --sav-cases "work/saves/sav_*" --verify-viewer` (never ask the user to play to a scene; save editor: `tools/debug/save.py`; string viewer: `tools/debug/viewer.py`)
- Release:  `python -X utf8 tools/release.py --version 1.0` (full gate, xdelta + DLC patches, verify, patchaudit, zip; never publish without the user)
- Clean:    `python -X utf8 tools/skill.py clean.py` (published projects: lists rebuildable/downloadable files; `--yes` deletes)
- Fresh clone: `git config core.hooksPath tools/hooks`

## Paths
- Original ISO: `rom/Nendoroid_Generation_JPN_PSP-Caravan.iso` (ULJS00441, disc version 1.02; gitignored; SHA-1 in `rom.sha1`, checked by `tools/check_rom.py`; paths in `tools/paths.py`). DLC packs: `rom/ULJS00441/` (11 EDAT files and PARAM.PBP, separate from the disc).
- Emulator: PPSSPP v2.0.2 in `tools/ppsspp/` for playing (`tools/skill.py fetch_emu.py ppsspp`, https://github.com/hrydgard/ppsspp/releases/download/v2.0.2/PPSSPP-v2.0.2-Windows-x64.zip; gitignored, default settings). QA runs use the shared PPSSPPHeadless fork qa-4 (`fetch_emu.py ppsspp-headless`).
- Savestates: `work/states/`. Proof shots: `work/qa/shots/`; `docs/screenshots/` holds only the 4 project-page images.
- Text: `script/`. Tables: `tbl/`. Glossary: `glossary.md`. RE notes index: `docs/re/README.md`. Fonts and their licences: `docs/fonts.md`.

## Rulings
- Edit source files (.py .lua .asm .tbl .json) only with the file-edit tool; scripts here read and analyse, never `.replace()` and write back.
- Subagents: dispatch the agent types (translator, reviewer, visual-qa, playtester, graphics) shipped by the plugin as `translate-retro-game:<type>` (Claude Code), `.codex/agents/` (Codex) or `.opencode/agents/` (opencode), never general-purpose: their short tool list cuts each agent's start-up context from ~43k to ~9k tokens.
- Independent reviews run through codex: `tools/skill.py review_agent.py` / `vqa.py` (D8).
- The user's decisions, with the options and reasons: `docs/decisions.md`. Read it before asking the user anything; add each new ruling there the same session.
- Player bug reports: GitHub issues (`gh issue list --label bug`). Copy the attached save into `work/states/`, reproduce in the emulator, fix, commit with `Fixes #N`, and update `docs/status.md`.
- Game buttons: Circle confirms, Cross does not. A fresh memstick opens on a "create system data?" dialog with the cursor on No.
- Emulator selfcheck needs `--mash-key left` on this game (see `docs/skill-gotchas.md`).

## Status
`docs/status.md`: done, next, open bugs. `docs/status.json`: each phase's check and whether it passed (rules inside); flip `passes` only after its check exits 0. Update both at the end of every session.
