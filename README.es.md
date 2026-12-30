<p align="center">
  <img src="docs/satoru_logo.png" alt="Satoru" width="92">
</p>
<h1 align="center">Satoru</h1>
<p align="center">
  <b>Emulador de Game Boy y Game Boy Color para Game Boy Advance</b><br>
  Versión 2.0a · funciona en hardware real desde cualquier flashcart
</p>
<p align="center">
  <a href="https://github.com/Excalica/Satoru/releases/latest"><b>Descarga</b></a> ·
  <a href="https://satoru-emu.org/es/">Sitio web</a> ·
  <a href="https://satoru-emu.org/es/games/">Lista de juegos</a> ·
  <a href="RELEASE_NOTES.md#español">Notas de la versión</a> ·
  <a href="https://youtu.be/r56jp-irHPw">Vídeo de la v2.0 (YouTube, 26 min)</a>
</p>
<p align="center">
  <a href="README.md">English</a> · <a href="README.de.md">Deutsch</a> · <b>Español</b> · <a href="README.fr.md">Français</a> · <a href="README.it.md">Italiano</a>
</p>

> [!CAUTION]
> **Satoru-Multi-Patcher v2.0a va con Satoru v2.0a.** Los dos tienen siempre el mismo número de versión, y una corrección lleva una letra detrás. Para v2.0 conserva Multi-Patcher 2.0, para v1.26 XMas el 1.61, para v1.20 y anteriores el 1.51. El traductor solo acepta los archivos del emulador de la v2.0a, así que crea de nuevo los juegos traducidos. Sus nombres terminan ahora en `-tl`, por ejemplo `Juego-tl.gba`. Ponle el nombre nuevo también a la partida (`Juego-tl.sav`).

> [!CAUTION]
> **EverDrive GBA Pro:** activa Tilt para Satoru en el EverDrive solo con el build experimental `satoru_v2.0a_everdrive_pro_tilt_experimental.gba`. Con cualquier otro build dañaría las partidas guardadas. Este build es experimental. Úsalo solo en el Satoru Multi-Patcher, y solo para los juegos con sensor de inclinación: Kirby Tilt 'n' Tumble (USA), Koro Koro Kirby (Japón) y Command Master (Japón).

