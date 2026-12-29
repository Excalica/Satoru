package main

import (
	"bytes"
	"errors"
	"fmt"
	"os"
	"path/filepath"
	"reflect"
	"runtime"
	"slices"
	"strings"
	"syscall"
	"testing"
)

// tree: these files (path with /, what is in them) in a new folder
func tree(t0 *testing.T, files map[string][]byte) string {
	dir := t0.TempDir()
	for name, d := range files {
		p := filepath.Join(dir, filepath.FromSlash(name))
		if err := os.MkdirAll(filepath.Dir(p), 0o755); err != nil {
			t0.Fatal(err)
		}
		if err := os.WriteFile(p, d, 0o644); err != nil {
			t0.Fatal(err)
		}
	}
	return dir
}

func outs(r bulkReport, what bulkResult) (l []string) {
	for _, i := range r.Items {
		if i.Result == what {
			l = append(l, filepath.ToSlash(i.In))
		}
	}
	return l
}

func same(t0 *testing.T, what string, got []string, want ...string) {
	if !slices.Equal(got, want) {
		t0.Errorf("%s: %q, not %q", what, got, want)
	}
}

// TestBulkScan: the games of all folders, however deep, and nothing else; names that are there twice; not the folder of the results.
func TestBulkScan(t0 *testing.T) {
	x := []byte("x")
	in := tree(t0, map[string][]byte{"b.gb": x, "a.GBC": x, "GB/Tetris.gb": x, "GB/tetris.gbc": x, "GB/TETRIS.sgb": x, "GB/Tetris (GBC).gb": x, "GBC/J/Deep/er/z.cgb": x, "GBC/s.gbx": x,
		"GB/Tetris.sav": x, "GB/read.txt": x, "GB/more.zip": x, "GB/._Tetris.gb": x, "GB/Real.gba": x, "Done/old.gb": x, "GBC/J/Done/new.gb": x, "$RECYCLE.BIN/x.gb": x, "noext": x})
	files, bad, err := bulkScan(in, filepath.Join(in, "Done"))
	if err != nil || len(bad) != 0 {
		t0.Fatal(err, bad)
	}
	var got []string
	for _, f := range files {
		got = append(got, filepath.ToSlash(f.In)+">"+filepath.ToSlash(f.Out))
	}
	same(t0, "games", got, "GB/TETRIS.sgb>GB/TETRIS (SGB).gba", "GB/Tetris (GBC).gb>GB/Tetris (GBC).gba", "GB/Tetris.gb>GB/Tetris (GB).gba", "GB/tetris.gbc>GB/tetris (GBC 2).gba",
		"GBC/J/Deep/er/z.cgb>GBC/J/Deep/er/z.gba", "GBC/J/Done/new.gb>GBC/J/Done/new.gba", "GBC/s.gbx>GBC/s.gba", "a.GBC>a.gba", "b.gb>b.gba")
	if s := bulkFound(files); s != fmt.Sprintf(bulkT().found, 9, 5) {
		t0.Error(s)
	}
	if _, _, err := bulkScan(filepath.Join(in, "b.gb"), ""); err != errBulkFolder {
		t0.Error("a file is a folder:", err)
	}
	if _, _, err := bulkScan(filepath.Join(in, "nowhere"), ""); !errors.As(err, new(bulkReadError)) {
		t0.Error("a folder that is not there:", err)
	}
	if runtime.GOOS != "windows" {
		link := filepath.Join(t0.TempDir(), "link")
		if os.Symlink(in, link) == nil {
			if l, _, err := bulkScan(link, ""); err != nil || len(l) != 10 {
				t0.Error("through a link:", len(l), err)
			}
		}
	}
	if o := bulkOut(in); o != in+" (Satoru)" {
		t0.Error(o)
	}
}

