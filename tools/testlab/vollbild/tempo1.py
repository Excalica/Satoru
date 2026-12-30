# tempo1.py BAU NR LAGEN(,): GBA-Bilder im Vollbild (Automatik) je GB-Bild, GB 300..5800
import sys
b,i,TL=sys.argv[1],int(sys.argv[2]),list(map(int,sys.argv[3].split(",")))
sys.argv=["reste.py","/dev/null",b]
exec(open("reste.py").read().split('if __name__')[0])
import tempfile
rom=open(L[i],"rb").read(); R=[]
for TV in TL:
    K={}
    for f,m,d in weg_(rom)[0]: K[f+TV]=m; K.setdefault(f+TV+d,0)
    k=[(f,K[f]) for f in sorted(K)] or [(99999,0)]
    t=tempfile.mkdtemp(dir="/dev/shm"); p=t+"/x.gba"; open(p,"wb").write(open(BAUTEN+"/"+b+".gba","rb").read()+rom)
    q=Lauf(p,k,2); q.bis(300,0); n=0; g=300
    while g<5800: n+=len(q.bis(g+500)); g+=500
    q.h.close(); shutil.rmtree(t); R.append(n)
print(i,b,*R,flush=True)
