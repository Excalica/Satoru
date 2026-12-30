# Satoru als Plugin auf der EZ-Flash Omega und Omega DE

[English](EZ-Flash_Plugin.md) · **Deutsch**

## Worum geht es?

Mit dem Kernel **SimpleLight** startest du `.gb`- und `.gbc`-Spiele direkt aus dem Menü der Karte. Satoru läuft dabei im Hintergrund als Plugin. Bei Spielen mit 4 MB, zum Beispiel Shantae, konnte der Bildschirm bisher weiß bleiben. Mit den beiden Plugin-Dateien laufen die meisten dieser Spiele.

## Brauchst du diese Dateien?

- **Ja**, wenn du Spiele als `.gb` oder `.gbc` direkt im Menü von SimpleLight startest.
- **Nein**, wenn du fertige `.gba`-Dateien aus dem Satoru-Multi-Patcher spielst. Dafür nimmst du weiter die normalen Dateien.
- **Nein**, wenn du den offiziellen Kernel von EZ-Flash benutzt. Er lädt keine Plugins von der SD-Karte.

Ob du SimpleLight hast, steht auf der Hilfe-Seite im Menü der Karte: „Simple v… by Atapi/Sterophonick“ (Omega) oder „SimpleDE v… by Atapi/Sterophonick“ (Omega DE).

## Welche Datei?

| Karte | Datei |
|---|---|
| EZ-Flash Omega | `satoru_v2.0a_ezo_plugin.gba` |
| EZ-Flash Omega Definitive Edition | `satoru_v2.0a_ezode_plugin.gba` |

## Einrichten (einmalig)

1. Schalte die Konsole aus und stecke die SD-Karte in den PC.
2. **Sichere zuerst den Ordner `/SYSTEM/SAVER` auf dem PC.** Darin liegen deine Spielstände. Hattest du bisher ein anderes Plugin, gibt es dort schon `SPIEL.esv`-Dateien, und Satoru öffnet genau diese.
3. Öffne auf der SD-Karte den Ordner `/SYSTEM/PLUG`. Fehlt er, lege ihn an.
4. Liegen dort schon `gb.gba`, `gbc.gba`, `gb.bin` oder `gbc.bin`, sichere sie auf dem PC. Lösche danach `gb.bin` und `gbc.bin` von der SD-Karte, denn der Kernel nimmt sie vor den `.gba`-Dateien.
5. Kopiere die passende Satoru-Datei zweimal in den Ordner und benenne die Kopien um:
   - `gbc.gba` für `.gbc`-Spiele
   - `gb.gba` für `.gb`-Spiele
6. Stecke die SD-Karte zurück in das Modul.

Fehlt eine der beiden Dateien, startet der Kernel für diese Spiele seinen eingebauten Emulator.

## Spielen

1. Wähle im Menü der Karte ein `.gb`- oder `.gbc`-Spiel aus und drücke A. Es startet sofort.
2. L+R öffnet das Menü von Satoru.

## Statt des Spiels erscheint eine Meldung

> This game was damaged by the menu of your flash cart when it loaded the game. Make a .gba file of it with the Satoru-Multi-Patcher and start that one instead.

Der Kernel hat beim Laden einen Teil des Spiels im Speicher des Moduls überschrieben. Deine Spieldatei auf der SD-Karte ist in Ordnung.

- **Am besten:** Mach mit dem Satoru-Multi-Patcher eine `.gba` aus dem Spiel. Nimm dafür die normale Datei, `satoru_v2.0a_ezo.gba` (Omega) oder `satoru_v2.0a_ezode.gba` (Omega DE), nicht die Plugin-Datei.
- **Mit A** startest du das Spiel trotzdem. Es kann laufen, aber auch später hängen oder falsche Bilder zeigen. Speichere so nichts Wichtiges.

Die Meldung kommt zum Beispiel bei Harry Potter and the Sorcerer's Stone, Rayman und Yu-Gi-Oh! Dark Duel Stories.

## Spielstände

- Beide liegen im Ordner `/SYSTEM/SAVER`: `SPIEL.esv` vom Plugin, `SPIEL.sav` von der fertigen `.gba`. Sie sind getrennt.
- **Omega DE:** Schalte die Konsole nach dem Spielen aus und wieder ein. Der Kernel fragt „Copy game save?“. **Drücke A**, erst dann liegt der Stand auf der SD-Karte. Mit B wird er nicht geschrieben, und die Frage kommt nicht noch einmal. Ist in den Einstellungen des Kernels „Auto save“ an, schreibt er ohne Frage.
- **Stand übernehmen:** Kopiere `SPIEL.sav` und nenne die Kopie `SPIEL.esv`, oder umgekehrt. Der Name muss genau so lauten wie die Spieldatei, ohne Endung. Behalte immer das Original. Auf der Omega DE beantworte vorher die Frage „Copy game save?“ mit A und schalte erst dann aus. Sonst schreibt der Kernel beim nächsten Einschalten den alten Stand darüber.
- **Ausnahme Pokémon Kristall (Japan):** Starte es nur als `.gba`. Kopiere seinen Stand nicht nach `.esv`, das Plugin überschreibt ihn sofort.

## Wenn es nicht klappt

- **Immer noch weiß?** Sieh nach, ob in `/SYSTEM/PLUG` noch eine `gb.bin` oder `gbc.bin` liegt.
- **Name richtig?** Windows blendet Endungen aus, aus `gbc.gba` wird dann leicht `gbc.gba.gba`.
- **Richtige Datei?** Beide Plugin-Dateien sind genau 917.596 Bytes groß. Die normalen Dateien sind etwas kleiner.
- **Spieldatei vollständig?** Ein Spiel mit 4 MB hat 4.194.304 Bytes. Ist sie gekürzt, kann der Kernel Satoru selbst beschädigen, und dann kommt auch keine Meldung.
- **Hilft nichts,** nimm eine `.gba` aus dem Satoru-Multi-Patcher.

Bitte [melde uns](https://github.com/Excalica/Satoru/issues), ob es bei dir klappt. Nenne dabei die Karte, die Kernel-Fassung von der Hilfe-Seite und das Spiel.

## Zurück zum alten Plugin

Lösche `gb.gba` und `gbc.gba` aus `/SYSTEM/PLUG` und kopiere deine gesicherten Dateien zurück. Spiele auch deine gesicherten Spielstände zurück, denn das alte Plugin kann die Stände von Satoru vielleicht nicht lesen.
