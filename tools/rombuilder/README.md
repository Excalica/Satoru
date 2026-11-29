# ROM builder

Makes a playable GBA ROM: a Satoru build followed by one or more Game Boy ROMs, each padded or cut to
the size its header declares, as `make game.gbc` does (see "Making a playable ROM" in the main README).
For people who would rather not type `copy /b satoru.gba + game.gbc game.gba`.

## satoru-rom-builder.exe (Windows)

A double click opens a window with the three steps, each explained in the window itself: the Satoru
file, the game (several: Satoru then shows a selection menu; the list can be reordered), and where
the finished ROM is saved (by default next to the game, under its name). "Create ROM" writes it. The
buttons open the usual file dialogs; files can also be dropped on the window or on the .exe, and are
told apart by their headers.

    satoru-rom-builder.exe [satoru.gba] [game.gbc ...]            the window, with these filled in
    satoru-rom-builder.exe satoru.gba game.gbc [more.gb ...] -o out.gba      no window

It refuses a file that is not a Satoru build (no SATORU in the GBA header) or not a Game Boy ROM
(no header logo), removes a copier's 512-byte header, and stops at 32 MB. Texts in English or
German, by the system's language. One file, nothing to install; Windows 10 or later, 64-bit.

Build (Go 1.21 or later, on any system):

    GOOS=windows GOARCH=amd64 go build -trimpath -ldflags "-H windowsgui -s -w" -o satoru-rom-builder.exe .
    go test ./...

`go build` on Linux or macOS gives the same program without a window (arguments only).

`./build.sh VERSION OUTDIR` builds what a release offers: the .exe with its icon (`satoru.ico`, drawn
by `make_icon.py`) and version details in the file's properties, zipped, and the programs for Linux
(x64, arm64) and macOS (Intel, Apple silicon) as .tar.gz. It also needs `zip` and
`x86_64-w64-mingw32-windres` (Debian/Ubuntu: `binutils-mingw-w64-x86-64`). The `rombuilder` job in
`.github/workflows/build.yml` runs it on every push and adds the files to the release on a tag.

The .exe is not signed: on the first start Windows shows "Windows protected your PC" with an unknown
publisher ("More info", "Run anyway"). The workflow marks where a signing step belongs.

Tested: the joining (`go test`, and against `make`'s output byte for byte through the argument
form on Linux). The window and the dialogs are plain Win32 calls (ui_windows.go); they compile, and
the structures passed have the sizes the API wants. They can only be tried on Windows. Of build.sh:
the icon and the version details are in the .exe's resource directory, and the Linux program runs.
The workflow job and the macOS programs have not run anywhere yet.

## satoru-rom-builder.html (any system)

The same in a browser page: open it with a double click, choose the files, and the browser saves
the result. It runs offline and uploads nothing.
