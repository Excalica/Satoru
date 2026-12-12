#!/usr/bin/env python3
"""Idle loops of Game Boy games, found on the reference core (gbref idlescan), and whether Satoru still runs them.

    idlescan.py ROM_OR_DIR... --out DIR [--block 600] [--min-blocks 10] [--max-blocks 30] [--quiet 4] [--jobs N]
                [--pathfinder pathfinder.json] [--no-verify] [--emu satoru.gba --elf satoru.elf [--min-share 1.0]]
    idlescan.py --out DIR           (no ROM: summary.txt again, over every <game>.json in DIR: after runs of one game each)

Each game runs from power-on in blocks of --block GB frames: first the gametests start-a script (title screens
and menus, to frame 2400), then blocks with changing input (walking with A/B taps, hammering A, no input, running
and jumping, Start, random keys). With --pathfinder a game of that list (by SHA-1) runs on the list's model and takes
its way into the game instead of start-a (no input to frame 1200, the game's own key plan or Start and A in turn to
frame 4200), so the blocks after it are play, not menus. gbref's idlescan looks at every instruction and notes the loops: loops nest,
interrupt routines have their own. A game is done when --quiet blocks in a row brought no new loop head worth
0.2 % of a block's time (the loop heads are saturated) after at least --min-blocks, or after --max-blocks.

Classes (an iteration is compared with the one before it; the clocks are P1, serial, DIV, TIMA, IF, NR52, STAT, LY,
HDMA5, IE):
  A  idle, waits for LY/STAT/HDMA, a timer, the serial transfer or IF, or for VRAM/OAM to be accessible (also
     writing until it takes)
  B  idle, waits for a cell an interrupt routine writes
  E  idle, waits for the keys
  C  counter: one register pair, A or one cell steps the same
  D  a wait (A, B or E) that steps a cell or register meanwhile (a random number, a time-out)
  I  idle until an interrupt routine takes it out of the loop (jr to itself with the interrupts on), or spinning for
     good while the interrupt routines do the work
  ?  idle, never left in the scan and reading nothing that names it
  M  linear: walks memory in fixed steps (copy, fill, sum)
  X  looked idle or like a counter, but failed the skip test (below): work
A loop never left in the scan takes its class from what it reads (a cell an interrupt routine writes: B, LY: A, ...).
"idle" below is A-E, I and ?; M is listed apart (work that could be done natively, not a wait). Shares are of the GB's
time, or of the instructions it runs ("ins": what an emulator pays for; HALT costs none). Cycles and instructions
of nested loops are counted once.

Each loop is named: its code (the instructions an iteration runs, a called routine in braces), what ends it (the read that changed when it was left, with the interrupt routine and
instruction that wrote the cell), where it runs (program or interrupt routine), how often it is entered a frame,
how long it turns, whether interrupts are on, the scene (block) where it weighs most.

The skip test (off with --no-verify) proves the classes on the reference core: each loop's heaviest block is run
once as it is and once with the loop's repeating iterations left out up to the core's next event (a counter is
stepped), and the whole machine is compared every 60 frames. A loop whose machine comes out the same is safe to
skip; one that differs becomes class X (a shift or multiply loop that looked like a counter, a write with a side
effect).

With --emu/--elf: for each game whose idle loops take --min-share % of its instructions, Satoru runs the same
input to the block where they weigh most; over 60 GB frames the instructions Satoru dispatches inside each loop
(gbaharness gbtrace) are set against the reference's (gbref pclog): about 100 % means Satoru runs the loop
instruction by instruction, near 0 that it skips it. open% is what Satoru still runs of the game's idle instructions.
What the comparison needs (the files, build/gbaharness, DEVKITARM's nm) is checked before the scan. A comparison that
fails shows as "Satoru: ERROR" in the game's status; the exit status is then 1, as for a game that did not run.

A game the reference core hangs on (it can loop for ever in its own event handling with a cartridge it does not run
right) ends with the status "ERROR error the core does not come back ...": gbref's watchdog ends it after 30 s of
CPU time without a frame.

Out: DIR/<game>.json per game, DIR/summary.txt: all games, their loops, the loop shapes by number of games (a
shape is the loop's instructions with their operands blanked)."""
import argparse, json, os, subprocess, sys, hashlib, concurrent.futures, threading
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
GBREF = os.path.join(HERE, "build", "gbref")

# SM83 instruction lengths (CB-prefixed: 2)
LEN = [1] * 256
for o in (0x06, 0x0E, 0x16, 0x1E, 0x26, 0x2E, 0x36, 0x3E, 0x18, 0x20, 0x28, 0x30, 0x38, 0xC6, 0xCE, 0xD6, 0xDE,
          0xE6, 0xEE, 0xF6, 0xFE, 0xE0, 0xF0, 0xE8, 0xF8, 0xCB, 0x10):
    LEN[o] = 2
for o in (0x01, 0x11, 0x21, 0x31, 0x08, 0xC2, 0xC3, 0xCA, 0xD2, 0xDA, 0xC4, 0xCC, 0xCD, 0xD4, 0xDC, 0xEA, 0xFA):
    LEN[o] = 3
# operands that matter for the shape (I/O ports): kept
KEEP_IO = (0xE0, 0xF0)


def shape(hexbytes):
    """the loop's instructions, operands blanked (high-page I/O ports kept: ldh a,[$44] is not ldh a,[$80])"""
    b = bytes.fromhex(hexbytes)
    out, i = [], 0
    while i < len(b):
        o = b[i]
        n = LEN[o]
        if o in KEEP_IO and i + 1 < len(b) and b[i + 1] < 0x80:
            out.append("%02x%02x" % (o, b[i + 1]))
        elif o == 0xCB and i + 1 < len(b):
            out.append("cb%02x" % b[i + 1])
        else:
            out.append("%02x" % o + "__" * (n - 1))
        i += n
    return " ".join(out)


R8 = ["b", "c", "d", "e", "h", "l", "[hl]", "a"]
R16 = ["bc", "de", "hl", "sp"]
R16P = ["bc", "de", "hl", "af"]
CC = ["nz", "z", "nc", "c"]
ALU = ["add a,", "adc a,", "sub ", "sbc a,", "and ", "xor ", "or ", "cp "]
IO = {0x00: "P1", 0x01: "SB", 0x02: "SC", 0x04: "DIV", 0x05: "TIMA", 0x06: "TMA", 0x07: "TAC", 0x0F: "IF", 0x40: "LCDC",
      0x41: "STAT", 0x42: "SCY", 0x43: "SCX", 0x44: "LY", 0x45: "LYC", 0x46: "DMA", 0x4D: "KEY1", 0x4F: "VBK",
      0x55: "HDMA5", 0x70: "SVBK", 0x26: "NR52", 0xFF: "IE"}
VEC = {0x40: "VBlank", 0x48: "STAT", 0x50: "Timer", 0x58: "Serial", 0x60: "Joypad"}


def ioname(a):
    return IO.get(a & 0xFF, "$%04x" % a) if a >= 0xFF00 else "$%04x" % a


