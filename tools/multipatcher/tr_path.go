package main

// The translator, part 6: from a path through Game Boy code (the instructions in the order they run, with side ways)
// to events (Python: weg.py).

import (
	"fmt"
	"hash/crc32"
	"strings"
)

const (
	trSegment  = 72 // a line's cycles are asked for in pieces of about so many
	trMaxRun   = 16 // colour writes made at once: so many at most
	trBCPS     = 0x68
	trBCPD     = 0x69
	trDescSize = 14 // flags that take a longer description than this are made instead
)

// trStep is one instruction of a path and where the path goes on.
type trStep struct {
	key  trKey
	i    *trInst
	next trKey
	last bool // where it goes on is not known: the path ends here
}

type trEvKind uint8

const (
	trEvTime     trEvKind = iota // the cycles up to the next one of these are taken from the line, or we leave (takt)
	trEvGuard                    // an address lies where it did when the recipe was made, or we leave (wache)
	trEvSmooth                   // the low half of a pointer will not run over, or we leave (glatt)
	trEvLoad                     // (lade)
	trEvStore                    // (lege)
	trEvRead                     // a byte from the cartridge's RAM, by the routine that stands for the page now (lies)
	trEvVRAM                     // a store by the page's routine (vram)
	trEvMapper                   // a store into the cartridge's switches (mapper)
	trEvRAMBank                  // a constant to $FF70 (rambank)
	trEvReg                      // a register by its routine, which needs little (reg)
	trEvBCPS                     // a store to $FF68 (bcps)
	trEvLine                     // LY (zeile)
	trEvHand                     // an access the emulator's routine makes; it may move the line's end (hand)
	trEvTight                    // is there time for one unit of a run of colour writes? (eng)
	trEvColours                  // a run of colour writes (farben)
	trEvFlags                    // the flags are made (flagge)
	trEvHome                     // registers are brought home, and are called by new names from here on (heim)
	trEvSide                     // if this is so, we leave (seite)
	trEvSame                     // if this value is not so, we leave (gleich)
	trEvBank                     // if another bank is at $4000, we leave (bank)
	trEvKeepBank                 // if this address is in the ROM, we leave (banktreu)
	trEvDI                       //
	trEvEI                       //
	trEvDAA                      //
	trEvSPFree                   // if the stack would lie among the registers, we leave (spfrei)
	trEvEnd                      // (ende)
)

// trEvent is something that happens on a path. Those that may leave it have snap, key and back.
type trEvent struct {
	kind  trEvKind
	n     int   // the instruction it belongs to
	fv    int   // which flags word is there
	own   []int // the values it needs
	hot   []int // those that the way through needs; the rest only a way out
	made  []int // the values that are there behind it
	snap  []int // registers and flags there
	key   trKey // the instruction to go on at
	keyed bool  // (trEvReg: the routine wants to know it)
	back  int   // cycles to give back
	late  bool  // the line may be over already (spaet)
	other bool  // it goes on at another place than the instruction itself (weiter)

	cost  int
	addr  int // a value: the address
	v     int // a value: what is stored, compared, asked
	cls   trClass
	w     int // bytes at once
	rng   *[2]int
	even  bool
	leaf  int // the value that is read
	reg   int // an I/O register
	k     int // a constant to compare with
	bank  int
	table bool  // the table of pages may be another one behind it (neuver)
	banks bool  // the routine changes the RAM bank
	next  trKey // the instruction behind it

	flags [4]int
	todo  []trHome // what is brought home
	names []trHome // and what it is called from then on

	k0, k1 int      // trEvSmooth: so far is counted
	roots  []trRoot // the pointers it is good for
	done   bool

	run   *trRun
	ops   []trColourOp
	after []int // registers and flags behind a run

	open bool // trEvEnd: the place to go on is a value
	goal int  // that value
	idle int  // cycles of a pass, if the path is a loop that only waits
	rate []trKey
}

// trHome is a register and a value for it.
type trHome struct{ r, n int }

// trRoot is a pointer, and how far from it the first address asked for is.
type trRoot struct{ n, k int }

// trSmoothed: a pointer whose low half is known not to run over: the event that asks, how far behind the value it asks.
type trSmoothed struct {
	e *trEvent
	k int
}

// trCell is a word on the stack that is known.
type trCell struct {
	a, v int
	cls  trClass
}

// ---- values in words that another stretch's graph understands

type trDesc struct {
	op   trKind
	kids []*trDesc
	rest []int
}

// trFlags describes the four flags; key is what tells one description from another: the way Python writes it.
type trFlags struct {
	d   [4]*trDesc
	key string
}

// describe -> nil: too long (weg.beschreibe).
func (g *trGraph) describe(n int) *trDesc {
	todo := []int{n}
	for k := 0; len(todo) > 0; k++ {
		if k >= trDescSize {
			return nil
		}
		x := todo[len(todo)-1]
		todo = append(todo[:len(todo)-1], g.kids(x)...)
	}
	return g.describeAll(n)
}

func (g *trGraph) describeAll(n int) *trDesc {
	x := g.n[n]
	d := &trDesc{op: x.op}
	for _, y := range g.kids(n) {
		d.kids = append(d.kids, g.describeAll(y))
	}
	switch x.op {
	case trIn, trFin, trK8, trK16, trKB, trLd, trLw, trIo:
		d.rest = []int{x.a[0]} // (registers and flags without the number of their name)
	case trShl, trShr, trRol, trAddk, trShlw, trShrw, trBit:
		d.rest = []int{x.a[1]}
	}
	return d
}

func (d *trDesc) write(b *strings.Builder) {
	fmt.Fprintf(b, "('%s'", trKindName[d.op])
	for _, x := range d.kids {
		b.WriteString(", ")
		x.write(b)
	}
	for _, x := range d.rest {
		switch d.op {
		case trIn:
			fmt.Fprintf(b, ", '%s'", trRegName[x])
		case trFin:
			fmt.Fprintf(b, ", '%c'", "znhc"[x])
		default:
			fmt.Fprintf(b, ", %d", x)
		}
	}
	b.WriteString(")")
}

