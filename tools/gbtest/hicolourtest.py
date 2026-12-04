"""Differential test of the hi-colour fast paths (lcd.s: _D1h, _C1h, _36h), using small generated
CGB ROMs. A hi-colour picture writes its 16 colours a line with HL=$FF69 from a table SP points at;
the fast paths take runs of these units straight to the palettes:

    A  pop de / ld (hl),e / ld (hl),d
    B  pop de / pop bc / ld (hl),e / ld (hl),d / ld (hl),c / ld (hl),b
    C  pop bc / pop de / ld (hl),c / ld (hl),b / ld (hl),e / ld (hl),d
    D  pop bc / ld (hl),c / ld (hl),b
    N  ld (hl),n

Each ROM waits for HBlank on every line and then runs one such run (its table at an even or odd
address, across 4 KB borders; the routine in ROM or copied to WRAM). At entries of a fast path the
machine is saved and the run executed twice: as built, and with the plain POP / LD (HL),n handlers
in the opcode table. After the run GB registers, cycles, the line, BCPS, the palettes, WRAM, HRAM
and VRAM must be the same.

usage: hicolourtest.py --emu satoru.gba --elf satoru.elf --out DIR [--kinds ABCDN] [--entries N]
A build without _C1h is tested with kind A only, one without _36h without kind N.
"""
import argparse, hashlib, os, random, struct, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import Harness, Satoru, symbols

UNITS = {
    "A": (bytes([0xD1, 0x73, 0x72]), 16),
    "B": (bytes([0xD1, 0xC1, 0x73, 0x72, 0x71, 0x70]), 8),
    "C": (bytes([0xC1, 0xD1, 0x71, 0x70, 0x73, 0x72]), 8),
    "D": (bytes([0xC1, 0x71, 0x70]), 16),
    "N": (bytes([0x36, 0x5A]), 32),
}


def build_rom(path, logo_source, kind, odd, ram):
    """32 KB CGB ROM: one run of UNITS[kind] per line, from HBlank on."""
    rom = bytearray(0x8000)
    rom[0x100:0x104] = bytes([0x00, 0xC3, 0x50, 0x01])      # nop / jp $0150
    rom[0x104:0x134] = open(logo_source, "rb").read()[0x104:0x134]
    rom[0x134:0x13C] = b"HICTEST" + kind.encode()
    rom[0x143] = 0x80                                       # CGB
    table = 0x1000 + (1 if odd else 0)                      # 160 lines x 32 bytes: over $2000
    rnd = random.Random(ord(kind) * 2 + odd)
    for i in range(160 * 32):
        rom[table + i] = rnd.randrange(256)
    unit, n = UNITS[kind]
    base = 0xC100 if ram else 0x0200                        # where the routine runs
    r = bytearray()
    r += bytes([0x31, table & 0xFF, table >> 8])            # frame: ld sp,table
    r += bytes([0xF0, 0x44, 0xB7, 0x20, 0xFB])              #   wait for LY = 0
    line = base + len(r)
    r += bytes([0xF0, 0x41, 0xE6, 0x03, 0x20, 0xFA])        # line: wait for mode 0
    r += bytes([0x3E, 0x80, 0xE0, 0x68])                    #   BCPS = $80
    r += bytes([0x21, 0x69, 0xFF])                          #   ld hl,$FF69
    r += unit * n
    r += bytes([0xF0, 0x41, 0xE6, 0x03, 0x28, 0xFA])        #   wait while mode 0
    r += bytes([0xF0, 0x44, 0xFE, 0x8F, 0xDA, line & 0xFF, line >> 8])  # LY < 143: line
    r += bytes([0xF0, 0x44, 0xFE, 0x90, 0x20, 0xFA])        #   wait for LY = 144
    r += bytes([0xC3, base & 0xFF, base >> 8])              #   jp frame
    c = bytearray([0xF3, 0x31, 0xFE, 0xFF, 0x3E, 0x91, 0xE0, 0x40])     # di / ld sp,$FFFE / LCDC = $91
    if ram:                                                 # copy the routine to WRAM
        c += bytes([0x21, 0x00, 0x02, 0x11, base & 0xFF, base >> 8, 0x01, len(r) & 0xFF, len(r) >> 8])
        c += bytes([0x2A, 0x12, 0x13, 0x0B, 0x78, 0xB1, 0x20, 0xF8])
    c += bytes([0xC3, base & 0xFF, base >> 8])
    rom[0x150:0x150 + len(c)] = c
    rom[0x200:0x200 + len(r)] = r
    x = 0
    for i in range(0x134, 0x14D):
        x = (x - rom[i] - 1) & 255
    rom[0x14D] = x
    t = (sum(rom) - rom[0x14E] - rom[0x14F]) & 0xFFFF
    rom[0x14E], rom[0x14F] = t >> 8, t & 255
    open(path, "wb").write(rom)


