"""Aufgabe 35: materialtest --scene zbias auswerten. Je Kachel (8x8) die mittlere sichtbare Breite des Abziehbilds
in Spalten, gemessen als Anteil (Pixel mit der Farbe links in der Kachel) / Zeilen. Mitte = Breite/2 bei richtiger Formel.
  python zbias-breite.py a.bmp [b.bmp]"""
import sys, numpy as np
def bmp(p):
    d=open(p,'rb').read(); off=int.from_bytes(d[10:14],'little'); w=int.from_bytes(d[18:22],'little'); h=int.from_bytes(d[22:26],'little',signed=True); bpp=int.from_bytes(d[28:30],'little')//8
    row=(w*bpp+3)&~3; a=np.frombuffer(d,np.uint8,offset=off,count=row*abs(h)).reshape(abs(h),row)[:,:w*bpp].reshape(abs(h),w,bpp)[:,:,:3].astype(int)
    return a[::-1] if h>0 else a
steps=[0,1,2,4,7,8,12,16]; slopes=[0.25,1,4,16,64,256,1024,4096]
ims=[bmp(p) for p in sys.argv[1:]]; H,W=ims[0].shape[:2]; cw,ch=W/8,H/8
def breite(a,r,c):
    x0=int(c*cw+6); y0=int(r*ch+6); x1=int(x0+cw-12); y1=int(y0+ch-12)
    t=a[y0+1:y1-1,x0+1:x1-1]; col=t[t.shape[0]//2,0]
    m=(t==col).all(axis=2); return m.sum()/m.shape[0], t.shape[1]
print('ZBIAS  '+' '.join(f'{s:>14g}' for s in slopes))
for r in range(8):
    cells=[]
    for c in range(8):
        v=[breite(a,r,c) for a in ims]; w=v[0][1]
        cells.append('/'.join(f'{x[0]-w/2:+6.2f}' for x in v))
    print(f'{steps[r]:5d}  '+' '.join(f'{x:>14s}' for x in cells))
print('(Abweichung der sichtbaren Breite von der Mitte in Spalten; a/b)')
