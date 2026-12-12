# Idle loops of a collection (idlescan, 12 December 2026)

What `idlescan.py` (see README.md, "Idle loops") found over a collection of 3,268 Game Boy and Game Boy
Color ROMs. The ROMs and the per-game results are not part of this repository; this page has the totals.

## The run

- 3,268 ROMs: a main list of 3,222 and, run last and counted apart, 46 Sachen cartridges.
- Each game on the model and with the keys of its Pathfinder plan (`--pathfinder`), in blocks of 600 GB
  frames until four blocks bring no new loop; skip test on; Satoru comparison on (`--emu`/`--elf`) against
  Satoru as of commit e26acef, the same build for the whole run. Everything else at its defaults.
- 38.4 core hours for the main list. The tool changed while the run went on (its commits of 11 and 12
  December up to 8c5bff4); games a change could affect were run again.
- The totals below were worked out by the run's own script from the per-game JSON, with the formulas of
  `idlescan.py`'s summary.

16 games of the main list do not run on the reference core and are left out of the totals, all of them
unlicensed: 9 stay in one loop from start to end, 6 halt for ever, and one hangs the core itself (gbref's
watchdog ends it). That leaves 3,206.

## Totals (3,206 games)

| | mean | median |
|---|---|---|
| time in idle loops (`idle%`) | 32.4 % | 20.9 % |
| instructions in idle loops (`ins%`) | 37.6 % | 37.3 % |
| of them in loops that passed the skip test (`safe%`) | 30.9 % | 22.1 % |
| of them Satoru still runs (`open%`, 3,136 games compared) | 10.6 % | 5.0 % |
| time in HALT | 31.9 % | 28.8 % |

- `idle%` of 50 % or more: 1,123 games; 20 % or more: 1,612; below 5 %: 1,048.
- `open%` of 20 % or more: 489 games; 5 % or more: 1,565; below 1 %: 462.
- 82.0 % of the instructions in idle loops are in loops that passed the skip test.

