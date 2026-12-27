# Originally from MiGoomba by Michele Primavera (https://github.com/michyprima/migoomba).
"""Battery-save round trips through Satoru's SRAM handling, using small generated ROMs: MBC2
(512 x 4 bits, written through to GBA SRAM like any cart RAM up to 8KB) and MBC5 with 32KB of RAM
(the counter in RAM bank 3; written through to the live 32KB area while the game runs).
"mbc5_32k_close" disables cart RAM after every access, as Pokemon does: with 32KB of GBA SRAM,
where 32KB cart RAM can't be kept live, the auto save packs it whenever the game does that.
"mbc5_128k_close" is that with 128KB in its header, as Chou Gals!, Game Boy Wars 3 and Mobile Golf:
Satoru keeps 32KB of them (the menu unpacked an empty save over the running game's cart RAM).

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

"save menu of a list": states stored in the Save menu of a game list with names, and of one where two entries
have the same title: the entry picked is replaced, the others stay, <NEW> adds one.

"save menu cursor": it opens on the running game's first state, or on <NEW>.

"full at start": no room for the cart RAM the last game left, and the delete menu left with B: nothing is lost.

"delete menu": GBA SRAM filled by two saved states, so that the game's cart RAM doesn't fit when it is
packed: SELECT in the menu that comes up deletes the chosen entry, and the save then goes in (MBC2,
whose cart RAM is packed at the start); the running game's own cart RAM entry ('*', 32KB cart RAM
packed from Satoru's menu on 32KB GBA SRAM, grown by bytes written into it) is not deleted.

"game list": two ROMs behind the game list, which runs the one under the cursor from its saved cart RAM.
The one the cursor only passes over writes its first value as it starts: its packed cart RAM must stay
empty (Pokemon Prism wrote 4 bytes at each start; 64KB GBA SRAM packed them as the cursor moved on, 32KB
by the auto save). The chosen one keeps what it wrote in the list, though it writes nothing after it.

"sound state": channels 1 and 3 play when the state is saved, the game's last write to their NRx4 being
without the start bit (Aladdin's channel 3); channel 2's note is over, its last write with it. Loaded after
a power-on 1 and 3 must play again, with the wave, and 2 stay silent.

"SGB state": a Super Game Boy game's state holds its colours, attributes, screen mask, the palettes and
attribute files sent for later and its border: loaded after a power-on, before the game has sent any, all are
back and on the display. The size in its header leaves them out (versions up to v1.20 must not see them), and
where there is no room for all of it (GBA SRAM filled in the Save menu) it goes in without the border,
then without the files, then without any of it. Satoru's own border is not saved.

"full screen, memory": what a game has in memory is the same after the full screen comes on, after Satoru's menu in it, and
when it is switched off and on: work RAM, and in an SGB game its palettes and the palettes and attribute files sent for later. The
full screen keeps other things in place of those in a CGB game, and cleared one of the palettes in every game: Rock'n Monster!!
had black sprites. In an SGB game's state, too, saved in one kind of picture and loaded in the other, and when the Load menu goes
to that game from a CGB one.

"auto save off": the switch in the menu's settings. A 32KB game on 32KB of GBA SRAM is then packed only when
Satoru's menu opens, or before the GBA goes to sleep by itself.

usage: savetest.py --emu satoru.gba --elf satoru.elf --out DIR      (exit status 1 on a failure)
"""
import argparse, itertools, os, random, shutil, struct, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from harness import Harness, Satoru, symbols
import satorusave

KEY_A, KEY_B, KEY_SELECT, KEY_START, KEY_R, KEY_L = 0x001, 0x002, 0x004, 0x008, 0x100, 0x200
KEY_MENU = KEY_L | KEY_R | KEY_SELECT     # with L held first: opens the menu (L+R; L+Select if chosen, and in older builds)


def build_rom(path, logo_source, kind, title=b"SAVETEST", sgb=False):
    """Hand-assembled MBC2 + battery ROM (kind "mbc2", cart type $06) or MBC5 + 32KB RAM + battery
    (kind "mbc5_32k", cart type $1B, counter in RAM bank 3; "mbc5_32k_close" also disables cart
    RAM after each access; "huc3_32k_close" is that as a HuC-3 cart, type $FE, whose $0000 write
    of $00 is its read-only mode: Robopon and Pocket Family leave cart RAM that way, and Pocket
    Family GB2 then keeps writing the mode and the RAM bank while it waits; "huc1_32k_close" as a HuC-1
    cart, type $FF, which has no such switch: Pokemon Card GB writes the $00 all the same; "huc3_32k_open"
    never switches cart RAM off and goes to the clock's mode $0B and back on every pass, as
    Robopon does)."""
    code, labels, fixups = bytearray(), {}, []
    close = kind.endswith("_close")
    ram_size = 4 if "128k" in kind else 3
    kind = kind.replace("128k", "32k")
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
    elif kind.startswith("huc1"):
        rom[0x147], rom[0x148], rom[0x149] = 0xFF, 0x00, 0x03  # HuC-1, 32kB RAM
    else:
        rom[0x147], rom[0x148], rom[0x149] = 0x1B, 0x00, ram_size  # MBC5 + RAM + battery, 32kB RAM (or 128)
    if sgb:
        rom[0x146], rom[0x14B] = 0x03, 0x33
    rom[0x14D] = (-sum(rom[0x134:0x14D]) - 25) & 0xFF      # header checksum
    rom[0x150:0x150 + len(code)] = code
    open(path, "wb").write(rom)


class Session:
    """One power-on of the GBA with the given battery save."""
    stacks = None       # stackcheck.py: a list, which gets the harness of each session with its stack's use

    def __init__(self, gba, elf, sav, sram_kb, stepall=False):
        self.h = Harness(gba, save=sav, sram_kb=sram_kb)
        if stepall or Session.stacks is not None:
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
        if Session.stacks is not None:
            Session.stacks.append((self.h, self.h.stackstats()))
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
                          ("mbc5_128k_close", 64), ("mbc5_128k_close", 32),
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
    results["save menu of a list"] = run_save_menu_list(emu, elf, logo, os.path.join(out, "save_menu_list"))
    results["save menu cursor"] = run_save_menu_cursor(emu, elf, logo, os.path.join(out, "save_menu_cursor"))
    results["menu names"] = run_menu_names(emu, elf, logo, os.path.join(out, "menu_names"))
    results["full at start"] = run_full_at_start(emu, elf, logo, os.path.join(out, "full_at_start"))
    results["full, 32KB game"] = run_full_32k(emu, elf, logo, os.path.join(out, "full_32k"))
    results["no config"] = run_no_config(emu, elf, logo, os.path.join(out, "no_config"))
    results["repair"] = run_repair(emu, elf, logo, os.path.join(out, "repair"))
    results["exactly full"] = run_exactly_full(emu, elf, logo, os.path.join(out, "exactly_full"))
    results["damaged list"] = run_damaged_list(emu, elf, logo, os.path.join(out, "damaged_list"))
    results["switched off"] = run_switched_off(emu, elf, logo, os.path.join(out, "switched_off"))
    results["load without room"] = run_load_no_room(emu, elf, logo, os.path.join(out, "load_no_room"))
    results["load, other game"] = run_load_other(emu, elf, logo, os.path.join(out, "load_other"))
    results["load, cheats"] = run_load_cheats(emu, elf, logo, os.path.join(out, "load_cheats"))
    results["cheats"] = run_cheats(emu, elf, logo, os.path.join(out, "cheats"))
    results["load, or never"] = run_load_never(emu, elf, logo, os.path.join(out, "load_never"))
    results["too different"] = run_too_different(emu, elf, logo, os.path.join(out, "too_different"))
    results["enough space"] = run_enough_space(emu, elf, logo, os.path.join(out, "enough_space"))
    results["busy writer"] = run_busy_writer(emu, elf, logo, os.path.join(out, "busy_writer"))
    results["half a save"] = run_half_save(emu, elf, logo, os.path.join(out, "half_save"))
    results["menu in a save"] = run_menu_in_save(emu, elf, logo, os.path.join(out, "menu_in_save"))
    results["auto save off"] = run_auto_save_off(emu, elf, logo, os.path.join(out, "auto_save_off"))
    results["saved in time"] = run_saved_in_time(emu, elf, logo, os.path.join(out, "saved_in_time"))
    results["asked again"] = run_asked_again(emu, elf, logo, os.path.join(out, "asked_again"))
    results["went on"] = run_went_on(emu, elf, logo, os.path.join(out, "went_on"))
    results["full, compared"] = run_full_compared(emu, elf, logo, os.path.join(out, "full_compared"))
    results["quick save, live"] = run_quick_live(emu, elf, logo, os.path.join(out, "quick_live"))
    results["load in the dry run"] = run_load_dry_run(emu, elf, logo, os.path.join(out, "load_dry_run"))
    results["exit"] = run_exit(emu, elf, logo, os.path.join(out, "exit"))
    results["work data"] = run_work_data(emu, elf, logo, os.path.join(out, "work_data"))
    results["new entry"] = run_new_entry(emu, elf, logo, os.path.join(out, "new_entry"))
    results["delete menu"] = run_delete_menu(emu, elf, logo, os.path.join(out, "delete_menu"))
    for kind, sram_kb in (("mbc2", 32), ("mbc5_32k", 64)):
        results["%s %dK SRAM save menu" % (kind, sram_kb)] = run_save_menu(emu, elf, logo, kind, sram_kb,
                                                                      os.path.join(out, "savemenu_%s_%dk" % (kind, sram_kb)))
    results["questions"] = run_questions(emu, elf, logo, os.path.join(out, "questions"))
    results["damaged state"] = run_damaged_state(emu, elf, logo, os.path.join(out, "damaged_state"))
    results["sound state"] = run_sound_state(emu, elf, logo, os.path.join(out, "sound_state"))
    results["state and sound"] = run_state_sound(emu, elf, logo, os.path.join(out, "state_sound"))
    results["state and LCD"] = run_state_lcd(emu, elf, logo, os.path.join(out, "state_lcd"))
    results["SGB state"] = run_sgb_state(emu, elf, logo, os.path.join(out, "sgb_state"))
    results["full screen, memory"] = run_full_memory(emu, elf, logo, os.path.join(out, "full_memory"))
    for kind, sram_kb in (("mbc2", 32), ("mbc5_32k", 64), ("mbc5_32k_close", 32)):
        results["%s %dK SRAM game list" % (kind, sram_kb)] = run_rom_list(emu, elf, logo, kind, sram_kb,
                                                                     os.path.join(out, "list_%s_%dk" % (kind, sram_kb)))
    return results


def run_questions(emu, elf, logo, out):
    """Before something is lost Satoru asks (sram.c ask_run, from v2.0 on). In the Save menu before a state is replaced
    (another game's here, with its name in the question) or an entry deleted, in the Load menu and with R+Start before a
    state replaces a save that is not the one in it, with "Autoload state" at the start of the game, too. No, B, a key held
    or one pressed at once change nothing; Down and A do it. The quick save asks nothing, nor does a state with the same save."""
    import namestest
    sy = symbols(elf)
    if "ask_run" not in sy:
        return dict(ok=True, asks=False)
    os.makedirs(out, exist_ok=True)
    DOWN, UP, RIGHT, sav, res = 0x80, 0x40, 0x10, os.path.join(out, "q.sav"), {}
    if os.path.exists(sav):
        os.remove(sav)
    gbas = []
    for title in (b"GAME A", b"GAME B"):
        rom = os.path.join(out, title.decode()[-1] + ".gb"); build_rom(rom, logo, "mbc2", title)
        gbas.append(rom + "a"); open(gbas[-1], "wb").write(open(emu, "rb").read() + open(rom, "rb").read())

    def start(n):
        s = Session(gbas[n], elf, sav, 64); s.h.answers = False; s.report(); s.report(); s.quick_keys_on()
        return s

    def text(s):
        return " / ".join(t.replace("&", " ").strip() for _, t, _ in namestest.rows(s.h, 0, 20) if t.strip("& "))

    def menu(s, *keys):
        s.h.frames(60); s.h.cmd("keys %x" % KEY_L); s.h.frames(4); s.press(KEY_MENU, after=90)
        for k in keys:
            s.press(k, after=60)

    def entries(s):
        data = bytes(s.h.read(0xE000000, 0x10000))
        return [(e.type, e.title, bytes(e.raw)) for e in satorusave.SatoruSave(data).entries if e.type != satorusave.CONFIGSAVE]

    s = start(1); s.press_a(); s.hotkey(KEY_SELECT); res["quick save"] = not s.h.question(); s.menu(); s.close()    # GAME B, a state
    s = start(0); s.press_a(); menu(s, KEY_A, UP); old = entries(s)                              # GAME A: <NEW>, then B's state
    s.press(KEY_A, after=60); t = text(s)
    res["replace, asked"] = s.h.question() and "Replace this State?" in t and "State GAME B" in t
    s.press(KEY_A, after=40); res["replace, no"] = not s.h.question() and entries(s) == old
    s.press(KEY_A, hold=200, after=20); res["key held"] = s.h.question() and entries(s) == old
    s.press(KEY_B, after=40); s.press(KEY_A, after=4); s.press(DOWN, hold=4, after=2); s.press(KEY_A, hold=4, after=20)
    res["keys at once"] = s.h.question() and entries(s) == old
    s.press(KEY_B, after=40); s.press(KEY_SELECT, after=60); t = text(s)
    res["delete, asked"] = s.h.question() and "Really delete it?" in t and "State GAME B" in t
    s.press(KEY_B, after=40); res["delete, no"] = not s.h.question() and entries(s) == old
    s.press(KEY_SELECT, after=60); s.press(DOWN); s.press(KEY_A, after=90)
    res["delete, yes"] = entries(s) == [e for e in old if e[0] != satorusave.STATESAVE]
    s.press(KEY_B, after=60); s.press(KEY_B, after=120)
    s.hotkey(KEY_SELECT); made = s.press_a() - 1                                                      # A's state, and a newer save
    s.menu(); s.press(KEY_R | KEY_START, hold=1, after=0); s.h.cmd("keys 0"); s.h.frames(60)
    s.hotkey(KEY_START); res["load, asked"] = s.h.question()
    s.press(KEY_B, after=60); now = s.press_a(); res["load, no"] = now == made + 2
    s.hotkey(KEY_START); s.press(DOWN); s.press(KEY_A, after=120); res["load, yes"] = s.press_a() == made + 1
    menu(s, RIGHT, KEY_A, KEY_A); res["load menu, asked"] = s.h.question()
    s.press(KEY_A, after=60); res["load menu, no"] = not s.h.question() and "Load state" in text(s)
    s.press(KEY_A, after=60); s.press(DOWN); s.press(KEY_A, after=120); s.press(KEY_B, after=120)
    res["load menu, yes"] = s.press_a() == made + 1
    s.hotkey(KEY_SELECT); s.hotkey(KEY_START); res["same save"] = not s.h.question() and s.press_a() == made + 2
    s.h.write(sy["autostate"], bytes([s.h.read(sy["autostate"], 1)[0] | 1])); s.menu(); s.close()     # "Autoload state"
    s = Session(gbas[0], elf, sav, 64); s.h.answers = False; s.h.frames(200); res["autoload, asked"] = s.h.question()
    s.press(KEY_B, after=200); res["autoload, no"] = s.press_a() == made + 3; s.menu(); s.close()
    s = Session(gbas[0], elf, sav, 64); s.h.frames(300); res["autoload, yes"] = s.press_a() == made + 2
    if "loadaskset" in sy:                              # the option "Ask before loading" off (ui.h LOAD_UNASKED): only for
        s.h.write(sy["autostate"], bytes([s.h.read(sy["autostate"], 1)[0] | 8])); s.menu(); s.close()      # the player's own loading
        s = Session(gbas[0], elf, sav, 64); s.h.answers = False; s.h.frames(200); res["off: autoload, asked"] = s.h.question()
        s.press(KEY_B, after=200); res["off: autoload, no"] = s.press_a() == made + 3
        s.hotkey(KEY_START); res["off: R+Start"] = not s.h.question() and s.press_a() == made + 2
        menu(s, KEY_A); s.press(KEY_A, after=60); res["off: replace, asked"] = s.h.question()
        s.press(KEY_B, after=60); s.press(KEY_SELECT, after=60); res["off: delete, asked"] = s.h.question()
        s.press(KEY_B, after=60); s.press(KEY_B, after=60); s.press(KEY_B, after=60)
    s.close()
    res["ok"] = all(res.values())
    return res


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


def run_save_menu_list(emu, elf, logo, out):
    """The Save menu of a game list, whose entries take their names from the ROMs' keys: behind names (SATORU-NAMES-1),
    and without where two entries have the same title. Up to v1.20 the keys ran over the state made for the menu:
    the entry picked became one of 2 bytes, all behind it was lost, and <NEW> stored nothing."""
    import namestest
    os.makedirs(out, exist_ok=True)
    res, ok = {}, True
    for case, titles, names in (("names", (b"SAVETEST GOLD", b"SAVETEST SLVR"), ("Gold", "Silver")),
                                ("same title", (b"SAVETEST", b"SAVETEST"), None)):
        roms, sav = [], os.path.join(out, case.replace(" ", "_") + ".sav")
        if os.path.exists(sav):
            os.remove(sav)
        for i, title in enumerate(titles):
            rom = os.path.join(out, "%s%d.gb" % (case.replace(" ", "_"), i))
            build_rom(rom, logo, "mbc2", title)
            data = bytearray(open(rom, "rb").read())
            data[0x3F80] = i + 1                                   # (their keys differ: sram.c checksum_mem_old)
            roms.append(bytes(data))
            gba = os.path.join(out, "one.gba")
            open(gba, "wb").write(open(emu, "rb").read() + roms[-1])
            s = Session(gba, elf, sav, 64); s.report(); s.report(); s.hotkey(KEY_SELECT); s.close()
        both = os.path.join(out, "both.gba")
        open(both, "wb").write(open(emu, "rb").read() + (namestest.table(names) if names else b"") + b"".join(roms))

        def states():
            try:
                return [bytes(e.raw) for e in satorusave.SatoruSave(open(sav, "rb").read()).entries
                        if e.type == satorusave.STATESAVE]
            except SystemExit:                                     # a damaged entry
                return []
        seen = [states()]
        for keys in ((KEY_A,), (0x40, 0x40, KEY_A)):               # the first entry, then <NEW> (up past the quick save line)
            h = Harness(both, save=sav, sram_kb=64)
            h.frames(150)
            for k, w in ((KEY_A, 400), (KEY_L, 0), (KEY_MENU, 90), (KEY_A, 90)) + tuple((k, 90) for k in keys) + ((KEY_B, 90),):
                h.cmd("keys %x" % k); h.frames(6)
                if w:
                    h.cmd("keys 0"); h.frames(w)
            h.close()
            seen.append(states())
        n = [len(x) for x in seen]
        res[case] = n
        ok = ok and n == [2, 2, 3] and seen[1][0] != seen[0][0] and seen[1][1] == seen[0][1] and seen[2][:2] == seen[1]
    res["ok"] = ok
    return res


def run_save_menu_cursor(emu, elf, logo, out):
    """The Save menu opens on the running game's first state, without one on <NEW>: A twice must not replace
    another game's. The second game's comes behind 20 of the first, where the list has to scroll to it."""
    os.makedirs(out, exist_ok=True)
    sav = os.path.join(out, "cursor.sav")
    if os.path.exists(sav):
        os.remove(sav)
    gbas = []
    for i, title in enumerate((b"SAVETEST ONE", b"SAVETEST TWO")):
        rom = os.path.join(out, "cursor%d.gb" % i)
        build_rom(rom, logo, "mbc2", title)
        gbas.append(rom[:-3] + ".gba")
        open(gbas[-1], "wb").write(open(emu, "rb").read() + open(rom, "rb").read())

    def states():
        return [e for e in satorusave.SatoruSave(open(sav, "rb").read()).entries if e.type == satorusave.STATESAVE]

    def store(game):                                   # Save, and A on the line the cursor is on
        s = Session(gbas[game], elf, sav, 64); s.report(); s.press_a(); s.h.frames(60)
        s.h.cmd("keys %x" % KEY_L); s.h.frames(4); s.press(KEY_MENU, after=90)
        s.press(KEY_A, after=60)
        line = struct.unpack("<i", s.h.read(s.elf_symbols["selected"], 4))[0]
        s.press(KEY_A, after=60); s.press(KEY_B, after=90); s.close()
        return line
    lines = [store(0), store(1)]                       # <NEW>, <NEW> behind the other's
    n = [len(states())]
    save = satorusave.SatoruSave(open(sav, "rb").read())
    first = [e for e in save.entries if e.type == satorusave.STATESAVE][0]
    at = save.entries.index(first)
    save.entries[at:at] = [first] * 19
    open(sav, "wb").write(save.write())
    before = [bytes(e.raw) for e in states()]
    lines.append(store(1))
    after = [bytes(e.raw) for e in states()]
    n.append(len(after))
    return dict(lines=lines, states=n, ok=lines == [0, 1, 20] and n == [2, 21] and after[:20] == before[:20]
                and after[20] != before[20])


