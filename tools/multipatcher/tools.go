// The two other things the program does besides building a ROM, as the window's second and third
// tab and as the arguments "patch" and "save" use them: files in, a file out, and a sentence for
// the user about what happened. The texts of both are here too.
package main

import (
	"errors"
	"fmt"
	"os"
	"path/filepath"
	"strconv"
	"strings"
	"time"
)

type toolTexts struct {
	tabBuild, tabPatch, tabSave string

	// patching
	pIntro, pH1, pHintROM, pHintPatch, pH2, pHint2, pH3, pHint3, clear, pFix, pUse, pGo string
	pickROM, pickPatch, pickPatched                                                     string
	pNotReady, pReady, pDone, pCopier, pFixed, pTwo                                     string
	pNoPatch, pDamaged, pWrongROM, pApplied, pTooBig, pIsPatch, pUnsupported            string

	// advanced mode: the limits
	advanced, advWarn, tabLimits, lIntro, lStandard, lApply, lReset, lBad, lDone, lResetDone string
	pUsage                                                                                   string

	// saves
	sIntro, sIn, sOut, sH1, sHint1, sH2, sHint2In, sHint2Out, sH3, sHint3In, sHint3Out               string
	sClock, sStates, sGo                                                                             string
	pickGame, pickSatoruSave, pickPlainIn, pickPlainOut                                              string
	sNotReady, sReadyIn, sReadyOut, sNew, sHolds, sHoldsYes, sHoldsNot, sGame, sGameNoRAM, sHasClock string
	sExported, sClockSet, sClockLocal, sImported, sFromSatoru, sClockTaken                           string
	sClockDropped, sPadded, sCut, sBigRAM, sStatesLeft, sStatesGone, sCreated, sBackup               string
	sSize, sDamaged, sFull, sNoRAM, sNotIn, sPlainSize, sNoROM, sSame                                string
	sList, sListLine, sLive, sKinds, sUsage                                                          string
}

