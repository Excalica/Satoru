// The translator, part 1: what it knows of the emulator.
//
// Satoru interprets Game Boy code. For many games there is a recipe that says which paths of the game run most; the
// translator (the files tr_*.go) turns those into ARM code ahead of time and puts them behind the game. A recipe holds
// no code or data of the game, so the translation is made here, from the user's own ROM.
//
//	tr_kern.go    the emulator: names, code, the interpreter's routines and their cycles
//	tr_follow.go  which registers a routine of the emulator reads and changes
//	tr_game.go    Game Boy instructions, what a recipe tells of the game, where everything lies
//	tr_nodes.go   the values in a stretch of code as expressions
//	tr_path.go    a path through the game's code -> events
//	tr_emit.go    values and questions -> ARM code
//	tr_build.go   events -> ARM code, with the ways out into the interpreter
//	tr_asm.go     a small assembler
//	tr_record.go  recipe + game + emulator -> the finished record and file (trRecord, trBuild)
//
// It is a port of a Python program (arm, kern, alt, nutzt, umwelt, knoten, erz, weg, bau, asm, fertig, rezept) and has
// to give the same words to the last bit: the file's checksum is in the recipe. So the order in which things are done
// matters even where it looks as if it did not: expressions are numbered as they are made, and the numbers decide which
// of two operands comes first. The names in brackets behind a function are those of the Python original.
package main

import (
	"bytes"
	"compress/zlib"
	"encoding/binary"
	"encoding/json"
	"fmt"
	"io"
	"runtime"
	"sync"
)

// trNone stands for "no such value" where a number, a node or an address is expected and only 0 and more are possible.
const trNone = -1

// trFail is what the translator panics with when something is wrong with its input; trCatch makes an error of it.
type trFail struct{ msg string }

func trPanic(format string, a ...any) {
	panic(trFail{fmt.Sprintf(format, a...)})
}

// trCatch, deferred, turns any panic into an error: a damaged recipe or a wrong emulator file must not end the program.
func trCatch(err *error) {
	switch x := recover().(type) {
	case nil:
	case trFail:
		*err = fmt.Errorf("%s", x.msg)
	case trNoReg:
		*err = fmt.Errorf("a stretch of code needs too many registers")
	case trLost:
		*err = fmt.Errorf("a value got lost: %s", x.what)
	case runtime.Error:
		*err = fmt.Errorf("the recipe does not fit this game or this Satoru build (%v)", x)
	default:
		*err = fmt.Errorf("%v", x)
	}
}

// trSection is a stretch of the emulator's memory.
type trSection struct {
	name string
	addr int
	data []byte
}

// trKern is what the translator needs of satoru.elf. It can be used for any number of games, also at the same time.
type trKern struct {
	sym  map[string]int // names -> addresses or values
	mem  []trSection
	gptr int           // what r10 holds while the emulator runs (GLOBAL_PTR_BASE)
	op   [256]int      // the interpreter's routine for every opcode
	cb   [256]int      // and for those behind $CB
	cyc  [2][256][]int // cycles of every instruction, in the order they are found in its routine (0: plain, 1: $CB)
	ei   []uint32      // the routine of EI

	mu   sync.Mutex
	uses map[int]trUse // what trKern.follow has found out
}

// trLoadKern reads the block kern_aus.py makes from satoru.elf:
// zlib( u32 n | n bytes JSON {"sym": [[name, value], ...], "mem": [[section, address, length], ...]} | the sections' bytes ).
func trLoadKern(blob []byte) (k *trKern, err error) {
	defer func() {
		if err != nil {
			k = nil
		}
	}()
	defer trCatch(&err)
	z, err := zlib.NewReader(bytes.NewReader(blob))
	if err != nil {
		return nil, fmt.Errorf("the emulator's names cannot be read: %v", err)
	}
	b, err := io.ReadAll(z)
	if err != nil {
		return nil, fmt.Errorf("the emulator's names cannot be read: %v", err)
	}
	if len(b) < 4 || uint64(binary.LittleEndian.Uint32(b)) > uint64(len(b)-4) {
		return nil, fmt.Errorf("the emulator's names are damaged")
	}
	n := 4 + int(binary.LittleEndian.Uint32(b))
	var q struct{ Sym, Mem []json.RawMessage }
	if err := json.Unmarshal(b[4:n], &q); err != nil {
		return nil, fmt.Errorf("the emulator's names are damaged: %v", err)
	}
	k = &trKern{sym: make(map[string]int, len(q.Sym)), uses: map[int]trUse{}}
	for _, x := range q.Sym {
		var name string
		var v int64
		if err := trTuple(x, &name, &v); err != nil {
			return nil, fmt.Errorf("the emulator's names are damaged: %v", err)
		}
		k.sym[name] = int(v)
	}
	for _, x := range q.Mem {
		var s trSection
		var size int
		if err := trTuple(x, &s.name, &s.addr, &size); err != nil || size < 0 || size > len(b)-n {
			return nil, fmt.Errorf("the emulator's code is damaged")
		}
		s.data = b[n : n+size]
		n += size
		k.mem = append(k.mem, s)
	}
	k.gptr = k.name("GLOBAL_PTR_BASE")
	for i := range k.op {
		k.op[i] = int(k.need(k.name("op_table") + 4*i))
		k.cb[i] = int(k.need(k.name("cb_table") + 4*i))
	}
	for i := range k.op {
		_, k.cyc[0][i] = k.handler(k.op[i], 0)
		_, k.cyc[1][i] = k.handler(k.cb[i], 0)
	}
	k.ei, _ = k.handler(k.op[0xFB], 0)
	k.cyc[0][0xE0] = []int{12} // (their routines go on into the registers' own)
	k.cyc[0][0xE2] = []int{8}
	return k, nil
}

