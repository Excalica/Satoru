#!/usr/bin/env python3
"""Self-test of four things in the core, each with a ROM made here.

    coretest.py --emu satoru.gba --elf satoru.elf --out DIR [--base-emu OLD.gba --base-elf OLD.elf] [--only bank,ly,sram,timer]

bank  HBlank DMA whose ROM bank is switched away before its block moves (io.s DoDma_hdma_long): 60 tiles a frame
      from bank 2, and bank 0, 3 or 2 mapped at $4000 right behind each block. Every tile in VRAM must be bank 2's.
ly    Loops that wait for a line and that FF44_R's hacks skip through: ldh a,(LY) with sub n / jr c, jr nc, jr nz, with
      add a,a / jr nc, jr c, and ld a,(hl) / cp n / jr c, jr nz with HL = LY. LY read behind each loop must be the line it
      waited for. Then a STAT interrupt at line 90 whose routine does not return, in a loop that waits for line 120.
sram  A 32 KB game's cart RAM (memory.s sram_W3, sram_W4), for MBC1, MBC3 and MBC5 and for 64 and 32 KB of GBA SRAM: four
      banks filled, 256 writes with the bank switched before each, and writes with cart RAM disabled. The emulated
      RAM must hold what a Game Boy's would, and with 64 KB of GBA SRAM its live copy too.
timer Timer interrupts in 60 frames, with TMA so near $FF that more ticks come in a line than it leaves to count, too
      (timeout.s checkTimerIRQ): as many as on a Game Boy, but not more than one a line.

With --base-emu the busy cycles of both builds are printed, and in "ly" and "sram" the ROM's sums and frames are compared.
Exit status 1 on a failure."""
import argparse, hashlib, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pngdec
from harness import Harness, Satoru, symbols
from idlescantest import Asm

LOGO = bytes.fromhex("ceed6666cc0d000b03730083000c000d0008111f8889000edccc6ee6ddddd999bbbb67636e0eecccdddc999fbbb9333e")


