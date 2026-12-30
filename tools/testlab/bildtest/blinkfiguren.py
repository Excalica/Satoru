#!/usr/bin/env python3
"""blinkfiguren.py BERICHT --neu NEU.gba --alt ALT.gba --roms ORDNER --liste romliste.tsv --plaene plaene.json.gz [--direkt WEGE] [--lagen 0,1,2] [--kerne 4] [--nummern 1,2]
Second count behind direkt.py, for the full screen: Satoru shows sprites that blink from frame to frame together, and the picture test, which compares with one picture, calls that wrong. The games that BERICHT/DIREKT.md lists as worse in the full screen (or --nummern) run
again with both builds, against the reference made from the same run (Satoru's own GB memory). Three counts of wrong pictures:
  vorher       as in direkt.py
  nachbarn     a point is right if a picture of the reference up to 4 GB frames beside has exactly this colour there. Lets too much pass, only for information: a torn picture, or a blinking sprite that is missing, is made of such points as well
  nachgerechnet  only if that neighbour has a SPRITE's point there: a sprite too many that blinks is right. What is missing, torn, or background stays wrong. This is the count that decides
And a fourth, 'nie zu sehen': GB frames in which a sprite that blinks on the GB is not on the screen at all for half a second or longer. Such pictures are right one by one, only this count finds them. --vorrechnen: only --alt, to be there when the new build comes. --art normal: the normal screen. --teil 5: all games with these last digits, not only those of DIREKT.md
--probe instead of BERICHT: the self test. Right pictures are spoiled on purpose (sprites that blink shown together: must not count; a sprite missing, a tear, a foreign tile: must). Only --neu is needed, about a minute, exit status 1 if it fails
-> BERICHT/BLINK.md, BERICHT/blink.tsv, BERICHT/blink.jsonl (one line a run; what is there is not run again)"""
import argparse, collections, hashlib, json, multiprocessing as mp, os, re, sys, time, traceback
import numpy as np
HIER = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HIER, HIER + '/hl']
WEIT = 4; FASSUNG = 3; G = {}
def zaehle(V, K, meld=lambda t: True):
    """V: Vergleich of a run, K: the references -> [wrong pictures, left with neighbours, left with sprites only], the same for points, the GB frames with most points left"""
    merk = {}; b = [0, 0, 0]; n = [0, 0, 0]; L = collections.Counter(); R, F = K[''], K['obj']; g_ = R.g
    da = lambda B, i: 0 <= i < len(B.nr) and B.nr[i] < len(B.pix)
    for t in sorted(V.fehl):
        b[0] += 1
        if not meld(t): continue      # (the LCD off, a mask: nothing can be said)
        p, q, _ = V.fehl[t]; i = V.vorlage(t); g = int(g_[i]) if 0 <= i < len(g_) else int(V.S.g[t]); k = p, q, g
        if k not in merk:
            P = V.S.pix[p]; m = P != V.V.pix[q]; z = V.recht.get((p, q))
            if z is not None: m = m & ~z[0][:, None]
            J = [j for j in range(np.searchsorted(g_, g - WEIT, 'left'), np.searchsorted(g_, g + WEIT, 'right')) if da(R, j)]; x = m.copy(); figur = np.zeros_like(m); schon = set()
            for j in J:
                w = int(R.nr[j]), int(F.nr[j])
                if w in schon: continue
                schon.add(w); Q = R.pix[w[0]]; e = P == Q; x &= ~e; figur |= e & (Q != F.bild(j, R))      # (the points that show a sprite of a frame beside)
            y = m & ~figur; r = int(y.sum())
            for j in sorted(J, key=lambda j: abs(int(g_[j]) - g)) if r else ():      # which of these pictures it should be: with sprites added the nearest by points may be the wrong one, and a line that another reading of its GB frame explains has a sprite in it
                y = (P != R.pix[R.nr[j]]) & ~figur
                for h in np.nonzero(y.any(1))[0]:
                    if any(da(K[o], l) and ((K[o].pix[K[o].nr[l]][h] == P[h]) | figur[h]).all() for o, w in [(o, 1) for o in ('ende', 'frueh', 'spaet')] + [(o, 9) for o in ('farbe', 'farbe2', 'farbe3', 'farbe4')] for l in range(j, j + w)): y[h] = False
                r = min(r, int(y.sum()))
                if not r: break
            merk[k] = int(m.sum()), int(x.sum()), r
        for o, v in enumerate(merk[k]): b[o] += v > 0 and o > 0; n[o] += v
        if merk[k][2]: L[int(V.S.g[t])] = max(L[int(V.S.g[t])], merk[k][2])
    return b, n, L.most_common(4)
