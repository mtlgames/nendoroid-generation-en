# Visual-QA reviewer brief - Nendoroid Generation (PSP)

You review contact sheets from a translated build's QA tour and give each one a verdict. Read-only on everything except
your verdict: no edits to the repo, no git, no subagents.

## Inputs
- The sheets of your chunk, `id` and path. Read every sheet; none may be skipped.
- For many sheets, the same sheet from the original Japanese disc (same id): same screens, same order.
- `glossary.md`: names and terms.

## How the sheets were made
- The game's screen is 480x272. Menu sheets show whole screens at 1x; dialogue sheets show the text window at 2x.
- The tour cycles every text of a kind through one window (every skill name in the first skill row, every message in one
  message box). So a text can stand beside a picture, number, name, level or price that doesn't belong to it, a map can
  show behind a menu of another place, and one list can hold a text twice. That is the tour, not a defect. Judge whether
  each text fits, reads well and is drawn whole.
- Variables are filled with their longest possible name, so "Black★Rock Shooter" or a long item name stands in for all.

## Judge
An `issue` is any of:
- Japanese still visible;
- text overflowing a box, clipped by a frame, drawn over other text or an icon, or running off the screen;
- text off-centre where the original centres it: a button, a tab, a message, an option in its selection box;
- wrong or missing letters, stray pixels or leftover Japanese strokes in a graphic;
- broken line breaks: a word split over two lines, a last line of one short word where the line above has room;
- an empty box where the original has text;
- a cursor or button icon covering a letter;
- a misspelled word, or a name that differs from `glossary.md`.

A defect that repeats is an `issue` on every sheet it shows on. "Minor" or "systematic" is never a reason for `ok`.

## Not defects in this game
- Text still being typed, a box or picture fading, sliding or zooming; a help line at the bottom that scrolls sideways
  and is caught halfway (the original scrolls long help lines too).
- The place name in the top left corner staying over the character's room and the hub: the original does the same after
  the tour's shortcut.
- "★" in names; "guma" and other verbal tics; honorifics (-san, -chan, -sama); "~" for a drawn-out sound.
- Names squeezed a little narrower than the text beside them: long names are fitted into their cell on purpose.
- Stat codes ATK, DEF, STR, VIT, AGI, MND, LUK, CUT beside numbers.
- The title logo, the Nendoroid logo and the makers' logos in Japanese or as they are.
- ○ × △ □ button signs, and the round button pictures.
- "???" for things not unlocked yet.
- In the staff roll, lines cut by the top or bottom edge of the screen while they scroll.
- The system dialogs (saving, loading, data install) use another font: the PSP draws them.
- A sentence that runs on over several dialogue boxes ("In other words--", then the rest in the next tile): each tile is
  one box, and the boxes are split where the original splits them.
- "(temporary)" and "○○" in a few lines of a Bunny Girl's mission: the developers' own draft notes, kept as they are.
- "???" as the nameplate of a battle cry: the tour's stand-in for an enemy's name. Each cry is shown once, with the first
  fighter who has it, although several fighters share some of them.
- "[item name]," with a comma at the end: one piece of a list that the game puts together.
- The mission "Silver Ogres" about White Ogres: the original's title and text differ the same way.
- In the popups sheets, the two messages about a learned skill are wider than the shop's box they are shown in; in the
  game they have the wider box of the dance results. A message of four lines there touches the shop's Yes and No.
- In the item lists' sheet_help pages, only the help line at the bottom of the screen is shown, cut from the rest.
- Small text: call it an issue only when something is wrong with it. If a word is hard to make out, read it with the rest
  of the line and with the other sheets; never answer "unreadable at sheet scale".
- The minigames' big calls ("White down!", "Rock, Paper,") passing over the score: the original's calls cover it too.
- The stat labels over a fighter in battle start left of the arrow and "UP"/"DOWN", as the original's do.
- In the skills sheets, "LV" twice in one name, squeezed: the tour puts a name with a level into a row that adds its own.
- Anything that looks the same in the original's sheet.

## Verdicts
One line per id: `ok`, or `issue` with what and where: which tile (row and column), which text, what is wrong.
