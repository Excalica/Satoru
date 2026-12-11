package main

import (
	"bytes"
	"crypto/sha1"
	"os"
	"testing"
)

// a GGB-81 ROM of 128 banks (32 mirrored 4 times): bank b holds byte b*7+i, the bank switch at
// $3E69, nothing at $01D0
func fakeGGB81() []byte {
	d := make([]byte, 128*0x4000)
	for b := 0; b < 32; b++ {
		for i := 0; i < 0x4000; i++ {
			d[b*0x4000+i] = byte(b*7 + i)
		}
	}
	for m := 1; m < 4; m++ {
		copy(d[m*32*0x4000:], d[:32*0x4000])
	}
	for i := 0x100; i < 0x200; i++ {
		d[i] = 0
	}
	copy(d[0x104:], logo)
	d[0x147], d[0x148] = 0x19, 6
	copy(d[ggb81At:], ggb81Switch)
	return d
}

func TestUnGGB81(t *testing.T) {
	rom := fakeGGB81()
	key := sha1Hex(rom)
	ggb81Games[key] = "test"
	defer delete(ggb81Games, key)

	out := unGGB81(rom)
	if len(out) != 256*0x4000 || out[0x148] != 7 {
		t.Fatalf("unGGB81: %d bytes, size code %d", len(out), out[0x148])
	}
	if !bytes.Equal(out[ggb81TrampAt:ggb81TrampAt+len(ggb81Tramp)], ggb81Tramp) ||
		!bytes.Equal(out[ggb81At:ggb81At+3], []byte{0xC3, 0xD0, 0x01}) {
		t.Errorf("the trampoline or the jump to it is missing")
	}
	var c byte
	for i := 0x134; i <= 0x14C; i++ {
		c = c - out[i] - 1
	}
	if out[0x14D] != c {
		t.Errorf("header checksum %02X, want %02X", out[0x14D], c)
	}
	for _, n := range []int{1, 31, 32 + 5, 3*32 + 9, 7*32 + 31} {
		b, order := n&31, ggb81Order[n>>5]
		for _, i := range []int{0, 1, 0x1234, 0x3FFF} {
			x := rom[b*0x4000+i]
			var want byte
			for j, o := range order {
				want |= (x >> o & 1) << uint(j)
			}
			if got := out[n*0x4000+i]; got != want {
				t.Fatalf("bank %d byte %d: %02X, want %02X", n, i, got, want)
			}
		}
	}
	if img, err := gameImage(rom); err != nil || !bytes.Equal(img, out) {
		t.Errorf("gameImage of a GGB-81 ROM: %v", err)
	}
	other := fakeGGB81()
	other[0x200] = 1
	if out := unGGB81(other); !bytes.Equal(out, other) {
		t.Errorf("an unknown ROM was changed")
	}
}

// a 10 in 1 of 4MB: the menu's table at $4A52 names three games (64KB, 32KB, 1MB)
func fakeTen() ([]byte, [][2]int) {
	d := make([]byte, 0x400000)
	games := [][2]int{{0x10000, 0x10000}, {0x8000, 0x8000}, {0x100000, 0x100000}}
	for i, g := range games {
		base, size := g[0], g[1]
		for j := 0; j < size; j++ {
			d[base+j] = byte(i + 1)
		}
		copy(d[base+0x104:], logo)
		d[base+0x147], d[base+0x148] = 1, 6 // a header that says 2MB
		e := d[0x4A52+i*4:]
		e[0], e[1], e[2] = 0, ^byte(size/0x8000-1), byte(base/0x8000)
	}
	copy(d[0x104:], logo)
	d[0x147], d[0x148] = 3, 1
	return d, games
}

func TestSplitGames(t *testing.T) {
	rom, games := fakeTen()
	key := sha1Hex(rom)
	splitCarts[key] = splitCart{"test", 0x4A52, len(games)}
	defer delete(splitCarts, key)

	img, err := gameImage(rom)
	if err != nil {
		t.Fatal(err)
	}
	p := 0
	for i, g := range games {
		size := g[1]
		part := img[p : p+size]
		if 0x8000<<part[0x148] != size || !hasLogo(part, 0x104) || part[0x150] != byte(i+1) {
			t.Fatalf("game %d: size code %d, first byte %d", i, part[0x148], part[0x150])
		}
		var c byte
		for j := 0x134; j <= 0x14C; j++ {
			c = c - part[j] - 1
		}
		if part[0x14D] != c {
			t.Errorf("game %d: header checksum", i)
		}
		p += size
	}
	if p != len(img) {
		t.Errorf("%d bytes, want %d", len(img), p)
	}
	if splitGames(append(rom, 0)) != nil {
		t.Errorf("an unknown ROM was split")
	}
}

// the real carts, if they are there: the results the converters were tested with in Satoru
func TestUnlRealCarts(t *testing.T) {
	for _, c := range []struct{ path, want string }{
		{os.Getenv("GGB81_ROM"), "fa377e5963ac658df3e0af79f8661c9e160f6031"},
		{os.Getenv("TEN_IN_ONE_ROM"), "10b08637fe4f70346e0082f35c82514be91de4e5"},
	} {
		d, err := os.ReadFile(c.path)
		if c.path == "" || err != nil {
			t.Skip("set GGB81_ROM and TEN_IN_ONE_ROM to the carts to test with them")
		}
		img, err := gameImage(d)
		if err != nil {
			t.Fatal(err)
		}
		if s := sha1.Sum(img); sha1Hex(img) != c.want {
			t.Errorf("%s: %x, want %s", c.path, s, c.want)
		}
	}
}
