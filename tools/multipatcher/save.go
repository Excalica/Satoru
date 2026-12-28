// Battery saves: Satoru keeps every game's cart RAM in the GBA save (the .sav of the flash cart
// or GBA emulator, 32KB or 64KB), LZO-packed and found by a checksum of the game's ROM. Other
// places keep a Game Boy save as plain cart RAM: real cartridges (dumped with GBxCart RW, Joey
// Jr, ...), the EverDrive GB, Game Boy emulators (.sav, .srm). This file converts between the two,
// as tools/satorusave.py does (the layout is src/sram.c's; see "Battery saves" in
// tools/gbtest/README.md). Nothing here depends on the system.
package main

import (
	"bytes"
	"encoding/binary"
	"errors"
	"fmt"
	"slices"
	"time"
)

const (
	stateID, stateID2                     = 0x57A731D8, 0x57A731D9
	stateSave, sramSave, configSave       = 0, 1, 2
	entryHeader                           = 48     // size, type, uncompressed size, frame, checksum, title[32]
	configSize                            = 160    // sram.c sizeof(configdata)
	live32Start                           = 0x8000 // a 32KB game's live cart RAM (64KB GBA SRAM, config live_sram)
	cfgRTC, rtcSlot                       = 20, 13 // config: two clock settings: checksum, GBA seconds since 2000 (+1), S M H DL DH
	rtcRecSize                            = 16     // at the end of a cart RAM entry (sram.c rtc_rec): seconds, S M H DL DH, 0 0 0, "RTC1"
	defaultPaletteBank, defaultMisc       = 1, 2<<2 | 3 // prefer GBC over SGB, autosleep off (main.c: some consoles don't wake from it)
	epoch2000                       int64 = 946684800 // 2000-01-01 00:00:00 UTC as a Unix time
)

var le = binary.LittleEndian

var rtcRecID = []byte("\x00\x00\x00RTC1")

// Errors of the save functions; the caller words them for the user.
var (
	errSaveSize    = errors.New("a Satoru GBA save is 32KB or 64KB")
	errSaveDamaged = errors.New("damaged GBA save")
	errSaveFull    = errors.New("the GBA save is full")
	errNoCartRAM   = errors.New("the game has no battery-backed cart RAM")
	errNotInSave   = errors.New("the GBA save holds no save of this game")
	errPlainSize   = errors.New("the plain save's size does not fit the game")
	errNoROM       = errors.New("not a Game Boy ROM")
)

// --- MBC3 clock

func cartHasClock(rom []byte) bool { return rom[0x147] == 0x0F || rom[0x147] == 0x10 }

// rtcTick: one second on an MBC3 clock, out-of-range values as on hardware (rtc.c rtc_tick).
func rtcTick(r *[5]int) {
	r[0]++
	if r[0] == 60 {
		r[0] = 0
		r[1]++
		if r[1] == 60 {
			r[1] = 0
			r[2]++
			if r[2] == 24 {
				r[2] = 0
				day := (r[3] | (r[4]&1)<<8) + 1
				if day == 512 {
					day, r[4] = 0, r[4]|0x80
				}
				r[3], r[4] = day&0xFF, (r[4]&^1)|day>>8
			} else if r[2] == 32 {
				r[2] = 0
			}
		} else if r[1] == 64 {
			r[1] = 0
		}
	} else if r[0] == 64 {
		r[0] = 0
	}
}

// rtcAddSeconds: the registers (S M H DL DH) after n seconds, unless halted (rtc.c rtc_add_seconds).
func rtcAddSeconds(r [5]int, n int64) [5]int {
	if r[4]&0x40 != 0 || n <= 0 {
		return r
	}
	for n > 0 && (r[0] >= 60 || r[1] >= 60 || r[2] >= 24) {
		rtcTick(&r)
		n--
	}
	day := int64(r[3] | (r[4]&1)<<8)
	total := int64(r[0]+60*r[1]+3600*r[2]) + n%86400
	days := day + n/86400 + total/86400
	total %= 86400
	r[0], r[1], r[2] = int(total%60), int(total/60%60), int(total/3600)
	if days >= 512 {
		r[4] |= 0x80
		days &= 511
	}
	r[3], r[4] = int(days&0xFF), (r[4]&^1)|int(days>>8)
	return r
}

