"""Which strings a screen lays out, where, and how they are aligned (docs/re/text.md §4c).

windows_probe.py ISO SCENE "steps" [--out DIR] [--boot]: warp to the scene, run the steps (buttons or frame counts) and
print one line per string that the window layout routine places while the last step runs, or with --boot from the start.
"""
import struct
import sys
from pathlib import Path

import warp

sys.path.insert(0, str(warp.ROOT / "tools"))
from skill import require  # noqa: E402

require()
import psp  # noqa: E402

BASE = 0x08804000
PLACED = BASE + 0xd2220  # every alignment branch joins here
FLO = warp.ROOT / "work/qa/probe/fontlayout.tsv"


def glyphs():
    import font

    data = font.tightened()
    table, count = struct.unpack_from("<II", data, 8)
    return {struct.unpack_from("<I", data, table + 12 * i)[0]: chr(struct.unpack_from("<H", data, table + 12 * i + 8)[0])
            for i in range(count)}


def probe(iso, scene, steps, out, chars, from_boot=False):
    rows = {r[0]: r for r in warp.read_scenes(warp.ROOT / "tools/debug/scenes.tsv")}

    def word(run, address, fmt="<I"):
        return struct.unpack(fmt, run.ws.mem(address, 4))[0]

    def text(run, obj):
        records, count = word(run, obj + 0x34), word(run, obj + 0x38)
        s = ""
        for i in range(min(count, 60)):
            g = word(run, records + 48 * i, "<i") & 0xffff
            s += chars.get(g, " ")
        return s

    seen = set()

    def report(run):
        status = run.ws.call("cpu.status")
        if status.get("pc") != PLACED:
            return
        regs = run.ws.call("cpu.getAllRegs")["categories"][0]["uintValues"]
        sp, obj = regs[29], regs[18]
        x, align = word(run, sp + 8, "<i"), word(run, sp + 0x20, "<i")
        line = (f"align={align} X={x} size={word(run, sp + 0x1c)} left={word(run, obj + 0x48, '<f') + 240:.0f} "
                f"y={word(run, obj + 0x4c, '<f') + 136:.0f} "
                f"ra={word(run, sp + 0xd0) - BASE:x}<{word(run, sp + 0xe0 + 0x6c) - BASE:x} {text(run, obj)!r}")
        if line not in seen:
            seen.add(line)
            print(line, flush=True)

    # Every run_to() ends in wait_stop(), so wrapping it sees each breakpoint and run_to() then runs on.
    wait_stop, init = psp.Run.wait_stop, psp.Run.__init__
    logging = [from_boot]

    def logged(run, target):
        result = wait_stop(run, target)
        if logging[0]:
            report(run)
        return result

    def started(run, *args, **kwargs):
        init(run, *args, **kwargs)
        if logging[0]:
            run.ws.call("cpu.breakpoint.add", address=PLACED, enabled=True)

    psp.Run.wait_stop, psp.Run.__init__ = logged, started

    def follow(run):
        parts = steps.split()
        for i, step in enumerate(parts):
            if i == len(parts) - 1 and not logging[0]:
                logging[0] = True
                run.ws.call("cpu.breakpoint.add", address=PLACED, enabled=True)
            key, _, wait = step.partition(":")
            if key.isdigit():
                run.run_to(run.frame() + int(key))
            else:
                warp.tap(run, key, int(wait or (240 if i == len(parts) - 1 else 55)))
        run.shot("probe.png")

    error = warp.run_scene(Path(iso).resolve(), out, rows[scene], follow=follow)
    if error:
        raise SystemExit(error)


if __name__ == "__main__":
    args = sys.argv[1:]
    out = warp.ROOT / "work/qa/probe"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1]).resolve()
        del args[i:i + 2]
    from_boot = "--boot" in args  # log from the start of the warp, for text placed while a map loads
    if from_boot:
        args.remove("--boot")
    probe(args[0], args[1], args[2], out, glyphs(), from_boot)