var enTools = toolTexts{
	tabBuild: "Create ROM",
	tabPatch: "Patch ROM",
	tabSave:  "Saves",

	pIntro:       "Applies patches (ROM hacks, translations) to a ROM: IPS, BPS, UPS, xdelta and other formats. A second patch goes on the result of the first, e.g. a translation of a ROM hack.",
	pH1:          "Step 1:  the ROM and its patch",
	pHintROM:     "The ROM the patch was made for (.gb, .gbc, .gba and more):",
	pHintPatch:   "The patch (.ips, .bps, .ups, .xdelta, .bdf, .aps, .rup, .ppf, .mod):",
	pH2:          "Step 2 (optional):  a second patch",
	pHint2:       "Applied to the result of step 1, e.g. a translation of the hack. Leave empty if there is none.",
	pH3:          "The patched ROM",
	pHint3:       "Where the patched ROM is saved. The original file is not changed.",
	clear:        "Clear",
	pFix:         "Correct the Game Boy header checksums (recommended)",
	pUse:         "Then add the patched ROM as a game under \"Create ROM\"",
	pGo:          "Patch ROM",
	pickROM:      "Choose the ROM to patch",
	pickPatch:    "Choose the patch",
	pickPatched:  "Save the patched ROM as",
	pNotReady:    "Choose the ROM and a patch.",
	pReady:       "Ready: %s.",
	pDone:        "Created:\n\n%s\n\n(%s, %s applied).",
	pCopier:      " A copier header was removed first.",
	pFixed:       " The header checksums were corrected.",
	pTwo:         "%s, then %s",
	pNoPatch:     "%s\n\nis not a patch in a format this program knows (IPS, EBP, BPS, UPS, xdelta/VCDIFF, BDF, APS, RUP, PPF, Star Rod).",
	pUnsupported: "%s\n\nis an xdelta patch packed in a way this program does not read (xdelta's option -S fgk, or a code table of its own). Patches made with xdelta's usual settings work.",
	pDamaged:     "%s\n\nis damaged or incomplete, or its result does not match its checksum.",
	pWrongROM:    "%s\n\nwas made for another ROM (the checksum or the size differs). Use the exact ROM version the patch names.",
	pApplied:     "%s\n\nis already applied to this ROM.",
	pTooBig:      "%s\n\nwould make a file bigger than %s, the most this program allows for %s patches.",
	pIsPatch:     "%s\n\nis a patch, not a ROM.",
	advanced:     "Advanced mode (change the size limits)",
	advWarn:      "Advanced mode adds the tab \"Limits\", where you can change the largest file a patch of each format may create.\n\nThe standard limits protect you: a damaged patch, or one for another ROM, can ask for a file of several GB. With a higher limit the program then takes that much memory, the computer can become very slow, and Windows may close the program.\n\nRaise a limit only for a patch you trust and that needs it. Turning advanced mode off brings the standard limits back.\n\nTurn advanced mode on?",
	tabLimits:    "Limits",
	lIntro:       "The largest file a patch of each format may create, in MB (1 to %d). A patch that would make more is refused. The changes hold until advanced mode is turned off or the program is closed.",
	lStandard:    "MB    (standard: %d MB)",
	lApply:       "Apply",
	lReset:       "Standard limits",
	lBad:         "%s: \"%s\" is not a limit. Enter a whole number of MB from 1 to %d.",
	lDone:        "The limits are in use. Changed: %s.",
	lResetDone:   "The standard limits are in use.",
	pUsage:       "usage: satoru-multi-patcher patch rom.gbc patch.ips [second.ips] [-o out.gbc] [--keep-header] [--max-size MB]\n",

	sIntro:         "Moves a Game Boy save between Satoru and everything else: emulators (.sav, .srm, with or without clock data), the EverDrive GB, cartridge readers, and GBA saves of Goomba.",
	sIn:            "Into Satoru",
	sOut:           "Out of Satoru",
	sH1:            "1.  The game",
	sHint1:         "The Game Boy ROM the save belongs to (Satoru finds a game's save by its ROM).",
	sH2:            "2.  Satoru's save",
	sHint2In:       "The .sav next to your Satoru .gba on the flash cart. A name that does not exist yet makes a new save.",
	sHint2Out:      "The .sav next to your Satoru .gba on the flash cart.",
	sH3:            "3.  The other save",
	sHint3In:       "The save to bring in: from an emulator, a flash cart or a cartridge reader.",
	sHint3Out:      "Where the plain save is written, for an emulator, a flash cart or a cartridge.",
	sClock:         "Take the clock along (games with a clock, like Pokémon Gold, Silver, Crystal)",
	sStates:        "Delete this game's saved states in Satoru (they hold the old save)",
	sGo:            "Convert",
	pickGame:       "Choose the Game Boy ROM the save belongs to",
	pickSatoruSave: "Choose Satoru's save (the .sav of the GBA ROM)",
	pickPlainIn:    "Choose the save to bring in",
	pickPlainOut:   "Save the plain save as",
	sNotReady:      "Choose the game, Satoru's save and the other save.",
	sReadyIn:       "Ready: the save goes into Satoru's save. The old file is kept as .bak.",
	sReadyOut:      "Ready: the game's save is written as a plain save.",
	sNew:           "A new save will be created.",
	sHolds:         "%d KB save, %d%% full.",
	sHoldsYes:      " It holds a save of this game.",
	sHoldsNot:      " No save of this game in it yet.",
	sHasClock:      ", with a clock",
	sGame:          "%s, %s of save memory%s.",
	sGameNoRAM:     "%s: this game has no save memory.",
	sExported:      "Created:\n\n%s\n\n(%d bytes of save memory of %s%s).",
	sClockSet:      ", with the clock as the game set it",
	sClockLocal:    ", with the clock taken from this computer's time",
	sImported:      "The save of %s (%d bytes) is now in\n\n%s",
	sFromSatoru:    "It was taken out of another GBA save.",
	sClockTaken:    "Clock: day %s.",
	sClockDropped:  "The clock data was left out.",
	sPadded:        "The save was shorter than the game's save memory and was filled up.",
	sCut:           "The save was longer than the game's save memory and was cut.",
	sBigRAM:        "This cart has more save memory than Satoru keeps (32 KB).",
	sStatesLeft:    "%d saved state(s) of this game hold the older save: loading one brings it back.",
	sStatesGone:    "%d saved state(s) of this game were deleted.",
	sCreated:       "A new GBA save was created.",
	sBackup:        "The previous file is kept as %s.",
	sSize:          "%s\n\nis not a GBA save of Satoru: those are 32 KB or 64 KB, this file is %d bytes.",
	sDamaged:       "%s\n\nis damaged (an entry in it does not fit).",
	sFull:          "The save does not fit: Satoru's save is full. Delete some saved states in Satoru's menu, or tick the box that deletes this game's states.",
	sNoRAM:         "%s\n\nhas no battery-backed save memory, so there is nothing to convert.",
	sNotIn:         "%s\n\nholds no save of %s. Satoru writes it when the game has saved once.",
	sPlainSize:     "%s\n\nis %d bytes, but this game's save memory is %d bytes. Is it the save of another game?",
	sNoROM:         "%s\n\nis not a Game Boy ROM (no header logo).",
	sSame:          "Satoru's save and the other save are the same file.",
	sList:          "%s: %d KB GBA save, %d of %d bytes used",
	sListLine:      "\n  %-10s %-16s %5d bytes  %08x%s",
	sLive:          "  (live copy is newer)",
	sKinds:         "state,save,config",
	sUsage: "usage: satoru-multi-patcher save list satoru.sav\n" +
		"       satoru-multi-patcher save export satoru.sav game.gbc out.sav [--no-clock]\n" +
		"       satoru-multi-patcher save import satoru.sav game.gbc in.sav [-o new.sav] [--no-clock] [--delete-states] [--new-size 32]\n",
}

