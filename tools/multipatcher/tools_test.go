package main

import (
	"bytes"
	"os"
	"path/filepath"
	"reflect"
	"strings"
	"testing"
)

// The arguments "patch" and "save", as a user types them, on files in a folder.
func TestArguments(t *testing.T) {
	dir := t.TempDir()
	path := func(name string) string { return filepath.Join(dir, name) }
	write := func(name string, d []byte) string {
		if err := os.WriteFile(path(name), d, 0o644); err != nil {
			t.Fatal(err)
		}
		return path(name)
	}
	read := func(name string) []byte {
		d, err := os.ReadFile(path(name))
		if err != nil {
			t.Fatal(err)
		}
		return d
	}
	rom := saveGame(0x1B, 2, "GAME")
	write("game.gbc", rom)
	hack := append([]byte("PATCH"), ipsRecord(0x134, 'H', 'A', 'C', 'K')...)
	hack = append(hack, "EOF"...)
	write("hack.ips", hack)
	hacked, _ := applyPatch(rom, hack)
	german := append([]byte(nil), hacked...)
	copy(german[0x5000:], "HALLO")
	write("german.ups", makeUPS(hacked, german))

	// patch: one patch, the name it gets by itself; then two, to a name given
	if c := run([]string{"patch", path("game.gbc"), path("hack.ips")}); c != 0 {
		t.Fatal("patch:", c)
	}
	one := read("game (patched).gbc")
	if string(one[0x134:0x138]) != "HACK" || !checksumsRight(one) {
		t.Error("one patch: wrong result")
	}
	if c := run([]string{"patch", path("game.gbc"), path("hack.ips"), path("german.ups"), "-o", path("de.gbc")}); c != 0 {
		t.Fatal("two patches:", c)
	}
	two := read("de.gbc")
	if string(two[0x134:0x138]) != "HACK" || string(two[0x5000:0x5005]) != "HALLO" || !checksumsRight(two) {
		t.Error("two patches: wrong result")
	}
	if c := run([]string{"patch", path("game.gbc"), path("hack.ips"), path("german.ups"), "-o", path("raw.gbc"), "--keep-header"}); c != 0 || !bytes.Equal(read("raw.gbc"), german) {
		t.Error("--keep-header: not the patches' own result")
	}
	if !bytes.Equal(read("game.gbc"), rom) {
		t.Error("the original ROM was changed")
	}
	for name, args := range map[string][]string{
		"wrong order":   {"patch", path("game.gbc"), path("german.ups"), "-o", path("x.gbc")},
		"ROM as patch":  {"patch", path("game.gbc"), path("game.gbc"), "-o", path("x.gbc")},
		"patch as ROM":  {"patch", path("hack.ips"), path("hack.ips"), "-o", path("x.gbc")},
		"missing patch": {"patch", path("game.gbc"), path("none.ips"), "-o", path("x.gbc")},
	} {
		if c := run(args); c != 1 {
			t.Errorf("%s: exit %d", name, c)
		}
		if _, err := os.Stat(path("x.gbc")); err == nil {
			t.Errorf("%s: wrote a file all the same", name)
		}
	}
	if c := run([]string{"patch", path("game.gbc"), path("hack.ips"), "-o", path("x.gbc"), "--max-size", "0"}); c != 2 {
		t.Error("--max-size 0: exit", c)
	}
	if c := run([]string{"patch", path("game.gbc"), path("hack.ips"), "-o", path("ok.gbc"), "--max-size", "1"}); c != 0 {
		t.Error("--max-size 1 for a 64KB ROM: exit", c)
	}
	if c := run([]string{"patch", path("game.gbc")}); c != 2 {
		t.Error("patch without a patch: exit", c)
	}

	write("other.gbc", saveGame(0x1B, 2, "OTHER"))

	// save import: a new GBA save, then again over it with the first kept as .bak
	ram1, ram2 := pattern(0x2000, 40), pattern(0x2000, 41)
	ram1[0], ram2[0] = 0, 0
	write("one.sav", ram1)
	write("two.srm", ram2)
	if c := run([]string{"save", "import", path("satoru.sav"), path("game.gbc"), path("one.sav")}); c != 0 {
		t.Fatal("import:", c)
	}
	first := read("satoru.sav")
	if len(first) != 0x10000 {
		t.Errorf("new GBA save of %d bytes", len(first))
	}
	if _, err := os.Stat(path("satoru.sav.bak")); err == nil {
		t.Error("a backup of a save that did not exist")
	}
	if c := run([]string{"save", "import", path("satoru.sav"), path("game.gbc"), path("two.srm")}); c != 0 {
		t.Fatal("second import:", c)
	}
	if !bytes.Equal(read("satoru.sav.bak"), first) {
		t.Error("the backup is not the previous save")
	}
	if c := run([]string{"save", "export", path("satoru.sav"), path("game.gbc"), path("out.sav")}); c != 0 || !bytes.Equal(read("out.sav"), ram2) {
		t.Error("export: not the save that went in last")
	}
	if c := run([]string{"save", "export", path("satoru.sav.bak"), path("game.gbc"), path("out1.sav")}); c != 0 || !bytes.Equal(read("out1.sav"), ram1) {
		t.Error("export from the backup: not the first save")
	}
	// -o leaves the GBA save alone; --new-size 32 makes a 32KB one
	if c := run([]string{"save", "import", path("satoru.sav"), path("game.gbc"), path("one.sav"), "-o", path("other.sav")}); c != 0 {
		t.Fatal("import -o:", c)
	}
	if x, _ := exportSave(read("satoru.sav"), rom, false, noon); !bytes.Equal(x.plain, ram2) {
		t.Error("import -o changed the GBA save")
	}
	if c := run([]string{"save", "import", path("small.sav"), path("game.gbc"), path("one.sav"), "--new-size", "32"}); c != 0 || len(read("small.sav")) != 0x8000 {
		t.Error("--new-size 32")
	}
	if c := run([]string{"save", "list", path("satoru.sav")}); c != 0 {
		t.Error("list:", c)
	}
	for name, args := range map[string][]string{
		"same file":      {"save", "import", path("satoru.sav"), path("game.gbc"), path("satoru.sav")},
		"export to self": {"save", "export", path("satoru.sav"), path("game.gbc"), path("satoru.sav")},
		"wrong size":     {"save", "import", path("satoru.sav"), path("game.gbc"), path("hack.ips")},
		"no ROM":         {"save", "import", path("satoru.sav"), path("one.sav"), path("one.sav")},
		"not a GBA save": {"save", "export", path("hack.ips"), path("game.gbc"), path("y.sav")},
		"game not in it": {"save", "export", path("satoru.sav"), path("other.gbc"), path("y.sav")},
		"missing save":   {"save", "export", path("none.sav"), path("game.gbc"), path("y.sav")},
		"missing source": {"save", "import", path("satoru.sav"), path("game.gbc"), path("none.sav")},
		"list no save":   {"save", "list", path("hack.ips")},
	} {
		before := read("satoru.sav")
		if c := run(args); c != 1 {
			t.Errorf("%s: exit %d", name, c)
		}
		if !bytes.Equal(read("satoru.sav"), before) {
			t.Errorf("%s: the GBA save was changed", name)
		}
	}
	if c := run([]string{"save", "import", path("satoru.sav")}); c != 2 {
		t.Error("save import without files: exit", c)
	}
}

