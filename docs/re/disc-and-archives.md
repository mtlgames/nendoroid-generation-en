# Disc, Executable, and Archive Formats

Base dump: `rom/Nendoroid_Generation_JPN_PSP-Caravan.iso` (`ULJS00441`, disc version `1.02`, PSP system version `6.60`, SHA-1 in `rom.sha1`).
Separate DLC folder: `rom/ULJS00441/` (`DlcPack_01.EDAT`–`DlcPack_11.EDAT`, `PARAM.PBP`).

## 1. Prior Work
- **verified** (web search, 2026-12-30): No existing English fan translation patch or public `.kpd` repacker exists for *Nendoroid Generation* (ULJS00441). Only brief ResHax forum discussions exist regarding asset extraction from `DATAPACK.KPD`.

## 2. Disc Layout (ISO9660)
- **verified** (`iso9660.py list` + header inspection):
  - `PSP_GAME/PARAM.SFO` (560 B): XMB `TITLE` = `'ねんどろいど じぇねれ～しょん'` (44 B UTF-8 in a 128 B slot). Editable with `sfo.py`.
  - `PSP_GAME/ICON0.PNG` (24,895 B), `PSP_GAME/PIC1.PNG` (176,856 B), `PSP_GAME/SND0.AT3` (473,364 B).
  - `PSP_GAME/SYSDIR/EBOOT.BIN` (3,118,336 B): Encrypted `~PSP` module (`PspModelViewer`, tag `D91613F0`, type 2).
  - `PSP_GAME/SYSDIR/BOOT.BIN` (3,117,992 B): **verified** all `0x00` bytes (exact byte length of the decrypted `EBOOT.ELF`). Never executed; keep untouched.
  - `PSP_GAME/USRDIR/DATAPACK.KPD` (300,843,008 B = `0x11ee8000`): Main game archive (`DPLK` v1.0).
  - `PSP_GAME/INSDIR/DATAPACK.KPD` (305,543,824 B): Data-install copy (`\0PGD`, `key_idx=1`, `drm_type=1`).
  - `PSP_GAME/USRDIR/default.kvs` (1,184 B): Plain Shift-JIS key-value config file read at boot (`0x2e6bc`).
  - `PSP_GAME/USRDIR/module/libfont.prx`, `libpsmfplayer.prx`, `psmf.prx`: PRX modules. Note: `EBOOT.ELF` has **no** `sceFont` import stub (`libfont.prx` is unused; text uses custom `FTLO` bitmap fonts).
  - `PSP_GAME/USRDIR/data/movie/`: `earth.pmf` (2.7 MB), `title.pmf` (46.1 MB), `ending.pmf` (43.8 MB).
  - `PSP_GAME/USRDIR/data/save/*.PNG` (8 files): Save/autosave/replay/screenshot icons and backgrounds.
  - `PSP_GAME/SYSDIR/UPDATE/`: Firmware 6.60 updater (untouched).

## 3. EBOOT.BIN / ELF Structure & Free Space
- **verified** (`pyeboot.decrypt` -> `pyeboot.sign` -> `pyeboot.decrypt` byte-identical roundtrip on `3,117,992`-byte ELF):
  - Decrypted ELF: relocatable PSP PRX (`e_type = 0xffa0`, MIPS32 LE, `e_entry = 0x1a8c64`).
  - Program headers:
    - `[0]` `PT_LOAD` `off=0xa0`, `vaddr=0x0`, `filesz=memsz=0x246990` (`.text`, stubs, `.rodata`, `.data`, `.eh_frame`, `.ctors`, `.dtors`).
      - `.text`: `vaddr=0x0`, `off=0xa0`, `size=0x209348`.
      - `.rodata`: `vaddr=0x20a670`, `off=0x20a710`, `size=0x1ae48`.
      - `.data`: `vaddr=0x2254c0`, `off=0x225560`, `size=0x21449`.
    - `[1]` `PT_LOAD` `off=0x246a50`, `vaddr=0x246990`, `filesz=0x3814`, `memsz=0xad530` (`.cplinit`, `.linkonce.d`, `.bss` `size=0xa9d00`).
    - `[2]` `PT_LOPROC+0xa0` (relocations) `off=0x24a270`, `filesz=0xae350` (`.rel.text`, `.rel.rodata`, `.rel.data`, etc.; 8-byte `Elf32_Rel` entries: `u32 r_offset, u32 r_info` with standard PSP MIPS reloc types `R_MIPS_32=2`, `R_MIPS_26=4`, `R_MIPS_HI16=5`, `R_MIPS_LO16=6`).
  - **Free space / string slots:**
    - All 152 Japanese strings in `.rodata` are UTF-8 (3 bytes/char in JP vs 1 byte/char in ASCII EN). Almost all fit comfortably inside their existing NUL-terminated + zero-padded slots (see `text.md`).
    - If any string or Phase 2 debug hook requires extra space in `EBOOT.ELF`, follow `platform-psp.md`: extend segment `[1]` (giving `.bss` file bytes + new blob), move segment `[2]` back, and extend both the last `.rel` section and the `0x700000a0` program header.

