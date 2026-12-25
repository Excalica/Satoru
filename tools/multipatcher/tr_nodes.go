package main

// The translator, part 4: the values in a stretch of Game Boy code as expressions (Python: knoten.py). Every expression
// exists once and is simplified when it is made. They are numbered in the order they are made, and the numbers have
// consequences (which operand comes first, in which order values are looked at), so nothing here may be made earlier or
// later than in the original.

// trKind is what an expression does. 8 bit: K8 Hi Lo Add Sub And Or Xor Shl Shr Sar Rol Rcl Rcr L9 Fb Ld Io;
// 9 bit: Adc Sbc; 16 bit: K16 In Pair Addk Addw Shlw Shrw Lw; one bit: KB Fin Z Bit Lt Ltn N15 B8 H9 Ltw Ltw12 Not.
type trKind uint8

const (
	trK8    trKind = iota // a constant
	trK16                 // a constant
	trKB                  // a constant bit
	trIn                  // register pair a0 as the stretch began (later: under its a1-th name)
	trFin                 // flag a0 (0-3: Z N H C) then
	trF3                  // the interpreter's flags word (r3), a0-th version
	trLd                  // the a0-th byte that was read
	trLw                  // the same, two bytes
	trIo                  // the same, by the emulator's routine
	trHi                  // high half
	trLo                  // low half
	trAdd                 // a0 + a1
	trSub                 // a0 - a1
	trAnd                 //
	trOr                  //
	trXor                 //
	trShl                 // a0 << number a1
	trShr                 // a0 >> number a1
	trSar                 // a0 >> 1, the sign stays
	trRol                 // a0 turned left by number a1
	trRcl                 // a0 << 1, bit a1 comes in
	trRcr                 // a0 >> 1, bit a1 comes in
	trL9                  // the low 8 of nine bits
	trFb                  // the flags as a byte (F)
	trAdc                 // a0 + a1 + bit a2, nine bits
	trSbc                 // a0 - a1 - bit a2, nine bits
	trPair                // two halves
	trAddk                // a0 + number a1
	trAddw                // a0 + a1
	trShlw                // a0 << number a1
	trShrw                // a0 >> number a1
	trZ                   // a0 == 0
	trBit                 // bit number a1 of a0
	trLt                  // a0 < a1
	trLtn                 // of the low four bits
	trN15                 // the low four bits are 15
	trB8                  // bit 8 of nine
	trH9                  // the half carry of nine bits a0 = a1 +- a2
	trLtw                 // a0 < a1, 16 bits
	trLtw12               // of the low twelve bits
	trNot                 //
	// pointers of the GBA (erz.py)
	trRk  // r10 + number a0
	trMm  // the entry of page a0 in the emulator's table; a1: how often the table may have changed
	trMmk // that + number a2
	trMmx // the entry for the page Game Boy address a0 is in; a1 as for Mm
	trHp  // the host address of Game Boy address a0; a1: trClass, a2 as for Mm
	trKinds
)

// trNodeArgs: how many of an expression's arguments are expressions (the first ones); the rest are numbers (knoten.NODES).
var trNodeArgs = [trKinds]uint8{trHi: 1, trLo: 1, trAdd: 2, trSub: 2, trAnd: 2, trOr: 2, trXor: 2, trShl: 1, trShr: 1, trSar: 1, trRol: 1, trRcl: 2, trRcr: 2,
	trL9: 1, trFb: 4, trAdc: 3, trSbc: 3, trPair: 2, trAddk: 1, trAddw: 2, trShlw: 1, trShrw: 1, trZ: 1, trBit: 1, trLt: 2, trLtn: 2, trN15: 1, trB8: 1, trH9: 3,
	trLtw: 2, trLtw12: 2, trNot: 1, trHp: 1, trMmx: 1}

// trKindName: the names the original uses; from them come the names of labels (trFlags).
var trKindName = [trKinds]string{"k8", "k16", "kb", "in", "fin", "f3", "ld", "lw", "io", "hi", "lo", "add", "sub", "and", "or", "xor", "shl", "shr", "sar", "rol", "rcl", "rcr",
	"l9", "fb", "adc", "sbc", "pair", "addk", "addw", "shlw", "shrw", "z", "bit", "lt", "ltn", "n15", "b8", "h9", "ltw", "ltw12", "not", "rk", "mm", "mmk", "mmx", "hp"}

