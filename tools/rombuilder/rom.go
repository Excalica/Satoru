// Satoru ROM Builder: makes a playable GBA ROM, a Satoru build followed by Game Boy ROMs, as
// "copy /b satoru.gba + game.gbc game.gba" and "make game.gbc" do (Makefile, romfile). This file is
// the part that does not depend on the system: what a Satoru build and a Game Boy ROM look like,
// and how they are joined.
package main

import (
	"bytes"
	"errors"
	"fmt"
	"path/filepath"
	"strings"
)

const maxSize = 32 * 1024 * 1024 // a GBA cart

var logo = []byte{0xCE, 0xED, 0x66, 0x66} // the first bytes of a Game Boy header's logo, at 0x104

func hasLogo(d []byte, at int) bool { return len(d) >= at+4 && bytes.Equal(d[at:at+4], logo) }

// headerSum: the header checksum at 0x14D of a Game Boy ROM that starts at at.
func headerSum(d []byte, at int) bool {
	if len(d) < at+0x150 {
		return false
	}
	var x byte
	for i := 0x134; i <= 0x14C; i++ {
		x = x - d[at+i] - 1
	}
	return x == d[at+0x14D]
}

// isSatoru: a Satoru build has SATORU as the title in its GBA header.
func isSatoru(d []byte) bool { return len(d) >= 0xC0 && string(d[0xA0:0xA6]) == "SATORU" }

// isGame: a Game Boy ROM, with or without a copier's 512-byte header in front.
func isGame(d []byte) bool { return hasLogo(d, 0x104) || hasLogo(d, 0x304) }

// holdsGame: the build already has a game appended (a Game Boy header with a right checksum behind
// the emulator; the emulator's own code holds the logo bytes too, but no header).
func holdsGame(d []byte) bool {
	for at := 0x8000; at+0x150 <= len(d); at += 4 {
		if hasLogo(d, at+0x104) && headerSum(d, at) {
			return true
		}
	}
	return false
}

// Errors of gameImage and build; the caller words them for the user.
var (
	errNoGame  = errors.New("not a Game Boy ROM")
	errNoEmu   = errors.New("not a Satoru build")
	errTooBig  = errors.New("too big for a GBA cart")
	errNoGames = errors.New("no game")
)

type sizeCodeError struct{ code byte }

func (e sizeCodeError) Error() string { return fmt.Sprintf("unsupported ROM size code %d", e.code) }

// gameImage: a Game Boy ROM as Satoru wants it: without a copier's header and exactly as long as
// its header says (0x8000 << the code at 0x148), padded with zeros or cut. Satoru finds the next
// game of a compilation by that size.
func gameImage(d []byte) ([]byte, error) {
	if !hasLogo(d, 0x104) && hasLogo(d, 0x304) {
		d = d[512:]
	}
	if !hasLogo(d, 0x104) || len(d) < 0x150 {
		return nil, errNoGame
	}
	code := d[0x148]
	if code > 8 {
		return nil, sizeCodeError{code}
	}
	img := make([]byte, 0x8000<<code)
	copy(img, d)
	return img, nil
}

// build: the emulator followed by the games' images, in their order.
func build(emu []byte, games [][]byte) ([]byte, error) {
	if !isSatoru(emu) {
		return nil, errNoEmu
	}
	if len(games) == 0 {
		return nil, errNoGames
	}
	out := append([]byte(nil), emu...)
	for _, g := range games {
		img, err := gameImage(g)
		if err != nil {
			return nil, err
		}
		out = append(out, img...)
		if len(out) > maxSize {
			return nil, errTooBig
		}
	}
	return out, nil
}

// outName: the name the result gets if the user gives none: the game's with .gba, or
// compilation.gba for several, in the first game's folder.
func outName(games []string) string {
	if len(games) != 1 {
		return filepath.Join(filepath.Dir(games[0]), "compilation.gba")
	}
	g := games[0]
	return strings.TrimSuffix(g, filepath.Ext(g)) + ".gba"
}
