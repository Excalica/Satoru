#!/bin/sh
# bau.sh: baut hl/build/gbaharness mit der libmgba von tools/gbtest/build.sh. GBTEST: dieser Ordner
set -e
G=${1:-$GBTEST}; [ -f "$G/build/mgba/libmgba.a" ] || { echo "Es fehlt $G/build/mgba/libmgba.a"; exit 1; }
cd "$(dirname "$0")"; mkdir -p build; B=$G/build; W=""
for n in 10 11 12 13 14 21 22 23 24 30 31 32 33 34 41 42 43 44 50 51 52; do W="$W -Wl,--wrap=GBAudioWriteNR$n"; done
cc -O2 -std=gnu11 -I$B/mgba-src/include -I$B/mgba/include -DM_CORE_GBA gbaharness.c $B/mgba/libmgba.a -lz -lpthread -lm $W -Wl,--wrap=GBAAudioSampleFIFO -Wl,--wrap=GBAAudioWriteSOUND3CNT_HI -Wl,--wrap=GBAAudioWriteSOUNDBIAS -Wl,--wrap=GBAAudioWriteSOUNDCNT_HI -Wl,--wrap=GBAAudioWriteWaveRAM -Wl,--wrap=GBAIOWrite8 -o build/gbaharness
echo gebaut