// Every text exists in both languages, with the same places for values.
// TestOutputIsInput: a file the new ROM is made from is never written over, whatever way its name is spelled.
func TestOutputIsInput(t *testing.T) {
	dir := t.TempDir()
	path := func(name string) string { return filepath.Join(dir, name) }
	hack := append(append([]byte("PATCH"), ipsRecord(0x134, 'H', 'A', 'C', 'K')...), "EOF"...)
	files := map[string][]byte{"satoru.gba": fakeEmu(0x9000), "game.gbc": saveGame(0x1B, 2, "GAME"), "hack.ips": hack}
	for name, d := range files {
		if err := os.WriteFile(path(name), d, 0o644); err != nil {
			t.Fatal(err)
		}
	}
	if err := os.Mkdir(path("sub"), 0o755); err != nil {
		t.Fatal(err)
	}
	outs := []string{path("satoru.gba"), path("game.gbc"), dir + "/sub/../game.gbc"}
	if os.Symlink(path("game.gbc"), path("link.gba")) == nil {
		outs = append(outs, path("link.gba"))
	}
	if os.Link(path("satoru.gba"), path("hard.gba")) == nil {
		outs = append(outs, path("hard.gba"))
	}
	for _, out := range outs {
		if run([]string{path("satoru.gba"), path("game.gbc"), "-o", out}) == 0 {
			t.Errorf("a ROM was written to %s", out)
		}
	}
	for _, out := range []string{path("game.gbc"), path("hack.ips"), dir + "/sub/../game.gbc"} {
		if run([]string{"patch", path("game.gbc"), path("hack.ips"), "-o", out}) == 0 {
			t.Errorf("a patched ROM was written to %s", out)
		}
	}
	for name, d := range files {
		if now, err := os.ReadFile(path(name)); err != nil || !bytes.Equal(now, d) {
			t.Errorf("%s was changed", name)
		}
	}
	if run([]string{path("satoru.gba"), path("game.gbc"), "-o", path("new.gba")}) != 0 {
		t.Error("no ROM under a new name")
	}
	for _, args := range [][]string{{path("satoru.gba"), "--name", "Name", path("game.gbc"), "-o", path("x.gba")}, {path("satoru.gba"), path("game.gbc"), "-o"}} {
		if run(args) == 0 {
			t.Errorf("%v was taken", args)
		}
	}
}

func TestTexts(t *testing.T) {
	verbs := func(s string) string {
		var v []string
		for i := 0; i+1 < len(s); i++ {
			if s[i] == '%' {
				j := i + 1
				for j < len(s) && strings.IndexByte("-0123456789", s[j]) >= 0 {
					j++
				}
				v = append(v, s[i:j+1])
				i = j
			}
		}
		return strings.Join(v, " ")
	}
	e, d := strings.Split(strings.Trim(sprint(enTools), "{}"), "\x00"), strings.Split(strings.Trim(sprint(deTools), "{}"), "\x00")
	for i := range e {
		if e[i] == "" || d[i] == "" {
			t.Errorf("text %d is missing: %q / %q", i, e[i], d[i])
		}
		if verbs(e[i]) != verbs(d[i]) {
			t.Errorf("text %d takes other values in German: %q / %q", i, e[i], d[i])
		}
	}
}

// sprint: a toolTexts' strings, 0 between them.
func sprint(x toolTexts) string {
	v := reflect.ValueOf(x)
	var s []string
	for i := 0; i < v.NumField(); i++ {
		s = append(s, v.Field(i).String())
	}
	return strings.Join(s, "\x00")
}
