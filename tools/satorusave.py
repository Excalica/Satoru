#!/usr/bin/env python3
# Originally from MiGoomba by Michele Primavera (https://github.com/michyprima/migoomba), where it is tools/goombasave.py.
"""Move Game Boy battery saves in and out of Satoru's GBA save.

Satoru keeps every game's cart RAM in the GBA save (the .sav of the GBA flash cart or emulator,
32KB or 64KB; 128KB with SuperFW's Direct-Save on a SuperChis or SuperCard), LZO-packed and identified by a checksum of the game's ROM. Other places keep a Game
Boy save as plain cart RAM: real cartridges (dumped with GBxCart RW, Joey Jr, ...), the EverDrive
GB X7 and Game Boy emulators. This tool converts between the two.

  satorusave.py list   SATORU.sav [ROM.gb ...]          what the GBA save holds
  satorusave.py export SATORU.sav ROM.gb OUT.sav        a game's cart RAM as a plain save
  satorusave.py import SATORU.sav ROM.gb IN.sav [--delete-states] [--out NEW.sav]
                                                       a plain save into the GBA save
  satorusave.py repair SATORU.sav [NEW.sav] [--older] [--force] [--verbose]
                                                       entries an older version's Save menu damaged

ROM.gb is the Game Boy ROM (Satoru finds a game's save by a checksum of its first 16KB). import
rewrites SATORU.sav in place unless --out is given; the original is kept as SATORU.sav.bak.
Satoru's saved states hold their own copy of cart RAM: loading an older state brings the older save
back, so import warns about them (--delete-states removes that game's states).

MBC3 clock (carts with a timer, as Pokemon Gold/Silver/Crystal): export appends the 48-byte clock
block emulators (BGB, VBA-M, mGBA) and flash carts read after the cart RAM: the clock as the game set
it in Satoru (kept in the config, and with the game's packed cart RAM), or else as Satoru starts it
from the GBA cart's clock,
taken here from this computer's local time; the block's timestamp lets the reader add the time since.
import takes such a block (44 or 48 bytes) back as the game's clock setting, advanced to now.
--no-clock leaves the clock out either way. The GBA cart's clock is taken to run on local time.

repair: up to v1.20 a state saved in the Save menu of a game list could leave a few bytes in place of
its entry. The entries behind them are whole, but new states were lost and the menus showed too few.
repair shows what it finds; with NEW.sav it writes the save without those bytes there. SATORU.sav is
never changed, and a NEW.sav that is there already only with --force. The state that was replaced then is
gone, nothing can bring it back. (Newer versions of Satoru repair such a save themselves when they start.)
"""
import argparse, calendar, os, shutil, struct, sys, time

STATEID, STATEID2 = 0x57A731D8, 0x57A731D9
STATESAVE, SRAMSAVE, CONFIGSAVE = 0, 1, 2
HEADER = 48                     # stateheader: size, type, uncompressed size, frame, checksum, title[32]
CONFIG_SIZE = 160               # sram.c sizeof(configdata)
SAVE_START = {0x8000: 0x6000, 0x10000: 0xE000}   # GBA SRAM size -> end of the saves (live 8KB after it)
SD_SIZE = 0x20000               # the file of SuperFW's Direct-Save (src/directsave.c): 64KB as above, and new data (finish_sd)
SECTOR = 0x1000
LIVE32_START = 0x8000           # a 32KB game's live cart RAM (64KB GBA SRAM, config live_sram)
LIST_NOTE = 32                  # a note about a change of the saves (sram.c listnote), at the end of their room
LIST_NEW, LIST_DIFF = 0xA5, 0xA6
PIECE = 256
TYPES = {STATESAVE: "state", SRAMSAVE: "cart RAM", CONFIGSAVE: "config"}
CFG_RTC = 20                    # config: MBC3 clock settings (rtc.c rtc_slots), after "CFG\0"
RTC_SLOT = 13                   # checksum, GBA seconds since 2000 (+1, 0 = no clock), S M H DL DH
RTC_REC = 16                    # at the end of a cart RAM entry (sram.c rtc_rec): seconds, S M H DL DH,
RTC_REC_ID = b"\0\0\0RTC1"        # 0 0 0, "RTC1"
DEFAULT_PALETTEBANK = 1         # config defaults as Satoru starts (lcd.s palettebank, gbz80.s
DEFAULT_MISC = 2 << 2 | 3       # request_gb_type 2 = prefer GBC over SGB; stime 3 = autosleep off (main.c: some
                                # consoles don't wake from it); autostate, gamma 0)
EPOCH_2000 = 946684800          # 2000-01-01 00:00:00 UTC as a Unix time


# ---------------------------------------------------------------- MBC3 clock

def cart_has_clock(rom):
    return rom[0x147] in (0x0F, 0x10)


def rtc_tick(r):
    """One second on an MBC3 clock, out-of-range values as on hardware (rtc.c rtc_tick)."""
    r[0] += 1
    if r[0] == 60:
        r[0] = 0
        r[1] += 1
        if r[1] == 60:
            r[1] = 0
            r[2] += 1
            if r[2] == 24:
                r[2] = 0
                day = (r[3] | (r[4] & 1) << 8) + 1
                if day == 512:
                    day, r[4] = 0, r[4] | 0x80
                r[3], r[4] = day & 0xFF, (r[4] & ~1) | day >> 8
            elif r[2] == 32:
                r[2] = 0
        elif r[1] == 64:
            r[1] = 0
    elif r[0] == 64:
        r[0] = 0


