#!/usr/bin/env python3
"""Self-test of the runs of BG palette writes done at once (lcd.s _02h, _12h, _E2h).

    palruntest.py --emu satoru.gba --elf satoru.elf --out DIR [--base-emu OLD.gba --base-elf OLD.elf]

A CGB ROM made here writes BG palettes on every line for 256 frames, 32 frames a mode, twice round:
  0  its HBlank routine runs 24 x "ld a,(hl+) / ld (bc),a" with BC = $FF69
  1  16 x "ld a,(hl+) / ld (de),a" behind "ld de,$FF69"
  2  16 x "ld a,(hl+) / ld (c),a" with C = $69, a nop, and 16 more: two runs a line
  3  no HBlank interrupt: the main loop waits for mode 0 by STAT and runs the 32 x "ld a,(hl+) / ld (c),a"
     with interrupts on
The bytes come in turn from ROM bank 0, work RAM, ROM bank 1 and from $0FF0 on (across a 4 KB border), and
in the last 16 frames from HRAM, where the handlers have nothing to do at once and go out. The
first colour written changes with the frame (so BCPS wraps), and every fourth group of four frames BCPS is
set without auto-increment. After each run the routine notes A, HL, LY and DIV; each VBlank adds a record
of 10 bytes: mode, those five, the sum of A and the number of runs so far, and the sum and the xor of the
64 bytes of BG palette read back through $FF69.

Two more ROMs are for the account the handlers keep of what they gain (pr_credit): one after Puzzle Bobble
Millennium (a counted loop of two units in every VBlank, runs of 32 in the picture: the handlers stay in), one
with such loops only, and one after NBA Hoopz with a routine in RAM (a run of 32 units, which has to be counted
every time, then BCPS and two units for each of 8 colours) at double speed: they go out. With --base-emu their
main loop's passes and the palette are compared.

Checked, at single and at double speed, in the normal picture and in full screen: the ROM runs to its end;
the three instructions had their run handlers during the run, in half of its frames or more, and bank 0's
three forms were found
(pr_flags: the runs right behind "ld bc,$FF69", "ld de,$FF69" and a wait on STAT); the same ROM with a nop
between one of them and its run leaves that instruction alone. With --base-emu (a
build without the handlers, or any other): every record is the same in both, i.e. the handlers change
neither a palette byte, a register, nor the time a run takes; the busy cycles of both are printed. Exit
status 1 on a failure."""
import argparse, hashlib, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import Harness, Satoru, symbols
from idlescantest import Asm

REC = 10


