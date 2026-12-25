package main

// The translator, part 8: events to ARM code (Python: bau.py). The way through is hot code; the ways out are cold: they
// make the Game Boy's state as the interpreter has it there, and go on in the interpreter or in another stretch.

import (
	"slices"
	"strings"
)

// trLink tells where another stretch lies: its label, and whether that one takes the flags as they are described
// (fl; nil: they are in the flags word). ok: there is one.
type trLink func(key trKey, fl *trFlags) (label string, takes, ok bool)

// trSpot is a pointer and what kind of memory it points at.
type trSpot struct {
	n   int
	cls trClass
}

// trAccess is an access by way of a pointer: how far from it, how many bytes, the addresses that were seen.
type trAccess struct {
	k, w int
	rng  *[2]int
	even bool
}

// trExit is a way out that is still to be made.
type trExit struct {
	label     string
	snap      []int
	key       trKey
	back, fv  int
	other     bool
	late, pcs bool // the line may be over; r9 has the program counter already
	regs      []trContent
	ver, lb   int
}

// trColourPlaces: where the emulator has what colour writes need; the first two from r10 (bau.farborte).
func (u *trEnv) colourPlaces() (bcps, oam, pal int) {
	return u.k.name("BCPS_index"), u.k.name("scanline_oam_position"), u.k.name("gbc_palette")
}

// writeEntry: where a register's write routine stands in the emulator's table: its distance from r10, and what to take off first (bau.tafelort).
func (u *trEnv) writeEntry(r int) (off int, less uint32) {
	return trOffset(u.ioW + 4*r - u.k.gptr)
}

// trOffset: an address below r10 is reached by taking a constant off first.
func trOffset(o int) (int, uint32) {
	if o >= 0 {
		return o, 0
	}
	return o, slices.Max(trParts(uint32(-o)))
}

// constant to a register: in up to four instructions, or from memory (in the cartridge as fast as four, elsewhere as three; and shorter) (gross).
func (s *trGen) constant(r trReg, v int) []string {
	n := 3
	if s.me == trInCart {
		n = 4
	}
	if l := trMov(r.String(), uint32(v)); len(l) < n {
		return l
	}
	return []string{trF("ldr %s,=%#x", r, uint32(v))}
}

// place: an address of the emulator: from r10 if that is shorter (konst).
func (s *trGen) place(r trReg, v int) []string {
	p, q := trMov(r.String(), uint32(v)), trAddTo(r.String(), "r10", uint32(v-s.u.k.gptr))
	if len(q) < len(p) {
		return q
	}
	return p
}

// jumpTo: a jump to a label, which may lie in another memory (hin).
func (s *trGen) jumpTo(cc, label string) string {
	if s.u.memory(label) == s.me {
		return "b" + cc + " " + label
	}
	return "ldr" + cc + " pc,=" + label
}

// giveBack: cycles to the line, or from it.
func (s *trGen) giveBack(op string, n int) {
	if n != 0 {
		s.ef("%s r8,r8,#%#x", op, n<<4)
	}
}

// build makes the code of a path (Bau.mache).
func (s *trGen) build(ev []*trEvent, head trKey, link trLink) {
	g := s.g
	s.start()
	s.lb, s.link = s.u.base(head), link
	s.coming = make(trBits, (len(g.n)+63)/64)
	own, hot := make([][]int, len(ev)), make([][]int, len(ev))
	for j, e := range ev {
		for _, n := range e.made {
			s.coming.add(n)
		}
		own[j], hot[j] = e.own, e.hot
	}
	s.plan(own, hot)
	s.stem, s.seen, s.all = map[int]trRoot{}, map[trSpot][]trAccess{}, map[trSpot][]trAccess{}
	s.single, s.okay, s.okayHi, s.pages = map[trSpot]bool{}, map[trSpot][2]int{}, map[trSpot]bool{}, map[int]trSmoothed{}
	for j, e := range ev {
		switch e.kind {
		case trEvHome: // a pointer that was brought home has a new name. What was asked of one holds for all
			for i, t := range e.todo {
				if b, k := g.split(t.n); t.r != trRA && g.k(b) == trNone {
					c := s.stemOf(b)
					s.stem[e.names[i].n] = trRoot{c.n, c.k + k}
				}
			}
		case trEvSmooth:
			for _, r := range e.roots {
				s.pages[r.n] = trSmoothed{e, r.k}
			}
		case trEvReg, trEvVRAM, trEvMapper, trEvHand, trEvRead, trEvColours:
			s.barriers = append(s.barriers, j)
		}
	}
	for _, e := range ev {
		if e.cls != trCNone && (e.kind == trEvLoad || e.kind == trEvStore || e.kind == trEvGuard) && g.k(e.addr) == trNone {
			b, k := g.split(e.addr)
			at := trSpot{b, e.cls}
			s.seen[at] = append(s.seen[at], trAccess{k, e.w, e.rng, e.even})
			c := s.stemOf(b)
			at.n = c.n
			s.all[at] = append(s.all[at], trAccess{k + c.k, e.w, e.rng, e.even})
		}
	}
	s.likes = map[int][]int{}
	ver := 0
	for j, e := range ev { // the pointers the accesses to come will use
		if e.cls != trCNone && (e.kind == trEvLoad || e.kind == trEvStore) {
			if n := s.pointer(e, ver); n != trNone {
				s.likes[n] = append(s.likes[n], j)
			}
		}
		if e.table {
			ver++
		}
	}
	ahead := make([][]int, len(ev)+1) // the state at the next event that has one
	for j := len(ev) - 1; j >= 0; j-- {
		if ahead[j] = ev[j].snap; ahead[j] == nil {
			ahead[j] = ahead[j+1]
		}
	}
	for j, e := range ev {
		s.j, s.hold, s.dest = j, s.hold[:0], ahead[j+1]
		s.setLocal(nil)
		if e.kind == trEvSide || e.kind == trEvTime {
			s.dest = ahead[j]
		}
		if s.event(e) {
			break
		}
		if e.table {
			s.ver++
		}
	}
	for i := range s.exits {
		s.wayOut(&s.exits[i])
	}
}

// stemOf: a pointer's first name, and how far from it this one is.
func (s *trGen) stemOf(b int) trRoot {
	if c, ok := s.stem[b]; ok {
		return c
	}
	return trRoot{b, 0}
}

// ---- ways out

