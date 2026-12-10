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
	// Found by running each game as converted with the values its start code writes, and reading the
	// later writes to $7x2x-$7x5x from the run (the values a game sets last are the ones its banks
	// are stored with: Gui Wu Zhe 2 and He Jin Zhuang Bei II set two or three before them).
	"acdc42716f61bf11ecf08d50a980047f8fb7dc57": {"2003 Crash II Advance (Unl)", 0xD, [4]byte{0x11, 0x22, 0x33, 0x44}},
	"1e42c461e0c6705637a698dbda8b34bc37acc51d": {"2003 Digimom Sapphii (2003 Digitmon Sapphire) (Unl)", 0xD, [4]byte{0x24, 0x57, 0x1C, 0x4B}},
	"d688201e6031b88f122ec753a37daedfb233b48d": {"2003 Kou Dai Guai Shou - Lan Bao Shi (Unl)", 0xD, [4]byte{0x16, 0xFC, 0x62, 0x47}},
	"025973627743f2f1ae1ff5b8a3f549cbcc227ef3": {"2003 Pocket Monster Carbuncle (Pocket Monster Ruby) (Unl)", 0xD, [4]byte{0x16, 0xDD, 0x61, 0xF0}},
	"c2a64ba4c1fd60829429330bc13b70d9bd18f023": {"Chao Ji Ji Qi Ren Da Zhan X - Super Robot War X (Unl)", 0xD, [4]byte{0x21, 0x9F, 0x78, 0xDB}},
	"26d5841fc898dab17458dc39e871dab4947a7f2b": {"Chao Ji Ji Qi Ren Da Zhan X - Super Robot War X (Unl) (Alt)", 0xD, [4]byte{0xF9, 0x25, 0x37, 0x18}},
	"f390b702d4b160149c1030bcccb5ed6f76c0b94a": {"Chuan Shuo (Unl)", 0x0, [4]byte{0x4A, 0x47, 0x1C, 0x4B}},
	"743bf9b07245ae5df98898b7794f304ac09d2ed4": {"Digimon Yellow Jade (Unl)", 0xD, [4]byte{0x23, 0x45, 0x67, 0x89}},
	"1ff1ac88dea7431866016970c4f4ae049302201b": {"Donkey Kong 5 - The Journey of Over Time and Space (Unl)", 0xD, [4]byte{0x41, 0x89, 0x36, 0x18}},
	"5fe41ac064f4b4d4476ef4177a2f4d69fae1a933": {"Gui Wu Zhe 2 (Unl)", 0x9, [4]byte{0x11, 0x33, 0x44, 0x66}},
	"3844b61eb455507d634ee7048dc8c9e64216fffe": {"Ha Li Xiao Zi Di Er Bu - Mi Shi De Mi (Unl)", 0xD, [4]byte{0x55, 0xF8, 0x36, 0x47}},
	"36f6454e3e70bb29f27782f2ec4200d5aef5ca98": {"Hai Zhan Qi Bing (Unl)", 0xD, [4]byte{0x73, 0x37, 0xC6, 0xA5}},
	"6a15fc7dbb3b9d7c130b9a25b568d39c655d68ca": {"He Jin Zhuang Bei II (Unl)", 0x9, [4]byte{0x33, 0x44, 0x55, 0x66}},
	"e97508fa49564d56550ad467f4c543f3f218db76": {"San Guo Wu Shang 5 (Bynasty Warriors Advance 5) (Unl)", 0x7, [4]byte{0x11, 0x3F, 0xB5, 0x19}},
	"2fbbf4e3a40eda75b0876d207502727f8dacca11": {"Shao Lin Shi San Gun - Ying Xiong Jiu Zhu (Unl)", 0xB, [4]byte{0x23, 0x45, 0x67, 0x89}},
	"0829cbcab3ef5d03c94d5efe769f4f4a93ac47fa": {"2003 Ha Li Bo Te 2 - Xiao Shi De Mi Shi (Unl)", 0xD, [4]byte{0x1A, 0x4B, 0x65, 0xBF}},
	"0d230b20388f4396d6345b8eb59f54fc169ad8ee": {"2003 Ha Li Xiao Zi IV (Unl)", 0xD, [4]byte{0x1A, 0x4B, 0x65, 0xBF}},
	"17ceb35582c89303f206eb7e93cbfe8a4c2b5aaa": {"Yue Nan Zhan Yi 3 (Unl)", 0xD, [4]byte{0x73, 0x37, 0xCC, 0xA5}},
	// these two reorder the bank number only: no XOR values are ever written
	"d71788eabb4d2535e31773338523a721e2784bb5": {"Yong Zhe Dou E Long VIII (Unl)", 0x0, [4]byte{0, 0, 0, 0}},
	"6d2acdca141001bfefdcbf0076702fec6619e368": {"Pian Wai Zhang Huang Jin Tai Yang - Feng Yin De Yuan Gu Lian Jin Shu (Unl)", 0x0, [4]byte{0, 0, 0, 0}},
	"88818c67fb1d9ae5c06e8213f09342d230923113": {"Pokemon Sapphire Version (Pocket Monster Saphire) (Unl)", 0xD, [4]byte{0x16, 0xFC, 0x62, 0x47}},
	"c19eb98a9745d2c2ce9e4dba3f17ae0b3dee0f49": {"Quan Ba Tian Xia (Unl)", 0x9, [4]byte{0x23, 0x45, 0x67, 0x89}},
	"b1194edd0962c50cf909262004a102f01f556723": {"Shaoling Legend - Hero, the Saver (Fantasic ShaoLin Kungfu) (Unl)", 0xB, [4]byte{0x23, 0x45, 0x67, 0x89}},
	"435c26f47c4e244e8adb3b7f18f2b1d129e163e9": {"Shu Ma Bao Long - Shui Jing Ban II (Unl)", 0xD, [4]byte{0x17, 0x1A, 0x5F, 0xA4}},
	"8bdf15e4160e87f83667ecfdbab26ef111a5d5d2": {"Space Baby (The Firmament Baby) (Unl)", 0xD, [4]byte{0x11, 0x22, 0x33, 0x44}},
	"bb2f4b475b6a7f355913267f02722f3b15bd0858": {"Tai Kong Bao Bei (Unl)", 0xD, [4]byte{0x11, 0x22, 0x33, 0x44}},
	"b6089f2d1064d1851a89ffb20f8e2f8aeb5fe732": {"Xing Qiu Da Zhan II - Ke Long Ren Zhan Yi (Unl)", 0xD, [4]byte{0x4A, 0x47, 0x1C, 0x4B}},
	"e6ab58d212de83cb18e9eadac4cee5d0f6e4e31f": {"Zhen San Guo Wu Shuang 2 - Shin Sangokumusou 2 (Unl)", 0xD, [4]byte{0xF9, 0x25, 0x37, 0x18}},
	"97d7e0d05205b02c6cb69e68978a3f0fd2e3fde0": {"Zhi Huan Wang - Shou Bu Qu (Unl)", 0xD, [4]byte{0x5A, 0x40, 0x17, 0x4B}},
	"9eb0c468d5f898ef7b4d6ff74d7ff497b8c7818d": {"Zhi Zhu Xia III - Dian Ying Ban (Unl)", 0xD, [4]byte{0x4A, 0x47, 0x1C, 0x4B}},
	// 10.12.: read from their start code in current mGBA (GB_UNL_SINTAX); Kou Dai Yao Guai uses the values
	// of Shengui Diguo, Spider-Man 3 (E) those of its Chinese version, Jing Ling Wang III $44 for all four (the state the
	// mapper holds from frame 5 on, read from mGBA; a log of the writes showed only the first)
	"f9013985d7c40eccfa863e2ba808e64deaa4b384": {"Kou Dai Yao Guai - Bai Jin Ban (Unl)", 5, [4]byte{0xE6, 0x9E, 0x75, 0x67}},
	"8a6b6a1300db59b86ddf87599cfc8edd2e52e2b0": {"Movie Version - Spider-Man 3 (Unl) (E)", 0xD, [4]byte{0x4A, 0x47, 0x1C, 0x4B}},
	"8ef6ceb1b7894f43caa5f422d62d6c437f81e56d": {"Jing Ling Wang III (Unl)", 0x0, [4]byte{0x44, 0x44, 0x44, 0x44}},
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
