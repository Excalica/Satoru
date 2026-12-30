#!/usr/bin/env python3
"""abstandtest.py: Vollbild, wie gleichmaessig wird gezeichnet?
Zaehlt die GB-Bilder zwischen zwei gezeichneten (FS_STAMP) und vergleicht zwei Bauten. Braucht harness.py und gbaharness aus tools/gbtest.
  abstandtest.py --gbtest DIR --alt GBA ELF --neu GBA ELF --roms LISTE [--von 1500 --bis 2600] [--rate 0] [--lagen 0,5,13] [--kerne 3] [--tasten MODUL]
LISTE: eine ROM je Zeile. MODUL: Python-Datei mit tasten(pfad) -> [(GB-Bild, Tasten hex als Zahl)], sonst Start und A im Wechsel.
Je Spiel eine Zeile, am Ende die auffaelligen (--schwelle, --tempo in Prozent):
  Stufe 1, eine Lage: 5 % weniger gezeichnete Bilder oder 1 % mehr GBA-Bilder (langsamer). Findet auch Zufall, dafuer ist Stufe 2 da.
  Stufe 2, acht Lagen (--lagen 0,3,7,11,17,23,31,41): dasselbe im Mittel, und in mindestens sechs von acht Lagen schlechter.
  Feste Rate (--rate 1 = 60, 2 = 30): andere Abstaende."""
import argparse, collections, concurrent.futures as cf, importlib.util, os, sys, tempfile
p = argparse.ArgumentParser(); p.add_argument("--gbtest", required=True); p.add_argument("--alt", nargs=2, required=True); p.add_argument("--neu", nargs=2, required=True); p.add_argument("--roms", required=True)
p.add_argument("--von", type=int, default=1500); p.add_argument("--bis", type=int, default=2600); p.add_argument("--rate", type=int, default=0); p.add_argument("--lagen", default="0"); p.add_argument("--kerne", type=int, default=3); p.add_argument("--tasten"); p.add_argument("--schwelle", type=float, default=5); p.add_argument("--tempo", type=float, default=1)
a = p.parse_args(); sys.path.insert(0, a.gbtest)
from harness import Harness, Satoru, symbols
SY = {b: symbols(b[1]) for b in (tuple(a.alt), tuple(a.neu))}
if a.tasten:
    s = importlib.util.spec_from_file_location("tasten_modul", a.tasten); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); tasten = m.tasten
else:
    tasten = lambda rom: [(t + d, k if d == 0 else 0) for i, t in enumerate(range(300, 20000, 90)) for d, k in ((0, (8, 1, 1, 16)[i % 4]), (8, 0))]
def eins(j):
    rom, bau, lage = j; Y = SY[bau]; f = tempfile.NamedTemporaryFile(suffix=".gba", dir="/dev/shm" if os.path.isdir("/dev/shm") else None, delete=False)
    try:
        f.write(open(bau[0], "rb").read() + open(rom, "rb").read()); f.close(); h = Harness(f.name, sram_kb=64); g = Satoru(h, Y); g.boot(); h.write(Y["stretchmode"], b"\1"); h.write(Y["fs_rate"], bytes([a.rate]))
        K = sorted((t + lage if t > 800 else t, k) for t, k in tasten(rom)); A = Y["FS_STATE"] + Y["FS_STAMP"]; D = []; alt = None; n = grenze = 0; start = None
        while True:
            b = g.gb_frame()
            if b >= a.bis or grenze > 4 * a.bis: break
            while K and K[0][0] <= b: h.cmd("keys %x" % K.pop(0)[1])
            h.frames(1); grenze += 1
            if b < a.von: continue
            n += 1; s = h.u32(A) >> 12
            if alt is not None and s != alt: D.append((s - alt) & 0xFFFFF)
            alt = s
        h.close(); return n, len(D), collections.Counter(D).most_common(5)
    except Exception as e: return repr(e)[:80]
    finally: os.path.exists(f.name) and os.remove(f.name)
if __name__ == "__main__":
    R = [x.strip() for x in open(a.roms) if x.strip()]; L = [int(x) for x in a.lagen.split(",")]; B = [tuple(a.alt), tuple(a.neu)]; schlecht = []
    with cf.ProcessPoolExecutor(a.kerne) as ex:
        F = [(r, [[ex.submit(eins, (r, b, l)) for l in L] for b in B]) for r in R]
        for r, (x, y) in F:
            x = [q.result() for q in x]; y = [q.result() for q in y]; name = os.path.basename(r)[:44]
            if any(isinstance(q, str) for q in x + y): print(name, "| FEHLER", [q for q in x + y if isinstance(q, str)][:1], flush=True); continue
            z = [sum(q[1] for q in w) / len(w) for w in (x, y)]; t = [sum(q[0] for q in w) / len(w) for w in (x, y)]
            w = max(1, len(L) * 3 // 4); weniger = sum(j[1] < i[1] for i, j in zip(x, y)); laenger = sum(j[0] > i[0] for i, j in zip(x, y))
            m = (z[1] < z[0] * (1 - a.schwelle / 100) and weniger >= w) or (t[1] > t[0] * (1 + a.tempo / 100) and laenger >= w) or (a.rate and [q[2] for q in x] != [q[2] for q in y])
            zeile = "%s | gezeichnet %.0f -> %.0f | GBA-Bilder %.0f -> %.0f | weniger in %d, langsamer in %d von %d Lagen | Abstaende alt %s neu %s%s" % (name, z[0], z[1], t[0], t[1], weniger, laenger, len(L), x[0][2], y[0][2], " | AUFFAELLIG" if m else ""); print(zeile, flush=True); m and schlecht.append(zeile)
    print("\n%d Spiele, auffaellig %d" % (len(R), len(schlecht))); print("\n".join(schlecht))
