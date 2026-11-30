package main

import (
	"bytes"
	"crypto/md5"
	"os"
	"strconv"
	"testing"
)

// fixture: the two files the patches in testdata were made from and for, by xdelta3 3.0.11
// (lzma.xdelta: its usual settings, in 7 windows; plain.xdelta: -S none; djw.xdelta: -S djw;
// fgk.xdelta: -S fgk, which is not read) and bsdiff 4.3 (bsdiff.bdf).
func fixture() (src, dst []byte) {
	const n = 100000
	src = make([]byte, n)
	for i := range src {
		src[i] = byte(i*31 ^ (i>>5)*7 ^ i>>11)
	}
	dst = append([]byte(nil), src...)
	for k := 0; k < 40; k++ {
		o := k * 2503 % (n - 600)
		for j := 0; j < k*13%500+1; j++ {
			dst[o+j] = src[o+j] + byte(k+j)
		}
	}
	copy(dst[60000:64000], src[1000:5000])
	for i := 0; i < 3000; i++ {
		dst = append(dst, byte(i*5))
	}
	return src, dst
}

func testdata(t *testing.T, name string) []byte {
	d, err := os.ReadFile("testdata/" + name)
	if err != nil {
		t.Fatal(err)
	}
	return d
}

func TestXdeltaAndBDF(t *testing.T) {
	src, dst := fixture()
	for _, name := range []string{"lzma.xdelta", "plain.xdelta", "djw.xdelta", "bsdiff.bdf"} {
		p := testdata(t, name)
		out, err := applyPatch(src, p)
		if err != nil || !bytes.Equal(out, dst) {
			t.Errorf("%s: %v", name, err)
		}
		// cut anywhere, it is an error and not a crash
		for _, n := range []int{5, 9, 40, len(p) / 3, len(p) / 2, len(p) - 1} {
			if out, err := applyPatch(src, p[:n]); err == nil && bytes.Equal(out, dst) {
				t.Errorf("%s cut to %d bytes: no error", name, n)
			}
		}
	}
	if kind := patchKind(testdata(t, "lzma.xdelta")); kind != "xdelta" {
		t.Error(kind)
	}
	// xdelta's windows carry a checksum of the result: another ROM is noticed
	other := append([]byte(nil), src...)
	other[70000] ^= 1
	for _, name := range []string{"lzma.xdelta", "plain.xdelta", "djw.xdelta"} {
		if _, err := applyPatch(other, testdata(t, name)); err != errWrongROM {
			t.Errorf("%s on another ROM: %v", name, err)
		}
		if _, err := applyPatch(src[:50000], testdata(t, name)); err != errWrongROM {
			t.Errorf("%s on a shorter ROM: %v", name, err)
		}
	}
	if _, err := applyPatch(src, testdata(t, "fgk.xdelta")); err != errUnsupported {
		t.Errorf("fgk: %v", err)
	}
	// a DJW section changed anywhere is an error, not a crash or another file
	p := testdata(t, "djw.xdelta")
	for i := 20; i < len(p); i += 37 {
		bad := append([]byte(nil), p...)
		bad[i] ^= 0x10
		if out, err := applyPatch(src, bad); err == nil && !bytes.Equal(out, dst) {
			t.Errorf("djw.xdelta with byte %d changed: another file and no error", i)
		}
	}
}

