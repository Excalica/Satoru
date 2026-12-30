# halb.py ZIEL BAU,BAU NUMMER.. : gezeichnete, halbfertige und sichtbare Bilder im Vollbild (FIG=1: mit Figuren)
from gemein import *
Z=sys.argv[1]; BB=sys.argv[2].split(","); I=list(map(int,sys.argv[3:])); SY={b:HV.symbols(BAUTEN+"/"+b+".elf") for b in BB}; TV=int(os.environ.get("TV","0")); weg=lambda r:([(f+TV,k,n) for f,k,n in weg_(r)[0]],""); G1=60; G2=int(os.environ.get("G2","5000")); AUTO=os.environ.get("AUTO","1")=="1"; CH=150
def eins(i):
    t="/dev/shm/ha_%d_%d"%(i,TV); shutil.rmtree(t,ignore_errors=True); os.makedirs(t)
    try:
        rom=open(L[i],"rb").read(); T,w=weg(rom); K={}
        for f,m,d in T: K[f]=m; K.setdefault(f+d,0)
        k=[(f,K[f]) for f in sorted(K) if f<G2] or [(99999,0)]; aus=[]
        for bi,b in enumerate(BB):
            y=SY[b]; p=t+"/x%d.gba"%bi; open(p,"wb").write(open(BAUTEN+"/"+b+".gba","rb").read()+rom); fd=t+"/d%d"%bi; os.environ["FIGD"]=fd
            h=HV.Harness(p,save=p+".sav",sram_kb=64); s=HV.Satoru(h,y); s.boot(); at=s.g+s.OFF_FRAME; h.write(y["stretchmode"],b"\0" if os.environ.get("NORM") else b"\1"); h.write(y["fs_rate"],b"\0" if AUTO else b"\1")
            h.cmd("keyplan %x %x %s"%(y["line144"],at,",".join("%d:%x"%q for q in k)))
            if not os.environ.get("FIG"): h.cmd("noobj")
            h.cmd("runlines %d %x %d 0 0 1 0"%(G1,at,8*G1)); V=[]; W=[]; n_=0; w2=0; vor=False
            for g in range(G1,G2,CH):
                z=min(G2,g+CH); h.write(y["fs_rate"],b"\0" if AUTO else b"\1"); open(fd,"ab").close(); os.truncate(fd,0); ls=h.cmd("runlines %d %x %d 0 0 240 1"%(z,at,CH*3)); a=np.fromfile(fd,"<u2").reshape(-1,160,240)
                for j,l in enumerate(ls):
                    n=int(l.split()[0]); v=a[j]
                    if V and (v==V[-1][1]).all(): vor=False; continue
                    w2+=not vor; vor=True
                    V.append((n,v.copy())); V=V[-3:]; n_+=1
                    if len(V)<3 or V[2][0]-V[1][0]>1: continue
                    d1=(V[0][1]!=V[1][1]).sum(1)>2; d2=(V[1][1]!=V[2][1]).sum(1)>2; r=np.flatnonzero(d2)
                    if not len(r) or r[-1]-r[0]<15 : continue
                    au=d1.copy(); au[r[0]:r[-1]+1]=False
                    if au.sum()>=16 and d2.sum()>=8: W.append((V[1][0],int(r[0]),int(r[-1]),int(au.sum())))
            h.close(); aus.append((b,n_,W,w2))
        x="%d\t%s\t%s\t%s\n"%(i,"\t".join("%d %d %d"%(n_,len(W),w2) for b,n_,W,w2 in aus),os.path.basename(L[i])[:34]," | ".join("%s %s"%(b,W[:200]) for b,_,W,_2 in aus))
    except BaseException as x_: x="%d\tFEHLER %r\n"%(i,str(x_)[:150])
    shutil.rmtree(t,ignore_errors=True); return x
if __name__=="__main__":
    da={l.split("\t")[0] for l in open(Z)} if os.path.exists(Z) else set()
    with E(int(os.environ.get("KERNE","4"))) as p:
        for l in p.map(eins,[i for i in I if str(i) not in da]): open(Z,"a").write(l)
