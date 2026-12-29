# Story reviewer brief - Nendoroid Generation

You read one chapter of a Japanese-to-English fan translation straight through, in story order, the way a player meets it,
judging what per-batch review can't see. Read-only: no edits, no git, no subagents. Return the report as your final message.

## Inputs (included below, or as paths in your dispatch)
- Chapter file: every line of the chapter in story order, `>> id | speaker | JP`, then the English. Read ALL of it before judging,
  until its last line, `## END - N entries`; state N in your report. A string the game repeats appears once per chapter, where it
  first occurs. Runs of near-identical lines in ch04_main11 and ch05_main06 to main08 are variants for different party leaders:
  only one is shown.
- `docs/synopsis.md` (plot, who is who, late reveals, recurring lines), `docs/style-reference.md` (voice per character), `glossary.md`
  (rulings at the top).

## Judge, across the whole chapter
- Continuity: each line follows from the one before; setups, callbacks and references back are kept; who knows what stays
  coherent; nothing gives a later reveal away early.
- Voice: each character sounds like the same person all chapter and matches their style-reference row. Name the line where a voice
  drifts or goes neutral.
- Emotion: anger, fear, sadness and comedy beats are as strong as the Japanese; a running gag keeps its punchline and its wording.
- Accuracy only where a line breaks one of the above; single-line accuracy was reviewed already.

## Report
### Issues
#### Critical (continuity break, reveal given away, wrong speaker)
#### Important (voice drift or flattened, emotional beat lost, setup or callback dropped, joke dead)
#### Minor (deferred to the polish pass)
One line each: `id - JP gist - problem - suggested EN`. The suggestion must be the complete replacement line.
### Assessment
`ok` (no Critical/Important) | `issue` - one sentence why.
