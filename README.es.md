# Satoru

<p align="center">
  <img src="docs/satoru_logo.png" alt="Satoru" width="92">
</p>
<p align="center">
  <b>Sitio web: <a href="https://satoru-emu.org/es/">satoru-emu.org</a></b><br>
  Funciones, lista de juegos de la prueba de tres fases, descargas para cada cartucho y el vídeo del recorrido, en cinco idiomas.
</p>

> [!CAUTION]
> **EverDrive GBA Pro:** por ahora no actives Tilt para Satoru en el EverDrive. Dañaría las partidas guardadas. Habrá un build aparte para el EverDrive GBA Pro.

[English](README.md) | [Deutsch](README.de.md) | **Español** | [Français](README.fr.md) | [Italiano](README.it.md)

**Versión actual: Satoru v1.01** – [notas de la versión](RELEASE_NOTES.md#español) (English, Deutsch, Español, Français, Italiano)

Transparencia: Satoru se desarrolla con ayuda de herramientas de IA bajo la dirección y revisión del desarrollador – véase [uso de IA](AI_USAGE.md#español).

Satoru es un emulador de Game Boy y Game Boy Color para Game Boy Advance, versión 1.01. El objetivo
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
| Blargg | 2/9 |
| Mooneye Test Suite | 48/112 |
| Mooneye (wilbertpol) | 17/116 |
| GBMicrotest | 138/513 |
| SameSuite | 3/78 |
| AGE | 1/47 |
| Mealybug Tearoom | 1/35 |
| cgb-acid2 / dmg-acid2 | 0/2 |
| MBC3 tester | 1/1 |
| rtc3test (reloj MBC3) | 1/3 |
| **Total** | **212/916** |

Medido con v1.01 (212/916). v0.12a a v0.9-rc1: 206/916; desde entonces también pasan intr_timing (Mooneye y wilbertpol), ei_delay_halt (SameSuite) y ei-halt (AGE) (v0.91-rc1 y v0.99-rc1: 210/916), desde v0.99-rc1 halt_bug (Blargg) (v1.0: 211/916) y desde v1.0 div_write_trigger (SameSuite).

Blargg cpu_instrs y halt_bug se superan. La mayoría de las demás pruebas necesitan una temporización exacta al ciclo
dentro de una línea, que Satoru no emula en favor de la velocidad. En rtc3test se superan todas las
comprobaciones lógicas; el tic mide un segundo como 992,5 ms
(v1.0: 985,3 ms) porque los temporizadores se actualizan una vez por línea.

**Juegos**: 224 juegos de Game Boy y Game Boy Color (también hacks como Pokémon Prism) se ejecutaron 10.000
fotogramas cada uno en modo normal y en pantalla completa con un plan de botones fijo, junto al núcleo de
Game Boy de mGBA. Ninguno se cuelga. Velocidad en modo normal: 94 % de media, 153 juegos al 95 % o más, 23
por debajo del 80 %; en pantalla completa, 81 % de media. Los más lentos son juegos hi-colour: The Fish
Files 57 %, Deadly Skies 57 %, The New Addams Family 60 %, Alone in the Dark: The New Nightmare 67 %.
Pokémon Polished Crystal recorrió 83 escenarios de hasta 60.000 fotogramas (unas 21 horas de juego por
modo): 98 % de media en modo normal, 89 % en pantalla completa; las partidas que guardó cargan en mGBA.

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

### Diferencias conocidas: colores de los sprites

- **Le Mans 24 Hours** y **Chiki Chiki Machine Mou Race**: algunos sprites se ven con otros colores que en
  una Game Boy Color (en Le Mans el coche es rojo en vez de naranja). Ambos juegos cambian las paletas de
  sprites línea a línea; Satoru las toma una vez por imagen. Por ahora solo puede cambiarse a costa de la
  velocidad de otros juegos (medido: 2–10 % más carga, p. ej. Keep the Balance, Vegas Games, Driver).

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
