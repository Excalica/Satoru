#!/usr/bin/env python3
"""romliste.py SPIELE AUS.tsv: ordnet die eigenen Spiele (Ordner SPIELE) ueber ihre SHA-1 den Nummern der Werkzeuge zu.
Schreibt eine Zeile je gefundenem Spiel: Nummer, SHA-1, Bytes, Pfad unter SPIELE. Spiele, die nicht in nummern.tsv.gz stehen, bekommen Nummern ab 9001."""
import sys, os, gzip, hashlib
from concurrent.futures import ThreadPoolExecutor
if len(sys.argv) != 3: sys.exit(__doc__)
S, AUS = sys.argv[1:]; HIER = os.path.dirname(os.path.abspath(__file__))
N = {s: int(n) for n, s, _ in (l.rstrip('\n').split('\t') for l in list(gzip.open(HIER + '/nummern.tsv.gz', 'rt'))[1:])}
D = sorted(os.path.join(d, f) for d, _, fs in os.walk(S) for f in fs if f.lower().endswith(('.gb', '.gbc', '.sgb')))
def eins(p):
    with open(p, 'rb') as h: b = h.read()
    return hashlib.sha1(b).hexdigest(), len(b), os.path.relpath(p, S)
Z = {}; frei = 9001
with ThreadPoolExecutor(4) as x:
    for s, n, p in x.map(eins, D):
        if s in N: Z.setdefault(N[s], (s, n, p))
        else: Z[frei] = (s, n, p); frei += 1
with open(AUS, 'w', encoding='utf-8') as h:
    h.write('index\tsha1\tbytes\tpfad\n')
    for k in sorted(Z): h.write('%d\t%s\t%d\t%s\n' % ((k,) + Z[k]))
print('%d Dateien, %d mit bekannter Nummer, %d neu' % (len(D), sum(k < 9001 for k in Z), frei - 9001))
