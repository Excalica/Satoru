package main

import (
	"bytes"
	"strings"
	"testing"
)

// Switched off while Satoru wrote a save with SuperFW's Direct-Save: at any block of 512 bytes, the save is the new one, all of it.
func TestDirectSave(t *testing.T) {
	one, _ := importSave(nil, saveGame(0x1B, 2, "ONE"), pattern(0x2000, 1), importOptions{}, noon)
	two, _ := importSave(one.file, saveGame(0x1B, 2, "TWO"), pattern(0x2000, 2), importOptions{}, noon)
	old, want := append(one.file, make([]byte, 0x10000)...), two.file
	copy(want[0xE000:], pattern(0x2000, 3))
	head := make([]byte, 160)
	le.PutUint32(head, sdMagic)
	le.PutUint32(head[8:], 16)
	start, sectors := append([]byte(nil), old...), []int{}
	for i := 0; i < 16; i++ {
		a, b := old[i*sdSector:(i+1)*sdSector], want[i*sdSector:(i+1)*sdSector]
		le.PutUint32(head[12+4*i:], sdSum(a))
		le.PutUint32(head[76+4*i:], sdSum(b))
		if !bytes.Equal(a, b) {
			copy(start[(16+len(sectors))*sdSector:], b)
			sectors = append(sectors, i)
			le.PutUint32(head[4:], le.Uint32(head[4:])|1<<i)
		}
	}
	if len(sectors) < 3 {
		t.Fatalf("only sectors %v differ", sectors)
	}
	le.PutUint32(head[140:], sdSum(head))
	noHead := append([]byte(nil), start...)
	copy(start[sdHead:], head)
	if !bytes.Equal(finishSD(noHead), noHead) {
		t.Error("nothing to finish, and it is another file")
	}
	for cut := 0; cut <= 8*len(sectors); cut++ {
		file := append([]byte(nil), start...)
		for b := 0; b < cut; b++ {
			at := sectors[b/8]*sdSector + b%8*512
			copy(file[at:at+512], want[at:at+512])
		}
		got := finishSD(file)
		if !bytes.Equal(got[:0x10000], want) || le.Uint32(got[sdHead:]) != 0 {
			t.Errorf("after %d blocks: not the new save", cut)
		}
		if x, err := exportSave(file, saveGame(0x1B, 2, "TWO"), true, noon); err != nil || !bytes.Equal(x.plain, pattern(0x2000, 2)) {
			t.Errorf("after %d blocks: not the new game's save (%v)", cut, err)
		}
		// changed since then, in a sector of its own: it stays as it is
		file[7*sdSector]++
		if got = finishSD(file); !bytes.Equal(got[:0x10000], file[:0x10000]) || le.Uint32(got[sdHead:]) != 0 {
			t.Errorf("after %d blocks, and changed: not as it was", cut)
		}
	}
	// an import into it: nothing is left that Satoru could put over it, and the file given is not changed
	file := append([]byte(nil), start...)
	three, err := importSave(file, saveGame(0x1B, 2, "THREE"), pattern(0x2000, 4), importOptions{}, noon)
	if err != nil || le.Uint32(three.file[sdHead:]) != 0 || !bytes.Equal(file, start) {
		t.Errorf("import: %v, new data left, or the old file is another one", err)
	}
	for i, n := range []string{"ONE", "TWO", "THREE"} {
		if x, err := exportSave(three.file, saveGame(0x1B, 2, n), true, noon); err != nil || !bytes.Equal(x.plain, pattern(0x2000, []int64{1, 2, 4}[i])) {
			t.Errorf("import: %s is not there (%v)", n, err)
		}
	}
	// any other file stays as it is: a byte of the new data is wrong, or one of the last sector, as if it was being written
	for _, at := range []int{16*sdSector + 5, sdHead, sdHead + 5, sdHead + 20, sdHead + 100, sdHead + 141} {
		file := append([]byte(nil), start...)
		file[at]++
		if !bytes.Equal(finishSD(file), file) {
			t.Errorf("byte %x: damaged new data were used", at)
		}
	}
}

// Only with the SuperChis build there is something more to do on the cart.
func TestDoneNote(t0 *testing.T) {
	other := append(make([]byte, 100), "FLASH1M_V102 SRAM_V113"...)
	superChis := append(make([]byte, 100), "FLASH1M_V103"...)
	defer setLang(langNow)
	for l := range langs {
		setLang(l)
		if doneNote(other) != "" || !strings.Contains(doneNote(superChis), "SuperFW") {
			t0.Error(l, doneNote(other), doneNote(superChis))
		}
		r := bulkReport{emu: superChis}
		if r.note() != "" {
			t0.Error(l, "no new ROM, and", r.note())
		}
		r.Items = []bulkItem{{Result: bulkPlain}}
		if r.note() != doneNote(superChis) {
			t0.Error(l, r.note())
		}
	}
}