func trNewFlags(d [4]*trDesc) *trFlags {
	var b strings.Builder
	for i, x := range d {
		b.WriteString([4]string{"(", ", ", ", ", ", "}[i])
		x.write(&b)
	}
	b.WriteString(")")
	return &trFlags{d, b.String()}
}

// label is the end of the name of a stretch that takes the flags like this.
func (f *trFlags) label() string {
	return fmt.Sprintf("v%x", crc32.ChecksumIEEE([]byte(f.key))&0xFFFFF)
}

// build makes the value in a new graph (weg.baue).
func (d *trDesc) build(g *trGraph) int {
	var a [4]int
	switch {
	case d.op == trIn || d.op == trFin:
		return g.mk(d.op, d.rest[0], 0)
	case d.op.constant():
		return g.mk(d.op, d.rest[0])
	}
	if len(d.kids) == 0 {
		panic(trLost{trKindName[d.op]})
	}
	for i, x := range d.kids {
		a[i] = x.build(g)
	}
	copy(a[len(d.kids):], d.rest)
	return g.again(d.op, a)
}

// ---- new names for values

// trNames: how values are called from here on (m), and which of the old names are gone.
type trNames struct {
	g    *trGraph
	m    map[int]int
	gone []int
	memo map[int]int
}

// of: value n with the new names; trNone: it needs something that is gone (weg.um).
func (u *trNames) of(n int) int {
	u.memo = map[int]int{}
	return u.say(n)
}

func (u *trNames) say(n int) int {
	if x, ok := u.m[n]; ok {
		return x
	}
	if x, ok := u.memo[n]; ok {
		return x
	}
	u.memo[n] = trNone
	g := u.g
	if !g.walk([]int{n}, func(x int) bool { return g.op(x).wasRead() || trHasInt(u.gone, x) }) {
		u.memo[n] = n // (nothing in it has gone)
		return n
	}
	r := trNone
	if o := g.op(n); !o.leaf() {
		a := *g.arg(n)
		whole := true
		for i := range g.kids(n) {
			a[i] = u.say(a[i])
			whole = whole && a[i] != trNone
		}
		if whole {
			r = g.again(o, a)
		}
	}
	if r == trNone {
		for _, w := range g.n[n].alt { // the old value from the new one
			p, ok := u.m[w.p]
			if !ok {
				continue
			}
			y := u.say(w.y)
			if y == trNone || w.by == trBySubw {
				continue
			}
			switch w.by {
			case trBySubk:
				r = g.addk(p, -g.k(y))
			case trByAdd:
				r = g.add(p, y)
			default:
				r = g.sub(p, y)
			}
			break
		}
	}
	u.memo[n] = r
	return r
}

// split takes a constant off a pointer (erz.split).
func (g *trGraph) split(a int) (base, off int) {
	if x := &g.n[a]; x.op == trAddk {
		return x.a[0], (x.a[1] ^ 0x8000) - 0x8000
	}
	return a, 0
}

// ---- runs of colour writes

// trColour is a value for a colour register, told without the graph: A, a constant, or half a register pair.
type trColour struct {
	is  byte // 'a', 'k', 'r'
	k   int
	r   int
	low bool
}

type trColourOp struct {
	reg int
	v   trColour
	n   int // the instruction; in an event: cycles to give back
}

// trFixed is a pointer that has to stand at a certain place when a run begins; r "c": C alone.
type trFixed struct {
	r string
	v int
}

// trRun is a run of colour writes ($FF69). The emulator's routine does the first one; the others go straight into the
// palettes if it would keep them, too (trColourCode, trGen.colours). Two sorts:
// the same unit z times, ld a,(de) / inc e / ldh ($69),a or the like: as many as the line has time for, then the way out;
// or (mixed) constants and registers, with writes of $FF68 between them, all of them.
type trRun struct {
	mixed bool
	n     int // instructions
	fixed []trFixed
	ops   []trColourOp // mixed

	z, l  int    // so many units, of so many instructions
	r     int    // the pointer
	rname string // and its name
	cls   trClass
	u, w  int  // cycles of a unit, and before the write in it
	inc   trOp // what counts the pointer, if not the load itself
	short bool // the last unit does not count it (ohne)
	bytes int  // of a unit's code
}

// trRunAt: does a run begin at step k0? (weg.farbfolge)
func trRunAt(steps []trStep, k0 int, cost []int) *trRun {
	if trIsFlow(steps[k0].i.op.o) {
		return nil
	}
	if f := trRunOfUnits(steps, k0, cost); f != nil {
		return f
	}
	return trRunMixed(steps, k0, cost)
}

// trIsFlow: what ends a block (alt.FLOW).
func trIsFlow(o string) bool {
	switch o {
	case "jr", "jp", "call", "rst", "ret", "reti":
		return true
	}
	return false
}

func (i *trInst) writesColour() bool {
	if !i.isStore() || i.op.o != "sth" && i.op.o != "stc" && i.op.o != "sta" {
		return false
	}
	n, _ := i.ioReg()
	a := i.needs()
	return n == trBCPD && (a == trFree || a == trTime)
}

func trSum(l []int) int {
	n := 0
	for _, x := range l {
		n += x
	}
	return n
}

