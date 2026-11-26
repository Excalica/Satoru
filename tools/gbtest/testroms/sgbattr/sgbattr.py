"""SGB colour attribute test: small generated SGB ROMs that set the 4 SGB palettes (PAL01, PAL23) and
then colour the screen with ATTR_BLK, ATTR_LIN, ATTR_DIV or ATTR_CHR, over a BG of solid tiles
(colour 3) with a few sprites (colour 1) on chosen cells. The ROMs run on mGBA's SGB core (gbref) and
on each build; per 8x8 cell the palette at the cell's centre is compared, BG and sprites.

Palettes: 0 red, 1 green, 2 blue, 3 yellow; colour 3 bright, colour 1 dim (a missing sprite shows).

usage: sgbattr.py [--shots DIR] BUILD.gba [BUILD.gba ...]   (each BUILD.gba needs its .elf next to it)
"""
import argparse, os, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
from harness import Harness, Satoru, symbols
from gametests import Reference, screen, GB_X, GB_Y


def rgb15(r, g, b):
    v = r | g << 5 | b << 10
    return [v & 0xFF, v >> 8]


# palette n: colour 1 dim, colour 2 dim too, colour 3 bright
HUES = [(1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 0)]
def pal(n):
    r, g, b = HUES[n]
    return rgb15(15 * r, 15 * g, 15 * b) * 2 + rgb15(31 * r, 31 * g, 31 * b)


def packet(*b):
    b = list(b)
    assert len(b) <= 16
    return b + [0] * (16 - len(b))


PALETTES = [packet(0x01, *rgb15(0, 0, 0), *pal(0), *pal(1)),      # PAL01 (colour 0: black)
            packet(0x09, *rgb15(0, 0, 0), *pal(2), *pal(3))]      # PAL23

# sprites (cell x, cell y): placed exactly on the cell
SPRITES = [(0, 0), (3, 3), (5, 2), (14, 12), (9, 9), (10, 4), (18, 16)]

CASES = {
    # 2 blocks: inside 1 / line 2 / outside 0 over cells 2-8 x 2-6; then only "inside" 3 over 12-17 x
    # 9-15, so its border line takes palette 3 as well
    "blk": dict(packets=[packet(0x21, 2, 7, 0x09, 2, 2, 8, 6, 1, 0x03, 12, 9, 17, 15)]),
    # the same with the BG scrolled by 1.5 cells right and 5 lines down: the SGB colours stay on the
    # screen cells
    "blk_scroll": dict(packets=[packet(0x21, 2, 7, 0x09, 2, 2, 8, 6, 1, 0x03, 12, 9, 17, 15)],
                       scx=12, scy=5),
    # row 4 palette 1, column 10 palette 2, row 12 palette 3
    "lin": dict(packets=[packet(0x29, 3, 0x80 | 1 << 5 | 4, 2 << 5 | 10, 0x80 | 3 << 5 | 12)]),
    # columns left of 9: palette 1, column 9: 3, right: 2. mGBA 0.10.3 colours the dividing line
    # with the "after" palette (renderers/software.c starts that loop at the line, overwriting it);
    # Pan Docs and SameBoy give it its own palette, so the reference is corrected there (line=)
    "div": dict(packets=[packet(0x31, 2 | 1 << 2 | 3 << 4, 9)], line=("x", 9, 3)),
    # rows above 7: palette 3, row 7: 0, below: 1
    "div_h": dict(packets=[packet(0x31, 0x40 | 1 | 3 << 2 | 0 << 4, 7)], line=("y", 7, 0)),
    # 10 cells from (17,2) left to right (wrapping to row 3): 1,2,3,0,1,2,3,0,1,2
    "chr": dict(packets=[packet(0x39, 17, 2, 10, 0, 0, 0x6C, 0x6C, 0x60)]),
    # 6 cells from (4,15) top to bottom (wrapping to column 5): 3,3,2,2,1,1
    "chr_v": dict(packets=[packet(0x39, 4, 15, 6, 0, 1, 0xFA, 0x50)]),
}


