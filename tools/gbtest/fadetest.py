#!/usr/bin/env python3
"""Self-test of a change of scene through a black screen, in games slower than real time (lcd.s copy_gbc_palette_75, fullscreen.s fs_burst).

    fadetest.py --emu satoru.gba --elf satoru.elf --out DIR [--base-emu OLD.gba --base-elf OLD.elf]

A CGB ROM made here shows two still pictures in turn: other tiles, in the other tile area (LCDC bit 4), another map, scroll and
palettes. In between all palettes are black: tiles and map go to VRAM by DMA in two VBlanks, then LCDC, scroll and colours are
written in one. A copy in work RAM is its load; with six different ones, up to about half the speed, the GBA's vblank falls everywhere
in the frame. Every GBA frame must be black or one of the two pictures, in the normal screen and in full screen. What went wrong:
the new colours a GBA frame before the frame's registers (NASCAR 2000), and in full screen the colours first and the 144
lines after them, with the display ahead of the drawing (NASCAR 2000, Moorhuhn 3). A line or two that is drawn just as
the display passes is not counted (up to three rows).

And the border's colours (update_border_palette) must be on screen with the next vblank wherever the game's frame is: a CGB
game that is started once more after its SGB border came in had a black one (Dragon Quest Monsters, display_frame)."""
import argparse, os, random, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pngdec
from coretest import Run, cart
from idlescantest import Asm


def build(load):
    rnd = random.Random(5)
    body = bytearray(0x10000)
    for s in range(2):                                   # bank 1: $4000 tiles, $5000 map, $5800 palettes; bank 2 the other picture's
        o = 0x4000 * (s + 1)
        for t in range(128):
            a, b = rnd.randrange(256), rnd.randrange(256)
            for y in range(8):
                body[o + 16 * t + 2 * y] = a if y & 2 else a ^ 0xFF
                body[o + 16 * t + 2 * y + 1] = b if y & 4 else b ^ 0xFF
        for i in range(0x400):
            body[o + 0x1000 + i] = (i * (3 + 4 * s) + (i >> 5) * 7) & 0x7F
        for i in range(64):
            body[o + 0x1800 + i] = rnd.randrange(256) | (0x42 if i & 1 else 0x08)
            if i & 1:
                body[o + 0x1800 + i] &= 0x7F
    a = Asm(0x150)
    a.db(0xF3, 0x31, 0xF0, 0xDF, 0x3E, 1, 0xE0, 0x4D, 0x10, 0x00)                        # double speed
    a.db(0xAF, 0xE0, 0x90, 0xE0, 0x91, 0x3C, 0xEA, 0, 0x20, 0x3E, 0x91, 0xE0, 0x40, 0x3E, 1, 0xE0, 0xFF, 0xAF, 0xE0, 0x0F, 0xFB)

    def gdma(s, d, blocks):
        a.db(0x3E, s >> 8, 0xE0, 0x51, 0xAF, 0xE0, 0x52, 0x3E, d >> 8, 0xE0, 0x53, 0xAF, 0xE0, 0x54, 0x3E, blocks - 1, 0xE0, 0x55)
    a.label("main")
    a.db(0x76, 0x00, 0xF0, 0x90, 0x3C, 0xE0, 0x90)                                       # halt; n = [$ff90] + 1
    a.db(0xFE, 1); a.jr(0x20, "n2")
    a.db(0x3E, 0x80, 0xE0, 0x68, 0xAF, 0x06, 64)                                         # 1: all black, and the other picture's bank
    a.label("bl"); a.db(0xE0, 0x69, 0x05); a.jr(0x20, "bl")
    a.db(0xF0, 0x91, 0xEE, 1, 0xE0, 0x91, 0x3C, 0xEA, 0, 0x20)
    a.jp(0xC3, "work")
    a.label("n2"); a.db(0xFE, 3); a.jr(0x20, "n3")                                       # 3: its tiles
    a.db(0xF0, 0x91, 0xB7); a.jr(0x20, "t1")
    gdma(0x4000, 0x8000, 128); a.jp(0xC3, "work")
    a.label("t1"); gdma(0x4000, 0x9000, 128); a.jp(0xC3, "work")
    a.label("n3"); a.db(0xFE, 4); a.jr(0x20, "n4")                                       # 4: its map
    gdma(0x5000, 0x9800, 64); a.jp(0xC3, "work")
    a.label("n4"); a.db(0xFE, 6); a.jr(0x20, "n5")                                       # 6: registers and colours
    a.db(0xF0, 0x91, 0xB7, 0x3E, 0x91); a.jr(0x28, "l0"); a.db(0x3E, 0x81)
    a.label("l0"); a.db(0xE0, 0x40, 0xF0, 0x91, 0x87, 0x87, 0x87, 0x87, 0x87, 0xE0, 0x43, 0xE0, 0x42)
    a.db(0x3E, 0x80, 0xE0, 0x68, 0x21, 0x00, 0x58, 0x06, 64)
    a.label("pl"); a.db(0x2A, 0xE0, 0x69, 0x05); a.jr(0x20, "pl")
    a.jp(0xC3, "work")
    a.label("n5"); a.db(0xFE, 19); a.jr(0x38, "work"); a.db(0xAF, 0xE0, 0x90)            # 19 frames a picture
    a.label("work")
    if load:
        a.db(0x21, 0, 0xD0, 0x11, 0, 0xC4, 0x01, load & 255, load >> 8)
        a.label("c"); a.db(0x2A, 0x12, 0x7B, 0x3C, 0x5F, 0x0B, 0x78, 0xB1); a.jr(0x20, "c")
    a.jp(0xC3, "main")
    code = a.link()
    body[0x150:0x150 + len(code)] = code
    return cart("FADETEST", code, cgb=0xC0, kind=0x19, body=body)


