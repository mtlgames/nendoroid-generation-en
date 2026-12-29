# Polish list

Phase 7 needs every box here ticked. Reviewers' Minor findings and small layout work go in this file.

## Engine and layout (found with the draft build, `tools/draft.py`)
- [ ] Tab labels (`command`, `option` windows: main menu, party, shop, options): the game centres them by counting 16 px
  per character, so English slides off the left edge ("Voice Volume" starts at x -16). Centre them by drawn width.
  `docs/boxes.tsv` already assumes this.
- [ ] Header buttons: "Back" (33 px) touches the next icon at x 430. Move the icons or the label a few pixels.
- [ ] Two-line place names (`area`): the dark band behind the name covers only the first line. Make it two lines high.
- [ ] Dance setup panel: a two-line song title runs over the rule above "High Score". The original does this too.
- [ ] Song titles: "Generation Edit." is dropped from Love-Colored Master Spark and Maiden's Capriccio in the song list
  and save details because it doesn't fit; the credits keep it. Put it back if the list gets a third line or scrolls.
- [ ] 13 executable strings are longer than their slot (episode titles, character names in saves). Relocate them.
