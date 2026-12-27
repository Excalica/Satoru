# gbtest: headless test and profiling tools

These tools (and `games.json`, the per-line sprite test ROM `testroms/objl` and `../satorusave.py`) come
from MiGoomba by Michele Primavera (https://github.com/michyprima/migoomba), with Satoru's changes on top.

[Deutsch](README.de.md) | **English**

Runs satoru builds with Game Boy test ROMs inside libmgba (mGBA 0.10.3) without a GUI.
Results include exact GBA cycle counts, so the same run serves as a regression and performance check.

## Setup

    tools/gbtest/build.sh        # clones mGBA 0.10.3, builds a static libmgba, build/gbaharness and build/gbref
    tools/gbtest/fetch_roms.sh   # downloads c-sp/game-boy-test-roms v7.0 into roms/

Requires git, cmake, a C compiler, Python 3 and devkitARM (for `arm-none-eabi-nm`/`objdump`).

## Test suites

    python3 tools/gbtest/runtests.py --emu satoru.gba --elf satoru.elf \
        --roms tools/gbtest/roms --out tools/gbtest/out/NAME [--game path/to/game.gbc] [--filter REGEX]

Suites and pass criteria (from each suite's `game-boy-test-roms-howto.md`):

| Suite | Exit | Pass |
|---|---|---|
| Blargg (combined ROMs) | fixed emulated time (documented time x1.5 + 2 s) | screenshot |
| Mooneye, SameSuite, AGE | opcode `LD B,B` | registers B,C,D,E,H,L = 3,5,8,13,21,34 |
| Mooneye (wilbertpol) | opcode `0xED` | same registers |
| dmg-acid2, cgb-acid2, Mealybug | `LD B,B` | screenshot |
| GBMicrotest | 1 s of emulated time | `$FF82 == $01` |
| `--game` | fixed GB frames | none: busy cycles and screenshots for review |

Screenshots are compared "up to recolouring": Satoru uses its own palettes, so a test passes when every
reference colour maps to exactly one output colour and vice versa. The GB screen sits at (40,8) in
Satoru's 240x160 frame. Gambatte's suite is not wired up yet (needs its hex-digit patterns).

Each result records `gba_cycles` (busy cycles: time with the CPU halted in IntrWait/Halt counts as idle, as
do single steps longer than 1000 cycles) and `gb_frames`. Runs are deterministic for a given build.

Compare two runs (status changes, busy cycles per GB frame):

    python3 tools/gbtest/diffruns.py out/base/results.json out/new/results.json [MIN_GB_FRAMES]

Noise floor: moving code around without changing what runs (e.g. a few unreachable instructions) shifts
busy cycles per GB frame by about 0.1% on Polished Crystal and about 0.2% over test ROMs with at least
300 GB frames (the default); short tests can move by tens of percent. Treat smaller differences as noise.
Game checkpoints stop on exact GB frames, so their screenshots can be compared between builds.

## Real games

    python3 tools/gbtest/gametests.py --emu satoru.gba --elf satoru.elf --out tools/gbtest/out/games \
        [--filter REGEX] [--record]

Commercial ROMs are never committed. Put them, under any file name, in `tools/gbtest/games/` (gitignored;
`--games DIR` for another folder). Each ROM is identified by its SHA-1 and looked up in `games.json`, which is
committed and holds, per game, the title, input script, the model Satoru chose, Satoru's busy cycles per GB
frame and, per checkpoint, hashes of Satoru's and the reference's GB screen. No images are stored.

Every game runs the same input script (`start-a`: wait for the intro, alternate Start and A for 20 s, then
leave it alone; screenshots at seven GB frames up to 2400) in two emulators:

- **Satoru**: each checkpoint screen must hash to the recorded one. A difference is `CHANGED` (a regression,
  or an intended change: inspect the shots in `--out`, then accept with `--record`). `HANG` means GB frames
  stopped advancing. Runs are deterministic.
- **Reference**: `build/gbref`, mGBA's own GB core, on the model Satoru picked (CGB, SGB or DMG). The `ref`
  column counts checkpoints where Satoru's screen equals the reference up to recolouring. Input timing can
  differ by a frame between the two, so this is informational: a lead to look at, not a failure. SGB games
  differ wherever Satoru's SGB palettes or packet timing do.

`--record` stores the current results for the games run (all, or those matching `--filter`). Unknown ROMs
show as `NEW`; games in the database whose ROM is missing are listed. Exit status is 0 only if every game is
`PASS`. `busy/fr` above 280,896 means the game runs slower than real time on a GBA.

## Comparing two builds over many games

    python3 tools/gbtest/gamescan.py diff --old OLD.gba --old-elf OLD.elf --new satoru.gba --new-elf satoru.elf \
        --games LIST --out tools/gbtest/out/scan [--filter REGEX] [--phases 3]

`LIST` is a JSON list of `{"name", "path"}` or a folder of ROMs. Each game runs 1800 GB frames in the normal
picture and in full screen, with Start and A pressed at fixed GB frames. Every 60 GB frames a checkpoint
notes hashes of the GB's state (work RAM, VRAM, OAM, HRAM, CGB palettes), of the picture (whole, per band of
8 rows, a coarse grid, what lies around the GB's picture) and the busy cycles since the last one. The records
of a build are cached by the hash of its `.gba` (`build/gamescan`), so the old build is measured once and
`run --emu ... --elf ...` measures one build ahead of time. Only names and numbers are written.

`check --emu ... --elf ... --out DIR [--profile]` holds one build against fixed limits, without a second build:
runs that stop, reach an instruction the GB does not have (`_lockup`), stand still at the end or stay blank;
a full screen that shows something else than the normal picture; and every window over real time (280,896
busy cycles per GB frame). With `--profile` the worst window of each such game is profiled and the games are
grouped by what the time goes to there (the game's own code, CGB palettes per line, the full screen renderer,
STAT/LY polls, the scan at the start...).

`diff` sorts every game into classes and lists the games of each:

- **state**: the GB's state differs, so emulation or timing changed; with the first GB frame, the regions and
  whether it lasts, repeats or passes. `locate --game NAME [--mode full]` runs both builds side by side from
  the checkpoint before and prints the first GB frame and the addresses that differ.
- **picture**: the state is the same and the picture is not: the GBA side. The bands that differ are given;
  a difference around the GB's picture is its own class.
- **full!=normal**: within one build the full screen shows something else than the normal picture at two
  checkpoints in a row (blank, or a grid far off): `new`, `both` or `old only`. This finds faults of the full
  screen without a build to compare with.
- **phase** (`--phases N`): the full screen is also entered 1 to N-1 GBA frames later; its picture should not
  depend on that.
- **render** (`--render N`, in `check` and `diff`): every N GB frames the normal picture is held against what
  the GB's state asks for. `gbrender.py` draws BG, window and sprites from VRAM, the sprite table on screen,
  the palettes and the display registers, which are followed line by line through that frame (so scroll and
  window changes during the frame are drawn as the GB would). The picture must use one colour wherever the
  renderer has one (by line where the palettes change from line to line): gamma, colour correction and SGB
  colours do not matter, a wrong tile, position, priority or line does. A game is listed with the layer most
  of the difference is in when 1 % of the picture differs at two checkpoints. A register write may count
  for the line before or after the one it was seen in, and sprites are taken from the table on screen or from
  the one the game sees, line by line (sprites moved during the frame), whichever fits a line better. The
  window is drawn only when WY met LY on a line that had it on, as on the GB. Nothing is compared while
  Satoru's own screens are over the game (ROM menu, the loading screen of the SGB border dry run), while the
  game's LCD is off or an SGB screen freeze holds the picture. Not seen: VRAM changed during the frame,
  colours that are wrong but consistent, a sprite the game moved that Satoru does not show, and the full
  screen (which `full!=normal` compares with the normal picture).
- **ref** (`--ref N`, in `check`): every N GB frames the normal picture is held against the one of mGBA's GB
  core (`build/gbref`), which runs the same game on the same model with the same keys. The two do not count
  frames alike, so mGBA's frame that fits best is looked for a few frames around the last offset found. The
  pictures are compared up to recolouring (each colour of one must be one colour in the other, either way
  round), so Satoru's DMG palettes, gamma and colour correction do not matter. A game is listed when 3 % of
  the picture differs at two checkpoints in a row, with the bytes of VRAM that differ there. It tells a real
  fault from a limit of the `render` check, and finds what that cannot see; it also lists games where the two
  emulators have run apart (other timing, another random number), which a look at the screens tells.
- **tempo**: busy cycles per GB frame over the run and in the worst window between two checkpoints, and
  whether the game crossed real time (280,896).

**Further into the games.** The default keys (Start, then A, before every 300th frame) leave most games at
their title or first menu. `gamescan.py explore --games ... --out plans.json` looks, in mGBA alone (about
5,000 frames a second), for key events that show more: per game the default plan and `--tries` random ones
(Start, A, B, the directions, held for 4 to 40 frames), scored by the different screens seen. On a sample
of 81 games a better plan was found for 76, with 54 % more screens in all. `--plans plans.json` in `run`,
`check` and `diff` plays them; their records are cached apart. Once a game is in play, `ref` lists more
games that only ran apart from mGBA (a few frames of timing decide what a game does next): look before
believing it.

It does not replace looking: a class says where to look, and games that only go wrong after minutes of play or
with other keys are not seen.

## Battery saves

    python3 tools/gbtest/savetest.py --emu satoru.gba --elf satoru.elf --out tools/gbtest/out/save

Builds small ROMs that keep a counter in cart RAM (MBC2, and MBC5 with 32KB of RAM, or 128KB in the header, using bank 3), then
runs them across simulated power cycles (each harness run is one power-on; the GBA battery save is kept
between runs), around Satoru's quick save / quick load hotkeys (R+Select / R+Start) and around opening
and closing the menu, with 32KB of GBA SRAM (mGBA's usual) and 64KB (like most flash carts).
Two copies that differ only in their header title, as Pokemon Gold and Silver differ after their first
16KB, must keep their own cart RAM; a save of a version before 1.2 (keyed by the first 16KB alone)
stays with the copy whose title it has, whichever starts first.
Behind a game list with names, the load state menu shows each copy's saved state under its name in
the list and marks the running copy's with `*`, an older version's entry too.
With GBA SRAM full of saved states, the menu that asks for room asks for what the save needs, Select
there deletes the chosen entry and the save goes in; the running game's own cart RAM (`*`) is not deleted.
Behind a game list, a game the cursor only passed over (the list runs it from its saved cart RAM) keeps
its cart RAM as it was, though it wrote into it as it started; the chosen game keeps what it wrote.
Prints OK or FAIL for each case; exit status 1 on a failure.
`gbaharness ROM.gba SAVE.sav [64]` keeps the save file; 64 makes it 64KB of SRAM.

How Satoru keeps cart RAM (src/sram.c): saved states and every game's packed (LZO) cart RAM fill GBA
SRAM from the start; the running game's cart RAM is also written through to the end, so it survives a
power-off and is packed on the next boot. Up to 8KB it lives at the last 8KB. 32KB cart RAM lives at
$8000-$FFFF while the game runs, on 64KB GBA SRAM when everything else fits below $8000 (with 4KB to
spare); the menu packs it and gives the whole SRAM back until the game resumes. Otherwise (32KB GBA
SRAM, or too many saves) 32KB cart RAM is only saved when the menu opens, and by the auto-save
when the game switches its cart RAM off.

The auto-save packs the cart RAM 20 frames after the last write (`autosave_hook`; the Pokemon card games: 2. Pokemon Card GB
has a HuC-1, which cannot switch its RAM off; the game's attempt counts: `HUC1ramenable`). If there is no
room the player is asked 4 or 12 frames later, after the last burst of a save and before the game says that it is saved
(Pokemon Gold, Silver and Crystal: 35 frames). If he goes on without saving, each later save is packed when there is room
for it, or asked for again ("went on" in `savetest.py`). A game that writes on and on is asked for once in 2 minutes, and
one that never switches its cart RAM off at most once a minute (`auto_save_check`). Count in GB frames (`frametotal`): the
game stands still while its cart RAM is packed.

The list of saves is changed so that the old save or the new one is whole at any moment (`updatestates`,
`list_change`): the new bytes go to free room first, a note of 32 bytes says what is to be done with them,
and the next start finishes it (`list_resume`, `list_finish`; `satorusave.py` `finish_list` for a save copied
from the cart before that). With no room for a copy only the difference between the old and the new packed
cart RAM goes there (`list_diff`), or the new entry comes behind the list and the old one goes then (`list_behind`:
the entry is the last one of the list after that). Nothing is written before it is known that one of the two fits
(`list_replace`); if none does, the delete menu asks for as much as the smaller one wants, and with that deleted the
game is saved ("enough space" in `savetest.py`). What is written to the list goes through `list_write`, `list_pieces`,
`list_change`, `list_finish`, `list_update` and `sram_put` (`bytecopy`, `memset8` and single bytes). A new
state is refused if another entry that could be replaced safely could not any more (`state_room`). "switched
off" in `savetest.py` cuts the power at up to 10 moments of each kind of write.

Loading a state puts the state's cart RAM into the game's packed save first (`state_sram`), and only then touches
the running game and its live copy. Without room for it the delete menu comes, and if that is left the state is
not loaded and the game goes on ("load without room" in `savetest.py`). The state itself can't be deleted there, and if
deleting all the rest would not do, that is said at once ("load, or never"). The live area is taken over only when what
is in it is packed: with a game list, or one ROM that is another game, the delete menu comes again at the start until
there is room ("full at start"). A state of another game: the cheats of the game that ran go off, and those switched
on in the other one the last time come on ("load, cheats"). If the load is given up they stay as they were. A state is
unpacked where the ROM banks with Game Genie codes in them are kept: they are built again before the game goes on
("cheats", with two cheats for the same byte of the ROM and two that have a code in common).

`tools/satorusave.py` moves a game's cart RAM between Satoru's GBA save and a plain Game Boy save
(cartridge dumps, EverDrive GB, emulators); `satorusave_test.py` checks it with Satoru itself:

    python3 tools/gbtest/satorusave_test.py --emu satoru.gba --elf satoru.elf --out tools/gbtest/out/gsave

## Clocks

    python3 tools/gbtest/rtctest.py --emu satoru.gba --elf satoru.elf --out tools/gbtest/out/rtc

Builds a small MBC3 ROM with timer, RAM and battery that reports the clock it latches, sets the clock
with A, and runs it across power-ons: the setting comes back as it was set and the running clock is
kept (the harness has no GBA cart clock). Three copies with other checksums set their clocks in turn:
the config keeps two settings, so the first game's must come back from its packed cart RAM, which
keeps its own (`sram.c` `rtc_rec`, 16 bytes at the end of the entry). A save of a version before 1.2,
whose keys were the checksum of the first 16KB alone, gives the setting back too, and keeps it for that
copy when another one with the same first 16KB and another title starts first. Then a round trip through
`tools/satorusave.py`: a plain save with a clock block in, Satoru's clock, the block out, and mGBA's GB
core reading it. Behind a game list, a copy that sets its clock as it starts (as Pokemon Crystal without a
saved game) keeps its setting when the cursor only passes over it. Exit status 1 on a failure.

## Menu and screen modes

    python3 tools/gbtest/uitest.py --emu satoru.gba --elf satoru.elf --roms tools/gbtest/roms --out tools/gbtest/out/ui

Drives the menu and the screen modes with the keys, as a player does, over cgb-acid2 and dmg-acid2,
whose picture stands still: "as before" is checked to the pixel, and VRAM, sprites and the per-line
buffers are read back. About 100 checks in 8 groups (`--only RE` picks groups); exit status 1 if one
fails; a few seconds.

| Group | What must hold |
|---|---|
| still | the ROM's picture stands still; the sprite cells are a copy of the BG tiles |
| menu | open: the page's 8 tile pictures in the sprite cells, 32 tile sprites, sprites on in every line; closed: picture, sprite cells and per-line sprite bit as before |
| pages | Right goes through every tile and round to the first page |
| submenus | Display, Options, Speed, Keys: while the list shows, the tiles' sprites are gone and the game's sprite cells are back; B returns to the tiles |
| language | the Lang tile steps through the 5 languages and back, each drawing other names |
| modes | Select+Right through Full, 4:3, 10:9 and back to Normal: Normal as before, the 16 one-colour tiles and the menu font's VRAM (both under full screen's memory) as before |
| menu-full | the menu opened from full screen: tiles complete; closed: full screen as before; Select+Right back to Normal as before |
| screen-setting | Display -> Screen to Full and back to Normal with the menu: as with R+Right |

Run it after any change to ui.c, fullscreen.s' enter/leave code, the sprite or window registers in
lcd.s, or the VRAM layout. It finds the two faults of v0.30.1 to v0.31.0 (a grid of marks, and dots
for a picture, in the normal screen after full screen) in builds that have them.

## Game list names

    python3 tools/gbtest/namestest.py --emu satoru.gba --elf satoru.elf --roms tools/gbtest/roms \
        --out tools/gbtest/out/names [--patcher BINARY]

The names a compilation's games have in the selection menu come from a table that Satoru-Multi-Patcher
writes in front of the first ROM (`SATORU-NAMES-1`, two zeros, the table's size, the number of names, 24
bytes a name; main.c `romnames`, `menuname`). Three test ROMs behind the emulator, with a table and
without: the list's lines (a short name, an empty one that leaves the header's title, one of 23
characters), the third game started from the list, and names with `# $ % [ ] _ &` and `"`, each drawn
with its own glyph and not as a logo block or a chip. With `--patcher` (a build of tools/multipatcher for
this system) the compilation the patcher makes from the same files and names must equal the image built
here byte for byte. Exit status 1 if a check fails. Run it after a change to the names, to `textstart`,
`findrom` or the ROM menu.

## Stack headroom (run after any change that adds IWRAM code or data, or to the menus and the save code)

    python3 tools/gbtest/stackcheck.py --emu satoru.gba --elf satoru.elf \
        --roms tools/gbtest/roms --out tools/gbtest/out/stack --game path/to/game.gbc

IWRAM is nearly full and .bss ends just below the user stack. Interrupts (the VBlank handler) run in
system mode on top of it. Below .bss's end sits CHR_DECODE, the tile decode table; a stack that reaches
it makes tiles decode wrongly until a canary triggers a rebuild. Until 2026-11-01 the stack overran it by
up to 168 bytes (24 more bytes of IWRAM broke cpu_instrs); moving rarely-run code to ROM fixed that.
Keep code that runs at most a few times per frame in .text (ROM) rather than IWRAM.

The check steps every instruction of real workloads: cpu_instrs, quick save and load, the menus and
questions of `savetest.py` that go deepest (a list of ROMs, no room, a state of another game), any --game.
An interrupt seldom comes at the deepest moment of a run, but on some GBA it does. So the deepest stack
of the program and the deepest interrupt are measured apart (`stackstats` in gbaharness.c), and the
check fails if both together leave less than --min-spare bytes (32). In a game that plays samples an
interrupt can come on top of another one: 3D Pocket Pool has 4 bytes left then (`--game`).

What goes deep in a menu has its stack in EWRAM: `menu_stack` (sram.c) for the questions for room, the
lists of saves and cheats and whatever looks through a list of ROMs, `LOAD_STACK` (lcd.s) for loading a
state and what packs cart RAM from a menu. `menu_stack` is where the LZO workspace is: not for a function
that packs. The auto save has nothing but small frames under the packing (`autosave_hook`: first it is
decided, then packed, then the rest).

## Sound

    python3 tools/gbtest/audiotest.py --emu satoru.gba --elf satoru.elf --base-emu OLD.gba --base-elf OLD.elf \
        --out tools/gbtest/out/audio tools/gbtest/games/*.gbc

records what games play and compares before (`--base-emu`), after and mGBA's GB core, with the same keys at the same GB
frames. Not the emulator's sound output is recorded but the writes to the sound registers with their times
(`audiolog.h`, command `audiolog` of both harnesses); `build/apurender` makes the sound from them with mGBA's channels:
for the reference as they are, for Satoru as a GBA puts them out (sampled and cut to 9-6 bits as SOUNDBIAS says, which
mGBA does not do). Per game: three WAVs, spectrograms, numbers (`results.json`); `report.html` has all of them with
players. The numbers are explained at the top of audiotest.py. `--res N` tries another SOUNDBIAS resolution without a
build. Half a minute for 24 s of eight games, before and after.

A game that is slower than real time plays its music slower: "behind" says by how much, and "spectrum" is large then
whatever the sound code does. The cut to fewer bits is GBATEK's description, not measured on a GBA.

## Per-line sprite test ROM

`testroms/objl/` holds a Game Boy test ROM for per-line sprites (lcd.s, "Per-line sprites"). It moves
sprites 0-2 on every line from the STAT HBlank interrupt, as Polished Crystal's music player does, with
segments placed against solid BG bars, the screen edges and 1-line gaps; `objl4` also writes a 4th
sprite every line, which must keep per-line sprites off. `build.sh` needs rgbds (`rgbasm`); `check.py`
runs both ROMs on mGBA's GB core and on each build given, and lists per segment the lines a build
misses or draws extra:

    tools/gbtest/testroms/objl/build.sh
    python3 tools/gbtest/testroms/objl/check.py satoru.gba [other.gba ...]

A normal build is one line off in mGBA: the GBA draws sprites a line ahead, so the per-line DMA copies
entries 2 lines early (`OBJL_LEAD`), while mGBA reads OAM when it draws the line. To compare in mGBA,
build a copy with `#define OBJL_LEAD 1` in lcd.s. On hardware, the sprite tile's row 0 is red and its
other rows blue: a right build shows red bars like a Game Boy, one copying a line too late blue ones,
and one copying a line too early loses the row-0 columns.

## Full screen

`runtests.py`, `profile.py` take `--screen 1` (2: 4:3, 3: 10:9) to run in the full screen mode
(fullscreen.s) and `--fsrate N` (0 auto, else every N-th frame drawn); `profile.py --redraw` makes
every frame drawn draw all its lines, for the cost of a whole picture. In a full screen run the
screenshot tests only record the picture's hash (status `SHOT`; the references are 160x144), and
`diffruns.py` lists the screenshots that differ between two runs. Which frames Auto draws depends on
the speed, so compare pictures between builds with `--fsrate 1`; tests slower than real time (blargg's
sound tests) can still be a frame apart. `stackcheck.py` adds full screen workloads by itself.

## Hi-colour fast paths

    python3 tools/gbtest/hicolourtest.py --emu satoru.gba --elf satoru.elf --out tools/gbtest/out/hic

Hi-colour pictures write 16 colours a line with HL=$FF69 from a table SP points at; lcd.s takes runs
of such writes straight to the palettes (`_D1h`, `_C1h`, `_36h`: pop de / ld (hl),e / ld (hl),d and
the forms with BC, and ld (hl),n). The test builds 20 small CGB ROMs, one per form, with the table at
an even or odd address and across 4 KB borders and the routine in ROM or copied to WRAM, and runs each
run of writes twice from a saved machine: as built, and with the plain POP / LD (HL),n handlers in the
opcode table. GB registers, cycles, the line, BCPS, the palettes, WRAM, HRAM and VRAM must be the same
afterwards (100 entries a ROM by default, `--entries N`; `--kinds ABCDN` picks the forms). A build
without `_C1h` is tested with form A only, one without `_36h` without N. Run it after any change to
these paths, to FF69_W / FF69_W_write or to the phase of the line in which palette writes are stored.

## Profiling

Exact cycle profile (every ARM instruction stepped and timed):

    python3 tools/gbtest/profile.py --emu satoru.gba --elf satoru.elf \
        --rom game.gb [--skip GBFRAMES] [--frames GBAFRAMES] [--annotate SYMBOL ...]

## Delay loops

    python3 tools/gbtest/delaytest.py --emu satoru.gba --elf satoru.elf --out tools/gbtest/out/delay \
        [--base-emu old.gba --base-elf old.elf]

Checks the hacks that do the passes of a loop a line at a time (`hack_delayloops`, `hack_delay`,
`hack_cntwait`, `hack_incloop` in gamespecific.s) with a ROM made on the spot: every form Satoru takes in
bank 0 (dec r / jr nz, dec rr / ld a,r / or r / jr nz, jr +0 ... / dec r / jp nz, copies in HRAM and RAM,
the wait that counts its passes in RAM, the loops without an end that add to or count up a byte of RAM),
the dec rr loops in the other ROM bank that quickhackfinder takes when it meets them (speedhack.c
find_delay), and forms it must leave alone, with the VBlank and timer interrupts on. It checks which branches were replaced in bank 0's copy, and with `--base-emu`
that AF, BC, DE, HL, both interrupt counts, LY, DIV and TIMA after every loop are the same as on the
other build: the hacks may save GBA time only. Two more ROMs have a wait loop in bank 0 and, every 32nd
frame, eight frames of a delay loop in bank 1: the wait loop must keep its quickhackfinder hack throughout,
and the delay loop get the other one (with a branch of the wait loop's kind: while the game is in the
delay, at least 100 of 800 frames); a third has two wait loops
21 bytes apart, which must have a hack each. Run it after any change
to those hacks, to quickhackfinder's slots, to the cost of an instruction they contain (nop, dec, inc,
ld a,r, ld a,(nn), ld (nn),a, ldh a,(n), and, or, jr, jp) or to `fetch`. Exit status 1 on a failure.

## Palette runs

    python3 tools/gbtest/palruntest.py --emu satoru.gba --elf satoru.elf --out tools/gbtest/out/palrun \
        [--base-emu old.gba --base-elf old.elf]

Checks the runs of BG palette writes done at once (`_02h`, `_12h`, `_E2h` in lcd.s; `hack_palruns` in
gamespecific.s finds the games) with a CGB ROM made on the spot: 24 x ld a,(hl+) / ld (bc),a, 16 x
ld a,(hl+) / ld (de),a and two runs of 16 x ld a,(hl+) / ld (c),a on every line from its HBlank routine,
and 32 of the last from a main loop that waits on STAT, with bytes from ROM, RAM, across a 4 KB border and,
in its last frames, from HRAM (which the handlers leave alone: they go out), BCPS wrapping and BCPS without
auto-increment, at single and double speed, in the normal picture and in full screen. Each
frame it records A, HL, LY and DIV after the last run and a sum of the 64 palette bytes read back. It checks
that the handlers were in, that a nop between a run and what must stand in front of it keeps them out, and
with `--base-emu` that all 256 records are the same as on the other build: the handlers may save GBA time
only. Two more ROMs are for the account the handlers keep of what they gain (`pr_credit`): a counted loop of
two units in every VBlank with runs of 32 in the picture (Puzzle Bobble Millennium's: they stay in), such
loops only, and a routine in RAM with a run of 32 units and BCPS set for each of 8 colours (NBA Hoopz's; they go
out for both); with `--base-emu` the passes of their main loop and the palette are compared. Run
it after any change to them, to `FF69_W_write`'s rules for a write, or to the cost of ld a,(hl+),
ld (bc),a, ld (de),a or ld (c),a. Exit status 1 on a failure.

## HDMA5 polling

    python3 tools/gbtest/hdmatest.py --emu satoru.gba --elf satoru.elf --out tools/gbtest/out/hdma \
        [--base-emu old.gba --base-elf old.elf]

Checks the reads of HDMA5 while an HBlank DMA runs (`FF55_R`, `FF55_poll`, `FF55_more` in io.s) with a CGB
ROM made on the spot: four HBlank DMAs a frame, waited for by a loop the emulator does not know (Caesars
Palace II's ldh a,($55) / inc a / ret z / jr; it must cost no more than the read itself), by one it knows
(bit 7,a / jr z, which ends the line), and one stopped with res 7,(hl). It sums LY and DIV after each wait.
With `--base-emu` the sums, the frames taken and the VRAM written must be the same as on the other build; the
busy cycles of both are printed. Run it after any change to those routines. Exit status 1 on a failure.

## MBC6

    python3 tools/gbtest/mbc6test.py --emu satoru.gba --elf satoru.elf --out tools/gbtest/out/mbc6

Checks the mapper of Net de Get - Minigame @ 100 (`mbc6_*` in mappers.s) with a CGB ROM made on the spot: the flash
memory, which Satoru does not have, must read as erased in all 16 KB of both windows, by the CPU and by DMA, also
after the commands for erasing and writing it, and the ROM banks must be right afterwards. The game itself does not
read there for a long time, so a comparison of its pictures does not show a mistake. Run it after any change to
those routines or to `mbc6_erased`. Exit status 1 on a failure.

## Core

    python3 tools/gbtest/coretest.py --emu satoru.gba --elf satoru.elf --out tools/gbtest/out/core \
        [--base-emu old.gba --base-elf old.elf] [--only bank,ly,sram,timer]

Four things in the core, each with ROMs made on the spot: HBlank DMA from a ROM bank that is switched away before
its block moves, the loops on LY that FF44_R's hacks skip through, the writers of a 32 KB game's cart RAM, and
the timer interrupts in 60 frames at eleven settings of TAC and TMA, some of them with more ticks in a line than
TMA leaves to count. Run it after any change to `DoDma_hdma_long`, `FF44_R`, `sram_W3`, `sram_W4`, `checkTimerIRQ`
or `tima_set`. Exit status 1 on a failure.

## Colours by the line in full screen

    python3 tools/gbtest/fspaltest.py --emu satoru.gba --elf satoru.elf --out tools/gbtest/out/fspal \
        [--base-emu old.gba --base-elf old.elf]

Still pictures whose palettes change during the lines, made on the spot, in full screen: they have to stand still
(with `--base-emu`: and be the other build's), and the normal screen has to be as before when it comes back. It
takes some minutes. Run it after any change to `fs_palrec`, `fs_rowbuf` or the palette DMA in fullscreen.s.

## Idle loops

Which loops a game waits in, found on the reference core (gbref `idlescan`: every instruction looked at),
and whether Satoru still runs them:

    python3 tools/gbtest/idlescan.py ROM_OR_DIR... --out DIR [--jobs N] \
        [--pathfinder pathfinder.json] [--emu satoru.gba --elf satoru.elf]

Each game runs from power-on in blocks of 600 GB frames: the start-a script, then changing input (walking,
hammering A, none, running and jumping, Start, random keys), until four blocks in a row bring no new loop
(at least 10 blocks, at most 30). A loop is a backward jump and its target; loops nest, interrupt routines
have their own. Each iteration is compared with the one before: idle (nothing but the clocks changed),
counter (one register or cell steps), linear (walks memory in fixed steps: a copy, a fill), work.

`DIR/summary.txt`:

- per game the share of the GB's time in idle loops (`idle%`), their share of the instructions run
  (`ins%`: what an emulator pays for), by class (A: waits for LY/STAT/timer/serial/IF or for VRAM to take a
  write, B: for a cell an interrupt routine writes, C: counter, D: a wait that counts meanwhile, E: keys,
  I: until an interrupt routine takes it out of the loop, ?: never left and reading nothing that names it;
  M: linear loops, listed apart), HALT and interrupt routines, the highest block;
- every loop worth 1 %: its code (the instructions one iteration runs, a called routine in braces), what
  ends it (`LY 8b>8c`, or the cell with the interrupt routine and
  instruction that writes it), where it runs, entries a frame, iterations an entry, IME, its heaviest block;
- the skip test (off with `--no-verify`): each loop's heaviest block is run from a saved machine once as
  it is and once with gbref's `idleskip` on that loop (its repeating iterations are not run up to the core's
  next event; a counter is stepped), and the hash of the whole machine is compared every 60 frames. The same:
  safe to skip (`safe%` per game). Different: class X, out of the idle loops (a shift or multiply loop that
  looked like a counter). "Nothing left out": not proven (a HALT in it, or an iteration longer than the gaps
  between events);
- with `--emu`/`--elf`: Satoru runs the same input to the blocks where the loops weigh most (up to 4), and
  over 60 GB frames the instructions it dispatches inside each loop (`gbtrace`) are set against the
  reference's (`pclog`). `open%` is the part of `ins%` Satoru still runs; the list "open" ranks those loops
  over all games. About 10 s a game more. It needs `DEVKITARM` (for `arm-none-eabi-nm`) and
  `build/gbaharness`: idlescan checks that before it scans. A comparison that fails shows as
  "Satoru: ERROR" in the game's status, and the exit status is then 1 (as for a game that did not run);
- the loop shapes (instructions with operands blanked) by number of games.

`--pathfinder FILE` takes the ways into the games from the collection's Pathfinder list (not in the
repository; `{id: {name, sha1, model, wayin}}`, `wayin` a list of `[GB frame, keys, frames held]` between
frame 1200 and 4200): a game found there by SHA-1 runs on the list's model, with no input to frame 1200,
then its own key plan or, without one, Start and A in turn; the blocks from frame 4200 on are play.

`DIR/<game>.json` has every loop and the blocks. Without a ROM, `idlescan.py --out DIR` writes
`summary.txt` again over every `<game>.json` in `DIR` (after runs of one game each). `idlescantest.py --out DIR` checks the scan against a ROM
it builds with one loop of every class (exit status 1 if one is not found as written); run it after a
change to gbref's idlescan or to the classes.

What a run over a collection of 3,268 ROMs found is in [idlescan-results.md](idlescan-results.md).

## Notes on Satoru under test

- Satoru already executes GB code during the ROM-menu fade-in (`run(0)`), before `run(1)`. The runner
  watches from before the first GB instruction; tests can finish within their first few frames.
- Because `run(0)` restarts the GB frame, how much GB time passes during start-up depends on GBA speed.
  Each build is deterministic, but a test can land a GB frame or two apart between builds, so
  `diffruns.py` compares busy cycles per GB frame rather than totals.
- Tests run in Satoru's normal (throttled) mode, as on hardware. Unthrottled mode (`novblankwait`,
  L+Start) is only cleared by `run()`, so it must be set after `run(1)` starts; whether it changes
  GB-visible behaviour has not been checked.

## Harness protocol

`build/gbaharness ROM.gba` reads commands on stdin and answers each with output lines followed by `ok`.
See the comment at the top of `gbaharness.c`; `harness.py` wraps it for Python.

Besides frames, keys, memory reads and screenshots it steps single instructions (`step`, `until`, `trace`,
`watch`) and keeps up to 16 machine states in memory (`ssave N` / `sload N`; the battery save file is not
part of them), so a test can try several frames for a key press and go back to the best one.
