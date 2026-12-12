#!/usr/bin/env python3
"""Self-test of idlescan: a ROM made here with loops of every class, scanned and checked.

    idlescantest.py --out DIR

The ROM's main loop runs, in turn: a wait for a line (LY; it shares its head with the main loop), for the VBlank routine's flag, the same with HALT, a
delay counter, a copy, two fills (one writes what is there already), a wait that counts a cell meanwhile, a wait for a key and for its release, a jump to itself that the VBlank routine takes it out of, a wait
with a small delay loop inside it (shown once, with its times), a wait through a subroutine, a wait that goes round by returning from where it was jumped to, a HALT wait with a call right after the HALT (the interrupts are taken in place of the call), a wait for the serial transfer to end, a wait for LCD mode 3 and a write to VRAM repeated until it reads back, a wait that resets DIV as it goes (work: that write acts whatever its value), a
delay routine in HRAM (its code is read from the machine, not from the ROM file), the same routine once more, wiped
after it ran (its bytes are kept from when it ran), a
rotate loop that looks like a counter (the skip test must take it out: class X), and a loop that does work. Its VBlank routine waits for LCD mode 0; its STAT routine halts for a line while the HALT wait runs (that time
must not be taken twice from the wait). The ROM is an MBC3 cartridge without a clock in its header and
latches the clock every time round all the same. Also checked: the blocks replay the same from the saved machine, no share above 1, and a copy of the ROM without
the Nintendo logo runs. A second ROM is a Sachen cartridge, whose mapper moves the addresses of $0100-$01ff on every
read: its wait in that page must be found, with the bytes the CPU runs. A third ROM takes every interrupt source out of IE
and halts: the scan must go on through that HALT. And gbref's watchdog must end a command that gets the machine no
frame further. Exit
status 1 when a loop is not found or has another class or exit than it was written with."""
import argparse, os, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import idlescan


class Asm:
    def __init__(self, org):
        self.b, self.org, self.lab, self.fix = bytearray(), org, {}, []

    def label(self, n):
        self.lab[n] = self.org + len(self.b)

    def db(self, *x):
        self.b += bytes(x)

    def jr(self, op, l):
        self.fix.append((len(self.b) + 1, l, "r"))
        self.db(op, 0)

    def jp(self, op, l):
        self.fix.append((len(self.b) + 1, l, "a"))
        self.db(op, 0, 0)

    def link(self):
        for at, l, k in self.fix:
            t = self.lab[l]
            if k == "r":
                d = t - (self.org + at + 1)
                assert -128 <= d < 128
                self.b[at] = d & 0xFF
            else:
                self.b[at], self.b[at + 1] = t & 0xFF, t >> 8
        return bytes(self.b)


