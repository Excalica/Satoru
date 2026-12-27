"""The menu and the screen modes, driven with the keys as a player does, over test ROMs whose
picture stands still (cgb-acid2, dmg-acid2), so that "the picture is as before" can be checked to
the pixel. What it catches is what test ROM and speed runs do not: state the menu or full screen
leave behind in VRAM, the per-line buffers and the sprites.

usage: uitest.py --emu satoru.gba --elf satoru.elf --roms tools/gbtest/roms --out DIR [--only RE]

Per ROM:
  still           the picture stands still (else the ROM is no use here and the rest is skipped)
  menu            open and close the menu: tiles on screen while it is open, the picture, the sprite
                  cells and the per-line sprite bit as before after it
  pages           Right through every tile and back: each page shows its tiles' pictures
  submenus        every tile that opens a list (Display, Options, Speed, Keys): the tiles' sprites
                  are gone and the game's sprite cells are back while it shows, the tiles return
  designs         Display -> Design, Down through the list and Up again: every picture on the way is the old design's or
                  the new one's, as a whole (the tiles and the list are not drawn while they show)
  language        the Lang tile steps through all languages and back to the first
  modes           R+Right through Full, 4:3, 10:9 and back: Normal is as before, and so are the
                  one-colour tiles and the menu font's VRAM that full screen's bitmap lies over
  menu-full       the menu opened from full screen and closed: tiles complete, full screen as before
  screen-setting  Display -> Screen to Full with the menu, closed: as Full with R+Right; and back
                  to Normal with the menu: as before

With a ROM made here, whose sprites blink (one half of them in even frames, the other one in odd ones, as in
Mario Tennis: full screen draws every second frame and adds the others, fs_blink):
  blink           the menu opened from full screen, at even and odd frames and within one, is the one that opens from
                  the normal picture; full screen is as before after it; and every picture after R+Left is one of
                  full screen's or one of the normal picture's (full screen has lists of its own in memory that the
                  normal picture or the menu may read)

Exit status 1 if a check fails. Screenshots go to DIR (test ROMs only: they may be shared).
Written for the cart build with SRAM (the tile order is read from the screen, not assumed).
"""
import argparse, json, os, re, struct, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from harness import Harness, Satoru, symbols
import pngdec

A, B, SELECT, RIGHT, LEFT, UP, DOWN, R, L = 0x001, 0x002, 0x004, 0x010, 0x020, 0x040, 0x080, 0x100, 0x200
T_SAVE, T_LOAD, T_DISPLAY, T_PALETTE, T_KEYS, T_OPTIONS, T_SPEED, T_LANG = range(8)
ICON_BYTES, PAGE = 1152, 8
ROMS = ("cgb-acid2/cgb-acid2.gbc", "dmg-acid2/dmg-acid2.gb")


def tile_pictures(design):
    """The 18 tiles as ui.c icon_pictures makes them: the design's plate and the pictogram on it (src/plates.bin)."""
    src = os.path.join(HERE, "..", "..", "src")
    raw = open(os.path.join(src, "plates.bin"), "rb").read()
    at = struct.unpack_from("<I", raw, 18 * 576 + 4 * design)[0] + 64
    size, p, plate = struct.unpack_from("<I", raw, at)[0] >> 8, at + 4, bytearray()
    while len(plate) < size:                # LZ77 as the GBA's BIOS has it
        flags = raw[p]; p += 1
        for bit in range(7, -1, -1):
            if len(plate) >= size: break
            if flags >> bit & 1:
                n, d = (raw[p] >> 4) + 3, ((raw[p] & 15) << 8 | raw[p + 1]) + 1; p += 2
                for _ in range(n): plate.append(plate[-d])
            else:
                plate.append(raw[p]); p += 1
    pos = [(x0 + x, y0 + y) for x0, y0, w, h in ((0, 0, 4, 4), (4, 0, 2, 4), (0, 4, 4, 2), (4, 4, 2, 2)) for y in range(h) for x in range(w)]
    out = []
    for i in range(18):
        t = bytearray(plate)
        for c, (cx, cy) in enumerate(pos):
            for y in range(8):
                bits = struct.unpack_from("<H", raw, i * 576 + (c * 8 + y) * 2)[0]
                for x in range(8):
                    v = bits >> 2 * x & 3
                    if v:
                        colour = {1: 10, 2: 12 if 22 * (8 * cx + x) + 28 * (8 * cy + y) < 1444 else 11, 3: 13}[v]
                        b = c * 32 + y * 4 + x // 2; t[b] = t[b] & 0x0F | colour << 4 if x & 1 else t[b] & 0xF0 | colour
        out.append(bytes(t))
    return out


