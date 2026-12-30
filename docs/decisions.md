# Decisions

The user's rulings on scope, style and trade-offs, newest last. Read before asking the user anything; if a later
decision replaces one, mark the old one "replaced by D<n>" instead of deleting it. Binding term spellings live in
`glossary.md`; this file holds the why.

D1-D9 are the owner's standing answers, given with the unattended run on 2026-12-30.

| # | Date | Question | Options offered | Decision and reason |
|---|---|---|---|---|
| D1 | 2026-12-30 | Honorifics and name order | keep (-san), drop; JP or Western order | Keep honorifics; Western name order (given name first). |
| D2 | 2026-12-30 | Romanization source for names | official art, earlier patch, Hepburn | Official English names where they exist, else an earlier fan patch, else Hepburn without macrons. |
| D3 | 2026-12-30 | Credits | stay Japanese, translate | English. |
| D4 | 2026-12-30 | Abbreviations | engine work first (default), abbreviate | Skill default: full names and terms; engine work before shortening. |
| D5 | 2026-12-30 | Graphics text left in Japanese | none (default), list | Translate all of it (titles, menus, banners, cards). Leave the original Japanese logo only if it has no official English version. |
| D6 | 2026-12-30 | Specs and plans | need approval, pre-approved | Pre-approved: keep going through every checkpoint without asking. |
| D7 | 2026-12-30 | Existing saves | user supplies, none | None provided; build the debug tool as usual. |
| D8 | 2026-12-30 | Review agent | claude, codex, opencode, antigravity | codex, for every independent review. |
| D9 | 2026-12-30 | Publishing | - | Commit and push to main. Never `gh release create`, never change the repo's visibility; the run ends at a built and verified release zip. |
| D10 | 2026-12-31 | Publishing v1.0 | - | The owner asked to publish: repo made public, release v1.0 created. D9 still holds for later releases: each needs the owner's word. |

Made by the agent during phase 6 under D6 (pre-approved, sensible defaults). The owner can overrule any of them.

| # | Date | Question | Options | Decision and reason |
|---|---|---|---|---|
| A1 | 2026-12-30 | Text wider than its box | shorten, narrower letter spacing, smaller size | The game's font keeps its shapes but gets tighter advances (`tools/font.py`). Staff-roll lines that are still too wide use the roll's own smaller sizes (`tools/credits.py`), so no credit is shortened. |
| A2 | 2026-12-30 | Stat names on narrow panels | full words, codes | Codes only on the cramped stat panels beside a number (ATK, DEF and the others in the glossary's "Stats" table), full words in every sentence. D4 asks for full terms, so this is listed under "Waiting on the user". |
| A3 | 2026-12-30 | Gear effect grades (S, M, L) | letters, words, signs | Plus and minus signs: "Accuracy ++", "Slash Resist -". Words don't fit the cell. |
| A4 | 2026-12-30 | Song titles in the song list and save details | drop part, abbreviate | "Generation Edit." is dropped there; the credits keep it. Phase 7 puts it back if the list gets more room. Phase 7: it is back in the song list, on a second line that the layout hook squeezes. |
| A5 | 2026-12-30 | Repeated source strings | translate each copy, share | Equal strings in the same kind of window share one translation (6,768 units). |
| A6 | 2026-12-30 | Help texts of two lines | two lines, one | Written as one row of at most 592 px, because the menu bar draws the lines end to end. |
| A7 | 2026-12-30 | Title logo (g0426) and Nendoroid brand logo (g0004) | redraw, keep | Kept. D5 covers the title logo; the other is the official mark and already reads NENDOROID. |
| A8 | 2026-12-30 | リタイア, 装備 | retire / give up; equipment / gear | "Give up" and "Gear". |
| A9 | 2026-12-30 | Portrait nameplates too long for their place | shorten names, smaller text | Text size 1.1x instead of 1.2x and the centre moved 4 px inwards (`tools/patches.py`), so every name stays whole. |
| A10 | 2026-12-30 | キャラクタースキル | Character Skill, Talent | "Talent": the longest talent doesn't fit beside "Character Skill", and the game's own files call it talent. |
| A11 | 2026-12-30 | People with a different name in battle than in talk | either name | One name each: Road Warrior, Lieutenant Colonel, Chinese Dress Girl, Japanese Chef, Young Lady. `batches.py lint` compares them. |
| A13 | 2026-12-30 | Data Install with a rebuilt disc (NG-1) | ignore the installed copy, ship an English copy, leave the crash | The game ignores the installed copy and reads the disc. An English install copy would put about 300 MB of re-encrypted game data in the patch. Installing still works but no longer shortens loading; listed under "Waiting on the user". |
| A12 | 2026-12-30 | Room speech marked as a draft by the developers (`me491a92c_c0`) | keep the variable, keep "as always" | Three lines run over the balloon, so the present's name is left to the popup that follows. The draft note stays. |

Made by the agent during phase 8 under D6.

| # | Date | Question | Options | Decision and reason |
|---|---|---|---|---|
| A14 | 2026-12-31 | Long gear names on the equipment page | shorten the names, squeeze them | Squeezed into their cell by the layout hook (at most to 0.66 on the member page, where the cell is 108 px). Every name stays whole, as with A9. |
| A15 | 2026-12-31 | "※参加メンバー(...)" after a union skill's help | "* With ...", "(With ...)" | "(With A, B and C)": it follows the help on the same scrolling line, where an asterisk reads like a footnote. |
| A16 | 2026-12-31 | Strings the tours can't log (`docs/text_unshown.tsv`) | drop, waive | Waived with a reason each: the PSP's own save panel and home menu, rows that are only a variable, the developers' "Chapter N Title" table, and one room heading no flag brings up. |
| A17 | 2026-12-31 | Place names wider than their one-line band | two lines, shorten, squeeze | One line, squeezed by the layout hook to no less than 0.6. On two lines they stuck out above and below the band; the original has one line. |
| A18 | 2026-12-31 | Floors of the Mysterious Cavern (地下N階) | "Underground Level N", "BN" | "B10", as floors are numbered in buildings: "Mysterious Cavern Underground Level 100" could only be shown very small. |
| A19 | 2026-12-31 | サブミッション | "Sub-Mission", "Sub Mission" | "Sub Mission", as the redrawn heading beside "Main Mission" has it. |