def rtc_add_seconds(regs, n):
    """regs (S M H DL DH) after n seconds, unless halted (rtc.c rtc_add_seconds)."""
    r = list(regs)
    if r[4] & 0x40 or n <= 0:
        return r
    while n > 0 and (r[0] >= 60 or r[1] >= 60 or r[2] >= 24):
        rtc_tick(r)
        n -= 1
    day = r[3] | (r[4] & 1) << 8
    total = r[0] + 60 * r[1] + 3600 * r[2] + n % 86400
    days = day + n // 86400 + total // 86400
    total %= 86400
    r[0], r[1], r[2] = total % 60, total // 60 % 60, total // 3600
    if days >= 512:
        r[4] |= 0x80
        days &= 511
    r[3], r[4] = days & 0xFF, (r[4] & ~1) | days >> 8
    return r


def local_since_2000(unix):
    """Seconds since 2000-01-01 on the local clock (the GBA cart's clock runs on local time)."""
    return calendar.timegm(time.localtime(unix)) - EPOCH_2000


def clock_from_gba_time(unix):
    """The clock as Satoru starts it from the GBA cart's clock (rtc.c rtc_init)."""
    t = local_since_2000(unix)
    days, secs = t // 86400, t % 86400
    return [secs % 60, secs // 60 % 60, secs // 3600, days & 0xFF, (days >> 8) & 1]


def rtc_block(regs, unix):
    """The 48-byte clock block: registers, latched registers, Unix time (BGB / VBA-M / mGBA)."""
    return struct.pack("<10IQ", *regs, *regs, unix)


# ---------------------------------------------------------------- LZO1X (minilzo's format)

def lzo_decompress(src):
    out = bytearray()
    ip, state = 0, 0

    def length(base, mask):
        nonlocal ip
        t = src[ip] & mask
        ip += 1
        if t == 0:
            t = base
            while src[ip] == 0:
                t += 255
                ip += 1
            t += src[ip]
            ip += 1
        return t

    if src[0] > 17:
        t = src[0] - 17
        ip = 1
        out += src[ip:ip + t]
        ip += t
        state = 4 if t >= 4 else t
    while True:
        t = src[ip]
        if t >= 64:
            ip += 1
            dist = ((t >> 2) & 7) + (src[ip] << 3) + 1
            ip += 1
            ln, st = (t >> 5) + 1, t & 3
        elif t >= 32:
            ln = length(31, 31) + 2
            d = src[ip] | src[ip + 1] << 8
            ip += 2
            dist, st = (d >> 2) + 1, d & 3
        elif t >= 16:
            hi = (t & 8) << 11
            ln = length(7, 7) + 2
            d = src[ip] | src[ip + 1] << 8
            ip += 2
            dist, st = hi + (d >> 2), d & 3
            if dist == 0:
                return bytes(out)
            dist += 0x4000
        else:
            ip += 1
            if state == 0:              # literal run
                if t == 0:
                    t = 15
                    while src[ip] == 0:
                        t += 255
                        ip += 1
                    t += src[ip]
                    ip += 1
                t += 3
                out += src[ip:ip + t]
                ip += t
                state = 4
                continue
            if state < 4:               # 2-byte match after a short literal run
                dist, ln = (t >> 2) + (src[ip] << 2) + 1, 2
            else:                       # 3-byte match after a long literal run
                dist, ln = (t >> 2) + (src[ip] << 2) + 2049, 3
            ip += 1
            st = t & 3
        if dist > len(out):
            raise ValueError("corrupt LZO data")
        for _ in range(ln):
            out.append(out[-dist])
        out += src[ip:ip + st]
        ip += st
        state = st


def lzo_compress(data):
    """Greedy LZO1X compressor; any minilzo lzo1x_decompress reads its output."""
    n = len(data)
    out = bytearray()
    table = {}
    lit = 0                             # start of the pending literal run
    ip = 4                              # the first run has at least 4 literals (or is the whole input)

    def put_literals(end):
        nonlocal out
        t = end - lit
        if t == 0:
            return
        if not out and t <= 238:
            out.append(17 + t)
        elif t <= 3:
            out[-2] |= t                # stuffed into the previous match
        elif t <= 18:
            out.append(t - 3)
        else:
            tt = t - 18
            out.append(0)
            while tt > 255:
                tt -= 255
                out.append(0)
            out.append(tt)
        out += data[lit:end]

    while ip + 3 <= n:
        key = data[ip:ip + 3]
        cand = table.get(key)
        table[key] = ip
        if cand is None or ip - cand > 0xBFFF:
            ip += 1
            continue
        m_len = 3
        while ip + m_len < n and data[cand + m_len] == data[ip + m_len]:
            m_len += 1
        m_off = ip - cand
        put_literals(ip)
        if m_len <= 8 and m_off <= 0x800:
            m_off -= 1
            out += bytes(((m_len - 1) << 5 | (m_off & 7) << 2, m_off >> 3))
        elif m_off <= 0x4000:
            m_off -= 1
            if m_len <= 33:
                out.append(32 | (m_len - 2))
            else:
                rest = m_len - 33
                out.append(32)
                while rest > 255:
                    rest -= 255
                    out.append(0)
                out.append(rest)
            out += bytes(((m_off << 2) & 0xFF, (m_off >> 6) & 0xFF))
        else:
            m_off -= 0x4000
            hi = (m_off >> 11) & 8
            if m_len <= 9:
                out.append(16 | hi | (m_len - 2))
            else:
                rest = m_len - 9
                out.append(16 | hi)
                while rest > 255:
                    rest -= 255
                    out.append(0)
                out.append(rest)
            out += bytes(((m_off << 2) & 0xFF, (m_off >> 6) & 0xFF))
        for k in range(ip + 1, min(ip + m_len, n - 2)):
            table[data[k:k + 3]] = k
        ip += m_len
        lit = ip
    put_literals(n)
    out += b"\x11\x00\x00"              # end of stream
    return bytes(out)


# ---------------------------------------------------------------- Satoru's GBA save

def header_mix(rom):
    """sram.c header_mix: the header's title, maker code and CGB flag (0x134-0x143)."""
    h = 0
    for b in rom[0x134:0x144]:
        h = ((h << 5 | h >> 27) & 0xFFFFFFFF) ^ b
    return h


def rom_checksum(rom):
    """Satoru's key for a game (sram.c checksum_this): the 16KB part mixed with the header, so that
    games with the same first 16KB (Pokemon Gold/Silver) have their own saves."""
    return rom_checksum_old(rom) ^ header_mix(rom)


def rom_checksum_old(rom):
    """The key of versions before 1.2 (checksum_this_old): 128 words, every 128 bytes of the first 16KB."""
    rom = rom[:0x4000]
    if len(rom) < 0x4000:
        rom = rom + bytes([rom[-1]]) * (0x4000 - len(rom))
    return sum(struct.unpack_from("<I", rom, i * 128)[0] for i in range(128)) & 0xFFFFFFFF


def rom_title(rom):
    return rom[0x134:0x143].split(b"\0")[0]


def cart_ram_size(rom):
    """Bytes Satoru keeps for this cart's RAM (save_new_sram), or 0."""
    if rom[0x147] in (5, 6, 0x22):
        return 512                      # MBC2: 512 x 4 bits; MBC7: 256 or 512-byte EEPROM
    # 5 (64KB, MBC30: Japanese Pokemon Crystal) is kept as 32KB, banks 0-3 (cart.s)
    return {1: 0x2000, 2: 0x2000, 3: 0x8000, 4: 0x8000, 5: 0x8000}.get(rom[0x149], 0)


def mbc30_fold(ram):
    """64KB of MBC30 cart RAM as the 32KB Satoru keeps: banks 0-3, and what Pokemon Crystal (J) has
    in banks 4 and 5 in the part of bank 3 the game leaves alone (mappers.s mbc30_map)."""
    out = bytearray(ram[:0x8000])
    out[0x6FE0:0x7020] = ram[0x8000:0x8040]     # bank 4 $A000-$A03F
    out[0x7020:0x7030] = ram[0x8600:0x8610]     # bank 4 $A600-$A60F
    out[0x7030:0x7140] = ram[0xA000:0xA110]     # bank 5 $A000-$A10F
    return bytes(out)


class Entry:
    def __init__(self, raw):
        self.raw = bytearray(raw)

    size = property(lambda s: struct.unpack_from("<H", s.raw, 0)[0])
    type = property(lambda s: struct.unpack_from("<H", s.raw, 2)[0])
    uncompressed = property(lambda s: struct.unpack_from("<I", s.raw, 4)[0])
    checksum = property(lambda s: struct.unpack_from("<I", s.raw, 12)[0])
    title = property(lambda s: s.raw[16:48].split(b"\0")[0].decode("latin-1"))

    # config entries
    live_sram = property(lambda s: s.raw[7])
    owner = property(lambda s: struct.unpack_from("<I", s.raw, 8)[0])

    def rtc_rec(self):
        """A cart RAM entry's clock setting (sram.c rtc_rec): 9 bytes, seconds and registers, or None."""
        if self.size >= HEADER + RTC_REC and bytes(self.raw[self.size - 7:self.size]) == RTC_REC_ID:
            return bytes(self.raw[self.size - RTC_REC:self.size - 7])
        return None

    def rtc_slots(self):
        return [bytes(self.raw[CFG_RTC + i * RTC_SLOT:CFG_RTC + (i + 1) * RTC_SLOT]) for i in range(2)]

    def rtc_get(self, *checksums):
        """(GBA seconds since 2000 + 1 or 0, registers) of the game's kept clock setting, or None.
        checksums: the game's key, and its older key (rtc.c key_is_this)."""
        for slot in self.rtc_slots():
            chk, then = struct.unpack_from("<II", slot)
            if chk in checksums and chk:
                return then, list(slot[8:13])
        return None

    def rtc_setting(self, checksum):
        """The game's setting in the slots as 9 bytes (seconds, registers), or None."""
        kept = self.rtc_get(checksum)
        return struct.pack("<I", kept[0]) + bytes(kept[1]) if kept else None

    def rtc_put(self, checksum, then, regs, old=None):
        """Keep a game's clock setting, as the newest of the two (rtc.c rtc_persist); a slot under
        its older key (old, SatoruSave.old_key) goes."""
        slots = [s for s in self.rtc_slots() if struct.unpack_from("<I", s)[0] not in (checksum, old)]
        new = struct.pack("<II", checksum, then) + bytes(regs)
        self.raw[CFG_RTC:CFG_RTC + 2 * RTC_SLOT] = new + slots[0]

    def set_owner(self, owner, live):
        struct.pack_into("<I", self.raw, 8, owner)
        self.raw[7] = live

    def cart_ram(self):
        return lzo_decompress(bytes(self.raw[HEADER:self.size]))[:self.uncompressed]


def make_sram_entry(ram, checksum, title, old=None, rec=None):
    """A cart RAM entry; an old entry's header (title, frame count) is kept, like Satoru does, and
    the clock setting rec (9 bytes), else the old entry's (sram.c rtc_rec_add)."""
    packed = lzo_compress(ram)
    size = (HEADER + len(packed) + 3) & ~3
    rec = rec or (old.rtc_rec() if old else None)
    head = bytearray(old.raw[:HEADER]) if old else bytearray(HEADER)
    struct.pack_into("<HHIII", head, 0, size + (RTC_REC if rec else 0), SRAMSAVE, len(ram),
                     struct.unpack_from("<I", head, 8)[0] if old else 0, checksum)
    if not old:
        head[16:48] = title[:15].ljust(32, b"\0")
    return Entry(bytes(head) + packed + bytes(size - HEADER - len(packed)) + (rec + RTC_REC_ID if rec else b""))


def list_sum(data):
    """sram.c list_sum: autosave_sum (timeout.s) of each 32 bytes, and the words behind them."""
    ror = lambda x, n: (x >> n | x << (32 - n)) & 0xFFFFFFFF
    words, r = struct.unpack("<%dI" % (len(data) // 4), data), 1
    whole = len(words) & ~7
    for i in range(0, whole, 8):
        w = words[i:i + 8]
        r = ((w[0] + ror(r, 27) & 0xFFFFFFFF ^ ror(w[1], 31)) + ror(w[2], 22) & 0xFFFFFFFF) ^ ror(w[3], 13)
        r = ((w[4] + ror(r, 19) & 0xFFFFFFFF ^ ror(w[5], 5)) + ror(w[6], 17) & 0xFFFFFFFF) ^ ror(w[7], 9)
    for w in words[whole:]:
        r = (r << 7 | r >> 25) + w & 0xFFFFFFFF
    return r


def finish_list(data, save_start):
    """The GBA was switched off while Satoru changed the list of saves: what its note says is finished, as Satoru
    does it at the next start (sram.c listnote, list_finish)."""
    for top in (save_start + 0x2000, save_start, LIVE32_START):
        note = bytes(data[top - LIST_NOTE:top])
        if note[:3] != b"NEW" or note[3] not in (LIST_NEW, LIST_DIFF):
            continue
        at, out, size, end, keep, head = struct.unpack_from("<6H", note, 4)
        total, check = struct.unpack_from("<II", note, 24)
        if check != list_sum(note[4:16]) ^ total ^ 0x4C495354:
            continue
        for d in (note[16:20], note[20:24]):            # so much is done: one of the two is right
            done, new = d[0] | d[1] << 8, bytearray(data[:save_start])
            if d[0] ^ d[1] ^ 0x5A != d[2]:
                continue
            if note[3] == LIST_DIFF:                    # the entry, piece by piece: some old ones are in a ring
                ops = struct.unpack_from("<%dH" % (3 * struct.unpack_from("<H", data, keep)[0]), data, keep + 2)
                first, literal, old, entry = done // 2 * PIECE, keep + 2 + 2 * len(ops), new[at:at + size], bytearray()
                stays, pos = set(), 0
                for n, src, length in zip(ops[::3], ops[1::3], ops[2::3]):
                    pos += n
                    if src == pos:
                        stays.update(range(-(-pos // PIECE) * PIECE, pos + length - PIECE + 1, PIECE))
                    pos += length
                for k in range(max(0, first + PIECE - out), min(first + (done & 1) * PIECE, size), PIECE):
                    if k not in stays:
                        old[k:k + PIECE] = data[head + k % out:head + k % out + min(PIECE, size - k)]
                for n, src, length in zip(ops[::3], ops[1::3], ops[2::3]):
                    entry += data[literal:literal + n] + old[src:src + length]
                    literal += n
                new[at + first:at + size] = entry[first:size]
                last = end + 8 if top - LIST_NOTE >= save_start else at + size + 3 & ~3
            else:
                src, dst, move = at + out, at + size, end + 8 - at - out
                if done > move:
                    continue
                if head and not size:                   # the new entry is behind the list, and its first 8 bytes at keep
                    new = bytearray(data[:max(save_start, end + 8)])
                    if not done:
                        new[head:head + 8] = data[keep:keep + 8]
                if dst < src:
                    new[dst + done:dst + move] = new[src + done:src + move]
                else:
                    new[dst:dst + move - done] = new[src:src + move - done]
                new[at:at + size] = data[keep:keep + size] if keep else bytes(size)
                if head and size:
                    struct.pack_into("<H", new, head, at + size - head)
                del new[save_start:]
                last = dst + move if top - LIST_NOTE >= save_start or size != out else at + size + 3 & ~3
            if len(new) == save_start and list_sum(new[0 if top - LIST_NOTE >= save_start else at & ~3:last]) == total:
                data[:save_start] = new
                break
        data[top - LIST_NOTE:top] = bytes(LIST_NOTE)
    return data


def sd_sum(data):
    """src/directsave.s ds_sum"""
    h = 0x9E3779B1
    for w in struct.unpack("<%dI" % (len(data) // 4), data):
        h = ((h >> 15 | h << 17) & 0xFFFFFFFF ^ w) * 0x85EBCA77 & 0xFFFFFFFF
    return h


def finish_sd(data):
    """(the 64KB, what is behind them) of a file that SuperFW's Direct-Save has written. Satoru writes new data into its second
    half first and then to their places. If the GBA was switched off meanwhile the rest of them go there now, as when Satoru starts
    (src/directsave.c ds_redo), and nothing is left that it could put over what is changed here. Any other file stays as it is."""
    if len(data) != SD_SIZE:
        return data, b""
    whole, head = bytearray(data), data[31 * SECTOR:31 * SECTOR + 160]
    magic, mask, at = struct.unpack_from("<III", head)
    old, new, check = struct.unpack_from("<16I", head, 12), struct.unpack_from("<16I", head, 76), struct.unpack_from("<I", head, 140)[0]
    fresh = {}
    for i in (i for i in range(16) if mask >> i & 1):
        fresh[i], at = data[at * SECTOR:(at + 1) * SECTOR], at + 1
    if (magic == 0x314A5344 and check == sd_sum(head[:140] + bytes(4) + head[144:])     # "DSJ1"
            and all(len(fresh[i]) == SECTOR and sd_sum(fresh[i]) == new[i] for i in fresh)):
        missing, changed = [], 0
        for i in range(16):
            now = sd_sum(data[i * SECTOR:(i + 1) * SECTOR])
            if now == new[i]:           # they are written in this order
                changed += 2 if i in fresh and missing and old[i] and now != old[i] else 0
            elif i in fresh:            # as before, or it was being written: one of them
                changed += 1 if old[i] and now != old[i] else 0
                missing.append(i)
            else:
                changed += 2 if new[i] else 0
        if changed < 2:                 # (else the file was changed since then)
            for i in missing:
                whole[i * SECTOR:(i + 1) * SECTOR] = fresh[i]
        whole[31 * SECTOR:] = bytes(SECTOR)
    return whole[:0x10000], bytes(whole[0x10000:])


class SatoruSave:
    def __init__(self, data):
        data, self.behind = finish_sd(data)
        if len(data) not in SAVE_START:
            raise SystemExit("a Satoru GBA save is 32KB, 64KB or 128KB, this one is %d bytes" % len(data))
        self.save_start = SAVE_START[len(data)]
        data = self.data = finish_list(bytearray(data), self.save_start)
        self.entries = []
        if struct.unpack_from("<I", data, 0)[0] not in (STATEID, STATEID2):
            return                      # blank: Satoru initialises it on first use
        off = 4
        while off + HEADER <= self.save_start:
            size = struct.unpack_from("<H", data, off)[0]
            if size == 0:
                break
            if size < HEADER or off + size > self.save_start:
                raise SystemExit("damaged save: bad entry at offset 0x%x" % off)
            self.entries.append(Entry(data[off:off + size]))
            off += size

    def config(self, create=False):
        cfg = next((e for e in self.entries if e.type == CONFIGSAVE), None)
        if cfg is None and create:      # Satoru's configtemplate
            raw = bytearray(CONFIG_SIZE)    # (all of it: a full save has no room for it to grow)
            struct.pack_into("<HH", raw, 0, CONFIG_SIZE, CONFIGSAVE)
            raw[16:19] = b"CFG"
            # Satoru's start-up settings (readconfig takes every field): an all-zero config would
            # set the game mode to GB, and GBC-only games (Polished Crystal) crash in it
            raw[5] = DEFAULT_PALETTEBANK
            raw[6] = DEFAULT_MISC
            cfg = Entry(bytes(raw))
            self.entries.insert(0, cfg)
        return cfg

    def find(self, type_, checksum):
        return [e for e in self.entries if e.type == type_ and e.checksum == checksum]

    def find_game(self, type_, rom):
        """The game's entries; else an older version's, keyed by rom_checksum_old, with the game's
        title (sram.c findgame)."""
        ents = self.find(type_, rom_checksum(rom))
        if not ents and rom_checksum_old(rom) != rom_checksum(rom):
            title = rom_title(rom).decode("latin-1")
            ents = [e for e in self.find(type_, rom_checksum_old(rom)) if e.title == title]
        return ents

    def old_key(self, rom):
        """The game's older key (rom_checksum_old) for its clock slot, or None when an entry under
        that key has another title: then the key is another game's with the same first 16KB
        (sram.c old_key_is_this), whose slot stays."""
        old, title = rom_checksum_old(rom), rom_title(rom).decode("latin-1")
        if any(e.type != CONFIGSAVE and e.checksum == old and e.title[:15] != title for e in self.entries):
            return None
        return old

    def live(self):
        """(owner checksum, its live cart RAM area) or None."""
        cfg = self.config()
        if not cfg or not cfg.owner:
            return None
        if cfg.live_sram and len(self.data) == 0x10000:
            return cfg.owner, bytes(self.data[LIVE32_START:])
        return cfg.owner, bytes(self.data[self.save_start:self.save_start + 0x2000])

    def cart_ram(self, rom):
        """The game's cart RAM: its live copy if it owns it (newer), else its packed entry."""
        ents = self.find_game(SRAMSAVE, rom)
        if not ents:
            return None
        live = self.live()
        if live and live[0] in (ents[-1].checksum, rom_checksum(rom)):
            return live[1][:ents[-1].uncompressed]
        return ents[-1].cart_ram()

    def settle(self):
        """Pack the live owner's cart RAM into its entry and release it, as Satoru does at boot."""
        live = self.live()
        if not live:
            return
        ents = self.find(SRAMSAVE, live[0])
        if ents:
            old = ents[-1]
            new = make_sram_entry(live[1][:old.uncompressed], old.checksum, None, old,
                                  self.config().rtc_setting(old.checksum))
            self.entries[self.entries.index(old)] = new
        self.config().set_owner(0, 0)
        self.data[self.save_start:] = bytes(len(self.data) - self.save_start)

    def write(self):
        body = b"".join(bytes(e.raw) for e in self.entries)
        if 4 + len(body) + 8 > self.save_start:
            raise SystemExit("does not fit: %d bytes of saves, %d available (delete some states in "
                             "Satoru's menu or use --delete-states)" % (4 + len(body) + 8, self.save_start))
        start = struct.pack("<I", STATEID) + body + struct.pack("<II", 0, 0xFFFFFFFF)
        self.data[:self.save_start] = start + bytes(self.save_start - len(start))
        return bytes(self.data) + self.behind


# ---------------------------------------------------------------- repair

def entry_ok(raw):
    """Is the entry's packed data whole?"""
    e = Entry(raw)
    try:
        if e.type == CONFIGSAVE:
            return True
        if e.type == SRAMSAVE:
            return len(lzo_decompress(bytes(raw[HEADER:]))) == e.uncompressed
        at, parts = HEADER, 0           # a state: its own data, then the cart RAM's, sizes before each
        while at < len(raw):
            size, packed = struct.unpack_from("<II", raw, at)
            got = len(lzo_decompress(bytes(raw[at + 8:at + 8 + packed])))
            if got < size or (parts and got != size) or at + 8 + packed > len(raw):
                return False            # (the state's may be longer: Super Game Boy data)
            at, parts = at + 8 + packed, parts + 1
        return parts in (1, 2)
    except (IndexError, ValueError, struct.error):
        return False


def looks_like_entry(data, off, end):
    if off + HEADER > end:
        return False
    size, type_, unpacked = struct.unpack_from("<HHI", data, off)
    if size < HEADER or size & 3 or off + size > end or type_ not in TYPES:
        return False
    if type_ == CONFIGSAVE:
        return bytes(data[off + 16:off + 19]) == b"CFG"
    if type_ == SRAMSAVE:
        return unpacked in (0, 512, 0x2000, 0x8000)     # (0: a battery, but no RAM)
    if all(c >= 0x20 for c in bytes(data[off + 16:off + 48]).split(b"\0")[0]):
        return True                     # (unlicensed games have titles of any bytes)
    return entry_ok(data[off:off + size])


def repair_entries(data, end):
    """(entries, notes) of a save up to end. A piece left of an entry has a size that is no entry's (the number
    of ROMs in the list). Behind it the entries were not at a multiple of 4 any more, where the GBA writes words
    1 to 3 bytes too low: into the end of the entry before."""
    entries, notes, off = [], [], 4

    def mend(entry, lost):
        """The last bytes of an entry, written over: the end of LZO's end marker and its padding, or of the
        clock setting's mark."""
        if entry.type == SRAMSAVE and entry.raw[-4:len(entry.raw) - lost] == b"RTC1"[:4 - lost]:
            entry.raw[-lost:] = RTC_REC_ID[-lost:]          # its clock setting (LZO's end does not miss it)
            return
        for tail in [bytes(entry.raw[len(entry.raw) - lost:])] + [(b"\x11\0\0" + bytes(k))[-lost:] for k in range(4)] + [RTC_REC_ID[-lost:]]:
            raw = entry.raw[:len(entry.raw) - lost] + tail
            if entry_ok(raw) and (tail != RTC_REC_ID[-lost:] or raw[-7:] == RTC_REC_ID):
                if raw != entry.raw:
                    entry.raw = raw
                    notes.append("%s: its last %d bytes mended" % (name(entry), lost))
                return

    def whole_at(at):
        return (looks_like_entry(data, at, end)
                and entry_ok(data[at:at + struct.unpack_from("<H", data, at)[0]]))

    def name(entry):
        return "%s %s" % (TYPES[entry.type], entry.title)
    while off + 4 <= end:
        lost = off & 3
        if lost and looks_like_entry(data, off - lost, end) and not looks_like_entry(data, off, end):
            notes.append("0x%x: an entry saved after the damage, no menu showed it" % (off - lost))
            off -= lost
        if looks_like_entry(data, off, end):
            size = struct.unpack_from("<H", data, off)[0]
            entries.append(Entry(data[off:off + size]))
            if (off + size) & 3:
                mend(entries[-1], (off + size) & 3)
            if notes and not entry_ok(entries[-1].raw):
                # behind an odd address the GBA read other sizes, and a later save went into this entry
                at = next((o for o in range(off + 4, off + size - HEADER)
                           if whole_at(o)), None)
                if at is not None:
                    notes.append("0x%x: %s is lost, a later save was written over it" % (off, name(entries.pop())))
                    off = at
                    continue
            off += size
            continue
        size = struct.unpack_from("<H", data, off)[0]
        if data[off - lost:off - lost + 8] == b"\0\0\0\0\xff\xff\xff\xff" if lost else not size:
            break                       # the end
        if data[off] == 1 and looks_like_entry(data, off + 1, end):
            size = 1                        # (one ROM: only the size's low byte is left)
        after = off + size
        if 0 < size and (looks_like_entry(data, after, end) or looks_like_entry(data, after & ~3, end)
                         or (after + 8 <= end and not any(data[after & ~3:(after & ~3) + 4]))):
            notes.append("0x%x: %d bytes left of an entry, removed" % (off, size))
            off = after
            continue
        at = next((o for o in range(off + 1, end - HEADER) if whole_at(o)), None)
        if at is None:
            notes.append("0x%x: not readable from here on" % off)
            break
        notes.append("0x%x: %d bytes not readable, left out" % (off, at - off))
        off = at
    if notes:                           # Satoru clears what is behind the end when it saves, so an entry there
        off = (off + 3) & ~3            # was written after the damage, too
        while off + HEADER <= end:
            if whole_at(off):
                size = struct.unpack_from("<H", data, off)[0]
                entries.append(Entry(data[off:off + size]))
                notes.append("0x%x: %s behind the end of the list, put back" % (off, name(entries[-1])))
                off += size
            else:
                off += 1
    return entries, notes


def blank(ram):
    return len(set(ram)) < 2


def count(n, what):
    return "%d %s%s" % (n, what, "" if n == 1 else "s")


def readable(data, end):
    """How many saves a Satoru without the repair finds: up to the first size that is no entry's."""
    off, found = 4, 0
    while off + HEADER <= end:
        size, type_ = struct.unpack_from("<HH", data, off)
        if size < HEADER or size & 3 or type_ not in TYPES or off + size > end:
            break
        found += type_ != CONFIGSAVE and entry_ok(data[off:off + size])
        off += size
    return found


def cmd_repair(a):
    data = open(a.satoru, "rb").read()
    if a.out and os.path.exists(a.out):
        if os.path.samefile(a.out, a.satoru):
            raise SystemExit("NEW.sav has to be another file: %s stays as it is" % a.satoru)
        if not a.force:
            raise SystemExit("%s is there already, nothing written: choose another name, or add --force to replace it"
                             % a.out)
    data, behind = finish_sd(data)
    if len(data) not in SAVE_START:
        raise SystemExit("a Satoru GBA save is 32KB, 64KB or 128KB, this one is %d bytes" % len(data))
    if struct.unpack_from("<I", data, 0)[0] not in (STATEID, STATEID2):
        raise SystemExit("no Satoru save in %s" % a.satoru)
    end = SAVE_START[len(data)]
    if b"CUT\xa5" in (data[at:at + 4] for at in ((end - 16, 0x7FF0) if end > 0x8000 else (end - 16,))):   # sram.c chain_note
        raise SystemExit("Satoru was switched off while it repaired this save itself: start Satoru once with it, "
                         "it goes on where it was. Nothing written")
    cfg = next((e for e in repair_entries(data, end)[0] if e.type == CONFIGSAVE), None)
    if cfg and cfg.owner and cfg.live_sram and len(data) == 0x10000:
        end = LIVE32_START              # a 32KB game's live cart RAM lies behind it
    entries, notes = repair_entries(data, end)
    if notes:                           # a game that did not find its cart RAM any more started a new one
        cfg = next((e for e in entries if e.type == CONFIGSAVE), None)
        for key in dict.fromkeys(e.checksum for e in entries if e.type == SRAMSAVE):
            same = [e for e in entries if e.type == SRAMSAVE and e.checksum == key and entry_ok(e.raw)]
            new = [(e, e.cart_ram()) for e in same[1:]]
            if cfg and cfg.owner == key and same:   # its live copy replaces the entry at the next start
                live = data[LIVE32_START:] if end == LIVE32_START else data[end:end + 0x2000]
                live = bytes(live[:same[0].uncompressed])
                if live != same[-1].cart_ram():
                    new.append((None, live))
            if blank(same[0].cart_ram() if same else b""):
                continue
            for e, ram in new:
                what = "cart RAM %s: %s" % (same[0].title, "a second one" if e else "the live copy")
                if a.older or blank(ram):
                    notes.append("%s, %s, removed" % (what, "empty" if blank(ram) else "newer"))
                    if e:
                        entries.remove(e)
                    else:
                        cfg.set_owner(0, 0)
                elif len(same) > 1:
                    notes.append("%s is newer, so Satoru uses it: the game may have started anew after the damage "
                                 "(--older keeps the first one)" % what)
    body = b"".join(bytes(e.raw) for e in entries)
    saves = [e for e in entries if e.type != CONFIGSAVE]
    bad = [e for e in saves if not entry_ok(e.raw)]
    for e in saves:
        print("  %-8s %-16s %5d bytes  %s" % (TYPES[e.type], e.title, e.size, "can't be read" if e in bad else "whole"))
    changed = notes or data[4:4 + len(body)] != body
    if changed:
        for n in notes:
            print("- " + (n if a.verbose or not n.startswith("0x") else n.split(": ", 1)[1]))
        if 4 + len(body) + 8 > end:
            raise SystemExit("the entries do not fit: nothing written")
        if a.out:
            start = data[:4] + body + struct.pack("<II", 0, 0xFFFFFFFF)
            open(a.out, "wb").write(start + bytes(end - len(start)) + data[end:] + behind)
        back = max(len(saves) - len(bad) - readable(data, end), 0)
        print("%s %s. What could not be saved after the damage is not in the file." % (count(back, "save"),
              "recovered" if a.out else "can be recovered"))
        print("wrote %s; %s is unchanged" % (a.out, a.satoru) if a.out else
              "nothing written: give a file name for the repaired save")
    else:
        print("no damage of the list: nothing to repair" + (", nothing written" if a.out else ""))
    if bad:
        print("note: %s can't be read, not by Satoru either. This can't be repaired; delete it in Satoru's menu"
              % count(len(bad), "save"))
    cfg = next((e for e in entries if e.type == CONFIGSAVE), None)
    if cfg and cfg.owner:               # up to v1.20 a save list that was exactly full put a 0 there (updatestates)
        for e in (e for e in saves if e.type == SRAMSAVE and e.checksum == cfg.owner and e not in bad):
            ram = e.cart_ram()
            live = data[LIVE32_START:] if end == LIVE32_START else data[end:end + 0x2000]
            live = bytes(live[:len(ram)])
            if ram and live and live[0] == 0 != ram[0] and live[1:] == ram[1:len(live)]:
                print("note: the first byte of %s's cart RAM is 0, its last packed copy has %d there. A save list that "
                      "was exactly full could do that up to v1.20. Nothing changed" % (e.title, ram[0]))


# ---------------------------------------------------------------- commands

def cmd_list(a):
    sav = SatoruSave(open(a.satoru, "rb").read())
    roms = {}
    for path in a.roms:
        rom = open(path, "rb").read()
        roms[rom_checksum(rom)] = os.path.basename(path)
        roms.setdefault(rom_checksum_old(rom), os.path.basename(path) + " (older key)")
    live = sav.live()
    print("%dKB GBA save, %d of %d bytes used" % (len(sav.data) // 1024,
          4 + sum(e.size for e in sav.entries) + 8, sav.save_start))
    for e in sav.entries:
        if e.type == CONFIGSAVE:
            continue
        extra = ""
        if e.type == SRAMSAVE and live and live[0] == e.checksum:
            extra = "  (live copy is newer)"
        print("  %-8s %-16s %5d bytes  checksum %08x%s%s" % (TYPES.get(e.type, "?"), e.title, e.size,
              e.checksum, ("  " + roms[e.checksum]) if e.checksum in roms else "", extra))


def cmd_export(a):
    sav = SatoruSave(open(a.satoru, "rb").read())
    rom = open(a.rom, "rb").read()
    ram = sav.cart_ram(rom)
    if ram is None:
        raise SystemExit("no cart RAM for %s (checksum %08x) in %s"
                         % (rom_title(rom).decode("latin-1"), rom_checksum(rom), a.satoru))
    want = cart_ram_size(rom)
    if rom[0x149] == 1:
        ram = ram[:0x800]               # 2KB carts: Satoru keeps 8KB
    elif want and want < len(ram):
        ram = ram[:want]
    clock = ""
    if cart_has_clock(rom) and not a.no_clock:
        now = int(time.time())
        cfg = sav.config()
        kept = cfg.rtc_get(rom_checksum(rom), sav.old_key(rom)) if cfg else None
        ents = sav.find_game(SRAMSAVE, rom)
        rec = ents[-1].rtc_rec() if ents and not kept else None
        if rec:                         # the slots hold other games: the one kept with the cart RAM
            kept = struct.unpack_from("<I", rec)[0], list(rec[4:9])
        if kept:
            then, regs = kept
            # the setting as of then (GBA cart clock, local time), or as last kept without one
            unix = then - 1 + EPOCH_2000 - (calendar.timegm(time.localtime(now)) - now) if then else now
            clock = ", clock as the game set it"
        else:
            regs, unix = clock_from_gba_time(now), now
            clock = ", clock from the local time"
        ram = ram + rtc_block(regs, unix)
    open(a.out, "wb").write(ram)
    print("wrote %s: %d bytes of cart RAM for %s%s" % (a.out, len(ram) - (48 if clock else 0),
          rom_title(rom).decode("latin-1"), clock))


def cmd_import(a):
    data = open(a.satoru, "rb").read()
    sav = SatoruSave(data)
    rom = open(a.rom, "rb").read()
    chk = rom_checksum(rom)
    size = cart_ram_size(rom)
    if not size:
        raise SystemExit("%s has no battery-backed cart RAM Satoru saves" % a.rom)
    if rom[0x149] in (4, 5):
        print("warning: this cart has more RAM than Satoru keeps (32KB)", file=sys.stderr)
    ram = open(a.save, "rb").read()
    expect = 0x800 if rom[0x149] == 1 else size
    if rom[0x149] == 5 and len(ram) in (0x10000, 0x10000 + 44, 0x10000 + 48):
        ram = mbc30_fold(ram[:0x10000]) + ram[0x10000:]  # 64KB of MBC30: 32KB and the clock block
    clock = None
    if len(ram) in (expect + 44, expect + 48):
        block = ram[expect:]
        ram = ram[:expect]
        if cart_has_clock(rom) and not a.no_clock:
            regs = [v & m for v, m in zip(struct.unpack_from("<5I", block), (0x3F, 0x3F, 0x1F, 0xFF, 0xC1))]
            unix = struct.unpack_from("<Q" if len(block) == 48 else "<I", block, 40)[0]
            now = int(time.time())
            clock = rtc_add_seconds(regs, now - unix), local_since_2000(now) + 1
        else:
            print("dropping the %d-byte clock block" % len(block))
    elif len(ram) != expect and not (size == 0x2000 and len(ram) == 0x800):
        raise SystemExit("%s is %d bytes; this cart's RAM is %d" % (a.save, len(ram), expect))
    ram = ram + bytes(size - len(ram))  # 2KB carts: Satoru keeps 8KB

    sav.settle()
    old = sav.find_game(SRAMSAVE, rom)
    rec = struct.pack("<I", clock[1]) + bytes(clock[0]) if clock else None
    new = make_sram_entry(ram, chk, rom_title(rom), old[-1] if old else None, rec)
    if old:
        sav.entries[sav.entries.index(old[-1])] = new
    else:
        sav.entries.append(new)
    if clock:
        regs, then = clock
        sav.config(create=True).rtc_put(chk, then, regs, sav.old_key(rom))
        print("clock: day %d, %02d:%02d:%02d%s" % (regs[3] | (regs[4] & 1) << 8, regs[2], regs[1], regs[0],
              " (halted)" if regs[4] & 0x40 else ""))
    states = sav.find_game(STATESAVE, rom)
    if states and a.delete_states:
        sav.entries = [e for e in sav.entries if e not in states]
        print("deleted %d saved state(s) of this game" % len(states))
    elif states:
        print("note: %d saved state(s) of this game hold older cart RAM; loading one brings it back "
              "(--delete-states removes them)" % len(states))
    out = sav.write()
    target = a.out or a.satoru
    if not a.out:
        shutil.copyfile(a.satoru, a.satoru + ".bak")
    open(target, "wb").write(out)
    print("wrote %s: %s's cart RAM (%d bytes) from %s" % (target, rom_title(rom).decode("latin-1"), size, a.save))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("list", help="what the GBA save holds")
    p.add_argument("satoru")
    p.add_argument("roms", nargs="*", help="ROMs to name the entries with")
    p.set_defaults(func=cmd_list)
    p = sub.add_parser("export", help="a game's cart RAM as a plain save")
    p.add_argument("satoru")
    p.add_argument("rom")
    p.add_argument("out")
    p.add_argument("--no-clock", action="store_true", help="no MBC3 clock block")
    p.set_defaults(func=cmd_export)
    p = sub.add_parser("import", help="a plain save into the GBA save")
    p.add_argument("satoru")
    p.add_argument("rom")
    p.add_argument("save")
    p.add_argument("--delete-states", action="store_true", help="remove this game's saved states")
    p.add_argument("--out", help="write here instead of rewriting SATORU.sav")
    p.add_argument("--no-clock", action="store_true", help="drop an MBC3 clock block")
    p.set_defaults(func=cmd_import)
    p = sub.add_parser("repair", help="entries an older version's Save menu damaged")
    p.add_argument("satoru")
    p.add_argument("out", nargs="?", help="write the repaired save here (default: only show what there is)")
    p.add_argument("--older", action="store_true", help="a game with two cart RAMs: keep the older one")
    p.add_argument("--force", action="store_true", help="replace NEW.sav if it is there already")
    p.add_argument("--verbose", action="store_true", help="show where in the save it was found")
    p.set_defaults(func=cmd_repair)
    a = ap.parse_args()
    try:
        a.func(a)
    except OSError as e:
        raise SystemExit("%s: %s" % (e.filename, e.strerror) if e.filename else str(e))


if __name__ == "__main__":
    main()
