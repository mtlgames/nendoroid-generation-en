"""Drive one scene of the built disc and record every string its windows draw (phase 8 tours, tools/debug/tour.py).

    with Stage(iso, out, state="work/qa/tour_states/item_menu.ppst") as s:
        s.tap("down"); s.shot("second"); s.put("item", 3, "Any text")

- drawn(): the strings that passed the game's text routine (0xd4798, docs/re/text.md 4c), from a breakpoint that logs
  and doesn't stop. Its register a1 points at the UTF-16 text after the variables are filled in.
- put(table, message, text): replaces a line of a message table already in RAM, so the next window that asks for it
  shows any text in its own layout. The change is lost at the next load().
- covered(texts): the script rows whose English was drawn; variables match anything.
"""
import base64
import os
import re
import shutil
import struct
import sys
import zlib
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

import warp

ROOT = warp.ROOT
sys.path.insert(0, str(ROOT / "tools"))
import compose  # noqa: E402
from skill import require  # noqa: E402

require()
import psp  # noqa: E402

BASE = warp.BASE_ADDR
DRAW = BASE + 0xD4798
UTF8 = BASE + 0x0D1494  # ConvertUtf8ToUtf16(this, utf8, length): script text on its way to a talk window
WORDS = 80  # 32-bit words logged per string: 160 characters
FORMAT = "DRAW " + " ".join("{[a1+0x%x]:x}" % (4 * i) for i in range(WORDS))
LINE = re.compile(r"DRAW ((?:[0-9a-f]{8} ?)+)")
USER_RAM = 0x08800000, 0x0A000000
TABLE_CLASS = BASE + 0x248A40  # first word of the object that holds a loaded message table (vtable)
# Code changed in RAM to steer the game to a screen: name: value -> {offset in the module: instruction}
PATCHES = {
    "battle": lambda n: {0x8A11C: 0x24100000 | n},  # the next battle runs battle/script/battleN.lbn (1000: tutorials)
    # who starts a battle: 1 First Strike, 2 Surprise
    "opening": lambda n: {0xC124C: 0x03E00008, 0xC1250: 0x34020000 | n},
    # how many minigames the character's room offers
    "games": lambda n: {0xF6570: 0x03E00008, 0xF6574: 0x34020000 | n},
    # both union skill rows of the character page show union skill N
    "union": lambda n: {0x119910: 0x34040000 | n, 0x11997C: 0x34100000 | n, 0x11A9EC: 0x34040000 | n,
                        0x11AA64: 0x34040000 | n},
}
JP = os.environ.get("TOUR_LANG") == "jp"
STATES = ROOT / ("work/states" if JP else "work/qa/tour_states")  # work/states: phase 2's, from the original disc


def key(text):
    """The "address" of a text in build/strings.tsv: it stays the same when a rebuild moves the string."""
    return zlib.crc32(text.encode()) & 0xFFFFFFFF


@lru_cache(None)
def script():
    """The script rows whose text the player can meet. For a tour of the original disc (TOUR_LANG=jp), `en` holds the
    Japanese; `en_stored` always holds the English."""
    return [{**r, "en_stored": r["en"], "en": r["jp"] if JP else r["en"]}
            for _, rows in compose.blocks() for r in rows if not compose.excluded(r)]


rows = script


@lru_cache(None)
def lines():
    """{(message number, English): {message tables}}"""
    out = defaultdict(set)
    for r in script():
        if r["source"].endswith(".mwm"):
            out[r["message"], r["en"]].add(Path(r["source"].split("::")[-1]).name[4:-7])
    return out


def flat(text):
    """A string as the windows get it: no tags, one space for any run of blanks."""
    return re.sub(r"\s+", " ", compose.TOKEN.sub("", text)).strip()


@lru_cache(None)
def patterns():
    """({text: [stored English]}, [(compiled pattern, stored English)]) of the table and executable strings."""
    fixed, moving = defaultdict(set), {}
    for r in script():
        en = r["en"]
        if re.search(r"\[(?:STR|NUM|CODE)", en) or (r["source"] == "EBOOT.ELF" and "%" in en):
            parts = re.split(r"\[(?:STR|NUM|CODE)[^\]]*\]|%[-0-9]*[ds]", compose.TOKEN.sub(
                lambda m: m[0] if m[0].startswith(("[STR", "[NUM", "[CODE")) else "", en))
            if any(p.strip() for p in parts):
                moving[en] = re.compile(".{0,60}?".join(re.escape(re.sub(r"\s", "", p)) for p in parts))
        else:
            fixed[flat(en)[:80]].add(en)
    return fixed, list(moving.items())