// leave: under this condition the way goes on elsewhere (raus).
func (s *trGen) leave(cc string, e *trEvent, late bool) {
	s.leaveTo(cc, trExit{snap: e.snap, key: e.key, back: e.back, fv: e.fv, other: e.other, late: late || e.back < 0})
}

func (s *trGen) leaveTo(cc string, x trExit) {
	x.label = trF("%s_x%d", s.nm, len(s.exits))
	x.regs, x.ver, x.lb = slices.Clone(s.regs), s.ver, s.lb
	s.exits = append(s.exits, x)
	s.e(s.jumpTo(cc, x.label))
}

// wayOut makes one (kalt).
func (s *trGen) wayOut(x *trExit) {
	c := trNewGen(s.g, s.u, s.nm, x.regs)
	c.me, c.ver, c.lb, c.link = trInCart, x.ver, x.lb, s.link
	c.planOut(x.snap)
	c.finish(x)
	s.cold = append(append(s.cold, x.label+":"), c.out...)
}

// planOut: first the flags, then the registers.
func (s *trGen) planOut(snap []int) {
	own := [][]int{snap, snap[:trRegs], nil}
	s.plan(own, own)
}

// state: registers and flags as the interpreter has them (zustand).
func (s *trGen) state(snap []int, fv int) {
	s.setLocal(snap[:trRegs])
	s.flagWord([4]int(snap[trRegs:]), fv)
	s.j++
	s.hold = s.hold[:0]
	s.homeAll(snap)
}

func (s *trGen) homeAll(snap []int) {
	l := make([]trHome, trRegs)
	for r := range l {
		l[r] = trHome{r, snap[r]}
	}
	s.home(l)
}

// finish: the state at home, and on: to a translation that takes the flags as they are described, if there is one (fertig).
func (s *trGen) finish(x *trExit) {
	g := s.g
	t, takes, ok := "", false, false
	var d *trFlags
	if x.other && !x.pcs {
		if _, _, ok = s.link(x.key, nil); ok {
			d = s.describeFlags(x)
			t, takes, ok = s.link(x.key, d)
		}
	}
	if d != nil && takes {
		need := slices.Clone(x.snap[:trRegs])
		for _, n := range x.snap[trRegs:] {
			if g.op(n) == trFin {
				need = append(need, n)
			}
		}
		s.needNow(x.snap[:trRegs], need[trRegs:])
		s.homeAll(x.snap)
		s.jump(x.key, x.back, x.late, false, t, d)
		return
	}
	s.state(x.snap, x.fv)
	s.jump(x.key, x.back, x.late, x.pcs, t, nil)
}

// describeFlags: the flags at a way out, told by the registers there; nil: they cannot be, or they are in the flags word.
func (s *trGen) describeFlags(x *trExit) *trFlags {
	const there = trNone // (as the number of a name: whatever it is called there)
	g := s.g
	u := &trNames{g: g, m: map[int]int{}}
	set := func(n, name int) {
		if _, ok := u.m[n]; !ok {
			u.m[n] = name
		}
	}
	for r, w := range x.snap[:trRegs] {
		n := g.mk(trIn, r, there)
		u.m[w] = n
		if r != trRA && r != trRSP {
			q := g.hi(w)
			set(q, g.hi(n))
			q = g.lo(w)
			set(q, g.lo(n))
		}
	}
	for n := range u.m { // (their order does not matter)
		if g.op(n).constant() {
			delete(u.m, n)
		}
	}
	for i := 0; i < 4; i++ {
		n := g.mk(trFin, i, x.fv)
		u.m[n] = g.mk(trFin, i, there)
	}
	for r := 0; r < trRegs; r++ {
		for v := 0; v < 40; v++ {
			if g.has(trIn, r, v) {
				u.gone = append(u.gone, g.mk(trIn, r, v))
			}
		}
	}
	var F [4]int
	whole, plain := true, true
	for i, n := range x.snap[trRegs:] {
		F[i] = u.of(n)
		whole = whole && F[i] != trNone
	}
	if !whole {
		return nil
	}
	for _, n := range F {
		plain = plain && g.op(n) == trFin
	}
	if plain {
		return nil
	}
	var d [4]*trDesc
	for i, n := range F {
		if d[i] = g.describe(n); d[i] == nil {
			return nil
		}
	}
	return trNewFlags(d)
}

// needNow: at the event we are at, only these are needed.
func (s *trGen) needNow(a, b []int) {
	h := &s.g.sets
	for i, l := range [][]int{a, b} {
		h[i].clear()
		for _, x := range l {
			h[i].add(int32(x))
		}
	}
	h[2].clear()
	h[2].merge(&h[0])
	h[2].merge(&h[1])
	s.need[0] = h[2].appendTo(nil)
	c := make(trBits, (len(s.g.n)+63)/64)
	for _, l := range [][]int{a, b} {
		s.g.walk(l, func(n int) bool { c.add(n); return false })
	}
	s.clo[0] = c
}

// jump: on to the Game Boy instruction key: another stretch, or the interpreter (sprung). back: cycles that were taken
// in advance. late: the line may be over already. pcs: r9 has the program counter already.
// t: the translation to go on in, or "" (only for one who has done an instruction: it could be this one, and the reason
// to leave still there). d: the flags are not in r3 but described so (t knows; who is told that the line is over does
// not: they are made before).
func (s *trGen) jump(key trKey, back int, late, pcs bool, t string, d *trFlags) {
	if back != 0 {
		op := "add"
		if late {
			op = "adds"
		}
		s.giveBack(op, back)
	} else if late {
		s.e("cmp r8,#0")
	}
	u := s.u
	b := u.base(key)
	if b != s.lb && !pcs {
		s.e(s.constant(trR1, b)...)
		s.ef("str r1,[r10,#%d]", trLastBank)
	}
	timeout := trF("ldr pc,[r10,#%d]", trTimeout)
	timeoutIf := trF("ldrmi pc,[r10,#%d]", trTimeout)
	switch {
	case t != "" && !late:
		s.e(s.jumpTo("", t))
	case t != "":
		s.e(s.jumpTo("pl", t))
		if d != nil {
			s.e(trMakeFlags(u, s.nm, d)...)
		}
		s.e(s.constant(trR9, u.host(key))...)
		s.e(timeout)
	case pcs:
		s.e(timeoutIf, "ldrb r0,[r9],#1", "ldr pc,[r10,r0,lsl #2]")
	default:
		o := u.opcode(key)
		if late {
			s.e(s.constant(trR9, u.host(key))...)
			s.e(timeoutIf, "add r9,r9,#1")
		} else {
			s.e(s.constant(trR9, u.host(key)+1)...)
		}
		if u.wantsOpcode(o) { // the interpreter's routine, called with the opcode in r0 if it looks at it (rst)
			s.ef("mov r0,#%#x", o)
		}
		s.ef("ldr pc,[r10,#%d]", 4*o)
	}
}

