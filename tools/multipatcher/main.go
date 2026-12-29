// Satoru-Multi-Patcher, the program. On Windows it opens a window with the three steps (the Satoru
// file, the game or games, where to save), each explained there; files given as arguments or
// dropped on the .exe or the window are filled in. With -o, and on other systems, it works from
// the arguments alone: the Satoru build and the games are told apart by their headers.
//
//	satoru-multi-patcher.exe [satoru.gba] [game.gbc ...]          the window (Windows)
//	satoru-multi-patcher satoru.gba game.gbc [--name "Name"] [more.gb ...] [--translator | --no-translator] -o out.gba
//
// "bulk" makes a ROM of every game in a folder and the folders in it (bulk.go):
//
//	satoru-multi-patcher bulk satoru.gba FOLDER [-o FOLDER2]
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
	"bytes"
	"fmt"
	"os"
)

// version is the program's version, the same number as Satoru's. A letter behind it is a correction (2.0a) of this program or of
// Satoru: the two belong together all the same (belongs). build.sh reads it from this line for the file names and the details
// Windows shows.
var version = "2.0a"

// The release of Satoru this program belongs to, and the beginning of its files' names. The window's title and the
// texts say it: the translator takes the files of that release only (tr_data.bin).
const (
	emulator      = "v2.0a"
	emulatorFiles = "satoru_v2.0a"
)

// programName is the window's title, and what the program says of itself on a command line.
func programName(t *texts) string {
	return t.title + " v" + version + " (Satoru " + emulator + ")"
}

// emuText is what the program says of the Satoru file d: its version, and if it is not of the release this program
// belongs to, that it is not.
func emuText(t *texts, d []byte) string {
	v := satoruVersion(d)
	if belongs(v) {
		return fmt.Sprintf(t.emuOK, v, sizeText(len(d)))
	}
	if v == "" {
		v = "?"
	}
	return fmt.Sprintf(t.emuOther, v)
}

// belongs: is Satoru version v of this program's release? A letter behind the number does not count.
func belongs(v string) bool { return withoutLetter(v) == withoutLetter(emulator) }

func withoutLetter(v string) string {
	if n := len(v) - 1; n > 0 && 'a' <= v[n] && v[n] <= 'z' && '0' <= v[n-1] && v[n-1] <= '9' {
		return v[:n]
	}
	return v
}

type texts struct {
	title, pickEmu, pickGames, pickOut                                string
	noEmu, noGame, sizeCode, noEnd, tooBig, holds, done, doneN, usage string
	sintax                                                            string
	readErr, writeErr, noEmuArg, noGameArg, twoEmu, exists, what      string
	outIsIn, badArg                                                   string
	badExt                                                            string
	superFW                                                           string // doneNote
	// the window
	intro, h1, hint1, choose, emuOK, emuNone, emuOther         string
	h2, hint2, add, remove, up, down, gamesNone, gamesN, total string
	h3, hint3, saveAs, create, ready, notReady, created        string
	padded, cut, copier, whole                                 string
	nameLabel, nameReset, namesOld, nameMulti                  string
	// the translator (translate.go)
	trBox, trNote, trOne, trOther, trNone, trYes, trSame, trFull, trNormal, trTo, trDone, trReady, trFail, trHolds string
}