func (o trKind) constant() bool { return o <= trKB }
func (o trKind) leaf() bool     { return trIn <= o && o <= trIo && o != trF3 }
func (o trKind) wasRead() bool  { return o == trLd || o == trLw || o == trIo }

// question: an answer, not a value: it never lies in a register (erz.FRAGEN).
func (o trKind) question() bool { return trZ <= o && o <= trNot || o == trFin }

// trAlt: another way to have a value: from p and y, by this operation (an 'add' for a value that was subtracted from, ...).
type trAlt struct {
	by   trAltKind
	p, y int
}

type trAltKind uint8

const (
	trByAdd  trAltKind = iota // p + y, 8 bit
	trBySub                   // p - y, 8 bit
	trBySubk                  // p - constant y, 16 bit
	trBySubw                  // p - y, 16 bit
)

type trNode struct {
	op  trKind
	a   [4]int
	alt []trAlt // in the order they came
	src []int   // what can be had by way of this one, if it is there (G.quelle)
}

// trGraph holds the expressions of one stretch (knoten.G).
type trGraph struct {
	n     []trNode
	table []int32  // node + 1, at the place its contents say (or the next free one); as many as a power of two
	mark  []uint32 // for walk: seen in this round
	round uint32
	stack []int

	// for trGen, kept here to be used again
	memo   []uint32 // what trGen.can has found out: twice the round it was in, + 1 if the value can be had
	memoNo uint32
	sets   [3]trHashSet
}

func trNewGraph() *trGraph { return &trGraph{table: make([]int32, 256), n: make([]trNode, 0, 160)} }

func trHash(op trKind, a *[4]int) uint32 {
	h := uint64(op) + 1
	for _, x := range a {
		h = (h ^ uint64(x)) * 0x9E3779B97F4A7C15
		h ^= h >> 29
	}
	return uint32(h >> 7)
}

func (g *trGraph) find(op trKind, a *[4]int) (node int, place uint32) {
	m := uint32(len(g.table) - 1)
	i := trHash(op, a) & m
	for ; g.table[i] != 0; i = (i + 1) & m {
		if n := &g.n[g.table[i]-1]; n.op == op && n.a == *a {
			return int(g.table[i] - 1), i
		}
	}
	return trNone, i
}

// mk gives the node for an operation as it stands, without simplifying.
func (g *trGraph) mk(op trKind, args ...int) int {
	var a [4]int
	copy(a[:], args)
	n, i := g.find(op, &a)
	if n != trNone {
		return n
	}
	if 2*len(g.n) >= len(g.table) {
		g.table = make([]int32, 4*len(g.table))
		for j := range g.n {
			_, k := g.find(g.n[j].op, &g.n[j].a)
			g.table[k] = int32(j) + 1
		}
		_, i = g.find(op, &a)
	}
	g.n = append(g.n, trNode{op: op, a: a})
	g.table[i] = int32(len(g.n))
	return len(g.n) - 1
}

// has: does this node exist already?
func (g *trGraph) has(op trKind, args ...int) bool {
	var a [4]int
	copy(a[:], args)
	n, _ := g.find(op, &a)
	return n != trNone
}

func (g *trGraph) op(n int) trKind      { return g.n[n].op }
func (g *trGraph) arg(n int) *[4]int    { return &g.n[n].a }
func (g *trGraph) kids(n int) []int     { x := &g.n[n]; return x.a[:trNodeArgs[x.op]] }
func (g *trGraph) isKid(n, of int) bool { return trHasInt(g.kids(of), n) }

// k: the value of a constant; trNone: it is none.
func (g *trGraph) k(n int) int {
	if x := &g.n[n]; x.op.constant() {
		return x.a[0]
	}
	return trNone
}

// also: x can be had from p and y, too (G.auch).
func (g *trGraph) also(x int, by trAltKind, p, y int) {
	w := trAlt{by, p, y}
	for _, o := range g.n[x].alt {
		if o == w {
			return
		}
	}
	g.n[x].alt = append(g.n[x].alt, w)
	add := func(q int) bool {
		if s := g.n[q].src; !trHasInt(s, x) {
			g.n[q].src = append(s, x)
		}
		return false
	}
	add(p)
	g.walk([]int{y}, add)
}

