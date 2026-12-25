package main

// The translator, part 9: a small ARM assembler for the text the translator makes: the same words as arm-none-eabi-as
// and ld give (ARM7TDMI, ARM code only). What it does not know is an error, never a guess (Python: asm.py).

import (
	"strconv"
	"strings"
)

type trAsmKind uint8

const (
	trIsData  trAsmKind = iota // and, add, mov, cmp, ...
	trIsMem                    // ldr, str
	trIsBlock                  // ldm, stm
	trIsMul
	trIsJump // b, bl
)

// trMnemonic is what an instruction's name says.
type trMnemonic struct {
	kind  trAsmKind
	op    uint32 // data: the operation; block: the P and U bits; jump: 1 for bl
	cond  uint32
	flags bool   // it sets the flags
	load  bool   // mem, block
	size  string // mem: "", "b", "h", "sb", "sh"
}

var trMnemonics = trAllMnemonics()

func trAllMnemonics() map[string]trMnemonic {
	names := strings.Fields("eq ne hs lo mi pl vs vc hi ls ge lt gt le al cs cc")
	numbers := map[string]uint32{"cs": 2, "cc": 3, "": 14}
	for i, c := range names[:15] {
		numbers[c] = uint32(i)
	}
	names = append(names, "")
	m := make(map[string]trMnemonic, 1200)
	for _, c := range names {
		n := numbers[c]
		for i, o := range strings.Fields("and eor sub rsb add adc sbc rsc tst teq cmp cmn orr mov bic mvn") {
			m[o+c] = trMnemonic{kind: trIsData, op: uint32(i), cond: n}
			m[o+"s"+c] = trMnemonic{kind: trIsData, op: uint32(i), cond: n, flags: true}
		}
		for _, f := range [...]string{"", "b", "h", "sb", "sh"} {
			m["ldr"+f+c] = trMnemonic{kind: trIsMem, cond: n, load: true, size: f}
			if len(f) < 2 {
				m["str"+f+c] = trMnemonic{kind: trIsMem, cond: n, size: f}
			}
		}
		for _, f := range [...]struct {
			name string
			pu   uint32
		}{{"ia", 1}, {"ib", 3}, {"da", 0}, {"db", 2}, {"", 1}} {
			m["ldm"+f.name+c] = trMnemonic{kind: trIsBlock, op: f.pu, cond: n, load: true}
			m["stm"+f.name+c] = trMnemonic{kind: trIsBlock, op: f.pu, cond: n}
		}
		m["mul"+c] = trMnemonic{kind: trIsMul, cond: n}
		m["muls"+c] = trMnemonic{kind: trIsMul, cond: n, flags: true}
	}
	for _, c := range names {
		m["b"+c] = trMnemonic{kind: trIsJump, cond: numbers[c]}
		if _, ok := m["bl"+c]; !ok {
			m["bl"+c] = trMnemonic{kind: trIsJump, op: 1, cond: numbers[c]}
		}
	}
	m["bl"] = trMnemonic{kind: trIsJump, op: 1, cond: 14}
	for c, n := range map[string]uint32{"bls": 9, "blt": 11, "ble": 13, "blo": 3} {
		m[c] = trMnemonic{kind: trIsJump, cond: n}
	}
	return m
}

func trMnemonicOf(name string) trMnemonic {
	m, ok := trMnemonics[name]
	if !ok {
		trPanic("unknown instruction %s", name)
	}
	return m
}

func trAsmReg(name string) uint32 {
	switch name {
	case "sp":
		return 13
	case "lr":
		return 14
	case "pc":
		return 15
	case "ip":
		return 12
	case "fp":
		return 11
	case "sl":
		return 10
	}
	if len(name) >= 2 && name[0] == 'r' {
		if n, err := strconv.ParseUint(name[1:], 10, 8); err == nil && n < 16 {
			return uint32(n)
		}
	}
	trPanic("unknown register %q", name)
	return 0
}

// trNumber reads a number as the text has them (zahl).
func trNumber(t string) int64 {
	t = strings.TrimSpace(t)
	d, minus := strings.CutPrefix(t, "-")
	base := 10
	if strings.HasPrefix(d, "0x") || strings.HasPrefix(d, "0X") {
		d, base = d[2:], 16
	}
	v, err := strconv.ParseInt(d, base, 64)
	if err != nil {
		trPanic("not a number: %q", t)
	}
	if minus {
		return -v
	}
	return v
}

