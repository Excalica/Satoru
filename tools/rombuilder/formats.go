// The patch formats besides IPS, BPS and UPS (patch.go): xdelta (VCDIFF), BDF (bsdiff), APS for
// the GBA and for the N64, RUP, PPF and Paper Mario Star Rod mods. They are read as RomPatcher.js
// reads them (https://github.com/marcrobledo/RomPatcher.js, MIT license), which served as the
// description of the formats; where a format carries checksums they are checked here always.
package main

import (
	"bytes"
	"compress/bzip2"
	"crypto/md5"
	"encoding/binary"
	"hash/adler32"
	"hash/crc32"
	"io"
)

// maxPatched: the longest result any patch may ask for, whatever limit is set; each format has a
// standard limit of its own below it (formats, in patch.go).
const maxPatched = 4 << 30

// errUnsupported: an xdelta patch packed in a way this program does not read.
var errUnsupported = errUnsupportedT{}

type errUnsupportedT struct{}

func (errUnsupportedT) Error() string { return "the patch is packed in a way that is not supported" }

// damaged turns a read past the end of a patch (or of what it unpacks to) into errPatchDamaged:
// the parsers below index without asking first.
func damaged(err *error) {
	if recover() != nil {
		*err = errPatchDamaged
	}
}

// sized: rom as n bytes, cut or filled with zeros.
func sized(rom []byte, n int) []byte {
	out := make([]byte, n)
	copy(out, rom)
	return out
}

var be = binary.BigEndian

// --- APS (GBA): "APS1", the two sizes, then blocks of 64KB: where, a CRC16 of the block before
// and after, and the bytes to XOR it with.

func crc16(d []byte) uint16 { // CCITT-FALSE
	crc := uint16(0xFFFF)
	for _, b := range d {
		crc ^= uint16(b) << 8
		for i := 0; i < 8; i++ {
			if crc&0x8000 != 0 {
				crc = crc<<1 ^ 0x1021
			} else {
				crc <<= 1
			}
		}
	}
	return crc
}

func applyAPSGBA(rom, patch []byte, limit int) (out []byte, err error) {
	defer damaged(&err)
	const block, record = 0x10000, 4 + 2 + 2 + 0x10000
	if len(patch) < 12+record || (len(patch)-12)%record != 0 {
		return nil, errPatchDamaged
	}
	srcSize, dstSize := int(le.Uint32(patch[4:])), int(le.Uint32(patch[8:]))
	if dstSize > limit {
		return nil, errPatchTooBig
	}
	if srcSize != len(rom) {
		return nil, errWrongROM
	}
	// Blocks that reach past the end are XORed with zeros there; their checksums are over what a
	// file holds, which tools take differently, so only whole blocks are checked.
	wrong, applied := false, true
	for p := patch[12:]; len(p) > 0; p = p[record:] {
		if at := int(le.Uint32(p)); at+block <= len(rom) {
			sum := crc16(rom[at : at+block])
			wrong = wrong || sum != le.Uint16(p[4:])
			applied = applied && sum == le.Uint16(p[6:])
		} else {
			applied = false
		}
	}
	if wrong && applied {
		return nil, errApplied
	}
	if wrong {
		return nil, errWrongROM
	}
	src := sized(rom, max(len(rom), dstSize)+block)
	out = sized(rom, dstSize+block)
	for p := patch[12:]; len(p) > 0; p = p[record:] {
		at := int(le.Uint32(p))
		for i, x := range p[8:record] {
			out[at+i] = src[at+i] ^ x
		}
		if at+block <= dstSize && crc16(out[at:at+block]) != le.Uint16(p[6:]) {
			return nil, errPatchDamaged
		}
	}
	return out[:dstSize], nil
}

// --- APS (N64): "APS10", a description, for an N64 ROM its cart id and checksum, the result's
// size, then records: where, how many bytes, the bytes (0 bytes: one byte and how often).

func applyAPSN64(rom, patch []byte, limit int) (out []byte, err error) {
	defer damaged(&err)
	p := patch[5:]
	n64 := p[0] == 1
	p = p[2+50:]
	if n64 {
		if len(rom) < 0x40 || !bytes.Equal(rom[0x3C:0x3F], p[1:4]) || !bytes.Equal(rom[0x10:0x18], p[4:12]) {
			return nil, errWrongROM
		}
		p = p[1+3+8+5:]
	}
	size := int(le.Uint32(p))
	if size > limit {
		return nil, errPatchTooBig
	}
	out = sized(rom, size)
	for p = p[4:]; len(p) > 0; {
		at, n := int(le.Uint32(p)), int(p[4])
		if n == 0 {
			copy(out[at:at+int(p[6])], bytes.Repeat(p[5:6], int(p[6])))
			p = p[7:]
		} else {
			copy(out[at:at+n], p[5:5+n])
			p = p[5+n:]
		}
	}
	return out, nil
}

