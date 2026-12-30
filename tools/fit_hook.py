"""The layout hook: squeeze, join or move the window strings that English makes too long (docs/re/text.md 4d).

The window layout routine calls 0xd0b68 once per string, after it has set the scale and position. That call is sent
here instead. A string whose X, alignment and size index are in FIT is narrowed to its width (horizontal scale only),
placed again from its new width, and passed on to 0xd0b68. The code is position independent: the game loads at any
base, and only the retargeted `jal` has a relocation entry.
"""
from struct import pack

CALL = (0xd228c, 0x0c0342da)  # jal 0xd0b68: (address, original word)
WIDTH = 0xd54e4   # float f(text object): the drawn width of its widest line
NEXT = 0xd0b68
JOIN = True
LEFT, CENTRE, RIGHT = 0, 1, 2

# (X, align, size index, widest drawn px, new X or None, join a two-line string into one). Sizes: 2 = 0.8x,
# 3 = 0.9x, 4 = 1.0x. X is the one the screen passes (tools/debug/windows_probe.py prints it).
FIT = (
    (397, LEFT, 2, 24, None, False),     # "Back" beside the next button icon at x 430
    (399, LEFT, 2, 26, None, False),     # the same button on the equipment pages
    (370, RIGHT, 2, 49, None, False),    # shop: "Quantity" after its d-pad icon, which ends at x 320
    (275, LEFT, 2, 62, None, False),     # character menu: "Gear Skill" before the L/R icon
    (421, RIGHT, 2, 125, None, False),   # character menu: skill list
    (437, RIGHT, 2, 135, None, False),   # character menu: gear list
    (145, LEFT, 4, 150, None, False),    # battle result: item name before its count
    (478, RIGHT, 2, 140, None, False),   # battle: target names over their strip
    (376, CENTRE, 2, 138, 389, False),   # mission details: values, clear of their labels
    (34, LEFT, 2, 137, None, JOIN),      # dance: song list, one line inside the highlight
    (23, LEFT, 2, 168, None, JOIN),      # dance: chosen song over "High Score"
    (120, CENTRE, 3, 232, None, JOIN),   # place name: one line on its dark band, as in the Japanese
    (32, LEFT, 2, 154, None, False),     # equipment: gear list, before its scroll bar at x 188
    (36, LEFT, 2, 160, None, False),     # equipment: the gear one member wears, in a panel that ends at x 200
    (468, RIGHT, 2, 108, None, False),   # equipment: the same after the kind icons, which end at x 357
    (343, LEFT, 2, 120, None, False),    # equipment: effects ("Maximum HP +50%") in the panel that ends at x 468
    (50, CENTRE, 2, 90, None, False),   # options: labels on their buttons, which end at x 98
    (44, LEFT, 2, 157, None, False),     # shop: names before the price
)
END = -0x8000

REG = {name: n for n, name in enumerate(
    "zero at v0 v1 a0 a1 a2 a3 t0 t1 t2 t3 t4 t5 t6 t7 s0 s1 s2 s3 s4 s5 s6 s7 t8 t9 k0 k1 gp sp fp ra".split())}
IMMEDIATE = {"addiu": 9, "ori": 13}
MEMORY = {"lw": 35, "sw": 43, "lh": 33, "lbu": 36, "sh": 41, "lwc1": 49, "swc1": 57}
BRANCH = {"beq": 4, "bne": 5}
ZERO_BRANCH = {"blez": (6, 0), "bgez": (1, 1), "bltz": (1, 0), "bgezal": (1, 17)}
FPU = {"add.s": 0, "sub.s": 1, "mul.s": 2, "div.s": 3, "mov.s": 6, "cvt.s.w": 32, "c.le.s": 62}