// walk calls f for each of these nodes and everything they are made from, once, until it says true (G.closure).
func (g *trGraph) walk(l []int, f func(n int) bool) bool {
	hit := false
	g.walkIf(l, func(n int) bool {
		hit = hit || f(n)
		return !hit
	})
	return hit
}

// walkIf calls f for each of these nodes, once, and goes on to what a node is made from if it says true.
func (g *trGraph) walkIf(l []int, f func(n int) bool) {
	if len(g.mark) < len(g.n) {
		g.mark = append(g.mark, make([]uint32, len(g.n)+64-len(g.mark))...)
	}
	g.round++
	todo := append(g.stack[:0], l...)
	for len(todo) > 0 {
		n := todo[len(todo)-1]
		todo = todo[:len(todo)-1]
		if g.mark[n] == g.round {
			continue
		}
		g.mark[n] = g.round
		if f(n) {
			todo = append(todo, g.kids(n)...)
		}
	}
	g.stack = todo[:0]
}

func trHasInt(l []int, x int) bool {
	for _, y := range l {
		if x == y {
			return true
		}
	}
	return false
}

// ---- constants

func (g *trGraph) k8(v int) int  { return g.mk(trK8, v&255) }
func (g *trGraph) k16(v int) int { return g.mk(trK16, v&0xFFFF) }
func (g *trGraph) kb(v bool) int {
	if v {
		return g.mk(trKB, 1)
	}
	return g.mk(trKB, 0)
}

// ---- 16 bit

func (g *trGraph) hi(w int) int {
	switch x := g.n[w]; x.op {
	case trK16:
		return g.k8(x.a[0] >> 8)
	case trPair:
		return x.a[0]
	}
	return g.mk(trHi, w)
}

func (g *trGraph) lo(w int) int {
	switch x := g.n[w]; x.op {
	case trK16:
		return g.k8(x.a[0])
	case trPair:
		return x.a[1]
	}
	return g.mk(trLo, w)
}

func (g *trGraph) pair(h, l int) int {
	H, L := g.n[h], g.n[l]
	if H.op == trK8 && L.op == trK8 {
		return g.k16(H.a[0]<<8 | L.a[0])
	}
	if H.op == trHi && L.op == trLo && H.a[0] == L.a[0] {
		return H.a[0]
	}
	if H.op == trRcl && L.op == trShl && L.a[1] == 1 && H.a[1] == g.bit(L.a[0], 7) { // sla l, rl h
		return g.shlw(g.pair(H.a[0], L.a[0]), 1)
	}
	if H.op == trShr && L.op == trRcr && H.a[1] == 1 && L.a[1] == g.bit(H.a[0], 0) { // srl h, rr l
		return g.shrw(g.pair(H.a[0], L.a[0]), 1)
	}
	return g.mk(trPair, h, l)
}

func (g *trGraph) addk(w, k int) int {
	k &= 0xFFFF
	x := g.n[w]
	if k == 0 {
		return w
	}
	if x.op == trK16 {
		return g.k16(x.a[0] + k)
	}
	if x.op == trAddk {
		return g.addk(x.a[0], x.a[1]+k)
	}
	n := g.mk(trAddk, w, k)
	g.also(w, trBySubk, n, g.k16(k))
	return n
}

func (g *trGraph) addw(w, v int) int {
	if w == v {
		return g.shlw(w, 1)
	}
	if g.op(w) == trK16 {
		w, v = v, w
	}
	if g.op(v) == trK16 {
		return g.addk(w, g.k(v))
	}
	n := g.mk(trAddw, w, v)
	g.also(w, trBySubw, n, v)
	return n
}

func (g *trGraph) shlw(w, k int) int {
	if v := g.k(w); g.op(w) == trK16 {
		return g.k16(v << k)
	}
	if x := g.n[w]; x.op == trShlw {
		w, k = x.a[0], k+x.a[1]
	}
	if k > 15 {
		return g.k16(0)
	}
	return g.mk(trShlw, w, k)
}

func (g *trGraph) shrw(w, k int) int {
	if v := g.k(w); g.op(w) == trK16 {
		return g.k16(v >> k)
	}
	if x := g.n[w]; x.op == trShrw {
		w, k = x.a[0], k+x.a[1]
	}
	if k > 15 {
		return g.k16(0)
	}
	return g.mk(trShrw, w, k)
}

