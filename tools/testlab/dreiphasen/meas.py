# meas.py EMU(.gba/.elf base) ROM OUT MODE : g3p key plan, speeds per window, shots at window ends
import sys,os,json,hashlib
sys.path.insert(0,os.environ["GBTEST"])
from harness import Harness, symbols, Satoru
emu,rom,out,mode=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4])
os.makedirs(os.path.dirname(out),exist_ok=True)
INTRO,NAV,WIN,GAP=1200,3000,1200,5000
A0=INTRO+NAV;A1=A0+WIN;B0=A1+GAP;B1=B0+WIN
E=None
EV_DEFERRED=True
_E=lambda ev: sorted([(f,m) for f,m,l in ev]+[(f+l,0) for f,m,l in ev]+[(x,-1) for x in (300,INTRO,A0,A1,B0,B1)]+[(x,-2) for x in (600,900)])
sy=symbols(emu.replace("_gb","_col")+".elf" if "_gb" in emu else emu+".elf")
import subprocess
mpi=out+".mp.bin"
if os.environ.get("GAMEIMAGE"): subprocess.run([os.environ["GAMEIMAGE"],"-test.run","TestGameImageCLI"],env=dict(os.environ,GAMEIMAGE_IN=rom,GAMEIMAGE_OUT=mpi),capture_output=True)
src=mpi if os.path.exists(mpi) and os.path.getsize(mpi)>0 else rom
img=out+".gba"; open(img,"wb").write(open(emu+".gba","rb").read()+open(src,"rb").read())
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import plans
gid=os.path.basename(out).split("_")[0]
ev=plans.events(gid,src,"dmg" if "_gb" in emu else "cgb")
E=_E(ev)
if os.environ.get("UNPAUSE"): E=sorted(E+[(A0-50,-3)])
if src==mpi: os.remove(mpi)
h=Harness(img); s=Satoru(h,sy)
h.frames(120); h.write(sy["stretchmode"],bytes([mode]))
if os.environ.get("DT"): h.write(sy["doubletimer"],bytes([int(os.environ["DT"])]))
h.frames(2)
marks={}; hang=None; unp=None
for f,m in E:
    g=s.gb_frame()
    if g<f and not s.run_gb_frames(f,absolute=True,step=10,max_gba_frames=6000): hang=f; break
    if m==-3:
        from PIL import Image as _I, ImageChops as _C
        def hs():
            t=out+".up.png"; h.shot(t); d=_I.open(t).convert("L"); d.load(); os.environ.get("UPKEEP") and d.save(out+".up%d.png"%s.gb_frame()); os.remove(t); return d
        from collections import Counter as _Ct, defaultdict as _dd
        def _cons(x,y):
            d=_dd(_Ct)
            for p_,q_ in zip(x.getdata(),y.getdata()): d[p_][q_]+=1
            return sum(c.most_common(1)[0][1] for c in d.values())/(x.size[0]*x.size[1])
        def same(x,y,t=0.99): return max(_cons(x,y),_cons(y,x))>=t
        a=hs(); s.run_gb_frames(f+30,absolute=True,step=10,max_gba_frames=600); b=hs()
        if same(a,b):
            h.cmd("keys 8"); s.run_gb_frames(f+36,absolute=True,step=2,max_gba_frames=100); h.cmd("keys 0")
            s.run_gb_frames(f+80,absolute=True,step=10,max_gba_frames=600); c=hs()
            unp="start" if not same(c,b,0.999) else "keins"
            if same(c,b,0.999):
                h.cmd("keys 8"); s.run_gb_frames(f+86,absolute=True,step=2,max_gba_frames=100); h.cmd("keys 0")
        else: unp="laeuft"
        continue
    if m>=0: h.cmd("keys %x"%m)
    elif m==-2: h.shot("%s_%d.png"%(out,f))
    else:
        st=h.stats(); marks[f]=(s.gb_frame(),h.frame(),st); h.shot("%s_%d.png"%(out,f))
def sp(a,b):
    if a in marks and b in marks: return round(100.0*(marks[b][0]-marks[a][0])/max(1,marks[b][1]-marks[a][1]),1)
def busy(a,b):
    if a in marks and b in marks:
        return round((marks[b][2][0]-marks[b][2][1])/max(1,marks[b][0]-marks[a][0]))
r=dict(unpause=unp,pf=True,build="pl1",mp=(src==mpi),intro=sp(300,INTRO),a=sp(A0,A1),b=sp(B0,B1),bi=busy(300,INTRO),ba=busy(A0,A1),bb=busy(B0,B1),hang=hang)
h.close(); os.remove(img)
json.dump(r,open(out+".json","w")); print(json.dumps(r))
