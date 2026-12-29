# Satoru-Multi-Patcher

The program that was called ROM builder. Its version number is Satoru's (2.0a now); a letter behind it is a correction, of
this program or of Satoru, and the two belong together all the same. Only the translations are made for the very files of one build:
a corrected Satoru needs the Multi-Patcher with the same letter for them.

> [!CAUTION]
> **Multi-Patcher v2.0a belongs to Satoru v2.0a** and names the Satoru version it works with. For v1.26 XMas keep
> Multi-Patcher 1.61, for v1.20 and older 1.51. The translator accepts only the emulator files of the v2.0a release; for
> those of v2.0 keep Multi-Patcher 2.0.

Makes a playable GBA ROM: a Satoru build followed by one or more Game Boy ROMs, each padded or cut to
the size its header declares, as `make game.gbc` does (see "Making a playable ROM" in the main README).
For people who would rather not type `copy /b satoru.gba + game.gbc game.gba`.

An MBC5 game that is larger than its header says and holds more up there than filler or a repeat
(Bokujou Monogatari GB2 (Unl): 2MB, header 1MB) is kept whole and gets the size it has in its header:
Satoru takes a game's size and bank mask from the header, so such a game shows a black screen otherwise.
A larger game under a "ROM only, 32KB" header (Captain Knick-Knack (Sachen): 128KB) becomes an MBC1 game
of its size the same way.

The same program patches ROMs (IPS, BPS, UPS, xdelta and more) and converts battery saves between Satoru and
everything else, so one tool does all a game needs before it goes on the flash cart.

## satoru-multi-patcher.exe (Windows)

