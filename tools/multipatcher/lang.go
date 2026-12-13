package main

import "strings"

// The languages of the program, in the order of Satoru's own menu. The window offers them beside
// the designs and keeps the choice; without one it starts in the system's language, in English if
// that is none of these.
type lang struct {
	code, name string
	t          *texts
	tt         *toolTexts
}

var langs = []lang{
	{"EN", "English", &en, &enTools},
	{"DE", "Deutsch", &de, &deTools},
	{"ES", "Español", &es, &esTools},
	{"FR", "Français", &fr, &frTools},
	{"IT", "Italiano", &it, &itTools},
}

var langNow int // index into langs

func setLang(i int) {
	if i < 0 || i >= len(langs) {
		i = 0
	}
	langNow = i
	t, tt = langs[i].t, langs[i].tt
}

// langByCode: the language a code names ("de", "DE", "de_CH.UTF-8"), -1 if none.
func langByCode(code string) int {
	code = strings.ToUpper(strings.TrimSpace(code))
	for i, l := range langs {
		if strings.HasPrefix(code, l.code) {
			return i
		}
	}
	return -1
}

// The file types each place opens, and no others: the dialogs offer only these (no "*.*"), and a
// file of another type dropped on the window or named on its command line is refused.
var (
	emuExts   = []string{".gba"}
	gameExts  = []string{".gb", ".gbc", ".sgb", ".cgb", ".gbx"} // .gbx: Sintax dumps (sintax.go)
	romExts   = []string{".gb", ".gbc", ".sgb", ".cgb", ".gbx", ".gba", ".z64", ".n64", ".v64", ".bin", ".iso"}
	patchExts = []string{".ips", ".ebp", ".bps", ".ups", ".xdelta", ".vcdiff", ".bdf", ".bsdiff", ".aps", ".rup", ".ppf", ".mod"}
	saveExts  = []string{".sav", ".srm", ".ram", ".sa1"}
)
