# Originally from MiGoomba by Michele Primavera (https://github.com/michyprima/migoomba).
"""Battery-save round trips through Satoru's SRAM handling, using small generated ROMs: MBC2
(512 x 4 bits, written through to GBA SRAM like any cart RAM up to 8KB) and MBC5 with 32KB of RAM
(the counter in RAM bank 3; written through to the live 32KB area while the game runs).
"mbc5_32k_close" disables cart RAM after every access, as Pokemon does: with 32KB of GBA SRAM,
where 32KB cart RAM can't be kept live, the auto save packs it whenever the game does that.

The ROM keeps a counter in cart RAM at $A000. At boot it reports the stored value, writes 1 if
it was empty (0, or 15: new cart RAM reads $FF, as on most carts and in mGBA), and increments it
on each A press; every report puts the value in D and runs LD B,B.
Each harness run is one power-on; the GBA battery save (.sav) is kept between runs.

"same 16KB": two ROMs that differ only in their header title, as Pokemon Gold and Silver differ
after their first 16KB, must keep their own cart RAM; and a save of a version before 1.2 (entries
keyed by the first 16KB alone, sram.c checksum_this_old) must stay the game's whose title it has,
whichever of the two starts first.

"menu names": the two ROMs behind a game list with names (namestest.table), each with a saved state:
the load state menu shows each entry under its ROM's name in the list and marks the running game's
with '*'; an older version's entry too (found by its key and title); without names the titles.

"delete menu": GBA SRAM filled by two saved states, so that the game's cart RAM doesn't fit when it is
packed: SELECT in the menu that comes up deletes the chosen entry, and the save then goes in (MBC2,
whose cart RAM is packed at the start); the running game's own cart RAM entry ('*', 32KB cart RAM
packed from Satoru's menu on 32KB GBA SRAM, grown by bytes written into it) is not deleted.

"game list": two ROMs behind the game list, which runs the one under the cursor from its saved cart RAM.
The one the cursor only passes over writes its first value as it starts: its packed cart RAM must stay
empty (Pokemon Prism wrote 4 bytes at each start; 64KB GBA SRAM packed them as the cursor moved on, 32KB
by the auto save). The chosen one keeps what it wrote in the list, though it writes nothing after it.

usage: savetest.py --emu satoru.gba --elf satoru.elf --out DIR      (exit status 1 on a failure)
"""
import argparse, os, struct, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from harness import Harness, Satoru, symbols
import satorusave

KEY_A, KEY_B, KEY_SELECT, KEY_START, KEY_R, KEY_L = 0x001, 0x002, 0x004, 0x008, 0x100, 0x200
KEY_MENU = KEY_L | KEY_R | KEY_SELECT     # with L held first: opens the menu (L+R; L+Select if chosen, and in older builds)