class Asm:
    def __init__(self, org=0x150):
        self.code, self.labels, self.fix, self.org = bytearray(), {}, [], org

    def __call__(self, *b): self.code.extend(b)
    def label(self, n): self.labels[n] = self.org + len(self.code)
    def jr(self, op, t): self(op, 0); self.fix.append(("jr", len(self.code) - 1, t))
    def abs16(self, op, t): self(op, 0, 0); self.fix.append(("abs", len(self.code) - 2, t))

    def link(self):
        for kind, at, t in self.fix:
            dest = self.labels[t]
            if kind == "jr":
                off = dest - (self.org + at + 1)
                assert -128 <= off <= 127, t
                self.code[at] = off & 0xFF
            else:
                self.code[at], self.code[at + 1] = dest & 0xFF, dest >> 8
        return bytes(self.code)


def build_rom(path, case, logo_source):
    c = CASES[case]
    a = Asm()
    a(0xF3, 0x31, 0xFE, 0xFF)                       # di / ld sp,$FFFE
    a.label("wv"); a(0xF0, 0x44, 0xFE, 0x90); a.jr(0x38, "wv")   # wait for vblank
    a(0xAF, 0xE0, 0x40)                             # LCD off
    a(0x21, 0x10, 0x80, 0x06, 16, 0x3E, 0xFF)       # tile 1: colour 3
    a.label("t1"); a(0x22, 0x05); a.jr(0x20, "t1")
    a(0x21, 0x20, 0x80, 0x06, 8)                    # tile 2: colour 1
    a.label("t2"); a(0x3E, 0xFF, 0x22, 0xAF, 0x22, 0x05); a.jr(0x20, "t2")
    a(0x21, 0x00, 0x98, 0x01, 0x00, 0x08)           # both maps: tile 1
    a.label("m"); a(0x3E, 0x01, 0x22, 0x0B, 0x78, 0xB1); a.jr(0x20, "m")
    a(0x21, 0x00, 0xFE, 0x06, 160, 0xAF)            # OAM clear
    a.label("o"); a(0x22, 0x05); a.jr(0x20, "o")
    a(0x21, 0x00, 0xFE); a.abs16(0x11, "spr"); a(0x06, 4 * len(SPRITES))
    a.label("s"); a(0x1A, 0x13, 0x22, 0x05); a.jr(0x20, "s")
    a(0x3E, 0xE4, 0xE0, 0x47, 0xE0, 0x48, 0xE0, 0x49)   # BGP, OBP0, OBP1
    a(0x3E, c.get("scx", 0), 0xE0, 0x43, 0x3E, c.get("scy", 0), 0xE0, 0x42)
    a(0x3E, 0x93, 0xE0, 0x40)                       # LCD on, BG, sprites, tiles at $8000
    a(0x0E, 30); a.abs16(0xCD, "wait")              # let the SGB start
    packets = PALETTES + c["packets"]
    a.abs16(0x11, "pkts"); a(0x0E, len(packets))
    a.label("p"); a(0xC5); a.abs16(0xCD, "send"); a(0x0E, 6); a.abs16(0xCD, "wait"); a(0xC1, 0x0D)
    a.jr(0x20, "p")
    a.label("end"); a.jr(0x18, "end")
    # wait C frames
    a.label("wait")
    a.label("wa"); a(0xF0, 0x44, 0xFE, 0x90); a.jr(0x20, "wa")
    a.label("wb"); a(0xF0, 0x44, 0xFE, 0x90); a.jr(0x28, "wb")
    a(0x0D); a.jr(0x20, "wa"); a(0xC9)
    # send the 16-byte packet at DE (DE advances)
    a.label("send"); a(0xAF, 0xE0, 0x00, 0x3E, 0x30, 0xE0, 0x00, 0x06, 16)
    a.label("byte"); a(0x1A, 0x13, 0x67, 0x2E, 8)
    a.label("bit"); a(0x3E, 0x10, 0xCB, 0x44); a.jr(0x20, "one"); a(0x3E, 0x20)
    a.label("one"); a(0xE0, 0x00, 0x3E, 0x30, 0xE0, 0x00, 0xCB, 0x3C, 0x2D); a.jr(0x20, "bit")
    a(0x05); a.jr(0x20, "byte")
    a(0x3E, 0x20, 0xE0, 0x00, 0x3E, 0x30, 0xE0, 0x00, 0xC9)
    a.label("spr")
    for x, y in SPRITES:
        a(y * 8 + 16, x * 8 + 8, 2, 0)
    a.label("pkts")
    for p in packets:
        a(*p)
    code = a.link()

    rom = bytearray(0x8000)
    rom[0x100:0x104] = b"\x00\xC3\x50\x01"
    rom[0x104:0x134] = open(logo_source, "rb").read()[0x104:0x134]
    rom[0x134:0x143] = ("SGB" + case.upper()).encode()[:15].ljust(15, b"\0")
    rom[0x146], rom[0x147], rom[0x14B] = 0x03, 0x00, 0x33   # SGB functions, ROM only, new licensee
    rom[0x14D] = (-sum(rom[0x134:0x14D]) - 25) & 0xFF
    rom[0x150:0x150 + len(code)] = code
    open(path, "wb").write(rom)