def covered(texts):
    """Stored English of every script string among the drawn texts."""
    fixed, moving = patterns()
    texts, out = [flat(t) for t in texts], set()
    pieces = [re.sub(r"\s", "", t) for t in texts]
    joined = {re.sub(r"\s", "", t)[:60]: en for t, en in fixed.items() if any("[COL" in e[1:-1] for e in en)}
    coloured = [(en, p) for en, p in moving if "[COL" in en[1:]]
    for i, text in enumerate(texts):
        out |= fixed.get(text[:80], set())
        out |= {en for en, p in moving if p.match(pieces[i])}
        for n in range(2, 7):  # a line with colours is drawn piece by piece
            whole = "".join(pieces[i:i + n])
            out |= joined.get(whole[:60], set())
            out |= {en for en, p in coloured if p.match(whole)}
    return out


def watch(run):
    """Log every string the windows draw from here on (the emulator needs --log --loglevel=1)."""
    run.ws.call("cpu.breakpoint.add", address=DRAW, enabled=False, log=True, logFormat=FORMAT)


def flush(run):
    """The emulator buffers its log and loses the end when it is stopped: log a word the game reads all the time until
    the file has grown past the buffer."""
    log = Path(run.out) / "ppsspp.log"
    run.ws.call("memory.breakpoint.add", address=BASE + warp.G["app"], size=4, enabled=False, log=True, read=True,
                write=False, logFormat="FLUSH " + "." * 200)
    size = log.stat().st_size
    for _ in range(40):
        run.run_to(run.frame() + 10)
        if log.stat().st_size > size + 20000:
            return
    raise RuntimeError("the emulator's log did not reach the file")


def drawn(folder):
    """Every string drawn in a run, in order, without direct repeats."""
    out = []
    for m in LINE.finditer((Path(folder) / "ppsspp.log").read_text("utf-8", errors="replace")):
        raw = b"".join(struct.pack("<I", int(w, 16)) for w in m[1].split())
        text = raw.decode("utf-16le", errors="replace").split("\0", 1)[0]
        if text and (not out or out[-1] != text):
            out.append(text)
    return out


def record(folder, also=()):
    """drawn.txt for people and log.txt for textcover.py, from the emulator's log. also: texts the system software drew,
    which don't pass the game's routine."""
    texts = drawn(folder) + list(also)
    (Path(folder) / "drawn.txt").write_text("\n".join(map(repr, texts)) + "\n", "utf-8")
    (Path(folder) / "log.txt").write_text("".join(f"TEXT {key(t):08x}\n" for t in sorted(covered(texts))), "utf-8")
    (Path(folder) / "ppsspp.log").unlink()


LOG = ["--log", "--loglevel=1"]


