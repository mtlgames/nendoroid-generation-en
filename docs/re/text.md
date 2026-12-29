# Text Formats, Encoding, Pointers, and Control Codes

All in-game text comes from **three** clean, uncompressed sources. No Japanese text was found in any `.bin`, `.dat`, `.bed`, `.bes`, `.col`, or `.efa` file (**verified** by full UTF-16LE, UTF-8, and Shift-JIS scan across the entire `DATAPACK.KPD` and all 451 nested `.kpd` archives).

## 1. Summary Inventory

| Source | Format | Encoding | Files (Disc) | Total Strings | Unique Strings | DLC Extras (`01`–`11`) |
|---|---|---|---:|---:|---:|---|
| `.mwm` (`MWMS`) | Indexed binary table | UTF-16LE | 144 | 5,416 | 3,315 | 22 strings (11 files) |
| `.lbn` (Lua 5.1) | Compiled Lua chunk | UTF-8 | 1,681 | 15,169 | 3,139 | 545 strings (packs 07–11) |
| `EBOOT.ELF` `.rodata` | NUL-terminated C strings | UTF-8 | 1 | 152 (incl. ~12 padding frags) | ~140 live | — |
| `PARAM.SFO` | PSP SFO | UTF-8 | 1 | 1 (`TITLE`) | 1 | 1 (`PARAM.PBP` SFO) |

Grand total on disc: **~6,600 unique strings**.

## 2. Format A: `.mwm` (`MWMS` Message Tables)
- **verified** (parsed all 144 disc + 11 DLC `.mwm` files; verified loader in `EBOOT.ELF` at `0x1fc880`):
  - **Header (`0x00..0x14`):**
    - `0x00`: `4s` magic `b"MWMS"` (checked at `0x1fc8b0`: `0x534d574d`)
    - `0x04`: `u32` version `0x00010000` (checked at `0x1fc8d0`)
    - `0x08`: `u32` `table_off` (`0x14`)
    - `0x0c`: `u32` `count` (number of entries; engine asserts `count < capacity` at `0x1fc8f4`, so never change entry count)
    - `0x10`: `u32` `stride` (`0x10` = 16 bytes)
  - **Pointer/Index Table (`table_off`, `count × 16` bytes):**
    - `0x00`: `u32` `id` (may be sparse, e.g. `msg_dlc_00.mwm` has IDs `0..10, 33`)
    - `0x04`: `u32` `flags` (always `0` across all 5,416 entries)
    - `0x08`: `u32` `byte_len` (exact UTF-16LE byte length, no NUL terminator)
    - `0x0c`: `u32` `offset` (byte offset from `pool_off = table_off + count * stride`)
  - **Text Pool (`pool_off`..EOF):** Packed UTF-16LE strings, no padding or NULs required. Strings can grow arbitrarily as long as `byte_len` and `offset` are updated (and the containing `.kpd` file size is updated).
  - **Locations:**
    - `pkdata/first_read_00.kpd` (35 files, 3,072 entries): character/enemy/NPC names, items, equipment & descriptions, skills, missions, map stages, DLC system text.
    - `pkdata/ndch.kpd` (678 entries): Nendoroid Communication mode UI, presents, dialogue.
    - `msg/` (54 files, 540 entries): battle character quotes (`msg_battlechara_*`), battle menus/results/system, chapter titles, map area names, face names, intermission menu.
    - `staffroll/msg/` & `pkdata/staffroll.kpd` (8 files × 2 copies, 364 entries each): full scrolling English-translatable credits (D3).
    - `pkdata/menu.kpd` (162 entries): main menu, mission menu, talents.
    - `dance/msg/` & `pkdata/dance.kpd` (3 files × 2 copies, 77 entries each): dance mode UI, BGM titles, stage names.
    - `pkdata/shop.kpd` (46 entries), `pkdata/option.kpd` (25 entries), `pkdata/system_file.kpd` (11 entries).

## 3. Format B: `.lbn` (Compiled Lua 5.1 Script Bytecode)
- **verified** (parsed all 1,681 disc `.lbn` files + DLC `.lbn` files with 0 parse errors; `im/script/im.luc` provides plain-text Lua reference source):
  - **Chunk Header (`12` bytes):** `1b 4c 75 61 51 00 01 04 04 04 08 00` (Lua 5.1, little-endian, 4-byte `int`, 4-byte `size_t`, 4-byte instruction, 8-byte IEEE `double` `lua_Number`, non-integral).
  - **String Storage:** Every dialogue line, choice, speaker tag, and event message is stored as a standard Lua `LUA_TSTRING` (`type = 4`) constant inside each function prototype's constant pool (`u32 len_incl_nul`, `bytes[len-1]`, `0x00`).
  - **Encoding:** **UTF-8** (15,169 of 15,169 dialogue/event strings; converted to UTF-16LE at runtime by `0xd58d8`/`0xd5a64` into a 2048-byte / 1024-UTF-16-char buffer at `0x4940($s5)` — verified at `0xd2448`).
  - **Patching strategy:** Edit `LUA_TSTRING` constants directly in the binary `.lbn` chunk (update `u32 len_incl_nul` + UTF-8 bytes + `0x00`), keeping bytecode instructions, lineinfo, and locals untouched. Guarantees 100% roundtrip exactness with zero Lua compiler dependency.
  - **Categories & deduplication:** Many `.lbn` files `#include` shared helper functions (e.g. `battle/*.lbn` shares 6 strings across 86 files; `sub_mission` shares treasure/exit templates across 62 KPDs):
    - `pkdata/script/main_scenario/*.kpd` (33 KPDs): 6,450 total / **2,505 unique** strings.
    - `pkdata/script/sub_mission/*.kpd` (62 KPDs): 6,583 total / **468 unique** strings.
    - `pkdata/script/normal/*.kpd` (11 KPDs): 1,614 total / **281 unique** strings.
    - `battle/script/battle*.lbn` (86 files): 516 total / **6 unique** strings.
    - `pkdata/ndch.kpd` (`ndch_*.lbn`): **6 unique** strings.
    - Note: `im/script/im.lbn` / `im.luc` is a tiny debug test stub (`im_test.luc`, `test1..3`).

