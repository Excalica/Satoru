package main

// The translator, part 10: from a recipe, the game and the emulator to the words of the finished file (Python:
// fertig.py, rezept.py). What to call: trLoadKern once, then trBuild (the whole file) or trRecord (the words of one part).

import (
	"bytes"
	"compress/zlib"
	"crypto/sha1"
	"crypto/sha256"
	"encoding/base64"
	"encoding/binary"
	"encoding/json"
	"fmt"
	"io"
	"regexp"
	"slices"
	"sort"
	"strings"
)

// trRecipe is what a recipe says of one part of a file (a game has one or two: one for each screen mode). It holds
// places in the game, what of the emulator lies where, and checksums; no code or data of the game.
type trRecipe struct {
	Mode   int            `json:"mode"`
	Basis  int            `json:"basis"`   // where the record will lie
	Top    int            `json:"ende0"`   // where the game lay when the recipe was made
	Base0  int            `json:"base0"`   // where its fixed bank ran from
	Live   []int          `json:"live"`    // the interpreter's routines as the game had them
	Tables [3][]int       `json:"tab"`     // and those for writes to the pages, writes to and reads of the registers
	Bank0  [][2]int       `json:"bank0"`   // what the emulator changes in the fixed bank: place, value
	Places []int          `json:"orte"`    // the instructions: bank << 15 | address, or the address in the fixed bank
	Pages  []uint32       `json:"seiten"`  // for each: the pages it was seen to go to
	Ranges []*[2]int      `json:"bereich"` // the addresses, or null
	Even   []int          `json:"gerade"`  // 1: all of them even
	Halves []int          `json:"eben"`    // the numbers of those that count a pointer's low half which never ran over
	Paths  []trRecipePath `json:"wege"`
	Goals  []trRecipeGoal `json:"ziele"`
	Idle   [][2]int       `json:"leer"`    // paths that are loops which only wait: place, cycles of a pass
	InVRAM []string       `json:"lage"`    // the stretches that lie in VRAM
	InFast []string       `json:"schnell"` // and in the fast RAM
	Copy   trCopy         `json:"kopie"`
	Marks  []int          `json:"marken"`  // for every path: 1 if it gets a mark in the game's code
	Rooms  [][2]int       `json:"raum"`    // free places in the fast RAM: address, length
	RO     int            `json:"ro"`      // where the part in the cartridge lies
	Holes  []trRecipeHole `json:"loecher"` // the places in the record that are made from the game
	Length int            `json:"laenge"`  // the record's words
	Rest   trPacked       `json:"rest"`    // the bytes of all the others
	Game   string         `json:"spiel"`   // SHA-1 of the game
	File   string         `json:"datei"`   // SHA-256 of the finished file, with this part and those before it
}

// trRecipePath: a path, by its first place; its number; its places; the one behind it, or nil.
type trRecipePath struct {
	Head, Number int
	Steps        []int
	End          *int
}

func (p *trRecipePath) UnmarshalJSON(b []byte) error {
	return trTuple(b, &p.Head, &p.Number, &p.Steps, &p.End)
}

// trRecipeGoal: where a jump to a place that is a value mostly goes.
type trRecipeGoal struct {
	From int
	To   []int
}

func (p *trRecipeGoal) UnmarshalJSON(b []byte) error { return trTuple(b, &p.From, &p.To) }

// trRecipeHole: words of the record: where, how many, from which part and where in it.
type trRecipeHole struct {
	At, Length int
	Part       string
	From       int
}

func (p *trRecipeHole) UnmarshalJSON(b []byte) error {
	return trTuple(b, &p.At, &p.Length, &p.Part, &p.From)
}

// trCopy: where the fixed bank runs from. The cartridge; or (All) its copy in VRAM, as without translated code; or
// (To > 0) the 4 KB pages From up to To from VRAM, at the end of the 16 KB there, the rest from the cartridge.
type trCopy struct {
	All      bool
	From, To int
}

func (c *trCopy) UnmarshalJSON(b []byte) error {
	*c = trCopy{}
	if b[0] == '[' {
		return trTuple(b, &c.From, &c.To)
	}
	n := 0
	err := json.Unmarshal(b, &n)
	c.All = n != 0
	return err
}

// trPacked is a block of bytes; in JSON it is packed: base64(zlib(bytes)).
type trPacked []byte

func (p *trPacked) UnmarshalJSON(b []byte) error {
	var t string
	if err := json.Unmarshal(b, &t); err != nil {
		return err
	}
	z, err := zlib.NewReader(base64.NewDecoder(base64.StdEncoding, strings.NewReader(t)))
	if err == nil {
		*p, err = io.ReadAll(z)
	}
	return err
}