## 4. Compression
- **verified** (full scan of all 4,534 top-level files in `DATAPACK.KPD`, 8,063 inner files across 451 nested `.kpd` archives, and all 11 DLC `.EDAT` packs):
  - **No compression is used anywhere** in `DPLK`, `.mwm`, `.lbn`, `.ana`, `.gim`, `.flo`, or `.bin` tables. Every file is stored raw/uncompressed, 2048-byte sector aligned inside `DPLK`.

## 5. `DPLK` Archive Format (`DATAPACK.KPD`, nested `pkdata/*.kpd`, `DlcPack_*.EDAT`)
- **verified** (parsed all 4,534 top-level files, all 451 nested `.kpd` archives / 8,063 inner files, and all 11 DLC packs with zero errors; verified magic headers of every extracted file):
  - **Archive Header (`0x00..0x40`, padded to `align = 0x800`):**
    - `0x00`: `4s` magic `b"DPLK"`
    - `0x04`: `u32` version `0x00000100`
    - `0x08`: `u64` `total_size` (archive file size, multiple of `0x800`)
    - `0x10`: `u64` `align` (`0x800` = 2048)
    - `0x18`: `u64` `toc_off` (`0x800`)
    - `0x20`: `u64` `toc_size` (multiple of `0x800`)
    - `0x28`: `u64` `data_off` (`toc_off + toc_size`)
    - `0x30`: `u64` `data_size` (`total_size - data_off`)
  - **Directory Node (at `toc_off`, and recursively at `node_off + sub_off + child_off`):**
    - `0x00`: `u32` `kind` (`0` = has child dir nodes or empty, `1` = leaf file node; note: entry-level `is_file` is authoritative)
    - `0x04`: `u32` `entries_off` (`0x800`, relative to this node)
    - `0x08`: `u64` `entries_size` (multiple of `0x800`)
    - `0x10`: `u64` `sub_off` (`entries_off + entries_size`, relative to this node)
    - `0x18`: `u64` `sub_size` (total size of child directory nodes; `0` for leaf dirs)
    - `0x20`: `u64` `rel_data_off` (**absolute relative to `data_off`**, NOT cumulative with parent nodes — verified on `dlc/ana/dlc.ana` and `staffroll/*`)
    - `0x28`: `u64` `rel_data_size` (total aligned bytes of files in this subtree)
    - `0x30`: `u16` `count` (number of 80-byte entries)
    - `0x32`: `u16` `align_val` (`0x0800`)
    - `0x34`: `u16` `nbuckets` (`997` = `0x03e5`)
    - `0x36..0x800`: `u16[997]` hash table bucket heads (`0xffff` = empty chain; `0x36 + 997*2 = 0x800` exact)
  - **Entry Record (`0x50` = 80 bytes each, starting at `node_off + entries_off`):**
    - `0x00`: `u64` `is_file` (`0` = subdirectory node, `1` = file)
    - `0x08`: `u64` `offset` (if subdir: offset from `node_off + sub_off`; if file: offset from `data_off + rel_data_off`, 2048-byte aligned)
    - `0x10`: `u64` `size` (if subdir: child node size; if file: exact file byte length)
    - `0x18`: `u16` `next_in_chain` (`0xffff` = end of hash bucket chain)
    - `0x1a`: `char[54]` NUL-terminated ASCII/SJIS entry name (note: leaf entries can include `/` in their name, e.g. `ana/bt_chain.ana` inside `battle`)
  - **Hash function & repacking note:**
    - **guess / Phase 3 note**: Because the translation never adds, removes, or renames files in any `DPLK` archive, every directory node's entry order, hash bucket table (`0x36..0x800`), and `next_in_chain` links remain **100% unchanged** during repacking. Only `offset`, `size`, `rel_data_off`, `rel_data_size`, `data_size`, and `total_size` change!
    - **Critical patch-size / PGD layout rule:** When modifying `DATAPACK.KPD`, keep every unmodified file at its **original offset** (updating in place when `new_size <= aligned_slot`, or appending grown files past `total_size` and updating their single `offset`/`size` entry — or per-directory if needed; verify whether the engine requires `f_off` within `rel_data_size` in Phase 3). This keeps xdelta patches tiny and prevents `INSDIR/DATAPACK.KPD` PGD keystream shifts across untouched data.

