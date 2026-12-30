# Nendoroid Generation English translation

Unofficial English fan translation of **Nendoroid Generation** (ねんどろいど じぇねれ～しょん; PSP, Namco Bandai Games,
2012): the source text and tools that build the patch.

**Just want to play?** Download the patch from [Releases](../../releases) and follow its README. This repository holds
no game data you can play; you need your own dump of the Japanese game.

**Found a bug?** [Report it](../../issues/new/choose): untranslated text, typos, overflow, crashes. Attaching a savestate
helps most.

## Translation status

| Part | Status |
|---|---|
| Dialogue and story (Chapters 1–6, Mysterious Cavern, sub-missions, Nendoroid Communication) | Translated (100% of disc & optional DLC script) |
| Menus, items, gear, skills, system messages, save metadata | Translated |
| Title menu, battle HUD, tutorial cards, chapter banners, minigame rules & callouts | Translated (46 of 48 textures redrawn) |
| Title logo and Nendoroid encounter brand logo | Left in Japanese (no official English title logo exists; both already carry English `nendoroid generation` / `NENDOROID`) |
| Credits roll | Translated (staff names romanised) |
| Voiced battle/dialogue audio & opening/ending songs (`.pmf` music videos have no spoken dialogue or on-screen credits) | Original Japanese audio |
| Optional DLC packs (`DlcPack_01..11.EDAT`, `PARAM.PBP`) | Translated (optional sidecar `.xdelta` patches included in the release zip) |

### Known issues and notes
- **Tested in PPSSPP only:** Verified in PPSSPP v2.0.2 and PPSSPPHeadless with default hardware-like settings, a signed `~PSP` `EBOOT.BIN`, and no texture packs or cheats; not yet tested on real PSP/Vita hardware.
- **Cold boot:** Start from a cold boot (never load a Japanese savestate on the patched ISO).
- **Data Install:** Data Install still completes without crashing, including on a Memory Stick that already holds a Japanese install, but the English build always reads `DATAPACK.KPD` from the ISO so installing does not shorten load times.
- **Stat labels:** Short codes (`ATK`, `DEF`, `STR`, `VIT`, `AGI`, `MIND`, `LUCK`, `CHM`, `CUTE`) are used beside numbers on cramped stat panels; full words appear everywhere else.
- **Unseen strings:** The locked minigame heading `"Which mode?"` and the PSP XMB DLC title (`PARAM.PBP`) could not be viewed in PPSSPP and were sized from neighbours / byte limits; the enemy stat icon `"Charm"` (unused by enemies) was verified in the redrawn texture.

## Base ROM

Requires an unmodified dump of the Japanese PSP UMD release (**ULJS00441**, disc version `1.02`, Redump: *Nendoroid Generation* (Japan)):

- **Filename:** `Nendoroid_Generation_JPN_PSP-Caravan.iso`
- **Size:** `816,513,024` bytes
- **CRC32:** `2456E4EA`
- **MD5:** `c93e0d38eeeeb964bed1fca0acc25af6`
- **SHA-1:** `bd436139bc9cbf149759f6d7ba99ccebf5802d19`

## What's here

| Path | What it is |
|---|---|
| `script/` | Every text block: original Japanese and English. Translation fixes go here. |
| `glossary.md` | Binding names, terms and style rules. |
| `tools/` | Python build chain: extract, insert, lint, release. |
| `tests/` | pytest suite (ROM-dependent tests skip when the ROM is absent). |
| `docs/re/` | Reverse-engineering notes. |
| `docs/decisions.md`, `docs/status.md`, `docs/status.json` | Rulings with their reasons; current progress and open bugs; each phase's check and whether it passed. |
| `docs/fonts.md` | Fonts used and their licences. |
| `AGENTS.md` | Instructions for coding agents (`CLAUDE.md` points to it). |
| `.codex/agents/`, `.opencode/agents/` | Subagent types (translator, reviewer, visual QA, playtester, graphics) for Codex and opencode; Claude Code gets them from the plugin. |

## Build your own patched ROM

Needs Python 3.12+ and your own dump of the Japanese game. Install the dependencies (Pillow redraws the textures,
pyeboot reads and signs the executable, pytest runs the check) with `python -m pip install pillow pyeboot==0.3.0 pytest`.

```sh
git clone https://github.com/mtlgames/nendoroid-generation-en
cd nendoroid-generation-en
# copy your dump to: rom/Nendoroid_Generation_JPN_PSP-Caravan.iso
#   (816513024 bytes, SHA-1 bd436139bc9cbf149759f6d7ba99ccebf5802d19; the build refuses any other dump, see rom.sha1)
python -X utf8 tools/build.py                          # -> build/nendoroid_generation_en.iso
python -X utf8 tools/extract.py --check                # compare script/ with the original dump
python -X utf8 tools/check.py                          # tests including text coverage
```

## Support

If you enjoy this translation, you can support my work on Ko-fi:

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/minhnhattonthat)

## Licence & credits

Tools and English translation: MIT. The original Japanese text in `script/` is Namco Bandai Games' and is included only so
the translation can be checked against it. Nendoroid Generation is (c) Namco Bandai Games, and its characters belong to
their respective owners; this project is not affiliated with them.
Fonts used for redrawn textures (`M PLUS Rounded 1c` and `Fredoka`) are licensed under SIL OFL 1.1 (see `docs/fonts.md`).
Do not share pre-patched ROMs or ISOs.

The translation was made with extensive AI assistance (Claude by Anthropic, OpenAI Codex, and Google Gemini). Corrections are very welcome.