## 4. Format C: `EBOOT.ELF` `.rodata` Strings
- **verified** (scanned `.rodata` `0x20a670..0x2254b8` and `.data` `0x2254c0..0x246909` for UTF-8 and Shift-JIS; inspected relocation pointers):
  - **Encoding:** **UTF-8** only (0 Shift-JIS Japanese strings).
  - **Ranges:**
    - `0x20d238..0x20dc40`: Memory Stick, UMD, sleep, save/load, data-install, and DLC error messages.
    - `0x20e9d4`: Game title (`'ねんどろいど じぇねれ～しょん'`).
    - `0x21b740..0x21dd60`: Data Install wizard text, save/autosave/system-data/replay dialogs.
    - `0x21c4a0..0x21c9xx`: **Save-file metadata strings** (`'%d章 第%d話「%s」'`, episode titles `'不思議な噂'`, `'学校の怪奇現象'`, etc. — easy to miss if only `.mwm`/`.lbn` are extracted!).
    - `0x2202a8..0x2204b8`: DLC load-failure dialogs.
  - **Pointer & padding warning (verified at `0x20d364`, `0x20d3d0`):** `.rodata` contains ~12 tiny unreferenced 3–6 byte UTF-8 suffix fragments (`'。'`, `'ん。'`, `'い。'`, `'か？'`) sitting in unused padding after `R_MIPS_32` pointers. Phase 4 extraction MUST filter `.rodata` strings by actual references in `.rel.text` / `.rel.rodata` / `.rel.data`!
  - **printf format specifiers:** Preserve `%d`, `%s`, etc. in exact count and order.

## 5. Control Codes & Markup Tags
- **verified** (exhaustive scan of every `.mwm` and `.lbn` string across disc + all 11 DLCs, plus MIPS disassembly of the tag parser at `0xd2468..0xd2584`):
  - The engine compares UTF-16LE code units directly against hardcoded ASCII immediates (`0x5b` `'['`, `0x5d` `']'`, `P A G E`, `C O L`, etc.).
  - **Complete set of 7 tag commands:**
    1. `[COL <id>]`: Set text color — `SYS_DEF` (default, 4984), `SYS_NAM` (item/name highlight, 4565), `SYS_CHR` (character highlight, 411), `SYS_GRE` (green, 8).
    2. `[STR <var>]`: Runtime string substitution — `TREASURE_NAME`, `ITEM_NAME`, `ITEM_NAME_0..2`, `CHARA_NAME`, `CHARA_NAME_1..4`, `CHARACTER`, `character`, `chara1..4`, `SKILL_NAME`, `PACK_NAME`, `STAGE_NAME`, `BGM_NAME`, `TALENT_NAME`, `TARGET_NAME`, `MONEY`, `HOUR`, `MINUTE`, `present`, `present1`, `ITEM_NUM`, `GOODS`.
    3. `[NUM <var>]`: Runtime integer substitution — `UP_NUM`, `REC_NUM`, `ITEM_NUM`, `EQ_NUM`, `SCORE`, `LEVEL`, `LV`, `HP_BEFORE`/`AFTER`, `STR_BEFORE`/`AFTER`, `CUTE_BEFORE`/`AFTER`, `VIT_BEFORE`/`AFTER`, `AGI_BEFORE`/`AFTER`, `MIND_BEFORE`/`AFTER`, `LUCK_BEFORE`/`AFTER`, `PARTY_MIN`, `PARTY_MAX`, `chapter_no`, `ninzu1..3`, `FLOOR`, `REWARD_MONEY`, `MONEY`, `EXP`, `NOW_NUM`, `TARGET_NUM`, `add`, `SYS_PTY`.
    4. `[CODE <sym>]`: Special symbol/icon — `SYS_CC` (34), `SYS_CP` (4). (Verify rendered symbol in Phase 5 marker build.)
    5. `[PAGE]`: Page break / wait for input (576 uses).
    6. `[TALK <name>]`, `[TALK_L <name>]`, `[TALK_R <name>]`: Dialogue speaker nameplate & portrait side (`TALK` 4,432; `TALK_R` 805; `TALK_L` 575; 100 unique speakers; empty `[TALK ]` = narration / no nameplate). **CRITICAL:** The `<name>` text after the space IS player-visible Japanese (e.g. `[TALK セイバー]` -> `[TALK Saber]`) and MUST be translated using `glossary.md`! Note one typo in the original JP script: `[TALK　未来戦士隊員]` uses a fullwidth space `U+3000` instead of `U+0020` — fix to ASCII space in EN.
    7. Whitespace: `\n` (`U+000A`, 1,317 in MWM) = explicit line break; ` ` (`U+0020`) = 8 px halfwidth space; `　` (`U+3000`) = 16 px fullwidth space.
  - **Runtime buffer limit (verified at `0xd2448`):** The message parser clears `0x800` bytes (1,024 UTF-16LE code units) at `0x4940($s5)` per string/page.
