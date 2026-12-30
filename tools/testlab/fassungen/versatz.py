"""versatz.py (wie versatz.py, dazu Ausreisser: Punkte, die in genau EINEM Bild weit weg von davor UND danach sind, waehrend davor und danach fast gleich sind; findet falsche Farben fuer ein Bild) TEIL VON ROMORDNER : in den Ordner alle8 legen. Ordnet jede auffaellige Zeile aus alle_TEIL_VON.jsonl ein, bei der Tempo, Ton und Ende gleich sind und nur Bilder anders sind.
Nimmt dazu die abweichenden Bilder mit ihren Nachbarn in beiden Fassungen auf (alle.py legt wegen eines Versatzes um 1 das Bild DANEBEN ab) und sieht je Bildzeile nach: gleich dem Bild davor, dem Bild danach, oder keinem?
  sauber   = das ganze Bild ist das davor oder das danach (der Wechsel kommt nur ein Bild frueher oder spaeter)
  gemischt = ein Teil ist schon das neue Bild, ein Teil noch das alte (Riss)
  eigen    = Bewegung in jedem Bild, so nicht zu entscheiden
Ergebnis versatz_TEIL_VON.jsonl und eine Zusammenfassung. Fortsetzbar"""
import sys,os,json,hashlib,subprocess,struct
from concurrent.futures import ThreadPoolExecutor
W=os.path.dirname(os.path.abspath(__file__)); teil,von=int(sys.argv[1]),int(sys.argv[2]); ROMS=sys.argv[3]; N=2000; K=int(os.environ.get('KERNE','2'))
VB=dict(std='020001f3',sc='020001f3',ed='020001f3',tilt='020001f3',ezo='020001f3',rumble='020001f3',ezode='02000263',bl='020004b3'); SH='/dev/shm/versatz2'; os.makedirs(SH,exist_ok=True)
L={z.split('\t')[0]:z.rstrip('\n').split('\t') for z in open(W+'/liste.tsv',encoding='utf8')}; aus=f'{W}/versatz2_{teil}_{von}.jsonl'; da={(r['id'],r['bau'],r['art']) for r in map(json.loads,open(aus))} if os.path.exists(aus) else set()
al={(r['id'],r['bau'],r['art']):r for r in map(json.loads,open(f'{W}/alle_{teil}_{von}.jsonl'))}; Q=[r for k,r in al.items() if not r['ok'] and k not in da and r.get('anders') and r.get('alt')==r.get('neu')=='max_frames']
gr={int(L[r['id']][2]) for r in Q}; ges={L[r['id']][1] for r in Q}; wo={}
for d,_,fs in os.walk(ROMS):
    for f in fs:
        p=os.path.join(d,f)
        if os.path.isfile(p) and os.path.getsize(p) in gr:
            h=hashlib.sha1(open(p,'rb').read()).hexdigest()
            if h in ges: wo.setdefault(h,p)
TA=','.join('%d:%d,%d:0'%(700+q*60,(8,1,1)[q%3],706+q*60) for q in range((N-750)//60))
def lauf(w,b,v,i,F):
    n=f'{SH}/{i}{b}{v}{w}{len(F)}'; open(n+'.gba','wb').write(open(f'{W}/{w}/{b}.gba','rb').read()+open(wo[L[i][1]],'rb').read()); e=dict(os.environ,LD_LIBRARY_PATH=W,SC_SCHNELL='1',SC_HASH=n+'.h',SC_PEEK='03005550')
    if v=='V': e['SC_POKE']='120:%s:1'%VB[b]
    if F: e.update(SC_FILM=n+'.f',SC_FILM_FENSTER=','.join(map(str,F)))
    subprocess.run([W+'/mgba-headless','--max-frames',str(N),'--input-sequence',TA,'--summary',n+'.js','--screenshot',n+'.ppm',n+'.gba'],env=e,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=600)
    d=open(n+'.h','rb').read(); h=struct.unpack('<%dI'%((len(d)-4)//4),d[:-4])[0::2]; f=open(n+'.f','rb').read() if F else b''
    for q in ('.gba','.js','.t','.f','.h','.sav','.ppm'): os.path.exists(n+q) and os.remove(n+q)
    return h,{k:f[t*115200:(t+1)*115200] for t,k in enumerate(F)}
def art_(f,k):
    v=g=b=e=0
    for r in range(160):
        z=[f[j][r*720:r*720+720] for j in (k-1,k,k+1)]; p,n=z[1]==z[0],z[1]==z[2]; b+=p and n; v+=p and not n; g+=n and not p; e+=not p and not n
    c='sauber' if not e and not(v and g) else 'eigen' if e>=(v+g+e)*0.8 else 'gemischt'; return c,(v,g,b,e)
def aus_(f,k):
    v,m,n=(f[j] for j in (k-1,k,k+1)); c=0
    if m==v or m==n: return 0
    for t in range(0,115200,3):
        if m[t:t+3]!=v[t:t+3] and m[t:t+3]!=n[t:t+3] and max(abs(m[t+q]-v[t+q]) for q in (0,1,2))>60 and max(abs(m[t+q]-n[t+q]) for q in (0,1,2))>60 and max(abs(v[t+q]-n[t+q]) for q in (0,1,2))<40: c+=1
    return c
def eins(r):
    i,b,v=r['id'],r['bau'],r['art']; o=dict(id=i,bau=b,art=v,name=L[i][3][:60],anders=r['anders'],gb=[r['gb_alt'],r['gb']],ton=r['ton'])
    try:
        x,_=lauf('alt',b,v,i,[]); y,_=lauf('neu',b,v,i,[]); D=[k+1 for k,(p,q) in enumerate(zip(x,y)) if p!=q and 0<k<N-2][:24]; F=sorted({j for k in D for j in (k-1,k,k+1)}); A,B=lauf('alt',b,v,i,F)[1],lauf('neu',b,v,i,F)[1]
        o['bilder']=[(k,)+art_(A,k)+art_(B,k)+(sum(A[k][t:t+3]!=B[k][t:t+3] for t in range(0,115200,3)),aus_(A,k),aus_(B,k)) for k in D]
    except Exception as q: o['fehler']=repr(q)[:120]
    return o
print(len(Q),'einzuordnen',flush=True)
with ThreadPoolExecutor(K) as ex, open(aus,'a') as f:
    for o in ex.map(eins,Q): f.write(json.dumps(o)+'\n'); f.flush()
R=[json.loads(z) for z in open(aus)]; import collections; C=collections.Counter()
for o in R:
    for q in o.get('bilder',[]): C['v2.0 %s, v2.0a %s'%(q[1],q[3])]+=1
print('VERSATZ TEIL',teil,'VON',von,':',len(R),'Laeufe mit anderen Bildern bei gleichem Ton, Tempo und Ende;',sum(o['anders'] for o in R),'Bilder von',len(al)*N); [print('  %5d Bilder: %s'%(n,k)) for k,n in C.most_common()]
for o in R:
    if any((q[1]!='gemischt' and q[3]=='gemischt') or (q[1]=='sauber' and q[3]=='eigen') or q[7]>=q[6]+100 for q in o.get('bilder',[])) or o.get('fehler') or o['gb'][0]!=o['gb'][1] or not o['ton']: print('  ansehen:',o['id'],o['bau'],o['art'],o['name'][:44],o['gb'],[(q[0],q[1],q[3],'Ausreisser %d/%d'%(q[6],q[7])) for q in o.get('bilder',[])][:6],o.get('fehler',''))
