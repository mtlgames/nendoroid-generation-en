# Font System & Proportional VWF Analysis

The game does **not** use `sceFont` / `libfont.prx`. All runtime text (`.mwm`, `.lbn`, and in-game UI) is rendered by `cFontString` / `cFontTextureManager` using a custom bitmap font inside `pkdata/font_00.kpd`.

## 1. Asset Files (`pkdata/font_00.kpd`)
- **verified** (unpacked `pkdata/font_00.kpd`, decoded all 3 GIMs with `gim.py`, visually inspected `font0.png` and `font2.png`):
  - `fontlayout_00.flo` (20,448 B): `FTLO` v1.0 character layout & kerning table.
  - `fonttexture0_00.gim` (131,360 B): `512 × 512`, `idx4`, swizzled, paletted (holds glyphs `0..783`).
  - `fonttexture1_00.gim` (131,360 B): `512 × 512`, `idx4`, swizzled, paletted (holds glyphs `784..1567`).
  - `fonttexture2_00.gim` (33,056 B): `512 × 128`, `idx4`, swizzled, paletted (holds glyphs `1568..1701`, plus **62 empty slots** on rows 5–7!).
  - All 3 font GIMs pass `gim.py roundtrip` with zero errors.

## 2. `FTLO` Binary Format (`fontlayout_00.flo`)
- **verified** (parsed all 1,702 entries; verified loader in `EBOOT.ELF` at `0x1fcae0` and RTTI `CFixedLengthTableBase<1, sCharLayout, 8192, 1330402374U, 65536U>` at `0x214d74`):
  - **Header (`0x00..0x18`):**
    - `0x00`: `4s` magic `b"FTLO"` (checked at `0x1fcb08`: `0x4f4c5446`)
    - `0x04`: `u32` version `0x00010000`
    - `0x08`: `u32` `table_off` (`0x18`)
    - `0x0c`: `u32` `count` (`1702` = `0x06a6`; engine capacity = `8192`)
    - `0x10`: `u32` `stride` (`12` = `0x0c`)
    - `0x14`: `u32` `num_textures` (`3`)
  - **Entry (`sCharLayout`, 12 bytes, sorted ascending by `utf16_code` for binary search):**
    - `0x00`: `u32` `glyph_index` (`0..1701`)
    - `0x04`: `u32` unused/padding (`0xeeeeeeee`)
    - `0x08`: `u16` `utf16_code`
    - `0x0a`: `u8` `left_trim` (`b0`, currently `0` for all 1,702 glyphs)
    - `0x0b`: `u8` `right_trim` (`b1`, range `0..10`)

## 3. Rendering, Native VWF Widths, and Spaces (MIPS-Verified)
- **verified** (disassembled `EBOOT.ELF` at `0xd6730`, `0xd62fc..0xd65f8`, `0xd5560..0xd5768`):
  - **Glyph lookup (`0xd6730`):**
    - `U+000A` (`\n`) → returns `-2` (line break).
    - `U+3000` (`　` fullwidth space) → returns `-3`.
    - `U+0020` (` ` ASCII space) → returns `-4`.
    - All other UTF-16 code units → binary search in `FTLO` table (requires entries sorted ascending by `utf16_code`), returning `glyph_index` (`0..1701`) or `-1` if missing.
  - **Texture atlas grid (`0xd651c..0xd6574`):**
    - `28` columns per texture (`0x1c`), `18 × 18` px per cell (`28 × 28 = 784` glyphs per `512×512` sheet, `28 × 7 = 196` per `512×128` sheet).
    - `u = (local_idx % 28) * 18 + left_trim`
    - `v = (local_idx / 28) * 18`
    - `h = 18.0f` (`0x41900000`)
  - **Proportional advance width (`0xd6578..0xd65f4`):**
    - Proportional mode (default, `$s4 == 0`): `w = float(16 - left_trim - right_trim)`.
    - Monospace mode (`$s4 == 1`): `w = 16.0f` (`0x41800000`).
    - Width measurement loop (`0xd5560..0xd5768`) adds `scale * (w + letter_spacing)` per glyph.
  - **Space advance width (`0xd55bc..0xd5680`):**
    - `U+3000` (`-3`): `scale * (16.0 + letter_spacing)`.
    - `U+0020` (`-4`): **`scale * (8.0 + letter_spacing)`** in proportional mode (`0x41000000` = `8.0f`), or `0.5 * scale * (16.0 + letter_spacing)` in mode `$s5`.

## 4. ASCII Coverage & Engine Spike Implications
- **verified** (`font0.png` + `FTLO` dump):
  - **All 94 printable ASCII glyphs (`!` through `~`, `U+0021..U+007E`) are ALREADY present** in `fonttexture0_00.gim` (indices `0..93`) in a clean, rounded white font with 1 px black outline, plus `© × Ω α ― “ ” … ※ ℗ ™ → ■ ◆ ○ ★ ☆ ♠ ♥ ♣ ♪`.
  - Existing ASCII widths (`16 - b1` px):
    - `7 px`: `I i l ' , . |` (`6 px`: `: ;`)
    - `8 px`: `! f t j 1` (`8 px`: ` `)
    - `9 px`: `" ( ) r [ ] { } J`
    - `10 px`: `- / \`
    - `11 px`: `c k s v x z >`
    - `12 px`: `a b d e g h n o p q u y * 2 7 F L T Y ^ _ ?`
    - `13 px`: `# $ + 0 3 4 5 6 8 9 = ~ B C E K P R S X Z`
    - `14 px`: `& A D G H N O Q U V`
    - `15 px`: `w`
    - `16 px`: `% @ M W m`
  - **Zero ASM font patch is required for Phase 5!** If English text needs tighter horizontal packing (e.g. `10–11 px` lowercase instead of `12 px`), we can redraw the ASCII glyphs in `fonttexture0_00.gim` and increase `right_trim` (`b1`) in `fontlayout_00.flo` with zero code edits. Any extra punctuation/diacritics (e.g. `é`, `—`) can be added into the 62 empty slots in `fonttexture2_00.gim` and inserted in sorted order into `fontlayout_00.flo`.
  - **Note on EBOOT system dialogs (`0x20d238..`):** System Save/Load/Install prompts are passed to PSP `sceUtility` or the game's own UTF-8 renderer — verify both in Phase 5 marker build.
