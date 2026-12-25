package main

import (
	"bytes"
	"math/rand"
	"os"
	"os/exec"
	"path/filepath"
	"testing"
	"time"
)

// saveGame: a Game Boy ROM with the cart type and RAM size code given.
func saveGame(cart, ram byte, title string) []byte {
	g := fakeGame(1, 0x10000, 0x33)
	copy(g[0x134:0x143], make([]byte, 15))
	copy(g[0x134:0x143], title)
	g[0x147], g[0x149] = cart, ram
	for i := 0x150; i < 0x4000; i++ { // something for the checksum to tell games apart by
		g[i] = byte(i) ^ title[0]
	}
	fixHeader(g)
	return g
}

func pattern(n int, seed int64) []byte {
	r := rand.New(rand.NewSource(seed))
	d := make([]byte, n)
	for i := 0; i < n; {
		run := 1 + r.Intn(300)
		b := byte(r.Intn(256))
		for ; run > 0 && i < n; run-- { // runs and noise: both of LZO's paths
			d[i] = b
			if r.Intn(24) == 0 {
				d[i] = byte(r.Intn(256))
			}
			i++
		}
	}
	return d
}

var noon = time.Date(2026, 11, 30, 12, 0, 0, 0, time.FixedZone("", 3600))

func TestLZO(t *testing.T) {
	r := rand.New(rand.NewSource(1))
	noise := make([]byte, 5000)
	r.Read(noise)
	far := append(append(append([]byte(nil), noise...), make([]byte, 0x9000)...), noise...) // a match 0x9000+ back
	for name, d := range map[string][]byte{
		"empty":  {},
		"one":    {7},
		"three":  {1, 2, 3},
		"zeros":  make([]byte, 0x8000),
		"ff":     bytes.Repeat([]byte{0xFF}, 0x2000),
		"noise":  noise,
		"mixed":  pattern(0x8000, 2),
		"mixed2": pattern(0x2000, 3),
		"far":    far,
		"text":   bytes.Repeat([]byte("the quick brown fox "), 300),
	} {
		packed := lzoCompress(d)
		back, err := lzoDecompress(packed)
		if err != nil || !bytes.Equal(back, d) {
			t.Errorf("%s: %d bytes came back as %d, %v", name, len(d), len(back), err)
		}
	}
	if _, err := lzoDecompress(lzoCompress(noise)[:100]); err != errSaveDamaged {
		t.Errorf("a cut stream: %v", err)
	}
	if _, err := lzoDecompress(nil); err != errSaveDamaged {
		t.Errorf("nothing: %v", err)
	}
}

func TestImportExport(t *testing.T) {
	for name, c := range map[string]struct {
		cart, ram byte
		plain     int
	}{
		"MBC2":          {0x06, 0, 512},
		"MBC1 2KB":      {0x03, 1, 0x800},
		"MBC5 8KB":      {0x1B, 2, 0x2000},
		"MBC5 32KB":     {0x1B, 3, 0x8000},
		"MBC5 128KB":    {0x1B, 4, 0x8000},
		"MBC3 no clock": {0x13, 3, 0x8000},
	} {
		for _, size := range []int{0x8000, 0x10000} {
			rom := saveGame(c.cart, c.ram, "GAME")
			ram := pattern(c.plain, 5)
			m, err := importSave(nil, rom, ram, importOptions{newSize: size}, noon)
			if err != nil {
				t.Errorf("%s into %d: %v", name, size, err)
				continue
			}
			if len(m.file) != size || !m.created || m.padded || m.cut || m.clock || m.bigRAM != (c.ram == 4) {
				t.Errorf("%s into %d: %+v", name, size, m)
			}
			x, err := exportSave(m.file, rom, true, noon)
			if err != nil || !bytes.Equal(x.plain, ram) || x.clock != 0 {
				t.Errorf("%s out of %d: %d bytes, %v", name, size, len(x.plain), err)
			}
		}
	}
}

