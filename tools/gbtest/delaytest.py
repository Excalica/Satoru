#!/usr/bin/env python3
"""Self-test of the delay loop hacks (gamespecific.s hack_delayloops, hack_delay, hack_cntwait).

    delaytest.py --emu satoru.gba --elf satoru.elf --out DIR [--base-emu OLD.gba --base-elf OLD.elf]

A ROM made here runs every form of counted delay loop that Satoru takes in bank 0, and some it must
leave alone, three times round with the VBlank and timer interrupts on: dec r / jr nz for every register
(after ld r,n, with and without nops, and before ret; with a small count loaded in front they stay), dec rr / ld a,r / or r / jr nz for the three pairs
(both byte orders, with nops, and "ld a,b / or a"), jr +0 x 5 / dec r / jp nz, dec r / jp nz to itself (after ld r,n,
and before ret; with neither it stays, and so does an operand that reads as one), the
loop below $0100 (rst $28), hack_delay's dec bc loop, hack_cntwait's wait that counts its passes in RAM until
the VBlank routine sets a byte of HRAM (and the same with or a, which stays: one such loop a game), the loop
without an end that adds a constant to a byte of RAM (the VBlank routine takes the ROM out of it), the one
that counts a byte up (inc (hl) / jr, HL in RAM and in HRAM), the
same routines copied to HRAM and to RAM, the usual sprite DMA routine in HRAM (its wait stays: FF46_W runs it at
once), a
dec r / jr nz with neither ld r,n nor ret, a loop that does work, and data that looks like a loop; then,
at $4000 (the other ROM bank, whose code cannot be changed), long dec rr / ld a,r / or r / jr nz loops,
which quickhackfinder takes when it meets them. After each loop it records AF, BC, DE, HL, the two
interrupt counts, LY, DIV and TIMA.

Checked: the jr nz / jp nz of exactly the expected loops became $FC / $EC in bank 0's copy (and $F4 at
hack_delay's dec bc, $E4, $E3 and $DB at the other loops), nothing else in bank 0 changed, and the ROM ran to its end. The same ROM with the title
of a game that sums its bank 0 (hack_nodelay) must keep bank 0 as it is. A $FC and a $EC that stand at no loop
must hang, as they do without the hacks. With --base-emu (a build
without the hacks, or any other build): every record is the same in both, i.e. the hacks change neither a
register, a flag nor the time a loop takes; the busy cycles of both runs are printed. Exit status 1 on a
failure."""
import argparse, hashlib, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import Harness, Satoru, symbols
from idlescantest import Asm

REC = 13