def test(emu, sy, rom, kind, entries):
    """-> (entries tested, entries that differ, bytes written in them, text of the first difference)"""
    gba = rom[:-4] + ".gba"
    open(gba, "wb").write(open(emu, "rb").read() + open(rom, "rb").read())
    h = Harness(gba)
    s = Satoru(h, sy)
    s.boot()
    g = sy["GLOBAL_PTR_BASE"]
    s.run_gb_frames(45, max_gba_frames=600)
    unit = UNITS[kind][0]
    if kind == "N":
        entry = sy["_36h"]
    else:
        entry = sy.get("d1h_in") or sy["_D1h"]
    plain = {0xD1: "_D1", 0xC1: "_C1", 0x36: "_36"}

    def gread(name, n):
        return h.read((g + sy[name]) & 0xFFFFFFFF, n)

    def state():
        r = h.regs()
        return dict(regs=tuple(r[3:12]), line=gread("scanline", 1)[0], bcps=gread("BCPS_index", 1)[0],
                    palettes=hashlib.md5(h.read(sy["gbc_palette"], 128)).hexdigest()[:8],
                    wram=hashlib.md5(h.read(sy["XGB_RAM"], 0x2000)).hexdigest()[:8],
                    hram=hashlib.md5(h.read(sy["XGB_HRAM"], 128)).hexdigest()[:8],
                    vram=hashlib.md5(h.read(sy["XGB_VRAM"], 0x4000)).hexdigest()[:8])

    def run_to(endpc):
        # the instruction behind the run: stop in its handler with gb_pc just behind it
        handler = h.u32((g + h.read(endpc, 1)[0] * 4) & 0xFFFFFFFF)
        for _ in range(400):
            if not h.until(handler, 3):
                return False
            if endpc < h.regs()[9] <= endpc + 3:
                return True
            h.step(1)
        return False

    done = bad = written = seen = 0
    first = ""
    while done < entries:
        if not h.until(entry, 300):
            break
        seen += 1
        r = h.regs()
        pc = r[9]                                   # behind the opcode
        if seen % 3 or (r[7] >> 16) != 0xFF69 or h.read(pc - 1, len(unit)) != unit:
            h.step(1)
            continue
        end = pc - 1
        while h.read(end, len(unit)) == unit:
            end += len(unit)
        h.cmd("ssave 0")
        ok_a = run_to(end)
        a = state()
        h.cmd("sload 0")
        for op, name in plain.items():
            h.write((g + op * 4) & 0xFFFFFFFF, struct.pack("<I", sy[name]))
        ok_b = run_to(end)
        b = state()
        done += 1
        written += (end - pc + 1) * (2 if kind != "N" else 3) // (3 if kind != "N" else 6)
        if a != b or ok_a != ok_b:
            bad += 1
            first = first or "entry %d: fast %r\n%splain %r" % (seen, a, " " * 9, b)
        h.cmd("sload 0")
        run_to(end)                                 # go on from the fast path
    h.close()
    return done, bad, written, first


def run(emu, elf, out, kinds="ABCDN", entries=100):
    os.makedirs(out, exist_ok=True)
    logo = os.path.join(os.path.dirname(os.path.abspath(__file__)), "roms", "mooneye-test-suite",
                        "emulator-only", "mbc2", "ram.gb")
    sy = symbols(elf)
    results = {}
    for kind in kinds:
        if kind == "N" and "_36h" not in sy or kind in "BCD" and "_C1h" not in sy:
            continue
        for odd in (0, 1):
            for ram in (0, 1):
                name = "hicolour_%s_%s_%s" % (kind, "odd" if odd else "even", "ram" if ram else "rom")
                rom = os.path.join(out, name + ".gbc")
                build_rom(rom, logo, kind, odd, ram)
                done, bad, written, first = test(emu, sy, rom, kind, entries)
                results[name] = dict(ok=done == entries and bad == 0, entries=done, different=bad,
                                     bytes=written, first=first)
    return results


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--emu", required=True)
    ap.add_argument("--elf", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--kinds", default="ABCDN")
    ap.add_argument("--entries", type=int, default=100)
    a = ap.parse_args()
    failed = 0
    for name, r in run(a.emu, a.elf, a.out, a.kinds, a.entries).items():
        ok = r.pop("ok")
        first = r.pop("first")
        failed += not ok
        print("%-28s %s  %s" % (name, "OK  " if ok else "FAIL", r))
        if first:
            print("    " + first)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
