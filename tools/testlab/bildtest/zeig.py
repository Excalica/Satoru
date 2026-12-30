#!/usr/bin/env python3
"""zeig.py [options of bildtest.py] NUMBER ART GB-FRAME [N]: for N GBA frames around a GB frame: which GB picture every line comes from, and the pictures side by side (Satoru above, the reference below). ART: normal, rahmen, voll, voll60; with "ideal" behind it (voll-ideal): Satoru without hurry"""
import argparse, os, sys
import numpy as np
from PIL import Image
HIER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HIER)
import lauf as L, urteil as U, plan, bildtest as T
q = argparse.ArgumentParser(); a = q.add_argument; a('--bau', required=True); a('--roms', required=True); a('--liste'); a('--plaene', required=True); a('--aus', default='zeig.png'); a('nr', type=int); a('art'); a('gb', type=int); a('n', type=int, nargs='?', default=8); o = q.parse_args(); o.nummern, o.teil, o.probe = str(o.nr), None, None
(nr, rom, name), = T.spiele(o); D = open(rom, 'rb').read(); k = plan.tasten(plan.plaene(o.plaene), D) or []; typ = L.modell(D); B = L.Bau(o.bau); tab = None if typ == 'CGB' else L.grautafel(); art, ideal = o.art.replace('-ideal', ''), 'ideal' in o.art; m, rate = T.ARTEN[art]
von, bis = max(200, o.gb - 24), o.gb + 16; I, K, st = L.satoru(B, rom, k, von, bis, 'normal', True, eigen=True); E = L.satoru(B, rom, k, von, bis, m, ideal, rate)[0]; r = K['']; [U.umfaerben(b, tab) for b in (E, r)]
w = [t for t in range(len(E.g)) if E.g[t] >= o.gb - o.n // 3][:o.n]; print(nr, name, typ, o.art)
for t in w:
    p = E.bild(t); Z = [{int(r.g[i]) for i in range(len(r.g)) if (r.bild(i)[y] == p[y]).all()} for y in range(144)]; out = []; y = 0
    while y < 144:
        c = set(Z[y]); z = y + 1
        while z < 144 and (c & Z[z] or not Z[z] and not c): c = (c & Z[z]) if Z[z] else c; z += 1
        out.append('%d-%d:%s' % (y, z - 1, ('%d..%d' % (min(c), max(c)) if len(c) > 1 else str(min(c))) if c else 'nirgends')); y = z
    print('GBA-Bild %4d, GB-Zaehler %d, Zeilen aus GB-Bild: %s' % (t, E.g[t], ' '.join(out[:16]) + (' ...' if len(out) > 16 else '')))
def soll(t): i = min(range(len(r.g)), key=lambda i: (int((r.bild(i) != E.bild(t)).sum()), abs(int(r.g[i]) - int(E.g[t])))); return r.bild(i)
reihen = []
for i in range(0, len(w), 4):
    for f in (lambda t: U.rgb(E.bild(t)), lambda t: U.rgb(soll(t))): x = np.concatenate([np.pad(f(t), ((0, 2), (0, 4), (0, 0)), constant_values=255) for t in w[i:i + 4]], 1); reihen.append(np.pad(x, ((0, 0), (0, 656 - x.shape[1]), (0, 0)), constant_values=255))
g = np.concatenate(reihen); Image.fromarray(g).resize((g.shape[1] * 2, g.shape[0] * 2), 0).save(o.aus); print('->', o.aus)
