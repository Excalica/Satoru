# reste.py ZIEL BAU NUMMER.. : sucht im Vollbild stehen gebliebene Figurenreste und Figuren, die ganz oder teilweise fehlen. Aufruf und Umgebung wie halb.py, je Lauf ein Bau.
# LAGEN=0,23 Tastenlagen, RATE=0 automatisch (Vorgabe) oder 1..4 fest, G2=5760 Ende, KERNE=4, MIN=4 GBA-Bilder am Stueck, ALLE=1 ohne Vorpruefung.
# Vorpruefung: greift Schritt 105 in einer der Lagen ein (BL_OK, alle 20 GB-Bilder)? Nur dann wird genau gesucht. Hat der Bau kein BL_OK, wird immer genau gesucht.
# NUR=1: nur die Vorpruefung (Liste der Spiele, in denen 105 eingreift).
# Ausgabe je Nummer und Lage: Nummer, Bau, Lage, vor(Treffer der Vorpruefung), REST laengste/Anzahl, FEHLT laengste/Anzahl, TEIL laengstes/meiste Punkte/bei GB, Name, dann je Art bis 8 Stellen (Dauer, GB-Bild, x, y, Punkte; x und y auf dem GBA-Schirm, 8x8-Feld)
#  REST: Punkt steht in keinem Normalbild n-7..n+2, weder mit noch ohne Figuren. FEHLT: Figur in allen Normalbildern n-3..n+2, hier nicht. TEIL: Figur blinkt im Normalbild jedes zweite Bild, hier fehlt ein Teil von ihr (ab 80 Punkten), der andere ist da.
from gemein import *
Z=sys.argv[1]; BA=sys.argv[2]; I=list(map(int,sys.argv[3:])); y=HV.symbols(BAUTEN+"/"+BA+".elf"); LAGEN=list(map(int,os.environ.get("LAGEN","0,23").split(","))); RATE=int(os.environ.get("RATE","0")); MIN=int(os.environ.get("MIN","4")); G1=60; G2=int(os.environ.get("G2","5760")); CH=150; N=240*160
YY=np.repeat((np.arange(160)*231>>8)+8,240)*240+np.tile((np.arange(240)*171>>8)+40,160); OK=y["BL_F"]+y["BL_OK"] if "BL_F" in y and "BL_OK" in y else 0; NIE=np.zeros(N,bool)
class Lauf:   # art 0: Normalbild, 1: Normalbild ohne Figuren, 2: Vollbild
    def __init__(s,datei,k,art):
        s.f=datei+".n%d"%art; os.environ["FIGD"]=s.f; s.h=HV.Harness(datei,save=s.f+".sav",sram_kb=64); q=HV.Satoru(s.h,y); q.boot(); s.at=q.g+q.OFF_FRAME; s.g=0; s.art=art; s.B={}
        if art==2: s.h.write(y["stretchmode"],b"\1"); s.h.write(y["fs_rate"],bytes([RATE]))
        s.h.cmd("keyplan %x %x %s"%(y["line144"],s.at,",".join("%d:%x"%z for z in k)))
        if art==1: s.h.cmd("noobj")
    def bis(s,z,voll=1):
        if s.art==2: s.h.write(y["fs_rate"],bytes([RATE]))
        open(s.f,"ab").close(); os.truncate(s.f,0); ls=s.h.cmd("runlines %d %x %d 0 0 %s"%(z,s.at,8*z if not s.g else 900,"240 1" if voll else "1 0")); s.g=z
        if not voll: return []
        a=np.fromfile(s.f,"<u2").reshape(-1,N); return [(int(l.split()[0]),a[j]) for j,l in enumerate(ls)]
    def sammle(s,z,ab):
        while s.g<z:
            for n,v in s.bis(min(z,s.g+100)):
                if n>=ab: s.B[n]=v[YY]
        for q in [q for q in s.B if q<ab]: del s.B[q]
class Folge:  # Punkte, die mindestens MIN GBA-Bilder am Stueck so sind, je 8x8-Feld ab 8 Punkten
    def __init__(s): s.run=np.zeros(N,int); s.off={}; s.aus=[]; s.st=s.sb=s.sg=s.mt=0
    def neu(s,m,n,gleich=None):
        s.run=np.where(m,np.where(gleich,s.run+1,1) if gleich is not None else s.run+1,0); r=s.run>=MIN; t=int(r.sum()); s.mt=max(s.mt,t); s.st=s.st+1 if t>=80 else 0
        if s.st>s.sb: s.sb,s.sg=s.st,n
        F=r.reshape(20,8,30,8).sum((1,3)); j={(int(a),int(b)) for a,b in np.argwhere(F>=8)}
        for c in j: o=s.off.setdefault(c,[n,0,0]); o[1]+=1; o[2]=max(o[2],int(F[c]))
        for c in [c for c in s.off if c not in j]: b,d,p=s.off.pop(c); s.aus.append((d+MIN-1,b,c[1]*8,c[0]*8,p))
    def ende(s): s.neu(NIE,0); s.aus.sort(reverse=True); return s.aus