def run_full_at_start(emu, elf, logo, out):
    """GBA SRAM so full that at the start the last game's cart RAM, which has grown, doesn't go into its entry, and the
    delete menu is left with B. One ROM: the game goes on with what it saved last, not with the older packed cart RAM
    (up to v1.20 that ran over it). A game list, whose preview would run over it, or one ROM that is another game: the menu
    comes again until there is room. "no entry": there was no room for one, and then the cart RAM's ROM is not on the cart
    any more: the menu comes again until there is, it is packed, and the game has it when it is back. "nobody": the same,
    but all of the live cart RAM is $FF: nothing is asked for that, and it gets no entry. "old key": as "no entry", from a
    version before 1.2: the entry ("?") stays as it is, and the game starts without one. Another game can have the same old
    key (Pokemon Gold and Silver), and without a title there is no telling whose it is."""
    import random
    os.makedirs(out, exist_ok=True)
    res, rnd = {}, random.Random(3)
    for case, kind in (("8KB", "mbc2"), ("32KB", "mbc5_32k"), ("list", "mbc2"), ("other game", "mbc2"), ("no entry", "mbc2"), ("nobody", "mbc2"),
                       ("old key", "mbc2")):
        roms = []
        for title in (b"SAVETEST",) + ((b"OTHER GAME",) if case in ("list", "other game", "no entry", "nobody", "old key") else ()):
            rom = os.path.join(out, "full.gb")
            build_rom(rom, logo, kind, title)
            roms.append(open(rom, "rb").read())
        if case == "old key":                                                                      # (that key goes by the first 16KB)
            roms[1] = roms[1][:0x3000] + b"\x01" + roms[1][0x3001:]
        one, gba = os.path.join(out, "one.gba"), os.path.join(out, case + ".gba")
        open(one, "wb").write(open(emu, "rb").read() + roms[0])
        open(gba, "wb").write(open(emu, "rb").read() + (roms[1] if case in ("other game", "no entry", "nobody", "old key") else b"".join(roms[::-1])))   # the list:
                                                                                                   # on the other game first
        sav = os.path.join(out, case + ".sav")
        if os.path.exists(sav):
            os.remove(sav)
        s = Session(one, elf, sav, 64); s.report(); s.report(); s.press_a(); s.menu()             # 2, packed
        for _ in range(3):
            s.press_a()                                                                            # 5, only live
        s.close()
        data = bytearray(open(sav, "rb").read())
        sv = satorusave.SatoruSave(bytes(data))
        live = 0x8000 if kind == "mbc5_32k" else sv.save_start
        limit, used = min(live, sv.save_start), sum(e.size for e in sv.entries)
        at = live + (0x6000 if kind == "mbc5_32k" else 0)                                          # $A000 (bank 3)
        data[at + 0x100:at + 0x600] = rnd.randbytes(0x500)                                         # it packs bigger
        n = (limit - 12 - used - 16) & ~3
        fill = bytearray(n)
        struct.pack_into("<HHIII", fill, 0, n, satorusave.STATESAVE, 0, 0, 0x11111111)
        fill[16:22] = b"FILLER"
        data[4 + used:4 + used + n + 8] = fill + b"\0\0\0\0\xff\xff\xff\xff"
        if case in ("no entry", "nobody", "old key"):
            sv.entries = [e for e in sv.entries if e.type == satorusave.CONFIGSAVE]
            fill_up(sv, 60)
            if case == "old key":
                sv.config().set_owner(satorusave.rom_checksum_old(roms[0]), 0)
            data = bytearray(sv.write()[:sv.save_start]) + (data[sv.save_start:] if case != "nobody" else bytearray(b"\xFF" * 0x2000))
        open(sav, "wb").write(data)
        h = Harness(gba, save=sav, sram_kb=64); h.frames(400)
        if case == "nobody":
            shown = on_screen(type("", (), {"h": h})); h.frames(600); h.close()
            left = [e.type for e in satorusave.SatoruSave(open(sav, "rb").read()).entries if e.type == satorusave.SRAMSAVE and e.title[:1] == "?"]
            res[case] = [5 if shown is None else shown, 5 if not left else -1]
            continue

        def tap(k, wait):
            h.cmd("keys %x" % k); h.frames(4); h.cmd("keys 0"); h.frames(wait)
        if case not in ("no entry", "old key"):
            tap(KEY_SELECT, 60)                                                                    # its own entry: stays
        for _ in range(20):
            tap(KEY_B, 100)
        if case in ("list", "other game", "no entry", "old key"):
            kept = h.read(0xE000000 + at, 1)[0] & 15
            if case not in ("no entry", "old key"):                                                # (past the game's own)
                tap(0x080, 30)
            tap(KEY_SELECT, 60); tap(KEY_B, 400)                                   # FILLER goes: the list
            h.close()
            s = Session(one, elf, sav, 64); res[case] = [kept, s.report()]; s.close()
            if case == "old key":
                lost = [e for e in satorusave.SatoruSave(open(sav, "rb").read()).entries if e.type == satorusave.SRAMSAVE
                        and e.title == "?" and e.checksum == satorusave.rom_checksum_old(roms[0])]
                res[case] = [kept, 5 if len(lost) == 1 and res[case][1] != 5 else res[case]]
        else:
            h.frames(200); h.close()
            now = open(sav, "rb").read()
            res[case] = [now[at] & 15, 5 if now[at + 0x100:at + 0x600] == data[at + 0x100:at + 0x600] else -1]
    res["ok"] = all(v == [5, 5] for v in res.values())
    return res


def run_damaged_state(emu, elf, logo, out):
    """Saved states with bytes in the middle of their packed data changed: the quick load refuses them, and the game
    goes on as it was, its cart RAM too (up to v1.20 the unpacked data ran over Satoru's memory, or half of the state
    was loaded)."""
    os.makedirs(out, exist_ok=True)
    rom, gba, sav = (os.path.join(out, "damaged." + e) for e in ("gb", "gba", "sav"))
    build_rom(rom, logo, "mbc2")
    open(gba, "wb").write(open(emu, "rb").read() + open(rom, "rb").read())
    if os.path.exists(sav):
        os.remove(sav)
    s = Session(gba, elf, sav, 64); s.report(); s.report(); s.press_a(); s.hotkey(KEY_SELECT)      # saved at 2
    s.press_a(); s.close()
    good = open(sav, "rb").read()
    res = {}
    for case, at, new in (("$FF", 3, b"\xff" * 24), ("$00", 3, bytes(24)), ("end cut", 1, b"\x11\0\0"),
                          ("cart RAM", 0, b"\xff" * 8)):
        sv = satorusave.SatoruSave(good)
        e = [e for e in sv.entries if e.type == satorusave.STATESAVE][0]
        raw = bytearray(e.raw)
        packed = struct.unpack_from("<I", raw, 52)[0]                   # the state's part, then the cart RAM's
        pos = 56 + packed + 8 if at == 0 else 56 + packed // at - (24 if at == 1 else 0)
        raw[pos:pos + len(new)] = new
        e.raw = bytes(raw)
        open(sav, "wb").write(sv.write())
        try:
            s = Session(gba, elf, sav, 64)
            count = [s.report(), s.press_a(), s.press_a()]              # 3 (the cart RAM's last), 4, 5
            s.hotkey(KEY_START)
            s.last = None
            count.append(s.press_a())
            s.close()
        except Exception as x:
            count = type(x).__name__
        res[case] = dict(count=count, ok=count == [3, 4, 5, 6])
    res["ok"] = all(r["ok"] for r in res.values())
    return res


def run_state_sound(emu, elf, logo, out):
    """Notes that sound when a state is saved sound after loading it, too: channel 1 with a steady envelope and
    channel 3, each started once (A), then only given another frequency. After a power cycle the quick load has them
    playing, channel 3 with its wave (up to v1.20 the state had the wave of the GBA's other bank, and no start)."""
    os.makedirs(out, exist_ok=True)
    rom, gba, sav = (os.path.join(out, "sound." + e) for e in ("gb", "gba", "sav"))
    build_rom(rom, logo, "mbc2")
    code = bytearray((0xF3, 0x31, 0xFE, 0xFF, 0x3E, 0x10, 0xE0, 0x00,          # di / ld sp,$FFFE / buttons
                      0xF0, 0x00, 0xCB, 0x47, 0x20, 0xFA))                      # wait: A
    for reg, val in [(0x26, 0x80), (0x24, 0x77), (0x25, 0xFF), (0x1A, 0x00)] + [(0x30 + i, i * 17) for i in range(16)] + [
            (0x11, 0x80), (0x12, 0xF0), (0x13, 0x00), (0x14, 0x87), (0x14, 0x06),
            (0x1A, 0x80), (0x1C, 0x20), (0x1D, 0x00), (0x1E, 0x87), (0x1E, 0x06)]:
        code += bytes((0x3E, val, 0xE0, reg))
    code += b"\x18\xfe"
    data = bytearray(open(rom, "rb").read())
    data[0x150:0x150 + len(code)] = code
    open(gba, "wb").write(open(emu, "rb").read() + data)
    if os.path.exists(sav):
        os.remove(sav)

    def playing(s):                                 # the channels, and the wave of the bank that plays
        on = s.h.read(0x4000084, 1)[0] & 15
        s.h.write(0x4000070, b"\x80")
        wave = bytes(s.h.read(0x4000090, 16)).hex()
        s.h.write(0x4000070, b"\xc0")
        return on, wave in "00112233445566778899aabbccddeeff" * 2
    s = Session(gba, elf, sav, 64)
    s.h.frames(120)
    s.press(KEY_A)
    s.hotkey(KEY_SELECT)
    before = playing(s)
    s.close()
    s = Session(gba, elf, sav, 64)
    s.h.frames(120)
    s.hotkey(KEY_START)
    after = playing(s)
    s.close()
    return dict(before=before, after=after, ok=before == after == (5, True))


def run_sound_state(emu, elf, logo, out):
    os.makedirs(out, exist_ok=True)
    rom = os.path.join(out, "sound.gb")
    build_rom(rom, logo, "mbc2")
    gba = rom[:-3] + ".gba"
    open(gba, "wb").write(open(emu, "rb").read() + open(rom, "rb").read())
    sav = os.path.join(out, "sound.sav")
    if os.path.exists(sav):
        os.remove(sav)
    wave = bytes(range(0x10, 0x20))
    s = Session(gba, elf, sav, 64); s.report(); s.h.frames(60)

    def io(at, *b): s.h.write(0x4000000 + at, bytes(b))
    io(0x84, 0x80); io(0x80, 0x77); io(0x81, 0xFF)
    io(0x62, 0x80); io(0x63, 0xF0); io(0x64, 0x00); io(0x65, 0x87)     # channel 1, no envelope
    io(0x70, 0x40); io(0x90, *wave); io(0x70, 0xC0); io(0x73, 0x20); io(0x74, 0x00); io(0x75, 0x87)   # channel 3
    s.h.write(s.elf_symbols["GLOBAL_PTR_BASE"] + s.elf_symbols["sound_shadow"], bytes([0x80, 0x00, 0x07, 0x80, 0x00, 0x87, 0x00, 0x00, 0x07]))
    # (NR11 13 14, 21 23 24, 31 33 34 as the game wrote them last)
    s.h.frames(2)
    before = s.h.read(0x4000084, 1)[0] & 15
    s.hotkey(KEY_SELECT); s.close()
    s = Session(gba, elf, sav, 64); s.report(); s.h.frames(60)
    s.hotkey(KEY_START)
    after = s.h.read(0x4000084, 1)[0] & 15
    kept = s.h.read(0x4000090, 16) == wave
    s.h.write(0x4000070, b"\x80")                      # the bank that plays: turned, as it does
    kept = kept and s.h.read(0x4000090, 16).hex() in wave.hex() * 2
    s.close()
    return dict(playing=[before, after], wave=kept, ok=before == after == 5 and kept)
def run_state_lcd(emu, elf, logo, out):
    """A state loaded while the running game has its LCD off, and the other way round: afterwards STAT goes through
    its modes if the state's LCD is on, and stays in mode 0 if it is off (up to v1.20 as the running game had it).
    The ROM notes each STAT mode it reads at $FF80 + mode; A switches the LCD on, B off."""
    os.makedirs(out, exist_ok=True)
    rom, gba = os.path.join(out, "lcd.gb"), os.path.join(out, "lcd.gba")
    build_rom(rom, logo, "mbc2")
    code = bytes((0xF3, 0x31, 0xFE, 0xFF, 0x26, 0xFF, 0x3E, 0x10, 0xE0, 0x00,  # di / ld sp,$FFFE / ld h,$FF / buttons
                  0xF0, 0x41, 0xE6, 0x03, 0xF6, 0x80, 0x6F, 0x36, 0x01,        # loop: the mode's byte = 1
                  0xF0, 0x00, 0x47, 0xCB, 0x40, 0x20, 0x04,                    # ldh a,($00) / ld b,a / bit 0,b: A
                  0x3E, 0x91, 0xE0, 0x40,                                      # ld a,$91 / ldh ($40),a
                  0xCB, 0x48, 0x20, 0xE8, 0xAF, 0xE0, 0x40, 0x18, 0xE3))       # bit 1,b: B / xor a / ldh ($40),a / loop
    data = bytearray(open(rom, "rb").read())
    data[0x150:0x150 + len(code)] = code
    open(gba, "wb").write(open(emu, "rb").read() + data)
    res = {}
    for case, saved, running, want in (("load with LCD off", KEY_A, KEY_B, [1, 1, 1, 1]),
                                       ("load with LCD on", KEY_B, KEY_A, [1, 0, 0, 0])):
        sav = os.path.join(out, "lcd.sav")
        if os.path.exists(sav):
            os.remove(sav)
        s = Session(gba, elf, sav, 64)
        s.h.frames(120)
        s.press(saved)
        s.hotkey(KEY_SELECT)
        s.press(running)
        s.hotkey(KEY_START)
        s.h.write(s.elf_symbols["XGB_HRAM"], bytes(4))
        s.h.frames(20)
        seen = list(s.h.read(s.elf_symbols["XGB_HRAM"], 4))
        s.close()
        res[case] = dict(modes=seen, ok=seen == want)
    res["ok"] = all(r["ok"] for r in res.values())
    return res


def run_full_32k(emu, elf, logo, out):
    """32KB game on 32KB of GBA SRAM (its cart RAM is only packed), which is full. "new": the game has no entry yet:
    the delete menu says so while it plays, for each save (up to v1.20 nothing did, and what it saved was gone). "grown": its entry
    doesn't take the cart RAM any more. Left with B, the delete menu is followed by "The game is NOT saved!": B and A do
    not leave that but go back to it, only its second line goes on. That costs the running game nothing (up to v1.20 it
    went on with the older packed cart RAM); with FILLER deleted in it, the next start has the last save."""
    import random, namestest
    os.makedirs(out, exist_ok=True)
    rom, gba = os.path.join(out, "full.gb"), os.path.join(out, "full.gba")
    res = {}
    for case in ("new", "grown"):
        build_rom(rom, logo, "mbc5_32k_close" if case == "new" else "mbc5_32k")    # the first is packed as it saves
        open(gba, "wb").write(open(emu, "rb").read() + open(rom, "rb").read())
        for delete in (False, True):
            rnd = random.Random(5)
            sav = os.path.join(out, "%s%d.sav" % (case, delete))
            if os.path.exists(sav):
                os.remove(sav)
            s = Session(gba, elf, sav, 32); s.report(); s.report(); s.press_a(); s.menu(); s.close()       # 2, packed
            sv = satorusave.SatoruSave(open(sav, "rb").read())
            if case == "new":
                sv.entries = [e for e in sv.entries if e.type == satorusave.CONFIGSAVE]
            n = (sv.save_start - 8 - sum(e.size for e in sv.entries) - 16) & ~3
            raw = bytearray(n)
            struct.pack_into("<HHIII", raw, 0, n, satorusave.STATESAVE, 0, 0, 0x11111111)
            raw[16:22] = b"FILLER"
            sv.entries.append(satorusave.Entry(bytes(raw)))
            open(sav, "wb").write(sv.write())
            s = Session(gba, elf, sav, 32)

            def asked():
                return any("free up" in t.replace("&", " ") for _, t, _ in namestest.rows(s.h, -11, 31))

            def leave(back=False):
                """The delete menu, with B; then the second line of "NOT saved". Its place (0: it did not come)."""
                s.press(KEY_B, after=120)
                said = any("NOT saved" in t.replace("&", " ") for _, t, _ in namestest.rows(s.h, -11, 31))
                if said and back:
                    s.press(KEY_B, after=40)           # (nothing: a key too many)
                    s.press(KEY_A, after=120)          # back
                    if not asked():
                        return 100
                    s.press(KEY_B, after=120)
                if said:
                    s.press(0x080, after=20)
                    s.press(KEY_A, after=120)
                return int(said)

            def come(frames):
                for _ in range(0, frames, 30):
                    if asked():
                        s.h.frames(60)                 # (it scrolls in)
                        return 1
                    s.h.frames(30)
                return 0
            s.report()
            told = said = 0
            if case == "new":
                s.report()
                s.h.frames(300)
                told += asked()                        # while it plays
                said += 10 * leave()                   # (at the start, not a save yet: only the delete menu)
                early = s.press_a()                    # (soon after the start: not again)
                s.h.frames(240)
                told += 10 * asked()
                told += come(1800)                     # but after half a minute, for that save
                said += leave()
                s.h.frames(300)
            count = [s.press_a()]
            for more in range(3):                      # each save later (the game says that it is saved)
                if case == "new":
                    told += come(900)
                    said += leave(back=more == 1)
                    told += 10 * come(900)             # but not again for the same
                if more < 2:
                    count.append(s.press_a())
            if case == "grown":
                bank = s.h.u32(s.g.g + s.g.OFF_MEMMAP + 0xA * 4)
                for at in range(0xA100, 0xA400, 0x100):
                    s.h.write((bank + at) & 0xFFFFFFFF, rnd.randbytes(256))
            s.h.frames(60)
            s.h.cmd("keys %x" % KEY_L); s.h.frames(4)
            s.press(KEY_MENU, after=200)
            told += asked()
            if delete:
                if case == "grown":
                    s.press(0x080, after=40)           # past the game's own entry
                s.press(KEY_SELECT, after=60)
            said += leave()
            s.h.frames(130)
            s.press(KEY_B, after=250)                  # Satoru's menu
            s.last = None
            count.append(s.press_a())
            if delete:
                s.menu()
            s.close()
            boot = None
            if delete:
                s = Session(gba, elf, sav, 32); boot = s.report(); s.close()
            first = 3
            res["%s, %s" % (case, "room made" if delete else "left")] = dict(count=count, told=told, said=said, next_boot=boot, ok=(
                count == [first, first + 1, first + 2, first + 3] and told == (6 if case == "new" else 1)
                and boot == (first + 3 if delete else None)))
    res["ok"] = all(r["ok"] for r in res.values())
    return res


def run_no_config(emu, elf, logo, out):
    """The config says whose the live cart RAM is. A save without one (made by games without a battery), or with one
    of 48 bytes, and no room for the 160 it has now: up to v1.20 the next start took the older packed cart RAM, or
    gave it to another game. "48 bytes": kept without a question. "none": the delete menu comes at the start, for a
    game alone and for one chosen in a list; with room made its saves are kept, left with B the packed ones are
    not touched. "reserve": without a config a state leaves the config's room free."""
    import namestest
    os.makedirs(out, exist_ok=True)
    games = []
    for title in (b"GAME A", b"GAME B"):
        rom = os.path.join(out, "g.gb")
        build_rom(rom, logo, "mbc2", title)
        games.append(open(rom, "rb").read())
    images = {"A": games[0], "B": games[1], "list": games[1] + games[0],
              "none": games[0][:0x147] + b"\0" + games[0][0x148:]}
    for n, rom in images.items():
        images[n] = os.path.join(out, n + ".gba")
        open(images[n], "wb").write(open(emu, "rb").read() + rom)
    base = os.path.join(out, "base.sav")
    if os.path.exists(base):
        os.remove(base)
    for n in "AB":
        s = Session(images[n], elf, base, 32); s.report(); s.report(); s.press_a(); s.menu(); s.close()      # 2, packed
    packed = satorusave.SatoruSave(open(base, "rb").read())
    packed.settle()
    packed = [e for e in packed.entries if e.type == satorusave.SRAMSAVE]

    def full(name, config, free, entries=packed):
        sv = satorusave.SatoruSave(bytes(0x8000))
        sv.entries = list(entries)
        if config:
            raw = bytearray(48)
            struct.pack_into("<HH", raw, 0, 48, satorusave.CONFIGSAVE)
            raw[5], raw[6], raw[16:19] = satorusave.DEFAULT_PALETTEBANK, satorusave.DEFAULT_MISC, b"CFG"
            sv.entries.insert(0, satorusave.Entry(bytes(raw)))
        n = (sv.save_start - 12 - sum(e.size for e in sv.entries) - free) & ~3
        raw = bytearray(n)
        struct.pack_into("<HHIII", raw, 0, n, satorusave.STATESAVE, 0, 0, 0x11111111)
        raw[16:22] = b"FILLER"
        sv.entries.append(satorusave.Entry(bytes(raw)))
        sav = os.path.join(out, name + ".sav")
        open(sav, "wb").write(sv.write())
        return sav

    def boot(n, sav):
        s = Session(images[n], elf, sav, 32); v = s.report(); s.close()
        return v

    def asked(h):
        return any("free up" in t.replace("&", " ") for _, t, _ in namestest.rows(h, -11, 31))
    res = {}
    for free in (0, 100):
        sav = full("small%d" % free, True, free)
        s = Session(images["A"], elf, sav, 32); got = [s.report(), s.press_a()]; s.close()
        got += [boot("B", sav), boot("A", sav), boot("B", sav)]
        res["48 bytes, %d free" % free] = dict(got=got, ok=got == [2, 3, 2, 3, 2])
        for way in ("room made", "left", "list"):
            sav = full("none%d" % free, False, free)
            h = Harness(images["list" if way == "list" else "A"], save=sav, sram_kb=32)
            h.frames(400)

            def tap(k, wait=60):
                h.cmd("keys %x" % k); h.frames(6); h.cmd("keys 0"); h.frames(wait)
            early = asked(h)
            if way == "list":                              # B's preview runs; A is the second
                tap(0x080, 200); tap(KEY_A, 300)
            ask = asked(h)
            if way != "left":
                tap(0x080); tap(0x080); tap(KEY_SELECT)    # FILLER goes
            tap(KEY_B, 400)
            tap(KEY_A, 120)                                # one more
            last = h.read(0xE006000, 1)[0] & 15            # (the live cart RAM)
            h.close()
            if way == "left":                              # asked again at each start: what is packed is there
                sv = satorusave.SatoruSave(open(sav, "rb").read())
                got = [e.cart_ram()[0] & 15 for e in sv.entries if e.type == satorusave.SRAMSAVE]
                res["none, %d free, left" % free] = dict(asked=ask, got=got, ok=ask and got == [2, 2])
            else:
                got = [boot("B", sav), boot("A", sav), boot("B", sav)]
                res["none, %d free, %s" % (free, way)] = dict(asked=[early, ask], last=last, got=got, ok=(
                    ask and early == (way != "list") and last > 2 and got == [2, last, 2]))
    size = None
    for name, free in (("reserve", 8000), ("reserve, no room", 0), ("reserve, room", 0)):
        if size:                                           # the state's, and the config's 160 or less
            free = size + (100 if name == "reserve, no room" else 172)
        sav = full("reserve", False, free, [])
        s = Session(images["none"], elf, sav, 32); s.h.frames(120); s.hotkey(KEY_SELECT); s.h.frames(120); s.close()
        states = [e.size for e in satorusave.SatoruSave(open(sav, "rb").read()).entries if e.title == "GAME A"]
        size = size or states[0]
        res[name] = dict(states=states, ok=bool(states) == (name != "reserve, no room"))
    res["ok"] = all(r["ok"] for r in res.values())
    return res