// ---- memory

// guard: the address lies where it did when the scene was watched, or we leave (wache).
func (s *trGen) guard(e *trEvent) {
	g := s.g
	A, cls := e.addr, e.cls
	if g.k(A) != trNone {
		return
	}
	b0, k := g.split(A)
	st := s.stemOf(b0)
	b, o := st.n, st.k // (all offsets are told from the pointer's first name b)
	k += o
	L := s.all[trSpot{b, cls}]
	from := func(x int) int { return g.addk(b0, x-o) } // the value there
	wide := cls.spread()                               // (there the pointer itself has to lie in the same page of 4 KB, for it is what the address is reckoned from)
	even, words := true, false
	low, high, last := 1<<30, -1<<30, -1<<30
	for _, x := range L {
		even = even && x.even && x.k&1 == 0
		words = words || x.w == 2
		low, high, last = min(low, x.k), max(high, x.k), max(last, x.k+x.w-1)
	}
	k1 := k + e.w - 1
	if r, ok := s.okay[trSpot{b, cls}]; ok {
		if wide && r[0] <= min(k, o) && max(k1, o) <= r[1] || !wide && r[0] <= k && k1 <= r[1] {
			return
		}
	}
	if t, ok := s.pages[b0]; ok && cls != trCHram && !words {
		u0, u1 := o+t.k+t.e.k0, o+t.k+t.e.k1 // from here to there it is one page: one address stands for all
		if len(L) == 0 {
			trPanic("the recipe lacks the pages of an access")
		}
		if u0 <= low && high <= u1 && (!wide || u0 <= o && o <= u1) {
			q0 := k
			if u0 <= o && o <= u1 {
				q0 = o
			}
			v := from(q0)
			a0, n := 0, 0
			if !wide {
				p := s.bounds(cls)
				var ok bool
				if a0, n, ok = trLimits(p, 0, 0, e.rng[0]-k+q0, e.rng[1]-k+q0); !ok {
					if a0, n, ok = trLimits(p, 0, 0, p[0]+256, p[0]+256); !ok {
						trPanic("no check for %v", p)
					}
				}
			}
			if !t.e.done {
				t.e.done = true
				s.smooth(t.e, e)
			}
			if wide {
				s.inClass(cls, v, e)
				s.hold = s.hold[:0]
			} else {
				m := len(s.hold)
				s.below(v, a0, n)
				s.release(m)
				s.leave("hs", e, false)
			}
			s.okay[trSpot{b, cls}] = [2]int{u0, u1}
			return
		}
	}
	if wide {
		k0, k9 := min(o, low), max(o, last)
		pair := even && words
		if k9-k0 >= 512 { // (too far apart: each by itself)
			s.single[trSpot{b0, cls}] = true
			k0, k9 = k, k1
			pair = even && e.w == 2
		}
		x := s.inClass(cls, from(k0), e)
		if k9 > k0 {
			n := 0
			for z := 0; z < 12; z++ {
				if n = (0x1000 - (k9 - k0)) & -(1 << z); trFits(uint32(n) << 20) {
					break
				}
			}
			q := s.anyRoom()
			s.ef("mov %s,%s,lsl #4", q, x)
			s.ef("cmp %s,#%#x", q, uint32(n)<<20)
			s.leave("hs", e, false)
		}
		s.hold = s.hold[:0]
		if pair {
			x := s.asW(A)
			s.ef("movs %s,%s,lsr #17", s.anyRoom(), x)
			s.leave("hs", e, false)
		}
		s.okay[trSpot{b, cls}] = [2]int{k0, k9}
		return
	}
	if e.w == 1 && s.okayHi[trSpot{g.hi(A), cls}] {
		return
	}
	pair := even && words // two bytes at once somewhere on the way: only from an even address, and the first check asks for it
	p := s.bounds(cls)
	if len(L) == 0 {
		trPanic("the recipe lacks the pages of an access")
	}
	k0, k9 := low, last
	lo, hi := 1<<30, -1<<30
	for _, x := range L {
		lo, hi = min(lo, x.rng[0]-x.k), max(hi, x.rng[1]-x.k)
	}
	a0, n, ok := trLimits(p, k0, k9, lo, hi)
	if !ok {
		k0, k9 = k, k1
		a0, n, ok = trLimits(p, k0, k9, e.rng[0]-k, e.rng[1]-k)
	}
	v := A
	if ok {
		v = from(0)
	} else { // on the address itself
		pair = even && e.w == 2
		if a0, n, ok = trLimits(p, 0, e.w-1, e.rng[0], e.rng[1]); !ok {
			if a0, n, ok = trLimits(p, 0, e.w-1, p[0]+256, p[0]+256); !ok {
				trPanic("no check for %v", p)
			}
		}
		k0, k9 = k, k1
	}
	m := len(s.hold)
	s.below(v, a0, n)
	if pair {
		x := s.asW(A)
		s.ef("movslo %s,%s,lsr #17", s.anyRoom(), x)
	}
	s.release(m)
	s.leave("hs", e, false)
	s.okay[trSpot{b, cls}] = [2]int{k0, k9}
	if (a0|n)&255 == 0 && k0 == k9 && k9 == k && v == A {
		s.okayHi[trSpot{g.hi(A), cls}] = true
	}
}

// below compares: is v - a0 less than n?
func (s *trGen) below(v, a0, n int) {
	if a0 != 0 {
		v = s.g.addk(v, -a0)
	}
	s.ef("cmp %s,#%#x", s.asW(v), uint64(n)<<16)
}

func (s *trGen) bounds(cls trClass) [2]int {
	p, ok := trBounds[cls]
	if !ok {
		panic(trLost{"pages"})
	}
	return p
}