// ---- 8 bit

func (g *trGraph) add(x, y int) int {
	if g.op(x) == trK8 {
		x, y = y, x
	}
	kx, ky := g.k(x), g.k(y)
	if kx != trNone {
		return g.k8(kx + ky)
	}
	if ky == 0 {
		return x
	}
	if ky != trNone && g.op(x) == trAdd {
		if a := *g.arg(x); g.k(a[1]) != trNone {
			return g.add(a[0], g.k8(g.k(a[1])+ky))
		}
	}
	if x == y {
		return g.shl(x, 1)
	}
	n := g.mk(trAdd, x, y)
	g.also(x, trBySub, n, y)
	if ky == trNone {
		g.also(y, trBySub, n, x)
	}
	return n
}

func (g *trGraph) sub(x, y int) int {
	if ky := g.k(y); ky != trNone {
		return g.add(x, g.k8(-ky))
	}
	if x == y {
		return g.k8(0)
	}
	n := g.mk(trSub, x, y)
	g.also(x, trByAdd, n, y)
	return n
}

// ordered makes an operation whose operands can be exchanged: a constant comes last, else the older one first.
func (g *trGraph) ordered(op trKind, x, y int) int {
	if g.k(y) != trNone || x < y {
		return g.mk(op, x, y)
	}
	return g.mk(op, y, x)
}

func (g *trGraph) and(x, y int) int {
	if g.op(x) == trK8 {
		x, y = y, x
	}
	kx, k := g.k(x), g.k(y)
	X := g.n[x]
	if kx != trNone {
		return g.k8(kx & k)
	}
	if x == y || k == 255 {
		return x
	}
	if k == 0 {
		return y
	}
	if k != trNone {
		switch n := X.a[1]; X.op {
		case trAnd:
			if g.k(n) != trNone {
				return g.and(X.a[0], g.k8(g.k(n)&k))
			}
		case trRol:
			if k&^(1<<n-1) == 0 {
				return g.and(g.shr(X.a[0], 8-n), y)
			}
			if k&(1<<n-1) == 0 {
				return g.and(g.shl(X.a[0], n), y)
			}
		case trShr:
			if (255>>n)&^k == 0 {
				return x
			}
		case trShl:
			if (255<<n)&255&^k == 0 {
				return x
			}
		}
	}
	return g.ordered(trAnd, x, y)
}

func (g *trGraph) or(x, y int) int {
	if g.op(x) == trK8 {
		x, y = y, x
	}
	kx, k := g.k(x), g.k(y)
	if kx != trNone {
		return g.k8(kx | k)
	}
	if x == y || k == 0 {
		return x
	}
	if k == 255 {
		return y
	}
	return g.ordered(trOr, x, y)
}

func (g *trGraph) xor(x, y int) int {
	if g.op(x) == trK8 {
		x, y = y, x
	}
	kx, k := g.k(x), g.k(y)
	if kx != trNone {
		return g.k8(kx ^ k)
	}
	if x == y {
		return g.k8(0)
	}
	if k == 0 {
		return x
	}
	if k != trNone && g.op(x) == trXor {
		if a := *g.arg(x); g.k(a[1]) != trNone {
			return g.xor(a[0], g.k8(g.k(a[1])^k))
		}
	}
	return g.ordered(trXor, x, y)
}

func (g *trGraph) shl(x, n int) int {
	if v := g.k(x); v != trNone {
		return g.k8(v << n)
	}
	switch X := g.n[x]; {
	case X.op == trShl:
		x, n = X.a[0], n+X.a[1]
	case X.op == trShr && X.a[1] == n:
		return g.and(X.a[0], g.k8(255<<n))
	}
	if n > 7 {
		return g.k8(0)
	}
	return g.mk(trShl, x, n)
}

func (g *trGraph) shr(x, n int) int {
	if v := g.k(x); v != trNone {
		return g.k8(v >> n)
	}
	switch X := g.n[x]; {
	case X.op == trShr:
		x, n = X.a[0], n+X.a[1]
	case X.op == trShl && X.a[1] == n:
		return g.and(X.a[0], g.k8(255>>n))
	}
	if n > 7 {
		return g.k8(0)
	}
	return g.mk(trShr, x, n)
}

