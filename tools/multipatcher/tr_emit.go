package main

// The translator, part 7: values and questions -> ARM code (Python: erz.py). Values stay where they are (expressions of
// the registers as the stretch began) until somebody needs them; what a way out needs is made there, in code that seldom
// runs. A register is only written over if every value that is still needed can be had without it.

import (
	"fmt"
	"strconv"
	"strings"
)

// trReg is an ARM register, by its number.
type trReg int8

const (
	trR0   trReg = 0
	trR1   trReg = 1
	trR3   trReg = 3 // the interpreter's flags
	trR4   trReg = 4 // A
	trR9   trReg = 9 // its program counter
	trR12  trReg = 12
	trLR   trReg = 14
	trNoR  trReg = -1
	trTemp       = 1<<0 | 1<<1 | 1<<2 | 1<<12 | 1<<14 | 1<<9 // the scratch registers, a bit for each
)

var (
	trRNames  = [16]string{"r0", "r1", "r2", "r3", "r4", "r5", "r6", "r7", "r8", "r9", "r10", "r11", "r12", "sp", "lr", "pc"}
	trScratch = [...]trReg{0, 1, 2, 12, 14, 9} // in the order they are taken (TEMPS)
	trPairs   = [...]trReg{4, 5, 6, 7}         // where values of the Game Boy's own can make room (HREGS)
	trHomes   = [trRegs]trReg{4, 5, 6, 7, 11}  // where the interpreter has A, BC, DE, HL, SP (HOME)
	trHomeAs  = [trRegs]trForm{trAsT, trAsW, trAsW, trAsW, trAsW}
	trFlagBit = [4]uint32{0x40000000, 0x80000000, 0x10000000, 0x20000000} // Z N H C in the flags word
)

func (r trReg) String() string { return trRNames[r] }
func (r trReg) temp() bool     { return trTemp>>r&1 != 0 }

// trForm is how a value lies in a register.
type trForm uint8

const (
	trAsT   trForm = iota // a byte in bits 31-24
	trAsB                 // a byte, nothing else
	trAsW                 // 16 bits in 31-16
	trAsU                 // 16 bits in 15-0
	trAsN                 // nine bits
	trAsP                 // a pointer
	trAsF                 // the flags word
	trAsG                 // a byte in bits 7-0 with rubbish above it
	trForms               //
	trAsAny trForm = 255  // (asked for: whatever is easiest)
)

// addresses in the emulator, from r10
const (
	trMemMap   = 1088  // where every page is read from
	trLastBank = 0x4C4 // the base of the program counter's bank
	trTimeout  = 1208  // the routine for the end of a line
	trPageW    = 1024  // the routines for writes to every page
)

type (
	trNoReg struct{}              // panic: too many values at once
	trLost  struct{ what string } // panic: a value that is not to be had (the original's KeyError)
)

// trFits: can an instruction hold this number: eight bits, turned by an even count? (erz.imm)
func trFits(v uint32) bool {
	for r := 0; r < 32; r += 2 {
		if v<<r|v>>(32-r) < 256 {
			return true
		}
	}
	return false
}

// trParts: v as few constants an instruction can hold: once around from every place (erz.parts).
func trParts(v uint32) []uint32 {
	var best []uint32
	for r := 0; r < 32; r += 2 {
		w := v>>r | v<<(32-r)
		var p []uint32
		for i := 0; i < 32; {
			if w>>i&3 == 0 {
				i += 2
				continue
			}
			c := w & (0xFF << i)
			p = append(p, c<<r|c>>(32-r))
			i += 8
		}
		if r == 0 || len(p) < len(best) {
			best = p
		}
	}
	return best
}

// trTop: a byte in bits 31-24.
func trTop(v int) uint32 { return uint32(v) << 24 }

func trF(format string, a ...any) string { return fmt.Sprintf(format, a...) }

// trMov: a constant to a register (erz.movi).
func trMov(d string, v uint32) []string {
	if trFits(v) {
		return []string{trF("mov %s,#%#x", d, v)}
	}
	if trFits(^v) {
		return []string{trF("mvn %s,#%#x", d, ^v)}
	}
	p, q, first, then := trParts(v), trParts(^v), "mov", "orr"
	if len(p) > len(q) {
		p, first, then = q, "mvn", "bic"
	}
	l := []string{trF("%s %s,#%#x", first, d, p[0])}
	for _, x := range p[1:] {
		l = append(l, trF("%s %s,%s,#%#x", then, d, d, x))
	}
	return l
}

// trAddTo: d = r + v (erz.addi).
func trAddTo(d, r string, v uint32) []string {
	if v == 0 {
		if d == r {
			return nil
		}
		return []string{trF("mov %s,%s", d, r)}
	}
	p, o := trParts(v), "add"
	if q := trParts(-v); len(p) > len(q) {
		p, o = q, "sub"
	}
	var l []string
	for _, x := range p {
		l = append(l, trF("%s %s,%s,#%#x", o, d, r, x))
		r = d
	}
	return l
}

// trEnc: can a Game Boy address be added to or taken from a pointer by one instruction? (erz.enc)
func trEnc(a int) bool { return trFits(uint32(a)<<16) || trFits(-(uint32(a) << 16)) }

// trLimits: a check that an instruction pair can make: start and length such that base + k0..k1 lies in p0..p1, and the
// bases seen (lo..hi) pass (erz.grenzen).
func trLimits(p [2]int, k0, k1, lo, hi int) (a, n int, ok bool) {
	a0, e1 := max(0, p[0]-k0), min(0x10000, p[1]-k1)
	if lo < a0 || hi >= e1 {
		return
	}
	try := func(a int) (int, bool) {
		if a > lo || a < a0 || a != 0 && !trEnc(a) {
			return 0, false
		}
		for z := 0; z < 17; z++ {
			n := (e1 - a) & -(1 << z)
			if n <= 0 || a+n <= hi {
				break
			}
			if trFits(uint32(n)<<16) || n == 0x10000 {
				return n, true
			}
		}
		return 0, false
	}
	for m := 0; m < 13; m++ {
		a = (a0 + 1<<m - 1) & -(1 << m)
		if n, ok = try(a); ok {
			return
		}
	}
	for m := 12; m >= 0; m-- {
		a = lo & -(1 << m)
		if n, ok = try(a); ok {
			return
		}
	}
	return 0, 0, false
}

// trCC is an ARM condition, or an answer that is known.
type trCC uint8

const (
	trNever trCC = iota
	trAlways
	trEQ
	trNE
	trCS
	trCCc // cc
	trHS
	trLO
	trHI
	trLS
)

var (
	trCCName = [...]string{"", "", "eq", "ne", "cs", "cc", "hs", "lo", "hi", "ls"}
	trCCNot  = [...]trCC{trAlways, trNever, trNE, trEQ, trCCc, trCS, trLO, trHS, trLS, trHI}
)

func (c trCC) known() bool    { return c <= trAlways }
func (c trCC) String() string { return trCCName[c] }

func trKnown(b bool) trCC {
	if b {
		return trAlways
	}
	return trNever
}

// trBits is a set of nodes.
type trBits []uint64

