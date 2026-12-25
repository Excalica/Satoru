# Originally from MiGoomba by Michele Primavera (https://github.com/michyprima/migoomba).
"""Check how close Satoru's user stack comes to the data below it.

IWRAM is nearly full and .bss ends just below the user stack. Interrupts (the VBlank handler) run in system
mode on top of it. Below .bss's end sits CHR_DECODE (the tile decode table); if the stack reaches it, tiles
decode wrongly until a canary (CANARY2) triggers a rebuild. Until 2026-11-01 the stack overran it by up to
168 bytes, and 24 more bytes of IWRAM broke cpu_instrs.

Every byte added to IWRAM moves .bss's end up, so run this after any change that adds IWRAM code or
data, and after changes to the menus and the save code. It steps every instruction of real workloads and
reports the lowest SP of the program and how deep interrupts go. Both together have to fit: an interrupt
seldom comes at the deepest moment here, but it does on some GBA. The menus, the questions for room and
what a list of ROMs is looked through for have their stack in EWRAM (sram.c menu_stack), and so has the
loading of a state (LOAD_STACK).

usage: stackcheck.py --emu satoru.gba --elf satoru.elf --roms ROMS --out DIR
                     [--game GAME ...] [--min-spare BYTES]
Exit status 1 if the user stack comes within --min-spare bytes (default 32) of the end of .bss, or
the IRQ stack leaves its region.
"""
import argparse, bisect, os, random, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness import Harness, Satoru, symbols, NM


def symbolizer(elf):
    syms = sorted((int(l.split()[0], 16), l.split()[2]) for l in subprocess.run(
        [NM, "-n", elf], capture_output=True, text=True).stdout.splitlines()
        if len(l.split()) == 3 and l.split()[1] in "tTwW")
    addrs = [x[0] for x in syms]
    def name(a):
        i = bisect.bisect_right(addrs, a & ~1) - 1
        return "%s+%x" % (syms[i][1], (a & ~1) - addrs[i]) if i >= 0 else "%08x" % a
    return name
import savetest


class Apart:
    """The deepest SP of the program over all workloads of a line, and how deep interrupts went."""
    main, at, irq = 0xFFFFFFFF, (0, 0), 0

    @classmethod
    def add(cls, h):
        if h.main_sp < cls.main:
            cls.main, cls.at = h.main_sp, h.main_at
        cls.irq = max(cls.irq, h.irq_depth)

    @classmethod
    def take(cls):
        r = cls.main, cls.at, cls.irq
        cls.main, cls.at, cls.irq = 0xFFFFFFFF, (0, 0), 0
        return r


# savetest.py's tests that go through the menus and the save code with little room, or with a list of ROMs
SCENES = (("menus of a list", ("run_menu_names",)), ("SGB state, little room", ("run_sgb_state",)), ("full at the start", ("run_full_at_start",)),
          ("state, other game", ("run_load_other", "run_load_cheats")), ("full, first save", ("run_asked_again", "run_saved_in_time")),
          ("full, more is asked", ("run_too_different", "run_enough_space")))


def run_scene(emu, elf, out, names):
    logo = os.path.join(os.path.dirname(os.path.abspath(__file__)), "roms", "mooneye-test-suite",
                        "emulator-only", "mbc2", "ram.gb")
    best = None
    savetest.Session.stacks = []
    for name in names:
        if not getattr(savetest, name)(emu, elf, logo, os.path.join(out, name))["ok"]:
            sys.exit("stackcheck: savetest.py %s failed" % name)
    for h, (usr, irq) in savetest.Session.stacks:
        Apart.add(h)
        if best is None or usr < best[0]:
            best = (usr, min(irq, best[1]) if best else irq, h.deepest)
    savetest.Session.stacks = None
    return best


def run_rom(emu, elf, rom, gb_frames, out, screen=0):
    """screen 1: full screen (fullscreen.s) with every frame drawn."""
    gba = os.path.join(out, os.path.basename(rom) + ".gba")
    open(gba, "wb").write(open(emu, "rb").read() + open(rom, "rb").read())
    h = Harness(gba)
    h.stepall()
    g = Satoru(h, symbols(elf))
    g.boot()
    if screen:
        h.write(g.s["stretchmode"], bytes([screen]))
        h.write(g.s["fs_rate"], b"\x01")
    g.run_gb_frames(gb_frames, absolute=True, max_gba_frames=gb_frames * 3)
    usr, irq = h.stackstats()
    deepest = h.deepest
    Apart.add(h)
    h.close()
    return usr, irq, deepest


LIST_ROOM = 0x2000 - 32 - 256     # sram.c LIST_STACK: down to store_config's new config


