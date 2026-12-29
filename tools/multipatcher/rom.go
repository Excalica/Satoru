// Satoru-Multi-Patcher: makes a playable GBA ROM, a Satoru build followed by Game Boy ROMs, as
// "copy /b satoru.gba + game.gbc game.gba" and "make game.gbc" do (Makefile, romfile). This file is
// the part that does not depend on the system: what a Satoru build and a Game Boy ROM look like,
// and how they are joined.
package main

import (
	"bytes"
	"errors"
	"fmt"
	"hash/crc32"
	"path/filepath"
	"runtime"
	"strings"
	"unicode/utf16"
	"unicode/utf8"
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

// satoruVersion is the version a Satoru build shows in its menu: "v2.0", "v1.26 XMas" (whose menu says "Xmas"). Empty:
// it is not to be found.
func satoruVersion(d []byte) string {
	for {
		i := bytes.Index(d, []byte("Satoru "))
		if i < 0 {
			return ""
		}
		d = d[i+7:]
		n := bytes.IndexByte(d, 0)
		if n < 0 {
			return ""
		}
		if s := string(d[:min(n, 12)]); s == "Xmas" {
			return "v1.26 XMas"
		} else if n < 12 && len(s) > 3 && s[0] == 'v' && s[1] >= '0' && s[1] <= '9' {
			return s
		}
	}
}

// isGame: a Game Boy ROM, with or without a copier's 512-byte header in front.
func isGame(d []byte) bool { return hasLogo(d, 0x104) || hasLogo(d, 0x304) || otherHeader(d) }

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
	errNoEnd   = errors.New("a cart that does not say where it ends, and Satoru would not find the game behind it")
)

type sizeCodeError struct{ code byte }

func (e sizeCodeError) Error() string { return fmt.Sprintf("unsupported ROM size code %d", e.code) }

// oddSize: a ROM whose header says nothing about its size: a Wisdom Tree cart (an empty header,
// WISDOM TREE in the code, as mGBA detects them) or a cart type Satoru runs as MBC5 because it has no
// mapper for it (pirate carts with garbage in the header). Satoru (main.c gb_rom_size) takes such a
// ROM up to the next game's header, so it is kept whole, padded to 32KB steps.
func oddSize(d []byte) bool {
	if len(d) < 0x150 {
		return false
	}
	t := d[0x147]
	if t == 0 && d[0x14D] == 0xE7 && bytes.Count(d[0x134:0x14D], []byte{0}) == 0x19 &&
		bytes.Count(d[0xF0:0x100], []byte{0}) == 0x10 {
		end := len(d)
		if end > 0x20000 {
			end = 0x20000
		}
		for i := 0x300; i+11 <= end; i++ {
			if string(d[i:i+6]) == "WISDOM" && string(d[i+7:i+11]) == "TREE" {
				return true
			}
		}
	}
	// a Li Cheng cart (Tezhong Budui 2): its own logo at $0184 (CRC32 $D2B57657, as mGBA detects it)
	// and an MBC1 header that says 64KB on a 2MB ROM; Satoru runs it as MBC5 with a gap (main.c
	// li_cheng) and takes its size from the image
	if t == 0x01 && len(d) >= 0x1B4 && crc32.ChecksumIEEE(d[0x184:0x1B4]) == 0xD2B57657 {
		return true
	}
	known := t <= 3 || t == 5 || t == 6 || t == 8 || t == 9 || (t >= 0x0B && t <= 0x0D) ||
		(t >= 0x0F && t <= 0x13) || (t >= 0x15 && t <= 0x17) || (t >= 0x19 && t <= 0x1E) ||
		t == 0x20 || t == 0x22 || t >= 0xFC
	return !known
}

// biggerThanHeader: whether d is an MBC5 cart whose ROM is larger than its header says and holds
// more up there than filler or a repeat of the rest, and the size code it should have. Bokujou
// Monogatari GB2 (Unl) is 2MB with a 1MB header: cut to the header it loses its upper banks, and
// kept whole it would not run either, as Satoru takes a ROM's size and its bank mask from the
// header (the game then switches to bank $25 for $65: a black screen).
// The same for a header that says "ROM only, 32KB" on a larger ROM (Captain Knick-Knack (Sachen):
// 128KB under a Tetris header, banks switched at $2000): gameImage makes that one an MBC1 cart.
func biggerThanHeader(d []byte) (byte, bool) {
	if len(d) < 0x150 || d[0x148] > 8 {
		return 0, false
	}
	if t := d[0x147]; (t < 0x19 || t > 0x1E) && (t != 0 || d[0x148] != 0) {
		return 0, false
	}
	want := 0x8000 << d[0x148]
	if len(d) <= want || len(d)&(len(d)-1) != 0 || len(d) > 0x8000<<8 {
		return 0, false
	}
	filler, repeat := true, true
	for i, b := range d[want:] {
		if b != 0 && b != 0xFF {
			filler = false
		}
		if b != d[i%want] {
			repeat = false
		}
		if !filler && !repeat {
			break
		}
	}
	if filler || repeat {
		return 0, false
	}
	code := d[0x148]
	for 0x8000<<code < len(d) {
		code++
	}
	return code, true
}