class UI:
    def __init__(self, emu, elf, rom, out, name):
        self.out, self.name, self.shots = out, name, 0
        self.img = os.path.join(tempfile.mkdtemp(), "x.gba")
        open(self.img, "wb").write(open(emu, "rb").read() + open(rom, "rb").read())
        self.sy = symbols(elf)
        self.h = Harness(self.img)
        self.s = Satoru(self.h, self.sy)
        self.s.boot()
        self.icons = {}

    def close(self): self.h.close()

    # --- keys
    def tap(self, keys, wait=30, hold=4):
        self.h.cmd("keys %x" % keys); self.h.frames(hold); self.h.cmd("keys 0"); self.h.frames(wait)

    def menu_open(self):
        self.h.cmd("keys %x" % L); self.h.frames(4)
        self.h.cmd("keys %x" % (L | 0x100 | SELECT)); self.h.frames(6)   # L+R (L+Select if chosen, and in older builds)
        self.h.cmd("keys 0"); self.h.frames(90)

    def menu_close(self): self.tap(B, 150)

    def lleft(self):                       # the screen mode hotkey: R+Right (the next mode)
        self.h.cmd("keys %x" % R); self.h.frames(4)
        self.h.cmd("keys %x" % (R | RIGHT)); self.h.frames(6)
        self.h.cmd("keys %x" % R); self.h.frames(4)
        self.h.cmd("keys 0"); self.h.frames(120)

    # --- state
    def shot(self, tag=None):
        p = os.path.join(self.out, "%s_%02d_%s.png" % (self.name, self.shots, tag or "x")); self.shots += 1
        self.h.shot(p)
        return pngdec.decode(p)[2]

    def u8(self, sym): return self.h.read(self.sy[sym], 1)[0]
    def ui_icons(self): return self.h.u32(self.sy["ui_icons"])
    def obj_cells(self, n=PAGE * ICON_BYTES): return self.h.read(0x06014000, n)
    def bg_cells(self, n=PAGE * ICON_BYTES): return self.h.read(0x06000000, n)

    def page_tiles(self):
        """The tile ids whose pictures the sprite cells hold, in the order of the page."""
        v = self.obj_cells(); ids = []; design = self.u8("g_satoru_border") >> 3 & 15
        if design not in self.icons: self.icons[design] = tile_pictures(design)
        for k in range(PAGE):
            cell = v[k * ICON_BYTES:(k + 1) * ICON_BYTES]
            ids.append(next((i for i, t in enumerate(self.icons[design]) if t == cell), None))
        return ids

    def tile_sprites(self):
        """OAM 96-127: how many are on screen, and how many of those are not the tiles' kind."""
        o = struct.unpack("<128H", self.h.read(0x07000000 + 96 * 8, 256)); on = odd = 0
        for i in range(32):
            a0, a2 = o[i * 4], o[i * 4 + 2]
            if (a0 & 0x300) != 0x200:
                on += 1
                odd += (a0 & 0x0C00) != 0x0400 or (a2 >> 12) not in (14, 15) or (a2 & 0x3FF) < 512
        return on, odd

    def lines_without_sprites(self):
        return [sum(1 for v in struct.unpack("<144H", self.h.read(self.sy[b], 288)) if not v & 0x1000)
                for b in ("DISPCNTBUFF", "DISPCNTBUFF2")]

    def solid_tiles_ok(self):
        want = b"".join(struct.pack("<I", i * 0x11111111) * 8 for i in range(16))
        return self.h.read(0x0600C000, 512) == want


