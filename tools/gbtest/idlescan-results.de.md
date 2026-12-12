# Warteschleifen einer Sammlung (idlescan, 12. Dezember 2026)

Was `idlescan.py` (siehe README.de.md, „Warteschleifen“) über eine Sammlung von 3.268 Game-Boy- und
Game-Boy-Color-ROMs gefunden hat. Die ROMs und die Ergebnisse je Spiel gehören nicht zu diesem Repository;
diese Seite enthält die Gesamtzahlen.

## Der Lauf

- 3.268 ROMs: eine Hauptliste mit 3.222 und, zuletzt gelaufen und getrennt gezählt, 46 Sachen-Module.
- Jedes Spiel auf dem Modell und mit den Tasten seines Pathfinder-Plans (`--pathfinder`), in Blöcken von
  600 GB-Frames, bis vier Blöcke keine neue Schleife mehr bringen; Sicherheitsprüfung an; Satoru-Abgleich
  an (`--emu`/`--elf`) gegen Satoru im Stand von Commit e26acef, derselbe Build für den ganzen Lauf. Alles
  andere auf den Vorgaben.
- 38,4 Kernstunden für die Hauptliste. Das Werkzeug hat sich während des Laufs geändert (seine Commits vom
  11. und 12. Dezember bis 8c5bff4); Spiele, die eine Änderung betreffen konnte, liefen neu.
- Die Zahlen unten hat das Skript des Laufs aus den JSON-Dateien je Spiel gerechnet, mit den Formeln der
  Zusammenfassung von `idlescan.py`.

16 Spiele der Hauptliste laufen am Referenzkern nicht und fehlen in den Gesamtzahlen, alle unlizenziert:
9 bleiben von Anfang bis Ende in einer Schleife, 6 stehen dauerhaft im HALT, und eines hängt den Kern
selbst auf (die Überwachung von gbref beendet es). Es bleiben 3.206.

## Gesamtzahlen (3.206 Spiele)

| | Mittel | Median |
|---|---|---|
| Zeit in Warteschleifen (`idle%`) | 32,4 % | 20,9 % |
| Befehle in Warteschleifen (`ins%`) | 37,6 % | 37,3 % |
| davon in Schleifen, die die Sicherheitsprüfung bestanden haben (`safe%`) | 30,9 % | 22,1 % |
| davon führt Satoru noch aus (`open%`, 3.136 Spiele im Abgleich) | 10,6 % | 5,0 % |
| Zeit im HALT | 31,9 % | 28,8 % |

- `idle%` ab 50 %: 1.123 Spiele; ab 20 %: 1.612; unter 5 %: 1.048.
- `open%` ab 20 %: 489 Spiele; ab 5 %: 1.565; unter 1 %: 462.
- 82,0 % der Befehle in Warteschleifen stecken in Schleifen, die die Sicherheitsprüfung bestanden haben.

Die Sicherheitsprüfung über alle Warteschleifen: 19.997 kamen gleich heraus, bei 8.913 wurde nichts
ausgelassen (nicht bewiesen: ein Durchlauf ist länger als die Abstände zwischen den Ereignissen des Kerns,
oder ein HALT steckt darin), keine wich ab, 34.582 wurden nicht geprüft (kleine Schleifen jenseits der
zwölf, die je Spiel geprüft werden). 2.860 Schleifen, die wie Zähler aussahen, sind durchgefallen (Klasse
X: im Mittel 0,2 % der Zeit eines Spiels).

Nach Klasse (Schleifen; mittlerer Anteil an der Zeit eines Spiels):

| Klasse | was | Schleifen | Zeit |
|---|---|---|---|
| B | wartet auf eine Zelle, die eine Interrupt-Routine schreibt | 5.885 | 19,4 % |
| A | wartet auf LY, STAT, einen Timer, die serielle Übertragung oder IF | 41.116 | 6,5 % |
| C | Zähler (Verzögerung) | 14.532 | 3,5 % |
| D | wartet und zählt dabei | 1.771 | 2,2 % |
| I | wird von einer Interrupt-Routine herausgeholt | 145 | 0,7 % |
| ? | nie verlassen, liest nichts, was sie benennt | 40 | 0,1 % |
| E | wartet auf eine Taste | 3 | 0,0 % |
| M | linear: kopieren, füllen, summieren (Arbeit, getrennt geführt) | 186.827 | 8,7 % |

1.048 verschiedene Warteformen (Klassen A, B, D, E, I; eine Form sind die Befehle einer Schleife ohne
ihre Operanden; Schleifen ab 0,1 % eines Spiels): 564 davon in mindestens zwei Spielen, 201 in mindestens
fünf, 58 in mindestens zwanzig.

## Die häufigsten Warteformen (Hauptliste)

