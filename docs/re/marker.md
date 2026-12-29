# Marker build and window measurements

Run `python -X utf8 tools/marker.py --check` from the root. The diagnostic image
is `build/marker/marker.iso`. Keep it separate from the identity build and use a
fresh PPSSPP memory stick. **Leave Data Install off** until NG-1 in
[bugs.md](../bugs.md) is fixed. This check uses the existing PSP skill,
pyeboot, Pillow for the timed room bubble, and the installed local originals.

## Verified in the build

1. Verify the base hash and script sources, then rebuild the MWMS index
   and payload, and splice the Lua constants with new lengths. The empty
   shop entry continues to alias offset zero. Reparse the changed chunks.
2. Update aligned file offsets and directory extents inside out. Directory
   records still describe their TOC subtrees. Node data offsets are relative
   to the start of the archive payload and file offsets to the parent
   directory's data. Reopen every changed member through the rebuilt TOCs.
3. Use the original byte caps in the executable, retain printf sequences
   and update the title lengths in the SFO and PBP. Sign the executable
   and compare its decoded bytes to the intended ELF. Read the changed ISO
   files back. The optional packs go in `build/marker/ULJS00441/`.
4. Cold boot the signed image, regenerate the 30 warp scenes, then take
   detail shots using actual button presses. Load metadata comes from a
   new save made on this build. The normal warp scenes that use the edited
   Japanese save still show the old save's title. The DLC route copies
   the modified sidecars to the temporary stick and opens the list.
5. Check printable ASCII, spaces, short and long pages in the dialogue
   viewer. Require fresh, nonblank window shots and run the skill's
   `boxes.py` on the complete export. The shots are regenerated locally
   under `work/qa/marker/`. The gate does not OCR the contents.

## Reading the markers

`ids.tsv` in that directory maps each short tag to its full script ID,
member, layouts and injected string. Look up the tag in this build's file
as the numbers depend on the installed packs. Narrow fields omit the
brackets and the smallest use a lowercase i plus two digits in base 36.
Room speech uses parentheses because the renderer consumes bracketed
commands. Without its final newline and [PAGE], a greeting could disappear.
The text `[TALK]` with no argument occurs in narration, in addition to
`[TALK ]`. Keep both forms. Speaker text is independently visible.

With the eleven packs, 21,072 rows have markers. The 233 exclusions are
one empty record, a numeric ruler, two Test records, 24 label placeholders,
seven dummy records, a coordinator instruction and 197 placeholder lines
that specify a story period and mood. See `marker.excluded`. Keep them
traceable in the source inventory. If one appears in play, reclassify it.
Graphics such as the chapter card, button art and role badges are separate
from text. See [graphics.md](graphics.md).

## Applying the budgets

[boxes.tsv](../boxes.tsv) stores maximum line advances, then the proof
path and a note starting with the line count. Read all layouts from
`windows.groups(row)`, including secondary uses. `text.tsv` records
26,335 uses with the sidecars. The speaker group applies to the name
inside TALK, separately from the body. A line with multiple destinations
must fit the tightest one. For the game font use raw FTLO units before
the scale in the note. For example, a 592-unit help line draws about
444 pixels at 0.75 scale. The 320-unit portrait budget reserves the
fourth row's Circle prompt on every line. The 392-unit lower box
starts at x40. Use explicit line breaks. The original mission and dance
panels let overlong text run into adjacent fields.

Keep the native proportional font. In the torture shots 20 Ws occupy
320 px, I is visibly narrower, and [CODE SYS_CC] and [CODE SYS_CP]
give © and ℗. No replacement font or license is needed. The PSP firmware
dialog and savedata text use their own fonts. Apply their screen-pixel and
byte limits independently. Compare long names again after translation.

The measured budgets include safety margins. The original Japanese can
exceed them, for example 190 units for the longest party name against
184 in the battle HUD, or 258 against 178 in mission descriptions.
Some layouts scale text or hold narrower subfields. Do not use Japanese
length as an English limit. Use full names and adjust the layout or font
if needed. The marker checker tests the replacements, which consume the
available width instead of expanding game variables. The English lint
still needs to expand variables with the widest translated values, keep
codes and check line and page counts. A shot proves a representative
window, not every caller, story branch, menu state or hardware font.
In particular verify inferred reuse of generic modal, choice, credits
and system fields during the English tour. The XMB title is checked as
file data and shares a title budget with the PSP savedata display.