// (weg.farbreihe)
func trRunOfUnits(steps []trStep, k0 int, cost []int) *trRun {
	i := steps[k0].i
	if i.op.o != "lda" || i.op.r == "hl-" || i.pages == 0 || i.rng == nil {
		return nil
	}
	if n, _ := i.ioReg(); n != trNone {
		return nil
	}
	f := &trRun{rname: i.op.r[:2], cls: trClassOf(i.pages, false), l: 3, z: 1}
	f.r, _ = trPairOf(f.rname)
	if f.r == trRHL {
		f.l = 2
	}
	switch f.cls {
	case trCWram0, trCWramX, trCWram, trCRom0, trCRomX, trCRom, trCHram:
	default:
		return nil
	}
	if k0+f.l > len(steps) {
		return nil
	}
	l := steps[k0 : k0+f.l]
	s := 1
	for s < f.l && !l[s].i.writesColour() {
		s++
	}
	if s == f.l {
		return nil
	}
	o := l[s].i.op
	if o.o == "sta" && (o.r == "hl+" || o.r == "hl-" || o.r == f.rname) || o.o == "stc" && f.r == trRBC {
		return nil
	}
	if f.l == 3 {
		f.inc = l[3-s].i.op
		low := trOp{o: "inc", r: "e"}
		if f.r == trRBC {
			low.r = "c"
		}
		if f.inc != (trOp{o: "inc16", r: f.rname}) && !(f.inc == low && l[3-s].i.eben) {
			return nil
		}
	}
	K := cost[k0 : k0+f.l]
	a0 := steps[k0].key.a
	another := func() bool {
		if f.z >= trMaxRun || k0+(f.z+1)*f.l > len(steps) {
			return false
		}
		at := k0 + f.z*f.l
		for j := range l {
			x := steps[at+j]
			if x.i.op != l[j].i.op || cost[at+j] != K[j] || x.key.a != a0+(steps[k0+f.l].key.a-a0)*f.z+l[j].key.a-a0 {
				return false
			}
		}
		return trClassOf(steps[at].i.pages, false) == f.cls && steps[at+s].i.writesColour() && (f.l == 2 || steps[at+3-s].i.eben || f.inc.o == "inc16")
	}
	for another() {
		f.z++
	}
	n := k0 + f.z*f.l
	if f.r == trRHL && f.z < trMaxRun && n+2 <= len(steps) && steps[n].i.op == (trOp{o: "ld", r: "a", r2: "(hl)"}) && steps[n+1].i.op == l[1].i.op && cost[n] == K[0] &&
		trClassOf(steps[n].i.pages, false) == f.cls && steps[n+1].i.writesColour() {
		f.z++
		f.short = true // (the last one leaves the pointer)
	}
	if f.z < 3 {
		return nil
	}
	switch o.o {
	case "stc":
		f.fixed = []trFixed{{"c", trBCPD}}
	case "sta":
		f.fixed = []trFixed{{o.r, 0xFF00 + trBCPD}}
	}
	f.n, f.u, f.w, f.bytes = f.z*f.l, trSum(K), trSum(K[:s]), steps[k0+f.l].key.a-a0
	return f
}

// (weg.farbmuster)
func trRunMixed(steps []trStep, k0 int, cost []int) *trRun {
	var off [trRegs]int
	var ops []trColourOp
	var fixed []trFixed
	var best *trRun
	a := trColour{is: 'a'}
	time, writes := 0, 0
	half := func(r string) (trColour, bool) {
		p, low := trPairOf(r)
		return trColour{is: 'r', r: p, low: low}, off[p] == 0
	}
	for n := k0; n < len(steps); n++ {
		i := steps[n].i
		op := &i.op
		time += cost[n]
		if time > 160 || writes >= trMaxRun {
			break
		}
		if !i.isStore() {
			ok := true
			switch {
			case op.o == "ld" && op.r == "a" && op.r2 != "(hl)":
				if op.r2 != "a" {
					a, ok = half(op.r2)
				}
			case op.o == "nop":
			case op.o == "ldi" && op.r == "a":
				a = trColour{is: 'k', k: op.n}
			default:
				ok = false
			}
			if !ok {
				break
			}
			continue
		}
		reg, _ := i.ioReg()
		v, ok := a, true
		if op.o == "ldi" {
			v = trColour{is: 'k', k: op.n}
		} else if op.o == "ld" && op.r2 != "a" {
			v, ok = half(op.r2)
		}
		if need := i.needs(); reg != trBCPS && reg != trBCPD || need != trFree && need != trTime || !ok || op.o == "stnn" || reg == trBCPS && writes > 0 && (v.is != 'k' || v.k&0x80 == 0) {
			break
		}
		if op.o != "sth" { // (where the pointer has to stand at the run's beginning)
			w := trFixed{"hl", 0xFF00 + reg - off[trRHL]}
			if op.o == "stc" {
				w = trFixed{"c", (reg - off[trRBC]) & 255}
			} else if op.o == "sta" {
				p, _ := trPairOf(op.r)
				w = trFixed{op.r[:2], 0xFF00 + reg - off[p]}
			}
			known := false
			for _, x := range fixed {
				if x.r == w.r {
					known = true
					ok = x == w
				}
			}
			if !ok {
				break
			}
			if !known {
				fixed = append(fixed, w)
			}
			if op.r == "hl+" {
				off[trRHL]++
			} else if op.r == "hl-" {
				off[trRHL]--
			}
		}
		ops = append(ops, trColourOp{reg, v, n})
		if reg == trBCPD {
			writes++
			if writes >= 3 {
				best = &trRun{mixed: true, n: n - k0 + 1, ops: ops[:len(ops):len(ops)], fixed: fixed[:len(fixed):len(fixed)]}
			}
		}
	}
	return best
}

// ---- the pieces of a path

type trPieces struct {
	start []bool         // here the line's cycles are asked for
	runs  map[int]*trRun // the runs of colour writes, by their first step
	cost  []int          // cycles of every step (none for those that ask by themselves)
	hand  []bool         // behind it the time has to be asked again
}

// (weg.stuecke_)
func trCut(steps []trStep) *trPieces {
	N := len(steps)
	p := &trPieces{make([]bool, N), map[int]*trRun{}, make([]int, N), make([]bool, N)}
	for n, s := range steps {
		// cycles of a step in the direction the path takes (weg.kosten)
		p.cost[n] = s.i.ct
		if !s.last && s.i.op.cc != "" && s.next.a == s.i.next() {
			p.cost[n] = s.i.cy
		}
		p.hand[n] = s.i.asksTime()
	}
	inside, behind := make([]bool, N+1), make([]bool, N+1)
	for n := 0; n < N; {
		f := trRunAt(steps, n, p.cost)
		if f == nil {
			n++
			continue
		}
		p.runs[n] = f
		for j := n + 1; j < n+f.n; j++ {
			inside[j] = true
		}
		n += f.n
		if !f.mixed {
			behind[n] = true
		}
	}
	p.start[0] = true
	c := 0
	for n := range steps {
		f := p.runs[n]
		if n > 0 && !inside[n] {
			next := p.cost[n]
			if f != nil {
				next = trSum(p.cost[n : n+f.n])
			}
			if p.hand[n-1] || f != nil && !f.mixed || behind[n] || c+next > trSegment && c != 0 {
				p.start[n] = true
				c = 0
			}
		}
		c += p.cost[n]
	}
	for n, f := range p.runs { // (their order does not matter)
		if !f.mixed {
			clear(p.cost[n : n+f.n])
		}
	}
	return p
}