def build(nodelay=False, stray=0xFC):
    """-> ROM, {address: byte expected in bank 0's copy}. nodelay: the ROM as a game that sums its bank 0
    (gamespecific.s hack_nodelay knows Shengui Diguo Zhi Emo Cheng by its title and two dec bc): nothing in
    bank 0 may change. stray: the opcode put, after the end, where no loop is ($FC or $EC): it must hang there"""
    a = Asm(0x150)
    want = {}
    here = lambda: a.org + len(a.b)
    a.db(0xF3, 0x31, 0xF0, 0xDF)                           # di; ld sp,$dff0
    a.db(0xAF, 0xEA, 0x00, 0xC0, 0xEA, 0x01, 0xC0)         # the interrupt counts [$c000], [$c001] = 0
    a.db(0xEA, 0xF5, 0xC0)
    a.db(0x3E, 0x00, 0xEA, 0xF0, 0xC0, 0x3E, 0xC1, 0xEA, 0xF1, 0xC0)   # records from $c100 (pointer at $c0f0)
    a.db(0xAF, 0xE0, 0x06, 0x3E, 0x05, 0xE0, 0x07)         # TMA = 0, TAC = 5
    a.db(0x3E, 0x05, 0xE0, 0xFF, 0xAF, 0xE0, 0x0F, 0xFB)   # IE = VBlank, timer; IF = 0; ei
    for src, dst in (("hsrc", 0xFF90), ("dsrc", 0xFFA0), ("rsrc", 0xC800)):  # the routines for HRAM and RAM
        a.db(0x21); a.fix.append((len(a.b), src, "a")); a.db(0, 0)
        a.db(0x11, dst & 0xFF, dst >> 8, 0x06, 0x10)
        a.label("cp" + src); a.db(0x2A, 0x12, 0x13, 0x05); a.jr(0x20, "cp" + src)
    a.db(0x3E, 0x03, 0xEA, 0xF3, 0xC0)                     # three times round
    a.label("round")
    k = [0]

    def rec():
        a.db(0xCD); a.fix.append((len(a.b), "record", "a")); a.db(0, 0)

    def loop(body, patched=0xFC):
        n = "t%d" % k[0]; k[0] += 1
        a.label(n); a.db(*body)
        if patched is not None:
            want[here()] = patched
        a.jr(0x20, n)

    # ld r,n / [nop ...] dec r / jr nz for every register; the carry must stay as it was
    for i, (ld, dec) in enumerate([(0x06, 0x05), (0x0E, 0x0D), (0x16, 0x15), (0x1E, 0x1D), (0x26, 0x25), (0x2E, 0x2D), (0x3E, 0x3D)]):
        a.db(0x37 if i & 1 else 0xA7)                      # scf / and a
        a.db(ld, [0xF0, 0x00, 0x81, 0x33, 0x30, 0x18, 0x29][i])    # (L: 24 passes with two nops, the fewest taken)
        loop([0x00] * (i % 3) + [dec]); rec()
    # counts loaded in front of the loop that are too small to be worth a handler: 31 (dec r / jr nz alone), 23
    # (with nops, or with jp nz) and 15 (16 bit) stay
    a.db(0x06, 0x1F); loop([0x05], None); rec()                                              # 31: stays
    a.db(0x06, 0x20); loop([0x05]); rec()                                                    # 32: taken
    a.db(0x0E, 0x17); loop([0x00, 0x0D], None); rec()                                        # 23 with a nop: stays
    a.db(0x11, 0x0F, 0x00); loop([0x1B, 0x7A, 0xB3], None); rec()
    a.db(0x11, 0x10, 0x00); loop([0x1B, 0x7A, 0xB3]); rec()
    a.db(0x01, 0x0E, 0x01); loop([0x0B, 0x78, 0xB7], None); rec()                           # the high byte alone: 15 passes
    a.db(0x06, 0x17); a.label("short"); a.db(0x18, 0x00, 0x05); a.jp(0xC2, "short"); rec()
    a.db(0x0E, 0x80, 0xCD); a.fix.append((len(a.b), "sub3", "a")); a.db(0, 0); rec()      # dec c / jr nz / ret
    a.db(0x11, 0x00, 0x0C); loop([0, 0, 0, 0x1B, 0x7A, 0xB3]); rec()                        # nop x 3 / dec de / ld a,d / or e
    a.db(0x01, 0x56, 0x04); loop([0x0B, 0x78, 0xB7]); rec()                                 # dec bc / ld a,b / or a
    a.db(0x21, 0x21, 0x03); loop([0x2B, 0x7D, 0xB4]); rec()                                 # dec hl / ld a,l / or h
    a.db(0x11, 0x01, 0x02); loop([0x00, 0x1B, 0x7B, 0xB2]); rec()                           # nop / dec de / ld a,e / or d
    a.db(0x01, 0x00, 0x03); loop([0, 0, 0, 0, 0, 0x0B, 0x79, 0xB0]); rec()                  # nop x 5 / dec bc / ld a,c / or b
    a.db(0x06, 0x40); a.label("chain"); a.db(*([0x18, 0x00] * 5), 0x05)                     # jr +0 x 5 / dec b / jp nz
    want[here()] = 0xEC; a.jp(0xC2, "chain"); rec()
    a.db(0x16, 0x00); a.label("self"); a.db(0x15); want[here()] = 0xEC; a.jp(0xC2, "self"); rec()   # dec d / jp nz to itself
    a.db(0x0E, 0x50, 0xCD); a.fix.append((len(a.b), "sub4", "a")); a.db(0, 0); rec()        # dec c / jp nz / ret
    a.db(0x3E, 0x60, 0x57); a.label("bare"); a.db(0x15); a.jp(0xC2, "bare"); a.db(0x00); rec()   # no ld r,n, no ret: stays
    a.db(0x01, 0x89, 0x07, 0xEF); rec()                                                     # rst $28
    a.db(0x01, 0x34, 0x02); want[here()] = 0xF4; loop([0x0B, 0x78, 0xB1], None); rec()      # hack_delay's
    a.db(0x3E, 0x55, 0x47); loop([0x05], None); a.db(0x00); rec()                           # no ld r,n, no ret: stays
    a.db(0x06, 0x20, 0xAF); loop([0x3C, 0x05], None); rec()                                 # does work: stays
    # the loop without an end inc (hl) / jr: the VBlank routine takes the ROM out of it, as below. The carry must
    # stay; HL once in $C000-$CFFF, once in $D000-$DFFF, and once in HRAM (taken, but run pass by pass); the byte
    # counted goes into B for a second record
    for i, nn in enumerate((0xC0EA, 0xD0EA, 0xFFA8)):
        n = "il%d" % i
        a.db(0x3E); a.fix.append((len(a.b), n + "c", "l")); a.db(0, 0xEA, 0xF6, 0xC0)
        a.db(0x3E); a.fix.append((len(a.b), n + "c", "h")); a.db(0, 0xEA, 0xF7, 0xC0)
        a.db(0x3E, 0x01, 0xEA, 0xF4, 0xC0)
        a.db(0x21, nn & 0xFF, nn >> 8, 0x37 if i & 1 else 0xA7)
        a.label(n); a.db(0x34)
        want[here()] = 0xDB; a.jr(0x18, n)
        a.label(n + "c"); rec()
        a.db(0x7E, 0x47); rec()
    # hack_cntwait: ld a,(nn) / inc a / ld (nn),a / ldh a,(m) / and a / jr z, until the VBlank routine sets (m);
    # the count goes into B for the record. The same with or a is not taken (one such loop a game)
    for i, test in enumerate((0xA7, 0xB7)):
        a.db(0xAF, 0xE0, 0x88, 0xEA, 0xE0 + i, 0xC0)
        n = "cw%d" % i; a.label(n)
        if i == 0:
            want[here()] = 0xE4
        a.db(0xFA, 0xE0 + i, 0xC0, 0x3C, 0xEA, 0xE0 + i, 0xC0, 0xF0, 0x88, test); a.jr(0x28, n)
        a.db(0xFA, 0xE0 + i, 0xC0, 0x47); rec()
    # the loop without an end, ld a,n / ld hl,nn / add a,(hl) / ld (hl),a / jr: the VBlank routine takes the ROM out
    # of it (it returns to the address at $c0f6 when ($c0f4) is set). Once in $C000-$CFFF, once in $D000-$DFFF
    for i, nn in enumerate((0xC0E8, 0xD0E8)):
        n = "st%d" % i
        a.db(0x3E); a.fix.append((len(a.b), n + "c", "l")); a.db(0, 0xEA, 0xF6, 0xC0)
        a.db(0x3E); a.fix.append((len(a.b), n + "c", "h")); a.db(0, 0xEA, 0xF7, 0xC0)
        a.db(0x3E, 0x01, 0xEA, 0xF4, 0xC0)
        a.label(n); a.db(0x3E, 0xD9, 0x21, nn & 0xFF, nn >> 8, 0x86, 0x77)
        want[here()] = 0xE3; a.jr(0x18, n)
        a.label(n + "c"); rec()
    a.db(0xCD, 0x90, 0xFF); rec()                                                           # the routine in HRAM
    a.db(0x3E, 0xC1, 0xCD, 0xA0, 0xFF); rec()                                               # the sprite DMA routine in HRAM
    a.db(0x06, 0x30, 0xCD, 0x00, 0xC8); rec()                                               # and the one in RAM
    a.db(0xFA, 0xF3, 0xC0, 0x3D, 0xEA, 0xF3, 0xC0); a.jp(0xC2, "round")
    a.db(0xCD, 0x00, 0x40)                                 # the loops in the other ROM bank, below
    a.db(0x3E, 0xA5, 0xEA, 0xF2, 0xC0)                     # the end: [$c0f2] = $a5
    # then an opcode of the hacks where no loop is, Z clear: it must hang as an instruction that is none does,
    # and [$c0f5] stays 0
    a.db(0xB7, 0x00, stray)
    t = here() + 2                                         # as a jr nz or a jp nz it would go on here
    a.db(*([0x00, 0x00] if stray == 0xFC else [t & 0xFF, t >> 8]))
    a.db(0x3E, 0x5A, 0xEA, 0xF5, 0xC0)
    a.label("end"); a.db(0x76, 0x00); a.jr(0x18, "end")
    a.label("sub3"); a.db(0x0D); want[here()] = 0xFC; a.jr(0x20, "sub3"); a.db(0xC9)
    a.label("sub4"); a.db(0x0D); want[here()] = 0xEC; a.jp(0xC2, "sub4"); a.db(0xC9)
    a.label("hsrc"); a.db(0x3E, 0x30); a.label("hl"); a.db(0x3D); want[here()] = 0xFC; a.jr(0x20, "hl"); a.db(0x00, 0xC9)
    a.label("rsrc"); a.db(0x18, 0x00, 0x18, 0x00, 0x05); want[here()] = 0xEC; a.jp(0xC2, "rsrc"); a.db(0xC9)
    # ldh ($46),a / ld a,$28 / dec a / jr nz / ret: FF46_W runs this wait at once, its jr nz stays
    a.label("dsrc"); a.db(0xE0, 0x46, 0x3E, 0x28); a.label("dl"); a.db(0x3D); a.jr(0x20, "dl"); a.db(0xC9)
    a.label("record")
    a.db(0xE5, 0xD5, 0xC5, 0xF5)                           # push hl, de, bc, af
    a.db(0xFA, 0xF0, 0xC0, 0x6F, 0xFA, 0xF1, 0xC0, 0x67)
    for _ in range(4):
        a.db(0xD1, 0x73, 0x23, 0x72, 0x23)                 # pop de; ld [hl],e; inc hl; ld [hl],d; inc hl
    a.db(0xFA, 0x00, 0xC0, 0x22, 0xFA, 0x01, 0xC0, 0x22, 0xF0, 0x44, 0x22, 0xF0, 0x04, 0x22, 0xF0, 0x05, 0x22)
    a.db(0x7D, 0xEA, 0xF0, 0xC0, 0x7C, 0xEA, 0xF1, 0xC0, 0xC9)
    a.label("vb"); a.db(0xF5, 0xE5, 0xFA, 0x00, 0xC0, 0x3C, 0xEA, 0x00, 0xC0, 0x3E, 0x01, 0xE0, 0x88)
    a.db(0xFA, 0xF4, 0xC0, 0xA7); a.jr(0x28, "vbe")        # ($c0f4) set: clear it, return to the address at $c0f6
    a.db(0xAF, 0xEA, 0xF4, 0xC0, 0xF8, 0x04, 0xFA, 0xF6, 0xC0, 0x22, 0xFA, 0xF7, 0xC0, 0x77)
    a.label("vbe"); a.db(0xE1, 0xF1, 0xD9)
    a.label("tm"); a.db(0xF5, 0xFA, 0x01, 0xC0, 0x3C, 0xEA, 0x01, 0xC0, 0xF1, 0xD9)
    lohi = [f for f in a.fix if f[2] in "lh"]
    a.fix = [f for f in a.fix if f[2] not in "lh"]
    code = bytearray(a.link())
    for at, l, k in lohi:
        code[at] = a.lab[l] & 0xFF if k == "l" else a.lab[l] >> 8
    code = bytes(code)
    rom = bytearray(0x8000)
    rom[0x28:0x2E] = bytes([0x0B, 0x78, 0xB1, 0x20, 0xFB, 0xC9])   # below $0100: not hack_delay's
    want[0x2B] = 0xFC
    rom[0x40:0x43] = bytes([0xC3, a.lab["vb"] & 0xFF, a.lab["vb"] >> 8])
    rom[0x50:0x53] = bytes([0xC3, a.lab["tm"] & 0xFF, a.lab["tm"] >> 8])
    rom[0x100:0x104] = bytes([0x00, 0xC3, 0x50, 0x01])
    rom[0x104:0x134] = bytes.fromhex("ceed6666cc0d000b03730083000c000d0008111f8889000edccc6ee6ddddd999"
                                     "bbbb67636e0eecccdddc999fbbb9333e")
    rom[0x134:0x13D] = b"DELAYTEST"
    rom[0x150:0x150 + len(code)] = code
    assert 0x150 + len(code) < 0x800, len(code)
    rom[0x1000:0x1004] = bytes([0x99, 0x3D, 0x20, 0xFD])   # data: dec a / jr nz without ld a,n or ret
    rom[0x1010:0x1016] = bytes([0x99, 0x05, 0xC2, 0x10, 0x10, 0x99])   # data: dec b / jp nz to another place
    # ld ($C205),a / ld a,$10 at $103D, which reads as dec b / jp nz,$103E from its second byte on (Arthur's
    # Absolutely Fun Day! has that at $153D): the operand stays
    rom[0x103D:0x1043] = bytes([0xEA, 0x05, 0xC2, 0x3E, 0x10, 0x99])
    # $4000, the ROM's second half: delay loops that count a pair down, which quickhackfinder takes where it
    # meets them (speedhack.c find_delay): long ones, so that it does; one that does work stays
    b = Asm(0x4000)
    k2 = [0]

    def loop2(load, body):
        b.db(*load); n = "b%d" % k2[0]; k2[0] += 1
        b.label(n); b.db(*body); b.jr(0x20, n)
        b.db(0xCD, a.lab["record"] & 0xFF, a.lab["record"] >> 8)

    loop2([0x37, 0x11, 0x00, 0x60], [0, 0, 0, 0x1B, 0x7A, 0xB3])           # scf; nop x 3 / dec de / ld a,d / or e
    loop2([0xA7, 0x01, 0x34, 0x52], [0x0B, 0x78, 0xB1])                    # and a; dec bc / ld a,b / or c
    loop2([0x21, 0x21, 0x43], [0x2B, 0x7D, 0xB4])                          # dec hl / ld a,l / or h
    loop2([0x01, 0x00, 0x30], [0, 0, 0, 0, 0, 0x0B, 0x79, 0xB0])           # nop x 5 / dec bc / ld a,c / or b
    loop2([0x11, 0x55, 0x66], [0x00, 0x1B, 0x7A, 0xB7])                    # nop / dec de / ld a,d / or a
    loop2([0x06, 0x00, 0x11, 0x00, 0x20], [0x04, 0x1B, 0x7A, 0xB3])        # inc b in it: stays
    b.db(0xC9)
    code2 = b.link()
    rom[0x4000:0x4000 + len(code2)] = code2
    if nodelay:
        rom[0x134:0x143] = b"EMO  -by WS    "
        rom[0x13B1] = rom[0x13B9] = 0x0B
        want = {}
    return bytes(rom), want