// zoneOffset: seconds the local clock is ahead of UTC at now (the GBA cart's clock is taken to run
// on local time).
func zoneOffset(now time.Time) int64 {
	_, off := now.Zone()
	return int64(off)
}

// clockFromGBATime: the clock as Satoru starts it from the GBA cart's clock (rtc.c rtc_init).
func clockFromGBATime(now time.Time) [5]int {
	t := now.Unix() + zoneOffset(now) - epoch2000
	days, secs := t/86400, t%86400
	return [5]int{int(secs % 60), int(secs / 60 % 60), int(secs / 3600), int(days & 0xFF), int(days >> 8 & 1)}
}

// rtcBlock: the 48-byte clock block emulators (BGB, VBA-M, mGBA) and flash carts read after the
// cart RAM: the registers, the latched registers, a Unix time.
func rtcBlock(regs [5]int, unix int64) []byte {
	b := make([]byte, 48)
	for i, v := range regs {
		le.PutUint32(b[4*i:], uint32(v))
		le.PutUint32(b[20+4*i:], uint32(v))
	}
	le.PutUint64(b[40:], uint64(unix))
	return b
}

// --- LZO1X (minilzo's format)

func lzoDecompress(src []byte) (out []byte, err error) {
	defer func() { // a cut-off stream runs past the end of src
		if recover() != nil {
			out, err = nil, errSaveDamaged
		}
	}()
	ip, state := 0, 0
	length := func(base, mask int) int {
		t := int(src[ip]) & mask
		ip++
		if t == 0 {
			t = base
			for src[ip] == 0 {
				t += 255
				ip++
			}
			t += int(src[ip])
			ip++
		}
		return t
	}
	if src[0] > 17 {
		t := int(src[0]) - 17
		ip = 1
		out = append(out, src[ip:ip+t]...)
		ip += t
		state = t
		if t >= 4 {
			state = 4
		}
	}
	for {
		t := int(src[ip])
		var dist, ln, st int
		switch {
		case t >= 64:
			ip++
			dist = (t>>2)&7 + int(src[ip])<<3 + 1
			ip++
			ln, st = t>>5+1, t&3
		case t >= 32:
			ln = length(31, 31) + 2
			d := int(src[ip]) | int(src[ip+1])<<8
			ip += 2
			dist, st = d>>2+1, d&3
		case t >= 16:
			hi := (t & 8) << 11
			ln = length(7, 7) + 2
			d := int(src[ip]) | int(src[ip+1])<<8
			ip += 2
			dist, st = hi+d>>2, d&3
			if dist == 0 {
				return out, nil
			}
			dist += 0x4000
		default:
			ip++
			if state == 0 { // literal run
				if t == 0 {
					t = 15
					for src[ip] == 0 {
						t += 255
						ip++
					}
					t += int(src[ip])
					ip++
				}
				t += 3
				out = append(out, src[ip:ip+t]...)
				ip += t
				state = 4
				continue
			}
			if state < 4 { // 2-byte match after a short literal run
				dist, ln = t>>2+int(src[ip])<<2+1, 2
			} else { // 3-byte match after a long literal run
				dist, ln = t>>2+int(src[ip])<<2+2049, 3
			}
			ip++
			st = t & 3
		}
		if dist > len(out) {
			return nil, errSaveDamaged
		}
		for ; ln > 0; ln-- {
			out = append(out, out[len(out)-dist])
		}
		out = append(out, src[ip:ip+st]...)
		ip += st
		state = st
	}
}