// TestBulk: the ROMs are those that single games get, in folders as the games', and what goes wrong stops nothing else.
func TestBulk(t0 *testing.T) {
	emu := fakeEmu(0x9000)
	one, two, three := saveGame(0x1B, 2, "ONE"), saveGame(0x19, 0, "TWO"), saveGame(0x01, 0, "THREE")
	size := append([]byte(nil), two...)
	size[0x148] = 0x20
	in := tree(t0, map[string][]byte{"one.gb": one, "A/two.gbc": two, "A/B/C/three.gb": three, "A/B/broken.gb": []byte("no game"), "A/size.gb": size})
	out := filepath.Join(in, "out", "roms")
	run := func(change func(*bulkJob)) bulkReport {
		j := bulkJob{Emu: emu, In: in, Out: out, Translate: true}
		if change != nil {
			change(&j)
		}
		return bulk(j)
	}
	var said []string
	r := run(func(j *bulkJob) {
		j.Progress = func(done, all int, name string) bool {
			said = append(said, fmt.Sprintf("%d/%d", done, all))
			return true
		}
	})
	if r.Err != nil || r.Stopped || !r.Other {
		t0.Fatal(r.Err, r.Stopped, r.Other)
	}
	same(t0, "progress", said, "0/5", "1/5", "2/5", "3/5", "4/5", "5/5")
	same(t0, "made", outs(r, bulkPlain), "A/B/C/three.gb", "A/two.gbc", "one.gb")
	same(t0, "failed", outs(r, bulkFailed), "A/B/broken.gb", "A/size.gb")
	for name, g := range map[string][]byte{"one.gba": one, "A/two.gba": two, "A/B/C/three.gba": three} {
		want, _ := buildNamed(emu, [][]byte{g}, nil)
		if got, err := os.ReadFile(filepath.Join(out, filepath.FromSlash(name))); err != nil || !bytes.Equal(got, want) {
			t0.Error(name, "is not the ROM a single game gets", err)
		}
	}
	if left, _ := filepath.Glob(filepath.Join(out, "A", "*.part")); len(left) != 0 {
		t0.Error("half a file is left:", left)
	}
	if s := r.text(); !strings.Contains(s, filepath.FromSlash("A/B/broken.gb")+": ") || !strings.Contains(s, "32") || strings.Contains(s, "%!") {
		t0.Error(s)
	}
	path, err := r.save()
	if d, e := os.ReadFile(path); err != nil || e != nil || !bytes.HasPrefix(d, []byte("\xEF\xBB\xBF")) || bytes.Count(d, []byte("\n")) != bytes.Count(d, []byte("\r\n")) {
		t0.Error("the list:", err, e)
	}

	// Again: they are there. With Overwrite they are made anew, but another file of that name stays.
	other := filepath.Join(out, "one.gba")
	if err := os.WriteFile(other, bytes.Repeat([]byte("other"), 100), 0o644); err != nil {
		t0.Fatal(err)
	}
	if err := os.WriteFile(filepath.Join(out, "A", "two.gba"), append(append([]byte(nil), emu...), 1, 2, 3), 0o644); err != nil {
		t0.Fatal(err)
	}
	r = run(nil)
	same(t0, "there", outs(r, bulkThere), "A/B/C/three.gb", "one.gb")
	same(t0, "out of date", outs(r, bulkOld), "A/two.gbc")
	r = run(func(j *bulkJob) { j.Overwrite = true })
	same(t0, "made anew", outs(r, bulkPlain), "A/B/C/three.gb", "A/two.gbc")
	same(t0, "not touched", outs(r, bulkThere), "one.gb")
	if d, _ := os.ReadFile(other); !bytes.HasPrefix(d, []byte("other")) {
		t0.Error("another file was replaced")
	}
	want, _ := buildNamed(emu, [][]byte{two}, nil)
	if d, _ := os.ReadFile(filepath.Join(out, "A", "two.gba")); !bytes.Equal(d, want) {
		t0.Error("two.gba was not made anew")
	}

	// What the window can say before: one.gba is another file, three.gba and two.gba are there.
	look := func(more func(*bulkJob)) []bulkSeen {
		files, _, err := bulkScan(in, out)
		j := bulkJob{Emu: emu, In: in, Out: out}
		if more != nil {
			more(&j)
		}
		seen, ok := bulkLook(j, files)
		if err != nil || ok != (more == nil) || len(seen) != 5 {
			t0.Fatal(err, ok, len(seen))
		}
		return seen
	}
	look(func(j *bulkJob) {
		j.Workers = 1
		j.Progress = func(done, all int, name string) bool { return done < 2 }
	})
	total := func(seen []bulkSeen, translate, only, overwrite bool) string {
		roms, translated, there, old, size := bulkTotal(seen, translate, only, overwrite)
		return fmt.Sprint(roms, translated, there, old, (size-int64(translated*bulkMore))/int64(max(roms, 1)))
	}
	each := fmt.Sprint(len(emu) + 0x10000 + bulkRoom)
	seen := look(nil)
	if s := total(seen, true, false, false); s != "0 0 3 0 0" {
		t0.Error("nothing to do:", s)
	}
	if s := total(seen, true, false, true); s != "2 0 1 0 "+each {
		t0.Error("two to replace:", s)
	}
	if s := total(seen, true, true, true); s != "0 0 0 0 0" {
		t0.Error("none has a translation:", s)
	}

	// Only games with a translation, and one whose translation does not pass its check.
	out = filepath.Join(in, "only")
	r = run(func(j *bulkJob) { j.Only = true })
	same(t0, "left out", outs(r, bulkLeftOut), "A/B/C/three.gb", "A/two.gbc", "one.gb")
	if _, err := os.Stat(out); err == nil {
		t0.Error("a folder for nothing")
	}
	was := trFind
	defer func() { trFind = was }()
	trFind = func(e, g []byte) (*trInfo, trWhy) { return &trInfo{"X", &trTempo{50, 60}, nil}, trYes }
	if s := total(look(nil), true, true, false); s != "3 3 0 0 "+each {
		t0.Error("three translations:", s)
	}
	if s := total(look(nil), false, false, false); s != "3 0 0 0 "+each {
		t0.Error("three without:", s)
	}
	r = run(nil)
	same(t0, "made without", outs(r, bulkPlain), "A/B/C/three.gb", "A/two.gbc", "one.gb")
	if s := r.text(); strings.Count(s, bulkT().check) != 3 || strings.Contains(s, "60 %") {
		t0.Error(s)
	}
	trFind = func(e, g []byte) (*trInfo, trWhy) {
		if string(g[0x134:0x137]) == "ONE" {
			panic("BAD GAME")
		}
		return nil, trNoGame
	}
	out = filepath.Join(in, "bad")
	if s := total(look(nil), true, false, false); s != "2 0 0 0 "+each {
		t0.Error("a bad game stops the others:", s)
	}
	r = run(nil)
	same(t0, "beside the bad one", outs(r, bulkPlain), "A/B/C/three.gb", "A/two.gbc")
	if s := r.text(); r.Err != nil || r.Stopped || r.count(bulkFailed) != 3 || !strings.Contains(s, "one.gb: BAD GAME") {
		t0.Error(s)
	}
	trFind = was

	// Stopped after two, one at a time; and a place that takes nothing: it says why, and does not speak of a full disk.
	out = filepath.Join(in, "stopped")
	r = run(func(j *bulkJob) {
		j.Workers = 1
		j.Progress = func(done, all int, name string) bool { return done < 2 }
	})
	if !r.Stopped || r.Err != nil || r.count(bulkNot) != 3 || !strings.HasPrefix(r.short(), bulkT().stopped) {
		t0.Error("stopped:", r.short())
	}
	r = run(func(j *bulkJob) { j.Progress = func(int, int, string) bool { return false } })
	if !r.Stopped || r.count(bulkNot) != 5 {
		t0.Error("stopped at once:", r.short())
	}
	out = filepath.Join(in, "file")
	if err := os.WriteFile(out, []byte("x"), 0o644); err != nil {
		t0.Fatal(err)
	}
	r = run(func(j *bulkJob) { j.Workers = 1 })
	if r.Err != nil || r.Disk || r.Write == nil || strings.Contains(r.short(), bulkT().disk) || !strings.Contains(r.short(), shortError(r.Write)) || r.count(bulkFailed) != 5 {
		t0.Error("no disk:", r.short())
	}

	// What it does not begin with.
	for name, c := range map[string]struct {
		emu []byte
		in  string
		err error
	}{"no Satoru": {one, in, errBulkEmu}, "with a game": {append(append([]byte(nil), emu...), one...), in, errBulkEmu}, "no folder": {emu, filepath.Join(in, "one.gb"), errBulkFolder}, "empty": {emu, t0.TempDir(), errBulkNone}} {
		if r := bulk(bulkJob{Emu: c.emu, In: c.in, Out: out}); r.Err != c.err || r.short() == "" {
			t0.Error(name, r.Err, r.short())
		}
	}
}

