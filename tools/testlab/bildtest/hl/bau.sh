#!/bin/sh
# bau.sh [GBTEST]: builds the two programs of the picture test into hl/build, with the libmgba that tools/gbtest/build.sh has made (GBTEST: that folder, default $GBTEST)
set -e
G=${1:-$GBTEST}; [ -f "$G/build/mgba/libmgba.a" ] || { echo "Es fehlt $G/build/mgba/libmgba.a: erst tools/gbtest/build.sh laufen lassen, GBTEST setzen"; exit 1; }
cd "$(dirname "$0")"; mkdir -p build; B=$G/build; W=""
for n in 10 11 12 13 14 21 22 23 24 30 31 32 33 34 41 42 43 44 50 51 52; do W="$W -Wl,--wrap=GBAudioWriteNR$n"; done
O=""; nm "$B/mgba/libmgba.a" 2>/dev/null | grep -q "[TBDC] gbaharnessEverDriveTilt" || O="-DOHNE_TILT"
cc -O2 -std=gnu11 -I$B/mgba-src/include -I$B/mgba/include -DM_CORE_GB gbref.c $B/mgba/libmgba.a -lz -lpthread -lm $W -Wl,--wrap=GBIOWrite -o build/gbref.neu && mv build/gbref.neu build/gbref
cc -O2 -std=gnu11 -I$B/mgba-src/include -I$B/mgba/include -DM_CORE_GBA $O gbaharness.c $B/mgba/libmgba.a -lz -lpthread -lm $W \
	-Wl,--wrap=GBAIOWrite8,--wrap=GBADMAWriteCNT_HI,--wrap=GBAAudioWriteSOUNDBIAS,--wrap=GBAAudioWriteWaveRAM,--wrap=GBAAudioWriteSOUND3CNT_HI,--wrap=GBAAudioWriteSOUNDCNT_HI,--wrap=GBAAudioSampleFIFO -o build/gbaharness.neu && mv build/gbaharness.neu build/gbaharness
echo "gebaut: hl/build/gbref hl/build/gbaharness"
