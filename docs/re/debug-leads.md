# Debug Tool Leads (for Phase 2)

Collected during Phase 1 recon from `EBOOT.ELF` (`.rodata` / `.text`), `default.kvs`, and `DATAPACK.KPD`.

## 1. `PSP_GAME/USRDIR/default.kvs`
- **verified** (`0x2e6bc` loads `default.kvs` at boot):
  - Contains `SetDebugInfoVisible 1`, `SetColisionVisible 0`, `SetEventHitVisible 0`, `SetBreastScaleVisible 0`, `SetCutEditorCameraControlMode 0`, plus `SetBgColor`, `SetCamera*`, and `SetLight*`.
  - **Important finding:** `SetBgColor`, `SetCamera*`, and `SetLight*` handler strings ARE present in `EBOOT.ELF` `.rodata` (`0x2204fc..0x22064c`), whereas `SetDebugInfoVisible`, `SetColisionVisible`, `SetEventHitVisible`, and `SetBreastScaleVisible` are **NOT** in `.rodata` — those debug KVS handlers were stripped in the retail build.

## 2. Lua Engine & Warp / Event APIs (Best Debug-Tool Lever!)
- **verified** (`EBOOT.ELF` `.rodata` Lua bindings & `pkdata/script/*/*.kpd`):
  - The game executes compiled Lua 5.1 (`.lbn`) scripts for maps, events, dialogue, battles, and Nendoroid Communication (`NDCH`).
  - Registered C-to-Lua functions in `EBOOT.ELF` include:
    - **Map / Scene / Mode warping:** `Map_ChangeMap`, `Map_ChangeRoom`, `Map_ExitToIntermission`, `Map_EscapeDungeon`, `Map_ObeyaMenu`, `Map_ShopMenu`, `MissionMenu`, `MissionEnd`, `StaffRoll`, `SetNextMission`, `ChangeMemberMenu`, `Map_Save`, `Map_Load`.
    - **Chapter title cards:** `Map_ChapterTitleLoad`, `Map_ChapterTitleStart`, `Map_ChapterTitleExit`, `Map_ChapterTitleWait`.
    - **Event flags & progression:** `OnEventFlag`, `OffEventFlag`, `CheckEventFlag`, `GetChapter`, `ScriptWork_GetValue`, `ScriptWork_SetValue`, `GameData_GetGameRound`, `GameData_AddGameRound`, `CheckMissionRelease`.
    - **Battle control:** `BattleForceEnding`, `IsBattleWin`, `BattleForceFirstAttack`, `SetBattleResult`, `GetBattleResult`.
    - **Dialogue / Debug:** `Actor_SetTalk`, `Map_SetTalk`, `Debug_SetBreakPoint`, `Debug_DrawMes`, `Debug_ClearMes` (in `NDCH::cNdchScript` at `0x216b58..0x216b7c`).
  - **Why this is huge for Phase 2:** Modifying a single early-boot Lua script (or injecting a small scene-dispatcher into the opening map/event `.lbn` or hooking `TITLE::cTitlePhase` / `CProgressManager` in `EBOOT.ELF`) can warp directly from cold boot to **any** chapter, main scenario, sub-mission, battle, tutorial, shop, option, dance, NDCH minigame, DLC screen, or credits (`StaffRoll`)!
  - Furthermore, a **string viewer** can be built trivially by replacing a reachable dialogue/menu `.mwm` or `.lbn` entry (or driving `Map_SetTalk` / `Actor_SetTalk` in a debug `.lbn` script) to display any string ID in the game's real dialogue box!