def build_rom(path, logo_source, kind, title=b"SAVETEST"):
    """Hand-assembled MBC2 + battery ROM (kind "mbc2", cart type $06) or MBC5 + 32KB RAM + battery
    (kind "mbc5_32k", cart type $1B, counter in RAM bank 3; "mbc5_32k_close" also disables cart
    RAM after each access; "huc3_32k_close" is that as a HuC-3 cart, type $FE, whose $0000 write
    of $00 is its read-only mode: Robopon and Pocket Family leave cart RAM that way, and Pocket
    Family GB2 then keeps writing the mode and the RAM bank while it waits; "huc3_32k_open"
    never switches cart RAM off and goes to the clock's mode $0B and back on every pass, as
    Robopon does)."""
    code, labels, fixups = bytearray(), {}, []
    close = kind.endswith("_close")
    enable = (0x3E, 0x0A, 0xEA, 0x00, 0x00)    # ld a,$0A / ld ($0000),a   enable cart RAM
    disable = (0xAF, 0xEA, 0x00, 0x00)         # xor a / ld ($0000),a      disable cart RAM

    def emit(*b): code.extend(b)
    def label(n): labels[n] = 0x150 + len(code)
    def jr(op, target): emit(op, 0); fixups.append(("jr", len(code) - 1, target))
    def call(target): emit(0xCD, 0, 0); fixups.append(("abs", len(code) - 2, target))

    emit(0xF3)                         # di
    emit(0x31, 0xFE, 0xFF)             # ld sp,$FFFE
    emit(0x3E, 0x0A, 0xEA, 0x00, 0x00) # ld a,$0A / ld ($0000),a   enable cart RAM
    if kind != "mbc2":
        emit(0x3E, 0x03, 0xEA, 0x00, 0x40)  # ld a,3 / ld ($4000),a   RAM bank 3
    call("report")
    emit(0x7A, 0xB7)                   # ld a,d / or a
    jr(0x28, "init")                   # jr z,init
    emit(0xFE, 0x0F)                   # cp $0F                    new cart RAM reads $FF
    jr(0x20, "loop")                   # jr nz,loop
    label("init")
    if close:
        emit(*enable)
    emit(0x3E, 0x01, 0xEA, 0x00, 0xA0) # ld a,1 / ld ($A000),a
    call("report")
    label("loop")
    if kind == "huc3_32k_close":
        emit(*disable)                 # (Pocket Family GB2 writes its mode $00 again and again,
        emit(0x3E, 0x03, 0xEA, 0x00, 0x40)  # and selects its RAM bank while cart RAM is off)
    if kind == "huc3_32k_open":        # (Robopon: cart RAM stays on; the clock's mode and back
        emit(0x3E, 0x0B, 0xEA, 0x00, 0x00, 0x3E, 0x0A, 0xEA, 0x00, 0x00)   # on every pass)
    emit(0x3E, 0x10, 0xE0, 0x00)       # ld a,$10 / ldh ($00),a   select buttons
    emit(0xF0, 0x00, 0xCB, 0x47)       # ldh a,($00) / bit 0,a     A pressed = 0
    jr(0x20, "loop")                   # jr nz,loop
    if close:
        emit(*enable)
    emit(0xFA, 0x00, 0xA0, 0x3C, 0xE6, 0x0F, 0xEA, 0x00, 0xA0)  # ld a,($A000) / inc a / and $0F / ld ($A000),a
    call("report")
    label("release")
    emit(0xF0, 0x00, 0xCB, 0x47)       # ldh a,($00) / bit 0,a
    jr(0x28, "release")                # jr z,release
    jr(0x18, "loop")                   # jr loop
    label("report")
    if close:
        emit(*enable)
        emit(0xFA, 0x00, 0xA0, 0xE6, 0x0F, 0x57)  # ld a,($A000) / and $0F / ld d,a
        emit(*disable)
        emit(0x40, 0xC9)                          # ld b,b / ret
    else:
        emit(0xFA, 0x00, 0xA0, 0xE6, 0x0F, 0x57, 0x40, 0xC9)  # ld a,($A000) / and $0F / ld d,a / ld b,b / ret

    for fix, at, target in fixups:
        dest = labels[target]
        if fix == "jr":
            off = dest - (0x150 + at + 1)
            assert -128 <= off <= 127
            code[at] = off & 0xFF
        else:
            code[at], code[at + 1] = dest & 0xFF, dest >> 8

    rom = bytearray(0x8000)
    rom[0x100:0x104] = b"\x00\xC3\x50\x01"                # nop / jp $0150
    rom[0x104:0x134] = open(logo_source, "rb").read()[0x104:0x134]
    rom[0x134:0x134 + len(title)] = title
    if kind == "mbc2":
        rom[0x147], rom[0x148], rom[0x149] = 0x06, 0x00, 0x00  # MBC2 + battery, 32kB ROM
    elif kind.startswith("huc3"):
        rom[0x147], rom[0x148], rom[0x149] = 0xFE, 0x00, 0x03  # HuC-3, 32kB RAM
    else:
        rom[0x147], rom[0x148], rom[0x149] = 0x1B, 0x00, 0x03  # MBC5 + RAM + battery, 32kB RAM
    rom[0x14D] = (-sum(rom[0x134:0x14D]) - 25) & 0xFF      # header checksum
    rom[0x150:0x150 + len(code)] = code
    open(path, "wb").write(rom)


