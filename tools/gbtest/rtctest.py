"""MBC3 clock settings across power cycles (rtc.c rtc_persist / rtc_restore), using a small generated
MBC3 + timer + RAM + battery ROM (cart type $10).

At boot the ROM latches the clock and reports day (low), hours and minutes; it then keeps latching the
clock, and on an A press sets it to day 100, 12:00:00 and reports $AA. Every report puts the value in D
and runs LD B,B. Each harness run is one power-on; the GBA battery save (.sav) is kept between runs.
The harness has no GBA cart clock, so this checks the case without one: the setting comes back as it
was set, and the running clock is kept once a minute. Three games (the ROM with other checksums and
days) set their clocks in turn: the config keeps two, so the first game's setting must come back from
its packed cart RAM (sram.c rtc_rec). Again with 32KB of cart RAM on 32KB of GBA SRAM, where cart RAM
the game did not change is not packed again: the setting must reach it at the next game's start
(rtc_recs_sync). A save of a version before 1.2 (its clock slot, cart RAM and owner keyed by the
first 16KB alone, sram.c checksum_this_old) must give the setting back too, and stays that game's
when another game with the same first 16KB and another title (as Pokemon Gold and Silver) starts
first: that one must not get the setting nor replace its slot (sram.c old_key_is_this). Then a round trip through
satorusave.py: a plain save with a clock block in, Satoru's clock, the block out, and mGBA's GB core
reading it. Last, behind the game list, which runs the game under the cursor: a game that sets its clock
as it starts (as Pokemon Crystal without a saved game) keeps the setting it had when the cursor only
passes over it (sram.c sram_preview_leave). "saved state": loading one does not change the clock, whether it is from a longer
session or from earlier in this one (rtc.c clock_frames).

usage: rtctest.py --emu satoru.gba --elf satoru.elf --out DIR
"""
import argparse, os, struct, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from savetest import Session, KEY_A, KEY_SELECT, KEY_START
from harness import Harness
SATORUSAVE = os.path.join(HERE, "..", "satorusave.py")
sys.path.insert(0, os.path.join(HERE, ".."))
import satorusave


def build_rom(path, logo_source, day=100, tag=0, ram=0x02, boot_day=None):
    """boot_day: after its first report, the ROM sets the clock to that day, 0:00:00, at every start,
    as Pokemon Crystal does without a saved game."""
    code, labels, fixups = bytearray(), {}, []

    def emit(*b): code.extend(b)
    def label(n): labels[n] = 0x150 + len(code)
    def jr(op, target): emit(op, 0); fixups.append(("jr", len(code) - 1, target))
    def call(target): emit(0xCD, 0, 0); fixups.append(("abs", len(code) - 2, target))

    def write_reg(reg, value):
        emit(0x3E, reg, 0xEA, 0x00, 0x40)          # ld a,reg / ld ($4000),a
        emit(0x3E, value, 0xEA, 0x00, 0xA0)        # ld a,value / ld ($A000),a

    emit(0xF3, 0x31, 0xFE, 0xFF)                   # di / ld sp,$FFFE
    emit(0x3E, 0x0A, 0xEA, 0x00, 0x00)             # enable cart RAM and clock
    for reg in (0x0B, 0x0A, 0x09):                 # day low, hours, minutes
        emit(0x3E, reg); call("readreg")
        emit(0x57, 0x40)                           # ld d,a / ld b,b
    if boot_day is not None:
        write_reg(0x0C, 0)
        write_reg(0x0B, boot_day)
        for reg in (0x0A, 0x09, 0x08):
            write_reg(reg, 0)
    label("loop")
    emit(0x3E, 0x10, 0xE0, 0x00, 0xF0, 0x00, 0xCB, 0x47)   # select buttons, bit 0 (A, 0 = pressed)
    jr(0x28, "set")
    call("latch")
    jr(0x18, "loop")
    label("set")
    write_reg(0x0C, 0)                             # running, day high 0
    write_reg(0x0B, day)
    write_reg(0x0A, 12)
    write_reg(0x09, 0)
    write_reg(0x08, 0)
    emit(0x16, 0xAA, 0x40)                         # ld d,$AA / ld b,b
    label("release")
    emit(0xF0, 0x00, 0xCB, 0x47)
    jr(0x28, "release")
    jr(0x18, "loop")
    label("latch")
    emit(0xAF, 0xEA, 0x00, 0x60, 0x3C, 0xEA, 0x00, 0x60, 0xC9)  # $6000: 0 then 1
    label("readreg")
    emit(0xEA, 0x00, 0x40)                         # ld ($4000),a
    call("latch")
    emit(0xFA, 0x00, 0xA0, 0xC9)                   # ld a,($A000) / ret

    for fix, at, target in fixups:
        dest = labels[target]
        if fix == "jr":
            off = dest - (0x150 + at + 1)
            assert -128 <= off <= 127
            code[at] = off & 0xFF
        else:
            code[at], code[at + 1] = dest & 0xFF, dest >> 8

    rom = bytearray(0x8000)
    rom[0x100:0x104] = b"\x00\xC3\x50\x01"
    rom[0x104:0x134] = open(logo_source, "rb").read()[0x104:0x134]
    rom[0x134:0x13C] = b"RTCTEST "
    rom[0x147], rom[0x148], rom[0x149] = 0x10, 0x00, ram   # MBC3 + timer + RAM + battery, 8KB RAM
    rom[0x14D] = (-sum(rom[0x134:0x14D]) - 25) & 0xFF
    rom[0x150:0x150 + len(code)] = code
    rom[0x3F80] = tag                              # another game: Satoru's checksum reads this byte
    open(path, "wb").write(rom)


