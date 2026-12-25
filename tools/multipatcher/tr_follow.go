package main

// The translator, part 2: which of the interpreter's registers r3-r11 a routine of the emulator looks at, and which are
// not what they were when it comes back. Its code is followed over all its ways with what is known of the registers and
// the stack. What is only kept on the stack and taken back does not count (Python: nutzt.py).

import "encoding/binary"

// trUse is the answer: a bit for every register (r0 is bit 0).
type trUse struct {
	read, changed uint32
	unknown       bool // there are ways that could not be followed
}

func (u trUse) reads(r int) bool { return u.read>>r&1 != 0 }

type trSortOfVal uint8

const (
	trVNil  trSortOfVal = iota // not followed
	trVAny                     // anything
	trVNum                     // the number v
	trVOld                     // what the caller had in register v
	trVPart                    // that or something else
	trVBack                    // the way back to the caller
	trVSP                      // the stack pointer
)

// trVal is what is known of a register or a word on the stack.
type trVal struct {
	is trSortOfVal
	v  int
}

func (a trVal) old() bool { return a.is == trVOld || a.is == trVPart }

// trJoin: what is known where two ways meet (nutzt.join).
func trJoin(a, b trVal) trVal {
	switch {
	case a == b:
		return a
	case a.old() && !(b.old() && b.v != a.v):
		return trVal{trVPart, a.v}
	case b.old():
		return trVal{trVPart, b.v}
	}
	return trVal{is: trVAny}
}

// trWay is a place still to be looked at: where, the registers and the stack there. Nobody changes a stack once it is in here.
type trWay struct {
	pc trVal
	r  [16]trVal
	st []trVal
}

// follow -> what the routine at start does (nutzt.folge).
func (k *trKern) follow(start int) trUse {
	k.mu.Lock()
	defer k.mu.Unlock()
	if u, ok := k.uses[start]; ok {
		return u
	}
	u := k.followNew(start)
	k.uses[start] = u
	return u
}

