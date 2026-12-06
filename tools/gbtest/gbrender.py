"""What the GB's screen must show for a given state: a plain renderer of BG, window and sprites from VRAM, OAM,
the display registers and the palettes. The registers can be given per line; VRAM, OAM and the palettes are
those of one instant.

render(state) -> (keys, layers): 144 rows of 160 values each.
  keys    what colour a pixel has, as a number that is equal for pixels that must look the same:
          CGB the 15-bit colour, DMG/SGB the palette register and shade, BG and window apart as Satoru's
          DMG palettes colour them apart (SGB: and the 8x8 cell, as the SGB colours cells on its own).
  layers  0 BG, 1 window, 2 sprite, 3 nothing (LCD or BG off)
compare(keys, layers, rows) holds that against a picture (rows of RGB bytes, 160x144): the pixels whose colour is
not the one most pixels of their key have, in % of the picture, by layer and by band of 8 rows. Colours are not
compared with fixed values, so gamma, colour correction and SGB palettes do not matter; a tile, a position or
a priority that is wrong does.
"""

BG, WIN, OBJ, OFF = 0, 1, 2, 3


def render(st):
    """st: vram (0x4000: bank 0, bank 1), oam (0xA0), pal (0x80: 8 BG and 8 OBJ palettes of 4 15-bit colours),
    cgb, sgb, and the display registers lcdc, scx, scy, wx, wy, bgp, obp0, obp1: for the whole frame, or per
    line in "lines" (144 dicts with those names: the values each line is drawn with). "oams": the OAM per
    line (144), for games that change it within the frame.
    "linepal": the CGB palettes change during the frame, so a colour only has to be the same within a line."""
    vram, cgb, pal = st["vram"], st["cgb"], st["pal"]
    lines = st.get("lines") or [st] * 144
    oams = st.get("oams") or [st["oam"]] * 144
    keys = [[0] * 160 for _ in range(144)]
    layers = [[OFF] * 160 for _ in range(144)]

    linepal = st.get("linepal")

    def colour(obj, p, i):
        if linepal:                             # the palettes are not those of the frame's end: which entry
            return 0x8000 | obj << 6 | p << 2 | i
        o = (64 if obj else 0) + p * 8 + i * 2
        return pal[o] | pal[o + 1] << 8

    def dmg(reg_id, reg, i):
        return 0x10000 | reg_id << 4 | (reg >> (i * 2)) & 3

    cache = {}

    def trow(signed, bank, tile, row):
        k = (signed, bank, tile, row)
        r = cache.get(k)
        if r is None:
            if signed:                      # 8800 addressing: tiles 0-127 at 9000, 128-255 at 8800
                base = bank * 0x2000 + 0x1000 + ((tile ^ 0x80) - 0x80) * 16
            else:
                base = bank * 0x2000 + tile * 16
            lo, hi = vram[base + row * 2], vram[base + row * 2 + 1]
            r = cache[k] = [((hi >> (7 - x)) & 1) << 1 | ((lo >> (7 - x)) & 1) for x in range(8)]
        return r

    wline = 0                                   # the window's own line counter
    wy_hit = False                              # WY met LY on a line with the window on: only then
                                                # the frame has a window (4 in 1, Sachen: on at line 112)
    for y in range(144):
        reg = lines[y]
        lcdc = reg["lcdc"]
        if not lcdc & 0x80:
            continue
        kr, lr = keys[y], layers[y]
        idx, pri = [0] * 160, [0] * 160         # BG/window colour index and CGB priority, for the sprites
        signed = not lcdc & 0x10

        def plane(x0, map_base, sy, sx0, layer):
            row_tile, row_in = (sy >> 3) & 31, sy & 7
            for x in range(x0, 160):
                sx = (x + sx0) & 255
                cell = map_base + row_tile * 32 + (sx >> 3)
                tile = vram[cell]
                attr = vram[0x2000 + cell] if cgb else 0
                px = trow(signed, (attr >> 3) & 1, tile, row_in ^ 7 if attr & 0x40 else row_in)[
                    (sx & 7) ^ 7 if attr & 0x20 else sx & 7]
                idx[x], pri[x], lr[x] = px, attr & 0x80, layer
                kr[x] = colour(0, attr & 7, px) if cgb else dmg(3 if layer == WIN else 0, reg["bgp"], px)

        if cgb or lcdc & 1:
            plane(0, 0x1C00 if lcdc & 0x08 else 0x1800, (y + reg["scy"]) & 255, reg["scx"], BG)
            wx = reg["wx"] - 7
            wy_hit = wy_hit or (lcdc & 0x20 and reg["wy"] == y)
            if lcdc & 0x20 and wy_hit and wx < 160:
                plane(max(wx, 0), 0x1C00 if lcdc & 0x40 else 0x1800, wline, -wx if wx > 0 else -wx, WIN)
                wline += 1
        if lcdc & 0x02:
            oam = oams[y]
            h = 16 if lcdc & 0x04 else 8
            master = (not cgb) or lcdc & 1      # CGB with LCDC bit 0 clear: sprites over everything
            on = [i for i in range(40) if oam[i * 4] - 16 <= y < oam[i * 4] - 16 + h][:10]
            if not cgb:
                on.sort(key=lambda i: (oam[i * 4 + 1], i))
            done = [False] * 160
            for i in on:
                oy, ox, tile, attr = oam[i * 4] - 16, oam[i * 4 + 1] - 8, oam[i * 4 + 2], oam[i * 4 + 3]
                r = y - oy
                if attr & 0x40:
                    r = h - 1 - r
                if h == 16:
                    tile = (tile & 0xFE) | (r >> 3)
                    r &= 7
                row = trow(False, (attr >> 3) & 1 if cgb else 0, tile, r)
                for c in range(8):
                    x = ox + c
                    if not 0 <= x < 160 or done[x]:
                        continue
                    px = row[c ^ 7 if attr & 0x20 else c]
                    if not px:
                        continue
                    done[x] = True
                    if master and idx[x] and (attr & 0x80 or pri[x]):
                        continue
                    lr[x] = OBJ
                    kr[x] = colour(1, attr & 7, px) if cgb else \
                        dmg(2 if attr & 0x10 else 1, reg["obp1"] if attr & 0x10 else reg["obp0"], px)
    if st.get("sgb") or st.get("linepal"):
        for y in range(144):
            kr = keys[y]
            for x in range(160):
                kr[x] |= ((y >> 3) * 20 + (x >> 3) << 20) if st.get("sgb") else (y + 1 << 20)
    return keys, layers


