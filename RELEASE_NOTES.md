# Satoru – Release Notes

**English** · [Deutsch](#deutsch) · [Español](#español) · [Français](#français) · [Italiano](#italiano)

---

## English

### v0.11-alpha (2026-11-26)

**Fixed**
- **Rayman 2 – The Great Escape:** the status bar was missing at the start of a level, and after losing a life the whole screen was garbled. The game splits the screen with an HBlank interrupt at the last visible line; Satoru delivered that interrupt a frame late, after the VBlank interrupt. It now comes first, as on hardware. Rayman 2 now matches the reference emulator (mGBA) at every checkpoint we tested.

**New**
- **SuperChis / SuperCard build** (`satoru_v0.11-alpha_superchis.gba`) for carts running SuperFW. **Test build:** for now it is the same as the standard build (clock detected, game code GMBC). It has not been tested on the cart yet, so feedback is very welcome. In SuperFW, use *Save to SD* in the in-game menu or *Direct-Save* so that your save reaches the SD card.

**Other**
- The menu shows the new version number (v0.11-alpha).

No changes in the test ROMs (916); speed is unchanged (+0.07%, within noise).

**Downloads**

| File | For |
|---|---|
| `satoru_v0.11-alpha.gba` | all flash carts |
| `satoru_v0.11-alpha_everdrive.gba` | EverDrive GBA (game code RTCX) |
| `satoru_v0.11-alpha_everdrive_SATR.gba` | EverDrive GBA with game code SATR – test build |
| `satoru_v0.11-alpha_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.11-alpha_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.11-alpha_superchis.gba` | SuperChis / SuperCard (SuperFW) – test build |
| `satoru_v0.11-alpha_rumble.gba` | carts with rumble on GPIO pin 3 |

**Known issues**
- Demanding double-speed GBC games can run slightly below full speed (Rayman 2: about 94%).
- The menu font has no accents or umlauts, so the translations are written without them.
- For the safest saving, use a cart with 64 KB of SRAM. With 32 KB, wait a few seconds after saving in Pokémon before switching off.
- This is an alpha version. Please back up important saves.

### v0.1-alpha

First alpha. It added direct saving without the menu, auto-save, the full MBC3 clock, the Japanese Pokémon Crystal save mode, SGB colour areas, GBC LCD colours, stretched mode, the new menu with 5 languages, and builds for EverDrive, EZ-Flash and rumble carts.

---

## Deutsch

### v0.11-alpha (26.11.2026)

**Behoben**
- **Rayman 2 – The Great Escape:** Am Levelanfang fehlte die Statusleiste, und nach dem Verlust eines Lebens war das ganze Bild zerstört. Das Spiel teilt das Bild mit einem HBlank-Interrupt in der letzten sichtbaren Zeile; Satoru hat diesen Interrupt einen Frame zu spät ausgelöst, nach dem VBlank-Interrupt. Jetzt kommt er zuerst, wie auf echter Hardware. Rayman 2 stimmt jetzt an allen getesteten Prüfpunkten mit dem Referenz-Emulator (mGBA) überein.

**Neu**
- **Build für SuperChis / SuperCard** (`satoru_v0.11-alpha_superchis.gba`) für Module mit SuperFW. **Testbuild:** vorerst identisch mit dem Standard-Build (Uhr wird erkannt, Spielcode GMBC). Auf dem Modul ist er noch nicht getestet, Rückmeldungen sind sehr willkommen. In SuperFW *Save to SD* im Ingame-Menü oder *Direct-Save* verwenden, damit der Spielstand auf die SD-Karte kommt.

**Sonstiges**
- Das Menü zeigt die neue Versionsnummer (v0.11-alpha).

Keine Änderung bei den Test-ROMs (916), Geschwindigkeit unverändert (+0,07 %, im Rauschen).

**Downloads**

| Datei | Für |
|---|---|
| `satoru_v0.11-alpha.gba` | alle Flashmodule |
| `satoru_v0.11-alpha_everdrive.gba` | EverDrive GBA (Spielcode RTCX) |
| `satoru_v0.11-alpha_everdrive_SATR.gba` | EverDrive GBA mit Spielcode SATR – Testbuild |
| `satoru_v0.11-alpha_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.11-alpha_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.11-alpha_superchis.gba` | SuperChis / SuperCard (SuperFW) – Testbuild |
| `satoru_v0.11-alpha_rumble.gba` | Module mit Rumble über GPIO-Pin 3 |

**Bekannte Einschränkungen**
- Anspruchsvolle GBC-Spiele mit doppeltem CPU-Takt laufen teils etwas unter voller Geschwindigkeit (Rayman 2: etwa 94 %).
- Die Menüschrift hat keine Umlaute und Akzente, daher sind die Übersetzungen ohne sie geschrieben.
- Für größtmögliche Datensicherheit ein Modul mit 64 KB SRAM verwenden. Bei 32 KB nach dem Speichern in Pokémon einige Sekunden warten, bevor ausgeschaltet wird.
- Alpha-Version: Bitte wichtige Spielstände sichern.

### v0.1-alpha

Erste Alpha: Speichern ohne Menü, Auto-Save, vollständige MBC3-Uhr, Speichermodus für das japanische Pokémon Kristall, SGB-Farbbereiche, GBC-LCD-Farben, Vollbild, neues Menü mit 5 Sprachen sowie Builds für EverDrive, EZ-Flash und Rumble-Module.

---

## Español

### v0.11-alpha (26/11/2026)

**Corregido**
- **Rayman 2 – The Great Escape:** al empezar un nivel faltaba la barra de estado y, al perder una vida, toda la pantalla salía corrupta. El juego divide la pantalla con una interrupción HBlank en la última línea visible; Satoru la lanzaba un fotograma tarde, después de la interrupción VBlank. Ahora llega primero, como en el hardware real. Rayman 2 coincide ahora con el emulador de referencia (mGBA) en todos los puntos que probamos.

**Nuevo**
- **Versión para SuperChis / SuperCard** (`satoru_v0.11-alpha_superchis.gba`) para cartuchos con SuperFW. **Versión de prueba:** por ahora es igual que la versión estándar (reloj detectado, código de juego GMBC). Aún no se ha probado en el cartucho, así que agradecemos mucho los comentarios. En SuperFW, usa *Save to SD* en el menú del juego o *Direct-Save* para que la partida llegue a la tarjeta SD.

**Otros**
- El menú muestra el nuevo número de versión (v0.11-alpha).

Sin cambios en las ROMs de prueba (916); la velocidad no cambia (+0,07 %, dentro del margen de ruido).

**Descargas**

| Archivo | Para |
|---|---|
| `satoru_v0.11-alpha.gba` | todos los flashcarts |
| `satoru_v0.11-alpha_everdrive.gba` | EverDrive GBA (código de juego RTCX) |
| `satoru_v0.11-alpha_everdrive_SATR.gba` | EverDrive GBA con código SATR – versión de prueba |
| `satoru_v0.11-alpha_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.11-alpha_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.11-alpha_superchis.gba` | SuperChis / SuperCard (SuperFW) – versión de prueba |
| `satoru_v0.11-alpha_rumble.gba` | cartuchos con vibración por el pin GPIO 3 |

**Problemas conocidos**
- Algunos juegos de GBC exigentes a doble velocidad pueden ir algo por debajo de la velocidad completa (Rayman 2: alrededor del 94 %).
- La fuente del menú no tiene tildes ni eñes, así que las traducciones se escriben sin ellas.
- Para guardar con la máxima seguridad, usa un cartucho con 64 KB de SRAM. Con 32 KB, espera unos segundos tras guardar en Pokémon antes de apagar.
- Es una versión alpha. Haz copia de seguridad de tus partidas importantes.

### v0.1-alpha

Primera alpha: guardado directo sin el menú, autoguardado, reloj MBC3 completo, modo de guardado para Pokémon Cristal japonés, áreas de color SGB, colores de la pantalla LCD de GBC, modo estirado, el nuevo menú con 5 idiomas y versiones para EverDrive, EZ-Flash y cartuchos con vibración.

---

## Français

### v0.11-alpha (26/11/2026)

**Corrigé**
- **Rayman 2 – The Great Escape :** la barre d'état manquait au début d'un niveau et, après la perte d'une vie, tout l'écran était corrompu. Le jeu divise l'écran avec une interruption HBlank sur la dernière ligne visible ; Satoru la déclenchait avec une image de retard, après l'interruption VBlank. Elle arrive maintenant en premier, comme sur le matériel. Rayman 2 correspond maintenant à l'émulateur de référence (mGBA) à chaque point de contrôle testé.

**Nouveau**
- **Version SuperChis / SuperCard** (`satoru_v0.11-alpha_superchis.gba`) pour les cartouches sous SuperFW. **Version de test :** pour l'instant identique à la version standard (horloge détectée, code de jeu GMBC). Elle n'a pas encore été testée sur la cartouche ; vos retours sont les bienvenus. Dans SuperFW, utilisez *Save to SD* dans le menu en jeu ou *Direct-Save* pour que la sauvegarde arrive sur la carte SD.

**Divers**
- Le menu affiche le nouveau numéro de version (v0.11-alpha).

Aucun changement sur les ROMs de test (916) ; vitesse inchangée (+0,07 %, dans le bruit de mesure).

**Téléchargements**

| Fichier | Pour |
|---|---|
| `satoru_v0.11-alpha.gba` | tous les linkers |
| `satoru_v0.11-alpha_everdrive.gba` | EverDrive GBA (code de jeu RTCX) |
| `satoru_v0.11-alpha_everdrive_SATR.gba` | EverDrive GBA avec le code SATR – version de test |
| `satoru_v0.11-alpha_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.11-alpha_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.11-alpha_superchis.gba` | SuperChis / SuperCard (SuperFW) – version de test |
| `satoru_v0.11-alpha_rumble.gba` | cartouches avec vibration sur la broche GPIO 3 |

**Problèmes connus**
- Certains jeux GBC exigeants en double vitesse peuvent tourner légèrement sous la vitesse normale (Rayman 2 : environ 94 %).
- La police du menu n'a pas d'accents, les traductions sont donc écrites sans.
- Pour une sauvegarde la plus sûre, utilisez une cartouche avec 64 Ko de SRAM. Avec 32 Ko, attendez quelques secondes après avoir sauvegardé dans Pokémon avant d'éteindre.
- Version alpha : sauvegardez vos parties importantes.

### v0.1-alpha

Première alpha : sauvegarde directe sans le menu, sauvegarde automatique, horloge MBC3 complète, mode de sauvegarde pour Pokémon Cristal japonais, zones de couleur SGB, couleurs de l'écran LCD de la GBC, mode étiré, nouveau menu en 5 langues et versions pour EverDrive, EZ-Flash et cartouches à vibration.

---

## Italiano

### v0.11-alpha (26/11/2026)

**Corretto**
- **Rayman 2 – The Great Escape:** all'inizio di un livello mancava la barra di stato e, dopo aver perso una vita, l'intero schermo appariva corrotto. Il gioco divide lo schermo con un interrupt HBlank sull'ultima riga visibile; Satoru lo generava con un fotogramma di ritardo, dopo l'interrupt VBlank. Ora arriva per primo, come sull'hardware reale. Rayman 2 ora coincide con l'emulatore di riferimento (mGBA) in tutti i punti di controllo testati.

**Novità**
- **Versione per SuperChis / SuperCard** (`satoru_v0.11-alpha_superchis.gba`) per le cartucce con SuperFW. **Versione di prova:** per ora è uguale alla versione standard (orologio rilevato, codice di gioco GMBC). Non è ancora stata provata sulla cartuccia, quindi i vostri commenti sono molto graditi. In SuperFW usate *Save to SD* nel menu di gioco oppure *Direct-Save*, così il salvataggio arriva sulla scheda SD.

**Altro**
- Il menu mostra il nuovo numero di versione (v0.11-alpha).

Nessuna modifica nelle ROM di test (916); velocità invariata (+0,07 %, entro il rumore di misura).

**Download**

| File | Per |
|---|---|
| `satoru_v0.11-alpha.gba` | tutte le flashcart |
| `satoru_v0.11-alpha_everdrive.gba` | EverDrive GBA (codice di gioco RTCX) |
| `satoru_v0.11-alpha_everdrive_SATR.gba` | EverDrive GBA con codice SATR – versione di prova |
| `satoru_v0.11-alpha_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.11-alpha_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.11-alpha_superchis.gba` | SuperChis / SuperCard (SuperFW) – versione di prova |
| `satoru_v0.11-alpha_rumble.gba` | cartucce con vibrazione sul pin GPIO 3 |

**Problemi noti**
- Alcuni giochi GBC impegnativi a doppia velocità possono girare leggermente sotto la velocità piena (Rayman 2: circa il 94 %).
- Il font del menu non ha accenti, quindi le traduzioni sono scritte senza.
- Per salvare nel modo più sicuro, usate una cartuccia con 64 KB di SRAM. Con 32 KB, dopo aver salvato in Pokémon aspettate qualche secondo prima di spegnere.
- Versione alpha: fate una copia dei salvataggi importanti.

### v0.1-alpha

Prima alpha: salvataggio diretto senza il menu, salvataggio automatico, orologio MBC3 completo, modalità di salvataggio per Pokémon Cristallo giapponese, aree di colore SGB, colori dello schermo LCD del GBC, modalità allungata, nuovo menu in 5 lingue e versioni per EverDrive, EZ-Flash e cartucce con vibrazione.