def assemble(lines):
    """[(mnemonic, operands...) or "label"] -> bytes. Branch targets are labels; "%hi:a-b"/"%lo:a-b" are the halves of
    label a's offset from the ELF address b."""
    labels, pos = {}, 0
    for line in lines:
        if isinstance(line, str):
            labels[line] = pos
        else:
            pos += 4
    out, pos = bytearray(), 0

    def value(x):
        if not isinstance(x, str):
            return x & 0xffff
        if x.startswith("%"):
            part, expression = x[1:].split(":")
            label, base = expression.split("-")
            number = labels[label] - int(base, 16)  # relative to the cave's start: assemble() gets its address added
            number += value.address
            return (number >> 16) & 0xffff if part == "hi" else number & 0xffff
        label, base = x.split("-")
        return (labels[label] - labels[base]) & 0xffff

    value.address = assemble.address
    for line in lines:
        if isinstance(line, str):
            continue
        op, *a = line
        r = [REG.get(x, x) if isinstance(x, str) else x for x in a]
        if op in IMMEDIATE:
            word = IMMEDIATE[op] << 26 | r[1] << 21 | r[0] << 16 | value(a[2])
        elif op == "lui":
            word = 15 << 26 | r[0] << 16 | value(a[1])
        elif op in MEMORY:
            rt = int(a[0][1:]) if a[0].startswith("f") and a[0] != "fp" else r[0]
            word = MEMORY[op] << 26 | REG[a[2]] << 21 | rt << 16 | (a[1] & 0xffff)
        elif op in BRANCH or op in ZERO_BRANCH:
            offset = (labels[a[-1]] - pos - 4) // 4 & 0xffff
            if op in BRANCH:
                word = BRANCH[op] << 26 | r[0] << 21 | r[1] << 16 | offset
            else:
                code, rt = ZERO_BRANCH[op]
                word = code << 26 | r[0] << 21 | rt << 16 | offset
        elif op == "subu":
            word = r[1] << 21 | r[2] << 16 | r[0] << 11 | 35
        elif op == "jalr":
            word = r[0] << 21 | 31 << 11 | 9
        elif op == "jr":
            word = r[0] << 21 | 8
        elif op == "nop":
            word = 0
        elif op == "mtc1":
            word = 17 << 26 | 4 << 21 | r[0] << 16 | int(a[1][1:]) << 11
        elif op == "bc1t":
            word = 17 << 26 | 8 << 21 | 1 << 16 | (labels[a[0]] - pos - 4) // 4 & 0xffff
        elif op in FPU:
            f = [int(x[1:]) for x in a]
            fmt = 20 if op == "cvt.s.w" else 16
            if op == "c.le.s":
                word = 17 << 26 | fmt << 21 | f[1] << 16 | f[0] << 11 | FPU[op]
            else:
                fd, fs, ft = f[0], f[1], f[2] if len(f) > 2 else 0
                word = 17 << 26 | fmt << 21 | ft << 16 | fs << 11 | fd << 6 | FPU[op]
        else:
            raise ValueError(op)
        out += pack("<I", word)
        pos += 4
    return bytes(out)


assemble.address = 0
SAVED = ("ra", "a0", "a1", "a2", "a3", "s0", "s1")
FRAME = 0x20


def far(label, target):
    """t9 = the runtime address of an ELF address far from the cave, from the PC."""
    return [("bgezal", "zero", label), ("nop",), label,
            ("lui", "t9", f"%hi:{label}-{target:x}"), ("ori", "t9", "t9", f"%lo:{label}-{target:x}"),
            ("subu", "t9", "ra", "t9")]