def disasm(b, org):
    """SM83 code as text: [(address, instruction)]"""
    out, i = [], 0
    while i < len(b):
        o = b[i]
        n = LEN[o]
        if i + n > len(b):
            break
        d8 = b[i + 1] if n > 1 else 0
        d16 = b[i + 1] | b[i + 2] << 8 if n > 2 else 0
        rel = org + i + 2 + (d8 - 256 if d8 > 127 else d8)
        x, y, z, p, q = o >> 6, (o >> 3) & 7, o & 7, (o >> 4) & 3, (o >> 3) & 1
        if o == 0xCB:
            c = d8
            t = (["rlc", "rrc", "rl", "rr", "sla", "sra", "swap", "srl"][(c >> 3) & 7] + " " + R8[c & 7]) if c < 0x40 else \
                "%s %d,%s" % (["", "bit", "res", "set"][c >> 6], (c >> 3) & 7, R8[c & 7])
        elif x == 1:
            t = "halt" if o == 0x76 else "ld %s,%s" % (R8[y], R8[z])
        elif x == 2:
            t = ALU[y] + R8[z]
        elif x == 0:
            if z == 0:
                t = ["nop", "ld [$%04x],sp" % d16, "stop", "jr $%04x" % rel][y] if y < 4 else "jr %s,$%04x" % (CC[y - 4], rel)
            elif z == 1:
                t = "add hl,%s" % R16[p] if q else "ld %s,$%04x" % (R16[p], d16)
            elif z == 2:
                m = ["[bc]", "[de]", "[hl+]", "[hl-]"][p]
                t = "ld a,%s" % m if q else "ld %s,a" % m
            elif z == 3:
                t = ("dec " if q else "inc ") + R16[p]
            elif z == 4:
                t = "inc " + R8[y]
            elif z == 5:
                t = "dec " + R8[y]
            elif z == 6:
                t = "ld %s,$%02x" % (R8[y], d8)
            else:
                t = ["rlca", "rrca", "rla", "rra", "daa", "cpl", "scf", "ccf"][y]
        else:
            if z == 0:
                t = "ret " + CC[y] if y < 4 else ["ldh [%s],a" % ioname(0xFF00 | d8), "add sp,$%02x" % d8,
                                                  "ldh a,[%s]" % ioname(0xFF00 | d8), "ld hl,sp+$%02x" % d8][y - 4]
            elif z == 1:
                t = ["ret", "reti", "jp hl", "ld sp,hl"][p] if q else "pop " + R16P[p]
            elif z == 2:
                t = "jp %s,$%04x" % (CC[y], d16) if y < 4 else ["ldh [c],a", "ld [%s],a" % ioname(d16), "ldh a,[c]",
                                                              "ld a,[%s]" % ioname(d16)][y - 4]
            elif z == 3:
                t = {0: "jp $%04x" % d16, 6: "di", 7: "ei"}.get(y, "db $%02x" % o)
            elif z == 4:
                t = "call %s,$%04x" % (CC[y], d16) if y < 4 else "db $%02x" % o
            elif z == 5:
                t = "call $%04x" % d16 if o == 0xCD else "push " + R16P[p] if not q else "db $%02x" % o
            elif z == 6:
                t = ALU[y] + "$%02x" % d8
            else:
                t = "rst $%02x" % (y * 8)
        out.append((org + i, t))
        i += n
    return out


CLOCKS = {0xFF41: "ly", 0xFF44: "ly", 0xFF55: "ly", 0xFF04: "timer", 0xFF05: "timer", 0xFF0F: "if", 0xFF26: "timer",
          0xFF02: "timer",      # (SC: its bit 7 falls when the serial clock has shifted the byte out)
          0xFF00: "keys"}
EXIT_ORDER = ("isr", "vram", "ly", "timer", "if", "keys", "other")
KIND_CLASS = {"isr": "B", "vram": "A", "ly": "A", "timer": "A", "if": "A", "keys": "E"}


def is_video_memory(a):
    return 0x8000 <= a < 0xA000 or 0xFE00 <= a < 0xFEA0


def exit_kind(e):
    """what a read that changed at a loop's exit is: a clock, a cell an interrupt routine writes, or something else
    (P1 written by an interrupt routine: the routine reads the keys and switches P1's lines, not a key by itself)"""
    if e["addr"] == 0xFF00 and e["vec"]:
        return "isr"
    if is_video_memory(e["addr"]) and not e["vec"]:
        return "vram"       # (it reads $FF while the LCD has it, or the loop's own write was not taken)
    return CLOCKS.get(e["addr"]) or ("isr" if e["vec"] else "other")


def exits_named(exits):
    """the exits that name the wait first: of those seen often (30 % of the most frequent), cells of interrupt routines,
    then the display, timers, IF, the keys"""
    if not exits:
        return []
    top = max(e["n"] for e in exits)
    return sorted(exits, key=lambda e: (e["n"] < 0.3 * top, EXIT_ORDER.index(exit_kind(e)), -e["n"]))


