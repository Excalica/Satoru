# figb.py ZIEL BAU,BAU NUMMER.. : fehlende Figuren im Vollbild gegen das Normalbild desselben Baus, dazu Blinkhaelften
from gemein import *
Z=sys.argv[1]; BB=sys.argv[2].split(","); I=list(map(int,sys.argv[3:]))

TV=int(os.environ.get("TV","0")); weg=lambda r:([(f+TV,k,n) for f,k,n in weg_(r)[0]],"")
SY={b:HV.symbols(BAUTEN+"/"+b+".elf") for b in BB}; BILD=int(os.environ.get('BILD','0')); G1=60; G2=int(os.environ.get("G2","5000")); AUTO=os.environ.get("AUTO","1")=="1"; N=240*160; CH=150; BEF,AFT=10,3; MAXV=24; GREYS=(0xF8,0xA8,0x50,0)
YY=np.repeat((np.arange(160)*231>>8)+8,240)*240+np.tile((np.arange(240)*171>>8)+40,160)
class Ref:   # Normalbild desselben Baus (ohne=1: GBA-Figuren aus), auf Vollbild gerechnet
    def __init__(s,datei,y,k,t,ohne):
        s.f=datei+"n%d"%ohne; os.environ["FIGD"]=s.f; s.h=HV.Harness(datei,save=s.f+".sav",sram_kb=64); q=HV.Satoru(s.h,y); q.boot(); s.at=q.g+q.OFF_FRAME; s.g=0; s.B={}
        s.h.cmd("keyplan %x %x %s"%(y["line144"],s.at,",".join("%d:%x"%z for z in k)))
        if ohne: s.h.cmd("noobj")
    def bis(s,z,ab):
        while s.g<z:
            e=min(z,s.g+100); open(s.f,"ab").close(); os.truncate(s.f,0); ls=s.h.cmd("runlines %d %x %d 0 0 240 1"%(e,s.at,8*e if not s.g else 900)); a=np.fromfile(s.f,"<u2").reshape(-1,N)
            for j,l in enumerate(ls):
                n=int(l.split()[0])
                if n>=ab-60: s.B[n]=a[j][YY]
            s.g=e
            if not ls: break
        for q in [q for q in s.B if q<ab-60]: del s.B[q]
def blink(P,cs):
    # Fenster zu 32 GB-Bildern: Normalbild blinkt im Zweiertakt (>=20 Bilder, >=3 Felder), Vollbild trifft nur eine Haelfte (>=6 Bilder, >=95 %)
    fl={n for n in P if n+1 in P and n+2 in P and int((P[n]^P[n+1]).sum())-2*int((P[n]^P[n+2]).sum())>=3}; w=v=0; wo=[]
    for a in range(60,5000,32):
        if sum(n in fl for n in range(a,a+32))<20: continue
        c=[c for n,c in cs if a<=c<a+32]
        if len(c)<6: continue
        w+=1; e=sum(x&1 for x in c)
        if min(e,len(c)-e)<=.05*len(c): v+=1; wo.append(a)
    return "%d/%d@%s"%(v,w,",".join(map(str,wo[:12])))
