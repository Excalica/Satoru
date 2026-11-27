# Satoru

<p align="center">
  <img src="docs/satoru_logo.png" alt="Satoru" width="92">
</p>

[English](README.md) | **Deutsch** | [Español](README.es.md) | [Français](README.fr.md) | [Italiano](README.it.md)

**Aktuell: v0.15a** – [Release-Notes](RELEASE_NOTES.md#deutsch) (English, Deutsch, Español, Français, Italiano)

Satoru ist ein Game-Boy- und Game-Boy-Color-Emulator für den Game Boy Advance, Version 0.15a. Ziel ist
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
- **Anzeige -> Bild: Normal / Gestreckt / Vollbild**:
  *Gestreckt* legt die 144 GB-Zeilen auf die 160 GBA-Zeilen (160x160); kostet 12-14 % Rechenzeit, Effekte
  pro Zeile (Paletten, Sprites) sind dabei aus. *Vollbild* füllt den ganzen GBA-Bildschirm (240x160): Das
  Bild wird per Software in eine Bitmap gezeichnet, doppelt gepuffert (kein Bildreißen), und nur
  geänderte Zeilen werden neu gezeichnet. Beim Einschalten weist ein Hinweis darauf hin, dass nur einige
  Spiele damit flüssig laufen. Geschwindigkeit im Vollbild (Auto, gemessen in Intros und Titelbildern):
  Tetris, LEGO Racers, Gex, Croc 100 %; Rayman 2 etwa 99 %; Mickey's Racing Adventure etwa 94 %; Pokémon
  Kristall etwa 87 %; Croc 2 etwa 81 %; Pokémon Blau etwa 80 %; Pokémon Gold etwa 77 %; Polished Crystal
  in der Oberwelt etwa 70 %.
- **Anzeige -> Vollbild, Bilder/s: Auto / 60 / 30 / 20 / 15**: wie oft das
  Vollbild ein Bild zeichnet. Auto zeichnet jedes 2. Bild, solange das Spiel mithält, und jedes 4., wenn
  es zurückliegt. Weniger Bilder lassen dem Spiel mehr Zeit (Pokémon Gold: 48 % bei 60, 68 % bei 30, 77 %
  bei 15).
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
  GBC-Spielpaletten) in Seiten; Links/Rechts blättert um. Die Wahl ersetzt die automatische.
- Schreibzugriffe auf Hintergrundpaletten, während eine Zeile gezeichnet wird (Mode 3), werden wie auf
  echter Hardware ignoriert (Rennfarben von LEGO Racers).
- Paletten pro Zeile für DMG- und GBC-Spiele, Sprites pro Zeile, Sprites verlängern Mode 3.

### Menü
Das Menü öffnet sich mit L+R. Das Spiel wird dahinter schwarz ausgeblendet; jeder Menüpunkt hat eine
farbige Kachel, und die Schrift hat einen schwarzen Hintergrund, damit sie lesbar bleibt. In den
Anzeige-Einstellungen blendet das Spiel nach jeder Änderung (Palette, Gamma, Farben) 2 Sekunden lang ein
und zeigt das Ergebnis. Der letzte Punkt, **Credits**, nennt die Personen und Projekte, auf denen Satoru aufbaut.

**Sprachen:** English (Englisch), Deutsch, Espanol (Spanisch), Francais (Französisch) und Italiano
(Italienisch). Den dritten Punkt im Hauptmenü (*Language* bzw. *Sprache*) wählen und A drücken, um zur
nächsten Sprache zu wechseln. Die Wahl wird im Spielstand gespeichert und gilt für das Hauptmenü, die
Untermenüs Anzeige, Einstellungen und Tempo-Hacks samt ihren Werten sowie für die Savestate- und
SRAM-Bildschirme. Die Namen der Farbpaletten bleiben unverändert. Die Menüschrift hat keine Umlaute und
Akzente; sie werden ausgeschrieben (ae, oe, ue) oder weggelassen.

<p align="center">
  <img src="docs/satoru_languages.png" alt="Satoru-Menü auf Englisch, Deutsch, Spanisch, Französisch und Italienisch" width="720">
</p>

### Menüpunkte

| Hauptmenü | Funktion |
|---|---|
| B-Dauerfeuer / A-Dauerfeuer: AUS / AN / mit R | Dauerfeuer für die Taste; *mit R*: nur solange R gehalten wird |
| Sprache | English, Deutsch, Espanol, Francais, Italiano |
| Anzeige | Untermenü, siehe unten |
| Einstellungen | Untermenü, siehe unten |
| Tempo-Hacks | Untermenü, siehe unten |
| Zustand speichern / Zustand laden | Savestates (mehrere pro Spiel, in der GBA-Speicherdatei) |
| SRAM verwalten | die Spielstände in der GBA-Speicherdatei; SELECT löscht einen |
| Ruhemodus | Ruhemodus des GBA; Start+Select weckt ihn auf |
| Neustart | startet das Spiel neu (bei mehreren Spielen: zurück zur Spielauswahl) |
| Zurueck | zurück ins Spiel (B, L oder R schließen das Menü ebenfalls) |
| Credits | die Personen und Projekte, auf denen Satoru aufbaut |