func (b trBits) has(n int) bool { return n>>6 < len(b) && b[n>>6]>>(n&63)&1 != 0 }
func (b trBits) add(n int)      { b[n>>6] |= 1 << (n & 63) }
func (b trBits) del(n int) {
	if n>>6 < len(b) {
		b[n>>6] &^= 1 << (n & 63)
	}
}

// trContent: what lies in a register.
type trContent struct {
	r trReg
	n int
	f trForm
}

// trHeld: where a value lies, in each form.
type trHeld struct {
	n    int
	reg  [trForms]trReg
	regs uint16 // all of them
}

// in: the register with the value in this form, or trNoR. (h may be nil: nowhere.)
func (h *trHeld) in(f trForm) trReg {
	if h == nil {
		return trNoR
	}
	return h.reg[f]
}

func (h *trHeld) has(f trForm) bool { return h.in(f) != trNoR }

// any: the register with the value in the form that is best to work with; not one with rubbish.
func (h *trHeld) any() trReg {
	if h != nil {
		for _, r := range h.reg[:trAsG] {
			if r != trNoR {
				return r
			}
		}
	}
	return trNoR
}

// onlyU: is it there with 16 bits in the low half, but not in the high one?
func (h *trHeld) onlyU() bool { return h.has(trAsU) && !h.has(trAsW) }

// trGen makes the code of a stretch, or of a way out of it (erz.Erz, bau.Bau).
type trGen struct {
	g  *trGraph
	u  *trEnv
	nm string // the stretch's label
	me trMemory
	out,
	cold []string

	regs  []trContent // in the order they were filled
	at    []trHeld    // in the order the values came
	hold  []trReg     // registers that are in use right now
	dest  []int       // registers and flags as they will have to be: where a value belongs (ziel)
	busy  []int       // values that are just being made (weg)
	local []int       // values that are needed besides those of the events to come (loc)
	lclo  trBits      // those and all they are made of, once it was asked for
	own3  bool        // the old flags word is about to go: (nach3)
	old3  int         //   its node
	aft3  []int       //   and what comes later and has to do without it

	j        int // the event we are at
	need     [][]int32
	clo      []trBits
	hot      [][]int
	likes    map[int][]int // values that events ask for by themselves: {value: events} (lieb)
	coming   trBits        // values that will be there (kommt)
	barriers []int         // the events that cost all the scratch registers (sperren)
	homeOnly bool

	// bau.Bau
	labels int
	ver    int // how often the table of pages may have changed
	lb     int // the bank the emulator thinks the program counter is in; trNone: not known
	link   trLink
	exits  []trExit
	stem   map[int]trRoot // {new name of a pointer: the first one, how far from it}
	seen   map[trSpot][]trAccess
	all    map[trSpot][]trAccess
	single map[trSpot]bool
	okay   map[trSpot][2]int
	okayHi map[trSpot]bool
	pages  map[int]trSmoothed
}

func trNewGen(g *trGraph, u *trEnv, name string, regs []trContent) *trGen {
	s := &trGen{g: g, u: u, nm: name, me: u.memory(name), lb: trNone}
	for _, c := range regs {
		s.put(c.r, c.n, c.f)
	}
	return s
}

// start: everything is where the interpreter has it.
func (s *trGen) start() {
	for p, r := range trHomes {
		s.put(r, s.g.mk(trIn, p, 0), trHomeAs[p])
	}
	s.put(trR3, s.g.mk(trF3, 0), trAsF)
}

func (s *trGen) e(l ...string)              { s.out = append(s.out, l...) }
func (s *trGen) ef(format string, a ...any) { s.out = append(s.out, fmt.Sprintf(format, a...)) }

// ---- what lies where

func (s *trGen) content(r trReg) *trContent {
	for i := range s.regs {
		if s.regs[i].r == r {
			return &s.regs[i]
		}
	}
	return nil
}

// full: what lies in a register that has to have something.
func (s *trGen) full(r trReg) trContent {
	c := s.content(r)
	if c == nil {
		panic(trLost{r.String()})
	}
	return *c
}

// holds: does the register have this value in this form?
func (s *trGen) holds(r trReg, n int, f trForm) bool {
	c := s.content(r)
	return c != nil && c.n == n && c.f == f
}

// held: where a value lies, or nil. Good until the next instruction is made.
func (s *trGen) held(n int) *trHeld {
	for i := range s.at {
		if s.at[i].n == n {
			return &s.at[i]
		}
	}
	return nil
}

func (s *trGen) put(r trReg, n int, f trForm) {
	s.coming.del(n)
	s.free(r)
	s.regs = append(s.regs, trContent{r, n, f})
	h := s.held(n)
	if h == nil {
		s.at = append(s.at, trHeld{n: n, reg: [trForms]trReg{trNoR, trNoR, trNoR, trNoR, trNoR, trNoR, trNoR, trNoR}})
		h = &s.at[len(s.at)-1]
	}
	h.set(f, r)
}

func (h *trHeld) set(f trForm, r trReg) {
	if q := h.reg[f]; q != trNoR {
		h.regs &^= 1 << q
	}
	h.reg[f] = r
	if r != trNoR {
		h.regs |= 1 << r
	}
}

func (s *trGen) free(r trReg) {
	c := s.content(r)
	if c == nil {
		return
	}
	x := *c
	i := 0
	for s.regs[i].r != r {
		i++
	}
	s.regs = append(s.regs[:i], s.regs[i+1:]...)
	for k := range s.at {
		h := &s.at[k]
		if h.n != x.n {
			continue
		}
		if h.reg[x.f] == r {
			h.set(x.f, trNoR)
			for _, y := range s.regs { // (two registers can hold the same)
				if y.n == x.n && y.f == x.f {
					h.set(x.f, y.r)
					break
				}
			}
		}
		if h.regs == 0 {
			s.at = append(s.at[:k], s.at[k+1:]...)
		}
		return
	}
}

// plan: for every event the values it needs -> all that is needed from event j on. hot: those that the way through
// needs; the rest only a way out.
func (s *trGen) plan(own, hot [][]int) {
	N := len(own)
	s.likes, s.hot = nil, hot
	s.need, s.clo = make([][]int32, N+1), make([]trBits, N+1)
	h := &s.g.sets
	h[0].clear()
	words := (len(s.g.n) + 63) / 64
	bits := make(trBits, words*(N+1))
	s.clo[N] = bits[words*N:]
	for j := N - 1; j >= 0; j-- { // need[j] = need[j + 1] | frozenset(own[j])
		h[2].clear()
		for _, x := range own[j] {
			h[2].add(int32(x))
		}
		h[1].clear()
		h[1].merge(&h[0])
		h[1].merge(&h[2])
		h[0], h[1] = h[1], h[0]
		s.need[j] = h[0].appendTo(make([]int32, 0, h[0].n))
		c := bits[words*j : words*(j+1) : words*(j+1)]
		copy(c, s.clo[j+1])
		s.g.walk(own[j], func(n int) bool { c.add(n); return false })
		s.clo[j] = c
	}
}

func (s *trGen) setLocal(l []int) { s.local, s.lclo = l, nil }

// isLocal: is it among the values that are needed besides, or part of one? (lokal)
func (s *trGen) isLocal(n int) bool {
	if len(s.local) == 0 {
		return false
	}
	if s.lclo == nil {
		s.lclo = make(trBits, (len(s.g.n)+63)/64)
		s.g.walk(s.local, func(n int) bool { s.lclo.add(n); return false })
	}
	return s.lclo.has(n)
}

