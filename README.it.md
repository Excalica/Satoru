# Satoru

<p align="center">
  <img src="docs/satoru_logo.png" alt="Satoru" width="92">
</p>
<p align="center">
  <b>Sito web: <a href="https://satoru-emu.org/it/">satoru-emu.org</a></b><br>
  Funzioni, elenco giochi del test in tre fasi, download per ogni cartuccia e il video del tour, in cinque lingue.
</p>

[English](README.md) | [Deutsch](README.de.md) | [Español](README.es.md) | [Français](README.fr.md) | **Italiano**

**Versione attuale: Satoru v0.99-rc1** – [note di rilascio](RELEASE_NOTES.md#italiano) (English, Deutsch, Español, Français, Italiano)

Satoru è un emulatore di Game Boy e Game Boy Color per Game Boy Advance, versione 0.99-rc1. L'obiettivo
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
| Blargg | 1/9 |
| Mooneye Test Suite | 48/112 |
| Mooneye (wilbertpol) | 17/116 |
| GBMicrotest | 138/513 |
| SameSuite | 2/78 |
| AGE | 1/47 |
| Mealybug Tearoom | 1/35 |
| cgb-acid2 / dmg-acid2 | 0/2 |
| MBC3 tester | 1/1 |
| rtc3test (orologio MBC3) | 1/3 |
| **Totale** | **210/916** |

Misurato con v0.99-rc1 (210/916, come v0.91-rc1). Dalla v0.12a alla v0.9-rc1: 206/916; da allora passano anche intr_timing (Mooneye e wilbertpol), ei_delay_halt (SameSuite) ed ei-halt (AGE).

Blargg cpu_instrs viene superato. La maggior parte degli altri test richiede una temporizzazione esatta al
ciclo all'interno di una linea, che Satoru non emula a favore della velocità. In rtc3test tutti i
controlli logici vengono superati; le misure di tempo sono sfasate di un periodo di DIV (15,6 ms) perché
il timer si ricarica ai confini di linea.

**Giochi**: 224 giochi Game Boy e Game Boy Color (anche hack come Pokémon Prism) hanno girato 10.000
fotogrammi ciascuno in modalità normale e a schermo intero con un piano di tasti fisso, accanto al core Game
Boy di mGBA. Nessuno si blocca. Velocità in modalità normale: 94 % in media, 153 giochi al 95 % o più, 23
sotto l'80 %; a schermo intero 81 % in media. I più lenti sono giochi hi-colour: The Fish Files 57 %, Deadly
Skies 57 %, The New Addams Family 60 %, Alone in the Dark: The New Nightmare 67 %. Pokémon Polished Crystal
ha percorso 83 scenari fino a 60.000 fotogrammi (circa 21 ore di gioco per modalità): 98 % in media in
modalità normale, 89 % a schermo intero; i salvataggi che ha scritto si caricano in mGBA.

**Test completo dei giochi (v0.9-rc1)**: 1.922 ROM (1.145 Game Boy, 350 con supporto Super Game Boy, 427
Game Boy Color; con licenza, senza licenza, hack e multicart) hanno girato 20.000 fotogrammi ciascuna in
modalità normale e a schermo intero, accanto al core Game Boy di mGBA. Valutate in base alla velocità (ottimo
≥ 98 %, buono ≥ 92 %, giocabile ≥ 80 %, limitato ≥ 60 %, sotto appena giocabile):

| Valutazione | Normale | Schermo intero |
|---|--:|--:|
| ottimo | 1.737 | 1.306 |
| buono | 85 | 341 |
| giocabile | 54 | 187 |
| limitato | 37 | 72 |
| appena giocabile | 4 | 10 |
| non giocabile (si blocca) | 5 | 6 |

Velocità mediana 100 % in modalità normale, 99,5 % a schermo intero; i giochi Game Boy Color 98 % e 90 % in
media. Tra quelli che si bloccano, Turok 3 a schermo intero (fotogramma 6062) è l'unico vero gioco; gli altri
sono un BIOS di copiatrice, dump difettosi e ROM che nemmeno mGBA carica. Misurato nel banco di prova, non su
hardware reale. Tutti i giochi: [docs/satoru_spieletest.html](docs/satoru_spieletest.html) (in tedesco;
scaricalo e aprilo in un browser) o nell'elenco qui sotto:

<details>
<summary><b>Tutti i 1.922 giochi con i loro risultati</b> (clicca per aprire; trova un gioco con Ctrl+F / Cmd+F)</summary>

| Gioco | Tipo | Normale | Schermo intero |
|---|---|---|---|
| 10-Pin Bowling (Europa) | CGB | 100,0 % ottimo | 99,9 % ottimo |
| 102 Dalmatiens a la Rescousse (Frankreich) | CGB | 99,1 % ottimo | 97,3 % buono |
| 102 Dalmatiner (Deutschland) | CGB | 99,1 % ottimo | 97,3 % buono |
| 2097 ROM Pack II (USA) (Test Program) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| 2440 ROM Pack (USA) (Test Program) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| 2nd Space (Sachen 4-in-1 Vol. 6) (Unl) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| 3 Choume no Tama - Tama and Friends - 3 Choume Obake Panic!! (Japan) | DMG | 100,0 % ottimo | 98,4 % ottimo |
| 3D Pocket Pool (Europa) | CGB | 81,0 % giocabile | 68,4 % limitato |
| 4 in 1 (Europa) (4B-001, Sachen-Commin) (Unl) | DMG | 100,0 % ottimo | 89,2 % giocabile |
| 4 in 1 (Europa) (4B-002, Sachen) (Unl) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| 4 in 1 (Europa) (4B-004, Sachen-Commin) (Unl) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| 4 in 1 (Europa) (4B-005, Sachen-Commin) (Unl) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| 4 in 1 (Europa) (4B-006, Sachen) (Unl) | DMG | 100,0 % ottimo | 99,8 % ottimo |
| 4 in 1 (Europa) (4B-007, Sachen) (Unl) | DMG | 100,0 % ottimo | 99,5 % ottimo |
| 4 in 1 (Europa) (4B-008, Sachen) (Unl) | DMG | 100,0 % ottimo | 99,4 % ottimo |
| 4 in 1 (Europa) (4B-009, Sachen) (Unl) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| 4 in 1 (Europa) (Zh, En) (4B-003, Sachen-Commin) (Unl) | DMG | 100,0 % ottimo | 99,6 % ottimo |
| 4-in-1 Funpak (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| 4-in-1 Funpak (USA/Europa) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| 4-in-1 Funpak Vol II (USA) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| 4x4 World Trophy (Europa) | CGB | 100,1 % ottimo | 87,6 % giocabile |
| 8-in-1 (Sachen) [C] | CGB | 100,1 % ottimo | 96,2 % buono |
| A-Force (Sachen 4-in-1 Vol. 6) (Unl) | DMG | 100,0 % ottimo | 99,8 % ottimo |
| Ace Striker (Japan) | DMG | 100,2 % ottimo | 88,9 % giocabile |
| Addams Family, The (Europa) | DMG | 100,0 % ottimo | 99,4 % ottimo |
| Addams Family, The (Japan) | DMG | 100,0 % ottimo | 99,4 % ottimo |
| Addams Family, The (USA) | DMG | 100,1 % ottimo | 88,6 % giocabile |
| Addams Family, The - Pugsley's Scavenger Hunt (USA) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Adventure Island (USA) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Adventure Island II (USA/Europa) | DMG | 100,2 % ottimo | 100,1 % ottimo |
| Adventures of Lolo (USA) | SGB | 99,8 % ottimo | 99,8 % ottimo |
| Adventures of Pinocchio, The (USA) | DMG | 100,1 % ottimo | 100,1 % ottimo |
| Adventures of Rocky and Bullwinkle and Friends, The (USA) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Adventures of Star Saver, The (USA) | DMG | 100,0 % ottimo | 99,7 % ottimo |
| The Adventures of the Smurfs (Europa) | CGB | 82,8 % giocabile | 84,1 % giocabile |
| Aero Star (Japan) | DMG | 100,0 % ottimo | 99,4 % ottimo |
| Aero Star (USA) | DMG | 100,0 % ottimo | 99,4 % ottimo |
| After Burst (Japan) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Agro Soar (Australia) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Aguri Suzuki F-1 Super Driving (Japan) | DMG | 100,0 % ottimo | 97,3 % buono |
| Ah Harimanada (Japan) | DMG | 101,5 % ottimo | 100,9 % ottimo |
| Akazukin Cha Cha (Japan) | SGB | 100,0 % ottimo | 97,9 % buono |
| Akumajou Dracula - Shikkokutaru Zensoukyoku (Japan) | SGB | 100,0 % ottimo | 99,8 % ottimo |
| Akumajou Special - Boku Dracula-kun (Japan) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Aladdin (Europa) | CGB | 84,2 % giocabile | 72,1 % limitato |
| Aladdin (SGB Enhanced) (Europa) | SGB | 100,0 % ottimo | 99,1 % ottimo |
| Aladdin (USA) | SGB | 100,0 % ottimo | 99,1 % ottimo |
| Aladdin (Welt) (Disney Classic Games) (SGB Enhanced) | SGB | 100,0 % ottimo | 99,1 % ottimo |
| Alfred Chicken (Europa) | DMG | 100,0 % ottimo | 97,1 % buono |
| Alfred Chicken (Japan) | SGB | 100,0 % ottimo | 99,5 % ottimo |
| Alfred Chicken (USA) | DMG | 100,0 % ottimo | 97,2 % buono |
| Alfreds Adventure (Europa) | CGB | 95,2 % buono | 93,0 % buono |
| Alice in Wonderland (Europa) | CGB | 98,8 % ottimo | 92,2 % buono |
| Alien 3 (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Alien 3 (USA/Europa) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Alien Olympics 2044 AD (USA) | DMG | 100,0 % ottimo | 87,8 % giocabile |
| Alien vs Predator (Japan) | DMG | 100,0 % ottimo | 99,7 % ottimo |
| Alien vs Predator - The Last of His Clan (USA) | DMG | 100,0 % ottimo | 99,7 % ottimo |
| All Star Tennis 2000 (USA) | CGB | 100,0 % ottimo | 99,9 % ottimo |
| All-Star Baseball '99 (USA) | DMG | 100,2 % ottimo | 99,5 % ottimo |
| Alleyway (Welt) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Alone in the Dark - The New Nightmare (Europa) | CGB | 63,6 % limitato | 53,7 % appena giocabile |
| Altered Space (Europa) | DMG | 100,4 % ottimo | 94,5 % buono |
| Altered Space (Japan) | DMG | 100,4 % ottimo | 94,7 % buono |
| Altered Space (USA) | DMG | 100,5 % ottimo | 94,7 % buono |
| Amazing Penguin (USA) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Amazing Spider-Man 2, The (USA/Europa) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Amazing Spider-Man 3, The - Invasion of the Spider-Slayers (USA) | DMG | 100,0 % ottimo | 99,7 % ottimo |
| Amazing Spider-Man, The (USA/Europa) | DMG | 100,1 % ottimo | 100,1 % ottimo |
| Amazing Tater (USA) | DMG | 100,0 % ottimo | 99,2 % ottimo |
| America Oudan Ultra Quiz (Japan) | DMG | 100,5 % ottimo | 100,5 % ottimo |
| America Oudan Ultra Quiz Part 2 (Japan) | DMG | 100,3 % ottimo | 100,2 % ottimo |
| America Oudan Ultra Quiz Part 2 (Japan) (Rev 1) | DMG | 100,3 % ottimo | 100,2 % ottimo |
| America Oudan Ultra Quiz Part 3 (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| America Oudan Ultra Quiz Part 4 (Japan) | DMG | 100,3 % ottimo | 99,9 % ottimo |
| Amida (Japan) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Animal Breeder (Japan) | SGB | 100,0 % ottimo | 99,3 % ottimo |
| Animal Breeder 2 (Japan) | SGB | 99,9 % ottimo | 96,2 % buono |
| Animaniacs (SGB Enhanced) (Europa) | SGB | 100,0 % ottimo | 100,0 % ottimo |
| Animaniacs (USA) | SGB | 100,0 % ottimo | 100,0 % ottimo |
| Another Bible (Japan) | SGB | 100,0 % ottimo | 99,9 % ottimo |
| Anpfiff - Der RTL Fussball-Manager (Deutschland) | CGB | 93,4 % buono | 90,8 % giocabile |
| Ant Soldiers (Sachen) | DMG | 100,0 % ottimo | 99,5 % ottimo |
| Antz (Europa) | CGB | 100,0 % ottimo | 100,0 % ottimo |
| Antz Racing (Europa) | CGB | 99,1 % ottimo | 82,5 % giocabile |
| Antz World Sportz (Europa) | CGB | 92,1 % buono | 94,1 % buono |
| Aoki Densetsu Shoot! (Japan) | SGB | 100,0 % ottimo | 99,6 % ottimo |
| Arctic Zone (Sachen 4-in-1 Vol. 5) (Unl) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Aretha (Japan) | DMG | 100,1 % ottimo | 98,2 % ottimo |
| Aretha II (Japan) | DMG | 97,9 % buono | 90,9 % giocabile |
| Aretha III (Japan) | DMG | 90,4 % giocabile | 78,6 % limitato |
| Armorines - Project S.W.A.R.M. (Europa) | CGB | 96,9 % buono | 83,8 % giocabile |
| Asterix & Obelix (SGB Enhanced) (S) | SGB | 99,9 % ottimo | 99,8 % ottimo |
| Asterix & Obelix Contre Cesar (Europa) | CGB | 100,3 % ottimo | 94,1 % buono |
| Asterix (Europa) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Asterix - Search for Dogmatix (Europa) | CGB | 100,0 % ottimo | 96,2 % buono |
| Asteroids & Missile Command (USA) | SGB | 100,0 % ottimo | 99,9 % ottimo |
| Asteroids (USA) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Astro Rabby (Japan) | DMG | 100,3 % ottimo | 100,3 % ottimo |
| Atlantis - The Lost Empire (Europa, En/Es/It) | CGB | 99,2 % ottimo | 84,3 % giocabile |
| Atlantis - The Lost Empire (Europa, Fr/De/Nl) | CGB | 99,2 % ottimo | 84,2 % giocabile |
| Atomic Punk (USA) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Attack of the Killer Tomatoes (Japan) | DMG | 100,0 % ottimo | 99,6 % ottimo |
| Attack of the Killer Tomatoes (USA) | DMG | 100,2 % ottimo | 98,1 % ottimo |
| Austin Powers - Oh Behave (Europa) | CGB | 73,8 % limitato | 67,0 % limitato |
| Austin Powers - Welcome to My Underground Lair (Europa) | CGB | 82,7 % giocabile | 76,3 % limitato |
| Avenging Spirit (USA) | DMG | 100,0 % ottimo | 99,6 % ottimo |
| Ayakashi no Shiro (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Azure Dreams (Europa) | CGB | 96,9 % buono | 91,6 % giocabile |
| B.C. Kid (Europa) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| B.C. Kid 2 (Europa) | SGB | 100,1 % ottimo | 99,7 % ottimo |
| Babe and Friends (Europa) | CGB | 99,9 % ottimo | 99,4 % ottimo |
| Baby Felix - Halloween (Europa) | CGB | 99,0 % ottimo | 96,4 % buono |
| Baby T-Rex (Europa) | DMG | 100,0 % ottimo | 99,7 % ottimo |
| Backgammon (Europa) | CGB | 100,1 % ottimo | 100,0 % ottimo |
| Bakenou TV '94 (Japan) | SGB | 100,5 % ottimo | 100,3 % ottimo |
| Bakenou V3 (Japan) | DMG | 99,6 % ottimo | 99,5 % ottimo |
| Balloon Kid (USA/Europa) | DMG | 100,0 % ottimo | 99,3 % ottimo |
| Bamse (Sw) | DMG | 100,1 % ottimo | 99,7 % ottimo |
| Banishing Racer (Japan) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Barbie - Chasse au Tresor Sous-marine (Frankreich) | CGB | 80,3 % giocabile | 66,0 % limitato |
| Barbie - Game Girl (USA) | DMG | 100,0 % ottimo | 99,7 % ottimo |
| Barbie - Meeresabenteuer (Deutschland) | CGB | 80,3 % giocabile | 66,0 % limitato |
| Barbie - Ocean Discovery (Europa) | CGB | 80,3 % giocabile | 65,9 % limitato |
| Barbie - Pet Rescue (Europa) | CGB | 92,3 % buono | 88,4 % giocabile |
| Barca Total 2000 (Europa) | CGB | 98,6 % ottimo | 89,2 % giocabile |
| Bart no Survival Camp (Japan) | DMG | 100,1 % ottimo | 100,1 % ottimo |
| Baseball (Welt) | DMG | 100,1 % ottimo | 97,7 % buono |
| Baseball Kids (Japan) | DMG | 100,1 % ottimo | 99,3 % ottimo |
| Bases Loaded (USA) | DMG | 100,1 % ottimo | 99,3 % ottimo |
| Bataille Navale (Frankreich) | DMG | 100,3 % ottimo | 100,3 % ottimo |
| Batman - Return of the Joker (Japan) | DMG | 100,0 % ottimo | 97,1 % buono |
| Batman - Return of the Joker (USA) | DMG | 100,0 % ottimo | 97,1 % buono |
| Batman - The Animated Series (USA) | DMG | 100,0 % ottimo | 99,8 % ottimo |
| Batman - The Video Game (Welt) | DMG | 100,0 % ottimo | 99,8 % ottimo |
| Batman Forever (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Batman Forever (USA) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Batman of the Future - Return of the Joker (Europa) | CGB | 88,2 % giocabile | 78,6 % limitato |
| Battle Arena Toshinden (Europa) [512-Byte-Kopierer-Header entfernt] | DMG | 99,9 % ottimo | 97,3 % buono |
| Battle Arena Toshinden (Japan) | SGB | 99,9 % ottimo | 95,6 % buono |
| Battle Arena Toshinden (USA) | SGB | 99,9 % ottimo | 91,4 % giocabile |
| Battle Bull (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Battle Bull (USA) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Battle Crusher (Japan) | SGB | 100,0 % ottimo | 90,0 % giocabile |
| Battle Dodge Ball (Japan) | DMG | 100,1 % ottimo | 99,7 % ottimo |
| Battle of Kingdom (Japan) | DMG | 100,0 % ottimo | 99,1 % ottimo |
| Battle of Olympus, The (Europa) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Battle Pingpong (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Battle Space (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Battle Unit Zeoth (Japan) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Battle Unit Zeoth (USA) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Battle Zone & Super Breakout (USA) | SGB | 100,1 % ottimo | 89,1 % giocabile |
| BattleCity (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Battleship (USA) | DMG | 102,4 % ottimo | 98,5 % ottimo |
| BattleTanx (Europa) | CGB | 99,6 % ottimo | 99,3 % ottimo |
| Battletoads (Japan) | DMG | 100,0 % ottimo | 99,6 % ottimo |
| Battletoads (USA) | DMG | 100,0 % ottimo | 99,6 % ottimo |
| Battletoads Double Dragon - The Ultimate Team (Europa) | DMG | 100,0 % ottimo | 99,4 % ottimo |
| Battletoads Double Dragon - The Ultimate Team (USA) | DMG | 100,2 % ottimo | 92,8 % buono |
| Battletoads in Ragnarok's World (Europa) | DMG | 100,0 % ottimo | 97,2 % buono |
| Battletoads in Ragnarok's World (USA) | DMG | 100,0 % ottimo | 97,2 % buono |
| Beach Volleyball (Japan) | SGB | 100,1 % ottimo | 99,7 % ottimo |
| Beachn Ball (Europa) | CGB | 98,0 % ottimo | 91,3 % giocabile |
| Beast Fighter (Asia) (Unl) | DMG | 100,0 % ottimo | 99,4 % ottimo |
| Beast Fighter (Asia) (Unl) [b] | DMG | 100,0 % ottimo | 99,4 % ottimo |
| Beauty and the Beast - A Board Game Adventure (Europa) | CGB | 93,2 % buono | 91,1 % giocabile |
| Beavis and Butthead (USA) | DMG | 100,0 % ottimo | 99,7 % ottimo |
| Beethoven's 2nd (USA) | SGB | 100,0 % ottimo | 88,0 % giocabile |
| Beetlejuice (USA) | DMG | 100,0 % ottimo | 98,5 % ottimo |
| Benjamin Bluemchen - Ein Verrueckter Tag im Zoo (Deutschland) | CGB | 99,0 % ottimo | 95,7 % buono |
| Berlitz French Language Translator (USA) | DMG | 100,2 % ottimo | 100,2 % ottimo |
| Berlitz Spanish Language Translator (USA) | DMG | 100,2 % ottimo | 100,2 % ottimo |
| Berutomo Kurabu (Japan) | SGB | 101,4 % ottimo | 101,2 % ottimo |
| Best of the Best - Championship Karate (Europa) | DMG | 100,0 % ottimo | 93,0 % buono |
| Best of the Best - Championship Karate (USA) | DMG | 100,0 % ottimo | 93,1 % buono |
| Bibi Blocksberg - Im Bann der Hexenkugel (Deutschland) | CGB | 100,0 % ottimo | 98,9 % ottimo |
| Bibi und Tina - Fohlen Felix in Gefahr (Deutschland) | CGB | 99,9 % ottimo | 94,3 % buono |
| Bikkuri Nekketsu Shinkiroku! - Dokodemo Kin Medal (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Bill & Ted's Excellent Gameboy Adventure (USA/Europa) | DMG | 100,1 % ottimo | 100,1 % ottimo |
| Bill Elliott's NASCAR Fast Tracks (USA) | DMG | 98,2 % ottimo | 97,6 % buono |
| Bionic Battler (USA) | DMG | 100,1 % ottimo | 100,0 % ottimo |
| Bionic Commando (Europa) | DMG | 100,0 % ottimo | 99,6 % ottimo |
| Bionic Commando (Japan) | DMG | 100,0 % ottimo | 99,3 % ottimo |
| Bionic Commando (USA) | DMG | 100,0 % ottimo | 99,3 % ottimo |
| Bionic Commando - Elite Forces (USA/Australien) | CGB | 98,7 % ottimo | 98,6 % ottimo |
| Bishoujo Senshi Sailor Moon (Japan) | DMG | 100,2 % ottimo | 100,2 % ottimo |
| Bishoujo Senshi Sailor Moon R (Japan) | DMG | 100,5 % ottimo | 99,9 % ottimo |
| Black Bass - Lure Fishing (USA) | DMG | 101,4 % ottimo | 101,4 % ottimo |
| Black Forest Tale (Sachen 4-in-1 Vol. 6) (Unl) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Blades of Steel (Europa) | DMG | 100,0 % ottimo | 96,8 % buono |
| Blades of Steel (USA) | DMG | 100,0 % ottimo | 96,8 % buono |
| Blaster Master Boy (USA) | DMG | 100,0 % ottimo | 99,6 % ottimo |
| Blaster Master Jr. (Europa) | DMG | 100,0 % ottimo | 99,6 % ottimo |
| Block Kuzushi GB (Japan) | SGB | 100,3 % ottimo | 100,2 % ottimo |
| Blodia (Japan) | DMG | 100,3 % ottimo | 100,3 % ottimo |
| Blues Brothers, The (USA) | DMG | 100,2 % ottimo | 100,2 % ottimo |
| Blues Brothers, The - Jukebox Adventure (USA) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Bo Jackson Hit and Run (USA) | DMG | 100,2 % ottimo | 100,2 % ottimo |
| Bob the Builder - Fix It Fun (Europa, En/Fr/De/Es/Nl) | CGB | 99,4 % ottimo | 87,3 % giocabile |
| Bob the Builder - Fix it Fun (Europa, En/Fr/It) | CGB | 99,4 % ottimo | 87,2 % giocabile |
| Bob the Builder - Fix it Fun (Europa, En/Sv/No/Da/Fi) | CGB | 99,4 % ottimo | 87,4 % giocabile |
| Boggle Plus (USA) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Bokujou Monogatari GB (Japan) | SGB | 100,0 % ottimo | 99,2 % ottimo |
| Bokujou Monogatari GB (Japan) (SGB Enhanced) (NP) | SGB | 100,0 % ottimo | 99,8 % ottimo |
| Bokujou Monogatari GB (Rev 1) (SGB Enhanced) (Japan) | SGB | 100,0 % ottimo | 99,2 % ottimo |
| Bomb Disposer (Sachen 4-in-1 Vol. 6) (Unl) | DMG | 100,0 % ottimo | 99,8 % ottimo |
| Bomb Jack (USA) | DMG | 100,1 % ottimo | 100,1 % ottimo |
| Bomber Boy (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Bomber King - Scenario 2 (Japan) | DMG | 100,0 % ottimo | 99,6 % ottimo |
| Bomberman Collection (Japan) | SGB | 100,0 % ottimo | 99,8 % ottimo |
| Bomberman GB (Japan) | SGB | 100,2 % ottimo | 100,1 % ottimo |
| Bomberman GB (USA) | SGB | 99,7 % ottimo | 98,9 % ottimo |
| Bomberman GB 2 (Japan) | SGB | 99,7 % ottimo | 99,0 % ottimo |
| Bomberman GB 3 (Japan) | SGB | 100,2 % ottimo | 99,8 % ottimo |
| Bomberman Quest (Europa) | CGB | 99,6 % ottimo | 97,5 % buono |
| Bonk's Adventure (USA) | DMG | 100,0 % ottimo | 99,2 % ottimo |
| Bonk's Revenge (USA) | SGB | 100,1 % ottimo | 99,7 % ottimo |
| Booby Boys (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Boomer's Adventure in ASMIK World (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Boomer's Adventure in ASMIK World (USA) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Boomer's Adventure in ASMIK World 2 (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Boulder Dash (Japan) | DMG | 100,1 % ottimo | 93,9 % buono |
| Boulder Dash (USA) | DMG | 100,1 % ottimo | 94,7 % buono |
| Boxing (Japan) | DMG | 100,3 % ottimo | 99,8 % ottimo |
| Boxxle (USA) | DMG | 100,2 % ottimo | 100,2 % ottimo |
| Boxxle (USA/Europa) (Rev 1) | DMG | 100,2 % ottimo | 100,0 % ottimo |
| Boxxle 2 (USA) | DMG | 100,1 % ottimo | 100,0 % ottimo |
| Boy and His Blob, A - The Rescue of Princess Blobette (Europa) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Boy and His Blob, A - The Rescue of Princess Blobette (USA) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Brain Bender (Europa) | DMG | 100,0 % ottimo | 99,5 % ottimo |
| Brain Drain (Europa) | SGB | 100,1 % ottimo | 100,0 % ottimo |
| Brain Drain (Japan) | SGB | 100,1 % ottimo | 100,0 % ottimo |
| Brain Drain (USA) | SGB | 100,1 % ottimo | 100,0 % ottimo |
| Brainbender (USA) | DMG | 100,0 % ottimo | 99,5 % ottimo |
| Bram Stoker's Dracula (USA) | DMG | 100,0 % ottimo | 99,7 % ottimo |
| BreakThru! (USA) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Bubble Bobble (Europa) | CGB | 100,1 % ottimo | 99,9 % ottimo |
| Bubble Bobble (Japan) | DMG | 100,0 % ottimo | 99,8 % ottimo |
| Bubble Bobble (USA) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Bubble Bobble Jr. (Japan) | DMG | 100,0 % ottimo | 99,6 % ottimo |
| Bubble Bobble Part 2 (USA/Europa) | DMG | 100,0 % ottimo | 99,6 % ottimo |
| Bubble Ghost (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Bubble Ghost (USA) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Bubsy 2 (Europa) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Bubsy 2 (USA) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Bugs Bunny & Lola Bunny - Operation Carrots (Europa) | CGB | 100,1 % ottimo | 95,1 % buono |
| Bugs Bunny (USA) | DMG | 100,1 % ottimo | 98,6 % ottimo |
| Bugs Bunny - Crazy Castle 4 (Europa) | CGB | 98,8 % ottimo | 95,6 % buono |
| Bugs Bunny - Crazy Castle II (USA) | DMG | 101,8 % ottimo | 100,7 % ottimo |
| Bugs Bunny Collection (Japan) | SGB | 100,1 % ottimo | 100,1 % ottimo |
| Bugs Bunny Collection (Rev 1) (SGB Enhanced) (Japan) | SGB | 100,1 % ottimo | 100,1 % ottimo |
| Bugs Bunny et le Chateau des Catastrophes (Frankreich) | CGB | 98,8 % ottimo | 95,6 % buono |
| A Bugs Life (Europa) | CGB | 98,9 % ottimo | 97,7 % buono |
| Bundesliga Stars 2001 (Deutschland) | CGB | 86,1 % giocabile | 79,5 % limitato |
| Burai Fighter Deluxe (Japan) | DMG | 100,0 % ottimo | 99,2 % ottimo |
| Burai Fighter Deluxe (USA/Europa) | DMG | 100,1 % ottimo | 96,5 % buono |
| BurgerTime Deluxe (Welt) | DMG | 100,4 % ottimo | 100,3 % ottimo |
| Burning Paper (Japan) | DMG | 100,0 % ottimo | 99,7 % ottimo |
| Bust-A-Move 2 - Arcade Edition (USA) | DMG | 100,2 % ottimo | 99,5 % ottimo |
| Bust-A-Move 3 DX (USA) | DMG | 100,2 % ottimo | 100,1 % ottimo |
| Buster Brothers (USA) | DMG | 100,1 % ottimo | 90,7 % giocabile |
| Buzz Lightyear of Star Command (Deutschland) | CGB | 97,1 % buono | 97,7 % buono |
| Ca Da (Japan) | DMG | 100,0 % ottimo | 99,5 % ottimo |
| Cadillac II (Japan) | DMG | 100,1 % ottimo | 100,0 % ottimo |
| Caesars Palace (Europa) | DMG | 100,2 % ottimo | 100,2 % ottimo |
| Caesars Palace (Japan) | DMG | 100,6 % ottimo | 100,6 % ottimo |
| Caesars Palace (Rev 1) (USA) | DMG | 100,6 % ottimo | 100,6 % ottimo |
| Caesars Palace (USA) | DMG | 100,6 % ottimo | 100,6 % ottimo |
| Cannon Fodder (Europa) | CGB | 84,0 % giocabile | 76,4 % limitato |
| Capcom Quiz (Japan) | DMG | 100,2 % ottimo | 100,2 % ottimo |
| Captain America and the Avengers (USA) | DMG | 100,1 % ottimo | 99,2 % ottimo |
| Captain Knick-Knack (Sachen) | DMG | 157,1 % ottimo | 122,2 % ottimo |
| Captain Tsubasa (Japan) | SGB | 102,5 % ottimo | 89,2 % giocabile |
| Captain Tsubasa VS (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Card Game (Japan) | DMG | 100,1 % ottimo | 100,1 % ottimo |
| Carl Lewis Athletics 2000 (Europa) | CGB | 98,2 % ottimo | 95,3 % buono |
| Carmageddon (Deutschland) | CGB | 99,1 % ottimo | 97,1 % buono |
| Casino Funpak (USA) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Casper (Europa) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Casper (Europa, En/Es/It) | CGB | 99,6 % ottimo | 98,0 % ottimo |
| Casper (Europa, En/Fr/De) | CGB | 99,6 % ottimo | 98,0 % ottimo |
| Casper (USA) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Castelian (Europa) | DMG | 100,0 % ottimo | 99,7 % ottimo |
| Castelian (USA) | DMG | 100,0 % ottimo | 99,7 % ottimo |
| Castle Quest (USA) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Castlevania - Legends (USA) | SGB | 100,0 % ottimo | 99,9 % ottimo |
| Castlevania - The Adventure (USA) (Castlevania Anniversary Collection) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Castlevania Adventure, The (Europa) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Castlevania Adventure, The (USA) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Castlevania II - Belmont's Revenge (USA) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Castlevania II - Belmont's Revenge (USA/Europa) (Castlevania Anniversary Collection) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Catrap (USA) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Catwoman (Europa) | CGB | 99,7 % ottimo | 98,6 % ottimo |
| Catz - Your Virtual Petz Palz (Europa) | CGB | 79,8 % limitato | 72,2 % limitato |
| Cave Noire (Japan) | DMG | 100,3 % ottimo | 100,3 % ottimo |
| Centipede (Europa) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Centipede (Europa) | CGB | 100,0 % ottimo | 97,2 % buono |
| Centipede (USA) | DMG | 100,0 % ottimo | 99,8 % ottimo |
| Chacha Maru Panic (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Chachamaru Boukenki 3 - Abyss no Tou (Japan) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Chalvo 55 - Super Puzzle Action (Japan) | DMG | 100,9 % ottimo | 99,5 % ottimo |
| Championship Pool (USA) | DMG | 100,1 % ottimo | 99,4 % ottimo |
| Chase H.Q. (Japan) | DMG | 100,0 % ottimo | 87,5 % giocabile |
| Chase H.Q. (USA) | DMG | 100,0 % ottimo | 97,9 % buono |
| Chase H.Q. - Secret Police (USA) | CGB | 100,1 % ottimo | 100,0 % ottimo |
| Chessmaster, The (Europa) | DMG | 100,8 % ottimo | 100,5 % ottimo |
| Chessmaster, The (Japan) | DMG | 100,8 % ottimo | 100,5 % ottimo |
| Chessmaster, The (USA) (Rev 1) | DMG | 100,2 % ottimo | 100,2 % ottimo |
| Chessmaster, The (USA/Europa) | DMG | 100,2 % ottimo | 100,2 % ottimo |
| Chibi Maruko-chan - Maruko Deluxe Gekijou (Japan) | SGB | 100,1 % ottimo | 94,0 % buono |
| Chibi Maruko-chan - Okozukai Daisakusen (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Chibi Maruko-chan 2 - Deluxe Maruko World (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Chibi Maruko-chan 3 - Mezase! Game Taishou no Maki (Japan) | DMG | 100,0 % ottimo | 98,0 % ottimo |
| Chibi Maruko-chan 4 - Kore ga Nippon dayo! Ouji-sama (Japan) | DMG | 100,0 % ottimo | 95,6 % buono |
| Chiki Chiki Tengoku (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Chiki Race (Japan) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Choplifter II (Japan) | DMG | 100,0 % ottimo | 98,6 % ottimo |
| Choplifter II - Rescue & Survive (Europa) | DMG | 100,0 % ottimo | 98,6 % ottimo |
| Choplifter II - Rescue & Survive (USA) | DMG | 100,0 % ottimo | 98,6 % ottimo |
| Choplifter III (Europa) | DMG | 100,0 % ottimo | 91,6 % giocabile |
| Chuck Rock (USA) | DMG | 100,0 % ottimo | 99,6 % ottimo |
| Chuugaku Eijukugo 350 (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Chuugaku Eitango 1700 (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Cliffhanger (USA/Europa) | DMG | 100,1 % ottimo | 98,5 % ottimo |
| Colin McRae Rally (Europa) | CGB | 91,8 % giocabile | 70,6 % limitato |
| Collection Pocket (Japan) | SGB | 100,1 % ottimo | 100,0 % ottimo |
| College Slam (USA) | DMG | 100,1 % ottimo | 85,7 % giocabile |
| Command Master (Japan) | CGB | 80,3 % giocabile | 72,0 % limitato |
| Contra (Japan) | DMG | 100,1 % ottimo | 100,1 % ottimo |
| Contra (Welt) (Contra Anniversary Collection) | DMG | 100,1 % ottimo | 100,1 % ottimo |
| Contra - The Alien Wars (USA) | SGB | 100,1 % ottimo | 97,5 % buono |
| Contra Spirits (Japan) | SGB | 100,1 % ottimo | 97,6 % buono |
| Cool Ball (USA) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Cool Bricks (Europa) | CGB | 96,9 % buono | 95,9 % buono |
| Cool Hand (Europa) | DMG | 100,0 % ottimo | 94,5 % buono |
| Cool Hand (Europa) | CGB | 99,5 % ottimo | 98,1 % ottimo |
| Cool Hand (Fr/De) (Europa) | DMG | 100,0 % ottimo | 94,6 % buono |
| Cool Spot (Europa) | DMG | 100,0 % ottimo | 99,7 % ottimo |
| Cool Spot (USA) | DMG | 100,0 % ottimo | 99,7 % ottimo |
| Cool World (USA) | DMG | 99,9 % ottimo | 99,0 % ottimo |
| Cosmo Tank (Japan) | DMG | 100,7 % ottimo | 95,6 % buono |
| Cosmo Tank (USA) | DMG | 100,4 % ottimo | 99,4 % ottimo |
| Crayon Shin-Chan (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Crayon Shin-Chan 2 (Japan) | DMG | 100,1 % ottimo | 98,8 % ottimo |
| Crayon Shin-Chan 3 - Ora no Gokigen Athletic (Japan) | DMG | 100,0 % ottimo | 98,7 % ottimo |
| Crayon Shin-Chan 4 (Japan) | SGB | 100,3 % ottimo | 99,1 % ottimo |
| Crayon Shin-Chan 5 (Japan) | SGB | 100,0 % ottimo | 100,0 % ottimo |
| Crazy Bikers (Europa) | CGB | 94,6 % buono | 86,1 % giocabile |
| Crazy Burger (Sachen) | DMG | 100,1 % ottimo | 94,6 % buono |
| Croc (USA/Europa) | CGB | 99,7 % ottimo | 87,0 % giocabile |
| Croc 2 (USA/Europa) | CGB | 99,8 % ottimo | 97,1 % buono |
| Cross Country Racing (Europa) | CGB | 98,7 % ottimo | 98,4 % ottimo |
| Crystal Clear | CGB | 100,0 % ottimo | 99,9 % ottimo |
| Crystal Quest (USA) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Cult Jump (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Cult Master - Ultraman ni Miserarete (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Cutthroat Island (USA) | DMG | 100,0 % ottimo | 99,8 % ottimo |
| Cyber Formula GPX (Japan) | DMG | 100,0 % ottimo | 93,0 % buono |
| Cyraid (USA) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Daedalean Opus (USA) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Daffy Duck (SGB Enhanced) (USA/Europa) | SGB | 100,2 % ottimo | 98,9 % ottimo |
| Daffy Duck - The Marvin Missions (Europa) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Daffy Duck - The Marvin Missions (Japan) | SGB | 100,0 % ottimo | 98,7 % ottimo |
| Dai-2-Ji Super Robot Taisen G (Deutschland) | SGB | 88,8 % giocabile | 87,2 % giocabile |
| Daikatana (Europa, En/Fr/It) | CGB | 99,0 % ottimo | 97,5 % buono |
| Daikatana (Europa, Fr/De/Es) | CGB | 99,1 % ottimo | 97,6 % buono |
| Daisenryaku (Japan) | DMG | 100,2 % ottimo | 100,2 % ottimo |
| Dan Laser (Sachen) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Darkman (USA) | DMG | 100,0 % ottimo | 95,3 % buono |
| Darkwing Duck (Deutschland) | DMG | 100,1 % ottimo | 99,0 % ottimo |
| Darkwing Duck (Europa) | DMG | 100,1 % ottimo | 98,8 % ottimo |
| Darkwing Duck (S) | DMG | 100,1 % ottimo | 98,9 % ottimo |
| Darkwing Duck (USA) | DMG | 100,1 % ottimo | 98,9 % ottimo |
| Daruman Busters (Japan) | DMG | 100,0 % ottimo | 99,6 % ottimo |
| Das Geheimnis der Happy Hippo-Insel (Deutschland) | CGB | 74,5 % limitato | 61,8 % limitato |
| David Beckham Soccer (Europa) | CGB | 95,0 % buono | 93,9 % buono |
| Days of Thunder (USA) | DMG | 100,2 % ottimo | 97,2 % buono |
| Dead Heat Scramble (Japan) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Dead Heat Scramble (USA) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Deadly Skies (Europa) | CGB | 55,4 % appena giocabile | 50,4 % appena giocabile |
| Deep - Final Mission (Sachen) | DMG | 100,0 % ottimo | 97,6 % buono |
| Defender-Joust (USA) | SGB | 100,0 % ottimo | 99,7 % ottimo |
| Deja Vu I & II - The Casebooks of Ace Harding (Europa, En/Fr) | CGB | 100,0 % ottimo | 99,5 % ottimo |
| Deja Vu I & II - The Casebooks of Ace Harding (Europa, Fr/De) | CGB | 99,9 % ottimo | 99,5 % ottimo |
| Denki Blocks (Europa) | CGB | 96,4 % buono | 93,2 % buono |
| Dennis (Europa) | DMG | 100,0 % ottimo | 99,4 % ottimo |
| Dennis the Menace (USA) | DMG | 100,0 % ottimo | 99,4 % ottimo |
| Densha de Go! (Unl) | CGB | 97,9 % buono | 97,8 % buono |
| Der Koenig der Loewen - Simbas grosses Abenteuer (Deutschland) | CGB | 99,2 % ottimo | 84,0 % giocabile |
| Desert Strike - Return to the Gulf (Europa) | SGB | 99,9 % ottimo | 93,6 % buono |
| Desert Strike - Return to the Gulf (USA) | SGB | 99,9 % ottimo | 93,6 % buono |
| Dexterity (USA) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Dick Tracy (USA) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Die Maus - Verrueckte Olympiade (Deutschland) | CGB | 90,9 % giocabile | 80,5 % giocabile |
| Die Monster AG (Deutschland) | CGB | 99,4 % ottimo | 89,4 % giocabile |
| Die Original Moorhuhn Jagd (Deutschland) | CGB | 92,4 % buono | 85,8 % giocabile |
| Dig Dug (Europa) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Dig Dug (USA) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Dino Breeder (Japan) | SGB | 100,1 % ottimo | 95,2 % buono |
| Dino Breeder (Rev 1) (SGB Enhanced) (Japan) | SGB | 100,2 % ottimo | 97,4 % buono |
| Dino Breeder 2 (Japan) | SGB | 100,2 % ottimo | 96,1 % buono |
| Dinosaur (Europa) | CGB | 98,3 % ottimo | 93,6 % buono |
| Dinosaurus (USA) | CGB | 99,5 % ottimo | 98,6 % ottimo |
| Dirty Racing (Japan) | DMG | 100,0 % ottimo | 99,6 % ottimo |
| Disney's Mulan (USA) | SGB | 100,0 % ottimo | 92,5 % buono |
| Disneys Tarzan (Deutschland) | CGB | 98,6 % ottimo | 89,7 % giocabile |
| Diva Starz (Deutschland) | CGB | 92,7 % buono | 87,4 % giocabile |
| Diva Starz (Europa) | CGB | 83,1 % giocabile | 73,7 % limitato |
| Diva Starz (Frankreich) | CGB | 92,6 % buono | 86,4 % giocabile |
| DMG Gariba Boui (Japan) | SGB | 100,0 % ottimo | 100,0 % ottimo |
| Dodge Ball (Japan) | DMG | 100,1 % ottimo | 96,6 % buono |
| Dodge Boy (Japan) | DMG | 100,1 % ottimo | 85,0 % giocabile |
| Dodge Danpei (Japan) | DMG | 100,0 % ottimo | 95,3 % buono |
| Dogz - Your Virtual Petz Palz (Europa) | CGB | 79,7 % limitato | 72,9 % limitato |
| Donald Duck - Goin Quackers (Europa) | CGB | 99,2 % ottimo | 95,5 % buono |
| Donald Duck in Maui Mallard (USA) | DMG | 100,1 % ottimo | 97,2 % buono |
| Donkey Kong (SGB Enhanced) (UJ) | SGB | 100,3 % ottimo | 96,1 % buono |
| Donkey Kong (Welt) (Rev 1) (SGB Enhanced) | SGB | 100,3 % ottimo | 98,8 % ottimo |
| Donkey Kong Country (USA/Europa) | CGB | 99,2 % ottimo | 98,4 % ottimo |
| Donkey Kong Land (Japan) | SGB | 100,1 % ottimo | 99,6 % ottimo |
| Donkey Kong Land (USA) | SGB | 100,0 % ottimo | 92,4 % buono |
| Donkey Kong Land 2 (USA/Europa) | SGB | 100,0 % ottimo | 99,6 % ottimo |
| Donkey Kong Land III (Rev 1) (SGB Enhanced) (USA/Europa) | SGB | 100,0 % ottimo | 99,6 % ottimo |
| Donkey Kong Land III (USA) | SGB | 100,0 % ottimo | 99,6 % ottimo |
| Doraemon (Japan) | DMG | 100,0 % ottimo | 99,7 % ottimo |
| Doraemon 2 (Japan) | DMG | 100,6 % ottimo | 100,3 % ottimo |
| Doraemon DX 10 (Japan) | SGB | 100,0 % ottimo | 100,0 % ottimo |
| Doraemon Kart (Japan) | SGB | 100,0 % ottimo | 87,3 % giocabile |
| Doraemon no Study Boy 1 - Shou 1 Kokugo Kanji (Japan) | DMG | 100,3 % ottimo | 100,3 % ottimo |
| Doraemon no Study Boy 2 - Shou 1 Sansuu Keisan (Japan) | DMG | 100,3 % ottimo | 100,3 % ottimo |
| Doraemon no Study Boy 3 - Ku Ku Master (Japan) | DMG | 100,3 % ottimo | 100,0 % ottimo |
| Doraemon no Study Boy 4 - Shou ni Kokugo Kanji (Japan) | DMG | 100,2 % ottimo | 100,2 % ottimo |
| Doraemon no Study Boy 5 - Shou 2 Sansuu Keisan (Japan) | DMG | 101,0 % ottimo | 101,0 % ottimo |
| Doraemon no Study Boy 6 - Gakushuu Kanji Master 1006 (Japan) | DMG | 100,2 % ottimo | 100,2 % ottimo |
| Double Dragon (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Double Dragon (USA) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Double Dragon 2 (USA) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Double Dragon 3 (USA) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Double Dribble - 5 on 5 (USA) | DMG | 100,0 % ottimo | 95,0 % buono |
| Double Yakuman (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Double Yakuman 2 (Japan) | DMG | 100,7 % ottimo | 100,3 % ottimo |
| Double Yakuman Jr (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Doug - Le Grande Aventure (Frankreich) | CGB | 96,3 % buono | 96,5 % buono |
| Dougs Big Game (Deutschland) | CGB | 96,3 % buono | 96,3 % buono |
| Dougs Big Game (Europa) | CGB | 95,0 % buono | 94,8 % buono |
| Dr. Franken (Europa) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Dr. Franken (Japan) | DMG | 100,4 % ottimo | 99,2 % ottimo |
| Dr. Franken (USA) | DMG | 100,4 % ottimo | 99,2 % ottimo |
| Dr. Franken II (USA/Europa) | DMG | 100,0 % ottimo | 99,3 % ottimo |
| Dr. Mario (Welt) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Dr. Mario (Welt) (Rev 1) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Dracula - Crazy Vampire (Europa) | CGB | 100,0 % ottimo | 97,7 % buono |
| Dracula Densetsu (Japan) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Dracula Densetsu (Japan) (Castlevania Anniversary Collection) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Dracula Densetsu II (Japan) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Dracula Densetsu II (Japan) (Castlevania Anniversary Collection) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Dragon Ball Z - Gokuu Gekitouden (Japan) | SGB | 99,9 % ottimo | 99,8 % ottimo |
| Dragon Ball Z - Gokuu Hishouden (Japan) | SGB | 100,0 % ottimo | 99,1 % ottimo |
| Dragon Ball Z - Legendaere Superkaempfer (Deutschland) | CGB | 99,8 % ottimo | 99,8 % ottimo |
| Dragon Ball Z - Legendary Super Warriors (Europa) | CGB | 99,8 % ottimo | 99,8 % ottimo |
| Dragon Ball Z - Les Guerriers Legendaires (Frankreich) | CGB | 99,8 % ottimo | 99,8 % ottimo |
| Dragon Heart (Frankreich) | DMG | 100,1 % ottimo | 98,8 % ottimo |
| Dragon Heart (USA) | DMG | 100,0 % ottimo | 98,9 % ottimo |
| Dragon Quest Monsters (Deutschland) | CGB | 100,0 % ottimo | 98,6 % ottimo |
| Dragon Slayer Gaiden (Japan) | DMG | 100,1 % ottimo | 100,1 % ottimo |
| Dragon Slayer I (Japan) | DMG | 100,0 % ottimo | 99,4 % ottimo |
| Dragon Tail (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Dragon Tales - Dragon Wings (Europa) | CGB | 88,2 % giocabile | 71,3 % limitato |
| Dragon Warrior I & II (USA) | CGB | 98,6 % ottimo | 90,0 % giocabile |
| Dragon Warrior III (USA) | CGB | 99,8 % ottimo | 99,8 % ottimo |
| Dragon's Lair (Japan) | DMG | 100,2 % ottimo | 98,1 % ottimo |
| Dragon's Lair - The Legend (Europa) | DMG | 100,0 % ottimo | 99,4 % ottimo |
| Dragon's Lair - The Legend (USA) | DMG | 100,2 % ottimo | 98,2 % ottimo |
| Driver (Europa) | CGB | 99,9 % ottimo | 99,7 % ottimo |
| Dropzone (Europa) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Dropzone (USA) | CGB | 100,0 % ottimo | 99,7 % ottimo |
| Duck Adventures (Sachen 4-in-1 Vol. 1) (Unl) | DMG | 100,0 % ottimo | 99,3 % ottimo |
| Duck Tales (Europa) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Duck Tales (Japan) | DMG | 100,1 % ottimo | 99,6 % ottimo |
| Duck Tales (USA) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Duck Tales 2 (Europa) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Duck Tales 2 (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Duck Tales 2 (USA) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Duke Nukem (Europa) | CGB | 99,6 % ottimo | 85,5 % giocabile |
| The Dukes of Hazzard - Racing for Home (Europa, En/Fr/De) | CGB | 96,3 % buono | 84,3 % giocabile |
| Dungeonland (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| DX Bakenou (Japan) | DMG | 103,4 % ottimo | 103,4 % ottimo |
| DX Bakenou Z (Japan) | DMG | 100,3 % ottimo | 100,3 % ottimo |
| DX Bakenou Z (Japan) (Rev 1) | DMG | 100,3 % ottimo | 100,3 % ottimo |
| Dynablaster (Europa) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| E.T. - The Extra-Terrestrial - Escape from Planet Earth (Europa) | CGB | 99,6 % ottimo | 99,6 % ottimo |
| E.T. - The Extra-Terrestrial and the Cosmic Garden (Europa) | CGB | 96,7 % buono | 90,1 % giocabile |
| Earthworm Jim (Europa) | DMG | 100,3 % ottimo | 94,4 % buono |
| Earthworm Jim (USA) | DMG | 100,3 % ottimo | 94,4 % buono |
| Eijukugo Target 1000 (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Eitango Center 1500 (Japan) | DMG | 100,4 % ottimo | 100,4 % ottimo |
| Eitango Target 1900 (Japan) | DMG | 100,3 % ottimo | 100,3 % ottimo |
| Elevator Action (Japan) | DMG | 100,0 % ottimo | 99,6 % ottimo |
| Elevator Action (USA) | DMG | 100,0 % ottimo | 99,7 % ottimo |
| Elevator Action EX (Europa) | CGB | 98,9 % ottimo | 98,3 % ottimo |
| Elite Soccer (USA) | SGB | 100,1 % ottimo | 90,3 % giocabile |
| Elmo in Grouchland (Europa) | CGB | 86,6 % giocabile | 89,3 % giocabile |
| The Emperors New Groove (Europa) | CGB | 92,3 % buono | 78,5 % limitato |
| Emperors New Groove The E EnFrDeEsIt | CGB | 92,3 % buono | 78,5 % limitato |
| European Super League (Europa) | CGB | 75,4 % limitato | 66,1 % limitato |
| Evel Knievel (Europa) | CGB | 93,0 % buono | 78,9 % limitato |
| Exchanger (Japan) | SGB | 100,1 % ottimo | 99,9 % ottimo |
| Exodus - Journey to the Promised Land (USA) (Unl) | DMG | 100,0 % ottimo | 99,3 % ottimo |
| Explosive Brick '94 (Sachen) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Extra Bases! (USA) | DMG | 100,2 % ottimo | 97,4 % buono |
| Extreme Ghostbusters (Europa) | CGB | 99,5 % ottimo | 85,2 % giocabile |
| F-1 Boy (Japan) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| F-1 Race (Welt) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| F-1 Race (Welt) (Rev 1) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| F-1 Racing Championship (Europa) | CGB | 66,2 % limitato | 60,2 % limitato |
| F-1 Spirit (Japan) | DMG | 100,1 % ottimo | 100,0 % ottimo |
| F-1 World Grand Prix (USA) | CGB | 100,0 % ottimo | 99,9 % ottimo |
| F-1 World Grand Prix II (Europa) | CGB | 70,8 % limitato | 65,2 % limitato |
| F-15 Strike Eagle (USA) | DMG | 100,0 % ottimo | 97,5 % buono |
| The F.A. Premier League Stars 2001 (USA) | CGB | 99,9 % ottimo | 99,8 % ottimo |
| F1 Championship Season 2000 (Europa) | CGB | 94,9 % buono | 82,5 % giocabile |
| F1 Pole Position (USA/Europa) | DMG | 100,0 % ottimo | 99,4 % ottimo |
| F1 Racing Championship E EnFrDeEsIt | CGB | 66,2 % limitato | 60,2 % limitato |
| Faceball 2000 (USA) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Fairy Tale's Club (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Family Jockey (Japan) | DMG | 100,0 % ottimo | 99,7 % ottimo |
| Family Jockey 2 (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Famista (Japan) | DMG | 100,2 % ottimo | 97,3 % buono |
| Famista 2 (Japan) | DMG | 100,3 % ottimo | 96,4 % buono |
| Famista 3 (Japan) | DMG | 100,3 % ottimo | 97,2 % buono |
| Fastest Lap (UJ) | DMG | 101,7 % ottimo | 101,6 % ottimo |
| Fastest Lap (USA) | DMG | 101,7 % ottimo | 101,6 % ottimo |
| Felix the Cat (USA) | DMG | 100,1 % ottimo | 99,8 % ottimo |
| Ferrari - Grand Prix Challenge (Japan) | DMG | 100,0 % ottimo | 99,8 % ottimo |
| Ferrari - Grand Prix Challenge (USA) | DMG | 100,0 % ottimo | 95,1 % buono |
| Fidgetts, The (Japan) | DMG | 100,0 % ottimo | 99,6 % ottimo |
| Fidgetts, The (USA/Europa) | DMG | 100,0 % ottimo | 99,8 % ottimo |
| FIFA - Road to World Cup 98 (Rev 1) (SGB Enhanced) (Europa) | SGB | 100,0 % ottimo | 87,4 % giocabile |
| FIFA International Soccer (USA) | SGB | 100,0 % ottimo | 82,0 % giocabile |
| FIFA Soccer '96 (USA/Europa) | SGB | 100,1 % ottimo | 83,7 % giocabile |
| FIFA Soccer '97 (USA) [512-Byte-Kopierer-Header entfernt] | DMG | 99,9 % ottimo | 86,2 % giocabile |
| FIFA Soccer '98 - Road to the World Cup (USA) | SGB | 100,0 % ottimo | 87,4 % giocabile |
| Fighting Simulator 2in1 - Flying Warriors (USA) | DMG | 100,1 % ottimo | 99,3 % ottimo |
| Final Fantasy 4 (Unl) | DMG | 100,0 % ottimo | 98,8 % ottimo |
| Final Fantasy Adventure (USA) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Final Fantasy Adventure (Welt) (Collection of Mana) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Final Fantasy Legend II (USA) | DMG | 100,0 % ottimo | 98,6 % ottimo |
| Final Fantasy Legend II (Welt) (Collection of SaGa) | DMG | 100,0 % ottimo | 98,6 % ottimo |
| Final Fantasy Legend III (USA) | DMG | 100,0 % ottimo | 97,8 % buono |
| Final Fantasy Legend III (Welt) (Collection of SaGa) | DMG | 100,0 % ottimo | 97,8 % buono |
| Final Fantasy Legend, The (USA) | DMG | 100,0 % ottimo | 97,3 % buono |
| Final Fantasy Legend, The (Welt) (Collection of SaGa) | DMG | 100,0 % ottimo | 97,3 % buono |
| Final Reverse (Japan) | DMG | 100,3 % ottimo | 100,0 % ottimo |
| Fire Dragon (Unl) | DMG | 100,2 % ottimo | 100,0 % ottimo |
| Fire Fighter (USA) | DMG | 100,0 % ottimo | 99,7 % ottimo |
| Fish Dude (USA) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| The Fish Files (Europa) | CGB | 57,1 % appena giocabile | 43,7 % appena giocabile |
| Fist of the North Star (USA) | DMG | 100,1 % ottimo | 100,0 % ottimo |
| Fix & Foxi - Episode 1 Lupo (Europa) | CGB | 98,0 % ottimo | 90,6 % giocabile |
| Flappy Special (Japan) | DMG | 100,0 % ottimo | 99,4 % ottimo |
| Flash, The (USA) | DMG | 99,1 % ottimo | 84,4 % giocabile |
| Fleet Commander VS (Japan) | DMG | 100,3 % ottimo | 99,9 % ottimo |
| The Flintstones - Burgertime in Bedrock (Europa) | CGB | 97,5 % buono | 96,6 % buono |
| Flintstones, The (USA) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Flintstones, The - King Rock Treasure Island (USA) | DMG | 100,1 % ottimo | 99,0 % ottimo |
| Flipper & Lopaka E M10 | CGB | 99,6 % ottimo | 96,5 % buono |
| Flipull (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Flipull (Unl) [p2] | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Flipull (USA) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Football International (USA) | DMG | 100,5 % ottimo | 90,5 % giocabile |
| Foreman for Real (Japan) | DMG | 100,7 % ottimo | 100,7 % ottimo |
| Foreman for Real (USA) | DMG | 100,7 % ottimo | 100,7 % ottimo |
| Fort Boyard (Europa) | CGB | 98,8 % ottimo | 97,8 % buono |
| Fortified Zone (USA) | DMG | 100,1 % ottimo | 100,1 % ottimo |
| Frank Thomas' Big Hurt Baseball (USA) | DMG | 100,2 % ottimo | 99,9 % ottimo |
| Freestyle Scooter (Europa) | CGB | 82,0 % giocabile | 67,1 % limitato |
| Frisky Tom (Japan) | SGB | 100,0 % ottimo | 99,7 % ottimo |
| Frogger (Europa) | CGB | 100,1 % ottimo | 100,1 % ottimo |
| Frogger (USA) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| From TV Animation Slam Dunk - Gakeppuchi no Kesshou League (Japan) | SGB | 100,1 % ottimo | 100,0 % ottimo |
| From TV Animation Slam Dunk 2 - Zenkoku heno Tip Off (Japan) | SGB | 102,2 % ottimo | 94,6 % buono |
| From TV Animation Slam Dunk Limited Edition (Japan) | SGB | 101,4 % ottimo | 97,5 % buono |
| Frommer's Personal Organizer (USA) | DMG | 100,0 % ottimo | 99,6 % ottimo |
| Frommer's Travel Guide (USA) | DMG | 100,0 % ottimo | 97,4 % buono |
| Funny Field (Japan) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Fushigi na Blobby - Princess Blob o Tsukue! (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Fushigi no Dungeon - Fuurai no Shiren GB (Japan) | SGB | 100,8 % ottimo | 95,8 % buono |
| G1 King - 3 Biki no Yosouya (Japan) | DMG | 101,4 % ottimo | 101,4 % ottimo |
| Galaga & Galaxian (Europa) | SGB | 100,1 % ottimo | 100,0 % ottimo |
| Galaga & Galaxian (Japan) | SGB | 100,0 % ottimo | 100,0 % ottimo |
| Galaga & Galaxian (USA) | SGB | 100,1 % ottimo | 100,0 % ottimo |
| Game & Watch Gallery (Europa) | SGB | 100,7 % ottimo | 99,5 % ottimo |
| Game & Watch Gallery (SGB Enhanced) (USA) | SGB | 100,7 % ottimo | 99,5 % ottimo |
| Game & Watch Gallery (USA) | SGB | 100,7 % ottimo | 99,5 % ottimo |
| Game & Watch Gallery 2 (Japan) | SGB | 100,3 % ottimo | 100,1 % ottimo |
| Game Boy Controller Kensa Cartridge (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Game Boy Datenlogger 1 (Deutschland) (v1.0) (GBD1) (Unl) | CGB | 100,2 % ottimo | 99,5 % ottimo |
| Game Boy Digital Sampling Oscilloscope (Europa) (v3.6) (GBDSO) (Unl) | DMG | 100,0 % ottimo | 96,5 % buono |
| Game Boy Wars Turbo - Famitsu Version (SGB Enhanced) (Japan) | SGB | 100,0 % ottimo | 100,0 % ottimo |
| Game of Harmony, The (USA) | DMG | 98,5 % ottimo | 98,0 % ottimo |
| Gameboy Camera (USA/Europa) – **non supportato** | SGB | 107,7 % ottimo | 100,0 % ottimo |
| Gameboy Camera Gold - Zelda Edition (USA) – **non supportato** | SGB | 107,7 % ottimo | 100,0 % ottimo |
| Gameboy Gallery (Japan) | SGB | 103,3 % ottimo | 100,3 % ottimo |
| Gameboy Gallery (USA) | SGB | 100,0 % ottimo | 100,0 % ottimo |
| Gameboy Gallery 2 (A) | SGB | 100,7 % ottimo | 99,5 % ottimo |
| Gameboy Gallery 3 (A) | CGB | 100,3 % ottimo | 100,1 % ottimo |
| Gameboy Smart Card (CCL Copier) (Unl) | DMG | 0,0 % non giocabile | 0,0 % non giocabile |
| Gameboy Wars (Japan) | DMG | 100,1 % ottimo | 100,1 % ottimo |
| Gameboy Wars Turbo (Japan) | SGB | 100,0 % ottimo | 100,0 % ottimo |
| Gamera - Daikai Jukuchuu Kessen (Japan) | SGB | 99,4 % ottimo | 99,0 % ottimo |
| Games Frenzy (Europa) | CGB | 100,0 % ottimo | 99,9 % ottimo |
| Ganbare Goemon (Japan) | DMG | 100,0 % ottimo | 99,6 % ottimo |
| Ganbare Goemon 2 (Japan) | SGB | 100,0 % ottimo | 99,4 % ottimo |
| Ganbaruga (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Ganso!! Yancha Maru (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Garfield Labyrinth (Europa) | DMG | 100,2 % ottimo | 99,4 % ottimo |
| Gargoyle's Quest (Europa) (Rev 1) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Gargoyle's Quest - Ghosts'n Goblins (USA/Europa) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Gauntlet II (USA) | DMG | 100,0 % ottimo | 99,3 % ottimo |
| GB Basketball (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| GB Gamejack 16M Test Program (Unl) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| GB Gamejack 16M V2.00 (Unl) | DMG | 101,3 % ottimo | 100,7 % ottimo |
| GB Gamejack 64M (Unl) | DMG | 101,3 % ottimo | 100,7 % ottimo |
| GB Genjin (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| GB Genjin 2 (Japan) | SGB | 100,1 % ottimo | 98,4 % ottimo |
| GB Genjin Collection (Japan) | SGB | 100,0 % ottimo | 99,9 % ottimo |
| GB Genjin Land - Viva Chikkun Oukoku (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| GB Pachislot Hissyouhou Jr. (Japan) | DMG | 100,0 % ottimo | 99,3 % ottimo |
| GBKiss Mini Games (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Gear Works (USA) | DMG | 99,9 % ottimo | 90,3 % giocabile |
| Gem Gem (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Genjin Cottu (Japan) | SGB | 100,0 % ottimo | 99,9 % ottimo |
| Gensan 2 (Japan) | DMG | 100,0 % ottimo | 99,1 % ottimo |
| Gensan Quiz (Japan) | DMG | 100,1 % ottimo | 99,1 % ottimo |
| George Foreman's KO Boxing (USA) | DMG | 100,2 % ottimo | 88,5 % giocabile |
| Getaway, The (USA) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Gex - Enter the Gecko (USA, Europa) | CGB | 100,0 % ottimo | 89,0 % giocabile |
| Gex 3 - Deep Cover Gecko (Europa) | CGB | 78,5 % limitato | 68,3 % limitato |
| Ghostbusters II (Japan) | DMG | 100,0 % ottimo | 98,5 % ottimo |
| Ghostbusters II (USA/Europa) | DMG | 100,0 % ottimo | 98,8 % ottimo |
| Gift (Demo Version) (Europa) | CGB | 100,1 % ottimo | 99,7 % ottimo |
| Gift (Europa) | CGB | 100,0 % ottimo | 96,3 % buono |
| Gifty (Deutschland) | CGB | 100,0 % ottimo | 96,3 % buono |
| Ginga (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Go Go Ackman (Japan) | SGB | 100,0 % ottimo | 95,1 % buono |
| Go Go Hitchike (Japan) | SGB | 99,7 % ottimo | 99,4 % ottimo |
| Go! Go! Tank (Japan) | DMG | 100,1 % ottimo | 100,1 % ottimo |
| Go! Go! Tank (USA) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Goal! (Europa) | DMG | 100,2 % ottimo | 88,9 % giocabile |
| Goal! (USA) | DMG | 100,2 % ottimo | 89,0 % giocabile |
| God Medicine (Japan) | DMG | 100,0 % ottimo | 98,4 % ottimo |
| God Medicine FB (Japan) | SGB | 100,0 % ottimo | 98,3 % ottimo |
| Godzilla (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Godzilla (USA) | DMG | 100,3 % ottimo | 100,1 % ottimo |
| Godzilla - The Series (Europa) | CGB | 99,7 % ottimo | 84,6 % giocabile |
| Godzilla - The Series - Monster Wars (Europa) | CGB | 99,6 % ottimo | 87,6 % giocabile |
| Gojira (Japan) | DMG | 99,7 % ottimo | 99,1 % ottimo |
| Gold and Glory - The Road to El Dorado (Europa) | CGB | 99,5 % ottimo | 99,2 % ottimo |
| Golden Goal (Deutschland) | CGB | 72,2 % limitato | 62,7 % limitato |
| Golden Goal (Europa) | CGB | 71,8 % limitato | 62,2 % limitato |
| Golf (Welt) | DMG | 100,1 % ottimo | 100,1 % ottimo |
| Golf Classic (USA) | SGB | 100,0 % ottimo | 90,8 % giocabile |
| Goukaku Boy GOLD - Shikakui Atama o Maruku Suru - Joushiki no Sho (IE Institute) (Japan) | DMG | 100,0 % ottimo | 91,0 % giocabile |
| Goukaku Boy GOLD - Shikakui Atama o Maruku Suru - Joushiki no Sho (Imagineer) (Japan) | DMG | 100,0 % ottimo | 90,2 % giocabile |
| Goukaku Boy GOLD - Shikakui Atama o Maruku Suru - Kanji no Tatsujin (Imagineer) (Japan) | DMG | 100,0 % ottimo | 97,0 % buono |
| Goukaku Boy GOLD - Shikakui Atama o Maruku Suru - Kanji no Tatsujin (Japan) (IE Institute) | DMG | 100,0 % ottimo | 97,0 % buono |
| Goukaku Boy GOLD - Shikakui Atama o Maruku Suru - Keisan no Tatsujin (Imagineer) (Japan) | DMG | 100,0 % ottimo | 97,1 % buono |
| Goukaku Boy GOLD - Shikakui Atama o Maruku Suru - Keisan no Tatsujin (Japan) (IE Institute) | DMG | 100,0 % ottimo | 97,0 % buono |
| Goukaku Boy GOLD - Shikakui Atama o Maruku Suru - Zukei no Tatsujin (Japan) | DMG | 100,0 % ottimo | 97,5 % buono |
| Goukaku Boy Series - Gakken - Yojijukugo 288 (Japan) | DMG | 102,1 % ottimo | 101,7 % ottimo |
| Goukaku Boy Series - Shikakui Atama o Maruku Suru - Kokugo Battle Hen (IE Institute) (Japan) | DMG | 100,2 % ottimo | 99,6 % ottimo |
| Goukaku Boy Series - Shikakui Atama o Maruku Suru - Kokugo Battle Hen (Imagineer) (Japan) | DMG | 100,2 % ottimo | 98,6 % ottimo |
| Goukaku Boy Series - Shikakui Atama o Maruku Suru - Rika Battle Hen (IE Institute) (Japan) | DMG | 100,6 % ottimo | 99,2 % ottimo |
| Goukaku Boy Series - Shikakui Atama o Maruku Suru - Rika Battle Hen (Imagineer) (Japan) | DMG | 100,6 % ottimo | 99,1 % ottimo |
| Goukaku Boy Series - Shikakui Atama o Maruku Suru - Sansuu Battle Hen (IE Institute) (Japan) | DMG | 100,6 % ottimo | 100,5 % ottimo |
| Goukaku Boy Series - Shikakui Atama o Maruku Suru - Sansuu Battle Hen (Imagineer) (Japan) | DMG | 100,6 % ottimo | 100,5 % ottimo |
| Goukaku Boy Series - Shikakui Atama o Maruku Suru - Shakai Battle Hen (IE Institute) (Japan) | DMG | 100,8 % ottimo | 97,6 % buono |
| Goukaku Boy Series - Shikakui Atama o Maruku Suru - Shakai Battle Hen (Imagineer) (Japan) | DMG | 100,8 % ottimo | 97,5 % buono |
| Goukaku Boy Series - Shikakui Atama o Maruku Suru - Suuji de Asobou Sansuu Hen (Rev 1) (Japan) | DMG | 101,3 % ottimo | 100,9 % ottimo |
| Gourmet Paradise (USA) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Gradius - The Interstellar Assault (USA) | DMG | 100,0 % ottimo | 99,3 % ottimo |
| Grand Prix (USA/Europa) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Grand Theft Auto (Europa) | CGB | 83,4 % giocabile | 83,0 % giocabile |
| Grand Theft Auto 2 (Europa) | CGB | 68,6 % limitato | 60,3 % limitato |
| Great Greed (USA) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Gremlins 2 - The New Batch (Welt) | DMG | 100,0 % ottimo | 99,6 % ottimo |
| Gremlins Unleashed (Europa) | CGB | 99,1 % ottimo | 99,0 % ottimo |
| The Grinch (Europa) | CGB | 100,0 % ottimo | 99,4 % ottimo |
| Gurander Musashi RV (Japan) | SGB | 99,8 % ottimo | 99,6 % ottimo |
| Gute Zeiten Schlechte Zeiten Quiz (Deutschland) | CGB | 99,8 % ottimo | 98,8 % ottimo |
| Hal Wrestling (USA) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Halloween Racer (Europa) | CGB | 79,3 % limitato | 63,5 % limitato |
| Hammerin' Harry - Ghost Building Company (Japan) | DMG | 99,7 % ottimo | 98,8 % ottimo |
| Hammerin' Harry - Ghost Building Company (USA) | DMG | 99,7 % ottimo | 98,7 % ottimo |
| Hamtaro - Ham-Hams Unite (Europa) | CGB | 99,9 % ottimo | 94,9 % buono |
| Harvest Moon (Deutschland) | CGB | 99,5 % ottimo | 99,5 % ottimo |
| Harvest Moon (Europa) | CGB | 99,5 % ottimo | 99,5 % ottimo |
| Harvest Moon 2 GBC (Deutschland) | CGB | 98,7 % ottimo | 97,0 % buono |
| Harvest Moon 2 GBC (Europa) | CGB | 98,7 % ottimo | 97,1 % buono |
| Harvest Moon GB (USA) | SGB | 99,6 % ottimo | 98,9 % ottimo |
| Hatris (USA) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Hayaosi Kuizu - The King of Quiz (Japan) | SGB | 100,1 % ottimo | 99,3 % ottimo |
| Head On (Japan) | DMG | 100,5 % ottimo | 100,5 % ottimo |
| Heavyweight Championship Boxing (USA) | DMG | 100,1 % ottimo | 99,8 % ottimo |
| Heiankyo Alien (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Heiankyo Alien (USA) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Hercules (USA) | SGB | 99,9 % ottimo | 96,4 % buono |
| Hercules - The Legendary Journeys (USA) | CGB | 97,6 % buono | 79,9 % limitato |
| Hercules Eikou (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Heroes of Might and Magic (Europa) | CGB | 94,5 % buono | 91,0 % giocabile |
| Higashio Osamu Kanshuu Pro Yakyuu Stadium '91 (Japan) | DMG | 100,0 % ottimo | 95,9 % buono |
| Higashio Osamu Kanshuu Pro Yakyuu Stadium '92 (Japan) | DMG | 100,1 % ottimo | 95,0 % buono |
| High Stakes Gambling (USA) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Hinsyutu Eibunpo (Japan) | DMG | 101,4 % ottimo | 101,1 % ottimo |
| Hiryuu Gaiden (Japan) | DMG | 100,1 % ottimo | 99,3 % ottimo |
| Hit the Ice (USA/Europa) | DMG | 100,1 % ottimo | 95,8 % buono |
| Hitoride Dekirumon - Cooking Densetsu (Japan) | DMG | 100,1 % ottimo | 100,0 % ottimo |
| Hoi Hoi - Gameboy Ban (Japan) | DMG | 100,2 % ottimo | 100,1 % ottimo |
| Hokuto no Ken - Fist of the North Star (Japan) | DMG | 100,1 % ottimo | 100,0 % ottimo |
| Hollywood Pinball (Europa) | CGB | 98,3 % ottimo | 98,0 % ottimo |
| Holy Magic Century (Europa) | CGB | 100,1 % ottimo | 100,1 % ottimo |
| Home Alone (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Home Alone (USA) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Home Alone 2 (USA) [512-Byte-Kopierer-Header entfernt] | DMG | 100,1 % ottimo | 100,1 % ottimo |
| Hon Shougi (Japan) | SGB | 100,0 % ottimo | 99,5 % ottimo |
| Hong Kong (Japan) | DMG | 100,2 % ottimo | 100,2 % ottimo |
| Honmei Boy (Japan) | DMG | 102,2 % ottimo | 102,2 % ottimo |
| Hook (Europa) | DMG | 100,2 % ottimo | 98,3 % ottimo |
| Hook (Japan) | DMG | 100,2 % ottimo | 100,2 % ottimo |
| Hook (USA) | DMG | 100,2 % ottimo | 100,2 % ottimo |
| Hoshi no Kirby (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Hoshi no Kirby (Rev 1) (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Hoshi no Kirby 2 (SGB Enhanced) (Japan) | SGB | 100,0 % ottimo | 99,6 % ottimo |
| Houghton Mifflin Spell Checker and Calculator (USA) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Hudson Hawk (Japan) | DMG | 100,0 % ottimo | 99,5 % ottimo |
| Hudson Hawk (USA) | DMG | 100,0 % ottimo | 95,5 % buono |
| Hugo (Europa) | SGB | 101,5 % ottimo | 100,0 % ottimo |
| Hugo - Black Diamond Fever E M11 | CGB | 99,3 % ottimo | 96,1 % buono |
| Hugo - The Evil Mirror (Europa) | CGB | 99,5 % ottimo | 96,3 % buono |
| Hugo 2 (Deutschland) | DMG | 100,1 % ottimo | 99,7 % ottimo |
| Hugo 2.5 (Deutschland) | CGB | 86,2 % giocabile | 81,2 % giocabile |
| Humans, The (Europa) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Humans, The (USA) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Hunchback of Notre Dame, The - Topsy Turvy Games (USA) | SGB | 92,5 % buono | 80,9 % giocabile |
| Hunt for Red October, The (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Hunt for Red October, The (USA) | DMG | 100,1 % ottimo | 98,6 % ottimo |
| Hype - The Time Quest (Europa) (M8) | CGB | 99,3 % ottimo | 93,8 % buono |
| Hyper Black Bass '95 (Japan) | DMG | 100,1 % ottimo | 99,8 % ottimo |
| Hyper Black Bass (Japan) | DMG | 100,1 % ottimo | 99,8 % ottimo |
| Hyper Dunk (USA) | DMG | 100,0 % ottimo | 95,0 % buono |
| Hyper Lode Runner (Welt) (Rev 1) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Ikari no Yousai (Japan) | DMG | 100,1 % ottimo | 100,0 % ottimo |
| Ikari no Yousai 2 (Japan) | DMG | 100,0 % ottimo | 99,8 % ottimo |
| In Your Face (USA) | DMG | 100,3 % ottimo | 99,9 % ottimo |
| Incredible Crash Dummies, The (USA) | DMG | 100,0 % ottimo | 99,7 % ottimo |
| Indiana Jones and the Last Crusade (Japan) | DMG | 100,0 % ottimo | 92,9 % buono |
| Indiana Jones and the Last Crusade (USA/Europa) | DMG | 100,0 % ottimo | 92,9 % buono |
| InfoGenius Systems - Personal Organizer with Phone Book (Europa) | DMG | 100,0 % ottimo | 99,6 % ottimo |
| Initial D Gaiden (Japan) | SGB | 100,0 % ottimo | 99,5 % ottimo |
| Inspector Gadget - Operation Madkactus (Europa) | CGB | 98,0 % ottimo | 80,0 % giocabile |
| International Karate (Europa) | CGB | 68,0 % limitato | 69,6 % limitato |
| International Superstar Soccer '99 (USA) | CGB | 100,0 % ottimo | 84,2 % giocabile |
| International Superstar Soccer (USA) | SGB | 100,0 % ottimo | 88,2 % giocabile |
| International Superstar Soccer 2000 (Europa) | CGB | 82,9 % giocabile | 71,0 % limitato |
| International Track & Field (Europa) | CGB | 99,2 % ottimo | 97,7 % buono |
| International Track & Field - Summer Games (Europa) | CGB | 101,5 % ottimo | 94,3 % buono |
| Iron League (Japan) | DMG | 100,0 % ottimo | 97,9 % buono |
| Ironman - X-O Manowar in Heavy Metal (USA) | SGB | 100,1 % ottimo | 99,5 % ottimo |
| Ishido (USA) | DMG | 100,0 % ottimo | 96,7 % buono |
| Ishidou (Japan) | DMG | 100,0 % ottimo | 98,0 % ottimo |
| Itchy & Scratchy - Miniature Golf Madness (USA) | DMG | 100,0 % ottimo | 97,4 % buono |
| Itsudemo Nyanto Wonderful (Japan) | SGB | 100,0 % ottimo | 100,0 % ottimo |
| J.Cup Soccer (Japan) | DMG | 100,2 % ottimo | 89,2 % giocabile |
| J.League Big Wave Soccer (Japan) | SGB | 99,5 % ottimo | 93,2 % buono |
| J.League Fighting Soccer (Japan) | DMG | 100,4 % ottimo | 100,4 % ottimo |
| J.League Live '95 (Japan) | SGB | 100,0 % ottimo | 100,0 % ottimo |
| J.League Supporter Soccer (Japan) | SGB | 100,0 % ottimo | 99,8 % ottimo |
| J.League Winning Goal (Japan) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Jack Nicklaus Golf (Frankreich) | DMG | 100,2 % ottimo | 100,1 % ottimo |
| Jack Nicklaus Golf (USA) | DMG | 100,1 % ottimo | 100,1 % ottimo |
| James Bond 007 (SGB Enhanced) (USA/Europa) | SGB | 100,2 % ottimo | 100,2 % ottimo |
| Jankenman (Japan) | DMG | 100,0 % ottimo | 98,7 % ottimo |
| Janshirou (Japan) | DMG | 100,1 % ottimo | 100,1 % ottimo |
| Janshirou 2 (Japan) | DMG | 100,1 % ottimo | 100,1 % ottimo |
| Jantaku Boy (Japan) | DMG | 100,2 % ottimo | 96,9 % buono |
| Jay und Die Spielzeugdiebe (Deutschland) | CGB | 100,0 % ottimo | 98,4 % ottimo |
| Jeep Jamboree (USA) | DMG | 100,0 % ottimo | 97,4 % buono |
| Jelly Boy (USA) | DMG | 100,1 % ottimo | 99,9 % ottimo |
| Jeopardy! (USA) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Jeopardy! - Platinum Edition (SGB Enhanced) (USA) | SGB | 100,0 % ottimo | 100,0 % ottimo |
| Jeopardy! - Sports Edition (USA) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Jeopardy! - Teen Tournament (USA) | SGB | 100,0 % ottimo | 100,0 % ottimo |
| Jetsons, The (USA) | DMG | 100,0 % ottimo | 99,4 % ottimo |
| Jida Igeki (Japan) | DMG | 101,6 % ottimo | 101,6 % ottimo |
| Jikuu Senki Mu (Japan) | DMG | 100,1 % ottimo | 98,9 % ottimo |
| Jim Henson's Bear in the Big Blue House (Europa) | CGB | 59,9 % appena giocabile | 52,1 % appena giocabile |
| Jim Hensons Muppets (Europa) | CGB | 98,5 % ottimo | 94,2 % buono |
| Jimmy Connors Tennis (Japan) | DMG | 100,0 % ottimo | 98,0 % ottimo |
| Jimmy Connors Tennis (USA) | DMG | 100,0 % ottimo | 98,0 % ottimo |
| Jimmy White's Cueball (Europa) | CGB | 97,3 % buono | 96,7 % buono |
| Jinsei (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Jinsei Game (Japan) | SGB | 100,1 % ottimo | 99,9 % ottimo |
| Jissen Mahjong Kyoshitsu (Japan) | SGB | 101,5 % ottimo | 100,8 % ottimo |
| Joe & Mac (USA) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Joe & Mac - Caveman Ninja (Europa) | DMG | 100,2 % ottimo | 95,8 % buono |
| Jordan vs Bird - One-on-One (Japan) | DMG | 100,0 % ottimo | 92,3 % buono |
| Jordan vs Bird - One-on-One (USA) | DMG | 100,0 % ottimo | 92,3 % buono |
| Joshua & the Battle of Jericho (USA) (Unl) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Judge Dredd (Japan) | DMG | 100,0 % ottimo | 99,5 % ottimo |
| Judge Dredd (USA) | DMG | 100,0 % ottimo | 99,6 % ottimo |
| The Jungle Book - Mowglis Wild Adventure (Europa) | CGB | 91,7 % giocabile | 82,9 % giocabile |
| Jungle Book, The (USA) | DMG | 100,0 % ottimo | 99,7 % ottimo |
| Jungle Strike (Europa) | DMG | 100,2 % ottimo | 100,1 % ottimo |
| Jungle Strike (USA) | DMG | 100,2 % ottimo | 100,1 % ottimo |
| Jungle Wars (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Jurassic Boy 2 (Europa) | CGB | 100,1 % ottimo | 98,6 % ottimo |
| Jurassic Park (Europa) | DMG | 100,0 % ottimo | 99,6 % ottimo |
| Jurassic Park (USA) | DMG | 100,1 % ottimo | 88,5 % giocabile |
| Jurassic Park - Lost World, The (USA) | SGB | 100,0 % ottimo | 99,6 % ottimo |
| Jurassic Park 2 - The Chaos Continues (USA/Europa) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Jurassic Park 3 (Unl) | DMG | 100,1 % ottimo | 97,7 % buono |
| Kachiu Mayoso Keiba Kizoku Ex '94 (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Kachiu Mayoso Keiba Kizoku Ex '95 (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Kaeptn Blaubaer - Die verrueckte Schatzsuche (Deutschland) | CGB | 98,2 % ottimo | 97,6 % buono |
| Kaeruno Tameni (Japan) | DMG | 100,2 % ottimo | 95,3 % buono |
| Kaguyahime (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Kaisen Game - Radarmission (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Kandume Monsters (Japan) | SGB | 87,0 % giocabile | 80,7 % giocabile |
| Kanjiro (Japan) | SGB | 96,5 % buono | 96,1 % buono |
| Kanyoku Kotowaza 210 (Japan) | DMG | 102,0 % ottimo | 101,6 % ottimo |
| Karamucho Ziken (Japan) | SGB | 97,9 % buono | 97,6 % buono |
| Kaseki Reborn (Japan) | SGB | 96,7 % buono | 96,3 % buono |
| Kaseki Sousei Reborn (Japan) (Rev 1) (SGB Enhanced) | SGB | 96,7 % buono | 96,3 % buono |
| Kattobi Road (Japan) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Kawa no Nushi Tsuri 3 (Japan) | SGB | 99,8 % ottimo | 88,7 % giocabile |
| Keep the Balance (Europa) | CGB | 91,4 % giocabile | 73,2 % limitato |
| Keiba Kizoku (Japan) | DMG | 100,0 % ottimo | 99,1 % ottimo |
| Keitai Keiba 8 Special (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Ken Griffey Jr. Presents Major League Baseball (USA) | SGB | 100,2 % ottimo | 90,8 % giocabile |
| KendanAndTheGemOfEru | DMG | 100,0 % ottimo | 99,4 % ottimo |
| Kesamaru (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Kick Boxing, The (Japan) | DMG | 100,1 % ottimo | 86,2 % giocabile |
| Kid Dracula (USA) | DMG | 100,0 % ottimo | 95,3 % buono |
| Kid Icarus - Of Myths and Monsters (USA/Europa) | DMG | 100,2 % ottimo | 99,0 % ottimo |
| Killer Instinct (USA) | SGB | 100,3 % ottimo | 86,6 % giocabile |
| King James Bible (USA) (Unl) | DMG | 100,3 % ottimo | 100,3 % ottimo |
| King of Fighters '95, The (SGB Enhanced) (Europa) | SGB | 100,1 % ottimo | 99,1 % ottimo |
| King of Fighters '95, The (USA) | SGB | 100,1 % ottimo | 99,5 % ottimo |
| King of Fighters 98, The (Unl) | SGB | 100,5 % ottimo | 95,4 % buono |
| King of Fighters, The - Heat of Battle (SGB Enhanced) (Europa) | SGB | 100,2 % ottimo | 99,2 % ottimo |
| King of the Zoo (Japan) | DMG | 100,1 % ottimo | 99,9 % ottimo |
| Kingdom Crusade (USA) | DMG | 100,5 % ottimo | 99,2 % ottimo |
| Kingyo Chuuihou! 2 (Japan) | DMG | 100,0 % ottimo | 99,8 % ottimo |
| Kinin Koumaroku Oni (Japan) (Rev 1) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Kinnikuman DM (Japan) | DMG | 100,1 % ottimo | 100,1 % ottimo |
| Kira Kira Kids (Japan) | SGB | 100,0 % ottimo | 100,0 % ottimo |
| Kirby - Tilt n Tumble (USA) | CGB | 99,3 % ottimo | 85,6 % giocabile |
| Kirby no Block Ball (SGB Enhanced) (Japan) | SGB | 100,0 % ottimo | 99,8 % ottimo |
| Kirby no Pinball (Japan) | DMG | 102,1 % ottimo | 102,1 % ottimo |
| Kirby's Block Ball (USA) | SGB | 99,4 % ottimo | 99,2 % ottimo |
| Kirby's Dream Land (USA/Europa) | DMG | 100,0 % ottimo | 99,0 % ottimo |
| Kirby's Dream Land 2 (USA) | SGB | 100,0 % ottimo | 99,6 % ottimo |
| Kirby's Pinball Land (USA) | DMG | 103,1 % ottimo | 103,1 % ottimo |
| Kirby's Star Stacker (USA) | SGB | 100,0 % ottimo | 100,0 % ottimo |
| Kirikou (Europa) | CGB | 99,5 % ottimo | 99,3 % ottimo |
| Kitarou (Japan) | SGB | 100,0 % ottimo | 99,8 % ottimo |
| Kitchin Panic (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Kiteretu Zyuraki (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Klax (Japan) | DMG | 100,1 % ottimo | 100,1 % ottimo |
| Klax (USA) | DMG | 100,1 % ottimo | 100,0 % ottimo |
| Klustar (Europa) | CGB | 100,1 % ottimo | 100,1 % ottimo |
| Knight Quest (Japan) | DMG | 100,3 % ottimo | 100,2 % ottimo |
| Knight Quest (USA) | DMG | 100,3 % ottimo | 100,2 % ottimo |
| Koi Wa Kakehiki (Japan) | DMG | 100,2 % ottimo | 100,2 % ottimo |
| Kokiatsu Boy (Japan) | SGB | 100,1 % ottimo | 99,3 % ottimo |
| Konami Basketball (Japan) | DMG | 100,0 % ottimo | 95,1 % buono |
| Konami Collection 1 (Japan) | SGB | 100,3 % ottimo | 99,4 % ottimo |
| Konami Collection 2 (Japan) | SGB | 100,1 % ottimo | 97,0 % buono |
| Konami Collection 3 (Japan) | SGB | 100,0 % ottimo | 99,8 % ottimo |
| Konami Collection 4 (Japan) | SGB | 100,1 % ottimo | 99,4 % ottimo |
| Konami GB Collection Vol.1 (Europa) | CGB | 100,0 % ottimo | 99,4 % ottimo |
| Konami GB Collection Vol.2 (Europa) | CGB | 99,9 % ottimo | 98,9 % ottimo |
| Konami GB Collection Vol.3 (Europa) | CGB | 72,7 % limitato | 70,3 % limitato |
| Konami GB Collection Vol.4 (Europa) | CGB | 99,8 % ottimo | 99,0 % ottimo |
| Konami Golf (Europa) | DMG | 101,5 % ottimo | 99,3 % ottimo |
| Konami Golf (Japan) | DMG | 101,5 % ottimo | 98,9 % ottimo |
| Konami Ice Hockey (Japan) | DMG | 100,0 % ottimo | 98,9 % ottimo |
| Konami Sports (Japan) | DMG | 100,0 % ottimo | 98,8 % ottimo |
| Konami Winter Games (Europa) | CGB | 94,2 % buono | 92,7 % buono |
| Konchuu Hakase (Japan) | SGB | 100,0 % ottimo | 98,2 % ottimo |
| Konchuu Hakase (Rev 1) (SGB Enhanced) (Japan) | SGB | 100,0 % ottimo | 98,2 % ottimo |
| Korodice (Japan) | DMG | 100,0 % ottimo | 99,3 % ottimo |
| Koukou Nyuushi Deru Jun - Kanji Mondai no Seifuku (Japan) | DMG | 102,2 % ottimo | 101,0 % ottimo |
| Koukou Nyuushi Rika - Anki Point 250 (Japan) | DMG | 101,4 % ottimo | 101,0 % ottimo |
| Krusty World (Japan) | DMG | 100,0 % ottimo | 99,8 % ottimo |
| Kumano Putaru (Japan) | SGB | 100,1 % ottimo | 100,0 % ottimo |
| Kung-Fu Master (USA) | DMG | 100,1 % ottimo | 100,0 % ottimo |
| Kwirk (USA/Europa) | DMG | 100,1 % ottimo | 97,4 % buono |
| Kyorochan Land (Japan) | DMG | 100,0 % ottimo | 99,7 % ottimo |
| Kyoudai Jingi (Japan) | DMG | 100,0 % ottimo | 99,6 % ottimo |
| La Sa Ma Chuan Qi - Story of Lasama (Unlicensed) [Fixed] | DMG | non giocabile | non giocabile |
| La Sa Ma Chuan Qi - Story of Lasama (Unlicensed) [Raw Dump] | DMG | 0,0 % non giocabile | 0,0 % non giocabile |
| la sa ma chuan qi - story of lasama (unlicensed) [raw dump] [trimmed] | DMG | 0,0 % non giocabile | 0,0 % non giocabile |
| Lamborghini American Challenge (USA) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Land Before Time, The (Europa) | CGB | 100,0 % ottimo | 89,6 % giocabile |
| Last Action Hero (USA) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Laura (Europa) (En/Fr/De/Es/It/Nl/Sv/Da) | CGB | 99,5 % ottimo | 98,1 % ottimo |
| Laura (Europa) (M8) | CGB | 99,5 % ottimo | 98,1 % ottimo |
| Lawnmower Man, The (USA) | DMG | 90,9 % giocabile | 86,6 % giocabile |
| Lazlos' Leap (USA) | DMG | 100,1 % ottimo | 100,1 % ottimo |
| Le Mans 24 Hours (Europa) | CGB | 68,4 % limitato | 60,3 % limitato |
| Le Roi Lion - La Formidable Aventure de Simba (Frankreich, Rev, 1) | CGB | 99,2 % ottimo | 83,8 % giocabile |
| Legend (Japan) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Legend of Prince Valiant, The (Europa) | DMG | 100,5 % ottimo | 98,4 % ottimo |
| Legend of the River King (Deutschland) | CGB | 98,8 % ottimo | 98,0 % ottimo |
| Legend of the River King 2 (Europa) | CGB | 98,8 % ottimo | 95,9 % buono |
| Legend of the River King GB (Europa) | CGB | 98,8 % ottimo | 98,0 % ottimo |
| Legend of the River King GB (SGB Enhanced) (A) | SGB | 99,8 % ottimo | 99,0 % ottimo |
| Legend of the River King GB (USA) | SGB | 99,8 % ottimo | 99,0 % ottimo |
| The Legend of Zelda - Links Awakening DX (Deutschland) | CGB | 101,0 % ottimo | 100,7 % ottimo |
| The Legend of Zelda - Links Awakening DX (Frankreich) | CGB | 101,0 % ottimo | 100,7 % ottimo |
| The Legend of Zelda - Links Awakening DX (Rev, 1, Deutschland) | CGB | 101,0 % ottimo | 100,7 % ottimo |
| The Legend of Zelda - Links Awakening DX (Rev, 1, Frankreich) | CGB | 101,0 % ottimo | 100,7 % ottimo |
| The Legend of Zelda - Oracle of Ages (Europa) | CGB | 99,3 % ottimo | 98,9 % ottimo |
| The Legend of Zelda - Oracle of Seasons (Europa) | CGB | 99,5 % ottimo | 93,8 % buono |
| Legend of Zelda, The - Link's Awakening (C) | DMG | 100,2 % ottimo | 100,2 % ottimo |
| Legend of Zelda, The - Link's Awakening (Deutschland) | DMG | 100,2 % ottimo | 100,2 % ottimo |
| Legend of Zelda, The - Link's Awakening (Frankreich) | DMG | 100,2 % ottimo | 100,2 % ottimo |
| Legend of Zelda, The - Link's Awakening (Rev 1) (USA/Europa) | DMG | 100,2 % ottimo | 100,2 % ottimo |
| Legend of Zelda, The - Link's Awakening (Rev 2) (USA/Europa) | DMG | 100,2 % ottimo | 100,2 % ottimo |
| Legend of Zelda, The - Link's Awakening (USA/Europa) | DMG | 100,2 % ottimo | 100,2 % ottimo |
| LEGO Alpha Team (Europa) | CGB | 100,0 % ottimo | 100,0 % ottimo |
| LEGO Island 2 - The Brickster's Revenge (Europa) | CGB | 99,9 % ottimo | 86,9 % giocabile |
| LEGO Racers Europe EnFrDeEsItNlPtSvNoDa | CGB | 95,0 % buono | 93,8 % buono |
| LEGO Stunt Rally (Europa) | CGB | 89,1 % giocabile | 79,1 % limitato |
| Lemmings (Europa) | DMG | 100,0 % ottimo | 96,5 % buono |
| Lemmings (Japan) | DMG | 100,0 % ottimo | 96,5 % buono |
| Lemmings (Rev 1) (Europa) | DMG | 100,0 % ottimo | 96,5 % buono |
| Lemmings (USA) | DMG | 100,0 % ottimo | 96,5 % buono |
| Lemmings 2 - The Tribes (USA) | DMG | 100,1 % ottimo | 97,5 % buono |
| Les aventures de Buzz lEclair (Frankreich) | CGB | 97,1 % buono | 97,7 % buono |
| Les Aventures De TinTin - Le Temple du Soleil (Europa) | CGB | 99,9 % ottimo | 97,1 % buono |
| Les Aventures De TinTin - Le Temple du Soleil (Europa) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Les Razmoket - 100 Angelica (Frankreich) | CGB | 99,2 % ottimo | 98,9 % ottimo |
| Les Razmoket - Voyages dans le Temps (Frankreich) | CGB | 99,3 % ottimo | 82,1 % giocabile |
| Les Razmoket a Paris - Le Film (Frankreich) | CGB | 96,1 % buono | 95,1 % buono |
| Les Roi Lion - Les Adventures de Simba (Frankreich) | CGB | 99,2 % ottimo | 83,8 % giocabile |
| Les Visiteurs (Frankreich) | CGB | 99,6 % ottimo | 98,2 % ottimo |
| Lethal Weapon (USA) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Lingo (Europa) | DMG | 100,1 % ottimo | 97,1 % buono |
| Lion King, The (Europa) | DMG | 100,0 % ottimo | 86,6 % giocabile |
| Lion King, The (USA) | DMG | 100,0 % ottimo | 86,1 % giocabile |
| Lion King, The (Welt) (Disney Classic Games) | DMG | 100,0 % ottimo | 86,1 % giocabile |
| Litti's Summer Sports (Deutschland) | DMG | 100,0 % ottimo | 89,2 % giocabile |
| Little Indian in Big City (USA) | SGB | 100,0 % ottimo | 97,6 % buono |
| Little Master (Japan) | DMG | 100,8 % ottimo | 100,7 % ottimo |
| Little Master 2 (Japan) | DMG | 99,8 % ottimo | 97,1 % buono |
| Little Mermaid II, The - Pinball Frenzy (Europa) | CGB | 98,6 % ottimo | 95,3 % buono |
| Little Mermaid, The (Europa) | DMG | 100,0 % ottimo | 99,0 % ottimo |
| Little Mermaid, The (USA) | DMG | 100,0 % ottimo | 99,0 % ottimo |
| LNF Stars 2001 (Frankreich) | CGB | 99,9 % ottimo | 99,8 % ottimo |
| Lock n' Chase ~ Lock 'n' Chase (Welt) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Logical (USA) (THQ) | CGB | 94,0 % buono | 73,6 % limitato |
| Lolo no Daibouken (Japan) | DMG | 100,8 % ottimo | 100,7 % ottimo |
| Looney Tunes (GB Compatible) (Europa) | CGB | 100,0 % ottimo | 100,0 % ottimo |
| Looney Tunes (Japan) | DMG | 100,0 % ottimo | 99,2 % ottimo |
| Looney Tunes (USA) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Looney Tunes Collector - Martian Alert (Europa) | CGB | 99,5 % ottimo | 96,9 % buono |
| Looney Tunes Collector - Martian Revenge (Europa) | CGB | 89,8 % giocabile | 88,3 % giocabile |
| Looney Tunes Racing (Europa) | CGB | 1717,5 % ottimo | 99,9 % ottimo |
| Loopz (USA) | DMG | 100,0 % ottimo | 99,4 % ottimo |
| Lucky Luke (Europa) | CGB | 99,9 % ottimo | 99,0 % ottimo |
| Lucky Luke (Europa) | DMG | 100,0 % ottimo | 99,8 % ottimo |
| Lucky Luke - Desperado Train (Europa) | CGB | 94,9 % buono | 90,8 % giocabile |
| Lucky Monkey (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Lucle (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Lufia - The Legend Returns (Europa) | CGB | 98,3 % ottimo | 93,6 % buono |
| Lunar Lander (Japan) | DMG | 100,1 % ottimo | 94,0 % buono |
| M&M's Minis Madness (Europa) | CGB | 99,6 % ottimo | 99,0 % ottimo |
| Mach Go Go Go (Japan) | SGB | 99,9 % ottimo | 99,6 % ottimo |
| Madden '95 (USA/Europa) | SGB | 98,6 % ottimo | 95,0 % buono |
| Madden '96 (USA) | SGB | 99,9 % ottimo | 99,8 % ottimo |
| Madden '97 (USA) | SGB | 99,9 % ottimo | 99,7 % ottimo |
| Magic Ball (Unl) | DMG | 100,1 % ottimo | 100,0 % ottimo |
| Magic Maze (Sachen) | DMG | 100,0 % ottimo | 99,1 % ottimo |
| Magical Drop (Europa) | CGB | 67,8 % limitato | 57,4 % appena giocabile |
| Magical Talulutokun - Raiba Zone Panic (Japan) | DMG | 100,1 % ottimo | 100,0 % ottimo |
| Magical Tetris Challenge (Europa) | CGB | 100,0 % ottimo | 99,4 % ottimo |
| Magical Tetris Challenge (Rev 1) (Europa) | CGB | 100,0 % ottimo | 99,4 % ottimo |
| Magical Tower (Sachen 4-in-1 Vol. 5) (Unl) | DMG | 100,0 % ottimo | 99,2 % ottimo |
| Magnetic Soccer (USA) | DMG | 100,1 % ottimo | 92,9 % buono |
| Mahou Kishi Rayearth (Japan) | SGB | 99,9 % ottimo | 98,6 % ottimo |
| Mahou Kishi Rayearth 2nd - The Missing Colors (Japan) | SGB | 100,0 % ottimo | 97,5 % buono |
| Mahoujin Guru Guru (Japan) | SGB | 99,9 % ottimo | 98,2 % ottimo |
| Makai Toushi Sa-Ga (Rev 1) (Japan) | DMG | 100,0 % ottimo | 97,2 % buono |
| Makai Toushi Sa-Ga (Welt) (Ja) (Rev 1) (Collection of SaGa) | DMG | 100,0 % ottimo | 97,2 % buono |
| Makai Toushi SaGa (Japan) | DMG | 100,0 % ottimo | 94,8 % buono |
| Makai-Mura Gaiden (Japan) | DMG | 100,0 % ottimo | 99,5 % ottimo |
| Malibu Beach Volleyball (USA) | DMG | 100,1 % ottimo | 100,0 % ottimo |
| Mani 4 in 1 - Bubble Bobble + Elevator Action + Chase H.Q. + Sagaia (C) | DMG | 100,0 % ottimo | 99,5 % ottimo |
| Mani 4 in 1 - Genki Bakuhatsu Gambaruger + Zettai Muteki Raijin-Oh + Zoids Densetsu + Miracle Adventure of Esparks - Ushinawareta Seiseki Perivron (C) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Mani 4 in 1 - R-Type II + Saigo no Nindou + Ganso!! Yancha Maru + Shisenshou - Match-Mania (C) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Mani 4 in 1 - Takahashi Meijin no Bouken-jima II + GB Genjin + Bomber Boy + Milon no Meikyuu Kumikyoku (C) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Mani 4 in 1 - Tetris + Alleyway + Yakuman + Tennis (C) | SGB | 99,5 % ottimo | 99,2 % ottimo |
| Mani 4-in-1 (Unl) | SGB | 99,5 % ottimo | 99,2 % ottimo |
| Marble Madness (USA) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Mario & Yoshi (Europa) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Mario Golf (Europa) | CGB | 93,8 % buono | 92,5 % buono |
| Mario Tennis (Europa) | CGB | 99,4 % ottimo | 97,5 % buono |
| Mario's Picross (Japan) | SGB | 99,9 % ottimo | 99,8 % ottimo |
| Mario's Picross (USA/Europa) | SGB | 99,9 % ottimo | 99,7 % ottimo |
| Mario's Picross 2 (Japan) | SGB | 100,1 % ottimo | 98,9 % ottimo |
| Marmalade Boy (Japan) | SGB | 99,1 % ottimo | 98,5 % ottimo |
| Maru's Mission (USA) | DMG | 100,1 % ottimo | 100,0 % ottimo |
| Masakari Densetsu Kintarou ACG (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Masakari Densetsu Kintarou RPG Hen (Japan) | SGB | 100,0 % ottimo | 99,3 % ottimo |
| Mask of Zorro, The (Europa) | CGB | 99,8 % ottimo | 99,6 % ottimo |
| Maskrider SD (Japan) | DMG | 100,6 % ottimo | 98,2 % ottimo |
| Master Karateka (Japan) | DMG | 100,1 % ottimo | 100,0 % ottimo |
| Matthias Sammer Soccer (Deutschland) | SGB | 99,5 % ottimo | 92,9 % buono |
| Maus, Die (Europa) | CGB | 99,9 % ottimo | 80,3 % giocabile |
| Maus, Die (Europa) | DMG | 100,1 % ottimo | 88,2 % giocabile |
| Max (Europa) | DMG | 100,0 % ottimo | 99,4 % ottimo |
| Maya the Bee & Her Friends (Europa) | CGB | 100,0 % ottimo | 99,0 % ottimo |
| Maya the Bee - Garden Adventures (Europa) | CGB | 99,9 % ottimo | 81,6 % giocabile |
| Mazekko Monster (Japan) | SGB | 100,8 % ottimo | 99,2 % ottimo |
| Mazekko Monster 2 (Japan) | SGB | 99,8 % ottimo | 97,4 % buono |
| McDonaldland (USA) | DMG | 100,0 % ottimo | 98,4 % ottimo |
| Medarot - Kabuto Version (Rev 1) (SGB Enhanced) (Japan) | SGB | 100,0 % ottimo | 99,9 % ottimo |
| Medarot - Kuwagata Version (Rev 1) (SGB Enhanced) (Japan) | SGB | 100,0 % ottimo | 99,9 % ottimo |
| Medarot Kabuto (Japan) | SGB | 100,0 % ottimo | 99,9 % ottimo |
| Medarot Kuwagata (Japan) | SGB | 100,0 % ottimo | 99,9 % ottimo |
| Mega Man - Dr. Wily's Revenge (Europa) | DMG | 100,0 % ottimo | 99,8 % ottimo |
| Mega Man - Dr. Wily's Revenge (USA) | DMG | 100,0 % ottimo | 99,8 % ottimo |
| Mega Man II (Europa) | DMG | 100,1 % ottimo | 99,9 % ottimo |
| Mega Man II (USA) | DMG | 100,1 % ottimo | 100,0 % ottimo |
| Mega Man III (Europa) | DMG | 100,1 % ottimo | 94,6 % buono |
| Mega Man III (USA) | DMG | 100,1 % ottimo | 94,6 % buono |
| Mega Man IV (Europa) | DMG | 100,0 % ottimo | 98,0 % ottimo |
| Mega Man IV (USA) | DMG | 100,0 % ottimo | 98,0 % ottimo |
| Mega Man V (Europa) | SGB | 100,0 % ottimo | 96,0 % buono |
| Mega Man V (USA) | SGB | 100,0 % ottimo | 96,0 % buono |
| Megalit (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Megalit (USA) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| MegaMemory V1.0 by Interact (Europa) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Megami Tensei Gaiden - Last Bible (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Megami Tensei Gaiden - Last Bible II (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Meitantei Conan (Japan) | SGB | 100,0 % ottimo | 95,0 % buono |
| Meitantei Conan 2 (Japan) | SGB | 100,1 % ottimo | 100,0 % ottimo |
| Men In Black 2 - The Series (Europa) | CGB | 98,4 % ottimo | 96,9 % buono |
| Meng Huan Zhi Xing (Phantasy Star) (Unl) | DMG | 100,0 % ottimo | 98,6 % ottimo |
| Mercenary Force (USA/Europa) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Merlin (Europa) | CGB | 99,0 % ottimo | 84,0 % giocabile |
| Metal Gear Solid (Europa) | CGB | 97,9 % buono | 86,5 % giocabile |
| Metal Jack (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Metal Masters (USA) | DMG | 100,0 % ottimo | 82,5 % giocabile |
| Metroid II - Return of Samus (Welt) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Mi Tu De Lu (Puzzle Path) (Unl) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Mickey Mouse (Europa) | DMG | 101,6 % ottimo | 100,8 % ottimo |
| Mickey Mouse (Japan) | DMG | 100,1 % ottimo | 98,6 % ottimo |
| Mickey Mouse - Magic Wand (USA) | SGB | 100,9 % ottimo | 100,2 % ottimo |
| Mickey Mouse - Tokyo Disneyland (Japan) | SGB | 100,0 % ottimo | 92,8 % buono |
| Mickey Mouse II (Japan) | DMG | 101,6 % ottimo | 100,8 % ottimo |
| Mickey Mouse IV (Japan) | DMG | 100,2 % ottimo | 99,4 % ottimo |
| Mickey Mouse V (Japan) | DMG | 100,8 % ottimo | 100,5 % ottimo |
| Mickey Mouse V (Japan) (Rev 1) | DMG | 100,9 % ottimo | 100,4 % ottimo |
| Mickey's Dangerous Chase (Europa) | DMG | 100,2 % ottimo | 99,0 % ottimo |
| Mickey's Dangerous Chase (Japan) | DMG | 100,2 % ottimo | 99,0 % ottimo |
| Mickey's Dangerous Chase (USA) | DMG | 100,2 % ottimo | 99,0 % ottimo |
| Mickey's Ultimate Challenge (USA) | DMG | 100,0 % ottimo | 99,6 % ottimo |
| Mickeys Racing Adventure USA Europe EnFrDeEsIt | CGB | 99,6 % ottimo | 90,4 % giocabile |
| Micro Machines (Europa) | DMG | 100,0 % ottimo | 97,5 % buono |
| Micro Machines 2 (USA) | DMG | 100,0 % ottimo | 87,8 % giocabile |
| Micro Maniacs (Europa) | CGB | 99,9 % ottimo | 99,3 % ottimo |
| Microsoft Entertainment Pack (Europa) | CGB | 74,9 % limitato | 77,8 % limitato |
| Microsoft Pinball Arcade (Europa) | CGB | 83,6 % giocabile | 84,3 % giocabile |
| Microsoft Puzzle Collection (Europa) | CGB | 99,6 % ottimo | 97,5 % buono |
| Midori no Makibaoo (Japan) | SGB | 100,1 % ottimo | 100,0 % ottimo |
| Mighty Morphin Power Rangers (USA) | SGB | 100,0 % ottimo | 99,9 % ottimo |
| Mighty Morphin Power Rangers - The Movie (USA) | SGB | 99,7 % ottimo | 98,7 % ottimo |
| Migrain (Japan) | DMG | 100,0 % ottimo | 99,5 % ottimo |
| Mikeneko Holmes (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Millipede - Centipede (USA/Europa) | SGB | 100,0 % ottimo | 100,0 % ottimo |
| Milon no Meikyuu Kumikyoku (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Milon's Secret Castle (USA) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Miner 2049er (USA) | DMG | 100,5 % ottimo | 99,3 % ottimo |
| Minesweeper (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Mini 4 Boy (Japan) [512-Byte-Kopierer-Header entfernt] | DMG | 99,9 % ottimo | 97,9 % buono |
| Mini 4 Boy II - Final Evolution (Japan) | SGB | 99,9 % ottimo | 99,4 % ottimo |
| Mini Putt (Japan) | DMG | 100,3 % ottimo | 97,9 % buono |
| Minolta Camera Test Cart 2420 (USA) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Miracle Adventure of Esparks (Japan) | DMG | 100,1 % ottimo | 99,5 % ottimo |
| Missile Command (Europa) | CGB | 88,5 % giocabile | 90,7 % giocabile |
| Missile Command (USA) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Mission Impossible (Europa) | CGB | 99,8 % ottimo | 97,6 % buono |
| MMs Minis Madness (Deutschland) | CGB | 99,6 % ottimo | 99,0 % ottimo |
| Mobile Police Patlabor (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Mogu Mogu Gombo (Japan) | SGB | 100,0 % ottimo | 99,9 % ottimo |
| Mogu Mogu Q (Japan) | SGB | 99,3 % ottimo | 98,9 % ottimo |
| Mogura De Pon! (Japan) | DMG | 100,1 % ottimo | 100,1 % ottimo |
| Moguranya (Japan) | SGB | 99,5 % ottimo | 98,7 % ottimo |
| Mole Mania (USA) | SGB | 99,5 % ottimo | 98,7 % ottimo |
| Momotarou Collection (Japan) | SGB | 99,9 % ottimo | 95,8 % buono |
| Momotarou Collection 2 (SGB Enhanced) (Japan) | SGB | 99,8 % ottimo | 99,5 % ottimo |
| Momotarou Dengeki (Japan) | DMG | 100,0 % ottimo | 97,6 % buono |
| Momotarou Dengeki 2 (Japan) | SGB | 99,8 % ottimo | 97,3 % buono |
| Momotarou Densetsu Gaiden (Japan) | DMG | 100,0 % ottimo | 97,0 % buono |
| Momotetsu Jr. (Japan) | SGB | 100,0 % ottimo | 100,0 % ottimo |
| Monde Perdu, Le - Jurassic Park (Frankreich) (SGB Enhanced) | SGB | 100,0 % ottimo | 96,3 % buono |
| Monkey Puncher (Europa) | CGB | 99,9 % ottimo | 99,2 % ottimo |
| Monopoly (Europa) | DMG | 100,1 % ottimo | 100,0 % ottimo |
| Monopoly (Japan) | DMG | 100,1 % ottimo | 100,0 % ottimo |
| Monopoly (USA) | DMG | 100,1 % ottimo | 100,0 % ottimo |
| Monster Maker (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Monster Maker - Barcode Saga (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Monster Maker 2 (Japan) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Monster Max (USA) | DMG | 100,0 % ottimo | 99,7 % ottimo |
| Monster Race (SGB Enhanced) (Japan) | SGB | 100,0 % ottimo | 97,7 % buono |
| Monster Race Other (Japan) | SGB | 100,0 % ottimo | 96,3 % buono |
| Monster Truck (Japan) | DMG | 100,0 % ottimo | 99,8 % ottimo |
| Monster Truck Wars (USA) | DMG | 100,5 % ottimo | 100,1 % ottimo |
| Monsters, Inc. (En/Es/Nl) (Europa) | CGB | 99,4 % ottimo | 89,5 % giocabile |
| Monsters, Inc. (En/Fr/It) (Europa) | CGB | 99,4 % ottimo | 89,5 % giocabile |
| Monsters, Inc. (Rev 1) (Europa) | CGB | 99,4 % ottimo | 89,4 % giocabile |
| Montezuma's Return (Europa) | DMG | 100,1 % ottimo | 99,1 % ottimo |
| Montezumas Return (Europa) | CGB | 96,8 % buono | 96,1 % buono |
| Moomin's Tale (USA) | CGB | 99,0 % ottimo | 98,5 % ottimo |
| Moorhuhn 2 - Die Jagd geht weiter (Deutschland) | CGB | 97,5 % buono | 86,2 % giocabile |
| Moorhuhn 3 - ...Es Gibt Huhn! (Europa) | CGB | 99,0 % ottimo | 84,8 % giocabile |
| Mortal Kombat & Mortal Kombat II (USA/Europa) | DMG | 100,0 % ottimo | 92,8 % buono |
| Mortal Kombat (Japan) | DMG | 100,0 % ottimo | 89,6 % giocabile |
| Mortal Kombat (USA) | DMG | 100,0 % ottimo | 85,2 % giocabile |
| Mortal Kombat 3 (Europa) | DMG | 100,2 % ottimo | 91,8 % giocabile |
| Mortal Kombat 3 (USA) | DMG | 100,2 % ottimo | 91,3 % giocabile |
| Mortal Kombat 4 (Deutschland) | CGB | 100,1 % ottimo | 92,0 % buono |
| Mortal Kombat 4 (USA/Europa) | CGB | 100,1 % ottimo | 92,4 % buono |
| Mortal Kombat I & II (Japan) | DMG | 100,0 % ottimo | 92,8 % buono |
| Mortal Kombat II (Japan) | DMG | 100,1 % ottimo | 98,6 % ottimo |
| Mortal Kombat II (USA) | DMG | 100,1 % ottimo | 98,6 % ottimo |
| Motocross Maniacs (Europa) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Motocross Maniacs (Japan) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Motocross Maniacs (Rev 1) (Europa) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Motocross Maniacs (USA) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Mousetrap Hotel (USA) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Mr Nutz (Europa) | CGB | 97,6 % buono | 94,1 % buono |
| Mr Nutz (USA) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Mr. Do! (Europa) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Mr. Do! (USA) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Mr. Driller (Europa) | CGB | 89,9 % giocabile | 86,5 % giocabile |
| Mr. Gono no Baken Tekichu Jyutsu (Japan) | DMG | 101,7 % ottimo | 101,7 % ottimo |
| Ms. Pac-Man (Europa) | DMG | 100,3 % ottimo | 97,6 % buono |
| Ms. Pac-Man (USA) | DMG | 100,3 % ottimo | 97,6 % buono |
| Ms. Pac-Man - Special Colour Edition (GB Compatible) (Europa) | CGB | 97,9 % buono | 96,0 % buono |
| Muhammad Ali's Boxing (USA) | DMG | 100,0 % ottimo | 85,5 % giocabile |
| Mulan (USA) (SGB Enhanced) | SGB | 100,0 % ottimo | 92,5 % buono |
| Mummy Returns, The (Europa) | CGB | 100,0 % ottimo | 99,2 % ottimo |
| Mummy, The (Europa) | CGB | 99,1 % ottimo | 97,3 % buono |
| The Muppets (Europa) | CGB | 98,1 % ottimo | 95,0 % buono |
| Musashi Road (Japan) | DMG | 100,0 % ottimo | 97,6 % buono |
| Mysterium (Japan) | DMG | 102,3 % ottimo | 100,7 % ottimo |
| Mysterium (USA) | DMG | 102,2 % ottimo | 100,8 % ottimo |
| Mystic Quest (Deutschland) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Mystic Quest (Europa) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Mystic Quest (Frankreich) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Mystic Quest (Welt) (Collection of Mana) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Mystic Quest (Welt) (De) (Collection of Mana) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Mystic Quest (Welt) (Fr) (Collection of Mana) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Mystical Ninja (USA) | SGB | 100,0 % ottimo | 99,4 % ottimo |
| Mystical Ninja Starring Goemon (SGB Enhanced) (Europa) | SGB | 100,0 % ottimo | 99,4 % ottimo |
| Nada Asatarou no Powerful Mahjong - Tsugi no Itte 100 Dai (Japan) | DMG | 101,7 % ottimo | 101,6 % ottimo |
| Nail'N Scale (USA) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Namco Classics (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Namco Gallery Vol.1 (Japan) | SGB | 100,0 % ottimo | 96,5 % buono |
| Namco Gallery Vol.2 (Japan) | SGB | 100,5 % ottimo | 99,9 % ottimo |
| Namco Gallery Vol.3 (Japan) | SGB | 100,0 % ottimo | 99,9 % ottimo |
| NanoLoop Music Generator (Europa) | DMG | 100,0 % ottimo | 98,6 % ottimo |
| Nanonote (Japan) | DMG | 101,8 % ottimo | 101,8 % ottimo |
| Nations, The - Land of Legends (Europa) | CGB | 75,0 % limitato | 66,4 % limitato |
| Navy Blue (Japan) | DMG | 102,0 % ottimo | 98,7 % ottimo |
| Navy Blue 90 (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Navy Blue 98 (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Navy Seals (USA) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| NBA All Star Challenge (USA) | DMG | 100,1 % ottimo | 96,0 % buono |
| NBA All Star Challenge 2 (Japan) | DMG | 100,0 % ottimo | 94,4 % buono |
| NBA All Star Challenge 2 (USA) | DMG | 100,0 % ottimo | 94,4 % buono |
| NBA In The Zone 2000 (Europa) | CGB | 99,6 % ottimo | 85,9 % giocabile |
| NBA Jam (USA) | DMG | 100,1 % ottimo | 99,1 % ottimo |
| NBA Jam - Tournament Edition (Japan) | DMG | 100,1 % ottimo | 91,4 % giocabile |
| NBA Jam - Tournament Edition (USA/Europa) | DMG | 100,1 % ottimo | 91,5 % giocabile |
| NBA Live 96 (USA) | SGB | 100,0 % ottimo | 99,3 % ottimo |
| NBA Pro '99 (Europa) | CGB | 99,4 % ottimo | 84,4 % giocabile |
| Nectaris GB (SGB Enhanced) (Japan) | SGB | 100,0 % ottimo | 100,0 % ottimo |
| Nekketsu Kouha Kunio-Kun - Bangai Rantou-Hen (Japan) | DMG | 100,1 % ottimo | 100,0 % ottimo |
| Nekojara (Japan) | DMG | 100,1 % ottimo | 100,1 % ottimo |
| Nemesis (Europa) | DMG | 100,3 % ottimo | 98,6 % ottimo |
| Nemesis (Japan) | DMG | 100,3 % ottimo | 98,7 % ottimo |
| Nemesis II (Japan) | DMG | 100,0 % ottimo | 99,8 % ottimo |
| Nemesis II - The Return of the Hero (Europa) | DMG | 100,0 % ottimo | 99,3 % ottimo |
| Net de Get - Minigame @ 100 (Japan) | CGB | 99,6 % ottimo | 97,4 % buono |
| Nettou Garou 2 (Japan) | SGB | 100,3 % ottimo | 90,9 % giocabile |
| Nettou King of Fighters '95 (Japan) | SGB | 100,0 % ottimo | 99,0 % ottimo |
| Nettou King of Fighters '96 (Japan) | SGB | 100,2 % ottimo | 99,2 % ottimo |
| Nettou Samurai Spirits (Japan) | SGB | 101,9 % ottimo | 101,8 % ottimo |
| Nettou Samurai Spirits (Rev 1) (SGB Enhanced) (Japan) | SGB | 101,9 % ottimo | 101,8 % ottimo |
| Nettou Toushinden (Rev 1) (SGB Enhanced) (Japan) | SGB | 99,9 % ottimo | 95,6 % buono |
| Nettou World Heroes 2 Jet (Japan) | SGB | 99,9 % ottimo | 95,7 % buono |
| Nettou World Heroes 2 Jet (Japan) (Rev 1) (SGB Enhanced) | SGB | 99,9 % ottimo | 96,4 % buono |
| The New Addams Family Series (Europa) | CGB | 58,9 % appena giocabile | 46,0 % appena giocabile |
| New Batman Adventures, The - Chaos in Gotham (Europa) | CGB | 99,5 % ottimo | 96,2 % buono |
| New Chessmaster, The (Japan) | DMG | 100,8 % ottimo | 100,5 % ottimo |
| New SD Gundam (Japan) | SGB | 99,8 % ottimo | 98,0 % ottimo |
| NFL Football (USA) | DMG | 100,0 % ottimo | 99,7 % ottimo |
| NFL Quarterback Club (Japan) | DMG | 101,0 % ottimo | 96,7 % buono |
| NFL Quarterback Club (USA) | DMG | 101,5 % ottimo | 101,4 % ottimo |
| NFL Quarterback Club 2 (USA) | DMG | 101,0 % ottimo | 96,7 % buono |
| NFL Quarterback Club 96 (USA) | DMG | 101,3 % ottimo | 98,5 % ottimo |
| NHL Hockey '95 (USA) | SGB | 100,0 % ottimo | 99,8 % ottimo |
| NHL Hockey '96 (USA) | SGB | 100,0 % ottimo | 88,5 % giocabile |
| Nichibutsu Mahjong - Yoshimoto Gekijou (Japan) | DMG | 100,1 % ottimo | 100,1 % ottimo |
| Nigel Mansell's World Championship '92 (Europa) | DMG | 100,0 % ottimo | 99,6 % ottimo |
| Nihon Daiyou Soccer (Japan) | SGB | 99,5 % ottimo | 92,9 % buono |
| Nihonshi Target 201 (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Ninja Ryuukenden (Japan) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Ninja Spirit (Japan) | DMG | 100,0 % ottimo | 99,7 % ottimo |
| Ninku (Japan) | SGB | 99,7 % ottimo | 93,7 % buono |
| Ninku Dai 2 - Ninku Sensou Hen (Japan) | SGB | 99,6 % ottimo | 96,8 % buono |
| Nintama Eawase (Japan) | SGB | 100,0 % ottimo | 100,0 % ottimo |
| Nintama Rantarou - Ninjutsu Gakuen ni Nyuugakushou no Dan (Japan) | SGB | 100,2 % ottimo | 100,1 % ottimo |
| NIV Bible & the 20 Lost Levels of Joshua (USA) (Unl) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| No Fear - Downhill Mountain Biking (Europa) | CGB | 89,9 % giocabile | 76,0 % limitato |
| Nobunaga no Yabou (Japan) | DMG | 101,6 % ottimo | 101,6 % ottimo |
| Noddy and the Birthday Party (Europa) | CGB | 96,7 % buono | 79,3 % limitato |
| Nontan to Issho - Kurukuru Puzzle (Japan) | DMG | 100,0 % ottimo | 98,8 % ottimo |
| Noobow (Japan) | DMG | 100,3 % ottimo | 100,3 % ottimo |
| NYR - N.Y. Race (Europa) | CGB | 84,9 % giocabile | 70,1 % limitato |
| O'Leary Manager 2000 (Europa) | CGB | 94,1 % buono | 92,5 % buono |
| Obelix (Europa) | CGB | 99,9 % ottimo | 96,1 % buono |
| Obelix (Europa) | SGB | 99,9 % ottimo | 99,7 % ottimo |
| Oddworld Adventures (USA/Europa) | DMG | 100,3 % ottimo | 100,3 % ottimo |
| Oddworld Adventures 2 (GB Compatible) (Europa) | CGB | 99,3 % ottimo | 98,2 % ottimo |
| Oira Jajamaru! Sekai Daibouken (Japan) | DMG | 100,1 % ottimo | 100,1 % ottimo |
| Olympic Summer Games (USA) | SGB | 100,0 % ottimo | 98,8 % ottimo |
| On the Tiles - Franky, Joe & Dirk (Europa) | DMG | 100,2 % ottimo | 99,9 % ottimo |
| Oni (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Oni 2 - Innin Densetsu (Japan) | DMG | 100,0 % ottimo | 97,1 % buono |
| Oni 3 - Kuro no Hakaishin (Japan) | DMG | 99,5 % ottimo | 97,1 % buono |
| Oni 4 - Kishin no Ketsuzoku (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Oni 5 - Innin wo Tsugumono (Japan) | SGB | 100,0 % ottimo | 98,9 % ottimo |
| Onigashima Pachinko Ten (Japan) | DMG | 100,2 % ottimo | 100,2 % ottimo |
| Operation C (Welt) (Contra Anniversary Collection) | DMG | 100,1 % ottimo | 100,0 % ottimo |
| Osawagase Penguin Boy (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Othello (Europa) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Othello (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Othello World (Japan) | SGB | 101,4 % ottimo | 98,9 % ottimo |
| Otogi Banasi Tai (Japan) | SGB | 100,1 % ottimo | 100,1 % ottimo |
| Otoko Jyuku (Japan) | DMG | 100,0 % ottimo | 99,8 % ottimo |
| Ottifanten - Kommando Stoertebeker (Deutschland) | CGB | 69,1 % limitato | 59,8 % appena giocabile |
| Otto's Ottifanten (Europa) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Out Burst (Japan) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Pac-in-Time (Japan) | SGB | 94,2 % buono | 94,0 % buono |
| Pac-In-Time (SGB Enhanced) (Europa) | SGB | 94,3 % buono | 94,1 % buono |
| Pac-Man (Europa) | DMG | 100,0 % ottimo | 99,3 % ottimo |
| Pac-Man (Japan) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Pac-Man - Special Colour Edition (GB Compatible) (Europa) | CGB | 100,0 % ottimo | 99,7 % ottimo |
| Pac-Panic (Japan) | SGB | 100,0 % ottimo | 100,0 % ottimo |
| Pac-Panic (SGB Enhanced) (Europa) | SGB | 100,0 % ottimo | 100,0 % ottimo |
| Pachi-Slot Hisshou Guide GB (Japan) | SGB | 100,0 % ottimo | 99,9 % ottimo |
| Pachi-Slot Kids (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Pachi-Slot Kids 2 (Japan) | DMG | 100,8 % ottimo | 100,8 % ottimo |
| Pachi-Slot Kids 3 (Japan) | DMG | 100,1 % ottimo | 100,1 % ottimo |
| Pachi-Slot World Cup '94 (Japan) | DMG | 100,1 % ottimo | 100,1 % ottimo |
| Pachinko CR Daiku no Gen San GB (Japan) | SGB | 100,0 % ottimo | 98,5 % ottimo |
| Pachinko Data Card - Chou Ataru Kun (Japan) | SGB | 100,0 % ottimo | 100,0 % ottimo |
| Pachinko Gaiden (Japan) | SGB | 100,0 % ottimo | 100,0 % ottimo |
| Pachinko Saiyuuki (Japan) | DMG | 100,1 % ottimo | 100,1 % ottimo |
| Pachinko Time (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Pachio Kun (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Pachio Kun - Game Gallery (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Pachio Kun - Puzzle Castle (Japan) | DMG | 97,0 % buono | 92,6 % buono |
| Pachio Kun 2 (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Pachio Kun 3 (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Painter Momo Pie (Japan) | DMG | 100,6 % ottimo | 98,4 % ottimo |
| Palamedes (Europa) | DMG | 97,0 % buono | 97,0 % buono |
| Palamedes (Japan) | DMG | 96,5 % buono | 96,5 % buono |
| Pang (Europa) | DMG | 100,1 % ottimo | 90,6 % giocabile |
| Papuwakunn (Japan) | DMG | 100,2 % ottimo | 99,6 % ottimo |
| Papyrus (Europa) | CGB | 100,0 % ottimo | 99,4 % ottimo |
| Parasol Stars (Europa) | DMG | 100,0 % ottimo | 99,7 % ottimo |
| Parasoru Hembei (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Parodius (Europa) | DMG | 100,0 % ottimo | 99,8 % ottimo |
| Parodius Da! (Japan) | DMG | 100,1 % ottimo | 99,7 % ottimo |
| Parts Collection - Medarot Kuma (Japan) | SGB | 100,0 % ottimo | 98,8 % ottimo |
| Parts Collection 2 (Japan) | SGB | 100,0 % ottimo | 99,3 % ottimo |
| Peetan (Japan) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Penguin Kun Wars VS (Japan) | DMG | 100,1 % ottimo | 99,9 % ottimo |
| Penguin Land (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Penta Dragon (Japan) | DMG | 96,8 % buono | 87,9 % giocabile |
| PGA Tour '96 (USA) | SGB | 100,0 % ottimo | 96,9 % buono |
| Phantasm (Japan) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Phantom Air Mission (Europa) | DMG | 100,0 % ottimo | 99,3 % ottimo |
| Pierre le Chef is... Out to Lunch (Europa) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Pinball - 66hiki no Wani Daikoushin! (Japan) | DMG | 100,3 % ottimo | 99,9 % ottimo |
| Pinball Dreams (USA/Europa) | DMG | 100,1 % ottimo | 92,4 % buono |
| Pinball Party (Japan) | DMG | 100,2 % ottimo | 100,2 % ottimo |
| Pingu - Sekai de 1ban Genki na Penguin (Japan) | DMG | 100,2 % ottimo | 100,0 % ottimo |
| Pinocchio (Europa) | DMG | 100,0 % ottimo | 93,5 % buono |
| Pipe Dream (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Pitman (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Planet of the Apes (Europa) | CGB | 99,7 % ottimo | 90,2 % giocabile |
| Player Manager 2001 (Europa) | CGB | 90,4 % giocabile | 86,2 % giocabile |
| Pocket Bass Fishing (Japan) | DMG | 100,5 % ottimo | 98,2 % ottimo |
| Pocket Battle (Japan) | DMG | 100,0 % ottimo | 98,6 % ottimo |
| Pocket Bomberman (Japan) | SGB | 99,9 % ottimo | 98,2 % ottimo |
| Pocket Camera (Japan) – **non supportato** | SGB | 73,1 % limitato | 75,6 % limitato |
| Pocket Densha (Japan) | SGB | 100,0 % ottimo | 99,3 % ottimo |
| Pocket Family (Japan) | SGB | 100,8 % ottimo | 99,7 % ottimo |
| Pocket Golf (Japan) | DMG | 100,2 % ottimo | 98,3 % ottimo |
| Pocket GT 2005 (Unl) | CGB | 100,0 % ottimo | 97,4 % buono |
| Pocket Jockey (Japan) | SGB | 100,0 % ottimo | 99,7 % ottimo |
| Pocket Kyoro-chan (Japan) | SGB | 99,3 % ottimo | 99,2 % ottimo |
| Pocket Love (Japan) | SGB | 100,0 % ottimo | 99,4 % ottimo |
| Pocket Love 2 (Japan) | SGB | 100,0 % ottimo | 99,9 % ottimo |
| Pocket Mahjong (Japan) | DMG | 100,3 % ottimo | 99,8 % ottimo |
| Pocket Monsters - Aka (Rev 1) (SGB Enhanced) (Japan) | SGB | 100,0 % ottimo | 100,0 % ottimo |
| Pocket Monsters - Aka (SGB Enhanced) (Japan) | SGB | 100,0 % ottimo | 100,0 % ottimo |
| Pocket Monsters - Ao (SGB Enhanced) (Japan) | SGB | 100,0 % ottimo | 99,9 % ottimo |
| Pocket Monsters - Crystal Version (Japan) | CGB | 100,5 % ottimo | 100,3 % ottimo |
| Pocket Monsters - Midori (Rev 1) (SGB Enhanced) (Japan) | SGB | 100,0 % ottimo | 99,9 % ottimo |
| Pocket Monsters - Midori (SGB Enhanced) (Japan) | SGB | 100,0 % ottimo | 99,9 % ottimo |
| Pocket Monsters - Pikachu (Rev 1) (SGB Enhanced) (Japan) | SGB | 100,0 % ottimo | 100,0 % ottimo |
| Pocket Monsters - Pikachu (Rev 2) (SGB Enhanced) (Japan) | SGB | 100,0 % ottimo | 100,0 % ottimo |
| Pocket Monsters - Pikachu (Rev 3) (SGB Enhanced) (Japan) | SGB | 100,0 % ottimo | 100,0 % ottimo |
| Pocket Monsters - Pikachu (SGB Enhanced) (Japan) | SGB | 100,0 % ottimo | 100,0 % ottimo |
| Pocket Music (Europa) | CGB | 97,5 % buono | 78,1 % limitato |
| Pocket Puyo Puyo 2 Tsuu (Japan) | SGB | 100,1 % ottimo | 99,7 % ottimo |
| Pocket Puyo Puyo Tsuu (Rev 1) (SGB Enhanced) (NP) (Japan) | SGB | 100,1 % ottimo | 99,7 % ottimo |
| Pocket Racing (Europa) | CGB | 100,0 % ottimo | 97,2 % buono |
| Pocket Shougi (Japan) | SGB | 100,0 % ottimo | 99,9 % ottimo |
| Pocket Soccer (USA) | CGB | 68,5 % limitato | 59,4 % appena giocabile |
| Pocket Sonar (Japan) | DMG | 100,7 % ottimo | 97,4 % buono |
| Pocket Stadium (Japan) | DMG | 101,4 % ottimo | 101,0 % ottimo |
| Pocket Voice Multi-ROM Menu V2.0 (Unl) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Pokemon - Blaue Edition (Deutschland) | SGB | 100,0 % ottimo | 99,9 % ottimo |
| Pokemon - Blue Version (USA/Europa) | SGB | 100,0 % ottimo | 99,9 % ottimo |
| Pokemon - Edicion Amarilla - Edicion Especial Pikachu (CGB+SGB Enhanced) (S) | CGB | 100,0 % ottimo | 100,0 % ottimo |
| Pokemon - Edicion Azul (SGB Enhanced) (S) | SGB | 100,0 % ottimo | 99,9 % ottimo |
| Pokemon - Edicion Roja (SGB Enhanced) (S) | SGB | 100,0 % ottimo | 99,9 % ottimo |
| Pokemon - Gelbe Edition - Special Pikachu Edition CGBSGB (Deutschland) | CGB | 100,0 % ottimo | 100,0 % ottimo |
| Pokemon - Gold Version (USA, Europa) | CGB | 100,0 % ottimo | 99,3 % ottimo |
| Pokemon - Kristall-Edition (Deutschland) | CGB | 100,0 % ottimo | 99,6 % ottimo |
| Pokemon - Prisma | CGB | 99,3 % ottimo | 97,3 % buono |
| Pokemon - Rote Edition (Deutschland) | SGB | 100,0 % ottimo | 99,9 % ottimo |
| Pokemon - Silberne Edition (Deutschland) | CGB | 100,0 % ottimo | 99,6 % ottimo |
| Pokemon - Version Argent (Frankreich) | CGB | 100,0 % ottimo | 99,4 % ottimo |
| Pokemon - Version Bleue (SGB Enhanced) (Frankreich) | SGB | 100,0 % ottimo | 99,9 % ottimo |
| Pokemon - Version Cristal (Frankreich) | CGB | 100,0 % ottimo | 99,4 % ottimo |
| Pokemon - Version Jaune - Edition Speciale Pikachu (CGB+SGB Enhanced) (Frankreich) | CGB | 100,0 % ottimo | 100,0 % ottimo |
| Pokemon - Version Or (Frankreich) | CGB | 100,0 % ottimo | 99,4 % ottimo |
| Pokemon - Version Rouge (SGB Enhanced) (Frankreich) | SGB | 100,0 % ottimo | 99,9 % ottimo |
| Pokemon - Versione Blu (SGB Enhanced) (I) | SGB | 100,0 % ottimo | 99,9 % ottimo |
| Pokemon - Versione Gialla - Speciale Edizione Pikachu (CGB+SGB Enhanced) (I) | CGB | 100,0 % ottimo | 100,0 % ottimo |
| Pokemon - Versione Rossa (SGB Enhanced) (I) | SGB | 100,0 % ottimo | 99,9 % ottimo |
| Pokemon - Yellow Version - Special Pikachu Edition (GBC, SGB Enhanced) (USA/Europa) | CGB | 100,0 % ottimo | 100,0 % ottimo |
| Pokemon Blue Full Color Hack (gen2) | CGB | 96,9 % buono | 96,9 % buono |
| Pokemon Blue Full Color Hack (vanilla) | CGB | 96,9 % buono | 96,9 % buono |
| Pokemon Green (USA) | SGB | 100,0 % ottimo | 100,0 % ottimo |
| Pokemon Pinball (Europa) | CGB | 100,4 % ottimo | 95,8 % buono |
| Pokemon Puzzle Challenge (Europa) | CGB | 97,0 % buono | 88,4 % giocabile |
| Pokemon Red (USA/Europa) | SGB | 100,0 % ottimo | 99,9 % ottimo |
| Pokemon Red Full Color Hack (gen2) | CGB | 96,9 % buono | 96,9 % buono |
| Pokemon Red Full Color Hack (vanilla) | CGB | 96,9 % buono | 96,9 % buono |
| Pokemon Red-Blue 2-in-1 (Unl) [S] | SGB | 100,6 % ottimo | 100,6 % ottimo |
| Pokemon Trading Card Game (Europa) | CGB | 98,4 % ottimo | 95,4 % buono |
| Pokemon Trading Card Game E EnEsIt (Rev, 1) | CGB | 98,4 % ottimo | 95,4 % buono |
| Pokemon Trading Card Game E EnFrDe | CGB | 98,4 % ottimo | 95,3 % buono |
| Pokemon Trading Card Game E EnFrDe (Rev, 1) | CGB | 98,4 % ottimo | 95,3 % buono |
| Pokonyan! - Yume no Daibouken (Japan) | SGB | 99,9 % ottimo | 95,2 % buono |
| polishedcrystal-3.2.3 | CGB | 98,9 % ottimo | 97,8 % buono |
| Ponta to Hinako no Chindouchuu - Yuutou Hen (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Pooh and Tiggers Hunny Safari (Europa) | CGB | 97,4 % buono | 91,0 % giocabile |
| Pop 'N TwinBee (Europa) | DMG | 100,0 % ottimo | 99,6 % ottimo |
| Pop'n Pop (Europa) | CGB | 85,0 % giocabile | 70,9 % limitato |
| Popeye (Japan) | DMG | 100,0 % ottimo | 99,5 % ottimo |
| Popeye 2 (Europa) | DMG | 100,1 % ottimo | 99,6 % ottimo |
| Popeye 2 (Japan) | DMG | 100,1 % ottimo | 99,6 % ottimo |
| Popeye 2 (Japan) (Rev 1) | DMG | 100,1 % ottimo | 99,7 % ottimo |
| Populous (Europa) | DMG | 98,6 % ottimo | 91,4 % giocabile |
| Populous (Japan) | DMG | 98,6 % ottimo | 91,1 % giocabile |
| Power Mission (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Power Mission (Rev 1) (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Power Pro GB (Japan) | SGB | 100,0 % ottimo | 95,0 % buono |
| Power Pro GB (Rev 1) (SGB Enhanced) (Japan) | SGB | 100,0 % ottimo | 94,6 % buono |
| Power Quest (Europa) | CGB | 99,8 % ottimo | 98,3 % ottimo |
| Power Quest - Gekitou Power Modeler (Japan) | SGB | 100,2 % ottimo | 95,6 % buono |
| Power Racer (Europa) | DMG | 100,5 % ottimo | 100,5 % ottimo |
| The Powerpuff Girls - Bad Mojo Jojo (Europa) | CGB | 99,7 % ottimo | 92,2 % buono |
| The Powerpuff Girls - Battle Him (Europa) | CGB | 98,9 % ottimo | 95,7 % buono |
| The Powerpuff Girls - Bulle Contre Lui (Frankreich) | CGB | 97,5 % buono | 85,5 % giocabile |
| The Powerpuff Girls - LAffreux Mojo Jojo (Frankreich) | CGB | 99,6 % ottimo | 91,7 % giocabile |
| The Powerpuff Girls - Paint the Townsville Green (Europa) | CGB | 99,6 % ottimo | 87,8 % giocabile |
| The Powerpuff Girls - Panique A Townsville (Frankreich) | CGB | 99,4 % ottimo | 90,1 % giocabile |
| Prehistorik Man (Japan) | DMG | 94,5 % buono | 86,7 % giocabile |
| Pri Pri - Primitive Princess! (Japan) | DMG | 100,0 % ottimo | 98,8 % ottimo |
| Prince Naseem Boxing (Europa) | CGB | 99,1 % ottimo | 84,4 % giocabile |
| Prince of Persia (Europa) | DMG | 100,0 % ottimo | 99,6 % ottimo |
| Prince of Persia (Japan) | DMG | 100,0 % ottimo | 99,8 % ottimo |
| Prince YehRude (Unl) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Pro Foot (Frankreich) | CGB | 72,9 % limitato | 63,3 % limitato |
| Pro Mahjong Kiwame GB (Japan) | SGB | 99,9 % ottimo | 99,9 % ottimo |
| Pro Pool (Europa) | CGB | 62,1 % limitato | 61,1 % limitato |
| Pro Soccer (Japan) | DMG | 100,1 % ottimo | 96,3 % buono |
| Pro Wrestling (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Probotector (Europa) | DMG | 100,1 % ottimo | 99,9 % ottimo |
| Probotector (Welt) (Contra Anniversary Collection) | DMG | 100,1 % ottimo | 100,1 % ottimo |
| Probotector 2 (Europa) | SGB | 100,1 % ottimo | 97,0 % buono |
| Prophecy - The Viking Child (Europa) | DMG | 100,0 % ottimo | 99,6 % ottimo |
| Puchi Carat (Europa) | CGB | 100,1 % ottimo | 99,8 % ottimo |
| Purikura Pocket - Fukanzen Joshikousei Manual (Japan) | SGB | 100,0 % ottimo | 98,1 % ottimo |
| Purikura Pocket - Fukanzen Joshikousei Manual (Japan) (Rev 1) (NP) | SGB | 100,0 % ottimo | 98,1 % ottimo |
| Purikura Pocket 2 - Kareshi Kaizou Daisakusen (Japan) | SGB | 99,9 % ottimo | 98,7 % ottimo |
| Purikura Pocket 3 - Talent Debut Daisakusen (Japan) | SGB | 99,9 % ottimo | 99,7 % ottimo |
| Puyo Puyo (Japan) | SGB | 100,0 % ottimo | 98,1 % ottimo |
| Puyo Puyo (Rev 1) (SGB Enhanced) (Japan) | SGB | 100,0 % ottimo | 98,7 % ottimo |
| Puzzle Bobble GB (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Puzzle Boy (Japan) | DMG | 100,1 % ottimo | 97,4 % buono |
| Puzzle Boy II (Japan) | DMG | 100,0 % ottimo | 99,2 % ottimo |
| Puzzle Nintama Rantarou (Japan) | SGB | 100,0 % ottimo | 99,8 % ottimo |
| Puzzle Road (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Puzzled (Europa) | CGB | 99,5 % ottimo | 93,5 % buono |
| Puzznic (Japan) | DMG | 100,0 % ottimo | 99,8 % ottimo |
| Q Billion (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Q-bert II (Japan) | DMG | 100,1 % ottimo | 100,1 % ottimo |
| Q-bert II (USA/Europa) | DMG | 100,1 % ottimo | 100,1 % ottimo |
| QIX (Welt) | DMG | 100,0 % ottimo | 99,8 % ottimo |
| Qix Adventure (Europa) | CGB | 74,4 % limitato | 74,1 % limitato |
| Quarth (Japan) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Quest for Camelot (Europa) | CGB | 100,1 % ottimo | 99,9 % ottimo |
| Quiz Nihon Mukashibanashi - Athena no Hatena (Japan) | DMG | 100,8 % ottimo | 100,8 % ottimo |
| Quiz Sekai ha Show by Shoubai!! (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| R-Type (Japan) | DMG | 100,0 % ottimo | 99,6 % ottimo |
| R-Type II (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Racing Mini 4WD (Japan) | SGB | 99,9 % ottimo | 97,1 % buono |
| Racing Mini 4WD - Let's Go!! MAX (Japan) | SGB | 100,0 % ottimo | 97,3 % buono |
| Racing Tamashii (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Radar Mission (USA/Europa) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Radikal Bikers E Prototype | CGB | 82,3 % giocabile | 74,3 % limitato |
| Raging Fighter (USA/Europa) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Railway (Sachen 4-in-1 Vol. 5) (Unl) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Rainbow Islands (Europa) | CGB | 99,6 % ottimo | 99,1 % ottimo |
| Rainbow Prince (Unl) | DMG | 100,0 % ottimo | 97,4 % buono |
| Rampart (Japan) | DMG | 100,2 % ottimo | 100,2 % ottimo |
| Ranma Nibun no Ichi (Japan) | DMG | 100,1 % ottimo | 100,0 % ottimo |
| Ranma Nibun no Ichi - Kakugeki!! (Japan) | DMG | 100,1 % ottimo | 99,1 % ottimo |
| Ranma Nibun no Ichi - Part 2 (Japan) | DMG | 100,0 % ottimo | 99,7 % ottimo |
| Ray-Thunder (Japan) | DMG | 100,0 % ottimo | 95,5 % buono |
| Rayman (Europa) | CGB | 97,2 % buono | 92,7 % buono |
| Rayman 2 - The Great Escape Europe EnFrDeEsIt | CGB | 90,8 % giocabile | 85,7 % giocabile |
| Ready 2 Rumble Boxing (Europa) | CGB | 93,4 % buono | 89,4 % giocabile |
| Real Bout Special (Japan) | SGB | 100,1 % ottimo | 99,0 % ottimo |
| Red Arremer - Makai-Mura Gaiden (Japan) | DMG | 100,1 % ottimo | 100,0 % ottimo |
| Rekishi Masters 512 (Japan) | DMG | 101,4 % ottimo | 97,1 % buono |
| Rekishi Nendai Anki Point 240 (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Renju Club (Japan) | SGB | 99,9 % ottimo | 98,1 % ottimo |
| Rentaiou (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Reservoir Rat (Europa) | DMG | 100,1 % ottimo | 97,3 % buono |
| Reservoir Rat (Europa) | CGB | 95,6 % buono | 88,3 % giocabile |
| Resident Evil Gaiden (Europa) | CGB | 99,8 % ottimo | 97,9 % buono |
| Retrieve (Japan) | SGB | 99,9 % ottimo | 99,7 % ottimo |
| Return of the Ninja (Europa) | CGB | 73,2 % limitato | 74,9 % limitato |
| Riddick Bowe Boxing (Europa) | DMG | 100,0 % ottimo | 99,8 % ottimo |
| Ring Rage (Japan) | DMG | 100,0 % ottimo | 99,8 % ottimo |
| Rip-Tide Racer (Europa) | CGB | 100,0 % ottimo | 99,2 % ottimo |
| Roadster (Japan) | DMG | 100,1 % ottimo | 93,9 % buono |
| Roadsters Trophy (Europa) | CGB | 100,0 % ottimo | 100,0 % ottimo |
| Robin Hood (Europa) | CGB | 99,5 % ottimo | 96,8 % buono |
| Robin Hood - Prince of Thieves (Deutschland) | DMG | 100,0 % ottimo | 97,1 % buono |
| Robin Hood - Prince of Thieves (Europa) | DMG | 100,0 % ottimo | 97,1 % buono |
| Robin Hood - Prince of Thieves (Frankreich) | DMG | 100,0 % ottimo | 97,0 % buono |
| Robin Hood - Prince of Thieves (S) | DMG | 100,0 % ottimo | 96,9 % buono |
| Robocop (Japan) | DMG | 100,0 % ottimo | 98,0 % ottimo |
| RoboCop (Rev 1) (USA/Europa) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Robocop (USA) | CGB | 82,0 % giocabile | 81,7 % giocabile |
| Robocop 2 (Japan) | DMG | 100,0 % ottimo | 95,8 % buono |
| RoboCop versus The Terminator (Europa) | DMG | 100,0 % ottimo | 99,3 % ottimo |
| Robot Wars - Metal Mayhem (Europa) | CGB | 91,5 % giocabile | 84,8 % giocabile |
| Rock'n Monster!! (Japan) | SGB | 100,0 % ottimo | 99,9 % ottimo |
| Rocket Racer - La glisse De Lextreme (Frankreich) | CGB | 89,5 % giocabile | 74,7 % limitato |
| Rockman World (Japan) | DMG | 100,0 % ottimo | 99,8 % ottimo |
| Rockman World 2 (Japan) | DMG | 100,1 % ottimo | 99,9 % ottimo |
| Rockman World 3 (Japan) | DMG | 100,1 % ottimo | 89,4 % giocabile |
| Rockman World 4 (Japan) | DMG | 100,0 % ottimo | 98,0 % ottimo |
| Rockman World 5 (Japan) | SGB | 100,0 % ottimo | 96,1 % buono |
| Rodland (Europa) | DMG | 100,1 % ottimo | 99,9 % ottimo |
| Rodland (Japan) | DMG | 100,1 % ottimo | 99,9 % ottimo |
| Roger Clemens MVP Baseball (Japan) | DMG | 100,0 % ottimo | 98,3 % ottimo |
| Roland Garros French Open (Europa) | CGB | 99,9 % ottimo | 99,3 % ottimo |
| Ronaldo V.Football (Europa) | CGB | 98,1 % ottimo | 97,7 % buono |
| Roswell Conspiracies - Aliens, Myths & Legends (Europa) | CGB | 84,5 % giocabile | 76,2 % limitato |
| Rubble Saver (Japan) | DMG | 100,0 % ottimo | 99,6 % ottimo |
| Rubble Saver II (Japan) | DMG | 100,0 % ottimo | 99,4 % ottimo |
| Rugrats - Typisch Angelica (Deutschland) | CGB | 99,2 % ottimo | 98,9 % ottimo |
| Rugrats Movie, The (USA) | CGB | 98,9 % ottimo | 98,1 % ottimo |
| Sa-Ga 2 - Hihou Densetsu (Rev 1) (Japan) | DMG | 100,0 % ottimo | 98,4 % ottimo |
| Sa-Ga 2 - Hihou Densetsu (Welt) (Ja) (Rev 1) (Collection of SaGa) | DMG | 100,0 % ottimo | 98,4 % ottimo |
| Sa-Ga 3 - Jikuu no Hasha (Welt) (Ja) (Collection of SaGa) | DMG | 100,0 % ottimo | 98,3 % ottimo |
| Sabrina - The Animated Series - Zapped (Europa) | CGB | 98,7 % ottimo | 94,6 % buono |
| SaGa 2 - Hihou Densetsu (Japan) | DMG | 100,0 % ottimo | 98,4 % ottimo |
| SaGa 3 - Jikuu no Hasha (Japan) | DMG | 100,0 % ottimo | 98,3 % ottimo |
| Sagaia (Japan) | DMG | 100,0 % ottimo | 99,5 % ottimo |
| Same Game (Japan) | SGB | 99,8 % ottimo | 97,5 % buono |
| Sangokushi - GameBoy Han (Japan) | DMG | 100,9 % ottimo | 97,9 % buono |
| Sanrio Carnival (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Sanrio Carnival 2 (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Sanrio Uranai Party (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Sanrio Uranai Party (Rev 1) (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Santa Claus Junior (Europa) | CGB | 93,8 % buono | 83,4 % giocabile |
| Satoru Nakajima - F-1 Hero '91 (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Satoru Nakajima - F-1 Hero - The Graded Driver '92 (Japan) | DMG | 100,0 % ottimo | 97,2 % buono |
| Schiffe Versenken (Deutschland) | DMG | 100,4 % ottimo | 100,4 % ottimo |
| Scotland Yard (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Scrabble (Europa) | CGB | 88,7 % giocabile | 85,9 % giocabile |
| SD Command Gundam - G-Arms (Deutschland) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| SD Gundam Gaiden - Lacroan' Heroes (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| SD Hiryuu no Ken Gaiden (Japan) | SGB | 100,1 % ottimo | 99,6 % ottimo |
| SD Hiryuu no Ken Gaiden 2 (Japan) (SGB Enhanced) | SGB | 100,1 % ottimo | 99,8 % ottimo |
| SD Lupin III - Kinko Yaburi Daisakusen (Japan) | DMG | 100,3 % ottimo | 95,9 % buono |
| SD Saint Seiya Paradise (Japan) | DMG | 100,0 % ottimo | 99,0 % ottimo |
| SD Sengokuden - Kunitori Monogatari (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| SD Sengokuden 2 - Tenka Touitsu Hen (Japan) | DMG | 100,0 % ottimo | 99,8 % ottimo |
| SD Sengokuden 3 - Chijou Saikyou Hen (Japan) | DMG | 100,0 % ottimo | 99,6 % ottimo |
| Sea Battle (Europa) | DMG | 100,3 % ottimo | 100,3 % ottimo |
| Seaside Volley (Japan) | DMG | 100,1 % ottimo | 99,9 % ottimo |
| Seiken Densetsu (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Seiken Densetsu - Final Fantasy Gaiden (Japan) (Seiken Densetsu Collection) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Selection - Erabareshi Mono (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Selection I & II (Japan) | SGB | 100,1 % ottimo | 100,1 % ottimo |
| Selection II (Japan) | DMG | 100,2 % ottimo | 100,2 % ottimo |
| Sengoku Ninja-kun - Ninja Taro (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Sensible Soccer - European Champions (Europa) | DMG | 100,0 % ottimo | 99,5 % ottimo |
| Serpent (Japan) | DMG | 100,1 % ottimo | 100,1 % ottimo |
| Sesame Street - Elmo's 123s (GB Compatible) (Europa) | CGB | 100,2 % ottimo | 99,3 % ottimo |
| Sesame Street - Elmo's ABCs (GB Compatible) (Europa) | CGB | 100,2 % ottimo | 98,1 % ottimo |
| Sesame Street Sports (Europa) | CGB | 86,5 % giocabile | 88,9 % giocabile |
| Sewing Machine Operation Software (Europa) (En/Fr/De/It) (GB Compatible) | CGB | 100,0 % ottimo | 96,6 % buono |
| Shadow Warriors (Europa) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Shanghai (Activision) (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Shanghai (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Shanghai Pocket (Japan) | SGB | 100,1 % ottimo | 99,2 % ottimo |
| Shantae (USA) | CGB | 92,0 % buono | 73,4 % limitato |
| Shelly Club (Europa) (En/Fr/De/Es/It) | CGB | 99,9 % ottimo | 98,5 % ottimo |
| Shikakui Atama wo Maruku Suru (Japan) | DMG | 101,3 % ottimo | 100,9 % ottimo |
| Shikakui Atama wo Maruku Suru - Nanmon no Shou (Japan) | DMG | 100,0 % ottimo | 90,6 % giocabile |
| Shikinjou (Japan) | DMG | 100,7 % ottimo | 100,1 % ottimo |
| Shin Nihon Pro Wrestling Tokon Sanjushi (Japan) | DMG | 100,1 % ottimo | 97,7 % buono |
| Shinri Game 2, The - Daihan Hen (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Shinri Game, The (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Shippo de Bun! (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Shisenshou - Match-Mania (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Shonen Ashibe - Yuuenchi Panic (Japan) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Shou Hyper Fish (Japan) | SGB | 100,3 % ottimo | 98,9 % ottimo |
| Shougi (Japan) | DMG | 99,3 % ottimo | 99,3 % ottimo |
| Shougi Saikyou (Japan) | SGB | 100,0 % ottimo | 99,9 % ottimo |
| Shougi Saikyou (SGB Enhanced) (Japan) | SGB | 100,0 % ottimo | 99,9 % ottimo |
| Shuyaku Sentai Irem Fighter (Japan) | DMG | 100,0 % ottimo | 97,6 % buono |
| Simpsons, The - Bart & the Beanstalk (Japan) | DMG | 100,7 % ottimo | 92,1 % buono |
| Skate or Die - Bad 'N Rad (Europa) | DMG | 100,2 % ottimo | 99,8 % ottimo |
| Sky Ace (Sachen 4-in-1 Vol. 7) (Unl) | DMG | 100,1 % ottimo | 86,6 % giocabile |
| SMARTCOM (Europa) (Unl) | CGB | non giocabile | non giocabile |
| Smurfs 2, The (Europa) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Smurfs 3, The (Europa) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Smurfs Nightmare, The (Europa) | CGB | 100,0 % ottimo | 93,7 % buono |
| Smurfs, The (Europa) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Smurfs, The (Rev 1) (SGB Enhanced) (USA/Europa) | SGB | 100,0 % ottimo | 98,2 % ottimo |
| Sneaky Snakes (USA/Europa) | DMG | 100,2 % ottimo | 100,2 % ottimo |
| Snoopy - Magic Show (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Snoopy no Hajimete no Otsukai (Japan) | SGB | 100,0 % ottimo | 100,0 % ottimo |
| Snoopy Tennis (Europa) | CGB | 88,0 % giocabile | 77,6 % limitato |
| Snow Bros Jr. (Japan) | DMG | 100,0 % ottimo | 99,8 % ottimo |
| Snow Brothers (Europa) | DMG | 100,0 % ottimo | 99,8 % ottimo |
| Snow White and the Seven Dwarfs (Europa) (M9) | CGB | 99,7 % ottimo | 96,7 % buono |
| SnowCross (Europa) | CGB | 91,3 % giocabile | 90,4 % giocabile |
| Soccer (EA) | SGB | 100,1 % ottimo | 91,4 % giocabile |
| Soccer (Japan) | DMG | 100,5 % ottimo | 90,5 % giocabile |
| Soccer Boy (Japan) | DMG | 100,2 % ottimo | 99,0 % ottimo |
| Soccer Manager (Europa) | CGB | 67,2 % limitato | 68,4 % limitato |
| SolarStriker (Welt) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Soldam (Japan) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Solitaire (Japan) | DMG | 100,1 % ottimo | 100,1 % ottimo |
| Solomon's Club (Europa) | DMG | 100,1 % ottimo | 100,0 % ottimo |
| Solomon's Club (Japan) | DMG | 100,1 % ottimo | 100,0 % ottimo |
| Sonic 3D Blast 5 (Unl) | DMG | 111,1 % ottimo | 111,1 % ottimo |
| Sonic 6 (Unl) | DMG | 100,0 % ottimo | 96,6 % buono |
| Soreyuke! Speedy Gonzales (Japan) | DMG | 100,0 % ottimo | 99,4 % ottimo |
| Soreyuke!! Kid (Japan) | DMG | 100,2 % ottimo | 98,8 % ottimo |
| Soukoban (Japan) | DMG | 100,2 % ottimo | 100,2 % ottimo |
| Soukoban 2 (Japan) | DMG | 100,1 % ottimo | 99,9 % ottimo |
| Space Invaders (Japan) | DMG | 100,0 % ottimo | 99,6 % ottimo |
| Spacestation Silicon Valley (Europa) | CGB | 98,5 % ottimo | 90,6 % giocabile |
| Spanky's Quest (Europa) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Spartan X (Japan) | DMG | 100,1 % ottimo | 100,0 % ottimo |
| Speedball 2 - Brutal Deluxe (USA/Europa) | DMG | 100,0 % ottimo | 99,3 % ottimo |
| Spider-Man (Frankreich) | CGB | 99,2 % ottimo | 94,9 % buono |
| Spirit of F-1, The (Europa) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Spiritual Warfare (USA) (Unl) | DMG | 117,7 % ottimo | 100,2 % ottimo |
| Spirou - La Panque Mecanique (Europa) | CGB | 99,9 % ottimo | 92,1 % buono |
| Splitz (Europa) | DMG | 100,0 % ottimo | 99,6 % ottimo |
| Splitz (Japan) | DMG | 100,0 % ottimo | 99,6 % ottimo |
| Sports Collection (Japan) | DMG | 100,3 % ottimo | 98,9 % ottimo |
| Spot (Japan) | DMG | 100,2 % ottimo | 100,1 % ottimo |
| Spot - The Cool Adventure (Japan) | DMG | 100,0 % ottimo | 97,0 % buono |
| Spot - The Video Game (Europa) | DMG | 100,2 % ottimo | 100,1 % ottimo |
| Spy vs. Spy (Europa) | CGB | 98,7 % ottimo | 98,6 % ottimo |
| SS Spinner - Yo for it (Japan) | SGB | 100,1 % ottimo | 94,9 % buono |
| Star Sweep (Japan) | SGB | 100,1 % ottimo | 99,8 % ottimo |
| Star Trek - Generations - Beyond the Nexus (Europa) | SGB | 100,0 % ottimo | 100,0 % ottimo |
| Star Trek - The Next Generation (Deutschland) | DMG | 100,4 % ottimo | 100,0 % ottimo |
| Star Trek - The Next Generation (S) | DMG | 100,4 % ottimo | 100,0 % ottimo |
| Star Wars (Europa) | DMG | 100,0 % ottimo | 98,3 % ottimo |
| Star Wars (Rev 1) (USA/Europa) | DMG | 100,0 % ottimo | 98,2 % ottimo |
| Star Wars - The Empire Strikes Back (USA/Europa) | DMG | 100,0 % ottimo | 91,9 % giocabile |
| Star Wars Episode I - Obi-Wan's Adventures (Europa) | CGB | 87,8 % giocabile | 77,9 % limitato |
| Stranded Kids (Europa) | CGB | 98,7 % ottimo | 96,0 % buono |
| Street Fighter Alpha - Warriors' Dreams (Europa) | CGB | 99,2 % ottimo | 93,7 % buono |
| Street Fighter II (Japan) | SGB | 100,0 % ottimo | 99,8 % ottimo |
| Street Fighter II (USA/Europa) | SGB | 100,0 % ottimo | 99,9 % ottimo |
| Street Racer (Japan) | DMG | 100,2 % ottimo | 99,8 % ottimo |
| Street Rider (Sachen 4-in-1 Vol. 1) (Unl) | DMG | 100,0 % ottimo | 89,1 % giocabile |
| Stuart Little - The Journey Home (Fr/De) (Europa) | CGB | 99,2 % ottimo | 92,3 % buono |
| Sumou Fighter - Toukaidou Basho (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Super Ayanami Discovery SlideShow V1.1 (Unl) | DMG | 100,0 % ottimo | 98,6 % ottimo |
| Super B-Daman - Fighting Phoenix (SGB Enhanced) (Japan) | SGB | 100,2 % ottimo | 98,1 % ottimo |
| Super Battletank (Europa) | DMG | 100,2 % ottimo | 99,3 % ottimo |
| Super Bikkuriman - Densetsu no Sekiban (Japan) | DMG | 100,0 % ottimo | 98,1 % ottimo |
| Super Black Bass Pocket (Japan) | SGB | 100,1 % ottimo | 98,4 % ottimo |
| Super Black Bass Pocket 2 (Japan) | SGB | 98,6 % ottimo | 97,8 % buono |
| Super Bombliss (Japan) | SGB | 100,2 % ottimo | 98,2 % ottimo |
| Super Breakout! (Europa) | CGB | 100,0 % ottimo | 100,0 % ottimo |
| Super Chase H.Q. (USA/Europa) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Super Chinese Fighter GB (Japan) | SGB | 100,0 % ottimo | 99,9 % ottimo |
| Super Chinese Land (Japan) | DMG | 100,2 % ottimo | 100,0 % ottimo |
| Super Chinese Land 1.2.3.Dash (Japan) | SGB | 100,2 % ottimo | 100,1 % ottimo |
| Super Chinese Land 2 (Japan) | DMG | 100,1 % ottimo | 100,1 % ottimo |
| Super Chinese Land 3 (Japan) | SGB | 100,1 % ottimo | 100,0 % ottimo |
| Super Donkey Kong GB (SGB Enhanced) (Japan) | SGB | 100,0 % ottimo | 92,4 % buono |
| Super Hunchback (Europa) | DMG | 100,0 % ottimo | 99,0 % ottimo |
| Super Hunchback (Japan) | DMG | 100,0 % ottimo | 99,0 % ottimo |
| Super James Pond (Europa) | DMG | 100,1 % ottimo | 99,6 % ottimo |
| Super Mario 4 (Unl) [p1] | DMG | 100,1 % ottimo | 99,0 % ottimo |
| Super Mario Bros. Deluxe (USA/Europa) | CGB | 99,8 % ottimo | 98,8 % ottimo |
| Super Mario Land (Welt) | DMG | 100,1 % ottimo | 100,0 % ottimo |
| Super Mario Land (Welt) (Rev 1) | DMG | 100,1 % ottimo | 100,0 % ottimo |
| Super Mario Land 2 - 6 Golden Coins (Rev 1) (USA/Europa) | DMG | 100,1 % ottimo | 99,6 % ottimo |
| Super Mario Land 2 - 6 Golden Coins (USA/Europa) | DMG | 100,1 % ottimo | 99,6 % ottimo |
| Super Mario Land 2 - 6 Golden Coins Rev 2 (USA/Europa) | DMG | 100,1 % ottimo | 99,6 % ottimo |
| Super Mario Land 2 - 6-tsu no Kinka (Japan) | DMG | 100,1 % ottimo | 99,6 % ottimo |
| Super Mario Land 2 - 6-tsu no Kinka (Rev 1) (Japan) | DMG | 100,1 % ottimo | 99,6 % ottimo |
| Super Mario Land 2 - 6-tsu no Kinka (Rev 2) (Japan) | DMG | 100,1 % ottimo | 99,6 % ottimo |
| Super Momotarou Dentetsu (Japan) | DMG | 100,2 % ottimo | 97,0 % buono |
| Super Momotarou Dentetsu II (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Super Pachinko Taisen (Japan) | SGB | 100,0 % ottimo | 99,4 % ottimo |
| Super R.C. Pro-Am (USA/Europa) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Super Robot Taisen (Japan) | DMG | 100,0 % ottimo | 99,8 % ottimo |
| Super Snakey (Japan) | SGB | 99,9 % ottimo | 99,8 % ottimo |
| Super Street Basketball (Japan) | DMG | 100,2 % ottimo | 98,8 % ottimo |
| Super Street Basketball 2 (Japan) | SGB | 100,2 % ottimo | 82,0 % giocabile |
| Supercross Freestyle (Europa) | CGB | 96,9 % buono | 86,1 % giocabile |
| Supreme Snowboarding (Europa) | CGB | 91,3 % giocabile | 70,1 % limitato |
| Suske en Wiske - De Tijdtemmers ~ Bob et Bobette - Les Dompteurs du Temps (Fr/Nl) (Europa) | CGB | 100,0 % ottimo | 96,6 % buono |
| Suzuki Alstare Extreme Racing (Europa) | CGB | 99,5 % ottimo | 79,2 % limitato |
| Swing (Deutschland) | CGB | 96,5 % buono | 97,3 % buono |
| SWIV (Europa) | CGB | 96,4 % buono | 95,8 % buono |
| Sword of Hope, The (Deutschland) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Sword of Hope, The (S) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Sword of Hope, The (Sw) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Sword of Su Zi, The - Trial Version (Unl) (V1.1) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Sylvester and Tweety (Europa) | CGB | 100,0 % ottimo | 99,8 % ottimo |
| T2 - The Arcade Game (Japan) | DMG | 100,0 % ottimo | 99,8 % ottimo |
| Taachiyan (Japan) | SGB | 100,0 % ottimo | 98,5 % ottimo |
| Tabaluga (Deutschland) | CGB | 100,0 % ottimo | 99,8 % ottimo |
| Taikyoku Renju (Japan) | DMG | 100,1 % ottimo | 100,0 % ottimo |
| Taito Variety Pack (Japan) | DMG | 100,0 % ottimo | 99,5 % ottimo |
| Taiyou no Tenshi Marlowe - Ohanabatake ha Dai-Panic (Japan) | DMG | 100,1 % ottimo | 99,7 % ottimo |
| Taiyou no Yuusha - Fighbird GB (Japan) | DMG | 100,1 % ottimo | 99,2 % ottimo |
| Takahashi Meijin no Bouken Shima II (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Takahashi Meijin no Bouken Shima III (Japan) | DMG | 100,2 % ottimo | 100,1 % ottimo |
| Tale Spin (Europa) | DMG | 100,2 % ottimo | 99,8 % ottimo |
| Tamagotchi (Frankreich) | SGB | 98,0 % ottimo | 90,6 % giocabile |
| Tamagotchi (Japan) | SGB | 97,6 % buono | 89,9 % giocabile |
| Tamagotchi (USA/Europa) | SGB | 97,9 % buono | 90,4 % giocabile |
| Tamagotchi 2 (Japan) | SGB | 99,3 % ottimo | 98,7 % ottimo |
| Tamagotchi 3 (Japan) | SGB | 100,3 % ottimo | 100,0 % ottimo |
| Taruru-To 2 (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Tarzan (Frankreich) | CGB | 98,6 % ottimo | 89,7 % giocabile |
| Tasmania Story (Japan) | DMG | 100,0 % ottimo | 83,3 % giocabile |
| Tatsujin Techou (Japan) | DMG | 101,1 % ottimo | 101,1 % ottimo |
| Taxi 2 (Frankreich) | CGB | 90,4 % giocabile | 75,1 % limitato |
| Taxi 3 (Frankreich) | CGB | 79,5 % limitato | 65,2 % limitato |
| Taz-Mania (Europa) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Tazmanian Devil - Munching Madness (Europa) | CGB | 100,0 % ottimo | 86,4 % giocabile |
| TDL Fantasy Tour (Japan) | SGB | 100,1 % ottimo | 94,2 % buono |
| Tecmo Bowl (Japan) | DMG | 100,3 % ottimo | 88,8 % giocabile |
| Teenage Mutant Hero Turtles - Back from the Sewers (Europa) | DMG | 100,1 % ottimo | 100,1 % ottimo |
| Teenage Mutant Hero Turtles - Fall of the Foot Clan (Europa) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Teenage Mutant Hero Turtles III - Radical Rescue (Europa) | DMG | 100,0 % ottimo | 96,1 % buono |
| Teenage Mutant Ninja Turtles (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Teenage Mutant Ninja Turtles 2 (Japan) | DMG | 100,1 % ottimo | 100,1 % ottimo |
| Teenage Mutant Ninja Turtles 3 - Turtles Kiki Ippatsu (Japan) | DMG | 100,0 % ottimo | 94,7 % buono |
| Tekichuu Rush (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Tekkyu Fight! - The Great Battle Gaiden (Japan) | DMG | 100,0 % ottimo | 99,8 % ottimo |
| Tenchi Wo Kurau (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Tenjin Kaisen - Mercenary Force (Japan) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Tenjin Kaisen 2 (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Tennis (Welt) | DMG | 100,1 % ottimo | 99,0 % ottimo |
| Tensai Bakabon (Japan) | DMG | 100,0 % ottimo | 99,2 % ottimo |
| Terminator 2 - Judgment Day (USA/Europa) | DMG | 100,0 % ottimo | 95,6 % buono |
| Tesserae (Europa) | DMG | 100,4 % ottimo | 100,4 % ottimo |
| Test Drive 6 (Europa) | CGB | 100,1 % ottimo | 90,1 % giocabile |
| Test Drive 6 (GB Compatible) (Europa) | CGB | 100,1 % ottimo | 90,1 % giocabile |
| Tetris (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Tetris (Welt, Rev, A) | DMG | 101,2 % ottimo | 101,2 % ottimo |
| Tetris 2 (USA/Europa) | SGB | 99,6 % ottimo | 98,8 % ottimo |
| Tetris 2 (USA/Europa) (Rev 1) (SGB Enhanced) | SGB | 99,6 % ottimo | 98,8 % ottimo |
| Tetris Flash (Japan) | SGB | 99,6 % ottimo | 98,8 % ottimo |
| Tetris Plus (Japan) | SGB | 100,0 % ottimo | 100,0 % ottimo |
| TG Rally 2 (Europa) | CGB | 63,2 % limitato | 56,1 % appena giocabile |
| Three Lions (USA) | CGB | 72,4 % limitato | 62,6 % limitato |
| Thunderbirds (Europa) | CGB | 99,0 % ottimo | 88,5 % giocabile |
| Thunderbirds (Europa, En/Fr/De/Es/It) | CGB | 99,0 % ottimo | 88,5 % giocabile |
| Thunderbirds (Japan) | DMG | 100,0 % ottimo | 96,9 % buono |
| Tiger A Dragon (Unl) | CGB | 97,7 % buono | 95,8 % buono |
| Tintin in Tibet (Europa) | CGB | 98,5 % ottimo | 97,4 % buono |
| Tintin in Tibet (Europa) (En/Es/It/Sv) (SGB Enhanced) | SGB | 99,8 % ottimo | 97,8 % buono |
| Tintin in Tibet (SGB Enhanced) (Europa) | SGB | 99,8 % ottimo | 98,4 % ottimo |
| Tiny One Gameboy (Japan) | DMG | 100,0 % ottimo | 99,3 % ottimo |
| Tiny One Gameboy Special Use - 5-3 Bright Season (Japan) | DMG | 100,0 % ottimo | 99,3 % ottimo |
| Tiny Toon Advantures - Dizzy's Candy Quest (Europa) | CGB | 93,0 % buono | 91,0 % giocabile |
| Tiny Toon Adventures - Babs' Big Break (Japan) | DMG | 100,0 % ottimo | 98,4 % ottimo |
| Tiny Toon Adventures - Babs' Big Break (USA/Europa) | DMG | 100,0 % ottimo | 98,4 % ottimo |
| Tiny Toon Adventures - Buster Saves the Day (Europa) | CGB | 98,4 % ottimo | 87,5 % giocabile |
| Tiny Toon Adventures - Wacky Sports (Europa) | DMG | 100,0 % ottimo | 99,5 % ottimo |
| Tiny Toon Adventures 2 (Japan) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Tiny Toon Adventures 3 (Japan) | DMG | 100,0 % ottimo | 99,2 % ottimo |
| Tip Off (Europa) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Titi - Le Tour du Monde en 80 Chats (Frankreich) | CGB | 99,4 % ottimo | 93,8 % buono |
| Titus the Fox (Europa) | CGB | 100,0 % ottimo | 99,8 % ottimo |
| To-Heart Columns (Japan) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Tokio Senki (Japan) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Tokoro Jr. (Japan) | SGB | 100,0 % ottimo | 100,0 % ottimo |
| Tom and Jerry (Japan) | DMG | 100,1 % ottimo | 97,6 % buono |
| Tom and Jerry - Mouse Hunt (Europa) | CGB | 87,9 % giocabile | 89,4 % giocabile |
| Tom and Jerry - Mousehunt (Europa) (En/Fr/De/Es/It) (Rev 1) | CGB | 88,0 % giocabile | 89,5 % giocabile |
| Tom and Jerry in Mouse Attacks (Europa) | CGB | 89,2 % giocabile | 74,9 % limitato |
| Tom and Jerry Part 2 (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Tomb Raider (USA/Europa) | CGB | 94,1 % buono | 90,6 % giocabile |
| Tomb Raider - Curse of the Sword (USA/Europa) | CGB | 95,7 % buono | 92,7 % buono |
| Tomb Raider 2 Unl C | CGB | 95,5 % buono | 96,7 % buono |
| Tomb Raider Unl C | CGB | 94,8 % buono | 89,1 % giocabile |
| Tonic Trouble (Europa) | CGB | 99,9 % ottimo | 99,9 % ottimo |
| Tonka Raceway (Europa) | CGB | 86,6 % giocabile | 74,5 % limitato |
| Toonsylvania (Europa) | CGB | 99,8 % ottimo | 95,5 % buono |
| Tootuff (Europa) | CGB | 98,8 % ottimo | 93,7 % buono |
| Top Gear Rally (Europa) | CGB | 73,7 % limitato | 69,8 % limitato |
| Top Gear Rally 2 (Europa) | CGB | 63,2 % limitato | 56,1 % appena giocabile |
| Top Gun - Guts & Glory (USA/Europa) | DMG | 100,0 % ottimo | 90,0 % giocabile |
| Torpedo Range (Japan) | DMG | 100,0 % ottimo | 99,0 % ottimo |
| Total Carnage (USA/Europa) | DMG | 100,0 % ottimo | 99,8 % ottimo |
| Total Soccer 2000 (Europa) | CGB | 98,7 % ottimo | 88,0 % giocabile |
| Totsugeki Valations (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Totsugeki! Ponkotsu Tank (Japan) | DMG | 100,0 % ottimo | 99,5 % ottimo |
| Tottemo! Luckyman (Japan) | SGB | 100,1 % ottimo | 98,6 % ottimo |
| Tower of Druaga, The (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Toy Story (SGB Enhanced) (Europa) | SGB | 99,9 % ottimo | 83,9 % giocabile |
| Toy Story Racer (Europa) | CGB | 97,0 % buono | 91,4 % giocabile |
| Track Meet (Japan) | DMG | 100,0 % ottimo | 88,9 % giocabile |
| Trap & Turn (Sachen) | DMG | 100,0 % ottimo | 97,6 % buono |
| Trappers Tengoku - Spy vs Spy (Japan) | DMG | 100,3 % ottimo | 100,2 % ottimo |
| Trick Boarder (Europa) | CGB | 78,2 % limitato | 79,9 % limitato |
| Trip World (Europa) | DMG | 100,0 % ottimo | 96,5 % buono |
| Trip World (Japan) | DMG | 100,0 % ottimo | 96,5 % buono |
| Trump Boy (Japan) | DMG | 99,8 % ottimo | 99,8 % ottimo |
| Trump Boy II (Japan) | DMG | 99,8 % ottimo | 99,8 % ottimo |
| Trump Collection GB (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Tsume Go Series 1 - Fujisawa Hideyuki Meiyo Kisei (Japan) | SGB | 100,0 % ottimo | 100,0 % ottimo |
| Tsume Shougi - Hyakuban Shoubu (Japan) | DMG | 100,1 % ottimo | 100,1 % ottimo |
| Tsume Shougi - Kamiki Godan (Japan) | SGB | 100,0 % ottimo | 99,5 % ottimo |
| Tsume Shougi - Mondai Teikyou Shougi Sekai (Japan) | DMG | 100,2 % ottimo | 99,4 % ottimo |
| Tsumego (Japan) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Tsuri Sensei (Japan) | SGB | 100,0 % ottimo | 90,7 % giocabile |
| Tumble Pop (Japan) | DMG | 100,0 % ottimo | 99,0 % ottimo |
| Turok - Battle of the Bionosaurs (Japan) | DMG | 100,0 % ottimo | 99,7 % ottimo |
| Turok - Battle of the Bionosaurs (USA/Europa) | DMG | 100,0 % ottimo | 99,8 % ottimo |
| Turok 3 - Shadow of Oblivion (Europa) | CGB | 99,7 % ottimo | 63,0 % non giocabile |
| Turrican (USA/Europa) | DMG | 100,0 % ottimo | 98,3 % ottimo |
| TV Champion (Japan) | SGB | 100,1 % ottimo | 99,5 % ottimo |
| Tweenies - Doodles' Bones (En/De/Es/It) (Europa) | CGB | 99,1 % ottimo | 86,7 % giocabile |
| Tweenies - Doodles' Bones (Europa) | CGB | 99,0 % ottimo | 86,4 % giocabile |
| Tweety's High-Flying Adventure (En/Es/It) (Europa) | CGB | 99,4 % ottimo | 94,0 % buono |
| Tweety's High-Flying Adventures (En/Fr/De) (Europa) | CGB | 99,4 % ottimo | 94,0 % buono |
| Twin (Japan) | DMG | 100,0 % ottimo | 97,4 % buono |
| Twin (Japan) | DMG | 100,0 % ottimo | 97,2 % buono |
| TwinBee da!! (Japan) | DMG | 100,0 % ottimo | 99,6 % ottimo |
| Uchuu no Kishi Tekkaman Blade (Japan) | DMG | 100,0 % ottimo | 99,2 % ottimo |
| Uchuu Senkan Yamato (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| UEFA 2000 (Europa) | CGB | 97,3 % buono | 97,0 % buono |
| Ultima - Runes of Virtue (Japan) | DMG | 100,3 % ottimo | 100,1 % ottimo |
| Ultima - Runes of Virtue II (Japan) | DMG | 100,0 % ottimo | 99,3 % ottimo |
| Ultimate Fighting Championship (Europa) | CGB | 91,2 % giocabile | 79,1 % limitato |
| Ultimate Surfing (Europa) | CGB | 82,8 % giocabile | 74,8 % limitato |
| Ultraman (Japan) | DMG | 100,0 % ottimo | 98,9 % ottimo |
| Ultraman Ball (Japan) | SGB | 100,0 % ottimo | 99,6 % ottimo |
| Ultraman Chou Toushi Gekiden (Japan) | SGB | 100,1 % ottimo | 99,8 % ottimo |
| Ultraman Club (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Umaban Club (Japan) | DMG | 100,9 % ottimo | 100,8 % ottimo |
| Umi no Nushi Tsuri 2 (Japan) | SGB | 99,7 % ottimo | 88,5 % giocabile |
| Undercover Cops Gaiden - Hakaishin Garumaa (Japan) | DMG | 100,1 % ottimo | 100,1 % ottimo |
| Undoukai (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Uno (Europa) | CGB | 99,9 % ottimo | 99,3 % ottimo |
| Uno - Small World (Japan) | DMG | 100,1 % ottimo | 100,1 % ottimo |
| Uno 2 - Small World (Japan) | SGB | 100,0 % ottimo | 100,0 % ottimo |
| Uoozu (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Urusei Yatsura - Miss Tomobiki wo Saguse! (Japan) | DMG | 100,0 % ottimo | 99,7 % ottimo |
| V-Rally - Championship Edition (Europa) | CGB | 75,7 % limitato | 61,9 % limitato |
| Vattle Giuce (Japan) | DMG | 100,0 % ottimo | 99,2 % ottimo |
| Vegas Games (Europa) | CGB | 100,0 % ottimo | 99,7 % ottimo |
| Velious - Roland no Majuu (Japan) | DMG | 100,2 % ottimo | 100,2 % ottimo |
| Velious II - Fukushuu no Jashin (Japan) | DMG | 100,2 % ottimo | 98,8 % ottimo |
| Versus Hero - Kakutou Ou heno Michi (Japan) | DMG | 100,1 % ottimo | 99,9 % ottimo |
| Vex Block (Sachen) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| VIP (Europa) | CGB | 99,5 % ottimo | 97,0 % buono |
| Virtual Wars (Japan) | DMG | 92,1 % buono | 87,7 % giocabile |
| Vitamina Oukoku Monogatari (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Volley Fire (Japan) | DMG | 100,0 % ottimo | 98,8 % ottimo |
| VS Battler (Japan) | DMG | 100,1 % ottimo | 100,0 % ottimo |
| Wacky Races (Europa) | CGB | 94,1 % buono | 90,7 % giocabile |
| Walt Disney World Quest - Magical Racing Tour (Europa) | CGB | 99,7 % ottimo | 96,6 % buono |
| Wapiko no Waku Waku Stamp Ralley! - Kingyo Chuuihou! (Japan) | DMG | 100,1 % ottimo | 100,1 % ottimo |
| Wario Blast featuring Bomberman! (SGB Enhanced) (USA/Europa) | SGB | 100,2 % ottimo | 100,1 % ottimo |
| Wario Land - Super Mario Land 3 (Welt) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Wario Land 3 (Welt) | CGB | 99,6 % ottimo | 99,3 % ottimo |
| Wario Land II (SGB Enhanced) (USA/Europa) | SGB | 100,1 % ottimo | 99,1 % ottimo |
| Warrior (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Water World (Europa) | DMG | 100,1 % ottimo | 97,8 % buono |
| Wave Race (USA/Europa) | DMG | 100,0 % ottimo | 99,7 % ottimo |
| Wedding Peach - Jamapii Panic (Japan) | SGB | 100,0 % ottimo | 95,7 % buono |
| Welcome Nakayoshi Park (Japan) | DMG | 100,2 % ottimo | 99,1 % ottimo |
| Wendy - Der Traum von Arizona (Deutschland) | CGB | 99,7 % ottimo | 96,6 % buono |
| Wetrix GB (Europa) | CGB | 100,1 % ottimo | 100,0 % ottimo |
| Wheel of Fortune (Deutschland) | DMG | 100,1 % ottimo | 99,9 % ottimo |
| Who Framed Roger Rabbit (Europa) | DMG | 100,2 % ottimo | 100,1 % ottimo |
| Who Framed Roger Rabbit (S) | DMG | 100,2 % ottimo | 100,1 % ottimo |
| Wings of Fury (Europa) | CGB | 100,0 % ottimo | 96,9 % buono |
| Winner's Horse (Japan) | DMG | 100,0 % ottimo | 98,8 % ottimo |
| Winnie the Pooh - Adventures in the 100 Acre Wood (Europa) | CGB | 100,0 % ottimo | 98,0 % ottimo |
| Wizardry Gaiden 1 - Suffering of the Queen (Japan) | DMG | 100,6 % ottimo | 97,3 % buono |
| Wizardry Gaiden 2 - Curse of the Ancient Emperor (Japan) | DMG | 101,2 % ottimo | 97,9 % buono |
| Wizardry Gaiden 3 - Scripture of the Dark (Japan) | DMG | 101,1 % ottimo | 98,2 % ottimo |
| Wizards & Warriors Chapter X - The Fortress of Fear (USA/Europa) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Woody Woodpecker (Europa) | CGB | 100,3 % ottimo | 99,9 % ottimo |
| Woody Woodpecker Racing (USA) | CGB | 67,6 % limitato | 61,0 % limitato |
| World Beach Volley - 1992 GB Cup (Europa) | DMG | 101,5 % ottimo | 101,5 % ottimo |
| World Beach Volleyball 1991 GB Cup (Japan) | DMG | 101,5 % ottimo | 101,5 % ottimo |
| World Bowling (Japan) | DMG | 100,0 % ottimo | 98,5 % ottimo |
| World Cup '98 (Europa) | SGB | 100,0 % ottimo | 98,7 % ottimo |
| World Cup (Japan) | DMG | 100,1 % ottimo | 87,6 % giocabile |
| World Cup Striker (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| World Cup USA '94 (Europa) | DMG | 100,0 % ottimo | 97,0 % buono |
| World Cup USA '94 (Japan) | DMG | 100,0 % ottimo | 97,0 % buono |
| World Ice Hockey (Japan) | DMG | 100,2 % ottimo | 97,4 % buono |
| World Soccer GB (Japan) | SGB | 100,0 % ottimo | 87,8 % giocabile |
| Worm Visitor (Sachen 4-in-1 Vol. 5) (Unl) | DMG | 100,0 % ottimo | 99,9 % ottimo |
| Worms Armageddon (Europa) | CGB | 96,4 % buono | 97,7 % buono |
| WWF King of the Ring (Japan) | DMG | 100,0 % ottimo | 99,8 % ottimo |
| WWF Superstars (Japan) | DMG | 100,1 % ottimo | 98,2 % ottimo |
| WWF Superstars (USA/Europa) | DMG | 100,0 % ottimo | 98,1 % ottimo |
| WWF Superstars 2 (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| WWF Superstars 2 (USA/Europa) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| X - Xekkusu (Japan) | DMG | 100,2 % ottimo | 86,2 % giocabile |
| X-Men - Wolverine's Rage (Europa) | CGB | 100,0 % ottimo | 99,7 % ottimo |
| Xenon 2 - Megablast (Japan) | DMG | 100,0 % ottimo | 99,4 % ottimo |
| Xtreme Wheels (Europa) | CGB | 99,6 % ottimo | 92,4 % buono |
| Yaiba (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Yaka Sekaishi (Japan) | DMG | 101,3 % ottimo | 101,0 % ottimo |
| Yakuman (Japan) | DMG | 100,1 % ottimo | 100,0 % ottimo |
| Yakyuuman (Japan) | DMG | 100,1 % ottimo | 100,0 % ottimo |
| Yamakawa Nihon (Japan) | DMG | 101,4 % ottimo | 101,2 % ottimo |
| Yannick Noah Tennis (Frankreich) | DMG | 100,0 % ottimo | 98,0 % ottimo |
| Yie Ar Kung Fu (V1.1) (Unl) | DMG | 100,0 % ottimo | 99,0 % ottimo |
| Yogi Bear in Yogi Bear's Goldrush (Europa) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Yojijukugo 288 (Japan) | DMG | 102,2 % ottimo | 101,7 % ottimo |
| Yoku Tsukawareru Eiken 2 Kyuu Level no Kaiwa Hyougen 333 (Japan) | DMG | 100,8 % ottimo | 100,4 % ottimo |
| Yoshi no Cookie (Japan) | DMG | 100,0 % ottimo | 98,9 % ottimo |
| Yoshi no Panepon (Japan) | SGB | 100,2 % ottimo | 97,6 % buono |
| Yoshi no Tamago (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Yu Yu Hakusho Dai-3-dan - Makai no Tobira Hen (Japan) | DMG | 100,0 % ottimo | 96,3 % buono |
| Yu-Gi-Oh - Dark Duel Stories (Europa) | CGB | 99,9 % ottimo | 99,9 % ottimo |
| Yu-Gi-Oh - Das Dunkle Duell (Deutschland) | CGB | 99,9 % ottimo | 99,9 % ottimo |
| Yu-Gi-Oh - Duel des Tenebres (Frankreich) | CGB | 99,9 % ottimo | 99,9 % ottimo |
| Yu-Gi-Oh! Duel Monsters (Japan) | SGB | 100,2 % ottimo | 99,9 % ottimo |
| Yuu Yuu Hakusho (Japan) | DMG | 100,4 % ottimo | 90,9 % giocabile |
| Yuu Yuu Hakusho - Ankoku Bujutsu Kai (Japan) | DMG | 100,0 % ottimo | 98,4 % ottimo |
| Yuu Yuu Hakusho - Makai Touitsu (Japan) | SGB | 99,8 % ottimo | 99,1 % ottimo |
| Z - The Miracle of the Zone (Japan) | SGB | 100,0 % ottimo | 99,9 % ottimo |
| Z Kai - Chuga Kueitango 1132 Translator (Japan) | DMG | 102,0 % ottimo | 102,0 % ottimo |
| Z Kai - Eigo Kobun 285 Translator (Japan) | DMG | 102,0 % ottimo | 102,0 % ottimo |
| Z Kai - Etan 1500 Translator (Japan) | DMG | 102,0 % ottimo | 101,9 % ottimo |
| Z Kai - Jukugo 1017 Translator (Japan) | DMG | 102,4 % ottimo | 102,4 % ottimo |
| Z Kai - Kyukyoku no Kobun Tango (Japan) | DMG | 100,9 % ottimo | 100,9 % ottimo |
| Zankurou Musouken (Japan) | SGB | 99,9 % ottimo | 99,4 % ottimo |
| ZAS (Japan) | DMG | 100,0 % ottimo | 99,2 % ottimo |
| Zelda no Densetsu - Yume o Miru Shima (Japan) | DMG | 100,2 % ottimo | 100,2 % ottimo |
| Zelda no Densetsu - Yume o Miru Shima (Rev 1) (Japan) | DMG | 100,2 % ottimo | 100,2 % ottimo |
| Zen - Intergalactic Ninja (Europa) | DMG | 100,0 % ottimo | 99,3 % ottimo |
| Zen-Nippon Pro Wrestling Jet (Japan) | SGB | 100,1 % ottimo | 99,9 % ottimo |
| Zerd no Densetsu (Japan) | DMG | 100,1 % ottimo | 100,1 % ottimo |
| Zerd no Densetsu 2 - Xerd!! Gishin no Ryouiki (Japan) | DMG | 100,7 % ottimo | 99,5 % ottimo |
| Zettai Muteki Raijinou (Japan) | DMG | 100,6 % ottimo | 100,3 % ottimo |
| Zidane Football Generation (Europa) | CGB | 71,1 % limitato | 60,3 % limitato |
| Zipball (Sachen 4-in-1 Vol. 9) (Unl) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Zoids Densetsu (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |
| Zoo Block (Sachen) | DMG | 100,0 % ottimo | 99,7 % ottimo |
| Zool (Europa) | DMG | 100,0 % ottimo | 99,2 % ottimo |
| Zoop (Japan) | DMG | 100,0 % ottimo | 100,0 % ottimo |

</details>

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