def cart(name, code, size=0x8000, cgb=0x80, kind=0, ram=0, body=None):
    rom = bytearray(body or bytes(size))
    rom[0x40:0x60] = bytes(0x20)
    rom[0x40] = 0xD9
    rom[0x100:0x150] = bytes(0x50)
    rom[0x100:0x104] = bytes([0x00, 0xC3, 0x50, 0x01])
    rom[0x104:0x134] = LOGO
    rom[0x134:0x134 + len(name)] = name.encode()
    rom[0x143] = cgb
    rom[0x147], rom[0x148], rom[0x149] = kind, (len(rom) // 0x8000).bit_length() - 1, ram
    rom[0x150:0x150 + len(code)] = code
    rom[0x14D] = (-sum(rom[0x134:0x14D]) - 25) & 0xFF
    return bytes(rom)


class Run:
    def __init__(self, emu, elf, rom, out, sram_kb=0):
        data = open(emu, "rb").read() + rom
        p = os.path.join(out, hashlib.sha1(data).hexdigest()[:16])
        open(p + ".gba", "wb").write(data)
        if sram_kb and os.path.exists(p + ".sav"):
            os.remove(p + ".sav")
        self.h = Harness(p + ".gba", save=p + ".sav", sram_kb=sram_kb) if sram_kb else Harness(p + ".gba")
        self.s = symbols(elf)
        self.g = Satoru(self.h, self.s)
        self.g.boot()
        self.h.stats()

    def busy(self):
        t, i = self.h.stats()
        return t - i

    def done(self, addr, limit):                # until the ROM writes $A5 there -> GBA frames
        for n in range(1, limit):
            self.h.stepframes(1)
            if self.g.gb_read(addr, 1)[0] == 0xA5:
                return n
        return None


# ---- bank ----------------------------------------------------------------------------------------------------------
def bank_rom(bank):
    import random
    rnd = random.Random(11)
    body = bytearray(rnd.randrange(256) for _ in range(0x10000))
    body[:0x4000] = bytes(0x4000)
    a = Asm(0x150)
    a.db(0xF3, 0x31, 0xF0, 0xDF)
    a.label("v"); a.db(0xF0, 0x44, 0xFE, 0x91); a.jr(0x20, "v")
    a.db(0xAF, 0xE0, 0x40, 0x3E, 2, 0xEA, 0, 0x20, 0x3E, 0x91, 0xE0, 0x40, 0x16, 0)
    a.label("main")
    a.label("z"); a.db(0xF0, 0x44, 0xB7); a.jr(0x20, "z")
    for i in range(60):
        s, d = 0x4000 + 16 * i, 0x8000 + 16 * i
        a.label("l%d" % i); a.db(0xF0, 0x44, 0xFE, 2 * i); a.jr(0x20, "l%d" % i)
        a.db(0x3E, 2, 0xEA, 0, 0x20, 0x3E, s >> 8, 0x82, 0xE0, 0x51, 0x3E, s & 255, 0xE0, 0x52)    # source: D changes every frame
        a.db(0x3E, d >> 8, 0xE0, 0x53, 0x3E, d & 255, 0xE0, 0x54, 0x3E, 0x80, 0xE0, 0x55)
        a.label("h%d" % i); a.db(0xF0, 0x41, 0xE6, 3); a.jr(0x20, "h%d" % i)
        a.db(*([0] * 12), 0x3E, bank, 0xEA, 0, 0x20)                # its HBlank: on hardware the block has gone by
    a.db(0x7A, 0xEE, 8, 0x57)
    a.jp(0xC3, "main")
    return cart("BANKTEST", a.link(), cgb=0xC0, kind=0x19, body=body)


def bank_wrong(emu, elf, rom, out):
    r = Run(emu, elf, rom, out)
    while r.g.gb_frame() < 30:
        r.h.stepframes(1)
    wrong = []
    f = r.g.gb_frame()
    r.busy()
    for _ in range(10):
        r.h.stepframes(1)
        v = r.h.read(r.s["XGB_VRAM"], 960)
        wrong.append(sum(v[i:i + 16] not in (rom[0x8000 + i:0x8010 + i], rom[0x8800 + i:0x8810 + i]) for i in range(0, 960, 16)))
    busy = r.busy() / max(1, r.g.gb_frame() - f)
    r.h.close()
    return max(wrong), busy


def test_bank(a, say):
    for bank in (0, 3, 2):
        rom = bank_rom(bank)
        w, busy = bank_wrong(a.emu, a.elf, rom, a.out)
        t = "bank %d mapped behind each block: %d of 60 tiles wrong" % (bank, w)
        if a.base_emu:
            w0, busy0 = bank_wrong(a.base_emu, a.base_elf, rom, a.out)
            t += " (base: %d; busy cycles a frame %d -> %d)" % (w0, busy0, busy)
        say(not w, "bank", t)


# ---- ly ------------------------------------------------------------------------------------------------------------
LOOPS = [("sub 20 / jr c", 20), ("add a,a / jr nc", 128), ("add a,a / jr c", 0), ("sub 30 / jr nz", 30), ("(hl) cp 60 / jr c", 60),
         ("(hl) cp 70 / jr nz", 70), ("sub 100 / jr c", 100), ("sub 40 / jr nc", 0), ("a routine that does not return", 90)]


def ly_rom():
    a = Asm(0x150)
    a.db(0xF3, 0x31, 0xF0, 0xDF, 0xAF, 0x21, 0, 0xC0, 0x06, 64)
    a.label("clr"); a.db(0x22, 0x05); a.jr(0x20, "clr")
    a.db(0x3E, 90, 0xE0, 0x45, 0x3E, 0x40, 0xE0, 0x41, 0x3E, 2, 0xE0, 0xFF)      # LYC = 90, its interrupt
    a.label("main")
    a.label("z"); a.db(0xF0, 0x44, 0xB7); a.jr(0x20, "z")

    def note(i):                                # LY now: added up at $c000 + 2 i, and kept at $c020 + i
        a.db(0xF0, 0x44, 0xEA, 0x20 + i, 0xC0, 0x4F, 0x06, 0)
        a.db(0x21, 2 * i, 0xC0, 0x7E, 0x81, 0x22, 0x7E, 0x88, 0x77)

    def loop(i, op, n, jr, hl=False):
        if hl:
            a.db(0x21, 0x44, 0xFF)
        a.label("w%d" % i)
        a.db(*((0x7E,) if hl else (0xF0, 0x44)), *((op,) if n is None else (op, n)))
        a.jr(jr, "w%d" % i)
        note(i)
    loop(0, 0xD6, 20, 0x38)
    loop(1, 0x87, None, 0x30)
    loop(2, 0x87, None, 0x38)
    loop(3, 0xD6, 30, 0x20)
    loop(4, 0xFE, 60, 0x38, True)
    loop(5, 0xFE, 70, 0x20, True)
    loop(6, 0xD6, 100, 0x38)
    loop(7, 0xD6, 40, 0x30)
    a.db(0xAF, 0xE0, 0x0F, 0xFB)
    a.label("x"); a.db(0xF0, 0x44, 0xD6, 120); a.jr(0x38, "x")
    a.db(0xF3, 0x3E, 1, 0xEA, 0x30, 0xC0)       # not this way
    a.label("out")
    note(8)
    a.db(0x21, 0x3F, 0xC0, 0x34, 0x7E, 0xFE, 100); a.jr(0x20, "go")
    a.db(0x3E, 0xA5, 0xEA, 0x3E, 0xC0)
    a.label("stay"); a.jr(0x18, "stay")
    a.label("go"); a.jp(0xC3, "main")
    code = a.link()
    rom = bytearray(cart("LYTEST", code))
    rom[0x48:0x4C] = bytes([0xE1, 0xC3, a.lab["out"] & 255, a.lab["out"] >> 8])     # pop hl / jp out
    return bytes(rom)


def ly_run(emu, elf, rom, out):
    r = Run(emu, elf, rom, out)
    n = r.done(0xC03E, 1200)
    if n is None:
        r.h.close()
        return None
    busy = r.busy()
    m = r.g.gb_read(0xC000, 0x40)
    r.h.close()
    return dict(frames=n, busy=busy, sums=m[:18], last=m[0x20:0x29], wrong=m[0x30], n=100)


def test_ly(a, say):
    rom = ly_rom()
    x = ly_run(a.emu, a.elf, rom, a.out)
    if x is None:
        return say(False, "ly", "the ROM did not do its 100 passes")
    for i, (t, want) in enumerate(LOOPS):
        s = x["sums"][2 * i] | x["sums"][2 * i + 1] << 8
        say(s == want * 100 and not (i == 8 and x["wrong"]), "ly", "%s: LY behind it is %d in 100 passes%s" % (
            t, want, "" if s == want * 100 else ", but adds up to %d" % s))
    if a.base_emu:
        y = ly_run(a.base_emu, a.base_elf, rom, a.out)
        ok = y is not None and (y["frames"], y["sums"]) == (x["frames"], x["sums"])
        say(ok, "ly", "frames and sums as on the base build; busy cycles a frame %d -> %d" % (
            y["busy"] / y["frames"], x["busy"] / x["frames"]) if ok else "frames or sums not as on the base build: %r %r" % (x, y))


# ---- sram ----------------------------------------------------------------------------------------------------------
def sram_rom(kind):
    a = Asm(0x150)
    a.db(0xF3, 0x31, 0xF0, 0xDF, 0xAF, 0xEA, 0xF0, 0xC0, 0x3E, 0x0A, 0xEA, 0, 0)
    if kind == 3:
        a.db(0x3E, 1, 0xEA, 0, 0x60)            # MBC1: RAM banks
    a.db(0x0E, 0)                               # C = bank
    a.label("bank"); a.db(0x79, 0xEA, 0, 0x40, 0x21, 0, 0xA0)
    a.label("fill"); a.db(0x7C, 0x87, 0x87, 0x87, 0xAD, 0x81, 0x81, 0x81, 0x22, 0x7C, 0xFE, 0xC0); a.jr(0x20, "fill")      # (H * 8 ^ L) + 3 * bank
    a.db(0x0C, 0x79, 0xFE, 4); a.jr(0x20, "bank")
    a.db(0x21, 0, 0xB1)                         # $b100 + L = L ^ $5a, the bank L & 3 switched in before each write
    a.label("mix"); a.db(0x7D, 0xE6, 3, 0xEA, 0, 0x40, 0x7D, 0xEE, 0x5A, 0x77, 0x2C); a.jr(0x20, "mix")
    a.db(0xAF, 0xEA, 0, 0, 0x21, 0, 0xA0)       # disabled: these are lost
    a.label("off"); a.db(0x36, 0xEE, 0x2C); a.jr(0x20, "off")
    a.db(0x3E, 0x0A, 0xEA, 0, 0, 0xAF, 0xEA, 0, 0x40, 0x3E, 0x77, 0xEA, 0xFF, 0xBF, 0xAF, 0xEA, 0, 0)
    a.db(0x3E, 0xA5, 0xEA, 0xF0, 0xC0)
    a.label("stay"); a.jr(0x18, "stay")
    want = bytearray()
    for b in range(4):
        want += bytes(((((0xA0 + (i >> 8)) * 8 & 0xFF) ^ (i & 0xFF)) + 3 * b) & 0xFF for i in range(0x2000))
    for l in range(256):
        want[(l & 3) * 0x2000 + 0x1100 + l] = l ^ 0x5A
    want[0x1FFF] = 0x77
    return cart("SRAMTEST", a.link(), kind=kind, ram=3), bytes(want)


def sram_run(emu, elf, rom, out, kb):
    r = Run(emu, elf, rom, out, kb)
    n = r.done(0xC0F0, 600)
    busy = r.busy()
    r.h.stepframes(120)                          # (the live copy is written along; the auto save runs behind it)
    m = r.h.read(r.s["XGB_SRAM"], 0x8000)
    live = r.h.read(0x0E008000, 0x8000) if kb == 64 else None
    r.h.close()
    return n, busy, m, live


def test_sram(a, say):
    for kind, mbc in ((0x03, "MBC1"), (0x13, "MBC3"), (0x1B, "MBC5")):
        rom, want = sram_rom(kind)
        for kb in (64, 32):
            n, busy, m, live = sram_run(a.emu, a.elf, rom, a.out, kb)
            d = sum(x != y for x, y in zip(m, want))
            t = "%s, %d KB of GBA SRAM: " % (mbc, kb)
            t += "the ROM did not finish" if n is None else "%d of 32768 bytes wrong" % d
            ok = n is not None and not d
            if live is not None:
                d = sum(x != y for x, y in zip(live, want))
                t += ", %d in the live copy" % d
                ok = ok and not d
            if a.base_emu:
                n0, busy0, m0, _ = sram_run(a.base_emu, a.base_elf, rom, a.out, kb)
                t += " (frames %s -> %s, busy cycles %d -> %d, %+.1f %%)" % (n0, n, busy0, busy, 100.0 * busy / busy0 - 100)
                ok = ok and m0 == m
            say(ok, "sram", t)


# ---- timer ---------------------------------------------------------------------------------------------------------
def timer_rom(tac, tma, double):
    a = Asm(0x150)
    a.db(0xF3, 0x31, 0xF0, 0xDF)
    if double:
        a.db(0x3E, 1, 0xE0, 0x4D, 0x10, 0)      # KEY1, stop
    a.db(0x3E, 60, 0x47, 0x11, 0, 0)            # b = 60, de = 0
    a.label("start"); a.db(0xF0, 0x44, 0xFE, 144); a.jr(0x20, "start")
    a.db(0x3E, tma, 0xE0, 0x06, 0xE0, 0x05, 0x3E, tac, 0xE0, 0x07, 0xAF, 0xE0, 0x0F, 0x3E, 4, 0xE0, 0xFF, 0xFB)
    a.label("frame")
    a.label("leave"); a.db(0xF0, 0x44, 0xFE, 144); a.jr(0x28, "leave")
    a.label("wait"); a.db(0xF0, 0x44, 0xFE, 144); a.jr(0x20, "wait")
    a.db(0x05); a.jr(0x20, "frame")
    a.db(0xF3, 0x21, 0, 0xC0, 0x73, 0x23, 0x72, 0x3E, 0xA5, 0xEA, 0x3E, 0xC0)       # ($c000) = de
    a.label("stay"); a.jr(0x18, "stay")
    rom = bytearray(cart("TIMERTEST", a.link(), cgb=0xC0))
    rom[0x50:0x52] = bytes([0x13, 0xD9])        # inc de / reti
    return bytes(rom)


def test_timer(a, say):
    for tac, tma, double in ((7, 0xF0, 0), (4, 0xFF, 0), (7, 0xFE, 0), (5, 0xE0, 0), (7, 0xFF, 0), (6, 0xFC, 0), (5, 0xF0, 0),
                             (7, 0xFE, 1), (5, 0xC0, 1), (5, 0xE0, 1), (7, 0xFF, 1)):
        r = Run(a.emu, a.elf, timer_rom(tac, tma, double), a.out)
        n = r.done(0xC03E, 400)
        got = int.from_bytes(r.g.gb_read(0xC000, 2), "little") if n else 0
        r.h.close()
        gb = (4096, 262144, 65536, 16384)[tac & 3] * (1 + double) / (256 - tma) * 60 * 70224 / 4194304
        want = min(gb, 60 * 154)
        say(0.96 * want < got < 1.03 * want, "timer", "TAC %d, TMA $%02X%s: %d interrupts in 60 frames (GB %d, one a line %d)" % (
            tac, tma, ", double speed" if double else "", got, gb, 60 * 154))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--emu", required=True)
    ap.add_argument("--elf", required=True)
    ap.add_argument("--base-emu")
    ap.add_argument("--base-elf")
    ap.add_argument("--out", required=True)
    ap.add_argument("--only", default="bank,ly,sram,timer")
    a = ap.parse_args()
    a.base_elf = a.base_elf or a.elf
    os.makedirs(a.out, exist_ok=True)
    bad = [0]

    def say(ok, what, text):
        bad[0] += not ok
        print("%s  %s: %s" % ("ok  " if ok else "FAIL", what, text), flush=True)
    for t in a.only.split(","):
        dict(bank=test_bank, ly=test_ly, sram=test_sram, timer=test_timer)[t](a, say)
    print("all passed" if not bad[0] else "%d FAILED" % bad[0])
    return 1 if bad[0] else 0


if __name__ == "__main__":
    sys.exit(main())