// lzoCompress: a greedy LZO1X compressor; any minilzo lzo1x_decompress reads its output.
func lzoCompress(data []byte) []byte {
	n := len(data)
	var out []byte
	table := map[[3]byte]int{}
	lit := 0 // start of the pending literal run
	ip := 4  // the first run has at least 4 literals (or is the whole input)
	key := func(i int) [3]byte { return [3]byte{data[i], data[i+1], data[i+2]} }
	more := func(rest int) { // a length that did not fit its field
		for rest > 255 {
			rest -= 255
			out = append(out, 0)
		}
		out = append(out, byte(rest))
	}
	putLiterals := func(end int) {
		t := end - lit
		switch {
		case t == 0:
			return
		case len(out) == 0 && t <= 238:
			out = append(out, byte(17+t))
		case t <= 3:
			out[len(out)-2] |= byte(t) // stuffed into the previous match
		case t <= 18:
			out = append(out, byte(t-3))
		default:
			out = append(out, 0)
			more(t - 18)
		}
		out = append(out, data[lit:end]...)
	}
	for ip+3 <= n {
		k := key(ip)
		cand, ok := table[k]
		table[k] = ip
		if !ok || ip-cand > 0xBFFF {
			ip++
			continue
		}
		mLen := 3
		for ip+mLen < n && data[cand+mLen] == data[ip+mLen] {
			mLen++
		}
		mOff := ip - cand
		putLiterals(ip)
		switch {
		case mLen <= 8 && mOff <= 0x800:
			mOff--
			out = append(out, byte((mLen-1)<<5|(mOff&7)<<2), byte(mOff>>3))
		case mOff <= 0x4000:
			mOff--
			if mLen <= 33 {
				out = append(out, byte(32|(mLen-2)))
			} else {
				out = append(out, 32)
				more(mLen - 33)
			}
			out = append(out, byte(mOff<<2), byte(mOff>>6))
		default:
			mOff -= 0x4000
			hi := (mOff >> 11) & 8
			if mLen <= 9 {
				out = append(out, byte(16|hi|(mLen-2)))
			} else {
				out = append(out, byte(16|hi))
				more(mLen - 9)
			}
			out = append(out, byte(mOff<<2), byte(mOff>>6))
		}
		for k := ip + 1; k < ip+mLen && k < n-2; k++ {
			table[key(k)] = k
		}
		ip += mLen
		lit = ip
	}
	putLiterals(n)
	return append(out, 0x11, 0, 0) // end of stream
}

// --- Satoru's GBA save

// headerMix: sram.c header_mix: the header's title, maker code and CGB flag (0x134-0x143).
func headerMix(rom []byte) uint32 {
	var h uint32
	for _, b := range rom[0x134:0x144] {
		h = (h<<5 | h>>27) ^ uint32(b)
	}
	return h
}

// romChecksum: Satoru's key for a game (sram.c checksum_this): the 16KB part mixed with the header,
// so that games with the same first 16KB (Pokemon Gold/Silver) have their own saves.
func romChecksum(rom []byte) uint32 { return romChecksumOld(rom) ^ headerMix(rom) }

// romChecksumOld: the key of versions before 1.2 (checksum_this_old): 128 words, every 128 bytes
// of the first 16KB.
func romChecksumOld(rom []byte) uint32 {
	if len(rom) > 0x4000 {
		rom = rom[:0x4000]
	} else if len(rom) < 0x4000 {
		rom = append(append([]byte(nil), rom...), bytes.Repeat(rom[len(rom)-1:], 0x4000-len(rom))...)
	}
	var sum uint32
	for i := 0; i < 128; i++ {
		sum += le.Uint32(rom[i*128:])
	}
	return sum
}

func cString(b []byte) string {
	if i := bytes.IndexByte(b, 0); i >= 0 {
		b = b[:i]
	}
	r := make([]rune, len(b)) // Latin-1
	for i, c := range b {
		r[i] = rune(c)
	}
	return string(r)
}

// titleBytes: the game's title as its header has it, up to the first 0.
func titleBytes(rom []byte) []byte {
	b := rom[0x134:0x143]
	if i := bytes.IndexByte(b, 0); i >= 0 {
		b = b[:i]
	}
	return b
}

func romTitle(rom []byte) string { return cString(titleBytes(rom)) }

// cartRAMSize: bytes Satoru keeps for this cart's RAM (save_new_sram), or 0.
func cartRAMSize(rom []byte) int {
	switch rom[0x147] {
	case 5, 6, 0x22:
		return 512 // MBC2: 512 x 4 bits; MBC7: 256 or 512-byte EEPROM
	}
	switch rom[0x149] {
	case 1, 2:
		return 0x2000
	case 3, 4, 5: // 5 (64KB, MBC30: Japanese Pokemon Crystal) is kept as 32KB, banks 0-3 (cart.s)
		return 0x8000
	}
	return 0
}

// plainSize: bytes of the game's plain save: what Satoru keeps, but 2KB for a cart with 2KB.
func plainSize(rom []byte) int {
	if n := cartRAMSize(rom); n != 0x2000 || rom[0x149] != 1 {
		return n
	}
	return 0x800
}

