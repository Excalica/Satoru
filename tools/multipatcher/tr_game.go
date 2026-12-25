package main

// The translator, part 3: Game Boy instructions and what their accesses need of the emulator; what a recipe tells of
// the game; where everything lies in the finished file (Python: kern.decode, alt.py, umwelt.py, rezept.Rezeptszene).

import (
	"fmt"
	"strings"
)

// trOp is a Game Boy instruction: its kind and its operands, as far as it has them.
type trOp struct {
	o     string // "ld", "jr", "addi" (a number to A), ...
	r, r2 string // registers, register pairs, "(hl)", "hl+"
	cc    string // the condition of a jump; "": none
	n     int    // a number: a value, an address, a distance, a bit
}

var (
	trR8  = [8]string{"b", "c", "d", "e", "h", "l", "(hl)", "a"}
	trALU = [8]string{"add", "adc", "sub", "sbc", "and", "xor", "or", "cp"}
	trCCs = [4]string{"nz", "z", "nc", "c"}
	trRR  = [4]string{"bc", "de", "hl", "sp"}
	trRRa = [4]string{"bc", "de", "hl", "af"}
	trSH  = [8]string{"rlc", "rrc", "rl", "rr", "sla", "sra", "swap", "srl"}
	trPtr = [4]string{"bc", "de", "hl+", "hl-"}
)

func trIsALU(o string) bool {
	switch o {
	case "add", "adc", "sub", "sbc", "and", "xor", "or", "cp":
		return true
	}
	return false
}

func trIsShift(o string) bool {
	switch o {
	case "rlc", "rrc", "rl", "rr", "sla", "sra", "swap", "srl":
		return true
	}
	return false
}

// hasHL: does the instruction work on the byte HL points at?
func (op *trOp) hasHL() bool { return op.r == "(hl)" || op.r2 == "(hl)" }

func (op trOp) String() string {
	return strings.Join(strings.Fields(fmt.Sprintf("%s %s %s %s %d", op.o, op.cc, op.r, op.r2, op.n)), " ")
}