var en = texts{
	title:     "Satoru-Multi-Patcher",
	pickEmu:   "Choose the Satoru file (for example " + emulatorFiles + "_superchis.gba)",
	pickGames: "Choose the Game Boy ROM (several: a selection menu)",
	pickOut:   "Save the finished ROM as",
	noEmu:     "%s\n\nis not a Satoru build (no SATORU in its GBA header). Choose the emulator's .gba file.",
	noGame:    "%s\n\nis not a Game Boy ROM (no header logo).",
	sizeCode:  "%s\n\nhas ROM size code %d in its header, which is not supported.",
	noEnd:     "%s\n\ndoes not say in its header how big it is, and Satoru would not find the game behind it. Put this one at the end of the list.",
	sintax:    "%s\n\nis a Sintax cart (encrypted banks) this version does not know. Its \"(Cracked)\" dump, if there is one, runs.",
	tooBig:    "The result would be too big for a GBA cart (32 MB at most).",
	holds:     "%s\n\nalready holds a game. With it the result has that game first.\n\nUse it anyway?",
	done:      "Created:\n\n%s\n\n(%s). Copy it to your flash cart like any GBA game.",
	doneN:     "Created:\n\n%s\n\n(%s, %d games with a selection menu). Copy it to your flash cart like any GBA game.",
	superFW:   "SuperChis and SuperCard: if you replace a file of the same name on the SD card, run PatchEngine in SuperFW once more (Patching options). Otherwise the screen stays white.",
	readErr:   "Cannot read %s:\n%v",
	writeErr:  "Cannot write %s:\n%v",
	noEmuArg:  "None of the files is a Satoru build. Give the emulator's .gba file too.",
	noGameArg: "None of the files is a Game Boy ROM. Give the game too.",
	twoEmu:    "Two of the files are Satoru builds:\n\n%s\n%s\n\nGive one.",
	exists:    "%s\n\nexists already. Replace it?",
	outIsIn:   "%s\n\nis one of the files the new ROM is made from. Choose another name for the ROM, so that this file stays as it is.",
	badArg:    "%s is in the wrong place. --name \"Name\" goes behind its game, -o in front of the new file's name.",
	what:      "%s\n\nis neither a Satoru build nor a Game Boy ROM.",
	badExt:    "%s\n\nis not a file type this program opens here. It takes: %s.",
	usage:     "usage: satoru-multi-patcher satoru.gba game.gbc [--name \"Name\"] [more.gb ...] [--translator | --no-translator] [-o out.gba]\n",

	intro:     "Makes a playable GBA ROM from Satoru and your Game Boy game. Choose the two files below, then press \"Create ROM\". You can also drop the files on this window.",
	h1:        "1.  Satoru (the emulator)",
	hint1:     "The Satoru file for your flash cart, e.g. " + emulatorFiles + ".gba",
	choose:    "Choose...",
	emuOK:     "Satoru %s recognised (%s).",
	emuNone:   "No file chosen yet. For Satoru " + emulator + ".",
	emuOther:  "This is Satoru %s. Multi-Patcher v" + version + " belongs to Satoru " + emulator + ".",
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

	trBox:    "Translator: make the game faster, if there is a translation for it",
	trNote:   "Works with a single game and Satoru " + emulator + ".",
	trOne:    "Only a single game can be translated. A list of games is made as always.",
	trOther:  "There are no translations for this Satoru file. The game is made as always.",
	trNone:   "There is no translation for this game (or this version of it). It is made as always.",
	trYes:    "Translation found. Share of full speed: %s. The game has no cheats then.",
	trSame:   "Translation found, but the game is as fast without it: %s. With it there are no cheats.",
	trFull:   "full screen",
	trNormal: "normal screen",
	trTo:     "%s from %.0f to %.0f %%",
	trDone:   "Translated:",
	trReady:  "Ready: the game will be translated. That takes a moment.",
	trFail:   "The translation did not pass its own check, so no ROM was written. Switch the translator off (--no-translator) to create it without.",
	trHolds:  "%s\n\nis a finished ROM with a translated game, and no other game can be added to it. Choose the original Satoru file.",
}