// ---- the events

type trPath struct {
	*trPieces
	g      *trGraph
	steps  []trStep
	st     *trState
	ev     []*trEvent
	ver    [trRegs]int // how often the registers got new names
	fv     int         // and the flags
	ids    int         // values read so far
	rest   []int       // the cycles from every step to the end of its piece
	cells  []trCell
	smooth map[int]trSmoothed
	n      int   // the step
	key    trKey // where it is
	snap0  []int // the state before it
	goal   int
	bank   int // the bank at $4000 that this code knows to be there (0: not known)
}

// trEvents turns a path into events (weg.ereignisse). end: the key behind the path; open: it is not known. safe: the
// steps before which everything is brought home. fl: how the flags are described at the beginning, if they are not in
// the flags word.
func trEvents(g *trGraph, steps []trStep, end trKey, open bool, safe map[int]bool, fl *trFlags) []*trEvent {
	p := &trPath{g: g, steps: steps, st: g.trBegin(fl), smooth: map[int]trSmoothed{}, goal: trNone, bank: steps[0].key.bank}
	p.trPieces = trCut(steps)
	N := len(steps)
	p.rest = make([]int, N+1)
	for n := N - 1; n >= 0; n-- {
		p.rest[n] = p.cost[n]
		if n+1 < N && !p.start[n+1] {
			p.rest[n] += p.rest[n+1]
		}
	}
	for n := 0; n < N; {
		p.n, p.key = n, steps[n].key
		f := p.runs[n]
		if p.start[n] && (f == nil || f.mixed) {
			e := p.leave(trEvTime, nil, p.st.all())
			e.cost, e.late = p.rest[n], n > 0 && p.hand[n-1]
		}
		if safe[n] {
			p.settle(true, true)
		}
		p.snap0 = p.st.all()
		if f != nil {
			p.colours(f)
			n += f.n
			continue
		}
		p.step(steps[n].i, steps[n].next, steps[n].last)
		n++
	}
	p.n = N - 1
	head, first := steps[0].key, steps[0].i
	var need []int
	if p.goal != trNone {
		need = []int{p.goal}
	}
	e := p.add(trEvEnd, need, p.st.all())
	e.key, e.open, e.late, e.goal, e.bank = end, open, p.hand[N-1], p.goal, p.bank
	if open {
		e.rate = first.sc.goals[steps[N-1].key]
	} else if end == head {
		e.idle = first.sc.idle[head]
	}
	return p.ev
}

// add makes an event that needs these values, and the state if it may leave.
func (p *trPath) add(kind trEvKind, need []int, snap []int) *trEvent {
	e := &trEvent{kind: kind, snap: snap, fv: p.fv, n: p.n, addr: trNone, v: trNone, leaf: trNone, reg: trNone, goal: trNone}
	e.own = make([]int, 0, len(need)+len(snap))
	for _, x := range need {
		if x != trNone {
			e.own = append(e.own, x)
		}
	}
	e.hot = e.own[:len(e.own):len(e.own)]
	e.own = append(e.own, snap...)
	if kind == trEvEnd {
		e.hot = e.own
	}
	p.ev = append(p.ev, e)
	return e
}

// leave makes an event that may leave at the instruction we are at.
func (p *trPath) leave(kind trEvKind, need []int, snap []int) *trEvent {
	e := p.add(kind, need, snap)
	e.key, e.back = p.key, p.rest[p.n]
	return e
}

// with: these values and all registers and flags.
func (p *trPath) with(l ...int) []int { return append(l, p.st.all()...) }

// settle: the scratch registers are lost now. Registers that are made from something that was read are brought home
// (all: every one that has changed), the flags are made if they cannot be told any longer (flags: in any case)
// -> how values are called behind it (weg.ereignisse.sperre).
func (p *trPath) settle(all, flags bool, also ...int) *trNames {
	g, st := p.g, p.st
	name := func(r int) int { return g.mk(trIn, r, p.ver[r]) }
	var todo []trHome
	var in [trRegs]bool
	for r, w := range st.r {
		if (all || trHasInt(also, r)) && w != name(r) || g.walk([]int{w}, func(x int) bool { return g.op(x).wasRead() }) {
			todo = append(todo, trHome{r, w})
			in[r] = true
		}
	}
	for {
		var lost, more []int
		for _, t := range todo {
			lost = append(lost, name(t.r))
		}
		for r, w := range st.r {
			if !in[r] && w != name(r) && g.walk([]int{w}, func(x int) bool { return trHasInt(lost, x) }) {
				more = append(more, r)
			}
		}
		if more == nil {
			break
		}
		for _, r := range more {
			todo = append(todo, trHome{r, st.r[r]})
			in[r] = true
		}
	}
	// a value whose home is written over may still be somebody else's name for itself
	u := &trNames{g: g, m: map[int]int{}}
	made := make([]int, len(todo))
	names := make([]trHome, len(todo))
	for j, t := range todo {
		made[j] = g.mk(trIn, t.r, p.ver[t.r]+1)
		names[j] = trHome{t.r, made[j]}
	}
	for j, t := range todo {
		u.m[t.n] = made[j]
		if t.r != trRA && t.r != trRSP {
			y := g.hi(made[j])
			u.m[g.hi(t.n)] = y
			y = g.lo(made[j])
			u.m[g.lo(t.n)] = y
		}
	}
	for j, t := range todo {
		if t.r == trRA {
			u.m[t.n] = made[j]
		}
	}
	for x := range u.m { // (their order does not matter)
		if g.op(x).constant() {
			delete(u.m, x)
		}
	}
	for _, t := range todo {
		u.gone = append(u.gone, name(t.r))
	}
	F := st.f
	var f, old [4]int
	lost := false
	for i, x := range F {
		f[i] = u.of(x)
		lost = lost || f[i] == trNone
	}
	for i := range old {
		old[i] = g.mk(trFin, i, p.fv)
	}
	if flags && F != old || lost {
		e := p.add(trEvFlags, append(F[:len(F):len(F)], st.r[:]...), nil)
		e.flags = F
		p.fv++
		for i := range f {
			f[i] = g.mk(trFin, i, p.fv)
		}
		e.made = []int{g.mk(trF3, p.fv)}
	} else if todo == nil {
		return &trNames{g: g}
	}
	st.f = f
	for j, t := range todo { // (a pointer known to stay in its page is known under its new name, too)
		b, k := g.split(t.n)
		if s, ok := p.smooth[b]; ok && t.r != trRA {
			p.smooth[made[j]] = trSmoothed{s.e, s.k - k}
			s.e.roots = append(s.e.roots, trRoot{made[j], s.k - k})
		}
	}
	if todo != nil {
		e := p.add(trEvHome, st.r[:], nil)
		e.todo, e.made, e.names = todo, made, names
		for j, t := range todo {
			p.ver[t.r]++
			st.r[t.r] = made[j]
		}
	}
	for _, c := range append([]trCell(nil), p.cells...) {
		x := u.of(c.a)
		y := u.of(c.v)
		p.forget(func(d trCell) bool { return d.a == c.a })
		if x != trNone && y != trNone {
			p.keep(trCell{x, y, c.cls})
		}
	}
	return u
}