// can: can this value be had without register without (neu: a value that will be there)? What was found out is noted
// until fresh is called; a value that is just being looked at counts as not to be had, so what is noted depends on
// where one began (kann).
func (s *trGen) can(n int, without uint16, neu int) bool {
	g := s.g
	if m := g.memo[n]; m>>1 == g.memoNo {
		return m&1 != 0
	}
	no := g.memoNo << 1
	x := &g.n[n]
	elsewhere := func(n int) bool {
		h := s.held(n)
		if h == nil {
			return false
		}
		q := h.regs &^ without
		if s.homeOnly {
			q &^= trTemp
		}
		return q != 0
	}
	if n == neu || x.op.constant() || x.op == trRk || x.op == trMm || x.op == trMmk || s.coming.has(n) || elsewhere(n) {
		g.memo[n] = no | 1
		return true
	}
	g.memo[n] = no
	r := !x.op.leaf() && x.op != trF3
	if x.op == trFin {
		r = s.can(g.mk(trF3, x.a[1]), without, neu)
	} else if r {
		for _, y := range x.a[:trNodeArgs[x.op]] {
			if !s.can(y, without, neu) {
				r = false
				break
			}
		}
	}
	if !r {
		for _, w := range x.alt {
			if (w.p == neu || elsewhere(w.p)) && s.can(w.y, without, neu) {
				r = true
				break
			}
		}
	}
	if r {
		g.memo[n] = no | 1
	}
	return r
}

// fresh: nothing is noted for can.
func (s *trGen) fresh() {
	g := s.g
	if len(g.memo) < len(g.n) {
		g.memo = append(g.memo, make([]uint32, len(g.n)+64-len(g.memo))...)
	}
	g.memoNo++
}

func (s *trGen) canAll(l []int32, without uint16, neu int) bool {
	for _, x := range l {
		if !s.can(int(x), without, neu) {
			return false
		}
	}
	return true
}

func (s *trGen) canAllOf(l []int, without uint16, neu int) bool {
	for _, x := range l {
		if !s.can(x, without, neu) {
			return false
		}
	}
	return true
}

// may: may this register be written over? (darf)
func (s *trGen) may(r trReg, neu int) bool {
	c := s.content(r)
	if c == nil || c.n == neu {
		return true
	}
	n := c.n
	h := s.held(n)
	if h == nil {
		panic(trLost{r.String()})
	}
	me := uint16(1) << r
	others := h.regs &^ me
	if !r.temp() && len(s.barriers) > 0 {
		others &^= trTemp
	}
	if others != 0 || s.dead(n) {
		return true
	}
	if !r.temp() { // behind the next call into the emulator only the GB's own registers are left
		for _, j := range s.barriers {
			if j >= s.j {
				s.homeOnly = true
				s.fresh()
				ok := s.canAll(s.need[j+1], me, neu)
				s.homeOnly = false
				if !ok {
					return false
				}
				break
			}
		}
	}
	if s.own3 { // the old flags word is about to go: what comes later has to do without it
		s.fresh()
		s.g.memo[s.old3] = s.g.memoNo << 1
		if !s.canAllOf(s.aft3, me, neu) {
			return false
		}
	}
	s.fresh()
	return s.canAll(s.need[s.j], me, neu) && s.canAllOf(s.local, me, neu)
}

// have: can it be had now (not from something that is just being made)? (da)
func (s *trGen) have(n int) bool {
	s.fresh()
	for _, x := range s.busy {
		s.g.memo[x] = s.g.memoNo << 1
	}
	return s.can(n, 0, trNone)
}

// dead: nobody needs it, not even to work out something else from it (tot).
func (s *trGen) dead(n int) bool {
	if l := s.likes[n]; len(l) > 0 && l[len(l)-1] >= s.j {
		return false
	}
	c, src := s.clo[s.j], s.g.n[n].src
	if c.has(n) || s.isLocal(n) {
		return false
	}
	for _, x := range src {
		if c.has(x) || s.isLocal(x) {
			return false
		}
	}
	return true
}

// nextUse: which event on the way through asks next for these values themselves (not for something that has been made
// from them already)? A big number: none (naechste).
func (s *trGen) nextUse(l []int) []int {
	out := make([]int, len(l))
	for i := range out {
		out[i] = 9999
	}
	g := s.g
	left := len(l) // (the same value twice: found twice)
	for j := s.j; j < len(s.hot) && left > 0; j++ {
		g.walkIf(s.hot[j], func(n int) bool {
			for i, x := range l {
				if x == n && out[i] == 9999 {
					out[i] = j
					left--
				}
			}
			return s.held(n) == nil
		})
		for i, x := range l {
			if out[i] == 9999 && trHasInt(s.likes[x], j) {
				out[i] = j
				left--
			}
		}
	}
	return out
}

func (s *trGen) isHeld(r trReg) bool {
	for _, x := range s.hold {
		if x == r {
			return true
		}
	}
	return false
}

func (s *trGen) h(r trReg) trReg {
	s.hold = append(s.hold, r)
	return r
}

// release: only the first m registers stay in use.
func (s *trGen) release(m int) {
	if len(s.hold) > m {
		s.hold = s.hold[:m]
	}
}

// room: a register for value n; d: the one it should be (neu).
func (s *trGen) room(n int, d trReg) trReg {
	if d != trNoR && !s.isHeld(d) && s.may(d, n) {
		s.free(d)
		return d
	}
	var T [len(trScratch)]trReg
	k := 0
	for _, r := range trScratch {
		if !s.isHeld(r) {
			T[k] = r
			k++
		}
	}
	for _, r := range T[:k] {
		if s.content(r) == nil {
			return r
		}
	}
	for _, r := range T[:k] {
		if s.dead(s.content(r).n) {
			s.free(r)
			return r
		}
	}
	for _, r := range trPairs {
		if s.isHeld(r) {
			continue
		}
		if c := s.content(r); c == nil || s.dead(c.n) {
			s.free(r)
			return r
		}
	}
	var l []trReg
	var v []int
	for _, r := range T[:k] {
		if s.may(r, n) {
			l = append(l, r)
			v = append(v, s.content(r).n)
		}
	}
	if len(l) > 0 { // what is wanted last (or only by a way out) goes
		best := 0
		if len(l) > 1 {
			when := s.nextUse(v)
			for i := range l {
				if when[i] > when[best] {
					best = i
				}
			}
		}
		s.free(l[best])
		return l[best]
	}
	for _, r := range trPairs {
		if !s.isHeld(r) && s.may(r, n) {
			s.free(r)
			return r
		}
	}
	panic(trNoReg{})
}

func (s *trGen) anyRoom() trReg { return s.room(trNone, trNoR) }

// homeOf: where this value will have to be (heimat).
func (s *trGen) homeOf(n int) trReg {
	if s.dest != nil {
		for p, r := range trHomes {
			if s.dest[p] == n {
				return r
			}
		}
	}
	return trNoR
}

// ---- values