const (
	trFill     = 0xFD       // an opcode the GB does not have and no game's hack takes: what lies before and behind the pages in VRAM (FUELL)
	trBankCopy = 0x0600FE00 // the emulator's own copy of the fixed bank (KOPIE)
	trTableAt  = 4096       // where the table of the marks can begin (TAFEL)
	trTranslVR = 0x06010000 // 16 KB of VRAM are for translated code and pages of the fixed bank (VR)
	trVRSize   = 16384
	trBefore   = 128 // bytes before and behind those pages: opcodes the GB does not have, where a short jump or the way
	trBehind   = 256 // straight on may come. The emulator (_lockup) sees that the page there runs from somewhere else, and goes on there. First a few true bytes, for an instruction that begins before the end
	trHeadSize = 14  // words of a record's head
	trMinTime  = 48  // cycles there have to be left of a line for a mark to be worth it (KN)
	trVersions = 3   // so many versions of a stretch for flags that are described, at most (FASSUNGEN)
)

// trMarkOf: the mark, an opcode the GB does not have and the emulator has left free in this game: a translated stretch begins
// here. $DD: the address of the byte behind it, modulo 16 KB, is its place in the table of translated code, and no two marks
// have the same one (trNewLayout puts the copies of the banks where that is so). Where a game's hacks have all the others (the
// WayForward games) trFill is the mark, too, and the handler has to look whose address it is (zeichen_).
func trMarkOf(live []int, lockup int) byte {
	if live[0xDD] == lockup {
		return 0xDD
	}
	return trFill
}

// free: bytes of VRAM for translated code (vrg).
func (c trCopy) free() int {
	switch {
	case c.To > 0:
		return trVRSize - 4096*(c.To-c.From) - trBefore - trBehind
	case c.All:
		return 0
	}
	return trVRSize
}

// trKeyOf: a place of the recipe (key_).
func trKeyOf(n, top int) trKey {
	if n < 0x4000 {
		return trKey{0, n}
	}
	return trKey{top + 16384*(n>>15) - 0x4000, n & 0x7FFF}
}

// trNewScene (Rezeptszene).
func trNewScene(q *trRecipe, k *trKern, emu, cart []byte) *trScene {
	if len(cart) < 0x4003 {
		trPanic("the game is too short")
	}
	s := &trScene{k: k, emu: emu, cart: cart, top: q.Top, base0: q.Base0, live: q.Live, pageW: q.Tables[0], regW: q.Tables[1], regR: q.Tables[2]}
	s.bank0 = slices.Clone(cart[:0x4003])
	for _, x := range q.Bank0 {
		s.bank0[:0x4000][x[0]] = byte(x[1])
	}
	s.setup()
	s.idle, s.goals, s.inst = map[trKey]int{}, map[trKey][]trKey{}, make(map[trKey]*trInst, len(q.Places))
	for _, x := range q.Idle {
		s.idle[trKeyOf(x[0], q.Top)] = x[1]
	}
	for _, x := range q.Goals {
		var l []trKey
		for _, y := range x.To {
			l = append(l, trKeyOf(y, q.Top))
		}
		s.goals[trKeyOf(x.From, q.Top)] = l
	}
	for j, x := range q.Places {
		key := trKeyOf(x, q.Top)
		b := key.bank
		if b == 0 {
			b = s.base0
		}
		c := s.read(b, key.a, 3)
		i := &trInst{sc: s, a: key.a, bank: key.bank, pages: q.Pages[j], rng: q.Ranges[j], even: q.Even[j] != 0}
		i.op, i.n = trDecode(c)
		cy := k.cyc[0][c[0]]
		if c[0] == 0xCB {
			cy = k.cyc[1][c[1]]
		}
		if c[0] == 0xE8 && s.regW[0x68] != 0 && s.regW[0x68] == k.sym["FF68_W_ldhl"] {
			cy = []int{16} // (gamespecific.s hack_ldhl: Mickey's Speedway's add sp,e; sonder)
		}
		if i.op.cc != "" {
			cy = cy[:min(2, len(cy))]
			i.cy, i.ct = slices.Min(cy), slices.Max(cy)
		} else if len(cy) > 0 {
			i.cy, i.ct = cy[0], cy[0]
		}
		s.inst[key] = i
	}
	for _, j := range q.Halves {
		s.inst[trKeyOf(q.Places[j], q.Top)].eben = true
	}
	return s
}

// trPlan is a recipe's paths in their order, with their labels.
type trPlan struct {
	keys  []trKey
	path  map[trKey]*trPathCode
	label map[trKey]string
}

