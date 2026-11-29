package main

import (
	"bytes"
	"testing"
)

func fakeGame(code byte, length int, fill byte) []byte {
	d := bytes.Repeat([]byte{fill}, length)
	copy(d[0x104:], logo)
	for i := 0x134; i <= 0x14C; i++ {
		d[i] = byte(i)
	}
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
	if n := outName([]string{"/x/My Game.gbc"}); n != "/x/My Game.gba" {
		t.Fatal(n)
	}
	if n := outName([]string{"/x/a.gb", "/y/b.gbc"}); n != "/x/compilation.gba" {
		t.Fatal(n)
	}
}