## 3. C++ Scene / Phase Classes (`EBOOT.ELF` `.rodata`)
All major game modes are explicit `KITY::PSP::Scene` / Phase classes:
- `TITLE::cTitleScene` / `TITLE::cTitlePhase`
- `DATA_INSTALL::cDataInstallScene` / `DATA_INSTALL::cDataInstallPhase`
- `MENU::cMainMenuScene`, `cCharacterMenuScene`, `cItemMenuScene`, `cMissionMenuScene`, `cMissionClearScene`, `cObeyaMissionMenuScene`, `cObeyaPartyMainMenuScene`, `cObeyaPartyPartyMenuScene`, `cObeyaPartyEquipMenuScene`, `cOptionMenuScene`
- `DLC::cDlcListScene`
- `SHOP::cShopScene`, `cShopSellBuyScene`, `cShopChangeHairScene`
- `DANCE::cDanceMenuScene`, `cDanceScene`
- `NDCH::cNdchCharacterSelectScene`, `NDCH::cNdchPhase` (modes: `cNdchAcchiMode`, `cNdchFaceGameMode`, `cNdchFlagGameMode`)
- `STAFFROLL::cStaffRollPhase`
- `CBattlePhase`, `CTalkPhase`, `CIMDataManager` (intermission), `CMapDataManager`

## 4. Mission & Chapter Tables (`pkdata/first_read_00.kpd`)
- `table/mission/chapter_00.bin` (2,332 B) — 10 chapters (`msg/msg_chapter_00.mwm` IDs 1–10).
- `table/mission/mainscenario_00.bin` (9,656 B) — 33 main-scenario script KPDs (`pkdata/script/main_scenario/`).
- `table/mission/submission_00.bin` (18,124 B) — 62 sub-mission script KPDs (`pkdata/script/sub_mission/`) + 5 DLC sub-missions (`submission81..85.kpd`).
- `table/mission/freemap_00.bin` (604 B) — 11 normal/freemap script KPDs (`pkdata/script/normal/`).

## 5. Savedata Editing & Phase 2 Verified Addresses
- **verified** (Phase 2, tested live via `tools/debug/save.py`, `tools/debug/warp.py`, `tools/debug/viewer.py`):
  - Module `PspModelViewer` loads at fixed `BASE = 0x08804000` (`hle.module.list`).
  - `App` singleton pointer: `BASE + 0x225df8`; `PhaseManager` at `App + 0x294` (`+0x0c`: op `1=push, 2=replace, 4=pop`; `+0x10`: target phase ptr; `+0x14`: current top phase ptr).
  - All 36 `*Phase` singletons live at fixed globals initialized in `0x2feec..0x30040` (full table in `tools/debug/warp.py`).
  - `CMapPhase` (`*(BASE + 0x226370)`) transition enum at `+0x1ad0`: `1=Battle`, `2=ObeyaParty`, `8=MainMenu`, `0xb=StaffRoll`, `0xc=Save`, `0xd=Load`, `0xe=ObeyaMission`, `0xf=MissionClear`, `0x11=Shop`.
  - `CGameData` at `*(BASE + 0x234538)` and `CProgressManager` at `*(BASE + 0x234540)` map 1:1 to `ULJS00441GAME0000/SAVE.DAT` (`0x9b28` bytes, magic `NNDG`, 64-bit checksum at `0x1670e8` verified on both `GAME0000` and `SYSTEM`; full map in `tools/debug/save_layout.md`).
  - String viewer hook: `ConvertUtf8ToUtf16` at `BASE + 0x0d1494` (`$a0 = CMessageRenderer*`, `$a1 = utf8_ptr`); safe 2048-byte scratch buffer at `a0 + 0x4940 + (((*(a0 + 0x6940) + 2) & 3) << 11)`.
  - `tools/debug/ppsspp-plain-save.ini` sets `EncryptSave = False` inside `[SystemParam]` for plain `SAVE.DAT` capture/edit/load verification.

## 6. Steering the game to a screen (phase 8, `tools/debug/stage.py`)
All **verified** by the tour's screenshots. Addresses are ELF addresses.
- Code words changed in RAM (`stage.PATCHES`): the battle script a battle runs (0x8A11C), who starts a battle (0xC124C),
  how many minigames the character's room offers (0xF6570), the union skill of the character page's rows (0x119910,
  0x11997C, 0x11A9EC, 0x11AA64). A character's own unique skills are data: `*(0x234538)`, 0x154 bytes a character, ids at
  +0x118 and +0x11c (0 to 37).