// trDecode reads the instruction at the beginning of b (at least three bytes) -> what it is, its length (kern.decode).
func trDecode(b []byte) (trOp, int) {
	o := b[0]
	n := int(b[1])
	nn := n | int(b[2])<<8
	x, y, z := o>>6, o>>3&7, o&7
	e := int(int8(b[1]))
	if o == 0xCB {
		x, y, z = b[1]>>6, b[1]>>3&7, b[1]&7
		if x == 0 {
			return trOp{o: trSH[y], r: trR8[z]}, 2
		}
		return trOp{o: [3]string{"bit", "res", "set"}[x-1], n: int(y), r: trR8[z]}, 2
	}
	switch o {
	case 0xD3, 0xDB, 0xDD, 0xE3, 0xE4, 0xEB, 0xEC, 0xED, 0xF4, 0xFC, 0xFD:
		return trOp{o: "bad"}, 1
	}
	switch x {
	case 1:
		if o == 0x76 {
			return trOp{o: "halt"}, 1
		}
		return trOp{o: "ld", r: trR8[y], r2: trR8[z]}, 1
	case 2:
		return trOp{o: trALU[y], r: trR8[z]}, 1
	case 0:
		switch z {
		case 0:
			switch y {
			case 0:
				return trOp{o: "nop"}, 1
			case 1:
				return trOp{o: "ldsp", n: nn}, 3
			case 2:
				return trOp{o: "stop"}, 2
			case 3:
				return trOp{o: "jr", n: e}, 2
			}
			return trOp{o: "jr", cc: trCCs[y-4], n: e}, 2
		case 1:
			if y&1 == 0 {
				return trOp{o: "ld16", r: trRR[y>>1], n: nn}, 3
			}
			return trOp{o: "addhl", r: trRR[y>>1]}, 1
		case 2:
			if y&1 != 0 {
				return trOp{o: "lda", r: trPtr[y>>1]}, 1
			}
			return trOp{o: "sta", r: trPtr[y>>1]}, 1
		case 3:
			if y&1 == 0 {
				return trOp{o: "inc16", r: trRR[y>>1]}, 1
			}
			return trOp{o: "dec16", r: trRR[y>>1]}, 1
		case 4:
			return trOp{o: "inc", r: trR8[y]}, 1
		case 5:
			return trOp{o: "dec", r: trR8[y]}, 1
		case 6:
			return trOp{o: "ldi", r: trR8[y], n: n}, 2
		}
		return trOp{o: [8]string{"rlca", "rrca", "rla", "rra", "daa", "cpl", "scf", "ccf"}[y]}, 1
	}
	switch z {
	case 6:
		return trOp{o: trALU[y] + "i", n: n}, 2
	case 7:
		return trOp{o: "rst", n: int(y) * 8}, 1
	}
	switch o {
	case 0xC3:
		return trOp{o: "jp", n: nn}, 3
	case 0xC9:
		return trOp{o: "ret"}, 1
	case 0xD9:
		return trOp{o: "reti"}, 1
	case 0xCD:
		return trOp{o: "call", n: nn}, 3
	case 0xC0, 0xC8, 0xD0, 0xD8:
		return trOp{o: "ret", cc: trCCs[y]}, 1
	case 0xC2, 0xCA, 0xD2, 0xDA:
		return trOp{o: "jp", cc: trCCs[y], n: nn}, 3
	case 0xC4, 0xCC, 0xD4, 0xDC:
		return trOp{o: "call", cc: trCCs[y], n: nn}, 3
	case 0xC1, 0xD1, 0xE1, 0xF1:
		return trOp{o: "pop", r: trRRa[y>>1]}, 1
	case 0xC5, 0xD5, 0xE5, 0xF5:
		return trOp{o: "push", r: trRRa[y>>1]}, 1
	case 0xE0:
		return trOp{o: "sth", n: n}, 2
	case 0xF0:
		return trOp{o: "ldh", n: n}, 2
	case 0xE2:
		return trOp{o: "stc"}, 1
	case 0xF2:
		return trOp{o: "ldc"}, 1
	case 0xEA:
		return trOp{o: "stnn", n: nn}, 3
	case 0xFA:
		return trOp{o: "ldnn", n: nn}, 3
	case 0xE8:
		return trOp{o: "addsp", n: e}, 2
	case 0xF8:
		return trOp{o: "ldhlsp", n: e}, 2
	case 0xE9:
		return trOp{o: "jphl"}, 1
	case 0xF9:
		return trOp{o: "ldsphl"}, 1
	case 0xF3:
		return trOp{o: "di"}, 1
	}
	return trOp{o: "ei"}, 1 // 0xFB, the only one left
}

// trKey is a place in the game: the host address its bank had when the recipe was made, less the bank's Game Boy
// address (0: the fixed bank), and the Game Boy address.
type trKey struct{ bank, a int }

// The pages of 4 KB an access was seen to go to: a bit for each, bit 16 the fast RAM at $FF80.
const (
	trPgWram    = 1<<12 | 1<<13
	trPgSram    = 1<<10 | 1<<11
	trPgVram    = 1<<8 | 1<<9
	trPgHram    = 1 << 16
	trPgRom0    = 1<<4 - 1
	trPgRomX    = trPgRom0 << 4
	trPgRom     = trPgRom0 | trPgRomX
	trPgAnyRead = trPgRom | trPgVram | trPgWram
)

// trWithin: are all these pages among those?
func trWithin(p, of uint32) bool { return p&^of == 0 }

// trInst is one instruction of the game and what the recipe tells of it (alt.I).
type trInst struct {
	sc     *trScene
	a      int // its address
	bank   int // where its bank lies (trKey.bank)
	op     trOp
	n      int    // its length
	cy, ct int    // cycles: if it goes on behind it, if it jumps
	pages  uint32 // the pages it was seen to go to
	rng    *[2]int
	even   bool // its addresses were all even
	eben   bool // inc/dec of a pointer's low half that never ran over
	polls  int8 // what pollsReg has found: 0 not asked yet, 1 yes, 2 no
}

