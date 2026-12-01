#!/usr/bin/env python3
"""Draws satoru.ico, the program's icon: the S of blocks from docs/satoru_logo.png on a square,
at the sizes Windows asks for. Each size is drawn on its own grid so the blocks stay sharp.

    python3 make_icon.py        writes satoru.ico next to this file (needs Pillow)
"""
import os
from PIL import Image, ImageDraw

LIGHT, DARK = (24, 165, 231, 255), (0, 82, 239, 255)
ROWS = ["###", "#..", "###", "..#", "###"]          # the upper three rows light, the lower two dark
SIZES = [16, 24, 32, 48, 64, 256]


def draw(size):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    gap = max(1, size // 24)
    ch = (size - 4 * gap) // 5                       # five rows fill the height
    cw = ch if size >= 48 else (size - 2 * gap) // 3 # small sizes: wider blocks, or the S is a thread
    x0 = (size - 3 * cw - 2 * gap) // 2
    y0 = (size - 5 * ch - 4 * gap) // 2
    for r, row in enumerate(ROWS):
        for c, mark in enumerate(row):
            if mark == "#":
                x, y = x0 + c * (cw + gap), y0 + r * (ch + gap)
                d.rectangle([x, y, x + cw - 1, y + ch - 1], fill=LIGHT if r < 3 else DARK)
    return im


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "satoru.ico")
    ims = [draw(s) for s in SIZES]
    ims[-1].save(out, format="ICO", sizes=[(s, s) for s in SIZES], append_images=ims[:-1])
    print(out, os.path.getsize(out), "bytes")
