<p align="center">
  <img src="docs/satoru_logo.png" alt="Satoru" width="92">
</p>
<h1 align="center">Satoru</h1>
<p align="center">
  <b>Game Boy and Game Boy Color emulator for the Game Boy Advance</b><br>
  Version 2.0a · runs on real hardware from any flash cart
</p>
<p align="center">
  <a href="https://github.com/Excalica/Satoru/releases/latest"><b>Download</b></a> ·
  <a href="https://satoru-emu.org/">Website</a> ·
  <a href="https://satoru-emu.org/games/">Game list</a> ·
  <a href="RELEASE_NOTES.md">Release notes</a> ·
  <a href="https://youtu.be/r56jp-irHPw">Video of v2.0 (YouTube, 26 min)</a>
</p>
<p align="center">
  <b>English</b> · <a href="README.de.md">Deutsch</a> · <a href="README.es.md">Español</a> · <a href="README.fr.md">Français</a> · <a href="README.it.md">Italiano</a>
</p>

> [!CAUTION]
> **Satoru-Multi-Patcher v2.0a belongs to Satoru v2.0a.** The two always have the same version number, and a correction gets a letter behind it. For v2.0 keep Multi-Patcher 2.0, for v1.26 XMas 1.61, for v1.20 and older 1.51. The translator accepts only the emulator files of the v2.0a release, so create translated games again. Their names now end with `-tl`, for example `Game-tl.gba`. Give the save the new name, too (`Game-tl.sav`).

> [!CAUTION]
> **EverDrive GBA Pro:** switch on Tilt for Satoru in the EverDrive only with the experimental build `satoru_v2.0a_everdrive_pro_tilt_experimental.gba`. With every other build it would damage saves. This build is experimental. Use it only in the Satoru Multi-Patcher, and only for the games with a tilt sensor: Kirby Tilt 'n' Tumble (USA), Koro Koro Kirby (Japan) and Command Master (Japan).