def build():
    a = Asm(0x150)
    clr = lambda: a.db(0xAF, 0xEA, 0x00, 0xC0)             # xor a; ld [$c000],a
    flag = lambda: a.db(0xFA, 0x00, 0xC0, 0xA7)            # ld a,[$c000]; and a
    # di; ld sp; STAT = mode 0 interrupt; IE = VBlank, STAT; IF = 0; ei
    a.db(0xF3, 0x31, 0xF0, 0xDF, 0x3E, 0x08, 0xE0, 0x41, 0x3E, 0x03, 0xE0, 0xFF, 0xAF, 0xE0, 0x0F, 0xFB)
    # a delay routine in HRAM, as a game keeps one for its OAM DMA: dec a; jr nz; ret at $ff90
    a.db(0x21, 0x90, 0xFF, 0x3E, 0x3D, 0x22, 0x3E, 0x20, 0x22, 0x3E, 0xFD, 0x22, 0x3E, 0xC9, 0x77)
    a.label("main")
    a.db(0x3E, 0x28, 0xCD, 0x90, 0xFF)                     # ld a,$28; call $ff90
    # the same routine put at $ff98, run and wiped again: its bytes are gone when the report is written
    a.db(0x21, 0x98, 0xFF, 0x3E, 0x3D, 0x22, 0x3E, 0x20, 0x22, 0x3E, 0xFD, 0x22, 0x3E, 0xC9, 0x77)
    a.db(0x3E, 0x28, 0xCD, 0x98, 0xFF)
    a.db(0x21, 0x98, 0xFF, 0xAF, 0x22, 0x22, 0x22, 0x77)
    a.label("ly"); a.db(0xF0, 0x44, 0xFE, 0x50); a.jr(0x20, "ly")
    clr()
    a.label("vb"); flag(); a.jr(0x28, "vb")
    clr()
    a.db(0x3E, 0x01, 0xEA, 0x02, 0xC0)                     # [$c002] = 1: the STAT routine halts for a line while hv waits
    a.label("hv"); a.db(0x76, 0x00); flag(); a.jr(0x28, "hv")
    a.db(0xAF, 0xEA, 0x02, 0xC0)
    a.db(0x01, 0x00, 0x08)                                 # ld bc,$0800
    a.label("cn"); a.db(0x0B, 0x78, 0xB1); a.jr(0x20, "cn")
    a.db(0x21, 0x00, 0x03, 0x11, 0x00, 0xC1, 0x01, 0x00, 0x01)    # ld hl,$0300; ld de,$c100; ld bc,$0100
    a.label("cp"); a.db(0x2A, 0x12, 0x13, 0x0B, 0x78, 0xB1); a.jr(0x20, "cp")
    a.db(0x21, 0x00, 0xC2, 0x06, 0x00, 0xAF)
    a.label("fl"); a.db(0x22, 0x05); a.jr(0x20, "fl")
    a.db(0x21, 0x00, 0xC3)                                 # (a fill with what is there already, A following L)
    a.label("fs"); a.db(0xAF, 0x22, 0x7D, 0xFE, 0x40); a.jr(0x20, "fs")
    clr(); a.db(0x21, 0x10, 0xC0)
    a.label("dd"); a.db(0x34); flag(); a.jr(0x28, "dd")
    a.db(0x3E, 0x10, 0xE0, 0x00)                           # the buttons
    a.label("ky"); a.db(0xF0, 0x00, 0xE6, 0x0F, 0xFE, 0x0F); a.jr(0x28, "ky")
    a.label("kr"); a.db(0xF0, 0x00, 0xE6, 0x0F, 0xFE, 0x0F); a.jr(0x20, "kr")
    a.db(0x3E, 0x01, 0xEA, 0x01, 0xC0)                     # [$c001] = 1: the VBlank routine takes sj out of its loop
    a.label("sj"); a.jr(0x18, "sj")
    a.label("cont")
    clr()
    a.label("no"); a.db(0x06, 0x20)
    a.label("ni"); a.db(0x05); a.jr(0x20, "ni")
    flag(); a.jr(0x28, "no")
    # a wait for LCD mode 3, then a write to VRAM repeated until it reads back: neither takes while the LCD draws
    a.label("m3"); a.db(0xF0, 0x41, 0xE6, 0x03, 0xFE, 0x03); a.jr(0x20, "m3")
    a.db(0x21, 0x00, 0x98, 0x3E, 0x5A)
    a.label("wv"); a.db(0x77, 0xBE); a.jr(0x20, "wv")
    # a wait through a subroutine: the loop is "call; jr z", what it waits for is in the routine
    clr()
    a.label("cl"); a.db(0xCD); a.fix.append((len(a.b), "sub", "a")); a.db(0, 0); a.jr(0x28, "cl")
    # a wait whose jump back is in a routine it calls, and which goes round by returning from where it was jumped to
    # (4-in-1 Funpak waits so): call rs; jr rc / rs: and a; jr z,rj; nop; rj: jr rt / rt: flag; ret z
    clr()
    a.jr(0x18, "rc")
    a.label("rt"); flag(); a.db(0xC8, 0xE1); a.jr(0x18, "rte")    # ret z; (the flag is set:) pop hl; leave
    a.label("rc"); a.db(0xCD); a.fix.append((len(a.b), "rs", "a")); a.db(0, 0)
    a.label("rc3"); a.jr(0x18, "rc")
    a.label("rs"); a.db(0xA7); a.jr(0x28, "rj"); a.db(0x00)
    a.label("rj"); a.jr(0x18, "rt")
    a.label("rte")
    # a HALT wait with a call right after the HALT: every interrupt is taken in place of that call
    clr()
    a.label("hc"); a.db(0x76, 0xCD); a.fix.append((len(a.b), "sub", "a")); a.db(0, 0); a.jr(0x28, "hc")
    # a wait for the serial transfer to end: a byte is sent on the cartridge's own clock, SC's bit 7 falls when it is out
    a.db(0x3E, 0x81, 0xE0, 0x02)
    a.label("sc"); a.db(0xF0, 0x02, 0xCB, 0x7F); a.jr(0x20, "sc")
    # looks like a wait for the VBlank routine, but resets DIV every time round (the write of 0 changes no value)
    clr()
    a.label("us"); a.db(0xAF, 0xE0, 0x04); flag(); a.jr(0x28, "us")
    # looks like a counter (B steps), but A is rotated every time round
    a.db(0x3E, 0x35, 0x06, 0x00)
    a.label("cm"); a.db(0x07, 0x05); a.jr(0x20, "cm")
    a.db(0xEA, 0x30, 0xC0)                                 # (its result is kept: [$c030])
    a.db(0x06, 200)
    a.label("wk"); a.db(0xFA, 0x20, 0xC0, 0x87); a.jr(0x30, "wk2"); a.db(0xEE, 0x1D)
    a.label("wk2"); a.db(0xA8, 0xEA, 0x20, 0xC0, 0x05); a.jr(0x20, "wk")
    # the cartridge clock (MBC3): RAM on, the seconds register, latch, its value to [$c040]. A block replayed from a
    # saved machine must read the clock the scan read
    a.db(0x3E, 0x0A, 0xEA, 0x00, 0x00, 0x3E, 0x08, 0xEA, 0x00, 0x40, 0xAF, 0xEA, 0x00, 0x60, 0x3C, 0xEA, 0x00, 0x60,
         0xFA, 0x00, 0xA0, 0xEA, 0x40, 0xC0)
    a.jp(0xC3, "main")
    # the STAT routine: with [$c002] set it halts to the next request and leaves only a VBlank request pending. Its HALT
    # is inside hv's iterations (the return address it pushes is the same each time: they stay idle), and must not
    # be taken from them twice
    a.label("sub"); flag(); a.db(0xC9)
    a.label("st"); a.db(0xF5, 0xFA, 0x02, 0xC0, 0xA7); a.jr(0x28, "st2")
    a.db(0xAF, 0xE0, 0x0F, 0x76, 0x00, 0xF0, 0x0F, 0xE6, 0x01, 0xE0, 0x0F)
    a.label("st2"); a.db(0xF1, 0xD9)
    a.label("isr"); a.db(0xF5)
    a.label("is"); a.db(0xF0, 0x41, 0xE6, 0x03); a.jr(0x20, "is")
    a.db(0x3E, 0x01, 0xEA, 0x00, 0xC0)
    a.db(0xFA, 0x01, 0xC0, 0xA7); a.jr(0x28, "done")       # [$c001] set: clear it and return to cont, not into the loop
    a.db(0xAF, 0xEA, 0x01, 0xC0, 0xF1, 0xE8, 0x02, 0x21); a.fix.append((len(a.b), "cont", "a")); a.db(0, 0, 0xE5, 0xD9)
    a.label("done"); a.db(0xF1, 0xD9)
    code = a.link()
    a.lab["hr"] = 0xFF90
    a.lab["hw"] = 0xFF98
    rom = bytearray(0x8000)
    rom[0x40:0x43] = bytes([0xC3, a.lab["isr"] & 0xFF, a.lab["isr"] >> 8])
    rom[0x48:0x4B] = bytes([0xC3, a.lab["st"] & 0xFF, a.lab["st"] >> 8])
    rom[0x100:0x104] = bytes([0x00, 0xC3, 0x50, 0x01])
    rom[0x104:0x108] = bytes([0xCE, 0xED, 0x66, 0x66])     # (what mGBA knows a GB ROM by)
    rom[0x134:0x13C] = b"IDLETEST"
    # MBC3 with RAM and battery, 8 KB of RAM, and no clock in the header: the mapper latches one all the same, and the
    # core's saved state then does not carry when (Bokujou Monogatari GB is such a cartridge)
    rom[0x147], rom[0x149] = 0x13, 0x02
    rom[0x150:0x150 + len(code)] = code
    assert 0x150 + len(code) <= 0x300
    for i in range(0x300, 0x400):                          # what cp copies
        rom[i] = (i * 7) & 0xFF
    return bytes(rom), a.lab


