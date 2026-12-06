# Satoru

<p align="center">
  <img src="docs/satoru_logo.png" alt="Satoru" width="92">
</p>
<p align="center">
  <b>Webseite: <a href="https://satoru-emu.org/de/">satoru-emu.org</a></b><br>
  Funktionen, Spieleliste des Drei-Phasen-Tests, Downloads für jedes Modul und das Video zur Feature-Tour, in fünf Sprachen.
</p>

[English](README.md) | **Deutsch** | [Español](README.es.md) | [Français](README.fr.md) | [Italiano](README.it.md)

**Aktuell: Satoru v0.99-rc1** – [Release-Notes](RELEASE_NOTES.md#deutsch) (English, Deutsch, Español, Français, Italiano)

Satoru ist ein Game-Boy- und Game-Boy-Color-Emulator für den Game Boy Advance, Version 0.99-rc1. Ziel ist
hohe Kompatibilität, ohne den GBA langsamer zu machen: Jede Änderung wird in Rechenzeit gemessen.
Pixelgenaue Darstellung ist kein Ziel.

## Funktionen

### Woher die Funktionen stammen
Satoru baut auf MiGoomba (Michele Primavera) auf, einem Fork von Jagoomba
Color (Jaga), das ein Fork von Goomba Color (Dwedit) ist, hervorgegangen aus Goomba (FluBBa). Der
Emulatorkern (CPU, Speicher, Grafik, Ton, GBC- und SGB-Unterstützung, Menü, Savestates) stammt aus Goomba und
Goomba Color. Die folgenden Funktionen stammen aus den Projekten dazwischen; sie wurden nicht für Satoru
geschrieben:

- **Aus MiGoomba (Michele Primavera):**
  - CPU und Timing: JR über $FFFF/$0000, HALT-Bug, EI;DI, Interrupt-Dispatch auf IE, Startwerte von
    JOYP/SB/IF/DIV, Timer-Interrupt am nächsten Zeilenbeginn mit exaktem TIMA, Sprites verlängern Modus 3.
  - Speicher und I/O: unbenutzte I/O-Bits lesen sich als 1, CGB-Register im DMG-Modus gesperrt, $FF46
    zurücklesbar, OAM-DMA aus dem Echo-RAM und keine veralteten OAM-Lesezugriffe, die DMG-STAT-Schreib-
    eigenheit (Road Rash), $FF beim Lesen von abgeschaltetem Cart-RAM.
  - Mapper: die Korrektur für MBC1 Mode 1, MBC1M, MBC2 mit eingebautem RAM, HuC-1, HuC-3 mit Uhr-Port.
  - Bild: Zeilen-Paletten für DMG und GBC, Zeilen-Sprites, richtige Dirty-Bits bei DMA in die BG-Maps,
    Anzeige-DMAs in jedem Bild neu gestartet, die ganze BG-Map nach einem Reset gezeichnet.
  - Speichern: Cart-RAM wird direkt ins GBA-SRAM geschrieben (Spielstände überstehen das Ausschalten),
    Savestates behalten das OAM, das das Spiel sieht, das Werkzeug zum Umwandeln von Spielständen
    (`tools/satorusave.py`, MiGoombas `goombasave.py`).
  - Tempo: die EWRAM-Tempo-Option, 240 Bytes IWRAM frei (Stack-Korrektur), weniger Aufwand je Zeile.
  - Build: die GCC-14-Korrektur, der Build in einem Durchgang, `make game.gbc` und Sammlungen, die Builds
    für EZ-Flash Omega / Omega DE und ihre CI, die Debug-Optionen PERF_COUNTER und PERF_PROFILE; die
    Rumble-Routine (MiGoombas Build für Maelle).
  - Testen: das Testgerüst in `tools/gbtest`.
- **Aus Jagoomba Color (Jaga und Mitwirkende):** das überarbeitete HDMA (Pokémon Kristall, Donkey Kong
  Country, Shantae), Minucces Paletten-Korrekturen (Kirby's Dream Land DX), Korrekturen für Wario Land DX
  (MBC1-Bankwechsel) und Kirby Tilt 'n' Tumble, radimerrys Korrekturen für Metal Gear Solid: Ghost Babel
  (Lesen von FF4F/FF70), Faceball 2000 (Verzögerung des Seriell-Interrupts) und Super Mario Land DX (Cart-RAM
  beim Start abgeschaltet), der pro Spiel gespeicherte Game-Boy-Typ (NuVanDibe), die Builds für EZ-Flash Omega
  (Sterophonick und EZ-Flash).
- **Aus Lesserkumas Goomba-Color-Fork (mit Erlaubnis verwendet):** Flash-Erkennung und -Schreiben für
  Repro-Module ohne Batterie (`make VARIANT=batteryless_carts`).

Außerdem von Anfang an in Satoru: Auto-Save, die vollständige MBC3-Uhr (stellbar und anhaltbar), DIV zählt
innerhalb der Zeile weiter und ein Schreiben auf DIV startet den Timer-Takt neu, SGB-Farbbereiche,
GBC-LCD-Farben, das gestreckte Bild, der Speichermodus für das japanische Pokémon Kristall und der
EverDrive-Build. Alles Weitere kam in Satoru hinzu.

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
  MBC3-Uhr (48-Byte-Block nach BGB/VBA-M/mGBA-Format). Der Satoru-Multi-Patcher macht dasselbe im Fenster
  (Reiter *Spielstände*).
- **Repro-Module ohne Batterie**: der eigene Build `satoru_batteryless_carts.gba` legt das GBA-SRAM zusätzlich
  im Flash-ROM des Moduls ab und kopiert es beim Einschalten zurück. Er schreibt beim Öffnen und Schließen des
  Menüs (mit Nachfrage: A ja, B nein), nach einem Quicksave sowie bei Ruhemodus, Neustart und Beenden, jeweils
  nur wenn sich etwas geändert hat. Select+Hoch+B beim Einschalten startet ohne den Spielstand. Ohne
  Flash-Chip speichert er wie der normale Build. Der Flash-Code stammt aus Lesserkumas Goomba-Color-Fork.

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
| Uhr | nur Spiele mit Uhr (MBC3, HuC-3, TAMA5): die Uhr des Spiels; Feld für Feld ändern, Uhr des GBA-Moduls übernehmen, +1 Stunde/Tag/Woche, auf 0 setzen, speichern (vor *Speichern* erreicht nichts das Spiel); *GBA-Uhr nutzen: AN / AUS* |

| Anzeige | Funktion |
|---|---|
| Palette | Palette für Game-Boy-Spiele (automatisch oder von Hand, pro Spiel gespeichert; Seiten: Links/Rechts; *Eigene 1-3*: eigene Paletten, A bearbeitet sie) |
| Gamma | Helligkeit der Farben |
| GBC-Farben: GBA / GBC-LCD | kräftig oder wie auf dem GBC-Bildschirm |
| Bild: Normal / Vollbild / Vollbild 4:3 / Vollbild 10:9 | 160x144, 240x160, 213x160 oder 177x160 (siehe Bild oben) |
| Vollbild, Bilder/s: Auto / 60 / 30 / 20 / 15 | wie oft das Vollbild ein Bild zeichnet |
| Vollbild, Zeilenpal.: AN / AUS | Paletten pro Zeile im Vollbild |
| SGB-Palette Nr.: 0-3 | nur SGB-Spiele: 1-3 setzen SGB-Palette 1-3 an die Stelle von Palette 0 (0: wie vom Spiel gesetzt) |
| Design | die Farben des Menüs: Satoru, Berry, Indigo, Glacier, Arctic, Lime, Sunset, Onyx, Gold, Classic (Hoch/Runter zeigt eins sofort, A behält es, B geht zurück) |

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
| Satoru-Rahmen: AN / AUS | ein Rahmen mit dem Satoru-Logo um das Bild von Spielen ohne eigenen SGB-Rahmen (Normalbild; ab Werk AUS) |

| Tempo-Hacks | Funktion |
|---|---|
| Doppeltempo: Voll / Halb | *Voll*: GBC-Spiele mit doppeltem Takt bekommen doppelte CPU-Zeit; *Halb*: nur ihre Timer laufen doppelt schnell (weniger GBA-Zeit, das Spiel selbst kann langsamer laufen) |
| LCD-Zeilen-Hack: AUS / Niedrig / Mittel / Hoch | Niedrig/Mittel/Hoch: eine Schleife, die LY mit `cp n` abfragt, beendet die Zeile sofort; jedes Lesen von STAT lässt die Zeit um 0, 32 oder 240 Punkte vorspringen. Warteschleifen enden früher, ungenauer. Wird bei jedem Spielstart pro Spiel gesetzt (einige Spiele bekommen ihn automatisch), nicht gespeichert |
| EWRAM (n. Micro/DS): Normal / Schnell | GBA-Arbeitsspeicher mit 1 statt 2 Wartezyklen (einige % schneller); stürzt auf GB Micro, DS und DS Lite ab; wird nicht gespeichert |
| ROM-Zugriff: Normal / Schnell | Modul-ROM mit den Wartezyklen, die Spiele benutzen (3 und 1, Prefetch-Puffer an), statt der Einschaltwerte 4 und 2: 2–10 % schneller. Von Anfang an *Schnell* auf Modulen, die beim Einschalten einen Lesetest bestehen; zu langsame Module (SuperCard) bleiben auf *Normal*; wird nicht gespeichert |

<p align="center">
  <img src="docs/satoru_display.png" alt="Anzeige-Menü von Satoru auf Englisch und Deutsch" width="640">
</p>

Die zehn Menü-Designs von Anzeige -> Design (jeweils das Hauptmenü):

<p align="center">
  <img src="docs/satoru_designs.png" alt="Die zehn Menü-Designs von Satoru: Satoru, Berry, Indigo, Glacier, Arctic, Lime, Sunset, Onyx, Gold, Classic" width="800">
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
| Mooneye Test Suite | 48/112 |
| Mooneye (wilbertpol) | 17/116 |
| GBMicrotest | 138/513 |
| SameSuite | 2/78 |
| AGE | 1/47 |
| Mealybug Tearoom | 1/35 |
| cgb-acid2 / dmg-acid2 | 0/2 |
| MBC3 tester | 1/1 |
| rtc3test (MBC3-Uhr) | 1/3 |
| **Gesamt** | **210/916** |

Gemessen mit v0.99-rc1 (210/916, wie v0.91-rc1). v0.12a bis v0.9-rc1: 206/916; seitdem bestehen auch intr_timing (Mooneye und wilbertpol), ei_delay_halt (SameSuite) und ei-halt (AGE).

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
Spiele einzeln: [docs/satoru_spieletest.html](docs/satoru_spieletest.html) (herunterladen und im Browser öffnen) oder in der
Liste hier:

<details>
<summary><b>Alle 1.922 Spiele mit ihren Ergebnissen</b> (zum Öffnen klicken; ein Spiel mit Strg+F / Cmd+F finden)</summary>

| Spiel | Typ | Normal | Vollbild |
|---|---|---|---|
| 10-Pin Bowling (Europa) | CGB | 100,0 % sehr gut | 99,9 % sehr gut |
| 102 Dalmatiens a la Rescousse (Frankreich) | CGB | 99,1 % sehr gut | 97,3 % gut |
| 102 Dalmatiner (Deutschland) | CGB | 99,1 % sehr gut | 97,3 % gut |
| 2097 ROM Pack II (USA) (Test Program) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| 2440 ROM Pack (USA) (Test Program) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| 2nd Space (Sachen 4-in-1 Vol. 6) (Unl) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| 3 Choume no Tama - Tama and Friends - 3 Choume Obake Panic!! (Japan) | DMG | 100,0 % sehr gut | 98,4 % sehr gut |
| 3D Pocket Pool (Europa) | CGB | 81,0 % spielbar | 68,4 % eingeschränkt |
| 4 in 1 (Europa) (4B-001, Sachen-Commin) (Unl) | DMG | 100,0 % sehr gut | 89,2 % spielbar |
| 4 in 1 (Europa) (4B-002, Sachen) (Unl) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| 4 in 1 (Europa) (4B-004, Sachen-Commin) (Unl) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| 4 in 1 (Europa) (4B-005, Sachen-Commin) (Unl) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| 4 in 1 (Europa) (4B-006, Sachen) (Unl) | DMG | 100,0 % sehr gut | 99,8 % sehr gut |
| 4 in 1 (Europa) (4B-007, Sachen) (Unl) | DMG | 100,0 % sehr gut | 99,5 % sehr gut |
| 4 in 1 (Europa) (4B-008, Sachen) (Unl) | DMG | 100,0 % sehr gut | 99,4 % sehr gut |
| 4 in 1 (Europa) (4B-009, Sachen) (Unl) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| 4 in 1 (Europa) (Zh, En) (4B-003, Sachen-Commin) (Unl) | DMG | 100,0 % sehr gut | 99,6 % sehr gut |
| 4-in-1 Funpak (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| 4-in-1 Funpak (USA/Europa) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| 4-in-1 Funpak Vol II (USA) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| 4x4 World Trophy (Europa) | CGB | 100,1 % sehr gut | 87,6 % spielbar |
| 8-in-1 (Sachen) [C] | CGB | 100,1 % sehr gut | 96,2 % gut |
| A-Force (Sachen 4-in-1 Vol. 6) (Unl) | DMG | 100,0 % sehr gut | 99,8 % sehr gut |
| Ace Striker (Japan) | DMG | 100,2 % sehr gut | 88,9 % spielbar |
| Addams Family, The (Europa) | DMG | 100,0 % sehr gut | 99,4 % sehr gut |
| Addams Family, The (Japan) | DMG | 100,0 % sehr gut | 99,4 % sehr gut |
| Addams Family, The (USA) | DMG | 100,1 % sehr gut | 88,6 % spielbar |
| Addams Family, The - Pugsley's Scavenger Hunt (USA) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Adventure Island (USA) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Adventure Island II (USA/Europa) | DMG | 100,2 % sehr gut | 100,1 % sehr gut |
| Adventures of Lolo (USA) | SGB | 99,8 % sehr gut | 99,8 % sehr gut |
| Adventures of Pinocchio, The (USA) | DMG | 100,1 % sehr gut | 100,1 % sehr gut |
| Adventures of Rocky and Bullwinkle and Friends, The (USA) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Adventures of Star Saver, The (USA) | DMG | 100,0 % sehr gut | 99,7 % sehr gut |
| The Adventures of the Smurfs (Europa) | CGB | 82,8 % spielbar | 84,1 % spielbar |
| Aero Star (Japan) | DMG | 100,0 % sehr gut | 99,4 % sehr gut |
| Aero Star (USA) | DMG | 100,0 % sehr gut | 99,4 % sehr gut |
| After Burst (Japan) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Agro Soar (Australia) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Aguri Suzuki F-1 Super Driving (Japan) | DMG | 100,0 % sehr gut | 97,3 % gut |
| Ah Harimanada (Japan) | DMG | 101,5 % sehr gut | 100,9 % sehr gut |
| Akazukin Cha Cha (Japan) | SGB | 100,0 % sehr gut | 97,9 % gut |
| Akumajou Dracula - Shikkokutaru Zensoukyoku (Japan) | SGB | 100,0 % sehr gut | 99,8 % sehr gut |
| Akumajou Special - Boku Dracula-kun (Japan) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Aladdin (Europa) | CGB | 84,2 % spielbar | 72,1 % eingeschränkt |
| Aladdin (SGB Enhanced) (Europa) | SGB | 100,0 % sehr gut | 99,1 % sehr gut |
| Aladdin (USA) | SGB | 100,0 % sehr gut | 99,1 % sehr gut |
| Aladdin (Welt) (Disney Classic Games) (SGB Enhanced) | SGB | 100,0 % sehr gut | 99,1 % sehr gut |
| Alfred Chicken (Europa) | DMG | 100,0 % sehr gut | 97,1 % gut |
| Alfred Chicken (Japan) | SGB | 100,0 % sehr gut | 99,5 % sehr gut |
| Alfred Chicken (USA) | DMG | 100,0 % sehr gut | 97,2 % gut |
| Alfreds Adventure (Europa) | CGB | 95,2 % gut | 93,0 % gut |
| Alice in Wonderland (Europa) | CGB | 98,8 % sehr gut | 92,2 % gut |
| Alien 3 (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Alien 3 (USA/Europa) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Alien Olympics 2044 AD (USA) | DMG | 100,0 % sehr gut | 87,8 % spielbar |
| Alien vs Predator (Japan) | DMG | 100,0 % sehr gut | 99,7 % sehr gut |
| Alien vs Predator - The Last of His Clan (USA) | DMG | 100,0 % sehr gut | 99,7 % sehr gut |
| All Star Tennis 2000 (USA) | CGB | 100,0 % sehr gut | 99,9 % sehr gut |
| All-Star Baseball '99 (USA) | DMG | 100,2 % sehr gut | 99,5 % sehr gut |
| Alleyway (Welt) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Alone in the Dark - The New Nightmare (Europa) | CGB | 63,6 % eingeschränkt | 53,7 % kaum spielbar |
| Altered Space (Europa) | DMG | 100,4 % sehr gut | 94,5 % gut |
| Altered Space (Japan) | DMG | 100,4 % sehr gut | 94,7 % gut |
| Altered Space (USA) | DMG | 100,5 % sehr gut | 94,7 % gut |
| Amazing Penguin (USA) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Amazing Spider-Man 2, The (USA/Europa) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Amazing Spider-Man 3, The - Invasion of the Spider-Slayers (USA) | DMG | 100,0 % sehr gut | 99,7 % sehr gut |
| Amazing Spider-Man, The (USA/Europa) | DMG | 100,1 % sehr gut | 100,1 % sehr gut |
| Amazing Tater (USA) | DMG | 100,0 % sehr gut | 99,2 % sehr gut |
| America Oudan Ultra Quiz (Japan) | DMG | 100,5 % sehr gut | 100,5 % sehr gut |
| America Oudan Ultra Quiz Part 2 (Japan) | DMG | 100,3 % sehr gut | 100,2 % sehr gut |
| America Oudan Ultra Quiz Part 2 (Japan) (Rev 1) | DMG | 100,3 % sehr gut | 100,2 % sehr gut |
| America Oudan Ultra Quiz Part 3 (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| America Oudan Ultra Quiz Part 4 (Japan) | DMG | 100,3 % sehr gut | 99,9 % sehr gut |
| Amida (Japan) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Animal Breeder (Japan) | SGB | 100,0 % sehr gut | 99,3 % sehr gut |
| Animal Breeder 2 (Japan) | SGB | 99,9 % sehr gut | 96,2 % gut |
| Animaniacs (SGB Enhanced) (Europa) | SGB | 100,0 % sehr gut | 100,0 % sehr gut |
| Animaniacs (USA) | SGB | 100,0 % sehr gut | 100,0 % sehr gut |
| Another Bible (Japan) | SGB | 100,0 % sehr gut | 99,9 % sehr gut |
| Anpfiff - Der RTL Fussball-Manager (Deutschland) | CGB | 93,4 % gut | 90,8 % spielbar |
| Ant Soldiers (Sachen) | DMG | 100,0 % sehr gut | 99,5 % sehr gut |
| Antz (Europa) | CGB | 100,0 % sehr gut | 100,0 % sehr gut |
| Antz Racing (Europa) | CGB | 99,1 % sehr gut | 82,5 % spielbar |
| Antz World Sportz (Europa) | CGB | 92,1 % gut | 94,1 % gut |
| Aoki Densetsu Shoot! (Japan) | SGB | 100,0 % sehr gut | 99,6 % sehr gut |
| Arctic Zone (Sachen 4-in-1 Vol. 5) (Unl) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Aretha (Japan) | DMG | 100,1 % sehr gut | 98,2 % sehr gut |
| Aretha II (Japan) | DMG | 97,9 % gut | 90,9 % spielbar |
| Aretha III (Japan) | DMG | 90,4 % spielbar | 78,6 % eingeschränkt |
| Armorines - Project S.W.A.R.M. (Europa) | CGB | 96,9 % gut | 83,8 % spielbar |
| Asterix & Obelix (SGB Enhanced) (S) | SGB | 99,9 % sehr gut | 99,8 % sehr gut |
| Asterix & Obelix Contre Cesar (Europa) | CGB | 100,3 % sehr gut | 94,1 % gut |
| Asterix (Europa) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Asterix - Search for Dogmatix (Europa) | CGB | 100,0 % sehr gut | 96,2 % gut |
| Asteroids & Missile Command (USA) | SGB | 100,0 % sehr gut | 99,9 % sehr gut |
| Asteroids (USA) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Astro Rabby (Japan) | DMG | 100,3 % sehr gut | 100,3 % sehr gut |
| Atlantis - The Lost Empire (Europa, En/Es/It) | CGB | 99,2 % sehr gut | 84,3 % spielbar |
| Atlantis - The Lost Empire (Europa, Fr/De/Nl) | CGB | 99,2 % sehr gut | 84,2 % spielbar |
| Atomic Punk (USA) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Attack of the Killer Tomatoes (Japan) | DMG | 100,0 % sehr gut | 99,6 % sehr gut |
| Attack of the Killer Tomatoes (USA) | DMG | 100,2 % sehr gut | 98,1 % sehr gut |
| Austin Powers - Oh Behave (Europa) | CGB | 73,8 % eingeschränkt | 67,0 % eingeschränkt |
| Austin Powers - Welcome to My Underground Lair (Europa) | CGB | 82,7 % spielbar | 76,3 % eingeschränkt |
| Avenging Spirit (USA) | DMG | 100,0 % sehr gut | 99,6 % sehr gut |
| Ayakashi no Shiro (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Azure Dreams (Europa) | CGB | 96,9 % gut | 91,6 % spielbar |
| B.C. Kid (Europa) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| B.C. Kid 2 (Europa) | SGB | 100,1 % sehr gut | 99,7 % sehr gut |
| Babe and Friends (Europa) | CGB | 99,9 % sehr gut | 99,4 % sehr gut |
| Baby Felix - Halloween (Europa) | CGB | 99,0 % sehr gut | 96,4 % gut |
| Baby T-Rex (Europa) | DMG | 100,0 % sehr gut | 99,7 % sehr gut |
| Backgammon (Europa) | CGB | 100,1 % sehr gut | 100,0 % sehr gut |
| Bakenou TV '94 (Japan) | SGB | 100,5 % sehr gut | 100,3 % sehr gut |
| Bakenou V3 (Japan) | DMG | 99,6 % sehr gut | 99,5 % sehr gut |
| Balloon Kid (USA/Europa) | DMG | 100,0 % sehr gut | 99,3 % sehr gut |
| Bamse (Sw) | DMG | 100,1 % sehr gut | 99,7 % sehr gut |
| Banishing Racer (Japan) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Barbie - Chasse au Tresor Sous-marine (Frankreich) | CGB | 80,3 % spielbar | 66,0 % eingeschränkt |
| Barbie - Game Girl (USA) | DMG | 100,0 % sehr gut | 99,7 % sehr gut |
| Barbie - Meeresabenteuer (Deutschland) | CGB | 80,3 % spielbar | 66,0 % eingeschränkt |
| Barbie - Ocean Discovery (Europa) | CGB | 80,3 % spielbar | 65,9 % eingeschränkt |
| Barbie - Pet Rescue (Europa) | CGB | 92,3 % gut | 88,4 % spielbar |
| Barca Total 2000 (Europa) | CGB | 98,6 % sehr gut | 89,2 % spielbar |
| Bart no Survival Camp (Japan) | DMG | 100,1 % sehr gut | 100,1 % sehr gut |
| Baseball (Welt) | DMG | 100,1 % sehr gut | 97,7 % gut |
| Baseball Kids (Japan) | DMG | 100,1 % sehr gut | 99,3 % sehr gut |
| Bases Loaded (USA) | DMG | 100,1 % sehr gut | 99,3 % sehr gut |
| Bataille Navale (Frankreich) | DMG | 100,3 % sehr gut | 100,3 % sehr gut |
| Batman - Return of the Joker (Japan) | DMG | 100,0 % sehr gut | 97,1 % gut |
| Batman - Return of the Joker (USA) | DMG | 100,0 % sehr gut | 97,1 % gut |
| Batman - The Animated Series (USA) | DMG | 100,0 % sehr gut | 99,8 % sehr gut |
| Batman - The Video Game (Welt) | DMG | 100,0 % sehr gut | 99,8 % sehr gut |
| Batman Forever (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Batman Forever (USA) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Batman of the Future - Return of the Joker (Europa) | CGB | 88,2 % spielbar | 78,6 % eingeschränkt |
| Battle Arena Toshinden (Europa) [512-Byte-Kopierer-Header entfernt] | DMG | 99,9 % sehr gut | 97,3 % gut |
| Battle Arena Toshinden (Japan) | SGB | 99,9 % sehr gut | 95,6 % gut |
| Battle Arena Toshinden (USA) | SGB | 99,9 % sehr gut | 91,4 % spielbar |
| Battle Bull (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Battle Bull (USA) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Battle Crusher (Japan) | SGB | 100,0 % sehr gut | 90,0 % spielbar |
| Battle Dodge Ball (Japan) | DMG | 100,1 % sehr gut | 99,7 % sehr gut |
| Battle of Kingdom (Japan) | DMG | 100,0 % sehr gut | 99,1 % sehr gut |
| Battle of Olympus, The (Europa) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Battle Pingpong (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Battle Space (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Battle Unit Zeoth (Japan) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Battle Unit Zeoth (USA) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Battle Zone & Super Breakout (USA) | SGB | 100,1 % sehr gut | 89,1 % spielbar |
| BattleCity (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Battleship (USA) | DMG | 102,4 % sehr gut | 98,5 % sehr gut |
| BattleTanx (Europa) | CGB | 99,6 % sehr gut | 99,3 % sehr gut |
| Battletoads (Japan) | DMG | 100,0 % sehr gut | 99,6 % sehr gut |
| Battletoads (USA) | DMG | 100,0 % sehr gut | 99,6 % sehr gut |
| Battletoads Double Dragon - The Ultimate Team (Europa) | DMG | 100,0 % sehr gut | 99,4 % sehr gut |
| Battletoads Double Dragon - The Ultimate Team (USA) | DMG | 100,2 % sehr gut | 92,8 % gut |
| Battletoads in Ragnarok's World (Europa) | DMG | 100,0 % sehr gut | 97,2 % gut |
| Battletoads in Ragnarok's World (USA) | DMG | 100,0 % sehr gut | 97,2 % gut |
| Beach Volleyball (Japan) | SGB | 100,1 % sehr gut | 99,7 % sehr gut |
| Beachn Ball (Europa) | CGB | 98,0 % sehr gut | 91,3 % spielbar |
| Beast Fighter (Asia) (Unl) | DMG | 100,0 % sehr gut | 99,4 % sehr gut |
| Beast Fighter (Asia) (Unl) [b] | DMG | 100,0 % sehr gut | 99,4 % sehr gut |
| Beauty and the Beast - A Board Game Adventure (Europa) | CGB | 93,2 % gut | 91,1 % spielbar |
| Beavis and Butthead (USA) | DMG | 100,0 % sehr gut | 99,7 % sehr gut |
| Beethoven's 2nd (USA) | SGB | 100,0 % sehr gut | 88,0 % spielbar |
| Beetlejuice (USA) | DMG | 100,0 % sehr gut | 98,5 % sehr gut |
| Benjamin Bluemchen - Ein Verrueckter Tag im Zoo (Deutschland) | CGB | 99,0 % sehr gut | 95,7 % gut |
| Berlitz French Language Translator (USA) | DMG | 100,2 % sehr gut | 100,2 % sehr gut |
| Berlitz Spanish Language Translator (USA) | DMG | 100,2 % sehr gut | 100,2 % sehr gut |
| Berutomo Kurabu (Japan) | SGB | 101,4 % sehr gut | 101,2 % sehr gut |
| Best of the Best - Championship Karate (Europa) | DMG | 100,0 % sehr gut | 93,0 % gut |
| Best of the Best - Championship Karate (USA) | DMG | 100,0 % sehr gut | 93,1 % gut |
| Bibi Blocksberg - Im Bann der Hexenkugel (Deutschland) | CGB | 100,0 % sehr gut | 98,9 % sehr gut |
| Bibi und Tina - Fohlen Felix in Gefahr (Deutschland) | CGB | 99,9 % sehr gut | 94,3 % gut |
| Bikkuri Nekketsu Shinkiroku! - Dokodemo Kin Medal (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Bill & Ted's Excellent Gameboy Adventure (USA/Europa) | DMG | 100,1 % sehr gut | 100,1 % sehr gut |
| Bill Elliott's NASCAR Fast Tracks (USA) | DMG | 98,2 % sehr gut | 97,6 % gut |
| Bionic Battler (USA) | DMG | 100,1 % sehr gut | 100,0 % sehr gut |
| Bionic Commando (Europa) | DMG | 100,0 % sehr gut | 99,6 % sehr gut |
| Bionic Commando (Japan) | DMG | 100,0 % sehr gut | 99,3 % sehr gut |
| Bionic Commando (USA) | DMG | 100,0 % sehr gut | 99,3 % sehr gut |
| Bionic Commando - Elite Forces (USA/Australien) | CGB | 98,7 % sehr gut | 98,6 % sehr gut |
| Bishoujo Senshi Sailor Moon (Japan) | DMG | 100,2 % sehr gut | 100,2 % sehr gut |
| Bishoujo Senshi Sailor Moon R (Japan) | DMG | 100,5 % sehr gut | 99,9 % sehr gut |
| Black Bass - Lure Fishing (USA) | DMG | 101,4 % sehr gut | 101,4 % sehr gut |
| Black Forest Tale (Sachen 4-in-1 Vol. 6) (Unl) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Blades of Steel (Europa) | DMG | 100,0 % sehr gut | 96,8 % gut |
| Blades of Steel (USA) | DMG | 100,0 % sehr gut | 96,8 % gut |
| Blaster Master Boy (USA) | DMG | 100,0 % sehr gut | 99,6 % sehr gut |
| Blaster Master Jr. (Europa) | DMG | 100,0 % sehr gut | 99,6 % sehr gut |
| Block Kuzushi GB (Japan) | SGB | 100,3 % sehr gut | 100,2 % sehr gut |
| Blodia (Japan) | DMG | 100,3 % sehr gut | 100,3 % sehr gut |
| Blues Brothers, The (USA) | DMG | 100,2 % sehr gut | 100,2 % sehr gut |
| Blues Brothers, The - Jukebox Adventure (USA) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Bo Jackson Hit and Run (USA) | DMG | 100,2 % sehr gut | 100,2 % sehr gut |
| Bob the Builder - Fix It Fun (Europa, En/Fr/De/Es/Nl) | CGB | 99,4 % sehr gut | 87,3 % spielbar |
| Bob the Builder - Fix it Fun (Europa, En/Fr/It) | CGB | 99,4 % sehr gut | 87,2 % spielbar |
| Bob the Builder - Fix it Fun (Europa, En/Sv/No/Da/Fi) | CGB | 99,4 % sehr gut | 87,4 % spielbar |
| Boggle Plus (USA) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Bokujou Monogatari GB (Japan) | SGB | 100,0 % sehr gut | 99,2 % sehr gut |
| Bokujou Monogatari GB (Japan) (SGB Enhanced) (NP) | SGB | 100,0 % sehr gut | 99,8 % sehr gut |
| Bokujou Monogatari GB (Rev 1) (SGB Enhanced) (Japan) | SGB | 100,0 % sehr gut | 99,2 % sehr gut |
| Bomb Disposer (Sachen 4-in-1 Vol. 6) (Unl) | DMG | 100,0 % sehr gut | 99,8 % sehr gut |
| Bomb Jack (USA) | DMG | 100,1 % sehr gut | 100,1 % sehr gut |
| Bomber Boy (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Bomber King - Scenario 2 (Japan) | DMG | 100,0 % sehr gut | 99,6 % sehr gut |
| Bomberman Collection (Japan) | SGB | 100,0 % sehr gut | 99,8 % sehr gut |
| Bomberman GB (Japan) | SGB | 100,2 % sehr gut | 100,1 % sehr gut |
| Bomberman GB (USA) | SGB | 99,7 % sehr gut | 98,9 % sehr gut |
| Bomberman GB 2 (Japan) | SGB | 99,7 % sehr gut | 99,0 % sehr gut |
| Bomberman GB 3 (Japan) | SGB | 100,2 % sehr gut | 99,8 % sehr gut |
| Bomberman Quest (Europa) | CGB | 99,6 % sehr gut | 97,5 % gut |
| Bonk's Adventure (USA) | DMG | 100,0 % sehr gut | 99,2 % sehr gut |
| Bonk's Revenge (USA) | SGB | 100,1 % sehr gut | 99,7 % sehr gut |
| Booby Boys (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Boomer's Adventure in ASMIK World (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Boomer's Adventure in ASMIK World (USA) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Boomer's Adventure in ASMIK World 2 (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Boulder Dash (Japan) | DMG | 100,1 % sehr gut | 93,9 % gut |
| Boulder Dash (USA) | DMG | 100,1 % sehr gut | 94,7 % gut |
| Boxing (Japan) | DMG | 100,3 % sehr gut | 99,8 % sehr gut |
| Boxxle (USA) | DMG | 100,2 % sehr gut | 100,2 % sehr gut |
| Boxxle (USA/Europa) (Rev 1) | DMG | 100,2 % sehr gut | 100,0 % sehr gut |
| Boxxle 2 (USA) | DMG | 100,1 % sehr gut | 100,0 % sehr gut |
| Boy and His Blob, A - The Rescue of Princess Blobette (Europa) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Boy and His Blob, A - The Rescue of Princess Blobette (USA) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Brain Bender (Europa) | DMG | 100,0 % sehr gut | 99,5 % sehr gut |
| Brain Drain (Europa) | SGB | 100,1 % sehr gut | 100,0 % sehr gut |
| Brain Drain (Japan) | SGB | 100,1 % sehr gut | 100,0 % sehr gut |
| Brain Drain (USA) | SGB | 100,1 % sehr gut | 100,0 % sehr gut |
| Brainbender (USA) | DMG | 100,0 % sehr gut | 99,5 % sehr gut |
| Bram Stoker's Dracula (USA) | DMG | 100,0 % sehr gut | 99,7 % sehr gut |
| BreakThru! (USA) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Bubble Bobble (Europa) | CGB | 100,1 % sehr gut | 99,9 % sehr gut |
| Bubble Bobble (Japan) | DMG | 100,0 % sehr gut | 99,8 % sehr gut |
| Bubble Bobble (USA) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Bubble Bobble Jr. (Japan) | DMG | 100,0 % sehr gut | 99,6 % sehr gut |
| Bubble Bobble Part 2 (USA/Europa) | DMG | 100,0 % sehr gut | 99,6 % sehr gut |
| Bubble Ghost (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Bubble Ghost (USA) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Bubsy 2 (Europa) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Bubsy 2 (USA) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Bugs Bunny & Lola Bunny - Operation Carrots (Europa) | CGB | 100,1 % sehr gut | 95,1 % gut |
| Bugs Bunny (USA) | DMG | 100,1 % sehr gut | 98,6 % sehr gut |
| Bugs Bunny - Crazy Castle 4 (Europa) | CGB | 98,8 % sehr gut | 95,6 % gut |
| Bugs Bunny - Crazy Castle II (USA) | DMG | 101,8 % sehr gut | 100,7 % sehr gut |
| Bugs Bunny Collection (Japan) | SGB | 100,1 % sehr gut | 100,1 % sehr gut |
| Bugs Bunny Collection (Rev 1) (SGB Enhanced) (Japan) | SGB | 100,1 % sehr gut | 100,1 % sehr gut |
| Bugs Bunny et le Chateau des Catastrophes (Frankreich) | CGB | 98,8 % sehr gut | 95,6 % gut |
| A Bugs Life (Europa) | CGB | 98,9 % sehr gut | 97,7 % gut |
| Bundesliga Stars 2001 (Deutschland) | CGB | 86,1 % spielbar | 79,5 % eingeschränkt |
| Burai Fighter Deluxe (Japan) | DMG | 100,0 % sehr gut | 99,2 % sehr gut |
| Burai Fighter Deluxe (USA/Europa) | DMG | 100,1 % sehr gut | 96,5 % gut |
| BurgerTime Deluxe (Welt) | DMG | 100,4 % sehr gut | 100,3 % sehr gut |
| Burning Paper (Japan) | DMG | 100,0 % sehr gut | 99,7 % sehr gut |
| Bust-A-Move 2 - Arcade Edition (USA) | DMG | 100,2 % sehr gut | 99,5 % sehr gut |
| Bust-A-Move 3 DX (USA) | DMG | 100,2 % sehr gut | 100,1 % sehr gut |
| Buster Brothers (USA) | DMG | 100,1 % sehr gut | 90,7 % spielbar |
| Buzz Lightyear of Star Command (Deutschland) | CGB | 97,1 % gut | 97,7 % gut |
| Ca Da (Japan) | DMG | 100,0 % sehr gut | 99,5 % sehr gut |
| Cadillac II (Japan) | DMG | 100,1 % sehr gut | 100,0 % sehr gut |
| Caesars Palace (Europa) | DMG | 100,2 % sehr gut | 100,2 % sehr gut |
| Caesars Palace (Japan) | DMG | 100,6 % sehr gut | 100,6 % sehr gut |
| Caesars Palace (Rev 1) (USA) | DMG | 100,6 % sehr gut | 100,6 % sehr gut |
| Caesars Palace (USA) | DMG | 100,6 % sehr gut | 100,6 % sehr gut |
| Cannon Fodder (Europa) | CGB | 84,0 % spielbar | 76,4 % eingeschränkt |
| Capcom Quiz (Japan) | DMG | 100,2 % sehr gut | 100,2 % sehr gut |
| Captain America and the Avengers (USA) | DMG | 100,1 % sehr gut | 99,2 % sehr gut |
| Captain Knick-Knack (Sachen) | DMG | 157,1 % sehr gut | 122,2 % sehr gut |
| Captain Tsubasa (Japan) | SGB | 102,5 % sehr gut | 89,2 % spielbar |
| Captain Tsubasa VS (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Card Game (Japan) | DMG | 100,1 % sehr gut | 100,1 % sehr gut |
| Carl Lewis Athletics 2000 (Europa) | CGB | 98,2 % sehr gut | 95,3 % gut |
| Carmageddon (Deutschland) | CGB | 99,1 % sehr gut | 97,1 % gut |
| Casino Funpak (USA) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Casper (Europa) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Casper (Europa, En/Es/It) | CGB | 99,6 % sehr gut | 98,0 % sehr gut |
| Casper (Europa, En/Fr/De) | CGB | 99,6 % sehr gut | 98,0 % sehr gut |
| Casper (USA) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Castelian (Europa) | DMG | 100,0 % sehr gut | 99,7 % sehr gut |
| Castelian (USA) | DMG | 100,0 % sehr gut | 99,7 % sehr gut |
| Castle Quest (USA) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Castlevania - Legends (USA) | SGB | 100,0 % sehr gut | 99,9 % sehr gut |
| Castlevania - The Adventure (USA) (Castlevania Anniversary Collection) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Castlevania Adventure, The (Europa) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Castlevania Adventure, The (USA) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Castlevania II - Belmont's Revenge (USA) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Castlevania II - Belmont's Revenge (USA/Europa) (Castlevania Anniversary Collection) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Catrap (USA) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Catwoman (Europa) | CGB | 99,7 % sehr gut | 98,6 % sehr gut |
| Catz - Your Virtual Petz Palz (Europa) | CGB | 79,8 % eingeschränkt | 72,2 % eingeschränkt |
| Cave Noire (Japan) | DMG | 100,3 % sehr gut | 100,3 % sehr gut |
| Centipede (Europa) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Centipede (Europa) | CGB | 100,0 % sehr gut | 97,2 % gut |
| Centipede (USA) | DMG | 100,0 % sehr gut | 99,8 % sehr gut |
| Chacha Maru Panic (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Chachamaru Boukenki 3 - Abyss no Tou (Japan) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Chalvo 55 - Super Puzzle Action (Japan) | DMG | 100,9 % sehr gut | 99,5 % sehr gut |
| Championship Pool (USA) | DMG | 100,1 % sehr gut | 99,4 % sehr gut |
| Chase H.Q. (Japan) | DMG | 100,0 % sehr gut | 87,5 % spielbar |
| Chase H.Q. (USA) | DMG | 100,0 % sehr gut | 97,9 % gut |
| Chase H.Q. - Secret Police (USA) | CGB | 100,1 % sehr gut | 100,0 % sehr gut |
| Chessmaster, The (Europa) | DMG | 100,8 % sehr gut | 100,5 % sehr gut |
| Chessmaster, The (Japan) | DMG | 100,8 % sehr gut | 100,5 % sehr gut |
| Chessmaster, The (USA) (Rev 1) | DMG | 100,2 % sehr gut | 100,2 % sehr gut |
| Chessmaster, The (USA/Europa) | DMG | 100,2 % sehr gut | 100,2 % sehr gut |
| Chibi Maruko-chan - Maruko Deluxe Gekijou (Japan) | SGB | 100,1 % sehr gut | 94,0 % gut |
| Chibi Maruko-chan - Okozukai Daisakusen (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Chibi Maruko-chan 2 - Deluxe Maruko World (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Chibi Maruko-chan 3 - Mezase! Game Taishou no Maki (Japan) | DMG | 100,0 % sehr gut | 98,0 % sehr gut |
| Chibi Maruko-chan 4 - Kore ga Nippon dayo! Ouji-sama (Japan) | DMG | 100,0 % sehr gut | 95,6 % gut |
| Chiki Chiki Tengoku (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Chiki Race (Japan) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Choplifter II (Japan) | DMG | 100,0 % sehr gut | 98,6 % sehr gut |
| Choplifter II - Rescue & Survive (Europa) | DMG | 100,0 % sehr gut | 98,6 % sehr gut |
| Choplifter II - Rescue & Survive (USA) | DMG | 100,0 % sehr gut | 98,6 % sehr gut |
| Choplifter III (Europa) | DMG | 100,0 % sehr gut | 91,6 % spielbar |
| Chuck Rock (USA) | DMG | 100,0 % sehr gut | 99,6 % sehr gut |
| Chuugaku Eijukugo 350 (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Chuugaku Eitango 1700 (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Cliffhanger (USA/Europa) | DMG | 100,1 % sehr gut | 98,5 % sehr gut |
| Colin McRae Rally (Europa) | CGB | 91,8 % spielbar | 70,6 % eingeschränkt |
| Collection Pocket (Japan) | SGB | 100,1 % sehr gut | 100,0 % sehr gut |
| College Slam (USA) | DMG | 100,1 % sehr gut | 85,7 % spielbar |
| Command Master (Japan) | CGB | 80,3 % spielbar | 72,0 % eingeschränkt |
| Contra (Japan) | DMG | 100,1 % sehr gut | 100,1 % sehr gut |
| Contra (Welt) (Contra Anniversary Collection) | DMG | 100,1 % sehr gut | 100,1 % sehr gut |
| Contra - The Alien Wars (USA) | SGB | 100,1 % sehr gut | 97,5 % gut |
| Contra Spirits (Japan) | SGB | 100,1 % sehr gut | 97,6 % gut |
| Cool Ball (USA) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Cool Bricks (Europa) | CGB | 96,9 % gut | 95,9 % gut |
| Cool Hand (Europa) | DMG | 100,0 % sehr gut | 94,5 % gut |
| Cool Hand (Europa) | CGB | 99,5 % sehr gut | 98,1 % sehr gut |
| Cool Hand (Fr/De) (Europa) | DMG | 100,0 % sehr gut | 94,6 % gut |
| Cool Spot (Europa) | DMG | 100,0 % sehr gut | 99,7 % sehr gut |
| Cool Spot (USA) | DMG | 100,0 % sehr gut | 99,7 % sehr gut |
| Cool World (USA) | DMG | 99,9 % sehr gut | 99,0 % sehr gut |
| Cosmo Tank (Japan) | DMG | 100,7 % sehr gut | 95,6 % gut |
| Cosmo Tank (USA) | DMG | 100,4 % sehr gut | 99,4 % sehr gut |
| Crayon Shin-Chan (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Crayon Shin-Chan 2 (Japan) | DMG | 100,1 % sehr gut | 98,8 % sehr gut |
| Crayon Shin-Chan 3 - Ora no Gokigen Athletic (Japan) | DMG | 100,0 % sehr gut | 98,7 % sehr gut |
| Crayon Shin-Chan 4 (Japan) | SGB | 100,3 % sehr gut | 99,1 % sehr gut |
| Crayon Shin-Chan 5 (Japan) | SGB | 100,0 % sehr gut | 100,0 % sehr gut |
| Crazy Bikers (Europa) | CGB | 94,6 % gut | 86,1 % spielbar |
| Crazy Burger (Sachen) | DMG | 100,1 % sehr gut | 94,6 % gut |
| Croc (USA/Europa) | CGB | 99,7 % sehr gut | 87,0 % spielbar |
| Croc 2 (USA/Europa) | CGB | 99,8 % sehr gut | 97,1 % gut |
| Cross Country Racing (Europa) | CGB | 98,7 % sehr gut | 98,4 % sehr gut |
| Crystal Clear | CGB | 100,0 % sehr gut | 99,9 % sehr gut |
| Crystal Quest (USA) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Cult Jump (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Cult Master - Ultraman ni Miserarete (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Cutthroat Island (USA) | DMG | 100,0 % sehr gut | 99,8 % sehr gut |
| Cyber Formula GPX (Japan) | DMG | 100,0 % sehr gut | 93,0 % gut |
| Cyraid (USA) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Daedalean Opus (USA) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Daffy Duck (SGB Enhanced) (USA/Europa) | SGB | 100,2 % sehr gut | 98,9 % sehr gut |
| Daffy Duck - The Marvin Missions (Europa) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Daffy Duck - The Marvin Missions (Japan) | SGB | 100,0 % sehr gut | 98,7 % sehr gut |
| Dai-2-Ji Super Robot Taisen G (Deutschland) | SGB | 88,8 % spielbar | 87,2 % spielbar |
| Daikatana (Europa, En/Fr/It) | CGB | 99,0 % sehr gut | 97,5 % gut |
| Daikatana (Europa, Fr/De/Es) | CGB | 99,1 % sehr gut | 97,6 % gut |
| Daisenryaku (Japan) | DMG | 100,2 % sehr gut | 100,2 % sehr gut |
| Dan Laser (Sachen) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Darkman (USA) | DMG | 100,0 % sehr gut | 95,3 % gut |
| Darkwing Duck (Deutschland) | DMG | 100,1 % sehr gut | 99,0 % sehr gut |
| Darkwing Duck (Europa) | DMG | 100,1 % sehr gut | 98,8 % sehr gut |
| Darkwing Duck (S) | DMG | 100,1 % sehr gut | 98,9 % sehr gut |
| Darkwing Duck (USA) | DMG | 100,1 % sehr gut | 98,9 % sehr gut |
| Daruman Busters (Japan) | DMG | 100,0 % sehr gut | 99,6 % sehr gut |
| Das Geheimnis der Happy Hippo-Insel (Deutschland) | CGB | 74,5 % eingeschränkt | 61,8 % eingeschränkt |
| David Beckham Soccer (Europa) | CGB | 95,0 % gut | 93,9 % gut |
| Days of Thunder (USA) | DMG | 100,2 % sehr gut | 97,2 % gut |
| Dead Heat Scramble (Japan) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Dead Heat Scramble (USA) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Deadly Skies (Europa) | CGB | 55,4 % kaum spielbar | 50,4 % kaum spielbar |
| Deep - Final Mission (Sachen) | DMG | 100,0 % sehr gut | 97,6 % gut |
| Defender-Joust (USA) | SGB | 100,0 % sehr gut | 99,7 % sehr gut |
| Deja Vu I & II - The Casebooks of Ace Harding (Europa, En/Fr) | CGB | 100,0 % sehr gut | 99,5 % sehr gut |
| Deja Vu I & II - The Casebooks of Ace Harding (Europa, Fr/De) | CGB | 99,9 % sehr gut | 99,5 % sehr gut |
| Denki Blocks (Europa) | CGB | 96,4 % gut | 93,2 % gut |
| Dennis (Europa) | DMG | 100,0 % sehr gut | 99,4 % sehr gut |
| Dennis the Menace (USA) | DMG | 100,0 % sehr gut | 99,4 % sehr gut |
| Densha de Go! (Unl) | CGB | 97,9 % gut | 97,8 % gut |
| Der Koenig der Loewen - Simbas grosses Abenteuer (Deutschland) | CGB | 99,2 % sehr gut | 84,0 % spielbar |
| Desert Strike - Return to the Gulf (Europa) | SGB | 99,9 % sehr gut | 93,6 % gut |
| Desert Strike - Return to the Gulf (USA) | SGB | 99,9 % sehr gut | 93,6 % gut |
| Dexterity (USA) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Dick Tracy (USA) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Die Maus - Verrueckte Olympiade (Deutschland) | CGB | 90,9 % spielbar | 80,5 % spielbar |
| Die Monster AG (Deutschland) | CGB | 99,4 % sehr gut | 89,4 % spielbar |
| Die Original Moorhuhn Jagd (Deutschland) | CGB | 92,4 % gut | 85,8 % spielbar |
| Dig Dug (Europa) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Dig Dug (USA) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Dino Breeder (Japan) | SGB | 100,1 % sehr gut | 95,2 % gut |
| Dino Breeder (Rev 1) (SGB Enhanced) (Japan) | SGB | 100,2 % sehr gut | 97,4 % gut |
| Dino Breeder 2 (Japan) | SGB | 100,2 % sehr gut | 96,1 % gut |
| Dinosaur (Europa) | CGB | 98,3 % sehr gut | 93,6 % gut |
| Dinosaurus (USA) | CGB | 99,5 % sehr gut | 98,6 % sehr gut |
| Dirty Racing (Japan) | DMG | 100,0 % sehr gut | 99,6 % sehr gut |
| Disney's Mulan (USA) | SGB | 100,0 % sehr gut | 92,5 % gut |
| Disneys Tarzan (Deutschland) | CGB | 98,6 % sehr gut | 89,7 % spielbar |
| Diva Starz (Deutschland) | CGB | 92,7 % gut | 87,4 % spielbar |
| Diva Starz (Europa) | CGB | 83,1 % spielbar | 73,7 % eingeschränkt |
| Diva Starz (Frankreich) | CGB | 92,6 % gut | 86,4 % spielbar |
| DMG Gariba Boui (Japan) | SGB | 100,0 % sehr gut | 100,0 % sehr gut |
| Dodge Ball (Japan) | DMG | 100,1 % sehr gut | 96,6 % gut |
| Dodge Boy (Japan) | DMG | 100,1 % sehr gut | 85,0 % spielbar |
| Dodge Danpei (Japan) | DMG | 100,0 % sehr gut | 95,3 % gut |
| Dogz - Your Virtual Petz Palz (Europa) | CGB | 79,7 % eingeschränkt | 72,9 % eingeschränkt |
| Donald Duck - Goin Quackers (Europa) | CGB | 99,2 % sehr gut | 95,5 % gut |
| Donald Duck in Maui Mallard (USA) | DMG | 100,1 % sehr gut | 97,2 % gut |
| Donkey Kong (SGB Enhanced) (UJ) | SGB | 100,3 % sehr gut | 96,1 % gut |
| Donkey Kong (Welt) (Rev 1) (SGB Enhanced) | SGB | 100,3 % sehr gut | 98,8 % sehr gut |
| Donkey Kong Country (USA/Europa) | CGB | 99,2 % sehr gut | 98,4 % sehr gut |
| Donkey Kong Land (Japan) | SGB | 100,1 % sehr gut | 99,6 % sehr gut |
| Donkey Kong Land (USA) | SGB | 100,0 % sehr gut | 92,4 % gut |
| Donkey Kong Land 2 (USA/Europa) | SGB | 100,0 % sehr gut | 99,6 % sehr gut |
| Donkey Kong Land III (Rev 1) (SGB Enhanced) (USA/Europa) | SGB | 100,0 % sehr gut | 99,6 % sehr gut |
| Donkey Kong Land III (USA) | SGB | 100,0 % sehr gut | 99,6 % sehr gut |
| Doraemon (Japan) | DMG | 100,0 % sehr gut | 99,7 % sehr gut |
| Doraemon 2 (Japan) | DMG | 100,6 % sehr gut | 100,3 % sehr gut |
| Doraemon DX 10 (Japan) | SGB | 100,0 % sehr gut | 100,0 % sehr gut |
| Doraemon Kart (Japan) | SGB | 100,0 % sehr gut | 87,3 % spielbar |
| Doraemon no Study Boy 1 - Shou 1 Kokugo Kanji (Japan) | DMG | 100,3 % sehr gut | 100,3 % sehr gut |
| Doraemon no Study Boy 2 - Shou 1 Sansuu Keisan (Japan) | DMG | 100,3 % sehr gut | 100,3 % sehr gut |
| Doraemon no Study Boy 3 - Ku Ku Master (Japan) | DMG | 100,3 % sehr gut | 100,0 % sehr gut |
| Doraemon no Study Boy 4 - Shou ni Kokugo Kanji (Japan) | DMG | 100,2 % sehr gut | 100,2 % sehr gut |
| Doraemon no Study Boy 5 - Shou 2 Sansuu Keisan (Japan) | DMG | 101,0 % sehr gut | 101,0 % sehr gut |
| Doraemon no Study Boy 6 - Gakushuu Kanji Master 1006 (Japan) | DMG | 100,2 % sehr gut | 100,2 % sehr gut |
| Double Dragon (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Double Dragon (USA) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Double Dragon 2 (USA) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Double Dragon 3 (USA) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Double Dribble - 5 on 5 (USA) | DMG | 100,0 % sehr gut | 95,0 % gut |
| Double Yakuman (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Double Yakuman 2 (Japan) | DMG | 100,7 % sehr gut | 100,3 % sehr gut |
| Double Yakuman Jr (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Doug - Le Grande Aventure (Frankreich) | CGB | 96,3 % gut | 96,5 % gut |
| Dougs Big Game (Deutschland) | CGB | 96,3 % gut | 96,3 % gut |
| Dougs Big Game (Europa) | CGB | 95,0 % gut | 94,8 % gut |
| Dr. Franken (Europa) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Dr. Franken (Japan) | DMG | 100,4 % sehr gut | 99,2 % sehr gut |
| Dr. Franken (USA) | DMG | 100,4 % sehr gut | 99,2 % sehr gut |
| Dr. Franken II (USA/Europa) | DMG | 100,0 % sehr gut | 99,3 % sehr gut |
| Dr. Mario (Welt) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Dr. Mario (Welt) (Rev 1) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Dracula - Crazy Vampire (Europa) | CGB | 100,0 % sehr gut | 97,7 % gut |
| Dracula Densetsu (Japan) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Dracula Densetsu (Japan) (Castlevania Anniversary Collection) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Dracula Densetsu II (Japan) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Dracula Densetsu II (Japan) (Castlevania Anniversary Collection) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Dragon Ball Z - Gokuu Gekitouden (Japan) | SGB | 99,9 % sehr gut | 99,8 % sehr gut |
| Dragon Ball Z - Gokuu Hishouden (Japan) | SGB | 100,0 % sehr gut | 99,1 % sehr gut |
| Dragon Ball Z - Legendaere Superkaempfer (Deutschland) | CGB | 99,8 % sehr gut | 99,8 % sehr gut |
| Dragon Ball Z - Legendary Super Warriors (Europa) | CGB | 99,8 % sehr gut | 99,8 % sehr gut |
| Dragon Ball Z - Les Guerriers Legendaires (Frankreich) | CGB | 99,8 % sehr gut | 99,8 % sehr gut |
| Dragon Heart (Frankreich) | DMG | 100,1 % sehr gut | 98,8 % sehr gut |
| Dragon Heart (USA) | DMG | 100,0 % sehr gut | 98,9 % sehr gut |
| Dragon Quest Monsters (Deutschland) | CGB | 100,0 % sehr gut | 98,6 % sehr gut |
| Dragon Slayer Gaiden (Japan) | DMG | 100,1 % sehr gut | 100,1 % sehr gut |
| Dragon Slayer I (Japan) | DMG | 100,0 % sehr gut | 99,4 % sehr gut |
| Dragon Tail (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Dragon Tales - Dragon Wings (Europa) | CGB | 88,2 % spielbar | 71,3 % eingeschränkt |
| Dragon Warrior I & II (USA) | CGB | 98,6 % sehr gut | 90,0 % spielbar |
| Dragon Warrior III (USA) | CGB | 99,8 % sehr gut | 99,8 % sehr gut |
| Dragon's Lair (Japan) | DMG | 100,2 % sehr gut | 98,1 % sehr gut |
| Dragon's Lair - The Legend (Europa) | DMG | 100,0 % sehr gut | 99,4 % sehr gut |
| Dragon's Lair - The Legend (USA) | DMG | 100,2 % sehr gut | 98,2 % sehr gut |
| Driver (Europa) | CGB | 99,9 % sehr gut | 99,7 % sehr gut |
| Dropzone (Europa) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Dropzone (USA) | CGB | 100,0 % sehr gut | 99,7 % sehr gut |
| Duck Adventures (Sachen 4-in-1 Vol. 1) (Unl) | DMG | 100,0 % sehr gut | 99,3 % sehr gut |
| Duck Tales (Europa) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Duck Tales (Japan) | DMG | 100,1 % sehr gut | 99,6 % sehr gut |
| Duck Tales (USA) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Duck Tales 2 (Europa) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Duck Tales 2 (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Duck Tales 2 (USA) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Duke Nukem (Europa) | CGB | 99,6 % sehr gut | 85,5 % spielbar |
| The Dukes of Hazzard - Racing for Home (Europa, En/Fr/De) | CGB | 96,3 % gut | 84,3 % spielbar |
| Dungeonland (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| DX Bakenou (Japan) | DMG | 103,4 % sehr gut | 103,4 % sehr gut |
| DX Bakenou Z (Japan) | DMG | 100,3 % sehr gut | 100,3 % sehr gut |
| DX Bakenou Z (Japan) (Rev 1) | DMG | 100,3 % sehr gut | 100,3 % sehr gut |
| Dynablaster (Europa) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| E.T. - The Extra-Terrestrial - Escape from Planet Earth (Europa) | CGB | 99,6 % sehr gut | 99,6 % sehr gut |
| E.T. - The Extra-Terrestrial and the Cosmic Garden (Europa) | CGB | 96,7 % gut | 90,1 % spielbar |
| Earthworm Jim (Europa) | DMG | 100,3 % sehr gut | 94,4 % gut |
| Earthworm Jim (USA) | DMG | 100,3 % sehr gut | 94,4 % gut |
| Eijukugo Target 1000 (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Eitango Center 1500 (Japan) | DMG | 100,4 % sehr gut | 100,4 % sehr gut |
| Eitango Target 1900 (Japan) | DMG | 100,3 % sehr gut | 100,3 % sehr gut |
| Elevator Action (Japan) | DMG | 100,0 % sehr gut | 99,6 % sehr gut |
| Elevator Action (USA) | DMG | 100,0 % sehr gut | 99,7 % sehr gut |
| Elevator Action EX (Europa) | CGB | 98,9 % sehr gut | 98,3 % sehr gut |
| Elite Soccer (USA) | SGB | 100,1 % sehr gut | 90,3 % spielbar |
| Elmo in Grouchland (Europa) | CGB | 86,6 % spielbar | 89,3 % spielbar |
| The Emperors New Groove (Europa) | CGB | 92,3 % gut | 78,5 % eingeschränkt |
| Emperors New Groove The E EnFrDeEsIt | CGB | 92,3 % gut | 78,5 % eingeschränkt |
| European Super League (Europa) | CGB | 75,4 % eingeschränkt | 66,1 % eingeschränkt |
| Evel Knievel (Europa) | CGB | 93,0 % gut | 78,9 % eingeschränkt |
| Exchanger (Japan) | SGB | 100,1 % sehr gut | 99,9 % sehr gut |
| Exodus - Journey to the Promised Land (USA) (Unl) | DMG | 100,0 % sehr gut | 99,3 % sehr gut |
| Explosive Brick '94 (Sachen) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Extra Bases! (USA) | DMG | 100,2 % sehr gut | 97,4 % gut |
| Extreme Ghostbusters (Europa) | CGB | 99,5 % sehr gut | 85,2 % spielbar |
| F-1 Boy (Japan) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| F-1 Race (Welt) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| F-1 Race (Welt) (Rev 1) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| F-1 Racing Championship (Europa) | CGB | 66,2 % eingeschränkt | 60,2 % eingeschränkt |
| F-1 Spirit (Japan) | DMG | 100,1 % sehr gut | 100,0 % sehr gut |
| F-1 World Grand Prix (USA) | CGB | 100,0 % sehr gut | 99,9 % sehr gut |
| F-1 World Grand Prix II (Europa) | CGB | 70,8 % eingeschränkt | 65,2 % eingeschränkt |
| F-15 Strike Eagle (USA) | DMG | 100,0 % sehr gut | 97,5 % gut |
| The F.A. Premier League Stars 2001 (USA) | CGB | 99,9 % sehr gut | 99,8 % sehr gut |
| F1 Championship Season 2000 (Europa) | CGB | 94,9 % gut | 82,5 % spielbar |
| F1 Pole Position (USA/Europa) | DMG | 100,0 % sehr gut | 99,4 % sehr gut |
| F1 Racing Championship E EnFrDeEsIt | CGB | 66,2 % eingeschränkt | 60,2 % eingeschränkt |
| Faceball 2000 (USA) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Fairy Tale's Club (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Family Jockey (Japan) | DMG | 100,0 % sehr gut | 99,7 % sehr gut |
| Family Jockey 2 (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Famista (Japan) | DMG | 100,2 % sehr gut | 97,3 % gut |
| Famista 2 (Japan) | DMG | 100,3 % sehr gut | 96,4 % gut |
| Famista 3 (Japan) | DMG | 100,3 % sehr gut | 97,2 % gut |
| Fastest Lap (UJ) | DMG | 101,7 % sehr gut | 101,6 % sehr gut |
| Fastest Lap (USA) | DMG | 101,7 % sehr gut | 101,6 % sehr gut |
| Felix the Cat (USA) | DMG | 100,1 % sehr gut | 99,8 % sehr gut |
| Ferrari - Grand Prix Challenge (Japan) | DMG | 100,0 % sehr gut | 99,8 % sehr gut |
| Ferrari - Grand Prix Challenge (USA) | DMG | 100,0 % sehr gut | 95,1 % gut |
| Fidgetts, The (Japan) | DMG | 100,0 % sehr gut | 99,6 % sehr gut |
| Fidgetts, The (USA/Europa) | DMG | 100,0 % sehr gut | 99,8 % sehr gut |
| FIFA - Road to World Cup 98 (Rev 1) (SGB Enhanced) (Europa) | SGB | 100,0 % sehr gut | 87,4 % spielbar |
| FIFA International Soccer (USA) | SGB | 100,0 % sehr gut | 82,0 % spielbar |
| FIFA Soccer '96 (USA/Europa) | SGB | 100,1 % sehr gut | 83,7 % spielbar |
| FIFA Soccer '97 (USA) [512-Byte-Kopierer-Header entfernt] | DMG | 99,9 % sehr gut | 86,2 % spielbar |
| FIFA Soccer '98 - Road to the World Cup (USA) | SGB | 100,0 % sehr gut | 87,4 % spielbar |
| Fighting Simulator 2in1 - Flying Warriors (USA) | DMG | 100,1 % sehr gut | 99,3 % sehr gut |
| Final Fantasy 4 (Unl) | DMG | 100,0 % sehr gut | 98,8 % sehr gut |
| Final Fantasy Adventure (USA) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Final Fantasy Adventure (Welt) (Collection of Mana) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Final Fantasy Legend II (USA) | DMG | 100,0 % sehr gut | 98,6 % sehr gut |
| Final Fantasy Legend II (Welt) (Collection of SaGa) | DMG | 100,0 % sehr gut | 98,6 % sehr gut |
| Final Fantasy Legend III (USA) | DMG | 100,0 % sehr gut | 97,8 % gut |
| Final Fantasy Legend III (Welt) (Collection of SaGa) | DMG | 100,0 % sehr gut | 97,8 % gut |
| Final Fantasy Legend, The (USA) | DMG | 100,0 % sehr gut | 97,3 % gut |
| Final Fantasy Legend, The (Welt) (Collection of SaGa) | DMG | 100,0 % sehr gut | 97,3 % gut |
| Final Reverse (Japan) | DMG | 100,3 % sehr gut | 100,0 % sehr gut |
| Fire Dragon (Unl) | DMG | 100,2 % sehr gut | 100,0 % sehr gut |
| Fire Fighter (USA) | DMG | 100,0 % sehr gut | 99,7 % sehr gut |
| Fish Dude (USA) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| The Fish Files (Europa) | CGB | 57,1 % kaum spielbar | 43,7 % kaum spielbar |
| Fist of the North Star (USA) | DMG | 100,1 % sehr gut | 100,0 % sehr gut |
| Fix & Foxi - Episode 1 Lupo (Europa) | CGB | 98,0 % sehr gut | 90,6 % spielbar |
| Flappy Special (Japan) | DMG | 100,0 % sehr gut | 99,4 % sehr gut |
| Flash, The (USA) | DMG | 99,1 % sehr gut | 84,4 % spielbar |
| Fleet Commander VS (Japan) | DMG | 100,3 % sehr gut | 99,9 % sehr gut |
| The Flintstones - Burgertime in Bedrock (Europa) | CGB | 97,5 % gut | 96,6 % gut |
| Flintstones, The (USA) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Flintstones, The - King Rock Treasure Island (USA) | DMG | 100,1 % sehr gut | 99,0 % sehr gut |
| Flipper & Lopaka E M10 | CGB | 99,6 % sehr gut | 96,5 % gut |
| Flipull (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Flipull (Unl) [p2] | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Flipull (USA) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Football International (USA) | DMG | 100,5 % sehr gut | 90,5 % spielbar |
| Foreman for Real (Japan) | DMG | 100,7 % sehr gut | 100,7 % sehr gut |
| Foreman for Real (USA) | DMG | 100,7 % sehr gut | 100,7 % sehr gut |
| Fort Boyard (Europa) | CGB | 98,8 % sehr gut | 97,8 % gut |
| Fortified Zone (USA) | DMG | 100,1 % sehr gut | 100,1 % sehr gut |
| Frank Thomas' Big Hurt Baseball (USA) | DMG | 100,2 % sehr gut | 99,9 % sehr gut |
| Freestyle Scooter (Europa) | CGB | 82,0 % spielbar | 67,1 % eingeschränkt |
| Frisky Tom (Japan) | SGB | 100,0 % sehr gut | 99,7 % sehr gut |
| Frogger (Europa) | CGB | 100,1 % sehr gut | 100,1 % sehr gut |
| Frogger (USA) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| From TV Animation Slam Dunk - Gakeppuchi no Kesshou League (Japan) | SGB | 100,1 % sehr gut | 100,0 % sehr gut |
| From TV Animation Slam Dunk 2 - Zenkoku heno Tip Off (Japan) | SGB | 102,2 % sehr gut | 94,6 % gut |
| From TV Animation Slam Dunk Limited Edition (Japan) | SGB | 101,4 % sehr gut | 97,5 % gut |
| Frommer's Personal Organizer (USA) | DMG | 100,0 % sehr gut | 99,6 % sehr gut |
| Frommer's Travel Guide (USA) | DMG | 100,0 % sehr gut | 97,4 % gut |
| Funny Field (Japan) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Fushigi na Blobby - Princess Blob o Tsukue! (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Fushigi no Dungeon - Fuurai no Shiren GB (Japan) | SGB | 100,8 % sehr gut | 95,8 % gut |
| G1 King - 3 Biki no Yosouya (Japan) | DMG | 101,4 % sehr gut | 101,4 % sehr gut |
| Galaga & Galaxian (Europa) | SGB | 100,1 % sehr gut | 100,0 % sehr gut |
| Galaga & Galaxian (Japan) | SGB | 100,0 % sehr gut | 100,0 % sehr gut |
| Galaga & Galaxian (USA) | SGB | 100,1 % sehr gut | 100,0 % sehr gut |
| Game & Watch Gallery (Europa) | SGB | 100,7 % sehr gut | 99,5 % sehr gut |
| Game & Watch Gallery (SGB Enhanced) (USA) | SGB | 100,7 % sehr gut | 99,5 % sehr gut |
| Game & Watch Gallery (USA) | SGB | 100,7 % sehr gut | 99,5 % sehr gut |
| Game & Watch Gallery 2 (Japan) | SGB | 100,3 % sehr gut | 100,1 % sehr gut |
| Game Boy Controller Kensa Cartridge (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Game Boy Datenlogger 1 (Deutschland) (v1.0) (GBD1) (Unl) | CGB | 100,2 % sehr gut | 99,5 % sehr gut |
| Game Boy Digital Sampling Oscilloscope (Europa) (v3.6) (GBDSO) (Unl) | DMG | 100,0 % sehr gut | 96,5 % gut |
| Game Boy Wars Turbo - Famitsu Version (SGB Enhanced) (Japan) | SGB | 100,0 % sehr gut | 100,0 % sehr gut |
| Game of Harmony, The (USA) | DMG | 98,5 % sehr gut | 98,0 % sehr gut |
| Gameboy Camera (USA/Europa) – **nicht unterstützt** | SGB | 107,7 % sehr gut | 100,0 % sehr gut |
| Gameboy Camera Gold - Zelda Edition (USA) – **nicht unterstützt** | SGB | 107,7 % sehr gut | 100,0 % sehr gut |
| Gameboy Gallery (Japan) | SGB | 103,3 % sehr gut | 100,3 % sehr gut |
| Gameboy Gallery (USA) | SGB | 100,0 % sehr gut | 100,0 % sehr gut |
| Gameboy Gallery 2 (A) | SGB | 100,7 % sehr gut | 99,5 % sehr gut |
| Gameboy Gallery 3 (A) | CGB | 100,3 % sehr gut | 100,1 % sehr gut |
| Gameboy Smart Card (CCL Copier) (Unl) | DMG | 0,0 % nicht spielbar | 0,0 % nicht spielbar |
| Gameboy Wars (Japan) | DMG | 100,1 % sehr gut | 100,1 % sehr gut |
| Gameboy Wars Turbo (Japan) | SGB | 100,0 % sehr gut | 100,0 % sehr gut |
| Gamera - Daikai Jukuchuu Kessen (Japan) | SGB | 99,4 % sehr gut | 99,0 % sehr gut |
| Games Frenzy (Europa) | CGB | 100,0 % sehr gut | 99,9 % sehr gut |
| Ganbare Goemon (Japan) | DMG | 100,0 % sehr gut | 99,6 % sehr gut |
| Ganbare Goemon 2 (Japan) | SGB | 100,0 % sehr gut | 99,4 % sehr gut |
| Ganbaruga (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Ganso!! Yancha Maru (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Garfield Labyrinth (Europa) | DMG | 100,2 % sehr gut | 99,4 % sehr gut |
| Gargoyle's Quest (Europa) (Rev 1) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Gargoyle's Quest - Ghosts'n Goblins (USA/Europa) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Gauntlet II (USA) | DMG | 100,0 % sehr gut | 99,3 % sehr gut |
| GB Basketball (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| GB Gamejack 16M Test Program (Unl) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| GB Gamejack 16M V2.00 (Unl) | DMG | 101,3 % sehr gut | 100,7 % sehr gut |
| GB Gamejack 64M (Unl) | DMG | 101,3 % sehr gut | 100,7 % sehr gut |
| GB Genjin (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| GB Genjin 2 (Japan) | SGB | 100,1 % sehr gut | 98,4 % sehr gut |
| GB Genjin Collection (Japan) | SGB | 100,0 % sehr gut | 99,9 % sehr gut |
| GB Genjin Land - Viva Chikkun Oukoku (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| GB Pachislot Hissyouhou Jr. (Japan) | DMG | 100,0 % sehr gut | 99,3 % sehr gut |
| GBKiss Mini Games (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Gear Works (USA) | DMG | 99,9 % sehr gut | 90,3 % spielbar |
| Gem Gem (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Genjin Cottu (Japan) | SGB | 100,0 % sehr gut | 99,9 % sehr gut |
| Gensan 2 (Japan) | DMG | 100,0 % sehr gut | 99,1 % sehr gut |
| Gensan Quiz (Japan) | DMG | 100,1 % sehr gut | 99,1 % sehr gut |
| George Foreman's KO Boxing (USA) | DMG | 100,2 % sehr gut | 88,5 % spielbar |
| Getaway, The (USA) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Gex - Enter the Gecko (USA, Europa) | CGB | 100,0 % sehr gut | 89,0 % spielbar |
| Gex 3 - Deep Cover Gecko (Europa) | CGB | 78,5 % eingeschränkt | 68,3 % eingeschränkt |
| Ghostbusters II (Japan) | DMG | 100,0 % sehr gut | 98,5 % sehr gut |
| Ghostbusters II (USA/Europa) | DMG | 100,0 % sehr gut | 98,8 % sehr gut |
| Gift (Demo Version) (Europa) | CGB | 100,1 % sehr gut | 99,7 % sehr gut |
| Gift (Europa) | CGB | 100,0 % sehr gut | 96,3 % gut |
| Gifty (Deutschland) | CGB | 100,0 % sehr gut | 96,3 % gut |
| Ginga (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Go Go Ackman (Japan) | SGB | 100,0 % sehr gut | 95,1 % gut |
| Go Go Hitchike (Japan) | SGB | 99,7 % sehr gut | 99,4 % sehr gut |
| Go! Go! Tank (Japan) | DMG | 100,1 % sehr gut | 100,1 % sehr gut |
| Go! Go! Tank (USA) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Goal! (Europa) | DMG | 100,2 % sehr gut | 88,9 % spielbar |
| Goal! (USA) | DMG | 100,2 % sehr gut | 89,0 % spielbar |
| God Medicine (Japan) | DMG | 100,0 % sehr gut | 98,4 % sehr gut |
| God Medicine FB (Japan) | SGB | 100,0 % sehr gut | 98,3 % sehr gut |
| Godzilla (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Godzilla (USA) | DMG | 100,3 % sehr gut | 100,1 % sehr gut |
| Godzilla - The Series (Europa) | CGB | 99,7 % sehr gut | 84,6 % spielbar |
| Godzilla - The Series - Monster Wars (Europa) | CGB | 99,6 % sehr gut | 87,6 % spielbar |
| Gojira (Japan) | DMG | 99,7 % sehr gut | 99,1 % sehr gut |
| Gold and Glory - The Road to El Dorado (Europa) | CGB | 99,5 % sehr gut | 99,2 % sehr gut |
| Golden Goal (Deutschland) | CGB | 72,2 % eingeschränkt | 62,7 % eingeschränkt |
| Golden Goal (Europa) | CGB | 71,8 % eingeschränkt | 62,2 % eingeschränkt |
| Golf (Welt) | DMG | 100,1 % sehr gut | 100,1 % sehr gut |
| Golf Classic (USA) | SGB | 100,0 % sehr gut | 90,8 % spielbar |
| Goukaku Boy GOLD - Shikakui Atama o Maruku Suru - Joushiki no Sho (IE Institute) (Japan) | DMG | 100,0 % sehr gut | 91,0 % spielbar |
| Goukaku Boy GOLD - Shikakui Atama o Maruku Suru - Joushiki no Sho (Imagineer) (Japan) | DMG | 100,0 % sehr gut | 90,2 % spielbar |
| Goukaku Boy GOLD - Shikakui Atama o Maruku Suru - Kanji no Tatsujin (Imagineer) (Japan) | DMG | 100,0 % sehr gut | 97,0 % gut |
| Goukaku Boy GOLD - Shikakui Atama o Maruku Suru - Kanji no Tatsujin (Japan) (IE Institute) | DMG | 100,0 % sehr gut | 97,0 % gut |
| Goukaku Boy GOLD - Shikakui Atama o Maruku Suru - Keisan no Tatsujin (Imagineer) (Japan) | DMG | 100,0 % sehr gut | 97,1 % gut |
| Goukaku Boy GOLD - Shikakui Atama o Maruku Suru - Keisan no Tatsujin (Japan) (IE Institute) | DMG | 100,0 % sehr gut | 97,0 % gut |
| Goukaku Boy GOLD - Shikakui Atama o Maruku Suru - Zukei no Tatsujin (Japan) | DMG | 100,0 % sehr gut | 97,5 % gut |
| Goukaku Boy Series - Gakken - Yojijukugo 288 (Japan) | DMG | 102,1 % sehr gut | 101,7 % sehr gut |
| Goukaku Boy Series - Shikakui Atama o Maruku Suru - Kokugo Battle Hen (IE Institute) (Japan) | DMG | 100,2 % sehr gut | 99,6 % sehr gut |
| Goukaku Boy Series - Shikakui Atama o Maruku Suru - Kokugo Battle Hen (Imagineer) (Japan) | DMG | 100,2 % sehr gut | 98,6 % sehr gut |
| Goukaku Boy Series - Shikakui Atama o Maruku Suru - Rika Battle Hen (IE Institute) (Japan) | DMG | 100,6 % sehr gut | 99,2 % sehr gut |
| Goukaku Boy Series - Shikakui Atama o Maruku Suru - Rika Battle Hen (Imagineer) (Japan) | DMG | 100,6 % sehr gut | 99,1 % sehr gut |
| Goukaku Boy Series - Shikakui Atama o Maruku Suru - Sansuu Battle Hen (IE Institute) (Japan) | DMG | 100,6 % sehr gut | 100,5 % sehr gut |
| Goukaku Boy Series - Shikakui Atama o Maruku Suru - Sansuu Battle Hen (Imagineer) (Japan) | DMG | 100,6 % sehr gut | 100,5 % sehr gut |
| Goukaku Boy Series - Shikakui Atama o Maruku Suru - Shakai Battle Hen (IE Institute) (Japan) | DMG | 100,8 % sehr gut | 97,6 % gut |
| Goukaku Boy Series - Shikakui Atama o Maruku Suru - Shakai Battle Hen (Imagineer) (Japan) | DMG | 100,8 % sehr gut | 97,5 % gut |
| Goukaku Boy Series - Shikakui Atama o Maruku Suru - Suuji de Asobou Sansuu Hen (Rev 1) (Japan) | DMG | 101,3 % sehr gut | 100,9 % sehr gut |
| Gourmet Paradise (USA) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Gradius - The Interstellar Assault (USA) | DMG | 100,0 % sehr gut | 99,3 % sehr gut |
| Grand Prix (USA/Europa) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Grand Theft Auto (Europa) | CGB | 83,4 % spielbar | 83,0 % spielbar |
| Grand Theft Auto 2 (Europa) | CGB | 68,6 % eingeschränkt | 60,3 % eingeschränkt |
| Great Greed (USA) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Gremlins 2 - The New Batch (Welt) | DMG | 100,0 % sehr gut | 99,6 % sehr gut |
| Gremlins Unleashed (Europa) | CGB | 99,1 % sehr gut | 99,0 % sehr gut |
| The Grinch (Europa) | CGB | 100,0 % sehr gut | 99,4 % sehr gut |
| Gurander Musashi RV (Japan) | SGB | 99,8 % sehr gut | 99,6 % sehr gut |
| Gute Zeiten Schlechte Zeiten Quiz (Deutschland) | CGB | 99,8 % sehr gut | 98,8 % sehr gut |
| Hal Wrestling (USA) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Halloween Racer (Europa) | CGB | 79,3 % eingeschränkt | 63,5 % eingeschränkt |
| Hammerin' Harry - Ghost Building Company (Japan) | DMG | 99,7 % sehr gut | 98,8 % sehr gut |
| Hammerin' Harry - Ghost Building Company (USA) | DMG | 99,7 % sehr gut | 98,7 % sehr gut |
| Hamtaro - Ham-Hams Unite (Europa) | CGB | 99,9 % sehr gut | 94,9 % gut |
| Harvest Moon (Deutschland) | CGB | 99,5 % sehr gut | 99,5 % sehr gut |
| Harvest Moon (Europa) | CGB | 99,5 % sehr gut | 99,5 % sehr gut |
| Harvest Moon 2 GBC (Deutschland) | CGB | 98,7 % sehr gut | 97,0 % gut |
| Harvest Moon 2 GBC (Europa) | CGB | 98,7 % sehr gut | 97,1 % gut |
| Harvest Moon GB (USA) | SGB | 99,6 % sehr gut | 98,9 % sehr gut |
| Hatris (USA) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Hayaosi Kuizu - The King of Quiz (Japan) | SGB | 100,1 % sehr gut | 99,3 % sehr gut |
| Head On (Japan) | DMG | 100,5 % sehr gut | 100,5 % sehr gut |
| Heavyweight Championship Boxing (USA) | DMG | 100,1 % sehr gut | 99,8 % sehr gut |
| Heiankyo Alien (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Heiankyo Alien (USA) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Hercules (USA) | SGB | 99,9 % sehr gut | 96,4 % gut |
| Hercules - The Legendary Journeys (USA) | CGB | 97,6 % gut | 79,9 % eingeschränkt |
| Hercules Eikou (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Heroes of Might and Magic (Europa) | CGB | 94,5 % gut | 91,0 % spielbar |
| Higashio Osamu Kanshuu Pro Yakyuu Stadium '91 (Japan) | DMG | 100,0 % sehr gut | 95,9 % gut |
| Higashio Osamu Kanshuu Pro Yakyuu Stadium '92 (Japan) | DMG | 100,1 % sehr gut | 95,0 % gut |
| High Stakes Gambling (USA) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Hinsyutu Eibunpo (Japan) | DMG | 101,4 % sehr gut | 101,1 % sehr gut |
| Hiryuu Gaiden (Japan) | DMG | 100,1 % sehr gut | 99,3 % sehr gut |
| Hit the Ice (USA/Europa) | DMG | 100,1 % sehr gut | 95,8 % gut |
| Hitoride Dekirumon - Cooking Densetsu (Japan) | DMG | 100,1 % sehr gut | 100,0 % sehr gut |
| Hoi Hoi - Gameboy Ban (Japan) | DMG | 100,2 % sehr gut | 100,1 % sehr gut |
| Hokuto no Ken - Fist of the North Star (Japan) | DMG | 100,1 % sehr gut | 100,0 % sehr gut |
| Hollywood Pinball (Europa) | CGB | 98,3 % sehr gut | 98,0 % sehr gut |
| Holy Magic Century (Europa) | CGB | 100,1 % sehr gut | 100,1 % sehr gut |
| Home Alone (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Home Alone (USA) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Home Alone 2 (USA) [512-Byte-Kopierer-Header entfernt] | DMG | 100,1 % sehr gut | 100,1 % sehr gut |
| Hon Shougi (Japan) | SGB | 100,0 % sehr gut | 99,5 % sehr gut |
| Hong Kong (Japan) | DMG | 100,2 % sehr gut | 100,2 % sehr gut |
| Honmei Boy (Japan) | DMG | 102,2 % sehr gut | 102,2 % sehr gut |
| Hook (Europa) | DMG | 100,2 % sehr gut | 98,3 % sehr gut |
| Hook (Japan) | DMG | 100,2 % sehr gut | 100,2 % sehr gut |
| Hook (USA) | DMG | 100,2 % sehr gut | 100,2 % sehr gut |
| Hoshi no Kirby (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Hoshi no Kirby (Rev 1) (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Hoshi no Kirby 2 (SGB Enhanced) (Japan) | SGB | 100,0 % sehr gut | 99,6 % sehr gut |
| Houghton Mifflin Spell Checker and Calculator (USA) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Hudson Hawk (Japan) | DMG | 100,0 % sehr gut | 99,5 % sehr gut |
| Hudson Hawk (USA) | DMG | 100,0 % sehr gut | 95,5 % gut |
| Hugo (Europa) | SGB | 101,5 % sehr gut | 100,0 % sehr gut |
| Hugo - Black Diamond Fever E M11 | CGB | 99,3 % sehr gut | 96,1 % gut |
| Hugo - The Evil Mirror (Europa) | CGB | 99,5 % sehr gut | 96,3 % gut |
| Hugo 2 (Deutschland) | DMG | 100,1 % sehr gut | 99,7 % sehr gut |
| Hugo 2.5 (Deutschland) | CGB | 86,2 % spielbar | 81,2 % spielbar |
| Humans, The (Europa) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Humans, The (USA) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Hunchback of Notre Dame, The - Topsy Turvy Games (USA) | SGB | 92,5 % gut | 80,9 % spielbar |
| Hunt for Red October, The (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Hunt for Red October, The (USA) | DMG | 100,1 % sehr gut | 98,6 % sehr gut |
| Hype - The Time Quest (Europa) (M8) | CGB | 99,3 % sehr gut | 93,8 % gut |
| Hyper Black Bass '95 (Japan) | DMG | 100,1 % sehr gut | 99,8 % sehr gut |
| Hyper Black Bass (Japan) | DMG | 100,1 % sehr gut | 99,8 % sehr gut |
| Hyper Dunk (USA) | DMG | 100,0 % sehr gut | 95,0 % gut |
| Hyper Lode Runner (Welt) (Rev 1) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Ikari no Yousai (Japan) | DMG | 100,1 % sehr gut | 100,0 % sehr gut |
| Ikari no Yousai 2 (Japan) | DMG | 100,0 % sehr gut | 99,8 % sehr gut |
| In Your Face (USA) | DMG | 100,3 % sehr gut | 99,9 % sehr gut |
| Incredible Crash Dummies, The (USA) | DMG | 100,0 % sehr gut | 99,7 % sehr gut |
| Indiana Jones and the Last Crusade (Japan) | DMG | 100,0 % sehr gut | 92,9 % gut |
| Indiana Jones and the Last Crusade (USA/Europa) | DMG | 100,0 % sehr gut | 92,9 % gut |
| InfoGenius Systems - Personal Organizer with Phone Book (Europa) | DMG | 100,0 % sehr gut | 99,6 % sehr gut |
| Initial D Gaiden (Japan) | SGB | 100,0 % sehr gut | 99,5 % sehr gut |
| Inspector Gadget - Operation Madkactus (Europa) | CGB | 98,0 % sehr gut | 80,0 % spielbar |
| International Karate (Europa) | CGB | 68,0 % eingeschränkt | 69,6 % eingeschränkt |
| International Superstar Soccer '99 (USA) | CGB | 100,0 % sehr gut | 84,2 % spielbar |
| International Superstar Soccer (USA) | SGB | 100,0 % sehr gut | 88,2 % spielbar |
| International Superstar Soccer 2000 (Europa) | CGB | 82,9 % spielbar | 71,0 % eingeschränkt |
| International Track & Field (Europa) | CGB | 99,2 % sehr gut | 97,7 % gut |
| International Track & Field - Summer Games (Europa) | CGB | 101,5 % sehr gut | 94,3 % gut |
| Iron League (Japan) | DMG | 100,0 % sehr gut | 97,9 % gut |
| Ironman - X-O Manowar in Heavy Metal (USA) | SGB | 100,1 % sehr gut | 99,5 % sehr gut |
| Ishido (USA) | DMG | 100,0 % sehr gut | 96,7 % gut |
| Ishidou (Japan) | DMG | 100,0 % sehr gut | 98,0 % sehr gut |
| Itchy & Scratchy - Miniature Golf Madness (USA) | DMG | 100,0 % sehr gut | 97,4 % gut |
| Itsudemo Nyanto Wonderful (Japan) | SGB | 100,0 % sehr gut | 100,0 % sehr gut |
| J.Cup Soccer (Japan) | DMG | 100,2 % sehr gut | 89,2 % spielbar |
| J.League Big Wave Soccer (Japan) | SGB | 99,5 % sehr gut | 93,2 % gut |
| J.League Fighting Soccer (Japan) | DMG | 100,4 % sehr gut | 100,4 % sehr gut |
| J.League Live '95 (Japan) | SGB | 100,0 % sehr gut | 100,0 % sehr gut |
| J.League Supporter Soccer (Japan) | SGB | 100,0 % sehr gut | 99,8 % sehr gut |
| J.League Winning Goal (Japan) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Jack Nicklaus Golf (Frankreich) | DMG | 100,2 % sehr gut | 100,1 % sehr gut |
| Jack Nicklaus Golf (USA) | DMG | 100,1 % sehr gut | 100,1 % sehr gut |
| James Bond 007 (SGB Enhanced) (USA/Europa) | SGB | 100,2 % sehr gut | 100,2 % sehr gut |
| Jankenman (Japan) | DMG | 100,0 % sehr gut | 98,7 % sehr gut |
| Janshirou (Japan) | DMG | 100,1 % sehr gut | 100,1 % sehr gut |
| Janshirou 2 (Japan) | DMG | 100,1 % sehr gut | 100,1 % sehr gut |
| Jantaku Boy (Japan) | DMG | 100,2 % sehr gut | 96,9 % gut |
| Jay und Die Spielzeugdiebe (Deutschland) | CGB | 100,0 % sehr gut | 98,4 % sehr gut |
| Jeep Jamboree (USA) | DMG | 100,0 % sehr gut | 97,4 % gut |
| Jelly Boy (USA) | DMG | 100,1 % sehr gut | 99,9 % sehr gut |
| Jeopardy! (USA) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Jeopardy! - Platinum Edition (SGB Enhanced) (USA) | SGB | 100,0 % sehr gut | 100,0 % sehr gut |
| Jeopardy! - Sports Edition (USA) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Jeopardy! - Teen Tournament (USA) | SGB | 100,0 % sehr gut | 100,0 % sehr gut |
| Jetsons, The (USA) | DMG | 100,0 % sehr gut | 99,4 % sehr gut |
| Jida Igeki (Japan) | DMG | 101,6 % sehr gut | 101,6 % sehr gut |
| Jikuu Senki Mu (Japan) | DMG | 100,1 % sehr gut | 98,9 % sehr gut |
| Jim Henson's Bear in the Big Blue House (Europa) | CGB | 59,9 % kaum spielbar | 52,1 % kaum spielbar |
| Jim Hensons Muppets (Europa) | CGB | 98,5 % sehr gut | 94,2 % gut |
| Jimmy Connors Tennis (Japan) | DMG | 100,0 % sehr gut | 98,0 % sehr gut |
| Jimmy Connors Tennis (USA) | DMG | 100,0 % sehr gut | 98,0 % sehr gut |
| Jimmy White's Cueball (Europa) | CGB | 97,3 % gut | 96,7 % gut |
| Jinsei (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Jinsei Game (Japan) | SGB | 100,1 % sehr gut | 99,9 % sehr gut |
| Jissen Mahjong Kyoshitsu (Japan) | SGB | 101,5 % sehr gut | 100,8 % sehr gut |
| Joe & Mac (USA) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Joe & Mac - Caveman Ninja (Europa) | DMG | 100,2 % sehr gut | 95,8 % gut |
| Jordan vs Bird - One-on-One (Japan) | DMG | 100,0 % sehr gut | 92,3 % gut |
| Jordan vs Bird - One-on-One (USA) | DMG | 100,0 % sehr gut | 92,3 % gut |
| Joshua & the Battle of Jericho (USA) (Unl) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Judge Dredd (Japan) | DMG | 100,0 % sehr gut | 99,5 % sehr gut |
| Judge Dredd (USA) | DMG | 100,0 % sehr gut | 99,6 % sehr gut |
| The Jungle Book - Mowglis Wild Adventure (Europa) | CGB | 91,7 % spielbar | 82,9 % spielbar |
| Jungle Book, The (USA) | DMG | 100,0 % sehr gut | 99,7 % sehr gut |
| Jungle Strike (Europa) | DMG | 100,2 % sehr gut | 100,1 % sehr gut |
| Jungle Strike (USA) | DMG | 100,2 % sehr gut | 100,1 % sehr gut |
| Jungle Wars (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Jurassic Boy 2 (Europa) | CGB | 100,1 % sehr gut | 98,6 % sehr gut |
| Jurassic Park (Europa) | DMG | 100,0 % sehr gut | 99,6 % sehr gut |
| Jurassic Park (USA) | DMG | 100,1 % sehr gut | 88,5 % spielbar |
| Jurassic Park - Lost World, The (USA) | SGB | 100,0 % sehr gut | 99,6 % sehr gut |
| Jurassic Park 2 - The Chaos Continues (USA/Europa) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Jurassic Park 3 (Unl) | DMG | 100,1 % sehr gut | 97,7 % gut |
| Kachiu Mayoso Keiba Kizoku Ex '94 (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Kachiu Mayoso Keiba Kizoku Ex '95 (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Kaeptn Blaubaer - Die verrueckte Schatzsuche (Deutschland) | CGB | 98,2 % sehr gut | 97,6 % gut |
| Kaeruno Tameni (Japan) | DMG | 100,2 % sehr gut | 95,3 % gut |
| Kaguyahime (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Kaisen Game - Radarmission (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Kandume Monsters (Japan) | SGB | 87,0 % spielbar | 80,7 % spielbar |
| Kanjiro (Japan) | SGB | 96,5 % gut | 96,1 % gut |
| Kanyoku Kotowaza 210 (Japan) | DMG | 102,0 % sehr gut | 101,6 % sehr gut |
| Karamucho Ziken (Japan) | SGB | 97,9 % gut | 97,6 % gut |
| Kaseki Reborn (Japan) | SGB | 96,7 % gut | 96,3 % gut |
| Kaseki Sousei Reborn (Japan) (Rev 1) (SGB Enhanced) | SGB | 96,7 % gut | 96,3 % gut |
| Kattobi Road (Japan) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Kawa no Nushi Tsuri 3 (Japan) | SGB | 99,8 % sehr gut | 88,7 % spielbar |
| Keep the Balance (Europa) | CGB | 91,4 % spielbar | 73,2 % eingeschränkt |
| Keiba Kizoku (Japan) | DMG | 100,0 % sehr gut | 99,1 % sehr gut |
| Keitai Keiba 8 Special (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Ken Griffey Jr. Presents Major League Baseball (USA) | SGB | 100,2 % sehr gut | 90,8 % spielbar |
| KendanAndTheGemOfEru | DMG | 100,0 % sehr gut | 99,4 % sehr gut |
| Kesamaru (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Kick Boxing, The (Japan) | DMG | 100,1 % sehr gut | 86,2 % spielbar |
| Kid Dracula (USA) | DMG | 100,0 % sehr gut | 95,3 % gut |
| Kid Icarus - Of Myths and Monsters (USA/Europa) | DMG | 100,2 % sehr gut | 99,0 % sehr gut |
| Killer Instinct (USA) | SGB | 100,3 % sehr gut | 86,6 % spielbar |
| King James Bible (USA) (Unl) | DMG | 100,3 % sehr gut | 100,3 % sehr gut |
| King of Fighters '95, The (SGB Enhanced) (Europa) | SGB | 100,1 % sehr gut | 99,1 % sehr gut |
| King of Fighters '95, The (USA) | SGB | 100,1 % sehr gut | 99,5 % sehr gut |
| King of Fighters 98, The (Unl) | SGB | 100,5 % sehr gut | 95,4 % gut |
| King of Fighters, The - Heat of Battle (SGB Enhanced) (Europa) | SGB | 100,2 % sehr gut | 99,2 % sehr gut |
| King of the Zoo (Japan) | DMG | 100,1 % sehr gut | 99,9 % sehr gut |
| Kingdom Crusade (USA) | DMG | 100,5 % sehr gut | 99,2 % sehr gut |
| Kingyo Chuuihou! 2 (Japan) | DMG | 100,0 % sehr gut | 99,8 % sehr gut |
| Kinin Koumaroku Oni (Japan) (Rev 1) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Kinnikuman DM (Japan) | DMG | 100,1 % sehr gut | 100,1 % sehr gut |
| Kira Kira Kids (Japan) | SGB | 100,0 % sehr gut | 100,0 % sehr gut |
| Kirby - Tilt n Tumble (USA) | CGB | 99,3 % sehr gut | 85,6 % spielbar |
| Kirby no Block Ball (SGB Enhanced) (Japan) | SGB | 100,0 % sehr gut | 99,8 % sehr gut |
| Kirby no Pinball (Japan) | DMG | 102,1 % sehr gut | 102,1 % sehr gut |
| Kirby's Block Ball (USA) | SGB | 99,4 % sehr gut | 99,2 % sehr gut |
| Kirby's Dream Land (USA/Europa) | DMG | 100,0 % sehr gut | 99,0 % sehr gut |
| Kirby's Dream Land 2 (USA) | SGB | 100,0 % sehr gut | 99,6 % sehr gut |
| Kirby's Pinball Land (USA) | DMG | 103,1 % sehr gut | 103,1 % sehr gut |
| Kirby's Star Stacker (USA) | SGB | 100,0 % sehr gut | 100,0 % sehr gut |
| Kirikou (Europa) | CGB | 99,5 % sehr gut | 99,3 % sehr gut |
| Kitarou (Japan) | SGB | 100,0 % sehr gut | 99,8 % sehr gut |
| Kitchin Panic (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Kiteretu Zyuraki (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Klax (Japan) | DMG | 100,1 % sehr gut | 100,1 % sehr gut |
| Klax (USA) | DMG | 100,1 % sehr gut | 100,0 % sehr gut |
| Klustar (Europa) | CGB | 100,1 % sehr gut | 100,1 % sehr gut |
| Knight Quest (Japan) | DMG | 100,3 % sehr gut | 100,2 % sehr gut |
| Knight Quest (USA) | DMG | 100,3 % sehr gut | 100,2 % sehr gut |
| Koi Wa Kakehiki (Japan) | DMG | 100,2 % sehr gut | 100,2 % sehr gut |
| Kokiatsu Boy (Japan) | SGB | 100,1 % sehr gut | 99,3 % sehr gut |
| Konami Basketball (Japan) | DMG | 100,0 % sehr gut | 95,1 % gut |
| Konami Collection 1 (Japan) | SGB | 100,3 % sehr gut | 99,4 % sehr gut |
| Konami Collection 2 (Japan) | SGB | 100,1 % sehr gut | 97,0 % gut |
| Konami Collection 3 (Japan) | SGB | 100,0 % sehr gut | 99,8 % sehr gut |
| Konami Collection 4 (Japan) | SGB | 100,1 % sehr gut | 99,4 % sehr gut |
| Konami GB Collection Vol.1 (Europa) | CGB | 100,0 % sehr gut | 99,4 % sehr gut |
| Konami GB Collection Vol.2 (Europa) | CGB | 99,9 % sehr gut | 98,9 % sehr gut |
| Konami GB Collection Vol.3 (Europa) | CGB | 72,7 % eingeschränkt | 70,3 % eingeschränkt |
| Konami GB Collection Vol.4 (Europa) | CGB | 99,8 % sehr gut | 99,0 % sehr gut |
| Konami Golf (Europa) | DMG | 101,5 % sehr gut | 99,3 % sehr gut |
| Konami Golf (Japan) | DMG | 101,5 % sehr gut | 98,9 % sehr gut |
| Konami Ice Hockey (Japan) | DMG | 100,0 % sehr gut | 98,9 % sehr gut |
| Konami Sports (Japan) | DMG | 100,0 % sehr gut | 98,8 % sehr gut |
| Konami Winter Games (Europa) | CGB | 94,2 % gut | 92,7 % gut |
| Konchuu Hakase (Japan) | SGB | 100,0 % sehr gut | 98,2 % sehr gut |
| Konchuu Hakase (Rev 1) (SGB Enhanced) (Japan) | SGB | 100,0 % sehr gut | 98,2 % sehr gut |
| Korodice (Japan) | DMG | 100,0 % sehr gut | 99,3 % sehr gut |
| Koukou Nyuushi Deru Jun - Kanji Mondai no Seifuku (Japan) | DMG | 102,2 % sehr gut | 101,0 % sehr gut |
| Koukou Nyuushi Rika - Anki Point 250 (Japan) | DMG | 101,4 % sehr gut | 101,0 % sehr gut |
| Krusty World (Japan) | DMG | 100,0 % sehr gut | 99,8 % sehr gut |
| Kumano Putaru (Japan) | SGB | 100,1 % sehr gut | 100,0 % sehr gut |
| Kung-Fu Master (USA) | DMG | 100,1 % sehr gut | 100,0 % sehr gut |
| Kwirk (USA/Europa) | DMG | 100,1 % sehr gut | 97,4 % gut |
| Kyorochan Land (Japan) | DMG | 100,0 % sehr gut | 99,7 % sehr gut |
| Kyoudai Jingi (Japan) | DMG | 100,0 % sehr gut | 99,6 % sehr gut |
| La Sa Ma Chuan Qi - Story of Lasama (Unlicensed) [Fixed] | DMG | nicht spielbar | nicht spielbar |
| La Sa Ma Chuan Qi - Story of Lasama (Unlicensed) [Raw Dump] | DMG | 0,0 % nicht spielbar | 0,0 % nicht spielbar |
| la sa ma chuan qi - story of lasama (unlicensed) [raw dump] [trimmed] | DMG | 0,0 % nicht spielbar | 0,0 % nicht spielbar |
| Lamborghini American Challenge (USA) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Land Before Time, The (Europa) | CGB | 100,0 % sehr gut | 89,6 % spielbar |
| Last Action Hero (USA) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Laura (Europa) (En/Fr/De/Es/It/Nl/Sv/Da) | CGB | 99,5 % sehr gut | 98,1 % sehr gut |
| Laura (Europa) (M8) | CGB | 99,5 % sehr gut | 98,1 % sehr gut |
| Lawnmower Man, The (USA) | DMG | 90,9 % spielbar | 86,6 % spielbar |
| Lazlos' Leap (USA) | DMG | 100,1 % sehr gut | 100,1 % sehr gut |
| Le Mans 24 Hours (Europa) | CGB | 68,4 % eingeschränkt | 60,3 % eingeschränkt |
| Le Roi Lion - La Formidable Aventure de Simba (Frankreich, Rev, 1) | CGB | 99,2 % sehr gut | 83,8 % spielbar |
| Legend (Japan) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Legend of Prince Valiant, The (Europa) | DMG | 100,5 % sehr gut | 98,4 % sehr gut |
| Legend of the River King (Deutschland) | CGB | 98,8 % sehr gut | 98,0 % sehr gut |
| Legend of the River King 2 (Europa) | CGB | 98,8 % sehr gut | 95,9 % gut |
| Legend of the River King GB (Europa) | CGB | 98,8 % sehr gut | 98,0 % sehr gut |
| Legend of the River King GB (SGB Enhanced) (A) | SGB | 99,8 % sehr gut | 99,0 % sehr gut |
| Legend of the River King GB (USA) | SGB | 99,8 % sehr gut | 99,0 % sehr gut |
| The Legend of Zelda - Links Awakening DX (Deutschland) | CGB | 101,0 % sehr gut | 100,7 % sehr gut |
| The Legend of Zelda - Links Awakening DX (Frankreich) | CGB | 101,0 % sehr gut | 100,7 % sehr gut |
| The Legend of Zelda - Links Awakening DX (Rev, 1, Deutschland) | CGB | 101,0 % sehr gut | 100,7 % sehr gut |
| The Legend of Zelda - Links Awakening DX (Rev, 1, Frankreich) | CGB | 101,0 % sehr gut | 100,7 % sehr gut |
| The Legend of Zelda - Oracle of Ages (Europa) | CGB | 99,3 % sehr gut | 98,9 % sehr gut |
| The Legend of Zelda - Oracle of Seasons (Europa) | CGB | 99,5 % sehr gut | 93,8 % gut |
| Legend of Zelda, The - Link's Awakening (C) | DMG | 100,2 % sehr gut | 100,2 % sehr gut |
| Legend of Zelda, The - Link's Awakening (Deutschland) | DMG | 100,2 % sehr gut | 100,2 % sehr gut |
| Legend of Zelda, The - Link's Awakening (Frankreich) | DMG | 100,2 % sehr gut | 100,2 % sehr gut |
| Legend of Zelda, The - Link's Awakening (Rev 1) (USA/Europa) | DMG | 100,2 % sehr gut | 100,2 % sehr gut |
| Legend of Zelda, The - Link's Awakening (Rev 2) (USA/Europa) | DMG | 100,2 % sehr gut | 100,2 % sehr gut |
| Legend of Zelda, The - Link's Awakening (USA/Europa) | DMG | 100,2 % sehr gut | 100,2 % sehr gut |
| LEGO Alpha Team (Europa) | CGB | 100,0 % sehr gut | 100,0 % sehr gut |
| LEGO Island 2 - The Brickster's Revenge (Europa) | CGB | 99,9 % sehr gut | 86,9 % spielbar |
| LEGO Racers Europe EnFrDeEsItNlPtSvNoDa | CGB | 95,0 % gut | 93,8 % gut |
| LEGO Stunt Rally (Europa) | CGB | 89,1 % spielbar | 79,1 % eingeschränkt |
| Lemmings (Europa) | DMG | 100,0 % sehr gut | 96,5 % gut |
| Lemmings (Japan) | DMG | 100,0 % sehr gut | 96,5 % gut |
| Lemmings (Rev 1) (Europa) | DMG | 100,0 % sehr gut | 96,5 % gut |
| Lemmings (USA) | DMG | 100,0 % sehr gut | 96,5 % gut |
| Lemmings 2 - The Tribes (USA) | DMG | 100,1 % sehr gut | 97,5 % gut |
| Les aventures de Buzz lEclair (Frankreich) | CGB | 97,1 % gut | 97,7 % gut |
| Les Aventures De TinTin - Le Temple du Soleil (Europa) | CGB | 99,9 % sehr gut | 97,1 % gut |
| Les Aventures De TinTin - Le Temple du Soleil (Europa) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Les Razmoket - 100 Angelica (Frankreich) | CGB | 99,2 % sehr gut | 98,9 % sehr gut |
| Les Razmoket - Voyages dans le Temps (Frankreich) | CGB | 99,3 % sehr gut | 82,1 % spielbar |
| Les Razmoket a Paris - Le Film (Frankreich) | CGB | 96,1 % gut | 95,1 % gut |
| Les Roi Lion - Les Adventures de Simba (Frankreich) | CGB | 99,2 % sehr gut | 83,8 % spielbar |
| Les Visiteurs (Frankreich) | CGB | 99,6 % sehr gut | 98,2 % sehr gut |
| Lethal Weapon (USA) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Lingo (Europa) | DMG | 100,1 % sehr gut | 97,1 % gut |
| Lion King, The (Europa) | DMG | 100,0 % sehr gut | 86,6 % spielbar |
| Lion King, The (USA) | DMG | 100,0 % sehr gut | 86,1 % spielbar |
| Lion King, The (Welt) (Disney Classic Games) | DMG | 100,0 % sehr gut | 86,1 % spielbar |
| Litti's Summer Sports (Deutschland) | DMG | 100,0 % sehr gut | 89,2 % spielbar |
| Little Indian in Big City (USA) | SGB | 100,0 % sehr gut | 97,6 % gut |
| Little Master (Japan) | DMG | 100,8 % sehr gut | 100,7 % sehr gut |
| Little Master 2 (Japan) | DMG | 99,8 % sehr gut | 97,1 % gut |
| Little Mermaid II, The - Pinball Frenzy (Europa) | CGB | 98,6 % sehr gut | 95,3 % gut |
| Little Mermaid, The (Europa) | DMG | 100,0 % sehr gut | 99,0 % sehr gut |
| Little Mermaid, The (USA) | DMG | 100,0 % sehr gut | 99,0 % sehr gut |
| LNF Stars 2001 (Frankreich) | CGB | 99,9 % sehr gut | 99,8 % sehr gut |
| Lock n' Chase ~ Lock 'n' Chase (Welt) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Logical (USA) (THQ) | CGB | 94,0 % gut | 73,6 % eingeschränkt |
| Lolo no Daibouken (Japan) | DMG | 100,8 % sehr gut | 100,7 % sehr gut |
| Looney Tunes (GB Compatible) (Europa) | CGB | 100,0 % sehr gut | 100,0 % sehr gut |
| Looney Tunes (Japan) | DMG | 100,0 % sehr gut | 99,2 % sehr gut |
| Looney Tunes (USA) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Looney Tunes Collector - Martian Alert (Europa) | CGB | 99,5 % sehr gut | 96,9 % gut |
| Looney Tunes Collector - Martian Revenge (Europa) | CGB | 89,8 % spielbar | 88,3 % spielbar |
| Looney Tunes Racing (Europa) | CGB | 1717,5 % sehr gut | 99,9 % sehr gut |
| Loopz (USA) | DMG | 100,0 % sehr gut | 99,4 % sehr gut |
| Lucky Luke (Europa) | CGB | 99,9 % sehr gut | 99,0 % sehr gut |
| Lucky Luke (Europa) | DMG | 100,0 % sehr gut | 99,8 % sehr gut |
| Lucky Luke - Desperado Train (Europa) | CGB | 94,9 % gut | 90,8 % spielbar |
| Lucky Monkey (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Lucle (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Lufia - The Legend Returns (Europa) | CGB | 98,3 % sehr gut | 93,6 % gut |
| Lunar Lander (Japan) | DMG | 100,1 % sehr gut | 94,0 % gut |
| M&M's Minis Madness (Europa) | CGB | 99,6 % sehr gut | 99,0 % sehr gut |
| Mach Go Go Go (Japan) | SGB | 99,9 % sehr gut | 99,6 % sehr gut |
| Madden '95 (USA/Europa) | SGB | 98,6 % sehr gut | 95,0 % gut |
| Madden '96 (USA) | SGB | 99,9 % sehr gut | 99,8 % sehr gut |
| Madden '97 (USA) | SGB | 99,9 % sehr gut | 99,7 % sehr gut |
| Magic Ball (Unl) | DMG | 100,1 % sehr gut | 100,0 % sehr gut |
| Magic Maze (Sachen) | DMG | 100,0 % sehr gut | 99,1 % sehr gut |
| Magical Drop (Europa) | CGB | 67,8 % eingeschränkt | 57,4 % kaum spielbar |
| Magical Talulutokun - Raiba Zone Panic (Japan) | DMG | 100,1 % sehr gut | 100,0 % sehr gut |
| Magical Tetris Challenge (Europa) | CGB | 100,0 % sehr gut | 99,4 % sehr gut |
| Magical Tetris Challenge (Rev 1) (Europa) | CGB | 100,0 % sehr gut | 99,4 % sehr gut |
| Magical Tower (Sachen 4-in-1 Vol. 5) (Unl) | DMG | 100,0 % sehr gut | 99,2 % sehr gut |
| Magnetic Soccer (USA) | DMG | 100,1 % sehr gut | 92,9 % gut |
| Mahou Kishi Rayearth (Japan) | SGB | 99,9 % sehr gut | 98,6 % sehr gut |
| Mahou Kishi Rayearth 2nd - The Missing Colors (Japan) | SGB | 100,0 % sehr gut | 97,5 % gut |
| Mahoujin Guru Guru (Japan) | SGB | 99,9 % sehr gut | 98,2 % sehr gut |
| Makai Toushi Sa-Ga (Rev 1) (Japan) | DMG | 100,0 % sehr gut | 97,2 % gut |
| Makai Toushi Sa-Ga (Welt) (Ja) (Rev 1) (Collection of SaGa) | DMG | 100,0 % sehr gut | 97,2 % gut |
| Makai Toushi SaGa (Japan) | DMG | 100,0 % sehr gut | 94,8 % gut |
| Makai-Mura Gaiden (Japan) | DMG | 100,0 % sehr gut | 99,5 % sehr gut |
| Malibu Beach Volleyball (USA) | DMG | 100,1 % sehr gut | 100,0 % sehr gut |
| Mani 4 in 1 - Bubble Bobble + Elevator Action + Chase H.Q. + Sagaia (C) | DMG | 100,0 % sehr gut | 99,5 % sehr gut |
| Mani 4 in 1 - Genki Bakuhatsu Gambaruger + Zettai Muteki Raijin-Oh + Zoids Densetsu + Miracle Adventure of Esparks - Ushinawareta Seiseki Perivron (C) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Mani 4 in 1 - R-Type II + Saigo no Nindou + Ganso!! Yancha Maru + Shisenshou - Match-Mania (C) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Mani 4 in 1 - Takahashi Meijin no Bouken-jima II + GB Genjin + Bomber Boy + Milon no Meikyuu Kumikyoku (C) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Mani 4 in 1 - Tetris + Alleyway + Yakuman + Tennis (C) | SGB | 99,5 % sehr gut | 99,2 % sehr gut |
| Mani 4-in-1 (Unl) | SGB | 99,5 % sehr gut | 99,2 % sehr gut |
| Marble Madness (USA) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Mario & Yoshi (Europa) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Mario Golf (Europa) | CGB | 93,8 % gut | 92,5 % gut |
| Mario Tennis (Europa) | CGB | 99,4 % sehr gut | 97,5 % gut |
| Mario's Picross (Japan) | SGB | 99,9 % sehr gut | 99,8 % sehr gut |
| Mario's Picross (USA/Europa) | SGB | 99,9 % sehr gut | 99,7 % sehr gut |
| Mario's Picross 2 (Japan) | SGB | 100,1 % sehr gut | 98,9 % sehr gut |
| Marmalade Boy (Japan) | SGB | 99,1 % sehr gut | 98,5 % sehr gut |
| Maru's Mission (USA) | DMG | 100,1 % sehr gut | 100,0 % sehr gut |
| Masakari Densetsu Kintarou ACG (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Masakari Densetsu Kintarou RPG Hen (Japan) | SGB | 100,0 % sehr gut | 99,3 % sehr gut |
| Mask of Zorro, The (Europa) | CGB | 99,8 % sehr gut | 99,6 % sehr gut |
| Maskrider SD (Japan) | DMG | 100,6 % sehr gut | 98,2 % sehr gut |
| Master Karateka (Japan) | DMG | 100,1 % sehr gut | 100,0 % sehr gut |
| Matthias Sammer Soccer (Deutschland) | SGB | 99,5 % sehr gut | 92,9 % gut |
| Maus, Die (Europa) | CGB | 99,9 % sehr gut | 80,3 % spielbar |
| Maus, Die (Europa) | DMG | 100,1 % sehr gut | 88,2 % spielbar |
| Max (Europa) | DMG | 100,0 % sehr gut | 99,4 % sehr gut |
| Maya the Bee & Her Friends (Europa) | CGB | 100,0 % sehr gut | 99,0 % sehr gut |
| Maya the Bee - Garden Adventures (Europa) | CGB | 99,9 % sehr gut | 81,6 % spielbar |
| Mazekko Monster (Japan) | SGB | 100,8 % sehr gut | 99,2 % sehr gut |
| Mazekko Monster 2 (Japan) | SGB | 99,8 % sehr gut | 97,4 % gut |
| McDonaldland (USA) | DMG | 100,0 % sehr gut | 98,4 % sehr gut |
| Medarot - Kabuto Version (Rev 1) (SGB Enhanced) (Japan) | SGB | 100,0 % sehr gut | 99,9 % sehr gut |
| Medarot - Kuwagata Version (Rev 1) (SGB Enhanced) (Japan) | SGB | 100,0 % sehr gut | 99,9 % sehr gut |
| Medarot Kabuto (Japan) | SGB | 100,0 % sehr gut | 99,9 % sehr gut |
| Medarot Kuwagata (Japan) | SGB | 100,0 % sehr gut | 99,9 % sehr gut |
| Mega Man - Dr. Wily's Revenge (Europa) | DMG | 100,0 % sehr gut | 99,8 % sehr gut |
| Mega Man - Dr. Wily's Revenge (USA) | DMG | 100,0 % sehr gut | 99,8 % sehr gut |
| Mega Man II (Europa) | DMG | 100,1 % sehr gut | 99,9 % sehr gut |
| Mega Man II (USA) | DMG | 100,1 % sehr gut | 100,0 % sehr gut |
| Mega Man III (Europa) | DMG | 100,1 % sehr gut | 94,6 % gut |
| Mega Man III (USA) | DMG | 100,1 % sehr gut | 94,6 % gut |
| Mega Man IV (Europa) | DMG | 100,0 % sehr gut | 98,0 % sehr gut |
| Mega Man IV (USA) | DMG | 100,0 % sehr gut | 98,0 % sehr gut |
| Mega Man V (Europa) | SGB | 100,0 % sehr gut | 96,0 % gut |
| Mega Man V (USA) | SGB | 100,0 % sehr gut | 96,0 % gut |
| Megalit (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Megalit (USA) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| MegaMemory V1.0 by Interact (Europa) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Megami Tensei Gaiden - Last Bible (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Megami Tensei Gaiden - Last Bible II (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Meitantei Conan (Japan) | SGB | 100,0 % sehr gut | 95,0 % gut |
| Meitantei Conan 2 (Japan) | SGB | 100,1 % sehr gut | 100,0 % sehr gut |
| Men In Black 2 - The Series (Europa) | CGB | 98,4 % sehr gut | 96,9 % gut |
| Meng Huan Zhi Xing (Phantasy Star) (Unl) | DMG | 100,0 % sehr gut | 98,6 % sehr gut |
| Mercenary Force (USA/Europa) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Merlin (Europa) | CGB | 99,0 % sehr gut | 84,0 % spielbar |
| Metal Gear Solid (Europa) | CGB | 97,9 % gut | 86,5 % spielbar |
| Metal Jack (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Metal Masters (USA) | DMG | 100,0 % sehr gut | 82,5 % spielbar |
| Metroid II - Return of Samus (Welt) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Mi Tu De Lu (Puzzle Path) (Unl) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Mickey Mouse (Europa) | DMG | 101,6 % sehr gut | 100,8 % sehr gut |
| Mickey Mouse (Japan) | DMG | 100,1 % sehr gut | 98,6 % sehr gut |
| Mickey Mouse - Magic Wand (USA) | SGB | 100,9 % sehr gut | 100,2 % sehr gut |
| Mickey Mouse - Tokyo Disneyland (Japan) | SGB | 100,0 % sehr gut | 92,8 % gut |
| Mickey Mouse II (Japan) | DMG | 101,6 % sehr gut | 100,8 % sehr gut |
| Mickey Mouse IV (Japan) | DMG | 100,2 % sehr gut | 99,4 % sehr gut |
| Mickey Mouse V (Japan) | DMG | 100,8 % sehr gut | 100,5 % sehr gut |
| Mickey Mouse V (Japan) (Rev 1) | DMG | 100,9 % sehr gut | 100,4 % sehr gut |
| Mickey's Dangerous Chase (Europa) | DMG | 100,2 % sehr gut | 99,0 % sehr gut |
| Mickey's Dangerous Chase (Japan) | DMG | 100,2 % sehr gut | 99,0 % sehr gut |
| Mickey's Dangerous Chase (USA) | DMG | 100,2 % sehr gut | 99,0 % sehr gut |
| Mickey's Ultimate Challenge (USA) | DMG | 100,0 % sehr gut | 99,6 % sehr gut |
| Mickeys Racing Adventure USA Europe EnFrDeEsIt | CGB | 99,6 % sehr gut | 90,4 % spielbar |
| Micro Machines (Europa) | DMG | 100,0 % sehr gut | 97,5 % gut |
| Micro Machines 2 (USA) | DMG | 100,0 % sehr gut | 87,8 % spielbar |
| Micro Maniacs (Europa) | CGB | 99,9 % sehr gut | 99,3 % sehr gut |
| Microsoft Entertainment Pack (Europa) | CGB | 74,9 % eingeschränkt | 77,8 % eingeschränkt |
| Microsoft Pinball Arcade (Europa) | CGB | 83,6 % spielbar | 84,3 % spielbar |
| Microsoft Puzzle Collection (Europa) | CGB | 99,6 % sehr gut | 97,5 % gut |
| Midori no Makibaoo (Japan) | SGB | 100,1 % sehr gut | 100,0 % sehr gut |
| Mighty Morphin Power Rangers (USA) | SGB | 100,0 % sehr gut | 99,9 % sehr gut |
| Mighty Morphin Power Rangers - The Movie (USA) | SGB | 99,7 % sehr gut | 98,7 % sehr gut |
| Migrain (Japan) | DMG | 100,0 % sehr gut | 99,5 % sehr gut |
| Mikeneko Holmes (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Millipede - Centipede (USA/Europa) | SGB | 100,0 % sehr gut | 100,0 % sehr gut |
| Milon no Meikyuu Kumikyoku (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Milon's Secret Castle (USA) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Miner 2049er (USA) | DMG | 100,5 % sehr gut | 99,3 % sehr gut |
| Minesweeper (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Mini 4 Boy (Japan) [512-Byte-Kopierer-Header entfernt] | DMG | 99,9 % sehr gut | 97,9 % gut |
| Mini 4 Boy II - Final Evolution (Japan) | SGB | 99,9 % sehr gut | 99,4 % sehr gut |
| Mini Putt (Japan) | DMG | 100,3 % sehr gut | 97,9 % gut |
| Minolta Camera Test Cart 2420 (USA) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Miracle Adventure of Esparks (Japan) | DMG | 100,1 % sehr gut | 99,5 % sehr gut |
| Missile Command (Europa) | CGB | 88,5 % spielbar | 90,7 % spielbar |
| Missile Command (USA) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Mission Impossible (Europa) | CGB | 99,8 % sehr gut | 97,6 % gut |
| MMs Minis Madness (Deutschland) | CGB | 99,6 % sehr gut | 99,0 % sehr gut |
| Mobile Police Patlabor (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Mogu Mogu Gombo (Japan) | SGB | 100,0 % sehr gut | 99,9 % sehr gut |
| Mogu Mogu Q (Japan) | SGB | 99,3 % sehr gut | 98,9 % sehr gut |
| Mogura De Pon! (Japan) | DMG | 100,1 % sehr gut | 100,1 % sehr gut |
| Moguranya (Japan) | SGB | 99,5 % sehr gut | 98,7 % sehr gut |
| Mole Mania (USA) | SGB | 99,5 % sehr gut | 98,7 % sehr gut |
| Momotarou Collection (Japan) | SGB | 99,9 % sehr gut | 95,8 % gut |
| Momotarou Collection 2 (SGB Enhanced) (Japan) | SGB | 99,8 % sehr gut | 99,5 % sehr gut |
| Momotarou Dengeki (Japan) | DMG | 100,0 % sehr gut | 97,6 % gut |
| Momotarou Dengeki 2 (Japan) | SGB | 99,8 % sehr gut | 97,3 % gut |
| Momotarou Densetsu Gaiden (Japan) | DMG | 100,0 % sehr gut | 97,0 % gut |
| Momotetsu Jr. (Japan) | SGB | 100,0 % sehr gut | 100,0 % sehr gut |
| Monde Perdu, Le - Jurassic Park (Frankreich) (SGB Enhanced) | SGB | 100,0 % sehr gut | 96,3 % gut |
| Monkey Puncher (Europa) | CGB | 99,9 % sehr gut | 99,2 % sehr gut |
| Monopoly (Europa) | DMG | 100,1 % sehr gut | 100,0 % sehr gut |
| Monopoly (Japan) | DMG | 100,1 % sehr gut | 100,0 % sehr gut |
| Monopoly (USA) | DMG | 100,1 % sehr gut | 100,0 % sehr gut |
| Monster Maker (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Monster Maker - Barcode Saga (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Monster Maker 2 (Japan) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Monster Max (USA) | DMG | 100,0 % sehr gut | 99,7 % sehr gut |
| Monster Race (SGB Enhanced) (Japan) | SGB | 100,0 % sehr gut | 97,7 % gut |
| Monster Race Other (Japan) | SGB | 100,0 % sehr gut | 96,3 % gut |
| Monster Truck (Japan) | DMG | 100,0 % sehr gut | 99,8 % sehr gut |
| Monster Truck Wars (USA) | DMG | 100,5 % sehr gut | 100,1 % sehr gut |
| Monsters, Inc. (En/Es/Nl) (Europa) | CGB | 99,4 % sehr gut | 89,5 % spielbar |
| Monsters, Inc. (En/Fr/It) (Europa) | CGB | 99,4 % sehr gut | 89,5 % spielbar |
| Monsters, Inc. (Rev 1) (Europa) | CGB | 99,4 % sehr gut | 89,4 % spielbar |
| Montezuma's Return (Europa) | DMG | 100,1 % sehr gut | 99,1 % sehr gut |
| Montezumas Return (Europa) | CGB | 96,8 % gut | 96,1 % gut |
| Moomin's Tale (USA) | CGB | 99,0 % sehr gut | 98,5 % sehr gut |
| Moorhuhn 2 - Die Jagd geht weiter (Deutschland) | CGB | 97,5 % gut | 86,2 % spielbar |
| Moorhuhn 3 - ...Es Gibt Huhn! (Europa) | CGB | 99,0 % sehr gut | 84,8 % spielbar |
| Mortal Kombat & Mortal Kombat II (USA/Europa) | DMG | 100,0 % sehr gut | 92,8 % gut |
| Mortal Kombat (Japan) | DMG | 100,0 % sehr gut | 89,6 % spielbar |
| Mortal Kombat (USA) | DMG | 100,0 % sehr gut | 85,2 % spielbar |
| Mortal Kombat 3 (Europa) | DMG | 100,2 % sehr gut | 91,8 % spielbar |
| Mortal Kombat 3 (USA) | DMG | 100,2 % sehr gut | 91,3 % spielbar |
| Mortal Kombat 4 (Deutschland) | CGB | 100,1 % sehr gut | 92,0 % gut |
| Mortal Kombat 4 (USA/Europa) | CGB | 100,1 % sehr gut | 92,4 % gut |
| Mortal Kombat I & II (Japan) | DMG | 100,0 % sehr gut | 92,8 % gut |
| Mortal Kombat II (Japan) | DMG | 100,1 % sehr gut | 98,6 % sehr gut |
| Mortal Kombat II (USA) | DMG | 100,1 % sehr gut | 98,6 % sehr gut |
| Motocross Maniacs (Europa) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Motocross Maniacs (Japan) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Motocross Maniacs (Rev 1) (Europa) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Motocross Maniacs (USA) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Mousetrap Hotel (USA) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Mr Nutz (Europa) | CGB | 97,6 % gut | 94,1 % gut |
| Mr Nutz (USA) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Mr. Do! (Europa) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Mr. Do! (USA) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Mr. Driller (Europa) | CGB | 89,9 % spielbar | 86,5 % spielbar |
| Mr. Gono no Baken Tekichu Jyutsu (Japan) | DMG | 101,7 % sehr gut | 101,7 % sehr gut |
| Ms. Pac-Man (Europa) | DMG | 100,3 % sehr gut | 97,6 % gut |
| Ms. Pac-Man (USA) | DMG | 100,3 % sehr gut | 97,6 % gut |
| Ms. Pac-Man - Special Colour Edition (GB Compatible) (Europa) | CGB | 97,9 % gut | 96,0 % gut |
| Muhammad Ali's Boxing (USA) | DMG | 100,0 % sehr gut | 85,5 % spielbar |
| Mulan (USA) (SGB Enhanced) | SGB | 100,0 % sehr gut | 92,5 % gut |
| Mummy Returns, The (Europa) | CGB | 100,0 % sehr gut | 99,2 % sehr gut |
| Mummy, The (Europa) | CGB | 99,1 % sehr gut | 97,3 % gut |
| The Muppets (Europa) | CGB | 98,1 % sehr gut | 95,0 % gut |
| Musashi Road (Japan) | DMG | 100,0 % sehr gut | 97,6 % gut |
| Mysterium (Japan) | DMG | 102,3 % sehr gut | 100,7 % sehr gut |
| Mysterium (USA) | DMG | 102,2 % sehr gut | 100,8 % sehr gut |
| Mystic Quest (Deutschland) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Mystic Quest (Europa) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Mystic Quest (Frankreich) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Mystic Quest (Welt) (Collection of Mana) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Mystic Quest (Welt) (De) (Collection of Mana) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Mystic Quest (Welt) (Fr) (Collection of Mana) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Mystical Ninja (USA) | SGB | 100,0 % sehr gut | 99,4 % sehr gut |
| Mystical Ninja Starring Goemon (SGB Enhanced) (Europa) | SGB | 100,0 % sehr gut | 99,4 % sehr gut |
| Nada Asatarou no Powerful Mahjong - Tsugi no Itte 100 Dai (Japan) | DMG | 101,7 % sehr gut | 101,6 % sehr gut |
| Nail'N Scale (USA) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Namco Classics (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Namco Gallery Vol.1 (Japan) | SGB | 100,0 % sehr gut | 96,5 % gut |
| Namco Gallery Vol.2 (Japan) | SGB | 100,5 % sehr gut | 99,9 % sehr gut |
| Namco Gallery Vol.3 (Japan) | SGB | 100,0 % sehr gut | 99,9 % sehr gut |
| NanoLoop Music Generator (Europa) | DMG | 100,0 % sehr gut | 98,6 % sehr gut |
| Nanonote (Japan) | DMG | 101,8 % sehr gut | 101,8 % sehr gut |
| Nations, The - Land of Legends (Europa) | CGB | 75,0 % eingeschränkt | 66,4 % eingeschränkt |
| Navy Blue (Japan) | DMG | 102,0 % sehr gut | 98,7 % sehr gut |
| Navy Blue 90 (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Navy Blue 98 (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Navy Seals (USA) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| NBA All Star Challenge (USA) | DMG | 100,1 % sehr gut | 96,0 % gut |
| NBA All Star Challenge 2 (Japan) | DMG | 100,0 % sehr gut | 94,4 % gut |
| NBA All Star Challenge 2 (USA) | DMG | 100,0 % sehr gut | 94,4 % gut |
| NBA In The Zone 2000 (Europa) | CGB | 99,6 % sehr gut | 85,9 % spielbar |
| NBA Jam (USA) | DMG | 100,1 % sehr gut | 99,1 % sehr gut |
| NBA Jam - Tournament Edition (Japan) | DMG | 100,1 % sehr gut | 91,4 % spielbar |
| NBA Jam - Tournament Edition (USA/Europa) | DMG | 100,1 % sehr gut | 91,5 % spielbar |
| NBA Live 96 (USA) | SGB | 100,0 % sehr gut | 99,3 % sehr gut |
| NBA Pro '99 (Europa) | CGB | 99,4 % sehr gut | 84,4 % spielbar |
| Nectaris GB (SGB Enhanced) (Japan) | SGB | 100,0 % sehr gut | 100,0 % sehr gut |
| Nekketsu Kouha Kunio-Kun - Bangai Rantou-Hen (Japan) | DMG | 100,1 % sehr gut | 100,0 % sehr gut |
| Nekojara (Japan) | DMG | 100,1 % sehr gut | 100,1 % sehr gut |
| Nemesis (Europa) | DMG | 100,3 % sehr gut | 98,6 % sehr gut |
| Nemesis (Japan) | DMG | 100,3 % sehr gut | 98,7 % sehr gut |
| Nemesis II (Japan) | DMG | 100,0 % sehr gut | 99,8 % sehr gut |
| Nemesis II - The Return of the Hero (Europa) | DMG | 100,0 % sehr gut | 99,3 % sehr gut |
| Net de Get - Minigame @ 100 (Japan) | CGB | 99,6 % sehr gut | 97,4 % gut |
| Nettou Garou 2 (Japan) | SGB | 100,3 % sehr gut | 90,9 % spielbar |
| Nettou King of Fighters '95 (Japan) | SGB | 100,0 % sehr gut | 99,0 % sehr gut |
| Nettou King of Fighters '96 (Japan) | SGB | 100,2 % sehr gut | 99,2 % sehr gut |
| Nettou Samurai Spirits (Japan) | SGB | 101,9 % sehr gut | 101,8 % sehr gut |
| Nettou Samurai Spirits (Rev 1) (SGB Enhanced) (Japan) | SGB | 101,9 % sehr gut | 101,8 % sehr gut |
| Nettou Toushinden (Rev 1) (SGB Enhanced) (Japan) | SGB | 99,9 % sehr gut | 95,6 % gut |
| Nettou World Heroes 2 Jet (Japan) | SGB | 99,9 % sehr gut | 95,7 % gut |
| Nettou World Heroes 2 Jet (Japan) (Rev 1) (SGB Enhanced) | SGB | 99,9 % sehr gut | 96,4 % gut |
| The New Addams Family Series (Europa) | CGB | 58,9 % kaum spielbar | 46,0 % kaum spielbar |
| New Batman Adventures, The - Chaos in Gotham (Europa) | CGB | 99,5 % sehr gut | 96,2 % gut |
| New Chessmaster, The (Japan) | DMG | 100,8 % sehr gut | 100,5 % sehr gut |
| New SD Gundam (Japan) | SGB | 99,8 % sehr gut | 98,0 % sehr gut |
| NFL Football (USA) | DMG | 100,0 % sehr gut | 99,7 % sehr gut |
| NFL Quarterback Club (Japan) | DMG | 101,0 % sehr gut | 96,7 % gut |
| NFL Quarterback Club (USA) | DMG | 101,5 % sehr gut | 101,4 % sehr gut |
| NFL Quarterback Club 2 (USA) | DMG | 101,0 % sehr gut | 96,7 % gut |
| NFL Quarterback Club 96 (USA) | DMG | 101,3 % sehr gut | 98,5 % sehr gut |
| NHL Hockey '95 (USA) | SGB | 100,0 % sehr gut | 99,8 % sehr gut |
| NHL Hockey '96 (USA) | SGB | 100,0 % sehr gut | 88,5 % spielbar |
| Nichibutsu Mahjong - Yoshimoto Gekijou (Japan) | DMG | 100,1 % sehr gut | 100,1 % sehr gut |
| Nigel Mansell's World Championship '92 (Europa) | DMG | 100,0 % sehr gut | 99,6 % sehr gut |
| Nihon Daiyou Soccer (Japan) | SGB | 99,5 % sehr gut | 92,9 % gut |
| Nihonshi Target 201 (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Ninja Ryuukenden (Japan) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Ninja Spirit (Japan) | DMG | 100,0 % sehr gut | 99,7 % sehr gut |
| Ninku (Japan) | SGB | 99,7 % sehr gut | 93,7 % gut |
| Ninku Dai 2 - Ninku Sensou Hen (Japan) | SGB | 99,6 % sehr gut | 96,8 % gut |
| Nintama Eawase (Japan) | SGB | 100,0 % sehr gut | 100,0 % sehr gut |
| Nintama Rantarou - Ninjutsu Gakuen ni Nyuugakushou no Dan (Japan) | SGB | 100,2 % sehr gut | 100,1 % sehr gut |
| NIV Bible & the 20 Lost Levels of Joshua (USA) (Unl) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| No Fear - Downhill Mountain Biking (Europa) | CGB | 89,9 % spielbar | 76,0 % eingeschränkt |
| Nobunaga no Yabou (Japan) | DMG | 101,6 % sehr gut | 101,6 % sehr gut |
| Noddy and the Birthday Party (Europa) | CGB | 96,7 % gut | 79,3 % eingeschränkt |
| Nontan to Issho - Kurukuru Puzzle (Japan) | DMG | 100,0 % sehr gut | 98,8 % sehr gut |
| Noobow (Japan) | DMG | 100,3 % sehr gut | 100,3 % sehr gut |
| NYR - N.Y. Race (Europa) | CGB | 84,9 % spielbar | 70,1 % eingeschränkt |
| O'Leary Manager 2000 (Europa) | CGB | 94,1 % gut | 92,5 % gut |
| Obelix (Europa) | CGB | 99,9 % sehr gut | 96,1 % gut |
| Obelix (Europa) | SGB | 99,9 % sehr gut | 99,7 % sehr gut |
| Oddworld Adventures (USA/Europa) | DMG | 100,3 % sehr gut | 100,3 % sehr gut |
| Oddworld Adventures 2 (GB Compatible) (Europa) | CGB | 99,3 % sehr gut | 98,2 % sehr gut |
| Oira Jajamaru! Sekai Daibouken (Japan) | DMG | 100,1 % sehr gut | 100,1 % sehr gut |
| Olympic Summer Games (USA) | SGB | 100,0 % sehr gut | 98,8 % sehr gut |
| On the Tiles - Franky, Joe & Dirk (Europa) | DMG | 100,2 % sehr gut | 99,9 % sehr gut |
| Oni (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Oni 2 - Innin Densetsu (Japan) | DMG | 100,0 % sehr gut | 97,1 % gut |
| Oni 3 - Kuro no Hakaishin (Japan) | DMG | 99,5 % sehr gut | 97,1 % gut |
| Oni 4 - Kishin no Ketsuzoku (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Oni 5 - Innin wo Tsugumono (Japan) | SGB | 100,0 % sehr gut | 98,9 % sehr gut |
| Onigashima Pachinko Ten (Japan) | DMG | 100,2 % sehr gut | 100,2 % sehr gut |
| Operation C (Welt) (Contra Anniversary Collection) | DMG | 100,1 % sehr gut | 100,0 % sehr gut |
| Osawagase Penguin Boy (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Othello (Europa) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Othello (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Othello World (Japan) | SGB | 101,4 % sehr gut | 98,9 % sehr gut |
| Otogi Banasi Tai (Japan) | SGB | 100,1 % sehr gut | 100,1 % sehr gut |
| Otoko Jyuku (Japan) | DMG | 100,0 % sehr gut | 99,8 % sehr gut |
| Ottifanten - Kommando Stoertebeker (Deutschland) | CGB | 69,1 % eingeschränkt | 59,8 % kaum spielbar |
| Otto's Ottifanten (Europa) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Out Burst (Japan) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Pac-in-Time (Japan) | SGB | 94,2 % gut | 94,0 % gut |
| Pac-In-Time (SGB Enhanced) (Europa) | SGB | 94,3 % gut | 94,1 % gut |
| Pac-Man (Europa) | DMG | 100,0 % sehr gut | 99,3 % sehr gut |
| Pac-Man (Japan) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Pac-Man - Special Colour Edition (GB Compatible) (Europa) | CGB | 100,0 % sehr gut | 99,7 % sehr gut |
| Pac-Panic (Japan) | SGB | 100,0 % sehr gut | 100,0 % sehr gut |
| Pac-Panic (SGB Enhanced) (Europa) | SGB | 100,0 % sehr gut | 100,0 % sehr gut |
| Pachi-Slot Hisshou Guide GB (Japan) | SGB | 100,0 % sehr gut | 99,9 % sehr gut |
| Pachi-Slot Kids (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Pachi-Slot Kids 2 (Japan) | DMG | 100,8 % sehr gut | 100,8 % sehr gut |
| Pachi-Slot Kids 3 (Japan) | DMG | 100,1 % sehr gut | 100,1 % sehr gut |
| Pachi-Slot World Cup '94 (Japan) | DMG | 100,1 % sehr gut | 100,1 % sehr gut |
| Pachinko CR Daiku no Gen San GB (Japan) | SGB | 100,0 % sehr gut | 98,5 % sehr gut |
| Pachinko Data Card - Chou Ataru Kun (Japan) | SGB | 100,0 % sehr gut | 100,0 % sehr gut |
| Pachinko Gaiden (Japan) | SGB | 100,0 % sehr gut | 100,0 % sehr gut |
| Pachinko Saiyuuki (Japan) | DMG | 100,1 % sehr gut | 100,1 % sehr gut |
| Pachinko Time (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Pachio Kun (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Pachio Kun - Game Gallery (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Pachio Kun - Puzzle Castle (Japan) | DMG | 97,0 % gut | 92,6 % gut |
| Pachio Kun 2 (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Pachio Kun 3 (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Painter Momo Pie (Japan) | DMG | 100,6 % sehr gut | 98,4 % sehr gut |
| Palamedes (Europa) | DMG | 97,0 % gut | 97,0 % gut |
| Palamedes (Japan) | DMG | 96,5 % gut | 96,5 % gut |
| Pang (Europa) | DMG | 100,1 % sehr gut | 90,6 % spielbar |
| Papuwakunn (Japan) | DMG | 100,2 % sehr gut | 99,6 % sehr gut |
| Papyrus (Europa) | CGB | 100,0 % sehr gut | 99,4 % sehr gut |
| Parasol Stars (Europa) | DMG | 100,0 % sehr gut | 99,7 % sehr gut |
| Parasoru Hembei (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Parodius (Europa) | DMG | 100,0 % sehr gut | 99,8 % sehr gut |
| Parodius Da! (Japan) | DMG | 100,1 % sehr gut | 99,7 % sehr gut |
| Parts Collection - Medarot Kuma (Japan) | SGB | 100,0 % sehr gut | 98,8 % sehr gut |
| Parts Collection 2 (Japan) | SGB | 100,0 % sehr gut | 99,3 % sehr gut |
| Peetan (Japan) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Penguin Kun Wars VS (Japan) | DMG | 100,1 % sehr gut | 99,9 % sehr gut |
| Penguin Land (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Penta Dragon (Japan) | DMG | 96,8 % gut | 87,9 % spielbar |
| PGA Tour '96 (USA) | SGB | 100,0 % sehr gut | 96,9 % gut |
| Phantasm (Japan) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Phantom Air Mission (Europa) | DMG | 100,0 % sehr gut | 99,3 % sehr gut |
| Pierre le Chef is... Out to Lunch (Europa) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Pinball - 66hiki no Wani Daikoushin! (Japan) | DMG | 100,3 % sehr gut | 99,9 % sehr gut |
| Pinball Dreams (USA/Europa) | DMG | 100,1 % sehr gut | 92,4 % gut |
| Pinball Party (Japan) | DMG | 100,2 % sehr gut | 100,2 % sehr gut |
| Pingu - Sekai de 1ban Genki na Penguin (Japan) | DMG | 100,2 % sehr gut | 100,0 % sehr gut |
| Pinocchio (Europa) | DMG | 100,0 % sehr gut | 93,5 % gut |
| Pipe Dream (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Pitman (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Planet of the Apes (Europa) | CGB | 99,7 % sehr gut | 90,2 % spielbar |
| Player Manager 2001 (Europa) | CGB | 90,4 % spielbar | 86,2 % spielbar |
| Pocket Bass Fishing (Japan) | DMG | 100,5 % sehr gut | 98,2 % sehr gut |
| Pocket Battle (Japan) | DMG | 100,0 % sehr gut | 98,6 % sehr gut |
| Pocket Bomberman (Japan) | SGB | 99,9 % sehr gut | 98,2 % sehr gut |
| Pocket Camera (Japan) – **nicht unterstützt** | SGB | 73,1 % eingeschränkt | 75,6 % eingeschränkt |
| Pocket Densha (Japan) | SGB | 100,0 % sehr gut | 99,3 % sehr gut |
| Pocket Family (Japan) | SGB | 100,8 % sehr gut | 99,7 % sehr gut |
| Pocket Golf (Japan) | DMG | 100,2 % sehr gut | 98,3 % sehr gut |
| Pocket GT 2005 (Unl) | CGB | 100,0 % sehr gut | 97,4 % gut |
| Pocket Jockey (Japan) | SGB | 100,0 % sehr gut | 99,7 % sehr gut |
| Pocket Kyoro-chan (Japan) | SGB | 99,3 % sehr gut | 99,2 % sehr gut |
| Pocket Love (Japan) | SGB | 100,0 % sehr gut | 99,4 % sehr gut |
| Pocket Love 2 (Japan) | SGB | 100,0 % sehr gut | 99,9 % sehr gut |
| Pocket Mahjong (Japan) | DMG | 100,3 % sehr gut | 99,8 % sehr gut |
| Pocket Monsters - Aka (Rev 1) (SGB Enhanced) (Japan) | SGB | 100,0 % sehr gut | 100,0 % sehr gut |
| Pocket Monsters - Aka (SGB Enhanced) (Japan) | SGB | 100,0 % sehr gut | 100,0 % sehr gut |
| Pocket Monsters - Ao (SGB Enhanced) (Japan) | SGB | 100,0 % sehr gut | 99,9 % sehr gut |
| Pocket Monsters - Crystal Version (Japan) | CGB | 100,5 % sehr gut | 100,3 % sehr gut |
| Pocket Monsters - Midori (Rev 1) (SGB Enhanced) (Japan) | SGB | 100,0 % sehr gut | 99,9 % sehr gut |
| Pocket Monsters - Midori (SGB Enhanced) (Japan) | SGB | 100,0 % sehr gut | 99,9 % sehr gut |
| Pocket Monsters - Pikachu (Rev 1) (SGB Enhanced) (Japan) | SGB | 100,0 % sehr gut | 100,0 % sehr gut |
| Pocket Monsters - Pikachu (Rev 2) (SGB Enhanced) (Japan) | SGB | 100,0 % sehr gut | 100,0 % sehr gut |
| Pocket Monsters - Pikachu (Rev 3) (SGB Enhanced) (Japan) | SGB | 100,0 % sehr gut | 100,0 % sehr gut |
| Pocket Monsters - Pikachu (SGB Enhanced) (Japan) | SGB | 100,0 % sehr gut | 100,0 % sehr gut |
| Pocket Music (Europa) | CGB | 97,5 % gut | 78,1 % eingeschränkt |
| Pocket Puyo Puyo 2 Tsuu (Japan) | SGB | 100,1 % sehr gut | 99,7 % sehr gut |
| Pocket Puyo Puyo Tsuu (Rev 1) (SGB Enhanced) (NP) (Japan) | SGB | 100,1 % sehr gut | 99,7 % sehr gut |
| Pocket Racing (Europa) | CGB | 100,0 % sehr gut | 97,2 % gut |
| Pocket Shougi (Japan) | SGB | 100,0 % sehr gut | 99,9 % sehr gut |
| Pocket Soccer (USA) | CGB | 68,5 % eingeschränkt | 59,4 % kaum spielbar |
| Pocket Sonar (Japan) | DMG | 100,7 % sehr gut | 97,4 % gut |
| Pocket Stadium (Japan) | DMG | 101,4 % sehr gut | 101,0 % sehr gut |
| Pocket Voice Multi-ROM Menu V2.0 (Unl) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Pokemon - Blaue Edition (Deutschland) | SGB | 100,0 % sehr gut | 99,9 % sehr gut |
| Pokemon - Blue Version (USA/Europa) | SGB | 100,0 % sehr gut | 99,9 % sehr gut |
| Pokemon - Edicion Amarilla - Edicion Especial Pikachu (CGB+SGB Enhanced) (S) | CGB | 100,0 % sehr gut | 100,0 % sehr gut |
| Pokemon - Edicion Azul (SGB Enhanced) (S) | SGB | 100,0 % sehr gut | 99,9 % sehr gut |
| Pokemon - Edicion Roja (SGB Enhanced) (S) | SGB | 100,0 % sehr gut | 99,9 % sehr gut |
| Pokemon - Gelbe Edition - Special Pikachu Edition CGBSGB (Deutschland) | CGB | 100,0 % sehr gut | 100,0 % sehr gut |
| Pokemon - Gold Version (USA, Europa) | CGB | 100,0 % sehr gut | 99,3 % sehr gut |
| Pokemon - Kristall-Edition (Deutschland) | CGB | 100,0 % sehr gut | 99,6 % sehr gut |
| Pokemon - Prisma | CGB | 99,3 % sehr gut | 97,3 % gut |
| Pokemon - Rote Edition (Deutschland) | SGB | 100,0 % sehr gut | 99,9 % sehr gut |
| Pokemon - Silberne Edition (Deutschland) | CGB | 100,0 % sehr gut | 99,6 % sehr gut |
| Pokemon - Version Argent (Frankreich) | CGB | 100,0 % sehr gut | 99,4 % sehr gut |
| Pokemon - Version Bleue (SGB Enhanced) (Frankreich) | SGB | 100,0 % sehr gut | 99,9 % sehr gut |
| Pokemon - Version Cristal (Frankreich) | CGB | 100,0 % sehr gut | 99,4 % sehr gut |
| Pokemon - Version Jaune - Edition Speciale Pikachu (CGB+SGB Enhanced) (Frankreich) | CGB | 100,0 % sehr gut | 100,0 % sehr gut |
| Pokemon - Version Or (Frankreich) | CGB | 100,0 % sehr gut | 99,4 % sehr gut |
| Pokemon - Version Rouge (SGB Enhanced) (Frankreich) | SGB | 100,0 % sehr gut | 99,9 % sehr gut |
| Pokemon - Versione Blu (SGB Enhanced) (I) | SGB | 100,0 % sehr gut | 99,9 % sehr gut |
| Pokemon - Versione Gialla - Speciale Edizione Pikachu (CGB+SGB Enhanced) (I) | CGB | 100,0 % sehr gut | 100,0 % sehr gut |
| Pokemon - Versione Rossa (SGB Enhanced) (I) | SGB | 100,0 % sehr gut | 99,9 % sehr gut |
| Pokemon - Yellow Version - Special Pikachu Edition (GBC, SGB Enhanced) (USA/Europa) | CGB | 100,0 % sehr gut | 100,0 % sehr gut |
| Pokemon Blue Full Color Hack (gen2) | CGB | 96,9 % gut | 96,9 % gut |
| Pokemon Blue Full Color Hack (vanilla) | CGB | 96,9 % gut | 96,9 % gut |
| Pokemon Green (USA) | SGB | 100,0 % sehr gut | 100,0 % sehr gut |
| Pokemon Pinball (Europa) | CGB | 100,4 % sehr gut | 95,8 % gut |
| Pokemon Puzzle Challenge (Europa) | CGB | 97,0 % gut | 88,4 % spielbar |
| Pokemon Red (USA/Europa) | SGB | 100,0 % sehr gut | 99,9 % sehr gut |
| Pokemon Red Full Color Hack (gen2) | CGB | 96,9 % gut | 96,9 % gut |
| Pokemon Red Full Color Hack (vanilla) | CGB | 96,9 % gut | 96,9 % gut |
| Pokemon Red-Blue 2-in-1 (Unl) [S] | SGB | 100,6 % sehr gut | 100,6 % sehr gut |
| Pokemon Trading Card Game (Europa) | CGB | 98,4 % sehr gut | 95,4 % gut |
| Pokemon Trading Card Game E EnEsIt (Rev, 1) | CGB | 98,4 % sehr gut | 95,4 % gut |
| Pokemon Trading Card Game E EnFrDe | CGB | 98,4 % sehr gut | 95,3 % gut |
| Pokemon Trading Card Game E EnFrDe (Rev, 1) | CGB | 98,4 % sehr gut | 95,3 % gut |
| Pokonyan! - Yume no Daibouken (Japan) | SGB | 99,9 % sehr gut | 95,2 % gut |
| polishedcrystal-3.2.3 | CGB | 98,9 % sehr gut | 97,8 % gut |
| Ponta to Hinako no Chindouchuu - Yuutou Hen (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Pooh and Tiggers Hunny Safari (Europa) | CGB | 97,4 % gut | 91,0 % spielbar |
| Pop 'N TwinBee (Europa) | DMG | 100,0 % sehr gut | 99,6 % sehr gut |
| Pop'n Pop (Europa) | CGB | 85,0 % spielbar | 70,9 % eingeschränkt |
| Popeye (Japan) | DMG | 100,0 % sehr gut | 99,5 % sehr gut |
| Popeye 2 (Europa) | DMG | 100,1 % sehr gut | 99,6 % sehr gut |
| Popeye 2 (Japan) | DMG | 100,1 % sehr gut | 99,6 % sehr gut |
| Popeye 2 (Japan) (Rev 1) | DMG | 100,1 % sehr gut | 99,7 % sehr gut |
| Populous (Europa) | DMG | 98,6 % sehr gut | 91,4 % spielbar |
| Populous (Japan) | DMG | 98,6 % sehr gut | 91,1 % spielbar |
| Power Mission (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Power Mission (Rev 1) (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Power Pro GB (Japan) | SGB | 100,0 % sehr gut | 95,0 % gut |
| Power Pro GB (Rev 1) (SGB Enhanced) (Japan) | SGB | 100,0 % sehr gut | 94,6 % gut |
| Power Quest (Europa) | CGB | 99,8 % sehr gut | 98,3 % sehr gut |
| Power Quest - Gekitou Power Modeler (Japan) | SGB | 100,2 % sehr gut | 95,6 % gut |
| Power Racer (Europa) | DMG | 100,5 % sehr gut | 100,5 % sehr gut |
| The Powerpuff Girls - Bad Mojo Jojo (Europa) | CGB | 99,7 % sehr gut | 92,2 % gut |
| The Powerpuff Girls - Battle Him (Europa) | CGB | 98,9 % sehr gut | 95,7 % gut |
| The Powerpuff Girls - Bulle Contre Lui (Frankreich) | CGB | 97,5 % gut | 85,5 % spielbar |
| The Powerpuff Girls - LAffreux Mojo Jojo (Frankreich) | CGB | 99,6 % sehr gut | 91,7 % spielbar |
| The Powerpuff Girls - Paint the Townsville Green (Europa) | CGB | 99,6 % sehr gut | 87,8 % spielbar |
| The Powerpuff Girls - Panique A Townsville (Frankreich) | CGB | 99,4 % sehr gut | 90,1 % spielbar |
| Prehistorik Man (Japan) | DMG | 94,5 % gut | 86,7 % spielbar |
| Pri Pri - Primitive Princess! (Japan) | DMG | 100,0 % sehr gut | 98,8 % sehr gut |
| Prince Naseem Boxing (Europa) | CGB | 99,1 % sehr gut | 84,4 % spielbar |
| Prince of Persia (Europa) | DMG | 100,0 % sehr gut | 99,6 % sehr gut |
| Prince of Persia (Japan) | DMG | 100,0 % sehr gut | 99,8 % sehr gut |
| Prince YehRude (Unl) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Pro Foot (Frankreich) | CGB | 72,9 % eingeschränkt | 63,3 % eingeschränkt |
| Pro Mahjong Kiwame GB (Japan) | SGB | 99,9 % sehr gut | 99,9 % sehr gut |
| Pro Pool (Europa) | CGB | 62,1 % eingeschränkt | 61,1 % eingeschränkt |
| Pro Soccer (Japan) | DMG | 100,1 % sehr gut | 96,3 % gut |
| Pro Wrestling (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Probotector (Europa) | DMG | 100,1 % sehr gut | 99,9 % sehr gut |
| Probotector (Welt) (Contra Anniversary Collection) | DMG | 100,1 % sehr gut | 100,1 % sehr gut |
| Probotector 2 (Europa) | SGB | 100,1 % sehr gut | 97,0 % gut |
| Prophecy - The Viking Child (Europa) | DMG | 100,0 % sehr gut | 99,6 % sehr gut |
| Puchi Carat (Europa) | CGB | 100,1 % sehr gut | 99,8 % sehr gut |
| Purikura Pocket - Fukanzen Joshikousei Manual (Japan) | SGB | 100,0 % sehr gut | 98,1 % sehr gut |
| Purikura Pocket - Fukanzen Joshikousei Manual (Japan) (Rev 1) (NP) | SGB | 100,0 % sehr gut | 98,1 % sehr gut |
| Purikura Pocket 2 - Kareshi Kaizou Daisakusen (Japan) | SGB | 99,9 % sehr gut | 98,7 % sehr gut |
| Purikura Pocket 3 - Talent Debut Daisakusen (Japan) | SGB | 99,9 % sehr gut | 99,7 % sehr gut |
| Puyo Puyo (Japan) | SGB | 100,0 % sehr gut | 98,1 % sehr gut |
| Puyo Puyo (Rev 1) (SGB Enhanced) (Japan) | SGB | 100,0 % sehr gut | 98,7 % sehr gut |
| Puzzle Bobble GB (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Puzzle Boy (Japan) | DMG | 100,1 % sehr gut | 97,4 % gut |
| Puzzle Boy II (Japan) | DMG | 100,0 % sehr gut | 99,2 % sehr gut |
| Puzzle Nintama Rantarou (Japan) | SGB | 100,0 % sehr gut | 99,8 % sehr gut |
| Puzzle Road (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Puzzled (Europa) | CGB | 99,5 % sehr gut | 93,5 % gut |
| Puzznic (Japan) | DMG | 100,0 % sehr gut | 99,8 % sehr gut |
| Q Billion (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Q-bert II (Japan) | DMG | 100,1 % sehr gut | 100,1 % sehr gut |
| Q-bert II (USA/Europa) | DMG | 100,1 % sehr gut | 100,1 % sehr gut |
| QIX (Welt) | DMG | 100,0 % sehr gut | 99,8 % sehr gut |
| Qix Adventure (Europa) | CGB | 74,4 % eingeschränkt | 74,1 % eingeschränkt |
| Quarth (Japan) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Quest for Camelot (Europa) | CGB | 100,1 % sehr gut | 99,9 % sehr gut |
| Quiz Nihon Mukashibanashi - Athena no Hatena (Japan) | DMG | 100,8 % sehr gut | 100,8 % sehr gut |
| Quiz Sekai ha Show by Shoubai!! (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| R-Type (Japan) | DMG | 100,0 % sehr gut | 99,6 % sehr gut |
| R-Type II (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Racing Mini 4WD (Japan) | SGB | 99,9 % sehr gut | 97,1 % gut |
| Racing Mini 4WD - Let's Go!! MAX (Japan) | SGB | 100,0 % sehr gut | 97,3 % gut |
| Racing Tamashii (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Radar Mission (USA/Europa) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Radikal Bikers E Prototype | CGB | 82,3 % spielbar | 74,3 % eingeschränkt |
| Raging Fighter (USA/Europa) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Railway (Sachen 4-in-1 Vol. 5) (Unl) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Rainbow Islands (Europa) | CGB | 99,6 % sehr gut | 99,1 % sehr gut |
| Rainbow Prince (Unl) | DMG | 100,0 % sehr gut | 97,4 % gut |
| Rampart (Japan) | DMG | 100,2 % sehr gut | 100,2 % sehr gut |
| Ranma Nibun no Ichi (Japan) | DMG | 100,1 % sehr gut | 100,0 % sehr gut |
| Ranma Nibun no Ichi - Kakugeki!! (Japan) | DMG | 100,1 % sehr gut | 99,1 % sehr gut |
| Ranma Nibun no Ichi - Part 2 (Japan) | DMG | 100,0 % sehr gut | 99,7 % sehr gut |
| Ray-Thunder (Japan) | DMG | 100,0 % sehr gut | 95,5 % gut |
| Rayman (Europa) | CGB | 97,2 % gut | 92,7 % gut |
| Rayman 2 - The Great Escape Europe EnFrDeEsIt | CGB | 90,8 % spielbar | 85,7 % spielbar |
| Ready 2 Rumble Boxing (Europa) | CGB | 93,4 % gut | 89,4 % spielbar |
| Real Bout Special (Japan) | SGB | 100,1 % sehr gut | 99,0 % sehr gut |
| Red Arremer - Makai-Mura Gaiden (Japan) | DMG | 100,1 % sehr gut | 100,0 % sehr gut |
| Rekishi Masters 512 (Japan) | DMG | 101,4 % sehr gut | 97,1 % gut |
| Rekishi Nendai Anki Point 240 (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Renju Club (Japan) | SGB | 99,9 % sehr gut | 98,1 % sehr gut |
| Rentaiou (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Reservoir Rat (Europa) | DMG | 100,1 % sehr gut | 97,3 % gut |
| Reservoir Rat (Europa) | CGB | 95,6 % gut | 88,3 % spielbar |
| Resident Evil Gaiden (Europa) | CGB | 99,8 % sehr gut | 97,9 % gut |
| Retrieve (Japan) | SGB | 99,9 % sehr gut | 99,7 % sehr gut |
| Return of the Ninja (Europa) | CGB | 73,2 % eingeschränkt | 74,9 % eingeschränkt |
| Riddick Bowe Boxing (Europa) | DMG | 100,0 % sehr gut | 99,8 % sehr gut |
| Ring Rage (Japan) | DMG | 100,0 % sehr gut | 99,8 % sehr gut |
| Rip-Tide Racer (Europa) | CGB | 100,0 % sehr gut | 99,2 % sehr gut |
| Roadster (Japan) | DMG | 100,1 % sehr gut | 93,9 % gut |
| Roadsters Trophy (Europa) | CGB | 100,0 % sehr gut | 100,0 % sehr gut |
| Robin Hood (Europa) | CGB | 99,5 % sehr gut | 96,8 % gut |
| Robin Hood - Prince of Thieves (Deutschland) | DMG | 100,0 % sehr gut | 97,1 % gut |
| Robin Hood - Prince of Thieves (Europa) | DMG | 100,0 % sehr gut | 97,1 % gut |
| Robin Hood - Prince of Thieves (Frankreich) | DMG | 100,0 % sehr gut | 97,0 % gut |
| Robin Hood - Prince of Thieves (S) | DMG | 100,0 % sehr gut | 96,9 % gut |
| Robocop (Japan) | DMG | 100,0 % sehr gut | 98,0 % sehr gut |
| RoboCop (Rev 1) (USA/Europa) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Robocop (USA) | CGB | 82,0 % spielbar | 81,7 % spielbar |
| Robocop 2 (Japan) | DMG | 100,0 % sehr gut | 95,8 % gut |
| RoboCop versus The Terminator (Europa) | DMG | 100,0 % sehr gut | 99,3 % sehr gut |
| Robot Wars - Metal Mayhem (Europa) | CGB | 91,5 % spielbar | 84,8 % spielbar |
| Rock'n Monster!! (Japan) | SGB | 100,0 % sehr gut | 99,9 % sehr gut |
| Rocket Racer - La glisse De Lextreme (Frankreich) | CGB | 89,5 % spielbar | 74,7 % eingeschränkt |
| Rockman World (Japan) | DMG | 100,0 % sehr gut | 99,8 % sehr gut |
| Rockman World 2 (Japan) | DMG | 100,1 % sehr gut | 99,9 % sehr gut |
| Rockman World 3 (Japan) | DMG | 100,1 % sehr gut | 89,4 % spielbar |
| Rockman World 4 (Japan) | DMG | 100,0 % sehr gut | 98,0 % sehr gut |
| Rockman World 5 (Japan) | SGB | 100,0 % sehr gut | 96,1 % gut |
| Rodland (Europa) | DMG | 100,1 % sehr gut | 99,9 % sehr gut |
| Rodland (Japan) | DMG | 100,1 % sehr gut | 99,9 % sehr gut |
| Roger Clemens MVP Baseball (Japan) | DMG | 100,0 % sehr gut | 98,3 % sehr gut |
| Roland Garros French Open (Europa) | CGB | 99,9 % sehr gut | 99,3 % sehr gut |
| Ronaldo V.Football (Europa) | CGB | 98,1 % sehr gut | 97,7 % gut |
| Roswell Conspiracies - Aliens, Myths & Legends (Europa) | CGB | 84,5 % spielbar | 76,2 % eingeschränkt |
| Rubble Saver (Japan) | DMG | 100,0 % sehr gut | 99,6 % sehr gut |
| Rubble Saver II (Japan) | DMG | 100,0 % sehr gut | 99,4 % sehr gut |
| Rugrats - Typisch Angelica (Deutschland) | CGB | 99,2 % sehr gut | 98,9 % sehr gut |
| Rugrats Movie, The (USA) | CGB | 98,9 % sehr gut | 98,1 % sehr gut |
| Sa-Ga 2 - Hihou Densetsu (Rev 1) (Japan) | DMG | 100,0 % sehr gut | 98,4 % sehr gut |
| Sa-Ga 2 - Hihou Densetsu (Welt) (Ja) (Rev 1) (Collection of SaGa) | DMG | 100,0 % sehr gut | 98,4 % sehr gut |
| Sa-Ga 3 - Jikuu no Hasha (Welt) (Ja) (Collection of SaGa) | DMG | 100,0 % sehr gut | 98,3 % sehr gut |
| Sabrina - The Animated Series - Zapped (Europa) | CGB | 98,7 % sehr gut | 94,6 % gut |
| SaGa 2 - Hihou Densetsu (Japan) | DMG | 100,0 % sehr gut | 98,4 % sehr gut |
| SaGa 3 - Jikuu no Hasha (Japan) | DMG | 100,0 % sehr gut | 98,3 % sehr gut |
| Sagaia (Japan) | DMG | 100,0 % sehr gut | 99,5 % sehr gut |
| Same Game (Japan) | SGB | 99,8 % sehr gut | 97,5 % gut |
| Sangokushi - GameBoy Han (Japan) | DMG | 100,9 % sehr gut | 97,9 % gut |
| Sanrio Carnival (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Sanrio Carnival 2 (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Sanrio Uranai Party (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Sanrio Uranai Party (Rev 1) (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Santa Claus Junior (Europa) | CGB | 93,8 % gut | 83,4 % spielbar |
| Satoru Nakajima - F-1 Hero '91 (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Satoru Nakajima - F-1 Hero - The Graded Driver '92 (Japan) | DMG | 100,0 % sehr gut | 97,2 % gut |
| Schiffe Versenken (Deutschland) | DMG | 100,4 % sehr gut | 100,4 % sehr gut |
| Scotland Yard (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Scrabble (Europa) | CGB | 88,7 % spielbar | 85,9 % spielbar |
| SD Command Gundam - G-Arms (Deutschland) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| SD Gundam Gaiden - Lacroan' Heroes (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| SD Hiryuu no Ken Gaiden (Japan) | SGB | 100,1 % sehr gut | 99,6 % sehr gut |
| SD Hiryuu no Ken Gaiden 2 (Japan) (SGB Enhanced) | SGB | 100,1 % sehr gut | 99,8 % sehr gut |
| SD Lupin III - Kinko Yaburi Daisakusen (Japan) | DMG | 100,3 % sehr gut | 95,9 % gut |
| SD Saint Seiya Paradise (Japan) | DMG | 100,0 % sehr gut | 99,0 % sehr gut |
| SD Sengokuden - Kunitori Monogatari (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| SD Sengokuden 2 - Tenka Touitsu Hen (Japan) | DMG | 100,0 % sehr gut | 99,8 % sehr gut |
| SD Sengokuden 3 - Chijou Saikyou Hen (Japan) | DMG | 100,0 % sehr gut | 99,6 % sehr gut |
| Sea Battle (Europa) | DMG | 100,3 % sehr gut | 100,3 % sehr gut |
| Seaside Volley (Japan) | DMG | 100,1 % sehr gut | 99,9 % sehr gut |
| Seiken Densetsu (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Seiken Densetsu - Final Fantasy Gaiden (Japan) (Seiken Densetsu Collection) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Selection - Erabareshi Mono (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Selection I & II (Japan) | SGB | 100,1 % sehr gut | 100,1 % sehr gut |
| Selection II (Japan) | DMG | 100,2 % sehr gut | 100,2 % sehr gut |
| Sengoku Ninja-kun - Ninja Taro (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Sensible Soccer - European Champions (Europa) | DMG | 100,0 % sehr gut | 99,5 % sehr gut |
| Serpent (Japan) | DMG | 100,1 % sehr gut | 100,1 % sehr gut |
| Sesame Street - Elmo's 123s (GB Compatible) (Europa) | CGB | 100,2 % sehr gut | 99,3 % sehr gut |
| Sesame Street - Elmo's ABCs (GB Compatible) (Europa) | CGB | 100,2 % sehr gut | 98,1 % sehr gut |
| Sesame Street Sports (Europa) | CGB | 86,5 % spielbar | 88,9 % spielbar |
| Sewing Machine Operation Software (Europa) (En/Fr/De/It) (GB Compatible) | CGB | 100,0 % sehr gut | 96,6 % gut |
| Shadow Warriors (Europa) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Shanghai (Activision) (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Shanghai (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Shanghai Pocket (Japan) | SGB | 100,1 % sehr gut | 99,2 % sehr gut |
| Shantae (USA) | CGB | 92,0 % gut | 73,4 % eingeschränkt |
| Shelly Club (Europa) (En/Fr/De/Es/It) | CGB | 99,9 % sehr gut | 98,5 % sehr gut |
| Shikakui Atama wo Maruku Suru (Japan) | DMG | 101,3 % sehr gut | 100,9 % sehr gut |
| Shikakui Atama wo Maruku Suru - Nanmon no Shou (Japan) | DMG | 100,0 % sehr gut | 90,6 % spielbar |
| Shikinjou (Japan) | DMG | 100,7 % sehr gut | 100,1 % sehr gut |
| Shin Nihon Pro Wrestling Tokon Sanjushi (Japan) | DMG | 100,1 % sehr gut | 97,7 % gut |
| Shinri Game 2, The - Daihan Hen (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Shinri Game, The (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Shippo de Bun! (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Shisenshou - Match-Mania (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Shonen Ashibe - Yuuenchi Panic (Japan) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Shou Hyper Fish (Japan) | SGB | 100,3 % sehr gut | 98,9 % sehr gut |
| Shougi (Japan) | DMG | 99,3 % sehr gut | 99,3 % sehr gut |
| Shougi Saikyou (Japan) | SGB | 100,0 % sehr gut | 99,9 % sehr gut |
| Shougi Saikyou (SGB Enhanced) (Japan) | SGB | 100,0 % sehr gut | 99,9 % sehr gut |
| Shuyaku Sentai Irem Fighter (Japan) | DMG | 100,0 % sehr gut | 97,6 % gut |
| Simpsons, The - Bart & the Beanstalk (Japan) | DMG | 100,7 % sehr gut | 92,1 % gut |
| Skate or Die - Bad 'N Rad (Europa) | DMG | 100,2 % sehr gut | 99,8 % sehr gut |
| Sky Ace (Sachen 4-in-1 Vol. 7) (Unl) | DMG | 100,1 % sehr gut | 86,6 % spielbar |
| SMARTCOM (Europa) (Unl) | CGB | nicht spielbar | nicht spielbar |
| Smurfs 2, The (Europa) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Smurfs 3, The (Europa) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Smurfs Nightmare, The (Europa) | CGB | 100,0 % sehr gut | 93,7 % gut |
| Smurfs, The (Europa) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Smurfs, The (Rev 1) (SGB Enhanced) (USA/Europa) | SGB | 100,0 % sehr gut | 98,2 % sehr gut |
| Sneaky Snakes (USA/Europa) | DMG | 100,2 % sehr gut | 100,2 % sehr gut |
| Snoopy - Magic Show (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Snoopy no Hajimete no Otsukai (Japan) | SGB | 100,0 % sehr gut | 100,0 % sehr gut |
| Snoopy Tennis (Europa) | CGB | 88,0 % spielbar | 77,6 % eingeschränkt |
| Snow Bros Jr. (Japan) | DMG | 100,0 % sehr gut | 99,8 % sehr gut |
| Snow Brothers (Europa) | DMG | 100,0 % sehr gut | 99,8 % sehr gut |
| Snow White and the Seven Dwarfs (Europa) (M9) | CGB | 99,7 % sehr gut | 96,7 % gut |
| SnowCross (Europa) | CGB | 91,3 % spielbar | 90,4 % spielbar |
| Soccer (EA) | SGB | 100,1 % sehr gut | 91,4 % spielbar |
| Soccer (Japan) | DMG | 100,5 % sehr gut | 90,5 % spielbar |
| Soccer Boy (Japan) | DMG | 100,2 % sehr gut | 99,0 % sehr gut |
| Soccer Manager (Europa) | CGB | 67,2 % eingeschränkt | 68,4 % eingeschränkt |
| SolarStriker (Welt) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Soldam (Japan) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Solitaire (Japan) | DMG | 100,1 % sehr gut | 100,1 % sehr gut |
| Solomon's Club (Europa) | DMG | 100,1 % sehr gut | 100,0 % sehr gut |
| Solomon's Club (Japan) | DMG | 100,1 % sehr gut | 100,0 % sehr gut |
| Sonic 3D Blast 5 (Unl) | DMG | 111,1 % sehr gut | 111,1 % sehr gut |
| Sonic 6 (Unl) | DMG | 100,0 % sehr gut | 96,6 % gut |
| Soreyuke! Speedy Gonzales (Japan) | DMG | 100,0 % sehr gut | 99,4 % sehr gut |
| Soreyuke!! Kid (Japan) | DMG | 100,2 % sehr gut | 98,8 % sehr gut |
| Soukoban (Japan) | DMG | 100,2 % sehr gut | 100,2 % sehr gut |
| Soukoban 2 (Japan) | DMG | 100,1 % sehr gut | 99,9 % sehr gut |
| Space Invaders (Japan) | DMG | 100,0 % sehr gut | 99,6 % sehr gut |
| Spacestation Silicon Valley (Europa) | CGB | 98,5 % sehr gut | 90,6 % spielbar |
| Spanky's Quest (Europa) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Spartan X (Japan) | DMG | 100,1 % sehr gut | 100,0 % sehr gut |
| Speedball 2 - Brutal Deluxe (USA/Europa) | DMG | 100,0 % sehr gut | 99,3 % sehr gut |
| Spider-Man (Frankreich) | CGB | 99,2 % sehr gut | 94,9 % gut |
| Spirit of F-1, The (Europa) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Spiritual Warfare (USA) (Unl) | DMG | 117,7 % sehr gut | 100,2 % sehr gut |
| Spirou - La Panque Mecanique (Europa) | CGB | 99,9 % sehr gut | 92,1 % gut |
| Splitz (Europa) | DMG | 100,0 % sehr gut | 99,6 % sehr gut |
| Splitz (Japan) | DMG | 100,0 % sehr gut | 99,6 % sehr gut |
| Sports Collection (Japan) | DMG | 100,3 % sehr gut | 98,9 % sehr gut |
| Spot (Japan) | DMG | 100,2 % sehr gut | 100,1 % sehr gut |
| Spot - The Cool Adventure (Japan) | DMG | 100,0 % sehr gut | 97,0 % gut |
| Spot - The Video Game (Europa) | DMG | 100,2 % sehr gut | 100,1 % sehr gut |
| Spy vs. Spy (Europa) | CGB | 98,7 % sehr gut | 98,6 % sehr gut |
| SS Spinner - Yo for it (Japan) | SGB | 100,1 % sehr gut | 94,9 % gut |
| Star Sweep (Japan) | SGB | 100,1 % sehr gut | 99,8 % sehr gut |
| Star Trek - Generations - Beyond the Nexus (Europa) | SGB | 100,0 % sehr gut | 100,0 % sehr gut |
| Star Trek - The Next Generation (Deutschland) | DMG | 100,4 % sehr gut | 100,0 % sehr gut |
| Star Trek - The Next Generation (S) | DMG | 100,4 % sehr gut | 100,0 % sehr gut |
| Star Wars (Europa) | DMG | 100,0 % sehr gut | 98,3 % sehr gut |
| Star Wars (Rev 1) (USA/Europa) | DMG | 100,0 % sehr gut | 98,2 % sehr gut |
| Star Wars - The Empire Strikes Back (USA/Europa) | DMG | 100,0 % sehr gut | 91,9 % spielbar |
| Star Wars Episode I - Obi-Wan's Adventures (Europa) | CGB | 87,8 % spielbar | 77,9 % eingeschränkt |
| Stranded Kids (Europa) | CGB | 98,7 % sehr gut | 96,0 % gut |
| Street Fighter Alpha - Warriors' Dreams (Europa) | CGB | 99,2 % sehr gut | 93,7 % gut |
| Street Fighter II (Japan) | SGB | 100,0 % sehr gut | 99,8 % sehr gut |
| Street Fighter II (USA/Europa) | SGB | 100,0 % sehr gut | 99,9 % sehr gut |
| Street Racer (Japan) | DMG | 100,2 % sehr gut | 99,8 % sehr gut |
| Street Rider (Sachen 4-in-1 Vol. 1) (Unl) | DMG | 100,0 % sehr gut | 89,1 % spielbar |
| Stuart Little - The Journey Home (Fr/De) (Europa) | CGB | 99,2 % sehr gut | 92,3 % gut |
| Sumou Fighter - Toukaidou Basho (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Super Ayanami Discovery SlideShow V1.1 (Unl) | DMG | 100,0 % sehr gut | 98,6 % sehr gut |
| Super B-Daman - Fighting Phoenix (SGB Enhanced) (Japan) | SGB | 100,2 % sehr gut | 98,1 % sehr gut |
| Super Battletank (Europa) | DMG | 100,2 % sehr gut | 99,3 % sehr gut |
| Super Bikkuriman - Densetsu no Sekiban (Japan) | DMG | 100,0 % sehr gut | 98,1 % sehr gut |
| Super Black Bass Pocket (Japan) | SGB | 100,1 % sehr gut | 98,4 % sehr gut |
| Super Black Bass Pocket 2 (Japan) | SGB | 98,6 % sehr gut | 97,8 % gut |
| Super Bombliss (Japan) | SGB | 100,2 % sehr gut | 98,2 % sehr gut |
| Super Breakout! (Europa) | CGB | 100,0 % sehr gut | 100,0 % sehr gut |
| Super Chase H.Q. (USA/Europa) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Super Chinese Fighter GB (Japan) | SGB | 100,0 % sehr gut | 99,9 % sehr gut |
| Super Chinese Land (Japan) | DMG | 100,2 % sehr gut | 100,0 % sehr gut |
| Super Chinese Land 1.2.3.Dash (Japan) | SGB | 100,2 % sehr gut | 100,1 % sehr gut |
| Super Chinese Land 2 (Japan) | DMG | 100,1 % sehr gut | 100,1 % sehr gut |
| Super Chinese Land 3 (Japan) | SGB | 100,1 % sehr gut | 100,0 % sehr gut |
| Super Donkey Kong GB (SGB Enhanced) (Japan) | SGB | 100,0 % sehr gut | 92,4 % gut |
| Super Hunchback (Europa) | DMG | 100,0 % sehr gut | 99,0 % sehr gut |
| Super Hunchback (Japan) | DMG | 100,0 % sehr gut | 99,0 % sehr gut |
| Super James Pond (Europa) | DMG | 100,1 % sehr gut | 99,6 % sehr gut |
| Super Mario 4 (Unl) [p1] | DMG | 100,1 % sehr gut | 99,0 % sehr gut |
| Super Mario Bros. Deluxe (USA/Europa) | CGB | 99,8 % sehr gut | 98,8 % sehr gut |
| Super Mario Land (Welt) | DMG | 100,1 % sehr gut | 100,0 % sehr gut |
| Super Mario Land (Welt) (Rev 1) | DMG | 100,1 % sehr gut | 100,0 % sehr gut |
| Super Mario Land 2 - 6 Golden Coins (Rev 1) (USA/Europa) | DMG | 100,1 % sehr gut | 99,6 % sehr gut |
| Super Mario Land 2 - 6 Golden Coins (USA/Europa) | DMG | 100,1 % sehr gut | 99,6 % sehr gut |
| Super Mario Land 2 - 6 Golden Coins Rev 2 (USA/Europa) | DMG | 100,1 % sehr gut | 99,6 % sehr gut |
| Super Mario Land 2 - 6-tsu no Kinka (Japan) | DMG | 100,1 % sehr gut | 99,6 % sehr gut |
| Super Mario Land 2 - 6-tsu no Kinka (Rev 1) (Japan) | DMG | 100,1 % sehr gut | 99,6 % sehr gut |
| Super Mario Land 2 - 6-tsu no Kinka (Rev 2) (Japan) | DMG | 100,1 % sehr gut | 99,6 % sehr gut |
| Super Momotarou Dentetsu (Japan) | DMG | 100,2 % sehr gut | 97,0 % gut |
| Super Momotarou Dentetsu II (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Super Pachinko Taisen (Japan) | SGB | 100,0 % sehr gut | 99,4 % sehr gut |
| Super R.C. Pro-Am (USA/Europa) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Super Robot Taisen (Japan) | DMG | 100,0 % sehr gut | 99,8 % sehr gut |
| Super Snakey (Japan) | SGB | 99,9 % sehr gut | 99,8 % sehr gut |
| Super Street Basketball (Japan) | DMG | 100,2 % sehr gut | 98,8 % sehr gut |
| Super Street Basketball 2 (Japan) | SGB | 100,2 % sehr gut | 82,0 % spielbar |
| Supercross Freestyle (Europa) | CGB | 96,9 % gut | 86,1 % spielbar |
| Supreme Snowboarding (Europa) | CGB | 91,3 % spielbar | 70,1 % eingeschränkt |
| Suske en Wiske - De Tijdtemmers ~ Bob et Bobette - Les Dompteurs du Temps (Fr/Nl) (Europa) | CGB | 100,0 % sehr gut | 96,6 % gut |
| Suzuki Alstare Extreme Racing (Europa) | CGB | 99,5 % sehr gut | 79,2 % eingeschränkt |
| Swing (Deutschland) | CGB | 96,5 % gut | 97,3 % gut |
| SWIV (Europa) | CGB | 96,4 % gut | 95,8 % gut |
| Sword of Hope, The (Deutschland) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Sword of Hope, The (S) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Sword of Hope, The (Sw) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Sword of Su Zi, The - Trial Version (Unl) (V1.1) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Sylvester and Tweety (Europa) | CGB | 100,0 % sehr gut | 99,8 % sehr gut |
| T2 - The Arcade Game (Japan) | DMG | 100,0 % sehr gut | 99,8 % sehr gut |
| Taachiyan (Japan) | SGB | 100,0 % sehr gut | 98,5 % sehr gut |
| Tabaluga (Deutschland) | CGB | 100,0 % sehr gut | 99,8 % sehr gut |
| Taikyoku Renju (Japan) | DMG | 100,1 % sehr gut | 100,0 % sehr gut |
| Taito Variety Pack (Japan) | DMG | 100,0 % sehr gut | 99,5 % sehr gut |
| Taiyou no Tenshi Marlowe - Ohanabatake ha Dai-Panic (Japan) | DMG | 100,1 % sehr gut | 99,7 % sehr gut |
| Taiyou no Yuusha - Fighbird GB (Japan) | DMG | 100,1 % sehr gut | 99,2 % sehr gut |
| Takahashi Meijin no Bouken Shima II (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Takahashi Meijin no Bouken Shima III (Japan) | DMG | 100,2 % sehr gut | 100,1 % sehr gut |
| Tale Spin (Europa) | DMG | 100,2 % sehr gut | 99,8 % sehr gut |
| Tamagotchi (Frankreich) | SGB | 98,0 % sehr gut | 90,6 % spielbar |
| Tamagotchi (Japan) | SGB | 97,6 % gut | 89,9 % spielbar |
| Tamagotchi (USA/Europa) | SGB | 97,9 % gut | 90,4 % spielbar |
| Tamagotchi 2 (Japan) | SGB | 99,3 % sehr gut | 98,7 % sehr gut |
| Tamagotchi 3 (Japan) | SGB | 100,3 % sehr gut | 100,0 % sehr gut |
| Taruru-To 2 (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Tarzan (Frankreich) | CGB | 98,6 % sehr gut | 89,7 % spielbar |
| Tasmania Story (Japan) | DMG | 100,0 % sehr gut | 83,3 % spielbar |
| Tatsujin Techou (Japan) | DMG | 101,1 % sehr gut | 101,1 % sehr gut |
| Taxi 2 (Frankreich) | CGB | 90,4 % spielbar | 75,1 % eingeschränkt |
| Taxi 3 (Frankreich) | CGB | 79,5 % eingeschränkt | 65,2 % eingeschränkt |
| Taz-Mania (Europa) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Tazmanian Devil - Munching Madness (Europa) | CGB | 100,0 % sehr gut | 86,4 % spielbar |
| TDL Fantasy Tour (Japan) | SGB | 100,1 % sehr gut | 94,2 % gut |
| Tecmo Bowl (Japan) | DMG | 100,3 % sehr gut | 88,8 % spielbar |
| Teenage Mutant Hero Turtles - Back from the Sewers (Europa) | DMG | 100,1 % sehr gut | 100,1 % sehr gut |
| Teenage Mutant Hero Turtles - Fall of the Foot Clan (Europa) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Teenage Mutant Hero Turtles III - Radical Rescue (Europa) | DMG | 100,0 % sehr gut | 96,1 % gut |
| Teenage Mutant Ninja Turtles (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Teenage Mutant Ninja Turtles 2 (Japan) | DMG | 100,1 % sehr gut | 100,1 % sehr gut |
| Teenage Mutant Ninja Turtles 3 - Turtles Kiki Ippatsu (Japan) | DMG | 100,0 % sehr gut | 94,7 % gut |
| Tekichuu Rush (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Tekkyu Fight! - The Great Battle Gaiden (Japan) | DMG | 100,0 % sehr gut | 99,8 % sehr gut |
| Tenchi Wo Kurau (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Tenjin Kaisen - Mercenary Force (Japan) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Tenjin Kaisen 2 (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Tennis (Welt) | DMG | 100,1 % sehr gut | 99,0 % sehr gut |
| Tensai Bakabon (Japan) | DMG | 100,0 % sehr gut | 99,2 % sehr gut |
| Terminator 2 - Judgment Day (USA/Europa) | DMG | 100,0 % sehr gut | 95,6 % gut |
| Tesserae (Europa) | DMG | 100,4 % sehr gut | 100,4 % sehr gut |
| Test Drive 6 (Europa) | CGB | 100,1 % sehr gut | 90,1 % spielbar |
| Test Drive 6 (GB Compatible) (Europa) | CGB | 100,1 % sehr gut | 90,1 % spielbar |
| Tetris (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Tetris (Welt, Rev, A) | DMG | 101,2 % sehr gut | 101,2 % sehr gut |
| Tetris 2 (USA/Europa) | SGB | 99,6 % sehr gut | 98,8 % sehr gut |
| Tetris 2 (USA/Europa) (Rev 1) (SGB Enhanced) | SGB | 99,6 % sehr gut | 98,8 % sehr gut |
| Tetris Flash (Japan) | SGB | 99,6 % sehr gut | 98,8 % sehr gut |
| Tetris Plus (Japan) | SGB | 100,0 % sehr gut | 100,0 % sehr gut |
| TG Rally 2 (Europa) | CGB | 63,2 % eingeschränkt | 56,1 % kaum spielbar |
| Three Lions (USA) | CGB | 72,4 % eingeschränkt | 62,6 % eingeschränkt |
| Thunderbirds (Europa) | CGB | 99,0 % sehr gut | 88,5 % spielbar |
| Thunderbirds (Europa, En/Fr/De/Es/It) | CGB | 99,0 % sehr gut | 88,5 % spielbar |
| Thunderbirds (Japan) | DMG | 100,0 % sehr gut | 96,9 % gut |
| Tiger A Dragon (Unl) | CGB | 97,7 % gut | 95,8 % gut |
| Tintin in Tibet (Europa) | CGB | 98,5 % sehr gut | 97,4 % gut |
| Tintin in Tibet (Europa) (En/Es/It/Sv) (SGB Enhanced) | SGB | 99,8 % sehr gut | 97,8 % gut |
| Tintin in Tibet (SGB Enhanced) (Europa) | SGB | 99,8 % sehr gut | 98,4 % sehr gut |
| Tiny One Gameboy (Japan) | DMG | 100,0 % sehr gut | 99,3 % sehr gut |
| Tiny One Gameboy Special Use - 5-3 Bright Season (Japan) | DMG | 100,0 % sehr gut | 99,3 % sehr gut |
| Tiny Toon Advantures - Dizzy's Candy Quest (Europa) | CGB | 93,0 % gut | 91,0 % spielbar |
| Tiny Toon Adventures - Babs' Big Break (Japan) | DMG | 100,0 % sehr gut | 98,4 % sehr gut |
| Tiny Toon Adventures - Babs' Big Break (USA/Europa) | DMG | 100,0 % sehr gut | 98,4 % sehr gut |
| Tiny Toon Adventures - Buster Saves the Day (Europa) | CGB | 98,4 % sehr gut | 87,5 % spielbar |
| Tiny Toon Adventures - Wacky Sports (Europa) | DMG | 100,0 % sehr gut | 99,5 % sehr gut |
| Tiny Toon Adventures 2 (Japan) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Tiny Toon Adventures 3 (Japan) | DMG | 100,0 % sehr gut | 99,2 % sehr gut |
| Tip Off (Europa) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Titi - Le Tour du Monde en 80 Chats (Frankreich) | CGB | 99,4 % sehr gut | 93,8 % gut |
| Titus the Fox (Europa) | CGB | 100,0 % sehr gut | 99,8 % sehr gut |
| To-Heart Columns (Japan) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Tokio Senki (Japan) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Tokoro Jr. (Japan) | SGB | 100,0 % sehr gut | 100,0 % sehr gut |
| Tom and Jerry (Japan) | DMG | 100,1 % sehr gut | 97,6 % gut |
| Tom and Jerry - Mouse Hunt (Europa) | CGB | 87,9 % spielbar | 89,4 % spielbar |
| Tom and Jerry - Mousehunt (Europa) (En/Fr/De/Es/It) (Rev 1) | CGB | 88,0 % spielbar | 89,5 % spielbar |
| Tom and Jerry in Mouse Attacks (Europa) | CGB | 89,2 % spielbar | 74,9 % eingeschränkt |
| Tom and Jerry Part 2 (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Tomb Raider (USA/Europa) | CGB | 94,1 % gut | 90,6 % spielbar |
| Tomb Raider - Curse of the Sword (USA/Europa) | CGB | 95,7 % gut | 92,7 % gut |
| Tomb Raider 2 Unl C | CGB | 95,5 % gut | 96,7 % gut |
| Tomb Raider Unl C | CGB | 94,8 % gut | 89,1 % spielbar |
| Tonic Trouble (Europa) | CGB | 99,9 % sehr gut | 99,9 % sehr gut |
| Tonka Raceway (Europa) | CGB | 86,6 % spielbar | 74,5 % eingeschränkt |
| Toonsylvania (Europa) | CGB | 99,8 % sehr gut | 95,5 % gut |
| Tootuff (Europa) | CGB | 98,8 % sehr gut | 93,7 % gut |
| Top Gear Rally (Europa) | CGB | 73,7 % eingeschränkt | 69,8 % eingeschränkt |
| Top Gear Rally 2 (Europa) | CGB | 63,2 % eingeschränkt | 56,1 % kaum spielbar |
| Top Gun - Guts & Glory (USA/Europa) | DMG | 100,0 % sehr gut | 90,0 % spielbar |
| Torpedo Range (Japan) | DMG | 100,0 % sehr gut | 99,0 % sehr gut |
| Total Carnage (USA/Europa) | DMG | 100,0 % sehr gut | 99,8 % sehr gut |
| Total Soccer 2000 (Europa) | CGB | 98,7 % sehr gut | 88,0 % spielbar |
| Totsugeki Valations (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Totsugeki! Ponkotsu Tank (Japan) | DMG | 100,0 % sehr gut | 99,5 % sehr gut |
| Tottemo! Luckyman (Japan) | SGB | 100,1 % sehr gut | 98,6 % sehr gut |
| Tower of Druaga, The (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Toy Story (SGB Enhanced) (Europa) | SGB | 99,9 % sehr gut | 83,9 % spielbar |
| Toy Story Racer (Europa) | CGB | 97,0 % gut | 91,4 % spielbar |
| Track Meet (Japan) | DMG | 100,0 % sehr gut | 88,9 % spielbar |
| Trap & Turn (Sachen) | DMG | 100,0 % sehr gut | 97,6 % gut |
| Trappers Tengoku - Spy vs Spy (Japan) | DMG | 100,3 % sehr gut | 100,2 % sehr gut |
| Trick Boarder (Europa) | CGB | 78,2 % eingeschränkt | 79,9 % eingeschränkt |
| Trip World (Europa) | DMG | 100,0 % sehr gut | 96,5 % gut |
| Trip World (Japan) | DMG | 100,0 % sehr gut | 96,5 % gut |
| Trump Boy (Japan) | DMG | 99,8 % sehr gut | 99,8 % sehr gut |
| Trump Boy II (Japan) | DMG | 99,8 % sehr gut | 99,8 % sehr gut |
| Trump Collection GB (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Tsume Go Series 1 - Fujisawa Hideyuki Meiyo Kisei (Japan) | SGB | 100,0 % sehr gut | 100,0 % sehr gut |
| Tsume Shougi - Hyakuban Shoubu (Japan) | DMG | 100,1 % sehr gut | 100,1 % sehr gut |
| Tsume Shougi - Kamiki Godan (Japan) | SGB | 100,0 % sehr gut | 99,5 % sehr gut |
| Tsume Shougi - Mondai Teikyou Shougi Sekai (Japan) | DMG | 100,2 % sehr gut | 99,4 % sehr gut |
| Tsumego (Japan) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Tsuri Sensei (Japan) | SGB | 100,0 % sehr gut | 90,7 % spielbar |
| Tumble Pop (Japan) | DMG | 100,0 % sehr gut | 99,0 % sehr gut |
| Turok - Battle of the Bionosaurs (Japan) | DMG | 100,0 % sehr gut | 99,7 % sehr gut |
| Turok - Battle of the Bionosaurs (USA/Europa) | DMG | 100,0 % sehr gut | 99,8 % sehr gut |
| Turok 3 - Shadow of Oblivion (Europa) | CGB | 99,7 % sehr gut | 63,0 % nicht spielbar |
| Turrican (USA/Europa) | DMG | 100,0 % sehr gut | 98,3 % sehr gut |
| TV Champion (Japan) | SGB | 100,1 % sehr gut | 99,5 % sehr gut |
| Tweenies - Doodles' Bones (En/De/Es/It) (Europa) | CGB | 99,1 % sehr gut | 86,7 % spielbar |
| Tweenies - Doodles' Bones (Europa) | CGB | 99,0 % sehr gut | 86,4 % spielbar |
| Tweety's High-Flying Adventure (En/Es/It) (Europa) | CGB | 99,4 % sehr gut | 94,0 % gut |
| Tweety's High-Flying Adventures (En/Fr/De) (Europa) | CGB | 99,4 % sehr gut | 94,0 % gut |
| Twin (Japan) | DMG | 100,0 % sehr gut | 97,4 % gut |
| Twin (Japan) | DMG | 100,0 % sehr gut | 97,2 % gut |
| TwinBee da!! (Japan) | DMG | 100,0 % sehr gut | 99,6 % sehr gut |
| Uchuu no Kishi Tekkaman Blade (Japan) | DMG | 100,0 % sehr gut | 99,2 % sehr gut |
| Uchuu Senkan Yamato (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| UEFA 2000 (Europa) | CGB | 97,3 % gut | 97,0 % gut |
| Ultima - Runes of Virtue (Japan) | DMG | 100,3 % sehr gut | 100,1 % sehr gut |
| Ultima - Runes of Virtue II (Japan) | DMG | 100,0 % sehr gut | 99,3 % sehr gut |
| Ultimate Fighting Championship (Europa) | CGB | 91,2 % spielbar | 79,1 % eingeschränkt |
| Ultimate Surfing (Europa) | CGB | 82,8 % spielbar | 74,8 % eingeschränkt |
| Ultraman (Japan) | DMG | 100,0 % sehr gut | 98,9 % sehr gut |
| Ultraman Ball (Japan) | SGB | 100,0 % sehr gut | 99,6 % sehr gut |
| Ultraman Chou Toushi Gekiden (Japan) | SGB | 100,1 % sehr gut | 99,8 % sehr gut |
| Ultraman Club (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Umaban Club (Japan) | DMG | 100,9 % sehr gut | 100,8 % sehr gut |
| Umi no Nushi Tsuri 2 (Japan) | SGB | 99,7 % sehr gut | 88,5 % spielbar |
| Undercover Cops Gaiden - Hakaishin Garumaa (Japan) | DMG | 100,1 % sehr gut | 100,1 % sehr gut |
| Undoukai (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Uno (Europa) | CGB | 99,9 % sehr gut | 99,3 % sehr gut |
| Uno - Small World (Japan) | DMG | 100,1 % sehr gut | 100,1 % sehr gut |
| Uno 2 - Small World (Japan) | SGB | 100,0 % sehr gut | 100,0 % sehr gut |
| Uoozu (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Urusei Yatsura - Miss Tomobiki wo Saguse! (Japan) | DMG | 100,0 % sehr gut | 99,7 % sehr gut |
| V-Rally - Championship Edition (Europa) | CGB | 75,7 % eingeschränkt | 61,9 % eingeschränkt |
| Vattle Giuce (Japan) | DMG | 100,0 % sehr gut | 99,2 % sehr gut |
| Vegas Games (Europa) | CGB | 100,0 % sehr gut | 99,7 % sehr gut |
| Velious - Roland no Majuu (Japan) | DMG | 100,2 % sehr gut | 100,2 % sehr gut |
| Velious II - Fukushuu no Jashin (Japan) | DMG | 100,2 % sehr gut | 98,8 % sehr gut |
| Versus Hero - Kakutou Ou heno Michi (Japan) | DMG | 100,1 % sehr gut | 99,9 % sehr gut |
| Vex Block (Sachen) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| VIP (Europa) | CGB | 99,5 % sehr gut | 97,0 % gut |
| Virtual Wars (Japan) | DMG | 92,1 % gut | 87,7 % spielbar |
| Vitamina Oukoku Monogatari (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Volley Fire (Japan) | DMG | 100,0 % sehr gut | 98,8 % sehr gut |
| VS Battler (Japan) | DMG | 100,1 % sehr gut | 100,0 % sehr gut |
| Wacky Races (Europa) | CGB | 94,1 % gut | 90,7 % spielbar |
| Walt Disney World Quest - Magical Racing Tour (Europa) | CGB | 99,7 % sehr gut | 96,6 % gut |
| Wapiko no Waku Waku Stamp Ralley! - Kingyo Chuuihou! (Japan) | DMG | 100,1 % sehr gut | 100,1 % sehr gut |
| Wario Blast featuring Bomberman! (SGB Enhanced) (USA/Europa) | SGB | 100,2 % sehr gut | 100,1 % sehr gut |
| Wario Land - Super Mario Land 3 (Welt) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Wario Land 3 (Welt) | CGB | 99,6 % sehr gut | 99,3 % sehr gut |
| Wario Land II (SGB Enhanced) (USA/Europa) | SGB | 100,1 % sehr gut | 99,1 % sehr gut |
| Warrior (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Water World (Europa) | DMG | 100,1 % sehr gut | 97,8 % gut |
| Wave Race (USA/Europa) | DMG | 100,0 % sehr gut | 99,7 % sehr gut |
| Wedding Peach - Jamapii Panic (Japan) | SGB | 100,0 % sehr gut | 95,7 % gut |
| Welcome Nakayoshi Park (Japan) | DMG | 100,2 % sehr gut | 99,1 % sehr gut |
| Wendy - Der Traum von Arizona (Deutschland) | CGB | 99,7 % sehr gut | 96,6 % gut |
| Wetrix GB (Europa) | CGB | 100,1 % sehr gut | 100,0 % sehr gut |
| Wheel of Fortune (Deutschland) | DMG | 100,1 % sehr gut | 99,9 % sehr gut |
| Who Framed Roger Rabbit (Europa) | DMG | 100,2 % sehr gut | 100,1 % sehr gut |
| Who Framed Roger Rabbit (S) | DMG | 100,2 % sehr gut | 100,1 % sehr gut |
| Wings of Fury (Europa) | CGB | 100,0 % sehr gut | 96,9 % gut |
| Winner's Horse (Japan) | DMG | 100,0 % sehr gut | 98,8 % sehr gut |
| Winnie the Pooh - Adventures in the 100 Acre Wood (Europa) | CGB | 100,0 % sehr gut | 98,0 % sehr gut |
| Wizardry Gaiden 1 - Suffering of the Queen (Japan) | DMG | 100,6 % sehr gut | 97,3 % gut |
| Wizardry Gaiden 2 - Curse of the Ancient Emperor (Japan) | DMG | 101,2 % sehr gut | 97,9 % gut |
| Wizardry Gaiden 3 - Scripture of the Dark (Japan) | DMG | 101,1 % sehr gut | 98,2 % sehr gut |
| Wizards & Warriors Chapter X - The Fortress of Fear (USA/Europa) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Woody Woodpecker (Europa) | CGB | 100,3 % sehr gut | 99,9 % sehr gut |
| Woody Woodpecker Racing (USA) | CGB | 67,6 % eingeschränkt | 61,0 % eingeschränkt |
| World Beach Volley - 1992 GB Cup (Europa) | DMG | 101,5 % sehr gut | 101,5 % sehr gut |
| World Beach Volleyball 1991 GB Cup (Japan) | DMG | 101,5 % sehr gut | 101,5 % sehr gut |
| World Bowling (Japan) | DMG | 100,0 % sehr gut | 98,5 % sehr gut |
| World Cup '98 (Europa) | SGB | 100,0 % sehr gut | 98,7 % sehr gut |
| World Cup (Japan) | DMG | 100,1 % sehr gut | 87,6 % spielbar |
| World Cup Striker (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| World Cup USA '94 (Europa) | DMG | 100,0 % sehr gut | 97,0 % gut |
| World Cup USA '94 (Japan) | DMG | 100,0 % sehr gut | 97,0 % gut |
| World Ice Hockey (Japan) | DMG | 100,2 % sehr gut | 97,4 % gut |
| World Soccer GB (Japan) | SGB | 100,0 % sehr gut | 87,8 % spielbar |
| Worm Visitor (Sachen 4-in-1 Vol. 5) (Unl) | DMG | 100,0 % sehr gut | 99,9 % sehr gut |
| Worms Armageddon (Europa) | CGB | 96,4 % gut | 97,7 % gut |
| WWF King of the Ring (Japan) | DMG | 100,0 % sehr gut | 99,8 % sehr gut |
| WWF Superstars (Japan) | DMG | 100,1 % sehr gut | 98,2 % sehr gut |
| WWF Superstars (USA/Europa) | DMG | 100,0 % sehr gut | 98,1 % sehr gut |
| WWF Superstars 2 (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| WWF Superstars 2 (USA/Europa) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| X - Xekkusu (Japan) | DMG | 100,2 % sehr gut | 86,2 % spielbar |
| X-Men - Wolverine's Rage (Europa) | CGB | 100,0 % sehr gut | 99,7 % sehr gut |
| Xenon 2 - Megablast (Japan) | DMG | 100,0 % sehr gut | 99,4 % sehr gut |
| Xtreme Wheels (Europa) | CGB | 99,6 % sehr gut | 92,4 % gut |
| Yaiba (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Yaka Sekaishi (Japan) | DMG | 101,3 % sehr gut | 101,0 % sehr gut |
| Yakuman (Japan) | DMG | 100,1 % sehr gut | 100,0 % sehr gut |
| Yakyuuman (Japan) | DMG | 100,1 % sehr gut | 100,0 % sehr gut |
| Yamakawa Nihon (Japan) | DMG | 101,4 % sehr gut | 101,2 % sehr gut |
| Yannick Noah Tennis (Frankreich) | DMG | 100,0 % sehr gut | 98,0 % sehr gut |
| Yie Ar Kung Fu (V1.1) (Unl) | DMG | 100,0 % sehr gut | 99,0 % sehr gut |
| Yogi Bear in Yogi Bear's Goldrush (Europa) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Yojijukugo 288 (Japan) | DMG | 102,2 % sehr gut | 101,7 % sehr gut |
| Yoku Tsukawareru Eiken 2 Kyuu Level no Kaiwa Hyougen 333 (Japan) | DMG | 100,8 % sehr gut | 100,4 % sehr gut |
| Yoshi no Cookie (Japan) | DMG | 100,0 % sehr gut | 98,9 % sehr gut |
| Yoshi no Panepon (Japan) | SGB | 100,2 % sehr gut | 97,6 % gut |
| Yoshi no Tamago (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Yu Yu Hakusho Dai-3-dan - Makai no Tobira Hen (Japan) | DMG | 100,0 % sehr gut | 96,3 % gut |
| Yu-Gi-Oh - Dark Duel Stories (Europa) | CGB | 99,9 % sehr gut | 99,9 % sehr gut |
| Yu-Gi-Oh - Das Dunkle Duell (Deutschland) | CGB | 99,9 % sehr gut | 99,9 % sehr gut |
| Yu-Gi-Oh - Duel des Tenebres (Frankreich) | CGB | 99,9 % sehr gut | 99,9 % sehr gut |
| Yu-Gi-Oh! Duel Monsters (Japan) | SGB | 100,2 % sehr gut | 99,9 % sehr gut |
| Yuu Yuu Hakusho (Japan) | DMG | 100,4 % sehr gut | 90,9 % spielbar |
| Yuu Yuu Hakusho - Ankoku Bujutsu Kai (Japan) | DMG | 100,0 % sehr gut | 98,4 % sehr gut |
| Yuu Yuu Hakusho - Makai Touitsu (Japan) | SGB | 99,8 % sehr gut | 99,1 % sehr gut |
| Z - The Miracle of the Zone (Japan) | SGB | 100,0 % sehr gut | 99,9 % sehr gut |
| Z Kai - Chuga Kueitango 1132 Translator (Japan) | DMG | 102,0 % sehr gut | 102,0 % sehr gut |
| Z Kai - Eigo Kobun 285 Translator (Japan) | DMG | 102,0 % sehr gut | 102,0 % sehr gut |
| Z Kai - Etan 1500 Translator (Japan) | DMG | 102,0 % sehr gut | 101,9 % sehr gut |
| Z Kai - Jukugo 1017 Translator (Japan) | DMG | 102,4 % sehr gut | 102,4 % sehr gut |
| Z Kai - Kyukyoku no Kobun Tango (Japan) | DMG | 100,9 % sehr gut | 100,9 % sehr gut |
| Zankurou Musouken (Japan) | SGB | 99,9 % sehr gut | 99,4 % sehr gut |
| ZAS (Japan) | DMG | 100,0 % sehr gut | 99,2 % sehr gut |
| Zelda no Densetsu - Yume o Miru Shima (Japan) | DMG | 100,2 % sehr gut | 100,2 % sehr gut |
| Zelda no Densetsu - Yume o Miru Shima (Rev 1) (Japan) | DMG | 100,2 % sehr gut | 100,2 % sehr gut |
| Zen - Intergalactic Ninja (Europa) | DMG | 100,0 % sehr gut | 99,3 % sehr gut |
| Zen-Nippon Pro Wrestling Jet (Japan) | SGB | 100,1 % sehr gut | 99,9 % sehr gut |
| Zerd no Densetsu (Japan) | DMG | 100,1 % sehr gut | 100,1 % sehr gut |
| Zerd no Densetsu 2 - Xerd!! Gishin no Ryouiki (Japan) | DMG | 100,7 % sehr gut | 99,5 % sehr gut |
| Zettai Muteki Raijinou (Japan) | DMG | 100,6 % sehr gut | 100,3 % sehr gut |
| Zidane Football Generation (Europa) | CGB | 71,1 % eingeschränkt | 60,3 % eingeschränkt |
| Zipball (Sachen 4-in-1 Vol. 9) (Unl) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Zoids Densetsu (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |
| Zoo Block (Sachen) | DMG | 100,0 % sehr gut | 99,7 % sehr gut |
| Zool (Europa) | DMG | 100,0 % sehr gut | 99,2 % sehr gut |
| Zoop (Japan) | DMG | 100,0 % sehr gut | 100,0 % sehr gut |

</details>

### Nicht unterstützt

- **Game Boy Camera / Pocket Camera** (Cartridge-Typ $FC): Die Kamera speichert ihre 30 Fotos in 128 KB
  Cartridge-RAM, viermal so viel, wie Satoru für Cartridge-RAM hat, und der GBA hat keine Kamera. Die drei
  Kamera-ROMs starten (ihr Tempo in der Liste oben ist gemessen), Fotos aufnehmen und behalten geht aber nicht.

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
| `make VARIANT=everdrive` | `satoru_everdrive.gba` | EverDrive GBA | Uhr angenommen |
| `make VARIANT=rumble` | `satoru_rumble.gba` | Module mit Rumble über GPIO | Rumble zusätzlich über GPIO-Pin 3 |
| `make VARIANT=batteryless_carts` | `satoru_batteryless_carts.gba` | Repro-Module mit SRAM, aber ohne Batterie | der Spielstand liegt zusätzlich im Flash-ROM (siehe Speichern); nur dieser Build enthält den Code |
| `make VARIANT=superchis` | `satoru_superchis.gba` | SuperChis / SuperCard mit SuperFW | **Testbuild**: wie der Standard-Build (Uhr erkannt), aber *ROM-Zugriff* bleibt immer *Normal*: SuperCard-Speicher ist für die schnellen Wartezyklen zu langsam |

Der ROM-Header trägt den Titel `SATORU` und in jedem Build den Spielcode `SATR` (bis v0.9-rc1: `GMBC`,
der Code von Goomba Color, und `RTCX` im EverDrive-Build).

Einen anderen Spielcode legt `make GAMECODE=XXXX` fest (4 Zeichen; die Ausgabe heißt dann `satoru_XXXX.gba`).
Flashmodule und Emulatoren können den Speichertyp nach dem Spielcode wählen, und das ROM enthält keine
Speichertyp-Kennung, an der sie ihn sonst erkennen. Einen eigenen Code deshalb erst auf den eigenen
Modulen testen (speichern, ausschalten, wieder einschalten; auch ein Spiel mit 32 KB Cart-RAM und das
japanische Pokémon Kristall) und einen Code wählen, den kein kommerzielles GBA-Spiel verwendet.

### Spielbares ROM erstellen

Ein spielbares ROM ist der Emulator mit angehängtem Game-Boy-ROM:

    cat satoru.gba spiel.gbc > spiel.gba

Unter Windows: `copy /b satoru.gba + spiel.gbc spiel.gba`.

Ohne Kommandozeile: Der Satoru-Multi-Patcher, das bisherige ROM-Builder-Programm (Windows mit Fenster, Linux und macOS; bei den Release-Downloads)
baut die ROM, auch mit mehreren Spielen und Namen mit Leerzeichen. Es patcht auch ROMs (IPS, EBP, BPS, UPS, xdelta, BDF, APS, RUP, PPF, Star Rod; ein zweiter Patch obendrauf, etwa die
Übersetzung eines Hacks) und wandelt Spielstände zwischen Satoru und anderen Emulatoren, Flash-Modulen und
Modul-Lesegeräten um. Details: [tools/multipatcher/README.md](tools/multipatcher/README.md).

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
(bootlegs only)", oder in `~/.config/mgba/config.ini` (`[override.GMBC]` für Builds bis v0.9-rc1):

    [override.SATR]
    savetype=SRAM512

### Spielstände übertragen

    python3 tools/satorusave.py list   SATORU.sav [SPIEL.gbc ...]
    python3 tools/satorusave.py export SATORU.sav SPIEL.gbc SPIEL.sav
    python3 tools/satorusave.py import SATORU.sav SPIEL.gbc SPIEL.sav [--delete-states]

Das Werkzeug braucht das ROM des Spiels und legt beim Import `SATORU.sav.bak` an (mit `--out NEU.sav`
schreibt er stattdessen eine neue Datei). Bei Modulen mit Uhr schreibt der Export den Uhr-Block mit, der
Import übernimmt ihn (`--no-clock` schaltet das ab).

Ohne Python: Der Reiter *Spielstände* des Satoru-Multi-Patchers macht dasselbe.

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

Satoru baut auf früheren Projekten auf (unten aufgeführt): Goomba, Goomba Color, Jagoomba Color und MiGoomba.
Ihr Code hat keine Lizenz: Alle Rechte daran bleiben bei seinen Urhebern (FluBBa, Dwedit, Jaga und die
Mitwirkenden an Jagoomba Color, Michele Primavera). Satoru lizenziert diesen Code nicht, und die GPL unten
gilt nicht für ihn. Satoru enthält außerdem Flash-Code aus Lesserkumas Goomba-Color-Fork (Batteryless-Build),
mit Erlaubnis verwendet; auch ihn deckt die GPL unten nicht ab.

Excalicas eigene Änderungen: Copyright (C) 2026 Excalica. Sie sind freie Software: Du kannst sie unter den
Bedingungen der GNU General Public License, wie von der Free Software Foundation veröffentlicht, weitergeben
und/oder verändern, entweder gemäß Version 2 der Lizenz oder (nach deiner Wahl) jeder späteren Version
(GPL-2.0-or-later). Sie werden OHNE JEDE GEWÄHRLEISTUNG bereitgestellt; Einzelheiten in [LICENSE](LICENSE)
(englischer Originaltext, der allein verbindlich ist).

miniLZO steht unter der GPL (`src/minilzo.107/COPYING`); die übrigen unten genannten Fremdbestandteile
behalten ihre eigenen Lizenzen.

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
