# Bildtest: findet Artefakte, falsche Farben und fehlende Sprites

Der Test lässt Satoru jedes Spiel mit seinem Tastenplan spielen und vergleicht **jedes einzelne Bild** mit dem, das der Game Boy zeigen müsste. Er meldet, was falsch ist, wo, wie lange und wie schlimm, und legt ein beschriftetes Bild dazu.

## Womit verglichen wird

| Vergleich | Satoru | Vorlage | findet |
|---|---|---|---|
| **dauerhaft** | ohne Eile: jedes GB-Bild wartet auf den Bildwechsel und ist als Ganzes da | die Bildeinheit von mGBA (GB-Kern), Zeile für Zeile gefüttert mit **Satorus eigenem** GB-Speicher und seinen Registern | falsche Farben, fehlende Sprites, falsche Kacheln, falsches Fenster |
| **kurz** | so schnell wie auf dem GBA | derselbe Lauf ohne Eile | Risse, halbfertige Bilder, Figuren, die für einzelne Bilder fehlen |
| **verdacht** | (keine Zeichnung) | mGBAs eigener Lauf, wo der **Arbeitsspeicher** gleich ist, Video-RAM oder Sprite-Tabelle aber lange nicht | Kacheln oder Sprites, die auf dem Weg verloren gingen. Kein Beweis, bitte ansehen |
| **zeilen** | (keine Zeichnung) | mGBAs eigener Lauf des Spiels, nur wo der Spielzustand gleich ist (Video-RAM, Sprite-Tabelle, Register) | Schreibzugriffe während der Zeilen, die in Satoru auf eine andere Zeile fallen |

Weil die Vorlage aus Satorus eigenem Zustand kommt, stört es nicht, wenn ein Spiel in Satoru und mGBA verschieden abläuft (Zufallszahlen, ein Bild früher oder später). Wo der Zustand gegen mGBA abweicht, wird das nur gezählt (`mgba.zustand_anders`, `ab` = erstes GB-Bild), nicht verworfen.

Als richtig gilt auch, was **mGBA selbst** in diesem Augenblick des Spiels zeigt: Schreibt ein Spiel mitten in einer Zeile, ist das genauer als die Vorlage. Läuft ein Spiel mit echtem Tempo anders als ohne Eile (es sieht eine Taste ein Bild früher), werden diese Bilder mit einer Vorlage aus genau diesem Lauf verglichen (`versatz`, `eigene_vorlage`).

An zwei Stellen rechnet der Test wie das echte Gerät und nicht wie mGBA 0.10.3:

- Überlappen sich Figuren in einem **grauen** Spiel, gewinnt die mit der kleineren X-Position. mGBA nimmt immer die Reihenfolge der Sprite-Tabelle.
- Ein **Fenster**, das oben im Bild mit WX über 166 versteckt ist und erst weiter unten sichtbar wird, beginnt dort mit seiner ersten Zeile. mGBA zeigt es gar nicht (1089) oder eine Zeile verschoben (594, 2772). Es genügt, dass es in Zeile WY **irgendwann** eingeschaltet war: zu Beginn der Zeile (1870, 2445) oder erst während der Zeile (225, 725).

Schreibt ein Spiel **mitten in einer Zeile** ein Register oder eine Farbe, zeichnet die Vorlage den linken Teil mit den alten Werten und den Rest mit den neuen, wie der Game Boy (seit Fassung 9: 124, 464, 2187, 450). Neue Funde dadurch: 450, Zeile 88, und 415, Zeile 15, sind echt. Die einzelnen Bilder in 124 (Zeilen 121 bis 142) sind harmlos, das Spiel tauscht dort Kacheln, während gezeichnet wird.

Schreibt ein Spiel ein Register **mitten in einer Zeile oder an ihrem Ende**, sind zwei Lesarten vertretbar: Es gilt schon für diese Zeile oder erst ab der nächsten. Der Test lässt je Zeile beide gelten. Ein Fenster, das dadurch um eine Zeile versetzt ist, steht als harmlos in einer eigenen Liste (1316, 1869).