class Stage:
    def __init__(self, iso, out, state=None, log=True, run=None):
        """run: an emulator that is already running and watched, such as warp.run_scene's; it stays the caller's."""
        self.out = Path(out)
        self.loaded = {}
        self.room = {}  # {pool address: (start, end) of the part put() may still overwrite}
        self.shots = []
        self.expected = []  # texts the caller means to show (tour.py checks them against the log)
        self.also = []  # texts the system software drew
        if run:
            self.run = run
            return
        shutil.rmtree(self.out, ignore_errors=True)
        extra = [f"--appendconfig={warp.PLAIN_INI}"] + (LOG if log else [])
        self.run = psp.Run(psp.find_emu(None), str(iso), str(self.out), extra=extra)
        self.run.ws.s.settimeout(25)
        self.logging = log
        if log:
            watch(self.run)
        if state:
            self.load(state)

    def __enter__(self):
        return self

    def __exit__(self, *error):
        if self.logging and not error[0]:
            flush(self.run)
        self.run.close()
        if not error[0]:
            record(self.out, self.also)
            shutil.rmtree(self.out / "memstick", ignore_errors=True)

    # --- control
    def load(self, state):
        self.run.ws.call("game.state.load", path=str(Path(state).resolve()), wait=True)
        self.run.base = self.run.ws.call("cpu.status")["us"]
        self.run.keys = None
        self.room = {}
        self.run.press(set())

    def save(self, path):
        self.run.save_state(str(path))

    def wait(self, frames):
        self.run.run_to(self.run.frame() + frames)

    def tap(self, button, wait=30, hold=5):
        warp.tap(self.run, button, wait, hold)

    def play(self, steps):
        """"down circle:120 up*90:10 60": taps with their wait, a button held for 90 frames, and plain waits."""
        for step in steps.split():
            button, _, wait = step.partition(":")
            button, _, hold = button.partition("*")
            if button.isdigit():
                self.wait(int(button))
            else:
                self.tap(button, int(wait or 30), int(hold or 5))

    def walk(self, x, y, frames):
        """Hold the analog stick: on a map only it moves the character."""
        for tilt in ((x, y), (0, 0)):
            self.run.ws.call("input.analog.send", stick="left", x=tilt[0], y=tilt[1])
            self.wait(frames if any(tilt) else 5)

    def say(self, texts, button="circle", frames=60):
        """Press a button and put `texts` in place of the next script strings the game converts for its windows (talk
        text, choices), in order. A text can be up to 4 bytes longer than the old one: both share its Lua string."""
        run = self.run
        run.ws.call("cpu.breakpoint.add", address=UTF8, enabled=True)
        run.press({button})
        target, left = run.base + round((run.frame() + frames) * psp.FRAME_US), list(texts)
        while left:
            st = run.ws.call("cpu.status")
            if st["pc"] == UTF8 and st["stepping"]:
                regs = run.ws.call("cpu.getAllRegs")["categories"][0]["uintValues"]
                self.write(regs[5], left.pop(0).encode() + b"\0")
                run.press(set())
            elif st["us"] >= target - 100:
                raise RuntimeError(f"the game never asked for {left}")
            if left:
                run.ws.call("cpu.runUntilTime", us=target)
                run.wait_stop(target)
        run.ws.call("cpu.breakpoint.remove", address=UTF8)
        self.wait(frames)

    def shot(self, name):
        path = self.run.shot(f"{len(self.shots):04d}_{re.sub(r'[^A-Za-z0-9_-]', '_', name)[:60]}.png")
        self.shots.append(path)
        return path

    # --- memory
    def read(self, address, size):
        return self.run.ws.mem(address, size)

    def write(self, address, data):
        self.run.ws.call("memory.write", address=address, base64=base64.b64encode(data).decode())

    def word(self, address):
        return struct.unpack("<I", self.read(address, 4))[0]

    def tables(self):
        """{table name: [(index address, records, pool address)]} of the message tables in RAM, matched by their texts."""
        known = lines()
        low, high = USER_RAM
        ram = b"".join(self.read(a, 0x400000) for a in range(low, high, 0x400000))
        places = []
        for m in re.finditer(b"MWMS\0\0\1\0", ram):  # a menu's own file, as on the disc
            toc, count, stride = struct.unpack_from("<III", ram, m.start() + 8)
            if 0 < count < 1000 and stride == 16:
                places.append((low + m.start() + toc, count, low + m.start() + toc + count * 16))
        for m in re.finditer(re.escape(struct.pack("<I", TABLE_CLASS)), ram):  # the shared tables: index and pool apart
            if m.start() % 4 == 0 and m.start() >= 8:
                room, count, _, index, pool = struct.unpack_from("<IIIII", ram, m.start() - 8)
                if 0 < count <= room <= 0x1000 and low <= index < high and low <= pool < high:
                    places.append((index, count, pool))
        found = defaultdict(list)
        for index, count, pool in places:
            texts = {}
            for n, _, length, offset in struct.iter_unpack("<IIII", ram[index - low:index - low + count * 16]):
                if 0 < length <= 4096 and len(texts) < 40:
                    texts[n] = ram[pool + offset - low:][:length].decode("utf-16le", "replace")
            votes = Counter(table for line in texts.items() for table in known.get(line, ()))
            best = max(votes.values(), default=0)
            if best and best >= min(2, len(texts)):
                for table in votes:  # two tables with the same texts are one to the player: put() writes them all
                    if votes[table] == best:
                        found[table].append((index, count, pool))
        return dict(found)

    def put(self, table, message, text):
        """Show `text` where the game asks for this message. Text longer than the old line overwrites the end of the
        table's pool, so the lines of that table's last messages can be wrong until the next load()."""
        if table not in self.loaded:
            self.loaded[table] = self.tables().get(table) or self._missing(table)
        raw = text.encode("utf-16le")
        for index, count, pool in self.loaded[table]:
            rows = list(struct.iter_unpack("<IIII", self.read(index, count * 16)))
            i = next(i for i, r in enumerate(rows) if r[0] == message)
            _, _, length, offset = rows[i]
            if len(raw) > length:  # from the far end of the pool down, below the texts already put there
                low, high = self.room.get(pool, (0, max(r[2] + r[3] for r in rows)))
                if len(raw) > high - low:
                    raise ValueError(f"{table}: {len(raw)} bytes don't fit the pool")
                offset = high - len(raw)
                self.room[pool] = low, offset
            self.write(pool + offset, raw)
            self.write(index + i * 16 + 8,struct.pack("<II", len(raw), offset))

    def _missing(self, table):
        raise KeyError(f"message table {table} is not in RAM: {sorted(self.tables())}")

    def poke(self, spec):
        """phase=NAME (replace the running phase), push=NAME, mode=N (the map's next screen), party_out=1, enemy_out=1,
        card=N, a name of PATCHES, or ADDRESS=WORD."""
        name, value = spec.split("=")
        if name in ("phase", "push"):
            manager = self.word(BASE + warp.G["app"]) + 0x294
            warp.w32(self.run, manager + 0x10, warp.phase_ptr(self.run, value))
            warp.w32(self.run, manager + 0x0C, 2 if name == "phase" else 1)
        elif name == "mode":
            warp.w32(self.run, warp.phase_ptr(self.run, "map") + 0x1AD0, int(value, 0))
        elif name in ("party_out", "enemy_out"):  # during a battle: 1 marks the whole side as knocked out
            first = self.word(self.word(warp.phase_ptr(self.run, "battle") + 0xD4) + 0xCA88)
            for i in range(0 if name == "party_out" else 4, 4 if name == "party_out" else 8):
                warp.w32(self.run, first + i * 0x4C0 + 0x338, int(value, 0))
        elif name == "card":  # the chapter card the map script has loaded
            warp.w32(self.run, self.word(BASE + 0x226370) + 0x1740 + 0x1F4, int(value, 0))
        elif name in PATCHES:
            for offset, word in PATCHES[name](int(value, 0)).items():
                warp.w32(self.run, BASE + offset, word)
        else:
            warp.w32(self.run, int(name, 16), int(value, 0))

    def inventory(self, slots):
        """Replace everything the party owns: [(type, id, count)]."""
        address = self.word(BASE + warp.G["prog"]) + 0x3B4
        empty = struct.pack("<iii", -1, -1, 0)
        self.write(address, b"".join(struct.pack("<iii", *s) for s in slots) + empty * (0x670 - len(slots)))