def run_repair(emu, elf, logo, out):
    """satorusave.py repair, on saves as v1.20's Save menu left them with 2 or 3 ROMs in the list: that many bytes
    in place of the first state. Then "later": a state saved after that, which the GBA wrote 2 bytes too low. What is
    left is byte for byte as before, the original file is not touched, a healthy save gives no new one, and the game
    has its cart RAM and state. A NEW.sav that is there stays, but for --force; a missing file is said in one line."""
    import subprocess
    os.makedirs(out, exist_ok=True)
    rom, gba, sav, new = (os.path.join(out, "r." + e) for e in ("gb", "gba", "sav", "new.sav"))
    build_rom(rom, logo, "mbc2")
    open(gba, "wb").write(open(emu, "rb").read() + open(rom, "rb").read())
    if os.path.exists(sav):
        os.remove(sav)
    s = Session(gba, elf, sav, 64); s.report(); s.report(); s.press_a(); s.hotkey(KEY_SELECT)      # saved at 2
    s.menu(); s.close()
    good = satorusave.SatoruSave(open(sav, "rb").read())
    good.settle()
    entries = [bytes(e.raw) for e in good.entries]
    at = next(i for i, e in enumerate(good.entries) if e.type == satorusave.STATESAVE)
    state = entries.pop(at)
    tool = os.path.join(os.path.dirname(os.path.abspath(satorusave.__file__)), "satorusave.py")
    res = {}
    for case, rest, later in (("healthy", 0, False), ("2 ROMs", 2, False), ("3 ROMs", 3, False), ("2 ROMs, later", 2, True)):
        body = bytearray(b"".join(entries[:1]) + struct.pack("<I", rest)[:rest] + b"".join(entries[1:]) + state)
        want = entries + [state]
        end = (4 + len(body)) & ~3                                     # words go to the address rounded down
        body = body[:end - 4]
        if later:
            body += state
            want = want + [state]
        data = bytearray(good.write())
        data[4:good.save_start] = (bytes(body) + struct.pack("<II", 0, 0xFFFFFFFF)).ljust(good.save_start - 4, b"\0")
        open(sav, "wb").write(data)
        if os.path.exists(new):
            os.remove(new)
        subprocess.run([sys.executable, tool, "repair", sav, new], check=True, stdout=subprocess.DEVNULL)
        same = open(sav, "rb").read() == data
        if not rest:
            res[case] = dict(same=same, written=os.path.exists(new), ok=same and not os.path.exists(new))
            continue
        got = [bytes(e.raw) for e in satorusave.SatoruSave(open(new, "rb").read()).entries]
        s = Session(gba, elf, new, 64)
        count = [s.report(), s.press_a(), s.press_a()]                 # 2, 3, 4
        s.hotkey(KEY_START); s.last = None
        count.append(s.press_a()); s.close()                           # the state's 2, and 1
        if case == "3 ROMs":
            run = lambda *args: subprocess.run([sys.executable, tool, "repair", *args], capture_output=True, text=True)
            open(new, "wb").write(b"mine")
            first, there = run(sav, new).returncode, open(new, "rb").read() == b"mine"
            forced, gone = run(sav, new, "--force").returncode, run(sav + ".no")
            res["files"] = dict(ok=first != 0 and there and forced == 0 and os.path.getsize(new) == len(data)
                                and gone.returncode != 0 and gone.stderr.count("\n") == 1)
        res[case] = dict(same=same, entries=got == want, count=count, ok=same and got == want and count == [2, 3, 4, 3])
    res["ok"] = all(r["ok"] for r in res.values())
    return res


def run_exactly_full(emu, elf, logo, out):
    """A quick save that leaves not one byte free, 32 and 64KB: the game's live cart RAM, which lies behind the
    saves, stays as it is (up to v1.20 its first byte, here the counter, became 0)."""
    os.makedirs(out, exist_ok=True)
    rom, gba, sav = (os.path.join(out, "f." + e) for e in ("gb", "gba", "sav"))
    build_rom(rom, logo, "mbc2")
    open(gba, "wb").write(open(emu, "rb").read() + open(rom, "rb").read())
    res = {}
    for kb in (32, 64):
        if os.path.exists(sav):
            os.remove(sav)
        s = Session(gba, elf, sav, kb); s.report(); s.report(); s.press_a(); s.hotkey(KEY_SELECT); s.menu(); s.close()
        first = satorusave.SatoruSave(open(sav, "rb").read())
        first.settle()
        room, size = 1000, 0                                    # the first pass gives the new state's size
        for full in (False, True):
            sv = satorusave.SatoruSave(first.write())
            others = sum(e.size for e in sv.entries if e.type != satorusave.STATESAVE)
            raw = bytearray(sv.save_start - 12 - others - (size if full else room))
            struct.pack_into("<HHIII", raw, 0, len(raw), satorusave.STATESAVE, 0, 0, 0x11111111)
            raw[16:22] = b"FILLER"
            sv.entries.append(satorusave.Entry(bytes(raw)))
            open(sav, "wb").write(sv.write())
            s = Session(gba, elf, sav, kb)
            count = [s.report(), s.press_a()]                   # 2, 3: only live
            s.hotkey(KEY_SELECT); s.close()
            data = open(sav, "rb").read()
            after = satorusave.SatoruSave(data)
            size = next(e.size for e in after.entries if e.title == "SAVETEST" and e.type == satorusave.STATESAVE)
        free = after.save_start - 12 - sum(e.size for e in after.entries)
        res["%dKB" % kb] = dict(count=count, free=free, live=data[after.save_start] & 15,
                                ok=count == [2, 3] and free == 0 and data[after.save_start] & 15 == 3)
    res["ok"] = all(r["ok"] for r in res.values())
    return res


def run_damaged_list(emu, elf, logo, out):
    """The list of saves as v1.20's Save menu left it: as many bytes as ROMs in the list (1 to 12 here) in place of a
    state, the entries behind them whole, and the end of the last one, or a state stored later, written up to 3 bytes
    too low. Satoru puts it together when it is switched on: every entry is byte for byte as before, and the game has
    its cart RAM and state. "not whole": with garbage in it the list ends there, the game still starts and keeps the
    cart RAM in front of it (up to v1.20 no game started with some of these). "garbage": it goes if whole entries come
    behind it. "switched off": while the list was written back: at the next start it is put together all the same.
    "live 32KB": the cart RAM of a 32KB game that is live behind the list stays as it is."""
    os.makedirs(out, exist_ok=True)
    games, rnd, good = [], random.Random(7), []
    base, sav = os.path.join(out, "base.sav"), os.path.join(out, "d.sav")
    if os.path.exists(base):
        os.remove(base)
    for n, title in enumerate((b"GAME A", b"GAME B")):
        rom, gba = os.path.join(out, "d.gb"), os.path.join(out, "d%d.gba" % n)
        build_rom(rom, logo, "mbc2", title)
        open(gba, "wb").write(open(emu, "rb").read() + open(rom, "rb").read())
        games.append(gba)
        s = Session(gba, elf, base, 64); s.report(); s.report(); s.press_a()
        s.hotkey(KEY_SELECT)                                            # saved at 2, B at 3
        if n:
            s.press_a()
        s.menu(); s.close()                                             # packed: 2, B 3
    sv = satorusave.SatoruSave(open(base, "rb").read())
    sv.settle()
    config = [bytes(e.raw) for e in sv.entries if e.type == satorusave.CONFIGSAVE]
    ram = [bytes(e.raw) for e in sv.entries if e.type == satorusave.SRAMSAVE]
    state = [bytes(e.raw) for e in sv.entries if e.type == satorusave.STATESAVE]
    res = {}
    for kb, rest, later in [(64 if n & 1 else 32, n, False) for n in range(1, 13)] + [
            (64, 2, True), (32, 1, True), (64, 0, False), (64, -1, False), (32, 49, False), (64, 50, False)]:
        left = struct.pack("<I", max(rest, 0))[:rest] + bytes(rnd.randrange(256) for _ in range(rest - 4))
        if rest <= 0:
            left = b"\x35\x4f\x07\x09" * 20                          # no size, no type
        body = bytearray(ram[0] + config[0] + left + (b"" if rest < 0 else ram[1] + state[1] + state[0]))
        body = body[:((4 + len(body)) & ~3) - 4]                        # words go to the address rounded down
        want = [ram[0], ram[1], state[1], state[0]]
        if later:
            body += state[1]
            want.append(state[1])
        end = 0x6000 if kb == 32 else 0xE000
        data = bytearray(kb * 1024)
        data[0:4] = struct.pack("<I", satorusave.STATEID)
        data[4:4 + len(body) + 8] = body + struct.pack("<II", 0, 0xFFFFFFFF)
        got = []
        for gba in games:
            open(sav, "wb").write(data)
            try:
                s = Session(gba, elf, sav, kb)
                got.append([s.report(), s.press_a()])                   # 2, 3; B 3, 4
                s.hotkey(KEY_START); s.last = None
                got[-1].append(s.press_a()); s.close()                  # the state's 2, and 1; B 2 and 1
            except RuntimeError:
                got.append(None)
        try:
            after = [e for e in satorusave.SatoruSave(open(sav, "rb").read()).entries if e.type != satorusave.CONFIGSAVE]
            if len(after) > 1 and after[1].cart_ram()[0] & 15 == 2:     # B's cart RAM is its state's: packed with the quick load
                after[1].raw[:] = ram[1]
            after = [bytes(e.raw) for e in after]
        except (SystemExit, ValueError, IndexError):                    # still damaged
            after = None
        if rest < 0:
            res["not whole"] = dict(got=got, ok=got[0] == [2, 3, 4] and got[1] is not None)
        else:
            res["%s%s" % (rest or "garbage", ", later" if later else "")] = dict(got=got, entries=after == want, ok=(
                got[0] == [2, 3, 3] and got[1] is not None and got[1][:2] == [3, 4] and after == want))
        if rest in (3, 4):
            cuts, bad = [], []
            for steps in (0, 60, 400, 2000, 12000, 30000, 60000):       # instructions after the start of the writing
                open(sav, "wb").write(data)
                h = Harness(games[0], save=sav, sram_kb=kb)
                if not h.until(symbols(elf).get("chain_write", 1) & ~1, 600):
                    h.close(); bad.append("not written"); break
                h.step(steps + 200); note = bytes(h.read(0xE000000 + min(end, 0x8000) - 16, 16)); h.close()
                cuts.append(note[8] | note[9] << 8 if note[:3] == b"CUT" else None)
                s = Session(games[0], elf, sav, kb); there = s.report(); s.menu(); s.close()
                try:
                    now = [bytes(e.raw) for e in satorusave.SatoruSave(open(sav, "rb").read()).entries
                           if e.type != satorusave.CONFIGSAVE]
                except SystemExit:
                    now = None
                if there != 2 or now != want:
                    bad.append(cuts[-1])
            res["%d, switched off" % rest] = dict(at=cuts, bad=bad, ok=not bad)
    rom, gba, sav = (os.path.join(out, "l." + e) for e in ("gb", "gba", "sav"))
    build_rom(rom, logo, "mbc5_32k")
    open(gba, "wb").write(open(emu, "rb").read() + open(rom, "rb").read())
    if os.path.exists(sav):
        os.remove(sav)
    s = Session(gba, elf, sav, 64); s.report(); s.report(); s.press_a(); s.hotkey(KEY_SELECT); s.close()
    data = bytearray(open(sav, "rb").read())
    sv = satorusave.SatoruSave(bytes(data)); kinds = [e.type for e in sv.entries]
    if not sv.config().live_sram or satorusave.STATESAVE not in kinds:
        res["live 32KB"] = dict(ok=False)
    else:
        raws = [bytes(e.raw) for e in sv.entries]
        body = raws[0] + b"\3\0\0" + b"".join(raws[1:]); body = body[:((4 + len(body)) & ~3) - 4]
        data[4:4 + len(body) + 8] = body + struct.pack("<II", 0, 0xFFFFFFFF)
        data[0xA100:] = bytes(rnd.randrange(1, 256) for _ in range(0x10000 - 0xA100))
        open(sav, "wb").write(data)
        h = Harness(gba, save=sav, sram_kb=64)
        went = h.until(symbols(elf).get("chain_write", 1) & ~1, 600)
        h.step(400); h.close()
        live = [open(sav, "rb").read()[0x8000:] == data[0x8000:]]      # switched off in the middle
        h = Harness(gba, save=sav, sram_kb=64)
        h.until(symbols(elf).get("chain_check", 1) & ~1, 600); h.until(h.regs()[14] & ~1, 600)      # put together
        live.append(bytes(b"".join(bytes(h.read(0xE000000 + i, 512)) for i in range(0x8000, 0x10000, 512))) == data[0x8000:])
        h.close()
        res["live 32KB"] = dict(written=went, same=live, ok=went and all(live))
    res["ok"] = all(r["ok"] for r in res.values())
    return res


def run_busy_writer(emu, elf, logo, out):
    """32KB games on 32KB of GBA SRAM, played without opening Satoru's menu, then switched off. They write to their
    cart RAM every few frames, so that the auto save's count never ends (up to v1.20 they were not packed). "saves":
    always the same values, and A saves something new, as in Telefang on its map: 9 seconds later it is in GBA SRAM.
    "counts": another value each time: what is found at the next start is at most 30 seconds old, and it was not
    packed all the time. "beside": as counts, but A saves in another KB: 9 seconds later it is in GBA SRAM. "always on":
    the game never disables cart RAM (Survival Kids), it writes only when it saves; "always on, counts": as counts, at
    most 60 seconds; "always on, beside". "again": the same values every second (Zelda DX): they are not packed again,
    nor after Satoru's menu was open."""
    os.makedirs(out, exist_ok=True)
    rom, gba, sav = (os.path.join(out, "w." + e) for e in ("gb", "gba", "sav"))
    build_rom(rom, logo, "mbc5_32k_close")
    res = {}
    for case, off, always, counts, at in (("saves", 1, 1, 0, 0xA0), ("counts", 1, 1, 1, 0xA0), ("beside", 1, 1, 1, 0xA8),
                                          ("always on", 0, 0, 0, 0xA0), ("always on, counts", 0, 1, 1, 0xA0),
                                          ("always on, beside", 0, 1, 1, 0xA8), ("again", 1, 1, 0, 0xA0)):
        again, beside = case == "again", at != 0xA0
        code = bytearray((0xF3, 0x31, 0xFE, 0xFF, 0x3E, 0x0A, 0xEA, 0x00, 0x00,    # di / ld sp,$FFFE / enable
                          0xFA, 0x00, at, 0xE0, 0x80,                              # ld a,($A000) / ldh ($80),a
                          0x3E, 0x10, 0xE0, 0x00, 0x0E, 0x00))                     # buttons / ld c,0: A was up
        loop = len(code)
        code += bytes((0x3E, 0x0A, 0xEA, 0x00, 0x00, 0x21, 0x00, at,               # enable / ld hl,$A000
                       0xF0, 0x00, 0x2F, 0xE6, 0x01, 0x47, 0xA9, 0xA0, 0x48,       # A pressed now?
                       0x28, 0x01, 0x34))                                          # jr z,+1 / inc (hl): the save
        code += bytes((0x21, 0x01, 0xA0, 0x34 if counts else 0x00, 0x7E, 0x77)) if always else b""   # $A001: inc (hl), or the same
        code += bytes((0xAF, 0xEA, 0x00, 0x00)) if off else b""                    # xor a / disable
        code += bytes((0x06, 0x3C if again else 0x0A, 0xF0, 0x44, 0xFE, 0x90, 0x20, 0xFA,   # 10 frames, or 60
                       0xF0, 0x44, 0xFE, 0x90, 0x28, 0xFA, 0x05, 0x20, 0xF1))
        code += bytes((0x18, (loop - len(code) - 2) & 0xFF))
        data = bytearray(open(rom, "rb").read())
        data[0x150:0x150 + len(code)] = code
        open(gba, "wb").write(open(emu, "rb").read() + data)
        if os.path.exists(sav):
            os.remove(sav)
        s = Session(gba, elf, sav, 32)
        frames = lambda: struct.unpack("<I", bytes(s.h.read(s.elf_symbols["frametotal"], 4)))[0]
        gbasram = lambda: b"".join(bytes(s.h.read(0xE000000 + i, 512)) for i in range(0, 0x6000, 512))
        packed, last = [], None
        s.h.frames(1500)
        s.h.cmd("keys %x" % KEY_A); s.h.frames(30); s.h.cmd("keys 0")
        until = frames() + (4600 if counts and not beside else 540)
        while frames() < until:
            s.h.frames(20)
            now = gbasram()
            if last is not None and now != last:
                packed.append(frames())
            last = now
        live = bytes(s.h.read(s.elf_symbols["XGB_SRAM"] + (at - 0xA0) * 256, 1))
        times = []
        for menu in (False, True) if again else ():
            if menu:
                s.h.frames(60); s.h.cmd("keys %x" % KEY_L); s.h.frames(4)
                s.press(KEY_MENU, hold=6, after=90); s.press(KEY_B, hold=6, after=0)
            times.append(0)
            while times[-1] < 9 and s.h.until(s.elf_symbols["backup_gb_sram"] & ~1, 300):
                times[-1] += 1
                s.h.step(1)
        frames_left = frames() - (packed[-1] if packed else 0)
        s.close()
        s = Session(gba, elf, sav, 32); s.h.frames(60)
        start = s.h.read(s.elf_symbols["XGB_HRAM"], 1)[0]; s.close()
        ok = start == live[0] and len(packed) <= 3 and not any(times)
        if counts and not beside:                                              # (every 11 frames: 164 in 30 seconds, 327 in 60)
            ok = ok and packed and frames_left <= (2000 if off else 3900)
        res[case] = dict(saved=live[0], next_start=start, packed_at=packed, again=times, ok=bool(ok))
    res["ok"] = all(r["ok"] for r in res.values())
    return res


def half_save_code(off, counts=1, wait=0x28):
    """A game that counts in $A001 in every frame, and when A is pressed saves a new value in six KBs, wait frames apart."""
    code = bytearray((0xF3, 0x31, 0xFE, 0xFF, 0x3E, 0x10, 0xE0, 0x00, 0xAF,       # di / sp / buttons
                      0xE0, 0x90, 0xE0, 0x91, 0xE0, 0x92, 0xE0, 0x93))            # A was down, step, wait, value
    loop = len(code)
    code += bytes((0x3E, 0x0A, 0xEA, 0x00, 0x00, 0x21, 0x01, 0xA0, 0x34 if counts else 0x00,          # enable / inc ($A001)
                   0xF0, 0x00, 0x2F, 0xE6, 0x01, 0x47, 0xF0, 0x90, 0x4F, 0x78, 0xE0, 0x90,
                   0xA9, 0xA0, 0x28, 0x0C,                                        # A just pressed:
                   0xF0, 0x93, 0x3C, 0xE0, 0x93, 0x3E, 0x0A, 0xE0, 0x91, 0xAF, 0xE0, 0x92))  # value + 1, step 10
    code += bytes((0xF0, 0x91, 0xB7, 0x28, 0x24,                                  # step 0: nothing to save
                   0xF0, 0x92, 0xB7, 0x28, 0x05, 0x3D, 0xE0, 0x92, 0x18, 0x1A,    # wait
                   0x3E, wait, 0xE0, 0x92, 0xF0, 0x91, 0x87, 0x87, 0xC6, 0x80,    # the KB at ($80 + 4 * step) * 256
                   0x67, 0x2E, 0x00, 0xF0, 0x93, 0x77,                            # = the value
                   0xF0, 0x91, 0x3C, 0xFE, 0x10, 0x20, 0x01, 0xAF, 0xE0, 0x91))   # the next, up to $BC00
    code += bytes((0xAF, 0xEA, 0x00, 0x00)) if off else b""                       # disable
    code += bytes((0xF0, 0x44, 0xFE, 0x90, 0x20, 0xFA, 0xF0, 0x44, 0xFE, 0x90, 0x28, 0xFA))      # a frame
    code += bytes((0xC3,)) + struct.pack("<H", 0x150 + loop)
    return code