// TestBulkOld: a ROM that is there is only right if it would be the same now. If not it is left alone, too, but that is said.
func TestBulkOld(t0 *testing.T) {
	emu := fakeEmu(0x29000) // (three parts of bulkState)
	copy(emu[0x18000:], "SLAY\x00\x00\x00\x00\x00\x00\x00\x00")
	odd := saveGame(0x19, 0, "ODD")
	odd[0x14D]++                    // a header that is not in order
	low := saveGame(0x01, 0, "LOW") // one with its header somewhere else, which gets its file's name (fileTitle)
	copy(low[0x84:], low[0x104:0x150])
	clear(low[0x104:0x134])
	twice := saveGame(0x19, 0, "TWICE") // and one that has it a second time, before it (Story of Lasama)
	copy(twice[0x80:], twice[0x100:0x150])
	in := tree(t0, map[string][]byte{"one.gb": saveGame(0x1B, 2, "ONE"), "A/two.gbc": saveGame(0x19, 0, "TWO"), "odd.gb": odd, "no title.gb": low, "twice.gb": twice})
	out := in + " done"
	defer os.RemoveAll(out)
	run := func(emu []byte, overwrite bool) bulkReport {
		return bulk(bulkJob{Emu: emu, In: in, Out: out, Translate: true, Overwrite: overwrite})
	}
	all := []string{"A/two.gbc", "no title.gb", "odd.gb", "one.gb", "twice.gb"}
	if r := run(emu, false); r.count(bulkPlain) != len(all) {
		t0.Fatal(r.text())
	}
	check := func(what string, emu []byte, want ...string) {
		t0.Helper()
		r := run(emu, false)
		same(t0, what, outs(r, bulkOld), want...)
		if r.count(bulkThere)+len(want) != len(all) || strings.Contains(r.short(), "--overwrite") != (len(want) > 0) {
			t0.Error(what, r.short())
		}
		files, _, _ := bulkScan(in, out)
		seen, _ := bulkLook(bulkJob{Emu: emu, In: in, Out: out}, files)
		if _, _, there, old, _ := bulkTotal(seen, true, false, false); there != len(all) || old != len(want) {
			t0.Error(what, "bulkTotal:", there, old)
		}
		if roms, _, there, old, _ := bulkTotal(seen, true, false, true); roms != len(all) || there != 0 || old != 0 {
			t0.Error(what, "bulkTotal, to be replaced:", roms, there, old)
		}
	}
	check("the same", emu)
	for _, at := range []int{0x100, 0x18000, 0x1800C, 0x28FFF} { // one byte is enough, wherever it is
		other := append([]byte(nil), emu...)
		other[at] ^= 1
		if at == 0x18000 {
			other[at] ^= 1
			other[at+16] ^= 1
		}
		check(fmt.Sprintf("another Satoru file, %#x", at), other, all...)
	}
	check("a longer one", append(append([]byte(nil), emu...), make([]byte, 0x1000)...), all...)
	check("a shorter one", emu[:0x28000], all...)

	// With names for Satoru's list between the two (names.go)
	named := append([]byte(nil), emu...)
	copy(named[0x20000:], namesMagic[:14])
	check("before there were names", named, all...)
	run(named, true)
	check("with names", named)
	if d, err := os.ReadFile(filepath.Join(out, "no title.gba")); err != nil || !bytes.HasPrefix(d[len(named):], []byte(namesMagic[:14])) {
		t0.Error("there are no names in it:", err)
	}
	run(emu, true)

	// A copy that was broken off
	two := filepath.Join(out, "A", "two.gba")
	whole, _ := os.ReadFile(two)
	if err := os.WriteFile(two, whole[:len(whole)-1], 0o644); err != nil {
		t0.Fatal(err)
	}
	check("not whole", emu, "A/two.gbc")
	run(emu, true)

	// Another game under the same name
	if err := os.WriteFile(filepath.Join(in, "one.gb"), saveGame(0x1B, 2, "ONE V2"), 0o644); err != nil {
		t0.Fatal(err)
	}
	check("another game", emu, "one.gb")
	same(t0, "renewed", outs(run(emu, true), bulkPlain), all...)
	check("all are new", emu)

	// There is a translation now, for all of them. Its ROMs have names of their own (trName): those that are there are not out of date.
	// (None passes its check here: what is not there is made as always, and that is there.)
	defer func() { trFind = trLookup }()
	trFind = func(e, g []byte) (*trInfo, trWhy) { return &trInfo{"X", &trTempo{50, 60}, nil}, trYes }
	translated := func(what string, there, old int, want ...string) {
		t0.Helper()
		r := run(emu, false)
		same(t0, what, outs(r, bulkOld), want...)
		if r.count(bulkThere)+len(want) != len(all) || strings.Count(r.text(), bulkT().check) != len(all)-there {
			t0.Error(what, r.text())
		}
		files, _, _ := bulkScan(in, out)
		seen, _ := bulkLook(bulkJob{Emu: emu, In: in, Out: out}, files)
		if roms, tr, th, ol, _ := bulkTotal(seen, true, false, false); roms != len(all)-there || tr != roms || th != there || ol != old {
			t0.Error(what, "bulkTotal:", roms, tr, th, ol)
		}
		if roms, tr, th, ol, _ := bulkTotal(seen, false, false, false); roms != 0 || tr != 0 || th != len(all) || ol != 0 {
			t0.Error(what, "bulkTotal without:", roms, tr, th, ol)
		}
	}
	translated("a translation", 0, 0)
	d, err := os.ReadFile(filepath.Join(out, "one.gba"))
	if err != nil {
		t0.Fatal(err)
	}
	path := filepath.Join(out, "one-tl.gba")
	put := func(d []byte) {
		if err := os.WriteFile(path, d, 0o644); err != nil {
			t0.Fatal(err)
		}
	}
	put(d)
	translated("one without, under that name", 1, 1, "one.gb")
	d[0x18004], d[0x18008], d[0x1800B] = 2, 0x20, 8 // (its note in the Satoru file is all that differs there)
	put(trRoom(d))
	translated("one has it", 1, 0)
	if err := os.Truncate(path, int64(len(d)+100)); err != nil {
		t0.Fatal(err)
	}
	translated("its end is missing", 1, 1, "one.gb")
}