def run(emu, elf, rom_path, out):
    data = open(emu, "rb").read() + open(rom_path, "rb").read()
    p = os.path.join(out, hashlib.sha1(data).hexdigest()[:16] + ".gba")
    open(p, "wb").write(data)
    h = Harness(p)
    try:
        g = Satoru(h, symbols(elf))
        s = g.s
        g.boot()
        h.stats()
        found = None if "speedhack_b_words" not in s else False
        for _ in range(4000):
            if g.gb_read(0xC0F2, 1)[0] == 0xA5:
                break
            h.stepframes(1)
            if found is False and (h.u32(s["speedhack_b1"]) == h.u32(s["speedhack_b_words"] + 8) or
                                   h.u32(s["speedhack_b2"]) == h.u32(s["speedhack_b_words"] + 12)):
                found = True        # quickhackfinder has a delay loop of the other bank (its instruction is in)
        else:
            return None
        total, idle = h.stats()
        h.frames(30)
        return dict(ram=g.gb_read(0xC000, 0x800), bank0=g.gb_read(0x0000, 0x4000), busy=total - idle, found=found)
    finally:
        h.close()


def build_wait(nz):
    """-> ROM: a wait loop in bank 0 each frame (ldh a,($85) / and a / jr z; nz: ... / xor 1 / jr nz, the kind of
    branch a delay loop has), and every 32nd frame eight delays of a frame in bank 1 (ld de,$09C4 / dec de /
    ld a,d / or e / jr nz), as Dai-2-Ji Super Robot Taisen G's"""
    a = Asm(0x150)
    a.db(0xF3, 0x31, 0xF0, 0xDF, 0xAF, 0xE0, 0x85, 0xEA, 0x00, 0xC0, 0x3E, 0x01, 0xEA, 0x00, 0x20)
    a.db(0x3E, 0x01, 0xE0, 0xFF, 0xAF, 0xE0, 0x0F, 0xFB)
    a.label("main")
    a.jp(0xCD, "waitvb")
    a.db(0x21, 0x00, 0xC0, 0x34, 0x7E, 0xE6, 0x1F); a.jr(0x20, "main")
    a.db(0x06, 0x08)
    a.label("dl"); a.db(0xC5, 0xCD, 0x00, 0x40, 0xC1, 0x05); a.jr(0x20, "dl")
    a.jr(0x18, "main")
    a.label("waitvb")
    a.label("wl")
    if nz:
        a.db(0xF0, 0x85, 0xEE, 0x01); a.jr(0x20, "wl")
    else:
        a.db(0xF0, 0x85, 0xA7); a.jr(0x28, "wl")
    a.db(0xAF, 0xE0, 0x85, 0xC9)
    a.label("vb"); a.db(0xF5, 0x3E, 0x01, 0xE0, 0x85, 0xF1, 0xD9)
    code = a.link()
    rom = bytearray(0x10000)
    rom[0x40:0x43] = bytes([0xC3, a.lab["vb"] & 0xFF, a.lab["vb"] >> 8])
    rom[0x48] = 0xD9
    rom[0x100:0x104] = bytes([0x00, 0xC3, 0x50, 0x01])
    rom[0x104:0x134] = bytes.fromhex("ceed6666cc0d000b03730083000c000d0008111f8889000edccc6ee6ddddd999"
                                     "bbbb67636e0eecccdddc999fbbb9333e")
    rom[0x134:0x13D] = b"DELAYWAIT"
    rom[0x147] = 0x01
    rom[0x148] = 0x01
    rom[0x150:0x150 + len(code)] = code
    rom[0x4000:0x4009] = bytes([0x11, 0xC4, 0x09, 0x1B, 0x7A, 0xB3, 0x20, 0xFB, 0xC9])
    return bytes(rom)


