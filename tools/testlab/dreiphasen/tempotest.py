#!/usr/bin/env python3
"""tempotest.py - Drei-Phasen-Tempotest fuer die Homepage (Nachfolger von meas3.py, gleiche Phasen und Tasten wie v1.20).

  python3 tempotest.py AUS --bau satoru.gba [--teil 0,5 | --nummern 81,4001] [--arten N,V,GN,GV] [--kerne 4]
                       [--uebersetzt ORDNER]          uebersetzte Abbilder ORDNER/NR_voll.gba, NR_normal.gba (Arten TV, TN)
  python3 tempotest.py --tabelle AUS...  > 3pt_v130.tsv

Umgebung: GBTEST (tools/gbtest mit build/gbaharness), ROMS, LISTE (romliste_gesamt.tsv), PLAENE (plaene_gesamt.json.gz)
satoru.elf muss neben satoru.gba liegen. Laeuft wieder an, wo es aufgehoert hat (AUS/tempo.jsonl).
Phasen in GB-Bildern: Intro 300-1200, A 4200-5400, B 10400-11600; Fanversionen (4001-4051) nur mit --nummern.
Tempo = GB-Bilder je GBA-Bild in %. N Normalbild, V Vollbild (Automatik), GN/GV dasselbe im GB-Modus (Optionen: GB mode
Classic), nur Farbspiele, die auch auf dem Game Boy laufen (Kopfbyte $143 = 80). st = Anteil gleicher Bilder (alle 60
GB-Bilder) in Prozent je Phase: ab 90 steht das Bild, dann Pause/Menue pruefen."""
import sys, os, json, gzip, struct, tempfile, shutil, hashlib, time
from multiprocessing import Pool
sys.path.insert(0, os.environ['GBTEST'])
from harness import Harness, Satoru, symbols
A = sys.argv[1:]
def opt(n, d=None):
    if n in A: i = A.index(n); v = A[i + 1]; del A[i:i + 2]; return v
    return d
PH = [('i', 300, 1200), ('a', 4200, 5400), ('b', 10400, 11600)]
def gb_stelle(elf, adr):
    """Dateiadresse (im .gba) des Anfangswerts einer Variablen im schnellen RAM"""
    e = open(elf, 'rb').read(); po, = struct.unpack_from('<I', e, 28); pn, = struct.unpack_from('<H', e, 44)
    for i in range(pn):
        t, o, v, m, g = struct.unpack_from('<5I', e, po + 32 * i)
        if t == 1 and v <= adr < v + g and m >= 0x8000000: return m - 0x8000000 + adr - v
def plan(P, rom, gb):
    h = hashlib.sha1(rom).hexdigest()[:8]; w = ['_cgb', '_dmg'] if rom[0x143] & 0x80 and not gb else ['_dmg', '_cgb']
    for x in w:
        if h + x in P: return P[h + x]['ev']
def lauf(j):
    nr, name, pfad, art, img, gbpos, sy, ev = j; t0 = time.time(); d = tempfile.mkdtemp(dir='/dev/shm'); r = dict(nr=nr, name=name, art=art)
    try:
        if art[0] == 'T': shutil.copy(img, d + '/x.gba')
        else:
            b = bytearray(open(img, 'rb').read())
            if art[0] == 'G': assert b[gbpos] == 2, 'GB-Modus: Anfangswert %d' % b[gbpos]; b[gbpos] = 0
            open(d + '/x.gba', 'wb').write(bytes(b) + open(pfad, 'rb').read())
        h = Harness(d + '/x.gba', save=d + '/x.sav', sram_kb=64); s = Satoru(h, sy); h.frames(120); h.write(sy['stretchmode'], bytes([art[-1] == 'V'])); h.frames(2)
        E = sorted([(f, 0, m) for f, m, n in ev] + [(f + n, -1, 0) for f, m, n in ev] + [(x, 1, 0) for p in PH for x in p[1:]] + [(x, 2, 0) for p in PH for x in range(p[1] + 30, p[2], 60)], key=lambda e: e[:2])
        M = {}; S = []; r['hang'] = None
        for f, k, m in E:
            if f > PH[-1][2]: break
            if s.gb_frame() < f and not s.run_gb_frames(f, absolute=True, step=10, max_gba_frames=6000): r['hang'] = f; break
            if k <= 0: h.cmd('keys %x' % m)
            elif k == 1: M[f] = (s.gb_frame(), h.frame())
            else: h.shot(d + '/s.png'); S.append((f, hashlib.md5(open(d + '/s.png', 'rb').read()).digest()))
        for n, a, b in PH:
            if a in M and b in M: r[n] = round(100 * (M[b][0] - M[a][0]) / max(1, M[b][1] - M[a][1]), 1)
            q = [x for f, x in S if a <= f < b]
            if len(q) > 1: r['st' + n] = round(100 * sum(x == y for x, y in zip(q, q[1:])) / (len(q) - 1))
        h.close()
    except Exception as x: r['fehler'] = repr(x)[:200]
    finally: shutil.rmtree(d, ignore_errors=True)
    r['s'] = round(time.time() - t0, 1); return r