def build_sachen():
    """A ROM as a Sachen cartridge has it: the mapper moves the addresses of $0100-$01ff (bits 0 and 6, 1 and 4 change
    places) on every read, so the bytes the CPU runs there are not where the file has them. Its program, all in that
    page: wait for line $50, wait for line $90, again."""
    def moved(a):
        return (a & 0xFFAC) | (a & 0x40) >> 6 | (a & 0x10) >> 3 | (a & 0x02) << 3 | (a & 0x01) << 6
    seen = bytearray(0x8000)                                # (as the CPU reads it)
    seen[0x100:0x107] = bytes([0x00, 0xC3, 0x50, 0x01, 0xCE, 0xED, 0x66])   # (the logo's start: what mGBA knows the mapper by)
    code = bytes([0xF3, 0x31, 0xF0, 0xDF, 0xF0, 0x44, 0xFE, 0x50, 0x20, 0xFA, 0xF0, 0x44, 0xFE, 0x90, 0x20, 0xFA,
                  0xC3, 0x54, 0x01])
    seen[0x150:0x150 + len(code)] = code
    rom = bytearray(seen)
    for a in range(0x100, 0x200):
        rom[moved(a)] = seen[a]
    return bytes(rom)


def build_licensed():
    """A licensed cartridge (the Nintendo logo in plain, MBC1 in its header) that has in its data the three bytes mGBA
    knows a Sachen cartridge by: Thunder Blast Man (J) is one. Its program: wait for line $50, for line $90, again."""
    rom = bytearray(0x8000)
    rom[0x100:0x104] = bytes([0x00, 0xC3, 0x50, 0x01])
    rom[0x104:0x134] = bytes.fromhex("ceed6666cc0d000b03730083000c000d0008111f8889000edccc6ee6ddddd999"
                                     "bbbb67636e0eecccdddc999fbbb9333e")
    rom[0x147] = 0x01
    code = bytes([0x31, 0xF0, 0xDF, 0xF0, 0x44, 0xFE, 0x50, 0x20, 0xFA, 0xF0, 0x44, 0xFE, 0x90, 0x20, 0xFA, 0x18, 0xF2])
    rom[0x150:0x150 + len(code)] = code
    rom[0x184], rom[0x1C4], rom[0x194] = 0xCE, 0xED, 0x66
    return bytes(rom)


