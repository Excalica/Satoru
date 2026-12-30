import sys
from PIL import Image, ImageDraw
A=sys.argv[1:]; i,TV,g0,ziel=int(A[0]),int(A[1]),int(A[2]),A[3]; BS=A[4].split(",")
sys.argv=["reste.py","/dev/null",BS[0]]
src=open("reste.py").read().split('if __name__')[0]; exec(src)
def bild(v): 
    v=v.reshape(160,240); a=np.zeros((160,240,3),np.uint8)
    for k in range(3): a[...,k]=((v>>(5*k))&31)*255//31
    return Image.fromarray(a)
rom=open(L[i],"rb").read(); K={}
for f,m,d in weg_(rom)[0]: K[f+TV]=m; K.setdefault(f+TV+d,0)
k=[(f,K[f]) for f in sorted(K)] or [(99999,0)]
S=[]
import tempfile
for n,(b,art) in enumerate([(BS[0],0)]+[(b,2) for b in BS]):
    globals()['y']=HV.symbols(BAUTEN+"/"+b+".elf"); t=tempfile.mkdtemp(dir="/dev/shm"); p=t+"/x.gba"; open(p,"wb").write(open(BAUTEN+"/"+b+".gba","rb").read()+rom)
    q=Lauf(p,k,art); q.bis(g0,0); X=[]
    for nn,v in q.bis(g0+8): X.append((nn,(v[YY] if art==0 else v).copy()))
    q.h.close(); shutil.rmtree(t); S.append((("Normal (Vorlage) " if art==0 else "Vollbild ")+b,X[:8]))
W=Image.new("RGB",(8*244,len(S)*176),(40,40,40)); d=ImageDraw.Draw(W)
for r,(n,X) in enumerate(S):
    for c,(nn,v) in enumerate(X): W.paste(bild(v),(c*244,r*176+14)); d.text((c*244+2,r*176+1),"%s GB%d"%(n,nn),fill=(255,255,255))
W.save(ziel)
