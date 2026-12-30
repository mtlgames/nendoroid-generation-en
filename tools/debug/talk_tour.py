"""Show every unique script line in the game's own talk window and check it was drawn whole.

    talk_tour.py [--iso ISO] [--out work/qa/tour/talk] [--jobs 5] [--only ID,ID] [--limit N]

The script call decides the window, not the tag, so there are two start states: the new game's first line (portrait
window, [TALK_L and [TALK_R lines) and the first line on the map after the arc card (lower window, all others). Both are
stopped in ConvertUtf8ToUtf16 (docs/re/debug-leads.md 5). Each batch loads its state, puts its lines in place of that
line, joined with [PAGE], and turns the pages with Circle. After each shot the end of the ink in every text row is
compared with the width the font gives it, so a missed page, a cut line or a wrong glyph fails here before anybody looks
at a sheet. Variables hold the longest name they can draw. Shots go to OUT/<batch>/<script id>_p<page>.png and
OUT/shown.tsv lists them; the sheets of text-box crops go to OUT/sheet_*.png. Exit 1 when a line has no good shot.
"""
import argparse
import re
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import warp
from stage import ROOT, STATES, UTF8, Stage, key, psp, script

import compose
import windows
from paths import BUILD

READY = {"portrait": STATES / "talk_portrait.ppst", "lower": STATES / "talk_lower.ppst"}
# First glyph x, top of the first row, rows, and the x the search for ink starts from.
AREA = {"portrait": (80, 22, 4, 470), "lower": (40, 196, 3, 470)}
CURSOR = {"portrait": 402, "lower": 436}  # the page cursor stands right of this x on the last row
PITCH = 18
ROOM = 1900  # bytes of text one batch can hold: the renderer's ring slot is 2048
BATCH = 14


def lines():
    """[(id, window, text to show)] one per unique English text, tags kept, variables filled with their widest name."""
    seen, out = set(), []
    for r in script():
        quote = windows.group(r) == "battle-quote"  # a battle speaks through the lower window, with the fighter's name
        if not (quote or r["source"].endswith(".lbn")) or r["en"] in seen or windows.group(r) == "choice":
            continue
        seen.add(r["en"])
        text = (f"[TALK {fighter(r)}]" if quote else "") + fill(r["en"])
        out.append((r["id"], "portrait" if text.startswith(("[TALK_L", "[TALK_R")) else "lower", text))
    return out


def fighter(row):
    """Who says a battle quote: the number in the file's name, where Gumako is 10 and the five after her come one later
    than in the character table. "???" for enemies, nothing for the battle's own messages."""
    m = re.search(r"battlechara_0(\d)\d{3}(\d{3})_", row["source"])
    if not m:
        return ""
    if m[1] != "0":
        return "???"
    n = int(m[2])
    names = {r["message"]: r["en"] for r in script() if r["source"].endswith("/msg_character_00.mwm")}
    return names[15 if n == 10 else n - 1 if 10 < n < 16 else n]


def fill(text):
    def value(m):
        name = compose.variable(m[0])
        if m[0].startswith("[STR") and name in compose.NAMES:
            return max((line for table, numbers in compose.NAMES[name] for n, jp, en in compose.tables()[table]
                        if numbers is None or n in numbers for line in (en or jp).split("\n")), key=compose.width)
        return "9" * compose.DIGITS.get(name, 3)

    return re.sub(r"\[(?:STR|NUM) [^\]]*\]", value, text)


def pages(text):
    """The window's pages: the talk tag of the string applies to all of them."""
    m = compose.TALK.match(text)
    tag, body = (m[0], text[m.end():]) if m else ("[TALK ]", text)
    return [tag + p.strip("\n") for p in re.split(r"\[PAGE\]", body) if p.strip()]


