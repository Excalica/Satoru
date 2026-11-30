# Satoru

<p align="center">
  <img src="docs/satoru_logo.png" alt="Satoru" width="92">
</p>
<p align="center">
  <a href="https://buymeacoffee.com/excalica" target="_blank">
    <img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me A Coffee" width="250">
  </a>
</p>

**English** | [Deutsch](README.de.md) | [Español](README.es.md) | [Français](README.fr.md) | [Italiano](README.it.md)

<p align="center">
  <a href="https://github.com/Excalica/Satoru/raw/main/docs/satoru_trailer.mp4"><img src="docs/satoru_trailer.jpg" alt="Satoru v0.9-rc1 trailer (4 minutes): click to download" width="720"></a>
  <br><a href="https://github.com/Excalica/Satoru/raw/main/docs/satoru_trailer.mp4"><b>Download the trailer</b></a> (MP4, 4:00, 13 MB)
</p>

**Latest: v0.9-rc1** – [release notes](RELEASE_NOTES.md) (English, Deutsch, Español, Français, Italiano)

Satoru is a Game Boy and Game Boy Color emulator for the Game Boy Advance, version 0.9-rc1. The goal is high
compatibility without making the GBA slower: every change is measured in CPU time. Pixel-perfect output is
not a goal.

## Features

### Saving
- **Saves survive power-off**: the running game's cart RAM is written straight into GBA SRAM (always up to
  8 KB, 32 KB with 64 KB of GBA SRAM). Where that isn't possible (32 KB cart RAM with 32 KB GBA SRAM), an
  auto-save packs the save as soon as the game switches its cart RAM off after writing, as Pokémon does
  after saving.
- **Japanese Pokémon Crystal (MBC30, 64 KB cart RAM)** gets its own save mode: its cart RAM is the 64 KB
  GBA SRAM itself. Only when it is the only game in the ROM (no compilation, no Pogoshell), GBA SRAM is
  64 KB and no other game's saves are in it. This game has no save states, and settings and the set clock
  only last until power-off (so the clock jumps at every start).
- **`tools/satorusave.py`** moves saves between Satoru's GBA save and plain Game Boy saves (real carts,
  EverDrive GB, emulators), including the MBC3 clock for carts with one (48-byte block in the
  BGB/VBA-M/mGBA format).
- **Repro carts without a save battery**: the separate build `satoru_batteryless_carts.gba` keeps the GBA SRAM
  in the cart's flash ROM as well and copies it back at power-on. It writes when the menu opens or closes
  (it asks first: A yes, B no), after a quick save and on Sleep, Restart and Exit, each time only if
  something changed. Select+Up+B at power-on starts without the save. Without a flash chip it saves as the
  normal build does.

### MBC3 clock (Pokémon Gold, Silver, Crystal and hacks such as Prism)
- Complete clock: can be set and halted, with real hardware's carries, 9-bit day counter and overflow bit.
  It runs on emulated time, so games measure it with their own timer.
- Starts from the GBA cart's clock (days since 2000 as the day counter). What a game sets itself is kept
  in the save (for the last two games) and restored at the next start, plus the time that has passed.

### Display
- **SGB colour areas**: ATTR_BLK, ATTR_LIN, ATTR_DIV and ATTR_CHR; the four SGB palettes show on
  background, window and sprites.
- **Display -> GBC colors: GBA / GBC LCD**: GBC colours as the GBC's display shows them (less
  saturated).
- **Display -> Screen: Normal / Full / Full 4:3 / Full 10:9**: *Full* fills the whole GBA screen (240x160);
  *Full 4:3* is 213x160 in the middle with black bars at the sides; *Full 10:9* is the Game Boy's own shape,
  177x160, scaled the same both ways. In all three the picture is drawn in software into a bitmap, double
  buffered (no tearing), and only lines that changed are drawn again. Speed in full screen (Auto, 10,000 frames
  per game with a fixed key plan, from the GBA's load, 58 games): 94.9 % on average (v0.30.0: 89.7 %; normal
  mode 97.8 %), 41 of the 58 in real time (v0.30.0: 28), among them Pokémon Gold, Blue and Crystal, Polished
  Crystal, Link's Awakening DX, Tetris, Donkey Kong Country, Rayman, Mario Tennis and Beach'n Ball. The
  slowest are slow in normal mode too: Alone in the Dark: The New Nightmare 59 %, European Super League 68 %,
  F-1 World Grand Prix II 69 %.
