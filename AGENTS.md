# Working on Satoru

Originally from MiGoomba by Michele Primavera (https://github.com/michyprima/migoomba), adapted for Satoru.

Satoru: a Game Boy / Game Boy Color emulator that runs on the GBA, mostly ARM assembly.
The goal is compatibility and accuracy without costing GBA cycles. Pixel-perfect output is not a goal:
"good enough on screen, cheaper" usually wins. Real-hardware testing happens on GBA; mGBA results are a
proxy, so keep cycle-sensitive choices conservative.

## Build

    make                      # needs DEVKITARM; produces satoru.gba + satoru.elf

- make compares 1-second mtimes. After `git stash`/`checkout` in the same second, `touch src/all.s`
  (or `make clean`) before building, or you test a stale binary.
- `src/all.s` #includes every `.s` file into one object, so literal pools are shared per section:
  when `.text` grows you may get "pool needs to be closer"; add a `.ltorg` near the failing line
  (after an unconditional branch/return).

## Line endings

`src/` and the Makefile are CRLF, with global `core.autocrlf=input`. The Edit tool keeps CRLF. Scripts
must read/write with `newline=''` (Python) and keep `\r\n`. Check after editing:
`git diff --stat` and `git diff --stat --ignore-cr-at-eol` must show the same counts.

## Core layout (what bites)

- ARM register map in the CPU core: `gb_flg` r3, `gb_a` r4, `gb_bc` r5, `gb_de` r6, `gb_hl` r7,
  `cycles` r8, `gb_pc` r9, `globalptr` r10, `gb_sp` r11, `addy` r12. `ldr_`/`str_`/`ldrb_` macros
  address globals relative to `globalptr`.
- `cycles` counts down to the end of the scanline; the low 4 bits are flags (`CYC_IE`, `CYC_LCD_ENABLED`,
  `CYC_HALTED`). `CYCLE` = 16. Effective line, as tobuffer counts it: `scanline`, +1 when
  `cycles < scanline_oam_position` (HBlank); VBlank counts as line 0.
- Timers, STAT and LYC are evaluated once per scanline (timeout.s). The one mid-line event is the
  HBlank STAT interrupt (`stat_line_irq`): a CPU in HALT skips to mode 0, otherwise the line is split
  (`hblank_split`/`hblank_irq`; meanwhile STAT reads come from `FF41_R_split` and
  `scanline_oam_position` is 0). Code that compares `cycles` with line positions must allow for it.
- `blne_long`/`bl_long` clobber lr; `b_long` from IWRAM/VRAM needs a pool within 4 KB (`ldr pc,=label`).
- Display: per-line HBlank DMA 0-2 (BGxCNT/scroll, DISPCNT, WIN0H) armed at GBA line 7 (`do_gba_hdma`)
  and stopped at line 151 (`end_gba_hdma`). A DMA only re-latches its source on a 0->1 enable, so a missed
  stop corrupts every later frame. Per-line palettes (DMG BGP, CGB hi-colour) use a VCOUNT/HBlank IRQ
  chain (`bgp_vcount`, `hblank_palette`, `cgbp_*` in lcd.s).
- Code placement is a budget: IWRAM is full, `.vram1` (0x0600F000, 3584 bytes) is nearly full, ROM code
  costs ~7.5 cycles/instruction. Hot paths in IWRAM/VRAM, rarely-run code in `.text`. Check sizes with
  `arm-none-eabi-size -A satoru.elf`.
- After any IWRAM/stack change run `tools/gbtest/stackcheck.py` (needs >= 32 bytes spare).
- EWRAM between the heap start and `Next` (equates.h) is borrowed by the save code (`sram_copy`, LZO
  workspace, compressed buffers, from `ewram_start`) and by multiboot for the ROM; saves run past `Next`
  and `cleanup_ewram()` repairs what they hit. Don't grow `.sbss` (it moves the heap start): put
  emulator buffers in equates.h below `Next` and make them safe to clear in `cleanup_ewram()`.
- SuperFW's Direct-Save (`directsave.c`, `make VARIANT=superchis` only): `directsave.s` has the names and places that SuperFW's patch
  engine looks for, and SuperFW puts its own functions there. The .sav has 128 KB: GBA SRAM, and a journal behind it, so that a
  save is the old or the new one wherever the GBA is switched off (`ds_save`, `ds_redo`; `tools/satorusave.py` and the
  Multi-Patcher finish such a write, too). What sram.c writes to GBA SRAM goes through `ds_bytecopy` or `ds_memset8`, or calls
  `ds_touch`. In the running game a second program (the thread, `DS_BACKGROUND`) writes to the SD card while the game goes on, and
  GBA SRAM, `sram_copy` and the EWRAM up to `ewram_start` + 0x11000 are its own: whatever needs them calls `ds_wait` first, and
  the game's cart RAM writes go through `sramwptr`. `directsave.o` is linked last: translated games go by the addresses in IWRAM
  and VRAM.
- Battery saves: see "Battery saves" in tools/gbtest/README.md (live areas in GBA SRAM, `savetest.py`).

## Testing (tools/gbtest, see its README)

Set up once with `tools/gbtest/build.sh` and `fetch_roms.sh`. Runs are deterministic per build.

- Test ROMs: `runtests.py --emu satoru.gba --elf satoru.elf --roms tools/gbtest/roms --out DIR`
  (~900 tests, ~1 min); compare two runs with `diffruns.py A/results.json B/results.json`, which also
  reports busy cycles per GB frame. Noise floor ~0.1-0.2%.
- Real games: `gametests.py --emu satoru.gba --elf satoru.elf --out DIR [--filter RE] [--record]`.
  ROMs live in gitignored `tools/gbtest/games/`, identified by SHA-1 in `games.json`; each run is compared
  with Satoru's recorded screens and with mGBA's GB core (`build/gbref`) as reference. `busy/fr` above
  280,896 means slower than real time.
- Profiling: `profile.py --rom ...`. Harness (`build/gbaharness`) and gbref take line commands on stdin
  (documented at the top of each .c file): `until`, `trace`, `watch`, `dma`, `regs`; gbref `iolog`
  (register writes with LY/PC), `vram`, `cgbpal`, `peek`. `harness.py` wraps them in Python.
- Debugging a broken game: compare GB VRAM (Satoru's `XGB_VRAM` vs gbref `vram`) first. Equal means the
  bug is on the GBA side (tile/map conversion, palettes, per-line registers, DMA); different means
  emulation/timing. Then log the game's register writes with gbref `iolog` and compare per scanline.
- Menu and screen modes: `uitest.py --emu satoru.gba --elf satoru.elf --roms tools/gbtest/roms --out DIR`
  (seconds; exit status 1 on a failure). Run it after any change to ui.c, to entering or leaving full
  screen, to the sprite or window registers in lcd.s, or to the VRAM layout.
- Loop hacks that do a line's passes at once (`hack_delayloops`, `hack_delay`, `hack_cntwait`, `hack_incloop`, and
  quickhackfinder's delay loops in other banks, `find_delay`): `delaytest.py
  --emu satoru.gba --elf satoru.elf --out DIR [--base-emu OLD.gba --base-elf OLD.elf]` after a change to them
  or to the cycle cost of an instruction they contain.
- Runs of BG palette writes done at once (`_02h`, `_12h`, `_E2h` in lcd.s, `hack_palruns`): `palruntest.py --emu satoru.gba
  --elf satoru.elf --out DIR [--base-emu OLD.gba --base-elf OLD.elf]` after a change to them or to `FF69_W_write`.
- Loops that poll HDMA5 (`FF55_R`, `FF55_poll`, `FF55_more` in io.s): `hdmatest.py --emu satoru.gba --elf satoru.elf
  --out DIR [--base-emu OLD.gba --base-elf OLD.elf]` after a change to them.
- HBlank DMA's ROM bank, loops on LY, the writers of 32KB cart RAM, timer interrupts (`checkTimerIRQ`, `tima_set`):
  `coretest.py --emu satoru.gba --elf satoru.elf --out DIR` after a change to them. Colours by the line in full screen
  (`fs_palrec`, `fs_rowbuf`): `fspaltest.py`, with the same options.
- MBC6 (`mbc6_*` and `mbc6_erased` in mappers.s; one game, Net de Get): `mbc6test.py --emu satoru.gba --elf satoru.elf --out DIR`
  after a change to them (seconds; exit status 1 on a failure).
- The game list's names (`romnames`, `menuname` in main.c; the table Satoru-Multi-Patcher writes in front of the
  first ROM): `namestest.py --emu satoru.gba --elf satoru.elf --roms tools/gbtest/roms --out DIR [--patcher BINARY]`
  after a change to them, to `textstart`, `findrom` or the ROM menu.

Before committing an emulator change: test ROMs (no unexplained PASS->FAIL), all games (inspect every
CHANGED screen against the old build and the reference, then `--record`), stackcheck, uitest, and
report the cycle cost per game.

## How we work

- Commercial ROMs and game screenshots are never committed or published (no artifacts with game
  images); keep comparison pages local. Scratch files go in the session scratchpad.
- Branch: work on `master`; don't create branches or push unless asked.
- Commit tooling (tools/gbtest) separately from emulator fixes, one fix per commit, each commit building.
  Messages: a short subject, then what was wrong (with the game/test that shows it), what changed, and
  the measured cost and test changes. Re-record `games.json` in its own commit.
- Measure, don't guess: state cycle costs from runs (per game, vs the previous build), and say when a
  number is within noise. Explanations get verified before being reported; correct earlier claims
  openly when they turn out wrong.
- Prefer zero-cost or rarely-run fixes; anything on a per-instruction or per-scanline path must be
  justified by measurements.