// inClass: value v lies in one of the places of these classes -> its register, held (bereich).
func (s *trGen) inClass(cls trClass, v int, e *trEvent) trReg {
	x := s.asW(v)
	switch cls {
	case trCMany:
		s.ef("cmp %s,#0xE0000000", x)
		s.leave("hs", e, false)
		q := s.anyRoom()
		s.ef("and %s,%s,#0xE0000000", q, x)
		s.ef("cmp %s,#0xA0000000", q)
		s.leave("eq", e, false)
	case trCRom:
		s.ef("cmp %s,#0x80000000", x)
		s.leave("hs", e, false)
	default:
		q := s.anyRoom()
		s.ef("sub %s,%s,#0xC0000000", q, x)
		s.ef("cmp %s,#0x20000000", q)
		s.leave("hs", e, false)
	}
	return x
}

// smooth: the low half of a pointer is going to be counted, k0..k1 from where it is asked: does it stay within its page?
// who: the event that leaves if not (seite_).
func (s *trGen) smooth(e, who *trEvent) {
	m := len(s.hold)
	r := s.asW(e.v)
	t := s.anyRoom()
	s.ef("mov %s,%s,lsl #8", t, r)
	if e.k0 != 0 {
		s.ef("add %s,%s,#%#x", t, t, uint32(e.k0&255)<<24)
	}
	s.ef("cmp %s,#%#x", t, uint32(256-e.k1+e.k0)<<24)
	s.release(m)
	s.leave("hs", who, false)
}

// trReach: how far a load or store reaches from a register.
func trReach(w int) int {
	if w == 1 {
		return 4096
	}
	return 256
}

// ramAt: a known address in the Game Boy's RAM, from r10.
func (s *trGen) ramAt(cls trClass, a int) (off int, ok bool) {
	switch cls {
	case trCWram0:
		return s.u.ram + a - 0xC000, true
	case trCHram:
		return s.u.hram + a - 0xFF80, true
	case trCNone:
		trPanic("the recipe has an access to %#x, where there is no memory", a)
	}
	return 0, false
}

func trPageOf(cls trClass) int {
	p := cls.page()
	if p == trNone {
		panic(trLost{"page"})
	}
	return p
}

// alone: is everything that is reached from this pointer a byte right there?
func (s *trGen) alone(at trSpot) bool {
	for _, x := range s.seen[at] {
		if x.k != 0 || x.w != 1 {
			return false
		}
	}
	return true
}

// pointer: the node operand will ask for (as far as it can be told before), or trNone (zeiger).
func (s *trGen) pointer(e *trEvent, ver int) int {
	g := s.g
	k, lim := g.k(e.addr), trReach(e.w)
	if k != trNone {
		if off, ok := s.ramAt(e.cls, k); ok {
			if off < lim {
				return trNone
			}
			return g.mk(trRk, off&-lim)
		}
		return g.mk(trMmk, trPageOf(e.cls), ver, k&-lim)
	}
	b, k := g.split(e.addr)
	if e.w == 1 && k == 0 && s.alone(trSpot{b, e.cls}) {
		switch p := e.cls.page(); {
		case e.cls == trCWram0:
			return g.mk(trRk, s.u.ram)
		case e.cls == trCHram:
			return g.mk(trRk, s.u.hram+0x80)
		case p != trNone:
			return g.mk(trMm, p, ver)
		}
		return g.mk(trMmx, b, ver)
	}
	return g.mk(trHp, b, int(e.cls), ver)
}

// operand of a load or store; its registers are held (wo). -> also: the register and the offset, if it is that kind.
func (s *trGen) operand(e *trEvent) (t string, r trReg, off int) {
	g := s.g
	A, cls, w := e.addr, e.cls, e.w
	k, lim := g.k(A), trReach(w)
	ptr := func(n int) trReg { return s.h(s.ev(n, trAsP, trNoR)) }
	at := func(r trReg, off int) (string, trReg, int) { return trF("[%s,#%d]", r, off), r, off }
	if k != trNone {
		if off, ok := s.ramAt(cls, k); ok {
			if 0 <= off && off < lim {
				return at(10, off)
			}
			return at(ptr(g.mk(trRk, off&-lim)), off&(lim-1))
		}
		return at(ptr(g.mk(trMmk, trPageOf(cls), s.ver, k&-lim)), k&(lim-1))
	}
	b, k := g.split(A)
	far := k >= lim || -k >= lim
	if s.single[trSpot{b, cls}] {
		if w == 1 {
			r := ptr(g.mk(trMmx, A, s.ver))
			return trF("[%s,%s,lsr #16]", r, s.asW(A)), trNoR, 0
		}
		return at(ptr(g.mk(trHp, A, int(cls), s.ver)), 0)
	}
	if w == 2 && far {
		return at(ptr(g.mk(trHp, A, int(cls), s.ver)), 0)
	}
	if w == 1 && k == 0 && s.alone(trSpot{b, cls}) || far {
		switch cls {
		case trCWram0:
			off := s.nearC000(A)
			i := s.asW(g.addk(A, -off))
			return trF("[%s,%s,asr #16]", ptr(g.mk(trRk, s.u.ram+off-0xC000)), i), trNoR, 0
		case trCHram:
			i := s.asW(A)
			return trF("[%s,%s,asr #16]", ptr(g.mk(trRk, s.u.hram+0x80)), i), trNoR, 0
		}
		i := s.asW(A)
		return trF("[%s,%s,lsr #16]", s.table(cls, A), i), trNoR, 0
	}
	return at(ptr(g.mk(trHp, b, int(cls), s.ver)), k)
}

// straight: two bytes can be read or written at once (gerade).
func (s *trGen) straight(e *trEvent) bool {
	if e.w == 1 {
		return true
	}
	if k := s.g.k(e.addr); k != trNone {
		return k&1 == 0
	}
	b, _ := s.g.split(e.addr)
	for _, x := range s.all[trSpot{s.stemOf(b).n, e.cls}] {
		if !x.even || x.k&1 != 0 {
			return false
		}
	}
	return true
}

// ---- events

// allGone: the scratch registers are gone, but for this one (ab, ab_ausser).
func (s *trGen) allGone(but trReg) {
	for _, r := range trScratch {
		if r != but {
			s.free(r)
		}
	}
}