def fehlt(E,K,still,weit=6,ruck=6,punkte=12):
    """Sprites that are never on the screen although the GB shows them every second frame or so: every single picture is right then, and no comparison picture by picture sees it (348 Bubble Bobble).
    -> [[first GB frame, last, most 8x8 cells at once, (line, column), GB frames with them]], 30 GB frames or longer: cells with a sprite in the reference that no picture shown up to WEIT GB frames before or behind has, not even RUCK points beside"""
    R,F=K[''],K['obj']; aus={}; merk={}; EG=E.g; D=[(-d,e) for d in range(-ruck,ruck+1) for e in range(-ruck,ruck+1) if d or e]; D.sort(key=lambda x:abs(x[0])+abs(x[1]))
    for j in range(len(R.g)):
        g=int(R.g[j]); w=int(R.nr[j]),int(F.nr[j])
        if w[0]>=len(R.pix) or w[1]>=len(F.pix) or still(g) or g<EG[0]+weit or g>EG[-1]-weit: continue
        a,b=np.searchsorted(EG,g-weit,'left'),np.searchsorted(EG,g+weit,'right'); u=tuple(sorted(set(E.nr[a:b].tolist()))); k=w,u
        if k not in merk:
            Q=R.pix[w[0]]; M=Q!=F.pix[w[1]]; S=E.pix[list(u)]; n=M.reshape(18,8,20,8).sum((1,3)); e=(M&(S==Q)).reshape(len(u),18,8,20,8).sum((2,4)).max(0); Z=[]
            for y,x in zip(*np.nonzero((n>=punkte)&(e<.7*n))):
                c=slice(8*y,8*y+8),slice(8*x,8*x+8); m=M[c]; q=Q[c][m]; ys,xs=np.nonzero(m); ys=ys+8*y; xs=xs+8*x; da=False
                for dy,dx in D:
                    a_,b_=ys+dy,xs+dx; ok=(a_>=0)&(a_<144)&(b_>=0)&(b_<160)
                    if ok.sum()<.7*len(q): da=True; break      # (at the edge)
                    if (S[:,a_[ok],b_[ok]]==q[ok]).sum(1).max()>=.7*len(q): da=True; break
                if not da: Z.append((8*int(y),8*int(x)))
            merk[k]=Z
        if merk[k]: aus[g]=merk[k]
    L_=[]
    for g in sorted(aus):
        if L_ and g-L_[-1][1]<=4: L_[-1][1]=g; L_[-1][2]=max(L_[-1][2],len(aus[g])); L_[-1][4]+=1
        else: L_.append([g,g,len(aus[g]),aus[g][0],1])
    return [x for x in L_ if x[1]-x[0]>=30]
