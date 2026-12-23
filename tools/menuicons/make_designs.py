#!/usr/bin/env python3
"""The menu's designs (Display > Design, ui.c DESIGN_NAMES): colour sets for the icon tiles, the
menu texts and tiles, and the 3D logo of the hidden picture. Only colours change: the tiles' and the
logo's pixels stay (menuicons.bin, logo3d.bin).

    python3 tools/menuicons/make_designs.py [--preview out.png]

Writes src/designs.bin: per design 160 bytes, in the order of DESIGNS (= ui.c DESIGN_NAMES):
   0  64  the icon tiles' 2 sprite palettes (as menuiconspal.bin: not selected, selected)
  64  64  the font's 2 palettes (as fontpal.bin: normal text, highlighted)
 128  32  the 3D logo's palette (as logo3dpal.bin)
Design 0 is the files as they are (make_icons.py, fontpal.bin, make_logo3d.py). Each other one has
  hues    6 icon tile colours, in make_icons.py's HUES order (blue, green, purple, orange, teal, red)
  tiles   6 menu tile colours (fontpal colours 10-15: the S logo light and dark, then 4 more)
  ramp    8 colours of the highlighted text, dark to light
  logo    the 3D logo's two colours (upper and lower blocks)
Needs Pillow."""
import os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "..", "src")
sys.path.insert(0, HERE)
import make_logo3d

def shade(c, f): return tuple(min(255, int(v * f)) for v in c)
def mix(c, d, t): return tuple(int(a + (b - a) * t) for a, b in zip(c, d))
def design(hues, logo, accent):
    """6 tile hues, the logo's light and dark colour, the highlighted text's colour"""
    return dict(hues=hues, logo=logo, tiles=list(logo) + hues[2:6],
                ramp=[shade(accent, 0.78 + 0.06 * i) if i < 4 else mix(accent, (255, 255, 255), 0.15 * (i - 3)) for i in range(8)])

DESIGNS = [
    ("Satoru", None),
    ("Berry", dict(                     # a magenta GBA with glowing blue-violet buttons
        hues=[(96, 80, 255), (226, 40, 128), (150, 70, 235), (245, 95, 165), (70, 110, 245), (190, 25, 90)],
        tiles=[(240, 70, 150), (110, 80, 255), (150, 70, 235), (245, 120, 175), (80, 110, 245), (200, 30, 95)],
        ramp=[(200, 40, 120), (214, 56, 136), (226, 78, 152), (236, 100, 168), (244, 126, 186), (250, 152, 204), (252, 180, 222), (255, 210, 238)],
        logo=[(240, 70, 150), (110, 70, 255)])),
    ("Indigo", design(                  # the purple of the first GBA
        [(92, 78, 220), (128, 70, 200), (160, 110, 235), (70, 60, 170), (110, 120, 230), (150, 60, 170)],
        [(150, 120, 255), (80, 50, 200)], (170, 150, 255))),
    ("Glacier", design(                 # clear ice blue
        [(60, 150, 220), (90, 190, 220), (70, 120, 200), (120, 200, 235), (40, 170, 190), (100, 140, 210)],
        [(150, 225, 250), (60, 140, 220)], (150, 220, 250))),
    ("Arctic", design(                  # white shell, grey buttons, a blue accent
        [(100, 112, 135), (120, 132, 158), (85, 95, 118), (60, 130, 220), (105, 120, 150), (70, 80, 100)],
        [(235, 240, 250), (150, 160, 180)], (120, 180, 255))),
    ("Lime", design(                    # spring green
        [(90, 180, 40), (40, 150, 70), (150, 200, 50), (30, 120, 90), (120, 190, 90), (70, 140, 30)],
        [(170, 230, 70), (50, 160, 60)], (180, 240, 100))),
    ("Sunset", design(                  # orange to red
        [(240, 120, 30), (230, 70, 50), (250, 170, 40), (200, 60, 90), (245, 140, 80), (180, 50, 40)],
        [(255, 190, 60), (235, 80, 50)], (255, 180, 90))),
    ("Onyx", design(                    # black shell, red buttons
        [(70, 72, 80), (200, 40, 50), (95, 98, 108), (55, 58, 66), (150, 35, 45), (120, 122, 132)],
        [(200, 205, 215), (210, 40, 55)], (240, 90, 100))),
    ("Gold", design(                    # a golden edition
        [(200, 150, 40), (170, 120, 40), (205, 160, 50), (150, 100, 30), (185, 140, 60), (180, 135, 60)],
        [(255, 215, 90), (190, 130, 30)], (255, 215, 110))),
    ("Classic", design(                 # the first Game Boy: greens, grey, magenta buttons
        [(90, 130, 60), (150, 40, 100), (110, 150, 70), (60, 100, 50), (130, 130, 140), (70, 110, 70)],
        [(160, 190, 60), (60, 110, 60)], (170, 200, 90))),
    # the white one, in the list once the hidden picture was seen (ui.c egg_seen): the menu's
    # background is white (lcd.s brightens what is behind it instead of darkening it), the text dark,
    # the tiles silver and the chosen one gold
    ("Easteregg", dict(white=True, text=(0, 0, 8), accent=(120, 72, 0), chosen=(176, 124, 16),
        hues=[(124, 128, 138), (108, 112, 122), (134, 138, 148), (100, 104, 114), (116, 120, 130), (92, 96, 106)],
        tiles=[(168, 116, 16), (84, 86, 94), (150, 100, 8), (110, 112, 120), (180, 128, 24), (64, 66, 74)],
        logo=[(226, 228, 232), (196, 152, 56)])),
    # red, fir green and gold; ui.c puts snow on its tiles (colour 15) and lets some fall
    # (DESIGN_XMAS). In the list before Easteregg, but its number is the later one: saves have it
    ("Christmas", dict(snow=(236, 243, 255),
        hues=[(18, 120, 58), (214, 32, 42), (32, 142, 78), (176, 22, 44), (206, 150, 36), (226, 48, 48)],
        tiles=[(232, 44, 50), (24, 148, 72), (32, 142, 78), (255, 208, 84), (206, 150, 36), (226, 48, 48)],
        ramp=[(206, 146, 40), (218, 160, 50), (230, 176, 62), (242, 192, 78), (250, 206, 98), (255, 218, 124), (255, 230, 158), (255, 242, 200)],
        logo=[(232, 44, 50), (24, 148, 72)])),
]