// gameROM: a Game Boy ROM without a copier's header, or an error.
func gameROM(d []byte) ([]byte, error) {
	if !hasLogo(d, 0x104) && hasLogo(d, 0x304) {
		d = d[512:]
	}
	if !hasLogo(d, 0x104) || len(d) < 0x150 {
		return nil, errNoROM
	}
	return d, nil
}

type entry struct{ raw []byte }

func (e *entry) size() int         { return int(le.Uint16(e.raw)) }
func (e *entry) kind() int         { return int(le.Uint16(e.raw[2:])) }
func (e *entry) unpacked() int     { return int(le.Uint32(e.raw[4:])) }
func (e *entry) checksum() uint32  { return le.Uint32(e.raw[12:]) }
func (e *entry) title() string     { return cString(e.raw[16:48]) }
func (e *entry) liveSRAM() bool    { return e.raw[7] != 0 } // config entries
func (e *entry) owner() uint32     { return le.Uint32(e.raw[8:]) }
func (e *entry) slot(i int) []byte { return e.raw[cfgRTC+i*rtcSlot : cfgRTC+(i+1)*rtcSlot] }

// rtcGet: the game's kept clock setting: GBA seconds since 2000 + 1 (0: none) and the registers.
// checksums: the game's key, and its older key if it has one (rtc.c key_is_this).
func (e *entry) rtcGet(checksums ...uint32) (then uint32, regs [5]int, ok bool) {
	for i := 0; i < 2; i++ {
		s := e.slot(i)
		if chk := le.Uint32(s); chk != 0 && slices.Contains(checksums, chk) {
			for j := range regs {
				regs[j] = int(s[8+j])
			}
			return le.Uint32(s[4:]), regs, true
		}
	}
	return 0, regs, false
}

// rtcSetting: the game's setting in the slots as 9 bytes (seconds, registers), or nil.
func (e *entry) rtcSetting(checksum uint32) []byte {
	then, regs, ok := e.rtcGet(checksum)
	if !ok {
		return nil
	}
	return recBytes(then, regs)
}

func recBytes(then uint32, regs [5]int) []byte {
	rec := le.AppendUint32(nil, then)
	for _, v := range regs {
		rec = append(rec, byte(v))
	}
	return rec
}

// rtcPut keeps a game's clock setting, as the newest of the two (rtc.c rtc_persist); a slot under
// its older key (old, satoruSave.oldKey) goes.
func (e *entry) rtcPut(checksum, then uint32, regs [5]int, old ...uint32) {
	drop := append([]uint32{checksum}, old...)
	other := append([]byte(nil), e.slot(0)...)
	if slices.Contains(drop, le.Uint32(other)) {
		other = append([]byte(nil), e.slot(1)...)
	}
	s := e.slot(0)
	le.PutUint32(s, checksum)
	le.PutUint32(s[4:], then)
	for j, v := range regs {
		s[8+j] = byte(v)
	}
	copy(e.slot(1), other)
}

// rtcRec: a cart RAM entry's clock setting (sram.c rtc_rec): 9 bytes, seconds and registers, or nil.
func (e *entry) rtcRec() []byte {
	n := e.size()
	if n < entryHeader+rtcRecSize || n > len(e.raw) || !bytes.Equal(e.raw[n-7:n], rtcRecID) {
		return nil
	}
	return append([]byte(nil), e.raw[n-rtcRecSize:n-7]...)
}

func (e *entry) cartRAM() ([]byte, error) {
	ram, err := lzoDecompress(e.raw[entryHeader:e.size()])
	if err != nil {
		return nil, err
	}
	if len(ram) > e.unpacked() {
		ram = ram[:e.unpacked()]
	}
	return ram, nil
}

