#!/usr/bin/env python3
"""Draws the Christmas design's picture (ui.c greeting_run) and writes it as GBA sprite data.

    python3 tools/menuicons/make_xmas.py FONT.ttf [--preview out.png]

FONT.ttf: Mountains of Christmas, bold (Tart Workshop, Apache License 2.0; npm @fontsource/mountains-of-christmas).
Written to src/, 4bpp, 1D mapping, colour 0 transparent, colour 1 white in both palettes (the snow flakes' colour), packed (LZ77):
  xmas.bin      the lettering, 224x48: 3 x 64x32, 32x32, 7 x 32x16; the tree 64x64; the snowman 32x32; presents 2 x 32x16
  xmaspal.bin   two palettes: the lettering's, and the tree's with the lights in 10-13 (ui.c lets them blink)
Needs Pillow and numpy."""
import os, struct, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

Q = 8                                               # drawn 8 times as large

def lettering(font):
    W, H = 224, 48
    f = ImageFont.truetype(font, 44 * Q)
    text = "Merry Christmas"
    m = Image.new("L", (W * Q * 2, H * Q * 2), 0); d = ImageDraw.Draw(m)
    d.text((40 * Q, 10 * Q), text, font=f, fill=255)
    m = m.crop(m.getbbox())
    m = m.resize(((W - 6) * Q, (H - 9) * Q), Image.LANCZOS)
    face = Image.new("L", (W * Q, H * Q), 0); face.paste(m, (3 * Q, 5 * Q))
    a = np.asarray(face, float) / 255
    small = np.asarray(face.resize((W, H), Image.BOX), float) / 255
    ink = small > 0.42                              # hard edges: 1 bit of cover, as the font's
    im = np.zeros((H, W, 3)); im[:] = (0, 0, 0)
    out = np.zeros((H, W), bool)
    for dy in (-1, 0, 1):                           # an outline in dark red
        for dx in (-1, 0, 1):
            out |= np.roll(np.roll(ink, dy, 0), dx, 1)
    out |= np.roll(np.roll(ink, 2, 0), 1, 1)        # and a shadow
    im[out] = (150, 16, 24)
    for y in range(H):
        t = min(1, max(0, (y - 6) / 36))
        c = np.array((255, 236, 130)) * (1 - t) + np.array((244, 142, 20)) * t
        im[y][ink[y]] = c
    lit = ink & ~np.roll(ink, 1, 0)                 # the upper edges light, or with snow on them
    im[lit] = (255, 250, 214)
    mask = out | ink
    deep = "2233322112233443322112333221122"
    for x in range(W):                              # snow lies on the letters
        ys = np.nonzero(ink[:, x])[0]
        if len(ys) and ys[0] < 22:
            n = int(deep[x % len(deep)])
            for y in range(ys[0] - 1, min(H, ys[0] - 1 + n)):
                im[y, x] = (255, 255, 255); mask[y, x] = True
    return im, mask

def tree():
    W = H = 64; s = Q
    im = Image.new("RGB", (W * s, H * s), (0, 0, 0)); d = ImageDraw.Draw(im)
    P = lambda *v: [(x * s, y * s) for x, y in v]
    d.rectangle([28 * s, 54 * s, 36 * s, 62 * s], fill=(120, 72, 32)); d.rectangle([28 * s, 54 * s, 31 * s, 62 * s], fill=(120, 72, 32))
    layers = [(31, 57, 28), (21, 46, 23), (11, 34, 17), (3, 21, 11)]
    for top, bottom, half in layers:
        pts = [(32, top)]
        n = 6
        for i in range(n + 1):                      # a wavy lower edge
            x = 32 + half - 2 * half * i / n
            pts.append((x, bottom + (2.5 if i % 2 else 0)))
        d.polygon(P(*pts), fill=(16, 110, 48))
        d.polygon(P((32, top), (32 - half, bottom), (32 - half * 0.25, bottom + 1.5)), fill=(34, 150, 66))
        d.polygon(P((32, top + 4), (32 + half, bottom), (32 + half * 0.5, bottom + 2)), fill=(8, 78, 40))
        for i in range(n):                          # snow on the tips
            x = 32 + half - 2 * half * i / n
            d.ellipse([(x - 3) * s, (bottom - 2.2) * s, (x + 1.6) * s, (bottom + 0.6) * s], fill=(255, 255, 255) if i % 2 == 0 else (190, 214, 240))
    a = np.asarray(im.resize((W, H), Image.BOX), float)
    mask = np.asarray(im.convert("L").resize((W, H), Image.BOX), float) > 14
    return a, mask

