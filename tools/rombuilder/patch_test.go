package main

import (
	"bytes"
	"hash/crc32"
	"testing"
)

// number: a BPS/UPS number.
func number(n int) []byte {
	var b []byte
	for {
		x := byte(n & 0x7F)
		n >>= 7
		if n == 0 {
			return append(b, x|0x80)
		}
		b = append(b, x)
		n--
	}
}

// sealed: a BPS or UPS patch body with its three checksums.
func sealed(body, src, dst []byte) []byte {
	p := le.AppendUint32(append([]byte(nil), body...), crc32.ChecksumIEEE(src))
	p = le.AppendUint32(p, crc32.ChecksumIEEE(dst))
	return le.AppendUint32(p, crc32.ChecksumIEEE(p))
}

// makeUPS: the UPS patch from src to dst.
func makeUPS(src, dst []byte) []byte {
	b := append([]byte("UPS1"), number(len(src))...)
	b = append(b, number(len(dst))...)
	at := func(d []byte, i int) byte {
		if i < len(d) {
			return d[i]
		}
		return 0
	}
	n := max(len(src), len(dst))
	last := 0
	for i := 0; i < n; i++ {
		if at(src, i) == at(dst, i) {
			continue
		}
		b = append(b, number(i-last)...)
		for ; i < n && at(src, i) != at(dst, i); i++ {
			b = append(b, at(src, i)^at(dst, i))
		}
		b = append(b, 0)
		last = i + 1
	}
	return sealed(b, src, dst)
}

func ipsRecord(off int, data ...byte) []byte {
	return append([]byte{byte(off >> 16), byte(off >> 8), byte(off), byte(len(data) >> 8), byte(len(data))}, data...)
}

func TestIPS(t *testing.T) {
	rom := bytes.Repeat([]byte{0x11}, 0x100)
	p := []byte("PATCH")
	p = append(p, ipsRecord(0x10, 1, 2, 3)...)
	p = append(p, 0, 0, 0x20, 0, 0, 0, 5, 0xAA) // 5 x AA at 0x20
	p = append(p, ipsRecord(0x102, 9)...)       // past the end: the ROM grows
	p = append(p, "EOF"...)
	out, err := applyPatch(rom, p)
	if err != nil {
		t.Fatal(err)
	}
	want := append(bytes.Repeat([]byte{0x11}, 0x100), 0, 0, 9)
	copy(want[0x10:], []byte{1, 2, 3})
	copy(want[0x20:], bytes.Repeat([]byte{0xAA}, 5))
	if !bytes.Equal(out, want) {
		t.Fatalf("wrong result: % x", out)
	}
	if rom[0x10] != 0x11 {
		t.Error("the source was changed")
	}
	// the length that some patches carry after EOF
	cut, err := applyPatch(rom, append(append([]byte(nil), p...), 0, 0, 0x80))
	if err != nil || len(cut) != 0x80 || !bytes.Equal(cut, want[:0x80]) {
		t.Errorf("cut: %d bytes, %v", len(cut), err)
	}
	// a record at the offset that spells EOF is a record while more follows
	big := make([]byte, 0x454F46+1)
	q := append([]byte("PATCH"), ipsRecord(0x454F46, 7)...)
	q = append(q, ipsRecord(1, 8)...)
	q = append(q, "EOF"...)
	if out, err := applyPatch(big, q); err != nil || out[0x454F46] != 7 || out[1] != 8 {
		t.Errorf("record at EOF's offset: %v", err)
	}
	for name, bad := range map[string][]byte{
		"no end":    p[:len(p)-3],
		"cut short": p[:9],
		"cut rle":   append([]byte("PATCH"), 0, 0, 1, 0, 0, 0),
	} {
		if _, err := applyPatch(rom, bad); err != errPatchDamaged {
			t.Errorf("%s: %v", name, err)
		}
	}
	if _, err := applyPatch(rom, []byte("nothing")); err != errNoPatch {
		t.Errorf("not a patch: %v", err)
	}
}

func TestBPS(t *testing.T) {
	src := []byte("0123456789abcdefghij")
	dst := []byte("0123XY6789defdefdefd0123")
	b := append([]byte("BPS1"), number(len(src))...)
	b = append(b, number(len(dst))...)
	b = append(b, number(2)...) // a text of 2 bytes
	b = append(b, "hi"...)
	b = append(b, number((4-1)<<2|0)...) // 0123 from the source, same place
	b = append(b, number((2-1)<<2|1)...) // XY from the patch
	b = append(b, "XY"...)
	b = append(b, number((4-1)<<2|0)...) // 6789
	b = append(b, number((3-1)<<2|2)...) // def from the source at 13
	b = append(b, number(13<<1)...)
	b = append(b, number((7-1)<<2|3)...) // defdefd from the target at 10, running into itself
	b = append(b, number(10<<1)...)
	b = append(b, number((4-1)<<2|2)...) // 0123 from the source: 16 back from 16
	b = append(b, number(16<<1|1)...)
	p := sealed(b, src, dst)

	out, err := applyPatch(src, p)
	if err != nil || !bytes.Equal(out, dst) {
		t.Fatalf("%q, %v", out, err)
	}
	if _, err := applyPatch(dst, p); err != errApplied {
		t.Errorf("on its own result: %v", err)
	}
	if _, err := applyPatch([]byte("0123456789abcdefghiJ"), p); err != errWrongROM {
		t.Errorf("another ROM: %v", err)
	}
	if _, err := applyPatch(src[:10], p); err != errWrongROM {
		t.Errorf("a shorter ROM: %v", err)
	}
	bad := append([]byte(nil), p...)
	bad[12] ^= 1
	if _, err := applyPatch(src, bad); err != errPatchDamaged {
		t.Errorf("a changed patch: %v", err)
	}
	if _, err := applyPatch(src, p[:len(p)-1]); err != errPatchDamaged {
		t.Errorf("a cut patch: %v", err)
	}
	// whole, but its actions make something else than its checksum says
	if _, err := applyPatch(src, sealed(b, src, []byte("0123XY6789defdefdefd0124"))); err != errPatchDamaged {
		t.Errorf("a wrong result: %v", err)
	}
	// actions that reach outside the source
	c := append([]byte("BPS1"), number(len(src))...)
	c = append(c, number(30)...)
	c = append(c, number(0)...)
	c = append(c, number((30-1)<<2|0)...)
	if _, err := applyPatch(src, sealed(c, src, make([]byte, 30))); err != errPatchDamaged {
		t.Errorf("reading past the source: %v", err)
	}
}