// makeSRAMEntry: a cart RAM entry; an old entry's header (title, frame count) is kept, like Satoru
// does, and the clock setting rec (9 bytes), else the old entry's (sram.c rtc_rec_add).
func makeSRAMEntry(ram []byte, checksum uint32, title []byte, old *entry, rec []byte) *entry {
	packed := lzoCompress(ram)
	size := (entryHeader + len(packed) + 3) &^ 3
	if rec == nil && old != nil {
		rec = old.rtcRec()
	}
	full := size
	if rec != nil {
		full += rtcRecSize
	}
	raw := make([]byte, full)
	if old != nil {
		copy(raw, old.raw[:entryHeader])
	} else {
		if len(title) > 15 {
			title = title[:15]
		}
		copy(raw[16:], title)
	}
	le.PutUint16(raw, uint16(full))
	le.PutUint16(raw[2:], sramSave)
	le.PutUint32(raw[4:], uint32(len(ram)))
	le.PutUint32(raw[12:], checksum)
	copy(raw[entryHeader:], packed)
	if rec != nil {
		copy(raw[size:], rec)
		copy(raw[size+9:], rtcRecID)
	}
	return &entry{raw}
}

// satoruSave: a GBA save taken apart. A file longer than 64KB (some carts and emulators keep
// 128KB) is the 64KB the GBA sees, and the rest is carried along untouched (but for finishSD).
type satoruSave struct {
	data      []byte // the 32KB or 64KB of GBA SRAM
	tail      []byte
	saveStart int // end of the saves; the live cart RAM follows
	entries   []*entry
}

// isSatoruSave: the file starts like a GBA save Satoru (or Goomba, whose layout this is) has written.
func isSatoruSave(d []byte) bool {
	return (len(d) == 0x8000 || len(d) >= 0x10000) && (le.Uint32(d) == stateID || le.Uint32(d) == stateID2)
}

func parseSave(file []byte) (*satoruSave, error) {
	s := &satoruSave{}
	switch {
	case len(file) == 0x8000:
		s.data, s.saveStart = append([]byte(nil), file...), 0x6000
	case len(file) >= 0x10000:
		file = finishSD(file)
		s.data, s.tail, s.saveStart = append([]byte(nil), file[:0x10000]...), file[0x10000:], 0xE000
	default:
		return nil, errSaveSize
	}
	if id := le.Uint32(s.data); id != stateID && id != stateID2 {
		return s, nil // blank: Satoru initialises it on first use
	}
	for off := 4; off+entryHeader <= s.saveStart; {
		size := int(le.Uint16(s.data[off:]))
		if size == 0 {
			break
		}
		if size < entryHeader || off+size > s.saveStart {
			return nil, errSaveDamaged
		}
		s.entries = append(s.entries, &entry{append([]byte(nil), s.data[off:off+size]...)})
		off += size
	}
	return s, nil
}

func (s *satoruSave) config(create bool) *entry {
	for _, e := range s.entries {
		if e.kind() == configSave {
			return e
		}
	}
	if !create {
		return nil
	}
	// Satoru's configtemplate with its start-up settings (readconfig takes every field): an
	// all-zero config would set the game mode to GB, and GBC-only games crash in it
	raw := make([]byte, configSize) // all of it: a full save has no room for it to grow
	le.PutUint16(raw, configSize)
	le.PutUint16(raw[2:], configSave)
	copy(raw[16:], "CFG")
	raw[5], raw[6] = defaultPaletteBank, defaultMisc
	cfg := &entry{raw}
	s.entries = append([]*entry{cfg}, s.entries...)
	return cfg
}

// find: the newest entry of a kind for a game, or nil.
func (s *satoruSave) find(kind int, checksum uint32) *entry {
	for i := len(s.entries) - 1; i >= 0; i-- {
		if e := s.entries[i]; e.kind() == kind && e.checksum() == checksum {
			return e
		}
	}
	return nil
}

// findGame: the game's entries of a kind; else an older version's, keyed by romChecksumOld, with
// the game's title (sram.c findgame).
func (s *satoruSave) findGame(kind int, rom []byte) []*entry {
	var ents []*entry
	match := func(chk uint32, title bool) {
		for _, e := range s.entries {
			if e.kind() == kind && e.checksum() == chk && (!title || e.title() == romTitle(rom)) {
				ents = append(ents, e)
			}
		}
	}
	match(romChecksum(rom), false)
	if len(ents) == 0 && romChecksumOld(rom) != romChecksum(rom) {
		match(romChecksumOld(rom), true)
	}
	return ents
}

// lastGame: the newest of the game's entries of a kind (findGame), or nil.
func (s *satoruSave) lastGame(kind int, rom []byte) *entry {
	if ents := s.findGame(kind, rom); len(ents) > 0 {
		return ents[len(ents)-1]
	}
	return nil
}