def zell(m): return m.reshape(20,8,30,8).sum((1,3))
def eins(i,mdl=None):
    t="/dev/shm/fv_%d_%d"%(i,TV); shutil.rmtree(t,ignore_errors=True); os.makedirs(t)
    try:
        rom=open(L[i],"rb").read(); T,w=weg(rom); K={}
        for f,m,d in T: K[f]=m; K.setdefault(f+d,0)
        k=[(f,K[f]) for f in sorted(K) if f<G2] or [(99999,0)]; md=mdl or ("CGB" if rom[0x143]&0x80 else "SGB" if rom[0x146]==3 and rom[0x14b]==0x33 else "DMG"); R=[]; H=[]; PC=[{} for _ in BB]
        for bi,b in enumerate(BB):
            y=SY[b]; emu=bytearray(open(BAUTEN+"/"+b+".gba","rb").read())
            if md=="DMG":
                a0,b0=y["GBPalettes"]-0x08000000,y["GBPalettes_end"]-0x08000000
                for q in range(a0,b0,3): emu[q:q+3]=bytes([GREYS[(q-a0)//3%4]])*3
            p=t+"/x%d.gba"%bi; open(p,"wb").write(bytes(emu)+rom); R+=[Ref(p,y,k,t,o) for o in(0,1)]; fd=t+"/d%d"%bi; os.environ["FIGD"]=fd; h=HV.Harness(p,save=p+".sav",sram_kb=64); s=HV.Satoru(h,y); s.boot(); at=s.g+s.OFF_FRAME; h.write(y["stretchmode"],b"\1"); h.write(y["fs_rate"],b"\0" if AUTO else b"\1")
            h.cmd("keyplan %x %x %s"%(y["line144"],at,",".join("%d:%x"%q for q in k))); h.cmd("runlines %d %x %d 0 0 1 0"%(G1,at,8*G1)); H.append(dict(h=h,y=y,at=at,fd=fd,alt=None,d=0,n=0,passt=0,fehl=[],and_=[],lz=-99,lauf=0,mx=0,mxw=0,l1=0,m1=0,m1w=0,fz=0,vz=0,such=-99,al=0,am=0,amw=0,fdn=0))
        for g in range(G1,G2,CH):
            z=min(G2,g+CH)
            for r in R: r.bis(z+AFT+2+MAXV,g-MAXV)
            for bi,q in enumerate(H):
                A,O=R[2*bi].B,R[2*bi+1].B
                for f_ in A:
                    if f_ in O and f_ not in PC[bi]: PC[bi][f_]=zell(A[f_]!=O[f_])>=12
                q["h"].write(q["y"]["fs_rate"],b"\0" if AUTO else b"\1"); open(q["fd"],"ab").close(); os.truncate(q["fd"],0); ls=q["h"].cmd("runlines %d %x %d 0 0 240 1"%(z,q["at"],CH*3)); a=np.fromfile(q["fd"],"<u2"); a=a.reshape(-1,N)
                for j,l in enumerate(ls):
                    n=int(l.split()[0]); v=a[j]
                    if n>z+1 or n<1 or (q["alt"] is not None and (v==q["alt"]).all()): continue
                    q["alt"]=v.copy(); q["n"]+=1
                    if (v==v[0]).all(): q["fz"]+=0; continue
                    def best(C): return max(((int((A[c][::3]==v[::3]).sum()),c) for c in C if c in A),default=(0,None))
                    m,c=best(range(n+q["d"]-BEF,n+q["d"]+AFT+1))
                    if m<.85*N/3 and n>q["such"]+5:
                        q["such"]=n; m2,c2=best(range(n-60,n+MAXV))
                        if m2>m+N/30: q["d"]=c2-n+2; m,c=m2,c2
                    if c is None or m<.7*N/3: continue
                    q.setdefault("cs",[]).append((n,c)); q["passt"]+=1; X,Y_=A[c],O[c]; V=X!=Y_; vz=zell(V); ok=vz>=12; q["vz"]+=int(ok.sum())
                    ms=zell(V&(v==Y_)); an=zell(V&(v!=Y_)&(v!=X)); f=int((ok&(ms>=.8*vz)).sum()); an_=int((ok&(an>=.8*vz)).sum()); q["fdn"]+=f
                    if BILD and n>=BILD and "b" not in q:
                        q["b"]=1; np.save(".fb_%d_%s.npy"%(i,BB[H.index(q)]),np.stack([v,X,Y_,np.kron((ok&(ms>=.8*vz)),np.ones((8,8))).astype("u2").ravel(),np.full(N,n,"u2"),np.full(N,c,"u2")]))
                    if f>=3:
                        q["fehl"].append((n,f,c)); q["lauf"]+=1
                        if q["lauf"]>q["mx"]: q["mx"],q["mxw"]=q["lauf"],n
                    else: q["lauf"]=0
                    q["l1"]=q["l1"]+1 if f>=1 else 0
                    if q["l1"]>q["m1"]: q["m1"],q["m1w"]=q["l1"],n
                    if an_>=4: q["and_"].append((n,an_,c)); q["al"]+=1
                    else: q["al"]=0
                    if q["al"]>q["am"]: q["am"],q["amw"]=q["al"],n
        BL=" || BLINK "+" ".join("%s:%s"%(b,blink(PC[bi],H[bi].get("cs",[]))) for bi,b in enumerate(BB))
        for q in H: q["h"].close()
        for r in R: r.h.close()
        if 0 and mdl is None and H[-1]["passt"]<.5*H[-1]["n"]:
            P_=[q["passt"] for q in H]; z=eins(i,"AGB"); z_=z.split("\t")
            if len(z_)>4 and int(z_[2].split()[1])>P_[0]: return z
            os.makedirs(t,exist_ok=True)
        x="%d\t%s\t%s\t%s\t%s\n"%(i,md,"\t".join("%d %d %d %d %d@%d %d@%d %d %d@%d"%(q["n"],q["passt"],len(q["fehl"]),q["fdn"],q["mx"],q["mxw"],q["m1"],q["m1w"],len(q["and_"]),q["am"],q["amw"]) for q in H),os.path.basename(L[i])[:34]," | ".join("%s %s"%(b,q["fehl"][:200]) for b,q in zip(BB,H)))
        x=x.rstrip("\n")+BL+"\n"
    except BaseException as x_: x="%d\tFEHLER %r\n"%(i,str(x_)[:150])
    shutil.rmtree(t,ignore_errors=True); return x
if __name__=="__main__":
    da={l.split("\t")[0] for l in open(Z)} if os.path.exists(Z) else set()
    with E(int(os.environ.get("KERNE","4"))) as p:
        for l in p.map(eins,[i for i in dict.fromkeys(I) if str(i) not in da]): open(Z,"a").write(l)