def run_half_save(emu, elf, logo, out):
    """A 32KB game on 32KB of GBA SRAM that counts in every frame, so that it is packed every 30 seconds ("always on",
    without disabling cart RAM: every 60). Just then A saves, six KBs one after the other in 4 seconds. The packed save
    has to be the old one or the new one, not half of each (Survival Kids: "Saved data lost")."""
    os.makedirs(out, exist_ok=True)
    rom, gba, sav = (os.path.join(out, "h." + e) for e in ("gb", "gba", "sav"))
    res = {}
    for case, off, rounds in (("disables", 1, 14), ("always on", 0, 28)):
        build_rom(rom, logo, "mbc5_32k_close")
        code = half_save_code(off)
        data = bytearray(open(rom, "rb").read())
        data[0x150:0x150 + len(code)] = code
        open(gba, "wb").write(open(emu, "rb").read() + data)
        if os.path.exists(sav):
            os.remove(sav)
        s = Session(gba, elf, sav, 32)
        frames = lambda: struct.unpack("<I", bytes(s.h.read(s.elf_symbols["frametotal"], 4)))[0]
        half, seen, last, press, end = [], [], None, None, 20000
        ahead = [220, 130, 60]                                                        # frames before the packing
        while frames() < end:
            s.h.frames(8)
            if press and frames() >= press:
                s.h.cmd("keys %x" % KEY_A); s.h.frames(8); s.h.cmd("keys 0")
                press = None
                ahead.pop(0)
                if not ahead:
                    end = frames() + 1100
            now = b"".join(bytes(s.h.read(0xE000000 + i, 512)) for i in range(0, 0x800, 512))
            if last is not None and now != last:
                entry = [e for e in satorusave.SatoruSave(now.ljust(0x8000, b"\0")).entries
                         if e.type == satorusave.SRAMSAVE]
                values = [entry[-1].cart_ram()[0x800 + 0x400 * i] for i in range(6)] if entry else [0]
                seen.append(values[-1])
                if len(set(values)) > 1:
                    half.append(values)
                if frames() > 900 and ahead and not press:
                    press = frames() + rounds * 128 - ahead[0]
            last = now
        s.close()
        res[case] = dict(packed=seen, half=half, ok=not half and seen[-1:] == [3])
    res["ok"] = all(r["ok"] for r in res.values())
    return res


def last_entry(sram):
    entry = [e for e in satorusave.SatoruSave(bytes(sram).ljust(0x8000, b"\0")).entries if e.type == satorusave.SRAMSAVE]
    return entry[-1].cart_ram() if entry else None


def run_menu_in_save(emu, elf, logo, out):
    """32KB game on 32KB of GBA SRAM: Satoru's menu is opened while it saves, and the GBA is switched off in it: the old
    save or the new one is there, not half of each (up to v1.20 Pokemon Red had only NEW GAME then). "closed": the game
    goes on after the menu, and its save is there in the end. The same for games that write to GBA SRAM directly."""
    os.makedirs(out, exist_ok=True)
    rom, gba, sav = (os.path.join(out, "m." + e) for e in ("gb", "gba", "sav"))
    res = {}
    for case, off, counts in (("disables", 1, 0), ("counts", 1, 1), ("always on", 0, 0), ("always on, counts", 0, 1)):
        build_rom(rom, logo, "mbc5_32k_close")
        half, ends = [], []
        for wait, later in ((3, 6), (3, 14), (12, 20), (12, 70), (20, 50)):
            code = half_save_code(off, counts, wait)
            data = bytearray(open(rom, "rb").read())
            data[0x150:0x150 + len(code)] = code
            open(gba, "wb").write(open(emu, "rb").read() + data)
            for close in (False, True):
                if os.path.exists(sav):
                    os.remove(sav)
                s = Session(gba, elf, sav, 32)
                s.h.frames(300); s.press(KEY_A, after=1500)                        # the old save: 1
                s.press(KEY_A, hold=4, after=later)
                s.h.cmd("keys %x" % KEY_L); s.h.frames(2); s.h.cmd("keys %x" % (KEY_L | KEY_R)); s.h.frames(4)
                s.h.cmd("keys 0"); s.h.frames(150)
                if close:
                    s.press(KEY_B, after=900)
                s.close()
                ram = last_entry(open(sav, "rb").read())
                values = [ram[0x800 + 0x400 * i] for i in range(6)]
                (ends if close else half).append(values)
        res[case] = dict(in_menu=[v[0] if len(set(v)) == 1 else v for v in half], closed=[v[0] for v in ends],
                         ok=all(len(set(v)) == 1 and v[0] for v in half) and all(len(set(v)) == 1 and v[0] > 1 for v in ends))
    # The game's RAM is in GBA SRAM itself: a 32KB game on 64KB, an 8KB game. What it finds after the power cut counts
    for kb, size in ((64, 3), (64, 2), (32, 2)):
        for case, off, counts in (("disables", 1, 0), ("always on, counts", 0, 1)):
            half, ends = [], []
            for wait, later, close in ((3, 6, False), (12, 20, False), (12, 60, False), (12, 20, True)):
                build_rom(rom, logo, "mbc5_32k_close")
                code = half_save_code(off, counts, wait)
                data = bytearray(open(rom, "rb").read())
                data[0x150:0x150 + len(code)] = code
                data[0x149] = size
                data[0x14D] = -(sum(data[0x134:0x14D]) + 25) & 0xFF
                open(gba, "wb").write(open(emu, "rb").read() + data)
                if os.path.exists(sav):
                    os.remove(sav)
                s = Session(gba, elf, sav, kb)
                s.h.frames(300); s.press(KEY_A, after=1500)
                s.press(KEY_A, hold=4, after=later)
                s.h.cmd("keys %x" % KEY_L); s.h.frames(2); s.h.cmd("keys %x" % (KEY_L | KEY_R)); s.h.frames(4)
                s.h.cmd("keys 0"); s.h.frames(150)
                if close:
                    s.press(KEY_B, after=300)
                s.close()
                s = Session(gba, elf, sav, kb); s.h.frames(120)
                values = [s.h.read(s.elf_symbols["XGB_SRAM"] + 0x800 + 0x400 * i, 1)[0] for i in range(6)]
                s.close()
                (ends if close else half).append(values)
            res["%dKB game on %dKB, %s" % (32 if size == 3 else 8, kb, case)] = dict(
                in_menu=[v[0] if len(set(v)) == 1 else v for v in half], closed=[v[0] for v in ends],
                ok=all(len(set(v)) == 1 and v[0] for v in half) and all(len(set(v)) == 1 and v[0] > 1 for v in ends))
    res["ok"] = all(r["ok"] for r in res.values())
    return res


def run_saved_in_time(emu, elf, logo, out):
    """As Pokemon Gold saves on 32KB of GBA SRAM: 12 writes to cart RAM 22 frames apart, disabled in between, then the
    save, and 35 frames later the game says that it is saved. By then it has to be in GBA SRAM, each time, saved again
    and again without a pause."""
    os.makedirs(out, exist_ok=True)
    rom, gba, sav = (os.path.join(out, "t." + e) for e in ("gb", "gba", "sav"))
    build_rom(rom, logo, "mbc5_32k_close")
    code = bytearray((0xF3, 0x31, 0xFE, 0xFF, 0x3E, 0x10, 0xE0, 0x00, 0xAF, 0xE0, 0x81))    # di / sp / buttons / said = 0
    loop = len(code)
    code += bytes((0xF0, 0x00, 0xE6, 0x01, 0x20, 0xFA, 0x0E, 0x0C))                         # A? / c = 12
    burst = len(code)
    code += bytes((0x3E, 0x0A, 0xEA, 0x00, 0x00, 0x21, 0x10, 0xA0, 0x34, 0xAF, 0xEA, 0x00, 0x00,   # inc ($A010)
                   0x06, 0x16, 0xCD, 0x00, 0x00, 0x0D, 0x20, 0x00))                         # 22 frames
    code[-1] = (burst - len(code)) & 0xFF
    code += bytes((0x3E, 0x0A, 0xEA, 0x00, 0x00, 0x21, 0x00, 0xA8, 0x34, 0xAF, 0xEA, 0x00, 0x00,   # inc ($A800)
                   0x06, 0x23, 0xCD, 0x00, 0x00, 0xF0, 0x81, 0x3C, 0xE0, 0x81))             # 35 frames / said + 1
    code += bytes((0x18, (loop - len(code) - 2) & 0xFF))
    wait = struct.pack("<H", 0x150 + len(code))
    code = code.replace(b"\xCD\x00\x00", b"\xCD" + wait)
    code += bytes((0xF0, 0x44, 0xFE, 0x90, 0x20, 0xFA, 0xF0, 0x44, 0xFE, 0x90, 0x28, 0xFA, 0x05, 0x20, 0xF1, 0xC9))
    data = bytearray(open(rom, "rb").read())
    data[0x150:0x150 + len(code)] = code
    open(gba, "wb").write(open(emu, "rb").read() + data)
    if os.path.exists(sav):
        os.remove(sav)
    s = Session(gba, elf, sav, 32); s.h.frames(120)
    s.h.cmd("keys %x" % KEY_A)                                                              # held: again and again
    late, said = [], 0
    for _ in range(4000):
        s.h.frames(1)
        now = s.h.read(s.elf_symbols["XGB_HRAM"] + 1, 1)[0]
        if now != said:
            said = now
            ram = last_entry(b"".join(bytes(s.h.read(0xE000000 + i, 512)) for i in range(0, 0x800, 512)))
            want = s.h.read(s.elf_symbols["XGB_SRAM"] + 0x800, 1)[0]
            if not ram or ram[0x800] != want:
                late.append(said)
            if said == 8:
                break
    s.close()
    return dict(saved=said, late=late, ok=said == 8 and not late)


def run_auto_save_off(emu, elf, logo, out):
    """32KB games on 32KB of GBA SRAM with the auto save switched off in the menu (Options, sixth line), then the
    GBA switched off. "game": what it saves is not packed while it runs, the menu packs it, and the setting is there at
    the next start; switched on again, it is packed within 9 seconds. "asleep": before the GBA goes to sleep by
    itself. "asleep, full": there is no room for it, and that is asked when the GBA is awake again, the next time too if
    the game has saved again. "busy": the menu packs a game too that writes to its cart RAM all the time (it knows what is only work
    data). "in a save": the menu opened while the game saves, which it finishes after the menu: that is packed. "Pokemon": its
    saves are packed all the same, at once, and if there is no room that is asked. (Not those of its puzzle games.)"""
    os.makedirs(out, exist_ok=True)
    rom, gba, sav = (os.path.join(out, "o." + e) for e in ("gb", "gba", "sav"))
    DOWN, RIGHT = 0x80, 0x10

    def start(code=None, title=b"SAVETEST"):
        build_rom(rom, logo, "mbc5_32k_close", title)
        data = bytearray(open(rom, "rb").read())
        if code:
            data[0x150:0x150 + len(code)] = code
        open(gba, "wb").write(open(emu, "rb").read() + data)
        if os.path.exists(sav):
            os.remove(sav)
        return Session(gba, elf, sav, 32)

    def switch(s):                                     # as the player does it
        s.h.frames(60); s.h.cmd("keys %x" % KEY_L); s.h.frames(4)
        s.press(KEY_MENU, after=90)
        s.press(DOWN); s.press(RIGHT); s.press(KEY_A, after=40)
        for _ in range(5):
            s.press(DOWN, after=12)
        s.press(KEY_A); s.press(KEY_B, after=40); s.press(KEY_B, after=90)
        return s.h.read(s.elf_symbols["autostate"], 1)[0]

    def packed(s=None):
        ram = b"".join(bytes(s.h.read(0xE000000 + i, 512)) for i in range(0, 0x6000, 512)) if s else open(sav, "rb").read()
        return last_entry(ram)

    res = {}
    s = start()
    seen = [s.report(), s.report(), switch(s), s.press_a()]    # empty, 1, off, 2: not packed
    s.h.frames(1500); s.close()
    s = Session(gba, elf, sav, 32)
    seen += [s.report(), s.h.read(s.elf_symbols["autostate"], 1)[0], s.press_a()]    # 1 again, still off, 2
    s.menu(); s.close()
    s = Session(gba, elf, sav, 32)
    seen += [s.report(), switch(s), s.press_a()]       # 2, on, 3
    s.h.frames(540); s.close()
    s = Session(gba, elf, sav, 32)
    seen.append(s.report()); s.close()                 # 3
    res["game"] = dict(seen=seen, ok=seen[0] in (0, 15) and seen[1:] == [1, 2, 2, 1, 2, 2, 2, 0, 3, 3])

    s = start()
    s.report(); s.report(); switch(s)
    value = s.press_a()
    before = packed(s)[0x6000]
    s.h.write(s.elf_symbols["fiveminutes"], struct.pack("<I", 2)); s.h.frames(60); s.close()
    res["asleep"] = dict(value=value, before=before, packed=packed()[0x6000])
    res["asleep"]["ok"] = value == 2 and before == 1 and packed()[0x6000] == 2

    s = start()
    s.report(); s.report(); switch(s); s.h.frames(60); s.close()
    sv = satorusave.SatoruSave(open(sav, "rb").read()); sv.settle()
    fill_up(sv, 60)
    open(sav, "wb").write(sv.write().ljust(0x8000, b"\0"))
    s = Session(gba, elf, sav, 32); s.report()
    data = random.Random(5).randbytes(4096)
    for i in range(0, 4096, 256):
        s.h.write(s.elf_symbols["XGB_SRAM"] + 0x100 + i, data[i:i + 256])
    s.press_a(); s.h.frames(300)
    shown = [on_screen(s)]
    s.h.write(s.elf_symbols["fiveminutes"], struct.pack("<I", 2)); s.h.frames(60)
    shown.append(on_screen(s))
    s.press(KEY_START | KEY_SELECT, after=300)         # awake
    shown.append(on_screen(s))
    for again in (False, True):                        # "Go on without saving", asleep again: with nothing new, and after a save
        if on_screen(s):
            s.press(KEY_B, after=120); s.press(DOWN, after=20); s.press(KEY_A, after=60)
        if again:
            s.press_a(); s.h.frames(300)
        s.h.write(s.elf_symbols["fiveminutes"], struct.pack("<I", 2)); s.h.frames(60)
        s.press(KEY_START | KEY_SELECT, after=300)
        shown.append(on_screen(s))
    s.close()
    res["asleep, full"] = dict(shown=shown, ok=shown == [None, None, "ask", None, "ask"])

    seen = {}
    for title in (b"POKEMON RED", b"PM_CRYSTAL", b"PKPCRYSTAL", b"POKECARD", b"POKEPON", b"POKEMONPC", b"POKEBOM"):
        s = start(title=title)
        seen[title.decode()] = [s.report(), s.report(), switch(s), s.press_a()]
        s.h.frames(60); s.close()
        s = Session(gba, elf, sav, 32)
        seen[title.decode()].append(s.report()); s.close()
    s = start(title=b"POKEMON RED")
    s.report(); s.report(); switch(s); s.h.frames(60); s.close()
    sv = satorusave.SatoruSave(open(sav, "rb").read()); sv.settle()
    fill_up(sv, 60)
    open(sav, "wb").write(sv.write().ljust(0x8000, b"\0"))
    s = Session(gba, elf, sav, 32); s.report()
    for i in range(0, 4096, 256):
        s.h.write(s.elf_symbols["XGB_SRAM"] + 0x2100 + i, data[i:i + 256])
    s.press_a(); s.h.frames(240)
    seen["full"] = on_screen(s); s.close()
    want = {k: [1, 2, 2, 2 if k not in ("POKEPON", "POKEMONPC", "POKEBOM") else 1] for k in seen if k != "full"}
    res["Pokemon"] = dict(seen=seen, ok=seen["full"] == "ask" and all(seen[k][0] in (0, 15) and seen[k][1:] == want[k] for k in want))

    # The Pokemon puzzle games write on and on, but a game broken off (they tell the player to switch off then) is packed at once. Here
    # the test writes the cart RAM as they do: 12 frames, $AB36 of bank 1 = 2 first of all, its checksum at $A684 in the middle. 16 times,
    # each time a frame later, and in between the player goes on with it ($AB36 = 0), which is not to be packed. What is on the cart must
    # always be one of the games broken off, never half of one, and a second later the last one
    PARTS = ((0, 0x2B36, 0x600), (1, 0x3136, 0xD2E), (4, 0x2684, 2), (5, 0x2669, 1), (6, 0x0A00, 0x627), (6, 0x4000, 0x684), (11, 0x6000, 0x400))
    broken = {}
    for title, on in ((b"POKEPON", False), (b"POKEPON", True), (b"POKEMONPC", False), (b"POKEBOM", False)):
        s = start(title=title)
        s.report(); s.report()
        if not on:
            switch(s)
        ram, dirty, rnd = s.elf_symbols["XGB_SRAM"], s.elf_symbols["sram_dirty_flag"], random.Random(7)

        def put(at, data):
            for i in range(0, len(data), 128):
                s.h.write(ram + at + i, data[i:i + 128])
            s.h.write(dirty, b"\1")

        def parts(of):
            return [of[at:at + n] for _, at, n in PARTS]

        def played():                                  # one frame of the game: it stands still while Satoru packs, so until it runs again
            now = s.g.gb_frame()
            while s.g.gb_frame() == now:
                s.h.frames(1)
            s.h.until(s.g.opcode_handler(0xF0), 60)
        for _ in range(60):                            # (its own save at the start)
            played()
        states, half, late = [parts(s.h.read(ram, 0x8000))], 0, 0
        for again in range(16):
            states.append([rnd.randbytes(n) for _, _, n in PARTS])
            states[-1][0], states[-1][2], states[-1][3] = b"\2" + states[-1][0][1:], b"\x12\x64", b"\1"    # (the same sum each time)
            for frame in range(80):
                for (when, at, n), data in zip(PARTS, states[-1]):
                    if when == frame:
                        put(at, data)
                played()
                if frame % 2 and frame > 8:
                    have = packed(s)
                    half += have is not None and parts(have) not in states
            late += parts(packed(s) or bytes(0x8000)) != states[-1]
            for frame in range(33):                    # he goes on with it: a byte in some frames, and two of the block with the checksum
                if frame == 1:
                    put(0x2B36, b"\0"); put(0x2684, b"\x10")
                if frame in (5, 14):
                    put(0x252C, rnd.randbytes(1))
                played()
        broken["%s %s" % (title.decode(), "on" if on else "off")] = [half, late]; s.close()
    res["broken off"] = dict(half_and_late=broken, ok=broken == {"POKEPON off": [0, 0], "POKEPON on": [0, 0], "POKEMONPC off": [0, 0],
                                                                 "POKEBOM off": [0, 16]})

    # The same with no room for it: that is asked each time one is broken off, however soon after the last question
    s = start(title=b"POKEPON")
    s.report(); s.report(); switch(s); s.h.frames(60); s.close()
    sv = satorusave.SatoruSave(open(sav, "rb").read()); sv.settle()
    fill_up(sv, 60)
    open(sav, "wb").write(sv.write().ljust(0x8000, b"\0"))
    s = Session(gba, elf, sav, 32); s.report(); s.h.frames(120)
    ram, dirty, rnd, shown = s.elf_symbols["XGB_SRAM"], s.elf_symbols["sram_dirty_flag"], random.Random(8), []
    for again in range(3):
        for at, data in ((0x2B36, b"\2"), (0x2C00, rnd.randbytes(128)), (0x3000, rnd.randbytes(128))) + tuple(
                (0x3400 + i, rnd.randbytes(128)) for i in range(0, 0xA00, 128)):
            s.h.write(ram + at, data)
        s.h.write(dirty, b"\1"); s.h.frames(300)
        shown.append(on_screen(s))
        if shown[-1]:                                  # "Go on without saving"
            s.press(KEY_B, after=120); s.press(DOWN, after=20); s.press(KEY_A, after=60)
        shown.append(on_screen(s))
        s.h.write(ram + 0x2B36, b"\0"); s.h.write(dirty, b"\1"); s.h.frames(60)
    s.close()
    res["broken off, full"] = dict(shown=shown, ok=shown == ["ask", None] * 3)

    s = start(half_save_code(1, 1, 3))                 # $A001 counts in every frame
    s.h.frames(1200); switch(s); s.h.frames(900)       # (what is work data has to be known first)
    s.press(KEY_A, after=900)
    before = packed(s)[0x800]
    s.h.cmd("keys %x" % KEY_L); s.h.frames(2); s.h.cmd("keys %x" % (KEY_L | KEY_R)); s.h.frames(4)
    s.h.cmd("keys 0"); s.h.frames(150); s.close()
    res["busy"] = dict(before=before, packed=packed()[0x800], ok=before != 1 and packed()[0x800] == 1)

    s = start(half_save_code(1, 0, 20))
    s.h.frames(120); switch(s)
    s.press(KEY_A, hold=4, after=50)
    s.h.cmd("keys %x" % KEY_L); s.h.frames(2); s.h.cmd("keys %x" % (KEY_L | KEY_R)); s.h.frames(4)
    s.h.cmd("keys 0"); s.h.frames(150)
    values = [[(packed(s) or bytes(0x8000))[0x800 + 0x400 * i] for i in range(6)]]
    s.press(KEY_B, after=900)
    values.append([packed(s)[0x800 + 0x400 * i] for i in range(6)])
    s.press(KEY_A, after=900)                          # the next one is not
    values.append([packed(s)[0x800 + 0x400 * i] for i in range(6)])
    s.close()
    res["in a save"] = dict(menu=values[0], after=values[1], next=values[2],
                            ok=1 not in values[0] and values[1:] == [[1] * 6] * 2)
    res["ok"] = all(r["ok"] for r in res.values())
    return res