// TestBulkTag: a translated ROM is told by its name (trTag), lies beside the one without, and takes the name and the place of no other.
func TestBulkTag(t0 *testing.T) {
	emu := fakeEmu(0x29000)
	copy(emu[0x18000:], "SLAY\x00\x00\x00\x00\x00\x00\x00\x00")
	defer func() { trFind, trMake = trLookup, trTranslate }()
	trFind = func(e, g []byte) (*trInfo, trWhy) {
		if g[0x134] == 'N' {
			return nil, trNoGame
		}
		return &trInfo{"X", &trTempo{50, 60}, nil}, trYes
	}
	make1 := func(g []byte) []byte {
		rom := append(append([]byte(nil), emu...), g...)
		rom[0x18004], rom[0x18008], rom[0x1800B] = 1, 0x20, 8
		return rom
	}
	trMake = func(e, g []byte, _ func(float64)) ([]byte, error) {
		if g[0x134] == 'B' {
			return nil, errors.New("not the same")
		}
		return make1(g), nil
	}
	long := strings.Repeat("l", 251)
	type rom struct{ title, with, without string } // the game, and its ROM's names
	games := map[string]rom{
		"Game.gb":                     {"GAME", "Game-tl.gba", "Game.gba"},
		"No.gb":                       {"NO", "No.gba", "No.gba"},    // there is none for it
		"Bad.gb":                      {"BAD", "Bad.gba", "Bad.gba"}, // it does not pass its check
		"Dr. X v1.2 [!].gbc":          {"DRX", "Dr. X v1.2 [!]-tl.gba", "Dr. X v1.2 [!].gba"},
		"Gr\u00f6\u00dfe & \u91d1.gb": {"GOLD", "Gr\u00f6\u00dfe & \u91d1-tl.gba", "Gr\u00f6\u00dfe & \u91d1.gba"},
		"Foo-tl.gb":                   {"NO FOO", "Foo-tl.gba", "Foo-tl.gba"}, // another game has that name
		"Foo.gb":                      {"FOO", "Foo (GB)-tl.gba", "Foo.gba"},
		"Own-tl.gb":                   {"OWN", "Own-tl.gba", "Own-tl.gba"}, // never twice
		"A/Same.gb":                   {"SAME", "A/Same (GB)-tl.gba", "A/Same (GB).gba"},
		"A/Same.gbc":                  {"SAME C", "A/Same (GBC)-tl.gba", "A/Same (GBC).gba"},
		long + ".gb":                  {"LONG", long[3:] + "-tl.gba", long + ".gba"},
	}
	in, data, all := t0.TempDir(), map[string][]byte{}, []string{}
	for name, g := range games {
		data[name] = saveGame(0x19, 0, g.title)
		path := filepath.Join(in, filepath.FromSlash(name))
		if err := os.MkdirAll(filepath.Dir(path), 0o755); err != nil {
			t0.Fatal(err)
		}
		if err := os.WriteFile(path, data[name], 0o644); err != nil {
			t0.Fatal(err)
		}
		all = append(all, name)
	}
	slices.Sort(all)
	out := filepath.Join(t0.TempDir(), "o")
	run := func(change func(*bulkJob)) (bulkReport, map[string]string) {
		j := bulkJob{Emu: emu, In: in, Out: out, Translate: true}
		if change != nil {
			change(&j)
		}
		r, names := bulk(j), map[string]string{}
		for _, i := range r.Items {
			names[filepath.ToSlash(i.In)] = filepath.ToSlash(i.Out)
		}
		return r, names
	}
	holds := func(what, name string, want []byte) {
		t0.Helper()
		if got, err := os.ReadFile(filepath.Join(out, filepath.FromSlash(name))); err != nil || !bytes.Equal(got, want) {
			t0.Errorf("%s: %q is another ROM (%v)", what, name, err)
		}
	}
	plain := func(name string) []byte { d, _ := buildNamed(emu, [][]byte{data[name]}, nil); return d }
	has := func(name string) bool { return !strings.ContainsAny(games[name].title[:1], "NB") }

	files, _, _ := bulkScan(in, out)
	seen, _ := bulkLook(bulkJob{Emu: emu, In: in, Out: out}, files)
	if roms, tr, there, old, _ := bulkTotal(seen, true, false, false); roms != len(games) || tr != len(games)-2 || there != 0 || old != 0 {
		t0.Error("bulkTotal:", roms, tr, there, old)
	}
	r, names := run(nil)
	text := r.text()
	for name, g := range games {
		if names[name] != g.with {
			t0.Errorf("%q became %q, not %q", name, names[name], g.with)
		}
		if !strings.Contains(text, "  "+filepath.FromSlash(g.with)+"\n") && !strings.Contains(text, "  "+filepath.FromSlash(g.with)+": ") {
			t0.Errorf("%q is not in the list", g.with)
		}
		if has(name) {
			holds("translated", g.with, trRoom(make1(data[name])))
		} else {
			holds("made as always", g.with, plain(name))
		}
	}
	if r.count(bulkTranslated) != len(games)-3 || r.count(bulkPlain) != 3 || len(r.LeftTr)+len(r.Left) != 0 {
		t0.Error(text)
	}

	// Without translations into the same folder: all of the others are left as they are.
	r, names = run(func(j *bulkJob) { j.Translate = false })
	for name, g := range games {
		if names[name] != g.without {
			t0.Errorf("without: %q became %q, not %q", name, names[name], g.without)
		}
		if has(name) {
			holds("still there", g.with, trRoom(make1(data[name])))
		}
		if g.with != g.without || !has(name) {
			holds("beside it", g.without, plain(name))
		}
	}
	same(t0, "there already", outs(r, bulkThere), "Bad.gb", "Foo-tl.gb", "No.gb", "Own-tl.gb")
	r, _ = run(nil)
	if r.count(bulkThere) != len(games) || len(r.LeftTr)+len(r.Left) != 0 {
		t0.Error("again:", r.text())
	}
	r, _ = run(func(j *bulkJob) { j.Overwrite = true })
	if r.count(bulkTranslated) != len(games)-3 || r.count(bulkPlain) != 3 {
		t0.Error("made anew:", r.text())
	}
	holds("the one without stays", "Game.gba", plain("Game.gb"))

	// A translated ROM from before there was a trTag: it is named, and left alone. So is a file that is no ROM of this program.
	before := trRoom(make1(data["Game.gb"]))
	if err := os.WriteFile(filepath.Join(out, "Game.gba"), before, 0o644); err != nil {
		t0.Fatal(err)
	}
	if err := os.WriteFile(filepath.Join(out, "Foo (GB)-tl.gba"), []byte("mine"), 0o644); err != nil {
		t0.Fatal(err)
	}
	r, _ = run(func(j *bulkJob) { j.Overwrite = true })
	same(t0, "left from before", r.LeftTr, "Game.gba")
	if s := r.text(); !strings.HasSuffix(s, bulkT().hBeforeTr+": 1\n  Game.gba\n"+bulkT().saveToo+"\n") || !strings.Contains(s, "Foo (GB)-tl.gba: "+bulkT().other) {
		t0.Error(s)
	}
	holds("from before", "Game.gba", before)
	holds("not of this program", "Foo (GB)-tl.gba", []byte("mine"))

	// A second game of the same name comes: both ROMs of the first are from before then.
	if err := os.WriteFile(filepath.Join(in, "Game.gbc"), saveGame(0x19, 0, "GAME C"), 0o644); err != nil {
		t0.Fatal(err)
	}
	r, names = run(nil)
	if names["Game.gb"] != "Game (GB)-tl.gba" || names["Game.gbc"] != "Game (GBC)-tl.gba" {
		t0.Error("two of one name:", names["Game.gb"], names["Game.gbc"])
	}
	same(t0, "left by the first", r.Left, "Game.gba", "Game-tl.gba")
}

