"""Where the translate-retro-game skill lives. Only the QA and review tools need it: the build and the check don't, so a
fresh clone runs them without the plugin. Importing this module never fails; `require()` does, when the skill is absent.

    from skill import require, lazy
    SCRIPTS = require()     # inside the function that runs a skill script
    psp = lazy("psp")       # a skill module, imported the first time one of its names is used

`python tools/skill.py` prints the folder. `python tools/skill.py qa_gate.py check ...` runs a skill script:
docs/status.json checks use it, since "$SKILL/..." is no real variable and cmd.exe expands neither it nor $(...).
Env TRANSLATE_SKILL overrides the default (a non-plugin install).
"""
import importlib, os, subprocess, sys

SKILL = os.environ.get("TRANSLATE_SKILL") or os.path.expanduser(
    "~/.claude/plugins/marketplaces/retro-translation/skills/translate-retro-game")
SCRIPTS = os.path.join(SKILL, "scripts")
try:  # a harness may start a check with a dead stdin handle: redirected subprocess calls then die with WinError 6
    os.fstat(0)
except OSError:
    os.dup2(os.open(os.devnull, os.O_RDONLY), 0)


def require():
    """The skill's scripts folder, put on the module path; exits when the skill isn't installed."""
    if not os.path.isfile(os.path.join(SKILL, "SKILL.md")):
        sys.exit(f"translate-retro-game skill not found at {SKILL}: install the plugin, or set TRANSLATE_SKILL to its folder")
    if SCRIPTS not in sys.path:
        sys.path.append(SCRIPTS)  # append: a skill script must not shadow a repo module of the same name
    return SCRIPTS


class lazy:
    def __init__(self, name):
        self._name = name

    def __getattr__(self, attribute):
        require()
        return getattr(importlib.import_module(self._name), attribute)


if __name__ == "__main__":
    if sys.argv[1:]:
        sys.exit(subprocess.run([sys.executable, "-X", "utf8", os.path.join(require(), sys.argv[1]), *sys.argv[2:]]).returncode)
    require()
    print(SKILL.replace("\\", "/"))
