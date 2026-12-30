# Drei-Phasen-Test: Definition

Vorgabe (1.12.2026): „Spiel wird gestartet Vergleich mit mgba Referenz, 1200frames, dann weiter bis ins Spiel, dort nochmal 1200frames. 5000frames später im Spiel erneuter Test auf 1200frames. Somit haben wir pro Rom 3 testzyklen. Intro, ingame a und ingame b.“ Der Test ersetzt den 20k-Test.

## Ablauf je ROM

Alle Angaben in Game-Boy-Bildern der Referenz.

| Abschnitt | Bilder | Tasten |
|---|---|---|
| **Intro** (Zyklus 1) | 0 bis 1.200 | keine |
| Weg ins Spiel | 1.200 bis 4.200 | Start und A im Wechsel, alle 30 Bilder |
| **Ingame A** (Zyklus 2) | 4.200 bis 5.400 | Spielmuster: A, Richtung, B, A + Richtung, alle 120 Bilder |
| weiter im Spiel | 5.400 bis 10.400 (5.000 Bilder) | Spielmuster |
| **Ingame B** (Zyklus 3) | 10.400 bis 11.600 | Spielmuster |

Das Spiel läuft viermal mit demselben Tastenplan: in der Referenz (mGBA, `gbref`), in Satoru im Normalbild als Suchlauf, und je einmal ungestört im Normalbild und im Vollbild.

- **Gleichschritt:** Vor jedem Tastendruck sucht der Suchlauf in Satoru das Bild, dessen Arbeitsspeicher (WRAM und HRAM, ohne den Bereich um den Stapelzeiger) dem der Referenz bei diesem Tastendruck gleicht, und drückt dort. So bleiben beide im selben Spielzustand, auch wenn Satoru ein paar Bilder früher oder später dran ist. Der Versatz beim Start wird vor dem Intro bestimmt.
- **Prüfbilder:** In jedem Zyklus alle 100 Bilder (36 je Spiel), alle aus dem Suchlauf. Das Vollbild-Prüfbild stammt aus demselben Spielzustand wie das Normalbild: am Prüfpunkt wird auf Vollbild umgeschaltet, das Bild genommen und der Zustand zurückgeholt. Bewertet wird der Anteil abweichender Bildpunkte, nachdem die Farben einander zugeordnet sind (Satoru wandelt Farben um). Weil beide Seiten denselben Augenblick bis zu drei Bilder versetzt zeigen, wird gegen mehrere aufeinanderfolgende Bilder der Gegenseite verglichen und die beste Übereinstimmung genommen. Ein Prüfbild gilt ab 10 % als abweichend.
- **Tempo:** Game-Boy-Bilder je GBA-Bild in jedem Zyklus, in Prozent (100 % = Echtzeit), für Normal und Vollbild getrennt, gemessen in den beiden ungestörten Läufen. Gemessen wird im GBA-Kern von mGBA; das ist eine Näherung an echte Hardware.
- **Hänger:** Der Bildzähler des Spiels kommt in 3.000 GBA-Bildern um weniger als 30 Bilder voran.

## Auswertung

1. **Tabelle** (`data/tabelle.md`, `data/Satoru_Dreiphasentest.html`): Tempo je Zyklus, Fehler, Bewertung. Bewertung nach dem langsamsten Zyklus: sehr gut ≥ 98 %, gut ≥ 92 %, spielbar ≥ 80 %, eingeschränkt ≥ 60 %, kaum spielbar < 60 %, nicht spielbar = hängt. Ein abgebrochener Lauf (Werkzeug oder Referenz versagt) bleibt ohne Bewertung und steht im Fehlerprotokoll.
2. **Fehlerprotokoll** (`data/fehler.md`), als To-do-Liste in fünf Gruppen:
   1. Hänger, Abstürze, abgebrochene Läufe. Dazu zählen: der Bildzähler steht; das Bild bleibt leer, während die Referenz ein Bild zeigt (mindestens 3 Prüfbilder eines Zyklus); Absturzverdacht (Stapelzeiger an mindestens der Hälfte der Prüfpunkte eines Zyklus außerhalb des RAM und die Bilder weichen ab).
   2. Bildfehler bei gleichem Spielzustand: mindestens 2 Prüfbilder eines Zyklus weichen ab, obwohl der Arbeitsspeicher bei den Tastendrücken davor und danach dem der Referenz genau gleicht (Verdacht auf Darstellungsfehler).
   3. Vollbild weicht vom Normalbild ab: Vergleich der beiden Satoru-Bilder desselben Augenblicks, unabhängig von der Referenz.
   4. Ablauf weicht von der Referenz ab: Prüfbilder weichen ab und der Arbeitsspeicher auch. Das kann ein Emulationsfehler sein, ist aber oft nur Zufall im Spiel (siehe unten). Sortiert nach dem Zyklus der ersten Abweichung, Intro zuerst.
   5. Hinweise: einzelne abweichende Bilder, Stapelzeiger außerhalb des RAM.
3. **Tempo-Auffälligkeiten** (`data/auffaellig.md`): Normal unter 95 % oder Vollbild unter 90 % in mindestens einem Zyklus, je Modus eine Liste, sortiert nach der Abweichung des langsamsten Zyklus von 100 %.

## Festlegungen, die noch nicht abgestimmt sind

- „Bis ins Spiel“ ist eine feste Strecke von 3.000 Bildern mit Start und A. Spiele, die danach noch im Menü stehen, bekommen in `plans.json` eine längere Strecke oder einen eigenen Tastenplan.
- Bewertung nach dem langsamsten der drei Zyklen (beim 20k-Test: Mittel über den ganzen Lauf).
- Schwellen: Prüfbild abweichend ab 10 % der Bildpunkte; ein Eintrag im Fehlerprotokoll ab 2 abweichenden Prüfbildern in einem Zyklus.

## Bekannte Messeffekte (keine Fehler)

- Der ungestörte Vollbild-Lauf kann einen etwas anderen Verlauf nehmen als der Normal-Lauf, weil ein Tastendruck das Spiel dort ein Bild früher oder später erreicht (Kirby's Dream Land: ab Ingame B). Tempo und Hänger im Vollbild gelten dann für diesen Verlauf.
- Die Referenz zeigt nach dem Einschalten des LCD noch ein Bild lang das alte Bild: Weiß/Schwarz-Unterschiede an Übergängen.
- Einzelne Prüfbilder an Überblendungen, wenn beide ein Bild auseinander liegen.
- Spiele, deren Zufallszahl vom genauen Zeitablauf abhängt (Zeitgeber, oder ein Zähler, der in der Warteschleife weiterläuft), laufen auseinander, ohne dass im Spiel etwas falsch ist. Beispiel Kirby's Dream Land: die Bytes $D036 bis $D038 weichen von Anfang an ab, später Gegner und Punktestand. Gruppe 4 prüfen, bevor es ein Fehler heißt.
- Hi-Colour-Spiele (Farbwechsel in jeder Zeile): kleine Abweichungen im Bild; im Vollbild sehr niedriges Tempo (Fish Files: etwa 37 %).
- Stapelzeiger außerhalb des RAM ist bei Spielen normal, die Tabellen mit POP lesen.
