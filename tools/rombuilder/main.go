// Satoru ROM Builder, the program: with no arguments (a double click on Windows) it asks for the
// Satoru file, the game or games and where to save the result, in the system's file dialogs. With
// files as arguments (also: files dropped on the .exe) it tells the Satoru build and the games
// apart by their headers and writes the result next to the first game; -o names it.
//
//	satoru-rom-builder.exe                                    the dialogs
//	satoru-rom-builder satoru.gba game.gbc [more.gb ...] [-o out.gba]
//
// Build: go build (for Windows from anywhere: GOOS=windows GOARCH=amd64 go build -ldflags "-H windowsgui").
// Without Windows there are no dialogs, only the arguments.
package main

import (
	"fmt"
	"os"
	"path/filepath"
)

type texts struct {
	title, pickEmu, pickGames, pickOut                           string
	noEmu, noGame, sizeCode, tooBig, holds, done, doneN, usage   string
	readErr, writeErr, noEmuArg, noGameArg, twoEmu, exists, what string
}

var en = texts{
	title:     "Satoru ROM Builder",
	pickEmu:   "Step 1 of 3: choose the Satoru file (for example satoru_v0.32.0_superchis.gba)",
	pickGames: "Step 2 of 3: choose the Game Boy ROM (several: a selection menu)",
	pickOut:   "Step 3 of 3: save the finished ROM as",
	noEmu:     "%s\n\nis not a Satoru build (no SATORU in its GBA header). Choose the emulator's .gba file.",
	noGame:    "%s\n\nis not a Game Boy ROM (no header logo).",
	sizeCode:  "%s\n\nhas ROM size code %d in its header, which is not supported.",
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
	usage:     "usage: satoru-rom-builder satoru.gba game.gbc [more.gb ...] [-o out.gba]\n",
}

var de = texts{
	title:     "Satoru ROM Builder",
	pickEmu:   "Schritt 1 von 3: Satoru-Datei auswählen (zum Beispiel satoru_v0.32.0_superchis.gba)",
	pickGames: "Schritt 2 von 3: Game-Boy-ROM auswählen (mehrere: Auswahlmenü)",
	pickOut:   "Schritt 3 von 3: fertige ROM speichern unter",
	noEmu:     "%s\n\nist kein Satoru-Build (kein SATORU im GBA-Header). Wähle die .gba-Datei des Emulators.",
	noGame:    "%s\n\nist keine Game-Boy-ROM (kein Header-Logo).",
	sizeCode:  "%s\n\nhat im Header den ROM-Größencode %d, der nicht unterstützt wird.",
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
	usage:     "Aufruf: satoru-rom-builder satoru.gba spiel.gbc [mehr.gb ...] [-o aus.gba]\n",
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
	return fmt.Sprintf(t.noGame, path)
}

func main() { os.Exit(run(os.Args[1:])) }

func run(args []string) int {
	t = language()
	var emuPath, out string
	var gamePaths []string
	var emu []byte
	var games [][]byte

	if len(args) == 0 {
		if !hasDialogs {
			fmt.Fprint(os.Stderr, t.usage)
			return 2
		}
		for emu == nil { // step 1: the emulator
			emuPath = pickEmu()
			if emuPath == "" {
				return 1
			}
			d, err := os.ReadFile(emuPath)
			if err != nil {
				fail(fmt.Sprintf(t.readErr, emuPath, err))
			} else if !isSatoru(d) {
				fail(fmt.Sprintf(t.noEmu, emuPath))
			} else if !holdsGame(d) || ask(fmt.Sprintf(t.holds, emuPath)) {
				emu = d
			}
		}
		for games == nil { // step 2: the games
			gamePaths = pickGames(filepath.Dir(emuPath))
			if len(gamePaths) == 0 {
				return 1
			}
			for _, p := range gamePaths {
				d, err := os.ReadFile(p)
				if err == nil {
					_, err = gameImage(d)
					if err != nil {
						fail(gameError(p, err))
					}
				} else {
					fail(fmt.Sprintf(t.readErr, p, err))
				}
				if err != nil {
					games = nil
					break
				}
				games = append(games, d)
			}
		}
		out = pickOut(outName(gamePaths)) // step 3: where to
		if out == "" {
			return 1
		}
	} else {
		for i := 0; i < len(args); i++ {
			if args[i] == "-o" && i+1 < len(args) {
				i++
				out = args[i]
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

	rom, err := build(emu, games)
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
	if len(games) > 1 {
		info(fmt.Sprintf(t.doneN, out, sizeText(len(rom)), len(games)))
	} else {
		info(fmt.Sprintf(t.done, out, sizeText(len(rom))))
	}
	return 0
}