// TestTag: the same for a single game on the command line. A name that is given stays as it is.
func TestTag(t0 *testing.T) {
	if hasDialogs {
		t0.Skip("this would open the window")
	}
	emu := fakeEmu(0x29000)
	copy(emu[0x18000:], "SLAY\x00\x00\x00\x00\x00\x00\x00\x00")
	defer func() { trFind, trMake = trLookup, trTranslate }()
	slow := 50.0
	trFind = func(e, g []byte) (*trInfo, trWhy) {
		if g[0x134] == 'N' {
			return nil, trNoGame
		}
		return &trInfo{"X", &trTempo{slow, 60}, nil}, trYes
	}
	trMake = func(e, g []byte, _ func(float64)) ([]byte, error) {
		return append(append([]byte(nil), e...), g...), nil
	}
	dir := t0.TempDir()
	p := func(name string) string { return filepath.Join(dir, name) }
	for name, d := range map[string][]byte{"satoru.gba": emu, "My Game v1.0.gb": saveGame(0x19, 0, "GAME"), "No.gb": saveGame(0x19, 0, "NO")} {
		if err := os.WriteFile(p(name), d, 0o644); err != nil {
			t0.Fatal(err)
		}
	}
	for _, c := range []struct {
		args []string
		slow float64
		want string
	}{
		{[]string{"My Game v1.0.gb"}, 50, "My Game v1.0-tl.gba"},
		{[]string{"My Game v1.0.gb"}, 60, "My Game v1.0.gba"}, // nothing gained: not translated unless it is asked for
		{[]string{"My Game v1.0.gb", "--translator"}, 60, "My Game v1.0-tl.gba"},
		{[]string{"My Game v1.0.gb", "--no-translator"}, 50, "My Game v1.0.gba"},
		{[]string{"No.gb", "--translator"}, 50, "No.gba"},
		{[]string{"My Game v1.0.gb", "No.gb"}, 50, "compilation.gba"},
		{[]string{"My Game v1.0.gb", "-o", "given.gba"}, 50, "given.gba"},
	} {
		args := []string{p("satoru.gba")}
		for _, a := range c.args {
			if strings.HasPrefix(a, "-") {
				args = append(args, a)
			} else {
				args = append(args, p(a))
			}
		}
		slow = c.slow
		if n := run(args); n != 0 {
			t0.Error(c.args, "ends with", n)
		}
		roms, _ := filepath.Glob(p("*.gba"))
		var made []string
		for _, r := range roms {
			if n := filepath.Base(r); n != "satoru.gba" {
				made = append(made, n)
				os.Remove(r)
			}
		}
		same(t0, strings.Join(c.args, " "), made, c.want)
	}
}