def rgb15(c, f=1.0): return (int(min(255, c[0] * f)) >> 3) | (int(min(255, c[1] * f)) >> 3) << 5 | (int(min(255, c[2] * f)) >> 3) << 10
def un15(v): return ((v & 31) << 3, (v >> 5 & 31) << 3, (v >> 10 & 31) << 3)
def read(name): return open(os.path.join(SRC, name), "rb").read()

def icon_pals(hues, snow=None):         # as make_icons.py palettes()
    def pal(f):
        p = [0, rgb15((255, 255, 255), f), rgb15((24, 24, 32), f)]
        for h in hues: p += [rgb15(h, f), rgb15(h, f * 0.68)]
        return p + [rgb15(snow, 0.55 + 0.45 * f) if snow else rgb15((200, 205, 215), f)]
    return struct.pack("<16H", *pal(0.62)) + struct.pack("<16H", *pal(1.0))

def white_icon_pals(d):               # light tiles that are not dimmed; the selected one in one colour
    def pal(hues, outline, edge):
        p = [0, rgb15((255, 255, 255)), rgb15(outline)]
        for h in hues: p += [rgb15(h), rgb15(h, 0.80)]
        return struct.pack("<16H", *(p + [rgb15(edge)]))
    return pal(d["hues"], (48, 50, 60), (150, 156, 170)) + pal([d["chosen"]] * 6, (20, 22, 30), (230, 232, 238))

def white_font_pals(d, base):           # white cells; the glyphs' 8 shades from white to the text colour
    W = (255, 255, 255)                 # (not evenly: the thin strokes are mostly the middle shades, which
    fp = list(struct.unpack("<32H", base))  # would be too pale on white)
    fp[1] = fp[17] = rgb15(W)
    for i in range(8):
        fp[2 + i] = rgb15(mix(W, d["text"], ((i + 1) / 8) ** 0.5))
        fp[18 + i] = rgb15(mix(W, d["accent"], ((i + 1) / 8) ** 0.5))
    for i, c in enumerate(d["tiles"]):
        fp[10 + i] = rgb15(c)
        fp[26 + i] = rgb15(mix(c, (0, 0, 0), 0.35))
    return struct.pack("<32H", *fp)

def font_pals(d, base):
    fp = list(struct.unpack("<32H", base))
    for i, c in enumerate(d["tiles"]):
        fp[10 + i] = rgb15(c)
        fp[26 + i] = rgb15(mix(c, (255, 255, 255), 0.4))
    for i, c in enumerate(d["ramp"]):
        fp[18 + i] = rgb15(c)
    return struct.pack("<32H", *fp)