// --- PPF (1 to 3): "PPF", the version, a description, in 2 and 3 optionally 1024 bytes of the
// image to tell it by, then records: where (64 bits in version 3), how many bytes, the bytes, and
// in version 3 optionally the bytes they replace.

func applyPPF(rom, patch []byte, limit int) (out []byte, err error) {
	defer damaged(&err)
	version := int(patch[5]) + 1
	if string(patch[3:5]) != []string{"", "10", "20", "30"}[version] {
		return nil, errPatchDamaged
	}
	p := patch[6+50:]
	var check []byte
	undo, checkAt := false, 0x9320
	switch version {
	case 2:
		check, p = p[4:4+1024], p[4+1024:]
	case 3:
		if p[0] == 1 { // a GI image (PrimoDVD): the block lies elsewhere
			checkAt = 0x80A0
		}
		undo = p[2] != 0
		if p[1] != 0 {
			check, p = p[4:4+1024], p[4+1024:]
		} else {
			p = p[4:]
		}
	}
	type record struct {
		at   int
		data []byte
	}
	var records []record
	size, applied := len(rom), true
	for len(p) > 0 && !bytes.HasPrefix(p, []byte("@BEG")) { // @BEGIN_FILE_ID.DIZ: a text at the end
		var at uint64
		if version == 3 {
			at, p = le.Uint64(p), p[8:]
		} else {
			at, p = uint64(le.Uint32(p)), p[4:]
		}
		n := int(p[0])
		if at+uint64(n) > uint64(limit) {
			return nil, errPatchTooBig
		}
		r := record{int(at), p[1 : 1+n]}
		p = p[1+n:]
		if undo {
			p = p[n:]
		}
		records = append(records, r)
		size = max(size, r.at+n)
		applied = applied && r.at+n <= len(rom) && bytes.Equal(rom[r.at:r.at+n], r.data)
	}
	if len(records) == 0 {
		return nil, errPatchDamaged
	}
	if applied {
		return nil, errApplied
	}
	if check != nil && len(rom) >= checkAt+1024 && !bytes.Equal(rom[checkAt:checkAt+1024], check) {
		return nil, errWrongROM
	}
	out = sized(rom, size)
	for _, r := range records {
		copy(out[r.at:], r.data)
	}
	return out, nil
}

// --- Paper Mario Star Rod mod: "PMSR", how many records, then where, how many bytes, the bytes,
// all big-endian. They are made for one ROM: Paper Mario (USA) 1.0.

func applyPMSR(rom, patch []byte, limit int) (out []byte, err error) {
	defer damaged(&err)
	const paperMario, paperMarioSum = 41943040, 0xA7F5CD7E
	if len(rom) != paperMario || crc32.ChecksumIEEE(rom) != paperMarioSum {
		return nil, errWrongROM
	}
	out = append([]byte(nil), rom...)
	p := patch[8:]
	for n := be.Uint32(patch[4:]); n > 0; n-- {
		at, size := int(be.Uint32(p)), int(be.Uint32(p[4:]))
		if at+size > limit {
			return nil, errPatchTooBig
		}
		if at+size > len(out) {
			out = append(out, make([]byte, at+size-len(out))...)
		}
		copy(out[at:], p[8:8+size])
		p = p[8+size:]
	}
	return out, nil
}

// --- RUP (NINJA 2): "NINJA2", 2KB of texts, then per file it can patch: its sizes and MD5 sums
// before and after, what is beyond the shorter of the two, and records to XOR with.