func TestAPSGBA(t *testing.T) {
	src := pattern(0x28000, 50)
	dst := append(append([]byte(nil), src...), pattern(0x8000, 51)...) // 0x30000: three blocks
	dst[5], dst[0x10005], dst[0x27FFF] = dst[5]^0x55, dst[0x10005]^0xAA, dst[0x27FFF]^1
	p := append([]byte("APS1"), 0, 0, 0, 0, 0, 0, 0, 0)
	le.PutUint32(p[4:], uint32(len(src)))
	le.PutUint32(p[8:], uint32(len(dst)))
	block := func(d []byte, at int) []byte { b := make([]byte, 0x10000); copy(b, d[min(at, len(d)):]); return b }
	for at := 0; at < len(dst); at += 0x10000 {
		a, b := block(src, at), block(dst, at)
		p = le.AppendUint32(p, uint32(at))
		p = le.AppendUint16(p, crc16(a))
		p = le.AppendUint16(p, crc16(b))
		for i := range a {
			p = append(p, a[i]^b[i])
		}
	}
	if crc16([]byte("123456789")) != 0x29B1 {
		t.Error("CRC16")
	}
	out, err := applyPatch(src, p)
	if err != nil || !bytes.Equal(out, dst) {
		t.Fatal(err)
	}
	if _, err := applyPatch(dst, p); err != errWrongROM { // another size
		t.Errorf("on its result: %v", err)
	}
	other := append([]byte(nil), src...)
	other[0x10000] ^= 1
	if _, err := applyPatch(other, p); err != errWrongROM {
		t.Errorf("another ROM: %v", err)
	}
	same := append([]byte(nil), p...) // a patch that keeps the size, on its own result
	le.PutUint32(same[8:], uint32(len(src)))
	same = same[:12+2*(8+0x10000)]
	res, err := applyPatch(src, same)
	if err != nil {
		t.Fatal(err)
	}
	if _, err := applyPatch(res, same); err != errApplied {
		t.Errorf("applied twice: %v", err)
	}
	if _, err := applyPatch(src, p[:len(p)-1]); err != errPatchDamaged {
		t.Errorf("cut: %v", err)
	}
	bad := append([]byte(nil), p...)
	bad[12+8+100] ^= 1
	if _, err := applyPatch(src, bad); err != errPatchDamaged {
		t.Errorf("changed: %v", err)
	}
}

func TestAPSN64(t *testing.T) {
	src := pattern(0x1000, 52)
	copy(src[0x3C:], "NSM")
	p := append([]byte("APS10"), 1, 0)
	p = append(p, make([]byte, 50)...)
	p = append(p, 1)
	p = append(p, "NSM"...)
	p = append(p, src[0x10:0x18]...)
	p = append(p, 0, 0, 0, 0, 0)
	p = le.AppendUint32(p, 0x1100)
	p = append(le.AppendUint32(p, 0x200), 3, 7, 8, 9)   // three bytes
	p = append(le.AppendUint32(p, 0x10F0), 0, 0xEE, 16) // 16 x EE, in the part that is new
	want := append(append([]byte(nil), src...), make([]byte, 0x100)...)
	copy(want[0x200:], []byte{7, 8, 9})
	copy(want[0x10F0:], bytes.Repeat([]byte{0xEE}, 16))
	out, err := applyPatch(src, p)
	if err != nil || !bytes.Equal(out, want) {
		t.Fatal(err)
	}
	other := append([]byte(nil), src...)
	other[0x12] ^= 1
	if _, err := applyPatch(other, p); err != errWrongROM {
		t.Errorf("another ROM: %v", err)
	}
	if _, err := applyPatch(src, p[:len(p)-2]); err != errPatchDamaged {
		t.Errorf("cut: %v", err)
	}
	// without the N64 part it applies to anything
	q := append([]byte("APS10"), 0, 0)
	q = append(q, make([]byte, 50)...)
	q = le.AppendUint32(q, 0x800)
	q = append(le.AppendUint32(q, 4), 1, 0x42)
	if out, err := applyPatch(other, q); err != nil || len(out) != 0x800 || out[4] != 0x42 {
		t.Errorf("plain APS: %v", err)
	}
}