func TestSeveralGames(t *testing.T) {
	a, b := saveGame(0x1B, 3, "ALPHA"), saveGame(0x06, 0, "BETA")
	ramA, ramB := pattern(0x8000, 6), pattern(512, 7)
	m, err := importSave(nil, a, ramA, importOptions{}, noon)
	if err != nil {
		t.Fatal(err)
	}
	m, err = importSave(m.file, b, ramB, importOptions{}, noon)
	if err != nil || m.created {
		t.Fatal(err, m.created)
	}
	lines, used, room, err := listSave(m.file)
	if err != nil || len(lines) != 2 || lines[0].title != "ALPHA" || lines[1].title != "BETA" || room != 0xE000 || used <= 0 {
		t.Fatalf("%+v %d %d %v", lines, used, room, err)
	}
	// a newer save of the first replaces its entry and leaves the other alone
	ramA2 := pattern(0x8000, 8)
	m, err = importSave(m.file, a, ramA2, importOptions{}, noon)
	if err != nil {
		t.Fatal(err)
	}
	if lines, _, _, _ := listSave(m.file); len(lines) != 2 {
		t.Errorf("%d entries", len(lines))
	}
	if x, err := exportSave(m.file, a, false, noon); err != nil || !bytes.Equal(x.plain, ramA2) {
		t.Error("first game", err)
	}
	if x, err := exportSave(m.file, b, false, noon); err != nil || !bytes.Equal(x.plain, ramB) {
		t.Error("second game", err)
	}
	if _, err := exportSave(m.file, saveGame(0x1B, 3, "GAMMA"), false, noon); err != errNotInSave {
		t.Errorf("a game not in it: %v", err)
	}
	// out of one GBA save into another
	m2, err := importSave(nil, b, m.file, importOptions{newSize: 0x8000}, noon)
	if err != nil || !m2.fromSatoru {
		t.Fatal(err)
	}
	if x, err := exportSave(m2.file, b, false, noon); err != nil || !bytes.Equal(x.plain, ramB) {
		t.Error("from another GBA save", err)
	}
	if _, err := importSave(nil, saveGame(0x1B, 3, "GAMMA"), m.file, importOptions{}, noon); err != errNotInSave {
		t.Errorf("a GBA save without the game: %v", err)
	}
	// a 128KB file: the first 64KB are the save, the rest stays
	long := append(append([]byte(nil), m.file...), bytes.Repeat([]byte{0xEE}, 0x10000)...)
	m3, err := importSave(long, b, pattern(512, 9), importOptions{}, noon)
	if err != nil || len(m3.file) != 0x20000 || !bytes.Equal(m3.file[0x10000:], long[0x10000:]) {
		t.Error("128KB file", err)
	}
}

// owned: a GBA save as Satoru leaves it at power-off: the game owns the live area, which is newer
// than its packed entry.
func owned(t *testing.T, rom, packed, live []byte, size int) []byte {
	m, err := importSave(nil, rom, packed, importOptions{newSize: size}, noon)
	if err != nil {
		t.Fatal(err)
	}
	s, _ := parseSave(m.file)
	cfg := s.config(true)
	le.PutUint32(cfg.raw[8:], romChecksum(rom))
	at := s.saveStart
	if len(live) == 0x8000 {
		cfg.raw[7], at = 1, live32Start
	}
	file, err := s.file()
	if err != nil || s.used() > at {
		t.Fatal(err, s.used())
	}
	copy(file[at:], live)
	return file
}

func TestNewConfig(t *testing.T) {
	s, err := parseSave(make([]byte, 0x8000))
	if err != nil {
		t.Fatal(err)
	}
	cfg := s.config(true)
	if len(cfg.raw) != 160 || cfg.size() != 160 || cfg.raw[6]&3 != 3 {
		t.Errorf("a new config: %d bytes, size %d, misc %d; want 160, 160 and autosleep off (3)", len(cfg.raw), cfg.size(), cfg.raw[6])
	}
}

