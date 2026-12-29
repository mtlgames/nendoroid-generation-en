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