def make_ready(iso, window):
    """Stop the game at the conversion of the first line that uses this window."""
    state = None if window == "portrait" else STATES / "chapter_card_ch1.ppst"
    with Stage(iso, STATES / f"_run/talk_{window}", state=state, log=False) as s:
        run = s.run
        if not state:
            warp.boot_to_title_menu(run)
            warp.tap(run, "left", 30)
        run.ws.call("cpu.breakpoint.add", address=UTF8, enabled=True)
        run.press({"circle"} if not state else set())
        target = run.base + round((run.frame() + 1200) * psp.FRAME_US)
        while True:
            st = run.ws.call("cpu.status")
            if st["pc"] == UTF8 and st["stepping"]:
                break
            if st["us"] >= target - 100:
                raise RuntimeError(f"the first line of the {window} window never came")
            if st["stepping"]:
                run.ws.call("cpu.runUntilTime", us=target)
            run.wait_stop(target)
        run.ws.call("cpu.breakpoint.remove", address=UTF8)
        run.press(set())
        s.save(READY[window])


def ink(image, window):
    """Per text row, {x: glyph pixels in that column}: white or coloured pixels with the dark outline beside them."""
    x0, y0, count, right = AREA[window]
    px = image.load()
    out = []
    for i in range(count):
        columns = {}
        for x in range(x0, CURSOR[window] if i == count - 1 else right):
            hits = 0
            for y in range(y0 + PITCH * i + 2, y0 + PITCH * i + 16):
                p = px[x, y]
                if max(p) > 185 and (min(p) > 185 or min(p) < 60) and any(
                        max(px[min(x + d, 479), y]) < 95 for d in (1, 2)):
                    hits += 1
            if hits:
                columns[x] = hits
        out.append(columns)
    return out


def fault(path, page, window):
    """What is wrong with the shot of one page, or None."""
    from PIL import Image

    rows = compose.TALK.sub("", page, count=1).split("\n")
    want = [compose.width(line) for line in rows]
    with Image.open(path) as im:
        got = ink(im.convert("RGB"), window)
    x0 = AREA[window][0]
    if len(want) > len(got):
        return f"{len(want)} rows in a window of {len(got)}"
    for i, columns in enumerate(got):
        end = x0 + want[i] if i < len(want) else x0
        dots = compose.width(rows[i]) - compose.width(rows[i].rstrip(".")) if i < len(want) else 0  # too faint to count on
        if i < len(want) and rows[i].strip(". ") and not any(end - dots - 14 <= x <= end + 2 for x in columns):
            return f"row {i + 1} stops before x {end}"
        # A letter has a stroke of 7 pixels; the map behind the window gives short runs only.
        if past := [x for x, n in columns.items() if x > end + 3 and n >= 7]:
            return f"row {i + 1} has a letter at x {past[0]}, after its end at {end}"
    return None


def show(job):
    """draw() with one more try; a batch that fails twice is a fault on each of its lines."""
    for attempt in range(2):
        try:
            return draw(job)
        except Exception as error:  # the emulator's socket, a full machine: the next try has a new emulator
            trouble = f"{type(error).__name__}: {error}"
    return [(i, n, str(Path(job[1]) / f"b{job[2]:03d}"), trouble) for i, n, _ in job[4]]


def draw(job):
    """Draw one batch. Returns [(id, page, path, fault)]."""
    iso, out, number, window, batch = job
    result = []
    with Stage(iso, Path(out) / f"b{number:03d}", state=READY[window], log=False) as s:
        run = s.run
        for _ in range(20):  # on a busy machine the reply can come before the CPU shows the loaded state
            if run.ws.call("cpu.status")["pc"] == UTF8:
                break
            time.sleep(0.2)
            s.load(READY[window])
        else:
            raise RuntimeError(f"batch {number}: the {window} state did not load")
        a0 = run.ws.call("cpu.getAllRegs")["categories"][0]["uintValues"][4]
        slot = s.word(a0 + 0x6940) & 3
        scratch = a0 + 0x4940 + (((slot + 2) & 3) << 11)
        s.write(scratch, "[PAGE]".join(p for _, _, p in batch).encode() + b"\0")
        run.ws.call("cpu.setReg", name="a1", value=scratch)
        s.wait(45)
        for script_id, n, page in batch:
            if len(compose.TOKEN.sub("", page)) > 14:
                s.tap("circle", 12)  # finishes the typing; on a short line, already typed, it would turn the page
            else:
                s.wait(40)
            path = run.shot(f"{script_id}_p{n}.png")
            bad = fault(path, page, window)
            for _ in range(7):  # the press came before the typing began: let it type
                if not bad:
                    break
                s.wait(35)
                path = run.shot(f"{script_id}_p{n}.png")
                bad = fault(path, page, window)
            result.append((script_id, n, path, bad))
            s.tap("circle", 16)
    return result


