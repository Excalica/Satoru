import sys,os,hashlib,json,gzip,shutil,subprocess; import numpy as np; from concurrent.futures import ProcessPoolExecutor as E
HIER=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HIER+"/hl"); import harness as HV
BAUTEN=os.environ["BAUTEN"]          # Ordner mit NAME.gba und NAME.elf
ROMS=os.environ["ROMS"]              # Ordner der ausgepackten Bibliothek
LISTE=os.environ["LISTE"]            # romliste.tsv (index, sha1, bytes, pfad)
PLAENE=os.environ.get("PLAENE",HIER+"/../dreiphasen/plaene.json.gz")
L={}
for l in open(LISTE,encoding="utf-8").read().split("\n")[1:]:
    if l: q=l.split("\t"); L[int(q[0])]=os.path.join(ROMS,q[3])
P=json.load(gzip.open(PLAENE,"rt")); K_=(0,8,1,8,1,0x10,1,0x80,1,0x10,8,1)
def weg_(rom):
    k8=hashlib.sha1(rom).hexdigest()[:8]; pl=P.get(k8+("_cgb" if rom[0x143]&0x80 else "_dmg")) or P.get(k8+"_dmg") or P.get(k8+"_cgb")
    if pl: return [(f,k,n) for f,k,n in pl["ev"]],"plan"
    return [(150*n,k,8) for n,k in enumerate(K_) if k],"kurz"