func trNewPlan(q *trRecipe, s *trScene) *trPlan {
	p := &trPlan{path: map[trKey]*trPathCode{}, label: map[trKey]string{}}
	for _, w := range q.Paths {
		c := &trPathCode{open: w.End == nil}
		if !c.open {
			c.end = trKeyOf(*w.End, q.Top)
		}
		for j, x := range w.Steps {
			t := trStep{key: trKeyOf(x, q.Top)}
			if t.i = s.inst[t.key]; t.i == nil {
				trPanic("the recipe has a path with an unknown place")
			}
			if j+1 < len(w.Steps) {
				t.next = trKeyOf(w.Steps[j+1], q.Top)
			} else {
				t.next, t.last = c.end, c.open
			}
			c.steps = append(c.steps, t)
		}
		key := trKeyOf(w.Head, q.Top)
		if p.path[key] == nil {
			p.keys = append(p.keys, key)
		}
		p.path[key], p.label[key] = c, trF("t%d", w.Number)
	}
	return p
}

// trLayout: where the copies of the game's banks lie in the record (lager).
type trLayout struct {
	bank0 int // the fixed bank's
	banks []int
	at    map[int]int
}

// trNewLayout: marks are the marks' places, if each has to have a place of its own in the table, else none (lager).
func trNewLayout(q *trRecipe, p *trPlan, marks []trKey) *trLayout {
	l := &trLayout{at: map[int]int{}}
	taken := map[int]bool{}
	var fixed []int
	of := map[int][]int{}
	for _, k := range marks {
		switch {
		case k.bank != 0:
			b := trBankOf(k, q.Top)
			of[b] = append(of[b], k.a-0x4000)
		case q.Copy.All:
			taken[(trBankCopy+k.a+1)&16383] = true
		case 4096*q.Copy.From <= k.a && k.a < 4096*q.Copy.To:
			taken[(trTranslVR+q.Copy.free()+trBefore-4096*q.Copy.From+k.a+1)&16383] = true
		default:
			fixed = append(fixed, k.a)
		}
	}
	// the first place from a on where these marks meet no other, and where no copy begins that the emulator could take for a
	// game of its own (main.c gb_rom_size: every 32 KB, and 512 bytes behind)
	place := func(a int, marks []int, copies ...int) int {
	next:
		for x := a; x < a+16384; x += 16 {
			for _, c := range copies {
				if y := (x + c - q.Top) & 0x7FFF; y == 0 || y == 512 {
					continue next
				}
			}
			for _, m := range marks {
				if taken[(x+m+1)&16383] {
					continue next
				}
			}
			for _, m := range marks {
				taken[(x+m+1)&16383] = true
			}
			return x
		}
		trPanic("no place for the marks")
		return 0
	}
	l.bank0 = place(q.Basis+4*trHeadSize+128, fixed, 0, 16896)
	a := l.bank0 + 2*16896
	for _, k := range p.keys {
		if b := trBankOf(k, q.Top); k.bank != 0 && !slices.Contains(l.banks, b) {
			l.banks = append(l.banks, b)
		}
	}
	slices.Sort(l.banks)
	for _, b := range l.banks {
		a = place(a, of[b], 0)
		l.at[b] = a
		a += 16384
	}
	return l
}

func trBankOf(k trKey, top int) int { return (k.bank + 0x4000 - top) >> 14 }

// trFinalEnv: the game's banks are read from the copies (umgebung).
func trFinalEnv(q *trRecipe, s *trScene, l *trLayout) *trEnv {
	base0 := l.bank0
	if q.Copy.All {
		base0 = trBankCopy
	}
	u := trNewEnv(s, base0)
	u.moved, u.from = map[int]int{}, map[int]int{}
	for _, b := range l.banks {
		a, x := q.Top+16384*b-0x4000, l.at[b]-0x4000
		u.moved[a], u.from[x] = x, a
	}
	u.from[base0] = s.base0
	if c := q.Copy; c.To > 0 {
		u.partA, u.partE, u.partBase = 4096*c.From, 4096*c.To, trTranslVR+c.free()+trBefore-4096*c.From
		u.from[u.partBase] = s.base0
	}
	u.vram, u.fast = map[string]bool{}, map[string]bool{}
	for _, x := range q.InVRAM {
		u.vram[x] = true
	}
	for _, x := range q.InFast {
		u.fast[x] = true
	}
	return u
}

// trCode is the text of all stretches.
type trCode struct {
	cart, vram []string
	fast       []trFastBody // in the order they were made
}

type trFastBody struct {
	label string
	lines []string
}