func TestLiveCopy(t *testing.T) {
	small, big := saveGame(0x1B, 2, "SMALL"), saveGame(0x1B, 3, "BIG")
	for name, c := range map[string]struct {
		rom  []byte
		n    int
		size int
	}{
		"8KB in 32KB":  {small, 0x2000, 0x8000},
		"8KB in 64KB":  {small, 0x2000, 0x10000},
		"32KB in 64KB": {big, 0x8000, 0x10000},
	} {
		old, live := pattern(c.n, 10), pattern(c.n, 11)
		file := owned(t, c.rom, old, live, c.size)
		if lines, _, _, _ := listSave(file); len(lines) != 1 || !lines[0].live {
			t.Errorf("%s: not listed as live", name)
		}
		x, err := exportSave(file, c.rom, false, noon)
		if err != nil || !bytes.Equal(x.plain, live) {
			t.Errorf("%s: export does not give the live copy, %v", name, err)
		}
		// another game's save comes in: the owner's live copy is packed, not lost
		other := saveGame(0x06, 0, "OTHER")
		m, err := importSave(file, other, pattern(512, 12), importOptions{}, noon)
		if err != nil {
			t.Fatalf("%s: %v", name, err)
		}
		s, _ := parseSave(m.file)
		if _, _, ok := s.live(); ok {
			t.Errorf("%s: still owned", name)
		}
		if !bytes.Equal(m.file[s.saveStart:], make([]byte, len(m.file)-s.saveStart)) {
			t.Errorf("%s: live area not cleared", name)
		}
		if x, err := exportSave(m.file, c.rom, false, noon); err != nil || !bytes.Equal(x.plain, live) {
			t.Errorf("%s: the owner's save after another import, %v", name, err)
		}
		// the owner's own save comes in: it wins over the live copy
		mine := pattern(c.n, 13)
		m, err = importSave(file, c.rom, mine, importOptions{}, noon)
		if err != nil {
			t.Fatal(err)
		}
		if x, err := exportSave(m.file, c.rom, false, noon); err != nil || !bytes.Equal(x.plain, mine) {
			t.Errorf("%s: import over the live copy, %v", name, err)
		}
	}
}

func TestPlainSizes(t *testing.T) {
	rom8, rom32, rom2, mbc2 := saveGame(0x1B, 2, "EIGHT"), saveGame(0x1B, 3, "THIRTY"), saveGame(0x03, 1, "TWO"), saveGame(0x06, 0, "MBC2")
	for name, c := range map[string]struct {
		rom         []byte
		n           int
		padded, cut bool
		err         error
	}{
		"32KB file for 8KB":    {rom8, 0x8000, false, true, nil},
		"8KB file for 32KB":    {rom32, 0x2000, true, false, nil},
		"8KB file for 2KB":     {rom2, 0x2000, false, true, nil},
		"8KB file for MBC2":    {mbc2, 0x2000, false, true, nil},
		"2KB file for 8KB":     {rom8, 0x800, true, false, nil},
		"odd size":             {rom8, 0x2000 + 100, false, false, errPlainSize},
		"short and odd":        {rom32, 3000, false, false, errPlainSize},
		"nearly nothing":       {rom8, 16, false, false, errPlainSize},
		"exact with 48 clock":  {rom8, 0x2000 + 48, false, false, nil}, // no clock in the cart: dropped
		"exact with 44 clock":  {rom8, 0x2000 + 44, false, false, nil},
		"empty file for 8KB":   {rom8, 0, false, false, errPlainSize},
		"128KB file for 32KB":  {rom32, 0x20000, false, true, nil},
		"64KB file for 32KB":   {rom32, 0x10000, false, true, nil},
		"exact 32KB for 32KB":  {rom32, 0x8000, false, false, nil},
		"exact 512 for MBC2":   {mbc2, 512, false, false, nil},
		"256 bytes for MBC2":   {mbc2, 256, false, false, errPlainSize},
		"1KB file for 8KB":     {rom8, 0x400, true, false, nil},
		"48 bytes over 32KB":   {rom32, 0x8000 + 48, false, false, nil},
		"clock block and more": {rom32, 0x8000 + 49, false, false, errPlainSize},
	} {
		plain := pattern(c.n, 14)
		if c.n >= 4 {
			plain[0] = 0 // not a GBA save's first bytes
		}
		m, err := importSave(nil, c.rom, plain, importOptions{clock: true}, noon)
		if err != c.err {
			t.Errorf("%s: %v", name, err)
			continue
		}
		if err != nil {
			continue
		}
		if m.padded != c.padded || m.cut != c.cut || m.clock {
			t.Errorf("%s: %+v", name, m)
		}
		x, _ := exportSave(m.file, c.rom, true, noon)
		want := plainSize(c.rom)
		n := min(c.n, want)
		if len(x.plain) != want || !bytes.Equal(x.plain[:n], plain[:n]) || !bytes.Equal(x.plain[n:], make([]byte, want-n)) {
			t.Errorf("%s: comes back as %d bytes", name, len(x.plain))
		}
	}
	if _, err := importSave(nil, saveGame(0x00, 0, "NORAM"), make([]byte, 0x2000), importOptions{}, noon); err != errNoCartRAM {
		t.Errorf("a cart without RAM: %v", err)
	}
	if _, err := importSave(make([]byte, 1000), rom8, make([]byte, 0x2000), importOptions{}, noon); err != errSaveSize {
		t.Errorf("a GBA save of 1000 bytes: %v", err)
	}
	if _, err := importSave(nil, []byte("not a ROM"), make([]byte, 0x2000), importOptions{}, noon); err != errNoROM {
		t.Errorf("no ROM: %v", err)
	}
	// a ROM with a copier's header is the same game
	m, _ := importSave(nil, rom8, pattern(0x2000, 15), importOptions{}, noon)
	if x, err := exportSave(m.file, append(make([]byte, 512), rom8...), false, noon); err != nil || !bytes.Equal(x.plain, pattern(0x2000, 15)) {
		t.Errorf("ROM with a copier header: %v", err)
	}
}

