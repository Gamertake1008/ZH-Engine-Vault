"""Schritt 7: DX8 gegen DX11 je Bild auswerten (Ordner von dx8-dx11-compare.ps1).
Je Bild: Pixel anders, Verteilung der Abweichung (1, 2, 3-8, >8), groesste Abweichung, Kasten um die >8-Pixel.
  python s7-auswertung.py <OutDir> [replay]"""
import sys, os, numpy as np
def bmp(p):
    d=open(p,'rb').read(); off=int.from_bytes(d[10:14],'little'); w=int.from_bytes(d[18:22],'little'); h=int.from_bytes(d[22:26],'little',signed=True); bpp=int.from_bytes(d[28:30],'little')//8
    row=(w*bpp+3)&~3; a=np.frombuffer(d,np.uint8,offset=off,count=row*abs(h)).reshape(abs(h),row)[:,:w*bpp].reshape(abs(h),w,bpp)[:,:,:3].astype(int)
    return a[::-1] if h>0 else a
root=sys.argv[1]; only=sys.argv[2] if len(sys.argv)>2 else None
tot=np.zeros(4,int)
for rep in sorted(os.listdir(root)):
    if not os.path.isdir(os.path.join(root,rep)) or (only and rep!=only): continue
    for f in sorted(x for x in os.listdir(os.path.join(root,rep,'dx8-1')) if x.startswith('frame_')):
        a=bmp(os.path.join(root,rep,'dx8-1',f)); b=bmp(os.path.join(root,rep,'dx11-1',f)); d=np.abs(a-b).max(axis=2)
        c=np.array([(d==1).sum(),(d==2).sum(),((d>=3)&(d<=8)).sum(),(d>8).sum()]); tot+=c
        ys,xs=np.nonzero(d>8); box=(int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())) if len(ys) else None
        print(f'{rep:16s} {f[6:12]} anders {int((d>0).sum()):6d}  =1 {c[0]:6d} =2 {c[1]:5d} 3-8 {c[2]:5d} >8 {c[3]:5d} max {int(d.max()):3d} Kasten>8 {box}')
print('Summe =1 %d =2 %d 3-8 %d >8 %d'%tuple(tot))