def try_out(args):
    """stage.py STATE STEP..: explore a screen. A STEP is a list for play() ("down circle:120 60"), "shot", "every N
    COUNT" (shots N frames apart), "put TABLE MESSAGE TEXT", or a poke() such as "mode=8". Prints the drawn text and
    writes work/qa/try/sheet.png. Several runs at once: name the folder with --out."""
    out = ROOT / "work/qa/try"
    if "--out" in args:
        i = args.index("--out")
        out = ROOT / "work/qa" / args[i + 1]
        del args[i:i + 2]
    from paths import BUILD, ROM

    state = Path(args[0]) if args[0].endswith(".ppst") else STATES / f"{args[0]}.ppst"
    with Stage(ROM if JP else BUILD, out, state=state) as s:
        for step in args[1:]:
            word = step.split(" ")
            if step == "shot":
                s.shot("s")
            elif word[0] == "every":
                for _ in range(int(word[2])):
                    s.wait(int(word[1]))
                    s.shot("e")
            elif word[0] == "put":
                s.put(word[1], int(word[2]), " ".join(word[3:]).replace("\\n", "\n"))
            elif "=" in step:
                s.poke(step)
            else:
                s.play(step)
        s.shot("end")
    print((out / "drawn.txt").read_text("utf-8").replace("\n", " | "))
    import subprocess

    subprocess.run([sys.executable, "-X", "utf8", str(Path(require()) / "sheet.py"), str(out / "0*.png"),
                    "--out", str(out / "sheet.png"), "--cols", "4", "--div", "1"], stdout=subprocess.DEVNULL, check=True)


if __name__ == "__main__":
    try_out(sys.argv[1:])
