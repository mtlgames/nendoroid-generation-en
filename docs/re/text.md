# Text Formats, Encoding, Pointers, and Control Codes

All in-game text comes from **three** clean, uncompressed sources. No Japanese text was found in any `.bin`, `.dat`, `.bed`, `.bes`, `.col`, or `.efa` file (**verified** by full UTF-16LE, UTF-8, and Shift-JIS scan across the entire `DATAPACK.KPD` and all 451 nested `.kpd` archives).

## 1. Summary Inventory

| Source | Format | Encoding | Files (Disc) | Total Strings | Unique Strings | DLC Extras (`01`–`11`) |
|---|---|---|---:|---:|---:|---|
| `.mwm` (`MWMS`) | Indexed binary table | UTF-16LE | 144 | 5,416 | 3,315 | 22 strings (11 files) |
| `.lbn` (Lua 5.1) | Compiled Lua chunk | UTF-8 | 1,681 | 15,171 | 3,141 | 545 strings (65 files in packs 07–11) |
| `EBOOT.ELF` `.rodata` | NUL-terminated C strings | UTF-8 | 1 | 149 | 149 | — |
| `PARAM.SFO` | PSP SFO | UTF-8 | 1 | 1 (`TITLE`) | 1 | 1 (`PARAM.PBP` SFO) |

The disc has **20,737 rows with 6,536 distinct source strings**. The 11 DLC packs and PARAM.PBP add 568 rows, bringing the combined total to 21,305 rows and 6,625 distinct strings including one empty record.

### Reproducing extraction

Run `python -X utf8 tools/extract.py --check` to compare every source row with the verified ISO and available DLC. It calls pyeboot 0.3.0 on a temporary copy of EBOOT.BIN. Without `--check` it creates missing blocks and verifies existing ones. It never overwrites translations. The default target field is `en` (`--lang` selects another). The script follows the DPLK member paths, using `::` at archive boundaries. Each DLC block identifies its own pack.

- Each ID uses the extension initial, the first eight hex digits of SHA-1 of `scope/source` (scope is `disc`, `dlc01` through `dlc11`, or `dlc` for PARAM.PBP), then an underscore and the original hex address. MWMS uses the address of the relative-offset field. Other formats use the first payload byte. Collisions fail extraction. Repeated lines retain separate IDs for contextual edits.
- `offset`, `ptr` and `size` use original file bytes, including the ELF header or the PBP wrapper where applicable. `offset` starts the payload, `size` excludes NULs and `ptr` lists MWMS offset fields, Lua length fields, ELF pointer words or SFO offset fields. Subtract 0xa0 from ELF file offsets for the segment-zero addresses in §4. `message` is the original MWMS ID.
- `jp` preserves spaces, line breaks and markup. `speaker` is the first TALK name. `max` is a conservative byte capacity excluding the terminator for fixed slots and null for growable records. `box` initially names the source format pending in-game measurements. The check allows edits to the target, notes, and live rows' status and box.

### Coverage verified in phase 4

The checker consumes the full MWMS pool and every Lua prototype through EOF. It roundtrips both native encodings through separate Unicode tables in `tools/text_sources.py` using `tools/tbl.py`. All 431,867 Lua string constants are checked. The 416,151 excluded ASCII constants are internal names, paths and diagnostics. Non-ASCII text and bracket markup include the two punctuation lines `[TALK ???]……` and `[TALK ???]!` in chapter 2.

The extra scan for kana runs in other archive members found developer comments in `im/script/im.luc` and GMO object/material labels (`マップ`, `オブジェクト`). These are excluded. A separate scan of non-MWMS, non-Lua-bytecode members found no UTF-8 or UTF-16LE copies of 207 extracted speaker, face and enemy names (NUL-padded search for names shorter than three characters). These checks cannot prove what the engine displays, detect text rendered as graphics, or verify the opaque PGD install copy. Use the marker build to check those paths.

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
    - `0x04`: `u32` pack number (zero for all 5,416 disc entries and 1–11 for the DLCs)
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
    - `pkdata/shop.kpd` (46 entries), `pkdata/option.kpd` (25 entries), `pkdata/system_file.kpd` (11 entries). Shop message 9 has size and offset zero. Keep its record intact and skip it as `status=data`.