func TestClock(t *testing.T) {
	rom := saveGame(0x10, 3, "CLOCK")
	ram := pattern(0x8000, 16)
	// day 300, 23:59:50, written 20 seconds before noon
	block := rtcBlock([5]int{50, 59, 23, 300 & 0xFF, 300 >> 8}, noon.Unix()-20)
	for _, n := range []int{44, 48} {
		m, err := importSave(nil, rom, append(append([]byte(nil), ram...), block[:n]...), importOptions{clock: true}, noon)
		if err != nil || !m.clock || m.clockDropped {
			t.Fatalf("%d: %v %+v", n, err, m)
		}
		if m.regs != [5]int{10, 0, 0, 301 & 0xFF, 1} {
			t.Errorf("%d: clock %v", n, m.regs)
		}
		// out again an hour and a half later: the setting as of the import, stamped with that time
		later := noon.Add(90 * time.Minute)
		x, err := exportSave(m.file, rom, true, later)
		if err != nil || x.clock != 1 || x.ramSize != 0x8000 || len(x.plain) != 0x8000+48 || !bytes.Equal(x.plain[:0x8000], ram) {
			t.Fatalf("%d: export %v %+v", n, err, x.clock)
		}
		b := x.plain[0x8000:]
		if !bytes.Equal(b[:20], rtcBlock(m.regs, 0)[:20]) || int64(le.Uint64(b[40:])) != noon.Unix() {
			t.Errorf("%d: block % x", n, b)
		}
		// and into a fresh save: the clock has run on
		m2, err := importSave(nil, rom, x.plain, importOptions{clock: true}, later)
		if err != nil || m2.regs != [5]int{10, 30, 1, 301 & 0xFF, 1} {
			t.Errorf("%d: second import %v %v", n, err, m2.regs)
		}
		// from one GBA save to another the setting goes along as it is
		m3, err := importSave(nil, rom, m.file, importOptions{clock: true}, later)
		if err != nil || !m3.clock || m3.regs != m.regs {
			t.Errorf("%d: via GBA save %v %+v", n, err, m3)
		}
		if x3, _ := exportSave(m3.file, rom, true, later); !bytes.Equal(x3.plain, x.plain) {
			t.Errorf("%d: via GBA save: another clock block", n)
		}
	}
	// without the clock
	m, err := importSave(nil, rom, append(append([]byte(nil), ram...), block...), importOptions{}, noon)
	if err != nil || m.clock || !m.clockDropped {
		t.Fatalf("%v %+v", err, m)
	}
	if x, _ := exportSave(m.file, rom, false, noon); !bytes.Equal(x.plain, ram) {
		t.Error("export without the clock")
	}
	// no setting kept: the clock Satoru would start from the GBA cart's, local time
	x, _ := exportSave(m.file, rom, true, noon)
	days := (noon.Unix() + 3600 - epoch2000) / 86400
	if x.clock != 2 || !bytes.Equal(x.plain[0x8000:], rtcBlock([5]int{0, 0, 12, int(days & 0xFF), int(days >> 8 & 1)}, noon.Unix())) {
		t.Errorf("clock from local time: % x", x.plain[0x8000:])
	}
	// a halted clock stays; day 511 rolls over into the carry
	if r := rtcAddSeconds([5]int{0, 0, 0, 5, 0x40}, 1000); r != [5]int{0, 0, 0, 5, 0x40} {
		t.Errorf("halted: %v", r)
	}
	if r := rtcAddSeconds([5]int{59, 59, 23, 0xFF, 1}, 1); r != [5]int{0, 0, 0, 0, 0x80} {
		t.Errorf("day 511: %v", r)
	}
	if r := rtcAddSeconds([5]int{61, 0, 0, 0, 0}, 3); r != [5]int{0, 0, 0, 0, 0} { // 61, 62, 63 and around, as on hardware
		t.Errorf("out of range: %v", r)
	}
}

