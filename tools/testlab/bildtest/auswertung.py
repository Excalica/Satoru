#!/usr/bin/env python3
"""auswertung.py OUT DIR [DIR ..] (or the files ergebnis*.jsonl, also .gz): puts the results of bildtest.py (the DIRs of all parts) together: OUT/bericht.md (what kinds there are, with how many games each: causes, not single cases; then the games), OUT/funde.tsv (every finding), OUT/spiele.tsv"""
import collections, gzip, json, os, sys
EIGEN = 'Figur über', 'Kacheln im', 'Blende versetzt', 'Fenster eine Zeile'; REIHE = {'groß': 0, 'mittel': 1, 'klein': 2}; WAS = {'dauerhaft': 'dauerhaft (Zeichnung selbst falsch)', 'kurz': 'kurz (nur mit echtem Tempo)', 'zeilen': 'Zeilenlage (gegen mGBAs eigenen Lauf)', 'verdacht': 'Verdacht auf verlorene Kacheln oder Sprites'}; BILD = {'normal übersetzt': 'Normalbild übersetzt', 'voll übersetzt': 'Vollbild übersetzt', 'voll60 übersetzt': 'Vollbild Rate 60 übersetzt', 'normal': 'Normalbild', 'rahmen': 'mit Rahmen', 'voll': 'Vollbild', 'voll60': 'Vollbild Rate 60'}
def form(f):
    h, b = f['zeilen'][1] - f['zeilen'][0] + 1, f['spalten'][1] - f['spalten'][0] + 1
    return 'ganzes Bild' if h > 100 and b > 110 else 'eine Zeile' if h <= 2 and b > 40 else 'Streifen' if b > 110 else 'große Stelle' if h * b > 2500 else 'kleine Stelle'
def ursache(f):              # the few kinds that a fix may have in common
    o = f.get('ort') or [*f['zeilen'], *f['spalten']]; a, h, b, L = f['art'], o[1] - o[0] + 1, o[3] - o[2] + 1, f['laengstes']; kurz = L <= 3; a = 'Stück' if a == 'Riss' and b < 100 else a
    if f['vergleich'] == 'zeilen': return 'Teilung des Bildes liegt eine oder mehrere Zeilen anders als in mGBA', ''
    if h <= 2 and b > 40: return 'Grenzzeile zwischen zwei Bildteilen falsch', 'anhaltend' if not kurz else 'kurz'
    if kurz and (a == 'Riss' or a.startswith('verschoben') or b >= 100 and f['modus'].startswith('voll') and a in ('Hintergrund falsch', 'Fenster falsch')): return 'Riss: Teile aus zwei GB-Bildern', 'kurz'
    if a.startswith('Figuren in'): return 'Figuren in falscher Reihenfolge übereinander (graue Spiele: kleineres X gehört nach oben)', 'kurz' if kurz else 'anhaltend'
    n = 'Teil des Bildes an falscher Stelle oder aus einem anderen Bild' if a == 'Riss' or a.startswith('verschoben') else 'kleines Stück aus einem anderen GB-Bild' if a.startswith('Stück') else 'Figur fehlt ganz oder teilweise' if a in ('Figur fehlt', 'Figur unvollständig') else 'Figur falsch gezeichnet oder zu viel' if a in ('Figur falsch', 'Figur zu viel') else 'Figur in falscher Farbe' if a == 'Farbe: Figur' else 'Hintergrund, Fenster oder ganzes Bild in falscher Farbe' if a.startswith('Farbe') else 'Fenster oder Leiste fehlt oder ist falsch' if a.startswith('Fenster') else 'Hintergrund falsch'
    return n, 'kurz' if kurz else 'anhaltend'
