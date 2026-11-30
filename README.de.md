# Satoru

<p align="center">
  <img src="docs/satoru_logo.png" alt="Satoru" width="92">
</p>

[English](README.md) | **Deutsch** | [Español](README.es.md) | [Français](README.fr.md) | [Italiano](README.it.md)

**Aktuell: v0.9-rc1** – [Release-Notes](RELEASE_NOTES.md#deutsch) (English, Deutsch, Español, Français, Italiano)

Satoru ist ein Game-Boy- und Game-Boy-Color-Emulator für den Game Boy Advance, Version 0.9-rc1. Ziel ist
hohe Kompatibilität, ohne den GBA langsamer zu machen: Jede Änderung wird in Rechenzeit gemessen.
Pixelgenaue Darstellung ist kein Ziel.

## Funktionen

### Speichern
- **Spielstände überstehen das Ausschalten**: Das Cart-RAM des laufenden Spiels wird direkt in den
  GBA-SRAM geschrieben (bis 8 KB immer, 32 KB bei 64 KB GBA-SRAM). Wo das nicht geht (32 KB Cart-RAM mit
  32 KB GBA-SRAM), packt ein Auto-Save den Spielstand, sobald das Spiel sein Cart-RAM nach dem Schreiben
  abschaltet, wie Pokémon nach dem Speichern.
- **Japanisches Pokémon Kristall (MBC30, 64 KB Cart-RAM)** bekommt einen eigenen Speichermodus: Sein
  Cart-RAM ist der 64-KB-GBA-SRAM selbst. Nur wenn es das einzige Spiel im ROM ist (keine Sammlung, kein
  Pogoshell), der GBA-SRAM 64 KB groß ist und keine Spielstände anderer Spiele darin liegen. Für dieses
  Spiel gibt es keine Savestates, und Einstellungen und die gestellte Uhr gelten nur bis zum Ausschalten
  (die Uhr springt deshalb bei jedem Start).
- **`tools/satorusave.py`** überträgt Spielstände zwischen dem GBA-Spielstand und normalen
  Game-Boy-Spielständen (echte Module, EverDrive GB, Emulatoren), bei Modulen mit Uhr einschließlich der
  MBC3-Uhr (48-Byte-Block nach BGB/VBA-M/mGBA-Format).
- **Repro-Module ohne Batterie**: der eigene Build `satoru_batteryless_carts.gba` legt das GBA-SRAM
  zusätzlich im Flash-ROM des Moduls ab und kopiert es beim Einschalten zurück. Er schreibt beim Öffnen und
  Schließen des Menüs (mit Nachfrage: A ja, B nein), nach einem Quicksave sowie bei Ruhemodus, Neustart und
  Beenden, jeweils nur wenn sich etwas geändert hat. Select+Hoch+B beim Einschalten startet ohne den
  Spielstand. Ohne Flash-Chip speichert er wie der normale Build.

### MBC3-Uhr (Pokémon Gold, Silber, Kristall und Hacks wie Prism)
- Vollständige Uhr: stellbar und anhaltbar, mit den Überträgen echter Hardware, 9-Bit-Tageszähler und
  Überlauf-Bit. Sie läuft auf emulierter Zeit, Spiele messen sie also mit ihrem eigenen Timer.
- Start aus der Uhr des GBA-Moduls (Tage seit 2000 als Tageszähler). Was ein Spiel selbst einstellt, wird
  im Spielstand gespeichert (für die letzten zwei Spiele) und beim nächsten Start samt der vergangenen
  Zeit wiederhergestellt.

### Bild
- **SGB-Farbbereiche**: ATTR_BLK, ATTR_LIN, ATTR_DIV und ATTR_CHR; die vier SGB-Paletten erscheinen auf
  Hintergrund, Fenster und Sprites.
- **Anzeige -> GBC-Farben: GBA / GBC-LCD**: GBC-Farben wie auf dem GBC-Display (weniger gesättigt).
- **Anzeige -> Bild: Normal / Vollbild / Vollbild 4:3 / Vollbild 10:9**: *Vollbild* füllt den ganzen
  GBA-Bildschirm (240x160); *Vollbild 4:3* ist 213x160 in der Mitte mit schwarzen Rändern an den Seiten;
  *Vollbild 10:9* hat die Form des Game-Boy-Bildschirms, 177x160, in beide Richtungen gleich skaliert. In
  allen dreien wird das Bild per Software in eine Bitmap gezeichnet, doppelt gepuffert (kein Bildreißen),
  und nur geänderte Zeilen werden neu gezeichnet. Geschwindigkeit
  im Vollbild (Auto, je Spiel 10.000 Bilder mit festem Tastenplan, aus der Auslastung der GBA, 58 Spiele):
  im Mittel 94,9 % (v0.30.0: 89,7 %; Normalmodus 97,8 %), 41 der 58 in Echtzeit (v0.30.0: 28), darunter
  Pokémon Gold, Blau und Kristall, Polished Crystal, Link's Awakening DX, Tetris, Donkey Kong Country, Rayman,
  Mario Tennis und Beach'n Ball. Die langsamsten sind auch im Normalmodus langsam: Alone in the Dark: The New
  Nightmare 59 %, European Super League 68 %, F-1 World Grand Prix II 69 %.
- **Anzeige -> Vollbild, Bilder/s: Auto / 60 / 30 / 20 / 15**: wie oft das Vollbild ein Bild zeichnet. Auto
  zeichnet jedes 2. Bild, solange das Spiel mithält, und jedes 4., wenn es zurückliegt. Weniger Bilder
  lassen dem Spiel mehr Zeit (Pokémon Gold beim Spielen: 67 % bei 60, 88 % bei 30, 92 % bei 20, 93 % bei 15
  und mit Auto; Normalmodus 98 %).
- **Anzeige -> Vollbild, Zeilenpal.: AN / AUS** (standardmäßig an):
  Hintergrundpaletten, die sich von Zeile zu Zeile ändern, auch im Vollbild wie im Normalmodus
  (Hi-Colour-Bilder wie die Logos von LEGO Racers, das Intro von Mickey's Racing Adventure, die
  Zwischensequenzen von Croc 2). Aus: höchstens zwei Farbsätze pro Bild.
- **Automatische Farben für Game-Boy-Spiele**, pro Spiel gewählt wie auf einem echten Super Game Boy: die
  eigene SGB-Palette des Spiels (26 Titel wie Tetris 3-A oder Link's Awakening 1-E, erkannt am Titel im
  Spielkopf, also alle Versionen und Regionen), sonst die Empfehlung aus Nintendo Power (21 Titel), sonst
  die Game-Boy-Color-Palette des Spiels (nur Nintendo-Spiele, wie auf dem GBC), sonst die SGB-Standardpalette
  1-A. Kein Spiel startet in Graustufen. Spiele mit eigenen SGB-Farben senden diese selbst.
- **Anzeige -> Palette**: alle Paletten (u. a. Pea Soup, Graustufen, die 32 SGB-Sets 1-A bis 4-H, die
  GBC-Spielpaletten) in Seiten; Links/Rechts blättert um, B kehrt zur vorher eingestellten Palette zurück. Die Wahl ersetzt die automatische und wird für
  dieses Spiel im Spielstand gespeichert (für die letzten 8 von Hand gewählten Spiele); wer wieder die
  automatische wählt, entfernt sie.
- **Eigene Paletten**: Die letzten drei Einträge der Palettenliste, *Eigene 1-3*, gehören dir. A öffnet
  einen Editor mit den Farben für Hintergrund, Sprites 1 und Sprites 2 (je vier): Mit dem Steuerkreuz eine
  Farbe wählen, A ändert sie (Links/Rechts: Rot, Grün, Blau; Hoch/Runter: 0-31, gehalten wiederholt), und
  das Spiel dahinter zeigt das Ergebnis. Eine neue beginnt als Kopie der vorher gezeigten Palette; jede
  Änderung wird im Spielstand gespeichert.
- Schreibzugriffe auf Hintergrundpaletten, während eine Zeile gezeichnet wird (Mode 3), werden wie auf
  echter Hardware ignoriert (Rennfarben von LEGO Racers).
- Paletten pro Zeile für DMG- und GBC-Spiele, Sprites pro Zeile, Sprites verlängern Mode 3.
- Mehrere OAM-DMAs in einem Bild zeigen ihre Sprites in Bändern, jeweils auf den Zeilen, für die sie geladen
  wurden (Moorhuhn 2 lädt seine Sprites dreimal pro Bild).

### Menü
Das Menü öffnet sich mit Select+L (zuerst L halten, dann sieht das Spiel kein Select); B schließt es wieder. Das Spiel wird dahinter schwarz ausgeblendet.
Das Hauptmenü besteht aus zwei Seiten mit Kacheln, jede ein Bild mit ihrem Namen darunter: Links/Rechts geht von Kachel zu Kachel und
weiter auf die andere Seite, Hoch/Runter wechselt die Reihe, A öffnet eine Kachel. Die Menüs hinter den Kacheln sind Listen:
Hoch/Runter wählt einen Punkt; A oder Rechts schaltet eine Einstellung zum nächsten Wert, Links zurück zum vorigen; die Schrift
hat einen schwarzen Hintergrund, damit sie lesbar bleibt. In den Anzeige-Einstellungen blendet das Spiel nach jeder Änderung
(Palette, Gamma, Farben) 2 Sekunden lang ein und zeigt das Ergebnis; im Editor für eigene Paletten bleibt das Spiel sichtbar,
die Farben stehen neben seinem Bild. Die Kachel **Credits** nennt die Personen und Projekte, auf denen Satoru aufbaut.

**Tasten im Spiel:** Select+L öffnet das Menü; L+Links schaltet sofort zum nächsten Bildmodus (Normal, Vollbild,
Vollbild 4:3, Vollbild 10:9); R+Select legt einen Quicksave an, R+Start lädt ihn; L+Start schaltet das Tempo
(normal, ohne Bildbremse, Zeitlupe). Solange nur L oder nur R gehalten wird, sieht das Spiel kein Select
und Start, und solange L gehalten wird, kein Links.

**Sprachen:** English (Englisch), Deutsch, Espanol (Spanisch), Francais (Französisch) und Italiano
(Italienisch). Die Kachel *Lang* bzw. *Sprache* (die Weltkugel) wählen und A drücken,
um zur nächsten Sprache zu wechseln. Die Wahl wird im Spielstand gespeichert und gilt für die Namen der Kacheln, die
Menüs Anzeige, Einstellungen, Tempo-Hacks und Tasten samt ihren Werten sowie für die Savestate- und
SRAM-Bildschirme. Die Namen der Farbpaletten bleiben unverändert. Die Menüschrift hat keine Umlaute und
Akzente; sie werden ausgeschrieben (ae, oe, ue) oder weggelassen.

<p align="center">
  <img src="docs/satoru_languages.png" alt="Satoru-Menü auf Englisch, Deutsch, Spanisch, Französisch und Italienisch" width="720">
</p>

### Menüpunkte

| Kachel im Hauptmenü | Funktion |
|---|---|
| Sichern / Laden | Savestates (mehrere pro Spiel, in der GBA-Speicherdatei) |
| Anzeige | Menü *Anzeige*, siehe unten |
| Palette | die Palettenliste aus Anzeige, direkt geöffnet |
| Tasten | *B-Dauerfeuer / A-Dauerfeuer: AUS / AN / mit R*: Dauerfeuer für die Taste; *mit R*: nur solange R gehalten wird; *A-B tauschen*: A und B vertauscht |
| Option | Menü *Einstellungen*, siehe unten |
| Tempo | Menü *Tempo-Hacks*, siehe unten |
| Sprache | English, Deutsch, Espanol, Francais, Italiano |
| SRAM | die Spielstände in der GBA-Speicherdatei; SELECT löscht einen |
| Ruhe | Ruhemodus des GBA; Start+Select weckt ihn auf. Auf Konsolen mit IPS-Display- oder LED-Umbau wecken ihn die Tasten unter Umständen nicht mehr: dort Ruhe nicht benutzen und Auto-Ruhe auf AUS lassen |
| Reset | startet das Spiel neu (bei mehreren Spielen: zurück zur Spielauswahl) |
| Ende | setzt den GBA zurück und verlässt Satoru: zurück ins Menü des Flashmoduls, wo das Modul es unterstützt, sonst startet Satoru neu |
| Credits | die Personen und Projekte, auf denen Satoru aufbaut |

| Anzeige | Funktion |
|---|---|
| Palette | Palette für Game-Boy-Spiele (automatisch oder von Hand, pro Spiel gespeichert; Seiten: Links/Rechts; *Eigene 1-3*: eigene Paletten, A bearbeitet sie) |
| Gamma | Helligkeit der Farben |
| GBC-Farben: GBA / GBC-LCD | kräftig oder wie auf dem GBC-Bildschirm |
| Bild: Normal / Vollbild / Vollbild 4:3 / Vollbild 10:9 | 160x144, 240x160, 213x160 oder 177x160 (siehe Bild oben) |
| Vollbild, Bilder/s: Auto / 60 / 30 / 20 / 15 | wie oft das Vollbild ein Bild zeichnet |
| Vollbild, Zeilenpal.: AN / AUS | Paletten pro Zeile im Vollbild |
| SGB-Palette Nr.: 0-3 | nur SGB-Spiele: 1-3 setzen SGB-Palette 1-3 an die Stelle von Palette 0 (0: wie vom Spiel gesetzt) |

| Einstellungen | Funktion |
|---|---|
| VSync: AN / AUS / ZEITLUPE | auf das GBA-Bild warten, ungebremst laufen oder Zeitlupe |
| FPS-Anzeige | Bilder pro Sekunde auf dem Bildschirm |
| Auto-Ruhe: 5min / 10min / 30min / AUS | Ruhemodus nach so langer Zeit ohne Eingabe (Standard AUS; auf Konsolen mit IPS-Display- oder LED-Umbau auf AUS lassen) |
| A-B tauschen | A und B vertauscht |
| Zustand autom. laden | beim Spielstart den letzten Savestate laden |
| Game Boy: GB / SGB vor GBC / GBC vor SGB / GBC+SGB | *GB*: jedes Spiel läuft als einfacher Game Boy, auch GBC-Spiele; die übrigen wählen für Spiele, die mehrere unterstützen |
| Auto-SGB-Rahmen | den Super-Game-Boy-Rahmen eines Spiels anzeigen |
| Als GBA melden | GBC-Spielen melden, dass sie auf einem GBA laufen (manche bieten dann mehr oder passen die Farben an) |

| Tempo-Hacks | Funktion |
|---|---|
| Doppeltempo: Voll / Halb | *Voll*: GBC-Spiele mit doppeltem Takt bekommen doppelte CPU-Zeit; *Halb*: nur ihre Timer laufen doppelt schnell (weniger GBA-Zeit, das Spiel selbst kann langsamer laufen) |
| LCD-Zeilen-Hack: AUS / Niedrig / Mittel / Hoch | Niedrig/Mittel/Hoch: eine Schleife, die LY mit `cp n` abfragt, beendet die Zeile sofort; jedes Lesen von STAT lässt die Zeit um 0, 32 oder 240 Punkte vorspringen. Warteschleifen enden früher, ungenauer. Wird bei jedem Spielstart pro Spiel gesetzt (einige Spiele bekommen ihn automatisch), nicht gespeichert |
| EWRAM (n. Micro/DS): Normal / Schnell | GBA-Arbeitsspeicher mit 1 statt 2 Wartezyklen (einige % schneller); stürzt auf GB Micro, DS und DS Lite ab; wird nicht gespeichert |

<p align="center">
  <img src="docs/satoru_display.png" alt="Anzeige-Menü von Satoru auf Englisch und Deutsch" width="640">
</p>

### CPU, Timer und Mapper
- JR über $FFFF/$0000, HALT-Bug, EI;DI, Interrupt-Dispatch auf IE, Startwerte der Register.
- Timer-Interrupt zur nächsten Zeilengrenze; DIV läuft innerhalb der Zeile weiter, ein DIV-Schreibzugriff
  startet den Timer-Takt neu.
- HBlank-STAT-Interrupt im HBlank der Zeile, wie auf echter Hardware (Statusleiste von Rayman 2,
  Pokémon Kristall, Croc).
- Tempo-Hacks überspringen das Warten in Schleifen, die LY abfragen (auch `cp n / jr z`, `jp cc` zurück zum
  Lesen, `ld a,(ff00+c)` und Schleifen, die vor LY ein Flag oder STAT-Mode 3 prüfen: Winnie Puuh, Tarzan,
  Antz, Alone in the Dark), STAT (auch über `ld a,(ff00+c)`, `and (hl)` und `and 3 / cp 3`: Mickey's Racing
  Adventure, Fish Files, The New Addams Family) oder ein laufendes HDMA (`and $7F`, `cp $FF`, `rlca`: LEGO
  Racers, Supreme Snowboarding, Donkey Kong Country).
- HBlank-DMA: Ein Block wird in der HBlank seiner Zeile übertragen, wenn das Spiel dort FF55 liest, und
  während VBlank ruht die Übertragung (Farben von Extreme Ghostbusters, A Bug's Life).
- STAT-Interrupt nur bei steigender Flanke: kein Mode-2-Interrupt in der Zeile nach einem LY=LYC-Treffer
  (Montezuma's Return).
- MBC1 Mode 1 und MBC1M, MBC2 mit eingebautem RAM, HuC-1, HuC-3 mit Uhr, MBC3-Uhr, MBC30; MBC5 startet mit
  ROM-Bank 1 (Fort Boyard).
- MBC7 (Kirby Tilt 'n' Tumble, Command Master): Neigungssensor und EEPROM-Spielstand. Das Steuerkreuz neigt
  den Game Boy (allmählich, wie der Sensor), B gibt einen Stoß (Kirby springt); mit gehaltenem R bekommt das
  Spiel das Steuerkreuz (Kirby schaut sich im Level um). In Command Master umgekehrt: das Steuerkreuz geht
  ans Spiel, R + Steuerkreuz neigt.
- MBC6 (Net de Get - Minigame @ 100): zwei ROM- und zwei RAM-Fenster; sein Flash (heruntergeladene
  Minispiele) liest sich leer.
- TAMA5 (Tamagotchi 3) mit Uhr: im Spielstand gesichert und beim Einschalten anhand der Uhr des
  GBA-Moduls nachgeführt, falls es eine hat.
- Sachen-Multicarts (4-in-1 4B-001 bis 4B-009, 8-in-1): ihr verschlüsselter Header und das Boot-Logo,
  das sie prüfen.

## Kompatibilität

Test-ROM-Sammlung [c-sp/game-boy-test-roms](https://github.com/c-sp/game-boy-test-roms) v7.0, ohne
Bildschirm in mGBA ausgeführt (`tools/gbtest/runtests.py`):

| Sammlung | bestanden |
|---|---|
| Blargg | 1/9 |
| Mooneye Test Suite | 47/112 |
| Mooneye (wilbertpol) | 16/116 |
| GBMicrotest | 138/513 |
| SameSuite | 1/78 |
| AGE | 0/47 |
| Mealybug Tearoom | 1/35 |
| cgb-acid2 / dmg-acid2 | 0/2 |
| MBC3 tester | 1/1 |
| rtc3test (MBC3-Uhr) | 1/3 |
| **Gesamt** | **206/916** |

Gemessen mit v0.9-rc1; die Ergebnisse sind dieselben wie in v0.12a bis v0.32.0.

Blargg cpu_instrs besteht. Die meisten übrigen Tests brauchen taktgenaues Timing innerhalb einer Zeile,
das Satoru zugunsten der Geschwindigkeit nicht nachbildet. Bei rtc3test bestehen alle Logikprüfungen;
die Zeitmessungen liegen um eine DIV-Periode (15,6 ms) daneben, weil der Timer an Zeilengrenzen nachlädt.

**Spiele**: 224 Game-Boy- und Game-Boy-Color-Spiele (auch Hacks wie Pokémon Prism) liefen je 10.000 Bilder
im Normalmodus und im Vollbild mit festem Tastenplan, parallel zu mGBAs Game-Boy-Kern. Keines hängt. Tempo
im Normalmodus: im Mittel 94 %, 153 Spiele mit 95 % oder mehr, 23 unter 80 %; im Vollbild im Mittel 81 %. Am
langsamsten sind Hi-Colour-Spiele: The Fish Files 57 %, Deadly Skies 57 %, The New Addams Family 60 %, Alone
in the Dark: The New Nightmare 67 %. Pokémon Polished Crystal lief 83 Szenarien mit bis zu 60.000 Bildern
(etwa 21 Stunden Spielzeit je Modus): im Mittel 98 % im Normalmodus, 89 % im Vollbild; die dabei
geschriebenen Spielstände laden in mGBA.

**Kompletter Spieletest (v0.9-rc1)**: 1.922 ROMs (1.145 Game Boy, 350 mit Super-Game-Boy-Unterstützung,
427 Game Boy Color; lizenziert, inoffiziell, Hacks und Multicarts) liefen je 20.000 Bilder im Normalmodus und
im Vollbild, neben mGBAs Game-Boy-Kern. Bewertet nach Tempo (sehr gut ≥ 98 %, gut ≥ 92 %, spielbar ≥ 80 %,
eingeschränkt ≥ 60 %, darunter kaum spielbar):

| Bewertung | Normal | Vollbild |
|---|--:|--:|
| sehr gut | 1.737 | 1.306 |
| gut | 85 | 341 |
| spielbar | 54 | 187 |
| eingeschränkt | 37 | 72 |
| kaum spielbar | 4 | 10 |
| nicht spielbar (hängt) | 5 | 6 |

Median-Tempo 100 % im Normalmodus, 99,5 % im Vollbild; Game-Boy-Color-Spiele im Mittel 98 % und 90 %. Unter
den hängenden ist Turok 3 im Vollbild (Bild 6062) das einzige echte Spiel; die übrigen sind ein Kopierer-BIOS,
defekte Dumps und ROMs, die auch mGBA nicht lädt. Gemessen im Test-Harness, nicht auf echter Hardware. Alle
Spiele einzeln: [docs/satoru_spieletest.html](docs/satoru_spieletest.html) (herunterladen und im Browser öffnen) oder als
aufklappbare Liste im [englischen README](README.md#compatibility).

### Bekannte Probleme: Achtung vor falschen Einstellungen

Einige Menü-Einstellungen tauschen Genauigkeit oder Tempo gegen etwas anderes. Falsch gesetzt sieht ein Spiel
kaputt oder langsam aus, obwohl Satoru es mit den Standardwerten gut ausführt:

- **Vollbild, Bilder/s: 60 oder 30** (Standard *Auto*): Das Vollbild zeichnet dann jedes Bild bzw. jedes 2.
  in Software. Spiele, die viel scrollen, werden deutlich langsamer: Pokémon Prism läuft beim Laufen mit 60
  nur etwa 75 % schnell, mit Auto 97 %. *Auto* lassen, solange ein Spiel nicht schnell genug ist.
- **VSync: AUS** (auch per **L+Start**): Das Spiel läuft so schnell es kann, meist zu schnell. *ZEITLUPE*
  halbiert das Tempo. Nochmals L+Start oder im Menü *AN*.
- **Doppeltempo: Halb**: GBC-Spiele im doppelten Takt bekommen nur die halbe Rechenzeit und können langsamer
  laufen.
- **LCD-Zeilen-Hack: Niedrig/Mittel/Hoch**: Warteschleifen enden früher, ungenauer. Nur für Spiele, die es
  brauchen.
- **EWRAM: Schnell**: stürzt auf GB Micro, DS und DS Lite ab.

Verhält sich ein Spiel seltsam, zuerst diese Einstellungen mit den Standardwerten vergleichen.

### Noch nicht auf echter Hardware getestet: Rückmeldung erwünscht

Diese Teile laufen in den Emulator-Tests, auf einer GBA hat sie aber noch niemand ausprobiert:

- **Multiboot** (die Menükachel MBoot: Satoru und das Spiel per Linkkabel an eine zweite GBA senden) mit
  dem neuen Kachelmenü.
- **Batteryless-Speichern** (`satoru_batteryless_carts.gba`): das Schreiben des Spielstands in den Flash-ROM des Moduls.

Wenn du eines davon ausprobierst, sag uns bitte in einem
[GitHub-Issue](https://github.com/Excalica/Satoru/issues), ob es funktioniert, mit Konsole und Modul.

## Bauen

- devkitPro mit den GBA-Werkzeugen (devkitARM) installieren; unter Windows die devkitPro-MSYS2-Shell.
- `make` in diesem Verzeichnis erzeugt `satoru.gba` (Emulator) und `satoru.elf` (mit Debug-Symbolen).

| Befehl | Ausgabe | Für | Unterschied |
|---|---|---|---|
| `make` | `satoru.gba` | alle Module | |
| `make VARIANT=ezo` | `satoru_ezo.gba` | EZ-Flash Omega | Uhr angenommen statt erkannt; Einstellungen werden beim Schließen des Menüs und mit Beenden nicht gespeichert (Neustart speichert sie) |
| `make VARIANT=ezode` | `satoru_ezode.gba` | EZ-Flash Omega Definitive Edition | Uhr angenommen; Rumble über das Modul |
| `make VARIANT=everdrive` | `satoru_everdrive.gba` | EverDrive GBA | Uhr angenommen; ROM-Header SATORU / RTCX |
| `make VARIANT=rumble` | `satoru_rumble.gba` | Module mit Rumble über GPIO | Rumble zusätzlich über GPIO-Pin 3 |
| `make VARIANT=batteryless_carts` | `satoru_batteryless_carts.gba` | Repro-Module mit SRAM, aber ohne Batterie | der Spielstand liegt zusätzlich im Flash-ROM (siehe Speichern); nur dieser Build enthält den Code |
| `make VARIANT=superchis` | `satoru_superchis.gba` | SuperChis / SuperCard mit SuperFW | **Testbuild**: vorerst wie der Standard-Build (Uhr erkannt, Spielcode GMBC) |

Der ROM-Header trägt den Titel `SATORU` und den Spielcode `GMBC` (EverDrive-Build: `RTCX`).

Den Spielcode legt `make GAMECODE=XXXX` fest (4 Zeichen; die Ausgabe heißt dann `satoru_XXXX.gba`).
Flashmodule und Emulatoren können den Speichertyp nach dem Spielcode wählen, und das ROM enthält keine
Speichertyp-Kennung, an der sie ihn sonst erkennen. Einen eigenen Code deshalb erst auf den eigenen
Modulen testen (speichern, ausschalten, wieder einschalten; auch ein Spiel mit 32 KB Cart-RAM und das
japanische Pokémon Kristall) und einen Code wählen, den kein kommerzielles GBA-Spiel verwendet.

### Spielbares ROM erstellen

Ein spielbares ROM ist der Emulator mit angehängtem Game-Boy-ROM:

    cat satoru.gba spiel.gbc > spiel.gba

Unter Windows: `copy /b satoru.gba + spiel.gbc spiel.gba`.

Ohne Kommandozeile: [tools/rombuilder/satoru-rom-builder.html](tools/rombuilder/satoru-rom-builder.html) im Browser öffnen (Doppelklick; läuft
ohne Internet und lädt nichts hoch), die Satoru-Datei und das Spiel auswählen, und die fertige ROM wird gespeichert.
Mehrere Spiele und Namen mit Leerzeichen gehen dort ebenfalls.

`make` erledigt das ebenfalls, auch für mehrere Spiele mit Auswahlmenü:

    make pfad/zu/spiel.gbc [OUT=name.gba]               # -> spiel.gba
    make spiel1.gbc spiel2.gb spiel3.gbc [OUT=name.gba]  # -> compilation.gba

Ein ROM mit dem 512-Byte-Header eines Kopierers davor wird erkannt und startet wie ohne ihn (auch
wenn das Menü eines Flash-Moduls es lädt). Jedes ROM wird auf die Größe aus seinem Header aufgefüllt oder gekürzt; das Ergebnis muss in 32 MB passen.
Dateinamen mit Leerzeichen vorher umbenennen.

## Spielstände

Satoru legt alles im GBA-Spielstand ab (SRAM des Flashmoduls oder Emulators): Savestates und das Cart-RAM
jedes Spiels, LZO-gepackt und über eine Prüfsumme der ersten 16 KB des ROMs gefunden.

| Cart-RAM des Spiels | 64 KB GBA-SRAM | 32 KB GBA-SRAM |
|---|---|---|
| bis 8 KB | direkt geschrieben | direkt geschrieben |
| 32 KB | direkt geschrieben, wenn Savestates und andere Spielstände in die ersten 32 KB passen | beim Öffnen des Menüs (Select+L) gepackt, und durch den Auto-Save, wenn das Spiel sein Cart-RAM abschaltet |
| 64 KB (MBC30) | eigener Modus, siehe oben | nicht unterstützt |

**SuperChis / SuperCard (SuperFW)**: noch nicht auf Hardware getestet. SuperFW hält den Spielstand im SRAM des Moduls und
schreibt ihn mit *Save to SD* im Ingame-Menü oder mit *Direct-Save* auf die SD-Karte (als 128-KB-`.sav`); die
Einstellungen so wählen, dass der Spielstand auf der SD-Karte landet. Rückmeldungen sind willkommen.

**EZ-Flash Omega Definitive Edition**: speichert in FRAM; nach dem Speichern etwa zehn Sekunden warten,
bevor ausgeschaltet wird.

**mGBA** gibt GBA-Spielen 32 KB SRAM. Für 64 KB: Tools -> Game Overrides -> Save type "SRAM 64kB
(bootlegs only)", oder in `~/.config/mgba/config.ini`:

    [override.GMBC]
    savetype=SRAM512

### Spielstände übertragen

    python3 tools/satorusave.py list   SATORU.sav [SPIEL.gbc ...]
    python3 tools/satorusave.py export SATORU.sav SPIEL.gbc SPIEL.sav
    python3 tools/satorusave.py import SATORU.sav SPIEL.gbc SPIEL.sav [--delete-states]

Das Werkzeug braucht das ROM des Spiels und legt beim Import `SATORU.sav.bak` an (mit `--out NEU.sav`
schreibt er stattdessen eine neue Datei). Bei Modulen mit Uhr schreibt der Export den Uhr-Block mit, der
Import übernimmt ihn (`--no-clock` schaltet das ab).

## Testen

`tools/gbtest` führt Satoru ohne Bildschirm in libmgba aus (Einrichtung: `tools/gbtest/build.sh`,
`tools/gbtest/fetch_roms.sh`):

- `runtests.py`: die Test-ROM-Sammlungen; `diffruns.py` vergleicht zwei Läufe samt Rechenzeit.
- `gametests.py`: echte Spiele gegen aufgezeichnete Bilder und mGBAs Game-Boy-Kern.
- `savetest.py`, `satorusave_test.py`, `rtctest.py`, `mbc30test.py`: Spielstände über Neustarts,
  Savestates und das Menü, die MBC3-Uhr und den MBC30-Modus.
- `testroms/sgbattr/sgbattr.py`: SGB-Farbbereiche gegen mGBAs SGB-Kern.
- `stackcheck.py`: Stack-Reserve im IWRAM. `profile.py`: wohin die Rechenzeit geht.

Details in [tools/gbtest/README.de.md](tools/gbtest/README.de.md) (englisch: [README.md](tools/gbtest/README.md))
und [AGENTS.md](AGENTS.md) (englisch).

## Lizenz

Copyright (C) 2026 Excalica

Satoru ist freie Software: Du kannst es unter den Bedingungen der GNU General Public License, wie von der
Free Software Foundation veröffentlicht, weitergeben und/oder verändern, entweder gemäß Version 2 der
Lizenz oder (nach deiner Wahl) jeder späteren Version (GPL-2.0-or-later). Es wird OHNE JEDE GEWÄHRLEISTUNG
bereitgestellt; Einzelheiten in [LICENSE](LICENSE) (englischer Originaltext, der allein verbindlich ist).

Das gilt für Excalicas Änderungen und für Satoru als Ganzes. Die Rechte der Urheber der unten genannten
früheren Projekte bleiben bei ihnen. miniLZO steht ebenfalls unter der GPL (`src/minilzo.107/COPYING`).

---

Arbeitsmittel: Claude Code

Basierend auf der Arbeit von:
- **FluBBa** – Goomba, der ursprüngliche Game-Boy-Emulator für den GBA: http://goomba.webpersona.com/
- **Dwedit** – Goomba Color: https://www.dwedit.org/gba/goombacolor.php
- **Jaga (EvilJagaGenius)** – Jagoomba Color, Fork von Goomba Color (Quellstand 2019-05-04):
  https://github.com/EvilJagaGenius/jagoombacolor
- Beiträge zu Jagoomba Color von **Minucce** (ARM-Assembler), **Sterophonick** (Code-Verbesserungen,
  Simple-Kernel für EZ-Flash Omega), **EZ-Flash** (Quellcode ihrer Goomba-Color-Builds), **Nuvie**
  (Game-Boy-Typ pro Spiel speichern), **Radimerry** (Fixes für Metal Gear Solid: Ghost Babel, Faceball 2000,
  Super Mario Land DX) und **Therealteamplayer** (Graustufen-Palette als Standard für GB-Spiele; seit v0.14a
  starten Game-Boy-Spiele stattdessen mit einer Farbpalette, siehe Bild)
- **Michele Primavera (michyprima)** – MiGoomba, Fork von Jagoomba Color mit CPU-, Grafik-, Mapper- und
  Speicher-Fixes und den Testwerkzeugen in `tools/gbtest`: https://github.com/michyprima/migoomba
- **Michele Primavera (michyprima)** – Maelle, ein Wii-U-Emulator, der vibriert, wenn ein Spiel GPIO-Pin 3
  ansteuert; die Routine dafür (`make VARIANT=rumble`) stammt aus MiGoombas Build für Maelle: https://github.com/michyprima/Maelle
- **Lesserkuma** – batterieloses Speichern in Goomba Color (Flash-Erkennung und -Schreiben für
  Repro-Module, in `make VARIANT=batteryless_carts`): https://github.com/lesserkuma/goombacolor
- **Excalica** – Exjagoombacolor (Auto-Save, MBC3-Uhr, EverDrive-Build):
  https://github.com/Excalica/Exjagoombacolor
- **Endrift** – mGBA, auf dem die Testwerkzeuge aufbauen und mit dessen SGB-Palettentabelle Satorus
  Tabelle abgeglichen wurde: https://mgba.io/
- **Lior Halphon (LIJI32)** – SameBoy, die Tabelle des Super Game Boy mit den Spielen, die eine eigene
  Palette bekommen, und die Erkennung am Titel (Expat-Lizenz): https://github.com/LIJI32/SameBoy
- **Sindre Aamås und das libretro-Team** – Gambatte (libretro), die Liste der SGB-Palettenempfehlungen aus
  Nintendo Power (GPLv2): https://github.com/libretro/gambatte-libretro
- **Nintendo Power** (Zeitschrift, Hefte #62-#83) – die ursprünglichen SGB-Palettenempfehlungen
- **gbdev** – Pan Docs, Referenz für die Farbtabelle des Game Boy Color (nur Nintendo-Spiele):
  https://gbdev.io/pandocs/
- **Markus F.X.J. Oberhumer** – miniLZO, Kompression der Spielstände (GPL, siehe `src/minilzo.107/COPYING`):
  http://www.oberhumer.com/opensource/lzo/
- **c-sp** – Sammlung der Game-Boy-Test-ROMs: https://github.com/c-sp/game-boy-test-roms
- **aaaaaa123456789** – rtc3test (MBC3-Uhr-Test): https://github.com/aaaaaa123456789/rtc3test
- **pret** – Disassemblies von Pokémon Gold/Silber/Kristall, Referenz für das Uhr-Verhalten:
  https://github.com/pret/pokecrystal