// target: where the jump goes.
func (i *trInst) target() int {
	switch i.op.o {
	case "jp", "call", "rst":
		return i.op.n
	}
	return (i.a + i.n + i.op.n) & 0xFFFF
}

// next: the address behind it.
func (i *trInst) next() int { return (i.a + i.n) & 0xFFFF }

// isStore: does it write to memory? (alt.store)
func (i *trInst) isStore() bool {
	switch i.op.o {
	case "sta", "sth", "stnn", "stc":
		return true
	case "ld", "ldi":
		return i.op.r == "(hl)"
	}
	return false
}

// byPtr: does it take A to or from memory through a pointer? (alt.MEM)
func (i *trInst) byPtr() bool { return i.op.o == "lda" || i.op.o == "sta" }

// reg: the number of an I/O register with a known address (IE: $FF), or trNone (alt.register).
func (i *trInst) reg() int {
	a := 0
	switch i.op.o {
	case "ldh", "sth":
		a = 0xFF00 + i.op.n
	case "ldnn", "stnn":
		a = i.op.n
	}
	if a >= 0xFF00 && !(0xFF80 <= a && a < 0xFFFF) {
		return a & 255
	}
	return trNone
}

// ioReg: the I/O register an access goes to, and whether that has to be asked: a pointer that always was the same (alt.ort).
func (i *trInst) ioReg() (n int, ask bool) {
	if n := i.reg(); n != trNone {
		if n < 0x80 {
			return n, false
		}
		return trNone, false
	}
	o := i.op.o
	if o == "stc" || o == "ldc" || i.byPtr() || (o == "ld" || o == "ldi" || o == "bit" || trIsALU(o)) && i.op.hasHL() {
		if i.rng != nil && i.rng[0] == i.rng[1] && 0xFF00 <= i.rng[0] && i.rng[0] < 0xFF80 {
			return i.rng[0] & 0xFF, true
		}
	}
	return trNone, false
}

// trNeeds: what the emulator's routine for a register needs.
type trNeeds uint8

const (
	trNoRoutine trNeeds = iota // no register, or it is not known which
	trFree                     // nothing
	trTime                     // the exact time
	trChange                   // that, and it may change it
	trPoll                     // the program counter, too
	trFull                     // everything
)

// needs (alt.art). The lists were found in the emulator's code; thought checks them against the build at hand.
func (i *trInst) needs() trNeeds {
	n, _ := i.ioReg()
	if n == trNone {
		return trNoRoutine
	}
	a := trFull
	if i.isStore() {
		switch n {
		case 1, 2, 6, 0x48, 0x49, 0x4D, 0x4F, 0x56, 0x68, 0x6B:
			a = trFree
		case 0x42, 0x43, 0x47, 0x4A, 0x4B, 0x69, 0x6A:
			a = trTime
		case 4, 5, 7, 0x0F, 0x40, 0x41, 0x45:
			a = trChange
		default:
			if 0x10 <= n && n < 0x40 {
				a = trFree
			}
		}
	} else {
		switch n {
		case 0x00, 0x55:
		case 4, 5:
			a = trTime
		case 0x41, 0x44:
			a = trPoll
		default:
			a = trFree
		}
	}
	if a == trFull || i.sc.asThought(n, i.isStore(), a) {
		return a
	}
	return trFull
}

// pollsReg: is this read of a register the head of a waiting loop: a jump back to it or before it within the next instructions? (alt.pollt)
func (i *trInst) pollsReg() bool {
	if i.polls == 0 {
		i.polls = 2
		if i.pollsNew() {
			i.polls = 1
		}
	}
	return i.polls == 1
}

func (i *trInst) pollsNew() bool {
	b := i.bank
	if i.a < 0x4000 {
		b = i.sc.base0
	}
	a := i.a + i.n
	for j := 0; j < 4; j++ {
		q := i.sc.read(b, a&0xFFFF, 3)
		if len(q) < 3 {
			return false
		}
		op, n := trDecode(q)
		a += n
		switch op.o {
		case "jr", "jp":
			t := op.n
			if op.o == "jr" {
				t = (a + op.n) & 0xFFFF
			}
			if t <= i.a {
				return true
			}
			if op.cc == "" {
				return false
			}
		case "call", "rst", "reti", "jphl":
			return false
		case "ret":
			if op.cc == "" {
				return false
			}
		}
	}
	return false
}