def compare(keys, layers, rows):
    """rows: 144 byte strings of 160 RGB pixels. -> dict(miss, bg, win, obj: % of the picture; bands: indices;
    lines: per line the pixels that are wrong, by layer)"""
    seen = {}
    flat = []
    for y in range(144):
        r, kr = rows[y], keys[y]
        for x in range(160):
            k = kr[x]
            c = r[x * 3:x * 3 + 3]
            flat.append((k, c))
            d = seen.get(k)
            if d is None:
                d = seen[k] = {}
            d[c] = d.get(c, 0) + 1
    best = {k: max(d, key=d.get) for k, d in seen.items()}
    per = []
    i = 0
    for y in range(144):
        lr = layers[y]
        w = [0, 0, 0, 0]
        for x in range(160):
            k, c = flat[i]
            i += 1
            if best[k] != c:
                w[lr[x]] += 1
        per.append(w)
    return summary(per)


def summary(per):
    """per: 144 lists of wrong pixels by layer -> compare's result"""
    wrong = [sum(w[k] for w in per) for k in range(4)]
    n = 160 * 144 / 100.0
    return dict(miss=round(sum(wrong) / n, 2), bg=round(wrong[BG] / n, 2), win=round(wrong[WIN] / n, 2),
                obj=round(wrong[OBJ] / n, 2), bands=sorted({y >> 3 for y, w in enumerate(per) if sum(w)}),
                lines=per)


def best_of(results):
    """several compare results of one picture (the same state with the lines' registers taken a line
    earlier or later): per line the one with the fewest wrong pixels"""
    return summary([min((r["lines"][y] for r in results), key=sum) for y in range(144)])
