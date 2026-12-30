# rate_n.py NR G0 G1 BAUTEN : neue Bilder im Vollbild (Rate Automatik), Anteil GBA-Bilder mit neuem Bild, zerlegt in 200er-Abschnitte
import sys
A=sys.argv[1:]; i,g0,g1=int(A[0]),int(A[1]),int(A[2]); BS=A[3].split(",")
sys.argv=["reste.py","/dev/null",BS[0]]
exec(open("reste.py").read().split('if __name__')[0])
import tempfile
rom=open(L[i],"rb").read(); K={}
for f,m,d in weg_(rom)[0]: K[f]=m; K.setdefault(f+d,0)
k=[(f,K[f]) for f in sorted(K)] or [(99999,0)]
for b in BS:
    globals()['y']=HV.symbols(BAUTEN+"/"+b+".elf"); t=tempfile.mkdtemp(dir="/dev/shm"); p=t+"/x.gba"; open(p,"wb").write(open(BAUTEN+"/"+b+".gba","rb").read()+rom)
    q=Lauf(p,k,2); q.bis(g0,0); al=None; R=[]; g=g0
    while g<g1:
        X=q.bis(g+200); c=0
        for nn,v in X:
            if al is None or (v!=al).any(): c+=1
            al=v.copy()
        R.append("%d/%d"%(c,len(X))); g+=200
    q.h.close(); shutil.rmtree(t); print(i,b,*R,flush=True)