def rows_differing(a, b): return sum(1 for x, y in zip(a, b) if x != y)


def run_rom(emu, elf, rom, out, name, only):
    res = []
    def check(test, what, ok, detail=""):
        res.append(dict(rom=name, test=test, check=what, ok=bool(ok), detail=str(detail)))
        print("  %-15s %-52s %s %s" % (test, what, "ok  " if ok else "FAIL", detail if not ok else ""))
    def want(test): return not only or re.search(only, test)

    u = UI(emu, elf, rom, out, name)
    try:
        u.s.run_gb_frames(600, absolute=True)
        a = u.shot("start"); u.h.frames(90); b = u.shot("start2")
        check("still", "the picture stands still", a == b, "%d rows differ" % rows_differing(a, b))
        if a != b:
            return res
        normal = a
        obj0, lines0 = u.obj_cells(0x4000), u.lines_without_sprites()
        check("still", "sprite cells are a copy of the BG tiles", obj0 == u.bg_cells(0x4000))
        font0 = u.h.read(0x06004000, 0x1000)

        if want("menu"):
            u.menu_open(); grid = u.shot("menu")
            ids = u.page_tiles(); on, odd = u.tile_sprites()
            check("menu", "ui_icons is 2 with the menu open", u.ui_icons() == 2, u.ui_icons())
            check("menu", "the page's 8 pictures are in the sprite cells", None not in ids, ids)
            check("menu", "32 tile sprites on screen, all of the tiles' kind", (on, odd) == (32, 0), (on, odd))
            check("menu", "sprites on in every line", u.lines_without_sprites() == [0, 0], u.lines_without_sprites())
            check("menu", "the menu is not the game's picture", grid != normal)
            u.menu_close(); after = u.shot("menu_closed")
            check("menu", "the picture as before", after == normal, "%d rows differ" % rows_differing(after, normal))
            check("menu", "ui_icons is 0", u.ui_icons() == 0, u.ui_icons())
            check("menu", "sprite cells as before", u.obj_cells(0x4000) == obj0)
            check("menu", "lines without sprites as before", u.lines_without_sprites() == lines0,
                  "%s, was %s" % (u.lines_without_sprites(), lines0))

        if want("pages"):
            u.menu_open(); first = u.page_tiles(); seen = list(first); pages = [first]; n = 0
            for i in range(40):                           # Right until the first page is back
                u.tap(RIGHT, 14); n += 1
                p = u.page_tiles()
                if p != pages[-1]:
                    if p == first:
                        break
                    pages.append(p); seen += [t for t in p if t is not None]
            tiles = [t for p in pages for t in p]
            check("pages", "every page shows known pictures", None not in [t for p in pages for t in p[:1]], pages)
            check("pages", "Right goes round to the first page", u.page_tiles() == first and len(pages) >= 2,
                  "%d pages after %d presses" % (len(pages), n))
            check("pages", "the tiles in the list's order from Save", pages[0][:8] == list(range(8)), pages[0])
            u.menu_close(); after = u.shot("pages_closed")
            check("pages", "the picture as before", after == normal, "%d rows differ" % rows_differing(after, normal))

        if want("submenus"):
            u.menu_open(); order = u.page_tiles()
            for tid, tname in ((T_DISPLAY, "Display"), (T_OPTIONS, "Options"), (T_SPEED, "Speed"), (T_KEYS, "Keys")):
                pos = order.index(tid)
                for i in range(pos): u.tap(RIGHT, 14)
                u.tap(A, 90); sub = u.shot("sub_" + tname)
                check("submenus", tname + ": tiles gone, the game's sprite cells back",
                      u.ui_icons() == 0 and u.obj_cells(0x4000) == obj0 and u.tile_sprites()[0] == 0,
                      "ui_icons %d, sprites %s" % (u.ui_icons(), u.tile_sprites()))
                check("submenus", tname + ": lines without sprites as in the game", u.lines_without_sprites() == lines0)
                u.tap(B, 90)
                check("submenus", tname + ": back at the tiles", u.ui_icons() == 2 and u.page_tiles() == order,
                      "ui_icons %d %s" % (u.ui_icons(), u.page_tiles()))
                for i in range(pos): u.tap(LEFT, 14)
            u.menu_close(); after = u.shot("sub_closed")
            check("submenus", "the picture as before", after == normal, "%d rows differ" % rows_differing(after, normal))

        if want("designs"):
            def grab():
                p = os.path.join(out, "designs.png"); u.h.shot(p); return pngdec.decode(p)[2]
            design = lambda: u.u8("g_satoru_border") >> 3 & 15
            first = design(); u.menu_open(); u.tap(RIGHT, 14); u.tap(RIGHT, 14); u.tap(A, 60)
            u.tap(UP, 14); u.tap(A, 30)                   # Display, its last line, the list
            torn = []; seen = [design()]
            for key in [DOWN] * 11 + [UP] * 11:
                old, was = grab(), design(); pics = []
                u.h.cmd("keys %x" % key)
                for f in range(5):
                    u.h.frames(1); pics.append(grab())
                u.h.cmd("keys 0"); u.h.frames(12); new, now = grab(), design(); seen.append(now)
                if max(was, now) < 10:                    # (the others have flakes that move)
                    torn += ["%d>%d, picture %d" % (was, now, i) for i, q in enumerate(pics) if q != old and q != new]
            check("designs", "the list steps through every design", len(set(seen)) >= 11 and seen[-1] == seen[0], seen)
            check("designs", "every picture is one design's, as a whole", not torn, "%d not: %s" % (len(torn), torn[:4]))
            for i in range(3): u.tap(B, 90)
            after = u.shot("designs_closed")
            check("designs", "the design and the picture as before", design() == first and after == normal,
                  "%d rows differ" % rows_differing(after, normal))

        if want("language"):
            u.menu_open(); order = u.page_tiles(); pos = order.index(T_LANG); l0 = u.u8("language"); seq = []
            for i in range(pos): u.tap(RIGHT, 14)
            shots = []
            for i in range(5):
                u.tap(A, 20); seq.append(u.u8("language")); shots.append(u.shot("lang%d" % seq[-1]))
            check("language", "five presses go through 5 languages and back", sorted(seq) == [0, 1, 2, 3, 4] and seq[-1] == l0, seq)
            check("language", "each language draws other names", len(set(map(repr, shots))) == 5)
            check("language", "the tiles stay on screen", u.ui_icons() == 2 and u.tile_sprites() == (32, 0))
            u.menu_close()

        full = None
        if want("modes") or want("menu-full") or want("screen-setting"):
            shots = {}
            for i, mode in enumerate((1, 2, 3, 0)):
                u.lleft()
                check("modes", "R+Right %d: stretchmode %d" % (i + 1, mode), u.u8("stretchmode") == mode, u.u8("stretchmode"))
                shots[mode] = u.shot("mode%d" % mode)
            full = shots[1]
            check("modes", "Full, 4:3 and 10:9 are three other pictures",
                  len({repr(shots[1]), repr(shots[2]), repr(shots[3]), repr(normal)}) == 4)
            check("modes", "Normal as before", shots[0] == normal, "%d rows differ" % rows_differing(shots[0], normal))
            check("modes", "the 16 one-colour tiles are there", u.solid_tiles_ok())
            f = u.h.read(0x06004000, 0x1000)
            check("modes", "the menu font's VRAM as before", f == font0, "%d bytes differ" % sum(1 for x, y in zip(f, font0) if x != y))
            check("modes", "sprite cells as before", u.obj_cells(0x4000) == obj0)

        if want("menu-full"):
            u.lleft(); f1 = u.shot("full")
            check("menu-full", "Full as with the first R+Right", f1 == full, "%d rows differ" % rows_differing(f1, full))
            u.menu_open(); grid = u.shot("full_menu")
            ids = u.page_tiles(); on, odd = u.tile_sprites()
            check("menu-full", "the page's 8 pictures are in the sprite cells", None not in ids, ids)
            check("menu-full", "32 tile sprites, sprites on in every line",
                  (on, odd) == (32, 0) and u.lines_without_sprites() == [0, 0], "%s %s" % ((on, odd), u.lines_without_sprites()))
            u.menu_close(); f2 = u.shot("full_closed")
            check("menu-full", "full screen as before the menu", f2 == full, "%d rows differ" % rows_differing(f2, full))
            for i in range(3): u.lleft()
            n2 = u.shot("full_to_normal")
            check("menu-full", "back to Normal with R+Right: as before", u.u8("stretchmode") == 0 and n2 == normal,
                  "%d rows differ" % rows_differing(n2, normal))

        if want("screen-setting"):
            def screen_step(times):
                u.menu_open(); order = u.page_tiles(); pos = order.index(T_DISPLAY)
                for i in range(pos): u.tap(RIGHT, 14)
                u.tap(A, 90)
                for i in range(3): u.tap(DOWN, 14)        # Palette, Gamma, GBC colors, Screen
                for i in range(times): u.tap(A, 150)
                u.tap(B, 90); u.menu_close()
            screen_step(1); f = u.shot("setting_full")
            check("screen-setting", "the menu sets Full", u.u8("stretchmode") == 1, u.u8("stretchmode"))
            check("screen-setting", "Full as with R+Right", f == full, "%d rows differ" % rows_differing(f, full))
            screen_step(3); n3 = u.shot("setting_normal")
            check("screen-setting", "the menu sets Normal again", u.u8("stretchmode") == 0, u.u8("stretchmode"))
            check("screen-setting", "Normal as before", n3 == normal, "%d rows differ" % rows_differing(n3, normal))
            check("screen-setting", "the 16 one-colour tiles are there", u.solid_tiles_ok())
    finally:
        u.close()
    return res