func (s *trGen) asT(n int) trReg { return s.h(s.ev(n, trAsT, trNoR)) }
func (s *trGen) asB(n int) trReg { return s.h(s.ev(n, trAsB, trNoR)) }
func (s *trGen) asW(n int) trReg { return s.h(s.ev(n, trAsW, trNoR)) }

// asIs: in whatever form it is easiest to have -> also: which one that is.
func (s *trGen) asIs(n int) (trReg, trForm) {
	r := s.h(s.ev(n, trAsAny, trNoR))
	return r, s.full(r).f
}

// opB: an operand with the byte in bits 7-0, or as a number (bi).
func (s *trGen) opB(n int) string {
	if k := s.g.k(n); k != trNone {
		return trF("#%#x", k)
	}
	return s.asB(n).String()
}

// opT: an operand with the byte in bits 31-24 (t2).
func (s *trGen) opT(n int) string {
	g := s.g
	if k := g.k(n); k != trNone {
		return trF("#%#x", trTop(k))
	}
	h := s.held(n)
	o, a := g.op(n), *g.arg(n)
	if r := h.in(trAsT); r != trNoR {
		return s.h(r).String()
	}
	for _, f := range [...]trForm{trAsB, trAsG} {
		if r := h.in(f); r != trNoR {
			return s.h(r).String() + ",lsl #24"
		}
	}
	if o == trLo && s.have(a[0]) {
		if x := s.held(a[0]); x.onlyU() {
			return s.h(x.in(trAsU)).String() + ",lsl #24"
		}
		return s.asW(a[0]).String() + ",lsl #8"
	}
	if o == trShl && s.have(a[0]) {
		r, sh, _ := strings.Cut(s.opT(a[0]), ",lsl #")
		k := 0
		if sh != "" {
			k = trAtoi(sh)
		}
		return trF("%s,lsl #%d", r, k+a[1])
	}
	r, f := s.asIs(n)
	if f == trAsB {
		return r.String() + ",lsl #24"
	}
	return r.String()
}

func trAtoi(t string) int {
	v, err := strconv.Atoi(t)
	if err != nil {
		trPanic("not a number: %q", t)
	}
	return v
}

// ev makes value n in form f -> its register. d: where it should be, or trNoR.
func (s *trGen) ev(n int, f trForm, d trReg) trReg {
	had := false
	if h := s.held(n); h != nil {
		had = true
		if f == trAsAny {
			if r := h.any(); r != trNoR {
				return r
			}
			f = trAsT // (only with rubbish above it)
		}
		if r := h.in(f); r != trNoR {
			return r
		}
		if r := h.in(trAsB); f == trAsG && r != trNoR {
			return r
		}
	}
	if f == trAsG && s.g.op(n) == trLo {
		if r := s.held(s.g.arg(n)[0]).in(trAsU); r != trNoR {
			return r
		}
	}
	if d == trNoR {
		d = s.homeOf(n)
	}
	m := len(s.hold)
	if !had {
		s.busy = append(s.busy, n)
	}
	t := s.text(n, f, had)
	if !had {
		s.busy = s.busy[:len(s.busy)-1]
	}
	s.release(m)
	if d != trNoR && f != trAsAny && f != t.f { // (is that the form it has at home?)
		home := false
		for p, r := range trHomes {
			home = home || r == d && trHomeAs[p] == t.f
		}
		if !home {
			d = trNoR
		}
	}
	q := trNoR
	if t.one && strings.HasPrefix(t.l[0], "mov {q},") { // made there already?
		for r, name := range trRNames {
			if name == t.l[0][8:] && (1<<r)&(trTemp|0xF0) != 0 && s.content(trReg(r)) == nil && !s.isHeld(trReg(r)) && (d == trNoR || d == trReg(r)) {
				q = trReg(r)
			}
		}
	}
	if q == trNoR {
		q = s.room(n, d)
		for _, x := range t.l {
			s.e(strings.ReplaceAll(x, "{q}", q.String()))
		}
	}
	s.put(q, n, t.f)
	if f == trAsAny || f == t.f || f == trAsG && t.f == trAsB {
		return q
	}
	return s.ev(n, f, d)
}

// trText is what is still to do to have a value: the last instruction or instructions ({q}: the register to be), and
// the form the value has then. one: it was told as a single instruction.
type trText struct {
	l   []string
	f   trForm
	one bool
}

func trOne(f trForm, format string, a ...any) trText {
	return trText{[]string{fmt.Sprintf(format, a...)}, f, true}
}

// another way to a value (aus).
func (s *trGen) otherWay(w trAlt) trText {
	switch w.by {
	case trBySubk:
		return trText{trAddTo("{q}", s.asW(w.p).String(), uint32(-s.g.k(w.y))<<16), trAsW, false}
	case trBySubw:
		return trOne(trAsW, "sub {q},%s,%s", s.asW(w.p), s.asW(w.y))
	case trByAdd:
		return trOne(trAsT, "add {q},%s,%s", s.asT(w.p), s.opT(w.y))
	}
	return trOne(trAsT, "sub {q},%s,%s", s.asT(w.p), s.opT(w.y))
}