// forget drops the known words on the stack for which f says so.
func (p *trPath) forget(f func(c trCell) bool) {
	l := p.cells[:0]
	for _, c := range p.cells {
		if !f(c) {
			l = append(l, c)
		}
	}
	p.cells = l
}

func (p *trPath) keep(c trCell) {
	for i := range p.cells {
		if p.cells[i].a == c.a {
			p.cells[i] = c
			return
		}
	}
	p.cells = append(p.cells, c)
}

// halfStep: inc l and the like: a pointer w as a whole goes on by d, if its low half does not run over. That is asked
// once for all the steps on the way (weg.ereignisse.halb).
func (p *trPath) halfStep(w, d int) int {
	g := p.g
	if g.k(w) != trNone {
		return trNone
	}
	b, k := g.split(w)
	if t, ok := p.smooth[b]; !ok {
		e := p.leave(trEvSmooth, []int{w}, p.snap0)
		e.v, e.k0, e.k1, e.roots = w, min(0, d), max(0, d), []trRoot{{b, k}}
		p.smooth[b] = trSmoothed{e, k}
	} else {
		j := k - t.k
		a, z := min(t.e.k0, j, j+d), max(t.e.k1, j, j+d)
		if z-a > 255 {
			return trNone
		}
		t.e.k0, t.e.k1 = a, z
	}
	return g.addk(w, d)
}

// guard: address a lies where it did.
func (p *trPath) guard(a int, cls trClass, rng *[2]int) *trEvent {
	e := p.leave(trEvGuard, []int{a}, p.snap0)
	e.addr, e.cls, e.w, e.rng = a, cls, 1, rng
	return e
}

// load reads w bytes at a (lade).
func (p *trPath) load(a int, cls trClass, i *trInst, w int) int {
	op := trLd
	if w == 2 {
		for _, c := range p.cells {
			if c.a == a {
				return c.v
			}
		}
		op = trLw
	}
	p.ids++
	n := p.g.mk(op, p.ids)
	e := p.leave(trEvLoad, []int{a}, p.snap0)
	e.addr, e.cls, e.w, e.rng, e.leaf, e.even, e.made = a, cls, w, i.rng, n, i.even, []int{n}
	return n
}

// readRAM reads a byte from the cartridge's RAM: by the routine that stands for the page now (lies).
func (p *trPath) readRAM(a int, i *trInst) int {
	if p.g.k(a) == trNone {
		p.guard(a, trCSram, i.rng)
	}
	a = p.settle(false, false).of(a)
	p.ids++
	l := p.g.mk(trIo, p.ids)
	e := p.add(trEvRead, p.with(a), nil)
	e.addr, e.leaf, e.made = a, l, []int{l}
	return l
}

// store writes w bytes at a (lege).
func (p *trPath) store(a, v int, cls trClass, i *trInst, w int, rng *[2]int) {
	g := p.g
	ab, ak := g.split(a)
	p.forget(func(c trCell) bool {
		b, k := g.split(c.a)
		if b == ab {
			return k-ak < 2 && ak-k < 2
		}
		return c.cls == cls || (c.cls == trCWram || cls == trCWram) && c.cls != trCHram && cls != trCHram
	})
	e := p.leave(trEvStore, []int{a, v}, p.snap0)
	e.addr, e.v, e.cls, e.w, e.rng, e.even = a, v, cls, w, rng, i.even
	if w == 2 {
		p.keep(trCell{a, v, cls})
	}
}

// readAt, writeAt: one byte (zugriff).
func (p *trPath) readAt(a int, i *trInst) int {
	c := trClass(0)
	if k := p.g.k(a); k == trNone {
		c = trClassOf(i.pages, false)
	} else {
		c = trClassAt(k)
	}
	if c == trCSram {
		return p.readRAM(a, i)
	}
	return p.load(a, c, i, 1)
}

func (p *trPath) writeAt(a int, i *trInst, v int) {
	c := trClass(0)
	if k := p.g.k(a); k == trNone {
		c = trClassOf(i.pages, true)
	} else {
		c = trClassAt(k)
	}
	p.store(a, v, c, i, 1, i.rng)
}

// side: if cond, the way goes on at key (seite).
func (p *trPath) side(cond int, key trKey, back int) {
	e := p.add(trEvSide, []int{cond}, p.st.all())
	e.v, e.key, e.back, e.other = cond, key, back, key != p.key
}