- **Display -> Full screen fps: Auto / 60 / 30 / 20 / 15**: how often full screen draws a frame. Auto draws
  every 2nd frame while the game keeps up and every 4th while it is behind. Fewer frames leave more time to
  the game (Pokémon Gold while playing: 67 % at 60, 88 % at 30, 92 % at 20, 93 % at 15 and with Auto; normal
  mode 98 %).
- **Display -> Full screen line pal.: ON / OFF** (ON by default): BG palettes that change from line
  to line in full screen, as in normal mode (hi-colour screens such as LEGO Racers' logos, Mickey's
  Racing Adventure's intro, Croc 2's cut scenes). Off: at most two palette sets a frame.
- **Automatic colours for Game Boy games**, chosen per game like on a real Super Game Boy: the SGB's own
  palette for the game (26 titles such as Tetris 3-A or Link's Awakening 1-E, recognised by the title in
  the game header, so all versions and regions), else the palette Nintendo Power recommended (21 titles),
  else the Game Boy Color's palette for the game (Nintendo games only, as on a GBC), else the SGB's
  standard palette 1-A. No game starts in greyscale. Games with their own SGB colours send them themselves.
- **Display -> Palette**: all palettes (e.g. Pea Soup, greyscale, the 32 SGB sets 1-A to 4-H, the GBC game
  palettes) in pages; Left/Right turns the page, B goes back to the palette from before. The choice overrides the automatic one and is kept for that
  game in the save (for the last 8 games chosen by hand); choosing the automatic palette again removes it.
- **Own palettes**: the last three entries of the palette list, *Custom 1-3*, are your own. A opens an
  editor with the background, sprites 1 and sprites 2 colours (four each): pick a colour with the pad, A
  edits it (Left/Right: red, green, blue; Up/Down: 0-31, held repeats), and the game behind shows the
  result. A new one starts as a copy of the palette shown before; every change is kept in the save.
