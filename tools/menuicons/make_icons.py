#!/usr/bin/env python3
"""Draws the 18 tiles of Satoru's icon menu (ui.c) and writes them as GBA sprite data.

    python3 tools/menuicons/make_icons.py [--preview out.png]

Each tile is 48x48 pixels in one shared 16-colour palette: a rounded square in one of six
colours with a white pictogram. Written to src/:
  menuicons.bin      the tiles in the order of ui.c's tile ids, 1152 bytes each: 36 8x8 cells
                     for a 32x32 sprite, 16x32 right of it, 32x16 below it, 16x16 in the corner
                     (4bpp, 1D mapping). Not compressed: ui.c copies the ones a page shows
  menuiconspal.bin   2 palettes of 16 colours: tiles not selected, selected
Needs Pillow. The tiles are drawn here, not taken from anywhere."""
import math, os, struct, sys
from PIL import Image, ImageDraw

S = 48
T, W, K, G = 0, 1, 2, 15                      # transparent, white, dark, light grey
HUES = [(59, 130, 246), (34, 170, 90), (150, 95, 220), (240, 140, 40), (20, 165, 170), (225, 75, 95)]
def base(h): return 3 + 2 * h                  # colour index of hue h; base(h) + 1: its dark edge

def new(h):
    im = Image.new("P", (S, S), T); d = ImageDraw.Draw(im)
    d.rounded_rectangle((1, 1, 46, 46), 9, fill=base(h) + 1)
    d.rounded_rectangle((1, 1, 46, 43), 9, fill=base(h))
    return im, d

