package main

import (
	"errors"
	"fmt"
	"io/fs"
	"os"
	"path/filepath"
	"strings"
)

// The texts of bulk.go, in the languages of langs (lang.go) and in their order, and what the report says with them.
type bulkTexts struct {
	usage string

	// the window
	button, hint    string
	pickIn, pickOut string
	found           string // games, folders
	only, overwrite string
	create          string // games
	progress        string // done, all, the game
	stop            string

	// what became of it
	noFolder, none, emu                               string
	done, stopped                                     string
	translated, plain, leftOut, there, failed, not    string // with a number behind them: "Translated: 440, ..."
	hBefore                                           string // over the ROMs of bulkLeft
	hBeforeTr, saveToo                                string // and over bulkReport.LeftTr, and below it
	old, hOld, renew                                  string // as there and hThere; how to get them made anew (overwrite)
	hTranslated, hPlain, hLeft, hThere, hFailed, hNot string // over the lists
	check, other, disk, noBuild, list                 string
}

var bulkLangs = []bulkTexts{{ // English
	usage: "Usage: satoru-multi-patcher bulk satoru.gba FOLDER [-o FOLDER2] [--no-translator | --only-translated] [--overwrite]\n",

	button:    "Whole folder...",
	hint:      "Every game in a folder and in all folders below it becomes a ROM of its own, translated if there is a translation for it.",
	pickIn:    "Choose the folder with your games",
	pickOut:   "Choose the folder for the finished ROMs",
	found:     "Games: %d, folders: %d. Each game becomes a ROM of its own, in folders of the same names.",
	only:      "Only games with a translation",
	overwrite: "Replace finished ROMs that are there already",
	create:    "Create ROMs (%d)",
	progress:  "%d of %d: %s",
	stop:      "Stop",

	noFolder:    "%s\n\nis not a folder, or cannot be opened.",
	none:        "%s\n\nThere is no Game Boy ROM in this folder or below it (.gb, .gbc, .sgb, .cgb, .gbx). ZIP files have to be unpacked first.",
	emu:         "Choose the original Satoru file, without a game in it.",
	done:        "Done.",
	stopped:     "Stopped.",
	translated:  "translated",
	plain:       "without a translation",
	leftOut:     "left out",
	there:       "there already",
	failed:      "not made",
	not:         "not begun",
	hTranslated: "Translated (share of full speed)",
	hPlain:      "Made as always, without a translation",
	hLeft:       "Left out, as there is no translation",
	hThere:      "There already, left as it was",
	hFailed:     "Not made",
	hNot:        "Not begun",
	old:         "out of date",
	hOld:        "There already, but out of date: made with another Satoru file, from another game, or before there was a translation",
	renew:       "To renew what is out of date: \"%s\" (--overwrite).",
	hBefore:     "Left from before: the games of this name have their file types in the names of their ROMs now",
	hBeforeTr:   "Left from before: translated, but without -tl in the name",
	saveToo:     "(A save, .sav, goes by the name of its ROM: give it the new name, too.)",
	check:       "the translation did not pass its own check",
	other:       "this is another file, it is not replaced",
	disk:        "Three ROMs in a row could not be written. Is the disk full?",
	noBuild:     "There are no translations for this Satoru file. All games are made as always.",
	list:        "List: %s",
}, { // Deutsch
	usage: "Aufruf: satoru-multi-patcher bulk satoru.gba ORDNER [-o ORDNER2] [--no-translator | --only-translated] [--overwrite]\n",

	button:    "Ganzer Ordner...",
	hint:      "Jedes Spiel in einem Ordner und allen Unterordnern wird eine eigene ROM, übersetzt, wenn es dafür eine Übersetzung gibt.",
	pickIn:    "Ordner mit deinen Spielen auswählen",
	pickOut:   "Ordner für die fertigen ROMs auswählen",
	found:     "Spiele: %d, Ordner: %d. Jedes Spiel wird eine eigene ROM, in gleich benannten Ordnern.",
	only:      "Nur Spiele mit Übersetzung",
	overwrite: "Vorhandene fertige ROMs ersetzen",
	create:    "ROMs erstellen (%d)",
	progress:  "%d von %d: %s",
	stop:      "Abbrechen",

	noFolder:    "%s\n\nist kein Ordner oder lässt sich nicht öffnen.",
	none:        "%s\n\nIn diesem Ordner und seinen Unterordnern ist keine Game-Boy-ROM (.gb, .gbc, .sgb, .cgb, .gbx). ZIP-Dateien bitte vorher entpacken.",
	emu:         "Wähle die ursprüngliche Satoru-Datei, ohne ein Spiel darin.",
	done:        "Fertig.",
	stopped:     "Abgebrochen.",
	translated:  "übersetzt",
	plain:       "ohne Übersetzung",
	leftOut:     "ausgelassen",
	there:       "schon da",
	failed:      "nicht erstellt",
	not:         "nicht begonnen",
	hTranslated: "Übersetzt (Anteil am vollen Tempo)",
	hPlain:      "Wie immer erstellt, ohne Übersetzung",
	hLeft:       "Ausgelassen, weil es keine Übersetzung gibt",
	hThere:      "Schon da, nicht verändert",
	hFailed:     "Nicht erstellt",
	hNot:        "Nicht begonnen",
	old:         "veraltet",
	hOld:        "Schon da, aber veraltet: mit einer anderen Satoru-Datei gebaut, aus einem anderen Spiel oder noch ohne Übersetzung",
	renew:       "Veraltete erneuern: \"%s\" (--overwrite).",
	hBefore:     "Von früher übrig: Spiele dieses Namens haben jetzt ihre Endung im Namen der ROM",
	hBeforeTr:   "Von früher übrig: übersetzt, aber ohne -tl im Namen",
	saveToo:     "(Ein Spielstand, .sav, gehört zur ROM mit seinem Namen: Gib ihm auch den neuen Namen.)",
	check:       "die Übersetzung hat ihre eigene Prüfung nicht bestanden",
	other:       "das ist eine andere Datei, sie wird nicht ersetzt",
	disk:        "Drei ROMs hintereinander ließen sich nicht schreiben. Ist der Datenträger voll?",
	noBuild:     "Für diese Satoru-Datei gibt es keine Übersetzungen. Alle Spiele werden wie immer erstellt.",
	list:        "Liste: %s",
}, { // Español
	usage: "Uso: satoru-multi-patcher bulk satoru.gba CARPETA [-o CARPETA2] [--no-translator | --only-translated] [--overwrite]\n",

	button:    "Carpeta entera...",
	hint:      "Cada juego de una carpeta y de todas sus subcarpetas se convierte en una ROM propia, traducida si hay una traducción para él.",
	pickIn:    "Elige la carpeta con tus juegos",
	pickOut:   "Elige la carpeta para las ROM terminadas",
	found:     "Juegos: %d, carpetas: %d. Cada juego será una ROM propia, en carpetas con los mismos nombres.",
	only:      "Solo juegos con traducción",
	overwrite: "Sustituir las ROM terminadas que ya existan",
	create:    "Crear ROM (%d)",
	progress:  "%d de %d: %s",
	stop:      "Cancelar",

	noFolder:    "%s\n\nno es una carpeta o no se puede abrir.",
	none:        "%s\n\nEn esta carpeta y sus subcarpetas no hay ninguna ROM de Game Boy (.gb, .gbc, .sgb, .cgb, .gbx). Los archivos ZIP hay que descomprimirlos antes.",
	emu:         "Elige el archivo original de Satoru, sin ningún juego dentro.",
	done:        "Listo.",
	stopped:     "Cancelado.",
	translated:  "traducidos",
	plain:       "sin traducción",
	leftOut:     "omitidos",
	there:       "ya existían",
	failed:      "no creados",
	not:         "no empezados",
	hTranslated: "Traducidos (parte de la velocidad completa)",
	hPlain:      "Creados como siempre, sin traducción",
	hLeft:       "Omitidos, porque no hay traducción",
	hThere:      "Ya existían, no se han cambiado",
	hFailed:     "No creados",
	hNot:        "No empezados",
	old:         "anticuados",
	hOld:        "Ya existían, pero están anticuados: creados con otro archivo de Satoru, de otro juego o cuando aún no había traducción",
	renew:       "Para renovar los anticuados: \"%s\" (--overwrite).",
	hBefore:     "Restos de antes: los juegos con este nombre llevan ahora su extensión en el nombre de la ROM",
	hBeforeTr:   "Restos de antes: con traducción, pero sin -tl en el nombre",
	saveToo:     "(Una partida, .sav, va con la ROM de su nombre: ponle también el nombre nuevo.)",
	check:       "la traducción no ha pasado su propia comprobación",
	other:       "es otro archivo, no se sustituye",
	disk:        "No se han podido escribir tres ROM seguidas. ¿Está lleno el disco?",
	noBuild:     "No hay traducciones para este archivo de Satoru. Todos los juegos se crean como siempre.",
	list:        "Lista: %s",
}, { // Français
	usage: "Utilisation : satoru-multi-patcher bulk satoru.gba DOSSIER [-o DOSSIER2] [--no-translator | --only-translated] [--overwrite]\n",

	button:    "Dossier entier...",
	hint:      "Chaque jeu d'un dossier et de tous ses sous-dossiers devient une ROM à part, traduite s'il existe une traduction.",
	pickIn:    "Choisis le dossier avec tes jeux",
	pickOut:   "Choisis le dossier pour les ROM terminées",
	found:     "Jeux : %d, dossiers : %d. Chaque jeu devient une ROM à part, dans des dossiers du même nom.",
	only:      "Seulement les jeux avec une traduction",
	overwrite: "Remplacer les ROM terminées déjà présentes",
	create:    "Créer les ROM (%d)",
	progress:  "%d sur %d : %s",
	stop:      "Annuler",

	noFolder:    "%s\n\nn'est pas un dossier ou ne peut pas être ouvert.",
	none:        "%s\n\nIl n'y a aucune ROM Game Boy dans ce dossier ni dans ses sous-dossiers (.gb, .gbc, .sgb, .cgb, .gbx). Les fichiers ZIP doivent d'abord être décompressés.",
	emu:         "Choisis le fichier Satoru d'origine, sans jeu dedans.",
	done:        "Terminé.",
	stopped:     "Annulé.",
	translated:  "traduits",
	plain:       "sans traduction",
	leftOut:     "omis",
	there:       "déjà présents",
	failed:      "non créés",
	not:         "non commencés",
	hTranslated: "Traduits (part de la pleine vitesse)",
	hPlain:      "Créés comme toujours, sans traduction",
	hLeft:       "Omis, car il n'y a pas de traduction",
	hThere:      "Déjà présents, inchangés",
	hFailed:     "Non créés",
	hNot:        "Non commencés",
	old:         "périmés",
	hOld:        "Déjà présents, mais périmés : créés avec un autre fichier Satoru, à partir d'un autre jeu ou avant qu'il y ait une traduction",
	renew:       "Pour renouveler les périmés : \"%s\" (--overwrite).",
	hBefore:     "Restes d'avant : les jeux de ce nom ont maintenant leur extension dans le nom de la ROM",
	hBeforeTr:   "Restes d'avant : avec traduction, mais sans -tl dans le nom",
	saveToo:     "(Une sauvegarde, .sav, va avec la ROM du même nom : donne-lui aussi le nouveau nom.)",
	check:       "la traduction n'a pas réussi son propre contrôle",
	other:       "c'est un autre fichier, il n'est pas remplacé",
	disk:        "Trois ROM de suite n'ont pas pu être écrites. Le disque est-il plein ?",
	noBuild:     "Il n'y a pas de traductions pour ce fichier Satoru. Tous les jeux sont créés comme toujours.",
	list:        "Liste : %s",
}, { // Italiano
	usage: "Uso: satoru-multi-patcher bulk satoru.gba CARTELLA [-o CARTELLA2] [--no-translator | --only-translated] [--overwrite]\n",

	button:    "Cartella intera...",
	hint:      "Ogni gioco di una cartella e di tutte le sue sottocartelle diventa una ROM a sé, tradotta se esiste una traduzione.",
	pickIn:    "Scegli la cartella con i tuoi giochi",
	pickOut:   "Scegli la cartella per le ROM finite",
	found:     "Giochi: %d, cartelle: %d. Ogni gioco diventa una ROM a sé, in cartelle con gli stessi nomi.",
	only:      "Solo giochi con una traduzione",
	overwrite: "Sostituisci le ROM finite già presenti",
	create:    "Crea le ROM (%d)",
	progress:  "%d di %d: %s",
	stop:      "Annulla",

	noFolder:    "%s\n\nnon è una cartella o non si può aprire.",
	none:        "%s\n\nIn questa cartella e nelle sue sottocartelle non c'è nessuna ROM per Game Boy (.gb, .gbc, .sgb, .cgb, .gbx). I file ZIP vanno prima estratti.",
	emu:         "Scegli il file Satoru originale, senza un gioco dentro.",
	done:        "Fatto.",
	stopped:     "Annullato.",
	translated:  "tradotti",
	plain:       "senza traduzione",
	leftOut:     "tralasciati",
	there:       "già presenti",
	failed:      "non creati",
	not:         "non iniziati",
	hTranslated: "Tradotti (parte della velocità piena)",
	hPlain:      "Creati come sempre, senza traduzione",
	hLeft:       "Tralasciati, perché non c'è una traduzione",
	hThere:      "Già presenti, non modificati",
	hFailed:     "Non creati",
	hNot:        "Non iniziati",
	old:         "superati",
	hOld:        "Già presenti, ma superati: creati con un altro file Satoru, da un altro gioco o prima che ci fosse una traduzione",
	renew:       "Per rinnovare i superati: \"%s\" (--overwrite).",
	hBefore:     "Rimasti da prima: i giochi con questo nome hanno ora l'estensione nel nome della ROM",
	hBeforeTr:   "Rimasti da prima: con traduzione, ma senza -tl nel nome",
	saveToo:     "(Un salvataggio, .sav, va con la ROM dello stesso nome: dagli anche il nome nuovo.)",
	check:       "la traduzione non ha superato il proprio controllo",
	other:       "è un altro file, non viene sostituito",
	disk:        "Tre ROM di fila non si sono potute scrivere. Il disco è pieno?",
	noBuild:     "Non ci sono traduzioni per questo file Satoru. Tutti i giochi vengono creati come sempre.",
	list:        "Elenco: %s",
}}