class Session:
    """One power-on of the GBA with the given battery save."""

    def __init__(self, gba, elf, sav, sram_kb, stepall=False):
        self.h = Harness(gba, save=sav, sram_kb=sram_kb)
        if stepall:
            self.h.stepall()
        self.elf_symbols = symbols(elf)
        self.g = Satoru(self.h, self.elf_symbols)
        self.g.boot()
        self.last = None

    def report(self, maxframes=600):
        while True:
            if not self.h.until(self.g.opcode_handler(0x40), maxframes, cond=(9, -1, 0x40)):
                return None
            r = self.h.regs()
            now = self.h.cycles()
            self.h.step(1)
            # A GBA interrupt taken right at the handler's first instruction comes back to it: the same
            # LD B,B (same PC, same cycles left in the line) within a fifth of a frame is not a second
            # report (after a quick load it is one)
            if self.last is None or (r[9], r[8]) != self.last[:2] or now - self.last[2] > 50000:
                break
        self.last = (r[9], r[8], now)
        return (r[6] >> 24) & 0xFF

    def press(self, keys, hold=6, after=20):
        self.h.cmd("keys %x" % keys)
        self.h.frames(hold)
        self.h.cmd("keys 0")
        self.h.frames(after)

    def press_a(self):
        """Press A and catch the report it triggers (the ROM reports while the key is still held).
        Waits first: the ROM's boot reports happen during Satoru's menu fade-in, whose UI would
        swallow the press."""
        self.h.frames(60)
        self.h.cmd("keys %x" % KEY_A)
        d = self.report(120)
        self.h.cmd("keys 0")
        self.h.frames(20)
        return d

    def menu(self):
        """Open Satoru's menu (hold L, then R and Select with it) and close it again (B)."""
        self.h.frames(60)
        self.h.cmd("keys %x" % KEY_L)
        self.h.frames(4)
        self.press(KEY_MENU, hold=6, after=90)
        self.press(KEY_B, hold=6, after=90)

    def quick_keys_on(self):
        """Switch the quick save and quick load keys on, as their lines in the Save and Load menus do
        (bits 2 and 7 of satoru_border; off in a new config)."""
        a = self.elf_symbols.get("g_satoru_border")
        if a:
            self.h.write(a, bytes([self.h.read(a, 1)[0] | 0x84]))

    def hotkey(self, second, shot=None):
        """Satoru hotkeys: hold R, then press SELECT (quick save) or START (quick load)."""
        self.quick_keys_on()
        self.h.frames(60)
        self.h.cmd("keys %x" % KEY_R)
        self.h.frames(4)
        self.press(KEY_R | second, hold=4, after=0)
        self.h.cmd("keys 0")
        self.h.frames(120)
        if shot:
            self.h.shot(shot)

    def close(self):
        self.h.frames(30)
        self.h.close()


