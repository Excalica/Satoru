"""MBC30 (Japanese Pokemon Crystal: MBC3 with 64KB of cart RAM) in its own save mode (sram.c mbc30_raw):
the cart RAM is the GBA's 64KB SRAM, and only when nothing else can be in it.

A generated ROM (cart type $10, RAM size $05) reports the byte at $A000 of cart RAM banks 0-7 at boot,
and on an A press increments each bank's $A000 byte and writes bank | $80 to its $BFFF. Every report
puts the value in D and runs LD B,B. Checks:
  own mode     64KB GBA SRAM: banks kept apart and across a power-off; the GBA save is the plain
               64KB cart RAM (bank b at b * 8KB); Satoru's state menu and quick save leave it alone
  32KB SRAM    the mode stays off: banks 0-3 are kept (apart, across a power-off), and the start of banks 4
               and 5 (what Pokemon Crystal has there) in a part of bank 3; the rest reads $FF
  other games  a GBA save holding another game's Satoru saves: the mode stays off, those saves kept
  compilation  the ROM next to another game: the mode stays off

usage: mbc30test.py --emu satoru.gba --elf satoru.elf --out DIR
"""
import argparse, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from harness import symbols
XGB_SRAM = 0x02038000
from savetest import Session, KEY_A, KEY_R, KEY_SELECT, build_rom as build_save_rom


def build_rom(path, logo_source):
    code, labels, fixups = bytearray(), {}, []

    def emit(*b): code.extend(b)
    def label(n): labels[n] = 0x150 + len(code)
    def jr(op, target): emit(op, 0); fixups.append(("jr", len(code) - 1, target))

    emit(0xF3, 0x31, 0xFE, 0xFF)                   # di / ld sp,$FFFE
    emit(0x3E, 0x0A, 0xEA, 0x00, 0x00)             # enable cart RAM
    emit(0x0E, 0x00)                               # ld c,0
    label("report")
    emit(0x79, 0xEA, 0x00, 0x40)                   # ld a,c / ld ($4000),a   RAM bank c
    emit(0xFA, 0x00, 0xA0, 0x57, 0x40)             # ld a,($A000) / ld d,a / ld b,b
    emit(0x0C, 0x79, 0xFE, 0x08)                   # inc c / ld a,c / cp 8
    jr(0x20, "report")
    label("loop")
    emit(0x3E, 0x10, 0xE0, 0x00, 0xF0, 0x00, 0xCB, 0x47)   # A pressed?
    jr(0x28, "set")
    jr(0x18, "loop")
    label("set")
    emit(0x0E, 0x00)
    label("bank")
    emit(0x79, 0xEA, 0x00, 0x40)                   # RAM bank c
    emit(0xFA, 0x00, 0xA0, 0x3C, 0xEA, 0x00, 0xA0) # ld a,($A000) / inc a / ld ($A000),a
    emit(0x79, 0xF6, 0x80, 0xEA, 0xFF, 0xBF)       # ld a,c / or $80 / ld ($BFFF),a
    emit(0x0C, 0x79, 0xFE, 0x08)
    jr(0x20, "bank")
    emit(0x16, 0xAA, 0x40)                         # ld d,$AA / ld b,b
    label("release")
    emit(0xF0, 0x00, 0xCB, 0x47)
    jr(0x28, "release")
    jr(0x18, "loop")
    for fix, at, target in fixups:
        off = labels[target] - (0x150 + at + 1)
        assert -128 <= off <= 127
        code[at] = off & 0xFF
    rom = bytearray(0x8000)
    rom[0x100:0x104] = b"\x00\xC3\x50\x01"
    rom[0x104:0x134] = open(logo_source, "rb").read()[0x104:0x134]
    rom[0x134:0x13C] = b"MBC30TST"
    rom[0x147], rom[0x148], rom[0x149] = 0x10, 0x00, 0x05  # MBC3 + timer + RAM + battery, 64KB RAM
    rom[0x14D] = (-sum(rom[0x134:0x14D]) - 25) & 0xFF
    rom[0x150:0x150 + len(code)] = code
    open(path, "wb").write(rom)


def boot(s):
    return [s.report() for _ in range(8)]


def press_a(s):
    s.h.frames(60)
    s.h.cmd("keys %x" % KEY_A)
    marker = s.report(120)
    s.h.cmd("keys 0")
    s.g.run_gb_frames(30)
    return marker


def raw_flag(s, elf):
    return s.h.read(symbols(elf)["mbc30_raw"], 1)[0]


def fresh(path):
    if os.path.exists(path):
        os.remove(path)
    return path


