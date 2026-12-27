#!/usr/bin/env python3
"""Self-test of the MBC6 mapper (mappers.s mbc6_*; the only game with it is Net de Get - Minigame @ 100).

    mbc6test.py --emu satoru.gba --elf satoru.elf --out DIR

Satoru has no flash memory for it: the flash reads as erased, $FF everywhere, and its commands change nothing. A CGB
ROM made here (128 KB, every bank and both halves of a bank with bytes of their own) checks that and the ROM banks:
  - the flash in both 8 KB windows ($4000 and $6000): all 16 KB read $FF
  - a general DMA to VRAM from $4FF0 and from $6FF0, across the middle of a window: $FF
  - after the flash commands for erasing a sector and for writing a page, and after some writes: still $FF
  - ROM bank 3 at $4000 and bank 5 at $6000 afterwards: their own bytes, at the start, the middle and the end
Exit status 1 on a failure."""
import argparse, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import Harness, Satoru, symbols
from idlescantest import Asm

BANK = 0x2000


def build():
    rom = bytearray(b"".join(bytes((b * 16 + (i >> 12) * 8 + (i & 7)) & 0xFF for i in range(BANK)) for b in range(16)))
    a = Asm(0x150)
    ld = lambda at, v: a.db(0x3E, v, 0xEA, at & 0xFF, at >> 8)          # ld a,v; ld [at],a
    ldh = lambda reg, v: a.db(0x3E, v, 0xE0, reg)                       # ld a,v; ldh [reg],a

    def all_and(to, name):                                              # [to] = the AND of $4000-$7FFF
        a.db(0x21, 0x00, 0x40, 0x16, 0xFF)                              # ld hl,$4000; ld d,$ff
        a.label(name); a.db(0x2A, 0xA2, 0x57, 0x7C, 0xFE, 0x80)         # ld a,[hl+]; and d; ld d,a; ld a,h; cp $80
        a.jr(0x20, name); a.db(0x7A, 0xEA, to & 0xFF, to >> 8)          # jr nz; ld a,d; ld [to],a

    a.db(0xF3, 0x31, 0xFF, 0xDF)                                        # di; ld sp,$dfff
    ld(0x2800, 8); ld(0x3800, 8)                                        # flash in both windows
    all_and(0xC000, "r1")
    a.label("vb"); a.db(0xF0, 0x44, 0xFE, 0x90); a.jr(0x20, "vb")       # line 144: LCD off
    ldh(0x40, 0)
    for src, dst in ((0x4FF0, 0x8000), (0x6FF0, 0x8020)):               # 32 bytes each
        ldh(0x51, src >> 8); ldh(0x52, src & 0xFF); ldh(0x53, dst >> 8 & 0x1F); ldh(0x54, dst & 0xFF); ldh(0x55, 1)
    ld(0x0C00, 1); ld(0x1000, 1)                                        # flash and writes to it on
    for at, v in ((0x7555, 0xAA), (0x6AAA, 0x55), (0x7555, 0x80), (0x7555, 0xAA), (0x6AAA, 0x55), (0x4000, 0x30),
                  (0x7555, 0xAA), (0x6AAA, 0x55), (0x7555, 0xA0), (0x4000, 0x12), (0x5000, 0x34), (0x6000, 0x56),
                  (0x7FFF, 0x78), (0x4000, 0xF0)):
        ld(at, v)
    all_and(0xC001, "r2")
    ld(0x2800, 0); ld(0x2000, 3); ld(0x3800, 0); ld(0x3000, 5)          # ROM banks 3 and 5
    for n, at in enumerate((0x4000, 0x5000, 0x5FFF, 0x6000, 0x7000, 0x7FFF)):
        a.db(0xFA, at & 0xFF, at >> 8, 0xEA, 2 + n, 0xC0)               # ld a,[at]; ld [$c002+n],a
    ld(0xC010, 0xAA)
    a.label("end"); a.jr(0x18, "end")
    code = a.link()
    want = [rom[b * BANK + o] for b in (3, 5) for o in (0, 0x1000, 0x1FFF)]
    rom[0x100:0x104] = b"\x00\xC3\x50\x01"                              # nop; jp $0150
    rom[0x104:0x134] = bytes.fromhex("ceed6666cc0d000b03730083000c000d0008111f8889000edccc6ee6ddddd999"
                                     "bbbb67636e0eecccdddc999fbbb9333e")
    rom[0x134:0x150] = bytes(0x1C)
    rom[0x134:0x13D] = b"MBC6 TEST"
    rom[0x143], rom[0x147], rom[0x148], rom[0x149] = 0xC0, 0x20, 2, 3
    s = 0
    for v in rom[0x134:0x14D]: s = (s - v - 1) & 0xFF
    rom[0x14D] = s
    rom[0x150:0x150 + len(code)] = code
    return bytes(rom), want


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--emu", required=True)
    ap.add_argument("--elf", required=True)
    ap.add_argument("--out", required=True)
    o = ap.parse_args()
    os.makedirs(o.out, exist_ok=True)
    rom, want = build()
    gba = os.path.join(o.out, "mbc6.gba")
    open(gba, "wb").write(open(o.emu, "rb").read() + rom)
    sav = os.path.join(o.out, "mbc6.sav")
    if os.path.exists(sav): os.remove(sav)
    syms = symbols(o.elf)
    h = Harness(gba, save=sav)
    Satoru(h, syms).boot()
    h.frames(120)
    ram, vram = h.read(syms["XGB_RAM"], 17), h.read(syms["XGB_VRAM"], 64)
    h.close()
    bad = 0
    for ok, what in ((ram[16] == 0xAA, "the ROM ran to its end"), (ram[0] == 0xFF, "flash reads $FF in both windows"),
                     (vram == b"\xFF" * 64, "DMA from the flash, across the middle of a window"),
                     (ram[1] == 0xFF, "flash after erasing and writing"), (list(ram[2:8]) == want, "ROM banks afterwards")):
        print("%-4s %s" % ("ok" if ok else "FAIL", what))
        bad += not ok
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