var deTools = toolTexts{
	tabBuild: "ROM erstellen",
	tabPatch: "ROM patchen",
	tabSave:  "Spielstände",

	pIntro:       "Wendet Patches (Romhacks, Übersetzungen) auf eine ROM an: IPS, BPS, UPS, xdelta und weitere Formate. Ein zweiter Patch kommt auf das Ergebnis des ersten, z.B. die Übersetzung eines Romhacks.",
	pH1:          "Schritt 1:  die ROM und ihr Patch",
	pHintROM:     "Die ROM, für die der Patch gemacht ist (.gb, .gbc, .gba und weitere):",
	pHintPatch:   "Der Patch (.ips, .bps, .ups, .xdelta, .bdf, .aps, .rup, .ppf, .mod):",
	pH2:          "Schritt 2 (optional):  ein zweiter Patch",
	pHint2:       "Kommt auf das Ergebnis von Schritt 1, z.B. die Übersetzung des Hacks. Leer lassen, wenn es keinen gibt.",
	pH3:          "Die gepatchte ROM",
	pHint3:       "Wo die gepatchte ROM gespeichert wird. Die Originaldatei bleibt unverändert.",
	clear:        "Leeren",
	pFix:         "Prüfsummen im Game-Boy-Header korrigieren (empfohlen)",
	pUse:         "Die gepatchte ROM danach unter \"ROM erstellen\" als Spiel eintragen",
	pGo:          "ROM patchen",
	pickROM:      "ROM zum Patchen auswählen",
	pickPatch:    "Patch auswählen",
	pickPatched:  "Gepatchte ROM speichern unter",
	pNotReady:    "Wähle die ROM und einen Patch.",
	pReady:       "Bereit: %s.",
	pDone:        "Erstellt:\n\n%s\n\n(%s, %s angewendet).",
	pCopier:      " Vorher wurde ein Kopierer-Header entfernt.",
	pFixed:       " Die Header-Prüfsummen wurden korrigiert.",
	pTwo:         "%s, dann %s",
	pNoPatch:     "%s\n\nist kein Patch in einem Format, das dieses Programm kennt (IPS, EBP, BPS, UPS, xdelta/VCDIFF, BDF, APS, RUP, PPF, Star Rod).",
	pUnsupported: "%s\n\nist ein xdelta-Patch, der auf eine Art gepackt ist, die dieses Programm nicht liest (xdeltas Option -S fgk oder eine eigene Codetabelle). Patches mit xdeltas üblichen Einstellungen funktionieren.",
	pDamaged:     "%s\n\nist beschädigt oder unvollständig, oder das Ergebnis passt nicht zu seiner Prüfsumme.",
	pWrongROM:    "%s\n\nist für eine andere ROM gemacht (Prüfsumme oder Größe weichen ab). Nimm genau die ROM-Version, die der Patch nennt.",
	pApplied:     "%s\n\nist auf diese ROM schon angewendet.",
	pTooBig:      "%s\n\nergäbe eine Datei über %s, das Maximum, das dieses Programm für %s-Patches zulässt.",
	pIsPatch:     "%s\n\nist ein Patch, keine ROM.",
	advanced:     "Fortgeschrittenenmodus (Größenlimits ändern)",
	advWarn:      "Der Fortgeschrittenenmodus ergänzt die Seite \"Limits\". Dort lässt sich ändern, wie groß die Datei höchstens werden darf, die ein Patch eines Formats erzeugt.\n\nDie Standardlimits schützen dich: Ein beschädigter Patch oder einer für eine andere ROM kann eine Datei von mehreren GB verlangen. Mit einem höheren Limit belegt das Programm dann so viel Arbeitsspeicher, der Computer kann sehr langsam werden, und Windows beendet das Programm unter Umständen.\n\nErhöhe ein Limit nur für einen Patch, dem du vertraust und der es braucht. Beim Ausschalten des Fortgeschrittenenmodus gelten wieder die Standardlimits.\n\nFortgeschrittenenmodus einschalten?",
	tabLimits:    "Limits",
	lIntro:       "Wie groß die Datei höchstens werden darf, die ein Patch des Formats erzeugt, in MB (1 bis %d). Ein Patch, der mehr ergäbe, wird abgelehnt. Die Änderungen gelten, bis der Fortgeschrittenenmodus ausgeschaltet oder das Programm beendet wird.",
	lStandard:    "MB    (Standard: %d MB)",
	lApply:       "Übernehmen",
	lReset:       "Standardlimits",
	lBad:         "%s: \"%s\" ist kein Limit. Gib eine ganze Zahl von 1 bis %d MB ein.",
	lDone:        "Die Limits gelten jetzt. Geändert: %s.",
	lResetDone:   "Es gelten die Standardlimits.",
	pUsage:       "Aufruf: satoru-multi-patcher patch rom.gbc patch.ips [zweiter.ips] [-o aus.gbc] [--keep-header] [--max-size MB]\n",

	sIntro:         "Bringt einen Game-Boy-Spielstand von und zu Satoru: Emulatoren (.sav, .srm, mit oder ohne Uhrdaten), EverDrive GB, Modul-Auslesegeräte und GBA-Spielstände von Goomba.",
	sIn:            "Nach Satoru",
	sOut:           "Aus Satoru heraus",
	sH1:            "1.  Das Spiel",
	sHint1:         "Die Game-Boy-ROM, zu der der Spielstand gehört (Satoru findet den Spielstand über die ROM).",
	sH2:            "2.  Satorus Spielstand",
	sHint2In:       "Die .sav neben deiner Satoru-.gba auf dem Flashmodul. Ein Name, den es noch nicht gibt, legt einen neuen Spielstand an.",
	sHint2Out:      "Die .sav neben deiner Satoru-.gba auf dem Flashmodul.",
	sH3:            "3.  Der andere Spielstand",
	sHint3In:       "Der Spielstand, der hinein soll: von einem Emulator, einem Flashmodul oder einem Auslesegerät.",
	sHint3Out:      "Wohin der einfache Spielstand geschrieben wird, für Emulator, Flashmodul oder Modul.",
	sClock:         "Uhr mitnehmen (Spiele mit Uhr, wie Pokémon Gold, Silber, Kristall)",
	sStates:        "Savestates dieses Spiels in Satoru löschen (sie enthalten den alten Spielstand)",
	sGo:            "Umwandeln",
	pickGame:       "Game-Boy-ROM auswählen, zu der der Spielstand gehört",
	pickSatoruSave: "Satorus Spielstand auswählen (die .sav der GBA-ROM)",
	pickPlainIn:    "Spielstand auswählen, der hinein soll",
	pickPlainOut:   "Einfachen Spielstand speichern unter",
	sNotReady:      "Wähle das Spiel, Satorus Spielstand und den anderen Spielstand.",
	sReadyIn:       "Bereit: Der Spielstand kommt in Satorus Spielstand. Die alte Datei bleibt als .bak erhalten.",
	sReadyOut:      "Bereit: Der Spielstand des Spiels wird als einfacher Spielstand geschrieben.",
	sNew:           "Ein neuer Spielstand wird angelegt.",
	sHolds:         "%d-KB-Spielstand, zu %d%% voll.",
	sHoldsYes:      " Er enthält einen Spielstand dieses Spiels.",
	sHoldsNot:      " Noch kein Spielstand dieses Spiels darin.",
	sHasClock:      ", mit Uhr",
	sGame:          "%s, %s Speicher für den Spielstand%s.",
	sGameNoRAM:     "%s: Dieses Spiel hat keinen Speicher für Spielstände.",
	sExported:      "Erstellt:\n\n%s\n\n(%d Bytes Spielstand von %s%s).",
	sClockSet:      ", mit der Uhr, wie das Spiel sie gestellt hat",
	sClockLocal:    ", mit der Uhr nach der Zeit dieses Computers",
	sImported:      "Der Spielstand von %s (%d Bytes) steht jetzt in\n\n%s",
	sFromSatoru:    "Er wurde aus einem anderen GBA-Spielstand geholt.",
	sClockTaken:    "Uhr: Tag %s.",
	sClockDropped:  "Die Uhrdaten wurden weggelassen.",
	sPadded:        "Der Spielstand war kürzer als der Speicher des Spiels und wurde aufgefüllt.",
	sCut:           "Der Spielstand war länger als der Speicher des Spiels und wurde gekürzt.",
	sBigRAM:        "Dieses Modul hat mehr Speicher, als Satoru sichert (32 KB).",
	sStatesLeft:    "%d Savestate(s) dieses Spiels enthalten den älteren Spielstand: Lädt man einen, kommt er zurück.",
	sStatesGone:    "%d Savestate(s) dieses Spiels wurden gelöscht.",
	sCreated:       "Ein neuer GBA-Spielstand wurde angelegt.",
	sBackup:        "Die vorherige Datei bleibt als %s erhalten.",
	sSize:          "%s\n\nist kein GBA-Spielstand von Satoru: Die sind 32 KB oder 64 KB groß, diese Datei hat %d Bytes.",
	sDamaged:       "%s\n\nist beschädigt (ein Eintrag darin passt nicht).",
	sFull:          "Der Spielstand passt nicht hinein: Satorus Spielstand ist voll. Lösche Savestates in Satorus Menü oder setze den Haken, der die Savestates dieses Spiels löscht.",
	sNoRAM:         "%s\n\nhat keinen batteriegestützten Speicher, es gibt also nichts umzuwandeln.",
	sNotIn:         "%s\n\nenthält keinen Spielstand von %s. Satoru schreibt ihn, sobald das Spiel einmal gespeichert hat.",
	sPlainSize:     "%s\n\nhat %d Bytes, der Speicher dieses Spiels aber %d Bytes. Ist es der Spielstand eines anderen Spiels?",
	sNoROM:         "%s\n\nist keine Game-Boy-ROM (kein Header-Logo).",
	sSame:          "Satorus Spielstand und der andere Spielstand sind dieselbe Datei.",
	sList:          "%s: %d-KB-GBA-Spielstand, %d von %d Bytes belegt",
	sListLine:      "\n  %-10s %-16s %5d Bytes  %08x%s",
	sLive:          "  (aktive Kopie ist neuer)",
	sKinds:         "Savestate,Spielstand,Einstellungen",
	sUsage: "Aufruf: satoru-multi-patcher save list satoru.sav\n" +
		"        satoru-multi-patcher save export satoru.sav spiel.gbc aus.sav [--no-clock]\n" +
		"        satoru-multi-patcher save import satoru.sav spiel.gbc ein.sav [-o neu.sav] [--no-clock] [--delete-states] [--new-size 32]\n",
}