> [!CAUTION]
> **SuperChis y SuperCard (SuperFW): esta versión solo se ha probado brevemente en hardware real (SuperChis Prime).** Haz antes una copia de tu tarjeta SD, por favor, y [cuéntanos](https://github.com/Excalica/Satoru/issues) qué funciona bien y qué no.
>
> **SuperChis y SuperCard (SuperFW): antes de cambiar de tarjeta SD o de modificar sus archivos en el PC, enciende la consola una vez y espera a que aparezca la lista de archivos de SuperFW.** Sin *Guardado-Directo*, tu última partida no está en el `.sav` hasta entonces.
>
> **SuperChis y SuperCard (SuperFW): ¿sustituyes un archivo anterior de Satoru por uno con el mismo nombre?** Ábrelo en SuperFW sin iniciarlo, pulsa R dos veces (*Opciones de parcheo*) y ejecuta *Patch-Engine*. Si no, SuperFW mete los parches antiguos en el archivo nuevo y la pantalla se queda en blanco. Vale también para un juego que hayas creado de nuevo. Con un nombre de archivo nuevo, SuperFW pregunta por sí mismo por los parches: responde **Sí**.
>
> **¿Ya jugabas con Satoru y en la tarjeta SD aún no hay un `.sav` con ese nombre?** Entonces tus partidas solo están en la memoria con pila del cartucho, y SuperFW la borra en el primer arranque normal. Pásalas antes a la tarjeta SD, con cada uno de tus archivos de Satoru, antes de iniciar uno de ellos como siempre:
> 1. Después de *Patch-Engine* (o de **Sí**), pon en *Opciones de parcheo* el *Tipo guardado* en *SRAM*. Pulsa L (*Opciones de carga*) y pon *Carga partida* en *Manual*. Puede que ahí ponga *Reset*, y eso borra tus partidas. Pon *Guardar partida* en *Al reiniciar*.
> 2. Pulsa L otra vez, elige *Cargar ROM de GBA* y sal de Satoru con *Salir*. SuperFW escribe el `.sav`.
> 3. Desde el siguiente arranque (*Tipo guardado: Guardado-Directo*) cada partida va sola a la tarjeta SD.

> [!CAUTION]
> **Si actualizas desde v1.1 o anterior: haz antes una copia de tu partida del GBA (.sav).** Desde v1.11, Satoru guarda la partida de cada juego con una clave nueva, para que los juegos con los mismos primeros 16 KB (Pokémon Oro/Plata, Rojo/Azul, Medarot Kabuto/Kuwagata …) tengan partidas propias. Una partida existente se adopta la primera vez que arranca su juego. Si dos de esos juegos compartían una partida en v1.1 (multi-ROM o Pogoshell), pasa al juego cuyo título está guardado en ella; el otro empieza sin partida. Después del primer arranque con v1.11 o posterior, v1.1 o anterior ya no encuentra estas partidas, así que no vuelvas atrás. Para pasar partidas de un lado a otro, usa Satoru-Multi-Patcher 1.4 o posterior (1.3 no encuentra las partidas de v1.11 o posterior).

El objetivo es una alta compatibilidad sin hacer más lenta la GBA: cada cambio se mide en tiempo de CPU.
La salida perfecta al píxel no es un objetivo. Satoru se basa en Goomba, Goomba Color, Jagoomba Color y MiGoomba
(ver [Créditos](#créditos-y-licencia)); la página [Familia Goomba](https://satoru-emu.org/es/goomba-family/) compara los cinco.

**Contenido:** [Inicio rápido](#inicio-rápido) · [Lo más destacado](#lo-más-destacado) · [Controles y menú](#controles-y-menú) · [Guardado](#guardado) · [Funciones](#funciones-en-detalle) · [Compatibilidad](#compatibilidad) · [Compilación](#compilación) · [Créditos y licencia](#créditos-y-licencia)

<p align="center">
  <a href="https://youtu.be/r56jp-irHPw"><img src="docs/satoru_v2.0_video.jpg" alt="El vídeo de Satoru v2.0 (26 minutos): ver en YouTube" width="480"></a>
</p>

## Inicio rápido

1. **Descarga** el build para tu cartucho desde la [última versión](https://github.com/Excalica/Satoru/releases/latest):

   | Archivo | Para |
   |---|---|
   | `satoru_v2.0a.gba` | todos los flashcarts |
   | `satoru_v2.0a_everdrive.gba` | EverDrive GBA |
   | `satoru_v2.0a_everdrive_pro_tilt_experimental.gba` | EverDrive GBA Pro con su sensor de inclinación para Kirby Tilt 'n' Tumble y Command Master, **experimental**: no probado en hardware |
   | `satoru_v2.0a_ezo.gba` | EZ-Flash Omega |
   | `satoru_v2.0a_ezode.gba` | EZ-Flash Omega Definitive Edition (vibración a través del cartucho) |
   | `satoru_v2.0a_ezo_plugin.gba`, `satoru_v2.0a_ezode_plugin.gba` | EZ-Flash Omega y Omega Definitive Edition, **solo como plugin** en el menú del cartucho, ver debajo de la tabla |
   | `satoru_v2.0a_rumble.gba` | cartuchos con vibración por el pin GPIO 3 |
   | `satoru_v2.0a_batteryless_carts.gba` | cartuchos repro con SRAM pero sin pila |
   | `satoru_v2.0a_superchis.gba` | SuperChis / SuperCard (SuperFW) |
   | `superfw-0.24-satoru-edition-chis.fw` | **solo** SuperChis (ChisCart): su firmware SuperFW con Satoru integrado, ver [abajo](#superfw-satoru-edition) |
   | `satoru-multi-patcher_2.0a_windows.zip`, `…_linux_x64`, `…_linux_arm64`, `…_macos_arm`, `…_macos_intel` (`.tar.gz`) | Satoru-Multi-Patcher para Windows, Linux y macOS, **para v2.0a** |
   | `Translator_Games.txt` | los 440 juegos con traducción, con su velocidad antes y después (en inglés, medida con v2.0) |
   | `Save_Times.txt` | cuánto tarda la partida de cada juego en estar en el cartucho (en inglés y alemán, medido con v2.0) |

   **Satoru como plugin en la EZ-Flash Omega o la Omega DE:** ¿un juego de 4 MB como Shantae muestra allí una pantalla en blanco? Entonces usa como plugin `satoru_v2.0a_ezo_plugin.gba` (Omega) o `satoru_v2.0a_ezode_plugin.gba` (Omega DE). Los dos son solo para eso, no para el Multi-Patcher. Copia el archivo en `/SYSTEM/PLUG` de la tarjeta SD, como `gbc.gba` para los juegos `.gbc` y otra vez como `gb.gba` para los `.gb`. Solo funciona con el kernel *SimpleLight*. Todos los pasos: [guía (en inglés)](docs/EZ-Flash_Plugin.md). [Cuéntanos](https://github.com/Excalica/Satoru/issues), por favor, si te funciona. Inicia Pokémon Cristal (Japón) solo como `.gba`, no como plugin: con el mismo archivo de guardado, el plugin sobrescribe la partida de la `.gba`.

2. **Añade tu juego.** Satoru-Multi-Patcher (Windows, Linux, macOS; en las descargas de la versión) crea la
   ROM jugable, también con varios juegos y un menú de selección con los nombres que elijas. De una carpeta entera con todas
   sus subcarpetas hace una ROM propia de cada juego. O añade el juego tú mismo:
   `copy /b satoru.gba + game.gbc game.gba` (Windows) o `cat satoru.gba game.gbc > game.gba`. Solo el Multi-Patcher puede añadir una [traducción](docs/Translator_Games.txt) que hace más rápido un juego. El nombre de una ROM así termina en `-tl`.
3. **Juega.** L+R abre el menú. Guarda en el juego como siempre, y lee [Guardado](#guardado) antes de apagar por primera vez.

<p align="center">
  <img src="docs/multipatcher_build.png" alt="Satoru-Multi-Patcher: crear ROM" width="200">
  <img src="docs/multipatcher_folder.png" alt="Satoru-Multi-Patcher: una carpeta entera" width="200">
  <img src="docs/multipatcher_patch.png" alt="Satoru-Multi-Patcher: parchear ROM" width="200">
  <img src="docs/multipatcher_saves.png" alt="Satoru-Multi-Patcher: partidas guardadas" width="200">
</p>

### SuperFW Satoru Edition

`superfw-0.24-satoru-edition-chis.fw` es una versión no oficial de [SuperFW](https://superfw.davidgf.net/) 0.24, el firmware de la
SuperChis, con Satoru v2.0a integrado: elige en SuperFW un archivo `.gb` o `.gbc` y se inicia en Satoru.

- **Solo para la SuperChis (ChisCart).** No la instales en ningún otro cartucho, tampoco en una SuperCard SD o Lite.
- **Probada solo brevemente en hardware real.** Haz antes una copia de tu tarjeta SD, por favor, y [cuéntanos](https://github.com/Excalica/Satoru/issues) qué funciona bien y qué no.
- Código fuente (GPL): [github.com/Excalica/superfw](https://github.com/Excalica/superfw/tree/satoru), rama `satoru`.

## Lo más destacado

- **Traductor**: Satoru-Multi-Patcher convierte en instrucciones de GBA las partes de un juego que más se ejecutan, a partir de tu propia ROM.
  Admite [440 juegos](docs/Translator_Games.txt); de media pasan del 87 al 97 % en pantalla completa y del 92 al 99 % en imagen normal.
  SuperChis y SuperCard leen un poco más despacio: de media, los juegos traducidos van allí entre 1 y 2 puntos porcentuales más lentos que con la versión estándar, y 8 juegos en vez de 4 están traducidos solo para pantalla completa.
- **Pantalla completa** en tres formatos (240x160, 4:3, 10:9), con doble búfer, dibujando solo las líneas que cambiaron.
- **Colores automáticos** para juegos de Game Boy, elegidos por juego como en un Super Game Boy; todas las paletas SGB,
  las paletas de juegos de la GBC y tres propias con un editor.
- **Super Game Boy**: bordes y áreas de color; tres bordes de Satoru en cada diseño del menú para los juegos que no tienen uno.
- **Las partidas sobreviven al apagado**: Satoru las pone por sí solo en el cartucho ([cuánto tarda](#guardado)); estados guardados;
  las partidas pasan a y desde otros emuladores y flashcarts.
- **Relojes**: reloj MBC3 completo (Pokémon Oro, Plata, Cristal), HuC-3 y TAMA5, con un menú de reloj.
- **Cartuchos especiales**: MBC6, juegos de inclinación MBC7 (Kirby Tilt 'n' Tumble), multicartuchos de Sachen, vibración.
- **Bucles de espera reconocidos** y saltados, así que muchos juegos van a velocidad completa en la GBA.
- **Varios juegos en una ROM** con menú de selección; Satoru-Multi-Patcher da a cada juego el nombre que quieras.
- **Menú** con casillas, cinco idiomas (English, Deutsch, Español, Français, Italiano) y once diseños.
- **Trucos**: una casilla del menú con trucos listos para 1430 versiones de juegos (códigos GameShark y Game Genie, integrados);
  Satoru reconoce el juego por sí solo y recuerda para cada juego lo que está activado.

## Controles y menú

| Botones en un juego | |
|---|---|
| L+R | abre el menú (B lo cierra); L+Select en su lugar si se elige en el menú *Botones* |
| R+Select / R+Start | guardado rápido / carga rápida: desactivados hasta activarlos en el menú *Guardar* / *Cargar* (última línea) |
| R+Derecha / R+Izquierda | modo de pantalla siguiente / anterior (Normal, Completa, Completa 4:3, Completa 10:9) |

Mientras solo L o solo R estén pulsados, el juego no ve Select ni Start; mientras R esté pulsado, tampoco Izquierda ni Derecha. En los juegos de inclinación (Kirby Tilt 'n' Tumble, Command Master) y con autodisparo «con R» no hay teclas de modo de pantalla: allí R es del juego. La velocidad (normal, sin límite de
fotogramas, cámara lenta) se cambia con *VSync* en el menú Opciones.

El menú principal son dos páginas de casillas: Izquierda/Derecha y Arriba/Abajo se mueven, A abre una casilla. En las
listas detrás de ellas, A o Derecha pasan un ajuste al siguiente valor, Izquierda al anterior. Los ajustes se guardan en
la partida. La fuente del menú no tiene diéresis ni acentos, así que se escriben sin ellos.

<details>
<summary><b>Todas las entradas del menú</b> (casillas, Imagen, Opcion, Rapidez)</summary>

<p align="center">
  <img src="docs/satoru_display.png" alt="Menú Pantalla de Satoru en inglés y alemán" width="640">
</p>

| Casilla | Función |
|---|---|
| Guardar, Cargar | estados guardados (varios por juego, en el guardado de la GBA). Satoru pregunta antes de que un estado sustituya una partida que no es la suya, y antes de borrar o sustituir un estado |
| Imagen | pantalla, colores y paletas, ver abajo |
| Paleta | la lista de paletas, abierta directamente |
| Botones | disparo automático para A y B (siempre o solo manteniendo R), intercambiar A y B; los botones que abren el menú (L+R o L+Select) |
| Opcion | otros ajustes, ver abajo |
| Rapidez | trucos de velocidad, ver abajo |
| Idioma | English, Deutsch, Espanol, Francais, Italiano |
| Modo GB | en qué Game Boy funciona un juego, ver abajo |
| SRAM | las partidas del guardado de la GBA; Select borra una |
| Trucos | códigos GameShark y Game Genie listos para el juego en marcha, hasta 16 a la vez, guardados por juego; los juegos traducidos no tienen |
| Reloj | solo juegos con reloj (MBC3, HuC-3, TAMA5): cambiarlo campo a campo, tomar el reloj del cartucho GBA, +1 hora/día/semana, poner a 0; nada llega al juego antes de *Guardar*; *Usar reloj del GBA: SI / NO* |
| Dormir | modo de reposo de la GBA; Start+Select la despierta (no en consolas con pantalla IPS o modificación de LED: puede que los botones no las despierten) |
| Reset | reinicia el juego (con varios juegos: vuelve a la selección) |
| Salir | vuelve al menú del flashcart en los cartuchos que lo admiten; si no, Satoru arranca de nuevo |
| Credito | las personas y proyectos en los que se basa Satoru |

| Imagen | Función |
|---|---|
| Paleta | para juegos de Game Boy: automática, o elegida a mano y guardada por juego; Izquierda/Derecha pasan de página; *Propia 1-3* son tuyas (A las edita: fondo, sprites 1, sprites 2, cuatro colores cada uno) |
| Gamma | brillo de los colores |
| Colores GBC: GBA / LCD GBC | vivos, o como los muestra la pantalla de la GBC. En los juegos que cambian sus colores de fondo dentro de la imagen (Lucky Luke, imágenes hi-colour), LCD GBC solo cambia los sprites: es a propósito, convertir los colores de cada línea costaría demasiado tiempo del GBA |
| Imagen: Normal / Completa / Completa 4:3 / Completa 10:9 | 160x144, 240x160, 213x160 o 177x160 |
| Completa, fps: Auto / 60 / 30 / 20 / 15 | cada cuánto dibuja un fotograma la pantalla completa; Auto: uno de cada 2, uno de cada 4 cuando el juego se retrasa |
| Completa, pal./linea: SI / NO | paletas que cambian de una línea a otra, también en pantalla completa (imágenes de alto color) |
| Paleta SGB num.: 0-3 | solo juegos SGB: 1-3 ponen la paleta SGB 1-3 en lugar de la paleta 0 |
| Borde Satoru: NO / 1 / 2 / 3 | uno de tres bordes para los juegos sin borde SGB (pantalla normal), dibujado para cada diseño del menú |
| Diseno | los colores del menú: Satoru, Berry, Indigo, Glacier, Arctic, Lime, Sunset, Onyx, Gold, Classic, Christmas (con nieve) |

| Opcion | Función |
|---|---|
| VSync: SI / NO / LENTO | esperar a la imagen de la GBA, ir sin freno o cámara lenta |
| Medidor FPS | fotogramas por segundo en pantalla |
| Autosuspension: 5min / 10min / 30min / NO | reposo tras ese tiempo sin pulsar nada (por defecto NO; déjalo en NO con pantalla IPS o modificación de LED) |
| Cargar estado auto | cargar el último estado guardado al iniciar el juego |
| Preguntar al cargar: SI / NO | preguntar antes de que un estado cargado en el menú o con R+Start sustituya una partida que no es la suya. Al arrancar con *Cargar estado auto*, Satoru pregunta siempre |
| Borde SGB auto | mostrar el borde de Super Game Boy del juego |
| Autoguardado: SI / NO | *NO*: los juegos cuya partida no se escribe directamente se guardan solo al abrir el menú, sin la breve pausa en el juego; los de Pokémon se guardan al momento de todos modos |

| Modo GB | Función |
|---|---|
| Modo: Gameboy Classic / Gameboy Color / Super Game Boy | *Gameboy Classic*: todos los juegos funcionan como Game Boy normal; los juegos que también funcionan en la Game Boy original usan entonces su código monocromo y suelen ir bastante más rápido, los juegos solo para Color muestran un aviso o nada. *Gameboy Color* (por defecto) y *Super Game Boy* eligen para los juegos que admiten ambos. Desde el siguiente inicio del juego (*Reset*). La línea *Orden* de abajo muestra lo que recibe un juego: *GBC > SGB > GB* significa Color si el juego lo admite, si no Super Game Boy, si no Game Boy normal |
| Identificar como GBA: Si / No | decir a los juegos de GBC que corren en una GBA (algunos añaden funciones o aclaran sus colores). *Si* desde el inicio en una GBA, *No* en una DS. A los juegos que se bloquean en una GBA (Pocket Music, Chee-Chai Alien) nunca se les dice |

| Rapidez | Función |
|---|---|
| Doble velocidad: Completa / Media | *Media*: los juegos de GBC a doble velocidad reciben solo la mitad del tiempo de CPU (menos tiempo de GBA, el juego puede ir más lento) |
| Hack lineas LCD: NO / Bajo / Medio / Alto | un bucle que consulta LY termina la línea al instante; las lecturas de STAT adelantan el tiempo. Menos exacto; se fija por juego en cada arranque, no se guarda |
| EWRAM (no Micro/DS): Normal / Rapida | RAM de trabajo de la GBA con 1 ciclo de espera en vez de 2 (unos % más rápido); falla en GB Micro, DS y DS Lite; no se guarda |
| Acceso ROM: Normal / Rapida | ciclos de espera más rápidos para el cartucho (2-10 % más rápido); *Rapida* desde el inicio en cartuchos que superan una prueba de lectura; no se guarda |

<p align="center">
  <img src="docs/satoru_designs.png" alt="Los once diseños del menú de Satoru" width="800">
</p>

<p align="center">
  <img src="docs/satoru_languages.png" alt="Menú de Satoru en inglés, alemán, español, francés e italiano" width="720">
</p>

</details>

## Guardado

> [!IMPORTANT]
> **Satoru guarda por sí solo, para eso no necesitas el menú.** Guarda en el juego como siempre. Donde hay sitio, Satoru escribe directamente en el cartucho. Si no, lo hace el *Autoguardado* (*Opción*, activado de fábrica), en algunos juegos con retraso.
>
> **Si quieres apagar enseguida o no estás seguro, espera a que el juego haya terminado de guardar y abre entonces una vez el menú de Satoru (L+R).** En cuanto se ven las casillas, la partida está en el cartucho. Si no hay sitio suficiente, Satoru te pregunta.

Cuánto tarda una partida en estar en el cartucho depende del juego y del sitio:

| Juego | Cartucho de 64 KB, menos de 28 KB ocupados | Cartucho de 64 KB a partir de 28 KB y cualquier cartucho de 32 KB, Autoguardado **activado** | los mismos cartuchos, Autoguardado **desactivado** |
|---|---|---|---|
| Partida de hasta 8 KB (la mayoría de los juegos) | al instante | al instante | al instante |
| Ediciones de Pokémon y Trading Card Game | al instante | en 0,5 segundos como máximo | igual |
| 151 juegos con retraso, al principio de [`Save_Times.txt`](docs/Save_Times.txt) | al instante | casi siempre tras unos 5 segundos, **espera 30 segundos** | **solo con el menú** |
| Todos los demás con partida de 32 KB | al instante | en menos de un segundo | **solo con el menú** |

- **[`Save_Times.txt`](docs/Save_Times.txt) recoge todos los juegos de la colección probada:** con su tiempo medido, como guardados al instante o sin partida propia.
- **Ocupado** significa: todas las partidas y todos los estados juntos. Con unos cuatro estados se llega a los 28 KB. A partir de ahí falta sitio para escribir 32 KB directamente. Si borras estados, vuelve a haber sitio.
- **¿Has abierto el menú demasiado pronto?** Si el juego aún estaba guardando, deja que termine y abre el menú otra vez.
- **No te fíes del mensaje del juego.** Survival Kids y Wario Land 3 dicen que la partida está guardada antes de que esté en el cartucho.
- **EverDrive GBA Pro con el sensor de inclinación activado** cuenta como cartucho de 32 KB.
- **Los estados** están en el cartucho en cuanto el menú ha terminado de guardarlos.

<details>
<summary><b>Excepciones, y cartuchos que necesitan un paso más</b></summary>

**Excepciones**

- **Juegos que usan su memoria todo el tiempo:** Arle no Bouken, Bakuten Shoot Beyblade, Data-Navi Pro Yakyuu, Hunter X Hunter - Hunter no Keifu, Power Pro GB (Rev 1), Robot Ponkottsu - Sun Version, Sangokushi 2, Yu-Gi-Oh! Monster Capsule GB y Zhong Zhuan Qi Bing. Aquí la partida puede llegar unos segundos más tarde a pesar del menú. Cierra el menú, juega diez segundos más y ábrelo otra vez antes de apagar.
- Arle no Bouken: sin el menú puede tardar más de un minuto. Bakuten Shoot Beyblade y Sangokushi 2 necesitan casi 30 segundos en el peor de los casos.
- Pokémon Rojo, Verde y Azul (Japón) en cartuchos de 32 KB y en SuperChis y SuperCard, y Pokémon Verde (EE. UU.) en cartuchos de 32 y 64 KB y en SuperChis y SuperCard: apaga solo cuando el mensaje de guardado haya **desaparecido**.
- Pokémon Puzzle Challenge y Pokémon de Panepon: una partida interrumpida está en el cartucho tras un segundo más o menos, también con el Autoguardado desactivado.
- Pokémon Cristal (Japón) necesita un cartucho de 64 KB para él solo y no tiene estados.
- Game Boy Wars 3: la partida guardada se pierde tras el primer turno del enemigo. El menú tampoco lo evita.
- Chou Gals!: un correo guardado en el juego borra partes de tu perfil.

**¿Tu cartucho necesita un paso más?**

- EZ-Flash Omega DE: espera otros diez segundos antes de apagar.
- SuperChis y SuperCard (SuperFW): responde **Sí** a la pregunta de SuperFW *No se han encontrado parches para este ROM, ¿quieres generarlos?* Satoru escribe entonces cada partida directamente en la tarjeta SD (*Guardado-Directo*) mientras sigues jugando. Antes de apagar, abre un momento el menú de Satoru: en cuanto ves las casillas, la partida está en la tarjeta SD. O espera un minuto después de guardar.
  - Los juegos de rol de Pokémon se detienen un momento al guardar, casi siempre menos de un segundo. A cambio, la partida ya está en la tarjeta SD cuando el juego dice que ha guardado. Excepción: las ediciones citadas arriba, Rojo, Verde y Azul (Japón) y Verde (EE. UU.).
  - Algunos juegos van un poco más lentos durante unos segundos después de guardar.
  - Con **No**, la partida llega a la tarjeta SD al salir de Satoru con *Salir*, o la próxima vez que enciendas la consola con la misma tarjeta.
  - Con *Guardado-Directo*, el menú de SuperFW (L+R+Start) no se abre en Satoru. Usa los estados guardados de Satoru.
  - Si Satoru dice *No guardado!*, no apagues la consola: elige *Salir* dos veces y después, en SuperFW, el archivo `.sav` y *Escribir SRAM a sav*.
- Cartuchos repro sin pila: Satoru pregunta si debe guardar al abrir y al cerrar el menú. Responde con A.

</details>

## Funciones en detalle

<details>
<summary><b>Imagen</b></summary>

- **Pantalla completa** (*Completa*, *Completa 4:3*, *Completa 10:9*) se dibuja por software en un mapa de bits, con
  doble búfer (con la frecuencia automática casi sin imágenes partidas); solo se vuelven a dibujar las líneas que cambiaron. Velocidad por juego:
  [satoru-emu.org/es/games](https://satoru-emu.org/es/games/).
- **Colores automáticos para juegos de Game Boy**, como en un Super Game Boy real: la paleta propia del SGB para el
  juego (26 títulos, reconocidos por el título de la cabecera, así que todas las versiones y regiones), si no la
  recomendada por Nintendo Power (21 títulos), si no la paleta de Game Boy Color del juego (solo juegos de Nintendo,
  como en una GBC), si no la paleta estándar 1-A del SGB. Los juegos con colores SGB propios los envían ellos mismos.
  Una paleta elegida a mano sustituye a la automática y se guarda para los últimos 8 juegos.
- **Áreas de color del Super Game Boy** (ATTR_BLK, ATTR_LIN, ATTR_DIV, ATTR_CHR) en fondo, ventana y sprites;
  las áreas de color, paletas y bordes enviados por la VRAM (ATTR_TRN, PAL_TRN, CHR_TRN, PCT_TRN) se leen donde
  está desplazada la imagen. Las peticiones multijugador (MLT_REQ) cambian de mando como en el SGB.
- Paletas y sprites por línea para juegos DMG y GBC; los sprites alargan el modo 3; las escrituras en las paletas de
  fondo durante el modo 3 se ignoran, como en el hardware (LEGO Racers). Varias DMA de OAM en un mismo fotograma
  muestran sus sprites por franjas (Moorhuhn 2).

</details>

<details>
<summary><b>Cómo funciona el guardado</b></summary>

- **Las partidas sobreviven al apagado**: la RAM del cartucho del juego en marcha se escribe directamente en la SRAM
  de la GBA (siempre hasta 8 KB, 32 KB con 64 KB de SRAM de GBA). Si no, un autoguardado empaqueta la partida en
  cuanto el juego desactiva la RAM del cartucho tras escribir, como hace Pokémon después de guardar. Un juego que
  escribe sin parar (Telefang en su mapa) o que nunca la desactiva (Survival Kids) también se guarda, casi siempre
  tras unos 5 segundos; los datos que no dejan de cambiar, cada 30 a 60 segundos. Lo que eso significa para ti:
  [Guardado](#guardado).
- Todo se guarda en el guardado de la GBA: estados guardados y la RAM de cartucho de cada juego, comprimidos con LZO
  e identificados por una suma de comprobación de los primeros 16 KB de la ROM y su título en la cabecera, así que
  los juegos que solo difieren más adelante (Pokémon Oro y Plata) conservan sus propias partidas. Los menús de
  guardado muestran cada entrada con el nombre del juego en la lista de juegos (si no, su título en la cabecera) y
  marcan con `*` las del juego en curso.

  | RAM de cartucho del juego | SRAM de GBA de 64 KB | SRAM de GBA de 32 KB |
  |---|---|---|
  | hasta 8 KB | escritura directa | escritura directa |
  | 32 KB | escritura directa, mientras los estados y las partidas no ocupen juntos más de unos 28 KB; si no, con el autoguardado | se empaqueta al abrir el menú y con el autoguardado |
  | 64 KB (MBC30) | modo propio, ver abajo | no compatible |

- **Pokémon Cristal japonés** (MBC30, 64 KB de RAM de cartucho) usa la propia SRAM de 64 KB de la GBA: solo cuando es
  el único juego de la ROM y no hay otras partidas en la SRAM. No tiene estados guardados, y los ajustes y el
  reloj configurado solo duran hasta el apagado.
- **Cartuchos repro sin pila** (`satoru_batteryless_carts.gba`) guardan la SRAM también en la flash ROM del cartucho
  y la copian de vuelta al encender. Se escribe al abrir o cerrar el menú (A sí, B no), tras un guardado rápido
  y en Suspender, Reiniciar y Salir, solo si algo cambió. Select+Arriba+B al encender arranca
  sin la partida.
- **Transferir partidas** entre Satoru y partidas normales de Game Boy (cartuchos reales, EverDrive GB, emuladores),
  con el reloj MBC3: la página *Saves* de Satoru-Multi-Patcher, o

      python3 tools/satorusave.py list   SATORU.sav [GAME.gbc ...]
      python3 tools/satorusave.py export SATORU.sav GAME.gbc GAME.sav
      python3 tools/satorusave.py import SATORU.sav GAME.gbc GAME.sav [--delete-states]

- **mGBA** da a los juegos de GBA 32 KB de SRAM. Para 64 KB: Tools -> Game Overrides -> tipo de guardado "SRAM 64kB
  (bootlegs only)", o `[override.SATR]` `savetype=SRAM512` en `~/.config/mgba/config.ini`.

</details>

<details>
<summary><b>Relojes, mappers y CPU</b></summary>

- **Reloj MBC3** (Pokémon Oro, Plata, Cristal, hacks como Prism): se puede ajustar y detener, con los acarreos del
  hardware real, contador de días de 9 bits y bit de desbordamiento; funciona con el tiempo emulado y arranca desde
  el reloj del cartucho de GBA. Lo que un juego ajusta se conserva en la partida, más el tiempo transcurrido.
- **Pokémon Oro, Plata, Cristal** y los hacks basados en ellos (Crystal Clear, Polished Crystal, Prism) suman al
  reloj una hora de inicio guardada en su partida. *Tomar el reloj del GBA* en el menú del reloj la tiene en
  cuenta: el juego muestra después la hora y el día de la semana del GBA (el contador de días avanza hasta 6
  días). Úsalo dentro del juego, con la partida cargada. Prism muestra una fecha: también coincide si la fecha
  del GBA es posterior al día en que se empezó la partida y como mucho 511 días después; si no, solo la hora.
- **HuC-3** y **TAMA5** (Tamagotchi 3) con sus relojes.
- **Mappers**: MBC1 (modo 1, MBC1M), MBC2 con RAM integrada, MBC3, MBC30, MBC5 (también más de 4 MB), HuC-1,
  HuC-3, TAMA5, multicartuchos de Sachen (4B-001 a 4B-009, 8-in-1, 31-in-1; inician su propio menú), Rocman X
  Gold, Digimon 2/4 (Unl), Li Cheng (Tezhong Budui 2 – Jidi), cabeceras ROM-only con tamaño (Final Robot).
- **MBC7** (Kirby Tilt 'n' Tumble, Command Master): acelerómetro y EEPROM. La cruceta inclina la Game Boy,
  B da un golpe, manteniendo R el juego recibe la cruceta (Command Master: al revés).
- **MBC6** (Net de Get): dos ventanas de ROM y dos de RAM; su flash se lee vacía.
- **CPU y temporización**: bug de HALT, EI;DI, despacho de interrupciones según IE, los opcodes ilegales cuelgan la CPU,
  registros como tras la ROM de arranque de la GBC; interrupción del temporizador en la línea siguiente, DIV sigue
  contando dentro de la línea; interrupción STAT de HBlank en el HBlank de la línea (barra de estado de Rayman 2), ninguna mientras LY=LYC mantiene la señal alta;
  DMA de HBlank con los bancos de su inicio.
- **Bucles de espera** que consultan LY, STAT, HRAM, el joypad o un HDMA en curso, bucles de retardo en cada banco
  de ROM, esperas que cuentan sus pasadas en la RAM, bucles sin fin que solo remueven un byte de RAM y muchas
  esperas propias de cada juego terminan la línea al instante en vez de ejecutarse instrucción a instrucción. Las
  series de escrituras de paleta de fondo (imágenes hi-colour) se hacen de una vez.
- **Sonido** por los propios canales de sonido de Game Boy de la GBA, muestreados a 262 kHz.

</details>

## Compatibilidad

**Juegos**: la velocidad y la imagen de Satoru se prueban con toda la colección de Game Boy y Game Boy Color, junto
al núcleo de Game Boy de mGBA. Los resultados de cada juego, en pantalla normal y completa, están en el sitio web:
**[satoru-emu.org/es/games](https://satoru-emu.org/es/games/)**.

**ROMs de prueba** ([c-sp/game-boy-test-roms](https://github.com/c-sp/game-boy-test-roms) v7.0, sin interfaz en
mGBA): **214/916** con v2.0a, igual que con v2.0. Blargg cpu_instrs y halt_bug se superan; la mayoría de las demás pruebas necesitan una
temporización exacta al ciclo dentro de una línea, que Satoru omite en favor de la velocidad.


<details>
<summary>Resultados por colección</summary>

| Colección | superados |
|---|--:|
| Blargg | 2/9 |
| Mooneye | 48/112 |
| Mooneye (wilbertpol) | 17/116 |
| GBMicrotest | 138/513 |
| SameSuite | 5/78 |
| AGE | 1/47 |
| Mealybug | 1/35 |
| acid2 | 0/2 |
| MBC3 tester | 1/1 |
| rtc3test | 1/3 |

</details>

### Problemas conocidos

<details>
<summary><b>Todos los fallos conocidos de la v2.0a</b></summary>

- *Guardado*: en 151 juegos pasan unos segundos hasta que la partida está en el cartucho, igual que en v1.26. Qué puedes hacer y qué excepciones hay está más arriba, en [Guardado](#guardado), y el tiempo de cada juego en `Save_Times.txt`.
- *Pantalla completa*: algunos juegos todavía muestran imágenes partidas en movimientos rápidos, más a menudo con la frecuencia fija en 60 que con la automática. En NBA Hoopz faltan por momentos los sprites que parpadean. En Lucky Luke el héroe sale en pedazos un instante después de un golpe, y en Alien vs Predator el Predator cuando cambia de postura. Dracula Densetsu II y Puyo Wars muestran partes del fondo (las montañas, las cartas azules) solo en uno de cada dos fotogramas: con la frecuencia automática faltan, con la frecuencia fija en 60 están.
- *Imagen normal*: Cross Country Racing e It's a World Rally: la carretera tiene franjas (en pantalla completa es correcta). V-Rally: rara vez el coche sale partido durante uno o dos fotogramas. En unos pocos juegos, entre ellos Iron Man / X-O Manowar in Heavy Metal, al cambiar los colores algunas líneas tienen de vez en cuando colores incorrectos durante un solo fotograma, como en la v2.0.
- *Super Game Boy en imagen normal*: las zonas de color pueden estar desplazadas hasta siete píxeles mientras la imagen se desplaza (en pantalla completa son correctas). Donde más se nota es en Animaniacs (una línea verde en la parte baja del nivel), Captain Tsubasa, Real Bout Special, Nintama Rantarou, Super Chinese Land 1.2.3 Dash, Super Chinese Land 3, Slam Dunk 2 y el logotipo de FIFA International Soccer.
- *Otros colores*: Taz-Mania en pantalla completa: la figura por debajo de la línea del agua. Logical: colores que cambian durante la imagen.
- *Sonido*: Kirby Tilt 'n' Tumble: la voz suena entrecortada.
- *Cuelgues*: Space Invasion (Rocket Games, también en los dos cartuchos dobles) se queda parado en «GET READY!» antes de la fase 1, igual que en v1.20 y v1.26.

</details>

- **Memoria llena**: si eliges varias veces *Seguir sin guardar*, Satoru deja de preguntar en cada guardado. Abre entonces
  el menú de Satoru y libera espacio: tu última partida se guarda al momento.
- **Apagada mientras guardaba**: arranca primero el cartucho otra vez con esta versión, que pone en orden las partidas.
  Después también se puede volver a usar la v1.20.
- **Game Boy Camera**: las ROMs de la cámara arrancan, pero hacer y guardar fotos no funciona (128 KB de RAM de
  cartucho, y la GBA no tiene cámara).
- **Sachen 4 in 1 / 8 in 1** en pantalla completa: los dígitos del reloj en la barra de estado pueden aparecer con 1–2 fotogramas de retraso.
- **Fallos abiertos** de la prueba de la colección: Uchuu Senkan Yamato (tiles revueltos en la escena de la cabina), Mary-Kate & Ashley Pocket Planner (una línea de ruido en una
  foto hi-colour en pantalla completa).
- **Ajustes**: un juego que parece roto o lento a menudo solo tiene un ajuste distinto del valor por defecto. Revisa
  *Completa, fps* (Auto), *VSync* (SI), *Doble velocidad* (Completa), *Hack lineas
  LCD* (NO) y *EWRAM* (Normal; Rapida se cuelga en GB Micro y DS).
- **Hardware real**: todavía no se ha probado todo en todas las consolas y cartuchos. Si aparece un fallo,
  infórmalo en un [issue de GitHub](https://github.com/Excalica/Satoru/issues).

## Compilación

<details>
<summary>Mostrar las variantes de compilación, las recopilaciones y las pruebas</summary>

Instala devkitPro con las herramientas de GBA (devkitARM; en Windows la shell MSYS2 de devkitPro), luego `make`:
genera `satoru.gba` y `satoru.elf` (con símbolos de depuración).

| Comando | Salida | Diferencia con el build estándar |
|---|---|---|
| `make` | `satoru.gba` | |
| `make VARIANT=ezo` | `satoru_ezo.gba` | reloj supuesto; los ajustes se guardan con Reiniciar, no al cerrar el menú ni con Salir |
| `make VARIANT=ezode` | `satoru_ezode.gba` | reloj supuesto; vibración a través del cartucho |
| `make VARIANT=ezo_plugin`, `ezode_plugin` | `satoru_ezo_plugin.gba`, `satoru_ezode_plugin.gba` | como *ezo* y *ezode*, solo como plugin en el menú de una EZ-Flash Omega |
| `make VARIANT=everdrive` | `satoru_everdrive.gba` | reloj supuesto |
| `make VARIANT=everdrive_tilt` | `satoru_everdrive_tilt.gba` | reloj supuesto; sensor de inclinación del EverDrive GBA Pro para los juegos MBC7 (experimental) |
| `make VARIANT=rumble` | `satoru_rumble.gba` | vibración también por el pin GPIO 3 |
| `make VARIANT=batteryless_carts` | `satoru_batteryless_carts.gba` | la partida se guarda también en la flash ROM |
| `make VARIANT=superchis` | `satoru_superchis.gba` | *Acceso ROM* se queda siempre en *Normal* (la memoria de la SuperCard es demasiado lenta) |

`make game.gbc [OUT=name.gba]` crea una ROM jugable, `make game1.gbc game2.gb ...` una recopilación con un
menú de selección. Cada ROM se rellena o se recorta al tamaño de su cabecera (se reconoce la cabecera de 512 bytes
de una copiadora); el resultado debe caber en 32 MB.

Los archivos de la v2.0a se pueden compilar idénticos byte a byte sin devkitPro: `sh tools/toolchain/build_release.sh out`, ver
[BUILDING.md](BUILDING.md) (en inglés). El traductor del Multi-Patcher solo acepta esos archivos.

Todos los builds tienen el título de cabecera `SATORU` y el código de juego `SATR`. `make GAMECODE=XXXX` establece otro
código; los flashcarts y emuladores pueden elegir el tipo de guardado según él, así que prueba primero tu propio código en tus cartuchos.

**Pruebas**: `tools/gbtest` ejecuta Satoru sin interfaz en libmgba: ROMs de prueba (`runtests.py`), juegos reales frente
al núcleo de Game Boy de mGBA (`gametests.py`), partidas, relojes y margen de pila. Detalles en
[tools/gbtest/README.md](tools/gbtest/README.md) y [AGENTS.md](AGENTS.md).

</details>

## Créditos y licencia

Satoru se basa en MiGoomba (Michele Primavera), un fork de Jagoomba Color (Jaga), que es un fork de Goomba Color
(Dwedit), surgido de Goomba (FluBBa). El núcleo del emulador (CPU, memoria, gráficos, sonido, soporte de GBC y SGB,
menú, estados guardados) viene de Goomba y Goomba Color. Las funciones siguientes vienen de los proyectos
intermedios; no se escribieron para Satoru:

<details>
<summary><b>Lo que viene de MiGoomba, Jagoomba Color y Lesserkuma</b></summary>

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
- **Del fork de Goomba Color de Lesserkuma:** detección y escritura de la flash para
  cartuchos repro sin pila (`make VARIANT=batteryless_carts`).

Además, desde el principio en Satoru: autoguardado, el reloj MBC3 completo (se puede ajustar y detener), DIV
sigue contando dentro de la línea y escribir en DIV reinicia el paso del temporizador, áreas de color SGB,
colores LCD de GBC, la pantalla estirada, el modo de guardado de Pokémon Cristal japonés y la versión para
EverDrive. Todo lo demás se añadió en Satoru.

</details>

**Licencia.** El código de Goomba, Goomba Color, Jagoomba Color y MiGoomba no tiene licencia: todos los derechos sobre
él siguen siendo de sus autores (FluBBa, Dwedit, Jaga y los colaboradores de Jagoomba Color, Michele Primavera). Satoru
no licencia ese código, y la GPL no lo cubre, como tampoco cubre el código de flash del fork de Goomba Color de
Lesserkuma. Los cambios propios de Excalica son Copyright (C) 2026 Excalica, software libre bajo la
GNU General Public License versión 2 o (a tu elección) cualquier versión posterior (GPL-2.0-or-later), SIN NINGUNA
GARANTÍA; consulta [LICENSE](LICENSE) (texto original en inglés, el único vinculante). miniLZO está bajo la GPL
(`src/minilzo.107/COPYING`). La tabla de trucos integrada (`src/cheatdb.bin`) está hecha a partir de las listas de trucos
de libretro-database y, como ellas, está bajo [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/),
no bajo la GPL. Las demás partes de terceros conservan sus propias licencias.

Herramientas utilizadas: Claude Code

<details>
<summary><b>Basado en el trabajo de</b></summary>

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
- **libretro-database y sus colaboradores** – las listas de trucos de los trucos integrados: convertidas para la
  Game Boy Advance con `tools/cheatdb.py`, nombres acortados, sin duplicados ni códigos que no pueden funcionar
  ([CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)): https://github.com/libretro/libretro-database
- **Nintendo Power** (revista, números #62-#83) – las recomendaciones originales de paletas SGB
- **gbdev** – Pan Docs, referencia para la tabla de colores de la Game Boy Color (solo juegos de
  Nintendo): https://gbdev.io/pandocs/
- **Markus F.X.J. Oberhumer** – miniLZO, compresión de las partidas (GPL, ver `src/minilzo.107/COPYING`):
  http://www.oberhumer.com/opensource/lzo/
- **c-sp** – colección de ROMs de prueba de Game Boy: https://github.com/c-sp/game-boy-test-roms
- **aaaaaa123456789** – rtc3test (prueba del reloj MBC3): https://github.com/aaaaaa123456789/rtc3test
- **pret** – desensamblados de Pokémon Oro/Plata/Cristal, referencia para el comportamiento del reloj:
  https://github.com/pret/pokecrystal

</details>

## Agradecimientos especiales

Un agradecimiento especial por su colaboración entre bastidores a un equipo muy querido: **Eric**, **Xaver**, **Cori**, **Angos**, **Leon**, **Isabella** y **Chantal**.

ChisCart ha donado cartuchos para probar Satoru. ¡Gracias!

<p align="center">
  <a href="https://buymeacoffee.com/excalica" target="_blank"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me A Coffee" width="180"></a>
</p>

<sub>Satoru se desarrolla con ayuda de herramientas de IA bajo la dirección y revisión del desarrollador – véase [uso de IA](AI_USAGE.md#español).</sub>
