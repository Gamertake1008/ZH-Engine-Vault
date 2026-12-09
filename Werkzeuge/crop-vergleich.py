"""crop-vergleich.py a.bmp b.bmp x0 y0 x1 y1 out.png [zoom]: a | b | Abweichung (rot >8, gelb >1, blau 1), vergroessert."""
import struct, zlib, sys
def bmp(p):
    d=open(p,'rb').read(); off=struct.unpack_from('<I',d,10)[0]; w,h=struct.unpack_from('<ii',d,18); bp=struct.unpack_from('<H',d,28)[0]//8
    st=(w*bp+3)&~3
    return lambda x,y: tuple(d[off+((h-1-y) if h>0 else y)*st+x*bp+i] for i in (2,1,0))
a,b=bmp(sys.argv[1]),bmp(sys.argv[2]); x0,y0,x1,y1=map(int,sys.argv[3:7]); out=sys.argv[7]; z=int(sys.argv[8]) if len(sys.argv)>8 else 4
W=(x1-x0); H=(y1-y0); rows=[]
for y in range(y0,y1):
    r=bytearray()
    for img in (0,1,2):
        for x in range(x0,x1):
            pa,pb=a(x,y),b(x,y)
            if img==0: px=pa
            elif img==1: px=pb
            else:
                m=max(abs(i-j) for i,j in zip(pa,pb)); px=(255,0,0) if m>8 else (255,255,0) if m>1 else (0,0,255) if m==1 else tuple(v//3 for v in pa)
            r+=bytes(px)*z
        r+=bytes((255,255,255))*2
    for _ in range(z): rows.append(bytes(r))
w=len(rows[0])//3
def ch(t,dat): c=struct.pack('>I',len(dat))+t+dat; return c+struct.pack('>I',zlib.crc32(t+dat)&0xffffffff)
open(out,'wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',w,len(rows),8,2,0,0,0))+ch(b'IDAT',zlib.compress(b''.join(b'\0'+r for r in rows)))+ch(b'IEND',b''))