func TestStatesAndRoom(t *testing.T) {
	rom := saveGame(0x1B, 2, "STATES")
	m, _ := importSave(nil, rom, pattern(0x2000, 17), importOptions{newSize: 0x8000}, noon)
	s, _ := parseSave(m.file)
	state := func(chk uint32, n int) *entry {
		raw := make([]byte, n)
		le.PutUint16(raw, uint16(n))
		le.PutUint16(raw[2:], stateSave)
		le.PutUint32(raw[12:], chk)
		return &entry{raw}
	}
	s.entries = append(s.entries, state(romChecksum(rom), 0x2800), state(0x1234, 0x400), state(romChecksum(rom), 0x2800))
	full, err := s.file()
	if err != nil {
		t.Fatal(err)
	}
	noise := make([]byte, 0x2000) // does not pack: no room for it beside the states
	rand.New(rand.NewSource(18)).Read(noise)
	noise[0] = 0
	if _, err := importSave(full, rom, noise, importOptions{}, noon); err != errSaveFull {
		t.Errorf("into a full save: %v", err)
	}
	m, err = importSave(full, rom, noise, importOptions{deleteStates: true}, noon)
	if err != nil || m.states != 2 {
		t.Fatalf("%v, %d states", err, m.states)
	}
	lines, _, _, _ := listSave(m.file)
	if len(lines) != 2 || lines[1].checksum != 0x1234 {
		t.Errorf("after deleting the game's states: %+v", lines)
	}
	m, _ = importSave(full, rom, pattern(0x2000, 19), importOptions{}, noon)
	if m.states != 2 {
		t.Errorf("%d states reported", m.states)
	}
	bad := append([]byte(nil), full...)
	le.PutUint16(bad[4:], 20) // an entry shorter than its header
	if _, _, _, err := listSave(bad); err != errSaveDamaged {
		t.Errorf("damaged: %v", err)
	}
}

// twins: two games whose first 16KB differ only in the header's title, like Pokemon Gold and
// Silver: one key before Satoru 1.2 (romChecksumOld), two since.
func twins() (gold, silver []byte) {
	gold = saveGame(0x10, 3, "GOLD")
	silver = append([]byte(nil), gold...)
	copy(silver[0x134:0x143], make([]byte, 15))
	copy(silver[0x134:0x143], "SILVER")
	fixHeader(silver)
	return
}

// oldSave: a GBA save as Satoru before 1.2 wrote it: Gold's cart RAM, a saved state and a clock
// setting, all under the old key.
func oldSave(t *testing.T, gold []byte, ram []byte, regs [5]int) []byte {
	s, _ := parseSave(make([]byte, 0x10000))
	old := makeSRAMEntry(ram, romChecksumOld(gold), titleBytes(gold), nil, nil)
	state := make([]byte, 0x400)
	le.PutUint16(state, 0x400)
	le.PutUint16(state[2:], stateSave)
	le.PutUint32(state[12:], romChecksumOld(gold))
	copy(state[16:], "GOLD")
	s.entries = append(s.entries, old, &entry{state})
	s.config(true).rtcPut(romChecksumOld(gold), 1000, regs)
	f, err := s.file()
	if err != nil {
		t.Fatal(err)
	}
	return f
}

