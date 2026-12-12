#!/usr/bin/env python3
"""Self-test of the loops that poll HDMA5 (io.s FF55_R, FF55_poll, FF55_more).

    hdmatest.py --emu satoru.gba --elf satoru.elf --out DIR [--base-emu OLD.gba --base-elf OLD.elf]

A CGB ROM made here starts four HBlank DMAs a frame, at lines 10, 60, 100 and 140, and waits for their end
  - with a loop that FF55_poll does not know (Caesars Palace II's: ldh a,($55) / inc a / ret z / jr), twice, the
    second across VBlank
  - with one it knows (bit 7,a / jr z), which ends the line
  - or stops it after three lines with "res 7,(hl)", HL = $FF55, which needs the address it read kept
and adds LY and DIV after each wait, and HDMA5 after the res, to sums in work RAM.

Checked: the ROM does its 200 passes. With --base-emu: the sums and the 1 KB of VRAM the DMAs wrote are the same
as on the other build after the same number of frames, so the wait takes the same time on both (for the loop it
knows: the same number of lines); the busy cycles of both are printed. Exit status 1 on a failure."""
import argparse, hashlib, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import Harness, Satoru
from harness import symbols
from idlescantest import Asm


def build():
    a = Asm(0x150)
    a.db(0xF3, 0x31, 0xF0, 0xDF, 0xAF)
    for v in (0xC000, 0xC001, 0xC002, 0xC003, 0xC0F2):
        a.db(0xEA, v & 0xFF, v >> 8)
    a.label("main")

    def note(addr):
        a.db(0x21, addr & 0xFF, addr >> 8, 0x86, 0x77)                # ld hl,addr / add (hl) / ld (hl),a

    for k, ly in enumerate((10, 60, 100, 140)):
        a.label("w%d" % k); a.db(0xF0, 0x44, 0xFE, ly); a.jr(0x20, "w%d" % k)
        a.db(0x3E, 0x10, 0xE0, 0x51, 0xAF, 0xE0, 0x52, 0x3E, 0x88, 0xE0, 0x53, 0xAF, 0xE0, 0x54)
        a.db(0x3E, 0x80 | ((12 if k == 3 else 24) - 1), 0xE0, 0x55)   # $1000 -> $8800, 24 blocks (12 at line 140)
        if k == 1:
            a.label("k"); a.db(0xF0, 0x55, 0xCB, 0x7F); a.jr(0x28, "k")
        elif k == 2:
            a.label("r"); a.db(0xF0, 0x44, 0xFE, ly + 3); a.jr(0x20, "r")
            a.db(0x21, 0x55, 0xFF, 0xCB, 0xBE, 0xF0, 0x55); note(0xC002)
        else:
            a.jp(0xCD, "wait")
        a.db(0xF0, 0x44); note(0xC000)
        a.db(0xF0, 0x04); note(0xC001)
    a.db(0x21, 0x03, 0xC0, 0x34, 0x7E, 0xFE, 200); a.jr(0x20, "go")
    a.db(0x3E, 0xA5, 0xEA, 0xF2, 0xC0)
    a.label("stay"); a.jr(0x18, "stay")
    a.label("go"); a.jp(0xC3, "main")
    a.label("wait"); a.db(0xF0, 0x55, 0x3C, 0xC8); a.jr(0x18, "wait")
    code = a.link()
    rom = bytearray(0x8000)
    rom[0x40] = 0xD9
    rom[0x48] = 0xD9
    rom[0x100:0x104] = bytes([0x00, 0xC3, 0x50, 0x01])
    rom[0x104:0x134] = bytes.fromhex("ceed6666cc0d000b03730083000c000d0008111f8889000edccc6ee6ddddd999"
                                     "bbbb67636e0eecccdddc999fbbb9333e")
    rom[0x134:0x13C] = b"HDMATEST"
    rom[0x143] = 0x80
    rom[0x150:0x150 + len(code)] = code
    for i in range(0x1000, 0x1400):
        rom[i] = (i * 37 + 11) & 0xFF
    return bytes(rom)


def run(emu, elf, rom, out):
    data = open(emu, "rb").read() + rom
    p = os.path.join(out, hashlib.sha1(data).hexdigest()[:16] + ".gba")
    open(p, "wb").write(data)
    h = Harness(p)
    try:
        g = Satoru(h, symbols(elf))
        g.boot()
        h.stats()
        for n in range(1, 1500):
            h.stepframes(1)
            if g.gb_read(0xC0F2, 1)[0] == 0xA5:
                break
        else:
            return None
        total, idle = h.stats()
        return dict(frames=n, busy=total - idle, sums=g.gb_read(0xC000, 4), vram=g.gb_read(0x8800, 0x400))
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
    rom = build()
    open(os.path.join(a.out, "hdmatest.gbc"), "wb").write(rom)
    bad = 0
    new = run(a.emu, a.elf, rom, a.out)
    if new is None:
        print("FAIL  the ROM did not do its 200 passes")
        return 1
    print("ok    the ROM did its 200 passes in %d frames" % new["frames"])
    if a.base_emu:
        base = run(a.base_emu, a.base_elf or a.elf, rom, a.out)
        if base is None:
            bad += 1
            print("FAIL  the ROM did not do its 200 passes on the base build")
        else:
            for what, key in (("frames", "frames"), ("sums of LY, DIV and HDMA5", "sums"), ("VRAM written", "vram")):
                if base[key] != new[key]:
                    bad += 1
                    print("FAIL  %s: not as on the base build" % what)
            if not bad:
                print("ok    frames, sums and VRAM as on the base build; busy cycles %d -> %d (%.1f %%)" % (
                    base["busy"], new["busy"], 100.0 * new["busy"] / base["busy"]))
    print("all passed" if not bad else "%d FAILED" % bad)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