- Background palette writes while a line is being drawn (mode 3) are ignored, as on hardware (LEGO
  Racers' race colours).
- Per-line palettes for DMG and GBC games, per-line sprites, sprites lengthen mode 3.
- Several OAM DMAs in one frame show their sprites in bands, each on the lines it was loaded for (Moorhuhn 2
  loads its sprites three times a frame).

### Menu
Open the menu with Select+L (hold L first, so the game doesn't see Select); B closes it again. The game fades to black behind it.
The main menu is two pages of tiles, each a picture with its name below: Left/Right go from tile to tile and on to the
other page, Up/Down change the row, A opens a tile. The menus behind the tiles are lists: Up/Down pick an entry; A or Right
steps a setting to its next value, Left back to the previous one; the text has a black background so it stays readable.
In Display the game fades in for 2 seconds after each change (palette, gamma, colours) to show the result; the editor
for own palettes keeps the game on screen, with the colours beside its picture. The **Credits** tile lists
the people and projects Satoru builds on.

**Buttons in a game:** Select+L opens the menu; L+Left switches to the next screen mode (Normal, Full,
Full 4:3, Full 10:9) at once; R+Select makes a quick save and R+Start loads it; L+Start steps the speed
(normal, no frame limit, slow motion). While L or R is held alone, the game doesn't see Select and Start,
and while L is held it doesn't see Left.

**Languages:** English, Deutsch (German), Espanol (Spanish), Francais (French) and Italiano (Italian).
Select the *Lang* tile (the globe) and press A to step to the next language. The
choice is kept in the save and applies to the tiles' names, the Display, Other Settings, Speed Hacks and Buttons
menus with their values, and the save state and SRAM screens. Palette names stay as they are.
The menu font has no umlauts or accents, so they are written out (ae, oe, ue) or left off.

<p align="center">
  <img src="docs/satoru_languages.png" alt="Satoru menu in English, German, Spanish, French and Italian" width="720">
</p>

### Menu entries

| Main menu tile | What it does |
|---|---|
| Save / Load | save states (several per game, in the GBA save) |
| Display | menu *Display*, see below |
| Palette | the palette list of Display, opened directly |
| Keys | *B autofire / A autofire: OFF / ON / with R*: autofire for the button; *with R*: only while R is held; *Swap A-B*: A and B swapped |
| Options | menu *Other Settings*, see below |
| Speed | menu *Speed Hacks*, see below |
| Lang | English, Deutsch, Espanol, Francais, Italiano |
| SRAM | the saves in the GBA save; SELECT deletes one |
| Sleep | GBA sleep mode; Start+Select wakes it up. On consoles with an IPS screen or LED mod the keys may not wake it: don't use Sleep there and leave Autosleep OFF |
| Restart | restarts the game (with several games: back to the game selection) |
| Exit | resets the GBA and leaves Satoru: back to the flash cart's menu on carts that support it, otherwise Satoru starts again |
| Credits | the people and projects Satoru builds on |

| Display | What it does |
|---|---|
| Palette | palette for Game Boy games (automatic, or chosen by hand and kept per game; pages: Left/Right; *Custom 1-3*: own palettes, A edits them) |
| Gamma | brightness of the colours |
| GBC colors: GBA / GBC LCD | vivid, or as the GBC's screen shows them |
| Screen: Normal / Full / Full 4:3 / Full 10:9 | 160x144, 240x160, 213x160 or 177x160 (see Display above) |
| Full screen fps: Auto / 60 / 30 / 20 / 15 | how often full screen draws a frame |
| Full screen line pal.: ON / OFF | per-line palettes in full screen |
| SGB Palette Number: 0-3 | SGB games only: 1-3 put SGB palette 1-3 in place of palette 0 (0: as the game sets it) |

| Other Settings | What it does |
|---|---|
| VSync: ON / OFF / SLOWMO | wait for the GBA's frame, run unthrottled, or slow motion |
| FPS-Meter | frames per second on screen |
| Autosleep: 5min / 10min / 30min / OFF | sleep mode after that long without input (default OFF; keep it OFF on consoles with an IPS screen or LED mod) |
| Swap A-B | A and B swapped |
| Autoload state | load the last save state when the game starts |
| Game Boy: GB / Prefer SGB over GBC / Prefer GBC over SGB / GBC+SGB | *GB*: every game runs as a plain Game Boy, GBC games too; the others choose for games that support several |
| Auto SGB border | show a game's Super Game Boy border |
| Identify as GBA | tell GBC games they run on a GBA (some add features or adjust colours) |

| Speed Hacks | What it does |
|---|---|
| Double Speed: Full / Half speed | *Full*: double-speed GBC games get double-speed CPU time; *Half speed*: only their timers run at double speed (less GBA time, the game itself may run slower) |
| LCD scanline hack: OFF / Low / Medium / High | Low/Medium/High: a loop that polls LY with `cp n` ends the line at once; each STAT read moves time forward by 0, 32 or 240 dots. Waiting loops end sooner, less exact. Set per game at each start (a few games get it automatically), not saved |
| EWRAM (not Micro/DS): Normal / Fast | GBA work RAM with 1 wait state instead of 2 (a few % faster); crashes on GB Micro, DS and DS Lite; not saved |

<p align="center">
  <img src="docs/satoru_display.png" alt="Satoru's Display menu in English and German" width="640">
</p>

### CPU, timers and mappers
- JR across $FFFF/$0000, HALT bug, EI;DI, interrupt dispatch on IE, register start values.
- Timer interrupt at the next line boundary; DIV runs on within the line, and a DIV write restarts the
  timer tick.
- HBlank STAT interrupt at the line's HBlank, as on hardware (Rayman 2's status bar, Pokémon Crystal,
  Croc).
- Speed hacks skip the waiting in loops that poll LY (also `cp n / jr z`, `jp cc` back to the read, `ld
  a,(ff00+c)`, and loops that check a flag or STAT mode 3 before LY: Winnie the Pooh, Tarzan, Antz, Alone in
  the Dark), STAT (also via `ld a,(ff00+c)`, `and (hl)` and `and 3 / cp 3`: Mickey's Racing Adventure, Fish
  Files, The New Addams Family) or a running HDMA (`and $7F`, `cp $FF`, `rlca`: LEGO Racers, Supreme
  Snowboarding, Donkey Kong Country).
- HBlank DMA: a block moves in the HBlank of its line when the game reads FF55 there, and none moves during
  VBlank (Extreme Ghostbusters' colours, A Bug's Life).
- STAT interrupt only on a rising edge: no mode 2 interrupt on the line after an LY=LYC match (Montezuma's
  Return).
- MBC1 mode 1 and MBC1M, MBC2 with built-in RAM, HuC-1, HuC-3 with clock, MBC3 clock, MBC30; MBC5 starts
  with ROM bank 1 (Fort Boyard).
- MBC7 (Kirby Tilt 'n' Tumble, Command Master): accelerometer and EEPROM save. The D-pad tilts the
  Game Boy (it leans in gradually, like the sensor) and B flicks it (Kirby jumps); hold R to give the
  game the D-pad instead (Kirby looks around the stage). In Command Master it is the other way round: the
  D-pad goes to the game, and R + D-pad tilts.
- MBC6 (Net de Get - Minigame @ 100): two ROM and two RAM windows; its flash (downloaded minigames)
  reads as empty.
- TAMA5 (Tamagotchi 3) with its clock: kept in the save, and caught up from the GBA cart's clock if
  there is one.
- Sachen multicarts (4-in-1 4B-001 to 4B-009, 8-in-1): their scrambled header and the boot logo they
  check.

## Compatibility

Test ROM collection [c-sp/game-boy-test-roms](https://github.com/c-sp/game-boy-test-roms) v7.0, run
headless in mGBA (`tools/gbtest/runtests.py`):

| Collection | passed |
|---|---|
| Blargg | 1/9 |
| Mooneye Test Suite | 47/112 |
| Mooneye (wilbertpol) | 16/116 |
| GBMicrotest | 138/513 |
| SameSuite | 1/78 |
| AGE | 0/47 |
| Mealybug Tearoom | 1/35 |
| cgb-acid2 / dmg-acid2 | 0/2 |
| MBC3 tester | 1/1 |
| rtc3test (MBC3 clock) | 1/3 |
| **Total** | **206/916** |

Measured with v0.9-rc1; the results are the same as in v0.12a to v0.32.0.

Blargg cpu_instrs passes. Most other tests need cycle-exact timing within a line, which Satoru doesn't
emulate in favour of speed. In rtc3test all logic checks pass; the timing measurements are off by one DIV
period (15.6 ms) because the timer reloads at line boundaries.

**Games**: 224 Game Boy and Game Boy Color games (hacks such as Pokémon Prism included) each ran 10,000
frames in normal mode and in full screen with a fixed key plan, side by side with mGBA's Game Boy core. None
hangs. Speed in normal mode: 94 % on average, 153 games at 95 % or more, 23 below 80 %; in full screen 81 %
on average. Slowest are hi-colour games: The Fish Files 57 %, Deadly Skies 57 %, The New Addams Family 60 %,
Alone in the Dark: The New Nightmare 67 %. Pokémon Polished Crystal ran 83 scenarios of up to 60,000 frames
(about 21 hours of play per mode): 98 % on average in normal mode, 89 % in full screen; the saves it wrote
load in mGBA.

**Full game test (v0.9-rc1)**: 1,922 ROMs (1,145 Game Boy, 350 with Super Game Boy support, 427 Game Boy
Color; licensed, unlicensed, hacks and multicarts) each ran 20,000 frames in normal mode and in full screen,
side by side with mGBA's Game Boy core. Rated by speed (very good ≥ 98 %, good ≥ 92 %, playable ≥ 80 %,
limited ≥ 60 %, barely playable below):

| Rating | Normal | Full screen |
|---|--:|--:|
| very good | 1,737 | 1,306 |
| good | 85 | 341 |
| playable | 54 | 187 |
| limited | 37 | 72 |
| barely playable | 4 | 10 |
| not playable (hangs) | 5 | 6 |

Median speed 100 % in normal mode, 99.5 % in full screen; Game Boy Color games 98 % and 90 % on average.
Of the ones that hang, Turok 3 in full screen (frame 6062) is the only real game; the others are a copier
BIOS, bad dumps and ROMs that mGBA can't load either. Measured in the test harness, not on hardware. Every
game: [docs/satoru_spieletest.html](docs/satoru_spieletest.html) (German; download and open in a browser).

### Known issues: watch out for settings

Some menu settings trade accuracy or speed for something else. Set wrongly, a game looks broken or slow
although Satoru runs it fine with the defaults:

- **Full screen fps: 60 or 30** (default *Auto*): full screen then draws every frame or every 2nd one in
  software. Games that scroll a lot get much slower: Pokémon Prism walking runs at about 75 % with 60, at
  97 % with Auto. Keep *Auto* unless a game is fast enough.
- **VSync: OFF** (also switched by **L+Start**): the game runs as fast as it can, usually too fast. *SLOWMO*
  halves the speed. L+Start again, or *ON* in the menu.
- **Double Speed: Half speed**: double-speed GBC games get only half the CPU time and may run slower.
- **LCD scanline hack: Low/Medium/High**: waiting loops end sooner, less exact. Only for games that need it.
- **EWRAM: Fast**: crashes on GB Micro, DS and DS Lite.

If a game behaves oddly, first check these settings against the defaults.

### Not yet tested on real hardware: feedback welcome

These parts run in the emulator tests, but nobody has tried them on a GBA yet:

- **Multiboot** (the menu tile MBoot: Satoru and the game sent to a second GBA over the link cable) with
  the new tile menu.
- **Batteryless saving** (`satoru_batteryless_carts.gba`): writing the save into the cart's flash ROM.

If you try one of them, please tell us whether it works, with your console and cart, in a
[GitHub issue](https://github.com/Excalica/Satoru/issues).

## Building

- Install devkitPro with the GBA tools (devkitARM); on Windows use the devkitPro MSYS2 shell.
- `make` in this directory produces `satoru.gba` (the emulator) and `satoru.elf` (with debug symbols).

| Command | Output | For | Difference |
|---|---|---|---|
| `make` | `satoru.gba` | all carts | |
| `make VARIANT=ezo` | `satoru_ezo.gba` | EZ-Flash Omega | clock assumed instead of detected; settings are not saved when the menu closes or with Exit (Restart saves them) |
| `make VARIANT=ezode` | `satoru_ezode.gba` | EZ-Flash Omega Definitive Edition | clock assumed; rumble through the cart |
| `make VARIANT=everdrive` | `satoru_everdrive.gba` | EverDrive GBA | clock assumed; ROM header SATORU / RTCX |
| `make VARIANT=rumble` | `satoru_rumble.gba` | carts with rumble on GPIO | rumble also on GPIO pin 3 |
| `make VARIANT=batteryless_carts` | `satoru_batteryless_carts.gba` | repro carts with SRAM but no battery | the save is also kept in the flash ROM (see Saving); only this build has that code |
| `make VARIANT=superchis` | `satoru_superchis.gba` | SuperChis / SuperCard with SuperFW | **test build**: for now the same as the standard build (clock detected, game code GMBC) |

The ROM header has the title `SATORU` and the game code `GMBC` (EverDrive build: `RTCX`).

`make GAMECODE=XXXX` sets the game code (4 characters; the output is then called `satoru_XXXX.gba`).
Flash carts and emulators may pick the save type by the game code, and the ROM has no save type marker
they could recognise it by otherwise. So test your own code on your own carts first (save, power off,
power on; also a game with 32 KB cart RAM and Japanese Pokémon Crystal) and pick a code no commercial GBA
game uses.

### Making a playable ROM

A playable ROM is the emulator with a Game Boy ROM appended:

    cat satoru.gba game.gbc > game.gba

On Windows: `copy /b satoru.gba + game.gbc game.gba`.

Without a command line: open [tools/rombuilder/satoru-rom-builder.html](tools/rombuilder/satoru-rom-builder.html) in a browser (a double click; it
works offline and uploads nothing), choose the Satoru file and the game, and it saves the finished ROM. Several games
and names with spaces are fine there.

`make` does this too, also for several games with a selection menu:

    make path/to/game.gbc [OUT=name.gba]                # -> game.gba
    make game1.gbc game2.gb game3.gbc [OUT=name.gba]    # -> compilation.gba

A ROM with a copier's 512-byte header in front of it is recognised and starts as without it (also
when a flash cart's menu loads it). Each ROM is padded or cut to the size in its header; the result must fit in 32 MB. Rename files with
spaces in their names first.

## Saves

Satoru keeps everything in the GBA save (SRAM of the flash cart or emulator): save states and every
game's cart RAM, LZO-packed and found by a checksum of the ROM's first 16 KB.

| Game's cart RAM | 64 KB GBA SRAM | 32 KB GBA SRAM |
|---|---|---|
| up to 8 KB | written directly | written directly |
| 32 KB | written directly, if save states and other saves fit in the first 32 KB | packed when the menu opens (Select+L), and by the auto-save when the game switches its cart RAM off |
| 64 KB (MBC30) | own mode, see above | not supported |

**SuperChis / SuperCard (SuperFW)**: not tested on hardware yet. SuperFW keeps the save in the cart's SRAM and writes it to
the SD card (as a 128 KB `.sav`) with *Save to SD* in its in-game menu or with *Direct-Save*; check its settings so
the save reaches the SD card. Reports are welcome.

**EZ-Flash Omega Definitive Edition**: saves to FRAM; wait about ten seconds after saving before
switching off.

**mGBA** gives GBA games 32 KB of SRAM. For 64 KB: Tools -> Game Overrides -> Save type "SRAM 64kB
(bootlegs only)", or in `~/.config/mgba/config.ini`:

    [override.GMBC]
    savetype=SRAM512

### Transferring saves

    python3 tools/satorusave.py list   SATORU.sav [GAME.gbc ...]
    python3 tools/satorusave.py export SATORU.sav GAME.gbc GAME.sav
    python3 tools/satorusave.py import SATORU.sav GAME.gbc GAME.sav [--delete-states]

The tool needs the game's ROM and creates `SATORU.sav.bak` on import (with `--out NEW.sav` it writes a new
file instead). For carts with a clock, export writes the clock block along, and import takes it over
(`--no-clock` turns that off).

## Testing

`tools/gbtest` runs Satoru headless in libmgba (setup: `tools/gbtest/build.sh`,
`tools/gbtest/fetch_roms.sh`):

- `runtests.py`: the test ROM collections; `diffruns.py` compares two runs including CPU time.
- `gametests.py`: real games against recorded screens and mGBA's Game Boy core.
- `savetest.py`, `satorusave_test.py`, `rtctest.py`, `mbc30test.py`: saves across restarts, save states
  and the menu, the MBC3 clock and the MBC30 mode.
- `testroms/sgbattr/sgbattr.py`: SGB colour areas against mGBA's SGB core.
- `stackcheck.py`: stack headroom in IWRAM. `profile.py`: where the CPU time goes.

Details in [tools/gbtest/README.md](tools/gbtest/README.md) and [AGENTS.md](AGENTS.md).

## License

Copyright (C) 2026 Excalica

Satoru is free software: you can redistribute it and/or modify it under the terms of the GNU General
Public License as published by the Free Software Foundation, either version 2 of the License, or (at
your option) any later version (GPL-2.0-or-later). It is distributed WITHOUT ANY WARRANTY; see
[LICENSE](LICENSE) for details.

This applies to Excalica's changes and to Satoru as a whole. The rights of the authors of the earlier
projects listed below stay with them. miniLZO is licensed under the GPL as well (`src/minilzo.107/COPYING`).

---

Tools used: Claude Code

Based on the work of:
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
- **Excalica** – Exjagoombacolor (auto-save, MBC3 clock, EverDrive build):
  https://github.com/Excalica/Exjagoombacolor
- **Endrift** – mGBA, which the test tools build on, and whose SGB palette table was used to cross-check
  Satoru's: https://mgba.io/
- **Lior Halphon (LIJI32)** – SameBoy, the Super Game Boy's table of games with their own palette and the
  matching by title (Expat license): https://github.com/LIJI32/SameBoy
- **Sindre Aamås and the libretro team** – Gambatte (libretro), the list of Nintendo Power's SGB palette
  recommendations (GPLv2): https://github.com/libretro/gambatte-libretro
- **Nintendo Power** (magazine, issues #62-#83) – the original SGB palette recommendations
- **gbdev** – Pan Docs, reference for the Game Boy Color's colour table (Nintendo games only):
  https://gbdev.io/pandocs/
- **Markus F.X.J. Oberhumer** – miniLZO, compression of the saves (GPL, see `src/minilzo.107/COPYING`):
  http://www.oberhumer.com/opensource/lzo/
- **c-sp** – collection of Game Boy test ROMs: https://github.com/c-sp/game-boy-test-roms
- **aaaaaa123456789** – rtc3test (MBC3 clock test): https://github.com/aaaaaa123456789/rtc3test
- **pret** – disassemblies of Pokémon Gold/Silver/Crystal, reference for the clock behaviour:
  https://github.com/pret/pokecrystal