var de = texts{
	title:     "Satoru-Multi-Patcher",
	pickEmu:   "Satoru-Datei auswählen (zum Beispiel " + emulatorFiles + "_superchis.gba)",
	pickGames: "Game-Boy-ROM auswählen (mehrere: Auswahlmenü)",
	pickOut:   "Fertige ROM speichern unter",
	noEmu:     "%s\n\nist kein Satoru-Build (kein SATORU im GBA-Header). Wähle die .gba-Datei des Emulators.",
	noGame:    "%s\n\nist keine Game-Boy-ROM (kein Header-Logo).",
	sizeCode:  "%s\n\nhat im Header den ROM-Größencode %d, der nicht unterstützt wird.",
	noEnd:     "%s\n\nsagt im Header nicht, wie groß es ist, und Satoru fände das Spiel dahinter nicht. Setze dieses ans Ende der Liste.",
	sintax:    "%s\n\nist ein Sintax-Modul (verschlüsselte Bänke), das diese Version nicht kennt. Seine \"(Cracked)\"-Fassung läuft, falls es eine gibt.",
	tooBig:    "Das Ergebnis wäre zu groß für ein GBA-Modul (höchstens 32 MB).",
	holds:     "%s\n\nenthält schon ein Spiel. Damit steht dieses Spiel im Ergebnis vorn.\n\nTrotzdem verwenden?",
	done:      "Erstellt:\n\n%s\n\n(%s). Kopiere die Datei wie jedes GBA-Spiel auf dein Flashmodul.",
	doneN:     "Erstellt:\n\n%s\n\n(%s, %d Spiele mit Auswahlmenü). Kopiere die Datei wie jedes GBA-Spiel auf dein Flashmodul.",
	superFW:   "SuperChis und SuperCard: Ersetzt du auf der SD-Karte eine Datei mit demselben Namen, dann führe in SuperFW PatchEngine noch einmal aus (Patch-Optionen). Sonst bleibt der Bildschirm weiß.",
	readErr:   "%s kann nicht gelesen werden:\n%v",
	writeErr:  "%s kann nicht geschrieben werden:\n%v",
	noEmuArg:  "Keine der Dateien ist ein Satoru-Build. Gib auch die .gba-Datei des Emulators an.",
	noGameArg: "Keine der Dateien ist eine Game-Boy-ROM. Gib auch das Spiel an.",
	twoEmu:    "Zwei der Dateien sind Satoru-Builds:\n\n%s\n%s\n\nGib nur einen an.",
	exists:    "%s\n\ngibt es schon. Ersetzen?",
	outIsIn:   "%s\n\nist eine der Dateien, aus denen die neue ROM entsteht. Wähle für die ROM einen anderen Namen, damit diese Datei erhalten bleibt.",
	badArg:    "%s steht an der falschen Stelle. --name \"Name\" kommt hinter das Spiel, -o vor den Namen der neuen Datei.",
	what:      "%s\n\nist weder ein Satoru-Build noch eine Game-Boy-ROM.",
	badExt:    "%s\n\nist kein Dateityp, den das Programm hier öffnet. Erlaubt sind: %s.",
	usage:     "Aufruf: satoru-multi-patcher satoru.gba spiel.gbc [--name \"Name\"] [mehr.gb ...] [--translator | --no-translator] [-o aus.gba]\n",

	intro:     "Erstellt aus Satoru und deinem Game-Boy-Spiel eine spielbare GBA-ROM. Wähle unten die beiden Dateien und drücke dann \"ROM erstellen\". Du kannst die Dateien auch auf dieses Fenster ziehen.",
	h1:        "1.  Satoru (der Emulator)",
	hint1:     "Die Satoru-Datei für dein Flashmodul, z.B. " + emulatorFiles + ".gba",
	choose:    "Auswählen...",
	emuOK:     "Satoru %s erkannt (%s).",
	emuNone:   "Noch keine Datei gewählt. Für Satoru " + emulator + ".",
	emuOther:  "Das ist Satoru %s. Multi-Patcher v" + version + " gehört zu Satoru " + emulator + ".",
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

	trBox:    "Translator: Spiel schneller machen, wenn es dafür eine Übersetzung gibt",
	trNote:   "Geht mit einem einzelnen Spiel und Satoru " + emulator + ".",
	trOne:    "Nur ein einzelnes Spiel lässt sich übersetzen. Eine Sammlung wird wie immer erstellt.",
	trOther:  "Für diese Satoru-Datei gibt es keine Übersetzungen. Das Spiel wird wie immer erstellt.",
	trNone:   "Für dieses Spiel (oder diese Fassung davon) gibt es keine Übersetzung. Es wird wie immer erstellt.",
	trYes:    "Übersetzung gefunden. Anteil am vollen Tempo: %s. Cheats gibt es dann nicht.",
	trSame:   "Übersetzung gefunden, das Spiel ist aber auch ohne sie so schnell: %s. Mit ihr gibt es keine Cheats.",
	trFull:   "Vollbild",
	trNormal: "Normalbild",
	trTo:     "%s von %.0f auf %.0f %%",
	trDone:   "Übersetzt:",
	trReady:  "Bereit: Das Spiel wird übersetzt. Das dauert einen Moment.",
	trFail:   "Die Übersetzung hat ihre eigene Prüfung nicht bestanden, deshalb wurde keine ROM geschrieben. Schalte den Translator aus (--no-translator), um sie ohne ihn zu erstellen.",
	trHolds:  "%s\n\nist eine fertige ROM mit einem übersetzten Spiel, dazu lässt sich kein weiteres Spiel hinzufügen. Wähle die ursprüngliche Satoru-Datei.",
}

var t = &en