def logo_index():                       # logo3d.bin back to one colour index per pixel (64x128)
    raw = read("logo3d.bin"); idx = [[0] * 64 for _ in range(128)]; n = 0
    for half in range(2):
        for ty in range(8):
            for tx in range(8):
                for y in range(8):
                    for x in range(0, 8, 2):
                        b = raw[n]; n += 1
                        idx[half * 64 + ty * 8 + y][tx * 8 + x] = b & 15
                        idx[half * 64 + ty * 8 + y][tx * 8 + x + 1] = b >> 4
    return idx

def logo_pal(colours, idx, base):
    """the logo drawn in the design's colours; each palette entry becomes the mean colour of its
    pixels in that drawing (the pixels are the same, only the colours move)"""
    make_logo3d.LIGHT, make_logo3d.DARK = colours
    px = make_logo3d.draw().load()
    sums = [[0, 0, 0, 0] for _ in range(16)]
    for y in range(128):
        for x in range(64):
            i = idx[y][x]
            if i:
                c = px[x, y]; s = sums[i]
                s[0] += c[0]; s[1] += c[1]; s[2] += c[2]; s[3] += 1
    pal = list(struct.unpack("<16H", base))
    for i in range(1, 16):
        if sums[i][3]:
            pal[i] = rgb15(tuple(v / sums[i][3] for v in sums[i][:3]))
    return struct.pack("<16H", *pal)

def main():
    icons, font, logo = read("menuiconspal.bin"), read("fontpal.bin"), read("logo3dpal.bin")
    idx = logo_index(); out = b""
    for name, d in DESIGNS:
        if d is None:
            out += icons + font + logo
        elif d.get("white"):
            out += white_icon_pals(d) + white_font_pals(d, font) + logo_pal(d["logo"], idx, logo)
        else:
            out += icon_pals(d["hues"], d.get("snow")) + font_pals(d, font) + logo_pal(d["logo"], idx, logo)
    assert len(out) == 160 * len(DESIGNS)
    open(os.path.join(SRC, "designs.bin"), "wb").write(out)
    print(len(DESIGNS), "designs:", ", ".join(n for n, d in DESIGNS))
    if "--preview" in sys.argv:
        preview(out, idx, sys.argv[sys.argv.index("--preview") + 1])

def preview(out, idx, path):            # per design: 3 icon tiles (one selected), text, logo
    from PIL import Image, ImageDraw
    sys.path.insert(0, HERE)
    ic = read("menuicons.bin")
    def tile(n):                        # menuicons.bin tile n back to 48x48 indices
        raw = ic[n * 1152:(n + 1) * 1152]; im = [[0] * 48 for _ in range(48)]; p = 0
        for x0, y0, w, h in ((0, 0, 32, 32), (32, 0, 16, 32), (0, 32, 32, 16), (32, 32, 16, 16)):
            for ty in range(h // 8):
                for tx in range(w // 8):
                    for y in range(8):
                        for x in range(0, 8, 2):
                            b = raw[p]; p += 1
                            im[y0 + ty * 8 + y][x0 + tx * 8 + x] = b & 15
                            im[y0 + ty * 8 + y][x0 + tx * 8 + x + 1] = b >> 4
        return im
    tiles = [tile(n) for n in (0, 2, 5, 7)]
    n = len(out) // 160; W = 360
    img = Image.new("RGB", (W, 140 * n), (0, 0, 0)); d = ImageDraw.Draw(img)
    for k in range(n):
        o = out[k * 160:(k + 1) * 160]
        ipal = [[un15(v) for v in struct.unpack("<16H", o[s:s + 32])] for s in (0, 32)]
        fpal = [un15(v) for v in struct.unpack("<32H", o[64:128])]
        lpal = [un15(v) for v in struct.unpack("<16H", o[128:160])]
        y0 = 140 * k + 6
        for t, im in enumerate(tiles):
            p = ipal[1 if t == 1 else 0]
            for y in range(48):
                for x in range(48):
                    if im[y][x]: img.putpixel((6 + 56 * t + x, y0 + y), p[im[y][x]])
        d.text((6, y0 + 56), DESIGNS[k][0], fill=fpal[8]); d.text((6, y0 + 72), "Selected", fill=fpal[23])
        for i in range(6): d.rectangle((6 + 14 * i, y0 + 92, 17 + 14 * i, y0 + 103), fill=fpal[10 + i])
        for y in range(0, 128, 1):
            for x in range(64):
                if idx[y][x]: img.putpixel((236 + x, y0 + y), lpal[idx[y][x]])
    img.resize((W * 2, 280 * n), Image.NEAREST).save(path)

if __name__ == "__main__":
    main()