def star(d, cx, cy, r, s, fill):
    import math
    pts = []
    for i in range(10):
        q = r if i % 2 == 0 else r * 0.45
        pts.append(((cx + q * math.sin(i * math.pi / 5)) * s, (cy - q * math.cos(i * math.pi / 5)) * s))
    d.polygon(pts, fill=fill)

def snowman():
    s = Q; W = H = 32
    im = Image.new("RGB", (W * s, H * s), (0, 0, 0)); d = ImageDraw.Draw(im)
    E = lambda x, y, r, c: d.ellipse([(x - r) * s, (y - r) * s, (x + r) * s, (y + r) * s], fill=c)
    E(16, 23, 8.5, (190, 214, 240)); E(15.2, 22.2, 7.8, (255, 255, 255))
    E(16, 11.5, 5.6, (190, 214, 240)); E(15.5, 11, 5, (255, 255, 255))
    d.rectangle([10 * s, 5.6 * s, 22 * s, 7 * s], fill=(60, 60, 92)); d.rectangle([12 * s, 0.6 * s, 20 * s, 6 * s], fill=(60, 60, 92))
    d.rectangle([12 * s, 4 * s, 20 * s, 5.6 * s], fill=(214, 34, 40))
    d.line([(8 * s, 19 * s), (2 * s, 13 * s)], fill=(120, 72, 32), width=int(1.3 * s)); d.line([(24 * s, 19 * s), (30 * s, 13 * s)], fill=(120, 72, 32), width=int(1.3 * s))
    d.rectangle([11 * s, 15 * s, 21 * s, 17 * s], fill=(214, 34, 40)); d.rectangle([18.5 * s, 16 * s, 20.7 * s, 22 * s], fill=(214, 34, 40))
    a = np.asarray(im.resize((W, H), Image.BOX), float); mask = np.asarray(im.convert("L").resize((W, H), Image.BOX), float) > 26
    for x, y in ((13, 10), (17, 10), (15, 20), (15, 23), (15, 26)):
        a[y, x] = (60, 60, 92)
    a[12, 15] = a[12, 16] = a[12, 17] = (250, 184, 48)
    return a, mask

def presents():
    s = Q; W, H = 64, 16
    im = Image.new("RGB", (W * s, H * s), (0, 0, 0)); d = ImageDraw.Draw(im)
    def box(x, y, w, h, c, dark, r):
        d.rectangle([x * s, y * s, (x + w) * s, (y + h) * s], fill=c); d.rectangle([(x + w * 0.72) * s, y * s, (x + w) * s, (y + h) * s], fill=dark)
        d.rectangle([(x + w / 2 - 1) * s, y * s, (x + w / 2 + 1) * s, (y + h) * s], fill=r); d.rectangle([x * s, (y + h * 0.4) * s, (x + w) * s, (y + h * 0.4 + 1.6) * s], fill=r)
        d.ellipse([(x + w / 2 - 4) * s, (y - 3) * s, (x + w / 2) * s, y * s], fill=r); d.ellipse([(x + w / 2) * s, (y - 3) * s, (x + w / 2 + 4) * s, y * s], fill=r)
    box(3, 5, 13, 11, (214, 34, 40), (150, 16, 24), (250, 184, 48)); box(18, 8, 11, 8, (44, 104, 214), (60, 60, 92), (255, 255, 255))
    box(35, 7, 11, 9, (34, 150, 66), (16, 110, 48), (214, 34, 40)); box(48, 4, 12, 12, (250, 184, 48), (250, 184, 48), (214, 34, 40))
    return np.asarray(im.resize((W, H), Image.BOX), float), np.asarray(im.convert("L").resize((W, H), Image.BOX), float) > 18

FIXED = [(255, 255, 255)]                           # colour 1
TREE = FIXED + [(190, 214, 240), (8, 78, 40), (16, 110, 48), (34, 150, 66), (214, 34, 40), (150, 16, 24), (250, 184, 48),
                (60, 60, 92)]                       # colours 1-9 of the tree's palette, 14 and 15:
TREE2 = [(120, 72, 32), (44, 104, 214)]
LIGHTS = [(255, 60, 60), (255, 226, 64), (80, 170, 255), (255, 120, 230)]   # colours 10-13