def frames(emu, elf, rom, out, full, n):
    """-> (GBA frames that are neither black nor one of the two pictures, busy cycles a GB frame, GBA frames a GB frame)"""
    r = Run(emu, elf, rom, out)
    try:
        if full:
            r.h.write(r.s["stretchmode"], b"\1")
        while r.g.gb_frame() < 45:
            r.h.stepframes(1)
        png = os.path.join(out, "fade.png")
        L = []
        r.busy()
        f = r.g.gb_frame()
        for _ in range(n):
            r.h.stepframes(1)
            r.h.shot(png)
            L.append(tuple(tuple(p[:3] for p in row) for row in pngdec.decode(png)[2]))
        busy, f = r.busy(), r.g.gb_frame() - f
    finally:
        r.h.close()
    usual = sorted(set(L), key=L.count, reverse=True)[:3]            # black and the two pictures are there for frames on end
    bad = sum(min(sum(x != y for x, y in zip(p, u)) for u in usual) > 3 for p in L)
    return bad, busy / max(1, f), n / max(1, f), len(usual)


def border(emu, elf, rom, out, n=40):
    """the border's palette is marked for the screen at n moments, a GBA frame and some lines apart -> how often it was not there after the next vblank"""
    r = Run(emu, elf, rom, out)
    try:
        flag, src, late = r.s["g_update_border_palette"], r.s["BORDER_PALETTE"], 0
        while r.g.gb_frame() < 45:
            r.h.stepframes(1)
        for i in range(n):
            r.h.step(1 + 997 * i % 20000)
            col = bytes([1 + i]) * 4                 # (equal bytes: the harness writes VRAM by the byte)
            r.h.write(src, col)
            r.h.write(flag, b"\1")
            r.h.stepframes(2)
            late += r.h.read(0x05000020, 4) != col
        return late
    finally:
        r.h.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--emu", required=True)
    ap.add_argument("--elf", required=True)
    ap.add_argument("--base-emu")
    ap.add_argument("--base-elf")
    ap.add_argument("--out", required=True)
    ap.add_argument("--frames", type=int, default=240)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    failed = 0
    for full in (0, 1):
        for load in (0, 700, 1300, 1600, 1900, 2300):
            rom = build(load)
            open(os.path.join(a.out, "fade%d.gbc" % load), "wb").write(rom)
            bad, busy, slow, u = frames(a.emu, a.elf, rom, a.out, full, a.frames)
            t = "%s, load %3.0f %%, %.2f GBA frames a frame: %d of %d are neither black nor a whole picture" % (
                "full screen" if full else "normal", busy / 2808.96, slow, bad, a.frames)
            if a.base_emu:
                b0, busy0, _, _ = frames(a.base_emu, a.base_elf or a.elf, rom, a.out, full, a.frames)
                t += " (base: %d; busy cycles a frame %d -> %d)" % (b0, busy0, busy)
            ok = not bad and u == 3
            failed += not ok
            print("%s  %s" % ("ok  " if ok else "FAIL", t), flush=True)
    for load in (0, 1900, 2300):
        late = border(a.emu, a.elf, build(load), a.out)
        failed += late > 0
        print("%s  normal, load %d: the border's new colours were missing after the vblank %d times of 40" % ("FAIL" if late else "ok  ", load, late), flush=True)
    print("all passed" if not failed else "%d FAILED" % failed)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