// trImmediate: a number as ARM code has it (the smallest turn).
func trImmediate(v uint32) (uint32, bool) {
	for r := uint32(0); r < 32; r += 2 {
		if x := v<<r | v>>(32-r); x < 256 {
			return r<<7 | x, true
		}
	}
	return 0, false
}

// trOperands splits at commas outside of brackets.
func trOperands(r string) []string {
	out := make([]string, 0, 4)
	depth, a := 0, 0
	for i := 0; i < len(r); i++ {
		switch r[i] {
		case '[', '{':
			depth++
		case ']', '}':
			depth--
		case ',':
			if depth == 0 {
				out = append(out, strings.TrimSpace(r[a:i]))
				a = i + 1
			}
		}
	}
	return append(out, strings.TrimSpace(r[a:]))
}

// trShifted: rm / rm, lsl #n / rm, lsr rs.
func trShifted(p []string) uint32 {
	w := trAsmReg(p[0])
	if len(p) == 1 {
		return w
	}
	if len(p) != 2 {
		trPanic("not a shift: %q", p)
	}
	if p[1] == "rrx" {
		return w | 0x60
	}
	how, by, _ := strings.Cut(p[1], " ")
	s, ok := map[string]uint32{"lsl": 0, "asl": 0, "lsr": 1, "asr": 2, "ror": 3}[how]
	by = strings.TrimSpace(by)
	if !ok || by == "" {
		trPanic("not a shift: %q", p)
	}
	if by[0] != '#' {
		return w | trAsmReg(by)<<8 | s<<5 | 0x10
	}
	n := trNumber(by[1:])
	if n == 0 {
		return w
	}
	if n < 0 || n > 32 || n == 32 && (s == 0 || s == 3) {
		trPanic("a shift by %d", n)
	}
	return w | uint32(n&31)<<7 | s<<5
}

func trOn(b bool, n uint) uint32 {
	if b {
		return 1 << n
	}
	return 0
}

// trEncode: an instruction without a label -> its word (fest).
func trEncode(line string) uint32 {
	name, r, _ := strings.Cut(line, " ")
	m := trMnemonicOf(name)
	w := m.cond << 28
	p := trOperands(r)
	bad := func() { trPanic("cannot assemble %q", line) }
	switch m.kind {
	case trIsData:
		o, flags := m.op, m.flags
		var rd, rn uint32
		var q []string
		switch {
		case 8 <= o && o <= 11:
			flags = true
			rn, q = trAsmReg(p[0]), p[1:]
		case o == 13 || o == 15:
			rd, q = trAsmReg(p[0]), p[1:]
		default:
			rd = trAsmReg(p[0])
			if len(p) == 2 { // (add r0,#4)
				p = append([]string{p[0]}, p...)
			}
			rn, q = trAsmReg(p[1]), p[2:]
		}
		if q[0][0] != '#' {
			return w | o<<21 | trOn(flags, 20) | rn<<16 | rd<<12 | trShifted(q)
		}
		if len(q) != 1 {
			bad()
		}
		v := uint32(trNumber(q[0][1:]))
		i, ok := trImmediate(v)
		if !ok { // what as takes instead if a constant does not fit
			switch o {
			case 4, 2: // add, sub
				o, v = 6-o, -v
			case 10, 11: // cmp, cmn
				o, v = 21-o, -v
			case 5, 6: // adc, sbc
				o, v = 11-o, ^v
			case 13, 15: // mov, mvn
				o, v = 28-o, ^v
			case 0, 14: // and, bic
				o, v = 14-o, ^v
			default:
				bad()
			}
			if i, ok = trImmediate(v); !ok {
				trPanic("the number does not fit: %q", line)
			}
		}
		return w | 1<<25 | o<<21 | trOn(flags, 20) | rn<<16 | rd<<12 | i
	case trIsMem:
		rd := trAsmReg(p[0])
		a := p[1]
		if a[0] != '[' {
			bad()
		}
		a, back := strings.CutSuffix(a, "!")
		q := trOperands(a[1 : len(a)-1])
		pre := len(p) == 2
		off := p[2:]
		if pre {
			off = q[1:]
		} else if len(q) > 1 {
			bad()
		}
		w |= trAsmReg(q[0])<<16 | rd<<12 | trOn(m.load, 20) | trOn(pre, 24) | trOn(back && pre, 21)
		sh, half := map[string]uint32{"h": 1, "sb": 2, "sh": 3}[m.size]
		if len(off) == 0 || off[0][0] == '#' {
			v, up := int64(0), true
			if len(off) > 0 {
				v = trNumber(off[0][1:])
				if up = off[0][1] != '-'; !up {
					v = -v
				}
			}
			if v > 4095 || half && v > 255 {
				trPanic("too far: %q", line)
			}
			w |= trOn(up, 23)
			if half {
				return w | 0x400090 | uint32(v&0xF0)<<4 | uint32(v&15) | sh<<5
			}
			return w | 0x4000000 | trOn(m.size == "b", 22) | uint32(v)
		}
		up := off[0][0] != '-'
		if !up || off[0][0] == '+' {
			off = append([]string{off[0][1:]}, off[1:]...)
		}
		w |= trOn(up, 23)
		if half {
			if len(off) != 1 {
				bad()
			}
			return w | 0x90 | trAsmReg(off[0]) | sh<<5
		}
		return w | 0x6000000 | trOn(m.size == "b", 22) | trShifted(off)
	case trIsBlock:
		rn, back := strings.CutSuffix(p[0], "!")
		list := uint32(0)
		for _, x := range strings.Split(strings.Trim(p[1], "{}"), ",") {
			a, b, more := strings.Cut(strings.TrimSpace(x), "-")
			if !more {
				b = a
			}
			for i := trAsmReg(a); i <= trAsmReg(b); i++ {
				list |= 1 << i
			}
		}
		return w | 0x8000000 | m.op<<23 | trOn(back, 21) | trOn(m.load, 20) | trAsmReg(rn)<<16 | list
	case trIsMul:
		return w | trOn(m.flags, 20) | trAsmReg(p[0])<<16 | trAsmReg(p[2])<<8 | 0x90 | trAsmReg(p[1])
	}
	bad()
	return 0
}