def run_saves(emu, elf, out):
    """Quick save / quick load and a boot that packs saved cart RAM: Satoru's deepest C paths
    (state compression), with 8KB-style cart RAM and with a live 32KB one (64KB GBA SRAM), and a Super
    Game Boy game's, whose state has its colours and border too: that one loaded at 12 places of the frame, for an
    interrupt on top of the deepest one."""
    logo = os.path.join(os.path.dirname(os.path.abspath(__file__)), "roms", "mooneye-test-suite",
                        "emulator-only", "mbc2", "ram.gb")
    best = None
    for name, sram_kb in (("mbc2", 32), ("mbc5_32k", 64), ("sgb", 64)):
        kind = "mbc2" if name == "sgb" else name
        rom = os.path.join(out, "savetest_%s.gb" % name)
        savetest.build_rom(rom, logo, kind, sgb=name == "sgb")
        gba = os.path.join(out, "savetest_%s.gba" % name)
        open(gba, "wb").write(open(emu, "rb").read() + open(rom, "rb").read())
        sav = os.path.join(out, "stack_%s.sav" % name)
        if os.path.exists(sav):
            os.remove(sav)
        s = savetest.Session(gba, elf, sav, sram_kb, stepall=True)
        s.report(); s.report()
        if name == "sgb":                                            # a border of its own, and attributes
            s.h.write(s.elf_symbols["ui_border_visible"], b"\2")
            s.h.write(s.elf_symbols["SGB_ATTRIBUTES"], bytes(range(4)) * 90)
        s.hotkey(savetest.KEY_SELECT)
        s.press_a()
        for i in range(12 if name == "sgb" else 1):
            s.h.step(2500 * i)
            s.hotkey(savetest.KEY_START)
        s.press_a()
        usr, irq = s.h.stackstats()
        Apart.add(s.h)
        deepest, low = s.h.deepest, s.h.ewram_sp
        run_saves.list_stack = int.from_bytes(s.h.read(s.elf_symbols["ewram_start"], 4), "little") + 0x10000 - 32
        s.close()
        s = savetest.Session(gba, elf, sav, sram_kb, stepall=True)   # boot with an existing save: packing/unpacking
        s.report()
        usr2, irq2 = s.h.stackstats()
        Apart.add(s.h)
        low = min(low, s.h.ewram_sp)
        if usr2 < usr:
            deepest = s.h.deepest
        s.close()
        r = (min(usr, usr2), min(irq, irq2), deepest)
        if best is None or r[0] < best[0]:
            best = (r[0], min(r[1], best[1]) if best else r[1], r[2])
        elif r[1] < best[1]:
            best = (best[0], r[1], best[2])
        run_saves.ewram = min(getattr(run_saves, "ewram", 0xFFFFFFFF), low)
    return best