def maske(n,v,A,O):
    C=[c for c in range(n-7,n+3) if c in A and c in O]; q=np.ones(N,bool)
    for c in C: q&=(v!=A[c])&(v!=O[c])
    q=q if C and 0<q.sum()<2500 else NIE
    D=[c for c in range(n-3,n+3) if c in A and c in O]; f=np.ones(N,bool); hg=np.zeros(N,bool)
    for c in D: f&=(A[c]!=O[c])&(v!=A[c]); hg|=v==O[c]
    f=f&hg if len(D)>=5 else NIE; ha=np.zeros(N,bool); D=[c for c in range(n-4,n+2) if c in A and c in O]
    if len(D)==6:
        F={c:A[c]!=O[c] for c in D}; hg=np.zeros(N,bool)
        for c in D: hg|=v==O[c]
        for p in (0,1):
            bl=np.ones(N,bool); da=np.zeros(N,bool)
            for c in D:
                if c%2==p: bl&=F[c]; da|=v==A[c]
                else: bl&=~F[c]
            if (bl&da).sum()>=24: ha|=bl&~da&hg
    return q,f,ha
def eins(x):
    i,TV,nur=x; t="/dev/shm/re_%d_%s_%d_%d_%d"%(i,BA,TV,RATE,nur); shutil.rmtree(t,ignore_errors=True); os.makedirs(t)
    try:
        rom=open(L[i],"rb").read(); K={}
        for f,m,d in weg_(rom)[0]: K[f+TV]=m; K.setdefault(f+TV+d,0)
        k=[(f,K[f]) for f in sorted(K) if f<G2] or [(99999,0)]; p=t+"/x.gba"; open(p,"wb").write(open(BAUTEN+"/"+BA+".gba","rb").read()+rom); h=Lauf(p,k,2)
        if nur:
            n=0
            for g in range(300,G2,20): h.bis(g,0); n+=any(h.h.read(OK,8))
            h.h.close(); return n
        r=Lauf(p,k,0); o=Lauf(p,k,1); h.bis(G1,0); R=[Folge() for _ in range(3)]; alt=None; ln=None; M=(NIE,)*3
        for g in range(G1,G2,CH):
            z=min(G2,g+CH); r.sammle(z+8,g-80); o.sammle(z+8,g-80)
            for n,v in h.bis(z):
                gl=v==alt if alt is not None else ~NIE
                if n!=ln or not gl.all(): M=maske(n,v,r.B,o.B)
                R[0].neu(M[0],n,gl); R[1].neu(M[1],n); R[2].neu(M[2],n); alt=v.copy(); ln=n
        [q.h.close() for q in (r,o,h)]; a=[f.ende() for f in R]; d=[q[0][0] if q else 0 for q in a]; T=R[2]
        return "REST %d/%d\tFEHLT %d/%d\tTEIL %d/%d/%d\t%s\t%s\n"%(d[0],len(a[0]),d[1],len(a[1]),T.sb+(MIN-1)*(T.sb>0),T.mt,T.sg,os.path.basename(L[i])[:34],"\t".join(str(q[:8]) for q in a))
    except BaseException as x_: return -1 if nur else "FEHLER %r\n"%str(x_)[:150]
    finally: shutil.rmtree(t,ignore_errors=True)
def spiel(i):
    vor=[eins((i,t,1)) for t in LAGEN] if OK and not os.environ.get("ALLE") else [-1]
    if os.environ.get("NUR"): return "%d\t%s\t-\tvor %s\t%s\n"%(i,BA,"/".join(map(str,vor)),os.path.basename(L[i])[:40] if i in L else "")
    if not any(vor): return "%d\t%s\t-\tvor 0\n"%(i,BA)
    return "".join("%d\t%s\t%d\tvor %s\t%s"%(i,BA,t,"/".join(map(str,vor)),eins((i,t,0))) for t in LAGEN)
if __name__=="__main__":
    da={l.split("\t")[0] for l in open(Z) if "FEHLER" not in l} if os.path.exists(Z) else set()
    with E(int(os.environ.get("KERNE","4"))) as p:
        for l in p.map(spiel,[i for i in dict.fromkeys(I) if str(i) not in da]): open(Z,"a").write(l)