// trTranslateAll (uebersetze_alle). Besides every path as the recipe has it there are versions for those that come with
// the flags told by other registers; which are needed turns out on the way.
func trTranslateAll(u *trEnv, p *trPlan, progress func(float64)) *trCode {
	type job struct {
		key trKey
		fl  *trFlags
		l   string
	}
	type version struct {
		key trKey
		fl  string
	}
	var todo []job
	versions := map[trKey]int{}    // of every path, but for the first
	labels := map[version]string{} // of those
	works := map[version]bool{}    // can the flags be made from such a description at all? (key: only its bank)
	for _, k := range p.keys {
		todo = append(todo, job{k, nil, p.label[k]})
	}
	tryFlags := func(key trKey, fl *trFlags) (ok bool) {
		defer trCannot(&ok)
		trGiveUp(u, key, "x", fl)
		return true
	}
	link := func(key trKey, fl *trFlags) (string, bool, bool) {
		l, ok := p.label[key]
		if !ok || fl == nil {
			return l, false, ok
		}
		if l2, ok := labels[version{key, fl.key}]; ok {
			return l2, true, true
		}
		if versions[key] >= trVersions {
			return l, false, true
		}
		w := version{fl: fl.key}
		if key.a >= 0x4000 {
			w.key.bank = 1
		}
		can, ok := works[w]
		if !ok {
			can = tryFlags(key, fl)
			works[w] = can
		}
		if !can {
			return l, false, true
		}
		l2 := l + fl.label()
		versions[key]++
		labels[version{key, fl.key}] = l2
		todo = append(todo, job{key, fl, l2})
		return l2, true, true
	}
	translate := func(j job) (hot, cold []string, ok bool) {
		defer trCannot(&ok)
		hot, cold = trMakePath(u, p.path[j.key], j.l, link, j.fl)
		return hot, cold, true
	}
	c := &trCode{}
	var cold []string
	shown := 0.0
	for n := 0; n < len(todo); n++ {
		j := todo[n]
		h, out, ok := translate(j)
		if !ok {
			h, out = trGiveUp(u, j.key, j.l, j.fl), nil
		}
		if u.vram[j.l] {
			h = trByFastRAM(h)
		}
		body := append([]string{j.l + ":"}, trHotPools(h, j.l)...)
		switch {
		case u.fast[j.l]:
			c.addFast(j.l, body)
		case u.vram[j.l]:
			c.vram = append(c.vram, body...)
		default:
			c.cart = append(c.cart, body...)
		}
		cold = append(cold, trColdPools(out)...)
		if x := .8 * float64(n+1) / float64(len(todo)); x >= shown+.01 && x < .8 {
			shown = x
			progress(x)
		}
	}
	c.cart = append(c.cart, cold...)
	return c
}

// trCannot, deferred: a stretch that cannot be translated is no error.
func trCannot(ok *bool) {
	switch x := recover().(type) {
	case nil:
	case trNoReg, trLost:
		*ok = false
	default:
		panic(x)
	}
}

func (c *trCode) addFast(label string, body []string) {
	for i := range c.fast {
		if c.fast[i].label == label {
			c.fast[i].lines = body
			return
		}
	}
	c.fast = append(c.fast, trFastBody{label, body})
}

var (
	trCallLine    = regexp.MustCompile(`^ldr pc,\[(r\d+)(?:,(.*))?\]$`)
	trTimeoutLine = regexp.MustCompile(`^ldr(\w*) pc,\[r10,#1208\]$`)
)

// trByFastRAM: code at 0x0601xxxx calls the emulator's routines, and they come back, by way of the fast RAM: some lie in
// the lower part of the VRAM or go on there, and mGBA fetches the wrong instructions after a jump straight from one part
// of the VRAM to the other (the GBA itself does not mind) (ueber_iwram).
func trByFastRAM(h []string) []string {
	var out []string
	for i := 0; i < len(h); i++ {
		if h[i] != "mov lr,pc" {
			if m := trTimeoutLine.FindStringSubmatch(h[i]); m != nil {
				out = append(out, "ldr"+m[1]+" pc,=zeit")
			} else {
				out = append(out, h[i])
			}
			continue
		}
		i++
		m := trCallLine.FindStringSubmatch(h[i])
		if m == nil {
			trPanic("unknown call: %s", h[i])
		}
		switch b, o := m[1], m[2]; {
		case o == "":
			out = append(out, "mov r1,"+b)
		case o[0] == '#':
			l := trAddTo("r1", b, uint32(trAtoi(o[1:])))
			if l == nil {
				l = []string{"mov r1," + b}
			}
			out = append(out, l...)
		default:
			out = append(out, "add r1,"+b+","+o)
		}
		out = append(out, "mov lr,pc", "ldr pc,=ruf")
	}
	return out
}

// trStation: what those calls go by (STATION).
var trStation = []string{"ruf:", "str lr,[sp,#-4]!", "mov lr,pc", "ldr pc,[r1]", "ldr pc,[sp],#4", "zeit:", "ldr pc,[r10,#1208]"}

// trFetch: what trAsk stands for (HOLEN).
var trFetch = []string{"ldrb r0,[r9],#1", "ldr pc,[r10,r0,lsl #2]"}

// trBytes: of a body with its constants (bytes_).
func trBytes(l []string) int {
	n := 0
	known := map[string]bool{}
	for _, x := range l {
		if trIsCode(x) {
			n++
		}
		if x == trAsk {
			n++
		}
		if p := strings.Split(x, "="); len(p) > 1 && !known[p[1]] {
			known[p[1]] = true
			n++
		}
	}
	return 4 * n
}