// isC: C has to be this number, or we leave.
func (p *trPath) isC(n int) {
	g := p.g
	q := g.lo(p.st.r[trRBC])
	q = g.z(g.sub(q, g.k8(n)))
	if g.op(q) != trKB || g.k(q) == 0 {
		p.side(g.not(q), p.key, p.rest[p.n])
	}
}

// same: value v has to be this number, or we leave.
func (p *trPath) same(v, k int) {
	if p.g.k(v) != k {
		e := p.leave(trEvSame, []int{v}, p.snap0)
		e.v, e.k = v, k
	}
}

// colours: a run of colour writes (folge_).
func (p *trPath) colours(f *trRun) {
	g, st := p.g, p.st
	for _, x := range f.fixed { // its pointers stand where they stood
		if x.r == "c" {
			p.isC(x.v)
		} else {
			r, _ := trPairOf(x.r)
			p.same(st.r[r], x.v)
		}
	}
	p.settle(true, false)
	if f.mixed {
		for _, s := range p.steps[p.n : p.n+f.n] { // what the instructions leave behind
			op := &s.i.op
			switch {
			case op.o == "sta":
				p.count(op.r)
			case op.o == "ldi" && op.r == "a":
				st.r[trRA] = g.k8(op.n)
			case op.o == "ld" && op.r == "a":
				st.r[trRA] = st.get(g, op.r2)
			}
		}
		e := p.add(trEvColours, st.all(), nil)
		e.run = f
		for _, x := range f.ops {
			e.ops = append(e.ops, trColourOp{x.reg, x.v, p.rest[x.n]})
		}
		return
	}
	var fl []int
	for _, x := range st.f {
		if g.op(x) != trFin {
			fl = append(fl, x)
		}
	}
	if g.walk(fl, func(x int) bool { return g.op(x) == trIn && (g.arg(x)[0] == trRA || g.arg(x)[0] == f.r) }) {
		p.settle(false, true) // (the flags may no longer be told from A and the pointer: both change)
	}
	p.snap0 = st.all()
	P := st.r[f.r]
	e := p.leave(trEvTight, nil, p.snap0)
	e.cost, e.back, e.late = f.u, 0, p.n > 0 && p.hand[p.n-1]
	for j := 0; j < f.z; j++ {
		rng := p.steps[p.n+j*f.l].i.rng
		if rng == nil {
			trPanic("the recipe lacks the addresses of a run of colour writes")
		}
		p.guard(g.addk(P, j), f.cls, rng).back = 0
	}
	if f.inc.o == "inc" {
		w := P
		for j := 0; j < f.z; j++ {
			if w = p.halfStep(w, 1); w == trNone {
				trPanic("a run of colour writes with a pointer that cannot be told")
			}
		}
	}
	a := g.mk(trIn, trRA, p.ver[trRA]+1)
	q := g.mk(trIn, f.r, p.ver[f.r]+1)
	need := []int{P}
	for r, w := range st.r {
		if r != trRA && r != f.r {
			need = append(need, w)
		}
	}
	e = p.add(trEvColours, append(need, st.f[:]...), nil)
	e.addr, e.cls, e.w, e.run, e.key, e.made = P, f.cls, 1, f, p.key, []int{a, q}
	p.ver[trRA]++
	st.r[trRA] = a
	p.ver[f.r]++
	st.r[f.r] = q
	if f.inc.o == "inc" {
		r := g.lo(q)
		z := g.z(r)
		n := g.kb(false)
		st.f = [4]int{z, n, g.ltn(r, g.k8(1)), st.f[3]}
	}
	e.after = st.all()
	for _, x := range st.f {
		if g.op(x) != trKB {
			e.own = append(e.own, x)
		}
	}
	p.cells = nil
	clear(p.smooth)
	if f.short {
		st.r[f.r] = g.addk(q, -1)
	}
}

// count: hl+, hl- behind an access.
func (p *trPath) count(r string) {
	switch r {
	case "hl+":
		p.st.r[trRHL] = p.g.addk(p.st.r[trRHL], 1)
	case "hl-":
		p.st.r[trRHL] = p.g.addk(p.st.r[trRHL], -1)
	}
}