// byHand: an access the emulator's own routine makes (registers, the cartridge, mixed pages): it may move the line's
// end, so the block ends there (alt.byhand).
func (i *trInst) byHand() bool {
	o := i.op.o
	if i.reg() != trNone || o == "stc" || o == "ldc" {
		return true
	}
	if o == "ldnn" || o == "stnn" {
		a := i.op.n
		return !(0xC000 <= a && a < 0xE000 || a >= 0xFF80 || o == "ldnn" && a < 0xA000 || 0xA000 <= a && a < 0xC000 && i.sc.battery)
	}
	if (o == "bit" || trIsALU(o)) && i.op.hasHL() {
		n, _ := i.ioReg()
		return n != trNone
	}
	if i.byPtr() || (o == "ld" || o == "ldi") && i.op.hasHL() {
		known := uint32(trPgAnyRead)
		if i.isStore() {
			known = trPgVram
		}
		return !(trWithin(i.pages, trPgWram) || i.isStore() && trWithin(i.pages, i.sc.quiet) || trWithin(i.pages, trPgHram) || trWithin(i.pages, trPgSram) && i.sc.battery || trWithin(i.pages, known))
	}
	return false
}

// setsMapper: a store into the cartridge's switches whose routine needs address and value, no more (weg.mapper).
func (i *trInst) setsMapper() bool {
	if !i.isStore() || i.a >= 0x4000 || i.op.o == "sth" || i.op.o == "stc" {
		return false
	}
	p := i.pages
	if i.op.o == "stnn" {
		p = 1 << (i.op.n >> 12)
	}
	return p != 0 && trWithin(p, i.sc.mapper)
}

// setsBCPS: the routine puts the byte away, no more (weg.direkt).
func (i *trInst) setsBCPS() bool {
	if !i.isStore() {
		return false
	}
	n, ask := i.ioReg()
	return n == 0x68 && !ask && i.sc.plainBCPS()
}

// setsRAMBank: a store to $FF70 that can be done here (weg.rambank).
func (i *trInst) setsRAMBank() bool {
	return i.reg() == 0x70 && (i.op.o == "sth" || i.op.o == "stnn") && i.sc.ramBank
}

// asksTime: behind it the time has to be asked again (weg.haelt).
func (i *trInst) asksTime() bool {
	if !i.byHand() {
		return false
	}
	if a := i.needs(); a == trFree || a == trTime {
		return false // its routine is called, and that is all (weg.leicht)
	}
	if n, _ := i.ioReg(); n == 0x44 && !i.isStore() {
		return false
	}
	return !i.setsMapper() && !i.setsRAMBank()
}

// worksOnHL: does it work on the byte HL points at, with more than a move? (weg.zweite)
func (i *trInst) worksOnHL() bool {
	switch o := i.op.o; o {
	case "bit", "res", "set", "inc", "dec":
		return i.op.r == "(hl)"
	default:
		return (trIsALU(o) || trIsShift(o)) && i.op.r == "(hl)"
	}
}

// trClass is the kind of memory an access goes to.
type trClass uint8

const (
	trCNone   trClass = iota
	trCWram0          // $C000 (C)
	trCWramX          // $D000 (D)
	trCWram           // either (CD)
	trCHram           // $FF80 (H)
	trCRom0           // $0000-$3FFF (R0)
	trCRomX           // $4000-$7FFF (R4)
	trCRom            // either (R)
	trCVram           // $8000-$9FFF (V)
	trCVramLo         // $8000 (V8)
	trCVramHi         // $9000 (V9)
	trCSram           // $A000-$BFFF (S)
	trCSramLo         // $A000 (SA)
	trCSramHi         // $B000 (SB)
	trCMixed          // a store that goes now here, now there (M)
	trCMany           // a read that does (X)
)

