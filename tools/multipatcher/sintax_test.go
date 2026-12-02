package main

import (
	"bytes"
	"crypto/sha1"
	"encoding/hex"
	"testing"
)

// a Sintax ROM of n banks: bank b filled with byte b, a header with the logo, MBC5+RAM+BAT, 2MB code
func fakeSintax(n int) []byte {
	d := make([]byte, n*0x4000)
	for b := 0; b < n; b++ {
		for i := 0; i < 0x4000; i++ {
			d[b*0x4000+i] = byte(b)
		}
	}
	copy(d[0x104:], logo)
	d[0x147], d[0x148] = 0x1B, 6
	return d
}

func gbx(rom []byte, mapper string) []byte {
	f := make([]byte, 64)
	copy(f, mapper)
	copy(f[60:], "GBX!")
	return append(append([]byte(nil), rom...), f...)
}

func TestUnSintax(t *testing.T) {
	rom := fakeSintax(128)
	sum := sha1.Sum(rom)
	key := hex.EncodeToString(sum[:])
	sintaxGames[key] = sintaxGame{"test", 5, [4]byte{0xE6, 0x9E, 0x75, 0x67}}
	defer delete(sintaxGames, key)

	for _, in := range [][]byte{rom, gbx(rom, "SNTX")} {
		out, err := unSintax(in)
		if err != nil || len(out) != 256*0x4000 {
			t.Fatalf("unSintax: %v, %d bytes", err, len(out))
		}
		if !bytes.Equal(out[0x150:0x4000], rom[0x150:0x4000]) {
			t.Fatal("bank 0 changed")
		}
		if out[0x148] != 7 || !headerSum(out, 0) {
			t.Fatalf("header: size code %d, checksum %v", out[0x148], headerSum(out, 0))
		}
		// mode 5: bits 4,5,2,3,0,1,6,7 -> bank 2 is cart bank 32, bank 16 cart bank 1, bank 130 cart bank 160 % 128
		for _, c := range []struct{ l, p int }{{2, 32}, {16, 1}, {4, 4}, {130, 32}, {255, 127}} {
			want := byte(c.p) ^ [4]byte{0xE6, 0x9E, 0x75, 0x67}[c.l&3]
			if got := out[c.l*0x4000+0x1234]; got != want {
				t.Errorf("bank %d: %02X, want cart bank %d XOR value %d (%02X)", c.l, got, c.p, c.l&3, want)
			}
		}
	}
	img, err := gameImage(gbx(rom, "SNTX"))
	if err != nil || len(img) != 0x400000 {
		t.Fatalf("gameImage: %v, %d bytes", err, len(img))
	}
}

func TestUnSintaxOthers(t *testing.T) {
	unknown := fakeSintax(8)
	if _, err := unSintax(gbx(unknown, "SNTX")); err != errSintax {
		t.Errorf("an unknown Sintax .gbx: %v, want errSintax", err)
	}
	plain := fakeGame(1, 0x8000, 0)
	if out, err := unSintax(plain); err != nil || !bytes.Equal(out, plain) {
		t.Errorf("a plain ROM changed: %v", err)
	}
	other := gbx(fakeSintax(8), "MBC5")
	if out, err := unSintax(other); err != nil || !bytes.Equal(out, other) {
		t.Errorf("a .gbx with another mapper changed: %v", err)
	}
}