// into: value n in this very register (nach).
func (s *trGen) into(r trReg, n int, f trForm) {
	if k := s.g.k(n); k != trNone {
		s.free(r)
		s.e(trMov(r.String(), uint32(k))...)
		s.h(r)
		return
	}
	if s.holds(r, n, f) {
		s.h(r)
		return
	}
	before := len(s.out)
	if q := s.ev(n, f, r); q != r {
		moved := false
		if len(s.out) > before && q.temp() && s.holds(q, n, f) { // (made there right away)
			if t, ok := trRetarget(s.out[len(s.out)-1], q, r); ok {
				s.out[len(s.out)-1] = t
				moved = true
			}
		}
		if moved {
			s.free(q)
		} else {
			s.free(r)
			s.ef("mov %s,%s", r, q)
		}
		s.put(r, n, f)
	}
	s.h(r)
}

// trRetarget: the same instruction with its result in r instead of q.
func trRetarget(line string, q, r trReg) (string, bool) {
	op, rest, _ := strings.Cut(line, " ")
	switch op {
	case "mov", "mvn", "add", "sub", "rsb", "and", "orr", "eor", "bic", "ldr", "ldrb":
		if d, src, ok := strings.Cut(rest, ","); ok && d == q.String() && src != "" {
			return op + " " + r.String() + "," + src, true
		}
	}
	return "", false
}

// equal compares register r with a constant; t: a register to work in (gleich).
func (s *trGen) equal(r trReg, v uint32, t trReg) {
	p := trParts(v)
	for _, x := range p[:len(p)-1] {
		s.ef("sub %s,%s,#%#x", t, r, x)
		r = t
	}
	s.ef("cmp %s,#%#x", r, p[len(p)-1])
}

func (s *trGen) label() string { s.labels++; return trF("%s_y%d", s.nm, s.labels) }

// call: the emulator's routine, which wants the time as it is at this instruction.
func (s *trGen) call(how string, back int) {
	s.giveBack("add", back)
	s.e("mov lr,pc", how)
	s.giveBack("sub", back)
}

// pageRoutine: a store by the routine for its page: value in r0, address in r12; page: if it is known.
func (s *trGen) pageRoutine(e *trEvent, page int) {
	s.into(trR0, e.v, trAsB)
	s.into(trR12, e.addr, trAsU)
	if page == trNone {
		s.e("mov r1,r12,lsr #12", "add r2,r10,r1,lsl #2", "mov lr,pc", trF("ldr pc,[r2,#%d]", trPageW))
	} else {
		s.e("mov lr,pc", trF("ldr pc,[r10,#%d]", trPageW+4*page))
	}
	s.allGone(trNoR)
}

// event -> true: the path ends here (Bau.x_...).
func (s *trGen) event(e *trEvent) bool {
	g, u := s.g, s.u
	page := trNone // of a known address
	if e.addr != trNone && g.k(e.addr) != trNone {
		page = g.k(e.addr) >> 12
	}
	switch e.kind {
	case trEvTime:
		s.ef("subs r8,r8,#%#x", e.cost<<4)
		s.leave("mi", e, e.late)
	case trEvGuard:
		s.guard(e)
	case trEvSmooth:
		if !e.done {
			e.done = true
			s.smooth(e, e)
		}
	case trEvLoad:
		s.guard(e)
		m, r, off := s.operand(e)
		if s.straight(e) {
			s.hold = s.hold[:0]
			q := s.room(e.leaf, trNoR)
			if e.w == 1 {
				s.ef("ldrb %s,%s", q, m)
				s.put(q, e.leaf, trAsB)
			} else {
				s.ef("ldrh %s,%s", q, m)
				s.put(q, e.leaf, trAsU)
			}
			break
		}
		t := s.h(s.anyRoom())
		s.ef("ldrb %s,%s", t, m)
		q := s.h(s.anyRoom())
		s.ef("ldrb %s,[%s,#%d]", q, r, off+1)
		s.hold = s.hold[:0]
		s.ef("orr %s,%s,%s,lsl #8", t, t, q)
		s.put(t, e.leaf, trAsU)
	case trEvStore:
		s.guard(e)
		if e.w == 1 {
			v := s.h(s.ev(e.v, trAsG, trNoR))
			m, _, _ := s.operand(e)
			s.ef("strb %s,%s", v, m)
			break
		}
		v := s.h(s.ev(e.v, trAsU, trNoR))
		m, r, off := s.operand(e)
		if s.straight(e) {
			s.ef("strh %s,%s", v, m)
			break
		}
		t := s.anyRoom()
		s.ef("strb %s,%s", v, m)
		s.ef("mov %s,%s,lsr #8", t, v)
		s.ef("strb %s,[%s,#%d]", t, r, off+1)
	case trEvVRAM:
		if page == trNone {
			switch e.cls {
			case trCVramLo:
				page = 8
			case trCVramHi:
				page = 9
			case trCSramLo:
				page = 10
			case trCSramHi:
				page = 11
			}
		}
		s.pageRoutine(e, page)
	case trEvMapper:
		s.pageRoutine(e, page)
		s.lb = trNone // (it notes a bank that it works out from r9)
	case trEvRAMBank:
		s.ramBank(e)
	case trEvReg: // a register whose routine needs nothing but its number
		store := e.v != trNone
		table := u.ioR
		if store {
			s.into(trR0, e.v, trAsB)
			table = u.ioW
		}
		off, less := trOffset(table + 4*e.reg - u.k.gptr)
		s.allGone(trR0)
		if e.keyed {
			s.e(s.constant(trR9, u.host(e.key)+u.length(e.key))...)
		}
		s.registerCall(e.reg, store, off, less, e.back)
		s.allGone(trNoR)
		if e.banks {
			s.lb = trNone
		}
		if e.leaf != trNone {
			s.put(trR0, e.leaf, trAsB)
		}
	case trEvBCPS:
		v := s.h(s.ev(e.v, trAsG, trNoR))
		bcps, _, _ := u.colourPlaces()
		s.ef("strb %s,[r10,#%d]", v, bcps)
	case trEvTight:
		s.ef("cmp r8,#%#x", e.cost<<4)
		s.leave("lt", e, e.late)
	case trEvColours:
		if e.run.mixed {
			s.mixedColours(e)
		} else {
			s.sameColours(e)
		}
	case trEvLine: // nothing while the screen is off
		q := s.room(e.leaf, trNoR)
		s.ef("ands %s,r8,#2", q)
		s.ef("ldrbne %s,[r10,#%d]", q, trLine)
		s.put(q, e.leaf, trAsB)
	case trEvRead:
		s.into(trR12, e.addr, trAsU)
		if page == trNone {
			s.e("mvn r1,r12,lsr #12", "mov lr,pc", "ldr pc,[r10,r1,lsl #2]")
		} else {
			s.e("mov lr,pc", trF("ldr pc,[r10,#%d]", -4*(page+1)))
		}
		s.allGone(trNoR)
		s.put(trR0, e.leaf, trAsB)
	case trEvHand:
		s.byHand(e)
	case trEvFlags:
		s.setLocal(nil)
		s.flagWord(e.flags, e.fv)
		s.put(trR3, e.made[0], trAsF)
	case trEvHome:
		s.home(e.todo)
		for _, t := range e.names {
			s.put(trHomes[t.r], t.n, trHomeAs[t.r])
		}
	case trEvSide:
		c := s.cond(e.v)
		if c != trNever {
			s.leave(c.String(), e, false)
		}
		return c == trAlways
	case trEvSame:
		d := s.held(e.v)
		r, k := d.in(trAsW), uint32(e.k)<<16
		if d.has(trAsU) || r == trNoR {
			r, k = s.ev(e.v, trAsU, trNoR), uint32(e.k)
		}
		s.h(r)
		s.equal(r, k, s.anyRoom())
		s.leave("ne", e, false)
	case trEvBank: // (what the game reads there: the cartridge's own)
		t := s.anyRoom()
		s.ef("ldr %s,[r10,#%d]", t, trMemMap+16)
		s.equal(t, uint32(e.bank), t)
		s.leave("ne", e, false)
	case trEvKeepBank:
		s.ef("cmp %s,#0x80000000", s.asW(e.addr))
		s.leave("lo", e, false)
	case trEvDI:
		s.e("bic r8,r8,#1")
	case trEvEI:
		t := s.h(s.anyRoom())
		q := s.anyRoom()
		s.ef("ldrb %s,[r10,#%d]", t, u.ie)
		s.ef("ldrb %s,[r10,#%d]", q, u.irq)
		s.ef("tst %s,%s", t, q)
		s.leave("ne", e, false)
		s.e("orr r8,r8,#1")
	case trEvDAA: // the interpreter's own steps
		l := s.label()
		m := s.label()
		q := s.anyRoom()
		s.e("tst r3,#0x80000000", s.jumpTo("ne", l), trF("mov %s,r4,lsl #4", q), trF("adds %s,%s,#0x60000000", q, q), trF("movscc %s,r3,lsl #4", q), "addscs r4,r4,#0x06000000",
			"orrcs r3,r3,#0x20000000", trF("adds %s,r4,#0x60000000", q), trF("movscc %s,r3,lsl #3", q), "addscs r4,r4,#0x60000000", "orrcs r3,r3,#0x20000000", m+":",
			"bic r3,r3,#0x50000000", "tst r4,#0xff000000", "orreq r3,r3,#0x40000000")
		s.cold = append(s.cold, l+":", "tst r3,#0x10000000", "subne r4,r4,#0x06000000", "tst r3,#0x20000000", "subne r4,r4,#0x60000000", s.backTo(m))
		s.put(trR4, e.made[0], trAsT)
		s.put(trR3, e.made[1], trAsF)
	case trEvSPFree:
		r := s.asW(e.v)
		t := s.anyRoom()
		s.ef("mov %s,%s,asr #23", t, r)
		s.ef("cmn %s,#2", t)
		s.leave("eq", e, false)
	case trEvEnd:
		s.end(e)
	}
	return false
}