// TestBulkSameName: a game that is put beside another of the same name later gets its ROM, too.
func TestBulkSameName(t0 *testing.T) {
	emu, color, grey := fakeEmu(0x9000), saveGame(0x1B, 2, "COLOR"), saveGame(0x19, 0, "GREY")
	in := tree(t0, map[string][]byte{"Game.gbc": color})
	out := in + " done"
	defer os.RemoveAll(out)
	job := bulkJob{Emu: emu, In: in, Out: out}
	same(t0, "alone", outs(bulk(job), bulkPlain), "Game.gbc")
	if err := os.WriteFile(filepath.Join(in, "Game.gb"), grey, 0o644); err != nil {
		t0.Fatal(err)
	}
	same(t0, "both", outs(bulk(job), bulkPlain), "Game.gb", "Game.gbc")
	for name, g := range map[string][]byte{"Game.gba": color, "Game (GBC).gba": color, "Game (GB).gba": grey} {
		want, _ := buildNamed(emu, [][]byte{g}, nil)
		if got, err := os.ReadFile(filepath.Join(out, name)); err != nil || !bytes.Equal(got, want) {
			t0.Error(name, "does not hold its game", err)
		}
	}
	r := bulk(job)
	same(t0, "again", outs(r, bulkThere), "Game.gb", "Game.gbc")
	same(t0, "left from before", r.Left, "Game.gba")
	if s := r.text(); !strings.HasSuffix(s, bulkT().hBefore+": 1\n  Game.gba\n") {
		t0.Error(s)
	}
	os.Remove(filepath.Join(out, "Game.gba"))
	same(t0, "nothing is left", bulk(job).Left)
}

