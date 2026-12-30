# Open bugs

None.

# Fixed

## NG-1 — Installed data and rebuilt archives

**Fixed in phase 7** (`tools/patches.py` `INSTALL`, decision A13). The game redirects `DATAPACK\.KPD` to the installed
copy, which keeps the Japanese disc's offsets. The pattern now matches nothing, so the disc is always read. Verified on
the English build: fresh install, then Options opens with installation ON (`work/qa/en/ni.png`). Checked in
phase 8: New Game after a fresh English install (`tour.py install`), and Options and New Game on a memory stick with
the Japanese install, switched ON in the English game (`tools/debug/old_install.py`, exit 0).

The original report: Keep Data Install off during translation. The plain
disc path works. Installing the original INSDIR data on a fresh marker
stick completes, then returning to Options with installation enabled causes
an alignment exception at PC 0x088042c0. The same actions on the original
ISO open Options normally with ON selected. No user saves were used.

Reproduction in PPSSPPHeadless from the Data Install scene, starting with
a fresh stick, with waits in frames after each tap

    circle:90 circle:90 left:45 circle:1650 circle:110 circle:110 left:60 circle:240 left:80 circle:240

The last tap can stall the emulator. Run under a bounded process-tree
timeout. The recorded runs are in `work/qa/marker/detail/_run/data_install`
and `work/qa/marker/jp/detail/_run/data_install`. The saved file is
`PSP/SAVEDATA/ULJS00441DAT/DATAPACK.KPD` (305,543,824 bytes).

The USRDIR archive moved option.kpd from 0xbb6b000 to 0xbb8b800 in the
stress build. The separate install file is unchanged. Mixed disc and
installed offsets are a hypothesis. Trace the file selection and offsets
during insertion work, keep translated resources consistent on both paths,
and retest Options and New Game with a fresh install and an existing
Japanese install before release.