def run(emu, elf, out):
    os.makedirs(out, exist_ok=True)
    logo = os.path.join(os.path.dirname(os.path.abspath(__file__)), "roms", "mooneye-test-suite",
                        "emulator-only", "mbc2", "ram.gb")
    results = {}
    # GBA SRAM size: 32KB is mGBA's usual; 64KB (flash carts) also keeps 32KB cart RAM live. With
    # 32KB of GBA SRAM, 32KB cart RAM is only packed from the menu, so only "menu" applies.
    # mbc5_32k_close on 64KB must stay live (the auto save must not release the live area); on
    # 32KB the auto save packs it as the game disables cart RAM, so every case applies there too.
    for kind, sram_kb in (("mbc2", 32), ("mbc2", 64), ("mbc5_32k", 64), ("mbc5_32k", 32),
                          ("mbc5_32k_close", 64), ("mbc5_32k_close", 32),
                          ("huc3_32k_close", 64), ("huc3_32k_close", 32),
                          ("huc3_32k_open", 64), ("huc3_32k_open", 32)):
        rom = os.path.join(out, "savetest_%s.gb" % kind)
        build_rom(rom, logo, kind)
        gba = os.path.join(out, "savetest_%s.gba" % kind)
        open(gba, "wb").write(open(emu, "rb").read() + open(rom, "rb").read())
        tests = ("menu",) if (kind, sram_kb) == ("mbc5_32k", 32) else ("power cycle", "savestate", "menu")
        for name, r in run_kind(gba, elf, os.path.join(out, "%s_%dk" % (kind, sram_kb)), sram_kb, tests).items():
            results["%s %dK SRAM %s" % (kind, sram_kb, name)] = r
    for kind, sram_kb in (("mbc2", 32), ("mbc5_32k", 64)):
        results["%s %dK SRAM same 16KB" % (kind, sram_kb)] = run_same16k(emu, elf, logo, kind, sram_kb,
                                                                       os.path.join(out, "same16k_%s_%dk" % (kind, sram_kb)))
    results["menu names"] = run_menu_names(emu, elf, logo, os.path.join(out, "menu_names"))
    results["delete menu"] = run_delete_menu(emu, elf, logo, os.path.join(out, "delete_menu"))
    for kind, sram_kb in (("mbc2", 32), ("mbc5_32k", 64)):
        results["%s %dK SRAM save menu" % (kind, sram_kb)] = run_save_menu(emu, elf, logo, kind, sram_kb,
                                                                      os.path.join(out, "savemenu_%s_%dk" % (kind, sram_kb)))
    for kind, sram_kb in (("mbc2", 32), ("mbc5_32k", 64), ("mbc5_32k_close", 32)):
        results["%s %dK SRAM game list" % (kind, sram_kb)] = run_rom_list(emu, elf, logo, kind, sram_kb,
                                                                     os.path.join(out, "list_%s_%dk" % (kind, sram_kb)))
    return results


def run_save_menu(emu, elf, logo, kind, sram_kb, out):
    """States saved in the Save menu, without and with its quick save line switched first (up to v1.20 that
    dropped the state made for the menu: the entry picked was erased, <NEW> made none)."""
    os.makedirs(out, exist_ok=True)
    rom = os.path.join(out, "%s.gb" % kind)
    build_rom(rom, logo, kind)
    gba = rom[:-3] + ".gba"
    open(gba, "wb").write(open(emu, "rb").read() + open(rom, "rb").read())
    sav = os.path.join(out, "%s.sav" % kind)
    if os.path.exists(sav):
        os.remove(sav)

    def states():
        return [bytes(e.raw) for e in satorusave.SatoruSave(open(sav, "rb").read()).entries if e.type == satorusave.STATESAVE]

    def save(*keys):                                   # one power-on: the counter goes up, then the Save menu
        s = Session(gba, elf, sav, sram_kb); s.report(); s.press_a(); s.h.frames(60)
        on = s.h.read(s.elf_symbols["g_satoru_border"], 1)[0] >> 2 & 1
        s.h.cmd("keys %x" % KEY_L); s.h.frames(4); s.press(KEY_MENU, after=90)
        for k in (KEY_A,) + keys:                      # Save is the first tile
            s.press(k, after=60)
        s.press(KEY_B, after=90); s.close()
        return on
    UP, DOWN = 0x40, 0x80
    save(KEY_A); one = states()                                    # <NEW>
    save(DOWN, DOWN, KEY_A, UP, UP, KEY_A); two = states()         # the line switched, then the state there
    off = save(DOWN, DOWN, KEY_A, UP, KEY_A); three = states()     # switched, then <NEW>
    on = save(); four = states()
    return dict(states=[len(x) for x in (one, two, three, four)], replaced=one != two, kept=three[:1] == two[:1],
                switch=[off, on], ok=[len(x) for x in (one, two, three, four)] == [1, 1, 2, 2] and one != two
                and three[:1] == two[:1] and [off, on] == [1, 0])