// trBounds: the addresses of a class, first and behind the last (erz.CLS).
var trBounds = map[trClass][2]int{
	trCWram0: {0xC000, 0xD000}, trCWramX: {0xD000, 0xE000}, trCWram: {0xC000, 0xE000}, trCHram: {0xFF80, 0xFFFF},
	trCRom0: {0, 0x4000}, trCRomX: {0x4000, 0x8000}, trCRom: {0, 0x8000}, trCVram: {0x8000, 0xA000}, trCVramLo: {0x8000, 0x9000},
	trCVramHi: {0x9000, 0xA000}, trCSram: {0xA000, 0xC000}, trCSramLo: {0xA000, 0xB000}, trCSramHi: {0xB000, 0xC000}, trCMixed: {0x8000, 0xF000},
}

// spread: its addresses can lie in several banks at once. What is reached from one pointer has to lie in one page of 4 KB (bau.MEHR).
func (c trClass) spread() bool { return c == trCRom || c == trCWram || c == trCMany }

// page: where the class stands in the emulator's table of pages; trNone: it is not one place there (erz.PAGE).
func (c trClass) page() int {
	switch c {
	case trCWramX:
		return 13
	case trCHram:
		return 15
	case trCRom0:
		return 0
	case trCRomX:
		return 4
	case trCVram:
		return 8
	}
	return trNone
}

// trClassOf: the class of accesses that went to these pages (weg.klasse).
func trClassOf(p uint32, store bool) trClass {
	is := func(of uint32) bool { return trWithin(p, of) }
	switch {
	case is(1 << 12):
		return trCWram0
	case is(1 << 13):
		return trCWramX
	case is(trPgWram):
		return trCWram
	case is(trPgHram):
		return trCHram
	case store && is(1<<10):
		return trCSramLo
	case store && is(1<<11):
		return trCSramHi
	case is(trPgSram):
		return trCSram
	case store && is(1<<8):
		return trCVramLo
	case store && is(1<<9):
		return trCVramHi
	case is(trPgVram): // (a store or a read; the ROM's pages are not among these)
		return trCVram
	case store:
		return trCNone
	case is(trPgRom0):
		return trCRom0
	case is(trPgRomX):
		return trCRomX
	case is(trPgRom):
		return trCRom
	case is(trPgAnyRead):
		return trCMany
	}
	return trCNone
}

// trClassAt: the class of a known address (weg.fest).
func trClassAt(a int) trClass {
	switch {
	case a < 0x4000:
		return trCRom0
	case a < 0x8000:
		return trCRomX
	case a < 0xA000:
		return trCVram
	case a < 0xC000:
		return trCSram
	case a < 0xD000:
		return trCWram0
	case a < 0xE000:
		return trCWramX
	case 0xFF80 <= a && a < 0xFFFF:
		return trCHram
	}
	return trCNone
}

// trScene is what a recipe tells of the game (umwelt.Sicht, rezept.Rezeptszene).
type trScene struct {
	k                 *trKern
	emu, cart         []byte
	top               int    // where the game lay when the recipe was made
	base0             int    // where its fixed bank ran from
	bank0             []byte // the fixed bank as the emulator had it, and three bytes more
	live              []int  // the interpreter's routines as this game had them
	pageW, regW, regR []int  // the routines for writes to every page, for writes to and reads of every register
	mapper            uint32 // the pages whose write routine needs address and value, no more
	quiet             uint32 // pages with RAM or nothing: their routines need no more either
	ramBank           bool   // a write to $FF70 goes to the usual routine, or to the one that looks after HBlank DMAs
	ramBankHere       bool   // it goes to the usual one: a constant is done in the made code
	battery           bool   // RAM in the cartridge that is just RAM (not MBC7, TAMA5: their routines need more)
	thought           map[[2]int]bool
	inst              map[trKey]*trInst
	idle              map[trKey]int     // loops that wait for a cell of the RAM: the cycles of a pass
	goals             map[trKey][]trKey // where a jump to a place that is a value mostly goes
}