func (g *trGraph) sar(x int) int {
	if v := g.k(x); v != trNone {
		return g.k8(v>>1 | v&128)
	}
	return g.mk(trSar, x)
}

func (g *trGraph) rol(x, n int) int {
	n &= 7
	if v := g.k(x); v != trNone {
		return g.k8(v<<n | v>>(8-n))
	}
	if X := g.n[x]; X.op == trRol {
		x, n = X.a[0], (n+X.a[1])&7
	}
	if n == 0 {
		return x
	}
	return g.mk(trRol, x, n)
}

func (g *trGraph) rcl(x, c int) int {
	if g.op(c) == trKB {
		y := g.shl(x, 1)
		return g.or(y, g.k8(g.k(c)))
	}
	if X := g.n[x]; X.op == trShr && c == g.bit(X.a[0], X.a[1]-1) { // (the bit that had been shifted out comes back)
		if X.a[1] > 1 {
			return g.shr(X.a[0], X.a[1]-1)
		}
		return X.a[0]
	}
	if C := g.n[c]; g.k(x) == 0 && C.op == trBit && C.a[1] == 7 {
		return g.shr(C.a[0], 7)
	}
	if c == g.bit(x, 7) {
		return g.rol(x, 1)
	}
	return g.mk(trRcl, x, c)
}

func (g *trGraph) rcr(x, c int) int {
	if g.op(c) == trKB {
		y := g.shr(x, 1)
		return g.or(y, g.k8(g.k(c)<<7))
	}
	if X := g.n[x]; X.op == trShl && c == g.bit(X.a[0], 8-X.a[1]) {
		if X.a[1] > 1 {
			return g.shl(X.a[0], X.a[1]-1)
		}
		return X.a[0]
	}
	if C := g.n[c]; g.k(x) == 0 && C.op == trBit && C.a[1] == 0 {
		return g.shl(C.a[0], 7)
	}
	if c == g.bit(x, 0) {
		return g.rol(x, 7)
	}
	return g.mk(trRcr, x, c)
}

// adc, sbc -> value, carry, half carry.
func (g *trGraph) adc(x, y, c int) (r, cy, h int) {
	if g.op(c) == trKB && g.k(c) == 0 {
		r = g.add(x, y)
		cy = g.cadd(x, y)
		return r, cy, g.hadd(x, y)
	}
	return g.nine(trAdc, x, y, c)
}

func (g *trGraph) sbc(x, y, c int) (r, cy, h int) {
	if g.op(c) == trKB && g.k(c) == 0 {
		r = g.sub(x, y)
		cy = g.lt(x, y)
		return r, cy, g.ltn(x, y)
	}
	return g.nine(trSbc, x, y, c)
}

func (g *trGraph) nine(op trKind, x, y, c int) (r, cy, h int) {
	n := g.mk(op, x, y, c)
	r = g.mk(trL9, n)
	cy = g.mk(trB8, n)
	return r, cy, g.mk(trH9, n, x, y)
}

// fb: the flags as pop af has them.
func (g *trGraph) fb(f [4]int) int {
	Z := g.n[f[0]]
	same := true
	for i, x := range f {
		X := &g.n[x]
		same = same && X.op == trBit && X.a[0] == Z.a[0] && X.a[1] == 7-i
	}
	if same {
		return g.and(Z.a[0], g.k8(0xF0))
	}
	v := 0
	for i, x := range f {
		k := g.k(x)
		if k == trNone {
			return g.mk(trFb, f[:]...)
		}
		v |= k << (7 - i)
	}
	return g.k8(v)
}

// ---- one bit

func (g *trGraph) not(b int) int {
	switch x := g.n[b]; x.op {
	case trKB:
		return g.kb(x.a[0] == 0)
	case trNot:
		return x.a[0]
	}
	return g.mk(trNot, b)
}

func (g *trGraph) z(x int) int {
	if v := g.k(x); v != trNone {
		return g.kb(v == 0)
	}
	return g.mk(trZ, x)
}

