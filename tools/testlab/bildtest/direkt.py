#!/usr/bin/env python3
"""direkt.py OUT NAME_A FILES_A... --gegen NAME_B FILES_B...: two builds side by side from runs of bildtest.py --direkt (what is on the screen at full speed), one or several with moved keys (--lage). A is the new build. OUT/DIREKT.md: the sums, the games that are worse
or better in most of the runs, and those with an error that stands for half a second or longer; OUT/spiele.tsv: every game. A game counts as worse only if it is in at least two thirds of the runs that both builds have: which frames are drawn changes with a few cycles, and single tears come and go with that"""
import sys, os, json, gzip, collections
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
W = json.load(open(H + '/ausnahmen.json', encoding='utf-8')); KEIN, BEKANNT = W['kein_fehler'], W['bekannt']
MOD = {'normal': 'Normalbild', 'rahmen': 'Normalbild mit Rahmen', 'voll': 'Vollbild', 'voll60': 'Vollbild, Rate 60'}
HARMLOS = 'Kacheln im laufenden Bild', 'Figur über der 10er', 'Fenster eine Zeile versetzt', 'Blende versetzt', 'wie mGBA'
MASS = [('falsch', 'falsche Bilder', 8), ('punkte', 'falsche Punkte', 4000), ('risse', 'Risse', 3), ('nachbar', 'falsche Bilder, Nachbarbilder zugelassen', 8), ('grenze', 'Grenzbilder zu lange', 8)]      # (a run with this much more is worse)
def lade(F):
    R = {}
    for p in F:
        for l in (gzip.open if p.endswith('.gz') else open)(p, 'rt', encoding='utf-8'):
            e = json.loads(l)
            if not e.get('fehler') and e.get('spiele', 1) == 1: R[e['nr'], e.get('lage', 0)] = e
    return R
def werte(e, m):
    g = e['genau'].get(m + ' direkt')
    if not g: return None
    F = [f for f in e['funde'] if f['vergleich'] == 'direkt' and f['modus'] == m]; n = e.get('nachbar', {}).get(m + ' direkt', [0]); z = (e.get('zu_lange') or {}).get(m, [0, 0, 0])
    st = max((f for f in F if not f['art'].startswith(HARMLOS) and f['laengstes'] >= 30), key=lambda f: f['punkte'] * f['laengstes'], default=None)
    return dict(falsch=g[1] - g[0], alle=g[1], punkte=sum(f['punkte'] * f['bilder'] for f in F), risse=e.get('risse', {}).get(m + ' direkt', [0])[0], nachbar=n[0], grenze=z[1], steht=st)