// bulkT: the texts in the language chosen
func bulkT() *bulkTexts { return &bulkLangs[langNow] }

// bulkFound: what the window says of a folder that is chosen
func bulkFound(files []bulkFile) string {
	folders := map[string]bool{}
	for _, f := range files {
		folders[filepath.Dir(f.In)] = true
	}
	return fmt.Sprintf(bulkT().found, len(files), len(folders))
}

// bulkError: why nothing could be done with the folder in
func bulkError(in string, err error) string {
	switch b := bulkT(); {
	case err == errBulkNone:
		return fmt.Sprintf(b.none, in)
	case err == errBulkEmu:
		return b.emu
	default:
		return fmt.Sprintf(b.noFolder, in)
	}
}

// note: doneNote, if there are new ROMs
func (r *bulkReport) note() string {
	if r.count(bulkTranslated)+r.count(bulkPlain) == 0 {
		return ""
	}
	return doneNote(r.emu)
}

// short: the result in two or three lines
func (r *bulkReport) short() string {
	b := bulkT()
	if r.Err != nil {
		return bulkError(r.In, r.Err)
	}
	var s []string
	for _, c := range []struct {
		what bulkResult
		name string
	}{{bulkTranslated, b.translated}, {bulkPlain, b.plain}, {bulkLeftOut, b.leftOut}, {bulkThere, b.there}, {bulkOld, b.old}, {bulkFailed, b.failed}, {bulkNot, b.not}} {
		if n := r.count(c.what); n > 0 {
			s = append(s, fmt.Sprintf("%s: %d", c.name, n))
		}
	}
	first := []rune(s[0])
	s[0] = strings.ToUpper(string(first[:1])) + string(first[1:])
	text := b.done
	if r.Stopped {
		text = b.stopped
	}
	text += " " + strings.Join(s, ", ") + "."
	if r.Disk {
		text += "\n" + b.disk
	}
	if r.Write != nil {
		text += "\n" + fmt.Sprintf(t.writeErr, r.Out, shortError(r.Write))
	}
	if r.count(bulkOld) > 0 {
		text += "\n" + fmt.Sprintf(b.renew, b.overwrite)
	}
	if r.Other {
		text += "\n" + b.noBuild
	}
	return text
}

