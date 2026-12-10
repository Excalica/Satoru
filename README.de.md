# Satoru

<p align="center">
  <img src="docs/satoru_logo.png" alt="Satoru" width="92">
</p>
<p align="center">
  <b>Webseite: <a href="https://satoru-emu.org/de/">satoru-emu.org</a></b><br>
  Funktionen, Spieleliste des Drei-Phasen-Tests, Downloads für jedes Modul und das Video zur Feature-Tour, in fünf Sprachen.
</p>

> [!CAUTION]
> **EverDrive GBA Pro:** Tilt für Satoru im EverDrive vorerst nicht einschalten. Das würde Spielstände beschädigen. Ein eigener Build für das EverDrive GBA Pro folgt.

[English](README.md) | **Deutsch** | [Español](README.es.md) | [Français](README.fr.md) | [Italiano](README.it.md)

**Aktuell: Satoru v1.01** – [Release-Notes](RELEASE_NOTES.md#deutsch) (English, Deutsch, Español, Français, Italiano)

Transparenz: Satoru wird mit Unterstützung von KI-Werkzeugen unter Leitung und Prüfung des Entwicklers entwickelt – siehe [KI-Nutzung](AI_USAGE.md#deutsch).

Satoru ist ein Game-Boy- und Game-Boy-Color-Emulator für den Game Boy Advance, Version 1.01. Ziel ist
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
| Blargg | 2/9 |
| Mooneye Test Suite | 48/112 |
| Mooneye (wilbertpol) | 17/116 |
| GBMicrotest | 138/513 |
| SameSuite | 3/78 |
| AGE | 1/47 |
| Mealybug Tearoom | 1/35 |
| cgb-acid2 / dmg-acid2 | 0/2 |
| MBC3 tester | 1/1 |
| rtc3test (MBC3-Uhr) | 1/3 |
| **Gesamt** | **212/916** |

Gemessen mit v1.01 (212/916). v0.12a bis v0.9-rc1: 206/916; seitdem bestehen auch intr_timing (Mooneye und wilbertpol), ei_delay_halt (SameSuite) und ei-halt (AGE) (v0.91-rc1 und v0.99-rc1: 210/916), seit v0.99-rc1 außerdem halt_bug (Blargg) (v1.0: 211/916) und seit v1.0 div_write_trigger (SameSuite).

Blargg cpu_instrs und halt_bug bestehen. Die meisten übrigen Tests brauchen taktgenaues Timing innerhalb einer Zeile,
das Satoru zugunsten der Geschwindigkeit nicht nachbildet. Bei rtc3test bestehen alle Logikprüfungen;
der Takt misst eine Sekunde als 992,5 ms (v1.0: 985,3 ms), weil die Timer einmal je Zeile weiterlaufen.

**Spiele**: 224 Game-Boy- und Game-Boy-Color-Spiele (auch Hacks wie Pokémon Prism) liefen je 10.000 Bilder
im Normalmodus und im Vollbild mit festem Tastenplan, parallel zu mGBAs Game-Boy-Kern. Keines hängt. Tempo
im Normalmodus: im Mittel 94 %, 153 Spiele mit 95 % oder mehr, 23 unter 80 %; im Vollbild im Mittel 81 %. Am
langsamsten sind Hi-Colour-Spiele: The Fish Files 57 %, Deadly Skies 57 %, The New Addams Family 60 %, Alone
in the Dark: The New Nightmare 67 %. Pokémon Polished Crystal lief 83 Szenarien mit bis zu 60.000 Bildern
(etwa 21 Stunden Spielzeit je Modus): im Mittel 98 % im Normalmodus, 89 % im Vollbild; die dabei
geschriebenen Spielstände laden in mGBA.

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

### Bekannte Abweichungen: Sprite-Farben

- **Le Mans 24 Hours** und **Chiki Chiki Machine Mou Race**: Einige Sprites erscheinen in anderen Farben als
  auf dem Game Boy Color (in Le Mans ist das Auto rot statt orange). Beide Spiele wechseln die Sprite-Paletten
  Zeile für Zeile, Satoru übernimmt sie einmal pro Bild. Das lässt sich derzeit nur auf Kosten des Tempos
  anderer Spiele ändern (gemessen 2–10 % mehr Last, z. B. Keep the Balance, Vegas Games, Driver).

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
