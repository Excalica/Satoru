#!/usr/bin/env python3
"""lauf3.py OUT NAME_A FILES_A... --gegen NAME_B FILES_B...: the cleaned list of a run of bildtest.py over the whole library, two builds side by side: OUT/LISTE.md, stehende_fehler.tsv (half a second or longer
in A), rueckschritte.tsv (A worse than B), behoben.tsv (B worse than A), verdacht.tsv. FILES: ergebnis_*.jsonl(.gz). What is no error of the emulator is left out: files with several games, games that take another
way, single pictures, lines the test itself cannot place, and the games in ausnahmen.json ("kein_fehler": nr or nr/voll -> why). "bekannt" there: nr -> what is known about an error that stays"""
import sys, os, json, collections
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import auswertung as A
MEHR = {845, 1549, 1550, 1551, 1552, 1720, 2558, 2805}
W = json.load(open(H + '/ausnahmen.json', encoding='utf-8')); KEIN = W['kein_fehler']; BEKANNT = W['bekannt']; ABLAUF = set(W['anderer_ablauf'])
MOD = {'normal': 'Normalbild', 'rahmen': 'Normalbild mit Rahmen', 'voll': 'Vollbild'}
STUFE = ('fehlerfrei', 'blitzt 1 bis 3 Bilder auf', 'steht 4 bis 29 Bilder', 'steht mindestens eine halbe Sekunde')
KOPF = 'Nr\tSpiel\tSystem\tBildart\tlaengstes (Bilder am Stueck)\tFehler\tZeilen\tab GB-Bild\tPunkte'
warum = lambda n, m: KEIN.get(str(n)) or KEIN.get('%d/%s' % (n, m)) or ''
def offen(e):
    if e['nr'] in MEHR or e.get('fehler') or e.get('spiele', 1) > 1 or e.get('vorlage'): return []
    v = e.get('versatz') or {}; vi = v.get('voll ideal') or v.get('voll') or 0; vi = vi if isinstance(vi, (int, float)) else (vi[0] if vi else 0)
    alle = ((e.get('genau') or {}).get('voll') or [0, 1])[1] or 1; R = []
    for f in e.get('funde', ()):
        if f['vergleich'] != 'dauerhaft' or f['schwere'] == 'klein' or f['modus'] not in MOD or f['art'].startswith(A.EIGEN) or warum(e['nr'], f['modus']): continue
        if f['modus'] != 'normal' and vi > alle * .3 or f['zeilen'][0] == f['zeilen'][1] or f['laengstes'] <= 1 and f['bilder'] <= 3: continue
        R.append(f)
    return R
def stand(e):            # screen mode -> (step 0-3, weight, heaviest finding)
    S = {}
    for f in offen(e):
        l = f['laengstes']; s = 3 if l >= 30 else 2 if l >= 4 else 1; g = f['punkte'] * min(600, l); a = S.get(f['modus'], (0, 0, None))
        S[f['modus']] = max(a[0], s), max(a[1], g), f if g > a[1] else a[2]
    return S
