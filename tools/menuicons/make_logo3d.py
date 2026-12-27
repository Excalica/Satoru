#!/usr/bin/env python3
"""Draws the 3D Satoru logo of the icon menu (ui.c logo3d) and writes it as GBA sprite data.

    python3 tools/menuicons/make_logo3d.py [--preview out.png]

It is not in the ROM any more (the pictures are titles.bin and xmas.bin now), but make_designs.py still reads the files.

The logo's 3x5 blocks (docs/satoru_logo.png: light blue above, dark blue below) as cubes seen
a little from above and the right, with their reflection on the floor below. 64x128 pixels,
one 16-colour palette (colour 0 transparent). Written to src/:
  logo3d.bin      two 64x64 sprites, the upper half then the lower (4bpp, 1D mapping)
  logo3dpal.bin   the palette, 16 colours
Needs Pillow. Drawn here, from the logo's shape and colours."""
import os, struct, sys
from PIL import Image, ImageDraw

W, H = 64, 128
LIGHT, DARK = (24, 165, 231), (0, 82, 239)          # the logo's two blues
LOGO = ["LLL", "L..", "LLL", "..D", "DDD"]
B, GAP, DX, DY = 13, 3, 6, -6                       # block size, gap, depth offset

def shade(c, f): return tuple(max(0, min(255, int(v * f))) for v in c)
def mix(c, d, t): return tuple(int(a + (b - a) * t) for a, b in zip(c, d))

def draw():
    im = Image.new("RGB", (W, H), (0, 0, 0)); d = ImageDraw.Draw(im)
    x0, y0 = (W - (3 * B + 2 * GAP + DX)) // 2, 10
    blocks = [(r, c, LIGHT if LOGO[r][c] == "L" else DARK) for r in range(5) for c in range(3) if LOGO[r][c] != "."]
    for r, c, base in reversed(blocks):             # the faces behind the fronts first (all the
        x, y = x0 + c * (B + GAP), y0 + r * (B + GAP)   # fronts are in one plane), from below
        d.polygon([(x, y), (x + B, y), (x + B + DX, y + DY), (x + DX, y + DY)], fill=mix(base, (255, 255, 255), 0.45))
        d.polygon([(x + B, y), (x + B + DX, y + DY), (x + B + DX, y + B + DY), (x + B, y + B)], fill=shade(base, 0.55))
    for r, c, base in blocks:
        x, y = x0 + c * (B + GAP), y0 + r * (B + GAP)
        d.rectangle((x, y, x + B, y + B), fill=base)
        d.line([(x, y + B), (x, y), (x + B, y)], fill=mix(base, (255, 255, 255), 0.25))
        d.line([(x + 1, y + B), (x + B, y + B), (x + B, y + 1)], fill=shade(base, 0.8))
        d.point((x + 2, y + 2), fill=(255, 255, 255))
    bottom = y0 + 5 * (B + GAP) - GAP + 1           # the floor: the reflection, fading out
    px = im.load()
    for i in range(H - bottom - 2):
        f = 0.38 * (1 - i / 26)
        if f <= 0:
            break
        for x in range(W):
            s = px[x, bottom - 1 - i]
            if s != (0, 0, 0) and (i < 8 or (x + i) % 2 == 0):
                px[x, bottom + 2 + i] = shade(s, f)
    return im

def to_indexed(im):
    """15 colours for the pixels that are not black; black is colour 0 (transparent)"""
    px = im.load()
    colours = [px[x, y] for y in range(H) for x in range(W) if px[x, y] != (0, 0, 0)]
    q = Image.new("RGB", (len(colours), 1)); q.putdata(colours)
    q = q.quantize(colors=15, method=Image.Quantize.MEDIANCUT)
    pal = q.getpalette()[:45]
    out = Image.new("P", (W, H), 0); o = out.load(); qp = q.load(); n = 0
    for y in range(H):
        for x in range(W):
            if px[x, y] != (0, 0, 0):
                o[x, y] = qp[n, 0] + 1; n += 1
    return out, [(0, 0, 0)] + [tuple(pal[3 * i:3 * i + 3]) for i in range(15)]

def cells(im):
    px = im.load(); out = bytearray()
    for half in range(2):
        for ty in range(8):
            for tx in range(8):
                for y in range(8):
                    for x in range(0, 8, 2):
                        X, Y = tx * 8 + x, half * 64 + ty * 8 + y
                        out.append(px[X, Y] | px[X + 1, Y] << 4)
    return bytes(out)

def rgb15(c): return (c[0] >> 3) | (c[1] >> 3) << 5 | (c[2] >> 3) << 10

def main():
    src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "src")
    im, pal = to_indexed(draw())
    open(os.path.join(src, "logo3d.bin"), "wb").write(cells(im))
    open(os.path.join(src, "logo3dpal.bin"), "wb").write(struct.pack("<16H", *[rgb15(c) for c in pal]))
    if "--preview" in sys.argv:
        im.putpalette([v for c in pal for v in c])
        p = im.convert("RGB").resize((W * 4, H * 4), Image.NEAREST)
        p.save(sys.argv[sys.argv.index("--preview") + 1])

if __name__ == "__main__":
    main()
