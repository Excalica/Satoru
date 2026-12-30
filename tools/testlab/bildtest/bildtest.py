#!/usr/bin/env python3
"""bildtest.py: looks through many games for pictures in which Satoru shows something wrong: sprites missing, wrong colours, torn or half-finished pictures. See LIESMICH.md.
Every game runs with the keys of its plan, and every picture is compared:
  dauerhaft  Satoru without hurry (every GB picture waits for the VBlank) against mGBA's GB picture unit fed with Satoru's own GB memory: the drawing itself is wrong
  kurz       Satoru as on the GBA against that: torn, half-finished, an old picture in parts
  verdacht   that reference against mGBA's own run where the work RAM is the same but the video RAM or the sprite table is not for a long time: tiles lost on the way
  zeilen     that reference against mGBA's own run of the game, where both have the same state: writes during the lines come at another line (where the game itself runs another way it is only counted)
Results: OUT/ergebnis.jsonl, a line a game (a run that was stopped goes on where it was), OUT/bilder/*.png"""
import argparse, collections, hashlib, json, multiprocessing as mp, os, signal, sys, time, traceback
import numpy as np
HIER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HIER)
ARTEN = {'normal': ('normal', 0), 'rahmen': ('rahmen', 0), 'voll': ('voll', 0), 'voll60': ('voll', 1)}; NAME = {'normal übersetzt': 'Normalbild, übersetzt', 'voll übersetzt': 'Vollbild, übersetzt', 'voll60 übersetzt': 'Vollbild, Rate 60, übersetzt', 'normal': 'Normalbild', 'rahmen': 'Normalbild mit Satoru-Rahmen', 'voll': 'Vollbild', 'voll60': 'Vollbild, Rate 60'}
O = BAU = PLAN = None; FASSUNG = 13      # (of the test: results of an older one are made again)
class ZeitUm(Exception): pass
def zeit_um(*a): raise ZeitUm('Zeit um')
def eintrag(f, vergleich, modus): e = f['bei']; return dict(vergleich=vergleich, modus=modus, art=f['art'], schwere=f['schwere'], zeilen=f['box'][:2], spalten=f['box'][2:], mal=f['mal'], bilder=f['bilder'], laengstes=f['lang'], punkte=f['mittel'], gb=f['wo'], reg=f['reg'], figuren=f['figuren'], farbabstand=f['fern'], bei=e['g'][0], ort=list(map(int, e['eng'])), stelle=f['stelle'])
def schon(f, alt):           # a finding that another comparison of this game has too (the same kind, place and time)
    return any(a['art'] == f['art'] and a['zeilen'][0] <= f['zeilen'][1] + 8 and f['zeilen'][0] <= a['zeilen'][1] + 8 and a['spalten'][0] <= f['spalten'][1] + 8 and f['spalten'][0] <= a['spalten'][1] + 8 and any(abs(x[0] - y[0]) < 40 or x[0] <= y[0] <= x[0] + x[1] or y[0] <= x[0] <= y[0] + y[1] for x in a['gb'] for y in f['gb']) for a in alt)
