#!/usr/bin/env python3
"""The game list's names (main.c romnames): a table that Satoru-Multi-Patcher writes in front of the
first ROM of a compilation ("SATORU-NAMES-1", two zeros, the table's size, the number of names, 24
bytes a name), and the list shows its names instead of the titles in the headers.

usage: namestest.py --emu satoru.gba --elf satoru.elf --roms tools/gbtest/roms --out DIR [--patcher BINARY]

Three test ROMs behind the emulator, with a table and without:
  list     the list's lines: the table's names (a short one, an empty one that leaves the header's
           title, one of 23 characters), the marker on the first line, the title line unchanged;
           without a table the headers' titles
  start    the third game chosen from the list starts, and shows the picture it shows when the
           image has no table: the ROMs are found behind the table
  patcher  with --patcher (a build of tools/multipatcher for this system): the compilation it makes
           from the same files and names is the image built here, byte for byte

Exit status 1 if a check fails."""
import argparse, os, struct, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from harness import Harness, Satoru, symbols

A, DOWN = 0x001, 0x080
ROMS = ("cgb-acid2/cgb-acid2.gbc", "dmg-acid2/dmg-acid2.gb", "cgb-acid2/cgb-acid2.gbc")
NAMES = ("Acid Test", "", "A name of 23 characters")
SCREENBASE = 0x06000000 + 9 * 2048 + 11 * 64        # pocketnes_text.h: UI_TILEMAP_NUMBER, SCREEN_ROW_OFFSET


def table(names):
    t = b"SATORU-NAMES-1\0\0" + struct.pack("<II", 24 + 24 * len(names), len(names))
    for n in names:
        t += n.encode("ascii").ljust(24, b"\0")
    return t


def title(rom):
    """The header's title as getcartname() gives it."""
    t = rom[0x134:0x144]
    if rom[0x143] >= 0x80:
        t = t[:15]
        if 0 not in t[11:15]:
            t = t[:11]
    return t.split(b"\0")[0].decode("ascii")


def rows(h, first, n):
    """Lines of the text screen as drawtextl() wrote them: (marker, text, highlighted) each. A cell is the
    character less 42 (the font starts at '+'; a space is its cell 0, the characters below '+' stand in for
    others' cells: pocketnes_text.c lookup_character), in palette 5, or 6 when highlighted."""
    low = {ord(c) - 42: chr(33 + i) for i, c in enumerate("|;@\\~^`{}\x7f")}
    def ch(c):
        t = c & 0x3FF
        return " " if t == 0 else low.get(t, chr(t + 42))
    out = []
    for r in range(first, first + n):
        cells = struct.unpack("<32H", h.read(SCREENBASE + r * 64, 64))
        out.append((ch(cells[0]), "".join(ch(c) for c in cells[1:30]).rstrip(), cells[3] >> 12 == 6))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--emu", required=True); ap.add_argument("--elf", required=True)
    ap.add_argument("--roms", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--patcher")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    emu = open(a.emu, "rb").read()
    roms = [open(os.path.join(a.roms, r), "rb").read() for r in ROMS]
    sy = symbols(a.elf)
    fails = []

    def check(what, ok, got=""):
        print("%-4s %s%s" % ("ok" if ok else "FAIL", what, "" if ok else ": %r" % (got,)))
        if not ok:
            fails.append(what)

    check("the build holds the table's first bytes (the patcher looks for them)", b"SATORU-NAMES-1" in emu)
    shots = {}
    for kind, tab in (("names", table(NAMES)), ("plain", b"")):
        img = os.path.join(a.out, kind + ".gba")
        open(img, "wb").write(emu + tab + b"".join(roms))
        h = Harness(img)
        h.frames(150)
        lines = rows(h, 4, 4)
        want = [n or title(r) for n, r in zip(NAMES, roms)] if tab else [title(r) for r in roms]
        got = [t[2:] for _, t, _ in lines[:3]]          # (a line: the chip, a space, the name)
        check("%s: the list's lines are %r" % (kind, want), got == want, got)
        check("%s: three lines, the first marked and highlighted" % kind,
              lines[3][1] == "" and [(m, hi) for m, _, hi in lines[:3]] == [(">", True), (" ", False), (" ", False)], lines)
        h.shot(os.path.join(a.out, kind + "_list.png"))
        for key in (DOWN, DOWN, A):
            h.cmd("keys %x" % key); h.frames(4); h.cmd("keys 0"); h.frames(20)
        s = Satoru(h, sy)
        h.frames(400)
        check("%s: the third game runs" % kind, s.started() and s.gb_frame() > 100, s.gb_frame())
        p = os.path.join(a.out, kind + "_game.png")
        h.shot(p); shots[kind] = open(p, "rb").read()
        h.close()
    check("the game's picture is the same with and without the table", shots["names"] == shots["plain"])

    if a.patcher:
        d = tempfile.mkdtemp()
        files = []
        for i, r in enumerate(roms):
            files.append(os.path.join(d, "g%d%s" % (i, os.path.splitext(ROMS[i])[1])))
            open(files[-1], "wb").write(r)
        cmd = [a.patcher, a.emu]
        for f, n in zip(files, NAMES):
            cmd += [f] + (["--name", n] if n else [])
        out = os.path.join(d, "out.gba")
        subprocess.run(cmd + ["-o", out], check=True, stdout=subprocess.DEVNULL)
        check("the patcher's compilation is the image built here", open(out, "rb").read() == open(os.path.join(a.out, "names.gba"), "rb").read())
        subprocess.run([a.patcher, a.emu] + files + ["-o", out], check=True, stdout=subprocess.DEVNULL)
        check("the patcher's compilation without names has no table", open(out, "rb").read() == open(os.path.join(a.out, "plain.gba"), "rb").read())

    print("%d failed" % len(fails) if fails else "all passed")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