func applyRUP(rom, patch []byte, limit int) (out []byte, err error) {
	defer damaged(&err)
	p := patch[0x800:]
	number := func() int {
		n := 0
		for i := 0; i < int(p[0]); i++ {
			n |= int(p[1+i]) << (8 * i)
		}
		p = p[1+int(p[0]):]
		return n
	}
	sum := md5.Sum(rom)
	found, applied := false, false
	var target, over []byte // of the file found: its MD5 afterwards, and what it has beyond the source
	for {
		switch p[0] {
		case 0: // the end
			if found {
				for i, b := range over {
					out[len(rom)+i] = b ^ 0xFF
				}
			}
			switch {
			case found && md5.Sum(out) != [16]byte(target):
				return nil, errPatchDamaged
			case found:
				return out, nil // checked just above
			case applied:
				return nil, errApplied
			}
			return nil, errWrongROM
		case 1: // a file
			if found { // the one for this ROM is done
				p = []byte{0}
				continue
			}
			p = p[1:]
			p = p[number():] // its name
			p = p[1:]        // the kind of ROM
			srcSize, dstSize := number(), number()
			if dstSize > limit {
				return nil, errPatchTooBig
			}
			from, to := [16]byte(p[:16]), p[16:32]
			p = p[32:]
			var mode byte
			var beyond []byte
			if srcSize != dstSize {
				mode = p[0] // 'A': the result is longer; 'M': shorter (the bytes are for undoing)
				p = p[1:]
				n := number()
				beyond, p = p[:n], p[n:]
			}
			applied = applied || sum == [16]byte(to)
			if found = sum == from && len(rom) == srcSize; found {
				out, target = sized(rom, dstSize), to
				if mode == 'A' {
					over = beyond
				}
			}
		case 2: // bytes to XOR
			p = p[1:]
			at := number()
			n := number()
			if found {
				for i, x := range p[:n] {
					if at+i < len(rom) {
						x ^= rom[at+i]
					}
					if at+i < len(out) {
						out[at+i] = x
					}
				}
			}
			p = p[n:]
		default:
			return nil, errPatchDamaged
		}
	}
}

// --- BDF (bsdiff): "BSDIFF40", three lengths, then three bzip2 streams: triples of numbers
// (bytes to add to the source's, bytes to take as they are, how far to move in the source), the
// bytes to add, the bytes to take. It has no checksum: on another ROM it makes something else.

func applyBDF(rom, patch []byte, limit int) (out []byte, err error) {
	defer damaged(&err)
	ctrlLen, diffLen, size := int(le.Uint64(patch[8:])), int(le.Uint64(patch[16:])), le.Uint64(patch[24:])
	if size > uint64(limit) {
		return nil, errPatchTooBig
	}
	p := patch[32:]
	unpack := func(d []byte) []byte {
		u, e := io.ReadAll(bzip2.NewReader(bytes.NewReader(d)))
		if e != nil {
			panic(e)
		}
		return u
	}
	ctrl, diff, extra := unpack(p[:ctrlLen]), unpack(p[ctrlLen:ctrlLen+diffLen]), unpack(p[ctrlLen+diffLen:])
	signed := func(d []byte) int { // sign and magnitude
		n := le.Uint64(d)
		if n>>63 != 0 {
			return -int(n &^ (1 << 63))
		}
		return int(n)
	}
	out = make([]byte, 0, size)
	at := 0
	for ; len(ctrl) > 0; ctrl = ctrl[24:] {
		add, take, move := signed(ctrl), signed(ctrl[8:]), signed(ctrl[16:])
		if add < 0 || take < 0 || len(out)+add+take > int(size) {
			return nil, errPatchDamaged
		}
		for i, b := range diff[:add] {
			if j := at + i; j >= 0 && j < len(rom) {
				b += rom[j]
			}
			out = append(out, b)
		}
		diff = diff[add:]
		out = append(out, extra[:take]...)
		extra = extra[take:]
		at += add + move
	}
	if len(out) != int(size) {
		return nil, errPatchDamaged
	}
	return out, nil
}

// --- xdelta (VCDIFF, RFC 3284, with xdelta3's additions: a checksum per window, and the
// sections of a window packed a second time: by default with LZMA, or with DJW, djw.go)

// vcStream: one section of a window.
type vcStream struct{ d []byte }

func (s *vcStream) byte() byte { b := s.d[0]; s.d = s.d[1:]; return b }
func (s *vcStream) number() int {
	n := 0
	for {
		b := s.byte()
		n = n<<7 | int(b&0x7F)
		if b&0x80 == 0 {
			return n
		}
		if n > maxPatched {
			panic("number")
		}
	}
}
func (s *vcStream) take(n int) []byte { d := s.d[:n]; s.d = s.d[n:]; return d }

type vcInst struct{ kind, size, mode int }

const vcNoop, vcAdd, vcRun, vcCopy = 0, 1, 2, 3