// step: one instruction.
func (p *trPath) step(i *trInst, next trKey, last bool) {
	g, st := p.g, p.st
	op := &i.op
	o := op.o
	hl := st.r[trRHL]
	store := i.isStore()
	put := func() int { // what a store writes
		switch o {
		case "ldi":
			return g.k8(op.n)
		case "ld":
			return st.get(g, op.r2)
		}
		return st.r[trRA]
	}
	ptr := func() int { // the pointer of an access that is not told by a number
		if i.byPtr() {
			r, _ := trPairOf(op.r)
			return st.r[r]
		}
		return hl
	}
	to := "a" // where a load puts it
	if o == "ld" {
		to = op.r
	}
	if i.setsRAMBank() { // the RAM at $D000: done here
		p.forget(func(c trCell) bool { return c.cls == trCWramX || c.cls == trCWram })
		v := st.r[trRA]
		if g.k(v) != trNone && i.sc.ramBankHere {
			e := p.add(trEvRAMBank, p.with(v), nil)
			e.v, e.table = v, true
			return
		}
		v = p.settle(false, false).of(v)
		e := p.add(trEvReg, p.with(v), nil)
		e.v, e.reg, e.table, e.banks = v, 0x70, true, true
		if !i.sc.ramBankHere {
			e.back = p.rest[p.n] // (it asks what time it is)
		}
		return
	}
	if i.setsMapper() { // the cartridge's banks
		var a int
		if o == "stnn" {
			a = g.k16(op.n)
		} else {
			a = ptr()
		}
		v := put()
		if g.k(a) == trNone {
			p.guard(a, trCRom, i.rng)
		}
		u := p.settle(false, false)
		a = u.of(a)
		v = u.of(v)
		e := p.add(trEvMapper, p.with(a, v), nil)
		e.addr, e.v, e.table = a, v, true
		p.bank = 0
		p.count(op.r)
		return
	}
	if i.setsBCPS() {
		v := st.r[trRA]
		p.add(trEvBCPS, []int{v}, nil).v = v
		return
	}
	if need := i.needs(); need != trNoRoutine && need != trFull { // a register whose routine needs little
		p.register(i, need, put, ptr, to)
		return
	}
	hand := p.hand[p.n]
	batt := false
	if i.sc.battery && !hand {
		if o == "ldnn" || o == "stnn" {
			batt = 0xA000 <= op.n && op.n < 0xC000
		} else {
			batt = (i.byPtr() || (o == "ld" || o == "ldi") && op.hasHL()) && trWithin(i.pages, trPgSram)
		}
	}
	routine := false
	if store && (i.byPtr() || o == "ld" || o == "ldi") {
		switch trClassOf(i.pages, true) {
		case trCVram, trCVramLo, trCVramHi, trCNone:
			routine = true
		}
	}
	if hand || batt || routine {
		if last && !store && hand {
			trPanic("the recipe has a path that ends with an access to the hardware: %04X %v", i.a, op)
		}
		p.byRoutine(i, next, hand, batt, put, ptr, to)
		return
	}
	if trIsFlow(o) {
		p.flow(i, next, last)
		return
	}
	switch o {
	case "push":
		a := g.addk(st.r[trRSP], -2)
		var v int
		if op.r == "af" {
			f := g.fb(st.f)
			v = g.pair(st.r[trRA], f)
		} else {
			r, _ := trPairOf(op.r)
			v = st.r[r]
		}
		p.store(a, v, trClassOf(i.pages, true), i, 2, i.rng)
		st.r[trRSP] = a
	case "pop":
		v := p.load(st.r[trRSP], trClassOf(i.pages, false), i, 2)
		st.r[trRSP] = g.addk(st.r[trRSP], 2)
		if op.r == "af" {
			st.r[trRA] = g.hi(v)
			l := g.lo(v)
			for j := range st.f {
				st.f[j] = g.bit(l, 7-j)
			}
		} else {
			r, _ := trPairOf(op.r)
			st.r[r] = v
		}
	case "jphl":
		if last {
			p.goal = hl
			return
		}
		p.inBank(next)
		p.same(hl, next.a)
	case "daa":
		p.settle(false, true, trRA)
		n := g.mk(trIn, trRA, p.ver[trRA]+1)
		p.fv++
		e := p.add(trEvDAA, st.r[:], nil)
		e.made = []int{n, g.mk(trF3, p.fv)}
		p.ver[trRA]++
		st.r[trRA] = n
		for j := range st.f {
			st.f[j] = g.mk(trFin, j, p.fv)
		}
	case "ldsp":
		p.store(g.k16(op.n), st.r[trRSP], trClassAt(op.n), i, 2, &[2]int{op.n, op.n})
	case "ldsphl":
		if k := g.k(hl); k == trNone || 0xFF00 <= k && k < 0xFF80 {
			p.leave(trEvSPFree, []int{hl}, p.snap0).v = hl
		}
		st.r[trRSP] = hl
	case "di":
		p.add(trEvDI, nil, nil)
	case "ei":
		p.leave(trEvEI, nil, p.snap0)
	case "ldh":
		st.r[trRA] = p.readAt(g.k16(0xFF00+op.n), i)
	case "ldnn":
		st.r[trRA] = p.readAt(g.k16(op.n), i)
	case "sth":
		p.writeAt(g.k16(0xFF00+op.n), i, st.r[trRA])
	case "stnn":
		p.writeAt(g.k16(op.n), i, st.r[trRA])
	case "lda":
		st.r[trRA] = p.readAt(ptr(), i)
		p.count(op.r)
	case "sta":
		p.writeAt(ptr(), i, st.r[trRA])
		p.count(op.r)
	default:
		switch {
		case o == "ld" && op.r == "(hl)":
			p.writeAt(hl, i, st.get(g, op.r2))
			return
		case o == "ld" && op.r2 == "(hl)":
			st.set(g, op.r, p.readAt(hl, i))
			return
		case o == "ldi" && op.r == "(hl)":
			p.writeAt(hl, i, g.k8(op.n))
			return
		case i.worksOnHL():
			v := p.readAt(hl, i)
			switch {
			case trIsALU(o):
				st.alu(g, o, v)
				return
			case o == "bit":
				p.testBit(v, op.n)
				return
			case o == "inc" || o == "dec":
				v = st.step(g, o, v)
			case o == "set":
				v = g.or(v, g.k8(1<<op.n))
			case o == "res":
				v = g.and(v, g.k8(255-1<<op.n))
			default:
				v = st.shift(g, o, v)
			}
			p.writeAt(hl, i, v)
			return
		case (o == "inc" || o == "dec") && i.eben && (op.r == "c" || op.r == "e" || op.r == "l"):
			r, _ := trPairOf(op.r)
			d := 1
			if o == "dec" {
				d = -1
			}
			if w := p.halfStep(st.r[r], d); w != trNone {
				st.r[r] = w
				l := g.lo(w)
				z := g.z(l)
				n := g.kb(d < 0)
				h := 0
				if d > 0 {
					h = g.ltn(l, g.k8(1))
				} else {
					h = g.n15(l)
				}
				st.f = [4]int{z, n, h, st.f[3]}
				return
			}
		}
		if !st.do(g, op) {
			trPanic("the recipe has an instruction that cannot be translated: %04X %v", i.a, op)
		}
	}
}

func (p *trPath) testBit(v, n int) {
	g := p.g
	b := g.not(g.bit(v, n))
	O := g.kb(false)
	p.st.f = [4]int{b, O, g.kb(true), p.st.f[3]}
}

// inBank: the bank at $4000 has to be the one the way goes on in.
func (p *trPath) inBank(next trKey) {
	if next.bank != 0 && next.bank != p.bank {
		p.leave(trEvBank, nil, p.snap0).bank = next.bank
		p.bank = next.bank
	}
}