def program():
    code = [("addiu", "sp", "sp", -FRAME), *(("sw", r, 4 * i, "sp") for i, r in enumerate(SAVED)),
            ("bgezal", "zero", "here"), ("nop",), "here", ("addiu", "s0", "ra", "table-here"),
            # the layout routine's locals: X, size index, alignment
            ("lw", "t0", FRAME + 8, "sp"), ("lw", "t1", FRAME + 0x20, "sp"), ("lw", "t2", FRAME + 0x1c, "sp"),
            "find", ("lh", "t3", 0, "s0"), ("addiu", "t4", "zero", END), ("beq", "t3", "t4", "done"), ("nop",),
            ("lbu", "t5", 2, "s0"), ("lbu", "t6", 3, "s0"),
            ("bne", "t3", "t0", "other"), ("nop",), ("bne", "t5", "t1", "other"), ("nop",),
            ("beq", "t6", "t2", "found"), ("nop",),
            "other", ("beq", "zero", "zero", "find"), ("addiu", "s0", "s0", 8),
            "found", ("ori", "s1", "zero", 0),  # the record of a joined line break
            ("lh", "t7", 4, "s0"), ("bgez", "t7", "measure"), ("nop",),
            ("lw", "t3", 0x38, "s2"), ("lw", "t4", 0x34, "s2"), ("addiu", "t6", "zero", -2),
            "scan", ("blez", "t3", "measure"), ("nop",), ("lh", "t5", 0, "t4"), ("bne", "t5", "t6", "skip"), ("nop",),
            ("ori", "s1", "t4", 0), ("addiu", "t5", "zero", -4), ("sh", "t5", 0, "t4"),  # line break -> space
            "skip", ("addiu", "t4", "t4", 48), ("beq", "zero", "zero", "scan"), ("addiu", "t3", "t3", -1),
            "measure", *far("to_width", WIDTH), ("jalr", "t9"), ("ori", "a0", "s2", 0),
            # f4 = the widest it may be
            ("lh", "t7", 4, "s0"), ("bgez", "t7", "limit"), ("nop",), ("subu", "t7", "zero", "t7"),
            "limit", ("mtc1", "t7", "f4"), ("cvt.s.w", "f4", "f4"),
            ("c.le.s", "f0", "f4"), ("nop",), ("bc1t", "place"), ("nop",),
            # a joined title that would be squeezed below 0.6 goes back to two lines, 8 px higher
            ("beq", "s1", "zero", "squeeze"), ("nop",),
            ("lui", "t7", 0x3f19), ("ori", "t7", "t7", 0x999a), ("mtc1", "t7", "f6"), ("mul.s", "f6", "f0", "f6"),
            ("c.le.s", "f6", "f4"), ("nop",), ("bc1t", "squeeze"), ("nop",),
            ("addiu", "t5", "zero", -2), ("sh", "t5", 0, "s1"),
            ("lui", "t7", 0x4100), ("mtc1", "t7", "f6"), ("lwc1", "f8", 0x4c, "s2"), ("sub.s", "f8", "f8", "f6"),
            ("swc1", "f8", 0x4c, "s2"), ("beq", "zero", "zero", "measure"), ("ori", "s1", "zero", 0),
            "squeeze", ("div.s", "f6", "f4", "f0"), ("lwc1", "f8", 0x60, "s2"), ("mul.s", "f8", "f8", "f6"),
            ("swc1", "f8", 0x60, "s2"), ("mov.s", "f0", "f4"),
            # x = new X - 240 - width * (0, 1/2 or 1)
            "place", ("lh", "t7", 6, "s0"), ("mtc1", "t7", "f4"), ("cvt.s.w", "f4", "f4"),
            ("lui", "t7", 0x4370), ("mtc1", "t7", "f6"), ("sub.s", "f4", "f4", "f6"),
            ("lw", "t1", FRAME + 0x20, "sp"), ("beq", "t1", "zero", "store"), ("nop",),
            ("addiu", "t7", "zero", CENTRE), ("bne", "t1", "t7", "subtract"), ("nop",),
            ("lui", "t7", 0x3f00), ("mtc1", "t7", "f6"), ("mul.s", "f0", "f0", "f6"),
            "subtract", ("sub.s", "f4", "f4", "f0"),
            "store", ("swc1", "f4", 0x48, "s2"),
            "done", *far("to_next", NEXT), *(("lw", r, 4 * i, "sp") for i, r in enumerate(SAVED)),
            ("jr", "t9"), ("addiu", "sp", "sp", FRAME),
            "table"]
    return code


def table():
    rows = b"".join(pack("<hBBhh", x, align, size, -width if join else width, x if new is None else new)
                    for x, align, size, width, new, join in FIT)
    return rows + pack("<hhhh", END, 0, 0, 0)


SIZE = sum(4 for line in program() if not isinstance(line, str)) + len(table())


def cave(address):
    """The hook's bytes for the ELF address it is placed at."""
    assemble.address = address
    return assemble(program()) + table()


def call(address):
    """The new word at CALL: jal address (its R_MIPS_26 entry adds the load base)."""
    return 3 << 26 | address >> 2
