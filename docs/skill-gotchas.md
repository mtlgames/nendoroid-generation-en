# Skill gotchas

One line each: the reference file it belongs in, then the fact.

- `references/setup.md` (selfcheck): a game that opens on a Yes/No dialog fails `emu.py --selfcheck`: Start does nothing there, and Circle on "No" reopens the same dialog, so the frames match. `--mash-key left` moves the cursor and passes.
- `references/platform-psp.md` (`scripts/gim.py`): docstring line 2 lists `to_rgba(img,data)` but the actual signature is `to_rgba(d, img)` (bytes first, `Img` second); also `1x1` swizzled `idx4` dummy placeholder GIMs raise `IndexError` in `to_rgba` / `roundtrip` because `unswizzle` expects a full 8-row padded block.