def run_no_room(emu, elf, out):
    """A quick load whose state's cart RAM has no room in GBA SRAM: the delete menu and the question after it, which come
    in the middle of the game, on top of the state load's stack; then loaded. An 8KB game, a 32KB one, and one whose 32KB are
    live and give their room free."""
    logo = os.path.join(os.path.dirname(os.path.abspath(__file__)), "roms", "mooneye-test-suite",
                        "emulator-only", "mbc2", "ram.gb")
    best, rnd = None, random.Random(7)
    rom, gba, sav = (os.path.join(out, "stack_full." + e) for e in ("gb", "gba", "sav"))
    for kind, sram_kb in (("mbc2", 64), ("mbc5_32k_close", 32), ("mbc5_32k", 64)):
        savetest.build_rom(rom, logo, kind)
        open(gba, "wb").write(open(emu, "rb").read() + open(rom, "rb").read())
        if os.path.exists(sav):
            os.remove(sav)
        s = savetest.Session(gba, elf, sav, sram_kb)
        s.report(); s.report()
        live = kind == "mbc5_32k"
        for data in (rnd.randbytes(6000), bytes(6000)):              # the state's does not pack, what the game has does
            for i in range(0, 6000, 100):
                s.h.write(s.elf_symbols["XGB_SRAM"] + 0x100 + i, data[i:i + 100])
                if live:
                    s.h.write(0xE008100 + i, data[i:i + 100])
            if data[0:100] != bytes(100):
                s.hotkey(savetest.KEY_SELECT)
        s.press_a(); s.menu(); s.close()
        sv = savetest.satorusave.SatoruSave(open(sav, "rb").read())
        sv.settle()
        sv.config().set_owner(0, 0)
        savetest.fill_up(sv, 64 + (0x7000 if live else 0))
        open(sav, "wb").write(sv.write().ljust(sram_kb * 1024, b"\0"))
        s = savetest.Session(gba, elf, sav, sram_kb, stepall=True)
        s.report(); s.press_a()
        s.hotkey(savetest.KEY_START); s.h.frames(220)
        shown = [savetest.on_screen(s)]
        if shown[0]:
            s.press(savetest.KEY_B, after=330)                       # left: "The state is NOT loaded!"
            shown.append(savetest.on_screen(s))
            s.press(savetest.KEY_A, after=200)                       # back, and the last entry goes
            s.press(0x040, after=30); s.press(savetest.KEY_SELECT, after=60); s.press(savetest.KEY_B, after=400)
        if s.press_a() != 2 or shown != ([None] if live else ["ask", "kept"]):
            sys.exit("stackcheck: the state was not loaded as expected (%s: %s)" % (kind, shown))
        usr, irq = s.h.stackstats()
        Apart.add(s.h)
        if best is None or usr < best[0]:
            best = (usr, min(irq, best[1]) if best else irq, s.h.deepest)
        s.close()
    return best


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--emu", required=True)
    ap.add_argument("--elf", required=True)
    ap.add_argument("--roms", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--game", action="append", default=[])
    ap.add_argument("--min-spare", type=int, default=32)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    sy = symbols(a.elf)
    bss_end, sp_usr, sp_irq = sy["__bss_end__"], sy["__sp_usr"], sy["__sp_irq"]
    chr_start, chr_end = sy["CHR_DECODE"], sy["CANARY2"]
    print("static: .bss ends %08x, user stack top %08x (%d bytes free), CHR_DECODE %08x-%08x" % (
        bss_end, sp_usr, sp_usr - bss_end, chr_start, chr_end))

    workloads = [("cpu_instrs", lambda: run_rom(a.emu, a.elf, os.path.join(a.roms, "blargg", "cpu_instrs",
                                                                         "cpu_instrs.gb"), 3400, a.out)),
                 ("saves", lambda: run_saves(a.emu, a.elf, a.out)),
                 ("no room for a state", lambda: run_no_room(a.emu, a.elf, a.out))]
    workloads += [(name, lambda tests=tests: run_scene(a.emu, a.elf, a.out, tests)) for name, tests in SCENES]
    for rel in ("cgb-acid2/cgb-acid2.gbc", "scribbltests/fairylake/fairylake.gb"):
        workloads.append(("full screen " + os.path.basename(rel), lambda rel=rel: run_rom(
            a.emu, a.elf, os.path.join(a.roms, *rel.split("/")), 400, a.out, screen=1)))
    workloads += [(os.path.basename(g), lambda g=g: run_rom(a.emu, a.elf, g, 3600, a.out)) for g in a.game]
    workloads += [("full screen " + os.path.basename(g), lambda g=g: run_rom(a.emu, a.elf, g, 1800, a.out, screen=1))
                  for g in a.game]
    ok = True
    worst_usr, worst_irq, depth, worst_main = 0xFFFFFFFF, 0xFFFFFFFF, 0, (0xFFFFFFFF, "")
    sym = symbolizer(a.elf)
    for name, fn in workloads:
        usr, irq, (pc, lr) = fn()
        worst_usr, worst_irq = min(worst_usr, usr), min(worst_irq, irq)
        print("  %-28s user stack %3d bytes deep, %4d above .bss end, %2d CHR_DECODE entries exposed"
              " | IRQ stack %2d deep" % (name, sp_usr - usr, usr - bss_end,
                                        max(0, (chr_end - usr + 3) // 4), sp_irq - irq))
        print("  %-28s deepest at %s (lr %s)" % ("", sym(pc), sym(lr)))
        main_sp, (pc, lr), down = Apart.take()
        depth, worst_main = max(depth, down), min(worst_main, (main_sp, name))
        print("  %-28s without interrupts %4d above .bss end, at %s (lr %s); interrupts %d deep" % (
            "", main_sp - bss_end, sym(pc), sym(lr), down))
        if name == "saves" and run_saves.ewram != 0xFFFFFFFF:
            deep = run_saves.list_stack - run_saves.ewram
            print("  %-28s sram.c LIST_STACK %d bytes deep (%d are free)" % ("", deep, LIST_ROOM))
            ok = 0 <= deep <= LIST_ROOM
    spare = min(worst_usr, worst_main[0] - depth) - bss_end
    print("deepest without interrupts: %s, %d above .bss end; with the deepest interrupt on top %d" % (
        worst_main[1], worst_main[0] - bss_end, worst_main[0] - depth - bss_end))
    problems = [] if ok else ["the stack of the save code in EWRAM runs into its buffers"]
    if spare < a.min_spare:
        problems.append("user stack comes within %d bytes of .bss (need %d)" % (spare, a.min_spare))
    if worst_usr < chr_end:
        problems.append("user stack overwrites CHR_DECODE")
    if worst_irq < sp_usr:
        problems.append("IRQ stack runs into the user stack")
    print("%s: user stack worst case %d bytes above .bss end (need %d), IRQ stack %d bytes to spare%s" % (
        "FAIL" if problems else "OK", spare, a.min_spare, worst_irq - sp_usr,
        "".join("\n  - " + p for p in problems)))
    ok = not problems
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
