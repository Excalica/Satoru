<p align="center">
  <img src="docs/satoru_logo.png" alt="Satoru" width="92">
</p>
<h1 align="center">Satoru</h1>
<p align="center">
  <b>Emulatore di Game Boy e Game Boy Color per Game Boy Advance</b><br>
  Versione 1.26 XMas Edition · gira su hardware reale da qualsiasi flashcart
</p>
<p align="center">
  <a href="https://github.com/Excalica/Satoru/releases/latest"><b>Download</b></a> ·
  <a href="https://satoru-emu.org/it/">Sito web</a> ·
  <a href="https://satoru-emu.org/it/games/">Elenco giochi</a> ·
  <a href="RELEASE_NOTES.md#italiano">Note di rilascio</a> ·
  <a href="https://www.youtube.com/watch?v=dOjiHWQjnL0">Video della XMas Edition (YouTube, 13 min)</a>
</p>
<p align="center">
  <a href="README.md">English</a> · <a href="README.de.md">Deutsch</a> · <a href="README.es.md">Español</a> · <a href="README.fr.md">Français</a> · <b>Italiano</b>
</p>

<p align="center">
  <img src="docs/satoru_xmas.png" alt="Satoru XMas Edition: il saluto e il menu natalizio" width="720"><br>
  🎄 <b>Buon Natale!</b> La prima volta che apri il menu dopo l'accensione, Satoru ti saluta con un albero, la neve e Jingle Bells. 🎄
</p>

> [!CAUTION]
> **Satoru-Multi-Patcher 1.61 è compatibile solo con Satoru v1.26 XMas o successivo.** Non usarlo con versioni precedenti: per v1.20 e precedenti conserva Multi-Patcher 1.51. Il traduttore accetta solo i file dell'emulatore della v1.26 XMas. Come versione il menu mostra solo «Xmas».

> [!CAUTION]
> **EverDrive GBA Pro:** attiva Tilt per Satoru nell'EverDrive solo con il build sperimentale `satoru_v1.26XMas_everdrive_pro_tilt_experimental.gba`. Con ogni altro build danneggerebbe i salvataggi.

> [!CAUTION]
> **Aggiornamento da v1.1 o precedente: fai prima una copia del salvataggio del GBA (.sav).** Da v1.11 Satoru memorizza il salvataggio di ogni gioco con una nuova chiave, così i giochi con gli stessi primi 16 KB (Pokémon Oro/Argento, Rosso/Blu, Medarot Kabuto/Kuwagata …) hanno salvataggi propri. Un salvataggio esistente viene ripreso al primo avvio del suo gioco. Se due di questi giochi condividevano un salvataggio in v1.1 (multi-ROM o Pogoshell), va al gioco il cui titolo vi è registrato; l'altro parte senza salvataggio. Dopo il primo avvio con v1.11 o successiva, v1.1 o precedente non trova più questi salvataggi, quindi non tornare indietro. Per importare o esportare salvataggi usa Satoru-Multi-Patcher 1.4 o successivo (1.3 non trova i salvataggi di v1.11 o successiva).