// read gives n bytes of the game (or fewer, at its end) at the Game Boy address a of the bank with base b.
func (s *trScene) read(b, a, n int) []byte {
	p := int(uint32(b + a))
	if p < 0x08000000 {
		if o := p - s.base0; o < 0x4000 {
			if o < 0 {
				trPanic("the recipe asks for code at %#x", p)
			}
			return s.bank0[o:min(o+n, len(s.bank0))]
		}
		p = s.top + (p-s.base0)&0xFFFF
	}
	l, o := s.cart, p-s.top
	if p < s.top {
		l, o = s.emu, p-0x08000000
	}
	return l[min(o, len(l)):min(o+n, len(l))]
}

// setup works out what the emulator's tables tell of this game (Sicht.einrichten).
func (s *trScene) setup() {
	if len(s.live) < 256 || len(s.pageW) < 16 || len(s.regW) < 128 || len(s.regR) < 128 {
		trPanic("the recipe's tables are too short")
	}
	s.thought = map[[2]int]bool{}
	for p := 0; p < 8; p++ {
		if s.pageW[p] != 0 {
			if u := s.k.follow(s.pageW[p]); !u.unknown && (u.read|u.changed)>>8&1 == 0 {
				s.mapper |= 1 << p
			}
		}
	}
	s.ramBankHere = s.regW[0x70] == s.k.name("_FF70W")
	s.ramBank = s.ramBankHere
	// The game sends tiles from $D000 with HBlank DMAs: the emulator moves the blocks that are due before the bank
	// changes, so its routine has to be called
	if a, ok := s.k.sym["FF70_W_hdma"]; ok && s.regW[0x70] == a {
		s.ramBank = true
	}
	c := s.read(s.base0, 0x147, 1)[0]
	s.battery = c != 0x22 && c != 0xFD
	s.quiet = 1<<8 | 1<<9 | 1<<12 | 1<<13 | 1<<14
	if s.battery {
		s.quiet |= trPgSram
	}
}

// plainBCPS: is the routine behind $FF68 the one that puts the byte away, no more?
func (s *trScene) plainBCPS() bool {
	v, ok := s.k.sym["FF68_W"]
	return ok && s.regW[0x68] == v
}

// asThought: do the routines that can stand behind this register look at nothing more than is thought of them? (Sicht.wie_gedacht)
func (s *trScene) asThought(n int, store bool, a trNeeds) bool {
	key := [2]int{n, 0}
	if store {
		key[1] = 1
	}
	if r, ok := s.thought[key]; ok {
		return r
	}
	var names []string
	t := s.regR[n]
	ends := []string{"R", "R_hack", "R_vblank", "R_vblank_hack", "R_split"}
	if store {
		t = s.regW[n]
		ends = []string{"W", "W_plain", "W_write"}
		names = append(names, fmt.Sprintf("fs_w%02x", n), fmt.Sprintf("fs_ff%02x", n), fmt.Sprintf("fs_ff%02xb", n))
	}
	for _, e := range ends {
		x := fmt.Sprintf("FF%02X", n)
		names = append(names, x+e, x+"_"+e, "_"+x+e, "_"+x+"_"+e)
	}
	var read uint32
	found := t != 0
	if found {
		read = s.k.follow(t).read
	}
	for _, x := range names {
		if v, ok := s.k.sym[x]; ok {
			found = true
			read |= s.k.follow(v).read
		}
	}
	may := uint32(1<<0 | 1<<1 | 1<<2 | 1<<12)
	if a != trFree {
		may |= 1 << 8
	}
	if a == trPoll {
		may |= 1<<3 | 1<<4 | 1<<5 | 1<<6 | 1<<7 | 1<<9
	}
	if n == 0x47 || n == 0x69 { // (r5 there: loaded and used under the same condition)
		may |= 1 << 5
	}
	r := found && read&^may == 0
	s.thought[key] = r
	return r
}