// doneNote: what a player has to do on the cart with this Satoru file. SuperFW keeps the patches it made for a file by its name, and
// puts them into any other file of that name, too. The SuperChis build has the name SuperFW looks for (src/directsave.s).
func doneNote(emu []byte) string {
	if bytes.Contains(emu, []byte("FLASH1M_V103")) {
		return "\n\n" + t.superFW
	}
	return ""
}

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
	if _, ok := err.(noEndError); ok {
		return fmt.Sprintf(t.noEnd, path)
	}
	if err == errTooBig {
		return t.tooBig
	}
	if err == errSintax {
		return fmt.Sprintf(t.sintax, path)
	}
	if err == errTranslate {
		return t.trFail
	}
	if err == errTranslated {
		return fmt.Sprintf(t.trHolds, path)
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
	if len(args) > 0 && args[0] == "bulk" {
		return runBulk(args[1:])
	}
	var emuPath, out string
	var gamePaths, names []string
	var emu []byte
	var games [][]byte

	hasOut, translate := false, ""
	for _, a := range args {
		hasOut = hasOut || a == "-o"
		if a == "-h" || a == "--help" {
			fmt.Println(programName(t))
			fmt.Print(t.usage, bulkT().usage, tt.pUsage, tt.sUsage)
			return 0
		}
	}
	if hasDialogs && !hasOut {
		return window(args) // the files given (dropped on the .exe) are filled in
	}
	if len(args) == 0 {
		fmt.Fprintln(os.Stderr, programName(t))
		fmt.Fprint(os.Stderr, t.usage, bulkT().usage, tt.pUsage, tt.sUsage)
		return 2
	}
	{
		for i := 0; i < len(args); i++ {
			if args[i] == "-o" && i+1 < len(args) {
				i++
				out = args[i]
				continue
			}
			if args[i] == "--translator" || args[i] == "--no-translator" {
				translate = args[i]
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
			if args[i] == "-o" || args[i] == "--name" { // nothing behind it, or no game before the name
				fail(fmt.Sprintf(t.badArg, args[i]))
				return 1
			}
			d, err := os.ReadFile(args[i])
			switch {
			case err != nil:
				fail(fmt.Sprintf(t.readErr, args[i], err))
				return 1
			case isSatoru(d) && emu != nil:
				fail(fmt.Sprintf(t.twoEmu, emuPath, args[i]))
				return 1
			case isSatoru(d) && holdsTranslation(d):
				fail(fmt.Sprintf(t.trHolds, args[i]))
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
	}
	found, note := translation(emu, games)
	wanted := translate == "--translator" || translate == "" && found != nil && found.worth()
	if out == "" {
		out = outName(gamePaths, wanted && found != nil)
		if _, err := os.Stat(out); err == nil && hasDialogs && !ask(fmt.Sprintf(t.exists, out)) {
			return 1
		}
	}

	if in := overwrites(out, append([]string{emuPath}, gamePaths...)); in != "" {
		fail(fmt.Sprintf(t.outIsIn, in))
		return 1
	}
	if !belongs(satoruVersion(emu)) { // (it may do all the same: said, not refused)
		fmt.Fprintln(os.Stderr, emuText(t, emu))
	}
	for i, g := range games { // a cart whose header has no title to show: its file's name
		if n := fileTitle(gamePaths[i], g); n != "" && (i >= len(names) || names[i] == "") {
			for len(names) <= i {
				names = append(names, "")
			}
			names[i] = n
		}
	}
	rom, translated, err := makeROM(emu, games, names, wanted)
	if err != nil {
		for i, g := range games { // which game it was
			if _, e := gameImage(g); e != nil {
				fail(gameError(gamePaths[i], e))
				return 1
			}
		}
		path := ""
		if e, ok := err.(noEndError); ok {
			path = gamePaths[e.game]
		}
		fail(gameError(path, err))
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
	if translated {
		i, _ := translation(emu, games)
		info(fmt.Sprintf(t.done, out, sizeText(len(rom))) + "\n\n" + t.trDone + " " + tempoMessage(i) + doneNote(emu))
	} else if entries > 1 {
		info(fmt.Sprintf(t.doneN, out, sizeText(len(rom)), entries) + doneNote(emu))
	} else {
		info(fmt.Sprintf(t.done, out, sizeText(len(rom))) + doneNote(emu))
	}
	if !translated && (translate == "--translator" || translate == "" && found != nil) { // why it was not
		info(note)
	}
	if listNames(games, names) != nil && !takesNames(emu) {
		info(t.namesOld)
	}
	return 0
}
