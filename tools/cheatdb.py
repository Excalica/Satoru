#!/usr/bin/env python3
"""Builds the cheat tables Satoru's Cheats menu reads (src/cheats.c).

    cheatdb.py build CHEATS.txt -o src/cheatdb.bin       the table built into Satoru
    cheatdb.py image --emu satoru.gba --cheats CHEATS.txt -o out.gba GAME.gb [GAME2.gbc ...]
                                                         a table of one's own in front of the ROMs
    cheatdb.py keys ROM_OR_DIR [...]                     the [@key] lines of ROMs
    cheatdb.py libretro CHT_DIR [CHT_DIR ...] --headers HEADERS.tsv -o CHEATS.txt [--report R.txt] [--drop D.tsv]
                                                         CHEATS.txt from libretro-database .cht files

The text file, one game after the other:

    # a comment
    [@4F3A92C1:1A2B] Harvest Moon GB      the game's key and sum (see below); then a comment
    Infinite Money = 01FFF0B8             a cheat: its name, =, and its GameShark codes (8 hex digits)
    Both = 010AABC1 + 0163A9C1
    Level = 01??2BD1                      ?? or XX for the value: the menu asks for it
    Start with 9 lives = 091-A5E-E6E      a Game Genie code (ABC-DEF-GHI, or ABC-DEF)

Several [@..] lines in a row share the cheats that follow. Names are cut to 27 characters, and the
characters the menu font uses for its tiles (# $ % [ ] _ &) and everything outside ASCII become
others. Left out with a note: codes that are neither (Xploder), placeholders anywhere but in the
value, Game Genie codes for a switched bank without a compare byte, and more than 8 Game Genie
codes in one cheat (16 codes can be on at once, a Game Genie code is two of them).

A game's key: its global checksum ($014E-$014F), header checksum ($014D) and the sum of its title's
bytes ($0134-$0143), as cheat_key() in src/cheats.c has it; its sum: that of the bytes of its first
bank ($0000-$3FFF), 16 bits. "keys" prints both for ROM files.

D.tsv for "libretro" (cheats to leave out, e.g. Game Genie codes whose compare byte is nowhere in the
ROM: that takes the ROMs): a line a cheat, tab-separated: KEY:SUM and the codes as in CHEATS.txt.

HEADERS.tsv for "libretro": a line a ROM, tab-separated: its No-Intro name, SHA-1, size, and the
header bytes $0134-$014F as 56 hex digits, and the sum of its first bank as 4. A .cht file goes to the ROMs of its name; "(GameShark)",
"(Game Genie)", "(Xploder)" and the like behind the name are not part of it, and "A _ B" in a name
stands for the games A and B. The report lists what matched and what did not.

The table: see the comment at the top of src/cheats.c."""
import argparse, html, os, re, struct, sys, unicodedata

MAGIC = b"SATORU-CHEATS-3\0"
FONT_OUT = str.maketrans({"#": "+", "$": "S", "%": " ", "[": "(", "]": ")", "_": "-", "&": "+", "=": "-"})
CODE = re.compile(r"^[0-9A-Fa-f]{2}(?:[0-9A-Fa-f]{2}|\?\?|[xX]{2})[0-9A-Fa-f]{4}$")


def key_of(h):
    """h: the header bytes $0134-$014F (28 bytes)"""
    return h[26] | h[27] << 8 | h[25] << 16 | (sum(h[:16]) & 0xFF) << 24


def clean_name(n):
    n = html.unescape(n)
    def again(m):                               # UTF-8 read as Latin-1 ("PokÃ©mon")
        try:
            return m.group(0).encode("latin-1").decode("utf-8")
        except UnicodeDecodeError:
            return m.group(0)
    n = re.sub("[\u00c2-\u00f4][\u0080-\u00bf]+", again, n)
    n = "".join(c for c in unicodedata.normalize("NFKD", n) if not unicodedata.combining(c))
    n = n.strip().translate(FONT_OUT).encode("ascii", "replace").decode()
    return re.sub(r"\s+", " ", n)[:27].strip() or "Cheat"