| Form | wartet auf | Spiele | mittlere Zeit, wo sie vorkommt |
|---|---|---|---|
| `ldh a,[STAT]; and n; jr nz` | LCD-Modus 0 | 1.107 | 1,9 % |
| `ldh a,[LY]; cp n; jr nz` | eine Zeile (meist VBlank) | 848 | 7,5 % |
| `ldh a,[LY]; cp n; jr c` | eine Zeile oder später | 511 | 4,6 % |
| `ldh a,[STAT]; bit 1,a; jr nz` | LCD-Modus 0 | 414 | 1,7 % |
| `ldh a,[$ffnn]; and a; jr z` | Merker einer Interrupt-Routine | 260 | 40,2 % |
| `ldh a,[STAT]; and n; jr z` | LCD-Modus 2 oder 3 | 217 | 2,0 % |
| `ld a,[nnnn]; or a; jr z` | Merker einer Interrupt-Routine | 188 | 43,6 % |
| `bit 1,[hl]; jr nz` | LCD-Modus 0 (hl zeigt auf STAT) | 184 | 2,0 % |
| `ld a,[nnnn]; or a; jr nz` | Merker einer Interrupt-Routine | 183 | 12,8 % |
| `ld a,[nnnn]; and a; jr z` | Merker einer Interrupt-Routine | 149 | 34,2 % |
| `ldh a,[STAT]; and $03; cp $01; jr nz` | LCD-Modus 1 (VBlank) | 113 | 4,1 % |
| `ld a,[nnnn]; and a; jr nz` | Merker einer Interrupt-Routine | 108 | 14,9 % |
| `ldh a,[$ffnn]; or a; jr z` | Merker einer Interrupt-Routine | 97 | 39,5 % |

Zum Vergleich die Zähler: `dec a; jr nz` (die Verzögerung der OAM-DMA-Routine im HRAM) in 2.938 Spielen
mit 0,7 % der Zeit; `nop; nop; nop; dec de; ld a,d; or e; jr nz` in 551 Spielen mit 4,3 %.

## Was Satoru noch ausführt

Die Formen mit den meisten Spielen, in denen Satoru mindestens 0,5 % der Befehle des Spiels in ihnen
ausführt (Spiele; `open%` über diese Spiele summiert, in Punkten):

| Form | Klasse | Spiele | Summe |
|---|---|---|---|
| `ldh a,[STAT]; and n; jr nz` | A | 400 | 646 |
| `ldh a,[LY]; cp n; jr nz` | A | 311 | 901 |
| `dec a; jr nz` | C | 277 | 661 |
| `nop; nop; nop; dec de; ld a,d; or e; jr nz` | C | 271 | 1.183 |
| `ldh a,[$ffnn]; and a; jr z` | B | 214 | 552 |
| `ldh a,[STAT]; bit 1,a; jr nz` | A | 189 | 293 |
| `ld a,[nnnn]; or a; jr z` | B | 174 | 689 |
| `ldh a,[LY]; cp n; jr c` | A | 170 | 487 |
| `ld a,[nnnn]; and a; jr z` | B | 130 | 487 |
| `ld a,[nnnn]; or a; jr nz` | B | 113 | 430 |

Die Spiele mit dem größten `open%`: Game Boy Controller Kensa Cartridge (J) 89,0, Puzznic (J) 88,5,
Fastest Lap (UJ) 87,4, Chacha Maru Panic (J) 86,6, Perfect Dark (UE) 86,4, Spiritual Warfare (U) 85,2,
Fastest Lap (U) 83,7, Tsumego (J) 83,3, Pri Pri - Primitive Princess! (J) 81,7, 4-in-1 Funpak (J) 78,8 und
(UE) 78,7, Twin (J) 78,2, Robocop (U) 77,0, To-Heart Columns (J) 75,7. Bei Perfect Dark verteilt es sich
auf viele Schleifen; bei den anderen steckt fast alles in einer.

## Die Sachen-Module (46)

Alle 46 liefen. 23 haben in mGBA einen Sachen-Mapper (9 MMC1, 14 MMC2); die anderen 23 sind frühe
Sachen-Spiele, die mit dem Mapper aus ihrem Kopf laufen. Mittel und Median: `idle%` 66,7 / 71,7 %, `ins%`
66,9 / 69,5 %, `safe%` 60,1 / 62,7 %, `open%` 11,2 / 6,5 % (44 im Abgleich), HALT 3,0 / 0,0 %. Die
Multicarts 4B-001 bis 4B-006 zeigen am Referenzkern nur das Logo und erreichen ihr Menü dort nicht; ihre
Zahlen sagen deshalb wenig.

## Wie weit die Zahlen reichen

- Der Referenzkern ist der von mGBA. Was er nicht richtig ausführt, ist nicht gemessen: die 16 Spiele oben
  und jedes Spiel, dessen Weg ins Spiel er nicht mitgeht.
- Ein Spiel ist in den Szenen gemessen, in die sein Tastenplan führt. Ein Warten, das erst eine spätere
  Szene hat, bleibt ungesehen.
- `open%` vergleicht je Spiel bis zu vier Szenen von 60 GB-Frames; Satoru spielt dieselben Tasten, aber
  sein Spielzustand kann vom Referenzkern abweichen.
- Schleifen der Klasse „?“ (40) sind Warten, dessen Ende nie kam, oder stehengebliebene Spiele; der Scan
  kann das nicht unterscheiden.