def menge(e, m): return sum(f.get('gesamt', f)['punkte'] * f.get('gesamt', f)['bilder'] for f in e.get('funde', ()) if f['vergleich'] == 'dauerhaft' and f['modus'] == m and not f['art'].startswith(A.EIGEN))      # all that is wrong in this mode
def genau(e, m): g = (e.get('genau') or {}).get(m); return 100 * g[0] / g[1] if g and g[1] else None
def verdacht(e): return [] if warum(e['nr'], 'normal') else [f for f in e.get('funde', ()) if f['vergleich'] == 'verdacht' and f['schwere'] != 'klein']
def main():
    a = sys.argv[1:]; O = a.pop(0); i = a.index('--gegen'); NA, FA, NB, FB = a[0], a[1:i], a[i + 1], a[i + 2:]; os.makedirs(O, exist_ok=True)
    EA, EB = ({e['nr']: e for e in A.lade(F)} for F in (FA, FB)); beide = [n for n in sorted(set(EA) & set(EB)) if not EA[n].get('fehler') and not EB[n].get('fehler') and EA[n].get('spiele', 1) == 1 and n not in MEHR]
    SA, SB = {n: stand(EA[n]) for n in beide}, {n: stand(EB[n]) for n in beide}; za = lambda x: '{:,}'.format(x).replace(',', '.')
    T = ['# Bildtest, Lauf 3: %s gegen %s' % (NA, NB), '', '%s Spiele, für die beide Ergebnisse vorliegen. Sprachfassungen zählen einzeln.' % za(len(beide)), '', '| | ' + ' | '.join('%s, %s' % (MOD[m], x) for m in ('normal', 'voll') for x in (NA, NB)) + ' |', '|---|' + '--:|' * 4]
    for s in range(4):
        x = 'fehlerfrei oder nur Kleinigkeiten' if not s else 'ein Fehler ' + STUFE[s]
        T.append('| %s | ' % ('**%s**' % x if s == 3 else x) + ' | '.join(za(sum(1 for n in beide if S[n].get(m, (0,))[0] == s)) for m in ('normal', 'voll') for S in (SA, SB)) + ' |')
    st = lambda S: sum(1 for n in beide if any(x[0] == 3 for x in S[n].values())); T += ['', '**Ein Fehler steht mindestens eine halbe Sekunde, in einer der Bildarten: %s %s Spiele, %s %s.**' % (NA, za(st(SA)), NB, za(st(SB))), '']
    for m in ('normal', 'voll'):
        P = lambda x: [q for q in ((genau(EA[n], m + x), genau(EB[n], m + x)) for n in beide if n not in ABLAUF) if None not in q]; mi = lambda L, k: sum(x[k] for x in L) / len(L); q, r = P(''), P(' echt')
        if q: T.append(('- %s, genau richtige Bilder im Mittel: ohne Eile %.1f %% gegen %.1f %%%s' % (MOD[m], mi(q, 0), mi(q, 1), ', im echten Tempo %.1f %% gegen %.1f %%' % (mi(r, 0), mi(r, 1)) if r else '')).replace('.', ','))
    def zeile(n, m, f, l, *x):
        o = ('%d-%d' % tuple(f['zeilen']), f['gb'][0][0] if f['gb'] else '', f['punkte']) if f else ('', '', '')
        return '\t'.join(map(str, (n, EA[n]['name'], EA[n].get('typ', ''), MOD[m], l, A.ursache(f)[0] if f else '', *o, *x)))
    steht = sorted(((SA[n][m][1], n, m) for n in beide for m in SA[n] if SA[n][m][0] == 3), reverse=True); schlecht, gut = [], []
    for n in beide:
        for m in set(SA[n]) | set(SB[n]):
            x, y = SA[n].get(m, (0, 0, None)), SB[n].get(m, (0, 0, None)); q = abs(x[1] - y[1]), n, m, x, y
            a_, b_ = menge(EA[n], m), menge(EB[n], m)      # (the same error may only be sorted into other findings: then the sum of all is about the same)
            if (x[0] > y[0] or x[0] == y[0] == 3 and x[1] > 1.5 * y[1] + 3000) and a_ > 1.25 * b_ + 300: schlecht.append(q)
            elif (x[0] < y[0] or x[0] == y[0] == 3 and y[1] > 1.5 * x[1] + 3000) and b_ > 1.25 * a_ + 300: gut.append(q)
    with open(O + '/stehende_fehler.tsv', 'w', encoding='utf-8') as o:
        o.write(KOPF + '\t%s\tbekannt\n' % NB)
        for _, n, m in steht: o.write(zeile(n, m, SA[n][m][2], SA[n][m][2]['laengstes'], STUFE[SB[n].get(m, (0,))[0]], BEKANNT.get(str(n), '')) + '\n')
    for name, L, w in (('rueckschritte', schlecht, 0), ('behoben', gut, 1)):
        with open(O + '/%s.tsv' % name, 'w', encoding='utf-8') as o:
            o.write(KOPF + '\t%s\t%s\tbekannt\n' % (NA, NB))
            for _, n, m, x, y in sorted(L, key=lambda q: -q[0]): o.write(zeile(n, m, (x, y)[w][2], (x, y)[w][2]['laengstes'], STUFE[x[0]], STUFE[y[0]], BEKANNT.get(str(n), '')) + '\n')
    kl = lambda L, s: len({n for _, n, m, x, y in L if s(x[0], y[0])}); T += ['', '## Was hat sich geändert?', '', '| | Spiele |', '|---|--:|', '| ein stehender Fehler ist weg oder viel kleiner | %d |' % kl(gut, lambda x, y: y == 3), '| ein kürzerer Fehler ist weg | %d |' % kl(gut, lambda x, y: y < 3),
        '| **ein stehender Fehler ist neu oder viel größer** | **%d** |' % kl(schlecht, lambda x, y: x == 3), '| ein kürzerer Fehler ist neu | %d |' % kl(schlecht, lambda x, y: x < 3)]
    U = collections.defaultdict(set); ord_ = [n for _, n, _ in steht]
    for _, n, m in steht: U[A.ursache(SA[n][m][2])[0] + (', nur im Vollbild' if m == 'voll' and SA[n].get('normal', (0,))[0] < 3 else '')].add(n)
    T += ['', '## Ursachen der stehenden Fehler in %s' % NA, '', '| Ursache | Spiele | die schwersten zuerst |', '|---|--:|---|']
    for u, N in sorted(U.items(), key=lambda x: -len(x[1])): T.append('| %s | %d | %s |' % (u, len(N), ', '.join(map(str, sorted(N, key=ord_.index)[:12]))))
    VA, VB = ({n: verdacht(E[n]) for n in beide} for E in (EA, EB)); ja = lambda V: {n for n in V if V[n]}; a, b = ja(VA), ja(VB)
    T += ['', '## Verdacht, getrennt gezählt', '', 'Ein Verdacht heißt: mGBA zeigt an dieser Stelle Kacheln oder Figuren, die in Satorus Speicher fehlen. Meist läuft das Spiel dort nur etwas anders ab. In den Zahlen oben ist er nicht enthalten.', '',
        '- %s: %d Spiele, %s: %d Spiele, in beiden: %d.' % (NA, len(a), NB, len(b), len(a & b)), '- Nur in %s: %s.' % (NA, ', '.join(map(str, sorted(a - b))) or 'keins'), '- Nur in %s: %s.' % (NB, ', '.join(map(str, sorted(b - a))) or 'keins')]
    with open(O + '/verdacht.tsv', 'w', encoding='utf-8') as o:
        o.write(KOPF + '\tauch in %s\n' % NB)
        for n in sorted(a): o.write(zeile(n, 'normal', max(VA[n], key=lambda f: f['punkte'] * f['laengstes']), max(f['laengstes'] for f in VA[n]), 'ja' if n in b else 'nein') + '\n')
    k = sorted({int(x.split('/')[0]) for x in KEIN} & set(beide)); T += ['', '## Nicht mitgezählt', '', 'Kein Fehler des Emulators:', ''] + ['- %s: %s' % (g, ', '.join(str(n) for n in k if g == (KEIN.get(str(n)) or KEIN.get('%d/voll' % n)))) for g in sorted({KEIN.get(str(n)) or KEIN.get('%d/voll' % n) for n in k})]
    open(O + '/LISTE.md', 'w', encoding='utf-8').write('\n'.join(T) + '\n'); print('\n'.join(T)); print(len(schlecht), 'schlechter,', len(gut), 'besser')
if __name__ == '__main__': main()