def boot_clock(s):
    return [s.report(), s.report(), s.report()]     # day low, hours, minutes


def run(emu, elf, out):
    os.makedirs(out, exist_ok=True)
    logo = os.path.join(os.path.dirname(os.path.abspath(__file__)), "roms", "mooneye-test-suite",
                        "emulator-only", "mbc2", "ram.gb")
    rom = os.path.join(out, "rtctest.gb")
    build_rom(rom, logo)
    gba = os.path.join(out, "rtctest.gba")
    open(gba, "wb").write(open(emu, "rb").read() + open(rom, "rb").read())
    results = {}
    for sram_kb in (32, 64):
        sav = os.path.join(out, "rtc_%dk.sav" % sram_kb)
        if os.path.exists(sav):
            os.remove(sav)
        s = Session(gba, elf, sav, sram_kb)
        first = boot_clock(s)
        s.h.frames(60)
        s.h.cmd("keys %x" % KEY_A)
        marker = s.report(120)
        s.h.cmd("keys 0")
        s.g.run_gb_frames(120)                       # 2 seconds, then off
        s.h.close()
        s = Session(gba, elf, sav, sram_kb)
        second = boot_clock(s)                       # the setting, as set
        s.g.run_gb_frames(75 * 60)                   # 75 seconds of latching: kept once a minute
        s.h.close()
        s = Session(gba, elf, sav, sram_kb)
        third = boot_clock(s)
        s.h.close()
        ok = (marker == 0xAA and second[:2] == [100, 12] and third[:2] == [100, 12]
              and third[2] is not None and 1 <= third[2] <= 2)
        results["%dK SRAM" % sram_kb] = dict(first_boot=first, set=marker, after_setting=second,
                                             after_75s=third, ok=ok)
    for sram_kb in (32, 64):
        results["3 games %dK" % sram_kb] = three_games(emu, elf, logo, out, sram_kb)
    results["3 games 32KB RAM 32K"] = three_games(emu, elf, logo, out, 32, 0x03)
    results["older save 32K"] = older_save(gba, elf, rom, out)
    results["older save, same 16KB"] = older_same16k(emu, elf, logo, out)
    results["saved state"] = saved_state(gba, elf, out)
    results["satorusave"] = satorusave_round_trip(gba, elf, rom, out)
    for sram_kb in (32, 64):
        results["game list %dK" % sram_kb] = game_list(emu, elf, logo, out, sram_kb)
    return results