var tt = &enTools

// said: an error whose text is already the sentence for the user.
func said(format string, a ...any) error { return errors.New(fmt.Sprintf(format, a...)) }

func readFile(path string) ([]byte, error) {
	d, err := os.ReadFile(path)
	if err != nil {
		return nil, said(t.readErr, path, err)
	}
	return d, nil
}

func writeFile(path string, d []byte) error {
	if err := os.WriteFile(path, d, 0o644); err != nil {
		return said(t.writeErr, path, err)
	}
	return nil
}

// --- patching

// patchFiles applies one or two patches to the ROM at romPath and writes the result to out. It
// returns the result and what to tell the user.
func patchFiles(romPath string, patchPaths []string, out string, fix bool) ([]byte, string, error) {
	rom, err := readFile(romPath)
	if err != nil {
		return nil, "", err
	}
	if patchKind(rom) != "" {
		return nil, "", said(tt.pIsPatch, romPath)
	}
	if in := overwrites(out, append([]string{romPath}, patchPaths...)); in != "" {
		return nil, "", said(t.outIsIn, in)
	}
	var patches [][]byte
	var kinds []string
	for _, p := range patchPaths {
		d, err := readFile(p)
		if err != nil {
			return nil, "", err
		}
		if patchKind(d) == "" {
			return nil, "", said(tt.pNoPatch, p)
		}
		patches, kinds = append(patches, d), append(kinds, patchKind(d))
	}
	res, err := patchROM(rom, patches, fix)
	if err != nil {
		p := patchPaths[res.failedAt]
		switch err {
		case errWrongROM:
			return nil, "", said(tt.pWrongROM, p)
		case errApplied:
			return nil, "", said(tt.pApplied, p)
		case errPatchTooBig:
			f := patchFormat(patches[res.failedAt])
			return nil, "", said(tt.pTooBig, p, sizeText(f.limit), f.name)
		case errNoPatch:
			return nil, "", said(tt.pNoPatch, p)
		case errUnsupported:
			return nil, "", said(tt.pUnsupported, p)
		}
		return nil, "", said(tt.pDamaged, p)
	}
	if err := writeFile(out, res.rom); err != nil {
		return nil, "", err
	}
	kind := kinds[0]
	if len(kinds) > 1 {
		kind = fmt.Sprintf(tt.pTwo, kinds[0], kinds[1])
	}
	msg := fmt.Sprintf(tt.pDone, out, sizeText(len(res.rom)), kind)
	if res.copier {
		msg += tt.pCopier
	}
	if res.headerFixed {
		msg += tt.pFixed
	}
	return res.rom, msg, nil
}