func TestOldKey(t *testing.T) {
	gold, silver := twins()
	if romChecksumOld(gold) != romChecksumOld(silver) || romChecksum(gold) == romChecksum(silver) {
		t.Fatal("twins: the keys")
	}
	ramG, ramS, ramG2 := pattern(0x8000, 40), pattern(0x8000, 41), pattern(0x8000, 42)
	regsG := [5]int{1, 2, 3, 4, 0}
	file := oldSave(t, gold, ramG, regsG)

	// Gold finds its older entry and its clock under the old key; Silver finds neither
	x, err := exportSave(file, gold, true, noon)
	if err != nil || !bytes.Equal(x.plain[:0x8000], ramG) || x.clock != 1 || !bytes.Equal(x.plain[0x8000:0x8000+20], rtcBlock(regsG, 0)[:20]) {
		t.Fatalf("Gold from the old save: %v %d", err, x.clock)
	}
	if _, err := exportSave(file, silver, false, noon); err != errNotInSave {
		t.Errorf("Silver from the old save: %v", err)
	}

	// Silver in, with its clock: a new entry; Gold's slot under the old key stays (another title has it)
	regsS := [5]int{5, 6, 7, 8, 0}
	m, err := importSave(file, silver, append(append([]byte(nil), ramS...), rtcBlock(regsS, noon.Unix())...), importOptions{clock: true}, noon)
	if err != nil || m.states != 0 {
		t.Fatalf("Silver in: %v %+v", err, m)
	}
	if x, _ := exportSave(m.file, gold, true, noon); !bytes.Equal(x.plain[:0x8000], ramG) || x.clock != 1 || !bytes.Equal(x.plain[0x8000:0x8000+20], rtcBlock(regsG, 0)[:20]) {
		t.Error("Gold after Silver came in")
	}
	if x, _ := exportSave(m.file, silver, true, noon); !bytes.Equal(x.plain[:0x8000], ramS) || x.clock != 1 || !bytes.Equal(x.plain[0x8000:0x8000+20], rtcBlock(regsS, 0)[:20]) {
		t.Error("Silver after it came in")
	}

	// Gold in: its older entry is replaced under the new key, title and state count as Gold's
	regsG2 := [5]int{9, 10, 11, 12, 0}
	m, err = importSave(m.file, gold, append(append([]byte(nil), ramG2...), rtcBlock(regsG2, noon.Unix())...), importOptions{clock: true, deleteStates: true}, noon)
	if err != nil || m.states != 1 {
		t.Fatalf("Gold in: %v %+v", err, m)
	}
	s, _ := parseSave(m.file)
	for _, e := range s.entries {
		if e.kind() != configSave && e.checksum() == romChecksumOld(gold) {
			t.Errorf("an entry under the old key is left: %d %q", e.kind(), e.title())
		}
	}
	cfg := s.config(false)
	for i := 0; i < 2; i++ {
		if le.Uint32(cfg.slot(i)) == romChecksumOld(gold) {
			t.Error("Gold's slot under the old key is left")
		}
	}
	if e := s.find(sramSave, romChecksum(gold)); e == nil || e.title() != "GOLD" || e.rtcRec() == nil {
		t.Fatal("Gold's new entry")
	}
	if x, _ := exportSave(m.file, gold, true, noon); !bytes.Equal(x.plain[:0x8000], ramG2) || !bytes.Equal(x.plain[0x8000:0x8000+20], rtcBlock(m.regs, 0)[:20]) {
		t.Error("Gold after it came in")
	}
	if x, _ := exportSave(m.file, silver, true, noon); !bytes.Equal(x.plain[:0x8000], ramS) || !bytes.Equal(x.plain[0x8000:0x8000+20], rtcBlock(regsS, 0)[:20]) {
		t.Error("Silver after Gold came in")
	}

	// both slots taken by other games: the clock kept with the cart RAM entry
	cfg.rtcPut(0x1111, 5, [5]int{})
	cfg.rtcPut(0x2222, 5, [5]int{})
	f, _ := s.file()
	if x, _ := exportSave(f, silver, true, noon); x.clock != 1 || !bytes.Equal(x.plain[0x8000:0x8000+20], rtcBlock(regsS, 0)[:20]) {
		t.Errorf("Silver's clock from its entry: %d", x.clock)
	}
	// and from one GBA save to another the same way
	if m, err := importSave(nil, silver, f, importOptions{clock: true}, noon); err != nil || !m.clock || m.regs != regsS {
		t.Errorf("Silver's clock via a GBA save: %v %+v", err, m)
	}

	// the live owner settled: its entry keeps the clock setting of its slot
	s, _ = parseSave(m.file)
	le.PutUint32(s.config(false).raw[8:], romChecksum(silver)) // Silver's 32KB live at 0x8000
	s.config(false).raw[7] = 1
	ramS, _ = s.cartRAM(silver)
	if f, _ = s.file(); s.used() > live32Start {
		t.Fatal(s.used())
	}
	copy(f[live32Start:], ramS)
	f[live32Start] ^= 0xFF
	m, err = importSave(f, saveGame(0x1B, 2, "OTHER"), pattern(0x2000, 43), importOptions{}, noon)
	s, _ = parseSave(m.file)
	if x, _ := exportSave(m.file, silver, false, noon); !bytes.Equal(x.plain[1:], ramS[1:]) || x.plain[0] != ramS[0]^0xFF {
		t.Error("Silver's live copy not settled")
	}
	if e := s.find(sramSave, romChecksum(silver)); err != nil || e == nil || e.rtcRec() == nil || !bytes.Equal(e.rtcRec(), s.config(false).rtcSetting(romChecksum(silver))) {
		t.Error("Silver settled without its clock")
	}
}

