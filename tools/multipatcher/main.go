// Satoru-Multi-Patcher, the program. On Windows it opens a window with the three steps (the Satoru
// file, the game or games, where to save), each explained there; files given as arguments or
// dropped on the .exe or the window are filled in. With -o, and on other systems, it works from
// the arguments alone: the Satoru build and the games are told apart by their headers.
//
//	satoru-multi-patcher.exe [satoru.gba] [game.gbc ...]          the window (Windows)
//	satoru-multi-patcher satoru.gba game.gbc [--name "Name"] [more.gb ...] -o out.gba
//
// The window's other two tabs patch a ROM (IPS, BPS, UPS; patch.go) and convert battery saves
// (save.go); without a window they are the arguments "patch" and "save" (tools.go):
//
//	satoru-multi-patcher patch rom.gbc patch.ips [second.ips] [-o out.gbc] [--keep-header]
//	satoru-multi-patcher save list|export|import ...
//
// Build: go build (for Windows from anywhere: GOOS=windows GOARCH=amd64 go build -ldflags "-H windowsgui").
// Without Windows there are no dialogs, only the arguments.
package main

import (
	"fmt"
	"os"
)

// version is the program's own version, not the emulator's: build.sh reads it from this line for the
// file names and the details Windows shows.
var version = "1.51"

type texts struct {
	title, pickEmu, pickGames, pickOut                           string
	noEmu, noGame, sizeCode, tooBig, holds, done, doneN, usage   string
	sintax                                                       string
	readErr, writeErr, noEmuArg, noGameArg, twoEmu, exists, what string
	badExt                                                       string
	// the window
	intro, h1, hint1, choose, emuOK, emuNone                   string
	h2, hint2, add, remove, up, down, gamesNone, gamesN, total string
	h3, hint3, saveAs, create, ready, notReady, created        string
	padded, cut, copier, whole                                 string
	nameLabel, nameReset, namesOld, nameMulti                  string
}

var en = texts{
	title:     "Satoru-Multi-Patcher",
	pickEmu:   "Choose the Satoru file (for example satoru_v0.32.0_superchis.gba)",
	pickGames: "Choose the Game Boy ROM (several: a selection menu)",
	pickOut:   "Save the finished ROM as",
	noEmu:     "%s\n\nis not a Satoru build (no SATORU in its GBA header). Choose the emulator's .gba file.",
	noGame:    "%s\n\nis not a Game Boy ROM (no header logo).",
	sizeCode:  "%s\n\nhas ROM size code %d in its header, which is not supported.",
	sintax:    "%s\n\nis a Sintax cart (encrypted banks) this version does not know. Its \"(Cracked)\" dump, if there is one, runs.",
	tooBig:    "The result would be too big for a GBA cart (32 MB at most).",
	holds:     "%s\n\nalready holds a game. With it the result has that game first.\n\nUse it anyway?",
	done:      "Created\n\n%s\n\n(%s). Copy it to your flash cart like any GBA game.",
	doneN:     "Created\n\n%s\n\n(%s, %d games with a selection menu). Copy it to your flash cart like any GBA game.",
	readErr:   "Cannot read %s:\n%v",
	writeErr:  "Cannot write %s:\n%v",
	noEmuArg:  "None of the files is a Satoru build. Give the emulator's .gba file too.",
	noGameArg: "None of the files is a Game Boy ROM. Give the game too.",
	twoEmu:    "Two of the files are Satoru builds:\n\n%s\n%s\n\nGive one.",
	exists:    "%s\n\nexists already. Replace it?",
	what:      "%s\n\nis neither a Satoru build nor a Game Boy ROM.",
	badExt:    "%s\n\nis not a file type this program opens here. It takes: %s.",
	usage:     "usage: satoru-multi-patcher satoru.gba game.gbc [--name \"Name\"] [more.gb ...] [-o out.gba]\n",

	intro:     "Makes a playable GBA ROM from Satoru and your Game Boy game. Choose the two files below, then press \"Create ROM\". You can also drop the files on this window.",
	h1:        "1.  Satoru (the emulator)",
	hint1:     "The Satoru file for your flash cart, e.g. Satoru_v1.1.gba",
	choose:    "Choose...",
	emuOK:     "Satoru build recognised (%s).",
	emuNone:   "No file chosen yet.",
	h2:        "2.  Your game",
	hint2:     "A Game Boy ROM (.gb or .gbc). With several games Satoru shows a selection menu.",
	add:       "Add...",
	remove:    "Remove",
	up:        "Up",
	down:      "Down",
	gamesNone: "No game chosen yet.",
	gamesN:    "%d games: Satoru will show a selection menu, in this order.",
	total:     "1 game.",
	h3:        "3.  The finished ROM",
	hint3:     "Where the playable ROM is saved. Copy that file to your flash cart.",
	saveAs:    "Save as...",
	create:    "Create ROM",
	ready:     "Ready: the result will be %s.",
	notReady:  "Choose the Satoru file and at least one game.",
	created:   "Created %s (%s). Copy it to your flash cart like any GBA game.",
	padded:    "padded",
	cut:       "cut to header size",
	copier:    "copier header removed",
	whole:     "larger than its header says: kept whole",
	nameLabel: "Name of the selected game in Satoru's game list (up to 23 characters):",
	nameReset: "Reset",
	namesOld:  "This Satoru build does not show own names yet (newer builds do): its game list will have the titles from the games.",
	nameMulti: "A multicart: its games keep their own titles.",
}