def on_screen(s):
    """"ask": the delete menu, "said": "The game is NOT saved!", "kept": "The state is NOT loaded!", or None"""
    import namestest
    rows = [t.replace("&", " ") for _, t, _ in namestest.rows(s.h, -11, 31)]
    return "ask" if any("free up" in t for t in rows) else "said" if any("NOT saved" in t for t in rows) else \
        "kept" if any("NOT loaded" in t for t in rows) else None


def fill_up(sv, left=16):
    """A saved state FILLER that leaves so many bytes"""
    n = (sv.save_start - 8 - sum(e.size for e in sv.entries) - left) & ~3
    raw = bytearray(n)
    struct.pack_into("<HHIII", raw, 0, n, satorusave.STATESAVE, 0, 0, 0x11111111)
    raw[16:22] = b"FILLER"
    sv.entries.append(satorusave.Entry(bytes(raw)))


def asked_again(emu, elf, logo, out, toggles):
    """32KB game, no room for its save. It saves as Pokemon Gold does: first a mark that the save is not whole, 40 frames
    later all is as before the mark. The player leaves the delete menu, and the game saves again a little more than four seconds
    later: the menu has to come once more. "state": with a quick save before it comes. "toggles": the game enables cart RAM, reads and disables it in every other frame while it does not
    save, as Pokemon Crystal does on the map."""
    os.makedirs(out, exist_ok=True)
    rom, gba, sav = (os.path.join(out, "a." + e) for e in ("gb", "gba", "sav"))
    build_rom(rom, logo, "mbc5_32k_close")
    code = bytearray((0xF3, 0x31, 0xFE, 0xFF, 0x3E, 0x10, 0xE0, 0x00))                       # di / sp / buttons
    loop = len(code)
    if toggles:
        code += bytes((0x06, 0x02, 0xCD, 0x00, 0x00, 0x3E, 0x0A, 0xEA, 0x00, 0x00, 0xFA, 0x00, 0xA0, 0xAF, 0xEA, 0x00, 0x00))
    code += bytes((0xF0, 0x00, 0xE6, 0x01, 0x20, (loop - len(code) - 6) & 0xFF))            # A?
    for value in (0xFF, 0x01):
        code += bytes((0x3E, 0x0A, 0xEA, 0x00, 0x00, 0x3E, value, 0xEA, 0x00, 0xA8, 0xAF, 0xEA, 0x00, 0x00,
                       0x06, 0x28, 0xCD, 0x00, 0x00))                                       # ($A800) = it / 40 frames
    code += bytes((0x18, (loop - len(code) - 2) & 0xFF))
    code = code.replace(b"\xCD\x00\x00", b"\xCD" + struct.pack("<H", 0x150 + len(code)))
    code += bytes((0xF0, 0x44, 0xFE, 0x90, 0x20, 0xFA, 0xF0, 0x44, 0xFE, 0x90, 0x28, 0xFA, 0x05, 0x20, 0xF1, 0xC9))
    data = bytearray(open(rom, "rb").read())
    data[0x150:0x150 + len(code)] = code
    open(gba, "wb").write(open(emu, "rb").read() + data)
    if os.path.exists(sav):
        os.remove(sav)
    s = Session(gba, elf, sav, 32); s.h.frames(300); s.menu(); s.close()
    sv = satorusave.SatoruSave(open(sav, "rb").read())
    sv.entries = [e for e in sv.entries if e.type == satorusave.CONFIGSAVE]
    fill_up(sv)
    open(sav, "wb").write(sv.write())
    s = Session(gba, elf, sav, 32)

    def asked(frames):
        """Frames until the delete menu comes, which is left without making room; None: it did not"""
        for n in range(0, frames, 15):
            if on_screen(s) == "ask":
                s.h.frames(60); s.press(KEY_B, after=120)
                if on_screen(s) == "said":
                    s.press(0x080, after=20); s.press(KEY_A, after=120)
                return n
            s.h.frames(15)
        return None
    asked(300); s.h.frames(1900)
    res = {}
    s.press(KEY_A, hold=4, after=0)
    res["first"] = [asked(900), asked(900)]            # the mark, and the save
    for case in ("again", "state"):
        s.h.frames(600); s.press(KEY_A, hold=4, after=0)
        first = asked(900)                             # the mark
        second = asked(900)                            # the save
        s.h.frames(300); s.press(KEY_A, hold=4, after=0)       # and once more
        if case == "state":
            s.hotkey(KEY_SELECT)                       # (no room for it either)
        res[case] = [first, second, asked(900), asked(900), asked(900)]
    s.close()
    res["ok"] = (None not in res["first"] and all(None not in res[c][:3] and res[c][4] is None for c in ("again", "state")))
    return res


def run_asked_again(emu, elf, logo, out):
    res = {"disabled": asked_again(emu, elf, logo, out, False), "toggles": asked_again(emu, elf, logo, out, True)}
    res["ok"] = all(r["ok"] for r in res.values())
    return res


def run_full_compared(emu, elf, logo, out):
    """32KB game on 32KB of GBA SRAM, with an entry and a state FILLER that leaves 600 bytes: what the game saves now does not
    fit. Satoru looks first whether the entry holds the same (update_cart_ram), then it asks. "hung": the packed sizes with
    which it did not come to that, of 100 around those where v1.26 hung (7,680 bytes): its stack was 2 KB behind the new
    entry, in the state of the per-line palettes, and the vblank interrupt wrote into it. "entry": the new entry is the cart
    RAM when the comparison begins. "saved": FILLER goes, and then the save is on the cart; "picture": and the screen is as before
    the question, the full screen, too (up to v1.26 it was destroyed)."""
    os.makedirs(out, exist_ok=True)
    rom, gba, sav = (os.path.join(out, "c." + e) for e in ("gb", "gba", "sav"))
    build_rom(rom, logo, "mbc5_32k_close")
    open(gba, "wb").write(open(emu, "rb").read() + open(rom, "rb").read())
    if os.path.exists(sav):
        os.remove(sav)
    s = Session(gba, elf, sav, 32); s.report(); s.report(); s.menu(); s.close()
    sv = satorusave.SatoruSave(open(sav, "rb").read())
    fill_up(sv, 600)
    open(sav, "wb").write(sv.write().ljust(0x8000, b"\0"))
    s = Session(gba, elf, sav, 32); s.report(); s.h.frames(120)
    y = {q[2]: int(q[0], 16) for q in (l.split() for l in subprocess.run([os.path.join(os.environ["DEVKITARM"], "bin", "arm-none-eabi-nm"), elf],
                                                                       capture_output=True, text=True).stdout.splitlines()) if len(q) == 3}
    base = y["sram_dirty_flag"] - y["sram_dirty"] if "sram_dirty" in y else y["GLOBAL_PTR_BASE"]
    at, rnd = y["XGB_SRAM"], random.Random(5)
    noise = rnd.randbytes(0x4000)
    card = b"".join(bytes(s.h.read(0xE000000 + i, 256)) for i in range(0, 0x8000, 256))
    s.h.cmd("ssave 0")

    def cart():
        return b"".join(bytes(s.h.read(0xE000000 + i, 256)) for i in range(0, 0x8000, 256))

    def dirty(n, full):                                    # n bytes that do not pack at the end of the cart RAM, and the auto save comes
        s.h.cmd("sload 0")
        now = cart()
        for i in range(0, 0x8000, 256):
            if now[i:i + 256] != card[i:i + 256]:
                s.h.write(0xE000000 + i, card[i:i + 256])
        s.h.write(y["stretchmode"], bytes([full])); s.h.frames(20)
        data = noise[:n]
        for i in range(0, n, 256):
            s.h.write(at + 0x8000 - n + i, data[i:i + 256])
        s.h.write(y["sram_dirty_flag"], b"\2"); s.h.write(base + y["autosave_wait"], b"\1")
        return s.h.until(y["same_cart_ram"] & ~1, 300)

    def entry():                                           # the new entry: its size, and is it the cart RAM?
        p = s.h.u32(y["current_save_file"])
        raw = b"".join(bytes(s.h.read(p + i, 256)) for i in range(0, 0x4800, 256))
        size = struct.unpack_from("<H", raw)[0]
        now = b"".join(bytes(s.h.read(at + i, 256)) for i in range(0, 0x8000, 256))
        try:
            return p, size, satorusave.lzo_decompress(raw[48:size])[:0x8000] == now
        except Exception:
            return p, size, False

    hung, entries, sizes = [], [], []
    if not dirty(4000, 0):
        s.close()
        return dict(hung="no comparison", ok=False)
    p, size, _ = entry()
    first = y["OPL_STATE"] - p - 0x800 - (size - 4000)     # so many: the old stack would begin at that state
    for n in range(max(first, 1000) & ~3, (max(first, 1000) & ~3) + 400, 4):
        if not dirty(n, 0):
            hung.append(-n)
            continue
        _, size, ok = entry()
        entries.append(ok); sizes.append(size)
        if not s.h.until(y["ask_for_room_run"] & ~1, 300):
            hung.append(size)
    saved, picture = [], []
    for n, full in ((3000, 0), (9000, 0), (3000, 1), (9000, 1), (14000, 1)):
        dirty(n, full)
        mode = 4 if full else 0
        s.h.until(y["ask_for_room_run"] & ~1, 300)
        s.h.frames(100); s.press(KEY_A, after=60); s.press(0x080, after=20); s.press(KEY_SELECT, after=60)
        s.press(KEY_A, after=60); s.press(KEY_B, after=330)
        now = b"".join(bytes(s.h.read(at + i, 256)) for i in range(0, 0x8000, 256))
        saved.append(last_entry(cart()) == now)
        picture.append((s.h.read(0x4000000, 1)[0] & 7 == 4) == (mode == 4) and on_screen(s) is None)
    s.close()
    return dict(hung=hung, sizes=sizes[:1] + sizes[-1:], entry=all(entries), saved=saved, picture=picture,
                ok=not hung and all(entries) and all(saved) and all(picture))


def run_quick_live(emu, elf, logo, out):
    """32KB game that never disables its cart RAM, on 64KB of GBA SRAM: its cart RAM is live, and what it saves is on the cart at
    once. A quick save leaves that so, whether there is room for the state or not (in Power Pro GB it took 4 to 7 seconds then, for
    the live copy had given its room to the state): switched off 2 frames after the game has saved, its counter is there. The
    more of the cart RAM does not pack, the less room is left. "states": of the sizes with room; each loads after switching off.
    Where there is none for the state, the player is told so, and only there."""
    os.makedirs(out, exist_ok=True)
    rom, gba, sav = (os.path.join(out, "q." + e) for e in ("gb", "gba", "sav"))
    build_rom(rom, logo, "mbc5_32k")
    open(gba, "wb").write(open(emu, "rb").read() + open(rom, "rb").read())
    res, states = {}, 0
    for size in (0, 3000, 6000, 9000, 10500, 12000, 13500, 15000, 18000, 24000):
        if os.path.exists(sav):
            os.remove(sav)
        s = Session(gba, elf, sav, 64); s.report(); s.press_a(); s.press_a()
        at, noise = s.elf_symbols["XGB_SRAM"], random.Random(size).randbytes(size)
        for i in range(0, size, 256):
            s.h.write(at + i, noise[i:i + 256]); s.h.write(0xE008000 + i, noise[i:i + 256])
        s.hotkey(KEY_SELECT); said = on_screen(s) == "said"; s.h.frames(100)
        for _ in range(20):                                # the message stays longer on a cart with slow ROM (superchis)
            if on_screen(s) is None:
                break
            s.h.frames(20)
        live = s.h.read(s.elf_symbols["sram_live32"], 1)[0]
        saved = s.press_a(); s.h.frames(2); s.close()
        stored = any(e.type == satorusave.STATESAVE for e in satorusave.SatoruSave(open(sav, "rb").read()).entries)
        try:
            s = Session(gba, elf, sav, 64)
        except RuntimeError:                               # the game does not start: Satoru asks for room
            res[size] = (live == 1, "asks", False, said != stored, stored)
            continue
        there = s.report(); loads = True
        if stored:
            states += 1
            s.h.frames(60); s.hotkey(KEY_START); s.h.frames(60)
            now = s.press_a()
            loads = now == saved                           # the state is from before that press: the same number comes again
        s.close()
        res[size] = (live == 1, there == saved, loads, said != stored, stored)
    return dict(sizes=res, states=states, ok=0 < states < len(res) and all(all(v[:4]) for v in res.values()))


def run_load_dry_run(emu, elf, logo, out):
    """A game for the Super Game Boy and the Game Boy Color runs for its border first, behind a loading screen, and starts again after
    it. Within that time the full screen is chosen (R+Right), and a state is loaded (R+Start) at different moments of the frame. It has to
    go on from the state, in full screen. (That ended the loading screen in the middle of the load, and the full screen was set up in the
    video RAM that the load then wrote to: NHL 2000, Madden NFL 2000 and Pocket Bomberman stood still.) The game writes to LCDC and SCX in
    every frame, as they do."""
    os.makedirs(out, exist_ok=True)
    rom, gba, sav = (os.path.join(out, "d." + e) for e in ("gb", "gba", "sav"))
    build_rom(rom, logo, "mbc2", sgb=True)
    d = bytearray(open(rom, "rb").read())
    code = bytes((0xF3, 0x31, 0xFE, 0xFF,                                     # di / ld sp,$FFFE
                  0xF0, 0x44, 0xFE, 0x90, 0x20, 0xFA,                         # wait for line 144
                  0x04, 0x78, 0xE0, 0x43, 0x3E, 0x91, 0xE0, 0x40,             # inc b / SCX = b / LCDC = $91
                  0xF0, 0x44, 0xFE, 0x90, 0x28, 0xFA, 0x18, 0xEA))            # wait for the next line / again
    d[0x143] = 0x80
    d[0x14D] = (-sum(d[0x134:0x14D]) - 25) & 0xFF
    d[0x150:0x150 + len(code)] = code
    open(rom, "wb").write(d)
    open(gba, "wb").write(open(emu, "rb").read() + d)
    if os.path.exists(sav):
        os.remove(sav)
    s = Session(gba, elf, sav, 64); s.h.frames(900); saved = s.g.gb_frame(); s.hotkey(KEY_SELECT); s.h.frames(200); s.close()
    res = {}
    for wait in range(32):
        s = Session(gba, elf, sav, 64); y = s.elf_symbols; u8 = lambda n: s.h.read(y[n], 1)[0]
        s.h.frames(wait + 1); s.quick_keys_on()
        s.press(KEY_R | 0x010, hold=4, after=16)                              # full screen
        if u8("_autoborderstate") == 1 and u8("stretchmode"):                 # (else the border is there already)
            s.press(KEY_R | KEY_START, hold=4, after=120)
            a = s.g.gb_frame(); s.h.frames(60); b = s.g.gb_frame()
            res[wait] = "ok" if saved <= a < b and u8("stretchmode") else [a, b]
        s.close()
    return dict(saved=saved, loads=len(res), wrong={k: v for k, v in res.items() if v != "ok"},
                ok=len(res) >= 6 and all(v == "ok" for v in res.values()))


def run_exit(emu, elf, logo, out):
    """Exit in Satoru's menu while the game's cart RAM has a word at $7BFC that Pogoshell would have there, a pointer into the ROM
    (main.c): Satoru starts again, and the game with it. Up to v1.26 the screen stayed empty."""
    os.makedirs(out, exist_ok=True)
    rom, gba, sav = (os.path.join(out, "x." + e) for e in ("gb", "gba", "sav"))
    build_rom(rom, logo, "mbc5_32k_close")
    open(gba, "wb").write(open(emu, "rb").read() + open(rom, "rb").read())
    res = {}
    for word in (0, 0x08080404, 0x09123456):
        if os.path.exists(sav):
            os.remove(sav)
        s = Session(gba, elf, sav, 32); s.report(); s.h.frames(60)
        s.h.cmd("keys %x" % KEY_L); s.h.frames(4); s.press(KEY_MENU, after=90)
        s.press(0x020, after=30); s.press(0x020, after=30)      # left twice: the second page's last but one
        s.h.write(0x203FBFC, struct.pack("<I", word))
        s.press(KEY_A, after=0)
        res["%08x" % word] = s.report(900) is not None
        s.close()
    return dict(starts=res, ok=all(res.values()))


def run_went_on(emu, elf, logo, out):
    """32KB game, no room for its save, and the player goes on without saving. Then it saves again: 12 bursts of 512 bytes,
    5 or 30 frames apart, and 35 frames after the last one it says that it is saved. By then the save has to be in GBA
    SRAM, if there is room for it now ("fits"), or the player was asked for this one ("other", as big as the first), however
    long the first question was ago. "same": what there was no room for once more. "window": before that the game writes to
    a single KB, as Pokemon Gold does when the START menu opens. "always on": the game never disables its cart RAM (up to
    v1.20 it was not saved any more then): within 8 seconds and a half, and asked for a minute after the last question. "card game": Pokemon TCG by its title writes in every
    frame, and says so 4 frames after the last one. "HuC-1": Pokemon Card GB on such a cart."""
    os.makedirs(out, exist_ok=True)
    rom, gba, sav = (os.path.join(out, "o." + e) for e in ("gb", "gba", "sav"))
    rnd = random.Random(8)
    first, second = rnd.randbytes(6144), rnd.randbytes(6144)
    small = rnd.randbytes(200) + bytes(5944)
    res = {}
    for off, pause, gap, then in ((1, 5, 0, small), (1, 5, 300, small), (1, 5, 600, small), (1, 30, 0, small), (1, 30, 300, small),
                                  (1, 30, 600, small), (1, 5, 0, second), (1, 5, 300, second), (1, 5, 600, second),
                                  (1, 30, 300, second), (1, 30, 600, second), (1, 5, 600, first), (1, 5, -150, second),
                                  (0, 5, 600, small), (0, 5, 3600, second), (1, 1, 600, small), (1, 1, 600, second),
                                  (2, 1, 600, small), (2, 1, 600, second)):
        case = "%s, %d, %s%d, %s" % ("disables" if off else "always on", pause, "window " if gap < 0 else "", abs(gap),
                                     "fits" if then is small else "same" if then is first else "other")
        if pause == 1:
            case = ("card game, HuC-1, " if off == 2 else "card game, ") + case
        build_rom(rom, logo, "huc1_32k_close" if off == 2 else "mbc5_32k_close",
                  b"POKEMON CARD GB" if off == 2 else b"POKECARD" if pause == 1 else b"SAVETEST")
        disable = (0xAF, 0xEA, 0x00, 0x00) if off else (0, 0, 0, 0)
        code = bytearray((0xF3, 0x31, 0xFE, 0xFF, 0x3E, 0x10, 0xE0, 0x00, 0xAF, 0xE0, 0x81))    # di / sp / buttons / said = 0
        loop = len(code)
        code += bytes((0xF0, 0x00, 0xE6, 0x02, 0x20, 0x0F, 0x3E, 0x0A, 0xEA, 0x00, 0x00, 0x21, 0x00, 0xBC, 0x34) + disable + (0, 0))
        code += bytes((0xF0, 0x00, 0xE6, 0x01, 0x20, (loop - len(code) - 6) & 0xFF))            # B: inc ($BC00) / A?
        code += bytes((0x21, 0x00, 0xC1, 0x11, 0x00, 0xA0, 0x0E, 0x0C))                         # $C100 to $A000 / 12 bursts
        burst = len(code)
        code += bytes((0x3E, 0x0A, 0xEA, 0x00, 0x00, 0x3E, 0x01, 0xEA, 0x00, 0x40, 0xC5, 0x01, 0x00, 0x02,  # bank 1, 512 bytes
                       0x2A, 0x12, 0x13, 0x0B, 0x78, 0xB1, 0x20, 0xF8, 0xC1) + disable +
                      (0x3E, 0x00, 0xEA, 0x00, 0x40, 0x06, pause, 0xCD, 0x00, 0x00, 0x0D, 0x20, 0x00))
        code[-1] = (burst - len(code)) & 0xFF
        code += bytes((0x06, 0x04 if pause == 1 else 0x22, 0xCD, 0x00, 0x00, 0xF0, 0x81, 0x3C, 0xE0, 0x81))    # 34 frames, or 4 / said + 1
        code += bytes((0xF0, 0x00, 0xE6, 0x01, 0x28, 0xFA, 0x18, 0x00))                         # A let go
        code[-1] = (loop - len(code)) & 0xFF
        wait = struct.pack("<H", 0x150 + len(code))
        code = code.replace(b"\xCD\x00\x00", b"\xCD" + wait)
        code += bytes((0xF0, 0x44, 0xFE, 0x90, 0x20, 0xFA, 0xF0, 0x44, 0xFE, 0x90, 0x28, 0xFA, 0x05, 0x20, 0xF1, 0xC9))
        data = bytearray(open(rom, "rb").read())
        data[0x150:0x150 + len(code)] = code
        open(gba, "wb").write(open(emu, "rb").read() + data)

        def fill(s, new):
            for i in range(0, 6144, 256):
                s.h.write(s.elf_symbols["XGB_RAM"] + 0x100 + i, new[i:i + 256])

        def said(s):
            return s.h.read(s.elf_symbols["XGB_HRAM"] + 1, 1)[0]

        def packed(s):
            at = s.elf_symbols["XGB_SRAM"]
            return last_entry(bytes(s.h.read(0xE000000, 0x8000))) == b"".join(bytes(s.h.read(at + i, 512)) for i in range(0, 0x8000, 512))

        def go_on(s):
            s.h.frames(60); s.press(KEY_B, after=120)
            s.press(0x080, after=20); s.press(KEY_A, after=30)
            return on_screen(s) is None

        def watch(s, until, frames):                                    # -> (asked, packed, frames until then)
            asked = 0
            for n in range(0, frames, 3):
                s.h.frames(3)
                if on_screen(s) == "ask":
                    asked += 1
                    assert go_on(s)
                if until(s):
                    break
            return asked, packed(s), n
        def press(s, key):                                              # for 4 frames of the game: it may stand still
            count = lambda: s.h.u32(s.elf_symbols["frametotal"])
            begin = count()
            while count() < begin + 4:
                s.h.cmd("keys %x" % key); s.h.frames(3)
                if on_screen(s) == "ask":
                    s.h.cmd("keys 0"); go_on(s)
                    begin = count()
            s.h.cmd("keys 0")
        if os.path.exists(sav):
            os.remove(sav)
        s = Session(gba, elf, sav, 32); s.h.frames(200); fill(s, bytes(6144)); s.press(KEY_A, hold=4, after=900); s.close()
        sv = satorusave.SatoruSave(open(sav, "rb").read())
        fill_up(sv, 300)
        open(sav, "wb").write(sv.write())
        s = Session(gba, elf, sav, 32); s.h.frames(300); fill(s, first)
        s.press(KEY_A, hold=4, after=0)
        begin = watch(s, lambda s: said(s) == 1, 1500)
        if not off:
            begin = watch(s, lambda s: on_screen(s) is not None, 1500)
        watch(s, lambda s: False, max(0, gap) + 1)                      # (what else comes for the first one)
        fill(s, then)
        if gap < 0:
            press(s, KEY_B); watch(s, lambda s: False, -gap)
        press(s, KEY_A)
        now = watch(s, (lambda s: said(s) == 2) if off else (lambda s: said(s) == 2 and packed(s)), 1500 if off else 1100)
        s.close()
        fine = now[1] if then is small else now[0] >= 1
        res[case] = dict(first=begin[0], now=now, ok=fine and not begin[1] and (not off or now[0] <= 2))
    res["ok"] = all(r["ok"] for r in res.values())
    return res