## 6. `@ANA` 2D Animation/UI Container Format
- **verified** (inspected `install/mis.ana` and extracted all 480 embedded GIMs across all `.ana` files with `gim.py roundtrip` 100% passing on non-1x1 images):
  - `0x00`: `4s` magic `b"@ANA"`
  - `0x04`: `u32` `tex_table_off` (`0x20`)
  - `0x08`: `u32` `anim_data_off` (end of GIM region / start of animation/layout stream)
  - `0x0c`: `u32` version (`0x00000100`)
  - `0x20`: `u32` `num_gims`
  - `0x30`: `num_gims` × 16-byte descriptors (`u32 gim_off`, `u32 gim_size`, `char[8]` name), followed by standard `MIG.00.1PSP` GIM files at exact offsets.
  - Because `gim.py` replaces pixels/palettes at the **exact same byte size**, `.ana` offsets and animation data never shift when redrawing textures.

## 7. `INSDIR/DATAPACK.KPD` (Data Install / PGD)
- **verified** (header + EBOOT strings): `PSP_GAME/INSDIR/DATAPACK.KPD` starts with `\0PGD`, `key_idx=1`, `drm_type=1`, size `305,543,824` B.
- **guess** (strong exact arithmetic match, to verify with PGD decryptor in Phase 3): `0x90 + (300,843,008 / 1024) * (1024 + 16) = 305,543,824` bytes exact — it is the PGD-encrypted Data Install copy of `USRDIR/DATAPACK.KPD` (1024-byte blocks + 16-byte MAC per block).
- The game boots and runs from `disc0:/PSP_GAME/USRDIR/DATAPACK.KPD` directly unless the user runs Data Install from the Options menu (which copies `INSDIR/DATAPACK.KPD` to `ms0:/PSP/SAVEDATA/...`). In Phase 3/7, verify PGD decrypt/re-encrypt at `drm_type=1` (no game key needed, vkey recovered from MAC at `0x70`) and keep unchanged blocks at identical offsets so `patchaudit.py` passes cleanly.

## 8. DLC Packs (`rom/ULJS00441/`)
- **verified** (parsed all 11 `.EDAT` files + `PARAM.PBP`):
  - Loaded at runtime from `ms0:/PSP/GAME/ULJS00441/DlcPack_%02d.EDAT` (`0x20ca7c`, `0x20e904`).
  - All 11 `DlcPack_01.EDAT`–`DlcPack_11.EDAT` in `rom/ULJS00441/` are **plain unencrypted `DPLK` v1.0** archives (already decrypted).
  - Packs `01`–`06` (costumes): `.gmo` models, 1 art-only `dlc_image_XX.ana`, and `pkdata/first_read_XX.kpd` (2 `.mwm` strings each).
  - Packs `07`–`11` (sub-missions): 1 art-only `dlc_image_XX.ana`, `pkdata/first_read_XX.kpd` (2 `.mwm` strings each), and `pkdata/script/sub_mission/submission81..85.kpd` (95–137 Japanese `.lbn` strings each; 545 total).
  - `PARAM.PBP`: contains `PARAM.SFO` (`TITLE = 'ねんどろいど じぇねれ～しょん　追加コンテンツ'`), `ICON0.PNG`, and `PIC1.PNG`.
  - Because DLC lives outside the ISO, patching DLC requires separate per-file patches (or an optional DLC patch bundle alongside the main ISO xdelta).

## 9. Duplicate Files (MUST patch all copies!)
- **verified** (byte-for-byte comparison):
  - `pkdata/dance.kpd` ↔ `dance/` (21 files, 100% identical — includes 3 `.mwm` files and 2D `.ana` files).
  - `pkdata/staffroll.kpd` ↔ `staffroll/` (10 files, 100% identical — includes 8 `.mwm` credit files and `en_logo.ana`).
  - `DATAPACK.KPD :: save/*.png` ↔ `PSP_GAME/USRDIR/data/save/*.PNG` (8 files, 100% identical).
  - Duplicate GIM textures across separate `.ana`/`.gim` files (see `graphics.md`: `encount_00`/`03`, `result`/`tu_battle`, `tu_battle.ana`/`tu_battle00.gim`, `menu.ana`/`shop.ana`, `staffroll.kpd`/`staffroll/`).
  - `USRDIR/DATAPACK.KPD` ↔ `INSDIR/DATAPACK.KPD` (data-install mirror).