func (g *trGraph) bit(x, k int) int {
	if v := g.k(x); v != trNone {
		return g.kb(v>>k&1 != 0)
	}
	X := g.n[x]
	a, b := X.a[0], X.a[1]
	switch X.op {
	case trAnd, trOr, trXor:
		if m := g.k(b); m != trNone {
			on := m>>k&1 != 0
			switch {
			case X.op == trAnd && !on:
				return g.kb(false)
			case X.op == trOr && on:
				return g.kb(true)
			case X.op == trXor && on:
				return g.not(g.bit(a, k))
			}
			return g.bit(a, k)
		}
	case trShl:
		if k < b {
			return g.kb(false)
		}
		return g.bit(a, k-b)
	case trShr:
		if k+b > 7 {
			return g.kb(false)
		}
		return g.bit(a, k+b)
	case trRol:
		return g.bit(a, (k-b)&7)
	case trRcl:
		if k == 0 {
			return b
		}
		return g.bit(a, k-1)
	case trRcr:
		if k == 7 {
			return b
		}
		return g.bit(a, k+1)
	case trFb:
		if k > 3 {
			return X.a[7-k]
		}
		return g.kb(false)
	}
	return g.mk(trBit, x, k)
}

// lt: x < y.
func (g *trGraph) lt(x, y int) int {
	kx, ky := g.k(x), g.k(y)
	if kx != trNone && ky != trNone {
		return g.kb(kx < ky)
	}
	if x == y || ky == 0 || kx == 255 {
		return g.kb(false)
	}
	if ky == 128 {
		return g.not(g.bit(x, 7))
	}
	return g.mk(trLt, x, y)
}

// ltn: of the low four bits.
func (g *trGraph) ltn(x, y int) int {
	kx, ky := g.k(x), g.k(y)
	if kx != trNone && ky != trNone {
		return g.kb(kx&15 < ky&15)
	}
	if x == y || ky != trNone && ky&15 == 0 {
		return g.kb(false)
	}
	return g.mk(trLtn, x, y)
}

// cadd: the carry of x + y: the sum is less than y.
func (g *trGraph) cadd(x, y int) int {
	if g.op(x) == trK8 {
		x, y = y, x
	}
	if x == y {
		return g.bit(x, 7)
	}
	return g.lt(g.add(x, y), y)
}

func (g *trGraph) hadd(x, y int) int {
	if g.op(x) == trK8 {
		x, y = y, x
	}
	if x == y {
		return g.bit(x, 3)
	}
	return g.ltn(g.add(x, y), y)
}

func (g *trGraph) n15(x int) int {
	if v := g.k(x); v != trNone {
		return g.kb(v&15 == 15)
	}
	return g.mk(trN15, x)
}

func (g *trGraph) ltw(x, y int) int {
	if g.op(x) == trK16 && g.op(y) == trK16 {
		return g.kb(g.k(x) < g.k(y))
	}
	if g.k(y) == 0 {
		return g.kb(false)
	}
	return g.mk(trLtw, x, y)
}

func (g *trGraph) ltw12(x, y int) int {
	if g.op(x) == trK16 && g.op(y) == trK16 {
		return g.kb(g.k(x)&0xFFF < g.k(y)&0xFFF)
	}
	if k := g.k(y); k != trNone && k&0xFFF == 0 {
		return g.kb(false)
	}
	return g.mk(trLtw12, x, y)
}

// again makes the operation of a node with other arguments, simplified where the original does so (weg.BAU).
func (g *trGraph) again(op trKind, a [4]int) int {
	switch op {
	case trRcl:
		return g.rcl(a[0], a[1])
	case trRcr:
		return g.rcr(a[0], a[1])
	case trFb:
		return g.fb(a)
	case trZ:
		return g.z(a[0])
	case trLt:
		return g.lt(a[0], a[1])
	case trLtn:
		return g.ltn(a[0], a[1])
	case trN15:
		return g.n15(a[0])
	case trLtw:
		return g.ltw(a[0], a[1])
	case trLtw12:
		return g.ltw12(a[0], a[1])
	case trNot:
		return g.not(a[0])
	case trBit:
		return g.bit(a[0], a[1])
	case trHi:
		return g.hi(a[0])
	case trLo:
		return g.lo(a[0])
	case trAdd:
		return g.add(a[0], a[1])
	case trSub:
		return g.sub(a[0], a[1])
	case trAnd:
		return g.and(a[0], a[1])
	case trOr:
		return g.or(a[0], a[1])
	case trXor:
		return g.xor(a[0], a[1])
	case trShl:
		return g.shl(a[0], a[1])
	case trShr:
		return g.shr(a[0], a[1])
	case trRol:
		return g.rol(a[0], a[1])
	case trSar:
		return g.sar(a[0])
	case trPair:
		return g.pair(a[0], a[1])
	case trAddk:
		return g.addk(a[0], a[1])
	case trAddw:
		return g.addw(a[0], a[1])
	case trShlw:
		return g.shlw(a[0], a[1])
	case trShrw:
		return g.shrw(a[0], a[1])
	}
	return g.mk(op, a[:]...)
}