// trEnv is what the code has to know of the emulator and of the finished file (umwelt.Umwelt).
type trEnv struct {
	k          *trKern
	sc         *trScene
	ram, hram  int             // the Game Boy's RAM, from r10
	ioR, ioW   int             // the emulator's tables of register routines
	base0      int             // where the fixed bank runs from
	partA      int             // the 4 KB pages of the fixed bank from here
	partE      int             // to here
	partBase   int             // run from another place, this one
	moved      map[int]int     // banks that are read from copies: {trKey.bank: the copy's}
	from       map[int]int     // and back, for all bases
	wbank      int             // the RAM bank's number, from r10
	exram      int             // the extra banks of RAM
	wram       [2]int          // the routines for writes to $D000: bank 0 and 1, the others
	code       int             // where the program counter's banks stand, from r10
	ie, irq    int             // the enabled and the waiting interrupts, from r10
	vram, fast map[string]bool // the paths (labels) that lie in VRAM, and in the fast RAM; all else, and every way out, lies in the cartridge
	r0         [256]int8       // whether an opcode's routine looks at r0: 0 not asked yet, 1 yes, 2 no
}

// trMemory: where a label lies.
type trMemory uint8

const (
	trInCart trMemory = iota
	trInVRAM
	trInFast
)

const trLine = 0x4E8 // LY, from r10

func trNewEnv(sc *trScene, base0 int) *trEnv {
	k := sc.k
	u := &trEnv{k: k, sc: sc, base0: base0, ram: k.name("XGB_RAM") - k.gptr, hram: k.name("XGB_HRAM") - k.gptr, ioR: k.name("io_read_tbl"), ioW: k.name("io_write_tbl"), code: 1088}
	u.wbank = int(k.need(k.name("_FF70R")) & 0xFFF)
	a, ok := k.name("select_gbc_ram"), false
	for j := 0; j < 4 && !ok; j++ {
		var p int
		if p, ok = trPoolAddress(k.need(a+4*j), a+4*j); ok {
			u.exram = int(k.need(p))
		}
	}
	if !ok {
		trPanic("unknown select_gbc_ram in this Satoru build")
	}
	u.wram = [2]int{k.name("wram_W"), k.name("wram_W_2")}
	if v, ok := k.sym["g_code_tbl"]; ok {
		u.code = v - k.gptr
	}
	var l []int
	for _, x := range k.ei {
		if x&0xFFFF0000 == 0xE5DA0000 { // ldrb rX,[r10,#n]
			l = append(l, int(x&0xFFF))
		}
	}
	if len(l) < 2 {
		trPanic("unknown routine of EI in this Satoru build")
	}
	u.ie, u.irq = l[0], l[1]
	return u
}

func (u *trEnv) memory(label string) trMemory {
	if u.fast[label] {
		return trInFast
	}
	if u.vram[label] {
		return trInVRAM
	}
	return trInCart
}

// wantsNumber: does the register's routine want its number (r2)? (Umwelt.nummer)
func (u *trEnv) wantsNumber(n int, store bool) bool {
	t := u.sc.regR
	if store {
		t = u.sc.regW
	}
	return t[n] == 0 || u.k.follow(t[n]).reads(2)
}

// wantsOpcode: does the interpreter's routine of opcode o look at r0, where the opcode is? (Bau.nimm)
func (u *trEnv) wantsOpcode(o int) bool {
	if u.r0[o] == 0 {
		u.r0[o] = 2
		if u.k.follow(u.sc.live[o]).reads(0) {
			u.r0[o] = 1
		}
	}
	return u.r0[o] == 1
}

// base: the host address of the bank key is in, less the bank's Game Boy address.
func (u *trEnv) base(key trKey) int {
	if key.a < 0x4000 {
		if u.partA <= key.a && key.a < u.partE {
			return u.partBase
		}
		return u.base0
	}
	if x, ok := u.moved[key.bank]; ok {
		return x
	}
	return key.bank
}

// host: the host address of key.
func (u *trEnv) host(key trKey) int { return int(uint32(u.base(key) + key.a)) }

func (u *trEnv) read(b, a, n int) []byte {
	if x, ok := u.from[b]; ok {
		b = x
	}
	return u.sc.read(b, a, n)
}

// opcode at key, and the length of the instruction there (Umwelt.byte, Umwelt.lang).
func (u *trEnv) opcode(key trKey) int { return int(u.read(u.base(key), key.a, 1)[0]) }
func (u *trEnv) length(key trKey) int {
	_, n := trDecode(u.read(u.base(key), key.a, 3))
	return n
}
