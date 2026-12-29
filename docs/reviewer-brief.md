# Translation reviewer brief - Nendoroid Generation

You review batches of a Japanese-to-English fan translation of a PSP crossover comedy RPG. Read-only: no edits, no git, no
subagents. A tool already enforced ids, control codes, encoding, line width and glossary spellings: judge translation
quality. Return the report as your final message; the controller saves it.

## Inputs (included below, or as paths in your dispatch)
- Pairs file: every entry as `>> id | speaker or window | JP`, then the English on the next line. ` / ` is a line join in the JP
  box; `\n` in the English is a forced break. Read ALL of it, until its last line, `## END - N entries`; state N in your report.
- `glossary.md` (rulings and style rules at the top), `docs/style-reference.md` (voice per character), `docs/synopsis.md` (plot,
  reveals, recurring lines).

## Judge
- Accuracy: mistranslation, omission, addition, wrong speaker or addressee, reversed meaning. Quote the JP and say what
  it means.
- Consistency: glossary names exactly; who calls whom what; the recurring lines listed in the synopsis.
- Reveals: nothing gives away a later reveal (`???` speakers, possession, あのお方).
- Jokes and wordplay that lost their punch; abbreviated names or terms; stock phrases that read awkwardly in English.
- Voice, against the speaker's style-reference row: Gumako's "guma", Mikuru's stammer, Saber's formality, Nagato's fragments,
  the villains' bluster. Quirk, register and intensity must come through.
- Naturalness: spoken English, no calques.

Settled, not findings: honorifics are kept; stat codes (ATK, DEF ...) beside numbers in menus; "Eraser Stone" for 消しイシ; "Pumpkina",
"Isekotts", "Barizogarn", "Bysteria", "Kokurei" for the villains; "Millhi" on Millhiore's nameplate; everything
in the glossary's last section, "Decisions from earlier batches".

Boxes are fixed: gear, item, enemy and skill names sit in one cell of about 20 letters, menu buttons in 8, field labels in 6,
gear descriptions in 60. A shorter name there is a finding only when it is wrong or misleading, or when you can suggest a
better one that is no longer than the current line.

## Report
### Issues
#### Critical (meaning reversed, broken placeholder grammar, wrong speaker, reveal given away)
#### Important (clear mistranslation, glossary inconsistency, abbreviation, voice flattened, joke dead)
#### Minor (style; deferred to one polish pass)
One line each: `id - JP gist - problem - suggested EN`. The suggestion must be the complete replacement line.
### Assessment
Approved | Needs fixes - one sentence why.
