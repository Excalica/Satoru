package main

import (
	"bytes"
	"reflect"
	"strings"
	"testing"
)

// TestTranslation: what the window says and does without a ROM that has a translation (those are not in here: with them
// tr_all_test.go).
func TestTranslation(t0 *testing.T) {
	if trCount() == 0 {
		t0.Error("no translations in tr_data.bin")
	}
	slow, fast := &trInfo{"A", &trTempo{74.8, 93.7}, &trTempo{99.6, 99.9}}, &trInfo{"B", &trTempo{99.1, 99.9}, nil}
	if !slow.worth() || fast.worth() || (&trInfo{Title: "C"}).worth() {
		t0.Error("worth is wrong")
	}
	if s := tempoText(slow); s != t.trFull+" 75 → 94 %, "+t.trNormal+" 100 → 100 %" {
		t0.Error("tempoText:", s)
	}
	if s := tempoText(fast); s != t.trFull+" 99 → 100 %" {
		t0.Error("tempoText, one screen mode:", s)
	}
	emu, game := fakeEmu(0x9000), saveGame(0x1B, 2, "GAME")
	for _, c := range []struct {
		emu   []byte
		games [][]byte
		note  string
	}{{nil, nil, t.trNote}, {emu, nil, t.trNote}, {emu, [][]byte{game, game}, t.trOne}, {emu, [][]byte{game}, t.trOther}} {
		if info, note := translation(c.emu, c.games); info != nil || note != c.note {
			t0.Errorf("%d games: %q", len(c.games), note)
		}
	}
	// Wanted, but there is none: the ROM is as ever.
	rom, translated, err := makeROM(emu, [][]byte{game}, nil, true)
	plain, _ := buildNamed(emu, [][]byte{game}, nil)
	if err != nil || translated || !bytes.Equal(rom, plain) {
		t0.Error("without a translation the ROM is another one")
	}
	// A finished ROM with a translation is not an emulator.
	place := func(at int, n byte) []byte {
		e := append([]byte(nil), emu...)
		copy(e[at:], append([]byte("SLAY"), n, 0, 0, 0, 0x60, 0x43, 0x1A, 8))
		return e
	}
	if holdsTranslation(emu) || holdsTranslation(place(0x4560, 0)) || holdsTranslation(place(0x4564, 2)) || !holdsTranslation(place(0x4560, 2)) {
		t0.Error("holdsTranslation is wrong")
	}
	if _, _, err := makeROM(place(0x4560, 2), [][]byte{game}, nil, true); err != errTranslated {
		t0.Error("a game was added to a translated one:", err)
	}
	if !strings.Contains(gameError("x", errTranslate), "--no-translator") {
		t0.Error("no word of the translation's check")
	}
}

// TestRoom: behind a translated ROM there is empty room, and the ROM itself stays as it is.
func TestRoom(t0 *testing.T) {
	for _, n := range []int{1, 0x10000, 0x10001, 0x1FFFF, 0x20000, 0x2E3EC4} {
		rom := bytes.Repeat([]byte{0xA5}, n)
		out := trRoom(append([]byte(nil), rom...))
		if len(out)%0x20000 != 0 || len(out)-n < 0x10000 || len(out)-n >= 0x30000 || !bytes.Equal(out[:n], rom) ||
			len(bytes.Trim(out[n:], "\x00")) != 0 {
			t0.Errorf("%#x bytes: %#x", n, len(out))
		}
	}
}

// TestLookup: a translation counts for the game as it is in the finished ROM, not for a file that is changed on its way there.
func TestLookup(t0 *testing.T) {
	defer func() { trFind = trLookup }()
	emu, plain := fakeEmu(0x9000), saveGame(0x1B, 2, "GAME")
	img, err := gameImage(plain)
	if err != nil || !bytes.Equal(img, plain) {
		t0.Fatal("the plain game is changed:", err)
	}
	known := func(d []byte) func(emu, game []byte) (*trInfo, trWhy) {
		return func(_, game []byte) (*trInfo, trWhy) {
			if bytes.Equal(game, d) {
				return &trInfo{"GAME", &trTempo{50, 100}, nil}, trYes
			}
			return nil, trNoGame
		}
	}
	bigger := append([]byte(nil), plain...) // the header says a smaller size than the file has (Stone Age): it gets another header
	bigger[0x148] = 0
	short := plain[:len(plain)/2] // half of what the header says: padded
	headered := append(make([]byte, 512), plain...)
	for _, c := range []struct {
		what   string
		file   []byte
		recipe []byte
		found  bool
	}{
		{"plain", plain, plain, true},
		{"with a copier's header", headered, plain, true},
		{"with a copier's header, a recipe for the file", headered, headered, false},
		{"short, a recipe for the file", short, short, false},
		{"bigger than its header, a recipe for the file", bigger, bigger, false},
		{"no game, a recipe for the file", make([]byte, 0x8000), make([]byte, 0x8000), false},
	} {
		trFind = known(c.recipe)
		rom, info, _ := lookup(emu, c.file)
		if (info != nil) != c.found {
			t0.Errorf("%s: found %v", c.what, info != nil)
		}
		if info != nil && !bytes.Equal(rom, c.recipe) {
			t0.Errorf("%s: another ROM than the recipe's", c.what)
		}
		if i, _ := translation(emu, [][]byte{c.file}); (i != nil) != c.found {
			t0.Errorf("%s: the window says %v", c.what, i != nil)
		}
	}
}

// The texts the system's message boxes show: only characters every font has (Windows-1252), in all languages.
func TestMessageCharacters(t0 *testing.T) {
	old := langNow
	defer func() { setLang(old) }()
	ok := func(name, s string) {
		for _, r := range s {
			if r == 0xA0 || r > 0xFF && !strings.ContainsRune("ŒœŠšŽžŸ€", r) {
				t0.Errorf("%s: %q in %q", name, r, s)
			}
		}
	}
	for i, l := range langs {
		setLang(i)
		s := tempoMessage(&trInfo{"", &trTempo{67, 96}, &trTempo{64, 94}})
		t0.Log(l.code, s)
		ok(l.code, s)
		for _, v := range []reflect.Value{reflect.ValueOf(*l.t), reflect.ValueOf(*l.tt)} {
			for i := 0; i < v.NumField(); i++ {
				if v.Field(i).Kind() == reflect.String {
					ok(l.code+" "+v.Type().Field(i).Name, v.Field(i).String())
				}
			}
		}
	}
}