Bei den acht WayForward-Spielen (Shantae, Wendy, Sabrina, WWF Betrayal) hält Satoru die Kacheln der Figuren als Pakete außerhalb seines GB-Speichers. Der Test setzt sie für die Vorlage ein. Dateien mit **mehreren Spielen** (845, 1549 bis 1552, 1720, 2558, 2805) zeigen Satorus eigene Spieleliste und zählen in der Auswertung nicht mit.

Kein Fehler und nicht gemeldet: die Skalierung im Vollbild (es werden genau die Punkte verglichen, die übrig bleiben), die gewollte Farbkorrektur (im Test aus), Satorus eigene Farben für graue Spiele (im Test bekommt jede Graustufe eine Testfarbe, so zählt nur die Graustufe), ausgelassene Bilder bei automatischer Rate (nur gezählt: `ausgelassen`), Bilder bei abgeschaltetem LCD, mit SGB-Maske oder während Satorus Ladeanzeige („Loading the game...“).

**Im echten Tempo** gilt zusätzlich (seit Fassung 11): Ein Bild ist auch richtig, wenn es einem GB-Bild der Vorlage gleicht, das der Lauf ohne Eile ausgelassen hat. Das ist bei Überblendungen wichtig, in denen das Spiel jedes zweite Bild halb umgefärbt zeigt.

**Im Vollbild und im echten Tempo** gilt außerdem (seit Fassung 13): Lädt ein Spiel neue Farben, während das Bild gezeichnet wird, färbt Satoru das stehende Bild danach fertig um (`FS_COLDONE`). Es hat dann den Inhalt des gezeichneten GB-Bilds und die Farben eines späteren. Diese Lesart zählt als richtig (`farbe` bis `farbe4` in `hl/eigen.h`: die letzten vier Bilder mit Farbwechsel in den Zeilen, höchstens acht GB-Bilder alt).

**Zweite Zählung mit den Nachbarbildern** (`nachbar` in `ergebnis.jsonl`): Ein Punkt eines falschen Bilds gilt dort auch dann als richtig, wenn ihn das GB-Bild davor oder danach so hat. Was im Spiel von Bild zu Bild blinkt und in Satoru dauernd zu sehen ist, zählt damit nicht mehr (Schritt 105: blinkende Figuren im Vollbild werden ergänzt). Je Bildart steht dort: Bilder mit Rest, Punkte im Rest, Bilder und Punkte ohne diese Regel, die vier schwersten. **Bruchstücke aus einem Nachbarbild werden so unsichtbar.** Dafür bleiben die Funde da, sie ändern sich nicht.

`zu_lange` in `ergebnis.jsonl` zählt halb umgefärbte Bilder, die im Vollbild länger als ein GB-Bild stehen bleiben: Anzahl, überzählige Bilder, längstes, die vier längsten mit GB-Bild.

## Einmal einrichten

    export GBTEST=.../Satoru/tools/gbtest        # dort muss build.sh gelaufen sein (build/mgba/libmgba.a)
    sh hl/bau.sh                                 # baut hl/build/gbref und hl/build/gbaharness
    python3 ../romliste.py SPIELE romliste.tsv   # ordnet die eigenen Spiele den Nummern zu

Gebraucht werden Python 3 mit numpy und Pillow und `arm-none-eabi-nm`.

## Laufen lassen

    python3 bildtest.py --bau PROBEBAU/satoru.gba --roms SPIELE --liste romliste.tsv \
        --plaene ../dreiphasen/plaene.json.gz --aus ERGEBNIS --teil 3 --kerne 4