def blink_rom(path, logo):
    """A Game Boy game: a picture that stands still, ten sprites in even frames and ten others in odd ones."""
    rom = bytearray(0x8000)
    rom[0x100:0x104] = b"\x00\xC3\x50\x01"
    rom[0x104:0x134] = open(logo, "rb").read()[0x104:0x134]
    rom[0x134:0x13F] = b"UITEST BLNK"
    code = bytes.fromhex("F331FEFF"                       # di / sp
        "F044FE9020FA" "AFE040E042E043"                   # line 144: LCD off, SCY and SCX 0
        "210080" "110004" "0600" "1A22130520FA"           # 16 tiles
        "210098" "7DE607227CFE9C20F7"                     # the map: tiles 0-7 side by side
        "2100C0" "110005" "010002" "1A22130B78B120F8"     # the two OAMs: $C000, $C100
        "2180FF" "110007" "060A" "1A22130520FA"           # the DMA routine in HRAM
        "3EE4E047E048E049" "3E93E040" "0EC0"              # palettes, LCD on; C: the OAM's page
        "F044FE9020FA" "79EE014F" "CD80FF" "F044FE9028FA" "18EA")   # each line 144: the other one
    rom[0x150:0x150 + len(code)] = code
    for i in range(16):
        for y in range(8):
            rom[0x400 + i * 16 + y * 2] = (0x18 << (i & 3) | i * 17 >> (y & 3)) & 0xFF if i < 8 else 0x7E
            rom[0x401 + i * 16 + y * 2] = 0x3C if i >= 8 else (i * 29 + y * 7) & 0x55
    for half in range(2):
        for i in range(10):
            at = 0x500 + half * 0x100 + (half * 10 + i) * 4
            rom[at:at + 4] = bytes((30 + i * 12, 20 + i * 14 if half else 150 - i * 13, 8 + i % 8, 0))
    rom[0x700:0x708] = bytes.fromhex("E0463E283D20FDC9")
    s = 0
    for v in rom[0x134:0x14D]: s = (s - v - 1) & 0xFF
    rom[0x14D] = s
    open(path, "wb").write(rom)


