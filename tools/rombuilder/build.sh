#!/bin/sh
# Builds the ROM builder for every system and packs it the way a release offers it.
#
#     ./build.sh VERSION OUTDIR        e.g. ./build.sh v0.33.0 out
#
# OUTDIR gets satoru-rom-builder_VERSION_windows.zip (the .exe with its icon and version details),
# _linux_x64/_linux_arm64/_macos_intel/_macos_arm.tar.gz (tar keeps the executable bit) and
# satoru-rom-builder.exe itself, unpacked, for a signing step to work on before it is packed.
# Needs Go, zip and x86_64-w64-mingw32-windres (Debian/Ubuntu: binutils-mingw-w64-x86-64).
set -eu
ver=${1:?usage: build.sh VERSION OUTDIR}
mkdir -p "${2:?usage: build.sh VERSION OUTDIR}"
out=$(cd "$2" && pwd)
cd "$(dirname "$0")"

# The four numbers Windows keeps beside the text: v0.33.0 -> 0,33,0,0; anything else (a commit) -> 0,0,0,0.
num=$(printf '%s' "$ver" | sed -n 's/^v\{0,1\}\([0-9]\{1,\}\)\.\([0-9]\{1,\}\)\.\([0-9]\{1,\}\)$/\1,\2,\3,0/p')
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
      VALUE "FileDescription", "Satoru ROM Builder"
      VALUE "FileVersion", "$ver"
      VALUE "InternalName", "satoru-rom-builder"
      VALUE "OriginalFilename", "satoru-rom-builder.exe"
      VALUE "ProductName", "Satoru"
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

flags="-s -w -X main.version=$ver"
GOOS=windows GOARCH=amd64 go build -trimpath -ldflags "-H windowsgui $flags" -o "$out/satoru-rom-builder.exe" .
(cd "$out" && rm -f "satoru-rom-builder_${ver}_windows.zip" && zip -q -X "satoru-rom-builder_${ver}_windows.zip" satoru-rom-builder.exe)

for t in linux/amd64/linux_x64 linux/arm64/linux_arm64 darwin/amd64/macos_intel darwin/arm64/macos_arm; do
	os=${t%%/*} rest=${t#*/}
	arch=${rest%%/*} name=${rest#*/}
	CGO_ENABLED=0 GOOS=$os GOARCH=$arch go build -trimpath -ldflags "$flags" -o "$tmp/satoru-rom-builder" .
	tar -C "$tmp" -czf "$out/satoru-rom-builder_${ver}_${name}.tar.gz" satoru-rom-builder
done
ls -l "$out"
