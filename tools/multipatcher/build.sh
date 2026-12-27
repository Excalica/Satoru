#!/bin/sh
# Builds Satoru-Multi-Patcher for every system and packs it the way a release offers it.
#
#     ./build.sh OUTDIR        e.g. ./build.sh out
#
# The version is the program's own (var version in main.go), not the emulator's.
# OUTDIR gets satoru-multi-patcher_VERSION_windows.zip (the .exe with its icon and version details),
# _linux_x64/_linux_arm64/_macos_intel/_macos_arm.tar.gz (tar keeps the executable bit) and
# satoru-multi-patcher.exe itself, unpacked, for a signing step to work on before it is packed.
# Needs Go, zip and x86_64-w64-mingw32-windres (Debian/Ubuntu: binutils-mingw-w64-x86-64).
set -eu
mkdir -p "${1:?usage: build.sh OUTDIR}"
out=$(cd "$1" && pwd)
cd "$(dirname "$0")"
ver=$(sed -n 's/^var version = "\(.*\)"$/\1/p' main.go)
[ -n "$ver" ] || { echo "no version in main.go" >&2; exit 1; }

# The four numbers Windows keeps beside the text: 1.0 -> 1,0,0,0, 1.2.3 -> 1,2,3,0, 2.0a -> 2,0,1,0; anything else -> 0,0,0,0.
letter=$(printf '%s' "$ver" | sed -n 's/^[0-9]\{1,\}\.[0-9]\{1,\}\([a-z]\)$/\1/p')
num=$(printf '%s' "${ver%[a-z]}${letter:+.$(($(printf '%d' "'$letter") - 96))}" | sed -n 's/^\([0-9]\{1,\}\)\.\([0-9]\{1,\}\)$/\1,\2,0,0/p; s/^\([0-9]\{1,\}\)\.\([0-9]\{1,\}\)\.\([0-9]\{1,\}\)$/\1,\2,\3,0/p')
num=${num:-0,0,0,0}

go vet ./...
go test ./...

# Icon and version details: a .syso named for windows/amd64 is linked into that build only.
tmp=$(mktemp -d)
trap 'rm -rf "$tmp" rsrc_windows_amd64.syso' EXIT
cat > "$tmp/res.rc" <<RC
1 ICON "$(pwd)/satoru.ico"
1 VERSIONINFO
FILEVERSION $num
PRODUCTVERSION $num
FILEOS 0x40004
FILETYPE 1
BEGIN
  BLOCK "StringFileInfo"
  BEGIN
    BLOCK "040904B0"
    BEGIN
      VALUE "CompanyName", "Excalica"
      VALUE "FileDescription", "Satoru-Multi-Patcher"
      VALUE "FileVersion", "$ver"
      VALUE "InternalName", "satoru-multi-patcher"
      VALUE "OriginalFilename", "satoru-multi-patcher.exe"
      VALUE "ProductName", "Satoru-Multi-Patcher"
      VALUE "ProductVersion", "$ver"
    END
  END
  BLOCK "VarFileInfo"
  BEGIN
    VALUE "Translation", 0x409, 1200
  END
END
RC
# Nothing in the file needs the C preprocessor, and windres would want a mingw gcc for it.
x86_64-w64-mingw32-windres --preprocessor=cat -O coff -o rsrc_windows_amd64.syso "$tmp/res.rc"

flags="-s -w"
export GOFLAGS=-buildvcs=false	# no commit or date in the program: the same source gives the same file, also from a clone
GOOS=windows GOARCH=amd64 go build -trimpath -ldflags "-H windowsgui $flags" -o "$out/satoru-multi-patcher.exe" .
(cd "$out" && rm -f "satoru-multi-patcher_${ver}_windows.zip" && zip -q -X "satoru-multi-patcher_${ver}_windows.zip" satoru-multi-patcher.exe)

for t in linux/amd64/linux_x64 linux/arm64/linux_arm64 darwin/amd64/macos_intel darwin/arm64/macos_arm; do
	os=${t%%/*} rest=${t#*/}
	arch=${rest%%/*} name=${rest#*/}
	CGO_ENABLED=0 GOOS=$os GOARCH=$arch go build -trimpath -ldflags "$flags" -o "$tmp/satoru-multi-patcher" .
	tar -C "$tmp" -czf "$out/satoru-multi-patcher_${ver}_${name}.tar.gz" satoru-multi-patcher
done
ls -l "$out"
