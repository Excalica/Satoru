package main

import (
	"bytes"
	"encoding/binary"
)

// Carts without the Nintendo logo at 0x104 that Satoru runs all the same (main.c gb_header): Sachen's, with the logo
// scrambled (also at 0x184) or a logo of their own; Rocket Games' (ATV Racing, Race Time), with their own data in its place;
// and a La Sa Ma Chuan Qi (Story of Lasama) whose logo is at 0x84.

func word(d []byte, at int) uint32 { // as Satoru reads it; behind the end of the ROM nothing
	if at < 0 || at+4 > len(d) {
		return 0
	}
	return binary.LittleEndian.Uint32(d[at:])
}

func byteAt(d []byte, at int) byte {
	if at < 0 || at >= len(d) {
		return 0
	}
	return d[at]
}

func sachenHeader(d []byte) bool {
	if hasLogo(d, 0x104) {
		return false
	}
	return byteAt(d, 0x104) == 0xCE && byteAt(d, 0x144) == 0xED && byteAt(d, 0x114) == 0x66 ||
		byteAt(d, 0x184) == 0xCE && byteAt(d, 0x1C4) == 0xED && byteAt(d, 0x194) == 0x66 ||
		word(d, 0x104) == 0x00C0E77C
}

func rocketHeader(d []byte) bool {
	t := byteAt(d, 0x147)
	return word(d, 0x104) == 0x1EF12311 && word(d, 0x108) == 0x00F02201 && (t == 0x97 || t == 0x99)
}

func lowLogoHeader(d []byte) bool {
	return !hasLogo(d, 0x104) && hasLogo(d, 0x84) && word(d, 0xB4) == word(d, 0x134) && byteAt(d, 0x147) <= 3
}

// otherHeader: one of them
func otherHeader(d []byte) bool { return sachenHeader(d) || rocketHeader(d) || lowLogoHeader(d) }

// romSize: how far Satoru takes the ROM at the start of d, the finished file from there on (main.c gb_rom_size): the next game
// of its list is looked for there. The header says it, but for the carts of oddSize and Sachen's: those go up to the header
// of the next game.
func romSize(d []byte) int {
	next := func(s int) []byte { // what is s bytes on, behind a copier's header
		if s >= len(d) {
			return nil
		}
		n := d[s:]
		if !hasLogo(n, 0x104) && hasLogo(n, 0x304) {
			n = n[512:]
		}
		return n
	}
	const most = 0x400000
	title := func(n []byte) []byte { return n[0x134:min(len(n), 0x134+0x1A)] }
	switch {
	case len(d) < 0x150:
		return most
	case byteAt(d, 0x148) == 6 && bytes.HasPrefix(d[0x134:], []byte("N STONE AGE SC")) &&
		len(d) >= 0x200150 && bytes.HasPrefix(d[0x200134:], []byte("N STONE AGE R1")):
		return most
	case rocketHeader(d):
		return 0x8000 << d[0x148]
	case sachenHeader(d):
		for s := 0x8000; s < most; s <<= 1 {
			if s >= 0x100000 && (s >= len(d) || !sachenHeader(d[s:])) { // past 1MB only while its scrambled banks go on
				return s
			}
			if n := next(s); hasLogo(n, 0x104) && headerSum(n, 0) {
				if e := 0x8000 << (n[0x148] & 7); e >= len(n) || !sachenHeader(n[e:]) { // (a game inside the cart is not the next one)
					return s
				}
			}
		}
		return most
	case oddSize(d) || d[0x147] == 0 && d[0x148] != 0:
		for s := 0x8000; s < most; s += 0x8000 {
			if n := next(s); hasLogo(n, 0x104) && headerSum(n, 0) && !bytes.Equal(title(n), title(d)) {
				return s
			}
		}
		return most
	}
	return 0x8000 << d[0x148]
}