def quantize(parts, n, fixed):
    """indices of the parts' pixels, and a palette of 16: 0 transparent, 1.. fixed, then n colours made for the pictures"""
    px = np.concatenate([a[m] for a, m in parts])
    q = Image.new("RGB", (len(px), 1)); q.putdata([tuple(int(v) for v in p) for p in px])
    pal = np.array(q.quantize(colors=n, method=Image.Quantize.MEDIANCUT, kmeans=3).getpalette()[:3 * n], float).reshape(-1, 3)
    full = np.concatenate([np.array(fixed, float), pal])
    res = []
    for a, m in parts:
        d = ((a[:, :, None, :] - full[None, None]) ** 2 * (0.3, 0.59, 0.11)).sum(-1)
        i = d.argmin(-1) + 1
        i[~m] = 0
        res.append(i.astype(int))
    return res, [(0, 0, 0)] + [tuple(int(v) for v in c) for c in full]

def nearest(a, m, pal, without):
    c = np.array(pal, float); c[list(without)] = 9999
    i = ((a[:, :, None, :] - c[None, None]) ** 2 * (0.3, 0.59, 0.11)).sum(-1).argmin(-1)
    i[~m] = 0
    return i.astype(int)

def cells(i, x, y, w, h):                           # one sprite's 8x8 cells
    b = bytearray()
    for cy in range(y, y + h, 8):
        for cx in range(x, x + w, 8):
            for r in range(8):
                for c in range(0, 8, 2):
                    b.append(int(i[cy + r, cx + c]) | int(i[cy + r, cx + c + 1]) << 4)
    return bytes(b)

def main():
    font = sys.argv[1]
    (word,), pal1 = quantize([lettering(font)], 14, FIXED)
    t, tm = tree(); s, sm = snowman(); p, pm = presents()
    pal2 = [(0, 0, 0)] + TREE + LIGHTS + TREE2
    ti, si, pi = (nearest(a, m, pal2, (0, 10, 11, 12, 13)) for a, m in ((t, tm), (s, sm), (p, pm)))
    lamps = [(32, 27, 0), (25, 18, 1), (38, 19, 2), (20, 31, 3), (42, 32, 1), (29, 38, 2), (14, 43, 0), (36, 44, 3), (50, 44, 0), (22, 50, 2), (43, 53, 1), (10, 54, 3), (54, 55, 2), (30, 55, 0)]
    for x, y, c in lamps:                           # 3x3 without corners, white in the middle
        for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            ti[y + dy, x + dx] = 10 + c
        ti[y - 1, x] = 1
    st = Image.new("L", (64 * Q, 64 * Q), 0); star(ImageDraw.Draw(st), 32, 5, 5.6, Q, 255)
    sm2 = np.asarray(st.resize((64, 64), Image.BOX)) > 110
    ti[sm2] = 8
    ti[4, 32] = ti[5, 32] = ti[5, 31] = 1
    data = b"".join(cells(word, x, 0, 64, 32) for x in (0, 64, 128)) + cells(word, 192, 0, 32, 32)
    data += b"".join(cells(word, x, 32, 32, 16) for x in range(0, 224, 32))
    data += cells(ti, 0, 0, 64, 64) + cells(si, 0, 0, 32, 32) + cells(pi, 0, 0, 32, 16) + cells(pi, 32, 0, 32, 16)
    c15 = lambda c: (c[0] >> 3) | (c[1] >> 3) << 5 | (c[2] >> 3) << 10
    src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "src")
    pack = {}
    exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "titles", "tpack.py")).read().split("BLOCKS=")[0], pack)
    open(os.path.join(src, "xmas.bin"), "wb").write(pack["lz77"](bytes(data)))
    open(os.path.join(src, "xmaspal.bin"), "wb").write(b"".join(struct.pack("<H", c15(c)) for c in pal1 + pal2))
    print("xmas.bin", len(data), "Bytes,", len(data) // 32, "cells; colours", len(pal1), len(pal2))
    if "--preview" in sys.argv:
        im = np.zeros((160, 240, 3), np.uint8)
        def put(i, pal, x, y):
            pa = np.array(pal, np.uint8); h, w = i.shape; v = pa[i]; im[y:y + h, x:x + w][i > 0] = v[i > 0]
        put(word, pal1, 8, 6); put(ti, pal2, 88, 56); put(si, pal2, 44, 88); put(pi[:, 32:], pal2, 154, 104); put(pi[:, :32], pal2, 184, 104)
        Image.fromarray(im).resize((720, 480), Image.NEAREST).save(sys.argv[sys.argv.index("--preview") + 1])

main()
