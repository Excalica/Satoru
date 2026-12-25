// Names for Satoru's game list. A compilation's games stand in Satoru's selection menu under the
// titles in their headers (at most 16 capitals, often a code: "POKEMON_GLDAAUD"). The headers stay
// as they are: Satoru knows a game by its title and checksums (its colours, its fixes, its saves).
// Instead a table of names goes between the emulator and the first game, and a Satoru build that
// knows the table shows its names:
//
//	"SATORU-NAMES-1", two zeros     16 bytes
//	the table's size in bytes       4 bytes, little-endian (a multiple of 4)
//	the number of names             4 bytes
//	a name per game, in their order 24 bytes each: up to 23 characters ($20-$7E) and zeros;
//	                                empty: the header's title
package main

import (
	"bytes"
	"encoding/binary"
	"path/filepath"
	"strings"
)

const (
	namesMagic = "SATORU-NAMES-1\x00\x00"
	nameMax    = 23 // the characters of a name: the menu's line, up to its logo
	nameEntry  = 24
)

// takesNames: whether a Satoru build shows the names of a table: it holds the table's first bytes
// (it compares with them). An older build would take the table for a splash picture and find no
// game behind it, so it gets none; nor does a build that already holds a game, in front of which
// the table would have to go.
func takesNames(emu []byte) bool {
	return bytes.Contains(emu, []byte(namesMagic[:14])) && !holdsGame(emu)
}

// plainLetters: letters Satoru's font does not have, as the ones it has.
var plainLetters = map[rune]string{
	'ä': "ae", 'ö': "oe", 'ü': "ue", 'Ä': "Ae", 'Ö': "Oe", 'Ü': "Ue", 'ß': "ss",
	'á': "a", 'à': "a", 'â': "a", 'ã': "a", 'å': "a", 'Á': "A", 'À': "A", 'Â': "A", 'Ã': "A", 'Å': "A",
	'é': "e", 'è': "e", 'ê': "e", 'ë': "e", 'É': "E", 'È': "E", 'Ê': "E", 'Ë': "E",
	'í': "i", 'ì': "i", 'î': "i", 'ï': "i", 'Í': "I", 'Ì': "I", 'Î': "I", 'Ï': "I",
	'ó': "o", 'ò': "o", 'ô': "o", 'õ': "o", 'ø': "o", 'Ó': "O", 'Ò': "O", 'Ô': "O", 'Õ': "O", 'Ø': "O",
	'ú': "u", 'ù': "u", 'û': "u", 'Ú': "U", 'Ù': "U", 'Û': "U",
	'ñ': "n", 'Ñ': "N", 'ç': "c", 'Ç': "C", 'æ': "ae", 'Æ': "AE", 'œ': "oe", 'Œ': "OE",
	'’': "'", '‘': "'", '“': "\"", '”': "\"", '–': "-", '—': "-", '…': "...",
	// nine characters of ASCII whose places in Satoru's font hold others (pocketnes_text.c
	// lookup_character: ! " # $ % & ' ( ) are drawn with them)
	';': ",", '`': "'", '{': "(", '}': ")", '|': "/", '\\': "/", '~': "-", '^': "", '@': "",
	// '=' is the chip in front of the lines of Satoru's in-game list menus (pocketnes_text.h
	// MENU_CHIP_CHAR): a name with it showed a chip in the save menus
	'=': "-",
}

// cleanName: a name as the table holds it: the characters Satoru's font has ($20-$7E without ten
// of them; accented letters as plain ones, anything else left out), single spaces and none at its
// ends, at most nameMax long (a letter that became two is not cut in half).
func cleanName(s string) string {
	var b []byte
	for _, r := range s {
		p := ""
		switch plain, other := plainLetters[r]; {
		case other:
			p = plain
		case r == '\t' || r == '\n' || r == '\r':
			p = " "
		case r >= 0x20 && r <= 0x7E:
			p = string(r)
		}
		if p == " " && (len(b) == 0 || b[len(b)-1] == ' ') {
			continue
		}
		if len(b)+len(p) > nameMax {
			break
		}
		b = append(b, p...)
	}
	return strings.TrimSpace(string(b))
}