// gameImage: a Game Boy ROM as Satoru wants it: without a copier's header and exactly as long as
// its header says (0x8000 << the code at 0x148), padded with zeros or cut. Satoru finds the next
// game of a compilation by that size. A ROM whose header says no size (oddSize) is kept whole, and
// so is an MBC5 or "ROM only" ROM that is larger than its header says (biggerThanHeader): its
// header gets the size it has. A multicart that splitGames knows becomes its games' images.
func gameImage(d []byte) ([]byte, error) {
	if !hasLogo(d, 0x104) && hasLogo(d, 0x304) {
		d = d[512:]
	}
	d, err := unSintax(d) // a Sintax cart as a plain MBC5 ROM (sintax.go)
	if err != nil {
		return nil, err
	}
	d = unGGB81(d) // a GGB-81 cart as a plain MBC5 ROM (unl.go)
	if games := splitGames(d); games != nil {
		return games, nil // a multicart with its own mapper as its games, one after another (unl.go)
	}
	if !hasLogo(d, 0x104) && !otherHeader(d) || len(d) < 0x150 {
		return nil, errNoGame
	}
	if sachenHeader(d) { // no size in its header: Satoru takes a power of two (carts.go romSize)
		size := 0x8000
		for size < len(d) {
			size <<= 1
		}
		img := make([]byte, size)
		copy(img, d)
		return img, nil
	}
	if !rocketHeader(d) && oddSize(d) {
		img := make([]byte, (len(d)+0x7FFF)&^0x7FFF)
		copy(img, d)
		return img, nil
	}
	if code, bigger := biggerThanHeader(d); bigger {
		img := append([]byte(nil), d...)
		img[0x148] = code
		if img[0x147] == 0 {
			img[0x147] = 1 // MBC1
		}
		var c byte
		for i := 0x134; i <= 0x14C; i++ {
			c = c - img[i] - 1
		}
		img[0x14D] = c
		return img, nil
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
func build(emu []byte, games [][]byte) ([]byte, error) { return buildNamed(emu, games, nil) }

// buildNamed: build, with the names the games get in Satoru's list (names.go; "" or a missing one:
// the header's title). A build that does not know names gets none (takesNames).
func buildNamed(emu []byte, games [][]byte, names []string) ([]byte, error) {
	if !isSatoru(emu) {
		return nil, errNoEmu
	}
	if len(games) == 0 {
		return nil, errNoGames
	}
	out := append([]byte(nil), emu...)
	if all := listNames(games, names); all != nil && takesNames(emu) {
		out = append(out, namesTable(all)...)
	}
	at := []int{len(out)}
	for _, g := range games {
		img, err := gameImage(g)
		if err != nil {
			return nil, err
		}
		out = append(out, img...)
		if len(out) > maxSize {
			return nil, errTooBig
		}
		at = append(at, len(out))
	}
	for i := 0; i+2 < len(at); i++ { // does Satoru find the next game where it is? (a multicart that is split is several)
		p := at[i]
		for p < at[i+1] {
			p += romSize(out[p:])
		}
		if p != at[i+1] {
			return nil, noEndError{i}
		}
	}
	return out, nil
}

// noEndError: errNoEnd for games[game]
type noEndError struct{ game int }

func (e noEndError) Error() string { return errNoEnd.Error() }

// outName: the name the result gets if the user gives none: the game's with .gba (translated: trName), or
// compilation.gba for several, in the first game's folder.
func outName(games []string, translated bool) string {
	if len(games) != 1 {
		return filepath.Join(filepath.Dir(games[0]), "compilation.gba")
	}
	g := games[0]
	out := strings.TrimSuffix(g, filepath.Ext(g)) + ".gba"
	if translated {
		return trName(out)
	}
	return out
}

// trTag ends the name of a ROM with a translated game ("translated"), so that it is told from one without: Game-tl.gba
const trTag = "-tl"

// trName: the name of a ROM if its game is translated in it. A name that ends like that already stays as it is.
func trName(path string) string {
	ext := filepath.Ext(path)
	b := strings.TrimSuffix(path, ext)
	if n := len(b) - len(trTag); n >= 0 && strings.EqualFold(b[n:], trTag) {
		return path
	}
	dir, name := filepath.Split(b)
	if nameSize(name+ext) <= fileNameMax { // (a name that can be written must not become one that cannot)
		for nameSize(name+trTag+ext) > fileNameMax {
			_, n := utf8.DecodeLastRuneInString(name)
			name = name[:len(name)-n]
		}
	}
	return dir + name + trTag + ext
}

// fileNameMax: so long may a file's name be, without its folder: in bytes on Linux, else in the units of UTF-16
const fileNameMax = 255

func nameSize(s string) int {
	if runtime.GOOS == "linux" {
		return len(s)
	}
	return len(utf16.Encode([]rune(s)))
}