def build_two():
    """-> ROM: two wait loops 21 bytes apart in bank 0 (Tsuri Sensei's), "ld a,($C236) / and a / jr nz" until
    VBlank and, from the 100th frame on, "ld a,($C239) / and a / jr z" until line 70"""
    a = Asm(0x150)
    a.db(0xF3, 0x31, 0xF0, 0xDF, 0xAF, 0xEA, 0x00, 0xC0, 0x3E, 70, 0xE0, 0x45, 0x3E, 0x40, 0xE0, 0x41)
    a.db(0x3E, 0x03, 0xE0, 0xFF, 0xAF, 0xE0, 0x0F, 0xFB)
    a.label("main")
    a.jp(0xCD, "w1")
    a.db(0xFA, 0x00, 0xC0, 0xFE, 100); a.jr(0x38, "only1")
    a.jp(0xCD, "w2"); a.jr(0x18, "main")
    a.label("only1"); a.db(0x21, 0x00, 0xC0, 0x34)
    a.jr(0x18, "main")
    a.label("w1"); a.db(0x3E, 0x01, 0xEA, 0x36, 0xC2)
    a.label("l1"); a.db(0xFA, 0x36, 0xC2, 0xA7); a.jr(0x20, "l1")
    a.db(0xC9)
    a.label("w2"); a.db(0xAF, 0xEA, 0x39, 0xC2); a.jr(0x18, "w2b")
    a.db(*[0x00] * 7)
    a.label("w2b"); a.db(0xF5)
    a.label("l2"); a.db(0xFA, 0x39, 0xC2, 0xA7); a.jr(0x28, "l2")
    a.db(0xF1, 0xC9)
    a.label("vb"); a.db(0xF5, 0xAF, 0xEA, 0x36, 0xC2, 0xF1, 0xD9)
    a.label("st"); a.db(0xF5, 0x3E, 0x01, 0xEA, 0x39, 0xC2, 0xF1, 0xD9)
    code = a.link()
    assert a.lab["l2"] - a.lab["l1"] == 21
    rom = bytearray(0x8000)
    rom[0x40:0x43] = bytes([0xC3, a.lab["vb"] & 0xFF, a.lab["vb"] >> 8])
    rom[0x48:0x4B] = bytes([0xC3, a.lab["st"] & 0xFF, a.lab["st"] >> 8])
    rom[0x100:0x104] = bytes([0x00, 0xC3, 0x50, 0x01])
    rom[0x104:0x134] = bytes.fromhex("ceed6666cc0d000b03730083000c000d0008111f8889000edccc6ee6ddddd999"
                                     "bbbb67636e0eecccdddc999fbbb9333e")
    rom[0x134:0x13C] = b"TWOWAITS"
    rom[0x150:0x150 + len(code)] = code
    return bytes(rom)