func TestPPF(t *testing.T) {
	src := pattern(0xA000, 53)
	want := append(append([]byte(nil), src...), 0, 0, 1, 2)
	copy(want[0x100:], []byte{9, 8, 7})
	desc := bytes.Repeat([]byte{' '}, 50)
	rec := func(p []byte, v int, at int, data, undo []byte) []byte {
		if v == 3 {
			p = le.AppendUint64(p, uint64(at))
		} else {
			p = le.AppendUint32(p, uint32(at))
		}
		p = append(append(p, byte(len(data))), data...)
		return append(p, undo...)
	}
	for name, c := range map[string]struct {
		v           int
		check, undo bool
	}{
		"PPF1":             {1, false, false},
		"PPF2":             {2, true, false},
		"PPF3":             {3, false, false},
		"PPF3 check":       {3, true, false},
		"PPF3 undo":        {3, false, true},
		"PPF3 check, undo": {3, true, true},
	} {
		p := append([]byte("PPF"), byte('0'+c.v), '0', byte(c.v-1))
		p = append(p, desc...)
		switch {
		case c.v == 2:
			p = le.AppendUint32(p, uint32(len(src)))
		case c.v == 3:
			p = append(p, 0, map[bool]byte{true: 1}[c.check], map[bool]byte{true: 1}[c.undo], 0)
		}
		if c.check {
			p = append(p, src[0x9320:0x9320+1024]...)
		}
		var u1, u2 []byte
		if c.undo {
			u1, u2 = src[0x100:0x103], []byte{0, 0}
		}
		p = rec(p, c.v, 0x100, []byte{9, 8, 7}, u1)
		p = rec(p, c.v, len(src)+2, []byte{1, 2}, u2)
		if c.v == 3 {
			p = append(p, "@BEGIN_FILE_ID.DIZtext@END_FILE_ID.DIZ"...)
			p = append(p, 4, 0, 0, 0)
		}
		out, err := applyPatch(src, p)
		if err != nil || !bytes.Equal(out, want) {
			t.Errorf("%s: %v", name, err)
			continue
		}
		if _, err := applyPatch(out, p); err != errApplied {
			t.Errorf("%s twice: %v", name, err)
		}
		other := append([]byte(nil), src...)
		other[0x9400] ^= 1
		if _, err := applyPatch(other, p); (err == errWrongROM) != c.check {
			t.Errorf("%s on another image: %v", name, err)
		}
		if _, err := applyPatch(src, p[:70]); err != errPatchDamaged && c.v != 1 {
			t.Errorf("%s cut: %v", name, err)
		}
	}
	if _, err := applyPatch(src, []byte("PPF40\x03")); err != errPatchDamaged {
		t.Errorf("PPF4: %v", err)
	}
}

func TestPMSR(t *testing.T) {
	p := append([]byte("PMSR"), 0, 0, 0, 1, 0, 0, 0, 16, 0, 0, 0, 2, 0xAB, 0xCD)
	if _, err := applyPatch(make([]byte, 0x1000), p); err != errWrongROM {
		t.Errorf("not Paper Mario: %v", err)
	}
	if kind := patchKind(p); kind != "Star Rod" {
		t.Error(kind)
	}
}

