package main

import (
	"bytes"
	"encoding/binary"
	"strings"
	"testing"
)

// titled: a fake game with this title in its header (and the checksum for it).
func titled(title string, cgb bool) []byte {
	g := fakeGame(0, 0x8000, 0x22)
	for i := 0x134; i <= 0x143; i++ {
		g[i] = 0
	}
	copy(g[0x134:0x144], title)
	if cgb {
		g[0x143] = 0x80
	}
	fixHeaderSum(g)
	return g
}

func TestCleanName(t *testing.T) {
	for in, want := range map[string]string{
		"Pokémon Gold":                         "Pokemon Gold",
		"  Zelda: Link's Awakening DX  ":       "Zelda: Link's Awakening",
		"Größe ÄÖÜ":                            "Groesse AeOeUe",
		"ゼルダ":                                  "",
		"Tabs\tand\nbreaks":                    "Tabs and breaks",
		"Pokémon ł  Gold 😀 2":                  "Pokemon Gold 2",
		"1234567890123456789012Ä":              "1234567890123456789012",
		"12345678901234567890 Öl":              "12345678901234567890 Oe",
		"a;b`c{d}e|f\\g~h^i@j":                 "a,b'c(d)e/f/g-hij",
		"2+2=4 = four":                         "2+2-4 - four",
		"Q*bert! #1 (50% off) & more":          "Q*bert! #1 (50% off) &",
		"12345678901234567890123":              "12345678901234567890123",
		"1234567890123456789012 4":             "1234567890123456789012",
		"Wario Land – Super Mario Land 3 (UE)": "Wario Land - Super Mari",
	} {
		if got := cleanName(in); got != want || len(got) > nameMax {
			t.Errorf("cleanName(%q) = %q, want %q", in, got, want)
		}
	}
}

func TestHeaderName(t *testing.T) {
	for _, c := range []struct {
		title string
		cgb   bool
		want  string
	}{
		{"TETRIS", false, "TETRIS"},
		{"SUPER MARIOLAND2", false, "SUPER MARIOLAND2"}, // all 16 bytes of a Game Boy title
		{"POKEMON_GLDAAUD", true, "POKEMON_GLD"},        // a Game Boy Color title with its maker's code
		{"ZELDA DX", true, "ZELDA DX"},
		{"A\x01B", false, "A"},
	} {
		if got := headerName(titled(c.title, c.cgb)); got != c.want {
			t.Errorf("headerName(%q, cgb %v) = %q, want %q", c.title, c.cgb, got, c.want)
		}
	}
}

func TestNamesTable(t *testing.T) {
	tab := namesTable([]string{"Tetris", "", "Pokémon Gold"})
	if len(tab) != 24+3*24 || len(tab)%4 != 0 || string(tab[:16]) != namesMagic {
		t.Fatalf("table of %d bytes, starts %q", len(tab), tab[:16])
	}
	if binary.LittleEndian.Uint32(tab[16:]) != uint32(len(tab)) || binary.LittleEndian.Uint32(tab[20:]) != 3 {
		t.Errorf("size %d, count %d in the table", binary.LittleEndian.Uint32(tab[16:]), binary.LittleEndian.Uint32(tab[20:]))
	}
	for i, want := range []string{"Tetris", "", "Pokemon Gold"} {
		e := tab[24+i*24 : 48+i*24]
		if got := string(bytes.TrimRight(e, "\x00")); got != want || e[23] != 0 {
			t.Errorf("name %d is %q, want %q", i, got, want)
		}
	}
}

// A build that knows names gets the table between itself and the first game; one that does not, or
// that already holds a game, or games without names, the plain result.
func TestBuildNamed(t *testing.T) {
	old := fakeEmu(0x9000)
	knows := append(fakeEmu(0x9000), namesMagic[:14]...)
	knows = append(knows, 0, 0)
	games := [][]byte{titled("ONE", false), titled("TWO", true)}
	plain, err := build(knows, games)
	if err != nil {
		t.Fatal(err)
	}
	if !takesNames(knows) || takesNames(old) || takesNames(plain) {
		t.Errorf("takesNames: a build that knows %v, an old one %v, one with games %v", takesNames(knows), takesNames(old), takesNames(plain))
	}
	named, err := buildNamed(knows, games, []string{"", "Second game"})
	if err != nil {
		t.Fatal(err)
	}
	tab := named[len(knows) : len(knows)+24+2*24]
	if string(tab[:16]) != namesMagic || !bytes.Equal(tab, namesTable([]string{"", "Second game"})) {
		t.Errorf("no table behind the emulator: %q", tab[:24])
	}
	if !bytes.Equal(named[len(knows)+len(tab):], plain[len(knows):]) {
		t.Error("the games behind the table are not the plain result's")
	}
	for name, got := range map[string][]byte{"no names": mustBuild(t, knows, games, []string{"", ""}),
		"nil names": mustBuild(t, knows, games, nil), "a title's characters only": mustBuild(t, knows, games, []string{"ゼルダ"})} {
		if !bytes.Equal(got, plain) {
			t.Errorf("%s: not the plain result", name)
		}
	}
	if got, want := mustBuild(t, old, games, []string{"First", "Second"}), mustBuild(t, old, games, nil); !bytes.Equal(got, want) {
		t.Error("a build that does not know names got a table")
	}
	// too big with the table, not without it
	big := [][]byte{fakeGame(8, 0x800000, 0x33), fakeGame(8, 0x800000, 0x33), fakeGame(8, 0x800000, 0x33), fakeGame(7, 0x400000, 0x33),
		fakeGame(6, 0x200000, 0x33), fakeGame(5, 0x100000, 0x33), fakeGame(4, 0x80000, 0x33), fakeGame(3, 0x40000, 0x33),
		fakeGame(2, 0x20000, 0x33), fakeGame(1, 0x10000, 0x33)}
	tight := fakeEmu(0x10000 - 100) // 100 bytes are left behind the games: no room for a table
	copy(tight[0x2000:], namesMagic)
	room := maxSize - len(tight)
	for _, g := range big {
		room -= len(g)
	}
	if room != 100 || !takesNames(tight) {
		t.Fatalf("the test's games leave %d bytes", room)
	}
	if _, err := buildNamed(tight, big, nil); err != nil {
		t.Errorf("without names: %v", err)
	}
	if _, err := buildNamed(tight, big, []string{"A name"}); err != errTooBig {
		t.Errorf("with names: %v, want errTooBig", err)
	}
}

func mustBuild(t *testing.T, emu []byte, games [][]byte, names []string) []byte {
	t.Helper()
	out, err := buildNamed(emu, games, names)
	if err != nil {
		t.Fatal(err)
	}
	return out
}

func TestListNames(t *testing.T) {
	games := [][]byte{titled("ONE", false), titled("TWO", false), titled("THREE", false)}
	if got := listNames(games, []string{"", "Two"}); strings.Join(got, "|") != "|Two|" {
		t.Errorf("listNames = %q", got)
	}
	if listNames(games, []string{"", " "}) != nil || listNames(games, nil) != nil {
		t.Error("names for games that have none")
	}
}
