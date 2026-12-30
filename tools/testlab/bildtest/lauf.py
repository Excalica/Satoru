"""lauf.py: the runs of the picture test. Satoru (as on the GBA, or ideal: every GB picture waits for the VBlank and is there as a whole) and mGBA's GB core, with the same keys at the same GB frames, picture by picture"""
import os, sys, struct, subprocess, tempfile, shutil, time
import numpy as np
HIER = os.path.dirname(os.path.abspath(__file__)); GBTEST = os.environ.get('GBTEST', ''); sys.path[:0] = [HIER + '/hl', GBTEST]
def _ende(*a): raise SystemExit(143)
try: import signal; signal.signal(signal.SIGTERM, _ende)       # stopped from outside: the finally blocks still delete the folders in /dev/shm
except ValueError: pass
import harness; harness.HERE = HIER + '/hl'
from harness import Harness, Satoru, symbols, NM
SHM = '/dev/shm' if os.path.isdir('/dev/shm') else None
MUSTER = (0xE3500003).to_bytes(4, 'little') + (0x32800001).to_bytes(4, 'little')      # vblankinterrupt: cmp r0,#3 / addlo r0,r0,#1
# grey games: Satoru gives them colours of its own (GBPalettes: 16 colours a palette, background, window and two for the sprites). In the test every palette is this one, so that a colour says which grey it stands for
GRAU = [(1 + s * 8 + g, 3 + g * 7, 30 - s * 9 - g) for g in range(4) for s in range(4)]; GRAUTON = [31 | 31 << 5 | 31 << 10, 21 | 21 << 5 | 21 << 10, 10 | 10 << 5 | 10 << 10, 0]
def grautafel():             # Satoru's colours in the test -> mGBA's
    t = np.arange(65536, dtype=np.uint16)
    for i, (r, g, b) in enumerate(GRAU): t[r | g << 5 | b << 10] = GRAUTON[i & 3]
    return t
