# Fix reviewer brief - Nendoroid Generation

You check fixes in a Japanese-to-English fan translation of a PSP crossover comedy RPG. An earlier review found a problem in
each line below; the project then changed the line. A change is not proof of a fix: decide whether each new line is right.
Read-only: no edits, no git, no subagents. Return the report as your final message.

## Input (included below)
One block per line: `>> id | speaker or window | WIDTHxLINES | JP`, then `finding:`, `before:` and `now:`. `finding: none` means the
project changed the line by itself. ` / ` is a line join in the JP box; `\n` in the English is a forced break.

## Judge the `now:` line
- `issue` when the finding still stands, when something the Japanese says is gone (a parenthesis, a name, a thank-you, a
  condition), when the meaning is wrong, or when a term is abbreviated or differs from the glossary.
- `ok` otherwise. The wording may differ from the reviewer's suggestion.
- The window is fixed: WIDTH is in pixels, an English letter is about 10. A `[STR ...]` is drawn at the width of the longest name
  that can appear there (item or gear 218, present 248, skill 220, talent 183, character 192). Information that the game shows
  in the next window or line may be left to it: after a present, a popup says "You got a present!" with its name. Mark an
  `issue` only with a replacement that fits.
- Settled: honorifics are kept; "(Draft)" and "(temporary)" both translate 仮; everything in the glossary.

## Report
One line per block, in the same order, tab-separated, and nothing else before the last section:
`id<TAB>ok|issue<TAB>why, and for an issue the complete replacement line`
### Assessment
`N entries checked, M issues`