> [!CAUTION]
> **SuperChis and SuperCard (SuperFW): this build has only been tested briefly on real hardware (SuperChis Prime).** Please back up your SD card first, and [tell us](https://github.com/Excalica/Satoru/issues) what works well and what does not.
>
> **SuperChis and SuperCard (SuperFW): before you swap the SD card or change files on it on your PC, switch the console on once and wait for SuperFW's list of files.** Without *DirectSave*, your last save is not in its `.sav` until then.
>
> **SuperChis and SuperCard (SuperFW): you replace an older Satoru file by one of the same name?** Open it in SuperFW without starting it, press R twice (*Patching options*) and run *PatchEngine*. Otherwise SuperFW puts the old patches into the new file, and the screen stays white. This also goes for a game that you built again. With a new file name SuperFW asks for patches by itself: answer **Yes**.
>
> **You already played with Satoru, and there is no `.sav` of that name on the SD card yet?** Then your saves are only in the cart's battery memory, and SuperFW clears it at the first normal start. Bring them to the SD card first, with each of your Satoru files, before you start one of them as usual:
> 1. After *PatchEngine* (or **Yes**) set *Save mode* in *Patching options* to *SRAM*. Press L (*Loading options*) and set *Savegame load* to *Manual*. It may show *Clear*, and that deletes your saves. Set *Savegame save* to *On reboot*.
> 2. Press L again, choose *Load GBA game ROM*, and leave Satoru with *Exit*. SuperFW writes the `.sav`.
> 3. From the next start on (*Save mode: DirectSave*) every save goes to the SD card by itself.

> [!CAUTION]
> **Updating from v1.1 or older: back up your GBA save (.sav) first.** Since v1.11, Satoru stores every game's save under a new key, so that games with the same first 16 KB (Pokémon Gold/Silver, Red/Blue, Medarot Kabuto/Kuwagata …) keep their own saves. An existing save is taken over the first time its game starts. If two such games shared one save in v1.1 (multi-ROM or Pogoshell), it goes to the game whose title is stored in it; the other game starts without a save. Once v1.11 or newer has run, v1.1 or older no longer finds these saves, so don't go back. To move saves in or out, use Satoru-Multi-Patcher 1.4 or newer (1.3 doesn't find saves of v1.11 or newer).

The goal is high compatibility without making the GBA slower: every change is measured in CPU time.
Pixel-perfect output is not a goal. Satoru builds on Goomba, Goomba Color, Jagoomba Color and MiGoomba
(see [Credits](#credits-and-license)); the [Goomba family page](https://satoru-emu.org/goomba-family/) compares all five.

**Contents:** [Quick start](#quick-start) · [Highlights](#highlights) · [Controls and menu](#controls-and-menu) · [Saving](#saving) · [Features](#features-in-detail) · [Compatibility](#compatibility) · [Building](#building) · [Credits and license](#credits-and-license)

<p align="center">
  <a href="https://youtu.be/r56jp-irHPw"><img src="docs/satoru_v2.0_video.jpg" alt="Satoru v2.0, the video (26 minutes): watch on YouTube" width="480"></a>
</p>

## Quick start

1. **Download** the build for your cart from the [latest release](https://github.com/Excalica/Satoru/releases/latest):

   | File | For |
   |---|---|
   | `satoru_v2.0a.gba` | all flash carts |
   | `satoru_v2.0a_everdrive.gba` | EverDrive GBA |
   | `satoru_v2.0a_everdrive_pro_tilt_experimental.gba` | EverDrive GBA Pro with its tilt sensor for Kirby Tilt 'n' Tumble and Command Master, **experimental**: not tested on hardware |
   | `satoru_v2.0a_ezo.gba` | EZ-Flash Omega |
   | `satoru_v2.0a_ezode.gba` | EZ-Flash Omega Definitive Edition (rumble through the cart) |
   | `satoru_v2.0a_ezo_plugin.gba`, `satoru_v2.0a_ezode_plugin.gba` | EZ-Flash Omega and Omega Definitive Edition, **only as a plugin** in the cart's menu, see below the table |
   | `satoru_v2.0a_rumble.gba` | carts with rumble on GPIO pin 3 |
   | `satoru_v2.0a_batteryless_carts.gba` | repro carts with SRAM but no save battery |
   | `satoru_v2.0a_superchis.gba` | SuperChis / SuperCard (SuperFW) |
   | `superfw-0.24-satoru-edition-chis.fw` | **only** SuperChis (ChisCart): its firmware SuperFW with Satoru built in, see [below](#superfw-satoru-edition) |
   | `satoru-multi-patcher_2.0a_windows.zip`, `…_linux_x64`, `…_linux_arm64`, `…_macos_arm`, `…_macos_intel` (`.tar.gz`) | Satoru-Multi-Patcher for Windows, Linux and macOS, **for v2.0a** |
   | `Translator_Games.txt` | the 440 games with a translation, with their speed before and after (measured with v2.0) |
   | `Save_Times.txt` | how soon the save of each game is on the cart (measured with v2.0) |

   **Satoru as a plugin on the EZ-Flash Omega or Omega DE:** does a 4 MB game such as Shantae show a white screen there? Then use `satoru_v2.0a_ezo_plugin.gba` (Omega) or `satoru_v2.0a_ezode_plugin.gba` (Omega DE) as the plugin. Both are only for this, not for the Multi-Patcher. Copy the file to `/SYSTEM/PLUG` on the SD card, as `gbc.gba` for `.gbc` games and once more as `gb.gba` for `.gb` games; this needs the *SimpleLight* kernel. All steps: [guide](docs/EZ-Flash_Plugin.md). Please [tell us](https://github.com/Excalica/Satoru/issues) whether it works for you. Please start Pokémon Crystal (Japan) only as a `.gba`, not as a plugin: with the same save file, the plugin overwrites the save of the `.gba`.

2. **Add your game.** Satoru-Multi-Patcher (Windows, Linux, macOS; in the release downloads) builds the
   playable ROM, also with several games and a selection menu that shows names you choose. From a whole folder, with all
   folders below it, it makes a ROM of its own for each game. Or append the game yourself:
   `copy /b satoru.gba + game.gbc game.gba` (Windows) or `cat satoru.gba game.gbc > game.gba`. Only the Multi-Patcher can add a [translation](docs/Translator_Games.txt) that makes a game faster. The name of such a ROM ends with `-tl`.
3. **Play.** L+R opens the menu. Save in the game as usual, and see [Saving](#saving) before you switch off for the first time.

<p align="center">
  <img src="docs/multipatcher_build.png" alt="Satoru-Multi-Patcher: Create ROM" width="200">
  <img src="docs/multipatcher_folder.png" alt="Satoru-Multi-Patcher: a whole folder" width="200">
  <img src="docs/multipatcher_patch.png" alt="Satoru-Multi-Patcher: Patch ROM" width="200">
  <img src="docs/multipatcher_saves.png" alt="Satoru-Multi-Patcher: Saves" width="200">
</p>

### SuperFW Satoru Edition

`superfw-0.24-satoru-edition-chis.fw` is an unofficial version of [SuperFW](https://superfw.davidgf.net/) 0.24, the firmware of the
SuperChis, with Satoru v2.0a built in: choose a `.gb` or `.gbc` file in SuperFW, and it starts in Satoru.

- **Only for the SuperChis (ChisCart).** Do not install it on any other cart, not on a SuperCard SD or Lite either.
- **Only briefly tested on real hardware.** Please back up your SD card first, and [tell us](https://github.com/Excalica/Satoru/issues) what works well and what does not.
- Source code (GPL): [github.com/Excalica/superfw](https://github.com/Excalica/superfw/tree/satoru), branch `satoru`.

## Highlights

- **Translator**: Satoru-Multi-Patcher turns the parts of a game that run most often into GBA instructions, from your own ROM.
  [440 games](docs/Translator_Games.txt) are supported; on average they go from 87 to 97 % in full screen and from 92 to 99 % in the normal screen.
  SuperChis and SuperCard read a little more slowly: on average, translated games run 1 to 2 percentage points slower there than with the standard build, and 8 games instead of 4 are translated for full screen only.
- **Full screen** in three shapes (240x160, 4:3, 10:9), double buffered, drawing only the lines that changed.
- **Automatic colours** for Game Boy games, chosen per game like on a Super Game Boy; all SGB palettes,
  the GBC's game palettes and three of your own with an editor.
- **Super Game Boy**: borders and colour areas; three Satoru borders in each menu design for games without one.
- **Saves survive power-off**: Satoru puts them on the cart by itself ([how soon](#saving)); save states; saves move to and
  from other emulators and flash carts.
- **Clocks**: complete MBC3 clock (Pokémon Gold, Silver, Crystal), HuC-3 and TAMA5, with a clock menu.
- **Special carts**: MBC6, MBC7 tilt games (Kirby Tilt 'n' Tumble), Sachen multicarts, rumble.
- **Waiting loops recognised** and skipped, so many games run at full speed on the GBA.
- **Several games in one ROM** with a selection menu; Satoru-Multi-Patcher gives each game the name you want.
- **Menu** with tiles, five languages (English, Deutsch, Español, Français, Italiano) and eleven designs.
- **Cheats**: a menu tile with ready-made cheats for 1,430 game versions (GameShark and Game Genie codes, built in);
  Satoru recognises the game by itself and keeps what is switched on for each game.

## Controls and menu

| Buttons in a game | |
|---|---|
| L+R | open the menu (B closes it); L+Select instead if chosen in the *Keys* menu |
| R+Select / R+Start | quick save / quick load: off until switched on in the *Save* / *Load* menu (its last line) |
| R+Right / R+Left | next / previous screen mode (Normal, Full, Full 4:3, Full 10:9) |

While L or R is held alone, the game doesn't see Select and Start; while R is held it doesn't see Left and Right either. In the tilt games (Kirby Tilt 'n' Tumble, Command Master) and with autofire "with R" there are no screen mode keys: R is the game's there. The speed (normal, no frame limit, slow
motion) is switched with *VSync* in the *Options* menu.

The main menu is two pages of tiles: Left/Right and Up/Down move, A opens a tile. In the lists behind them,
A or Right steps a setting forward, Left back. Settings are kept in the save. The menu font has no umlauts
or accents, so they are written out (ae, oe, ue) or left off.

<details>
<summary><b>All menu entries</b> (tiles, Display, Options, Speed)</summary>

<p align="center">
  <img src="docs/satoru_display.png" alt="Satoru's Display menu in English and German" width="640">
</p>

| Tile | What it does |
|---|---|
| Save, Load | save states (several per game, in the GBA save). Satoru asks before a State replaces a save that is not the one in it, and before it deletes or replaces a State |
| Display | screen, colours and palettes, see below |
| Palette | the palette list, opened directly |
| Keys | autofire for A and B (always or only with R held), swap A and B; the keys that open the menu (L+R or L+Select) |
| Options | other settings, see below |
| Speed | speed hacks, see below |
| Lang | English, Deutsch, Espanol, Francais, Italiano |
| GB mode | which Game Boy a game runs on, see below |
| SRAM | the saves in the GBA save; Select deletes one |
| Cheats | ready-made GameShark and Game Genie codes for the running game, up to 16 at once, kept for each game; translated games have none |
| Clock | games with a clock only (MBC3, HuC-3, TAMA5): change it field by field, take the GBA cart's clock, +1 hour/day/week, reset; nothing reaches the game before *Save*; *Use the GBA clock: ON / OFF* |
| Sleep | GBA sleep mode; Start+Select wakes it up (not on consoles with an IPS screen or LED mod: the keys may not wake them) |
| Restart | restarts the game (with several games: back to the game selection) |
| Exit | back to the flash cart's menu on carts that support it, otherwise Satoru starts again |
| Credits | the people and projects Satoru builds on |

| Display | What it does |
|---|---|
| Palette | for Game Boy games: automatic, or chosen by hand and kept per game; Left/Right turn the page; *Custom 1-3* are your own (A edits them: background, sprites 1, sprites 2, four colours each) |
| Gamma | brightness of the colours |
| GBC colors: GBA / GBC LCD | vivid, or as the GBC's screen shows them. In games that change their background colours within the picture (Lucky Luke, hi-colour pictures) GBC LCD changes only the sprites: on purpose, converting the colours of every line would cost too much GBA time |
| Screen: Normal / Full / Full 4:3 / Full 10:9 | 160x144, 240x160, 213x160 or 177x160 |
| Full screen fps: Auto / 60 / 30 / 20 / 15 | how often full screen draws a frame; Auto: every 2nd frame, every 4th while the game is behind |
| Full screen line pal.: ON / OFF | palettes that change from line to line, also in full screen (hi-colour screens) |
| SGB Palette Number: 0-3 | SGB games only: 1-3 put SGB palette 1-3 in place of palette 0 |
| Satoru border: OFF / 1 / 2 / 3 | one of three borders for games without an SGB border (normal screen), drawn for each menu design |
| Design | the menu's colours: Satoru, Berry, Indigo, Glacier, Arctic, Lime, Sunset, Onyx, Gold, Classic, Christmas (with snow) |

| Options | What it does |
|---|---|
| VSync: ON / OFF / SLOWMO | wait for the GBA's frame, run unthrottled, or slow motion |
| FPS-Meter | frames per second on screen |
| Autosleep: 5min / 10min / 30min / OFF | sleep after that long without input (default OFF; keep it OFF with an IPS screen or LED mod) |
| Autoload state | load the last save state when the game starts |
| Ask before loading: ON / OFF | ask before a State loaded in the menu or with R+Start replaces a save that is not the one in it. At the start with *Autoload state* Satoru always asks |
| Auto SGB border | show a game's Super Game Boy border |
| Autosave: ON / OFF | *OFF*: games whose save is not written directly are saved only when the menu opens, without a short pause in the game; Pokémon games are saved at once all the same |

| GB mode | What it does |
|---|---|
| Mode: Gameboy Classic / Gameboy Color / Super Game Boy | *Gameboy Classic*: every game runs as a plain Game Boy; games that also run on the original Game Boy use their monochrome code then and are often clearly faster, Color-only games show a notice or nothing. *Gameboy Color* (default) and *Super Game Boy* choose for games that support both. From the game's next start (*Restart*). The line *Order* below shows what a game gets: *GBC > SGB > GB* means Color if the game supports it, else Super Game Boy, else plain Game Boy |
| Sign in as GBA: Yes / No | tell GBC games they run on a GBA (some add features or brighten their colours). *Yes* from the start on a GBA, *No* on a DS. Games known to refuse to run on a GBA (Pocket Music, Chee-Chai Alien) are never told |

| Speed | What it does |
|---|---|
| Double Speed: Full / Half speed | *Half speed*: double-speed GBC games get only half the CPU time (less GBA time, the game may run slower) |
| LCD scanline hack: OFF / Low / Medium / High | a loop that polls LY ends the line at once; STAT reads move time forward. Less exact; set per game at each start, not saved |
| EWRAM (not Micro/DS): Normal / Fast | GBA work RAM with 1 wait state instead of 2 (a few % faster); crashes on GB Micro, DS and DS Lite; not saved |
| ROM access: Normal / Fast | faster Game Pak wait states (2-10 % faster); *Fast* from the start on carts that pass a read test; not saved |

<p align="center">
  <img src="docs/satoru_designs.png" alt="Satoru's eleven menu designs" width="800">
</p>

<p align="center">
  <img src="docs/satoru_languages.png" alt="Satoru menu in English, German, Spanish, French and Italian" width="720">
</p>

</details>

## Saving

> [!IMPORTANT]
> **Satoru saves by itself, you do not need the menu for it.** Save in the game as usual. Where there is room, Satoru writes straight to the cart. Otherwise *Autosave* (*Options*, on by default) does it, in some games with a delay.
>
> **If you want to switch off right away, or if you are not sure, wait until the game has finished saving, then open the Satoru menu (L+R) once.** As soon as you see the tiles, the save is on the cart. If there is not enough room, Satoru asks you.

How soon a save is on the cart depends on the game and on the room:

| Game | 64 KB cart, less than 28 KB in use | 64 KB cart from 28 KB on, and every 32 KB cart, Autosave **on** | the same carts, Autosave **off** |
|---|---|---|---|
| Save of up to 8 KB (most games) | at once | at once | at once |
| Pokémon editions and Trading Card Game | at once | after 0.5 seconds at most | the same |
| 151 late games, at the top of [`Save_Times.txt`](docs/Save_Times.txt) | at once | mostly after about 5 seconds, **wait 30 seconds** | **only through the menu** |
| All others with a 32 KB save | at once | within a second | **only through the menu** |

- **[`Save_Times.txt`](docs/Save_Times.txt) lists every game of the tested collection:** with its measured time, as saved at once, or without a save of its own.
- **In use** means all saves and States together. About four States reach the 28 KB. Beyond that there is no room to write 32 KB straight to the cart. Deleting States makes room again.
- **Opened the menu too early?** If the game was still saving, let it finish, then open the menu once more.
- **Do not rely on the message in the game.** Survival Kids and Wario Land 3 say that the game is saved before it is on the cart.
- **EverDrive GBA Pro with the tilt sensor switched on** counts as a 32 KB cart.
- **States** are on the cart as soon as the menu has finished saving them.

<details>
<summary><b>Exceptions, and carts that need one more step</b></summary>

**Exceptions**

- **Games that use their save memory all the time:** Arle no Bouken, Bakuten Shoot Beyblade, Data-Navi Pro Yakyuu, Hunter X Hunter - Hunter no Keifu, Power Pro GB (Rev 1), Robot Ponkottsu - Sun Version, Sangokushi 2, Yu-Gi-Oh! Monster Capsule GB and Zhong Zhuan Qi Bing. Here the save can arrive a few seconds later in spite of the menu. Close the menu, play on for ten seconds and open it once more before you switch off.
- Arle no Bouken: without the menu it can take more than a minute. Bakuten Shoot Beyblade and Sangokushi 2 need almost 30 seconds in the worst case.
- Pokémon Red, Green and Blue (Japan) with 32 KB carts and with SuperChis and SuperCard, and Pokémon Green (USA) with 32 and 64 KB carts and with SuperChis and SuperCard: switch off only once the save message has **disappeared**.
- Pokémon Puzzle Challenge and Pokémon de Panepon: a game you break off is on the cart after about a second, even with Autosave off.
- Pokémon Crystal (Japan) needs a 64 KB cart all to itself and has no States.
- Game Boy Wars 3: the save is lost after the enemy's first turn. The menu does not help either.
- Chou Gals!: a mail saved in the game erases parts of your profile.

**Does your cart need one more step?**

- EZ-Flash Omega DE: wait another ten seconds before you switch off.
- SuperChis and SuperCard (SuperFW): answer SuperFW's question *No patches were found for this ROM, do you want to generate them?* with **Yes**. Satoru then writes every save straight to the SD card (*DirectSave*) while you play on. Before you switch off, open the Satoru menu for a moment: as soon as you see the tiles, the save is on the SD card. Or wait one minute after saving.
  - The Pokémon role-playing games stand still for a moment when they save, usually less than a second. In return, the save is already on the SD card when the game says that it has saved. Exception: the editions named above, Red, Green and Blue (Japan) and Green (USA).
  - Some games run a little slower for a few seconds after saving.
  - With **No**, the save reaches the SD card when you leave Satoru with *Exit*, or the next time you switch the console on with the same card.
  - With *DirectSave*, SuperFW's own menu (L+R+Start) does not open in Satoru. Use Satoru's own States.
  - If Satoru says *Not saved!*, do not switch off: choose *Exit* twice, then the `.sav` in SuperFW and *Write SRAM to sav*.
- Repro carts without a battery: Satoru asks whether to save when the menu opens and closes. Answer with A.

</details>

## Features in detail

<details>
<summary><b>Display</b></summary>

- **Full screen** (*Full*, *Full 4:3*, *Full 10:9*) is drawn in software into a bitmap, double buffered (hardly
  any tearing with the automatic frame rate); only the lines that changed are drawn again. Speed per game:
  [satoru-emu.org/games](https://satoru-emu.org/games/).
- **Automatic colours for Game Boy games**, as on a real Super Game Boy: the SGB's own palette for the game
  (26 titles, recognised by the title in the header, so all versions and regions), else the palette Nintendo
  Power recommended (21 titles), else the Game Boy Color's palette for the game (Nintendo games only, as on a
  GBC), else the SGB's standard palette 1-A. Games with their own SGB colours send them themselves. A palette
  chosen by hand overrides this and is kept for the last 8 games.
- **Super Game Boy colour areas** (ATTR_BLK, ATTR_LIN, ATTR_DIV, ATTR_CHR) on background, window and sprites;
  colour areas, palettes and borders sent through VRAM (ATTR_TRN, PAL_TRN, CHR_TRN, PCT_TRN) are read where the
  picture is scrolled to. Multiplayer requests (MLT_REQ) switch controllers as the SGB does.
- Per-line palettes and sprites for DMG and GBC games; sprites lengthen mode 3; background palette writes
  during mode 3 are ignored, as on hardware (LEGO Racers). Several OAM DMAs in one frame show their sprites
  in bands (Moorhuhn 2).

</details>

<details>
<summary><b>How saving works</b></summary>

- **Saves survive power-off**: the running game's cart RAM is written straight into GBA SRAM (always up to
  8 KB, 32 KB with 64 KB of GBA SRAM). Otherwise an auto-save packs the save as soon as the game switches its
  cart RAM off after writing, as Pokémon does after saving. A game that keeps writing to it (Telefang on its map)
  or never switches it off (Survival Kids) is saved too, mostly after about 5 seconds; data that never stops changing
  every 30 to 60 seconds. What that means for you: [Saving](#saving).
- Everything is kept in the GBA save: save states and every game's cart RAM, LZO-packed and found by a
  checksum of the ROM's first 16 KB and its header title, so games that differ only further on (Pokémon
  Gold and Silver) keep their own saves. The save menus show each entry under the game's name in the game list
  (else its header title) and mark the running game's entries with `*`.

  | Game's cart RAM | 64 KB GBA SRAM | 32 KB GBA SRAM |
  |---|---|---|
  | up to 8 KB | written directly | written directly |
  | 32 KB | written directly, as long as save states and saves together take no more than about 28 KB, else by the auto-save | packed when the menu opens, and by the auto-save |
  | 64 KB (MBC30) | own mode, see below | not supported |

- **Japanese Pokémon Crystal** (MBC30, 64 KB cart RAM) uses the 64 KB GBA SRAM itself: only when it is the
  only game in the ROM and no other saves are in the SRAM. It has no save states, and settings and the set
  clock only last until power-off.
- **Repro carts without a save battery** (`satoru_batteryless_carts.gba`) keep the SRAM in the cart's flash
  ROM as well and copy it back at power-on. It writes when the menu opens or closes (A yes, B no), after a
  quick save and on Sleep, Restart and Exit, only if something changed. Select+Up+B at power-on starts
  without the save.
- **Moving saves** between Satoru and plain Game Boy saves (real carts, EverDrive GB, emulators), with the
  MBC3 clock: the *Saves* page of Satoru-Multi-Patcher, or

      python3 tools/satorusave.py list   SATORU.sav [GAME.gbc ...]
      python3 tools/satorusave.py export SATORU.sav GAME.gbc GAME.sav
      python3 tools/satorusave.py import SATORU.sav GAME.gbc GAME.sav [--delete-states]

- **mGBA** gives GBA games 32 KB of SRAM. For 64 KB: Tools -> Game Overrides -> Save type "SRAM 64kB
  (bootlegs only)", or `[override.SATR]` `savetype=SRAM512` in `~/.config/mgba/config.ini`.

</details>

<details>
<summary><b>Clocks, mappers and CPU</b></summary>

- **MBC3 clock** (Pokémon Gold, Silver, Crystal, hacks such as Prism): can be set and halted, with real
  hardware's carries, 9-bit day counter and overflow bit; runs on emulated time and starts from the GBA
  cart's clock. What a game sets itself is kept in the save, plus the time that has passed.
- **Pokémon Gold, Silver, Crystal** and hacks built on them (Crystal Clear, Polished Crystal, Prism) add a start
  time kept in their save to the clock. *Take the GBA clock* in the clock menu allows for it, so the game then
  shows the GBA's time and weekday (the day counter moves on by up to 6 days). Use it with the save loaded, in
  the game. Prism shows a date: it follows too if the GBA's date is after the day the save was started on and
  at most 511 days later; otherwise only the time of day is right.
- **HuC-3** and **TAMA5** (Tamagotchi 3) with their clocks.
- **Mappers**: MBC1 (mode 1, MBC1M), MBC2 with built-in RAM, MBC3, MBC30, MBC5 (also over 4 MB), HuC-1,
  HuC-3, TAMA5, Sachen multicarts (4B-001 to 4B-009, 8-in-1, 31-in-1; they start their own menu), Rocman X Gold,
  Digimon 2/4 (Unl), Li Cheng (Tezhong Budui 2 – Jidi), ROM-only headers with a size code (Final Robot).
- **MBC7** (Kirby Tilt 'n' Tumble, Command Master): accelerometer and EEPROM. The D-pad tilts the Game Boy,
  B flicks it, hold R to give the D-pad to the game (Command Master: the other way round).
- **MBC6** (Net de Get): two ROM and two RAM windows; its flash reads as empty.
- **CPU and timing**: HALT bug, EI;DI, interrupt dispatch on IE, illegal opcodes hang the CPU, registers as
  after the GBC's boot ROM; timer interrupt at the next line, DIV runs on within the line; HBlank STAT
  interrupt at the line's HBlank (Rayman 2's status bar), none while LY=LYC holds the line high; HBlank DMA
  with the banks of its start.
- **Waiting loops** that poll LY, STAT, HRAM, the joypad or a running HDMA, delay loops in every ROM bank,
  waits that count their passes in RAM, endless loops that only stir a byte of RAM, and many game-specific
  waits end the line at once instead of running instruction by instruction. Runs of background palette
  writes (hi-colour pictures) are done at once.
- **Sound** uses the GBA's own Game Boy sound channels, sampled at 262 kHz.

</details>

## Compatibility

**Games**: Satoru's speed and picture are tested on the whole Game Boy and Game Boy Color collection, side
by side with mGBA's Game Boy core. The results for every game, in normal and full screen, are on the website:
**[satoru-emu.org/games](https://satoru-emu.org/games/)**.

**Test ROMs** ([c-sp/game-boy-test-roms](https://github.com/c-sp/game-boy-test-roms) v7.0, headless in
mGBA): **214/916** with v2.0a, as with v2.0. Blargg cpu_instrs and halt_bug pass; most other tests need cycle-exact timing
within a line, which Satoru leaves out in favour of speed.

<details>
<summary>Results per collection</summary>

| Collection | passed |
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

### Known issues

<details>
<summary><b>All known bugs of v2.0a</b></summary>

- *Saving*: with 151 games it takes some seconds until a save is on the cart, as in v1.26. What to do, the exceptions and the time of each game are above under [Saving](#saving) and in `Save_Times.txt`.
- *Full screen*: single games still tear in fast motion, more often with the frame rate fixed at 60 than with the automatic one. In NBA Hoopz, blinking sprites are missing for short moments. In Lucky Luke, the hero is in pieces for a moment after a hit, in Alien vs Predator the Predator when he changes his pose. Dracula Densetsu II and Puyo Wars show parts of the background (the mountains, the blue cards) in every second frame only: they are missing at the automatic frame rate, and there with the rate fixed at 60.
- *Normal screen*: Cross Country Racing and It's a World Rally: the road has stripes (right in full screen). V-Rally: at rare moments the car is torn for a frame or two. In a few games, among them Iron Man / X-O Manowar in Heavy Metal, some lines have wrong colours for a single frame now and then when the colours change, as in v2.0.
- *Super Game Boy, normal screen*: colour fields can be up to seven pixels off while the picture scrolls (right in full screen). That is most visible in Animaniacs (a green line at the bottom of the level), Captain Tsubasa, Real Bout Special, Nintama Rantarou, Super Chinese Land 1.2.3 Dash, Super Chinese Land 3, Slam Dunk 2 and the logo of FIFA International Soccer.
- *Other colours*: Taz-Mania in full screen: the figure below the water line. Logical: colours that change during the picture.
- *Sound*: Kirby Tilt 'n' Tumble: the voice sounds choppy.
- *Hangs*: Space Invasion (Rocket Games, also in the two double cartridges) stops at "GET READY!" before stage 1, as in v1.20 and v1.26.

</details>

- **Memory full**: if you choose *Go on without saving* several times, Satoru no longer asks at every save. Then open
  Satoru's menu and make room: your last save is stored at once.
- **Switched off while saving**: start the cart once more with this version first, it puts the saves in order. After that
  v1.20 can be used again, too.
- **Game Boy Camera**: the camera ROMs start, but taking and keeping photos does not work (128 KB of cart
  RAM, and the GBA has no camera).
- **Sachen 4 in 1 / 8 in 1** in full screen: the clock digits in the status bar can show 1–2 frames late.
- **Open faults** seen in the collection test: Uchuu Senkan Yamato (scrambled tiles in the cockpit scene), Mary-Kate & Ashley Pocket Planner (a noise line in a
  hi-colour photo in full screen).
- **Settings**: a game that looks broken or slow often only has a setting away from its default. Check
  *Full screen fps* (Auto), *VSync* (ON), *Double Speed* (Full), *LCD scanline
  hack* (OFF) and *EWRAM* (Normal; Fast crashes on GB Micro and DS).
- **Real hardware**: not everything has been tested on every console and flash cart yet. If a fault
  shows up, please report it in a [GitHub issue](https://github.com/Excalica/Satoru/issues).

## Building

<details>
<summary>Show the build variants, compilations and tests</summary>

Install devkitPro with the GBA tools (devkitARM; on Windows the devkitPro MSYS2 shell), then `make`: it
produces `satoru.gba` and `satoru.elf` (with debug symbols).

| Command | Output | Difference from the standard build |
|---|---|---|
| `make` | `satoru.gba` | |
| `make VARIANT=ezo` | `satoru_ezo.gba` | clock assumed; settings are saved by Restart, not when the menu closes or with Exit |
| `make VARIANT=ezode` | `satoru_ezode.gba` | clock assumed; rumble through the cart |
| `make VARIANT=ezo_plugin`, `ezode_plugin` | `satoru_ezo_plugin.gba`, `satoru_ezode_plugin.gba` | as *ezo* and *ezode*, only as a plugin in the menu of an EZ-Flash Omega |
| `make VARIANT=everdrive` | `satoru_everdrive.gba` | clock assumed |
| `make VARIANT=everdrive_tilt` | `satoru_everdrive_tilt.gba` | clock assumed; the EverDrive GBA Pro's tilt sensor for the MBC7 games (experimental) |
| `make VARIANT=rumble` | `satoru_rumble.gba` | rumble also on GPIO pin 3 |
| `make VARIANT=batteryless_carts` | `satoru_batteryless_carts.gba` | the save is also kept in the flash ROM |
| `make VARIANT=superchis` | `satoru_superchis.gba` | *ROM access* always stays *Normal* (SuperCard memory is too slow) |

`make game.gbc [OUT=name.gba]` builds a playable ROM, `make game1.gbc game2.gb ...` a compilation with a
selection menu. Each ROM is padded or cut to the size in its header (a copier's 512-byte header is
recognised); the result must fit in 32 MB.

The files of the v2.0a release can be built byte for byte without devkitPro: `sh tools/toolchain/build_release.sh out`, see
[BUILDING.md](BUILDING.md). The translator of the Multi-Patcher accepts only those files.

Every build has the header title `SATORU` and game code `SATR`. `make GAMECODE=XXXX` sets another code;
flash carts and emulators may pick the save type by it, so test your own code on your carts first.

**Testing**: `tools/gbtest` runs Satoru headless in libmgba: test ROMs (`runtests.py`), real games against
mGBA's Game Boy core (`gametests.py`), saves, clocks and stack headroom. Details in
[tools/gbtest/README.md](tools/gbtest/README.md) and [AGENTS.md](AGENTS.md).

</details>

## Credits and license

Satoru is built on MiGoomba (Michele Primavera), a fork of Jagoomba Color (Jaga), which is a fork of Goomba
Color (Dwedit), which grew out of Goomba (FluBBa). The emulator core (CPU, memory, graphics, sound, GBC and
SGB support, menu, save states) comes from Goomba and Goomba Color. These features come from the projects in
between; they were not written for Satoru:

<details>
<summary><b>What comes from MiGoomba, Jagoomba Color and Lesserkuma</b></summary>

- **From MiGoomba (Michele Primavera):**
  - CPU and timing: JR across $FFFF/$0000, the HALT bug, EI;DI, interrupt dispatch on IE, power-on values
    for JOYP/SB/IF/DIV, the timer interrupt at the nearest line start with exact TIMA, sprites lengthening
    mode 3.
  - Memory and I/O: unused I/O bits read as 1, CGB registers locked in DMG mode, $FF46 read-back, OAM DMA from
    echo RAM and no stale OAM reads, the DMG STAT write quirk (Road Rash), $FF from cart RAM while it is
    disabled.
  - Mappers: the MBC1 mode 1 fix, MBC1M, MBC2 with its built-in RAM, HuC-1, HuC-3 with its clock port.
  - Display: per-line DMG and GBC palettes, per-line sprites, correct dirty bits for DMA to the BG maps,
    display DMAs re-latched every frame, the whole BG map drawn after reset.
  - Saves: cart RAM written through to GBA SRAM (saves survive power-off), save states that keep the OAM
    the game sees, the save conversion tool (`tools/satorusave.py`, MiGoomba's `goombasave.py`).
  - Speed: the EWRAM speed option, 240 bytes of IWRAM freed (stack fix), trimmed per-scanline overhead.
  - Build: the GCC 14 fix, the one-pass build, `make game.gbc` and compilations, the EZ-Flash Omega /
    Omega DE builds and their CI, the PERF_COUNTER and PERF_PROFILE debug options; the rumble routine
    (MiGoomba's build for Maelle).
  - Testing: the test harness in `tools/gbtest`.
- **From Jagoomba Color (Jaga and contributors):** the reworked HDMA (Pokémon Crystal, Donkey Kong Country,
  Shantae), Minucce's palette fixes (Kirby's Dream Land DX), fixes for Wario Land DX (MBC1 bank switch) and
  Kirby Tilt 'n' Tumble, radimerry's fixes for Metal Gear Solid: Ghost Babel (FF4F/FF70 reads), Faceball 2000
  (serial interrupt delay) and Super Mario Land DX (cart RAM disabled at start), the Game Boy type saved per
  game (NuVanDibe), the EZ-Flash Omega builds (Sterophonick and EZ-Flash).
- **From Lesserkuma's Goomba Color fork:** flash detection and writing for repro carts
  without a save battery (`make VARIANT=batteryless_carts`).

Also in Satoru from the start: auto-save, the complete MBC3 clock (can be set and stopped), DIV counting on
within a line and a DIV write restarting the timer tick, SGB colour areas, GBC LCD colours, the stretched
screen, the Japanese Pokémon Crystal save mode and the EverDrive build. Everything else was added in Satoru.

</details>

**License.** The code of Goomba, Goomba Color, Jagoomba Color and MiGoomba has no license: all rights to it
stay with its authors (FluBBa, Dwedit, Jaga and the Jagoomba Color contributors, Michele Primavera). Satoru
does not license that code, and the GPL does not cover it, nor the flash code from Lesserkuma's Goomba Color
fork. Excalica's own changes are Copyright (C) 2026 Excalica, free software under the
GNU General Public License version 2 or (at your option) any later version (GPL-2.0-or-later), WITHOUT ANY
WARRANTY; see [LICENSE](LICENSE). miniLZO is licensed under the GPL (`src/minilzo.107/COPYING`). The built-in
cheat table (`src/cheatdb.bin`) is made from the cheat lists of libretro-database and, like them, is licensed under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), not under the GPL. The other
third-party parts keep their own licenses.

Tools used: Claude Code

<details>
<summary><b>Based on the work of</b></summary>

- **FluBBa** – Goomba, the original Game Boy emulator for the GBA: http://goomba.webpersona.com/
- **Dwedit** – Goomba Color: https://www.dwedit.org/gba/goombacolor.php
- **Jaga (EvilJagaGenius)** – Jagoomba Color, fork of Goomba Color (2019-05-04 source):
  https://github.com/EvilJagaGenius/jagoombacolor
- Contributions to Jagoomba Color by **Minucce** (ARM assembly), **Sterophonick** (code tweaks, Simple
  kernel for EZ-Flash Omega), **EZ-Flash** (source of their Goomba Color builds), **Nuvie** (saving the
  Game Boy type per game), **Radimerry** (fixes for Metal Gear Solid: Ghost Babel, Faceball 2000, Super
  Mario Land DX) and **Therealteamplayer** (grayscale palette as default for GB games; since v0.14a
  Game Boy games start with a colour palette instead, see Display)
- **Michele Primavera (michyprima)** – MiGoomba, fork of Jagoomba Color with CPU, graphics, mapper and
  save fixes and the test tools in `tools/gbtest`: https://github.com/michyprima/migoomba
- **Michele Primavera (michyprima)** – Maelle, a Wii U emulator that rumbles when a game drives GPIO pin 3; the
  routine for it (`make VARIANT=rumble`) comes from MiGoomba's build for Maelle: https://github.com/michyprima/Maelle
- **Lesserkuma** – batteryless saving in Goomba Color (flash detection and writing for repro carts, in
  `make VARIANT=batteryless_carts`): https://github.com/lesserkuma/goombacolor
- **Endrift** – mGBA, which the test tools build on, and whose SGB palette table was used to cross-check
  Satoru's: https://mgba.io/
- **Lior Halphon (LIJI32)** – SameBoy, the Super Game Boy's table of games with their own palette and the
  matching by title (Expat license): https://github.com/LIJI32/SameBoy
- **Sindre Aamås and the libretro team** – Gambatte (libretro), the list of Nintendo Power's SGB palette
  recommendations (GPLv2): https://github.com/libretro/gambatte-libretro
- **libretro-database and its contributors** – the cheat lists behind Satoru's built-in cheats: converted for the
  Game Boy Advance by `tools/cheatdb.py`, names shortened, duplicates and codes that cannot work left out
  ([CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)): https://github.com/libretro/libretro-database
- **Nintendo Power** (magazine, issues #62-#83) – the original SGB palette recommendations
- **gbdev** – Pan Docs, reference for the Game Boy Color's colour table (Nintendo games only):
  https://gbdev.io/pandocs/
- **Markus F.X.J. Oberhumer** – miniLZO, compression of the saves (GPL, see `src/minilzo.107/COPYING`):
  http://www.oberhumer.com/opensource/lzo/
- **c-sp** – collection of Game Boy test ROMs: https://github.com/c-sp/game-boy-test-roms
- **aaaaaa123456789** – rtc3test (MBC3 clock test): https://github.com/aaaaaa123456789/rtc3test
- **pret** – disassemblies of Pokémon Gold/Silver/Crystal, reference for the clock behaviour:
  https://github.com/pret/pokecrystal

</details>

## Special thanks

A special thank you for their help in the background goes to a beloved team: **Eric**, **Xaver**, **Cori**, **Angos**, **Leon**, **Isabella** and **Chantal**.

ChisCart donated cartridges for testing Satoru. Thank you!

<p align="center">
  <a href="https://buymeacoffee.com/excalica" target="_blank"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me A Coffee" width="180"></a>
</p>

<sub>Satoru is developed with the help of AI tools under the developer's direction and review – see [AI usage](AI_USAGE.md#english).</sub>