// text emits what has to be done first for value n; f: the form that is wanted; had: it is there in another one.
func (s *trGen) text(n int, f trForm, had bool) trText {
	g := s.g
	o, a := g.op(n), *g.arg(n)
	low := f == trAsB || f == trAsG // a byte in bits 7-0 is wanted
	if had {
		h := s.held(n)
		q := h.any()
		if q == trNoR {
			if q = h.in(trAsG); q == trNoR {
				panic(trLost{trKindName[o]})
			}
		}
		w := s.full(q).f
		s.h(q)
		switch {
		case w == trAsT && low:
			return trOne(trAsB, "mov {q},%s,lsr #24", q)
		case (w == trAsB || w == trAsG) && f == trAsT:
			return trOne(trAsT, "mov {q},%s,lsl #24", q)
		case w == trAsG && f == trAsB:
			return trOne(trAsB, "and {q},%s,#0xFF", q)
		case w == trAsU && f == trAsW:
			return trOne(trAsW, "mov {q},%s,lsl #16", q)
		case w == trAsW && f == trAsU:
			return trOne(trAsU, "mov {q},%s,lsr #16", q)
		}
		panic(trLost{trKindName[o]})
	}
	switch o {
	case trK8:
		if low {
			return trOne(trAsB, "mov {q},#%#x", a[0])
		}
		return trOne(trAsT, "mov {q},#%#x", trTop(a[0]))
	case trK16:
		if f == trAsU {
			return trText{trMov("{q}", uint32(a[0])), trAsU, false}
		}
		return trText{trMov("{q}", uint32(a[0])<<16), trAsW, false}
	}
	whole := !o.leaf() && o != trF3
	if whole {
		for _, x := range g.kids(n) {
			if !s.have(x) {
				whole = false
				break
			}
		}
	}
	if !whole { // the old value from the new one
		for _, w := range g.n[n].alt {
			if s.held(w.p) != nil && s.have(w.y) {
				return s.otherWay(w)
			}
		}
		panic(trLost{trKindName[o]})
	}
	x, y := a[0], a[1]
	dx := s.held(x) // (nil for those whose first argument is no node, or is nowhere)
	if trNodeArgs[o] == 0 {
		dx = nil
	}
	switch o {
	// 8 bit
	case trHi:
		if dx.onlyU() {
			return trOne(trAsB, "mov {q},%s,lsr #8", s.h(dx.in(trAsU)))
		}
		w := s.asW(x)
		if low {
			return trOne(trAsB, "mov {q},%s,lsr #24", w)
		}
		return trOne(trAsT, "and {q},%s,#0xFF000000", w)
	case trLo:
		if dx.onlyU() {
			r := s.h(dx.in(trAsU))
			if f == trAsT {
				return trOne(trAsT, "mov {q},%s,lsl #24", r)
			}
			return trOne(trAsB, "and {q},%s,#0xFF", r)
		}
		w := s.asW(x)
		if f == trAsG {
			return trOne(trAsG, "mov {q},%s,lsr #16", w)
		}
		return trOne(trAsT, "mov {q},%s,lsl #8", w)
	case trAdd, trSub:
		if k := g.k(y); k >= 128 {
			return trOne(trAsT, "sub {q},%s,#%#x", s.asT(x), trTop(256-k))
		}
		if o == trSub && g.k(x) != trNone {
			return trOne(trAsT, "rsb {q},%s,#%#x", s.asT(y), trTop(g.k(x)))
		}
		if o == trAdd && !dx.has(trAsT) && s.held(y).has(trAsT) {
			x, y = y, x
		}
		r := s.asT(x)
		return trOne(trAsT, "%s {q},%s,%s", trKindName[o], r, s.opT(y))
	case trAnd, trOr, trXor:
		i := map[trKind]string{trAnd: "and", trOr: "orr", trXor: "eor"}[o]
		dy := s.held(y)
		if k := g.k(y); k != trNone {
			if dx.has(trAsB) && (!dx.has(trAsT) || low) {
				return trOne(trAsB, "%s {q},%s,#%#x", i, s.h(dx.in(trAsB)), k)
			}
			if z := g.arg(x)[0]; o == trAnd && g.op(x) == trHi && dx == nil && s.have(z) {
				return trOne(trAsT, "and {q},%s,#%#x", s.asW(z), trTop(k))
			}
			if r, form := s.asIs(x); form == trAsB {
				return trOne(trAsB, "%s {q},%s,#%#x", i, r, k)
			}
			return trOne(trAsT, "%s {q},%s,#%#x", i, s.asT(x), trTop(k))
		}
		if dx.has(trAsB) && dy.has(trAsB) && f != trAsT {
			return trOne(trAsB, "%s {q},%s,%s", i, s.h(dx.in(trAsB)), s.h(dy.in(trAsB)))
		}
		if !dx.has(trAsT) && dy.has(trAsT) {
			x, y = y, x
		}
		r := s.asT(x)
		if z := g.arg(y)[0]; o == trAnd && g.op(y) == trHi && s.held(y) == nil && s.have(z) {
			return trOne(trAsT, "and {q},%s,%s", r, s.asW(z))
		}
		return trOne(trAsT, "%s {q},%s,%s", i, r, s.opT(y))
	case trShl:
		return trOne(trAsT, "mov {q},%s", s.opT(n))
	case trShr:
		if r := dx.in(trAsB); r != trNoR {
			return trOne(trAsB, "mov {q},%s,lsr #%d", s.h(r), y)
		}
		if r := dx.in(trAsT); r != trNoR {
			return trOne(trAsB, "mov {q},%s,lsr #%d", s.h(r), 24+y)
		}
		if z := g.arg(x)[0]; g.op(x) == trHi && s.have(z) {
			if u := s.held(z); u.onlyU() {
				return trOne(trAsB, "mov {q},%s,lsr #%d", s.h(u.in(trAsU)), 8+y)
			}
			return trOne(trAsB, "mov {q},%s,lsr #%d", s.asW(z), 24+y)
		}
		r, form := s.asIs(x)
		if form != trAsB {
			y += 24
		}
		return trOne(trAsB, "mov {q},%s,lsr #%d", r, y)
	case trSar:
		var r trReg
		if z := g.arg(x)[0]; g.op(x) == trHi && dx == nil && s.have(z) {
			r = s.asW(z)
		} else {
			r = s.asT(x)
		}
		return trText{[]string{trF("mov {q},%s,asr #1", r), "and {q},{q},#0xFF000000"}, trAsT, false}
	case trRol:
		r := s.asT(x)
		q := s.anyRoom()
		s.ef("mov %s,%s,lsl #%d", q, r, y)
		s.ef("orr %s,%s,%s,lsr #%d", q, q, r, 8-y)
		return trOne(trAsT, "and {q},%s,#0xFF000000", s.h(q))
	case trRcl, trRcr:
		var form trForm
		var z, b int
		if o == trRcl {
			z, form, b = g.shl(x, 1), trAsT, 0x1000000
		} else {
			z, form, b = g.shr(x, 1), trAsB, 0x80
		}
		r := s.h(s.ev(z, form, trNoR))
		c := s.cond(y)
		if c.known() {
			if c == trAlways {
				return trOne(form, "orr {q},%s,#%#x", r, b)
			}
			return trOne(form, "mov {q},%s", r)
		}
		if s.full(r).n == z && s.dead(z) {
			s.free(r)
			s.ef("orr%s %s,%s,#%#x", c, r, r, b)
			return trOne(form, "mov {q},%s", s.h(r))
		}
		q := s.anyRoom()
		s.ef("mov %s,%s", q, r)
		s.ef("orr%s %s,%s,#%#x", c, q, q, b)
		return trOne(form, "mov {q},%s", s.h(q))
	case trL9:
		return trOne(trAsT, "mov {q},%s,lsl #24", s.h(s.ev(x, trAsN, trNoR)))
	case trFb:
		whole := true // the flags word as it is: the interpreter's own way
		for i, z := range a {
			w := g.n[z]
			whole = whole && w.op == trFin && w.a[0] == i && w.a[1] == g.arg(x)[1]
		}
		if whole {
			r := s.h(s.ev(g.mk(trF3, g.arg(x)[1]), trAsF, trNoR))
			q := s.h(s.anyRoom())
			p := s.anyRoom()
			s.ef("and %s,%s,#0xA0000000", q, r)
			s.ef("and %s,%s,#0x50000000", p, r)
			s.ef("mov %s,%s,lsr #23", p, p)
			return trOne(trAsB, "orr {q},%s,%s,lsr #25", p, q)
		}
		q := s.anyRoom()
		v := 0
		for i, z := range a {
			if k := g.k(z); k != trNone {
				v |= k * (0x80 >> i)
			}
		}
		s.ef("mov %s,#%#x", q, v)
		s.h(q)
		for i, z := range a {
			if g.k(z) == trNone {
				s.ef("orr%s %s,%s,#%#x", s.cond(z), q, q, 0x80>>i)
			}
		}
		return trOne(trAsB, "mov {q},%s", q)
	case trAdc, trSbc:
		i := "add"
		if o == trSbc {
			i = "sub"
		}
		r := s.asB(x)
		z := s.opB(y)
		q := s.anyRoom()
		s.ef("%s %s,%s,%s", i, q, r, z)
		s.h(q)
		if c := s.cond(a[2]); c != trNever {
			s.ef("%s%s %s,%s,#1", i, c, q, q)
		}
		return trOne(trAsN, "mov {q},%s", q)
	// 16 bit
	case trPair:
		return s.pairText(x, y)
	case trAddk:
		return trText{trAddTo("{q}", s.asW(x).String(), uint32(y)<<16), trAsW, false}
	case trAddw:
		return trOne(trAsW, "add {q},%s,%s", s.asW(x), s.asW(y))
	case trShlw:
		if dx.onlyU() {
			return trOne(trAsW, "mov {q},%s,lsl #%d", s.h(dx.in(trAsU)), 16+y)
		}
		return trOne(trAsW, "mov {q},%s,lsl #%d", s.asW(x), y)
	case trShrw:
		if r := dx.in(trAsU); r != trNoR {
			return trOne(trAsU, "mov {q},%s,lsr #%d", s.h(r), y)
		}
		return trOne(trAsU, "mov {q},%s,lsr #%d", s.asW(x), 16+y)
	// pointers
	case trRk:
		return trText{trAddTo("{q}", "r10", uint32(x)), trAsP, false}
	case trMm:
		return trOne(trAsP, "ldr {q},[r10,#%d]", trMemMap+4*x)
	case trMmk:
		r := s.h(s.ev(g.mk(trMm, x, y), trAsP, trNoR))
		return trText{trAddTo("{q}", r.String(), uint32(a[2])), trAsP, false}
	case trMmx:
		r := s.asW(x)
		q := s.anyRoom()
		s.ef("mov %s,%s,lsr #28", q, r)
		s.h(q)
		return trText{[]string{trF("add {q},r10,%s,lsl #2", q), trF("ldr {q},[{q},#%d]", trMemMap)}, trAsP, false}
	case trHp:
		switch c := trClass(y); c {
		case trCWram0:
			off := s.nearC000(x)
			i := s.asW(g.addk(x, -off)) // (asr: the pointer itself can lie before the place, and only what is added to it leads there)
			return trOne(trAsP, "add {q},%s,%s,asr #16", s.h(s.ev(g.mk(trRk, s.u.ram+off-0xC000), trAsP, trNoR)), i)
		case trCHram: // (told from the end of memory: ld hl,$FFB9 / add hl,bc is a small number and -71)
			r := s.h(s.ev(g.mk(trRk, s.u.hram+0x80), trAsP, trNoR))
			return trOne(trAsP, "add {q},%s,%s,asr #16", r, s.asW(x))
		default:
			b := s.table(c, x)
			how := "lsr"
			if c == trCRom0 { // (a small number and a negative one)
				how = "asr"
			}
			return trOne(trAsP, "add {q},%s,%s,%s #16", b, s.asW(x), how)
		}
	}
	panic(trLost{trKindName[o]})
}