def rollt(K, von, bis, weit=32):
    """how many points a GB frame the background moves between two GB frames (the middle of up to 9 places, over 4 frames each): the count of what is never seen allows for few points only, a fast scroll can be a false alarm"""
    R, F = K[''], K['obj']; J = [j for j in range(len(R.g) - 4) if von <= R.g[j] and R.g[j + 4] <= bis and R.g[j + 4] - R.g[j] == 4 and all(R.nr[q] < len(R.pix) for q in (j, j + 4))]; W = []
    y, x = (q.ravel() for q in np.mgrid[weit:144 - weit:4, weit:160 - weit:4]); V = sorted(((a, b) for a in range(-weit, weit + 1) for b in range(-weit, weit + 1)), key=lambda q: abs(q[0]) + abs(q[1])); dy, dx = np.array(V).T
    for j in J[::max(1, len(J) // 9)][:9]:
        A, B = F.bild(j, R), F.bild(j + 4, R); a = A[y, x]
        if len(np.unique(a)) > 1: g = (B[y + dy[:, None], x + dx[:, None]] == a).mean(1); i = int(g.argmax()); W.append(max(map(abs, V[i])) / 4 if g[i] >= .7 else 0)      # (of equally good ones the nearest)
    return round(float(np.median(W)), 1) if W else 0
def blinkt(K, still):
    """how much blinks in the reference: cells with a sprite in the frame before and the one behind, but not in this one. Both builds should have about the same: else the games ran another way, or one build's own GB state is wrong, and 'nie zu sehen' cannot be compared"""
    R, F = K[''], K['obj']; m = {}; n = 0
    def feld(j):
        k = int(R.nr[j]), int(F.nr[j])
        if k not in m: m[k] = ((R.bild(j) != F.bild(j, R)) if k[0] < len(R.pix) else np.zeros((144, 160), bool)).reshape(18, 8, 20, 8).sum((1, 3)) >= 12
        return m[k]
    for j in range(1, len(R.g) - 1):
        if R.g[j + 1] - R.g[j - 1] == 2 and not still(R.g[j]): n += int((feld(j - 1) & feld(j + 1) & ~feld(j)).sum())
    return n
def los(o):
    import lauf as L, plan; G.update(o=o, P=plan.plaene(o.plaene), B={}, L=L, plan=plan)
def lauf(j):
    nr, rom, name, wer, gba, lage = j; import urteil as U; L, plan, o = G['L'], G['plan'], G['o']; e = dict(nr=nr, name=name, wer=wer, bau=o.id[wer], lage=lage, art=o.art, fassung=FASSUNG, von=o.von, bis=o.bis); t0 = time.time()
    try:
        if gba not in G['B']: G['B'][gba] = L.Bau(gba)
        D = open(rom, 'rb').read(); k = plan.tasten(G['P'], D); typ = L.modell(D); tab = None if typ == 'CGB' else L.grautafel(); k = [(t + lage, m) for t, m in k or []]; w = o.wege.get(nr)
        if w: k = dict(plan.andere(k)).get(w, k)
        E, K, st = L.satoru(G['B'][gba], rom, k, o.von, o.bis, o.art, False, 0, eigen=True); [U.umfaerben(b, tab) for b in [E, *K.values()]]
        V = U.Vergleich(E, K[''], K, st, vor=16 if o.art == 'voll' else 8, farbe=o.art == 'voll'); still = U.stumm(st); b, n, s = zaehle(V, K, lambda t: not still(E.g[t])); x = fehlt(E, K, still); e.update(alle=len(V.gut), bilder=b, punkte=n, stellen=s, blinkt=blinkt(K, still), fehlt=sum(q[1] - q[0] for q in x), fehltwo=[[*q, rollt(K, q[0], q[1])] for q in sorted(x, key=lambda q: q[0] - q[1])[:4]])
    except Exception as f: e.update(fehler='%s: %s' % (type(f).__name__, f), wo=traceback.format_exc()[-500:])
    e['zeit'] = round(time.time() - t0, 1); return e
PROBE = [(3164, 3580, 3700), (1564, 1600, 1700), (2564, 640, 800)]      # (games and GB frames with sprites that blink)
def probe(j):
    """-> [(what was done to the pictures, whether the count must be left, pictures and points as zaehle counts them, right?)]"""
    import copy, urteil as U; nr, rom, name, von, bis = j; L, plan, o = G['L'], G['plan'], G['o']; D = open(rom, 'rb').read(); k = plan.tasten(G['P'], D) or []; tab = None if L.modell(D) == 'CGB' else L.grautafel()
    E, K, st = L.satoru(L.Bau(o.neu), rom, k, von, bis, 'voll', False, 0, eigen=True); [U.umfaerben(b, tab) for b in K.values()]; R, F = K[''], K['obj']; r = lambda i: R.pix[R.nr[i]].copy(); f = lambda i: F.bild(i, R)
    def zusammen(i): x, y = r(i), r(i - 1); m = (y != f(i - 1)) & (x == f(i)); x[m] = y[m]; return x
    def ohne_eine(i):
        x = r(i); a, b = np.nonzero(x != f(i))
        if len(a): c = slice(a[0], a[0] + 16), slice(max(0, b[0] - 8), b[0] + 16); x[c] = f(i)[c]
        return x
    def riss(i): x = r(i); x[:72] = r(i - 2)[:72]; return x
    def kachel(i): x = r(i); x[60:68, 40:48] = r(3)[:8, :8] ^ 31; return x
    still = U.stumm(st); I = [i for i in range(3, len(R.g)) if von <= R.g[i] <= bis and R.nr[i] < len(R.pix) and R.nr[i - 2] < len(R.pix) and R.nr[i - 1] < len(R.pix)]; aus = []
    for was, soll, t in (('unverändert', 0, r), ('Blinkfiguren zusammen gezeigt', 0, zusammen), ('eine Figur fehlt', 1, ohne_eine), ('Riss', 1, riss), ('fremde Kachel', 1, kachel)):
        B = copy.copy(R); B.pix = np.stack([t(i) for i in I]); B.nr = np.arange(len(I)); B.g = R.g[I]; B.sum = U.summen(B.pix); b, n, _ = zaehle(U.Vergleich(B, R, K, st, vor=16, farbe=True), K)
        x = sum(q[1] - q[0] for q in fehlt(B, K, still)); aus.append((was, soll, b, n, x == 0 and b[0] == 0 if t is r else b[0] >= 20 and (b[2] >= .7 * b[0] if soll else x == 0 and n[2] <= .02 * n[0])))
    B = copy.copy(R); J = [i for i in I if i % 2 == 0]; B.nr = R.nr[J]; B.g = R.g[J]; x = [sum(q[1] - q[0] for q in fehlt(B, dict(K, **{'': R}), still))]      # (only every second picture shown, as the full screen may do)
    return nr, name, aus, x[0]
def selbsttest(o):
    o.nummern = ','.join(str(x[0]) for x in PROBE); o.id = {}; S = {n: (r, s) for n, r, s in __import__('bildtest').spiele(o)}; J = [(n, *S[n], a, b) for n, a, b in PROBE if n in S]; gut = len(J) == len(PROBE); print('falsche Bilder: vorher / nachbarn / nachgerechnet')
    with mp.Pool(min(o.kerne, len(J) or 1), los, (o,)) as p:
        for nr, name, aus, x in p.imap(probe, J):
            print('%d %s' % (nr, name[:44]))
            for was, soll, b, n, ok in aus: gut &= ok; print('  %-30s %4d / %4d / %4d   %s  %s' % (was, *b, 'muss übrig bleiben' if soll else 'muss verschwinden ' if b[0] else 'muss 0 sein       ', 'gut' if ok else 'FALSCH'), flush=True)
            gut &= x >= 40; print('  %-30s nie zu sehen in %d GB-Bildern   muss gefunden werden  %s' % ('nur jedes zweite Bild', x, 'gut' if x >= 40 else 'FALSCH'), flush=True)
        p.close(); p.join()
    print('Selbsttest bestanden.' if gut else 'SELBSTTEST NICHT BESTANDEN: bitte nicht damit zählen.' + ' Es fehlen Spiele in --roms.' * (len(J) < len(PROBE))); sys.exit(not gut)
def schlechter(p, art='voll'):           # the numbers in DIREKT.md: '## Vollbild', the table under 'Schlechter'
    T = open(p, encoding='utf-8').read(); w = '\n## %s\n' % dict(voll='Vollbild', normal='Normalbild')[art]; i = T.find(w); assert i >= 0, 'nicht da in %s: %s' % (p, w.strip()); T = T[i:]; a = T.index('**Schlechter in'); z = T.find('**Besser in', a); W = collections.OrderedDict()
    for l in T[a:z].split('\n'):
        f = [x.strip() for x in l.split('|')]
        if len(f) > 4 and f[1].isdigit(): W.setdefault(int(f[1]), []).append(f[3])
    return W
def main():
    q = argparse.ArgumentParser(); a = q.add_argument; a('bericht', nargs='?'); a('--probe', dest='selbst', action='store_true', help='Selbsttest'); a('--neu'); a('--alt'); a('--roms', required=True); a('--liste'); a('--plaene', required=True); a('--direkt'); a('--lagen', default='0'); a('--kerne', type=int, default=4); a('--nummern'); a('--teil', help='alle Spiele mit diesen Endziffern'); a('--von', type=int, default=200); a('--bis', type=int, default=6000)
    a('--namen', default='neu,alt'); a('--art', default='voll', choices=['voll', 'normal']); a('--vorrechnen', action='store_true', help='nur --alt rechnen und merken, --neu kommt spaeter'); o = q.parse_args(); import bildtest as BT; o.wege = BT.wege(o.direkt); teil, o.teil, o.probe = o.teil, None, None
    if o.selbst: o.neu = o.neu or o.alt or q.error('--neu fehlt'); selbsttest(o)
    if not o.bericht or not o.alt or not (o.neu or o.vorrechnen): q.error('BERICHT, --neu oder --alt fehlt')
    BAUTEN = [('alt', o.alt)] if o.vorrechnen else [('neu', o.neu), ('alt', o.alt)]
    o.id = {w: hashlib.sha1(open(f, 'rb').read()).hexdigest()[:8] for w, f in BAUTEN}
    if teil: o.teil, o.nummern = teil, None; W = collections.OrderedDict((x[0], []) for x in BT.spiele(o)); o.teil = None; wd = o.bericht + '/DIREKT.md'; [W[n].extend(w) for n, w in (schlechter(wd, o.art) if os.path.exists(wd) else {}).items() if n in W]
    else: W = collections.OrderedDict((int(x), []) for x in o.nummern.split(',')) if o.nummern else schlechter(o.bericht + '/DIREKT.md', o.art)
    LA = [int(x) for x in o.lagen.split(',')]
    NA, NB = o.namen.split(','); os.makedirs(o.bericht, exist_ok=True); ziel = o.bericht + ('/blink.jsonl' if o.art == 'voll' else '/blink_normal.jsonl'); R = {}
    key = lambda e: (e['nr'], e['bau'], e['lage'], e['von'], e['bis'])
    if os.path.exists(ziel):
        A = open(ziel, encoding='utf-8').read()
        if A and not A.endswith('\n'): open(ziel, 'a', encoding='utf-8').write('\n')      # (stopped in the middle of a line)
        for l in A.split('\n'):
            try: e = json.loads(l)
            except ValueError: continue
            if not e.get('fehler') and e.get('fassung') == FASSUNG: R[key(e)] = e
    o.nummern = ','.join(map(str, W)); S = BT.spiele(o) if W else []; J = [(n, r, s, w, f, l) for n, r, s in S for l in LA for w, f in BAUTEN if (n, o.id[w], l, o.von, o.bis) not in R]; print('%d Spiele, %d Läufe zu rechnen' % (len(S), len(J)), flush=True)
    if J:
        with mp.Pool(o.kerne, los, (o,), maxtasksperchild=12) as p, open(ziel, 'a', encoding='utf-8') as z:
            for i, e in enumerate(p.imap_unordered(lauf, J)): z.write(json.dumps(e, ensure_ascii=False, default=int) + '\n'); z.flush(); R[key(e)] = e; print('%d/%d %4d %s Lage %d %4.0f s %s' % (i + 1, len(J), e['nr'], e['wer'], e['lage'], e['zeit'], e.get('fehler') or '%s, nie zu sehen %d' % (e['bilder'], e['fehlt'])), flush=True)
            p.close(); p.join()
    if o.vorrechnen: print('Vorgerechnet: %d Läufe liegen in %s, %d mit Fehler.' % (len(R), ziel, sum(1 for e in R.values() if e.get('fehler')))); return
    za = lambda x: '{:,}'.format(x).replace(',', '.'); Z = []; kaputt = []
    for n, r, s in S:
        X = [(R[n, o.id['neu'], l, o.von, o.bis], R[n, o.id['alt'], l, o.von, o.bis]) for l in LA]
        if any(e.get('fehler') for x in X for e in x): kaputt.append(n); continue
        B = [[sum(x[j]['bilder'][m] for x in X) for m in range(3)] for j in (0, 1)]; P = [[sum(x[j]['punkte'][m] for x in X) for m in range(3)] for j in (0, 1)]
        def mehr(k, m, g): d = [x[0][k][m] - x[1][k][m] for x in X]; return 3 * sum(v > 0 for v in d) >= 2 * len(d) and sum(d) >= g * len(d) and sum(d) >= .1 * sum(x[1][k][m] for x in X)      # (direkt.py's rule)
        u = [w for w, k, g in (('Bilder', 'bilder', 8), ('Punkte', 'punkte', 4000)) if mehr(k, 2, g)]; rest = [w for w in W[n] if w in ('Risse', 'Grenzbilder zu lange')]; Z.append((n, s, B, P, u, rest, X[0][0]['stellen'], [sum(x[j]['fehlt'] for x in X) for j in (0, 1)], X[0][0]['fehltwo'], [sum(x[j].get('blinkt') or 0 for x in X) for j in (0, 1)]))
    Z.sort(key=lambda z: (not z[4], z[2][1][2] - z[2][0][2])); T = ['# %s: blinkende Figuren herausgerechnet, %s gegen %s' % (dict(voll='Vollbild', normal='Normalbild')[o.art], NA, NB), '', '%d Spiele, %d Tastenlage%s. „Nachgerechnet“: ein Punkt zählt als richtig, wenn höchstens %d GB-Bilder daneben an dieser Stelle genau diese Farbe **einer Figur** steht. Fehlende Figuren, Risse und falscher Hintergrund bleiben falsch.' % (len(Z), len(LA), 'n' * (len(LA) > 1), WEIT), '']
    kopf = ['| Nr | Spiel | falsche Bilder %s | nachgerechnet | falsche Bilder %s | nachgerechnet | Punkte nachgerechnet %s | %s | bleibt schlechter |' % (NB, NA, NB, NA), '|--:|---|--:|--:|--:|--:|--:|--:|---|']; ze = lambda z: '| %d | %s | %s | %s | %s | %s | %s | %s | %s |' % (z[0], z[1][:44].replace('|', '/'), za(z[2][1][0]), za(z[2][1][2]), za(z[2][0][0]), za(z[2][0][2]), za(z[3][1][2]), za(z[3][0][2]), ', '.join(z[4]) or '-')
    A = [z for z in Z if z[4]]; C = [z for z in Z if not z[4]]; T += ['**Bleibt schlechter: %d Spiele. Bitte ansehen.**' % len(A), ''] + (kopf + [ze(z) for z in A] + [''] + ['- %d: am meisten übrig bei GB-Bild %s' % (z[0], ', '.join('%d (%d Punkte)' % tuple(s) for s in z[6])) for z in A] + [''] if A else [])
    T += ['**Nicht mehr schlechter: %d Spiele.**' % len(C), ''] + (kopf + [ze(z) for z in C] + [''] if C else [])
    je = 60 * len(LA); d = lambda z: z[7][0] - z[7][1]; stelle = lambda z: ', '.join('%d-%d (%d/%d)%s' % (q[0], q[1], *q[3], ' **rollt**' * (len(q) > 5 and q[5] > 2)) for q in z[8][:3]) or '-'
    tab = lambda L: ['| Nr | Spiel | %s | %s | Unterschied | längste Stellen in %s: GB-Bild von-bis (Zeile/Spalte) |' % (NB, NA, NA), '|--:|---|--:|--:|--:|---|'] + ['| %d | %s | %s | %s | %+d | %s |' % (z[0], z[1][:44].replace('|', '/'), za(z[7][1]), za(z[7][0]), d(z), stelle(z)) for z in L] + ['']
    Z0 = Z; farbe = sorted((z for z in Z if any(z[7][j] > 4 * z[9][j] and all('blinkt' in R[z[0], o.id[w], l, o.von, o.bis] for l in LA) for j, w in ((0, 'neu'), (1, 'alt')))), key=lambda z: -max(z[7])); Z = [z for z in Z if z not in farbe]      # (much more than what blinks at all: not a sprite that blinks away)
    schlimm = lambda z: d(z) > je or z[7][0] > 0 and not z[7][1]; hoch = sorted((z for z in Z if schlimm(z)), key=d, reverse=True); runter = sorted((z for z in Z if d(z) < -je), key=d); gleich = sorted((z for z in Z if abs(d(z)) <= je and z[7][0] > je and not schlimm(z)), key=lambda z: -z[7][0]); schief = [z for z in Z if max(z[9]) > 200 and all(z[9]) and max(z[9]) > 1.2 * min(z[9]) and max(z[7]) > je]
    T += ['## Blinkende Figuren, die nie zu sehen sind', '', 'GB-Bilder, in denen eine auf dem GB blinkende Figur eine halbe Sekunde oder länger gar nicht auf dem Schirm steht. Kein anderes Maß zeigt das, jedes einzelne Bild ist dabei richtig. „rollt“: Das ganze Bild wandert dort um mehr als 2 Punkte je GB-Bild, das kann ein Fehlalarm sein.', '',
        '| | %s | %s |' % (NB, NA), '|---|--:|--:|', '| GB-Bilder zusammen, %d Spiele, ohne „vermutlich Farbe“ | %s | %s |' % (len(Z), za(sum(z[7][1] for z in Z)), za(sum(z[7][0] for z in Z))), '| Spiele mit mehr als %d | %d | %d |' % (je, sum(z[7][1] > je for z in Z), sum(z[7][0] > je for z in Z)), '',
        '**Schlechter als %s, um mehr als %d GB-Bilder oder ganz neu: %d Spiele. Bitte ansehen.**' % (NB, je, len(hoch)), ''] + (tab(hoch) if hoch else []) + ['**Größte Gewinne: %d Spiele um mehr als %d GB-Bilder besser%s.**' % (len(runter), je, ', die ersten 30' * (len(runter) > 30)), ''] + (tab(runter[:30]) if runter else []) + (['**Fehlt weiter, etwa gleich viel: %d Spiele%s.**' % (len(gleich), ', die ersten 30' * (len(gleich) > 30)), ''] + tab(gleich[:30]) if gleich else [])
    T += ['**Vorsicht bei:** %s. Hier blinkt schon in der Vorlage der beiden Bauten verschieden viel. Das Spiel lief anders, oder der GB-Zustand eines Baus stimmt nicht. Bitte gegen mGBA ansehen.' % ', '.join('%d (%s gegen %s)' % (z[0], za(z[9][1]), za(z[9][0])) for z in schief), ''] * bool(schief)
    T += ['**Vermutlich Farbe oder eine Figur, die nicht blinkt: %d Spiele, oben nicht mitgezählt.** Hier ist „nie zu sehen“ mehr als viermal so groß wie alles, was in der Vorlage blinkt. Meist steht die Figur da, nur in falschen Farben (2861). Es kann aber auch eine feste Figur sein, die wirklich fehlt (2364: ein Buchstabe der Anzeige). Steigt die Zahl gegenüber %s, bitte ansehen.' % (len(farbe), NB), ''] + (tab(farbe) if farbe else [])
    Z = Z0; g = [z for z in Z if z[5]]; T += ['Risse und Grenzbilder zählt dieses Skript nicht nach, sie stehen weiter in DIREKT.md: %s.' % ', '.join('%d (%s)' % (z[0], ', '.join(z[5])) for z in g), ''] * bool(g) + ['**Nicht gerechnet (Fehler): %s**' % ', '.join(map(str, kaputt)), ''] * bool(kaputt)
    open(o.bericht + ('/BLINK.md' if o.art == 'voll' else '/BLINK_normal.md'), 'w', encoding='utf-8').write('\n'.join(T) + '\n')
    with open(o.bericht + ('/blink.tsv' if o.art == 'voll' else '/blink_normal.tsv'), 'w', encoding='utf-8') as f:
        f.write('Nr\tSpiel\t' + '\t'.join('%s %s\t%s' % (t, NA, NB) for t in ('falsche Bilder', 'Bilder nachbarn', 'Bilder nachgerechnet', 'falsche Punkte', 'Punkte nachbarn', 'Punkte nachgerechnet')) + '\tnie zu sehen %s\t%s\tVorlage blinkt %s\t%s\tbleibt schlechter\n' % (NA, NB, NA, NB))
        for z in Z: f.write('\t'.join(map(str, [z[0], z[1], *[z[k][j][m] for k in (2, 3) for m in range(3) for j in (0, 1)], *z[7], *z[9], ','.join(z[4])])) + '\n')
    print('\n'.join(T))
if __name__ == '__main__': main()