def arrow(d, x, y0, y1, w=5, head=9):            # vertical arrow from y0 to y1 (the tip)
    s = 1 if y1 > y0 else -1
    d.rectangle((x - w // 2, min(y0, y1 - s * head), x + w // 2, max(y0, y1 - s * head)), fill=W)
    d.polygon([(x - head, y1 - s * head), (x + head, y1 - s * head), (x, y1)], fill=W)

def tray(d):
    d.line([(11, 28), (11, 36), (36, 36), (36, 28)], fill=W, width=3)

def icon(n):
    h = [1, 0, 4, 2, 3, 0, 3, 4, 2, 2, 1, 5, 0, 4, 1, 5, 1, 3][n]
    im, d = new(h)
    b = base(h)
    if n == 0:                                   # save state: into the tray
        arrow(d, 23, 8, 29); tray(d)
    elif n == 1:                                 # load state: out of the tray
        arrow(d, 23, 30, 8); tray(d)
    elif n == 2:                                 # display: a screen on its stand
        d.rounded_rectangle((8, 10, 39, 31), 3, fill=W); d.rectangle((11, 13, 36, 28), fill=b)
        d.rectangle((21, 31, 26, 35), fill=W); d.rectangle((15, 35, 32, 37), fill=W)
    elif n == 3:                                 # palettes: four swatches
        for i, c in enumerate((W, G, G, W)):
            x, y = 10 + 15 * (i % 2), 9 + 15 * (i // 2)
            d.rounded_rectangle((x, y, x + 12, y + 12), 2, fill=c)
    elif n == 4:                                 # buttons: pad and two buttons
        d.rectangle((9, 20, 23, 25), fill=W); d.rectangle((13, 16, 18, 30), fill=W)
        d.ellipse((27, 22, 33, 28), fill=W); d.ellipse((34, 15, 40, 21), fill=W)
    elif n == 5:                                 # settings: a gear
        for a in range(8):
            t = a * math.pi / 4
            x, y = 23.5 + 13 * math.cos(t), 22.5 + 13 * math.sin(t)
            d.ellipse((x - 3.5, y - 3.5, x + 3.5, y + 3.5), fill=W)
        d.ellipse((11, 10, 36, 35), fill=W); d.ellipse((18, 17, 29, 28), fill=b)
    elif n == 6:                                 # speed: a bolt
        d.polygon([(27, 6), (12, 25), (22, 25), (19, 39), (35, 19), (25, 19)], fill=W)
    elif n == 7:                                 # language: a globe
        d.ellipse((9, 8, 38, 37), outline=W, width=3)
        d.ellipse((17, 8, 30, 37), outline=W, width=2)
        d.line([(10, 22), (37, 22)], fill=W, width=2)
    elif n == 8:                                 # save memory: a chip
        d.rounded_rectangle((13, 12, 34, 33), 2, fill=W); d.rectangle((18, 17, 29, 28), fill=b)
        for i in range(4):
            p = 15 + 5 * i
            d.rectangle((p, 7, p + 2, 11), fill=W); d.rectangle((p, 34, p + 2, 38), fill=W)
            d.rectangle((8, p, 12, p + 2), fill=W); d.rectangle((35, p, 39, p + 2), fill=W)
    elif n == 9:                                 # sleep: a moon
        d.ellipse((10, 8, 38, 36), fill=W); d.ellipse((19, 4, 43, 28), fill=b)
    elif n == 10:                                # restart: an arrow going round
        d.arc((10, 9, 37, 36), 40, 320, fill=W, width=4)
        d.polygon([(28, 5), (40, 9), (31, 18)], fill=W)
    elif n == 11:                                # exit: out of the door
        d.line([(24, 9), (11, 9), (11, 36), (24, 36)], fill=W, width=3)
        d.rectangle((18, 20, 31, 25), fill=W); d.polygon([(30, 13), (30, 32), (40, 22)], fill=W)
    elif n == 12:                                # credits: i
        d.ellipse((9, 8, 38, 37), outline=W, width=3)
        d.ellipse((21, 13, 26, 18), fill=W); d.rectangle((21, 21, 26, 32), fill=W)
    elif n == 13:                                # link: two consoles and a cable
        d.rounded_rectangle((7, 10, 20, 27), 2, fill=W); d.rounded_rectangle((27, 10, 40, 27), 2, fill=W)
        d.rectangle((10, 13, 17, 19), fill=b); d.rectangle((30, 13, 37, 19), fill=b)
        d.line([(13, 27), (13, 35), (34, 35), (34, 27)], fill=W, width=2)
    elif n == 14:                                # multiboot: sent to a console
        d.rounded_rectangle((14, 22, 33, 39), 2, fill=W); d.rectangle((17, 25, 30, 32), fill=b)
        arrow(d, 23, 5, 19, 5, 7)
    elif n == 15:                                # clock: the game's clock (shown for games with one)
        d.ellipse((8, 7, 39, 38), fill=W); d.ellipse((11, 10, 36, 35), fill=b)
        for a in range(12):
            t = a * math.pi / 6; r = 10.5 if a % 3 else 9.5
            x, y = 23.5 + r * math.cos(t), 22.5 + r * math.sin(t)
            d.ellipse((x - 1, y - 1, x + 1, y + 1), fill=W)
        d.line([(23.5, 22.5), (23.5, 14)], fill=W, width=3); d.line([(23.5, 22.5), (30, 25.5)], fill=W, width=3)
        d.ellipse((21, 20, 26, 25), fill=W)
    elif n == 17:                                # cheats: a star
        pts = []
        for a in range(10):
            t = -math.pi / 2 + a * math.pi / 5
            r = 16 if a % 2 == 0 else 7
            pts.append((23.5 + r * math.cos(t), 23 + r * math.sin(t)))
        d.polygon(pts, fill=W)
    else:                                        # GB mode: a Game Boy (screen, D-pad, two buttons)
        d.rounded_rectangle((13, 6, 34, 39), 3, fill=W)
        d.rectangle((16, 9, 31, 21), fill=b)
        d.rectangle((16, 28, 22, 29), fill=b); d.rectangle((18, 26, 20, 31), fill=b)
        d.ellipse((25, 29, 28, 32), fill=b); d.ellipse((29, 26, 32, 29), fill=b)
    return im

def cells(im):
    px = im.load(); out = bytearray()
    def block(x0, y0, w, h):
        for ty in range(h // 8):
            for tx in range(w // 8):
                for y in range(8):
                    for x in range(0, 8, 2):
                        out.append(px[x0 + tx * 8 + x, y0 + ty * 8 + y] | px[x0 + tx * 8 + x + 1, y0 + ty * 8 + y] << 4)
    block(0, 0, 32, 32); block(32, 0, 16, 32); block(0, 32, 32, 16); block(32, 32, 16, 16)
    return bytes(out)

def rgb15(c, f=1.0): return (int(c[0] * f) >> 3) | (int(c[1] * f) >> 3) << 5 | (int(c[2] * f) >> 3) << 10

def palettes():
    def pal(f):
        p = [0, rgb15((255, 255, 255), f), rgb15((24, 24, 32), f)]
        for h in HUES: p += [rgb15(h, f), rgb15(h, f * 0.68)]
        return p + [rgb15((200, 205, 215), f)]
    return pal(0.62), pal(1.0)

def main():
    src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "src")
    icons = [icon(n) for n in range(18)]
    raw = b"".join(cells(im) for im in icons)
    open(os.path.join(src, "menuicons.bin"), "wb").write(raw)
    print(len(icons), "tiles,", len(raw), "bytes")
    open(os.path.join(src, "menuiconspal.bin"), "wb").write(b"".join(struct.pack("<16H", *p) for p in palettes()))
    if "--preview" in sys.argv:
        dim, sel = palettes()
        def rgb(p): return [((c & 31) << 3, (c >> 5 & 31) << 3, (c >> 10 & 31) << 3) for c in p]
        out = Image.new("RGB", (240, 2 * 160), (0, 0, 0))
        for n, im in enumerate(icons):
            p = rgb(sel if n in (0, 8) else dim); px = im.load()
            x0, y0 = 6 + 60 * (n % 4), 14 + 70 * (n // 4 % 2) + 160 * (n // 8 % 2)
            for y in range(S):
                for x in range(S):
                    if px[x, y]: out.putpixel((x0 + x, y0 + y), p[px[x, y]])
        out.resize((720, 960), Image.NEAREST).save(sys.argv[sys.argv.index("--preview") + 1])

main()