// nearC000: a value x - n that is there already, with n in $C000-$CFFF -> n; $C000 if there is none.
func (s *trGen) nearC000(x int) int {
	for i := range s.at {
		m := &s.at[i]
		if w := &s.g.n[m.n]; w.op == trAddk && w.a[0] == x && m.has(trAsW) {
			if o := -w.a[1] & 0xFFFF; 0xC000 <= o && o < 0xD000 {
				return o
			}
		}
	}
	return 0xC000
}

// table: a register with the entry of the emulator's table of pages for address x of this class, in use from now on.
func (s *trGen) table(c trClass, x int) trReg {
	n := 0
	if p := c.page(); p != trNone {
		n = s.g.mk(trMm, p, s.ver)
	} else {
		n = s.g.mk(trMmx, x, s.ver)
	}
	return s.h(s.ev(n, trAsP, trNoR))
}

// pairText: two halves (pair_).
func (s *trGen) pairText(h, l int) trText {
	g := s.g
	H, L := g.n[h], g.n[l]
	kl := g.k(l)
	half := func(o trKind, x trNode, w int) (trKind, int) { // x is what one half of w becomes by one instruction
		if x.op == trAdd || x.op == trAnd || x.op == trOr || x.op == trXor {
			if q := &g.n[x.a[0]]; q.op == o && q.a[0] == w {
				return x.op, g.k(x.a[1])
			}
		}
		return 0, trNone
	}
	if L.op == trLo && s.have(L.a[0]) {
		w := L.a[0]
		if o, k := half(trHi, H, w); k != trNone && s.held(h) == nil {
			r := s.asW(w)
			switch {
			case o == trAdd && k >= 128:
				return trOne(trAsW, "sub {q},%s,#%#x", r, trTop(256-k))
			case o == trAnd:
				return trOne(trAsW, "bic {q},%s,#%#x", r, trTop(255-k))
			case o == trAdd:
				return trOne(trAsW, "add {q},%s,#%#x", r, trTop(k))
			case o == trOr:
				return trOne(trAsW, "orr {q},%s,#%#x", r, trTop(k))
			}
			return trOne(trAsW, "eor {q},%s,#%#x", r, trTop(k))
		}
	}
	if H.op == trHi && s.have(H.a[0]) {
		w := H.a[0]
		if o, k := half(trLo, L, w); k != trNone && o != trAdd && s.held(l) == nil {
			r := s.asW(w)
			switch o {
			case trAnd:
				return trOne(trAsW, "bic {q},%s,#%#x", r, (255-k)<<16)
			case trOr:
				return trOne(trAsW, "orr {q},%s,#%#x", r, k<<16)
			}
			return trOne(trAsW, "eor {q},%s,#%#x", r, k<<16)
		}
	}
	low := func() string { // the low byte as an operand in bits 23-16
		if kl != trNone {
			return trF("#%#x", kl<<16)
		}
		d := s.held(l)
		if r := d.in(trAsB); r != trNoR {
			return s.h(r).String() + ",lsl #16"
		}
		if r := d.in(trAsT); r != trNoR {
			return s.h(r).String() + ",lsr #8"
		}
		r, f := s.asIs(l)
		if f == trAsB {
			return r.String() + ",lsl #16"
		}
		return r.String() + ",lsr #8"
	}
	with := func(r trReg, t string) trText {
		if t == "#0x0" {
			return trOne(trAsW, "mov {q},%s", r)
		}
		return trOne(trAsW, "orr {q},%s,%s", r, t)
	}
	if L.op == trLo && s.held(l) == nil && s.have(L.a[0]) { // only the high byte is new
		t := s.opT(h)
		r := s.asW(L.a[0])
		q := s.anyRoom()
		s.ef("and %s,%s,#0xFF0000", q, r)
		return trOne(trAsW, "orr {q},%s,%s", s.h(q), t)
	}
	if H.op == trHi && s.held(h) == nil && s.have(H.a[0]) {
		t := low()
		r := s.asW(H.a[0])
		q := s.anyRoom()
		s.ef("and %s,%s,#0xFF000000", q, r)
		return with(s.h(q), t)
	}
	if dh, dl := s.held(h), s.held(l); dh.has(trAsB) && !dh.has(trAsT) && dl.has(trAsB) {
		return trOne(trAsU, "orr {q},%s,%s,lsl #8", s.h(dl.in(trAsB)), s.h(dh.in(trAsB)))
	}
	t := low()
	return with(s.asT(h), t)
}

// ---- questions

// cond emits a comparison -> the ARM condition under which the bit is 1, or the answer.
func (s *trGen) cond(n int) trCC {
	m := len(s.hold)
	c := s.condAt(n)
	s.release(m)
	return c
}

