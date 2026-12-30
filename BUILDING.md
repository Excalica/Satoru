# Building Satoru v2.0a

This repository holds the complete source code of Satoru v2.0a: the emulator (`src/`, `Makefile`), the
Satoru-Multi-Patcher (`tools/multipatcher/`) and the test tools (`tools/gbtest/`). It contains no games.

## Emulator: the released files, byte for byte

Needs `make`, `python3` and the ARM compiler of Ubuntu 24.04, no devkitPro:

    sudo apt install make python3 gcc-arm-none-eabi libnewlib-arm-none-eabi
    sh tools/toolchain/build_release.sh out

This builds the ten files of the release into `out` and compares them with the released ones (`release.sha1`).
The release was built with these package versions: `gcc-arm-none-eabi` 15:13.2.rel1-2, `binutils-arm-none-eabi`
2.42-1ubuntu1+23, `libnewlib-arm-none-eabi` 4.4.0.20231231-2. Other versions build working files that differ.

`tools/toolchain` holds what devkitPro would provide otherwise: the make rules (`gba_rules`), `bin2s`, `gbafix`, and the
system calls that newlib asks for (`syscalls.c`). Nothing of devkitPro or libgba is linked into the files.

## Emulator: with devkitPro

Install devkitPro with the GBA tools (devkitARM and libgba), then run `make`. `VARIANT` selects the flash cart:

| Command | Output | File in the release |
|---|---|---|
| `make` | `satoru.gba` | `satoru_v2.0a.gba` |
| `make VARIANT=everdrive` | `satoru_everdrive.gba` | `satoru_v2.0a_everdrive.gba` |
| `make VARIANT=everdrive_tilt` | `satoru_everdrive_tilt.gba` | `satoru_v2.0a_everdrive_pro_tilt_experimental.gba` |
| `make VARIANT=ezo` | `satoru_ezo.gba` | `satoru_v2.0a_ezo.gba` |
| `make VARIANT=ezode` | `satoru_ezode.gba` | `satoru_v2.0a_ezode.gba` |
| `make VARIANT=ezo_plugin` | `satoru_ezo_plugin.gba` | `satoru_v2.0a_ezo_plugin.gba` |
| `make VARIANT=ezode_plugin` | `satoru_ezode_plugin.gba` | `satoru_v2.0a_ezode_plugin.gba` |
| `make VARIANT=superchis` | `satoru_superchis.gba` | `satoru_v2.0a_superchis.gba` |
| `make VARIANT=rumble` | `satoru_rumble.gba` | `satoru_v2.0a_rumble.gba` |
| `make VARIANT=batteryless_carts` | `satoru_batteryless_carts.gba` | `satoru_v2.0a_batteryless_carts.gba` |

devkitPro has another compiler version, so these files are not the same as the released ones. The translator of the
Multi-Patcher accepts only the released files.

## Satoru-Multi-Patcher

Needs Go 1.21 or newer (the release was built with Go 1.24.7, which gives the same Windows program byte for byte):

    cd tools/multipatcher
    sh build.sh ../../out

This runs the tests and writes the Windows program and the archives for Linux and macOS. `tr_data.bin` holds what the
translator knows about each game (places in the ROM, checksums, measured speeds), no game code.

## License

See `LICENSE`, `PERMISSIONS.md` and `CREDITS.md`.
