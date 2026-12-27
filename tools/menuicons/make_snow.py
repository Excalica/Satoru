#!/usr/bin/env python3
"""The snow on the tiles of Satoru's icon menu, for the Christmas design (ui.c icon_pictures).

    python3 tools/menuicons/make_snow.py         (after make_icons.py)

Puts behind the 18 tiles in src/menuicons.bin, for each, the 12 cells of its upper 16 lines with snow
on its upper edge, 384 bytes: 8 cells of its 32x32 sprite, 4 of the 16x32 one right of it. Ready in the
ROM, as drawing it when a page of tiles shows took longer than a frame.

What goes into the ROM is src/snowicons.bin: the tiles with their snow, each packed (LZ77), behind 18 offsets."""
import os

TILES, TILE = 18, 1152
DEEP = "334455666666554433333344555554443334456677776655"     # how far down it hangs
name = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "src", "menuicons.bin")

def cell(x, y):                                                # the cell of the tile with that pixel (y < 32)
    return (y >> 3) * 4 + (x >> 3) if x < 32 else 16 + (y >> 3) * 2 + ((x - 32) >> 3)

def get(t, x, y):
    return t[cell(x, y) * 32 + (y & 7) * 4 + ((x & 7) >> 1)] >> (x & 1) * 4 & 15

def put(t, x, y, c):
    i, s = cell(x, y) * 32 + (y & 7) * 4 + ((x & 7) >> 1), (x & 1) * 4
    t[i] = t[i] & ~(15 << s) & 255 | c << s

icons = open(name, "rb").read()[:TILES * TILE]
assert len(icons) == TILES * TILE
out = bytearray(icons)
for k in range(TILES):
    t = bytearray(icons[k * TILE:(k + 1) * TILE])
    for x in range(48):
        y = next((y for y in range(12) if get(t, x, y)), 12)   # the tile's upper edge
        n = int(DEEP[(x + k * 11) % 48])
        while n > 0 and y < 12:
            put(t, x, y, 15 if n > 1 else 1)                   # its lower edge a little darker
            n, y = n - 1, y + 1
    out += t[:256] + t[16 * 32:16 * 32 + 128]
open(name, "wb").write(out)

pack = {}
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "titles", "tpack.py")).read().split("BLOCKS=")[0], pack)
table, packed = b"", b""
for k in range(TILES):
    t, s = bytearray(out[k * TILE:(k + 1) * TILE]), out[TILES * TILE + k * 384:TILES * TILE + (k + 1) * 384]
    t[:256], t[16 * 32:16 * 32 + 128] = s[:256], s[256:]
    z = pack["lz77"](bytes(t))
    assert pack["unlz"](z) == bytes(t) and len(z) % 4 == 0
    table += (4 * TILES + len(packed)).to_bytes(4, "little")
    packed += z
open(os.path.join(os.path.dirname(name), "snowicons.bin"), "wb").write(table + packed)
print(TILES, "tiles,", len(out), "bytes, packed", len(table + packed))