// trTuple reads a JSON array whose elements are of different kinds.
func trTuple(b []byte, to ...any) error {
	var l []json.RawMessage
	if err := json.Unmarshal(b, &l); err != nil {
		return err
	}
	if len(l) < len(to) {
		return fmt.Errorf("%d values instead of %d", len(l), len(to))
	}
	for i, x := range to {
		if err := json.Unmarshal(l[i], x); err != nil {
			return err
		}
	}
	return nil
}

// name gives a symbol's address; the emulator has to have it.
func (k *trKern) name(s string) int {
	v, ok := k.sym[s]
	if !ok {
		trPanic("this Satoru build has no %s", s)
	}
	return v
}

// word reads a word of the emulator's code (ElfKlein.word).
func (k *trKern) word(a int) (uint32, bool) {
	for i := range k.mem {
		m := &k.mem[i]
		if m.addr <= a && a < m.addr+len(m.data)-3 {
			return binary.LittleEndian.Uint32(m.data[a-m.addr:]), true
		}
	}
	return 0, false
}

func (k *trKern) need(a int) uint32 {
	w, ok := k.word(a)
	if !ok {
		trPanic("this Satoru build has no code at %#x", a)
	}
	return w
}

// trTurned is the number an ARM instruction holds in its low twelve bits: eight bits, turned right by an even count.
func trTurned(w uint32) uint32 {
	n, r := w&255, 2*(w>>8&15)
	return n>>r | n<<(32-r)
}

// trBranchTarget: where the branch w at address pc goes.
func trBranchTarget(w uint32, pc int) int {
	o := int(w & 0xFFFFFF)
	if o&0x800000 != 0 {
		o -= 1 << 24
	}
	return pc + 8 + 4*o
}

// trPoolAddress: the address an instruction at pc loads from, if it is one that loads relative to the program counter (arm.dec, 'ldr').
func trPoolAddress(w uint32, pc int) (int, bool) {
	if w>>28 == 15 || w>>20&1 == 0 || w>>16&15 != 15 {
		return 0, false
	}
	var o int
	switch {
	case w&0x0C000000 == 0x04000000 && w&0x02000000 == 0:
		o = int(w & 0xFFF)
	case w&0x0E000000 == 0 && w&0x90 == 0x90 && w&0x60 != 0 && w>>22&1 != 0:
		o = int(w>>4&0xF0 | w&15)
	default:
		return 0, false
	}
	if w>>23&1 == 0 {
		o = -o
	}
	return pc + 8 + o, true
}

// handler follows an interpreter routine to where it fetches the next opcode -> its words (nil if the end is not
// found) and the cycles it takes, in the order they are found on its ways (Kern.read).
func (k *trKern) handler(a, depth int) (ws []uint32, cy []int) {
	if depth > 100 {
		trPanic("the interpreter's routine at %#x has no end", a)
	}
	more := 0
	for seen := 0; seen < 40; seen++ {
		w, ok := k.word(a)
		if !ok {
			return nil, cy
		}
		if w&0xFFFFF000 == 0xE2588000 { // subs cycles,cycles,#n: the fetch begins
			return ws, append(cy, int(trTurned(w)>>4)+more)
		}
		if w&0xFFFFF000 == 0xE2488000 { // (adc, sbc with a number: 4 of their 8 here)
			more += int(trTurned(w) >> 4)
			a += 4
			continue
		}
		if w&0x0F000000 == 0x0A000000 { // a branch: follow both ways for the cycles
			if w>>28 == 15 {
				trPanic("unknown instruction %08x in the interpreter", w)
			}
			_, c2 := k.handler(trBranchTarget(w, a), depth+1)
			for _, x := range c2 {
				cy = append(cy, x+more)
			}
			if w>>28 == 14 {
				return append(ws, w), cy
			}
		}
		ws = append(ws, w)
		a += 4
	}
	return nil, cy
}