def build(double=False, gap=False):
    """-> ROM. double: CGB double speed. gap: a nop 1: between "ld de,$FF69" and its run, 2: between the wait on
    STAT and its run, 3: between "ld bc,$FF69" and its run"""
    a = Asm(0x150)
    a.db(0xF3, 0x31, 0xF0, 0xDF)                                       # di; ld sp,$dff0
    if double:
        a.db(0x3E, 0x30, 0xE0, 0x00, 0x3E, 0x01, 0xE0, 0x4D, 0x10, 0x00)   # KEY1, stop
    a.db(0xAF)
    for v in (0xC000, 0xC001, 0xC004, 0xC005, 0xC006, 0xC018, 0xC019, 0xC0F2):
        a.db(0xEA, v & 0xFF, v >> 8)
    a.db(0x3E, 0x00, 0xEA, 0xF0, 0xC0, 0x3E, 0xC2, 0xEA, 0xF1, 0xC0)   # records from $c200 (pointer at $c0f0)
    a.db(0x21, 0x00, 0x10, 0x11, 0x00, 0xC1, 0x06, 0x00)              # 256 bytes $1000 -> $c100
    a.label("cp"); a.db(0x2A, 0x12, 0x13, 0x05); a.jr(0x20, "cp")
    a.db(0x21, 0x00, 0x10, 0x11, 0x90, 0xFF, 0x06, 0x40)              # 64 bytes $1000 -> $ff90
    a.label("cph"); a.db(0x2A, 0x12, 0x13, 0x05); a.jr(0x20, "cph")
    a.db(0x3E, 0x08, 0xE0, 0x41, 0x3E, 0x03, 0xE0, 0xFF, 0xAF, 0xE0, 0x0F, 0xFB)   # STAT: HBlank; IE; IF; ei
    a.label("main")
    a.db(0xFA, 0x00, 0xC0, 0xFE, 0x03); a.jr(0x28, "poll")
    a.db(0x76, 0x00); a.jr(0x18, "main")
    a.label("poll")
    a.db(0xFA, 0x06, 0xC0, 0x0E, 0x68, 0xE2, 0x0C)                    # BCPS through C, C = $69
    a.db(0xFA, 0x04, 0xC0, 0x6F, 0xFA, 0x05, 0xC0, 0x67)              # HL = the bytes
    a.label("w0"); a.db(0xF0, 0x41, 0xE6, 0x03); a.jr(0x20, "w0")
    if gap == 2:
        a.db(0x00)
    a.db(*[0x2A, 0xE2] * 32)
    a.jp(0xCD, "rec")
    a.label("w1"); a.db(0xF0, 0x41, 0xE6, 0x03); a.jr(0x28, "w1")
    a.jp(0xC3, "main")

    a.label("stat")
    a.db(0xF5, 0xC5, 0xD5, 0xE5)
    a.db(0xFA, 0x06, 0xC0, 0xE0, 0x68)
    a.db(0xFA, 0x04, 0xC0, 0x6F, 0xFA, 0x05, 0xC0, 0x67)
    a.db(0xFA, 0x00, 0xC0, 0xB7); a.jr(0x28, "m0")
    a.db(0x3D); a.jr(0x28, "m1")
    a.db(0x0E, 0x69); a.db(*[0x2A, 0xE2] * 16); a.db(0x00); a.db(*[0x2A, 0xE2] * 16); a.jp(0xC3, "done")
    a.label("m1"); a.db(0x11, 0x69, 0xFF)
    if gap == 1:
        a.db(0x00)
    a.db(*[0x2A, 0x12] * 16); a.jp(0xC3, "done")
    a.label("m0"); a.db(0x01, 0x69, 0xFF)
    if gap == 3:
        a.db(0x00)
    a.db(*[0x2A, 0x02] * 24)
    a.label("done"); a.jp(0xCD, "rec")
    a.db(0xE1, 0xD1, 0xC1, 0xF1, 0xD9)

    a.label("rec")
    a.db(0xEA, 0x10, 0xC0, 0x7D, 0xEA, 0x11, 0xC0, 0x7C, 0xEA, 0x12, 0xC0)   # A, L, H
    a.db(0xF0, 0x44, 0xEA, 0x13, 0xC0, 0xF0, 0x04, 0xEA, 0x14, 0xC0)         # LY, DIV
    a.db(0x21, 0x18, 0xC0, 0xFA, 0x10, 0xC0, 0x86, 0x77, 0x23, 0x34)         # sum of A, runs
    a.db(0x21, 0x04, 0xC0, 0x7E, 0xC6, 0x08, 0x77, 0xC9)                     # the next run's bytes: 8 on

    a.label("vb")
    a.db(0xF5, 0xC5, 0xD5, 0xE5)
    a.db(0x06, 0x00, 0x0E, 0x00, 0x2E, 0x00)                          # B = sum, C = xor of the 64 bytes
    a.label("pl")
    a.db(0x7D, 0xE0, 0x68, 0xF0, 0x69, 0x57, 0x80, 0x47, 0x7A, 0xA9, 0x4F, 0x2C, 0x7D, 0xFE, 0x40)
    a.jr(0x20, "pl")
    a.db(0xFA, 0xF0, 0xC0, 0x6F, 0xFA, 0xF1, 0xC0, 0x67)
    for v in (0xC000, 0xC010, 0xC011, 0xC012, 0xC013, 0xC014, 0xC018, 0xC019):
        a.db(0xFA, v & 0xFF, v >> 8, 0x22)
    a.db(0x78, 0x22, 0x79, 0x22)
    a.db(0x7D, 0xEA, 0xF0, 0xC0, 0x7C, 0xEA, 0xF1, 0xC0)
    a.db(0x21, 0x01, 0xC0, 0x34, 0x7E); a.jr(0x20, "go")              # the next frame; 256 done:
    a.db(0x3E, 0xA5, 0xEA, 0xF2, 0xC0, 0xAF, 0xE0, 0xFF); a.jr(0x18, "out")
    a.label("go")
    a.db(0x07, 0x07, 0x07, 0xE6, 0x03, 0xEA, 0x00, 0xC0)              # mode = frame >> 5 & 3
    a.db(0xFE, 0x03, 0x3E, 0x03, 0x20, 0x02, 0x3E, 0x01, 0xE0, 0xFF)  # IE: mode 3 without STAT
    a.db(0xFA, 0x01, 0xC0, 0xFE, 0xF0, 0x3E, 0x04, 0x30, 0x05)        # the last 16 frames: the fifth, HRAM
    a.db(0xFA, 0x01, 0xC0, 0xE6, 0x03)
    a.db(0x87, 0xC6, 0x00, 0x6F, 0x26, 0x04)                           # the bytes: $0400[frame & 3]
    a.db(0x2A, 0xEA, 0x04, 0xC0, 0x7E, 0xEA, 0x05, 0xC0)
    a.db(0xFA, 0x01, 0xC0, 0x6F, 0x87, 0x87, 0x85, 0xE6, 0x3F, 0x6F)  # first colour byte: frame * 5 & 63
    a.db(0xFA, 0x01, 0xC0, 0xE6, 0x0C, 0xFE, 0x0C, 0x7D, 0x28, 0x02, 0xF6, 0x80, 0xEA, 0x06, 0xC0)
    a.label("out")
    a.db(0xE1, 0xD1, 0xC1, 0xF1, 0xD9)
    code = a.link()
    assert 0x150 + len(code) < 0x400, len(code)
    rom = bytearray(0x8000)
    rom[0x40:0x43] = bytes([0xC3, a.lab["vb"] & 0xFF, a.lab["vb"] >> 8])
    rom[0x48:0x4B] = bytes([0xC3, a.lab["stat"] & 0xFF, a.lab["stat"] >> 8])
    rom[0x100:0x104] = bytes([0x00, 0xC3, 0x50, 0x01])
    rom[0x104:0x134] = bytes.fromhex("ceed6666cc0d000b03730083000c000d0008111f8889000edccc6ee6ddddd999"
                                     "bbbb67636e0eecccdddc999fbbb9333e")
    rom[0x134:0x13E] = b"PALRUNTEST"
    rom[0x143] = 0x80
    rom[0x147] = 0x01
    rom[0x150:0x150 + len(code)] = code
    rom[0x400:0x40A] = bytes([0x00, 0x10, 0x00, 0xC1, 0x00, 0x40, 0xF0, 0x0F, 0x90, 0xFF])
    x = 0x1234
    for i in list(range(0xF00, 0x1100)) + list(range(0x4000, 0x4200)):
        x = (x * 0x6255 + 0x3619) & 0xFFFF
        rom[i] = x >> 8
    return bytes(rom)