// --- saves

// saveError words an error of the save functions. sav, rom, other: the files involved.
func saveError(err error, sav, rom, other string, savLen, otherLen, want int, title string) error {
	switch err {
	case errSaveSize:
		return said(tt.sSize, sav, savLen)
	case errSaveDamaged:
		return said(tt.sDamaged, sav)
	case errSaveFull:
		return said(tt.sFull)
	case errNoCartRAM:
		return said(tt.sNoRAM, rom)
	case errNotInSave:
		return said(tt.sNotIn, sav, title)
	case errPlainSize:
		return said(tt.sPlainSize, other, otherLen, want)
	case errNoROM:
		return said(tt.sNoROM, rom)
	}
	return err
}

func sameFile(a, b string) bool {
	x, err1 := os.Stat(a)
	y, err2 := os.Stat(b)
	return err1 == nil && err2 == nil && os.SameFile(x, y)
}

// overwrites: which of the inputs would be lost if out were written ("" for none), whatever way the paths are spelled.
func overwrites(out string, inputs []string) string {
	for _, in := range inputs {
		if sameFile(out, in) {
			return in
		}
	}
	return ""
}

// exportFile: the game's save out of Satoru's GBA save at sav, written to out as a plain save.
func exportFile(sav, romPath, out string, clock bool, now time.Time) (string, error) {
	file, err := readFile(sav)
	if err != nil {
		return "", err
	}
	rom, err := readFile(romPath)
	if err != nil {
		return "", err
	}
	if sameFile(sav, out) {
		return "", said(tt.sSame)
	}
	x, err := exportSave(file, rom, clock, now)
	if err != nil {
		title := ""
		if g, e := gameROM(rom); e == nil {
			title = romTitle(g)
		}
		return "", saveError(err, sav, romPath, "", len(file), 0, 0, title)
	}
	if err := writeFile(out, x.plain); err != nil {
		return "", err
	}
	g, _ := gameROM(rom)
	return fmt.Sprintf(tt.sExported, out, x.ramSize, romTitle(g), []string{"", tt.sClockSet, tt.sClockLocal}[x.clock]), nil
}

