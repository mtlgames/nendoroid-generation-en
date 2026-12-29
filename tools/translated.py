"""Phase 6 check: every line in English and inside its box, every review finding settled, a current story-pass verdict for
each chapter, and every texture of the graphics survey redrawn or kept on purpose. Exit 1 when any part fails.

    python -X utf8 tools/translated.py
"""
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

from paths import ROOT

STORY = "work/qa/story"
PARTS = {
    "script": ["tools/batches.py", "lint"],
    "reviews": ["tools/review.py", "open"],
    "story pass": ["tools/skill.py", "qa_gate.py", "check", f"{STORY}/manifest.tsv", f"{STORY}/verdicts"],
    "graphics": ["tools/gfx.py", "check"],
}


def run(command):
    return subprocess.run([sys.executable, "-X", "utf8", *command], cwd=ROOT, stdin=subprocess.DEVNULL,
                          capture_output=True, text=True, encoding="utf-8", errors="replace")


def stale_chapters():
    """Chapter files that no longer hold the script's text: their verdicts are about older lines."""
    import tempfile
    from pathlib import Path

    with tempfile.TemporaryDirectory() as folder:
        made = run(["tools/batches.py", "chapters", "--out", folder])
        if made.returncode:
            return [made.stdout + made.stderr]
        new = {p.name: p.read_bytes() for p in Path(folder).glob("*.txt")}
    old = {p.name: p.read_bytes() for p in (ROOT / STORY / "chapters").glob("*.txt")}
    return sorted(n for n in old.keys() | new.keys() if old.get(n) != new.get(n))


if __name__ == "__main__":
    with ThreadPoolExecutor(5) as pool:
        stale = pool.submit(stale_chapters)
        done = {name: pool.submit(run, command) for name, command in PARTS.items()}
    failed = False
    for name, job in done.items():
        p = job.result()
        out = (p.stdout + p.stderr).strip()
        print(f"== {name}: {'ok' if p.returncode == 0 else f'FAIL ({p.returncode})'}\n" + "\n".join(out.splitlines()[-15:]))
        failed |= p.returncode != 0
    if stale.result():
        print("== chapters changed since the story pass: FAIL\n" + "\n".join(stale.result()))
        failed = True
    sys.exit(int(failed))
