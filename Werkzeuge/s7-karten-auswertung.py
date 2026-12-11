"""Schritt 7: DX8 gegen DX11 je Kartenbild (Aufbau <ordner>/dx8/<karte>/frame_*.bmp und <ordner>/dx11/...).
  python s7-karten-auswertung.py <ordner> [a=dx8] [b=dx11]"""
import sys, os, numpy as np
def bmp(p):
    d=open(p,'rb').read(); off=int.from_bytes(d[10:14],'little'); w=int.from_bytes(d[18:22],'little'); h=int.from_bytes(d[22:26],'little',signed=True); bpp=int.from_bytes(d[28:30],'little')//8
    row=(w*bpp+3)&~3; a=np.frombuffer(d,np.uint8,offset=off,count=row*abs(h)).reshape(abs(h),row)[:,:w*bpp].reshape(abs(h),w,bpp)[:,:,:3].astype(int)
    return a[::-1] if h>0 else a
root=sys.argv[1]; A=sys.argv[2] if len(sys.argv)>2 else 'dx8'; B=sys.argv[3] if len(sys.argv)>3 else 'dx11'
tot=np.zeros(4,int); karten_ohne=0; n=0; gleich=0
for k in sorted(os.listdir(os.path.join(root,A))):
    kmax=0
    for f in sorted(os.listdir(os.path.join(root,A,k))):
        if not f.endswith('.bmp'): continue
        a=bmp(os.path.join(root,A,k,f)); b=bmp(os.path.join(root,B,k,f)); d=np.abs(a-b).max(axis=2); n+=1
        c=np.array([(d==1).sum(),(d==2).sum(),((d>=3)&(d<=8)).sum(),(d>8).sum()]); tot+=c; gleich+=int(c.sum()==0)
        kmax=max(kmax,int(c[3]))
        ys,xs=np.nonzero(d>8); box=(int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())) if len(ys) else None
        print(f'{k:24s} {f[6:12]} anders {int((d>0).sum()):6d}  =1 {c[0]:6d} =2 {c[1]:5d} 3-8 {c[2]:5d} >8 {c[3]:5d} max {int(d.max()):3d} Kasten>8 {box}')
    karten_ohne+= kmax==0
s=tot.sum()
print(f'{n} Bilder, {gleich} gleich; Karten ohne Pixel >8: {karten_ohne}')
print('Summe =1 %d =2 %d 3-8 %d >8 %d'%tuple(tot), f' Anteil =1: {100*tot[0]/max(s,1):.1f} %')