// backTo: from the cold code, which lies in the cartridge, back to a label of the way through.
func (s *trGen) backTo(label string) string {
	if s.me == trInCart {
		return "b " + label
	}
	return "ldr pc,=" + label
}

// registerCall: a register's routine, called with the value in r0, back cycles before (x_reg, farbe).
func (s *trGen) registerCall(reg int, store bool, off int, less uint32, back int) {
	if off += int(less); off <= -4096 || off >= 4096 {
		trPanic("a register's routine is out of reach")
	}
	s.ef("sub r1,r10,#%#x", less)
	if s.u.wantsNumber(reg, store) {
		s.ef("mov r2,#%d", reg)
	}
	s.call(trF("ldr pc,[r1,#%d]", off), back)
}

// ramBank: a constant to $FF70 (x_rambank).
func (s *trGen) ramBank(e *trEvent) {
	u := s.u
	k := s.g.k(e.v)
	b := k & 7
	t := s.h(s.anyRoom())
	s.ef("mov %s,#%#x", t, k)
	s.ef("strb %s,[r10,#%d]", t, u.wbank)
	usual := 1
	if b < 2 {
		s.ef("ldr %s,[r10,#%d]", t, trMemMap+48)
		usual = 0
	} else {
		s.e(trMov(t.String(), uint32(u.exram+b<<12))...)
	}
	s.ef("str %s,[r10,#%d]", t, trMemMap+52)
	if u.code != trMemMap {
		s.ef("str %s,[r10,#%d]", t, u.code+52)
	}
	q := s.anyRoom()
	s.e(s.place(q, u.wram[usual])...)
	s.ef("str %s,[r10,#%d]", q, trPageW+52)
	s.put(t, s.g.mk(trMm, 13, s.ver+1), trAsP)
}

// byHand: an access the emulator's own routine makes (x_hand).
func (s *trGen) byHand(e *trEvent) {
	u := s.u
	store := e.v != trNone
	s.allGone(trNoR)
	if store {
		s.into(trR0, e.v, trAsB)
	}
	how := "ldr pc,[r1,r2,lsl #2]"
	switch {
	case e.reg != trNone:
		s.ef("mov r2,#%d", e.reg)
		if store {
			s.e(s.place(trR1, u.ioW)...)
		} else {
			s.e(s.place(trR1, u.ioR)...)
		}
	case store:
		s.into(trR12, e.addr, trAsU)
		s.e("mov r1,r12,lsr #12", "add r2,r10,r1,lsl #2")
		how = trF("ldr pc,[r2,#%d]", trPageW)
	default:
		s.into(trR12, e.addr, trAsU)
		s.e("mvn r1,r12,lsr #12")
		how = "ldr pc,[r10,r1,lsl #2]"
	}
	if b := u.base(e.key); b != s.lb {
		s.e(s.constant(trR9, b)...)
		s.ef("str r9,[r10,#%d]", trLastBank)
		s.lb = b
	}
	h := u.host(e.key) + u.length(e.key)
	s.e(s.constant(trR9, h)...)
	s.ef("add r8,r8,#%#x", e.back<<4)
	s.e("mov lr,pc", how)
	s.ef("sub r8,r8,#%#x", e.back<<4)
	s.allGone(trNoR)
	if e.leaf != trNone {
		s.put(trR0, e.leaf, trAsB)
		s.equal(trR9, uint32(h), trR1)
		s.leaveTo("ne", trExit{snap: e.snap, key: e.next, fv: e.fv, late: true, pcs: true})
	}
}

