r"""Translation batches (docs/translator-brief.md): split untranslated text, check translator output, merge it back.

    python -X utf8 tools/batches.py split [--size 3500]    work/tl/bNNN.tsv and build/terms_bNNN.txt for untranslated JP
    python -X utf8 tools/batches.py check [bNNN ...] [--overflow-out FILE]   a batch's output; with no batch, all
                                                           English in script/. FILE: only the lines over their box
    python -X utf8 tools/batches.py merge bNNN ... [--overwrite]   check, then write the English into script/
    python -X utf8 tools/batches.py fix FILE [--dry]       review fixes, id<TAB>English rows from any batches
    python -X utf8 tools/batches.py retag                  rewrite the [TALK ..] tags after a change in tbl/speakers.tsv
    python -X utf8 tools/batches.py lint                   whole script: check, and every line has English
    python -X utf8 tools/batches.py pairs bNNN ... --out FILE   reviewer pairs file
    python -X utf8 tools/batches.py chapters [--out work/qa/story/chapters]   one story-pass file per chapter
    python -X utf8 tools/batches.py fit "text" --id ID | --box GROUP   the lines as the game shows them, with widths
    python -X utf8 tools/batches.py terms                  names in 2+ batches missing from glossary.md

This is the skill's assets/batches.py refitted to units: repeated source strings are one entry, and tools/compose.py
adds the speaker tag, the pixel wrap and the trailing codes. Batch TSV: id, speaker, form, limit, JP, with `# ` scene
lines between. Output: work/tl/bNNN.out.tsv, id<TAB>English, every id once, same order. `\n` is a forced line break.
"""
import json
import re
import sys
from collections import Counter

import compose
import windows
from paths import ROOT

TL = ROOT / "work/tl"
GLOSSARY = ROOT / "glossary.md"
MAX_ENTRIES = 150
JAPANESE = re.compile(r"[぀-ヿ一-鿿]")
PRINTF = re.compile(r"%[-+ 0#]*\d*(?:\.\d+)?[cdiouxXeEfgGs]")
HONORIFICS = {"さん": "-san", "ちゃん": "-chan", "様": "-sama", "くん": "-kun", "殿": "-dono"}
# Story-pass chapters: name, then globs under script/. Tables (items, menus, gear) are reviewed per batch instead.
MAIN = "disc/pkdata/script/main_scenario/"
SUB = "disc/pkdata/script/sub_mission/"
CHAPTERS = [
    ("Chapter 1 school rumors", MAIN + "ch00_*"),
    ("Chapter 2 forest games", MAIN + "ch01_*"),
    ("Chapter 3 cave treasure", MAIN + "ch02_*"),
    ("Chapter 4 cake", MAIN + "ch03_*"),
    ("Chapter 5a Nendoro World", MAIN + "ch04_*_main0[0-3].*"),
    ("Chapter 5b Nendoro World", MAIN + "ch04_*_main0[4-6].*"),
    ("Chapter 5c Nendoro World", MAIN + "ch04_*_main0[7-9].*"),
    ("Chapter 5d Nendoro World", MAIN + "ch04_*_main1*"),
    ("Chapter 6a Real World", MAIN + "ch05_*_main0[0-4].*"),
    ("Chapter 6b Real World", MAIN + "ch05_*_main0[5-7].*"),
    ("Chapter 6c finale", MAIN + "ch05_*_main08.*"),
    ("Hub and cavern", "disc/pkdata/script/normal/*"),
    ("Side missions 1", SUB + "submission[0-2]*"),
    ("Side missions 2", SUB + "submission[3-4]*"),
    ("Side missions 3", SUB + "submission[5-6]*"),
    ("DLC missions", "dlc/dlc[01]*"),
    ("Room talk and battle quotes", "disc/pkdata/ndch.kpd.json disc/msg.json"),
]
TALK_TABLES = ("ndchdialog", "battlechara")


class Unit:
    """All rows that share one source string and window."""
    def __init__(self, row, path):
        self.row, self.path, self.twins, self.id = row, path, [], row["id"]
        self.en = row["en"]
        self.group = windows.group(row)
        self.scene = row["source"].split("::")[-1]