def run_delete_menu(emu, elf, logo, out):
    import random, namestest
    os.makedirs(out, exist_ok=True)
    res = {}
    for kind in ("mbc2", "mbc5_32k"):
        rom = os.path.join(out, "%s.gb" % kind)
        build_rom(rom, logo, kind)
        gba = rom[:-3] + ".gba"
        open(gba, "wb").write(open(emu, "rb").read() + open(rom, "rb").read())
        sav = os.path.join(out, "%s.sav" % kind)
        if os.path.exists(sav):
            os.remove(sav)
        s = Session(gba, elf, sav, 32); s.report(); s.report(); s.press_a(); s.menu(); s.close()   # 2, packed
        sv = satorusave.SatoruSave(open(sav, "rb").read())
        if kind == "mbc2":     # the owner's cart RAM only live: packed at the start, as a new entry
            sv.entries = [e for e in sv.entries if e.type != satorusave.SRAMSAVE]
        free = sv.save_start - 8 - sum(e.size for e in sv.entries) - 16     # 16 bytes stay free
        for title, size, key in ((b"FILLER ONE", 300, 0x11111111), (b"FILLER TWO", (free - 300) & ~3, 0x22222222)):
            raw = bytearray(size)
            struct.pack_into("<HHIII", raw, 0, size, satorusave.STATESAVE, 0, 0, key)
            raw[16:16 + len(title)] = title
            sv.entries.append(satorusave.Entry(bytes(raw)))
        open(sav, "wb").write(sv.write())
        h = Harness(gba, save=sav, sram_kb=32)     # mbc2: the delete menu comes before the game runs

        def tap(k, wait=40):
            h.cmd("keys %x" % k); h.frames(4); h.cmd("keys 0"); h.frames(wait)

        def lines():                                   # the menu's entries (a space reads as '&')
            return [t for t in (r.replace("&", " ") for _, r, _ in namestest.rows(h, -11, 31))
                    if "FILLER" in t or "SAVETEST" in t or "free up" in t]
        if kind == "mbc2":
            h.frames(400)                              # the delete menu: FILLER ONE, FILLER TWO
            shown = lines()
            tap(0x080); tap(KEY_SELECT)                # FILLER TWO goes
        else:
            g = Satoru(h, symbols(elf))
            g.boot()
            h.frames(200)
            random.seed(1)                             # the cart RAM after the counter: it packs bigger
            bank = h.u32(g.g + g.OFF_MEMMAP + 0xA * 4)     # $A000: the game keeps bank 3 in
            for at in range(0xA100, 0xA300, 0x100):      # the harness takes 449 bytes per write
                h.write((bank + at) & 0xFFFFFFFF, bytes(random.randrange(256) for _ in range(256)))
            h.cmd("keys %x" % KEY_L); h.frames(4)      # Satoru's menu: the delete menu comes up
            h.cmd("keys %x" % KEY_MENU); h.frames(6); h.cmd("keys 0"); h.frames(200)
            shown = lines()
            tap(KEY_SELECT)                            # on '*': the game's own entry stays
        tap(KEY_B, 200)                                # the save is tried again
        h.frames(100)
        h.close()
        titles = sorted("%d %s" % (e.type, e.title) for e in satorusave.SatoruSave(open(sav, "rb").read()).entries
                        if e.type != satorusave.CONFIGSAVE)
        try:
            s = Session(gba, elf, sav, 32); boot = s.report(); s.close()
        except RuntimeError:                           # the game doesn't start: the delete menu again
            boot = None
        want = (["0 FILLER ONE", "1 SAVETEST"] if kind == "mbc2" else ["0 FILLER ONE", "0 FILLER TWO", "1 SAVETEST"])
        game = [e.size for e in satorusave.SatoruSave(open(sav, "rb").read()).entries if e.type == satorusave.SRAMSAVE]
        # the room asked for: the new entry (MBC2) less the 16 bytes free, and 4 (sram.c drawstates);
        # for the grown entry it is the growth, which the failed save doesn't show
        ask = ("Please free up %d bytes" % (game[0] + 4 - 16) if kind == "mbc2" and game
               else next((x for x in shown if "free up" in x), "?"))
        menu = ([ask, " State FILLER ONE", " State FILLER TWO"] if kind == "mbc2"
                else [ask, "*Save  SAVETEST", " State FILLER ONE", " State FILLER TWO"])
        res[kind] = dict(menu=shown, entries=titles, next_boot=boot,
                         ok=shown == menu and titles == want and boot == 2)
    res["ok"] = all(r["ok"] for r in res.values())
    return res