def messe(nr, rom, aus):
    import lauf as L, urteil as U, zeichne
    D = open(rom, 'rb').read(); k = PLAN.tasten(O.P, D); typ = L.modell(D); von, bis = O.von, O.bis; tab = None if typ == 'CGB' else L.grautafel(); F = []; info = dict(typ=typ, plan=k is not None); k = [(t + o.lage, m) for t, m in k or []]; uhr = {}; t0 = time.time()
    def fertig(n): nonlocal t0; uhr[n] = round(time.time() - t0, 1); t0 = time.time()
    def bewegt(b): x = b.nr[b.g >= 4200]; return round(len(np.unique(x)) / max(1, len(x)), 3)
    if O.direkt is not None: return direkt(nr, rom, k, typ, tab, info, uhr)
    I, K, st = L.satoru(BAU, rom, k, von, bis, 'normal', True, eigen=True); info['spiele'] = L.SPIELE
    if bis >= 4800 and bewegt(K['']) < .03:      # the game stands still where it should be played: other ways in
        V = [(bewegt(L.satoru(BAU, rom, x, 4150, min(bis, 5400), 'normal', True)[0]), n, x) for n, x in PLAN.andere(k)]; w = max(V, key=lambda v: v[0]); info['andere_wege'] = {n: b for b, n, x in V}; fertig('anderer Weg')
        if w[0] > max(.05, 2 * bewegt(K[''])): info['weg'], k = w[1], w[2]; I, K, st = L.satoru(BAU, rom, k, von, bis, 'normal', True, eigen=True)
    [U.umfaerben(b, tab) for b in [I, *K.values()]]; r = K['']; fertig('normal ideal'); st0 = dict(zip(st['f'].tolist(), U.zustand(st))); still = U.stumm(st)
    info['bilder'] = len(r.g); info['verschieden'] = len(r.sum); info['bewegt'] = bewegt(r); M = mg = None
    if O.mgba:
        m, stm = L.vorlage(rom, typ, k, max(0, von - 15), bis + 8, ohne=('',)); M = m['']; fertig('mGBA'); v, info['mgba'], zuM = U.gegen_mgba(K, st, M, stm, 130 if typ == 'SGB' else 40, typ); mg = M, zuM
    def melde(V, E, vergleich, modus, gleiche=(), auch_dauerhaft=False):
        for e in E: V.benenne(e)
        E = [e for e in E if e['art'] != 'wie mGBA']      # (the reference's line was the wrong one)
        if modus.startswith('voll') or modus == 'normal' and vergleich != 'zeilen':      # tears: [GBA frames with one, all, {the GB line it is at: how often}]
            R = [e for e in E if e['art'] == 'Mischbild' and e['eng'][3] - e['eng'][2] >= 100]; g = collections.Counter(); [g.update({str(e['eng'][0] if e['eng'][0] > 2 else e['eng'][1] + 1): len(e['t'])}) for e in R]; info.setdefault('risse', {})[modus + (' echt' if vergleich == 'kurz' else ' ideal')] = [len({t for e in R for t in e['t']}), len(V.S.g), dict(g)]
        n = 0
        for f in U.funde(E):
            x = eintrag(f, vergleich, modus); e = f['bei']
            if schon(x, [a for a in F if a['modus'] in gleiche and (auch_dauerhaft or a['vergleich'] == vergleich)]): x['auch'] = True
            if x['art'] == 'Mischbild': x['art'] = 'Riss' if e['eng'][3] - e['eng'][2] >= 100 else 'Stück aus anderem Bild'
            lang = x['art'].startswith('Figur über') and x['bilder'] >= 60 and not x.get('auch')      # (its own list in the report: a game may hide sprites that way on purpose)
            if (n < O.bilder or lang) and not x.get('auch') and (x['schwere'] != 'klein' or n == 0 or lang):
                i = e['i']; gleich = M is not None and vergleich not in ('zeilen', 'verdacht') and i >= 0 and v.gut[i]; p = '%04d_%s_%s_%d.png' % (nr, modus.replace(' übersetzt', 'U'), vergleich, n); n += 1; x['bild'] = p
                zeichne.bild('Spiel %d, %s: %s (%s), GB-Bild %d, Zeilen %d-%d, %d Bilder lang' % (nr, NAME[modus], x['art'], x['schwere'], e['g'][0], *e['eng'][:2], len(e['t'])), V.S.pix[e['p']], V.V.pix[e['q']], e['eng'], aus + '/bilder/' + p,
                    links='Satoru' if vergleich not in ('zeilen', 'verdacht') else 'Bild aus Satorus Ablauf', rechts='mGBA' if vergleich in ('zeilen', 'verdacht') else 'mGBA-Bildeinheit' + (', mGBA selbst zeigt dasselbe' if gleich else ''))
            F.append(x)
    def anders(s2): return {f for f, x in zip(s2['f'].tolist(), U.zustand(s2)) if st0.get(f, x) != x}      # GB frames whose state is not the normal run's
    def ideal(I, modus, gleiche=()):
        a = U.Vergleich(I, r, K, st, mg=mg); melde(a, a.ereignisse(lambda t: not still(I.g[t])), 'dauerhaft', modus, gleiche); info.setdefault('genau', {})[modus] = [int(a.gut.sum()), len(a.gut)]; return a
    def echt(a, I, art, rate, modus, weit):
        lauf(a, I, art, rate, modus, weit, None); d = O.rezepte and '%s/%d.gba' % (O.rezepte, nr)
        if d and os.path.exists(d): lauf(a, I, art, rate, modus + ' übersetzt', weit, d)
    def lauf(a, I, art, rate, modus, weit, datei):
        E, _, s2 = L.satoru(BAU, rom, k, von, bis, art, False, rate, datei=datei); U.umfaerben(E, tab); fertig(modus + ' echt'); an = anders(s2); info.setdefault('versatz', {})[modus] = len(an); b = U.Vergleich(E, I, K, st, zu=a.zu, vor=weit, mg=mg, farbe=art == 'voll')
        eigen = {g for g in range(von, bis + 20) if any(f in an for f in range(g - weit - 2, g + 2))} if an else ()      # there the game itself runs another way at full speed (it saw a key a frame sooner or later): below
        melde(b, b.ereignisse(lambda t: not still(E.g[t]) and int(E.g[t]) not in eigen), 'kurz', modus, (modus.split()[0],) if datei else ('voll',) if modus == 'voll60' else ()); info.setdefault('genau', {})[modus + ' echt'] = [int(b.gut.sum()), len(b.gut)]
        info.setdefault('nachbar', {})[modus] = U.nachbar(b, lambda t: not still(E.g[t]) and int(E.g[t]) not in eigen)
        if modus.startswith('voll'): info.setdefault('zu_lange', {})[modus] = U.zu_lange(E, r, halb)
        if len(an) >= 10:    # those frames against the reference from this run's own state
            E, K2, s2 = L.satoru(BAU, rom, k, von, bis, art, False, rate, eigen=True, datei=datei); [U.umfaerben(x, tab) for x in [E, *K2.values()]]; q = K2['']; h = {int(g): int(r.sum[i]) for g, i in zip(r.g, r.nr)}; u = [h.get(int(g)) == int(q.sum[i]) for g, i in zip(q.g, q.nr) if int(g) not in an]; fertig(modus + ' echt, eigene Vorlage'); info.setdefault('eigene_vorlage', {})[modus] = round(sum(u) / max(1, len(u)), 3)
            if sum(u) >= .95 * len(u): still2 = U.stumm(s2); c = U.Vergleich(E, q, K2, s2, vor=weit, farbe=art == 'voll'); melde(c, c.ereignisse(lambda t: not still2(E.g[t]) and int(E.g[t]) in eigen), 'kurz', modus, ('normal', 'voll', modus), True)
        g, i = np.unique(E.g, return_index=True); info.setdefault('ausgelassen', {})[modus] = int(len(np.setdiff1d(r.sum[np.unique(r.nr[(r.g >= von) & (r.g < bis)])], E.sum)))
    halb = U.halbe(r); a = ideal(I, 'normal')
    if 'normal' in O.arten: echt(a, I, 'normal', 0, 'normal', 8)
    if O.mgba:
        melde(v, v.ereignisse(lambda t: not still(r.g[t])), 'zeilen', 'normal'); w, info['verdacht'] = U.verdacht(v, st, stm, typ != 'CGB')
        melde(w, [e for e in w.ereignisse(lambda t: not still(r.g[t])) if len(e['t']) >= 60], 'verdacht', 'normal')
    del I
    if 'rahmen' in O.arten: I, _, s2 = L.satoru(BAU, rom, k, von, bis, 'rahmen', True); U.umfaerben(I, tab); fertig('rahmen ideal'); ideal(I, 'rahmen', ('normal',)); del I
    if 'voll' in O.arten or 'voll60' in O.arten:
        I, _, s2 = L.satoru(BAU, rom, k, von, bis, 'voll', True); U.umfaerben(I, tab); fertig('voll ideal'); info.setdefault('versatz', {})['voll ideal'] = len(anders(s2)); a = ideal(I, 'voll', ('normal',))
        for m_, rate in (('voll', 0), ('voll60', 1)):
            if m_ in O.arten: echt(a, I, 'voll', rate, m_, 16)
    return dict(info, funde=F, uhr=uhr)