def build_sleeper(end="halt"):
    """A ROM that waits three frames, takes every interrupt source out of IE (IE = $80) and halts: nothing ends that
    HALT. Super Sonik II (Unl) does so in its fifth frame. end="jump": without the HALT it runs on into a jump to
    itself that no interrupt leaves, a game that stops itself. end="cell": it turns on a cell of WRAM that nothing
    writes."""
    rom = bytearray(0x8000)
    rom[0x100:0x108] = bytes([0x00, 0xC3, 0x50, 0x01, 0xCE, 0xED, 0x66, 0x66])
    code = bytes([0x31, 0xF0, 0xDF, 0x06, 0x03, 0xF0, 0x44, 0xFE, 0x90, 0x20, 0xFA, 0xF0, 0x44, 0xFE, 0x91, 0x20, 0xFA,
                  0x05, 0x20, 0xF1, 0x3E, 0x80, 0xE0, 0xFF, 0xFB, 0x76, 0x00, 0x18, 0xFE])
    rom[0x150:0x150 + len(code)] = code
    at = 0x150 + code.index(0x76)
    if end == "jump":
        rom[at] = 0x00
    elif end == "cell":
        rom[at:at + 6] = bytes([0xFA, 0xA6, 0xC0, 0xB7, 0x28, 0xFA])          # ld a,[$c0a6]; or a; jr z
    return bytes(rom)