// mask: a register with byte x somewhere, and where bits k of it are.
func (s *trGen) mask(x int, k uint32) (trReg, uint32) {
	g := s.g
	d := s.held(x)
	o := g.op(x)
	if r := d.in(trAsT); r != trNoR {
		return s.h(r), k << 24
	}
	for _, f := range [...]trForm{trAsB, trAsG} {
		if r := d.in(f); r != trNoR {
			return s.h(r), k
		}
	}
	if r, low := s.part(x); r != trNoR {
		if low {
			return r, k << 16
		}
		return r, k << 24
	}
	if z := g.arg(x)[0]; (o == trHi || o == trLo) && s.have(z) {
		sh := 0
		if o == trHi {
			sh = 8
		}
		if u := s.held(z); u.onlyU() {
			return s.h(u.in(trAsU)), k << sh
		}
		return s.asW(z), k << (16 + sh)
	}
	r, f := s.asIs(x)
	if f == trAsB {
		return r, k
	}
	return r, k << 24
}

// part: x is half of what a register pair becomes, and that can be made at its place now -> the register, or trNoR (teil).
func (s *trGen) part(x int) (r trReg, low bool) {
	if s.dest == nil {
		return trNoR, false
	}
	for p := trRBC; p <= trRHL; p++ {
		w := s.dest[p]
		a := s.g.n[w]
		if a.op != trPair || a.a[0] != x && a.a[1] != x {
			continue
		}
		low = a.a[0] != x
		if r := s.held(w).in(trAsW); r != trNoR {
			return s.h(r), low
		}
		if d := trHomes[p]; !s.isHeld(d) && s.may(d, w) && s.have(a.a[0]) && s.have(a.a[1]) {
			return s.h(s.ev(w, trAsW, d)), low
		}
	}
	return trNoR, false
}

func (s *trGen) condAt(n int) trCC {
	g := s.g
	o, a := g.op(n), *g.arg(n)
	x, y := a[0], a[1]
	switch o {
	case trKB:
		return trKnown(x != 0)
	case trNot:
		return trCCNot[s.condAt(x)]
	case trFin:
		r := s.h(s.ev(g.mk(trF3, y), trAsF, trNoR))
		s.ef("tst %s,#%#x", r, trFlagBit[x])
		return trNE
	case trBit:
		r, m := s.mask(x, 1<<y)
		s.ef("tst %s,#%#x", r, m)
		return trNE
	case trZ:
		return s.zero(x)
	case trLt:
		kx := g.k(x)
		dx, dy := s.held(x), s.held(y)
		if kx != trNone {
			s.ef("cmp %s,#%#x", s.asT(y), trTop(kx))
			return trHI
		}
		if dx == nil && g.op(x) == trAdd && g.isKid(y, x) && s.have(x) {
			p := g.arg(x)[0]
			if p == y {
				p = g.arg(x)[1]
			}
			if s.have(p) {
				s.ef("cmn %s,%s", s.asT(p), s.opT(y))
				return trCS
			}
		}
		if dx.has(trAsB) && !dx.has(trAsT) && (g.k(y) != trNone || dy.has(trAsB)) {
			s.ef("cmp %s,%s", s.h(dx.in(trAsB)), s.opB(y))
			return trLO
		}
		if !dx.has(trAsT) && dy.has(trAsT) {
			s.ef("cmp %s,%s", s.h(dy.in(trAsT)), s.opT(x))
			return trHI
		}
		r := s.asT(x)
		s.ef("cmp %s,%s", r, s.opT(y))
		return trLO
	case trLtn:
		k := g.k(y)
		if k != trNone && k&15 == 1 {
			r, m := s.mask(x, 15)
			s.ef("tst %s,#%#x", r, m)
			return trEQ
		}
		r := s.asT(x)
		q := s.h(s.anyRoom())
		s.ef("mov %s,%s,lsl #4", q, r)
		if k != trNone {
			s.ef("cmp %s,#%#x", q, uint32(k&15)<<28)
		} else {
			t := s.asT(y)
			s.ef("cmp %s,%s,lsl #4", q, t)
		}
		return trLO
	case trN15:
		r, m := s.mask(x, 15)
		q := s.anyRoom()
		s.ef("mvn %s,%s", q, r)
		s.ef("tst %s,#%#x", q, m)
		return trEQ
	case trB8:
		s.ef("tst %s,#0x100", s.h(s.ev(x, trAsN, trNoR)))
		return trNE
	case trH9:
		r := s.h(s.ev(x, trAsN, trNoR))
		b := s.asB(y)
		c := s.opB(a[2])
		q := s.anyRoom()
		s.ef("eor %s,%s,%s", q, r, b)
		s.ef("eor %s,%s,%s", q, q, c)
		s.ef("tst %s,#0x10", q)
		return trNE
	case trLtw:
		if s.held(x) == nil && g.op(x) == trAddw && g.isKid(y, x) {
			p := g.arg(x)[0]
			if p == y {
				p = g.arg(x)[1]
			}
			if s.have(p) {
				s.ef("cmn %s,%s", s.asW(p), s.asW(y))
				return trCS
			}
		}
		r := s.asW(x)
		if k := g.k(y); k != trNone && trFits(uint32(k)<<16) {
			s.ef("cmp %s,#%#x", r, uint32(k)<<16)
		} else {
			s.ef("cmp %s,%s", r, s.asW(y))
		}
		return trLO
	case trLtw12:
		r := s.asW(x)
		t := ""
		if k := g.k(y); k != trNone && trFits(uint32(k&0xFFF)<<20) {
			t = trF("#%#x", uint32(k&0xFFF)<<20)
		} else {
			t = s.asW(y).String() + ",lsl #4"
		}
		q := s.anyRoom()
		s.ef("mov %s,%s,lsl #4", q, r)
		s.ef("cmp %s,%s", q, t)
		return trLO
	}
	panic(trLost{trKindName[o]})
}

// zero: is a byte 0? (null)
func (s *trGen) zero(x int) trCC {
	g := s.g
	o, a := g.op(x), *g.arg(x)
	d := s.held(x)
	if k := g.k(x); k != trNone {
		return trKnown(k == 0)
	}
	for _, f := range [...]trForm{trAsT, trAsB} {
		if r := d.in(f); r != trNoR {
			s.ef("cmp %s,#0", r)
			return trEQ
		}
	}
	if r, low := s.part(x); r != trNoR {
		m := uint32(0xFF000000)
		if low {
			m = 0xFF0000
		}
		s.ef("tst %s,#%#x", r, m)
		return trEQ
	}
	if s.dest != nil && x == s.dest[trRA] && s.may(trR4, x) && !s.isHeld(trR4) && o != trAnd {
		s.ef("cmp %s,#0", s.ev(x, trAsT, trR4))
		return trEQ
	}
	switch o {
	case trSub:
		r := s.asT(a[0])
		s.ef("cmp %s,%s", r, s.opT(a[1]))
		return trEQ
	case trAdd:
		if k := g.k(a[1]); k != trNone {
			s.ef("cmp %s,#%#x", s.asT(a[0]), trTop(-k&255))
			return trEQ
		}
	case trAnd:
		if m := g.k(a[1]); m != trNone {
			r, m := s.mask(a[0], uint32(m))
			s.ef("tst %s,#%#x", r, m)
			return trEQ
		}
		r := s.asT(a[0])
		s.ef("tst %s,%s", r, s.opT(a[1]))
		return trEQ
	case trXor:
		r := s.asT(a[0])
		s.ef("teq %s,%s", r, s.opT(a[1]))
		return trEQ
	case trOr:
		p, q := g.n[a[0]], g.n[a[1]]
		if (p.op == trHi && q.op == trLo || p.op == trLo && q.op == trHi) && p.a[0] == q.a[0] && s.have(p.a[0]) {
			s.ef("cmp %s,#0", s.asW(p.a[0]))
			return trEQ
		}
	case trHi, trLo:
		r, m := s.mask(x, 255)
		s.ef("tst %s,#%#x", r, m)
		return trEQ
	}
	s.ef("cmp %s,#0", s.h(s.ev(x, trAsAny, trNoR)))
	return trEQ
}

