# Skill gotchas

One line each: the reference file it belongs in, then the fact.

- `references/platform-psp.md` — test Options immediately after Data Install. A game can finish installation successfully and then crash using the old installed data with new disc offsets.
- `references/pipeline.md` (marker) — NDCH consumes square-bracket IDs as commands. Parentheses render, and the bubble needs the trailing [PAGE]. Its first appearance varies with the character's walk.

- `references/pipeline.md` (Extract) — a Lua Unicode filter misses `[TALK ???]!` and a kana/kanji filter also misses `[TALK ???]……`. Include ASCII markup when classifying dialogue constants.
- `references/platform-psp.md` (MWMS) — use the index record address for line IDs. A zero-length entry can share offset zero with a live entry. The second word of a DLC record is the pack number.

- `references/platform-psp.md` (DPLK archives) — read alignment and TOC offset separately in each archive. The disc and DLC packs use 2048/2048, their nested KPDs use 16/64, and directory headers are always 2048 bytes.
- `references/setup.md` (selfcheck): a game that opens on a Yes/No dialog fails `emu.py --selfcheck`: Start does nothing there, and Circle on "No" reopens the same dialog, so the frames match. `--mash-key left` moves the cursor and passes.
- `references/platform-psp.md` (`scripts/gim.py`): docstring line 2 lists `to_rgba(img,data)` but the actual signature is `to_rgba(d, img)` (bytes first, `Img` second); also `1x1` swizzled `idx4` dummy placeholder GIMs raise `IndexError` in `to_rgba` / `roundtrip` because `unswizzle` expects a full 8-row padded block.
- `references/platform-psp.md` (`EncryptSave = False`): put `EncryptSave = False` inside the existing `[SystemParam]` section of a copied `ppsspp-hw.ini`; appending a second `[SystemParam]` header leaves `SAVE.DAT` encrypted (16 bytes longer).
- `references/emulator-qa.md` (PPSSPP WebSocket debugger): `cpu.stepInto` does not reply with a ticket (times out `WS.call`); resume past a breakpoint by calling `cpu.runUntilTime` directly. `cpu.getAllRegs` stores GPRs under `categories[0]["uintValues"]`. Also `psp.Run` starts stopped at ELF entry (frame 0) before C++ singletons are allocated, so read global pointers after boot init.
- `references/translation.md` (batches): a message that was variable plus text must not become only a variable. This game froze on it, and no lint in the skill's `batches.py` looks for it.
- `references/pipeline.md` (Width gate): one string can be drawn by two windows with different rules. Here the help bar joins the lines on one row while battle windows keep them apart, so check a string against every window that shows it.
- `references/graphics.md` (Edit and re-import): PSP `@ANA` sprite records store the position twice (+0x20 and +0x38), and copies of one texture in different `.ana` files don't all have the same sprites.
- `scripts/hooks/guard_bash.py`: blocks a quoted heredoc that writes a .tsv or .py when the text has a literal backslash-n; use `printf '%s\n'` or the Write tool.
- `references/translation.md` (Review): `review_agent.py ... | cut` hides the exit code just like `emu.py | tail`. A rejected `batches.py fix FILE | cut` looked applied until the open-findings list was read.
- `references/translation.md` (Story pass): `qa_gate.py verdict --polish` adds the same Minor again on a re-review; drop repeated ids from `docs/polish.md`.
- This repo's `tools/letter.py`: `label()` makes its outline with `ImageChops.offset`, which wraps from one picture edge to the other. Leave a margin around the word.
- `scripts/pool.py` / this repo's `warp.py`: when other sessions fill the machine's emulator slots, scenes fail with "debugger port never opened" or "waiting for a free emulator slot" and the old .png stays in the output folder. Read the log and the file times before trusting a sheet; rerun the failures with `--scene NAME --jobs 1`.
- `references/translation.md` (Review): a finding is not closed because its line changed. Nine of 70 changed lines were still wrong when the reviewer saw them again, one because the text it asked about had been deleted. This repo's `review.py verify` asks the reviewer about each new line, and `open` counts only its ok on the current English.
- `references/pipeline.md` (Width gate): take the width of a drawn variable from the English table that fills it, not from a guess, and check that every group in `boxes.tsv` is used by the lint. The nameplate box was measured and never applied. An "as wide as the Japanese" allowance is circular when the line has a variable in it.
- `scripts/hooks/guard_bash.py` and `references/emulator-qa.md` (PSP): a memory stick left over from an earlier `psp.Run` changes the title menu (the cursor starts on Load), so a scripted route goes elsewhere. Give each run a new one.
- `assets/batches.py` (`honorific`): it accepts any "-sama" in the line, so a second name with the same suffix hides a lost one. Look for the suffix on the matching English name after stripping tags (`honorific_problems` in this repo).
- `references/platform-psp.md` (engine patching): PPSSPPHeadless breakpoints do stop when stepping with `cpu.runUntilTime`; wrapping `psp.Run.wait_stop` logs every hit while the warp routes run. New code too far for a relative branch can be reached by retargeting an existing `jal` that already has a relocation entry.
- `references/pipeline.md` (layout): a text width function may not measure the way the renderer draws (here 16 px a glyph in one text mode). Check measure and draw agree before moving coordinates.
- `references/translation.md` (story pass): `qa_gate.py verdict` takes the output file name as the chapter id; the chapter files are already named `NN_name.txt`, so do not append to the report stem.
- `references/pipeline.md` (Checks): `romdiff.py` walks a rewritten archive byte by byte; this repo's `tools/romdiff.py` counts a sector that lies wholly inside one write at once.
- `references/platform-psp.md` (saves): PPSSPP's load panel shows four lines of SAVEDATA_DETAIL and then "...". Lint printf-built details with their values filled in.
- `SKILL.md` (copy into `tools/`): the list of helpers the build imports leaves out `gim.py` on PSP; a skill script imported by the build also breaks a plugin-less clone. Look the skill up only when a QA tool runs, and test a fresh clone with `TRANSLATE_SKILL` pointing nowhere.
- `references/platform-psp.md` (PPSSPP debugger): numbers in breakpoint expressions and log formats are hexadecimal (`[a1+0x10]`). A log breakpoint that doesn't stop (`enabled=false, log=true, logFormat=...`, emulator started with `--log --loglevel=1`) records every drawn string; the emulator buffers its log, so make it log filler before closing it (`stage.flush`).
- `references/platform-psp.md` (text log): a line with colour codes reaches the draw routine piece by piece. Join neighbouring pieces before matching them to the script.
- `references/emulator-qa.md` (Stress saves): the stress save found four overflows that no list tour had, because it puts the widest name and the largest count in the same row.
- `references/platform-psp.md` (layout hook): a hook keyed by position also catches other screens' strings at the same position. Look for other users of the key (`windows_probe.py --boot`), or move one of them by a pixel in code.
- `scripts/sheet.py` / `vqa.py`: a sheet over about 1,000 px wide is unreadable once paired with the original's.
- Git Bash: an empty `python -` opens a prompt that never ends in a background task. Always give it a heredoc with content.
- `references/emulator-qa.md` (states): a states run that starts while the ISO is still being written gives worthless states. Wait for the exit code of the build you started, not for a line in a log an older build may have left.
- `references/emulator-qa.md` (scripted checks): "it didn't crash" passed for a run that never left the title menu. End each scripted check on something only the right screen has (the game's own phase, a drawn text).
- `references/emulator-qa.md` (text a game picks at random): play the game instead of hunting its random numbers. Save a state at each prompt, try every answer, keep the one that goes on.
- `scripts/pool.py` (shared machine): old states stay in the folder when their job fails. After a partly failed run compare the files' times with the build's.
- `scripts/textcover.py` / `references/emulator-qa.md` (Text coverage): a text hook at layout time also logs hidden menus that a screen prepares in advance. A string can count as shown while its real window, where it overflowed, was never opened.
- `scripts/qa_gate.py` (scope): a job that starts from a savestate doesn't log texts the state already holds, so scope misses it after a change to that text.
- `scripts/psp.py` (skill fix): added left analog stick keys (`aup`, `adown`, `aleft`, `aright`) via `input.analog.send` so `play.py` playtesters can walk in PSP games where 3D movement ignores the D-pad.
