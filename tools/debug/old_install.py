"""NG-1 on an old stick: Data Install with the original disc, then Options and New Game of the English disc on that stick.

    python -X utf8 tools/debug/old_install.py      shots in work/qa/old_install/; exit 1 when the English game stops

The fresh install with the English disc is tour.py's `install` job.
"""
import shutil
import sys

import warp
from stage import ROOT, Stage, psp

from paths import BUILD, ROM

OUT = ROOT / "work/qa/old_install"
STICK = OUT / "stick"


class OnStick(Stage):
    """A stage whose memory stick stays when it ends."""

    def __init__(self, iso, name):
        self.out = OUT / name
        self.loaded, self.room, self.shots, self.expected, self.also = {}, {}, [], [], []
        self.logging = False
        self.run = psp.Run(psp.find_emu(None), str(iso), str(self.out), memstick=str(STICK))
        self.run.ws.s.settimeout(25)

    def __exit__(self, *error):
        self.run.close()


def install():
    with OnStick(ROM, "original") as s:
        warp.boot_to_title_menu(s.run)
        s.play("right:35 right:35 circle:220 circle:90 circle:90 left:30 circle:90")
        for i in range(12):
            s.wait(200)
        s.shot("installed")
        s.play("circle:110 circle:300 circle:300")
        s.shot("after")
        s.play("left:60 circle:240")
        s.shot("options")
        s.play("down:20 down:20 down:20 down:20 left:80")
        s.shot("on")
        s.play("cross:300 circle:300")
        s.shot("left")


def english():
    with OnStick(BUILD, "english") as s:
        def in_phase(name):
            return warp.top_phase(s.run) == warp.phase_ptr(s.run, name)

        # logos and movie, then PRESS START: the title menu opens on Continue
        s.play("400 start:400 start:400 start:600 start:550 start:200")
        s.shot("title")
        s.play("right:35 circle:220")
        s.shot("options")
        # the setting comes up OFF after a boot: switch it on, which takes the installed copy into use
        s.play("down:20 down:20 down:20 down:20 left:240")
        s.shot("on")
        leave = "cross:300 circle:400"  # "save the system data?" Yes
        s.play(f"circle:150 {leave}")
        s.shot("back")
        s.play("circle:240")
        s.shot("options_again")
        options = in_phase("option")
        s.play(leave)
        s.play("left:35 left:35")
        s.shot("new_game_entry")
        s.play("circle:700")
        talk = in_phase("talk")
        for i in range(4):
            s.shot(f"newgame{i}")
            s.play("circle:60 circle:60")
        print("Options:", options, " opening talk:", talk)
        return options and talk


if __name__ == "__main__":
    if "--keep" not in sys.argv:  # --keep: the stick of the last run
        shutil.rmtree(OUT, ignore_errors=True)
        OUT.mkdir(parents=True)
        install()
    shutil.rmtree(OUT / "english", ignore_errors=True)
    archives = [p for p in STICK.rglob("DATAPACK.KPD") if p.stat().st_size > 100_000_000]
    print("installed:", *archives)
    alive = bool(archives) and english()
    print("English disc on that stick:", "runs" if alive else "FAILED")
    sys.exit(not alive)