class Bau:
    """a build of Satoru: BUILD.gba and BUILD.elf"""
    def __init__(s, gba, elf=None):
        s.gba, s.elf = gba, elf or gba[:-4] + '.elf'; s.sy = symbols(s.elf); b = bytearray(open(gba, 'rb').read()); a, e = s.sy['GBPalettes'] & 0x1FFFFFF, s.sy['GBPalettes_end'] & 0x1FFFFFF; assert 48 <= e - a <= 20000 and (e - a) % 48 == 0; s.farben = a, bytes(v * 8 for c in GRAU for v in c) * ((e - a) // 48)
        b[a:e] = s.farben[1]; s.roh = bytes(b); i = b.find(MUSTER); assert i >= 0 and b.find(MUSTER, i + 1) < 0, 'vblankinterrupt nicht gefunden'
        b[i + 4:i + 8] = (0xE1A00000).to_bytes(4, 'little'); adr = next((int(l.split()[0], 16) for l in subprocess.run([NM, s.elf], capture_output=True, text=True).stdout.splitlines() if l.split()[-1] == 'dirty_map_latch'), None)
        if adr is not None:              # (a light picture is done before GBA line 7: its registers would come a GBA frame before its sprites. In the ideal run it waits until line 8: a loop in the header's logo.  From the idealtest.py)
            k = [j for j in range(0, len(b) - 3, 4) if b[j:j + 4] == adr.to_bytes(4, 'little')]; assert len(k) == 1, 'dirty_map_latch: %d Stellen' % len(k)
            b[k[0]:k[0] + 4] = (0x08000010).to_bytes(4, 'little'); b[0x10:0x40] = struct.pack('<12I', 0xE3A0C301, 0xE28CCC02, 0xE1DCC0B2, 0xE31C0001, 0x1A000004, 0xE3A0C301, 0xE5DCC006, 0xE24CC008, 0xE35C0098, 0x2AFFFFF5, 0xE51FF004, adr)      # (not if the VBlank has begun and its interrupt is held back, newframe_vblank: it would come after line 7, and the picture on screen had no line effects)
        s.ideal = bytes(b)
EIGEN = [('lcdc', 'lcdctrl'), ('scy', 'scrollY'), ('scx', 'scrollX'), ('wy', 'windowY'), ('wx', 'windowX'), ('bgp', 'bgpalette'), ('obp0', 'ob0palette'), ('obp1', 'ob1palette'), ('scanline', 'scanline'), ('oampos', 'scanline_oam_position'), ('oamdirty', 'gboamdirty'), ('oamw', 'gb_oam_buffer_writing'), ('oams', 'gb_oam_buffer_screen'), ('mask', 'sgb_mask'), ('gbc', 'gbcmode'), ('sgb', 'sgbmode'), ('lade', 'autoborderstate')]
HAKEN = [('he', 'line1_to_71'), ('he', 'line72_to_143'), ('hf', 'line144'), ('h0', 'line0'), ('h14', 'tobuffer'), ('h3', 'FF47_W'), ('h4', 'FF48_W'), ('h5', 'FF49_W'), ('h10', 'FF69_W_write'), ('h10', 'd1h_ok'), ('h11', 'FF6B_W'), ('h9', 'FF55_W'), ('h15', 'vram_W_8'), ('h15', 'vram_W_9')]      # (the number: the register's bit in gbref's bild)
class Bilder:                            # what bildspeicher.h has written: g GB frame, nr number of the picture (a frame each); pix the pictures; sum their checksums
    def __init__(s, p):
        a = np.fromfile(p + '.idx', np.uint32).reshape(-1, 2); s.g = a[:, 0].astype(np.int64); s.nr = a[:, 1].astype(np.int64); s.sum = np.fromfile(p + '.sum', np.uint64); s.pix = np.fromfile(p + '.pix', np.uint16).reshape(-1, 144, 160)
    def bild(s, i, sonst=None): return s.pix[s.nr[i]] if s.nr[i] < len(s.pix) else sonst.pix[sonst.nr[i]]      # the picture of frame i (sonst: the run whose picture it is when the number says: the same)
ST = np.dtype([('f', '<u4'), ('v', '<u8'), ('r', 'u1', 16), ('oam', 'u1', (40, 4)), ('pal', '<u2', 64), ('s', '<u2', 154), ('sv', '<u2', 64), ('sr', '<u2', 128), ('sh', '<u2')])
def modell(kopf): return 'CGB' if kopf[0x143] & 0x80 else 'SGB' if kopf[0x146] == 3 and kopf[0x14B] == 0x33 else 'DMG'
def tastendatei(d, tasten, bis): p = d + '/tasten'; open(p, 'w').write(''.join('%d %x\n' % t for t in sorted(tasten) if t[0] <= bis)); return p
def vorlage(rom, m, tasten, von, bis, ohne=('', 'obj', 'win'), extra=()):      # mGBA: {'': the pictures, 'obj': those without sprites, 'win': without the window}, what the GB had
    d = tempfile.mkdtemp(prefix='bt_', dir=SHM); t = tastendatei(d, tasten, bis)
    try:
        P = [(o, subprocess.Popen([HIER + '/hl/build/gbref', rom, m], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, env=dict(os.environ, OHNE=o) if o else {k: v for k, v in os.environ.items() if k != 'OHNE'})) for o in ohne]; R = {}
        for o, p in P: a = p.communicate('bild %d %d %s %s/%s\nquit\n' % (von, bis, t, d, 'r' + o))[0]
        for o, p in P: R[o] = Bilder('%s/r%s' % (d, o))
        return R, np.fromfile(d + '/r.st', ST) if '' in ohne else None
    finally: shutil.rmtree(d, ignore_errors=True)
class Satorulauf:
    """art: 'normal', 'rahmen' (the normal screen with Satoru's border), 'voll' (the full screen)"""
    def __init__(s, bau, rom, art, ideal, rate=0, datei=None): s.bau, s.rom, s.art, s.ideal, s.rate, s.datei = bau, rom, art, ideal, rate, datei      # datei: the finished file of this game (translated), made with the same build
    def __enter__(s):
        s.d = tempfile.mkdtemp(prefix='bt_', dir=SHM); g = s.d + '/x.gba'; open(g, 'wb').write(s.fertig() if s.datei else (s.bau.ideal if s.ideal else s.bau.roh) + open(s.rom, 'rb').read()); s.h = h = Harness(g, save=s.d + '/x.sav', sram_kb=64); s.G = G = Satoru(h, s.bau.sy); y = s.bau.sy
        if s.art == 'rahmen': h.cmd('until %x 400' % (y['sgb_reset'] & ~1)); h.write(y['g_satoru_border'], b'\1')
        G.boot(); h.write(y['stretchmode'], bytes([s.art == 'voll'])); h.write(y['fs_rate'], bytes([1 if s.ideal else s.rate])); 'colorcorrect' in y and h.write(y['colorcorrect'], b'\0'); s.adr = G.g + G.OFF_FRAME; s.spiele = int.from_bytes(h.read(y['roms'], 4), 'little') if 'roms' in y else 1; return s
    def fertig(s): b = bytearray(open(s.datei, 'rb').read()); a, f = s.bau.farben; b[a:a + len(f)] = f; return b
    def __exit__(s, *a):
        try: s.h.close()
        except Exception: pass
        shutil.rmtree(s.d, ignore_errors=True)
    def eigen(s, von, nur=False):      # the reference from Satoru's own state (hl/eigen.h) along with the run
        y = s.bau.sy; g = s.G.g; L = [(n, g + y[q]) for n, q in EIGEN] + [('frame', s.adr), ('stat', y['lcdstat']), ('vram', y['XGB_VRAM']), ('pal', y['gbc_palette']), ('sgbpal', y['SGB_PALETTE']), ('sgbattr', y['SGB_ATTRIBUTES']), ('wram', y['XGB_RAM']), ('wram2', y['GBC_EXRAM']), ('hram', y['XGB_HRAM'])] + ([('dmamode', g + y['dmamode']), ('dmabasis', y['dmaBaseAddress']), ('paket0', y['vram_packets_registered_bank0']), ('paket1', y['vram_packets_registered_bank1'])] if all(x in y for x in ('dmamode', 'dmaBaseAddress', 'vram_packets_registered_bank0', 'vram_packets_registered_bank1')) else []) + [(n, y[q] & ~1) for n, q in HAKEN if q in y]
        a = s.h.cmd('eigen %s/k %d%s %s' % (s.d, von, ' nur' if nur else '', ' '.join('%s=%x' % x for x in L))); return int(a[0] if isinstance(a, (list, tuple)) else str(a).split()[0])
    def bilder(s, tasten, von, bis, eigen='nur'):
        """eigen True: -> (pictures, reference pictures {'': , 'obj': without sprites, 'win': without window, 'ende': with the video RAM of the frame's end, 'frueh': with what is written at a line's end counted for that line}, states); 'nur': (pictures, None, states)"""
        if not s.eigen(max(0, von - 15), eigen == 'nur'): raise RuntimeError('eigen.h: Haken nicht gesetzt')
        t = tastendatei(s.d, tasten, bis); s.h.cmd('bild %x %x %d %d %d %s %s/a' % (s.adr, s.bau.sy['line144'], von, bis, s.art == 'voll', t, s.d)); B = Bilder(s.d + '/a')
        return B, None if eigen == 'nur' else {o: Bilder(s.d + '/k' + o) for o in ('', 'obj', 'win', 'ende', 'frueh', 'spaet', 'farbe', 'farbe2', 'farbe3', 'farbe4')}, np.fromfile(s.d + '/k.st', ST)
SPIELE = 1      # how many games Satoru saw in the file of the last run
def satoru(bau, rom, tasten, von, bis, art, ideal, rate=0, eigen='nur', datei=None):
    global SPIELE
    with Satorulauf(bau, rom, art, ideal, rate, datei) as l: SPIELE = l.spiele; return l.bilder(tasten, von, bis, eigen)