- `satoru.elf` muss neben `satoru.gba` liegen und zu ihr gehören.
- `--teil 3`: nur Nummern mit Endziffer 3, `--teil 37`: mit 3 und 7. `--nummern 3113,1975`: nur diese, `--nummern @datei`: die Nummern aus einer Datei, auch zusammen mit `--teil`. `--probe 100`: 100 Spiele quer durch die Liste.
- `--arten normal,rahmen,voll,voll60`: welche Bildarten (Standard: die ersten drei; `voll` ist die automatische Rate).
- `--direkt -`: **nur was im echten Tempo auf dem Schirm steht**, gegen die Vorlage aus demselben Lauf. Ein Lauf je Bildart, rund 8 Sekunden statt einer Minute je Spiel. Die Funde heißen `direkt`. Statt `-` können Ergebnisse früherer Läufe stehen (`DATEI,DATEI`), dann nimmt der Test bei Spielen, die sonst im Menü stehen bleiben, denselben Weg ins Spiel wie dort.
- `--lage 3`: alle Tasten drei GB-Bilder später. Damit lässt sich Zufall von einem echten Fehler trennen: denselben Bau mit `--lage 0` bis `--lage 5` rechnen, **für jede Lage ein eigener Ordner** bei `--aus`.
- `--rezepte ORDNER`: fertige übersetzte Dateien `NUMMER.gba` dieses Baus. Die Läufe mit echtem Tempo werden dann auch damit gemacht, die Auswertung stellt beide gegenüber.
- `--von 200 --bis 6000`: GB-Bilder. Das Spiel selbst beginnt laut Plan bei 4200, die Tasten reichen bis 11610.
- **Abgebrochen?** Denselben Aufruf noch einmal, fertige Spiele werden übersprungen. Spiele mit `fehler` werden wiederholt, ebenso solche, die mit einer älteren Fassung des Tests gerechnet wurden. **Für den Vergleich zweier Bauten müssen beide Ergebnisse aus derselben Fassung stammen**, außer bei den Funden **dauerhaft** (ohne Eile): Die sind seit Fassung 10 gleich.

**Für den großen Lauf:** `--teil` mit der eigenen Endziffer, dazu `--arten normal,rahmen,voll,voll60`. Danach nur `gzip -c ERGEBNIS/ergebnis.jsonl > ergebnis_ZIFFER.jsonl.gz` weitergeben, `auswertung.py` liest auch solche Dateien direkt. Der Name des Bilds steht im Fund.

Ergebnis: `ERGEBNIS/ergebnis.jsonl` (eine Zeile je Spiel) und `ERGEBNIS/bilder/` (die schwersten Funde je Vergleich). **Bilder und Spiele bleiben privat und lokal**, nur die Textdateien weitergeben.

## Ganze Bibliothek, zwei Bauten gegeneinander

    python3 lauf3.py BERICHT "neu" ergebnis_?.jsonl.gz --gegen "alt" alt/ergebnis_?.jsonl.gz

Schreibt `LISTE.md` und vier Tabellen (`stehende_fehler.tsv`, `rueckschritte.tsv`, `behoben.tsv`, `verdacht.tsv`). Gezählt wird je Spiel die Summe aller Fehler, eingeteilt nach der längsten Dauer am Stück. **Verdacht** steht getrennt. `ausnahmen.json` enthält, was geprüft und kein Fehler ist, und zu bekannten Fehlern die Ursache.

## Nur das echte Tempo, mehrere Tastenlagen

    for l in 0 1 2; do python3 bildtest.py --bau NEU/satoru.gba --roms SPIELE --liste romliste.tsv \
        --plaene ../dreiphasen/plaene.json.gz --aus neu_$l --teil 3 --arten normal,voll --lage $l --direkt -; done
    python3 direkt.py BERICHT "Vorabbau 5" neu_*/ergebnis.jsonl --gegen "Vorabbau 4" alt_*/ergebnis.jsonl

Rund 8 Sekunden je Spiel, Bildart und Lage auf einem Kern. `direkt.py` stellt zwei Bauten gegenüber (`DIREKT.md`, `spiele.tsv`): falsche Bilder und Punkte, Risse, zu lange stehende Grenzbilder, die Zählung mit den Nachbarbildern und das **Tempo** (GB-Bilder je GBA-Bild, dazu die Spiele, die um mehr als 0,3 % langsamer oder schneller sind). **Als schlechter zählt ein Spiel nur, wenn es das in mindestens zwei Dritteln der gemeinsamen Läufe ist.** Welche Bilder gezeichnet werden, hängt an wenigen Takten, einzelne Risse kommen und gehen damit. Mit nur einer Lage steht deshalb viel Zufall in der Liste, drei Lagen reichen meist.

