#!/usr/bin/env python3
"""umschalt.py AUS.jsonl BAU.gba NUMMERN|alle: Vollbild im laufenden Spiel 12-mal mit R+Rechts/R+Links umschalten (der Weg des Spielers) (wechselnde Abstaende), danach muessen die GB-Bilder weiterlaufen."""
import os
import sys,json,os,tempfile,shutil,random
from multiprocessing import Pool
a=sys.argv[1:]; sys.argv=['t']
import tempotest as T
R=os.environ['ROMS'].rstrip('/')+'/'; pf={int(l.split('\t')[0]):l.split('\t')[3] for l in open(os.path.expandvars('$LISTE')).read().split('\n')[1:] if l}
def eins(i):
    r={'nr':i}; d=tempfile.mkdtemp(dir='/dev/shm')
    try:
        open(d+'/x.gba','wb').write(open(a[1],'rb').read()+open(R+pf[i],'rb').read()); sy=T.symbols(a[1][:-4]+'.elf')
        h=T.Harness(d+'/x.gba',save=d+'/x.sav',sram_kb=64); s=T.Satoru(h,sy); h.frames(120); z=random.Random(i); v=0
        for f,k in ((250,8),(420,1),(600,8),(760,1),(900,8)):
            s.run_gb_frames(f,absolute=True,step=10,max_gba_frames=1500); h.cmd('keys %x'%k); h.frames(5); h.cmd('keys 0')
        s.run_gb_frames(1100,absolute=True,step=10,max_gba_frames=1500)
        if s.gb_frame()<500: r['start']=s.gb_frame()
        for n in range(12):
            v^=1; h.cmd('keys 100'); h.frames(3); h.cmd('keys %x'%(0x110 if v else 0x120)); g=s.gb_frame(); h.frames(5); h.cmd('keys 0'); h.frames(20+z.randrange(9)); e=s.gb_frame(); r.setdefault('m',[]).append(h.read(sy['stretchmode'],1)[0])
            if e-g<3:
                h.frames(120)
                if s.gb_frame()-g<5: r['haengt']=[n,v,g,s.gb_frame()]; break
        h.close()
    except Exception as x: r['fehler']=repr(x)[:150]
    finally: shutil.rmtree(d,ignore_errors=True)
    return r
if __name__=='__main__':
    N=sorted(pf) if a[2]=='alle' else [int(x) for x in a[2].split(',')]
    if os.path.exists(a[0]): da={json.loads(l)['nr'] for l in open(a[0])}; N=[n for n in N if n not in da]
    with Pool(4) as P, open(a[0],'a') as o:
        for r in P.imap_unordered(eins,N,4): o.write(json.dumps(r)+'\n'); o.flush()