// TestBulkWrite: names as long as the system takes, and what the errors are taken for.
func TestBulkWrite(t0 *testing.T) {
	emu, g := fakeEmu(0x9000), saveGame(0x19, 0, "GAME")
	files := map[string][]byte{"z.gb": g}
	for _, c := range "abcd" { // four that are too long by one: more than it takes to give up, if that were the disk's fault
		files[strings.Repeat(string(c), 252)+".gb"] = g
	}
	long := strings.Repeat("l", 251)
	files[long+".gb"] = g
	in := tree(t0, files)
	out := filepath.Join(t0.TempDir(), "o")
	r := bulk(bulkJob{Emu: emu, In: in, Out: out, Workers: 1})
	same(t0, "made", outs(r, bulkPlain), long+".gb", "z.gb")
	if r.Stopped || r.Disk || r.Write != nil || r.count(bulkFailed) != 4 {
		t0.Error(r.Stopped, r.Disk, r.Write, r.count(bulkFailed))
	}
	if left, _ := filepath.Glob(filepath.Join(out, "*.part")); len(left) != 0 {
		t0.Error("left:", left)
	}
	if st, err := os.Stat(filepath.Join(out, "z.gba")); err != nil || runtime.GOOS != "windows" && st.Mode().Perm() != 0o644 {
		t0.Error("z.gba:", err, st.Mode())
	}
	full := bulkWriteError{&os.PathError{Op: "write", Path: "x", Err: syscall.ENOSPC}}
	if !bulkErrno(full, syscall.ENOSPC, 39, 112) || bulkErrno(full, syscall.ENAMETOOLONG, 123, 206) || bulkErrno(errNoGame, syscall.ENOSPC) {
		t0.Error("bulkErrno")
	}
}