def trace(path, more):
    """The instructions an iteration ran, in order: "call $14bf { ld a,[$c239]; and a; ret }; jr nz,$14d4". A call's
    routine stands in braces. A conditional jump forward that was taken says so; a return that does not close a call
    of the way (and jp hl) says where to: "ret z (to $4414)". What the way runs several times in a row (a loop inside
    the loop) stands once, in brackets with the times: "ld b,$10; [dec b; jr nz,$01e1] x16; ..." (gbref folds such a
    part as it records, so the way does not end in it; what it left is folded here). path: (bank, pc, the
    instruction's bytes as the CPU fetches them, the length of a folded part that ends there and its further
    times), so code in RAM and in a multicart's ROM reads right. None without bytes."""
    out, calls = [], []                             # (calls: where each open call returns to)
    for n, (bank, pc, code, per, more_times) in enumerate(path):
        ins = disasm(code, pc) if code else None
        if not ins:
            return None
        t = ins[0][1]
        nxt = path[n + 1][1] if n + 1 < len(path) else None
        op = code[0]
        length = LEN[op]
        went = nxt is not None and nxt != pc + length       # (not on to the next instruction)
        if (op == 0xCD or (op & 0xE7) == 0xC4 or (op & 0xC7) == 0xC7) and went:
            out.append((bank, pc, t + " {", 1))     # a call that was taken: its routine follows
            calls.append(pc + length)
        elif (op in (0xC9, 0xD9) or (op & 0xE7) == 0xC0) and went and nxt in calls:
            # a return to an open call (the nearest; one further out if the routine dropped its frame)
            k = calls[::-1].index(nxt) + 1
            out.append((bank, pc, t + " }" * k, -k))
            del calls[-k:]
        elif (op in (0xC9, 0xD9) or (op & 0xE7) == 0xC0) and went and calls and 0 < nxt - calls[-1] <= 8:
            # a return past what follows the call (the routine took its arguments from there)
            out.append((bank, pc, t + " } (to $%04x)" % nxt, -1))
            calls.pop()
        elif (op in (0xC9, 0xD9, 0xE9) or (op & 0xE7) == 0xC0) and went:
            # a return to somewhere else: out of the way's own level (the loop was entered with a return address on
            # the stack) or to an address the code pushed; and jp hl
            out.append((bank, pc, t + " (to $%04x)" % nxt, 0))
        elif ((op & 0xE7) == 0x20 or (op & 0xE7) == 0xC2) and nxt is not None and nxt > pc + length:
            out.append((bank, pc, t + " (taken)", 0))   # a conditional jump forward that was taken
        else:
            out.append((bank, pc, t, 0))
        if per:
            # gbref kept this part once: it ran more_times + 1 times in a row. per counts the way's entries: a part
            # folded inside it is one token here and stands for as many entries as it took
            k = took = 0
            while k < len(out) and took < per:
                k += 1
                took += out[-k][6] if len(out[-k]) > 4 else 1
            if took == per:
                blk = out[-k:]
                del out[-k:]
                out.append((blk[0][0], blk[0][1], None, sum(x[3] for x in blk), blk, more_times + 1, per))

    def text(t):
        return t[2] if len(t) == 4 else "[%s] x%d" % ("; ".join(text(x) for x in t[4]), t[5])

    def last_round(seq):
        # (gbref folds at a jump back: the last time round, which ends without one, still follows its part)
        i = 0
        while i < len(seq):
            t = seq[i]
            if len(t) > 4:
                last_round(t[4])
                blk = [(x[0], x[1], text(x)) for x in t[4]]
                times = t[5]
                while [(x[0], x[1], text(x)) for x in seq[i + 1:i + 1 + len(blk)]] == blk:
                    del seq[i + 1:i + 1 + len(blk)]
                    times += 1
                seq[i] = t[:5] + (times, t[6])
            i += 1

    last_round(out)
    out = [(t[0], t[1], text(t), t[3]) for t in out]
    depth = len(calls)
    # a part run again right after itself, from the same addresses and with its calls closed: once, with the times
    parts, i = [], 0
    while i < len(out):
        for p in range(1, (len(out) - i) // 2 + 1):
            blk = out[i:i + p]
            level = [sum(x[3] for x in blk[:k + 1]) for k in range(p)]
            if out[i + p:i + 2 * p] != blk or len(set(x[:2] for x in blk)) != p or min(level) < 0 or level[-1]:
                continue
            k = 2
            while out[i + k * p:i + (k + 1) * p] == blk:
                k += 1
            parts.append("[%s] x%d" % ("; ".join(x[2] for x in blk), k))
            i += k * p
            break
        else:
            parts.append(out[i][2])
            i += 1
    text = "; ".join(parts).replace("{;", "{").replace("; }", " }")
    return text + ("; ..." if more else "") + (" }" * depth if not more else "")


def describe(h, d):
    """a loop in words: what it is and what ends it"""
    # the way an iteration ran if it is known (it follows calls); else the bytes from the head to the jump
    code = d.get("trace") or ("; ".join(t for _, t in disasm(bytes.fromhex(d["bytes"]), int(h[3:7], 16))) if d["bytes"] else "")
    c = d["cls"]
    ex = exits_named(d.get("exits") or [])
    # (a counter's exit is its count, and a loop an interrupt routine takes out is left without a read changing)
    never = not ex and c not in "MC" and d.get("exit") != "irq"
    if never:
        # never left in the scan: named by what it reads (cells of interrupt routines, clocks)
        ex = sorted((dict(r, n=1) for r in d.get("reads") or [] if exit_kind(r) not in ("other", "vram")),
                    key=lambda r: EXIT_ORDER.index(exit_kind(r)))
    what = []
    for e in ex[:2]:
        a = e["addr"]
        if "from" not in e:
            # (never left: what it reads, no change seen)
            what.append(("%s" % ioname(a)) if a in CLOCKS else "[%s]%s" % (ioname(a), (
                ", written by the %s routine at $%04x" % (VEC.get(e["vec"], "$%02x" % e["vec"]), e["pc"])) if e["vec"] else ""))
        elif a == 0xFF00 and e["vec"]:
            what.append("P1 %02x>%02x (the %s routine reads the keys)" % (e["from"], e["to"], VEC.get(e["vec"], "$%02x" % e["vec"])))
        elif a in CLOCKS:
            what.append("%s %02x>%02x" % (ioname(a), e["from"], e["to"]))
        elif e["vec"]:
            what.append("[%s] %02x>%02x, written by the %s routine at $%04x" % (ioname(a), e["from"], e["to"],
                                                                              VEC.get(e["vec"], "$%02x" % e["vec"]), e["pc"]))
        else:
            what.append("[%s] %02x>%02x" % (ioname(a), e["from"], e["to"]))
    if never and c == "?" and not what:
        # no class: what it reads all the same, so that the reader sees what it would wait for (Pia Carrot 2.2 turns
        # for two thirds of its scan on a cell that the VBlank routine of its sister games writes, and here nothing)
        cells = [r["addr"] for r in d.get("reads") or [] if exit_kind(r) == "other"][:2]
        if cells:
            what.append("reads %s, which no interrupt routine wrote in the scan" % ", ".join("[%s]" % ioname(x) for x in cells))
    kind = {"A": "waits for the display or a timer", "B": "waits for an interrupt routine", "E": "waits for a key",
            "C": "counts", "D": "waits and counts meanwhile", "?": "idles (never left in the scan)",
            "I": "waits to be taken out by an interrupt routine",
            "M": "walks memory in fixed steps"}[c]
    k0 = exit_kind(ex[0]) if ex else None
    if c in "AD" and k0 == "vram":
        kind = "waits until %s can be accessed (the LCD has it)" % ("OAM" if ex[0]["addr"] >= 0xFE00 else "VRAM")
        if any(x in code for x in ("ld [hl],a", "ld [de],a", "ld [bc],a", "ld [hl+],a", "ld [hl-],a")):
            kind = "writes until %s takes the value (waits for the LCD to let go of it)" % ("OAM" if ex[0]["addr"] >= 0xFE00 else "VRAM")
    elif c in "AD" and ex and ex[0]["addr"] == 0xFF44:
        kind = "waits for line LY=$%02x" % ex[0]["to"] if "to" in ex[0] else "waits for a line (LY)"
    elif c in "AD" and ex and ex[0]["addr"] == 0xFF41:
        kind = "waits for LCD mode %d" % (ex[0]["to"] & 3) if "to" in ex[0] else "waits for an LCD mode (STAT)"
    elif c in "AD" and ex and ex[0]["addr"] == 0xFF55:
        kind = "waits for the HBlank copy (HDMA) to end"
    elif c in "AD" and ex and ex[0]["addr"] == 0xFF26:
        kind = "waits for a sound channel to end"
    elif c in "AD" and ex and ex[0]["addr"] == 0xFF02:
        kind = "waits for the serial transfer to end"
    elif c in "AD" and k0 == "timer":
        kind = "waits for the timer"
    elif c in "AD" and k0 == "if":
        kind = "waits for an interrupt request (IF)"
    elif c in "BD" and k0 == "isr":
        kind = "waits for the %s interrupt routine" % VEC.get(ex[0]["vec"], "$%02x" % ex[0]["vec"])
    elif c in "ED" and k0 == "keys":
        kind = "waits for a key"
    elif c == "C" and h[3:7] >= "ff80" and "dec a" in code:
        kind = "counts (sprite DMA wait in HRAM)"
    elif c == "M":
        rd = any(x in code for x in ("ld a,[hl+]", "ld a,[hl-]", "ld a,[de]", "ld a,[bc]", ",[hl]"))
        wr = any(x in code for x in ("ld [hl+],a", "ld [hl-],a", "ld [de],a", "ld [bc],a", "ld [hl],"))
        kind = "copies memory" if rd and wr else "fills memory" if wr else "reads memory (sum, compare, search)" if rd else kind
    if c == "I" and never:
        kind = "spins while the interrupt routines do the work"
    if c == "?" and never and not d.get("irqs_per_entry") and d.get("end") == int(h[3:7], 16):
        # a jump to itself that nothing leaves and no interrupt is taken in: the game has stopped itself
        kind = "the game stops here: a jump to itself, no interrupt taken (never left in the scan)"
    if never and c != "?":
        kind += " (never left in the scan)"
    if c == "D":
        kind += ", counting meanwhile"
    if "halt" in code:
        kind += ", with HALT"
    if d.get("vec"):
        kind += ", inside the %s routine" % VEC.get(d["vec"], "$%02x" % d["vec"])
    return kind, "; ".join(what), code


class Ref:
    def __init__(self, rom, model):
        self.p = subprocess.Popen([GBREF, rom, model], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=subprocess.PIPE, text=True, bufsize=1)
        try:
            self.cmd("rtc 946684800")   # a cartridge clock runs with the frames from 1.1.2000: every run is the same
        except (RuntimeError, OSError):
            # gbref did not start: say why (its message), not "broken pipe"
            err = (self.p.stderr.read() or "").strip().split("\n")[-1][:200]
            self.p.kill()
            raise RuntimeError("gbref cannot run this ROM: %s" % (err or "no message"))
        threading.Thread(target=lambda: self.p.stderr.read(), daemon=True).start()     # (nothing piles up in the pipe)

    def cmd(self, line):
        self.p.stdin.write(line + "\n")
        self.p.stdin.flush()
        out = []
        while True:
            l = self.p.stdout.readline()
            if not l:
                raise RuntimeError("gbref died during %r" % line)
            l = l.rstrip("\n")
            if l == "ok":
                return out
            if l.startswith("error"):
                raise RuntimeError(l)
            out.append(l)

    def close(self):
        try:
            self.cmd("quit")
        except Exception:
            pass
        self.p.kill()


KINDS = ("work", "idle", "count", "linear")


def parse(path):
    """gbref idlereport -> (totals, {head: fields})"""
    lines = open(path).read().split("\n")
    q = lines[0].split()
    tot = {q[i]: int(q[i + 1]) for i in range(0, len(q), 2)}
    heads = {}
    for l in lines[1:]:
        if not l:
            continue
        q = l.split()
        d = dict(end=int(q[2], 16), vec=int(q[4], 16), entries=int(q[6]), irqs=int(q[8]), halt=int(q[10]),
                 ime=int(q[12]), ie=int(q[14], 16), depth=int(q[16]), caller=q[18], skipped=int(q[20]), exits=[])
        i = 21
        for k in KINDS:
            assert q[i] == k
            d[k] = (int(q[i + 1]), int(q[i + 2]), int(q[i + 3]))       # iterations, cycles, instructions
            i += 4
        d["ev"] = [int(x) for x in q[i + 1:i + 9]]
        x = q[i + 10]
        if x != "-":
            for e in x.split(","):
                a, n, ft, vec, pc = e.split(":")
                d["exits"].append(dict(addr=int(a, 16), n=int(n), **{"from": int(ft[:2], 16)}, to=int(ft[3:], 16),
                                       vec=int(vec, 16), pc=int(pc, 16)))
        d["bytes"] = "" if q[i + 12] == "-" else q[i + 12]
        d["reads"] = []
        if len(q) > i + 14 and q[i + 13] == "reads" and q[i + 14] != "-":
            for e in q[i + 14].split(","):
                ra, vec, pc = e.split(":")
                d["reads"].append(dict(addr=int(ra, 16), vec=int(vec, 16), pc=int(pc, 16)))
        d["path"], d["path_more"] = [], False
        if len(q) > i + 16 and q[i + 15] == "path" and q[i + 16] != "-":
            for e in q[i + 16].split(","):
                if e == "+":
                    d["path_more"] = True
                else:
                    # (bank:pc:bytes, and *P*N if the P instructions ending here ran N more times right after)
                    e, _, fold = e.partition("*")
                    per, _, more = fold.partition("*")
                    d["path"].append((int(e[:2], 16), int(e[3:7], 16), bytes.fromhex(e[8:]), int(per or 0), int(more or 0)))
        heads["%s-%s" % (q[0], q[2])] = d
    return tot, heads


def model_of(rom):
    h = open(rom, "rb").read(0x150)
    return "CGB" if h[0x143] in (0x80, 0xC0) else "DMG"


INTRO_BLOCKS = 4        # start-a: to frame 2400
PATTERNS = ("walk", "hammer A", "no input", "run and jump", "Start, then walk", "random keys")


def pattern_keys(j, block=600):
    """(name, [(frame in the block, keys)]) of the j-th block of play: the patterns in turn"""
    p = j % len(PATTERNS)
    ev = []
    if p == 0:
        d = [0x40, 0x10, 0x80, 0x20][(j // len(PATTERNS) + 1) % 4]
        ev = [(0, d)]
        for k in range(0, block, 50):
            ev += [(k + 20, d | (0x01 if (k // 50) % 2 == 0 else 0x02)), (k + 26, d)]
    elif p == 1:
        for k in range(0, block, 16):
            ev += [(k, 0x01), (k + 8, 0)]
    elif p == 2:
        ev = [(0, 0)]
    elif p == 3:
        d = 0x10 if (j // len(PATTERNS)) % 2 == 0 else 0x20
        ev = [(0, d)]
        for k in range(0, block, 30):
            ev += [(k + 10, d | 0x01), (k + 20, d)]
    elif p == 4:
        d = [0x80, 0x20, 0x40, 0x10][(j // len(PATTERNS)) % 4]
        ev = [(0, 0x08), (6, 0), (60, d)]
        for k in range(100, block, 40):
            ev += [(k, d | 0x01), (k + 6, d)]
    else:
        x = 12345 + j * 7919
        for k in range(0, block, 12):
            x = (x * 1103515245 + 12345) & 0x7FFFFFFF
            m = (x >> 8) & 0xF3                      # no Select; Start now and then
            if (x >> 20) % 16 == 0:
                m |= 0x08
            if m & 0x30 == 0x30:
                m &= ~0x20
            if m & 0xC0 == 0xC0:
                m &= ~0x80
            ev.append((k, m))
    return PATTERNS[p], sorted(e for e in ev if e[0] < block)


def make_keys(presses, intro_blocks, name):
    """a game's input: keys(b, block) -> (name, [(frame in the block, keys)]). The way in (presses: [(GB frame, keys, frames
    held)]) over the first intro_blocks blocks, then the patterns in turn. keys.intro is intro_blocks."""
    def keys(b, block=600):
        if b >= intro_blocks:
            return pattern_keys(b - intro_blocks, block)
        ev = {0: 0}
        for f, k, n in presses:
            if f < b * block < f + n:
                ev[0] = k                           # (held over the block's start)
        for f, k, n in presses:
            # (a press that is still held when the next one starts is not let go in between)
            if b * block <= f + n < (b + 1) * block:
                ev.setdefault(f + n - b * block, 0)
        for f, k, n in presses:
            if b * block <= f < (b + 1) * block:
                ev[f - b * block] = k
        return name, sorted(ev.items())
    keys.intro = intro_blocks
    return keys


# start-a (gametests): Start / A every 120 frames from 360, to frame 2400
block_keys = make_keys([(360 + 120 * i, 0x08 if i % 3 == 0 else 0x01, 6) for i in range(11)], INTRO_BLOCKS, "start-a")
PF_INTRO, PF_PLAY = 1200, 4200      # Pathfinder: the way in is pressed between these GB frames


def pathfinder_keys(wayin, block=600):
    """the input of a game of the Pathfinder list (the Satoru collection's ways into the games: per game a list of [GB frame,
    keys, frames held] between frame 1200 and 4200, or none: then Start and A in turn every 30 frames, the standard way)"""
    if wayin:
        presses = [tuple(x) for x in wayin if PF_INTRO <= x[0] < PF_PLAY]
    else:
        presses = [p for f in range(PF_INTRO, PF_PLAY, 60) for p in ((f, 0x08, 5), (f + 30, 0x01, 5))]
    return make_keys(presses, -(-PF_PLAY // block), "way in (Pathfinder)" if wayin else "way in (Pathfinder, standard)")


def idle_of(d):
    return d["idle"][1] + d["count"][1]


def classify(d):
    """class of a loop from its totals and exits"""
    idle, count, lin = d["idle"][1], d["count"][1], d["linear"][1]
    if lin > idle + count:
        return "M", "none"
    ev = d["ev"]
    evn = ("ly", "timer", "if", "keys", "isr", "other", "none", "irq")
    exit_ = max(range(8), key=lambda j: (ev[j], -j)) if sum(ev) else 6
    cls = "C" if count > idle else {0: "A", 1: "A", 2: "A", 3: "E", 4: "B", 7: "I"}.get(exit_, "?")
    if d["exits"] and cls != "I":
        # what ended it: an interrupt routine's cell, a clock or the keys (not the cell it counts itself)
        k = exit_kind(exits_named(d["exits"])[0])
        w = KIND_CLASS.get(k)
        if w and cls != "C":
            cls = w
        elif cls == "C" and w:
            cls = "D"       # a wait that counts meanwhile
    elif not d["exits"] and cls == "?":
        # never left in the scan: by what it reads. A jump to itself reads nothing: the interrupt routines do the work
        # (not by a read of VRAM or OAM: that names a wait only when it is what ended one)
        kinds = [exit_kind(r) for r in d.get("reads") or []]
        named = [k for k in EXIT_ORDER if k in kinds and k in KIND_CLASS and k != "vram"]
        if named:
            cls = KIND_CLASS[named[0]]
        elif not kinds and d.get("irqs") and d["end"] == int(d.get("head", "0"), 16):
            cls = "I"
    return cls, evn[exit_]


def scan(r, path, max_blocks, block=600, min_blocks=10, quiet=4, keys=block_keys):
    """run the blocks on the reference `r`; -> (blocks, totals, heads of the last report, per head: peak block share)"""
    blocks, prev_tot, prev_heads, still = [], Counter(), {}, 0
    peak, lpeak = {}, {}
    first = {}
    r.cmd("idlereset")
    for b in range(max_blocks):
        name, ev = keys(b, block)
        ev = ev + [(block, None)]
        r.cmd("ssave %d" % b)           # (for verify)
        if ev[0][0] > 0:
            r.cmd("idlescan %d" % ev[0][0])
        for (f0, k), (f1, _) in zip(ev, ev[1:]):
            r.cmd("keys %x" % k)
            if f1 > f0:
                r.cmd("idlescan %d" % (f1 - f0))
        r.cmd("idlereport %s" % path)
        tot, heads = parse(path)
        bt = {k: tot[k] - prev_tot[k] for k in ("total", "isr", "halt", "ins")}
        new, bidle, bins = 0, 0, 0
        for h, d in heads.items():
            p = prev_heads.get(h)
            ic = idle_of(d) - (idle_of(p) if p else 0)
            lc = (d["linear"][1] - (p["linear"][1] if p else 0)) / bt["total"]
            if lc > lpeak.get(h, (0, 0))[0]:
                lpeak[h] = (lc, b)
            bins += d["idle"][2] + d["count"][2] - ((p["idle"][2] + p["count"][2]) if p else 0)
            bidle += ic
            sh = ic / bt["total"]
            if sh > peak.get(h, (0, 0))[0]:
                peak[h] = (sh, b)
            if sh >= 0.002 and h not in first:
                first[h] = b
                new += 1
        blocks.append(dict(block=b, keys=name, new=new, idle=round(bidle / bt["total"], 4),
                           idle_ins=round(bins / max(bt["ins"], 1), 4), halt=round(bt["halt"] / bt["total"], 4),
                           isr=round(bt["isr"] / bt["total"], 4)))
        prev_tot, prev_heads = Counter(tot), heads
        still = still + 1 if new == 0 else 0
        if b + 1 >= min_blocks and still >= quiet:
            break
    for h, d in heads.items():
        if d["linear"][1] > idle_of(d):
            peak[h] = lpeak.get(h, (0, 0))
    return blocks, tot, heads, peak, first, still >= quiet


def results(tot, heads, peak, first, block):
    """the loops with idle, counter or linear iterations, worded"""
    out = {}
    frames = tot["frames"]
    for h, d in heads.items():
        if idle_of(d) + d["linear"][1] == 0:
            continue
        d["head"] = h[3:7]
        cls, exit_ = classify(d)
        mine = d["linear"] if cls == "M" else (0, idle_of(d), d["idle"][2] + d["count"][2])
        iters = sum(d[k][0] for k in KINDS)
        e = dict(cls=cls, exit=exit_, share=mine[1] / tot["total"], ins_share=mine[2] / max(tot["ins"], 1),
                 ins_per_frame=round(mine[2] / frames, 1), cycles_per_entry=round(mine[1] / max(d["entries"], 1)),
                 entries_per_frame=round(d["entries"] / frames, 3), iters_per_entry=round(iters / max(d["entries"], 1), 1),
                 iters=dict((k, d[k][0]) for k in KINDS), halt_share=d["halt"] / tot["total"],
                 vec=d["vec"], ime={1: "off", 2: "on", 3: "on and off"}.get(d["ime"], "?"), ie=d["ie"],
                 irqs_per_entry=round(d["irqs"] / max(d["entries"], 1), 2), depth=d["depth"], caller=d["caller"],
                 exits=sorted(d["exits"], key=lambda x: -x["n"]), reads=d.get("reads", []), end=d["end"], bytes=d["bytes"],
                 trace=trace(d["path"], d["path_more"]) if d.get("path") and cls != "M" else None,
                 shape=shape(d["bytes"]) if d["bytes"] else "", peak=round(peak.get(h, (0, 0))[0], 4),
                 peak_block=peak.get(h, (0, 0))[1], first_block=first.get(h))
        e["kind"], e["until"], e["code"] = describe(h, e)
        out[h] = e
    return out


# gbref's statedump (mGBA's GBSerializedState) by part
STATE_PARTS = ((0x0C, 0x10, "clock"), (0x20, 0x48, "CPU"), (0x48, 0xB4, "sound"), (0xB4, 0x154, "video"),
               (0x154, 0x168, "timer"), (0x168, 0x198, "mapper"), (0x198, 0x1A0, "clock"), (0x1D8, 0x260, "sound"),
               (0x260, 0x300, "OAM"), (0x300, 0x380, "I/O registers"), (0x380, 0x400, "HRAM"), (0x400, 0x4400, "VRAM"),
               (0x4400, 0xC400, "WRAM"), (0xC780, 0x11800, "Super Game Boy"))


def state_diff(pa, pb):
    """where two machines (statedump and sram of each, PATH and PATH.sram) differ: "WRAM 3 bytes, CPU 1 byte". A part
    with up to 4 bytes is given with them: "mapper 1 byte ($17c: 00>01)", the offset in the state"""
    a, b = open(pa, "rb").read(), open(pb, "rb").read()
    n = Counter()
    at = defaultdict(list)
    for i in range(min(len(a), len(b))):
        if a[i] != b[i]:
            nm = next((nm for lo, hi, nm in STATE_PARTS if lo <= i < hi), "other")
            n[nm] += 1
            at[nm].append("$%x: %02x>%02x" % (i, a[i], b[i]))
    sa, sb = open(pa + ".sram", "rb").read(), open(pb + ".sram", "rb").read()
    k = sum(1 for i in range(min(len(sa), len(sb))) if sa[i] != sb[i]) + abs(len(sa) - len(sb))
    if k:
        n["cartridge RAM"] = k
    for p in (pa, pb, pa + ".sram", pb + ".sram"):
        os.remove(p)
    parts = ["%s %d byte%s%s" % (nm, c, "" if c == 1 else "s", " (%s)" % ", ".join(at[nm]) if 0 < len(at[nm]) <= 4 else "")
             for nm, c in n.most_common()]
    return ", ".join(parts[:4]) + (" and %d more parts" % (len(parts) - 4) if len(parts) > 4 else "") or "nothing"


def verify(r, heads, path, block=600, keys=block_keys, limit=12):
    """The skip test. Each idle or counter loop (the `limit` biggest), in the block where it weighs most: the block is
    run from the machine saved at its start, once as it is and once with gbref's idleskip on that loop (the iterations
    that would repeat the one before up to the core's next event are not run; a counter is stepped). The hash of the
    whole machine is taken every 60 frames. The same hashes: skipping the loop is safe. Others: it is not a wait (it
    computes, or an instruction in it has a side effect). Sets the loops' "verify"."""
    todo = sorted(((h, d) for h, d in heads.items() if d["cls"] != "M"), key=lambda x: -x[1]["ins_share"])[:limit]
    base = {}

    def run(b, skip, upto=None, dump=None):
        """block b from its saved machine (to frame `upto`), with idleskip on the loop `skip`: the hashes every 60 frames;
        dump: the machine at the end to that path (and path.sram)"""
        name, ev = keys(b, block)
        marks = sorted(set([f for f, _ in ev] + list(range(0, block + 1, 60))))
        kd = {}
        for f, k in ev:
            kd[f] = k
        r.cmd("sload %d" % b)
        r.cmd("idlereset")
        r.cmd("idleskip %s" % (skip or "off"))
        hashes = []
        for f0, f1 in zip(marks, marks[1:]):
            if upto is not None and f1 > upto:
                break
            if f0 in kd:
                r.cmd("keys %x" % kd[f0])
            r.cmd("idlescan %d" % (f1 - f0))
            if f1 % 60 == 0:
                hashes.append(r.cmd("statehash")[0])
        if dump:
            r.cmd("statedump %s" % dump)
            r.cmd("sram %s.sram" % dump)
        r.cmd("idleskip off")
        return hashes

    def where(b, skip_a, skip_b, frame):
        """the parts of the machine in which two runs of block b differ at `frame`"""
        run(b, skip_a, frame, path + ".a")
        run(b, skip_b, frame, path + ".b")
        return state_diff(path + ".a", path + ".b")
    replay = {}
    for h, d in todo:
        b = d["peak_block"]
        if b not in base:
            # twice: the block must replay the same from the saved machine, or nothing can be told
            base[b] = run(b, None)
            again = run(b, None)
            if again != base[b]:
                k = next(i for i in range(len(again)) if again[i] != base[b][i])
                replay[b] = dict(frame=60 * (k + 1), where=where(b, None, None, 60 * (k + 1)))
                base[b] = None
        if base[b] is None:
            d["verify"] = dict(block=b, skipped=0, ran=0, result="not replayable", **replay[b])
            continue
        hs = run(b, h)
        r.cmd("idlereport %s" % path)
        me = parse(path)[1].get(h)
        ran = sum(me[k][0] for k in KINDS) if me else 0
        skipped = me["skipped"] if me else 0
        bad = [i for i in range(len(hs)) if hs[i] != base[b][i]]
        d["verify"] = dict(block=b, skipped=skipped, ran=ran,
                           result="differs" if bad else "same" if skipped else "nothing skipped",
                           **({"frame": 60 * (bad[0] + 1), "where": where(b, None, h, 60 * (bad[0] + 1))} if bad else {}))
        if bad:
            # not a wait: out of the idle classes
            d["cls_scan"], d["cls"] = d["cls"], "X"
            d["kind"] = "looked like this: " + d["kind"]
    if os.path.exists(path):
        os.remove(path)


def scan_game(rom, out, a, tmp):
    name = os.path.splitext(os.path.basename(rom))[0]
    model = model_of(rom)
    keys = block_keys
    if a.pathfinder is not None:
        e = a.pathfinder.get(hashlib.sha1(open(rom, "rb").read()).hexdigest())
        if e:
            # the model the collection runs it on, and its way into the game
            model = e.get("model", model)
            keys = pathfinder_keys(e.get("wayin"), a.block)
    res = dict(file=os.path.basename(rom), model=model, blocks=[], heads={}, intro_blocks=keys.intro)
    r = None
    try:
        r = Ref(rom, model)
        # (the mapper as mGBA numbers it; whether it reads its ROM through a handler: Sachen, BBD, Hitek)
        m = r.cmd("mapper")[0].split()
        res.update(mapper=int(m[0]), mapper_reads=m[1] == "1")
        path = os.path.join(tmp, "%s.txt" % hashlib.sha1(rom.encode()).hexdigest()[:10])
        blocks, tot, heads, peak, first, sat = scan(r, path, max(a.max_blocks, keys.intro + 6), a.block,
                                                    max(a.min_blocks, keys.intro + 6), a.quiet, keys)
        res.update(blocks=blocks, saturated=sat, total=tot["total"], isr=tot["isr"], halt=tot["halt"], ins=tot["ins"],
                   frames=tot["frames"], heads=results(tot, heads, peak, first, a.block),
                   status="OK")
        top = max(res["heads"].values(), key=lambda d: d["share"], default=None)
        if top and top["share"] >= 0.9 and not top["exits"] and top["entries_per_frame"] < 0.01:
            # in one loop from start to end: the game does not run (a mapper the reference core does not have?). What
            # that loop reads is chance (garbage code): no class from it
            res["note"] = "stuck in one loop: does it run on the reference core?"
            if top["cls"] not in "MX":
                top["cls"] = "?"
                top["kind"] = "idles (never left in the scan; the game is stuck in it)"
                top["until"] = ""
        if a.verify:
            verify(r, res["heads"], path, a.block, keys)
        elif os.path.exists(path):
            os.remove(path)
    except Exception as e:
        res["status"] = "ERROR %s" % e
    finally:
        if r:
            r.close()
    if a.emu and res["status"] == "OK":
        try:
            res["satoru"] = satoru_check(rom, model, res, a, tmp, keys)
        except Exception as e:
            res["satoru"] = dict(status="ERROR %s" % e)
    json.dump(res, open(os.path.join(out, name + ".json"), "w"), indent=1)
    return name, res


def satoru_check(rom, model, res, a, tmp, keys=block_keys):
    """Does Satoru run the game's idle loops instruction by instruction? The same input up to the blocks where the loops
    weigh most (up to 4 scenes), there 60 GB frames each: instructions with their PC inside each loop, Satoru (gbtrace)
    against the reference (pclog)."""
    loops = sorted(((h, d) for h, d in res["heads"].items() if d["cls"] not in "MX"), key=lambda x: -x[1]["ins_share"])[:8]
    if not loops or sum(d["ins_share"] for _, d in loops) < a.min_share / 100:
        return dict(status="skipped (idle loops below --min-share)")
    sys.path.insert(0, HERE)
    from harness import Harness, Satoru, symbols
    win = 60
    w = Counter()
    for h, d in loops:
        w[d["peak_block"]] += d["ins_share"]
    scenes = sorted(b for b, _ in w.most_common(4))
    tag = hashlib.sha1(rom.encode()).hexdigest()[:10]
    evs = [(bb * a.block + f, k) for bb in range(scenes[-1] + 1) for f, k in keys(bb, a.block)[1]]
    rng = [(h, int(h[3:7], 16), d["end"]) for h, d in loops]

    def count(path, col_pc):
        c = Counter()
        n = 0
        with open(path) as f:
            for l in f:
                pc = int(l.split()[col_pc], 16)
                n += 1
                for h, lo, hi in rng:
                    if lo <= pc <= hi:
                        c[h] += 1
        os.remove(path)
        return n, c

    def play(goto, keys, trace):
        """the input up to each scene (a key change falling into a scene's 60 frames waits for their end), then the scene"""
        out, i, cur = [], 0, 0
        for b in scenes:
            start = b * a.block + 60
            while i < len(evs) and evs[i][0] <= start:
                cur = max(cur, evs[i][0])
                goto(cur)
                keys(evs[i][1])
                i += 1
            goto(start)
            out.append(trace())
            cur = start + win
        return out
    # reference
    r = Ref(rom, model)
    try:
        p = os.path.join(tmp, tag + ".ref.log")
        pos = [0]

        def rgoto(f):
            if f > pos[0]:
                r.cmd("frames %d" % (f - pos[0]))
                pos[0] = f

        def rtrace():
            if os.path.exists(p):
                os.remove(p)
            r.cmd("pclog %d %s 0 ffff" % (win, p))
            pos[0] += win
            return count(p, 2) + (win,)
        ref = play(rgoto, lambda k: r.cmd("keys %x" % k), rtrace)
    finally:
        r.close()
    # Satoru
    gba = os.path.join(tmp, tag + ".gba")
    open(gba, "wb").write(open(a.emu, "rb").read() + open(rom, "rb").read())
    h = Harness(gba)
    try:
        syms = symbols(a.elf)
        g = Satoru(h, syms)
        g.boot()
        p = os.path.join(tmp, tag + ".sat.log")

        def sgoto(f):
            if g.gb_frame() < f and not g.run_gb_frames(f, max_gba_frames=(f - g.gb_frame()) * 4 + 600, absolute=True):
                raise RuntimeError("Satoru did not reach GB frame %d" % f)

        def strace():
            if os.path.exists(p):
                os.remove(p)
            f0, gf0 = g.gb_frame(), h.frame()
            while g.gb_frame() - f0 < win and h.frame() - gf0 < win * 6:
                h.cmd("gbtrace 5 %s %x" % (p, syms["GLOBAL_PTR_BASE"]))
            return count(p, 0) + (max(g.gb_frame() - f0, 1),)
        sat = play(sgoto, lambda k: h.cmd("keys %x" % k), strace)
    finally:
        h.close()
        os.remove(gba)
    out = dict(status="OK", blocks=scenes, loops={},
               ref_ins_per_frame=round(sum(x[0] for x in ref) / (win * len(ref))),
               satoru_ins_per_frame=round(sum(x[0] for x in sat) / sum(x[2] for x in sat)))
    for hd, lo, hi in rng:
        # per frame, over the scenes in which the reference runs the loop
        on = [i for i in range(len(scenes)) if ref[i][1][hd]]
        rf = sum(ref[i][1][hd] for i in on) / (win * max(len(on), 1))
        sf = sum(sat[i][1][hd] for i in on) / max(sum(sat[i][2] for i in on), 1)
        out["loops"][hd] = dict(ref=round(rf, 1), satoru=round(sf, 1), ratio=round(sf / rf, 2) if rf else None)
    # what Satoru still runs of the idle loops' instructions: a loop measured counts by its ratio, one not measured
    # (not among the 8 biggest, or not run in the scenes) in full
    open_ = 0
    for hd, d in res["heads"].items():
        if d["cls"] not in "MX":
            ratio = (out["loops"].get(hd) or {}).get("ratio")
            d["open_ins_share"] = round(d["ins_share"] * (1 if ratio is None else min(ratio, 1)), 5)
            d["satoru_ratio"] = ratio
            open_ += d["open_ins_share"]
    out["open_ins_share"] = round(open_, 4)
    return out


def verdict(ratio):
    return "runs it instruction by instruction" if ratio > 0.7 else "skips it" if ratio < 0.2 else "skips part of it"


def summary(results_, out):
    lines = ["%-34s %5s %6s %6s %6s %6s %5s %5s %5s %5s %5s %5s %5s %5s %6s %6s %6s %4s %s" % (
        "game", "model", "idle%", "ins%", "safe%", "open%", "A", "B", "C", "D", "E", "I", "?", "M", "halt%", "isr%", "peak%", "blk", "status")]
    shapes = defaultdict(lambda: [set(), 0.0, ""])
    for name, r in sorted(results_, key=lambda x: x[0].lower()):
        if not r.get("total"):
            lines.append("%-34s %5s %s" % (name[:34], r.get("model", ""), r.get("status")))
            continue
        c = Counter()
        ins = safe = 0
        for h, d in r["heads"].items():
            c[d["cls"]] += d["share"]
            if d["cls"] not in "MX":
                ins += d["ins_share"]
                if (d.get("verify") or {}).get("result") == "same":
                    safe += d["ins_share"]
            if d["shape"] and d["share"] >= 0.001:
                s = shapes[(d["cls"], d["shape"])]
                s[0].add(name)
                s[1] += d["share"]
                s[2] = d["code"]
        idle = sum(v for k, v in c.items() if k not in "MX")
        st = r.get("satoru") or {}
        op = "%6.1f" % (100 * st["open_ins_share"]) if "open_ins_share" in st else "%6s" % ("-" if st else "")
        lines.append("%-34s %5s %6.1f %6.1f %6.1f %s %5.1f %5.1f %5.1f %5.1f %5.1f %5.1f %5.1f %5.1f %6.1f %6.1f %6.1f %4d %s%s" % (
            name[:34], r["model"], 100 * idle, 100 * ins, 100 * safe, op, 100 * c["A"], 100 * c["B"], 100 * c["C"], 100 * c["D"],
            100 * c["E"], 100 * c["I"], 100 * c["?"], 100 * c["M"], 100 * r["halt"] / r["total"], 100 * r["isr"] / r["total"],
            100 * max(b["idle"] for b in r["blocks"]), len(r["blocks"]),
            r["status"] + ("; Satoru: ERROR" if str((r.get("satoru") or {}).get("status", "")).startswith("ERROR") else ""),
            ("" if r.get("saturated") else " (not saturated)") + (" (%s)" % r["note"] if r.get("note") else "") +
            (" (mapper reads its ROM through a handler)" if r.get("mapper_reads") else "")))
    lines.append("")
    lines.append("idle%: share of the GB's time in idle loops (A-E, I, ?); ins%: their share of the instructions run; M: linear loops;")
    lines.append("safe%: the part of ins% in loops that passed the skip test (the machine comes out the same without their")
    lines.append("repeating iterations);")
    lines.append("peak%: idle% of the block where it is highest; open%: the part of ins% Satoru still runs (--emu; -: not measured,")
    lines.append("the loops are below --min-share)")
    lines.append("")
    lines.append("the loops, 1 % of a game's time or more: share of time, of instructions, class, bank:head-jump, entries a frame x")
    lines.append("iterations an entry, interrupts on/off at entry, peak share (in block, its input)")
    for name, r in sorted(results_, key=lambda x: x[0].lower()):
        hs = sorted(((h, d) for h, d in r.get("heads", {}).items() if d["share"] >= 0.01 or d["peak"] >= 0.05),
                    key=lambda x: -x[1]["share"])
        if hs:
            lines.append(name)
            lines.append("  idle %% by block: %s" % " ".join(
                ("| " if b["block"] == r.get("intro_blocks", INTRO_BLOCKS) else "") + "%.0f" % (100 * b["idle"])
                for b in r["blocks"]))
        sat = (r.get("satoru") or {}).get("loops", {})
        for h, d in hs:
            lines.append("  %5.1f %% %5.1f %% ins  %s %s  %.2f x %.1f  IME %s  peak %.1f %% (block %d, %s)" % (
                100 * d["share"], 100 * d["ins_share"], d["cls"], h, d["entries_per_frame"], d["iters_per_entry"],
                d["ime"], 100 * d["peak"], d["peak_block"], r["blocks"][d["peak_block"]]["keys"]))
            lines.append("           %s%s" % (d["kind"], (": " + d["until"]) if d["until"] else ""))
            code = d["code"] if len(d["code"]) <= 230 else d["code"][:230] + " ..."
            lines.append("           %s%s" % (code or "(longer than 256 bytes)",
                                             "   (its routine was called from before $%s)" % d["caller"]
                                             if d["caller"] not in ("", "0000") else ""))
            v = d.get("verify")
            if v:
                lines.append("           skip test (block %d): %s" % (v["block"], {
                    "same": "the machine comes out the same over 600 frames with %.0f %% of the loop's iterations not run" % (
                        100 * v["skipped"] / max(v["skipped"] + v["ran"], 1)),
                    "differs": "THE MACHINE DIFFERS from frame %d on (%s): not a wait (it computes, or has a side effect)" % (
                        v.get("frame", 0), v.get("where", "?")),
                    "nothing skipped": "nothing to leave out (a HALT in it, or no iteration between two events of the core)",
                    "not replayable": "not possible (the block does not replay the same from the saved machine: two runs "
                                      "differ at frame %d in %s)" % (v.get("frame", 0), v.get("where", "?")),
                }[v["result"]]))
            if h in sat:
                s = sat[h]
                lines.append("           Satoru: " + ("not run in the scenes compared" if s["ratio"] is None else
                             "%.0f instructions a frame in the loop, reference %.0f (%.0f %%: %s)" % (
                                 s["satoru"], s["ref"], 100 * s["ratio"], verdict(s["ratio"]))))
        st = r.get("satoru")
        if hs and st and st.get("status") != "OK":
            lines.append("           Satoru: %s" % st.get("status"))
    opn = sorted(((d["open_ins_share"], name, h, d) for name, r in results_ for h, d in r.get("heads", {}).items()
                  if d.get("open_ins_share", 0) >= 0.005 and d.get("satoru_ratio") is not None), key=lambda x: -x[0])
    if opn:
        lines.append("")
        lines.append("open: idle loops Satoru still runs, by the share of the game's instructions it runs in them")
        for sh, name, h, d in opn[:200]:
            v = (d.get("verify") or {}).get("result")
            lines.append("  %5.1f %% of %5.1f %%  %-28s %s %s  %s  %s%s" % (
                100 * sh, 100 * d["ins_share"], name[:28], d["cls"], h,
                {"same": "[safe to skip]", "nothing skipped": "[skip test: nothing left out]", None: "[not tested]",
                 "not replayable": "[not tested]"}[v],
                d["kind"], (": " + d["until"]) if d["until"] else ""))
            lines.append("           %s" % (d["code"] if len(d["code"]) <= 150 else d["code"][:150] + " ..."))
    xs = sorted(((d["ins_share"], name, h, d) for name, r in results_ for h, d in r.get("heads", {}).items()
                 if d["cls"] == "X"), key=lambda x: -x[0])
    if xs:
        lines.append("")
        lines.append("failed the skip test (class X): share of the game's instructions, where the machine first differed")
        for sh, name, h, d in xs[:100]:
            lines.append("  %5.1f %%  %-28s %s  was %s, differs from frame %d of block %d (%s)  %s" % (
                100 * sh, name[:28], h, d.get("cls_scan"), d["verify"].get("frame", 0), d["verify"]["block"],
                d["verify"].get("where", "?"),
                d["code"] if len(d["code"]) <= 90 else d["code"][:90] + " ..."))
    lines.append("")
    lines.append("loop shapes by number of games (class, games, share summed over the games in % of one game's time, an example)")
    for (cls, s), (g, sh, code) in sorted(shapes.items(), key=lambda x: (-len(x[1][0]), -x[1][1]))[:80]:
        lines.append("%s %4d %7.1f  %s" % (cls, len(g), 100 * sh, s if len(s) <= 110 else s[:110] + " ..."))
        lines.append("                %s" % (code if len(code) <= 130 else code[:130] + " ..."))
    open(os.path.join(out, "summary.txt"), "w").write("\n".join(lines) + "\n")
    return lines


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("roms", nargs="*", help="none: only write summary.txt again from the <game>.json already in --out")
    ap.add_argument("--out", required=True)
    ap.add_argument("--block", type=int, default=600)
    ap.add_argument("--min-blocks", type=int, default=10)
    ap.add_argument("--max-blocks", type=int, default=30)
    ap.add_argument("--quiet", type=int, default=4)
    ap.add_argument("--jobs", type=int, default=os.cpu_count() or 1)
    ap.add_argument("--emu")
    ap.add_argument("--elf")
    ap.add_argument("--min-share", type=float, default=1.0)
    ap.add_argument("--no-verify", dest="verify", action="store_false", help="without the skip test")
    ap.add_argument("--pathfinder", help="pathfinder.json: the collection's ways into the games (by SHA-1)")
    a = ap.parse_args()
    if bool(a.emu) != bool(a.elf):
        ap.error("--emu and --elf go together")
    if a.pathfinder:
        a.pathfinder = {v["sha1"]: v for v in json.load(open(a.pathfinder)).values()}
    if a.emu and a.roms:
        # what the Satoru comparison needs, before hours of scanning: it would fail game by game at the end
        sys.path.insert(0, HERE)
        import harness
        for f in (a.emu, a.elf, os.path.join(HERE, "build", "gbaharness"), harness.NM):
            if not os.path.exists(f):
                ap.error("--emu: %s is not there%s" % (f, " (set DEVKITARM)" if f == harness.NM else ""))
    if not a.roms:
        # the games were run one call each: the summary over all of them
        res = []
        for f in sorted(os.listdir(a.out)):
            if f.endswith(".json"):
                try:
                    d = json.load(open(os.path.join(a.out, f)))
                except ValueError:
                    continue
                if isinstance(d, dict) and "status" in d and "heads" in d:
                    res.append((f[:-5], d))
        if not res:
            ap.error("no ROM given and no <game>.json in --out")
        summary(res, a.out)
        print("%d games -> %s" % (len(res), os.path.join(a.out, "summary.txt")))
        return
    roms = []
    for p in a.roms:
        if os.path.isdir(p):
            for root, _, files in os.walk(p):
                roms += [os.path.join(root, f) for f in sorted(files) if f.lower().endswith((".gb", ".gbc", ".sgb"))]
        else:
            roms.append(p)
    os.makedirs(a.out, exist_ok=True)
    tmp = os.path.join(a.out, "tmp")
    os.makedirs(tmp, exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(a.jobs) as ex:
        res = list(ex.map(lambda r: scan_game(r, a.out, a, tmp), roms))
    lines = summary(res, a.out)
    print("\n".join(lines[:len(res) + 1]))
    print("-> %s" % os.path.join(a.out, "summary.txt"))
    # a game that did not run, or a Satoru comparison that failed, is said and is the exit status
    bad = [n for n, r in res if r.get("status") != "OK"]
    sbad = [n for n, r in res if str((r.get("satoru") or {}).get("status", "")).startswith("ERROR")]
    if bad or sbad:
        print("%d game%s not OK%s; %d Satoru comparison%s failed%s" % (
            len(bad), "" if len(bad) == 1 else "s", (": " + ", ".join(bad[:5])) if bad else "",
            len(sbad), "" if len(sbad) == 1 else "s", (": " + str(res[[n for n, _ in res].index(sbad[0])][1]["satoru"]["status"])[:120]) if sbad else ""))
        sys.exit(1)


if __name__ == "__main__":
    main()