# label: (class, what its exit must show: an address, or None)
WANT = dict(ly=("A", 0xFF44), vb=("B", 0xC000), hv=("B", 0xC000), cn=("C", None), cp=("M", None), fl=("M", None),
            fs=("M", None),
            dd=("D", 0xC000), ky=("E", 0xFF00), kr=("E", 0xFF00), no=("B", 0xC000), ni=("C", None), wk=(None, None))
WANT["is"] = ("A", 0xFF41)
WANT["sj"] = ("I", None)
WANT["m3"] = ("A", 0xFF41)
WANT["wv"] = ("A", 0x9800)      # (a write the hardware does not take changes nothing: idle until VRAM reads back)
WANT["cl"] = ("B", 0xC000)
WANT["us"] = (None, None)       # (a write to DIV acts whatever its value: work)
WANT["cm"] = ("X", None)        # (the skip test takes it out)
WANT["hr"] = ("C", None)        # (code in RAM)
WANT["hw"] = ("C", None)        # (code in RAM, wiped after it ran)
WANT["rt"] = ("B", 0xC000)
WANT["hc"] = ("B", 0xC000)
WANT["sc"] = ("A", 0xFF02)
# the skip test's result per loop (hv: the wait is its HALT)
# (no: with the STAT interrupt on every line no iteration of it runs between two events)
VERIFY = dict(ly="same", vb="same", hv="nothing skipped", cn="same", dd="same", ky="same", kr="same",
              no="nothing skipped", ni="same", sj="same", cm="differs")
# (short loops, a few iterations an entry: skipped or not, but never different)
VERIFY["m3"] = VERIFY["wv"] = ("same", "nothing skipped")
VERIFY["is"] = "same"
VERIFY["rt"] = ("same", "nothing skipped")      # (a long way round: seldom a whole one between two events)