// importFile: the save at source into Satoru's GBA save at sav, written to out (empty: sav itself,
// the previous file kept as sav + ".bak"). A sav that does not exist yet is made.
func importFile(sav, romPath, source, out string, opt importOptions, now time.Time) (string, error) {
	file, err := os.ReadFile(sav)
	if err != nil && !os.IsNotExist(err) {
		return "", said(t.readErr, sav, err)
	}
	existed := err == nil
	rom, err := readFile(romPath)
	if err != nil {
		return "", err
	}
	src, err := readFile(source)
	if err != nil {
		return "", err
	}
	if sameFile(sav, source) {
		return "", said(tt.sSame)
	}
	m, err := importSave(file, rom, src, opt, now)
	if err != nil {
		title, want := "", 0
		if g, e := gameROM(rom); e == nil {
			title, want = romTitle(g), plainSize(g)
		}
		if err == errNotInSave || (isSatoruSave(src) && (err == errSaveDamaged || err == errSaveSize)) {
			return "", saveError(err, source, romPath, source, len(src), len(src), want, title) // the source GBA save
		}
		return "", saveError(err, sav, romPath, source, len(file), len(src), want, title)
	}
	backup := ""
	if out == "" {
		out = sav
		if existed {
			backup = sav + ".bak"
			if err := writeFile(backup, file); err != nil {
				return "", err
			}
		}
	}
	if err := writeFile(out, m.file); err != nil {
		return "", err
	}
	g, _ := gameROM(rom)
	lines := []string{fmt.Sprintf(tt.sImported, romTitle(g), m.ramSize, out), ""}
	add := func(on bool, s string) {
		if on {
			lines = append(lines, s)
		}
	}
	add(m.created, tt.sCreated)
	add(m.fromSatoru, tt.sFromSatoru)
	add(m.padded, tt.sPadded)
	add(m.cut, tt.sCut)
	add(m.bigRAM, tt.sBigRAM)
	add(m.clock, fmt.Sprintf(tt.sClockTaken, clockText(m.regs)))
	add(m.clockDropped, tt.sClockDropped)
	add(m.states > 0 && opt.deleteStates, fmt.Sprintf(tt.sStatesGone, m.states))
	add(m.states > 0 && !opt.deleteStates, fmt.Sprintf(tt.sStatesLeft, m.states))
	add(backup != "", fmt.Sprintf(tt.sBackup, filepath.Base(backup)))
	return strings.TrimSpace(strings.Join(lines, "\n")), nil
}

