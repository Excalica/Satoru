#!/usr/bin/env python3
"""stehend.py NEU [NEU2 ...] --gegen ALT [ALT2 ...] [--lang 30] [--punkte 3]: Fehler, die im neuen Bau lange stehen und im alten nicht. Liest nur ergebnis.jsonl(.gz) von bildtest.py --direkt und rechnet nichts neu (Sekunden).
Zeigt auch, was direkt.py als harmlos weglaesst ("Fenster eine Zeile versetzt": 1855 NBA Live 96) und was wenige Punkte hat (2285 Qix Adventure: nur die oberste Bildzeile).
Mehrere Dateien: verschiedene Tastenlagen. "in 2 von 3": in so vielen Lagen des neuen Baus. Aus dem alten Bau zaehlt jede Lage.
BLINK?: Stueck aus anderem Bild oder falscher Hintergrund mit Figuren an der Stelle, oft nur Blinkfiguren, die Satoru zusammen zeigt: mit blinkfiguren.py pruefen"""
import sys, json, gzip
def lade(p): return [e for e in map(json.loads, (gzip.open if p.endswith('.gz') else open)(p, 'rt', encoding='utf-8')) if not e.get('fehler')]
def zahl(a, n, v):
    if n in a: i = a.index(n); v = int(a[i + 1]); del a[i:i + 2]
    return v
a = sys.argv[1:]; LANG = zahl(a, '--lang', 30); PKT = zahl(a, '--punkte', 3); i = a.index('--gegen'); NEU, ALT = [lade(p) for p in a[:i]], [lade(p) for p in a[i + 1:]]
def stehende(e, lang): return [f for f in e.get('funde', ()) if f['vergleich'] == 'direkt' and f['laengstes'] >= lang and f['punkte'] >= PKT]
B = {}
for D in ALT:
    for e in D: B.setdefault(e['nr'], []).extend(stehende(e, LANG * 2 // 3))
hat = {e['nr'] for D in ALT for e in D}; T = {}
def gleich(x, y): return x['modus'] == y['modus'] and x['art'] == y['art'] and x['zeilen'][0] <= y['zeilen'][1] + 8 and y['zeilen'][0] <= x['zeilen'][1] + 8 and x['spalten'][0] <= y['spalten'][1] + 8 and y['spalten'][0] <= x['spalten'][1] + 8
for l, D in enumerate(NEU):
    for e in D:
        if e['nr'] not in hat: continue
        for f in stehende(e, LANG):
            if any(gleich(f, g) for g in B.get(e['nr'], ())): continue
            t = next((t for t in T.get(e['nr'], ()) if gleich(t[0], f)), None)
            if t: t[1].add(l); t[0] = max(t[0], f, key=lambda q: q['laengstes'])
            else: T.setdefault(e['nr'], []).append([f, {l}, e['name']])
Z = [(n, *t) for n, L in T.items() for t in L]; Z.sort(key=lambda z: (z[1]['modus'], z[1]['figuren'] > 0 and z[1]['art'].startswith(('Stück', 'Hintergrund')), -z[1]['laengstes'] * min(z[1]['punkte'], 300)))
print('%d stehende Fehler ab %d GBA-Bildern, die der alte Bau dort nicht hat, in %d Spielen' % (len(Z), LANG, len(T)))
for n, f, L, name in Z:
    r = f['zeilen']; g = max(f['gb'], key=lambda q: q[1]); w = ' NUR OBERSTE ZEILE' if r[1] == 0 else ' NUR UNTERSTE ZEILE' if r[0] == 143 else ''
    print('%-6s %4d %-34s %3d Bilder ab GB %d, %d Punkte, Zeilen %d-%d, Spalten %d-%d: %s%s%s%s' % (f['modus'], n, name[:34], f['laengstes'], g[0], f['punkte'], *r, *f['spalten'], f['art'], w, ' BLINK?' * (f['figuren'] > 0 and f['art'].startswith(('Stück', 'Hintergrund'))), ', in %d von %d' % (len(L), len(NEU)) if len(NEU) > 1 else ''))
