"""alle.py TEIL VON ROMORDNER [--bauten std,sc,...] [--arten N,V] [--bilder 2000]     Fortsetzbar: einfach neu starten.
Jedes Spiel der Sammlung in jeder Fassung: v2.0 (alt/) gegen v2.0a (neu/), gleiche Tasten, Normalbild (N) und Vollbild (V).
Verglichen wird JEDES Bild und der Ton (Pruefsummen), dazu Tempo (GB-Bilder je GBA-Bild), Absturz und stehendes Bild (Feld steht = Bilder am Ende ohne Aenderung).
TEIL 0..VON-1. Ergebnis alle_TEIL_VON.jsonl, Zusammenfassung alle_zus_TEIL_VON.txt"""
import sys,os,json,hashlib,subprocess,struct,time,collections
from concurrent.futures import ThreadPoolExecutor
W=os.path.dirname(os.path.abspath(__file__)); A=sys.argv; teil,von=int(A[1]),int(A[2]); ROMS=A[3]
def opt(n,d): return A[A.index(n)+1] if n in A else d
VB=dict(std='020001f3',sc='020001f3',ed='020001f3',tilt='020001f3',ezo='020001f3',rumble='020001f3',ezode='02000263',bl='020004b3')
BAU=opt('--bauten',','.join(VB)).split(','); ART=opt('--arten','N,V').split(','); N=int(opt('--bilder','2000')); NUR=opt('--nummern','')
SH='/dev/shm/alle_'+hashlib.md5(W.encode()).hexdigest()[:6]; os.makedirs(SH,exist_ok=True); AF=W+'/auffaellig'; os.makedirs(AF,exist_ok=True)
L=[z.rstrip('\n').split('\t') for z in open(W+'/liste.tsv',encoding='utf8')]; M=[a for q,a in enumerate(L) if q%von==teil]
if NUR: M=[a for a in L if a[0] in NUR.split(',')]
aus=f'{W}/alle_{teil}_{von}.jsonl'; fertig=set()
if os.path.exists(aus): fertig={(r['id'],r['bau'],r['art']) for r in map(json.loads,open(aus)) if 'fehler' not in r}
RF=[(b,v) for b,v in ((x,y) for x in ('std','sc') for y in 'NV') if b in BAU and v in ART]; RF+=[(b,v) for v in ART for b in BAU if (b,v) not in RF]   # erst Standard und SuperChis in N und V, dann die anderen in N, zuletzt in V
AUFG=[(b,v,a) for b,v in RF for a in M if (a[0],b,v) not in fertig]
gr={int(a[2]) for a in M}; ges={a[1] for a in M}; wo={}
def sha(p): return hashlib.sha1(open(p,'rb').read()).hexdigest(),p
k=[os.path.join(d,f) for d,_,fs in os.walk(ROMS) for f in fs]; k=[p for p in k if os.path.isfile(p) and os.path.getsize(p) in gr]
with ThreadPoolExecutor(4) as ex:
    for h,p in ex.map(sha,k):
        if h in ges: wo.setdefault(h,p)
