# Graphics-Text Survey (Phase 1)

**State (phase 6):** 46 of the 48 textures are redrawn in English. g0426 (title logo) and g0004 (brand logo) are kept, see
`gfx/keep.tsv`. `python -X utf8 tools/gfx.py check` proves it; its docstring explains the files in `gfx/`.

**Seen in the game (phase 8):** every redrawn texture is on a sheet of the built disc, `work/qa/tour/<job>/`, made by
`tools/debug/tour.py JOB`:

| Texture | Job |
|---|---|
| g0048, g0078-g0083 / g0084-g0088 / g0089-g0091 (tutorial cards) | `tutorial_basics` / `tutorial_performer` / `tutorial_union` |
| g0020 (GAME OVER) | `defeat` |
| g0022 (Skill Lv.) | `battle_skills`, `battle_wheel` |
| g0026 (OUTFIT GET!?), g0046 (results) | `focus_attack`; g0046 also `victory` |
| g0028 (First Strike, Surprise Attack) | `openings` |
| g0038 (stats), g0040 (ailments) | `battle_labels`; the enemy has no Charm, so that one word is only checked in the texture |
| g0047 (Next, Done) | `victory`, `tutorial_*` |
| g0420, g0421, g0425 (notice, copyright, title menu) | `scenes__boot_notice`, `scenes__boot_copyright`, `scenes__title_menu` |
| g0230, g0385 (menu atlas) | `scenes__dlc_list`, `scenes__char_menu`, `shop_buy` |
| g0232 (areas), g0247 (Data Install) | `areas`, `install` |
| g0379 (field prompts) | Menu: `scenes__field_school`; Examine, Up, Down: `drawn_words`, played in Menu's place |
| g0380 (Mission Clear), g0418 (credits logo) | `mission_clear`, `credits` |
| g0248, g0249 (arc cards) | `chapter_cards` |
| g0387-g0390 (Look Away!) | `game_look`; "Too bad...", "It's a tie!" and "Again!": `look_calls` |
| g0391, g0392 (Face Quiz) | `game_faces` |
| g0394, g0395 (flag calls, all eight), g0397 (rules) | `flag_calls`, `game_flags` |
| g0399 (Ready, Go), g0402 (Mood) | `game_*`; "Finish", which no ending of the unlocked games shows: `drawn_words` |

An animation (`@ANT` block, offsets from its start): +0x0C number of patterns, +0x18 their table of offsets, +0x1C its
end. A pattern is a list of sprite numbers that ends at -1; a word usually has three (flies in, stands, fades). Running
animations point at the lists, so `tour.patterns()` overwrites a list in RAM to play one word in another's place.