def main():
    aus = A.pop(0); os.makedirs(aus, exist_ok=True); bau = opt('--bau'); teil = opt('--teil'); num = opt('--nummern'); arten = opt('--arten', 'N,V,GN,GV').split(','); kerne = int(opt('--kerne', '4')); ueb = opt('--uebersetzt')
    if ueb and not any(x[0] == 'T' for x in arten): arten += ['TN', 'TV']
    elf = bau[:-4] + '.elf'; sy = symbols(elf); gbpos = gb_stelle(elf, sy['request_gb_type']); sha = hashlib.sha1(open(bau, 'rb').read()).hexdigest()
    P = json.load(gzip.open(os.environ['PLAENE'])); R = os.environ['ROMS'].rstrip('/') + '/'; o = aus + '/tempo.jsonl'; da = set()
    if os.path.exists(o):
        for l in open(o):
            q = json.loads(l); da.add((q['nr'], q['art']))
            assert q['bau'] == sha, 'AUS gehoert zu einem anderen Bau: ' + q['bau']
    J = []
    for l in open(os.environ['LISTE']):
        p = l.rstrip('\n').split('\t')
        if not p[0].isdigit(): continue
        nr = int(p[0])
        if num and str(nr) not in num.split(','): continue
        if teil and str(nr % 10) not in teil.split(','): continue
        if nr > 4000 and not num: continue                      # Fanversionen nur auf Wunsch
        rom = open(R + p[3], 'rb').read(); assert hashlib.sha1(rom).hexdigest() == p[1], 'ROM anders: ' + p[3]
        for art in arten:
            if (nr, art) in da or art[0] == 'G' and rom[0x143] & 0xC0 != 0x80: continue
            img = bau
            if art[0] == 'T':
                img = '%s/%d_%s.gba' % (ueb, nr, 'voll' if art == 'TV' else 'normal')
                if not os.path.exists(img): continue
            J.append((nr, os.path.basename(p[3]).rsplit('.', 1)[0], R + p[3], art, img, gbpos, sy, plan(P, rom, art[0] == 'G')))
    print(len(J), 'Laeufe', sha[:8], flush=True); t = time.time()
    with Pool(kerne) as X, open(o, 'a') as f:
        for n, r in enumerate(X.imap_unordered(lauf, J, chunksize=1), 1):
            r['bau'] = sha; f.write(json.dumps(r, ensure_ascii=False) + '\n'); f.flush()
            print('%d/%d %4d %-2s %s %s %s %s%s' % (n, len(J), r['nr'], r['art'], r.get('i'), r.get('a'), r.get('b'), r['name'][:40], ' HAENGT %s' % r['hang'] if r.get('hang') else ' FEHLER ' + r['fehler'] if 'fehler' in r else ''), flush=True)
    print('fertig in %.1f min' % ((time.time() - t) / 60))
def tabelle(F):
    D = {}
    for d in F:
        for l in open(d + '/tempo.jsonl' if os.path.isdir(d) else d): r = json.loads(l); D.setdefault(r['nr'], {})[r['art']] = r
    g = lambda r: None if not r or any(r.get(k) is None for k in 'iab') else round(.1 * r['i'] + .45 * r['a'] + .45 * r['b'], 1)
    z = lambda x: '' if x is None else str(x)
    print('\t'.join(['Nr', 'Spiel'] + [a + ' ' + p for a in ('N', 'V', 'GN', 'GV', 'TN', 'TV') for p in ('Intro', 'A', 'B', 'Schnitt')] + ['Hinweis']))
    for nr in sorted(D):
        e = D[nr]; H = []
        for a in e:
            if e[a].get('hang'): H.append('%s haengt %s' % (a, e[a]['hang']))
            if 'fehler' in e[a]: H.append(a + ' Fehler')
            H += ['%s steht %s %d' % (a, k, e[a]['st' + k.lower()]) for k in 'AB' if e[a].get('st' + k.lower(), 0) >= 90]
        print('\t'.join([str(nr), next(iter(e.values()))['name']] + [z(v) for a in ('N', 'V', 'GN', 'GV', 'TN', 'TV') for v in ([e[a].get(k) for k in 'iab'] + [g(e[a])] if a in e else [None] * 4)] + [', '.join(H)]))
if __name__ == '__main__':
    if A[0] == '--tabelle': tabelle(A[1:])
    else: main()