print(len(M),'Spiele,',len(AUFG),'Vergleiche offen,',len(wo),'von',len(ges),'ROMs',flush=True)
TA=','.join('%d:%d,%d:0'%(700+q*60,(8,1,1)[q%3],706+q*60) for q in range((N-750)//60))
def lauf(emu,rom,n,vb,fen=None):
    open(n+'.gba','wb').write(open(emu,'rb').read()+rom)
    e=dict(os.environ,LD_LIBRARY_PATH=W,SC_SCHNELL='1',SC_HASH=n+'.h',SC_PEEK='03005550')
    if vb: e['SC_POKE']='120:%s:1'%vb
    if fen: e.update(SC_FILM=n+'.f',SC_FILM_FENSTER=','.join(map(str,fen)))
    subprocess.run([W+'/mgba-headless','--max-frames',str(N),'--input-sequence',TA,'--summary',n+'.js','--screenshot',n+'.ppm',n+'.gba'],env=e,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=600)
    j=json.load(open(n+'.js')); d=open(n+'.h','rb').read(); f=open(n+'.f','rb').read() if fen and os.path.exists(n+'.f') else b''
    for x in ('.gba','.js','.t','.f','.h','.sav','.ppm'): os.path.exists(n+x) and os.remove(n+x)
    gb,=struct.unpack('<I',d[-4:]); q=struct.unpack('<%dI'%((len(d)-4)//4),d[:-4]); return dict(ende=j['reason'],pc=j['pc'],gb=gb,b=q[0::2],ton=q[1::2],film=f)
def eins(a):
    b,v,z=a; t0=time.time(); r=dict(id=z[0],bau=b,art=v); n=f'{SH}/{z[0]}{b}{v}'
    try:
        rom=open(wo[z[1]],'rb').read(); vb=VB[b] if v=='V' else None; x=lauf(f'{W}/alt/{b}.gba',rom,n+'a',vb); y=lauf(f'{W}/neu/{b}.gba',rom,n+'n',vb); D=[i for i,(p,q) in enumerate(zip(x['b'],y['b'])) if p!=q]
        r.update(alt=x['ende'],neu=y['ende'],gb_alt=x['gb'],gb=y['gb'],anders=len(D),erst=D[0] if D else None,letzt=D[-1] if D else None,ton=int(x['ton'][-1]==y['ton'][-1]),bilder=len(y['b']),wechsel=len(set(y['b'])),steht=len(y['b'])-1-max((i for i in range(1,len(y['b'])) if y['b'][i]!=y['b'][i-1]),default=0))
        r['ok']=int(not D and r['ton'] and y['ende']=='max_frames' and x['ende']==y['ende'] and len(x['b'])==len(y['b']) and x['gb']==y['gb'])
        if D:   # drei Stellen als Bild ablegen: erste, mittlere, letzte Abweichung
            F=sorted({D[0],D[len(D)//2],D[-1]}); r['stellen']=F
            for w,e in (('alt','a'),('neu','n')): open(f'{AF}/{z[0]}_{b}_{v}_{w}.rgb','wb').write(lauf(f'{W}/{w}/{b}.gba',rom,n+e,vb,F)['film'])
    except Exception as q: r['fehler']=repr(q)[:160]; r['ok']=0
    r['s']=round(time.time()-t0,1); return r
if '--lib' in A: raise SystemExit
with ThreadPoolExecutor(os.cpu_count() or 4) as ex, open(aus,'a') as f:
    for q,r in enumerate(ex.map(eins,AUFG),1):
        f.write(json.dumps(r)+'\n'); f.flush()
        if not r['ok']: print('  AUFFAELLIG',json.dumps(r),flush=True)
        if q%100==0: print(q,'von',len(AUFG),flush=True)
al={(r['id'],r['bau'],r['art']):r for r in map(json.loads,open(aus))}; o=[f'ALLE TEIL {teil} VON {von}']
for b in BAU:
    for v in ART:
        R=[r for (i,x,y),r in al.items() if x==b and y==v]
        if R: o.append('%s %s: %d fertig, %d gleich (jedes Bild, Ton, Tempo), Absturz v2.0 %d, v2.0a %d, GB-Bilder v2.0 %d, v2.0a %d'%(b,v,len(R),sum(r['ok'] for r in R),sum(r.get('alt')!='max_frames' for r in R),sum(r.get('neu')!='max_frames' for r in R),sum(r.get('gb_alt',0) for r in R),sum(r.get('gb',0) for r in R)))
o+=['  '+json.dumps(r) for r in al.values() if not r['ok']]; open(f'{W}/alle_zus_{teil}_{von}.txt','w').write('\n'.join(o)+'\n'); print('\n'.join(o))