def run_rom_list(emu, elf, logo, kind, sram_kb, out):
    """Two ROMs behind the game list: the list runs the one under the cursor from its saved cart RAM.
    The first, only passed over, writes 1 into its empty cart RAM as it starts: that isn't kept. The
    second is chosen with Start and writes nothing after its start: the 1 it wrote in the list is kept
    (with 32KB GBA SRAM it is packed as it is chosen)."""
    import namestest
    os.makedirs(out, exist_ok=True)
    roms = []
    for title in (b"SAVETEST AAA", b"SAVETEST BBB"):
        rom = os.path.join(out, title.decode()[-3:] + ".gb")
        build_rom(rom, logo, kind, title)
        roms.append(open(rom, "rb").read())
    gba = os.path.join(out, "list.gba")
    open(gba, "wb").write(open(emu, "rb").read() + b"".join(roms))
    sav = os.path.join(out, "list.sav")
    if os.path.exists(sav):
        os.remove(sav)
    at = 0 if kind == "mbc2" else 0x6000           # the counter: $A000 (MBC5: in RAM bank 3)

    def tap(h, k, wait):
        h.cmd("keys %x" % k); h.frames(4); h.cmd("keys 0"); h.frames(wait)
    h = Harness(gba, save=sav, sram_kb=sram_kb)
    h.frames(150); h.frames(120)                     # the list, AAA under the cursor (the auto save waits 30 frames)
    first = [t for _, t, _ in namestest.rows(h, 4, 2)]
    tap(h, 0x080, 150)                               # down: BBB
    tap(h, KEY_START, 300)                           # chosen (A would count one more in the game)
    played = Satoru(h, symbols(elf)).gb_read(0xA000, 1)[0] & 0x0F
    h.close()
    h = Harness(gba, save=sav, sram_kb=sram_kb)      # the next power-on packs BBB's cart RAM
    h.frames(200)
    h.close()
    sv = satorusave.SatoruSave(open(sav, "rb").read())
    got = []
    for rom in roms:
        e = sv.find(satorusave.SRAMSAVE, satorusave.rom_checksum(rom))
        got.append(e[0].cart_ram()[at] & 0x0F if e else None)
    return dict(list=first, counters=got, played=played,
                ok=[t[2:25].rstrip() for t in first] == ["SAVETEST AAA", "SAVETEST BBB"]   # (column 26 on: the logo)
                and got[0] in (0, 15) and played == 1 and got[1] == played)


