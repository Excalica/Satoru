# ROM builder

Makes a playable GBA ROM: a Satoru build followed by one or more Game Boy ROMs, each padded or cut to
the size its header declares, as `make game.gbc` does (see "Making a playable ROM" in the main README).
For people who would rather not type `copy /b satoru.gba + game.gbc game.gba`.

## satoru-rom-builder.exe (Windows)

A double click asks, in the usual file dialogs, for the Satoru file, the game (several: Satoru then
shows a selection menu) and where to save the result. Files can also be dropped on the .exe, or
given as arguments: the Satoru build and the games are told apart by their headers, and the result
goes next to the first game (`-o name.gba` names it).

    satoru-rom-builder.exe
    satoru-rom-builder.exe satoru.gba game.gbc [more.gb ...] [-o out.gba]

It refuses a file that is not a Satoru build (no SATORU in the GBA header) or not a Game Boy ROM
(no header logo), removes a copier's 512-byte header, and stops at 32 MB. Messages in English or
German, by the system's language. One file, nothing to install; Windows 10 or later, 64-bit.

Build (Go 1.21 or later, on any system):

    GOOS=windows GOARCH=amd64 go build -trimpath -ldflags "-H windowsgui -s -w" -o satoru-rom-builder.exe .
    go test ./...

`go build` on Linux or macOS gives the same program without dialogs (arguments only).

Tested: the joining (`go test`, and against `make`'s output byte for byte through the argument
form on Linux). The Windows dialogs are written against the Win32 API and compile, with
OPENFILENAMEW at its 152 bytes; they have not been run on Windows by the author of this file.

## satoru-rom-builder.html (any system)

The same in a browser page: open it with a double click, choose the files, and the browser saves
the result. It runs offline and uploads nothing.