def main():
    a = sys.argv[1:]; O = a.pop(0); i = a.index('--gegen'); NA, FA, NB, FB = a[0], a[1:i], a[i + 1], a[i + 2:]; os.makedirs(O, exist_ok=True); EA, EB = lade(FA), lade(FB); K = sorted(set(EA) & set(EB)); za = lambda x: '{:,}'.format(round(x)).replace(',', '.')
    N = sorted({n for n, _ in K}); L = collections.defaultdict(list); [L[n].append(l) for n, l in K]; T = ['# Im echten Tempo: %s gegen %s' % (NA, NB), '', '%s Spiele, %d Tastenlage%s, %s gemeinsame Läufe. Gezählt ist, was auf dem Schirm steht, gegen die Vorlage aus demselben Lauf.' % (za(len(N)), len({l for _, l in K}), 'n' * (len({l for _, l in K}) > 1), za(len(K))), '']
    aus = open(O + '/spiele.tsv', 'w', encoding='utf-8'); aus.write('Nr\tSpiel\tSystem\tBildart\tLagen\tGBA-Bilder %s\t%s\t' % (NA, NB) + '\t'.join('%s %s\t%s' % (t, NA, NB) for _, t, _ in MASS) + '\tsteht am laengsten %s\tPunkte\tFehler\tGB-Bild\t%s\n' % (NA, NB))
    for m in MOD:
        D = {}
        for n in N:
            x = [(werte(EA[n, l], m), werte(EB[n, l], m)) for l in L[n]]; x = [q for q in x if None not in q]
            if x: D[n] = x
        if not D: continue
        S = lambda k, j: sum(q[j][k] for x in D.values() for q in x); T += ['## ' + MOD[m], '', '| | %s | %s |' % (NA, NB), '|---|--:|--:|'] + ['| %s | %s | %s |' % (t, za(S(k, 0)), za(S(k, 1))) for k, t, _ in MASS if S(k, 0) or S(k, 1)] + ['| genau richtige Bilder | %s | %s |' % tuple(('%.2f %%' % (100 - 100 * S('falsch', j) / S('alle', j))).replace('.', ',') for j in (0, 1))]
        G_ = [(sum(q[0]['alle'] for q in x), sum(q[1]['alle'] for q in x), sum(EA[n, l]['bis'] - EA[n, l]['von'] + 1 for l in L[n]), n) for n, x in D.items()]; tempo = lambda j: 100 * sum(min(1, g[2] / g[j]) for g in G_) / len(G_); T += ['| Tempo (GB-Bilder je GBA-Bild), im Mittel der Spiele | %s | %s |' % tuple(('%.3f %%' % tempo(j)).replace('.', ',') for j in (0, 1)), '| GBA-Bilder zusammen | %s | %s |' % tuple(za(sum(g[j] for g in G_)) for j in (0, 1))]
        steht = {j: [n for n, x in D.items() if 2 * sum(1 for q in x if q[j]['steht'] and q[j]['steht']['punkte'] >= 100) > len(x) and not (KEIN.get(str(n)) or KEIN.get('%d/%s' % (n, m)))] for j in (0, 1)}; T += ['| Spiele, in denen ein Fehler ab 100 Punkten eine halbe Sekunde oder länger steht | %d | %d |' % (len(steht[0]), len(steht[1])), '']
        for w, s in (('Schlechter', 1), ('Besser', -1)):
            Z = []
            for n, x in D.items():
                for k, t, g in MASS:
                    d = [s * (q[0][k] - q[1][k]) for q in x]
                    if 3 * sum(1 for v in d if v > 0) >= 2 * len(d) and sum(d) >= g * len(d) and sum(d) >= .1 * sum(q[1 if s > 0 else 0][k] for q in x): Z.append((sum(d) / g / len(d), n, t, sum(q[1][k] for q in x), sum(q[0][k] for q in x), sum(1 for v in d if v > 0), len(d)))
            G = {}
            for q in sorted(Z, reverse=True): G.setdefault(q[1], []).append(q)
            T += ['**%s in mindestens zwei Dritteln der Läufe: %d Spiele.**' % (w, len(G)), '']
            if G: T += ['| Nr | Spiel | was | %s | %s | in |' % (NB, NA), '|--:|---|---|--:|--:|--:|'] + ['| %d | %s | %s | %s | %s | %d von %d |' % (n, next(e['name'] for (a_, _), e in EA.items() if a_ == n)[:44], q[2], za(q[3]), za(q[4]), q[5], q[6]) for n, Q in list(G.items())[:60] for q in Q[:2]] + ['']
        for w, s in (('Langsamer', 1), ('Schneller', -1)):
            Z = sorted(((s * (g[0] / g[1] - 1), g) for g in G_ if s * (g[0] / g[1] - 1) > .003 and 3 * sum(1 for q in D[g[3]] if s * (q[0]['alle'] - q[1]['alle']) > 0) >= 2 * len(D[g[3]])), reverse=True); T += ['**%s um mehr als 0,3 %% in mindestens zwei Dritteln der Läufe: %d Spiele.** %s' % (w, len(Z), ', '.join('%d (%+.1f %%, Tempo %.1f)' % (g[3], 100 * (g[0] / g[1] - 1), 100 * min(1, g[2] / g[0])) for _, g in Z[:40]).replace('.', ',')), '']
        neu = sorted(set(steht[0]) - set(steht[1])); T += ['Ein stehender Fehler ist **neu** in: %s.' % (', '.join(map(str, neu)) or 'keinem Spiel'), 'Weg ist einer in: %s.' % (', '.join(map(str, sorted(set(steht[1]) - set(steht[0])))) or 'keinem Spiel'), '']
        for n, x in D.items():
            e = EA[n, L[n][0]]; f = max((q[0]['steht'] for q in x if q[0]['steht']), key=lambda f: f['punkte'] * f['laengstes'], default=None); g = max((q[1]['steht'] for q in x if q[1]['steht']), key=lambda f: f['punkte'] * f['laengstes'], default=None)
            aus.write('\t'.join(map(str, [n, e['name'], e.get('typ', ''), MOD[m], len(x), sum(q[0]['alle'] for q in x), sum(q[1]['alle'] for q in x)] + [sum(q[j][k] for q in x) for k, _, _ in MASS for j in (0, 1)] + ([f['laengstes'], f['punkte'], f['art'], f['gb'][0][0]] if f else ['', '', '', '']) + [g['laengstes'] if g else ''])) + '\n')
    aus.close(); open(O + '/DIREKT.md', 'w', encoding='utf-8').write('\n'.join(T) + '\n'); print('\n'.join(T))
if __name__ == '__main__': main()
