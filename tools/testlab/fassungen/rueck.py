"""rueck.py ORDNER TEIL VON ROMS [ids]: Ruecksprung = Punkte, in denen das Bild k gleich k-2 ist, aber k-1 anders, in neu und nicht in alt; und umgekehrt"""
import sys,os
D=sys.argv[1]; sys.argv=['versatz.py']+sys.argv[2:5]+sys.argv[5:]; ids=sys.argv[4].split(',') if len(sys.argv)>4 else None
s=open(D+'/versatz.py').read().split("print(len(Q),'einzuordnen'")[0].replace("os.path.dirname(os.path.abspath(__file__))","'"+D+"'").replace('/dev/shm/versatz2','/dev/shm/rueck'); exec(s)
Q=[r for r in al.values() if not r['ok'] and r.get('anders') and r['anders']<400 and r.get('alt')==r.get('neu')=='max_frames' and (not ids or r['id'] in ids)]
def eins(r):
    i,b,v=r['id'],r['bau'],r['art']; x,_=lauf('alt',b,v,i,[]); y,_=lauf('neu',b,v,i,[]); K=[k+1 for k,(p,q) in enumerate(zip(x,y)) if p!=q and 2<k<N-3][:16]; F=sorted({j for k in K for j in range(k-2,k+2)}); A,B=lauf('alt',b,v,i,F)[1],lauf('neu',b,v,i,F)[1]; o=[]
    for k in K:
        c=[0,0]
        for w,f in enumerate((A,B)):
            for t in range(0,115200,3):
                if f[k][t:t+3]==f[k-2][t:t+3]!=f[k-1][t:t+3]: c[w]+=1
        o.append((k,sum(A[k][t:t+3]!=B[k][t:t+3] for t in range(0,115200,3)),c[0],c[1],aus_(A,k),aus_(B,k)))
    return i,b,v,L[i][3][:40],o
with ThreadPoolExecutor(2) as ex:
    for r in ex.map(eins,Q): print(r[0],r[1],r[2],r[3],' (Bild, anders, Ruecksprung alt/neu, Ausreisser alt/neu)',r[4],flush=True)