MEHRERE = {int(k): v for k, v in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mehrere.json'))).items()}      # files with several games: Satoru shows its own list
LOGO = {75, 76, 1463}
PAKETE = {2433, 2434, 2435, 2515, 3102, 3103, 3159, 3297}      # (test versions up to 5: the WayForward games, whose sprite tiles Satoru keeps apart from its GB video RAM: the reference was wrong)
def lade(ord):
    E = {}
    for d in ord:
        p = d + '/ergebnis.jsonl' if os.path.isdir(d) else d
        for l in gzip.open(p, 'rt', encoding='utf-8') if p.endswith('.gz') else open(p, encoding='utf-8'):
            e = json.loads(l); k = e['nr'], e['bau']
            for f in e.get('funde', ()):      # from version 9 on: duration, points and place are those of the heaviest place
                if f.get('stelle'): t = f['stelle']; f.update(gesamt=dict(bilder=f['bilder'], laengstes=f['laengstes'], punkte=f['punkte'], zeilen=f['zeilen'], spalten=f['spalten']), bilder=t['bilder'], laengstes=t['dauer'], punkte=t['punkte'], bei=t['ab'], zeilen=t['zeilen'], spalten=t['spalten'])
            for f in e.get('funde', ()):      # (test versions up to 4: sprites above the ten of a line were not known as such where a status bar has the sprites off)
                if e.get('fassung', 0) <= 4 and f['vergleich'] == 'dauerhaft' and f['figuren'] > 10 and f['punkte'] < 800 and f['art'] in ('Hintergrund falsch', 'Figur falsch', 'Figur zu viel', 'Stück aus anderem Bild'): f.update(art='Figur über der 10er-Grenze', schwere='klein')
            e.setdefault('spiele', MEHRERE.get(e['nr'], 1))
            if e.get('fassung', 0) <= 5 and e['nr'] in PAKETE: e['vorlage'] = 'falsch'
            for f in e.get('funde', ()):      # Digital Eclipse's logo: the reference itself is wrong there (checked by eye)
                if e['nr'] in LOGO and f['gb'] and max(x[0] for x in f['gb']) < 800: f['schwere'] = 'klein'
            for f in e.get('funde', ()):      # (up to 5: one white picture in 675 with a small thing wrong was 675 white ones)
                if e.get('fassung', 0) <= 5 and f['laengstes'] > 10 and max(x[2] for x in f['gb']) > 8 * f['punkte'] + 400: f['gemischt'] = True; f['schwere'] = 'mittel' if f['schwere'] == 'groß' else f['schwere']
            if k not in E or not e.get('fehler'): E[k] = dict(e, ordner=d)      # (the last one given wins)
    return [E[k] for k in sorted(E)]
def nachgerechnet(ord):      # results of a later run for some of the games and screen modes (after "--neu"): they replace what the first run says about these modes
    i = ord.index('--neu'); A = {e['nr']: e for e in lade(ord[:i])}; N = {e['nr']: e for e in lade(ord[i + 1:])}
    for n, e in N.items():
        a = A.get(n)
        if a is None or e.get('fehler') or a.get('fehler'): A[n] = e if not e.get('fehler') else a or e; continue
        da = lambda x: x.split()[0]; M = {da(m) for m in e['genau']}; neu = dict(e, bau=a['bau'] + '/' + e['bau'])
        neu['funde'] = [f for f in a['funde'] if da(f['modus']) not in M and f['vergleich'] in ('dauerhaft', 'kurz')] + e['funde']
        for q in ('genau', 'risse', 'versatz', 'ausgelassen'): neu[q] = dict({k: v for k, v in (a.get(q) or {}).items() if da(k) not in M}, **(e.get(q) or {}))
        A[n] = neu
    return [A[n] for n in sorted(A)]
def main():
    aus, ord = sys.argv[1], sys.argv[2:]; os.makedirs(aus, exist_ok=True); alle = nachgerechnet(ord) if '--neu' in ord else lade(ord); weg = [e for e in alle if e['spiele'] > 1 or e.get('vorlage')]; E = [e for e in alle if e not in weg]; G = collections.defaultdict(list); T = ['\t'.join('nr name typ vergleich bildart art schwere zeilen spalten figuren_je_zeile mal bilder laengstes punkte farbabstand register gb bild'.split())]; S = ['\t'.join('nr name typ groß mittel klein richtig_normal richtig_normal_echt richtig_rahmen richtig_voll richtig_voll_echt richtig_voll60_echt mgba_gleich mgba_zustand_anders mgba_anders_ab verdacht_seiten bewegt sekunden fehler'.split())]; heute = []
    for e in E:
        F = [f for f in e.get('funde', ()) if not f.get('auch')]; c = collections.Counter(f['schwere'] for f in F if f['vergleich'] in ('dauerhaft', 'kurz')); g = e.get('genau', {}); q = lambda k: '%.1f%%' % (100 * g[k][0] / max(1, g[k][1])) if k in g else ''; m = e.get('mgba') or {}
        S.append('\t'.join(str(x) for x in (e['nr'], e['name'], e.get('typ', ''), c['groß'], c['mittel'], c['klein'], q('normal'), q('normal echt'), q('rahmen'), q('voll'), q('voll echt'), q('voll60 echt'), m.get('gleich', ''), m.get('zustand_anders', ''), m.get('ab', ''), len(e.get('verdacht') or ()), e.get('bewegt', ''), e['zeit'], e.get('fehler') or ''))); heute.append((c['groß'], c['mittel'], c['klein'], e, F))
        for f in F:
            eigen = f['art'].startswith(EIGEN)
            T.append('\t'.join(str(x) for x in (e['nr'], e['name'], e['typ'], f['vergleich'], f['modus'], f['art'], f['schwere'], '%d-%d' % tuple(f['zeilen']), '%d-%d' % tuple(f['spalten']), f['figuren'], f['mal'], f['bilder'], f['laengstes'], f['punkte'], f.get('farbabstand', ''), ' '.join(x.replace(' ', '') for x in f['reg']), f['bei'], f.get('bild', '')))); eigen or G[f['vergleich'], BILD[f['modus']], f['art'], form(f), 'Farbspiel' if e['typ'] == 'CGB' else 'Super Game Boy' if e['typ'] == 'SGB' else 'graues Spiel'].append((REIHE[f['schwere']], -f['punkte'] * min(120, f['bilder']), e['nr'], e, f))
    U = collections.defaultdict(list)
    for a, b, c, e, F in heute:
        for f in F:
            if f['vergleich'] in ('dauerhaft', 'kurz') and not f['art'].startswith(EIGEN): U[ursache(f) + (BILD[f['modus']],)].append((REIHE[f['schwere']], -f['punkte'] * min(600, f['bilder']), e['nr'], e, f))
    n = len(E); feh = [e for e in E if e.get('fehler')]; z = sorted(e['zeit'] for e in E); B = ['# Bildtest: %d Spiele' % n, '', 'Bau: ' + ', '.join(sorted({e['bau'] for e in E})) + '. GB-Bilder %s. ' % ', '.join(sorted({'%d bis %d' % (e['von'], e['bis']) for e in E})) + 'Zeit je Spiel auf einem Kern: im Mittel %.0f s, höchstens %.0f s.' % (sum(z) / max(1, n), z[-1] if z else 0), '']
    ohne = sum(1 for a, b, c, e, F in heute if not a and not b and not e.get('fehler')); B += ['- Ohne große oder mittlere Funde: %d Spiele' % ohne, '- Mit großen Funden: %d, nur mit mittleren: %d' % (sum(1 for x in heute if x[0]), sum(1 for x in heute if not x[0] and x[1])), '- Nicht gemessen: %d%s' % (len(feh), ''.join('\n  - %d %s: %s' % (e['nr'], e['name'], e['fehler']) for e in feh[:20])), '']
    kaum = [e for e in E if (e.get('bewegt') or 0) < .03 and not e.get('fehler')]
    if weg: B += ['- **Nicht mitgezählt:** ' + '; '.join(x for x in ('%d Dateien mit mehreren Spielen, Satoru zeigt dort seine eigene Liste (%s)' % (len([e for e in weg if e['spiele'] > 1]), ', '.join(str(e['nr']) for e in weg if e['spiele'] > 1)) if any(e['spiele'] > 1 for e in weg) else '', '%d Spiele, bei denen die Vorlage falsch war und die neu zu rechnen sind (%s)' % (len([e for e in weg if e.get('vorlage')]), ', '.join(str(e['nr']) for e in weg if e.get('vorlage'))) if any(e.get('vorlage') for e in weg) else '') if x), '']
    if kaum: B += ['- **Kaum geprüft:** %d Spiele standen fast still (weniger als drei von hundert Bildern neu): %s' % (len(kaum), ', '.join(str(e['nr']) for e in kaum)), '']
    B += ['## Ursachen', '', 'Gleichartige Funde zusammen. Zuerst die, die in den meisten Spielen groß oder mittel sind, dann nach der Zahl der falschen Bilder. „kurz“: höchstens drei Bilder am Stück. „auch ohne Eile“: in so vielen Spielen ist es auch dann falsch, wenn Satoru genug Zeit hat, dort ist also die Zeichnung selbst falsch.', '', '| Ursache | Dauer | Bildart | Spiele | groß | mittel | auch ohne Eile | falsche Bilder zusammen | längster Fall | Beispiele, schwerste zuerst (Nr: Zeilen, Bilder, ab GB) |', '|---|---|---|--:|--:|--:|--:|--:|---|---|']
    sp = lambda x, w=9: len({y[2] for y in x if y[0] <= w})
    for k, x in sorted(U.items(), key=lambda a: (-sp(a[1], 1), -sum(y[4]['bilder'] for y in a[1]))):
        x.sort(key=lambda y: y[:3]); bs = []; [bs.append(y) for y in x if y[2] not in [b[2] for b in bs]]; g = {y[2] for y in x if y[0] == 0}
        l = max(x, key=lambda y: y[4]['laengstes']); B.append('| %s | %s | %s | %d | %d | %d | %d | %d | %d: %d Bilder | %s |' % (k[0], k[1], k[2], sp(x), len(g), len({y[2] for y in x if y[0] == 1} - g), len({y[2] for y in x if y[4]['vergleich'] == 'dauerhaft'}), sum(y[4]['bilder'] for y in x), l[2], l[4]['laengstes'], '; '.join('%d: %d-%d, %d, %d' % (y[2], *y[4]['zeilen'], y[4]['bilder'], y[4]['bei']) for y in bs[:4])))
    B.append(''); C = ['# Bildtest: jede Art einzeln', '']; B, haupt = C, B
    for v in ('dauerhaft', 'kurz', 'verdacht', 'zeilen'):
        L = [(k, x) for k, x in G.items() if k[0] == v]; B += ['## ' + WAS[v], '', '| Art | Form | Bildart | Spieleart | Spiele | davon groß | Register in den Zeilen | schwerste Beispiele |', '|---|---|---|---|--:|--:|---|---|']
        for k, x in sorted(L, key=lambda a: (-len({y[2] for y in a[1] if y[0] == 0}), -len({y[2] for y in a[1] if y[0] < 2}), -len({y[2] for y in a[1]}))):
            x.sort(key=lambda y: y[:3]); sp = {y[2] for y in x}; r = collections.Counter(q for y in x for q in y[4]['reg']); bs = []; [bs.append(y) for y in x if y[2] not in [b[2] for b in bs]]
            B.append('| %s | %s | %s | %s | %d | %d | %s | %s |' % (k[2], k[3], k[1], k[4], len(sp), len({y[2] for y in x if y[0] == 0}), ', '.join('%s %d' % y for y in r.most_common(4)), ', '.join('%d (Z %d-%d, %d B., GB %d)' % (y[2], *y[4]['zeilen'], y[4]['bilder'], y[4]['bei']) for y in bs[:4])))
        B.append('')
    B = haupt; P = [(m, w, [(e, g[m + ' echt'], g[m + ' übersetzt echt'], (e['ausgelassen'].get(m, 0), e['ausgelassen'].get(m + ' übersetzt', 0))) for e in E for g in [e.get('genau', {})] if m + ' übersetzt echt' in g]) for m, w in (('normal', 'Normalbild'), ('voll', 'Vollbild'), ('voll60', 'Vollbild Rate 60'))]
    if any(x[2] for x in P):
        B += ['## Übersetzt gegen nicht übersetzt', '', 'Falsche Bilder mit echtem Tempo, über alle Spiele mit übersetzter Datei.', '', '| Bildart | Spiele | falsche Bilder ohne | mit | in so vielen Spielen besser | schlechter | ausgelassene Bilder ohne | mit | am meisten schlechter (Nr: ohne, mit) |', '|---|--:|--:|--:|--:|--:|--:|--:|---|']
        for m, w, L in P:
            f = [(y[1] - y[0] - x[1] + x[0], e['nr'], x[1] - x[0], y[1] - y[0]) for e, x, y, z in L]
            if f: B.append('| %s | %d | %d | %d | %d | %d | %d | %d | %s |' % (w, len(f), sum(x[2] for x in f), sum(x[3] for x in f), sum(1 for x in f if x[0] < 0), sum(1 for x in f if x[0] > 0), sum(z[0] for _, _, _, z in L), sum(z[1] for _, _, _, z in L), ', '.join('%d: %d, %d' % x[1:] for x in sorted(f, reverse=True)[:8] if x[0] > 0)))
        B.append('')
    B += ['## Risse', '', 'Ein Streifen des Bildes stammt aus einem anderen GB-Bild. Je Minute = 3.584 GBA-Bilder.', '', '| Lauf | Spiele mit Rissen | mehr als 10 je Minute | mehr als 60 je Minute | im Mittel je Minute | die Rissgrenze liegt bei GB-Zeile | am meisten |', '|---|--:|--:|--:|--:|---|---|']
    for m, w in (('voll echt', 'Vollbild, automatisch'), ('voll60 echt', 'Vollbild, Rate 60'), ('voll ideal', 'Vollbild ohne Eile'), ('normal echt', 'Normalbild'), ('normal ideal', 'Normalbild ohne Eile')):
        L = sorted(((x[0] * 3584 / max(1, x[1]), e['nr']) for e in E for x in [e.get('risse', {}).get(m)] if x), reverse=True)
        if not L: continue
        g = collections.Counter(); [g.update({min(8, int(y) // 16): n}) for e in E for y, n in (e.get('risse', {}).get(m) or [0, 0, {}])[2].items()]; z = sum(g.values()) or 1
        B.append('| %s | %d von %d | %d | %d | %.1f | %s | %s |' % (w, sum(1 for x in L if x[0]), len(L), sum(1 for x in L if x[0] > 10), sum(1 for x in L if x[0] > 60), sum(x[0] for x in L) / len(L), ', '.join('%d-%d: %d %%' % (k * 16, k * 16 + 15, 100 * n / z) for k, n in g.most_common(4)), ', '.join('%d (%.0f)' % (n, x) for x, n in L[:6] if x)))
    B.append('')
    for a, w in (('Figur über', 'Figuren über der Grenze von zehn je Zeile: der GB lässt sie weg, Satoru zeigt sie. Versteckt ein Spiel damit absichtlich Figuren (hinter einem Rand, einem Balken), ist das ein sichtbarer Fehler: bitte die längsten ansehen.'), ('Kacheln im', 'Kacheln oder Karte während der Zeilen gewechselt: das Bild des GB reißt dort selbst, Satoru zeigt den Stand vom Ende eines Bildes.'), ('Blende versetzt', 'Überblendungen, bei denen Satoru eine Stufe ein paar Bilder früher oder später zeigt.')):
        L = sorted(((-f['bilder'], e['nr'], e, f) for e in E for f in e.get('funde', ()) if f['art'].startswith(a) and not f.get('auch')), key=lambda x: x[:2])
        B += ['## Eigene Liste: ' + a + ' …', '', w, '', '%d Funde in %d Spielen, nach Dauer:' % (len(L), len({x[1] for x in L})), '', '| Nr | Spiel | Bildart | Zeilen | Spalten | Bilder | Punkte | ab GB | Bild |', '|--:|---|---|---|---|--:|--:|--:|---|']
        B += ['| %d | %s | %s | %d-%d | %d-%d | %d | %d | %d | %s |' % (n, e['name'][:40], BILD[f['modus']], *f['zeilen'], *f['spalten'], f['bilder'], f['punkte'], f['bei'], f.get('bild', '')) for _, n, e, f in L[:25]] + ['']
    L = sorted(((-max(f['bilder'] for f in F if f['vergleich'] == 'verdacht'), e['nr'], e, [f for f in F if f['vergleich'] == 'verdacht']) for a, b, c, e, F in heute if any(f['vergleich'] == 'verdacht' for f in F)), key=lambda x: x[:2])
    B += ['## Verdacht: verlorene Kacheln oder Sprites', '', 'Der Arbeitsspeicher ist gleich wie in mGBAs Lauf, Video-RAM oder Sprite-Tabelle sind es lange nicht, und das Bild ist ein anderes. Kein Beweis: ansehen.', '', '| Nr | Spiel | Bilder | Zeilen | Spalten | ab GB | Video-RAM (je 256 Byte), GB-Bilder | Bild |', '|--:|---|--:|---|---|--:|---|---|']
    B += ['| %d | %s | %d | %d-%d | %d-%d | %d | %s | %s |' % (n, e['name'][:40], F[0]['bilder'], *F[0]['zeilen'], *F[0]['spalten'], F[0]['bei'], ', '.join('%s%04X (%d-%d)' % ('1:' if p >= 32 else '', 0x8000 + p % 32 * 256, a, b) for p, a, b, _ in (e.get('verdacht') or ())[:5]), F[0].get('bild', '')) for _, n, e, F in L[:60]] + ['']
    L = sorted(((-f['punkte'] * min(600, f['bilder']), e['nr'], e, f) for a, b, c, e, F in heute for f in F if f['vergleich'] == 'zeilen' and f['schwere'] != 'klein' and not f['art'].startswith(EIGEN)), key=lambda x: x[:2])
    B += ['## Zeilenlage gegen mGBAs eigenen Lauf (getrennt, zählt oben nicht mit)', '', 'Gleicher Spielzustand, aber eine Teilung des Bildes liegt woanders, oder eine Überblendung ist zeitlich versetzt. Oft harmlos.', '', '| Nr | Spiel | Art | Zeilen | Bilder | Punkte | ab GB | Bild |', '|--:|---|---|---|--:|--:|--:|---|']
    B += ['| %d | %s | %s | %d-%d | %d | %d | %d | %s |' % (n, e['name'][:40], f['art'], *f['zeilen'], f['bilder'], f['punkte'], f['bei'], f.get('bild', '')) for _, n, e, f in L[:40]] + ['']
    L = sorted(((-f['laengstes'], e['nr'], e, f) for a, b, c, e, F in heute for f in F if f['vergleich'] in ('dauerhaft', 'kurz') and not f['art'].startswith(EIGEN) and f['laengstes'] >= 120), key=lambda x: x[:2])
    B += ['## Die längsten Fehler, auch kleine', '', 'Länger als zwei Sekunden am Stück falsch, nach Dauer.', '', '| Nr | Spiel | Bildart | Art | Zeilen | Spalten | Bilder am Stück | Punkte | Farbabstand | ab GB | Bild |', '|--:|---|---|---|---|---|--:|--:|--:|--:|---|']
    B += ['| %d | %s | %s | %s | %d-%d | %d-%d | %d | %d | %s | %d | %s |' % (n, e['name'][:40], BILD[f['modus']], f['art'], *f['zeilen'], *f['spalten'], f['laengstes'], f['punkte'], f.get('farbabstand', ''), f['bei'], f.get('bild', '')) for _, n, e, f in L[:120]] + ['']
    B += ['## Spiele mit großen Funden', '', '| Nr | Spiel | Typ | größte Funde |', '|--:|---|---|---|']
    for a, b, c, e, F in sorted(heute, key=lambda x: (-x[0], -x[1], x[3]['nr'])):
        if a: B.append('| %d | %s | %s | %s |' % (e['nr'], e['name'][:60], e['typ'], '; '.join('%s, %s, %s, Zeilen %d-%d, %d Bilder ab GB %d' % (BILD[f['modus']], f['vergleich'], f['art'], *f['zeilen'], f['bilder'], f['bei']) for f in sorted((f for f in F if f['vergleich'] in ('dauerhaft', 'kurz')), key=lambda f: (REIHE[f['schwere']], -f['punkte'] * f['bilder']))[:3])))
    open(aus + '/bericht.md', 'w', encoding='utf-8').write('\n'.join(B) + '\n'); open(aus + '/arten.md', 'w', encoding='utf-8').write('\n'.join(C) + '\n'); open(aus + '/funde.tsv', 'w', encoding='utf-8').write('\n'.join(T) + '\n'); open(aus + '/spiele.tsv', 'w', encoding='utf-8').write('\n'.join(S) + '\n'); print('%d Spiele, %d Funde -> %s/bericht.md' % (n, len(T) - 1, aus))
if __name__ == '__main__': main()