// TestAgainstPython: the same imports and exports through tools/satorusave.py, which is tested with
// Satoru itself (tools/gbtest/satorusave_test.py), give the same files byte for byte.
func TestAgainstPython(t *testing.T) {
	script, _ := filepath.Abs("../satorusave.py")
	python, err := exec.LookPath("python3")
	if _, e := os.Stat(script); e != nil || err != nil {
		t.Skip("needs python3 and tools/satorusave.py")
	}
	dir := t.TempDir()
	path := func(name string, d []byte) string {
		p := filepath.Join(dir, name)
		if d != nil {
			if err := os.WriteFile(p, d, 0o644); err != nil {
				t.Fatal(err)
			}
		}
		return p
	}
	py := func(args ...string) {
		if out, err := exec.Command(python, append([]string{script}, args...)...).CombinedOutput(); err != nil {
			t.Fatalf("satorusave.py %v: %v\n%s", args, err, out)
		}
	}
	read := func(p string) []byte {
		d, err := os.ReadFile(p)
		if err != nil {
			t.Fatal(err)
		}
		return d
	}
	games := []struct {
		rom   []byte
		plain int
	}{
		{saveGame(0x06, 0, "MBC2"), 512},
		{saveGame(0x03, 1, "TWOKB"), 0x800},
		{saveGame(0x1B, 2, "EIGHT"), 0x2000},
		{saveGame(0x1B, 3, "THIRTY"), 0x8000},
	}
	for _, size := range []int{0x8000, 0x10000} {
		// the games' saves one after the other into the same GBA save, by both
		var mine []byte = make([]byte, size)
		theirs := path("theirs.sav", mine)
		for i, g := range games {
			rom := path("rom.gb", g.rom)
			for round := int64(0); round < 2; round++ { // a new entry, then its replacement
				ram := pattern(g.plain, 20+int64(i)+10*round)
				ram[0] = 0
				py("import", theirs, rom, path("plain.sav", ram))
				m, err := importSave(mine, g.rom, ram, importOptions{}, noon)
				if err != nil {
					t.Fatal(err)
				}
				mine = m.file
				if !bytes.Equal(mine, read(theirs)) {
					t.Fatalf("%dKB, game %d, round %d: the GBA saves differ", size>>10, i, round)
				}
			}
		}
		for i, g := range games {
			out := path("out.sav", nil)
			py("export", theirs, path("rom.gb", g.rom), out)
			x, err := exportSave(mine, g.rom, true, noon)
			if err != nil || !bytes.Equal(x.plain, read(out)) {
				t.Errorf("%dKB, game %d: the plain saves differ, %v", size>>10, i, err)
			}
		}
		// a save a game still owns: settled the same way
		big := games[3]
		if size == 0x8000 {
			big = games[2]
		}
		file := owned(t, big.rom, pattern(big.plain, 30), pattern(big.plain, 31), size)
		theirs = path("owned.sav", file)
		ram := pattern(512, 32)
		ram[0] = 0
		py("import", theirs, path("rom.gb", games[0].rom), path("plain.sav", ram))
		m, err := importSave(file, games[0].rom, ram, importOptions{}, noon)
		if err != nil || !bytes.Equal(m.file, read(theirs)) {
			t.Errorf("%dKB: an owned save settles differently, %v", size>>10, err)
		}
	}
	// a save of Satoru before 1.2 (TestOldKey): Silver, then Gold over Gold's older entry
	gold, silver := twins()
	mine := oldSave(t, gold, pattern(0x8000, 50), [5]int{1, 2, 3, 4, 0})
	theirs := path("old.sav", mine)
	for i, g := range [][]byte{silver, gold} {
		ram := pattern(0x8000, 51+int64(i))
		ram[0] = 0
		py("import", theirs, path("rom.gb", g), path("plain.sav", ram))
		m, err := importSave(mine, g, ram, importOptions{}, noon)
		if err != nil || !bytes.Equal(m.file, read(theirs)) {
			t.Fatalf("old save, game %d: the GBA saves differ, %v", i, err)
		}
		mine = m.file
	}
}