def classify(px):
    """Palette (0 red, 1 green, 2 blue, 3 yellow) and brightness (3 bright, 1 dim) of a pixel."""
    r, g, b = px[:3]
    top = max(r, g, b)
    if top < 40:
        return None
    if r > top / 2 and g > top / 2:
        n = 3
    else:
        n = (r, g, b).index(top)
    return n, (3 if top > 190 else 1)


def cells(scr):
    """Per cell (x, y): the classified centre pixel."""
    return {(x, y): classify(scr[y * 8 + 4][x * 8 + 4]) for y in range(18) for x in range(20)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--shots")
    ap.add_argument("--frames", type=int, default=150)
    ap.add_argument("builds", nargs="+")
    a = ap.parse_args()
    shots = a.shots or tempfile.mkdtemp()
    os.makedirs(shots, exist_ok=True)
    logo = os.path.join(HERE, "..", "..", "roms", "mooneye-test-suite", "emulator-only", "mbc2", "ram.gb")
    failed = 0
    for case in CASES:
        rom = os.path.join(shots, "sgb_%s.gb" % case)
        build_rom(rom, case, logo)
        ref = Reference(rom, "SGB")
        ref.run_to(a.frames)
        p = os.path.join(shots, "%s_ref.png" % case)
        ref.cmd("shot " + p)
        ref.close()
        want = cells(screen(p))
        if "line" in CASES[case]:      # mGBA's ATTR_DIV dividing line, see CASES
            axis, at, pal = CASES[case]["line"]
            for (x, y), v in want.items():
                if (x if axis == "x" else y) == at and v:
                    want[(x, y)] = (pal, v[1])
        for build in a.builds:
            tag = os.path.splitext(os.path.basename(build))[0]
            gba = os.path.join(shots, "%s_%s.gba" % (tag, case))
            open(gba, "wb").write(open(build, "rb").read() + open(rom, "rb").read())
            h = Harness(gba)
            g = Satoru(h, symbols(build[:-4] + ".elf"))
            g.boot()
            g.run_gb_frames(a.frames, absolute=True)
            p = os.path.join(shots, "%s_%s.png" % (tag, case))
            h.shot(p)
            h.close()
            got = cells(screen(p, GB_X, GB_Y))
            bad = sorted(k for k in want if want[k] != got[k])
            spr = [k for k in SPRITES if k in bad]
            print("%-11s %-22s %s" % (case, tag, "OK" if not bad else
                  "%d of 360 cells differ (%d of %d sprites), e.g. %s" % (
                      len(bad), len(spr), len(SPRITES),
                      ", ".join("%s: %s, ref %s" % (k, got[k], want[k]) for k in bad[:3]))))
            failed += bool(bad)
    print("shots in", shots)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