// listFile: what Satoru's GBA save at sav holds, as lines.
func listFile(sav string) (string, error) {
	file, err := readFile(sav)
	if err != nil {
		return "", err
	}
	lines, used, room, err := listSave(file)
	if err != nil {
		return "", saveError(err, sav, "", "", len(file), 0, 0, "")
	}
	kb := 32
	if len(file) >= 0x10000 {
		kb = 64
	}
	kinds := strings.Split(tt.sKinds, ",")
	s := fmt.Sprintf(tt.sList, sav, kb, used, room)
	for _, l := range lines {
		kind, live := "?", ""
		if l.kind < len(kinds) {
			kind = kinds[l.kind]
		}
		if l.live {
			live = tt.sLive
		}
		s += fmt.Sprintf(tt.sListLine, kind, l.title, l.size, l.checksum, live)
	}
	return s, nil
}

// --- the arguments "patch" and "save"

// flags takes the options out of args: the ones in bools are set when present, the ones in values
// take the argument after them. ok false: an option it does not know, or a value missing.
func flags(args []string, bools map[string]*bool, values map[string]*string) (rest []string, ok bool) {
	for i := 0; i < len(args); i++ {
		a := args[i]
		if b := bools[a]; b != nil {
			*b = true
		} else if v := values[a]; v != nil {
			if i++; i == len(args) {
				return nil, false
			}
			*v = args[i]
		} else if strings.HasPrefix(a, "--") {
			return nil, false
		} else {
			rest = append(rest, a)
		}
	}
	return rest, true
}

