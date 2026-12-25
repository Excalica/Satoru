#!/usr/bin/env python3
"""Self-test of the full screen's palettes by the line (fullscreen.s fs_palrec, fs_rowbuf), with ROMs made here.

    fspaltest.py --emu satoru.gba --elf satoru.elf --out DIR [--base-emu OLD.gba --base-elf OLD.elf] [--frames N]

Each ROM shows a still picture whose palettes change during the lines: 1, 3, 5, 6 or 8 of the CGB's, one of them in every
HBlank or in every third (and with the bank of tiles the emulator writes at the end of a frame dirty: the ROM rewrites 96 tiles
that are not on screen), all of the tiles over the sprites or none, and a GB's with BGP by the line. Two are flagged for the SGB
as well. Checked in full screen (Full):
  - the picture stands still for N GBA frames (330: once in 250 frames all the palettes are recorded). A game slower than
    real time has a line or two drawn while the GBA shows them now and then: up to three rows are only counted
  - with --base-emu: it is the one of the other build
  - back in the normal screen (R+Right three times) picture and border are what they were before."""
import argparse, hashlib, os, random, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pngdec
from coretest import cart
from harness import Harness, Satoru, symbols
from idlescantest import Asm

R, RIGHT = 0x100, 0x10


def cgb_rom(k, every, tiles, over, sgb=False):
    """k palettes, one written in every `every`-th line's HBlank (8 bytes, double speed)"""
    rnd = random.Random(k * 16 + every)
    body = bytearray(rnd.randrange(256) for _ in range(0x10000))
    a = Asm(0x150)
    a.db(0xF3, 0x31, 0xF0, 0xDF, 0x3E, 1, 0xE0, 0x4D, 0x10, 0x00)          # double speed
    a.label("v"); a.db(0xF0, 0x44, 0xFE, 0x90); a.jr(0x20, "v")
    a.db(0xAF, 0xE0, 0x40, 0xE0, 0x43, 0xE0, 0x42)

    def copy(d, s, n):
        a.db(0x21, d & 255, d >> 8, 0x11, s & 255, s >> 8, 0x01, n & 255, n >> 8)
        a.db(0x1A, 0x22, 0x13, 0x0B, 0x78, 0xB1, 0x20, 0xF8)
    copy(0x8000, 0x1000, 0x1000)
    copy(0x9800, 0x2000, 0x400)
    a.db(0x3E, 1, 0xE0, 0x4F); copy(0x9800, 0x2400, 0x400); a.db(0xAF, 0xE0, 0x4F)
    copy(0xFE00, 0x2800, 0xA0)
    a.db(0x3E, 0x80, 0xE0, 0x6A)
    for i in range(64):
        a.db(0x3E, rnd.randrange(256) & (0x7F if i & 1 else 0xFF), 0xE0, 0x6B)
    a.db(0x3E, 0x93, 0xE0, 0x40)
    a.label("main")
    a.label("w"); a.db(0xF0, 0x44, 0xFE, 0x91); a.jr(0x20, "w")
    a.db(0x3E, 0x80, 0xE0, 0x68, 0x21, 0x00, 0x29, 0x06, 64)               # all 8 palettes in VBlank
    a.label("p"); a.db(0x2A, 0xE0, 0x69, 0x05); a.jr(0x20, "p")
    if tiles:                                                              # 96 tiles that are not on screen, another byte each frame
        a.db(0xF0, 0x90, 0x2F, 0xE0, 0x90, 0x21, 0x00, 0x90, 0x11, 0x10, 0x00, 0x06, 96)
        a.label("t"); a.db(0x77, 0x19, 0x05); a.jr(0x20, "t")
    a.db(0x21, 0x40, 0x29)                                                 # hl = the lines' colours
    for n, ln in enumerate(range(8, 140, every)):
        if n == 0:
            a.label("a"); a.db(0xF0, 0x44, 0xFE, ln); a.jr(0x20, "a")
    a.db(0x0E, 0x69, 0x16, 8, 0x1E, 0)                                     # c = BCPD, d = line, e = palette
    a.label("l"); a.db(0xF0, 0x44, 0xBA); a.jr(0x20, "l")
    a.db(0x7B, 0x87, 0x87, 0x87, 0xF6, 0x80, 0xE0, 0x68)                   # BCPS = 80 | 8 * palette
    a.label("m3"); a.db(0xF0, 0x41, 0xE6, 3, 0xFE, 3); a.jr(0x20, "m3")
    a.label("m0"); a.db(0xF0, 0x41, 0xE6, 3); a.jr(0x20, "m0")
    a.db(*([0x2A, 0xE2] * 8))
    a.db(0x1C, 0x7B, 0xFE, k); a.jr(0x38, "s"); a.db(0x1E, 0)
    a.label("s"); a.db(0x7A, 0xC6, every, 0x57, 0xFE, 140); a.jr(0x38, "l")
    a.jp(0xC3, "main")
    for i in range(0x1000):                                                # tiles: every one a mix of the four colours
        body[0x1000 + i] = (i * 73 ^ i >> 3) & 0xFF
    for i in range(0x400):
        body[0x2000 + i] = (i * 5 + (i >> 5)) & 0x7F
        body[0x2400 + i] = (i & 7) | (0x80 if over and i % 3 == 0 else 0)
    for i in range(40):
        body[0x2800 + 4 * i:0x2804 + 4 * i] = bytes([20 + 14 * (i % 10), 20 + 33 * (i // 10) + i % 10, i, i & 7])
    for i in range(0x2900, 0x3A00):
        body[i] &= 0x7F if i & 1 else 0xFF
    code = a.link()
    assert 0x150 + len(code) < 0x1000
    rom = bytearray(cart("FSPAL%d%d%d%d" % (k, every, tiles, over), code, cgb=0x80, body=body))
    if sgb:
        rom[0x146], rom[0x14B] = 3, 0x33
        rom[0x14D] = (-sum(rom[0x134:0x14D]) - 25) & 0xFF
    return bytes(rom)


def dmg_rom(every, sgb=False):
    a = Asm(0x150)
    a.db(0xF3, 0x31, 0xF0, 0xDF)
    a.label("v"); a.db(0xF0, 0x44, 0xFE, 0x90); a.jr(0x20, "v")
    a.db(0xAF, 0xE0, 0x40, 0xE0, 0x43, 0xE0, 0x42)
    a.db(0x21, 0, 0x80, 0x11, 0, 0x10, 0x01, 0, 0x20, 0x1A, 0x22, 0x13, 0x0B, 0x78, 0xB1, 0x20, 0xF8)
    a.db(0x3E, 0x91, 0xE0, 0x40)
    a.label("main")
    a.label("w"); a.db(0xF0, 0x44, 0xFE, 0x91); a.jr(0x20, "w")
    a.db(0x3E, 0xE4, 0xE0, 0x47, 0x21, 0, 0x30, 0x16, 8)
    a.label("l"); a.db(0xF0, 0x44, 0xBA); a.jr(0x20, "l")
    a.db(0x2A, 0xE0, 0x47, 0x7A, 0xC6, every, 0x57, 0xFE, 140); a.jr(0x38, "l")
    a.jp(0xC3, "main")
    rnd = random.Random(every)
    body = bytearray(rnd.randrange(256) for _ in range(0x8000))
    for i in range(0x800):
        body[0x2800 + i] = (i * 5 + (i >> 5)) & 0x7F
    rom = bytearray(cart("FSPALGB%d" % every, a.link(), cgb=0, body=body))
    if sgb:
        rom[0x146], rom[0x14B] = 3, 0x33
        rom[0x14D] = (-sum(rom[0x134:0x14D]) - 25) & 0xFF
    return bytes(rom)


class Run:
    def __init__(self, emu, elf, rom, out):
        self.out = out
        data = open(emu, "rb").read() + rom
        p = os.path.join(out, hashlib.sha1(data).hexdigest()[:16] + ".gba")
        open(p, "wb").write(data)
        self.h, self.sy = Harness(p), symbols(elf)
        self.s = Satoru(self.h, self.sy)
        if self.h.until(self.sy["sgb_reset"], 600):   # (the menu's switch for the Satoru border: on)
            b = self.sy["g_satoru_border"]
            self.h.write(b, bytes([self.h.read(b, 1)[0] | 1]))
        self.s.boot()
        self.s.run_gb_frames(260, absolute=True, max_gba_frames=1500)

    def mode(self):                                   # the screen mode hotkey, R+Right
        for k, n in ((R, 4), (R | RIGHT, 6), (R, 4), (0, 90)):
            self.h.cmd("keys %x" % k)
            self.h.frames(n)
        return self.h.read(self.sy["stretchmode"], 1)[0]

    def shot(self):
        p = os.path.join(self.out, "shot.png")
        self.h.shot(p)
        return [[t[:3] for t in r] for r in pngdec.decode(p)[2]]


def rows(a, b):
    return sum(x != y for x, y in zip(a, b))


def one(emu, elf, rom, out, frames):
    r = Run(emu, elf, rom, out)
    try:
        before = r.shot()
        m = r.mode()
        seen, order = {}, []
        r.h.stats()
        f = r.s.gb_frame()
        for i in range(frames):
            r.h.stepframes(1)
            x = r.shot()
            order.append(repr(x))
            seen.setdefault(order[-1], x)
        first = seen[max(seen, key=order.count)]              # the usual picture
        d = [rows(seen[x], first) for x in order]
        odd, few = sum(n > 3 for n in d), sum(0 < n <= 3 for n in d)
        t, idle = r.h.stats()
        busy = (t - idle) / max(1, r.s.gb_frame() - f)
        back = [r.mode() for _ in range(3)]
        return dict(mode=m, before=before, full=first, odd=odd, few=few, busy=busy, back=back, after=r.shot())
    finally:
        r.h.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--emu", required=True)
    ap.add_argument("--elf", required=True)
    ap.add_argument("--base-emu")
    ap.add_argument("--base-elf")
    ap.add_argument("--out", required=True)
    ap.add_argument("--frames", type=int, default=330)
    ap.add_argument("--only", default="")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    roms = [("%d palettes, every line%s" % (k, ", tiles written" if t else ""), cgb_rom(k, 1, t, 0)) for k in (1, 3, 5, 6, 8) for t in (0, 1)]
    roms += [("8 palettes, every third line, tiles written", cgb_rom(8, 3, 1, 0)), ("3 palettes, tiles over the sprites", cgb_rom(3, 1, 1, 1)),
             ("8 palettes, tiles over the sprites", cgb_rom(8, 1, 1, 1)), ("8 palettes, SGB flag", cgb_rom(8, 1, 1, 0, True)),
             ("GB, BGP every line", dmg_rom(1)), ("GB, BGP every third line", dmg_rom(3)), ("GB, BGP every line, SGB flag", dmg_rom(1, True))]
    bad = 0
    for name, rom in roms:
        if a.only not in name:
            continue
        open(os.path.join(a.out, "%s.gbc" % name.replace(" ", "_").replace(",", "")), "wb").write(rom)
        x = one(a.emu, a.elf, rom, a.out, a.frames)
        e = []
        if x["mode"] != 1 or x["back"] != [2, 3, 0]:
            e.append("screen modes %r %r" % (x["mode"], x["back"]))
        if x["odd"]:
            e.append("%d of %d frames are other pictures" % (x["odd"], a.frames))
        if x["after"] != x["before"]:
            d = [(i, j) for i in range(160) for j in range(240) if x["after"][i][j] != x["before"][i][j]]
            e.append("the normal screen is not as before: %d dots, %d of them in the border" % (len(d), sum(not (8 <= i < 152 and 40 <= j < 200) for i, j in d)))
        t = "  (%d frames with up to three rows)" % x["few"] if x["few"] else ""
        if a.base_emu:
            y = one(a.base_emu, a.base_elf or a.elf, rom, a.out, 60)
            if y["full"] != x["full"]:
                e.append("%d rows are not those of the base build" % rows(y["full"], x["full"]))
            t += "  busy cycles a frame %d -> %d (%+.1f %%)" % (y["busy"], x["busy"], 100 * x["busy"] / y["busy"] - 100)
        bad += bool(e)
        print("%s  %s%s%s" % ("FAIL" if e else "ok  ", name, ": " + "; ".join(e) if e else "", t), flush=True)
    print("all passed" if not bad else "%d FAILED" % bad)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