def run(emu, elf, out):
    os.makedirs(out, exist_ok=True)
    logo = os.path.join(HERE, "roms", "mooneye-test-suite", "emulator-only", "mbc2", "ram.gb")
    rom = os.path.join(out, "mbc30test.gb")
    build_rom(rom, logo)
    gba = os.path.join(out, "mbc30test.gba")
    open(gba, "wb").write(open(emu, "rb").read() + open(rom, "rb").read())
    results = {}

    # own mode
    sav = fresh(os.path.join(out, "own.sav"))
    s = Session(gba, elf, sav, 64)
    first = boot(s)
    on = raw_flag(s, elf)
    marker = press_a(s)
    s.h.close()
    s = Session(gba, elf, sav, 64)
    second = boot(s)
    before = open(sav, "rb").read()
    s.quick_keys_on()
    s.h.frames(60)                              # Satoru's quick save, and the menu's state saving
    s.h.cmd("keys %x" % KEY_R)
    s.h.frames(4)
    s.press(KEY_R | KEY_SELECT, hold=4, after=60)
    s.menu()
    s.g.run_gb_frames(30)
    s.h.close()
    after = open(sav, "rb").read()
    layout = len(after) == 0x10000 and all(after[b * 0x2000] == second[b] and after[b * 0x2000 + 0x1FFF] == b | 0x80
                                           for b in range(8))
    ok = (on == 1 and marker == 0xAA and len(set(first)) == 1 and second == [(first[0] + 1) & 0xFF] * 8
          and layout and before == after)
    results["own mode"] = dict(mode=on, boot=first, after_A_and_power_off=second, sav_is_plain_64k=layout,
                               menu_and_quick_save_leave_sav=before == after, ok=ok)

    # 32KB GBA SRAM: off
    sav = fresh(os.path.join(out, "32k.sav"))
    s = Session(gba, elf, sav, 32)
    first = boot(s)
    on = raw_flag(s, elf)
    press_a(s)
    ram = s.h.read(XGB_SRAM, 0x8000)            # the 32KB Satoru keeps
    s.menu()                                    # (Satoru packs a 32KB game's cart RAM when its menu opens)
    s.g.run_gb_frames(30)
    s.h.close()
    s = Session(gba, elf, sav, 32)
    second = boot(s)
    s.h.close()
    # Satoru keeps 32KB of it: banks 0-3 apart and across a power-off. Of banks 4 and 5 it keeps
    # $A000-$A03F / $A600-$A60F and $A000-$A10F, in bank 3 at $AFE0; the rest and banks 6-7 read $FF
    kept = (second[:6] == [(v + 1) & 0xFF for v in first[:6]] and first[6:] == [0xFF] * 2 and second[6:] == [0xFF] * 2
            and [ram[b * 0x2000 + 0x1FFF] for b in range(4)] == [0x80, 0x81, 0x82, 0x83]
            and ram[0x6000 + 0xFE0] == second[4] and ram[0x6000 + 0x1030] == second[5])
    results["32KB SRAM"] = dict(mode=on, boot=first, after_A_and_power_off=second, ok=on == 0 and kept)

    # another game's Satoru saves in the GBA save: off, and they stay
    other_rom = os.path.join(out, "other.gb")
    build_save_rom(other_rom, logo, "mbc2")
    other = os.path.join(out, "other.gba")
    open(other, "wb").write(open(emu, "rb").read() + open(other_rom, "rb").read())
    sav = fresh(os.path.join(out, "shared.sav"))
    s = Session(other, elf, sav, 64)
    vals = [s.report(), s.report(), s.press_a()]   # 0, 1, 2 kept in the GBA save
    s.h.close()
    s = Session(gba, elf, sav, 64)
    boot(s)
    on = raw_flag(s, elf)
    press_a(s)
    s.h.close()
    s = Session(other, elf, sav, 64)
    kept = s.report()
    s.h.close()
    results["other games"] = dict(mode=on, other_game=vals, other_game_after=kept, ok=on == 0 and kept == vals[-1])

    # a compilation: off
    comp = os.path.join(out, "compilation.gba")
    open(comp, "wb").write(open(emu, "rb").read() + open(rom, "rb").read() + open(other_rom, "rb").read())
    sav = fresh(os.path.join(out, "comp.sav"))
    s = Session(comp, elf, sav, 64)
    s.h.frames(120)
    s.h.cmd("keys 1")                           # the ROM menu: start the first game (the MBC30 one)
    s.h.frames(6)
    s.h.cmd("keys 0")
    s.g.run_gb_frames(30)
    on = raw_flag(s, elf)
    started = s.g.gb_frame() > 0
    s.h.close()
    results["compilation"] = dict(mode=on, game_started=started, ok=on == 0 and started)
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
        print("%-12s %-5s %s" % (name, "OK" if ok else "FAIL", r))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