def game_list(emu, elf, logo, out, sram_kb):
    """Two ROMs behind the game list; the second sets its clock to day 7 at every start. Chosen, it is
    set to day 100, 12:00 with A. At the next power-on the list runs it as the cursor passes over it
    (day 7 again) and the first is chosen: the second's setting, in the slots and kept with its cart
    RAM, must still be day 100."""
    import namestest
    roms = []
    for k, boot_day in ((0, None), (1, 7)):
        rom = os.path.join(out, "list%d_%dk.gb" % (k, sram_kb))
        build_rom(rom, logo, 100, 5 + k, 0x02, boot_day)
        roms.append(open(rom, "rb").read())
    gba = os.path.join(out, "list_%dk.gba" % sram_kb)
    open(gba, "wb").write(open(emu, "rb").read() + b"".join(roms))
    sav = os.path.join(out, "list_%dk.sav" % sram_kb)
    if os.path.exists(sav):
        os.remove(sav)

    def tap(h, k, wait):
        h.cmd("keys %x" % k); h.frames(4); h.cmd("keys 0"); h.frames(wait)
    h = Harness(gba, save=sav, sram_kb=sram_kb)
    h.frames(200)
    tap(h, 0x080, 150)                              # down: the second
    tap(h, 0x008, 300)                              # chosen with Start
    tap(h, KEY_A, 200)                              # day 100, 12:00
    h.close()
    h = Harness(gba, save=sav, sram_kb=sram_kb)
    h.frames(200)
    at = [m for m, _, _ in namestest.rows(h, 4, 2)].index(">")
    if at == 0:
        tap(h, 0x080, 150)                          # down: over the second
    tap(h, 0x040, 150)                              # up: the first
    tap(h, 0x008, 300)                              # chosen
    h.close()
    sv = satorusave.SatoruSave(open(sav, "rb").read())
    key = satorusave.rom_checksum(roms[1])
    kept = sv.config().rtc_get(key)
    e = sv.find(satorusave.SRAMSAVE, key)
    rec = e[0].rtc_rec() if e else None
    slot_day = kept[1][3] if kept else None
    rec_day = rec[7] if rec else None
    return dict(start_at=at, slot_day=slot_day, rec_day=rec_day, ok=slot_day == 100 and rec_day == 100)


def saved_state(gba, elf, out):
    """The clock is set to 12:00:00, and a state is saved 3 minutes later. At the next start it is loaded after 5 seconds, and
    the clock was 3 minutes ahead then (up to v1.20). The same session: loaded 100 seconds after it was saved."""
    sav = os.path.join(out, "state.sav")
    if os.path.exists(sav):
        os.remove(sav)
    regs = lambda s: s.h.read(s.elf_symbols["rtc_regs"], 3)          # seconds, minutes, hours
    clock = lambda s: (regs(s)[2] * 60 + regs(s)[1]) * 60 + regs(s)[0]
    s = Session(gba, elf, sav, 32); boot_clock(s); s.quick_keys_on(); s.h.frames(60)
    s.h.cmd("keys %x" % KEY_A); s.report(120); s.h.cmd("keys 0")
    s.g.run_gb_frames(180 * 60); s.hotkey(KEY_SELECT); s.g.run_gb_frames(75 * 60)
    s.h.close()
    s = Session(gba, elf, sav, 32); boot = boot_clock(s); s.quick_keys_on(); s.g.run_gb_frames(300)
    before = clock(s); s.hotkey(KEY_START); s.g.run_gb_frames(120); new = clock(s) - before
    s.hotkey(KEY_SELECT); before = clock(s)
    s.g.run_gb_frames(6000); s.hotkey(KEY_START); s.g.run_gb_frames(120); same = clock(s) - before
    s.h.close()
    return dict(next_start=boot, new_session=new, same_session=same, ok=boot[1:] in ([12, 4], [12, 5]) and 1 <= new <= 6 and 100 <= same <= 108)