// trMarkCode, in the fast RAM: the mark's handler, if every mark has its own place in the table, which lies at table (trDirect). r9 = behind the mark (marke).
func trMarkCode(table int) []string {
	return []string{"marke:", trF("mov r12,#%#x", table&0xFFF00000), "mov r2,r9,lsl #18", trF("add r12,r12,#%#x", table&0xFF000), trF("cmp r8,#%#x", trMinTime<<4), "ldrhs pc,[r12,r2,lsr #16]",
		"add r12,r12,#0x10000", "ldrb r0,[r12,r2,lsr #18]", "ldr pc,[r10,r0,lsl #2]", ".ltorg"}
}

// trSearchCode: the handler that looks for its mark (trTable).
func trSearchCode(bits, lockup int) []string {
	return []string{"marke:", "sub r1,r9,#1", "eor r2,r1,r1,lsr #7", "ldr r12,=tabelle", trF("mov r2,r2,lsl #%d", 32-bits), trF("add r12,r12,r2,lsr #%d", 32-bits-4), "suche:", "ldmia r12!,{r0,r2,lr}",
		"cmp r0,r1", "bne nichts", trF("cmp r8,#%#x", trMinTime<<4), "movhs pc,r2", "mov r0,lr", "ldr pc,[r10,lr,lsl #2]",
		"nichts:", "add r12,r12,#4", "cmp r0,#0", "bne suche", trF("mov r0,#%d", trFill), trF("ldr pc,=%#x", lockup), ".ltorg"}
}

var trColourLabel = regexp.MustCompile(`=(farben_\d+_\d+|farbe1)$`)

// trColourCode, in the fast RAM: runs of colour writes (trRun), if there are any in the texts (farbteil).
func trColourCode(u *trEnv, texts ...[]string) []string {
	found := map[string]bool{}
	for _, t := range texts {
		for _, x := range t {
			if strings.Contains(x, "=farbe") {
				if m := trColourLabel.FindStringSubmatch(x); m != nil {
					found[m[1]] = true
				}
			}
		}
	}
	if len(found) == 0 {
		return nil
	}
	var names []string
	for x := range found {
		names = append(names, x)
	}
	sort.Strings(names)
	bcps, oam, pal := u.colourPlaces()
	o, k := u.writeEntry(trBCPD)
	routine := u.k.name("FF69_W")
	if u.k.name("FF69_W_write")-routine != 28 {
		trPanic("unknown routine of $FF69 in this Satoru build")
	}
	entry := o + int(k)
	var l []string
	e := func(x ...string) { l = append(l, x...) }
	// The first write by the register's own routine (r8: the cycles at that moment, r9: the way back and how many more there are). The others can be done at once if BCPS counts on and does not run over,
	first := func(end string) {
		e(trF("sub r1,r10,#%#x", k), "mov lr,pc", trF("ldr pc,[r1,#%d]", entry), trF("ldrb r1,[r10,#%d]", bcps), "eor r2,r1,#0x80", "add r2,r2,r9,lsr #28", "cmp r2,#0x40", "bhi "+end, // (eor: without its bit 7 BCPS does not count, and that is 128 and more here)
			trF("sub r2,r10,#%#x", k), trF("ldr r2,[r2,#%d]", entry), trF("ldr r0,=%#x", routine), "sub r2,r2,r0", "bics r2,r2,#28", "bne "+end, // if the routine is FF69_W, or FF69_W_write behind its first part (fs_ff69b looks at every write),
			trF("ldr r2,[r10,#%d]", oam), "sub r2,r2,#1", "cmp r8,r2") // and if FF69_W_write would store them: in HBlank, or a split line before it (its position is 0 then): ls
	}
	for _, q := range names {
		if q == "farbe1" { // r0: the first value, r12: how many more << 28. -> eq: r1 = BCPS, r2 = the next colour byte's address, r12 = the palettes'; ne: they are not done
			e("farbe1:", "orr r9,lr,r12")
			first("langsam")
			e("bhi langsam", trF("ldr r12,=%#x", pal), "sub r2,r1,#0x80", "add r2,r12,r2", "cmp r0,r0", "langsam:", "bic pc,r9,#0xF0000000")
			continue
		}
		p := strings.Split(q, "_")
		c, w := trAtoi(p[1])<<4, trAtoi(p[2])<<4 // units of c cycles, the write w cycles behind the unit's beginning. r4: the first byte's address, r12: how many more units << 28, r8: cycles left (enough for one).
		z := func(x string) string { return x + "_" + q }
		e(q+":", "orr r9,lr,r12", "ldrb r0,[r4]", trF("sub r8,r8,#%#x", w))
		first(z("ende"))
		e("movls lr,#0x80000000", "bls "+z("los"), // -> r12: units done, r4: A, r8; eq: all of them
			trF("ldr r2,=%#x", u.k.name("lcdstat")), "ldrb r2,[r2]", "tst r2,#1", "bne "+z("nein"), "tst r8,#2", "beq "+z("nein"), // or in the line's first 3/16: those that begin behind it are lost, but BCPS counts them. (Not while STAT says VBlank, line 0 begins with it: it keeps all of them then)
			trF("ldr r2,[r10,#%d]", u.k.name("cyclesperscanline")), "sub lr,r2,r2,lsr #3", "sub lr,lr,r2,lsr #4", "cmp r8,lr", "blt "+z("ende"), trF("sub lr,lr,#%#x", c-w),
			trF("ldr r0,[r10,#%d]", oam), "sub r0,r8,r0", "mov r2,r9,lsr #28", trF("mov r12,#%#x", c), "mul r2,r12,r2", "cmp r0,r2", "blt "+z("ende"), // (and only if the last one comes before HBlank, where they would be kept again, for the next line)
			z("los")+":", trF("sub r8,r8,#%#x", c-w), "mov r12,#1", trF("ldr r2,=%#x", pal-0x80), "add r1,r2,r1", "mov r2,r9,lsr #28",
			z("eine")+":", trF("subs r0,r8,#%#x", c), "blt "+z("fertig"), "mov r8,r0", "ldrb r0,[r4,#1]!", "cmp r8,lr", "strbge r0,[r1]", "add r1,r1,#1", "add r12,r12,#1", "subs r2,r2,#1", "bne "+z("eine"),
			z("fertig")+":", trF("ldrb r0,[r10,#%d]", bcps), "add r0,r0,r12", "sub r0,r0,#1", "bic r0,r0,#0x40", trF("strb r0,[r10,#%d]", bcps), "b "+z("raus"),
			z("nein")+":", "movs r0,#1", z("ende")+":", trF("sub r8,r8,#%#x", c-w), "mov r12,#1", z("raus")+":", "ldrb r4,[r4]", "mov r4,r4,lsl #24", "bic pc,r9,#0xF0000000")
	}
	return append(l, ".ltorg")
}