def direkt(nr, rom, k, typ, tab, info, uhr):
    """--direkt: only what is on the GBA's screen at full speed, against the reference from the same run. One run for each kind of picture"""
    import lauf as L, urteil as U, zeichne
    F = []; von, bis = O.von, O.bis; w = O.wege.get(nr)
    if w: info['weg'] = w; k = dict(PLAN.andere(k)).get(w, k)
    for modus in O.arten:
        art, rate = ARTEN[modus]; t0 = time.time(); E, K, st = L.satoru(BAU, rom, k, von, bis, art, False, rate, eigen=True); info['spiele'] = L.SPIELE; [U.umfaerben(b, tab) for b in [E, *K.values()]]; still = U.stumm(st); V = U.Vergleich(E, K[''], K, st, vor=16 if art == 'voll' else 8, farbe=art == 'voll')
        Q = V.ereignisse(lambda t: not still(E.g[t])); [V.benenne(e) for e in Q]; info.setdefault('genau', {})[modus + ' direkt'] = [int(V.gut.sum()), len(V.gut)]
        R = [e for e in Q if e['art'] == 'Mischbild' and e['eng'][3] - e['eng'][2] >= 100]; info.setdefault('risse', {})[modus + ' direkt'] = [len({t for e in R for t in e['t']}), len(V.S.g)]
        info.setdefault('nachbar', {})[modus + ' direkt'] = U.nachbar(V, lambda t: not still(E.g[t]))
        if art == 'voll': info.setdefault('zu_lange', {})[modus] = U.zu_lange(E, K[''], U.halbe(K['']))
        for n, f in enumerate(U.funde(Q)):
            x = eintrag(f, 'direkt', modus); e = f['bei']
            if x['art'] == 'Mischbild': x['art'] = 'Riss' if e['eng'][3] - e['eng'][2] >= 100 else 'Stück aus anderem Bild'
            if n < O.bilder: p = '%04d_%s_direkt_%d.png' % (nr, modus, n); x['bild'] = p; zeichne.bild('Spiel %d, %s: %s (%s), GB-Bild %d, Zeilen %d-%d, %d Bilder lang' % (nr, NAME[modus], x['art'], x['schwere'], e['g'][0], *e['eng'][:2], len(e['t'])), V.S.pix[e['p']], V.V.pix[e['q']], e['eng'], O.aus + '/bilder/' + p, links='Satoru', rechts='mGBA-Bildeinheit')
            F.append(x)
        uhr[modus] = round(time.time() - t0, 1); del E, K, V
    return dict(info, funde=F, uhr=uhr)
