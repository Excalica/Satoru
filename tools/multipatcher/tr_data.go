package main

// The translations this program knows: tr_data.bin holds what the translator needs of each build of Satoru it knows, and
// a recipe for every game (which places of the game belong together and where in the GBA's memory the code for them
// goes; nothing of the game itself). The code is made here, from the player's own ROM (tr_*.go).
//
//	"SATRANS2" | u32 number of builds | for each: SHA-256 of its satoru.gba | u32 n, its name | u32 n, its names and code,
//	packed (trLoadKern) | u32 a, u32 k | a bytes: a sample, packed: the dictionary for the recipes | k bytes: the list of
//	the games, packed JSON | the recipes one after the other: for the first build packed with that dictionary, for the
//	others only what is different, packed with the end of the first one as the dictionary

import (
	"bytes"
	"compress/flate"
	"compress/zlib"
	"crypto/sha1"
	"crypto/sha256"
	_ "embed"
	"encoding/base64"
	"encoding/binary"
	"encoding/hex"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"sync"
)

//go:embed tr_data.bin
var trData []byte

const trMagic = "SATRANS2"

// trTempo: percent of full speed over the whole test, without and with the translation (measured in an emulator)
type trTempo struct{ Without, With float64 }

// trInfo: what is known of a game that can be translated
type trInfo struct {
	Title        string
	Full, Normal *trTempo // full screen, normal screen; nil: this screen mode stays as it is
}

type trWhy int

const (
	trYes        trWhy = iota
	trOtherBuild       // not the build of Satoru the translations are made for
	trNoGame           // no translation for this game, or for this version of it
)

type trGame struct {
	Spiel  string               `json:"spiel"` // SHA-1 of the ROM
	Titel  string               `json:"titel"`
	Zahlen map[string][]float64 `json:"zahlen"` // "voll", "normal": load without and with, speed without and with, ...; "voll/superchis": where a card has numbers of its own
	Ort    [][2]int             `json:"ort"`    // for every build: where its recipe lies; length 0: it has none
}

type trEmu struct { // a build of Satoru
	sum  [32]byte
	name string
	kern []byte
}

type trStore struct {
	emus    []trEmu
	dict    []byte
	games   map[string]*trGame
	recipes []byte
}

var trOnce struct {
	sync.Once
	s   *trStore
	err error
}

func trInflate(b []byte) ([]byte, error) {
	r, err := zlib.NewReader(bytes.NewReader(b))
	if err != nil {
		return nil, err
	}
	defer r.Close()
	return io.ReadAll(r)
}

var errTrData = errors.New("the translation data in this program is damaged")

func trParse(d []byte) (*trStore, error) {
	s := &trStore{games: map[string]*trGame{}}
	take := func(n int) []byte {
		if n < 0 || n > len(d) {
			return nil
		}
		b := d[:n:n]
		d = d[n:]
		return b
	}
	number := func() int {
		if b := take(4); b != nil {
			return int(binary.LittleEndian.Uint32(b))
		}
		return -1
	}
	if string(take(len(trMagic))) != trMagic {
		return nil, errTrData
	}
	for n := number(); n > 0; n-- {
		var e trEmu
		if copy(e.sum[:], take(32)) != 32 {
			return nil, errTrData
		}
		e.name = string(take(number()))
		if e.kern = take(number()); e.kern == nil {
			return nil, errTrData
		}
		s.emus = append(s.emus, e)
	}
	a, k := number(), number()
	sample, list := take(a), take(k)
	if sample == nil || list == nil || len(s.emus) == 0 {
		return nil, errTrData
	}
	var err error
	if s.dict, err = trInflate(sample); err != nil {
		return nil, errTrData
	}
	j, err := trInflate(list)
	if err != nil {
		return nil, errTrData
	}
	var games []*trGame
	if json.Unmarshal(j, &games) != nil {
		return nil, errTrData
	}
	for _, g := range games {
		if len(g.Ort) != len(s.emus) {
			return nil, errTrData
		}
		s.games[g.Spiel] = g
	}
	s.recipes = d
	return s, nil
}

func trOpen() (*trStore, error) {
	trOnce.Do(func() { trOnce.s, trOnce.err = trParse(trData) })
	return trOnce.s, trOnce.err
}