def run_work_data(emu, elf, logo, out):
    """32KB game on 32KB of GBA SRAM that never disables its cart RAM and writes to $A100 in bank 0 every 456 frames, as
    Pokemon Red does with its pictures. With Red's title that alone is not packed (each time the game stands still for 5
    frames), but what it saves in bank 1 (A), or in the Hall of Fame in bank 0, at $A598 (B) or $A820 (Select), is,
    within 15 seconds, and the pictures with it. With another title all are. "Yellow" (and "SAVETEST, closes"): it disables
    its cart RAM after each write."""
    os.makedirs(out, exist_ok=True)
    rom, gba, sav = (os.path.join(out, "w." + e) for e in ("gb", "gba", "sav"))
    code = bytearray((0xF3, 0x31, 0xFE, 0xFF, 0x3E, 0x10, 0xE0, 0x00, 0x3E, 0x0A, 0xEA, 0x00, 0x00))    # buttons / enable
    loop = len(code)
    code += bytes((0xAF, 0xEA, 0x00, 0x40, 0x21, 0x00, 0xA1, 0x34, 0x01, 0x02, 0xC8))        # bank 0: inc ($A100) / b = 200, c = 2
    wait = len(code)
    code += bytes((0xF0, 0x44, 0xFE, 0x90, 0x20, 0xFA, 0xF0, 0x44, 0xFE, 0x90, 0x28, 0xFA))  # a frame
    code += bytes((0xF0, 0x00, 0xE6, 0x01, 0x20, 0x09,                                       # A: bank 1: inc ($A000)
                   0x3E, 0x01, 0xEA, 0x00, 0x40, 0x21, 0x00, 0xA0, 0x34,
                   0xF0, 0x00, 0xE6, 0x02, 0x20, 0x08,                                       # B: bank 0: inc ($A598)
                   0xAF, 0xEA, 0x00, 0x40, 0x21, 0x98, 0xA5, 0x34,
                   0xF0, 0x00, 0xE6, 0x04, 0x20, 0x08,                                       # Select: inc ($A820)
                   0xAF, 0xEA, 0x00, 0x40, 0x21, 0x20, 0xA8, 0x34))
    code += bytes((0x05, 0x20, (wait - len(code) - 3) & 0xFF, 0x0D, 0x20, (wait - len(code) - 6) & 0xFF,
                   0x18, (loop - len(code) - 8) & 0xFF))                                     # (200 frames, and 256)
    res = {}
    closes = bytearray((0xF3, 0x31, 0xFE, 0xFF, 0x3E, 0x10, 0xE0, 0x00))                      # the same, for Yellow
    loop = len(closes)

    def closed(bank, at):                                                                    # enable / bank / inc (at) / disable
        return bytes((0x3E, 0x0A, 0xEA, 0x00, 0x00, 0x3E, bank, 0xEA, 0x00, 0x40, 0x21, at & 255, at >> 8, 0x34, 0xAF, 0xEA, 0x00, 0x00))
    closes += closed(0, 0xA100) + bytes((0x01, 0x02, 0xC8))
    wait = len(closes)
    closes += bytes((0xF0, 0x44, 0xFE, 0x90, 0x20, 0xFA, 0xF0, 0x44, 0xFE, 0x90, 0x28, 0xFA))
    for bit, bank, at in ((1, 1, 0xA000), (2, 0, 0xA598), (4, 0, 0xA820)):
        closes += bytes((0xF0, 0x00, 0xE6, bit, 0x20, 0x12)) + closed(bank, at)
    closes += bytes((0x05, 0x20, (wait - len(closes) - 3) & 0xFF, 0x0D, 0x20, (wait - len(closes) - 6) & 0xFF,
                     0x18, (loop - len(closes) - 8) & 0xFF))
    for title in (b"POKEMON RED", b"POKEMON BLUE", b"POKEMON GREEN", b"POKEMON YELLOW", b"POKEMON YELAPSD", b"SAVETEST", b"SAVETEST, closes"):
        run = closes if b"YEL" in title or b"closes" in title else code
        build_rom(rom, logo, "mbc5_32k", title.split(b",")[0])
        data = bytearray(open(rom, "rb").read())
        data[0x150:0x150 + len(run)] = run
        open(gba, "wb").write(open(emu, "rb").read() + data)
        if os.path.exists(sav):
            os.remove(sav)
        s = Session(gba, elf, sav, 32); s.h.frames(600)
        entry = lambda: last_entry(b"".join(bytes(s.h.read(0xE000000 + i, 512)) for i in range(0, 0x800, 512)))
        packs, last = 0, entry()
        for _ in range(100):                           # 50 seconds
            s.h.frames(30)
            now = entry()
            packs += now != last
            last = now
        saved = []
        for key, at in ((KEY_B, 0x598), (KEY_SELECT, 0x820), (KEY_A, 0x2000)):
            s.press(key, hold=8, after=4)
            ram = s.elf_symbols["XGB_SRAM"]
            want = s.h.read(ram + at, 1)
            pictures = s.h.read(ram + 0x100, 1)[0]
            for n in range(0, 1200, 30):
                s.h.frames(30)
                now = entry()
                if now[at] == want[0]:
                    break
            saved.append(n if now[at] == want[0] and (now[0x100] - pictures) & 0xFF < 3 else None)
        s.close()
        res[title.decode()] = dict(packs=packs, saved=saved, ok=None not in saved and max(saved) < 900 and
                                   (packs > 2 if b"SAVETEST" in title else packs <= 1))
    res["ok"] = all(r["ok"] for r in res.values())
    return res


def run_new_entry(emu, elf, logo, out):
    """A new entry for a 32KB game's cart RAM, of 6 to 20 KB: byte for byte what the game has. "menu": 32KB of GBA SRAM
    are full, and room is made in the delete menu. "live": the cart RAM lies in 64KB of GBA SRAM, and its packed copy
    was deleted: packed anew at the next start. "8KB": a game with 8KB played with the list full, and room is made in the
    delete menu at the next start (up to v1.20 there were up to 4 KB of zeros in an entry of more than 6.6 KB)."""
    import random
    os.makedirs(out, exist_ok=True)
    rom, gba, sav = (os.path.join(out, "n." + e) for e in ("gb", "gba", "sav"))
    build_rom(rom, logo, "mbc5_32k_close")
    open(gba, "wb").write(open(emu, "rb").read() + open(rom, "rb").read())
    res = {}
    for case in ("menu", "live"):
        wrong = []
        for size in (5800, 6100, 6400, 7000, 10000, 16000, 20000):
            data = random.Random(size).randbytes(size)
            if os.path.exists(sav):
                os.remove(sav)
            kb = 32 if case == "menu" else 64
            s = Session(gba, elf, sav, kb); s.report(); s.report(); s.press_a(); s.menu(); s.close()
            file = bytearray(open(sav, "rb").read())
            if case == "live":
                file[0x8100:0x8100 + size] = data
            sv = satorusave.SatoruSave(bytes(file))
            sv.entries = [e for e in sv.entries if e.type == satorusave.CONFIGSAVE]
            if case == "menu":
                fill_up(sv)
            new = bytearray(sv.write())
            new[0x8000:] = file[0x8000:]
            open(sav, "wb").write(new)
            s = Session(gba, elf, sav, kb); s.h.frames(300)
            at = s.elf_symbols["XGB_SRAM"]
            if case == "menu":
                s.press(KEY_B, after=120); s.h.frames(1900)
                for i in range(0, size, 128):
                    s.h.write(at + 0x100 + i, data[i:i + 128])
                s.press_a(); s.h.frames(200)
                s.press(KEY_SELECT, after=60); s.press(KEY_B, after=300)
            ram = b"".join(bytes(s.h.read(at + i, 512)) for i in range(0, 0x8000, 512))
            s.close()
            try:
                same = last_entry(open(sav, "rb").read()) == ram and ram[0x100:0x100 + size] == data
            except (IndexError, ValueError):           # it can't be unpacked
                same = False
            if not same:
                wrong.append(size)
        res[case] = dict(wrong=wrong, ok=not wrong)
    game = bytearray(open(rom, "rb").read())
    game[0x149] = 2
    game[0x14D] = (-sum(game[0x134:0x14D]) - 0x19) & 0xFF
    open(gba, "wb").write(open(emu, "rb").read() + game)
    wrong = []
    for size in (5000, 6500, 7800):
        data = random.Random(size).randbytes(size)
        if os.path.exists(sav):
            os.remove(sav)
        s = Session(gba, elf, sav, 32); s.h.frames(400); s.close()
        sv = satorusave.SatoruSave(open(sav, "rb").read())
        sv.entries = [e for e in sv.entries if e.type == satorusave.CONFIGSAVE]
        fill_up(sv)
        new = bytearray(sv.write())
        new[0x6100:0x6100 + size] = data
        open(sav, "wb").write(new)
        h = Harness(gba, save=sav, sram_kb=32)         # (the game does not start before the delete menu is left)
        h.frames(400)
        for key, after in ((KEY_SELECT, 90), (KEY_B, 500)):
            h.cmd("keys %x" % key); h.frames(6); h.cmd("keys 0"); h.frames(after)
        at = symbols(elf)["XGB_SRAM"]
        ram = b"".join(bytes(h.read(at + i, 512)) for i in range(0, 0x2000, 512))
        h.close()
        try:
            same = last_entry(open(sav, "rb").read())[0x100:0x100 + size] == data == ram[0x100:0x100 + size]
        except (IndexError, ValueError, TypeError):
            same = False
        if not same:
            wrong.append(size)
    res["8KB"] = dict(wrong=wrong, ok=not wrong)
    res["ok"] = all(r["ok"] for r in res.values())
    return res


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


def run_switched_off(emu, elf, logo, out):
    """The GBA is switched off while Satoru writes to the list of saves, at up to 10 moments of each case, and on again:
    the old save or the new one is there, never half of each, and every other entry is byte for byte as before. So it is
    for satorusave.py with the save as it was when the GBA was switched off.
    "packed": the auto save of a 32KB game with 32KB of GBA SRAM, whose entry grows. "difference": the same with 12KB
    that do not pack in it and 60 bytes free: no room for a copy of the new entry. "behind": a small entry becomes one of
    9KB, with room for that behind the list, but not for both. "menu": Satoru's menu packs an 8KB
    game's live cart RAM. "quick load": the state's cart RAM takes the place of what the game saved. "quick save": over
    the game's own state. "deleted": the first entry of the save menu. (Up to v1.20 the list was written in one go: an
    entry and what is behind it were gone.)"""
    os.makedirs(out, exist_ok=True)
    sy, res, rnd = symbols(elf), {}, random.Random(3)
    rom, gba, sav, cut = (os.path.join(out, "o." + e) for e in ("gb", "gba", "sav", "cut"))

    def image(h, kb):
        return b"".join(bytes(h.read(0xE000000 + i, 512)) for i in range(0, kb * 1024, 512))

    def parts(data):
        """(cart RAM of the game, its live copy, its state, the others' entries) or None: the list is damaged"""
        try:
            sv = satorusave.SatoruSave(data)
            mine = [e for e in sv.entries if e.title == "SAVETEST"]
            ram = [e.cart_ram() for e in mine if e.type == satorusave.SRAMSAVE]
            state = [bytes(e.raw) for e in mine if e.type == satorusave.STATESAVE]
            return (ram[-1] if len(ram) == 1 else None, (sv.live() or (0, None))[1], state,
                    [bytes(e.raw) for e in sv.entries if e.type != satorusave.CONFIGSAVE and e not in mine])
        except (SystemExit, ValueError, IndexError):
            return None

    for case, kind, kb in (("packed", "mbc5_32k_close", 32), ("difference", "mbc5_32k_close", 32),
                           ("behind", "mbc5_32k_close", 32), ("menu", "mbc2", 32),
                           ("quick load", "mbc2", 64), ("quick save", "mbc2", 64), ("deleted", "mbc2", 32)):
        build_rom(rom, logo, kind)
        open(gba, "wb").write(open(emu, "rb").read() + open(rom, "rb").read())
        if os.path.exists(sav):
            os.remove(sav)
        s = Session(gba, elf, sav, kb); s.report(); s.report()
        big, at = kind != "mbc2", sy["XGB_SRAM"]

        def other():                                            # an 8KB game's cart RAM: here, and its live copy
            for i in range(0x10, 0x1F0, 96):
                data = rnd.randbytes(96)
                s.h.write(at + i, data); s.h.write(0xE000000 + (0x6000 if kb == 32 else 0xE000) + i, data)
        if big:
            size = {"difference": 12000, "behind": 0}.get(case, 1000)
            for i in range(0, size, 100):
                s.h.write(at + 0x100 + i, rnd.randbytes(100))
        else:
            other()
        s.press_a(); s.hotkey(KEY_SELECT); s.press_a(); s.menu(); s.close()
        sv = satorusave.SatoruSave(open(sav, "rb").read())
        if big:
            sv.entries = [e for e in sv.entries if e.type != satorusave.STATESAVE]
        for n in range(3):                                      # others' states behind it, and one that fills the list
            raw = bytearray(rnd.randbytes(700 + 100 * n))
            struct.pack_into("<HHIII", raw, 0, len(raw), satorusave.STATESAVE, 0, 0, 0x22222222 + n)
            raw[16:48] = b"OTHER".ljust(32, b"\0")
            sv.entries.append(satorusave.Entry(bytes(raw)))
        if case in ("difference", "behind"):
            fill_up(sv, 60 if case == "difference" else 9600)
        live = open(sav, "rb").read()[sv.save_start:]
        open(sav, "wb").write(sv.write()[:sv.save_start] + live)
        s = Session(gba, elf, sav, kb); s.report(); s.h.frames(300)
        if big:                                                 # what the game saves next is a little different
            for i in range(0, size, 400):
                s.h.write(at + 0x100 + i, rnd.randbytes(3))
            for i in range(0, {"packed": 700, "behind": 9000}.get(case, 0), 100):
                s.h.write(at + 0x4000 + i, rnd.randbytes(100))
        else:
            other(); s.press_a()
        first = "loadstate2" if case == "quick load" else "updatestates"
        s.quick_keys_on(); s.h.frames(60)
        for k, n in {"packed": (), "difference": (), "behind": (), "menu": ((KEY_L, 4),), "quick load": ((KEY_R, 4),),
                     "quick save": ((KEY_R, 4),), "deleted": ((KEY_L, 4), (KEY_MENU, 6), (0, 90), (KEY_A, 6), (0, 90))}[case]:
            s.h.cmd("keys %x" % k); s.h.frames(n)
        seen, still = [image(s.h, kb)], 0
        s.h.cmd("keys %x" % {"packed": KEY_A, "difference": KEY_A, "behind": KEY_A, "menu": KEY_MENU, "quick load": KEY_R | KEY_START,
                             "quick save": KEY_R | KEY_SELECT, "deleted": KEY_SELECT}[case])
        if case in ("quick load", "deleted"):
            s.h.answer(sy)
        if s.h.until(sy[first] & ~1, 900):
            while still < 200 and len(seen) < 900:
                s.h.step(500); now = image(s.h, kb)
                still = still + 1 if now == seen[-1] and len(seen) > 1 else 0
                if now != seen[-1]:
                    seen.append(now)
        s.h.close()
        old, new, lost = parts(seen[0]), parts(seen[-1]), []

        def fine(got):
            if not got or not old or not new or got[3] != old[3] or got[2] not in (old[2], new[2]):
                return False
            if big:
                return got[0] in (old[0], new[0])
            ram = [(x[1] or x[0] or b"")[1:0x200] for x in (got, old, new)]      # in the live copy, or else packed
            return len(ram[0]) == 0x1FF and ram[0] in ram[1:]                   # (its counter is one more)
        for n in sorted(set(int(i * (len(seen) - 2) / 9) + 1 for i in range(10))) if len(seen) > 2 else ():
            open(cut, "wb").write(seen[n])
            h = Harness(gba, save=cut, sram_kb=kb); h.frames(40); got = parts(image(h, kb)); h.close()
            if not fine(got) or not fine(parts(seen[n])):       # as Satoru has it then, and satorusave.py before that
                lost.append(n)
        res[case] = dict(moments=len(seen) - 1, lost=lost, ok=len(seen) > 3 and not lost)
    res["ok"] = all(r["ok"] for r in res.values())
    return res


