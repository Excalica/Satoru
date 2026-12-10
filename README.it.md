# Satoru

<p align="center">
  <img src="docs/satoru_logo.png" alt="Satoru" width="92">
</p>
<p align="center">
  <b>Sito web: <a href="https://satoru-emu.org/it/">satoru-emu.org</a></b><br>
  Funzioni, elenco giochi del test in tre fasi, download per ogni cartuccia e il video del tour, in cinque lingue.
</p>

> [!CAUTION]
> **EverDrive GBA Pro:** per ora non attivare Tilt per Satoru nell'EverDrive. Danneggerebbe i salvataggi. Seguirà un build separato per l'EverDrive GBA Pro.

[English](README.md) | [Deutsch](README.de.md) | [Español](README.es.md) | [Français](README.fr.md) | **Italiano**

**Versione attuale: Satoru v1.01** – [note di rilascio](RELEASE_NOTES.md#italiano) (English, Deutsch, Español, Français, Italiano)

Trasparenza: Satoru è sviluppato con l'aiuto di strumenti di IA sotto la guida e la verifica dello sviluppatore – vedi [uso dell'IA](AI_USAGE.md#italiano).

Satoru è un emulatore di Game Boy e Game Boy Color per Game Boy Advance, versione 1.01. L'obiettivo
è un'alta compatibilità senza rallentare il GBA: ogni modifica viene misurata in tempo di CPU. Un output
perfetto al pixel non è un obiettivo.

## Funzioni

### Da dove vengono le funzioni
Satoru si basa su MiGoomba (Michele Primavera), un fork di Jagoomba Color
(Jaga), a sua volta fork di Goomba Color (Dwedit), nato da Goomba (FluBBa). Il nucleo dell'emulatore (CPU,
memoria, grafica, audio, supporto GBC e SGB, menu, salvataggi di stato) viene da Goomba e Goomba Color. Le
funzioni seguenti vengono dai progetti intermedi; non sono state scritte per Satoru:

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
- **Dal fork di Goomba Color di Lesserkuma (usato con permesso):** rilevamento e scrittura della flash per
  cartucce repro senza batteria (`make VARIANT=batteryless_carts`).

Inoltre in Satoru fin dall'inizio: salvataggio automatico, l'orologio MBC3 completo (regolabile e
arrestabile), DIV che continua a contare all'interno della riga e la scrittura in DIV che riavvia il passo del
timer, aree di colore SGB, colori LCD del GBC, lo schermo allungato, la modalità di salvataggio di Pokémon
Cristallo giapponese e la versione per EverDrive. Tutto il resto è stato aggiunto in Satoru.

### Salvataggio
- **I salvataggi sopravvivono allo spegnimento**: la RAM della cartuccia del gioco in esecuzione viene
  scritta direttamente nella SRAM del GBA (sempre fino a 8 KB, 32 KB con 64 KB di SRAM GBA). Dove non è
  possibile (32 KB di RAM della cartuccia con 32 KB di SRAM GBA), un salvataggio automatico comprime il
  salvataggio non appena il gioco disattiva la RAM della cartuccia dopo averci scritto, come fa Pokémon
  dopo aver salvato.