// trCount: how many games there are translations for
func trCount() int {
	if s, err := trOpen(); err == nil {
		return len(s.games)
	}
	return 0
}

// find: the build and the game, as numbers in the store
func (s *trStore) find(emu, game []byte) (int, *trGame, trWhy) {
	sum := sha256.Sum256(emu)
	for i, e := range s.emus {
		if e.sum == sum {
			h := sha1.Sum(game)
			if g := s.games[hex.EncodeToString(h[:])]; g != nil && g.Ort[i][1] > 0 {
				return i, g, trYes
			}
			return i, nil, trNoGame
		}
	}
	return -1, nil, trOtherBuild
}

// trLookup: can this game be translated for this build of Satoru, and how fast does it get? emu: the whole satoru.gba,
// game: the ROM file as it is on the disk
func trLookup(emu, game []byte) (*trInfo, trWhy) {
	s, err := trOpen()
	if err != nil {
		return nil, trOtherBuild
	}
	i, g, why := s.find(emu, game)
	if why != trYes {
		return nil, why
	}
	tempo := func(mode string) *trTempo {
		z, own := g.Zahlen[mode+"/"+s.emus[i].name]
		if !own {
			z = g.Zahlen[mode]
		}
		if len(z) < 4 {
			return nil
		}
		return &trTempo{z[2], z[3]}
	}
	return &trInfo{g.Titel, tempo("voll"), tempo("normal")}, trYes
}

// trTranslate: the finished file: emulator, game and translation. progress (0 to 1) may be nil. The file is compared with
// the checksum of the one that was tested; if it is another one there is an error and no file
func trTranslate(emu, game []byte, progress func(float64)) ([]byte, error) {
	s, err := trOpen()
	if err != nil {
		return nil, err
	}
	b, g, why := s.find(emu, game)
	switch why {
	case trOtherBuild:
		return nil, errors.New("the translations are made for another build of Satoru")
	case trNoGame:
		return nil, errors.New("there is no translation for this game")
	}
	parts, err := s.recipe(g, b)
	if err != nil {
		return nil, err
	}
	k, err := trLoadKern(s.emus[b].kern)
	if err != nil {
		return nil, err
	}
	if progress == nil {
		progress = func(float64) {}
	}
	return trBuild(parts, k, emu, game, progress)
}

// part: a recipe as it lies in the store: its parts' lists by name, and the emulator's own words for each part
type trPart struct {
	fields map[string]json.RawMessage
	rest   []byte
}

func (s *trStore) unpack(at [2]int, dict []byte) (raw []byte, whole bool, parts []trPart, err error) {
	o, n := at[0], at[1]
	if o < 0 || n <= 0 || o+n > len(s.recipes) {
		return nil, false, nil, errTrData
	}
	raw, err = io.ReadAll(flate.NewReaderDict(bytes.NewReader(s.recipes[o:o+n]), dict))
	if err != nil || len(raw) < 16 {
		return nil, false, nil, errTrData
	}
	b := raw[16:]
	size := func(i int) int { return int(binary.LittleEndian.Uint32(raw[4*i:])) }
	var r struct {
		Ganz  int                          `json:"ganz"`
		Teile []map[string]json.RawMessage `json:"teile"`
	}
	if size(0) > len(b) || json.Unmarshal(b[:size(0)], &r) != nil || len(r.Teile) > 3 {
		return nil, false, nil, errTrData
	}
	b = b[size(0):]
	for i, t := range r.Teile {
		if size(1+i) > len(b) {
			return nil, false, nil, errTrData
		}
		parts = append(parts, trPart{t, b[:size(1+i)]})
		b = b[size(1+i):]
	}
	return raw, r.Ganz != 0, parts, nil
}