**Was dieser Weg nicht zeigt:** Fehler, die nur ohne Eile auftreten, und den Vergleich mit mGBAs eigenem Lauf (`zeilen`, `verdacht`). Für das Normalbild bleibt der volle Lauf der genauere.

## Zusammenfassen

    python3 auswertung.py BERICHT ERGEBNIS1 ERGEBNIS2 ...
    python3 auswertung.py BERICHT ERSTER_LAUF... --neu NACHGERECHNET...      # ersetzt je Spiel nur die nachgerechneten Bildarten

`bericht.md`: zuerst die **Ursachen** (gleichartige Funde zusammen; in wie vielen Spielen, in wie vielen davon groß und mittel, und ob es auch ohne Eile falsch ist), dann die **Risse** je Minute mit der Lage der Rissgrenze, drei **eigene Listen** nach Dauer (Figuren über der Grenze von zehn je Zeile, Kacheln im laufenden Bild gewechselt, Überblendungen nur zeitlich versetzt), den **Verdacht** auf verlorene Kacheln, die **Zeilenlage** gegen mGBA (zählt bei den großen und mittleren Funden nicht mit) und die Spiele mit großen Funden. Kommt ein Spiel in mehreren Ordnern vor, gilt der zuletzt genannte. `arten.md`: dasselbe feiner, nach Art, Form und Registern. `funde.tsv`: jeder Fund. `spiele.tsv`: je Spiel, wie viele Bilder genau stimmen.

## Was ein Fund sagt

- `art`: `Figur fehlt` (an der Stelle steht genau das Bild ohne Sprites), `Figur unvollständig`, `Figur falsch`, `Figuren in falscher Reihenfolge übereinander`, `Farbe: Figur / Hintergrund / Fenster` (Form gleich, Farbe anders), `Farbe: Blende` (ganzes Bild in anderen Farben), `Blende versetzt` (eine Stufe der Überblendung ein paar Bilder früher oder später, harmlos), `Fenster fehlt / falsch`, `Hintergrund falsch`, `Riss` (ein Streifen stammt aus einem anderen GB-Bild), `Stück aus anderem Bild`, `verschoben: 2 Zeilen` (das Richtige, nur ein paar Punkte daneben), `Figur zu viel`, `Figur über der 10er-Grenze` (harmlos: der GB zeigt nur 10 Sprites je Zeile und lässt den Rest weg, Satoru zeichnet sie), `Kacheln im laufenden Bild gewechselt` (harmlos: das Spiel tauscht Kacheln, während der GB zeichnet, dort reißt das Original selbst).
- `schwere`: aus Fläche mal Dauer der **schwersten einzelnen Stelle** des Fundes, nicht mehr aus der Summe aller Stellen (Fassung 9). `groß`: ab 1.500 Punkten für 3 Bilder, ab 150 Punkten für eine Sekunde oder ab 30 Punkten für 10 Sekunden. `mittel`: ab 1.500 Punkten, ab 300 Punkten für 4 Bilder, ab 40 Punkten für 12 Bilder oder ab 20 Punkten für zwei Sekunden. Farben, die sich kaum unterscheiden (`farbabstand` unter 3 von 31), sind immer `klein`, ebenso die Stufen einer Überblendung (unter 5 von 31 und höchstens 5 Bilder am Stück): Solche Stufen lässt Satoru ab Probebau 7 mitten im Bild absichtlich weg.
- `stelle`: diese schwerste Stelle: `ab` (GB-Bild), `dauer` (GBA-Bilder am Stück), `gb` (GB-Bilder), `punkte` (im Mittel), `zeilen`, `spalten`, `mal` (so viele ähnlich große Stellen zusammen, was flackert, zählt als Ganzes) und `bilder` (alle zusammen). Nach ihr ordnet auch die Auswertung. Die alten Summen stehen dort unter `gesamt`.
- `zeilen`, `spalten`, `mal` (wie oft), `bilder` (GBA-Bilder zusammen), `laengstes`, `punkte` (im Mittel), `gb` (Liste [GB-Bild, Dauer, Punkte]), `reg` (welche Register das Spiel in diesen Zeilen schreibt), `figuren` (meiste Sprites je Zeile dort, mehr als 10 zeigt auch der GB nicht), `auch`: denselben Fund gibt es schon im Normalbild.
- `genau`: [Bilder, die genau stimmen, alle Bilder] je Lauf. `bewegt`: Anteil verschiedener Bilder ab GB 4200; nahe 0 heißt, das Spiel stand (Menü oder Pause), der Spielteil ist dann kaum geprüft. Steht ein Spiel mit seinem Plan still, probiert der Test vier andere Wege hinein und nimmt den mit der meisten Bewegung (`weg`).