| Anzeige | Funktion |
|---|---|
| Palette | Palette für Game-Boy-Spiele (automatisch oder von Hand; Seiten: Links/Rechts) |
| Gamma | Helligkeit der Farben |
| GBC-Farben: GBA / GBC-LCD | kräftig oder wie auf dem GBC-Bildschirm |
| Bild: Normal / Gestreckt / Vollbild | 160x144, 160x160 oder 240x160 (siehe Bild oben) |
| Vollbild, Bilder/s: Auto / 60 / 30 / 20 / 15 | wie oft das Vollbild ein Bild zeichnet |
| Vollbild, Zeilenpal.: AN / AUS | Paletten pro Zeile im Vollbild |
| SGB-Palette Nr.: 0-3 | welche der vier SGB-Paletten das Bild färbt (0: wie vom Spiel gesetzt) |

| Einstellungen | Funktion |
|---|---|
| VSync: AN / AUS / ZEITLUPE | auf das GBA-Bild warten, ungebremst laufen oder Zeitlupe |
| FPS-Anzeige | Bilder pro Sekunde auf dem Bildschirm |
| Auto-Ruhe: 5min / 10min / 30min / AUS | Ruhemodus nach so langer Zeit ohne Eingabe |
| A-B tauschen | A und B vertauscht |
| Zustand autom. laden | beim Spielstart den letzten Savestate laden |
| Game Boy: GB / SGB vor GBC / GBC vor SGB / GBC+SGB | welcher Game Boy emuliert wird, wenn ein Spiel mehrere unterstützt |
| Auto-SGB-Rahmen | den Super-Game-Boy-Rahmen eines Spiels anzeigen |
| Als GBA melden | GBC-Spielen melden, dass sie auf einem GBA laufen (manche bieten dann mehr oder passen die Farben an) |

| Tempo-Hacks | Funktion |
|---|---|
| Doppeltempo: Voll / Halb | *Voll*: GBC-Spiele mit doppeltem Takt bekommen doppelte CPU-Zeit; *Halb*: nur ihre Timer laufen doppelt schnell (weniger GBA-Zeit, das Spiel selbst kann langsamer laufen) |
| LCD-Zeilen-Hack: AUS / Niedrig / Mittel / Hoch | liest ein Spiel LY oder STAT, springt die Zeit um 0, 32 oder 240 Zyklen vor: Warteschleifen enden früher, ungenauer |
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
- Tempo-Hacks überspringen das Warten in Schleifen, die LY (auch `cp n / jr z`), STAT (auch über
  `ld a,(ff00+c)`, Mickey's Racing Adventure) oder ein laufendes HDMA (LEGO Racers) abfragen.
- MBC1 Mode 1 und MBC1M, MBC2 mit eingebautem RAM, HuC-1, HuC-3 mit Uhr, MBC3-Uhr, MBC30.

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

Gemessen mit v0.15a; die Ergebnisse sind dieselben wie in v0.12a bis v0.14a.

Blargg cpu_instrs besteht. Die meisten übrigen Tests brauchen taktgenaues Timing innerhalb einer Zeile,
das Satoru zugunsten der Geschwindigkeit nicht nachbildet. Bei rtc3test bestehen alle Logikprüfungen;
die Zeitmessungen liegen um eine DIV-Periode (15,6 ms) daneben, weil der Timer an Zeilengrenzen nachlädt.

## Bauen

- devkitPro mit den GBA-Werkzeugen (devkitARM) installieren; unter Windows die devkitPro-MSYS2-Shell.
- `make` in diesem Verzeichnis erzeugt `satoru.gba` (Emulator) und `satoru.elf` (mit Debug-Symbolen).

| Befehl | Ausgabe | Für | Unterschied |
|---|---|---|---|
| `make` | `satoru.gba` | alle Module | |
| `make VARIANT=ezo` | `satoru_ezo.gba` | EZ-Flash Omega | Uhr angenommen statt erkannt; Einstellungen werden beim Verlassen des Menüs nicht gespeichert |
| `make VARIANT=ezode` | `satoru_ezode.gba` | EZ-Flash Omega Definitive Edition | Uhr angenommen; Rumble über das Modul |
| `make VARIANT=everdrive` | `satoru_everdrive.gba` | EverDrive GBA | Uhr angenommen; ROM-Header SATORU / RTCX |
| `make VARIANT=rumble` | `satoru_rumble.gba` | Module mit Rumble über GPIO | Rumble zusätzlich über GPIO-Pin 3 |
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

`make` erledigt das ebenfalls, auch für mehrere Spiele mit Auswahlmenü:

    make pfad/zu/spiel.gbc [OUT=name.gba]               # -> spiel.gba
    make spiel1.gbc spiel2.gb spiel3.gbc [OUT=name.gba]  # -> compilation.gba

Jedes ROM wird auf die Größe aus seinem Header aufgefüllt oder gekürzt; das Ergebnis muss in 32 MB passen.
Dateinamen mit Leerzeichen vorher umbenennen.

## Spielstände

Satoru legt alles im GBA-Spielstand ab (SRAM des Flashmoduls oder Emulators): Savestates und das Cart-RAM
jedes Spiels, LZO-gepackt und über eine Prüfsumme des ROMs gefunden.

| Cart-RAM des Spiels | 64 KB GBA-SRAM | 32 KB GBA-SRAM |
|---|---|---|
| bis 8 KB | direkt geschrieben | direkt geschrieben |
| 32 KB | direkt geschrieben, wenn Savestates und andere Spielstände in die ersten 32 KB passen | beim Öffnen des Menüs (L+R) gepackt, und durch den Auto-Save, wenn das Spiel sein Cart-RAM abschaltet |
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

Das Werkzeug braucht das ROM des Spiels und legt beim Import `SATORU.sav.bak` an. Bei Modulen mit Uhr
schreibt der Export den Uhr-Block mit, der Import übernimmt ihn (`--no-clock` schaltet das ab).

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
