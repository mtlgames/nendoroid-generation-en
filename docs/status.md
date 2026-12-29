# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 1. Research and recon is next. Phase 0 (setup) passed. No build exists yet.
- **Done:**
  - Phase 0: hooks, `tools/check.py`, `tools/smoke.py`, `rom.sha1`, PPSSPP, rulings D1-D9. The original boots to its title menu with `tools/routes/boot.txt` (about 5 s).
- **Next (phase 1):** research and recon. The disc is already unpacked in `work/iso/` (gitignored; again with `tools/skill.py iso9660.py x ISO work/iso`). Seen so far while setting up, not analysed:
  - Text and graphics are probably in `PSP_GAME/USRDIR/DATAPACK.KPD` (300 MB, magic `DPLK`). `PSP_GAME/INSDIR/DATAPACK.KPD` (305 MB) starts with `\0PGD`: probably the encrypted data-install copy, so an edit may have to reach both.
  - `EBOOT.BIN` is encrypted (`~PSP`, module name `PspModelViewer`); `BOOT.BIN` starts with zeros, so it is probably blank.
  - `USRDIR/default.kvs` is a plain Shift-JIS config with debug switches (`SetDebugInfoVisible` and others): a lead for the debug tool.
  - Movies: `USRDIR/data/movie/` `earth.pmf`, `title.pmf`, `ending.pmf`.
  - Save icons with possible text: `USRDIR/data/save/*.PNG`; also `ICON0.PNG`, `PIC1.PNG` in `PSP_GAME/` and `INSDIR/`.
  - The first dialog ("system data not found") is drawn by the PSP's own save utility, not checked further.
  - The title logo already carries "nendoroid generation" in small English letters under the Japanese: decide the redraw in phase 1 (D5).
  - The 11 DLC packs in `rom/ULJS00441/` are outside the disc image. Check whether they hold text and how a patch could reach them.
- **Open bugs:** none.
- **Not checked:** keyboard input in the PPSSPP window (`tools/ppsspp/`, default settings). Input through `emu.py` is proven.
- **Waiting on the user:** nothing.
