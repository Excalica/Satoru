package main

import (
	"bytes"
	"encoding/binary"
	"errors"
	"fmt"
	"strings"
)

// The translator (tr_*.go) turns the parts of a game that take the emulator longest into ARM code, from a recipe
// made and tested for that very game and that very Satoru build. The result is the same game, only faster. It
// needs the game right behind the emulator: only a single game can have it, and nothing may be put between them
// or changed afterwards. This is what the window and the arguments ask.

// lookup: what the translator has for a game as Satoru gets it (gameImage: without a copier's header, padded to its size, a
// Sintax or GGB-81 cart as a plain ROM). Never for the file as it is on the disk: if the game is changed on its way into the
// finished ROM, a recipe for the file is one for another game (Shaoling Legend, encrypted: a white screen with it).
// rom: that game, for trTranslate.
func lookup(emu, game []byte) (rom []byte, info *trInfo, why trWhy) {
	rom, err := gameImage(game)
	if err != nil {
		return nil, nil, trNoGame
	}
	info, why = trFind(emu, rom)
	return rom, info, why
}

var (
	trFind = trLookup    // (the test puts its own in)
	trMake = trTranslate // (likewise)
)

// holdsTranslation: a finished ROM with a translated game, not the emulator alone. Satoru has a place for it (all.s
// layout_blob: "SLAY", the number of translations, their address). It starts that game, whatever is put behind it.
func holdsTranslation(emu []byte) bool {
	return translationPlace(emu, func(at int) bool { return binary.LittleEndian.Uint32(emu[at+4:]) != 0 }) >= 0
}

// translationNote: where a Satoru file notes its translations: their number and address, 8 bytes. -1: nowhere (an old one).
func translationNote(emu []byte) int {
	if at := translationPlace(emu, func(int) bool { return true }); at >= 0 {
		return at + 4
	}
	return -1
}

// translationPlace: the first such place that is
func translationPlace(emu []byte, is func(at int) bool) int {
	for at := 0; at < len(emu); at += 16 {
		i := bytes.Index(emu[at:], []byte("SLAY"))
		if i < 0 {
			return -1
		}
		at += i
		if at%16 == 0 && at+12 <= len(emu) && is(at) {
			return at
		}
		at &^= 15
	}
	return -1
}

// translation: what the translator has for these files, and the line that says so. nil: nothing, why says it.
func translation(emu []byte, games [][]byte) (info *trInfo, note string) {
	if emu == nil || len(games) == 0 {
		return nil, t.trNote
	}
	if len(games) > 1 {
		return nil, t.trOne
	}
	if holdsGame(emu) {
		return nil, t.trOther
	}
	_, info, why := lookup(emu, games[0])
	switch {
	case info != nil && why == trYes && info.worth():
		return info, fmt.Sprintf(t.trYes, tempoText(info))
	case info != nil && why == trYes:
		return info, fmt.Sprintf(t.trSame, tempoText(info))
	case why == trOtherBuild:
		return nil, t.trOther
	}
	return nil, t.trNone
}

// worth: does the translation make the game noticeably faster in one of the screen modes? Some run at full speed anyway.
// Those are not translated unless the player says so, as a translated game has no cheats (cheats.c cheat_game).
func (i *trInfo) worth() bool {
	for _, m := range []*trTempo{i.Full, i.Normal} {
		if m != nil && m.With-m.Without >= 1 {
			return true
		}
	}
	return false
}

// tempoText: "full screen 62 → 66 %, normal screen 64 → 69 %", for the window, which has a font of its own
func tempoText(i *trInfo) string { return tempoIn(i, "%s %.0f → %.0f %%") }

// tempoMessage: "full screen from 62 to 66 %, ...", for the system's message boxes: their font may have no arrow
func tempoMessage(i *trInfo) string { return tempoIn(i, t.trTo) }

func tempoIn(i *trInfo, format string) string {
	var s []string
	for _, m := range []struct {
		name  string
		tempo *trTempo
	}{{t.trFull, i.Full}, {t.trNormal, i.Normal}} {
		if m.tempo != nil {
			s = append(s, fmt.Sprintf(format, m.name, m.tempo.Without, m.tempo.With))
		}
	}
	return strings.Join(s, ", ")
}

// makeROM: the finished ROM, translated if that is wanted and there is a translation; translated says which it is. The
// translator compares its result with the file that was tested: if it is another one, there is an error and no ROM.
func makeROM(emu []byte, games [][]byte, names []string, wanted bool) (rom []byte, translated bool, err error) {
	if holdsTranslation(emu) {
		return nil, false, errTranslated
	}
	if wanted {
		if info, _ := translation(emu, games); info != nil {
			game, _, _ := lookup(emu, games[0])
			rom, err := trMake(emu, game, nil)
			if err != nil {
				return nil, false, errTranslate
			}
			if rom = trRoom(rom); len(rom) > maxSize {
				return nil, false, errTooBig
			}
			return rom, true, nil
		}
	}
	rom, err = buildNamed(emu, games, names)
	return rom, false, err
}

// trRoom puts empty room behind a translated ROM: 64 KB or more, up to a multiple of 128 KB. An ordinary ROM ends with the last bytes
// of a game, this one with code that may be needed at once. A flash card that loads whole blocks only, or puts code of its own at a
// ROM's end, must not take it away: without the last piece 5 of 54 games do not start (blocks of 512 bytes) up to 48 (64 KB).
func trRoom(rom []byte) []byte {
	const room = 64 << 10
	return append(rom, make([]byte, room+(-(len(rom)+room))&(trBlock-1))...)
}

const trBlock = 128 << 10

var (
	errTranslate  = errors.New("the translation did not pass its check")
	errTranslated = errors.New("a ROM with a translated game")
)