def run_same16k(emu, elf, logo, kind, sram_kb, out):
    os.makedirs(out, exist_ok=True)
    gbas, roms = [], []
    for title in (b"SAVETEST GOLD", b"SAVETEST SLVR"):
        rom = os.path.join(out, title.decode().replace(" ", "_") + ".gb")
        build_rom(rom, logo, kind, title)
        roms.append(open(rom, "rb").read())
        gbas.append(rom[:-3] + ".gba")
        open(gbas[-1], "wb").write(open(emu, "rb").read() + roms[-1])
    assert satorusave.rom_checksum_old(roms[0]) == satorusave.rom_checksum_old(roms[1])
    S = lambda g, sav: Session(gbas[g], elf, sav, sram_kb)
    res = {}

    # the two take turns on one save: each finds its own value
    sav = os.path.join(out, "turns.sav")
    if os.path.exists(sav):
        os.remove(sav)
    s = S(0, sav); gold = [s.report(), s.report(), s.press_a()]; s.close()       # empty, 1, 2
    s = S(1, sav); silver = [s.report(), s.report()]; s.close()                   # empty, 1
    s = S(0, sav); gold.append(s.report()); s.close()                            # 2
    s = S(1, sav); silver.append(s.report()); s.close()                          # 1
    res["turns"] = dict(gold=gold, silver=silver)
    ok = gold[0] in (0, 15) and gold[1:] == [1, 2, 2] and silver[0] in (0, 15) and silver[1:] == [1, 1]

    # an older version's save: gold's cart RAM keyed by the 16KB part alone (also as the owner of the
    # cart RAM in GBA SRAM); silver starts first and must not take it, gold then finds its value
    sav2 = os.path.join(out, "older.sav")
    if os.path.exists(sav2):
        os.remove(sav2)
    s = S(0, sav2); s.report(); s.report(); s.press_a(); s.close()                 # gold: 2
    data = bytearray(open(sav2, "rb").read())
    sv = satorusave.SatoruSave(bytes(data))
    new, old = satorusave.rom_checksum(roms[0]), satorusave.rom_checksum_old(roms[0])
    keyed = 0
    for e in sv.entries:
        if e.checksum == new:
            struct.pack_into("<I", e.raw, 12, old)
            keyed += 1
        if e.type == satorusave.CONFIGSAVE and e.owner == new:
            struct.pack_into("<I", e.raw, 8, old)
    open(sav2, "wb").write(sv.write())
    s = S(1, sav2); silver2 = s.report(); s.close()                              # empty
    s = S(0, sav2); gold2 = s.report(); s.close()                                # 2
    sv = satorusave.SatoruSave(open(sav2, "rb").read())
    keys = sorted("%s %s" % ({new: "gold", old: "gold(older key)",
                               satorusave.rom_checksum(roms[1]): "silver"}.get(e.checksum, "?"), e.title)
                  for e in sv.entries if e.type == satorusave.SRAMSAVE)
    res["older save"] = dict(entries_rekeyed=keyed, silver_boot=silver2, gold_boot=gold2, entries=keys)
    ok = ok and keyed == 1 and silver2 in (0, 15) and gold2 == 2 and keys == ["gold SAVETEST GOLD", "silver SAVETEST SLVR"]
    res["ok"] = ok
    return res


def run_menu_names(emu, elf, logo, out):
    import namestest
    os.makedirs(out, exist_ok=True)
    roms, gbas = [], []
    for title in (b"SAVETEST GOLD", b"SAVETEST SLVR"):
        rom = os.path.join(out, title.decode().replace(" ", "_") + ".gb")
        build_rom(rom, logo, "mbc2", title)
        roms.append(open(rom, "rb").read())
        gbas.append(rom[:-3] + ".gba")
        open(gbas[-1], "wb").write(open(emu, "rb").read() + roms[-1])
    sav = os.path.join(out, "states.sav")
    if os.path.exists(sav):
        os.remove(sav)
    for g in (0, 1):                                   # a saved state of each
        s = Session(gbas[g], elf, sav, 64); s.report(); s.report(); s.hotkey(KEY_SELECT); s.close()
    older = os.path.join(out, "older.sav")             # gold's entries keyed as before 1.2
    sv = satorusave.SatoruSave(open(sav, "rb").read())
    new, old = satorusave.rom_checksum(roms[0]), satorusave.rom_checksum_old(roms[0])
    for e in sv.entries:
        if e.checksum == new:
            struct.pack_into("<I", e.raw, 12, old)
        if e.type == satorusave.CONFIGSAVE and e.owner == new:
            struct.pack_into("<I", e.raw, 8, old)
    open(older, "wb").write(sv.write())

    def lines(names, save, game):
        img = os.path.join(out, "list.gba")
        open(img, "wb").write(open(emu, "rb").read() + (namestest.table(names) if names else b"") + b"".join(roms))
        h = Harness(img, save=save, sram_kb=64)
        h.frames(150)
        for k, w in [(0x080, 20)] * game + [(KEY_A, 400)]:          # the game from the list
            h.cmd("keys %x" % k); h.frames(4); h.cmd("keys 0"); h.frames(w)
        h.cmd("keys %x" % KEY_L); h.frames(4)                      # menu, Load (the second tile)
        h.cmd("keys %x" % KEY_MENU); h.frames(6); h.cmd("keys 0"); h.frames(90)
        for k, w in ((0x010, 14), (KEY_A, 90)):
            h.cmd("keys %x" % k); h.frames(4); h.cmd("keys 0"); h.frames(w)
        # the menu's first two entries (a space in this menu's text reads as the cell of '&')
        got = [t.replace("&", " ") for _, t, _ in namestest.rows(h, 2, 2)]
        h.close()
        return got

    named = ("Pokemon Gold named", "Silver")
    res = {"gold": lines(named, sav, 0), "silver, older save": lines(named, older, 1),
           "no names": lines(None, sav, 0)}
    res["ok"] = (res["gold"] == ["*Pokemon Gold named", " Silver"]
                 and res["silver, older save"] == [" Pokemon Gold named", "*Silver"]
                 and res["no names"] == ["*SAVETEST GOLD", " SAVETEST SLVR"])
    return res