// trMarked is a place that gets a mark: its host address, the stretch's label, the opcode the mark takes the place of.
type trMarked struct {
	key    trKey
	host   int
	label  string
	opcode int
}

// trDirect: 16384 words, what comes behind a mark at this address modulo 16 KB, and 16384 bytes, the opcodes that stood there (tafel_).
func trDirect(marks []trMarked, lockup int) []string {
	w := make([]string, 16384)
	for i := range w {
		w[i] = trF("%#x", lockup)
	}
	o := bytes.Repeat([]byte{trFill}, 16384)
	for _, m := range marks {
		i := (m.host + 1) & 16383
		if o[i] != trFill || m.opcode == trFill {
			trPanic("two marks in one place")
		}
		w[i], o[i] = m.label, byte(m.opcode)
	}
	var l []string
	for i := 0; i < len(w); i += 32 {
		l = append(l, ".word "+strings.Join(w[i:i+32], ","))
	}
	b := trWords(o)
	for i := 0; i < len(b); i += 32 {
		s := make([]string, 32)
		for j := range s {
			s[j] = trF("%#x", b[i+j])
		}
		l = append(l, ".word "+strings.Join(s, ","))
	}
	return l
}

// trTable: how many bits of an address find a mark, and the table; whoever finds his place taken stands behind it (tafel).
func trTable(marks []trMarked) (bits int, lines []string) {
	bits = 8
	for bits < 13 && 1<<bits < 4*len(marks) {
		bits++
	}
	t := map[int]trMarked{}
	last := 1<<bits - 1
	for _, m := range marks {
		i := (m.host ^ m.host>>7) & (1<<bits - 1)
		for t[i].label != "" {
			i++
		}
		t[i] = m
		last = max(last, i)
	}
	lines = make([]string, last+2)
	for i := range lines {
		lines[i] = ".word 0,0,0,0"
		if m, ok := t[i]; ok {
			lines[i] = trF(".word %#x,%s,%d,0", m.host, m.label, m.opcode)
		}
	}
	return bits, lines
}

// trPlaced is a body and its place in the fast RAM.
type trPlaced struct {
	at    int
	lines []string
}

// trPlace: the handler and the bodies into the rooms in the fast RAM, the largest first, each where the least is free (raeume).
func trPlace(handler []string, fast []trFastBody, rooms [][2]int) []trPlaced {
	free := slices.Clone(rooms)
	l := slices.Clone(fast)
	sort.SliceStable(l, func(i, j int) bool { return trBytes(l[i].lines) > trBytes(l[j].lines) })
	var out []trPlaced
	for _, b := range append([]trFastBody{{"marke", handler}}, l...) {
		n := trBytes(b.lines)
		best := -1
		for i, r := range free {
			if r[1] >= n && (best < 0 || r[1] < free[best][1]) {
				best = i
			}
		}
		if best < 0 {
			trPanic("%s does not fit into the fast RAM", b.label)
		}
		out = append(out, trPlaced{free[best][0], b.lines})
		free[best][0] += n
		free[best][1] -= n
	}
	return out
}