def run_wait(emu, elf, rom, out):
    """-> of 800 frames, those in which the wait loop had one of quickhackfinder's two hacks, and the delay loop"""
    data = open(emu, "rb").read() + rom
    p = os.path.join(out, hashlib.sha1(data).hexdigest()[:16] + ".gba")
    open(p, "wb").write(data)
    h = Harness(p)
    try:
        s = symbols(elf)
        g = Satoru(h, s)
        g.boot()
        g.run_gb_frames(160)
        wait = delay = both = 0
        for _ in range(800):
            h.stepframes(1)
            pcs = [h.u32(s["_speedhack_pc"]), h.u32(s["_speedhack_pc2"])]
            wait += any(0 < x < 0x08000000 for x in pcs)
            delay += any(x >= 0x08000000 for x in pcs)
            both += all(0 < x < 0x08000000 for x in pcs)
        return wait, delay, both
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
    rom, want = build()
    rp = os.path.join(a.out, "delaytest.gb")
    open(rp, "wb").write(rom)
    bad = 0
    new = run(a.emu, a.elf, rp, a.out)
    if new is None:
        print("FAIL  the ROM did not run to its end")
        return 1
    n = (new["ram"][0xF0] | new["ram"][0xF1] << 8) - 0xC100
    print("ok    the ROM ran to its end: %d records" % (n // REC))
    got = {i: new["bank0"][i] for i in range(0x4000) if new["bank0"][i] != rom[i]}
    if got == want:
        print("ok    bank 0: %d loops taken ($FC %d, $EC %d, $F4 %d, $E4 %d, $E3 %d, $DB %d), nothing else changed" %
              (len(got), sum(v == 0xFC for v in got.values()), sum(v == 0xEC for v in got.values()),
               sum(v == 0xF4 for v in got.values()), sum(v == 0xE4 for v in got.values()),
               sum(v == 0xE3 for v in got.values()), sum(v == 0xDB for v in got.values())))
    else:
        bad += 1
        print("FAIL  bank 0: expected " + ", ".join("%04x:%02x" % kv for kv in sorted(want.items())))
        print("      found    " + ", ".join("%04x:%02x" % kv for kv in sorted(got.items())))
    if new["found"] is not None:
        if new["found"]:
            print("ok    quickhackfinder took a delay loop in the other ROM bank")
        else:
            bad += 1
            print("FAIL  quickhackfinder took no delay loop in the other ROM bank")
    for op in (0xFC, 0xEC):
        r = new
        if op != 0xFC:
            rp3 = os.path.join(a.out, "delaytest_%02x.gb" % op)
            open(rp3, "wb").write(build(stray=op)[0])
            r = run(a.emu, a.elf, rp3, a.out)
        if r is not None and r["ram"][0xF5] == 0:
            print("ok    a $%02X that stands at no loop hangs" % op)
        else:
            bad += 1
            print("FAIL  a $%02X that stands at no loop does not hang: the ROM ran on" % op)
    if a.base_emu:
        base = run(a.base_emu, a.base_elf or a.elf, rp, a.out)
        if base is None:
            print("FAIL  the ROM did not run to its end on the base build")
            return 1
        diff = [i for i in range(0, max(n, 1), REC) if base["ram"][0x100 + i:0x100 + i + REC] != new["ram"][0x100 + i:0x100 + i + REC]]
        if diff or base["ram"][0xF0:0xF2] != new["ram"][0xF0:0xF2]:
            bad += 1
            print("FAIL  %d records differ from the base build (AF BC DE HL, VBlank and timer count, LY DIV TIMA):" % len(diff))
            for i in diff[:12]:
                print("      record %d: base %s  new %s" % (i // REC, base["ram"][0x100 + i:0x100 + i + REC].hex(),
                                                            new["ram"][0x100 + i:0x100 + i + REC].hex()))
        else:
            print("ok    all %d records are the same as on the base build" % (n // REC))
        print("      busy cycles: base %d, this build %d (%.1f %%)" % (base["busy"], new["busy"], 100.0 * new["busy"] / base["busy"]))
    # the same ROM as a game that sums its bank 0
    rom2, _ = build(nodelay=True)
    rp2 = os.path.join(a.out, "delaytest_nodelay.gb")
    open(rp2, "wb").write(rom2)
    new2 = run(a.emu, a.elf, rp2, a.out)
    if new2 is None:
        bad += 1
        print("FAIL  the ROM with the title of a game that sums its bank 0 did not run to its end")
    else:
        got2 = {i: new2["bank0"][i] for i in range(0x4000) if new2["bank0"][i] != rom2[i]}
        if got2:
            bad += 1
            print("FAIL  with the title of a game that sums its bank 0, bank 0 changed: " +
                  ", ".join("%04x:%02x" % kv for kv in sorted(got2.items())))
        else:
            print("ok    with the title of a game that sums its bank 0, nothing in bank 0 changed")
        if a.base_emu:
            base2 = run(a.base_emu, a.base_elf or a.elf, rp2, a.out)
            n2 = (new2["ram"][0xF0] | new2["ram"][0xF1] << 8) - 0xC100
            if base2 is None or base2["ram"][0x100:0x100 + max(n2, 1)] != new2["ram"][0x100:0x100 + max(n2, 1)] or base2["ram"][0xF0:0xF2] != new2["ram"][0xF0:0xF2]:
                bad += 1
                print("FAIL  that ROM's records differ from the base build")
            else:
                print("ok    that ROM's %d records are the same as on the base build" % (n2 // REC))
    # a delay loop in the other bank next to a wait loop: the wait loop keeps its hack
    if "delay_apply1" in symbols(a.elf):
        for nz in (0, 1):
            wait, delay, _ = run_wait(a.emu, a.elf, build_wait(nz), a.out)
            what = "a delay loop in the other bank and a wait loop with %s" % ("its kind of branch" if nz else "another branch")
            if wait >= 780 and delay >= (100 if nz else 400):
                print("ok    %s: the wait loop keeps its hack (%d of 800 frames; the delay loop has one in %d)" % (what, wait, delay))
            else:
                bad += 1
                print("FAIL  %s: the wait loop had its hack in %d of 800 frames, the delay loop in %d" % (what, wait, delay))
    # two wait loops close to each other: each gets a hack
    if "_speedhack_pc2" in symbols(a.elf):
        both = run_wait(a.emu, a.elf, build_two(), a.out)[2]
        if both >= 700:
            print("ok    two wait loops 21 bytes apart have a hack each (%d of 800 frames)" % both)
        else:
            bad += 1
            print("FAIL  two wait loops 21 bytes apart had a hack each in %d of 800 frames only" % both)
    print("%d failed" % bad if bad else "all passed")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