def batches(items):
    out = []
    for window in READY:
        cur, size = [], 0
        for script_id, w, text in items:
            if w != window:
                continue
            for n, page in enumerate(pages(text)):
                length = len(page.encode()) + 6
                if cur and (len(cur) == BATCH or size + length > ROOM):
                    out.append((window, cur))
                    cur, size = [], 0
                cur.append((script_id, n, page))
                size += length
        if cur:
            out.append((window, cur))
    return out


CROP = {"portrait": dict(crop=(36, 0, 412, 112), cols=2, rows=8, zoom=2),
        "lower": dict(crop=(0, 174, 480, 98), cols=2, rows=9, zoom=2)}


def sheets(out):
    """Text-box crops at 2x of every line in shown.tsv: sheet_<window>_NNN.png."""
    from tour import sheet

    window = {i: w for i, w, _ in lines()}
    files = {w: [] for w in READY}
    for row in (out / "shown.tsv").read_text("utf-8").splitlines():
        script_id, _, path, _ = row.split("\t")
        files[window[script_id]].append(out / path)
    for old in out.glob("sheet_*.png"):
        old.unlink()
    print(sum(sheet(files[w], out / f"sheet_{w}", **CROP[w], limit=(2000, 768)) for w in READY), "sheets")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--iso", type=Path, default=BUILD)
    ap.add_argument("--out", type=Path, default=ROOT / "work/qa/tour/talk")
    ap.add_argument("--jobs", type=int, default=5)
    ap.add_argument("--only", help="script ids")
    ap.add_argument("--limit", type=int, help="N lines of each window")
    a = ap.parse_args()
    t0 = time.time()
    items = lines()
    if a.only:
        items = [i for i in items if i[0] in a.only.split(",")]
    if a.limit:
        items = [i for w in READY for i in [x for x in items if x[1] == w][:a.limit]]
    a.out.mkdir(parents=True, exist_ok=True)
    for window, state in READY.items():
        if not state.exists() or state.stat().st_mtime < a.iso.stat().st_mtime:
            make_ready(a.iso, window)
    done = []
    with ProcessPoolExecutor(a.jobs) as pool:
        for result in pool.map(show, [(a.iso, a.out, i, w, b) for i, (w, b) in enumerate(batches(items))]):
            done += result
    good = {i for i, *_ in done} - {i for i, _, _, bad in done if bad}
    text = {r["id"]: r["en"] for r in script()}
    (a.out / "log.txt").write_text("".join(f"TEXT {key(text[i]):08x}\n" for i in sorted(good)), "utf-8")
    (a.out / "shown.tsv").write_text("".join(f"{i}\t{n}\t{Path(p).relative_to(a.out).as_posix()}\t{bad or 'ok'}\n"
                                             for i, n, p, bad in done), "utf-8")
    sheets(a.out)
    faults = [d for d in done if d[3]]
    print(f"{len(items)} lines, {len(done)} pages, {len(faults)} faults, {time.time() - t0:.0f}s")
    for i, n, p, bad in faults[:40]:
        print(i, n, Path(p).relative_to(a.out).as_posix(), bad)
    return int(bool(faults) or len(good) < len(items))


if __name__ == "__main__":
    sys.exit(main())