// text: the whole list
func (r *bulkReport) text() string {
	b := bulkT()
	var w strings.Builder
	fmt.Fprintf(&w, "%s\n%s\n-> %s\n\n%s\n", programName(t), r.In, r.Out, r.short())
	for _, l := range []struct {
		what bulkResult
		head string
	}{{bulkFailed, b.hFailed}, {bulkNot, b.hNot}, {bulkOld, b.hOld}, {bulkTranslated, b.hTranslated}, {bulkPlain, b.hPlain}, {bulkLeftOut, b.hLeft}, {bulkThere, b.hThere}} {
		if n := r.count(l.what); n > 0 {
			fmt.Fprintf(&w, "\n%s: %d\n", l.head, n)
		}
		for _, i := range r.Items {
			if i.Result != l.what {
				continue
			}
			name := i.Out
			if name == "" || l.what == bulkFailed || l.what == bulkLeftOut || l.what == bulkNot {
				name = i.In // (there is no ROM of it)
			}
			if i.Tempo != nil {
				name += ": " + tempoText(i.Tempo)
			}
			if s := i.why(); s != "" {
				name += ": " + s
			}
			fmt.Fprintf(&w, "  %s\n", name)
		}
	}
	if len(r.Left) > 0 {
		fmt.Fprintf(&w, "\n%s: %d\n  %s\n", b.hBefore, len(r.Left), strings.Join(r.Left, "\n  "))
	}
	if len(r.LeftTr) > 0 {
		fmt.Fprintf(&w, "\n%s: %d\n  %s\n%s\n", b.hBeforeTr, len(r.LeftTr), strings.Join(r.LeftTr, "\n  "), b.saveToo)
	}
	return w.String()
}

// shortError: what the system says, without the path, which is said already
func shortError(err error) string {
	var p *fs.PathError
	var l *os.LinkError
	if errors.As(err, &p) {
		return p.Err.Error()
	} else if errors.As(err, &l) {
		return l.Err.Error()
	}
	return err.Error()
}

// why: what went wrong with this one, in one line
func (i *bulkItem) why() string {
	var read bulkReadError
	var write bulkWriteError
	var code sizeCodeError
	s := ""
	switch {
	case i.Err == nil:
	case i.Err == errTranslate:
		s = bulkT().check
	case i.Err == errBulkOther:
		s = bulkT().other
	case errors.As(i.Err, &read):
		s = fmt.Sprintf(t.readErr, "", shortError(read.error))
	case errors.As(i.Err, &write):
		s = fmt.Sprintf(t.writeErr, "", shortError(write.error))
	case errors.As(i.Err, &code) || i.Err == errNoGame || i.Err == errTooBig || i.Err == errSintax:
		s = gameError("", i.Err)
	default:
		s = i.Err.Error()
	}
	return oneLine(s)
}