func TestRUP(t *testing.T) {
	number := func(p []byte, n int) []byte {
		var b []byte
		for ; n > 0; n >>= 8 {
			b = append(b, byte(n))
		}
		return append(append(p, byte(len(b))), b...)
	}
	// file: a file's part of a patch: its sizes and sums, what the longer of the two has beyond
	// the other, and the bytes that differ
	file := func(p, src, dst []byte) []byte {
		p = append(p, 1)
		p = append(number(p, 4), "name"...)
		p = append(p, 5)
		p = number(number(p, len(src)), len(dst))
		a, b := md5.Sum(src), md5.Sum(dst)
		p = append(append(p, a[:]...), b[:]...)
		n := min(len(src), len(dst))
		if len(src) != len(dst) {
			long, mode := dst, byte('A')
			if len(src) > len(dst) {
				long, mode = src, 'M'
			}
			p = number(append(p, mode), len(long)-n)
			for _, c := range long[n:] {
				p = append(p, c^0xFF)
			}
		}
		for i := 0; i < n; i++ {
			if src[i] != dst[i] {
				j := i
				for j < n && src[j] != dst[j] {
					j++
				}
				p = number(number(append(p, 2), i), j-i)
				for ; i < j; i++ {
					p = append(p, src[i]^dst[i])
				}
			}
		}
		return p
	}
	head := append([]byte("NINJA2"), make([]byte, 0x800-6)...)
	src := pattern(0x3000, 54)
	same := append([]byte(nil), src...)
	copy(same[0x10:], "changed")
	same[0x2FFF] ^= 0xFF
	longer := append(append([]byte(nil), same...), pattern(0x234, 55)...)
	shorter := same[:0x2800]
	other := pattern(0x3000, 56)
	for name, dst := range map[string][]byte{"same size": same, "longer": longer, "shorter": shorter} {
		// a patch for two ROMs: another one first, then this one
		p := file(append([]byte(nil), head...), other, pattern(0x3000, 57))
		p = append(file(p, src, dst), 0)
		out, err := applyPatch(src, p)
		if err != nil || !bytes.Equal(out, dst) {
			t.Errorf("%s: %v", name, err)
			continue
		}
		if _, err := applyPatch(dst, p); err != errApplied {
			t.Errorf("%s twice: %v", name, err)
		}
		if _, err := applyPatch(pattern(0x3000, 58), p); err != errWrongROM {
			t.Errorf("%s on another ROM: %v", name, err)
		}
		if _, err := applyPatch(src, p[:len(p)-3]); err != errPatchDamaged {
			t.Errorf("%s cut: %v", name, err)
		}
		bad := append([]byte(nil), p...)
		bad[len(bad)-2] ^= 1 // the last XOR byte
		if _, err := applyPatch(src, bad); err != errPatchDamaged {
			t.Errorf("%s changed: %v", name, err)
		}
	}
}

func TestEBP(t *testing.T) {
	rom := make([]byte, 0x100)
	p := append([]byte("PATCH"), ipsRecord(0x10, 1, 2, 3)...)
	p = append(p, `EOF{"patcher":"EBPatcher","title":"x"}`...)
	if out, err := applyPatch(rom, p); err != nil || out[0x11] != 2 || len(out) != 0x100 {
		t.Errorf("%v", err)
	}
}

// Whatever a file holds after a format's first bytes, applying it is an error at worst.
func TestGarbage(t *testing.T) {
	src, _ := fixture()
	for _, f := range formats {
		for seed := int64(0); seed < 30; seed++ {
			p := append([]byte(f.magic), pattern(int(seed*seed)*7, 60+seed)...)
			if f.name == "RUP" {
				p = append(append([]byte(f.magic), make([]byte, 0x800)...), pattern(300, 60+seed)...)
			}
			applyPatch(src, p)
		}
	}
}