def keys(b, block):
    return "A on and off", [(f, 0x01 if (f // 15) % 2 else 0) for f in range(0, block, 15)]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    rom, lab = build()
    path = os.path.join(a.out, "idletest.gb")
    open(path, "wb").write(rom)
    r = idlescan.Ref(path, "DMG")
    try:
        blocks, tot, heads, peak, first, sat = idlescan.scan(r, os.path.join(a.out, "idletest.txt"), 2, 600, 2, 2, keys)
        res = idlescan.results(tot, heads, peak, first, 600)
        idlescan.verify(r, res, os.path.join(a.out, "idletest.txt"), 600, keys, limit=99)
    finally:
        r.close()
    bad = 0
    for l, (cls, addr) in WANT.items():
        # (ly shares its head with the main loop: the loop with the nearest jump)
        h = min((k for k in heads if k.startswith("00:%04x-" % lab[l])), default="00:%04x" % lab[l])
        d = res.get(h)
        got = d["cls"] if d else None
        ok = got == cls and (addr is None or any(e["addr"] == addr for e in d["exits"]))
        if l == "is":
            ok = ok and d["vec"] == 0x40
        if l == "hv":
            ok = ok and "HALT" in d["kind"]
        if l == "cl":
            # (the way an iteration runs, through the call)
            ok = ok and d["code"] == "call $%04x { ld a,[$c000]; and a; ret }; jr z,$%04x" % (lab["sub"], lab["cl"])
        if l == "no":
            # (the delay loop inside it stands once, with its times: 65 instructions on a way that keeps 40, so
            # gbref folded it as it went, and the way's end is there)
            ok = ok and d["code"] == "ld b,$20; [dec b; jr nz,$%04x] x32; ld a,[$c000]; and a; jr z,$%04x" % (
                lab["ni"], lab["no"])
        if l == "rt":
            # (the way says where the return goes, and that the jump forward was taken)
            ok = ok and d["code"] == "ld a,[$c000]; and a; ret z (to $%04x); jr $%04x; call $%04x { and a; jr z,$%04x (taken); jr $%04x }" % (
                lab["rc3"], lab["rc"], lab["rs"], lab["rj"], lab["rt"])
        if l == "sc":
            ok = ok and "serial" in d["kind"]
        if l == "hc":
            # (no instruction of an interrupt routine in it: the interrupts taken in place of the call are seen)
            ok = ok and "HALT" in d["kind"] and d["code"] == "halt; call $%04x { ld a,[$c000]; and a; ret }; jr z,$%04x" % (
                lab["sub"], lab["hc"])
        if l == "hw":
            # (the loop's bytes are those it ran with, not what is at its address when the report is written)
            ok = ok and d["bytes"] == "3d20fd" and d["code"] == "dec a; jr nz,$ff98"
        if l == "hr":
            # (the way is read from the machine, not from the ROM file)
            ok = ok and d["trace"] == "dec a; jr nz,$ff90"
        if l == "sj":
            ok = ok and "taken out" in d["kind"]                   # (left, by the VBlank routine: not "never left")
        if l == "cm":
            # (its result, [$c030], is what differs: offset $4400 + $30 of the state)
            ok = ok and "WRAM 1 byte ($4430: " in d["verify"].get("where", "")
        v = (d or {}).get("verify", {})
        if l in VERIFY:
            ok = ok and v.get("result") in (VERIFY[l] if isinstance(VERIFY[l], tuple) else (VERIFY[l],))
        bad += not ok
        print("%-4s %s %-4s %s  %s%s" % ("ok" if ok else "FAIL", h, l, "class %s" % got if d else "not an idle loop",
                                         (d["kind"] + (": " + d["until"] if d["until"] else "")) if d else "",
                                         "  [skip test: %s, %d of %d iterations left out]" % (
                                             v["result"], v["skipped"], v["skipped"] + v["ran"]) if v else ""))
    # every block replays the same from its saved machine (the cartridge clock included)
    ok = not any((d.get("verify") or {}).get("result") == "not replayable" for d in res.values())
    bad += not ok
    print("%-4s the blocks replay the same from the saved machine" % ("ok" if ok else "FAIL"))
    # the way of an iteration, worded: a return to an address the code pushed is no end of the call
    way = idlescan.trace([(0, 0x100, bytes([0xCD, 0x00, 0x02]), 0, 0), (0, 0x200, bytes([0xD5, 0, 0]), 0, 0),
                          (0, 0x201, bytes([0xC9, 0, 0]), 0, 0), (0, 0x300, bytes([0xC9, 0, 0]), 0, 0),
                          (0, 0x103, bytes([0x18, 0xFB, 0]), 0, 0)], False)
    ok = way == "call $0200 { push de; ret (to $0300); ret }; jr $0100"
    # (and a return past the bytes that follow the call ends it)
    way2 = idlescan.trace([(0, 0x100, bytes([0xCD, 0x00, 0x02]), 0, 0), (0, 0x200, bytes([0xC9, 0, 0]), 0, 0),
                           (0, 0x105, bytes([0x18, 0xF9, 0]), 0, 0)], False)
    ok = ok and way2 == "call $0200 { ret } (to $0105); jr $0100"
    bad += not ok
    print("%-4s a return to a pushed address: %s" % ("ok" if ok else "FAIL", way))
    # a part gbref folded inside a part it folded (High Stakes Gambling has one: the inner part is one token of the
    # outer one, and stands for the entries it took)
    way3 = idlescan.trace([(0, 0x100, bytes([0x05, 0, 0]), 0, 0), (0, 0x101, bytes([0x20, 0xFD, 0]), 2, 3),
                           (0, 0x103, bytes([0x0D, 0, 0]), 0, 0), (0, 0x104, bytes([0x20, 0xFA, 0]), 4, 1),
                           (0, 0x106, bytes([0x18, 0xF8, 0]), 0, 0)], False)
    ok = way3 == "[[dec b; jr nz,$0100] x4; dec c; jr nz,$0100] x2; jr $0100"
    bad += not ok
    print("%-4s a folded part inside a folded part: %s" % ("ok" if ok else "FAIL", way3))
    # the shares are shares: none above 1, nor their sum (cycles are credited once)
    tot_share = sum(d["share"] for d in res.values())
    worst = max(d["share"] for d in res.values())
    ok = worst <= 1 and tot_share <= 1.0001
    bad += not ok
    print("%-4s shares: the biggest %.3f, their sum %.3f" % ("ok" if ok else "FAIL", worst, tot_share))
    # loops never left in a scan are classed by what they read; a jump to itself that interrupts return into is I
    base = dict(idle=(100, 1000, 300), count=(0, 0, 0), linear=(0, 0, 0), work=(1, 10, 3), ev=[0] * 8, exits=[], irqs=5,
                end=0x200, head="0200")
    rules = (("I", dict(base, reads=[])),
             ("?", dict(base, reads=[], irqs=0)),
             ("B", dict(base, end=0x205, reads=[dict(addr=0xDB16, vec=0x40, pc=0x123)])),
             ("A", dict(base, end=0x204, reads=[dict(addr=0xFF44, vec=0, pc=0)])),
             ("E", dict(base, end=0x204, reads=[dict(addr=0xFF00, vec=0, pc=0)])),
             ("?", dict(base, end=0x204, reads=[dict(addr=0xC123, vec=0, pc=0)])),
             ("?", dict(base, end=0x204, reads=[dict(addr=0x9800, vec=0, pc=0)])))     # (VRAM names no wait by itself)
    got = [idlescan.classify(dict(d))[0] for _, d in rules]
    ok = got == [w for w, _ in rules]
    bad += not ok
    print("%-4s loops never left, by what they read: %s" % ("ok" if ok else "FAIL", " ".join(got)))
    # a ROM without the Nintendo logo (an unlicensed cartridge) is loaded all the same
    nologo = bytearray(rom)
    nologo[0x104:0x108] = bytes(4)
    p2 = os.path.join(a.out, "idletest_nologo.gb")
    open(p2, "wb").write(nologo)
    try:
        r2 = idlescan.Ref(p2, "DMG")
        r2.cmd("frames 5")
        ok = r2.cmd("frame")[0] == "5"
        r2.close()
    except Exception as e:
        ok = False
    bad += not ok
    print("%-4s a ROM without the logo runs" % ("ok" if ok else "FAIL"))
    # a mapper with a read handler before its ROM (Sachen): the loops are found from the bytes the CPU runs
    p3 = os.path.join(a.out, "idletest_sachen.gb")
    open(p3, "wb").write(build_sachen())
    try:
        r3 = idlescan.Ref(p3, "DMG")
        try:
            reads = r3.cmd("mapper")[0].split()[1] == "1"   # (and gbref says that the mapper has such a handler)
            _, tot3, heads3, peak3, first3, _ = idlescan.scan(r3, os.path.join(a.out, "idletest_sachen.txt"), 2, 600, 2, 2, keys)
        finally:
            r3.close()
        d = idlescan.results(tot3, heads3, peak3, first3, 600).get("00:0154-0158")
        ok = reads and bool(d) and d["cls"] == "A" and d["bytes"] == "f044fe5020fa" and d["code"] == "ldh a,[LY]; cp $50; jr nz,$0154"
        what = d["code"] if d else "no loop at $0154"
    except Exception as e:
        ok, what = False, str(e)
    bad += not ok
    print("%-4s a Sachen cartridge's loop in $0100-$01ff: %s" % ("ok" if ok else "FAIL", what))
    # a licensed cartridge that mGBA takes for a Sachen one runs with its header's mapper
    p8 = os.path.join(a.out, "idletest_licensed.gb")
    open(p8, "wb").write(build_licensed())
    try:
        r8 = idlescan.Ref(p8, "DMG")
        try:
            mapper = r8.cmd("mapper")[0]
            _, tot8, heads8, peak8, first8, _ = idlescan.scan(r8, os.path.join(a.out, "idletest_licensed.txt"), 2, 600, 2, 2, keys)
        finally:
            r8.close()
        d = idlescan.results(tot8, heads8, peak8, first8, 600).get("00:0153-0157")
        ok = mapper == "1 0" and bool(d) and d["cls"] == "A" and d["bytes"] == "f044fe5020fa"
        what = "mapper %s, %s" % (mapper, d["code"] if d else "no loop at $0153")
    except Exception as e:
        ok, what = False, str(e)
    bad += not ok
    print("%-4s a licensed cartridge with Sachen's three bytes: %s" % ("ok" if ok else "FAIL", what))
    # a HALT that nothing ends: the scan goes on through it (the core's own single step never comes back from it)
    p4 = os.path.join(a.out, "idletest_sleeper.gb")
    open(p4, "wb").write(build_sleeper())
    rep4 = os.path.join(a.out, "idletest_sleeper.txt")
    try:
        out = subprocess.run([idlescan.GBREF, p4, "DMG"], input="idlescan 30\nframe\nidlereport %s\nquit\n" % rep4,
                             capture_output=True, text=True, timeout=60).stdout.split()
        tot4 = idlescan.parse(rep4)[0]
        ok = out[:2] == ["ok", "30"] and tot4["halt"] > 0.8 * tot4["total"]
        what = "30 frames, %.0f %% of them in HALT" % (100 * tot4["halt"] / tot4["total"])
    except subprocess.TimeoutExpired:
        ok, what = False, "gbref does not come back"
    except Exception as e:
        ok, what = False, str(e)
    bad += not ok
    print("%-4s a HALT that nothing ends: %s" % ("ok" if ok else "FAIL", what))
    # a game that stops itself in a jump to itself with no interrupt: no class, and said so (Magi Nation ends there)
    p6 = os.path.join(a.out, "idletest_stopper.gb")
    open(p6, "wb").write(build_sleeper("jump"))
    try:
        r6 = idlescan.Ref(p6, "DMG")
        try:
            _, tot6, heads6, peak6, first6, _ = idlescan.scan(r6, os.path.join(a.out, "idletest_stopper.txt"), 2, 600, 2, 2, keys)
        finally:
            r6.close()
        d = idlescan.results(tot6, heads6, peak6, first6, 600).get("00:016b-016b")
        ok = bool(d) and d["cls"] == "?" and d["kind"].startswith("the game stops here") and d["share"] > 0.9
        what = "%s, %.0f %%" % (d["kind"], 100 * d["share"]) if d else "no loop at $016b"
    except Exception as e:
        ok, what = False, str(e)
    bad += not ok
    print("%-4s a jump to itself that nothing leaves: %s" % ("ok" if ok else "FAIL", what))
    # a loop that turns on a cell nothing writes: no class, and what it reads is said
    p7 = os.path.join(a.out, "idletest_cell.gb")
    open(p7, "wb").write(build_sleeper("cell"))
    try:
        r7 = idlescan.Ref(p7, "DMG")
        try:
            _, tot7, heads7, peak7, first7, _ = idlescan.scan(r7, os.path.join(a.out, "idletest_cell.txt"), 2, 600, 2, 2, keys)
        finally:
            r7.close()
        d = idlescan.results(tot7, heads7, peak7, first7, 600).get("00:0169-016d")
        ok = bool(d) and d["cls"] == "?" and d["until"] == "reads [$c0a6], which no interrupt routine wrote in the scan"
        what = "%s: %s" % (d["kind"], d["until"]) if d else "no loop at $0169"
    except Exception as e:
        ok, what = False, str(e)
    bad += not ok
    print("%-4s a loop on a cell nothing writes: %s" % ("ok" if ok else "FAIL", what))
    # the watchdog: a command that gets the machine no frame further ends gbref with a line that says so
    try:
        r5 = subprocess.run([idlescan.GBREF, p4, "DMG"], input="frames 5\nspin\nquit\n", capture_output=True, text=True,
                            timeout=60, env=dict(os.environ, GBREF_WATCHDOG="2"))
        last = (r5.stdout.strip().split("\n") or [""])[-1]
        ok = r5.returncode == 3 and last.startswith("error the core does not come back: 2 s of CPU time without a frame (frame 5")
        what = last
    except subprocess.TimeoutExpired:
        ok, what = False, "gbref does not end"
    bad += not ok
    print("%-4s the watchdog: %s" % ("ok" if ok else "FAIL", what))
    idle = sum(d["share"] for d in res.values() if d["cls"] not in "MX")
    print("idle %.1f %%, linear %.1f %%, HALT %.1f %%, interrupt routines %.1f %%" % (
        100 * idle, 100 * sum(d["share"] for d in res.values() if d["cls"] == "M"), 100 * tot["halt"] / tot["total"],
        100 * tot["isr"] / tot["total"]))
    print("%d of %d as written" % (len(WANT) + 12 - bad, len(WANT) + 12))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