def run_load_no_room(emu, elf, logo, out):
    """A state is loaded whose cart RAM packs badly (6000 random bytes), and the list of saves has only 60 bytes free: its
    cart RAM does not fit in place of the game's save. The delete menu comes. "left": the state is not loaded, which is
    said; the game goes on as it was, and what it saves next is there after switching off. "room made": it is loaded. And
    switched off at any moment in between there is the whole save of the game, or the whole one of the state (with 8KB
    the state's went over the live copy without a packed one: half of each). An 8KB game, a 32KB game whose cart RAM
    is packed; "menu": an 8KB game's state from the Load menu while another 8KB game runs. "32KB live": a 32KB game's
    live cart RAM, newer than its packed one, which is loaded without a question: the live copy gives its room free, but
    only when it is packed (what the game had saved since its last packing was gone for up to 130 ms). "both": the moments
    at which the state's cart RAM is packed already and the live copy still counts: the game's save is there then. "empty
    card, bigger" and "smaller": nothing else in GBA SRAM, and all that the game saved is live, its packed cart RAM is as at
    the first start: that one counted meanwhile, and the save was gone (Pokemon Red, 14KB of a state's do not pack)."""
    os.makedirs(out, exist_ok=True)
    sy, res, rnd = symbols(elf), {}, random.Random(5)
    rom, rom2, gba, sav, cut = (os.path.join(out, "l." + e) for e in ("gb", "2.gb", "gba", "sav", "cut"))
    DOWN, UP, RIGHT = 0x80, 0x40, 0x10

    def image(h, kb):
        return bytes(h.read(0xE000000, kb * 1024))

    def battery(data, size):
        """(cart RAM: the live copy, or else the packed one; the others' entries) or None"""
        try:
            sv = satorusave.SatoruSave(data)
            key = [e.checksum for e in sv.entries if e.title == "SAVETEST" and e.type == satorusave.SRAMSAVE]
            live = sv.live()
            ram = live[1] if live and live[0] == key[0] else [e for e in sv.entries if e.type == satorusave.SRAMSAVE and e.checksum == key[0]][0].cart_ram()
            return ram[:size], [bytes(e.raw) for e in sv.entries if e.title in ("OTHER", "SAVETEST2") and e.type != satorusave.SRAMSAVE]
        except (SystemExit, ValueError, IndexError):
            return None

    def packed_ahead(data, size, end):
        """The packed cart RAM is the state's already, and the live copy the game's, which counts"""
        try:
            sv = satorusave.SatoruSave(data)
            mine = [e for e in sv.entries if e.title == "SAVETEST" and e.type == satorusave.SRAMSAVE][0]
            live = sv.live()
            return bool(live and live[0] == mine.checksum and end and mine.cart_ram()[:size] == end[0] != live[1][:size])
        except (SystemExit, ValueError, IndexError):
            return False

    for name, kind, kb, size in (("8KB, 32", "mbc2", 32, 0x2000), ("8KB, 64", "mbc2", 64, 0x2000), ("32KB, 32", "mbc5_32k_close", 32, 0x8000),
                                 ("32KB, 64", "mbc5_32k_close", 64, 0x8000), ("menu", "mbc2", 64, 0x2000), ("32KB live", "mbc5_32k", 64, 0x8000),
                                 ("32KB live, room", "mbc5_32k", 64, 0x8000), ("32KB live, empty card, bigger", "mbc5_32k", 64, 0x8000),
                                 ("32KB live, empty card, smaller", "mbc5_32k", 64, 0x8000)):
        for case in ("loaded",) if name.startswith("32KB live") else ("left", "room made"):
            build_rom(rom, logo, kind)
            build_rom(rom2, logo, "mbc2", b"SAVETEST2")
            open(gba, "wb").write(open(emu, "rb").read() + open(rom, "rb").read())
            if os.path.exists(sav):
                os.remove(sav)
            at, live = sy["XGB_SRAM"], 0xE000000 + (0x6000 if kb == 32 else 0xE000 if size == 0x2000 else 0x8000)

            empty = "empty" in name
            count = 15000 if empty else 6000           # (from 15970 on the state and its save do not go into 32KB: not saved)
            datas = [rnd.randbytes(count), bytes(count)][::-1 if name.endswith("smaller") else 1]      # the state's, the game's

            def fill(s, data):                         # as the game's writes: its live copy too, which a quick save has to leave alone
                for i in range(0, count, 100):
                    s.h.write(at + 0x100 + i, data[i:i + 100])
                    if kind != "mbc5_32k_close":
                        s.h.write(live + 0x100 + i, data[i:i + 100])
            s = Session(gba, elf, sav, kb); s.report(); s.report()
            fill(s, datas[0]); s.hotkey(KEY_SELECT)
            fill(s, datas[1]); s.press_a()
            if not empty:
                s.menu()
            s.close()
            sv = satorusave.SatoruSave(open(sav, "rb").read())
            for n in range(2):
                raw = bytearray(rnd.randbytes(700))
                struct.pack_into("<HHIII", raw, 0, len(raw), satorusave.STATESAVE, 0, 0, 0x22222222 + n)
                raw[16:48] = b"OTHER".ljust(32, b"\0")
                sv.entries.append(satorusave.Entry(bytes(raw)))
            sv.settle()
            sv.config().set_owner(0, 0)
            menu = name == "menu"
            if menu:                                   # the other game first in the list; the state is the only one it can pick
                open(gba, "wb").write(open(emu, "rb").read() + open(rom2, "rb").read() + open(rom, "rb").read())
            if not empty:                              # (the quick save has seen to it that the state and the game's fit)
                fill_up(sv, 64 + (0x900 if menu else 0x7000 if name == "32KB live" else 0x9000 if case == "loaded" else 0))
                                                       # (live: up to 4KB below it, or room for the state's beside the game's)
                open(sav, "wb").write(sv.write().ljust(kb * 1024, b"\0"))
            s = Session(gba, elf, sav, kb)
            if menu:
                s.h.frames(120); s.press(KEY_A, after=200)
                s.report()
                running = s.press_a()
                s.h.frames(60); s.h.cmd("keys %x" % KEY_L); s.h.frames(4); s.press(KEY_MENU, after=90)
                s.press(RIGHT); s.press(KEY_A, after=60)
                key = KEY_A
            else:
                s.report()
                running = s.press_a()                  # newer than what is packed, if it is live
                s.quick_keys_on(); s.h.frames(120); s.h.cmd("keys %x" % KEY_R); s.h.frames(4)
                key = KEY_R | KEY_START
            seen = [image(s.h, kb)]

            def watch(frames, seen=seen, s=s, kb=kb):  # each time something changes in GBA SRAM
                end = s.h.frame() + frames
                while s.h.frame() < end:
                    s.h.step(1000); now = image(s.h, kb)
                    if now != seen[-1]:
                        seen.append(now)
                        end = max(end, s.h.frame() + 30)
            s.h.cmd("keys %x" % key); s.h.answer(sy); s.h.until(sy["loadstate2"] & ~1, 60); s.h.cmd("keys 0")
            watch(20); s.h.frames(300)
            shown = [on_screen(s)]
            if case == "room made":
                for _ in range(1 + menu):              # the last one: the filler (behind it the running game's own)
                    s.press(UP, after=30)
                s.press(KEY_SELECT, after=60)
            if case != "loaded":
                s.h.cmd("keys %x" % KEY_B); s.h.frames(6); s.h.cmd("keys 0")
                watch(60); s.h.frames(240)
            shown.append(on_screen(s))
            if shown[-1] == "kept":
                s.press(DOWN, after=20); s.press(KEY_A, after=120)
            shown.append(on_screen(s))
            if menu:
                s.press(KEY_B, after=60); s.press(KEY_B, after=120)
            seen.append(image(s.h, kb))
            after = s.press_a()
            s.h.frames(600); s.close()
            old, end, lost = battery(seen[0], size), battery(seen[-1], size), []
            both = [n for n in range(len(seen)) if packed_ahead(seen[n], size, end)]     # the state's is in, the live copy still counts
            for n in sorted(set(int(i * (len(seen) - 1) / 24) for i in range(25)) | set(both[:1] + both[-1:])):
                open(cut, "wb").write(seen[n])
                h = Harness(gba, save=cut, sram_kb=kb); h.frames(40); got = battery(image(h, kb), size); h.close()
                here = battery(seen[n], size)
                if not got or not here or got[0] not in (old[0], end[0]) or here[0] not in (old[0], end[0]) or got[1] != old[1] \
                        or (n in both and got[0] != old[0]):
                    lost.append(n)
            last = battery(open(sav, "rb").read(), size)
            if case == "left":
                ok = shown == ["ask", "kept", None] and end == old and after == running + 1 and (menu or last[0][0x6000 if size == 0x8000 else 0] & 15 == after)
            else:
                ok = shown == ["ask" if case == "room made" else None, None, None] and after == 2 and end[0] != old[0] and end[0][0x100:0x100 + count] == datas[0]
            res["%s, %s" % (name, case)] = dict(shown=shown, running=running, after=after, moments=len(seen), both=len(both), lost=lost,
                                                      ok=bool(ok) and not lost and bool(both) == (case != "left" and (name.startswith("8KB") or name.endswith(("room", "smaller", "bigger")))))
    res["ok"] = all(r["ok"] for r in res.values())
    return res


def run_load_other(emu, elf, logo, out):
    """An 8KB game runs, its live cart RAM does not go into its entry any more, and the list is full. In the Load menu a state
    of another game is picked: first the running game's cart RAM has to be packed. The delete menu comes, and it can be
    left: the state is not loaded, the game goes on, and what it saved is there at the next start. (The menu came again and
    again until there was room.)"""
    os.makedirs(out, exist_ok=True)
    sy, rnd = symbols(elf), random.Random(11)
    gba, sav = os.path.join(out, "o.gba"), os.path.join(out, "o.sav")
    roms = []
    for title in (b"GAME A", b"GAME B"):
        rom = os.path.join(out, title.decode()[-1] + ".gb"); build_rom(rom, logo, "mbc2", title); roms.append(open(rom, "rb").read())
    if os.path.exists(sav):
        os.remove(sav)
    for rom in roms[::-1]:                                             # GAME B with a state, then GAME A
        open(gba, "wb").write(open(emu, "rb").read() + rom)
        s = Session(gba, elf, sav, 64); s.report(); s.report(); s.press_a()
        if rom is roms[1]:
            s.hotkey(KEY_SELECT)
        s.menu(); s.close()
    sv = satorusave.SatoruSave(open(sav, "rb").read()); sv.settle()
    fill_up(sv, 60)
    open(sav, "wb").write(sv.write().ljust(0x10000, b"\0"))
    open(gba, "wb").write(open(emu, "rb").read() + b"".join(roms))
    s = Session(gba, elf, sav, 64); s.h.frames(120); s.press(KEY_A, after=200); s.report(); running = s.press_a()
    data = rnd.randbytes(1280)
    for i in range(0, 1280, 128):
        s.h.write(sy["XGB_SRAM"] + 0x100 + i, data[i:i + 128]); s.h.write(0xE00E100 + i, data[i:i + 128])
    states = lambda: [e.title for e in satorusave.SatoruSave(bytes(s.h.read(0xE000000, 0x10000))).entries if e.type == satorusave.STATESAVE]
    before = states()
    cheat = b"\x01\0\0\0" + bytes((0x01, 0x5A, 0x00, 0xC7))         # and a cheat is on in it: it stays
    s.h.write(sy["CHEAT_STATE"], cheat)
    s.h.cmd("keys %x" % KEY_L); s.h.frames(4); s.press(KEY_MENU, after=250)
    shown = [on_screen(s)]                                             # the menu packs it: no room
    s.press(KEY_B, after=200); shown.append(on_screen(s))
    s.press(0x010); s.press(KEY_A, after=60); s.press(KEY_A, after=300)
    shown.append(on_screen(s))                                         # the state: no room
    s.press(KEY_B, after=200); shown.append(on_screen(s))
    s.press(0x080, after=20); s.press(KEY_A, after=120); shown.append(on_screen(s))
    s.press(KEY_B, after=60); s.press(KEY_B, after=120)
    after = s.press_a(); kept = states() == before and s.h.read(sy["CHEAT_STATE"], 1) + s.h.read(sy["CHEAT_STATE"] + 4, 4) == cheat[:1] + cheat[4:]
    s.h.frames(60); s.close()
    sv = satorusave.SatoruSave(open(sav, "rb").read())                 # it still is the live copy, and that counts at the next start
    owner, live = sv.live() or (0, b"")
    mine = owner == satorusave.rom_checksum(roms[0]) and live[0x100:0x600] == data and live[0] & 15 == after
    res = dict(shown=shown, running=running, after=after, states=kept, kept=mine)
    res["ok"] = shown == ["ask", None, "ask", "kept", None] and after == running + 1 and kept and mine
    return dict(ok=res["ok"], left=res)


def cheat_table(roms, codes):
    """A table of cheats as it stands in front of the first ROM (cheats.c): one cheat of one code for each ROM."""
    games = []
    for rom, code in zip(roms, codes):
        key = rom[0x14E] | rom[0x14F] << 8 | rom[0x14D] << 16 | (sum(rom[0x134:0x144]) & 0xFF) << 24
        games.append((key, sum(rom[:0x4000]) & 0xFFFF, code))
    games.sort()
    at = 24 + 12 * len(games)
    index, body = b"", b""
    for key, total, code in games:
        index += struct.pack("<IIHH", key, at + len(body), total, 0)
        body += struct.pack("<HB", 1, 1) + struct.pack("<I", at + len(games) * 12)[:3] + code + bytes(2)
    t = index + body + b"TEST"
    t += bytes(-len(t) % 4)
    return b"SATORU-CHEATS-3\0" + struct.pack("<II", len(t) + 32, len(games)) + t + struct.pack("<I", len(t) + 32) + b"SCHT"


def run_load_cheats(emu, elf, logo, out):
    """A cheat is on in GAME A, another one in GAME B. In the list GAME A runs, and in the Load menu a state of GAME B is
    picked: that game's cheat is on then, and GAME A's does not write to it any more. (It went on, once a frame, into the
    other game's RAM and cart RAM, and the menu could not switch it off.)"""
    os.makedirs(out, exist_ok=True)
    sy = symbols(elf)
    gba, sav = os.path.join(out, "c.gba"), os.path.join(out, "c.sav")
    roms, codes = [], (bytes((0x01, 0x5A, 0x10, 0xC7)), bytes((0x01, 0xA5, 0x20, 0xC7)))      # $C710 = $5A, $C720 = $A5
    for title in (b"GAME A", b"GAME B"):
        rom = os.path.join(out, title.decode()[-1] + ".gb"); build_rom(rom, logo, "mbc5_32k", title); roms.append(open(rom, "rb").read())
    if os.path.exists(sav):
        os.remove(sav)
    table = cheat_table(roms, codes)

    def on(s):
        c = s.h.read(sy["CHEAT_STATE"], 68)
        return [bytes(c[4 + 4 * i:8 + 4 * i]).hex() for i in range(c[0])]

    def written(s):
        for a in (0x710, 0x720):
            s.h.write(sy["XGB_RAM"] + a, b"\0")
        s.h.frames(8)
        return [s.h.read(sy["XGB_RAM"] + a, 1)[0] for a in (0x710, 0x720)]
    res = {}
    for i in (1, 0):
        open(gba, "wb").write(open(emu, "rb").read() + table + roms[i])
        s = Session(gba, elf, sav, 64); s.report(); s.report(); s.press_a()
        s.h.cmd("keys %x" % KEY_L); s.h.frames(4); s.press(KEY_MENU, after=90)
        for k in range(10):
            s.press(0x010, after=8)
        s.press(KEY_A, after=110); s.press(KEY_A, after=20); s.press(KEY_B, after=200); s.press(KEY_B, after=120)
        res["GAME " + "AB"[i]] = [on(s), written(s)]
        if i:
            s.hotkey(KEY_SELECT)
        s.menu(); s.close()
    open(gba, "wb").write(open(emu, "rb").read() + table + b"".join(roms))
    s = Session(gba, elf, sav, 64); s.h.frames(120); s.press(KEY_A, after=400)
    res["list, GAME A"] = [on(s), written(s)]
    s.h.cmd("keys %x" % KEY_L); s.h.frames(4); s.press(KEY_MENU, after=250)
    s.press(0x010); s.press(KEY_A, after=60); s.press(KEY_A, after=300); s.press(KEY_B, after=120); s.press(KEY_B, after=120)
    res["loaded, GAME B"] = [on(s), written(s)]
    s.menu()
    res["and later"] = [on(s), written(s)]
    s.close()
    a, b = codes[0].hex(), codes[1].hex()
    want = {"GAME A": [[a], [0x5A, 0]], "GAME B": [[b], [0, 0xA5]], "list, GAME A": [[a], [0x5A, 0]],
            "loaded, GAME B": [[b], [0, 0xA5]], "and later": [[b], [0, 0xA5]]}
    return dict(ok=res == want, **res)


