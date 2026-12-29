"""Write tbl/story_order.tsv: the script members of each archive in the order a player meets them.

The archives list their members by name, which puts after_clear first and every talk_NN last. Rooms name the talk they
start, so each talk is placed after its room, rooms are sorted by the first talk they start, and after_clear closes.
"""
import re

import insert
from build import DATAPACK
from dplk import Archive
from paths import DLC, ROM, ROOT
from text_sources import lua_spans

LINK = re.compile(r"/(talk_\d+)\.lbn$")


def order(archive):
    links = {}
    for name in archive.entries:
        if name.endswith(".lbn"):
            data = archive.read(name)
            texts = (bytes(data[s.offset:s.offset + s.size]).decode("utf-8", "replace") for s in lua_spans(data))
            links[name] = sorted({m[1] for t in texts if (m := LINK.search(t))})
    talks = {n.rsplit("/", 1)[-1][:-4]: n for n in links if "/talk_" in n}

    def key(name):
        last = "after_clear" in name
        return last, links[name][0] if links[name] and not last else "talk_00z" if last else "talk_", name

    done = []

    def visit(name):
        if name not in done:
            done.append(name)
            for talk in links[name]:
                if talk in talks:
                    visit(talks[talk])

    rooms = sorted((n for n in links if "/talk_" not in n), key=key)
    # A room with no talk of its own is ambient chatter: read it before the scene.
    for name in rooms + sorted(links):
        visit(name)
    return done


if __name__ == "__main__":
    out = ["# Script members in reading order (tools/story_order.py)"]
    archives = [Archive(next(insert.read_iso(ROM, DATAPACK)))]
    archives += [Archive(p.read_bytes()) for p in sorted(DLC.glob("DlcPack_*.EDAT"))]
    for root in archives:
        for name in root.entries:
            if name.endswith(".kpd") and "/script/" in name:
                out += order(Archive(root.read(name)))
    (ROOT / "tbl/story_order.tsv").write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")
    print(f"{len(out) - 1} members")
