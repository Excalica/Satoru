#!/bin/sh
# Builds the eight emulator files of Satoru v1.26 XMas Edition without devkitPro and compares them with the released ones
# (release.sha1). Usage, from the folder with the Makefile: sh tools/toolchain/build_release.sh [output folder]
#
# Needs make, python3 and the ARM compiler of Ubuntu 24.04: gcc-arm-none-eabi 15:13.2.rel1-2, binutils-arm-none-eabi
# 2.42-1ubuntu1+23, libnewlib-arm-none-eabi 4.4.0.20231231-2. Other versions build working files that are not the same.
set -e
root=$(cd "$(dirname "$0")/../.." && pwd)
tools=$root/tools/toolchain
out=${1:-release}
cd "$root"
mkdir -p "$out"
out=$(cd "$out" && pwd)
arm-none-eabi-gcc -mthumb -mthumb-interwork -mcpu=arm7tdmi -O2 -c "$tools/syscalls.c" -o "$out/syscalls.o"
rm -f "$out/libsyscalls.a"
arm-none-eabi-ar rc "$out/libsyscalls.a" "$out/syscalls.o"
libs="$out/libsyscalls.a -Wl,--start-group $out/libsyscalls.a -lc_nano -lgcc -Wl,--end-group"
build() { # variant of the Makefile, name in the release
	echo "building $2"
	make DEVKITARM="$tools" VARIANT="$1" LIBS="$libs" > "$out/$2.log" 2>&1 || { tail -n 20 "$out/$2.log"; exit 1; }
	mv "satoru${1:+_$1}.gba" "$out/$2.gba"
}
build "" satoru_v1.26XMas
build everdrive satoru_v1.26XMas_everdrive
build everdrive_tilt satoru_v1.26XMas_everdrive_pro_tilt_experimental
build ezo satoru_v1.26XMas_ezo
build ezode satoru_v1.26XMas_ezode
build superchis satoru_v1.26XMas_superchis
build rumble satoru_v1.26XMas_rumble
build batteryless_carts satoru_v1.26XMas_batteryless_carts
rm -f "$out/syscalls.o" "$out/libsyscalls.a"
cd "$out"
sha1sum -c "$tools/release.sha1"
