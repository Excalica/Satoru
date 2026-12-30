# faelle.py SPIEL VON BIS FOLGEN BAU.gba .. : falsche Einzelbilder suchen (Emulator aus alle8). FOLGEN: a..b[:s] = Tasten wie alle.py um a..b-1 Bilder verschoben (Schritt s), oder v1,v2, oder t=704:8,710:0;t=.. (feste Folgen)
# Ein Bild gilt als falsch, wenn >= 8 Zeilen von BEIDEN Nachbarbildern stark abweichen (> 25 im Mittel) und die Nachbarn untereinander viel aehnlicher sind. Dazu: Bilder, die vom ersten Bau abweichen
import os
import sys,os,subprocess,numpy as np,glob,tempfile,shutil,collections
from concurrent.futures import ThreadPoolExecutor
W=os.path.expandvars('$FASSUNGEN'); n,x,y=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]); f=sys.argv[4]; B=sys.argv[5:]; N=y+4
if f.startswith('t='): V=[q[2:] for q in f.split(';')]
elif '..' in f: a,b=f.split('..'); b,s=(b.split(':')+['1'])[:2]; V=list(range(int(a),int(b),int(s)))
else: V=[int(v) for v in f.split(',')]
R0=[q for q in glob.glob('/dev/shm/ueb4/*/%04d.*'%n)] or [q for q in glob.glob('/dev/shm/roms_alle/%04d*'%n)]+[q for q in glob.glob('/dev/shm/roms_alle/*/%04d.*'%n)]
rom=open(R0[0],'rb').read(); D=tempfile.mkdtemp(dir='/dev/shm/k')
for i,b in enumerate(B): open('%s/%d.gba'%(D,i),'wb').write(open(b,'rb').read()+rom)
def lauf(a):
    i,v=a; p='%s/%d_%s'%(D,i,V.index(v)); os.symlink('%s/%d.gba'%(D,i),p+'.gba')
    T=v if isinstance(v,str) else ','.join('%d:%d,%d:0'%(700+v+q*60,(8,1,1)[q%3],706+v+q*60) for q in range(25) if 706+v+q*60<N)
    e=dict(os.environ,LD_LIBRARY_PATH=W,SC_SCHNELL='1',SC_HASH=p+'.h',SC_PEEK='03005550',SC_FILM=p+'.f',SC_FILM_FENSTER=','.join(map(str,range(x,y+1)))); subprocess.run([W+'/mgba-headless','--max-frames',str(N),'--input-sequence',T,'--summary',p+'.js','--screenshot',p+'.ppm',p+'.gba'],env=e,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    d=np.fromfile(p+'.f',np.uint8); d=d[:len(d)//115200*115200].reshape(-1,160,240,3); [os.remove(q) for q in glob.glob(p+'.*')]; Z=d.reshape(len(d),160,-1).astype(np.int16); aus=[]
    for k in range(1,len(d)-1):
        if (d[k]==d[k-1]).all() or (d[k]==d[k+1]).all(): continue
        A=np.abs(Z[k]-Z[k-1]).mean(1); C=np.abs(Z[k]-Z[k+1]).mean(1); E=np.abs(Z[k-1]-Z[k+1]).mean(1); r=np.where((A>25)&(C>25)&(E<np.minimum(A,C)/2))[0]
        if len(r)>=8: aus.append((x+k,int(r[0]),int(r[-1]),len(r)))
    return d,aus
if __name__=='__main__':
    S=collections.Counter(); G=collections.Counter(); K=int(os.environ.get('KERNE','4'))
    with ThreadPoolExecutor(K) as ex:
        for u in range(0,len(V),2):
            q=[(i,v) for v in V[u:u+2] for i in range(len(B))]; R=dict(zip(q,ex.map(lauf,q)))
            for v in V[u:u+2]:
                for i,b in enumerate(B):
                    d,aus=R[i,v]; na=os.path.basename(os.path.dirname(b))+'/'+os.path.basename(b)[:-4]; S[na]+=bool(aus)
                    m=min(len(d),len(R[0,v][0])); an=[x+k for k in range(m) if not np.array_equal(d[k],R[0,v][0][k])] if i else []; G[na]+=bool(an)
                    if aus or an: print('Folge',str(v)[:40],na,'FALSCH '+str(aus[:4]) if aus else 'kein falsches Bild','| anders als Bau 1: %s'%an[:8] if an else '',flush=True)
    print('SPIEL',n,'Folgen',len(V),'mit falschem Bild:',{b:S[b] for b in [os.path.basename(os.path.dirname(b))+'/'+os.path.basename(b)[:-4] for b in B]},'anders als Bau 1:',dict(G)); shutil.rmtree(D)