def three_games(emu, elf, logo, out, sram_kb, ram=0x02):
    """Games 0, 1, 2 set day 100, 101, 102 at 12:00 in turn; then each boots with its own setting.
    The ROM never writes its cart RAM."""
    gbas = []
    for k in range(3):
        rom = os.path.join(out, "rtc3_%d_%x.gb" % (k, ram))
        build_rom(rom, logo, 100 + k, 1 + k, ram)
        gbas.append(os.path.join(out, "rtc3_%d_%x.gba" % (k, ram)))
        open(gbas[-1], "wb").write(open(emu, "rb").read() + open(rom, "rb").read())
    sav = os.path.join(out, "rtc3_%dk_%x.sav" % (sram_kb, ram))
    if os.path.exists(sav):
        os.remove(sav)
    marks = []
    for gba in gbas:
        s = Session(gba, elf, sav, sram_kb)
        boot_clock(s)
        s.h.frames(60)
        s.h.cmd("keys %x" % KEY_A)
        marks.append(s.report(120))
        s.h.cmd("keys 0")
        s.g.run_gb_frames(60)
        s.h.close()
    after = []
    for gba in gbas:                                # 0 first: its config slot was taken by 1 and 2
        s = Session(gba, elf, sav, sram_kb)
        after.append(boot_clock(s)[:2])
        s.h.close()
    ok = marks == [0xAA] * 3 and after == [[100, 12], [101, 12], [102, 12]]
    return dict(set=marks, after=after, ok=ok)


def older_save(gba, elf, rom, out):
    """The 32K save with day 100, 12:xx kept, its keys turned into those of an older version: the
    setting comes back from the slot under the older key."""
    data = open(rom, "rb").read()
    new, old = satorusave.rom_checksum(data), satorusave.rom_checksum_old(data)
    sv = satorusave.SatoruSave(open(os.path.join(out, "rtc_32k.sav"), "rb").read())
    changed = 0
    for e in sv.entries:
        if e.checksum == new:
            struct.pack_into("<I", e.raw, 12, old)
            changed += 1
        if e.type == satorusave.CONFIGSAVE:
            if e.owner == new:
                struct.pack_into("<I", e.raw, 8, old)
            for k in range(2):
                at = satorusave.CFG_RTC + k * satorusave.RTC_SLOT
                if struct.unpack_from("<I", e.raw, at)[0] == new:
                    struct.pack_into("<I", e.raw, at, old)
                    changed += 1
    sav = os.path.join(out, "rtc_older.sav")
    open(sav, "wb").write(sv.write())
    s = Session(gba, elf, sav, 32)
    clock = boot_clock(s)
    s.h.close()
    return dict(keys_changed=changed, boot=clock, ok=changed >= 2 and clock[:2] == [100, 12])


