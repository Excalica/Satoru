# Satoru

<p align="center">
  <img src="docs/satoru_logo.png" alt="Satoru" width="92">
</p>
<p align="center">
  <b>Sitio web: <a href="https://satoru-emu.org/es/">satoru-emu.org</a></b><br>
  Funciones, lista de juegos de la prueba de tres fases, descargas para cada cartucho y el vídeo del recorrido, en cinco idiomas.
</p>

[English](README.md) | [Deutsch](README.de.md) | **Español** | [Français](README.fr.md) | [Italiano](README.it.md)

**Versión actual: Satoru v0.99-rc1** – [notas de la versión](RELEASE_NOTES.md#español) (English, Deutsch, Español, Français, Italiano)

Satoru es un emulador de Game Boy y Game Boy Color para Game Boy Advance, versión 0.99-rc1. El objetivo
es una alta compatibilidad sin hacer más lenta la GBA: cada cambio se mide en tiempo de CPU. La salida
perfecta al píxel no es un objetivo.

## Funciones

### De dónde vienen las funciones
Satoru se basa en MiGoomba (Michele Primavera), un fork de Jagoomba Color
(Jaga), que es un fork de Goomba Color (Dwedit), surgido de Goomba (FluBBa). El núcleo del emulador (CPU,
memoria, gráficos, sonido, soporte de GBC y SGB, menú, estados guardados) viene de Goomba y Goomba Color. Las
funciones siguientes vienen de los proyectos intermedios; no se escribieron para Satoru:

- **De MiGoomba (Michele Primavera):**
  - CPU y temporización: JR a través de $FFFF/$0000, el bug de HALT, EI;DI, despacho de interrupciones
    según IE, valores iniciales de JOYP/SB/IF/DIV, la interrupción del temporizador al inicio de línea más
    cercano con TIMA exacto, los sprites alargan el modo 3.
  - Memoria y E/S: los bits de E/S sin uso se leen como 1, registros CGB bloqueados en modo DMG, lectura de
    $FF46, DMA de OAM desde la RAM eco y sin lecturas de OAM obsoletas, la peculiaridad de escritura en STAT
    del DMG (Road Rash), $FF al leer la RAM del cartucho desactivada.
  - Mappers: la corrección del modo 1 de MBC1, MBC1M, MBC2 con su RAM integrada, HuC-1, HuC-3 con su
    puerto de reloj.
  - Pantalla: paletas por línea para DMG y GBC, sprites por línea, bits de cambio correctos para DMA a los
    mapas de fondo, DMA de pantalla reiniciadas en cada cuadro, el mapa de fondo completo dibujado tras un
    reinicio.
  - Guardado: la RAM del cartucho se escribe directamente en la SRAM de la GBA (las partidas sobreviven al
    apagado), estados guardados que conservan la OAM que ve el juego, la herramienta de conversión de
    partidas (`tools/satorusave.py`, el `goombasave.py` de MiGoomba).
  - Velocidad: la opción de velocidad de EWRAM, 240 bytes de IWRAM liberados (corrección de la pila),
    menos trabajo por línea.
  - Compilación: la corrección para GCC 14, la compilación en una pasada, `make game.gbc` y las
    recopilaciones, las versiones para EZ-Flash Omega / Omega DE y su CI, las opciones de depuración
    PERF_COUNTER y PERF_PROFILE; la rutina de vibración (la versión de MiGoomba para Maelle).
  - Pruebas: el entorno de pruebas de `tools/gbtest`.
- **De Jagoomba Color (Jaga y colaboradores):** el HDMA rehecho (Pokémon Cristal, Donkey Kong Country,
  Shantae), las correcciones de paletas de Minucce (Kirby's Dream Land DX), correcciones para Wario Land DX
  (cambio de banco MBC1) y Kirby Tilt 'n' Tumble, las correcciones de radimerry para Metal Gear Solid: Ghost
  Babel (lecturas de FF4F/FF70), Faceball 2000 (retardo de la interrupción serie) y Super Mario Land DX (RAM
  del cartucho desactivada al inicio), el tipo de Game Boy guardado por juego (NuVanDibe), las versiones para
  EZ-Flash Omega (Sterophonick y EZ-Flash).
- **Del fork de Goomba Color de Lesserkuma (usado con permiso):** detección y escritura de la flash para
  cartuchos repro sin pila (`make VARIANT=batteryless_carts`).

Además, desde el principio en Satoru: autoguardado, el reloj MBC3 completo (se puede ajustar y detener), DIV
sigue contando dentro de la línea y escribir en DIV reinicia el paso del temporizador, áreas de color SGB,
colores LCD de GBC, la pantalla estirada, el modo de guardado de Pokémon Cristal japonés y la versión para
EverDrive. Todo lo demás se añadió en Satoru.

### Guardado
- **Las partidas sobreviven al apagado**: la RAM del cartucho del juego en marcha se escribe directamente
  en la SRAM de la GBA (siempre hasta 8 KB, 32 KB con 64 KB de SRAM de GBA). Donde eso no es posible
  (32 KB de RAM de cartucho con 32 KB de SRAM de GBA), un autoguardado empaqueta la partida en cuanto el
  juego desactiva la RAM del cartucho tras escribir, como hace Pokémon después de guardar.
- **Pokémon Cristal japonés (MBC30, 64 KB de RAM de cartucho)** tiene su propio modo de guardado: su RAM
  de cartucho es la propia SRAM de 64 KB de la GBA. Solo cuando es el único juego de la ROM (sin
  recopilación ni Pogoshell), la SRAM de la GBA es de 64 KB y no contiene partidas de otros juegos. Este
  juego no tiene estados guardados, y los ajustes y el reloj configurado solo duran hasta el apagado (por
  eso el reloj salta en cada inicio).
- **`tools/satorusave.py`** transfiere partidas entre el guardado de GBA de Satoru y partidas normales de
  Game Boy (cartuchos reales, EverDrive GB, emuladores), incluido el reloj MBC3 en los cartuchos que lo
  tienen (bloque de 48 bytes en el formato de BGB/VBA-M/mGBA). El programa Satoru-Multi-Patcher hace lo mismo en una
  ventana (pestaña *Saves*).
- **Cartuchos repro sin pila**: el build aparte `satoru_batteryless_carts.gba` guarda la SRAM de la GBA
  también en la flash ROM del cartucho y la copia de vuelta al encender. Escribe al abrir y cerrar el menú
  (pregunta antes: A sí, B no), tras un guardado rápido y en Suspender, Reiniciar y Salir, cada vez solo si
  algo cambió. Select+Arriba+B al encender arranca sin la partida. Sin chip flash guarda como el build normal.
  El código de la flash viene del fork de Goomba Color de Lesserkuma.

### Reloj MBC3 (Pokémon Oro, Plata, Cristal y hacks como Prism)
- Reloj completo: se puede ajustar y detener, con los acarreos del hardware real, contador de días de 9
  bits y bit de desbordamiento. Funciona con el tiempo emulado, así que los juegos lo miden con su propio
  temporizador.
- Arranca desde el reloj del cartucho de GBA (días desde 2000 como contador de días). Lo que un juego
  ajusta se conserva en la partida (para los dos últimos juegos) y se restaura en el siguiente inicio,
  más el tiempo transcurrido.

### Imagen
- **Áreas de color SGB**: ATTR_BLK, ATTR_LIN, ATTR_DIV y ATTR_CHR; las cuatro paletas SGB se ven en
  fondo, ventana y sprites.
- **Pantalla -> Colores GBC: GBA / LCD GBC**: los colores de GBC como los muestra la pantalla de la
  GBC (menos saturados).
- **Pantalla -> Imagen: Normal / Completa / Completa 4:3 / Completa 10:9**: *Completa* llena toda la
  pantalla de la GBA (240x160); *Completa 4:3* ocupa 213x160 en el centro con franjas negras a los lados;
  *Completa 10:9* tiene la forma de la pantalla de la Game Boy, 177x160, escalada igual en ambas
  direcciones. En las tres la imagen se dibuja por software en un mapa de bits, con doble búfer (sin
  desgarro), y solo se vuelven a dibujar las líneas que cambiaron. Velocidad en pantalla completa
  (Auto, 10.000 fotogramas por juego con un plan de botones fijo, según la carga de la GBA, 58 juegos): 94,9 %
  de media (v0.30.0: 89,7 %; modo normal 97,8 %), 41 de los 58 en tiempo real (v0.30.0: 28), entre ellos
  Pokémon Oro, Azul y Cristal, Polished Crystal, Link's Awakening DX, Tetris, Donkey Kong Country, Rayman,
  Mario Tennis y Beach'n Ball. Los más lentos también lo son en modo normal: Alone in the Dark: The New
  Nightmare 59 %, European Super League 68 %, F-1 World Grand Prix II 69 %.
- **Pantalla -> Completa, fps: Auto / 60 / 30 / 20 / 15**: cada cuánto dibuja un fotograma la pantalla
  completa. Auto dibuja uno de cada 2 mientras el juego va a tiempo y uno de cada 4 cuando se retrasa. Menos
  fotogramas dejan más tiempo al juego (Pokémon Oro jugando: 67 % a 60, 88 % a 30, 92 % a 20, 93 % a 15 y
  con Auto; modo normal 98 %).
- **Pantalla -> Completa, pal./linea: SI / NO** (activado por defecto):
  paletas de fondo que cambian de una línea a otra también en pantalla completa, como en el modo normal
  (imágenes de alto color como los logos de LEGO Racers, la intro de Mickey's Racing Adventure, las
  escenas de Croc 2). Desactivado: como mucho dos juegos de paletas por imagen.
- **Colores automáticos para juegos de Game Boy**, elegidos por juego como en un Super Game Boy real: la
  paleta propia del SGB para el juego (26 títulos como Tetris 3-A o Link's Awakening 1-E, reconocidos por
  el título de la cabecera, así que todas las versiones y regiones), si no la recomendada por Nintendo
  Power (21 títulos), si no la paleta de Game Boy Color del juego (solo juegos de Nintendo, como en una
  GBC), si no la paleta estándar 1-A del SGB. Ningún juego arranca en escala de grises. Los juegos con
  colores SGB propios los envían ellos mismos.
- **Pantalla -> Paleta**: todas las paletas (p. ej. Pea Soup, escala de grises, los 32 sets SGB 1-A a 4-H,
  las paletas de juegos de GBC) en páginas; Izquierda/Derecha pasa de página, B vuelve a la paleta de antes. La elección sustituye a la
  automática y se guarda para ese juego en la partida (para los últimos 8 juegos elegidos a mano); elegir de
  nuevo la automática la elimina.
- **Paletas propias**: las tres últimas entradas de la lista, *Propia 1-3*, son tuyas. A abre un editor con
  los colores del fondo, los sprites 1 y los sprites 2 (cuatro de cada): elige un color con la cruceta, A lo
  edita (Izquierda/Derecha: rojo, verde, azul; Arriba/Abajo: 0-31, se repite al mantener), y el juego de
  detrás muestra el resultado. Una nueva empieza como copia de la paleta mostrada antes; cada cambio se
  guarda en la partida.
- Las escrituras en las paletas de fondo mientras se dibuja una línea (modo 3) se ignoran, como en el
  hardware (colores de las carreras de LEGO Racers).
- Paletas por línea para juegos DMG y GBC, sprites por línea, los sprites alargan el modo 3.
- Varias DMA de OAM en un mismo fotograma muestran sus sprites por franjas, cada una en las líneas para las
  que se cargó (Moorhuhn 2 carga sus sprites tres veces por fotograma).

### Menú
El menú se abre con Select+L (primero mantén L, así el juego no ve Select); B lo cierra. El juego se funde a negro detrás de él.
El menú principal son dos páginas de casillas, cada una un dibujo con su nombre debajo: Izquierda/Derecha pasan de casilla en casilla y
a la otra página, Arriba/Abajo cambian de fila, A abre una casilla. Los menús detrás de las casillas son listas: Arriba/Abajo eligen
una entrada; A o Derecha pasan un ajuste a su siguiente valor, Izquierda al anterior; el texto tiene fondo negro para que se lea bien.
En Pantalla el juego aparece durante 2 segundos tras cada cambio (paleta, gamma, colores) para mostrar el resultado; en el editor
de paletas propias el juego sigue en pantalla, con los colores junto a su imagen. La casilla **Credito** nombra a las personas
y proyectos en los que se basa Satoru.

**Botones en un juego:** Select+L abre el menú; L+Izquierda pasa al siguiente modo de pantalla (Normal,
Completa, Completa 4:3, Completa 10:9) al instante; R+Select hace un guardado rápido y R+Start lo carga; L+Start cambia
la velocidad (normal, sin límite de fotogramas, cámara lenta). Mientras solo L o solo R estén pulsados, el
juego no ve Select ni Start, y mientras L esté pulsado no ve Izquierda.

**Idiomas:** English (inglés), Deutsch (alemán), Espanol, Francais (francés) e Italiano. Selecciona la
casilla *Lang* (el globo) y pulsa A para pasar al siguiente idioma. La elección se
guarda en la partida y se aplica a los nombres de las casillas, a los menús Pantalla, Opciones, Trucos de velocidad
y Botones con sus valores y a las pantallas de estados guardados y SRAM. Los nombres de las paletas no cambian.
La fuente del menú no tiene diéresis ni acentos, así que se escriben sin ellos.

<p align="center">
  <img src="docs/satoru_languages.png" alt="Menú de Satoru en inglés, alemán, español, francés e italiano" width="720">
</p>

### Entradas del menú

| Casilla del menú principal | Función |
|---|---|
| Guardar / Cargar | estados guardados (varios por juego, en el guardado de la GBA) |
| Imagen | menú *Pantalla*, ver abajo |
| Paleta | la lista de paletas de Pantalla, abierta directamente |
| Botones | *Turbo B / Turbo A: NO / SI / con R*: disparo automático del botón; *con R*: solo mientras se mantiene R; *Cambiar A-B*: A y B intercambiados |
| Opcion | menú *Opciones*, ver abajo |
| Rapidez | menú *Trucos de velocidad*, ver abajo |
| Idioma | English, Deutsch, Espanol, Francais, Italiano |
| SRAM | las partidas del guardado de la GBA; SELECT borra una |
| Dormir | modo de reposo de la GBA; Start+Select la despierta. En consolas con pantalla IPS o modificación de LED puede que los botones no la despierten: ahí no uses Dormir y deja Autosuspension en NO |
| Reset | reinicia el juego (con varios juegos: vuelve a la selección) |
| Salir | reinicia la GBA y sale de Satoru: vuelve al menú del flashcart en los cartuchos que lo admiten; si no, Satoru arranca de nuevo |
| Credito | las personas y proyectos en los que se basa Satoru |
| Reloj | solo juegos con reloj (MBC3, HuC-3, TAMA5): el reloj del juego; cambiarlo campo a campo, tomar el reloj del cartucho GBA, +1 hora/día/semana, poner a 0, guardar (nada llega al juego antes de *Guardar*); *Usar reloj del GBA: SÍ / NO* |

| Pantalla | Función |
|---|---|
| Paleta | paleta para juegos de Game Boy (automática, o elegida a mano y guardada por juego; páginas: Izquierda/Derecha; *Propia 1-3*: paletas propias, A las edita) |
| Gamma | brillo de los colores |
| Colores GBC: GBA / LCD GBC | vivos, o como los muestra la pantalla de la GBC |
| Imagen: Normal / Completa / Completa 4:3 / Completa 10:9 | 160x144, 240x160, 213x160 o 177x160 (ver Imagen arriba) |
| Completa, fps: Auto / 60 / 30 / 20 / 15 | cada cuánto dibuja un fotograma la pantalla completa |
| Completa, pal./linea: SI / NO | paletas por línea en pantalla completa |
| Paleta SGB num.: 0-3 | solo juegos SGB: 1-3 ponen la paleta SGB 1-3 en lugar de la paleta 0 (0: la que pone el juego) |
| Diseno | los colores del menú: Satoru, Berry, Indigo, Glacier, Arctic, Lime, Sunset, Onyx, Gold, Classic (Arriba/Abajo muestran uno al instante, A lo conserva, B vuelve atrás) |

| Opciones | Función |
|---|---|
| VSync: SI / NO / LENTO | esperar a la imagen de la GBA, ir sin freno o cámara lenta |
| Medidor FPS | fotogramas por segundo en pantalla |
| Autosuspension: 5min / 10min / 30min / NO | reposo tras ese tiempo sin pulsar nada (por defecto NO; déjalo en NO en consolas con pantalla IPS o modificación de LED) |
| Cambiar A-B | A y B intercambiados |
| Cargar estado auto | cargar el último estado guardado al iniciar el juego |
| Game Boy: GB / SGB antes de GBC / GBC antes de SGB / GBC+SGB | *GB*: todos los juegos funcionan como Game Boy normal, también los de GBC; las demás opciones eligen para juegos que admiten varios |
| Borde SGB auto | mostrar el borde de Super Game Boy del juego |
| Identificar como GBA | decir a los juegos de GBC que corren en una GBA (algunos añaden funciones o ajustan los colores) |
| Borde Satoru: SÍ / NO | un borde con el logotipo de Satoru alrededor de la imagen de los juegos sin borde SGB propio (pantalla normal; NO de fábrica) |

| Trucos de velocidad | Función |
|---|---|
| Doble velocidad: Completa / Media | *Completa*: los juegos de GBC a doble velocidad reciben tiempo de CPU doble; *Media*: solo sus temporizadores van al doble (menos tiempo de GBA, el juego puede ir más lento) |
| Hack lineas LCD: NO / Bajo / Medio / Alto | Bajo/Medio/Alto: un bucle que consulta LY con `cp n` termina la línea al instante; cada lectura de STAT adelanta el tiempo 0, 32 o 240 puntos. Los bucles de espera terminan antes, menos exacto. Se fija por juego en cada arranque (algunos juegos lo reciben automáticamente), no se guarda |
| EWRAM (no Micro/DS): Normal / Rapida | RAM de trabajo de la GBA con 1 ciclo de espera en vez de 2 (unos % más rápido); falla en GB Micro, DS y DS Lite; no se guarda |
| Acceso ROM: Normal / Rapida | ROM del cartucho con los ciclos de espera que usan los juegos (3 y 1, búfer de prefetch activado) en vez de los 4 y 2 del arranque: 2-10 % más rápido. *Rapida* desde el inicio en cartuchos que superan una prueba de lectura al encender; los cartuchos demasiado lentos (SuperCard) se quedan en *Normal*; no se guarda |

<p align="center">
  <img src="docs/satoru_display.png" alt="Menú Pantalla de Satoru en inglés y alemán" width="640">
</p>

Los diez diseños del menú de Pantalla -> Diseño (el menú principal en cada uno):

<p align="center">
  <img src="docs/satoru_designs.png" alt="Los diez diseños del menú de Satoru: Satoru, Berry, Indigo, Glacier, Arctic, Lime, Sunset, Onyx, Gold, Classic" width="800">
</p>

### CPU, temporizadores y mappers
- JR a través de $FFFF/$0000, bug de HALT, EI;DI, despacho de interrupciones según IE, valores iniciales
  de los registros.
- Interrupción del temporizador en el siguiente límite de línea; DIV sigue contando dentro de la línea, y
  una escritura en DIV reinicia el tick del temporizador.
- Interrupción STAT de HBlank en el HBlank de la línea, como en el hardware (barra de estado de
  Rayman 2, Pokémon Cristal, Croc).
- Los trucos de velocidad saltan la espera en bucles que consultan LY (también `cp n / jr z`, `jp cc` de
  vuelta a la lectura, `ld a,(ff00+c)` y bucles que comprueban un indicador o el modo 3 de STAT antes de LY:
  Winnie the Pooh, Tarzan, Antz, Alone in the Dark), STAT (también con `ld a,(ff00+c)`, `and (hl)` y `and 3
  / cp 3`: Mickey's Racing Adventure, Fish Files, The New Addams Family) o un HDMA en curso (`and $7F`, `cp
  $FF`, `rlca`: LEGO Racers, Supreme Snowboarding, Donkey Kong Country).
- DMA de HBlank: un bloque se transfiere en el HBlank de su línea cuando el juego lee FF55 allí, y durante
  el VBlank la transferencia se detiene (colores de Extreme Ghostbusters, A Bug's Life).
- Interrupción STAT solo en flanco ascendente: ninguna interrupción de modo 2 en la línea siguiente a una
  coincidencia LY=LYC (Montezuma's Return).
- MBC1 modo 1 y MBC1M, MBC2 con RAM integrada, HuC-1, HuC-3 con reloj, reloj MBC3, MBC30; el MBC5 arranca
  con el banco de ROM 1 (Fort Boyard).
- MBC7 (Kirby Tilt 'n' Tumble, Command Master): acelerómetro y guardado en EEPROM. La cruceta inclina la
  Game Boy (poco a poco, como el sensor) y B da un golpe (Kirby salta); manteniendo R el juego recibe la
  cruceta (Kirby mira por el nivel). En Command Master es al revés: la cruceta va al juego y R + cruceta
  inclina.
- MBC6 (Net de Get - Minigame @ 100): dos ventanas de ROM y dos de RAM; su flash (minijuegos descargados)
  se lee vacía.
- TAMA5 (Tamagotchi 3) con reloj: se guarda en la partida y al encender se pone al día con el reloj del
  cartucho GBA, si lo tiene.
- Multicartuchos de Sachen (4-in-1 4B-001 a 4B-009, 8-in-1): su cabecera cifrada y el logo de arranque
  que comprueban.

## Compatibilidad

Colección de ROMs de prueba [c-sp/game-boy-test-roms](https://github.com/c-sp/game-boy-test-roms) v7.0,
ejecutada sin interfaz en mGBA (`tools/gbtest/runtests.py`):

| Colección | superadas |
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
| rtc3test (reloj MBC3) | 1/3 |
| **Total** | **210/916** |

Medido con v0.99-rc1 (210/916, como v0.91-rc1). v0.12a a v0.9-rc1: 206/916; desde entonces también pasan intr_timing (Mooneye y wilbertpol), ei_delay_halt (SameSuite) y ei-halt (AGE).

Blargg cpu_instrs se supera. La mayoría de las demás pruebas necesitan una temporización exacta al ciclo
dentro de una línea, que Satoru no emula en favor de la velocidad. En rtc3test se superan todas las
comprobaciones lógicas; las mediciones de tiempo se desvían un periodo de DIV (15,6 ms) porque el
temporizador se recarga en los límites de línea.

**Juegos**: 224 juegos de Game Boy y Game Boy Color (también hacks como Pokémon Prism) se ejecutaron 10.000
fotogramas cada uno en modo normal y en pantalla completa con un plan de botones fijo, junto al núcleo de
Game Boy de mGBA. Ninguno se cuelga. Velocidad en modo normal: 94 % de media, 153 juegos al 95 % o más, 23
por debajo del 80 %; en pantalla completa, 81 % de media. Los más lentos son juegos hi-colour: The Fish
Files 57 %, Deadly Skies 57 %, The New Addams Family 60 %, Alone in the Dark: The New Nightmare 67 %.
Pokémon Polished Crystal recorrió 83 escenarios de hasta 60.000 fotogramas (unas 21 horas de juego por
modo): 98 % de media en modo normal, 89 % en pantalla completa; las partidas que guardó cargan en mGBA.

**Prueba completa de juegos (v0.9-rc1)**: 1.922 ROMs (1.145 de Game Boy, 350 con soporte de Super Game Boy,
427 de Game Boy Color; con licencia, sin licencia, hacks y multicarts) funcionaron 20.000 fotogramas cada una
en modo normal y en pantalla completa, junto al núcleo de Game Boy de mGBA. Valoradas por velocidad (muy bien
≥ 98 %, bien ≥ 92 %, jugable ≥ 80 %, limitado ≥ 60 %, por debajo apenas jugable):

| Valoración | Normal | Pantalla completa |
|---|--:|--:|
| muy bien | 1.737 | 1.306 |
| bien | 85 | 341 |
| jugable | 54 | 187 |
| limitado | 37 | 72 |
| apenas jugable | 4 | 10 |
| no jugable (se cuelga) | 5 | 6 |

Velocidad mediana 100 % en modo normal, 99,5 % en pantalla completa; los juegos de Game Boy Color 98 % y 90 %
de media. Entre los que se cuelgan, Turok 3 en pantalla completa (fotograma 6062) es el único juego real; los
demás son una BIOS de copiadora, volcados defectuosos y ROMs que tampoco carga mGBA. Medido en el arnés de
pruebas, no en hardware real. Todos los juegos: [docs/satoru_spieletest.html](docs/satoru_spieletest.html)
(en alemán; descárgalo y ábrelo en un navegador) o en la lista de aquí:

<details>
<summary><b>Los 1.922 juegos con sus resultados</b> (haz clic para abrir; busca un juego con Ctrl+F / Cmd+F)</summary>

| Juego | Tipo | Normal | Pantalla completa |
|---|---|---|---|
| 10-Pin Bowling (Europa) | CGB | 100,0 % muy bien | 99,9 % muy bien |
| 102 Dalmatiens a la Rescousse (Frankreich) | CGB | 99,1 % muy bien | 97,3 % bien |
| 102 Dalmatiner (Deutschland) | CGB | 99,1 % muy bien | 97,3 % bien |
| 2097 ROM Pack II (USA) (Test Program) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| 2440 ROM Pack (USA) (Test Program) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| 2nd Space (Sachen 4-in-1 Vol. 6) (Unl) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| 3 Choume no Tama - Tama and Friends - 3 Choume Obake Panic!! (Japan) | DMG | 100,0 % muy bien | 98,4 % muy bien |
| 3D Pocket Pool (Europa) | CGB | 81,0 % jugable | 68,4 % limitado |
| 4 in 1 (Europa) (4B-001, Sachen-Commin) (Unl) | DMG | 100,0 % muy bien | 89,2 % jugable |
| 4 in 1 (Europa) (4B-002, Sachen) (Unl) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| 4 in 1 (Europa) (4B-004, Sachen-Commin) (Unl) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| 4 in 1 (Europa) (4B-005, Sachen-Commin) (Unl) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| 4 in 1 (Europa) (4B-006, Sachen) (Unl) | DMG | 100,0 % muy bien | 99,8 % muy bien |
| 4 in 1 (Europa) (4B-007, Sachen) (Unl) | DMG | 100,0 % muy bien | 99,5 % muy bien |
| 4 in 1 (Europa) (4B-008, Sachen) (Unl) | DMG | 100,0 % muy bien | 99,4 % muy bien |
| 4 in 1 (Europa) (4B-009, Sachen) (Unl) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| 4 in 1 (Europa) (Zh, En) (4B-003, Sachen-Commin) (Unl) | DMG | 100,0 % muy bien | 99,6 % muy bien |
| 4-in-1 Funpak (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| 4-in-1 Funpak (USA/Europa) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| 4-in-1 Funpak Vol II (USA) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| 4x4 World Trophy (Europa) | CGB | 100,1 % muy bien | 87,6 % jugable |
| 8-in-1 (Sachen) [C] | CGB | 100,1 % muy bien | 96,2 % bien |
| A-Force (Sachen 4-in-1 Vol. 6) (Unl) | DMG | 100,0 % muy bien | 99,8 % muy bien |
| Ace Striker (Japan) | DMG | 100,2 % muy bien | 88,9 % jugable |
| Addams Family, The (Europa) | DMG | 100,0 % muy bien | 99,4 % muy bien |
| Addams Family, The (Japan) | DMG | 100,0 % muy bien | 99,4 % muy bien |
| Addams Family, The (USA) | DMG | 100,1 % muy bien | 88,6 % jugable |
| Addams Family, The - Pugsley's Scavenger Hunt (USA) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Adventure Island (USA) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Adventure Island II (USA/Europa) | DMG | 100,2 % muy bien | 100,1 % muy bien |
| Adventures of Lolo (USA) | SGB | 99,8 % muy bien | 99,8 % muy bien |
| Adventures of Pinocchio, The (USA) | DMG | 100,1 % muy bien | 100,1 % muy bien |
| Adventures of Rocky and Bullwinkle and Friends, The (USA) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Adventures of Star Saver, The (USA) | DMG | 100,0 % muy bien | 99,7 % muy bien |
| The Adventures of the Smurfs (Europa) | CGB | 82,8 % jugable | 84,1 % jugable |
| Aero Star (Japan) | DMG | 100,0 % muy bien | 99,4 % muy bien |
| Aero Star (USA) | DMG | 100,0 % muy bien | 99,4 % muy bien |
| After Burst (Japan) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Agro Soar (Australia) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Aguri Suzuki F-1 Super Driving (Japan) | DMG | 100,0 % muy bien | 97,3 % bien |
| Ah Harimanada (Japan) | DMG | 101,5 % muy bien | 100,9 % muy bien |
| Akazukin Cha Cha (Japan) | SGB | 100,0 % muy bien | 97,9 % bien |
| Akumajou Dracula - Shikkokutaru Zensoukyoku (Japan) | SGB | 100,0 % muy bien | 99,8 % muy bien |
| Akumajou Special - Boku Dracula-kun (Japan) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Aladdin (Europa) | CGB | 84,2 % jugable | 72,1 % limitado |
| Aladdin (SGB Enhanced) (Europa) | SGB | 100,0 % muy bien | 99,1 % muy bien |
| Aladdin (USA) | SGB | 100,0 % muy bien | 99,1 % muy bien |
| Aladdin (Welt) (Disney Classic Games) (SGB Enhanced) | SGB | 100,0 % muy bien | 99,1 % muy bien |
| Alfred Chicken (Europa) | DMG | 100,0 % muy bien | 97,1 % bien |
| Alfred Chicken (Japan) | SGB | 100,0 % muy bien | 99,5 % muy bien |
| Alfred Chicken (USA) | DMG | 100,0 % muy bien | 97,2 % bien |
| Alfreds Adventure (Europa) | CGB | 95,2 % bien | 93,0 % bien |
| Alice in Wonderland (Europa) | CGB | 98,8 % muy bien | 92,2 % bien |
| Alien 3 (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Alien 3 (USA/Europa) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Alien Olympics 2044 AD (USA) | DMG | 100,0 % muy bien | 87,8 % jugable |
| Alien vs Predator (Japan) | DMG | 100,0 % muy bien | 99,7 % muy bien |
| Alien vs Predator - The Last of His Clan (USA) | DMG | 100,0 % muy bien | 99,7 % muy bien |
| All Star Tennis 2000 (USA) | CGB | 100,0 % muy bien | 99,9 % muy bien |
| All-Star Baseball '99 (USA) | DMG | 100,2 % muy bien | 99,5 % muy bien |
| Alleyway (Welt) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Alone in the Dark - The New Nightmare (Europa) | CGB | 63,6 % limitado | 53,7 % apenas jugable |
| Altered Space (Europa) | DMG | 100,4 % muy bien | 94,5 % bien |
| Altered Space (Japan) | DMG | 100,4 % muy bien | 94,7 % bien |
| Altered Space (USA) | DMG | 100,5 % muy bien | 94,7 % bien |
| Amazing Penguin (USA) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Amazing Spider-Man 2, The (USA/Europa) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Amazing Spider-Man 3, The - Invasion of the Spider-Slayers (USA) | DMG | 100,0 % muy bien | 99,7 % muy bien |
| Amazing Spider-Man, The (USA/Europa) | DMG | 100,1 % muy bien | 100,1 % muy bien |
| Amazing Tater (USA) | DMG | 100,0 % muy bien | 99,2 % muy bien |
| America Oudan Ultra Quiz (Japan) | DMG | 100,5 % muy bien | 100,5 % muy bien |
| America Oudan Ultra Quiz Part 2 (Japan) | DMG | 100,3 % muy bien | 100,2 % muy bien |
| America Oudan Ultra Quiz Part 2 (Japan) (Rev 1) | DMG | 100,3 % muy bien | 100,2 % muy bien |
| America Oudan Ultra Quiz Part 3 (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| America Oudan Ultra Quiz Part 4 (Japan) | DMG | 100,3 % muy bien | 99,9 % muy bien |
| Amida (Japan) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Animal Breeder (Japan) | SGB | 100,0 % muy bien | 99,3 % muy bien |
| Animal Breeder 2 (Japan) | SGB | 99,9 % muy bien | 96,2 % bien |
| Animaniacs (SGB Enhanced) (Europa) | SGB | 100,0 % muy bien | 100,0 % muy bien |
| Animaniacs (USA) | SGB | 100,0 % muy bien | 100,0 % muy bien |
| Another Bible (Japan) | SGB | 100,0 % muy bien | 99,9 % muy bien |
| Anpfiff - Der RTL Fussball-Manager (Deutschland) | CGB | 93,4 % bien | 90,8 % jugable |
| Ant Soldiers (Sachen) | DMG | 100,0 % muy bien | 99,5 % muy bien |
| Antz (Europa) | CGB | 100,0 % muy bien | 100,0 % muy bien |
| Antz Racing (Europa) | CGB | 99,1 % muy bien | 82,5 % jugable |
| Antz World Sportz (Europa) | CGB | 92,1 % bien | 94,1 % bien |
| Aoki Densetsu Shoot! (Japan) | SGB | 100,0 % muy bien | 99,6 % muy bien |
| Arctic Zone (Sachen 4-in-1 Vol. 5) (Unl) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Aretha (Japan) | DMG | 100,1 % muy bien | 98,2 % muy bien |
| Aretha II (Japan) | DMG | 97,9 % bien | 90,9 % jugable |
| Aretha III (Japan) | DMG | 90,4 % jugable | 78,6 % limitado |
| Armorines - Project S.W.A.R.M. (Europa) | CGB | 96,9 % bien | 83,8 % jugable |
| Asterix & Obelix (SGB Enhanced) (S) | SGB | 99,9 % muy bien | 99,8 % muy bien |
| Asterix & Obelix Contre Cesar (Europa) | CGB | 100,3 % muy bien | 94,1 % bien |
| Asterix (Europa) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Asterix - Search for Dogmatix (Europa) | CGB | 100,0 % muy bien | 96,2 % bien |
| Asteroids & Missile Command (USA) | SGB | 100,0 % muy bien | 99,9 % muy bien |
| Asteroids (USA) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Astro Rabby (Japan) | DMG | 100,3 % muy bien | 100,3 % muy bien |
| Atlantis - The Lost Empire (Europa, En/Es/It) | CGB | 99,2 % muy bien | 84,3 % jugable |
| Atlantis - The Lost Empire (Europa, Fr/De/Nl) | CGB | 99,2 % muy bien | 84,2 % jugable |
| Atomic Punk (USA) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Attack of the Killer Tomatoes (Japan) | DMG | 100,0 % muy bien | 99,6 % muy bien |
| Attack of the Killer Tomatoes (USA) | DMG | 100,2 % muy bien | 98,1 % muy bien |
| Austin Powers - Oh Behave (Europa) | CGB | 73,8 % limitado | 67,0 % limitado |
| Austin Powers - Welcome to My Underground Lair (Europa) | CGB | 82,7 % jugable | 76,3 % limitado |
| Avenging Spirit (USA) | DMG | 100,0 % muy bien | 99,6 % muy bien |
| Ayakashi no Shiro (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Azure Dreams (Europa) | CGB | 96,9 % bien | 91,6 % jugable |
| B.C. Kid (Europa) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| B.C. Kid 2 (Europa) | SGB | 100,1 % muy bien | 99,7 % muy bien |
| Babe and Friends (Europa) | CGB | 99,9 % muy bien | 99,4 % muy bien |
| Baby Felix - Halloween (Europa) | CGB | 99,0 % muy bien | 96,4 % bien |
| Baby T-Rex (Europa) | DMG | 100,0 % muy bien | 99,7 % muy bien |
| Backgammon (Europa) | CGB | 100,1 % muy bien | 100,0 % muy bien |
| Bakenou TV '94 (Japan) | SGB | 100,5 % muy bien | 100,3 % muy bien |
| Bakenou V3 (Japan) | DMG | 99,6 % muy bien | 99,5 % muy bien |
| Balloon Kid (USA/Europa) | DMG | 100,0 % muy bien | 99,3 % muy bien |
| Bamse (Sw) | DMG | 100,1 % muy bien | 99,7 % muy bien |
| Banishing Racer (Japan) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Barbie - Chasse au Tresor Sous-marine (Frankreich) | CGB | 80,3 % jugable | 66,0 % limitado |
| Barbie - Game Girl (USA) | DMG | 100,0 % muy bien | 99,7 % muy bien |
| Barbie - Meeresabenteuer (Deutschland) | CGB | 80,3 % jugable | 66,0 % limitado |
| Barbie - Ocean Discovery (Europa) | CGB | 80,3 % jugable | 65,9 % limitado |
| Barbie - Pet Rescue (Europa) | CGB | 92,3 % bien | 88,4 % jugable |
| Barca Total 2000 (Europa) | CGB | 98,6 % muy bien | 89,2 % jugable |
| Bart no Survival Camp (Japan) | DMG | 100,1 % muy bien | 100,1 % muy bien |
| Baseball (Welt) | DMG | 100,1 % muy bien | 97,7 % bien |
| Baseball Kids (Japan) | DMG | 100,1 % muy bien | 99,3 % muy bien |
| Bases Loaded (USA) | DMG | 100,1 % muy bien | 99,3 % muy bien |
| Bataille Navale (Frankreich) | DMG | 100,3 % muy bien | 100,3 % muy bien |
| Batman - Return of the Joker (Japan) | DMG | 100,0 % muy bien | 97,1 % bien |
| Batman - Return of the Joker (USA) | DMG | 100,0 % muy bien | 97,1 % bien |
| Batman - The Animated Series (USA) | DMG | 100,0 % muy bien | 99,8 % muy bien |
| Batman - The Video Game (Welt) | DMG | 100,0 % muy bien | 99,8 % muy bien |
| Batman Forever (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Batman Forever (USA) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Batman of the Future - Return of the Joker (Europa) | CGB | 88,2 % jugable | 78,6 % limitado |
| Battle Arena Toshinden (Europa) [512-Byte-Kopierer-Header entfernt] | DMG | 99,9 % muy bien | 97,3 % bien |
| Battle Arena Toshinden (Japan) | SGB | 99,9 % muy bien | 95,6 % bien |
| Battle Arena Toshinden (USA) | SGB | 99,9 % muy bien | 91,4 % jugable |
| Battle Bull (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Battle Bull (USA) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Battle Crusher (Japan) | SGB | 100,0 % muy bien | 90,0 % jugable |
| Battle Dodge Ball (Japan) | DMG | 100,1 % muy bien | 99,7 % muy bien |
| Battle of Kingdom (Japan) | DMG | 100,0 % muy bien | 99,1 % muy bien |
| Battle of Olympus, The (Europa) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Battle Pingpong (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Battle Space (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Battle Unit Zeoth (Japan) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Battle Unit Zeoth (USA) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Battle Zone & Super Breakout (USA) | SGB | 100,1 % muy bien | 89,1 % jugable |
| BattleCity (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Battleship (USA) | DMG | 102,4 % muy bien | 98,5 % muy bien |
| BattleTanx (Europa) | CGB | 99,6 % muy bien | 99,3 % muy bien |
| Battletoads (Japan) | DMG | 100,0 % muy bien | 99,6 % muy bien |
| Battletoads (USA) | DMG | 100,0 % muy bien | 99,6 % muy bien |
| Battletoads Double Dragon - The Ultimate Team (Europa) | DMG | 100,0 % muy bien | 99,4 % muy bien |
| Battletoads Double Dragon - The Ultimate Team (USA) | DMG | 100,2 % muy bien | 92,8 % bien |
| Battletoads in Ragnarok's World (Europa) | DMG | 100,0 % muy bien | 97,2 % bien |
| Battletoads in Ragnarok's World (USA) | DMG | 100,0 % muy bien | 97,2 % bien |
| Beach Volleyball (Japan) | SGB | 100,1 % muy bien | 99,7 % muy bien |
| Beachn Ball (Europa) | CGB | 98,0 % muy bien | 91,3 % jugable |
| Beast Fighter (Asia) (Unl) | DMG | 100,0 % muy bien | 99,4 % muy bien |
| Beast Fighter (Asia) (Unl) [b] | DMG | 100,0 % muy bien | 99,4 % muy bien |
| Beauty and the Beast - A Board Game Adventure (Europa) | CGB | 93,2 % bien | 91,1 % jugable |
| Beavis and Butthead (USA) | DMG | 100,0 % muy bien | 99,7 % muy bien |
| Beethoven's 2nd (USA) | SGB | 100,0 % muy bien | 88,0 % jugable |
| Beetlejuice (USA) | DMG | 100,0 % muy bien | 98,5 % muy bien |
| Benjamin Bluemchen - Ein Verrueckter Tag im Zoo (Deutschland) | CGB | 99,0 % muy bien | 95,7 % bien |
| Berlitz French Language Translator (USA) | DMG | 100,2 % muy bien | 100,2 % muy bien |
| Berlitz Spanish Language Translator (USA) | DMG | 100,2 % muy bien | 100,2 % muy bien |
| Berutomo Kurabu (Japan) | SGB | 101,4 % muy bien | 101,2 % muy bien |
| Best of the Best - Championship Karate (Europa) | DMG | 100,0 % muy bien | 93,0 % bien |
| Best of the Best - Championship Karate (USA) | DMG | 100,0 % muy bien | 93,1 % bien |
| Bibi Blocksberg - Im Bann der Hexenkugel (Deutschland) | CGB | 100,0 % muy bien | 98,9 % muy bien |
| Bibi und Tina - Fohlen Felix in Gefahr (Deutschland) | CGB | 99,9 % muy bien | 94,3 % bien |
| Bikkuri Nekketsu Shinkiroku! - Dokodemo Kin Medal (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Bill & Ted's Excellent Gameboy Adventure (USA/Europa) | DMG | 100,1 % muy bien | 100,1 % muy bien |
| Bill Elliott's NASCAR Fast Tracks (USA) | DMG | 98,2 % muy bien | 97,6 % bien |
| Bionic Battler (USA) | DMG | 100,1 % muy bien | 100,0 % muy bien |
| Bionic Commando (Europa) | DMG | 100,0 % muy bien | 99,6 % muy bien |
| Bionic Commando (Japan) | DMG | 100,0 % muy bien | 99,3 % muy bien |
| Bionic Commando (USA) | DMG | 100,0 % muy bien | 99,3 % muy bien |
| Bionic Commando - Elite Forces (USA/Australien) | CGB | 98,7 % muy bien | 98,6 % muy bien |
| Bishoujo Senshi Sailor Moon (Japan) | DMG | 100,2 % muy bien | 100,2 % muy bien |
| Bishoujo Senshi Sailor Moon R (Japan) | DMG | 100,5 % muy bien | 99,9 % muy bien |
| Black Bass - Lure Fishing (USA) | DMG | 101,4 % muy bien | 101,4 % muy bien |
| Black Forest Tale (Sachen 4-in-1 Vol. 6) (Unl) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Blades of Steel (Europa) | DMG | 100,0 % muy bien | 96,8 % bien |
| Blades of Steel (USA) | DMG | 100,0 % muy bien | 96,8 % bien |
| Blaster Master Boy (USA) | DMG | 100,0 % muy bien | 99,6 % muy bien |
| Blaster Master Jr. (Europa) | DMG | 100,0 % muy bien | 99,6 % muy bien |
| Block Kuzushi GB (Japan) | SGB | 100,3 % muy bien | 100,2 % muy bien |
| Blodia (Japan) | DMG | 100,3 % muy bien | 100,3 % muy bien |
| Blues Brothers, The (USA) | DMG | 100,2 % muy bien | 100,2 % muy bien |
| Blues Brothers, The - Jukebox Adventure (USA) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Bo Jackson Hit and Run (USA) | DMG | 100,2 % muy bien | 100,2 % muy bien |
| Bob the Builder - Fix It Fun (Europa, En/Fr/De/Es/Nl) | CGB | 99,4 % muy bien | 87,3 % jugable |
| Bob the Builder - Fix it Fun (Europa, En/Fr/It) | CGB | 99,4 % muy bien | 87,2 % jugable |
| Bob the Builder - Fix it Fun (Europa, En/Sv/No/Da/Fi) | CGB | 99,4 % muy bien | 87,4 % jugable |
| Boggle Plus (USA) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Bokujou Monogatari GB (Japan) | SGB | 100,0 % muy bien | 99,2 % muy bien |
| Bokujou Monogatari GB (Japan) (SGB Enhanced) (NP) | SGB | 100,0 % muy bien | 99,8 % muy bien |
| Bokujou Monogatari GB (Rev 1) (SGB Enhanced) (Japan) | SGB | 100,0 % muy bien | 99,2 % muy bien |
| Bomb Disposer (Sachen 4-in-1 Vol. 6) (Unl) | DMG | 100,0 % muy bien | 99,8 % muy bien |
| Bomb Jack (USA) | DMG | 100,1 % muy bien | 100,1 % muy bien |
| Bomber Boy (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Bomber King - Scenario 2 (Japan) | DMG | 100,0 % muy bien | 99,6 % muy bien |
| Bomberman Collection (Japan) | SGB | 100,0 % muy bien | 99,8 % muy bien |
| Bomberman GB (Japan) | SGB | 100,2 % muy bien | 100,1 % muy bien |
| Bomberman GB (USA) | SGB | 99,7 % muy bien | 98,9 % muy bien |
| Bomberman GB 2 (Japan) | SGB | 99,7 % muy bien | 99,0 % muy bien |
| Bomberman GB 3 (Japan) | SGB | 100,2 % muy bien | 99,8 % muy bien |
| Bomberman Quest (Europa) | CGB | 99,6 % muy bien | 97,5 % bien |
| Bonk's Adventure (USA) | DMG | 100,0 % muy bien | 99,2 % muy bien |
| Bonk's Revenge (USA) | SGB | 100,1 % muy bien | 99,7 % muy bien |
| Booby Boys (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Boomer's Adventure in ASMIK World (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Boomer's Adventure in ASMIK World (USA) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Boomer's Adventure in ASMIK World 2 (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Boulder Dash (Japan) | DMG | 100,1 % muy bien | 93,9 % bien |
| Boulder Dash (USA) | DMG | 100,1 % muy bien | 94,7 % bien |
| Boxing (Japan) | DMG | 100,3 % muy bien | 99,8 % muy bien |
| Boxxle (USA) | DMG | 100,2 % muy bien | 100,2 % muy bien |
| Boxxle (USA/Europa) (Rev 1) | DMG | 100,2 % muy bien | 100,0 % muy bien |
| Boxxle 2 (USA) | DMG | 100,1 % muy bien | 100,0 % muy bien |
| Boy and His Blob, A - The Rescue of Princess Blobette (Europa) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Boy and His Blob, A - The Rescue of Princess Blobette (USA) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Brain Bender (Europa) | DMG | 100,0 % muy bien | 99,5 % muy bien |
| Brain Drain (Europa) | SGB | 100,1 % muy bien | 100,0 % muy bien |
| Brain Drain (Japan) | SGB | 100,1 % muy bien | 100,0 % muy bien |
| Brain Drain (USA) | SGB | 100,1 % muy bien | 100,0 % muy bien |
| Brainbender (USA) | DMG | 100,0 % muy bien | 99,5 % muy bien |
| Bram Stoker's Dracula (USA) | DMG | 100,0 % muy bien | 99,7 % muy bien |
| BreakThru! (USA) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Bubble Bobble (Europa) | CGB | 100,1 % muy bien | 99,9 % muy bien |
| Bubble Bobble (Japan) | DMG | 100,0 % muy bien | 99,8 % muy bien |
| Bubble Bobble (USA) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Bubble Bobble Jr. (Japan) | DMG | 100,0 % muy bien | 99,6 % muy bien |
| Bubble Bobble Part 2 (USA/Europa) | DMG | 100,0 % muy bien | 99,6 % muy bien |
| Bubble Ghost (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Bubble Ghost (USA) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Bubsy 2 (Europa) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Bubsy 2 (USA) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Bugs Bunny & Lola Bunny - Operation Carrots (Europa) | CGB | 100,1 % muy bien | 95,1 % bien |
| Bugs Bunny (USA) | DMG | 100,1 % muy bien | 98,6 % muy bien |
| Bugs Bunny - Crazy Castle 4 (Europa) | CGB | 98,8 % muy bien | 95,6 % bien |
| Bugs Bunny - Crazy Castle II (USA) | DMG | 101,8 % muy bien | 100,7 % muy bien |
| Bugs Bunny Collection (Japan) | SGB | 100,1 % muy bien | 100,1 % muy bien |
| Bugs Bunny Collection (Rev 1) (SGB Enhanced) (Japan) | SGB | 100,1 % muy bien | 100,1 % muy bien |
| Bugs Bunny et le Chateau des Catastrophes (Frankreich) | CGB | 98,8 % muy bien | 95,6 % bien |
| A Bugs Life (Europa) | CGB | 98,9 % muy bien | 97,7 % bien |
| Bundesliga Stars 2001 (Deutschland) | CGB | 86,1 % jugable | 79,5 % limitado |
| Burai Fighter Deluxe (Japan) | DMG | 100,0 % muy bien | 99,2 % muy bien |
| Burai Fighter Deluxe (USA/Europa) | DMG | 100,1 % muy bien | 96,5 % bien |
| BurgerTime Deluxe (Welt) | DMG | 100,4 % muy bien | 100,3 % muy bien |
| Burning Paper (Japan) | DMG | 100,0 % muy bien | 99,7 % muy bien |
| Bust-A-Move 2 - Arcade Edition (USA) | DMG | 100,2 % muy bien | 99,5 % muy bien |
| Bust-A-Move 3 DX (USA) | DMG | 100,2 % muy bien | 100,1 % muy bien |
| Buster Brothers (USA) | DMG | 100,1 % muy bien | 90,7 % jugable |
| Buzz Lightyear of Star Command (Deutschland) | CGB | 97,1 % bien | 97,7 % bien |
| Ca Da (Japan) | DMG | 100,0 % muy bien | 99,5 % muy bien |
| Cadillac II (Japan) | DMG | 100,1 % muy bien | 100,0 % muy bien |
| Caesars Palace (Europa) | DMG | 100,2 % muy bien | 100,2 % muy bien |
| Caesars Palace (Japan) | DMG | 100,6 % muy bien | 100,6 % muy bien |
| Caesars Palace (Rev 1) (USA) | DMG | 100,6 % muy bien | 100,6 % muy bien |
| Caesars Palace (USA) | DMG | 100,6 % muy bien | 100,6 % muy bien |
| Cannon Fodder (Europa) | CGB | 84,0 % jugable | 76,4 % limitado |
| Capcom Quiz (Japan) | DMG | 100,2 % muy bien | 100,2 % muy bien |
| Captain America and the Avengers (USA) | DMG | 100,1 % muy bien | 99,2 % muy bien |
| Captain Knick-Knack (Sachen) | DMG | 157,1 % muy bien | 122,2 % muy bien |
| Captain Tsubasa (Japan) | SGB | 102,5 % muy bien | 89,2 % jugable |
| Captain Tsubasa VS (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Card Game (Japan) | DMG | 100,1 % muy bien | 100,1 % muy bien |
| Carl Lewis Athletics 2000 (Europa) | CGB | 98,2 % muy bien | 95,3 % bien |
| Carmageddon (Deutschland) | CGB | 99,1 % muy bien | 97,1 % bien |
| Casino Funpak (USA) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Casper (Europa) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Casper (Europa, En/Es/It) | CGB | 99,6 % muy bien | 98,0 % muy bien |
| Casper (Europa, En/Fr/De) | CGB | 99,6 % muy bien | 98,0 % muy bien |
| Casper (USA) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Castelian (Europa) | DMG | 100,0 % muy bien | 99,7 % muy bien |
| Castelian (USA) | DMG | 100,0 % muy bien | 99,7 % muy bien |
| Castle Quest (USA) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Castlevania - Legends (USA) | SGB | 100,0 % muy bien | 99,9 % muy bien |
| Castlevania - The Adventure (USA) (Castlevania Anniversary Collection) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Castlevania Adventure, The (Europa) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Castlevania Adventure, The (USA) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Castlevania II - Belmont's Revenge (USA) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Castlevania II - Belmont's Revenge (USA/Europa) (Castlevania Anniversary Collection) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Catrap (USA) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Catwoman (Europa) | CGB | 99,7 % muy bien | 98,6 % muy bien |
| Catz - Your Virtual Petz Palz (Europa) | CGB | 79,8 % limitado | 72,2 % limitado |
| Cave Noire (Japan) | DMG | 100,3 % muy bien | 100,3 % muy bien |
| Centipede (Europa) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Centipede (Europa) | CGB | 100,0 % muy bien | 97,2 % bien |
| Centipede (USA) | DMG | 100,0 % muy bien | 99,8 % muy bien |
| Chacha Maru Panic (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Chachamaru Boukenki 3 - Abyss no Tou (Japan) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Chalvo 55 - Super Puzzle Action (Japan) | DMG | 100,9 % muy bien | 99,5 % muy bien |
| Championship Pool (USA) | DMG | 100,1 % muy bien | 99,4 % muy bien |
| Chase H.Q. (Japan) | DMG | 100,0 % muy bien | 87,5 % jugable |
| Chase H.Q. (USA) | DMG | 100,0 % muy bien | 97,9 % bien |
| Chase H.Q. - Secret Police (USA) | CGB | 100,1 % muy bien | 100,0 % muy bien |
| Chessmaster, The (Europa) | DMG | 100,8 % muy bien | 100,5 % muy bien |
| Chessmaster, The (Japan) | DMG | 100,8 % muy bien | 100,5 % muy bien |
| Chessmaster, The (USA) (Rev 1) | DMG | 100,2 % muy bien | 100,2 % muy bien |
| Chessmaster, The (USA/Europa) | DMG | 100,2 % muy bien | 100,2 % muy bien |
| Chibi Maruko-chan - Maruko Deluxe Gekijou (Japan) | SGB | 100,1 % muy bien | 94,0 % bien |
| Chibi Maruko-chan - Okozukai Daisakusen (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Chibi Maruko-chan 2 - Deluxe Maruko World (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Chibi Maruko-chan 3 - Mezase! Game Taishou no Maki (Japan) | DMG | 100,0 % muy bien | 98,0 % muy bien |
| Chibi Maruko-chan 4 - Kore ga Nippon dayo! Ouji-sama (Japan) | DMG | 100,0 % muy bien | 95,6 % bien |
| Chiki Chiki Tengoku (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Chiki Race (Japan) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Choplifter II (Japan) | DMG | 100,0 % muy bien | 98,6 % muy bien |
| Choplifter II - Rescue & Survive (Europa) | DMG | 100,0 % muy bien | 98,6 % muy bien |
| Choplifter II - Rescue & Survive (USA) | DMG | 100,0 % muy bien | 98,6 % muy bien |
| Choplifter III (Europa) | DMG | 100,0 % muy bien | 91,6 % jugable |
| Chuck Rock (USA) | DMG | 100,0 % muy bien | 99,6 % muy bien |
| Chuugaku Eijukugo 350 (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Chuugaku Eitango 1700 (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Cliffhanger (USA/Europa) | DMG | 100,1 % muy bien | 98,5 % muy bien |
| Colin McRae Rally (Europa) | CGB | 91,8 % jugable | 70,6 % limitado |
| Collection Pocket (Japan) | SGB | 100,1 % muy bien | 100,0 % muy bien |
| College Slam (USA) | DMG | 100,1 % muy bien | 85,7 % jugable |
| Command Master (Japan) | CGB | 80,3 % jugable | 72,0 % limitado |
| Contra (Japan) | DMG | 100,1 % muy bien | 100,1 % muy bien |
| Contra (Welt) (Contra Anniversary Collection) | DMG | 100,1 % muy bien | 100,1 % muy bien |
| Contra - The Alien Wars (USA) | SGB | 100,1 % muy bien | 97,5 % bien |
| Contra Spirits (Japan) | SGB | 100,1 % muy bien | 97,6 % bien |
| Cool Ball (USA) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Cool Bricks (Europa) | CGB | 96,9 % bien | 95,9 % bien |
| Cool Hand (Europa) | DMG | 100,0 % muy bien | 94,5 % bien |
| Cool Hand (Europa) | CGB | 99,5 % muy bien | 98,1 % muy bien |
| Cool Hand (Fr/De) (Europa) | DMG | 100,0 % muy bien | 94,6 % bien |
| Cool Spot (Europa) | DMG | 100,0 % muy bien | 99,7 % muy bien |
| Cool Spot (USA) | DMG | 100,0 % muy bien | 99,7 % muy bien |
| Cool World (USA) | DMG | 99,9 % muy bien | 99,0 % muy bien |
| Cosmo Tank (Japan) | DMG | 100,7 % muy bien | 95,6 % bien |
| Cosmo Tank (USA) | DMG | 100,4 % muy bien | 99,4 % muy bien |
| Crayon Shin-Chan (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Crayon Shin-Chan 2 (Japan) | DMG | 100,1 % muy bien | 98,8 % muy bien |
| Crayon Shin-Chan 3 - Ora no Gokigen Athletic (Japan) | DMG | 100,0 % muy bien | 98,7 % muy bien |
| Crayon Shin-Chan 4 (Japan) | SGB | 100,3 % muy bien | 99,1 % muy bien |
| Crayon Shin-Chan 5 (Japan) | SGB | 100,0 % muy bien | 100,0 % muy bien |
| Crazy Bikers (Europa) | CGB | 94,6 % bien | 86,1 % jugable |
| Crazy Burger (Sachen) | DMG | 100,1 % muy bien | 94,6 % bien |
| Croc (USA/Europa) | CGB | 99,7 % muy bien | 87,0 % jugable |
| Croc 2 (USA/Europa) | CGB | 99,8 % muy bien | 97,1 % bien |
| Cross Country Racing (Europa) | CGB | 98,7 % muy bien | 98,4 % muy bien |
| Crystal Clear | CGB | 100,0 % muy bien | 99,9 % muy bien |
| Crystal Quest (USA) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Cult Jump (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Cult Master - Ultraman ni Miserarete (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Cutthroat Island (USA) | DMG | 100,0 % muy bien | 99,8 % muy bien |
| Cyber Formula GPX (Japan) | DMG | 100,0 % muy bien | 93,0 % bien |
| Cyraid (USA) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Daedalean Opus (USA) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Daffy Duck (SGB Enhanced) (USA/Europa) | SGB | 100,2 % muy bien | 98,9 % muy bien |
| Daffy Duck - The Marvin Missions (Europa) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Daffy Duck - The Marvin Missions (Japan) | SGB | 100,0 % muy bien | 98,7 % muy bien |
| Dai-2-Ji Super Robot Taisen G (Deutschland) | SGB | 88,8 % jugable | 87,2 % jugable |
| Daikatana (Europa, En/Fr/It) | CGB | 99,0 % muy bien | 97,5 % bien |
| Daikatana (Europa, Fr/De/Es) | CGB | 99,1 % muy bien | 97,6 % bien |
| Daisenryaku (Japan) | DMG | 100,2 % muy bien | 100,2 % muy bien |
| Dan Laser (Sachen) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Darkman (USA) | DMG | 100,0 % muy bien | 95,3 % bien |
| Darkwing Duck (Deutschland) | DMG | 100,1 % muy bien | 99,0 % muy bien |
| Darkwing Duck (Europa) | DMG | 100,1 % muy bien | 98,8 % muy bien |
| Darkwing Duck (S) | DMG | 100,1 % muy bien | 98,9 % muy bien |
| Darkwing Duck (USA) | DMG | 100,1 % muy bien | 98,9 % muy bien |
| Daruman Busters (Japan) | DMG | 100,0 % muy bien | 99,6 % muy bien |
| Das Geheimnis der Happy Hippo-Insel (Deutschland) | CGB | 74,5 % limitado | 61,8 % limitado |
| David Beckham Soccer (Europa) | CGB | 95,0 % bien | 93,9 % bien |
| Days of Thunder (USA) | DMG | 100,2 % muy bien | 97,2 % bien |
| Dead Heat Scramble (Japan) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Dead Heat Scramble (USA) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Deadly Skies (Europa) | CGB | 55,4 % apenas jugable | 50,4 % apenas jugable |
| Deep - Final Mission (Sachen) | DMG | 100,0 % muy bien | 97,6 % bien |
| Defender-Joust (USA) | SGB | 100,0 % muy bien | 99,7 % muy bien |
| Deja Vu I & II - The Casebooks of Ace Harding (Europa, En/Fr) | CGB | 100,0 % muy bien | 99,5 % muy bien |
| Deja Vu I & II - The Casebooks of Ace Harding (Europa, Fr/De) | CGB | 99,9 % muy bien | 99,5 % muy bien |
| Denki Blocks (Europa) | CGB | 96,4 % bien | 93,2 % bien |
| Dennis (Europa) | DMG | 100,0 % muy bien | 99,4 % muy bien |
| Dennis the Menace (USA) | DMG | 100,0 % muy bien | 99,4 % muy bien |
| Densha de Go! (Unl) | CGB | 97,9 % bien | 97,8 % bien |
| Der Koenig der Loewen - Simbas grosses Abenteuer (Deutschland) | CGB | 99,2 % muy bien | 84,0 % jugable |
| Desert Strike - Return to the Gulf (Europa) | SGB | 99,9 % muy bien | 93,6 % bien |
| Desert Strike - Return to the Gulf (USA) | SGB | 99,9 % muy bien | 93,6 % bien |
| Dexterity (USA) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Dick Tracy (USA) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Die Maus - Verrueckte Olympiade (Deutschland) | CGB | 90,9 % jugable | 80,5 % jugable |
| Die Monster AG (Deutschland) | CGB | 99,4 % muy bien | 89,4 % jugable |
| Die Original Moorhuhn Jagd (Deutschland) | CGB | 92,4 % bien | 85,8 % jugable |
| Dig Dug (Europa) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Dig Dug (USA) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Dino Breeder (Japan) | SGB | 100,1 % muy bien | 95,2 % bien |
| Dino Breeder (Rev 1) (SGB Enhanced) (Japan) | SGB | 100,2 % muy bien | 97,4 % bien |
| Dino Breeder 2 (Japan) | SGB | 100,2 % muy bien | 96,1 % bien |
| Dinosaur (Europa) | CGB | 98,3 % muy bien | 93,6 % bien |
| Dinosaurus (USA) | CGB | 99,5 % muy bien | 98,6 % muy bien |
| Dirty Racing (Japan) | DMG | 100,0 % muy bien | 99,6 % muy bien |
| Disney's Mulan (USA) | SGB | 100,0 % muy bien | 92,5 % bien |
| Disneys Tarzan (Deutschland) | CGB | 98,6 % muy bien | 89,7 % jugable |
| Diva Starz (Deutschland) | CGB | 92,7 % bien | 87,4 % jugable |
| Diva Starz (Europa) | CGB | 83,1 % jugable | 73,7 % limitado |
| Diva Starz (Frankreich) | CGB | 92,6 % bien | 86,4 % jugable |
| DMG Gariba Boui (Japan) | SGB | 100,0 % muy bien | 100,0 % muy bien |
| Dodge Ball (Japan) | DMG | 100,1 % muy bien | 96,6 % bien |
| Dodge Boy (Japan) | DMG | 100,1 % muy bien | 85,0 % jugable |
| Dodge Danpei (Japan) | DMG | 100,0 % muy bien | 95,3 % bien |
| Dogz - Your Virtual Petz Palz (Europa) | CGB | 79,7 % limitado | 72,9 % limitado |
| Donald Duck - Goin Quackers (Europa) | CGB | 99,2 % muy bien | 95,5 % bien |
| Donald Duck in Maui Mallard (USA) | DMG | 100,1 % muy bien | 97,2 % bien |
| Donkey Kong (SGB Enhanced) (UJ) | SGB | 100,3 % muy bien | 96,1 % bien |
| Donkey Kong (Welt) (Rev 1) (SGB Enhanced) | SGB | 100,3 % muy bien | 98,8 % muy bien |
| Donkey Kong Country (USA/Europa) | CGB | 99,2 % muy bien | 98,4 % muy bien |
| Donkey Kong Land (Japan) | SGB | 100,1 % muy bien | 99,6 % muy bien |
| Donkey Kong Land (USA) | SGB | 100,0 % muy bien | 92,4 % bien |
| Donkey Kong Land 2 (USA/Europa) | SGB | 100,0 % muy bien | 99,6 % muy bien |
| Donkey Kong Land III (Rev 1) (SGB Enhanced) (USA/Europa) | SGB | 100,0 % muy bien | 99,6 % muy bien |
| Donkey Kong Land III (USA) | SGB | 100,0 % muy bien | 99,6 % muy bien |
| Doraemon (Japan) | DMG | 100,0 % muy bien | 99,7 % muy bien |
| Doraemon 2 (Japan) | DMG | 100,6 % muy bien | 100,3 % muy bien |
| Doraemon DX 10 (Japan) | SGB | 100,0 % muy bien | 100,0 % muy bien |
| Doraemon Kart (Japan) | SGB | 100,0 % muy bien | 87,3 % jugable |
| Doraemon no Study Boy 1 - Shou 1 Kokugo Kanji (Japan) | DMG | 100,3 % muy bien | 100,3 % muy bien |
| Doraemon no Study Boy 2 - Shou 1 Sansuu Keisan (Japan) | DMG | 100,3 % muy bien | 100,3 % muy bien |
| Doraemon no Study Boy 3 - Ku Ku Master (Japan) | DMG | 100,3 % muy bien | 100,0 % muy bien |
| Doraemon no Study Boy 4 - Shou ni Kokugo Kanji (Japan) | DMG | 100,2 % muy bien | 100,2 % muy bien |
| Doraemon no Study Boy 5 - Shou 2 Sansuu Keisan (Japan) | DMG | 101,0 % muy bien | 101,0 % muy bien |
| Doraemon no Study Boy 6 - Gakushuu Kanji Master 1006 (Japan) | DMG | 100,2 % muy bien | 100,2 % muy bien |
| Double Dragon (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Double Dragon (USA) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Double Dragon 2 (USA) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Double Dragon 3 (USA) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Double Dribble - 5 on 5 (USA) | DMG | 100,0 % muy bien | 95,0 % bien |
| Double Yakuman (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Double Yakuman 2 (Japan) | DMG | 100,7 % muy bien | 100,3 % muy bien |
| Double Yakuman Jr (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Doug - Le Grande Aventure (Frankreich) | CGB | 96,3 % bien | 96,5 % bien |
| Dougs Big Game (Deutschland) | CGB | 96,3 % bien | 96,3 % bien |
| Dougs Big Game (Europa) | CGB | 95,0 % bien | 94,8 % bien |
| Dr. Franken (Europa) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Dr. Franken (Japan) | DMG | 100,4 % muy bien | 99,2 % muy bien |
| Dr. Franken (USA) | DMG | 100,4 % muy bien | 99,2 % muy bien |
| Dr. Franken II (USA/Europa) | DMG | 100,0 % muy bien | 99,3 % muy bien |
| Dr. Mario (Welt) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Dr. Mario (Welt) (Rev 1) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Dracula - Crazy Vampire (Europa) | CGB | 100,0 % muy bien | 97,7 % bien |
| Dracula Densetsu (Japan) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Dracula Densetsu (Japan) (Castlevania Anniversary Collection) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Dracula Densetsu II (Japan) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Dracula Densetsu II (Japan) (Castlevania Anniversary Collection) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Dragon Ball Z - Gokuu Gekitouden (Japan) | SGB | 99,9 % muy bien | 99,8 % muy bien |
| Dragon Ball Z - Gokuu Hishouden (Japan) | SGB | 100,0 % muy bien | 99,1 % muy bien |
| Dragon Ball Z - Legendaere Superkaempfer (Deutschland) | CGB | 99,8 % muy bien | 99,8 % muy bien |
| Dragon Ball Z - Legendary Super Warriors (Europa) | CGB | 99,8 % muy bien | 99,8 % muy bien |
| Dragon Ball Z - Les Guerriers Legendaires (Frankreich) | CGB | 99,8 % muy bien | 99,8 % muy bien |
| Dragon Heart (Frankreich) | DMG | 100,1 % muy bien | 98,8 % muy bien |
| Dragon Heart (USA) | DMG | 100,0 % muy bien | 98,9 % muy bien |
| Dragon Quest Monsters (Deutschland) | CGB | 100,0 % muy bien | 98,6 % muy bien |
| Dragon Slayer Gaiden (Japan) | DMG | 100,1 % muy bien | 100,1 % muy bien |
| Dragon Slayer I (Japan) | DMG | 100,0 % muy bien | 99,4 % muy bien |
| Dragon Tail (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Dragon Tales - Dragon Wings (Europa) | CGB | 88,2 % jugable | 71,3 % limitado |
| Dragon Warrior I & II (USA) | CGB | 98,6 % muy bien | 90,0 % jugable |
| Dragon Warrior III (USA) | CGB | 99,8 % muy bien | 99,8 % muy bien |
| Dragon's Lair (Japan) | DMG | 100,2 % muy bien | 98,1 % muy bien |
| Dragon's Lair - The Legend (Europa) | DMG | 100,0 % muy bien | 99,4 % muy bien |
| Dragon's Lair - The Legend (USA) | DMG | 100,2 % muy bien | 98,2 % muy bien |
| Driver (Europa) | CGB | 99,9 % muy bien | 99,7 % muy bien |
| Dropzone (Europa) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Dropzone (USA) | CGB | 100,0 % muy bien | 99,7 % muy bien |
| Duck Adventures (Sachen 4-in-1 Vol. 1) (Unl) | DMG | 100,0 % muy bien | 99,3 % muy bien |
| Duck Tales (Europa) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Duck Tales (Japan) | DMG | 100,1 % muy bien | 99,6 % muy bien |
| Duck Tales (USA) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Duck Tales 2 (Europa) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Duck Tales 2 (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Duck Tales 2 (USA) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Duke Nukem (Europa) | CGB | 99,6 % muy bien | 85,5 % jugable |
| The Dukes of Hazzard - Racing for Home (Europa, En/Fr/De) | CGB | 96,3 % bien | 84,3 % jugable |
| Dungeonland (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| DX Bakenou (Japan) | DMG | 103,4 % muy bien | 103,4 % muy bien |
| DX Bakenou Z (Japan) | DMG | 100,3 % muy bien | 100,3 % muy bien |
| DX Bakenou Z (Japan) (Rev 1) | DMG | 100,3 % muy bien | 100,3 % muy bien |
| Dynablaster (Europa) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| E.T. - The Extra-Terrestrial - Escape from Planet Earth (Europa) | CGB | 99,6 % muy bien | 99,6 % muy bien |
| E.T. - The Extra-Terrestrial and the Cosmic Garden (Europa) | CGB | 96,7 % bien | 90,1 % jugable |
| Earthworm Jim (Europa) | DMG | 100,3 % muy bien | 94,4 % bien |
| Earthworm Jim (USA) | DMG | 100,3 % muy bien | 94,4 % bien |
| Eijukugo Target 1000 (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Eitango Center 1500 (Japan) | DMG | 100,4 % muy bien | 100,4 % muy bien |
| Eitango Target 1900 (Japan) | DMG | 100,3 % muy bien | 100,3 % muy bien |
| Elevator Action (Japan) | DMG | 100,0 % muy bien | 99,6 % muy bien |
| Elevator Action (USA) | DMG | 100,0 % muy bien | 99,7 % muy bien |
| Elevator Action EX (Europa) | CGB | 98,9 % muy bien | 98,3 % muy bien |
| Elite Soccer (USA) | SGB | 100,1 % muy bien | 90,3 % jugable |
| Elmo in Grouchland (Europa) | CGB | 86,6 % jugable | 89,3 % jugable |
| The Emperors New Groove (Europa) | CGB | 92,3 % bien | 78,5 % limitado |
| Emperors New Groove The E EnFrDeEsIt | CGB | 92,3 % bien | 78,5 % limitado |
| European Super League (Europa) | CGB | 75,4 % limitado | 66,1 % limitado |
| Evel Knievel (Europa) | CGB | 93,0 % bien | 78,9 % limitado |
| Exchanger (Japan) | SGB | 100,1 % muy bien | 99,9 % muy bien |
| Exodus - Journey to the Promised Land (USA) (Unl) | DMG | 100,0 % muy bien | 99,3 % muy bien |
| Explosive Brick '94 (Sachen) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Extra Bases! (USA) | DMG | 100,2 % muy bien | 97,4 % bien |
| Extreme Ghostbusters (Europa) | CGB | 99,5 % muy bien | 85,2 % jugable |
| F-1 Boy (Japan) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| F-1 Race (Welt) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| F-1 Race (Welt) (Rev 1) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| F-1 Racing Championship (Europa) | CGB | 66,2 % limitado | 60,2 % limitado |
| F-1 Spirit (Japan) | DMG | 100,1 % muy bien | 100,0 % muy bien |
| F-1 World Grand Prix (USA) | CGB | 100,0 % muy bien | 99,9 % muy bien |
| F-1 World Grand Prix II (Europa) | CGB | 70,8 % limitado | 65,2 % limitado |
| F-15 Strike Eagle (USA) | DMG | 100,0 % muy bien | 97,5 % bien |
| The F.A. Premier League Stars 2001 (USA) | CGB | 99,9 % muy bien | 99,8 % muy bien |
| F1 Championship Season 2000 (Europa) | CGB | 94,9 % bien | 82,5 % jugable |
| F1 Pole Position (USA/Europa) | DMG | 100,0 % muy bien | 99,4 % muy bien |
| F1 Racing Championship E EnFrDeEsIt | CGB | 66,2 % limitado | 60,2 % limitado |
| Faceball 2000 (USA) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Fairy Tale's Club (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Family Jockey (Japan) | DMG | 100,0 % muy bien | 99,7 % muy bien |
| Family Jockey 2 (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Famista (Japan) | DMG | 100,2 % muy bien | 97,3 % bien |
| Famista 2 (Japan) | DMG | 100,3 % muy bien | 96,4 % bien |
| Famista 3 (Japan) | DMG | 100,3 % muy bien | 97,2 % bien |
| Fastest Lap (UJ) | DMG | 101,7 % muy bien | 101,6 % muy bien |
| Fastest Lap (USA) | DMG | 101,7 % muy bien | 101,6 % muy bien |
| Felix the Cat (USA) | DMG | 100,1 % muy bien | 99,8 % muy bien |
| Ferrari - Grand Prix Challenge (Japan) | DMG | 100,0 % muy bien | 99,8 % muy bien |
| Ferrari - Grand Prix Challenge (USA) | DMG | 100,0 % muy bien | 95,1 % bien |
| Fidgetts, The (Japan) | DMG | 100,0 % muy bien | 99,6 % muy bien |
| Fidgetts, The (USA/Europa) | DMG | 100,0 % muy bien | 99,8 % muy bien |
| FIFA - Road to World Cup 98 (Rev 1) (SGB Enhanced) (Europa) | SGB | 100,0 % muy bien | 87,4 % jugable |
| FIFA International Soccer (USA) | SGB | 100,0 % muy bien | 82,0 % jugable |
| FIFA Soccer '96 (USA/Europa) | SGB | 100,1 % muy bien | 83,7 % jugable |
| FIFA Soccer '97 (USA) [512-Byte-Kopierer-Header entfernt] | DMG | 99,9 % muy bien | 86,2 % jugable |
| FIFA Soccer '98 - Road to the World Cup (USA) | SGB | 100,0 % muy bien | 87,4 % jugable |
| Fighting Simulator 2in1 - Flying Warriors (USA) | DMG | 100,1 % muy bien | 99,3 % muy bien |
| Final Fantasy 4 (Unl) | DMG | 100,0 % muy bien | 98,8 % muy bien |
| Final Fantasy Adventure (USA) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Final Fantasy Adventure (Welt) (Collection of Mana) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Final Fantasy Legend II (USA) | DMG | 100,0 % muy bien | 98,6 % muy bien |
| Final Fantasy Legend II (Welt) (Collection of SaGa) | DMG | 100,0 % muy bien | 98,6 % muy bien |
| Final Fantasy Legend III (USA) | DMG | 100,0 % muy bien | 97,8 % bien |
| Final Fantasy Legend III (Welt) (Collection of SaGa) | DMG | 100,0 % muy bien | 97,8 % bien |
| Final Fantasy Legend, The (USA) | DMG | 100,0 % muy bien | 97,3 % bien |
| Final Fantasy Legend, The (Welt) (Collection of SaGa) | DMG | 100,0 % muy bien | 97,3 % bien |
| Final Reverse (Japan) | DMG | 100,3 % muy bien | 100,0 % muy bien |
| Fire Dragon (Unl) | DMG | 100,2 % muy bien | 100,0 % muy bien |
| Fire Fighter (USA) | DMG | 100,0 % muy bien | 99,7 % muy bien |
| Fish Dude (USA) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| The Fish Files (Europa) | CGB | 57,1 % apenas jugable | 43,7 % apenas jugable |
| Fist of the North Star (USA) | DMG | 100,1 % muy bien | 100,0 % muy bien |
| Fix & Foxi - Episode 1 Lupo (Europa) | CGB | 98,0 % muy bien | 90,6 % jugable |
| Flappy Special (Japan) | DMG | 100,0 % muy bien | 99,4 % muy bien |
| Flash, The (USA) | DMG | 99,1 % muy bien | 84,4 % jugable |
| Fleet Commander VS (Japan) | DMG | 100,3 % muy bien | 99,9 % muy bien |
| The Flintstones - Burgertime in Bedrock (Europa) | CGB | 97,5 % bien | 96,6 % bien |
| Flintstones, The (USA) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Flintstones, The - King Rock Treasure Island (USA) | DMG | 100,1 % muy bien | 99,0 % muy bien |
| Flipper & Lopaka E M10 | CGB | 99,6 % muy bien | 96,5 % bien |
| Flipull (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Flipull (Unl) [p2] | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Flipull (USA) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Football International (USA) | DMG | 100,5 % muy bien | 90,5 % jugable |
| Foreman for Real (Japan) | DMG | 100,7 % muy bien | 100,7 % muy bien |
| Foreman for Real (USA) | DMG | 100,7 % muy bien | 100,7 % muy bien |
| Fort Boyard (Europa) | CGB | 98,8 % muy bien | 97,8 % bien |
| Fortified Zone (USA) | DMG | 100,1 % muy bien | 100,1 % muy bien |
| Frank Thomas' Big Hurt Baseball (USA) | DMG | 100,2 % muy bien | 99,9 % muy bien |
| Freestyle Scooter (Europa) | CGB | 82,0 % jugable | 67,1 % limitado |
| Frisky Tom (Japan) | SGB | 100,0 % muy bien | 99,7 % muy bien |
| Frogger (Europa) | CGB | 100,1 % muy bien | 100,1 % muy bien |
| Frogger (USA) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| From TV Animation Slam Dunk - Gakeppuchi no Kesshou League (Japan) | SGB | 100,1 % muy bien | 100,0 % muy bien |
| From TV Animation Slam Dunk 2 - Zenkoku heno Tip Off (Japan) | SGB | 102,2 % muy bien | 94,6 % bien |
| From TV Animation Slam Dunk Limited Edition (Japan) | SGB | 101,4 % muy bien | 97,5 % bien |
| Frommer's Personal Organizer (USA) | DMG | 100,0 % muy bien | 99,6 % muy bien |
| Frommer's Travel Guide (USA) | DMG | 100,0 % muy bien | 97,4 % bien |
| Funny Field (Japan) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Fushigi na Blobby - Princess Blob o Tsukue! (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Fushigi no Dungeon - Fuurai no Shiren GB (Japan) | SGB | 100,8 % muy bien | 95,8 % bien |
| G1 King - 3 Biki no Yosouya (Japan) | DMG | 101,4 % muy bien | 101,4 % muy bien |
| Galaga & Galaxian (Europa) | SGB | 100,1 % muy bien | 100,0 % muy bien |
| Galaga & Galaxian (Japan) | SGB | 100,0 % muy bien | 100,0 % muy bien |
| Galaga & Galaxian (USA) | SGB | 100,1 % muy bien | 100,0 % muy bien |
| Game & Watch Gallery (Europa) | SGB | 100,7 % muy bien | 99,5 % muy bien |
| Game & Watch Gallery (SGB Enhanced) (USA) | SGB | 100,7 % muy bien | 99,5 % muy bien |
| Game & Watch Gallery (USA) | SGB | 100,7 % muy bien | 99,5 % muy bien |
| Game & Watch Gallery 2 (Japan) | SGB | 100,3 % muy bien | 100,1 % muy bien |
| Game Boy Controller Kensa Cartridge (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Game Boy Datenlogger 1 (Deutschland) (v1.0) (GBD1) (Unl) | CGB | 100,2 % muy bien | 99,5 % muy bien |
| Game Boy Digital Sampling Oscilloscope (Europa) (v3.6) (GBDSO) (Unl) | DMG | 100,0 % muy bien | 96,5 % bien |
| Game Boy Wars Turbo - Famitsu Version (SGB Enhanced) (Japan) | SGB | 100,0 % muy bien | 100,0 % muy bien |
| Game of Harmony, The (USA) | DMG | 98,5 % muy bien | 98,0 % muy bien |
| Gameboy Camera (USA/Europa) – **no compatible** | SGB | 107,7 % muy bien | 100,0 % muy bien |
| Gameboy Camera Gold - Zelda Edition (USA) – **no compatible** | SGB | 107,7 % muy bien | 100,0 % muy bien |
| Gameboy Gallery (Japan) | SGB | 103,3 % muy bien | 100,3 % muy bien |
| Gameboy Gallery (USA) | SGB | 100,0 % muy bien | 100,0 % muy bien |
| Gameboy Gallery 2 (A) | SGB | 100,7 % muy bien | 99,5 % muy bien |
| Gameboy Gallery 3 (A) | CGB | 100,3 % muy bien | 100,1 % muy bien |
| Gameboy Smart Card (CCL Copier) (Unl) | DMG | 0,0 % no jugable | 0,0 % no jugable |
| Gameboy Wars (Japan) | DMG | 100,1 % muy bien | 100,1 % muy bien |
| Gameboy Wars Turbo (Japan) | SGB | 100,0 % muy bien | 100,0 % muy bien |
| Gamera - Daikai Jukuchuu Kessen (Japan) | SGB | 99,4 % muy bien | 99,0 % muy bien |
| Games Frenzy (Europa) | CGB | 100,0 % muy bien | 99,9 % muy bien |
| Ganbare Goemon (Japan) | DMG | 100,0 % muy bien | 99,6 % muy bien |
| Ganbare Goemon 2 (Japan) | SGB | 100,0 % muy bien | 99,4 % muy bien |
| Ganbaruga (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Ganso!! Yancha Maru (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Garfield Labyrinth (Europa) | DMG | 100,2 % muy bien | 99,4 % muy bien |
| Gargoyle's Quest (Europa) (Rev 1) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Gargoyle's Quest - Ghosts'n Goblins (USA/Europa) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Gauntlet II (USA) | DMG | 100,0 % muy bien | 99,3 % muy bien |
| GB Basketball (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| GB Gamejack 16M Test Program (Unl) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| GB Gamejack 16M V2.00 (Unl) | DMG | 101,3 % muy bien | 100,7 % muy bien |
| GB Gamejack 64M (Unl) | DMG | 101,3 % muy bien | 100,7 % muy bien |
| GB Genjin (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| GB Genjin 2 (Japan) | SGB | 100,1 % muy bien | 98,4 % muy bien |
| GB Genjin Collection (Japan) | SGB | 100,0 % muy bien | 99,9 % muy bien |
| GB Genjin Land - Viva Chikkun Oukoku (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| GB Pachislot Hissyouhou Jr. (Japan) | DMG | 100,0 % muy bien | 99,3 % muy bien |
| GBKiss Mini Games (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Gear Works (USA) | DMG | 99,9 % muy bien | 90,3 % jugable |
| Gem Gem (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Genjin Cottu (Japan) | SGB | 100,0 % muy bien | 99,9 % muy bien |
| Gensan 2 (Japan) | DMG | 100,0 % muy bien | 99,1 % muy bien |
| Gensan Quiz (Japan) | DMG | 100,1 % muy bien | 99,1 % muy bien |
| George Foreman's KO Boxing (USA) | DMG | 100,2 % muy bien | 88,5 % jugable |
| Getaway, The (USA) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Gex - Enter the Gecko (USA, Europa) | CGB | 100,0 % muy bien | 89,0 % jugable |
| Gex 3 - Deep Cover Gecko (Europa) | CGB | 78,5 % limitado | 68,3 % limitado |
| Ghostbusters II (Japan) | DMG | 100,0 % muy bien | 98,5 % muy bien |
| Ghostbusters II (USA/Europa) | DMG | 100,0 % muy bien | 98,8 % muy bien |
| Gift (Demo Version) (Europa) | CGB | 100,1 % muy bien | 99,7 % muy bien |
| Gift (Europa) | CGB | 100,0 % muy bien | 96,3 % bien |
| Gifty (Deutschland) | CGB | 100,0 % muy bien | 96,3 % bien |
| Ginga (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Go Go Ackman (Japan) | SGB | 100,0 % muy bien | 95,1 % bien |
| Go Go Hitchike (Japan) | SGB | 99,7 % muy bien | 99,4 % muy bien |
| Go! Go! Tank (Japan) | DMG | 100,1 % muy bien | 100,1 % muy bien |
| Go! Go! Tank (USA) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Goal! (Europa) | DMG | 100,2 % muy bien | 88,9 % jugable |
| Goal! (USA) | DMG | 100,2 % muy bien | 89,0 % jugable |
| God Medicine (Japan) | DMG | 100,0 % muy bien | 98,4 % muy bien |
| God Medicine FB (Japan) | SGB | 100,0 % muy bien | 98,3 % muy bien |
| Godzilla (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Godzilla (USA) | DMG | 100,3 % muy bien | 100,1 % muy bien |
| Godzilla - The Series (Europa) | CGB | 99,7 % muy bien | 84,6 % jugable |
| Godzilla - The Series - Monster Wars (Europa) | CGB | 99,6 % muy bien | 87,6 % jugable |
| Gojira (Japan) | DMG | 99,7 % muy bien | 99,1 % muy bien |
| Gold and Glory - The Road to El Dorado (Europa) | CGB | 99,5 % muy bien | 99,2 % muy bien |
| Golden Goal (Deutschland) | CGB | 72,2 % limitado | 62,7 % limitado |
| Golden Goal (Europa) | CGB | 71,8 % limitado | 62,2 % limitado |
| Golf (Welt) | DMG | 100,1 % muy bien | 100,1 % muy bien |
| Golf Classic (USA) | SGB | 100,0 % muy bien | 90,8 % jugable |
| Goukaku Boy GOLD - Shikakui Atama o Maruku Suru - Joushiki no Sho (IE Institute) (Japan) | DMG | 100,0 % muy bien | 91,0 % jugable |
| Goukaku Boy GOLD - Shikakui Atama o Maruku Suru - Joushiki no Sho (Imagineer) (Japan) | DMG | 100,0 % muy bien | 90,2 % jugable |
| Goukaku Boy GOLD - Shikakui Atama o Maruku Suru - Kanji no Tatsujin (Imagineer) (Japan) | DMG | 100,0 % muy bien | 97,0 % bien |
| Goukaku Boy GOLD - Shikakui Atama o Maruku Suru - Kanji no Tatsujin (Japan) (IE Institute) | DMG | 100,0 % muy bien | 97,0 % bien |
| Goukaku Boy GOLD - Shikakui Atama o Maruku Suru - Keisan no Tatsujin (Imagineer) (Japan) | DMG | 100,0 % muy bien | 97,1 % bien |
| Goukaku Boy GOLD - Shikakui Atama o Maruku Suru - Keisan no Tatsujin (Japan) (IE Institute) | DMG | 100,0 % muy bien | 97,0 % bien |
| Goukaku Boy GOLD - Shikakui Atama o Maruku Suru - Zukei no Tatsujin (Japan) | DMG | 100,0 % muy bien | 97,5 % bien |
| Goukaku Boy Series - Gakken - Yojijukugo 288 (Japan) | DMG | 102,1 % muy bien | 101,7 % muy bien |
| Goukaku Boy Series - Shikakui Atama o Maruku Suru - Kokugo Battle Hen (IE Institute) (Japan) | DMG | 100,2 % muy bien | 99,6 % muy bien |
| Goukaku Boy Series - Shikakui Atama o Maruku Suru - Kokugo Battle Hen (Imagineer) (Japan) | DMG | 100,2 % muy bien | 98,6 % muy bien |
| Goukaku Boy Series - Shikakui Atama o Maruku Suru - Rika Battle Hen (IE Institute) (Japan) | DMG | 100,6 % muy bien | 99,2 % muy bien |
| Goukaku Boy Series - Shikakui Atama o Maruku Suru - Rika Battle Hen (Imagineer) (Japan) | DMG | 100,6 % muy bien | 99,1 % muy bien |
| Goukaku Boy Series - Shikakui Atama o Maruku Suru - Sansuu Battle Hen (IE Institute) (Japan) | DMG | 100,6 % muy bien | 100,5 % muy bien |
| Goukaku Boy Series - Shikakui Atama o Maruku Suru - Sansuu Battle Hen (Imagineer) (Japan) | DMG | 100,6 % muy bien | 100,5 % muy bien |
| Goukaku Boy Series - Shikakui Atama o Maruku Suru - Shakai Battle Hen (IE Institute) (Japan) | DMG | 100,8 % muy bien | 97,6 % bien |
| Goukaku Boy Series - Shikakui Atama o Maruku Suru - Shakai Battle Hen (Imagineer) (Japan) | DMG | 100,8 % muy bien | 97,5 % bien |
| Goukaku Boy Series - Shikakui Atama o Maruku Suru - Suuji de Asobou Sansuu Hen (Rev 1) (Japan) | DMG | 101,3 % muy bien | 100,9 % muy bien |
| Gourmet Paradise (USA) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Gradius - The Interstellar Assault (USA) | DMG | 100,0 % muy bien | 99,3 % muy bien |
| Grand Prix (USA/Europa) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Grand Theft Auto (Europa) | CGB | 83,4 % jugable | 83,0 % jugable |
| Grand Theft Auto 2 (Europa) | CGB | 68,6 % limitado | 60,3 % limitado |
| Great Greed (USA) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Gremlins 2 - The New Batch (Welt) | DMG | 100,0 % muy bien | 99,6 % muy bien |
| Gremlins Unleashed (Europa) | CGB | 99,1 % muy bien | 99,0 % muy bien |
| The Grinch (Europa) | CGB | 100,0 % muy bien | 99,4 % muy bien |
| Gurander Musashi RV (Japan) | SGB | 99,8 % muy bien | 99,6 % muy bien |
| Gute Zeiten Schlechte Zeiten Quiz (Deutschland) | CGB | 99,8 % muy bien | 98,8 % muy bien |
| Hal Wrestling (USA) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Halloween Racer (Europa) | CGB | 79,3 % limitado | 63,5 % limitado |
| Hammerin' Harry - Ghost Building Company (Japan) | DMG | 99,7 % muy bien | 98,8 % muy bien |
| Hammerin' Harry - Ghost Building Company (USA) | DMG | 99,7 % muy bien | 98,7 % muy bien |
| Hamtaro - Ham-Hams Unite (Europa) | CGB | 99,9 % muy bien | 94,9 % bien |
| Harvest Moon (Deutschland) | CGB | 99,5 % muy bien | 99,5 % muy bien |
| Harvest Moon (Europa) | CGB | 99,5 % muy bien | 99,5 % muy bien |
| Harvest Moon 2 GBC (Deutschland) | CGB | 98,7 % muy bien | 97,0 % bien |
| Harvest Moon 2 GBC (Europa) | CGB | 98,7 % muy bien | 97,1 % bien |
| Harvest Moon GB (USA) | SGB | 99,6 % muy bien | 98,9 % muy bien |
| Hatris (USA) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Hayaosi Kuizu - The King of Quiz (Japan) | SGB | 100,1 % muy bien | 99,3 % muy bien |
| Head On (Japan) | DMG | 100,5 % muy bien | 100,5 % muy bien |
| Heavyweight Championship Boxing (USA) | DMG | 100,1 % muy bien | 99,8 % muy bien |
| Heiankyo Alien (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Heiankyo Alien (USA) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Hercules (USA) | SGB | 99,9 % muy bien | 96,4 % bien |
| Hercules - The Legendary Journeys (USA) | CGB | 97,6 % bien | 79,9 % limitado |
| Hercules Eikou (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Heroes of Might and Magic (Europa) | CGB | 94,5 % bien | 91,0 % jugable |
| Higashio Osamu Kanshuu Pro Yakyuu Stadium '91 (Japan) | DMG | 100,0 % muy bien | 95,9 % bien |
| Higashio Osamu Kanshuu Pro Yakyuu Stadium '92 (Japan) | DMG | 100,1 % muy bien | 95,0 % bien |
| High Stakes Gambling (USA) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Hinsyutu Eibunpo (Japan) | DMG | 101,4 % muy bien | 101,1 % muy bien |
| Hiryuu Gaiden (Japan) | DMG | 100,1 % muy bien | 99,3 % muy bien |
| Hit the Ice (USA/Europa) | DMG | 100,1 % muy bien | 95,8 % bien |
| Hitoride Dekirumon - Cooking Densetsu (Japan) | DMG | 100,1 % muy bien | 100,0 % muy bien |
| Hoi Hoi - Gameboy Ban (Japan) | DMG | 100,2 % muy bien | 100,1 % muy bien |
| Hokuto no Ken - Fist of the North Star (Japan) | DMG | 100,1 % muy bien | 100,0 % muy bien |
| Hollywood Pinball (Europa) | CGB | 98,3 % muy bien | 98,0 % muy bien |
| Holy Magic Century (Europa) | CGB | 100,1 % muy bien | 100,1 % muy bien |
| Home Alone (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Home Alone (USA) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Home Alone 2 (USA) [512-Byte-Kopierer-Header entfernt] | DMG | 100,1 % muy bien | 100,1 % muy bien |
| Hon Shougi (Japan) | SGB | 100,0 % muy bien | 99,5 % muy bien |
| Hong Kong (Japan) | DMG | 100,2 % muy bien | 100,2 % muy bien |
| Honmei Boy (Japan) | DMG | 102,2 % muy bien | 102,2 % muy bien |
| Hook (Europa) | DMG | 100,2 % muy bien | 98,3 % muy bien |
| Hook (Japan) | DMG | 100,2 % muy bien | 100,2 % muy bien |
| Hook (USA) | DMG | 100,2 % muy bien | 100,2 % muy bien |
| Hoshi no Kirby (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Hoshi no Kirby (Rev 1) (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Hoshi no Kirby 2 (SGB Enhanced) (Japan) | SGB | 100,0 % muy bien | 99,6 % muy bien |
| Houghton Mifflin Spell Checker and Calculator (USA) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Hudson Hawk (Japan) | DMG | 100,0 % muy bien | 99,5 % muy bien |
| Hudson Hawk (USA) | DMG | 100,0 % muy bien | 95,5 % bien |
| Hugo (Europa) | SGB | 101,5 % muy bien | 100,0 % muy bien |
| Hugo - Black Diamond Fever E M11 | CGB | 99,3 % muy bien | 96,1 % bien |
| Hugo - The Evil Mirror (Europa) | CGB | 99,5 % muy bien | 96,3 % bien |
| Hugo 2 (Deutschland) | DMG | 100,1 % muy bien | 99,7 % muy bien |
| Hugo 2.5 (Deutschland) | CGB | 86,2 % jugable | 81,2 % jugable |
| Humans, The (Europa) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Humans, The (USA) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Hunchback of Notre Dame, The - Topsy Turvy Games (USA) | SGB | 92,5 % bien | 80,9 % jugable |
| Hunt for Red October, The (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Hunt for Red October, The (USA) | DMG | 100,1 % muy bien | 98,6 % muy bien |
| Hype - The Time Quest (Europa) (M8) | CGB | 99,3 % muy bien | 93,8 % bien |
| Hyper Black Bass '95 (Japan) | DMG | 100,1 % muy bien | 99,8 % muy bien |
| Hyper Black Bass (Japan) | DMG | 100,1 % muy bien | 99,8 % muy bien |
| Hyper Dunk (USA) | DMG | 100,0 % muy bien | 95,0 % bien |
| Hyper Lode Runner (Welt) (Rev 1) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Ikari no Yousai (Japan) | DMG | 100,1 % muy bien | 100,0 % muy bien |
| Ikari no Yousai 2 (Japan) | DMG | 100,0 % muy bien | 99,8 % muy bien |
| In Your Face (USA) | DMG | 100,3 % muy bien | 99,9 % muy bien |
| Incredible Crash Dummies, The (USA) | DMG | 100,0 % muy bien | 99,7 % muy bien |
| Indiana Jones and the Last Crusade (Japan) | DMG | 100,0 % muy bien | 92,9 % bien |
| Indiana Jones and the Last Crusade (USA/Europa) | DMG | 100,0 % muy bien | 92,9 % bien |
| InfoGenius Systems - Personal Organizer with Phone Book (Europa) | DMG | 100,0 % muy bien | 99,6 % muy bien |
| Initial D Gaiden (Japan) | SGB | 100,0 % muy bien | 99,5 % muy bien |
| Inspector Gadget - Operation Madkactus (Europa) | CGB | 98,0 % muy bien | 80,0 % jugable |
| International Karate (Europa) | CGB | 68,0 % limitado | 69,6 % limitado |
| International Superstar Soccer '99 (USA) | CGB | 100,0 % muy bien | 84,2 % jugable |
| International Superstar Soccer (USA) | SGB | 100,0 % muy bien | 88,2 % jugable |
| International Superstar Soccer 2000 (Europa) | CGB | 82,9 % jugable | 71,0 % limitado |
| International Track & Field (Europa) | CGB | 99,2 % muy bien | 97,7 % bien |
| International Track & Field - Summer Games (Europa) | CGB | 101,5 % muy bien | 94,3 % bien |
| Iron League (Japan) | DMG | 100,0 % muy bien | 97,9 % bien |
| Ironman - X-O Manowar in Heavy Metal (USA) | SGB | 100,1 % muy bien | 99,5 % muy bien |
| Ishido (USA) | DMG | 100,0 % muy bien | 96,7 % bien |
| Ishidou (Japan) | DMG | 100,0 % muy bien | 98,0 % muy bien |
| Itchy & Scratchy - Miniature Golf Madness (USA) | DMG | 100,0 % muy bien | 97,4 % bien |
| Itsudemo Nyanto Wonderful (Japan) | SGB | 100,0 % muy bien | 100,0 % muy bien |
| J.Cup Soccer (Japan) | DMG | 100,2 % muy bien | 89,2 % jugable |
| J.League Big Wave Soccer (Japan) | SGB | 99,5 % muy bien | 93,2 % bien |
| J.League Fighting Soccer (Japan) | DMG | 100,4 % muy bien | 100,4 % muy bien |
| J.League Live '95 (Japan) | SGB | 100,0 % muy bien | 100,0 % muy bien |
| J.League Supporter Soccer (Japan) | SGB | 100,0 % muy bien | 99,8 % muy bien |
| J.League Winning Goal (Japan) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Jack Nicklaus Golf (Frankreich) | DMG | 100,2 % muy bien | 100,1 % muy bien |
| Jack Nicklaus Golf (USA) | DMG | 100,1 % muy bien | 100,1 % muy bien |
| James Bond 007 (SGB Enhanced) (USA/Europa) | SGB | 100,2 % muy bien | 100,2 % muy bien |
| Jankenman (Japan) | DMG | 100,0 % muy bien | 98,7 % muy bien |
| Janshirou (Japan) | DMG | 100,1 % muy bien | 100,1 % muy bien |
| Janshirou 2 (Japan) | DMG | 100,1 % muy bien | 100,1 % muy bien |
| Jantaku Boy (Japan) | DMG | 100,2 % muy bien | 96,9 % bien |
| Jay und Die Spielzeugdiebe (Deutschland) | CGB | 100,0 % muy bien | 98,4 % muy bien |
| Jeep Jamboree (USA) | DMG | 100,0 % muy bien | 97,4 % bien |
| Jelly Boy (USA) | DMG | 100,1 % muy bien | 99,9 % muy bien |
| Jeopardy! (USA) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Jeopardy! - Platinum Edition (SGB Enhanced) (USA) | SGB | 100,0 % muy bien | 100,0 % muy bien |
| Jeopardy! - Sports Edition (USA) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Jeopardy! - Teen Tournament (USA) | SGB | 100,0 % muy bien | 100,0 % muy bien |
| Jetsons, The (USA) | DMG | 100,0 % muy bien | 99,4 % muy bien |
| Jida Igeki (Japan) | DMG | 101,6 % muy bien | 101,6 % muy bien |
| Jikuu Senki Mu (Japan) | DMG | 100,1 % muy bien | 98,9 % muy bien |
| Jim Henson's Bear in the Big Blue House (Europa) | CGB | 59,9 % apenas jugable | 52,1 % apenas jugable |
| Jim Hensons Muppets (Europa) | CGB | 98,5 % muy bien | 94,2 % bien |
| Jimmy Connors Tennis (Japan) | DMG | 100,0 % muy bien | 98,0 % muy bien |
| Jimmy Connors Tennis (USA) | DMG | 100,0 % muy bien | 98,0 % muy bien |
| Jimmy White's Cueball (Europa) | CGB | 97,3 % bien | 96,7 % bien |
| Jinsei (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Jinsei Game (Japan) | SGB | 100,1 % muy bien | 99,9 % muy bien |
| Jissen Mahjong Kyoshitsu (Japan) | SGB | 101,5 % muy bien | 100,8 % muy bien |
| Joe & Mac (USA) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Joe & Mac - Caveman Ninja (Europa) | DMG | 100,2 % muy bien | 95,8 % bien |
| Jordan vs Bird - One-on-One (Japan) | DMG | 100,0 % muy bien | 92,3 % bien |
| Jordan vs Bird - One-on-One (USA) | DMG | 100,0 % muy bien | 92,3 % bien |
| Joshua & the Battle of Jericho (USA) (Unl) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Judge Dredd (Japan) | DMG | 100,0 % muy bien | 99,5 % muy bien |
| Judge Dredd (USA) | DMG | 100,0 % muy bien | 99,6 % muy bien |
| The Jungle Book - Mowglis Wild Adventure (Europa) | CGB | 91,7 % jugable | 82,9 % jugable |
| Jungle Book, The (USA) | DMG | 100,0 % muy bien | 99,7 % muy bien |
| Jungle Strike (Europa) | DMG | 100,2 % muy bien | 100,1 % muy bien |
| Jungle Strike (USA) | DMG | 100,2 % muy bien | 100,1 % muy bien |
| Jungle Wars (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Jurassic Boy 2 (Europa) | CGB | 100,1 % muy bien | 98,6 % muy bien |
| Jurassic Park (Europa) | DMG | 100,0 % muy bien | 99,6 % muy bien |
| Jurassic Park (USA) | DMG | 100,1 % muy bien | 88,5 % jugable |
| Jurassic Park - Lost World, The (USA) | SGB | 100,0 % muy bien | 99,6 % muy bien |
| Jurassic Park 2 - The Chaos Continues (USA/Europa) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Jurassic Park 3 (Unl) | DMG | 100,1 % muy bien | 97,7 % bien |
| Kachiu Mayoso Keiba Kizoku Ex '94 (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Kachiu Mayoso Keiba Kizoku Ex '95 (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Kaeptn Blaubaer - Die verrueckte Schatzsuche (Deutschland) | CGB | 98,2 % muy bien | 97,6 % bien |
| Kaeruno Tameni (Japan) | DMG | 100,2 % muy bien | 95,3 % bien |
| Kaguyahime (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Kaisen Game - Radarmission (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Kandume Monsters (Japan) | SGB | 87,0 % jugable | 80,7 % jugable |
| Kanjiro (Japan) | SGB | 96,5 % bien | 96,1 % bien |
| Kanyoku Kotowaza 210 (Japan) | DMG | 102,0 % muy bien | 101,6 % muy bien |
| Karamucho Ziken (Japan) | SGB | 97,9 % bien | 97,6 % bien |
| Kaseki Reborn (Japan) | SGB | 96,7 % bien | 96,3 % bien |
| Kaseki Sousei Reborn (Japan) (Rev 1) (SGB Enhanced) | SGB | 96,7 % bien | 96,3 % bien |
| Kattobi Road (Japan) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Kawa no Nushi Tsuri 3 (Japan) | SGB | 99,8 % muy bien | 88,7 % jugable |
| Keep the Balance (Europa) | CGB | 91,4 % jugable | 73,2 % limitado |
| Keiba Kizoku (Japan) | DMG | 100,0 % muy bien | 99,1 % muy bien |
| Keitai Keiba 8 Special (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Ken Griffey Jr. Presents Major League Baseball (USA) | SGB | 100,2 % muy bien | 90,8 % jugable |
| KendanAndTheGemOfEru | DMG | 100,0 % muy bien | 99,4 % muy bien |
| Kesamaru (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Kick Boxing, The (Japan) | DMG | 100,1 % muy bien | 86,2 % jugable |
| Kid Dracula (USA) | DMG | 100,0 % muy bien | 95,3 % bien |
| Kid Icarus - Of Myths and Monsters (USA/Europa) | DMG | 100,2 % muy bien | 99,0 % muy bien |
| Killer Instinct (USA) | SGB | 100,3 % muy bien | 86,6 % jugable |
| King James Bible (USA) (Unl) | DMG | 100,3 % muy bien | 100,3 % muy bien |
| King of Fighters '95, The (SGB Enhanced) (Europa) | SGB | 100,1 % muy bien | 99,1 % muy bien |
| King of Fighters '95, The (USA) | SGB | 100,1 % muy bien | 99,5 % muy bien |
| King of Fighters 98, The (Unl) | SGB | 100,5 % muy bien | 95,4 % bien |
| King of Fighters, The - Heat of Battle (SGB Enhanced) (Europa) | SGB | 100,2 % muy bien | 99,2 % muy bien |
| King of the Zoo (Japan) | DMG | 100,1 % muy bien | 99,9 % muy bien |
| Kingdom Crusade (USA) | DMG | 100,5 % muy bien | 99,2 % muy bien |
| Kingyo Chuuihou! 2 (Japan) | DMG | 100,0 % muy bien | 99,8 % muy bien |
| Kinin Koumaroku Oni (Japan) (Rev 1) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Kinnikuman DM (Japan) | DMG | 100,1 % muy bien | 100,1 % muy bien |
| Kira Kira Kids (Japan) | SGB | 100,0 % muy bien | 100,0 % muy bien |
| Kirby - Tilt n Tumble (USA) | CGB | 99,3 % muy bien | 85,6 % jugable |
| Kirby no Block Ball (SGB Enhanced) (Japan) | SGB | 100,0 % muy bien | 99,8 % muy bien |
| Kirby no Pinball (Japan) | DMG | 102,1 % muy bien | 102,1 % muy bien |
| Kirby's Block Ball (USA) | SGB | 99,4 % muy bien | 99,2 % muy bien |
| Kirby's Dream Land (USA/Europa) | DMG | 100,0 % muy bien | 99,0 % muy bien |
| Kirby's Dream Land 2 (USA) | SGB | 100,0 % muy bien | 99,6 % muy bien |
| Kirby's Pinball Land (USA) | DMG | 103,1 % muy bien | 103,1 % muy bien |
| Kirby's Star Stacker (USA) | SGB | 100,0 % muy bien | 100,0 % muy bien |
| Kirikou (Europa) | CGB | 99,5 % muy bien | 99,3 % muy bien |
| Kitarou (Japan) | SGB | 100,0 % muy bien | 99,8 % muy bien |
| Kitchin Panic (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Kiteretu Zyuraki (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Klax (Japan) | DMG | 100,1 % muy bien | 100,1 % muy bien |
| Klax (USA) | DMG | 100,1 % muy bien | 100,0 % muy bien |
| Klustar (Europa) | CGB | 100,1 % muy bien | 100,1 % muy bien |
| Knight Quest (Japan) | DMG | 100,3 % muy bien | 100,2 % muy bien |
| Knight Quest (USA) | DMG | 100,3 % muy bien | 100,2 % muy bien |
| Koi Wa Kakehiki (Japan) | DMG | 100,2 % muy bien | 100,2 % muy bien |
| Kokiatsu Boy (Japan) | SGB | 100,1 % muy bien | 99,3 % muy bien |
| Konami Basketball (Japan) | DMG | 100,0 % muy bien | 95,1 % bien |
| Konami Collection 1 (Japan) | SGB | 100,3 % muy bien | 99,4 % muy bien |
| Konami Collection 2 (Japan) | SGB | 100,1 % muy bien | 97,0 % bien |
| Konami Collection 3 (Japan) | SGB | 100,0 % muy bien | 99,8 % muy bien |
| Konami Collection 4 (Japan) | SGB | 100,1 % muy bien | 99,4 % muy bien |
| Konami GB Collection Vol.1 (Europa) | CGB | 100,0 % muy bien | 99,4 % muy bien |
| Konami GB Collection Vol.2 (Europa) | CGB | 99,9 % muy bien | 98,9 % muy bien |
| Konami GB Collection Vol.3 (Europa) | CGB | 72,7 % limitado | 70,3 % limitado |
| Konami GB Collection Vol.4 (Europa) | CGB | 99,8 % muy bien | 99,0 % muy bien |
| Konami Golf (Europa) | DMG | 101,5 % muy bien | 99,3 % muy bien |
| Konami Golf (Japan) | DMG | 101,5 % muy bien | 98,9 % muy bien |
| Konami Ice Hockey (Japan) | DMG | 100,0 % muy bien | 98,9 % muy bien |
| Konami Sports (Japan) | DMG | 100,0 % muy bien | 98,8 % muy bien |
| Konami Winter Games (Europa) | CGB | 94,2 % bien | 92,7 % bien |
| Konchuu Hakase (Japan) | SGB | 100,0 % muy bien | 98,2 % muy bien |
| Konchuu Hakase (Rev 1) (SGB Enhanced) (Japan) | SGB | 100,0 % muy bien | 98,2 % muy bien |
| Korodice (Japan) | DMG | 100,0 % muy bien | 99,3 % muy bien |
| Koukou Nyuushi Deru Jun - Kanji Mondai no Seifuku (Japan) | DMG | 102,2 % muy bien | 101,0 % muy bien |
| Koukou Nyuushi Rika - Anki Point 250 (Japan) | DMG | 101,4 % muy bien | 101,0 % muy bien |
| Krusty World (Japan) | DMG | 100,0 % muy bien | 99,8 % muy bien |
| Kumano Putaru (Japan) | SGB | 100,1 % muy bien | 100,0 % muy bien |
| Kung-Fu Master (USA) | DMG | 100,1 % muy bien | 100,0 % muy bien |
| Kwirk (USA/Europa) | DMG | 100,1 % muy bien | 97,4 % bien |
| Kyorochan Land (Japan) | DMG | 100,0 % muy bien | 99,7 % muy bien |
| Kyoudai Jingi (Japan) | DMG | 100,0 % muy bien | 99,6 % muy bien |
| La Sa Ma Chuan Qi - Story of Lasama (Unlicensed) [Fixed] | DMG | no jugable | no jugable |
| La Sa Ma Chuan Qi - Story of Lasama (Unlicensed) [Raw Dump] | DMG | 0,0 % no jugable | 0,0 % no jugable |
| la sa ma chuan qi - story of lasama (unlicensed) [raw dump] [trimmed] | DMG | 0,0 % no jugable | 0,0 % no jugable |
| Lamborghini American Challenge (USA) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Land Before Time, The (Europa) | CGB | 100,0 % muy bien | 89,6 % jugable |
| Last Action Hero (USA) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Laura (Europa) (En/Fr/De/Es/It/Nl/Sv/Da) | CGB | 99,5 % muy bien | 98,1 % muy bien |
| Laura (Europa) (M8) | CGB | 99,5 % muy bien | 98,1 % muy bien |
| Lawnmower Man, The (USA) | DMG | 90,9 % jugable | 86,6 % jugable |
| Lazlos' Leap (USA) | DMG | 100,1 % muy bien | 100,1 % muy bien |
| Le Mans 24 Hours (Europa) | CGB | 68,4 % limitado | 60,3 % limitado |
| Le Roi Lion - La Formidable Aventure de Simba (Frankreich, Rev, 1) | CGB | 99,2 % muy bien | 83,8 % jugable |
| Legend (Japan) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Legend of Prince Valiant, The (Europa) | DMG | 100,5 % muy bien | 98,4 % muy bien |
| Legend of the River King (Deutschland) | CGB | 98,8 % muy bien | 98,0 % muy bien |
| Legend of the River King 2 (Europa) | CGB | 98,8 % muy bien | 95,9 % bien |
| Legend of the River King GB (Europa) | CGB | 98,8 % muy bien | 98,0 % muy bien |
| Legend of the River King GB (SGB Enhanced) (A) | SGB | 99,8 % muy bien | 99,0 % muy bien |
| Legend of the River King GB (USA) | SGB | 99,8 % muy bien | 99,0 % muy bien |
| The Legend of Zelda - Links Awakening DX (Deutschland) | CGB | 101,0 % muy bien | 100,7 % muy bien |
| The Legend of Zelda - Links Awakening DX (Frankreich) | CGB | 101,0 % muy bien | 100,7 % muy bien |
| The Legend of Zelda - Links Awakening DX (Rev, 1, Deutschland) | CGB | 101,0 % muy bien | 100,7 % muy bien |
| The Legend of Zelda - Links Awakening DX (Rev, 1, Frankreich) | CGB | 101,0 % muy bien | 100,7 % muy bien |
| The Legend of Zelda - Oracle of Ages (Europa) | CGB | 99,3 % muy bien | 98,9 % muy bien |
| The Legend of Zelda - Oracle of Seasons (Europa) | CGB | 99,5 % muy bien | 93,8 % bien |
| Legend of Zelda, The - Link's Awakening (C) | DMG | 100,2 % muy bien | 100,2 % muy bien |
| Legend of Zelda, The - Link's Awakening (Deutschland) | DMG | 100,2 % muy bien | 100,2 % muy bien |
| Legend of Zelda, The - Link's Awakening (Frankreich) | DMG | 100,2 % muy bien | 100,2 % muy bien |
| Legend of Zelda, The - Link's Awakening (Rev 1) (USA/Europa) | DMG | 100,2 % muy bien | 100,2 % muy bien |
| Legend of Zelda, The - Link's Awakening (Rev 2) (USA/Europa) | DMG | 100,2 % muy bien | 100,2 % muy bien |
| Legend of Zelda, The - Link's Awakening (USA/Europa) | DMG | 100,2 % muy bien | 100,2 % muy bien |
| LEGO Alpha Team (Europa) | CGB | 100,0 % muy bien | 100,0 % muy bien |
| LEGO Island 2 - The Brickster's Revenge (Europa) | CGB | 99,9 % muy bien | 86,9 % jugable |
| LEGO Racers Europe EnFrDeEsItNlPtSvNoDa | CGB | 95,0 % bien | 93,8 % bien |
| LEGO Stunt Rally (Europa) | CGB | 89,1 % jugable | 79,1 % limitado |
| Lemmings (Europa) | DMG | 100,0 % muy bien | 96,5 % bien |
| Lemmings (Japan) | DMG | 100,0 % muy bien | 96,5 % bien |
| Lemmings (Rev 1) (Europa) | DMG | 100,0 % muy bien | 96,5 % bien |
| Lemmings (USA) | DMG | 100,0 % muy bien | 96,5 % bien |
| Lemmings 2 - The Tribes (USA) | DMG | 100,1 % muy bien | 97,5 % bien |
| Les aventures de Buzz lEclair (Frankreich) | CGB | 97,1 % bien | 97,7 % bien |
| Les Aventures De TinTin - Le Temple du Soleil (Europa) | CGB | 99,9 % muy bien | 97,1 % bien |
| Les Aventures De TinTin - Le Temple du Soleil (Europa) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Les Razmoket - 100 Angelica (Frankreich) | CGB | 99,2 % muy bien | 98,9 % muy bien |
| Les Razmoket - Voyages dans le Temps (Frankreich) | CGB | 99,3 % muy bien | 82,1 % jugable |
| Les Razmoket a Paris - Le Film (Frankreich) | CGB | 96,1 % bien | 95,1 % bien |
| Les Roi Lion - Les Adventures de Simba (Frankreich) | CGB | 99,2 % muy bien | 83,8 % jugable |
| Les Visiteurs (Frankreich) | CGB | 99,6 % muy bien | 98,2 % muy bien |
| Lethal Weapon (USA) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Lingo (Europa) | DMG | 100,1 % muy bien | 97,1 % bien |
| Lion King, The (Europa) | DMG | 100,0 % muy bien | 86,6 % jugable |
| Lion King, The (USA) | DMG | 100,0 % muy bien | 86,1 % jugable |
| Lion King, The (Welt) (Disney Classic Games) | DMG | 100,0 % muy bien | 86,1 % jugable |
| Litti's Summer Sports (Deutschland) | DMG | 100,0 % muy bien | 89,2 % jugable |
| Little Indian in Big City (USA) | SGB | 100,0 % muy bien | 97,6 % bien |
| Little Master (Japan) | DMG | 100,8 % muy bien | 100,7 % muy bien |
| Little Master 2 (Japan) | DMG | 99,8 % muy bien | 97,1 % bien |
| Little Mermaid II, The - Pinball Frenzy (Europa) | CGB | 98,6 % muy bien | 95,3 % bien |
| Little Mermaid, The (Europa) | DMG | 100,0 % muy bien | 99,0 % muy bien |
| Little Mermaid, The (USA) | DMG | 100,0 % muy bien | 99,0 % muy bien |
| LNF Stars 2001 (Frankreich) | CGB | 99,9 % muy bien | 99,8 % muy bien |
| Lock n' Chase ~ Lock 'n' Chase (Welt) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Logical (USA) (THQ) | CGB | 94,0 % bien | 73,6 % limitado |
| Lolo no Daibouken (Japan) | DMG | 100,8 % muy bien | 100,7 % muy bien |
| Looney Tunes (GB Compatible) (Europa) | CGB | 100,0 % muy bien | 100,0 % muy bien |
| Looney Tunes (Japan) | DMG | 100,0 % muy bien | 99,2 % muy bien |
| Looney Tunes (USA) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Looney Tunes Collector - Martian Alert (Europa) | CGB | 99,5 % muy bien | 96,9 % bien |
| Looney Tunes Collector - Martian Revenge (Europa) | CGB | 89,8 % jugable | 88,3 % jugable |
| Looney Tunes Racing (Europa) | CGB | 1717,5 % muy bien | 99,9 % muy bien |
| Loopz (USA) | DMG | 100,0 % muy bien | 99,4 % muy bien |
| Lucky Luke (Europa) | CGB | 99,9 % muy bien | 99,0 % muy bien |
| Lucky Luke (Europa) | DMG | 100,0 % muy bien | 99,8 % muy bien |
| Lucky Luke - Desperado Train (Europa) | CGB | 94,9 % bien | 90,8 % jugable |
| Lucky Monkey (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Lucle (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Lufia - The Legend Returns (Europa) | CGB | 98,3 % muy bien | 93,6 % bien |
| Lunar Lander (Japan) | DMG | 100,1 % muy bien | 94,0 % bien |
| M&M's Minis Madness (Europa) | CGB | 99,6 % muy bien | 99,0 % muy bien |
| Mach Go Go Go (Japan) | SGB | 99,9 % muy bien | 99,6 % muy bien |
| Madden '95 (USA/Europa) | SGB | 98,6 % muy bien | 95,0 % bien |
| Madden '96 (USA) | SGB | 99,9 % muy bien | 99,8 % muy bien |
| Madden '97 (USA) | SGB | 99,9 % muy bien | 99,7 % muy bien |
| Magic Ball (Unl) | DMG | 100,1 % muy bien | 100,0 % muy bien |
| Magic Maze (Sachen) | DMG | 100,0 % muy bien | 99,1 % muy bien |
| Magical Drop (Europa) | CGB | 67,8 % limitado | 57,4 % apenas jugable |
| Magical Talulutokun - Raiba Zone Panic (Japan) | DMG | 100,1 % muy bien | 100,0 % muy bien |
| Magical Tetris Challenge (Europa) | CGB | 100,0 % muy bien | 99,4 % muy bien |
| Magical Tetris Challenge (Rev 1) (Europa) | CGB | 100,0 % muy bien | 99,4 % muy bien |
| Magical Tower (Sachen 4-in-1 Vol. 5) (Unl) | DMG | 100,0 % muy bien | 99,2 % muy bien |
| Magnetic Soccer (USA) | DMG | 100,1 % muy bien | 92,9 % bien |
| Mahou Kishi Rayearth (Japan) | SGB | 99,9 % muy bien | 98,6 % muy bien |
| Mahou Kishi Rayearth 2nd - The Missing Colors (Japan) | SGB | 100,0 % muy bien | 97,5 % bien |
| Mahoujin Guru Guru (Japan) | SGB | 99,9 % muy bien | 98,2 % muy bien |
| Makai Toushi Sa-Ga (Rev 1) (Japan) | DMG | 100,0 % muy bien | 97,2 % bien |
| Makai Toushi Sa-Ga (Welt) (Ja) (Rev 1) (Collection of SaGa) | DMG | 100,0 % muy bien | 97,2 % bien |
| Makai Toushi SaGa (Japan) | DMG | 100,0 % muy bien | 94,8 % bien |
| Makai-Mura Gaiden (Japan) | DMG | 100,0 % muy bien | 99,5 % muy bien |
| Malibu Beach Volleyball (USA) | DMG | 100,1 % muy bien | 100,0 % muy bien |
| Mani 4 in 1 - Bubble Bobble + Elevator Action + Chase H.Q. + Sagaia (C) | DMG | 100,0 % muy bien | 99,5 % muy bien |
| Mani 4 in 1 - Genki Bakuhatsu Gambaruger + Zettai Muteki Raijin-Oh + Zoids Densetsu + Miracle Adventure of Esparks - Ushinawareta Seiseki Perivron (C) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Mani 4 in 1 - R-Type II + Saigo no Nindou + Ganso!! Yancha Maru + Shisenshou - Match-Mania (C) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Mani 4 in 1 - Takahashi Meijin no Bouken-jima II + GB Genjin + Bomber Boy + Milon no Meikyuu Kumikyoku (C) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Mani 4 in 1 - Tetris + Alleyway + Yakuman + Tennis (C) | SGB | 99,5 % muy bien | 99,2 % muy bien |
| Mani 4-in-1 (Unl) | SGB | 99,5 % muy bien | 99,2 % muy bien |
| Marble Madness (USA) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Mario & Yoshi (Europa) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Mario Golf (Europa) | CGB | 93,8 % bien | 92,5 % bien |
| Mario Tennis (Europa) | CGB | 99,4 % muy bien | 97,5 % bien |
| Mario's Picross (Japan) | SGB | 99,9 % muy bien | 99,8 % muy bien |
| Mario's Picross (USA/Europa) | SGB | 99,9 % muy bien | 99,7 % muy bien |
| Mario's Picross 2 (Japan) | SGB | 100,1 % muy bien | 98,9 % muy bien |
| Marmalade Boy (Japan) | SGB | 99,1 % muy bien | 98,5 % muy bien |
| Maru's Mission (USA) | DMG | 100,1 % muy bien | 100,0 % muy bien |
| Masakari Densetsu Kintarou ACG (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Masakari Densetsu Kintarou RPG Hen (Japan) | SGB | 100,0 % muy bien | 99,3 % muy bien |
| Mask of Zorro, The (Europa) | CGB | 99,8 % muy bien | 99,6 % muy bien |
| Maskrider SD (Japan) | DMG | 100,6 % muy bien | 98,2 % muy bien |
| Master Karateka (Japan) | DMG | 100,1 % muy bien | 100,0 % muy bien |
| Matthias Sammer Soccer (Deutschland) | SGB | 99,5 % muy bien | 92,9 % bien |
| Maus, Die (Europa) | CGB | 99,9 % muy bien | 80,3 % jugable |
| Maus, Die (Europa) | DMG | 100,1 % muy bien | 88,2 % jugable |
| Max (Europa) | DMG | 100,0 % muy bien | 99,4 % muy bien |
| Maya the Bee & Her Friends (Europa) | CGB | 100,0 % muy bien | 99,0 % muy bien |
| Maya the Bee - Garden Adventures (Europa) | CGB | 99,9 % muy bien | 81,6 % jugable |
| Mazekko Monster (Japan) | SGB | 100,8 % muy bien | 99,2 % muy bien |
| Mazekko Monster 2 (Japan) | SGB | 99,8 % muy bien | 97,4 % bien |
| McDonaldland (USA) | DMG | 100,0 % muy bien | 98,4 % muy bien |
| Medarot - Kabuto Version (Rev 1) (SGB Enhanced) (Japan) | SGB | 100,0 % muy bien | 99,9 % muy bien |
| Medarot - Kuwagata Version (Rev 1) (SGB Enhanced) (Japan) | SGB | 100,0 % muy bien | 99,9 % muy bien |
| Medarot Kabuto (Japan) | SGB | 100,0 % muy bien | 99,9 % muy bien |
| Medarot Kuwagata (Japan) | SGB | 100,0 % muy bien | 99,9 % muy bien |
| Mega Man - Dr. Wily's Revenge (Europa) | DMG | 100,0 % muy bien | 99,8 % muy bien |
| Mega Man - Dr. Wily's Revenge (USA) | DMG | 100,0 % muy bien | 99,8 % muy bien |
| Mega Man II (Europa) | DMG | 100,1 % muy bien | 99,9 % muy bien |
| Mega Man II (USA) | DMG | 100,1 % muy bien | 100,0 % muy bien |
| Mega Man III (Europa) | DMG | 100,1 % muy bien | 94,6 % bien |
| Mega Man III (USA) | DMG | 100,1 % muy bien | 94,6 % bien |
| Mega Man IV (Europa) | DMG | 100,0 % muy bien | 98,0 % muy bien |
| Mega Man IV (USA) | DMG | 100,0 % muy bien | 98,0 % muy bien |
| Mega Man V (Europa) | SGB | 100,0 % muy bien | 96,0 % bien |
| Mega Man V (USA) | SGB | 100,0 % muy bien | 96,0 % bien |
| Megalit (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Megalit (USA) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| MegaMemory V1.0 by Interact (Europa) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Megami Tensei Gaiden - Last Bible (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Megami Tensei Gaiden - Last Bible II (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Meitantei Conan (Japan) | SGB | 100,0 % muy bien | 95,0 % bien |
| Meitantei Conan 2 (Japan) | SGB | 100,1 % muy bien | 100,0 % muy bien |
| Men In Black 2 - The Series (Europa) | CGB | 98,4 % muy bien | 96,9 % bien |
| Meng Huan Zhi Xing (Phantasy Star) (Unl) | DMG | 100,0 % muy bien | 98,6 % muy bien |
| Mercenary Force (USA/Europa) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Merlin (Europa) | CGB | 99,0 % muy bien | 84,0 % jugable |
| Metal Gear Solid (Europa) | CGB | 97,9 % bien | 86,5 % jugable |
| Metal Jack (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Metal Masters (USA) | DMG | 100,0 % muy bien | 82,5 % jugable |
| Metroid II - Return of Samus (Welt) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Mi Tu De Lu (Puzzle Path) (Unl) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Mickey Mouse (Europa) | DMG | 101,6 % muy bien | 100,8 % muy bien |
| Mickey Mouse (Japan) | DMG | 100,1 % muy bien | 98,6 % muy bien |
| Mickey Mouse - Magic Wand (USA) | SGB | 100,9 % muy bien | 100,2 % muy bien |
| Mickey Mouse - Tokyo Disneyland (Japan) | SGB | 100,0 % muy bien | 92,8 % bien |
| Mickey Mouse II (Japan) | DMG | 101,6 % muy bien | 100,8 % muy bien |
| Mickey Mouse IV (Japan) | DMG | 100,2 % muy bien | 99,4 % muy bien |
| Mickey Mouse V (Japan) | DMG | 100,8 % muy bien | 100,5 % muy bien |
| Mickey Mouse V (Japan) (Rev 1) | DMG | 100,9 % muy bien | 100,4 % muy bien |
| Mickey's Dangerous Chase (Europa) | DMG | 100,2 % muy bien | 99,0 % muy bien |
| Mickey's Dangerous Chase (Japan) | DMG | 100,2 % muy bien | 99,0 % muy bien |
| Mickey's Dangerous Chase (USA) | DMG | 100,2 % muy bien | 99,0 % muy bien |
| Mickey's Ultimate Challenge (USA) | DMG | 100,0 % muy bien | 99,6 % muy bien |
| Mickeys Racing Adventure USA Europe EnFrDeEsIt | CGB | 99,6 % muy bien | 90,4 % jugable |
| Micro Machines (Europa) | DMG | 100,0 % muy bien | 97,5 % bien |
| Micro Machines 2 (USA) | DMG | 100,0 % muy bien | 87,8 % jugable |
| Micro Maniacs (Europa) | CGB | 99,9 % muy bien | 99,3 % muy bien |
| Microsoft Entertainment Pack (Europa) | CGB | 74,9 % limitado | 77,8 % limitado |
| Microsoft Pinball Arcade (Europa) | CGB | 83,6 % jugable | 84,3 % jugable |
| Microsoft Puzzle Collection (Europa) | CGB | 99,6 % muy bien | 97,5 % bien |
| Midori no Makibaoo (Japan) | SGB | 100,1 % muy bien | 100,0 % muy bien |
| Mighty Morphin Power Rangers (USA) | SGB | 100,0 % muy bien | 99,9 % muy bien |
| Mighty Morphin Power Rangers - The Movie (USA) | SGB | 99,7 % muy bien | 98,7 % muy bien |
| Migrain (Japan) | DMG | 100,0 % muy bien | 99,5 % muy bien |
| Mikeneko Holmes (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Millipede - Centipede (USA/Europa) | SGB | 100,0 % muy bien | 100,0 % muy bien |
| Milon no Meikyuu Kumikyoku (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Milon's Secret Castle (USA) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Miner 2049er (USA) | DMG | 100,5 % muy bien | 99,3 % muy bien |
| Minesweeper (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Mini 4 Boy (Japan) [512-Byte-Kopierer-Header entfernt] | DMG | 99,9 % muy bien | 97,9 % bien |
| Mini 4 Boy II - Final Evolution (Japan) | SGB | 99,9 % muy bien | 99,4 % muy bien |
| Mini Putt (Japan) | DMG | 100,3 % muy bien | 97,9 % bien |
| Minolta Camera Test Cart 2420 (USA) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Miracle Adventure of Esparks (Japan) | DMG | 100,1 % muy bien | 99,5 % muy bien |
| Missile Command (Europa) | CGB | 88,5 % jugable | 90,7 % jugable |
| Missile Command (USA) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Mission Impossible (Europa) | CGB | 99,8 % muy bien | 97,6 % bien |
| MMs Minis Madness (Deutschland) | CGB | 99,6 % muy bien | 99,0 % muy bien |
| Mobile Police Patlabor (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Mogu Mogu Gombo (Japan) | SGB | 100,0 % muy bien | 99,9 % muy bien |
| Mogu Mogu Q (Japan) | SGB | 99,3 % muy bien | 98,9 % muy bien |
| Mogura De Pon! (Japan) | DMG | 100,1 % muy bien | 100,1 % muy bien |
| Moguranya (Japan) | SGB | 99,5 % muy bien | 98,7 % muy bien |
| Mole Mania (USA) | SGB | 99,5 % muy bien | 98,7 % muy bien |
| Momotarou Collection (Japan) | SGB | 99,9 % muy bien | 95,8 % bien |
| Momotarou Collection 2 (SGB Enhanced) (Japan) | SGB | 99,8 % muy bien | 99,5 % muy bien |
| Momotarou Dengeki (Japan) | DMG | 100,0 % muy bien | 97,6 % bien |
| Momotarou Dengeki 2 (Japan) | SGB | 99,8 % muy bien | 97,3 % bien |
| Momotarou Densetsu Gaiden (Japan) | DMG | 100,0 % muy bien | 97,0 % bien |
| Momotetsu Jr. (Japan) | SGB | 100,0 % muy bien | 100,0 % muy bien |
| Monde Perdu, Le - Jurassic Park (Frankreich) (SGB Enhanced) | SGB | 100,0 % muy bien | 96,3 % bien |
| Monkey Puncher (Europa) | CGB | 99,9 % muy bien | 99,2 % muy bien |
| Monopoly (Europa) | DMG | 100,1 % muy bien | 100,0 % muy bien |
| Monopoly (Japan) | DMG | 100,1 % muy bien | 100,0 % muy bien |
| Monopoly (USA) | DMG | 100,1 % muy bien | 100,0 % muy bien |
| Monster Maker (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Monster Maker - Barcode Saga (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Monster Maker 2 (Japan) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Monster Max (USA) | DMG | 100,0 % muy bien | 99,7 % muy bien |
| Monster Race (SGB Enhanced) (Japan) | SGB | 100,0 % muy bien | 97,7 % bien |
| Monster Race Other (Japan) | SGB | 100,0 % muy bien | 96,3 % bien |
| Monster Truck (Japan) | DMG | 100,0 % muy bien | 99,8 % muy bien |
| Monster Truck Wars (USA) | DMG | 100,5 % muy bien | 100,1 % muy bien |
| Monsters, Inc. (En/Es/Nl) (Europa) | CGB | 99,4 % muy bien | 89,5 % jugable |
| Monsters, Inc. (En/Fr/It) (Europa) | CGB | 99,4 % muy bien | 89,5 % jugable |
| Monsters, Inc. (Rev 1) (Europa) | CGB | 99,4 % muy bien | 89,4 % jugable |
| Montezuma's Return (Europa) | DMG | 100,1 % muy bien | 99,1 % muy bien |
| Montezumas Return (Europa) | CGB | 96,8 % bien | 96,1 % bien |
| Moomin's Tale (USA) | CGB | 99,0 % muy bien | 98,5 % muy bien |
| Moorhuhn 2 - Die Jagd geht weiter (Deutschland) | CGB | 97,5 % bien | 86,2 % jugable |
| Moorhuhn 3 - ...Es Gibt Huhn! (Europa) | CGB | 99,0 % muy bien | 84,8 % jugable |
| Mortal Kombat & Mortal Kombat II (USA/Europa) | DMG | 100,0 % muy bien | 92,8 % bien |
| Mortal Kombat (Japan) | DMG | 100,0 % muy bien | 89,6 % jugable |
| Mortal Kombat (USA) | DMG | 100,0 % muy bien | 85,2 % jugable |
| Mortal Kombat 3 (Europa) | DMG | 100,2 % muy bien | 91,8 % jugable |
| Mortal Kombat 3 (USA) | DMG | 100,2 % muy bien | 91,3 % jugable |
| Mortal Kombat 4 (Deutschland) | CGB | 100,1 % muy bien | 92,0 % bien |
| Mortal Kombat 4 (USA/Europa) | CGB | 100,1 % muy bien | 92,4 % bien |
| Mortal Kombat I & II (Japan) | DMG | 100,0 % muy bien | 92,8 % bien |
| Mortal Kombat II (Japan) | DMG | 100,1 % muy bien | 98,6 % muy bien |
| Mortal Kombat II (USA) | DMG | 100,1 % muy bien | 98,6 % muy bien |
| Motocross Maniacs (Europa) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Motocross Maniacs (Japan) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Motocross Maniacs (Rev 1) (Europa) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Motocross Maniacs (USA) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Mousetrap Hotel (USA) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Mr Nutz (Europa) | CGB | 97,6 % bien | 94,1 % bien |
| Mr Nutz (USA) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Mr. Do! (Europa) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Mr. Do! (USA) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Mr. Driller (Europa) | CGB | 89,9 % jugable | 86,5 % jugable |
| Mr. Gono no Baken Tekichu Jyutsu (Japan) | DMG | 101,7 % muy bien | 101,7 % muy bien |
| Ms. Pac-Man (Europa) | DMG | 100,3 % muy bien | 97,6 % bien |
| Ms. Pac-Man (USA) | DMG | 100,3 % muy bien | 97,6 % bien |
| Ms. Pac-Man - Special Colour Edition (GB Compatible) (Europa) | CGB | 97,9 % bien | 96,0 % bien |
| Muhammad Ali's Boxing (USA) | DMG | 100,0 % muy bien | 85,5 % jugable |
| Mulan (USA) (SGB Enhanced) | SGB | 100,0 % muy bien | 92,5 % bien |
| Mummy Returns, The (Europa) | CGB | 100,0 % muy bien | 99,2 % muy bien |
| Mummy, The (Europa) | CGB | 99,1 % muy bien | 97,3 % bien |
| The Muppets (Europa) | CGB | 98,1 % muy bien | 95,0 % bien |
| Musashi Road (Japan) | DMG | 100,0 % muy bien | 97,6 % bien |
| Mysterium (Japan) | DMG | 102,3 % muy bien | 100,7 % muy bien |
| Mysterium (USA) | DMG | 102,2 % muy bien | 100,8 % muy bien |
| Mystic Quest (Deutschland) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Mystic Quest (Europa) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Mystic Quest (Frankreich) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Mystic Quest (Welt) (Collection of Mana) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Mystic Quest (Welt) (De) (Collection of Mana) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Mystic Quest (Welt) (Fr) (Collection of Mana) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Mystical Ninja (USA) | SGB | 100,0 % muy bien | 99,4 % muy bien |
| Mystical Ninja Starring Goemon (SGB Enhanced) (Europa) | SGB | 100,0 % muy bien | 99,4 % muy bien |
| Nada Asatarou no Powerful Mahjong - Tsugi no Itte 100 Dai (Japan) | DMG | 101,7 % muy bien | 101,6 % muy bien |
| Nail'N Scale (USA) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Namco Classics (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Namco Gallery Vol.1 (Japan) | SGB | 100,0 % muy bien | 96,5 % bien |
| Namco Gallery Vol.2 (Japan) | SGB | 100,5 % muy bien | 99,9 % muy bien |
| Namco Gallery Vol.3 (Japan) | SGB | 100,0 % muy bien | 99,9 % muy bien |
| NanoLoop Music Generator (Europa) | DMG | 100,0 % muy bien | 98,6 % muy bien |
| Nanonote (Japan) | DMG | 101,8 % muy bien | 101,8 % muy bien |
| Nations, The - Land of Legends (Europa) | CGB | 75,0 % limitado | 66,4 % limitado |
| Navy Blue (Japan) | DMG | 102,0 % muy bien | 98,7 % muy bien |
| Navy Blue 90 (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Navy Blue 98 (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Navy Seals (USA) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| NBA All Star Challenge (USA) | DMG | 100,1 % muy bien | 96,0 % bien |
| NBA All Star Challenge 2 (Japan) | DMG | 100,0 % muy bien | 94,4 % bien |
| NBA All Star Challenge 2 (USA) | DMG | 100,0 % muy bien | 94,4 % bien |
| NBA In The Zone 2000 (Europa) | CGB | 99,6 % muy bien | 85,9 % jugable |
| NBA Jam (USA) | DMG | 100,1 % muy bien | 99,1 % muy bien |
| NBA Jam - Tournament Edition (Japan) | DMG | 100,1 % muy bien | 91,4 % jugable |
| NBA Jam - Tournament Edition (USA/Europa) | DMG | 100,1 % muy bien | 91,5 % jugable |
| NBA Live 96 (USA) | SGB | 100,0 % muy bien | 99,3 % muy bien |
| NBA Pro '99 (Europa) | CGB | 99,4 % muy bien | 84,4 % jugable |
| Nectaris GB (SGB Enhanced) (Japan) | SGB | 100,0 % muy bien | 100,0 % muy bien |
| Nekketsu Kouha Kunio-Kun - Bangai Rantou-Hen (Japan) | DMG | 100,1 % muy bien | 100,0 % muy bien |
| Nekojara (Japan) | DMG | 100,1 % muy bien | 100,1 % muy bien |
| Nemesis (Europa) | DMG | 100,3 % muy bien | 98,6 % muy bien |
| Nemesis (Japan) | DMG | 100,3 % muy bien | 98,7 % muy bien |
| Nemesis II (Japan) | DMG | 100,0 % muy bien | 99,8 % muy bien |
| Nemesis II - The Return of the Hero (Europa) | DMG | 100,0 % muy bien | 99,3 % muy bien |
| Net de Get - Minigame @ 100 (Japan) | CGB | 99,6 % muy bien | 97,4 % bien |
| Nettou Garou 2 (Japan) | SGB | 100,3 % muy bien | 90,9 % jugable |
| Nettou King of Fighters '95 (Japan) | SGB | 100,0 % muy bien | 99,0 % muy bien |
| Nettou King of Fighters '96 (Japan) | SGB | 100,2 % muy bien | 99,2 % muy bien |
| Nettou Samurai Spirits (Japan) | SGB | 101,9 % muy bien | 101,8 % muy bien |
| Nettou Samurai Spirits (Rev 1) (SGB Enhanced) (Japan) | SGB | 101,9 % muy bien | 101,8 % muy bien |
| Nettou Toushinden (Rev 1) (SGB Enhanced) (Japan) | SGB | 99,9 % muy bien | 95,6 % bien |
| Nettou World Heroes 2 Jet (Japan) | SGB | 99,9 % muy bien | 95,7 % bien |
| Nettou World Heroes 2 Jet (Japan) (Rev 1) (SGB Enhanced) | SGB | 99,9 % muy bien | 96,4 % bien |
| The New Addams Family Series (Europa) | CGB | 58,9 % apenas jugable | 46,0 % apenas jugable |
| New Batman Adventures, The - Chaos in Gotham (Europa) | CGB | 99,5 % muy bien | 96,2 % bien |
| New Chessmaster, The (Japan) | DMG | 100,8 % muy bien | 100,5 % muy bien |
| New SD Gundam (Japan) | SGB | 99,8 % muy bien | 98,0 % muy bien |
| NFL Football (USA) | DMG | 100,0 % muy bien | 99,7 % muy bien |
| NFL Quarterback Club (Japan) | DMG | 101,0 % muy bien | 96,7 % bien |
| NFL Quarterback Club (USA) | DMG | 101,5 % muy bien | 101,4 % muy bien |
| NFL Quarterback Club 2 (USA) | DMG | 101,0 % muy bien | 96,7 % bien |
| NFL Quarterback Club 96 (USA) | DMG | 101,3 % muy bien | 98,5 % muy bien |
| NHL Hockey '95 (USA) | SGB | 100,0 % muy bien | 99,8 % muy bien |
| NHL Hockey '96 (USA) | SGB | 100,0 % muy bien | 88,5 % jugable |
| Nichibutsu Mahjong - Yoshimoto Gekijou (Japan) | DMG | 100,1 % muy bien | 100,1 % muy bien |
| Nigel Mansell's World Championship '92 (Europa) | DMG | 100,0 % muy bien | 99,6 % muy bien |
| Nihon Daiyou Soccer (Japan) | SGB | 99,5 % muy bien | 92,9 % bien |
| Nihonshi Target 201 (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Ninja Ryuukenden (Japan) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Ninja Spirit (Japan) | DMG | 100,0 % muy bien | 99,7 % muy bien |
| Ninku (Japan) | SGB | 99,7 % muy bien | 93,7 % bien |
| Ninku Dai 2 - Ninku Sensou Hen (Japan) | SGB | 99,6 % muy bien | 96,8 % bien |
| Nintama Eawase (Japan) | SGB | 100,0 % muy bien | 100,0 % muy bien |
| Nintama Rantarou - Ninjutsu Gakuen ni Nyuugakushou no Dan (Japan) | SGB | 100,2 % muy bien | 100,1 % muy bien |
| NIV Bible & the 20 Lost Levels of Joshua (USA) (Unl) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| No Fear - Downhill Mountain Biking (Europa) | CGB | 89,9 % jugable | 76,0 % limitado |
| Nobunaga no Yabou (Japan) | DMG | 101,6 % muy bien | 101,6 % muy bien |
| Noddy and the Birthday Party (Europa) | CGB | 96,7 % bien | 79,3 % limitado |
| Nontan to Issho - Kurukuru Puzzle (Japan) | DMG | 100,0 % muy bien | 98,8 % muy bien |
| Noobow (Japan) | DMG | 100,3 % muy bien | 100,3 % muy bien |
| NYR - N.Y. Race (Europa) | CGB | 84,9 % jugable | 70,1 % limitado |
| O'Leary Manager 2000 (Europa) | CGB | 94,1 % bien | 92,5 % bien |
| Obelix (Europa) | CGB | 99,9 % muy bien | 96,1 % bien |
| Obelix (Europa) | SGB | 99,9 % muy bien | 99,7 % muy bien |
| Oddworld Adventures (USA/Europa) | DMG | 100,3 % muy bien | 100,3 % muy bien |
| Oddworld Adventures 2 (GB Compatible) (Europa) | CGB | 99,3 % muy bien | 98,2 % muy bien |
| Oira Jajamaru! Sekai Daibouken (Japan) | DMG | 100,1 % muy bien | 100,1 % muy bien |
| Olympic Summer Games (USA) | SGB | 100,0 % muy bien | 98,8 % muy bien |
| On the Tiles - Franky, Joe & Dirk (Europa) | DMG | 100,2 % muy bien | 99,9 % muy bien |
| Oni (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Oni 2 - Innin Densetsu (Japan) | DMG | 100,0 % muy bien | 97,1 % bien |
| Oni 3 - Kuro no Hakaishin (Japan) | DMG | 99,5 % muy bien | 97,1 % bien |
| Oni 4 - Kishin no Ketsuzoku (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Oni 5 - Innin wo Tsugumono (Japan) | SGB | 100,0 % muy bien | 98,9 % muy bien |
| Onigashima Pachinko Ten (Japan) | DMG | 100,2 % muy bien | 100,2 % muy bien |
| Operation C (Welt) (Contra Anniversary Collection) | DMG | 100,1 % muy bien | 100,0 % muy bien |
| Osawagase Penguin Boy (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Othello (Europa) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Othello (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Othello World (Japan) | SGB | 101,4 % muy bien | 98,9 % muy bien |
| Otogi Banasi Tai (Japan) | SGB | 100,1 % muy bien | 100,1 % muy bien |
| Otoko Jyuku (Japan) | DMG | 100,0 % muy bien | 99,8 % muy bien |
| Ottifanten - Kommando Stoertebeker (Deutschland) | CGB | 69,1 % limitado | 59,8 % apenas jugable |
| Otto's Ottifanten (Europa) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Out Burst (Japan) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Pac-in-Time (Japan) | SGB | 94,2 % bien | 94,0 % bien |
| Pac-In-Time (SGB Enhanced) (Europa) | SGB | 94,3 % bien | 94,1 % bien |
| Pac-Man (Europa) | DMG | 100,0 % muy bien | 99,3 % muy bien |
| Pac-Man (Japan) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Pac-Man - Special Colour Edition (GB Compatible) (Europa) | CGB | 100,0 % muy bien | 99,7 % muy bien |
| Pac-Panic (Japan) | SGB | 100,0 % muy bien | 100,0 % muy bien |
| Pac-Panic (SGB Enhanced) (Europa) | SGB | 100,0 % muy bien | 100,0 % muy bien |
| Pachi-Slot Hisshou Guide GB (Japan) | SGB | 100,0 % muy bien | 99,9 % muy bien |
| Pachi-Slot Kids (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Pachi-Slot Kids 2 (Japan) | DMG | 100,8 % muy bien | 100,8 % muy bien |
| Pachi-Slot Kids 3 (Japan) | DMG | 100,1 % muy bien | 100,1 % muy bien |
| Pachi-Slot World Cup '94 (Japan) | DMG | 100,1 % muy bien | 100,1 % muy bien |
| Pachinko CR Daiku no Gen San GB (Japan) | SGB | 100,0 % muy bien | 98,5 % muy bien |
| Pachinko Data Card - Chou Ataru Kun (Japan) | SGB | 100,0 % muy bien | 100,0 % muy bien |
| Pachinko Gaiden (Japan) | SGB | 100,0 % muy bien | 100,0 % muy bien |
| Pachinko Saiyuuki (Japan) | DMG | 100,1 % muy bien | 100,1 % muy bien |
| Pachinko Time (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Pachio Kun (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Pachio Kun - Game Gallery (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Pachio Kun - Puzzle Castle (Japan) | DMG | 97,0 % bien | 92,6 % bien |
| Pachio Kun 2 (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Pachio Kun 3 (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Painter Momo Pie (Japan) | DMG | 100,6 % muy bien | 98,4 % muy bien |
| Palamedes (Europa) | DMG | 97,0 % bien | 97,0 % bien |
| Palamedes (Japan) | DMG | 96,5 % bien | 96,5 % bien |
| Pang (Europa) | DMG | 100,1 % muy bien | 90,6 % jugable |
| Papuwakunn (Japan) | DMG | 100,2 % muy bien | 99,6 % muy bien |
| Papyrus (Europa) | CGB | 100,0 % muy bien | 99,4 % muy bien |
| Parasol Stars (Europa) | DMG | 100,0 % muy bien | 99,7 % muy bien |
| Parasoru Hembei (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Parodius (Europa) | DMG | 100,0 % muy bien | 99,8 % muy bien |
| Parodius Da! (Japan) | DMG | 100,1 % muy bien | 99,7 % muy bien |
| Parts Collection - Medarot Kuma (Japan) | SGB | 100,0 % muy bien | 98,8 % muy bien |
| Parts Collection 2 (Japan) | SGB | 100,0 % muy bien | 99,3 % muy bien |
| Peetan (Japan) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Penguin Kun Wars VS (Japan) | DMG | 100,1 % muy bien | 99,9 % muy bien |
| Penguin Land (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Penta Dragon (Japan) | DMG | 96,8 % bien | 87,9 % jugable |
| PGA Tour '96 (USA) | SGB | 100,0 % muy bien | 96,9 % bien |
| Phantasm (Japan) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Phantom Air Mission (Europa) | DMG | 100,0 % muy bien | 99,3 % muy bien |
| Pierre le Chef is... Out to Lunch (Europa) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Pinball - 66hiki no Wani Daikoushin! (Japan) | DMG | 100,3 % muy bien | 99,9 % muy bien |
| Pinball Dreams (USA/Europa) | DMG | 100,1 % muy bien | 92,4 % bien |
| Pinball Party (Japan) | DMG | 100,2 % muy bien | 100,2 % muy bien |
| Pingu - Sekai de 1ban Genki na Penguin (Japan) | DMG | 100,2 % muy bien | 100,0 % muy bien |
| Pinocchio (Europa) | DMG | 100,0 % muy bien | 93,5 % bien |
| Pipe Dream (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Pitman (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Planet of the Apes (Europa) | CGB | 99,7 % muy bien | 90,2 % jugable |
| Player Manager 2001 (Europa) | CGB | 90,4 % jugable | 86,2 % jugable |
| Pocket Bass Fishing (Japan) | DMG | 100,5 % muy bien | 98,2 % muy bien |
| Pocket Battle (Japan) | DMG | 100,0 % muy bien | 98,6 % muy bien |
| Pocket Bomberman (Japan) | SGB | 99,9 % muy bien | 98,2 % muy bien |
| Pocket Camera (Japan) – **no compatible** | SGB | 73,1 % limitado | 75,6 % limitado |
| Pocket Densha (Japan) | SGB | 100,0 % muy bien | 99,3 % muy bien |
| Pocket Family (Japan) | SGB | 100,8 % muy bien | 99,7 % muy bien |
| Pocket Golf (Japan) | DMG | 100,2 % muy bien | 98,3 % muy bien |
| Pocket GT 2005 (Unl) | CGB | 100,0 % muy bien | 97,4 % bien |
| Pocket Jockey (Japan) | SGB | 100,0 % muy bien | 99,7 % muy bien |
| Pocket Kyoro-chan (Japan) | SGB | 99,3 % muy bien | 99,2 % muy bien |
| Pocket Love (Japan) | SGB | 100,0 % muy bien | 99,4 % muy bien |
| Pocket Love 2 (Japan) | SGB | 100,0 % muy bien | 99,9 % muy bien |
| Pocket Mahjong (Japan) | DMG | 100,3 % muy bien | 99,8 % muy bien |
| Pocket Monsters - Aka (Rev 1) (SGB Enhanced) (Japan) | SGB | 100,0 % muy bien | 100,0 % muy bien |
| Pocket Monsters - Aka (SGB Enhanced) (Japan) | SGB | 100,0 % muy bien | 100,0 % muy bien |
| Pocket Monsters - Ao (SGB Enhanced) (Japan) | SGB | 100,0 % muy bien | 99,9 % muy bien |
| Pocket Monsters - Crystal Version (Japan) | CGB | 100,5 % muy bien | 100,3 % muy bien |
| Pocket Monsters - Midori (Rev 1) (SGB Enhanced) (Japan) | SGB | 100,0 % muy bien | 99,9 % muy bien |
| Pocket Monsters - Midori (SGB Enhanced) (Japan) | SGB | 100,0 % muy bien | 99,9 % muy bien |
| Pocket Monsters - Pikachu (Rev 1) (SGB Enhanced) (Japan) | SGB | 100,0 % muy bien | 100,0 % muy bien |
| Pocket Monsters - Pikachu (Rev 2) (SGB Enhanced) (Japan) | SGB | 100,0 % muy bien | 100,0 % muy bien |
| Pocket Monsters - Pikachu (Rev 3) (SGB Enhanced) (Japan) | SGB | 100,0 % muy bien | 100,0 % muy bien |
| Pocket Monsters - Pikachu (SGB Enhanced) (Japan) | SGB | 100,0 % muy bien | 100,0 % muy bien |
| Pocket Music (Europa) | CGB | 97,5 % bien | 78,1 % limitado |
| Pocket Puyo Puyo 2 Tsuu (Japan) | SGB | 100,1 % muy bien | 99,7 % muy bien |
| Pocket Puyo Puyo Tsuu (Rev 1) (SGB Enhanced) (NP) (Japan) | SGB | 100,1 % muy bien | 99,7 % muy bien |
| Pocket Racing (Europa) | CGB | 100,0 % muy bien | 97,2 % bien |
| Pocket Shougi (Japan) | SGB | 100,0 % muy bien | 99,9 % muy bien |
| Pocket Soccer (USA) | CGB | 68,5 % limitado | 59,4 % apenas jugable |
| Pocket Sonar (Japan) | DMG | 100,7 % muy bien | 97,4 % bien |
| Pocket Stadium (Japan) | DMG | 101,4 % muy bien | 101,0 % muy bien |
| Pocket Voice Multi-ROM Menu V2.0 (Unl) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Pokemon - Blaue Edition (Deutschland) | SGB | 100,0 % muy bien | 99,9 % muy bien |
| Pokemon - Blue Version (USA/Europa) | SGB | 100,0 % muy bien | 99,9 % muy bien |
| Pokemon - Edicion Amarilla - Edicion Especial Pikachu (CGB+SGB Enhanced) (S) | CGB | 100,0 % muy bien | 100,0 % muy bien |
| Pokemon - Edicion Azul (SGB Enhanced) (S) | SGB | 100,0 % muy bien | 99,9 % muy bien |
| Pokemon - Edicion Roja (SGB Enhanced) (S) | SGB | 100,0 % muy bien | 99,9 % muy bien |
| Pokemon - Gelbe Edition - Special Pikachu Edition CGBSGB (Deutschland) | CGB | 100,0 % muy bien | 100,0 % muy bien |
| Pokemon - Gold Version (USA, Europa) | CGB | 100,0 % muy bien | 99,3 % muy bien |
| Pokemon - Kristall-Edition (Deutschland) | CGB | 100,0 % muy bien | 99,6 % muy bien |
| Pokemon - Prisma | CGB | 99,3 % muy bien | 97,3 % bien |
| Pokemon - Rote Edition (Deutschland) | SGB | 100,0 % muy bien | 99,9 % muy bien |
| Pokemon - Silberne Edition (Deutschland) | CGB | 100,0 % muy bien | 99,6 % muy bien |
| Pokemon - Version Argent (Frankreich) | CGB | 100,0 % muy bien | 99,4 % muy bien |
| Pokemon - Version Bleue (SGB Enhanced) (Frankreich) | SGB | 100,0 % muy bien | 99,9 % muy bien |
| Pokemon - Version Cristal (Frankreich) | CGB | 100,0 % muy bien | 99,4 % muy bien |
| Pokemon - Version Jaune - Edition Speciale Pikachu (CGB+SGB Enhanced) (Frankreich) | CGB | 100,0 % muy bien | 100,0 % muy bien |
| Pokemon - Version Or (Frankreich) | CGB | 100,0 % muy bien | 99,4 % muy bien |
| Pokemon - Version Rouge (SGB Enhanced) (Frankreich) | SGB | 100,0 % muy bien | 99,9 % muy bien |
| Pokemon - Versione Blu (SGB Enhanced) (I) | SGB | 100,0 % muy bien | 99,9 % muy bien |
| Pokemon - Versione Gialla - Speciale Edizione Pikachu (CGB+SGB Enhanced) (I) | CGB | 100,0 % muy bien | 100,0 % muy bien |
| Pokemon - Versione Rossa (SGB Enhanced) (I) | SGB | 100,0 % muy bien | 99,9 % muy bien |
| Pokemon - Yellow Version - Special Pikachu Edition (GBC, SGB Enhanced) (USA/Europa) | CGB | 100,0 % muy bien | 100,0 % muy bien |
| Pokemon Blue Full Color Hack (gen2) | CGB | 96,9 % bien | 96,9 % bien |
| Pokemon Blue Full Color Hack (vanilla) | CGB | 96,9 % bien | 96,9 % bien |
| Pokemon Green (USA) | SGB | 100,0 % muy bien | 100,0 % muy bien |
| Pokemon Pinball (Europa) | CGB | 100,4 % muy bien | 95,8 % bien |
| Pokemon Puzzle Challenge (Europa) | CGB | 97,0 % bien | 88,4 % jugable |
| Pokemon Red (USA/Europa) | SGB | 100,0 % muy bien | 99,9 % muy bien |
| Pokemon Red Full Color Hack (gen2) | CGB | 96,9 % bien | 96,9 % bien |
| Pokemon Red Full Color Hack (vanilla) | CGB | 96,9 % bien | 96,9 % bien |
| Pokemon Red-Blue 2-in-1 (Unl) [S] | SGB | 100,6 % muy bien | 100,6 % muy bien |
| Pokemon Trading Card Game (Europa) | CGB | 98,4 % muy bien | 95,4 % bien |
| Pokemon Trading Card Game E EnEsIt (Rev, 1) | CGB | 98,4 % muy bien | 95,4 % bien |
| Pokemon Trading Card Game E EnFrDe | CGB | 98,4 % muy bien | 95,3 % bien |
| Pokemon Trading Card Game E EnFrDe (Rev, 1) | CGB | 98,4 % muy bien | 95,3 % bien |
| Pokonyan! - Yume no Daibouken (Japan) | SGB | 99,9 % muy bien | 95,2 % bien |
| polishedcrystal-3.2.3 | CGB | 98,9 % muy bien | 97,8 % bien |
| Ponta to Hinako no Chindouchuu - Yuutou Hen (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Pooh and Tiggers Hunny Safari (Europa) | CGB | 97,4 % bien | 91,0 % jugable |
| Pop 'N TwinBee (Europa) | DMG | 100,0 % muy bien | 99,6 % muy bien |
| Pop'n Pop (Europa) | CGB | 85,0 % jugable | 70,9 % limitado |
| Popeye (Japan) | DMG | 100,0 % muy bien | 99,5 % muy bien |
| Popeye 2 (Europa) | DMG | 100,1 % muy bien | 99,6 % muy bien |
| Popeye 2 (Japan) | DMG | 100,1 % muy bien | 99,6 % muy bien |
| Popeye 2 (Japan) (Rev 1) | DMG | 100,1 % muy bien | 99,7 % muy bien |
| Populous (Europa) | DMG | 98,6 % muy bien | 91,4 % jugable |
| Populous (Japan) | DMG | 98,6 % muy bien | 91,1 % jugable |
| Power Mission (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Power Mission (Rev 1) (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Power Pro GB (Japan) | SGB | 100,0 % muy bien | 95,0 % bien |
| Power Pro GB (Rev 1) (SGB Enhanced) (Japan) | SGB | 100,0 % muy bien | 94,6 % bien |
| Power Quest (Europa) | CGB | 99,8 % muy bien | 98,3 % muy bien |
| Power Quest - Gekitou Power Modeler (Japan) | SGB | 100,2 % muy bien | 95,6 % bien |
| Power Racer (Europa) | DMG | 100,5 % muy bien | 100,5 % muy bien |
| The Powerpuff Girls - Bad Mojo Jojo (Europa) | CGB | 99,7 % muy bien | 92,2 % bien |
| The Powerpuff Girls - Battle Him (Europa) | CGB | 98,9 % muy bien | 95,7 % bien |
| The Powerpuff Girls - Bulle Contre Lui (Frankreich) | CGB | 97,5 % bien | 85,5 % jugable |
| The Powerpuff Girls - LAffreux Mojo Jojo (Frankreich) | CGB | 99,6 % muy bien | 91,7 % jugable |
| The Powerpuff Girls - Paint the Townsville Green (Europa) | CGB | 99,6 % muy bien | 87,8 % jugable |
| The Powerpuff Girls - Panique A Townsville (Frankreich) | CGB | 99,4 % muy bien | 90,1 % jugable |
| Prehistorik Man (Japan) | DMG | 94,5 % bien | 86,7 % jugable |
| Pri Pri - Primitive Princess! (Japan) | DMG | 100,0 % muy bien | 98,8 % muy bien |
| Prince Naseem Boxing (Europa) | CGB | 99,1 % muy bien | 84,4 % jugable |
| Prince of Persia (Europa) | DMG | 100,0 % muy bien | 99,6 % muy bien |
| Prince of Persia (Japan) | DMG | 100,0 % muy bien | 99,8 % muy bien |
| Prince YehRude (Unl) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Pro Foot (Frankreich) | CGB | 72,9 % limitado | 63,3 % limitado |
| Pro Mahjong Kiwame GB (Japan) | SGB | 99,9 % muy bien | 99,9 % muy bien |
| Pro Pool (Europa) | CGB | 62,1 % limitado | 61,1 % limitado |
| Pro Soccer (Japan) | DMG | 100,1 % muy bien | 96,3 % bien |
| Pro Wrestling (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Probotector (Europa) | DMG | 100,1 % muy bien | 99,9 % muy bien |
| Probotector (Welt) (Contra Anniversary Collection) | DMG | 100,1 % muy bien | 100,1 % muy bien |
| Probotector 2 (Europa) | SGB | 100,1 % muy bien | 97,0 % bien |
| Prophecy - The Viking Child (Europa) | DMG | 100,0 % muy bien | 99,6 % muy bien |
| Puchi Carat (Europa) | CGB | 100,1 % muy bien | 99,8 % muy bien |
| Purikura Pocket - Fukanzen Joshikousei Manual (Japan) | SGB | 100,0 % muy bien | 98,1 % muy bien |
| Purikura Pocket - Fukanzen Joshikousei Manual (Japan) (Rev 1) (NP) | SGB | 100,0 % muy bien | 98,1 % muy bien |
| Purikura Pocket 2 - Kareshi Kaizou Daisakusen (Japan) | SGB | 99,9 % muy bien | 98,7 % muy bien |
| Purikura Pocket 3 - Talent Debut Daisakusen (Japan) | SGB | 99,9 % muy bien | 99,7 % muy bien |
| Puyo Puyo (Japan) | SGB | 100,0 % muy bien | 98,1 % muy bien |
| Puyo Puyo (Rev 1) (SGB Enhanced) (Japan) | SGB | 100,0 % muy bien | 98,7 % muy bien |
| Puzzle Bobble GB (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Puzzle Boy (Japan) | DMG | 100,1 % muy bien | 97,4 % bien |
| Puzzle Boy II (Japan) | DMG | 100,0 % muy bien | 99,2 % muy bien |
| Puzzle Nintama Rantarou (Japan) | SGB | 100,0 % muy bien | 99,8 % muy bien |
| Puzzle Road (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Puzzled (Europa) | CGB | 99,5 % muy bien | 93,5 % bien |
| Puzznic (Japan) | DMG | 100,0 % muy bien | 99,8 % muy bien |
| Q Billion (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Q-bert II (Japan) | DMG | 100,1 % muy bien | 100,1 % muy bien |
| Q-bert II (USA/Europa) | DMG | 100,1 % muy bien | 100,1 % muy bien |
| QIX (Welt) | DMG | 100,0 % muy bien | 99,8 % muy bien |
| Qix Adventure (Europa) | CGB | 74,4 % limitado | 74,1 % limitado |
| Quarth (Japan) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Quest for Camelot (Europa) | CGB | 100,1 % muy bien | 99,9 % muy bien |
| Quiz Nihon Mukashibanashi - Athena no Hatena (Japan) | DMG | 100,8 % muy bien | 100,8 % muy bien |
| Quiz Sekai ha Show by Shoubai!! (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| R-Type (Japan) | DMG | 100,0 % muy bien | 99,6 % muy bien |
| R-Type II (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Racing Mini 4WD (Japan) | SGB | 99,9 % muy bien | 97,1 % bien |
| Racing Mini 4WD - Let's Go!! MAX (Japan) | SGB | 100,0 % muy bien | 97,3 % bien |
| Racing Tamashii (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Radar Mission (USA/Europa) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Radikal Bikers E Prototype | CGB | 82,3 % jugable | 74,3 % limitado |
| Raging Fighter (USA/Europa) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Railway (Sachen 4-in-1 Vol. 5) (Unl) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Rainbow Islands (Europa) | CGB | 99,6 % muy bien | 99,1 % muy bien |
| Rainbow Prince (Unl) | DMG | 100,0 % muy bien | 97,4 % bien |
| Rampart (Japan) | DMG | 100,2 % muy bien | 100,2 % muy bien |
| Ranma Nibun no Ichi (Japan) | DMG | 100,1 % muy bien | 100,0 % muy bien |
| Ranma Nibun no Ichi - Kakugeki!! (Japan) | DMG | 100,1 % muy bien | 99,1 % muy bien |
| Ranma Nibun no Ichi - Part 2 (Japan) | DMG | 100,0 % muy bien | 99,7 % muy bien |
| Ray-Thunder (Japan) | DMG | 100,0 % muy bien | 95,5 % bien |
| Rayman (Europa) | CGB | 97,2 % bien | 92,7 % bien |
| Rayman 2 - The Great Escape Europe EnFrDeEsIt | CGB | 90,8 % jugable | 85,7 % jugable |
| Ready 2 Rumble Boxing (Europa) | CGB | 93,4 % bien | 89,4 % jugable |
| Real Bout Special (Japan) | SGB | 100,1 % muy bien | 99,0 % muy bien |
| Red Arremer - Makai-Mura Gaiden (Japan) | DMG | 100,1 % muy bien | 100,0 % muy bien |
| Rekishi Masters 512 (Japan) | DMG | 101,4 % muy bien | 97,1 % bien |
| Rekishi Nendai Anki Point 240 (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Renju Club (Japan) | SGB | 99,9 % muy bien | 98,1 % muy bien |
| Rentaiou (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Reservoir Rat (Europa) | DMG | 100,1 % muy bien | 97,3 % bien |
| Reservoir Rat (Europa) | CGB | 95,6 % bien | 88,3 % jugable |
| Resident Evil Gaiden (Europa) | CGB | 99,8 % muy bien | 97,9 % bien |
| Retrieve (Japan) | SGB | 99,9 % muy bien | 99,7 % muy bien |
| Return of the Ninja (Europa) | CGB | 73,2 % limitado | 74,9 % limitado |
| Riddick Bowe Boxing (Europa) | DMG | 100,0 % muy bien | 99,8 % muy bien |
| Ring Rage (Japan) | DMG | 100,0 % muy bien | 99,8 % muy bien |
| Rip-Tide Racer (Europa) | CGB | 100,0 % muy bien | 99,2 % muy bien |
| Roadster (Japan) | DMG | 100,1 % muy bien | 93,9 % bien |
| Roadsters Trophy (Europa) | CGB | 100,0 % muy bien | 100,0 % muy bien |
| Robin Hood (Europa) | CGB | 99,5 % muy bien | 96,8 % bien |
| Robin Hood - Prince of Thieves (Deutschland) | DMG | 100,0 % muy bien | 97,1 % bien |
| Robin Hood - Prince of Thieves (Europa) | DMG | 100,0 % muy bien | 97,1 % bien |
| Robin Hood - Prince of Thieves (Frankreich) | DMG | 100,0 % muy bien | 97,0 % bien |
| Robin Hood - Prince of Thieves (S) | DMG | 100,0 % muy bien | 96,9 % bien |
| Robocop (Japan) | DMG | 100,0 % muy bien | 98,0 % muy bien |
| RoboCop (Rev 1) (USA/Europa) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Robocop (USA) | CGB | 82,0 % jugable | 81,7 % jugable |
| Robocop 2 (Japan) | DMG | 100,0 % muy bien | 95,8 % bien |
| RoboCop versus The Terminator (Europa) | DMG | 100,0 % muy bien | 99,3 % muy bien |
| Robot Wars - Metal Mayhem (Europa) | CGB | 91,5 % jugable | 84,8 % jugable |
| Rock'n Monster!! (Japan) | SGB | 100,0 % muy bien | 99,9 % muy bien |
| Rocket Racer - La glisse De Lextreme (Frankreich) | CGB | 89,5 % jugable | 74,7 % limitado |
| Rockman World (Japan) | DMG | 100,0 % muy bien | 99,8 % muy bien |
| Rockman World 2 (Japan) | DMG | 100,1 % muy bien | 99,9 % muy bien |
| Rockman World 3 (Japan) | DMG | 100,1 % muy bien | 89,4 % jugable |
| Rockman World 4 (Japan) | DMG | 100,0 % muy bien | 98,0 % muy bien |
| Rockman World 5 (Japan) | SGB | 100,0 % muy bien | 96,1 % bien |
| Rodland (Europa) | DMG | 100,1 % muy bien | 99,9 % muy bien |
| Rodland (Japan) | DMG | 100,1 % muy bien | 99,9 % muy bien |
| Roger Clemens MVP Baseball (Japan) | DMG | 100,0 % muy bien | 98,3 % muy bien |
| Roland Garros French Open (Europa) | CGB | 99,9 % muy bien | 99,3 % muy bien |
| Ronaldo V.Football (Europa) | CGB | 98,1 % muy bien | 97,7 % bien |
| Roswell Conspiracies - Aliens, Myths & Legends (Europa) | CGB | 84,5 % jugable | 76,2 % limitado |
| Rubble Saver (Japan) | DMG | 100,0 % muy bien | 99,6 % muy bien |
| Rubble Saver II (Japan) | DMG | 100,0 % muy bien | 99,4 % muy bien |
| Rugrats - Typisch Angelica (Deutschland) | CGB | 99,2 % muy bien | 98,9 % muy bien |
| Rugrats Movie, The (USA) | CGB | 98,9 % muy bien | 98,1 % muy bien |
| Sa-Ga 2 - Hihou Densetsu (Rev 1) (Japan) | DMG | 100,0 % muy bien | 98,4 % muy bien |
| Sa-Ga 2 - Hihou Densetsu (Welt) (Ja) (Rev 1) (Collection of SaGa) | DMG | 100,0 % muy bien | 98,4 % muy bien |
| Sa-Ga 3 - Jikuu no Hasha (Welt) (Ja) (Collection of SaGa) | DMG | 100,0 % muy bien | 98,3 % muy bien |
| Sabrina - The Animated Series - Zapped (Europa) | CGB | 98,7 % muy bien | 94,6 % bien |
| SaGa 2 - Hihou Densetsu (Japan) | DMG | 100,0 % muy bien | 98,4 % muy bien |
| SaGa 3 - Jikuu no Hasha (Japan) | DMG | 100,0 % muy bien | 98,3 % muy bien |
| Sagaia (Japan) | DMG | 100,0 % muy bien | 99,5 % muy bien |
| Same Game (Japan) | SGB | 99,8 % muy bien | 97,5 % bien |
| Sangokushi - GameBoy Han (Japan) | DMG | 100,9 % muy bien | 97,9 % bien |
| Sanrio Carnival (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Sanrio Carnival 2 (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Sanrio Uranai Party (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Sanrio Uranai Party (Rev 1) (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Santa Claus Junior (Europa) | CGB | 93,8 % bien | 83,4 % jugable |
| Satoru Nakajima - F-1 Hero '91 (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Satoru Nakajima - F-1 Hero - The Graded Driver '92 (Japan) | DMG | 100,0 % muy bien | 97,2 % bien |
| Schiffe Versenken (Deutschland) | DMG | 100,4 % muy bien | 100,4 % muy bien |
| Scotland Yard (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Scrabble (Europa) | CGB | 88,7 % jugable | 85,9 % jugable |
| SD Command Gundam - G-Arms (Deutschland) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| SD Gundam Gaiden - Lacroan' Heroes (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| SD Hiryuu no Ken Gaiden (Japan) | SGB | 100,1 % muy bien | 99,6 % muy bien |
| SD Hiryuu no Ken Gaiden 2 (Japan) (SGB Enhanced) | SGB | 100,1 % muy bien | 99,8 % muy bien |
| SD Lupin III - Kinko Yaburi Daisakusen (Japan) | DMG | 100,3 % muy bien | 95,9 % bien |
| SD Saint Seiya Paradise (Japan) | DMG | 100,0 % muy bien | 99,0 % muy bien |
| SD Sengokuden - Kunitori Monogatari (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| SD Sengokuden 2 - Tenka Touitsu Hen (Japan) | DMG | 100,0 % muy bien | 99,8 % muy bien |
| SD Sengokuden 3 - Chijou Saikyou Hen (Japan) | DMG | 100,0 % muy bien | 99,6 % muy bien |
| Sea Battle (Europa) | DMG | 100,3 % muy bien | 100,3 % muy bien |
| Seaside Volley (Japan) | DMG | 100,1 % muy bien | 99,9 % muy bien |
| Seiken Densetsu (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Seiken Densetsu - Final Fantasy Gaiden (Japan) (Seiken Densetsu Collection) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Selection - Erabareshi Mono (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Selection I & II (Japan) | SGB | 100,1 % muy bien | 100,1 % muy bien |
| Selection II (Japan) | DMG | 100,2 % muy bien | 100,2 % muy bien |
| Sengoku Ninja-kun - Ninja Taro (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Sensible Soccer - European Champions (Europa) | DMG | 100,0 % muy bien | 99,5 % muy bien |
| Serpent (Japan) | DMG | 100,1 % muy bien | 100,1 % muy bien |
| Sesame Street - Elmo's 123s (GB Compatible) (Europa) | CGB | 100,2 % muy bien | 99,3 % muy bien |
| Sesame Street - Elmo's ABCs (GB Compatible) (Europa) | CGB | 100,2 % muy bien | 98,1 % muy bien |
| Sesame Street Sports (Europa) | CGB | 86,5 % jugable | 88,9 % jugable |
| Sewing Machine Operation Software (Europa) (En/Fr/De/It) (GB Compatible) | CGB | 100,0 % muy bien | 96,6 % bien |
| Shadow Warriors (Europa) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Shanghai (Activision) (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Shanghai (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Shanghai Pocket (Japan) | SGB | 100,1 % muy bien | 99,2 % muy bien |
| Shantae (USA) | CGB | 92,0 % bien | 73,4 % limitado |
| Shelly Club (Europa) (En/Fr/De/Es/It) | CGB | 99,9 % muy bien | 98,5 % muy bien |
| Shikakui Atama wo Maruku Suru (Japan) | DMG | 101,3 % muy bien | 100,9 % muy bien |
| Shikakui Atama wo Maruku Suru - Nanmon no Shou (Japan) | DMG | 100,0 % muy bien | 90,6 % jugable |
| Shikinjou (Japan) | DMG | 100,7 % muy bien | 100,1 % muy bien |
| Shin Nihon Pro Wrestling Tokon Sanjushi (Japan) | DMG | 100,1 % muy bien | 97,7 % bien |
| Shinri Game 2, The - Daihan Hen (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Shinri Game, The (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Shippo de Bun! (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Shisenshou - Match-Mania (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Shonen Ashibe - Yuuenchi Panic (Japan) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Shou Hyper Fish (Japan) | SGB | 100,3 % muy bien | 98,9 % muy bien |
| Shougi (Japan) | DMG | 99,3 % muy bien | 99,3 % muy bien |
| Shougi Saikyou (Japan) | SGB | 100,0 % muy bien | 99,9 % muy bien |
| Shougi Saikyou (SGB Enhanced) (Japan) | SGB | 100,0 % muy bien | 99,9 % muy bien |
| Shuyaku Sentai Irem Fighter (Japan) | DMG | 100,0 % muy bien | 97,6 % bien |
| Simpsons, The - Bart & the Beanstalk (Japan) | DMG | 100,7 % muy bien | 92,1 % bien |
| Skate or Die - Bad 'N Rad (Europa) | DMG | 100,2 % muy bien | 99,8 % muy bien |
| Sky Ace (Sachen 4-in-1 Vol. 7) (Unl) | DMG | 100,1 % muy bien | 86,6 % jugable |
| SMARTCOM (Europa) (Unl) | CGB | no jugable | no jugable |
| Smurfs 2, The (Europa) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Smurfs 3, The (Europa) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Smurfs Nightmare, The (Europa) | CGB | 100,0 % muy bien | 93,7 % bien |
| Smurfs, The (Europa) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Smurfs, The (Rev 1) (SGB Enhanced) (USA/Europa) | SGB | 100,0 % muy bien | 98,2 % muy bien |
| Sneaky Snakes (USA/Europa) | DMG | 100,2 % muy bien | 100,2 % muy bien |
| Snoopy - Magic Show (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Snoopy no Hajimete no Otsukai (Japan) | SGB | 100,0 % muy bien | 100,0 % muy bien |
| Snoopy Tennis (Europa) | CGB | 88,0 % jugable | 77,6 % limitado |
| Snow Bros Jr. (Japan) | DMG | 100,0 % muy bien | 99,8 % muy bien |
| Snow Brothers (Europa) | DMG | 100,0 % muy bien | 99,8 % muy bien |
| Snow White and the Seven Dwarfs (Europa) (M9) | CGB | 99,7 % muy bien | 96,7 % bien |
| SnowCross (Europa) | CGB | 91,3 % jugable | 90,4 % jugable |
| Soccer (EA) | SGB | 100,1 % muy bien | 91,4 % jugable |
| Soccer (Japan) | DMG | 100,5 % muy bien | 90,5 % jugable |
| Soccer Boy (Japan) | DMG | 100,2 % muy bien | 99,0 % muy bien |
| Soccer Manager (Europa) | CGB | 67,2 % limitado | 68,4 % limitado |
| SolarStriker (Welt) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Soldam (Japan) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Solitaire (Japan) | DMG | 100,1 % muy bien | 100,1 % muy bien |
| Solomon's Club (Europa) | DMG | 100,1 % muy bien | 100,0 % muy bien |
| Solomon's Club (Japan) | DMG | 100,1 % muy bien | 100,0 % muy bien |
| Sonic 3D Blast 5 (Unl) | DMG | 111,1 % muy bien | 111,1 % muy bien |
| Sonic 6 (Unl) | DMG | 100,0 % muy bien | 96,6 % bien |
| Soreyuke! Speedy Gonzales (Japan) | DMG | 100,0 % muy bien | 99,4 % muy bien |
| Soreyuke!! Kid (Japan) | DMG | 100,2 % muy bien | 98,8 % muy bien |
| Soukoban (Japan) | DMG | 100,2 % muy bien | 100,2 % muy bien |
| Soukoban 2 (Japan) | DMG | 100,1 % muy bien | 99,9 % muy bien |
| Space Invaders (Japan) | DMG | 100,0 % muy bien | 99,6 % muy bien |
| Spacestation Silicon Valley (Europa) | CGB | 98,5 % muy bien | 90,6 % jugable |
| Spanky's Quest (Europa) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Spartan X (Japan) | DMG | 100,1 % muy bien | 100,0 % muy bien |
| Speedball 2 - Brutal Deluxe (USA/Europa) | DMG | 100,0 % muy bien | 99,3 % muy bien |
| Spider-Man (Frankreich) | CGB | 99,2 % muy bien | 94,9 % bien |
| Spirit of F-1, The (Europa) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Spiritual Warfare (USA) (Unl) | DMG | 117,7 % muy bien | 100,2 % muy bien |
| Spirou - La Panque Mecanique (Europa) | CGB | 99,9 % muy bien | 92,1 % bien |
| Splitz (Europa) | DMG | 100,0 % muy bien | 99,6 % muy bien |
| Splitz (Japan) | DMG | 100,0 % muy bien | 99,6 % muy bien |
| Sports Collection (Japan) | DMG | 100,3 % muy bien | 98,9 % muy bien |
| Spot (Japan) | DMG | 100,2 % muy bien | 100,1 % muy bien |
| Spot - The Cool Adventure (Japan) | DMG | 100,0 % muy bien | 97,0 % bien |
| Spot - The Video Game (Europa) | DMG | 100,2 % muy bien | 100,1 % muy bien |
| Spy vs. Spy (Europa) | CGB | 98,7 % muy bien | 98,6 % muy bien |
| SS Spinner - Yo for it (Japan) | SGB | 100,1 % muy bien | 94,9 % bien |
| Star Sweep (Japan) | SGB | 100,1 % muy bien | 99,8 % muy bien |
| Star Trek - Generations - Beyond the Nexus (Europa) | SGB | 100,0 % muy bien | 100,0 % muy bien |
| Star Trek - The Next Generation (Deutschland) | DMG | 100,4 % muy bien | 100,0 % muy bien |
| Star Trek - The Next Generation (S) | DMG | 100,4 % muy bien | 100,0 % muy bien |
| Star Wars (Europa) | DMG | 100,0 % muy bien | 98,3 % muy bien |
| Star Wars (Rev 1) (USA/Europa) | DMG | 100,0 % muy bien | 98,2 % muy bien |
| Star Wars - The Empire Strikes Back (USA/Europa) | DMG | 100,0 % muy bien | 91,9 % jugable |
| Star Wars Episode I - Obi-Wan's Adventures (Europa) | CGB | 87,8 % jugable | 77,9 % limitado |
| Stranded Kids (Europa) | CGB | 98,7 % muy bien | 96,0 % bien |
| Street Fighter Alpha - Warriors' Dreams (Europa) | CGB | 99,2 % muy bien | 93,7 % bien |
| Street Fighter II (Japan) | SGB | 100,0 % muy bien | 99,8 % muy bien |
| Street Fighter II (USA/Europa) | SGB | 100,0 % muy bien | 99,9 % muy bien |
| Street Racer (Japan) | DMG | 100,2 % muy bien | 99,8 % muy bien |
| Street Rider (Sachen 4-in-1 Vol. 1) (Unl) | DMG | 100,0 % muy bien | 89,1 % jugable |
| Stuart Little - The Journey Home (Fr/De) (Europa) | CGB | 99,2 % muy bien | 92,3 % bien |
| Sumou Fighter - Toukaidou Basho (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Super Ayanami Discovery SlideShow V1.1 (Unl) | DMG | 100,0 % muy bien | 98,6 % muy bien |
| Super B-Daman - Fighting Phoenix (SGB Enhanced) (Japan) | SGB | 100,2 % muy bien | 98,1 % muy bien |
| Super Battletank (Europa) | DMG | 100,2 % muy bien | 99,3 % muy bien |
| Super Bikkuriman - Densetsu no Sekiban (Japan) | DMG | 100,0 % muy bien | 98,1 % muy bien |
| Super Black Bass Pocket (Japan) | SGB | 100,1 % muy bien | 98,4 % muy bien |
| Super Black Bass Pocket 2 (Japan) | SGB | 98,6 % muy bien | 97,8 % bien |
| Super Bombliss (Japan) | SGB | 100,2 % muy bien | 98,2 % muy bien |
| Super Breakout! (Europa) | CGB | 100,0 % muy bien | 100,0 % muy bien |
| Super Chase H.Q. (USA/Europa) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Super Chinese Fighter GB (Japan) | SGB | 100,0 % muy bien | 99,9 % muy bien |
| Super Chinese Land (Japan) | DMG | 100,2 % muy bien | 100,0 % muy bien |
| Super Chinese Land 1.2.3.Dash (Japan) | SGB | 100,2 % muy bien | 100,1 % muy bien |
| Super Chinese Land 2 (Japan) | DMG | 100,1 % muy bien | 100,1 % muy bien |
| Super Chinese Land 3 (Japan) | SGB | 100,1 % muy bien | 100,0 % muy bien |
| Super Donkey Kong GB (SGB Enhanced) (Japan) | SGB | 100,0 % muy bien | 92,4 % bien |
| Super Hunchback (Europa) | DMG | 100,0 % muy bien | 99,0 % muy bien |
| Super Hunchback (Japan) | DMG | 100,0 % muy bien | 99,0 % muy bien |
| Super James Pond (Europa) | DMG | 100,1 % muy bien | 99,6 % muy bien |
| Super Mario 4 (Unl) [p1] | DMG | 100,1 % muy bien | 99,0 % muy bien |
| Super Mario Bros. Deluxe (USA/Europa) | CGB | 99,8 % muy bien | 98,8 % muy bien |
| Super Mario Land (Welt) | DMG | 100,1 % muy bien | 100,0 % muy bien |
| Super Mario Land (Welt) (Rev 1) | DMG | 100,1 % muy bien | 100,0 % muy bien |
| Super Mario Land 2 - 6 Golden Coins (Rev 1) (USA/Europa) | DMG | 100,1 % muy bien | 99,6 % muy bien |
| Super Mario Land 2 - 6 Golden Coins (USA/Europa) | DMG | 100,1 % muy bien | 99,6 % muy bien |
| Super Mario Land 2 - 6 Golden Coins Rev 2 (USA/Europa) | DMG | 100,1 % muy bien | 99,6 % muy bien |
| Super Mario Land 2 - 6-tsu no Kinka (Japan) | DMG | 100,1 % muy bien | 99,6 % muy bien |
| Super Mario Land 2 - 6-tsu no Kinka (Rev 1) (Japan) | DMG | 100,1 % muy bien | 99,6 % muy bien |
| Super Mario Land 2 - 6-tsu no Kinka (Rev 2) (Japan) | DMG | 100,1 % muy bien | 99,6 % muy bien |
| Super Momotarou Dentetsu (Japan) | DMG | 100,2 % muy bien | 97,0 % bien |
| Super Momotarou Dentetsu II (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Super Pachinko Taisen (Japan) | SGB | 100,0 % muy bien | 99,4 % muy bien |
| Super R.C. Pro-Am (USA/Europa) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Super Robot Taisen (Japan) | DMG | 100,0 % muy bien | 99,8 % muy bien |
| Super Snakey (Japan) | SGB | 99,9 % muy bien | 99,8 % muy bien |
| Super Street Basketball (Japan) | DMG | 100,2 % muy bien | 98,8 % muy bien |
| Super Street Basketball 2 (Japan) | SGB | 100,2 % muy bien | 82,0 % jugable |
| Supercross Freestyle (Europa) | CGB | 96,9 % bien | 86,1 % jugable |
| Supreme Snowboarding (Europa) | CGB | 91,3 % jugable | 70,1 % limitado |
| Suske en Wiske - De Tijdtemmers ~ Bob et Bobette - Les Dompteurs du Temps (Fr/Nl) (Europa) | CGB | 100,0 % muy bien | 96,6 % bien |
| Suzuki Alstare Extreme Racing (Europa) | CGB | 99,5 % muy bien | 79,2 % limitado |
| Swing (Deutschland) | CGB | 96,5 % bien | 97,3 % bien |
| SWIV (Europa) | CGB | 96,4 % bien | 95,8 % bien |
| Sword of Hope, The (Deutschland) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Sword of Hope, The (S) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Sword of Hope, The (Sw) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Sword of Su Zi, The - Trial Version (Unl) (V1.1) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Sylvester and Tweety (Europa) | CGB | 100,0 % muy bien | 99,8 % muy bien |
| T2 - The Arcade Game (Japan) | DMG | 100,0 % muy bien | 99,8 % muy bien |
| Taachiyan (Japan) | SGB | 100,0 % muy bien | 98,5 % muy bien |
| Tabaluga (Deutschland) | CGB | 100,0 % muy bien | 99,8 % muy bien |
| Taikyoku Renju (Japan) | DMG | 100,1 % muy bien | 100,0 % muy bien |
| Taito Variety Pack (Japan) | DMG | 100,0 % muy bien | 99,5 % muy bien |
| Taiyou no Tenshi Marlowe - Ohanabatake ha Dai-Panic (Japan) | DMG | 100,1 % muy bien | 99,7 % muy bien |
| Taiyou no Yuusha - Fighbird GB (Japan) | DMG | 100,1 % muy bien | 99,2 % muy bien |
| Takahashi Meijin no Bouken Shima II (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Takahashi Meijin no Bouken Shima III (Japan) | DMG | 100,2 % muy bien | 100,1 % muy bien |
| Tale Spin (Europa) | DMG | 100,2 % muy bien | 99,8 % muy bien |
| Tamagotchi (Frankreich) | SGB | 98,0 % muy bien | 90,6 % jugable |
| Tamagotchi (Japan) | SGB | 97,6 % bien | 89,9 % jugable |
| Tamagotchi (USA/Europa) | SGB | 97,9 % bien | 90,4 % jugable |
| Tamagotchi 2 (Japan) | SGB | 99,3 % muy bien | 98,7 % muy bien |
| Tamagotchi 3 (Japan) | SGB | 100,3 % muy bien | 100,0 % muy bien |
| Taruru-To 2 (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Tarzan (Frankreich) | CGB | 98,6 % muy bien | 89,7 % jugable |
| Tasmania Story (Japan) | DMG | 100,0 % muy bien | 83,3 % jugable |
| Tatsujin Techou (Japan) | DMG | 101,1 % muy bien | 101,1 % muy bien |
| Taxi 2 (Frankreich) | CGB | 90,4 % jugable | 75,1 % limitado |
| Taxi 3 (Frankreich) | CGB | 79,5 % limitado | 65,2 % limitado |
| Taz-Mania (Europa) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Tazmanian Devil - Munching Madness (Europa) | CGB | 100,0 % muy bien | 86,4 % jugable |
| TDL Fantasy Tour (Japan) | SGB | 100,1 % muy bien | 94,2 % bien |
| Tecmo Bowl (Japan) | DMG | 100,3 % muy bien | 88,8 % jugable |
| Teenage Mutant Hero Turtles - Back from the Sewers (Europa) | DMG | 100,1 % muy bien | 100,1 % muy bien |
| Teenage Mutant Hero Turtles - Fall of the Foot Clan (Europa) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Teenage Mutant Hero Turtles III - Radical Rescue (Europa) | DMG | 100,0 % muy bien | 96,1 % bien |
| Teenage Mutant Ninja Turtles (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Teenage Mutant Ninja Turtles 2 (Japan) | DMG | 100,1 % muy bien | 100,1 % muy bien |
| Teenage Mutant Ninja Turtles 3 - Turtles Kiki Ippatsu (Japan) | DMG | 100,0 % muy bien | 94,7 % bien |
| Tekichuu Rush (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Tekkyu Fight! - The Great Battle Gaiden (Japan) | DMG | 100,0 % muy bien | 99,8 % muy bien |
| Tenchi Wo Kurau (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Tenjin Kaisen - Mercenary Force (Japan) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Tenjin Kaisen 2 (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Tennis (Welt) | DMG | 100,1 % muy bien | 99,0 % muy bien |
| Tensai Bakabon (Japan) | DMG | 100,0 % muy bien | 99,2 % muy bien |
| Terminator 2 - Judgment Day (USA/Europa) | DMG | 100,0 % muy bien | 95,6 % bien |
| Tesserae (Europa) | DMG | 100,4 % muy bien | 100,4 % muy bien |
| Test Drive 6 (Europa) | CGB | 100,1 % muy bien | 90,1 % jugable |
| Test Drive 6 (GB Compatible) (Europa) | CGB | 100,1 % muy bien | 90,1 % jugable |
| Tetris (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Tetris (Welt, Rev, A) | DMG | 101,2 % muy bien | 101,2 % muy bien |
| Tetris 2 (USA/Europa) | SGB | 99,6 % muy bien | 98,8 % muy bien |
| Tetris 2 (USA/Europa) (Rev 1) (SGB Enhanced) | SGB | 99,6 % muy bien | 98,8 % muy bien |
| Tetris Flash (Japan) | SGB | 99,6 % muy bien | 98,8 % muy bien |
| Tetris Plus (Japan) | SGB | 100,0 % muy bien | 100,0 % muy bien |
| TG Rally 2 (Europa) | CGB | 63,2 % limitado | 56,1 % apenas jugable |
| Three Lions (USA) | CGB | 72,4 % limitado | 62,6 % limitado |
| Thunderbirds (Europa) | CGB | 99,0 % muy bien | 88,5 % jugable |
| Thunderbirds (Europa, En/Fr/De/Es/It) | CGB | 99,0 % muy bien | 88,5 % jugable |
| Thunderbirds (Japan) | DMG | 100,0 % muy bien | 96,9 % bien |
| Tiger A Dragon (Unl) | CGB | 97,7 % bien | 95,8 % bien |
| Tintin in Tibet (Europa) | CGB | 98,5 % muy bien | 97,4 % bien |
| Tintin in Tibet (Europa) (En/Es/It/Sv) (SGB Enhanced) | SGB | 99,8 % muy bien | 97,8 % bien |
| Tintin in Tibet (SGB Enhanced) (Europa) | SGB | 99,8 % muy bien | 98,4 % muy bien |
| Tiny One Gameboy (Japan) | DMG | 100,0 % muy bien | 99,3 % muy bien |
| Tiny One Gameboy Special Use - 5-3 Bright Season (Japan) | DMG | 100,0 % muy bien | 99,3 % muy bien |
| Tiny Toon Advantures - Dizzy's Candy Quest (Europa) | CGB | 93,0 % bien | 91,0 % jugable |
| Tiny Toon Adventures - Babs' Big Break (Japan) | DMG | 100,0 % muy bien | 98,4 % muy bien |
| Tiny Toon Adventures - Babs' Big Break (USA/Europa) | DMG | 100,0 % muy bien | 98,4 % muy bien |
| Tiny Toon Adventures - Buster Saves the Day (Europa) | CGB | 98,4 % muy bien | 87,5 % jugable |
| Tiny Toon Adventures - Wacky Sports (Europa) | DMG | 100,0 % muy bien | 99,5 % muy bien |
| Tiny Toon Adventures 2 (Japan) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Tiny Toon Adventures 3 (Japan) | DMG | 100,0 % muy bien | 99,2 % muy bien |
| Tip Off (Europa) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Titi - Le Tour du Monde en 80 Chats (Frankreich) | CGB | 99,4 % muy bien | 93,8 % bien |
| Titus the Fox (Europa) | CGB | 100,0 % muy bien | 99,8 % muy bien |
| To-Heart Columns (Japan) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Tokio Senki (Japan) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Tokoro Jr. (Japan) | SGB | 100,0 % muy bien | 100,0 % muy bien |
| Tom and Jerry (Japan) | DMG | 100,1 % muy bien | 97,6 % bien |
| Tom and Jerry - Mouse Hunt (Europa) | CGB | 87,9 % jugable | 89,4 % jugable |
| Tom and Jerry - Mousehunt (Europa) (En/Fr/De/Es/It) (Rev 1) | CGB | 88,0 % jugable | 89,5 % jugable |
| Tom and Jerry in Mouse Attacks (Europa) | CGB | 89,2 % jugable | 74,9 % limitado |
| Tom and Jerry Part 2 (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Tomb Raider (USA/Europa) | CGB | 94,1 % bien | 90,6 % jugable |
| Tomb Raider - Curse of the Sword (USA/Europa) | CGB | 95,7 % bien | 92,7 % bien |
| Tomb Raider 2 Unl C | CGB | 95,5 % bien | 96,7 % bien |
| Tomb Raider Unl C | CGB | 94,8 % bien | 89,1 % jugable |
| Tonic Trouble (Europa) | CGB | 99,9 % muy bien | 99,9 % muy bien |
| Tonka Raceway (Europa) | CGB | 86,6 % jugable | 74,5 % limitado |
| Toonsylvania (Europa) | CGB | 99,8 % muy bien | 95,5 % bien |
| Tootuff (Europa) | CGB | 98,8 % muy bien | 93,7 % bien |
| Top Gear Rally (Europa) | CGB | 73,7 % limitado | 69,8 % limitado |
| Top Gear Rally 2 (Europa) | CGB | 63,2 % limitado | 56,1 % apenas jugable |
| Top Gun - Guts & Glory (USA/Europa) | DMG | 100,0 % muy bien | 90,0 % jugable |
| Torpedo Range (Japan) | DMG | 100,0 % muy bien | 99,0 % muy bien |
| Total Carnage (USA/Europa) | DMG | 100,0 % muy bien | 99,8 % muy bien |
| Total Soccer 2000 (Europa) | CGB | 98,7 % muy bien | 88,0 % jugable |
| Totsugeki Valations (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Totsugeki! Ponkotsu Tank (Japan) | DMG | 100,0 % muy bien | 99,5 % muy bien |
| Tottemo! Luckyman (Japan) | SGB | 100,1 % muy bien | 98,6 % muy bien |
| Tower of Druaga, The (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Toy Story (SGB Enhanced) (Europa) | SGB | 99,9 % muy bien | 83,9 % jugable |
| Toy Story Racer (Europa) | CGB | 97,0 % bien | 91,4 % jugable |
| Track Meet (Japan) | DMG | 100,0 % muy bien | 88,9 % jugable |
| Trap & Turn (Sachen) | DMG | 100,0 % muy bien | 97,6 % bien |
| Trappers Tengoku - Spy vs Spy (Japan) | DMG | 100,3 % muy bien | 100,2 % muy bien |
| Trick Boarder (Europa) | CGB | 78,2 % limitado | 79,9 % limitado |
| Trip World (Europa) | DMG | 100,0 % muy bien | 96,5 % bien |
| Trip World (Japan) | DMG | 100,0 % muy bien | 96,5 % bien |
| Trump Boy (Japan) | DMG | 99,8 % muy bien | 99,8 % muy bien |
| Trump Boy II (Japan) | DMG | 99,8 % muy bien | 99,8 % muy bien |
| Trump Collection GB (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Tsume Go Series 1 - Fujisawa Hideyuki Meiyo Kisei (Japan) | SGB | 100,0 % muy bien | 100,0 % muy bien |
| Tsume Shougi - Hyakuban Shoubu (Japan) | DMG | 100,1 % muy bien | 100,1 % muy bien |
| Tsume Shougi - Kamiki Godan (Japan) | SGB | 100,0 % muy bien | 99,5 % muy bien |
| Tsume Shougi - Mondai Teikyou Shougi Sekai (Japan) | DMG | 100,2 % muy bien | 99,4 % muy bien |
| Tsumego (Japan) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Tsuri Sensei (Japan) | SGB | 100,0 % muy bien | 90,7 % jugable |
| Tumble Pop (Japan) | DMG | 100,0 % muy bien | 99,0 % muy bien |
| Turok - Battle of the Bionosaurs (Japan) | DMG | 100,0 % muy bien | 99,7 % muy bien |
| Turok - Battle of the Bionosaurs (USA/Europa) | DMG | 100,0 % muy bien | 99,8 % muy bien |
| Turok 3 - Shadow of Oblivion (Europa) | CGB | 99,7 % muy bien | 63,0 % no jugable |
| Turrican (USA/Europa) | DMG | 100,0 % muy bien | 98,3 % muy bien |
| TV Champion (Japan) | SGB | 100,1 % muy bien | 99,5 % muy bien |
| Tweenies - Doodles' Bones (En/De/Es/It) (Europa) | CGB | 99,1 % muy bien | 86,7 % jugable |
| Tweenies - Doodles' Bones (Europa) | CGB | 99,0 % muy bien | 86,4 % jugable |
| Tweety's High-Flying Adventure (En/Es/It) (Europa) | CGB | 99,4 % muy bien | 94,0 % bien |
| Tweety's High-Flying Adventures (En/Fr/De) (Europa) | CGB | 99,4 % muy bien | 94,0 % bien |
| Twin (Japan) | DMG | 100,0 % muy bien | 97,4 % bien |
| Twin (Japan) | DMG | 100,0 % muy bien | 97,2 % bien |
| TwinBee da!! (Japan) | DMG | 100,0 % muy bien | 99,6 % muy bien |
| Uchuu no Kishi Tekkaman Blade (Japan) | DMG | 100,0 % muy bien | 99,2 % muy bien |
| Uchuu Senkan Yamato (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| UEFA 2000 (Europa) | CGB | 97,3 % bien | 97,0 % bien |
| Ultima - Runes of Virtue (Japan) | DMG | 100,3 % muy bien | 100,1 % muy bien |
| Ultima - Runes of Virtue II (Japan) | DMG | 100,0 % muy bien | 99,3 % muy bien |
| Ultimate Fighting Championship (Europa) | CGB | 91,2 % jugable | 79,1 % limitado |
| Ultimate Surfing (Europa) | CGB | 82,8 % jugable | 74,8 % limitado |
| Ultraman (Japan) | DMG | 100,0 % muy bien | 98,9 % muy bien |
| Ultraman Ball (Japan) | SGB | 100,0 % muy bien | 99,6 % muy bien |
| Ultraman Chou Toushi Gekiden (Japan) | SGB | 100,1 % muy bien | 99,8 % muy bien |
| Ultraman Club (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Umaban Club (Japan) | DMG | 100,9 % muy bien | 100,8 % muy bien |
| Umi no Nushi Tsuri 2 (Japan) | SGB | 99,7 % muy bien | 88,5 % jugable |
| Undercover Cops Gaiden - Hakaishin Garumaa (Japan) | DMG | 100,1 % muy bien | 100,1 % muy bien |
| Undoukai (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Uno (Europa) | CGB | 99,9 % muy bien | 99,3 % muy bien |
| Uno - Small World (Japan) | DMG | 100,1 % muy bien | 100,1 % muy bien |
| Uno 2 - Small World (Japan) | SGB | 100,0 % muy bien | 100,0 % muy bien |
| Uoozu (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Urusei Yatsura - Miss Tomobiki wo Saguse! (Japan) | DMG | 100,0 % muy bien | 99,7 % muy bien |
| V-Rally - Championship Edition (Europa) | CGB | 75,7 % limitado | 61,9 % limitado |
| Vattle Giuce (Japan) | DMG | 100,0 % muy bien | 99,2 % muy bien |
| Vegas Games (Europa) | CGB | 100,0 % muy bien | 99,7 % muy bien |
| Velious - Roland no Majuu (Japan) | DMG | 100,2 % muy bien | 100,2 % muy bien |
| Velious II - Fukushuu no Jashin (Japan) | DMG | 100,2 % muy bien | 98,8 % muy bien |
| Versus Hero - Kakutou Ou heno Michi (Japan) | DMG | 100,1 % muy bien | 99,9 % muy bien |
| Vex Block (Sachen) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| VIP (Europa) | CGB | 99,5 % muy bien | 97,0 % bien |
| Virtual Wars (Japan) | DMG | 92,1 % bien | 87,7 % jugable |
| Vitamina Oukoku Monogatari (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Volley Fire (Japan) | DMG | 100,0 % muy bien | 98,8 % muy bien |
| VS Battler (Japan) | DMG | 100,1 % muy bien | 100,0 % muy bien |
| Wacky Races (Europa) | CGB | 94,1 % bien | 90,7 % jugable |
| Walt Disney World Quest - Magical Racing Tour (Europa) | CGB | 99,7 % muy bien | 96,6 % bien |
| Wapiko no Waku Waku Stamp Ralley! - Kingyo Chuuihou! (Japan) | DMG | 100,1 % muy bien | 100,1 % muy bien |
| Wario Blast featuring Bomberman! (SGB Enhanced) (USA/Europa) | SGB | 100,2 % muy bien | 100,1 % muy bien |
| Wario Land - Super Mario Land 3 (Welt) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Wario Land 3 (Welt) | CGB | 99,6 % muy bien | 99,3 % muy bien |
| Wario Land II (SGB Enhanced) (USA/Europa) | SGB | 100,1 % muy bien | 99,1 % muy bien |
| Warrior (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Water World (Europa) | DMG | 100,1 % muy bien | 97,8 % bien |
| Wave Race (USA/Europa) | DMG | 100,0 % muy bien | 99,7 % muy bien |
| Wedding Peach - Jamapii Panic (Japan) | SGB | 100,0 % muy bien | 95,7 % bien |
| Welcome Nakayoshi Park (Japan) | DMG | 100,2 % muy bien | 99,1 % muy bien |
| Wendy - Der Traum von Arizona (Deutschland) | CGB | 99,7 % muy bien | 96,6 % bien |
| Wetrix GB (Europa) | CGB | 100,1 % muy bien | 100,0 % muy bien |
| Wheel of Fortune (Deutschland) | DMG | 100,1 % muy bien | 99,9 % muy bien |
| Who Framed Roger Rabbit (Europa) | DMG | 100,2 % muy bien | 100,1 % muy bien |
| Who Framed Roger Rabbit (S) | DMG | 100,2 % muy bien | 100,1 % muy bien |
| Wings of Fury (Europa) | CGB | 100,0 % muy bien | 96,9 % bien |
| Winner's Horse (Japan) | DMG | 100,0 % muy bien | 98,8 % muy bien |
| Winnie the Pooh - Adventures in the 100 Acre Wood (Europa) | CGB | 100,0 % muy bien | 98,0 % muy bien |
| Wizardry Gaiden 1 - Suffering of the Queen (Japan) | DMG | 100,6 % muy bien | 97,3 % bien |
| Wizardry Gaiden 2 - Curse of the Ancient Emperor (Japan) | DMG | 101,2 % muy bien | 97,9 % bien |
| Wizardry Gaiden 3 - Scripture of the Dark (Japan) | DMG | 101,1 % muy bien | 98,2 % muy bien |
| Wizards & Warriors Chapter X - The Fortress of Fear (USA/Europa) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Woody Woodpecker (Europa) | CGB | 100,3 % muy bien | 99,9 % muy bien |
| Woody Woodpecker Racing (USA) | CGB | 67,6 % limitado | 61,0 % limitado |
| World Beach Volley - 1992 GB Cup (Europa) | DMG | 101,5 % muy bien | 101,5 % muy bien |
| World Beach Volleyball 1991 GB Cup (Japan) | DMG | 101,5 % muy bien | 101,5 % muy bien |
| World Bowling (Japan) | DMG | 100,0 % muy bien | 98,5 % muy bien |
| World Cup '98 (Europa) | SGB | 100,0 % muy bien | 98,7 % muy bien |
| World Cup (Japan) | DMG | 100,1 % muy bien | 87,6 % jugable |
| World Cup Striker (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| World Cup USA '94 (Europa) | DMG | 100,0 % muy bien | 97,0 % bien |
| World Cup USA '94 (Japan) | DMG | 100,0 % muy bien | 97,0 % bien |
| World Ice Hockey (Japan) | DMG | 100,2 % muy bien | 97,4 % bien |
| World Soccer GB (Japan) | SGB | 100,0 % muy bien | 87,8 % jugable |
| Worm Visitor (Sachen 4-in-1 Vol. 5) (Unl) | DMG | 100,0 % muy bien | 99,9 % muy bien |
| Worms Armageddon (Europa) | CGB | 96,4 % bien | 97,7 % bien |
| WWF King of the Ring (Japan) | DMG | 100,0 % muy bien | 99,8 % muy bien |
| WWF Superstars (Japan) | DMG | 100,1 % muy bien | 98,2 % muy bien |
| WWF Superstars (USA/Europa) | DMG | 100,0 % muy bien | 98,1 % muy bien |
| WWF Superstars 2 (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| WWF Superstars 2 (USA/Europa) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| X - Xekkusu (Japan) | DMG | 100,2 % muy bien | 86,2 % jugable |
| X-Men - Wolverine's Rage (Europa) | CGB | 100,0 % muy bien | 99,7 % muy bien |
| Xenon 2 - Megablast (Japan) | DMG | 100,0 % muy bien | 99,4 % muy bien |
| Xtreme Wheels (Europa) | CGB | 99,6 % muy bien | 92,4 % bien |
| Yaiba (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Yaka Sekaishi (Japan) | DMG | 101,3 % muy bien | 101,0 % muy bien |
| Yakuman (Japan) | DMG | 100,1 % muy bien | 100,0 % muy bien |
| Yakyuuman (Japan) | DMG | 100,1 % muy bien | 100,0 % muy bien |
| Yamakawa Nihon (Japan) | DMG | 101,4 % muy bien | 101,2 % muy bien |
| Yannick Noah Tennis (Frankreich) | DMG | 100,0 % muy bien | 98,0 % muy bien |
| Yie Ar Kung Fu (V1.1) (Unl) | DMG | 100,0 % muy bien | 99,0 % muy bien |
| Yogi Bear in Yogi Bear's Goldrush (Europa) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Yojijukugo 288 (Japan) | DMG | 102,2 % muy bien | 101,7 % muy bien |
| Yoku Tsukawareru Eiken 2 Kyuu Level no Kaiwa Hyougen 333 (Japan) | DMG | 100,8 % muy bien | 100,4 % muy bien |
| Yoshi no Cookie (Japan) | DMG | 100,0 % muy bien | 98,9 % muy bien |
| Yoshi no Panepon (Japan) | SGB | 100,2 % muy bien | 97,6 % bien |
| Yoshi no Tamago (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Yu Yu Hakusho Dai-3-dan - Makai no Tobira Hen (Japan) | DMG | 100,0 % muy bien | 96,3 % bien |
| Yu-Gi-Oh - Dark Duel Stories (Europa) | CGB | 99,9 % muy bien | 99,9 % muy bien |
| Yu-Gi-Oh - Das Dunkle Duell (Deutschland) | CGB | 99,9 % muy bien | 99,9 % muy bien |
| Yu-Gi-Oh - Duel des Tenebres (Frankreich) | CGB | 99,9 % muy bien | 99,9 % muy bien |
| Yu-Gi-Oh! Duel Monsters (Japan) | SGB | 100,2 % muy bien | 99,9 % muy bien |
| Yuu Yuu Hakusho (Japan) | DMG | 100,4 % muy bien | 90,9 % jugable |
| Yuu Yuu Hakusho - Ankoku Bujutsu Kai (Japan) | DMG | 100,0 % muy bien | 98,4 % muy bien |
| Yuu Yuu Hakusho - Makai Touitsu (Japan) | SGB | 99,8 % muy bien | 99,1 % muy bien |
| Z - The Miracle of the Zone (Japan) | SGB | 100,0 % muy bien | 99,9 % muy bien |
| Z Kai - Chuga Kueitango 1132 Translator (Japan) | DMG | 102,0 % muy bien | 102,0 % muy bien |
| Z Kai - Eigo Kobun 285 Translator (Japan) | DMG | 102,0 % muy bien | 102,0 % muy bien |
| Z Kai - Etan 1500 Translator (Japan) | DMG | 102,0 % muy bien | 101,9 % muy bien |
| Z Kai - Jukugo 1017 Translator (Japan) | DMG | 102,4 % muy bien | 102,4 % muy bien |
| Z Kai - Kyukyoku no Kobun Tango (Japan) | DMG | 100,9 % muy bien | 100,9 % muy bien |
| Zankurou Musouken (Japan) | SGB | 99,9 % muy bien | 99,4 % muy bien |
| ZAS (Japan) | DMG | 100,0 % muy bien | 99,2 % muy bien |
| Zelda no Densetsu - Yume o Miru Shima (Japan) | DMG | 100,2 % muy bien | 100,2 % muy bien |
| Zelda no Densetsu - Yume o Miru Shima (Rev 1) (Japan) | DMG | 100,2 % muy bien | 100,2 % muy bien |
| Zen - Intergalactic Ninja (Europa) | DMG | 100,0 % muy bien | 99,3 % muy bien |
| Zen-Nippon Pro Wrestling Jet (Japan) | SGB | 100,1 % muy bien | 99,9 % muy bien |
| Zerd no Densetsu (Japan) | DMG | 100,1 % muy bien | 100,1 % muy bien |
| Zerd no Densetsu 2 - Xerd!! Gishin no Ryouiki (Japan) | DMG | 100,7 % muy bien | 99,5 % muy bien |
| Zettai Muteki Raijinou (Japan) | DMG | 100,6 % muy bien | 100,3 % muy bien |
| Zidane Football Generation (Europa) | CGB | 71,1 % limitado | 60,3 % limitado |
| Zipball (Sachen 4-in-1 Vol. 9) (Unl) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Zoids Densetsu (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |
| Zoo Block (Sachen) | DMG | 100,0 % muy bien | 99,7 % muy bien |
| Zool (Europa) | DMG | 100,0 % muy bien | 99,2 % muy bien |
| Zoop (Japan) | DMG | 100,0 % muy bien | 100,0 % muy bien |

</details>

### No compatible

- **Game Boy Camera / Pocket Camera** (tipo de cartucho $FC): la cámara guarda sus 30 fotos en 128 KB de RAM
  del cartucho, cuatro veces lo que Satoru tiene para la RAM del cartucho, y la GBA no tiene cámara. Las tres
  ROMs de la cámara arrancan (su velocidad en la lista de arriba está medida), pero hacer y guardar fotos no
  funciona.

### Problemas conocidos: cuidado con los ajustes incorrectos

Algunos ajustes del menú cambian precisión o velocidad por otra cosa. Mal puestos, un juego parece roto o
lento aunque Satoru lo ejecuta bien con los valores por defecto:

- **Completa, fps: 60 o 30** (por defecto *Auto*): la pantalla completa dibuja entonces cada imagen o una de
  cada 2 por software. Los juegos con mucho desplazamiento van mucho más lentos: Pokémon Prism al caminar va
  a un 75 % con 60 y al 97 % con Auto. Deja *Auto* mientras un juego no sea lo bastante rápido.
- **VSync: NO** (también con **L+Start**): el juego va tan rápido como puede, normalmente demasiado. *LENTO*
  reduce la velocidad a la mitad. L+Start otra vez, o *SI* en el menú.
- **Doble velocidad: Media**: los juegos GBC en doble velocidad reciben solo la mitad del tiempo de CPU y
  pueden ir más lentos.
- **Hack lineas LCD: Bajo/Medio/Alto**: los bucles de espera terminan antes, menos exacto. Solo para juegos
  que lo necesitan.
- **EWRAM: Rapida**: se cuelga en GB Micro, DS y DS Lite.

Si un juego se comporta de forma extraña, compara primero estos ajustes con los valores por defecto.

### Aún sin probar en hardware real: se agradecen comentarios

Estas partes funcionan en las pruebas con emulador, pero nadie las ha probado todavía en una GBA:

- **Multiboot** (el mosaico MBoot del menú: Satoru y el juego enviados a una segunda GBA por cable link)
  con el nuevo menú de mosaicos.
- **Guardado batteryless** (`satoru_batteryless_carts.gba`): la escritura de la partida en la ROM flash del cartucho.

Si pruebas alguna de ellas, dinos por favor en un
[issue de GitHub](https://github.com/Excalica/Satoru/issues) si funciona, con tu consola y tu cartucho.

## Compilación

- Instala devkitPro con las herramientas de GBA (devkitARM); en Windows usa la shell MSYS2 de devkitPro.
- `make` en este directorio genera `satoru.gba` (el emulador) y `satoru.elf` (con símbolos de depuración).

| Comando | Salida | Para | Diferencia |
|---|---|---|---|
| `make` | `satoru.gba` | todos los cartuchos | |
| `make VARIANT=ezo` | `satoru_ezo.gba` | EZ-Flash Omega | reloj supuesto en vez de detectado; los ajustes no se guardan al cerrar el menú ni con Salir (Reiniciar sí los guarda) |
| `make VARIANT=ezode` | `satoru_ezode.gba` | EZ-Flash Omega Definitive Edition | reloj supuesto; vibración a través del cartucho |
| `make VARIANT=everdrive` | `satoru_everdrive.gba` | EverDrive GBA | reloj supuesto |
| `make VARIANT=rumble` | `satoru_rumble.gba` | cartuchos con vibración por GPIO | vibración también por el pin GPIO 3 |
| `make VARIANT=batteryless_carts` | `satoru_batteryless_carts.gba` | cartuchos repro con SRAM pero sin pila | la partida se guarda también en la flash ROM (ver Guardado); solo este build tiene ese código |
| `make VARIANT=superchis` | `satoru_superchis.gba` | SuperChis / SuperCard con SuperFW | **build de prueba**: como el build estándar (reloj detectado), pero *Acceso ROM* se queda siempre en *Normal*: la memoria de la SuperCard es demasiado lenta para los ciclos de espera rápidos |

La cabecera de la ROM tiene el título `SATORU` y, en todos los builds, el código de juego `SATR` (hasta
v0.9-rc1: `GMBC`, el código de Goomba Color, y `RTCX` en el build EverDrive).

`make GAMECODE=XXXX` establece otro código de juego (4 caracteres; la salida se llama entonces
`satoru_XXXX.gba`). Los flashcarts y emuladores pueden elegir el tipo de guardado según el código de
juego, y la ROM no tiene otro marcador de tipo de guardado por el que reconocerlo. Así que prueba primero
tu propio código en tus propios cartuchos (guardar, apagar, encender; también un juego con 32 KB de RAM de
cartucho y Pokémon Cristal japonés) y elige un código que no use ningún juego comercial de GBA.

### Crear una ROM jugable

Una ROM jugable es el emulador con una ROM de Game Boy añadida al final:

    cat satoru.gba game.gbc > game.gba

En Windows: `copy /b satoru.gba + game.gbc game.gba`.

Sin línea de comandos: Satoru-Multi-Patcher, el programa que se llamaba ROM builder (Windows con ventana, Linux y macOS; en las descargas de cada
versión) crea la ROM, también con varios juegos y nombres con espacios. También parchea ROMs (IPS, EBP, BPS, UPS, xdelta, BDF, APS, RUP, PPF, Star Rod; un segundo parche encima, p. ej. la
traducción de un hack) y convierte partidas entre Satoru y otros emuladores, flash carts y lectores de cartuchos.
Detalles: [tools/multipatcher/README.md](tools/multipatcher/README.md).

`make` también lo hace, incluso para varios juegos con un menú de selección:

    make path/to/game.gbc [OUT=name.gba]                # -> game.gba
    make game1.gbc game2.gb game3.gbc [OUT=name.gba]    # -> compilation.gba

Una ROM con la cabecera de 512 bytes de una copiadora delante se reconoce y arranca como sin ella
(también cuando la carga el menú de un cartucho flash). Cada ROM se rellena o se recorta al tamaño de su cabecera; el resultado debe caber en 32 MB. Renombra
antes los archivos con espacios en el nombre.

## Partidas

Satoru guarda todo en el guardado de la GBA (SRAM del flashcart o del emulador): estados guardados y la
RAM de cartucho de cada juego, comprimidos con LZO e identificados por una suma de comprobación de los primeros 16 KB de la ROM.

| RAM de cartucho del juego | SRAM de GBA de 64 KB | SRAM de GBA de 32 KB |
|---|---|---|
| hasta 8 KB | escritura directa | escritura directa |
| 32 KB | escritura directa, si los estados guardados y las demás partidas caben en los primeros 32 KB | se empaqueta al abrir el menú (Select+L) y con el autoguardado cuando el juego desactiva la RAM del cartucho |
| 64 KB (MBC30) | modo propio, ver arriba | no compatible |

**SuperChis / SuperCard (SuperFW)**: aún no probado en hardware. SuperFW guarda la partida en la SRAM del
cartucho y la escribe en la tarjeta SD (como `.sav` de 128 KB) con *Save to SD* en su menú dentro del
juego o con *Direct-Save*; revisa sus ajustes para que la partida llegue a la tarjeta SD. Se agradecen
los informes.

**EZ-Flash Omega Definitive Edition**: guarda en FRAM; espera unos diez segundos después de guardar antes
de apagar.

**mGBA** da a los juegos de GBA 32 KB de SRAM. Para 64 KB: Tools -> Game Overrides -> tipo de guardado
"SRAM 64kB (bootlegs only)", o en `~/.config/mgba/config.ini` (`[override.GMBC]` para los builds hasta
v0.9-rc1):

    [override.SATR]
    savetype=SRAM512

### Transferir partidas

    python3 tools/satorusave.py list   SATORU.sav [GAME.gbc ...]
    python3 tools/satorusave.py export SATORU.sav GAME.gbc GAME.sav
    python3 tools/satorusave.py import SATORU.sav GAME.gbc GAME.sav [--delete-states]

La herramienta necesita la ROM del juego y crea `SATORU.sav.bak` al importar (con `--out NUEVO.sav` escribe
en su lugar un archivo nuevo). En cartuchos con reloj, la exportación escribe también el bloque del reloj y
la importación lo adopta (`--no-clock` lo desactiva).

Sin Python: la pestaña *Saves* de Satoru-Multi-Patcher hace lo mismo.

## Pruebas

`tools/gbtest` ejecuta Satoru sin interfaz en libmgba (preparación: `tools/gbtest/build.sh`,
`tools/gbtest/fetch_roms.sh`):

- `runtests.py`: las colecciones de ROMs de prueba; `diffruns.py` compara dos ejecuciones, incluido el
  tiempo de CPU.
- `gametests.py`: juegos reales frente a pantallas grabadas y el núcleo de Game Boy de mGBA.
- `savetest.py`, `satorusave_test.py`, `rtctest.py`, `mbc30test.py`: partidas a través de reinicios,
  estados guardados y el menú, el reloj MBC3 y el modo MBC30.
- `testroms/sgbattr/sgbattr.py`: áreas de color SGB frente al núcleo SGB de mGBA.
- `stackcheck.py`: margen de pila en la IWRAM. `profile.py`: en qué se va el tiempo de CPU.

Detalles en [tools/gbtest/README.md](tools/gbtest/README.md) y [AGENTS.md](AGENTS.md) (en inglés).

## Licencia

Satoru se basa en proyectos anteriores (citados abajo): Goomba, Goomba Color, Jagoomba Color y MiGoomba. Su
código no tiene licencia: todos los derechos sobre él siguen siendo de sus autores (FluBBa, Dwedit, Jaga y los
colaboradores de Jagoomba Color, Michele Primavera). Satoru no licencia ese código, y la GPL de abajo no lo
cubre. Satoru contiene además código de flash del fork de Goomba Color de Lesserkuma (build batteryless),
usado con permiso; la GPL de abajo tampoco lo cubre.

Los cambios propios de Excalica son Copyright (C) 2026 Excalica. Son software libre: puedes redistribuirlos
y/o modificarlos según los términos de la GNU General Public License publicada por la Free Software
Foundation, ya sea la versión 2 de la licencia o (a tu elección) cualquier versión posterior
(GPL-2.0-or-later). Se distribuyen SIN NINGUNA GARANTÍA; consulta [LICENSE](LICENSE) para más detalles (texto
original en inglés, el único vinculante).

miniLZO está bajo la GPL (`src/minilzo.107/COPYING`); las demás partes de terceros citadas abajo conservan
sus propias licencias.

---

Herramientas utilizadas: Claude Code

Basado en el trabajo de:
- **FluBBa** – Goomba, el emulador de Game Boy original para GBA: http://goomba.webpersona.com/
- **Dwedit** – Goomba Color: https://www.dwedit.org/gba/goombacolor.php
- **Jaga (EvilJagaGenius)** – Jagoomba Color, fork de Goomba Color (código del 2019-05-04):
  https://github.com/EvilJagaGenius/jagoombacolor
- Contribuciones a Jagoomba Color de **Minucce** (ensamblador ARM), **Sterophonick** (mejoras de código,
  kernel Simple para EZ-Flash Omega), **EZ-Flash** (código de sus builds de Goomba Color), **Nuvie**
  (guardar el tipo de Game Boy por juego), **Radimerry** (correcciones para Metal Gear Solid: Ghost
  Babel, Faceball 2000, Super Mario Land DX) y **Therealteamplayer** (paleta en escala de grises por
  defecto para juegos de GB; desde v0.14a los juegos de Game Boy arrancan con una paleta de color, ver
  Imagen)
- **Michele Primavera (michyprima)** – MiGoomba, fork de Jagoomba Color con correcciones de CPU, gráficos,
  mappers y guardado, y las herramientas de prueba de `tools/gbtest`: https://github.com/michyprima/migoomba
- **Michele Primavera (michyprima)** – Maelle, un emulador para Wii U que vibra cuando un juego activa el pin GPIO 3;
  la rutina para ello (`make VARIANT=rumble`) procede del build de MiGoomba para Maelle: https://github.com/michyprima/Maelle
- **Lesserkuma** – guardado sin pila en Goomba Color (detección y escritura de la flash en cartuchos
  repro, en `make VARIANT=batteryless_carts`): https://github.com/lesserkuma/goombacolor
- **Endrift** – mGBA, en el que se basan las herramientas de prueba y con cuya tabla de paletas SGB se
  comprobó la de Satoru: https://mgba.io/
- **Lior Halphon (LIJI32)** – SameBoy, la tabla del Super Game Boy con los juegos que tienen paleta propia
  y el reconocimiento por título (licencia Expat): https://github.com/LIJI32/SameBoy
- **Sindre Aamås y el equipo de libretro** – Gambatte (libretro), la lista de recomendaciones de paletas
  SGB de Nintendo Power (GPLv2): https://github.com/libretro/gambatte-libretro
- **Nintendo Power** (revista, números #62-#83) – las recomendaciones originales de paletas SGB
- **gbdev** – Pan Docs, referencia para la tabla de colores de la Game Boy Color (solo juegos de
  Nintendo): https://gbdev.io/pandocs/
- **Markus F.X.J. Oberhumer** – miniLZO, compresión de las partidas (GPL, ver `src/minilzo.107/COPYING`):
  http://www.oberhumer.com/opensource/lzo/
- **c-sp** – colección de ROMs de prueba de Game Boy: https://github.com/c-sp/game-boy-test-roms
- **aaaaaa123456789** – rtc3test (prueba del reloj MBC3): https://github.com/aaaaaa123456789/rtc3test
- **pret** – desensamblados de Pokémon Oro/Plata/Cristal, referencia para el comportamiento del reloj:
  https://github.com/pret/pokecrystal
