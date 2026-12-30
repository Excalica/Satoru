#!/usr/bin/env python3
"""zeilen.py [options of bildtest.py] NUMBER GB-FRAME: with which registers the lines of a GB frame are drawn (as Satoru counts them), what mGBA logs of the game's writes to them (line, dot, register, value), and the sprites of the frame"""
import argparse, os, subprocess, sys, tempfile
HIER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HIER)
q = argparse.ArgumentParser(); a = q.add_argument; a('--bau', required=True); a('--roms', required=True); a('--liste'); a('--plaene', required=True); a('nr', type=int); a('gb', type=int); a('--sprites', action='store_true'); o = q.parse_args(); o.nummern, o.teil, o.probe = str(o.nr), None, None
p = tempfile.mktemp(); os.environ['BT_ZEILEN'] = '%d:%s' % (o.gb, p)
import lauf as L, plan, bildtest as T
(nr, rom, name), = T.spiele(o); D = open(rom, 'rb').read(); k = plan.tasten(plan.plaene(o.plaene), D) or []; typ = L.modell(D); I, K, st = L.satoru(L.Bau(o.bau), rom, k, o.gb - 3, o.gb + 3, 'normal', True, eigen=True); print(nr, name, typ, 'GB-Bild', o.gb); print('\n'.join(l for l in open(p).read().rstrip().split('\n') if o.sprites or 'Sprites ab' not in l)); os.remove(p)
t = L.tastendatei(tempfile.gettempdir(), k, o.gb); f = tempfile.mktemp(); subprocess.run([HIER + '/hl/build/gbref', rom, typ], input='zustand %s /dev/null %d\niolog 1 %s\nquit\n' % (t, o.gb - 1, f), text=True, stdout=subprocess.DEVNULL)
N = {0x40: 'LCDC', 0x42: 'SCY', 0x43: 'SCX', 0x47: 'BGP', 0x48: 'OBP0', 0x49: 'OBP1', 0x4a: 'WY', 0x4b: 'WX', 0x46: 'DMA', 0x45: 'LYC', 0x41: 'STAT', 0x55: 'HDMA5', 0x68: 'BCPS', 0x6a: 'OCPS'}; print('mGBA (Zeile Punkt Register=Wert):'); print('  '.join('%s %s %s=%s' % (x[1], int(x[4], 16) if len(x) > 5 else '', N[int(x[-2], 16)], x[-1]) if False else '%s:%s=%s' % (x[1], N[int(x[3], 16)], x[4]) for x in (l.split() for l in open(f).read().split('\n')) if len(x) >= 5 and int(x[3], 16) in N)[:3000]); os.remove(f)
if o.sprites:
    s = st[[int(x) for x in st['f']].index(o.gb)]; print('Sprites (Nr X Y Kachel Attr):', '  '.join('%d %d %d %02x %02x' % (i, x - 8, y - 16, t, a) for i, (y, x, t, a) in enumerate(s['oam'].astype(int)) if 0 < y < 160 and 0 < x < 168))
