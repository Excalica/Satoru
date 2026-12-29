package main

import (
	"bytes"
	"fmt"
	"runtime"
	"strings"
	"testing"
)

func fakeGame(code byte, length int, fill byte) []byte {
	d := bytes.Repeat([]byte{fill}, length)
	copy(d[0x104:], logo)
	for i := 0x134; i <= 0x14C; i++ {
		d[i] = byte(i)
	}
	d[0x147] = 0x01 // MBC1: a cart type Satoru knows (oddSize)
	d[0x148] = code
	var x byte
	for i := 0x134; i <= 0x14C; i++ {
		x = x - d[i] - 1
	}
	d[0x14D] = x
	return d
}

func fakeEmu(length int) []byte {
	d := bytes.Repeat([]byte{0x5A}, length)
	copy(d[0xA0:], "SATORU")
	copy(d[0x9C4:], logo) // the emulator's code holds the logo bytes: not a game
	return d
}

func TestGameImage(t *testing.T) {
	g := fakeGame(1, 0x10000, 0x11)
	for name, c := range map[string]struct {
		in   []byte
		want int
	}{
		"exact":  {g, 0x10000},
		"short":  {g[:0x9000], 0x10000},
		"long":   {append(append([]byte(nil), g...), bytes.Repeat([]byte{0xAA}, 5000)...), 0x10000},
		"copier": {append(make([]byte, 512), g...), 0x10000},
	} {
		img, err := gameImage(c.in)
		if err != nil || len(img) != c.want {
			t.Fatalf("%s: %v, %d bytes", name, err, len(img))
		}
		n := len(c.in)
		if name == "copier" {
			n -= 512
		}
		if n > c.want {
			n = c.want
		}
		if !bytes.Equal(img[:n], g[:n]) {
			t.Fatalf("%s: the ROM's bytes are not kept", name)
		}
		for _, b := range img[n:] {
			if b != 0 {
				t.Fatalf("%s: padded with %#x, not 0", name, b)
			}
		}
	}
	if _, err := gameImage(bytes.Repeat([]byte("hello"), 5000)); err != errNoGame {
		t.Fatalf("no header: %v", err)
	}
	if _, err := gameImage(fakeGame(9, 0x8000, 0)); err == nil {
		t.Fatal("size code 9 accepted")
	}
}

func TestBuild(t *testing.T) {
	emu, a, b := fakeEmu(150000), fakeGame(0, 0x8000, 0x22), fakeGame(1, 0x9000, 0x33)
	out, err := build(emu, [][]byte{a, b})
	if err != nil || len(out) != 150000+0x8000+0x10000 {
		t.Fatalf("%v, %d bytes", err, len(out))
	}
	if !bytes.Equal(out[:150000], emu) || !bytes.Equal(out[150000:150000+0x8000], a) || !bytes.Equal(out[150000+0x8000:150000+0x8000+0x9000], b) {
		t.Fatal("the parts are not where they belong")
	}
	if _, err := build(a, [][]byte{b}); err != errNoEmu {
		t.Fatalf("a game as the emulator: %v", err)
	}
	if _, err := build(emu, nil); err != errNoGames {
		t.Fatalf("no game: %v", err)
	}
	big := fakeGame(8, 0x8000, 0)
	if _, err := build(emu, [][]byte{big, big, big, big, big}); err != errTooBig {
		t.Fatalf("5 x 8 MB: %v", err)
	}
}

func TestRecognise(t *testing.T) {
	emu, g := fakeEmu(150000), fakeGame(0, 0x8000, 0)
	if !isSatoru(emu) || isSatoru(g) || !isGame(g) || isGame(emu) {
		t.Fatal("emulator and game are told apart wrongly")
	}
	if holdsGame(emu) {
		t.Fatal("the plain emulator is taken for one with a game")
	}
	built, _ := build(emu, [][]byte{g})
	if !holdsGame(built) {
		t.Fatal("a built ROM is not recognised as holding a game")
	}
}

func TestOutName(t *testing.T) {
	long, kana := strings.Repeat("l", 251), strings.Repeat("\u30dd", 83)
	for game, want := range map[string][2]string{
		"/x/My Game.gbc":                        {"/x/My Game.gba", "/x/My Game-tl.gba"},
		"/x/Dr. Mario v1.1 (W) [!].gb":          {"/x/Dr. Mario v1.1 (W) [!].gba", "/x/Dr. Mario v1.1 (W) [!]-tl.gba"},
		"/x.y/Gr\u00f6\u00dfe & 100 %, '#'.sgb": {"/x.y/Gr\u00f6\u00dfe & 100 %, '#'.gba", "/x.y/Gr\u00f6\u00dfe & 100 %, '#'-tl.gba"},
		"/x.y/\u91d1 \u9280.gbc":                {"/x.y/\u91d1 \u9280.gba", "/x.y/\u91d1 \u9280-tl.gba"},
		"/x.y/Game":                             {"/x.y/Game.gba", "/x.y/Game-tl.gba"},
		"/x-tl/Game.gb":                         {"/x-tl/Game.gba", "/x-tl/Game-tl.gba"},
		"/x/Game-tl.gb":                         {"/x/Game-tl.gba", "/x/Game-tl.gba"}, // never twice
		"/x/GAME-TL.GB":                         {"/x/GAME-TL.gba", "/x/GAME-TL.gba"},
		"/x/Game-tl (2).gb":                     {"/x/Game-tl (2).gba", "/x/Game-tl (2)-tl.gba"},
		"/x/" + long + ".gb":                    {"/x/" + long + ".gba", "/x/" + long[3:] + "-tl.gba"}, // as long as the system takes
		"/x/" + long + "too long.gb":            {"/x/" + long + "too long.gba", "/x/" + long + "too long-tl.gba"},
	} {
		if n := outName([]string{game}, false); n != want[0] {
			t.Errorf("%q: %q", game, n)
		}
		if n := outName([]string{game}, true); n != want[1] {
			t.Errorf("%q, translated: %q", game, n)
		}
	}
	if n := trName("/x/" + kana + ".gba"); runtime.GOOS == "linux" && n != "/x/"+kana[3:]+"-tl.gba" { // a character of three bytes goes as a whole
		t.Errorf("%q", n)
	}
	for _, translated := range []bool{false, true} { // (several games have no translation)
		if n := outName([]string{"/x/a.gb", "/y/b.gbc"}, translated); n != "/x/compilation.gba" {
			t.Error(n)
		}
	}
}

