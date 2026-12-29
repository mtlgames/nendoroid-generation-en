"""Independent codex reviews (decision D8) of translated batches, and of whole chapters for the story pass.

    python -X utf8 tools/review.py batch b062 b063 ...     work/review/bNNN.md from a pairs file (several at once)
    python -X utf8 tools/review.py story 01 02 ...         work/qa/story/reports/NN.md from work/qa/story/chapters/NN_*.txt
    python -X utf8 tools/review.py list FILE...            the Critical and Important findings of finished reports
    python -X utf8 tools/review.py fixes OUT.tsv FILE...   every finding's suggested line as id<TAB>English: read and
                                                           edit it, then batches.py fix OUT.tsv
    python -X utf8 tools/review.py verify [ID...]          the reviewer checks every changed line with a finding, and the
                                                           ids named, against the Japanese: work/review/confirmed.tsv
    python -X utf8 tools/review.py open                    Critical and Important findings of the latest batch reports
                                                           whose line is unchanged, or changed without the reviewer's ok
                                                           on its current English; exit 1 if there are any.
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
CONFIRMED = REVIEW / "confirmed.tsv"
STORY = ROOT / "work/qa/story"
ID = re.compile(r"[mlep][0-9a-z]{8}_[0-9a-f]+")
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


def confirmed():
    """{id: (ok or issue, the English it was about, why)}, the latest answer for each line."""
    if not CONFIRMED.exists():
        return {}
    return {row[0]: tuple(row[1:]) for row in (line.split("\t", 3) for line in CONFIRMED.read_text("utf-8").splitlines())}


def state(before, now, answer):
    """What is still open about a line with a finding, "" when it is settled. A changed line is only a claim of a fix."""
    if now == before:
        return "unchanged"
    if not answer or answer[1] != now:
        return "changed, not confirmed by the reviewer (review.py verify)"
    return "" if answer[0] == "ok" else f"the fix was rejected: {answer[2]}"


def batch_findings(any_id):
    """(findings without a ruling as (batch, level, id, line, English before, English now), batches without a report)"""
    import batches

    rulings = {line.split("\t")[0] for line in (DOCS / "review-rulings.tsv").read_text("utf-8").splitlines()}
    out, missing = [], []
    for source in sorted((ROOT / "work/tl").glob("b???.tsv")):
        report, pairs = REVIEW / f"{source.stem}.md", REVIEW / f"{source.stem}.txt"
        if not report.exists() or "Assessment" not in report.read_text("utf-8"):
            missing.append(f"{source.stem}: no finished review")
            continue
        before = reviewed(pairs.read_text("utf-8"))
        for level, line in findings(report.read_text("utf-8")):
            rid = ID.search(line)[0]
            if rid not in rulings and rid in any_id:
                out.append((source.stem, level, rid, line, before.get(rid), batches.english(any_id[rid], {})))
    return out, missing


def unsettled():
    """Findings nobody has settled, and batches without a report."""
    import batches

    found, out = batch_findings(batches.load()[1])
    answers = confirmed()
    for batch, level, rid, line, before, now in found:
        if left := state(before, now, answers.get(rid)):
            out.append(f"{batch} [{level}] {left}: {line}")
    return out


def verify(ids):
    """Ask the reviewer about every changed line that has no ok yet, and about ids."""
    import batches
    import compose

    any_id = batches.load()[1]
    answers = confirmed()
    asked = {rid: (line, before) for _, _, rid, line, before, now in batch_findings(any_id)[0]
             if now != before and state(before, now, answers.get(rid))}
    for rid in ids:
        asked.setdefault(rid, ("none", ""))
    blocks, now = [], {}
    for rid, (line, before) in asked.items():
        u = any_id[rid]
        now[rid] = batches.english(u, {})
        size = "x".join(map(str, compose.box(u.row)))
        blocks.append(f">> {rid} | {compose.speaker(u.row) or u.group} | {size} | {batches.jp_cell(u)}\n"
                      f"finding: {line}\nbefore: {before}\nnow: {now[rid]}")
    if not blocks:
        print("nothing to verify")
        return 0
    source, out = REVIEW / "verify.txt", REVIEW / "verify.md"
    source.write_text("\n\n".join(blocks) + f"\n## END - {len(blocks)} entries\n", encoding="utf-8", newline="\n")
    print(run("verify-reviewer-brief.md", source, out))
    rows = [m.groups() for m in re.finditer(rf"^\W*({ID.pattern})\W*\t\W*(ok|issue)\W*(?:\t(.*))?$", out.read_text("utf-8"), re.M)] \
        if out.exists() else []
    rows = [r for r in rows if r[0] in now]
    with CONFIRMED.open("a", encoding="utf-8", newline="\n") as f:
        f.writelines(f"{rid}\t{answer}\t{now[rid]}\t{note or ''}\n" for rid, answer, note in rows)
    for rid, answer, note in rows:
        if answer == "issue":
            print(f"issue {rid}: {note}\n    now: {now[rid]}")
    lost = sorted(set(now) - {r[0] for r in rows})
    print(f"{len(rows)} of {len(now)} lines answered" + (f", missing {lost}" if lost else ""))
    return 1 if lost or any(r[1] == "issue" for r in rows) else 0


def main(args):
    command, *names = args or [""]
    if command == "open":
        left = unsettled()
        print("\n".join(left + [f"{len(left)} findings open"]))
        return 1 if left else 0
    if command == "verify":
        return verify(names)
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