- The arc card: the word at `*(0x226370) + 0x1740 + 0x1F4`, once the map script has loaded it (0 to 7).
- Battles: the fighters start at `*(*(battle phase + 0xD4) + 0xCA88)`, 0x4C0 bytes each, 4 of the party and 4 enemies;
  +0x338 = 1 is a knocked-out one. That reaches Mission Clear and GAME OVER.
- Missions (`table/mission/*_00.bin`, 292-byte records): words 54-57 the characters a mission asks for, 58-61 those it
  bars, word 62 the smallest and largest party. No mission on the disc sets any, so the "Terms" texts and the warning
  box show only with a record changed in RAM. Status bytes: progress + 0x10 (main), + 0x80 (sub), + 0x100 (free).
- On a map only the analog stick walks: `input.analog.send` (`Stage.walk`).
- The result box of a dance picks its text while the dance loads, about 2,900 frames before it shows. Texts put in
  afterwards don't show, and swapping the table near the end crashed the game once.
- Tension: battle object (`*(battle phase + 0xD4)`) +0x4DF4, 0 to 10000. The gauge, Focus Attack and Union Skills come
  up only with progress flags 0x40000 and 0x80000, in the word `**(progress manager + 0x5EB8)`. Focus Attack stays grey
  against an enemy that wears nothing (skeletons); the encounters are `table/char/enemy_party_freemap_00.bin` (44-byte
  records, enemies in words 7-10 as 0x01000000 + id).
- Skill effects: 1-8 lower a stat, 10-18 raise one, 19-26 are the ailments (Asleep, Smitten, Shocked, Angry, Crying,
  Motivated, Timid, Tinnitus). A weapon attack has them in words 10-13 and the chance in word 14
  (`table/skill/attacker*_00.bin`); the game changes other words of these records when it loads them.
- "Rest", "Wake Up", "Endless" and "Which mode?" in the character's room come up with no flag that was tried.

## 7. A visual-QA round (phase 8)
1. Build with no emulator holding the ISO open.
2. `warp.py regen tools/debug/scenes.tsv --rom build/nendoroid_generation_en.iso --out work/qa/tour_states --jobs 5`
3. `tour.py` (all screens, about 12 minutes) and `talk_tour.py` (every dialogue line, about 10), into `work/qa/tour/`.
   A job fails when a text it means to show was not drawn. `tour.py --jp` makes the original's sheets once.
4. `python -X utf8 tools/qa.py init`, then `skill.py qa_gate.py todo work/qa/manifest.tsv work/qa/verdicts --out-dir
   work/qa/chunks` and `skill.py vqa.py codex CHUNK.. --verdicts work/qa/verdicts --brief docs/visual-qa-brief.md
   --glossary glossary.md --jp work/qa/tour_jp`.
   Sheets are at most 1000 x 768 (dialogue 2000 x 768): codex called taller ones "unreadable at sheet scale".
5. `python -X utf8 tools/qa.py` is the whole phase 8 check.
6. `python -X utf8 tools/debug/old_install.py`: a memory stick with the Japanese Data Install (NG-1), once a build.

The text log records a string when its window is laid out, and some screens (the character's room, a dance) lay out all
their menus at once, hidden. So "shown" in the coverage check doesn't prove that anybody saw the text in its own window:
"Do you want to stop?" stuck out of a paused minigame's menu for a whole round. Open every menu for its own shot.
`qa_gate.py scope` has the same gap: after a text change also redo the jobs whose start state already holds the text.
After a change to one texture, compare the old and new ISO byte by byte; `qa_gate.py waive` takes the result as its reason.

Wait for `exit 0` in the build's own output, not in an old log: a state made while the ISO is being written is worthless.
Don't run `build.py`, `inserted.py` and `translated.py` at the same time: a redraw empties `work/gfx/out/` first, and the
other one then reports textures "not redrawn".
The machine is shared: more than about five emulators of ours, and jobs fail with "debugger port never opened".
