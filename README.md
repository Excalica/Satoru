# Satoru

<p align="center">
  <img src="docs/satoru_logo.png" alt="Satoru" width="92">
</p>
<p align="center">
  <b>Website: <a href="https://satoru-emu.org/">satoru-emu.org</a></b><br>
  Features, game list of the three-phase test, downloads for every cart and the feature tour video, in five languages.
</p>
<p align="center">
  <a href="https://buymeacoffee.com/excalica" target="_blank">
    <img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me A Coffee" width="250">
  </a>
</p>

**English** | [Deutsch](README.de.md) | [Español](README.es.md) | [Français](README.fr.md) | [Italiano](README.it.md)

<p align="center">
  <a href="https://www.youtube.com/watch?v=bEfqcf5u2j8"><img src="docs/satoru_features.jpg" alt="Satoru v0.99-rc1 feature tour (5 minutes): watch on YouTube" width="720"></a>
  <br><a href="https://www.youtube.com/watch?v=bEfqcf5u2j8"><b>Watch the v0.99-rc1 feature tour</b></a> (YouTube, 5:00)
  <br><sub>Older: <a href="https://github.com/Excalica/Satoru/raw/main/docs/satoru_trailer.mp4">v0.9-rc1 trailer</a> (MP4, 4:00, 13 MB)</sub>
</p>

**Latest: Satoru v0.99-rc1** – [release notes](RELEASE_NOTES.md) (English, Deutsch, Español, Français, Italiano)

Satoru is a Game Boy and Game Boy Color emulator for the Game Boy Advance, version 0.99-rc1. The goal is high
compatibility without making the GBA slower: every change is measured in CPU time. Pixel-perfect output is
not a goal.

## Features

### Where the features come from
Satoru is built on MiGoomba (Michele Primavera), a fork of Jagoomba Color
(Jaga), which is a fork of Goomba Color (Dwedit), which grew out of Goomba (FluBBa). The emulator core (CPU,
memory, graphics, sound, GBC and SGB support, menu, save states) comes from Goomba and Goomba Color. The
features below come from the projects in between; they were not written for Satoru:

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
- **From Lesserkuma's Goomba Color fork (used with permission):** flash detection and writing for repro carts
  without a save battery (`make VARIANT=batteryless_carts`).

Also in Satoru from the start: auto-save, the complete MBC3 clock (can be set and stopped), DIV counting on
within a line and a DIV write restarting the timer tick, SGB colour areas, GBC LCD colours, the stretched
screen, the Japanese Pokémon Crystal save mode and the EverDrive build. Everything else was added in Satoru.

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
  BGB/VBA-M/mGBA format). Satoru-Multi-Patcher does the same in a window (tab *Saves*).
- **Repro carts without a save battery**: the separate build `satoru_batteryless_carts.gba` keeps the GBA SRAM
  in the cart's flash ROM as well and copies it back at power-on. It writes when the menu opens or closes (it
  asks first: A yes, B no), after a quick save and on Sleep, Restart and Exit, each time only if something
  changed. Select+Up+B at power-on starts without the save. Without a flash chip it saves as the normal build
  does. The flash code comes from Lesserkuma's Goomba Color fork.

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
| Clock | games with a clock only (MBC3, HuC-3, TAMA5): the game's clock; change it field by field, take the GBA cart's clock, +1 hour/day/week, reset, save (nothing reaches the game before *Save*); *Use the GBA clock: ON / OFF* |

| Display | What it does |
|---|---|
| Palette | palette for Game Boy games (automatic, or chosen by hand and kept per game; pages: Left/Right; *Custom 1-3*: own palettes, A edits them) |
| Gamma | brightness of the colours |
| GBC colors: GBA / GBC LCD | vivid, or as the GBC's screen shows them |
| Screen: Normal / Full / Full 4:3 / Full 10:9 | 160x144, 240x160, 213x160 or 177x160 (see Display above) |
| Full screen fps: Auto / 60 / 30 / 20 / 15 | how often full screen draws a frame |
| Full screen line pal.: ON / OFF | per-line palettes in full screen |
| SGB Palette Number: 0-3 | SGB games only: 1-3 put SGB palette 1-3 in place of palette 0 (0: as the game sets it) |
| Design | the menu's colours: Satoru, Berry, Indigo, Glacier, Arctic, Lime, Sunset, Onyx, Gold, Classic (Up/Down show one at once, A keeps it, B goes back) |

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
| Satoru border: ON / OFF | a border with the Satoru logo around the picture of games without an SGB border of their own (normal screen; OFF by default) |

| Speed Hacks | What it does |
|---|---|
| Double Speed: Full / Half speed | *Full*: double-speed GBC games get double-speed CPU time; *Half speed*: only their timers run at double speed (less GBA time, the game itself may run slower) |
| LCD scanline hack: OFF / Low / Medium / High | Low/Medium/High: a loop that polls LY with `cp n` ends the line at once; each STAT read moves time forward by 0, 32 or 240 dots. Waiting loops end sooner, less exact. Set per game at each start (a few games get it automatically), not saved |
| EWRAM (not Micro/DS): Normal / Fast | GBA work RAM with 1 wait state instead of 2 (a few % faster); crashes on GB Micro, DS and DS Lite; not saved |
| ROM access: Normal / Fast | Game Pak ROM with the wait states games use (3 and 1, prefetch buffer on) instead of the power-on 4 and 2: 2-10 % faster. *Fast* from the start on carts that pass a read test at power-on; carts too slow for it (SuperCard) stay on *Normal*; not saved |

<p align="center">
  <img src="docs/satoru_display.png" alt="Satoru's Display menu in English and German" width="640">
</p>

The ten menu designs of Display -> Design (the main menu in each):

<p align="center">
  <img src="docs/satoru_designs.png" alt="Satoru's ten menu designs: Satoru, Berry, Indigo, Glacier, Arctic, Lime, Sunset, Onyx, Gold, Classic" width="800">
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
| Mooneye Test Suite | 48/112 |
| Mooneye (wilbertpol) | 17/116 |
| GBMicrotest | 138/513 |
| SameSuite | 2/78 |
| AGE | 1/47 |
| Mealybug Tearoom | 1/35 |
| cgb-acid2 / dmg-acid2 | 0/2 |
| MBC3 tester | 1/1 |
| rtc3test (MBC3 clock) | 1/3 |
| **Total** | **210/916** |

Measured with v0.99-rc1 (210/916, as v0.91-rc1). v0.12a to v0.9-rc1: 206/916; since then intr_timing (Mooneye and wilbertpol), ei_delay_halt (SameSuite) and ei-halt (AGE) pass as well.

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

> [!CAUTION]
> **Full game test (v0.9-rc1)**: 1,922 ROMs (1,145 Game Boy, 350 with Super Game Boy support, 427 Game Boy
> Color; licensed, unlicensed, hacks and multicarts) each ran 20,000 frames in normal mode and in full screen,
> side by side with mGBA's Game Boy core. Rated by speed (very good ≥ 98 %, good ≥ 92 %, playable ≥ 80 %,
> limited ≥ 60 %, barely playable below):
>
> | Rating | Normal | Full screen |
> |---|--:|--:|
> | very good | 1,737 | 1,306 |
> | good | 85 | 341 |
> | playable | 54 | 187 |
> | limited | 37 | 72 |
> | barely playable | 4 | 10 |
> | not playable (hangs) | 5 | 6 |
>
> Median speed 100 % in normal mode, 99.5 % in full screen; Game Boy Color games 98 % and 90 % on average.
> Of the ones that hang, Turok 3 in full screen (frame 6062) is the only real game; the others are a copier
> BIOS, bad dumps and ROMs that mGBA can't load either. Measured in the test harness, not on hardware. Every
> game: [docs/satoru_spieletest.html](docs/satoru_spieletest.html) (German; download and open in a browser).

<details>
<summary><b>All 1,922 games with their results</b> (click to open; find a game with Ctrl+F / Cmd+F)</summary>