A double click opens a window in the style of Satoru's menu. Three tiles at the top choose the page:
"Create ROM", "Patch ROM" and "Saves". Each page shows its steps as cards, each explained in the
window itself. "Create ROM" has three: the Satoru file, the game (several: Satoru then shows a
selection menu; the list can be reordered), and where the finished ROM is saved (by default next to
the game, under its name; [translated](#translator) with `-tl` behind it). The "Create ROM" button writes it. The buttons open the usual file
dialogs; files can also be dropped on the window or on the .exe, and are told apart by their headers.
The dialogs offer only the file types the step takes (a game: .gb, .gbc, .sgb, .cgb, .gbx), and a
dropped file of another type is refused. "Whole folder" at the top of the page makes many ROMs at
once ([below](#a-whole-folder)).

The row of colours under the title picks one of Satoru's eleven menu designs (its landscape is the
window's background, and the tiles are the menu's own; `look/`, made by `make_look.py`), the chips beside it the
language (English, German, Spanish, French, Italian, as in Satoru's own menu; at first the system's);
both choices are kept in `Satoru-Multi-Patcher/design.txt` and `language.txt` in the user's settings
folder (`%APPDATA%`). The texts differ in length from language to language, so nothing in the window
has a fixed place: every page is laid out for the language in use, with the lines each text needs
(`layout.go`; `layout_test.go` lays out every page in every language), and the window is as tall as
its tallest page. On a low screen the games list gets fewer lines, then the pages lose their
introductions.

### A whole folder

"Whole folder: a ROM for each game" makes a ROM of its own from every game in a folder and in all folders below it, with its
translation if there is one. Choose the Satoru file and the folder, or drop the folder on the window or the .exe.

- The ROMs go into folders of the same names. Without another choice they are in `FOLDER (Satoru)`, beside the one with the games.
  Games of the same name in one folder keep their file types in it: `Game (GB).gba` and `Game (GBC).gba`.
- A translated ROM is `Game-tl.gba` ([below](#translator)), so one without a translation can lie beside it. Translated ROMs that
  Multi-Patcher 2.0 made have no `-tl`: they are left alone, and the list names them.
- Before it begins, the window says how many ROMs that will be, how many of them translated, and how much room they need.
- Files that are there already are left alone. So it can be stopped, or the window closed, and it goes on another time where it
  was. "Replace finished ROMs" replaces those that were made with this program, never another file.
- ROMs that are there but would be others now, as they were made with another Satoru file, from another game or before there was a
  translation, are out of date: the window says how many before it begins, and the list names them.
- A file that is no game, or cannot be read, does not stop the others. `Satoru-Multi-Patcher.txt`, beside the ROMs, lists what
  became of each game.
- ZIP files have to be unpacked first.

<p align="center">
  <img src="../../docs/multipatcher_folder.png" alt="A whole folder" width="260">
</p>

It is the same ROM as a single game gives, with one difference: games that gain less than one percentage point are translated,
too. Without the window:

    satoru-multi-patcher bulk satoru.gba FOLDER [-o FOLDER2] [--no-translator | --only-translated] [--overwrite]

### Translator

For 440 games "Create ROM" can add a translation: the parts of the game's program that run most often
then run directly as GBA instructions instead of being emulated step by step, and the game runs faster. On average the games
go from 87 to 97 % of full speed in full screen and from 92 to 99 % in the normal screen (measured in mGBA). The list with
the speed of every game is [Translator_Games.txt](../../docs/Translator_Games.txt). The speeds shown in the window are from
the translator's own test, which plays other scenes than the list.

- Choose the Satoru file and **one** game. If there is a translation the box is ticked, except for 30 games that would gain
  less than one percentage point: they keep their cheats that way. It can be changed at any time.
- The program translates the ROM you give it; it contains no game code. At the end it compares the file with the checksum of
  the one that was tested. If they differ, no file is written.
- The name of a translated ROM ends with `-tl`, for *translated*: `Game-tl.gba`. So it is told from the one without, and both can
  lie in one folder. That is the name the program offers; one that you give it ("Save as...", `-o`) stays as it is.
- **A flash cart finds a save by the ROM's name.** If you played a translated game as `Game.gba` before, give its save the new name,
  too: `Game.sav` becomes `Game-tl.sav`. Otherwise it looks as if the save were gone.
- Only the exact version of a game that was tested, and only the released files of Satoru v2.0a: standard, EverDrive,
  EZ-Flash Omega, EZ-Flash Omega DE and SuperChis. Compilations and other builds run as before.
- Translated games have no cheats. Their saves and save states work with and without the translation.
- 4 games are translated for the normal screen only, 4 for full screen only (8 on a SuperChis or a SuperCard).
- Behind a translated game the file has 64 KB or more of empty room, up to a multiple of 128 KB.

`tr_data.bin` holds what the translator knows about each game (places in the ROM, checksums, measured speeds); the emulator's
side of it is `src/layout.c`.

### Names for Satoru's game list

A compilation's games stand in Satoru's selection menu under the titles in their headers: at most 16
capitals, often a code (`POKEMON_GLDAAUD`). Under the games list is a field with the name of the
selected game there; type another (up to 23 characters; letters with accents become plain ones) and
"Reset" brings the header's title back. The game itself is not changed: Satoru knows a game by its
header (its colours, its fixes, its saves), so the names go into a table between the emulator and the
first game (`names.go` has its layout), and Satoru's game list shows them. Only a Satoru build that
reads the table (v1.1 and later) gets one (it holds the text the table starts with; the window says so when the
chosen build does not): an older build would take the table for a splash picture and find no game.
Without a window: `--name "Name"` behind a game.

<p align="center">
  <img src="../../docs/multipatcher_build.png" alt="Create ROM" width="260">
  <img src="../../docs/multipatcher_patch.png" alt="Patch ROM" width="260">
  <img src="../../docs/multipatcher_saves.png" alt="Saves" width="260">
</p>
<p align="center">
  <img src="../../docs/multipatcher_designs.png" alt="The window in Satoru's eleven designs" width="800">
</p>

    satoru-multi-patcher.exe [satoru.gba] [game.gbc ...]            the window, with these filled in (or a folder)
    satoru-multi-patcher.exe satoru.gba game.gbc [--name "Name"] [more.gb ...] -o out.gba      no window

It refuses a file that is not a Satoru build (no SATORU in the GBA header) or not a Game Boy ROM
(no header logo), removes a copier's 512-byte header, and stops at 32 MB. One file, nothing to
install; Windows 10 or later, 64-bit.

Sintax carts, as .gbx or as plain dumps, are turned into a plain MBC5 ROM on the way: their mapper
reorders the bank number and XORs every byte of the switchable bank, which Satoru does not emulate
(it would slow down every game); the result is what their "(Cracked)" dumps hold (sintax.go). The
32 games in the table there are known by their SHA-1: Super Sonik II, Shengui Diguo Zhi Emo Cheng,
2003 Crash II Advance, 2003 Digimom Sapphii, 2003 Kou Dai Guai Shou - Lan Bao Shi, 2003 Pocket
Monster Carbuncle, Super Robot War X (both dumps), Chuan Shuo, Digimon Yellow Jade, Donkey Kong 5,
Gui Wu Zhe 2, Ha Li Xiao Zi Di Er Bu, Hai Zhan Qi Bing, He Jin Zhuang Bei II, San Guo Wu Shang 5,
Shao Lin Shi San Gun, 2003 Ha Li Bo Te 2, 2003 Ha Li Xiao Zi IV, Yue Nan Zhan Yi 3, Yong Zhe Dou E
Long VIII, Pian Wai Zhang Huang Jin Tai Yang, Pokemon Sapphire (Unl), Quan Ba Tian Xia, Shaoling Legend,
Shu Ma Bao Long - Shui Jing Ban II, Space Baby, Tai Kong Bao Bei, Xing Qiu Da Zhan II, Zhen San Guo Wu
Shuang 2, Zhi Huan Wang and Zhi Zhu Xia III. Other Sintax carts are refused, as the values their code
sets are not known.

"Create ROM" is the above. The other two pages:

### Patch ROM

Applies a patch to a ROM, and optionally a second one to the result, as a translation of a ROM hack
needs: step 1 is the ROM and its patch, step 2 the second patch. The formats are told apart by
the patch's first bytes, whatever the file is called, and can be mixed:

| Format | Files | Checks the ROM it is applied to | Largest result |
|---|---|---|---|
| IPS, EBP | .ips, .ebp | no | 16 MB |
| BPS | .bps | CRC32 before and after | 512 MB |
| UPS | .ups | CRC32 before and after | 512 MB |
| xdelta (VCDIFF) | .xdelta, .vcdiff | a checksum of the result per window, unless made without | 1 GB |
| BDF (bsdiff) | .bdf, .bsdiff | no | 1 GB |
| APS (GBA) | .aps | size, CRC16 of each 64KB block before and after | 32 MB |
| APS (N64) | .aps | cart id and checksum of an N64 ROM | 256 MB |
| RUP (NINJA 2) | .rup | MD5 before and after | 512 MB |
| PPF 1-3 | .ppf | the 1024 bytes of the image a patch may carry | 1 GB |
| Paper Mario Star Rod | .mod | Paper Mario (USA) 1.0 only | 256 MB |

xdelta patches are read however xdelta3 packed them: with LZMA (its usual setting), with `-S djw`
or not at all; only the rare `-S fgk` is refused with a message. The DJW decoder (djw.go) is a
translation of xdelta 3.0.11's, which is under the GPL 2 or later like this project (later xdelta
versions are under the Apache License). The formats beyond IPS, BPS and UPS are read the way
[RomPatcher.js](https://github.com/marcrobledo/RomPatcher.js) reads them.

The largest result has a standard limit per format, fixed in the program (`formats` in patch.go):
what the format can address, or the largest medium it is used for, so that a damaged or wrong patch
cannot ask for all the memory there is. A patch that would make more is refused with a message
naming the limit.

"Advanced mode" at the bottom of the page changes them: ticking it shows a warning (what the limits
protect from) that has to be agreed to, and then adds a fourth tile, "Limits", with a field per
format in MB (1 to 4096), "Apply" and "Standard limits". Nothing is taken unless every field holds
a limit. The changes are not saved: unticking advanced mode or closing the program brings the
standard limits back. In the argument form `--max-size MB` replaces the limit of every format.

<p align="center">
  <img src="../../docs/multipatcher_advanced_warning.png" alt="The warning before advanced mode" width="260">
  <img src="../../docs/multipatcher_limits.png" alt="Advanced mode: the Limits page" width="260">
</p>

- Where a format carries checksums, a patch for another ROM version, a patch that is already
  applied and a damaged patch are refused, each with its own message. IPS and BDF have none and
  apply to anything.
- A copier's 512-byte header is removed from a Game Boy ROM first (patches are made for the plain ROM).
- "Correct the Game Boy header checksums" (on by default) puts the header checksum (0x14D, without
  which a Game Boy does not start the game) and the ROM checksum (0x14E-0x14F) right after patching.
  Files that are not Game Boy ROMs are left alone, so GBA ROMs can be patched too.
- "Then add the patched ROM as a game" puts the result into the game list of "Create ROM".

Without a window:

    satoru-multi-patcher patch rom.gbc patch.ips [second.ips] [-o out.gbc] [--keep-header] [--max-size MB]

### Saves

Moves a game's battery save between Satoru's GBA save (the .sav beside the Satoru .gba on the flash
cart, 32 KB or 64 KB, which holds every game's save packed) and a plain save as emulators, the
EverDrive GB and cartridge readers use (.sav, .srm). It is `tools/satorusave.py` (which comes from
MiGoomba's `goombasave.py`) in the window: the game's ROM is needed in both directions, as Satoru
finds a game's save by a checksum of its ROM.

- Into Satoru: a GBA save that does not exist yet is created (64 KB); an existing one is kept as
  `.bak`. The plain save may be exactly the cart's RAM, that with a 44- or 48-byte clock block
  (BGB, VBA-M, mGBA), longer (padded by a flash cart) or shorter (unused banks left out). Another
  GBA save of Satoru or Goomba can be the source too: the game's save is taken out of it.
- Out of Satoru: the plain save, for a cart with a clock followed by the 48-byte clock block.
- A GBA save longer than 64 KB (128 KB files of some carts) keeps its rest untouched.
- The game's saved states in Satoru hold older cart RAM; a box deletes them on the way in.

Without a window:

    satoru-multi-patcher save list satoru.sav
    satoru-multi-patcher save export satoru.sav game.gbc out.sav [--no-clock]
    satoru-multi-patcher save import satoru.sav game.gbc in.sav [-o new.sav] [--no-clock] [--delete-states] [--new-size 32]

Build (Go 1.21 or later, on any system; the released programs are made with Go 1.24.7, other versions make other files):

    GOOS=windows GOARCH=amd64 go build -trimpath -ldflags "-H windowsgui -s -w" -o satoru-multi-patcher.exe .
    go test ./...

`go build` on Linux or macOS gives the same program without a window (arguments only).

`./build.sh OUTDIR` builds what a release offers (the version comes from `var version` in `main.go`): the .exe with its icon (`satoru.ico`, drawn
by `make_icon.py`) and version details in the file's properties, zipped, and the programs for Linux
(x64, arm64) and macOS (Intel, Apple silicon) as .tar.gz. It also needs `zip` and
`x86_64-w64-mingw32-windres` (Debian/Ubuntu: `binutils-mingw-w64-x86-64`). The `multipatcher` job in
`.github/workflows/build.yml` runs it on every push and adds the files to the release on a tag.

The .exe is not signed: on the first start Windows shows "Windows protected your PC" with an unknown
publisher ("More info", "Run anyway"). The workflow marks where a signing step belongs.

Tested: the joining (`go test`, and against `make`'s output byte for byte through the argument
form on Linux). Patching: `go test` with patches built in the tests, and IPS and BPS patches made
by other tools (ips_util, python-bps) applied through the argument form with the same result; xdelta
and BDF patches made by xdelta3 3.0.11 (LZMA, DJW, unpacked, several windows, without a source, a
24 MB pair) and bsdiff 4.3 gave the same files, and small ones are in `testdata` for `go test`. UPS, APS,
RUP, PPF and EBP only against the tests' own encoders, written from the formats' descriptions and
RomPatcher.js's source; a Star Rod mod only as far as refusing another ROM. Saves: `go test`
compares every import and export byte for byte with `tools/satorusave.py`, which is itself tested
with Satoru (`tools/gbtest/satorusave_test.py`); reading a Goomba save rests on the layout being
the same and has not been tried with a real one. The window and the dialogs are plain Win32 calls (ui_windows.go); they compile, and
the structures passed have the sizes the API wants. The three pages of version 1.3 have been run
under Wine 9.0 in English and German, in all eleven designs (the pictures above). Of build.sh:
the icon and the version details are in the .exe's resource directory, and the Linux program runs.
The workflow job and the macOS programs have not run anywhere yet.

The names: `go test` for the table; and with a Satoru build that reads it, `namestest.py` (in
`tools/gbtest` of that build's source) starts a compilation with a table in the test harness: the
game list shows the names, the games behind the table run, and this program's compilation is the
same file byte for byte. The window's layout: `go test` lays out every page in
the five languages with the character widths of a wider font than the window's (every text has its
room, nothing overlaps, the window fits a screen of 768 lines); it does not open the window. Under Wine
the window of version 1.3 shows every page with its texts in their room, and it has run on
Windows.
