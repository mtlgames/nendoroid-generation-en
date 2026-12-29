# Fonts

Every font or glyph sheet the build reads ends up inside the released patch, so its licence must allow that. One row
per file; a font with no known licence doesn't go into a release.

| File | Source (URL, version) | Licence | Redistributable in a patch | Used for | Changes made |
|---|---|---|---|---|---|
| `fonts/MPLUSRounded1c-Bold.ttf`, `fonts/MPLUSRounded1c-ExtraBold.ttf` | https://github.com/google/fonts, `ofl/mplusrounded1c` (copied from our motto-nuga-cel-en repo) | OFL 1.1 (`fonts/MPLUSRounded1c-OFL.txt`) | yes, as rendered glyphs | redrawn menu, battle and card graphics (`tools/letter.py`) | subset to 203 glyphs, Latin letters and symbols (already so in the source repo) |
| `fonts/Fredoka.ttf` | https://github.com/hafontia/Fredoka-One, variable font (copied from our nuga-cel-en repo) | OFL 1.1 (`fonts/Fredoka-OFL.txt`) | yes, as rendered glyphs | chapter arc names and the staff-roll company logo (`tools/gfx_title.py`) | none known |
| the game's own font (`pkdata/font_00.kpd`) | original disc, read at build time | part of the game, not in this repo | only as patch differences | all dialogue and menu text | narrower advances for printable ASCII, no glyph redrawn (`tools/font.py`, `tbl/font_widths.json`) |
