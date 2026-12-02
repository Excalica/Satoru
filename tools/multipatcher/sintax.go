package main

// Sintax carts: an MBC5 whose bank number is reordered bit by bit (a mode chosen by a write to
// $5x1x) and whose switchable bank reads come XORed with one of four values (set at $7x2x-$7x5x,
// chosen by the bank number's low two bits), as mGBA's GB_UNL_SINTAX describes them. Satoru has no
// such mapper: reading every byte of the bank through an XOR would slow down all games. The games
// set the mode and the XOR values once, so the patcher turns them into a plain MBC5 ROM instead:
// bank L of the result is the cart's bank reorder(L) XOR value[L & 3], for every bank number the
// game can write (0-255), and the header says 4MB. The result is what the "(Cracked)" dumps hold.
//
// A Sintax ROM is known by its .gbx footer (64 bytes behind the ROM: the mapper "SNTX" first,
// "GBX!" last) or, as a plain dump, by its SHA-1. The mode and the XOR values come from the table:
// the game's code writes them, partly from its encrypted banks, so the file alone does not tell.

import (
	"crypto/sha1"
	"encoding/hex"
	"errors"
)

type sintaxGame struct {
	name string
	mode int
	xor  [4]byte
}

// The games' own values: what their start code writes (mode $x5, $E6 for value 0 and the rest),
// and $75 for value 2, which Super Sonik II writes later and which both games' cracked dumps show.
var sintaxGames = map[string]sintaxGame{
	"006df0ddb10c5970002134da4d75ccc466e95edd": {"Chaoji Yinsu Xiaozi II - Super Sonik II (Unl)", 5, [4]byte{0xE6, 0x00, 0x75, 0x00}},
	"3fc2533f71cea3aec6310f5f7c33fa7eac427b99": {"Shengui Diguo Zhi Emo Cheng (Unl)", 5, [4]byte{0xE6, 0x9E, 0x75, 0x67}},
}

// The bit orders of the modes mGBA knows (_sintaxReordering): bit i of the bank the cart selects
// is bit order[i] of the number the game wrote.
var sintaxOrder = map[int][8]uint{
	0x0: {2, 1, 4, 3, 6, 5, 0, 7},
	0x1: {3, 2, 5, 4, 7, 6, 1, 0},
	0x5: {4, 5, 2, 3, 0, 1, 6, 7},
	0x7: {6, 7, 4, 5, 1, 3, 0, 2},
	0x9: {7, 6, 1, 0, 3, 2, 5, 4},
	0xB: {5, 4, 7, 6, 1, 0, 3, 2},
	0xD: {2, 3, 4, 5, 6, 7, 0, 1},
	0xF: {0, 1, 2, 3, 4, 5, 6, 7},
}

var errSintax = errors.New("a Sintax cart this version does not know (encrypted banks)")

// gbxMapper: the mapper a .gbx footer names, and the ROM without the footer ("" if there is none).
func gbxMapper(d []byte) (string, []byte) {
	if len(d) < 0x8000+64 || len(d)%0x4000 != 64 || string(d[len(d)-4:]) != "GBX!" {
		return "", d
	}
	return string(d[len(d)-64 : len(d)-60]), d[:len(d)-64]
}

// unSintax: d as a plain MBC5 ROM if it is a Sintax ROM; d itself otherwise.
func unSintax(d []byte) ([]byte, error) {
	mapper, rom := gbxMapper(d)
	sum := sha1.Sum(rom)
	g, known := sintaxGames[hex.EncodeToString(sum[:])]
	if !known {
		if mapper == "SNTX" {
			return nil, errSintax
		}
		return d, nil
	}
	order := sintaxOrder[g.mode]
	banks := len(rom) / 0x4000
	out := make([]byte, 256*0x4000)
	copy(out, rom[:0x4000])
	for l := 1; l < 256; l++ {
		p := 0
		for i := uint(0); i < 8; i++ {
			p |= (l >> order[i] & 1) << i
		}
		src := rom[p%banks*0x4000 : (p%banks+1)*0x4000]
		dst := out[l*0x4000 : (l+1)*0x4000]
		x := g.xor[l&3]
		for i, b := range src {
			dst[i] = b ^ x
		}
	}
	out[0x148] = 7 // 4MB
	var c byte
	for i := 0x134; i <= 0x14C; i++ {
		c = c - out[i] - 1
	}
	out[0x14D] = c
	return out, nil
}