// register: a register whose routine needs little.
func (p *trPath) register(i *trInst, need trNeeds, put, ptr func() int, to string) {
	g, st := p.g, p.st
	op := &i.op
	o := op.o
	store := i.isStore()
	reg, ask := i.ioReg()
	v := trNone
	if store {
		v = put()
	}
	if ask && (o == "stc" || o == "ldc") {
		p.isC(reg)
	} else if ask {
		p.same(ptr(), 0xFF00+reg)
	}
	take := func(l int) { // what the instruction does with the value
		switch {
		case o == "bit":
			p.testBit(l, op.n)
		case trIsALU(o):
			st.alu(g, o, l)
		default:
			st.set(g, to, l)
		}
	}
	if reg == 0x44 && !store {
		p.ids++
		l := g.mk(trLd, p.ids)
		e := p.add(trEvLine, nil, nil)
		e.leaf, e.made = l, []int{l}
		take(l)
		p.count(op.r)
		return
	}
	var u *trNames
	if need == trPoll && i.pollsReg() {
		u = p.settle(false, false, trRA, trRBC, trRDE, trRHL)
	} else {
		u = p.settle(false, false)
	}
	var e *trEvent
	if store {
		v = u.of(v)
		e = p.add(trEvReg, p.with(v), nil)
	} else {
		e = p.add(trEvReg, p.with(), nil)
	}
	e.v, e.reg, e.table = v, reg, store && reg == 0x4F
	if need != trFree {
		e.back = p.rest[p.n]
	}
	if need == trPoll {
		e.key, e.keyed = p.key, true
	}
	if !store {
		p.ids++
		l := g.mk(trIo, p.ids)
		e.leaf, e.made = l, []int{l}
		take(l)
	}
	p.count(op.r)
}

// byRoutine: accesses the emulator's own routines make. hand: about the time, too.
func (p *trPath) byRoutine(i *trInst, next trKey, hand, batt bool, put, ptr func() int, to string) {
	g, st := p.g, p.st
	op := &i.op
	o := op.o
	store := i.isStore()
	v := trNone
	if store {
		v = put()
	}
	reg := i.reg()
	if reg >= 0x80 {
		reg = trNone
	}
	a := trNone
	switch {
	case reg != trNone:
	case o == "stc" || o == "ldc":
		h := g.k8(255)
		a = g.pair(h, g.lo(st.r[trRBC]))
	case o == "ldnn" || o == "stnn":
		a = g.k16(op.n)
	case o == "ldh" || o == "sth":
		a = g.k16(0xFF00 + op.n)
	default:
		a = ptr()
	}
	if batt && !store {
		st.set(g, to, p.readRAM(a, i))
		p.count(op.r)
		return
	}
	if !hand { // VRAM, or now here, now there: the emulator's routine, but nothing about the time
		c := trClassOf(i.pages, true)
		if c == trCNone {
			c = trCMixed
		}
		if g.k(a) == trNone {
			p.guard(a, c, i.rng)
		}
		u := p.settle(false, false)
		a = u.of(a)
		v = u.of(v)
		e := p.add(trEvVRAM, p.with(a, v), nil)
		e.addr, e.v, e.cls = a, v, c
		p.count(op.r)
		if c == trCMixed {
			p.forget(func(c trCell) bool { return c.cls != trCHram })
		}
		return
	}
	if store && p.key.bank != 0 && a != trNone && g.k(a) == trNone { // (a store into the ROM would switch the bank we are in)
		p.leave(trEvKeepBank, []int{a}, p.snap0).addr = a
	}
	u := p.settle(true, true)
	if a != trNone {
		a = u.of(a)
	}
	if v != trNone {
		v = u.of(v)
	}
	var e *trEvent
	if store {
		e = p.add(trEvHand, []int{a, v}, nil)
		p.count(op.r)
		if p.key.bank == 0 && a != trNone && g.k(a) < 0x8000 { // (trNone, too)
			p.bank = 0
		}
	} else {
		p.ids++
		l := g.mk(trIo, p.ids)
		st.set(g, to, l)
		p.count(op.r)
		e = p.add(trEvHand, []int{a}, st.all())
		e.leaf, e.made = l, []int{l}
	}
	e.addr, e.v, e.reg, e.key, e.next, e.back, e.table = a, v, reg, p.key, next, p.rest[p.n], true
	p.cells = nil
}

// flow: jumps.
func (p *trPath) flow(i *trInst, next trKey, last bool) {
	g, st := p.g, p.st
	o, cc := i.op.o, i.op.cc
	back := p.rest[p.n]
	c := st.f[3]
	if cc == "z" || cc == "nz" {
		c = st.f[0]
	}
	if cc != "z" && cc != "c" {
		c = g.not(c)
	}
	taken := last || cc == "" || next.a != i.next()
	if cc != "" {
		// (is it known where the other way goes? Not from the fixed bank into the switched one, and not into the RAM: there the interpreter does the jump)
		t, there := 0, false
		if o == "jr" || o == "jp" {
			t = i.target()
			there = t < 0x4000 || i.a >= 0x4000 && t < 0x8000
		}
		end := 0x8000
		if i.a < 0x4000 {
			end = 0x4000
		}
		on := i.a+i.n < end
		switch {
		case taken && (o == "jr" || o == "jp" || o == "ret") && on:
			p.side(g.not(c), trKey{p.key.bank, i.a + i.n}, back-i.cy)
		case !taken && there:
			k := trKey{0, t}
			if t >= 0x4000 {
				k.bank = p.key.bank
			}
			p.side(c, k, back-i.ct)
		case taken:
			p.side(g.not(c), p.key, back)
		default:
			p.side(c, p.key, back)
		}
	}
	if !taken {
		return
	}
	if !last {
		p.inBank(next)
	}
	switch o {
	case "call", "rst":
		a := g.addk(st.r[trRSP], -2)
		p.store(a, g.k16(i.a+i.n), trClassOf(i.pages, true), i, 2, i.rng)
		st.r[trRSP] = a
	case "ret", "reti":
		v := p.load(st.r[trRSP], trClassOf(i.pages, false), i, 2)
		if last {
			p.goal = v
		} else {
			p.same(v, next.a)
		}
		if o == "reti" { // (the last thing here that may leave: until then the interrupts are as they were)
			p.leave(trEvEI, nil, p.snap0)
		}
		st.r[trRSP] = g.addk(st.r[trRSP], 2)
	}
}