## 3. Format B: `.lbn` (Compiled Lua 5.1 Script Bytecode)
- **verified** (parsed all 1,681 disc `.lbn` files + DLC `.lbn` files with 0 parse errors; `im/script/im.luc` provides plain-text Lua reference source):
  - **Chunk Header (`12` bytes):** `1b 4c 75 61 51 00 01 04 04 04 08 00` (Lua 5.1, little-endian, 4-byte `int`, 4-byte `size_t`, 4-byte instruction, 8-byte IEEE `double` `lua_Number`, non-integral).
  - **String Storage:** Every dialogue line, choice, speaker tag, and event message is stored as a standard Lua `LUA_TSTRING` (`type = 4`) constant inside each function prototype's constant pool (`u32 len_incl_nul`, `bytes[len-1]`, `0x00`).
  - **Encoding:** **UTF-8** (15,171 disc dialogue/event strings converted to UTF-16LE at runtime by `0xd58d8`/`0xd5a64` into a 2048-byte / 1024-UTF-16-char buffer at `0x4940($s5)` — verified at `0xd2448`).
  - **Patching strategy:** Edit `LUA_TSTRING` constants directly in the binary `.lbn` chunk (update `u32 len_incl_nul` + UTF-8 bytes + `0x00`), keeping bytecode instructions, lineinfo, and locals untouched. Guarantees 100% roundtrip exactness with zero Lua compiler dependency.
  - **Categories & deduplication:** Many `.lbn` files `#include` shared helper functions (e.g. `battle/*.lbn` shares 6 strings across 86 files; `sub_mission` shares treasure/exit templates across 62 KPDs):
    - `pkdata/script/main_scenario/*.kpd` (33 KPDs): 6,452 total / **2,507 unique** strings.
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
  - **Pointer and padding check** — all 148 Japanese strings and the ASCII track title at `0x21cb00` have direct `R_MIPS_32` references. Two messages have two pointers each. The checker rejects interior direct pointers and compares an independent UTF-8 byte scan of the full ranges with the extracted spans. The only unmatched runs are 12 unreferenced suffixes and two binary sequences that resemble `濂` (see `RESIDUE` in `tools/text_sources.py`).
  - **printf format specifiers:** Preserve `%d`, `%s`, etc. in exact count and order.

- **Pool space (phase 6, `tools/insert.py`):** 13 English strings are longer than their slot and stay Japanese in the draft
  until phase 7 relocates them. The rows in `compose.PINNED` have addresses built in code, so they can't move and their
  English must fit in the original bytes.

