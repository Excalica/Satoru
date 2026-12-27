#!/usr/bin/env python3
"""The pictures of the window's designs, from the drawings the emulator's borders and menu use.

    python3 make_look.py PANORAMAS TILES TITLES      writes look/NAME.jpg, look/t_NAME.jpg and look/tiles.png

PANORAMAS/name.jpg: the landscape of each design (3200x1120). TILES/name.png: the menu's tiles,
18 of 48x48 in a row, the chosen ones in the second row (tools/menuicons).
Each look/NAME.jpg is the whole window's background, 800x1100: a strip of the landscape behind the
header, a darker, larger part of it behind the cards. The white design has marble instead:
PANORAMAS/marble_head.png and marble.png (1920x1280). TITLES/name.png: the menu's title pictures
(tools/titles), 1920x1280 with the picture in the upper 1024 lines."""
import sys
from PIL import Image, ImageFilter

HEADER = 104
# name: background, where the header's strip and the body's part start in the landscape (0 to 1),
# the strip's top, how much of the dark colour lies over the strip and the body
LOOK = {
    "satoru": ("#071126", .30, .30, .47, .22, .50), "berry": ("#150726", .52, .45, .42, .18, .52),
    "indigo": ("#0c0728", .20, .45, .30, .15, .48), "glacier": ("#05141f", .10, .30, .28, .20, .52),
    "arctic": ("#0e1c38", .15, .30, .52, .30, .60), "lime": ("#030d05", .55, .60, .35, .25, .50),
    "sunset": ("#1f0a1c", .35, .30, .40, .22, .56), "onyx": ("#0b080d", .25, .40, .42, .10, .45),
    "gold": ("#0e0a04", .40, .55, .35, .22, .52), "classic": ("#0f1a12", .25, .30, .48, .38, .66),
    "white": None,
    "christmas": ("#07130f", .15, .10, .50, .22, .55),
}
# the emulator's tiles the window shows: a handheld (Create ROM), the wand (Patch ROM), the
# cartridge's memory (Saves), the gear (Limits)
ICONS = (16, 17, 8, 5)


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def window(pano, name, look):
    if not look:
        out = Image.open(f"{pano}/marble.png").convert("RGB").crop((300, 0, 1328, 1280)).resize((800, 1100), Image.LANCZOS)
        out.paste(Image.open(f"{pano}/marble_head.png").convert("RGB").crop((0, 0, 1912, 248)).resize((800, HEADER), Image.LANCZOS))
        return out
    bg, hx, bx, hy, hd, bd = look
    p = Image.open(f"{pano}/{name}.jpg").convert("RGB")
    w, h = p.size
    cw, ch = 1840, 1840 * HEADER // 800
    x, y = int((w - cw) * hx), int((h - ch) * hy)
    strip = p.crop((x, y, x + cw, y + ch)).resize((800, HEADER), Image.LANCZOS)
    strip = Image.blend(strip, Image.new("RGB", strip.size, rgb(bg)), hd)
    shade = Image.new("L", (800, 1))                       # darker behind the title
    shade.putdata([int(190 * max(0, 1 - i / 470) ** .8) for i in range(800)])
    strip.paste(Image.new("RGB", strip.size, rgb(bg)), (0, 0), shade.resize(strip.size))
    bh = 1100 - HEADER
    cw = h * 800 // bh
    x = int((w - cw) * bx)
    body = p.crop((x, 0, x + cw, h)).resize((800, bh), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.2))
    body = Image.blend(body, Image.new("RGB", body.size, rgb(bg)), bd)
    out = Image.new("RGB", (800, 1100))
    out.paste(strip, (0, 0))
    out.paste(body, (0, HEADER))
    return out


def main():
    pano, tiles, titles = sys.argv[1:4]
    sheet = Image.new("RGBA", (48 * 8, 48 * len(LOOK)))
    for row, (name, look) in enumerate(LOOK.items()):
        out = window(pano, name, look)
        out.save(f"look/{name}.jpg", quality=84, optimize=True)
        t = Image.open(f"{titles}/{name}.png").convert("RGB").crop((0, 0, 1920, 1024))
        t.resize((800, 427), Image.LANCZOS).save(f"look/t_{name}.jpg", quality=86, optimize=True)
        t = Image.open(f"{tiles}/{name}.png").convert("RGBA")
        for i, k in enumerate(ICONS):
            for on in (0, 1):
                sheet.paste(t.crop((k * 48, on * 48, k * 48 + 48, on * 48 + 48)), ((i * 2 + on) * 48, row * 48))
    sheet.save("look/tiles.png", optimize=True)


main()
