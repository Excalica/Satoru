// The DJW packing of xdelta patches (xdelta3 -S djw): the sections of a window Huffman-coded,
// with up to 8 code tables that take turns by sector, the code lengths themselves coded
// move-to-front with runs.
//
// This file is a translation into Go of the decoder in xdelta3-djw.h of xdelta 3.0.11:
//
//	xdelta 3 - delta compression tools and library
//	Copyright (C) 2002, 2006, 2007.  Joshua P. MacDonald
//
//	This program is free software; you can redistribute it and/or modify
//	it under the terms of the GNU General Public License as published by
//	the Free Software Foundation; either version 2 of the License, or
//	(at your option) any later version.
//
// (Later versions of xdelta are under the Apache License 2.0; this follows 3.0.11.)
package main

const (
	djwMaxCodeLen = 20                // the longest code of a byte
	djwCodes      = djwMaxCodeLen + 2 // the code lengths' alphabet: two run codes, lengths 1 to 20
	djwMaxCLCLen  = 15                // the longest code of a code length
	djwMaxGroups  = 8
	djwMaxSelLen  = 7 // the longest code of a group selector
)

// djwLengths: the order code lengths start in for move-to-front: 0, the usual ones, the others.
var djwLengths = [djwCodes - 1]byte{0, 4, 5, 6, 7, 8, 9, 10, 3, 11, 2, 12, 13, 1, 14, 15, 16, 17, 18, 19, 20}

// djwBits: a section's bits, each byte from its lowest bit up.
type djwBits struct {
	d    []byte
	cur  byte
	mask int // the bit of cur that is next; 0x100: a new byte
}

func (b *djwBits) bit() int {
	if b.mask == 0x100 {
		b.cur, b.d, b.mask = b.d[0], b.d[1:], 1
	}
	r := 0
	if int(b.cur)&b.mask != 0 {
		r = 1
	}
	b.mask <<= 1
	return r
}

func (b *djwBits) bits(n int) int {
	v := 0
	for ; n > 0; n-- {
		v = v<<1 | b.bit()
	}
	return v
}

// djwCode: a canonical prefix code, for decoding.
type djwCode struct {
	inorder     []byte // the symbols in the order of their codes
	base, limit [djwCodes + 1]int
	min, max    int // the shortest and the longest code
}

// djwBuild: the code whose symbols have the lengths clen (0: not in it), none over longest.
func djwBuild(clen []byte, longest int) *djwCode {
	c := &djwCode{inorder: make([]byte, len(clen))}
	var count, tmp [djwCodes + 1]int
	for _, l := range clen {
		if int(l) > longest {
			panic("code length")
		}
		count[l]++
	}
	for c.min = 1; c.min <= longest && count[c.min] == 0; c.min++ {
	}
	for c.max = longest; c.max > 0 && count[c.max] == 0; c.max-- {
	}
	if c.min > c.max {
		panic("empty code")
	}
	c.limit[c.min] = count[c.min] - 1
	for i := c.min + 1; i <= c.max; i++ {
		last := (c.limit[i-1] + 1) << 1
		tmp[i] = tmp[i-1] + count[i-1]
		c.limit[i] = last + count[i] - 1
		c.base[i] = last - tmp[i]
	}
	for i, l := range clen {
		if l != 0 {
			c.inorder[tmp[l]] = byte(i)
			tmp[l]++
		}
	}
	return c
}

// symbol: the next symbol of code c.
func (b *djwBits) symbol(c *djwCode) int {
	code, n := 0, 0
	for {
		if n == c.max {
			panic("code")
		}
		n++
		code = code<<1 | b.bit()
		if n >= c.min && code <= c.limit[n] {
			break
		}
	}
	if at := code - c.base[n]; at >= 0 && at < len(c.inorder) {
		return int(c.inorder[at])
	}
	panic("code")
}

// runs fills values with symbols coded move-to-front (order: the symbols, most recent first)
// with runs of the most recent one written as a number in the two run codes. With skip, a value
// is 0 without being coded where the one skip places before it is 0 (code lengths of the second
// and later groups: a byte the first group has no code for has none in the others).
func (b *djwBits) runs(c *djwCode, order []byte, values []byte, skip int) {
	rep, s := 0, 0
	for n := 0; n < len(values); {
		if skip != 0 && n >= skip && values[n-skip] == 0 {
			values[n] = 0
			n++
			continue
		}
		if rep != 0 {
			values[n] = order[0]
			n++
			rep--
			continue
		}
		m := b.symbol(c)
		if m <= 1 { // a run: its length's next digit
			rep = (m + 1) << s
			s++
			continue
		}
		m-- // the place in the order, which it moves to the front from
		s = 0
		sym := order[m]
		copy(order[1:m+1], order[:m])
		order[0] = sym
		values[n] = sym
		n++
	}
	if rep != 0 {
		panic("run")
	}
}

// djw unpacks one section of a window. Unlike LZMA nothing carries over from section to section.
type djw struct{}

func (djw) section(d []byte) []byte {
	s := &vcStream{d}
	size := s.number()
	if size == 0 || size > maxPatched {
		panic("size")
	}
	b := &djwBits{d: s.d, mask: 0x100}
	groups := b.bits(3) + 1
	sector := size
	if groups > 1 {
		sector = (b.bits(5) + 1) * 5
	}
	sectors := 1 + (size-1)/sector

	// the code the code lengths are in, then the code lengths of every group's code
	var clclen [djwCodes]byte
	for i, n := 0, b.bits(4)+7; i < n; i++ {
		clclen[i] = byte(b.bits(4))
	}
	lengths := djwLengths
	clen := make([]byte, 256*groups)
	b.runs(djwBuild(clclen[:], djwMaxCLCLen), lengths[:], clen, 256)
	var codes [djwMaxGroups]*djwCode
	for g := 0; g < groups; g++ {
		codes[g] = djwBuild(clen[g*256:(g+1)*256], djwMaxCodeLen)
	}

	// which group each sector is in
	sel := make([]byte, sectors)
	if groups > 1 {
		selLen := make([]byte, groups+1)
		order := make([]byte, groups+1)
		for i := range selLen {
			selLen[i], order[i] = byte(b.bits(3)), byte(i)
		}
		b.runs(djwBuild(selLen, djwMaxSelLen), order, sel, 0)
	}

	out := make([]byte, 0, size)
	for _, g := range sel {
		if int(g) >= groups {
			panic("group")
		}
		for n := min(sector, size-len(out)); n > 0; n-- {
			out = append(out, byte(b.symbol(codes[g])))
		}
	}
	return out
}