- **Pokémon Cristallo giapponese (MBC30, 64 KB di RAM della cartuccia)** ha una propria modalità di
  salvataggio: la sua RAM della cartuccia è la SRAM GBA da 64 KB stessa. Solo se è l'unico gioco nella ROM
  (niente raccolte, niente Pogoshell), la SRAM GBA è da 64 KB e non contiene salvataggi di altri giochi.
  Questo gioco non ha salvataggi di stato, e le impostazioni e l'orologio impostato durano solo fino allo
  spegnimento (quindi l'orologio salta a ogni avvio).
- **`tools/satorusave.py`** trasferisce i salvataggi tra il salvataggio GBA di Satoru e normali salvataggi
  Game Boy (cartucce reali, EverDrive GB, emulatori), incluso l'orologio MBC3 per le cartucce che ne hanno
  uno (blocco da 48 byte nel formato BGB/VBA-M/mGBA). Il programma Satoru-Multi-Patcher fa lo stesso in una finestra
  (scheda *Saves*).
- **Cartucce repro senza batteria**: il build separato `satoru_batteryless_carts.gba` tiene la SRAM della GBA
  anche nella flash ROM della cartuccia e la ricopia all'accensione. Scrive all'apertura e alla chiusura del
  menu (chiede prima: A sì, B no), dopo un salvataggio rapido e con Sospendi, Riavvia ed Esci, ogni volta solo
  se qualcosa è cambiato. Select+Su+B all'accensione parte senza il salvataggio. Senza chip flash salva come
  il build normale. Il codice della flash viene dal fork di Goomba Color di Lesserkuma.

### Orologio MBC3 (Pokémon Oro, Argento, Cristallo e hack come Prism)
- Orologio completo: si può impostare e fermare, con i riporti dell'hardware reale, contatore dei giorni
  a 9 bit e bit di overflow. Funziona sul tempo emulato, quindi i giochi lo misurano con il proprio timer.
- Parte dall'orologio della cartuccia GBA (giorni dal 2000 come contatore dei giorni). Quello che un gioco
  imposta da sé viene conservato nel salvataggio (per gli ultimi due giochi) e ripristinato all'avvio
  successivo, più il tempo trascorso.

### Schermo
- **Aree di colore SGB**: ATTR_BLK, ATTR_LIN, ATTR_DIV e ATTR_CHR; le quattro palette SGB appaiono su
  sfondo, finestra e sprite.
- **Schermo -> Colori GBC: GBA / LCD GBC**: i colori GBC come li mostra lo schermo del GBC (meno
  saturi).
- **Schermo -> Immagine: Normale / Intera / Intera 4:3 / Intera 10:9**: *Intera* riempie tutto lo schermo
  del GBA (240x160); *Intera 4:3* occupa 213x160 al centro con bande nere ai lati; *Intera 10:9* ha la forma
  dello schermo del Game Boy, 177x160, scalata allo stesso modo nei due sensi. In tutte e tre l'immagine
  viene disegnata via software in una bitmap, con doppio buffer (niente tearing), e solo le linee cambiate
  vengono ridisegnate. Velocità a schermo intero (Auto, 10.000 fotogrammi per gioco con un piano di tasti
  fisso, dal carico del GBA, 58 giochi): 94,9 % in media (v0.30.0: 89,7 %; modalità normale 97,8 %), 41 dei
  58 in tempo reale (v0.30.0: 28), tra cui Pokémon Oro, Blu e Cristallo, Polished Crystal, Link's Awakening
  DX, Tetris, Donkey Kong Country, Rayman, Mario Tennis e Beach'n Ball. I più lenti lo sono anche in modalità
  normale: Alone in the Dark: The New Nightmare 59 %, European Super League 68 %, F-1 World Grand Prix II 69 %.
- **Schermo -> Intera, fps: Auto / 60 / 30 / 20 / 15**: ogni quanto lo schermo intero disegna un fotogramma.
  Auto ne disegna uno ogni 2 finché il gioco tiene il passo e uno ogni 4 quando è in ritardo. Meno
  fotogrammi lasciano più tempo al gioco (Pokémon Oro durante il gioco: 67 % a 60, 88 % a 30, 92 % a 20, 93
  % a 15 e con Auto; modalità normale 98 %).
- **Schermo -> Intera, pal./riga: SI / NO** (attivo di default): le
  palette dello sfondo che cambiano da una linea all'altra anche a schermo intero, come in modalità
  normale (immagini ad alto colore come i loghi di LEGO Racers, l'intro di Mickey's Racing Adventure, le
  scene di Croc 2). Disattivato: al massimo due set di palette per immagine.
- **Colori automatici per i giochi Game Boy**, scelti per gioco come su un vero Super Game Boy: la palette
  propria del SGB per il gioco (26 titoli come Tetris 3-A o Link's Awakening 1-E, riconosciuti dal titolo
  nell'intestazione, quindi tutte le versioni e regioni), altrimenti quella consigliata da Nintendo Power
  (21 titoli), altrimenti la palette Game Boy Color del gioco (solo giochi Nintendo, come su un GBC),
  altrimenti la palette standard 1-A del SGB. Nessun gioco parte in scala di grigi. I giochi con colori
  SGB propri li inviano da soli.
- **Schermo -> Tavolozza**: tutte le palette (ad es. Pea Soup, scala di grigi, i 32 set SGB da 1-A a 4-H, le
  palette dei giochi GBC) in pagine; Sinistra/Destra cambia pagina, B torna alla palette di prima. La scelta sostituisce quella automatica
  e viene conservata per quel gioco nel salvataggio (per gli ultimi 8 giochi scelti a mano); scegliere di
  nuovo quella automatica la rimuove.
- **Palette personali**: le ultime tre voci della lista, *Personale 1-3*, sono tue. A apre un editor con i
  colori dello sfondo, degli sprite 1 e degli sprite 2 (quattro ciascuno): scegli un colore con la croce, A
  lo modifica (Sinistra/Destra: rosso, verde, blu; Su/Giù: 0-31, tenendo premuto si ripete), e il gioco
  dietro mostra il risultato. Una nuova parte come copia della palette mostrata prima; ogni modifica resta
  nel salvataggio.
- Le scritture nelle palette di sfondo mentre una linea viene disegnata (modo 3) vengono ignorate, come
  sull'hardware (colori delle gare di LEGO Racers).
- Palette per linea per i giochi DMG e GBC, sprite per linea, gli sprite allungano il modo 3.
- Più DMA di OAM nello stesso fotogramma mostrano i loro sprite a fasce, ciascuna sulle linee per cui è
  stata caricata (Moorhuhn 2 carica i suoi sprite tre volte per fotogramma).

### Menu
Il menu si apre con Select+L (prima tieni premuto L, così il gioco non vede Select); B lo chiude. Il gioco sfuma nel nero dietro di esso.
Il menu principale è fatto di due pagine di tessere, ognuna un disegno con il suo nome sotto: Sinistra/Destra passano di tessera in tessera e
all'altra pagina, Su/Giù cambiano riga, A apre una tessera. I menu dietro le tessere sono elenchi: Su/Giù scelgono una voce;
A o Destra portano un'impostazione al valore successivo, Sinistra a quello precedente; il testo ha uno sfondo nero per restare leggibile.
In Schermo il gioco compare per 2 secondi dopo ogni modifica (palette, gamma, colori) per mostrare il risultato; nell'editor
delle palette personali il gioco resta sullo schermo, con i colori accanto alla sua immagine. La tessera **Crediti** elenca
le persone e i progetti su cui si basa Satoru.

**Tasti in gioco:** Select+L apre il menu; L+Sinistra passa subito alla modalità schermo successiva
(Normale, Intera, Intera 4:3, Intera 10:9); R+Select fa un salvataggio rapido e R+Start lo carica; L+Start cambia
la velocità (normale, senza limite di fotogrammi, rallentatore). Finché è premuto solo L o solo R, il
gioco non vede Select e Start, e finché è premuto L non vede Sinistra.

**Lingue:** English (inglese), Deutsch (tedesco), Espanol (spagnolo), Francais (francese) e Italiano.
Seleziona la tessera *Lang* (il globo) e premi A per passare alla lingua successiva. La
scelta viene conservata nel salvataggio e vale per i nomi delle tessere, i menu Schermo,
Impostazioni, Hack velocita e Tasti con i loro valori e le schermate dei salvataggi di stato e della SRAM. I nomi delle
palette restano invariati. Il font del menu non ha dieresi né accenti, quindi vengono omessi.

<p align="center">
  <img src="docs/satoru_languages.png" alt="Menu di Satoru in inglese, tedesco, spagnolo, francese e italiano" width="720">
</p>

### Voci del menu

| Tessera del menu principale | Funzione |
|---|---|
| Salva / Carica | salvataggi di stato (più d'uno per gioco, nel salvataggio GBA) |
| Schermo | menu *Schermo*, vedi sotto |
| Colori | l'elenco delle palette di Schermo, aperto direttamente |
| Tasti | *Turbo B / Turbo A: NO / SI / con R*: fuoco automatico del tasto; *con R*: solo mentre si tiene premuto R; *Scambia A-B*: A e B scambiati |
| Opzioni | menu *Impostazioni*, vedi sotto |
| Rapido | menu *Hack velocita*, vedi sotto |
| Lingua | English, Deutsch, Espanol, Francais, Italiano |
| SRAM | i salvataggi nel salvataggio GBA; SELECT ne cancella uno |
| Sospeso | modalità riposo del GBA; Start+Select lo risveglia. Sulle console con schermo IPS o modifica LED i tasti potrebbero non risvegliarlo: lì non usare Sospeso e lascia Sospensione auto su NO |
| Reset | riavvia il gioco (con più giochi: torna alla scelta) |
| Esci | resetta il GBA ed esce da Satoru: torna al menu della flashcart sulle cartucce che lo supportano, altrimenti Satoru riparte |
| Crediti | le persone e i progetti su cui si basa Satoru |
| Orario | solo giochi con orologio (MBC3, HuC-3, TAMA5): l'orologio del gioco; modificarlo campo per campo, prendere l'orologio della cartuccia GBA, +1 ora/giorno/settimana, azzerare, salvare (nulla arriva al gioco prima di *Salva*); *Usa orologio GBA: SÌ / NO* |

| Schermo | Funzione |
|---|---|
| Tavolozza | palette per i giochi Game Boy (automatica, o scelta a mano e conservata per gioco; pagine: Sinistra/Destra; *Personale 1-3*: palette personali, A le modifica) |
| Gamma | luminosità dei colori |
| Colori GBC: GBA / LCD GBC | vivaci, o come li mostra lo schermo del GBC |
| Immagine: Normale / Intera / Intera 4:3 / Intera 10:9 | 160x144, 240x160, 213x160 o 177x160 (vedi Immagine sopra) |
| Intera, fps: Auto / 60 / 30 / 20 / 15 | ogni quanto lo schermo intero disegna un fotogramma |
| Intera, pal./riga: SI / NO | palette per linea a schermo intero |
| Tavolozza SGB n.: 0-3 | solo giochi SGB: 1-3 mettono la palette SGB 1-3 al posto della palette 0 (0: quella impostata dal gioco) |
| Design | i colori del menu: Satoru, Berry, Indigo, Glacier, Arctic, Lime, Sunset, Onyx, Gold, Classic (Su/Giù ne mostrano uno subito, A lo tiene, B torna indietro) |

| Impostazioni | Funzione |
|---|---|
| VSync: SI / NO / RALLENTA | attendere l'immagine del GBA, girare senza freno o al rallentatore |
| Contatore FPS | fotogrammi al secondo sullo schermo |
| Sospensione auto: 5min / 10min / 30min / NO | riposo dopo quel tempo senza input (predefinito NO; lascialo su NO sulle console con schermo IPS o modifica LED) |
| Scambia A-B | A e B scambiati |
| Carica stato auto | caricare l'ultimo salvataggio di stato all'avvio del gioco |
| Game Boy: GB / SGB prima di GBC / GBC prima di SGB / GBC+SGB | *GB*: ogni gioco gira come su un Game Boy normale, anche i giochi GBC; le altre opzioni scelgono per i giochi che ne supportano più d'uno |
| Bordo SGB auto | mostrare il bordo Super Game Boy del gioco |
| Identifica come GBA | dire ai giochi GBC che girano su un GBA (alcuni aggiungono funzioni o regolano i colori) |
| Bordo Satoru: SÌ / NO | un bordo con il logo Satoru intorno all'immagine dei giochi senza un proprio bordo SGB (schermo normale; NO di default) |

| Hack velocita | Funzione |
|---|---|
| Doppia velocita: Piena / Meta | *Piena*: i giochi GBC a doppia velocità ricevono tempo di CPU doppio; *Meta*: solo i loro timer vanno al doppio (meno tempo GBA, il gioco può rallentare) |
| Hack righe LCD: NO / Basso / Medio / Alto | Basso/Medio/Alto: un ciclo che interroga LY con `cp n` termina subito la linea; ogni lettura di STAT fa avanzare il tempo di 0, 32 o 240 punti. I cicli di attesa finiscono prima, meno esatto. Impostato per gioco a ogni avvio (alcuni giochi lo ricevono automaticamente), non salvato |
| EWRAM (no Micro/DS): Normale / Veloce | RAM di lavoro del GBA con 1 ciclo di attesa invece di 2 (qualche % più veloce); si blocca su GB Micro, DS e DS Lite; non viene salvato |
| Accesso ROM: Normale / Veloce | ROM della cartuccia con i cicli di attesa usati dai giochi (3 e 1, buffer di prefetch attivo) invece dei 4 e 2 dell'accensione: 2-10 % più veloce. *Veloce* fin dall'avvio sulle cartucce che superano un test di lettura all'accensione; le cartucce troppo lente (SuperCard) restano su *Normale*; non viene salvato |

<p align="center">
  <img src="docs/satoru_display.png" alt="Menu Schermo di Satoru in inglese e tedesco" width="640">
</p>

I dieci design del menu di Schermo -> Design (il menu principale in ognuno):

<p align="center">
  <img src="docs/satoru_designs.png" alt="I dieci design del menu di Satoru: Satoru, Berry, Indigo, Glacier, Arctic, Lime, Sunset, Onyx, Gold, Classic" width="800">
</p>

### CPU, timer e mapper
- JR attraverso $FFFF/$0000, bug di HALT, EI;DI, gestione degli interrupt secondo IE, valori iniziali dei
  registri.
- Interrupt del timer al successivo confine di linea; DIV continua a contare all'interno della linea, e
  una scrittura su DIV riavvia il tick del timer.
- Interrupt STAT di HBlank durante l'HBlank della linea, come sull'hardware (barra di stato di
  Rayman 2, Pokémon Cristallo, Croc).
- Gli hack di velocità saltano l'attesa nei cicli che interrogano LY (anche `cp n / jr z`, `jp cc` verso la
  lettura, `ld a,(ff00+c)` e cicli che controllano un flag o il modo 3 di STAT prima di LY: Winnie the Pooh,
  Tarzan, Antz, Alone in the Dark), STAT (anche tramite `ld a,(ff00+c)`, `and (hl)` e `and 3 / cp 3`:
  Mickey's Racing Adventure, Fish Files, The New Addams Family) o un HDMA in corso (`and $7F`, `cp $FF`,
  `rlca`: LEGO Racers, Supreme Snowboarding, Donkey Kong Country).
- DMA in HBlank: un blocco viene trasferito nell'HBlank della sua linea quando il gioco vi legge FF55, e
  durante il VBlank il trasferimento si ferma (colori di Extreme Ghostbusters, A Bug's Life).
- Interrupt STAT solo sul fronte di salita: nessun interrupt di modo 2 nella linea dopo una coincidenza
  LY=LYC (Montezuma's Return).
- MBC1 modo 1 e MBC1M, MBC2 con RAM integrata, HuC-1, HuC-3 con orologio, orologio MBC3, MBC30; l'MBC5 parte
  con il banco ROM 1 (Fort Boyard).
- MBC7 (Kirby Tilt 'n' Tumble, Command Master): accelerometro e salvataggio in EEPROM. La croce direzionale
  inclina il Game Boy (gradualmente, come il sensore) e B dà un colpo (Kirby salta); tenendo premuto R il
  gioco riceve la croce (Kirby si guarda intorno). In Command Master è il contrario: la croce va al gioco e
  R + croce inclina.
- MBC6 (Net de Get - Minigame @ 100): due finestre ROM e due RAM; la sua flash (minigiochi scaricati) risulta
  vuota.
- TAMA5 (Tamagotchi 3) con orologio: conservato nel salvataggio e aggiornato all'accensione con l'orologio
  della cartuccia GBA, se ne ha uno.
- Multicartucce Sachen (4-in-1 da 4B-001 a 4B-009, 8-in-1): la loro intestazione cifrata e il logo di
  avvio che controllano.

## Compatibilità

Raccolta di ROM di test [c-sp/game-boy-test-roms](https://github.com/c-sp/game-boy-test-roms) v7.0,
eseguita senza interfaccia in mGBA (`tools/gbtest/runtests.py`):

| Raccolta | superati |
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
| rtc3test (orologio MBC3) | 1/3 |
| **Totale** | **212/916** |

Misurato con v1.01 (212/916). Dalla v0.12a alla v0.9-rc1: 206/916; da allora passano anche intr_timing (Mooneye e wilbertpol), ei_delay_halt (SameSuite) ed ei-halt (AGE) (v0.91-rc1 e v0.99-rc1: 210/916), dalla v0.99-rc1 halt_bug (Blargg) (v1.0: 211/916) e dalla v1.0 div_write_trigger (SameSuite).

Blargg cpu_instrs e halt_bug vengono superati. La maggior parte degli altri test richiede una temporizzazione esatta al
ciclo all'interno di una linea, che Satoru non emula a favore della velocità. In rtc3test tutti i
controlli logici vengono superati; il tick misura un secondo come 992,5 ms
(v1.0: 985,3 ms) perché i timer avanzano una volta per linea.

**Giochi**: 224 giochi Game Boy e Game Boy Color (anche hack come Pokémon Prism) hanno girato 10.000
fotogrammi ciascuno in modalità normale e a schermo intero con un piano di tasti fisso, accanto al core Game
Boy di mGBA. Nessuno si blocca. Velocità in modalità normale: 94 % in media, 153 giochi al 95 % o più, 23
sotto l'80 %; a schermo intero 81 % in media. I più lenti sono giochi hi-colour: The Fish Files 57 %, Deadly
Skies 57 %, The New Addams Family 60 %, Alone in the Dark: The New Nightmare 67 %. Pokémon Polished Crystal
ha percorso 83 scenari fino a 60.000 fotogrammi (circa 21 ore di gioco per modalità): 98 % in media in
modalità normale, 89 % a schermo intero; i salvataggi che ha scritto si caricano in mGBA.

### Non supportato

- **Game Boy Camera / Pocket Camera** (tipo di cartuccia $FC): la fotocamera tiene le sue 30 foto in 128 KB di
  RAM della cartuccia, quattro volte quanto Satoru ha per la RAM della cartuccia, e il GBA non ha una
  fotocamera. Le tre ROM della fotocamera si avviano (la loro velocità nell'elenco qui sopra è misurata), ma
  scattare e conservare foto non funziona.

### Problemi noti: attenzione alle impostazioni sbagliate

Alcune impostazioni del menu scambiano precisione o velocità con altro. Impostate male, un gioco sembra rotto
o lento anche se Satoru lo esegue bene con i valori predefiniti:

- **Intera, fps: 60 o 30** (predefinito *Auto*): lo schermo intero disegna allora ogni immagine o una su 2 via
  software. I giochi che scorrono molto diventano molto più lenti: Pokémon Prism camminando va a circa il 75 %
  con 60, al 97 % con Auto. Lascia *Auto* finché un gioco non è abbastanza veloce.
- **VSync: NO** (anche con **L+Start**): il gioco va più veloce che può, di solito troppo. *RALLENTA* dimezza
  la velocità. Di nuovo L+Start, o *SI* nel menu.
- **Doppia velocita: Meta**: i giochi GBC a doppia velocità ricevono solo metà del tempo di CPU e possono
  rallentare.
- **Hack righe LCD: Basso/Medio/Alto**: i cicli di attesa finiscono prima, meno esatto. Solo per i giochi che
  ne hanno bisogno.
- **EWRAM: Veloce**: si blocca su GB Micro, DS e DS Lite.

Se un gioco si comporta in modo strano, confronta prima queste impostazioni con i valori predefiniti.

### Differenze note: colori degli sprite

- **Le Mans 24 Hours** e **Chiki Chiki Machine Mou Race**: alcuni sprite appaiono con colori diversi rispetto
  a un Game Boy Color (in Le Mans l'auto è rossa invece che arancione). Entrambi i giochi cambiano le palette
  degli sprite riga per riga; Satoru le legge una volta per fotogramma. Per ora si può cambiare solo a scapito
  della velocità di altri giochi (misurato: 2–10 % di carico in più, ad es. Keep the Balance, Vegas Games,
  Driver).

### Non ancora provato su hardware reale: commenti graditi

Queste parti funzionano nei test con l'emulatore, ma nessuno le ha ancora provate su un GBA:

- **Multiboot** (il riquadro MBoot del menu: Satoru e il gioco inviati a un secondo GBA via cavo link) con
  il nuovo menu a riquadri.
- **Salvataggio batteryless** (`satoru_batteryless_carts.gba`): la scrittura del salvataggio nella ROM flash della cartuccia.

Se ne provi una, facci sapere in una
[issue di GitHub](https://github.com/Excalica/Satoru/issues) se funziona, con la tua console e la tua cartuccia.

## Compilazione

- Installa devkitPro con gli strumenti GBA (devkitARM); su Windows usa la shell MSYS2 di devkitPro.
- `make` in questa cartella produce `satoru.gba` (l'emulatore) e `satoru.elf` (con i simboli di debug).

| Comando | Output | Per | Differenza |
|---|---|---|---|
| `make` | `satoru.gba` | tutte le cartucce | |
| `make VARIANT=ezo` | `satoru_ezo.gba` | EZ-Flash Omega | orologio presunto invece che rilevato; le impostazioni non vengono salvate alla chiusura del menu né con Esci (Riavvia le salva) |
| `make VARIANT=ezode` | `satoru_ezode.gba` | EZ-Flash Omega Definitive Edition | orologio presunto; vibrazione tramite la cartuccia |
| `make VARIANT=everdrive` | `satoru_everdrive.gba` | EverDrive GBA | orologio presunto |
| `make VARIANT=rumble` | `satoru_rumble.gba` | cartucce con vibrazione su GPIO | vibrazione anche sul pin GPIO 3 |
| `make VARIANT=batteryless_carts` | `satoru_batteryless_carts.gba` | cartucce repro con SRAM ma senza batteria | il salvataggio è tenuto anche nella flash ROM (vedi Salvataggio); solo questo build ha quel codice |
| `make VARIANT=superchis` | `satoru_superchis.gba` | SuperChis / SuperCard con SuperFW | **build di test**: come il build standard (orologio rilevato), ma *Accesso ROM* resta sempre su *Normale*: la memoria della SuperCard è troppo lenta per i cicli di attesa veloci |

L'intestazione della ROM ha il titolo `SATORU` e, in tutti i build, il codice gioco `SATR` (fino a v0.9-rc1:
`GMBC`, il codice di Goomba Color, e `RTCX` nel build EverDrive).

`make GAMECODE=XXXX` imposta un altro codice gioco (4 caratteri; l'output si chiama allora `satoru_XXXX.gba`).
Flashcart ed emulatori possono scegliere il tipo di salvataggio in base al codice gioco, e la ROM non ha
altri indicatori del tipo di salvataggio da cui riconoscerlo. Quindi prova prima il tuo codice sulle tue
cartucce (salvare, spegnere, riaccendere; anche con un gioco da 32 KB di RAM della cartuccia e Pokémon
Cristallo giapponese) e scegli un codice che nessun gioco GBA commerciale usa.

### Creare una ROM giocabile

Una ROM giocabile è l'emulatore con una ROM Game Boy aggiunta in coda:

    cat satoru.gba game.gbc > game.gba

Su Windows: `copy /b satoru.gba + game.gbc game.gba`.

Senza riga di comando: Satoru-Multi-Patcher, il programma che si chiamava ROM builder (Windows con finestra, Linux e macOS; tra i download di ogni
versione) crea la ROM, anche con più giochi e nomi con spazi. Applica anche patch alle ROM (IPS, EBP, BPS, UPS, xdelta, BDF, APS, RUP, PPF, Star Rod; una seconda patch sopra, ad
es. la traduzione di un hack) e converte i salvataggi tra Satoru e altri emulatori, flash cart e lettori di
cartucce. Dettagli: [tools/multipatcher/README.md](tools/multipatcher/README.md).

Anche `make` lo fa, pure per più giochi con un menu di selezione:

    make path/to/game.gbc [OUT=name.gba]                # -> game.gba
    make game1.gbc game2.gb game3.gbc [OUT=name.gba]    # -> compilation.gba

Una ROM preceduta dall'intestazione di 512 byte di un copiatore viene riconosciuta e parte come senza
(anche quando la carica il menu di una cartuccia flash). Ogni ROM viene riempita o tagliata alla dimensione indicata nella sua intestazione; il risultato deve
stare in 32 MB. Rinomina prima i file con spazi nel nome.

## Salvataggi

Satoru tiene tutto nel salvataggio GBA (SRAM della flashcart o dell'emulatore): salvataggi di stato e la
RAM della cartuccia di ogni gioco, compressi con LZO e riconosciuti tramite un checksum dei primi 16 KB della ROM.

| RAM della cartuccia del gioco | SRAM GBA da 64 KB | SRAM GBA da 32 KB |
|---|---|---|
| fino a 8 KB | scritta direttamente | scritta direttamente |
| 32 KB | scritta direttamente, se i salvataggi di stato e gli altri salvataggi stanno nei primi 32 KB | compressa all'apertura del menu (Select+L) e dal salvataggio automatico quando il gioco disattiva la RAM della cartuccia |
| 64 KB (MBC30) | modalità propria, vedi sopra | non supportato |

**SuperChis / SuperCard (SuperFW)**: non ancora testato su hardware. SuperFW tiene il salvataggio nella
SRAM della cartuccia e lo scrive sulla scheda SD (come `.sav` da 128 KB) con *Save to SD* nel suo menu
di gioco o con *Direct-Save*; controlla le sue impostazioni affinché il salvataggio arrivi sulla scheda
SD. Le segnalazioni sono benvenute.

**EZ-Flash Omega Definitive Edition**: salva in FRAM; aspetta circa dieci secondi dopo aver salvato prima
di spegnere.

**mGBA** dà ai giochi GBA 32 KB di SRAM. Per 64 KB: Tools -> Game Overrides -> tipo di salvataggio
"SRAM 64kB (bootlegs only)", oppure in `~/.config/mgba/config.ini` (`[override.GMBC]` per i build fino a
v0.9-rc1):

    [override.SATR]
    savetype=SRAM512

### Trasferire i salvataggi

    python3 tools/satorusave.py list   SATORU.sav [GAME.gbc ...]
    python3 tools/satorusave.py export SATORU.sav GAME.gbc GAME.sav
    python3 tools/satorusave.py import SATORU.sav GAME.gbc GAME.sav [--delete-states]

Lo strumento ha bisogno della ROM del gioco e crea `SATORU.sav.bak` durante l'importazione (con `--out
NUOVO.sav` scrive invece un nuovo file). Per le cartucce con orologio, l'esportazione scrive anche il blocco
dell'orologio e l'importazione lo riprende (`--no-clock` lo disattiva).

Senza Python: la scheda *Saves* di Satoru-Multi-Patcher fa lo stesso.

## Test

`tools/gbtest` esegue Satoru senza interfaccia in libmgba (preparazione: `tools/gbtest/build.sh`,
`tools/gbtest/fetch_roms.sh`):

- `runtests.py`: le raccolte di ROM di test; `diffruns.py` confronta due esecuzioni, incluso il tempo di
  CPU.
- `gametests.py`: giochi reali confrontati con schermate registrate e con il core Game Boy di mGBA.
- `savetest.py`, `satorusave_test.py`, `rtctest.py`, `mbc30test.py`: salvataggi attraverso i riavvii,
  salvataggi di stato e menu, l'orologio MBC3 e la modalità MBC30.
- `testroms/sgbattr/sgbattr.py`: aree di colore SGB confrontate con il core SGB di mGBA.
- `stackcheck.py`: margine dello stack nella IWRAM. `profile.py`: dove va il tempo di CPU.

Dettagli in [tools/gbtest/README.md](tools/gbtest/README.md) e [AGENTS.md](AGENTS.md) (in inglese).

## Licenza

Satoru si basa su progetti precedenti (elencati sotto): Goomba, Goomba Color, Jagoomba Color e MiGoomba. Il
loro codice non ha licenza: tutti i diritti su di esso restano ai suoi autori (FluBBa, Dwedit, Jaga e i
collaboratori di Jagoomba Color, Michele Primavera). Satoru non concede in licenza quel codice, e la GPL qui
sotto non lo copre. Satoru contiene inoltre codice flash dal fork di Goomba Color di Lesserkuma (build
batteryless), usato con permesso; nemmeno esso è coperto dalla GPL qui sotto.

Le modifiche di Excalica sono Copyright (C) 2026 Excalica. Sono software libero: puoi ridistribuirle e/o
modificarle secondo i termini della GNU General Public License pubblicata dalla Free Software Foundation,
nella versione 2 della licenza o (a tua scelta) in qualsiasi versione successiva (GPL-2.0-or-later). Sono
distribuite SENZA ALCUNA GARANZIA; vedi [LICENSE](LICENSE) per i dettagli (testo originale in inglese,
l'unico vincolante).

miniLZO è sotto GPL (`src/minilzo.107/COPYING`); le altre parti di terzi elencate sotto mantengono le
proprie licenze.

---

Strumenti utilizzati: Claude Code

Basato sul lavoro di:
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
- **Nintendo Power** (rivista, numeri #62-#83) – le raccomandazioni originali delle palette SGB
- **gbdev** – Pan Docs, riferimento per la tabella dei colori del Game Boy Color (solo giochi Nintendo):
  https://gbdev.io/pandocs/
- **Markus F.X.J. Oberhumer** – miniLZO, compressione dei salvataggi (GPL, vedi `src/minilzo.107/COPYING`):
  http://www.oberhumer.com/opensource/lzo/
- **c-sp** – raccolta di ROM di test per Game Boy: https://github.com/c-sp/game-boy-test-roms
- **aaaaaa123456789** – rtc3test (test dell'orologio MBC3): https://github.com/aaaaaa123456789/rtc3test
- **pret** – disassemblati di Pokémon Oro/Argento/Cristallo, riferimento per il comportamento
  dell'orologio: https://github.com/pret/pokecrystal
