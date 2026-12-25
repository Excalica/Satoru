<p align="center">
  <img src="docs/satoru_logo.png" alt="Satoru" width="92">
</p>
<h1 align="center">Satoru</h1>
<p align="center">
  <b>Game-Boy- und Game-Boy-Color-Emulator für den Game Boy Advance</b><br>
  Version 1.26 XMas Edition · läuft auf echter Hardware von jedem Flashmodul
</p>
<p align="center">
  <a href="https://github.com/Excalica/Satoru/releases/latest"><b>Download</b></a> ·
  <a href="https://satoru-emu.org/de/">Webseite</a> ·
  <a href="https://satoru-emu.org/de/games/">Spieleliste</a> ·
  <a href="RELEASE_NOTES.md#deutsch">Release-Notes</a> ·
  <a href="https://www.youtube.com/watch?v=dOjiHWQjnL0">Video zur XMas Edition (YouTube, 13 min)</a>
</p>
<p align="center">
  <a href="README.md">English</a> · <b>Deutsch</b> · <a href="README.es.md">Español</a> · <a href="README.fr.md">Français</a> · <a href="README.it.md">Italiano</a>
</p>

<p align="center">
  <img src="docs/satoru_xmas_de.png" alt="Satoru XMas Edition: der Gruß und das Weihnachtsmenü" width="720"><br>
  🎄 <b>Frohe Weihnachten!</b> Beim ersten Öffnen des Menüs nach dem Einschalten begrüßt dich Satoru mit Baum, Schnee und Jingle Bells. 🎄
</p>

> [!CAUTION]
> **Der Satoru-Multi-Patcher 1.61 passt nur zu Satoru v1.26 XMas und neuer.** Nicht mit älteren Fassungen verwenden: Für v1.20 und älter den Multi-Patcher 1.51 behalten. Der Translator nimmt nur die Emulatordateien des Releases v1.26 XMas an. Als Version steht im Menü nur „Xmas“.

> [!CAUTION]
> **EverDrive GBA Pro:** Tilt für Satoru im EverDrive nur mit dem experimentellen Build `satoru_v1.26XMas_everdrive_pro_tilt_experimental.gba` einschalten. Mit jedem anderen Build würde das Spielstände beschädigen.

> [!CAUTION]
> **Update von v1.1 oder älter: vorher die GBA-Speicherdatei (.sav) sichern.** Seit v1.11 legt Satoru jeden Spielstand unter einer neuen Kennung ab, damit Spiele mit gleichen ersten 16 KB (Pokémon Gold/Silber, Rot/Blau, Medarot Kabuto/Kuwagata …) eigene Spielstände haben. Ein vorhandener Spielstand wird beim ersten Start seines Spiels übernommen. Haben sich zwei solche Spiele in v1.1 einen Spielstand geteilt (Multi-ROM oder Pogoshell), geht er an das Spiel, dessen Titel darin steht; das andere Spiel startet ohne Spielstand. Nach dem ersten Start mit v1.11 oder neuer findet v1.1 oder älter diese Spielstände nicht mehr, also nicht zurückwechseln. Zum Ein- und Auslesen von Spielständen Satoru-Multi-Patcher 1.4 oder neuer verwenden (1.3 findet Spielstände ab v1.11 nicht).