def older_same16k(emu, elf, logo, out):
    gbas, roms = [], []
    for title in (b"RTCTEST GOLD", b"RTCTEST SLVR"):
        path = os.path.join(out, "same16k_%s.gb" % title[8:].decode().lower())
        build_rom(path, logo)
        rom = bytearray(open(path, "rb").read())
        rom[0x134:0x134 + len(title)] = title
        rom[0x14D] = (-sum(rom[0x134:0x14D]) - 25) & 0xFF
        open(path, "wb").write(rom)
        roms.append(bytes(rom))
        gbas.append(path[:-3] + ".gba")
        open(gbas[-1], "wb").write(open(emu, "rb").read() + bytes(rom))
    sav = os.path.join(out, "same16k.sav")
    if os.path.exists(sav):
        os.remove(sav)
    s = Session(gbas[0], elf, sav, 32)                # gold: day 100, 12:00
    boot_clock(s)
    s.h.frames(60)
    s.h.cmd("keys %x" % KEY_A)
    marker = s.report(120)
    s.h.cmd("keys 0")
    s.g.run_gb_frames(120)
    s.h.close()
    new, old = satorusave.rom_checksum(roms[0]), satorusave.rom_checksum_old(roms[0])
    sv = satorusave.SatoruSave(open(sav, "rb").read())
    changed = 0
    for e in sv.entries:                              # gold's keys as before 1.2
        if e.checksum == new:
            struct.pack_into("<I", e.raw, 12, old)
            changed += 1
        if e.type == satorusave.CONFIGSAVE:
            if e.owner == new:
                struct.pack_into("<I", e.raw, 8, old)
            for k in range(2):
                at = satorusave.CFG_RTC + k * satorusave.RTC_SLOT
                if struct.unpack_from("<I", e.raw, at)[0] == new:
                    struct.pack_into("<I", e.raw, at, old)
                    changed += 1
    open(sav, "wb").write(sv.write())
    s = Session(gbas[1], elf, sav, 32)                # silver first, 75 seconds: a minute's keeping
    silver = boot_clock(s)
    s.g.run_gb_frames(75 * 60)
    s.h.close()
    cfg = satorusave.SatoruSave(open(sav, "rb").read()).config()
    kept = cfg is not None and old in [struct.unpack_from("<I", x)[0] for x in cfg.rtc_slots()]
    s = Session(gbas[0], elf, sav, 32)
    gold = boot_clock(s)
    s.h.close()
    return dict(set=marker, keys_changed=changed, silver_boot=silver, gold_slot_kept=kept, gold_boot=gold,
                ok=marker == 0xAA and changed >= 2 and silver[:2] != [100, 12] and kept and gold[:2] == [100, 12])


def satorusave_round_trip(gba, elf, rom, out):
    """A plain save with a clock block (day 100, 12:34:05) imported with satorusave.py: Satoru
    starts with that clock, export writes it back, and mGBA's GB core reads the exported block."""
    plain = os.path.join(out, "plain.sav")
    open(plain, "wb").write(bytes(0x2000) + struct.pack("<10IQ", 5, 34, 12, 100, 0, 5, 34, 12, 100, 0,
                                                         int(time.time())))
    sav = os.path.join(out, "rt_gs.sav")
    if os.path.exists(sav):
        os.remove(sav)
    s = Session(gba, elf, sav, 64)          # a GBA save that knows the game
    s.report()
    s.g.run_gb_frames(30)
    s.h.close()
    subprocess.run([sys.executable, SATORUSAVE, "import", sav, rom, plain], check=True,
                   stdout=subprocess.DEVNULL)
    s = Session(gba, elf, sav, 64)
    booted = boot_clock(s)
    s.h.close()
    exported = os.path.join(out, "exported.sav")
    subprocess.run([sys.executable, SATORUSAVE, "export", sav, rom, exported], check=True,
                   stdout=subprocess.DEVNULL)
    data = open(exported, "rb").read()
    block = list(struct.unpack_from("<5I", data, 0x2000)) if len(data) == 0x2000 + 48 else None
    # mGBA's GB core with the exported save; the ROM leaves the minutes register selected
    ref = subprocess.Popen([os.path.join(HERE, "build", "gbref"), rom, "CGB", exported],
                           stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
    mgba_minutes = None
    try:
        res = ref.communicate("frames 120\npeek a000 1\nquit\n", timeout=60)[0].split()
        mgba_minutes = int(res[res.index("ok") + 1], 16)
    except Exception:
        pass
    ok = (booted == [100, 12, 34] and block is not None and block[1:4] == [34, 12, 100]
          and mgba_minutes == 34)
    return dict(satoru_boot=booted, exported_block=block, mgba_minutes=mgba_minutes, ok=ok)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--emu", required=True)
    ap.add_argument("--elf", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    results = run(a.emu, a.elf, a.out)
    bad = 0
    for name, r in results.items():
        ok = r.pop("ok")
        bad += not ok
        print("%-10s %-5s %s" % (name, "OK" if ok else "FAIL", r))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