func TestOddSizeKeptWhole(t *testing.T) {
	// Wisdom Tree: an empty header, checksum $E7, WISDOM TREE in the code; 3 x 32KB + 1 byte
	d := make([]byte, 0x18001)
	copy(d[0x104:], logo)
	d[0x14D] = 0xE7
	copy(d[0x400:], "WISDOM TREE")
	img, err := gameImage(d)
	if err != nil || len(img) != 0x20000 {
		t.Fatalf("Wisdom Tree: %v, %d bytes", err, len(img))
	}
	// an unknown cart type (Sonic 3D Blast 5: $EA, size code 0, 256KB)
	u := fakeGame(0, 0x40000, 0)
	u[0x147] = 0xEA
	if img, err := gameImage(u); err != nil || len(img) != 0x40000 {
		t.Fatalf("unknown type: %v, %d bytes", err, len(img))
	}
	// a size code past 8 on an unknown type is no error either
	u[0x148] = 0x37
	if _, err := gameImage(u); err != nil {
		t.Fatalf("unknown type, size code $37: %v", err)
	}
}

func TestBiggerThanHeader(t *testing.T) {
	// an MBC5 cart of 128KB whose header says 64KB, with other bytes in the upper half
	g := fakeGame(1, 0x20000, 0x11)
	g[0x147] = 0x1B
	g[0x14D]++ // the checksum of the changed type
	for i := 0x10000; i < 0x20000; i++ {
		g[i] = byte(i >> 8)
	}
	img, err := gameImage(g)
	if err != nil || len(img) != 0x20000 || img[0x148] != 2 {
		t.Fatalf("bigger than its header: %v, %d bytes, size code %d", err, len(img), img[0x148])
	}
	var c byte
	for i := 0x134; i <= 0x14C; i++ {
		c = c - img[i] - 1
	}
	if img[0x14D] != c {
		t.Fatal("header checksum not corrected")
	}
	g[0x148] = 2
	g[0x14D] = c
	if !bytes.Equal(img, g) {
		t.Fatal("more than the size code and the checksum changed")
	}
	// "ROM only, 32KB" on 128KB: MBC1 with its size
	k := fakeGame(0, 0x20000, 0x11)
	k[0x147] = 0
	for i := 0x8000; i < 0x20000; i++ {
		k[i] = byte(i >> 8)
	}
	if img, err := gameImage(k); err != nil || len(img) != 0x20000 || img[0x147] != 1 || img[0x148] != 2 {
		t.Fatalf("ROM only, bigger: %v, %d bytes, type %d, size code %d", err, len(img), img[0x147], img[0x148])
	}
	// the upper half a repeat of the lower one, filler, or the cart not MBC5: cut as before
	r := fakeGame(1, 0x20000, 0x11)
	r[0x147] = 0x1B
	copy(r[0x10000:], r[:0x10000])
	f := fakeGame(1, 0x20000, 0xFF)
	f[0x147] = 0x1B
	m := fakeGame(1, 0x20000, 0x11)
	for i := 0x10000; i < 0x20000; i++ {
		m[i] = byte(i >> 8)
	}
	for name, d := range map[string][]byte{"repeat": r, "filler": f, "MBC1": m} {
		if img, err := gameImage(d); err != nil || len(img) != 0x10000 || img[0x148] != 1 {
			t.Fatalf("%s: %v, %d bytes", name, err, len(img))
		}
	}
}

func TestSatoruVersion(t *testing.T) {
	for in, want := range map[string]string{
		"SATORU\x00Satoru border: \x00Satoru v2.0a\x00CMASTER": "v2.0a", "cartridge.\x00 Satoru v2.0\x00CMASTER": "v2.0",
		"Satoru v1.20\x00": "v1.20", "Satoru Xmas\x00CMASTER": "v1.26 XMas", "Satoru border: \x00": "", "Satoru v2.0": "", "": "",
	} {
		if got := satoruVersion([]byte(in)); got != want {
			t.Errorf("%q: %q, not %q", in, got, want)
		}
	}
	for _, l := range []*texts{&en, &de} {
		if s := emuText(l, []byte("Satoru v1.20\x00")); !strings.Contains(s, "v1.20") || !strings.Contains(s, emulator) {
			t.Errorf("another version's file: %q", s)
		}
		if v := withoutLetter(emulator) + "z"; emuText(l, []byte("Satoru "+v+"\x00")) != fmt.Sprintf(l.emuOK, v, sizeText(len(v)+8)) {
			t.Errorf("a correction of this version: %q", emuText(l, []byte("Satoru "+v+"\x00")))
		}
	}
	for v, want := range map[string]bool{"v2.0": true, "v2.0a": true, "v2.0b": true, "v2.1": false, "v2.0.1": false, "v1.26 XMas": false, "v1.20": false, "": false} {
		if belongs(v) != want {
			t.Errorf("%q belongs to %s: %v", v, emulator, !want)
		}
	}
}
