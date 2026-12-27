package main

import "fmt"

// The texts of the page "Whole folder" that are not bulk.go's own, in the languages of langs (lang.go) and in their order.
type folderTexts struct {
	one, all  string // the two radio buttons at the top of "Create ROM"
	h2, h3    string // the headings (the first one is texts.h1)
	hint3     string
	noFolder  string // none is chosen yet
	search    string
	reading   string // done, all
	notReady  string
	ready     string // ROMs, translated, there already, size
	free      string // size
	old       string // how many of those that are there, bulkTexts.overwrite
	stopping  string
	pickAgain string // the Satoru file holds a game
}

var folderLangs = []folderTexts{{ // English
	one:       "One ROM, with one or more games",
	all:       "Whole folder: a ROM for each game",
	h2:        "2.  The folder with your games",
	h3:        "3.  The folder for the finished ROMs",
	hint3:     "The same folders are made in it. Copy it to your flash cart.",
	noFolder:  "No folder chosen yet. All folders in it are searched, too.",
	search:    "Searching for games...",
	reading:   "Reading the games: %d of %d",
	notReady:  "Choose the Satoru file and the folder with your games.",
	ready:     "ROMs: %d, translated: %d, there already: %d. Room needed: about %s.",
	free:      "Only %s are free there.",
	old:       "%d of them are out of date, made with another Satoru file for example. To renew them: \"%s\".",
	stopping:  "It stops as soon as the games that are begun are finished...",
	pickAgain: "There is a game in this file already. Choose the original Satoru file.",
}, { // Deutsch
	one:       "Eine ROM, mit einem oder mehreren Spielen",
	all:       "Ganzer Ordner: je Spiel eine ROM",
	h2:        "2.  Der Ordner mit deinen Spielen",
	h3:        "3.  Der Ordner für die fertigen ROMs",
	hint3:     "Darin entstehen dieselben Unterordner. Kopiere ihn auf dein Flashmodul.",
	noFolder:  "Noch kein Ordner gewählt. Alle Unterordner werden mit durchsucht.",
	search:    "Spiele werden gesucht...",
	reading:   "Spiele werden gelesen: %d von %d",
	notReady:  "Wähle die Satoru-Datei und den Ordner mit deinen Spielen.",
	ready:     "ROMs: %d, davon übersetzt: %d, schon da: %d. Platzbedarf: etwa %s.",
	free:      "Dort sind nur %s frei.",
	old:       "%d davon sind veraltet, etwa mit einer anderen Satoru-Datei gebaut. Zum Erneuern: \"%s\".",
	stopping:  "Es hört auf, sobald die angefangenen Spiele fertig sind...",
	pickAgain: "In dieser Datei steckt schon ein Spiel. Wähle die ursprüngliche Satoru-Datei.",
}, { // Español
	one:       "Una ROM, con uno o varios juegos",
	all:       "Carpeta entera: una ROM por juego",
	h2:        "2.  La carpeta con tus juegos",
	h3:        "3.  La carpeta para las ROM terminadas",
	hint3:     "En ella se crean las mismas subcarpetas. Cópiala a tu cartucho flash.",
	noFolder:  "Aún no hay carpeta. También se busca en todas sus subcarpetas.",
	search:    "Buscando juegos...",
	reading:   "Leyendo los juegos: %d de %d",
	notReady:  "Elige el archivo de Satoru y la carpeta con tus juegos.",
	ready:     "ROM: %d, traducidas: %d, ya existentes: %d. Espacio necesario: unos %s.",
	free:      "Allí solo quedan %s libres.",
	old:       "%d están anticuadas, por ejemplo creadas con otro archivo de Satoru. Para renovarlas: \"%s\".",
	stopping:  "Se detiene en cuanto terminen los juegos ya empezados...",
	pickAgain: "Este archivo ya contiene un juego. Elige el archivo original de Satoru.",
}, { // Français
	one:       "Une ROM, avec un ou plusieurs jeux",
	all:       "Dossier entier : une ROM par jeu",
	h2:        "2.  Le dossier avec tes jeux",
	h3:        "3.  Le dossier pour les ROM terminées",
	hint3:     "Les mêmes sous-dossiers y sont créés. Copie-le sur ta cartouche flash.",
	noFolder:  "Aucun dossier choisi. Tous ses sous-dossiers sont parcourus aussi.",
	search:    "Recherche des jeux...",
	reading:   "Lecture des jeux : %d sur %d",
	notReady:  "Choisis le fichier Satoru et le dossier avec tes jeux.",
	ready:     "ROM : %d, traduites : %d, déjà présentes : %d. Place nécessaire : environ %s.",
	free:      "Il n'y reste que %s de libre.",
	old:       "%d sont périmées, par exemple créées avec un autre fichier Satoru. Pour les renouveler : \"%s\".",
	stopping:  "Arrêt dès que les jeux déjà commencés sont terminés...",
	pickAgain: "Ce fichier contient déjà un jeu. Choisis le fichier Satoru d'origine.",
}, { // Italiano
	one:       "Una ROM, con uno o più giochi",
	all:       "Cartella intera: una ROM per ogni gioco",
	h2:        "2.  La cartella con i tuoi giochi",
	h3:        "3.  La cartella per le ROM finite",
	hint3:     "Vi vengono create le stesse sottocartelle. Copiala sulla tua flashcart.",
	noFolder:  "Nessuna cartella scelta. Si cerca anche in tutte le sue sottocartelle.",
	search:    "Ricerca dei giochi...",
	reading:   "Lettura dei giochi: %d di %d",
	notReady:  "Scegli il file di Satoru e la cartella con i tuoi giochi.",
	ready:     "ROM: %d, tradotte: %d, già presenti: %d. Spazio necessario: circa %s.",
	free:      "Lì sono liberi solo %s.",
	old:       "%d sono superate, per esempio create con un altro file Satoru. Per rinnovarle: \"%s\".",
	stopping:  "Si ferma appena finiti i giochi già iniziati...",
	pickAgain: "Questo file contiene già un gioco. Scegli il file Satoru originale.",
}}

func folderT() *folderTexts { return &folderLangs[langNow] }

// roomText: a size that may be a great many files'
func roomText(n int64) string {
	if n >= 1000<<20 {
		return fmt.Sprintf("%.1f GB", float64(n)/(1<<30))
	}
	return fmt.Sprintf("%d MB", (n+1<<20-1)>>20)
}

// shortPath: a path that is too long for the line it stands in loses its front
func shortPath(s string, n int) string {
	if r := []rune(s); len(r) > n {
		return "..." + string(r[len(r)-n+3:])
	}
	return s
}