def run_cheats(emu, elf, logo, out):
    """A game without a battery, whose bank 1 returns 9 and whose first bank writes 7 to $C710, and cheats switched on and off
    in the menu. "state": a Game Genie code makes 5 of the 9, also after a state of the game is loaded, and the bank's other
    bytes are right (the state was unpacked over its copy, and 47 games stood still or ran wild). "same byte", in both banks: a second code for the same byte takes the place
    of the first, and with that one off the byte is the game's again. "shared": two cheats have a code in common; one
    switched off leaves the other as it was."""
    os.makedirs(out, exist_ok=True)
    sy = symbols(elf)
    rom, gba, sav = (os.path.join(out, "g." + e) for e in ("gb", "gba", "sav"))
    build_rom(rom, logo, "mbc5_32k")
    data = bytearray(open(rom, "rb").read())
    code = bytes((0xF3, 0x31, 0xFE, 0xFF, 0x3E, 0x01, 0xEA, 0x00, 0x20,          # di / sp / bank 1
                  0xCD, 0x00, 0x40, 0x57, 0x40,                                   # call $4000 / ld d,a / ld b,b: the report
                  0x3E, 0x07, 0xEA, 0x10, 0xC7,                                   # 7 to $C710
                  0xF0, 0x44, 0xFE, 0x90, 0x20, 0xFA, 0xF0, 0x44, 0xFE, 0x90, 0x28, 0xFA, 0x18, 0xE4))      # a frame / again
    data[0x150:0x150 + len(code)] = code
    data[0x4000:0x8000] = bytes((0x3E, 0x09, 0xC9)) + random.Random(4).randbytes(0x3FFD)                # ld a,9 / ret
    data[0x143], data[0x147], data[0x149] = 0xC0, 0x19, 0                        # GBC: a state of 48 KB
    data[0x14D] = -(sum(data[0x134:0x14D]) + 25) & 0xFF

    def genie(value, was, address):
        return struct.pack("<BBHBBH", 0x60, value, address, 0x62, was, address)

    def ram(*what):
        return b"".join(struct.pack("<BBH", 1, v, a) for a, v in what)
    cheats = (genie(5, 9, 0x4001), genie(2, 9, 0x4001), genie(8, 7, 0x15F), genie(3, 7, 0x15F),
              ram((0xC720, 0x11), (0xC721, 0x22)), ram((0xC721, 0x22), (0xC722, 0x33)))
    key = data[0x14E] | data[0x14F] << 8 | data[0x14D] << 16 | (sum(data[0x134:0x144]) & 0xFF) << 24
    body = b"".join(struct.pack("<I", len(c) // 4 | (36 + 2 + sum(4 + len(d) for d in cheats) + 3 * i) << 8) + c
                    for i, c in enumerate(cheats))
    t = struct.pack("<IIHHH", key, 36, sum(data[:0x4000]) & 0xFFFF, 0, len(cheats)) + body
    t += b"".join(b"C%d\0" % i for i in range(len(cheats)))
    t += bytes(-len(t) % 4)
    table = b"SATORU-CHEATS-3\0" + struct.pack("<II", len(t) + 32, 1) + t + struct.pack("<I", len(t) + 32) + b"SCHT"
    open(gba, "wb").write(open(emu, "rb").read() + table + data)
    if os.path.exists(sav):
        os.remove(sav)
    s = Session(gba, elf, sav, 64); s.report(); s.h.frames(60)

    def switch(*rows):                                                            # in the menu, as the player does it
        s.h.cmd("keys %x" % KEY_L); s.h.frames(4); s.press(KEY_MENU, after=90)
        for k in range(10):
            s.press(0x010, after=8)
        s.press(KEY_A, after=110)
        for r in rows:
            for k in range(r):
                s.press(0x080, after=8)
            s.press(KEY_A, after=20)
            for k in range(r):
                s.press(0x040, after=8)
        s.press(KEY_B, after=200); s.press(KEY_B, after=120)

    def now():
        s.last = None
        value = s.report(30)
        c = s.h.read(sy["CHEAT_STATE"], 68)
        return [value, s.h.read(sy["XGB_RAM"] + 0x710, 1)[0], bytes(c[4:4 + 4 * c[0]]).hex()]

    def wrong():                                                                  # bytes of bank 1 as the game sees it, with a 5
        at = struct.unpack("<I", bytes(s.h.read(sy["g_memmap_tbl"] + 16, 4)))[0] + 0x4000
        bank = b"".join(bytes(s.h.read(at + i, 512)) for i in range(0, 0x4000, 512))
        return sum(x != y for x, y in zip(bank, b"\x3E\x05" + data[0x4002:0x8000]))
    res = {"start": now()}
    switch(0); one = now() + [wrong()]
    s.h.write(sy["XGB_RAM"] + 0x730, bytes((0x77,)))                              # (to see that it was loaded)
    s.h.frames(4); s.hotkey(KEY_SELECT); s.h.frames(200)
    s.h.write(sy["XGB_RAM"] + 0x730, bytes(1))
    s.hotkey(KEY_START); s.h.frames(120)
    res["state"] = [one, now() + [wrong()], s.h.read(sy["XGB_RAM"] + 0x730, 1)[0]]
    switch(1); two = now(); switch(1)
    res["same byte"] = [two, now()]
    switch(2); two = [now()]; switch(3); two.append(now()); switch(3)
    res["same byte, first bank"] = two + [now()]
    switch(4, 5); two = [now()]; switch(4); two.append(now()); switch(5)
    res["shared"] = two + [now()]
    s.close()
    h = [c.hex() for c in cheats]
    want = {"start": [9, 7, ""], "state": [[5, 7, h[0], 0]] * 2 + [0x77], "same byte": [[2, 7, h[1]], [9, 7, ""]],
            "same byte, first bank": [[9, 8, h[2]], [9, 3, h[3]], [9, 7, ""]], "shared": [[9, 7, h[4] + h[5]], [9, 7, h[5]], [9, 7, ""]]}
    return dict(ok=res == want, **res)


def run_load_never(emu, elf, logo, out):
    """32KB game on 32KB of GBA SRAM: a state is loaded whose cart RAM does not pack, and there is no room to keep it. "9000",
    bytes: with another save deleted there is. The state itself is in the list, and SELECT does nothing on it (it was
    deleted, "We now have enough space" came, and the game went on without a word: it was lost, and nothing was loaded).
    "13500": the state and its cart RAM do not go into the list together, whatever is deleted. That is said at once,
    without the delete menu, and all saves stay as they are."""
    os.makedirs(out, exist_ok=True)
    rom, gba, sav = (os.path.join(out, "v." + e) for e in ("gb", "gba", "sav"))
    res, rnd = {}, random.Random(9)
    build_rom(rom, logo, "mbc5_32k_close")
    open(gba, "wb").write(open(emu, "rb").read() + open(rom, "rb").read())

    def fill(s, data):
        for i in range(0, len(data), 100):
            s.h.write(s.elf_symbols["XGB_SRAM"] + 0x100 + i, data[i:i + 100])
    for size in (9000, 13500):
        data = rnd.randbytes(size)
        for kb in (64, 32):                                            # the state comes from a cart with more room
            if os.path.exists(sav):
                os.remove(sav)
            s = Session(gba, elf, sav, kb); s.report(); s.report()
            if kb == 64:
                fill(s, data); s.hotkey(KEY_SELECT)
            s.press_a(); s.menu(); s.close()
            sv = satorusave.SatoruSave(open(sav, "rb").read())
            if kb == 64:
                state = [e for e in sv.entries if e.type == satorusave.STATESAVE][0]
        sv.entries.append(state)
        raw = bytearray(rnd.randbytes(700))
        struct.pack_into("<HHIII", raw, 0, len(raw), satorusave.STATESAVE, 0, 0, 0x22222222)
        raw[16:48] = b"OTHER".ljust(32, b"\0")
        sv.entries.append(satorusave.Entry(bytes(raw)))
        fill_up(sv, 64)
        open(sav, "wb").write(sv.write().ljust(0x8000, b"\0"))
        types = [e.type for e in sv.entries if e.type != satorusave.CONFIGSAVE]
        s = Session(gba, elf, sav, 32); s.report(); s.quick_keys_on(); s.h.frames(120)
        image = lambda: bytes(s.h.read(0xE000000, 0x6000))
        ram = lambda: b"".join(bytes(s.h.read(s.elf_symbols["XGB_SRAM"] + 0x100 + i, 100)) for i in range(0, size, 100))
        before, was = image(), ram()
        s.h.cmd("keys %x" % KEY_R); s.h.frames(4); s.h.cmd("keys %x" % (KEY_R | KEY_START)); s.h.frames(6); s.h.cmd("keys 0")
        s.h.frames(400)
        shown, same = [on_screen(s)], []
        if shown[0] == "ask":
            for _ in range(types.index(satorusave.STATESAVE)):
                s.press(0x080, after=30)
            s.press(KEY_SELECT, after=60)                              # the state itself: not deleted
            same.append(image() == before); shown.append(on_screen(s))
            for _ in range(len(types) - 1 - types.index(satorusave.STATESAVE)):
                s.press(0x080, after=30)
            s.press(KEY_SELECT, after=60)                              # the last one: the filler
            s.press(KEY_B, after=400)
        else:
            same.append(image() == before)
            s.press(KEY_A, after=120)                                  # "Go on without loading", the only line
        shown.append(on_screen(s))
        same.append(image() == before)
        got = ram()
        s.close()
        states = [e for e in satorusave.SatoruSave(open(sav, "rb").read()).entries if e.type == satorusave.STATESAVE and e.title == "SAVETEST"]
        res[str(size)] = dict(shown=shown, same=same, loaded=got == data, ok=len(states) == 1 and (
            shown == ["ask", "ask", None] and same == [True, False] and got == data if size == 9000 else
            shown == ["kept", None] and same == [True, True] and got == was != data))
    res["ok"] = all(r["ok"] for r in res.values())
    return res


def run_too_different(emu, elf, logo, out):
    """32KB game on 32KB of GBA SRAM, 12KB of its cart RAM do not pack, and the list is full: all of it is different at
    once, and there is no room for a copy of the new entry, nor for the difference. It is not written then, for the old
    save would not be whole meanwhile: the delete menu comes, and says how much it wants. "room made": saved. "left":
    the game is told not to be saved, and the old save is there at the next start."""
    os.makedirs(out, exist_ok=True)
    rom, gba, sav = (os.path.join(out, "t." + e) for e in ("gb", "gba", "sav"))
    build_rom(rom, logo, "mbc5_32k_close")
    open(gba, "wb").write(open(emu, "rb").read() + open(rom, "rb").read())
    res, rnd = {}, random.Random(4)

    def fill(s):
        for i in range(0, 12000, 100):
            s.h.write(s.elf_symbols["XGB_SRAM"] + 0x100 + i, rnd.randbytes(100))
    for case in ("room made", "left"):
        if os.path.exists(sav):
            os.remove(sav)
        s = Session(gba, elf, sav, 32); s.report(); s.report(); fill(s); s.press_a(); s.menu(); s.close()
        sv = satorusave.SatoruSave(open(sav, "rb").read())
        old = last_entry(open(sav, "rb").read())
        for n in range(3):
            raw = bytearray(1500)
            struct.pack_into("<HHIII", raw, 0, len(raw), satorusave.STATESAVE, 0, 0, 0x11111111 + n)
            raw[16:22] = b"FILLER"
            sv.entries.append(satorusave.Entry(bytes(raw)))
        fill_up(sv)
        open(sav, "wb").write(sv.write())
        s = Session(gba, elf, sav, 32); s.report(); s.h.frames(1900); fill(s)
        s.h.cmd("keys %x" % KEY_A); s.h.frames(6); s.h.cmd("keys 0"); s.h.frames(300)
        shown = [on_screen(s)]
        whole = last_entry(b"".join(bytes(s.h.read(0xE000000 + i, 512)) for i in range(0, 0x8000, 512))) == old
        import namestest
        want = [int(t.split("free up")[1].split()[0]) for _, t, _ in namestest.rows(s.h, -11, 31) if "free up" in t]
        if case == "room made":
            s.press(0x080, after=60)                                    # not its own cart RAM: a FILLER
            for _ in range(4):
                if any("free up" in t for _, t, _ in namestest.rows(s.h, -11, 31)):
                    s.press(KEY_SELECT, after=60)
        s.press(KEY_B, after=300)
        shown.append(on_screen(s))
        if case == "left":
            s.press(0x080, after=20); s.press(KEY_A, after=120)
        at = s.elf_symbols["XGB_SRAM"]
        new = b"".join(bytes(s.h.read(at + i, 512)) for i in range(0, 0x8000, 512))
        s.close()
        there = last_entry(open(sav, "rb").read())
        res[case] = dict(shown=shown, whole=whole, wants=want, ok=shown[0] == "ask" and whole and bool(want) and want[0] > 0 and (
            shown[1] is None and there == new if case == "room made" else shown[1] == "said" and there == old))
    res["ok"] = all(r["ok"] for r in res.values())
    return res


def run_enough_space(emu, elf, logo, out):
    """32KB game on 32KB of GBA SRAM, 5KB free. Its entry is small, and then 10KB that do not pack are saved. The delete
    menu asks for no more than the entry grows by, nothing is written before that, and with a state of 6800 bytes deleted
    ("enough space") the game is saved (the old entry was made bigger first, and then there was no room for the rest: "NOT
    saved"). "same": an entry packed by satorusave.py, and no room: Satoru packs the same cart RAM into other bytes, but
    there is nothing to save, and no question."""
    import namestest
    os.makedirs(out, exist_ok=True)
    rom, gba, sav = (os.path.join(out, "e." + e) for e in ("gb", "gba", "sav"))
    build_rom(rom, logo, "mbc5_32k_close")
    open(gba, "wb").write(open(emu, "rb").read() + open(rom, "rb").read())
    res, rnd = {}, random.Random(6)
    image = lambda s: bytes(s.h.read(0xE000000, 0x8000))

    def fill(s, data):
        for i in range(0, len(data), 100):
            s.h.write(s.elf_symbols["XGB_SRAM"] + 0x100 + i, data[i:i + 100])

    def wants(s):
        return [int(t.split("free up")[1].split()[0]) for _, t, _ in namestest.rows(s.h, -11, 31) if "free up" in t]
    for case in ("small entry", "same"):
        if os.path.exists(sav):
            os.remove(sav)
        s = Session(gba, elf, sav, 32); s.report(); s.report()
        if case == "same":                                             # (many short pieces come again: each packer finds others)
            data = bytearray(rnd.randbytes(64))
            while len(data) < 22000:
                k = rnd.randrange(max(0, len(data) - 6000), len(data) - 12)
                data += rnd.randbytes(rnd.randrange(1, 5)) + data[k:k + rnd.randrange(3, 12)]
            fill(s, data)
        s.press_a(); s.menu(); s.close()
        sv = satorusave.SatoruSave(open(sav, "rb").read())
        mine = [e for e in sv.entries if e.type == satorusave.SRAMSAVE][0]
        if case == "same":
            sv.entries[sv.entries.index(mine)] = satorusave.make_sram_entry(mine.cart_ram(), mine.checksum, None, mine, None)
            fill_up(sv, 24)
        else:
            for n, size in enumerate((6800, sv.save_start - 12 - sum(e.size for e in sv.entries) - 6800 - 5000 & ~3)):
                raw = bytearray(rnd.randbytes(size))
                struct.pack_into("<HHIII", raw, 0, size, satorusave.STATESAVE, 0, 0, 0x33333333 + n)
                raw[16:48] = b"OTHER%d".ljust(33, b"\0")[:32]
                sv.entries.append(satorusave.Entry(bytes(raw)))
        open(sav, "wb").write(sv.write().ljust(0x8000, b"\0"))
        old = last_entry(open(sav, "rb").read())
        s = Session(gba, elf, sav, 32); s.report(); s.h.frames(1900)
        before = image(s)
        if case == "same":                                             # A writes the counter that was there
            count = s.elf_symbols["XGB_SRAM"] + 0x6000
            s.h.write(count, bytes([bytes(s.h.read(count, 1))[0] - 1]))
            s.h.cmd("keys %x" % KEY_A); s.h.frames(6); s.h.cmd("keys 0"); s.h.frames(300)
            shown, kept = on_screen(s), last_entry(image(s)) == old
            s.close()
            res[case] = dict(shown=shown, kept=kept, ok=shown is None and kept)
            continue
        fill(s, rnd.randbytes(10000))
        s.h.cmd("keys %x" % KEY_A); s.h.frames(6); s.h.cmd("keys 0"); s.h.frames(300)
        shown, want, kept = [on_screen(s)], wants(s), image(s)[:0x6000] == before[:0x6000]
        s.press(0x080, after=40)                                       # the state of 6800 bytes, behind its own entry
        s.press(KEY_SELECT, after=60)
        shown.append(bool(wants(s)))
        s.press(KEY_B, after=300)
        shown.append(on_screen(s))
        at = s.elf_symbols["XGB_SRAM"]
        new = b"".join(bytes(s.h.read(at + i, 512)) for i in range(0, 0x8000, 512))
        s.close()
        least = 48 + 10000 - mine.size - 5000                          # (the new entry has these bytes and a few more)
        res[case] = dict(shown=shown, wants=want, least=least, kept=kept, ok=shown == ["ask", False, None] and kept and want
                         and least < want[0] < least + 200 and last_entry(open(sav, "rb").read()) == new)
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


def run_sgb_state(emu, elf, logo, out):
    os.makedirs(out, exist_ok=True)
    rom = os.path.join(out, "sgb.gb")
    build_rom(rom, logo, "mbc2", sgb=True)
    gba = rom[:-3] + ".gba"
    open(gba, "wb").write(open(emu, "rb").read() + open(rom, "rb").read())
    sav = os.path.join(out, "sgb.sav")
    if os.path.exists(sav):
        os.remove(sav)
    rnd = random.Random(1)
    # palettes (colour 0 shared, as the packets leave it), attributes, mask 0, and files LZO can't pack
    pal = b"".join(struct.pack("<4H", 0x1234, *(rnd.randrange(0x8000) for _ in range(3))) for _ in range(4))
    attr = bytes((x // 5 + y) & 3 for y in range(18) for x in range(20))
    files = rnd.randbytes(8192)
    # the border as sgb.s has it in VRAM: tiles from 16 on, not in the middle; tiles 240-255 are in no map entry
    n = itertools.count()
    cells = [0 if 5 <= y < 23 and 6 <= x < 26 else 16 + next(n) % 240 | 0x1000 for y in range(28) for x in range(32)]
    border = ((0x600C200, rnd.randbytes(240 * 32)), (0x600E800, struct.pack("<896H", *cells)),
              (0x600EF80, rnd.randbytes(128)))

    def memory(s):
        a = s.elf_symbols
        return ((a["SGB_PALETTE"], pal), (a["SGB_ATTRIBUTES"], attr), (a["SGB_ATFS"], files),
                (a["g_sgb_mask"], b"\0")) + border

    def put(s):
        s.h.frames(60)
        for at, data in memory(s):
            for i in range(0, len(data), 256):
                part = data[i:i + 256]
                if at < 0x6000000:
                    s.h.write(at + i, part)
                else:                                  # VRAM takes no bytes: by DMA 3 from EWRAM not in use then
                    s.h.write(0x2010000, part)
                    s.h.write(0x40000D4, struct.pack("<IIHH", 0x2010000, at + i, len(part) // 2, 0x8000))
                    s.h.step(8)
        s.h.write(s.elf_symbols["ui_border_visible"], b"\2")

    def entries():
        return [e for e in satorusave.SatoruSave(open(sav, "rb").read()).entries if e.type == satorusave.STATESAVE]

    def states():                                      # their sizes; 0: one the header's sizes don't fit
        return [len(e.raw) for e in entries()]
    s = Session(gba, elf, sav, 64); s.report(); put(s); s.hotkey(KEY_SELECT); s.close()
    size = entries()[0].uncompressed if entries() else 0

    def middle(path):                                  # the map in each state: cells filled under the game's screen, others that
        found = []                                     # are not as they were. (0, 0): older versions show the game there, too
        for e in satorusave.SatoruSave(open(path, "rb").read()).entries:
            if e.type == satorusave.STATESAVE:
                raw = bytes(e.raw)
                core, packed = struct.unpack_from("<II", raw, 48)
                data = satorusave.lzo_decompress(raw[56:56 + packed])
                at = data.find(struct.pack("<32H", *cells[:32]), core)
                m = struct.unpack_from("<896H", data, at) if at >= 0 else (1,) * 896
                under = [5 <= k // 32 < 23 and 6 <= k % 32 < 26 for k in range(896)]
                found.append((sum(1 for k in range(896) if under[k] and m[k]),
                              sum(1 for k in range(896) if not under[k] and m[k] != cells[k])))
        return found
    clean = middle(sav)
    again = os.path.join(out, "sgb_again.sav")         # loaded, 2 seconds on, and saved again
    shutil.copy(sav, again)
    s = Session(gba, elf, again, 64); s.report(); s.h.frames(60); s.hotkey(KEY_START); s.h.frames(120); s.hotkey(KEY_SELECT); s.close()
    clean += middle(again)
    s = Session(gba, elf, sav, 64); s.report(); s.h.frames(60)
    s.h.write(s.elf_symbols["g_sgb_mask"], b"\2")      # as while the game blanks the screen
    s.hotkey(KEY_START)
    def border_only(at, data):                         # its map: not the cells under the game's screen, Satoru has
        if at != 0x600E800:                            # their colour 0 there (lcd.s sb_cells)
            return data
        return b"".join(data[i:i + 2] if not (5 <= i // 64 < 23 and 6 <= i // 2 % 32 < 26) else b"" for i in range(0, len(data), 2))
    back = [border_only(at, b"".join(s.h.read(at + i, min(2048, len(data) - i)) for i in range(0, len(data), 2048)))
            == border_only(at, data) for at, data in memory(s)] + [s.h.read(s.elf_symbols["ui_border_visible"], 1) == b"\2"]
    bg = s.h.read(s.elf_symbols["gbc_palette"], 32)    # BGP $FC after the boot ROM: colours 0, 3, 3, 3
    shown = [struct.unpack_from("<4H", bg, 8 * n) == (lambda c: (c[0], c[3], c[3], c[3]))(struct.unpack_from("<4H", pal, 8 * n))
             for n in range(4)]
    maps = s.h.read(s.elf_symbols["XGB_VRAM"] + 0x3800, 20)       # the CGB attributes of BG map row 0
    cells = bytes(b & 7 for b in maps) == attr[:20]
    s.close()

    # the same state as versions up to v1.20 made it, without the SGB data, loaded while the game blanks the screen:
    # the mask must not stay
    save = satorusave.SatoruSave(open(sav, "rb").read())
    for e in save.entries:
        if e.type == satorusave.STATESAVE:
            raw = bytes(e.raw)
            core, packed = struct.unpack_from("<II", raw, 48)
            part = satorusave.lzo_compress(satorusave.lzo_decompress(raw[56:56 + packed])[:core])
            part += bytes(-len(part) % 4)
            raw = raw[:48] + struct.pack("<II", core, len(part)) + part + raw[56 + packed:]
            e.raw = bytearray(struct.pack("<H", len(raw)) + raw[2:])
    old = os.path.join(out, "sgb_old.sav")
    open(old, "wb").write(save.write())
    s = Session(gba, elf, old, 64); s.report(); s.h.frames(60)
    s.h.write(s.elf_symbols["g_sgb_mask"], b"\2"); s.h.write(s.elf_symbols["XGB_RAM"] + 0x1000, b"\x5A")
    s.hotkey(KEY_START)
    unmasked = s.h.read(s.elf_symbols["g_sgb_mask"], 1) == b"\0" and s.h.read(s.elf_symbols["XGB_RAM"] + 0x1000, 1) != b"\x5A"
    s.close()

    # Satoru's own border on the screen: not in the state
    os.remove(sav)
    s = Session(gba, elf, sav, 64); s.report(); put(s)
    a = s.elf_symbols["g_satoru_border"]; s.h.write(a, bytes([s.h.read(a, 1)[0] | 2]))
    s.hotkey(KEY_SELECT); s.close()
    own = states()

    # 64KB GBA SRAM: <NEW> in the Save menu until nothing goes in
    os.remove(sav)
    sizes = []
    for _ in range(8):
        s = Session(gba, elf, sav, 64); s.report(); put(s)
        s.h.cmd("keys %x" % KEY_L); s.h.frames(4); s.press(KEY_MENU, after=90)
        for k in (KEY_A, 0x40, 0x40, KEY_A):           # Save, up past the quick save line to <NEW>
            s.press(k, after=60)
        s.press(KEY_B, after=90); s.press(KEY_B, after=90); s.close()
        sizes.append(states())
    last = sizes[-1]
    return dict(restored=back, palettes=shown, attributes=cells, header=size, own_border=own, no_room=last, old_unmasked=unmasked,
                map_under_screen=clean,
                ok=len(clean) == 2 and not any(map(any, clean)) and unmasked and all(back) and all(shown) and cells and 0 < size < 0x7000 and len(own) == 1 and 8192 < own[0] < 10000
                and len(last) > 2 and last[0] > 16384 and last[-1] < 1000 and last == sorted(last, reverse=True))


def run_full_memory(emu, elf, logo, out):
    os.makedirs(out, exist_ok=True)
    sy, rnd = symbols(elf), random.Random(3)
    colours = b"".join(struct.pack("<4H", 0x1234, *(rnd.randrange(0x8000) for _ in range(3))) for _ in range(4))
    memory = [(sy["SGB_ATFS"], rnd.randbytes(4096)), (sy["SGB_PALS"], rnd.randbytes(4096)), (sy["SGB_PALETTE"], colours),
              (sy["SGB_ATTRIBUTES"], bytes((x // 5 + y) & 3 for y in range(18) for x in range(20)) + rnd.randbytes(112)),
              (sy["GBC_EXRAM"], rnd.randbytes(0x6000))]
    roms = {}
    for name in ("dmg", "sgb", "cgb"):
        rom = os.path.join(out, name + ".gb"); build_rom(rom, logo, "mbc2", b"MEMORY " + name.encode(), sgb=name == "sgb")
        data = bytearray(open(rom, "rb").read())
        if name == "cgb":
            data[0x143] = 0x80
            data[0x14D] = -sum(data[0x134:0x14D]) - 25 & 0xFF
        roms[name] = bytes(data)
        open(rom + "a", "wb").write(open(emu, "rb").read() + roms[name])
    gba = lambda name: os.path.join(out, name + ".gba")
    open(gba("both"), "wb").write(open(emu, "rb").read() + roms["sgb"] + roms["cgb"])
    sav = os.path.join(out, "m.sav")

    def picture(s, full):                              # R+Right: normal, full screen, 4:3, 10:9, normal
        for _ in range(4):
            if (s.h.read(sy["stretchmode"], 1) != b"\0") == bool(full):
                break
            s.h.cmd("keys %x" % KEY_R); s.h.frames(4); s.press(KEY_R | 0x010, after=30)
        s.h.frames(30)
    def put(s):
        for at, data in memory:
            for i in range(0, len(data), 256):
                s.h.write(at + i, data[i:i + 256])
    def differs(s, cgb=False):                         # the parts that are not as they were
        res = []
        for at, data in memory:
            now = b"".join(s.h.read(at + i, min(2048, len(data) - i)) for i in range(0, len(data), 2048))
            if cgb and at == sy["SGB_PALS"]:           # (fullscreen.s FS_HS: two words that it does clear)
                data = data[:8] + bytes(8) + data[16:]
            if now != data:
                n = [i for i in range(len(data)) if now[i] != data[i]]
                res.append("%x %d-%d" % (at, n[0], n[-1]))
        return res
    def start(name, full, game=0):
        s = Session(gba(name), elf, sav, 64); s.h.frames(120)
        if name == "both":
            s.press(0x080, after=30); s.press(KEY_A, after=200)
        s.h.frames(60); picture(s, full)
        return s
    def new():
        if os.path.exists(sav):
            os.remove(sav)

    res = {}
    for name in ("dmg", "sgb", "cgb"):
        new()
        s = start(name, 0); put(s)
        mode = s.h.read(sy["_gbcmode"], 1)[0] * 2 + s.h.read(sy["_sgbmode"], 1)[0]
        picture(s, 1); r = [mode != ("dmg", "sgb", "cgb").index(name), differs(s, name == "cgb")]
        s.menu(); r.append(differs(s, name == "cgb"))
        picture(s, 0); picture(s, 1); r.append(differs(s, name == "cgb")); s.close()
        res[name] = [x for x in r if x]
    for saved, loaded in ((0, 1), (1, 0), (1, 1)):
        new()
        s = start("sgb", saved); put(s); s.hotkey(KEY_SELECT); r = differs(s); s.close()
        s = start("sgb", loaded); s.hotkey(KEY_START); s.h.frames(30)
        res["state, %s to %s" % (("normal", "full")[saved], ("normal", "full")[loaded])] = r + [
            x for x in differs(s) if not x.startswith("%x" % sy["GBC_EXRAM"])]; s.close()
    s = start("both", 1)                               # the CGB game runs; the Load menu, the SGB game's state
    r = [] if s.h.read(sy["_gbcmode"], 1) != b"\0" else ["no CGB game"]
    s.h.cmd("keys %x" % KEY_L); s.h.frames(4); s.press(KEY_MENU, after=250)
    s.press(0x010); s.press(KEY_A, after=60); s.press(KEY_A, after=300); s.press(KEY_B, after=60); s.h.frames(60)
    r += [] if s.h.read(sy["_gbcmode"], 1) + s.h.read(sy["stretchmode"], 1) == b"\0\1" else ["not the SGB game in full screen"]
    res["state, from a CGB game"] = r + [x for x in differs(s) if not x.startswith("%x" % sy["GBC_EXRAM"])]; s.close()
    return dict(ok=not any(res.values()), **res)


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
