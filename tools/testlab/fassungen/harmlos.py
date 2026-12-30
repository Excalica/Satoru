# harmlos.py SPIEL VON BIS VERSATZ,.. BAU_ALT BAU_NEU : jedes Bild, in dem sich die Bauten unterscheiden, einordnen. harmlos = in den abweichenden Zeilen zeigt der neue Bau genau das Bild davor oder danach des alten (oder umgekehrt): nur frueher/spaeter. Sonst AUFFAELLIG
import os
import sys; a=sys.argv; sys.argv=[a[0],a[1],a[2],a[3],a[4],a[5],a[6]]; sys.path.insert(0,os.path.expandvars('.')); import faelle as f, numpy as np, collections
from concurrent.futures import ThreadPoolExecutor
C=collections.Counter()
with ThreadPoolExecutor(int(f.os.environ.get('KERNE','4'))) as ex:
    q=[(i,v) for v in f.V for i in (0,1)]; R=dict(zip(q,ex.map(f.lauf,q)))
for v in f.V:
    A,B=R[0,v][0],R[1,v][0]; m=min(len(A),len(B))
    for k in range(m):
        if np.array_equal(A[k],B[k]): continue
        r=np.where((A[k]!=B[k]).any(axis=(1,2)))[0]; art=[]
        for d in (-3,-2,-1,1,2,3):
            if 0<=k+d<m and np.array_equal(B[k][r],A[k+d][r]): art.append('neu = alt %+d'%d)
            if 0<=k+d<m and np.array_equal(A[k][r],B[k+d][r]): art.append('alt = neu %+d'%d)
        C['harmlos' if art else 'AUFFAELLIG']+=1
        if not art: print('Versatz',v,'Bild',f.x+k,'AUFFAELLIG Zeilen %d-%d (%d)'%(r[0],r[-1],len(r)),'falsch alt:',R[0,v][1][:2],'falsch neu:',R[1,v][1][:2],flush=True)
        else: C[art[0]]+=1
f.shutil.rmtree(f.D); print('SPIEL',f.n,'Folgen',len(f.V),dict(C))