var de = texts{
	title:     "Satoru-Multi-Patcher",
	pickEmu:   "Satoru-Datei auswählen (zum Beispiel satoru_v0.32.0_superchis.gba)",
	pickGames: "Game-Boy-ROM auswählen (mehrere: Auswahlmenü)",
	pickOut:   "Fertige ROM speichern unter",
	noEmu:     "%s\n\nist kein Satoru-Build (kein SATORU im GBA-Header). Wähle die .gba-Datei des Emulators.",
	noGame:    "%s\n\nist keine Game-Boy-ROM (kein Header-Logo).",
	sizeCode:  "%s\n\nhat im Header den ROM-Größencode %d, der nicht unterstützt wird.",
	sintax:    "%s\n\nist ein Sintax-Modul (verschlüsselte Bänke), das diese Version nicht kennt. Seine \"(Cracked)\"-Fassung läuft, falls es eine gibt.",
	tooBig:    "Das Ergebnis wäre zu groß für ein GBA-Modul (höchstens 32 MB).",
	holds:     "%s\n\nenthält schon ein Spiel. Damit steht dieses Spiel im Ergebnis vorn.\n\nTrotzdem verwenden?",
	done:      "Erstellt:\n\n%s\n\n(%s). Kopiere die Datei wie jedes GBA-Spiel auf dein Flashmodul.",
	doneN:     "Erstellt:\n\n%s\n\n(%s, %d Spiele mit Auswahlmenü). Kopiere die Datei wie jedes GBA-Spiel auf dein Flashmodul.",
	readErr:   "%s kann nicht gelesen werden:\n%v",
	writeErr:  "%s kann nicht geschrieben werden:\n%v",
	noEmuArg:  "Keine der Dateien ist ein Satoru-Build. Gib auch die .gba-Datei des Emulators an.",
	noGameArg: "Keine der Dateien ist eine Game-Boy-ROM. Gib auch das Spiel an.",
	twoEmu:    "Zwei der Dateien sind Satoru-Builds:\n\n%s\n%s\n\nGib nur einen an.",
	exists:    "%s\n\ngibt es schon. Ersetzen?",
	what:      "%s\n\nist weder ein Satoru-Build noch eine Game-Boy-ROM.",
	badExt:    "%s\n\nist kein Dateityp, den das Programm hier öffnet. Erlaubt sind: %s.",
	usage:     "Aufruf: satoru-multi-patcher satoru.gba spiel.gbc [--name \"Name\"] [mehr.gb ...] [-o aus.gba]\n",

	intro:     "Erstellt aus Satoru und deinem Game-Boy-Spiel eine spielbare GBA-ROM. Wähle unten die beiden Dateien und drücke dann \"ROM erstellen\". Du kannst die Dateien auch auf dieses Fenster ziehen.",
	h1:        "1.  Satoru (der Emulator)",
	hint1:     "Die Satoru-Datei für dein Flashmodul. z.B. Satoru_v1.1.gba",
	choose:    "Auswählen...",
	emuOK:     "Satoru-Build erkannt (%s).",
	emuNone:   "Noch keine Datei gewählt.",
	h2:        "2.  Dein Spiel",
	hint2:     "Eine Game-Boy-ROM (.gb oder .gbc). Bei mehreren Spielen zeigt Satoru ein Auswahlmenü.",
	add:       "Hinzufügen...",
	remove:    "Entfernen",
	up:        "Auf",
	down:      "Ab",
	gamesNone: "Noch kein Spiel gewählt.",
	gamesN:    "%d Spiele: Satoru zeigt ein Auswahlmenü, in dieser Reihenfolge.",
	total:     "1 Spiel.",
	h3:        "3.  Die fertige ROM",
	hint3:     "Wo die spielbare ROM gespeichert wird. Kopiere diese Datei auf dein Flashmodul.",
	saveAs:    "Speichern unter...",
	create:    "ROM erstellen",
	ready:     "Bereit: Das Ergebnis wird %s groß.",
	notReady:  "Wähle die Satoru-Datei und mindestens ein Spiel.",
	created:   "Erstellt: %s (%s). Kopiere die Datei wie jedes GBA-Spiel auf dein Flashmodul.",
	padded:    "aufgefüllt",
	cut:       "auf Header-Größe gekürzt",
	copier:    "Kopierer-Header entfernt",
	whole:     "größer als im Header angegeben: ganz übernommen",
	nameLabel: "Name des markierten Spiels in Satorus Auswahlmenü (bis 23 Zeichen):",
	nameReset: "Zurücksetzen",
	namesOld:  "Dieser Satoru-Build zeigt eigene Namen noch nicht an (erst neuere Builds): Im Auswahlmenü stehen die Titel aus den Spielen.",
	nameMulti: "Ein Multicart: Seine Spiele behalten ihre eigenen Titel.",
}