// trWord is a word of the finished code, or how it is made once the labels are known.
type trWord struct {
	kind trWordKind
	w    uint32
	ref  int    // the constant's number in trAsmSection.pool
	sym  string // a label
}

type trWordKind uint8

const (
	trWPlain trWordKind = iota
	trWSym              // a label's address
	trWJump             // a branch to a label
	trWLoad             // a load from the constant with number ref
	trWLit              // the same, before it has one: the constant is the label sym, or the number ref
)

// trPooled is a constant that stands among the code: a label or a number, and where.
type trPooled struct {
	sym string
	v   uint32
	at  int
}

type trAsmSection struct {
	name  string
	words []trWord
	pool  []trPooled
	open  int            // from here on they have no place yet
	known map[trWord]int // the open ones, by what they are
	align int
}

// flush puts the open constants here.
func (d *trAsmSection) flush() {
	for i := d.open; i < len(d.pool); i++ {
		c := &d.pool[i]
		c.at = len(d.words)
		if c.sym != "" {
			d.words = append(d.words, trWord{kind: trWSym, sym: c.sym})
		} else {
			d.words = append(d.words, trWord{w: c.v})
		}
	}
	d.open = len(d.pool)
	clear(d.known)
}

func trIsNumber(t string) bool {
	t = strings.TrimLeft(t, "-")
	return t != "" && '0' <= t[0] && t[0] <= '9'
}

// trLine: what a line of code becomes.
func trLine1(line string) trWord {
	name, r, _ := strings.Cut(line, " ")
	if rd, x, ok := strings.Cut(r, ",="); ok {
		m := trMnemonicOf(name)
		if m.kind != trIsMem || !m.load || m.size != "" {
			trPanic("cannot assemble %q", line)
		}
		w := m.cond<<28 | trAsmReg(strings.TrimSpace(rd))<<12
		x = strings.TrimSpace(x)
		if !trIsNumber(x) {
			return trWord{kind: trWLit, w: w | 0x51F0000, sym: x}
		}
		v := uint32(trNumber(x))
		if i, ok := trImmediate(v); ok {
			return trWord{w: w | 0x3A00000 | i}
		}
		if i, ok := trImmediate(^v); ok {
			return trWord{w: w | 0x3E00000 | i}
		}
		return trWord{kind: trWLit, w: w | 0x51F0000, ref: int(v)}
	}
	if m := trMnemonicOf(name); m.kind == trIsJump {
		return trWord{kind: trWJump, w: m.cond<<28 | 0xA000000 | m.op<<24, sym: strings.TrimSpace(r)}
	}
	return trWord{w: trEncode(line)}
}