The skip test over all idle loops: 19,997 came out the same, 8,913 had nothing left out (not proven: an
iteration longer than the gaps between the core's events, or a HALT in it), none differed, 34,582 were
not tried (small loops below the twelve a game tries). 2,860 loops that looked like counters failed it
(class X: 0.2 % of a game's time on average).

By class (loops; mean share of a game's time):

| class | what | loops | time |
|---|---|---|---|
| B | waits for a cell an interrupt routine writes | 5,885 | 19.4 % |
| A | waits for LY, STAT, a timer, the serial transfer or IF | 41,116 | 6.5 % |
| C | counter (delay) | 14,532 | 3.5 % |
| D | waits and counts meanwhile | 1,771 | 2.2 % |
| I | taken out by an interrupt routine | 145 | 0.7 % |
| ? | never left, reading nothing that names it | 40 | 0.1 % |
| E | waits for a key | 3 | 0.0 % |
| M | linear: copy, fill, sum (work, listed apart) | 186,827 | 8.7 % |

1,048 different idle shapes (classes A, B, D, E, I; a shape is a loop's instructions with their operands
blanked; loops of 0.1 % of a game or more): 564 of them in two games or more, 201 in five or more, 58 in
twenty or more.

## The most common idle shapes (main list)

| shape | waits for | games | mean time where it occurs |
|---|---|---|---|
| `ldh a,[STAT]; and n; jr nz` | LCD mode 0 | 1,107 | 1.9 % |
| `ldh a,[LY]; cp n; jr nz` | a line (mostly VBlank) | 848 | 7.5 % |
| `ldh a,[LY]; cp n; jr c` | a line or later | 511 | 4.6 % |
| `ldh a,[STAT]; bit 1,a; jr nz` | LCD mode 0 | 414 | 1.7 % |
| `ldh a,[$ffnn]; and a; jr z` | an interrupt routine's flag | 260 | 40.2 % |
| `ldh a,[STAT]; and n; jr z` | LCD mode 2 or 3 | 217 | 2.0 % |
| `ld a,[nnnn]; or a; jr z` | an interrupt routine's flag | 188 | 43.6 % |
| `bit 1,[hl]; jr nz` | LCD mode 0 (hl at STAT) | 184 | 2.0 % |
| `ld a,[nnnn]; or a; jr nz` | an interrupt routine's flag | 183 | 12.8 % |
| `ld a,[nnnn]; and a; jr z` | an interrupt routine's flag | 149 | 34.2 % |
| `ldh a,[STAT]; and $03; cp $01; jr nz` | LCD mode 1 (VBlank) | 113 | 4.1 % |
| `ld a,[nnnn]; and a; jr nz` | an interrupt routine's flag | 108 | 14.9 % |
| `ldh a,[$ffnn]; or a; jr z` | an interrupt routine's flag | 97 | 39.5 % |

Counters, for comparison: `dec a; jr nz` (the delay of the OAM DMA routine in HRAM) in 2,938 games with
0.7 % of the time; `nop; nop; nop; dec de; ld a,d; or e; jr nz` in 551 games with 4.3 %.

## What Satoru still runs

The shapes with the most games in which Satoru runs 0.5 % or more of the game's instructions inside them
(games; `open%` summed over those games, in points):

| shape | class | games | sum |
|---|---|---|---|
| `ldh a,[STAT]; and n; jr nz` | A | 400 | 646 |
| `ldh a,[LY]; cp n; jr nz` | A | 311 | 901 |
| `dec a; jr nz` | C | 277 | 661 |
| `nop; nop; nop; dec de; ld a,d; or e; jr nz` | C | 271 | 1,183 |
| `ldh a,[$ffnn]; and a; jr z` | B | 214 | 552 |
| `ldh a,[STAT]; bit 1,a; jr nz` | A | 189 | 293 |
| `ld a,[nnnn]; or a; jr z` | B | 174 | 689 |
| `ldh a,[LY]; cp n; jr c` | A | 170 | 487 |
| `ld a,[nnnn]; and a; jr z` | B | 130 | 487 |
| `ld a,[nnnn]; or a; jr nz` | B | 113 | 430 |

The games with the largest `open%`: Game Boy Controller Kensa Cartridge (J) 89.0, Puzznic (J) 88.5,
Fastest Lap (UJ) 87.4, Chacha Maru Panic (J) 86.6, Perfect Dark (UE) 86.4, Spiritual Warfare (U) 85.2,
Fastest Lap (U) 83.7, Tsumego (J) 83.3, Pri Pri - Primitive Princess! (J) 81.7, 4-in-1 Funpak (J) 78.8 and
(UE) 78.7, Twin (J) 78.2, Robocop (U) 77.0, To-Heart Columns (J) 75.7. In Perfect Dark it is spread over
many loops; in the others one loop has nearly all of it.

## The Sachen cartridges (46)

All 46 ran. 23 have a Sachen mapper in mGBA (9 MMC1, 14 MMC2); the other 23 are early Sachen games that run
with the mapper their header names. Mean and median: `idle%` 66.7 / 71.7 %, `ins%` 66.9 / 69.5 %, `safe%`
60.1 / 62.7 %, `open%` 11.2 / 6.5 % (44 compared), HALT 3.0 / 0.0 %. The multicarts 4B-001 to 4B-006
show only the logo on the reference core and do not reach their menu there, so their numbers say little.

## How far the numbers reach

- The reference core is mGBA's. What it does not run right is not measured: the 16 games above, and any
  game whose way into play it does not follow.
- A game is measured in the scenes its key plan leads to. A wait that only a later scene has is not seen.
- `open%` compares up to four scenes of 60 GB frames per game; Satoru plays the same keys, but its game
  state can differ from the reference's.
- Class "?" loops (40) are waits whose end never came, or games that stopped; the scan cannot tell which.
