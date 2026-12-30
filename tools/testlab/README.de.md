# testlab: die Werkzeuge der großen Testläufe

**Deutsch** | [English](README.md)

Ergänzt `tools/gbtest`: ganze Sammlungen Bild für Bild prüfen, Tempo messen und Fassungen vergleichen. Kommentare und Ausgaben sind meist deutsch. Spiele, Spielstände, Bilder und BIOS-Dateien sind nicht dabei.

## Einrichten

    tools/gbtest/build.sh                                  # libmgba bauen
    export GBTEST=$PWD/tools/gbtest DEVKITARM=...          # für arm-none-eabi-nm
    export ROMS=SPIELE LISTE=$PWD/romliste.tsv PLAENE=$PWD/tools/testlab/dreiphasen/plaene.json.gz
    python3 tools/testlab/romliste.py $ROMS $LISTE         # eigene Spiele über SHA-1 den Nummern zuordnen
    sh tools/testlab/bildtest/hl/bau.sh; sh tools/testlab/vollbild/hl/bau.sh

Python 3 mit numpy und Pillow. Aufruf und Ausgabe stehen oben in jeder Datei.

## Ordner

| Ordner | Aufgabe |
|---|---|
| `bildtest` | jedes Bild gegen die Bildeinheit von mGBA: falsche Farben, fehlende Sprites, Risse ([Beschreibung](bildtest/README.de.md)) |
| `dreiphasen` | Intro, im Spiel, später im Spiel: Tempo, Hänger, Bilder; dazu Wege ins Spiel und Pausenprüfung ([Beschreibung](dreiphasen/README.de.md)) |
| `vollbild` | halbe Bilder, fehlende Figuren, Blinken und Gleichmäßigkeit im Vollbild ([Beschreibung](vollbild/README.de.md)) |
| `fassungen` | zwei Stände in allen acht Fassungen: Bild, Ton, Tempo, Absturz. Erwartet neben den Skripten `alt/`, `neu/` und `liste.tsv` (= `$LISTE` ohne Kopfzeile) |