GENIE = re.compile(r"^([0-9A-Fa-f]{3})-([0-9A-Fa-f]{3})(?:-([0-9A-Fa-f]{3}))?$")


def genie(code):
    """a Game Genie code as Satoru's two codes: 60/61 VV LL HH and 62 CC LL HH; None: not for ROM
    Satoru can patch ($0000-$7FFF; in a switched bank only with a compare byte)"""
    m = GENIE.match(code)
    d = [int(x, 16) for x in m.group(1) + m.group(2) + (m.group(3) or "")]
    addr = (d[5] ^ 0xF) << 12 | d[2] << 8 | d[3] << 4 | d[4]
    if addr >= 0x8000 or (len(d) == 6 and addr >= 0x4000):
        return None
    cmp = 0
    if len(d) == 9:
        v = d[6] << 4 | d[8]
        cmp = ((v >> 2 | v << 6) & 0xFF) ^ 0xBA
    lo, hi = addr & 255, addr >> 8
    return [bytes([0x60 if len(d) == 9 else 0x61, d[0] << 4 | d[1], lo, hi]), bytes([0x62, cmp, lo, hi])]


def parse_codes(text):
    """-> (ask, [4 bytes]) or None when a part is neither a GameShark RAM code nor a Game Genie code"""
    parts = [c.strip().lstrip("$") for c in re.split(r"[+;]", text) if c.strip()]
    if parts and all(GENIE.match(c) for c in parts):
        out = []
        for c in parts:
            g = genie(c)
            if g is None:
                return None
            out += g
        return (False, out) if len(out) <= 16 else None
    if not parts or len(parts) > 31 or any(not CODE.match(c) for c in parts):
        return None
    ask = [not re.fullmatch(r"[0-9A-Fa-f]{2}", c[2:4]) for c in parts]
    if any(ask) and not all(ask):
        return None
    out = []
    for c in parts:
        if int(c[:2], 16) not in (0, 1, 0x60, 0x61, 0x62) and int(c[:2], 16) & 0xE0 != 0x80:
            return None                         # (Xploder 0D.., 0C.. and other devices' types; 60-62: a
                                                # Game Genie code as the table has it, see genie())
        out.append(bytes.fromhex(c[:2] + ("00" if ask[0] else c[2:4]) + c[4:]))
    return ask[0], out