// The Game Boy's registers as the translator keeps them: A and the pairs.
const (
	trRA = iota
	trRBC
	trRDE
	trRHL
	trRSP
	trRegs
)

var trRegName = [trRegs]string{"a", "bc", "de", "hl", "sp"}

// trPairOf: the pair a register is in, and whether it is the low half (knoten.PAIR).
func trPairOf(r string) (p int, low bool) {
	switch r {
	case "b", "bc":
		return trRBC, false
	case "c":
		return trRBC, true
	case "d", "de":
		return trRDE, false
	case "e":
		return trRDE, true
	case "h", "hl", "hl+", "hl-":
		return trRHL, false
	case "l":
		return trRHL, true
	case "sp":
		return trRSP, false
	}
	trPanic("unknown register %q", r)
	return
}

// trState is the Game Boy's registers and flags as expressions (knoten.Stand). A copy is a snapshot.
type trState struct {
	r [trRegs]int
	f [4]int // Z N H C
}

// all: the registers, then the flags.
func (s *trState) all() []int { return append(append(make([]int, 0, trRegs+4), s.r[:]...), s.f[:]...) }

// trBegin: a stretch's beginning; flags: how they are described, if they are not in the flags word.
func (g *trGraph) trBegin(flags *trFlags) *trState {
	s := &trState{}
	if flags != nil {
		for i, d := range flags.d {
			s.f[i] = d.build(g)
		}
	}
	for p := range s.r {
		s.r[p] = g.mk(trIn, p, 0)
	}
	if flags == nil {
		for i := range s.f {
			s.f[i] = g.mk(trFin, i, 0)
		}
	}
	return s
}

func (s *trState) get(g *trGraph, r string) int {
	if r == "a" {
		return s.r[trRA]
	}
	p, low := trPairOf(r)
	if low {
		return g.lo(s.r[p])
	}
	return g.hi(s.r[p])
}

func (s *trState) set(g *trGraph, r string, v int) {
	if r == "a" {
		s.r[trRA] = v
		return
	}
	p, low := trPairOf(r)
	if low {
		s.r[p] = g.pair(g.hi(s.r[p]), v)
	} else {
		s.r[p] = g.pair(v, g.lo(s.r[p]))
	}
}

// alu does A = A o y, with the flags.
func (s *trState) alu(g *trGraph, o string, y int) {
	a, c := s.r[trRA], s.f[3]
	O, L := g.kb(false), g.kb(true)
	var r, cy, h int
	switch o {
	case "add", "adc":
		if o == "add" {
			c = O
		}
		r, cy, h = g.adc(a, y, c)
		s.f = [4]int{g.z(r), O, h, cy}
	case "sub", "sbc", "cp":
		if o != "sbc" {
			c = O
		}
		r, cy, h = g.sbc(a, y, c)
		s.f = [4]int{g.z(r), L, h, cy}
	case "and":
		r = g.and(a, y)
		s.f = [4]int{g.z(r), O, L, O}
	case "or":
		r = g.or(a, y)
		s.f = [4]int{g.z(r), O, O, O}
	default:
		r = g.xor(a, y)
		s.f = [4]int{g.z(r), O, O, O}
	}
	if o != "cp" {
		s.r[trRA] = r
	}
}

// step does inc, dec -> value; the carry stays.
func (s *trState) step(g *trGraph, o string, x int) int {
	if o == "inc" {
		r := g.add(x, g.k8(1))
		z := g.z(r)
		n := g.kb(false)
		s.f = [4]int{z, n, g.ltn(r, g.k8(1)), s.f[3]}
		return r
	}
	r := g.add(x, g.k8(255))
	z := g.z(r)
	n := g.kb(true)
	s.f = [4]int{z, n, g.n15(r), s.f[3]}
	return r
}