func finish(msg string, err error, plain bool) int {
	if err != nil {
		fail(err.Error())
		return 1
	}
	if plain {
		fmt.Println(msg)
	} else {
		info(msg)
	}
	return 0
}

func runPatch(args []string) int {
	var keep bool
	var out, size string
	maxPatchSize = 0
	rest, ok := flags(args, map[string]*bool{"--keep-header": &keep}, map[string]*string{"-o": &out, "--max-size": &size})
	if size != "" { // megabytes, in place of each format's own limit
		n, err := strconv.Atoi(size)
		ok = ok && err == nil && n > 0 && n <= maxPatched/mb
		maxPatchSize = n * mb
	}
	if !ok || len(rest) < 2 || len(rest) > 3 {
		fmt.Fprint(os.Stderr, tt.pUsage)
		return 2
	}
	if out == "" {
		out = patchedName(rest[0])
	}
	_, msg, err := patchFiles(rest[0], rest[1:], out, !keep)
	return finish(msg, err, false)
}

func runSave(args []string) int {
	var noClock, del bool
	var out, newSize string
	rest, ok := flags(args, map[string]*bool{"--no-clock": &noClock, "--delete-states": &del},
		map[string]*string{"-o": &out, "--out": &out, "--new-size": &newSize})
	now := time.Now()
	switch {
	case ok && len(rest) == 2 && rest[0] == "list":
		msg, err := listFile(rest[1])
		return finish(msg, err, true)
	case ok && len(rest) == 4 && rest[0] == "export":
		msg, err := exportFile(rest[1], rest[2], rest[3], !noClock, now)
		return finish(msg, err, false)
	case ok && len(rest) == 4 && rest[0] == "import" && (newSize == "" || newSize == "32" || newSize == "64"):
		opt := importOptions{clock: !noClock, deleteStates: del}
		if newSize == "32" {
			opt.newSize = 0x8000
		}
		msg, err := importFile(rest[1], rest[2], rest[3], out, opt, now)
		return finish(msg, err, false)
	}
	fmt.Fprint(os.Stderr, tt.sUsage)
	return 2
}

// --- what the window says about a chosen file

func oneLine(s string) string { return strings.Join(strings.Fields(s), " ") }

// gameNote: the game a ROM is, and what it keeps a save in.
func gameNote(rom []byte) string {
	g, err := gameROM(rom)
	if err != nil {
		return ""
	}
	n := plainSize(g)
	if n == 0 {
		return fmt.Sprintf(tt.sGameNoRAM, romTitle(g))
	}
	size, clock := fmt.Sprintf("%d Bytes", n), ""
	if n >= 1024 {
		size = sizeText(n)
	}
	if cartHasClock(g) {
		clock = tt.sHasClock
	}
	return fmt.Sprintf(tt.sGame, romTitle(g), size, clock)
}

// savNote: what Satoru's save at path is, and whether it holds the game's save (rom may be nil).
// A file that is not there yet is a new save.
func savNote(path string, rom []byte) string {
	file, err := os.ReadFile(path)
	if os.IsNotExist(err) {
		return tt.sNew
	}
	if err != nil {
		return oneLine(fmt.Sprintf(t.readErr, path, err))
	}
	s, err := parseSave(file)
	if err != nil {
		return oneLine(saveError(err, filepath.Base(path), "", "", len(file), 0, 0, "").Error())
	}
	note := fmt.Sprintf(tt.sHolds, len(s.data)>>10, s.used()*100/s.saveStart)
	if g, err := gameROM(rom); err == nil {
		if s.lastGame(sramSave, g) != nil {
			note += tt.sHoldsYes
		} else {
			note += tt.sHoldsNot
		}
	}
	return note
}

// changedLimits: the limits that are not the standard ones, as a text ("" none).
func changedLimits() string {
	var parts []string
	for i, f := range formats {
		if _, ok := customLimits[i]; ok {
			parts = append(parts, fmt.Sprintf("%s %d MB", f.label, limitMB(limitOf(i))))
		}
	}
	return strings.Join(parts, ", ")
}