// Every format has its own limit for the result; --max-size replaces them all.
func TestLimits(t *testing.T) {
	defer func() { maxPatchSize = 0 }()
	src, dst := fixture()
	huge := func(magic string, size int) []byte { // a UPS or BPS patch that announces a result of size
		b := append([]byte(magic), number(len(src))...)
		b = append(b, number(size)...)
		return sealed(append(b, number(0)...), src, nil)
	}
	for name, c := range map[string]struct {
		patch []byte
		over  bool
	}{
		"UPS at its limit":   {huge("UPS1", 512*mb), false},
		"UPS over it":        {huge("UPS1", 512*mb+1), true},
		"BPS over it":        {huge("BPS1", 512*mb+1), true},
		"APS (GBA) over it":  {append([]byte("APS1\xA0\x86\x01\x00\x01\x00\x00\x02"), make([]byte, 8+0x10000)...), true},
		"APS (GBA) under it": {append([]byte("APS1\xA0\x86\x01\x00\x00\x00\x00\x02"), make([]byte, 8+0x10000)...), false},
	} {
		if _, err := applyPatch(src, c.patch); (err == errPatchTooBig) != c.over {
			t.Errorf("%s: %v", name, err)
		}
	}
	for _, f := range formats {
		if f.limit <= 0 || f.limit > maxPatched {
			t.Errorf("%s: limit %d", f.name, f.limit)
		}
	}
	// the fixture's result is 103000 bytes
	for _, name := range []string{"lzma.xdelta", "plain.xdelta", "bsdiff.bdf"} {
		maxPatchSize = 102999
		if _, err := applyPatch(src, testdata(t, name)); err != errPatchTooBig {
			t.Errorf("%s with a limit one byte short: %v", name, err)
		}
		maxPatchSize = 103000
		if out, err := applyPatch(src, testdata(t, name)); err != nil || !bytes.Equal(out, dst) {
			t.Errorf("%s with a limit that just fits: %v", name, err)
		}
	}
	maxPatchSize = 0x100
	ips := append([]byte("PATCH"), ipsRecord(0x100, 1)...)
	if _, err := applyPatch(src[:0x100], append(ips, "EOF"...)); err != errPatchTooBig {
		t.Errorf("IPS growing past the limit: %v", err)
	}
}

// The limits advanced mode sets: taken all or none, and the standard ones come back.
func TestCustomLimits(t *testing.T) {
	defer resetLimits()
	src, dst := fixture()
	standard := func() (typed []string) {
		for _, f := range formats {
			typed = append(typed, strconv.Itoa(limitMB(f.limit)))
		}
		return typed
	}
	if bad := setLimits(standard()); bad != -1 || len(customLimits) != 0 || changedLimits() != "" {
		t.Errorf("the standard values typed in: %d, %v", bad, customLimits)
	}
	if limitOf(0) != 16*mb+0xFFFF {
		t.Error("the IPS limit lost its last 64KB")
	}
	typed := standard()
	typed[1], typed[6] = " 2048 ", "64" // BPS, APS (GBA)
	if bad := setLimits(typed); bad != -1 || limitOf(1) != 2048*mb || limitOf(6) != 64*mb || limitOf(2) != 512*mb {
		t.Errorf("two changed: %d, %v", bad, customLimits)
	}
	if c := changedLimits(); c != "BPS 2048 MB, APS (GBA) 64 MB" {
		t.Error(c)
	}
	p := append([]byte("APS1\xA0\x86\x01\x00\x01\x00\x00\x02"), make([]byte, 8+0x10000)...) // a result of 32 MB and a byte
	if _, err := applyPatch(src, p); err == errPatchTooBig {
		t.Error("APS (GBA) refused under the raised limit")
	}
	for _, v := range []string{"", "0", "-5", "12.5", "abc", "4097", "99999999999999999999"} {
		typed[3] = v
		if bad := setLimits(typed); bad != 3 || limitOf(1) != 2048*mb {
			t.Errorf("%q: %d, %v", v, bad, customLimits)
		}
	}
	typed[3] = "4096"
	if bad := setLimits(typed); bad != -1 || limitOf(3) != maxPatched {
		t.Errorf("the most there is: %d", bad)
	}
	// lowered, a limit refuses what the standard one lets through
	typed = standard()
	typed[3] = "1"
	setLimits(typed)
	if out, err := applyPatch(src, testdata(t, "lzma.xdelta")); err != nil || !bytes.Equal(out, dst) {
		t.Errorf("103000 bytes under a limit of 1 MB: %v", err)
	}
	big := append(append([]byte(nil), dst...), make([]byte, mb)...)
	if _, err := applyPatch(src, makeUPS(src, big)); err != nil {
		t.Errorf("another format is not affected: %v", err)
	}
	resetLimits()
	if _, err := applyPatch(src, p); err != errPatchTooBig || limitOf(1) != 512*mb {
		t.Errorf("after the reset: %v", err)
	}
}
