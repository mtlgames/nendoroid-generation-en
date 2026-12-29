# Graphics brief - Nendoroid Generation (PSP)

You redraw Japanese text drawn as graphics (cards, labels, banners) in English for a fan patch. Work only on the group
named in your dispatch. Do all the drawing yourself; do not dispatch subagents.

## Read first
1. `work/gfx/<group>.txt`: your textures, what each one says, and what the English must say.
2. The docstrings of `tools/gfx.py`, `tools/letter.py` and `tools/ana.py`, and the pilot `tools/gfx_cards.py` (g0078) with
   `gfx/cards.rects.tsv`. Copy the pilot's approach; don't invent another one.
3. `glossary.md` for every term (grep it; it is long). A term that is on a menu too must read the same there: grep
   `script/` for the Japanese and look at `en`.

Read long files in parts (`sed -n`); a whole-file read of a big file comes back as a stub. Run everything from the repo
root as `python -X utf8 ...`. Edit source files only with the file-edit tool, never `sed -i` or a `.replace()` script.

## You may write only
- `tools/gfx_<group>.py` (one function per texture, `main()` draws them all), `gfx/<group>.rects.tsv`,
  `gfx/<group>.ana.tsv`, and scratch pictures under `work/gfx/scratch/<group>/`.
- Not `tools/gfx.py`, `letter.py`, `ana.py`, the pilot, `glossary.md` or another group's files. Don't build, don't run an
  emulator, don't commit. If you need a change to shared code, say so in your report.

## How a texture gets on the screen
- `python -X utf8 tools/gfx.py ana gNNNN` lists the sprites cut from a texture and writes `work/gfx/ana/gNNNN.png` with the
  rectangles drawn on it (4x). Look at that picture first. Some Japanese words are put together from several sprites
  (めん + ば + ー). Coordinates on the screen: origin in the centre, x to the right, y UP; `centre` is the sprite's middle.
- Simple case: the English fits the rectangle of the Japanese. Draw it there, in the same place, no sprite edit.
- Otherwise edit the sprites in `gfx/<group>.ana.tsv`: point one sprite at a larger rectangle that holds the whole English
  word, move its centre so the word starts (or is centred) where the Japanese did, and `hide` the sprites left over.
  The texture keeps its size, so use the space the Japanese pieces free. Never draw over anything another sprite shows:
  after your edits, every pixel you use must belong to your own sprites only.
- A centre near (0, 0) means a parent places the sprite; the move works the same.
- Every sprite with the same rectangle changes with one row. If two places need different moves, add the `px,py` column.

## Style
- Full words, no abbreviations: a smaller size, `xscale`, or Fredoka with `wdth=75` before anything shorter. If it still doesn't
  fit, report the shortest wording you would accept.
- Match the original: letter height, colours or gradient (sample them from the original's pixels), outline widths and
  colours, glow or shadow, lean. One style per label class. Prefer `extrabold`; `fredoka` for very tight labels.
- Small labels (under 12 px) must still be readable at 1x: compare a 1x crop, not only the zoom.
- Remove all of the Japanese, its outline and glow included. On artwork, rebuild the background (`fill_rows`, `fill_cols`, or
  copy a clean part); on a transparent atlas, `clear`.

## Check every texture
- `python -X utf8 tools/gfx.py draw <group>` then `python -X utf8 tools/gfx.py check gNNNN ...` exits 0 for all of yours.
- Look at it beside the original, and read every letter:
  `python -X utf8 tools/skill.py sheet.py work/gfx/orig/gNNNN.png work/gfx/out/gNNNN.png --cols 1 --div 1 --zoom 2 --max 2 --out work/gfx/scratch/<group>/gNNNN.png`
  Crop and zoom to 4 where letters are small. Nothing of the Japanese left, no neighbour cut, nothing cropped at the edge
  of a sprite rectangle (outline and shadow included).

## Report (your final message)
Textures done; textures not done and why; the English of each label; sprite edits made and which screen to check them on;
new terms (`JP<TAB>EN`); shared-code changes you need.