// vcTable: the default code table: what each instruction byte stands for, one or two instructions.
var vcTable = func() (t [256][2]vcInst) {
	n := 0
	put := func(a, b vcInst) { t[n] = [2]vcInst{a, b}; n++ }
	put(vcInst{vcRun, 0, 0}, vcInst{})
	for size := 0; size < 18; size++ {
		put(vcInst{vcAdd, size, 0}, vcInst{})
	}
	for mode := 0; mode < 9; mode++ {
		put(vcInst{vcCopy, 0, mode}, vcInst{})
		for size := 4; size < 19; size++ {
			put(vcInst{vcCopy, size, mode}, vcInst{})
		}
	}
	for mode := 0; mode < 6; mode++ {
		for add := 1; add < 5; add++ {
			for size := 4; size < 7; size++ {
				put(vcInst{vcAdd, add, 0}, vcInst{vcCopy, size, mode})
			}
		}
	}
	for mode := 6; mode < 9; mode++ {
		for add := 1; add < 5; add++ {
			put(vcInst{vcAdd, add, 0}, vcInst{vcCopy, 4, mode})
		}
	}
	for mode := 0; mode < 9; mode++ {
		put(vcInst{vcCopy, 4, mode}, vcInst{vcAdd, 1, 0})
	}
	return t
}()

func applyVCDIFF(rom, patch []byte, limit int) (out []byte, err error) {
	defer damaged(&err)
	p := &vcStream{patch[4:]}
	header := p.byte()
	var packed [3]interface{ section([]byte) []byte } // what unpacks each kind of section, if packed
	if header&1 != 0 {
		switch p.byte() {
		case 1: // DJW (djw.go)
			packed[0], packed[1], packed[2] = djw{}, djw{}, djw{}
		case 2: // LZMA: a stream per kind of section, running through all windows
			packed[0], packed[1], packed[2] = new(lzma), new(lzma), new(lzma)
		default: // 16: FGK
			return nil, errUnsupported
		}
	}
	if header&2 != 0 && p.number() != 0 { // its own code table
		return nil, errUnsupported
	}
	if header&4 != 0 { // a text of the program that made it
		p.take(p.number())
	}
	for len(p.d) > 0 {
		win := p.byte()
		srcLen, srcAt := 0, 0
		if win&3 != 0 {
			srcLen, srcAt = p.number(), p.number()
		}
		p.number() // the length of what follows
		size := p.number()
		if len(out)+size > limit {
			return nil, errPatchTooBig
		}
		comp := p.byte()
		lens := [3]int{p.number(), p.number(), p.number()} // data, instructions, addresses
		var sum uint32
		if win&4 != 0 {
			sum = be.Uint32(p.take(4))
		}
		var sect [3]*vcStream
		for i := range sect {
			d := p.take(lens[i])
			if comp&(1<<i) != 0 {
				if packed[i] == nil {
					return nil, errPatchDamaged
				}
				d = packed[i].section(d)
			}
			sect[i] = &vcStream{d}
		}
		data, inst, addr := sect[0], sect[1], sect[2]

		// where copies come from: the source segment, then the window itself
		var segment []byte
		switch {
		case win&1 != 0:
			if srcAt+srcLen > len(rom) {
				return nil, errWrongROM
			}
			segment = rom[srcAt : srcAt+srcLen]
		case win&2 != 0:
			segment = out[srcAt : srcAt+srcLen]
		}
		start := len(out)
		var near [4]int
		var same [3 * 256]int
		next := 0
		for len(inst.d) > 0 {
			for _, in := range vcTable[inst.byte()] {
				n := in.size
				if in.kind != vcNoop && n == 0 {
					n = inst.number()
				}
				if len(out)-start+n > size {
					return nil, errPatchDamaged
				}
				switch in.kind {
				case vcAdd:
					out = append(out, data.take(n)...)
				case vcRun:
					out = append(out, bytes.Repeat(data.take(1), n)...)
				case vcCopy:
					here := srcLen + len(out) - start
					var a int
					switch m := in.mode; {
					case m == 0:
						a = addr.number()
					case m == 1:
						a = here - addr.number()
					case m < 6:
						a = near[m-2] + addr.number()
					default:
						a = same[(m-6)*256+int(addr.byte())]
					}
					near[next] = a
					next = (next + 1) % 4
					same[a%len(same)] = a
					if a < 0 || a >= here {
						return nil, errPatchDamaged
					}
					for ; n > 0 && a < srcLen; n-- {
						out = append(out, segment[a])
						a++
					}
					for a -= srcLen; n > 0; n-- { // may run into what it writes
						out = append(out, out[start+a])
						a++
					}
				}
			}
		}
		if len(out)-start != size {
			return nil, errPatchDamaged
		}
		if win&4 != 0 && adler32.Checksum(out[start:]) != sum {
			return nil, errWrongROM // the patch is whole as far as can be told: the source was another
		}
	}
	return out, nil
}