def run_blink(emu, elf, roms, out):
    res = []
    def check(what, ok, detail=""):
        res.append(dict(rom="blink", test="blink", check=what, ok=bool(ok), detail=str(detail)))
        print("  %-15s %-52s %s %s" % ("blink", what, "ok  " if ok else "FAIL", detail if not ok else ""))
    rom = os.path.join(tempfile.mkdtemp(), "blink.gb"); blink_rom(rom, os.path.join(roms, ROMS[1]))
    print("blink (made here)")
    u = UI(emu, elf, rom, out, "blink")
    try:
        def grab(n):                                      # the pictures of n GBA frames
            r = set()
            for i in range(n):
                r.add(repr(u.shot("tmp"))); u.shots -= 1; u.h.frames(1)
            return r
        u.s.run_gb_frames(300, absolute=True)
        normal = grab(12)
        check("the normal picture has two halves of the sprites", len(normal) == 2, len(normal))
        menu = set()
        for k in range(6):
            u.h.frames(20 + k); u.menu_open(); menu.add(repr(u.shot("normal_menu%d" % k))); u.menu_close()
        check("the menu over it: at most two pictures", len(menu) <= 2, len(menu))
        u.lleft(); u.h.frames(400)
        full = grab(12)
        check("full screen: one picture, with all of the sprites", u.u8("stretchmode") == 1 and len(full) == 1, len(full))
        bad = []; worse = []
        for k in range(8):
            u.h.frames(40 + k)
            if k >= 4: u.h.cmd("step %d" % (4000 * (k - 3)))
            u.menu_open(); p = repr(u.shot("full_menu%d" % k)); bad += [k] if p not in menu else []
            u.menu_close(); u.h.frames(400); worse += [k] if not grab(8) <= full else []
        check("the menu from full screen is the same, at 8 moments", not bad, "not at %s" % bad)
        check("full screen as before after each of them", not worse, "not after %s" % worse)
        other = 0
        for k in range(4):
            u.h.frames(30 + k)
            u.h.cmd("keys %x" % R); u.h.frames(4); u.h.cmd("keys %x" % (R | LEFT))
            other += len(grab(24) - full - normal); u.h.cmd("keys 0")
            check("R+Left %d: Normal, as before" % (k + 1), u.u8("stretchmode") == 0 and grab(8) <= normal)
            u.lleft(); u.h.frames(400)
        check("no other picture on the way there", other == 0, "%d others" % other)
    finally:
        u.close()
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--emu", required=True); ap.add_argument("--elf", required=True)
    ap.add_argument("--roms", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--only", help="tests whose name matches this regular expression")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    res = []
    for r in ROMS:
        path = os.path.join(a.roms, r)
        if not os.path.exists(path):
            print("missing", path); res.append(dict(rom=r, test="rom", check="present", ok=False, detail="")); continue
        print(r)
        res += run_rom(a.emu, a.elf, path, a.out, os.path.basename(r).split(".")[0], a.only)
    if (not a.only or re.search(a.only, "blink")) and os.path.exists(os.path.join(a.roms, ROMS[1])):
        res += run_blink(a.emu, a.elf, a.roms, a.out)
    json.dump(res, open(os.path.join(a.out, "uitest.json"), "w"), indent=1)
    bad = [x for x in res if not x["ok"]]
    print("%d checks, %d failed" % (len(res), len(bad)))
    sys.exit(1 if bad else 0)


main()