// recipe unpacks a game's recipe for this build
func (s *trStore) recipe(g *trGame, build int) ([]trRecipe, error) {
	raw, _, parts, err := s.unpack(g.Ort[0], s.dict)
	if err != nil {
		return nil, err
	}
	if build > 0 {
		if len(raw) > 32768 {
			raw = raw[len(raw)-32768:]
		}
		_, whole, other, err := s.unpack(g.Ort[build], raw)
		if err != nil {
			return nil, err
		}
		if !whole {
			if len(other) != len(parts) {
				return nil, errTrData
			}
			for i := range other { // (what it does not say is as in the first build)
				for k, v := range parts[i].fields {
					if _, there := other[i].fields[k]; !there {
						other[i].fields[k] = v
					}
				}
			}
		}
		parts = other
	}
	var out []trRecipe
	for _, p := range parts {
		t := p.fields
		if err := trWiden(t); err != nil {
			return nil, fmt.Errorf("%w (%v)", errTrData, err)
		}
		var z bytes.Buffer // (the emulator's own parts: packed and in base64 in a recipe)
		w, _ := zlib.NewWriterLevel(&z, zlib.BestSpeed)
		w.Write(p.rest)
		w.Close()
		t["rest"], _ = json.Marshal(base64.StdEncoding.EncodeToString(z.Bytes()))
		j, err := json.Marshal(t)
		if err != nil {
			return nil, errTrData
		}
		var q trRecipe
		if err := json.Unmarshal(j, &q); err != nil {
			return nil, fmt.Errorf("%w (%v)", errTrData, err)
		}
		out = append(out, q)
	}
	return out, nil
}

// trWiden: the lists of a part as they are in a recipe. Here places are kept as differences, ways as steps through the list of
// places, and runs of the same number once
func trWiden(t map[string]json.RawMessage) error {
	set := func(k string, v any) error {
		b, err := json.Marshal(v)
		t[k] = b
		return err
	}
	var places []int
	if err := json.Unmarshal(t["orte"], &places); err != nil {
		return err
	}
	for i := 1; i < len(places); i++ {
		places[i] += places[i-1]
	}
	if err := set("orte", places); err != nil {
		return err
	}

	var ways [][]json.RawMessage
	if err := json.Unmarshal(t["wege"], &ways); err != nil {
		return err
	}
	at := 0
	place := func(m json.RawMessage) (json.RawMessage, error) { // a step in the list of places, or [the thing itself]
		if m[0] == '[' {
			var l []json.RawMessage
			if err := json.Unmarshal(m, &l); err != nil || len(l) == 0 {
				return nil, errors.New("a place")
			}
			return l[0], nil
		}
		var d int
		if err := json.Unmarshal(m, &d); err != nil {
			return nil, err
		}
		at += d
		if at < 0 || at >= len(places) {
			return nil, errors.New("a place outside")
		}
		return json.Marshal(places[at])
	}
	for _, w := range ways {
		for i, m := range w {
			if bytes.HasPrefix(m, []byte(`["L"`)) {
				var l []json.RawMessage
				if err := json.Unmarshal(m, &l); err != nil {
					return err
				}
				l = l[1:]
				for j := range l {
					v, err := place(l[j])
					if err != nil {
						return err
					}
					l[j] = v
				}
				b, err := json.Marshal(l)
				if err != nil {
					return err
				}
				w[i] = b
				continue
			}
			v, err := place(m)
			if err != nil {
				return err
			}
			w[i] = v
		}
	}
	if err := set("wege", ways); err != nil {
		return err
	}

	var ranges []json.RawMessage
	if err := json.Unmarshal(t["bereich"], &ranges); err != nil {
		return err
	}
	p := 0
	for i, m := range ranges {
		if m[0] != '[' {
			ranges[i] = json.RawMessage("null")
			continue
		}
		var x []int
		if err := json.Unmarshal(m, &x); err != nil || len(x) < 2 {
			return errors.New("a range")
		}
		p += x[0]
		x[0], x[1] = p, p+x[1]
		ranges[i], _ = json.Marshal(x)
	}
	if err := set("bereich", ranges); err != nil {
		return err
	}

	for _, k := range []string{"seiten", "gerade", "eben", "marken"} {
		if len(t[k]) == 0 || t[k][0] != '{' {
			continue
		}
		var r struct {
			R []int `json:"r"`
		}
		if err := json.Unmarshal(t[k], &r); err != nil || len(r.R)%2 != 0 {
			return errors.New("runs")
		}
		l := []int{}
		for i := 0; i < len(r.R); i += 2 {
			for n := 0; n < r.R[i+1]; n++ {
				l = append(l, r.R[i])
			}
		}
		if err := set(k, l); err != nil {
			return err
		}
	}
	return nil
}