Ziel ist hohe Kompatibilität, ohne den GBA langsamer zu machen: Jede Änderung wird in Rechenzeit gemessen.
Pixelgenaue Darstellung ist kein Ziel. Satoru baut auf Goomba, Goomba Color, Jagoomba Color und MiGoomba auf
(siehe [Credits](#credits-und-lizenz)); die Seite [Goomba-Familie](https://satoru-emu.org/de/goomba-family/) vergleicht alle fünf.

**Inhalt:** [Schnellstart](#schnellstart) · [Highlights](#highlights) · [Steuerung und Menü](#steuerung-und-menü) · [Funktionen](#funktionen-im-detail) · [Kompatibilität](#kompatibilität) · [Bauen](#bauen) · [Credits und Lizenz](#credits-und-lizenz)

<p align="center">
  <a href="https://www.youtube.com/watch?v=dOjiHWQjnL0"><img src="docs/satoru_xmas_video.jpg" alt="Das Video zur Satoru XMas Edition (13 Minuten): auf YouTube ansehen" width="480"></a>
</p>

## Schnellstart

1. **Lade** den Build für dein Modul aus dem [neuesten Release](https://github.com/Excalica/Satoru/releases/latest) herunter:

   | Datei | Für |
   |---|---|
   | `satoru_v1.26XMas.gba` | alle Flashmodule |
   | `satoru_v1.26XMas_everdrive.gba` | EverDrive GBA |
   | `satoru_v1.26XMas_everdrive_pro_tilt_experimental.gba` | EverDrive GBA Pro mit Neigungssensor für Kirby Tilt 'n' Tumble und Command Master, **experimentell**: auf Hardware nicht getestet |
   | `satoru_v1.26XMas_ezo.gba` | EZ-Flash Omega |
   | `satoru_v1.26XMas_ezode.gba` | EZ-Flash Omega Definitive Edition (Rumble über das Modul) |
   | `satoru_v1.26XMas_rumble.gba` | Module mit Rumble über GPIO-Pin 3 |
   | `satoru_v1.26XMas_batteryless_carts.gba` | Repro-Module mit SRAM, aber ohne Batterie |
   | `satoru_v1.26XMas_superchis.gba` | SuperChis / SuperCard (SuperFW), Testbuild |
   | `satoru-multi-patcher_1.61_windows.zip`, `…_linux_x64`, `…_linux_arm64`, `…_macos_arm`, `…_macos_intel` (`.tar.gz`) | Satoru-Multi-Patcher für Windows, Linux und macOS, **nur für v1.26 XMas und neuer** |
   | `Uebersetzer_Spiele.txt` | die 445 Spiele mit Übersetzung, mit Tempo vorher und nachher |

2. **Füge dein Spiel hinzu.** Der Satoru-Multi-Patcher (Windows, Linux, macOS; bei den Release-Downloads) baut die
   spielbare ROM, auch mit mehreren Spielen und einem Auswahlmenü mit Namen nach deiner Wahl. Oder häng das Spiel selbst an:
   `copy /b satoru.gba + game.gbc game.gba` (Windows) oder `cat satoru.gba game.gbc > game.gba`. Eine [Übersetzung](docs/Uebersetzer_Spiele.txt), die ein Spiel schneller macht, kann nur der Multi-Patcher einbauen.
3. **Spiele.** L+R öffnet das Menü.

<p align="center">
  <img src="docs/multipatcher_build_de.png" alt="Satoru-Multi-Patcher: ROM erstellen" width="260">
  <img src="docs/multipatcher_patch_de.png" alt="Satoru-Multi-Patcher: ROM patchen" width="260">
  <img src="docs/multipatcher_saves_de.png" alt="Satoru-Multi-Patcher: Spielstände" width="260">
</p>

## Highlights

- **Translator** (neu): Der Satoru-Multi-Patcher wandelt die am häufigsten laufenden Teile eines Spiels in GBA-Befehle um, aus deiner eigenen ROM.
  [445 Spiele](docs/Uebersetzer_Spiele.txt) werden unterstützt; im Mittel kommen sie im Vollbild von 91 auf 97 % und im normalen Bild von 94 auf 99 %.
- **Vollbild** in drei Formen (240x160, 4:3, 10:9), doppelt gepuffert, nur geänderte Zeilen werden gezeichnet.
- **Automatische Farben** für Game-Boy-Spiele, pro Spiel gewählt wie auf einem Super Game Boy; alle SGB-Paletten,
  die Spielpaletten des GBC und drei eigene mit Editor.
- **Super Game Boy**: Rahmen und Farbbereiche; ein Satoru-Rahmen für Spiele ohne eigenen.
- **Spielstände überstehen das Ausschalten**: Cart-RAM wird direkt in den GBA-SRAM geschrieben; Savestates; Spielstände
  lassen sich mit anderen Emulatoren und Flashmodulen austauschen.
- **Uhren**: vollständige MBC3-Uhr (Pokémon Gold, Silber, Kristall), HuC-3 und TAMA5, mit Uhr-Menü.
- **Besondere Module**: MBC6, MBC7-Neigungsspiele (Kirby Tilt 'n' Tumble), Sachen-Multicarts, Rumble.
- **Warteschleifen werden erkannt** und übersprungen, so laufen viele Spiele auf dem GBA mit voller Geschwindigkeit.
- **Mehrere Spiele in einer ROM** mit Auswahlmenü; der Satoru-Multi-Patcher gibt jedem Spiel den Namen, den du willst.
- **Menü** mit Kacheln, fünf Sprachen (English, Deutsch, Español, Français, Italiano) und elf Designs.
- **Cheats**: eine Menükachel mit fertigen Cheats für 1.430 Spielfassungen (GameShark- und Game-Genie-Codes, eingebaut);
  Satoru erkennt das Spiel selbst und merkt sich je Spiel, was eingeschaltet ist.

## Steuerung und Menü

| Tasten im Spiel | |
|---|---|
| L+R | öffnet das Menü (B schließt es); stattdessen L+Select, wenn im Menü *Tasten* gewählt |
| R+Select / R+Start | Quicksave / Quickload: aus, bis sie im Menü *Sichern* / *Laden* (letzte Zeile) eingeschaltet werden |
| R+Rechts / R+Links | nächster / vorheriger Bildmodus (Normal, Vollbild, Vollbild 4:3, Vollbild 10:9) |

Solange nur L oder nur R gehalten wird, sieht das Spiel kein Select und Start; solange R gehalten wird, auch kein Links und Rechts. In den Neigungsspielen (Kirby Tilt 'n' Tumble, Command Master) und bei Autofire „mit R“ gibt es keine Bildmodus-Tasten: dort gehört R dem Spiel. Das Tempo (normal, ohne
Bildbremse, Zeitlupe) wird mit *VSync* im Menü *Option* umgeschaltet.

Das Hauptmenü besteht aus zwei Seiten mit Kacheln: Links/Rechts und Hoch/Runter bewegen, A öffnet eine Kachel. In den
Listen dahinter schaltet A oder Rechts eine Einstellung weiter, Links zurück. Einstellungen werden im Spielstand
gespeichert. Die Menüschrift hat keine Umlaute und Akzente; sie werden ausgeschrieben (ae, oe, ue) oder weggelassen.

<details>
<summary><b>Alle Menüpunkte</b> (Kacheln, Anzeige, Option, Tempo)</summary>

<p align="center">
  <img src="docs/satoru_display.png" alt="Anzeige-Menü von Satoru auf Englisch und Deutsch" width="640">
</p>

| Kachel | Funktion |
|---|---|
| Sichern, Laden | Savestates (mehrere pro Spiel, in der GBA-Speicherdatei) |
| Anzeige | Bild, Farben und Paletten, siehe unten |
| Palette | die Palettenliste, direkt geöffnet |
| Tasten | Dauerfeuer für A und B (immer oder nur mit gehaltenem R), A und B tauschen; die Tasten, die das Menü öffnen (L+R oder L+Select) |
| Option | weitere Einstellungen, siehe unten |
| Tempo | Tempo-Hacks, siehe unten |
| Sprache | English, Deutsch, Espanol, Francais, Italiano |
| GB-Modus | auf welchem Game Boy ein Spiel läuft, siehe unten |
| SRAM | die Spielstände in der GBA-Speicherdatei; Select löscht einen |
| Cheats | fertige GameShark- und Game-Genie-Codes für das laufende Spiel, bis zu 16 gleichzeitig, je Spiel gemerkt; übersetzte Spiele haben keine |
| Uhr | nur Spiele mit Uhr (MBC3, HuC-3, TAMA5): Feld für Feld ändern, Uhr des GBA-Moduls übernehmen, +1 Stunde/Tag/Woche, auf 0 setzen; vor *Speichern* erreicht nichts das Spiel; *GBA-Uhr nutzen: AN / AUS* |
| Ruhe | Ruhemodus des GBA; Start+Select weckt ihn auf (nicht auf Konsolen mit IPS-Display- oder LED-Umbau: die Tasten wecken sie unter Umständen nicht) |
| Reset | startet das Spiel neu (bei mehreren Spielen: zurück zur Spielauswahl) |
| Ende | zurück ins Menü des Flashmoduls, wo das Modul es unterstützt, sonst startet Satoru neu |
| Credits | die Personen und Projekte, auf denen Satoru aufbaut |

| Anzeige | Funktion |
|---|---|
| Palette | für Game-Boy-Spiele: automatisch oder von Hand gewählt und pro Spiel gespeichert; Links/Rechts blättert um; *Eigene 1-3* gehören dir (A bearbeitet sie: Hintergrund, Sprites 1, Sprites 2, je vier Farben) |
| Gamma | Helligkeit der Farben |
| GBC-Farben: GBA / GBC-LCD | kräftig oder wie auf dem GBC-Bildschirm. In Spielen, die ihre Hintergrundfarben innerhalb des Bildes wechseln (Lucky Luke, Hi-Colour-Bilder), ändert GBC-LCD nur die Sprites: Absicht, die Farben jeder Zeile umzurechnen würde zu viel GBA-Rechenzeit kosten |
| Bild: Normal / Vollbild / Vollbild 4:3 / Vollbild 10:9 | 160x144, 240x160, 213x160 oder 177x160 |
| Vollbild, Bilder/s: Auto / 60 / 30 / 20 / 15 | wie oft das Vollbild ein Bild zeichnet; Auto: jedes 2. Bild, jedes 4., wenn das Spiel zurückliegt |
| Vollbild, Zeilenpal.: AN / AUS | Paletten, die sich von Zeile zu Zeile ändern, auch im Vollbild (Hi-Colour-Bilder) |
| SGB-Palette Nr.: 0-3 | nur SGB-Spiele: 1-3 setzen SGB-Palette 1-3 an die Stelle von Palette 0 |
| Satoru-Rahmen: AN / AUS | ein Rahmen mit dem Satoru-Logo für Spiele ohne SGB-Rahmen (Normalbild), in den Farben des Menü-Designs |
| Design | die Farben des Menüs: Satoru, Berry, Indigo, Glacier, Arctic, Lime, Sunset, Onyx, Gold, Classic, Christmas (mit Schnee) |

| Option | Funktion |
|---|---|
| VSync: AN / AUS / ZEITLUPE | auf das GBA-Bild warten, ungebremst laufen oder Zeitlupe |
| FPS-Anzeige | Bilder pro Sekunde auf dem Bildschirm |
| Auto-Ruhe: 5min / 10min / 30min / AUS | Ruhemodus nach so langer Zeit ohne Eingabe (Standard AUS; mit IPS-Display- oder LED-Umbau auf AUS lassen) |
| Zustand autom. laden | beim Spielstart den letzten Savestate laden |
| Auto-SGB-Rahmen | den Super-Game-Boy-Rahmen eines Spiels anzeigen |
| Autosave: AN / AUS | *AUS*: Spiele, deren Spielstand nicht direkt geschrieben wird, werden nur beim Öffnen des Menüs gesichert, ohne kurze Pause im Spiel; Pokémon-Spiele werden trotzdem sofort gesichert |

| GB-Modus | Funktion |
|---|---|
| Modus: Gameboy Classic / Gameboy Color / Super Game Boy | *Gameboy Classic*: jedes Spiel läuft als einfacher Game Boy; Spiele, die auch auf dem alten Game Boy laufen, nutzen dann ihr Schwarzweiss-Programm und sind oft deutlich schneller, reine Color-Spiele zeigen einen Hinweis oder nichts. *Gameboy Color* (Standard) und *Super Game Boy* wählen für Spiele, die beides unterstützen. Gilt ab dem nächsten Start des Spiels (*Reset*). Die Zeile *Reihenfolge* darunter zeigt, was ein Spiel bekommt: *GBC > SGB > GB* heisst Color, wenn das Spiel es unterstützt, sonst Super Game Boy, sonst einfacher Game Boy |
| Als GBA anmelden: Ja / Nein | GBC-Spielen melden, dass sie auf einem GBA laufen (manche bieten dann mehr oder hellen ihre Farben auf). Auf einem GBA von Anfang an *Ja*, auf einem DS *Nein*. Spiele, die sich auf einem GBA bekanntermassen sperren (Pocket Music, Chee-Chai Alien), erfahren es nie |

| Tempo | Funktion |
|---|---|
| Doppeltempo: Voll / Halb | *Halb*: GBC-Spiele mit doppeltem Takt bekommen nur die halbe CPU-Zeit (weniger GBA-Zeit, das Spiel kann langsamer laufen) |
| LCD-Zeilen-Hack: AUS / Niedrig / Mittel / Hoch | eine Schleife, die LY abfragt, beendet die Zeile sofort; Lesen von STAT lässt die Zeit vorspringen. Ungenauer; wird bei jedem Spielstart pro Spiel gesetzt, nicht gespeichert |
| EWRAM (n. Micro/DS): Normal / Schnell | GBA-Arbeitsspeicher mit 1 statt 2 Wartezyklen (einige % schneller); stürzt auf GB Micro, DS und DS Lite ab; wird nicht gespeichert |
| ROM-Zugriff: Normal / Schnell | schnellere Wartezyklen für das Modul-ROM (2-10 % schneller); von Anfang an *Schnell* auf Modulen, die einen Lesetest bestehen; wird nicht gespeichert |

<p align="center">
  <img src="docs/satoru_designs.png" alt="Die zehn Menü-Designs von Satoru" width="800">
</p>

<p align="center">
  <img src="docs/satoru_languages.png" alt="Satoru-Menü auf Englisch, Deutsch, Spanisch, Französisch und Italienisch" width="720">
</p>

</details>

## Funktionen im Detail

<details>
<summary><b>Bild</b></summary>

- **Vollbild** (*Vollbild*, *Vollbild 4:3*, *Vollbild 10:9*) wird per Software in eine Bitmap gezeichnet, doppelt gepuffert
  (kein Bildreißen); nur geänderte Zeilen werden neu gezeichnet. Tempo pro Spiel:
  [satoru-emu.org/de/games](https://satoru-emu.org/de/games/).
- **Automatische Farben für Game-Boy-Spiele** wie auf einem echten Super Game Boy: die eigene SGB-Palette des Spiels
  (26 Titel, erkannt am Titel im Spielkopf, also alle Versionen und Regionen), sonst die Empfehlung aus Nintendo
  Power (21 Titel), sonst die Game-Boy-Color-Palette des Spiels (nur Nintendo-Spiele, wie auf dem GBC), sonst die
  SGB-Standardpalette 1-A. Spiele mit eigenen SGB-Farben senden diese selbst. Eine von Hand gewählte Palette
  ersetzt die automatische und wird für die letzten 8 Spiele gespeichert.
- **Super-Game-Boy-Farbbereiche** (ATTR_BLK, ATTR_LIN, ATTR_DIV, ATTR_CHR) auf Hintergrund, Fenster und Sprites;
  Farbbereiche, Paletten und Rahmen, die über den VRAM kommen (ATTR_TRN, PAL_TRN, CHR_TRN, PCT_TRN), werden dort
  gelesen, wohin das Bild gescrollt ist. Mehrspieler-Anfragen (MLT_REQ) wechseln die Controller wie beim SGB.
- Paletten und Sprites pro Zeile für DMG- und GBC-Spiele; Sprites verlängern Mode 3; Schreibzugriffe auf
  Hintergrundpaletten während Mode 3 werden wie auf echter Hardware ignoriert (LEGO Racers). Mehrere OAM-DMAs in
  einem Bild zeigen ihre Sprites in Bändern (Moorhuhn 2).

</details>

<details>
<summary><b>Speichern</b></summary>

- **Spielstände überstehen das Ausschalten**: Das Cart-RAM des laufenden Spiels wird direkt in den GBA-SRAM
  geschrieben (bis 8 KB immer, 32 KB bei 64 KB GBA-SRAM). Sonst packt ein Auto-Save den Spielstand, sobald das
  Spiel sein Cart-RAM nach dem Schreiben abschaltet, wie Pokémon nach dem Speichern. Auch ein Spiel, das
  ununterbrochen schreibt (Telefang auf der Karte) oder das Cart-RAM nie abschaltet (Survival Kids), wird gesichert,
  meist innerhalb von 10 Sekunden; Daten, die sich ständig ändern, alle 30 bis 60 Sekunden.
- Alles liegt im GBA-Spielstand: Savestates und das Cart-RAM jedes Spiels, LZO-gepackt und über eine Prüfsumme
  der ersten 16 KB des ROMs und seines Titels im Header gefunden, sodass Spiele, die sich erst weiter hinten
  unterscheiden (Pokémon Gold und Silber), ihre eigenen Spielstände behalten. Die Spielstand-Menüs zeigen jeden
  Eintrag unter dem Namen des Spiels in der Spielauswahl (sonst seinem Titel im Header) und markieren die Einträge
  des laufenden Spiels mit `*`.

  | Cart-RAM des Spiels | 64 KB GBA-SRAM | 32 KB GBA-SRAM |
  |---|---|---|
  | bis 8 KB | direkt geschrieben | direkt geschrieben |
  | 32 KB | direkt geschrieben, wenn Savestates und andere Spielstände in die ersten 32 KB passen | beim Öffnen des Menüs gepackt, und durch den Auto-Save |
  | 64 KB (MBC30) | eigener Modus, siehe unten | nicht unterstützt |

- **Japanisches Pokémon Kristall** (MBC30, 64 KB Cart-RAM) nutzt den 64-KB-GBA-SRAM selbst: nur wenn es das
  einzige Spiel im ROM ist und keine anderen Spielstände im SRAM liegen. Es hat keine Savestates, und
  Einstellungen und die gestellte Uhr gelten nur bis zum Ausschalten.
- **Repro-Module ohne Batterie** (`satoru_batteryless_carts.gba`) legen das SRAM zusätzlich im Flash-ROM des
  Moduls ab und kopieren es beim Einschalten zurück. Geschrieben wird beim Öffnen und Schließen des Menüs (A ja,
  B nein), nach einem Quicksave sowie bei Ruhemodus, Neustart und Beenden, nur wenn sich etwas geändert hat.
  Select+Hoch+B beim Einschalten startet ohne den Spielstand.
- **Spielstände übertragen** zwischen Satoru und normalen Game-Boy-Spielständen (echte Module, EverDrive GB,
  Emulatoren), samt MBC3-Uhr: die Seite *Spielstände* des Satoru-Multi-Patchers, oder

      python3 tools/satorusave.py list   SATORU.sav [GAME.gbc ...]
      python3 tools/satorusave.py export SATORU.sav GAME.gbc GAME.sav
      python3 tools/satorusave.py import SATORU.sav GAME.gbc GAME.sav [--delete-states]

- **EZ-Flash Omega DE**: speichert in FRAM; nach dem Speichern etwa zehn Sekunden warten, bevor ausgeschaltet wird.
  **SuperChis / SuperCard**: SuperFW schreibt den Spielstand mit *Save to SD* oder *Direct-Save* auf die SD-Karte.
- **mGBA** gibt GBA-Spielen 32 KB SRAM. Für 64 KB: Tools -> Game Overrides -> Save type "SRAM 64kB
  (bootlegs only)", oder `[override.SATR]` `savetype=SRAM512` in `~/.config/mgba/config.ini`.

</details>

<details>
<summary><b>Uhren, Mapper und CPU</b></summary>

- **MBC3-Uhr** (Pokémon Gold, Silber, Kristall, Hacks wie Prism): stellbar und anhaltbar, mit den Überträgen echter
  Hardware, 9-Bit-Tageszähler und Überlauf-Bit; läuft auf emulierter Zeit und startet aus der Uhr des
  GBA-Moduls. Was ein Spiel selbst einstellt, wird im Spielstand gespeichert, samt der vergangenen Zeit.
- **Pokémon Gold, Silber, Kristall** und darauf aufbauende Hacks (Crystal Clear, Polished Crystal, Prism) zählen
  zur Uhr eine Startzeit aus ihrem Spielstand dazu. *GBA-Uhr übernehmen* im Uhrmenü rechnet sie ein, das Spiel
  zeigt danach Uhrzeit und Wochentag des GBA (der Tageszähler geht dafür bis zu 6 Tage vor). Im Spiel mit
  geladenem Spielstand ausführen. Prism zeigt ein Datum: Es stimmt ebenfalls, wenn das GBA-Datum nach dem Tag
  liegt, an dem der Spielstand begonnen wurde, und höchstens 511 Tage danach; sonst stimmt nur die Uhrzeit.
- **HuC-3** und **TAMA5** (Tamagotchi 3) mit ihren Uhren.
- **Mapper**: MBC1 (Mode 1, MBC1M), MBC2 mit eingebautem RAM, MBC3, MBC30, MBC5 (auch über 4 MB), HuC-1,
  HuC-3, TAMA5, Sachen-Multicarts (4B-001 bis 4B-009, 8-in-1, 31-in-1; sie starten ihr eigenes Menü), Rocman X
  Gold, Digimon 2/4 (Unl), Li Cheng (Tezhong Budui 2 – Jidi), ROM-only-Köpfe mit Größenangabe (Final Robot).
- **MBC7** (Kirby Tilt 'n' Tumble, Command Master): Neigungssensor und EEPROM. Das Steuerkreuz neigt den Game Boy,
  B gibt einen Stoß, mit gehaltenem R bekommt das Spiel das Steuerkreuz (Command Master: umgekehrt).
- **MBC6** (Net de Get): zwei ROM- und zwei RAM-Fenster; sein Flash liest sich leer.
- **CPU und Timing**: HALT-Bug, EI;DI, Interrupt-Dispatch auf IE, illegale Opcodes halten die CPU an, Register wie
  nach dem Boot-ROM des GBC; Timer-Interrupt zur nächsten Zeile, DIV läuft innerhalb der Zeile weiter; HBlank-STAT-
  Interrupt im HBlank der Zeile (Statusleiste von Rayman 2), keiner, solange LY=LYC die Leitung hoch hält; HBlank-DMA mit den Bänken von seinem Start.
- **Warteschleifen**, die LY, STAT, HRAM, das Joypad oder ein laufendes HDMA abfragen, Verzögerungsschleifen in jeder
  ROM-Bank, Wartezeiten, die ihre Durchläufe im RAM zählen, Endlosschleifen, die nur ein RAM-Byte umrühren, und viele
  spielspezifische Wartestellen beenden die Zeile sofort, statt Befehl für Befehl zu laufen. Folgen von
  Hintergrund-Palettenschreibzugriffen (Hi-Colour-Bilder) werden auf einmal erledigt.
- **Ton** über die eigenen Game-Boy-Tonkanäle des GBA, abgetastet mit 262 kHz.

</details>

## Kompatibilität

**Spiele**: Tempo und Bild von Satoru werden an der ganzen Game-Boy- und Game-Boy-Color-Sammlung getestet, parallel
zu mGBAs Game-Boy-Kern. Die Ergebnisse für jedes Spiel, im Normalbild und im Vollbild, stehen auf der Webseite:
**[satoru-emu.org/de/games](https://satoru-emu.org/de/games/)**.

**Test-ROMs** ([c-sp/game-boy-test-roms](https://github.com/c-sp/game-boy-test-roms) v7.0, ohne Bildschirm in
mGBA): **213/916** mit v1.1. Blargg cpu_instrs und halt_bug bestehen; die meisten übrigen Tests brauchen taktgenaues
Timing innerhalb einer Zeile, das Satoru zugunsten der Geschwindigkeit weglässt.


<details>
<summary>Ergebnisse je Sammlung</summary>

| Sammlung | bestanden |
|---|--:|
| Blargg | 2/9 |
| Mooneye | 48/112 |
| Mooneye (wilbertpol) | 17/116 |
| GBMicrotest | 138/513 |
| SameSuite | 4/78 |
| AGE | 1/47 |
| Mealybug | 1/35 |
| acid2 | 0/2 |
| MBC3 tester | 1/1 |
| rtc3test | 1/3 |

</details>

### Bekannte Probleme

<details>
<summary><b>Alle bekannten Fehler von v1.26 XMas (auch die nach der Fertigstellung gefundenen)</b></summary>

„Neu“ heißt: in v1.20 nicht vorhanden.

- *States*: In seltenen Fällen bleibt ein Game-Boy-Spiel nach dem Laden eines States stehen, zum Beispiel Bubsy II, Legend of Prince Valiant (Europa), WWF Superstars 2, The Jungle Book (USA), Spirou (USA), Game & Watch Gallery 2 (Japan), Mogu Mogu Gombo (Japan) und Nokia 3310 (5 von 270 Spielen in einem Test, wie in v1.20). Der State selbst ist nicht beschädigt, eine Korrektur ist für die nächste Version geplant. Bis dahin bitte zusätzlich im Spiel speichern, wo es das anbietet.
- *Speichern*:
  - Mit 32-KB-Karten und Pokémon Rot, Grün und Blau (Japan), Pokémon Grün (USA) und Polished Crystal: erst ausschalten, wenn die Speichermeldung verschwunden ist.
  - Chou Gals!, Game Boy Wars 3 und Mobile Golf: Im Spiel gespeicherte Stände bleiben nicht erhalten, und auch Savestates helfen nicht. Das Satoru-Menü zu öffnen macht sie sogar rückgängig. Eine Korrektur ist für v1.30 geplant. GB Harobots und Bouken! Dondoko-tou (Japan): es nach dem ersten Start einmal öffnen, denn das Einrichten ihres Speichers bemerkt Autosave nicht.
  - Ist *Autosave* aus, werden andere Spiele als Pokémon nur beim Öffnen des Satoru-Menüs gesichert.
  - Pokémon Kristall (Japan) allein auf einer leeren 64-KB-Karte hat keine States, und Satoru sagt das nicht.
  - Vor der Rückkehr zu v1.20 mit einer fast vollen Karte zuerst Platz schaffen. Beim Update von v1.1 oder älter können zwei Schwesterspiele wie Pokémon Gold und Silber ihre Stände vertauscht haben: beide prüfen, bevor du ein neues Spiel beginnst.
- *Satoru-Rahmen*: Ist er eingeschaltet, zeigen einige Game-Boy-Color-Spiele im normalen Bild falsche Farben, und bei wenigen ist ein Menü oder eine Anzeige nicht lesbar, zum Beispiel in Tom and Jerry, Razor Freestyle Scooter und Dejiko no Mahjong Party (wie in v1.20). Den Rahmen ausschalten, das ist die Voreinstellung, oder das Vollbild verwenden.
- *Normales Bild*:
  - Einzelne falsche Farben in Spielen mit eigenem Rahmen: Tetris DX, Madden NFL 2000, Chase H.Q. - Secret Police, Dear Daniel no Sweet Adventure, Hello Kitty no Sweet Adventure, J.League Big Wave Soccer.
  - Figuren vor statt hinter einem Fenster: Tetris DX, Pac-Man, Ms. Pac-Man, Sky Ace, Street Rider, World Ice Hockey (Japan), Croc (ModRetro), Warau Inu no Bouken. In George Foreman's KO Boxing steht dein Boxer hinter dem Gegner.
  - Gold and Glory - The Road to El Dorado (Europa): Die Figur ist beim Landen ein einzelnes Bild lang zerstückelt. Marie no Atelier GB: Die Oberkante des Textkastens springt.
  - The Wild Thornberrys - Rambler: ein winziges Herz über der Statusleiste (neu).
- *Normales Bild und Vollbild*:
  - Road Rash: Der Rückspiegel hat in der Game-Boy-Color-Fassung falsche Farben; in der Game-Boy-Fassung fehlt das „m“ hinter der Strecke. ECW Hardcore Revolution: Das linke Gesicht hat dunkle Stellen.
  - European Super League: Einzelne Figuren fehlen. Mia Hamm Soccer Shootout: farbige Streifen am Rand des Titelbilds.
  - Super Black Bass Pocket und Nettou Garou 2 (Japan) auf dem Super Game Boy: Beim Start ist der Schirm rund eine Sekunde creme statt weiß (neu).
  - Pokémon Gelb (Europa, Deutschland): Start zu drücken, während Pikachu im Vorspann surft, kann bis zu 15 Sekunden dauern.
  - Boxxle, Double Dragon 3 und Ferrari - Grand Prix Challenge (Japan) laufen mit etwas anderem Takt als auf einem Game Boy.
- *Vollbild*:
  - König der Löwen (Deutschland, Frankreich): bunte Striche über der Statusleiste, seltener als in v1.20. Godzilla - The Series - Monster Wars: eine gelbe Linie durch ein Bein, häufiger als in v1.20.
  - Mit fester Bildrate 60 laufen einige Spiele bis zu 12 % langsamer als in v1.20 (neu), zum Beispiel The Wild Thornberrys - Rambler, Ren & Stimpy, Chicken Run, Pocket Bomberman, Jeff Gordon XS Racing, Army Men 2, Rocky and Bullwinkle (Game Boy) und Return of the Ninja. Die voreingestellte automatische Bildrate ist nicht betroffen.
  - Wechselt ein Spiel Kacheln und Farben gleichzeitig, kann für einen Augenblick ein zerrissenes Bild zu sehen sein, am seltensten mit der automatischen Bildrate. Catz (Europa): beim Seitenwechsel selten ein Bild in den alten Farben.
  - Pac-Panic (Japan): Ein kurzes Stück einer Zeile oben im Spielfeld kann flackern (neu). Moorhuhn 3: Die unterste Zeile ist teilweise schwarz. NASCAR Challenge: Einzelne Zeilen der Statusleiste können verschoben sein.
  - Madden '95: beim Wechsel des Menüs rund 0,3 Sekunden ein halb gezeichnetes Bild (neu). Super Chinese Land 1.2.3 Dash (Japan): Das alte Auswahlbild bleibt bis zu einer Sekunde stehen statt Schwarz (neu).
  - Das Vollbild zeichnet wie ein echter Game Boy höchstens 10 Figuren je Zeile: In Sportspielen können nebeneinander stehende Spieler flackern oder Teile verlieren. Das normale Bild zeigt alle.
- *Ton*: Aufgenommene Klänge können fast stumm sein, je nachdem, in welchem Augenblick das Spiel startet: in Gauntlet II (neu), Ren & Stimpy: Veediots!, Medarot 3 bis 5, Yakouchuu, Cardcaptor Sakura (Japan) und Gensan Quiz. Ein neuer Start hilft. Kirby Tilt 'n' Tumble: Die Stimme klingt zerhackt.
- *Übersetzte Spiele*: Beim Wechsel der Szene kann ein einzelnes falsches Bild aufblitzen. Insgesamt etwas seltener als ohne Übersetzung, in einigen Spielen aber häufiger (neu).

</details>

- **Karte voll**: Ist die Karte voll und wählst du mehrmals *Ohne Sichern weiter*, fragt Satoru nicht mehr bei jedem
  Speichern nach. Öffne dann das Satoru-Menü und schaffe Platz: Dein letzter Stand wird sofort gesichert.
- **Beim Speichern ausgegangen**: Starte die Karte zuerst noch einmal mit der neuen Version, sie bringt die Spielstände in
  Ordnung. Danach kannst du auch wieder v1.20 benutzen.
- **Game Boy Camera**: Die Kamera-ROMs starten, Fotos aufnehmen und behalten geht aber nicht (128 KB Cart-RAM,
  und der GBA hat keine Kamera).
- **Sachen 4 in 1 / 8 in 1** im Vollbild: Die Uhrziffern in der Statusleiste können 1–2 Bilder zu spät erscheinen.
- **Offene Fehler** aus dem Sammlungstest: Uchuu Senkan Yamato (zerwürfelte Kacheln in der Cockpit-Szene),
  Mary-Kate & Ashley Pocket Planner (eine Störzeile in einem
  Hi-Colour-Foto im Vollbild).
- **Einstellungen**: Ein Spiel, das kaputt oder langsam aussieht, hat oft nur eine Einstellung abseits des Standards.
  Prüfen: *Vollbild, Bilder/s* (Auto), *VSync* (AN), *Doppeltempo* (Voll),
  *LCD-Zeilen-Hack* (AUS) und *EWRAM* (Normal; Schnell stürzt auf GB Micro und DS ab).
- **Echte Hardware**: Noch ist nicht alles auf allen Konsolen und Modulen getestet. Tritt ein Fehler auf,
  melde ihn bitte in einem [GitHub-Issue](https://github.com/Excalica/Satoru/issues).

## Bauen

<details>
<summary>Build-Varianten, Sammlungen und Tests anzeigen</summary>

devkitPro mit den GBA-Werkzeugen installieren (devkitARM; unter Windows die devkitPro-MSYS2-Shell), dann `make`: Es
erzeugt `satoru.gba` und `satoru.elf` (mit Debug-Symbolen).

| Befehl | Ausgabe | Unterschied zum Standard-Build |
|---|---|---|
| `make` | `satoru.gba` | |
| `make VARIANT=ezo` | `satoru_ezo.gba` | Uhr angenommen; Einstellungen speichert Neustart, nicht das Schließen des Menüs oder Beenden |
| `make VARIANT=ezode` | `satoru_ezode.gba` | Uhr angenommen; Rumble über das Modul |
| `make VARIANT=everdrive` | `satoru_everdrive.gba` | Uhr angenommen |
| `make VARIANT=everdrive_tilt` | `satoru_everdrive_tilt.gba` | Uhr angenommen; Neigungssensor des EverDrive GBA Pro für die MBC7-Spiele (experimentell) |
| `make VARIANT=rumble` | `satoru_rumble.gba` | Rumble zusätzlich über GPIO-Pin 3 |
| `make VARIANT=batteryless_carts` | `satoru_batteryless_carts.gba` | der Spielstand liegt zusätzlich im Flash-ROM |
| `make VARIANT=superchis` | `satoru_superchis.gba` | *ROM-Zugriff* bleibt immer *Normal* (SuperCard-Speicher ist zu langsam) |

`make game.gbc [OUT=name.gba]` baut ein spielbares ROM, `make game1.gbc game2.gb ...` eine Sammlung mit
Auswahlmenü. Jedes ROM wird auf die Größe aus seinem Header aufgefüllt oder gekürzt (der 512-Byte-Header eines
Kopierers wird erkannt); das Ergebnis muss in 32 MB passen.

Die Dateien des Releases v1.26 XMas lassen sich ohne devkitPro bytegleich bauen: `sh tools/toolchain/build_release.sh out`, siehe
[BUILDING.md](BUILDING.md) (englisch). Der Translator des Multi-Patchers nimmt nur diese Dateien an.

Jeder Build hat den Header-Titel `SATORU` und den Spielcode `SATR`. `make GAMECODE=XXXX` setzt einen anderen Code;
Flashmodule und Emulatoren können den Speichertyp danach wählen, also einen eigenen Code erst auf den eigenen Modulen testen.

**Testen**: `tools/gbtest` führt Satoru ohne Bildschirm in libmgba aus: Test-ROMs (`runtests.py`), echte Spiele gegen
mGBAs Game-Boy-Kern (`gametests.py`), Spielstände, Uhren und Stack-Reserve. Details in
[tools/gbtest/README.md](tools/gbtest/README.md) und [AGENTS.md](AGENTS.md).

</details>

## Credits und Lizenz

Satoru baut auf MiGoomba (Michele Primavera) auf, einem Fork von Jagoomba Color (Jaga), das ein Fork von Goomba
Color (Dwedit) ist, hervorgegangen aus Goomba (FluBBa). Der Emulatorkern (CPU, Speicher, Grafik, Ton, GBC- und
SGB-Unterstützung, Menü, Savestates) stammt aus Goomba und Goomba Color. Die folgenden Funktionen stammen aus den
Projekten dazwischen; sie wurden nicht für Satoru geschrieben:

<details>
<summary><b>Was aus MiGoomba, Jagoomba Color und von Lesserkuma stammt</b></summary>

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
- **Aus Lesserkumas Goomba-Color-Fork:** Flash-Erkennung und -Schreiben für
  Repro-Module ohne Batterie (`make VARIANT=batteryless_carts`).

Außerdem von Anfang an in Satoru: Auto-Save, die vollständige MBC3-Uhr (stellbar und anhaltbar), DIV zählt
innerhalb der Zeile weiter und ein Schreiben auf DIV startet den Timer-Takt neu, SGB-Farbbereiche,
GBC-LCD-Farben, das gestreckte Bild, der Speichermodus für das japanische Pokémon Kristall und der
EverDrive-Build. Alles Weitere kam in Satoru hinzu.

</details>

**Lizenz.** Der Code von Goomba, Goomba Color, Jagoomba Color und MiGoomba hat keine Lizenz: Alle Rechte daran
bleiben bei seinen Urhebern (FluBBa, Dwedit, Jaga und die Mitwirkenden an Jagoomba Color, Michele Primavera). Satoru
lizenziert diesen Code nicht, und die GPL gilt nicht für ihn, ebenso wenig für den Flash-Code aus Lesserkumas
Goomba-Color-Fork. Excalicas eigene Änderungen: Copyright (C) 2026 Excalica, freie Software
unter der GNU General Public License Version 2 oder (nach deiner Wahl) jeder späteren Version (GPL-2.0-or-later), OHNE
JEDE GEWÄHRLEISTUNG; siehe [LICENSE](LICENSE) (englischer Originaltext, der allein verbindlich ist). miniLZO steht
unter der GPL (`src/minilzo.107/COPYING`). Die eingebaute Cheat-Tabelle (`src/cheatdb.bin`) ist aus den Cheat-Listen der
libretro-database erstellt und steht wie diese unter [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/),
nicht unter der GPL. Die übrigen Fremdbestandteile behalten ihre eigenen Lizenzen.

Arbeitsmittel: Claude Code

<details>
<summary><b>Basierend auf der Arbeit von</b></summary>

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
- **libretro-database und ihre Mitwirkenden** – die Cheat-Listen hinter den eingebauten Cheats: mit `tools/cheatdb.py`
  für den Game Boy Advance umgewandelt, Namen gekürzt, Doppeltes und nicht funktionierende Codes weggelassen
  ([CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)): https://github.com/libretro/libretro-database
- **Nintendo Power** (Zeitschrift, Hefte #62-#83) – die ursprünglichen SGB-Palettenempfehlungen
- **gbdev** – Pan Docs, Referenz für die Farbtabelle des Game Boy Color (nur Nintendo-Spiele):
  https://gbdev.io/pandocs/
- **Markus F.X.J. Oberhumer** – miniLZO, Kompression der Spielstände (GPL, siehe `src/minilzo.107/COPYING`):
  http://www.oberhumer.com/opensource/lzo/
- **c-sp** – Sammlung der Game-Boy-Test-ROMs: https://github.com/c-sp/game-boy-test-roms
- **aaaaaa123456789** – rtc3test (MBC3-Uhr-Test): https://github.com/aaaaaa123456789/rtc3test
- **pret** – Disassemblies von Pokémon Gold/Silber/Kristall, Referenz für das Uhr-Verhalten:
  https://github.com/pret/pokecrystal

</details>

## Besonderer Dank

Ein besonderer Dank für die Mitwirkung im Hintergrund geht an ein geliebtes Team: **Eric**, **Xaver**, **Cori**, **Angos**, **Leon**, **Isabella** und **Chantal**.

<p align="center">
  <a href="https://buymeacoffee.com/excalica" target="_blank"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me A Coffee" width="180"></a>
</p>

<sub>Satoru wird mit Unterstützung von KI-Werkzeugen unter Leitung und Prüfung des Entwicklers entwickelt – siehe [KI-Nutzung](AI_USAGE.md#deutsch).</sub>