def build_loops(lines):
    """-> ROM for the account of what the handlers gain (pr_credit). In every VBlank a counted loop of two units
    writes the 64 bytes (Puzzle Bobble Millennium's); in the picture, lines > 0: that many times BCPS, a wait
    for mode 0 by STAT and 32 units; lines = 0: the loop of two again and again (as The Lion King - Simba's
    Mighty Adventure's routine, which sets BCPS for every colour); lines < 0: a routine in RAM again and again,
    a run of 32 units and then BCPS and two units for each of 8 colours (NBA Hoopz's), at double speed. $C002:
    passes of the main loop; after 200 frames the VBlank handler notes $A5 at $C0F2 and stays where it is"""
    a = Asm(0x150)
    a.db(0xF3, 0x31, 0xF0, 0xDF, 0xAF)
    for v in (0xC001, 0xC002, 0xC003, 0xC0F2):
        a.db(0xEA, v & 0xFF, v >> 8)
    rt = [0x0E, 0x68, 0x3E, 0x80, 0xE2, 0x0C] + [0x2A, 0xE2] * 32 + [0x06, 0x08]
    rt += [0x2A, 0xE0, 0x68, 0x2A, 0xE2, 0x2A, 0xE2, 0x05, 0x20, 0xF6, 0xC9]
    if lines < 0:
        a.db(0x3E, 0x30, 0xE0, 0x00, 0x3E, 0x01, 0xE0, 0x4D, 0x10, 0x00)   # KEY1, stop
        a.db(0x21); a.fix.append((len(a.b), "rt", "a")); a.db(0, 0)
        a.db(0x11, 0x00, 0xD0, 0x06, len(rt))
        a.label("cpr"); a.db(0x2A, 0x12, 0x13, 0x05); a.jr(0x20, "cpr")
    a.db(0x3E, 0x01, 0xE0, 0xFF, 0xAF, 0xE0, 0x0F, 0xFB)
    a.label("main")
    a.label("v0"); a.db(0xF0, 0x44, 0xFE, 0x90); a.jr(0x20, "v0")
    a.db(0x21, 0x00, 0x10); a.jp(0xCD, "two")
    a.label("v1"); a.db(0xF0, 0x44, 0xFE, 0x08); a.jr(0x20, "v1")
    if lines > 0:
        a.db(0x1E, lines, 0x16, 0x03)
        a.label("ln")
        a.db(0x21, 0x00, 0x11, 0x0E, 0x68, 0x3E, 0x80, 0xE2, 0x0C)
        a.label("w1"); a.db(0xF0, 0x41, 0xA2); a.jr(0x20, "w1")
        a.db(*[0x2A, 0xE2] * 32)
        a.db(0x1D); a.jp(0xC2, "ln")
    else:
        if lines:
            a.db(0xF3, 0x1E, 100)                                         # di: each line the routine in RAM
            a.label("ln")
            a.label("wr"); a.db(0xF0, 0x41, 0xE6, 0x03); a.jr(0x20, "wr")
            a.db(0x21, 0x00, 0x11, 0xCD, 0x00, 0xD0)
            a.db(0x1D); a.jp(0xC2, "ln")
            a.db(0xFB)
        else:
            a.db(0x1E, 24)
            a.label("ln")
            a.db(0x21, 0x00, 0x11); a.jp(0xCD, "two")
            a.db(0x21, 0x40, 0x11); a.jp(0xCD, "two")
            a.db(0x1D); a.jp(0xC2, "ln")
        a.jp(0xC3, "cnt")
        a.label("never"); a.db(0xF0, 0x41, 0xA2); a.jr(0x20, "never")     # (the run that sets pr_flags)
        a.db(*[0x2A, 0xE2] * 16)
    a.label("cnt")
    a.db(0x21, 0x02, 0xC0, 0x34); a.jr(0x20, "c1"); a.db(0x23, 0x34)
    a.label("c1"); a.jp(0xC3, "main")
    a.label("two")
    a.db(0x0E, 0x68, 0x3E, 0x80, 0x06, 0x20, 0xE2, 0x0C)
    a.label("vl"); a.db(0x2A, 0xE2, 0x2A, 0xE2, 0x05); a.jr(0x20, "vl")
    a.db(0xC9)
    a.label("vb")
    a.db(0xF5, 0xE5, 0x21, 0x01, 0xC0, 0x34, 0x7E, 0xFE, 200); a.jr(0x20, "vx")
    a.db(0x3E, 0xA5, 0xEA, 0xF2, 0xC0)
    a.label("stay"); a.jr(0x18, "stay")
    a.label("vx"); a.db(0xE1, 0xF1, 0xD9)
    a.label("rt"); a.db(*rt)
    code = a.link()
    rom = bytearray(0x8000)
    rom[0x40:0x43] = bytes([0xC3, a.lab["vb"] & 0xFF, a.lab["vb"] >> 8])
    rom[0x100:0x104] = bytes([0x00, 0xC3, 0x50, 0x01])
    rom[0x104:0x134] = bytes.fromhex("ceed6666cc0d000b03730083000c000d0008111f8889000edccc6ee6ddddd999"
                                     "bbbb67636e0eecccdddc999fbbb9333e")
    rom[0x134:0x13E] = b"PALRUNLOOP"
    rom[0x143] = 0x80
    rom[0x150:0x150 + len(code)] = code
    x = 0x4321
    for i in range(0x1000, 0x1200):
        x = (x * 0x6255 + 0x3619) & 0xFFFF
        rom[i] = x >> 8
    return bytes(rom)


