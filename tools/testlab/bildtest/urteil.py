"""urteil.py: compares the pictures of the runs and says what is wrong in them. A place that differs becomes a region (8x8 cells that touch), regions that follow each other in time an event, events of one kind at one place a finding"""
import numpy as np, collections, copy
VOR, NACH = 10, 3            # GB frames: how long before and behind the frame counter a picture of mGBA may have been the one shown
REG = ['LCDC', 'SCY', 'SCX', 'BGP', 'OBP0', 'OBP1', 'WY', 'WX', 'VBK', 'HDMA', 'BG-Farben', 'OBJ-Farben', 'OAM-DMA', 'STAT', 'LYC']
def rgb(a): return np.stack([(a & 31) * 255 // 31, (a >> 5 & 31) * 255 // 31, (a >> 10 & 31) * 255 // 31], -1).astype(np.uint8)
class Suche:                 # which pictures of a run (g: GB frame, nr: picture, a frame each) were there around a GB frame
    def __init__(s, B): s.B = B; s.g = B.g
    def um(s, a, b): i, j = np.searchsorted(s.g, a, 'left'), np.searchsorted(s.g, b, 'right'); return i, j
def summen(pix):             # checksums of pictures, as bildspeicher.h makes them
    q = pix.reshape(len(pix), -1).view(np.uint64); h = np.full(len(pix), 0x243F6A8885A308D3, np.uint64); m = np.uint64(0x9E3779B97F4A7C15); r = np.uint64(29)
    with np.errstate(over='ignore'):
        for i in range(q.shape[1]): h = (h ^ q[:, i]) * m; h ^= h >> r
    return h
def umfaerben(B, tab):       # a run's pictures with the colours of the table
    if tab is not None: B.pix = tab[B.pix]; B.sum = summen(B.pix) if len(B.pix) else B.sum
    return B
def abstand(a, b):           # how far two sets of colours are apart on average: 0 to 31 (the channel that differs most)
    return round(float(np.max([np.abs((a >> k & 31).astype(int) - (b >> k & 31).astype(int)) for k in (0, 5, 10)], axis=0).mean()), 1)
def zellen(D):               # regions of a mask: [(y0, y1, x0, x1, points, mask of its own)]
    z = D.reshape(18, 8, 20, 8).any((1, 3)); out = []; frei = z.copy()
    while frei.any():
        y, x = np.argwhere(frei)[0]; st = [(y, x)]; frei[y, x] = False; m = np.zeros((18, 20), bool)
        while st:
            y, x = st.pop(); m[y, x] = True
            for b in range(max(0, y - 1), min(18, y + 2)):
                for a in range(max(0, x - 1), min(20, x + 2)):
                    if frei[b, a]: frei[b, a] = False; st.append((b, a))
        d = D & np.repeat(np.repeat(m, 8, 0), 8, 1); ys, xs = np.nonzero(d); out.append((int(ys.min()), int(ys.max()), int(xs.min()), int(xs.max()), len(ys), d))
    return out
def gleiche_form(a, b):      # two cut-outs: the same shapes, only other colours? (every colour of one stands for one of the other, both ways)
    p = np.unique(np.stack([a.reshape(-1), b.reshape(-1)], 1), axis=0); return len(p) == len(np.unique(p[:, 0])) == len(np.unique(p[:, 1]))
def zuordnung(a, b):         # colours of a -> those of b, if every colour of a stands for one of b (else None)
    p = np.unique(a.reshape(-1).astype(np.uint32) << 16 | b.reshape(-1)); q = p >> 16; return None if len(np.unique(q)) != len(p) else dict(zip(q.tolist(), (p & 0xFFFF).tolist()))
def blende(P, R, andere):
    """the same picture in other colours all over: a fade. True: a step of it that mGBA shows a little sooner or later (nobody sees that), False: colours that never go together there, None: no fade"""
    m = zuordnung(R, P)
    if m is None or len(m) < 2: return None
    for A in andere:
        z = zuordnung(R, A)
        if z is not None and all(z[k] == v for k, v in m.items()): return True
    hell = lambda c: (c & 31) + (c >> 5 & 31) + (c >> 10 & 31); H = [zuordnung(R, A) for A in andere]; H = [z for z in H if z is not None]      # (between two steps: every colour lies between those of the pictures around it)
    if H and all(min(hell(z[k]) for z in H + [{k: k for k in m}]) - 3 <= hell(v) <= max(hell(z[k]) for z in H + [{k: k for k in m}]) + 3 for k, v in m.items()): return True
    return False
def art_von(P, d, box, R, ohne, win, andere):
    """what is wrong in this region. P: Satoru's picture (in mGBA's colours), R: the one it should be, ohne: without sprites, win: without the window, andere: mGBA's pictures around it"""
    y0, y1, x0, x1 = box; n = int(d.sum()); obj = R != ohne; wi = R != win; s = slice(y0, y1 + 1), slice(x0, x1 + 1); fo = int((d & obj & (P == ohne)).sum()); fw = int((d & wi & (P == win)).sum()); io = int((d & obj).sum()); iw = int((d & wi).sum())
    if n > 4000 or (y1 - y0 + 1) * (x1 - x0 + 1) > 12000:
        b = blende(P, R, andere)
        if b is not None: return 'Blende versetzt' if b else 'Farbe: Blende'
    if any((A[s] == P[s]).all() for A in andere): return 'Mischbild'      # (exactly this part, but from another GB picture)
    if fw > .6 * n and fw >= fo: return 'Fenster fehlt'
    if fo > .6 * n: return 'Figur fehlt'
    Y0, Y1, X0, X1 = y0 & ~7, y1 | 7, x0 & ~7, x1 | 7; Z = slice(Y0, Y1 + 1), slice(X0, X1 + 1); wer = 'Figur' if io > .6 * n else 'Fenster' if iw > .6 * n else 'Hintergrund'
    if gleiche_form(P[Z], R[Z]) or wer == 'Figur' and gleiche_form(P[Z][obj[Z]], R[Z][obj[Z]]) and not (d[Z] & ~obj[Z]).any(): return 'Farbe: ' + wer
    e = R[d]; w = P[d]
    if n >= 12 and len(np.unique(np.stack([e, w], 1), axis=0)) == len(np.unique(e)) <= 6 and len(np.unique(w)) <= len(np.unique(e)): return 'Farbe: ' + wer      # (parts of a shape, each of its colours another one all over it)
    if fo > .25 * n: return 'Figur unvollständig'
    return wer + ' falsch'
def verschoben(P, Q, box):   # is a region the right one, only up to 4 lines or columns off? -> (lines, columns) or None
    y0, y1, x0, x1 = box
    if (y1 - y0) < 5 or (x1 - x0) < 5: return None
    a, b, c, d = max(4, y0), min(139, y1) + 1, max(4, x0), min(155, x1) + 1; T = P[a:b, c:d]
    if T.size < 60 or len(np.unique(T)) < 2: return None
    w = [(int((T != Q[a - i:b - i, c - j:d - j]).sum()), abs(i) + abs(j), i, j) for i in range(-4, 5) for j in range(-4, 5) if i or j]; f = min(w); return (f[2], f[3]) if f[0] <= .3 * (T != Q[a:b, c:d]).sum() else None      # (its edges differ: what is beside it stands where it was)
class Vergleich:
    """S: a run of Satoru against V: the run it should look like (the reference from its own state, or its ideal run). R: the reference {'': , 'obj': , 'win': }, st: its states. zu: V is the ideal run: which frame of R belongs to each of its frames"""
    def __init__(s, S, V, R, st, zu=None, vor=VOR, nach=NACH, mg=None, farbe=False):
        s.S, s.V, s.R, s.st, s.zuV, s.mg = S, V, R, st, zu, mg; su = Suche(V); s.gut = np.zeros(len(S.g), bool); s.zu = np.full(len(S.g), -1); s.fehl = {}; merk = {}; wo = collections.defaultdict(list); [wo[int(x)].append(i) for i, x in enumerate(V.sum)]
        auch = collections.defaultdict(list)
        if zu is not None: [auch[int(R[''].sum[q])].append(int(g)) for g, q in zip(R[''].g, R[''].nr)]      # (against the ideal run: a picture of the reference is right as well)
        for o in ('ende', 'frueh', 'spaet') + ('farbe', 'farbe2', 'farbe3', 'farbe4') * farbe: [auch[int(R[o].sum[q])].append(int(g)) for g, q in zip(R[o].g, R[o].nr) if q < len(R[o].sum)]      # and one with all of the video RAM as it was at the end of a frame, or with what is written at a line's end counted for that line
        if mg: [auch[int(mg[0].sum[mg[0].nr[j]])].append(int(R[''].g[i])) for i, j in enumerate(mg[1]) if j >= 0]      # and what mGBA itself shows at that moment of the game (it is nearer to the GB where a register is written in the middle of a line). mg: its run, and which frame of it belongs to each of the reference's
        for t, (g, p) in enumerate(zip(S.g, S.nr)):
            a, b = su.um(g - vor, g + nach); h = int(S.sum[p])
            if b <= a: s.gut[t] = True; continue
            c = V.nr[a:b]; j = [q for q in wo.get(h, ()) if (c == q).any()]
            if j: s.gut[t] = True; s.zu[t] = a + int(np.nonzero(c == j[0])[0][-1]); continue
            x = [x for x in auch.get(h, ()) if g - vor <= x <= g + nach]
            if x: s.gut[t] = True; s.zu[t] = min(len(V.g) - 1, int(np.searchsorted(V.g, x[-1]))); continue
            u = np.unique(c); key = (int(p), u.tobytes())
            if key not in merk: d = (V.pix[u] != S.pix[p]).reshape(len(u), -1).sum(1); merk[key] = (int(u[int(d.argmin())]), int(d.min()))
            q, n = merk[key]; s.zu[t] = a + int(np.nonzero(c == q)[0][-1]); s.fehl[t] = (int(p), q, n)
        s.recht = {}      # (picture, the one it should be) -> its lines that are as another reading of the same GB frame has them ('ende', 'frueh', 'spaet'): no error
        for t, (p, q, n) in list(s.fehl.items()):
            if (p, q) not in s.recht:
                P = S.pix[p]; d = (P != V.pix[q]).any(1); z = np.zeros(144, bool); i = s.vorlage(t)
                for o in ('', 'ende', 'frueh', 'spaet'):
                    if 0 <= i < len(R[o].nr) and R[o].nr[i] < len(R[o].pix): z |= (R[o].pix[R[o].nr[i]] == P).all(1)
                for o in ('farbe', 'farbe2', 'farbe3', 'farbe4') * farbe:      # (the full screen, at full speed: a picture with colours written in its lines gets those of a later one all over)
                    for h in range(max(0, i), min(i + 9, len(R[o].nr))):
                        if R[o].nr[h] < len(R[o].pix): z |= (R[o].pix[R[o].nr[h]] == P).all(1)
                if zu is not None:      # (against the ideal run, which leaves GB frames out: what is as in the frame of the reference that comes nearest is right, too. A fade with half of the new colours is such a frame, there for one picture on a GB)
                    g = int(S.g[t]); u = np.unique(R[''].nr[np.searchsorted(R[''].g, g - vor):np.searchsorted(R[''].g, g + nach + 1)]); u = u[u < len(R[''].pix)]
                    if len(u):
                        k = (R[''].pix[u] != P).reshape(len(u), -1).sum(1)
                        if k.min() < n: z |= (R[''].pix[u[int(k.argmin())]] == P).all(1)
                s.recht[p, q] = z & d, bool((z | ~d).all())
            if s.recht[p, q][1]: s.gut[t] = True; del s.fehl[t]
    def vorlage(s, t):       # the frame of the reference that belongs to the picture of frame t
        i = s.zu[t]; return i if s.zuV is None or i < 0 else s.zuV[i]
    def ereignisse(s, meld=lambda t: True):
        """-> [event: dict(t: frames, g: GB frames, box, n points, p picture, q picture it should be, i frame of the reference)]"""
        cache = {}; offen = []; fertig = []; letzt = -9
        for t in sorted(s.fehl):
            if not meld(t): continue
            if t != letzt + 1: fertig += offen; offen = []
            letzt = t; p, q, n = s.fehl[t]
            if (p, q) not in cache:
                m = s.S.pix[p] != s.V.pix[q]; z = getattr(s, 'recht', {}).get((p, q))
                if z is not None: m[z[0]] = False
                cache[p, q] = zellen(m)
            for y0, y1, x0, x1, n, d in cache[p, q]:
                e = next((e for e in offen if e['t'][-1] == t - 1 and e['box'][0] <= y1 + 8 and y0 <= e['box'][1] + 8 and e['box'][2] <= x1 + 8 and x0 <= e['box'][3] + 8 and max(n, e['z']) <= 8 * min(n, e['z']) + 400), None)      # (much more or much less than in the frame before: something else. One white picture in 675 with a small thing wrong was 675 white ones)
                if e is None: e = dict(t=[], g=[], n=0, max=0, v={}, weit=[y0, y1, x0, x1]); offen.append(e)
                e['t'].append(t); e['g'].append(int(s.S.g[t])); e['z'] = n; e['n'] += n; e['max'] = max(e['max'], n); e['box'] = [y0, y1, x0, x1]; b = e['weit']; e['weit'] = [min(b[0], y0), max(b[1], y1), min(b[2], x0), max(b[3], x1)]; v = e['v'].setdefault((p, q, y0, y1, x0, x1), [0, n, t, d]); v[0] += 1
            weg = [e for e in offen if e['t'][-1] < t]; fertig += weg; offen = [e for e in offen if e['t'][-1] == t]
        fertig += offen
        for e in fertig: k, v = max(e.pop('v').items(), key=lambda x: x[1][0] * min(x[1][1], 200)); e.update(p=k[0], q=k[1], eng=k[2:], bei=v[2], d=v[3], n_=v[1])
        return fertig
    def benenne(s, e):
        i = s.vorlage(e['bei']); R = s.R; r = R['']; e['i'] = int(i); e['reg'] = []
        P = s.S.pix[e['p']]; Q = s.V.pix[e['q']]; e['fern'] = abstand(P[e['d']], Q[e['d']])
        if i < 0: e['art'] = 'Bild falsch'; return
        o, w = R['obj'].bild(i, r), R['win'].bild(i, r); y0, y1, x0, x1 = e['eng']; f = slice(y0, y1 + 1), slice(x0, x1 + 1)
        if s.zuV is None: a, b = max(0, i - 12), min(len(r.g), i + 10); andere = [r.pix[x] for x in np.unique(r.nr[a:b]) if x != e['q']]
        else:
            if not (r.bild(i)[f] == Q[f]).all(): o = w = Q       # (what the reference has there is not what the ideal run shows)
            j = s.zu[e['bei']]; V = s.V; andere = [V.pix[x] for x in np.unique(V.nr[max(0, j - 20):j + 16]) if x != e['q']]
        e['art'] = art_von(P, e['d'], e['eng'], Q, o, w, andere); st = s.st[i]; S = st['s']; oam = st['oam']; h = 16 if st['r'][0] & 4 else 8
        an = (R['obj'].bild(i, r) != r.bild(i)).any()      # (sprites on somewhere in this picture: LCDC as noted is the one of line 144, and a status bar often has them off)
        if s.mg:
            M, zuM = s.mg; J = {int(zuM[j]) for j in range(max(0, i - 3), min(len(zuM), i + 4)) if zuM[j] >= 0}
            if any((M.pix[M.nr[j]][f] == P[f]).all() for j in J): e['art'] = 'wie mGBA'; return
        if e['art'] not in ('Figur fehlt', 'Fenster fehlt'):      # the game writes tiles or maps while the lines are shown: the GB's own picture is torn there, and Satoru shows them as they were at one time, the end of a frame: no harm
            z = R['ende']; J = [j for j in range(max(0, i - 3), min(len(z.g), i + 4)) if z.nr[j] < len(z.pix)]
            if any((z.pix[z.nr[j]][f] == P[f]).all() for j in J): e['art'] = 'Kacheln im laufenden Bild gewechselt'
        if st['r'][13] < 2 and an and e['art'] not in ('Fenster fehlt', 'Kacheln im laufenden Bild gewechselt') and e['n_'] < 1500:      # a grey game: where sprites lie over each other, the one with the smaller X is on top. Another one here?
            Y, X = np.nonzero(e['d']); ob = oam[:, 0].astype(int) - 16; li = oam[:, 1].astype(int) - 8; m = (Y[:, None] >= ob) & (Y[:, None] < ob + h) & (X[:, None] >= li) & (X[:, None] < li + 8)
            if ((m.sum(1) > 1) & (m.argmax(1) != np.where(m, li, 999).argmin(1))).mean() > .7: e['art'] = 'Figuren in falscher Reihenfolge übereinander'
        if e['art'] not in ('Figur fehlt', 'Fenster fehlt', 'Kacheln im laufenden Bild gewechselt', 'Figuren in falscher Reihenfolge übereinander') and (e['art'] != 'Mischbild' or getattr(s, 'zeilen', False)):      # (a tear in a picture that moves is a shift, too: only against mGBA's own run)
            v = verschoben(P, Q, e['eng'])
            if v: e['art'] = 'verschoben: ' + ' und '.join(x for x in ('%d Zeile%s' % (abs(v[0]), 'n' * (abs(v[0]) > 1)) if v[0] else '', '%d Spalte%s' % (abs(v[1]), 'n' * (abs(v[1]) > 1)) if v[1] else '') if x); e['weg'] = abs(v[0]) + abs(v[1])
            if v and abs(v[0]) == 1 and not v[1] and (w[f] != Q[f]).any(1).mean() > .5: e['art'] = 'Fenster eine Zeile versetzt'      # (its own line counter: whether the line in which it is switched off still counts is a matter of a few dots. King of Fighters '96: full screen as in mGBA, the normal picture a line off)
        e['reg'] = [REG[k] for k in range(12) if (S[max(0, y0 - 1):y1 + 1] >> k & 1).any()]
        z = [int(((oam[:, 0].astype(int) - 16 <= y) & (y < oam[:, 0].astype(int) - 16 + h)).sum()) for y in range(y0, y1 + 1)]; e['figuren'] = max(z)
        if an and (e['art'] in ('Hintergrund falsch', 'Figur falsch', 'Fenster falsch', 'Farbe: Hintergrund') or e['figuren'] > 10 and e['art'] == 'Mischbild' and x1 - x0 < 100):      # a sprite more than the reference has there? (all the rectangles of the sprite table; more than 10 on a line: the GB leaves out the rest, Satoru draws it: no harm)
            m = np.zeros((144, 160), bool)
            for y, x in oam[:, :2].astype(int): m[max(0, y - 16):max(0, y - 16 + h), max(0, x - 8):max(0, x)] = True
            d = e['d']; n = int(d.sum())
            if (d & m & (Q == o)).sum() > .6 * n: e['art'] = 'Figur über der 10er-Grenze' if e['figuren'] > 10 else 'Figur zu viel'
def halbe(r):
    """r: the reference. The GB frames that are half as the one before and half as the one after, with more than 300 points different in each half: a game that loads new colours or tiles while the lines are drawn. On a GB they are there for 1/60 s"""
    H = set(); merk = {}
    def gleich(i, j):
        if (i, j) not in merk: merk[i, j] = (r.pix[i] == r.pix[j]).all(1)
        return merk[i, j]
    for j in range(1, len(r.g) - 1):
        a, b, c = (int(r.nr[j + d]) for d in (-1, 0, 1))
        if a == b or b == c or a == c or r.g[j - 1] != r.g[j] - 1 or r.g[j + 1] != r.g[j] + 1 or max(a, b, c) >= len(r.pix): continue
        x, y = gleich(b, a), gleich(b, c); p, q = 144 if x.all() else int(np.argmin(x)), 144 if y.all() else int(np.argmin(y[::-1]))
        if min(p, q) >= 8 and p + q >= 104 and int((r.pix[a][:p] != r.pix[c][:p]).sum()) > 300 and int((r.pix[a][144 - q:] != r.pix[c][144 - q:]).sum()) > 300: H.add(int(r.g[j]))
    return H
def zu_lange(E, r, H):
    """how long a run at full speed shows them: [how many, pictures beyond the first of each, the longest, [(GB frame, pictures) of the four longest]]"""
    merk = {}; S = []; letzt = None
    for g, i in zip(E.g, E.nr):
        nah = [x for x in range(int(g) - 9, int(g) + 2) if x in H]
        if not nah: letzt = None; continue
        k = int(i), nah[0]
        if k not in merk:
            j = np.arange(np.searchsorted(r.g, int(g) - 9), np.searchsorted(r.g, int(g) + 2)); j = j[r.nr[j] < len(r.pix)]; d = (r.pix[r.nr[j]] != E.pix[int(i)]).reshape(len(j), -1).sum(1)
            merk[k] = int(r.g[j[len(j) - 1 - int(d[::-1].argmin())]]) if len(j) and d.min() < 1500 else None
        w = merk[k]
        if w not in H: letzt = None; continue
        if w == letzt: S[-1][1] += 1
        else: S.append([w, 1]); letzt = w
    return [len(S), sum(n - 1 for _, n in S), max([n for _, n in S], default=0), sorted(S, key=lambda x: -x[1])[:4]]
def nachbar(V, meld=lambda t: True):
    """a second count, beside the findings: a point of a wrong picture is let pass if the picture before or after the one it should be (the nearest other ones) has it so. What blinks from frame to frame and is on screen all the time (Satoru's full screen adds sprites that blink) does not count then,
    nor does a piece that is a frame old: that is what the findings are for. V: a Vergleich -> [pictures with points left, those points, how many pictures were wrong before, their points, [(GB frame, points) of the four worst]]"""
    r = V.R['']; merk = {}; B = n = B0 = n0 = 0; L = []
    for t in sorted(V.fehl):
        if not meld(t): continue
        p, q, z = V.fehl[t]; i = V.vorlage(t); k = p, q, i
        if k not in merk:
            P = V.S.pix[p]; m = P != V.V.pix[q]; z = V.recht.get((p, q)); 
            if z is not None: m = m & ~z[0][:, None]
            a = int(m.sum())
            for d in (-1, 1):
                j = i
                while 0 <= j < len(r.nr) and r.nr[j] == r.nr[i]: j += d
                if 0 <= i < len(r.nr) and 0 <= j < len(r.nr) and r.nr[j] < len(r.pix): m = m & (P != r.pix[r.nr[j]])
            merk[k] = a, int(m.sum())
        a, b = merk[k]; B0 += a > 0; n0 += a; B += b > 0; n += b; b and L.append((int(V.S.g[t]), b))
    return [B, n, B0, n0, sorted(L, key=lambda x: -x[1])[:4]]
def stumm(st, von=10, nach=4):           # GB frames at which nothing can be said: the LCD off, the SGB mask on or Satoru's loading notice there around them. -> a test for a GB frame
    m = int(st['f'].max()) + 40; a = np.zeros(m, bool); f = st['f'][(st['r'][:, 15] != 0) | (st['r'][:, 12] != 0)].astype(int); b = a.copy()
    for k in range(-nach, von + 1): x = f + k; b[x[(x >= 0) & (x < m)]] = True
    return lambda g: g >= m or bool(b[g])
def zustand(st, typ='CGB'):  # a word for the GB's state at the end of every frame: video RAM, sprite table, LCDC, SCY, SCX, WY, WX and the colours (grey games: BGP, OBP0, OBP1)
    r = st['r'][:, [0, 2, 3, 10, 11] if typ == 'CGB' else [0, 2, 3, 10, 11, 7, 8, 9]]; p = st['pal'] & 0x7FFF if typ == 'CGB' else np.zeros((len(st), 1), np.uint16)
    return [hash((int(v), o.tobytes(), x.tobytes(), q.tobytes())) for v, o, x, q in zip(st['v'], st['oam'], r, p)]
def gegen_mgba(K, stK, M, stM, weit=40, typ='CGB'):
    """the reference from Satoru's state against mGBA's own run of the game: where the state of the GB is the same but the picture is not, writes during the lines come at another line. Where the state is another one the game itself runs another way (random numbers, waiting): only counted
    -> what ereignisse and benenne need (as Vergleich), {frames: the same picture, the same state but another picture, another state}, matched frames"""
    r, m = K[''], M; zK, zM = zustand(stK, typ), zustand(stM, typ); wo, zs = collections.defaultdict(list), collections.defaultdict(list); hK, hM = r.sum[r.nr], m.sum[m.nr]
    for j, h in enumerate(hM): wo[int(h)].append(j)
    for j, z in enumerate(zM): zs[z].append(j)
    v = Vergleich.__new__(Vergleich); v.mg = None; v.S, v.V, v.R, v.st, v.zuV = r, m, K, stK, None; v.gut = np.zeros(len(r.g), bool); v.zu = np.full(len(r.g), -1); v.fehl = {}; o = 0; v.lage = np.zeros(len(r.g), int); anders = np.zeros(len(r.g), bool)
    gM = m.g.tolist()
    for i, g in enumerate(r.g.tolist()):
        L = [j for j in wo.get(int(hK[i]), ()) if abs(gM[j] - g - o) <= weit]
        if L:
            j = min(L, key=lambda j: abs(gM[j] - g - o)); v.gut[i] = True; v.zu[i] = j
            if i and hK[i] != hK[i - 1]: o = gM[j] - g
            v.lage[i] = j; continue
        L = [j for j in zs.get(zK[i], ()) if abs(gM[j] - g - o) <= 12]
        if L: j = min(L, key=lambda j: int((m.pix[m.nr[j]] != r.pix[r.nr[i]]).sum())); v.zu[i] = j; v.fehl[i] = (int(r.nr[i]), int(m.nr[j]), 0)
        else: anders[i] = True
        v.lage[i] = v.zu[i] if v.zu[i] >= 0 else np.searchsorted(m.g, g + o)
    v.zeilen = True; v.vorlage = lambda t: t; return v, dict(gleich=int(v.gut.sum()), bild_anders=len(v.fehl), zustand_anders=int(anders.sum()), ab=int(r.g[np.argmax(anders)]) if anders.any() else 0), v.zu
def verdacht(v, stK, stM, grau, lang=180):
    """tiles, maps or sprites that got lost on the way: where the work RAM is the same as in mGBA's run, but the video RAM or the sprite table is not, for a long time. v: from gegen_mgba -> like v, with the frames whose picture is
    another one as well as its errors; [(256 bytes of video RAM, first and last GB frame, frames)] that differ although the RAM is the same"""
    n, w = 32 if grau else 128, copy.copy(v); w.fehl = {}; w.zu = v.zu.copy(); seit = {}; aus = []; r, m = v.S, v.V; nv = 32 if grau else 64; anfang = None; RK, RM, VK, VM = stK['sr'][:, :n], stM['sr'][:, :n], stK['sv'][:, :nv], stM['sv'][:, :nv]
    for i in range(min(len(stK), len(r.g))):
        a = max(0, v.lage[i] - 12); b = min(len(stM), a + 25)
        if b <= a: continue
        e = (RM[a:b] == RK[i]).sum(1); j = a + int(e.argmax()) if e[min(len(e) - 1, v.lage[i] - a)] < e.max() else min(b - 1, int(v.lage[i])); d = VM[j] != VK[i]
        if anfang is None: anfang = d.copy(), VK[i].copy(), VM[j].copy()
        if e.max() < n - 3: d = np.zeros(nv, bool)       # (the game itself goes another way)
        elif d.any() or (stM['oam'][j] != stK['oam'][i]).any():
            if r.sum[r.nr[i]] != m.sum[m.nr[j]] and i not in v.fehl: w.fehl[i] = (int(r.nr[i]), int(m.nr[j]), 0); w.zu[i] = j
        d &= ~(anfang[0] & (VK[i] == anfang[1]) & (VM[j] == anfang[2]))      # (never written since the start: what was there before)
        for p in np.nonzero(d)[0]: seit.setdefault(int(p), i)
        for p in [p for p in seit if not d[p]]: x = seit.pop(p); i - x >= lang and aus.append((p, int(r.g[x]), int(r.g[i]), i - x))
    aus += [(p, int(r.g[x]), int(r.g[-1]), len(r.g) - x) for p, x in seit.items() if len(r.g) - x >= lang]; return w, sorted(aus)
def stufe(m, L): return 2 if m >= 1500 and L >= 3 or m >= 150 and L >= 60 or m >= 30 and L >= 600 else 1 if m >= 1500 or m >= 300 and L >= 4 or m >= 40 and L >= 12 or m >= 20 and L >= 120 else 0
def stelle(ev):              # a finding's heaviest place. ev: [(first GB frame, frames, points, box, last GB frame)]. Of events about as large (a factor of 4) together, what flickers counts as a whole: -> (its level, dict)
    G = collections.defaultdict(list)
    for e in ev: G[int(np.log2(max(1, e[2])) // 2)].append(e)
    b = [(stufe(sum(e[1] * e[2] for e in v) / sum(e[1] for e in v), sum(e[1] for e in v)), sum(e[2] * min(600, e[1]) for e in v), v) for v in G.values()]; v = max(b, key=lambda x: x[:2])[2]; e = max(v, key=lambda e: e[2] * min(600, e[1]))
    return max(x[0] for x in b), dict(ab=e[0], dauer=e[1], gb=e[4] - e[0] + 1, punkte=round(e[2]), zeilen=e[3][:2], spalten=e[3][2:], mal=len(v), bilder=sum(x[1] for x in v))
def funde(E, kurz=False):
    """events of one kind at one place -> findings, the heaviest first"""
    F = []
    for e in sorted(E, key=lambda e: e['t'][0]):
        y0, y1, x0, x1 = e['weit']; ganz = x1 - x0 > 110
        f = next((f for f in F if f['art'] == e['art'] and f['ganz'] == ganz and f['box'][0] <= y1 + 12 and y0 <= f['box'][1] + 12 and (ganz or f['box'][2] <= x1 + 24 and x0 <= f['box'][3] + 24)), None)
        if f is None: f = dict(art=e['art'], reg=set(), ganz=ganz, box=[y0, y1, x0, x1], mal=0, bilder=0, punkte=0, lang=0, max=0, wo=[], figuren=0, fern=0, ev=[]); F.append(f)
        b = f['box']; f['box'] = [min(b[0], y0), max(b[1], y1), min(b[2], x0), max(b[3], x1)]; f['mal'] += 1; f['bilder'] += len(e['t']); f['punkte'] += e['n']; f['lang'] = max(f['lang'], len(e['t'])); f['reg'] |= set(e['reg']); f['figuren'] = max(f['figuren'], e.get('figuren', 0)); f['fern'] = max(f['fern'], e['fern']); len(f['wo']) < 12 and f['wo'].append([e['g'][0], len(e['t']), e['max']]); f['ev'].append((e['g'][0], len(e['t']), e['n'] / len(e['t']), list(e['weit']), e['g'][-1]))
        if e['n_'] * min(60, len(e['t'])) > f['max'] * min(60, f.get('bl', 0)): f.update(max=e['n_'], bl=len(e['t']), bei=e)
    for f in F:
        f['mittel'] = round(f['punkte'] / f['bilder']); f['reg'] = [x for x in REG if x in f['reg']]
        n, f['stelle'] = stelle(f.pop('ev')); f['schwere'] = ('klein', 'mittel', 'groß')[n]      # (not from the sums: five pictures with 10,000 points and 500 with 30 are not 500 with 130)
        if f['fern'] < 3 or f['fern'] < 5 and f['lang'] <= 5 or f['art'].startswith(('Kacheln im', 'Figur über', 'Blende versetzt', 'Fenster eine Zeile')): f['schwere'] = 'klein'      # (colours so close that nobody sees it, or a step of a fade: Satoru leaves out steps of up to 4 of 31 in the lines; harmless)
        elif f['schwere'] == 'groß' and (f['box'][1] - f['box'][0] < 2 or f['bei'].get('weg', 9) < 3): f['schwere'] = 'mittel'      # (a line or two, or the right thing a point beside its place)
    return sorted(F, key=lambda f: ({'groß': 0, 'mittel': 1, 'klein': 2}[f['schwere']], -f['punkte']))
