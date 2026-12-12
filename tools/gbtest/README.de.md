# gbtest: Test- und Profiling-Werkzeuge ohne Bildschirm

Diese Werkzeuge (und `games.json`, das Test-ROM für Zeilen-Sprites `testroms/objl` und `../satorusave.py`)
stammen aus MiGoomba von Michele Primavera (https://github.com/michyprima/migoomba), mit Satorus Änderungen darauf.

**Deutsch** | [English](README.md)

Führt Satoru-Builds mit Game-Boy-Test-ROMs in libmgba (mGBA 0.10.3) ohne Oberfläche aus. Die Ergebnisse
enthalten exakte GBA-Taktzahlen, derselbe Lauf dient also als Regressions- und als Geschwindigkeitstest.

## Einrichtung

    tools/gbtest/build.sh        # klont mGBA 0.10.3, baut eine statische libmgba, build/gbaharness und build/gbref
    tools/gbtest/fetch_roms.sh   # lädt c-sp/game-boy-test-roms v7.0 nach roms/

Benötigt git, cmake, einen C-Compiler, Python 3 und devkitARM (für `arm-none-eabi-nm`/`objdump`).

## Test-ROM-Sammlungen

    python3 tools/gbtest/runtests.py --emu satoru.gba --elf satoru.elf \
        --roms tools/gbtest/roms --out tools/gbtest/out/NAME [--game pfad/zu/spiel.gbc] [--filter REGEX]

Sammlungen und Bestehenskriterien (aus der `game-boy-test-roms-howto.md` jeder Sammlung):

| Sammlung | Ende | Bestanden |
|---|---|---|
| Blargg (kombinierte ROMs) | feste emulierte Zeit (dokumentierte Zeit x1,5 + 2 s) | Screenshot |
| Mooneye, SameSuite, AGE | Opcode `LD B,B` | Register B,C,D,E,H,L = 3,5,8,13,21,34 |
| Mooneye (wilbertpol) | Opcode `0xED` | dieselben Register |
| dmg-acid2, cgb-acid2, Mealybug | `LD B,B` | Screenshot |
| GBMicrotest | 1 s emulierte Zeit | `$FF82 == $01` |
| `--game` | feste Zahl GB-Frames | keins: Rechenzeit und Screenshots zum Ansehen |

Screenshots werden „bis auf Umfärbung“ verglichen: Satoru verwendet eigene Paletten, ein Test besteht also,
wenn jede Referenzfarbe genau einer Ausgabefarbe entspricht und umgekehrt. Das GB-Bild liegt bei (40,8) im
240x160-Bild von Satoru. Gambattes Sammlung ist noch nicht eingebunden (braucht ihre Hex-Ziffern-Muster).

Jedes Ergebnis enthält `gba_cycles` (belegte Takte: Zeit, in der die CPU in IntrWait/Halt wartet, zählt als
Leerlauf, ebenso Einzelschritte über 1000 Takte) und `gb_frames`. Läufe sind für einen Build deterministisch.

Zwei Läufe vergleichen (Statusänderungen, belegte Takte pro GB-Frame):

    python3 tools/gbtest/diffruns.py out/base/results.json out/new/results.json [MIN_GB_FRAMES]

Rauschen: Code verschieben, ohne zu ändern, was läuft (z. B. ein paar unerreichbare Befehle), verändert die
belegten Takte pro GB-Frame um etwa 0,1 % bei Polished Crystal und etwa 0,2 % über Test-ROMs mit mindestens
300 GB-Frames (Standard); kurze Tests können sich um zig Prozent bewegen. Kleinere Unterschiede als
Rauschen behandeln. Spiel-Prüfpunkte halten auf exakten GB-Frames an, ihre Screenshots lassen sich also
zwischen Builds vergleichen.

## Echte Spiele

    python3 tools/gbtest/gametests.py --emu satoru.gba --elf satoru.elf --out tools/gbtest/out/games \
        [--filter REGEX] [--record]

Kommerzielle ROMs werden nie eingecheckt. Sie kommen unter beliebigem Dateinamen nach `tools/gbtest/games/`
(von git ignoriert; `--games DIR` für einen anderen Ordner). Jedes ROM wird über seinen SHA-1 erkannt und in
`games.json` nachgeschlagen. Diese Datei ist eingecheckt und enthält pro Spiel Titel, Eingabeskript, das von
Satoru gewählte Modell, Satorus belegte Takte pro GB-Frame und pro Prüfpunkt Hashes von Satorus und vom
Referenz-Bild. Bilder werden nicht gespeichert.

Jedes Spiel läuft mit demselben Eingabeskript (`start-a`: Intro abwarten, 20 s lang abwechselnd Start und A,
dann nichts mehr; Screenshots an sieben GB-Frames bis 2400) in zwei Emulatoren:

- **Satoru**: Jedes Prüfpunkt-Bild muss den gespeicherten Hash haben. Ein Unterschied ist `CHANGED` (eine
  Regression oder eine gewollte Änderung: die Bilder in `--out` ansehen, dann mit `--record` übernehmen).
  `HANG` heißt, dass keine GB-Frames mehr weiterlaufen. Läufe sind deterministisch.
- **Referenz**: `build/gbref`, mGBAs eigener GB-Kern, mit dem Modell, das Satoru gewählt hat (CGB, SGB oder
  DMG). Die Spalte `ref` zählt die Prüfpunkte, an denen Satorus Bild bis auf Umfärbung der Referenz
  entspricht. Die Eingaben können zwischen beiden um ein Frame versetzt sein; das ist also ein Hinweis zum
  Nachsehen, kein Fehler. SGB-Spiele weichen überall dort ab, wo Satorus SGB-Paletten oder Paket-Timing
  abweichen.

`--record` speichert die aktuellen Ergebnisse der gelaufenen Spiele (alle oder die zu `--filter` passenden).
Unbekannte ROMs erscheinen als `NEW`; Spiele aus der Datenbank, deren ROM fehlt, werden aufgelistet. Der
Exit-Status ist nur 0, wenn jedes Spiel `PASS` ist. `busy/fr` über 280.896 heißt, dass das Spiel auf einem
GBA langsamer als in Echtzeit läuft.

## Zwei Stände über viele Spiele vergleichen

    python3 tools/gbtest/gamescan.py diff --old ALT.gba --old-elf ALT.elf --new satoru.gba --new-elf satoru.elf \
        --games LISTE --out tools/gbtest/out/scan [--filter REGEX] [--phases 3]

`LISTE` ist eine JSON-Liste aus `{"name", "path"}` oder ein Ordner mit ROMs. Jedes Spiel läuft 1800 GB-Bilder
im Normalbild und im Vollbild, mit Start und A an festen GB-Bildern. Alle 60 GB-Bilder hält ein Prüfpunkt
Prüfsummen fest: vom Zustand des GB (Arbeitsspeicher, VRAM, OAM, HRAM, CGB-Paletten), vom Bild (ganz, je
Band aus 8 Zeilen, ein grobes Raster, der Bereich um das GB-Bild) und die Rechenzyklen seit dem letzten
Prüfpunkt. Die Aufzeichnungen eines Stands liegen nach der Prüfsumme seiner `.gba` im Zwischenspeicher
(`build/gamescan`): der alte Stand wird nur einmal gemessen, und `run --emu ... --elf ...` misst einen Stand
im Voraus. Geschrieben werden nur Namen und Zahlen.

`check --emu ... --elf ... --out DIR [--profile]` misst einen Stand an festen Grenzen, ohne zweiten Stand:
Läufe, die stehen bleiben, einen Befehl erreichen, den der GB nicht hat (`_lockup`), am Ende stillstehen oder
leer bleiben; ein Vollbild, das etwas anderes zeigt als das Normalbild; und jedes Fenster über Echtzeit
(280.896 Rechenzyklen je GB-Bild). Mit `--profile` wird das schlechteste Fenster jedes solchen Spiels
profiliert, und die Spiele werden danach gruppiert, wohin die Zeit dort geht (eigener Code des Spiels,
CGB-Paletten je Zeile, Vollbild-Zeichner, STAT/LY-Abfragen, die Suche beim Start ...).

`diff` ordnet jedes Spiel in Klassen ein und listet die Spiele je Klasse:

- **state**: der Zustand des GB weicht ab, also Emulation oder Takt; mit erstem GB-Bild, Speicherbereichen
  und ob es bleibt, wiederkehrt oder vorübergeht. `locate --game NAME [--mode full]` lässt beide Stände ab
  dem Prüfpunkt davor nebeneinander laufen und nennt das erste GB-Bild und die abweichenden Adressen.
- **picture**: gleicher Zustand, anderes Bild: die GBA-Seite. Die abweichenden Bänder werden genannt; eine
  Abweichung um das GB-Bild herum ist eine eigene Klasse.
- **full!=normal**: innerhalb eines Stands zeigt das Vollbild an zwei Prüfpunkten in Folge etwas anderes als
  das Normalbild (leer oder ein weit abweichendes Raster): `new`, `both` oder `old only`. Das findet Fehler
  des Vollbilds auch ohne Vergleichsstand.
- **phase** (`--phases N`): das Vollbild wird zusätzlich 1 bis N-1 GBA-Bilder später eingeschaltet; sein Bild
  darf davon nicht abhängen.
- **render** (`--render N`, in `check` und `diff`): alle N GB-Bilder wird das Normalbild mit dem verglichen,
  was der Zustand des GB verlangt. `gbrender.py` zeichnet BG, Fenster und Sprites aus VRAM, der angezeigten
  Sprite-Tabelle, den Paletten und den Anzeigeregistern; die Register werden Zeile für Zeile durch dieses
  Bild verfolgt (Scroll- und Fensterwechsel mitten im Bild werden also gezeichnet wie auf dem GB). Das Bild
  muss überall dort eine Farbe haben, wo der Zeichner eine hat (je Zeile, wenn die Paletten von Zeile zu
  Zeile wechseln): Gamma, Farbkorrektur und SGB-Farben spielen keine Rolle, eine falsche Kachel, Position,
  Priorität oder Zeile schon. Ein Spiel wird mit der Ebene gelistet, in der der größte Teil der Abweichung
  liegt, wenn an zwei Prüfpunkten 1 % des Bilds abweicht. Ein Registerschreiben darf für die Zeile davor oder
  danach gelten, und Sprites kommen aus der angezeigten Tabelle oder Zeile für Zeile aus der, die das Spiel
  sieht (mitten im Bild verschobene Sprites), je nachdem, was zu einer Zeile besser passt. Das Fenster wird
  nur gezeichnet, wenn WY und LY in einer Zeile mit eingeschaltetem Fenster übereinstimmten, wie auf dem GB.
  Nicht verglichen wird, solange Satorus eigene Bildschirme über dem Spiel liegen (ROM-Menü, Ladebild des
  SGB-Rahmen-Probelaufs), das LCD des Spiels aus ist oder ein SGB-Standbild das Bild hält. Nicht gesehen
  werden: VRAM-Änderungen mitten im Bild, falsche, aber einheitliche Farben, ein vom Spiel verschobenes
  Sprite, das Satoru nicht zeigt, und das Vollbild (das `full!=normal` mit dem Normalbild vergleicht).
- **ref** (`--ref N`, in `check`): alle N GB-Bilder wird das Normalbild mit dem von mGBAs GB-Kern
  (`build/gbref`) verglichen, der dasselbe Spiel auf demselben Modell mit denselben Tasten spielt. Die beiden
  zählen Bilder nicht gleich; deshalb wird das am besten passende Bild von mGBA einige Bilder um den zuletzt
  gefundenen Versatz gesucht. Verglichen wird bis auf Umfärbung (jede Farbe des einen muss im anderen eine
  Farbe sein, in einer der beiden Richtungen): Satorus DMG-Paletten, Gamma und Farbkorrektur spielen keine
  Rolle. Ein Spiel wird gelistet, wenn an zwei Prüfpunkten hintereinander 3 % des Bilds abweichen, mit der
  Zahl der VRAM-Bytes, die dort abweichen. Das trennt echte Fehler von Grenzen der `render`-Prüfung und findet,
  was diese nicht sehen kann; gelistet werden auch Spiele, in denen die beiden Emulatoren auseinandergelaufen
  sind (anderes Timing, andere Zufallszahl) – das zeigt ein Blick auf die Bilder.
- **tempo**: Rechenzyklen je GB-Bild über den Lauf und im schlechtesten Fenster zwischen zwei Prüfpunkten,
  und ob das Spiel die Echtzeit (280.896) überschritten oder unterschritten hat.

**Weiter ins Spiel hinein.** Die Standardtasten (Start, dann A, vor jedem 300. Bild) lassen die meisten Spiele
im Titel oder ersten Menü stehen. `gamescan.py explore --games ... --out plans.json` sucht allein in mGBA
(etwa 5.000 Bilder je Sekunde) nach Tastenfolgen, die mehr zeigen: je Spiel der Standardplan und `--tries`
zufällige (Start, A, B, die Richtungen, 4 bis 40 Bilder gehalten), bewertet nach der Zahl verschiedener
Bildschirme. In einer Stichprobe von 81 Spielen fand sich für 76 ein besserer Plan, insgesamt 54 % mehr
Bildschirme. `--plans plans.json` in `run`, `check` und `diff` spielt sie; ihre Aufzeichnungen liegen getrennt
im Cache. Ist ein Spiel einmal im Spielgeschehen, listet `ref` mehr Spiele, die nur von mGBA
auseinandergelaufen sind (wenige Bilder Zeitversatz entscheiden, was ein Spiel als Nächstes tut): erst
ansehen, dann glauben.

Das Ansehen ersetzt es nicht: eine Klasse sagt, wo man hinsehen muss, und Spiele, die erst nach Minuten oder
mit anderen Tasten falsch laufen, sieht es nicht.

## Batterie-Spielstände

    python3 tools/gbtest/savetest.py --emu satoru.gba --elf satoru.elf --out tools/gbtest/out/save

Baut kleine ROMs, die einen Zähler im Cart-RAM halten (MBC2, und MBC5 mit 32 KB RAM über Bank 3), und lässt
sie über simulierte Aus- und Einschaltvorgänge laufen (jeder Harness-Lauf ist ein Einschalten; der
GBA-Spielstand bleibt zwischen den Läufen erhalten), rund um Satorus Schnellspeichern / Schnellladen
(R+Select / R+Start) und um das Öffnen und Schließen des Menüs, mit 32 KB GBA-SRAM (mGBA-Standard) und
64 KB (wie die meisten Flashmodule). `gbaharness ROM.gba SAVE.sav [64]` behält die Spielstanddatei;
64 macht daraus 64 KB SRAM.

Wie Satoru das Cart-RAM ablegt (src/sram.c): Savestates und das gepackte (LZO) Cart-RAM aller Spiele füllen
den GBA-SRAM von vorn; das Cart-RAM des laufenden Spiels wird zusätzlich ans Ende durchgeschrieben, übersteht
also ein Ausschalten und wird beim nächsten Start gepackt. Bis 8 KB liegt es in den letzten 8 KB. 32 KB
Cart-RAM liegt während des Spiels bei $8000-$FFFF, auf 64 KB GBA-SRAM, wenn alles andere unter $8000 passt
(mit 4 KB Reserve); das Menü packt es und gibt den ganzen SRAM frei, bis das Spiel weiterläuft. Sonst
(32 KB GBA-SRAM oder zu viele Spielstände) wird 32 KB Cart-RAM nur beim Öffnen des Menüs gespeichert, und
durch den Auto-Save, wenn das Spiel sein Cart-RAM abschaltet.

`tools/satorusave.py` überträgt das Cart-RAM eines Spiels zwischen Satorus GBA-Spielstand und einem normalen
Game-Boy-Spielstand (Modul-Dumps, EverDrive GB, Emulatoren); `satorusave_test.py` prüft das mit Satoru selbst:

    python3 tools/gbtest/satorusave_test.py --emu satoru.gba --elf satoru.elf --out tools/gbtest/out/gsave

## Menü und Bildmodi

    python3 tools/gbtest/uitest.py --emu satoru.gba --elf satoru.elf --roms tools/gbtest/roms --out tools/gbtest/out/ui

Bedient das Menü und die Bildmodi mit den Tasten, wie ein Spieler, über cgb-acid2 und dmg-acid2,
deren Bild stillsteht: "wie vorher" wird pixelgenau geprüft, VRAM, Sprites und die Zeilenpuffer
werden zurückgelesen. Etwa 100 Prüfungen in 8 Gruppen (`--only RE` wählt Gruppen); Exit-Status 1,
wenn eine fehlschlägt; wenige Sekunden.

| Gruppe | Was gelten muss |
|---|---|
| still | das Bild des ROMs steht still; die Sprite-Zellen sind eine Kopie der BG-Kacheln |
| menu | offen: die 8 Kachelbilder der Seite in den Sprite-Zellen, 32 Kachel-Sprites, Sprites in jeder Zeile an; geschlossen: Bild, Sprite-Zellen und Sprite-Bit pro Zeile wie vorher |
| pages | Rechts geht durch alle Kacheln und wieder zur ersten Seite |
| submenus | Display, Options, Speed, Keys: solange die Liste steht, sind die Kachel-Sprites weg und die Sprite-Zellen des Spiels zurück; B führt zu den Kacheln |
| language | die Kachel Lang schaltet durch die 5 Sprachen und zurück, jede zeichnet andere Namen |
| modes | L+Links durch Full, 4:3, 10:9 und zurück auf Normal: Normal wie vorher, die 16 einfarbigen Kacheln und der VRAM der Menüschrift (beide unter dem Speicher des Vollbilds) wie vorher |
| menu-full | das Menü aus dem Vollbild: Kacheln vollständig; geschlossen: Vollbild wie vorher; L+Links zurück auf Normal wie vorher |
| screen-setting | Display -> Screen auf Full und zurück auf Normal über das Menü: wie mit L+Links |

Nach jeder Änderung an ui.c, am Ein- und Ausstieg in fullscreen.s, an den Sprite- oder
Fensterregistern in lcd.s oder an der VRAM-Aufteilung ausführen. Er findet die beiden Fehler von
v0.30.1 bis v0.31.0 (ein Raster aus Marken bzw. Punkte statt Bild im Normalbild nach dem Vollbild)
in Builds, die sie haben.

## Stack-Reserve (nach jeder Änderung ausführen, die IWRAM-Code oder -Daten hinzufügt)

    python3 tools/gbtest/stackcheck.py --emu satoru.gba --elf satoru.elf \
        --roms tools/gbtest/roms --out tools/gbtest/out/stack --game pfad/zu/spiel.gbc

Der IWRAM ist fast voll, und .bss endet knapp unter dem User-Stack. Der tiefste Stack im normalen Spiel ist
der VBlank-Handler, der im System-Modus auf dem Stack der Emulationsschleife läuft (etwa 300 Bytes). Unter
dem Ende von .bss liegt CHR_DECODE, die Tabelle zum Dekodieren der Tiles; ein Stack, der sie erreicht, lässt
Tiles falsch dekodieren, bis eine Prüfmarke einen Neuaufbau auslöst. Bis 2026-11-01 lief der Stack um bis zu
168 Bytes darüber (24 Bytes mehr IWRAM ließen cpu_instrs scheitern); selten laufender Code im ROM hat das
behoben und 80 Bytes Reserve gelassen. Die Prüfung geht jeden Befehl echter Abläufe einzeln durch
(cpu_instrs, Schnellspeichern/-laden, jedes `--game`), meldet den tiefsten Stack und wo er auftrat, und
schlägt bei weniger als `--min-spare` Bytes (32) fehl. Code, der höchstens ein paar Mal pro Frame läuft,
gehört in .text (ROM) statt in den IWRAM.

## Test-ROM für Sprites pro Zeile

`testroms/objl/` enthält ein Game-Boy-Test-ROM für Sprites pro Zeile (lcd.s, „Per-line sprites“). Es bewegt
die Sprites 0-2 in jeder Zeile aus dem STAT-HBlank-Interrupt, wie der Musikspieler von Polished Crystal,
mit Abschnitten an einfarbigen BG-Balken, an den Bildrändern und mit 1-Zeilen-Lücken; `objl4` schreibt
zusätzlich in jeder Zeile ein 4. Sprite, was Sprites pro Zeile abgeschaltet lassen muss. `build.sh` braucht
rgbds (`rgbasm`); `check.py` lässt beide ROMs auf mGBAs GB-Kern und auf jedem angegebenen Build laufen und
listet pro Abschnitt die Zeilen, die ein Build verpasst oder zu viel zeichnet:

    tools/gbtest/testroms/objl/build.sh
    python3 tools/gbtest/testroms/objl/check.py satoru.gba [andere.gba ...]

Ein normaler Build liegt in mGBA eine Zeile daneben: Der GBA zeichnet Sprites eine Zeile im Voraus, die DMA
pro Zeile kopiert die Einträge also 2 Zeilen früher (`OBJL_LEAD`), während mGBA den OAM beim Zeichnen der
Zeile liest. Für den Vergleich in mGBA eine Kopie mit `#define OBJL_LEAD 1` in lcd.s bauen. Auf echter
Hardware ist Zeile 0 der Sprite-Kachel rot und die übrigen blau: Ein richtiger Build zeigt rote Balken wie
ein Game Boy, einer, der eine Zeile zu spät kopiert, blaue, und einer, der eine Zeile zu früh kopiert,
verliert die Spalten der Zeile 0.

## Vollbild

`runtests.py` und `profile.py` nehmen `--screen 1` (2: 4:3, 3: 10:9) für den Vollbildmodus
(fullscreen.s) und `--fsrate N` (0 Auto, sonst wird jedes N-te Frame gezeichnet); mit
`profile.py --redraw` zeichnet jedes gezeichnete Frame alle Zeilen (Kosten eines ganzen Bildes). In einem Vollbildlauf
halten die Screenshot-Tests nur den Hash des Bildes fest (Status `SHOT`; die Referenzen sind 160x144),
und `diffruns.py` listet die Screenshots, die sich zwischen zwei Läufen unterscheiden. Welche Frames
Auto zeichnet, hängt von der Geschwindigkeit ab: Bilder zwischen Builds daher mit `--fsrate 1`
vergleichen; Tests, die langsamer als Echtzeit laufen (blarggs Sound-Tests), können trotzdem ein Frame
auseinander liegen. `stackcheck.py` nimmt Vollbild-Läufe von selbst dazu.

## Hi-Colour-Schnellpfade

    python3 tools/gbtest/hicolourtest.py --emu satoru.gba --elf satoru.elf --out tools/gbtest/out/hic

Hi-Colour-Bilder schreiben 16 Farben je Zeile mit HL=$FF69 aus einer Tabelle, auf die SP zeigt; lcd.s
bringt Folgen solcher Schreibzugriffe direkt in die Paletten (`_D1h`, `_C1h`, `_36h`: pop de / ld (hl),e /
ld (hl),d und die Formen mit BC, sowie ld (hl),n). Der Test baut 20 kleine CGB-ROMs, eines je Form, mit
der Tabelle an gerader oder ungerader Adresse und über 4-KB-Grenzen und der Routine im ROM oder ins WRAM
kopiert, und führt jede Folge zweimal aus einem gesicherten Zustand aus: wie gebaut und mit den normalen
POP- / LD-(HL),n-Handlern in der Opcode-Tabelle. GB-Register, Zyklen, Zeile, BCPS, Paletten, WRAM, HRAM
und VRAM müssen danach gleich sein (100 Einträge je ROM, `--entries N`; `--kinds ABCDN` wählt die Formen).
Ein Build ohne `_C1h` wird nur mit Form A getestet, einer ohne `_36h` ohne N. Nach jeder Änderung an
diesen Pfaden, an FF69_W / FF69_W_write oder an der Zeilenphase, in der Palettenschreiben gespeichert
wird, ausführen.

## Profiling

Exaktes Taktprofil (jeder ARM-Befehl einzeln ausgeführt und gemessen):

    python3 tools/gbtest/profile.py --emu satoru.gba --elf satoru.elf \
        --rom spiel.gb [--skip GBFRAMES] [--frames GBAFRAMES] [--annotate SYMBOL ...]

## Warteschleifen

In welchen Schleifen ein Spiel wartet, ermittelt am Referenzkern (gbref `idlescan`: jeder Befehl wird
angesehen), und ob Satoru sie noch ausführt:

    python3 tools/gbtest/idlescan.py ROM_ODER_ORDNER... --out ORDNER [--jobs N] \
        [--pathfinder pathfinder.json] [--emu satoru.gba --elf satoru.elf]

Jedes Spiel läuft ab dem Einschalten in Blöcken von 600 GB-Frames: das start-a-Skript, dann wechselnde
Eingaben (Laufen, A hämmern, keine, Rennen und Springen, Start, Zufallstasten), bis vier Blöcke in Folge
keine neue Schleife bringen (mindestens 10, höchstens 30 Blöcke). Eine Schleife ist ein Rücksprung und sein
Ziel; Schleifen sind verschachtelt, Interrupt-Routinen haben eigene. Jeder Durchlauf wird mit dem davor
verglichen: Leerlauf (nur die Uhren haben sich geändert), Zähler (ein Register oder eine Zelle läuft),
linear (geht in festen Schritten durch den Speicher: Kopieren, Füllen), Arbeit.

`ORDNER/summary.txt`:

- je Spiel der Anteil der GB-Zeit in Warteschleifen (`idle%`), ihr Anteil an den ausgeführten Befehlen
  (`ins%`: das, was einen Emulator kostet), nach Klasse (A: wartet auf LY/STAT/Timer/Seriell/IF oder darauf, dass
  VRAM ein Schreiben annimmt, B: auf eine Zelle, die eine Interrupt-Routine schreibt, C: Zähler, D: Warten
  mit mitlaufendem Zähler, E: Tasten, I: bis eine Interrupt-Routine sie aus der Schleife nimmt, ?: nie
  verlassen und liest nichts, was sie benennt; M: lineare Schleifen, getrennt geführt), HALT und
  Interrupt-Routinen, der höchste Block;
- jede Schleife ab 1 %: ihr Code (die Befehle eines Durchlaufs, ein aufgerufenes Unterprogramm in
  Klammern), was sie beendet (`LY 8b>8c` oder die Zelle samt Interrupt-Routine und
  Befehl, der sie schreibt), wo sie läuft, Eintritte pro Frame, Durchläufe pro Eintritt, IME, ihr
  schwerster Block;
- die Sicherheitsprüfung (aus mit `--no-verify`): der schwerste Block jeder Schleife läuft ab einem
  gespeicherten Maschinenzustand einmal unverändert und einmal mit gbrefs `idleskip` auf dieser Schleife (ihre
  sich wiederholenden Durchläufe werden bis zum nächsten Ereignis des Kerns nicht ausgeführt; ein Zähler wird
  nachgerechnet), und der Hash der ganzen Maschine wird alle 60 Frames verglichen. Gleich: sicher
  überspringbar (`safe%` je Spiel). Verschieden: Klasse X, keine Warteschleife (eine Schiebe- oder
  Multiplizierschleife, die wie ein Zähler aussah). „Nothing left out“: nicht bewiesen (ein HALT darin, oder
  ein Durchlauf ist länger als die Abstände zwischen den Ereignissen);
- mit `--emu`/`--elf`: Satoru spielt dieselben Eingaben bis zu den Blöcken, in denen die Schleifen am
  schwersten wiegen (bis zu 4), und über 60 GB-Frames werden die Befehle, die Satoru in jeder Schleife
  ausführt (`gbtrace`), denen des Referenzkerns (`pclog`) gegenübergestellt. `open%` ist der Teil von
  `ins%`, den Satoru noch ausführt; die Liste „open“ reiht diese Schleifen über alle Spiele. Etwa 10 s
  pro Spiel zusätzlich. Nötig sind `DEVKITARM` (für `arm-none-eabi-nm`) und `build/gbaharness`: idlescan
  prüft das vor dem Scannen. Ein Abgleich, der scheitert, steht als „Satoru: ERROR“ im Status des Spiels,
  und der Exit-Status ist dann 1 (wie bei einem Spiel, das nicht lief);
- die Schleifenformen (Befehle ohne Operanden) nach Zahl der Spiele.

`--pathfinder DATEI` nimmt die Wege ins Spiel aus der Pathfinder-Liste der Sammlung (nicht im Repository;
`{id: {name, sha1, model, wayin}}`, `wayin` eine Liste aus `[GB-Frame, Tasten, gehaltene Frames]` zwischen
Frame 1200 und 4200): Ein dort per SHA-1 gefundenes Spiel läuft auf dem Modell der Liste, bis Frame 1200
ohne Eingabe, dann mit seinem eigenen Tastenplan oder ohne einen mit Start und A im Wechsel; die Blöcke ab
Frame 4200 sind Spiel.

`ORDNER/<spiel>.json` enthält alle Schleifen und die Blöcke. Ohne ROM schreibt `idlescan.py --out ORDNER`
`summary.txt` neu über alle `<spiel>.json` im Ordner (nach Läufen mit je einem Spiel). `idlescantest.py --out ORDNER` prüft die
Messung an einer selbst gebauten ROM mit je einer Schleife jeder Klasse (Exit-Status 1, wenn eine nicht
wie geschrieben gefunden wird); nach jeder Änderung an gbrefs idlescan oder an den Klassen ausführen.

Was ein Lauf über eine Sammlung von 3.268 ROMs gefunden hat, steht in
[idlescan-results.de.md](idlescan-results.de.md).

## Hinweise zu Satoru im Test

- Satoru führt schon während des Einblendens des ROM-Menüs (`run(0)`) GB-Code aus, vor `run(1)`. Der
  Testlauf beobachtet ab vor dem ersten GB-Befehl; Tests können in ihren ersten Frames fertig sein.
- Weil `run(0)` das GB-Frame neu startet, hängt die beim Start vergehende GB-Zeit von der GBA-Geschwindigkeit
  ab. Jeder Build ist deterministisch, aber ein Test kann zwischen Builds ein, zwei GB-Frames versetzt
  landen; `diffruns.py` vergleicht daher belegte Takte pro GB-Frame statt Summen.
- Tests laufen in Satorus normalem (gebremstem) Modus, wie auf Hardware. Der ungebremste Modus
  (`novblankwait`, L+Start) wird nur von `run()` zurückgesetzt, muss also nach dem Start von `run(1)`
  gesetzt werden; ob er für das GB sichtbares Verhalten ändert, ist nicht geprüft.

## Harness-Protokoll

`build/gbaharness ROM.gba` liest Befehle von stdin und beantwortet jeden mit Ausgabezeilen, gefolgt von `ok`.
Siehe den Kommentar am Anfang von `gbaharness.c`; `harness.py` stellt es für Python bereit.

Neben Frames, Tasten, Speicherlesen und Bildschirmfotos führt es einzelne Befehle aus (`step`, `until`,
`trace`, `watch`) und hält bis zu 16 Maschinenzustände im Speicher (`ssave N` / `sload N`; die
Batterie-Speicherdatei gehört nicht dazu). So kann ein Test für einen Tastendruck mehrere Frames
ausprobieren und zum besten zurückgehen.