// TestBulkTexts: every text in every language, with the same numbers and names to fill in.
func TestBulkTexts(t0 *testing.T) {
	if len(bulkLangs) != len(langs) {
		t0.Fatal("languages:", len(bulkLangs))
	}
	en := reflect.ValueOf(bulkLangs[0])
	verbs := func(s string) string {
		var v []string
		for i := 0; i+1 < len(s); i++ {
			if s[i] == '%' {
				v = append(v, s[i:i+2])
				i++
			}
		}
		return strings.Join(v, " ")
	}
	for i, l := range langs {
		v := reflect.ValueOf(bulkLangs[i])
		for f := 0; f < v.NumField(); f++ {
			s, e := v.Field(f).String(), en.Field(f).String()
			if s == "" || verbs(s) != verbs(e) || strings.HasSuffix(s, "\n") != strings.HasSuffix(e, "\n") {
				t0.Errorf("%s, %s: %q", l.code, v.Type().Field(f).Name, s)
			}
		}
	}
	defer setLang(langNow)
	r := bulkReport{In: "I", Out: "O", Stopped: true, Disk: true, Other: true, Items: []bulkItem{{bulkFile{In: "a.gb", Out: "a-tl.gba"}, bulkTranslated, &trInfo{"A", &trTempo{62, 66}, &trTempo{64, 69}}, nil, "a.gba"},
		{bulkFile{In: "b.gb", Out: "b.gba"}, bulkFailed, nil, errNoGame, ""}, {bulkFile{In: "c.gb", Out: "c.gba"}, bulkFailed, nil, bulkReadError{&os.PathError{Op: "open", Path: "c.gb", Err: errors.New("REASON")}}, ""}, {bulkFile{In: "d.gb", Out: "d.gba"}, bulkNot, nil, nil, ""}}, Left: []string{"e.gba"}, LeftTr: []string{"a.gba"}}
	for i := range langs {
		setLang(i)
		s := r.text()
		if strings.Contains(s, "%!") || strings.Contains(s, "\n\n  ") || !strings.Contains(s, "  a-tl.gba: "+tempoText(r.Items[0].Tempo)) || !strings.HasSuffix(s, bulkT().hBefore+": 1\n  e.gba\n\n"+bulkT().hBeforeTr+": 1\n  a.gba\n"+bulkT().saveToo+"\n") || strings.Count(s, "REASON") != 1 || strings.Contains(s, "open c.gb") {
			t0.Error(s)
		}
		if i == 1 {
			t0.Log("\n" + s)
		}
	}
}

// TestBulkAll: all translations of a build in one go, the games in folders (TR_EMU: the satoru.gba, TR_ROMS: a folder with them, as
// tr_all_test.go). Every ROM is the one a single game gets.
func TestBulkAll(t0 *testing.T) {
	emus, roms := os.Getenv("TR_EMU"), os.Getenv("TR_ROMS")
	if emus == "" || roms == "" {
		t0.Skip("TR_EMU, TR_ROMS")
	}
	emu, err := os.ReadFile(strings.Split(emus, string(os.PathListSeparator))[0])
	if err != nil {
		t0.Fatal(err)
	}
	out := t0.TempDir()
	files, _, _ := bulkScan(roms, out)
	seen, _ := bulkLook(bulkJob{Emu: emu, In: roms, Out: out}, files)
	made, translated, _, _, room := bulkTotal(seen, true, false, false)
	r := bulk(bulkJob{Emu: emu, In: roms, Out: out, Translate: true})
	t0.Log(r.short())
	if r.Err != nil || r.Other || r.count(bulkTranslated) == 0 || r.count(bulkFailed) > 0 {
		t0.Error(r.text())
	}
	n, size := 0, int64(0)
	defer func() {
		t0.Logf("%d MB, thought to be %d", size>>20, room>>20)
		if size > room || size*5/4 < room || made != n || translated != r.count(bulkTranslated) {
			t0.Error("not what bulkLook said:", made, translated)
		}
	}()
	for _, i := range r.Items {
		if i.Result != bulkTranslated && i.Result != bulkPlain {
			continue
		}
		if st, err := os.Stat(filepath.Join(out, i.Out)); err == nil {
			size += st.Size()
		}
		if n++; n%10 != 1 { // (every tenth: trTranslate has compared each with its checksum already)
			continue
		}
		g, err := os.ReadFile(filepath.Join(roms, i.In))
		if err != nil {
			t0.Fatal(err)
		}
		want, translated, err := makeROM(emu, [][]byte{g}, nil, true)
		got, e := os.ReadFile(filepath.Join(out, i.Out))
		if err != nil || e != nil || translated != (i.Result == bulkTranslated) || !bytes.Equal(got, want) {
			t0.Error(i.In, "is another ROM", err, e)
		}
	}
}