## 4b. How the windows draw text (phase 6, seen in the draft build)
- **verified** (the shop's buy list froze, and stopped freezing after the change): a message whose Japanese has text
  besides its variable must not become only a variable. `[STR ITEM_NUM]コ` translated as `[STR ITEM_NUM]` hangs the
  game. A trailing space is enough; `compose.build` adds it (`compose.bare`).
- **verified** (screenshots): the menus' bottom help bar draws the lines of a help text end to end on one row, with no
  scrolling, so the lines need a space at each join and the whole text has to fit 592 px. Battle windows show the same
  message on separate lines. `compose.in_help_bar` and `batches.py` handle both.
- **verified** (screenshots): `staffroll/bin/staffroll_00.bin` holds the staff roll, one record per line; layout and
  sizes are in `tools/credits.py`. A line break inside a credit works and the roll spaces the next line correctly.

## 4c. Where window text is drawn (phase 7, for the tab-label centring)
Addresses are ELF addresses (load base `0x08804000`).
- **verified** (breakpoints on the English disc, Options screen): every window string goes through `0xd4798`
  (`a0` = text object, `a1` = UTF-16 string), called from `0xd2114` in a routine that runs in the draw pass from
  `0x14c74`; glyphs are looked up at `0xd6730` from `0xd475c`. So the position is already in the object by then: look
  for who creates the objects, not at the draw.
- **checked, not it**: `0xd6ed4` is a min helper; the only `sll 3` indexing near the menus (`0xfe14c`) is an array
  index; no float multiply by 8 or 16 sits next to a halved length.
- Probe recipe: warp to `option_menu`, press Cross, run about 800 frames (the system data is saved), set the breakpoint,
  press Circle, then step with `cpu.runUntilTime` (`cpu.resume` and memory breakpoints gave nothing).

## 4d. Window layout, width and the hook (phase 7)
- **verified** (disassembly, `tools/debug/windows_probe.py`, screenshots on the built disc):
  - Each screen fills a struct and calls `0xceb58` → `0xd1d3c`: X (float, +0x10), Y (+0x14), size index (+0x24, the
    0.6..1.4 table at `0x227578`), alignment (+0x28: 0 left, 1 centre, 2 right). The layout routine `0xd1e5c` places
    each string at `0xd2184..0xd2220`; anchored (sliding) ones are placed again every frame at `0xd41fc`.
  - `0xd54e4` measures a text object. In text mode 2 (menus) it counted 16 px a glyph, though the glyphs are drawn
    proportionally: that pushed the tab labels off screen. `patches.MEASURE` measures mode 2 like mode 0.
  - `tools/fit_hook.py` retargets `jal 0xd0b68` at `0xd228c` to code in the string pool (`relocate.write(reserve=)`),
    which squeezes, joins or moves the strings listed in `fit_hook.FIT`, keyed by X, alignment and size index. Another
    string with the same key is squeezed too if it is wider than the limit: run the probe before adding a row.
  - Speech in the character's room goes through `0xceb58` from `0x102f28`; its Y is the constant at `0x102ef0`.
- **verified** (phase 8 tours):
  - Joining: a two-line string with the JOIN flag goes on one line down to a squeeze of 0.6 (it was 0.8); below that it
    keeps two lines. Place names need 0.6. The song list (x 34) joins too: its highlight is one line high.
  - An equipment effect ("Maximum HP +50%") is at x 343 in a panel that ends at x 468: 120 px.
  - The battle's item list: names at x 8, counts right-aligned at the constant of `0xb2b18` (moved from 220 to 244).
    The item's help below it uses three lines of 270 px, the same message as the menu's help bar.
  - The name over the portrait when an item is used: the constant at `0x1202d0` (moved from 376 to 378, out of the way of
    the mission page's column in `fit_hook.FIT`).
  - What an item did ("Mood went up!") shows in the help bar, on one line.
  - A union skill's members are drawn after its help in the help bar, which scrolls. They start one blank too early, so
    the text has two leading blanks (`compose.follows_help`).
  - The result box of a dance is one line of 350 px, two when a skill is learned.

## 4e. Width exceptions and the save detail (phase 7 review)
- The lint's limit is the measured box of `docs/boxes.tsv`; the Japanese string's length is no limit. A row over it is
  listed with its own limit and evidence in `compose.ROOMIER`.
- **verified** (probe and screenshots): at size 0.8 the button captions start at x 361 ("Switch"), 245 and 221
  ("Rotate"), 227 ("Gear Skills"), 310 ("Details") and stay clear of the next icon. The character-room game menu is
  centred on x 105 and holds more than its 111 px "What game?" (the `room` box was measured too small). The battle
  HUD draws "Black★Rock Shooter" from x 333 to 478. Shop prices end at x 254.
- **unverified** (`compose.UNVERIFIED`; lint names them on every run): "Which mode?" is a locked minigame's menu,
  allowed 120 px (the Japanese is 146), and nothing shows it uses the room menu's layout. The download content's XMB
  title in PARAM.PBP is allowed 336 px; the firmware draws it, and only the 127-byte field is known.
- **verified** (a save made by the English disc, then its SFO detail set to the widest values, PPSSPP load panel):
  the panel shows four lines and then "...". So the detail keeps four lines: the episode title is on its own line and
  play time and money share one. A PSP's own font and line count are not checked.

## 4f. printf strings and the values they get
`compose.PRINTED` fills every executable string that has a conversion, and the lint measures the result (read from the
disassembly, addresses as ELF addresses; a test fails on a new string that isn't listed). Not seen on screen.
- The save-data warnings go through `0x167538`: 320 KB (`0x162b34`, `0x162d20`, `0x163eec`, `0x1640d8`, `0x168cfc`),
  352 KB (`0x169564`).
- Data install: "about %d minutes" gets 4 (`0x165254`); the two "%dMB" strings get the install size rounded up to MB
  (`0x1651c8`, `0x165a60`), about 292, so three digits.
- The two "You need %dKB more" strings are shortfalls; six digits cover the whole install.
- "%s" in "Install data for" and "System data for" is the game's title (`0x20ea74`).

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
  - **Nameplates (verified live, `0xd38a0..0xd397c`):** the name is cut at 32 characters and drawn at one of the nine text sizes
    in the table at `0x227578` (0.6, 0.7 ... 1.4). Lower box: x 24, y 172, size 4 (1.0), left-aligned. Portraits: centred on x 112
    or 367, y 250, size 6 (1.2). `tools/patches.py` makes the portraits size 5 (1.1), centred on 116 and 363.
  - **Names a variable can draw:** `compose.NAMES` lists the message tables behind each `[STR ...]`, and the lint takes the
    widest entry. Mission targets come from `table/mission/{mainscenario,submission}_00.bin` (`MISS`, 292-byte records): three
    `(kind, id, count)` triples from byte 184, kind 0 = defeat an enemy, 1 = collect item `id` (42-53 there, 54 in the DLC),
    13 = clear it, -1 = none. No count is over 8.
  - **Runtime buffer limit (verified at `0xd2448`):** The message parser clears `0x800` bytes (1,024 UTF-16LE code units) at `0x4940($s5)` per string/page.
