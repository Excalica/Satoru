# mklogo.py COLS ROWS OUT.h : docs/satoru_logo.png -> 4bpp tiles in font palette colours 10 (light) and 11 (dark),
# deduplicated, plus the tile map (0xFF: empty); writes preview_COLSxROWS.png. src/satorulogo.h is "6 10".
import sys
from PIL import Image
C,R=int(sys.argv[1]),int(sys.argv[2])
im=Image.open('/home/user/satoru_master/docs/satoru_logo.png').convert('RGBA')
W,H=C*8,R*8
s=min(W/im.width,H/im.height); w,h=max(1,round(im.width*s)),max(1,round(im.height*s))
sm=im.resize((w,h),Image.LANCZOS)
can=Image.new('RGBA',(W,H),(0,0,0,0)); can.paste(sm,((W-w)//2,(H-h)//2))
LIGHT=(24,165,231); DARK=(0,82,239)
px=[[0]*W for _ in range(H)]
for y in range(H):
    for x in range(W):
        r,g,b,a=can.getpixel((x,y))
        if a<110: continue
        dl=sum((u-v)**2 for u,v in zip((r,g,b),LIGHT)); dd=sum((u-v)**2 for u,v in zip((r,g,b),DARK))
        px[y][x]=10 if dl<=dd else 11
tiles=[];mp=[]
for ty in range(R):
    for tx in range(C):
        t=[]
        for y in range(8):
            v=0
            for x in range(8): v|=px[ty*8+y][tx*8+x]<<(4*x)
            t.append(v)
        if not any(t): mp.append(0xFF); continue
        if t in tiles: mp.append(tiles.index(t))
        else: tiles.append(t); mp.append(len(tiles)-1)
prev=Image.new('RGB',(W,H)); 
for y in range(H):
    for x in range(W): prev.putpixel((x,y),{0:(0,0,0),10:LIGHT,11:DARK}[px[y][x]])
prev.resize((W*4,H*4),Image.NEAREST).save('preview_%dx%d.png'%(C,R))
o=open(sys.argv[3],'w',newline='\r\n')
o.write('//The Satoru logo (docs/satoru_logo.png) for the loading screen, %dx%d tiles: font palette colours\n'%(C,R))
o.write('//10 and 11 (the logo\'s two blues), made by mklogo.py. Map 0xFF: no tile.\n')
o.write('#define LOGO_COLS %d\n#define LOGO_ROWS %d\n#define LOGO_TILES %d\n'%(C,R,len(tiles)))
o.write('static const u32 logo_tiles[LOGO_TILES][8] = {\n')
for t in tiles: o.write('\t{'+','.join('0x%08X'%v for v in t)+'},\n')
o.write('};\nstatic const u8 logo_map[LOGO_ROWS * LOGO_COLS] = {\n')
for ty in range(R): o.write('\t'+','.join('0x%02X'%v for v in mp[ty*C:(ty+1)*C])+',\n')
o.write('};\n')
print(len(tiles),"tiles")
