# ganz.py ZIEL BAU NUMMER.. : Aufruf wie halb.py (gleicher Ordner, gleiche Umgebung), aber je Lauf ein Bau.
# Je gezeichnetem Vollbild: besteht es aus EINEM Bild des Normalbildlaufs desselben Baus (ganz), aus ZWEIEN, oben eins und unten ein anderes (Riss), oder aus keinem von beiden (unklar)?
# TV=3 Tastenlage, RATE=0 automatisch (Vorgabe) oder 1..4 fest (1 = Rate 60), G2=3000 Ende, KERNE=4. Je Tastenlage und Rate eine eigene Zieldatei.
# Ausgabe: Nummer, Bau, "ganz Riss unklar", Name, GB-Bilder und Zeile der Risse. Ganz und Riss erlauben bis 60 abweichende Punkte von 38400; kleinere Risse gelten als ganz.
from gemein import *
Z=sys.argv[1]; BA=sys.argv[2]; I=list(map(int,sys.argv[3:])); y=HV.symbols(BAUTEN+"/"+BA+".elf"); TV=int(os.environ.get("TV","0")); RATE=int(os.environ.get("RATE","0")); G1=60; G2=int(os.environ.get("G2","5000")); CH=150; N=240*160
YY=np.repeat((np.arange(160)*231>>8)+8,240)*240+np.tile((np.arange(240)*171>>8)+40,160)
class Lauf:
    def __init__(s,datei,k,voll):
        s.f=datei+".n%d"%voll; os.environ["FIGD"]=s.f; s.h=HV.Harness(datei,save=s.f+".sav",sram_kb=64); q=HV.Satoru(s.h,y); q.boot(); s.at=q.g+q.OFF_FRAME; s.g=0; s.voll=voll
        if voll: s.h.write(y["stretchmode"],b"\1"); s.h.write(y["fs_rate"],bytes([RATE]))
        s.h.cmd("keyplan %x %x %s"%(y["line144"],s.at,",".join("%d:%x"%z for z in k)))
        if voll: s.h.cmd("runlines %d %x %d 0 0 1 0"%(G1,s.at,8*G1)); s.g=G1
    def bis(s,z):
        if s.voll: s.h.write(y["fs_rate"],bytes([RATE]))
        open(s.f,"ab").close(); os.truncate(s.f,0); ls=s.h.cmd("runlines %d %x %d 0 0 240 1"%(z,s.at,8*z if not s.g else 900)); a=np.fromfile(s.f,"<u2").reshape(-1,N); s.g=z
        return [(int(l.split()[0]),a[j]) for j,l in enumerate(ls)]
def urteil(n,v,A):
    C=[c for c in range(n-10,n+4) if c in A]
    if not C: return 2,0
    M=np.stack([(A[c]!=v).reshape(160,240).sum(1) for c in C]); e=int(M.sum(1).min())
    if e<=60: return 0,0
    o=np.concatenate([np.zeros((len(C),1),int),M.cumsum(1)],1); u=o[:,-1:]-o; s=(o.min(0)+u.min(0))[8:153]; f=int(s.min())
    return (1,int(s.argmin())+8) if f<=60 and f<.4*e else (2,0)
def eins(i):
    t="/dev/shm/gz_%d_%s_%d_%d"%(i,BA,TV,RATE); shutil.rmtree(t,ignore_errors=True); os.makedirs(t)
    try:
        rom=open(L[i],"rb").read(); K={}
        for f,m,d in weg_(rom)[0]: K[f+TV]=m; K.setdefault(f+TV+d,0)
        k=[(f,K[f]) for f in sorted(K) if f<G2] or [(99999,0)]; p=t+"/x.gba"; open(p,"wb").write(open(BAUTEN+"/"+BA+".gba","rb").read()+rom)
        r=Lauf(p,k,0); h=Lauf(p,k,1); A={}; alt=None; Q=[0,0,0]; W=[]
        for g in range(G1,G2,CH):
            z=min(G2,g+CH)
            while r.g<z+8:
                x=min(z+8,r.g+100)
                for n,v in r.bis(x):
                    if n>=g-80: A[n]=v[YY]
            for q in [q for q in A if q<g-80]: del A[q]
            for n,v in h.bis(z):
                if alt is not None and (v==alt).all(): continue
                alt=v.copy(); e,zl=urteil(n,v,A); Q[e]+=1
                if e==1: W.append((n,zl))
        r.h.close(); h.h.close(); x="%d\t%s\t%d %d %d\t%s\t%s\n"%(i,BA,*Q,os.path.basename(L[i])[:34],W[:300])
    except BaseException as x_: x="%d\t%s\tFEHLER %r\n"%(i,BA,str(x_)[:150])
    shutil.rmtree(t,ignore_errors=True); return x
if __name__=="__main__":
    da={l.split("\t")[0] for l in open(Z) if "FEHLER" not in l} if os.path.exists(Z) else set()
    with E(int(os.environ.get("KERNE","4"))) as p:
        for l in p.map(eins,[i for i in dict.fromkeys(I) if str(i) not in da]): open(Z,"a").write(l)
