package main

// Two more unlicensed carts with a mapper Satoru does not have, made into plain ROMs as sintax.go
// does for the Sintax carts. Both are known by their SHA-1 only.
//
// GGB-81 (Zelda Shi Kong Zhi Zhang): a write to $2001 chooses one of eight bit orders for every
// byte read from $4000-$7FFF, and the game reads one bank in several of them, so no single
// decrypted copy will do. Its 2MB hold 32 banks (mirrored 4 times); the result is a 4MB MBC5 ROM
// whose bank n is the cart's bank n & 31 read in order n >> 5. The game switches banks in one
// routine (at $3E69: ld a,c / ld ($2001),a / ld a,b / ld ($2000),a, c = order, b = bank); it now
// jumps to a trampoline in the free bytes at $01D0 that writes (c << 5) | (b & 31) to $2000.
//
// The 10 in 1 (Shu Ma Bao Long Zhuan Ji): its menu chooses a game through the cart's own
// registers ($7000 base in 32KB steps, $7001 size mask, $7002 mode), from a table of 10 entries
// at $4A52. The result is the 10 games one after another, each as long as its header says (the
// header gets the size from the table: two of them say 2MB and 4MB but hold 1MB), so Satoru's
// selection menu lists them.

import (
	"crypto/sha1"
	"encoding/hex"
)

// the cart's bit orders: bit i of the byte read is bit ggb81Order[mode][i] of the byte stored
var ggb81Order = [8][8]uint{
	{0, 1, 2, 3, 4, 5, 6, 7}, {0, 2, 1, 3, 4, 6, 5, 7}, {0, 6, 5, 3, 4, 2, 1, 7}, {0, 5, 1, 3, 4, 2, 6, 7},
	{0, 5, 2, 3, 4, 1, 6, 7}, {0, 2, 6, 3, 4, 5, 1, 7}, {0, 1, 6, 3, 4, 2, 5, 7}, {0, 2, 5, 3, 4, 6, 1, 7},
}

var ggb81Games = map[string]string{
	"8a047b442b56d92b636043e5b237c163b45f33c5": "Zelda Shi Kong Zhi Zhang (Encrypted) (Unl) (C)",
}

// ggb81Switch: the bank switch at $3E69 (ld a,c / ld ($2001),a / ld a,b / ld ($2000),a /
// ld ($dcf9),a / ld a,b / ld ($d08f),a / ld ($2000),a / ei / ret)
var ggb81Switch = []byte{0x79, 0xEA, 0x01, 0x20, 0xEA, 0xF9, 0xDC, 0x78, 0xEA, 0x8F, 0xD0, 0xEA, 0x00, 0x20, 0xFB, 0xC9}

// ggb81Tramp, at $01D0: ld a,c / ld ($dcf9),a / ld a,b / ld ($d08f),a / push bc / ld a,c /
// and 7 / rrca x3 / ld c,a / xor b / and $1F / xor c / ld ($2000),a / ld a,b / pop bc / ei / ret
var ggb81Tramp = []byte{0x79, 0xEA, 0xF9, 0xDC, 0x78, 0xEA, 0x8F, 0xD0, 0xC5, 0x79, 0xE6, 0x07, 0x0F, 0x0F, 0x0F, 0x4F,
	0xA8, 0xE6, 0x1F, 0xA9, 0xEA, 0x00, 0x20, 0x78, 0xC1, 0xFB, 0xC9}

const ggb81At, ggb81TrampAt = 0x3E69, 0x01D0

func sha1Hex(d []byte) string {
	s := sha1.Sum(d)
	return hex.EncodeToString(s[:])
}

func fixHeaderSum(d []byte) {
	var c byte
	for i := 0x134; i <= 0x14C; i++ {
		c = c - d[i] - 1
	}
	d[0x14D] = c
}

// unGGB81: d as a plain 4MB MBC5 ROM if it is a GGB-81 ROM this version knows; d itself otherwise.
func unGGB81(d []byte) []byte {
	if _, known := ggb81Games[sha1Hex(d)]; !known || len(d) < 32*0x4000 {
		return d
	}
	if string(d[ggb81At:ggb81At+len(ggb81Switch)]) != string(ggb81Switch) {
		return d
	}
	for _, b := range d[ggb81TrampAt : ggb81TrampAt+48] {
		if b != 0 {
			return d
		}
	}
	out := make([]byte, 256*0x4000)
	for mode, order := range ggb81Order {
		var tab [256]byte
		for x := 0; x < 256; x++ {
			for i, o := range order {
				tab[x] |= byte(x>>o&1) << uint(i)
			}
		}
		for b := 0; b < 32; b++ {
			n := mode<<5 | b
			src := d[b*0x4000 : (b+1)*0x4000]
			dst := out[n*0x4000 : (n+1)*0x4000]
			for i, x := range src {
				dst[i] = tab[x]
			}
		}
	}
	copy(out, d[:0x4000])
	copy(out[ggb81TrampAt:], ggb81Tramp)
	copy(out[ggb81At:], []byte{0xC3, ggb81TrampAt & 0xFF, ggb81TrampAt >> 8}) // jp $01D0
	out[0x148] = 7                                                            // 4MB
	fixHeaderSum(out)
	return out
}

type splitCart struct {
	name  string
	table int // the menu's table: per game the mode, the size mask, the base (32KB steps), a spare byte
	games int
}

var splitCarts = map[string]splitCart{
	"37366ff0b3a722da867327c62cae6ad0e51d4a12": {"Shu Ma Bao Long Zhuan Ji 10 in 1 (Unl)", 0x4A52, 10},
}

// splitGames: the games of a multicart this version knows, one after another, each with the size
// its menu gives it in its header; nil for any other ROM.
func splitGames(d []byte) []byte {
	c, known := splitCarts[sha1Hex(d)]
	if !known {
		return nil
	}
	var out []byte
	for i := 0; i < c.games; i++ {
		e := d[c.table+i*4:]
		base, size := int(e[2])*0x8000, (int(^e[1])+1)*0x8000
		if base+size > len(d) {
			return nil
		}
		g := append([]byte(nil), d[base:base+size]...)
		code := byte(0)
		for 0x8000<<code < size {
			code++
		}
		if 0x8000<<code != size || !hasLogo(g, 0x104) {
			return nil
		}
		g[0x148] = code
		fixHeaderSum(g)
		out = append(out, g...)
	}
	return out
}