**`.ana` sprite records (verified in PPSSPP by moving sprites):** `@ANA` files cut a texture into sprites. Each record
is 0x60 bytes: u32 texture, 0, two flags; then floats u0 v0 u1 v1 at +0x10, x y at +0x20, half width and height at
+0x30, x y again at +0x38, scale at +0x40. The origin is the screen centre with y up. Both copies of x y have to move.
The same texture can sit in several `.ana` files, and a copy may lack some of its sprites (g0385: menu.ana has sprites
that shop.ana doesn't), so `gfx.move_sprites` skips what a copy doesn't have. Code: `tools/ana.py`.

Exhaustive static survey of all image and video assets across the ISO, `DATAPACK.KPD`, all 451 nested `.kpd` archives, and all 11 DLC packs (`rom/ULJS00441/DlcPack_01..11.EDAT`).

- **Total GIM occurrences scanned (excl. 3D `.gmo`):** 2,635 across 437 unique GIMs.
  - 40 unique GIMs are `1×1` dummy placeholders (failed `gim.py roundtrip` due to 1×1 pitch).
  - **All 397 real (non-1×1) GIMs (1,196 sub-images) pass `gim.py roundtrip` with 0 FAILs.**
  - 3 font textures (`pkdata/font_00.kpd`), 85 character eye/face textures (`char/e*.gim`), 137 particle VFX textures (`.efa`, checked via contact sheets — 0 Japanese text), 16 battle-event overlay textures (checked — 0 Japanese text), 11 DLC preview textures (`DlcPack_01..11`, checked — 0 Japanese text).
  - All 172 UI/2D GIM textures were visually inspected on 1:1 contact sheets (and individual full-size PNGs for dense/clipped sheets).
- **Result:** **48 unique Japanese GIM textures (53 file occurrences)** + ISO/DLC title logos.

## 1. Battle Tutorial Cards (15 GIMs, 16 occurrences — all `512×256` `idx8`)
Every tutorial screen is a pre-rendered Japanese image with text and mini-screenshots. All 15 are **in scope (redraw in Phase 6)**.

| ID | Size / Fmt | Copies | Archive Path(s) & Offset | Japanese Text / Summary |
|---|---|---:|---|---|
| `g0048` | `512×256` `idx8` | 2 | `battle/ana/tu_battle.ana@0x60`; `battle/tex/tutorial/tu_battle00.gim@0x0` | `バトルの基本` — Gumako battle intro dialogue |
| `g0078` | `512×256` `idx8` | 1 | `battle/tex/tutorial/tu_battle01.gim@0x0` | `バトルの基本` / `勝利と敗北` |
| `g0079` | `512×256` `idx8` | 1 | `battle/tex/tutorial/tu_battle02.gim@0x0` | `バトルの基本` / `全体コマンド` (`たたかう`/`にげる`/`集中攻撃`) |
| `g0080` | `512×256` `idx8` | 1 | `battle/tex/tutorial/tu_battle03.gim@0x0` | `集中攻撃` explanation |
| `g0081` | `512×256` `idx8` | 1 | `battle/tex/tutorial/tu_battle04.gim@0x0` | `集中攻撃` / `ジャストヒット入力` (+ JP mini-screenshot) |
| `g0082` | `512×256` `idx8` | 1 | `battle/tex/tutorial/tu_battle05.gim@0x0` | `集中攻撃` / `衣装GET!` |
| `g0083` | `512×256` `idx8` | 1 | `battle/tex/tutorial/tu_battle06.gim@0x0` | `バトルの基本` — Gumako closing dialogue |
| `g0084` | `512×256` `idx8` | 1 | `battle/tex/tutorial/tu_performer00.gim@0x0` | `ぱふぉーまーの役割` — Gumako Haruhi intro |
| `g0085` | `512×256` `idx8` | 1 | `battle/tex/tutorial/tu_performer01.gim@0x0` | `ぱふぉーまーの役割` / `ぱふぉーまー` |
| `g0086` | `512×256` `idx8` | 1 | `battle/tex/tutorial/tu_performer02.gim@0x0` | `ぱふぉーまーの役割` / `クリスタル` |
| `g0087` | `512×256` `idx8` | 1 | `battle/tex/tutorial/tu_performer03.gim@0x0` | `ぱふぉーまーの役割` (crystal recovery & `ためる`) |
| `g0088` | `512×256` `idx8` | 1 | `battle/tex/tutorial/tu_performer04.gim@0x0` | `ぱふぉーまーの役割` / `フルパワー！` / `クラッシュ！` |
| `g0089` | `512×256` `idx8` | 1 | `battle/tex/tutorial/tu_union00.gim@0x0` | `合体技` (unite attacks explanation) |
| `g0090` | `512×256` `idx8` | 1 | `battle/tex/tutorial/tu_union01.gim@0x0` | `合体技` / `テンション` |
| `g0091` | `512×256` `idx8` | 1 | `battle/tex/tutorial/tu_union02.gim@0x0` | `合体技` (tension resets after use) |

## 2. Battle UI & HUD Atlases (8 GIMs, 9 occurrences)

| ID | Size / Fmt | Copies | Archive Path(s) & Offset | Japanese Text / Summary |
|---|---|---:|---|---|
| `g0020` | `128×128` `idx8` | 1 | `battle/ana/bt_game_over.ana@0x60` | Game Over letter tiles: `ー ゲ ム オ バ` (`ゲームオーバー` — animated per-tile; check `@ANA` layout) |
| `g0022` | `256×128` `idx8` | 1 | `battle/ana/bt_main.ana@0xa0` | Battle HUD atlas: `技Lv.`, tiny `コ` counter suffix (plus English `TENSION`, `HP`) |
| `g0026` | `256×128` `idx8` | 1 | `battle/ana/bt_main.ana@0x1a580` | `コスチューム` (+ `GET!?`, `…`, `%`, digits) |
| `g0028` | `512×128` `idx8` | 1 | `battle/ana/bt_moji.ana@0x60` | Ambush/preemptive banners: `不意打ち！`, `先制攻撃！` |
| `g0038` | `128×128` `idx4` | 1 | `battle/ana/bt_st_text.ana@0xda20` | Stat labels: `攻撃`, `防御`, `素早さ`, `回避`, `心`, `魅力`, `運`, `命中`, `クリティカル` |
| `g0040` | `128×128` `idx8` | 1 | `battle/ana/bt_st_text.ana@0x12020` | Status ailment labels: `メロメロ`, `弱気`, `怒り`, `泣く`, `耳鳴り`, `ヤル気`, `眠り`, `ショック` |
| `g0046` | `128×128` `idx8` | 1 | `battle/ana/result.ana@0x60` | Battle result labels: `経験値`, `獲得衣装`, `獲得アイテム` (+ `G`) |
| `g0047` | `64×64` `idx8` | 2 | `battle/ana/result.ana@0x4a60`; `battle/ana/tu_battle.ana@0x20540` | Button prompts: `○ 終了`, `つぎへ` |

## 3. Title, Menus, Intermission, Field, Install, DLC & Credits (11 GIMs, 13 occurrences)

| ID | Size / Fmt | Copies | Archive Path(s) & Offset | Japanese Text / Summary |
|---|---|---:|---|---|
| `g0420` | `512×256` `idx8` | 1 | `pkdata/title.kpd::ti_logo00.ana@0x80` | Boot anti-piracy notice (`ご注意` ... `違法コピーはダメぐま！！！`) |
| `g0421` | `512×256` `idx4` | 1 | `pkdata/title.kpd::ti_logo00.ana@0x20560` | Boot copyright screen (`©上海アリス幻樂団`, `©2006 谷川流…`, `©2008 ヤマグチノボル…` + EN lines) |
| `g0425` | `256×256` `idx8` | 1 | `pkdata/title.kpd::ti_logo01.ana@0x60` | Title menu items: `ダウンロードコンテンツ`, `データインストール`, `オプション`, `つづきから`, `はじめから` (+ `PRESS START BUTTON`) |
| `g0426` | `512×256` `idx8` | 1 | `pkdata/title.kpd::ti_logo01.ana@0x10540` | Main title logo: `ねんどろいど じぇねれ～しょん` (already has `nendoroid generation` ribbon; **kept Japanese per D5** unless official EN logo exists — none exists) |
| `g0230` | `256×256` `idx8` | 1 | `dlc/ana/dlc.ana@0x40` | Core menu atlas (DLC): `ぱーてぃー`, `ば`, `能力`, `装備`, `技`, `受注`, `断念`, `あたっかー`, `ぱふぉーま`, `めん` (note: `@ANA` composes syllable fragments like `めん`+`ば`+`ー`!) |
| `g0385` | `256×256` `idx8` | 2 | `pkdata/menu.kpd::ana/menu.ana@0x60`; `pkdata/shop.kpd::ana/shop.ana@0x60` | Main/Shop menu atlas (variant of `g0230`): `ぱーてぃー`, `みっしょん`, `ば`, `いん`, `能力`, `装備`, `技`, `さぶ`, `受注`, `断念`, `あたっかー`, `ぱふぉーま`, `めん` |
| `g0232` | `256×256` `idx8` | 1 | `im/im_command.ana@0x10540` | Intermission area labels: `ねんどろ学園`, `ねんどろの森`, `ねんどろ洞窟`, `ねんどろ神殿`, `りあるの森`, `ナゾの地下空洞`, `ネガクライ城`, `ネガクライ迷宮` |
| `g0247` | `256×256` `idx8` | 1 | `install/mis.ana@0x10540` | Data Install screen prompts: `つぎへ`, `キャンセル`, `セーブ中です。`, `記録メディアを抜かないでください。`, `セーブが完了しました。` |
| `g0379` | `128×64` `idx8` | 1 | `pkdata/mapcommon.kpd::ana/fd_menu.ana@0x40` | Field HUD action prompts: `しらべる`, `のぼ`, `メニュー`, `おり` (`のぼ`/`おり` composed with `る` via `@ANA`!) |
| `g0380` | `256×256` `idx8` | 1 | `pkdata/mapcommon.kpd::ana/mi_clear.ana@0xc0` | Mission Clear banner (orange & cream): `ミッション クリアー!` |
| `g0418` | `512×64` `idx8` | 2 | `pkdata/staffroll.kpd::2d/en_logo.ana@0x40`; `staffroll/2d/en_logo.ana@0x40` | Credits end logo: chick icon + `ねんどろん` (check in-game: Nendoron brand/studio logo vs text) |

## 4. Encounter, Chapter Banners & Nendoroid Communication Minigames (14 GIMs, 15 occurrences)

| ID | Size / Fmt | Copies | Archive Path(s) & Offset | Japanese Text / Summary |
|---|---|---:|---|---|
| `g0004` | `128×64` `idx4` | 2 | `ana/encount_00.ana@0x40`; `ana/encount_03.ana@0x40` | Encounter transition banner: `ねんどろいど` (above `NENDOROID`) |
| `g0248` | `256×256` `idx8` | 1 | `mapdata/ana/anita_0000.ana@0x80` | Chapter/arc title cards: `学校の噂`, `ゲーム大会`, `宝探し 編`, `ケーキ作り` |
| `g0249` | `512×64` `idx8` | 1 | `mapdata/ana/anita_0000.ana@0x10560` | World/arc banner: `ねんどろわーるど 編` |
| `g0387` | `256×256` `idx8` | 1 | `pkdata/ndch.kpd::2d/amh.ana@0x80` | Look-That-Way minigame result: `ざんねん・・・` (+ `GOOD!`, RPS hands) |
| `g0388` | `256×256` `idx8` | 1 | `pkdata/ndch.kpd::2d/amh.ana@0x10560` | Look-That-Way callouts: `じゃんけん！`, `ぽん`, `あっち`, `あいこで`, `！`, `むいて`, `ほい` |
| `g0389` | `128×64` `idx8` | 1 | `pkdata/ndch.kpd::2d/amh.ana@0x20a40` | Look-That-Way callout fragment: `しょ` (`あいこでしょ！`) |
| `g0390` | `512×256` `idx8` | 1 | `pkdata/ndch.kpd::2d/amh.ana@0x22f20` | Rule popup: `基本ルール` / `あっちむいてホイ` (full rules & button labels) |
| `g0391` | `128×128` `idx8` | 1 | `pkdata/ndch.kpd::2d/hja.ana@0x60` | Expression-guess minigame 4-way prompt: `喜`, `怒`, `哀`, `楽` |
| `g0392` | `512×256` `idx8` | 1 | `pkdata/ndch.kpd::2d/hja.ana@0x4540` | Rule popup: `基本ルール` / `表情当てゲーム` (full rules & button labels) |
| `g0394` | `256×128` `idx8` | 1 | `pkdata/ndch.kpd::2d/htag.ana@0x4560` | Flag-raising minigame callouts: `あかしろ！`, `さげてな` |
| `g0395` | `128×64` `idx8` | 1 | `pkdata/ndch.kpd::2d/htag.ana@0xca40` | Flag-raising callout fragments: `い あ` (composes `あげて`/`さげてない` via `@ANA`) |
| `g0397` | `512×256` `idx8` | 1 | `pkdata/ndch.kpd::2d/htag.ana@0xf840` | Rule popup: `基本ルール` / `はたあげ` (full rules & button labels) |
| `g0399` | `256×256` `idx8` | 1 | `pkdata/ndch.kpd::2d/mg.ana@0x4540` | Minigame timing banners: `おわり！`, `よ～い`, `はじめ` |
| `g0402` | `256×256` `idx8` | 1 | `pkdata/ndch.kpd::2d/nendotti.ana@0x3f60` | Nendoroid Communication mood HUD: `ゴキゲン` (+ `UP`, `DOWN`, hands/arrows) |

> **Important `@ANA` composition note for Phase 6:** Several atlases (`g0020`, `g0230`, `g0379`, `g0385`, `g0388`/`g0389`, `g0394`/`g0395`) store Japanese words split into syllable tiles that `@ANA` animation frames assemble on screen. Read each `.ana`'s UV/sprite table (after `anim_data_off`) before redrawing those tiles!

## 5. ISO & Save PNGs (Outside `DATAPACK.KPD`)
- **verified** (visually inspected all 12 PNGs via contact sheets):
  - `PSP_GAME/ICON0.PNG`, `INSDIR/ICON0.PNG`, `USRDIR/data/save/*_ICON.PNG` (and identical copies in `DATAPACK.KPD :: save/`): Bottom banners are **already in English** (`INSTALL DATA`, `SYSTEM DATA`, `DANCE PREVIEW`, `SCREEN SHOT`). Only the game title logo (`ねんどろいど じぇねれ～しょん` + `nendoroid generation`) is Japanese → **kept Japanese per D5** (no official English logo exists).
  - `PSP_GAME/PIC1.PNG`: Same title logo + `©2012 NBGI` → **kept Japanese per D5**.
  - `INSDIR/PIC1.PNG`, `USRDIR/data/save/*_PIC.PNG`: Art + `©2012 NBGI` only (0 Japanese text).
  - `rom/ULJS00441/PARAM.PBP` (`ICON0.PNG`, `PIC1.PNG`): Same logo.

## 6. Movies (`.pmf`)
- **verified** (`ffprobe` + sampled frames across full duration of all 3 movies):
  - `USRDIR/data/movie/earth.pmf` (5.47 s, 480×272 H.264): 3D intro fly-in, **no text, no voice**.
  - `USRDIR/data/movie/title.pmf` (97.20 s, 480×272 H.264): Opening theme music video. Shows only the game title logo (`ねんどろいど じぇねれ～しょん / nendoroid generation`); **no credits, no subtitles, no spoken dialogue**.
  - `USRDIR/data/movie/ending.pmf` (94.69 s, 480×272 H.264): Ending theme music video. Shows only the game title logo at the very end; **no credits, no subtitles, no spoken dialogue** (actual scrolling credits are rendered in-engine via `staffroll/` `.mwm` text).
  - **Conclusion:** Zero `.pmf` video re-encoding required.