def run_kind(gba, elf, out, sram_kb, tests):
    os.makedirs(out, exist_ok=True)
    results = {}
    S = lambda sav: Session(gba, elf, sav, sram_kb)

    # 1. power cycles: value written in one session must be there in the next
    if "power cycle" not in tests:
        return run_menu(S, out, results, live=False)
    sav = os.path.join(out, "powercycle.sav")
    if os.path.exists(sav):
        os.remove(sav)
    s = S(sav)
    first = [s.report(), s.report()]           # boot value (0 or 15: empty), after writing 1
    first.append(s.press_a())                  # 2
    s.close()
    s = S(sav)
    second = s.report()
    second_after = s.press_a()
    s.close()
    s = S(sav)
    third = s.report()
    s.close()
    results["power cycle"] = dict(session1=first, session2_boot=second, session2_after_A=second_after,
                                  session3_boot=third, ok=(first[0] in (0, 15) and first[1:] == [1, 2] and second == 2 and third == 3))

    # 2. quick save / quick load, then a write, then a power cycle
    sav = os.path.join(out, "savestate.sav")
    if os.path.exists(sav):
        os.remove(sav)
    s = S(sav)
    seq = [s.report(), s.report()]             # empty (0 or 15), 1
    s.hotkey(KEY_SELECT, os.path.join(out, "after_quicksave.png"))   # quick save with the value at 1
    seq.append(s.press_a())                    # 2
    s.hotkey(KEY_START, os.path.join(out, "after_quickload.png"))    # quick load: cart RAM should be back to 1
    after_load = s.press_a()                   # 2 if the savestate restored cart RAM, 3 if not
    s.close()
    s = S(sav)
    boot = s.report()                          # must equal the last value written
    s.close()
    results["savestate"] = dict(session1=seq, after_quickload_and_A=after_load, next_boot=boot,
                                restored_ram=after_load == 2, persisted=boot == after_load,
                                ok=(after_load == 2 and boot == after_load))

    return run_menu(S, out, results, live=True)


def run_menu(S, out, results, live):
    # 3. the menu packs cart RAM and gives it back: a write after closing it must persist too
    # (live), or, for 32KB cart RAM with 32KB of GBA SRAM, only what the menu packed is kept
    sav = os.path.join(out, "menu.sav")
    if os.path.exists(sav):
        os.remove(sav)
    s = S(sav)
    seq = [s.report(), s.report()]             # empty (0 or 15), 1
    s.menu()
    seq.append(s.press_a())                    # 2, written after the menu
    s.close()
    s = S(sav)
    boot = s.report()
    s.close()
    results["menu"] = dict(session1=seq, next_boot=boot, ok=(seq[0] in (0, 15) and seq[1:] == [1, 2] and boot == (2 if live else 1)))
    return results


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--emu", required=True)
    ap.add_argument("--elf", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    bad = 0
    for name, r in run(a.emu, a.elf, a.out).items():
        ok = r.pop("ok")
        bad += not ok
        print("%-32s %s  %s" % (name, "OK  " if ok else "FAIL", r))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
