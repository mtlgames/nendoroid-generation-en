# Nendoroid Generation — English Translation Patch v{VERSION}

Unofficial English fan translation of **Nendoroid Generation** (ねんどろいど じぇねれ～しょん; PSP, Namco Bandai Games,
2012). This release contains **patch files only** — no copyrighted game data or pre-patched ROMs/ISOs are included.

## What's in this zip

- `Nendoroid_Generation_EN_v{VERSION}.xdelta` — main ISO patch for the Japanese UMD image (`ULJS00441`).
- `dlc/*.xdelta` — optional sidecar patches for the 11 Japanese DLC packs (`DlcPack_01.EDAT`–`DlcPack_11.EDAT`) and `PARAM.PBP` (if you own them).
- `README.md` — this file.

## Verified checksums

- **Base Japanese ISO (required, unmodified ULJS00441 v1.02 dump):**
  `{BASE}` (MD5 `c93e0d38eeeeb964bed1fca0acc25af6`)
- **Patched English ISO:**
  `{PATCHED}`

## How to patch

1. Use **xdelta3** (v3.1.0 or compatible, e.g. Delta Patcher or xdelta UI):
   ```sh
   xdelta3 -d -s Nendoroid_Generation_JPN_PSP-Caravan.iso Nendoroid_Generation_EN_v{VERSION}.xdelta Nendoroid_Generation_EN.iso
   ```
2. Verify the patched ISO matches the CRC32 / SHA-1 above.
3. **(Optional DLC):** If you have your own decrypted `ULJS00441` DLC files (`DlcPack_01.EDAT`–`DlcPack_11.EDAT`, `PARAM.PBP`), apply each matching `dlc/<file>.xdelta` with `xdelta3 -d -s <orig> dlc/<file>.xdelta <out>` and place the patched files in `PSP/GAME/ULJS00441/` on your Memory Stick.
4. **Cold boot** the patched ISO — do not load savestates created on the Japanese disc.

## Translation status

| Part | Status |
|---|---|
| Dialogue and story (Chapters 1–6, Mysterious Cavern, sub-missions, Nendoroid Communication) | Translated |
| Menus, items, gear, skills, system messages, save metadata | Translated |
| Title menu, battle HUD, tutorial cards, chapter banners, minigame rules & callouts | Translated (46 of 48 textures redrawn) |
| Title logo and Nendoroid encounter brand logo | Kept in Japanese (official brand marks) |
| Credits roll | Translated (staff names romanised) |
| Voiced lines & opening/ending theme songs | Original Japanese audio |
| Optional DLC packs (`DlcPack_01..11.EDAT`, `PARAM.PBP`) | Translated via optional `dlc/*.xdelta` patches |

## Known issues & notes

- **Tested in PPSSPP only:** Verified in PPSSPP v2.0.2 and PPSSPPHeadless with default settings, a signed `~PSP` `EBOOT.BIN`, and no texture replacement or cheats. Not yet tested on real PSP/Vita hardware.
- **Data Install:** Installing still succeeds (and existing Japanese installs no longer crash), but the English game always reads `DATAPACK.KPD` from the ISO so Data Install does not reduce load times.
- **Stat codes:** Compact codes (`ATK`, `DEF`, `STR`, `VIT`, `AGI`, `MIND`, `LUCK`, `CHM`, `CUTE`) are used beside numbers on narrow stat panels; full words appear everywhere else.

## Credits & licence

Unofficial fan translation by Minh-Nhat Ton-That (`https://github.com/mtlgames/nendoroid-generation-en`).
Tools and English translation are MIT-licensed; redrawn texture fonts (`M PLUS Rounded 1c`, `Fredoka`) are SIL OFL 1.1.
Nendoroid Generation is (c) Namco Bandai Games, and its characters belong to their respective owners.
Do not share pre-patched ROMs or ISOs.

Made with extensive AI assistance (Claude by Anthropic, OpenAI Codex, and Google Gemini). Report bugs or wording corrections at `https://github.com/mtlgames/nendoroid-generation-en/issues`.