// oldKey: the game's older key (romChecksumOld) for its clock slot; none when an entry under that
// key has another title: then the key is another game's with the same first 16KB (sram.c
// old_key_is_this), whose slot stays.
func (s *satoruSave) oldKey(rom []byte) []uint32 {
	old, title := romChecksumOld(rom), romTitle(rom)
	for _, e := range s.entries {
		if t := []rune(e.title()); e.kind() != configSave && e.checksum() == old && string(t[:min(len(t), 15)]) != title {
			return nil
		}
	}
	return []uint32{old}
}

// clock: the game's kept clock setting: from the config's slots (its key or its older key), else
// the one kept with its cart RAM entry (the slots hold other games).
func (s *satoruSave) clock(rom []byte) (then uint32, regs [5]int, ok bool) {
	if cfg := s.config(false); cfg != nil {
		if then, regs, ok = cfg.rtcGet(append([]uint32{romChecksum(rom)}, s.oldKey(rom)...)...); ok {
			return
		}
	}
	if e := s.lastGame(sramSave, rom); e != nil {
		if rec := e.rtcRec(); rec != nil {
			for j := range regs {
				regs[j] = int(rec[4+j])
			}
			return le.Uint32(rec), regs, true
		}
	}
	return 0, regs, false
}

// live: the game that owns the live cart RAM area, and the area; ok false: nobody does.
func (s *satoruSave) live() (owner uint32, area []byte, ok bool) {
	cfg := s.config(false)
	if cfg == nil || cfg.owner() == 0 {
		return 0, nil, false
	}
	if cfg.liveSRAM() && len(s.data) == 0x10000 {
		return cfg.owner(), s.data[live32Start:], true
	}
	return cfg.owner(), s.data[s.saveStart : s.saveStart+0x2000], true
}

// cartRAM: the game's cart RAM: its live copy if it owns it (newer), else its packed entry.
func (s *satoruSave) cartRAM(rom []byte) ([]byte, error) {
	e := s.lastGame(sramSave, rom)
	if e == nil {
		return nil, errNotInSave
	}
	if owner, area, ok := s.live(); ok && (owner == e.checksum() || owner == romChecksum(rom)) {
		if n := e.unpacked(); n < len(area) {
			area = area[:n]
		}
		return append([]byte(nil), area...), nil
	}
	return e.cartRAM()
}

// settle packs the live owner's cart RAM into its entry and releases it, as Satoru does at boot.
func (s *satoruSave) settle() {
	owner, area, ok := s.live()
	if !ok {
		return
	}
	if old := s.find(sramSave, owner); old != nil {
		if n := old.unpacked(); n < len(area) {
			area = area[:n]
		}
		fresh := makeSRAMEntry(area, old.checksum(), nil, old, s.config(false).rtcSetting(old.checksum()))
		for i, e := range s.entries {
			if e == old {
				s.entries[i] = fresh
			}
		}
	}
	cfg := s.config(false)
	le.PutUint32(cfg.raw[8:], 0)
	cfg.raw[7] = 0
	for i := s.saveStart; i < len(s.data); i++ {
		s.data[i] = 0
	}
}

func (s *satoruSave) used() int {
	n := 4 + 8
	for _, e := range s.entries {
		n += len(e.raw)
	}
	return n
}

// file: the save as a file again.
func (s *satoruSave) file() ([]byte, error) {
	if s.used() > s.saveStart {
		return nil, errSaveFull
	}
	out := make([]byte, 0, len(s.data)+len(s.tail))
	out = le.AppendUint32(out, stateID)
	for _, e := range s.entries {
		out = append(out, e.raw...)
	}
	out = le.AppendUint32(out, 0)
	out = le.AppendUint32(out, 0xFFFFFFFF)
	out = append(out, make([]byte, s.saveStart-len(out))...)
	out = append(out, s.data[s.saveStart:]...)
	return append(out, s.tail...), nil
}

// --- the conversions

// saveLine: one entry of a GBA save, for a list.
type saveLine struct {
	kind     int
	title    string
	size     int
	checksum uint32
	live     bool // cart RAM whose live copy is newer than the entry
}