def spiel(x):
    nr, rom, name = x; t = time.time(); signal.signal(signal.SIGALRM, zeit_um); signal.alarm(O.grenze); e = dict(nr=nr, name=name, fassung=FASSUNG, bau=O.bau_id, von=O.von, bis=O.bis, **({'lage': o.lage} if O.lage else {}))
    try: e.update(messe(nr, rom, O.aus))
    except Exception as f: e.update(fehler='%s: %s' % (type(f).__name__, f), wo=traceback.format_exc()[-600:])
    finally: signal.alarm(0)
    e['zeit'] = round(time.time() - t, 1); return e
def los(o):
    global O, BAU, PLAN
    import lauf, plan; O = o; O.P = plan.plaene(O.plaene); BAU = lauf.Bau(O.bau); PLAN = plan
def wege(d):
    import gzip
    return {} if d in (None, '-') else {e['nr']: e['weg'] for p in d.split(',') for e in map(json.loads, (gzip.open if p.endswith('.gz') else open)(p, 'rt', encoding='utf-8')) if e.get('weg')}
def spiele(o):
    """-> [(number, file, name)] from romliste.tsv (index, sha1, bytes, path below --roms), or from files NUMBER.gb(c) in --roms"""
    L = []
    if o.liste:
        for l in open(o.liste, encoding='utf-8').read().split('\n')[1:]:
            if l: n, s, g, p = l.split('\t'); L.append((int(n), os.path.join(o.roms, p), os.path.splitext(os.path.basename(p))[0]))
    else: L = [(int(p.split('.')[0]), os.path.join(o.roms, p), p) for p in sorted(os.listdir(o.roms)) if p.split('.')[0].isdigit() and p.endswith(('.gb', '.gbc'))]
    if o.nummern: w = {int(x): i for i, x in enumerate((open(o.nummern[1:]).read().replace('\n', ',').strip(',') if o.nummern[0] == '@' else o.nummern).split(','))}; L = sorted((x for x in L if x[0] in w), key=lambda x: w[x[0]])      # (in the order given)
    if o.teil: w = set(o.teil.replace(',', '')); L = [x for x in L if str(x[0])[-1] in w]
    if o.probe: L = L[::max(1, len(L) // o.probe)][:o.probe]
    return [x for x in L if os.path.exists(x[1])]
if __name__ == '__main__':
    q = argparse.ArgumentParser(); a = q.add_argument
    a('--bau', required=True, help='satoru.gba, daneben satoru.elf'); a('--roms', required=True, help='Ordner mit den ausgepackten Spielen'); a('--liste', help='romliste.tsv (sonst Dateien NUMMER.gb in --roms)'); a('--plaene', required=True, help='plaene.json.gz'); a('--aus', required=True)
    a('--nummern', help='nur diese, z. B. 3113,1975, oder @DATEI mit den Nummern'); a('--teil', help='nur Spiele mit diesen Endziffern, z. B. 07'); a('--probe', type=int, help='so viele Spiele, quer durch die Liste'); a('--kerne', type=int, default=4); a('--von', type=int, default=200); a('--bis', type=int, default=6000)
    a('--arten', default='normal,rahmen,voll', help='normal, rahmen, voll, voll60'); a('--rezepte', help='Ordner mit fertigen übersetzten Dateien NUMMER.gba dieses Baus: die Läufe mit echtem Tempo dazu auch damit'); a('--ohne-mgba', dest='mgba', action='store_false'); a('--lage', type=int, default=0, help='alle Tasten so viele GB-Bilder später (eine Tastenlage je Ordner --aus)'); a('--direkt', help='nur was im echten Tempo auf dem Schirm steht, gegen die Vorlage aus demselben Lauf; dazu Ergebnisse, aus denen der Weg ins Spiel kommt (DATEI,DATEI oder -)'); a('--bilder', type=int, default=3, help='Bilder je Vergleich'); a('--grenze', type=int, default=900, help='Sekunden je Spiel')
    o = q.parse_args(); o.arten = o.arten.split(','); o.wege = wege(o.direkt); o.bau_id = hashlib.sha1(open(o.bau, 'rb').read()).hexdigest()[:8]; os.makedirs(o.aus + '/bilder', exist_ok=True); ziel = o.aus + '/ergebnis.jsonl'; da = set()
    if os.path.exists(ziel): da = {(e['nr'], e['bau']) for e in map(json.loads, open(ziel)) if not e.get('fehler') and e.get('fassung') == FASSUNG and e.get('lage', 0) == o.lage}
    alle = spiele(o); L = [x for x in alle if (x[0], o.bau_id) not in da]; print('%d Spiele, %d davon schon fertig, Bau %s, GB-Bild %d bis %d, %s' % (len(alle), len(alle) - len(L), o.bau_id, o.von, o.bis, ', '.join(NAME[x] for x in o.arten)), flush=True); t = time.time(); n = 0
    with mp.Pool(o.kerne, los, (o,), maxtasksperchild=12) as p, open(ziel, 'a') as z:
        for e in p.imap_unordered(spiel, L):
            n += 1; z.write(json.dumps(e, ensure_ascii=False, default=int) + '\n'); z.flush(); F = [f for f in e.get('funde', ()) if not f.get('auch') and f['vergleich'] in ('dauerhaft', 'kurz', 'direkt')]; c = collections.Counter(f['schwere'] for f in F)
            print('%d/%d  %4d %-3s %5.0f s  %s  %s' % (n, len(L), e['nr'], e.get('typ', '?'), e['zeit'], e.get('fehler') or 'groß %d, mittel %d, klein %d' % (c['groß'], c['mittel'], c['klein']), e['name'][:50]), flush=True)
        p.close(); p.join()      # the workers end by themselves. (Stopped by a signal, as Pool does it at the end, one could raise lauf.py's _ende while it held the queue's lock, and the program stood still with all results written: 5 of 120 times)
    print('fertig: %d Spiele in %.0f min' % (n, (time.time() - t) / 60))
