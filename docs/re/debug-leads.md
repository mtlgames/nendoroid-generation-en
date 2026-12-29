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
