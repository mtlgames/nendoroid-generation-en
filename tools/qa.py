"""Phase 8 check: the built disc boots, every text was shown in the game, centred text is centred, and every contact sheet
of the tours has a visual-QA verdict that still holds for this build. Exit 1 when any part fails.

    python -X utf8 tools/qa.py          the whole check
    python -X utf8 tools/qa.py init     after a tour: write build/strings.tsv and take the sheets into the manifest

The tours are tools/debug/tour.py and tools/debug/talk_tour.py; docs/re/debug-leads.md 7 has the whole round.
"""
import subprocess
import sys
from pathlib import Path

from paths import BUILD, ROOT
from skill import require

sys.path.insert(0, str(ROOT / "tools/debug"))
import stage  # noqa: E402

TOUR = ROOT / "work/qa/tour"
STRINGS, EXPORT = ROOT / "build/strings.tsv", ROOT / "build/text.tsv"
MANIFEST, VERDICTS = ROOT / "work/qa/manifest.tsv", ROOT / "work/qa/verdicts"
UNSHOWN = ROOT / "docs/text_unshown.tsv"
# Text the original centres: shot, inside of its box (x, y, w, h), text colour. The rest of the box is a gradient.
WHITE = "255,255,255"
CENTRED = (
    ("requirements/*_caution.png", "86,108,308,42"),
    ("dance_end/*_message0.png", "60,122,360,30"),
    ("dance_play/*_pause.png", "176,96,130,76"),
    ("shop_sell/*_part0_sure.png", "86,100,308,50"),
    ("companion/*_sure.png", "86,100,308,40"),
)


def skill(script, *args):
    print(f"--- {script}", flush=True)
    return subprocess.run([sys.executable, "-X", "utf8", str(Path(require()) / script), *map(str, args)],
                          cwd=ROOT).returncode


def tool(script, *args):
    print(f"--- {script}", flush=True)
    return subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "tools" / script), *args], cwd=ROOT).returncode


def tables():
    """build/strings.tsv (id, "address" as tours log it) and build/text.tsv (id, English) of this build's script."""
    rows = {r["id"]: r["en"] for r in stage.script() if r["en"]}
    STRINGS.write_text("".join(f"{i}\t{stage.key(en):08x}\n" for i, en in rows.items()), "utf-8")
    EXPORT.write_text("id\ten\n" + "".join(f"{i}\t{en!r}\n" for i, en in rows.items()), "utf-8")


def centred(shot, box):
    """inkbox.py on the one screenshot this pattern names."""
    found = sorted(TOUR.glob(shot))
    if len(found) != 1:
        print(f"{shot}: {len(found)} screenshots, not 1")
        return 1
    return skill("inkbox.py", found[0], box, "--ink", WHITE, "--tol", "3")


def init():
    tables()
    return skill("qa_gate.py", "init", MANIFEST, TOUR, "--glob", "sheet*.png", "--build", BUILD,
                 "--text-src", "script/**", "--export", EXPORT, "--cover", TOUR, "--strings", STRINGS,
                 "--ignore", "docs/**", "work/**", "tests/**", "*.md", ".*/**", "tools/debug/**", "tools/qa.py")


def main():
    if sys.argv[1:] == ["init"]:
        return init()
    tables()
    failed = {
        "smoke": tool("smoke.py"),
        "text coverage": skill("textcover.py", TOUR, STRINGS, "--waive", UNSHOWN),
        "centred text": max([centred(shot, box) for shot, box in CENTRED]),
        "visual verdicts": skill("qa_gate.py", "check", MANIFEST, VERDICTS),
    }
    bad = [name for name, code in failed.items() if code]
    print("phase 8:", f"FAILED: {', '.join(bad)}" if bad else "OK")
    return int(bool(bad))


if __name__ == "__main__":
    sys.exit(main())