def parse(text):
    """-> [(keys, [(name, ask, [code bytes])])], notes"""
    games, notes, keys, cheats, fresh = [], [], [], None, True
    for no, line in enumerate(text.splitlines(), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        m = re.match(r"^\[@([0-9A-Fa-f]{8}):([0-9A-Fa-f]{4})\]", line)
        if m:
            if not fresh:
                keys, fresh = [], True
            if not keys:
                cheats = []
                games.append((keys, cheats))
            keys.append((int(m.group(1), 16), int(m.group(2), 16)))
            continue
        if cheats is None or "=" not in line:
            raise ValueError("line %d: a cheat needs a [@key] before it and name = code" % no)
        fresh = False
        name, codes = line.rsplit("=", 1)
        c = parse_codes(codes)
        if c is None:
            notes.append("line %d: %s: not a GameShark RAM code, left out" % (no, name.strip()))
            continue
        cheats.append((clean_name(name), c[0], c[1]))
    return [(k, c) for k, c in games if k and c], notes


def build(text):
    parsed, notes = parse(text)
    seen, games = set(), []
    for keys, cheats in parsed:                # a key twice: the first game's cheats are kept
        mine = []
        for k in keys:
            if k in seen:
                notes.append("key %08X:%04X twice: the first game's cheats are kept" % k)
            else:
                seen.add(k)
                mine.append(k)
        if mine:
            games.append((mine, cheats))
    count = len(seen)
    base = 24 + 12 * count
    size_lists = sum(2 + sum(4 + 4 * len(c) for _, _, c in cheats) for _, cheats in games)
    index, lists, names, pool = {}, b"", {}, b""
    for keys, cheats in games:
        off = base + len(lists)
        if len(cheats) > 0xFFFF:
            raise ValueError("too many cheats for one game")
        lists += struct.pack("<H", len(cheats))
        for name, ask, codes in cheats:
            if name not in names:              # the names behind the lists, each once
                names[name] = base + size_lists + len(pool)
                pool += name.encode("ascii") + b"\0"
            n = names[name]
            if n >= 1 << 24:
                raise ValueError("table too large")
            lists += bytes([len(codes) | (0x80 if ask else 0), n & 255, n >> 8 & 255, n >> 16]) + b"".join(codes)
        for k in keys:
            index[k] = off
    assert len(lists) == size_lists
    body = lists + pool
    body += b"\0" * (-(base + len(body)) % 4)
    size = base + len(body) + 8
    table = (MAGIC + struct.pack("<II", size, count) + b"".join(struct.pack("<IIHH", k[0], index[k], k[1], 0) for k in sorted(index))
             + body + struct.pack("<I", size) + b"SCHT")
    assert len(table) == size and size % 4 == 0
    return table, notes, len(games), sum(len(c) for _, c in games)


def rom_header(data):
    for off in (0, 0x200):                     # (a copier header in front)
        if data[off + 0x104:off + 0x108] == b"\xCE\xED\x66\x66":
            return data[off + 0x134:off + 0x150]
    return None


# ---------------------------------------------------------------- libretro-database .cht
TAGS = re.compile(r"\s*\((GameShark|Game Genie|Xploder|Code Breaker|Miyoo Mini Plus|diff|Unknown|Cheats?)[^)]*\)", re.I)


def cht_cheats(path):
    t = open(path, encoding="utf-8", errors="replace").read()
    desc = dict(re.findall(r'cheat(\d+)_desc\s*=\s*"(.*?)"', t))
    code = dict(re.findall(r'cheat(\d+)_code\s*=\s*"(.*?)"', t))
    return [(desc.get(k, ""), code[k]) for k in sorted(code, key=int) if code[k].strip()]


def loose(name):
    """a name without what differs between dumps of the same game"""
    name = re.sub(r"\s*\((Rev [^)]*|SGB Enhanced|GB Compatible|GBC,SGB Enhanced|NP|Beta[^)]*|Proto[^)]*|Unl|"
                  r"[A-Z][a-z](,[A-Z][a-z])+|Virtual Console[^)]*)\)", "", name)
    return re.sub(r"[^a-z0-9()]", "", name.lower())


REGIONS = ("USA", "Europe", "Japan", "World", "Germany", "France", "Spain", "Italy", "Australia", "Netherlands",
           "Sweden", "Korea", "China", "Taiwan", "Asia", "Brazil", "Canada", "Unknown")


def regions(name):
    r = set()
    for g in re.findall(r"\(([^)]*)\)", name):
        parts = [x.strip() for x in g.split(",")]
        if all(x in REGIONS for x in parts):
            r.update(parts)
    return r


def title_only(name):
    return re.sub(r"[^a-z0-9]", "", re.sub(r"\(.*", "", name).lower())


def variant(name):
    """beta, prototype, demo and the like: not the game the cheats were made for"""
    return bool(re.search(r"\((Beta|Proto|Demo|Sample|Debug|Kiosk)[^)]*\)", name))


def libretro(dirs, headers, out, report, drop=None):
    dropped = set()                            # (key, sum, codes): cheats to leave out (--drop)
    for line in open(drop, encoding="utf-8") if drop else []:
        p = line.rstrip("\n").split("\t")
        if len(p) >= 2 and re.fullmatch(r"[0-9A-Fa-f]{8}:[0-9A-Fa-f]{4}", p[0]):
            dropped.add((int(p[0][:8], 16), int(p[0][9:], 16), p[1]))
    roms = {}                                  # No-Intro name -> key
    for line in open(headers, encoding="utf-8"):
        p = line.rstrip("\n").split("\t")
        if len(p) >= 4 and re.fullmatch(r"[0-9A-Fa-f]{56}", p[3]):
            if len(p) < 5 or not re.fullmatch(r"[0-9A-Fa-f]{4}", p[4]):
                sys.exit("%s: the fifth field (sum of the first bank, 4 hex digits) is missing" % headers)
            ks = (key_of(bytes.fromhex(p[3])), int(p[4], 16))
            if ks not in roms.setdefault(p[0], []):
                roms[p[0]].append(ks)
    same = {}                                  # a key shared by different games (unlicensed carts with
    for n, kss in roms.items():                # the same or an empty header): none of them gets cheats
        for k in kss:
            same.setdefault(k, set()).add(title_only(n))
    shared = sorted(n for n, kss in roms.items() if any(len(same[k]) > 1 for k in kss))
    for n in shared:
        del roms[n]
    by_loose, by_title = {}, {}
    for n in roms:
        by_loose.setdefault(loose(n), []).append(n)
        by_title.setdefault(title_only(n), []).append(n)

    def find(cand):
        """-> (how, names): exact, the same but for revision and the like, or the title with a region in common"""
        for c in (cand, cand.replace(" _ ", " & "), cand.replace("_", "&")):
            if c in roms:
                return "exact", [c]
        for c in (cand, cand.replace(" _ ", " & "), cand.replace("_", "&")):
            if loose(c) in by_loose:
                return "revision", by_loose[loose(c)]
        want = regions(cand)
        for c in (cand, cand.replace(" _ ", " & "), cand.replace("_", "&")):
            hit = [n for n in by_title.get(title_only(c), []) if not variant(n) and
                   (not want or "World" in want or "World" in regions(n) or want & regions(n))]
            if hit:
                return "region", hit
        return None, []

    games, matched, unmatched, skipped = {}, [], [], 0
    for d in dirs:
        for f in sorted(os.listdir(d)):
            if not f.endswith(".cht"):
                continue
            base = TAGS.sub("", f[:-4]).strip()
            cheats = cht_cheats(os.path.join(d, f))
            good = []
            for desc, code in cheats:
                c = parse_codes(code)
                if c is None:
                    skipped += 1
                else:
                    good.append((clean_name(desc), c[0], tuple(c[1])))
            if not good:
                continue
            how, names = find(base)
            if not names and " _ " in base:    # "A _ B (region)": the games A and B
                m = re.match(r"^(.*?)(\s*\([^)]*\).*)?$", base)
                words = m.group(1).split(" _ ")
                lead = words[0].rsplit(" ", 1)[0] + " " if " " in words[0] else ""
                tail = " " + words[-1].split(" ", 1)[1] if " " in words[-1] else ""
                for k, w in enumerate(words):
                    t = (w if k == 0 else lead + w.split(" ", 1)[0] if tail and k == len(words) - 1 else lead + w)
                    t = t + (tail if k < len(words) - 1 else "")
                    h, ns = find(t + (m.group(2) or ""))
                    if ns:
                        how, names = "split", sorted(set(names) | set(ns))
            if not names:
                unmatched.append((f, len(good)))
                continue
            matched.append((f, sorted(names), len(good), how))
            for n in names:
                g = games.setdefault(n, {})
                for name, ask, codes in good:
                    g.setdefault((ask, codes), name)
    n_dropped = 0
    for n in list(games):
        g = {}
        for code, name in games[n].items():
            text = " + ".join(c.hex().upper() for c in code[1])
            if any((k[0], k[1], text) in dropped for k in roms[n]):
                n_dropped += 1
            else:
                g[code] = name
        games[n] = g
        if not g:
            del games[n]
    by_list = {}
    for n, g in games.items():
        by_list.setdefault(tuple(g.items()), []).append(n)
    lines = ["# Cheats for Satoru's built-in table, made by tools/cheatdb.py libretro from the .cht files of",
             "# libretro-database (https://github.com/libretro/libretro-database, CC BY-SA 4.0).", ""]
    for cheats, names in sorted(by_list.items(), key=lambda x: sorted(x[1])[0]):
        lines += ["[@%08X:%04X] %s" % (k[0], k[1], n) for n in sorted(names) for k in roms[n]]
        for (ask, codes), name in cheats:
            lines.append("%s = %s" % (name, " + ".join(c.hex().upper()[:2] + ("??" if ask else c.hex().upper()[2:4]) + c.hex().upper()[4:] for c in codes)))
        lines.append("")
    open(out, "w", encoding="utf-8").write("\n".join(lines))
    with_cheats = len(games)
    if drop:
        print("%d cheats left out by %s (%d lines)" % (n_dropped, drop, len(dropped)))
    print("%d ROMs in the list, %d with cheats; %d .cht files matched (%s), %d not; %d codes of other kinds left out"
          % (len(roms), with_cheats, len(matched), ", ".join("%d %s" % (sum(1 for m in matched if m[3] == h), h)
             for h in ("exact", "revision", "region", "split")), len(unmatched), skipped))
    if report:
        with open(report, "w", encoding="utf-8") as r:
            r.write("# left out: their key is another game's too\n" + "".join(n + "\n" for n in shared))
            r.write("# not matched (file, cheats)\n" + "".join("%s\t%d\n" % u for u in unmatched))
            for how in ("region", "split", "revision", "exact"):
                r.write("# matched by %s (file, cheats, ROMs)\n" % how + "".join(
                    "%s\t%d\t%s\n" % (f, n, " | ".join(ns)) for f, ns, n, h in matched if h == how))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build"); b.add_argument("cheats"); b.add_argument("-o", "--out", required=True)
    i = sub.add_parser("image"); i.add_argument("--emu", required=True); i.add_argument("--cheats", required=True)
    i.add_argument("-o", "--out", required=True); i.add_argument("roms", nargs="+")
    t = sub.add_parser("keys"); t.add_argument("paths", nargs="+")
    l = sub.add_parser("libretro"); l.add_argument("dirs", nargs="+"); l.add_argument("--headers", required=True)
    l.add_argument("-o", "--out", required=True); l.add_argument("--report"); l.add_argument("--drop")
    a = ap.parse_args()
    if a.cmd == "keys":
        files = []
        for p in a.paths:
            files += [os.path.join(d, f) for d, _, fs in os.walk(p) for f in sorted(fs)] if os.path.isdir(p) else [p]
        for f in files:
            if f.lower().endswith((".gb", ".gbc", ".sgb")):
                data = open(f, "rb").read(0x4200)
                h = rom_header(data)
                if h:
                    off = 0 if data[0x104:0x108] == b"\xCE\xED\x66\x66" else 0x200
                    print("[@%08X:%04X] %s" % (key_of(h), sum(data[off:off + 0x4000]) & 0xFFFF, os.path.basename(f)))
        return
    if a.cmd == "libretro":
        return libretro(a.dirs, a.headers, a.out, a.report, a.drop)
    table, notes, games, cheats = build(open(a.cheats, encoding="utf-8").read())
    for n in notes[:20]:
        print("note:", n, file=sys.stderr)
    if len(notes) > 20:
        print("note: ... and %d more" % (len(notes) - 20), file=sys.stderr)
    print("%d games, %d cheats, %d bytes" % (games, cheats, len(table)))
    if a.cmd == "build":
        open(a.out, "wb").write(table)
    else:
        emu = open(a.emu, "rb").read()
        if len(emu) % 4:
            sys.exit("the emulator's size is not a multiple of 4")
        open(a.out, "wb").write(emu + table + b"".join(open(r, "rb").read() for r in a.roms))


if __name__ == "__main__":
    main()