| Game | Type | Normal | Full screen |
|---|---|---|---|
| 10-Pin Bowling (Europa) | CGB | 100.0 % very good | 99.9 % very good |
| 102 Dalmatiens a la Rescousse (Frankreich) | CGB | 99.1 % very good | 97.3 % good |
| 102 Dalmatiner (Deutschland) | CGB | 99.1 % very good | 97.3 % good |
| 2097 ROM Pack II (USA) (Test Program) | DMG | 100.0 % very good | 100.0 % very good |
| 2440 ROM Pack (USA) (Test Program) | DMG | 100.0 % very good | 100.0 % very good |
| 2nd Space (Sachen 4-in-1 Vol. 6) (Unl) | DMG | 100.0 % very good | 100.0 % very good |
| 3 Choume no Tama - Tama and Friends - 3 Choume Obake Panic!! (Japan) | DMG | 100.0 % very good | 98.4 % very good |
| 3D Pocket Pool (Europa) | CGB | 81.0 % playable | 68.4 % limited |
| 4 in 1 (Europa) (4B-001, Sachen-Commin) (Unl) | DMG | 100.0 % very good | 89.2 % playable |
| 4 in 1 (Europa) (4B-002, Sachen) (Unl) | DMG | 100.0 % very good | 100.0 % very good |
| 4 in 1 (Europa) (4B-004, Sachen-Commin) (Unl) | DMG | 100.0 % very good | 100.0 % very good |
| 4 in 1 (Europa) (4B-005, Sachen-Commin) (Unl) | DMG | 100.0 % very good | 100.0 % very good |
| 4 in 1 (Europa) (4B-006, Sachen) (Unl) | DMG | 100.0 % very good | 99.8 % very good |
| 4 in 1 (Europa) (4B-007, Sachen) (Unl) | DMG | 100.0 % very good | 99.5 % very good |
| 4 in 1 (Europa) (4B-008, Sachen) (Unl) | DMG | 100.0 % very good | 99.4 % very good |
| 4 in 1 (Europa) (4B-009, Sachen) (Unl) | DMG | 100.0 % very good | 100.0 % very good |
| 4 in 1 (Europa) (Zh, En) (4B-003, Sachen-Commin) (Unl) | DMG | 100.0 % very good | 99.6 % very good |
| 4-in-1 Funpak (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| 4-in-1 Funpak (USA/Europa) | DMG | 100.0 % very good | 100.0 % very good |
| 4-in-1 Funpak Vol II (USA) | DMG | 100.0 % very good | 100.0 % very good |
| 4x4 World Trophy (Europa) | CGB | 100.1 % very good | 87.6 % playable |
| 8-in-1 (Sachen) [C] | CGB | 100.1 % very good | 96.2 % good |
| A-Force (Sachen 4-in-1 Vol. 6) (Unl) | DMG | 100.0 % very good | 99.8 % very good |
| Ace Striker (Japan) | DMG | 100.2 % very good | 88.9 % playable |
| Addams Family, The (Europa) | DMG | 100.0 % very good | 99.4 % very good |
| Addams Family, The (Japan) | DMG | 100.0 % very good | 99.4 % very good |
| Addams Family, The (USA) | DMG | 100.1 % very good | 88.6 % playable |
| Addams Family, The - Pugsley's Scavenger Hunt (USA) | DMG | 100.0 % very good | 99.9 % very good |
| Adventure Island (USA) | DMG | 100.0 % very good | 100.0 % very good |
| Adventure Island II (USA/Europa) | DMG | 100.2 % very good | 100.1 % very good |
| Adventures of Lolo (USA) | SGB | 99.8 % very good | 99.8 % very good |
| Adventures of Pinocchio, The (USA) | DMG | 100.1 % very good | 100.1 % very good |
| Adventures of Rocky and Bullwinkle and Friends, The (USA) | DMG | 100.0 % very good | 100.0 % very good |
| Adventures of Star Saver, The (USA) | DMG | 100.0 % very good | 99.7 % very good |
| The Adventures of the Smurfs (Europa) | CGB | 82.8 % playable | 84.1 % playable |
| Aero Star (Japan) | DMG | 100.0 % very good | 99.4 % very good |
| Aero Star (USA) | DMG | 100.0 % very good | 99.4 % very good |
| After Burst (Japan) | DMG | 100.0 % very good | 99.9 % very good |
| Agro Soar (Australia) | DMG | 100.0 % very good | 100.0 % very good |
| Aguri Suzuki F-1 Super Driving (Japan) | DMG | 100.0 % very good | 97.3 % good |
| Ah Harimanada (Japan) | DMG | 101.5 % very good | 100.9 % very good |
| Akazukin Cha Cha (Japan) | SGB | 100.0 % very good | 97.9 % good |
| Akumajou Dracula - Shikkokutaru Zensoukyoku (Japan) | SGB | 100.0 % very good | 99.8 % very good |
| Akumajou Special - Boku Dracula-kun (Japan) | DMG | 100.0 % very good | 99.9 % very good |
| Aladdin (Europa) | CGB | 84.2 % playable | 72.1 % limited |
| Aladdin (SGB Enhanced) (Europa) | SGB | 100.0 % very good | 99.1 % very good |
| Aladdin (USA) | SGB | 100.0 % very good | 99.1 % very good |
| Aladdin (Welt) (Disney Classic Games) (SGB Enhanced) | SGB | 100.0 % very good | 99.1 % very good |
| Alfred Chicken (Europa) | DMG | 100.0 % very good | 97.1 % good |
| Alfred Chicken (Japan) | SGB | 100.0 % very good | 99.5 % very good |
| Alfred Chicken (USA) | DMG | 100.0 % very good | 97.2 % good |
| Alfreds Adventure (Europa) | CGB | 95.2 % good | 93.0 % good |
| Alice in Wonderland (Europa) | CGB | 98.8 % very good | 92.2 % good |
| Alien 3 (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Alien 3 (USA/Europa) | DMG | 100.0 % very good | 100.0 % very good |
| Alien Olympics 2044 AD (USA) | DMG | 100.0 % very good | 87.8 % playable |
| Alien vs Predator (Japan) | DMG | 100.0 % very good | 99.7 % very good |
| Alien vs Predator - The Last of His Clan (USA) | DMG | 100.0 % very good | 99.7 % very good |
| All Star Tennis 2000 (USA) | CGB | 100.0 % very good | 99.9 % very good |
| All-Star Baseball '99 (USA) | DMG | 100.2 % very good | 99.5 % very good |
| Alleyway (Welt) | DMG | 100.0 % very good | 100.0 % very good |
| Alone in the Dark - The New Nightmare (Europa) | CGB | 63.6 % limited | 53.7 % barely |
| Altered Space (Europa) | DMG | 100.4 % very good | 94.5 % good |
| Altered Space (Japan) | DMG | 100.4 % very good | 94.7 % good |
| Altered Space (USA) | DMG | 100.5 % very good | 94.7 % good |
| Amazing Penguin (USA) | DMG | 100.0 % very good | 100.0 % very good |
| Amazing Spider-Man 2, The (USA/Europa) | DMG | 100.0 % very good | 99.9 % very good |
| Amazing Spider-Man 3, The - Invasion of the Spider-Slayers (USA) | DMG | 100.0 % very good | 99.7 % very good |
| Amazing Spider-Man, The (USA/Europa) | DMG | 100.1 % very good | 100.1 % very good |
| Amazing Tater (USA) | DMG | 100.0 % very good | 99.2 % very good |
| America Oudan Ultra Quiz (Japan) | DMG | 100.5 % very good | 100.5 % very good |
| America Oudan Ultra Quiz Part 2 (Japan) | DMG | 100.3 % very good | 100.2 % very good |
| America Oudan Ultra Quiz Part 2 (Japan) (Rev 1) | DMG | 100.3 % very good | 100.2 % very good |
| America Oudan Ultra Quiz Part 3 (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| America Oudan Ultra Quiz Part 4 (Japan) | DMG | 100.3 % very good | 99.9 % very good |
| Amida (Japan) | DMG | 100.0 % very good | 99.9 % very good |
| Animal Breeder (Japan) | SGB | 100.0 % very good | 99.3 % very good |
| Animal Breeder 2 (Japan) | SGB | 99.9 % very good | 96.2 % good |
| Animaniacs (SGB Enhanced) (Europa) | SGB | 100.0 % very good | 100.0 % very good |
| Animaniacs (USA) | SGB | 100.0 % very good | 100.0 % very good |
| Another Bible (Japan) | SGB | 100.0 % very good | 99.9 % very good |
| Anpfiff - Der RTL Fussball-Manager (Deutschland) | CGB | 93.4 % good | 90.8 % playable |
| Ant Soldiers (Sachen) | DMG | 100.0 % very good | 99.5 % very good |
| Antz (Europa) | CGB | 100.0 % very good | 100.0 % very good |
| Antz Racing (Europa) | CGB | 99.1 % very good | 82.5 % playable |
| Antz World Sportz (Europa) | CGB | 92.1 % good | 94.1 % good |
| Aoki Densetsu Shoot! (Japan) | SGB | 100.0 % very good | 99.6 % very good |
| Arctic Zone (Sachen 4-in-1 Vol. 5) (Unl) | DMG | 100.0 % very good | 100.0 % very good |
| Aretha (Japan) | DMG | 100.1 % very good | 98.2 % very good |
| Aretha II (Japan) | DMG | 97.9 % good | 90.9 % playable |
| Aretha III (Japan) | DMG | 90.4 % playable | 78.6 % limited |
| Armorines - Project S.W.A.R.M. (Europa) | CGB | 96.9 % good | 83.8 % playable |
| Asterix & Obelix (SGB Enhanced) (S) | SGB | 99.9 % very good | 99.8 % very good |
| Asterix & Obelix Contre Cesar (Europa) | CGB | 100.3 % very good | 94.1 % good |
| Asterix (Europa) | DMG | 100.0 % very good | 99.9 % very good |
| Asterix - Search for Dogmatix (Europa) | CGB | 100.0 % very good | 96.2 % good |
| Asteroids & Missile Command (USA) | SGB | 100.0 % very good | 99.9 % very good |
| Asteroids (USA) | DMG | 100.0 % very good | 100.0 % very good |
| Astro Rabby (Japan) | DMG | 100.3 % very good | 100.3 % very good |
| Atlantis - The Lost Empire (Europa, En/Es/It) | CGB | 99.2 % very good | 84.3 % playable |
| Atlantis - The Lost Empire (Europa, Fr/De/Nl) | CGB | 99.2 % very good | 84.2 % playable |
| Atomic Punk (USA) | DMG | 100.0 % very good | 100.0 % very good |
| Attack of the Killer Tomatoes (Japan) | DMG | 100.0 % very good | 99.6 % very good |
| Attack of the Killer Tomatoes (USA) | DMG | 100.2 % very good | 98.1 % very good |
| Austin Powers - Oh Behave (Europa) | CGB | 73.8 % limited | 67.0 % limited |
| Austin Powers - Welcome to My Underground Lair (Europa) | CGB | 82.7 % playable | 76.3 % limited |
| Avenging Spirit (USA) | DMG | 100.0 % very good | 99.6 % very good |
| Ayakashi no Shiro (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Azure Dreams (Europa) | CGB | 96.9 % good | 91.6 % playable |
| B.C. Kid (Europa) | DMG | 100.0 % very good | 100.0 % very good |
| B.C. Kid 2 (Europa) | SGB | 100.1 % very good | 99.7 % very good |
| Babe and Friends (Europa) | CGB | 99.9 % very good | 99.4 % very good |
| Baby Felix - Halloween (Europa) | CGB | 99.0 % very good | 96.4 % good |
| Baby T-Rex (Europa) | DMG | 100.0 % very good | 99.7 % very good |
| Backgammon (Europa) | CGB | 100.1 % very good | 100.0 % very good |
| Bakenou TV '94 (Japan) | SGB | 100.5 % very good | 100.3 % very good |
| Bakenou V3 (Japan) | DMG | 99.6 % very good | 99.5 % very good |
| Balloon Kid (USA/Europa) | DMG | 100.0 % very good | 99.3 % very good |
| Bamse (Sw) | DMG | 100.1 % very good | 99.7 % very good |
| Banishing Racer (Japan) | DMG | 100.0 % very good | 99.9 % very good |
| Barbie - Chasse au Tresor Sous-marine (Frankreich) | CGB | 80.3 % playable | 66.0 % limited |
| Barbie - Game Girl (USA) | DMG | 100.0 % very good | 99.7 % very good |
| Barbie - Meeresabenteuer (Deutschland) | CGB | 80.3 % playable | 66.0 % limited |
| Barbie - Ocean Discovery (Europa) | CGB | 80.3 % playable | 65.9 % limited |
| Barbie - Pet Rescue (Europa) | CGB | 92.3 % good | 88.4 % playable |
| Barca Total 2000 (Europa) | CGB | 98.6 % very good | 89.2 % playable |
| Bart no Survival Camp (Japan) | DMG | 100.1 % very good | 100.1 % very good |
| Baseball (Welt) | DMG | 100.1 % very good | 97.7 % good |
| Baseball Kids (Japan) | DMG | 100.1 % very good | 99.3 % very good |
| Bases Loaded (USA) | DMG | 100.1 % very good | 99.3 % very good |
| Bataille Navale (Frankreich) | DMG | 100.3 % very good | 100.3 % very good |
| Batman - Return of the Joker (Japan) | DMG | 100.0 % very good | 97.1 % good |
| Batman - Return of the Joker (USA) | DMG | 100.0 % very good | 97.1 % good |
| Batman - The Animated Series (USA) | DMG | 100.0 % very good | 99.8 % very good |
| Batman - The Video Game (Welt) | DMG | 100.0 % very good | 99.8 % very good |
| Batman Forever (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Batman Forever (USA) | DMG | 100.0 % very good | 100.0 % very good |
| Batman of the Future - Return of the Joker (Europa) | CGB | 88.2 % playable | 78.6 % limited |
| Battle Arena Toshinden (Europa) [512-Byte-Kopierer-Header entfernt] | DMG | 99.9 % very good | 97.3 % good |
| Battle Arena Toshinden (Japan) | SGB | 99.9 % very good | 95.6 % good |
| Battle Arena Toshinden (USA) | SGB | 99.9 % very good | 91.4 % playable |
| Battle Bull (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Battle Bull (USA) | DMG | 100.0 % very good | 100.0 % very good |
| Battle Crusher (Japan) | SGB | 100.0 % very good | 90.0 % playable |
| Battle Dodge Ball (Japan) | DMG | 100.1 % very good | 99.7 % very good |
| Battle of Kingdom (Japan) | DMG | 100.0 % very good | 99.1 % very good |
| Battle of Olympus, The (Europa) | DMG | 100.0 % very good | 100.0 % very good |
| Battle Pingpong (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Battle Space (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Battle Unit Zeoth (Japan) | DMG | 100.0 % very good | 99.9 % very good |
| Battle Unit Zeoth (USA) | DMG | 100.0 % very good | 99.9 % very good |
| Battle Zone & Super Breakout (USA) | SGB | 100.1 % very good | 89.1 % playable |
| BattleCity (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Battleship (USA) | DMG | 102.4 % very good | 98.5 % very good |
| BattleTanx (Europa) | CGB | 99.6 % very good | 99.3 % very good |
| Battletoads (Japan) | DMG | 100.0 % very good | 99.6 % very good |
| Battletoads (USA) | DMG | 100.0 % very good | 99.6 % very good |
| Battletoads Double Dragon - The Ultimate Team (Europa) | DMG | 100.0 % very good | 99.4 % very good |
| Battletoads Double Dragon - The Ultimate Team (USA) | DMG | 100.2 % very good | 92.8 % good |
| Battletoads in Ragnarok's World (Europa) | DMG | 100.0 % very good | 97.2 % good |
| Battletoads in Ragnarok's World (USA) | DMG | 100.0 % very good | 97.2 % good |
| Beach Volleyball (Japan) | SGB | 100.1 % very good | 99.7 % very good |
| Beachn Ball (Europa) | CGB | 98.0 % very good | 91.3 % playable |
| Beast Fighter (Asia) (Unl) | DMG | 100.0 % very good | 99.4 % very good |
| Beast Fighter (Asia) (Unl) [b] | DMG | 100.0 % very good | 99.4 % very good |
| Beauty and the Beast - A Board Game Adventure (Europa) | CGB | 93.2 % good | 91.1 % playable |
| Beavis and Butthead (USA) | DMG | 100.0 % very good | 99.7 % very good |
| Beethoven's 2nd (USA) | SGB | 100.0 % very good | 88.0 % playable |
| Beetlejuice (USA) | DMG | 100.0 % very good | 98.5 % very good |
| Benjamin Bluemchen - Ein Verrueckter Tag im Zoo (Deutschland) | CGB | 99.0 % very good | 95.7 % good |
| Berlitz French Language Translator (USA) | DMG | 100.2 % very good | 100.2 % very good |
| Berlitz Spanish Language Translator (USA) | DMG | 100.2 % very good | 100.2 % very good |
| Berutomo Kurabu (Japan) | SGB | 101.4 % very good | 101.2 % very good |
| Best of the Best - Championship Karate (Europa) | DMG | 100.0 % very good | 93.0 % good |
| Best of the Best - Championship Karate (USA) | DMG | 100.0 % very good | 93.1 % good |
| Bibi Blocksberg - Im Bann der Hexenkugel (Deutschland) | CGB | 100.0 % very good | 98.9 % very good |
| Bibi und Tina - Fohlen Felix in Gefahr (Deutschland) | CGB | 99.9 % very good | 94.3 % good |
| Bikkuri Nekketsu Shinkiroku! - Dokodemo Kin Medal (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Bill & Ted's Excellent Gameboy Adventure (USA/Europa) | DMG | 100.1 % very good | 100.1 % very good |
| Bill Elliott's NASCAR Fast Tracks (USA) | DMG | 98.2 % very good | 97.6 % good |
| Bionic Battler (USA) | DMG | 100.1 % very good | 100.0 % very good |
| Bionic Commando (Europa) | DMG | 100.0 % very good | 99.6 % very good |
| Bionic Commando (Japan) | DMG | 100.0 % very good | 99.3 % very good |
| Bionic Commando (USA) | DMG | 100.0 % very good | 99.3 % very good |
| Bionic Commando - Elite Forces (USA/Australien) | CGB | 98.7 % very good | 98.6 % very good |
| Bishoujo Senshi Sailor Moon (Japan) | DMG | 100.2 % very good | 100.2 % very good |
| Bishoujo Senshi Sailor Moon R (Japan) | DMG | 100.5 % very good | 99.9 % very good |
| Black Bass - Lure Fishing (USA) | DMG | 101.4 % very good | 101.4 % very good |
| Black Forest Tale (Sachen 4-in-1 Vol. 6) (Unl) | DMG | 100.0 % very good | 100.0 % very good |
| Blades of Steel (Europa) | DMG | 100.0 % very good | 96.8 % good |
| Blades of Steel (USA) | DMG | 100.0 % very good | 96.8 % good |
| Blaster Master Boy (USA) | DMG | 100.0 % very good | 99.6 % very good |
| Blaster Master Jr. (Europa) | DMG | 100.0 % very good | 99.6 % very good |
| Block Kuzushi GB (Japan) | SGB | 100.3 % very good | 100.2 % very good |
| Blodia (Japan) | DMG | 100.3 % very good | 100.3 % very good |
| Blues Brothers, The (USA) | DMG | 100.2 % very good | 100.2 % very good |
| Blues Brothers, The - Jukebox Adventure (USA) | DMG | 100.0 % very good | 100.0 % very good |
| Bo Jackson Hit and Run (USA) | DMG | 100.2 % very good | 100.2 % very good |
| Bob the Builder - Fix It Fun (Europa, En/Fr/De/Es/Nl) | CGB | 99.4 % very good | 87.3 % playable |
| Bob the Builder - Fix it Fun (Europa, En/Fr/It) | CGB | 99.4 % very good | 87.2 % playable |
| Bob the Builder - Fix it Fun (Europa, En/Sv/No/Da/Fi) | CGB | 99.4 % very good | 87.4 % playable |
| Boggle Plus (USA) | DMG | 100.0 % very good | 99.9 % very good |
| Bokujou Monogatari GB (Japan) | SGB | 100.0 % very good | 99.2 % very good |
| Bokujou Monogatari GB (Japan) (SGB Enhanced) (NP) | SGB | 100.0 % very good | 99.8 % very good |
| Bokujou Monogatari GB (Rev 1) (SGB Enhanced) (Japan) | SGB | 100.0 % very good | 99.2 % very good |
| Bomb Disposer (Sachen 4-in-1 Vol. 6) (Unl) | DMG | 100.0 % very good | 99.8 % very good |
| Bomb Jack (USA) | DMG | 100.1 % very good | 100.1 % very good |
| Bomber Boy (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Bomber King - Scenario 2 (Japan) | DMG | 100.0 % very good | 99.6 % very good |
| Bomberman Collection (Japan) | SGB | 100.0 % very good | 99.8 % very good |
| Bomberman GB (Japan) | SGB | 100.2 % very good | 100.1 % very good |
| Bomberman GB (USA) | SGB | 99.7 % very good | 98.9 % very good |
| Bomberman GB 2 (Japan) | SGB | 99.7 % very good | 99.0 % very good |
| Bomberman GB 3 (Japan) | SGB | 100.2 % very good | 99.8 % very good |
| Bomberman Quest (Europa) | CGB | 99.6 % very good | 97.5 % good |
| Bonk's Adventure (USA) | DMG | 100.0 % very good | 99.2 % very good |
| Bonk's Revenge (USA) | SGB | 100.1 % very good | 99.7 % very good |
| Booby Boys (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Boomer's Adventure in ASMIK World (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Boomer's Adventure in ASMIK World (USA) | DMG | 100.0 % very good | 100.0 % very good |
| Boomer's Adventure in ASMIK World 2 (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Boulder Dash (Japan) | DMG | 100.1 % very good | 93.9 % good |
| Boulder Dash (USA) | DMG | 100.1 % very good | 94.7 % good |
| Boxing (Japan) | DMG | 100.3 % very good | 99.8 % very good |
| Boxxle (USA) | DMG | 100.2 % very good | 100.2 % very good |
| Boxxle (USA/Europa) (Rev 1) | DMG | 100.2 % very good | 100.0 % very good |
| Boxxle 2 (USA) | DMG | 100.1 % very good | 100.0 % very good |
| Boy and His Blob, A - The Rescue of Princess Blobette (Europa) | DMG | 100.0 % very good | 100.0 % very good |
| Boy and His Blob, A - The Rescue of Princess Blobette (USA) | DMG | 100.0 % very good | 100.0 % very good |
| Brain Bender (Europa) | DMG | 100.0 % very good | 99.5 % very good |
| Brain Drain (Europa) | SGB | 100.1 % very good | 100.0 % very good |
| Brain Drain (Japan) | SGB | 100.1 % very good | 100.0 % very good |
| Brain Drain (USA) | SGB | 100.1 % very good | 100.0 % very good |
| Brainbender (USA) | DMG | 100.0 % very good | 99.5 % very good |
| Bram Stoker's Dracula (USA) | DMG | 100.0 % very good | 99.7 % very good |
| BreakThru! (USA) | DMG | 100.0 % very good | 100.0 % very good |
| Bubble Bobble (Europa) | CGB | 100.1 % very good | 99.9 % very good |
| Bubble Bobble (Japan) | DMG | 100.0 % very good | 99.8 % very good |
| Bubble Bobble (USA) | DMG | 100.0 % very good | 99.9 % very good |
| Bubble Bobble Jr. (Japan) | DMG | 100.0 % very good | 99.6 % very good |
| Bubble Bobble Part 2 (USA/Europa) | DMG | 100.0 % very good | 99.6 % very good |
| Bubble Ghost (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Bubble Ghost (USA) | DMG | 100.0 % very good | 100.0 % very good |
| Bubsy 2 (Europa) | DMG | 100.0 % very good | 100.0 % very good |
| Bubsy 2 (USA) | DMG | 100.0 % very good | 100.0 % very good |
| Bugs Bunny & Lola Bunny - Operation Carrots (Europa) | CGB | 100.1 % very good | 95.1 % good |
| Bugs Bunny (USA) | DMG | 100.1 % very good | 98.6 % very good |
| Bugs Bunny - Crazy Castle 4 (Europa) | CGB | 98.8 % very good | 95.6 % good |
| Bugs Bunny - Crazy Castle II (USA) | DMG | 101.8 % very good | 100.7 % very good |
| Bugs Bunny Collection (Japan) | SGB | 100.1 % very good | 100.1 % very good |
| Bugs Bunny Collection (Rev 1) (SGB Enhanced) (Japan) | SGB | 100.1 % very good | 100.1 % very good |
| Bugs Bunny et le Chateau des Catastrophes (Frankreich) | CGB | 98.8 % very good | 95.6 % good |
| A Bugs Life (Europa) | CGB | 98.9 % very good | 97.7 % good |
| Bundesliga Stars 2001 (Deutschland) | CGB | 86.1 % playable | 79.5 % limited |
| Burai Fighter Deluxe (Japan) | DMG | 100.0 % very good | 99.2 % very good |
| Burai Fighter Deluxe (USA/Europa) | DMG | 100.1 % very good | 96.5 % good |
| BurgerTime Deluxe (Welt) | DMG | 100.4 % very good | 100.3 % very good |
| Burning Paper (Japan) | DMG | 100.0 % very good | 99.7 % very good |
| Bust-A-Move 2 - Arcade Edition (USA) | DMG | 100.2 % very good | 99.5 % very good |
| Bust-A-Move 3 DX (USA) | DMG | 100.2 % very good | 100.1 % very good |
| Buster Brothers (USA) | DMG | 100.1 % very good | 90.7 % playable |
| Buzz Lightyear of Star Command (Deutschland) | CGB | 97.1 % good | 97.7 % good |
| Ca Da (Japan) | DMG | 100.0 % very good | 99.5 % very good |
| Cadillac II (Japan) | DMG | 100.1 % very good | 100.0 % very good |
| Caesars Palace (Europa) | DMG | 100.2 % very good | 100.2 % very good |
| Caesars Palace (Japan) | DMG | 100.6 % very good | 100.6 % very good |
| Caesars Palace (Rev 1) (USA) | DMG | 100.6 % very good | 100.6 % very good |
| Caesars Palace (USA) | DMG | 100.6 % very good | 100.6 % very good |
| Cannon Fodder (Europa) | CGB | 84.0 % playable | 76.4 % limited |
| Capcom Quiz (Japan) | DMG | 100.2 % very good | 100.2 % very good |
| Captain America and the Avengers (USA) | DMG | 100.1 % very good | 99.2 % very good |
| Captain Knick-Knack (Sachen) | DMG | 157.1 % very good | 122.2 % very good |
| Captain Tsubasa (Japan) | SGB | 102.5 % very good | 89.2 % playable |
| Captain Tsubasa VS (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Card Game (Japan) | DMG | 100.1 % very good | 100.1 % very good |
| Carl Lewis Athletics 2000 (Europa) | CGB | 98.2 % very good | 95.3 % good |
| Carmageddon (Deutschland) | CGB | 99.1 % very good | 97.1 % good |
| Casino Funpak (USA) | DMG | 100.0 % very good | 100.0 % very good |
| Casper (Europa) | DMG | 100.0 % very good | 100.0 % very good |
| Casper (Europa, En/Es/It) | CGB | 99.6 % very good | 98.0 % very good |
| Casper (Europa, En/Fr/De) | CGB | 99.6 % very good | 98.0 % very good |
| Casper (USA) | DMG | 100.0 % very good | 100.0 % very good |
| Castelian (Europa) | DMG | 100.0 % very good | 99.7 % very good |
| Castelian (USA) | DMG | 100.0 % very good | 99.7 % very good |
| Castle Quest (USA) | DMG | 100.0 % very good | 100.0 % very good |
| Castlevania - Legends (USA) | SGB | 100.0 % very good | 99.9 % very good |
| Castlevania - The Adventure (USA) (Castlevania Anniversary Collection) | DMG | 100.0 % very good | 99.9 % very good |
| Castlevania Adventure, The (Europa) | DMG | 100.0 % very good | 99.9 % very good |
| Castlevania Adventure, The (USA) | DMG | 100.0 % very good | 99.9 % very good |
| Castlevania II - Belmont's Revenge (USA) | DMG | 100.0 % very good | 99.9 % very good |
| Castlevania II - Belmont's Revenge (USA/Europa) (Castlevania Anniversary Collection) | DMG | 100.0 % very good | 99.9 % very good |
| Catrap (USA) | DMG | 100.0 % very good | 100.0 % very good |
| Catwoman (Europa) | CGB | 99.7 % very good | 98.6 % very good |
| Catz - Your Virtual Petz Palz (Europa) | CGB | 79.8 % limited | 72.2 % limited |
| Cave Noire (Japan) | DMG | 100.3 % very good | 100.3 % very good |
| Centipede (Europa) | DMG | 100.0 % very good | 99.9 % very good |
| Centipede (Europa) | CGB | 100.0 % very good | 97.2 % good |
| Centipede (USA) | DMG | 100.0 % very good | 99.8 % very good |
| Chacha Maru Panic (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Chachamaru Boukenki 3 - Abyss no Tou (Japan) | DMG | 100.0 % very good | 99.9 % very good |
| Chalvo 55 - Super Puzzle Action (Japan) | DMG | 100.9 % very good | 99.5 % very good |
| Championship Pool (USA) | DMG | 100.1 % very good | 99.4 % very good |
| Chase H.Q. (Japan) | DMG | 100.0 % very good | 87.5 % playable |
| Chase H.Q. (USA) | DMG | 100.0 % very good | 97.9 % good |
| Chase H.Q. - Secret Police (USA) | CGB | 100.1 % very good | 100.0 % very good |
| Chessmaster, The (Europa) | DMG | 100.8 % very good | 100.5 % very good |
| Chessmaster, The (Japan) | DMG | 100.8 % very good | 100.5 % very good |
| Chessmaster, The (USA) (Rev 1) | DMG | 100.2 % very good | 100.2 % very good |
| Chessmaster, The (USA/Europa) | DMG | 100.2 % very good | 100.2 % very good |
| Chibi Maruko-chan - Maruko Deluxe Gekijou (Japan) | SGB | 100.1 % very good | 94.0 % good |
| Chibi Maruko-chan - Okozukai Daisakusen (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Chibi Maruko-chan 2 - Deluxe Maruko World (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Chibi Maruko-chan 3 - Mezase! Game Taishou no Maki (Japan) | DMG | 100.0 % very good | 98.0 % very good |
| Chibi Maruko-chan 4 - Kore ga Nippon dayo! Ouji-sama (Japan) | DMG | 100.0 % very good | 95.6 % good |
| Chiki Chiki Tengoku (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Chiki Race (Japan) | DMG | 100.0 % very good | 99.9 % very good |
| Choplifter II (Japan) | DMG | 100.0 % very good | 98.6 % very good |
| Choplifter II - Rescue & Survive (Europa) | DMG | 100.0 % very good | 98.6 % very good |
| Choplifter II - Rescue & Survive (USA) | DMG | 100.0 % very good | 98.6 % very good |
| Choplifter III (Europa) | DMG | 100.0 % very good | 91.6 % playable |
| Chuck Rock (USA) | DMG | 100.0 % very good | 99.6 % very good |
| Chuugaku Eijukugo 350 (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Chuugaku Eitango 1700 (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Cliffhanger (USA/Europa) | DMG | 100.1 % very good | 98.5 % very good |
| Colin McRae Rally (Europa) | CGB | 91.8 % playable | 70.6 % limited |
| Collection Pocket (Japan) | SGB | 100.1 % very good | 100.0 % very good |
| College Slam (USA) | DMG | 100.1 % very good | 85.7 % playable |
| Command Master (Japan) | CGB | 80.3 % playable | 72.0 % limited |
| Contra (Japan) | DMG | 100.1 % very good | 100.1 % very good |
| Contra (Welt) (Contra Anniversary Collection) | DMG | 100.1 % very good | 100.1 % very good |
| Contra - The Alien Wars (USA) | SGB | 100.1 % very good | 97.5 % good |
| Contra Spirits (Japan) | SGB | 100.1 % very good | 97.6 % good |
| Cool Ball (USA) | DMG | 100.0 % very good | 100.0 % very good |
| Cool Bricks (Europa) | CGB | 96.9 % good | 95.9 % good |
| Cool Hand (Europa) | DMG | 100.0 % very good | 94.5 % good |
| Cool Hand (Europa) | CGB | 99.5 % very good | 98.1 % very good |
| Cool Hand (Fr/De) (Europa) | DMG | 100.0 % very good | 94.6 % good |
| Cool Spot (Europa) | DMG | 100.0 % very good | 99.7 % very good |
| Cool Spot (USA) | DMG | 100.0 % very good | 99.7 % very good |
| Cool World (USA) | DMG | 99.9 % very good | 99.0 % very good |
| Cosmo Tank (Japan) | DMG | 100.7 % very good | 95.6 % good |
| Cosmo Tank (USA) | DMG | 100.4 % very good | 99.4 % very good |
| Crayon Shin-Chan (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Crayon Shin-Chan 2 (Japan) | DMG | 100.1 % very good | 98.8 % very good |
| Crayon Shin-Chan 3 - Ora no Gokigen Athletic (Japan) | DMG | 100.0 % very good | 98.7 % very good |
| Crayon Shin-Chan 4 (Japan) | SGB | 100.3 % very good | 99.1 % very good |
| Crayon Shin-Chan 5 (Japan) | SGB | 100.0 % very good | 100.0 % very good |
| Crazy Bikers (Europa) | CGB | 94.6 % good | 86.1 % playable |
| Crazy Burger (Sachen) | DMG | 100.1 % very good | 94.6 % good |
| Croc (USA/Europa) | CGB | 99.7 % very good | 87.0 % playable |
| Croc 2 (USA/Europa) | CGB | 99.8 % very good | 97.1 % good |
| Cross Country Racing (Europa) | CGB | 98.7 % very good | 98.4 % very good |
| Crystal Clear | CGB | 100.0 % very good | 99.9 % very good |
| Crystal Quest (USA) | DMG | 100.0 % very good | 100.0 % very good |
| Cult Jump (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Cult Master - Ultraman ni Miserarete (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Cutthroat Island (USA) | DMG | 100.0 % very good | 99.8 % very good |
| Cyber Formula GPX (Japan) | DMG | 100.0 % very good | 93.0 % good |
| Cyraid (USA) | DMG | 100.0 % very good | 100.0 % very good |
| Daedalean Opus (USA) | DMG | 100.0 % very good | 100.0 % very good |
| Daffy Duck (SGB Enhanced) (USA/Europa) | SGB | 100.2 % very good | 98.9 % very good |
| Daffy Duck - The Marvin Missions (Europa) | DMG | 100.0 % very good | 99.9 % very good |
| Daffy Duck - The Marvin Missions (Japan) | SGB | 100.0 % very good | 98.7 % very good |
| Dai-2-Ji Super Robot Taisen G (Deutschland) | SGB | 88.8 % playable | 87.2 % playable |
| Daikatana (Europa, En/Fr/It) | CGB | 99.0 % very good | 97.5 % good |
| Daikatana (Europa, Fr/De/Es) | CGB | 99.1 % very good | 97.6 % good |
| Daisenryaku (Japan) | DMG | 100.2 % very good | 100.2 % very good |
| Dan Laser (Sachen) | DMG | 100.0 % very good | 100.0 % very good |
| Darkman (USA) | DMG | 100.0 % very good | 95.3 % good |
| Darkwing Duck (Deutschland) | DMG | 100.1 % very good | 99.0 % very good |
| Darkwing Duck (Europa) | DMG | 100.1 % very good | 98.8 % very good |
| Darkwing Duck (S) | DMG | 100.1 % very good | 98.9 % very good |
| Darkwing Duck (USA) | DMG | 100.1 % very good | 98.9 % very good |
| Daruman Busters (Japan) | DMG | 100.0 % very good | 99.6 % very good |
| Das Geheimnis der Happy Hippo-Insel (Deutschland) | CGB | 74.5 % limited | 61.8 % limited |
| David Beckham Soccer (Europa) | CGB | 95.0 % good | 93.9 % good |
| Days of Thunder (USA) | DMG | 100.2 % very good | 97.2 % good |
| Dead Heat Scramble (Japan) | DMG | 100.0 % very good | 99.9 % very good |
| Dead Heat Scramble (USA) | DMG | 100.0 % very good | 99.9 % very good |
| Deadly Skies (Europa) | CGB | 55.4 % barely | 50.4 % barely |
| Deep - Final Mission (Sachen) | DMG | 100.0 % very good | 97.6 % good |
| Defender-Joust (USA) | SGB | 100.0 % very good | 99.7 % very good |
| Deja Vu I & II - The Casebooks of Ace Harding (Europa, En/Fr) | CGB | 100.0 % very good | 99.5 % very good |
| Deja Vu I & II - The Casebooks of Ace Harding (Europa, Fr/De) | CGB | 99.9 % very good | 99.5 % very good |
| Denki Blocks (Europa) | CGB | 96.4 % good | 93.2 % good |
| Dennis (Europa) | DMG | 100.0 % very good | 99.4 % very good |
| Dennis the Menace (USA) | DMG | 100.0 % very good | 99.4 % very good |
| Densha de Go! (Unl) | CGB | 97.9 % good | 97.8 % good |
| Der Koenig der Loewen - Simbas grosses Abenteuer (Deutschland) | CGB | 99.2 % very good | 84.0 % playable |
| Desert Strike - Return to the Gulf (Europa) | SGB | 99.9 % very good | 93.6 % good |
| Desert Strike - Return to the Gulf (USA) | SGB | 99.9 % very good | 93.6 % good |
| Dexterity (USA) | DMG | 100.0 % very good | 99.9 % very good |
| Dick Tracy (USA) | DMG | 100.0 % very good | 100.0 % very good |
| Die Maus - Verrueckte Olympiade (Deutschland) | CGB | 90.9 % playable | 80.5 % playable |
| Die Monster AG (Deutschland) | CGB | 99.4 % very good | 89.4 % playable |
| Die Original Moorhuhn Jagd (Deutschland) | CGB | 92.4 % good | 85.8 % playable |
| Dig Dug (Europa) | DMG | 100.0 % very good | 100.0 % very good |
| Dig Dug (USA) | DMG | 100.0 % very good | 100.0 % very good |
| Dino Breeder (Japan) | SGB | 100.1 % very good | 95.2 % good |
| Dino Breeder (Rev 1) (SGB Enhanced) (Japan) | SGB | 100.2 % very good | 97.4 % good |
| Dino Breeder 2 (Japan) | SGB | 100.2 % very good | 96.1 % good |
| Dinosaur (Europa) | CGB | 98.3 % very good | 93.6 % good |
| Dinosaurus (USA) | CGB | 99.5 % very good | 98.6 % very good |
| Dirty Racing (Japan) | DMG | 100.0 % very good | 99.6 % very good |
| Disney's Mulan (USA) | SGB | 100.0 % very good | 92.5 % good |
| Disneys Tarzan (Deutschland) | CGB | 98.6 % very good | 89.7 % playable |
| Diva Starz (Deutschland) | CGB | 92.7 % good | 87.4 % playable |
| Diva Starz (Europa) | CGB | 83.1 % playable | 73.7 % limited |
| Diva Starz (Frankreich) | CGB | 92.6 % good | 86.4 % playable |
| DMG Gariba Boui (Japan) | SGB | 100.0 % very good | 100.0 % very good |
| Dodge Ball (Japan) | DMG | 100.1 % very good | 96.6 % good |
| Dodge Boy (Japan) | DMG | 100.1 % very good | 85.0 % playable |
| Dodge Danpei (Japan) | DMG | 100.0 % very good | 95.3 % good |
| Dogz - Your Virtual Petz Palz (Europa) | CGB | 79.7 % limited | 72.9 % limited |
| Donald Duck - Goin Quackers (Europa) | CGB | 99.2 % very good | 95.5 % good |
| Donald Duck in Maui Mallard (USA) | DMG | 100.1 % very good | 97.2 % good |
| Donkey Kong (SGB Enhanced) (UJ) | SGB | 100.3 % very good | 96.1 % good |
| Donkey Kong (Welt) (Rev 1) (SGB Enhanced) | SGB | 100.3 % very good | 98.8 % very good |
| Donkey Kong Country (USA/Europa) | CGB | 99.2 % very good | 98.4 % very good |
| Donkey Kong Land (Japan) | SGB | 100.1 % very good | 99.6 % very good |
| Donkey Kong Land (USA) | SGB | 100.0 % very good | 92.4 % good |
| Donkey Kong Land 2 (USA/Europa) | SGB | 100.0 % very good | 99.6 % very good |
| Donkey Kong Land III (Rev 1) (SGB Enhanced) (USA/Europa) | SGB | 100.0 % very good | 99.6 % very good |
| Donkey Kong Land III (USA) | SGB | 100.0 % very good | 99.6 % very good |
| Doraemon (Japan) | DMG | 100.0 % very good | 99.7 % very good |
| Doraemon 2 (Japan) | DMG | 100.6 % very good | 100.3 % very good |
| Doraemon DX 10 (Japan) | SGB | 100.0 % very good | 100.0 % very good |
| Doraemon Kart (Japan) | SGB | 100.0 % very good | 87.3 % playable |
| Doraemon no Study Boy 1 - Shou 1 Kokugo Kanji (Japan) | DMG | 100.3 % very good | 100.3 % very good |
| Doraemon no Study Boy 2 - Shou 1 Sansuu Keisan (Japan) | DMG | 100.3 % very good | 100.3 % very good |
| Doraemon no Study Boy 3 - Ku Ku Master (Japan) | DMG | 100.3 % very good | 100.0 % very good |
| Doraemon no Study Boy 4 - Shou ni Kokugo Kanji (Japan) | DMG | 100.2 % very good | 100.2 % very good |
| Doraemon no Study Boy 5 - Shou 2 Sansuu Keisan (Japan) | DMG | 101.0 % very good | 101.0 % very good |
| Doraemon no Study Boy 6 - Gakushuu Kanji Master 1006 (Japan) | DMG | 100.2 % very good | 100.2 % very good |
| Double Dragon (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Double Dragon (USA) | DMG | 100.0 % very good | 100.0 % very good |
| Double Dragon 2 (USA) | DMG | 100.0 % very good | 99.9 % very good |
| Double Dragon 3 (USA) | DMG | 100.0 % very good | 100.0 % very good |
| Double Dribble - 5 on 5 (USA) | DMG | 100.0 % very good | 95.0 % good |
| Double Yakuman (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Double Yakuman 2 (Japan) | DMG | 100.7 % very good | 100.3 % very good |
| Double Yakuman Jr (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Doug - Le Grande Aventure (Frankreich) | CGB | 96.3 % good | 96.5 % good |
| Dougs Big Game (Deutschland) | CGB | 96.3 % good | 96.3 % good |
| Dougs Big Game (Europa) | CGB | 95.0 % good | 94.8 % good |
| Dr. Franken (Europa) | DMG | 100.0 % very good | 99.9 % very good |
| Dr. Franken (Japan) | DMG | 100.4 % very good | 99.2 % very good |
| Dr. Franken (USA) | DMG | 100.4 % very good | 99.2 % very good |
| Dr. Franken II (USA/Europa) | DMG | 100.0 % very good | 99.3 % very good |
| Dr. Mario (Welt) | DMG | 100.0 % very good | 100.0 % very good |
| Dr. Mario (Welt) (Rev 1) | DMG | 100.0 % very good | 100.0 % very good |
| Dracula - Crazy Vampire (Europa) | CGB | 100.0 % very good | 97.7 % good |
| Dracula Densetsu (Japan) | DMG | 100.0 % very good | 99.9 % very good |
| Dracula Densetsu (Japan) (Castlevania Anniversary Collection) | DMG | 100.0 % very good | 99.9 % very good |
| Dracula Densetsu II (Japan) | DMG | 100.0 % very good | 99.9 % very good |
| Dracula Densetsu II (Japan) (Castlevania Anniversary Collection) | DMG | 100.0 % very good | 99.9 % very good |
| Dragon Ball Z - Gokuu Gekitouden (Japan) | SGB | 99.9 % very good | 99.8 % very good |
| Dragon Ball Z - Gokuu Hishouden (Japan) | SGB | 100.0 % very good | 99.1 % very good |
| Dragon Ball Z - Legendaere Superkaempfer (Deutschland) | CGB | 99.8 % very good | 99.8 % very good |
| Dragon Ball Z - Legendary Super Warriors (Europa) | CGB | 99.8 % very good | 99.8 % very good |
| Dragon Ball Z - Les Guerriers Legendaires (Frankreich) | CGB | 99.8 % very good | 99.8 % very good |
| Dragon Heart (Frankreich) | DMG | 100.1 % very good | 98.8 % very good |
| Dragon Heart (USA) | DMG | 100.0 % very good | 98.9 % very good |
| Dragon Quest Monsters (Deutschland) | CGB | 100.0 % very good | 98.6 % very good |
| Dragon Slayer Gaiden (Japan) | DMG | 100.1 % very good | 100.1 % very good |
| Dragon Slayer I (Japan) | DMG | 100.0 % very good | 99.4 % very good |
| Dragon Tail (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Dragon Tales - Dragon Wings (Europa) | CGB | 88.2 % playable | 71.3 % limited |
| Dragon Warrior I & II (USA) | CGB | 98.6 % very good | 90.0 % playable |
| Dragon Warrior III (USA) | CGB | 99.8 % very good | 99.8 % very good |
| Dragon's Lair (Japan) | DMG | 100.2 % very good | 98.1 % very good |
| Dragon's Lair - The Legend (Europa) | DMG | 100.0 % very good | 99.4 % very good |
| Dragon's Lair - The Legend (USA) | DMG | 100.2 % very good | 98.2 % very good |
| Driver (Europa) | CGB | 99.9 % very good | 99.7 % very good |
| Dropzone (Europa) | DMG | 100.0 % very good | 99.9 % very good |
| Dropzone (USA) | CGB | 100.0 % very good | 99.7 % very good |
| Duck Adventures (Sachen 4-in-1 Vol. 1) (Unl) | DMG | 100.0 % very good | 99.3 % very good |
| Duck Tales (Europa) | DMG | 100.0 % very good | 100.0 % very good |
| Duck Tales (Japan) | DMG | 100.1 % very good | 99.6 % very good |
| Duck Tales (USA) | DMG | 100.0 % very good | 100.0 % very good |
| Duck Tales 2 (Europa) | DMG | 100.0 % very good | 100.0 % very good |
| Duck Tales 2 (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Duck Tales 2 (USA) | DMG | 100.0 % very good | 100.0 % very good |
| Duke Nukem (Europa) | CGB | 99.6 % very good | 85.5 % playable |
| The Dukes of Hazzard - Racing for Home (Europa, En/Fr/De) | CGB | 96.3 % good | 84.3 % playable |
| Dungeonland (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| DX Bakenou (Japan) | DMG | 103.4 % very good | 103.4 % very good |
| DX Bakenou Z (Japan) | DMG | 100.3 % very good | 100.3 % very good |
| DX Bakenou Z (Japan) (Rev 1) | DMG | 100.3 % very good | 100.3 % very good |
| Dynablaster (Europa) | DMG | 100.0 % very good | 100.0 % very good |
| E.T. - The Extra-Terrestrial - Escape from Planet Earth (Europa) | CGB | 99.6 % very good | 99.6 % very good |
| E.T. - The Extra-Terrestrial and the Cosmic Garden (Europa) | CGB | 96.7 % good | 90.1 % playable |
| Earthworm Jim (Europa) | DMG | 100.3 % very good | 94.4 % good |
| Earthworm Jim (USA) | DMG | 100.3 % very good | 94.4 % good |
| Eijukugo Target 1000 (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Eitango Center 1500 (Japan) | DMG | 100.4 % very good | 100.4 % very good |
| Eitango Target 1900 (Japan) | DMG | 100.3 % very good | 100.3 % very good |
| Elevator Action (Japan) | DMG | 100.0 % very good | 99.6 % very good |
| Elevator Action (USA) | DMG | 100.0 % very good | 99.7 % very good |
| Elevator Action EX (Europa) | CGB | 98.9 % very good | 98.3 % very good |
| Elite Soccer (USA) | SGB | 100.1 % very good | 90.3 % playable |
| Elmo in Grouchland (Europa) | CGB | 86.6 % playable | 89.3 % playable |
| The Emperors New Groove (Europa) | CGB | 92.3 % good | 78.5 % limited |
| Emperors New Groove The E EnFrDeEsIt | CGB | 92.3 % good | 78.5 % limited |
| European Super League (Europa) | CGB | 75.4 % limited | 66.1 % limited |
| Evel Knievel (Europa) | CGB | 93.0 % good | 78.9 % limited |
| Exchanger (Japan) | SGB | 100.1 % very good | 99.9 % very good |
| Exodus - Journey to the Promised Land (USA) (Unl) | DMG | 100.0 % very good | 99.3 % very good |
| Explosive Brick '94 (Sachen) | DMG | 100.0 % very good | 100.0 % very good |
| Extra Bases! (USA) | DMG | 100.2 % very good | 97.4 % good |
| Extreme Ghostbusters (Europa) | CGB | 99.5 % very good | 85.2 % playable |
| F-1 Boy (Japan) | DMG | 100.0 % very good | 99.9 % very good |
| F-1 Race (Welt) | DMG | 100.0 % very good | 100.0 % very good |
| F-1 Race (Welt) (Rev 1) | DMG | 100.0 % very good | 100.0 % very good |
| F-1 Racing Championship (Europa) | CGB | 66.2 % limited | 60.2 % limited |
| F-1 Spirit (Japan) | DMG | 100.1 % very good | 100.0 % very good |
| F-1 World Grand Prix (USA) | CGB | 100.0 % very good | 99.9 % very good |
| F-1 World Grand Prix II (Europa) | CGB | 70.8 % limited | 65.2 % limited |
| F-15 Strike Eagle (USA) | DMG | 100.0 % very good | 97.5 % good |
| The F.A. Premier League Stars 2001 (USA) | CGB | 99.9 % very good | 99.8 % very good |
| F1 Championship Season 2000 (Europa) | CGB | 94.9 % good | 82.5 % playable |
| F1 Pole Position (USA/Europa) | DMG | 100.0 % very good | 99.4 % very good |
| F1 Racing Championship E EnFrDeEsIt | CGB | 66.2 % limited | 60.2 % limited |
| Faceball 2000 (USA) | DMG | 100.0 % very good | 99.9 % very good |
| Fairy Tale's Club (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Family Jockey (Japan) | DMG | 100.0 % very good | 99.7 % very good |
| Family Jockey 2 (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Famista (Japan) | DMG | 100.2 % very good | 97.3 % good |
| Famista 2 (Japan) | DMG | 100.3 % very good | 96.4 % good |
| Famista 3 (Japan) | DMG | 100.3 % very good | 97.2 % good |
| Fastest Lap (UJ) | DMG | 101.7 % very good | 101.6 % very good |
| Fastest Lap (USA) | DMG | 101.7 % very good | 101.6 % very good |
| Felix the Cat (USA) | DMG | 100.1 % very good | 99.8 % very good |
| Ferrari - Grand Prix Challenge (Japan) | DMG | 100.0 % very good | 99.8 % very good |
| Ferrari - Grand Prix Challenge (USA) | DMG | 100.0 % very good | 95.1 % good |
| Fidgetts, The (Japan) | DMG | 100.0 % very good | 99.6 % very good |
| Fidgetts, The (USA/Europa) | DMG | 100.0 % very good | 99.8 % very good |
| FIFA - Road to World Cup 98 (Rev 1) (SGB Enhanced) (Europa) | SGB | 100.0 % very good | 87.4 % playable |
| FIFA International Soccer (USA) | SGB | 100.0 % very good | 82.0 % playable |
| FIFA Soccer '96 (USA/Europa) | SGB | 100.1 % very good | 83.7 % playable |
| FIFA Soccer '97 (USA) [512-Byte-Kopierer-Header entfernt] | DMG | 99.9 % very good | 86.2 % playable |
| FIFA Soccer '98 - Road to the World Cup (USA) | SGB | 100.0 % very good | 87.4 % playable |
| Fighting Simulator 2in1 - Flying Warriors (USA) | DMG | 100.1 % very good | 99.3 % very good |
| Final Fantasy 4 (Unl) | DMG | 100.0 % very good | 98.8 % very good |
| Final Fantasy Adventure (USA) | DMG | 100.0 % very good | 100.0 % very good |
| Final Fantasy Adventure (Welt) (Collection of Mana) | DMG | 100.0 % very good | 100.0 % very good |
| Final Fantasy Legend II (USA) | DMG | 100.0 % very good | 98.6 % very good |
| Final Fantasy Legend II (Welt) (Collection of SaGa) | DMG | 100.0 % very good | 98.6 % very good |
| Final Fantasy Legend III (USA) | DMG | 100.0 % very good | 97.8 % good |
| Final Fantasy Legend III (Welt) (Collection of SaGa) | DMG | 100.0 % very good | 97.8 % good |
| Final Fantasy Legend, The (USA) | DMG | 100.0 % very good | 97.3 % good |
| Final Fantasy Legend, The (Welt) (Collection of SaGa) | DMG | 100.0 % very good | 97.3 % good |
| Final Reverse (Japan) | DMG | 100.3 % very good | 100.0 % very good |
| Fire Dragon (Unl) | DMG | 100.2 % very good | 100.0 % very good |
| Fire Fighter (USA) | DMG | 100.0 % very good | 99.7 % very good |
| Fish Dude (USA) | DMG | 100.0 % very good | 100.0 % very good |
| The Fish Files (Europa) | CGB | 57.1 % barely | 43.7 % barely |
| Fist of the North Star (USA) | DMG | 100.1 % very good | 100.0 % very good |
| Fix & Foxi - Episode 1 Lupo (Europa) | CGB | 98.0 % very good | 90.6 % playable |
| Flappy Special (Japan) | DMG | 100.0 % very good | 99.4 % very good |
| Flash, The (USA) | DMG | 99.1 % very good | 84.4 % playable |
| Fleet Commander VS (Japan) | DMG | 100.3 % very good | 99.9 % very good |
| The Flintstones - Burgertime in Bedrock (Europa) | CGB | 97.5 % good | 96.6 % good |
| Flintstones, The (USA) | DMG | 100.0 % very good | 100.0 % very good |
| Flintstones, The - King Rock Treasure Island (USA) | DMG | 100.1 % very good | 99.0 % very good |
| Flipper & Lopaka E M10 | CGB | 99.6 % very good | 96.5 % good |
| Flipull (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Flipull (Unl) [p2] | DMG | 100.0 % very good | 100.0 % very good |
| Flipull (USA) | DMG | 100.0 % very good | 100.0 % very good |
| Football International (USA) | DMG | 100.5 % very good | 90.5 % playable |
| Foreman for Real (Japan) | DMG | 100.7 % very good | 100.7 % very good |
| Foreman for Real (USA) | DMG | 100.7 % very good | 100.7 % very good |
| Fort Boyard (Europa) | CGB | 98.8 % very good | 97.8 % good |
| Fortified Zone (USA) | DMG | 100.1 % very good | 100.1 % very good |
| Frank Thomas' Big Hurt Baseball (USA) | DMG | 100.2 % very good | 99.9 % very good |
| Freestyle Scooter (Europa) | CGB | 82.0 % playable | 67.1 % limited |
| Frisky Tom (Japan) | SGB | 100.0 % very good | 99.7 % very good |
| Frogger (Europa) | CGB | 100.1 % very good | 100.1 % very good |
| Frogger (USA) | DMG | 100.0 % very good | 100.0 % very good |
| From TV Animation Slam Dunk - Gakeppuchi no Kesshou League (Japan) | SGB | 100.1 % very good | 100.0 % very good |
| From TV Animation Slam Dunk 2 - Zenkoku heno Tip Off (Japan) | SGB | 102.2 % very good | 94.6 % good |
| From TV Animation Slam Dunk Limited Edition (Japan) | SGB | 101.4 % very good | 97.5 % good |
| Frommer's Personal Organizer (USA) | DMG | 100.0 % very good | 99.6 % very good |
| Frommer's Travel Guide (USA) | DMG | 100.0 % very good | 97.4 % good |
| Funny Field (Japan) | DMG | 100.0 % very good | 99.9 % very good |
| Fushigi na Blobby - Princess Blob o Tsukue! (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Fushigi no Dungeon - Fuurai no Shiren GB (Japan) | SGB | 100.8 % very good | 95.8 % good |
| G1 King - 3 Biki no Yosouya (Japan) | DMG | 101.4 % very good | 101.4 % very good |
| Galaga & Galaxian (Europa) | SGB | 100.1 % very good | 100.0 % very good |
| Galaga & Galaxian (Japan) | SGB | 100.0 % very good | 100.0 % very good |
| Galaga & Galaxian (USA) | SGB | 100.1 % very good | 100.0 % very good |
| Game & Watch Gallery (Europa) | SGB | 100.7 % very good | 99.5 % very good |
| Game & Watch Gallery (SGB Enhanced) (USA) | SGB | 100.7 % very good | 99.5 % very good |
| Game & Watch Gallery (USA) | SGB | 100.7 % very good | 99.5 % very good |
| Game & Watch Gallery 2 (Japan) | SGB | 100.3 % very good | 100.1 % very good |
| Game Boy Controller Kensa Cartridge (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Game Boy Datenlogger 1 (Deutschland) (v1.0) (GBD1) (Unl) | CGB | 100.2 % very good | 99.5 % very good |
| Game Boy Digital Sampling Oscilloscope (Europa) (v3.6) (GBDSO) (Unl) | DMG | 100.0 % very good | 96.5 % good |
| Game Boy Wars Turbo - Famitsu Version (SGB Enhanced) (Japan) | SGB | 100.0 % very good | 100.0 % very good |
| Game of Harmony, The (USA) | DMG | 98.5 % very good | 98.0 % very good |
| Gameboy Camera (USA/Europa) – **not supported** | SGB | 107.7 % very good | 100.0 % very good |
| Gameboy Camera Gold - Zelda Edition (USA) – **not supported** | SGB | 107.7 % very good | 100.0 % very good |
| Gameboy Gallery (Japan) | SGB | 103.3 % very good | 100.3 % very good |
| Gameboy Gallery (USA) | SGB | 100.0 % very good | 100.0 % very good |
| Gameboy Gallery 2 (A) | SGB | 100.7 % very good | 99.5 % very good |
| Gameboy Gallery 3 (A) | CGB | 100.3 % very good | 100.1 % very good |
| Gameboy Smart Card (CCL Copier) (Unl) | DMG | 0.0 % not playable | 0.0 % not playable |
| Gameboy Wars (Japan) | DMG | 100.1 % very good | 100.1 % very good |
| Gameboy Wars Turbo (Japan) | SGB | 100.0 % very good | 100.0 % very good |
| Gamera - Daikai Jukuchuu Kessen (Japan) | SGB | 99.4 % very good | 99.0 % very good |
| Games Frenzy (Europa) | CGB | 100.0 % very good | 99.9 % very good |
| Ganbare Goemon (Japan) | DMG | 100.0 % very good | 99.6 % very good |
| Ganbare Goemon 2 (Japan) | SGB | 100.0 % very good | 99.4 % very good |
| Ganbaruga (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Ganso!! Yancha Maru (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Garfield Labyrinth (Europa) | DMG | 100.2 % very good | 99.4 % very good |
| Gargoyle's Quest (Europa) (Rev 1) | DMG | 100.0 % very good | 100.0 % very good |
| Gargoyle's Quest - Ghosts'n Goblins (USA/Europa) | DMG | 100.0 % very good | 100.0 % very good |
| Gauntlet II (USA) | DMG | 100.0 % very good | 99.3 % very good |
| GB Basketball (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| GB Gamejack 16M Test Program (Unl) | DMG | 100.0 % very good | 100.0 % very good |
| GB Gamejack 16M V2.00 (Unl) | DMG | 101.3 % very good | 100.7 % very good |
| GB Gamejack 64M (Unl) | DMG | 101.3 % very good | 100.7 % very good |
| GB Genjin (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| GB Genjin 2 (Japan) | SGB | 100.1 % very good | 98.4 % very good |
| GB Genjin Collection (Japan) | SGB | 100.0 % very good | 99.9 % very good |
| GB Genjin Land - Viva Chikkun Oukoku (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| GB Pachislot Hissyouhou Jr. (Japan) | DMG | 100.0 % very good | 99.3 % very good |
| GBKiss Mini Games (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Gear Works (USA) | DMG | 99.9 % very good | 90.3 % playable |
| Gem Gem (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Genjin Cottu (Japan) | SGB | 100.0 % very good | 99.9 % very good |
| Gensan 2 (Japan) | DMG | 100.0 % very good | 99.1 % very good |
| Gensan Quiz (Japan) | DMG | 100.1 % very good | 99.1 % very good |
| George Foreman's KO Boxing (USA) | DMG | 100.2 % very good | 88.5 % playable |
| Getaway, The (USA) | DMG | 100.0 % very good | 99.9 % very good |
| Gex - Enter the Gecko (USA, Europa) | CGB | 100.0 % very good | 89.0 % playable |
| Gex 3 - Deep Cover Gecko (Europa) | CGB | 78.5 % limited | 68.3 % limited |
| Ghostbusters II (Japan) | DMG | 100.0 % very good | 98.5 % very good |
| Ghostbusters II (USA/Europa) | DMG | 100.0 % very good | 98.8 % very good |
| Gift (Demo Version) (Europa) | CGB | 100.1 % very good | 99.7 % very good |
| Gift (Europa) | CGB | 100.0 % very good | 96.3 % good |
| Gifty (Deutschland) | CGB | 100.0 % very good | 96.3 % good |
| Ginga (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Go Go Ackman (Japan) | SGB | 100.0 % very good | 95.1 % good |
| Go Go Hitchike (Japan) | SGB | 99.7 % very good | 99.4 % very good |
| Go! Go! Tank (Japan) | DMG | 100.1 % very good | 100.1 % very good |
| Go! Go! Tank (USA) | DMG | 100.0 % very good | 100.0 % very good |
| Goal! (Europa) | DMG | 100.2 % very good | 88.9 % playable |
| Goal! (USA) | DMG | 100.2 % very good | 89.0 % playable |
| God Medicine (Japan) | DMG | 100.0 % very good | 98.4 % very good |
| God Medicine FB (Japan) | SGB | 100.0 % very good | 98.3 % very good |
| Godzilla (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Godzilla (USA) | DMG | 100.3 % very good | 100.1 % very good |
| Godzilla - The Series (Europa) | CGB | 99.7 % very good | 84.6 % playable |
| Godzilla - The Series - Monster Wars (Europa) | CGB | 99.6 % very good | 87.6 % playable |
| Gojira (Japan) | DMG | 99.7 % very good | 99.1 % very good |
| Gold and Glory - The Road to El Dorado (Europa) | CGB | 99.5 % very good | 99.2 % very good |
| Golden Goal (Deutschland) | CGB | 72.2 % limited | 62.7 % limited |
| Golden Goal (Europa) | CGB | 71.8 % limited | 62.2 % limited |
| Golf (Welt) | DMG | 100.1 % very good | 100.1 % very good |
| Golf Classic (USA) | SGB | 100.0 % very good | 90.8 % playable |
| Goukaku Boy GOLD - Shikakui Atama o Maruku Suru - Joushiki no Sho (IE Institute) (Japan) | DMG | 100.0 % very good | 91.0 % playable |
| Goukaku Boy GOLD - Shikakui Atama o Maruku Suru - Joushiki no Sho (Imagineer) (Japan) | DMG | 100.0 % very good | 90.2 % playable |
| Goukaku Boy GOLD - Shikakui Atama o Maruku Suru - Kanji no Tatsujin (Imagineer) (Japan) | DMG | 100.0 % very good | 97.0 % good |
| Goukaku Boy GOLD - Shikakui Atama o Maruku Suru - Kanji no Tatsujin (Japan) (IE Institute) | DMG | 100.0 % very good | 97.0 % good |
| Goukaku Boy GOLD - Shikakui Atama o Maruku Suru - Keisan no Tatsujin (Imagineer) (Japan) | DMG | 100.0 % very good | 97.1 % good |
| Goukaku Boy GOLD - Shikakui Atama o Maruku Suru - Keisan no Tatsujin (Japan) (IE Institute) | DMG | 100.0 % very good | 97.0 % good |
| Goukaku Boy GOLD - Shikakui Atama o Maruku Suru - Zukei no Tatsujin (Japan) | DMG | 100.0 % very good | 97.5 % good |
| Goukaku Boy Series - Gakken - Yojijukugo 288 (Japan) | DMG | 102.1 % very good | 101.7 % very good |
| Goukaku Boy Series - Shikakui Atama o Maruku Suru - Kokugo Battle Hen (IE Institute) (Japan) | DMG | 100.2 % very good | 99.6 % very good |
| Goukaku Boy Series - Shikakui Atama o Maruku Suru - Kokugo Battle Hen (Imagineer) (Japan) | DMG | 100.2 % very good | 98.6 % very good |
| Goukaku Boy Series - Shikakui Atama o Maruku Suru - Rika Battle Hen (IE Institute) (Japan) | DMG | 100.6 % very good | 99.2 % very good |
| Goukaku Boy Series - Shikakui Atama o Maruku Suru - Rika Battle Hen (Imagineer) (Japan) | DMG | 100.6 % very good | 99.1 % very good |
| Goukaku Boy Series - Shikakui Atama o Maruku Suru - Sansuu Battle Hen (IE Institute) (Japan) | DMG | 100.6 % very good | 100.5 % very good |
| Goukaku Boy Series - Shikakui Atama o Maruku Suru - Sansuu Battle Hen (Imagineer) (Japan) | DMG | 100.6 % very good | 100.5 % very good |
| Goukaku Boy Series - Shikakui Atama o Maruku Suru - Shakai Battle Hen (IE Institute) (Japan) | DMG | 100.8 % very good | 97.6 % good |
| Goukaku Boy Series - Shikakui Atama o Maruku Suru - Shakai Battle Hen (Imagineer) (Japan) | DMG | 100.8 % very good | 97.5 % good |
| Goukaku Boy Series - Shikakui Atama o Maruku Suru - Suuji de Asobou Sansuu Hen (Rev 1) (Japan) | DMG | 101.3 % very good | 100.9 % very good |
| Gourmet Paradise (USA) | DMG | 100.0 % very good | 100.0 % very good |
| Gradius - The Interstellar Assault (USA) | DMG | 100.0 % very good | 99.3 % very good |
| Grand Prix (USA/Europa) | DMG | 100.0 % very good | 99.9 % very good |
| Grand Theft Auto (Europa) | CGB | 83.4 % playable | 83.0 % playable |
| Grand Theft Auto 2 (Europa) | CGB | 68.6 % limited | 60.3 % limited |
| Great Greed (USA) | DMG | 100.0 % very good | 100.0 % very good |
| Gremlins 2 - The New Batch (Welt) | DMG | 100.0 % very good | 99.6 % very good |
| Gremlins Unleashed (Europa) | CGB | 99.1 % very good | 99.0 % very good |
| The Grinch (Europa) | CGB | 100.0 % very good | 99.4 % very good |
| Gurander Musashi RV (Japan) | SGB | 99.8 % very good | 99.6 % very good |
| Gute Zeiten Schlechte Zeiten Quiz (Deutschland) | CGB | 99.8 % very good | 98.8 % very good |
| Hal Wrestling (USA) | DMG | 100.0 % very good | 99.9 % very good |
| Halloween Racer (Europa) | CGB | 79.3 % limited | 63.5 % limited |
| Hammerin' Harry - Ghost Building Company (Japan) | DMG | 99.7 % very good | 98.8 % very good |
| Hammerin' Harry - Ghost Building Company (USA) | DMG | 99.7 % very good | 98.7 % very good |
| Hamtaro - Ham-Hams Unite (Europa) | CGB | 99.9 % very good | 94.9 % good |
| Harvest Moon (Deutschland) | CGB | 99.5 % very good | 99.5 % very good |
| Harvest Moon (Europa) | CGB | 99.5 % very good | 99.5 % very good |
| Harvest Moon 2 GBC (Deutschland) | CGB | 98.7 % very good | 97.0 % good |
| Harvest Moon 2 GBC (Europa) | CGB | 98.7 % very good | 97.1 % good |
| Harvest Moon GB (USA) | SGB | 99.6 % very good | 98.9 % very good |
| Hatris (USA) | DMG | 100.0 % very good | 100.0 % very good |
| Hayaosi Kuizu - The King of Quiz (Japan) | SGB | 100.1 % very good | 99.3 % very good |
| Head On (Japan) | DMG | 100.5 % very good | 100.5 % very good |
| Heavyweight Championship Boxing (USA) | DMG | 100.1 % very good | 99.8 % very good |
| Heiankyo Alien (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Heiankyo Alien (USA) | DMG | 100.0 % very good | 100.0 % very good |
| Hercules (USA) | SGB | 99.9 % very good | 96.4 % good |
| Hercules - The Legendary Journeys (USA) | CGB | 97.6 % good | 79.9 % limited |
| Hercules Eikou (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Heroes of Might and Magic (Europa) | CGB | 94.5 % good | 91.0 % playable |
| Higashio Osamu Kanshuu Pro Yakyuu Stadium '91 (Japan) | DMG | 100.0 % very good | 95.9 % good |
| Higashio Osamu Kanshuu Pro Yakyuu Stadium '92 (Japan) | DMG | 100.1 % very good | 95.0 % good |
| High Stakes Gambling (USA) | DMG | 100.0 % very good | 100.0 % very good |
| Hinsyutu Eibunpo (Japan) | DMG | 101.4 % very good | 101.1 % very good |
| Hiryuu Gaiden (Japan) | DMG | 100.1 % very good | 99.3 % very good |
| Hit the Ice (USA/Europa) | DMG | 100.1 % very good | 95.8 % good |
| Hitoride Dekirumon - Cooking Densetsu (Japan) | DMG | 100.1 % very good | 100.0 % very good |
| Hoi Hoi - Gameboy Ban (Japan) | DMG | 100.2 % very good | 100.1 % very good |
| Hokuto no Ken - Fist of the North Star (Japan) | DMG | 100.1 % very good | 100.0 % very good |
| Hollywood Pinball (Europa) | CGB | 98.3 % very good | 98.0 % very good |
| Holy Magic Century (Europa) | CGB | 100.1 % very good | 100.1 % very good |
| Home Alone (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Home Alone (USA) | DMG | 100.0 % very good | 100.0 % very good |
| Home Alone 2 (USA) [512-Byte-Kopierer-Header entfernt] | DMG | 100.1 % very good | 100.1 % very good |
| Hon Shougi (Japan) | SGB | 100.0 % very good | 99.5 % very good |
| Hong Kong (Japan) | DMG | 100.2 % very good | 100.2 % very good |
| Honmei Boy (Japan) | DMG | 102.2 % very good | 102.2 % very good |
| Hook (Europa) | DMG | 100.2 % very good | 98.3 % very good |
| Hook (Japan) | DMG | 100.2 % very good | 100.2 % very good |
| Hook (USA) | DMG | 100.2 % very good | 100.2 % very good |
| Hoshi no Kirby (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Hoshi no Kirby (Rev 1) (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Hoshi no Kirby 2 (SGB Enhanced) (Japan) | SGB | 100.0 % very good | 99.6 % very good |
| Houghton Mifflin Spell Checker and Calculator (USA) | DMG | 100.0 % very good | 100.0 % very good |
| Hudson Hawk (Japan) | DMG | 100.0 % very good | 99.5 % very good |
| Hudson Hawk (USA) | DMG | 100.0 % very good | 95.5 % good |
| Hugo (Europa) | SGB | 101.5 % very good | 100.0 % very good |
| Hugo - Black Diamond Fever E M11 | CGB | 99.3 % very good | 96.1 % good |
| Hugo - The Evil Mirror (Europa) | CGB | 99.5 % very good | 96.3 % good |
| Hugo 2 (Deutschland) | DMG | 100.1 % very good | 99.7 % very good |
| Hugo 2.5 (Deutschland) | CGB | 86.2 % playable | 81.2 % playable |
| Humans, The (Europa) | DMG | 100.0 % very good | 99.9 % very good |
| Humans, The (USA) | DMG | 100.0 % very good | 99.9 % very good |
| Hunchback of Notre Dame, The - Topsy Turvy Games (USA) | SGB | 92.5 % good | 80.9 % playable |
| Hunt for Red October, The (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Hunt for Red October, The (USA) | DMG | 100.1 % very good | 98.6 % very good |
| Hype - The Time Quest (Europa) (M8) | CGB | 99.3 % very good | 93.8 % good |
| Hyper Black Bass '95 (Japan) | DMG | 100.1 % very good | 99.8 % very good |
| Hyper Black Bass (Japan) | DMG | 100.1 % very good | 99.8 % very good |
| Hyper Dunk (USA) | DMG | 100.0 % very good | 95.0 % good |
| Hyper Lode Runner (Welt) (Rev 1) | DMG | 100.0 % very good | 100.0 % very good |
| Ikari no Yousai (Japan) | DMG | 100.1 % very good | 100.0 % very good |
| Ikari no Yousai 2 (Japan) | DMG | 100.0 % very good | 99.8 % very good |
| In Your Face (USA) | DMG | 100.3 % very good | 99.9 % very good |
| Incredible Crash Dummies, The (USA) | DMG | 100.0 % very good | 99.7 % very good |
| Indiana Jones and the Last Crusade (Japan) | DMG | 100.0 % very good | 92.9 % good |
| Indiana Jones and the Last Crusade (USA/Europa) | DMG | 100.0 % very good | 92.9 % good |
| InfoGenius Systems - Personal Organizer with Phone Book (Europa) | DMG | 100.0 % very good | 99.6 % very good |
| Initial D Gaiden (Japan) | SGB | 100.0 % very good | 99.5 % very good |
| Inspector Gadget - Operation Madkactus (Europa) | CGB | 98.0 % very good | 80.0 % playable |
| International Karate (Europa) | CGB | 68.0 % limited | 69.6 % limited |
| International Superstar Soccer '99 (USA) | CGB | 100.0 % very good | 84.2 % playable |
| International Superstar Soccer (USA) | SGB | 100.0 % very good | 88.2 % playable |
| International Superstar Soccer 2000 (Europa) | CGB | 82.9 % playable | 71.0 % limited |
| International Track & Field (Europa) | CGB | 99.2 % very good | 97.7 % good |
| International Track & Field - Summer Games (Europa) | CGB | 101.5 % very good | 94.3 % good |
| Iron League (Japan) | DMG | 100.0 % very good | 97.9 % good |
| Ironman - X-O Manowar in Heavy Metal (USA) | SGB | 100.1 % very good | 99.5 % very good |
| Ishido (USA) | DMG | 100.0 % very good | 96.7 % good |
| Ishidou (Japan) | DMG | 100.0 % very good | 98.0 % very good |
| Itchy & Scratchy - Miniature Golf Madness (USA) | DMG | 100.0 % very good | 97.4 % good |
| Itsudemo Nyanto Wonderful (Japan) | SGB | 100.0 % very good | 100.0 % very good |
| J.Cup Soccer (Japan) | DMG | 100.2 % very good | 89.2 % playable |
| J.League Big Wave Soccer (Japan) | SGB | 99.5 % very good | 93.2 % good |
| J.League Fighting Soccer (Japan) | DMG | 100.4 % very good | 100.4 % very good |
| J.League Live '95 (Japan) | SGB | 100.0 % very good | 100.0 % very good |
| J.League Supporter Soccer (Japan) | SGB | 100.0 % very good | 99.8 % very good |
| J.League Winning Goal (Japan) | DMG | 100.0 % very good | 99.9 % very good |
| Jack Nicklaus Golf (Frankreich) | DMG | 100.2 % very good | 100.1 % very good |
| Jack Nicklaus Golf (USA) | DMG | 100.1 % very good | 100.1 % very good |
| James Bond 007 (SGB Enhanced) (USA/Europa) | SGB | 100.2 % very good | 100.2 % very good |
| Jankenman (Japan) | DMG | 100.0 % very good | 98.7 % very good |
| Janshirou (Japan) | DMG | 100.1 % very good | 100.1 % very good |
| Janshirou 2 (Japan) | DMG | 100.1 % very good | 100.1 % very good |
| Jantaku Boy (Japan) | DMG | 100.2 % very good | 96.9 % good |
| Jay und Die Spielzeugdiebe (Deutschland) | CGB | 100.0 % very good | 98.4 % very good |
| Jeep Jamboree (USA) | DMG | 100.0 % very good | 97.4 % good |
| Jelly Boy (USA) | DMG | 100.1 % very good | 99.9 % very good |
| Jeopardy! (USA) | DMG | 100.0 % very good | 99.9 % very good |
| Jeopardy! - Platinum Edition (SGB Enhanced) (USA) | SGB | 100.0 % very good | 100.0 % very good |
| Jeopardy! - Sports Edition (USA) | DMG | 100.0 % very good | 100.0 % very good |
| Jeopardy! - Teen Tournament (USA) | SGB | 100.0 % very good | 100.0 % very good |
| Jetsons, The (USA) | DMG | 100.0 % very good | 99.4 % very good |
| Jida Igeki (Japan) | DMG | 101.6 % very good | 101.6 % very good |
| Jikuu Senki Mu (Japan) | DMG | 100.1 % very good | 98.9 % very good |
| Jim Henson's Bear in the Big Blue House (Europa) | CGB | 59.9 % barely | 52.1 % barely |
| Jim Hensons Muppets (Europa) | CGB | 98.5 % very good | 94.2 % good |
| Jimmy Connors Tennis (Japan) | DMG | 100.0 % very good | 98.0 % very good |
| Jimmy Connors Tennis (USA) | DMG | 100.0 % very good | 98.0 % very good |
| Jimmy White's Cueball (Europa) | CGB | 97.3 % good | 96.7 % good |
| Jinsei (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Jinsei Game (Japan) | SGB | 100.1 % very good | 99.9 % very good |
| Jissen Mahjong Kyoshitsu (Japan) | SGB | 101.5 % very good | 100.8 % very good |
| Joe & Mac (USA) | DMG | 100.0 % very good | 100.0 % very good |
| Joe & Mac - Caveman Ninja (Europa) | DMG | 100.2 % very good | 95.8 % good |
| Jordan vs Bird - One-on-One (Japan) | DMG | 100.0 % very good | 92.3 % good |
| Jordan vs Bird - One-on-One (USA) | DMG | 100.0 % very good | 92.3 % good |
| Joshua & the Battle of Jericho (USA) (Unl) | DMG | 100.0 % very good | 99.9 % very good |
| Judge Dredd (Japan) | DMG | 100.0 % very good | 99.5 % very good |
| Judge Dredd (USA) | DMG | 100.0 % very good | 99.6 % very good |
| The Jungle Book - Mowglis Wild Adventure (Europa) | CGB | 91.7 % playable | 82.9 % playable |
| Jungle Book, The (USA) | DMG | 100.0 % very good | 99.7 % very good |
| Jungle Strike (Europa) | DMG | 100.2 % very good | 100.1 % very good |
| Jungle Strike (USA) | DMG | 100.2 % very good | 100.1 % very good |
| Jungle Wars (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Jurassic Boy 2 (Europa) | CGB | 100.1 % very good | 98.6 % very good |
| Jurassic Park (Europa) | DMG | 100.0 % very good | 99.6 % very good |
| Jurassic Park (USA) | DMG | 100.1 % very good | 88.5 % playable |
| Jurassic Park - Lost World, The (USA) | SGB | 100.0 % very good | 99.6 % very good |
| Jurassic Park 2 - The Chaos Continues (USA/Europa) | DMG | 100.0 % very good | 99.9 % very good |
| Jurassic Park 3 (Unl) | DMG | 100.1 % very good | 97.7 % good |
| Kachiu Mayoso Keiba Kizoku Ex '94 (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Kachiu Mayoso Keiba Kizoku Ex '95 (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Kaeptn Blaubaer - Die verrueckte Schatzsuche (Deutschland) | CGB | 98.2 % very good | 97.6 % good |
| Kaeruno Tameni (Japan) | DMG | 100.2 % very good | 95.3 % good |
| Kaguyahime (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Kaisen Game - Radarmission (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Kandume Monsters (Japan) | SGB | 87.0 % playable | 80.7 % playable |
| Kanjiro (Japan) | SGB | 96.5 % good | 96.1 % good |
| Kanyoku Kotowaza 210 (Japan) | DMG | 102.0 % very good | 101.6 % very good |
| Karamucho Ziken (Japan) | SGB | 97.9 % good | 97.6 % good |
| Kaseki Reborn (Japan) | SGB | 96.7 % good | 96.3 % good |
| Kaseki Sousei Reborn (Japan) (Rev 1) (SGB Enhanced) | SGB | 96.7 % good | 96.3 % good |
| Kattobi Road (Japan) | DMG | 100.0 % very good | 99.9 % very good |
| Kawa no Nushi Tsuri 3 (Japan) | SGB | 99.8 % very good | 88.7 % playable |
| Keep the Balance (Europa) | CGB | 91.4 % playable | 73.2 % limited |
| Keiba Kizoku (Japan) | DMG | 100.0 % very good | 99.1 % very good |
| Keitai Keiba 8 Special (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Ken Griffey Jr. Presents Major League Baseball (USA) | SGB | 100.2 % very good | 90.8 % playable |
| KendanAndTheGemOfEru | DMG | 100.0 % very good | 99.4 % very good |
| Kesamaru (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Kick Boxing, The (Japan) | DMG | 100.1 % very good | 86.2 % playable |
| Kid Dracula (USA) | DMG | 100.0 % very good | 95.3 % good |
| Kid Icarus - Of Myths and Monsters (USA/Europa) | DMG | 100.2 % very good | 99.0 % very good |
| Killer Instinct (USA) | SGB | 100.3 % very good | 86.6 % playable |
| King James Bible (USA) (Unl) | DMG | 100.3 % very good | 100.3 % very good |
| King of Fighters '95, The (SGB Enhanced) (Europa) | SGB | 100.1 % very good | 99.1 % very good |
| King of Fighters '95, The (USA) | SGB | 100.1 % very good | 99.5 % very good |
| King of Fighters 98, The (Unl) | SGB | 100.5 % very good | 95.4 % good |
| King of Fighters, The - Heat of Battle (SGB Enhanced) (Europa) | SGB | 100.2 % very good | 99.2 % very good |
| King of the Zoo (Japan) | DMG | 100.1 % very good | 99.9 % very good |
| Kingdom Crusade (USA) | DMG | 100.5 % very good | 99.2 % very good |
| Kingyo Chuuihou! 2 (Japan) | DMG | 100.0 % very good | 99.8 % very good |
| Kinin Koumaroku Oni (Japan) (Rev 1) | DMG | 100.0 % very good | 99.9 % very good |
| Kinnikuman DM (Japan) | DMG | 100.1 % very good | 100.1 % very good |
| Kira Kira Kids (Japan) | SGB | 100.0 % very good | 100.0 % very good |
| Kirby - Tilt n Tumble (USA) | CGB | 99.3 % very good | 85.6 % playable |
| Kirby no Block Ball (SGB Enhanced) (Japan) | SGB | 100.0 % very good | 99.8 % very good |
| Kirby no Pinball (Japan) | DMG | 102.1 % very good | 102.1 % very good |
| Kirby's Block Ball (USA) | SGB | 99.4 % very good | 99.2 % very good |
| Kirby's Dream Land (USA/Europa) | DMG | 100.0 % very good | 99.0 % very good |
| Kirby's Dream Land 2 (USA) | SGB | 100.0 % very good | 99.6 % very good |
| Kirby's Pinball Land (USA) | DMG | 103.1 % very good | 103.1 % very good |
| Kirby's Star Stacker (USA) | SGB | 100.0 % very good | 100.0 % very good |
| Kirikou (Europa) | CGB | 99.5 % very good | 99.3 % very good |
| Kitarou (Japan) | SGB | 100.0 % very good | 99.8 % very good |
| Kitchin Panic (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Kiteretu Zyuraki (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Klax (Japan) | DMG | 100.1 % very good | 100.1 % very good |
| Klax (USA) | DMG | 100.1 % very good | 100.0 % very good |
| Klustar (Europa) | CGB | 100.1 % very good | 100.1 % very good |
| Knight Quest (Japan) | DMG | 100.3 % very good | 100.2 % very good |
| Knight Quest (USA) | DMG | 100.3 % very good | 100.2 % very good |
| Koi Wa Kakehiki (Japan) | DMG | 100.2 % very good | 100.2 % very good |
| Kokiatsu Boy (Japan) | SGB | 100.1 % very good | 99.3 % very good |
| Konami Basketball (Japan) | DMG | 100.0 % very good | 95.1 % good |
| Konami Collection 1 (Japan) | SGB | 100.3 % very good | 99.4 % very good |
| Konami Collection 2 (Japan) | SGB | 100.1 % very good | 97.0 % good |
| Konami Collection 3 (Japan) | SGB | 100.0 % very good | 99.8 % very good |
| Konami Collection 4 (Japan) | SGB | 100.1 % very good | 99.4 % very good |
| Konami GB Collection Vol.1 (Europa) | CGB | 100.0 % very good | 99.4 % very good |
| Konami GB Collection Vol.2 (Europa) | CGB | 99.9 % very good | 98.9 % very good |
| Konami GB Collection Vol.3 (Europa) | CGB | 72.7 % limited | 70.3 % limited |
| Konami GB Collection Vol.4 (Europa) | CGB | 99.8 % very good | 99.0 % very good |
| Konami Golf (Europa) | DMG | 101.5 % very good | 99.3 % very good |
| Konami Golf (Japan) | DMG | 101.5 % very good | 98.9 % very good |
| Konami Ice Hockey (Japan) | DMG | 100.0 % very good | 98.9 % very good |
| Konami Sports (Japan) | DMG | 100.0 % very good | 98.8 % very good |
| Konami Winter Games (Europa) | CGB | 94.2 % good | 92.7 % good |
| Konchuu Hakase (Japan) | SGB | 100.0 % very good | 98.2 % very good |
| Konchuu Hakase (Rev 1) (SGB Enhanced) (Japan) | SGB | 100.0 % very good | 98.2 % very good |
| Korodice (Japan) | DMG | 100.0 % very good | 99.3 % very good |
| Koukou Nyuushi Deru Jun - Kanji Mondai no Seifuku (Japan) | DMG | 102.2 % very good | 101.0 % very good |
| Koukou Nyuushi Rika - Anki Point 250 (Japan) | DMG | 101.4 % very good | 101.0 % very good |
| Krusty World (Japan) | DMG | 100.0 % very good | 99.8 % very good |
| Kumano Putaru (Japan) | SGB | 100.1 % very good | 100.0 % very good |
| Kung-Fu Master (USA) | DMG | 100.1 % very good | 100.0 % very good |
| Kwirk (USA/Europa) | DMG | 100.1 % very good | 97.4 % good |
| Kyorochan Land (Japan) | DMG | 100.0 % very good | 99.7 % very good |
| Kyoudai Jingi (Japan) | DMG | 100.0 % very good | 99.6 % very good |
| La Sa Ma Chuan Qi - Story of Lasama (Unlicensed) [Fixed] | DMG | not playable | not playable |
| La Sa Ma Chuan Qi - Story of Lasama (Unlicensed) [Raw Dump] | DMG | 0.0 % not playable | 0.0 % not playable |
| la sa ma chuan qi - story of lasama (unlicensed) [raw dump] [trimmed] | DMG | 0.0 % not playable | 0.0 % not playable |
| Lamborghini American Challenge (USA) | DMG | 100.0 % very good | 100.0 % very good |
| Land Before Time, The (Europa) | CGB | 100.0 % very good | 89.6 % playable |
| Last Action Hero (USA) | DMG | 100.0 % very good | 100.0 % very good |
| Laura (Europa) (En/Fr/De/Es/It/Nl/Sv/Da) | CGB | 99.5 % very good | 98.1 % very good |
| Laura (Europa) (M8) | CGB | 99.5 % very good | 98.1 % very good |
| Lawnmower Man, The (USA) | DMG | 90.9 % playable | 86.6 % playable |
| Lazlos' Leap (USA) | DMG | 100.1 % very good | 100.1 % very good |
| Le Mans 24 Hours (Europa) | CGB | 68.4 % limited | 60.3 % limited |
| Le Roi Lion - La Formidable Aventure de Simba (Frankreich, Rev, 1) | CGB | 99.2 % very good | 83.8 % playable |
| Legend (Japan) | DMG | 100.0 % very good | 99.9 % very good |
| Legend of Prince Valiant, The (Europa) | DMG | 100.5 % very good | 98.4 % very good |
| Legend of the River King (Deutschland) | CGB | 98.8 % very good | 98.0 % very good |
| Legend of the River King 2 (Europa) | CGB | 98.8 % very good | 95.9 % good |
| Legend of the River King GB (Europa) | CGB | 98.8 % very good | 98.0 % very good |
| Legend of the River King GB (SGB Enhanced) (A) | SGB | 99.8 % very good | 99.0 % very good |
| Legend of the River King GB (USA) | SGB | 99.8 % very good | 99.0 % very good |
| The Legend of Zelda - Links Awakening DX (Deutschland) | CGB | 101.0 % very good | 100.7 % very good |
| The Legend of Zelda - Links Awakening DX (Frankreich) | CGB | 101.0 % very good | 100.7 % very good |
| The Legend of Zelda - Links Awakening DX (Rev, 1, Deutschland) | CGB | 101.0 % very good | 100.7 % very good |
| The Legend of Zelda - Links Awakening DX (Rev, 1, Frankreich) | CGB | 101.0 % very good | 100.7 % very good |
| The Legend of Zelda - Oracle of Ages (Europa) | CGB | 99.3 % very good | 98.9 % very good |
| The Legend of Zelda - Oracle of Seasons (Europa) | CGB | 99.5 % very good | 93.8 % good |
| Legend of Zelda, The - Link's Awakening (C) | DMG | 100.2 % very good | 100.2 % very good |
| Legend of Zelda, The - Link's Awakening (Deutschland) | DMG | 100.2 % very good | 100.2 % very good |
| Legend of Zelda, The - Link's Awakening (Frankreich) | DMG | 100.2 % very good | 100.2 % very good |
| Legend of Zelda, The - Link's Awakening (Rev 1) (USA/Europa) | DMG | 100.2 % very good | 100.2 % very good |
| Legend of Zelda, The - Link's Awakening (Rev 2) (USA/Europa) | DMG | 100.2 % very good | 100.2 % very good |
| Legend of Zelda, The - Link's Awakening (USA/Europa) | DMG | 100.2 % very good | 100.2 % very good |
| LEGO Alpha Team (Europa) | CGB | 100.0 % very good | 100.0 % very good |
| LEGO Island 2 - The Brickster's Revenge (Europa) | CGB | 99.9 % very good | 86.9 % playable |
| LEGO Racers Europe EnFrDeEsItNlPtSvNoDa | CGB | 95.0 % good | 93.8 % good |
| LEGO Stunt Rally (Europa) | CGB | 89.1 % playable | 79.1 % limited |
| Lemmings (Europa) | DMG | 100.0 % very good | 96.5 % good |
| Lemmings (Japan) | DMG | 100.0 % very good | 96.5 % good |
| Lemmings (Rev 1) (Europa) | DMG | 100.0 % very good | 96.5 % good |
| Lemmings (USA) | DMG | 100.0 % very good | 96.5 % good |
| Lemmings 2 - The Tribes (USA) | DMG | 100.1 % very good | 97.5 % good |
| Les aventures de Buzz lEclair (Frankreich) | CGB | 97.1 % good | 97.7 % good |
| Les Aventures De TinTin - Le Temple du Soleil (Europa) | CGB | 99.9 % very good | 97.1 % good |
| Les Aventures De TinTin - Le Temple du Soleil (Europa) | DMG | 100.0 % very good | 99.9 % very good |
| Les Razmoket - 100 Angelica (Frankreich) | CGB | 99.2 % very good | 98.9 % very good |
| Les Razmoket - Voyages dans le Temps (Frankreich) | CGB | 99.3 % very good | 82.1 % playable |
| Les Razmoket a Paris - Le Film (Frankreich) | CGB | 96.1 % good | 95.1 % good |
| Les Roi Lion - Les Adventures de Simba (Frankreich) | CGB | 99.2 % very good | 83.8 % playable |
| Les Visiteurs (Frankreich) | CGB | 99.6 % very good | 98.2 % very good |
| Lethal Weapon (USA) | DMG | 100.0 % very good | 100.0 % very good |
| Lingo (Europa) | DMG | 100.1 % very good | 97.1 % good |
| Lion King, The (Europa) | DMG | 100.0 % very good | 86.6 % playable |
| Lion King, The (USA) | DMG | 100.0 % very good | 86.1 % playable |
| Lion King, The (Welt) (Disney Classic Games) | DMG | 100.0 % very good | 86.1 % playable |
| Litti's Summer Sports (Deutschland) | DMG | 100.0 % very good | 89.2 % playable |
| Little Indian in Big City (USA) | SGB | 100.0 % very good | 97.6 % good |
| Little Master (Japan) | DMG | 100.8 % very good | 100.7 % very good |
| Little Master 2 (Japan) | DMG | 99.8 % very good | 97.1 % good |
| Little Mermaid II, The - Pinball Frenzy (Europa) | CGB | 98.6 % very good | 95.3 % good |
| Little Mermaid, The (Europa) | DMG | 100.0 % very good | 99.0 % very good |
| Little Mermaid, The (USA) | DMG | 100.0 % very good | 99.0 % very good |
| LNF Stars 2001 (Frankreich) | CGB | 99.9 % very good | 99.8 % very good |
| Lock n' Chase ~ Lock 'n' Chase (Welt) | DMG | 100.0 % very good | 100.0 % very good |
| Logical (USA) (THQ) | CGB | 94.0 % good | 73.6 % limited |
| Lolo no Daibouken (Japan) | DMG | 100.8 % very good | 100.7 % very good |
| Looney Tunes (GB Compatible) (Europa) | CGB | 100.0 % very good | 100.0 % very good |
| Looney Tunes (Japan) | DMG | 100.0 % very good | 99.2 % very good |
| Looney Tunes (USA) | DMG | 100.0 % very good | 100.0 % very good |
| Looney Tunes Collector - Martian Alert (Europa) | CGB | 99.5 % very good | 96.9 % good |
| Looney Tunes Collector - Martian Revenge (Europa) | CGB | 89.8 % playable | 88.3 % playable |
| Looney Tunes Racing (Europa) | CGB | 1717.5 % very good | 99.9 % very good |
| Loopz (USA) | DMG | 100.0 % very good | 99.4 % very good |
| Lucky Luke (Europa) | CGB | 99.9 % very good | 99.0 % very good |
| Lucky Luke (Europa) | DMG | 100.0 % very good | 99.8 % very good |
| Lucky Luke - Desperado Train (Europa) | CGB | 94.9 % good | 90.8 % playable |
| Lucky Monkey (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Lucle (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Lufia - The Legend Returns (Europa) | CGB | 98.3 % very good | 93.6 % good |
| Lunar Lander (Japan) | DMG | 100.1 % very good | 94.0 % good |
| M&M's Minis Madness (Europa) | CGB | 99.6 % very good | 99.0 % very good |
| Mach Go Go Go (Japan) | SGB | 99.9 % very good | 99.6 % very good |
| Madden '95 (USA/Europa) | SGB | 98.6 % very good | 95.0 % good |
| Madden '96 (USA) | SGB | 99.9 % very good | 99.8 % very good |
| Madden '97 (USA) | SGB | 99.9 % very good | 99.7 % very good |
| Magic Ball (Unl) | DMG | 100.1 % very good | 100.0 % very good |
| Magic Maze (Sachen) | DMG | 100.0 % very good | 99.1 % very good |
| Magical Drop (Europa) | CGB | 67.8 % limited | 57.4 % barely |
| Magical Talulutokun - Raiba Zone Panic (Japan) | DMG | 100.1 % very good | 100.0 % very good |
| Magical Tetris Challenge (Europa) | CGB | 100.0 % very good | 99.4 % very good |
| Magical Tetris Challenge (Rev 1) (Europa) | CGB | 100.0 % very good | 99.4 % very good |
| Magical Tower (Sachen 4-in-1 Vol. 5) (Unl) | DMG | 100.0 % very good | 99.2 % very good |
| Magnetic Soccer (USA) | DMG | 100.1 % very good | 92.9 % good |
| Mahou Kishi Rayearth (Japan) | SGB | 99.9 % very good | 98.6 % very good |
| Mahou Kishi Rayearth 2nd - The Missing Colors (Japan) | SGB | 100.0 % very good | 97.5 % good |
| Mahoujin Guru Guru (Japan) | SGB | 99.9 % very good | 98.2 % very good |
| Makai Toushi Sa-Ga (Rev 1) (Japan) | DMG | 100.0 % very good | 97.2 % good |
| Makai Toushi Sa-Ga (Welt) (Ja) (Rev 1) (Collection of SaGa) | DMG | 100.0 % very good | 97.2 % good |
| Makai Toushi SaGa (Japan) | DMG | 100.0 % very good | 94.8 % good |
| Makai-Mura Gaiden (Japan) | DMG | 100.0 % very good | 99.5 % very good |
| Malibu Beach Volleyball (USA) | DMG | 100.1 % very good | 100.0 % very good |
| Mani 4 in 1 - Bubble Bobble + Elevator Action + Chase H.Q. + Sagaia (C) | DMG | 100.0 % very good | 99.5 % very good |
| Mani 4 in 1 - Genki Bakuhatsu Gambaruger + Zettai Muteki Raijin-Oh + Zoids Densetsu + Miracle Adventure of Esparks - Ushinawareta Seiseki Perivron (C) | DMG | 100.0 % very good | 100.0 % very good |
| Mani 4 in 1 - R-Type II + Saigo no Nindou + Ganso!! Yancha Maru + Shisenshou - Match-Mania (C) | DMG | 100.0 % very good | 100.0 % very good |
| Mani 4 in 1 - Takahashi Meijin no Bouken-jima II + GB Genjin + Bomber Boy + Milon no Meikyuu Kumikyoku (C) | DMG | 100.0 % very good | 100.0 % very good |
| Mani 4 in 1 - Tetris + Alleyway + Yakuman + Tennis (C) | SGB | 99.5 % very good | 99.2 % very good |
| Mani 4-in-1 (Unl) | SGB | 99.5 % very good | 99.2 % very good |
| Marble Madness (USA) | DMG | 100.0 % very good | 100.0 % very good |
| Mario & Yoshi (Europa) | DMG | 100.0 % very good | 100.0 % very good |
| Mario Golf (Europa) | CGB | 93.8 % good | 92.5 % good |
| Mario Tennis (Europa) | CGB | 99.4 % very good | 97.5 % good |
| Mario's Picross (Japan) | SGB | 99.9 % very good | 99.8 % very good |
| Mario's Picross (USA/Europa) | SGB | 99.9 % very good | 99.7 % very good |
| Mario's Picross 2 (Japan) | SGB | 100.1 % very good | 98.9 % very good |
| Marmalade Boy (Japan) | SGB | 99.1 % very good | 98.5 % very good |
| Maru's Mission (USA) | DMG | 100.1 % very good | 100.0 % very good |
| Masakari Densetsu Kintarou ACG (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Masakari Densetsu Kintarou RPG Hen (Japan) | SGB | 100.0 % very good | 99.3 % very good |
| Mask of Zorro, The (Europa) | CGB | 99.8 % very good | 99.6 % very good |
| Maskrider SD (Japan) | DMG | 100.6 % very good | 98.2 % very good |
| Master Karateka (Japan) | DMG | 100.1 % very good | 100.0 % very good |
| Matthias Sammer Soccer (Deutschland) | SGB | 99.5 % very good | 92.9 % good |
| Maus, Die (Europa) | CGB | 99.9 % very good | 80.3 % playable |
| Maus, Die (Europa) | DMG | 100.1 % very good | 88.2 % playable |
| Max (Europa) | DMG | 100.0 % very good | 99.4 % very good |
| Maya the Bee & Her Friends (Europa) | CGB | 100.0 % very good | 99.0 % very good |
| Maya the Bee - Garden Adventures (Europa) | CGB | 99.9 % very good | 81.6 % playable |
| Mazekko Monster (Japan) | SGB | 100.8 % very good | 99.2 % very good |
| Mazekko Monster 2 (Japan) | SGB | 99.8 % very good | 97.4 % good |
| McDonaldland (USA) | DMG | 100.0 % very good | 98.4 % very good |
| Medarot - Kabuto Version (Rev 1) (SGB Enhanced) (Japan) | SGB | 100.0 % very good | 99.9 % very good |
| Medarot - Kuwagata Version (Rev 1) (SGB Enhanced) (Japan) | SGB | 100.0 % very good | 99.9 % very good |
| Medarot Kabuto (Japan) | SGB | 100.0 % very good | 99.9 % very good |
| Medarot Kuwagata (Japan) | SGB | 100.0 % very good | 99.9 % very good |
| Mega Man - Dr. Wily's Revenge (Europa) | DMG | 100.0 % very good | 99.8 % very good |
| Mega Man - Dr. Wily's Revenge (USA) | DMG | 100.0 % very good | 99.8 % very good |
| Mega Man II (Europa) | DMG | 100.1 % very good | 99.9 % very good |
| Mega Man II (USA) | DMG | 100.1 % very good | 100.0 % very good |
| Mega Man III (Europa) | DMG | 100.1 % very good | 94.6 % good |
| Mega Man III (USA) | DMG | 100.1 % very good | 94.6 % good |
| Mega Man IV (Europa) | DMG | 100.0 % very good | 98.0 % very good |
| Mega Man IV (USA) | DMG | 100.0 % very good | 98.0 % very good |
| Mega Man V (Europa) | SGB | 100.0 % very good | 96.0 % good |
| Mega Man V (USA) | SGB | 100.0 % very good | 96.0 % good |
| Megalit (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Megalit (USA) | DMG | 100.0 % very good | 100.0 % very good |
| MegaMemory V1.0 by Interact (Europa) | DMG | 100.0 % very good | 100.0 % very good |
| Megami Tensei Gaiden - Last Bible (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Megami Tensei Gaiden - Last Bible II (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Meitantei Conan (Japan) | SGB | 100.0 % very good | 95.0 % good |
| Meitantei Conan 2 (Japan) | SGB | 100.1 % very good | 100.0 % very good |
| Men In Black 2 - The Series (Europa) | CGB | 98.4 % very good | 96.9 % good |
| Meng Huan Zhi Xing (Phantasy Star) (Unl) | DMG | 100.0 % very good | 98.6 % very good |
| Mercenary Force (USA/Europa) | DMG | 100.0 % very good | 99.9 % very good |
| Merlin (Europa) | CGB | 99.0 % very good | 84.0 % playable |
| Metal Gear Solid (Europa) | CGB | 97.9 % good | 86.5 % playable |
| Metal Jack (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Metal Masters (USA) | DMG | 100.0 % very good | 82.5 % playable |
| Metroid II - Return of Samus (Welt) | DMG | 100.0 % very good | 100.0 % very good |
| Mi Tu De Lu (Puzzle Path) (Unl) | DMG | 100.0 % very good | 99.9 % very good |
| Mickey Mouse (Europa) | DMG | 101.6 % very good | 100.8 % very good |
| Mickey Mouse (Japan) | DMG | 100.1 % very good | 98.6 % very good |
| Mickey Mouse - Magic Wand (USA) | SGB | 100.9 % very good | 100.2 % very good |
| Mickey Mouse - Tokyo Disneyland (Japan) | SGB | 100.0 % very good | 92.8 % good |
| Mickey Mouse II (Japan) | DMG | 101.6 % very good | 100.8 % very good |
| Mickey Mouse IV (Japan) | DMG | 100.2 % very good | 99.4 % very good |
| Mickey Mouse V (Japan) | DMG | 100.8 % very good | 100.5 % very good |
| Mickey Mouse V (Japan) (Rev 1) | DMG | 100.9 % very good | 100.4 % very good |
| Mickey's Dangerous Chase (Europa) | DMG | 100.2 % very good | 99.0 % very good |
| Mickey's Dangerous Chase (Japan) | DMG | 100.2 % very good | 99.0 % very good |
| Mickey's Dangerous Chase (USA) | DMG | 100.2 % very good | 99.0 % very good |
| Mickey's Ultimate Challenge (USA) | DMG | 100.0 % very good | 99.6 % very good |
| Mickeys Racing Adventure USA Europe EnFrDeEsIt | CGB | 99.6 % very good | 90.4 % playable |
| Micro Machines (Europa) | DMG | 100.0 % very good | 97.5 % good |
| Micro Machines 2 (USA) | DMG | 100.0 % very good | 87.8 % playable |
| Micro Maniacs (Europa) | CGB | 99.9 % very good | 99.3 % very good |
| Microsoft Entertainment Pack (Europa) | CGB | 74.9 % limited | 77.8 % limited |
| Microsoft Pinball Arcade (Europa) | CGB | 83.6 % playable | 84.3 % playable |
| Microsoft Puzzle Collection (Europa) | CGB | 99.6 % very good | 97.5 % good |
| Midori no Makibaoo (Japan) | SGB | 100.1 % very good | 100.0 % very good |
| Mighty Morphin Power Rangers (USA) | SGB | 100.0 % very good | 99.9 % very good |
| Mighty Morphin Power Rangers - The Movie (USA) | SGB | 99.7 % very good | 98.7 % very good |
| Migrain (Japan) | DMG | 100.0 % very good | 99.5 % very good |
| Mikeneko Holmes (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Millipede - Centipede (USA/Europa) | SGB | 100.0 % very good | 100.0 % very good |
| Milon no Meikyuu Kumikyoku (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Milon's Secret Castle (USA) | DMG | 100.0 % very good | 100.0 % very good |
| Miner 2049er (USA) | DMG | 100.5 % very good | 99.3 % very good |
| Minesweeper (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Mini 4 Boy (Japan) [512-Byte-Kopierer-Header entfernt] | DMG | 99.9 % very good | 97.9 % good |
| Mini 4 Boy II - Final Evolution (Japan) | SGB | 99.9 % very good | 99.4 % very good |
| Mini Putt (Japan) | DMG | 100.3 % very good | 97.9 % good |
| Minolta Camera Test Cart 2420 (USA) | DMG | 100.0 % very good | 100.0 % very good |
| Miracle Adventure of Esparks (Japan) | DMG | 100.1 % very good | 99.5 % very good |
| Missile Command (Europa) | CGB | 88.5 % playable | 90.7 % playable |
| Missile Command (USA) | DMG | 100.0 % very good | 99.9 % very good |
| Mission Impossible (Europa) | CGB | 99.8 % very good | 97.6 % good |
| MMs Minis Madness (Deutschland) | CGB | 99.6 % very good | 99.0 % very good |
| Mobile Police Patlabor (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Mogu Mogu Gombo (Japan) | SGB | 100.0 % very good | 99.9 % very good |
| Mogu Mogu Q (Japan) | SGB | 99.3 % very good | 98.9 % very good |
| Mogura De Pon! (Japan) | DMG | 100.1 % very good | 100.1 % very good |
| Moguranya (Japan) | SGB | 99.5 % very good | 98.7 % very good |
| Mole Mania (USA) | SGB | 99.5 % very good | 98.7 % very good |
| Momotarou Collection (Japan) | SGB | 99.9 % very good | 95.8 % good |
| Momotarou Collection 2 (SGB Enhanced) (Japan) | SGB | 99.8 % very good | 99.5 % very good |
| Momotarou Dengeki (Japan) | DMG | 100.0 % very good | 97.6 % good |
| Momotarou Dengeki 2 (Japan) | SGB | 99.8 % very good | 97.3 % good |
| Momotarou Densetsu Gaiden (Japan) | DMG | 100.0 % very good | 97.0 % good |
| Momotetsu Jr. (Japan) | SGB | 100.0 % very good | 100.0 % very good |
| Monde Perdu, Le - Jurassic Park (Frankreich) (SGB Enhanced) | SGB | 100.0 % very good | 96.3 % good |
| Monkey Puncher (Europa) | CGB | 99.9 % very good | 99.2 % very good |
| Monopoly (Europa) | DMG | 100.1 % very good | 100.0 % very good |
| Monopoly (Japan) | DMG | 100.1 % very good | 100.0 % very good |
| Monopoly (USA) | DMG | 100.1 % very good | 100.0 % very good |
| Monster Maker (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Monster Maker - Barcode Saga (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Monster Maker 2 (Japan) | DMG | 100.0 % very good | 99.9 % very good |
| Monster Max (USA) | DMG | 100.0 % very good | 99.7 % very good |
| Monster Race (SGB Enhanced) (Japan) | SGB | 100.0 % very good | 97.7 % good |
| Monster Race Other (Japan) | SGB | 100.0 % very good | 96.3 % good |
| Monster Truck (Japan) | DMG | 100.0 % very good | 99.8 % very good |
| Monster Truck Wars (USA) | DMG | 100.5 % very good | 100.1 % very good |
| Monsters, Inc. (En/Es/Nl) (Europa) | CGB | 99.4 % very good | 89.5 % playable |
| Monsters, Inc. (En/Fr/It) (Europa) | CGB | 99.4 % very good | 89.5 % playable |
| Monsters, Inc. (Rev 1) (Europa) | CGB | 99.4 % very good | 89.4 % playable |
| Montezuma's Return (Europa) | DMG | 100.1 % very good | 99.1 % very good |
| Montezumas Return (Europa) | CGB | 96.8 % good | 96.1 % good |
| Moomin's Tale (USA) | CGB | 99.0 % very good | 98.5 % very good |
| Moorhuhn 2 - Die Jagd geht weiter (Deutschland) | CGB | 97.5 % good | 86.2 % playable |
| Moorhuhn 3 - ...Es Gibt Huhn! (Europa) | CGB | 99.0 % very good | 84.8 % playable |
| Mortal Kombat & Mortal Kombat II (USA/Europa) | DMG | 100.0 % very good | 92.8 % good |
| Mortal Kombat (Japan) | DMG | 100.0 % very good | 89.6 % playable |
| Mortal Kombat (USA) | DMG | 100.0 % very good | 85.2 % playable |
| Mortal Kombat 3 (Europa) | DMG | 100.2 % very good | 91.8 % playable |
| Mortal Kombat 3 (USA) | DMG | 100.2 % very good | 91.3 % playable |
| Mortal Kombat 4 (Deutschland) | CGB | 100.1 % very good | 92.0 % good |
| Mortal Kombat 4 (USA/Europa) | CGB | 100.1 % very good | 92.4 % good |
| Mortal Kombat I & II (Japan) | DMG | 100.0 % very good | 92.8 % good |
| Mortal Kombat II (Japan) | DMG | 100.1 % very good | 98.6 % very good |
| Mortal Kombat II (USA) | DMG | 100.1 % very good | 98.6 % very good |
| Motocross Maniacs (Europa) | DMG | 100.0 % very good | 99.9 % very good |
| Motocross Maniacs (Japan) | DMG | 100.0 % very good | 99.9 % very good |
| Motocross Maniacs (Rev 1) (Europa) | DMG | 100.0 % very good | 99.9 % very good |
| Motocross Maniacs (USA) | DMG | 100.0 % very good | 99.9 % very good |
| Mousetrap Hotel (USA) | DMG | 100.0 % very good | 100.0 % very good |
| Mr Nutz (Europa) | CGB | 97.6 % good | 94.1 % good |
| Mr Nutz (USA) | DMG | 100.0 % very good | 100.0 % very good |
| Mr. Do! (Europa) | DMG | 100.0 % very good | 100.0 % very good |
| Mr. Do! (USA) | DMG | 100.0 % very good | 100.0 % very good |
| Mr. Driller (Europa) | CGB | 89.9 % playable | 86.5 % playable |
| Mr. Gono no Baken Tekichu Jyutsu (Japan) | DMG | 101.7 % very good | 101.7 % very good |
| Ms. Pac-Man (Europa) | DMG | 100.3 % very good | 97.6 % good |
| Ms. Pac-Man (USA) | DMG | 100.3 % very good | 97.6 % good |
| Ms. Pac-Man - Special Colour Edition (GB Compatible) (Europa) | CGB | 97.9 % good | 96.0 % good |
| Muhammad Ali's Boxing (USA) | DMG | 100.0 % very good | 85.5 % playable |
| Mulan (USA) (SGB Enhanced) | SGB | 100.0 % very good | 92.5 % good |
| Mummy Returns, The (Europa) | CGB | 100.0 % very good | 99.2 % very good |
| Mummy, The (Europa) | CGB | 99.1 % very good | 97.3 % good |
| The Muppets (Europa) | CGB | 98.1 % very good | 95.0 % good |
| Musashi Road (Japan) | DMG | 100.0 % very good | 97.6 % good |
| Mysterium (Japan) | DMG | 102.3 % very good | 100.7 % very good |
| Mysterium (USA) | DMG | 102.2 % very good | 100.8 % very good |
| Mystic Quest (Deutschland) | DMG | 100.0 % very good | 100.0 % very good |
| Mystic Quest (Europa) | DMG | 100.0 % very good | 100.0 % very good |
| Mystic Quest (Frankreich) | DMG | 100.0 % very good | 100.0 % very good |
| Mystic Quest (Welt) (Collection of Mana) | DMG | 100.0 % very good | 100.0 % very good |
| Mystic Quest (Welt) (De) (Collection of Mana) | DMG | 100.0 % very good | 100.0 % very good |
| Mystic Quest (Welt) (Fr) (Collection of Mana) | DMG | 100.0 % very good | 100.0 % very good |
| Mystical Ninja (USA) | SGB | 100.0 % very good | 99.4 % very good |
| Mystical Ninja Starring Goemon (SGB Enhanced) (Europa) | SGB | 100.0 % very good | 99.4 % very good |
| Nada Asatarou no Powerful Mahjong - Tsugi no Itte 100 Dai (Japan) | DMG | 101.7 % very good | 101.6 % very good |
| Nail'N Scale (USA) | DMG | 100.0 % very good | 99.9 % very good |
| Namco Classics (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Namco Gallery Vol.1 (Japan) | SGB | 100.0 % very good | 96.5 % good |
| Namco Gallery Vol.2 (Japan) | SGB | 100.5 % very good | 99.9 % very good |
| Namco Gallery Vol.3 (Japan) | SGB | 100.0 % very good | 99.9 % very good |
| NanoLoop Music Generator (Europa) | DMG | 100.0 % very good | 98.6 % very good |
| Nanonote (Japan) | DMG | 101.8 % very good | 101.8 % very good |
| Nations, The - Land of Legends (Europa) | CGB | 75.0 % limited | 66.4 % limited |
| Navy Blue (Japan) | DMG | 102.0 % very good | 98.7 % very good |
| Navy Blue 90 (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Navy Blue 98 (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Navy Seals (USA) | DMG | 100.0 % very good | 100.0 % very good |
| NBA All Star Challenge (USA) | DMG | 100.1 % very good | 96.0 % good |
| NBA All Star Challenge 2 (Japan) | DMG | 100.0 % very good | 94.4 % good |
| NBA All Star Challenge 2 (USA) | DMG | 100.0 % very good | 94.4 % good |
| NBA In The Zone 2000 (Europa) | CGB | 99.6 % very good | 85.9 % playable |
| NBA Jam (USA) | DMG | 100.1 % very good | 99.1 % very good |
| NBA Jam - Tournament Edition (Japan) | DMG | 100.1 % very good | 91.4 % playable |
| NBA Jam - Tournament Edition (USA/Europa) | DMG | 100.1 % very good | 91.5 % playable |
| NBA Live 96 (USA) | SGB | 100.0 % very good | 99.3 % very good |
| NBA Pro '99 (Europa) | CGB | 99.4 % very good | 84.4 % playable |
| Nectaris GB (SGB Enhanced) (Japan) | SGB | 100.0 % very good | 100.0 % very good |
| Nekketsu Kouha Kunio-Kun - Bangai Rantou-Hen (Japan) | DMG | 100.1 % very good | 100.0 % very good |
| Nekojara (Japan) | DMG | 100.1 % very good | 100.1 % very good |
| Nemesis (Europa) | DMG | 100.3 % very good | 98.6 % very good |
| Nemesis (Japan) | DMG | 100.3 % very good | 98.7 % very good |
| Nemesis II (Japan) | DMG | 100.0 % very good | 99.8 % very good |
| Nemesis II - The Return of the Hero (Europa) | DMG | 100.0 % very good | 99.3 % very good |
| Net de Get - Minigame @ 100 (Japan) | CGB | 99.6 % very good | 97.4 % good |
| Nettou Garou 2 (Japan) | SGB | 100.3 % very good | 90.9 % playable |
| Nettou King of Fighters '95 (Japan) | SGB | 100.0 % very good | 99.0 % very good |
| Nettou King of Fighters '96 (Japan) | SGB | 100.2 % very good | 99.2 % very good |
| Nettou Samurai Spirits (Japan) | SGB | 101.9 % very good | 101.8 % very good |
| Nettou Samurai Spirits (Rev 1) (SGB Enhanced) (Japan) | SGB | 101.9 % very good | 101.8 % very good |
| Nettou Toushinden (Rev 1) (SGB Enhanced) (Japan) | SGB | 99.9 % very good | 95.6 % good |
| Nettou World Heroes 2 Jet (Japan) | SGB | 99.9 % very good | 95.7 % good |
| Nettou World Heroes 2 Jet (Japan) (Rev 1) (SGB Enhanced) | SGB | 99.9 % very good | 96.4 % good |
| The New Addams Family Series (Europa) | CGB | 58.9 % barely | 46.0 % barely |
| New Batman Adventures, The - Chaos in Gotham (Europa) | CGB | 99.5 % very good | 96.2 % good |
| New Chessmaster, The (Japan) | DMG | 100.8 % very good | 100.5 % very good |
| New SD Gundam (Japan) | SGB | 99.8 % very good | 98.0 % very good |
| NFL Football (USA) | DMG | 100.0 % very good | 99.7 % very good |
| NFL Quarterback Club (Japan) | DMG | 101.0 % very good | 96.7 % good |
| NFL Quarterback Club (USA) | DMG | 101.5 % very good | 101.4 % very good |
| NFL Quarterback Club 2 (USA) | DMG | 101.0 % very good | 96.7 % good |
| NFL Quarterback Club 96 (USA) | DMG | 101.3 % very good | 98.5 % very good |
| NHL Hockey '95 (USA) | SGB | 100.0 % very good | 99.8 % very good |
| NHL Hockey '96 (USA) | SGB | 100.0 % very good | 88.5 % playable |
| Nichibutsu Mahjong - Yoshimoto Gekijou (Japan) | DMG | 100.1 % very good | 100.1 % very good |
| Nigel Mansell's World Championship '92 (Europa) | DMG | 100.0 % very good | 99.6 % very good |
| Nihon Daiyou Soccer (Japan) | SGB | 99.5 % very good | 92.9 % good |
| Nihonshi Target 201 (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Ninja Ryuukenden (Japan) | DMG | 100.0 % very good | 99.9 % very good |
| Ninja Spirit (Japan) | DMG | 100.0 % very good | 99.7 % very good |
| Ninku (Japan) | SGB | 99.7 % very good | 93.7 % good |
| Ninku Dai 2 - Ninku Sensou Hen (Japan) | SGB | 99.6 % very good | 96.8 % good |
| Nintama Eawase (Japan) | SGB | 100.0 % very good | 100.0 % very good |
| Nintama Rantarou - Ninjutsu Gakuen ni Nyuugakushou no Dan (Japan) | SGB | 100.2 % very good | 100.1 % very good |
| NIV Bible & the 20 Lost Levels of Joshua (USA) (Unl) | DMG | 100.0 % very good | 100.0 % very good |
| No Fear - Downhill Mountain Biking (Europa) | CGB | 89.9 % playable | 76.0 % limited |
| Nobunaga no Yabou (Japan) | DMG | 101.6 % very good | 101.6 % very good |
| Noddy and the Birthday Party (Europa) | CGB | 96.7 % good | 79.3 % limited |
| Nontan to Issho - Kurukuru Puzzle (Japan) | DMG | 100.0 % very good | 98.8 % very good |
| Noobow (Japan) | DMG | 100.3 % very good | 100.3 % very good |
| NYR - N.Y. Race (Europa) | CGB | 84.9 % playable | 70.1 % limited |
| O'Leary Manager 2000 (Europa) | CGB | 94.1 % good | 92.5 % good |
| Obelix (Europa) | CGB | 99.9 % very good | 96.1 % good |
| Obelix (Europa) | SGB | 99.9 % very good | 99.7 % very good |
| Oddworld Adventures (USA/Europa) | DMG | 100.3 % very good | 100.3 % very good |
| Oddworld Adventures 2 (GB Compatible) (Europa) | CGB | 99.3 % very good | 98.2 % very good |
| Oira Jajamaru! Sekai Daibouken (Japan) | DMG | 100.1 % very good | 100.1 % very good |
| Olympic Summer Games (USA) | SGB | 100.0 % very good | 98.8 % very good |
| On the Tiles - Franky, Joe & Dirk (Europa) | DMG | 100.2 % very good | 99.9 % very good |
| Oni (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Oni 2 - Innin Densetsu (Japan) | DMG | 100.0 % very good | 97.1 % good |
| Oni 3 - Kuro no Hakaishin (Japan) | DMG | 99.5 % very good | 97.1 % good |
| Oni 4 - Kishin no Ketsuzoku (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Oni 5 - Innin wo Tsugumono (Japan) | SGB | 100.0 % very good | 98.9 % very good |
| Onigashima Pachinko Ten (Japan) | DMG | 100.2 % very good | 100.2 % very good |
| Operation C (Welt) (Contra Anniversary Collection) | DMG | 100.1 % very good | 100.0 % very good |
| Osawagase Penguin Boy (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Othello (Europa) | DMG | 100.0 % very good | 100.0 % very good |
| Othello (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Othello World (Japan) | SGB | 101.4 % very good | 98.9 % very good |
| Otogi Banasi Tai (Japan) | SGB | 100.1 % very good | 100.1 % very good |
| Otoko Jyuku (Japan) | DMG | 100.0 % very good | 99.8 % very good |
| Ottifanten - Kommando Stoertebeker (Deutschland) | CGB | 69.1 % limited | 59.8 % barely |
| Otto's Ottifanten (Europa) | DMG | 100.0 % very good | 100.0 % very good |
| Out Burst (Japan) | DMG | 100.0 % very good | 99.9 % very good |
| Pac-in-Time (Japan) | SGB | 94.2 % good | 94.0 % good |
| Pac-In-Time (SGB Enhanced) (Europa) | SGB | 94.3 % good | 94.1 % good |
| Pac-Man (Europa) | DMG | 100.0 % very good | 99.3 % very good |
| Pac-Man (Japan) | DMG | 100.0 % very good | 99.9 % very good |
| Pac-Man - Special Colour Edition (GB Compatible) (Europa) | CGB | 100.0 % very good | 99.7 % very good |
| Pac-Panic (Japan) | SGB | 100.0 % very good | 100.0 % very good |
| Pac-Panic (SGB Enhanced) (Europa) | SGB | 100.0 % very good | 100.0 % very good |
| Pachi-Slot Hisshou Guide GB (Japan) | SGB | 100.0 % very good | 99.9 % very good |
| Pachi-Slot Kids (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Pachi-Slot Kids 2 (Japan) | DMG | 100.8 % very good | 100.8 % very good |
| Pachi-Slot Kids 3 (Japan) | DMG | 100.1 % very good | 100.1 % very good |
| Pachi-Slot World Cup '94 (Japan) | DMG | 100.1 % very good | 100.1 % very good |
| Pachinko CR Daiku no Gen San GB (Japan) | SGB | 100.0 % very good | 98.5 % very good |
| Pachinko Data Card - Chou Ataru Kun (Japan) | SGB | 100.0 % very good | 100.0 % very good |
| Pachinko Gaiden (Japan) | SGB | 100.0 % very good | 100.0 % very good |
| Pachinko Saiyuuki (Japan) | DMG | 100.1 % very good | 100.1 % very good |
| Pachinko Time (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Pachio Kun (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Pachio Kun - Game Gallery (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Pachio Kun - Puzzle Castle (Japan) | DMG | 97.0 % good | 92.6 % good |
| Pachio Kun 2 (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Pachio Kun 3 (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Painter Momo Pie (Japan) | DMG | 100.6 % very good | 98.4 % very good |
| Palamedes (Europa) | DMG | 97.0 % good | 97.0 % good |
| Palamedes (Japan) | DMG | 96.5 % good | 96.5 % good |
| Pang (Europa) | DMG | 100.1 % very good | 90.6 % playable |
| Papuwakunn (Japan) | DMG | 100.2 % very good | 99.6 % very good |
| Papyrus (Europa) | CGB | 100.0 % very good | 99.4 % very good |
| Parasol Stars (Europa) | DMG | 100.0 % very good | 99.7 % very good |
| Parasoru Hembei (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Parodius (Europa) | DMG | 100.0 % very good | 99.8 % very good |
| Parodius Da! (Japan) | DMG | 100.1 % very good | 99.7 % very good |
| Parts Collection - Medarot Kuma (Japan) | SGB | 100.0 % very good | 98.8 % very good |
| Parts Collection 2 (Japan) | SGB | 100.0 % very good | 99.3 % very good |
| Peetan (Japan) | DMG | 100.0 % very good | 99.9 % very good |
| Penguin Kun Wars VS (Japan) | DMG | 100.1 % very good | 99.9 % very good |
| Penguin Land (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Penta Dragon (Japan) | DMG | 96.8 % good | 87.9 % playable |
| PGA Tour '96 (USA) | SGB | 100.0 % very good | 96.9 % good |
| Phantasm (Japan) | DMG | 100.0 % very good | 99.9 % very good |
| Phantom Air Mission (Europa) | DMG | 100.0 % very good | 99.3 % very good |
| Pierre le Chef is... Out to Lunch (Europa) | DMG | 100.0 % very good | 100.0 % very good |
| Pinball - 66hiki no Wani Daikoushin! (Japan) | DMG | 100.3 % very good | 99.9 % very good |
| Pinball Dreams (USA/Europa) | DMG | 100.1 % very good | 92.4 % good |
| Pinball Party (Japan) | DMG | 100.2 % very good | 100.2 % very good |
| Pingu - Sekai de 1ban Genki na Penguin (Japan) | DMG | 100.2 % very good | 100.0 % very good |
| Pinocchio (Europa) | DMG | 100.0 % very good | 93.5 % good |
| Pipe Dream (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Pitman (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Planet of the Apes (Europa) | CGB | 99.7 % very good | 90.2 % playable |
| Player Manager 2001 (Europa) | CGB | 90.4 % playable | 86.2 % playable |
| Pocket Bass Fishing (Japan) | DMG | 100.5 % very good | 98.2 % very good |
| Pocket Battle (Japan) | DMG | 100.0 % very good | 98.6 % very good |
| Pocket Bomberman (Japan) | SGB | 99.9 % very good | 98.2 % very good |
| Pocket Camera (Japan) – **not supported** | SGB | 73.1 % limited | 75.6 % limited |
| Pocket Densha (Japan) | SGB | 100.0 % very good | 99.3 % very good |
| Pocket Family (Japan) | SGB | 100.8 % very good | 99.7 % very good |
| Pocket Golf (Japan) | DMG | 100.2 % very good | 98.3 % very good |
| Pocket GT 2005 (Unl) | CGB | 100.0 % very good | 97.4 % good |
| Pocket Jockey (Japan) | SGB | 100.0 % very good | 99.7 % very good |
| Pocket Kyoro-chan (Japan) | SGB | 99.3 % very good | 99.2 % very good |
| Pocket Love (Japan) | SGB | 100.0 % very good | 99.4 % very good |
| Pocket Love 2 (Japan) | SGB | 100.0 % very good | 99.9 % very good |
| Pocket Mahjong (Japan) | DMG | 100.3 % very good | 99.8 % very good |
| Pocket Monsters - Aka (Rev 1) (SGB Enhanced) (Japan) | SGB | 100.0 % very good | 100.0 % very good |
| Pocket Monsters - Aka (SGB Enhanced) (Japan) | SGB | 100.0 % very good | 100.0 % very good |
| Pocket Monsters - Ao (SGB Enhanced) (Japan) | SGB | 100.0 % very good | 99.9 % very good |
| Pocket Monsters - Crystal Version (Japan) | CGB | 100.5 % very good | 100.3 % very good |
| Pocket Monsters - Midori (Rev 1) (SGB Enhanced) (Japan) | SGB | 100.0 % very good | 99.9 % very good |
| Pocket Monsters - Midori (SGB Enhanced) (Japan) | SGB | 100.0 % very good | 99.9 % very good |
| Pocket Monsters - Pikachu (Rev 1) (SGB Enhanced) (Japan) | SGB | 100.0 % very good | 100.0 % very good |
| Pocket Monsters - Pikachu (Rev 2) (SGB Enhanced) (Japan) | SGB | 100.0 % very good | 100.0 % very good |
| Pocket Monsters - Pikachu (Rev 3) (SGB Enhanced) (Japan) | SGB | 100.0 % very good | 100.0 % very good |
| Pocket Monsters - Pikachu (SGB Enhanced) (Japan) | SGB | 100.0 % very good | 100.0 % very good |
| Pocket Music (Europa) | CGB | 97.5 % good | 78.1 % limited |
| Pocket Puyo Puyo 2 Tsuu (Japan) | SGB | 100.1 % very good | 99.7 % very good |
| Pocket Puyo Puyo Tsuu (Rev 1) (SGB Enhanced) (NP) (Japan) | SGB | 100.1 % very good | 99.7 % very good |
| Pocket Racing (Europa) | CGB | 100.0 % very good | 97.2 % good |
| Pocket Shougi (Japan) | SGB | 100.0 % very good | 99.9 % very good |
| Pocket Soccer (USA) | CGB | 68.5 % limited | 59.4 % barely |
| Pocket Sonar (Japan) | DMG | 100.7 % very good | 97.4 % good |
| Pocket Stadium (Japan) | DMG | 101.4 % very good | 101.0 % very good |
| Pocket Voice Multi-ROM Menu V2.0 (Unl) | DMG | 100.0 % very good | 100.0 % very good |
| Pokemon - Blaue Edition (Deutschland) | SGB | 100.0 % very good | 99.9 % very good |
| Pokemon - Blue Version (USA/Europa) | SGB | 100.0 % very good | 99.9 % very good |
| Pokemon - Edicion Amarilla - Edicion Especial Pikachu (CGB+SGB Enhanced) (S) | CGB | 100.0 % very good | 100.0 % very good |
| Pokemon - Edicion Azul (SGB Enhanced) (S) | SGB | 100.0 % very good | 99.9 % very good |
| Pokemon - Edicion Roja (SGB Enhanced) (S) | SGB | 100.0 % very good | 99.9 % very good |
| Pokemon - Gelbe Edition - Special Pikachu Edition CGBSGB (Deutschland) | CGB | 100.0 % very good | 100.0 % very good |
| Pokemon - Gold Version (USA, Europa) | CGB | 100.0 % very good | 99.3 % very good |
| Pokemon - Kristall-Edition (Deutschland) | CGB | 100.0 % very good | 99.6 % very good |
| Pokemon - Prisma | CGB | 99.3 % very good | 97.3 % good |
| Pokemon - Rote Edition (Deutschland) | SGB | 100.0 % very good | 99.9 % very good |
| Pokemon - Silberne Edition (Deutschland) | CGB | 100.0 % very good | 99.6 % very good |
| Pokemon - Version Argent (Frankreich) | CGB | 100.0 % very good | 99.4 % very good |
| Pokemon - Version Bleue (SGB Enhanced) (Frankreich) | SGB | 100.0 % very good | 99.9 % very good |
| Pokemon - Version Cristal (Frankreich) | CGB | 100.0 % very good | 99.4 % very good |
| Pokemon - Version Jaune - Edition Speciale Pikachu (CGB+SGB Enhanced) (Frankreich) | CGB | 100.0 % very good | 100.0 % very good |
| Pokemon - Version Or (Frankreich) | CGB | 100.0 % very good | 99.4 % very good |
| Pokemon - Version Rouge (SGB Enhanced) (Frankreich) | SGB | 100.0 % very good | 99.9 % very good |
| Pokemon - Versione Blu (SGB Enhanced) (I) | SGB | 100.0 % very good | 99.9 % very good |
| Pokemon - Versione Gialla - Speciale Edizione Pikachu (CGB+SGB Enhanced) (I) | CGB | 100.0 % very good | 100.0 % very good |
| Pokemon - Versione Rossa (SGB Enhanced) (I) | SGB | 100.0 % very good | 99.9 % very good |
| Pokemon - Yellow Version - Special Pikachu Edition (GBC, SGB Enhanced) (USA/Europa) | CGB | 100.0 % very good | 100.0 % very good |
| Pokemon Blue Full Color Hack (gen2) | CGB | 96.9 % good | 96.9 % good |
| Pokemon Blue Full Color Hack (vanilla) | CGB | 96.9 % good | 96.9 % good |
| Pokemon Green (USA) | SGB | 100.0 % very good | 100.0 % very good |
| Pokemon Pinball (Europa) | CGB | 100.4 % very good | 95.8 % good |
| Pokemon Puzzle Challenge (Europa) | CGB | 97.0 % good | 88.4 % playable |
| Pokemon Red (USA/Europa) | SGB | 100.0 % very good | 99.9 % very good |
| Pokemon Red Full Color Hack (gen2) | CGB | 96.9 % good | 96.9 % good |
| Pokemon Red Full Color Hack (vanilla) | CGB | 96.9 % good | 96.9 % good |
| Pokemon Red-Blue 2-in-1 (Unl) [S] | SGB | 100.6 % very good | 100.6 % very good |
| Pokemon Trading Card Game (Europa) | CGB | 98.4 % very good | 95.4 % good |
| Pokemon Trading Card Game E EnEsIt (Rev, 1) | CGB | 98.4 % very good | 95.4 % good |
| Pokemon Trading Card Game E EnFrDe | CGB | 98.4 % very good | 95.3 % good |
| Pokemon Trading Card Game E EnFrDe (Rev, 1) | CGB | 98.4 % very good | 95.3 % good |
| Pokonyan! - Yume no Daibouken (Japan) | SGB | 99.9 % very good | 95.2 % good |
| polishedcrystal-3.2.3 | CGB | 98.9 % very good | 97.8 % good |
| Ponta to Hinako no Chindouchuu - Yuutou Hen (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Pooh and Tiggers Hunny Safari (Europa) | CGB | 97.4 % good | 91.0 % playable |
| Pop 'N TwinBee (Europa) | DMG | 100.0 % very good | 99.6 % very good |
| Pop'n Pop (Europa) | CGB | 85.0 % playable | 70.9 % limited |
| Popeye (Japan) | DMG | 100.0 % very good | 99.5 % very good |
| Popeye 2 (Europa) | DMG | 100.1 % very good | 99.6 % very good |
| Popeye 2 (Japan) | DMG | 100.1 % very good | 99.6 % very good |
| Popeye 2 (Japan) (Rev 1) | DMG | 100.1 % very good | 99.7 % very good |
| Populous (Europa) | DMG | 98.6 % very good | 91.4 % playable |
| Populous (Japan) | DMG | 98.6 % very good | 91.1 % playable |
| Power Mission (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Power Mission (Rev 1) (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Power Pro GB (Japan) | SGB | 100.0 % very good | 95.0 % good |
| Power Pro GB (Rev 1) (SGB Enhanced) (Japan) | SGB | 100.0 % very good | 94.6 % good |
| Power Quest (Europa) | CGB | 99.8 % very good | 98.3 % very good |
| Power Quest - Gekitou Power Modeler (Japan) | SGB | 100.2 % very good | 95.6 % good |
| Power Racer (Europa) | DMG | 100.5 % very good | 100.5 % very good |
| The Powerpuff Girls - Bad Mojo Jojo (Europa) | CGB | 99.7 % very good | 92.2 % good |
| The Powerpuff Girls - Battle Him (Europa) | CGB | 98.9 % very good | 95.7 % good |
| The Powerpuff Girls - Bulle Contre Lui (Frankreich) | CGB | 97.5 % good | 85.5 % playable |
| The Powerpuff Girls - LAffreux Mojo Jojo (Frankreich) | CGB | 99.6 % very good | 91.7 % playable |
| The Powerpuff Girls - Paint the Townsville Green (Europa) | CGB | 99.6 % very good | 87.8 % playable |
| The Powerpuff Girls - Panique A Townsville (Frankreich) | CGB | 99.4 % very good | 90.1 % playable |
| Prehistorik Man (Japan) | DMG | 94.5 % good | 86.7 % playable |
| Pri Pri - Primitive Princess! (Japan) | DMG | 100.0 % very good | 98.8 % very good |
| Prince Naseem Boxing (Europa) | CGB | 99.1 % very good | 84.4 % playable |
| Prince of Persia (Europa) | DMG | 100.0 % very good | 99.6 % very good |
| Prince of Persia (Japan) | DMG | 100.0 % very good | 99.8 % very good |
| Prince YehRude (Unl) | DMG | 100.0 % very good | 100.0 % very good |
| Pro Foot (Frankreich) | CGB | 72.9 % limited | 63.3 % limited |
| Pro Mahjong Kiwame GB (Japan) | SGB | 99.9 % very good | 99.9 % very good |
| Pro Pool (Europa) | CGB | 62.1 % limited | 61.1 % limited |
| Pro Soccer (Japan) | DMG | 100.1 % very good | 96.3 % good |
| Pro Wrestling (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Probotector (Europa) | DMG | 100.1 % very good | 99.9 % very good |
| Probotector (Welt) (Contra Anniversary Collection) | DMG | 100.1 % very good | 100.1 % very good |
| Probotector 2 (Europa) | SGB | 100.1 % very good | 97.0 % good |
| Prophecy - The Viking Child (Europa) | DMG | 100.0 % very good | 99.6 % very good |
| Puchi Carat (Europa) | CGB | 100.1 % very good | 99.8 % very good |
| Purikura Pocket - Fukanzen Joshikousei Manual (Japan) | SGB | 100.0 % very good | 98.1 % very good |
| Purikura Pocket - Fukanzen Joshikousei Manual (Japan) (Rev 1) (NP) | SGB | 100.0 % very good | 98.1 % very good |
| Purikura Pocket 2 - Kareshi Kaizou Daisakusen (Japan) | SGB | 99.9 % very good | 98.7 % very good |
| Purikura Pocket 3 - Talent Debut Daisakusen (Japan) | SGB | 99.9 % very good | 99.7 % very good |
| Puyo Puyo (Japan) | SGB | 100.0 % very good | 98.1 % very good |
| Puyo Puyo (Rev 1) (SGB Enhanced) (Japan) | SGB | 100.0 % very good | 98.7 % very good |
| Puzzle Bobble GB (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Puzzle Boy (Japan) | DMG | 100.1 % very good | 97.4 % good |
| Puzzle Boy II (Japan) | DMG | 100.0 % very good | 99.2 % very good |
| Puzzle Nintama Rantarou (Japan) | SGB | 100.0 % very good | 99.8 % very good |
| Puzzle Road (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Puzzled (Europa) | CGB | 99.5 % very good | 93.5 % good |
| Puzznic (Japan) | DMG | 100.0 % very good | 99.8 % very good |
| Q Billion (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Q-bert II (Japan) | DMG | 100.1 % very good | 100.1 % very good |
| Q-bert II (USA/Europa) | DMG | 100.1 % very good | 100.1 % very good |
| QIX (Welt) | DMG | 100.0 % very good | 99.8 % very good |
| Qix Adventure (Europa) | CGB | 74.4 % limited | 74.1 % limited |
| Quarth (Japan) | DMG | 100.0 % very good | 99.9 % very good |
| Quest for Camelot (Europa) | CGB | 100.1 % very good | 99.9 % very good |
| Quiz Nihon Mukashibanashi - Athena no Hatena (Japan) | DMG | 100.8 % very good | 100.8 % very good |
| Quiz Sekai ha Show by Shoubai!! (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| R-Type (Japan) | DMG | 100.0 % very good | 99.6 % very good |
| R-Type II (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Racing Mini 4WD (Japan) | SGB | 99.9 % very good | 97.1 % good |
| Racing Mini 4WD - Let's Go!! MAX (Japan) | SGB | 100.0 % very good | 97.3 % good |
| Racing Tamashii (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Radar Mission (USA/Europa) | DMG | 100.0 % very good | 100.0 % very good |
| Radikal Bikers E Prototype | CGB | 82.3 % playable | 74.3 % limited |
| Raging Fighter (USA/Europa) | DMG | 100.0 % very good | 99.9 % very good |
| Railway (Sachen 4-in-1 Vol. 5) (Unl) | DMG | 100.0 % very good | 100.0 % very good |
| Rainbow Islands (Europa) | CGB | 99.6 % very good | 99.1 % very good |
| Rainbow Prince (Unl) | DMG | 100.0 % very good | 97.4 % good |
| Rampart (Japan) | DMG | 100.2 % very good | 100.2 % very good |
| Ranma Nibun no Ichi (Japan) | DMG | 100.1 % very good | 100.0 % very good |
| Ranma Nibun no Ichi - Kakugeki!! (Japan) | DMG | 100.1 % very good | 99.1 % very good |
| Ranma Nibun no Ichi - Part 2 (Japan) | DMG | 100.0 % very good | 99.7 % very good |
| Ray-Thunder (Japan) | DMG | 100.0 % very good | 95.5 % good |
| Rayman (Europa) | CGB | 97.2 % good | 92.7 % good |
| Rayman 2 - The Great Escape Europe EnFrDeEsIt | CGB | 90.8 % playable | 85.7 % playable |
| Ready 2 Rumble Boxing (Europa) | CGB | 93.4 % good | 89.4 % playable |
| Real Bout Special (Japan) | SGB | 100.1 % very good | 99.0 % very good |
| Red Arremer - Makai-Mura Gaiden (Japan) | DMG | 100.1 % very good | 100.0 % very good |
| Rekishi Masters 512 (Japan) | DMG | 101.4 % very good | 97.1 % good |
| Rekishi Nendai Anki Point 240 (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Renju Club (Japan) | SGB | 99.9 % very good | 98.1 % very good |
| Rentaiou (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Reservoir Rat (Europa) | DMG | 100.1 % very good | 97.3 % good |
| Reservoir Rat (Europa) | CGB | 95.6 % good | 88.3 % playable |
| Resident Evil Gaiden (Europa) | CGB | 99.8 % very good | 97.9 % good |
| Retrieve (Japan) | SGB | 99.9 % very good | 99.7 % very good |
| Return of the Ninja (Europa) | CGB | 73.2 % limited | 74.9 % limited |
| Riddick Bowe Boxing (Europa) | DMG | 100.0 % very good | 99.8 % very good |
| Ring Rage (Japan) | DMG | 100.0 % very good | 99.8 % very good |
| Rip-Tide Racer (Europa) | CGB | 100.0 % very good | 99.2 % very good |
| Roadster (Japan) | DMG | 100.1 % very good | 93.9 % good |
| Roadsters Trophy (Europa) | CGB | 100.0 % very good | 100.0 % very good |
| Robin Hood (Europa) | CGB | 99.5 % very good | 96.8 % good |
| Robin Hood - Prince of Thieves (Deutschland) | DMG | 100.0 % very good | 97.1 % good |
| Robin Hood - Prince of Thieves (Europa) | DMG | 100.0 % very good | 97.1 % good |
| Robin Hood - Prince of Thieves (Frankreich) | DMG | 100.0 % very good | 97.0 % good |
| Robin Hood - Prince of Thieves (S) | DMG | 100.0 % very good | 96.9 % good |
| Robocop (Japan) | DMG | 100.0 % very good | 98.0 % very good |
| RoboCop (Rev 1) (USA/Europa) | DMG | 100.0 % very good | 100.0 % very good |
| Robocop (USA) | CGB | 82.0 % playable | 81.7 % playable |
| Robocop 2 (Japan) | DMG | 100.0 % very good | 95.8 % good |
| RoboCop versus The Terminator (Europa) | DMG | 100.0 % very good | 99.3 % very good |
| Robot Wars - Metal Mayhem (Europa) | CGB | 91.5 % playable | 84.8 % playable |
| Rock'n Monster!! (Japan) | SGB | 100.0 % very good | 99.9 % very good |
| Rocket Racer - La glisse De Lextreme (Frankreich) | CGB | 89.5 % playable | 74.7 % limited |
| Rockman World (Japan) | DMG | 100.0 % very good | 99.8 % very good |
| Rockman World 2 (Japan) | DMG | 100.1 % very good | 99.9 % very good |
| Rockman World 3 (Japan) | DMG | 100.1 % very good | 89.4 % playable |
| Rockman World 4 (Japan) | DMG | 100.0 % very good | 98.0 % very good |
| Rockman World 5 (Japan) | SGB | 100.0 % very good | 96.1 % good |
| Rodland (Europa) | DMG | 100.1 % very good | 99.9 % very good |
| Rodland (Japan) | DMG | 100.1 % very good | 99.9 % very good |
| Roger Clemens MVP Baseball (Japan) | DMG | 100.0 % very good | 98.3 % very good |
| Roland Garros French Open (Europa) | CGB | 99.9 % very good | 99.3 % very good |
| Ronaldo V.Football (Europa) | CGB | 98.1 % very good | 97.7 % good |
| Roswell Conspiracies - Aliens, Myths & Legends (Europa) | CGB | 84.5 % playable | 76.2 % limited |
| Rubble Saver (Japan) | DMG | 100.0 % very good | 99.6 % very good |
| Rubble Saver II (Japan) | DMG | 100.0 % very good | 99.4 % very good |
| Rugrats - Typisch Angelica (Deutschland) | CGB | 99.2 % very good | 98.9 % very good |
| Rugrats Movie, The (USA) | CGB | 98.9 % very good | 98.1 % very good |
| Sa-Ga 2 - Hihou Densetsu (Rev 1) (Japan) | DMG | 100.0 % very good | 98.4 % very good |
| Sa-Ga 2 - Hihou Densetsu (Welt) (Ja) (Rev 1) (Collection of SaGa) | DMG | 100.0 % very good | 98.4 % very good |
| Sa-Ga 3 - Jikuu no Hasha (Welt) (Ja) (Collection of SaGa) | DMG | 100.0 % very good | 98.3 % very good |
| Sabrina - The Animated Series - Zapped (Europa) | CGB | 98.7 % very good | 94.6 % good |
| SaGa 2 - Hihou Densetsu (Japan) | DMG | 100.0 % very good | 98.4 % very good |
| SaGa 3 - Jikuu no Hasha (Japan) | DMG | 100.0 % very good | 98.3 % very good |
| Sagaia (Japan) | DMG | 100.0 % very good | 99.5 % very good |
| Same Game (Japan) | SGB | 99.8 % very good | 97.5 % good |
| Sangokushi - GameBoy Han (Japan) | DMG | 100.9 % very good | 97.9 % good |
| Sanrio Carnival (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Sanrio Carnival 2 (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Sanrio Uranai Party (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Sanrio Uranai Party (Rev 1) (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Santa Claus Junior (Europa) | CGB | 93.8 % good | 83.4 % playable |
| Satoru Nakajima - F-1 Hero '91 (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Satoru Nakajima - F-1 Hero - The Graded Driver '92 (Japan) | DMG | 100.0 % very good | 97.2 % good |
| Schiffe Versenken (Deutschland) | DMG | 100.4 % very good | 100.4 % very good |
| Scotland Yard (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Scrabble (Europa) | CGB | 88.7 % playable | 85.9 % playable |
| SD Command Gundam - G-Arms (Deutschland) | DMG | 100.0 % very good | 100.0 % very good |
| SD Gundam Gaiden - Lacroan' Heroes (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| SD Hiryuu no Ken Gaiden (Japan) | SGB | 100.1 % very good | 99.6 % very good |
| SD Hiryuu no Ken Gaiden 2 (Japan) (SGB Enhanced) | SGB | 100.1 % very good | 99.8 % very good |
| SD Lupin III - Kinko Yaburi Daisakusen (Japan) | DMG | 100.3 % very good | 95.9 % good |
| SD Saint Seiya Paradise (Japan) | DMG | 100.0 % very good | 99.0 % very good |
| SD Sengokuden - Kunitori Monogatari (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| SD Sengokuden 2 - Tenka Touitsu Hen (Japan) | DMG | 100.0 % very good | 99.8 % very good |
| SD Sengokuden 3 - Chijou Saikyou Hen (Japan) | DMG | 100.0 % very good | 99.6 % very good |
| Sea Battle (Europa) | DMG | 100.3 % very good | 100.3 % very good |
| Seaside Volley (Japan) | DMG | 100.1 % very good | 99.9 % very good |
| Seiken Densetsu (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Seiken Densetsu - Final Fantasy Gaiden (Japan) (Seiken Densetsu Collection) | DMG | 100.0 % very good | 100.0 % very good |
| Selection - Erabareshi Mono (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Selection I & II (Japan) | SGB | 100.1 % very good | 100.1 % very good |
| Selection II (Japan) | DMG | 100.2 % very good | 100.2 % very good |
| Sengoku Ninja-kun - Ninja Taro (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Sensible Soccer - European Champions (Europa) | DMG | 100.0 % very good | 99.5 % very good |
| Serpent (Japan) | DMG | 100.1 % very good | 100.1 % very good |
| Sesame Street - Elmo's 123s (GB Compatible) (Europa) | CGB | 100.2 % very good | 99.3 % very good |
| Sesame Street - Elmo's ABCs (GB Compatible) (Europa) | CGB | 100.2 % very good | 98.1 % very good |
| Sesame Street Sports (Europa) | CGB | 86.5 % playable | 88.9 % playable |
| Sewing Machine Operation Software (Europa) (En/Fr/De/It) (GB Compatible) | CGB | 100.0 % very good | 96.6 % good |
| Shadow Warriors (Europa) | DMG | 100.0 % very good | 99.9 % very good |
| Shanghai (Activision) (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Shanghai (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Shanghai Pocket (Japan) | SGB | 100.1 % very good | 99.2 % very good |
| Shantae (USA) | CGB | 92.0 % good | 73.4 % limited |
| Shelly Club (Europa) (En/Fr/De/Es/It) | CGB | 99.9 % very good | 98.5 % very good |
| Shikakui Atama wo Maruku Suru (Japan) | DMG | 101.3 % very good | 100.9 % very good |
| Shikakui Atama wo Maruku Suru - Nanmon no Shou (Japan) | DMG | 100.0 % very good | 90.6 % playable |
| Shikinjou (Japan) | DMG | 100.7 % very good | 100.1 % very good |
| Shin Nihon Pro Wrestling Tokon Sanjushi (Japan) | DMG | 100.1 % very good | 97.7 % good |
| Shinri Game 2, The - Daihan Hen (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Shinri Game, The (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Shippo de Bun! (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Shisenshou - Match-Mania (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Shonen Ashibe - Yuuenchi Panic (Japan) | DMG | 100.0 % very good | 99.9 % very good |
| Shou Hyper Fish (Japan) | SGB | 100.3 % very good | 98.9 % very good |
| Shougi (Japan) | DMG | 99.3 % very good | 99.3 % very good |
| Shougi Saikyou (Japan) | SGB | 100.0 % very good | 99.9 % very good |
| Shougi Saikyou (SGB Enhanced) (Japan) | SGB | 100.0 % very good | 99.9 % very good |
| Shuyaku Sentai Irem Fighter (Japan) | DMG | 100.0 % very good | 97.6 % good |
| Simpsons, The - Bart & the Beanstalk (Japan) | DMG | 100.7 % very good | 92.1 % good |
| Skate or Die - Bad 'N Rad (Europa) | DMG | 100.2 % very good | 99.8 % very good |
| Sky Ace (Sachen 4-in-1 Vol. 7) (Unl) | DMG | 100.1 % very good | 86.6 % playable |
| SMARTCOM (Europa) (Unl) | CGB | not playable | not playable |
| Smurfs 2, The (Europa) | DMG | 100.0 % very good | 100.0 % very good |
| Smurfs 3, The (Europa) | DMG | 100.0 % very good | 99.9 % very good |
| Smurfs Nightmare, The (Europa) | CGB | 100.0 % very good | 93.7 % good |
| Smurfs, The (Europa) | DMG | 100.0 % very good | 100.0 % very good |
| Smurfs, The (Rev 1) (SGB Enhanced) (USA/Europa) | SGB | 100.0 % very good | 98.2 % very good |
| Sneaky Snakes (USA/Europa) | DMG | 100.2 % very good | 100.2 % very good |
| Snoopy - Magic Show (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Snoopy no Hajimete no Otsukai (Japan) | SGB | 100.0 % very good | 100.0 % very good |
| Snoopy Tennis (Europa) | CGB | 88.0 % playable | 77.6 % limited |
| Snow Bros Jr. (Japan) | DMG | 100.0 % very good | 99.8 % very good |
| Snow Brothers (Europa) | DMG | 100.0 % very good | 99.8 % very good |
| Snow White and the Seven Dwarfs (Europa) (M9) | CGB | 99.7 % very good | 96.7 % good |
| SnowCross (Europa) | CGB | 91.3 % playable | 90.4 % playable |
| Soccer (EA) | SGB | 100.1 % very good | 91.4 % playable |
| Soccer (Japan) | DMG | 100.5 % very good | 90.5 % playable |
| Soccer Boy (Japan) | DMG | 100.2 % very good | 99.0 % very good |
| Soccer Manager (Europa) | CGB | 67.2 % limited | 68.4 % limited |
| SolarStriker (Welt) | DMG | 100.0 % very good | 100.0 % very good |
| Soldam (Japan) | DMG | 100.0 % very good | 99.9 % very good |
| Solitaire (Japan) | DMG | 100.1 % very good | 100.1 % very good |
| Solomon's Club (Europa) | DMG | 100.1 % very good | 100.0 % very good |
| Solomon's Club (Japan) | DMG | 100.1 % very good | 100.0 % very good |
| Sonic 3D Blast 5 (Unl) | DMG | 111.1 % very good | 111.1 % very good |
| Sonic 6 (Unl) | DMG | 100.0 % very good | 96.6 % good |
| Soreyuke! Speedy Gonzales (Japan) | DMG | 100.0 % very good | 99.4 % very good |
| Soreyuke!! Kid (Japan) | DMG | 100.2 % very good | 98.8 % very good |
| Soukoban (Japan) | DMG | 100.2 % very good | 100.2 % very good |
| Soukoban 2 (Japan) | DMG | 100.1 % very good | 99.9 % very good |
| Space Invaders (Japan) | DMG | 100.0 % very good | 99.6 % very good |
| Spacestation Silicon Valley (Europa) | CGB | 98.5 % very good | 90.6 % playable |
| Spanky's Quest (Europa) | DMG | 100.0 % very good | 100.0 % very good |
| Spartan X (Japan) | DMG | 100.1 % very good | 100.0 % very good |
| Speedball 2 - Brutal Deluxe (USA/Europa) | DMG | 100.0 % very good | 99.3 % very good |
| Spider-Man (Frankreich) | CGB | 99.2 % very good | 94.9 % good |
| Spirit of F-1, The (Europa) | DMG | 100.0 % very good | 100.0 % very good |
| Spiritual Warfare (USA) (Unl) | DMG | 117.7 % very good | 100.2 % very good |
| Spirou - La Panque Mecanique (Europa) | CGB | 99.9 % very good | 92.1 % good |
| Splitz (Europa) | DMG | 100.0 % very good | 99.6 % very good |
| Splitz (Japan) | DMG | 100.0 % very good | 99.6 % very good |
| Sports Collection (Japan) | DMG | 100.3 % very good | 98.9 % very good |
| Spot (Japan) | DMG | 100.2 % very good | 100.1 % very good |
| Spot - The Cool Adventure (Japan) | DMG | 100.0 % very good | 97.0 % good |
| Spot - The Video Game (Europa) | DMG | 100.2 % very good | 100.1 % very good |
| Spy vs. Spy (Europa) | CGB | 98.7 % very good | 98.6 % very good |
| SS Spinner - Yo for it (Japan) | SGB | 100.1 % very good | 94.9 % good |
| Star Sweep (Japan) | SGB | 100.1 % very good | 99.8 % very good |
| Star Trek - Generations - Beyond the Nexus (Europa) | SGB | 100.0 % very good | 100.0 % very good |
| Star Trek - The Next Generation (Deutschland) | DMG | 100.4 % very good | 100.0 % very good |
| Star Trek - The Next Generation (S) | DMG | 100.4 % very good | 100.0 % very good |
| Star Wars (Europa) | DMG | 100.0 % very good | 98.3 % very good |
| Star Wars (Rev 1) (USA/Europa) | DMG | 100.0 % very good | 98.2 % very good |
| Star Wars - The Empire Strikes Back (USA/Europa) | DMG | 100.0 % very good | 91.9 % playable |
| Star Wars Episode I - Obi-Wan's Adventures (Europa) | CGB | 87.8 % playable | 77.9 % limited |
| Stranded Kids (Europa) | CGB | 98.7 % very good | 96.0 % good |
| Street Fighter Alpha - Warriors' Dreams (Europa) | CGB | 99.2 % very good | 93.7 % good |
| Street Fighter II (Japan) | SGB | 100.0 % very good | 99.8 % very good |
| Street Fighter II (USA/Europa) | SGB | 100.0 % very good | 99.9 % very good |
| Street Racer (Japan) | DMG | 100.2 % very good | 99.8 % very good |
| Street Rider (Sachen 4-in-1 Vol. 1) (Unl) | DMG | 100.0 % very good | 89.1 % playable |
| Stuart Little - The Journey Home (Fr/De) (Europa) | CGB | 99.2 % very good | 92.3 % good |
| Sumou Fighter - Toukaidou Basho (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Super Ayanami Discovery SlideShow V1.1 (Unl) | DMG | 100.0 % very good | 98.6 % very good |
| Super B-Daman - Fighting Phoenix (SGB Enhanced) (Japan) | SGB | 100.2 % very good | 98.1 % very good |
| Super Battletank (Europa) | DMG | 100.2 % very good | 99.3 % very good |
| Super Bikkuriman - Densetsu no Sekiban (Japan) | DMG | 100.0 % very good | 98.1 % very good |
| Super Black Bass Pocket (Japan) | SGB | 100.1 % very good | 98.4 % very good |
| Super Black Bass Pocket 2 (Japan) | SGB | 98.6 % very good | 97.8 % good |
| Super Bombliss (Japan) | SGB | 100.2 % very good | 98.2 % very good |
| Super Breakout! (Europa) | CGB | 100.0 % very good | 100.0 % very good |
| Super Chase H.Q. (USA/Europa) | DMG | 100.0 % very good | 100.0 % very good |
| Super Chinese Fighter GB (Japan) | SGB | 100.0 % very good | 99.9 % very good |
| Super Chinese Land (Japan) | DMG | 100.2 % very good | 100.0 % very good |
| Super Chinese Land 1.2.3.Dash (Japan) | SGB | 100.2 % very good | 100.1 % very good |
| Super Chinese Land 2 (Japan) | DMG | 100.1 % very good | 100.1 % very good |
| Super Chinese Land 3 (Japan) | SGB | 100.1 % very good | 100.0 % very good |
| Super Donkey Kong GB (SGB Enhanced) (Japan) | SGB | 100.0 % very good | 92.4 % good |
| Super Hunchback (Europa) | DMG | 100.0 % very good | 99.0 % very good |
| Super Hunchback (Japan) | DMG | 100.0 % very good | 99.0 % very good |
| Super James Pond (Europa) | DMG | 100.1 % very good | 99.6 % very good |
| Super Mario 4 (Unl) [p1] | DMG | 100.1 % very good | 99.0 % very good |
| Super Mario Bros. Deluxe (USA/Europa) | CGB | 99.8 % very good | 98.8 % very good |
| Super Mario Land (Welt) | DMG | 100.1 % very good | 100.0 % very good |
| Super Mario Land (Welt) (Rev 1) | DMG | 100.1 % very good | 100.0 % very good |
| Super Mario Land 2 - 6 Golden Coins (Rev 1) (USA/Europa) | DMG | 100.1 % very good | 99.6 % very good |
| Super Mario Land 2 - 6 Golden Coins (USA/Europa) | DMG | 100.1 % very good | 99.6 % very good |
| Super Mario Land 2 - 6 Golden Coins Rev 2 (USA/Europa) | DMG | 100.1 % very good | 99.6 % very good |
| Super Mario Land 2 - 6-tsu no Kinka (Japan) | DMG | 100.1 % very good | 99.6 % very good |
| Super Mario Land 2 - 6-tsu no Kinka (Rev 1) (Japan) | DMG | 100.1 % very good | 99.6 % very good |
| Super Mario Land 2 - 6-tsu no Kinka (Rev 2) (Japan) | DMG | 100.1 % very good | 99.6 % very good |
| Super Momotarou Dentetsu (Japan) | DMG | 100.2 % very good | 97.0 % good |
| Super Momotarou Dentetsu II (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Super Pachinko Taisen (Japan) | SGB | 100.0 % very good | 99.4 % very good |
| Super R.C. Pro-Am (USA/Europa) | DMG | 100.0 % very good | 100.0 % very good |
| Super Robot Taisen (Japan) | DMG | 100.0 % very good | 99.8 % very good |
| Super Snakey (Japan) | SGB | 99.9 % very good | 99.8 % very good |
| Super Street Basketball (Japan) | DMG | 100.2 % very good | 98.8 % very good |
| Super Street Basketball 2 (Japan) | SGB | 100.2 % very good | 82.0 % playable |
| Supercross Freestyle (Europa) | CGB | 96.9 % good | 86.1 % playable |
| Supreme Snowboarding (Europa) | CGB | 91.3 % playable | 70.1 % limited |
| Suske en Wiske - De Tijdtemmers ~ Bob et Bobette - Les Dompteurs du Temps (Fr/Nl) (Europa) | CGB | 100.0 % very good | 96.6 % good |
| Suzuki Alstare Extreme Racing (Europa) | CGB | 99.5 % very good | 79.2 % limited |
| Swing (Deutschland) | CGB | 96.5 % good | 97.3 % good |
| SWIV (Europa) | CGB | 96.4 % good | 95.8 % good |
| Sword of Hope, The (Deutschland) | DMG | 100.0 % very good | 100.0 % very good |
| Sword of Hope, The (S) | DMG | 100.0 % very good | 100.0 % very good |
| Sword of Hope, The (Sw) | DMG | 100.0 % very good | 100.0 % very good |
| Sword of Su Zi, The - Trial Version (Unl) (V1.1) | DMG | 100.0 % very good | 99.9 % very good |
| Sylvester and Tweety (Europa) | CGB | 100.0 % very good | 99.8 % very good |
| T2 - The Arcade Game (Japan) | DMG | 100.0 % very good | 99.8 % very good |
| Taachiyan (Japan) | SGB | 100.0 % very good | 98.5 % very good |
| Tabaluga (Deutschland) | CGB | 100.0 % very good | 99.8 % very good |
| Taikyoku Renju (Japan) | DMG | 100.1 % very good | 100.0 % very good |
| Taito Variety Pack (Japan) | DMG | 100.0 % very good | 99.5 % very good |
| Taiyou no Tenshi Marlowe - Ohanabatake ha Dai-Panic (Japan) | DMG | 100.1 % very good | 99.7 % very good |
| Taiyou no Yuusha - Fighbird GB (Japan) | DMG | 100.1 % very good | 99.2 % very good |
| Takahashi Meijin no Bouken Shima II (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Takahashi Meijin no Bouken Shima III (Japan) | DMG | 100.2 % very good | 100.1 % very good |
| Tale Spin (Europa) | DMG | 100.2 % very good | 99.8 % very good |
| Tamagotchi (Frankreich) | SGB | 98.0 % very good | 90.6 % playable |
| Tamagotchi (Japan) | SGB | 97.6 % good | 89.9 % playable |
| Tamagotchi (USA/Europa) | SGB | 97.9 % good | 90.4 % playable |
| Tamagotchi 2 (Japan) | SGB | 99.3 % very good | 98.7 % very good |
| Tamagotchi 3 (Japan) | SGB | 100.3 % very good | 100.0 % very good |
| Taruru-To 2 (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Tarzan (Frankreich) | CGB | 98.6 % very good | 89.7 % playable |
| Tasmania Story (Japan) | DMG | 100.0 % very good | 83.3 % playable |
| Tatsujin Techou (Japan) | DMG | 101.1 % very good | 101.1 % very good |
| Taxi 2 (Frankreich) | CGB | 90.4 % playable | 75.1 % limited |
| Taxi 3 (Frankreich) | CGB | 79.5 % limited | 65.2 % limited |
| Taz-Mania (Europa) | DMG | 100.0 % very good | 100.0 % very good |
| Tazmanian Devil - Munching Madness (Europa) | CGB | 100.0 % very good | 86.4 % playable |
| TDL Fantasy Tour (Japan) | SGB | 100.1 % very good | 94.2 % good |
| Tecmo Bowl (Japan) | DMG | 100.3 % very good | 88.8 % playable |
| Teenage Mutant Hero Turtles - Back from the Sewers (Europa) | DMG | 100.1 % very good | 100.1 % very good |
| Teenage Mutant Hero Turtles - Fall of the Foot Clan (Europa) | DMG | 100.0 % very good | 100.0 % very good |
| Teenage Mutant Hero Turtles III - Radical Rescue (Europa) | DMG | 100.0 % very good | 96.1 % good |
| Teenage Mutant Ninja Turtles (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Teenage Mutant Ninja Turtles 2 (Japan) | DMG | 100.1 % very good | 100.1 % very good |
| Teenage Mutant Ninja Turtles 3 - Turtles Kiki Ippatsu (Japan) | DMG | 100.0 % very good | 94.7 % good |
| Tekichuu Rush (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Tekkyu Fight! - The Great Battle Gaiden (Japan) | DMG | 100.0 % very good | 99.8 % very good |
| Tenchi Wo Kurau (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Tenjin Kaisen - Mercenary Force (Japan) | DMG | 100.0 % very good | 99.9 % very good |
| Tenjin Kaisen 2 (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Tennis (Welt) | DMG | 100.1 % very good | 99.0 % very good |
| Tensai Bakabon (Japan) | DMG | 100.0 % very good | 99.2 % very good |
| Terminator 2 - Judgment Day (USA/Europa) | DMG | 100.0 % very good | 95.6 % good |
| Tesserae (Europa) | DMG | 100.4 % very good | 100.4 % very good |
| Test Drive 6 (Europa) | CGB | 100.1 % very good | 90.1 % playable |
| Test Drive 6 (GB Compatible) (Europa) | CGB | 100.1 % very good | 90.1 % playable |
| Tetris (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Tetris (Welt, Rev, A) | DMG | 101.2 % very good | 101.2 % very good |
| Tetris 2 (USA/Europa) | SGB | 99.6 % very good | 98.8 % very good |
| Tetris 2 (USA/Europa) (Rev 1) (SGB Enhanced) | SGB | 99.6 % very good | 98.8 % very good |
| Tetris Flash (Japan) | SGB | 99.6 % very good | 98.8 % very good |
| Tetris Plus (Japan) | SGB | 100.0 % very good | 100.0 % very good |
| TG Rally 2 (Europa) | CGB | 63.2 % limited | 56.1 % barely |
| Three Lions (USA) | CGB | 72.4 % limited | 62.6 % limited |
| Thunderbirds (Europa) | CGB | 99.0 % very good | 88.5 % playable |
| Thunderbirds (Europa, En/Fr/De/Es/It) | CGB | 99.0 % very good | 88.5 % playable |
| Thunderbirds (Japan) | DMG | 100.0 % very good | 96.9 % good |
| Tiger A Dragon (Unl) | CGB | 97.7 % good | 95.8 % good |
| Tintin in Tibet (Europa) | CGB | 98.5 % very good | 97.4 % good |
| Tintin in Tibet (Europa) (En/Es/It/Sv) (SGB Enhanced) | SGB | 99.8 % very good | 97.8 % good |
| Tintin in Tibet (SGB Enhanced) (Europa) | SGB | 99.8 % very good | 98.4 % very good |
| Tiny One Gameboy (Japan) | DMG | 100.0 % very good | 99.3 % very good |
| Tiny One Gameboy Special Use - 5-3 Bright Season (Japan) | DMG | 100.0 % very good | 99.3 % very good |
| Tiny Toon Advantures - Dizzy's Candy Quest (Europa) | CGB | 93.0 % good | 91.0 % playable |
| Tiny Toon Adventures - Babs' Big Break (Japan) | DMG | 100.0 % very good | 98.4 % very good |
| Tiny Toon Adventures - Babs' Big Break (USA/Europa) | DMG | 100.0 % very good | 98.4 % very good |
| Tiny Toon Adventures - Buster Saves the Day (Europa) | CGB | 98.4 % very good | 87.5 % playable |
| Tiny Toon Adventures - Wacky Sports (Europa) | DMG | 100.0 % very good | 99.5 % very good |
| Tiny Toon Adventures 2 (Japan) | DMG | 100.0 % very good | 99.9 % very good |
| Tiny Toon Adventures 3 (Japan) | DMG | 100.0 % very good | 99.2 % very good |
| Tip Off (Europa) | DMG | 100.0 % very good | 99.9 % very good |
| Titi - Le Tour du Monde en 80 Chats (Frankreich) | CGB | 99.4 % very good | 93.8 % good |
| Titus the Fox (Europa) | CGB | 100.0 % very good | 99.8 % very good |
| To-Heart Columns (Japan) | DMG | 100.0 % very good | 99.9 % very good |
| Tokio Senki (Japan) | DMG | 100.0 % very good | 99.9 % very good |
| Tokoro Jr. (Japan) | SGB | 100.0 % very good | 100.0 % very good |
| Tom and Jerry (Japan) | DMG | 100.1 % very good | 97.6 % good |
| Tom and Jerry - Mouse Hunt (Europa) | CGB | 87.9 % playable | 89.4 % playable |
| Tom and Jerry - Mousehunt (Europa) (En/Fr/De/Es/It) (Rev 1) | CGB | 88.0 % playable | 89.5 % playable |
| Tom and Jerry in Mouse Attacks (Europa) | CGB | 89.2 % playable | 74.9 % limited |
| Tom and Jerry Part 2 (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Tomb Raider (USA/Europa) | CGB | 94.1 % good | 90.6 % playable |
| Tomb Raider - Curse of the Sword (USA/Europa) | CGB | 95.7 % good | 92.7 % good |
| Tomb Raider 2 Unl C | CGB | 95.5 % good | 96.7 % good |
| Tomb Raider Unl C | CGB | 94.8 % good | 89.1 % playable |
| Tonic Trouble (Europa) | CGB | 99.9 % very good | 99.9 % very good |
| Tonka Raceway (Europa) | CGB | 86.6 % playable | 74.5 % limited |
| Toonsylvania (Europa) | CGB | 99.8 % very good | 95.5 % good |
| Tootuff (Europa) | CGB | 98.8 % very good | 93.7 % good |
| Top Gear Rally (Europa) | CGB | 73.7 % limited | 69.8 % limited |
| Top Gear Rally 2 (Europa) | CGB | 63.2 % limited | 56.1 % barely |
| Top Gun - Guts & Glory (USA/Europa) | DMG | 100.0 % very good | 90.0 % playable |
| Torpedo Range (Japan) | DMG | 100.0 % very good | 99.0 % very good |
| Total Carnage (USA/Europa) | DMG | 100.0 % very good | 99.8 % very good |
| Total Soccer 2000 (Europa) | CGB | 98.7 % very good | 88.0 % playable |
| Totsugeki Valations (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Totsugeki! Ponkotsu Tank (Japan) | DMG | 100.0 % very good | 99.5 % very good |
| Tottemo! Luckyman (Japan) | SGB | 100.1 % very good | 98.6 % very good |
| Tower of Druaga, The (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Toy Story (SGB Enhanced) (Europa) | SGB | 99.9 % very good | 83.9 % playable |
| Toy Story Racer (Europa) | CGB | 97.0 % good | 91.4 % playable |
| Track Meet (Japan) | DMG | 100.0 % very good | 88.9 % playable |
| Trap & Turn (Sachen) | DMG | 100.0 % very good | 97.6 % good |
| Trappers Tengoku - Spy vs Spy (Japan) | DMG | 100.3 % very good | 100.2 % very good |
| Trick Boarder (Europa) | CGB | 78.2 % limited | 79.9 % limited |
| Trip World (Europa) | DMG | 100.0 % very good | 96.5 % good |
| Trip World (Japan) | DMG | 100.0 % very good | 96.5 % good |
| Trump Boy (Japan) | DMG | 99.8 % very good | 99.8 % very good |
| Trump Boy II (Japan) | DMG | 99.8 % very good | 99.8 % very good |
| Trump Collection GB (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Tsume Go Series 1 - Fujisawa Hideyuki Meiyo Kisei (Japan) | SGB | 100.0 % very good | 100.0 % very good |
| Tsume Shougi - Hyakuban Shoubu (Japan) | DMG | 100.1 % very good | 100.1 % very good |
| Tsume Shougi - Kamiki Godan (Japan) | SGB | 100.0 % very good | 99.5 % very good |
| Tsume Shougi - Mondai Teikyou Shougi Sekai (Japan) | DMG | 100.2 % very good | 99.4 % very good |
| Tsumego (Japan) | DMG | 100.0 % very good | 99.9 % very good |
| Tsuri Sensei (Japan) | SGB | 100.0 % very good | 90.7 % playable |
| Tumble Pop (Japan) | DMG | 100.0 % very good | 99.0 % very good |
| Turok - Battle of the Bionosaurs (Japan) | DMG | 100.0 % very good | 99.7 % very good |
| Turok - Battle of the Bionosaurs (USA/Europa) | DMG | 100.0 % very good | 99.8 % very good |
| Turok 3 - Shadow of Oblivion (Europa) | CGB | 99.7 % very good | 63.0 % not playable |
| Turrican (USA/Europa) | DMG | 100.0 % very good | 98.3 % very good |
| TV Champion (Japan) | SGB | 100.1 % very good | 99.5 % very good |
| Tweenies - Doodles' Bones (En/De/Es/It) (Europa) | CGB | 99.1 % very good | 86.7 % playable |
| Tweenies - Doodles' Bones (Europa) | CGB | 99.0 % very good | 86.4 % playable |
| Tweety's High-Flying Adventure (En/Es/It) (Europa) | CGB | 99.4 % very good | 94.0 % good |
| Tweety's High-Flying Adventures (En/Fr/De) (Europa) | CGB | 99.4 % very good | 94.0 % good |
| Twin (Japan) | DMG | 100.0 % very good | 97.4 % good |
| Twin (Japan) | DMG | 100.0 % very good | 97.2 % good |
| TwinBee da!! (Japan) | DMG | 100.0 % very good | 99.6 % very good |
| Uchuu no Kishi Tekkaman Blade (Japan) | DMG | 100.0 % very good | 99.2 % very good |
| Uchuu Senkan Yamato (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| UEFA 2000 (Europa) | CGB | 97.3 % good | 97.0 % good |
| Ultima - Runes of Virtue (Japan) | DMG | 100.3 % very good | 100.1 % very good |
| Ultima - Runes of Virtue II (Japan) | DMG | 100.0 % very good | 99.3 % very good |
| Ultimate Fighting Championship (Europa) | CGB | 91.2 % playable | 79.1 % limited |
| Ultimate Surfing (Europa) | CGB | 82.8 % playable | 74.8 % limited |
| Ultraman (Japan) | DMG | 100.0 % very good | 98.9 % very good |
| Ultraman Ball (Japan) | SGB | 100.0 % very good | 99.6 % very good |
| Ultraman Chou Toushi Gekiden (Japan) | SGB | 100.1 % very good | 99.8 % very good |
| Ultraman Club (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Umaban Club (Japan) | DMG | 100.9 % very good | 100.8 % very good |
| Umi no Nushi Tsuri 2 (Japan) | SGB | 99.7 % very good | 88.5 % playable |
| Undercover Cops Gaiden - Hakaishin Garumaa (Japan) | DMG | 100.1 % very good | 100.1 % very good |
| Undoukai (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Uno (Europa) | CGB | 99.9 % very good | 99.3 % very good |
| Uno - Small World (Japan) | DMG | 100.1 % very good | 100.1 % very good |
| Uno 2 - Small World (Japan) | SGB | 100.0 % very good | 100.0 % very good |
| Uoozu (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Urusei Yatsura - Miss Tomobiki wo Saguse! (Japan) | DMG | 100.0 % very good | 99.7 % very good |
| V-Rally - Championship Edition (Europa) | CGB | 75.7 % limited | 61.9 % limited |
| Vattle Giuce (Japan) | DMG | 100.0 % very good | 99.2 % very good |
| Vegas Games (Europa) | CGB | 100.0 % very good | 99.7 % very good |
| Velious - Roland no Majuu (Japan) | DMG | 100.2 % very good | 100.2 % very good |
| Velious II - Fukushuu no Jashin (Japan) | DMG | 100.2 % very good | 98.8 % very good |
| Versus Hero - Kakutou Ou heno Michi (Japan) | DMG | 100.1 % very good | 99.9 % very good |
| Vex Block (Sachen) | DMG | 100.0 % very good | 100.0 % very good |
| VIP (Europa) | CGB | 99.5 % very good | 97.0 % good |
| Virtual Wars (Japan) | DMG | 92.1 % good | 87.7 % playable |
| Vitamina Oukoku Monogatari (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Volley Fire (Japan) | DMG | 100.0 % very good | 98.8 % very good |
| VS Battler (Japan) | DMG | 100.1 % very good | 100.0 % very good |
| Wacky Races (Europa) | CGB | 94.1 % good | 90.7 % playable |
| Walt Disney World Quest - Magical Racing Tour (Europa) | CGB | 99.7 % very good | 96.6 % good |
| Wapiko no Waku Waku Stamp Ralley! - Kingyo Chuuihou! (Japan) | DMG | 100.1 % very good | 100.1 % very good |
| Wario Blast featuring Bomberman! (SGB Enhanced) (USA/Europa) | SGB | 100.2 % very good | 100.1 % very good |
| Wario Land - Super Mario Land 3 (Welt) | DMG | 100.0 % very good | 100.0 % very good |
| Wario Land 3 (Welt) | CGB | 99.6 % very good | 99.3 % very good |
| Wario Land II (SGB Enhanced) (USA/Europa) | SGB | 100.1 % very good | 99.1 % very good |
| Warrior (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Water World (Europa) | DMG | 100.1 % very good | 97.8 % good |
| Wave Race (USA/Europa) | DMG | 100.0 % very good | 99.7 % very good |
| Wedding Peach - Jamapii Panic (Japan) | SGB | 100.0 % very good | 95.7 % good |
| Welcome Nakayoshi Park (Japan) | DMG | 100.2 % very good | 99.1 % very good |
| Wendy - Der Traum von Arizona (Deutschland) | CGB | 99.7 % very good | 96.6 % good |
| Wetrix GB (Europa) | CGB | 100.1 % very good | 100.0 % very good |
| Wheel of Fortune (Deutschland) | DMG | 100.1 % very good | 99.9 % very good |
| Who Framed Roger Rabbit (Europa) | DMG | 100.2 % very good | 100.1 % very good |
| Who Framed Roger Rabbit (S) | DMG | 100.2 % very good | 100.1 % very good |
| Wings of Fury (Europa) | CGB | 100.0 % very good | 96.9 % good |
| Winner's Horse (Japan) | DMG | 100.0 % very good | 98.8 % very good |
| Winnie the Pooh - Adventures in the 100 Acre Wood (Europa) | CGB | 100.0 % very good | 98.0 % very good |
| Wizardry Gaiden 1 - Suffering of the Queen (Japan) | DMG | 100.6 % very good | 97.3 % good |
| Wizardry Gaiden 2 - Curse of the Ancient Emperor (Japan) | DMG | 101.2 % very good | 97.9 % good |
| Wizardry Gaiden 3 - Scripture of the Dark (Japan) | DMG | 101.1 % very good | 98.2 % very good |
| Wizards & Warriors Chapter X - The Fortress of Fear (USA/Europa) | DMG | 100.0 % very good | 99.9 % very good |
| Woody Woodpecker (Europa) | CGB | 100.3 % very good | 99.9 % very good |
| Woody Woodpecker Racing (USA) | CGB | 67.6 % limited | 61.0 % limited |
| World Beach Volley - 1992 GB Cup (Europa) | DMG | 101.5 % very good | 101.5 % very good |
| World Beach Volleyball 1991 GB Cup (Japan) | DMG | 101.5 % very good | 101.5 % very good |
| World Bowling (Japan) | DMG | 100.0 % very good | 98.5 % very good |
| World Cup '98 (Europa) | SGB | 100.0 % very good | 98.7 % very good |
| World Cup (Japan) | DMG | 100.1 % very good | 87.6 % playable |
| World Cup Striker (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| World Cup USA '94 (Europa) | DMG | 100.0 % very good | 97.0 % good |
| World Cup USA '94 (Japan) | DMG | 100.0 % very good | 97.0 % good |
| World Ice Hockey (Japan) | DMG | 100.2 % very good | 97.4 % good |
| World Soccer GB (Japan) | SGB | 100.0 % very good | 87.8 % playable |
| Worm Visitor (Sachen 4-in-1 Vol. 5) (Unl) | DMG | 100.0 % very good | 99.9 % very good |
| Worms Armageddon (Europa) | CGB | 96.4 % good | 97.7 % good |
| WWF King of the Ring (Japan) | DMG | 100.0 % very good | 99.8 % very good |
| WWF Superstars (Japan) | DMG | 100.1 % very good | 98.2 % very good |
| WWF Superstars (USA/Europa) | DMG | 100.0 % very good | 98.1 % very good |
| WWF Superstars 2 (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| WWF Superstars 2 (USA/Europa) | DMG | 100.0 % very good | 100.0 % very good |
| X - Xekkusu (Japan) | DMG | 100.2 % very good | 86.2 % playable |
| X-Men - Wolverine's Rage (Europa) | CGB | 100.0 % very good | 99.7 % very good |
| Xenon 2 - Megablast (Japan) | DMG | 100.0 % very good | 99.4 % very good |
| Xtreme Wheels (Europa) | CGB | 99.6 % very good | 92.4 % good |
| Yaiba (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Yaka Sekaishi (Japan) | DMG | 101.3 % very good | 101.0 % very good |
| Yakuman (Japan) | DMG | 100.1 % very good | 100.0 % very good |
| Yakyuuman (Japan) | DMG | 100.1 % very good | 100.0 % very good |
| Yamakawa Nihon (Japan) | DMG | 101.4 % very good | 101.2 % very good |
| Yannick Noah Tennis (Frankreich) | DMG | 100.0 % very good | 98.0 % very good |
| Yie Ar Kung Fu (V1.1) (Unl) | DMG | 100.0 % very good | 99.0 % very good |
| Yogi Bear in Yogi Bear's Goldrush (Europa) | DMG | 100.0 % very good | 100.0 % very good |
| Yojijukugo 288 (Japan) | DMG | 102.2 % very good | 101.7 % very good |
| Yoku Tsukawareru Eiken 2 Kyuu Level no Kaiwa Hyougen 333 (Japan) | DMG | 100.8 % very good | 100.4 % very good |
| Yoshi no Cookie (Japan) | DMG | 100.0 % very good | 98.9 % very good |
| Yoshi no Panepon (Japan) | SGB | 100.2 % very good | 97.6 % good |
| Yoshi no Tamago (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Yu Yu Hakusho Dai-3-dan - Makai no Tobira Hen (Japan) | DMG | 100.0 % very good | 96.3 % good |
| Yu-Gi-Oh - Dark Duel Stories (Europa) | CGB | 99.9 % very good | 99.9 % very good |
| Yu-Gi-Oh - Das Dunkle Duell (Deutschland) | CGB | 99.9 % very good | 99.9 % very good |
| Yu-Gi-Oh - Duel des Tenebres (Frankreich) | CGB | 99.9 % very good | 99.9 % very good |
| Yu-Gi-Oh! Duel Monsters (Japan) | SGB | 100.2 % very good | 99.9 % very good |
| Yuu Yuu Hakusho (Japan) | DMG | 100.4 % very good | 90.9 % playable |
| Yuu Yuu Hakusho - Ankoku Bujutsu Kai (Japan) | DMG | 100.0 % very good | 98.4 % very good |
| Yuu Yuu Hakusho - Makai Touitsu (Japan) | SGB | 99.8 % very good | 99.1 % very good |
| Z - The Miracle of the Zone (Japan) | SGB | 100.0 % very good | 99.9 % very good |
| Z Kai - Chuga Kueitango 1132 Translator (Japan) | DMG | 102.0 % very good | 102.0 % very good |
| Z Kai - Eigo Kobun 285 Translator (Japan) | DMG | 102.0 % very good | 102.0 % very good |
| Z Kai - Etan 1500 Translator (Japan) | DMG | 102.0 % very good | 101.9 % very good |
| Z Kai - Jukugo 1017 Translator (Japan) | DMG | 102.4 % very good | 102.4 % very good |
| Z Kai - Kyukyoku no Kobun Tango (Japan) | DMG | 100.9 % very good | 100.9 % very good |
| Zankurou Musouken (Japan) | SGB | 99.9 % very good | 99.4 % very good |
| ZAS (Japan) | DMG | 100.0 % very good | 99.2 % very good |
| Zelda no Densetsu - Yume o Miru Shima (Japan) | DMG | 100.2 % very good | 100.2 % very good |
| Zelda no Densetsu - Yume o Miru Shima (Rev 1) (Japan) | DMG | 100.2 % very good | 100.2 % very good |
| Zen - Intergalactic Ninja (Europa) | DMG | 100.0 % very good | 99.3 % very good |
| Zen-Nippon Pro Wrestling Jet (Japan) | SGB | 100.1 % very good | 99.9 % very good |
| Zerd no Densetsu (Japan) | DMG | 100.1 % very good | 100.1 % very good |
| Zerd no Densetsu 2 - Xerd!! Gishin no Ryouiki (Japan) | DMG | 100.7 % very good | 99.5 % very good |
| Zettai Muteki Raijinou (Japan) | DMG | 100.6 % very good | 100.3 % very good |
| Zidane Football Generation (Europa) | CGB | 71.1 % limited | 60.3 % limited |
| Zipball (Sachen 4-in-1 Vol. 9) (Unl) | DMG | 100.0 % very good | 100.0 % very good |
| Zoids Densetsu (Japan) | DMG | 100.0 % very good | 100.0 % very good |
| Zoo Block (Sachen) | DMG | 100.0 % very good | 99.7 % very good |
| Zool (Europa) | DMG | 100.0 % very good | 99.2 % very good |
| Zoop (Japan) | DMG | 100.0 % very good | 100.0 % very good |

</details>

### Not supported

- **Game Boy Camera / Pocket Camera** (cart type $FC): the camera keeps its 30 photos in 128 KB of cart RAM,
  four times what Satoru has for cart RAM, and the GBA has no camera. The three camera ROMs start (their
  speed in the list above is measured), but taking and keeping photos does not work.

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
| `make VARIANT=everdrive` | `satoru_everdrive.gba` | EverDrive GBA | clock assumed |
| `make VARIANT=rumble` | `satoru_rumble.gba` | carts with rumble on GPIO | rumble also on GPIO pin 3 |
| `make VARIANT=batteryless_carts` | `satoru_batteryless_carts.gba` | repro carts with SRAM but no battery | the save is also kept in the flash ROM (see Saving); only this build has that code |
| `make VARIANT=superchis` | `satoru_superchis.gba` | SuperChis / SuperCard with SuperFW | **test build**: as the standard build (clock detected), but *ROM access* always stays *Normal*: SuperCard memory is too slow for the fast wait states |

The ROM header has the title `SATORU` and the game code `SATR` in every build (up to v0.9-rc1: `GMBC`,
Goomba Color's code, and `RTCX` in the EverDrive build).

`make GAMECODE=XXXX` sets another game code (4 characters; the output is then called `satoru_XXXX.gba`).
Flash carts and emulators may pick the save type by the game code, and the ROM has no save type marker
they could recognise it by otherwise. So test your own code on your own carts first (save, power off,
power on; also a game with 32 KB cart RAM and Japanese Pokémon Crystal) and pick a code no commercial GBA
game uses.

### Making a playable ROM

A playable ROM is the emulator with a Game Boy ROM appended:

    cat satoru.gba game.gbc > game.gba

On Windows: `copy /b satoru.gba + game.gbc game.gba`.

Without a command line: Satoru-Multi-Patcher, the program that was called ROM builder (Windows with a window, Linux and macOS; in the release
downloads) builds the ROM, also with several games and names with spaces. It also patches ROMs (IPS, EBP, BPS, UPS, xdelta, BDF, APS, RUP, PPF, Star Rod; a second patch on top, e.g.
a translation of a hack) and converts saves between Satoru and other emulators, flash carts and cartridge readers.
Details: [tools/multipatcher/README.md](tools/multipatcher/README.md).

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
(bootlegs only)", or in `~/.config/mgba/config.ini` (`[override.GMBC]` for builds up to v0.9-rc1):

    [override.SATR]
    savetype=SRAM512

### Transferring saves

    python3 tools/satorusave.py list   SATORU.sav [GAME.gbc ...]
    python3 tools/satorusave.py export SATORU.sav GAME.gbc GAME.sav
    python3 tools/satorusave.py import SATORU.sav GAME.gbc GAME.sav [--delete-states]

The tool needs the game's ROM and creates `SATORU.sav.bak` on import (with `--out NEW.sav` it writes a new
file instead). For carts with a clock, export writes the clock block along, and import takes it over
(`--no-clock` turns that off).

Without Python: the *Saves* tab of Satoru-Multi-Patcher does the same.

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

Satoru builds on earlier projects (listed below): Goomba, Goomba Color, Jagoomba Color and MiGoomba. Their
code has no license: all rights to it stay with its authors (FluBBa, Dwedit, Jaga and the Jagoomba Color
contributors, Michele Primavera). Satoru does not license that code, and the GPL below does not cover it.
Satoru also contains flash code from Lesserkuma's Goomba Color fork (batteryless build), used with permission;
the GPL below does not cover it either.

Excalica's own changes are Copyright (C) 2026 Excalica. They are free software: you can redistribute them
and/or modify them under the terms of the GNU General Public License as published by the Free Software
Foundation, either version 2 of the License, or (at your option) any later version (GPL-2.0-or-later). They
are distributed WITHOUT ANY WARRANTY; see [LICENSE](LICENSE) for details.

miniLZO is licensed under the GPL (`src/minilzo.107/COPYING`); the other third-party parts listed below keep
their own licenses.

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