// ---- the flags word, the registers at home

// setAside: questions to the old flags are still to come: a copy of them (beiseite).
func (s *trGen) setAside(f3 int) trReg {
	q := s.room(f3, trNoR)
	r := s.held(f3).in(trAsF)
	if r == trNoR {
		panic(trLost{"f3"})
	}
	s.ef("mov %s,%s", q, r)
	s.regs = append(s.regs, trContent{q, f3, trAsF})
	return q
}

// flagWord: r3 holds these flags, as version v from now on.
func (s *trGen) flagWord(F [4]int, v int) {
	g := s.g
	var old [4]int
	for i := range old {
		old[i] = g.mk(trFin, i, v)
	}
	f3 := g.mk(trF3, v)
	if F == old {
		return
	}
	var later []int
	for _, x := range s.need[s.j+1] {
		later = append(later, int(x))
	}
	later = append(later, s.local...)
	m := len(s.hold)
	save := func() { // what is made from the old flags has to be there before they go
		for _, u := range later {
			s.fresh()
			if !s.can(u, 1<<trR3, trNone) && s.have(u) {
				if g.op(u).question() {
					s.h(s.setAside(f3))
				} else {
					s.h(s.ev(u, trAsAny, trNoR))
				}
			}
		}
	}
	if x := g.arg(F[0])[0]; g.op(F[0]) == trBit {
		whole := true // from a byte: pop af
		for i, b := range F {
			w := &g.n[b]
			whole = whole && w.op == trBit && w.a[0] == x && w.a[1] == 7-i
		}
		if whole && s.have(x) {
			save()
			form := trAsB
			if g.op(x) == trLo || s.held(x) != nil {
				form = trAsG
			}
			r := s.h(s.ev(x, form, trNoR))
			q := s.h(s.anyRoom())
			s.ef("and %s,%s,#0x50", q, r)
			s.free(trR3)
			s.ef("and r3,%s,#0xA0", r)
			s.ef("mov %s,%s,lsl #25", q, q)
			s.ef("orr r3,%s,r3,lsl #23", q)
			s.release(m)
			return
		}
	}
	save()
	s.own3, s.old3, s.aft3 = true, f3, nil
	for _, u := range later {
		s.fresh()
		if s.can(u, 1<<trR3, trNone) {
			s.aft3 = append(s.aft3, u)
		}
	}
	var keep, one uint32
	var rest []int // the flags that have to be asked for
	var bits []uint32
	for i, x := range F {
		switch {
		case x == old[i]:
			keep |= trFlagBit[i]
		case g.k(x) == trNone:
			rest = append(rest, x)
			bits = append(bits, trFlagBit[i])
		}
		if g.k(x) == 1 {
			one |= trFlagBit[i]
		}
	}
	before := s.local
	s.setLocal(append(before[:len(before):len(before)], rest...))
	uses := g.walk(rest, func(x int) bool { return x == f3 || trHasInt(old[:], x) })
	c := s.content(trR3)
	free3 := !uses && !s.isHeld(trR3) && (c == nil || c.n == f3)
	q := trR3
	if keep != 0 {
		r := s.h(s.ev(f3, trAsF, trNoR))
		if uses || r != trR3 {
			q = s.anyRoom()
		}
		if trFits(keep) {
			s.ef("and %s,%s,#%#x", q, r, keep)
		} else {
			s.ef("bic %s,%s,#%#x", q, r, ^keep&0xF0000000)
		}
		if one != 0 {
			s.ef("orr %s,%s,#%#x", q, q, one)
		}
	} else {
		if !free3 {
			q = s.anyRoom()
		}
		s.ef("mov %s,#%#x", q, one)
	}
	if q == trR3 {
		s.free(trR3)
	}
	s.h(q)
	for i, x := range rest {
		if c := s.cond(x); c != trNever {
			s.ef("orr%s %s,%s,#%#x", c, q, q, bits[i])
		}
	}
	s.release(m)
	s.setLocal(before)
	s.own3 = false
	if q != trR3 {
		s.free(trR3)
		s.ef("mov r3,%s", q)
	}
}

// home brings these values each to its place (heim).
func (s *trGen) home(l []trHome) {
	g := s.g
	m := len(s.hold)
	var todo []trHome
	for _, t := range l { // (what is at its place stays there)
		if s.holds(trHomes[t.r], t.n, trHomeAs[t.r]) {
			s.h(trHomes[t.r])
		} else {
			todo = append(todo, t)
		}
	}
	local := func(but int) {
		var l []int
		for i, t := range todo {
			if i != but {
				l = append(l, t.n)
			}
		}
		s.setLocal(l)
	}
	local(-1)
	for len(todo) > 0 {
		// first what has to be worked out, then constants; in each the registers in their order
		order := make([]int, 0, len(todo))
		for _, last := range [...]bool{false, true} {
			for p := range trHomes {
				for i, t := range todo {
					if t.r == p && g.op(t.n).constant() == last {
						order = append(order, i)
					}
				}
			}
		}
		done := false
		for _, i := range order {
			t := todo[i]
			r := trHomes[t.r]
			local(i)
			if !s.may(r, t.n) || s.isHeld(r) {
				continue
			}
			if q := s.ev(t.n, trHomeAs[t.r], r); q != r {
				if !s.may(r, t.n) {
					continue
				}
				s.free(r)
				s.ef("mov %s,%s", r, q)
				s.put(r, t.n, trHomeAs[t.r])
			}
			todo = append(todo[:i], todo[i+1:]...)
			s.h(r)
			done = true
			break
		}
		if done {
			continue
		}
		// a ring: one of the old values has to step aside
		r := trHomes[todo[0].r]
		local(-1)
		c := s.full(r)
		k := len(s.hold)
		for _, t := range todo {
			s.h(trHomes[t.r])
		}
		t := s.anyRoom()
		s.release(k)
		s.ef("mov %s,%s", t, r)
		for i := range s.regs {
			if s.regs[i].r == r {
				s.regs = append(s.regs[:i], s.regs[i+1:]...)
				break
			}
		}
		s.regs = append(s.regs, trContent{t, c.n, c.f})
		h := s.held(c.n)
		if h == nil {
			panic(trLost{r.String()})
		}
		h.set(c.f, t)
	}
	s.setLocal(nil)
	s.release(m)
}