// listSave: what the GBA save holds besides the settings, and how full it is.
func listSave(file []byte) (lines []saveLine, used, room int, err error) {
	s, err := parseSave(file)
	if err != nil {
		return nil, 0, 0, err
	}
	owner, _, ok := s.live()
	for _, e := range s.entries {
		if e.kind() != configSave {
			lines = append(lines, saveLine{e.kind(), e.title(), e.size(), e.checksum(),
				e.kind() == sramSave && ok && owner == e.checksum()})
		}
	}
	return lines, s.used(), s.saveStart, nil
}

// exported: what exportSave made.
type exported struct {
	plain   []byte
	ramSize int // bytes of cart RAM in it; a clock block may follow
	clock   int // 0 none, 1 as the game set it in Satoru, 2 started from this computer's local time
}

// exportSave: the game's cart RAM out of a GBA save, as a plain save. For a cart with a clock
// (MBC3 with timer) and withClock, the 48-byte clock block follows: the clock as the game set it
// in Satoru (kept in the config), or else as Satoru starts it from the GBA cart's clock, taken
// here from now's local time; the block's timestamp lets the reader add the time since.
func exportSave(file, rom []byte, withClock bool, now time.Time) (exported, error) {
	var x exported
	rom, err := gameROM(rom)
	if err != nil {
		return x, err
	}
	s, err := parseSave(file)
	if err != nil {
		return x, err
	}
	ram, err := s.cartRAM(rom)
	if err != nil {
		return x, err
	}
	if want := plainSize(rom); want != 0 && want < len(ram) {
		ram = ram[:want] // 2KB carts: Satoru keeps 8KB
	}
	x.ramSize = len(ram)
	if cartHasClock(rom) && withClock {
		regs, unix := clockFromGBATime(now), now.Unix()
		x.clock = 2
		if then, kept, ok := s.clock(rom); ok {
			regs, x.clock = kept, 1
			if then != 0 { // the setting as of then (GBA cart clock, local time)
				unix = int64(then) - 1 + epoch2000 - zoneOffset(now)
			}
		}
		ram = append(ram, rtcBlock(regs, unix)...)
	}
	x.plain = ram
	return x, nil
}

// importOptions: how importSave treats what comes with the cart RAM.
type importOptions struct {
	clock        bool // take a clock block as the game's clock setting
	deleteStates bool // remove the game's saved states (they hold older cart RAM)
	newSize      int  // bytes of a new GBA save, when there is none yet (0: 64KB)
}

// imported: what importSave did.
type imported struct {
	file         []byte // the new GBA save
	ramSize      int
	fromSatoru   bool   // the source was itself a GBA save of Satoru (or Goomba)
	clock        bool   // a clock setting was taken
	regs         [5]int // it, advanced to now
	clockDropped bool   // a clock block was left out
	padded, cut  bool   // the plain save was shorter or longer than the cart's RAM
	bigRAM       bool   // the cart has more RAM than Satoru keeps (32KB)
	states       int    // the game's saved states in the GBA save (deleted, with deleteStates)
	created      bool   // there was no GBA save: a new one was made
}

// plainRAM: the cart RAM in a plain save of whatever a tool wrote: exactly the cart's RAM, that
// with a 44- or 48-byte clock block, a longer file (padded to a rounder size) or a shorter one
// with a size carts have (the unused banks left out). A longer file may have the clock block too.
func plainRAM(plain []byte, expect int) (ram, block []byte, padded, cut bool, err error) {
	n := len(plain)
	switch {
	case n == expect:
		return plain, nil, false, false, nil
	case n == expect+44 || n == expect+48:
		return plain[:expect], plain[expect:], false, false, nil
	case n > expect && n%expect == 0:
		return plain[:expect], nil, false, true, nil
	case n < expect && n >= 512 && n&(n-1) == 0:
		return plain, nil, true, false, nil
	}
	for _, b := range [2]int{44, 48} { // a longer file with a clock block (64KB of MBC30)
		if m := n - b; m > expect && m%expect == 0 {
			return plain[:expect], plain[m:], false, true, nil
		}
	}
	return nil, nil, false, false, errPlainSize
}

