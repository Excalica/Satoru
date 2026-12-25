package main

import (
	"bytes"
	"testing"
)

// carts without the Nintendo logo at 0x104, made up: a Sachen cart (the first bytes of its scrambled logo), a Rocket Games one
func sachenCart(size int) []byte {
	d := bytes.Repeat([]byte{0x55}, size)
	d[0x104], d[0x144], d[0x114] = 0xCE, 0xED, 0x66
	return d
}

func rocketCart(size int, code byte) []byte {
	d := make([]byte, size)
	copy(d[0x104:], []byte{0x11, 0x23, 0xF1, 0x1E, 0x01, 0x22, 0xF0, 0x00})
	d[0x147], d[0x148] = 0x97, code
	return d
}

// TestCartsWithoutLogo: they are games, as long as Satoru takes them, and the next game of a list is where it looks for it.
func TestCartsWithoutLogo(t0 *testing.T) {
	plain := saveGame(0x1B, 2, "GAME")
	low := append([]byte(nil), plain...) // the header copied 128 bytes lower, no logo in its place
	copy(low[0x80:0x100], plain[0x100:0x180])
	copy(low[0x104:], make([]byte, 0x30))
	low[0x147] = 1
	for _, c := range []struct {
		what string
		d    []byte
		size int
	}{
		{"Sachen", sachenCart(0x40000), 0x40000},
		{"Sachen, 384KB", sachenCart(0x60000), 0x80000},
		{"Rocket Games", rocketCart(0x40000, 3), 0x40000},
		{"Rocket Games, half of what it says", rocketCart(0x40000, 4), 0x80000},
		{"La Sa Ma", low, len(plain)},
	} {
		img, err := gameImage(c.d)
		if !isGame(c.d) || err != nil || len(img) != c.size || !bytes.HasPrefix(img, c.d) {
			t0.Errorf("%s: %v, %d bytes", c.what, err, len(img))
			continue
		}
		if n := romSize(append(append([]byte(nil), img...), plain...)); n != c.size {
			t0.Errorf("%s in front of another game: Satoru takes %d bytes", c.what, n)
		}
		if _, err := buildNamed(fakeEmu(0x9000), [][]byte{plain, c.d, plain}, nil); err != nil {
			t0.Errorf("%s between two games: %v", c.what, err)
		}
		if _, err := buildNamed(fakeEmu(0x9000), [][]byte{plain, c.d}, nil); err != nil {
			t0.Errorf("%s as the last one: %v", c.what, err)
		}
	}
	// Two Sachen carts: nothing says where the first one ends.
	s := sachenCart(0x40000)
	if _, err := buildNamed(fakeEmu(0x9000), [][]byte{plain, s, s}, nil); err != (noEndError{1}) {
		t0.Error("two Sachen carts one behind the other:", err)
	}
	if isGame(fakeEmu(0x9000)) || otherHeader(plain) || otherHeader(nil) || isGame(make([]byte, 0x400)) {
		t0.Error("taken for a cart without a logo")
	}
}

func TestFileTitle(t0 *testing.T) {
	s, plain := sachenCart(0x40000), saveGame(0x1B, 2, "GAME")
	for _, c := range []struct {
		path string
		d    []byte
		want string
	}{
		{"/roms/4 in 1 (E) (4B-001, Sachen) (Unl).gb", s, "4 in 1"},
		{`C:\roms\Rocman X Gold + 4 in 1 (Taiwan).gbc`, s, "Rocman X Gold + 4 in 1"},
		{"Space Invasion & Karate Joe (E).gbc", rocketCart(0x80000, 4), "Space Invasion & Karate"},
		{"(E).gb", s, "(E)"},
		{"Game (E).gb", plain, ""},
	} {
		if got := fileTitle(c.path, c.d); got != c.want {
			t0.Errorf("%s: %q, want %q", c.path, got, c.want)
		}
	}
}