def run(emu, elf, rom, out, screen):
    data = open(emu, "rb").read() + rom
    p = os.path.join(out, hashlib.sha1(data).hexdigest()[:16] + ".gba")
    open(p, "wb").write(data)
    h = Harness(p)
    try:
        s = symbols(elf)
        g = Satoru(h, s)
        g.boot()
        if screen:
            h.write(s["stretchmode"], bytes([screen]))
        h.stats()
        ops = {}
        n = within = 0
        for _ in range(3000):
            if g.gb_read(0xC0F2, 1)[0] == 0xA5:
                break
            h.stepframes(1)
            for op in (0x02, 0x12, 0xE2):      # the handlers seen during the run
                ops.setdefault(op, set()).add(g.opcode_handler(op))
            n += 1
            within += g.opcode_handler(0xE2) == s.get("_E2h")
        else:
            return None
        total, idle = h.stats()
        flags = h.read(s["g_pr_flags"], 1)[0] if "g_pr_flags" in s else None
        return dict(rec=g.gb_read(0xC200, 0xA00), busy=total - idle, ops=ops, flags=flags, sym=s,
                    frames=n, within=within, state=g.gb_read(0xC000, 4) + h.read(s["gbc_palette"], 64))
    finally:
        h.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--emu", required=True)
    ap.add_argument("--elf", required=True)
    ap.add_argument("--base-emu")
    ap.add_argument("--base-elf")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    bad = 0
    for double in (False, True):
        rom = build(double)
        open(os.path.join(a.out, "palruntest%d.gbc" % double), "wb").write(rom)
        for screen in (0, 1):
            what = "%s speed, %s" % ("double" if double else "single", "full screen" if screen else "normal picture")
            new = run(a.emu, a.elf, rom, a.out, screen)
            if new is None:
                bad += 1
                print("FAIL  %s: the ROM did not run to its end" % what)
                continue
            s = new["sym"]
            want = {0x02: s.get("_02h"), 0x12: s.get("_12h"), 0xE2: s.get("_E2h")}
            if all(want[op] in new["ops"][op] for op in want) and new["flags"] == 7:
                print("ok    %s: ran to its end, the three run handlers were in" % what)
            else:
                bad += 1
                print("FAIL  %s: run handlers not seen for %s; pr_flags %s" % (
                    what, " ".join("%02x" % op for op in sorted(want) if want[op] not in new["ops"][op]), new["flags"]))
            if 2 * new["within"] >= new["frames"]:      # (full screen: fs_line0 puts them in, not cgbp_frame_end)
                print("ok    %s: the handlers were in for %d of %d frames" % (what, new["within"], new["frames"]))
            else:
                bad += 1
                print("FAIL  %s: the handlers were in for %d of %d frames only" % (what, new["within"], new["frames"]))
            if a.base_emu:
                base = run(a.base_emu, a.base_elf or a.elf, rom, a.out, screen)
                if base is None:
                    bad += 1
                    print("FAIL  %s: the ROM did not run to its end on the base build" % what)
                    continue
                diff = [i // REC for i in range(0, 256 * REC, REC) if base["rec"][i:i + REC] != new["rec"][i:i + REC]]
                if diff:
                    bad += 1
                    i = diff[0] * REC
                    print("FAIL  %s: %d of 256 records differ, first at frame %d: base %s, this build %s" % (
                        what, len(diff), diff[0], base["rec"][i:i + REC].hex(), new["rec"][i:i + REC].hex()))
                else:
                    print("ok    %s: all 256 records as on the base build; busy cycles %d -> %d (%.1f %%)" % (
                        what, base["busy"], new["busy"], 100.0 * new["busy"] / base["busy"]))
    for gap, op, name, flags, what in ((1, 0x12, "_12", 6, "ld de,$FF69 and its run: LD (DE),A"),
                                       (2, 0xE2, "_E2", 5, "the wait on STAT and its run: LD (C),A"),
                                       (3, 0x02, "_02", 3, "ld bc,$FF69 and its run: LD (BC),A")):
        r = run(a.emu, a.elf, build(False, gap), a.out, 0)
        if r is None:
            bad += 1
            print("FAIL  the ROM with the nop did not run to its end")
        elif r["ops"][op] == {r["sym"].get(name)} and r["flags"] == flags:
            print("ok    a nop between %s stays as it is" % what)
        else:
            bad += 1
            print("FAIL  a nop between %s got another handler, pr_flags %s" % (what, r["flags"]))
    for lines, what in ((60, "a loop of two units in VBlank, runs of 32 in the picture"),
                        (0, "loops of two units only"),
                        (-1, "a routine in RAM, a run of 32 units and BCPS set for 8 colours")):
        rom = build_loops(lines)
        r = run(a.emu, a.elf, rom, a.out, 0)
        if r is None:
            bad += 1
            print("FAIL  %s: the ROM did not run to its end" % what)
            continue
        share = 100.0 * r["within"] / r["frames"]
        if (share >= 80) if lines > 0 else (share <= 20):
            print("ok    %s: the handlers %s (in for %d of %d frames)" % (
                what, "stay" if lines > 0 else "go out", r["within"], r["frames"]))
        else:
            bad += 1
            print("FAIL  %s: the handlers were in for %d of %d frames" % (what, r["within"], r["frames"]))
        if a.base_emu:
            base = run(a.base_emu, a.base_elf or a.elf, rom, a.out, 0)
            if base is None or base["state"] != r["state"]:
                bad += 1
                print("FAIL  %s: passes of the main loop or the palette are not as on the base build" % what)
            else:
                print("ok    %s: passes and palette as on the base build; busy cycles %d -> %d (%.1f %%)" % (
                    what, base["busy"], r["busy"], 100.0 * r["busy"] / base["busy"]))
    print("all passed" if not bad else "%d FAILED" % bad)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