// sameColours: a run of colour writes, the same unit again and again: trColourCode does as many as fit, with the bytes'
// address in r4 (A comes from there). The rest goes on at the unit it stands at (x_farben, art 1).
func (s *trGen) sameColours(e *trEvent) {
	g, u, f := s.g, s.u, e.run
	s.allGone(trNoR)
	rest := s.label()
	s.label()
	m, r, off := s.operand(e)
	s.hold = s.hold[:0]
	s.free(trR4)
	switch {
	case r == trNoR:
		a, k, _ := strings.Cut(m[1:len(m)-1], ",")
		s.ef("add r4,%s,%s", a, k)
	case off == 0:
		s.ef("mov r4,%s", r)
	default:
		s.e(trAddTo("r4", r.String(), uint32(off))...)
	}
	s.allGone(trNoR)
	hp := trHomes[f.r]
	s.ef("mov r12,#%#x", uint32(f.z-1)<<28)
	s.e("add lr,pc,#0", trF("ldr pc,=farben_%d_%d", f.u, f.w), trF("add %s,%s,r12,lsl #16", hp, hp), s.jumpTo("ne", rest))
	s.free(hp)
	s.put(trR4, e.made[0], trAsT)
	s.put(hp, e.made[1], trAsW)
	c := trNewGen(g, u, s.nm+"f", s.regs)
	c.me, c.ver, c.lb = trInCart, s.ver, s.lb
	c.planOut(e.after)
	c.h(trR9)
	c.setLocal(e.after[:trRegs])
	c.e(c.constant(trR9, u.host(e.key))...)
	if f.bytes == 2 || f.bytes == 4 {
		c.ef("add r9,r9,r12,lsl #%d", f.bytes/2)
	} else {
		c.e("add r9,r9,r12", "add r9,r9,r12,lsl #1")
	}
	if b := u.base(e.key); b != s.lb {
		c.e(c.constant(trR1, b)...)
		c.ef("str r1,[r10,#%d]", trLastBank)
	}
	c.flagWord([4]int(e.after[trRegs:]), e.fv)
	c.j++
	c.homeAll(e.after)
	c.e("ldrb r0,[r9],#1", "ldr pc,[r10,r0,lsl #2]")
	s.cold = append(append(s.cold, rest+":"), c.out...)
}

// mixedColours: a run of colour writes, constants and registers, all of them (x_farben, art 2).
func (s *trGen) mixedColours(e *trEvent) {
	u := s.u
	s.allGone(trNoR)
	bcps, _, _ := u.colourPlaces()
	slow, done := s.label(), s.label()
	value := func(r string, v trColour, clean bool) []string { // clean: nothing beside it, for it goes to a routine
		switch h := trHomes[v.r]; {
		case v.is == 'k':
			return trMov(r, uint32(v.k))
		case v.is == 'a' || !v.low:
			return []string{trF("mov %s,%s,lsr #24", r, h)}
		case clean:
			return []string{trF("mov %s,%s,lsl #8", r, h), trF("mov %s,%s,lsr #24", r, r)}
		default:
			return []string{trF("mov %s,%s,lsr #16", r, h)}
		}
	}
	routine := func(c *trGen, reg, back int) {
		off, less := u.writeEntry(reg)
		c.registerCall(reg, true, off, less, back)
	}
	n := 0
	for e.ops[n].reg != trBCPD {
		n++
	}
	rest := e.ops[n+1:]
	z := 0 // so many more come one after the other
	for z < len(rest) && rest[z].reg != trBCPS {
		z++
	}
	for _, x := range e.ops[:n] {
		s.e(value("r0", x.v, true)...)
		if u.sc.plainBCPS() {
			s.ef("strb r0,[r10,#%d]", bcps)
		} else {
			routine(s, x.reg, x.n)
		}
	}
	s.e(value("r0", e.ops[n].v, true)...)
	back := e.ops[n].n
	s.ef("mov r12,#%#x", uint32(z)<<28)
	s.giveBack("add", back)
	s.e("add lr,pc,#0", "ldr pc,=farbe1")
	s.giveBack("sub", back)
	s.e(s.jumpTo("ne", slow))
	j, at := 0, trNone
	regs := []string{"r0", "lr", "r9"}
	has := map[trColour]string{}
	for _, x := range rest {
		if x.reg == trBCPS {
			at = x.v.k & 0xBF
			continue
		}
		q, ok := has[x.v]
		if !ok {
			q = regs[0]
			regs = append(regs[1:], q)
			for v, r := range has { // (their order does not matter)
				if r == q {
					delete(has, v)
				}
			}
			has[x.v] = q
			s.e(value(q, x.v, false)...)
		}
		if at == trNone {
			s.ef("strb %s,[r2,#%d]", q, j)
			j++
		} else {
			s.ef("strb %s,[r12,#%d]", q, at&63)
			at = (at + 1) & 0xBF
		}
	}
	if at == trNone {
		s.ef("add r1,r1,#%d", j)
		s.e("bic r1,r1,#0x40")
	} else {
		s.ef("mov r1,#%d", at)
	}
	s.ef("strb r1,[r10,#%d]", bcps)
	s.e(done + ":")
	c := &trGen{g: s.g, u: u}
	for _, x := range rest {
		c.e(value("r0", x.v, true)...)
		routine(c, x.reg, x.n)
	}
	s.cold = append(append(append(s.cold, slow+":"), c.out...), s.backTo(done))
	s.allGone(trNoR)
}