func (k *trKern) followNew(start int) trUse {
	const (
		limit = 30000 // ways
		depth = 512   // words on the stack; no routine of the emulator comes near (but data taken for code may)
	)
	var u trUse
	open := trVal{is: trVAny}
	num := func(v int) trVal { return trVal{trVNum, v} }
	w0 := trWay{pc: num(start &^ 3)}
	for i := 0; i < 13; i++ {
		w0.r[i] = trVal{trVOld, i}
	}
	w0.r[14].is = trVBack
	type state struct {
		r  [16]trVal
		st []trVal
	}
	seen := map[string]state{}
	todo := []trWay{w0}
	look := func(v trVal) {
		if v.old() {
			u.read |= 1 << v.v
		}
	}
	out := func(r *[16]trVal) {
		for i := 3; i < 12; i++ {
			if r[i] != (trVal{trVOld, i}) {
				u.changed |= 1 << i
			}
		}
	}
	var key []byte
	mark := func(v trVal) { // (for the key: only a number and the way back count)
		if v.is != trVNum && v.is != trVBack {
			v = trVal{}
		}
		key = append(key, byte(v.is))
		key = binary.LittleEndian.AppendUint64(key, uint64(v.v))
	}
	for n := 0; len(todo) > 0; {
		way := todo[len(todo)-1]
		todo = todo[:len(todo)-1]
		n++
		if n > limit {
			u.unknown = true
			break
		}
		regs, st := way.r, way.st
		if len(st) > depth {
			u.unknown = true
			continue
		}
		if way.pc.is == trVBack {
			out(&regs)
			continue
		}
		if way.pc.is != trVNum {
			u.unknown = true
			out(&regs)
			continue
		}
		pc := way.pc.v
		if pc&1 != 0 { // Thumb code
			u.unknown = true
			for _, i := range [...]int{0, 1, 2, 3, 12} {
				regs[i] = open
			}
			todo = append(todo, trWay{regs[14], regs, st})
			continue
		}
		key = key[:0]
		mark(num(pc))
		mark(regs[14])
		for _, x := range st {
			mark(x)
		}
		if old, ok := seen[string(key)]; ok {
			same := true
			for i, a := range old.r {
				j := trVal{}
				if a.is != trVNil {
					j = trJoin(a, regs[i])
				}
				same = same && j == a
				regs[i] = j
			}
			st = make([]trVal, len(old.st))
			for i, a := range old.st {
				st[i] = trJoin(a, way.st[i])
				same = same && st[i] == a
			}
			if same {
				continue
			}
		}
		seen[string(key)] = state{regs, st}
		w, ok := k.word(pc)
		if !ok {
			u.unknown = true
			continue
		}
		if w>>28 == 15 {
			todo = append(todo, trWay{num(pc + 4), regs, st})
			continue
		}
		r, s := regs, st
		on := true // it goes on behind this instruction
		val := func(i uint32) trVal {
			switch i {
			case 15:
				return num(pc + 8)
			case 13:
				return trVal{is: trVSP}
			}
			return r[i]
		}
		set := func(i uint32, v trVal) {
			switch {
			case i == 15:
				if v.is == trVNum && v.v&1 == 0 {
					v.v &^= 3
				}
				todo = append(todo, trWay{v, r, s})
				on = false
			case i != 13:
				r[i] = v
			}
		}
		top := func(l []trVal) []trVal { return append(l, s...) } // the stack with these on it
		op := w >> 25 & 7
		rn, rd, rm := w>>16&15, w>>12&15, w&15
		load := w>>20&1 != 0
		switch {
		case w&0x0FFFFFF0 == 0x012FFF10: // bx
			set(15, val(rm))
		case op == 5: // b, bl
			if w>>24&1 != 0 {
				r[14] = num(pc + 4)
			}
			todo = append(todo, trWay{num(trBranchTarget(w, pc)), r, s})
			on = false
		case op == 0 && w&0x90 == 0x90:
			half := w&0x60 != 0
			if half || w>>24&1 != 0 && w>>5&3 == 0 { // half words, swp
				look(val(rn))
				if w>>22&1 == 0 || !half {
					look(val(rm))
				}
				if load || !half {
					set(rd, open)
				} else {
					look(val(rd))
				}
				if half && (w>>21&1 != 0 || w>>24&1 == 0) {
					set(rn, open)
				}
			} else { // mul and the like
				look(val(rm))
				look(val(w >> 8 & 15))
				if w>>21&1 != 0 {
					look(val(rd))
				}
				set(rn, open)
				if w>>23&1 != 0 {
					set(rd, open)
				}
			}
		case op <= 1:
			o := w >> 21 & 15
			test := 8 <= o && o <= 11
			if test && !load { // mrs, msr
				if w>>21&1 == 0 {
					set(rd, open)
				} else if op == 0 {
					look(val(rm))
				}
				break
			}
			a, b, imm := val(rn), trVal{}, 0
			if op == 1 {
				imm = int(trTurned(w))
				b = num(imm)
			} else if w&0xFF0 == 0 {
				b = val(rm)
			}
			v := open
			if o == 13 && b.is != trVNil && rd != 13 { // a plain copy keeps what is known
				v = b
			} else {
				if o != 13 && o != 15 && rn != 13 {
					look(a)
				}
				if op == 0 && rm != 13 {
					look(val(rm))
					if w>>4&1 != 0 {
						look(val(w >> 8 & 15))
					}
				}
				if a.is == trVNum && b.is == trVNum {
					if o == 4 {
						v = num(int(uint32(a.v + b.v)))
					} else if o == 2 {
						v = num(int(uint32(a.v - b.v)))
					}
				}
				if rn == 13 && rd == 13 && op == 1 {
					if o == 2 {
						n := min(imm/4, depth+1)
						l := make([]trVal, n, n+len(s))
						for i := range l {
							l[i] = open
						}
						s = top(l)
					} else if o == 4 {
						s = s[min(imm/4, len(s)):]
					}
				}
			}
			if !test && rd != 13 {
				set(rd, v)
			}
		case op == 2 || op == 3: // ldr, str
			off := int(w & 0xFFF)
			if w>>23&1 == 0 {
				off = -off
			}
			pre, back, bytewise := w>>24&1 != 0, w>>21&1 != 0, w>>22&1 != 0
			i := off >> 2 // (rounded down, as Python's //)
			if rn == 13 && op == 2 {
				switch {
				case load:
					v := open
					if pre {
						if 0 <= i && i < len(s) {
							v = s[i]
						}
					} else {
						if len(s) > 0 {
							v = s[0]
						}
						if i < 0 { // (a slice from so many before the end)
							i = max(0, len(s)+i)
						}
						s = s[min(i, len(s)):]
					}
					if bytewise && v.old() {
						look(v)
						v = open
					}
					set(rd, v)
				case pre && back && off < 0:
					l := make([]trVal, 1, max(1, -off/4)+len(s))
					l[0] = val(rd)
					for j := 1; j < -off/4; j++ {
						l = append(l, open)
					}
					s = top(l)
				case 0 <= i && i < len(s):
					s = append([]trVal(nil), s...)
					s[i] = open
					if !bytewise {
						s[i] = val(rd)
					}
				default:
					look(val(rd))
				}
				break
			}
			a := val(rn)
			look(a)
			if op == 3 {
				look(val(rm))
			}
			v := open
			if !load {
				look(val(rd))
			} else if op == 2 && a.is == trVNum && pre && rn == 15 && !bytewise {
				if x, ok := k.word((a.v + off) &^ 3); ok {
					v = num(int(x))
				}
			}
			if rn != 15 && (back || !pre) {
				set(rn, open)
			}
			if load {
				set(rd, v)
			}
		case op == 4: // ldm, stm
			var l []uint32
			for i := uint32(0); i < 16; i++ {
				if w>>i&1 != 0 {
					l = append(l, i)
				}
			}
			switch {
			case rn == 13 && load:
				v := make([]trVal, len(l))
				for i := range v {
					v[i] = open
					if i < len(s) {
						v[i] = s[i]
					}
				}
				if w>>21&1 != 0 {
					s = s[min(len(l), len(s)):]
				}
				for i, x := range l {
					if x != 15 {
						set(x, v[i])
					}
				}
				if w>>15&1 != 0 {
					set(15, v[len(v)-1])
				}
			case rn == 13:
				v := make([]trVal, len(l), len(l)+len(s))
				for i, x := range l {
					v[i] = val(x)
				}
				s = top(v)
			default:
				look(val(rn))
				for _, x := range l {
					if load {
						set(x, open)
					} else {
						look(val(x))
					}
				}
				if w>>21&1 != 0 {
					set(rn, open)
				}
			}
		case op == 7: // swi: the BIOS
			r[0], r[1], r[3] = open, open, open
		}
		if w>>28 != 14 {
			todo = append(todo, trWay{num(pc + 4), regs, st})
		}
		if on {
			todo = append(todo, trWay{num(pc + 4), r, s})
		}
	}
	u.read &^= 1 << 10
	u.changed &^= 1 << 10
	return u
}