// trAllLines: the whole text for the assembler, and where its sections go (zeilen_, abschnitte). first: the table comes
// first, where the handler looks for it.
func trAllLines(q *trRecipe, placed []trPlaced, c *trCode, table []string, first bool) ([]string, map[string]int) {
	l := []string{".syntax unified", ".arm"}
	at := map[string]int{}
	section := func(name string, a int, lines []string) {
		at[name] = a
		l = append(l, ".section "+name+`,"ax",%progbits`)
		for _, x := range lines {
			if x == trAsk {
				l = append(l, trFetch...)
			} else {
				l = append(l, x)
			}
		}
	}
	for j, p := range placed {
		section(trF(".iw%d", j), p.at, p.lines)
	}
	if first {
		section(".ro", q.RO, append(append(append([]string{trF(".balign %d", trTableAt), "tabelle:"}, table...), "tabende:"), c.cart...))
	} else {
		section(".ro", q.RO, c.cart)
		l = append(append(append(l, ".balign 16", "tabelle:"), table...), "tabende:")
	}
	if len(c.vram) > 0 {
		section(".vr0", trTranslVR, c.vram)
	}
	return l, at
}

// trTrueBytes: so many bytes behind e have to be right: wherever an instruction begins that reaches there, the next ones
// begin at the same place from then on (echte).
func trTrueBytes(b0 []byte, e int) int {
	var met [80]int
	for s := -2; s <= 0; s++ {
		for p := e + s; p < e+64; {
			if p >= e {
				met[p-e]++
			}
			_, n := trDecode(b0[p : p+3])
			p += n
		}
	}
	for i, n := range met {
		if n == 3 {
			return i
		}
	}
	return 99
}

// trCopies: the copies of the game's banks with the marks in them -> the parts of a record (kopien).
func trCopies(q *trRecipe, s *trScene, marks []trMarked, mark byte, l *trLayout) map[string][]uint32 {
	fill := func(b []byte, n int) []byte { // (what the game does not have is $FF)
		b = slices.Clone(b)
		for len(b) < n {
			b = append(b, 0xFF)
		}
		return b
	}
	cut := func(a, n int) []byte { return s.cart[min(a, len(s.cart)):min(a+n, len(s.cart))] }
	b0 := fill(append(s.bank0[:0x4000:0x4000], cut(0x4000, 0x200)...), 16896)
	parts := map[string][]uint32{"leer": trWords(b0)}
	banks := map[int][]byte{}
	for _, b := range l.banks {
		banks[b] = fill(cut(16384*b, 16384), 16384)
	}
	a, e := 4096*q.Copy.From, 4096*q.Copy.To
	var part []byte // the pages for VRAM
	if e > 0 {
		n := trTrueBytes(b0, e)
		part = append(append(bytes.Repeat([]byte{trFill}, trBefore), b0[a:e+n]...), bytes.Repeat([]byte{trFill}, trBehind-n)...)
	}
	for _, m := range marks {
		switch k := m.key; {
		case k.bank != 0:
			banks[trBankOf(k, q.Top)][k.a-0x4000] = mark
		case a <= k.a && k.a < e:
			part[trBefore+k.a-a] = mark
		default:
			b0[k.a] = mark
		}
	}
	parts["b0"], parts["teil"] = trWords(b0), trWords(part)
	for b, x := range banks {
		parts[trF("bank%d", b)] = trWords(x)
	}
	return parts
}

func trWords(b []byte) []uint32 {
	w := make([]uint32, len(b)/4)
	for i := range w {
		w[i] = binary.LittleEndian.Uint32(b[4*i:])
	}
	return w
}

// trRecord makes the words of one part of a file (rezept.satz). emu is the emulator's .gba file, cart the game; progress
// (may be nil) is told how much is done, from 0 to 1.
func trRecord(q *trRecipe, k *trKern, emu, cart []byte, progress func(float64)) (out []uint32, err error) {
	defer func() {
		if err != nil {
			out = nil
		}
	}()
	defer trCatch(&err)
	if progress == nil {
		progress = func(float64) {}
	}
	out = q.join(trMakeParts(q, k, emu, cart, progress).parts)
	progress(1)
	return out, nil
}

// trMade is what the words of a record come from.
type trMade struct {
	parts    map[string][]uint32 // by the names the recipe has for them
	code     *trCode
	sections map[string][]uint32
}