// end of the path (x_ende).
func (s *trGen) end(e *trEvent) {
	u := s.u
	c := trNewGen(s.g, u, s.nm, s.regs)
	c.ver, c.lb, c.link = s.ver, s.lb, s.link
	if !e.open {
		c.planOut(e.snap)
		if e.idle != 0 { // nothing will change until the line ends: all the passes that still fit into it at once
			c.state(e.snap, e.fv)
			t, _, _ := s.link(e.key, nil)
			c.e("mov r0,r8,lsr #4")
			c.e(c.constant(trR1, 1<<20/e.idle+1)...)
			c.e("mul r2,r1,r0", "mov r2,r2,lsr #20")
			c.e(trMov("r0", uint32(e.idle)<<4)...)
			c.e("mul r1,r0,r2", "sub r8,r8,r1")
			c.jump(e.key, 0, false, false, t, nil)
		} else {
			c.finish(&trExit{snap: e.snap, key: e.key, back: e.back, fv: e.fv, other: true, late: e.late})
		}
		s.e(c.out...)
		return
	}
	// the place to go on is a value: the table is asked
	if e.goal == trNone {
		trPanic("the recipe has a path without an end")
	}
	regs := append(slices.Clone(e.snap[:trRegs]), e.goal)
	own := [][]int{append(slices.Clone(e.snap), e.goal), regs, regs, e.snap[:trRegs]}
	c.plan(own, own)
	c.state(e.snap, e.fv)
	c.j++
	p := c.h(c.ev(e.goal, trAsU, trNoR))
	t := c.anyRoom()
	for n, q := range e.rate { // first the places it mostly goes to
		l, _, ok := s.link(q, nil)
		if !ok {
			continue
		}
		next := trF("%s_r%d", s.nm, n)
		if trFits(uint32(q.a)) {
			c.ef("cmp %s,#%#x", p, q.a)
		} else {
			c.ef("sub %s,%s,#%#x", t, p, q.a&0xFF00)
			c.ef("cmp %s,#%#x", t, q.a&255)
		}
		known := q.bank == 0 || q.bank == e.bank
		if known && u.base(q) == s.lb {
			c.e(c.jumpTo("eq", l))
			continue
		}
		c.e("bne " + next)
		if !known {
			c.ef("ldr %s,[r10,#%d]", t, trMemMap+16)
			c.equal(t, uint32(q.bank), t)
			c.e("bne " + next)
		}
		c.jump(q, 0, false, false, l, nil)
		c.e(next + ":")
	}
	c.ef("mov %s,%s,lsr #12", t, p)
	c.ef("add %s,r10,%s,lsl #2", t, t)
	c.ef("ldr %s,[%s,#%d]", t, t, u.code)
	c.ef("str %s,[r10,#%d]", t, trLastBank)
	c.ef("add r9,%s,%s", t, p)
	c.e(trAsk)
	s.e(c.out...)
}

// trAsk stands for the fetch of the next opcode, which may be a mark (fertig.HOLEN).
const trAsk = "FRAGE"

func trIsCode(x string) bool { return x[len(x)-1] != ':' && x[0] != '.' }

// trColdPools: the ways out with their constants, close enough to be reached (muenzen).
func trColdPools(c []string) []string {
	var out []string
	n, open := 0, false
	for _, x := range c {
		if x[len(x)-1] == ':' && n > 500 && open && (strings.HasPrefix(out[len(out)-1], "b ") || strings.HasPrefix(out[len(out)-1], "ldr pc,")) {
			out = append(out, ".ltorg")
			n, open = 0, false
		}
		out = append(out, x)
		if trIsCode(x) {
			n++
		}
		open = open || strings.Contains(x, "=")
	}
	if open {
		out = append(out, ".ltorg")
	}
	return out
}

// trHotPools: a long way through: constants in between, where they can be reached (nahe).
func trHotPools(h []string, label string) []string {
	var out []string
	n, open := 0, 0
	for i, x := range h {
		out = append(out, x)
		if trIsCode(x) {
			n++
		}
		if open == 0 && strings.Contains(x, "=") {
			open = n
		}
		if open != 0 && n-open > 700 && x[len(x)-1] != ':' && x != "mov lr,pc" && !(i > 0 && out[len(out)-2] == "mov lr,pc") {
			open = 0
			z := trF("%s_z%d", label, n)
			out = append(out, "b "+z, ".ltorg", z+":")
		}
	}
	if open != 0 {
		out = append(out, ".ltorg")
	}
	return out
}

// trPathCode is a path that is to be translated: its steps, and the place behind it (open: not known).
type trPathCode struct {
	steps []trStep
	end   trKey
	open  bool
}

// trMakePath -> the way through, the ways out (bau.uebersetze).
func trMakePath(u *trEnv, p *trPathCode, name string, link trLink, fl *trFlags) (hot, cold []string) {
	safe := map[int]bool{}
	for try := 0; try <= len(p.steps); try++ {
		g := trNewGraph()
		ev := trEvents(g, p.steps, p.end, p.open, safe, fl)
		s := trNewGen(g, u, name, nil)
		if s.tryBuild(ev, p.steps[0].key, link) {
			return s.out, s.cold
		}
		// too many values at once: everything home before the instruction where it happened
		k := ev[min(s.j, len(ev)-1)].n
		for safe[k] {
			k--
		}
		if k < 0 {
			break
		}
		safe[k] = true
	}
	panic(trNoReg{})
}

// tryBuild -> false: there were not enough registers.
func (s *trGen) tryBuild(ev []*trEvent, head trKey, link trLink) (ok bool) {
	defer func() {
		if x := recover(); x != nil {
			if _, few := x.(trNoReg); !few {
				panic(x)
			}
			ok = false
		}
	}()
	s.build(ev, head, link)
	return true
}

// trMakeFlags: everything is at home but the flags, which are described (bau.flaggen).
func trMakeFlags(u *trEnv, name string, fl *trFlags) []string {
	g := trNewGraph()
	s := trNewGen(g, u, name, nil)
	s.start()
	snap := g.trBegin(fl).all()
	s.planOut(snap)
	s.state(snap, 0)
	return s.out
}

// trGiveUp: in place of a stretch that cannot be made: the interpreter (bau.notweg).
func trGiveUp(u *trEnv, key trKey, name string, fl *trFlags) []string {
	s := trNewGen(trNewGraph(), u, name, nil)
	s.lb = u.base(key)
	s.e(trMakeFlags(u, name, fl)...)
	s.jump(key, 0, false, false, "", nil)
	return s.out
}