// lzma: one of xdelta3's packed section streams: an xz stream (its header only before the first
// section) whose LZMA2 chunks continue from section to section, each section preceded by its
// unpacked length. The decoder is the LZMA SDK's (public domain), as its specification gives it.
type lzma struct {
	started    bool
	hist       []byte // all that was unpacked: later chunks copy from it
	dictStart  int
	lc, lp, pb uint
	state      int
	rep        [4]int

	lit                     []uint16
	isMatch, isRep0Long     [12 << 4]uint16
	isRep, isG0, isG1, isG2 [12]uint16
	posSlot                 [4 << 6]uint16
	posSpecial              [115]uint16
	align                   [16]uint16
	lenProbs, repLenProbs   [2 + 2*16*8 + 256]uint16
	in                      []byte
	rng, code               uint32
}

func (z *lzma) props(b byte) {
	z.lc, z.lp, z.pb = uint(b%9), uint(b/9%5), uint(b/45)
	if z.pb > 4 || z.lc+z.lp > 4 {
		panic("props")
	}
	z.lit = make([]uint16, 0x300<<(z.lc+z.lp))
}

func (z *lzma) reset() {
	z.state, z.rep = 0, [4]int{}
	for _, p := range [][]uint16{z.lit, z.isMatch[:], z.isRep0Long[:], z.isRep[:], z.isG0[:], z.isG1[:], z.isG2[:],
		z.posSlot[:], z.posSpecial[:], z.align[:], z.lenProbs[:], z.repLenProbs[:]} {
		for i := range p {
			p[i] = 1024
		}
	}
}

func pick(c bool, a, b int) int {
	if c {
		return a
	}
	return b
}

func (z *lzma) normalize() {
	if z.rng < 1<<24 {
		z.rng <<= 8
		z.code = z.code<<8 | uint32(z.in[0])
		z.in = z.in[1:]
	}
}

func (z *lzma) bit(p *uint16) int {
	z.normalize()
	bound := z.rng >> 11 * uint32(*p)
	if z.code < bound {
		z.rng = bound
		*p += (2048 - *p) >> 5
		return 0
	}
	z.rng -= bound
	z.code -= bound
	*p -= *p >> 5
	return 1
}

func (z *lzma) direct(n int) int {
	r := 0
	for ; n > 0; n-- {
		z.normalize()
		z.rng >>= 1
		r <<= 1
		if z.code >= z.rng {
			z.code -= z.rng
			r |= 1
		}
	}
	return r
}

func (z *lzma) tree(p []uint16, n int) int {
	m := 1
	for i := 0; i < n; i++ {
		m = m<<1 | z.bit(&p[m])
	}
	return m - 1<<n
}

func (z *lzma) reverse(p []uint16, n int) int {
	m, sym := 1, 0
	for i := 0; i < n; i++ {
		b := z.bit(&p[m])
		m = m<<1 | b
		sym |= b << i
	}
	return sym
}

func (z *lzma) length(p []uint16, posState int) int {
	if z.bit(&p[0]) == 0 {
		return z.tree(p[2+posState*8:], 3)
	}
	if z.bit(&p[1]) == 0 {
		return 8 + z.tree(p[2+16*8+posState*8:], 3)
	}
	return 16 + z.tree(p[2+2*16*8:], 8)
}

func (z *lzma) distance(length int) int {
	slot := z.tree(z.posSlot[min(length, 3)*64:], 6)
	if slot < 4 {
		return slot
	}
	bits := slot>>1 - 1
	dist := (2 | slot&1) << bits
	if slot < 14 {
		return dist + z.reverse(z.posSpecial[dist-slot:], bits)
	}
	return dist + z.direct(bits-4)<<4 + z.reverse(z.align[:], 4)
}

