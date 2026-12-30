# testlab: the tools of the big test runs

[Deutsch](README.de.md) | **English**

Adds to `tools/gbtest`: check whole libraries picture by picture, measure speed and compare builds. Comments and output are mostly German. No games, saves, pictures or BIOS files are included.

## Setup

    tools/gbtest/build.sh                                  # build libmgba
    export GBTEST=$PWD/tools/gbtest DEVKITARM=...          # for arm-none-eabi-nm
    export ROMS=GAMES LISTE=$PWD/romliste.tsv PLAENE=$PWD/tools/testlab/dreiphasen/plaene.json.gz
    python3 tools/testlab/romliste.py $ROMS $LISTE         # map your own games to the numbers by SHA-1
    sh tools/testlab/bildtest/hl/bau.sh; sh tools/testlab/vollbild/hl/bau.sh

Python 3 with numpy and Pillow. Usage and output are described at the top of each file.

## Folders

| Folder | Purpose |
|---|---|
| `bildtest` | every picture against mGBA's picture unit: wrong colours, missing sprites, tearing |
| `dreiphasen` | intro, in game, later in game: speed, hangs, pictures; plus ways into the games and a pause check |
| `vollbild` | half pictures, missing sprites, blinking and evenness in full screen |
| `fassungen` | two versions in all eight builds: picture, sound, speed, crashes. Expects `alt/`, `neu/` and `liste.tsv` (= `$LISTE` without its header) next to the scripts |
