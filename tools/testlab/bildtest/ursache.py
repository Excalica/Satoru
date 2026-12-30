#!/usr/bin/env python3
"""ursache.py [options of bildtest.py] --schalter LIESMICH.md NUMBER ART GB-FRAME: which step of the test build makes a finding? Runs the game to that GB frame with every switch of the table in the build's LIESMICH.md
("| step | ROM address | file offset | old | new | ..."), one at a time, and counts the points that differ there from the reference (Satoru without hurry; ART: normal, rahmen, voll)"""
import argparse, os, re, sys
import numpy as np
HIER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HIER)
import lauf as L, urteil as U, plan, bildtest as T
q = argparse.ArgumentParser(); a = q.add_argument; a('--bau', required=True); a('--roms', required=True); a('--liste'); a('--plaene', required=True); a('--schalter', required=True); a('nr', type=int); a('art'); a('gb', type=int); a('--breite', type=int, default=12, help='so viele GB-Bilder ab dort'); o = q.parse_args(); o.nummern, o.teil, o.probe = str(o.nr), None, None
(nr, rom, name), = T.spiele(o); D = open(rom, 'rb').read(); k = plan.tasten(plan.plaene(o.plaene), D) or []; typ = L.modell(D); tab = None if typ == 'CGB' else L.grautafel(); art = T.ARTEN[o.art][0]; von, bis = o.gb, o.gb + o.breite; B = L.Bau(o.bau)
I, K, st = L.satoru(B, rom, k, von, bis, 'normal', True, eigen=True); M, _ = L.vorlage(rom, typ, k, max(0, von - 15), bis + 8, ohne=('',)); soll = [K[''], K['ende'], M['']]; [U.umfaerben(x, tab) for x in soll if len(x.pix)]
def falsch(bau):
    E = U.umfaerben(L.satoru(bau, rom, k, von, bis, art, True)[0], tab); n = []
    for t in range(len(E.g)):
        p = E.bild(t); best = 23040
        for x in soll:
            if len(x.pix): i, j = np.searchsorted(x.g, E.g[t] - 6), np.searchsorted(x.g, E.g[t] + 4); c = np.unique(x.nr[i:j]); c = c[c < len(x.pix)]; best = min([best] + [int((x.pix[q] != p).sum()) for q in c])
        n.append(best)
    return sum(n) / max(1, len(n)), len(n), sum(1 for x in n if x)
g = falsch(B); print('%d %s, %s ab GB %d: im Mittel %.0f falsche Punkte je Bild, %d von %d Bildern' % (nr, name, o.art, o.gb, g[0], g[2], g[1])); S = []
for l in open(o.schalter, encoding='utf-8'):
    c = [x.strip() for x in l.strip().strip('|').split('|')]
    if len(c) >= 5 and re.fullmatch(r'0x[0-9A-Fa-f]{6}', c[2]) and re.fullmatch(r'[0-9A-Fa-f]{8}', c[3]) and re.fullmatch(r'[0-9A-Fa-f]{8}', c[4]): S.append((c[0], int(c[2], 16), bytes.fromhex(c[3])[::-1], bytes.fromhex(c[4])[::-1]))
for n, w, alt, neu in S:
    b = L.Bau(o.bau)
    if b.roh[w:w + 4] != alt: print('  %-44s passt nicht zu diesem Bau' % n); continue
    b.roh, b.ideal = b.roh[:w] + neu + b.roh[w + 4:], b.ideal[:w] + neu + b.ideal[w + 4:]
    try: x = falsch(b)
    except Exception as f: print('  %-44s %s' % (n, f)); continue
    if abs(x[0] - g[0]) > .05 * g[0] + 1: print('  %-44s %.0f Punkte, %d von %d Bildern%s' % (n, x[0], x[2], x[1], '   <== weg' if x[0] < .1 * g[0] else ''), flush=True)
print('%d Schalter geprüft' % len(S))