func trMakeParts(q *trRecipe, k *trKern, emu, cart []byte, progress func(float64)) *trMade {
	s := trNewScene(q, k, emu, cart)
	p := trNewPlan(q, s)
	lockup := k.name("_lockup")
	mark := trMarkOf(q.Live, lockup)
	direct := mark != trFill
	var places []trKey
	for i, key := range p.keys {
		if direct && i < len(q.Marks) && q.Marks[i] != 0 {
			places = append(places, key)
		}
	}
	l := trNewLayout(q, p, places)
	u := trFinalEnv(q, s, l)
	c := trTranslateAll(u, p, progress)
	progress(.8)
	var marks []trMarked
	for i, key := range p.keys {
		if i < len(q.Marks) && q.Marks[i] != 0 {
			marks = append(marks, trMarked{key, u.host(key), p.label[key], u.opcode(key)})
		}
	}
	var table, handler []string
	if direct {
		table, handler = trDirect(marks, lockup), trMarkCode((q.RO+trTableAt-1)&-trTableAt)
	} else {
		var bits int
		bits, table = trTable(marks)
		handler = trSearchCode(bits, lockup)
	}
	parts := trCopies(q, s, marks, mark, l)
	texts := [][]string{c.cart, c.vram}
	for _, b := range c.fast {
		texts = append(texts, b.lines)
	}
	if len(c.vram) > 0 {
		handler = append(handler, trStation...)
	}
	placed := trPlace(append(handler, trColourCode(u, texts...)...), c.fast, q.Rooms)
	lines, at := trAllLines(q, placed, c, table, direct)
	sections := trAssemble(lines, at)
	parts["ro"], parts["vr"] = sections[".ro"], sections[".vr0"]
	for j := range placed {
		parts[trF("iw%d", j)] = sections[trF(".iw%d", j)]
	}
	return &trMade{parts, c, sections}
}

// join puts the parts between the words that are the same for every game.
func (q *trRecipe) join(parts map[string][]uint32) []uint32 {
	rest := trWords(q.Rest)
	out := make([]uint32, 0, len(rest))
	for _, h := range q.Holes {
		n := h.At - len(out)
		w := parts[h.Part]
		if n < 0 || n > len(rest) || h.From < 0 || h.Length < 0 || h.From > len(w) || h.Length > len(w)-h.From {
			trPanic("the recipe does not fit: %d words of %s", h.Length, h.Part)
		}
		out = append(append(out, rest[:n]...), w[h.From:h.From+h.Length]...)
		rest = rest[n:]
	}
	if out = append(out, rest...); len(out) != q.Length {
		trPanic("the recipe does not fit: %d words instead of %d", len(out), q.Length)
	}
	return out
}

// trBuild makes the file: the emulator, the game and a record for each part, in their order (rezept.baue). The result is
// the very file that was tested when the recipe was made, or there is an error.
func trBuild(parts []trRecipe, k *trKern, emu, cart []byte, progress func(float64)) (file []byte, err error) {
	defer func() {
		if err != nil {
			file = nil
		}
	}()
	defer trCatch(&err)
	if progress == nil {
		progress = func(float64) {}
	}
	const rom = 0x08000000
	at := k.name("layout_blob") - rom
	d := slices.Clone(emu)
	put := func(o int, l ...int) {
		for i, x := range l {
			binary.LittleEndian.PutUint32(d[o+4*i:], uint32(x))
		}
	}
	for i := range parts {
		q := &parts[i]
		if fmt.Sprintf("%x", sha1.Sum(cart)) != q.Game {
			return nil, fmt.Errorf("this recipe is for another game, or for another version of it")
		}
		if binary.LittleEndian.Uint32(d[at:]) != 0x59414C53 {
			return nil, fmt.Errorf("this Satoru build has no place for translations")
		}
		n, table := int(binary.LittleEndian.Uint32(d[at+4:])), int(binary.LittleEndian.Uint32(d[at+8:]))
		if n == 0 {
			d = append(d, cart...)
			for len(d)%16 != 0 {
				d = append(d, 0xFF)
			}
			table = rom + len(d)
			d = append(d, make([]byte, 12*16)...)
		}
		for rom+len(d) < q.Basis && len(d) < 1<<25 { // (a recipe that comes from another build: its table and the copies of the banks have places that go by the address)
			d = append(d, 0xFF)
		}
		base := rom + len(d)
		if base != q.Basis {
			return nil, fmt.Errorf("this recipe is not for this Satoru build")
		}
		w, err := trRecord(q, k, emu, cart, func(x float64) { progress((float64(i) + x) / float64(len(parts))) })
		if err != nil {
			return nil, err
		}
		put(table-rom+12*n, int(binary.LittleEndian.Uint32(cart[0x14C:])), q.Mode, (base-table)/4)
		for _, x := range w {
			d = binary.LittleEndian.AppendUint32(d, x)
		}
		put(at+4, n+1, table)
		if fmt.Sprintf("%x", sha256.Sum256(d)) != q.File {
			return nil, fmt.Errorf("the file that was built is not the one that was tested")
		}
	}
	return d, nil
}
