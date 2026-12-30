#!/usr/bin/env python3
"""wege_staende.py NUMMERN AUS.json.gz [--start]: Tempotest-Plaene aus staende/ (Zweig spielstaende): Weg ins Spiel bis zum
Speicherpunkt, danach der Abschnitt "weiter" in Schleife bis GB 11650 (ohne Start). --start: dazu alle 600 Bilder zweimal kurz Start."""
import os
import sys,os,glob,json,gzip,re
ST=os.environ.get('STAENDE',os.path.expandvars('$STAENDE')); G=json.load(gzip.open(os.environ['PLAENE'])); T=dict(a=1,b=2,select=4,sel=4,sl=4,none=0,start=8,r=16,l=32,u=64,d=128)
start='--start' in sys.argv; nr=[int(x) for x in sys.argv[1].split(',')]; P={}; ohne=[]; info={}
sha={int(l.split('\t')[0]):l.split('\t')[1] for l in open(os.environ['LISTE']) if l[0].isdigit()}
for n in nr:
    f=glob.glob(f'{ST}/{n:04d}_*.tasten.tsv')
    if not f: ohne.append(n); continue
    Z=open(f[0]).read().splitlines(); m=re.search(r'Speicherpunkt (\d+), Ende (\d+)',Z[0]); sp,en=int(m[1]),int(m[2]); info[n]=sp
    ms=lambda s: sum(T.get(x,0) for x in s.split('+')); q=[z.split('\t') for z in Z[1:] if z.strip() and '!' not in z]
    E=[[int(t),ms(k),int(d)] for a,t,k,d in q if a=='bis']; W=[[int(t)-sp,ms(k),int(d)] for a,t,k,d in q if a=='weiter' and not ms(k)&8]
    if not W: W=[[0,16,50],[50,1,8],[83,16,40],[123,1,12],[165,32,25],[190,16,60],[250,1,8],[288,64,20],[308,16,40],[348,2,8],[376,128,15],[391,16,40],[431,1,10]]
    per=max(max(w[0]+w[2] for w in W)+10,en-sp if en>sp else 0); t=sp; k=0
    while t<11650:
        E+=[[t+a,b,d] for a,b,d in W if t+a+d<11650]; t+=per; k+=1
        if start and k%1==0: E+=[[t,8,4],[t+20,8,4]]; t+=40
    for x in ('_cgb','_dmg'):
        if sha[n][:8]+x in G: P[sha[n][:8]+x]={'ev':sorted(E)}
json.dump({**G,**P},gzip.open(sys.argv[2],'wt')); print(len(nr)-len(ohne),'mit Weg, ohne:',ohne); print('Speicherpunkt nach 4200:',{n:s for n,s in info.items() if s>4200})