// mbc30Fold: 64KB of MBC30 cart RAM as the 32KB Satoru keeps: banks 0-3, and what Pokemon Crystal (J)
// has in banks 4 and 5 in the part of bank 3 the game leaves alone (mappers.s mbc30_map).
func mbc30Fold(ram []byte) []byte {
	out := append([]byte(nil), ram[:0x8000]...)
	copy(out[0x6FE0:0x7020], ram[0x8000:0x8040]) // bank 4 $A000-$A03F
	copy(out[0x7020:0x7030], ram[0x8600:0x8610]) // bank 4 $A600-$A60F
	copy(out[0x7030:0x7140], ram[0xA000:0xA110]) // bank 5 $A000-$A10F
	return out
}

// importSave: a save into a GBA save (file; empty: a new one). The source is a plain save, or
// another GBA save of Satoru or Goomba that holds the game. The game's live copy in the GBA save,
// if any, is settled first, so nothing newer overwrites what comes in. Saved states of the game
// hold their own copy of cart RAM: loading an older state brings the older save back.
func importSave(file, rom, source []byte, opt importOptions, now time.Time) (imported, error) {
	var m imported
	rom, err := gameROM(rom)
	if err != nil {
		return m, err
	}
	chk := romChecksum(rom)
	size := cartRAMSize(rom)
	if size == 0 {
		return m, errNoCartRAM
	}
	m.bigRAM = rom[0x149] == 4 || rom[0x149] == 5
	if len(file) == 0 {
		m.created = true
		file = make([]byte, 0x10000)
		if opt.newSize == 0x8000 {
			file = file[:0x8000]
		}
	}
	s, err := parseSave(file)
	if err != nil {
		return m, err
	}

	var ram []byte
	var regs [5]int
	var then uint32
	if isSatoruSave(source) {
		from, err := parseSave(source)
		if err != nil {
			return m, err
		}
		if ram, err = from.cartRAM(rom); err != nil {
			return m, err
		}
		m.fromSatoru = true
		if cartHasClock(rom) {
			if t, r, ok := from.clock(rom); ok {
				then, regs, m.clock = t, r, opt.clock
				m.clockDropped = !opt.clock
			}
		}
	} else {
		var block []byte
		if ram, block, m.padded, m.cut, err = plainRAM(source, plainSize(rom)); err != nil {
			return m, err
		}
		if rom[0x149] == 5 && len(source) >= 0x10000 {
			ram = mbc30Fold(source)
		}
		if block != nil && cartHasClock(rom) && opt.clock {
			for i, mask := range [5]uint32{0x3F, 0x3F, 0x1F, 0xFF, 0xC1} {
				regs[i] = int(le.Uint32(block[4*i:]) & mask)
			}
			unix := int64(le.Uint32(block[40:]))
			if len(block) == 48 {
				unix = int64(le.Uint64(block[40:]))
			}
			regs = rtcAddSeconds(regs, now.Unix()-unix)
			then = uint32(now.Unix() + zoneOffset(now) - epoch2000 + 1)
			m.clock = true
		} else {
			m.clockDropped = block != nil
		}
	}
	if len(ram) > size {
		ram = ram[:size]
	}
	ram = append(append([]byte(nil), ram...), make([]byte, size-len(ram))...) // 2KB carts: Satoru keeps 8KB
	m.ramSize, m.regs = size, regs

	s.settle()
	old := s.lastGame(sramSave, rom)
	var rec []byte
	if m.clock {
		rec = recBytes(then, regs)
	}
	fresh := makeSRAMEntry(ram, chk, titleBytes(rom), old, rec)
	if old == nil {
		s.entries = append(s.entries, fresh)
	} else {
		for i, e := range s.entries {
			if e == old {
				s.entries[i] = fresh
			}
		}
	}
	if m.clock {
		s.config(true).rtcPut(chk, then, regs, s.oldKey(rom)...)
	}
	states := s.findGame(stateSave, rom)
	m.states = len(states)
	if opt.deleteStates && m.states > 0 {
		keep := s.entries[:0]
		for _, e := range s.entries {
			if !slices.Contains(states, e) {
				keep = append(keep, e)
			}
		}
		s.entries = keep
	}
	m.file, err = s.file()
	return m, err
}

// clockText: an MBC3 clock's registers, for a message.
func clockText(r [5]int) string {
	return fmt.Sprintf("%d, %02d:%02d:%02d", r[3]|(r[4]&1)<<8, r[2], r[1], r[0])
}
