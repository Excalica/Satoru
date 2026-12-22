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
  glyphs   names with # $ % [ ] _ & and ": the list borrows three glyphs no name on the page uses
           for its logo and chips, and " # & are drawn with the glyphs of ; @ ^: every character
           of the names, the marker > and the page line still has its own glyph, not a logo
           block or a chip
  font     main.c glyph_font (the font's own glyphs the list puts back at a new page) is what
           loadfont() makes of font.lz77: build it again when the font changes. And a second page
           whose name has the three characters that were the first page's logo and chips shows them
  patcher  with --patcher (a build of tools/multipatcher for this system): the compilation it makes
           from the same files and names is the image built here, byte for byte

Exit status 1 if a check fails."""
import argparse, os, struct, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from harness import Harness, Satoru, symbols

A, RIGHT, DOWN = 0x001, 0x010, 0x080
ROMS = ("cgb-acid2/cgb-acid2.gbc", "dmg-acid2/dmg-acid2.gb", "cgb-acid2/cgb-acid2.gbc")
NAMES = ("Acid Test", "", "A name of 23 characters")
GLYPH_NAMES = ('Mario #1 & "Luigi"', "Tetris $5 [x]_y", "Zelda 50% (DX)")
SCREENBASE = 0x06000000 + 9 * 2048 + 11 * 64        # pocketnes_text.h: UI_TILEMAP_NUMBER, SCREEN_ROW_OFFSET
FONT_MEM = 0x06004000                               # FONT_CHAR_PAGE 1: 32 bytes a glyph
LOW = "*|;@\\~^`{}\x7f"                             # pocketnes_text.c char_lookup_1: the glyphs of ' ' to '*'


def cell(c):
    """The font cell a character is drawn with (lookup_character)."""
    return ord(LOW[ord(c) - 32] if c < "+" else c) - 42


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
        got = [t[2:25].rstrip() for _, t, _ in lines[:3]]   # (a line: the chip, a space, the name; the logo's
                                                            # last row is at the end of the first line)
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

    img = os.path.join(a.out, "glyphs.gba")
    open(img, "wb").write(emu + table(GLYPH_NAMES) + b"".join(roms))
    h = Harness(img)
    h.frames(150)
    h.cmd("keys %x" % DOWN); h.frames(4); h.cmd("keys 0"); h.frames(30)
    lines = rows(h, 4, 3)
    got = [t[2:25].rstrip() for _, t, _ in lines]       # (the logo's last row is at the end of the first line)
    check("glyphs: the list's lines are %r" % (GLYPH_NAMES,), got == list(GLYPH_NAMES), got)
    block = lambda v: struct.pack("<8I", *([v] * 7 + [0]))
    borrowed = {block(0x0AAAAAAA): "a logo block", block(0x0BBBBBBB): "a logo block",
                struct.pack("<8I", 0x00AAAAA0, 0x0AAAAAAA, 0x0AAAAAAA, 0x0AAAAAAA, 0x0AAAAAAA, 0x0BBBBBBB, 0x00BBBBB0, 0): "the chip"}
    bad = sorted((c, borrowed[g]) for c in set("".join(GLYPH_NAMES) + "></0123456789") - {" "}
                 for g in [h.read(FONT_MEM + cell(c) * 32, 32)] if g in borrowed)
    check("glyphs: every character of the names, the marker and the page line has its own glyph", not bad, bad)
    check("glyphs: the second line is marked with '>'", [m for m, _, _ in lines] == [" ", ">", " "], lines)
    used = sum(1 for k in range(96) if h.read(FONT_MEM + k * 32, 32) in borrowed)
    check("glyphs: three glyphs are borrowed for the logo and the chips", used == 3, used)
    h.shot(os.path.join(a.out, "glyphs_list.png"))
    h.close()

    img = os.path.join(a.out, "font.gba")
    open(img, "wb").write(emu + roms[1])                # (one game: no list, the font as loadfont() left it)
    h = Harness(img)
    h.frames(400)
    font = h.read(FONT_MEM, 86 * 32)
    h.close()
    glyph = lambda c: font[cell(c) * 32:cell(c) * 32 + 32]
    at = lambda name: sy[name] - 0x08000000
    chars = emu[at("glyph_chars"):].split(b"\0")[0].decode("ascii")
    bad = [c for i, c in enumerate(chars) if emu[at("glyph_font") + i * 32:][:32] != glyph(c)]
    check("font: glyph_font has loadfont()'s glyphs of %s" % chars, len(chars) == 14 and not bad, bad)
    names = ["[]_^=;:?!*+"] + ["Game %d" % i for i in range(2, 15)] + ["Last #$%"]
    img = os.path.join(a.out, "pages.gba")
    open(img, "wb").write(emu + table(names) + b"".join(roms * 5))
    h = Harness(img)
    h.frames(150)
    lent = [c for c in "#$%" if h.read(FONT_MEM + cell(c) * 32, 32) in borrowed]
    check("font: the first page borrows # $ %", lent == list("#$%"), lent)
    for _ in range(2):
        h.cmd("keys %x" % RIGHT); h.frames(4); h.cmd("keys 0"); h.frames(30)
    got = rows(h, 4, 1)[0][1][2:25].rstrip()
    check("font: the second page's line is %r" % names[14], got == names[14], got)
    bad = [c for c in "#$%" if h.read(FONT_MEM + cell(c) * 32, 32) != glyph(c)]
    check("font: # $ % have their own glyphs again there", not bad, bad)
    h.close()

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