L'obiettivo è un'alta compatibilità senza rallentare il GBA: ogni modifica viene misurata in tempo di CPU.
Un output perfetto al pixel non è un obiettivo. Satoru si basa su Goomba, Goomba Color, Jagoomba Color e MiGoomba
(vedi [Crediti](#crediti-e-licenza)); la pagina [Famiglia Goomba](https://satoru-emu.org/it/goomba-family/) confronta tutti e cinque.

**Indice:** [Avvio rapido](#avvio-rapido) · [In evidenza](#in-evidenza) · [Comandi e menu](#comandi-e-menu) · [Funzioni](#funzioni-in-dettaglio) · [Compatibilità](#compatibilità) · [Compilazione](#compilazione) · [Crediti e licenza](#crediti-e-licenza)

<p align="center">
  <a href="https://www.youtube.com/watch?v=dOjiHWQjnL0"><img src="docs/satoru_xmas_video.jpg" alt="Il video di Satoru XMas Edition (13 minuti): guardalo su YouTube" width="480"></a>
</p>

## Avvio rapido

1. **Scarica** il build per la tua cartuccia dall'[ultima versione](https://github.com/Excalica/Satoru/releases/latest):

   | File | Per |
   |---|---|
   | `satoru_v1.26XMas.gba` | tutte le flashcart |
   | `satoru_v1.26XMas_everdrive.gba` | EverDrive GBA |
   | `satoru_v1.26XMas_everdrive_pro_tilt_experimental.gba` | EverDrive GBA Pro con il suo sensore di inclinazione per Kirby Tilt 'n' Tumble e Command Master, **sperimentale**: non provato su hardware |
   | `satoru_v1.26XMas_ezo.gba` | EZ-Flash Omega |
   | `satoru_v1.26XMas_ezode.gba` | EZ-Flash Omega Definitive Edition (vibrazione tramite la cartuccia) |
   | `satoru_v1.26XMas_rumble.gba` | cartucce con vibrazione sul pin GPIO 3 |
   | `satoru_v1.26XMas_batteryless_carts.gba` | cartucce repro con SRAM ma senza batteria |
   | `satoru_v1.26XMas_superchis.gba` | SuperChis / SuperCard (SuperFW), build di test |
   | `satoru-multi-patcher_1.61_windows.zip`, `…_linux_x64`, `…_linux_arm64`, `…_macos_arm`, `…_macos_intel` (`.tar.gz`) | Satoru-Multi-Patcher per Windows, Linux e macOS, **solo per v1.26 XMas e successivi** |
   | `Translator_Games.txt` | i 445 giochi con traduzione, con la velocità prima e dopo (in inglese) |

2. **Aggiungi il tuo gioco.** Satoru-Multi-Patcher (Windows, Linux, macOS; tra i download della versione) crea la
   ROM giocabile, anche con più giochi e un menu di selezione con i nomi che scegli. Oppure aggiungi il gioco da te:
   `copy /b satoru.gba + game.gbc game.gba` (Windows) o `cat satoru.gba game.gbc > game.gba`. Solo il Multi-Patcher può aggiungere una [traduzione](docs/Translator_Games.txt) che rende più veloce un gioco.
3. **Gioca.** L+R apre il menu.

<p align="center">
  <img src="docs/multipatcher_build.png" alt="Satoru-Multi-Patcher: crea ROM" width="260">
  <img src="docs/multipatcher_patch.png" alt="Satoru-Multi-Patcher: patch ROM" width="260">
  <img src="docs/multipatcher_saves.png" alt="Satoru-Multi-Patcher: salvataggi" width="260">
</p>

## In evidenza

- **Traduttore** (nuovo): Satoru-Multi-Patcher trasforma in istruzioni per GBA le parti di un gioco eseguite più spesso, a partire dalla tua ROM.
  Sono supportati [445 giochi](docs/Translator_Games.txt); in media passano dal 91 al 97 % a schermo intero e dal 94 al 99 % con l'immagine normale.
- **Schermo intero** in tre formati (240x160, 4:3, 10:9), con doppio buffer, disegnando solo le linee cambiate.
- **Colori automatici** per i giochi Game Boy, scelti per gioco come su un Super Game Boy; tutte le palette SGB,
  le palette dei giochi del GBC e tre personali con un editor.
- **Super Game Boy**: bordi e aree di colore; un bordo Satoru per i giochi che non ne hanno uno.
- **I salvataggi sopravvivono allo spegnimento**: la RAM della cartuccia viene scritta direttamente nella SRAM del GBA;
  salvataggi di stato; i salvataggi passano da e verso altri emulatori e flashcart.
- **Orologi**: orologio MBC3 completo (Pokémon Oro, Argento, Cristallo), HuC-3 e TAMA5, con un menu dell'orologio.
- **Cartucce speciali**: MBC6, giochi a inclinazione MBC7 (Kirby Tilt 'n' Tumble), multicartucce Sachen, vibrazione.
- **Cicli di attesa riconosciuti** e saltati, così molti giochi girano a piena velocità sul GBA.
- **Più giochi in una ROM** con menu di selezione; Satoru-Multi-Patcher dà a ogni gioco il nome che vuoi.
- **Menu** a tessere, cinque lingue (English, Deutsch, Español, Français, Italiano) e undici design.
- **Trucchi**: una tessera del menu con trucchi pronti per 1.430 versioni di giochi (codici GameShark e Game Genie, integrati);
  Satoru riconosce il gioco da solo e ricorda per ogni gioco che cosa è attivato.

## Comandi e menu

| Tasti in gioco | |
|---|---|
| L+R | apre il menu (B lo chiude); L+Select al suo posto se scelto nel menu *Tasti* |
| R+Select / R+Start | salvataggio rapido / caricamento rapido: disattivati finché non li attivi nel menu *Salva* / *Carica* (ultima riga) |
| R+Destra / R+Sinistra | modalità schermo successiva / precedente (Normale, Intera, Intera 4:3, Intera 10:9) |

Finché è premuto solo L o solo R, il gioco non vede Select e Start; finché è premuto R, nemmeno Sinistra e Destra. Nei giochi a inclinazione (Kirby Tilt 'n' Tumble, Command Master) e con l'autofire «con R» non ci sono tasti per la modalità schermo: lì R è del gioco. La velocità (normale, senza limite di
fotogrammi, rallentatore) si cambia con *VSync* nel menu Opzioni.

Il menu principale è fatto di due pagine di tessere: Sinistra/Destra e Su/Giù si spostano, A apre una tessera. Negli
elenchi dietro di esse, A o Destra portano un'impostazione al valore successivo, Sinistra a quello precedente. Le
impostazioni vengono conservate nel salvataggio. Il font del menu non ha dieresi né accenti, quindi vengono omessi.

<details>
<summary><b>Tutte le voci del menu</b> (tessere, Schermo, Opzioni, Rapido)</summary>

<p align="center">
  <img src="docs/satoru_display.png" alt="Menu Schermo di Satoru in inglese e tedesco" width="640">
</p>

| Tessera | Funzione |
|---|---|
| Salva, Carica | salvataggi di stato (più d'uno per gioco, nel salvataggio GBA) |
| Schermo | immagine, colori e palette, vedi sotto |
| Colori | l'elenco delle palette, aperto direttamente |
| Tasti | fuoco automatico per A e B (sempre o solo tenendo premuto R), scambiare A e B; i tasti che aprono il menu (L+R o L+Select) |
| Opzioni | altre impostazioni, vedi sotto |
| Rapido | hack di velocità, vedi sotto |
| Lingua | English, Deutsch, Espanol, Francais, Italiano |
| Modo GB | su quale Game Boy gira un gioco, vedi sotto |
| SRAM | i salvataggi nel salvataggio GBA; Select ne cancella uno |
| Trucchi | codici GameShark e Game Genie pronti per il gioco in corso, fino a 16 insieme, ricordati per ogni gioco; i giochi tradotti non ne hanno |
| Orario | solo giochi con orologio (MBC3, HuC-3, TAMA5): modificarlo campo per campo, prendere l'orologio della cartuccia GBA, +1 ora/giorno/settimana, azzerare; nulla arriva al gioco prima di *Salva*; *Usa orologio GBA: SI / NO* |
| Sospeso | modalità riposo del GBA; Start+Select lo risveglia (non sulle console con schermo IPS o modifica LED: i tasti potrebbero non risvegliarle) |
| Reset | riavvia il gioco (con più giochi: torna alla scelta) |
| Esci | torna al menu della flashcart sulle cartucce che lo supportano, altrimenti Satoru riparte |
| Crediti | le persone e i progetti su cui si basa Satoru |

| Schermo | Funzione |
|---|---|
| Tavolozza | per i giochi Game Boy: automatica, o scelta a mano e conservata per gioco; Sinistra/Destra cambiano pagina; *Personale 1-3* sono tue (A le modifica: sfondo, sprite 1, sprite 2, quattro colori ciascuno) |
| Gamma | luminosità dei colori |
| Colori GBC: GBA / LCD GBC | vivaci, o come li mostra lo schermo del GBC. Nei giochi che cambiano i colori di sfondo all'interno dell'immagine (Lucky Luke, immagini hi-colour) LCD GBC cambia solo gli sprite: è voluto, convertire i colori di ogni riga costerebbe troppo tempo del GBA |
| Immagine: Normale / Intera / Intera 4:3 / Intera 10:9 | 160x144, 240x160, 213x160 o 177x160 |
| Intera, fps: Auto / 60 / 30 / 20 / 15 | ogni quanto lo schermo intero disegna un fotogramma; Auto: uno ogni 2, uno ogni 4 quando il gioco è in ritardo |
| Intera, pal./riga: SI / NO | palette che cambiano da una linea all'altra, anche a schermo intero (immagini ad alto colore) |
| Tavolozza SGB n.: 0-3 | solo giochi SGB: 1-3 mettono la palette SGB 1-3 al posto della palette 0 |
| Bordo Satoru: SI / NO | un bordo con il logo Satoru per i giochi senza bordo SGB (schermo normale), nei colori del design del menu |
| Design | i colori del menu: Satoru, Berry, Indigo, Glacier, Arctic, Lime, Sunset, Onyx, Gold, Classic, Christmas (con la neve) |

| Opzioni | Funzione |
|---|---|
| VSync: SI / NO / RALLENTA | attendere l'immagine del GBA, girare senza freno o al rallentatore |
| Contatore FPS | fotogrammi al secondo sullo schermo |
| Sospensione auto: 5min / 10min / 30min / NO | riposo dopo quel tempo senza input (predefinito NO; lascialo su NO con schermo IPS o modifica LED) |
| Carica stato auto | caricare l'ultimo salvataggio di stato all'avvio del gioco |
| Bordo SGB auto | mostrare il bordo Super Game Boy del gioco |
| Salvataggio auto: SI / NO | *NO*: i giochi il cui salvataggio non viene scritto direttamente vengono salvati solo aprendo il menu, senza la breve pausa nel gioco; i giochi Pokémon vengono salvati subito comunque |

| Modo GB | Funzione |
|---|---|
| Modo: Gameboy Classic / Gameboy Color / Super Game Boy | *Gameboy Classic*: ogni gioco gira come un Game Boy semplice; i giochi che girano anche sul Game Boy originale usano allora il loro codice monocromatico e sono spesso nettamente più veloci, i giochi solo per Color mostrano un avviso o niente. *Gameboy Color* (predefinito) e *Super Game Boy* scelgono per i giochi che supportano entrambi. Dal prossimo avvio del gioco (*Reset*). La riga *Ordine* sotto mostra che cosa riceve un gioco: *GBC > SGB > GB* significa Color se il gioco lo supporta, altrimenti Super Game Boy, altrimenti Game Boy semplice |
| Identifica come GBA: Si / No | dire ai giochi GBC che girano su un GBA (alcuni aggiungono funzioni o schiariscono i colori). *Si* dall'inizio su un GBA, *No* su un DS. Ai giochi che si bloccano su un GBA (Pocket Music, Chee-Chai Alien) non viene mai detto |

| Rapido | Funzione |
|---|---|
| Doppia velocita: Piena / Meta | *Meta*: i giochi GBC a doppia velocità ricevono solo metà del tempo di CPU (meno tempo GBA, il gioco può rallentare) |
| Hack righe LCD: NO / Basso / Medio / Alto | un ciclo che interroga LY termina subito la linea; le letture di STAT fanno avanzare il tempo. Meno esatto; impostato per gioco a ogni avvio, non salvato |
| EWRAM (no Micro/DS): Normale / Veloce | RAM di lavoro del GBA con 1 ciclo di attesa invece di 2 (qualche % più veloce); si blocca su GB Micro, DS e DS Lite; non viene salvato |
| Accesso ROM: Normale / Veloce | cicli di attesa più veloci per la cartuccia (2-10 % più veloce); *Veloce* fin dall'avvio sulle cartucce che superano un test di lettura; non viene salvato |

<p align="center">
  <img src="docs/satoru_designs.png" alt="I dieci design del menu di Satoru" width="800">
</p>

<p align="center">
  <img src="docs/satoru_languages.png" alt="Menu di Satoru in inglese, tedesco, spagnolo, francese e italiano" width="720">
</p>

</details>

## Funzioni in dettaglio

<details>
<summary><b>Schermo</b></summary>

- **Schermo intero** (*Intera*, *Intera 4:3*, *Intera 10:9*) viene disegnato via software in una bitmap, con doppio buffer
  (niente tearing); solo le linee cambiate vengono ridisegnate. Velocità per gioco:
  [satoru-emu.org/it/games](https://satoru-emu.org/it/games/).
- **Colori automatici per i giochi Game Boy**, come su un vero Super Game Boy: la palette propria del SGB per il gioco
  (26 titoli, riconosciuti dal titolo nell'intestazione, quindi tutte le versioni e regioni), altrimenti quella consigliata
  da Nintendo Power (21 titoli), altrimenti la palette Game Boy Color del gioco (solo giochi Nintendo, come su un GBC),
  altrimenti la palette standard 1-A del SGB. I giochi con colori SGB propri li inviano da soli. Una palette
  scelta a mano sostituisce quella automatica e viene conservata per gli ultimi 8 giochi.
- **Aree di colore del Super Game Boy** (ATTR_BLK, ATTR_LIN, ATTR_DIV, ATTR_CHR) su sfondo, finestra e sprite;
  aree di colore, palette e bordi inviati tramite la VRAM (ATTR_TRN, PAL_TRN, CHR_TRN, PCT_TRN) vengono letti dove
  l'immagine è scorsa. Le richieste multigiocatore (MLT_REQ) cambiano controller come sul SGB.
- Palette e sprite per linea per i giochi DMG e GBC; gli sprite allungano il modo 3; le scritture nelle palette di
  sfondo durante il modo 3 vengono ignorate, come sull'hardware (LEGO Racers). Più DMA di OAM nello stesso fotogramma
  mostrano i loro sprite a fasce (Moorhuhn 2).

</details>

<details>
<summary><b>Salvataggio</b></summary>

- **I salvataggi sopravvivono allo spegnimento**: la RAM della cartuccia del gioco in esecuzione viene scritta
  direttamente nella SRAM del GBA (sempre fino a 8 KB, 32 KB con 64 KB di SRAM GBA). Altrimenti un salvataggio automatico
  comprime il salvataggio non appena il gioco disattiva la RAM della cartuccia dopo averci scritto, come fa Pokémon dopo aver salvato.
  Anche un gioco che scrive di continuo (Telefang sulla mappa) o non la disattiva mai (Survival Kids) viene salvato,
  di solito entro 10 secondi; i dati che cambiano sempre, ogni 30-60 secondi.
- Tutto viene tenuto nel salvataggio GBA: salvataggi di stato e la RAM della cartuccia di ogni gioco, compressi con LZO e
  riconosciuti tramite un checksum dei primi 16 KB della ROM e del suo titolo nell'header, così i giochi che differiscono
  solo più avanti (Pokémon Oro e Argento) mantengono i propri salvataggi. I menu dei salvataggi mostrano ogni voce
  con il nome del gioco nella lista dei giochi (altrimenti il suo titolo nell'header) e segnano con `*` quelle del
  gioco in corso.

  | RAM della cartuccia del gioco | SRAM GBA da 64 KB | SRAM GBA da 32 KB |
  |---|---|---|
  | fino a 8 KB | scritta direttamente | scritta direttamente |
  | 32 KB | scritta direttamente, se i salvataggi di stato e gli altri salvataggi stanno nei primi 32 KB | compressa all'apertura del menu e dal salvataggio automatico |
  | 64 KB (MBC30) | modalità propria, vedi sotto | non supportato |

- **Pokémon Cristallo giapponese** (MBC30, 64 KB di RAM della cartuccia) usa la SRAM GBA da 64 KB stessa: solo se è
  l'unico gioco nella ROM e nella SRAM non ci sono altri salvataggi. Non ha salvataggi di stato, e le impostazioni e
  l'orologio impostato durano solo fino allo spegnimento.
- **Le cartucce repro senza batteria** (`satoru_batteryless_carts.gba`) tengono la SRAM anche nella flash ROM della
  cartuccia e la ricopiano all'accensione. La scrittura avviene all'apertura o alla chiusura del menu (A sì, B no), dopo
  un salvataggio rapido e con Sospendi, Riavvia ed Esci, solo se qualcosa è cambiato. Select+Su+B all'accensione parte
  senza il salvataggio.
- **Trasferire i salvataggi** tra Satoru e normali salvataggi Game Boy (cartucce reali, EverDrive GB, emulatori),
  con l'orologio MBC3: la pagina *Saves* di Satoru-Multi-Patcher, oppure

      python3 tools/satorusave.py list   SATORU.sav [GAME.gbc ...]
      python3 tools/satorusave.py export SATORU.sav GAME.gbc GAME.sav
      python3 tools/satorusave.py import SATORU.sav GAME.gbc GAME.sav [--delete-states]

- **EZ-Flash Omega DE**: salva in FRAM; aspetta circa dieci secondi dopo aver salvato prima di spegnere.
  **SuperChis / SuperCard**: SuperFW scrive il salvataggio sulla scheda SD con *Save to SD* o *Direct-Save*.
- **mGBA** dà ai giochi GBA 32 KB di SRAM. Per 64 KB: Tools -> Game Overrides -> tipo di salvataggio "SRAM 64kB
  (bootlegs only)", oppure `[override.SATR]` `savetype=SRAM512` in `~/.config/mgba/config.ini`.

</details>

<details>
<summary><b>Orologi, mapper e CPU</b></summary>

- **Orologio MBC3** (Pokémon Oro, Argento, Cristallo, hack come Prism): si può impostare e fermare, con i riporti
  dell'hardware reale, contatore dei giorni a 9 bit e bit di overflow; funziona sul tempo emulato e parte dall'orologio
  della cartuccia GBA. Quello che un gioco imposta da sé viene conservato nel salvataggio, più il tempo trascorso.
- **Pokémon Oro, Argento, Cristallo** e gli hack basati su di essi (Crystal Clear, Polished Crystal, Prism)
  sommano all'orologio un'ora di partenza tenuta nel salvataggio. *Usa l'orologio GBA* nel menu dell'orologio ne
  tiene conto: il gioco mostra poi l'ora e il giorno della settimana del GBA (il contatore dei giorni avanza
  fino a 6 giorni). Usalo nel gioco, con il salvataggio caricato. Prism mostra una data: segue anch'essa se la
  data del GBA è successiva al giorno in cui la partita è iniziata e al massimo 511 giorni dopo; altrimenti è
  giusta solo l'ora.
- **HuC-3** e **TAMA5** (Tamagotchi 3) con i loro orologi.
- **Mapper**: MBC1 (modo 1, MBC1M), MBC2 con RAM integrata, MBC3, MBC30, MBC5 (anche oltre 4 MB), HuC-1,
  HuC-3, TAMA5, multicartucce Sachen (da 4B-001 a 4B-009, 8-in-1, 31-in-1; avviano il proprio menu), Rocman X
  Gold, Digimon 2/4 (Unl), Li Cheng (Tezhong Budui 2 – Jidi), intestazioni ROM-only con dimensione (Final Robot).
- **MBC7** (Kirby Tilt 'n' Tumble, Command Master): accelerometro ed EEPROM. La croce direzionale inclina il Game Boy,
  B dà un colpo, tenendo premuto R il gioco riceve la croce (Command Master: il contrario).
- **MBC6** (Net de Get): due finestre ROM e due RAM; la sua flash risulta vuota.
- **CPU e temporizzazione**: bug di HALT, EI;DI, gestione degli interrupt secondo IE, gli opcode illegali bloccano la CPU,
  registri come dopo la ROM di avvio del GBC; interrupt del timer alla linea successiva, DIV continua a contare
  all'interno della linea; interrupt STAT di HBlank nell'HBlank della linea (barra di stato di Rayman 2), nessuno finché LY=LYC tiene alto il segnale; DMA in HBlank
  con i banchi del suo avvio.
- **Cicli di attesa** che interrogano LY, STAT, HRAM, il joypad o un HDMA in corso, cicli di ritardo in ogni banco
  della ROM, attese che contano i loro passaggi in RAM, cicli senza fine che rimescolano solo un byte di RAM e molte
  attese specifiche dei singoli giochi terminano subito la linea invece di girare istruzione per istruzione. Le
  sequenze di scritture della palette di sfondo (immagini hi-colour) sono fatte in una volta.
- **Suono** tramite i canali sonori Game Boy propri del GBA, campionati a 262 kHz.

</details>

## Compatibilità

**Giochi**: velocità e immagine di Satoru vengono testate sull'intera raccolta Game Boy e Game Boy Color, accanto
al core Game Boy di mGBA. I risultati per ogni gioco, a schermo normale e intero, sono sul sito web:
**[satoru-emu.org/it/games](https://satoru-emu.org/it/games/)**.

**ROM di test** ([c-sp/game-boy-test-roms](https://github.com/c-sp/game-boy-test-roms) v7.0, senza interfaccia in
mGBA): **213/916** con v1.1. Blargg cpu_instrs e halt_bug vengono superati; la maggior parte degli altri test richiede
una temporizzazione esatta al ciclo all'interno di una linea, che Satoru tralascia a favore della velocità.


<details>
<summary>Risultati per raccolta</summary>

| Raccolta | superati |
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

### Problemi noti

<details>
<summary><b>Tutti i difetti noti della v1.26 XMas (anche quelli trovati dopo la sua fine)</b></summary>

«Nuovo» vuol dire: non presente in v1.20.

- *Stati*: in rari casi un gioco Game Boy si blocca dopo il caricamento di uno stato, per esempio Bubsy II, Legend of Prince Valiant (Europa), WWF Superstars 2, The Jungle Book (USA), Spirou (USA), Game & Watch Gallery 2 (Giappone), Mogu Mogu Gombo (Giappone) e Nokia 3310 (5 giochi su 270 in un test, come in v1.20). Lo stato in sé non è danneggiato; la correzione è prevista per la prossima versione. Fino ad allora salva anche dentro il gioco, dove è possibile.
- *Salvataggio*:
  - Con cartucce da 32 KB e Pokémon Rosso, Verde e Blu (Giappone), Pokémon Verde (USA) e Polished Crystal: spegni solo quando il messaggio di salvataggio è scomparso.
  - Chou Gals!, Game Boy Wars 3 e Mobile Golf: i salvataggi fatti dentro questi giochi non vengono conservati, e nemmeno i salvataggi di stato aiutano. Aprire il menu di Satoru addirittura li annulla. La correzione è prevista per la v1.30. GB Harobots e Bouken! Dondoko-tou (Giappone): aprilo una volta dopo il primo avvio, perché il salvataggio automatico non si accorge che preparano la loro memoria.
  - Con *Salvataggio auto* spento, i giochi diversi da Pokémon vengono salvati solo aprendo il menu di Satoru.
  - Pokémon Cristallo (Giappone) da solo su una cartuccia vuota da 64 KB non ha stati, e Satoru non lo dice.
  - Prima di tornare a v1.20 con una cartuccia quasi piena, libera spazio. Aggiornando da v1.1 o precedente, due giochi gemelli come Pokémon Oro e Argento possono avere i salvataggi scambiati: controllali entrambi prima di iniziare una nuova partita.
- *Bordo di Satoru*: se è attivo, alcuni giochi Game Boy Color mostrano colori sbagliati con l'immagine normale, e in pochi casi un menu o un indicatore non si legge, per esempio in Tom and Jerry, Razor Freestyle Scooter e Dejiko no Mahjong Party (come in v1.20). Spegni il bordo, che è l'impostazione predefinita, o usa lo schermo intero.
- *Immagine normale*:
  - Singoli colori sbagliati nei giochi con un bordo proprio: Tetris DX, Madden NFL 2000, Chase H.Q. - Secret Police, Dear Daniel no Sweet Adventure, Hello Kitty no Sweet Adventure, J.League Big Wave Soccer.
  - Sprite davanti a una finestra invece che dietro: Tetris DX, Pac-Man, Ms. Pac-Man, Sky Ace, Street Rider, World Ice Hockey (Giappone), Croc (ModRetro), Warau Inu no Bouken. In George Foreman's KO Boxing il tuo pugile sta dietro l'avversario.
  - Gold and Glory - The Road to El Dorado (Europa): la figura è a pezzi per un solo fotogramma quando atterra. Marie no Atelier GB: il bordo superiore del riquadro di testo salta.
  - The Wild Thornberrys - Rambler: un minuscolo cuore sopra la barra di stato (nuovo).
- *Immagine normale e schermo intero*:
  - Road Rash: lo specchietto ha colori sbagliati nella versione Game Boy Color; nella versione Game Boy manca la «m» dopo la distanza. ECW Hardcore Revolution: il volto a sinistra ha macchie scure.
  - European Super League: mancano singoli sprite. Mia Hamm Soccer Shootout: strisce colorate sul bordo dell'immagine del titolo.
  - Super Black Bass Pocket e Nettou Garou 2 (Giappone) su Super Game Boy: all'avvio lo schermo è color crema invece che bianco per circa un secondo (nuovo).
  - Pokémon Giallo (Europa, Germania): premere Start mentre Pikachu fa surf nell'introduzione può richiedere fino a 15 secondi.
  - Boxxle, Double Dragon 3 e Ferrari - Grand Prix Challenge (Giappone) girano con un ritmo leggermente diverso da quello di un Game Boy.
- *Schermo intero*:
  - Il Re Leone (Germania, Francia): trattini colorati sopra la barra di stato, meno spesso che in v1.20. Godzilla - The Series - Monster Wars: una linea gialla attraverso una gamba, più spesso che in v1.20.
  - Con la frequenza fissa a 60 alcuni giochi sono fino al 12 % più lenti che in v1.20 (nuovo), per esempio The Wild Thornberrys - Rambler, Ren & Stimpy, Chicken Run, Pocket Bomberman, Jeff Gordon XS Racing, Army Men 2, Rocky and Bullwinkle (Game Boy) e Return of the Ninja. La frequenza automatica, quella predefinita, non è interessata.
  - Quando un gioco cambia insieme tile e colori, per un istante si può vedere un'immagine spezzata; più di rado con la frequenza automatica. Catz (Europa): al cambio di pagina, raramente un fotogramma con i colori vecchi.
  - Pac-Panic (Giappone): un breve pezzo di una riga in alto nel campo può sfarfallare (nuovo). Moorhuhn 3: la riga più bassa è in parte nera. NASCAR Challenge: singole righe della barra di stato possono essere spostate.
  - Madden '95: un'immagine disegnata a metà per circa 0,3 secondi al cambio di menu (nuovo). Super Chinese Land 1.2.3 Dash (Giappone): la vecchia immagine di selezione resta fino a un secondo al posto del nero (nuovo).
  - Lo schermo intero disegna al massimo 10 sprite per riga, come un vero Game Boy: nei giochi sportivi i giocatori uno accanto all'altro possono sfarfallare o perdere parti. L'immagine normale li mostra tutti.
- *Suono*: i suoni registrati possono essere quasi muti, a seconda dell'istante in cui il gioco parte, in Gauntlet II (nuovo), Ren & Stimpy: Veediots!, Medarot da 3 a 5, Yakouchuu, Cardcaptor Sakura (Giappone) e Gensan Quiz. Riavviare il gioco aiuta. Kirby Tilt 'n' Tumble: la voce suona spezzettata.
- *Giochi tradotti*: al cambio di scena può comparire un'immagine sbagliata per un solo fotogramma. Nel complesso è un po' più raro che senza traduzione, ma in alcuni giochi è più frequente (nuovo).

</details>

- **Memoria piena**: se scegli più volte *Continua senza salvare*, Satoru non chiede più a ogni salvataggio. Apri allora il
  menu di Satoru e libera spazio: il tuo ultimo salvataggio viene conservato subito.
- **Spento durante un salvataggio**: avvia prima la cartuccia ancora una volta con questa versione, che rimette in ordine i
  salvataggi. Dopo si può usare di nuovo anche la v1.20.
- **Game Boy Camera**: le ROM della fotocamera si avviano, ma scattare e conservare foto non funziona (128 KB di RAM
  della cartuccia, e il GBA non ha una fotocamera).
- **Sachen 4 in 1 / 8 in 1** a schermo intero: le cifre dell'orologio nella barra di stato possono apparire con 1–2 fotogrammi di ritardo.
- **Difetti aperti** del test della collezione: Uchuu Senkan Yamato (tile rimescolati nella scena della cabina), Mary-Kate & Ashley Pocket Planner (una riga di disturbo in una
  foto hi-colour a schermo intero).
- **Impostazioni**: un gioco che sembra rotto o lento spesso ha solo un'impostazione diversa da quella predefinita.
  Controlla *Intera, fps* (Auto), *VSync* (SI), *Doppia velocita* (Piena), *Hack righe
  LCD* (NO) ed *EWRAM* (Normale; Veloce si blocca su GB Micro e DS).
- **Hardware reale**: non tutto è stato ancora provato su tutte le console e cartucce. Se compare un errore,
  segnalalo in una [issue di GitHub](https://github.com/Excalica/Satoru/issues).

## Compilazione

<details>
<summary>Mostra le varianti di build, le raccolte e i test</summary>

Installa devkitPro con gli strumenti GBA (devkitARM; su Windows la shell MSYS2 di devkitPro), poi `make`:
produce `satoru.gba` e `satoru.elf` (con i simboli di debug).

| Comando | Output | Differenza dal build standard |
|---|---|---|
| `make` | `satoru.gba` | |
| `make VARIANT=ezo` | `satoru_ezo.gba` | orologio presunto; le impostazioni vengono salvate da Riavvia, non alla chiusura del menu né con Esci |
| `make VARIANT=ezode` | `satoru_ezode.gba` | orologio presunto; vibrazione tramite la cartuccia |
| `make VARIANT=everdrive` | `satoru_everdrive.gba` | orologio presunto |
| `make VARIANT=everdrive_tilt` | `satoru_everdrive_tilt.gba` | orologio presunto; sensore di inclinazione dell'EverDrive GBA Pro per i giochi MBC7 (sperimentale) |
| `make VARIANT=rumble` | `satoru_rumble.gba` | vibrazione anche sul pin GPIO 3 |
| `make VARIANT=batteryless_carts` | `satoru_batteryless_carts.gba` | il salvataggio è tenuto anche nella flash ROM |
| `make VARIANT=superchis` | `satoru_superchis.gba` | *Accesso ROM* resta sempre su *Normale* (la memoria della SuperCard è troppo lenta) |

`make game.gbc [OUT=name.gba]` crea una ROM giocabile, `make game1.gbc game2.gb ...` una raccolta con un
menu di selezione. Ogni ROM viene riempita o tagliata alla dimensione indicata nella sua intestazione (l'intestazione
di 512 byte di un copiatore viene riconosciuta); il risultato deve stare in 32 MB.

I file della v1.26 XMas si possono compilare identici byte per byte senza devkitPro: `sh tools/toolchain/build_release.sh out`, vedi
[BUILDING.md](BUILDING.md) (in inglese). Il traduttore del Multi-Patcher accetta solo quei file.

Ogni build ha il titolo d'intestazione `SATORU` e il codice gioco `SATR`. `make GAMECODE=XXXX` imposta un altro codice;
flashcart ed emulatori possono scegliere il tipo di salvataggio in base a esso, quindi prova prima il tuo codice sulle tue cartucce.

**Test**: `tools/gbtest` esegue Satoru senza interfaccia in libmgba: ROM di test (`runtests.py`), giochi reali confrontati
con il core Game Boy di mGBA (`gametests.py`), salvataggi, orologi e margine dello stack. Dettagli in
[tools/gbtest/README.md](tools/gbtest/README.md) e [AGENTS.md](AGENTS.md).

</details>

## Crediti e licenza

Satoru si basa su MiGoomba (Michele Primavera), un fork di Jagoomba Color (Jaga), a sua volta fork di Goomba Color
(Dwedit), nato da Goomba (FluBBa). Il nucleo dell'emulatore (CPU, memoria, grafica, audio, supporto GBC e SGB, menu,
salvataggi di stato) viene da Goomba e Goomba Color. Le funzioni seguenti vengono dai progetti intermedi; non sono
state scritte per Satoru:

<details>
<summary><b>Cosa viene da MiGoomba, Jagoomba Color e Lesserkuma</b></summary>

- **Da MiGoomba (Michele Primavera):**
  - CPU e temporizzazione: JR attraverso $FFFF/$0000, il bug di HALT, EI;DI, gestione degli interrupt
    secondo IE, valori iniziali di JOYP/SB/IF/DIV, l'interrupt del timer all'inizio di riga più vicino con
    TIMA esatto, gli sprite allungano il modo 3.
  - Memoria e I/O: i bit di I/O inutilizzati si leggono come 1, registri CGB bloccati in modalità DMG,
    rilettura di $FF46, DMA dell'OAM dalla RAM eco e niente letture di OAM superate, la particolarità di
    scrittura in STAT del DMG (Road Rash), $FF alla lettura della RAM della cartuccia disattivata.
  - Mapper: la correzione del modo 1 dell'MBC1, MBC1M, MBC2 con la sua RAM integrata, HuC-1, HuC-3 con la
    sua porta dell'orologio.
  - Schermo: palette per linea per DMG e GBC, sprite per linea, bit di modifica corretti per i DMA verso le
    mappe di sfondo, DMA dello schermo riavviati a ogni fotogramma, la mappa di sfondo intera disegnata dopo
    un reset.
  - Salvataggi: la RAM della cartuccia viene scritta direttamente nella SRAM del GBA (i salvataggi
    sopravvivono allo spegnimento), salvataggi di stato che conservano l'OAM che vede il gioco, lo strumento
    di conversione dei salvataggi (`tools/satorusave.py`, il `goombasave.py` di MiGoomba).
  - Velocità: l'opzione di velocità dell'EWRAM, 240 byte di IWRAM liberati (correzione dello stack), meno
    lavoro per riga.
  - Compilazione: la correzione per GCC 14, la compilazione in un solo passaggio, `make game.gbc` e le
    raccolte, le versioni per EZ-Flash Omega / Omega DE e la loro CI, le opzioni di debug PERF_COUNTER e
    PERF_PROFILE; la routine di vibrazione (la versione di MiGoomba per Maelle).
  - Test: l'ambiente di test di `tools/gbtest`.
- **Da Jagoomba Color (Jaga e collaboratori):** l'HDMA rifatto (Pokémon Cristallo, Donkey Kong Country,
  Shantae), le correzioni delle palette di Minucce (Kirby's Dream Land DX), correzioni per Wario Land DX
  (cambio di banco MBC1) e Kirby Tilt 'n' Tumble, le correzioni di radimerry per Metal Gear Solid: Ghost Babel
  (letture di FF4F/FF70), Faceball 2000 (ritardo dell'interrupt seriale) e Super Mario Land DX (RAM della
  cartuccia disattivata all'avvio), il tipo di Game Boy salvato per gioco (NuVanDibe), le versioni per
  EZ-Flash Omega (Sterophonick ed EZ-Flash).
- **Dal fork di Goomba Color di Lesserkuma:** rilevamento e scrittura della flash per
  cartucce repro senza batteria (`make VARIANT=batteryless_carts`).

Inoltre in Satoru fin dall'inizio: salvataggio automatico, l'orologio MBC3 completo (regolabile e
arrestabile), DIV che continua a contare all'interno della riga e la scrittura in DIV che riavvia il passo del
timer, aree di colore SGB, colori LCD del GBC, lo schermo allungato, la modalità di salvataggio di Pokémon
Cristallo giapponese e la versione per EverDrive. Tutto il resto è stato aggiunto in Satoru.

</details>

**Licenza.** Il codice di Goomba, Goomba Color, Jagoomba Color e MiGoomba non ha licenza: tutti i diritti su di esso
restano ai suoi autori (FluBBa, Dwedit, Jaga e i collaboratori di Jagoomba Color, Michele Primavera). Satoru non concede
in licenza quel codice, e la GPL non lo copre, né copre il codice flash dal fork di Goomba Color di Lesserkuma. Le modifiche di Excalica sono Copyright (C) 2026 Excalica, software libero secondo la GNU General Public
License versione 2 o (a tua scelta) qualsiasi versione successiva (GPL-2.0-or-later), SENZA ALCUNA GARANZIA; vedi
[LICENSE](LICENSE) (testo originale in inglese, l'unico vincolante). miniLZO è sotto GPL (`src/minilzo.107/COPYING`).
La tabella dei trucchi integrata (`src/cheatdb.bin`) è ricavata dagli elenchi di trucchi di libretro-database e, come
quelli, è sotto [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), non sotto GPL.
Le altre parti di terzi mantengono le proprie licenze.

Strumenti utilizzati: Claude Code

<details>
<summary><b>Basato sul lavoro di</b></summary>

- **FluBBa** – Goomba, l'emulatore Game Boy originale per GBA: http://goomba.webpersona.com/
- **Dwedit** – Goomba Color: https://www.dwedit.org/gba/goombacolor.php
- **Jaga (EvilJagaGenius)** – Jagoomba Color, fork di Goomba Color (sorgenti del 2019-05-04):
  https://github.com/EvilJagaGenius/jagoombacolor
- Contributi a Jagoomba Color di **Minucce** (assembly ARM), **Sterophonick** (miglioramenti al codice,
  kernel Simple per EZ-Flash Omega), **EZ-Flash** (sorgenti delle loro build di Goomba Color), **Nuvie**
  (salvataggio del tipo di Game Boy per gioco), **Radimerry** (correzioni per Metal Gear Solid: Ghost
  Babel, Faceball 2000, Super Mario Land DX) e **Therealteamplayer** (palette in scala di grigi come
  predefinita per i giochi GB; dalla v0.14a i giochi Game Boy partono invece con una palette a colori,
  vedi Schermo)
- **Michele Primavera (michyprima)** – MiGoomba, fork di Jagoomba Color con correzioni a CPU, grafica,
  mapper e salvataggi, e gli strumenti di test in `tools/gbtest`: https://github.com/michyprima/migoomba
- **Michele Primavera (michyprima)** – Maelle, un emulatore per Wii U che vibra quando un gioco pilota il pin GPIO 3;
  la routine relativa (`make VARIANT=rumble`) proviene dalla build di MiGoomba per Maelle: https://github.com/michyprima/Maelle
- **Lesserkuma** – salvataggio senza batteria in Goomba Color (rilevamento e scrittura della flash nelle
  cartucce repro, in `make VARIANT=batteryless_carts`): https://github.com/lesserkuma/goombacolor
- **Endrift** – mGBA, su cui si basano gli strumenti di test e con la cui tabella delle palette SGB è
  stata verificata quella di Satoru: https://mgba.io/
- **Lior Halphon (LIJI32)** – SameBoy, la tabella del Super Game Boy dei giochi con palette propria e il
  riconoscimento dal titolo (licenza Expat): https://github.com/LIJI32/SameBoy
- **Sindre Aamås e il team libretro** – Gambatte (libretro), l'elenco delle palette SGB consigliate da
  Nintendo Power (GPLv2): https://github.com/libretro/gambatte-libretro
- **libretro-database e i suoi collaboratori** – gli elenchi dei trucchi integrati: convertiti per il Game Boy
  Advance con `tools/cheatdb.py`, nomi accorciati, senza doppioni né codici che non possono funzionare
  ([CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)): https://github.com/libretro/libretro-database
- **Nintendo Power** (rivista, numeri #62-#83) – le raccomandazioni originali delle palette SGB
- **gbdev** – Pan Docs, riferimento per la tabella dei colori del Game Boy Color (solo giochi Nintendo):
  https://gbdev.io/pandocs/
- **Markus F.X.J. Oberhumer** – miniLZO, compressione dei salvataggi (GPL, vedi `src/minilzo.107/COPYING`):
  http://www.oberhumer.com/opensource/lzo/
- **c-sp** – raccolta di ROM di test per Game Boy: https://github.com/c-sp/game-boy-test-roms
- **aaaaaa123456789** – rtc3test (test dell'orologio MBC3): https://github.com/aaaaaa123456789/rtc3test
- **pret** – disassemblati di Pokémon Oro/Argento/Cristallo, riferimento per il comportamento
  dell'orologio: https://github.com/pret/pokecrystal

</details>

## Ringraziamenti speciali

Un ringraziamento speciale per il contributo dietro le quinte a una squadra amatissima: **Eric**, **Xaver**, **Cori**, **Angos**, **Leon**, **Isabella** e **Chantal**.

<p align="center">
  <a href="https://buymeacoffee.com/excalica" target="_blank"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me A Coffee" width="180"></a>
</p>

<sub>Satoru è sviluppato con l'aiuto di strumenti di IA sotto la guida e la verifica dello sviluppatore – vedi [uso dell'IA](AI_USAGE.md#italiano).</sub>
