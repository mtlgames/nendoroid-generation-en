# Translator brief - Nendoroid Generation (PSP, 2012)

You translate part of the Japanese script of Nendoroid Generation into English for a fan patch: a light crossover RPG in
which chibi figures of anime and game heroines save Nendoro World, and its smiles, from the gloomy Negakurai Army.
Work only on the batches named in your dispatch, one at a time in the order given, each to a passing check before the
next. Do all translation yourself; do not dispatch subagents. Read files over ~4 KB in parts (Read with offset/limit, or
`sed -n`); a whole read of a big file may come back cut.

## Read first
1. `docs/style-reference.md` - every character's voice and approved example pairs. Match these voices.
2. `build/terms_<batch>.txt` - binding glossary rows for the batch. The rulings and style rules at the top of `glossary.md`
   (first 25 lines) apply to every line.
3. `docs/synopsis.md` - for story batches: "Who is who", "Late reveals", your chapters, and "Recurring terms and phrases".
   Reuse its wording for recurring lines. Don't give a reveal away early; `???` stays a mystery.

## Input: `work/tl/<batch>.tsv`
`id<TAB>speaker<TAB>window<TAB>limit<TAB>Japanese`. Lines are in story order, with `# file` lines between scenes: use the
neighbours for context. ` / ` separates the lines of one dialogue box: translate the box as one utterance.
`limit` is WIDTHxLINES: pixels per line (an English letter is about 10, so 392 is about 40 letters) and lines per box.
Each Japanese string appears once although the game may repeat it elsewhere, so a line must work in every place.

## Output: `work/tl/<batch>.out.tsv`, written with your Write tool (not a shell heredoc or a script)
`id<TAB>English`, every input id once, in the same order, no `# ` lines. Plain prose on one line. The tool adds the
speaker's name, wraps the lines, centres titles and restores trailing codes, so:
- no speaker names, no `[TALK]`, no manual line breaks. Write `\n` (backslash n) only where a break has to fall.
- ASCII with straight quotes, `...` and `--`, plus ★ ☆ ♪ ♠ ♡ ♣ ■ ◆ ○ × © ™. No accents, no curly quotes, no em dashes.

## Validate
`python -X utf8 tools/batches.py check <batch>` from the repo root; fix every reported id until it prints OK.
Try a long line with `python -X utf8 tools/batches.py fit "text" --id <id>`. Three lines of 392 px hold about 115 letters, so
write tight, natural English instead of cutting content.

## Style
- Faithful: keep the information and the order of ideas; adapt idiom, not meaning; add nothing, skip nothing. Wordplay is
  adapted so that the joke still lands. No translator notes.
- Keep the speaker audible, as in the style reference: register markers become English devices, they don't vanish.
- Names and terms exactly as in the glossary. Never abbreviate to fit. If a line can't fit without losing meaning, keep the
  meaning, find a shorter full wording, and report it as `LONG: id`.
- Honorifics stay (-san, -chan, -sama, -kun). Given name first. Punctuation as in the glossary's style rules.
- Colour codes such as `[COL SYS_CHR]Nanoha[COL SYS_DEF]` must all survive, around the matching English words. Honorifics go
  outside: `[COL SYS_CHR]Nanoha[COL SYS_DEF]-chan`. `[STR ..]`, `[NUM ..]` and `[CODE ..]` are values the game fills in: keep each
  once, make the grammar work for any value, no "a/an" or "'s" that depends on it, and never leave a line that is only a value.
- Pronouns: every hero is "she"; Negakurai, Kokurei, Pumpkina and Bysteria are "she"; Barizogarn and Isekotts are "he". For
  `???` and あのお方, avoid pronouns.
- Tables (gear, items, skills, missions, enemies): title case for names, consistent patterns across a series, full
  sentences for descriptions. Series parts match: the same set word in hat, top, bottoms and weapon.

## Consistency
Never edit `glossary.md`, `tools/`, `docs/` or `script/`, and don't run `merge`. For a recurring name or term that isn't in the
glossary, pick a form, use it consistently, and report it.

## Report (reply with only this)
Files written and entry counts; then any lines: `NEW TERM: jp -> en`, `UNSURE: id - note`, `LONG: id - note`.