// trAssemble: at says where every section goes -> the words of each.
func trAssemble(lines []string, at map[string]int) map[string][]uint32 {
	var sections []*trAsmSection
	var d *trAsmSection
	type place struct{ section, word int }
	labels := make(map[string]place, len(lines)/8)
	known := make(map[string]trWord, len(lines)/4)
	for _, z := range lines {
		z = strings.TrimSpace(z)
		if name, ok := strings.CutSuffix(z, ":"); ok {
			n := 0
			for sections[n] != d {
				n++
			}
			labels[name] = place{n, len(d.words)}
			continue
		}
		if z[0] == '.' {
			what, r, _ := strings.Cut(z, " ")
			switch what {
			case ".section":
				name, _, _ := strings.Cut(r, ",")
				d = nil
				for _, x := range sections {
					if x.name == name {
						d = x
					}
				}
				if d == nil {
					d = &trAsmSection{name: name, known: map[trWord]int{}, align: 4}
					sections = append(sections, d)
				}
			case ".ltorg":
				d.flush()
			case ".word":
				for _, x := range strings.Split(strings.ReplaceAll(r, " ", ""), ",") {
					if trIsNumber(x) {
						d.words = append(d.words, trWord{w: uint32(trNumber(x))})
					} else {
						d.words = append(d.words, trWord{kind: trWSym, sym: x})
					}
				}
			case ".balign":
				n := trAtoi(r)
				d.align = max(d.align, n)
				for 4*len(d.words)%n != 0 {
					d.words = append(d.words, trWord{w: 0xE1A00000})
				}
			case ".syntax", ".arm":
			default:
				trPanic("cannot assemble %q", z)
			}
			continue
		}
		w, ok := known[z]
		if !ok {
			w = trLine1(z)
			known[z] = w
		}
		if w.kind == trWLit {
			c := trWord{sym: w.sym, ref: w.ref}
			i, ok := d.known[c]
			if !ok {
				i = len(d.pool)
				d.pool = append(d.pool, trPooled{sym: w.sym, v: uint32(w.ref)})
				d.known[c] = i
			}
			w = trWord{kind: trWLoad, w: w.w, ref: i}
		}
		d.words = append(d.words, w)
	}
	begin := make([]int, len(sections)) // (a section that wants to begin at an even place does so, behind what ld puts before it)
	for i, d := range sections {
		d.flush()
		a, ok := at[d.name]
		if !ok {
			trPanic("no place for the section %s", d.name)
		}
		begin[i] = (a + d.align - 1) / d.align * d.align
	}
	address := func(l string) int {
		p, ok := labels[l]
		if !ok {
			trPanic("no such label: %s", l)
		}
		return begin[p.section] + 4*p.word
	}
	out := make(map[string][]uint32, len(sections))
	for n, d := range sections {
		o := make([]uint32, (begin[n]-at[d.name])/4, (begin[n]-at[d.name])/4+len(d.words))
		for i, w := range d.words {
			v := w.w
			switch w.kind {
			case trWSym:
				v = uint32(address(w.sym))
			case trWJump:
				far := address(w.sym) - (begin[n] + 4*i + 8)
				if far < -0x2000000 || far >= 0x2000000 {
					trPanic("a jump too far: %s", w.sym)
				}
				v |= uint32(far>>2) & 0xFFFFFF
			case trWLoad:
				far := 4*d.pool[w.ref].at - (4*i + 8)
				v &^= 1 << 23
				if far > 0 { // (0 counts as below, for as)
					v |= 1 << 23
				} else {
					far = -far
				}
				if far > 4095 {
					trPanic("a constant too far away in %s at %#x", d.name, begin[n]+4*i)
				}
				v |= uint32(far)
			}
			o = append(o, v)
		}
		out[d.name] = o
	}
	return out
}