func TestUPS(t *testing.T) {
	src := bytes.Repeat([]byte{1, 2, 3, 4}, 64)
	for name, dst := range map[string][]byte{
		"same size": func() []byte { d := append([]byte(nil), src...); d[0], d[7], d[8], d[255] = 9, 9, 0, 0; return d }(),
		"longer":    append(append([]byte(nil), src...), 5, 0, 0, 6),
		"shorter":   append([]byte{7}, src[1:100]...),
	} {
		p := makeUPS(src, dst)
		out, err := applyPatch(src, p)
		if err != nil || !bytes.Equal(out, dst) {
			t.Errorf("%s: %v", name, err)
		}
		if _, err := applyPatch(dst, p); err != errApplied {
			t.Errorf("%s on its own result: %v", name, err)
		}
		if _, err := applyPatch(src[1:], p); err != errWrongROM {
			t.Errorf("%s on another ROM: %v", name, err)
		}
		if _, err := applyPatch(src, p[:len(p)-2]); err != errPatchDamaged {
			t.Errorf("%s cut: %v", name, err)
		}
	}
}

func checksumsRight(d []byte) bool {
	var sum uint16
	for i, b := range d {
		if i != 0x14E && i != 0x14F {
			sum += uint16(b)
		}
	}
	return headerSum(d, 0) && d[0x14E] == byte(sum>>8) && d[0x14F] == byte(sum)
}

func TestFixHeader(t *testing.T) {
	g := fakeGame(0, 0x8000, 0x22)
	if checksumsRight(g) {
		t.Fatal("the test ROM's checksums are right already")
	}
	if !fixHeader(g) || !checksumsRight(g) {
		t.Error("not put right")
	}
	if fixHeader(g) {
		t.Error("reports a change on a right header")
	}
	g[0x134] = 'X' // a new title, as a hack has
	if !fixHeader(g) || !checksumsRight(g) {
		t.Error("not put right after a change")
	}
	other := bytes.Repeat([]byte{3}, 0x8000)
	if fixHeader(other) || !bytes.Equal(other, bytes.Repeat([]byte{3}, 0x8000)) {
		t.Error("changed a file that is no Game Boy ROM")
	}
}

func TestPatchROM(t *testing.T) {
	g := fakeGame(0, 0x8000, 0x22)
	fixHeader(g)
	hack := append([]byte("PATCH"), ipsRecord(0x134, 'H', 'A', 'C', 'K')...) // the title: the header sum changes
	hack = append(hack, "EOF"...)
	mid, _ := applyPatch(g, hack)
	translated := append([]byte(nil), mid...)
	copy(translated[0x4000:], "HALLO")
	second := makeUPS(mid, translated) // made for the hack's result, as it comes out of the first patch

	res, err := patchROM(g, [][]byte{hack, second}, true)
	if err != nil {
		t.Fatal(err)
	}
	if string(res.rom[0x134:0x138]) != "HACK" || string(res.rom[0x4000:0x4005]) != "HALLO" {
		t.Error("not both patches")
	}
	if !res.headerFixed || !checksumsRight(res.rom) || res.copier {
		t.Errorf("header: fixed %v, copier %v", res.headerFixed, res.copier)
	}
	// without the correction the result is the patches' and nothing else
	plain, err := patchROM(g, [][]byte{hack, second}, false)
	if err != nil || !bytes.Equal(plain.rom, translated) || plain.headerFixed {
		t.Errorf("uncorrected: %v", err)
	}
	// a copier's header goes first
	withHeader := append(make([]byte, 512), g...)
	res, err = patchROM(withHeader, [][]byte{hack}, true)
	if err != nil || !res.copier || len(res.rom) != 0x8000 || string(res.rom[0x134:0x138]) != "HACK" {
		t.Errorf("copier header: %v", err)
	}
	// the second patch in the first's place: it says which one failed
	res, err = patchROM(g, [][]byte{second, hack}, true)
	if err != errWrongROM || res.failedAt != 0 {
		t.Errorf("wrong order: %v at %d", err, res.failedAt)
	}
	res, err = patchROM(g, [][]byte{hack, second[:20]}, true)
	if err != errPatchDamaged || res.failedAt != 1 {
		t.Errorf("damaged second: %v at %d", err, res.failedAt)
	}
	if n := patchedName("/a/b/Game.v1.gbc"); n != "/a/b/Game.v1 (patched).gbc" {
		t.Error(n)
	}
}
