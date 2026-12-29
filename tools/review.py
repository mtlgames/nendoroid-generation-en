"""Independent codex reviews (decision D8) of translated batches, and of whole chapters for the story pass.

    python -X utf8 tools/review.py batch b062 b063 ...     work/review/bNNN.md from a pairs file (several at once)
    python -X utf8 tools/review.py story 01 02 ...         work/qa/story/reports/NN.md from work/qa/story/chapters/NN_*.txt
    python -X utf8 tools/review.py list FILE...            the Critical and Important findings of finished reports
    python -X utf8 tools/review.py fixes OUT.tsv FILE...   every finding's suggested line as id<TAB>English: read and
                                                           edit it, then batches.py fix OUT.tsv
    python -X utf8 tools/review.py open                    Critical and Important findings of the latest batch reports
                                                           whose line hasn't changed since; exit 1 if there are any.
                                                           docs/review-rulings.tsv (id<TAB>reason) settles the rest

Everything the reviewer needs goes into the prompt, so it runs without tools or file access. Up to 4 run at a time.
"""
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

from paths import ROOT

DOCS = ROOT / "docs"
REVIEW = ROOT / "work/review"
STORY = ROOT / "work/qa/story"
AGENT = "codex"
JOBS = 4


def section(title, text):
    return f"\n\n===== {title} =====\n{text}"


def prompt(brief, body, title):
    parts = ["You have everything you need below. Do not run commands or open files; answer with the report only.\n",
             (DOCS / brief).read_text("utf-8")]
    for name in ("glossary.md", "docs/style-reference.md", "docs/synopsis.md"):
        parts.append(section(name, (ROOT / name).read_text("utf-8")))
    return "".join(parts) + section(title, body)


def run(brief, source, out):
    text = source.read_text("utf-8")
    out.parent.mkdir(parents=True, exist_ok=True)
    done = subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "tools/skill.py"), "review_agent.py", AGENT, "--out", str(out)],
                          input=prompt(brief, text, source.name), text=True, encoding="utf-8", cwd=ROOT, capture_output=True)
    report = out.read_text("utf-8") if out.exists() else ""
    entries = re.search(r"## END - (\d+) entries", text)[1]
    if done.returncode or "Assessment" not in report:
        return f"{source.stem}: FAILED {done.returncode} {done.stderr[-400:]}"
    note = "" if entries in report else f" (does not state N={entries})"
    return f"{source.stem}: {len(findings(report))} Critical/Important, {verdict(report)}{note}"


def verdict(report):
    lines = report.split("Assessment", 1)[-1].strip(" #\n").splitlines()
    return lines[0].strip()[:160] if lines else "?"


def findings(report, levels=("Critical", "Important")):
    """[(severity, line)] of the sections named."""
    out, level = [], None
    for line in report.splitlines():
        if m := re.match(r"#+\s*(Critical|Important|Minor|Assessment|Issues)", line):
            level = m[1]
        elif level in levels and re.search(r"[mlep][0-9a-z]{8}_[0-9a-f]+", line):
            out.append((level, line.strip()))
    return out


def reviewed(pairs):
    """{id: English} as the reviewer saw it."""
    return dict(re.findall(r"^>> (\S+) \|.*\n   (.*)$", pairs, re.M))


def unsettled():
    """Findings nobody has fixed or ruled on, and batches without a report."""
    import batches

    units, any_id, _ = batches.load()
    rulings = {line.split("\t")[0] for line in (DOCS / "review-rulings.tsv").read_text("utf-8").splitlines()}
    out = []
    for source in sorted((ROOT / "work/tl").glob("b???.tsv")):
        report, pairs = REVIEW / f"{source.stem}.md", REVIEW / f"{source.stem}.txt"
        if not report.exists() or "Assessment" not in report.read_text("utf-8"):
            out.append(f"{source.stem}: no finished review")
            continue
        before = reviewed(pairs.read_text("utf-8"))
        for level, line in findings(report.read_text("utf-8")):
            rid = re.search(r"[mlep][0-9a-z]{8}_[0-9a-f]+", line)[0]
            if rid not in rulings and rid in any_id and batches.english(any_id[rid], {}) == before.get(rid):
                out.append(f"{source.stem} [{level}] {line}")
    return out


def main(args):
    command, *names = args or [""]
    if command == "open":
        left = unsettled()
        print("\n".join(left + [f"{len(left)} findings open"]))
        return 1 if left else 0
    if command == "list":
        for name in names:
            with open(name, encoding="utf-8") as f:
                for level, line in findings(f.read()):
                    print(f"[{level}] {line}")
        return 0
    if command == "fixes":
        rows = {}
        for name in names[1:]:
            with open(name, encoding="utf-8") as f:
                for level, line in findings(f.read(), ("Critical", "Important", "Minor")):
                    if m := re.match(r"\W*([mlep][0-9a-z]{8}_[0-9a-f]+)\W+(.*) - (.*)", line):
                        rows[m[1]] = m[3].strip().strip("`").strip()
                        print(f"{level[0]} {m[1]} {m[2][:150]}\n    => {rows[m[1]]}")
                    else:
                        print(f"?? {line}")
        with open(names[0], "w", encoding="utf-8", newline="\n") as f:
            f.writelines(f"{i}\t{en}\n" for i, en in rows.items())
        return 0
    if command == "batch":
        jobs = []
        for b in names:
            pairs = REVIEW / f"{b}.txt"
            subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "tools/batches.py"), "pairs", b, "--out", str(pairs)],
                           check=True, cwd=ROOT, stdout=subprocess.DEVNULL)
            jobs.append(("reviewer-brief.md", pairs, REVIEW / f"{b}.md"))
    elif command == "story":
        jobs = [("story-reviewer-brief.md", p, STORY / f"reports/{p.stem}.md")
                for n in names for p in sorted((STORY / "chapters").glob(f"{n}_*.txt"))]
    else:
        sys.exit(__doc__)
    bad = 0
    with ThreadPoolExecutor(JOBS) as pool:
        for line in pool.map(lambda j: run(*j), jobs):
            print(line, flush=True)
            bad += "FAILED" in line
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