var t = &en

func sizeText(n int) string {
	if n >= 1<<20 {
		return fmt.Sprintf("%.2f MB", float64(n)/(1<<20))
	}
	return fmt.Sprintf("%d KB", (n+1023)/1024)
}

// gameError words an error of gameImage or build for the game at path.
func gameError(path string, err error) string {
	if e, ok := err.(sizeCodeError); ok {
		return fmt.Sprintf(t.sizeCode, path, e.code)
	}
	if err == errTooBig {
		return t.tooBig
	}
	if err == errSintax {
		return fmt.Sprintf(t.sintax, path)
	}
	return fmt.Sprintf(t.noGame, path)
}

func main() { os.Exit(run(os.Args[1:])) }

func run(args []string) int {
	setLang(systemLang())
	if len(args) > 0 && args[0] == "patch" {
		return runPatch(args[1:])
	}
	if len(args) > 0 && args[0] == "save" {
		return runSave(args[1:])
	}
	var emuPath, out string
	var gamePaths, names []string
	var emu []byte
	var games [][]byte

	hasOut := false
	for _, a := range args {
		hasOut = hasOut || a == "-o"
		if a == "-h" || a == "--help" {
			fmt.Printf("%s %s\n", t.title, version)
			fmt.Print(t.usage, tt.pUsage, tt.sUsage)
			return 0
		}
	}
	if hasDialogs && !hasOut {
		return window(args) // the files given (dropped on the .exe) are filled in
	}
	if len(args) == 0 {
		fmt.Fprintf(os.Stderr, "%s %s\n", t.title, version)
		fmt.Fprint(os.Stderr, t.usage, tt.pUsage, tt.sUsage)
		return 2
	}
	{
		for i := 0; i < len(args); i++ {
			if args[i] == "-o" && i+1 < len(args) {
				i++
				out = args[i]
				continue
			}
			if args[i] == "--name" && i+1 < len(args) && len(games) > 0 { // the game before it, in Satoru's list
				i++
				for len(names) < len(games) {
					names = append(names, "")
				}
				names[len(games)-1] = args[i]
				continue
			}
			d, err := os.ReadFile(args[i])
			switch {
			case err != nil:
				fail(fmt.Sprintf(t.readErr, args[i], err))
				return 1
			case isSatoru(d) && emu != nil:
				fail(fmt.Sprintf(t.twoEmu, emuPath, args[i]))
				return 1
			case isSatoru(d):
				emu, emuPath = d, args[i]
			case isGame(d):
				games, gamePaths = append(games, d), append(gamePaths, args[i])
			default:
				fail(fmt.Sprintf(t.what, args[i]))
				return 1
			}
		}
		if emu == nil {
			fail(t.noEmuArg)
			return 1
		}
		if games == nil {
			fail(t.noGameArg)
			return 1
		}
		if out == "" {
			out = outName(gamePaths)
			if _, err := os.Stat(out); err == nil && hasDialogs && !ask(fmt.Sprintf(t.exists, out)) {
				return 1
			}
		}
	}

	rom, err := buildNamed(emu, games, names)
	if err != nil {
		for i, g := range games { // which game it was
			if _, e := gameImage(g); e != nil {
				fail(gameError(gamePaths[i], e))
				return 1
			}
		}
		fail(gameError("", err))
		return 1
	}
	if err := os.WriteFile(out, rom, 0o644); err != nil {
		fail(fmt.Sprintf(t.writeErr, out, err))
		return 1
	}
	entries := 0 // of Satoru's list: a multicart that is split is its games
	for i, g := range games {
		n := gameCount(g)
		entries += n
		if n > 1 && i < len(names) && cleanName(names[i]) != "" {
			info(gamePaths[i] + "\n\n" + t.nameMulti)
		}
	}
	if entries > 1 {
		info(fmt.Sprintf(t.doneN, out, sizeText(len(rom)), entries))
	} else {
		info(fmt.Sprintf(t.done, out, sizeText(len(rom))))
	}
	if listNames(games, names) != nil && !takesNames(emu) {
		info(t.namesOld)
	}
	return 0
}