def load():
    """(units by canonical id, id -> unit for every row, [(path, raw rows)])"""
    files = list(compose.blocks())
    units, known, any_id = {}, {}, {}
    for path, rows in files:
        for row in compose.reading_order(rows):
            if not row["jp"] or compose.skip(row):
                continue
            key = compose.unit(row)
            if key not in known:
                known[key] = units[row["id"]] = Unit(row, path)
            known[key].twins.append(row)
            any_id[row["id"]] = known[key]
    return units, any_id, files


def write_file(path, rows):
    path.write_text(json.dumps(rows, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")


def kind(char):
    if "぀" <= char <= "ゟ":
        return "hiragana"
    if "゠" <= char <= "ヿ":
        return "katakana"
    if "一" <= char <= "鿿" or char == "々":
        return "kanji"
    return "other"


def has_term(jp, term):
    """term occurs as a whole kana or kanji run: ミン isn't in タイミング."""
    if term not in jp:
        return False
    for m in re.finditer(re.escape(term), jp):
        a, b = m.start(), m.end()
        if term == "なのは" and a and kind(jp[a - 1]) == kind("要"):
            continue  # 重要なのは is grammar, not Nanoha
        if (a == 0 or kind(jp[a - 1]) != kind(term[0])) and (b == len(jp) or kind(jp[b]) != kind(term[-1])):
            return True
    return False


def glossary():
    """[(JP forms, EN forms, avoid forms)] from every | JP | EN | max | notes | Avoid | table."""
    rows = []
    for line in GLOSSARY.read_text("utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not line.startswith("|") or len(cells) < 2 or cells[0] in ("JP", "") or not set(cells[0]) - set("-: "):
            continue
        avoid = [x.strip() for x in re.split(r"[/,]", cells[4]) if x.strip()] if len(cells) > 4 else []
        rows.append(([x.strip() for x in cells[0].split(" / ")], [x.strip() for x in cells[1].split(" / ")], avoid))
    return rows


def used_terms(jp, terms):
    """Glossary rows named in jp; a term inside a longer matched one (凛 in 遠坂凛) is left to the longer row."""
    hits = [(j, ens, avoid) for jps, ens, avoid in terms for j in jps if has_term(jp, j)]
    for j, ens, avoid in hits:
        rest = jp
        for other, _, _ in hits:
            if j in other and j != other:
                rest = rest.replace(other, "\0")
        if has_term(rest, j):
            yield j, ens, avoid


# Lines that leave a variable out on purpose. The room speech has two lines; its unfinished Japanese ran to three, over the
# balloon's edge, and the popup right after it (mb2cffb7d_30) names the present.
LEFT_OUT = {"me491a92c_c0": Counter(["[STR present1]"])}


def codes(text):
    """Control codes that must survive: everything but the speaker tag and the trailing [PAGE]."""
    text = compose.TALK.sub("", text)
    text = text[:compose.TAIL.search(text).start()]
    return Counter(compose.TOKEN.findall(text))


def shown(row, stored):
    text = stored[len(compose.tag(row)):]
    return text[:compose.TAIL.search(text).start()].lstrip("\n").split("\n")


def width_problems(row, stored):
    wide, high = compose.box(row)
    built = compose.printed(row, stored)  # a save detail is measured with its values in it
    lines = shown(row, stored if built is None else built)
    out = [f"{compose.width(x)} px over the {wide} px line: {x!r}" for x in map(str.rstrip, lines) if compose.width(x) > wide]
    bar = compose.limits()["help"][0]
    if compose.in_help_bar(row) and compose.width("".join(lines)) > max(bar, wide):
        out.append(f"{compose.width(''.join(lines))} px over the {bar} px help bar, which joins the lines")
    if len(lines) > high:
        out.append(f"{len(lines)} lines, the box holds {high}")
    if row["max"] and row["offset"] - 0xa0 in compose.PINNED and len(stored.encode()) > row["max"]:
        out.append(f"{len(stored.encode())} bytes over the {row['max']} byte slot")
    return out


def problems(row, stored, terms):
    """Every rule, on one stored English string."""
    jp = compose.TALK.sub("", row["jp"])
    if not stored.startswith(compose.tag(row)):
        return [f"speaker tag is not {compose.tag(row)}"]
    text = stored[len(compose.tag(row)):]
    plain = re.sub(r"\[(?:STR|NUM|CODE) [^\]]*\]", "\0", text)  # drawn values: \0 keeps the blanks beside them honest
    plain = compose.TOKEN.sub("", plain)
    if not text.strip():
        return ["empty English"]
    out = []
    if JAPANESE.search(plain):
        out.append("Japanese left in the English")
    if bad := sorted({c for c in plain if c not in "\n\0" and c not in compose.widths() and not JAPANESE.match(c)}):
        out.append(f"characters the font lacks {bad}")
    if re.search(r"\\u[0-9a-fA-F]{4}|\t", text):
        out.append("escape sequence or tab in the English")
    if compose.bare(text) and not compose.bare(compose.body(row)):
        out.append("only a variable left: the game hangs on this (docs/re/text.md)")
    prose = plain.replace(" \n", "\n") if compose.in_help_bar(row) else plain
    if compose.follows_help(row):
        if not prose.startswith("  "):
            out.append("needs two leading blanks: it is drawn right after the skill's help")
        prose = prose[2:]
    if not compose.CENTRED.match(compose.body_raw(row)) and not compose.bare(text.strip(" ")) and re.search(r"  |(?:^|\n) | (?:\n|$)", prose.strip("\n")):
        out.append("stray blank (double, leading or trailing)")
    if codes(row["jp"]) - LEFT_OUT.get(row["id"], Counter()) != codes(stored):
        out.append(f"control codes differ: JP {dict(codes(row['jp']))} EN {dict(codes(stored))}")
    if (want := PRINTF.findall(row["jp"])) != (have := PRINTF.findall(stored)) and want:
        out.append(f"printf conversions differ: JP {want} EN {have}")
    if re.search(r"\[NUM [^\]]*\](st|nd|rd|th)\b", text):
        out.append('ordinal suffix after a variable (write "No. [NUM ..]")')
    jp_plain = compose.TOKEN.sub("", jp).replace("\n", "")
    flat = " ".join(plain.split())
    for term, ens, avoid in used_terms(jp_plain, terms):
        if not any(e.lower() in flat.lower() for e in ens):
            out.append(f"glossary: {term} -> {' / '.join(ens)}")
        out += [f"glossary Avoid: {a}" for a in avoid if re.search(rf"\b{re.escape(a)}\b", flat)]
    return out + honorific_problems(jp_plain, flat, terms) + width_problems(row, stored)


def honorific_problems(jp_plain, flat, terms):
    """Names that lost their own honorific: another name's suffix in the same line doesn't count. Both texts without tags."""
    names = {j: ens for jps, ens, _ in terms for j in jps}
    longest = "|".join(map(re.escape, sorted(names, key=len, reverse=True)))
    out = []
    for name, form in dict.fromkeys(re.findall(f"({longest})({'|'.join(HONORIFICS)})", jp_plain)):
        wanted = [en + HONORIFICS[form] for en in names[name]]
        if name + form not in names and not any(w.lower() in flat.lower() for w in wanted):
            out.append(f"honorific {name}{form} needs {' / '.join(wanted)}")
    return out


def read_tsv(path):
    return [line.split("\t") for line in path.read_text("utf-8").splitlines() if line.strip() and not line.startswith("# ")]


def existing():
    return sorted(TL.glob("b[0-9][0-9][0-9].tsv"))


def category(unit):
    """Batches never mix these."""
    name = unit.path.relative_to(compose.SCRIPT).as_posix()
    if m := re.search(r"main_scenario/(ch\d\d)", name):
        return m[1]
    for part in ("/normal/", "sub_mission", "dlc/"):
        if part in name:
            return part
    table = unit.scene.rsplit("/", 1)[-1]
    if "staffroll" in table:
        return "credits"
    if any(t in table for t in TALK_TABLES):
        return "quotes"
    if "_exp_" in table:
        return "help"
    if unit.group in ("gear", "effect", "firmware", "save-value"):
        return unit.group
    return "table"


def jp_cell(unit):
    joiner = " / " if compose.box(unit.row)[1] > 1 and unit.row["speaker"] else "\\n"
    return compose.body(unit.row).replace("\n", joiner)


def listing(units_):
    """TSV rows with a scene line at each change of script member."""
    out, scene = [], None
    for u in units_:
        if u.scene != scene:
            scene = u.scene
            out.append(f"# {scene}")
        wide, high = compose.box(u.row)
        out.append(f"{u.id}\t{compose.speaker(u.row)}\t{u.group}\t{wide}x{high}\t{jp_cell(u)}")
    return out


def split(size):
    units, _, _ = load()
    TL.mkdir(parents=True, exist_ok=True)
    (ROOT / "build").mkdir(exist_ok=True)
    taken = {r[0] for p in existing() for r in read_tsv(p)}
    n = max((int(p.stem[1:]) for p in existing()), default=0)
    groups = {}
    for u in units.values():
        if not u.en and u.id not in taken:
            groups.setdefault(category(u), []).append(u)
    batches = []
    for members in groups.values():
        total = sum(len(compose.body(u.row)) for u in members)
        parts = max(-(-total // size), -(-len(members) // MAX_ENTRIES))
        share, cur, done = total / parts, [], 0
        for u in members:
            cur.append(u)
            done += len(compose.body(u.row))
            if done >= share * (len([b for b in batches if b[0] in members]) + 1) or len(cur) >= MAX_ENTRIES:
                batches.append(cur)
                cur = []
        if cur:
            batches.append(cur)
    terms = glossary()
    for batch in batches:
        n += 1
        name = f"b{n:03d}"
        (TL / f"{name}.tsv").write_text("\n".join(listing(batch)) + "\n", encoding="utf-8", newline="\n")
        used = {}
        for u in batch:
            for j, ens, avoid in used_terms(compose.TOKEN.sub("", compose.body(u.row)), terms):
                used[j] = " / ".join(ens) + (f"\tnever: {', '.join(avoid)}" if avoid else "")
        (ROOT / f"build/terms_{name}.txt").write_text(
            "".join(f"{j}\t{e}\n" for j, e in used.items()) or "(no glossary terms in this batch)\n",
            encoding="utf-8", newline="\n")
        print(name, len(batch), "entries", category(batch[0]), batch[0].scene)
    print(f"{len(batches)} new batches in {TL}, {len(taken)} ids already batched")


def read_out(batch):
    path = TL / f"{batch}.out.tsv"
    return [(r[0], "\t".join(r[1:])) for r in read_tsv(path)] if path.exists() else []


def check_rows(rows, any_id, terms):
    """(problems, {canonical id: stored English}, rows over their box)"""
    bad, new, over = [], {}, []
    for rid, text in rows:
        if rid not in any_id:
            bad.append(f"{rid}: unknown id")
            continue
        u = any_id[rid]
        stored = compose.build(u.row, text)
        new[u.id] = stored
        bad += [f"{rid}: {p}" + ("" if "px over" in p else f": {text!r}") for p in problems(u.row, stored, terms)]
        if w := width_problems(u.row, stored):
            over.append(f"{rid}\t{'x'.join(map(str, compose.box(u.row)))}\t{'; '.join(w)}\t{jp_cell(u)}\t{text}\n")
    return bad, new, over


def check_batch(batch, any_id, terms):
    want = [r[0] for r in read_tsv(TL / f"{batch}.tsv")]
    rows = read_out(batch)
    got = [r[0] for r in rows]
    bad, new, over = check_rows(rows, any_id, terms)
    if got != want:
        twice = sorted(i for i, c in Counter(got).items() if c > 1)
        bad.insert(0, f"ids differ: missing {sorted(set(want) - set(got))[:8]} extra {sorted(set(got) - set(want))[:8]} "
                      f"duplicate {twice[:8]} (order must match too)")
    return bad, new, over


def merge(new, units, files, overwrite):
    if not overwrite and (lost := [i for i, en in new.items() if units[i].en and units[i].en != en]):
        sys.exit(f"{len(lost)} lines already hold other English, e.g. {lost[:5]}: pass --overwrite if that is meant")
    target = {id(row): en for i, en in new.items() for row in units[i].twins}
    changed = 0
    for path, rows in files:
        touched = [r for r in rows if id(r) in target and r["en"] != target[id(r)]]
        for r in touched:
            r["en"], r["status"] = target[id(r)], "done"
        if touched:
            write_file(path, rows)
        changed += len(touched)
    print(f"merged: {len(new)} lines, {changed} rows changed")


def speaker_problems(names, units, terms):
    """Nameplates ({Japanese: English}) wider than their place, or named differently in the glossary or a name list."""
    out, wide = [], compose.limits()["speaker"][0]
    known = {j: ens for jps, ens, _ in terms for j in jps}
    lists = {}
    for u in units.values():
        if u.group in ("target", "party", "member", "value") and u.en:
            lists.setdefault(u.row["jp"], []).append(u)
    for jp, en in names.items():
        if compose.width(en) > wide:
            out.append(f"nameplate {en}: {compose.width(en)} px over the {wide} px place")
        if jp in known and en.lower() not in (e.lower() for e in known[jp]):
            out.append(f"nameplate {en}: glossary has {jp} -> {' / '.join(known[jp])}")
        out += [f"nameplate {en}: {u.id} calls {jp} {u.en}" for u in lists.get(jp, []) if u.en != en]
    return out


def retag(units, files):
    """Put the tag of the speaker table on every translated line."""
    new = {u.id: compose.tag(u.row) + compose.TALK.sub("", u.en, count=1)
           for u in units.values() if u.en and compose.tag(u.row) and not u.en.startswith(compose.tag(u.row))}
    merge(new, units, files, True)
    return 0


def check_all(units, terms, strict):
    bad = speaker_problems(compose.speakers(), units, terms)
    for u in units.values():
        if u.en:
            bad += [f"{u.id}: {p}: {u.en!r}" for p in problems(u.row, u.en, terms)]
            bad += [f"{t['id']}: differs from its twin {u.id}" for t in u.twins if t["en"] != u.en]
        elif strict:
            bad.append(f"{u.id}: no English: {u.row['jp'][:40]!r}")
    print(f"{len(units)} lines, {sum(bool(u.en) for u in units.values())} translated, {len(bad)} problems")
    print("\n".join(bad[:200]))
    for rid, (wide, _, why) in compose.UNVERIFIED.items():
        print(f"unverified width: {rid} is allowed {wide} px: {why}")
    return 1 if bad else 0


def english(u, new):
    stored = new.get(u.id) or u.en
    return compose.plain(u.row, stored) if stored else ""


def pairs(names, out, units, any_id):
    text, scene, count = [], None, 0
    new = {}
    for b in names:
        rows = read_out(b)
        for rid, line in rows:
            u = any_id[rid]
            if not u.en:
                new[u.id] = compose.build(u.row, line)
        for rid, *_ in read_tsv(TL / f"{b}.tsv"):
            u = any_id[rid]
            if u.scene != scene:
                scene = u.scene
                text.append(f"## {scene}")
            text.append(f">> {rid} | {compose.speaker(u.row) or u.group} | {jp_cell(u)}\n   {english(u, new)}")
            count += 1
    text.append(f"## END - {count} entries")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(text) + "\n", encoding="utf-8", newline="\n")
    print(f"{count} entries to {out}")
    return 0


def chapters(out, any_id):
    """`>> id | speaker | JP` / EN in story order, each line once per chapter."""
    out.mkdir(parents=True, exist_ok=True)
    placed, written = set(), set()
    for n, (name, globs) in enumerate(CHAPTERS, 1):
        text, scene, seen = [], None, set()
        for g in globs.split():
            for path in sorted(compose.SCRIPT.glob(g)):
                for row in compose.reading_order(json.loads(path.read_text("utf-8"))):
                    u = any_id.get(row["id"])
                    if not u or u.id in seen or path.name in ("msg.json", "ndch.kpd.json") and category(u) != "quotes":
                        continue
                    seen.add(u.id)
                    here = row["source"].split("::")[-1]
                    if here != scene:
                        scene = here
                        text.append(f"## {scene}")
                    text.append(f">> {u.id} | {compose.speaker(u.row) or u.group} | {jp_cell(u)}\n   {english(u, {})}")
        path = out / f"{n:02d}_{re.sub(r'[^a-z0-9]+', '_', name.lower())}.txt"
        path.write_text("\n".join(text) + f"\n## END - {len(seen)} entries\n", encoding="utf-8", newline="\n")
        placed |= seen
        written.add(path.name)
        print(f"{path.name}: {len(seen)}")
    for old in out.glob("*.txt"):
        if old.name not in written:
            old.unlink()
    lost = sorted({u.id for u in any_id.values() if u.row["source"].endswith(".lbn")} - placed)
    if lost:
        print(f"{len(lost)} dialogue lines in no chapter: {lost[:8]}")
    return 1 if lost else 0


def fit(text, box, key, any_id):
    if key:
        row = any_id[key].row
        stored = compose.build(row, text)
        lines, bad = shown(row, stored), problems(row, stored, glossary())
        wide, high = compose.box(row)
    else:
        wide, high = compose.limits()[box]
        lines = [x for part in text.replace("\\n", "\n").split("\n") for x in compose.wrap(part, wide).split("\n")]
        bad = ["too long"] if len(lines) > high or any(compose.width(x) > wide for x in lines) else []
    for line in lines:
        print(f"{compose.width(line):5}  {line}")
    print(f"limit {wide} px x {high} lines: " + ("; ".join(bad) or "OK"))
    return 1 if bad else 0


def terms_missing():
    known = {j for jps, _, _ in glossary() for j in jps}
    seen = {}
    for p in existing():
        jp = "\n".join(r[-1] for r in read_tsv(p))
        found = {t.strip("・") for t in re.findall(r"[ァ-ヺ][ァ-ヺー・]{2,}", jp)}
        found |= {a or b for a, b in re.findall(r"『([^』\n]{1,12})』|「([^」。、！？…\n]{1,12})」", jp)}
        for t in found - known:
            seen.setdefault(t, set()).add(p.stem)
    for t, b in sorted(seen.items(), key=lambda x: (-len(x[1]), x[0])):
        if len(b) > 1:
            print(f"{t}\t{len(b)} batches\t{' '.join(sorted(b)[:6])}")
    return 0


def opt(args, flag, default=None):
    if flag not in args:
        return default
    i = args.index(flag)
    value = args[i + 1]
    del args[i:i + 2]
    return value


def main(argv):
    if not argv or "-h" in argv or "--help" in argv:
        print(__doc__)
        return 0 if argv else 2
    cmd, args = argv[0], list(argv[1:])
    if cmd == "split":
        return split(int(opt(args, "--size", 3500)))
    if cmd == "terms":
        return terms_missing()
    units, any_id, files = load()
    if cmd == "fit":
        box, key = opt(args, "--box"), opt(args, "--id")
        return fit(" ".join(args), box, key, any_id)
    if cmd == "retag":
        return retag(units, files)
    if cmd == "chapters":
        return chapters(ROOT / opt(args, "--out", "work/qa/story/chapters"), any_id)
    if cmd == "pairs":
        return pairs(args, ROOT / opt(args, "--out"), units, any_id)
    terms = glossary()
    if cmd == "fix":
        dry = "--dry" in args
        name = next(a for a in args if a != "--dry")
        bad, new, _ = check_rows([(r[0], "\t".join(r[1:])) for r in read_tsv(ROOT / name)], any_id, terms)
        print(f"{name}: " + ("OK" if not bad else f"{len(bad)} problems"))
        print("".join(f"  {b}\n" for b in bad), end="")
        if not bad and not dry:
            merge(new, units, files, True)
        return 1 if bad else 0
    overwrite, over = "--overwrite" in args, opt(args, "--overflow-out")
    names = [a for a in args if a != "--overwrite"]
    if cmd == "lint" or cmd == "check" and not names:
        return check_all(units, terms, cmd == "lint")
    if cmd not in ("check", "merge") or not names:
        sys.exit(__doc__)
    failed, wide, good = 0, [], {}
    for batch in names:
        bad, new, long = check_batch(batch, any_id, terms)
        wide += long
        failed += bool(bad)
        print(f"{batch}: " + ("OK" if not bad else f"{len(bad)} problems"))
        print("".join(f"  {b}\n" for b in bad), end="")
        if not bad:
            good.update(new)
    if over:
        (ROOT / over).write_text("".join(wide), encoding="utf-8", newline="\n")
        print(f"{len(wide)} lines over their box to {over}")
    if cmd == "merge" and good:
        merge(good, units, files, overwrite)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
