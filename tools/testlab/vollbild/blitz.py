"""blitz.py GBA ELF ROM SAV ART(N|V) AUS [modus]: jedes GBA-Bild; meldet Bilder, die stark von beiden Nachbarn abweichen (Blitz)"""
import sys,os; sys.path.insert(0,os.environ['GBTEST'])
from harness import Harness,Satoru,symbols
import numpy as np
from PIL import Image
gba,elf,rom,sav,art,aus=sys.argv[1:7]; os.makedirs(aus,exist_ok=True); D='/dev/shm/bl_%d'%os.getpid(); os.makedirs(D)
open(D+'/g.gba','wb').write(open(gba,'rb').read()+open(rom,'rb').read()); s0=open(sav,'rb').read(); open(D+'/g.sav','wb').write((s0+b'\xff'*(65536-len(s0)))[:int(os.environ.get('KB','64'))*1024])
y=symbols(elf); h=Harness(D+'/g.gba',save=D+'/g.sav',sram_kb=int(os.environ.get('KB','64'))); s=Satoru(h,y); h.frames(120); h.write(y['stretchmode'],bytes([art=='V'])); [h.write(y[p.split('=')[0]],bytes([int(p.split('=')[1])])) for p in os.environ.get('POKE','').split(',') if p]; h.frames(480)
w0=int.from_bytes(h.read(0x4000204,2),'little')
if os.environ.get('WAIT'): h.write(0x4000204,int(os.environ['WAIT'],16).to_bytes(2,'little'))
print('WAITCNT',hex(w0),'jetzt',h.read(0x4000204,2).hex())
def t(k,a=5,w=35): h.cmd('keys %x'%k); h.frames(a); h.cmd('keys 0'); h.frames(w)
t(8,5,60)
for i in range(3): t(1)
h.frames(200)
for i in range(3): t(1)
for i in range(3): t(2)
h.frames(120); h.shot(aus+'/start.png')
R,L,U,DN=16,32,64,128
W=[(DN,60),(0,20),(L,60),(0,20),(U,60),(0,20),(R,60),(0,20)]*3+[(8,5),(0,40),(DN,5),(0,20),(2,5),(0,40)]+[(R,90),(0,30),(U,90),(0,30),(L,90),(0,30),(DN,90),(0,30)]*2
if os.environ.get('LANG_WEG'):
    import random; q=random.Random(int(os.environ['LANG_WEG'])); W=[]
    for i in range(45): W+=[(q.choice([R,L,U,DN]),q.choice([30,60,90])),(0,10)]+([(2,5),(0,15)] if i%3==2 else [])+([(8,5),(0,50),(2,5),(0,30)] if i%8==7 else [])
b=[];n=0;fund=[]
def lies(): h.shot(D+'/x.png'); return np.asarray(Image.open(D+'/x.png').convert('RGB')).astype(int)
last=[]
for k,d in W:
    h.cmd('keys %x'%k)
    for i in range(d):
        h.frames(1); a=lies(); last.append(a); n+=1
        if len(last)==5:
            m=[last[0],last[1]];z=last[4]
            for c,(q,f) in enumerate(((last[2],n-3),)):
                p=last[1]; r=last[3]
                hell=((q.min(2)>=215)&(p.min(2)<200)&((r.min(2)<200)|(z.min(2)<200))).mean()   # wird weiss und gleich wieder zurueck (1-2 Bilder)
                grau=((q.max(2)-q.min(2)<12)&(p.max(2)-p.min(2)>40)&((r.max(2)-r.min(2)>40)|(z.max(2)-z.min(2)>40))).mean()  # Farbe weg
                stoss=((np.abs(q-p).sum(2)>90)&((np.abs(p-r).sum(2)<30)|(np.abs(p-z).sum(2)<30))).mean()
                if hell>.02 or grau>.08 or stoss>.22:
                    fund.append((f,round(float(hell),2),round(float(grau),2),round(float(stoss),2)))
                    if len(fund)<=6: Image.fromarray(np.hstack([x.astype('uint8') for x in last])).save(aus+'/blitz_%04d.png'%f)
            last.pop(0)
        if n%200==0: Image.fromarray(a.astype('uint8')).save(aus+'/bild_%04d.png'%n)
h.cmd('keys 0'); h.close(); print(os.path.basename(aus),'Bilder',n,'Blitze',len(fund),fund[:12]); os.system('rm -rf '+D)