// wisdomTree: a Wisdom Tree cart, as oddSize and Satoru detect it (an empty header, WISDOM TREE in
// the code).
func wisdomTree(d []byte) bool {
	if len(d) < 0x150 || d[0x147] != 0 || d[0x14D] != 0xE7 || bytes.Count(d[0x134:0x14D], []byte{0}) != 0x19 ||
		bytes.Count(d[0xF0:0x100], []byte{0}) != 0x10 {
		return false
	}
	end := min(len(d), 0x20000)
	for i := 0x300; i+11 <= end; i++ {
		if string(d[i:i+6]) == "WISDOM" && string(d[i+7:i+11]) == "TREE" {
			return true
		}
	}
	return false
}

// headerName: the name Satoru's game list shows for a game image without a table (main.c
// getcartname and drawtextl): the header's title, on a Game Boy Color game without the
// manufacturer's code behind it, up to its first control character.
func headerName(img []byte) string {
	if len(img) < 0x150 {
		return ""
	}
	n := 16
	if img[0x143] >= 0x80 {
		n = 15
		if bytes.IndexByte(img[0x134+11:0x134+15], 0) < 0 {
			n = 11
		}
	}
	var b []byte
	for _, c := range img[0x134 : 0x134+n] {
		if c < 0x20 {
			break
		}
		if c > 0x7E {
			c = '?'
		}
		b = append(b, c)
	}
	if len(b) == 0 && wisdomTree(img) {
		return "WISDOM TREE"
	}
	return string(b)
}

// fileTitle: a name for the list from the file's own, up to its first bracket, for a cart whose header has none to show: the
// title of a Sachen cart is scrambled with the rest, Rocket Games' say "04" or "Title". "" for any other game.
func fileTitle(path string, d []byte) string {
	if !otherHeader(d) {
		return ""
	}
	s := path[strings.LastIndexAny(path, "/\\")+1:]
	s = strings.TrimSuffix(s, filepath.Ext(s))
	if i := strings.IndexAny(s, "(["); i > 0 {
		s = s[:i]
	}
	return cleanName(s)
}

// gameCount: how many games a chosen file is in Satoru's list: a multicart that splitGames knows
// is its games, any other ROM one.
func gameCount(d []byte) int {
	if !hasLogo(d, 0x104) && hasLogo(d, 0x304) {
		d = d[512:]
	}
	if u, err := unSintax(d); err == nil {
		d = u
	}
	d = unGGB81(d)
	if c, known := splitCarts[sha1Hex(d)]; known && splitGames(d) != nil {
		return c.games
	}
	return 1
}

// namesTable: the table for these names, one per game of the list.
func namesTable(names []string) []byte {
	t := make([]byte, 24+len(names)*nameEntry)
	copy(t, namesMagic)
	binary.LittleEndian.PutUint32(t[16:], uint32(len(t)))
	binary.LittleEndian.PutUint32(t[20:], uint32(len(names)))
	for i, n := range names {
		copy(t[24+i*nameEntry:], cleanName(n))
	}
	return t
}

// listNames: the names of the list's games for the files chosen: a file's own name ("" none), and
// none for the games of a multicart, which keep their titles. nil if no file has a name.
func listNames(games [][]byte, names []string) []string {
	var all []string
	some := false
	for i, g := range games {
		n := gameCount(g)
		name := ""
		if i < len(names) && n == 1 {
			name = cleanName(names[i])
		}
		some = some || name != ""
		all = append(all, name)
		for k := 1; k < n; k++ {
			all = append(all, "")
		}
	}
	if !some {
		return nil
	}
	return all
}