## Einen Fund genau ansehen

    python3 zeig.py --bau ... --roms ... --liste ... --plaene ... NUMMER voll 4674

Schreibt für die GBA-Bilder um GB-Bild 4674, aus welchem GB-Bild jede Zeile stammt (`0-77:4675 78-143:4672` ist ein Riss in Zeile 78), und legt die Bilder nebeneinander.

## Die Ursache eines Fundes suchen

    python3 ursache.py --bau PROBEBAU/satoru.gba --schalter PROBEBAU/LIESMICH.md --roms ... --liste ... --plaene ... 66 voll 1700

Spielt bis GB-Bild 1700 und zählt die falschen Punkte, danach noch einmal mit jedem Schalter aus der Tabelle „Einzelne Schritte abschalten“ dieses Baus. Verschwindet der Fehler mit einem davon, steht `<== weg` dahinter.

## Abnahme (25.12., GB-Bilder 200 bis 6000)

| Spiel | Bau | bekannter Fehler | der Test meldet |
|---|---|---|---|
| 3113 | Probebau 4, normal | lila Herz | `Farbe: Hintergrund`, Zeilen 123-129, 4.794 Bilder ab GB 1616 |
| 1975, 1976 | Probebau 4, mit Rahmen | hohle Lebenssymbole | `Fenster fehlt`, Zeilen 116-124, 3.542 und 3.564 Bilder, nur mit Rahmen |
| 2365 | Probebau 4, normal | Mittellinie im Spiegel weiß | `Farbe: Figur`, Zeilen 132-142, 9.501 Bilder ab GB 1250 |
| 1853 | Probebau 4, normal | fehlende Figuren | `Figur fehlt`, Zeilen 0-74, 988 Bilder ab GB 3055 |
| 765, 1660 | Probebau 4, normal | Titelrand | `Figur fehlt`, Spalten 0-15 und 144-159, 207 und 1.436 Bilder |
| 1707 | Probebau 4 | Zeile 56 | `Farbe: Figur`, Zeilen 50-67, 31 Bilder ab GB 1803 |
| 2006 | Probebau 3, Vollbild | Fenster | Zeile 16 falsch, 2.929 Bilder ab GB 1606 |
| 2703 | Probebau 3, Vollbild | Fenster | `Farbe: Hintergrund`, Zeile 10, 6.196 Bilder ab GB 1539 |
| 1129 | Probebau 3, Rate 60 | große falsche Bilder | `Hintergrund falsch`, 16 Bilder zu 13.565 Punkten; in Probebau 4 nicht mehr |
| 1241 | Probebau 3, Vollbild | große falsche Bilder | `Hintergrund falsch`, 24 Bilder ab GB 505; in Probebau 4 nicht mehr |
| 3172 | Probebau 3, Vollbild | große falsche Bilder | `Hintergrund falsch`, 18 Bilder zu 8.005 Punkten ab GB 3310 |

In 1241 meldet er auch in Probebau 4 noch Risse, aber erst im Spiel ab GB 4254 (im Vollbild wird gezeichnet, während der GBA schon anzeigt): zum Beispiel GB 4674, Zeilen 0-77 aus Bild 4675, 78-143 aus Bild 4672.
