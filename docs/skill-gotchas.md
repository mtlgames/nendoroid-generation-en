# Skill gotchas

One line each: the reference file it belongs in, then the fact.

- `references/setup.md` (selfcheck): a game that opens on a Yes/No dialog fails `emu.py --selfcheck`: Start does nothing there, and Circle on "No" reopens the same dialog, so the frames match. `--mash-key left` moves the cursor and passes.