// chunk unpacks n bytes of an LZMA chunk onto hist.
func (z *lzma) chunk(in []byte, n int) {
	if in[0] != 0 {
		panic("range coder")
	}
	z.in, z.rng, z.code = in[5:], 0xFFFFFFFF, be.Uint32(in[1:])
	limit := len(z.hist) + n
	for len(z.hist) < limit {
		pos := len(z.hist) - z.dictStart
		posState := pos & (1<<z.pb - 1)
		if z.bit(&z.isMatch[z.state<<4+posState]) == 0 { // a literal
			prev := 0
			if pos > 0 {
				prev = int(z.hist[len(z.hist)-1])
			}
			p := z.lit[0x300*((pos&(1<<z.lp-1))<<z.lc+prev>>(8-z.lc)):]
			sym := 1
			if z.state >= 7 {
				match := int(z.hist[len(z.hist)-z.rep[0]-1])
				for sym < 0x100 {
					mb := match >> 7 & 1
					match <<= 1
					b := z.bit(&p[(1+mb)<<8+sym])
					sym = sym<<1 | b
					if mb != b {
						break
					}
				}
			}
			for sym < 0x100 {
				sym = sym<<1 | z.bit(&p[sym])
			}
			z.hist = append(z.hist, byte(sym))
			switch {
			case z.state < 4:
				z.state = 0
			case z.state < 10:
				z.state -= 3
			default:
				z.state -= 6
			}
			continue
		}
		var n int
		if z.bit(&z.isRep[z.state]) == 0 { // a match
			z.rep[3], z.rep[2], z.rep[1] = z.rep[2], z.rep[1], z.rep[0]
			n = z.length(z.lenProbs[:], posState)
			z.state = pick(z.state < 7, 7, 10)
			z.rep[0] = z.distance(n)
		} else { // a match at one of the last four distances
			if pos == 0 {
				panic("rep")
			}
			if z.bit(&z.isG0[z.state]) == 0 {
				if z.bit(&z.isRep0Long[z.state<<4+posState]) == 0 { // one byte
					if z.rep[0] >= pos {
						panic("distance")
					}
					z.hist = append(z.hist, z.hist[len(z.hist)-z.rep[0]-1])
					z.state = pick(z.state < 7, 9, 11)
					continue
				}
			} else {
				var d int
				if z.bit(&z.isG1[z.state]) == 0 {
					d = z.rep[1]
				} else {
					if z.bit(&z.isG2[z.state]) == 0 {
						d = z.rep[2]
					} else {
						d, z.rep[3] = z.rep[3], z.rep[2]
					}
					z.rep[2] = z.rep[1]
				}
				z.rep[1], z.rep[0] = z.rep[0], d
			}
			n = z.length(z.repLenProbs[:], posState)
			z.state = pick(z.state < 7, 8, 11)
		}
		n += 2
		if z.rep[0] >= pos || len(z.hist)+n > limit {
			panic("distance")
		}
		for ; n > 0; n-- {
			z.hist = append(z.hist, z.hist[len(z.hist)-z.rep[0]-1])
		}
	}
}

// section unpacks one section of a window.
func (z *lzma) section(d []byte) []byte {
	s := &vcStream{d}
	size := s.number()
	if size == 0 || size > maxPatched {
		panic("size")
	}
	d = s.d
	if !z.started { // the xz stream's header and its block's
		if !bytes.HasPrefix(d, []byte{0xFD, '7', 'z', 'X', 'Z', 0}) {
			panic("xz")
		}
		d = d[12:]
		d = d[(int(d[0])+1)*4:]
		z.started = true
		z.props(0x5D)
		z.reset()
	}
	start := len(z.hist)
	for len(z.hist) < start+size {
		c := d[0]
		switch {
		case c == 1 || c == 2: // bytes as they are
			if c == 1 {
				z.dictStart = len(z.hist)
			}
			n := int(be.Uint16(d[1:])) + 1
			if len(z.hist)+n > start+size {
				panic("chunk")
			}
			z.hist = append(z.hist, d[3:3+n]...)
			d = d[3+n:]
		case c >= 0x80:
			n := int(c&0x1F)<<16 | int(be.Uint16(d[1:])) + 1
			packed := int(be.Uint16(d[3:])) + 1
			d = d[5:]
			mode := c >> 5 & 3
			if mode == 3 {
				z.dictStart = len(z.hist)
			}
			if mode >= 2 {
				z.props(d[0])
				d = d[1:]
			}
			if mode >= 1 {
				z.reset()
			}
			if len(z.hist)+n > start+size {
				panic("chunk")
			}
			z.chunk(d[:packed], n)
			d = d[packed:]
		default:
			panic("chunk")
		}
	}
	return z.hist[start : start+size : start+size]
}
