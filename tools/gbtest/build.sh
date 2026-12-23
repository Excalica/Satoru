#!/bin/sh
# Originally from MiGoomba by Michele Primavera (https://github.com/michyprima/migoomba).
# Build a minimal static libmgba (mGBA 0.10.3, GBA and GB cores, no frontends) and the
# gbaharness (Satoru under test) and gbref (reference GB renderer) tools into ./build. Needs git, cmake and a C compiler.
set -e
cd "$(dirname "$0")"
MGBA_VERSION=0.10.3

mkdir -p build
if [ ! -d build/mgba-src ]; then
	git clone --depth 1 --branch "$MGBA_VERSION" https://github.com/mgba-emu/mgba.git build/mgba-src
fi
# The EverDrive GBA Pro's tilt sensor (gbaharness "tilt"), once
grep -q gbaharnessEverDriveTilt build/mgba-src/src/gba/memory.c ||
	git -C build/mgba-src apply "$PWD/mgba_everdrive_tilt.diff"

# CMAKE_POLICY_VERSION_MINIMUM: mGBA 0.10.3 declares a CMake minimum that CMake 4 no longer accepts.
# BUILD_LTO off: it takes the functions audiolog.h goes between into their callers
cmake -S build/mgba-src -B build/mgba -DCMAKE_POLICY_VERSION_MINIMUM=3.5 -DCMAKE_BUILD_TYPE=Release -DBUILD_LTO=OFF \
	-DBUILD_QT=OFF -DBUILD_SDL=OFF -DBUILD_SHARED=OFF -DBUILD_STATIC=ON -DBUILD_GL=OFF -DBUILD_GLES2=OFF \
	-DBUILD_GLES3=OFF -DUSE_FFMPEG=OFF -DUSE_PNG=OFF -DUSE_ZLIB=OFF -DUSE_LIBZIP=OFF -DUSE_MINIZIP=OFF \
	-DUSE_SQLITE3=OFF -DUSE_ELF=OFF -DUSE_LUA=OFF -DUSE_EPOXY=OFF -DUSE_DISCORD_RPC=OFF -DUSE_EDITLINE=OFF \
	-DUSE_LZMA=OFF -DM_CORE_GB=ON -DUSE_DEBUGGERS=ON -DUSE_GDB_STUB=OFF -DENABLE_SCRIPTING=OFF
cmake --build build/mgba -j

EXTRA=""
[ "$(uname)" = Darwin ] && EXTRA="-framework CoreFoundation"
# audiolog.h: mGBA's sound register writes go through the tools
AUDIO_WRAP=""
for n in 10 11 12 13 14 21 22 23 24 30 31 32 33 34 41 42 43 44 50 51 52; do AUDIO_WRAP="$AUDIO_WRAP -Wl,--wrap=GBAudioWriteNR$n"; done
cc -O2 -std=gnu11 -Ibuild/mgba-src/include -Ibuild/mgba/include -DM_CORE_GBA gbaharness.c \
	build/mgba/libmgba.a -lz -lpthread -lm $EXTRA $AUDIO_WRAP \
	-Wl,--wrap=GBAIOWrite8,--wrap=GBAAudioWriteSOUNDBIAS,--wrap=GBAAudioWriteWaveRAM,--wrap=GBAAudioWriteSOUND3CNT_HI,--wrap=GBAAudioWriteSOUNDCNT_HI,--wrap=GBAAudioSampleFIFO -o build/gbaharness
cc -O2 -std=gnu11 -Ibuild/mgba-src/include -Ibuild/mgba/include -DM_CORE_GB gbref.c \
	build/mgba/libmgba.a -lz -lpthread -lm $EXTRA $AUDIO_WRAP -Wl,--wrap=GBIOWrite -o build/gbref
cc -O2 -std=gnu11 -Ibuild/mgba-src/include -Ibuild/mgba/include -DM_CORE_GB apurender.c \
	build/mgba/libmgba.a -lz -lpthread -lm $EXTRA -o build/apurender
echo "built build/gbaharness build/gbref build/apurender"
