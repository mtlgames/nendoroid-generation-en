# Reverse-engineering notes

One file per subsystem (text engine, pointers, compression, font, graphics). Mark every finding with how far it is
proven, so a later session doesn't build on a guess:

- **verified** - and how: a decoded known string, a corrupt-and-boot test, a breakpoint hit on the drawing path, a
  passing roundtrip test. Name the test or savestate.
- **guess** - and why it seems likely (byte pattern, another game, an earlier patch's notes). Promote it to verified
  before code depends on it.

Addresses are for the dump in `rom.sha1` unless a note says otherwise.

| File | Covers | State |
|---|---|---|
| [disc-and-archives.md](disc-and-archives.md) | Prior work, ISO layout, EBOOT/ELF & relocs, `DPLK` (`.kpd`), `@ANA`, `INSDIR` PGD, DLC packs, duplicates | ISO and DPLK identity verified. Hash chains preserved. PGD contents unverified. |
| [text.md](text.md) | All 3 text formats (`MWMS` UTF-16LE, Lua 5.1 `.lbn` UTF-8, EBOOT `.rodata` UTF-8), pointers, control codes, counts | verified |
| [font.md](font.md) | `FTLO` layout + 3 GIM font sheets, MIPS-verified proportional VWF advance widths, space widths, free slots | verified |
| [marker.md](marker.md) | Signed marker image, insertion, window budgets, glyph tests and coverage | tested in PPSSPP with Data Install off. See NG-1 |
| [graphics.md](graphics.md) | Exhaustive graphics-text survey (48 unique Japanese GIMs / 53 occurrences, ISO/DLC PNGs, 3 PMF movies) | verified |
| [debug-leads.md](debug-leads.md) | Phase 2 debug-tool leads: `default.kvs`, C++ scene/phase classes, Lua warp/event APIs, mission tables | verified |
