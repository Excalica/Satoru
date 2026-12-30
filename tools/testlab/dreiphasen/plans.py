# plans.py: Tastenplan je Spiel und Modell mit Pathfinder + pausecheck. Cache plans/ID_MODEL.json.
import json,os,gzip,sys
H=os.path.dirname(os.path.abspath(__file__)); W=os.environ.get("PLANS",H); os.makedirs(W+"/plans",exist_ok=True)
sys.path.insert(0,H)
INTRO,NAV,WIN,GAP=1200,3000,1200,5000
A0=INTRO+NAV;A1=A0+WIN;B0=A1+GAP;B1=B0+WIN
_PF=None
def pf():
    global _PF
    if _PF is None: _PF=json.load(gzip.open(H+"/pathfinder.json.gz"))
    return _PF
def default_way(): return [(f,m,l) for f in range(INTRO,A0,60) for (m,l,o) in ((8,5,0),(1,5,30)) for f in [f+o]]
def play():
    ev=[];dirs=[0x10,0x10,0x20,0x40,0x80,0x10,0x80,0x40]
    for i,f in enumerate(range(A0,B1-20,120)):
        d=dirs[i%8]; ev+=[(f,1,5),(f+20,d,40),(f+70,2,5),(f+90,1|d,20)]
    return ev
def events(gid,rom,model):
    """-> sorted list of (frame,keys,len): Weg ins Spiel (Pathfinder oder Standard) + ggf. Entpause-Start + Spielmuster."""
    p=f"{W}/plans/{gid}_{model}.json"
    if os.path.exists(p): return [tuple(x) for x in json.load(open(p))["ev"]]
    e=pf().get(gid,{})
    way=[tuple(x) for x in e["wayin"] if INTRO<=x[0]<A0] if "wayin" in e else default_way()
    import pausecheck
    k=sorted(way+play())
    k2,info=pausecheck.choose(rom,model,k,A0,f"{W}/plans/tmp_{gid}_{model}")
    r=dict(ev=sorted(k2),pathfinder="wayin" in e,pause=info)
    json.dump(r,open(p+".tmp","w")); os.replace(p+".tmp",p)
    return [tuple(x) for x in r["ev"]]