// shift -> value.
func (s *trState) shift(g *trGraph, o string, x int) int {
	c := s.f[3]
	O := g.kb(false)
	b0 := g.bit(x, 0)
	b7 := g.bit(x, 7)
	var r, cy int
	switch o {
	case "rlc":
		r, cy = g.rol(x, 1), b7
	case "rrc":
		r, cy = g.rol(x, 7), b0
	case "rl":
		r, cy = g.rcl(x, c), b7
	case "rr":
		r, cy = g.rcr(x, c), b0
	case "sla":
		r, cy = g.shl(x, 1), b7
	case "sra":
		r, cy = g.sar(x), b0
	case "swap":
		r, cy = g.rol(x, 4), O
	case "srl":
		r, cy = g.shr(x, 1), b0
	default:
		trPanic("unknown shift %s", o)
	}
	s.f = [4]int{g.z(r), O, O, cy}
	return r
}

// spAdd: SP + e, with the flags of the low half.
func (s *trState) spAdd(g *trGraph, e int) int {
	w := s.r[trRSP]
	k := g.k8(e)
	x := g.lo(w)
	O := g.kb(false)
	h := g.hadd(x, k)
	s.f = [4]int{O, O, h, g.cadd(x, k)}
	return g.addk(w, e)
}

// do does an instruction that touches nothing but registers -> false: it does more than that (Stand.rechne).
func (s *trState) do(g *trGraph, op *trOp) bool {
	O, L := g.kb(false), g.kb(true)
	if op.hasHL() {
		return false
	}
	switch o := op.o; o {
	case "nop":
	case "ld":
		s.set(g, op.r, s.get(g, op.r2))
	case "ldi":
		s.set(g, op.r, g.k8(op.n))
	case "ld16":
		p, _ := trPairOf(op.r)
		s.r[p] = g.k16(op.n)
	case "inc16", "dec16":
		p, _ := trPairOf(op.r)
		if o == "inc16" {
			s.r[p] = g.addk(s.r[p], 1)
		} else {
			s.r[p] = g.addk(s.r[p], -1)
		}
	case "addhl":
		p, _ := trPairOf(op.r)
		w, v := s.r[trRHL], s.r[p]
		r := g.addw(w, v)
		s.r[trRHL] = r
		var h, c int
		if w == v {
			h = g.bit(g.hi(w), 3)
			c = g.bit(g.hi(w), 7)
		} else {
			h = g.ltw12(r, v)
			c = g.ltw(r, v)
		}
		s.f = [4]int{s.f[0], O, h, c}
	case "inc", "dec":
		s.set(g, op.r, s.step(g, o, s.get(g, op.r)))
	case "addi", "adci", "subi", "sbci", "andi", "xori", "ori", "cpi":
		s.alu(g, o[:len(o)-1], g.k8(op.n))
	case "rlca", "rrca", "rla", "rra":
		s.r[trRA] = s.shift(g, o[:len(o)-1], s.r[trRA])
		s.f[0] = O
	case "bit":
		s.f = [4]int{g.not(g.bit(s.get(g, op.r), op.n)), O, L, s.f[3]}
	case "res", "set":
		x := s.get(g, op.r)
		if o == "set" {
			x = g.or(x, g.k8(1<<op.n))
		} else {
			x = g.and(x, g.k8(255-1<<op.n))
		}
		s.set(g, op.r, x)
	case "cpl":
		s.r[trRA] = g.xor(s.r[trRA], g.k8(255))
		s.f = [4]int{s.f[0], L, L, s.f[3]}
	case "scf":
		s.f = [4]int{s.f[0], O, O, L}
	case "ccf":
		s.f = [4]int{s.f[0], O, O, g.not(s.f[3])}
	case "addsp":
		s.r[trRSP] = s.spAdd(g, op.n)
	case "ldhlsp":
		s.r[trRHL] = s.spAdd(g, op.n)
	default:
		switch {
		case trIsALU(o):
			s.alu(g, o, s.get(g, op.r))
		case trIsShift(o):
			s.set(g, op.r, s.shift(g, o, s.get(g, op.r)))
		default:
			return false
		}
	}
	return true
}
