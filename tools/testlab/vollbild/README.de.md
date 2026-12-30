# Vollbild-Zählung

Zählt im Vollbild gezeichnete und zerrissene Bilder, fehlende Figuren und fehlende Blinkhälften, je Spiel und Bau. Enthält keine Spiele und keine Bilder.

## Einrichten
    export GBTEST=.../Satoru/tools/gbtest        # dort muss build.sh gelaufen sein
    sh hl/bau.sh                                 # baut hl/build/gbaharness
    export BAUTEN=ORDNER                         # darin NAME.gba und NAME.elf je Bau
    export ROMS=SPIELE LISTE=romliste.tsv PLAENE=../dreiphasen/plaene.json.gz
Gebraucht werden Python 3 mit numpy und arm-none-eabi-nm (DEVKITARM setzen, falls nötig).

## Laufen lassen
    FIG=1 python3 halb.py ERGEBNIS_H ohne,mit 1563 2954 ...
    python3 figb.py ERGEBNIS_F ohne,mit 1563 2954 ...
Fertige Nummern in der Ergebnisdatei werden übersprungen. `TV=3` drückt alle Tasten drei GB-Bilder später (Tastenlage), dann bitte eine eigene Ergebnisdatei. `AUTO=0` feste Rate 60. `G2=3000` Ende in GB-Bildern (sonst 5000). `KERNE=4`.

## Ausgabe (Spalten mit Tabulator)
**halb.py:** Nummer, je Bau „alle halb sichtbar“, Name, Stellen.
- alle: Bildwechsel. halb: ein Teil der Zeilen ist schon neu, der Rest kommt erst im nächsten Bild. sichtbar: Wechsel, vor denen das GBA-Bild davor keinen Wechsel hatte.
- alle minus sichtbar ist die Zahl der Bilder, die nur ein GBA-Bild lang stehen (Gleichmäßigkeit).
- Vorsicht: Kommt ein ganzes Bild ein GBA-Bild später und das nächste direkt danach, zählt „sichtbar“ zu wenig und „halb“ manchmal zu viel. Im Zweifel ansehen.

**figb.py:** Nummer, Typ, je Bau „Bilder vergleichbar Figurenbilder Felder längste@GB längste1@GB anders längste@GB“, Name, Stellen, `BLINK Bau:fehlt/geprüft@GB-Bilder`.
- Figurenbilder: Bilder mit mindestens drei fehlenden 8x8-Feldern. BLINK: Fenster von 32 GB-Bildern, in denen das Spiel im Zweiertakt blinkt; „fehlt“ heißt, gezeichnet wurde nur eine Sorte Bilder.
- Zeichnet ein Bau beide Hälften zusammen in ein Bild (Schritt 105), bleibt BLINK hoch, obwohl alles zu sehen ist. Dort bitte die Bilder ansehen.

## Regel für Schlüsse
Eine Tastenlage beweist nichts. Acht Lagen (0 1 2 3 4 5 7 9) summieren; bei stark schwankenden Spielen erst ab etwa 100 halbfertigen oder 125 Figurenbildern Unterschied etwas schließen, sonst nur, wenn alle Lagen in dieselbe Richtung zeigen.
